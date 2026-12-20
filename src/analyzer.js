// Real audio analysis engine — pure DSP, no AI, no network.
//
// Pipeline (all deterministic signal processing):
//   1. Mono mixdown + resample to ANALYSIS_RATE
//   2. STFT (2048-pt FFT, 512 hop) with Hann window
//   3. Spectral-flux onset envelope
//   4. BPM via autocorrelation of the onset envelope (60–200 BPM)
//   5. Beat grid: phase search + per-beat onset snapping
//   6. Kick (40–150 Hz), snare (150–300 Hz + HF transient), bass (sustained LF)
//   7. Energy curve (RMS + spectral centroid) and section classification
//      (intro / breakdown / buildup / drop / groove / outro)
//   8. Waveform min/max peaks for display
//
// The core `analyzeSamples()` operates on a Float32Array and is fully
// testable in Node (see tests/analyzer.test.mjs).

import { clamp, median, percentile, smooth, normalize01, pickPeaks } from './utils.js';

export const ANALYSIS_RATE = 22050;
const FRAME_SIZE = 2048;
const HOP = 512;
const FPS = ANALYSIS_RATE / HOP; // ~43.07 frames per second

// ---------------------------------------------------------------- FFT
// Iterative radix-2 Cooley–Tukey FFT (in-place, real input).
export function fftMagnitude(re, im, n) {
  // bit-reversal
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      [re[i], re[j]] = [re[j], re[i]];
      [im[i], im[j]] = [im[j], im[i]];
    }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = (-2 * Math.PI) / len;
    const wLenRe = Math.cos(ang);
    const wLenIm = Math.sin(ang);
    for (let i = 0; i < n; i += len) {
      let wRe = 1, wIm = 0;
      for (let j = 0; j < len / 2; j++) {
        const uRe = re[i + j], uIm = im[i + j];
        const vRe = re[i + j + len / 2] * wRe - im[i + j + len / 2] * wIm;
        const vIm = re[i + j + len / 2] * wIm + im[i + j + len / 2] * wRe;
        re[i + j] = uRe + vRe; im[i + j] = uIm + vIm;
        re[i + j + len / 2] = uRe - vRe; im[i + j + len / 2] = uIm - vIm;
        const nextWRe = wRe * wLenRe - wIm * wLenIm;
        wIm = wRe * wLenIm + wIm * wLenRe;
        wRe = nextWRe;
      }
    }
  }
  const mag = new Float32Array(n / 2);
  for (let i = 0; i < n / 2; i++) mag[i] = Math.hypot(re[i], im[i]);
  return mag;
}

// ---------------------------------------------------------------- helpers
function hannWindow(n) {
  const w = new Float32Array(n);
  for (let i = 0; i < n; i++) w[i] = 0.5 * (1 - Math.cos((2 * Math.PI * i) / (n - 1)));
  return w;
}

function binForFreq(freq) {
  return Math.round((freq * FRAME_SIZE) / ANALYSIS_RATE);
}

/** Resample a mono Float32Array to targetRate via linear interpolation. */
export function resampleMono(samples, fromRate, toRate) {
  if (fromRate === toRate) return samples;
  const ratio = fromRate / toRate;
  const outLen = Math.round(samples.length * toRate / fromRate);
  const out = new Float32Array(outLen);
  for (let i = 0; i < outLen; i++) {
    const pos = i * ratio;
    const i0 = Math.floor(pos);
    const i1 = Math.min(samples.length - 1, i0 + 1);
    const frac = pos - i0;
    out[i] = samples[i0] * (1 - frac) + samples[i1] * frac;
  }
  return out;
}

/** Mix down an AudioBuffer (or {channelData, numberOfChannels}) to mono. */
export function mixdownMono(buffer) {
  const n = buffer.length;
  const channels = buffer.numberOfChannels;
  const out = new Float32Array(n);
  const datas = [];
  for (let c = 0; c < channels; c++) datas.push(buffer.getChannelData(c));
  for (let i = 0; i < n; i++) {
    let s = 0;
    for (let c = 0; c < channels; c++) s += datas[c][i];
    out[i] = s / channels;
  }
  return out;
}

// ---------------------------------------------------------------- STFT
function computeSTFT(samples) {
  const numFrames = Math.max(1, Math.floor((samples.length - FRAME_SIZE) / HOP) + 1);
  const win = hannWindow(FRAME_SIZE);
  const re = new Float32Array(FRAME_SIZE);
  const im = new Float32Array(FRAME_SIZE);
  const mags = new Array(numFrames);
  for (let f = 0; f < numFrames; f++) {
    const start = f * HOP;
    re.fill(0); im.fill(0);
    const end = Math.min(samples.length, start + FRAME_SIZE);
    for (let i = 0; i < end - start; i++) re[i] = samples[start + i] * win[i];
    mags[f] = fftMagnitude(re, im, FRAME_SIZE);
  }
  return mags;
}

function bandEnergy(mag, loHz, hiHz) {
  const lo = binForFreq(loHz);
  const hi = Math.min(mag.length - 1, binForFreq(hiHz));
  let sum = 0;
  for (let b = lo; b <= hi; b++) sum += mag[b];
  return sum / Math.max(1, hi - lo + 1);
}

function spectralCentroid(mag) {
  let num = 0, den = 0;
  for (let b = 1; b < mag.length; b++) {
    const freq = (b * ANALYSIS_RATE) / FRAME_SIZE;
    num += freq * mag[b];
    den += mag[b];
  }
  return den > 0 ? num / den : 0;
}

// ---------------------------------------------------------------- onset + tempo
function onsetEnvelope(mags) {
  const n = mags.length;
  const env = new Float32Array(n);
  let prev = mags[0];
  for (let f = 1; f < n; f++) {
    const cur = mags[f];
    let flux = 0;
    for (let b = 1; b < cur.length; b++) {
      const d = Math.log1p(cur[b] * 100) - Math.log1p(prev[b] * 100);
      if (d > 0) flux += d;
    }
    env[f] = flux;
    prev = cur;
  }
  // light smoothing (3-frame)
  const sm = smooth(Array.from(env), 3);
  return normalize01(sm);
}

/** Autocorrelation-based BPM estimation over 60–200 BPM. */
export function estimateBpm(onsetEnv) {
  const n = onsetEnv.length;
  const minLag = Math.floor((60 * FPS) / 200); // 200 BPM
  const maxLag = Math.ceil((60 * FPS) / 60); // 60 BPM
  let bestLag = -1;
  let bestScore = -Infinity;
  const mean = onsetEnv.reduce((a, b) => a + b, 0) / n;
  const centered = onsetEnv.map((v) => v - mean);
  for (let lag = minLag; lag <= maxLag; lag++) {
    let score = 0;
    for (let i = 0; i < n - lag; i++) score += centered[i] * centered[i + lag];
    // Prefer tempos in the 90–180 sweet spot for electronic music.
    const bpm = (60 * FPS) / lag;
    const prior = bpm >= 90 && bpm <= 180 ? 1.0 : 0.85;
    score *= prior;
    if (score > bestScore) { bestScore = score; bestLag = lag; }
  }
  if (bestLag < 0) return { bpm: 120, lag: Math.round((60 * FPS) / 120), score: 0 };
  // Parabolic interpolation around the peak for sub-frame precision.
  const scoreAt = (lag) => {
    let s = 0;
    for (let i = 0; i < n - lag; i++) s += centered[i] * centered[i + lag];
    return s;
  };
  let refined = bestLag;
  if (bestLag > minLag && bestLag < maxLag) {
    const a = scoreAt(bestLag - 1), b = scoreAt(bestLag), c = scoreAt(bestLag + 1);
    const denom = a - 2 * b + c;
    if (denom !== 0) refined = bestLag + (0.5 * (a - c)) / denom;
  }
  let bpm = (60 * FPS) / refined;
  // Octave correction: electronic music rarely sits below 70 or above 200.
  if (bpm < 70) bpm *= 2;
  else if (bpm > 200) bpm /= 2;
  return { bpm: Math.round(bpm * 10) / 10, lag: refined, score: bestScore };
}

/** Find the beat-grid phase (in frames) that best aligns with the onset envelope. */
function findBeatPhase(onsetEnv, periodFrames) {
  const period = Math.max(2, Math.round(periodFrames));
  let bestPhase = 0;
  let bestScore = -Infinity;
  for (let phase = 0; phase < period; phase++) {
    let score = 0;
    for (let f = phase; f < onsetEnv.length; f += period) score += onsetEnv[f];
    if (score > bestScore) { bestScore = score; bestPhase = phase; }
  }
  return bestPhase;
}

/** Build the beat grid, snapping each beat to the nearest strong onset. */
function buildBeatGrid(onsetEnv, bpm, phaseFrames) {
  const period = (60 * FPS) / bpm;
  const beats = [];
  const snapWindow = Math.max(2, Math.round(period * 0.18));
  for (let f = phaseFrames; f < onsetEnv.length; f += period) {
    // search ±snapWindow for the strongest onset
    let bestF = Math.round(f);
    let bestV = onsetEnv[bestF] || 0;
    for (let d = -snapWindow; d <= snapWindow; d++) {
      const idx = Math.round(f) + d;
      if (idx >= 0 && idx < onsetEnv.length && onsetEnv[idx] > bestV) {
        bestV = onsetEnv[idx];
        bestF = idx;
      }
    }
    beats.push(bestF / FPS);
  }
  // de-duplicate / enforce monotonicity
  return beats.filter((t, i) => i === 0 || t > beats[i - 1] + 0.05);
}

// ---------------------------------------------------------------- drum / bass
function detectKick(mags) {
  const env = mags.map((m) => bandEnergy(m, 40, 150));
  const norm = normalize01(smooth(env, 3));
  const med = median(norm);
  const mad = median(norm.map((v) => Math.abs(v - med))) || 0.01;
  const threshold = clamp(med + 4 * mad, 0.25, 0.8);
  const minDist = Math.round(0.12 * FPS);
  const peaks = pickPeaks(norm, { threshold, minDistance: minDist });
  return peaks.map((f) => f / FPS);
}

function detectSnare(mags) {
  const env = mags.map((m) => bandEnergy(m, 150, 350) * 0.6 + bandEnergy(m, 2000, 6000) * 0.4);
  const norm = normalize01(smooth(env, 3));
  const med = median(norm);
  const mad = median(norm.map((v) => Math.abs(v - med))) || 0.01;
  const threshold = clamp(med + 4.5 * mad, 0.3, 0.85);
  const minDist = Math.round(0.18 * FPS);
  const peaks = pickPeaks(norm, { threshold, minDistance: minDist });
  return peaks.map((f) => f / FPS);
}

function detectBass(mags) {
  // Sustained low-band energy per frame → bass intensity curve + hit times.
  const env = mags.map((m) => bandEnergy(m, 30, 120));
  const norm = normalize01(smooth(env, 5));
  const med = median(norm);
  const mad = median(norm.map((v) => Math.abs(v - med))) || 0.01;
  const threshold = clamp(med + 3 * mad, 0.3, 0.8);
  const minDist = Math.round(0.2 * FPS);
  const peaks = pickPeaks(norm, { threshold, minDistance: minDist });
  return { hits: peaks.map((f) => f / FPS), intensity: norm };
}

// ---------------------------------------------------------------- energy + sections
function computeEnergyCurve(mags, samples) {
  // RMS per 0.1 s window + centroid, normalized.
  const win = Math.round(0.1 * ANALYSIS_RATE);
  const n = Math.floor(samples.length / win);
  const rms = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    let sum = 0;
    const start = i * win;
    for (let j = 0; j < win; j++) { const v = samples[start + j]; sum += v * v; }
    rms[i] = Math.sqrt(sum / win);
  }
  const frameStep = Math.max(1, Math.round((0.1 * ANALYSIS_RATE) / HOP));
  const centroids = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const f = Math.min(mags.length - 1, i * frameStep);
    centroids[i] = spectralCentroid(mags[f]);
  }
  const rmsN = normalize01(Array.from(rms));
  const centN = normalize01(Array.from(centroids));
  const energy = rmsN.map((v, i) => clamp(v * 0.75 + centN[i] * 0.25, 0, 1));
  return { energy: smooth(energy, 5), rms: rmsN, centroid: centN, windowSec: 0.1 };
}

/**
 * Classify the track into sections from the smoothed energy curve.
 * Heuristics: percentile thresholds + minimum durations + buildup detection
 * (rising energy immediately before a drop).
 */
export function classifySections(energy, windowSec, duration) {
  const n = energy.length;
  if (n < 10) return [{ type: 'groove', start: 0, end: duration, energy: 0.5 }];
  const p35 = percentile(energy, 35);
  const p75 = percentile(energy, 75);
  const minFrames = Math.max(2, Math.round(1.5 / windowSec)); // 1.5 s minimum

  // Raw classification per window.
  const raw = energy.map((e) => (e >= p75 ? 'drop' : e <= p35 ? 'breakdown' : 'groove'));

  // Merge runs.
  const runs = [];
  let cur = raw[0];
  let startIdx = 0;
  for (let i = 1; i < n; i++) {
    if (raw[i] !== cur) {
      runs.push({ type: cur, startIdx, endIdx: i - 1 });
      cur = raw[i];
      startIdx = i;
    }
  }
  runs.push({ type: cur, startIdx, endIdx: n - 1 });

  // Absorb short runs into neighbors.
  for (let i = 0; i < runs.length; i++) {
    const len = runs[i].endIdx - runs[i].startIdx + 1;
    if (len < minFrames && runs.length > 1) {
      const prev = runs[i - 1];
      const next = runs[i + 1];
      if (prev) { prev.endIdx = runs[i].endIdx; runs[i].type = prev.type; }
      else if (next) { next.startIdx = runs[i].startIdx; runs[i].type = next.type; }
    }
  }
  // Re-merge after absorption.
  const merged = [];
  for (const r of runs) {
    const last = merged[merged.length - 1];
    if (last && last.type === r.type) last.endIdx = r.endIdx;
    else merged.push({ ...r });
  }

  // Buildup detection: a groove/breakdown run whose energy rises steadily
  // into a following drop becomes a buildup.
  for (let i = 0; i < merged.length - 1; i++) {
    const r = merged[i];
    const next = merged[i + 1];
    if (next.type !== 'drop') continue;
    if (r.type !== 'groove' && r.type !== 'breakdown') continue;
    const seg = energy.slice(r.startIdx, r.endIdx + 1);
    if (seg.length < 3) continue;
    const firstHalf = seg.slice(0, Math.floor(seg.length / 2));
    const secondHalf = seg.slice(Math.floor(seg.length / 2));
    const avg = (a) => a.reduce((x, y) => x + y, 0) / a.length;
    if (avg(secondHalf) > avg(firstHalf) * 1.15 && avg(secondHalf) > p35) {
      r.type = 'buildup';
    }
  }

  // Intro/outro: quiet head/tail.
  const sections = merged.map((r) => ({
    type: r.type,
    start: r.startIdx * windowSec,
    end: Math.min(duration, (r.endIdx + 1) * windowSec),
    energy: energy.slice(r.startIdx, r.endIdx + 1).reduce((a, b) => a + b, 0) / (r.endIdx - r.startIdx + 1),
  }));
  if (sections.length > 1) {
    const first = sections[0];
    if (first.energy <= p35 && first.end - first.start < duration * 0.2) first.type = 'intro';
    const last = sections[sections.length - 1];
    if (last.energy <= p35 && last.end - last.start < duration * 0.2) last.type = 'outro';
  }
  // Guarantee coverage of [0, duration].
  if (sections.length) {
    sections[0].start = 0;
    sections[sections.length - 1].end = duration;
  }
  return sections;
}

/** Section type at time t. */
export function sectionAt(sections, t) {
  for (const s of sections) if (t >= s.start && t < s.end) return s;
  return sections[sections.length - 1] || { type: 'groove', start: 0, end: t, energy: 0.5 };
}

// ---------------------------------------------------------------- waveform
export function computeWaveformPeaks(samples, buckets = 2000) {
  const per = Math.max(1, Math.floor(samples.length / buckets));
  const n = Math.ceil(samples.length / per);
  const peaks = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) {
    let min = Infinity, max = -Infinity;
    const start = i * per;
    const end = Math.min(samples.length, start + per);
    for (let j = start; j < end; j++) {
      const v = samples[j];
      if (v < min) min = v;
      if (v > max) max = v;
    }
    peaks[i * 2] = min;
    peaks[i * 2 + 1] = max;
  }
  return peaks;
}

// ---------------------------------------------------------------- main entry
/**
 * Analyze a mono Float32Array at `sampleRate`.
 * Returns a serializable-ish result (plain arrays) used by the editor + UI.
 */
export function analyzeSamples(samples, sampleRate, opts = {}) {
  const t0 = performance.now();
  const mono = resampleMono(samples, sampleRate, ANALYSIS_RATE);
  const duration = mono.length / ANALYSIS_RATE;

  const mags = computeSTFT(mono);
  const onsetEnv = onsetEnvelope(mags);

  const tempo = estimateBpm(onsetEnv);
  const bpm = opts.bpmOverride && opts.bpmOverride > 0 ? opts.bpmOverride : tempo.bpm;
  const periodFrames = (60 * FPS) / bpm;
  const phase = findBeatPhase(onsetEnv, periodFrames);
  const beats = buildBeatGrid(onsetEnv, bpm, phase);

  const kickTimes = detectKick(mags);
  const snareTimes = detectSnare(mags);
  const bass = detectBass(mags);

  const energyData = computeEnergyCurve(mags, mono);
  const sections = classifySections(energyData.energy, energyData.windowSec, duration);

  const waveform = computeWaveformPeaks(mono, 2000);

  // Onset peaks (for marker display + manual correction).
  const onsetPeaks = pickPeaks(onsetEnv, { threshold: 0.35, minDistance: Math.round(0.08 * FPS) })
    .map((f) => f / FPS);

  return {
    duration,
    bpm,
    bpmConfidence: clamp(tempo.score / (onsetEnv.length * 0.5), 0, 1),
    beatPeriod: 60 / bpm,
    beats,
    onsetEnvelope: Array.from(onsetEnv),
    onsetPeaks,
    kickTimes,
    snareTimes,
    bassHits: bass.hits,
    bassIntensity: Array.from(bass.intensity),
    energy: energyData.energy,
    energyWindowSec: energyData.windowSec,
    centroid: energyData.centroid,
    sections,
    waveform: Array.from(waveform),
    analysisMs: Math.round(performance.now() - t0),
  };
}

/** Recompute only the beat grid for a user-corrected BPM (keeps everything else). */
export function recomputeBeats(analysis, newBpm) {
  const onsetEnv = analysis.onsetEnvelope;
  const periodFrames = (60 * FPS) / newBpm;
  const phase = findBeatPhase(onsetEnv, periodFrames);
  const beats = buildBeatGrid(onsetEnv, newBpm, phase);
  return { ...analysis, bpm: newBpm, beatPeriod: 60 / newBpm, beats };
}

/** Energy (0..1) at time t from the energy curve. */
export function energyAt(analysis, t) {
  if (!analysis || !analysis.energy.length) return 0.5;
  const idx = clamp(Math.floor(t / analysis.energyWindowSec), 0, analysis.energy.length - 1);
  return analysis.energy[idx];
}

/** Bass intensity (0..1) at time t. */
export function bassAt(analysis, t) {
  if (!analysis || !analysis.bassIntensity.length) return 0;
  const idx = clamp(Math.floor(t * FPS), 0, analysis.bassIntensity.length - 1);
  return analysis.bassIntensity[idx];
}

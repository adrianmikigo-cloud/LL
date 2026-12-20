import { mulberry32, uid } from './utils.js';
import { sectionAt } from './analyzer.js';

// Cut decisions are deterministic for a given seed and analysis.
export function generateMontage(clips, analysis, mode = 'beat-sync', seed = 1337) {
  if (!clips.length || !analysis?.duration) return [];
  const rand = mulberry32(seed), shots = [];
  let t = 0, previous = -1;
  while (t < analysis.duration - 0.01) {
    const section = sectionAt(analysis.sections || [], t);
    let seconds = mode === 'cinematic' ? 4 + rand() * 3 : mode === 'auto-random' ? 1.5 + rand() * 2 : (60 / analysis.bpm) * 4;
    if (section.type === 'drop') seconds *= mode === 'drop-mode' ? 0.35 : 0.6;
    if (section.type === 'breakdown') seconds *= 1.6;
    let end = Math.min(analysis.duration, t + seconds);
    const markers = mode === 'bass-sync' ? analysis.bassHits : analysis.beats;
    if (mode !== 'auto-random' && markers?.length) {
      const candidates = markers.filter(x => x > t + 0.35 && x < analysis.duration);
      if (candidates.length) end = candidates.reduce((a, b) => Math.abs(b - end) < Math.abs(a - end) ? b : a, candidates[0]);
      if (analysis.duration - end < 0.35) end = analysis.duration;
    }
    let index = Math.floor(rand() * clips.length);
    if (clips.length > 1 && index === previous) index = (index + 1 + Math.floor(rand() * (clips.length - 1))) % clips.length;
    previous = index;
    const clip = clips[index];
    const duration = Math.min(end - t, clip.duration);
    if (!(duration > 0)) break;
    const sourceStart = Math.max(0, (clip.duration - duration) * rand());
    shots.push({ id: uid('shot'), clipId: clip.id, start: t, duration, sourceStart });
    t += duration;
  }
  return shots;
}

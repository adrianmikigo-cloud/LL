// Shared utilities: seeded RNG, DOM helpers, formatting, math.

/** Deterministic seeded PRNG (mulberry32). Used so auto-edits are reproducible. */
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function hashString(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

export function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }
export function lerp(a, b, t) { return a + (b - a) * t; }
export function smoothstep(a, b, x) {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
}

/** Format seconds as mm:ss.t */
export function fmtTime(s) {
  if (!isFinite(s) || s < 0) s = 0;
  const m = Math.floor(s / 60);
  const sec = s - m * 60;
  return `${String(m).padStart(2, '0')}:${sec.toFixed(1).padStart(4, '0')}`;
}

export function fmtBytes(n) {
  if (!isFinite(n) || n <= 0) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB'];
  let i = 0;
  while (n >= 1024 && i < units.length - 1) { n /= 1024; i++; }
  return `${n.toFixed(n >= 100 ? 0 : 1)} ${units[i]}`;
}

export function uid(prefix = 'id') {
  return `${prefix}_${Math.random().toString(36).slice(2, 9)}${Date.now().toString(36).slice(-4)}`;
}

export function el(tag, cls, html) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html != null) e.innerHTML = html;
  return e;
}

export function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[c]));
}

/** Escape a string for use inside an HTML attribute. */
export function escAttr(s) { return esc(s); }

/** Median of a numeric array (copy-based, does not mutate). */
export function median(arr) {
  if (!arr.length) return 0;
  const s = [...arr].sort((a, b) => a - b);
  const mid = s.length >> 1;
  return s.length % 2 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
}

export function percentile(arr, p) {
  if (!arr.length) return 0;
  const s = [...arr].sort((a, b) => a - b);
  const idx = clamp(Math.floor((p / 100) * s.length), 0, s.length - 1);
  return s[idx];
}

/** Moving-average smoothing (centered window). */
export function smooth(arr, windowSize) {
  if (windowSize <= 1 || arr.length < 2) return [...arr];
  const half = Math.floor(windowSize / 2);
  const out = new Array(arr.length);
  let sum = 0;
  for (let i = 0; i < arr.length; i++) {
    const lo = Math.max(0, i - half);
    const hi = Math.min(arr.length - 1, i + half);
    sum = 0;
    for (let j = lo; j <= hi; j++) sum += arr[j];
    out[i] = sum / (hi - lo + 1);
  }
  return out;
}

/** Normalize array to 0..1 by its max (returns zeros if max is 0). */
export function normalize01(arr) {
  let max = 0;
  for (const v of arr) if (v > max) max = v;
  if (max <= 0) return arr.map(() => 0);
  return arr.map((v) => v / max);
}

/** Peak picking on an envelope: local maxima above threshold, min distance apart. */
export function pickPeaks(env, { threshold = 0.3, minDistance = 1 } = {}) {
  const peaks = [];
  for (let i = 1; i < env.length - 1; i++) {
    if (env[i] >= threshold && env[i] >= env[i - 1] && env[i] >= env[i + 1]) {
      if (peaks.length && i - peaks[peaks.length - 1] < minDistance) {
        if (env[i] > env[peaks[peaks.length - 1]]) peaks[peaks.length - 1] = i;
      } else {
        peaks.push(i);
      }
    }
  }
  return peaks;
}

/** Throttle helper: returns a function that only runs fn at most once per ms. */
export function throttle(fn, ms) {
  let last = 0;
  let timer = null;
  return (...args) => {
    const now = performance.now();
    const remaining = ms - (now - last);
    if (remaining <= 0) {
      last = now;
      fn(...args);
    } else if (!timer) {
      timer = setTimeout(() => { timer = null; last = performance.now(); fn(...args); }, remaining);
    }
  };
}

export function debounce(fn, ms) {
  let timer = null;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}

/** Format a number with thousands separators. */
export function fmtNum(n) {
  return Math.round(n).toLocaleString('en-US');
}

/** Aspect ratio presets used across preview + export. */
export const ASPECT_RATIOS = {
  '16:9': { label: '16:9 — YouTube', w: 16, h: 9 },
  '9:16': { label: '9:16 — Shorts / Reels / TikTok', w: 9, h: 16 },
  '1:1': { label: '1:1 — Square', w: 1, h: 1 },
  '2.39:1': { label: '2.39:1 — Cinematic', w: 2.39, h: 1 },
};

/** Compute output dimensions for an aspect ratio + target height (or width for portrait). */
export function outputSize(aspectKey, targetHeight) {
  const a = ASPECT_RATIOS[aspectKey] || ASPECT_RATIOS['16:9'];
  let w = Math.round((targetHeight * a.w) / a.h);
  let h = targetHeight;
  if (a.w < a.h) { // portrait: targetHeight is the long edge
    w = Math.round((targetHeight * a.w) / a.h);
    h = targetHeight;
  }
  // H.264 requires even dimensions.
  w = Math.max(2, w - (w % 2));
  h = Math.max(2, h - (h % 2));
  return { width: w, height: h };
}

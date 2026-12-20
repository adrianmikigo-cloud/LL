// Central application state + tiny pub/sub store + undo/redo snapshots.

import { uid } from './utils.js';

export const EDIT_MODES = [
  { id: 'auto-random', label: 'AUTO RANDOM', desc: 'Dynamic automatic montage — energy-adaptive cuts, mixed transitions.' },
  { id: 'beat-sync', label: 'BEAT SYNC', desc: 'Cuts locked to the beat grid. 1 beat in drops, 2–4 beats elsewhere.' },
  { id: 'bass-sync', label: 'BASS SYNC', desc: 'Cuts on bass hits and kick transients. Heavy, punchy rhythm editing.' },
  { id: 'drop-mode', label: 'DROP MODE', desc: 'Aggressive half-beat cuts and flashes during drops, long shots in breakdowns.' },
  { id: 'cinematic', label: 'CINEMATIC', desc: 'Slow, atmospheric 3–7 s shots, cuts on section boundaries, soft transitions.' },
];

export const LAYOUTS = [
  { id: 'classic', label: 'Classic Studio' },
  { id: 'minimal', label: 'Minimal Workspace' },
  { id: 'timeline-focus', label: 'Timeline Focus' },
  { id: 'preview-focus', label: 'Preview Focus' },
  { id: 'audio-analysis', label: 'Audio Analysis' },
  { id: 'effects-studio', label: 'Effects Studio' },
  { id: 'media-library', label: 'Media Library' },
  { id: 'cinematic', label: 'Cinematic Workspace' },
];

export const THEMES = [
  { id: 'graphite', label: 'Dark Graphite' },
  { id: 'cyberpunk', label: 'Cyberpunk Neon' },
  { id: 'electric', label: 'Electric Blue' },
  { id: 'purple-haze', label: 'Purple Haze' },
  { id: 'industrial', label: 'Industrial Red' },
  { id: 'acid', label: 'Acid Green' },
  { id: 'midnight', label: 'Midnight Black' },
  { id: 'light', label: 'Light Studio' },
];

export function defaultProject() {
  return {
    id: uid('proj'),
    name: 'Untitled Music Video',
    createdAt: Date.now(),
    updatedAt: Date.now(),
    mode: 'beat-sync',
    seed: 1337,
    aspectRatio: '16:9',
    exportSettings: {
      resolution: '1080p',
      fps: 30,
      videoCodec: 'auto', // auto | avc | vp9 | vp8
      audioCodec: 'auto', // auto | aac | mp3 | opus
      quality: 'high',
    },
    preview: { resolution: '720p', beforeAfter: false },
    timeline: {
      shots: [], // { id, clipId, start, duration, sourceStart, transition, speedRamp }
      textOverlays: [], // { id, text, start, duration, size, color, position }
      effectHits: [], // one-shot effect instances { id, effectType, start, duration, intensity }
      inPoint: 0,
      outPoint: 0,
    },
    effects: [], // global triggered effects { id, type, enabled, intensity, trigger }
    analysis: null, // filled by analyzer: { bpm, beats, ... } (serializable summary)
    mediaIds: { audio: null, clips: [] },
  };
}

export function defaultState() {
  return {
    project: defaultProject(),
    // Runtime (non-serializable) media:
    audio: null, // { id, file, url, name, buffer, duration, sampleRate, channels }
    clips: [], // { id, file, url, name, duration, width, height, category, tags, thumbnail, meanLuminance, blackRatio, decodable }
    analysis: null, // full analysis result (includes typed arrays / large arrays)
    ui: {
      step: 1,
      layout: 'classic',
      theme: 'graphite',
      timelineZoom: 8, // px per second
      playhead: 0,
      playing: false,
      selectedShotId: null,
      selectedEffectId: null,
      leftTab: 'media',
      rightTab: 'inspector',
      wizardOpen: true,
      showAnalysis: false,
    },
    capabilities: null,
    undoStack: [],
    redoStack: [],
  };
}

let state = defaultState();
const listeners = new Set();

export function getState() { return state; }

export function setState(patch) {
  state = { ...state, ...patch };
  emit();
}

export function updateProject(patch) {
  state.project = { ...state.project, ...patch, updatedAt: Date.now() };
  emit('project');
}

export function subscribe(fn) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

function emit(topic) {
  for (const fn of listeners) {
    try { fn(state, topic); } catch (e) { console.error('[state] listener error', e); }
  }
}

/** Snapshot the serializable project for undo. */
export function pushUndo(label) {
  const snap = JSON.stringify(state.project);
  state.undoStack.push({ label, snap, at: Date.now() });
  if (state.undoStack.length > 60) state.undoStack.shift();
  state.redoStack.length = 0;
}

export function undo() {
  const entry = state.undoStack.pop();
  if (!entry) return false;
  state.redoStack.push({ label: entry.label, snap: JSON.stringify(state.project), at: Date.now() });
  state.project = JSON.parse(entry.snap);
  emit('project');
  return true;
}

export function redo() {
  const entry = state.redoStack.pop();
  if (!entry) return false;
  state.undoStack.push({ label: entry.label, snap: JSON.stringify(state.project), at: Date.now() });
  state.project = JSON.parse(entry.snap);
  emit('project');
  return true;
}

export function canUndo() { return state.undoStack.length > 0; }
export function canRedo() { return state.redoStack.length > 0; }

/** Replace the whole project (load / new / duplicate). Clears undo history. */
export function loadProject(project) {
  state.project = project;
  state.undoStack.length = 0;
  state.redoStack.length = 0;
  state.ui.selectedShotId = null;
  state.ui.selectedEffectId = null;
  state.ui.playhead = 0;
  emit('project');
}

// LocalStorage persistence — progress (level completion, best time) and settings (mute).
const SAVE_KEY = 'crystal_frontier_save';
const SETTINGS_KEY = 'crystal_frontier_settings';

export const SaveSystem = {
  load() {
    try {
      const raw = localStorage.getItem(SAVE_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch { return null; }
  },

  save(data) {
    const current = this.load() || {};
    const merged = { ...current, ...data };
    try { localStorage.setItem(SAVE_KEY, JSON.stringify(merged)); } catch { /* storage unavailable */ }
    return merged;
  },

  completeLevel(levelId, timeMs) {
    const current = this.load() || {};
    const entry = current.levels?.[levelId] || {};
    const bestTimeMs = entry.bestTimeMs ? Math.min(entry.bestTimeMs, timeMs) : timeMs;
    const levels = { ...(current.levels || {}), [levelId]: { completed: true, bestTimeMs } };
    return this.save({ levels, lastPlayedLevel: levelId });
  },

  isLevelComplete(levelId) {
    const save = this.load();
    return !!save?.levels?.[levelId]?.completed;
  },

  bestTime(levelId) {
    return this.load()?.levels?.[levelId]?.bestTimeMs ?? null;
  },

  clear() {
    try { localStorage.removeItem(SAVE_KEY); } catch { /* ignore */ }
  },

  loadSettings() {
    try {
      const raw = localStorage.getItem(SETTINGS_KEY);
      return raw ? JSON.parse(raw) : { muted: false };
    } catch { return { muted: false }; }
  },

  saveSettings(settings) {
    try { localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings)); } catch { /* ignore */ }
  },
};

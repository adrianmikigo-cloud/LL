// Reine Kalender-Logik (ohne DOM) – wird vom Calendar-Komponent genutzt und
// per node --test getestet (tests/calendar.test.mjs).

export function berlinDateKey(iso) {
  if (!iso) return null;
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return null;
  // 'en-CA' liefert YYYY-MM-DD
  return new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Europe/Berlin', year: 'numeric', month: '2-digit', day: '2-digit',
  }).format(d);
}

export function localDateKey(year, monthIndex, day) {
  const mm = String(monthIndex + 1).padStart(2, '0');
  const dd = String(day).padStart(2, '0');
  return `${year}-${mm}-${dd}`;
}

/**
 * Primärdatum eines Eintrags:
 * - 'event'     → event_start aus dem Feed (echtes Veranstaltungsdatum)
 * - 'published' → nur published_at bekannt (Fallback, wird in der UI markiert)
 */
export function itemDateInfo(item) {
  const eventKey = berlinDateKey(item.event_start);
  if (eventKey) return { key: eventKey, type: 'event', iso: item.event_start };
  const pubKey = berlinDateKey(item.published_at);
  if (pubKey) return { key: pubKey, type: 'published', iso: item.published_at };
  return { key: null, type: null, iso: null };
}

export function eventsByDay(items, { category = 'alle', source = 'alle', onlyEventDate = false } = {}) {
  const map = new Map();
  for (const item of items || []) {
    if (category !== 'alle' && item.category !== category) continue;
    if (source !== 'alle' && item.source_id !== source) continue;
    const info = itemDateInfo(item);
    if (!info.key) continue;
    if (onlyEventDate && info.type !== 'event') continue;
    const enriched = { ...item, _dateKey: info.key, _dateType: info.type, _dateIso: info.iso };
    if (!map.has(info.key)) map.set(info.key, []);
    map.get(info.key).push(enriched);
  }
  for (const list of map.values()) {
    list.sort((a, b) => {
      if (a._dateType !== b._dateType) return a._dateType === 'event' ? -1 : 1;
      return String(a._dateIso).localeCompare(String(b._dateIso));
    });
  }
  return map;
}

/** 42 Zellen (6 Wochen), Woche beginnt am Montag. monthIndex: 0–11 */
export function monthCells(year, monthIndex) {
  const first = new Date(year, monthIndex, 1);
  const mondayOffset = (first.getDay() + 6) % 7; // Mo=0 … So=6
  const start = new Date(year, monthIndex, 1 - mondayOffset);
  const cells = [];
  for (let i = 0; i < 42; i++) {
    const d = new Date(start.getFullYear(), start.getMonth(), start.getDate() + i);
    cells.push({
      year: d.getFullYear(),
      monthIndex: d.getMonth(),
      day: d.getDate(),
      key: localDateKey(d.getFullYear(), d.getMonth(), d.getDate()),
      inMonth: d.getMonth() === monthIndex,
    });
  }
  return cells;
}

export function formatMonthTitle(year, monthIndex) {
  return new Intl.DateTimeFormat('de-DE', { month: 'long', year: 'numeric' })
    .format(new Date(year, monthIndex, 1));
}

export function formatDayTitle(key) {
  const [y, m, d] = key.split('-').map(Number);
  return new Intl.DateTimeFormat('de-DE', {
    weekday: 'long', day: 'numeric', month: 'long', year: 'numeric',
  }).format(new Date(y, m - 1, d));
}

/** Monat (year/monthIndex) des juengsten Eintrags – Startansicht des Kalenders. */
export function latestItemMonth(items) {
  let best = null;
  for (const item of items || []) {
    const info = itemDateInfo(item);
    if (info.key && (!best || info.key > best)) best = info.key;
  }
  if (!best) {
    const now = new Date();
    return { year: now.getFullYear(), monthIndex: now.getMonth() };
  }
  const [y, m] = best.split('-').map(Number);
  return { year: y, monthIndex: m - 1 };
}

export function formatTimeBerlin(iso) {
  if (!iso) return '';
  try {
    return new Intl.DateTimeFormat('de-DE', {
      hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Berlin',
    }).format(new Date(iso)) + ' Uhr';
  } catch {
    return '';
  }
}

// Tests fuer die Kalender-Logik (node --test tests/calendar.test.mjs)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  berlinDateKey, itemDateInfo, eventsByDay, monthCells, latestItemMonth,
} from '../src/scripts/calendar-logic.js';

const items = [
  { id: 'a', title: 'Event mit Datum', category: 'veranstaltungen', source_id: 'kultur_hamburg_veranstaltungen', published_at: '2026-12-18T10:00:00Z', event_start: '2026-12-24T18:00:00Z' },
  { id: 'b', title: 'Nur Publikation', category: 'nachrichten', source_id: 'mopo_hamburg', published_at: '2026-12-21T09:30:00Z', event_start: null },
  { id: 'c', title: 'Ohne Datum', category: 'kultur', source_id: 'kultur_hamburg_kurse', published_at: null, event_start: null },
  { id: 'd', title: 'Konzert', category: 'kultur', source_id: 'elbphilharmonie', published_at: '2026-12-20T12:00:00Z', event_start: '2026-12-24T20:00:00Z' },
];

test('berlinDateKey wandelt UTC in Berliner Datum um', () => {
  assert.equal(berlinDateKey('2026-12-21T09:30:00Z'), '2026-12-21');
  assert.equal(berlinDateKey('2026-12-21T23:30:00Z'), '2026-12-22'); // CET: +1
  assert.equal(berlinDateKey(null), null);
  assert.equal(berlinDateKey('kaputt'), null);
});

test('itemDateInfo priorisiert event_start', () => {
  assert.deepEqual(itemDateInfo(items[0]), { key: '2026-12-24', type: 'event', iso: '2026-12-24T18:00:00Z' });
  assert.equal(itemDateInfo(items[1]).type, 'published');
  assert.equal(itemDateInfo(items[2]).key, null);
});

test('eventsByDay gruppiert, filtert Kategorie und nur Eventdatum', () => {
  const all = eventsByDay(items);
  assert.equal(all.get('2026-12-24').length, 2);
  assert.equal(all.get('2026-12-24')[0].id, 'a'); // Event zuerst, dann nach Zeit
  assert.equal(eventsByDay(items, { category: 'kultur' }).get('2026-12-24').length, 1);
  assert.equal(eventsByDay(items, { source: 'mopo_hamburg' }).get('2026-12-21').length, 1);
  assert.equal(eventsByDay(items, { source: 'elbphilharmonie' }).has('2026-12-21'), false);
  const onlyEvents = eventsByDay(items, { onlyEventDate: true });
  assert.equal(onlyEvents.has('2026-12-21'), false);
  assert.equal(onlyEvents.has('2026-12-24'), true);
});

test('monthCells liefert 42 Zellen ab Montag', () => {
  const cells = monthCells(2026, 11); // Dezember 2026
  assert.equal(cells.length, 42);
  // 1. Dez 2026 ist ein Dienstag → erste Zelle ist Montag, 30. Nov (ausserhalb)
  assert.equal(cells[0].key, '2026-11-30');
  assert.equal(cells[0].inMonth, false);
  const firstInMonth = cells.find((c) => c.day === 1 && c.inMonth);
  assert.equal(firstInMonth.key, '2026-12-01');
});

test('latestItemMonth nimmt den juengsten Eintrag', () => {
  const m = latestItemMonth(items);
  assert.equal(m.year, 2026);
  assert.equal(m.monthIndex, 11);
});

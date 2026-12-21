# Architektur

## Überblick

```
RSS-Quellen ──► fetch_rss.py ──► normalize.py ──► deduplicate.py
                 (GitHub Actions, alle 15 Min.)        │
 manuelne.json ────────────────────────────────────────┤
                                                        ▼
                              build_database.py ──► data/items.json
                              (Prune/Validate/Sort)   │
                                                        ▼
                              Astro (statisch) ──► GitHub Pages
 data/source-status.json ──► Seite „Quellen & Status“
```

## Entscheidungen

- **Ein Scheduler-Lauf statt vieler Workflows.** Die Collect-Pipeline läuft alle
  15 Minuten, ruft aber pro Quelle nur ab, wenn ihr `interval_minutes` aus
  `config/sources.json` fällig ist (letzter Erfolg in `data/source-status.json`).
  GitHub kann Schedule-Läufe verzögern – Intervalle sind Zielwerte.
- **JSON statt Datenbank.** Alle Einträge liegen in einer Datei (`data/items.json`),
  versioniert in Git. Für eine statische Seite mit einigen hundert Einträgen ist
  das ausreichend und transparent. Migration zu SQLite/Postgres wäre möglich,
  sobald Konten oder Echtzeit nötig werden.
- **Statisches Geocoding statt Live-Nominatim.** Orte und Aliasse stehen kuratiert
  in `config/districts.json`. Findet das Matching keinen Ort, bleibt
  `location = null` – wir erfinden keine Region.
- **Ein Fehler stoppt nie die Pipeline.** Schlägt ein Feed fehl, wird der Fehler
  in `source-status.json` vermerkt, alle anderen Quellen laufen weiter.
  Der Build gelingt auch mit 0 Einträgen.

## Module (`scripts/`)

| Datei | Aufgabe |
|---|---|
| `fetch_rss.py` | CLI-Orchestrierung: Due-Check, Abruf (live oder `--use-fixtures`), Status schreiben |
| `normalize.py` | HTML bereinigen, URL kanonisieren, Hash/ID, Kategorie, Status, Ablaufdatum |
| `deduplicate.py` | Gleiche ID/URL/Hash/Titel zusammenführen (Priorität: amtlich/lives vor Fixtures) |
| `geocode.py` | Statisches Orts-Matching gegen `districts.json` |
| `validate.py` | JSON-Schema-Prüfung (`schemas/item.schema.json`) |
| `build_database.py` | Manuelle Einträge mergen, Retention-Prune, Validate, Sortieren, Cap |

## Frontend (`src/`)

- Astro + TypeScript, reines CSS (kein Framework im Browser), Leaflet für die Karte.
- **8 Themes** über CSS-Variablen (`html[data-theme=…]` in `src/styles/global.css`).
- **9 Layouts** über `html[data-layout=…]`: Newsroom (Standard), Dashboard, Magazine,
  Community, Map First, Timeline, Directory, Compact Feed und Kalender (Kalender-Sektion
  zuerst). Sie verändern Reihenfolge, Dichte und Präsentation derselben Abschnitte auf
  der Startseite.
- **Kalender** (`src/components/Calendar.astro` + reine Logik in
  `src/scripts/calendar-logic.js`, getestet per `node --test`): Monatskalender mit
  Tag-Details. Primärdatum ist `event_start` (echtes Veranstaltungsdatum, farbig
  markiert); fehlt es, wird `published_at` gestrichelt/gedämpft gezeigt – es wird
  kein Eventdatum erfunden. Gefiltert werden kann nach Bereich und „nur Eventdatum“.
  Die Komponente erscheint auf der Startseite und voll auf `/kalender`.
- Auswahl wird in `localStorage` gespeichert (`hlh-theme`, `hlh-layout`) und gilt
  seitenweit; Themes wirken überall, Layout-Varianten primär auf der Startseite.

## Repo-Struktur (Hinweis)

Das Projekt liegt im Unterordner `hamburg-local-hub/` des Repos `LL`, damit die
bestehenden Projekte im Repo unberührt bleiben. Darum liegen die nutzbaren
Workflows unter `.github/workflows/hamburg-*.yml` im Repo-Root (GitHub erkennt
nur dort Workflows) und zeigen per `working-directory` in diesen Ordner.

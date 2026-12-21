# ⚓ Hamburg Local Hub

Automatischer Portal-Prototyp für lokale Informationen in Hamburg und der Region:
Nachrichten, Veranstaltungen, Polizei & Warnungen, Verkehr, Kultur, Sport,
Leben in der Region und Stadtentwicklung – gesammelt aus öffentlichen
RSS-Quellen, ohne Serverkosten (GitHub Actions + GitHub Pages).

> **Status:** MVP mit Demo-Daten. Die enthaltenen Einträge stammen aus lokalen
> Test-Fixtures (`tests/fixtures/`) und sind im Portal per Banner als
> Demo-Daten gekennzeichnet. Der Live-Abruf startet per GitHub Actions
> nach dem Merge auf `main` – ein kaputter Feed stoppt dabei nie die Seite.

> **Ablage:** Das Projekt liegt als Unterordner `hamburg-local-hub/` im Repo
> `LL`. Die nutzbaren Workflows stehen deshalb in `.github/workflows/hamburg-*.yml`
> im Repo-Root. Siehe `docs/DEPLOYMENT.md` (inkl. Hinweis zur Pages-Site).

## Schnellstart (lokal)

Python-Pipeline (Demo gegen Fixtures + Tests):

```bash
cd hamburg-local-hub
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest

python scripts/fetch_rss.py --use-fixtures   # Demo-Einträge erzeugen
python -m pytest -q                          # Tests
python scripts/validate.py --strict          # Schema-Check
```

Nur fällige Quellen live abrufen (wie im Zeitplan):

```bash
python scripts/fetch_rss.py            # Intervall-Logik aus source-status.json
python scripts/fetch_rss.py --force    # alle aktivierten Quellen sofort
python scripts/fetch_rss.py --source ndr_hamburg --force
```

Frontend:

```bash
npm ci
npm run dev        # http://localhost:4321
npm run build      # Produktions-Build nach dist/
```

## Was enthalten ist

- **Pipeline (Python):** `fetch_rss` → `normalize` → `deduplicate` → `validate`
  → `build_database`; statisches Geo-Matching über `config/districts.json`
  (7 Hamburger Bezirke + Orte der Region). Fehlende Orte bleiben `null`.
- **Daten:** `data/items.json` (eine Datei, versioniert), `data/source-status.json`,
  `data/manual.json` für manuelle Einträge (Format: `schemas/item.schema.json`).
- **Portal (Astro):** Startseite mit 9 Layouts (Newsroom, Dashboard, Magazine,
  Community, Map First, Timeline, Directory, Compact Feed, Kalender) und 8 Farbthemen –
  umschaltbar im Kopfbereich, gespeichert in `localStorage`.
  8 Bereichsseiten + **Kalender-Seite** (`/kalender`, Monatskalender mit Tagesdetails –
  echtes Veranstaltungsdatum farbig, nur Veröffentlichungsdatum gestrichelt) +
  Quellen-Status-Seite + Transparenz-Seite, Leaflet-Karte (OpenStreetMap),
  Filter nach Stichwort/Region/Quelle.
  **Interne Detailseiten:** Jeder Eintrag hat seine eigene Seite (`/eintrag/<id>`) –
  Titel- und Kalender-Links führen immer dorthin (funktioniert auch im
  Preview-iframe, wo externe `_blank`-Links blockiert werden); von dort geht es
  per Button zur Originalquelle. Einträge sind nach Quelle gruppiert:
  Quellen-Detailseiten (`/quelle/<id>`), „Nach Quelle“-Kacheln auf der Startseite,
  Gruppierung auf `/quellen` sowie Quellen-Filter in Kalender und Bereichen.
  Aktuell 33 konfigurierte Quellen (davon 32 mit Demo-Einträgen; Kandidaten siehe `docs/SOURCES.md`).
  Das Portal zeigt den gesamten Verlauf (aktuelle + archivierte Einträge, letztere mit Archiv-Badge);
  die Zeitung wählt man über das Quellen-Menü im Kopfbereich. Detailseiten zeigen alle Angaben aus dem RSS-Feed
  und das Bild aus dem Feed (direkt vom Quellserver geladen, nicht kopiert).
- **Automatisierung:** Alle 15 Minuten prüft GitHub Actions, welche Quellen
  fällig sind (Intervalle in `config/sources.json`), aktualisiert die Daten
  per Bot-Commit (`[skip ci]`) und deployt die Seite.

## Konfiguration ohne Code

| Datei | Zweck |
|---|---|
| `config/sources.json` | Quellen, Intervalle, Standard-Kategorie, an/aus |
| `config/categories.json` | Die 8 Bereiche inkl. Stichworte für die Klassifizierung |
| `config/districts.json` | Bezirke/Orte mit Aliassen + Koordinaten |
| `config/regions.json` | Regionen (Hamburg, Nord, West, Süd, Ost, Umland) |
| `config/schedules.json` | Erläuterung des 15-Minuten-Checkers |
| `config/retention.json` | Wie lange Einträge pro Bereich bleiben |

Neue Quelle deaktivieren? `enabled: false` setzen. Neuer Ort? Eintrag in
`districts.json` ergänzen. Fertig.

## Ehrliche Daten (Designprinzip)

Status pro Eintrag: `official` (amtliche Quelle), `source_only` (unverändert
aus dem Feed), `incomplete` (Angaben fehlen), `expired`. Es gibt bewusst kein
„verified“ (ein Bot kann nichts redaktionell prüfen) und keine erfundene
Region: Fehlt der Ort im Feed, steht „Region nicht angegeben“.

## Dokumentation

- `docs/ARCHITECTURE.md` – Aufbau & Entscheidungen
- `docs/DATA_SCHEMA.md` – Felder, Status, Retention
- `docs/SOURCES.md` – Quellenliste, Phase-0-Prüfung
- `docs/TESTING.md` – Tests ausführen & Kriterien
- `docs/DEPLOYMENT.md` – GitHub Pages einrichten (inkl. Warnungen)
- `docs/ROADMAP.md` – nächste Schritte

## Grenzen des MVP

Statisches Hosting (keine Konten/Kommentare), keine eingebetteten Fremdbilder
(Rechte), Verkehr/Sport/Stadtentwicklung noch ohne dedizierte Quelle
(Bereichsseiten zeigen „in Vorbereitung“), GitHub-Zeitpläne können sich verzögern.
Kein Notfallkanal: **110 / 112** wählen.

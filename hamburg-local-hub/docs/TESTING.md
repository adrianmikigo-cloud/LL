# Tests & Qualität

## Lokal ausführen

```bash
cd hamburg-local-hub
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest

python -m pytest -q                      # 24 Tests
node --test tests/calendar.test.mjs      # Kalender-Logik (5 Tests)
python scripts/fetch_rss.py --use-fixtures   # Pipeline gegen Fixtures laufen lassen
python scripts/validate.py --strict      # Daten gegen Schema prüfen
npm ci && npm run build                  # Frontend-Build muss grün sein
```

## Was getestet wird

| Bereich | Datei | Prüft |
|---|---|---|
| RSS-Parser | `tests/test_rss.py` | Fixture parsen, Datum/Titel/Description extrahieren, kaputter Feed → Fehler statt Exception, Due-Logik der Intervalle |
| Normalisierung | `tests/test_normalize.py` | HTML-Stripping, URL-Kanonisierung, Orts-Matching (inkl. Umlaut-Faltung), Kategorie-Override nur für News, Statusregeln |
| Deduplizierung | `tests/test_deduplicate.py` | Gleiche URL, gleicher normalisierter Titel quer über Quellen, Live ersetzt Fixture |
| Schema & Retention | `tests/test_schema.py` | Gültige/ungültige Items (Enum, Format, Extra-Felder), Seed-Daten valide, Prune (abgelaufen/alte Alerts/Event vorbei) |
| Kalender-Logik | `tests/calendar.test.mjs` (Node) | Berliner Datumswechsel, Event- vs. Publikationsdatum, Monatsraster ab Montag, Startmonat = jüngster Eintrag |

Live-Feeds werden **nicht** in Unit-Tests gerufen (flaky, netzabhängig).
Stattdessen: Fixtures in `tests/fixtures/` (je Source eine XML-Datei,
`elbe_wochenblatt.xml` ist absichtlich kaputt).

## Sichtprüfung (vor Merge)

- [ ] `npm run build` grün, alle 8 Bereichsseiten + Quellen + Über-uns vorhanden
- [ ] Startseite mobil lesbar (Breite ~390 px), keine horizontale Scrollzone
- [ ] Tastaturfokus sichtbar, Kontraste im Default-Theme ausreichend
- [ ] Bereich ohne Einträge zeigt „wird vorbereitet“ statt Fehlerseite
- [ ] Quellen-Seite zeigt Status/Fehler jeder Quelle
- [ ] Demo-Banner sichtbar, solange `content_origin: fixture` Einträge existieren

## CI

`.github/workflows/hamburg-tests.yml` (Repo-Root) führt bei Push/PR auf
`hamburg-local-hub/**` aus: pytest + Schema-Validierung + Astro-Build.

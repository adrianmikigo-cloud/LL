# Roadmap

## Phase 0 – Quellen verifizieren ✅ (Code) / ☐ (live)
- [x] Pipeline gegen Fixture-Feeds getestet (inkl. absichtlich kaputtem Feed)
- [ ] Alle 10 Start-URLs von GitHub Actions aus testen (HTTP-Status, XML, Daten)
- [x] Presseportal Dienststelle 6337 als „Polizei Hamburg“ bestätigt (Recherche; Live-Check aus Actions noch offen)
- [x] Weitere Kandidaten-Quellen angelegt (HSV, HOCHBAHN, hvv, Elbphilharmonie, SHZ, Altona Info, Hamburg.de) + FC-St.-Pauli-RSS bestätigt – Live-URLs in Phase 0 verifizieren
- [ ] Elbe-Wochenblatt-URL prüfen, ggf. deaktivieren/ersetzen
- [ ] Defekte Quellen in `config/sources.json` auf `enabled: false`

## Phase 1 – MVP live
- [x] Python-Pipeline (Fetch/Normalize/Dedupe/Validate/Retention)
- [x] Astro-Portal: 8 Bereiche, 8 Layouts, 8 Themes, Karte (Leaflet/OSM)
- [x] Quellen-Status-Seite, Tests + CI
- [x] Workflows für Collection + Deployment
- [ ] Pages-Source auf „GitHub Actions“ stellen, ersten Live-Lauf auf `main` ausführen
- [ ] Demo-Banner verschwindet mit ersten Live-Daten (automatisch)

## Phase 2 – Abdeckung vervollständigen
- [ ] Eigene Quellen für Verkehr (z. B. HVV), Sport (regionale Vereine), Stadtentwicklung (Stadt Hamburg)
- [ ] Event-Daten strukturiert auslesen, falls Feeds sie liefern (Daten/Ende/Adressen)
- [ ] Stadtteil-Ebene Hamburg verfeinern (Stadtteile statt nur Bezirke)
- [ ] Optionale Bilder mit geklärter Lizenz (nur freigegebene Quellen)

## Phase 3 – Komfort
- [ ] Erweiterte Filter auf der Startseite (Datum/Region), Suche über alle Bereiche
- [ ] „Nur mit Region“, „Nur amtlich“ Schnellfilter
- [ ] Newsletter/RSS-Output des Portals selbst (eigener Feed der kuratierten_items)
- [ ] Performance- und A11y-Audit (Lighthouse), i18n DE/PL falls gewünscht

## Später / nur bei Bedarf
- Nutzerkonten/Favoriten, Kommentare (erfordert Backend > GitHub Pages)
- Datenbank-Migration (SQLite/Postgres), sobald Datenmenge oder Echtzeit es erfordert
- Push-Alerts (erfordern Drittdienst oder E-Mail-Setup außerhalb von Pages)

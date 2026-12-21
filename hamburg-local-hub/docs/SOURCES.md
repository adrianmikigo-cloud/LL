# Quellen

Konfiguration: `config/sources.json`. Jede Quelle hat `default_category`,
`interval_minutes`, `official` (nur amtliche Stellen) und `enabled`.
Ausschalten geht durch `enabled: false` – kein Code nötig.

## Startquellen (vom Projektauftrag vorgegeben)

| ID | Quelle | Kategorie | Intervall | Hinweis |
|---|---|---|---|---|
| `ndr_hamburg` | NDR Hamburg | Nachrichten | 30 Min. | Basis, verlässliche Daten |
| `abendblatt_hamburg` | Hamburger Abendblatt | Nachrichten | 30 Min. | Oft Paywall/Teaser |
| `kultur_hamburg_veranstaltungen` | Kultur-Hamburg Veranstaltungen | Veranstaltungen | 60 Min. | Wichtigste Event-Quelle |
| `kultur_hamburg_kurse` | Kultur-Hamburg Kurse | Kultur | 60 Min. | Kurse/Workshops |
| `presseportal_polizei_hamburg` | Polizei Hamburg via Presseportal (`dienststelle_6337`) | Polizei | 15 Min. | **Dienststellen-ID in Phase 0 verifizieren**; Duplikate werden entfernt |
| `mopo_hamburg` | MOPO | Nachrichten | 30 Min. | |
| `hamburg1` | HAMBURG1 | Nachrichten | 30 Min. | |
| `eimsbuetteler_nachrichten` | Eimsbütteler Nachrichten | Nachrichten (Stadtteil) | 60 Min. | Hyperlokal |
| `elbe_wochenblatt` | Elbe Wochenblatt | Nachrichten | 60 Min. | Fragiler URL – in Phase 0 prüfen, ggf. deaktivieren |
| `hinz_und_kunzt` | Hinz & Kunzt | Leben | 60 Min. | Soziales Magazin |

## Bereiche ohne dedizierte Quelle (MVP)

`verkehr`, `sport` und `stadtentwicklung` haben in der Startkonfiguration keine
eigene Quelle. Sie füllen sich nur über Stichwort-Klassifizierung aus
Nachrichten-Quellen – die Bereichsseiten zeigen dann ehrlich einen
„in Vorbereitung“-Zustand statt leer zu wirken. Nächste Kandidaten (Phase: Ausbau):
HVV-Verkehrsmeldungen, offizielle Polizei-/Stadt-Pressemitteilungen, Sportvereine
der Region.

## Phase 0: Quellen verifizieren (vor erstem Live-Lauf)

Für jede URL prüfen: HTTP 200 von GitHub-Actions-IPs, gültiges XML/RSS,
vorhandene `pubDate`-Werte, keine Bot-Blockade (403/Cloudflare).
Ergebnis pro Quelle im Pull Request festhalten; defekte Quellen auf
`enabled: false` setzen, statt die Pipeline zu gefährden.
Der Live-Status ist jederzeit auf der Seite **Quellen & Status** sichtbar
(`data/source-status.json`).

## Regeln

- Nur Titel + kurzer Teaser, immer Link aufs Original, keine Bilder-Hotlinks im MVP.
- Keine Quellen, deren Nutzungsbedingungen Scraping/Republishing verbieten.
- Fällt ein Feed aus, wird er nicht „repariert“ durch erfundene Daten – Status = Fehler anzeigen.

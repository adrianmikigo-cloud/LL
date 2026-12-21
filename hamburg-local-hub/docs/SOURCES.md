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
| `presseportal_polizei_hamburg` | Polizei Hamburg via Presseportal (`dienststelle_6337`) | Polizei | 15 Min. | Dienststelle 6337 = Polizei Hamburg (per Recherche bestätigt); Duplikate werden entfernt |
| `mopo_hamburg` | MOPO | Nachrichten | 30 Min. | |
| `hamburg1` | HAMBURG1 | Nachrichten | 30 Min. | |
| `eimsbuetteler_nachrichten` | Eimsbütteler Nachrichten | Nachrichten (Stadtteil) | 60 Min. | Hyperlokal |
| `elbe_wochenblatt` | Elbe Wochenblatt | Nachrichten | 60 Min. | Fragiler URL – in Phase 0 prüfen, ggf. deaktivieren |
| `hinz_und_kunzt` | Hinz & Kunzt | Leben | 60 Min. | Soziales Magazin |

## Neu hinzugefügt (Kandidaten mit Fixtures, Phase-0-Verifizierung offen)

Diese Quellen sind in `config/sources.json` aktiv, haben lokale Fixture-Einträge
für das Demo und sind in der Quellen-Übersicht nach Quelle sortiert sichtbar
(`/quellen` + Detailseiten `/quelle/<id>`). Ihre Live-URL ist ein Kandidat,
bis Phase 0 sie bestätigt – bis dahin zeigt der Status ehrlich „Fehler“.

| ID | Quelle | Kategorie | Intervall | Stand |
|---|---|---|---|---|
| `fc_st_pauli` | FC St. Pauli – News (`fcstpauli.com/rss`) | Sport | 60 Min. | RSS per Katalog bestätigt |
| `hsv_hamburg` | HSV – Hamburger SV News | Sport | 60 Min. | Kandidat (News-Seite) |
| `hochbahn_presse` | HOCHBAHN Pressemitteilungen | Verkehr | 60 Min. | Kandidat (Presseseite existiert) |
| `hvv_meldungen` | hvv Aktuelle Meldungen | Verkehr | 30 Min. | Kandidat (Meldungsseite) |
| `elbphilharmonie` | Elbphilharmonie & Laeiszhalle | Kultur | 60 Min. | Kandidat (Programmseite) |
| `shz_pinneberg` | SHZ Pinneberg/Schenefeld | Nachrichten | 60 Min. | Kandidat (RSS-Angebot bekannt, URL offen) |
| `altona_info` | Altona Info | Leben | 60 Min. | Kandidat (`/feed/`) |
| `hamburg_de_presse` | Hamburg.de Pressemitteilungen | Stadtentwicklung | 60 Min. | Kandidat (amtlich) |

## Bereiche ohne dedizierte Quelle (MVP)

Inzwischen haben auch `verkehr` (HOCHBAHN/hvv-Kandidaten), `sport` (HSV und
FC St. Pauli) und `stadtentwicklung` (Hamburg.de-Kandidat) dedizierte Quellen –
deren Live-Feed-URLs sind aber noch **Kandidaten** (siehe Tabelle oben).
Bis zur Phase-0-Bestätigung füllen sich die Bereiche zusätzlich über die
Stichwort-Klassifizierung aus Nachrichten-Quellen. Bereichsseiten ohne Einträge
zeigen weiterhin ehrlich einen „in Vorbereitung“-Zustand statt leer zu wirken.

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

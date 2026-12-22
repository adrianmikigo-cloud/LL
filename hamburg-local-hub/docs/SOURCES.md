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
| `ln_stormarn` | Lübecker Nachrichten – Stormarn | Nachrichten | 60 Min. | Kandidat (Lokalseite) |
| `stader_tageblatt` | Stader Tageblatt | Nachrichten | 60 Min. | Kandidat (Lokalseite) |
| `altona93` | Altona 93 | Sport | 60 Min. | Kandidat (`/feed/`) |
| `zeit_hamburg` | ZEIT Hamburg | Nachrichten | 60 Min. | Kandidat (Newsfeed-Muster) |
| `hamburg_towers` | Hamburg Towers | Sport | 60 Min. | Kandidat (`/feed/`) |
| `thalia_theater` | Thalia Theater | Kultur | 60 Min. | Kandidat (`/feed/`) |
| `kampnagel` | Kampnagel | Kultur | 60 Min. | Kandidat (`/feed/`) |
| `hamburger_kunsthalle` | Hamburger Kunsthalle | Kultur | 60 Min. | Kandidat (`/feed/`) |
| `ln_bergedorf` | Lübecker Nachrichten – Bergedorf | Nachrichten | 60 Min. | Kandidat (Lokalseite) |
| `winsener_anzeiger` | Winsener Anzeiger | Nachrichten | 60 Min. | Kandidat (`/feed/`) |
| `radio_hamburg` | Radio Hamburg | Nachrichten | 30 Min. | Kandidat (`/feed/`) |
| `bild_hamburg` | Bild Hamburg | Nachrichten | 30 Min. | Kandidat (Regional-RSS) |
| `ndr_kultur` | NDR Kultur | Kultur | 60 Min. | Kandidat (Kultur-RSS) |
| `fink_hamburg` | FINK – Das Hamburg Magazin | Kultur | 60 Min. | Kandidat (`/feed/`) |
| `hamburg_de_veranstaltungen` | Hamburg.de – Veranstaltungen | Veranstaltungen | 60 Min. | Kandidat (amtlich, `/feed/`) |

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

<!-- SOURCE_COUNTS_START -->
## Aktuelle Zählung (Demo-Stand, Fixtures)

**840 Einträge als Verlauf im Portal** (765 aktuell in der Live-Liste, 75 ältere im Archiv – beide bleiben sichtbar, Archiv-Einträge sind mit Badge „Archiv“ markiert) aus 32 Quellen mit Einträgen (von 33 konfigurierten). Wird aus `data/items.json` + `data/archive.json` generiert; der Live-Betrieb ersetzt diese Werte. Im Portal wählt man die Zeitung über das **Quellen-Menü** im Kopfbereich oder auf der Quellen-Seite. Einträge mit Bild aus dem Feed zeigen das Foto in der Detailseite und als Miniatur auf der Karte (im Demo-Stand haben alle Einträge ein Demo-Bild; live zählt nur, was der jeweilige Feed liefert).

| Quelle | Kategorie | Einträge aktuell | Archiviert | Gesamt |
|---|---|---|---|---|
| NDR Hamburg (`ndr_hamburg`) | Nachrichten | 33 | 5 | 38 |
| Polizei Hamburg (Presseportal) (`presseportal_polizei_hamburg`) | Polizei & Warnungen | 31 | 5 | 36 |
| Kultur-Hamburg – Veranstaltungen (`kultur_hamburg_veranstaltungen`) | Veranstaltungen | 34 | 1 | 35 |
| MOPO – Hamburger Morgenpost (`mopo_hamburg`) | Nachrichten | 29 | 4 | 33 |
| Hamburger Abendblatt (`abendblatt_hamburg`) | Nachrichten | 29 | 3 | 32 |
| Eimsbütteler Nachrichten (`eimsbuetteler_nachrichten`) | Nachrichten | 28 | 3 | 31 |
| HAMBURG1 (`hamburg1`) | Nachrichten | 28 | 3 | 31 |
| Hinz & Kunzt (`hinz_und_kunzt`) | Leben in der Region | 28 | 3 | 31 |
| Kultur-Hamburg – Kurse (`kultur_hamburg_kurse`) | Kultur | 29 | 2 | 31 |
| Elbphilharmonie & Laeiszhalle (`elbphilharmonie`) | Kultur | 30 | 0 | 30 |
| FC St. Pauli – News (`fc_st_pauli`) | Sport | 27 | 3 | 30 |
| HOCHBAHN – Pressemitteilungen (`hochbahn_presse`) | Verkehr | 27 | 3 | 30 |
| Hamburg.de – Pressemitteilungen (`hamburg_de_presse`) | Stadtentwicklung | 29 | 1 | 30 |
| SHZ – Pinneberg/Schenefeld (`shz_pinneberg`) | Nachrichten | 27 | 3 | 30 |
| hvv – Aktuelle Meldungen (`hvv_meldungen`) | Verkehr | 27 | 3 | 30 |
| Altona Info (`altona_info`) | Leben in der Region | 26 | 3 | 29 |
| HSV – Hamburger SV News (`hsv_hamburg`) | Sport | 26 | 3 | 29 |
| Altona 93 (`altona93`) | Sport | 22 | 3 | 25 |
| Hamburg Towers (`hamburg_towers`) | Sport | 22 | 3 | 25 |
| Stader Tageblatt (`stader_tageblatt`) | Nachrichten | 22 | 3 | 25 |
| ZEIT Hamburg (`zeit_hamburg`) | Nachrichten | 22 | 3 | 25 |
| Lübecker Nachrichten – Stormarn (`ln_stormarn`) | Nachrichten | 21 | 3 | 24 |
| Hamburger Kunsthalle (`hamburger_kunsthalle`) | Kultur | 20 | 0 | 20 |
| Kampnagel (`kampnagel`) | Kultur | 20 | 0 | 20 |
| Lübecker Nachrichten – Bergedorf (`ln_bergedorf`) | Nachrichten | 17 | 3 | 20 |
| Radio Hamburg (`radio_hamburg`) | Nachrichten | 17 | 3 | 20 |
| Thalia Theater (`thalia_theater`) | Kultur | 20 | 0 | 20 |
| Winsener Anzeiger (`winsener_anzeiger`) | Nachrichten | 17 | 3 | 20 |
| Bild Hamburg (`bild_hamburg`) | Nachrichten | 12 | 3 | 15 |
| FINK – Das Hamburg Magazin (`fink_hamburg`) | Kultur | 15 | 0 | 15 |
| Hamburg.de – Veranstaltungen (`hamburg_de_veranstaltungen`) | Veranstaltungen | 15 | 0 | 15 |
| NDR Kultur (`ndr_kultur`) | Kultur | 15 | 0 | 15 |
| Elbe Wochenblatt (`elbe_wochenblatt`) | Nachrichten | 0 | 0 | 0 |
| **Gesamt** | | **765** | **75** | **840** |

<!-- SOURCE_COUNTS_END -->

## Regeln

- Nur Titel + kurzer Teaser, immer Link aufs Original, keine Bilder-Hotlinks im MVP.
- Keine Quellen, deren Nutzungsbedingungen Scraping/Republishing verbieten.
- Fällt ein Feed aus, wird er nicht „repariert“ durch erfundene Daten – Status = Fehler anzeigen.

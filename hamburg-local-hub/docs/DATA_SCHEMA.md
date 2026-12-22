# Datenschema

JSON-Schema: `schemas/item.schema.json` (Draft 2020-12, `additionalProperties: false`).

| Feld | Bedeutung |
|---|---|
| `id` | Stabil: `<source_id>-<sha1(kanonische URL)[:16]>` |
| `title` | Bereinigt, max. 300 Zeichen |
| `description` | Bereinigter Teaser (kein HTML), max. 500 Zeichen – **kein Volltext** |
| `category` | `nachrichten`, `veranstaltungen`, `polizei`, `verkehr`, `kultur`, `sport`, `leben`, `stadtentwicklung` |
| `subcategory` | Optional aus der Quellen-Konfiguration |
| `location`, `region`, `lat`, `lng` | Aus `config/districts.json` gematcht, sonst `null` (nie erfunden) |
| `published_at` | Aus dem Feed (UTC, ISO-8601), sonst `null` |
| `updated_at` | Aktualisierungszeit aus dem Feed (<updated>), sonst `null` |
| `author` | Autor/Creator aus dem Feed, sonst `null` |
| `guid` | GUID/id des Eintrags, wie ihn die Quelle vergibt, sonst `null` |
| `tags` | Kategorien/Schlagworte des Eintrags aus dem Kanal (<category>), max. 10 |
| `event_start`, `event_end` | Nur wenn der Feed sie strukturiert liefert, sonst `null` |
  Zusätzlich wird für Event-Kategorien (veranstaltungen/kultur/sport) ein ausdrückliches Datum aus Titel/Teaser erkannt (z. B. 'Di. 22.12. · 18:30 Uhr', '5. Januar 2027') und als event_start (Europe/Berlin → UTC) gespeichert – Grundlage der Zukunfts-Sortierung (/termine).
| `address`, `price` | Optional, aktuell i. d. R. `null` |
| `image_url` | Bild aus dem Feed (media/enclosure); wird auf der Detailseite und als Karten-Miniatur **direkt vom Server der Quelle** geladen (nicht kopiert, mit Fallback ohne Bild bei Blockade). Rechte bleiben bei der Quelle. |
| `image_credit` | Bildnachweis/Copyright aus dem Feed (`media:credit`), sonst `null` |
| `content_text` | Volltext des Eintrags aus dem Feed (`content:encoded`, sonst `summary`), HTML entfernt, Absätze erhalten (max. 20.000 Zeichen); wird auf der Detailseite unter „Text aus dem Feed“ angezeigt, wenn er vom Teaser abweicht |
| `images[]` | Alle Bilder des Eintrags (media:content, Bild-Enclosures, Thumbnails), per URL dedupliziert, je mit `url`, `credit`, `width`, `height`; die Detailseite zeigt eine Galerie aller weiteren Bilder (direkt vom Quellserver geladen) |
| `image_width`/`image_height` | Maße des Hauptbilds aus dem Feed (`media:width/height`), sonst `null` |
| `authors[]` | Alle Autorinnen/Autoren und Mitwirkenden aus dem Feed (Atom `authors`/`contributors`), sonst `[author]` oder leer |
| `comments_url` | Kommentar-URL aus dem Feed (`<comments>`), sonst `null` |
| `rights` | Rechte-/Copyright-Angabe des Eintrags aus dem Feed (`<rights>`), sonst `null` |
| `source_title` | Syndication-Quelle des Eintrags aus dem Feed (`<source>`), sonst `null` |
| `enclosures[]` | Nicht-Bild-Anhänge (Audio/Video/Dateien) mit `url`, `type`, `length` |
| `lat`/`lng` (Priorität) | Geo-Koordinaten direkt aus dem Feed (`geo:lat/lon`, `georss:point`) haben Vorrang vor der Text-Zuordnung über `districts.json` |
| `language` | `de` |
| `source_id`, `source_name`, `source_url` | Herkunft; URL ist kanonisiert (Tracking-Parameter entfernt) |
| `fetched_at` | Zeitpunkt des Abrufs (UTC) |
| `expires_at` | `fetched_at` + Retention der Kategorie (siehe `config/retention.json`) bzw. `event_end` |
| `content_origin` | `rss`, `api`, `manual` oder `fixture` (Demo/Test) |
| `content_hash` | SHA1(Titel + kanonische URL) für Deduplizierung |
| `status` | `official` (amtliche Quelle), `source_only`, `incomplete`, `expired` |

**Bewusst kein `verified`:** Ein automatisches System kann nichts redaktionell
prüfen. `rejected` ist kein gespeicherter Status – abgelehnte Einträge werden
gezählt/gemeldet, aber nicht persistiert.

## Kategorie-Zuordnung

1. Die Kategorie der Quelle (`default_category`) ist das Primärsignal.
2. Nur bei Nachrichten-Quellen dürfen starke Titel-Stichworte aus
   `config/categories.json` (`keywords_de`) in `verkehr`, `sport`,
   `stadtentwicklung`, `veranstaltungen`, `kultur` oder `leben` umklassifizieren.

## Retention (Standardwerte, `config/retention.json`)

Nachrichten 30 Tage, Polizei/Verkehr 7 Tage, Veranstaltungen/Kultur 60 Tage,
Sport/Leben 30 Tage, Stadtentwicklung 90 Tage, max. 5000 Einträge in der Live-Liste.
Zusätzlich gilt: Veranstaltungen mit `event_end` in der Vergangenheit fallen raus,
und für alle Kategorien entscheidet auch das `published_at`-Alter (Retention ab
Publikation, Events mit zukünftigem `event_start` ausgenommen).

**Archivierung statt Löschen:** Einträge, die aus der Live-Liste fallen, werden
in `data/archive.json` übernommen (dedupliziert per `id`, neueste zuerst,
max. `archive_max_items` = 10000 aus `config/retention.json`).
Das Portal zeigt **Live- und Archiv-Einträge gemeinsam als Gesamtverlauf**
(archivierte Einträge mit Badge „Archiv“, inklusive Detailseiten) – es wird
nichts ausgeblendet, nur als älter gekennzeichnet. Die Archivseite `/archiv`
zeigt den Archiv-Bestand gruppiert nach Quelle.

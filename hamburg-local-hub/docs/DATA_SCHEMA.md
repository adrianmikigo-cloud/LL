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
| `event_start`, `event_end` | Nur wenn der Feed sie strukturiert liefert, sonst `null` |
| `address`, `price` | Optional, aktuell i. d. R. `null` |
| `image_url` | Wird gespeichert, aber im MVP **nicht** eingebunden (Rechteklärung ausstehend) |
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

Nachrichten 14 Tage, Polizei/Verkehr 3 Tage, Veranstaltungen/Kultur 60 Tage,
Sport/Leben 30 Tage, Stadtentwicklung 90 Tage, max. 600 Einträge gesamt.
Zusätzlich gilt: Veranstaltungen mit `event_end` in der Vergangenheit fallen raus,
und für alle Kategorien entscheidet auch das `published_at`-Alter (Retention ab
Publikation, Events mit zukünftigem `event_start` ausgenommen).

**Archivierung statt Löschen:** Einträge, die aus der Live-Liste fallen, werden
in `data/archive.json` übernommen (dedupliziert per `id`, neueste zuerst,
max. `archive_max_items` = 2000 aus `config/retention.json`). Die Archivseite
`/archiv` zeigt Bestand und Gruppierung nach Quelle.

"""Deduplizierung: gleiche ID, gleiche kanonische URL, gleicher Content-Hash
oder gleicher normalisierter Titel (quellübergreifend).

Priorität bei Duplikaten: official/manual/rss vor fixture, dann neuere Einträge.
"""
from __future__ import annotations

import re
import unicodedata


def normalize_title(title: str) -> str:
    text = unicodedata.normalize("NFKD", (title or "").lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.replace("ß", "ss")
    text = re.sub(r"[^a-z0-9äöü]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


_ORIGIN_RANK = {"manual": 0, "rss": 1, "api": 1, "fixture": 3}


_OPTIONAL_FIELDS = ("image_credit", "author", "image_url", "updated_at", "guid", "event_start", "lat", "lng", "tags")


def _fetched_ts(item: dict) -> float:
    raw = item.get("fetched_at") or ""
    try:
        from datetime import datetime
        return datetime.fromisoformat(str(raw).replace("Z", "+00:00")).timestamp()
    except Exception:
        return 0.0


def _field_present(item: dict, key: str) -> bool:
    val = item.get(key)
    if not val:
        return False
    if key == "image_credit":
        # Platzhalter-Kredite ("---" aus aelteren Laeufen) nicht mitzaehlen,
        # damit der frisch geholte Eintrag ohne diesen Muell gewinnt.
        return bool(str(val).strip().strip("-–—/. "))
    return True


def _rank(item: dict) -> tuple:
    # Tiebreaker: vollständigere Datensätze gewinnen (z. B. frisch geholte
    # Einträge mit Bildnachweis schlagen den gespeicherten Bestand ohne);
    # danach entscheidet Aktualität (jüngerer Abruf gewinnt).
    completeness = sum(1 for k in _OPTIONAL_FIELDS if _field_present(item, k))
    return (
        0 if item.get("status") == "official" else 1,
        _ORIGIN_RANK.get(item.get("content_origin", "rss"), 2),
        -completeness,
        -_fetched_ts(item),
    )


def deduplicate(items: list[dict]) -> tuple[list[dict], list[dict]]:
    """Gibt (behaltene Eintraege, entfernte Duplikate) zurueck.

    Die entfernten Duplikate werden vom Aufrufer ins Archiv uebernommen –
    kein Eintrag geht verloren, auch wenn sich der Sieger eines Duplikat-
    Konflikts zwischen Laeufen aendert (z. B. gleicher Artikel aus einer
    neuen Quelle, die den alten Bestand verdrängt).
    """
    kept: list[dict] = []
    by_key: dict[str, dict] = {}
    removed_items: list[dict] = []

    def keys(item: dict) -> list[str]:
        ks = []
        if item.get("id"):
            ks.append(f"id:{item['id']}")
        if item.get("source_url"):
            ks.append(f"url:{item['source_url']}")
        if item.get("content_hash"):
            ks.append(f"hash:{item['content_hash']}")
        title_key = normalize_title(item.get("title", ""))
        if title_key:
            ks.append(f"title:{title_key}")
        return ks

    for item in items:
        item_keys = keys(item)
        conflict = next((by_key[k] for k in item_keys if k in by_key), None)
        if conflict is None:
            kept.append(item)
            for k in item_keys:
                by_key[k] = item
            continue
        # Besseren Eintrag behalten (z. B. Live-RSS statt Fixture mit gleichem Titel);
        # der Verlierer wandert spaeter ins Archiv statt zu verschwinden.
        if _rank(item) < _rank(conflict):
            removed_items.append(conflict)
            kept[kept.index(conflict)] = item
            for k in keys(conflict):
                by_key.pop(k, None)
            for k in item_keys:
                by_key[k] = item
        else:
            removed_items.append(item)
    return kept, removed_items

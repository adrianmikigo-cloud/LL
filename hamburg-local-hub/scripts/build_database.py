#!/usr/bin/env python3
"""Baut die finale items.json: manuelle Einträge übernehmen, abgelaufene
Einträge entfernen (Retention/Event-Ende), deduplizieren, validieren, sortieren.

Wird in der Pipeline nach fetch_rss.py ausgeführt (idempotent) und kann
eigenständig laufen:  python3 scripts/build_database.py [--strict]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from deduplicate import deduplicate  # noqa: E402
from validate import load_json, make_validator, validate_items  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
_EVENT_CATEGORIES = {"veranstaltungen", "kultur", "sport"}


def _parse_iso(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def _trim_item(item: dict) -> dict:
    """Portal-Regel: nur Hauptbild + erste 400 Zeichen Text (idempotent,
    gilt auch fuer bereits gespeicherte Eintraege und das Archiv)."""
    for field in ("content_text", "description"):
        val = item.get(field)
        if isinstance(val, str) and len(val) > 400:
            item[field] = val[:400].rstrip()
    imgs = item.get("images") or []
    main_url = item.get("image_url")
    chosen = ([im for im in imgs if isinstance(im, dict) and im.get("url") == main_url][:1]
              if main_url else list(imgs[:1]))
    if not chosen and main_url:
        chosen = [{"url": main_url, "credit": item.get("image_credit"),
                   "width": item.get("image_width"), "height": item.get("image_height")}]
    item["images"] = chosen
    if not item.get("image_url") and chosen:
        item["image_url"] = chosen[0].get("url")
    return item


def prune_items(items: list[dict], now: datetime, retention_days: dict, default_days: int) -> tuple[list[dict], int]:
    kept, removed = [], 0
    for item in items:
        expires = _parse_iso(item.get("expires_at"))
        if expires and expires < now:
            removed += 1
            continue
        if item.get("category") in _EVENT_CATEGORIES:
            end = _parse_iso(item.get("event_end"))
            if end and end < now:
                removed += 1
                continue
        # Publikations-Alter: Retention gilt ab published_at (nicht erst ab Abruf).
        # Ausnahme: Events mit zukünftigem event_start bleiben auch bei alter Meldung sichtbar.
        category = item.get("category")
        event_start = _parse_iso(item.get("event_start"))
        future_event = category in _EVENT_CATEGORIES and event_start and event_start >= now
        if not future_event:
            published = _parse_iso(item.get("published_at"))
            days = retention_days.get(category, default_days)
            if published and (now - published).days > days:
                removed += 1
                continue
        kept.append(item)
    return kept, removed


def sort_items(items: list[dict]) -> list[dict]:
    def key(item):
        return (
            0 if item.get("published_at") else 1,
            item.get("published_at") or "",
            item.get("fetched_at") or "",
        )
    return sorted(items, key=key, reverse=True)


def build(items: list[dict], manual: list[dict], *, now, retention: dict,
          validator, archive: list[dict] | None = None) -> tuple[list[dict], dict, list[dict]]:
    """Gibt (live_items, stats, archive_items) zurück.

    Kein Eintrag geht verloren: Abgelaufene Einträge, Duplikat-Verlierer und
    Überlauf über dem Live-Cap werden in die Archivliste übernommen
    (data/archive.json, neueste zuerst, gedeckelt über
    retention['archive_max_items']). Nur schema-ungültige Einträge fallen weg
    (sie waren nie gültige Portal-Einträge) – der Daten-Audit meldet sie,
    falls sie zuvor gültig im Bestand waren.
    """
    default_days = int(retention.get("default_days", 14))
    retention_days = {k: int(v) for k, v in retention.get("retention_days_by_category", {}).items()}

    merged = list(manual) + list(items)
    for _it in merged:
        _trim_item(_it)
    deduped, removed_items = deduplicate(merged)
    kept_after_prune, pruned_count = prune_items(deduped, now, retention_days, default_days)
    kept_obj_ids = {id(x) for x in kept_after_prune}
    pruned_items = [x for x in deduped if id(x) not in kept_obj_ids]
    valid, invalid = validate_items(kept_after_prune, validator)

    # Live-Cap: Ueberlauf faellt nicht weg, sondern ins Archiv.
    valid = sort_items(valid)
    max_total = int(retention.get("max_total_items", 600))
    overflow_items = valid[max_total:]
    valid = valid[:max_total]
    live_ids = {v.get("id") for v in valid}

    # Archiv zusammenführen: Bestand + alles Ausgesonderte (Ablauf, Duplikat-
    # Verlierer, Live-Cap-Ueberlauf), dedupliziert per id. Eintraege, die
    # weiterhin live sind (z. B. identischer Re-Fetch), werden nicht doppelt
    # ins Archiv gelegt. So geht kein Eintrag verloren.
    previous_archive_ids = {a.get("id") for a in (archive or [])}
    for _a in (archive or []):
        _trim_item(_a)
    archive_by_id = {a["id"]: a for a in (archive or []) if a.get("id")}
    extras = pruned_items + removed_items + overflow_items
    for extra in extras:
        eid = extra.get("id")
        if eid and eid not in live_ids:
            archive_by_id[eid] = extra
    archive_cap = int(retention.get("archive_max_items", 2000))
    archive_list = sort_items(list(archive_by_id.values()))[:archive_cap]

    stats = {
        "input": len(merged),
        "duplicates_removed": len(removed_items),
        "expired_removed": pruned_count,
        "invalid_removed": len(invalid),
        "kept": len(valid),
        "archived_new": len(
            {e["id"] for e in extras if e.get("id")} - previous_archive_ids - live_ids
        ),
        "archived_total": len(archive_list),
    }
    return valid, stats, archive_list


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="items.json bauen (prune/dedupe/validate/sort)")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--config-dir", type=Path, default=ROOT / "config")
    parser.add_argument("--schema", type=Path, default=ROOT / "schemas" / "item.schema.json")
    parser.add_argument("--strict", action="store_true", help="Exit 1 bei ungültigen Einträgen")
    args = parser.parse_args(argv)

    now = datetime.now(timezone.utc)
    items_path = args.data_dir / "items.json"
    items = load_json(items_path) if items_path.exists() else []
    manual_path = args.data_dir / "manual.json"
    manual = load_json(manual_path) if manual_path.exists() else []
    archive_path = args.data_dir / "archive.json"
    archive = load_json(archive_path) if archive_path.exists() else []
    retention = load_json(args.config_dir / "retention.json")
    validator = make_validator(load_json(args.schema))

    built, stats, archive_list = build(items, manual, now=now, retention=retention,
                                        validator=validator, archive=archive)
    print(f"build_database: {stats}")
    if stats["invalid_removed"] and args.strict:
        return 1
    with items_path.open("w", encoding="utf-8") as fh:
        json.dump(built, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    with archive_path.open("w", encoding="utf-8") as fh:
        json.dump(archive_list, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

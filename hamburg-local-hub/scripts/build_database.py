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

    Aus der Live-Liste gefallene Einträge werden nicht gelöscht, sondern in die
    Archivliste übernommen (data/archive.json, neueste zuerst, gedeckelt über
    retention['archive_max_items']).
    """
    default_days = int(retention.get("default_days", 14))
    retention_days = {k: int(v) for k, v in retention.get("retention_days_by_category", {}).items()}

    merged = list(manual) + list(items)
    deduped, dup_removed = deduplicate(merged)
    kept_after_prune, pruned_count = prune_items(deduped, now, retention_days, default_days)
    kept_obj_ids = {id(x) for x in kept_after_prune}
    pruned_items = [x for x in deduped if id(x) not in kept_obj_ids]
    valid, invalid = validate_items(kept_after_prune, validator)

    # Archiv zusammenführen: Bestand + neu Ausgesondertes (dedupliziert per id)
    previous_archive_ids = {a.get("id") for a in (archive or [])}
    archive_by_id = {a["id"]: a for a in (archive or []) if a.get("id")}
    for pruned in pruned_items:
        if pruned.get("id"):
            archive_by_id[pruned["id"]] = pruned
    archive_cap = int(retention.get("archive_max_items", 2000))
    archive_list = sort_items(list(archive_by_id.values()))[:archive_cap]

    max_total = int(retention.get("max_total_items", 600))
    valid = sort_items(valid)[:max_total]
    stats = {
        "input": len(merged),
        "duplicates_removed": dup_removed,
        "expired_removed": pruned_count,
        "invalid_removed": len(invalid),
        "kept": len(valid),
        "archived_new": sum(1 for p in pruned_items if p.get("id") not in previous_archive_ids),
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

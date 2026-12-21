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
        if item.get("category") == "polizei":
            published = _parse_iso(item.get("published_at"))
            days = retention_days.get("polizei", 3)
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
          validator) -> tuple[list[dict], dict]:
    default_days = int(retention.get("default_days", 14))
    retention_days = {k: int(v) for k, v in retention.get("retention_days_by_category", {}).items()}

    merged = list(manual) + list(items)
    deduped, dup_removed = deduplicate(merged)
    pruned, pruned_count = prune_items(deduped, now, retention_days, default_days)
    valid, invalid = validate_items(pruned, validator)

    max_total = int(retention.get("max_total_items", 600))
    valid = sort_items(valid)[:max_total]
    stats = {
        "input": len(merged),
        "duplicates_removed": dup_removed,
        "expired_removed": pruned_count,
        "invalid_removed": len(invalid),
        "kept": len(valid),
    }
    return valid, stats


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
    retention = load_json(args.config_dir / "retention.json")
    validator = make_validator(load_json(args.schema))

    built, stats = build(items, manual, now=now, retention=retention, validator=validator)
    print(f"build_database: {stats}")
    if stats["invalid_removed"] and args.strict:
        return 1
    with items_path.open("w", encoding="utf-8") as fh:
        json.dump(built, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

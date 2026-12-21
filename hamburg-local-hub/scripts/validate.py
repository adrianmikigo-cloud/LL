#!/usr/bin/env python3
"""Validierung gegen schemas/item.schema.json.

Standard: Bericht, Exit 0 (Pipeline darf durch einzelne kaputte Einträge nicht stoppen).
--strict: Exit 1, sobald ein Eintrag ungültig ist (für CI/Tests).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent


def load_json(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def make_validator(schema: dict) -> Draft202012Validator:
    return Draft202012Validator(schema, format_checker=FormatChecker())


def item_errors(item: dict, validator: Draft202012Validator) -> list[str]:
    return [f"{list(e.absolute_path)}: {e.message}" for e in validator.iter_errors(item)]


def validate_items(items: list[dict], validator: Draft202012Validator) -> tuple[list[dict], list[tuple[dict, list[str]]]]:
    valid, invalid = [], []
    for item in items:
        errors = item_errors(item, validator)
        (valid if not errors else invalid).append(item if not errors else (item, errors))
    return valid, invalid


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validiere data/items.json gegen das Schema")
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "items.json")
    parser.add_argument("--schema", type=Path, default=ROOT / "schemas" / "item.schema.json")
    parser.add_argument("--strict", action="store_true", help="Exit 1 bei jedem ungültigen Eintrag")
    args = parser.parse_args(argv)

    if not args.data.exists():
        print(f"WARN: {args.data} fehlt – keine Einträge zu validieren")
        return 1 if args.strict else 0

    items = load_json(args.data)
    validator = make_validator(load_json(args.schema))
    valid, invalid = validate_items(items, validator)
    print(f"items: {len(items)}  gültig: {len(valid)}  ungültig: {len(invalid)}")
    for item, errors in invalid:
        print(f"- UNGÜLTIG {item.get('id', '?')}: {'; '.join(errors)}")
    return 1 if (invalid and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())

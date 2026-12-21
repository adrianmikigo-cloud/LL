"""Schema-Validierung + Retention/Prune."""
import json
from datetime import datetime, timezone

import pytest

from build_database import build, prune_items
from validate import make_validator, validate_items


@pytest.fixture()
def validator(schema):
    return make_validator(schema)


def _valid_item(**overrides):
    item = {
        "id": "test-abc123",
        "title": "Beispiel",
        "description": "Beschreibung",
        "category": "nachrichten",
        "subcategory": None,
        "location": "Altona",
        "region": "Hamburg",
        "lat": 53.55,
        "lng": 9.93,
        "published_at": "2026-12-21T09:00:00Z",
        "event_start": None,
        "event_end": None,
        "address": None,
        "price": None,
        "image_url": None,
        "language": "de",
        "source_id": "test",
        "source_name": "Testquelle",
        "source_url": "https://example.de/artikel",
        "fetched_at": "2026-12-21T10:00:00Z",
        "expires_at": "2027-01-04T10:00:00Z",
        "content_origin": "rss",
        "content_hash": "abc",
        "status": "source_only",
    }
    item.update(overrides)
    return item


def test_item_schema_accepts_valid(validator):
    valid, invalid = validate_items([_valid_item()], validator)
    assert len(valid) == 1 and invalid == []


@pytest.mark.parametrize("bad", [
    {"category": "unbekannt"},
    {"status": "verified"},
    {"title": ""},
    {"source_url": "keine-url"},
    {"extra_field": "nicht erlaubt"},
])
def test_item_schema_rejects_invalid(validator, bad):
    item = _valid_item()
    item.update(bad)
    valid, invalid = validate_items([item], validator)
    assert valid == [] and len(invalid) == 1


def test_seed_and_manual_files_are_valid(root, validator):
    for name in ("items.json", "manual.json"):
        path = root / "data" / name
        if not path.exists():
            continue
        items = json.loads(path.read_text(encoding="utf-8"))
        valid, invalid = validate_items(items, validator)
        assert invalid == [], f"{name} enthält ungültige Einträge: {invalid[:2]}"
        assert len(valid) == len(items)


def test_prune_expired_and_old_police_alerts():
    now = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)
    items = [
        _valid_item(id="a-1", expires_at="2026-12-20T00:00:00Z"),  # expired
        _valid_item(id="a-2", expires_at="2027-01-01T00:00:00Z"),  # ok
        _valid_item(id="a-3", category="polizei", published_at="2026-12-10T00:00:00Z",
                    expires_at="2027-01-01T00:00:00Z"),  # old alert -> pruned
        _valid_item(id="a-4", category="veranstaltungen", event_end="2026-12-20T00:00:00Z",
                    expires_at="2027-01-01T00:00:00Z"),  # event over -> pruned
    ]
    kept, removed = prune_items(items, now, {"polizei": 3}, 14)
    assert [i["id"] for i in kept] == ["a-2"]
    assert removed == 3


def test_build_archives_old_items_instead_of_deleting(validator):
    now = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)
    retention = {
        "retention_days_by_category": {"nachrichten": 14, "polizei": 3},
        "default_days": 14, "max_total_items": 600, "archive_max_items": 2000,
    }
    old = _valid_item(id="old-1", published_at="2026-12-01T09:00:00Z")  # >14 Tage alt
    fresh = _valid_item(id="new-1", title="Frischer Eintrag",
                        source_url="https://example.de/frisch", content_hash="xyz789")
    built, stats, archive = build([old, fresh], [], now=now, retention=retention,
                                  validator=validator, archive=[])
    assert [i["id"] for i in built] == ["new-1"]
    assert [i["id"] for i in archive] == ["old-1"]
    assert stats["archived_new"] == 1 and stats["archived_total"] == 1
    # Zweiter Lauf: Archiv bleibt stabil, nichts wird doppelt gezählt
    built2, stats2, archive2 = build([fresh], [], now=now, retention=retention,
                                     validator=validator, archive=archive)
    assert stats2["archived_new"] == 0 and stats2["archived_total"] == 1
    assert [i["id"] for i in archive2] == ["old-1"]

"""Parser-Tests auf Fixtures: Daten, Titel, Beschreibungen, Fehlerpfade."""
from datetime import datetime, timezone

import feedparser

from fetch_rss import parse_feed_bytes
from normalize import normalize_entry


def test_parse_nd_r_fixture(fixtures_dir):
    raw = (fixtures_dir / "ndr_hamburg.xml").read_bytes()
    entries, error = parse_feed_bytes(raw)
    assert error is None
    assert len(entries) >= 3
    assert "Eimsbüttel" in entries[0]["title"]


def test_broken_feed_returns_error_not_exception(fixtures_dir):
    raw = (fixtures_dir / "elbe_wochenblatt.xml").read_bytes()
    entries, error = parse_feed_bytes(raw)
    assert entries == []
    assert error is not None


def test_normalize_extracts_date_title_description(fixtures_dir, sources_by_id, places, categories):
    raw = (fixtures_dir / "ndr_hamburg.xml").read_bytes()
    feed = feedparser.parse(raw)
    item = normalize_entry(
        feed.entries[0], sources_by_id["ndr_hamburg"],
        fetched_at=datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc),
        places=places, categories=categories, retention_days=14,
    )
    assert item is not None
    assert item["published_at"] == "2026-12-21T09:30:00Z"
    assert item["location"] == "Eimsbüttel"
    assert item["category"] == "nachrichten"
    assert item["status"] == "source_only"
    assert "utm_source" not in item["source_url"]


def test_missing_title_or_link_is_rejected(sources_by_id, places, categories):
    now = datetime(2026, 12, 21, tzinfo=timezone.utc)
    src = sources_by_id["ndr_hamburg"]
    assert normalize_entry({}, src, fetched_at=now, places=places, categories=categories, retention_days=14) is None
    assert normalize_entry({"title": "Nur Titel"}, src, fetched_at=now, places=places, categories=categories, retention_days=14) is None


def test_official_police_status(fixtures_dir, sources_by_id, places, categories):
    raw = (fixtures_dir / "presseportal_polizei_hamburg.xml").read_bytes()
    feed = feedparser.parse(raw)
    item = normalize_entry(
        feed.entries[0], sources_by_id["presseportal_polizei_hamburg"],
        fetched_at=datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc),
        places=places, categories=categories, retention_days=3,
    )
    assert item["status"] == "official"
    assert item["category"] == "polizei"
    assert item["location"] == "Harburg"


def test_fixture_run_accepts_due_logic(fixtures_dir, sources_by_id):
    from datetime import timedelta
    from fetch_rss import is_due

    src = sources_by_id["ndr_hamburg"]
    now = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)
    assert is_due(src, {}, now, force=False) is True
    recent = {"ndr_hamburg": {"last_success_at": now.isoformat().replace("+00:00", "Z")}}
    assert is_due(src, recent, now, force=False) is False
    old = {"ndr_hamburg": {"last_success_at": (now - timedelta(minutes=31)).isoformat().replace("+00:00", "Z")}}
    assert is_due(src, old, now, force=False) is True
    assert is_due(src, recent, now, force=True) is True


def test_user_agent_override():
    from fetch_rss import USER_AGENT, user_agent_for
    assert user_agent_for({"id": "x"}) == USER_AGENT
    assert user_agent_for({"id": "x", "user_agent": "BrowserUA"}) == "BrowserUA"

"""Normalisierung: HTML, URLs, Location-Matching, Kategorie, Status."""
from normalize import (
    _extract_author,
    _extract_geo,
    _extract_guid,
    _extract_image_credit,
    _extract_tags,
    assign_category,
    canonicalize_url,
    determine_status,
    normalize_entry,
    strip_html,
)


def test_strip_html():
    assert strip_html("<p>Hallo <b>Welt</b></p>") == "Hallo Welt"
    assert strip_html("<script>evil()</script>Text") == "Text"
    assert strip_html("") is None
    assert strip_html(None) is None
    long = strip_html("x" * 900)
    assert len(long) <= 500 and long.endswith("…")


def test_canonicalize_url_removes_tracking_and_fragment():
    url = canonicalize_url("HTTPS://Example.de/Pfad/?utm_source=x&b=2&a=1#frag")
    assert url == "https://example.de/Pfad?a=1&b=2"


def test_location_matching_umlaut_folding(places):
    assert places.match("Neues in Eimsbuettel")["location"] == "Eimsbüttel"
    assert places.match("Termin in Buchholz in der Nordheide")["location"] == "Buchholz in der Nordheide"
    assert places.match("Etwas in Glinde")["location"] == "Glinde"


def test_location_unknown_stays_none(places):
    assert places.match("Die Bürgerschaft debattiert den Haushalt") is None
    assert places.match("") is None


def test_category_keyword_override_only_for_news(categories):
    assert assign_category("nachrichten", "Baustelle auf der A7", None, categories) == "verkehr"
    assert assign_category("nachrichten", "Stadtfest am Wochenende", None, categories) == "nachrichten"
    # Source default wins for non-news sources even with keywords
    assert assign_category("polizei", "Baustelle gesperrt", None, categories) == "polizei"
    assert assign_category("kultur", "Fußball-Filmabend", None, categories) == "kultur"


def test_extracts_all_feed_fields():
    entry = {
        "title": "Meldung aus Eimsbüttel",
        "link": "https://example.de/news/1",
        "summary": "Kurzer Teaser aus Eimsbüttel.",
        "author": "Redaktion Nord",
        "id": "guid-42",
        "tags": [{"term": "Eimsbüttel"}, {"term": "Stadtfest"}, {"term": "Eimsbüttel"}],
        "enclosures": [{"href": "https://example.de/img/1.jpg", "type": "image/jpeg"}],
        "published_parsed": None,
        "published": "Mon, 21 Dec 2026 10:00:00 GMT",
    }
    assert _extract_author(entry) == "Redaktion Nord"
    assert _extract_guid(entry) == "guid-42"
    assert _extract_tags(entry) == ["Eimsbüttel", "Stadtfest"]


def test_normalize_entry_keeps_feed_metadata(places, categories):
    from datetime import datetime, timezone
    entry = {
        "title": "Fest in Altona",
        "link": "https://example.de/fest",
        "summary": "Fest in Altona mit Musik.",
        "author": "Redaktion",
        "id": "g-1",
        "tags": [{"term": "Altona"}],
        "enclosures": [{"href": "https://example.de/img/fest.jpg", "type": "image/jpeg"}],
        "media_content": [{"url": "https://example.de/img/fest.jpg", "credit": "picture alliance"}],
        "geo_latitude": "53.5511",
        "geo_longitude": "9.9937",
        "published": "Mon, 21 Dec 2026 10:00:00 GMT",
    }
    source = {"id": "demo", "name": "Demo", "default_category": "veranstaltungen", "language": "de"}
    item = normalize_entry(
        entry, source, fetched_at=datetime.now(timezone.utc),
        places=places, categories=categories, retention_days=60, content_origin="fixture",
    )
    assert item["author"] == "Redaktion"
    assert item["guid"] == "g-1"
    assert item["tags"] == ["Altona"]
    assert item["image_url"] == "https://example.de/img/fest.jpg"
    assert item["image_credit"] == "picture alliance"
    assert item["lat"] == 53.5511 and item["lng"] == 9.9937
    assert item["updated_at"] is None


def test_extract_geo_variants():
    assert _extract_geo({"geo_latitude": "53.5", "geo_longitude": "10.0"}) == (53.5, 10.0)
    assert _extract_geo({"georss_point": "53.5 10.0"}) == (53.5, 10.0)
    assert _extract_geo({"geo_latitude": "999", "geo_longitude": "10"}) == (None, None)
    assert _extract_geo({}) == (None, None)
    assert _extract_image_credit({"media_credit": "dpa"}) == "dpa"
    assert _extract_image_credit({}) is None
    assert _extract_image_credit(
        {"media_content": [{"url": "x", "credits": [{"content": "picture alliance/dpa"}]}]}
    ) == "picture alliance/dpa"


def test_status_rules():
    assert determine_status(official=True, description=None, published_at=None, location=None) == "official"
    assert determine_status(official=False, description="x", published_at="2026-12-21T00:00:00Z", location="Altona") == "source_only"
    assert determine_status(official=False, description=None, published_at="2026-12-21T00:00:00Z", location="Altona") == "incomplete"
    assert determine_status(official=False, description="x", published_at=None, location="Altona") == "incomplete"
    assert determine_status(official=False, description="x", published_at="2026-12-21T00:00:00Z", location=None) == "incomplete"
    assert _extract_image_credit({"media_credit": "---"}) is None

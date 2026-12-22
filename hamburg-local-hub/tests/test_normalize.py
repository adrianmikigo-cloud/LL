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


def test_normalize_entry_extracts_all_feed_fields(places, categories):
    from datetime import datetime, timezone
    entry = {
        "title": "Große Meldung aus Hamburg",
        "link": "https://example.de/meldung",
        "summary": "Kurze Zusammenfassung.",
        "content": [{"type": "text/html", "value": "<p>Absatz eins mit <b>Detail</b>.</p><p>Absatz zwei.</p><p><img src=\"https://example.de/img/inline.jpg\" /></p>"}],
        "author": "Redaktion",
        "authors": [{"name": "Anna A"}, {"name": "Ben B"}],
        "id": "g-42",
        "rights": {"value": "© Example Medien"},
        "comments": "https://example.de/meldung#kommentare",
        "source": {"title": "Syndication Beispiel"},
        "tags": [{"term": "Hamburg"}, {"term": "Verkehr"}],
        "media_content": [
            {"url": "https://example.de/img/1.jpg", "type": "image/jpeg", "width": "1200", "height": "800", "credit": "picture alliance"},
            {"url": "https://example.de/img/2.jpg", "type": "image/jpeg"},
        ],
        "enclosures": [
            {"href": "https://example.de/video.mp4", "type": "video/mp4", "length": "12345"},
            {"href": "https://example.de/img/1.jpg", "type": "image/jpeg"},
        ],
        "published": "Mon, 21 Dec 2026 10:00:00 GMT",
    }
    source = {"id": "demo", "name": "Demo", "default_category": "nachrichten", "language": "de"}
    item = normalize_entry(
        entry, source, fetched_at=datetime.now(timezone.utc),
        places=places, categories=categories, retention_days=30, content_origin="fixture",
    )
    assert item is not None
    # Volltext mit Absatzumbrüchen, HTML entfernt
    assert "Absatz eins mit Detail." in item["content_text"]
    assert "Absatz zwei." in item["content_text"]
    assert "\n\n" in item["content_text"]
    # Alle Bilder (Duplikat per URL nur einmal), Kredite + Maße
    assert [im["url"] for im in item["images"]] == [
        "https://example.de/img/1.jpg", "https://example.de/img/2.jpg",
        "https://example.de/img/inline.jpg"]
    assert item["images"][0]["credit"] == "picture alliance"
    assert item["images"][0]["width"] == 1200 and item["images"][0]["height"] == 800
    assert item["image_width"] == 1200 and item["image_height"] == 800
    assert item["image_credit"] == "picture alliance"
    # Autoren, Rechte, Kommentare, Syndication-Quelle
    assert item["authors"] == ["Anna A", "Ben B"]
    assert item["rights"] == "© Example Medien"
    assert item["comments_url"] == "https://example.de/meldung#kommentare"
    assert item["source_title"] == "Syndication Beispiel"
    # Nicht-Bild-Anhang separat
    assert item["enclosures"] == [
        {"url": "https://example.de/video.mp4", "type": "video/mp4", "length": 12345}]


def test_description_fallback_from_content(places, categories):
    from datetime import datetime, timezone
    entry = {
        "title": "Nur Volltext ohne Summary",
        "link": "https://example.de/nur-volltext",
        "content": [{"type": "text/html", "value": "<p>Ein langer Artikeltext ohne kurze Zusammenfassung im Kanal.</p>"}],
        "published": "Mon, 21 Dec 2026 10:00:00 GMT",
    }
    source = {"id": "demo", "name": "Demo", "default_category": "nachrichten", "language": "de"}
    item = normalize_entry(
        entry, source, fetched_at=datetime.now(timezone.utc),
        places=places, categories=categories, retention_days=30, content_origin="fixture",
    )
    assert item is not None
    assert item["description"] and "Ein langer Artikeltext" in item["description"]
    assert item["content_text"] and "Ein langer Artikeltext" in item["content_text"]


def _event_item(places, categories, *, title, category, fetched="2026-12-22T10:00:00+00:00", summary=None):
    from datetime import datetime
    entry = {
        "title": title,
        "link": "https://example.de/termin/1",
        "summary": summary,
        "published": "Mon, 21 Dec 2026 10:00:00 GMT",
    }
    source = {"id": "demo", "name": "Demo", "default_category": category, "language": "de"}
    return normalize_entry(
        entry, source, fetched_at=datetime.fromisoformat(fetched),
        places=places, categories=categories, retention_days=60, content_origin="fixture",
    )


def test_event_start_from_title_numeric_yearless_with_time(places, categories):
    # Kultur-Hamburg-Format: "Di. 22.12. · 18:30 Uhr: ..." (Berlin-Zeit -> UTC)
    item = _event_item(
        places, categories,
        title="Di. 22.12. · 18:30 Uhr: Tanzabend im Kulturhaus",
        category="veranstaltungen",
    )
    assert item is not None
    assert item["event_start"] == "2026-12-22T17:30:00Z"


def test_event_start_month_name_yearless_rollover_to_next_year(places, categories):
    item = _event_item(
        places, categories,
        title="Konzert am 5. Januar im Kulturhaus",
        category="kultur",
    )
    assert item is not None
    # 5.1. liegt beim Fetch am 22.12. mehr als 60 Tage in der Vergangenheit -> naechstes Jahr
    assert item["event_start"] == "2027-01-04T23:00:00Z"


def test_event_start_month_name_with_year_and_time(places, categories):
    item = _event_item(
        places, categories,
        title="Konzert am 5. Januar 2027, 20:00 Uhr im Kulturhaus",
        category="kultur",
    )
    assert item is not None
    assert item["event_start"] == "2027-01-05T19:00:00Z"


def test_event_start_past_within_window_keeps_year(places, categories):
    item = _event_item(
        places, categories,
        title="Rueckblick: Konzert am 20. Dezember 2026",
        category="kultur",
    )
    assert item is not None
    assert item["event_start"] == "2026-12-19T23:00:00Z"


def test_event_start_none_for_news_and_invalid_date(places, categories):
    news_item = _event_item(
        places, categories,
        title="Di. 22.12. · 18:30 Uhr: Treffen im Buergerhaus",
        category="nachrichten",
    )
    assert news_item is not None
    assert news_item["event_start"] is None

    invalid = _event_item(
        places, categories,
        title="Termin am 32.12.2026 im Kulturhaus",
        category="veranstaltungen",
    )
    assert invalid is not None
    assert invalid["event_start"] is None


def test_event_start_from_description_when_title_has_none(places, categories):
    item = _event_item(
        places, categories,
        title="Fussball: Heimspiel am Samstag",
        category="sport",
        summary="Das naechste Heimspiel findet am 27.12.2026 um 15:30 Uhr statt.",
    )
    assert item is not None
    assert item["event_start"] == "2026-12-27T14:30:00Z"

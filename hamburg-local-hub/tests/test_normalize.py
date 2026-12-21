"""Normalisierung: HTML, URLs, Location-Matching, Kategorie, Status."""
from normalize import (
    assign_category,
    canonicalize_url,
    determine_status,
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


def test_status_rules():
    assert determine_status(official=True, description=None, published_at=None, location=None) == "official"
    assert determine_status(official=False, description="x", published_at="2026-12-21T00:00:00Z", location="Altona") == "source_only"
    assert determine_status(official=False, description=None, published_at="2026-12-21T00:00:00Z", location="Altona") == "incomplete"
    assert determine_status(official=False, description="x", published_at=None, location="Altona") == "incomplete"
    assert determine_status(official=False, description="x", published_at="2026-12-21T00:00:00Z", location=None) == "incomplete"

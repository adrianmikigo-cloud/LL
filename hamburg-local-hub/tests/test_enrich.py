"""Originalseiten-Anreicherung: nur Hauptbild (og:image) + erste 400 Zeichen."""
import pytest

import enrich as enrich_mod
from enrich import parse_article_html


@pytest.fixture(autouse=True)
def _no_traf(request, monkeypatch):
    """Fallback-Parser-Tests deterministisch ohne Trafilatura/Readability testen."""
    if "trafilatura" in request.node.name or "readability" in request.node.name:
        return
    monkeypatch.setattr(enrich_mod, "_trafilatura_text",
                        lambda html, favor_recall=False: "")
    monkeypatch.setattr(enrich_mod, "_readability_text", lambda html: "")

HTML = """<html><head>
<meta property="og:image" content="/bilder/haupt.jpg">
<meta name="twitter:image" content="https://example.de/twitter.jpg">
</head><body>
<header><p>KOPFZEILE Logo Navigation</p><img src="logo.png"></header>
<nav>Navigation Links</nav>
<main><article>
<h1>Titel im Artikel</h1>
<p>""" + ("Wort " * 200) + """</p>
</article></main>
<footer>Fusszeile Impressum</footer>
</body></html>"""


def test_only_main_image_and_full_text():
    img, text = parse_article_html(HTML, "https://example.de/nachricht/1")
    # og:image gewinnt (relativ aufgeloest) – keine anderen Grafiken/Logos
    assert img == "https://example.de/bilder/haupt.jpg"
    # vollstaendiger Artikeltext (H1 + 200x "Wort"), nicht gekuerzt
    assert text is not None and len(text) > 900
    assert text.startswith("Titel im Artikel")
    assert "KOPFZEILE" not in text
    assert "Navigation" not in text
    assert "Fusszeile" not in text


def test_full_text_and_fallbacks():
    html = ('<meta name="twitter:image" content="https://cdn.example.de/t.jpg">'
            "<main><p>" + ("x" * 500) + "</p></main>")
    img, text = parse_article_html(html, "https://example.de/a")
    assert img == "https://cdn.example.de/t.jpg"  # twitter:image als Fallback
    assert text == "x" * 500


def test_short_text_rejected():
    img, text = parse_article_html("<article><p>Kurz.</p></article>", "https://example.de/a")
    assert img is None
    assert text is None  # < 80 Zeichen: Feed-Text bleibt erhalten


def test_ldjson_body_used_when_article_short():
    html = ("<article><p>Knapp.</p></article>"
            '<script type="application/ld+json">'
            '{"@type":"NewsArticle","articleBody":"' + ("Satz " * 150) + '"}'
            "</script>")
    img, text = parse_article_html(html, "https://example.de/a")
    assert text is not None and text.startswith("Satz Satz")
    assert len(text) > 400  # voller JSON-LD-Text, keine Kappung


def test_main_text_used_when_longer_than_article():
    html = "<article><p>" + ("a " * 60) + "</p></article><main><p>" + ("b " * 300) + "</p></main>"
    img, text = parse_article_html(html, "https://example.de/a")
    assert text is not None and text.startswith("b b b")


def test_backfill_selection_rules():
    from fetch_rss import select_backfill_candidates
    items = [
        {"id": "a", "content_text": "x" * 500, "published_at": "2026-12-22T00:00:00Z"},
        {"id": "b", "content_text": "x" * 100, "content_origin": "fixture", "published_at": "2026-12-22T00:00:00Z"},
        {"id": "c", "content_text": "x" * 100, "published_at": "2026-12-22T00:00:00Z"},
        {"id": "d", "content_text": "x" * 50, "published_at": "2026-12-22T10:00:00Z"},
        {"id": "e", "description": "x" * 200, "published_at": "2026-12-21T10:00:00Z"},
        {"id": "f", "content_text": "x" * 400, "published_at": "2026-12-20T10:00:00Z"},
    ]
    got = [i["id"] for i in select_backfill_candidates(items, {"c": 2}, cap=40)]
    # gekuerzte (genau 400) zuerst, dann neueste; voll/fixture/2-Versuche raus
    assert got == ["f", "d", "e"]
    assert [i["id"] for i in select_backfill_candidates(items, {"c": 2}, cap=1)] == ["f"]


def test_enrich_sets_full_content_and_short_description(monkeypatch):
    import fetch_rss
    monkeypatch.setattr(fetch_rss, "fetch_article_excerpt",
                        lambda url, ua: ("https://example.de/haupt.jpg", "Wort " * 500))
    items = [{"id": "x1", "source_id": "demo", "source_url": "https://example.de/a",
              "content_text": "kurz", "description": "kurz", "image_url": None, "images": []}]
    changed = fetch_rss.enrich_new_items(items, set(), {})
    assert changed == 1
    assert len(items[0]["content_text"]) == 2500  # Volltext ungekapppt
    assert len(items[0]["description"]) <= 600  # Schema-Limit
    assert items[0]["image_url"].endswith("haupt.jpg")
    assert len(items[0]["images"]) == 1  # nur Hauptbild


def test_sidebar_junk_excluded():
    html = ("<main><article><p>" + ("Echter Artikeltext Satz. " * 40) + "</p></article>"
            '<div class="sidebar meistgeklickt"><h3>Meistgeklickt</h3>'
            "<p>Anderer Titel</p><p>Noch ein Titel</p></div></main>")
    img, text = parse_article_html(html, "https://example.de/a")
    assert text is not None and text.startswith("Echter Artikeltext")
    assert "Meistgeklickt" not in text and "Anderer Titel" not in text


def test_paragraph_breaks_preserved():
    html = ("<article><p>" + ("Erster Absatz mit Inhalt. " * 6) + "</p><p>"
            + ("Zweiter Absatz mit Inhalt. " * 6) + "</p></article>")
    img, text = parse_article_html(html, "https://example.de/a")
    assert text is not None and "\n\n" in text


def test_reenrich_candidates_only_marked():
    from fetch_rss import select_reenrich_candidates
    full = "Wort " * 300
    items = [
        {"id": "m1", "content_text": full, "description": full[:600].rstrip(), "published_at": "2026-12-22T10:00:00Z"},
        {"id": "m2", "content_text": full, "description": full[:600].rstrip(), "published_at": "2026-12-21T10:00:00Z"},
        {"id": "f1", "content_text": full, "description": "Teaser", "published_at": "2026-12-22T11:00:00Z"},
        {"id": "s1", "content_text": "kurz", "description": "kurz", "published_at": "2026-12-22T12:00:00Z"},
    ]
    got = [i["id"] for i in select_reenrich_candidates(items, {"m2"}, cap=120)]
    assert got == ["m1"]  # nur markierte + noch nicht bereinigte


def test_rail_heading_container_skipped():
    html = ("<article><h1>Echter Titel</h1>"
            '<div class="irgendwas"><h2>Die meistgeklickten Artikel der letzten Tage</h2>'
            "<p>Teaser fremd eins.</p><p>Teaser fremd zwei.</p></div>"
            "<p>" + ("Echter Artikeltext Satz. " * 40) + "</p></article>")
    img, text = parse_article_html(html, "https://example.de/a")
    assert text is not None and "Echter Titel" in text
    assert "Teaser fremd" not in text
    assert "Echter Artikeltext" in text


def test_ldjson_preferred_when_article_starts_with_rail():
    html = ("<article><h2>Die meistgeklickten Artikel der letzten Tage</h2><p>"
            + ("Fremder Teaser. " * 60) + "</p></article>"
            '<script type="application/ld+json">{"articleBody":"'
            + ("Sauberer Artikeltext. " * 60) + '"}</script>')
    img, text = parse_article_html(html, "https://example.de/a")
    assert text is not None and text.startswith("Sauberer Artikeltext")


def test_trafilatura_preferred_over_junky_article(monkeypatch):
    import enrich
    clean = "Sauberer Haupttext. " * 60
    monkeypatch.setattr(enrich, "_trafilatura_text", lambda html: clean)
    html = ("<article><h2>Die meistgeklickten Artikel der letzten Tage</h2><p>"
            + ("Fremder Teaser. " * 60) + "</p></article>")
    img, text = enrich.parse_article_html(html, "https://example.de/a")
    assert text == clean.strip()


def test_junky_pick_is_rejected(monkeypatch):
    import enrich
    monkeypatch.setattr(enrich, "_trafilatura_text", lambda html: "")
    html = ("<article><h2>Die meistgeklickten Artikel der letzten Tage</h2><p>"
            + ("Fremder Teaser. " * 60) + "</p></article>")
    img, text = enrich.parse_article_html(html, "https://example.de/a")
    assert text is None  # ablehnen statt Junk zeigen -> Feed-Text bleibt


def test_trafilatura_real_extraction():
    import pytest
    pytest.importorskip("trafilatura")
    html = ("<html><head><title>T</title>"
            '<meta property="og:image" content="https://example.de/haupt.jpg"></head><body>'
            "<header><p>Kopfzeile Navigation</p></header>"
            "<article><h1>Echter Titel</h1>"
            "<div><h2>Die meistgeklickten Artikel der letzten Tage</h2>"
            "<p>Fremder Teaser mit anderem Thema.</p></div>"
            "<p>" + ("Der eigentliche Artikeltext beginnt hier und geht weiter. " * 30)
            + "</p></article><aside>Empfehlungen</aside></body></html>")
    img, text = parse_article_html(html, "https://example.de/a")
    assert img == "https://example.de/haupt.jpg"
    assert text is not None and len(text) > 200
    assert "Fremder Teaser" not in text
    assert "eigentliche Artikeltext" in text


def test_readability_used_when_trafilatura_empty(monkeypatch):
    import enrich
    clean = "Lesbarer Haupttext aus Readability. " * 40
    monkeypatch.setattr(enrich, "_trafilatura_text",
                        lambda html, favor_recall=False: "")
    monkeypatch.setattr(enrich, "_readability_text", lambda html: clean)
    html = "<article><p>Kurz.</p></article>"
    img, text = enrich.parse_article_html(html, "https://example.de/a")
    assert text == clean.strip()


def test_readability_real_extraction():
    pytest.importorskip("readability")
    html = ("<html><head><title>T</title></head><body>"
            "<header><p>Kopfzeile Navigation</p></header>"
            "<article><h1>Echter Titel</h1>"
            "<p>" + ("Der eigentliche Artikeltext steht hier. " * 30) + "</p>"
            "</article><aside>Empfehlungen Werbung</aside></body></html>")
    img, text = parse_article_html(html, "https://example.de/a")
    assert text is not None and len(text) > 200
    assert "eigentliche Artikeltext" in text
    assert "Kopfzeile Navigation" not in text


def test_enrich_new_items_records_failed_attempts(monkeypatch):
    import fetch_rss
    monkeypatch.setattr(fetch_rss, "fetch_article_excerpt",
                        lambda url, ua: (None, None))
    items = [{"id": "x1", "source_id": "demo", "source_url": "https://example.de/a",
              "content_text": "kurz", "description": "kurz"}]
    attempts = {}
    changed = fetch_rss.enrich_new_items(items, set(), {}, attempts=attempts)
    assert changed == 0
    assert attempts == {"x1": 1}  # Retry-Queue im naechsten Lauf
    assert items[0]["content_text"] == "kurz"  # Feed-Text bleibt


def test_retry_failed_enrichments_succeeds_second_time(monkeypatch):
    import fetch_rss
    monkeypatch.setattr(fetch_rss, "fetch_article_excerpt",
                        lambda url, ua: (None, "Wort " * 200))
    items = [{"id": "x1", "source_id": "demo", "source_url": "https://example.de/a",
              "content_text": "kurz", "description": "kurz",
              "fetched_at": "2026-12-22T20:00:00Z"}]
    attempts = {"x1": 1}
    cleaned = set()
    changed = fetch_rss.retry_failed_enrichments(items, {}, attempts, cleaned)
    assert changed == 1
    assert len(items[0]["content_text"]) == 1000
    assert attempts == {}  # Erfolg -> keine weitere Wiederholung
    assert cleaned == {"x1"}


def test_select_retry_candidates_rules():
    from fetch_rss import select_retry_candidates
    items = [
        {"id": "a", "fetched_at": "2026-12-22T10:00:00Z"},
        {"id": "b", "fetched_at": "2026-12-22T12:00:00Z"},
        {"id": "c", "fetched_at": "2026-12-22T13:00:00Z"},
        {"id": "d", "fetched_at": "2026-12-22T14:00:00Z", "content_origin": "fixture"},
    ]
    attempts = {"a": 1, "b": 1, "c": 2, "d": 1}
    got = [i["id"] for i in select_retry_candidates(items, attempts, {"b"}, cap=10)]
    assert got == ["a"]  # nur 1 Fehlversuch, nicht bereinigt, kein Fixture-Eintrag


def test_enrich_budget_is_shared_across_sources(monkeypatch):
    import fetch_rss
    calls = []

    def fake(url, ua):
        calls.append(url)
        return None, None

    monkeypatch.setattr(fetch_rss, "fetch_article_excerpt", fake)
    cap = fetch_rss.ENRICH_MAX_PER_RUN
    items = ([{"id": f"a{i}", "source_id": "a", "source_url": f"https://a.de/{i}"}
              for i in range(cap + 20)]
             + [{"id": f"b{i}", "source_id": "b", "source_url": f"https://b.de/{i}"}
                for i in range(cap + 20)])
    fetch_rss.enrich_new_items(items, set(), {}, attempts={})
    assert len(calls) == cap
    assert sum(u.startswith("https://b.de") for u in calls) == cap // 2


def test_short_paywall_snippet_not_stored(monkeypatch):
    import fetch_rss
    # Extractor liefert nur einen 150-Zeichen-Schnipsel (Paywall-Teaser):
    # Feed-Text (200 Zeichen) bleibt stehen und der Eintrag wird NICHT als
    # sauber geholt markiert – die Retry-Queue darf es erneut versuchen.
    monkeypatch.setattr(fetch_rss, "fetch_article_excerpt",
                        lambda url, ua: (None, "Schnipsel " * 15))
    items = [{"id": "x1", "source_id": "demo", "source_url": "https://example.de/a",
              "content_text": "Feedtext " * 20, "description": "Feedtext"}]
    attempts = {}
    cleaned = set()
    fetch_rss.enrich_new_items(items, set(), {}, cleaned=cleaned, attempts=attempts)
    assert items[0]["content_text"].startswith("Feedtext")
    assert cleaned == set()
    assert attempts == {"x1": 1}


def test_fetch_falls_back_to_amp_on_http_error(monkeypatch):
    import enrich
    import urllib.error

    calls = []

    class Resp:
        def __init__(self, body):
            self._body = body
            self.headers = self

        def get_content_charset(self):
            return "utf-8"

        def read(self, n=-1):
            return self._body

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake(req, timeout=0):
        url = req.full_url
        calls.append(url)
        if "output=amp" in url:
            html = ("<html><head><meta property='og:image' "
                    "content='https://example.de/amp.jpg'></head><body><article><p>"
                    + ("Amp Artikeltext mit Inhalt. " * 30)
                    + "</p></article></body></html>")
            return Resp(html.encode())
        raise urllib.error.HTTPError(url, 500, "Internal Server Error", {}, None)

    monkeypatch.setattr(enrich.urllib.request, "urlopen", fake)
    img, text = enrich.fetch_article_excerpt("https://example.de/artikel.html", "UA")
    assert text is not None and "Amp Artikeltext" in text
    assert img == "https://example.de/amp.jpg"
    assert len(calls) == 2  # erst Original (500), dann AMP-Fallback

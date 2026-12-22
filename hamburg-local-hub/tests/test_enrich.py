"""Originalseiten-Anreicherung: nur Hauptbild (og:image) + erste 400 Zeichen."""
from enrich import parse_article_html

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


def test_only_main_image_and_first_400_chars():
    img, text = parse_article_html(HTML, "https://example.de/nachricht/1")
    # og:image gewinnt (relativ aufgeloest) – keine anderen Grafiken/Logos
    assert img == "https://example.de/bilder/haupt.jpg"
    assert text is not None and 350 < len(text) <= 400
    assert text.startswith("Titel im Artikel")
    assert "KOPFZEILE" not in text
    assert "Navigation" not in text
    assert "Fusszeile" not in text


def test_exact_400_and_fallbacks():
    html = ('<meta name="twitter:image" content="https://cdn.example.de/t.jpg">'
            "<main><p>" + ("x" * 500) + "</p></main>")
    img, text = parse_article_html(html, "https://example.de/a")
    assert img == "https://cdn.example.de/t.jpg"  # twitter:image als Fallback
    assert text == "x" * 400


def test_short_text_rejected():
    img, text = parse_article_html("<article><p>Kurz.</p></article>", "https://example.de/a")
    assert img is None
    assert text is None  # < 80 Zeichen: Feed-Text bleibt erhalten

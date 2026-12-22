#!/usr/bin/env python3
"""Originalseite eines Eintrags: NUR das Hauptbild (og:image) und der
vollstaendige Artikeltext. Keine Logos, Header, Seitenleisten
("Meistgeklickt" o. ae.) oder sonstigen Grafiken.
Fehler (403/Timeout) -> (None, None), dann behaelt der Eintrag seine
Feed-Werte."""
from __future__ import annotations

import html as html_lib
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

_MIN_TEXT = 80  # kuerzere Schnipsel (Paywall-Hinweise o. ae.) nicht uebernehmen
_SKIP_TAGS = {"script", "style", "nav", "header", "footer", "aside",
              "form", "noscript", "button", "svg", "iframe"}
_VOID_TAGS = {"br", "img", "meta", "link", "hr", "input", "source", "wbr", "col"}
_BLOCK_TAGS = {"p", "div", "section", "article", "main", "li",
               "h1", "h2", "h3", "h4", "h5", "h6", "tr", "blockquote"}
# Container, die garantiert keine Artikeltexte sind (Seitenleisten,
# "Meistgeklickt"-Rails, Related-Listen, Social-/Newsletter-Boxen).
_JUNK_HINTS = ("sidebar", "seitenleiste", "meistgeklickt", "meistgelesen",
               "most-read", "mostread", "related", "empfehl", "teaserlist",
               "teaser-list", "newsletter", "social-share", "share-buttons",
               "curate", "rail", "widget", "recommend")
_HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
# Ueberschriften, unter denen Redaktionen Seitenleisten/Rails einbetten
# (z. B. Kreiszeitung: "Die meistgeklickten Artikel der letzten Tage"
# steht im <article> VOR dem eigentlichen Text).
_JUNK_HEADING_RE = re.compile(
    r"meistgeklickt|meistgelesen|meist\s+gelesen|most\s*read"
    r"|könnte (sie|dich) auch interessieren|ähnliche.*artikel"
    r"|related\s+(articles|stories)|empfehlungen|mehr zum thema"
    r"|lesen sie auch|auch interessant", re.I)
_JUNK_PARAGRAPHS = {"redakteur", "redakteurin", "autor", "autorin",
                    "die meistgeklickten artikel der letzten tage",
                    "meistgelesene artikel", "meistgeklickte artikel",
                    "most read", "related articles", "ähnliche artikel",
                    "empfehlungen für sie", "das könnte sie auch interessieren",
                    "mehr zum thema", "lesen sie auch"}


class ArticleParser(HTMLParser):
    """Sammelt og:image und den Text getrennt fuer article/main/body –
    ohne Navigation, Kopf-/Fusszeilen, Skripte und Junk-Container
    (Skip-Stack, tolerant gegen Fehlverschachtelung)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.og_image: str | None = None
        self.twitter_image: str | None = None
        self.link_image: str | None = None
        self._article = 0
        self._main = 0
        self._skip_stack: list[str] = []
        self._elem_stack: list[str] = []
        self._junk_skip_until: int | None = None
        self._heading_buf: list[str] | None = None
        self._heading_tag: str | None = None
        self._heading_mark: tuple[list[str], int] | None = None
        self._in_ldjson = False
        self.article_parts: list[str] = []
        self.main_parts: list[str] = []
        self.body_parts: list[str] = []
        self.ld_parts: list[str] = []

    def _suppressing(self) -> bool:
        if self._skip_stack:
            return True
        return (self._junk_skip_until is not None
                and len(self._elem_stack) > self._junk_skip_until)

    def _emit(self, text: str) -> None:
        if self._suppressing():
            return
        if self._article:
            self.article_parts.append(text)
        elif self._main:
            self.main_parts.append(text)
        else:
            self.body_parts.append(text)

    @staticmethod
    def _is_junk(attrs: dict) -> bool:
        haystack = ((attrs.get("class") or "") + " " + (attrs.get("id") or "")).lower()
        return any(hint in haystack for hint in _JUNK_HINTS)

    def handle_starttag(self, tag, attrs):
        a = {str(k).lower(): (v or "") for k, v in attrs}
        if tag == "script" and "ld+json" in (a.get("type") or ""):
            self._in_ldjson = True
        if tag == "meta":
            prop = (a.get("property") or a.get("name") or "").strip().lower()
            content = (a.get("content") or "").strip()
            if content:
                if prop == "og:image" and not self.og_image:
                    self.og_image = content
                elif prop in ("twitter:image", "twitter:image:src") and not self.twitter_image:
                    self.twitter_image = content
        elif tag == "link" and not self.link_image:
            if "image_src" in (a.get("rel") or ""):
                self.link_image = (a.get("href") or "").strip() or None
        if tag not in _VOID_TAGS:
            self._elem_stack.append(tag)
        if (tag in _HEADING_TAGS and self._heading_buf is None
                and not self._suppressing()):
            self._heading_buf = []
            self._heading_tag = tag
            _parts = (self.article_parts if self._article else
                      self.main_parts if self._main else self.body_parts)
            self._heading_mark = (_parts, len(_parts))
        if self._skip_stack:
            if tag not in _VOID_TAGS:
                self._skip_stack.append(tag)
        elif tag in _SKIP_TAGS or self._is_junk(a):
            if tag not in _VOID_TAGS:
                self._skip_stack.append(tag)
        elif tag == "article":
            self._article += 1
        elif tag == "main":
            self._main += 1
        if tag in _BLOCK_TAGS:
            self._emit(" ")

    def _maybe_skip_junk_container(self) -> None:
        text = " ".join(self._heading_buf or []).lower()
        if not _JUNK_HEADING_RE.search(text):
            return
        if len(self._elem_stack) < 2:
            return
        parent = self._elem_stack[-2]
        if parent not in ("div", "section", "aside", "ul", "span"):
            return  # nur Container auslassen, nie das ganze <article>
        self._junk_skip_until = len(self._elem_stack) - 2  # Index des Containers
        if self._heading_mark is not None:
            _parts, _start = self._heading_mark
            del _parts[_start:]  # die Junk-Ueberschrift selbst auch entfernen

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_ldjson = False
        if self._heading_tag == tag and self._heading_buf is not None:
            self._maybe_skip_junk_container()
            self._heading_buf = None
            self._heading_tag = None
            self._heading_mark = None
        if self._skip_stack and tag in self._skip_stack:
            while self._skip_stack:
                top = self._skip_stack.pop()
                if top == tag:
                    break
        elif tag == "article" and self._article and not self._skip_stack:
            self._article -= 1
        elif tag == "main" and self._main and not self._skip_stack:
            self._main -= 1
        if tag in self._elem_stack:
            while self._elem_stack:
                top = self._elem_stack.pop()
                if top == tag:
                    break
        if (self._junk_skip_until is not None
                and len(self._elem_stack) <= self._junk_skip_until):
            self._junk_skip_until = None
        if tag == "p":
            self._emit("\n\n")
        elif tag in _BLOCK_TAGS:
            self._emit(" ")

    def handle_data(self, data):
        if self._in_ldjson:
            self.ld_parts.append(data)
            return
        if self._heading_buf is not None and not self._suppressing():
            self._heading_buf.append(data)
        self._emit(data)


def _clean(parts: list[str]) -> str:
    """Whitespace normalisieren, aber Absatzumbrueche (\\n\\n) erhalten."""
    text = " ".join(parts)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _ldjson_article_body(parts: list[str]) -> str:
    """Text aus JSON-LD (articleBody) – viele Redaktionen betten den
    Artikeltext dort ein. HTML-Tags werden entfernt."""

    def _find(obj):
        if isinstance(obj, dict):
            body = obj.get("articleBody")
            if isinstance(body, str) and len(body.strip()) >= _MIN_TEXT:
                return body
            for val in obj.values():
                found = _find(val)
                if found:
                    return found
        elif isinstance(obj, list):
            for val in obj:
                found = _find(val)
                if found:
                    return found
        return None

    for chunk in parts:
        try:
            data = json.loads(chunk)
        except Exception:
            continue
        body = _find(data)
        if body:
            text = re.sub(r"<[^>]+>", " ", body)
            text = re.sub(r"[ \t]+", " ", text)
            text = re.sub(r" *\n *", "\n", text)
            text = re.sub(r"\n{3,}", "\n\n", text)
            return text.strip()
    return ""


def _trafilatura_text(html_text: str, favor_recall: bool = False) -> str:
    """Hauptinhalt per Trafilatura (Main-Content-Extraction wie Mozilla
    Readability): erkennt den Artikel, entfernt Rails/Werbung/Navi.
    Fehler oder kein Ergebnis -> "" (Fallback auf den eigenen Parser).
    favor_recall=True als zweite Chance, wenn der Standardlauf leer bleibt
    (liefert eher mehr Text, wird aber wie jeder Kandidat geprueft)."""
    try:
        import trafilatura
    except Exception:
        return ""
    try:
        text = trafilatura.extract(html_text, include_comments=False,
                                   include_tables=False,
                                   favor_recall=favor_recall)
    except Exception:
        return ""
    return (text or "").strip()


def _readability_text(html_text: str) -> str:
    """Zweiter, unabhaengiger Extraktor: Mozilla-Readability-Port (lxml,
    Paket readability-lxml). Liefert haeufig Text, wo Trafilatura leer
    ausgeht – und umgekehrt. Rueckgabe ist reiner Text mit Absatzumbruechen.
    Fehler oder kein Ergebnis -> ""."""
    if not html_text:
        return ""
    try:
        from readability.readability import Document
    except Exception:
        return ""
    try:
        summary = Document(html_text).summary()
    except Exception:
        return ""
    if not summary:
        return ""
    text = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", summary)
    text = re.sub(r"(?i)<br\s*/?>", "\n", text)
    text = re.sub(r"(?i)</(p|div|h[1-6]|li|blockquote|section|article|tr)>",
                  "\n\n", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html_lib.unescape(text)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _starts_with_junk(text: str) -> bool:
    head = text[:300].lower()
    return any(m in head for m in ("meistgeklickt", "meistgelesen", "most read",
                                   "related articles", "ähnliche artikel"))


def _pick_text(article: str, ldjson: str, main: str, body: str,
               traf: str = "", read: str = "") -> str | None:
    """Strikte Prioritaet statt 'laengster Kandidat': JSON-LD bei Rail-Start
    des <article>, dann die beiden Haupt-Extraktoren (Trafilatura, danach
    Readability), dann der eigene Parser (<article> > JSON-LD > <main>).
    Erster Kandidat mit substanzieller Laenge gewinnt; Body nur als
    Notnagel. Beginnt der Artikeltext mit einer Rail-Ueberschrift, ist
    JSON-LD sauberer."""
    head = article[:800].lower()
    if len(ldjson) >= _MIN_TEXT and any(
            m in head for m in ("meistgeklickt", "meistgelesen", "most read")):
        return ldjson
    if len(traf) >= _MIN_TEXT and not _starts_with_junk(traf):
        # Trafilatura gewinnt – ausser sie liefert nur einen Schnipsel und
        # Readability deutlich mehr Haupttext.
        if not (len(traf) < 400 and len(read) >= 400
                and len(read) > len(traf) * 2 and not _starts_with_junk(read)):
            return traf
    if len(read) >= 400 and not _starts_with_junk(read):
        return read  # Readability-Haupttext vor dem eigenen Parser
    for text in (article, ldjson, main):
        if len(text) >= 400:
            return text
    candidates = [article, ldjson, main]
    if len(read) >= _MIN_TEXT and not _starts_with_junk(read):
        candidates.append(read)
    best = max(candidates, key=len)
    if len(best) >= _MIN_TEXT:
        return best
    if len(body) >= _MIN_TEXT:
        return body
    return None


def parse_article_html(html_text: str, base_url: str) -> tuple[str | None, str | None]:
    """Gibt (hauptbild_url, volltext) zurueck; beides kann None sein."""
    parser = ArticleParser()
    try:
        parser.feed(html_text or "")
    except Exception:
        pass
    img = parser.og_image or parser.twitter_image or parser.link_image
    if img:
        img = urllib.parse.urljoin(base_url, img)
        # Schema verlangt eine gueltige URI (z. B. keine Leerzeichen)
        img = urllib.parse.quote(img, safe=":/?#[]@!$&'()*+,;=%~")
    traf = _trafilatura_text(html_text)
    if len(traf) < _MIN_TEXT or _starts_with_junk(traf):
        try:
            traf_recall = _trafilatura_text(html_text, favor_recall=True)
        except TypeError:
            traf_recall = ""
        if len(traf_recall) > len(traf):
            traf = traf_recall
    text = _pick_text(_clean(parser.article_parts),
                      _ldjson_article_body(parser.ld_parts),
                      _clean(parser.main_parts),
                      _clean(parser.body_parts),
                      traf=traf,
                      read=_readability_text(html_text))
    if text:
        text = _drop_junk_paragraphs(text)
    if text and _starts_with_junk(text):
        text = None  # lieber ablehnen als Junk praesentieren (Feed-Text bleibt)
    if text and len(text) > 20000:  # Schema-Limit fuer content_text
        text = text[:19999].rstrip() + "…"
    return img, text


def _drop_junk_paragraphs(text: str) -> str:
    """Einzelne Junk-Absaetze entfernen (Bildzaehler, Rollenlabels,
    Rail-Ueberschriften), die trotz Container-Skip uebrig bleiben."""
    kept = []
    for para in text.split("\n\n"):
        stripped = para.strip()
        if not stripped:
            continue
        if re.fullmatch(r"\d+\s+Bilder", stripped):
            continue
        if stripped.lower() in _JUNK_PARAGRAPHS:
            continue
        kept.append(para)
    return "\n\n".join(kept).strip()


def _fetch_once(url: str, user_agent: str, timeout: float) -> tuple[str | None, str | None]:
    """Eine Lade-Anfrage; HTTP-Fehler werden als Ausnahme weitergereicht,
    damit der Aufrufer den Grund (403/500/Timeout) ins Log schreiben kann."""
    request = urllib.request.Request(
        url,
        headers={"User-Agent": user_agent,
                 "Accept": "text/html,application/xhtml+xml,*/*",
                 "Accept-Language": "de-DE,de;q=0.9,en;q=0.8"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 (Quelle aus eigener Config)
        charset = response.headers.get_content_charset() or "utf-8"
        raw = response.read(2_000_000)
    return parse_article_html(raw.decode(charset, errors="replace"), url)


def _fetch_fail_reason(exc: Exception) -> str:
    if isinstance(exc, urllib.error.HTTPError):
        return f"HTTP {exc.code}"
    if isinstance(exc, urllib.error.URLError):
        return f"URL-Fehler ({exc.reason})"
    return type(exc).__name__


def fetch_article_excerpt(url: str, user_agent: str, timeout: float = 10) -> tuple[str | None, str | None]:
    """Laedt die Originalseite und gibt (Hauptbild, Volltext) zurueck.
    Jeder Fehler -> (None, None), aber MIT Grund im Log (enrich-fail: ...),
    damit blockierende Quellen (z. B. LZ/Arc mit HTTP 500/403 auf Bots)
    sichtbar werden statt stillschweigend auszufallen.
    Zweite Chance: die AMP-Variante – bei Arc-Publishern mit dem korrekten
    Fusion-Parameter ?outputType=amp (statisch gerenderte Fassung), danach
    klassisch ?output=amp. Oft ohne Consent-/JS-Huerden erreichbar."""
    if not url:
        return None, None
    img: str | None = None
    text: str | None = None
    try:
        img, text = _fetch_once(url, user_agent, timeout)
    except Exception as exc:
        print(f"enrich-fail: {_fetch_fail_reason(exc)} {url}")
    if text:
        return img, text
    sep = "&" if "?" in url else "?"
    for param in ("outputType=amp", "output=amp"):
        if param in url:
            continue
        amp_url = url + sep + param
        try:
            amp_img, amp_text = _fetch_once(amp_url, user_agent, timeout)
        except Exception as exc:
            print(f"enrich-fail(amp): {_fetch_fail_reason(exc)} {amp_url}")
            continue
        if amp_text:
            print(f"enrich-ok(amp): {url}")
            return img or amp_img, amp_text
    if img and not text:
        print(f"enrich-empty: nur Bild, kein Text {url}")
    return img, text

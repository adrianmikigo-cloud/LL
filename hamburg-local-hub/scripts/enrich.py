#!/usr/bin/env python3
"""Originalseite eines Eintrags: NUR das Hauptbild (og:image) und die
ersten 400 Zeichen des Artikeltexts. Keine Logos, Header oder sonstige
Grafiken, kein Volltext. Fehler (403/Timeout) -> (None, None), dann
behaelt der Eintrag seine Feed-Werte."""
from __future__ import annotations

import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser

MAX_CHARS = 400
_MIN_TEXT = 80  # kuerzere Schnipsel (Paywall-Hinweise o. ae.) nicht uebernehmen
_SKIP_TAGS = {"script", "style", "nav", "header", "footer", "aside",
              "form", "noscript", "button", "svg", "iframe"}
_BLOCK_TAGS = {"p", "div", "section", "article", "main", "li",
               "h1", "h2", "h3", "h4", "h5", "h6", "br", "tr", "blockquote"}


class ArticleParser(HTMLParser):
    """Sammelt og:image und den Text getrennt fuer article/main/body –
    ohne Navigation, Kopf-/Fusszeilen, Skripte und Formulare."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.og_image: str | None = None
        self.twitter_image: str | None = None
        self.link_image: str | None = None
        self._article = 0
        self._main = 0
        self._skip = 0
        self.article_parts: list[str] = []
        self.main_parts: list[str] = []
        self.body_parts: list[str] = []

    def _emit(self, text: str) -> None:
        if self._skip:
            return
        if self._article:
            self.article_parts.append(text)
        elif self._main:
            self.main_parts.append(text)
        else:
            self.body_parts.append(text)

    def handle_starttag(self, tag, attrs):
        a = {str(k).lower(): (v or "") for k, v in attrs}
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
        if tag in _SKIP_TAGS:
            self._skip += 1
        elif tag == "article":
            self._article += 1
        elif tag == "main":
            self._main += 1
        if tag in _BLOCK_TAGS:
            self._emit(" ")

    def handle_endtag(self, tag):
        if tag in _SKIP_TAGS and self._skip:
            self._skip -= 1
        elif tag == "article" and self._article:
            self._article -= 1
        elif tag == "main" and self._main:
            self._main -= 1
        if tag in _BLOCK_TAGS:
            self._emit(" ")

    def handle_data(self, data):
        self._emit(data)


def _clean(parts: list[str]) -> str:
    text = " ".join(parts)
    return re.sub(r"\s+", " ", text).strip()


def parse_article_html(html_text: str, base_url: str) -> tuple[str | None, str | None]:
    """Gibt (hauptbild_url, erste_400_zeichen) zurueck; beides kann None sein."""
    parser = ArticleParser()
    try:
        parser.feed(html_text or "")
    except Exception:
        pass
    img = parser.og_image or parser.twitter_image or parser.link_image
    if img:
        img = urllib.parse.urljoin(base_url, img)
    text = _clean(parser.article_parts) or _clean(parser.main_parts) or _clean(parser.body_parts)
    if len(text) < _MIN_TEXT:
        return img, None
    return img, text[:MAX_CHARS].strip()


def fetch_article_excerpt(url: str, user_agent: str, timeout: float = 10) -> tuple[str | None, str | None]:
    """Laedt die Originalseite und gibt (Hauptbild, 400 Zeichen) zurueck.
    Jeder Fehler (403, Timeout, Parse) -> (None, None)."""
    if not url:
        return None, None
    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": user_agent,
                     "Accept": "text/html,application/xhtml+xml,*/*"},
        )
        with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 (Quelle aus eigener Config)
            charset = response.headers.get_content_charset() or "utf-8"
            raw = response.read(2_000_000)
        return parse_article_html(raw.decode(charset, errors="replace"), url)
    except Exception:
        return None, None

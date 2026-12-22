#!/usr/bin/env python3
"""Test marki AI MEDIA NETWORK: dla wybranej marki pobiera najnowsze
wpisy z jej feedow testowych i sprawdza warunek: TYLKO artykul (tekst
wyodrebniony przez Trafilatura/Readability + glowne zdjecie og:image),
bez elementow strony (ramki, nawigacja, rekomendacje).

Uruchomienie reczne: python3 scripts/brand_test.py --brand "AUTO FUTURE"
Wynik: JSON ze statystykami i krotkim fragmentem poczatku tekstu
(samej tresci artykulow nie zapisujemy ani nie publikujemy)."""
from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import feedparser  # noqa: E402

from enrich import _starts_with_junk, fetch_article_excerpt  # noqa: E402

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

# Marka testowa + 3 zrodla: pelny tekst w feedzie, jezyki PL/DE/EN.
BRAND_FEEDS = {
    "AUTO FUTURE": [
        {"name": "WysokieNapiecie", "lang": "PL", "url": "https://wysokienapiecie.pl/rss"},
        {"name": "Elektroauto-News", "lang": "DE", "url": "https://www.elektroauto-news.net/feed"},
        {"name": "The Drive", "lang": "EN", "url": "https://www.thedrive.com/feed"},
    ],
    "AI WORLD": [
        {"name": "Ars Technica", "lang": "EN", "url": "https://feeds.arstechnica.com/arstechnica/index"},
        {"name": "Digital Trends", "lang": "EN", "url": "https://www.digitaltrends.com/feed/"},
        {"name": "How-To Geek", "lang": "EN", "url": "https://feeds.howtogeek.com/howtogeek"},
    ],
}

JUNK_MARKERS = ("meistgeklickt", "meistgelesen", "most read", "related articles",
                "ähnliche artikel", "cookie", "newsletter", "zum artikel",
                "weiterlesen", "czytaj dalej")


def fetch_feed(url: str):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "application/rss+xml, application/atom+xml, application/xml, */*",
        "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
    })
    with urllib.request.urlopen(req, timeout=20) as resp:  # noqa: S310 (Quelle aus eigener Config)
        return feedparser.parse(resp.read(3_000_000))


def feed_text_and_images(entry) -> tuple[str, int]:
    candidates = [c.get("value", "") for c in entry.get("content", [])]
    candidates.append(entry.get("summary", "") or "")
    text, images = "", 0
    for cand in candidates:
        if not cand:
            continue
        images = max(images, len(re.findall(r"<img\b", cand)))
        stripped = html_lib.unescape(re.sub(r"<[^>]+>", " ", cand))
        stripped = re.sub(r"\s+", " ", stripped).strip()
        if len(stripped) > len(text):
            text = stripped
    return text, images


def test_feed(src: dict) -> dict:
    row = {"name": src["name"], "lang": src["lang"], "url": src["url"]}
    try:
        parsed = fetch_feed(src["url"])
        entries = [e for e in parsed.entries if e.get("link")]
        row["feed_items"] = len(entries)
        if not entries:
            row["verdict"] = "FAIL (brak wpisow z linkiem)"
            return row
        entry = entries[0]
        row["title"] = entry.get("title", "")[:120]
        feed_text, feed_images = feed_text_and_images(entry)
        row["feed_text_chars"] = len(feed_text)
        row["feed_images"] = feed_images
        img, text = fetch_article_excerpt(entry["link"], UA)
        row["main_image"] = bool(img)
        row["text_chars"] = len(text or "")
        low = (text or "").lower()
        row["junk_markers"] = [m for m in JUNK_MARKERS if m in low[:800]]
        row["starts_with_junk"] = _starts_with_junk(text or "")
        row["snippet"] = re.sub(r"\s+", " ", (text or "")[:200]).strip()
        ok = bool(text) and len(text) >= 400 and bool(img or feed_images) \
            and not row["starts_with_junk"]
        row["verdict"] = "OK (tylko artykul)" if ok else "FAIL"
    except Exception as exc:  # noqa: BLE001 - diagnostyka testowa
        row["verdict"] = f"ERROR {type(exc).__name__}: {exc}"
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description="Test marki: tylko artykul + glowne zdjecie")
    ap.add_argument("--brand", default="AUTO FUTURE")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    feeds = BRAND_FEEDS.get(args.brand)
    if not feeds:
        print(f"Nieznana marka: {args.brand}. Dostepne: {list(BRAND_FEEDS)}", file=sys.stderr)
        return 2
    report = {"brand": args.brand, "feeds": [test_feed(s) for s in feeds]}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

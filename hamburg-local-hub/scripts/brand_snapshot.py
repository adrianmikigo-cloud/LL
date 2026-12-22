#!/usr/bin/env python3
"""Snapshot marki AI MEDIA NETWORK dla strony na GitHub Pages.

Dla kazdego feeda marki pobiera najnowszy wpis (domyslnie 1), wyodrebnia
TYLKO tekst artykulu (Trafilatura/Readability z enrich.py; fallback: pelny
tekst z feeda, gdy ekstrakcja krotsza niz 400 znakow) oraz glowne zdjecie
(og:image / pierwsze zdjecie z feeda). Zapisuje JSON, ktory renderuje
strona /auto-future/ — sama tresc artykulow (bez elementow stron zrodelowych).

Uruchomienie reczne (przez GitHub Actions workflow brand-auto-future.yml):
python3 scripts/brand_snapshot.py --brand "AUTO FUTURE" --out data/brand-auto-future.json
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from brand_test import BRAND_FEEDS, feed_text_and_images, fetch_feed  # noqa: E402
from enrich import fetch_article_excerpt  # noqa: E402

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
MIN_TEXT = 400
MAX_TEXT = 20000


def feed_image(entry) -> str | None:
    for media in entry.get("media_content") or []:
        url = media.get("url")
        if url:
            return url
    for enc in entry.get("enclosures") or []:
        url = enc.get("href") or enc.get("url")
        if not url:
            continue
        ctype = (enc.get("type") or "")
        path = url.lower().split("?")[0]
        if ctype.startswith("image") or path.endswith((".jpg", ".jpeg", ".png", ".webp")):
            return url
    candidates = [c.get("value", "") for c in entry.get("content", [])]
    candidates.append(entry.get("summary", "") or "")
    for cand in candidates:
        match = re.search(r'<img[^>]+src="([^"]+)"', cand or "")
        if match:
            return html_lib.unescape(match.group(1))
    return None


def published_date(entry) -> str:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if parsed:
        return time.strftime("%Y-%m-%d", parsed)
    return (entry.get("published") or "")[:10]


def snapshot_entry(src, entry) -> dict:
    feed_text, _feed_imgs = feed_text_and_images(entry)
    link = entry.get("link", "")
    img, text = None, ""
    try:
        img, text = fetch_article_excerpt(link, UA)
    except Exception:  # noqa: BLE001 - fallback do tekstu z feeda ponizej
        img, text = None, ""
    if not text or len(text) < MIN_TEXT:
        text = feed_text
    if not img:
        img = feed_image(entry)
    return {
        "source": src["name"],
        "lang": src["lang"],
        "title": entry.get("title", ""),
        "url": link,
        "published": published_date(entry),
        "image": img,
        "text": (text or "")[:MAX_TEXT],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Snapshot marki: tylko artykul + glowne zdjecie")
    ap.add_argument("--brand", default="AUTO FUTURE")
    ap.add_argument("--limit", type=int, default=1, help="Artykulow na feed (domyslnie 1)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    feeds = BRAND_FEEDS.get(args.brand)
    if not feeds:
        print(f"Nieznana marka: {args.brand}. Dostepne: {list(BRAND_FEEDS)}", file=sys.stderr)
        return 2
    articles = []
    for src in feeds:
        try:
            parsed = fetch_feed(src["url"])
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            print(f"{src['name']}: FEED ERROR {type(exc).__name__}", file=sys.stderr)
            continue
        entries = [e for e in parsed.entries if e.get("link")][: args.limit]
        for entry in entries:
            art = snapshot_entry(src, entry)
            articles.append(art)
            print(f"{src['name']}: {len(art['text'])} znaków, zdjęcie={bool(art['image'])}")
    data = {
        "brand": args.brand,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "articles": articles,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Zapisano {len(articles)} artykulow -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

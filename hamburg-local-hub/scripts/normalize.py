"""Normalisierung von RSS-Einträgen in das einheitliche Item-Schema.

Ließt bewusst sparsam: nur Titel + kurzer, bereinigter Teaser werden gespeichert
(kein Volltext-Republishing). Fehlende Angaben bleiben null – es wird nichts erfunden.
"""
from __future__ import annotations

import hashlib
import html
import re
import time
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

try:
    from zoneinfo import ZoneInfo
except Exception:  # pragma: no cover - Fallback fuer Umgebungen ohne tzdata
    ZoneInfo = None  # type: ignore[assignment]
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from geocode import PlaceIndex

_TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "fbclid", "gclid"}

# Kategorien, die Nachrichten-Quellen per Stichwort überschreiben dürfen (Reihenfolge = Priorität)
_KEYWORD_CATEGORIES = ["verkehr", "sport", "stadtentwicklung", "veranstaltungen", "kultur", "leben"]

_EVENT_CATEGORIES = {"veranstaltungen", "kultur", "sport"}


def strip_html(text: str | None, max_chars: int = 500) -> str | None:
    if not text:
        return None
    text = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return None
    if len(text) > max_chars:
        text = text[: max_chars - 1].rstrip() + "…"
    return text


def canonicalize_url(url: str) -> str:
    if not url:
        return url
    parsed = urlparse(url.strip())
    query = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True)
             if k.lower() not in _TRACKING_PARAMS]
    query.sort(key=lambda kv: kv[0])
    path = parsed.path.rstrip("/") or "/"
    return urlunparse((
        parsed.scheme.lower() or "https",
        (parsed.hostname or "").lower(),
        path,
        "",
        urlencode(query),
        "",  # Fragment entfernen
    ))


def _sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def _struct_time_to_iso(st) -> str | None:
    if not st:
        return None
    try:
        dt = datetime.fromtimestamp(time.mktime(st), tz=timezone.utc)
    except (ValueError, OverflowError, OSError):
        return None
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _parse_date_string(raw: str | None) -> str | None:
    if not raw:
        return None
    try:
        dt = parsedate_to_datetime(raw)
    except (TypeError, ValueError):
        return None
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_entry_date(entry: dict) -> str | None:
    for key in ("published_parsed", "updated_parsed"):
        iso = _struct_time_to_iso(entry.get(key))
        if iso:
            return iso
    for key in ("published", "updated"):
        iso = _parse_date_string(entry.get(key))
        if iso:
            return iso
    return None


_MONTHS_DE = {
    "januar": 1, "februar": 2, "maerz": 3, "märz": 3, "april": 4, "mai": 5,
    "juni": 6, "juli": 7, "august": 8, "september": 9, "oktober": 10,
    "november": 11, "dezember": 12,
    "jan": 1, "feb": 2, "mär": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "sept": 9, "okt": 10, "nov": 11, "dez": 12,
}
_MONTH_RE = (
    r"(Januar|Februar|März|Maerz|April|Mai|Juni|Juli|August|September|"
    r"Oktober|November|Dezember|Jan|Feb|Mär|Apr|Jun|Jul|Aug|Sep|Sept|Okt|Nov|Dez)"
)


def _berlin_tz():
    if ZoneInfo is not None:
        try:
            return ZoneInfo("Europe/Berlin")
        except Exception:
            pass
    return timezone(timedelta(hours=1))


def _event_iso(year: int, month: int, day: int, hour: int = 0, minute: int = 0) -> str | None:
    """Datum (Europe/Berlin) als UTC-ISO-String; None bei ungueltigem Datum."""
    try:
        from datetime import date as _date  # lokal, vermeidet Import-Zyklen-Fragen
        _date(year, month, day)
        dt = datetime(year, month, day, hour, minute, tzinfo=_berlin_tz())
    except (ValueError, OverflowError):
        return None
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _time_after(text: str, end: int) -> tuple[int, int]:
    """Uhrzeit (HH:MM) direkt hinter einem Datum suchen – z. B. '22.12. · 18:30 Uhr:'."""
    m = re.search(r"(\d{1,2}):(\d{2})", text[end:end + 40])
    if m:
        hour, minute = int(m.group(1)), int(m.group(2))
        if hour < 24 and minute < 60:
            return hour, minute
    return 0, 0


def _extract_event_start_from_text(title, description, content_text, category, fetched_at):
    """Explizites Veranstaltungsdatum aus Titel/Teaser lesen (nur Event-Kategorien).

    Viele Kalender-Feeds schreiben das Datum in den Titel, z. B.
    'Di. 22.12. · 18:30 Uhr: Tanz ...'. Erkannt werden ISO-Daten, DD.MM.YYYY,
    'D. Monatsname [YYYY]' und jahrlose DD.MM.-Angaben (Jahr = Fetch-Jahr,
    bei mehr als 60 Tagen Vergangenheit naechstes Jahr). Es wird nichts
    erfunden: ohne ausdrueckliche Datumsangabe bleibt event_start None.
    """
    if category not in _EVENT_CATEGORIES:
        return None
    try:
        fetched_date = fetched_at.astimezone(_berlin_tz()).date()
    except Exception:
        try:
            fetched_date = fetched_at.date()
        except Exception:
            return None
    texts = [title or "", description or ""]
    if category == "veranstaltungen" and content_text:
        texts.append(content_text)

    def _yearless(day: int, month: int) -> int:
        year = fetched_date.year
        try:
            from datetime import date as _d
            cand = _d(year, month, day)
        except ValueError:
            return year
        if cand < fetched_date - timedelta(days=60):
            return year + 1
        return year

    for text in texts:
        # 1) ISO YYYY-MM-DD
        m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
        if m:
            hour, minute = _time_after(text, m.end())
            iso = _event_iso(int(m.group(1)), int(m.group(2)), int(m.group(3)), hour, minute)
            if iso:
                return iso
        # 2) Bereich mit Jahr: 22.–24.12.2026 / 22.-24.12.2026
        m = re.search(r"(\d{1,2})\.\s*[\u2013\u2014-]\s*(\d{1,2})\.(\d{1,2})\.(\d{4})", text)
        if m:
            hour, minute = _time_after(text, m.end())
            iso = _event_iso(int(m.group(4)), int(m.group(3)), int(m.group(1)), hour, minute)
            if iso:
                return iso
        # 3) Numerisch mit Jahr: 22.12.2026
        for m in re.finditer(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", text):
            hour, minute = _time_after(text, m.end())
            iso = _event_iso(int(m.group(3)), int(m.group(2)), int(m.group(1)), hour, minute)
            if iso:
                return iso
        # 4) Monatsname: 5. Januar 2027 / 5. Januar (jahrloes -> Fetch-Jahr/Rollover)
        m = re.search(r"(\d{1,2})\.?\s+" + _MONTH_RE + r"\.?\s*(\d{4})?", text, re.I)
        if m:
            month = _MONTHS_DE.get(m.group(2).lower().rstrip("."))
            if month:
                year = int(m.group(3)) if m.group(3) else _yearless(int(m.group(1)), month)
                hour, minute = _time_after(text, m.end())
                iso = _event_iso(year, month, int(m.group(1)), hour, minute)
                if iso:
                    return iso
        # 5) Bereich ohne Jahr: 30.12.–2.1.
        m = re.search(r"(\d{1,2})\.\s*[\u2013\u2014-]\s*(\d{1,2})\.(\d{1,2})\.", text)
        if m:
            year = _yearless(int(m.group(1)), int(m.group(3)))
            hour, minute = _time_after(text, m.end())
            iso = _event_iso(year, int(m.group(3)), int(m.group(1)), hour, minute)
            if iso:
                return iso
        # 6) Numerisch ohne Jahr: 22.12. (nicht Teil von DD.MM.YYYY)
        for m in re.finditer(r"(\d{1,2})\.(\d{1,2})\.(?!\d)", text):
            year = _yearless(int(m.group(1)), int(m.group(2)))
            hour, minute = _time_after(text, m.end())
            iso = _event_iso(year, int(m.group(2)), int(m.group(1)), hour, minute)
            if iso:
                return iso
    return None


def _extract_image_url(entry: dict) -> str | None:
    for media in entry.get("media_content") or []:
        url = media.get("url")
        if url:
            return url
    for enc in entry.get("enclosures") or []:
        if str(enc.get("type", "")).startswith("image/") and enc.get("href"):
            return enc["href"]
    for thumb in entry.get("media_thumbnail") or []:
        if thumb.get("url"):
            return thumb["url"]
    return None


def _extract_author(entry: dict) -> str | None:
    """Autor/Creator aus dem Feed (RSS <author>/<dc:creator>, Atom <author>) – falls vorhanden."""
    author = (entry.get("author") or "").strip()
    if author:
        return author[:200]
    detail = entry.get("author_detail") or {}
    if isinstance(detail, dict):
        name = (detail.get("name") or detail.get("email") or "").strip()
        if name:
            return name[:200]
    return None


def _extract_tags(entry: dict) -> list[str]:
    """Kategorien/Schlagworte des Eintrags aus dem Kanal (<category> / Atom <category>)."""
    tags: list[str] = []
    for tag in entry.get("tags") or []:
        if isinstance(tag, dict):
            term = (tag.get("term") or tag.get("label") or "").strip()
        else:
            term = str(tag).strip()
        if term and term not in tags:
            tags.append(term[:80])
    return tags[:25]


def _extract_guid(entry: dict) -> str | None:
    """GUID/id des Eintrags aus dem Feed, wie ihn die Quelle vergibt."""
    for key in ("id", "guid"):
        val = entry.get(key)
        if val:
            return str(val)[:500]
    return None


def _credit_text(val) -> str | None:
    if val is None:
        return None
    if isinstance(val, list):
        for item in val:
            txt = _credit_text(item)
            if txt:
                return txt
        return None
    if isinstance(val, dict):
        for key in ("content", "value", "name", "credit"):
            if val.get(key):
                return _credit_text(val[key])
        return None
    text = str(val).strip()
    if not text or re.fullmatch(r"[\s\-–—/\.]+", text):
        return None  # Platzhalter wie "---" aus manchen Feeds verwerfen
    return text[:300]


def _extract_image_credit(entry: dict) -> str | None:
    """Bildnachweis/Copyright aus dem Feed (media:credit), falls geliefert.

    feedparser legt Credits je nach Feed unterschiedlich ab (media_credit,
    media_content[].credit/.credits[].content, copyright) – defensiv suchen.
    """
    for key, val in entry.items():
        if "credit" in str(key).lower():
            txt = _credit_text(val)
            if txt:
                return txt
    for media in entry.get("media_content") or []:
        if not isinstance(media, dict):
            continue
        for key, val in media.items():
            if "credit" in str(key).lower() or "copyright" in str(key).lower():
                txt = _credit_text(val)
                if txt:
                    return txt
    return None


def _extract_geo(entry: dict) -> tuple[float | None, float | None]:
    """Geo-Koordinaten aus dem Feed (geo:lat/lon, georss:point), falls vorhanden."""
    lat = None
    lng = None
    for key in ("geo_latitude", "geo_lat", " latitude"):
        val = entry.get(key.strip())
        if val is not None:
            try:
                lat = float(val)
            except (TypeError, ValueError):
                pass
            break
    for key in ("geo_longitude", "geo_long", "geo_lng", "longitude"):
        val = entry.get(key)
        if val is not None:
            try:
                lng = float(val)
            except (TypeError, ValueError):
                pass
            break
    if (lat is None or lng is None) and entry.get("georss_point"):
        parts = str(entry["georss_point"]).replace(",", " ").split()
        if len(parts) >= 2:
            try:
                lat = float(parts[0])
                lng = float(parts[1])
            except ValueError:
                pass
    if lat is not None and not (-90 <= lat <= 90):
        lat = None
    if lng is not None and not (-180 <= lng <= 180):
        lng = None
    if lat is None or lng is None:
        return None, None
    return lat, lng


def _extract_updated_at(entry: dict) -> str | None:
    iso = _struct_time_to_iso(entry.get("updated_parsed"))
    if iso:
        return iso
    return _parse_date_string(entry.get("updated"))


def _to_int(val) -> int | None:
    try:
        n = int(float(val))
    except (TypeError, ValueError):
        return None
    return n if n >= 0 else None


def _media_credit(media: dict) -> str | None:
    for key, val in media.items():
        if "credit" in str(key).lower() or "copyright" in str(key).lower():
            txt = _credit_text(val)
            if txt:
                return txt
    return None


def _extract_content_text(entry: dict) -> str | None:
    """Volltext des Eintrags (content:encoded bevorzugt, sonst summary) mit
    erhaltenen Absatzumbrüchen; HTML wird entfernt."""
    raw = None
    for block in entry.get("content") or []:
        if isinstance(block, dict) and block.get("value"):
            raw = str(block["value"])
            break
    if not raw:
        raw = entry.get("summary") or entry.get("description") or ""
    if not raw:
        return None
    text = re.sub(r"(?is)</p\s*>|<br\s*/?>|</div\s*>", "\n\n", str(raw))
    text = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" +([.,!?;:…])", r"\1", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if not text:
        return None
    if len(text) > 20000:
        text = text[:19999].rstrip() + "…"
    return text


def _extract_images(entry: dict) -> list[dict]:
    """Alle Bilder des Eintrags (media:content, Bild-Enclosures, Thumbnails),
    per URL dedupliziert, höchstens 10."""
    out: list[dict] = []
    seen: set[str] = set()

    def add(url, credit=None, width=None, height=None):
        if url and url not in seen and len(out) < 10:
            seen.add(url)
            out.append({"url": str(url), "credit": credit, "width": width, "height": height})

    for media in entry.get("media_content") or []:
        if not isinstance(media, dict):
            continue
        mtype = str(media.get("type") or "")
        medium = str(media.get("medium") or "")
        if mtype.startswith("image/") or medium == "image" or not mtype:
            add(media.get("url"), _media_credit(media),
                _to_int(media.get("width")), _to_int(media.get("height")))
    for enc in entry.get("enclosures") or []:
        if isinstance(enc, dict) and str(enc.get("type", "")).startswith("image/"):
            add(enc.get("href") or enc.get("url"))
    for thumb in entry.get("media_thumbnail") or []:
        if isinstance(thumb, dict):
            add(thumb.get("url"))
    # Bilder, die nur im Artikel-HTML <img> stecken (content:encoded/summary)
    def _add_content_images(html_text: str) -> None:
        for tag in re.findall(r"(?is)<img\b[^>]*>", html_text):
            m = re.search(r"(?:src|data-src)\s*=\s*[" + "'" + '"' + r']([^"' + "'" + r']+)["' + "'" + r']', tag, re.I)
            if m:
                add(html.unescape(m.group(1)).strip())

    for block in entry.get("content") or []:
        if isinstance(block, dict) and block.get("value"):
            _add_content_images(str(block["value"]))
    if entry.get("summary"):
        _add_content_images(str(entry["summary"]))
    return out


def _extract_image_dimensions(entry: dict, image_url: str | None) -> tuple[int | None, int | None]:
    if not image_url:
        return None, None
    for media in entry.get("media_content") or []:
        if isinstance(media, dict) and media.get("url") == image_url:
            return _to_int(media.get("width")), _to_int(media.get("height"))
    return None, None


def _extract_authors(entry: dict) -> list[str]:
    """Alle Autorinnen/Autoren + Mitwirkenden (Atom authors/contributors)."""
    names: list[str] = []

    def push(val) -> None:
        text = str(val or "").strip()
        if text and text not in names and len(names) < 10:
            names.append(text[:200])

    for key in ("authors", "contributors"):
        for person in entry.get(key) or []:
            if isinstance(person, dict):
                push(person.get("name") or person.get("email"))
            else:
                push(person)
    detail = entry.get("author_detail") or {}
    if isinstance(detail, dict):
        push(detail.get("name") or detail.get("email"))
    if not names:
        push(_extract_author(entry))
    return names


def _extract_enclosures(entry: dict) -> list[dict]:
    """Nicht-Bild-Anhänge (Audio/Video/Dateien) des Eintrags."""
    out: list[dict] = []
    for enc in entry.get("enclosures") or []:
        if not isinstance(enc, dict) or len(out) >= 5:
            continue
        if str(enc.get("type", "")).startswith("image/"):
            continue
        url = enc.get("href") or enc.get("url")
        if not url:
            continue
        out.append({
            "url": str(url)[:1000],
            "type": str(enc["type"])[:100] if enc.get("type") else None,
            "length": _to_int(enc.get("length")),
        })
    return out


def _extract_rights(entry: dict) -> str | None:
    val = entry.get("rights")
    if isinstance(val, dict):
        val = val.get("value") or ""
    text = str(val or "").strip()
    return text[:500] if text else None


def _extract_comments_url(entry: dict) -> str | None:
    val = str(entry.get("comments") or "").strip()
    return val[:1000] if val.startswith("http") else None


def _extract_source_title(entry: dict) -> str | None:
    src = entry.get("source") or {}
    if isinstance(src, dict):
        text = str(src.get("title") or "").strip()
    else:
        text = str(src).strip()
    return text[:300] if text else None


def assign_category(default_category: str, title: str, description: str | None,
                    categories: list[dict]) -> str:
    """Quellen-Standardkategorie ist Primärsignal. Nur bei Nachrichten-Quellen
    dürfen starke Titel-Stichworte die Kategorie überschreiben."""
    if default_category != "nachrichten":
        return default_category
    by_slug = {c["slug"]: c for c in categories}
    haystack = (title or "").lower()
    for slug in _KEYWORD_CATEGORIES:
        cfg = by_slug.get(slug)
        if not cfg:
            continue
        for kw in cfg.get("keywords_de", []):
            if kw.lower() in haystack:
                return slug
    return default_category


def determine_status(*, official: bool, description, published_at, location) -> str:
    if official:
        return "official"
    if not description or not published_at or not location:
        return "incomplete"
    return "source_only"


def normalize_entry(entry: dict, source: dict, *, fetched_at: datetime,
                    places: PlaceIndex, categories: list[dict],
                    retention_days: int, content_origin: str = "rss") -> dict | None:
    """Gibt ein schema-konformes Item zurück oder None, wenn Titel/Link fehlen (rejected)."""
    title = strip_html(entry.get("title"), max_chars=300)
    link = (entry.get("link") or "").strip()
    if not title or not link:
        return None

    description = strip_html(entry.get("summary") or entry.get("description"))
    content_text = _extract_content_text(entry)
    if not description and content_text:
        description = content_text if len(content_text) <= 600 else content_text[:497].rstrip() + "…"
    published_at = parse_entry_date(entry)
    canonical_url = canonicalize_url(link)

    match = places.match(f"{title}. {description or ''}")
    location = match["location"] if match else None
    region = match["region"] if match else None
    lat = match["lat"] if match else None
    lng = match["lng"] if match else None
    # Geo-Koordinaten direkt aus dem Feed haben Vorrang vor der Text-Zuordnung.
    feed_lat, feed_lng = _extract_geo(entry)
    if feed_lat is not None:
        lat, lng = feed_lat, feed_lng

    category = assign_category(source.get("default_category", "nachrichten"), title, description, categories)

    # Event-Zeit: strukturiert aus dem Feed, sonst explizite Datumsangabe in
    # Titel/Teaser (nur Event-Kategorien; ohne Angabe bleibt sie None).
    event_start = _parse_date_string(str(entry["event_start"])) if entry.get("event_start") else None
    if not event_start:
        event_start = _extract_event_start_from_text(title, description, content_text, category, fetched_at)
    event_end = _parse_date_string(str(entry["event_end"])) if entry.get("event_end") else None

    expires_at_dt = fetched_at + timedelta(days=retention_days)
    if event_end:
        try:
            end_dt = datetime.fromisoformat(event_end.replace("Z", "+00:00"))
            if end_dt > fetched_at:
                expires_at_dt = end_dt
        except ValueError:
            pass

    content_hash = _sha1(f"{title.lower()}|{canonical_url}")
    item_id = f"{source['id']}-{_sha1(canonical_url)[:16]}"

    images = _extract_images(entry)
    image_url = _extract_image_url(entry)
    image_width, image_height = _extract_image_dimensions(entry, image_url)

    # Portal-Regel: nur Hauptbild + erste 400 Zeichen Text. Fuer neue
    # Eintraege kann fetch_rss.py beides durch Werte von der Originalseite
    # (og:image + Artikelanfang) ersetzen.
    if content_text and len(content_text) > 400:
        content_text = content_text[:400].rstrip()
    if description and len(description) > 400:
        description = description[:400].rstrip()
    if image_url:
        main_imgs = [im for im in images if im.get("url") == image_url]
        images = main_imgs[:1] if main_imgs else [
            {"url": image_url, "credit": _extract_image_credit(entry),
             "width": image_width, "height": image_height}
        ]
    elif images:
        images = images[:1]
        image_url = images[0].get("url")

    return {
        "id": item_id,
        "title": title,
        "description": description,
        "content_text": content_text,
        "category": category,
        "subcategory": source.get("subcategory"),
        "location": location,
        "region": region,
        "lat": lat,
        "lng": lng,
        "published_at": published_at,
        "updated_at": _extract_updated_at(entry),
        "event_start": event_start,
        "event_end": event_end,
        "address": None,
        "price": None,
        "image_url": image_url,
        "image_credit": _extract_image_credit(entry),
        "images": images,
        "image_width": image_width,
        "image_height": image_height,
        "author": _extract_author(entry),
        "authors": _extract_authors(entry),
        "comments_url": _extract_comments_url(entry),
        "rights": _extract_rights(entry),
        "source_title": _extract_source_title(entry),
        "enclosures": _extract_enclosures(entry),
        "guid": _extract_guid(entry),
        "tags": _extract_tags(entry),
        "language": source.get("language", "de"),
        "source_id": source["id"],
        "source_name": source.get("name", source["id"]),
        "source_url": canonical_url,
        "fetched_at": fetched_at.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "expires_at": expires_at_dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "content_origin": content_origin,
        "content_hash": content_hash,
        "status": determine_status(
            official=bool(source.get("official")),
            description=description,
            published_at=published_at,
            location=location,
        ),
    }

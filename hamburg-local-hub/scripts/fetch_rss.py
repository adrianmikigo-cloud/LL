#!/usr/bin/env python3
"""RSS-Pipeline: fällige Quellen abrufen -> normalisieren -> deduplizieren ->
validieren -> data/items.json + data/source-status.json schreiben.

Ein defekter Feed stoppt nie die ganze Pipeline (Fehler landen im Status).
Der Scheduler (GitHub Actions, alle 15 Min.) ruft dieses Skript auf; abgerufen
wird nur, was laut config/sources.json (interval_minutes) fällig ist.

Beispiele:
  python3 scripts/fetch_rss.py                 # nur fällige Quellen, live
  python3 scripts/fetch_rss.py --force         # alle aktivierten Quellen, live
  python3 scripts/fetch_rss.py --use-fixtures  # lokale Test-Feeds (tests/fixtures/*.xml)
  python3 scripts/fetch_rss.py --source ndr_hamburg --force
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import feedparser  # noqa: E402

from build_database import build  # noqa: E402
from geocode import load_place_index  # noqa: E402
from enrich import fetch_article_excerpt  # noqa: E402
from normalize import normalize_entry  # noqa: E402
from validate import load_json, make_validator  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
USER_AGENT = "HamburgLocalHub/0.1 (+https://github.com/adrianmikigo-cloud/LL; lokaler Nachrichten-Aggregator)"

def user_agent_for(source: dict) -> str:
    """Pro-Quelle eigener User-Agent (manche WAFs blocken Bot-UAs mit 403)."""
    return source.get("user_agent") or USER_AGENT


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _parse_iso(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def is_due(source: dict, status_by_id: dict, now: datetime, force: bool) -> bool:
    if force:
        return True
    last = status_by_id.get(source["id"], {})
    last_success = _parse_iso(last.get("last_success_at"))
    if last_success is None:
        return True
    interval = int(source.get("interval_minutes", 30))
    return now >= last_success + timedelta(minutes=interval)


def parse_feed_bytes(raw: bytes) -> tuple[list, str | None]:
    """Gibt (entries, error) zurück. error=None bei Erfolg."""
    feed = feedparser.parse(raw)
    if getattr(feed, "bozo", False) and not feed.entries:
        return [], f"Feed nicht parsebar: {getattr(feed, 'bozo_exception', 'unbekannt')}"
    return list(feed.entries), None


def fetch_live(source: dict) -> tuple[list, str | None]:
    request = urllib.request.Request(
        source["url"],
        headers={"User-Agent": user_agent_for(source), "Accept": "application/rss+xml, application/atom+xml, application/xml, */*"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:  # noqa: S310 (Quelle aus eigener Config)
        raw = response.read(2_000_000)
    return parse_feed_bytes(raw)


def fetch_fixture(source: dict, fixtures_dir: Path) -> tuple[list, str | None]:
    path = fixtures_dir / f"{source['id']}.xml"
    if not path.exists():
        return [], f"Fixture fehlt: {path.name}"
    return parse_feed_bytes(path.read_bytes())


ENRICH_MAX_PER_RUN = 120
RETRY_MAX_PER_RUN = 60


def _store_original(item: dict, img: str | None, text: str | None,
                    cleaned: set | None = None) -> bool:
    """Hauptbild + Volltext aus dem Original in den Eintrag uebernehmen.
    True, wenn sich etwas geaendert hat. Mit Text gilt der Eintrag als
    sauber geholt und landet in der cleaned-Liste."""
    changed = False
    if img:
        item["image_url"] = img
        item["images"] = [{"url": img, "credit": None, "width": None, "height": None}]
        item["image_width"] = None
        item["image_height"] = None
        changed = True
    if text:
        item["content_text"] = text  # Volltext
        item["description"] = text[:600].rstrip()  # Schema-Limit (Teaser)
        if cleaned is not None:
            cleaned.add(item.get("id"))  # mit fixem Parser geholt -> sauber
        changed = True
    return changed


def _accept_original_text(item: dict, text: str | None) -> bool:
    """Original-Text nur uebernehmen, wenn er ein echter Artikeltext ist:
    mindestens 400 Zeichen oder laenger als der bisherige Feed-Text.
    Knappe Paywall-/Teaser-Schnipsel (80-300 Zeichen) ersetzen sonst den
    Feed-Text und wuerden faelschlich als 'sauber geholt' markiert."""
    if not text:
        return False
    return len(text) >= 400 or len(text) > _item_text_len(item)


def _round_robin_by_source(items: list[dict]) -> list[dict]:
    """Eintraege quellenfair mischen: so deckt das Versuchs-Budget pro Lauf
    alle Quellen ab, statt nur die erste (z. B. Kurslisten mit hunderten
    neuen Eintraegen)."""
    groups: dict[str, list[dict]] = {}
    order: list[str] = []
    for item in items:
        sid = item.get("source_id") or ""
        if sid not in groups:
            groups[sid] = []
            order.append(sid)
        groups[sid].append(item)
    out: list[dict] = []
    idx = 0
    while len(out) < len(items):
        progressed = False
        for sid in order:
            if idx < len(groups[sid]):
                out.append(groups[sid][idx])
                progressed = True
        if not progressed:
            break
        idx += 1
    return out


def enrich_new_items(new_items: list[dict], existing_ids: set,
                     sources_by_id: dict, cleaned: set | None = None,
                     attempts: dict | None = None) -> int:
    """Neue Eintraege von der Originalseite anreichern: nur Hauptbild
    (og:image) + vollstaendigen Artikeltext. Nur fuer Eintraege, die
    noch nicht im Bestand sind; gedeckelt pro Lauf. Fehler (403, Timeout)
    lassen die Feed-Werte unveraendert, werden aber in attempts vermerkt,
    damit der naechste Lauf es noch einmal versucht (Retry-Queue) statt
    fuer immer beim Feed-Teaser zu bleiben."""
    changed = 0
    fetched = 0
    for item in _round_robin_by_source(new_items):
        if item.get("id") in existing_ids or fetched >= ENRICH_MAX_PER_RUN:
            continue
        fetched += 1
        source = sources_by_id.get(item.get("source_id"), {})
        img, text = fetch_article_excerpt(item.get("source_url") or "",
                                          user_agent_for(source))
        if not _accept_original_text(item, text):
            text = None  # Schnipsel: Feed-Text bleibt, Retry-Queue greift
        if _store_original(item, img, text, cleaned):
            changed += 1
        if attempts is not None:
            if text:
                attempts.pop(item.get("id"), None)
            else:
                iid = item.get("id")
                attempts[iid] = int(attempts.get(iid, 0)) + 1
    return changed


# Backfill fuer Bestandseintraege ist abgeschaltet (Nutzerwunsch):
# volle Texte gibt es nur noch fuer NEUE Eintraege (enrich_new_items).
BACKFILL_MAX_PER_RUN = 0
ENRICH_MAX_ATTEMPTS = 2


def _item_text_len(item: dict) -> int:
    return len(item.get("content_text") or item.get("description") or "")


def select_backfill_candidates(items: list[dict], attempts: dict, cap: int) -> list[dict]:
    """Bestandseintraege, deren Text noch nicht vollstaendig ist:
    gekuerzte (genau 400 Zeichen, aus dem frueheren 400er-Regime) zuerst,
    dann neueste. Eintraege mit mehr als 400 Zeichen sind bereits
    vollstaendig. Hoechstens ENRICH_MAX_ATTEMPTS Versuche pro Eintrag."""
    def _key(i):
        truncated = 1 if _item_text_len(i) >= 400 else 0
        return (truncated, i.get("published_at") or i.get("fetched_at") or "")

    cands = [i for i in items
             if _item_text_len(i) <= 400
             and i.get("content_origin") != "fixture"
             and int(attempts.get(i.get("id"), 0)) < ENRICH_MAX_ATTEMPTS]
    cands.sort(key=_key, reverse=True)
    return cands[:cap]


def backfill_existing(items: list[dict], sources_by_id: dict, attempts: dict) -> int:
    """Bestandseintraege vom Original mit dem vollstaendigen Text
    versorgen. Jeder Versuch zaehlt (auch Fehlschlaege) – hoechstens 2 pro
    Eintrag, damit blockierte Quellen die Warteschlange nicht blockieren."""
    changed = 0
    for item in select_backfill_candidates(items, attempts, BACKFILL_MAX_PER_RUN):
        attempts[item["id"]] = int(attempts.get(item["id"], 0)) + 1
        source = sources_by_id.get(item.get("source_id"), {})
        img, text = fetch_article_excerpt(item.get("source_url") or "", user_agent_for(source))
        updated = False
        if text and len(text) > _item_text_len(item):
            item["content_text"] = text  # Volltext
            item["description"] = text[:600].rstrip()  # Schema-Limit (Teaser)
            updated = True
        if img and img != item.get("image_url"):
            item["image_url"] = img
            item["images"] = [{"url": img, "credit": None, "width": None, "height": None}]
            item["image_width"] = None
            item["image_height"] = None
            updated = True
        if updated:
            changed += 1
    return changed


def select_retry_candidates(items: list[dict], attempts: dict, cleaned: set,
                            cap: int) -> list[dict]:
    """Neue Eintraege, deren Original-Text beim ersten Versuch fehlte
    (attempts aus enrich_new_items), noch nicht sauber geholt wurde und
    noch eine Versuchs-Chance hat. Bewusst getrennt vom alten Backfill:
    nur Eintraege, die schon einmal als NEU angefasst wurden."""
    cands = [i for i in items
             if 1 <= int(attempts.get(i.get("id"), 0)) < ENRICH_MAX_ATTEMPTS
             and i.get("id") not in cleaned
             and i.get("content_origin") != "fixture"]
    cands.sort(key=lambda i: (i.get("fetched_at") or i.get("published_at") or ""),
               reverse=True)
    return cands[:cap]


def retry_failed_enrichments(items: list[dict], sources_by_id: dict,
                             attempts: dict, cleaned: set,
                             cap: int = RETRY_MAX_PER_RUN) -> int:
    """Zweite Chance fuer neue Eintraege mit fehlgeschlagenem Original-Text
    (403/Timeout/JS gab es beim Neuzugang). Jeder Versuch zaehlt; danach
    bleibt der Feed-Text stehen – keine endlosen Wiederholungen."""
    changed = 0
    for item in select_retry_candidates(items, attempts, cleaned, cap):
        iid = item.get("id")
        attempts[iid] = int(attempts.get(iid, 0)) + 1
        source = sources_by_id.get(item.get("source_id"), {})
        img, text = fetch_article_excerpt(item.get("source_url") or "",
                                          user_agent_for(source))
        if not _accept_original_text(item, text):
            text = None
        if _store_original(item, img, text, cleaned):
            changed += 1
        if text:
            attempts.pop(iid, None)
    return changed


REENRICH_MAX_PER_RUN = 120


def _is_enriched_marker(item: dict) -> bool:
    """Text + Description stammen aus dem Original (enrich_new_items/
    Backfill setzen description = Anfang des Volltexts)."""
    text = item.get("content_text") or ""
    return len(text) > 600 and item.get("description") == text[:600].rstrip()


def select_reenrich_candidates(items: list[dict], cleaned: set, cap: int) -> list[dict]:
    """Bereits angereicherte Eintraege, die noch nicht bereinigt wurden."""
    cands = [i for i in items
             if _is_enriched_marker(i)
             and i.get("id") not in cleaned
             and i.get("content_origin") != "fixture"]
    cands.sort(key=lambda i: (i.get("published_at") or i.get("fetched_at") or ""), reverse=True)
    return cands[:cap]


def reenrich_existing(items: list[dict], sources_by_id: dict, cleaned: set,
                      cap: int = REENRICH_MAX_PER_RUN) -> int:
    """Einmalige Bereinigung von Eintraegen, deren Text mit dem alten
    Parser (laengster Kandidat inkl. Seitenleisten) geholt wurde.
    Jeder Eintrag wird genau einmal angefasst (cleaned-Liste im State);
    neue Eintraege traegt enrich_new_items direkt dort ein."""
    changed = 0
    for item in select_reenrich_candidates(items, cleaned, cap):
        cleaned.add(item["id"])
        source = sources_by_id.get(item.get("source_id"), {})
        img, text = fetch_article_excerpt(item.get("source_url") or "", user_agent_for(source))
        if _accept_original_text(item, text):
            item["content_text"] = text
            item["description"] = text[:600].rstrip()
            changed += 1
        if img and img != item.get("image_url"):
            item["image_url"] = img
            item["images"] = [{"url": img, "credit": None, "width": None, "height": None}]
            item["image_width"] = None
            item["image_height"] = None
    return changed


def run(args) -> int:
    config_dir: Path = args.config_dir
    data_dir: Path = args.data_dir
    now = _now()

    sources_cfg = load_json(config_dir / "sources.json")
    sources = sources_cfg["sources"]
    categories = load_json(config_dir / "categories.json")["categories"]
    places_cfg = load_json(config_dir / "districts.json")
    retention = load_json(config_dir / "retention.json")
    retention_days_map = retention.get("retention_days_by_category", {})
    places = load_place_index(places_cfg["places"])

    status_path = data_dir / "source-status.json"
    previous_status = load_json(status_path) if status_path.exists() else {"sources": []}
    status_by_id = {s["id"]: s for s in previous_status.get("sources", [])}

    items_path = data_dir / "items.json"
    existing_items = load_json(items_path) if items_path.exists() else []
    manual_path = data_dir / "manual.json"
    manual_items = load_json(manual_path) if manual_path.exists() else []
    archive_path = data_dir / "archive.json"
    existing_archive = load_json(archive_path) if archive_path.exists() else []
    enrich_state_path = data_dir / "enrich-state.json"
    enrich_attempts: dict = {}
    enrich_new_attempts: dict = {}
    enrich_cleaned: set = set()
    if not args.use_fixtures and enrich_state_path.exists():
        try:
            _state = load_json(enrich_state_path)
            enrich_attempts = dict(_state.get("attempts", {}))
            enrich_new_attempts = dict(_state.get("new_attempts", {}))
            enrich_cleaned = set(_state.get("cleaned2", []))  # v2: Parser-Fix, einmal neu wischen
        except Exception:
            enrich_attempts = {}
            enrich_new_attempts = {}
            enrich_cleaned = set()

    new_items: list[dict] = []
    status_rows: list[dict] = []
    live_successes = 0
    any_error = False

    selected = [s for s in sources if s.get("enabled", True)]
    if args.source:
        selected = [s for s in selected if s["id"] == args.source]
        if not selected:
            print(f"Unbekannte/deaktivierte Quelle: {args.source}", file=sys.stderr)
            return 2

    for source in selected:
        sid = source["id"]
        interval = int(source.get("interval_minutes", 30))
        due = is_due(source, status_by_id, now, force=args.force or args.use_fixtures)
        row = {
            "id": sid,
            "name": source.get("name", sid),
            "url": source.get("url"),
            "category": source.get("default_category"),
            "interval_minutes": interval,
            "last_attempt_at": None,
            "last_success_at": status_by_id.get(sid, {}).get("last_success_at"),
            "last_error": None,
            "items_fetched": 0,
            "status": "ok",
        }
        if not due:
            row["status"] = "skipped_not_due"
            print(f"– {sid}: nicht fällig (zuletzt {row['last_success_at']})")
            status_rows.append(row)
            continue

        row["last_attempt_at"] = _iso(now)
        print(f"→ {sid}: {source['url']}")
        try:
            if args.use_fixtures:
                entries, error = fetch_fixture(source, args.fixtures_dir)
            else:
                entries, error = fetch_live(source)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
            entries, error = [], f"{type(exc).__name__}: {exc}"

        if error:
            any_error = True
            row["status"] = "error"
            row["last_error"] = error
            print(f"  ! Fehler: {error}")
            status_rows.append(row)
            continue

        row["last_success_at"] = _iso(now)
        row["items_fetched"] = len(entries)
        if not args.use_fixtures:
            live_successes += 1
        retention_days = int(retention_days_map.get(source.get("default_category", ""), retention.get("default_days", 14)))
        origin = "fixture" if args.use_fixtures else "rss"
        accepted = 0
        for entry in entries:
            item = normalize_entry(
                entry, source, fetched_at=now, places=places, categories=categories,
                retention_days=retention_days, content_origin=origin,
            )
            if item is not None:
                new_items.append(item)
                accepted += 1
        print(f"  ✓ {len(entries)} Einträge, {accepted} übernommen")
        status_rows.append(row)

    # Deaktivierte Quellen in den Status übernehmen (transparent), ohne sie abzurufen.
    known_ids = {r["id"] for r in status_rows}
    for source in sources:
        if source["id"] not in known_ids:
            status_rows.append({
                "id": source["id"], "name": source.get("name", source["id"]), "url": source.get("url"),
                "category": source.get("default_category"),
                "interval_minutes": int(source.get("interval_minutes", 30)),
                "last_attempt_at": None,
                "last_success_at": status_by_id.get(source["id"], {}).get("last_success_at"),
                "last_error": None, "items_fetched": 0, "status": "disabled",
            })

    base_items = existing_items
    if live_successes > 0:
        # Sobald echte Daten fließen, verschwinden Demo-Fixtures aus dem Bestand.
        base_items = [i for i in base_items if i.get("content_origin") != "fixture"]

    sources_by_id = {s["id"]: s for s in sources}
    if not args.use_fixtures:
        backfilled = backfill_existing(base_items, sources_by_id, enrich_attempts)
        print(f"fetch_rss: Bestand vom Original aufgefuellt: {backfilled}")
        reenriched = reenrich_existing(base_items, sources_by_id, enrich_cleaned)
        print(f"fetch_rss: verunreinigte Volltexte bereinigt: {reenriched}")
        retried = retry_failed_enrichments(base_items, sources_by_id,
                                           enrich_new_attempts, enrich_cleaned)
        print(f"fetch_rss: fehlgeschlagene neue Original-Texte erneut versucht: {retried}")
        if new_items:
            known_ids = {i.get("id") for i in existing_items} | {i.get("id") for i in existing_archive}
            enriched = enrich_new_items(new_items, known_ids, sources_by_id,
                                        cleaned=enrich_cleaned,
                                        attempts=enrich_new_attempts)
            print(f"fetch_rss: Originalseiten angereichert: {enriched}")

    validator = make_validator(load_json(args.schema))
    built, stats, archive_list = build(base_items + new_items, manual_items, now=now,
                                       retention=retention, validator=validator,
                                       archive=existing_archive)
    print(f"fetch_rss: neu={len(new_items)} {stats}")

    data_dir.mkdir(parents=True, exist_ok=True)
    with items_path.open("w", encoding="utf-8") as fh:
        json.dump(built, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    # Aus der Live-Liste gefallene Einträge landen im Archiv statt im Nichts.
    with archive_path.open("w", encoding="utf-8") as fh:
        json.dump(archive_list, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    if not args.use_fixtures:
        alive_ids = {i.get("id") for i in built} | {i.get("id") for i in archive_list}
        enrich_attempts = {k: v for k, v in enrich_attempts.items() if k in alive_ids}
        enrich_new_attempts = {k: v for k, v in enrich_new_attempts.items() if k in alive_ids}
        enrich_cleaned = {c for c in enrich_cleaned if c in alive_ids}
        with enrich_state_path.open("w", encoding="utf-8") as fh:
            json.dump({"attempts": enrich_attempts, "new_attempts": enrich_new_attempts, "cleaned2": sorted(enrich_cleaned), "updated_at": _iso(now)}, fh, ensure_ascii=False, indent=2)
            fh.write("\n")

    status_doc = {"generated_at": _iso(now), "mode": "fixtures" if args.use_fixtures else "live",
                  "archive_items": len(archive_list), "sources": status_rows}
    with status_path.open("w", encoding="utf-8") as fh:
        json.dump(status_doc, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    if args.strict_feeds and any_error:
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="RSS-Feeds abrufen und Items-Datenbank aktualisieren")
    parser.add_argument("--config-dir", type=Path, default=ROOT / "config")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--fixtures-dir", type=Path, default=ROOT / "tests" / "fixtures")
    parser.add_argument("--schema", type=Path, default=ROOT / "schemas" / "item.schema.json")
    parser.add_argument("--use-fixtures", action="store_true", help="Lokale Fixture-Feeds statt Live-URLs nutzen (Demo/Test)")
    parser.add_argument("--force", action="store_true", help="Interval ignorieren, alle aktivierten Quellen abrufen")
    parser.add_argument("--source", help="Nur diese source_id abrufen")
    parser.add_argument("--strict-feeds", action="store_true", help="Exit 1, wenn irgendein fälliger Feed fehlschlägt")
    args = parser.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())

"""Deduplizierung über ID/URL/Hash/Titel."""
from deduplicate import deduplicate


def make_item(item_id, title, url, *, origin="rss", status="source_only", chash=None):
    return {
        "id": item_id, "title": title, "source_url": url, "content_origin": origin,
        "status": status, "content_hash": chash or item_id,
    }


def test_same_url_different_id_deduped():
    a = make_item("s1-aaa", "Titel A", "https://x.de/a")
    b = make_item("s2-bbb", "Titel A (leicht anders)", "https://x.de/a")
    kept, removed = deduplicate([a, b])
    assert len(kept) == 1 and len(removed) == 1


def test_same_normalized_title_across_sources():
    a = make_item("ndr-1", "Neue Fahrradstraße in Eimsbüttel eröffnet", "https://ndr.de/1")
    b = make_item("mopo-1", "neue fahrradstrasse in eimsbüttel eröffnet!", "https://mopo.de/1")
    kept, removed = deduplicate([a, b])
    assert len(kept) == 1 and len(removed) == 1
    assert kept[0]["id"] == "ndr-1"


def test_fixture_replaced_by_live_with_same_title():
    fixture_item = make_item("ndr-9", "Gleicher Titel", "https://ndr.de/alt", origin="fixture")
    live_item = make_item("ndr-10", "Gleicher Titel", "https://ndr.de/neu", origin="rss")
    kept, removed = deduplicate([fixture_item, live_item])
    assert len(kept) == 1
    assert kept[0]["id"] == "ndr-10"


def test_distinct_items_kept():
    a = make_item("s1-1", "Eins", "https://x.de/1")
    b = make_item("s1-2", "Zwei", "https://x.de/2")
    kept, removed = deduplicate([a, b])
    assert len(kept) == 2 and len(removed) == 0


def test_more_complete_duplicate_wins():
    old = make_item("n-1", "Meldung", "https://x.de/1")
    new = make_item("n-1", "Meldung", "https://x.de/1")
    new["image_credit"] = "picture alliance"
    new["author"] = "dpa"
    kept, removed = deduplicate([old, new])
    assert len(kept) == 1 and len(removed) == 1
    assert kept[0].get("image_credit") == "picture alliance"


def test_newer_fetch_wins_on_equal_completeness():
    old = make_item("n-2", "Neuigkeit", "https://x.de/2")
    old["fetched_at"] = "2026-12-20T08:00:00+00:00"
    new = make_item("n-2", "Neuigkeit", "https://x.de/2")
    new["fetched_at"] = "2026-12-22T08:00:00+00:00"
    new["title"] = "Neuigkeit (aktualisiert)"
    kept, removed = deduplicate([old, new])
    assert len(kept) == 1
    assert kept[0]["title"] == "Neuigkeit (aktualisiert)"


def test_placeholder_credit_does_not_count_as_complete():
    old = make_item("n-3", "Meldung X", "https://x.de/3")
    old["image_credit"] = "---"
    old["fetched_at"] = "2026-12-20T08:00:00+00:00"
    new = make_item("n-3", "Meldung X", "https://x.de/3")
    new["fetched_at"] = "2026-12-22T08:00:00+00:00"
    kept, removed = deduplicate([old, new])
    assert len(kept) == 1
    assert not kept[0].get("image_credit")


def test_removed_duplicate_is_returned_for_archive():
    old = make_item("s-1", "Gleicher Titel", "https://x.de/1")
    new = make_item("s-2", "Gleicher Titel", "https://x.de/2", origin="rss")
    new["author"] = "dpa"
    kept, removed = deduplicate([old, new])
    assert len(kept) == 1 and kept[0]["id"] == "s-2"
    # Der Verlierer bleibt erhalten (wandert ins Archiv) statt zu verschwinden
    assert [r["id"] for r in removed] == ["s-1"]

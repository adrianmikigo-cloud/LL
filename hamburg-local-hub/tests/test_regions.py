"""Regionen-Konfiguration: jede Quelle hat eine gueltige Region, Orte sind verlinkt."""
import json

from conftest import load_config


def _regions():
    return load_config("regions.json")


def test_region_slugs_unique_and_groups_exist():
    cfg = _regions()
    slugs = [r["slug"] for r in cfg["regions"]]
    assert len(slugs) == len(set(slugs))
    group_slugs = {g["slug"] for g in cfg["groups"]}
    assert group_slugs
    for region in cfg["regions"]:
        assert region["group"] in group_slugs, region["slug"]
        assert region["label_de"] and region["description_de"]


def test_every_source_has_valid_region(sources_by_id):
    valid = {r["slug"] for r in _regions()["regions"]}
    assert sources_by_id, "sources.json leer?"
    for source_id, source in sources_by_id.items():
        assert source.get("region") in valid, f"{source_id}: region={source.get('region')!r}"


def test_region_places_exist_in_districts():
    place_names = {p["name"] for p in load_config("districts.json")["places"]}
    for region in _regions()["regions"]:
        for place in region["places"]:
            assert place in place_names, f"{region['slug']} -> unbekannter Ort {place!r}"


def test_key_regions_present():
    slugs = {r["slug"] for r in _regions()["regions"]}
    for expected in ("hamburg", "harburg", "norderstedt", "pinneberg", "luebeck", "kiel", "flensburg", "rostock"):
        assert expected in slugs


def test_regions_json_is_valid_json_with_places():
    cfg = _regions()
    assert isinstance(cfg["regions"], list) and len(cfg["regions"]) >= 20
    # districts bleiben normales JSON (vom Geocoder gelesen)
    districts = load_config("districts.json")
    assert any(p["name"] == "Kiel" for p in districts["places"])
    assert any(p["name"] == "Lübeck" for p in districts["places"])
    json.dumps(cfg, ensure_ascii=False)

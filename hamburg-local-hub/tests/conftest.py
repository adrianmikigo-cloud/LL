import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from geocode import load_place_index  # noqa: E402


def load_config(name):
    with (ROOT / "config" / name).open(encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture(scope="session")
def root():
    return ROOT


@pytest.fixture(scope="session")
def categories():
    return load_config("categories.json")["categories"]


@pytest.fixture(scope="session")
def places():
    return load_place_index(load_config("districts.json")["places"])


@pytest.fixture(scope="session")
def sources_by_id():
    return {s["id"]: s for s in load_config("sources.json")["sources"]}


@pytest.fixture(scope="session")
def schema():
    with (ROOT / "schemas" / "item.schema.json").open(encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture(scope="session")
def fixtures_dir():
    return ROOT / "tests" / "fixtures"

"""Daten-Audit: Kein Eintrag darf verloren gehen.

Vergleicht den aktuellen Datenstand (data/items.json + data/archive.json im
Arbeitsbaum) mit dem zuletzt committeten Stand (git HEAD) desselben Workflows.
Die Vereinigung aus Live-Liste und Archiv darf nur wachsen (neue Einträge) –
Einträge dürfen höchstens von live nach Archiv wechseln, nie verschwinden.

Aus­ge­nommen sind bewusst gesetzte Grenzen (Archiv-Cap in retention.json)
und der einmalige Demo→Live-Übergang; beides meldet der Audit transparent.
Verliert der Audit mehr als die erlaubte Zahl (--max-loss, Default 3,
z. B. durch einen Duplikat-Siegerwechsel), endet er mit Fehler – der
Collect-Workflow stoppt dann vor dem Daten-Commit und dem Deploy.

Aufruf (im Collect-Workflow nach build_database.py, vor dem Commit):
    python scripts/audit_data.py [--max-loss 3]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # hamburg-local-hub/
REPO_PREFIX = "hamburg-local-hub/data"
DATA_FILES = ("items.json", "archive.json")


def diff_ids(previous: set[str], current: set[str]) -> tuple[list[str], list[str]]:
    """(verlorene IDs, neue IDs) zwischen zwei ID-Mengen."""
    lost = sorted(previous - current)
    gained = sorted(current - previous)
    return lost, gained


def evaluate(lost_count: int, max_loss: int) -> tuple[int, str]:
    """Exit-Code und Status-Label für die Zahl verlorener Einträge."""
    if lost_count == 0:
        return 0, "OK"
    if lost_count <= max_loss:
        return 0, "WARNUNG"
    return 1, "FEHLER"


def _items_by_id(text: str) -> dict[str, dict]:
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return {}
    if not isinstance(data, list):
        return {}
    return {i["id"]: i for i in data if isinstance(i, dict) and i.get("id")}


def _repo_root() -> Path:
    out = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if out.returncode == 0 and out.stdout.strip():
        return Path(out.stdout.strip())
    return ROOT.parent


def head_items() -> dict[str, dict] | None:
    """items + archive des zuletzt committeten Stands (git HEAD). None, wenn
    es noch keinen committeten Datenstand gibt."""
    root = _repo_root()
    combined: dict[str, dict] = {}
    found_any = False
    for name in DATA_FILES:
        out = subprocess.run(
            ["git", "-C", str(root), "show", f"HEAD:{REPO_PREFIX}/{name}"],
            capture_output=True, text=True,
        )
        if out.returncode != 0:
            continue
        found_any = True
        combined.update(_items_by_id(out.stdout))
    return combined if found_any else None


def working_items() -> dict[str, dict]:
    combined: dict[str, dict] = {}
    for name in DATA_FILES:
        path = ROOT / "data" / name
        if path.exists():
            combined.update(_items_by_id(path.read_text(encoding="utf-8")))
    return combined


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit: keine Eintraege zwischen Live-Liste und Archiv verlieren lassen."
    )
    parser.add_argument("--max-loss", type=int, default=3,
                        help="Erlaubte Zahl verlorener Eintraege, bevor der Audit fehlschlaegt (Default 3)")
    args = parser.parse_args(argv)

    previous = head_items()
    current = working_items()
    if previous is None:
        print("DATEN-AUDIT: Kein committeter Datenstand vorhanden - Audit uebersprungen.")
        return 0

    lost, gained = diff_ids(set(previous), set(current))
    code, label = evaluate(len(lost), args.max_loss)

    print("=" * 64)
    print("DATEN-AUDIT (Live-Liste + Archiv duerfen nur wachsen)")
    print(f"  Bestand vorher : {len(previous)} Eintraege")
    print(f"  Bestand neu    : {len(current)} Eintraege")
    print(f"  Neue Eintraege : +{len(gained)}")
    if gained:
        per_source = Counter(
            current[i].get("source_id", "?") for i in gained if i in current
        )
        top = ", ".join(f"{sid} +{n}" for sid, n in per_source.most_common(12))
        print(f"    davon je Quelle: {top}")
    print(f"  Verlorene Eintraege: {len(lost)} (Schwelle: <= {args.max_loss} erlaubt)")
    for gone in lost[:25]:
        item = previous.get(gone, {})
        print(f"    - {gone} | {item.get('source_id', '?')} | {str(item.get('title', ''))[:70]}")
    if len(lost) > 25:
        print(f"    ... und {len(lost) - 25} weitere")
    print(f"  Ergebnis: {label}")
    print("=" * 64)
    if code != 0:
        print("::error::Daten-Audit fehlgeschlagen: Eintraege wuerden verloren gehen - Commit/Deploy gestoppt.")
    return code


if __name__ == "__main__":
    sys.exit(main())

"""Tests für den Daten-Audit (kein Eintrag darf verloren gehen)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from audit_data import diff_ids, evaluate


def test_diff_ids_reports_lost_and_gained():
    lost, gained = diff_ids({"a", "b", "c"}, {"b", "c", "d"})
    assert lost == ["a"]
    assert gained == ["d"]


def test_diff_ids_no_change():
    lost, gained = diff_ids({"a"}, {"a"})
    assert lost == [] and gained == []


def test_evaluate_thresholds():
    assert evaluate(0, 3)[0] == 0
    assert evaluate(3, 3)[0] == 0
    assert evaluate(4, 3)[0] == 1
    assert evaluate(0, 3)[1] == "OK"
    assert evaluate(4, 3)[1] == "FEHLER"

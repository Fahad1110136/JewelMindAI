"""Forecast artifact tests. Run: python -m pytest tests/test_forecast.py -v"""
import json
from pathlib import Path
import pytest

JSON = Path("outputs/forecast.json")

def test_forecast_file_exists():
    assert JSON.exists(), "run step3 first"

def test_preliminary_flag_is_set():
    s = json.loads(JSON.read_text())
    assert s["preliminary"] is True
    assert len(s["data_warning"]) > 20
    assert "not statistically meaningful" in s["data_warning"].lower()

def test_all_ten_categories_present():
    s = json.loads(JSON.read_text())
    assert len(s["results"]) == 10

def test_required_fields_per_category():
    s = json.loads(JSON.read_text())
    for r in s["results"]:
        if "skipped" in r:
            continue
        for k in ("category", "rf_next_week", "baseline_next_week",
                  "rf_mae", "baseline_mae", "last_4_actual"):
            assert k in r, f"missing {k} for {r.get('category')}"

def test_forecasts_and_mae_are_non_negative():
    s = json.loads(JSON.read_text())
    for r in s["results"]:
        if "skipped" in r:
            continue
        assert r["rf_next_week"] >= 0
        assert r["baseline_next_week"] >= 0
        assert r["rf_mae"] >= 0
        assert r["baseline_mae"] >= 0

def test_last_4_actuals_match_summary():
    """Cross-check: forecast.json last_4_actual must match summary.json weekly tail."""
    forecast = json.loads(JSON.read_text())
    summary = json.loads(Path("outputs/summary.json").read_text())
    summary_tails = {
        c["name"]: [w["units"] for w in c["weekly"][-4:]]
        for c in summary["categories"]
    }
    for r in forecast["results"]:
        if "skipped" in r:
            continue
        assert r["last_4_actual"] == summary_tails[r["category"]], r["category"]
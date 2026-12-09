"""Pipeline artifact tests.

Run:  python -m pytest tests/ -v
Prerequisite: pipeline/step2_clean_and_aggregate.py has been run,
so that outputs/cleaned_weekly_sales.csv and outputs/summary.json exist.
"""
import json
from pathlib import Path

import pandas as pd
import pytest


CSV = Path("outputs/cleaned_weekly_sales.csv")
JSON = Path("outputs/summary.json")

EXPECTED_CATEGORIES = {
    "Bridal Jewellery Sets",
    "Necklaces & Necklace Sets",
    "Bangles, Kangan & Karay",
    "Earrings & Tops",
    "Rings",
    "Lockets",
    "Bracelets",
    "Bridal Head & Forehead Ornaments",
    "Hair Accessories",
    "Other Accessories",
}


def test_output_files_exist():
    assert CSV.exists(), "run step2 first"
    assert JSON.exists(), "run step2 first"


def test_csv_shape():
    df = pd.read_csv(CSV)
    assert len(df) == 110
    assert df["week_start"].nunique() == 11
    assert df["category"].nunique() == 10


def test_categories_are_the_ten_known():
    df = pd.read_csv(CSV)
    assert set(df["category"].unique()) == EXPECTED_CATEGORIES


def test_units_are_clean():
    df = pd.read_csv(CSV)
    assert df["units"].notna().all()
    assert (df["units"] >= 0).all()
    assert (df["units"] == df["units"].astype(int)).all()


def test_no_duplicate_week_category():
    df = pd.read_csv(CSV)
    assert not df.duplicated(subset=["week_start", "category"]).any()


def test_week_end_equals_week_start_plus_6():
    df = pd.read_csv(CSV, parse_dates=["week_start", "week_end"])
    assert ((df["week_end"] - df["week_start"]).dt.days == 6).all()


def test_summary_coverage():
    with open(JSON) as f:
        s = json.load(f)
    assert s["coverage"]["rows_filled"] == 110
    assert s["coverage"]["weeks_filled"] == 11
    assert s["coverage"]["categories"] == 10
    assert s["coverage"]["first_week"] == "2024-10-14"
    assert s["coverage"]["last_week"] == "2024-12-23"
    assert s["coverage"]["quality_breakdown"] == {"Owner recollection": 110}


def test_each_category_block_is_consistent():
    with open(JSON) as f:
        s = json.load(f)
    assert len(s["categories"]) == 10
    for cat in s["categories"]:
        assert cat["weeks"] == 11, f"{cat['name']} has {cat['weeks']} weeks"
        assert len(cat["weekly"]) == 11
        assert cat["total"] == sum(w["units"] for w in cat["weekly"])
        assert cat["min"] <= cat["avg"] <= cat["max"]


def test_summary_matches_csv():
    df = pd.read_csv(CSV)
    with open(JSON) as f:
        s = json.load(f)
    csv_totals = df.groupby("category")["units"].sum().to_dict()
    for cat in s["categories"]:
        assert cat["total"] == int(csv_totals[cat["name"]])
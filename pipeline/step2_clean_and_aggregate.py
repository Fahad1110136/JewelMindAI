"""Step 2: clean the weekly sales sheet, export tidy CSV and JSON summary.

Run:  python pipeline/step2_clean_and_aggregate.py
Needs: pandas, openpyxl (already installed)
"""
import json
from pathlib import Path
import pandas as pd

FILE = "data/jewelmind_weekly_sales.xlsx"
OUT_DIR = Path("outputs")
OUT_DIR.mkdir(exist_ok=True)

# 1. Load and filter, exactly like step 1
df = pd.read_excel(FILE, sheet_name="Sales Data", usecols="A:E")
df.columns = ["week_start", "week_end", "category", "units", "quality"]
df = df.dropna(subset=["units"]).copy()
df["week_start"] = pd.to_datetime(df["week_start"])
df["units"] = df["units"].astype(int)

# 2. Recompute week_end ourselves; do not trust Excel formulas
df["week_end"] = df["week_start"] + pd.Timedelta(days=6)

# 3. Stable chronological order, so CSV diffs are readable later
df = df.sort_values(["category", "week_start"]).reset_index(drop=True)

# 4. Write the canonical cleaned CSV
csv_path = OUT_DIR / "cleaned_weekly_sales.csv"
df.to_csv(csv_path, index=False)
print(f"Wrote {csv_path}  ({len(df)} rows)")

# 5. Build the frontend-ready summary
categories = []
for cat, sub in df.groupby("category", sort=True):
    sub = sub.sort_values("week_start")
    weekly = [
        {"week": row.week_start.date().isoformat(), "units": int(row.units)}
        for row in sub.itertuples()
    ]
    u = sub["units"]
    categories.append({
        "name": str(cat),
        "weeks": int(len(sub)),
        "avg": round(float(u.mean()), 2),
        "min": int(u.min()),
        "max": int(u.max()),
        "total": int(u.sum()),
        "weekly": weekly,
    })

summary = {
    "generated_from": FILE,
    "coverage": {
        "rows_filled": int(len(df)),
        "weeks_filled": int(df["week_start"].nunique()),
        "first_week": df["week_start"].min().date().isoformat(),
        "last_week": df["week_start"].max().date().isoformat(),
        "categories": int(df["category"].nunique()),
        "quality_breakdown": {k: int(v) for k, v in df["quality"].value_counts().items()},
    },
    "categories": categories,
}

json_path = OUT_DIR / "summary.json"
with open(json_path, "w") as f:
    json.dump(summary, f, indent=2)
print(f"Wrote {json_path}  ({len(categories)} categories)")
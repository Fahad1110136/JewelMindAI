"""Step 3: forecast next week per category; compare Random Forest to a
moving-average baseline. Writes outputs/forecast.json.

Run:  python pipeline/step3_forecast.py
Needs: pandas, numpy, scikit-learn
"""
import json
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

CSV = "outputs/cleaned_weekly_sales.csv"
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)

FEATURES = ["lag_1", "lag_2", "rolling_mean_4", "week_of_year"]

df = pd.read_csv(CSV, parse_dates=["week_start"])

results = []
for cat, sub in df.groupby("category", sort=True):
    sub = sub.sort_values("week_start").reset_index(drop=True)
    series = sub["units"].astype(float)

    if len(sub) < 8:
        results.append({"category": cat, "skipped": "insufficient history"})
        continue

    feat = sub.assign(
        lag_1=series.shift(1),
        lag_2=series.shift(2),
        rolling_mean_4=series.shift(1).rolling(4).mean(),
        week_of_year=sub["week_start"].dt.isocalendar().week.astype(int),
    ).dropna()

    if len(feat) < 5:
        results.append({"category": cat, "skipped": "not enough after features"})
        continue

    train = feat.iloc[:-3]
    test = feat.iloc[-3:]
    if len(train) < 3 or len(test) < 1:
        results.append({"category": cat, "skipped": "train/test too small"})
        continue

    # Random Forest
    rf = RandomForestRegressor(
        n_estimators=100, max_depth=3, min_samples_leaf=2, random_state=42
    )
    rf.fit(train[FEATURES], train["units"])
    rf_pred = rf.predict(test[FEATURES])
    rf_mae = float(mean_absolute_error(test["units"], rf_pred))

    # Baseline: mean of last 4 training weeks, held flat
    baseline_val = float(train["units"].tail(4).mean())
    baseline_pred = [baseline_val] * len(test)
    baseline_mae = float(mean_absolute_error(test["units"], baseline_pred))

    # Next-week forecast (features computed from the full series)
    next_lag_1 = float(series.iloc[-1])
    next_lag_2 = float(series.iloc[-2])
    next_rolling_mean_4 = float(series.iloc[-4:].mean())
    next_week = sub["week_start"].iloc[-1] + pd.Timedelta(days=7)
    next_week_of_year = int(next_week.isocalendar().week)

    X_next = pd.DataFrame([{
        "lag_1": next_lag_1,
        "lag_2": next_lag_2,
        "rolling_mean_4": next_rolling_mean_4,
        "week_of_year": next_week_of_year,
    }])
    next_rf = float(rf.predict(X_next)[0])
    next_baseline = next_rolling_mean_4

    results.append({
        "category": cat,
        "weeks_used": int(len(sub)),
        "train_weeks": int(len(train)),
        "test_weeks": int(len(test)),
        "last_4_actual": [int(x) for x in series.iloc[-4:]],
        "baseline_next_week": round(next_baseline, 2),
        "rf_next_week": round(next_rf, 2),
        "baseline_mae": round(baseline_mae, 2),
        "rf_mae": round(rf_mae, 2),
        "rf_beats_baseline": bool(rf_mae < baseline_mae),
    })

out = {
    "preliminary": True,
    "data_warning": (
        "Only 11 weeks of data; forecast trained on 4 weeks and tested on 3 per "
        "category. Not statistically meaningful. Not a validated seasonal model. "
        "Presented to demonstrate the forecasting pipeline; FYP-II will retrain on "
        ">= 6 months of data including Eid and wedding-season weeks."
    ),
    "method": {
        "features": FEATURES,
        "model": "RandomForestRegressor(n_estimators=100, max_depth=3, min_samples_leaf=2)",
        "baseline": "mean of last 4 training weeks, held constant",
        "metric": "mean_absolute_error",
        "split": "chronological, last 3 weeks held out for test",
    },
    "results": results,
}

with open(OUT / "forecast.json", "w") as f:
    json.dump(out, f, indent=2)

print(f"Wrote {OUT}/forecast.json")
for r in results:
    if "skipped" in r:
        print(f"{r['category']:35s} SKIPPED ({r['skipped']})")
    else:
        print(
            f"{r['category']:35s} "
            f"baseline_MAE={r['baseline_mae']:6.2f}  "
            f"rf_MAE={r['rf_mae']:6.2f}  "
            f"next_rf={r['rf_next_week']:6.2f}  "
            f"next_base={r['baseline_next_week']:6.2f}"
        )
"""Step 1: load the weekly sales sheet and check it.

Run:  python step1_load_and_check.py
Needs: pip install pandas openpyxl
"""
import pandas as pd

FILE = "data/jewelmind_weekly_sales.xlsx"

# 1. Read only the 'Sales Data' sheet and keep the columns we need.
df = pd.read_excel(FILE, sheet_name="Sales Data", usecols="A:E")
df.columns = ["week_start", "week_end", "category", "units", "quality"]

# 2. Keep only rows where the owner gave a number (blank = unknown).
df = df.dropna(subset=["units"]).copy()
df["week_start"] = pd.to_datetime(df["week_start"])
df["units"] = df["units"].astype(int)

# 3. Checks (each prints PASS or FAIL)
def check(name, ok):
    print(("PASS  " if ok else "FAIL  ") + name)
    return ok

check("every week starts on a Monday", (df["week_start"].dt.day_of_week == 0).all())
check("units are whole numbers >= 0", (df["units"] >= 0).all())
check("no duplicate week + category rows",
      not df.duplicated(subset=["week_start", "category"]).any())

# 4. Summary: how much data do we really have?
print()
print("Rows with units :", len(df))
print("Weeks           :", df["week_start"].nunique(),
      "(" + df["week_start"].min().date().isoformat(), "to",
      df["week_start"].max().date().isoformat() + ")")
print("Categories      :", df["category"].nunique())
print("Data quality    :", df["quality"].value_counts().to_dict())
print()
print(df.groupby("category")["units"].agg(["count", "mean", "min", "max"]).round(1))

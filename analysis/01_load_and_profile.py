"""
Pandas-only ETL and analysis for the Sales Dashboard case study.
No SQLite, no external DB. All in-memory / CSV.
"""
import pandas as pd, os, glob, json
from datetime import datetime

BASE = r"D:\case study"
DATA = BASE + r"\Sales_Master_Apr25_to_Nov26"
OUT = BASE + r"\med_analytics\outputs"
os.makedirs(OUT, exist_ok=True)
os.makedirs(BASE + r"\med_analytics\data", exist_ok=True)

print("=" * 60)
print("STEP 1: Load all sales files (pandas only)")
print("=" * 60)

frames = []
file_stats = []
for f in sorted(glob.glob(DATA + r"\*.xlsx")):
    if os.path.basename(f).startswith("~$"):
        continue
    d = pd.read_excel(f)
    file_stats.append({
        "file": os.path.basename(f),
        "rows": len(d),
        "cols": d.shape[1],
    })
    frames.append(d)
    print(f"  {os.path.basename(f)}: {len(d):,} rows")

sales = pd.concat(frames, ignore_index=True)
print(f"\nTotal sales rows: {len(sales):,}")
print(f"Total columns: {sales.shape[1]}")

# Month column: Excel serial -> date
def excel_to_date(v):
    try:
        if pd.isna(v):
            return pd.NaT
        return pd.Timestamp('1899-12-30') + pd.Timedelta(days=float(v))
    except Exception:
        return pd.NaT

if sales['Month Y/Y'].dtype == object or str(sales['Month Y/Y'].dtype).startswith('T'):
    sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
else:
    sales['Month'] = sales['Month Y/Y'].apply(excel_to_date)

# Normalize year
sales['Year'] = sales['Year'].astype(str).str.strip()

print(f"Date range: {sales['Month'].min().date()} to {sales['Month'].max().date()}")
print(f"Unique sales persons: {sales['Sales Person Name'].nunique()}")
print(f"Total revenue (Rs): {sales['Value (Net Sales)'].sum():,.2f}")

# Save raw combined for reuse
sales.to_csv(base + r"\med_analytics\data\sales_raw_combined.csv", index=False)
pd.DataFrame(file_stats).to_csv(base + r"\med_analytics\data\file_stats.csv", index=False)
print("Saved combined raw data.")

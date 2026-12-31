"""
Pandas-only ETL + full analysis for the Sales Dashboard case study.
No SQLite, no external DB. All output to CSV / markdown.
"""
import pandas as pd, os, glob
from difflib import get_close_matches

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
DATA = REPO + r"\data\Sales_Master_Apr25_to_Nov26"
OUT = REPO + r"\outputs"
os.makedirs(OUT, exist_ok=True)
os.makedirs(REPO + r"\data", exist_ok=True)

print("=" * 70)
print("STEP 1: Load all sales files (pandas only)")
print("=" * 70)

frames = []
file_stats = []
for f in sorted(glob.glob(DATA + r"\*.xlsx")):
    if os.path.basename(f).startswith("~$"):
        continue
    d = pd.read_excel(f)
    file_stats.append({"file": os.path.basename(f), "rows": len(d), "cols": d.shape[1]})
    frames.append(d)
    print(f"  {os.path.basename(f)}: {len(d):,} rows")

sales = pd.concat(frames, ignore_index=True)
print(f"\nTotal sales rows: {len(sales):,}")
print(f"Total columns: {sales.shape[1]}")
print(f"Unique sales persons: {sales['Sales Person Name'].nunique()}")
print(f"Total revenue (Rs): {sales['Value (Net Sales)'].sum():,.2f}")

# Month column: handle datetime, serial, and string formats
def to_month(v):
    if pd.isna(v):
        return pd.NaT
    if isinstance(v, pd.Timestamp) or hasattr(v, 'date') and not isinstance(v, str):
        try:
            return pd.Timestamp(v)
        except Exception:
            return pd.NaT
    if isinstance(v, str):
        try:
            return pd.to_datetime(v, errors='coerce')
        except Exception:
            return pd.NaT
    try:
        return pd.Timestamp('1899-12-30') + pd.Timedelta(days=float(v))
    except Exception:
        return pd.NaT

sales['Month'] = sales['Month Y/Y'].apply(to_month)

print(f"Date range: {sales['Month'].min().date()} to {sales['Month'].max().date()}")
sales.to_csv(REPO + r"\data\sales_raw_combined.csv", index=False)
pd.DataFrame(file_stats).to_csv(REPO + r"\data\file_stats.csv", index=False)
print("Saved raw combined.")

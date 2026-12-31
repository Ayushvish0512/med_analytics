# -*- coding: utf-8 -*-
"""Enrich combined sales file with Employee Code from BDM target file.
Matches Sales Person Name -> BDM Name (exact + verified close matches).
"""
import pandas as pd
import numpy as np

BASE = r"D:\case study"
SALES_CSV = BASE + r"\med_analytics\outputs\sales_combined_all.csv"
BDM_FILE  = BASE + r"\med_analytics\data\BDM_Sales_Targets_FY26-27.xlsx"
OUT_CSV   = BASE + r"\med_analytics\outputs\sales_combined_exact_match.csv"

# Load combined sales (all 20 months)
sales = pd.read_csv(SALES_CSV, low_memory=False)
sales.columns = [str(c).strip() for c in sales.columns]
print("Sales rows:", len(sales))
print("Unique sales persons:", sales['Sales Person Name'].nunique())

# Load BDM target file (headers on row 4)
bdm = pd.read_excel(BDM_FILE, sheet_name="Target Summary", header=3)
bdm.columns = [str(c).strip() for c in bdm.columns]

# Check Employee Code column exists
emp_col = [c for c in bdm.columns if 'Employee' in c or 'Code' in c]
print("Emp code columns found:", emp_col)
emp_col = emp_col[0] if emp_col else None
print("BDM columns:", list(bdm.columns)[:15])

# Build exact match map: BDM Name -> Employee Code
bdm_map = {}
for _, row in bdm.iterrows():
    name = str(row['BDM Name']).strip()
    emp = row.get(emp_col, np.nan) if emp_col else np.nan
    if name and name.lower() != 'vacant':
        bdm_map[name] = emp

# Exact match only - map Employee Code
def get_emp(name):
    if pd.isna(name):
        return np.nan
    name = str(name).strip()
    if name in bdm_map:
        return bdm_map[name]
    return np.nan

sales['Employee Code'] = sales['Sales Person Name'].apply(get_emp)
sales['Match Type'] = np.where(sales['Employee Code'].notna(), 'Exact BDM Match', 'Unmatched')
sales['Matched BDM Name'] = np.where(sales['Employee Code'].notna(), sales['Sales Person Name'], '')

# Skip close matches - exact match only

# Count results
matched = sales['Employee Code'].notna().sum()
unmatched = sales['Employee Code'].isna().sum()
print("\n=== MAPPING RESULTS ===")
print("Rows matched with Employee Code:", matched)
print("Rows still unmatched:", unmatched)
print("Match rate: {:.2f}%".format(matched / len(sales) * 100))

# Revenue check
rev_matched = sales.loc[sales['Employee Code'].notna(), 'Value (Net Sales)'].sum()
rev_total = sales['Value (Net Sales)'].sum()
print("Revenue matched: Rs {:,.0f} ({:.2f}%)".format(rev_matched, rev_matched/rev_total*100))
print("Revenue unmatched: Rs {:,.0f} ({:.2f}%)".format(rev_total - rev_matched, (rev_total - rev_matched)/rev_total*100))

# Save
sales.to_csv(OUT_CSV, index=False)
print("\nSaved:", OUT_CSV)
print("Columns:", list(sales.columns))

# Show unmatched sales persons count
unmatched_names = sales.loc[sales['Employee Code'].isna(), 'Sales Person Name'].unique()
print("Unmatched sales persons count:", len(unmatched_names))
print(unmatched_names[:20])

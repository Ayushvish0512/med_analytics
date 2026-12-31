# -*- coding: utf-8 -*-
"""Extract unmatched sales person names from combined exact match file and save to CSV."""
import pandas as pd
import numpy as np
import os

BASE = r"D:\case study"
IN_CSV = BASE + r"\med_analytics\outputs\sales_combined_exact_match.csv"
OUT_CSV = BASE + r"\med_analytics\outputs\unmatched_sales_persons.csv"

df = pd.read_csv(IN_CSV, low_memory=False)
df.columns = [str(c).strip() for c in df.columns]

# Filter unmatched rows
unmatched = df[df['Employee Code'].isna()].copy()

# Aggregate per sales person name
summary = unmatched.groupby('Sales Person Name').agg(
    Rows=('Value (Net Sales)', 'size'),
    Revenue=('Value (Net Sales)', 'sum'),
    First_Month=('Month', 'min'),
    Last_Month=('Month', 'max'),
    Cities=('City', lambda x: ', '.join(sorted(x.unique())[:5]))
).reset_index()

summary['Revenue_L'] = summary['Revenue'] / 1e5
summary = summary.sort_values('Revenue', ascending=False)

print("=== UNMATCHED SALES PERSONS ===")
print(f"Total unique unmatched names: {summary['Sales Person Name'].nunique()}")
print(f"Total unmatched rows: {len(unmatched):,}")
print(f"Total unmatched revenue: Rs {unmatched['Value (Net Sales)'].sum():,.0f}")
print()

# Print all unmatched names with details
for _, row in summary.iterrows():
    print("{:<28} | Rows: {:>6,} | Revenue: Rs {:>12,.0f} | {:%Y-%m} to {:%Y-%m} | Cities: {}".format(
        row['Sales Person Name'], row['Rows'], row['Revenue'],
        row['First_Month'], row['Last_Month'], row['Cities']))

# Save to CSV
summary.to_csv(OUT_CSV, index=False)
print(f"\nSaved: {OUT_CSV}")
print(f"Columns: {list(summary.columns)}")

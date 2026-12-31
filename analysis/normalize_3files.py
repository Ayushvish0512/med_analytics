# -*- coding: utf-8 -*-
"""Normalize sales_combined_final_ids.csv into 3 tables:
1. dim_employee.csv - PK: Employee Code (hierarchy, name, match type)
2. dim_test.csv - PK: Test Code (test name, segment, test group)
3. fact_sales.csv - FKs to Employee Code + Test Code (narrow transaction table)
Removes redundant hierarchy/test columns from fact table.
"""
import os
import numpy as np
import pandas as pd

BASE = r"D:\case study"
IN_CSV = BASE + r"\med_analytics\outputs\sales_combined_final_ids.csv"
OUT_DIR = BASE + r"\med_analytics\outputs"
os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv(IN_CSV, low_memory=False)
df.columns = [str(c).strip() for c in df.columns]
print("Loaded:", df.shape, "columns:", len(df.columns))

# ---------- DIM EMPLOYEE ----------
# For each employee, take the most common zone/region/state/RSM/ZBM/HOD
emp_agg = df.groupby('Employee Code').agg({
    'Sales Person Name': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Matched BDM Name': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Match Type': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Zone': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Region': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'State': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'RSM': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'ZBM': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'HOD': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
}).reset_index()

# Flag employees with multiple zones (multi-zone RSMs)
zone_counts = df.groupby('Employee Code')['Zone'].nunique()
multi_zone = zone_counts[zone_counts > 1]
emp_agg['Multi_Zone'] = emp_agg['Employee Code'].isin(multi_zone.index)
emp_agg = emp_agg.sort_values('Employee Code').reset_index(drop=True)

emp_agg.to_csv(OUT_DIR + r"\dim_employee.csv", index=False)
print(f"\ndim_employee.csv: {len(emp_agg)} rows -> saved")
print(f"Multi-zone employees: {len(multi_zone)} -> {sorted(multi_zone.index.tolist())}")

# ---------- DIM TEST ----------
test_agg = df.groupby('Test Code').agg({
    'Test Name': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Updated Test Name': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Segment SFE Report': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Top Test- New Review Format': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
}).reset_index()

# Flag tests with multiple segments
seg_counts = df.groupby('Test Code')['Segment SFE Report'].nunique()
multi_seg = seg_counts[seg_counts > 1]
test_agg['Multi_Segment'] = test_agg['Test Code'].isin(multi_seg.index)
test_agg = test_agg.sort_values('Test Code').reset_index(drop=True)

test_agg.to_csv(OUT_DIR + r"\dim_test.csv", index=False)
print(f"dim_test.csv: {len(test_agg)} rows -> saved")
print(f"Multi-segment tests: {len(multi_seg)}")

# ---------- FACT SALES ----------
# Keep only transaction columns + FKs. Remove redundant hierarchy/test name columns.
drop_cols = [
    'Sales Person Name', 'Matched BDM Name', 'Match Type',
    'Zone', 'Region', 'State', 'RSM', 'ZBM', 'HOD',
    'Test Name', 'Updated Test Name', 'Segment SFE Report', 'Top Test- New Review Format'
]
fact = df.drop(columns=drop_cols).copy()

# Add a surrogate row ID as PK
fact.insert(0, 'Row_ID', range(1, len(fact) + 1))

# Ensure FK types match dim tables
fact['Employee Code'] = fact['Employee Code'].astype(str).str.strip()
fact['Test Code'] = fact['Test Code'].astype(str).str.strip()

# Reorder columns: PK, FKs, then measures
col_order = ['Row_ID', 'Employee Code', 'Test Code',
             'Type', 'Sample ID', 'Customer Code', 'Account name', 'Doctor Name updated',
             'Days', 'Value (Net Sales)', 'Test Count', 'Sales type',
             'Month Y/Y', 'Year', 'Top Test for Annual PPT', 'City', 'MPH code', 'Month']
fact = fact[col_order]

fact.to_csv(OUT_DIR + r"\fact_sales.csv", index=False)
print(f"fact_sales.csv: {len(fact):,} rows x {len(fact.columns)} cols -> saved")

# ---------- SIZE COMPARISON ----------
import os as _os
orig_size = _os.path.getsize(IN_CSV) / 1e6
dim_emp_size = _os.path.getsize(OUT_DIR + r"\dim_employee.csv") / 1e6
dim_test_size = _os.path.getsize(OUT_DIR + r"\dim_test.csv") / 1e6
fact_size = _os.path.getsize(OUT_DIR + r"\fact_sales.csv") / 1e6
total_new = dim_emp_size + dim_test_size + fact_size

print(f"\n=== SIZE COMPARISON ===")
print(f"Original:      {orig_size:,.1f} MB")
print(f"dim_employee:  {dim_emp_size:.2f} MB ({len(emp_agg)} rows)")
print(f"dim_test:      {dim_test_size:.2f} MB ({len(test_agg)} rows)")
print(f"fact_sales:    {fact_size:,.1f} MB ({len(fact):,} rows x {len(fact.columns)} cols)")
print(f"Total new:     {total_new:,.1f} MB")
print(f"Savings:       {orig_size - total_new:,.1f} MB ({(1 - total_new/orig_size)*100:.1f}% smaller)")

# ---------- FK INTEGRITY CHECK ----------
print(f"\n=== FK INTEGRITY ===")
emp_codes = set(emp_agg['Employee Code'])
test_codes = set(test_agg['Test Code'])
fact_emp = set(fact['Employee Code'].unique())
fact_test = set(fact['Test Code'].unique())
print(f"Fact employees not in dim_employee: {len(fact_emp - emp_codes)}")
print(f"Fact tests not in dim_test: {len(fact_test - test_codes)}")
print(f"Dim employees not in fact: {len(emp_codes - fact_emp)}")
print(f"Dim tests not in fact: {len(test_codes - fact_test)}")

print("\nDone. 3 normalized files created in:", OUT_DIR)

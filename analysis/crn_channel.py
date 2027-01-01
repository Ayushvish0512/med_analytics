# -*- coding: utf-8 -*-
"""Create revenue-only (no CRN) and RUO-only CSVs, plus CRN channel analysis."""
import os
import pandas as pd

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"

# ---------- LOAD ----------
fact = pd.read_csv(OUT_DIR + r"\fact_sales.csv", low_memory=False)
fact['Revenue'] = pd.to_numeric(fact['Value (Net Sales)'], errors='coerce').fillna(0)

# ---------- 1. REVENUE-ONLY (EXCLUDING CRN) ----------
print("=== CREATING REVENUE-ONLY CSV (NO CRN) ===")
rev_only = fact[fact['Sales type'].astype(str).str.upper() != 'CRN'].copy()
rev_only.to_csv(OUT_DIR + r"\fact_sales_revenue_only.csv", index=False)
print(f"Original: {len(fact)} rows, Revenue Rs {fact['Revenue'].sum():,.0f}")
print(f"Revenue-only: {len(rev_only)} rows, Revenue Rs {rev_only['Revenue'].sum():,.0f}")
print(f"Removed CRN: {len(fact) - len(rev_only)} rows, Revenue Rs {fact['Revenue'].sum() - rev_only['Revenue'].sum():,.0f}")

# ---------- 2. RUO-ONLY TABLE ----------
print("\n=== CREATING RUO-ONLY TABLE ===")
ruo = fact[fact['Sales type'].astype(str).str.upper() == 'RUO'].copy()
ruo.to_csv(OUT_DIR + r"\fact_sales_ruo.csv", index=False)
print(f"RUO rows: {len(ruo)}, Revenue Rs {ruo['Revenue'].sum():,.0f}")

# ---------- 3. CRN CHANNEL ANALYSIS ----------
print("\n=== CRN CHANNEL ANALYSIS ===")
crn = fact[fact['Sales type'].astype(str).str.upper() == 'CRN'].copy()
print(f"CRN rows: {len(crn)}")
print(f"CRN Revenue: Rs {crn['Revenue'].sum():,.0f}")

# CRN by Sales type (all should be CRN, but check)
print("\nCRN by Sales type:")
print(crn['Sales type'].value_counts(dropna=False))

# CRN by channel (City as proxy for channel)
print("\nCRN by City (top 10):")
print(crn['City'].value_counts().head(10).to_string())

# CRN by Employee Code (BDM/RSM)
print("\nCRN by Employee Code (top 10):")
print(crn['Employee Code'].value_counts().head(10).to_string())

# CRN by Zone (if available)
print("\nCRN by Zone:")
crn_z = crn.merge(pd.read_csv(OUT_DIR + r"\dim_employee.csv")[['Employee Code', 'Zone', 'RSM', 'HOD']], on='Employee Code', how='left')
print(crn_z['Zone'].value_counts(dropna=False).head(10).to_string())

# CRN by Test Code
print("\nCRN by Test Code (top 10):")
print(crn['Test Code'].value_counts(dropna=False).head(10).to_string())

# CRN by Month
print("\nCRN by Month:")
print(crn['Month Y/Y'].value_counts(dropna=False).sort_index().to_string())

# Summary: CRN channels
print("\n=== CRN SUMMARY ===")
print(f"Total CRN rows: {len(crn)}")
print(f"All CRN have Sales type = 'CRN': {len(crn[crn['Sales type'].astype(str).str.upper() == 'CRN'])}")
print(f"CRN revenue: Rs {crn['Revenue'].sum():,.0f}")
print(f"CRN customers: {crn['Customer Code'].nunique()}")
print(f"CRN samples: {crn['Sample ID'].nunique()}")

print("\nDone.")

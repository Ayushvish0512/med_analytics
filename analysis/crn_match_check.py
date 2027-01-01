# -*- coding: utf-8 -*-
"""Match crn_only.csv against fact_sales_revenue_only.csv by Customer Code and Sample ID."""
import os
import pandas as pd

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"

# ---------- LOAD ----------
crn = pd.read_csv(OUT_DIR + r"\crn_only.csv", low_memory=False)
rev = pd.read_csv(OUT_DIR + r"\fact_sales_revenue_only.csv", low_memory=False)

print(f"CRN rows: {len(crn)}")
print(f"Revenue-only rows: {len(rev)}")
print()

# Ensure Sample ID and Customer Code are strings
crn['Sample ID'] = crn['Sample ID'].astype(str)
crn['Customer Code'] = crn['Customer Code'].astype(str)
rev['Sample ID'] = rev['Sample ID'].astype(str)
rev['Customer Code'] = rev['Customer Code'].astype(str)

# ---------- MATCH BY SAMPLE ID ----------
print("=== MATCH BY SAMPLE ID ===")
crn_sample_matched = crn['Sample ID'].isin(set(rev['Sample ID'])).sum()
print(f"CRN rows with Sample ID found in revenue-only: {crn_sample_matched} ({crn_sample_matched/len(crn)*100:.1f}%)")
print(f"CRN rows NOT found in revenue-only: {len(crn) - crn_sample_matched} ({(len(crn)-crn_sample_matched)/len(crn)*100:.1f}%)")

# ---------- MATCH BY CUSTOMER CODE ----------
print("\n=== MATCH BY CUSTOMER CODE ===")
crn_cust_matched = crn['Customer Code'].isin(set(rev['Customer Code'])).sum()
print(f"CRN rows with Customer Code found in revenue-only: {crn_cust_matched} ({crn_cust_matched/len(crn)*100:.1f}%)")
print(f"CRN rows NOT found in revenue-only: {len(crn) - crn_cust_matched} ({(len(crn)-crn_cust_matched)/len(crn)*100:.1f}%)")

# ---------- MATCH BY BOTH (Sample ID AND Customer Code) ----------
print("\n=== MATCH BY BOTH SAMPLE ID AND CUSTOMER CODE ===")
sample_set = set(rev['Sample ID'])
cust_set = set(rev['Customer Code'])
crn_both_matched = crn.apply(lambda r: r['Sample ID'] in sample_set and r['Customer Code'] in cust_set, axis=1).sum()
print(f"CRN rows with BOTH Sample ID and Customer Code in revenue-only: {crn_both_matched} ({crn_both_matched/len(crn)*100:.1f}%)")
print(f"CRN rows NOT matched by both: {len(crn) - crn_both_matched} ({(len(crn)-crn_both_matched)/len(crn)*100:.1f}%)")

# ---------- MATCH BY EITHER (Sample ID OR Customer Code) ----------
print("\n=== MATCH BY EITHER SAMPLE ID OR CUSTOMER CODE ===")
crn_either_matched = crn['Sample ID'].isin(sample_set).sum() + crn['Customer Code'].isin(cust_set).sum()
# Better: unique rows matching either
crn_either_mask = crn['Sample ID'].isin(sample_set) | crn['Customer Code'].isin(cust_set)
print(f"CRN rows with EITHER Sample ID or Customer Code in revenue-only: {crn_either_mask.sum()} ({crn_either_mask.sum()/len(crn)*100:.1f}%)")
print(f"CRN rows NOT matched by either: {(~crn_either_mask).sum()} ({(~crn_either_mask).sum()/len(crn)*100:.1f}%)")

# ---------- DETAILED BREAKDOWN ----------
print("\n=== DETAILED BREAKDOWN ===")
crn['Match_By_Sample'] = crn['Sample ID'].isin(sample_set)
crn['Match_By_Customer'] = crn['Customer Code'].isin(cust_set)
crn['Match_Status'] = 'Orphaned (no match)'
crn.loc[crn['Match_By_Sample'] & crn['Match_By_Customer'], 'Match_Status'] = 'Matched (both)'
crn.loc[crn['Match_By_Sample'] & ~crn['Match_By_Customer'], 'Match_Status'] = 'Matched (sample only)'
crn.loc[~crn['Match_By_Sample'] & crn['Match_By_Customer'], 'Match_Status'] = 'Matched (customer only)'
print(crn['Match_Status'].value_counts().to_string())

# Save updated CRN CSV with match status
crn.to_csv(OUT_DIR + r"\crn_only.csv", index=False)
print(f"\nUpdated crn_only.csv saved with Match_Status column")

# ---------- REVENUE RECONCILIATION ----------
print("\n=== REVENUE RECONCILIATION ===")
crn_rev = pd.to_numeric(crn['Value (Net Sales)'], errors='coerce').fillna(0).sum()
rev_total = pd.to_numeric(rev['Value (Net Sales)'], errors='coerce').fillna(0).sum()
print(f"CRN total (from crn_only.csv): Rs {crn_rev:,.0f}")
print(f"Revenue-only total: Rs {rev_total:,.0f}")
print(f"Sum: Rs {crn_rev + rev_total:,.0f}")

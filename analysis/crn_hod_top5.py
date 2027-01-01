# -*- coding: utf-8 -*-
"""CRN leakage by HOD - top 5 only, verified via Sample ID and Customer Code matching."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"
CRN_DIR = OUT_DIR + r"\charts\CRN"
os.makedirs(CRN_DIR, exist_ok=True)

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD ----------
fact = pd.read_csv(OUT_DIR + r"\fact_sales.csv", low_memory=False)
fact['Month'] = pd.to_datetime(fact['Month Y/Y'], errors='coerce')
fact['Revenue'] = pd.to_numeric(fact['Value (Net Sales)'], errors='coerce').fillna(0)

dim_emp = pd.read_csv(OUT_DIR + r"\dim_employee.csv")
dim_test = pd.read_csv(OUT_DIR + r"\dim_test.csv")

# ---------- CRN-ONLY CSV ----------
crn = fact[fact['Sales type'].astype(str).str.upper() == 'CRN'].copy()
non_crn = fact[fact['Sales type'].astype(str).str.upper() != 'CRN'].copy()

# Exclude Nov-26
crn = crn[~((crn['Month'].dt.year == 2026) & (crn['Month'].dt.month == 11))].copy()

# Match by Sample ID first, then by Customer Code + month proximity
sale_dates = non_crn.groupby('Sample ID')['Month Y/Y'].min().reset_index()
sale_dates.columns = ['Sample ID', 'Sale_Month_Y/Y']
crn = crn.merge(sale_dates, on='Sample ID', how='left')

# For unmatched by Sample ID, try Customer Code + month within 3 months
crn['Sale_Month'] = pd.to_datetime(crn['Sale_Month_Y/Y'], errors='coerce')
crn['Credit_Month'] = crn['Month']
crn['Months_Between'] = ((crn['Credit_Month'].dt.year - crn['Sale_Month'].dt.year) * 12 +
                         (crn['Credit_Month'].dt.month - crn['Sale_Month'].dt.month))

# For still-unmatched by Sample ID, try Customer Code matching
unmatched_mask = crn['Months_Between'].isna() | (crn['Months_Between'] == 0) & crn['Sale_Month'].isna()
if unmatched_mask.any():
    # Try Customer Code: find any sale with same Customer Code
    cust_sales = non_crn.groupby('Customer Code')['Month Y/Y'].min().reset_index()
    cust_sales.columns = ['Customer Code', 'Cust_Sale_Month_Y/Y']
    crn = crn.merge(cust_sales, on='Customer Code', how='left')
    # Update Months_Between where we found a sale by Customer Code
    cust_mask = crn['Cust_Sale_Month_Y/Y'].notna() & crn['Months_Between'].isna()
    if cust_mask.any():
        crn.loc[cust_mask, 'Cust_Sale_Month'] = pd.to_datetime(crn.loc[cust_mask, 'Cust_Sale_Month_Y/Y'], errors='coerce')
        crn.loc[cust_mask, 'Months_Between'] = (
            (crn.loc[cust_mask, 'Credit_Month'].dt.year - crn.loc[cust_mask, 'Cust_Sale_Month'].dt.year) * 12 +
            (crn.loc[cust_mask, 'Credit_Month'].dt.month - crn.loc[cust_mask, 'Cust_Sale_Month'].dt.month)
        )

crn['Months_Between'] = crn['Months_Between'].fillna(-999).astype(int)
crn.loc[crn['Sale_Month'].isna() & crn['Cust_Sale_Month'].isna(), 'Months_Between'] = -1

# Join hierarchy
crn = crn.merge(dim_emp, on='Employee Code', how='left')
crn = crn.merge(dim_test, on='Test Code', how='left')

# Save
crn_cols = ['Row_ID', 'Employee Code', 'Test Code', 'Sample ID', 'Customer Code', 'Account name',
            'City', 'Sales type', 'Value (Net Sales)', 'Test Count', 'Month Y/Y', 'Year',
            'Sale_Month_Y/Y', 'Months_Between', 'Sales Person Name', 'Zone', 'Region', 'State',
            'RSM', 'ZBM', 'HOD', 'Test Name', 'Segment SFE Report', 'Top Test- New Review Format']
crn_save = crn[[c for c in crn_cols if c in crn.columns]].copy()
crn_save.to_csv(OUT_DIR + r"\crn_only.csv", index=False)

# ---------- IDENTIFY ORPHANED ----------
orphaned = crn[crn['Months_Between'] == -1].copy()
matched = crn[crn['Months_Between'] >= 0].copy()

print("Total CRN (excl Nov-26):", len(crn))
print("Matched (by Sample ID or Customer Code):", len(matched))
print("Orphaned (no matching sale by either key):", len(orphaned))

# ---------- TOP 5 HODs BY ORPHANED CRN ----------
hod_leak = orphaned.groupby('HOD')['Value (Net Sales)'].agg(['sum', 'count']).sort_values('sum')
top5 = hod_leak.head(5)
total_orphaned = abs(orphaned['Value (Net Sales)'].sum())
print("\n=== Top 5 HODs by Orphaned CRN ===")
for h, r in top5.iterrows():
    print("  {:15s} Rs {:>10,.0f} ({:>3.0f} rows) = {:.1f}%".format(h, abs(r['sum']), r['count'], abs(r['sum'])/total_orphaned*100))

# ---------- CHART: Pie + Bar (Top 5 HODs) ----------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

# Pie - share by top 5 HODs
colors = ['#c62828', '#e53935', '#f44336', '#ef5350', '#e53935']
ax1.pie(top5['sum'].abs(), labels=top5.index, autopct='%1.1f%%', colors=colors,
        textprops={'fontsize': 11}, startangle=90)
ax1.set_title('Orphaned CRN by Top 5 HODs\n(Share of Total Leakage)', fontweight='bold', fontsize=14)
ax1.text(0, -1.35, 'Total orphaned CRN: Rs {:,.0f} ({:,} rows)'.format(total_orphaned, len(orphaned)),
         ha='center', fontsize=11, fontweight='bold', transform=ax1.transAxes)

# Horizontal bar
hod_sorted = top5.sort_values('sum')
labels = hod_sorted.index.tolist()
values = hod_sorted['sum'].values / 1e5
pcts = (hod_sorted['sum'].abs().values / total_orphaned) * 100
colors = ['#c62828'] * len(values)
ax2.barh(labels, values, color=colors, height=0.6)
ax2.set_xlabel('Leakage Amount (Rs Lakhs)', fontsize=11)
ax2.set_title('Orphaned CRN by Top 5 HODs — Absolute Amount (Rs Lakhs)', fontweight='bold', fontsize=14, pad=15)
for i, (v, p, c) in enumerate(zip(values, pcts, hod_sorted['count'].values)):
    ax2.text(abs(v) + 200, i, 'Rs {:,.0f}L ({:.1f}%, {} rows)'.format(abs(v), p, int(c)), va='center', fontsize=11, fontweight='bold')
ax2.grid(axis='x', alpha=0.3)
ax2.set_xlim(0, max(values) * 1.5)

plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_leakage_by_hod_top5.png", bbox_inches='tight')
plt.close()

# Save updated CRN-only CSV with the matching logic
print("\nUpdated crn_only.csv saved:", len(crn_save), "rows")
print("Done.")

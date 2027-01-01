# -*- coding: utf-8 -*-
"""Comprehensive CRN (Credit Note) analysis:
1. Create CRN-only CSV with matched sale dates (time duration)
2. CRN by test code (FY25-26 vs FY26-27)
3. CRN by city
4. CRN by RSM, ZBM, HOD
5. CRN time duration distribution
6. CRN subfolder in charts
"""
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

# ---------- PART 1: CRN-ONLY CSV WITH MATCHED SALE DATES ----------
print("=== PART 1: CRN-ONLY CSV ===")
crn = fact[fact['Sales type'].astype(str).str.upper() == 'CRN'].copy()
non_crn = fact[fact['Sales type'].astype(str).str.upper() != 'CRN'].copy()

# Match CRN to sales by Sample ID (take earliest sale date for each sample)
sale_dates = non_crn.groupby('Sample ID')['Month Y/Y'].min().reset_index()
sale_dates.columns = ['Sample ID', 'Sale_Month_Y/Y']
crn = crn.merge(sale_dates, on='Sample ID', how='left')

# Calculate time duration between sale and credit note
crn['Sale_Month'] = pd.to_datetime(crn['Sale_Month_Y/Y'], errors='coerce')
crn['Credit_Month'] = crn['Month']
crn['Months_Between'] = ((crn['Credit_Month'].dt.year - crn['Sale_Month'].dt.year) * 12 +
                         (crn['Credit_Month'].dt.month - crn['Sale_Month'].dt.month))
crn['Months_Between'] = crn['Months_Between'].fillna(-999).astype(int)
# For unmatched, set to -1 (unknown)
crn.loc[crn['Sale_Month'].isna(), 'Months_Between'] = -1

# Join hierarchy
crn = crn.merge(dim_emp, on='Employee Code', how='left')
crn = crn.merge(dim_test, on='Test Code', how='left')

# Save CRN CSV
crn_cols = ['Row_ID', 'Employee Code', 'Test Code', 'Sample ID', 'Customer Code', 'Account name',
            'City', 'Sales type', 'Value (Net Sales)', 'Test Count', 'Month Y/Y', 'Year',
            'Sale_Month_Y/Y', 'Months_Between', 'Sales Person Name', 'Zone', 'Region', 'State',
            'RSM', 'ZBM', 'HOD', 'Test Name', 'Segment SFE Report', 'Top Test- New Review Format']
crn_save = crn[[c for c in crn_cols if c in crn.columns]].copy()
crn_save.to_csv(OUT_DIR + r"\crn_only.csv", index=False)
print(f"Saved crn_only.csv: {len(crn_save)} rows, {len(crn_save.columns)} cols")

# Time duration stats
matched_crn = crn[crn['Months_Between'] >= 0]
print(f"\nCRN matched to sale: {len(matched_crn)} ({len(matched_crn)/len(crn)*100:.1f}%)")
print(f"CRN orphaned (no matching sale): {len(crn) - len(matched_crn)} ({(len(crn)-len(matched_crn))/len(crn)*100:.1f}%)")
print(f"\nMonths between sale and credit note:")
print(matched_crn['Months_Between'].value_counts().sort_index().to_string())
print(f"\nMean: {matched_crn['Months_Between'].mean():.1f} months")
print(f"Median: {matched_crn['Months_Between'].median():.0f} months")
print(f"Max: {matched_crn['Months_Between'].max()} months")

# ---------- PART 2: CRN BY TEST CODE (FY25-26 vs FY26-27) ----------
print("\n=== PART 2: CRN BY TEST CODE ===")
crn['FY'] = crn['Month'].apply(lambda x: f"FY {x.year}-{x.year+1}" if x.month >= 4 else f"FY {x.year-1}-{x.year}")
crn_by_test = crn.groupby(['Test Code', 'Test Name', 'FY'])['Value (Net Sales)'].sum().reset_index()
crn_by_test.columns = ['Test Code', 'Test Name', 'FY', 'CRN_Amount']

# Top 10 test codes by total CRN
top_test_codes = crn.groupby('Test Code')['Value (Net Sales)'].sum().abs().sort_values(ascending=False).head(10)
print("Top 10 test codes by CRN amount:")
print(top_test_codes.to_string())

# Chart: Top 10 CRN test codes, split by FY
top10_codes = top_test_codes.index.tolist()
crn_top10 = crn[crn['Test Code'].isin(top10_codes)]
pivot_test = crn_top10.groupby(['Test Name', 'FY'])['Value (Net Sales)'].sum().unstack(fill_value=0)

fig, ax = plt.subplots(figsize=(14, 8))
x = np.arange(len(pivot_test))
width = 0.35
fy2526_col = [c for c in pivot_test.columns if '25' in c][0] if any('25' in c for c in pivot_test.columns) else pivot_test.columns[0]
fy2627_col = [c for c in pivot_test.columns if '26' in c][0] if any('26' in c for c in pivot_test.columns) else pivot_test.columns[-1]
ax.bar(x - width/2, pivot_test[fy2526_col].abs()/1e5, width, label=fy2526_col, color='#c00000', alpha=0.8)
ax.bar(x + width/2, pivot_test[fy2627_col].abs()/1e5, width, label=fy2627_col, color='#f57c00', alpha=0.8)
ax.set_xticks(x)
ax.set_xticklabels([t[:30] for t in pivot_test.index], rotation=45, ha='right', fontsize=8)
ax.set_ylabel('Credit Note Amount (Rs Lakhs)', fontsize=11)
ax.set_title('Top 10 Test Codes by CRN — FY25-26 vs FY26-27', fontweight='bold', fontsize=14, pad=15)
ax.legend(frameon=False, fontsize=10)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_by_test_code.png", bbox_inches='tight')
plt.close()

# ---------- PART 3: CRN BY CITY ----------
print("\n=== PART 3: CRN BY CITY ===")
crn_city = crn.groupby('City')['Value (Net Sales)'].agg(['sum', 'count']).sort_values('sum')
top15_city = crn_city.head(15)
print("Top 15 cities by CRN amount:")
print(top15_city.to_string())

fig, ax = plt.subplots(figsize=(12, 7))
labels = top15_city.index.tolist()
values = top15_city['sum'].values / 1e5
colors = ['#c62828'] * len(values)
bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.6)
ax.set_xlabel('Credit Note Amount (Rs Lakhs)', fontsize=11)
ax.set_title('Top 15 Cities by Credit Note Amount (CRN)', fontweight='bold', fontsize=14, pad=15)
for i, v in enumerate(values[::-1]):
    ax.text(abs(v) + 1, i, f'Rs {abs(v):,.0f}L ({top15_city["count"].iloc[::-1].values[i]} rows)', va='center', fontsize=9, fontweight='bold')
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_by_city.png", bbox_inches='tight')
plt.close()

# ---------- PART 4: CRN BY RSM, ZBM, HOD ----------
print("\n=== PART 4: CRN BY RSM, ZBM, HOD ===")
for col in ['RSM', 'ZBM', 'HOD']:
    crn_agg = crn.groupby(col)['Value (Net Sales)'].agg(['sum', 'count']).sort_values('sum').head(15)
    print(f"\nTop 15 {col} by CRN:")
    print(crn_agg.to_string())

    fig, ax = plt.subplots(figsize=(12, 7))
    labels = crn_agg.index.tolist()
    values = crn_agg['sum'].values / 1e5
    colors = ['#c62828'] * len(values)
    bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.6)
    ax.set_xlabel('Credit Note Amount (Rs Lakhs)', fontsize=11)
    ax.set_title(f'Credit Notes by {col} (Top 15)', fontweight='bold', fontsize=14, pad=15)
    for i, (v, c) in enumerate(zip(values[::-1], crn_agg['count'].iloc[::-1].values)):
        ax.text(abs(v) + 1, i, f'Rs {abs(v):,.0f}L ({c} rows)', va='center', fontsize=9, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig(CRN_DIR + f"\\crn_by_{col.lower()}.png", bbox_inches='tight')
    plt.close()

# ---------- PART 5: CRN TIME DURATION DISTRIBUTION ----------
print("\n=== PART 5: CRN TIME DURATION ===")
matched = crn[crn['Months_Between'] >= 0]
dur_counts = matched['Months_Between'].value_counts().sort_index()
print("Months between sale and credit note:")
print(dur_counts.to_string())

fig, ax = plt.subplots(figsize=(12, 6))
x = np.arange(len(dur_counts))
ax.bar(x, dur_counts.values, color='#f57c00', width=0.7, alpha=0.9)
ax.set_xticks(x)
ax.set_xticklabels([str(m) for m in dur_counts.index], fontsize=10)
ax.set_xlabel('Months between Sale and Credit Note', fontsize=11)
ax.set_ylabel('Number of CRN Rows', fontsize=11)
ax.set_title('Credit Note Time Duration — Months from Sale to Credit Note', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)
for i, v in enumerate(dur_counts.values):
    ax.text(i, v + 5, str(v), ha='center', fontsize=9, fontweight='bold')
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_time_duration.png", bbox_inches='tight')
plt.close()

# ---------- PART 6: CRN by Zone ----------
print("\n=== PART 6: CRN BY ZONE ===")
crn_zone = crn.groupby('Zone')['Value (Net Sales)'].agg(['sum', 'count']).sort_values('sum')
print(crn_zone.to_string())

fig, ax = plt.subplots(figsize=(12, 7))
labels = crn_zone.index.tolist()
values = crn_zone['sum'].values / 1e5
colors = ['#c62828'] * len(values)
bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.6)
ax.set_xlabel('Credit Note Amount (Rs Lakhs)', fontsize=11)
ax.set_title('Credit Notes by Zone', fontweight='bold', fontsize=14, pad=15)
for i, (v, c) in enumerate(zip(values[::-1], crn_zone['count'].iloc[::-1].values)):
    ax.text(abs(v) + 1, i, f'Rs {abs(v):,.0f}L ({c} rows)', va='center', fontsize=9, fontweight='bold')
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_by_zone.png", bbox_inches='tight')
plt.close()

# ---------- PART 7: CRN by Segment ----------
print("\n=== PART 7: CRN BY SEGMENT ===")
crn_seg = crn.groupby('Segment SFE Report')['Value (Net Sales)'].agg(['sum', 'count']).sort_values('sum')
print(crn_seg.to_string())

fig, ax = plt.subplots(figsize=(10, 6))
labels = crn_seg.index.tolist()
values = crn_seg['sum'].values / 1e5
colors = ['#c62828'] * len(values)
bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.6)
ax.set_xlabel('Credit Note Amount (Rs Lakhs)', fontsize=11)
ax.set_title('Credit Notes by Segment', fontweight='bold', fontsize=14, pad=15)
for i, (v, c) in enumerate(zip(values[::-1], crn_seg['count'].iloc[::-1].values)):
    ax.text(abs(v) + 1, i, f'Rs {abs(v):,.0f}L ({c} rows)', va='center', fontsize=9, fontweight='bold')
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_by_segment.png", bbox_inches='tight')
plt.close()

print("\nAll CRN charts saved to:", CRN_DIR)
for f in sorted(os.listdir(CRN_DIR)):
    print("  ", f)

# -*- coding: utf-8 -*-
"""CRN (Credit Notes) analysis charts: revenue vs credit notes, top CRN customers, monthly trend."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"
CHARTS_DIR = OUT_DIR + r"\charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD ----------
fact = pd.read_csv(OUT_DIR + r"\fact_sales.csv", low_memory=False)
fact['Month'] = pd.to_datetime(fact['Month Y/Y'], errors='coerce')
fact['Revenue'] = pd.to_numeric(fact['Value (Net Sales)'], errors='coerce').fillna(0)

crn = fact[fact['Sales type'].astype(str).str.upper() == 'CRN'].copy()
non_crn = fact[fact['Sales type'].astype(str).str.upper() != 'CRN'].copy()

total_rev = fact['Revenue'].sum()
crn_rev = crn['Revenue'].sum()
non_crn_rev = non_crn['Revenue'].sum()

print(f"Total revenue: Rs {total_rev:,.0f}")
print(f"Credit notes (CRN): Rs {crn_rev:,.0f} ({abs(crn_rev)/1e7:.1f} Cr)")
print(f"Gross revenue (excl CRN): Rs {non_crn_rev:,.0f} ({non_crn_rev/1e7:.1f} Cr)")
print(f"CRN % of gross: {abs(crn_rev)/non_crn_rev*100:.2f}%")

# ---------- CHART 1: Gross Revenue vs Credit Notes (single chart, 2 bars) ----------
fig, ax = plt.subplots(figsize=(10, 6))
labels = ['Gross Revenue\n(excl. CRN)', 'Credit Notes\n(CRN, negative)', 'Net Revenue\n(total)']
values = [non_crn_rev/1e7, crn_rev/1e7, total_rev/1e7]
colors = ['#1f4e79', '#c62828', '#2e7d32']
bars = ax.bar(labels, values, color=colors, width=0.6, alpha=0.9)
ax.set_ylabel('Rs Crore', fontsize=11)
ax.set_title('Revenue vs Credit Notes (CRN) — Apr-25 to Nov-26', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)
for i, v in enumerate(values):
    ax.text(i, v + (2 if v > 0 else -5), f'Rs {v:+.1f} Cr', ha='center', fontsize=12, fontweight='bold')
ax.text(0.5, 0.02, f'CRN = {abs(crn_rev)/non_crn_rev*100:.2f}% of gross revenue | {len(crn):,} credit note rows',
        transform=ax.transAxes, ha='center', fontsize=10, color='#666666', style='italic')
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\revenue_vs_credit_notes.png", bbox_inches='tight')
plt.close()

# ---------- CHART 2: Top 10 CRN customers by amount ----------
crn_cust = crn.groupby(['Customer Code', 'Account name'])['Revenue'].sum().sort_values().head(10)
fig, ax = plt.subplots(figsize=(12, 7))
labels = [f"{row[1]} ({row[0]})" for row in crn_cust.index]
values = crn_cust.values / 1e5  # Rs Lakhs
colors = ['#c62828'] * len(values)
bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.6)
ax.set_xlabel('Credit Note Amount (Rs Lakhs)', fontsize=11)
ax.set_title('Top 10 Customers by Credit Note Amount (CRN)', fontweight='bold', fontsize=14, pad=15)
for i, v in enumerate(values[::-1]):
    ax.text(abs(v) + 1, i, f'Rs {abs(v):,.0f}L', va='center', fontsize=9, fontweight='bold')
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\top10_crn_customers.png", bbox_inches='tight')
plt.close()

# ---------- CHART 3: CRN monthly trend ----------
crn_monthly = crn.groupby(crn['Month'].dt.to_period('M'))['Revenue'].sum().reset_index()
crn_monthly.columns = ['Month', 'CRN_Amount']
crn_monthly['Month'] = crn_monthly['Month'].astype(str)
crn_monthly['CRN_Lakhs'] = crn_monthly['CRN_Amount'] / 1e5
crn_monthly['Count'] = crn.groupby(crn['Month'].dt.to_period('M')).size().values

fig, ax = plt.subplots(figsize=(14, 6))
x = np.arange(len(crn_monthly))
ax.bar(x, crn_monthly['CRN_Lakhs'], color='#c62828', width=0.7, alpha=0.9, label='CRN Amount (Rs Lakhs)')
ax.set_xticks(x)
ax.set_xticklabels(crn_monthly['Month'], rotation=45, ha='right', fontsize=9)
ax.set_ylabel('Credit Note Amount (Rs Lakhs)', fontsize=11)
ax.set_title('Monthly Credit Notes (CRN) — Apr-25 to Nov-26', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)
# Add count labels
for i, (v, c) in enumerate(zip(crn_monthly['CRN_Lakhs'], crn_monthly['Count'])):
    ax.text(i, v - 2, f'{c}', ha='center', fontsize=8, color='white', fontweight='bold')
ax2 = ax.twinx()
ax2.plot(x, crn_monthly['Count'], 'k--o', linewidth=2, markersize=4, label='CRN Count')
ax2.set_ylabel('CRN Row Count', fontsize=11)
ax2.legend(loc='upper right', frameon=False)
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\crn_monthly_trend.png", bbox_inches='tight')
plt.close()

# ---------- CHART 4: CRN % of revenue by month ----------
monthly_crn_pct = crn.groupby(crn['Month'].dt.to_period('M'))['Revenue'].sum()
monthly_total = fact.groupby(fact['Month'].dt.to_period('M'))['Revenue'].sum()
crn_pct = (monthly_crn_pct / monthly_total * 100).abs()

fig, ax = plt.subplots(figsize=(14, 6))
x = np.arange(len(crn_pct))
ax.bar(x, crn_pct.values, color='#f57c00', width=0.7, alpha=0.9)
ax.set_xticks(x)
ax.set_xticklabels([str(m) for m in crn_pct.index], rotation=45, ha='right', fontsize=9)
ax.set_ylabel('CRN as % of Revenue', fontsize=11)
ax.set_title('Credit Notes as % of Total Revenue by Month', fontweight='bold', fontsize=14, pad=15)
ax.axhline(crn_pct.mean(), color='red', linestyle='--', linewidth=1.5, alpha=0.7, label=f'Avg: {crn_pct.mean():.2f}%')
ax.legend(frameon=False)
ax.grid(axis='y', alpha=0.3)
for i, v in enumerate(crn_pct.values):
    ax.text(i, v + 0.05, f'{v:.1f}%', ha='center', fontsize=8, fontweight='bold')
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\crn_pct_of_revenue.png", bbox_inches='tight')
plt.close()

# ---------- CRN customer analysis: sample ID overlap ----------
crn_samples = set(crn['Sample ID'].dropna().unique())
sales_samples = set(non_crn['Sample ID'].dropna().unique())
overlap = crn_samples & sales_samples

print(f"\nCRN sample IDs total: {len(crn_samples)}")
print(f"Sales sample IDs total: {len(sales_samples)}")
print(f"Overlap (CRN linked to a sale): {len(overlap)} ({len(overlap)/len(crn_samples)*100:.1f}%)")

# Sample IDs with multiple CRN rows
crn_per_sample = crn.groupby('Sample ID').size()
multi_crn = (crn_per_sample > 1).sum()
print(f"Samples with multiple CRN rows: {multi_crn}")

# Unique CRN sample IDs not in sales (orphaned credit notes)
orphaned = crn_samples - sales_samples
print(f"Orphaned CRN (no matching sale): {len(orphaned)} ({len(orphaned)/len(crn_samples)*100:.1f}%)")

print("\nCharts saved to:", CHARTS_DIR)
for f in sorted(os.listdir(CHARTS_DIR)):
    if 'crn' in f.lower() or 'credit' in f.lower():
        print("  ", f)

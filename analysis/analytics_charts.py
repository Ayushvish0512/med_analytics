# -*- coding: utf-8 -*-
"""Analytics + PNG charts from sales_combined_exact_match.csv"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
IN_CSV = BASE + r"\med_analytics\outputs\sales_combined_exact_match.csv"
BDM_FILE  = BASE + r"\med_analytics\data\BDM_Sales_Targets_FY26-27.xlsx"
OUT_DIR = BASE + r"\med_analytics\outputs\charts"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD ----------
df = pd.read_csv(IN_CSV, low_memory=False)
df.columns = [str(c).strip() for c in df.columns]
df['Month'] = pd.to_datetime(df['Month Y/Y'], errors='coerce')
df['Revenue'] = pd.to_numeric(df['Value (Net Sales)'], errors='coerce').fillna(0)
df['Test Count'] = pd.to_numeric(df['Test Count'], errors='coerce').fillna(0)
df = df[df['Month'].notna()].copy()

# ---------- ADD HIERARCHY FROM BDM FILE ----------
bdm = pd.read_excel(BDM_FILE, sheet_name="Target Summary", header=3)
bdm.columns = [str(c).strip() for c in bdm.columns]
hier_cols = ['Employee Code', 'Zone', 'Region', 'State', 'RSM', 'ZBM', 'HOD']
bdm_hier = bdm[hier_cols].drop_duplicates(subset=['Employee Code'])
df = df.merge(bdm_hier, on='Employee Code', how='left')

print("Rows:", len(df), "| Revenue Rs:", f"{df['Revenue'].sum():,.0f}")

# ---------- CHART 1: Monthly revenue trend ----------
monthly = df.groupby(df['Month'].dt.to_period('M'))['Revenue'].sum().reset_index()
monthly.columns = ['Month', 'Revenue']
monthly['Month'] = monthly['Month'].astype(str)
monthly['Revenue_L'] = monthly['Revenue'] / 1e5

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(monthly['Month'], monthly['Revenue_L'], marker='o', linewidth=2.5, color='#1f4e79')
ax.set_title('Monthly Revenue Trend (Apr-25 to Nov-26)', fontweight='bold')
ax.set_ylabel('Revenue (Rs Lakhs)')
ax.grid(alpha=0.3)
ax.tick_params(axis='x', rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '01_monthly_revenue_trend.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 2: Revenue by Region ----------
region_rev = df.groupby('Region')['Revenue'].sum().sort_values(ascending=False)
region_rev_L = region_rev / 1e5

fig, ax = plt.subplots(figsize=(10, 6))
colors = plt.cm.viridis(np.linspace(0, 1, len(region_rev_L)))
bars = ax.barh(region_rev_L.index[::-1], region_rev_L.values[::-1], color=colors[::-1])
ax.set_title('Total Revenue by Region (Rs Lakhs)', fontweight='bold')
ax.set_xlabel('Revenue (Rs Lakhs)')
for i, v in enumerate(region_rev_L.values[::-1]):
    ax.text(v + max(region_rev_L.values)*0.01, i, f'{v:,.0f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '02_revenue_by_region.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 3: Revenue by Zone ----------
zone_rev = df.groupby('Zone')['Revenue'].sum().sort_values(ascending=False)
zone_rev_L = zone_rev / 1e5

fig, ax = plt.subplots(figsize=(12, 6))
colors = plt.cm.coolwarm(np.linspace(0, 1, len(zone_rev_L)))
bars = ax.bar(range(len(zone_rev_L)), zone_rev_L.values, color=colors)
ax.set_xticks(range(len(zone_rev_L)))
ax.set_xticklabels(zone_rev_L.index, rotation=45, ha='right')
ax.set_title('Total Revenue by Zone (Rs Lakhs)', fontweight='bold')
ax.set_ylabel('Revenue (Rs Lakhs)')
for i, v in enumerate(zone_rev_L.values):
    ax.text(i, v + max(zone_rev_L.values)*0.01, f'{v:,.0f}', ha='center', fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '03_revenue_by_zone.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 4: Exact vs Unmatched revenue ----------
matched = df[df['Employee Code'].notna()]['Revenue'].sum()
unmatched = df[df['Employee Code'].isna()]['Revenue'].sum()
labels = ['Matched (Employee Code)', 'Unmatched']
vals = [matched / 1e5, unmatched / 1e5]

fig, ax = plt.subplots(figsize=(8, 6))
colors = ['#2e7d32', '#c62828']
wedges, texts, autotexts = ax.pie(vals, labels=labels, autopct='%1.1f%%', colors=colors,
                                   startangle=90, textprops={'fontsize': 11})
ax.set_title('Revenue: Matched vs Unmatched (Employee Code)', fontweight='bold')
for autotext in autotexts:
    autotext.set_color('white')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '04_matched_vs_unmatched.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 5: Top 15 Sales Persons by Revenue ----------
sp = df.groupby('Sales Person Name')['Revenue'].sum().sort_values(ascending=False).head(15)
sp_L = sp / 1e5

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(sp_L.index[::-1], sp_L.values[::-1], color='#1f4e79')
ax.set_title('Top 15 Sales Persons by Revenue (Rs Lakhs)', fontweight='bold')
ax.set_xlabel('Revenue (Rs Lakhs)')
for i, v in enumerate(sp_L.values[::-1]):
    ax.text(v + max(sp_L.values)*0.01, i, f'{v:,.0f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '05_top_15_sales_persons.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 6: Revenue by Segment ----------
seg = df.groupby('Segment SFE Report')['Revenue'].sum().sort_values(ascending=False)
seg_L = seg / 1e5

fig, ax = plt.subplots(figsize=(10, 6))
colors = plt.cm.Set2(np.linspace(0, 1, len(seg_L)))
wedges, texts, autotexts = ax.pie(seg_L.values, labels=seg_L.index, autopct='%1.1f%%',
                                   colors=colors, startangle=90, textprops={'fontsize': 9})
ax.set_title('Revenue by Segment (Rs Lakhs)', fontweight='bold')
for autotext in autotexts:
    autotext.set_color('white')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '06_revenue_by_segment.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 7: Monthly revenue matched vs unmatched ----------
df['Matched'] = df['Employee Code'].notna()
mu = df.groupby([df['Month'].dt.to_period('M'), 'Matched'])['Revenue'].sum().unstack(fill_value=0)
mu.columns = ['Unmatched', 'Matched']
mu = mu / 1e5
mu.index = mu.index.astype(str)

fig, ax = plt.subplots(figsize=(12, 5))
mu.plot(kind='bar', stacked=True, ax=ax, color=['#c62828', '#2e7d32'])
ax.set_title('Monthly Revenue: Matched vs Unmatched (Rs Lakhs)', fontweight='bold')
ax.set_ylabel('Revenue (Rs Lakhs)')
ax.legend(title='')
ax.tick_params(axis='x', rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '07_monthly_matched_vs_unmatched.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 8: Top 10 Test Groups ----------
tg = df.groupby('Top Test- New Review Format')['Revenue'].sum().sort_values(ascending=False).head(10)
tg_L = tg / 1e5

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(tg_L.index[::-1], tg_L.values[::-1], color='#4472c4')
ax.set_title('Top 10 Test Groups by Revenue (Rs Lakhs)', fontweight='bold')
ax.set_xlabel('Revenue (Rs Lakhs)')
for i, v in enumerate(tg_L.values[::-1]):
    ax.text(v + max(tg_L.values)*0.01, i, f'{v:,.0f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '08_top_10_test_groups.png'), bbox_inches='tight')
plt.close()

# ---------- Print summary ----------
print("\n=== ANALYTICS SUMMARY ===")
print(f"Total Revenue: Rs {df['Revenue'].sum():,.0f} (Rs {df['Revenue'].sum()/1e7:,.1f} Cr)")
print(f"Total Tests: {df['Test Count'].sum():,.0f}")
print(f"Unique Sales Persons: {df['Sales Person Name'].nunique()}")
print(f"Matched Employees: {df['Employee Code'].notna().sum():,} rows ({df['Employee Code'].notna().mean()*100:.1f}%)")
print(f"Matched Revenue: Rs {matched:,.0f} ({matched/df['Revenue'].sum()*100:.1f}%)")
print(f"Unmatched Revenue: Rs {unmatched:,.0f} ({unmatched/df['Revenue'].sum()*100:.1f}%)")
print(f"Date Range: {df['Month'].min().date()} to {df['Month'].max().date()}")
print(f"\nCharts saved to: {OUT_DIR}")
for f in sorted(os.listdir(OUT_DIR)):
    print("  ", f)

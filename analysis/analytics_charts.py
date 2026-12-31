# -*- coding: utf-8 -*-
"""Decision-grade analytics + PNG charts from sales_combined_final_ids.csv
For CEO/CBO audience — every chart answers a business question.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

BASE = r"D:\case study"
IN_CSV = BASE + r"\med_analytics\outputs\sales_combined_final_ids.csv"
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
df = df[df['Month'].dt.month.between(4, 11)].copy()  # Apr-Nov only

print("Rows:", len(df), "| Revenue Rs:", f"{df['Revenue'].sum():,.0f}")

# ---------- CHART 1: Monthly Revenue Trend (FY25-26 vs FY26-27) ----------
df['FY'] = np.where(df['Month'].dt.month >= 4,
                    df['Month'].dt.year.astype(str) + '-' + (df['Month'].dt.year + 1).astype(str),
                    (df['Month'].dt.year - 1).astype(str) + '-' + df['Month'].dt.year.astype(str))
df['Month_Name'] = df['Month'].dt.strftime('%b')

monthly = df.groupby(['FY', 'Month_Name'])['Revenue'].sum().reset_index()
monthly['Revenue_L'] = monthly['Revenue'] / 1e5

# Nov-26 run-rate projection
nov26_mask = (df['Month'].dt.year == 2026) & (df['Month'].dt.month == 11)
nov26_rows = df[nov26_mask]
rev26_15d = nov26_rows['Revenue'].sum()
nov_proj = (rev26_15d / 15) * 30
monthly.loc[(monthly['FY'] == '2026-2027') & (monthly['Month_Name'] == 'Nov'), 'Revenue_L'] = nov_proj / 1e5

order = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov']
pivot = monthly.pivot(index='Month_Name', columns='FY', values='Revenue_L').reindex(order)
pivot.columns = ['FY 2025-26', 'FY 2026-27']
pivot['Growth_%'] = (pivot['FY 2026-27'] / pivot['FY 2025-26'] - 1) * 100

fig, axes = plt.subplots(2, 2, figsize=(16, 11))

# (a) Monthly comparison bars
pivot[['FY 2025-26', 'FY 2026-27']].plot(kind='bar', ax=axes[0, 0],
                                           color=['#4472C4', '#ED7D31'], width=0.8)
axes[0, 0].set_title('Monthly Revenue: FY 2025-26 vs FY 2026-27', fontweight='bold', fontsize=13)
axes[0, 0].set_ylabel('Revenue (Rs Lakhs)')
axes[0, 0].tick_params(axis='x', rotation=0)
axes[0, 0].grid(axis='y', alpha=0.3)
axes[0, 0].legend(frameon=False)

# (b) Trend lines
pivot[['FY 2025-26', 'FY 2026-27']].plot(ax=axes[0, 1], marker='o', linewidth=2.5,
                                           color=['#4472C4', '#ED7D31'])
axes[0, 1].set_title('Monthly Revenue Trend', fontweight='bold', fontsize=13)
axes[0, 1].set_ylabel('Revenue (Rs Lakhs)')
axes[0, 1].grid(alpha=0.3)
axes[0, 1].legend(frameon=False)

# (c) YoY growth
colors = ['#70AD47' if x >= 0 else '#C00000' for x in pivot['Growth_%'].fillna(0)]
axes[1, 0].bar(order, pivot['Growth_%'], color=colors, width=0.6)
axes[1, 0].axhline(0, color='black', linewidth=1)
axes[1, 0].set_title('Month-wise YoY Growth (%)', fontweight='bold', fontsize=13)
axes[1, 0].set_ylabel('Growth %')
axes[1, 0].grid(axis='y', alpha=0.3)

# (d) Cumulative
pivot[['FY 2025-26', 'FY 2026-27']].cumsum().plot(ax=axes[1, 1], marker='o', linewidth=2.5,
                                                   color=['#4472C4', '#ED7D31'])
axes[1, 1].set_title('Cumulative Revenue Comparison', fontweight='bold', fontsize=13)
axes[1, 1].set_ylabel('Revenue (Rs Lakhs)')
axes[1, 1].grid(alpha=0.3)
axes[1, 1].legend(frameon=False)

plt.suptitle('Executive Revenue Performance | April-November', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '01_revenue_trend_fy2526_vs_fy2627.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 2: Revenue by Region ----------
region_rev = df.groupby('Region')['Revenue'].sum().sort_values(ascending=False)
region_L = region_rev / 1e5

fig, ax = plt.subplots(figsize=(10, 6))
colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(region_L)))
bars = ax.barh(region_L.index[::-1], region_L.values[::-1], color=colors[::-1])
ax.set_title('Total Revenue by Region (Apr-Nov)', fontweight='bold', fontsize=13)
ax.set_xlabel('Revenue (Rs Lakhs)')
for i, v in enumerate(region_L.values[::-1]):
    ax.text(v + max(region_L.values) * 0.01, i, f'{v:,.0f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '02_revenue_by_region.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 3: Revenue by Zone ----------
zone_rev = df.groupby('Zone')['Revenue'].sum().sort_values(ascending=False)
zone_L = zone_rev / 1e5

fig, ax = plt.subplots(figsize=(12, 6))
colors = plt.cm.coolwarm(np.linspace(0.2, 0.8, len(zone_L)))
bars = ax.bar(range(len(zone_L)), zone_L.values, color=colors)
ax.set_xticks(range(len(zone_L)))
ax.set_xticklabels(zone_L.index, rotation=45, ha='right', fontsize=9)
ax.set_title('Total Revenue by Zone (Apr-Nov)', fontweight='bold', fontsize=13)
ax.set_ylabel('Revenue (Rs Lakhs)')
for i, v in enumerate(zone_L.values):
    ax.text(i, v + max(zone_L.values) * 0.01, f'{v:,.0f}', ha='center', fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '03_revenue_by_zone.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 4: Revenue by Segment ----------
seg_rev = df.groupby('Segment SFE Report')['Revenue'].sum().sort_values(ascending=False)
seg_L = seg_rev / 1e5

fig, ax = plt.subplots(figsize=(10, 6))
colors = plt.cm.Set2(np.linspace(0.2, 0.8, len(seg_L)))
wedges, texts, autotexts = ax.pie(seg_L.values, labels=seg_L.index, autopct='%1.1f%%',
                                   colors=colors, startangle=90, textprops={'fontsize': 9})
ax.set_title('Revenue by Segment (Apr-Nov)', fontweight='bold', fontsize=13)
for autotext in autotexts:
    autotext.set_color('white')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '04_revenue_by_segment.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 5: Top 15 Sales Persons ----------
sp = df.groupby('Sales Person Name')['Revenue'].sum().sort_values(ascending=False).head(15)
sp_L = sp / 1e5

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(sp_L.index[::-1], sp_L.values[::-1], color='#1f4e79')
ax.set_title('Top 15 Sales Persons by Revenue (Apr-Nov)', fontweight='bold', fontsize=13)
ax.set_xlabel('Revenue (Rs Lakhs)')
for i, v in enumerate(sp_L.values[::-1]):
    ax.text(v + max(sp_L.values) * 0.01, i, f'{v:,.0f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '05_top_15_sales_persons.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 6: Top 10 Test Groups ----------
tg = df.groupby('Top Test- New Review Format')['Revenue'].sum().sort_values(ascending=False).head(10)
tg_L = tg / 1e5

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(tg_L.index[::-1], tg_L.values[::-1], color='#4472C4')
ax.set_title('Top 10 Test Groups by Revenue (Apr-Nov)', fontweight='bold', fontsize=13)
ax.set_xlabel('Revenue (Rs Lakhs)')
for i, v in enumerate(tg_L.values[::-1]):
    ax.text(v + max(tg_L.values) * 0.01, i, f'{v:,.0f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '06_top_10_test_groups.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 7: Revenue by Employee Type (Real BDM vs RSM/NW) ----------
df['Emp_Type'] = np.where(df['Employee Code'].astype(str).str.startswith('NW'), 'RSM / NW ID', 'BDM (Real ID)')
et = df.groupby('Emp_Type')['Revenue'].sum()
et_L = et / 1e5

fig, ax = plt.subplots(figsize=(8, 6))
colors = ['#2e7d32', '#c62828']
wedges, texts, autotexts = ax.pie(et_L.values, labels=et_L.index, autopct='%1.1f%%',
                                   colors=colors, startangle=90, textprops={'fontsize': 10})
ax.set_title('Revenue: BDM Staff vs RSM/NW Staff', fontweight='bold', fontsize=13)
for autotext in autotexts:
    autotext.set_color('white')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '07_revenue_by_employee_type.png'), bbox_inches='tight')
plt.close()

# ---------- CHART 8: Monthly Revenue by Region (heatmap) ----------
df['YM'] = df['Month'].dt.to_period('M').astype(str)
region_month = df.pivot_table(index='YM', columns='Region', values='Revenue', aggfunc='sum').fillna(0)
region_month_L = region_month / 1e5

fig, ax = plt.subplots(figsize=(12, 6))
im = ax.imshow(region_month_L.values, cmap='YlGnBu', aspect='auto')
ax.set_xticks(range(len(region_month_L.columns)))
ax.set_xticklabels(region_month_L.columns, rotation=45, ha='right', fontsize=9)
ax.set_yticks(range(len(region_month_L.index)))
ax.set_yticklabels(region_month_L.index, fontsize=9)
ax.set_title('Revenue Heatmap: Region x Month (Rs Lakhs)', fontweight='bold', fontsize=13)
plt.colorbar(im, ax=ax, label='Rs Lakhs')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '08_heatmap_region_month.png'), bbox_inches='tight')
plt.close()

# ---------- PRINT SUMMARY ----------
print("\n=== EXECUTIVE ANALYTICS SUMMARY ===")
print(f"Total Revenue: Rs {df['Revenue'].sum():,.0f}  (Rs {df['Revenue'].sum()/1e7:,.1f} Cr)")
print(f"Total Tests: {df['Test Count'].sum():,.0f}")
print(f"Unique Sales Persons: {df['Sales Person Name'].nunique()}")
print(f"Unique Customers: {df['Customer Code'].nunique()}")
print(f"Date Range: {df['Month'].min().date()} to {df['Month'].max().date()}")
print(f"\nRevenue by FY:")
for fy in ['2025-2026', '2026-2027']:
    rev = df[df['FY'] == fy]['Revenue'].sum()
    print(f"  FY {fy}: Rs {rev:,.0f} (Rs {rev/1e7:,.1f} Cr)")
print(f"\nTop Region: {region_rev.index[0]} — Rs {region_L.iloc[0]:,.0f} Lakhs")
print(f"Top Zone: {zone_rev.index[0]} — Rs {zone_L.iloc[0]:,.0f} Lakhs")
print(f"Top Segment: {seg_rev.index[0]} — Rs {seg_L.iloc[0]:,.0f} Lakhs")
print(f"\nCharts saved to: {OUT_DIR}")
for f in sorted(os.listdir(OUT_DIR)):
    print("  ", f)

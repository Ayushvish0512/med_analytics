# -*- coding: utf-8 -*-
"""Charts: (1) Annual revenue through Oct only, (2) Nov-26 target vs actual vs projected."""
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

tg = pd.read_csv(BASE + r"\med_analytics\data\targets_zone_segment_month.csv")
tg.columns = [str(c).strip() for c in tg.columns]
tg = tg[tg['Type'] == 'Target'].copy()

order_map = {'Apr':0,'May':1,'Jun':2,'Jul':3,'Aug':4,'Sep':5,'Oct':6,'Nov':7,'Dec':8,'Jan':9,'Feb':10,'Mar':11}

# ---------- CHART 1: Annual Revenue through Oct only ----------
# All data Apr-25 to Oct-26 (exclude Nov-26 partial)
monthly = fact[fact['Month'] <= '2026-10-31'].copy()
monthly['Month_Key'] = monthly['Month'].dt.strftime('%b') + '-' + monthly['Month'].dt.year.astype(str).str[-2:]
monthly_agg = monthly.groupby('Month_Key')['Revenue'].sum().reset_index()
monthly_agg['Month_Order'] = monthly_agg['Month_Key'].apply(lambda x: order_map.get(x.split('-')[0], 99))
# Filter to Apr-25 to Oct-26 using month order, not string comparison
valid_months = [f'{m}-{y}' for m in ['Apr','May','Jun','Jul','Aug','Sep','Oct'] for y in ['25','26'] if order_map.get(m, 99) <= 6]
monthly_agg = monthly_agg[monthly_agg['Month_Key'].isin(valid_months)].sort_values('Month_Order')

# YoY line: plot against FY26-27 months only
fy2627_agg = monthly_agg[monthly_agg['Month_Key'].str.endswith('-26')].copy()
fy2627_agg['Month_Name'] = fy2627_agg['Month_Key'].apply(lambda x: x.split('-')[0])
fy2526 = monthly_agg[monthly_agg['Month_Key'].str.endswith('-25')].copy()
fy2526['Month_Name'] = fy2526['Month_Key'].apply(lambda x: x.split('-')[0])
yoy = fy2627_agg.merge(fy2526.rename(columns={'Revenue':'Revenue_prior'})[['Month_Name','Revenue_prior']], on='Month_Name', how='left')
yoy['YoY_%'] = (yoy['Revenue'] / yoy['Revenue_prior'] - 1) * 100

print("\nYoY:")
print(yoy.to_string(index=False))

fig, axes = plt.subplots(2, 1, figsize=(14, 10), gridspec_kw={'height_ratios': [2, 1]})

# (a) Monthly revenue bars with YoY line
x = np.arange(len(monthly_agg))
colors = ['#1f4e79' if '25' in m else '#2e7d32' if '26' in m else '#f57c00' for m in monthly_agg['Month_Key']]
ax = axes[0]
bars = ax.bar(x, monthly_agg['Revenue']/1e7, color=colors, width=0.7, alpha=0.9)
ax.set_xticks(x)
ax.set_xticklabels(monthly_agg['Month_Key'], rotation=45, ha='right', fontsize=10)
ax.set_ylabel('Revenue (Rs Crore)', fontsize=11)
ax.set_title('Annual Monthly Revenue — Apr-25 to Oct-26 (Nov-26 excluded: partial month)', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)
for i, v in enumerate(monthly_agg['Revenue']/1e7):
    ax.text(i, v + 0.5, f'{v:.1f}', ha='center', fontsize=7)

# YoY line: plot only on FY26-27 months
fy2627_idx = [i for i, m in enumerate(monthly_agg['Month_Key']) if m.endswith('-26')]
fy2627_names = [m.split('-')[0] for m in monthly_agg['Month_Key'] if m.endswith('-26')]
yoy_plot = yoy.set_index('Month_Name')
yoy_vals = [yoy_plot.loc[n, 'YoY_%'] if n in yoy_plot.index else np.nan for n in fy2627_names]
ax2 = ax.twinx()
ax2.plot(fy2627_idx, yoy_vals, 'r--o', linewidth=2, markersize=6, label='YoY % (FY26-27 vs FY25-26)')
ax2.set_ylabel('YoY Growth %', fontsize=11, color='red')
ax2.tick_params(axis='y', labelcolor='red')
ax2.axhline(0, color='red', linestyle=':', alpha=0.5)

# (b) YoY comparison by month
ax = axes[1]
x2 = np.arange(len(yoy))
width = 0.35
ax.bar(x2 - width/2, yoy['Revenue']/1e7, width, label='FY 2026-27', color='#1f4e79', alpha=0.9)
ax.bar(x2 + width/2, yoy['Revenue_prior']/1e7, width, label='FY 2025-26', color='#c00000', alpha=0.6)
ax.set_xticks(x2)
ax.set_xticklabels(yoy['Month_Name'] + '-26 vs ' + yoy['Month_Name'] + '-25', rotation=45, ha='right', fontsize=9)
ax.set_ylabel('Revenue (Rs Crore)', fontsize=11)
ax.set_title('Year-on-Year Comparison — Apr-26 to Oct-26 vs Apr-25 to Oct-25', fontweight='bold', fontsize=13, pad=15)
ax.legend(frameon=False)
ax.grid(axis='y', alpha=0.3)
for i, v in enumerate(yoy['YoY_%'].fillna(0)):
    col = '#2e7d32' if v >= 0 else '#c62828'
    ax.text(i, max(yoy['Revenue'].iloc[i], yoy['Revenue_prior'].iloc[i])/1e7 + 10, f'{v:.1f}%', ha='center', fontsize=9, color=col, fontweight='bold')

plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\annual_revenue_through_oct.png", bbox_inches='tight')
plt.close()

# ---------- CHART 2: Nov-26 Target vs Actual vs Projected ----------
nov_actual = fact[(fact['Month'] >= '2026-11-01') & (fact['Month'] <= '2026-11-30')]
nov_actual_rev = nov_actual['Revenue'].sum()

# Nov-26 target (full month)
nov_target = tg[tg['Month_Key'] == 'Nov-26']['Value_Rs'].sum()

# Project Nov-26 to 30 days using Oct-26 run rate (last full month) and FY26-27 trend
oct26_rev = monthly_agg[monthly_agg['Month_Key'] == 'Oct-26']['Revenue'].sum()
# Trend: average of Sep-26 and Oct-26 (last 2 full months)
sep26_rev = monthly_agg[monthly_agg['Month_Key'] == 'Sep-26']['Revenue'].sum()
avg_last2 = (sep26_rev + oct26_rev) / 2

# Nov actual is 15 days; project to 30 days (2x)
nov_proj_2x = nov_actual_rev * 2
# Alternative: use average monthly run rate
nov_proj_trend = avg_last2 * 1

print(f"\nNov-26 analysis:")
print(f"  Actual (1-15 Nov, 15 days): Rs {nov_actual_rev:,.0f}")
print(f"  Target (full month):        Rs {nov_target:,.0f}")
print("  2x projection (15 to 30 days): Rs {:,.0f}".format(nov_proj_2x))
print(f"  Sep-26 + Oct-26 avg:        Rs {avg_last2:,.0f}")
print(f"  Nov-26 actual % of target:  {(nov_actual_rev/nov_target)*100:.1f}%")
print(f"  2x actual % of target:      {(nov_proj_2x/nov_target)*100:.1f}%")

fig, ax = plt.subplots(figsize=(10, 7))
categories = ['Actual\n(1-15 Nov)', 'Projected\n(30-day, 2x actual)', 'Target\n(full month)']
values = [nov_actual_rev/1e7, nov_proj_2x/1e7, nov_target/1e7]
colors = ['#f57c00', '#1f4e79', '#c00000']
bars = ax.bar(categories, values, color=colors, width=0.6, alpha=0.9)
ax.set_ylabel('Rs Crore', fontsize=11)
ax.set_title('Nov-26: Target vs Actual vs Projected', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)

for i, v in enumerate(values):
    ax.text(i, v + 2, f'Rs {v:.1f} Cr\n({v/nov_target*100:.1f}% of target)', ha='center', fontsize=10, fontweight='bold')

# Add achievement line
ax.axhline(nov_target/1e7, color='black', linestyle='--', linewidth=1.5, alpha=0.7)
ax.text(2.5, nov_target/1e7 + 2, f'Target: Rs {nov_target/1e7:.1f} Cr', ha='right', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\nov26_target_vs_actual_vs_projected.png", bbox_inches='tight')
plt.close()

# ---------- CHART 3: Nov-26 detail by zone (actual 15d vs target vs projected) ----------
# Map fact to dim_employee for zone
dim_emp = pd.read_csv(OUT_DIR + r"\dim_employee.csv")
nov_joined = nov_actual.merge(dim_emp, on='Employee Code', how='left')
nov_by_zone = nov_joined.groupby('Zone')['Revenue'].sum().reset_index()
nov_by_zone.columns = ['Zone', 'Actual_15d']

# Nov-26 target by zone
nov_tgt_by_zone = tg[tg['Month_Key'] == 'Nov-26'].groupby('Zone')['Value_Rs'].sum().reset_index()
nov_tgt_by_zone.columns = ['Zone', 'Target']

# Merge
nov_zone = nov_by_zone.merge(nov_tgt_by_zone, on='Zone', how='outer').fillna(0)
nov_zone['Actual_30d'] = nov_zone['Actual_15d'] * 2
nov_zone['Achievement_2x'] = np.where(nov_zone['Target'] > 0, (nov_zone['Actual_30d']/nov_zone['Target'])*100, np.nan)
nov_zone = nov_zone.sort_values('Actual_30d', ascending=False)

print("\nNov-26 by zone:")
print(nov_zone.to_string(index=False))

fig, ax = plt.subplots(figsize=(14, 8))
zones = nov_zone['Zone'].tolist()
x = np.arange(len(zones))
width = 0.28
ax.bar(x - width, nov_zone['Actual_15d']/1e7, width, label='Actual (15d)', color='#f57c00', alpha=0.9)
ax.bar(x, nov_zone['Actual_30d']/1e7, width, label='Projected (30d)', color='#1f4e79', alpha=0.9)
ax.bar(x + width, nov_zone['Target']/1e7, width, label='Target', color='#c00000', alpha=0.6)
ax.set_xticks(x)
ax.set_xticklabels(zones, rotation=45, ha='right', fontsize=8)
ax.set_ylabel('Rs Crore', fontsize=11)
ax.set_title('Nov-26 by Zone: Actual (15d) vs Projected (30d) vs Target', fontweight='bold', fontsize=14, pad=15)
ax.legend(frameon=False, fontsize=10)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\nov26_by_zone.png", bbox_inches='tight')
plt.close()

print("\nCharts saved to:", CHARTS_DIR)

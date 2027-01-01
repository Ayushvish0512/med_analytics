# -*- coding: utf-8 -*-
"""Weekly/monthly revenue spike analysis: 3 charts + average line.
1. monthly_weekly_revenue.png   - monthly revenue bars + average weekly revenue line
2. week_by_week_heatmap.png     - heatmap of week (W1-W5) x month, shows which week spikes
3. day_of_week_pattern.png      - average revenue by weekday across all months
Dates reconstructed from Month Y/Y + Days (day of month). CRNs excluded.
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
OUT = REPO + r"\outputs"
CHART = OUT + r"\charts\Executive"
os.makedirs(CHART, exist_ok=True)
plt.rcParams.update({'figure.dpi': 120, 'font.size': 10, 'figure.facecolor': 'white'})

sales = pd.read_csv(REPO + r"\data\sales_cleaned.csv", low_memory=False,
                  usecols=['Month Y/Y', 'Days', 'Value (Net Sales)', 'Sales type', 'Sample ID'])
# Exclude CRN (credit notes received) and RUO (research purpose) from all revenue
sales = sales[~sales['Sales type'].astype(str).str.upper().isin(['CRN', 'RUO'])].copy()
crn_ids = set(pd.read_csv(OUT + r"\crn_only.csv", usecols=['Sample ID'])['Sample ID'].dropna().unique())
sales = sales[~sales['Sample ID'].isin(crn_ids)].copy()

sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)
sales['Days'] = pd.to_numeric(sales['Days'], errors='coerce').fillna(1)
sales['Date'] = (sales['Month'] + pd.to_timedelta(sales['Days'] - 1, unit='D')).dt.normalize()

daily = sales.groupby('Date')['Revenue'].sum().reset_index()
daily['Month'] = daily['Date'].dt.to_period('M')
daily['Week'] = ((daily['Date'].dt.day - 1) // 7) + 1  # W1..W5
daily['DOW'] = daily['Date'].dt.day_name()

def L(x):
    return x / 1e5

# ---------- 1. MONTHLY REVENUE + AVERAGE WEEKLY LINE ----------
monthly = sales.groupby(sales['Month'].dt.to_period('M'))['Revenue'].sum()
weekly_avg = daily.groupby('Month')['Revenue'].sum() / 4.33  # avg per week approx
labels = [str(p) for p in monthly.index]
x = np.arange(len(labels))
avg_weekly = [weekly_avg.get(p, 0) for p in monthly.index]

fig, ax1 = plt.subplots(figsize=(16, 7))
ax1.bar(x, L(monthly.values), color='#1f4e79', alpha=0.85, width=0.65, label='Monthly revenue')
ax1.plot(x, [L(v) for v in avg_weekly], 'o-', color='#c62828', linewidth=2.5, markersize=8,
         label='Average weekly revenue (monthly/4.33)')
ax1.set_xticks(x); ax1.set_xticklabels(labels, rotation=45, ha='right', fontsize=9)
ax1.set_ylabel('Revenue (Rs Lakhs)', fontsize=11)
ax1.set_title('Monthly Revenue with Average Weekly Line (CRNs excluded)', fontweight='bold', fontsize=14, pad=12)
ax1.grid(axis='y', alpha=0.3)
ax1.legend(fontsize=11)
# annotate avg value on last point
ax1.annotate(f'Avg/week {L(np.mean(avg_weekly)):,.0f}L', xy=(x[-1], L(avg_weekly[-1])),
            xytext=(-120, -20), textcoords='offset points', fontsize=10, color='#c62828',
            arrowprops=dict(arrowstyle='->', color='#c62828'))
plt.tight_layout()
out = CHART + r"\monthly_weekly_revenue.png"
plt.savefig(out, bbox_inches='tight')
plt.close()
print('Saved monthly_weekly_revenue.png | avg weekly Rs L:', round(L(np.mean(avg_weekly)), 1))

# ---------- 2. WEEK x MONTH HEATMAP (color = revenue, center = unique Sample ID count) ----------
pivot = daily.pivot_table(index='Week', columns='Month', values='Revenue', aggfunc='sum')
pivot = pivot.reindex(index=[1, 2, 3, 4, 5])
pivot.columns = [str(c) for c in pivot.columns]
pivot = pivot.fillna(0)

# Unique Sample ID count per week/month (research-purpose and CRN already excluded above)
samples = sales.copy()
samples['Week'] = ((samples['Date'].dt.day - 1) // 7) + 1
pivot_n = samples.pivot_table(index='Week', columns='Month', values='Sample ID', aggfunc='nunique')
pivot_n = pivot_n.reindex(index=[1, 2, 3, 4, 5])
pivot_n.columns = [str(c) for c in pivot_n.columns]
pivot_n = pivot_n.fillna(0)

fig, ax = plt.subplots(figsize=(16, 6))
im = ax.imshow(pivot.values / 1e5, aspect='auto', cmap='YlOrRd')
ax.set_xticks(range(len(pivot.columns)))
ax.set_xticklabels(pivot.columns, rotation=45, ha='right', fontsize=9)
ax.set_yticks(range(len(pivot.index)))
ax.set_yticklabels([f'Week {int(w)}' for w in pivot.index], fontsize=10)
ax.set_xlabel('Month', fontsize=11)
ax.set_ylabel('Week of month', fontsize=11)
ax.set_title('Revenue by Week-of-Month and Month (color) with Unique Sample Count (center)', fontweight='bold', fontsize=14, pad=12)
plt.colorbar(im, ax=ax, label='Revenue (Rs Lakhs)')
# annotate unique sample counts in center
for i in range(pivot_n.shape[0]):
    for j in range(pivot_n.shape[1]):
        n = pivot_n.values[i, j]
        if n > 0:
            ax.text(j, i, f'{int(n):,}', ha='center', va='center', fontsize=7,
                    color='black' if pivot.values[i, j] / 1e5 < pivot.values.max() / 1e5 * 0.6 else 'white')
plt.tight_layout()
out = CHART + r"\week_by_week_heatmap.png"
plt.savefig(out, bbox_inches='tight')
plt.close()
print('Saved week_by_week_heatmap.png')

# ---------- 3. DAY-OF-WEEK PATTERN + AVERAGE ----------
dow = sales.assign(DOW=sales['Date'].dt.day_name()).groupby('DOW')['Revenue'].sum()
order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
dow = dow.reindex(order).fillna(0)
daily_avg = daily.groupby(daily['Date'].dt.day_name())['Revenue'].mean().reindex(order).fillna(0)

fig, axes = plt.subplots(1, 2, figsize=(16, 7))
ax = axes[0]
ax.bar(range(7), L(dow.values), color='#2e7d32', alpha=0.9, width=0.7)
ax.set_xticks(range(7)); ax.set_xticklabels([d[:3] for d in order], fontsize=11)
ax.set_ylabel('Total Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Total Revenue by Weekday (all months)', fontweight='bold', fontsize=13, pad=12)
ax.grid(axis='y', alpha=0.3)
top_v = L(dow.values).max()
ax.set_ylim(0, top_v * 1.25)
for i, v in enumerate(L(dow.values)):
    ax.text(i, v + top_v * 0.02, f'{v:,.0f}', ha='center', fontsize=9, fontweight='bold')

ax = axes[1]
ax.bar(range(7), L(daily_avg.values), color='#f57c00', alpha=0.9, width=0.7)
ax.axhline(L(daily['Revenue'].mean()), color='black', linestyle='--', linewidth=2,
           label=f"Overall avg/day {L(daily['Revenue'].mean()):,.0f}L")
ax.set_xticks(range(7)); ax.set_xticklabels([d[:3] for d in order], fontsize=11)
ax.set_ylabel('Average Revenue per Day (Rs Lakhs)', fontsize=11)
ax.set_title('Average Daily Revenue by Weekday', fontweight='bold', fontsize=13, pad=12)
ax.grid(axis='y', alpha=0.3)
ax.set_ylim(0, max(L(daily_avg.values).max(), L(daily['Revenue'].mean())) * 1.25)
ax.legend(fontsize=10, loc='upper right')
fig.tight_layout(rect=[0, 0, 1, 0.96])
out = CHART + r"\day_of_week_pattern.png"
plt.savefig(out, bbox_inches='tight')
plt.close()
print('Saved day_of_week_pattern.png | overall avg/day Rs L:', round(L(daily['Revenue'].mean()), 1))
print('Done.')

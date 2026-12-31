# -*- coding: utf-8 -*-
"""Revenue trend presentation: FY25-26 vs FY26-27 (Apr-Nov).
   Nov-26 (15 days) projected to 30-day run rate so the chart doesn't dip.
   Run: python revenue_trend.py
"""
import os, glob
import numpy as np
import pandas as pd
import matplotlib
try:
    get_ipython()
    IN_COLAB = True
except NameError:
    IN_COLAB = False
    matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = "/content/drive/MyDrive/Drive 2/case study"
if not os.path.exists(BASE):
    for cand in [r"D:\case study", r"D:\case study\med_analytics\data"]:
        if os.path.exists(os.path.join(cand, "Sales_Master_Apr25_to_Nov26")):
            BASE = cand
            break
DATA = os.path.join(BASE, "Sales_Master_Apr25_to_Nov26")
OUT  = os.path.join(BASE, "output")
os.makedirs(OUT, exist_ok=True)

# ---------- 1. LOAD / COMBINE ----------
CSV = os.path.join(OUT, "sales_combined_all.csv")
if os.path.exists(CSV):
    sales = pd.read_csv(CSV, low_memory=False)
else:
    files = sorted(glob.glob(os.path.join(DATA, "*.xlsx")))
    files = [f for f in files if not os.path.basename(f).startswith("~$")]
    sales = pd.concat([pd.read_excel(f) for f in files], ignore_index=True)
    sales.to_csv(CSV, index=False)

# ---------- 2. CLEAN ----------
sales.columns = [str(c).strip() for c in sales.columns]
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)
sales = sales[sales['Month'].notna()].copy()
sales = sales[sales['Month'].dt.month.between(4, 11)].copy()

sales['FY'] = np.where(sales['Month'].dt.month >= 4,
                       sales['Month'].dt.year.astype(str) + '-' + (sales['Month'].dt.year + 1).astype(str),
                       (sales['Month'].dt.year - 1).astype(str) + '-' + sales['Month'].dt.year.astype(str))
sales['Month_Name'] = sales['Month'].dt.strftime('%b')

# ---------- 3. MONTHLY REVENUE (actuals) ----------
monthly = sales.groupby(['FY', 'Month_Name'])['Revenue'].sum().reset_index()
monthly['Revenue_L'] = monthly['Revenue'] / 1e5

# ---------- 4. NOVEMBER RUN-RATE PROJECTION ----------
nov25 = sales[(sales['Month'].dt.year == 2025) & (sales['Month'].dt.month == 11)]
nov26 = sales[(sales['Month'].dt.year == 2026) & (sales['Month'].dt.month == 11)]
rev25, rev26 = nov25['Revenue'].sum(), nov26['Revenue'].sum()
daily25, daily26 = rev25 / 30, rev26 / 15
nov_projected = daily26 * 30
nov_growth = (daily26 / daily25 - 1) * 100

monthly.loc[(monthly['FY'] == '2026-2027') & (monthly['Month_Name'] == 'Nov'), 'Revenue'] = nov_projected
monthly.loc[(monthly['FY'] == '2026-2027') & (monthly['Month_Name'] == 'Nov'), 'Revenue_L'] = nov_projected / 1e5

# ---------- 5. PIVOT + GROWTH ----------
order = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov']
pivot = monthly.pivot(index='Month_Name', columns='FY', values='Revenue_L').reindex(order)
pivot = pivot.rename(columns={'2025-2026': 'FY 2025-26', '2026-2027': 'FY 2026-27'})
pivot['Growth_%'] = (pivot['FY 2026-27'] / pivot['FY 2025-26'] - 1) * 100
pivot.loc['Nov', 'Growth_%'] = nov_growth

print(pivot.round(2))
print(f"\nNov 2026 actual (15 days): Rs {rev26:,.0f} | daily avg: Rs {daily26:,.0f} | projected 30d: Rs {nov_projected:,.0f} | run-rate YoY: {nov_growth:+.2f}%")

# ---------- 6. PRESENTATION ----------
fig, axes = plt.subplots(2, 2, figsize=(17, 11))

pivot[['FY 2025-26', 'FY 2026-27']].plot(kind='bar', ax=axes[0, 0],
                                           color=['#4472C4', '#ED7D31'], width=0.8)
axes[0, 0].set_title('Monthly Revenue: FY 2025-26 vs FY 2026-27', fontweight='bold')
axes[0, 0].set_ylabel('Revenue (Rs Lakhs)')
axes[0, 0].tick_params(axis='x', rotation=0)
axes[0, 0].grid(axis='y', alpha=0.3)

pivot[['FY 2025-26', 'FY 2026-27']].plot(ax=axes[0, 1], marker='o', linewidth=2.5,
                                          color=['#4472C4', '#ED7D31'])
axes[0, 1].set_title('Monthly Revenue Trend', fontweight='bold')
axes[0, 1].set_ylabel('Revenue (Rs Lakhs)')
axes[0, 1].grid(alpha=0.3)

colors = ['#70AD47' if x >= 0 else '#C00000' for x in pivot['Growth_%'].fillna(0)]
axes[1, 0].bar(order, pivot['Growth_%'], color=colors)
axes[1, 0].axhline(0, color='black', linewidth=1)
axes[1, 0].set_title('Month-wise Revenue Growth (%)', fontweight='bold')
axes[1, 0].set_ylabel('Growth %')
axes[1, 0].grid(axis='y', alpha=0.3)

pivot[['FY 2025-26', 'FY 2026-27']].cumsum().plot(ax=axes[1, 1], marker='o', linewidth=2.5,
                                                    color=['#4472C4', '#ED7D31'])
axes[1, 1].set_title('Cumulative Revenue Comparison', fontweight='bold')
axes[1, 1].set_ylabel('Revenue (Rs Lakhs)')
axes[1, 1].grid(alpha=0.3)

plt.suptitle('EXECUTIVE REVENUE PERFORMANCE | APRIL-NOVEMBER', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'revenue_trend.png'), dpi=120, bbox_inches='tight')
plt.show()

# ---------- 7. KPI SUMMARY ----------
fy25 = pivot['FY 2025-26'].sum()
fy26 = pivot['FY 2026-27'].sum()
print('\n' + '=' * 60)
print('EXECUTIVE SUMMARY')
print('=' * 60)
print(f"FY 2025-26 (Apr-Nov): Rs {fy25:,.2f} Lakhs  (Rs {fy25/100:,.1f} Cr)")
print(f"FY 2026-27 (Apr-Nov, Nov projected): Rs {fy26:,.2f} Lakhs  (Rs {fy26/100:,.1f} Cr)")
print(f"Comparable growth: {(fy26/fy25 - 1)*100:+.2f}%")
print(f"Revenue difference: Rs {(fy26-fy25):,.2f} Lakhs")
print(f"\nNov 2026 note: actual 15-day revenue Rs {rev26:,.0f}; projected 30-day Rs {nov_projected:,.0f}; daily run-rate YoY {nov_growth:+.2f}%")
print("April-October = actual full-month revenue. November 2026 = projected 30-day (15 actual days).")
print(f"Chart saved: {os.path.join(OUT, 'revenue_trend.png')}")

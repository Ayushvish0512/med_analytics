# -*- coding: utf-8 -*-
"""Regenerate exec_summary_kpi.png (fixed target unit + canvas blow-up).

Bug fixed: Sales_Target.xlsx 'Value (Net Sales)' is already in Rs lakh
(Apr-26 sum = 2,292.33 -> Rs 229.2M). The prior script multiplied by 100000
and then divided by 1e5, making Target bars ~1e5x actual and expanding the
saved canvas to 1389 x 220713 px.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
OUT = REPO + r"\outputs"
DATA = REPO + r"\data"
CHART = OUT + r"\charts\Executive"
os.makedirs(CHART, exist_ok=True)
plt.rcParams.update({'figure.dpi': 110, 'font.size': 10, 'axes.facecolor': 'white',
                    'figure.facecolor': 'white'})

sales = pd.read_csv(DATA + r"\sales_cleaned.csv", low_memory=False,
                   usecols=['Month Y/Y', 'Year', 'Value (Net Sales)', 'Test Count', 'Days'])
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)
sales['Tests'] = pd.to_numeric(sales['Test Count'], errors='coerce').fillna(0)

targets = pd.read_excel(DATA + r"\Sales_Target.xlsx")
targets['Value_Lakh'] = pd.to_numeric(targets['Value (Net Sales)'], errors='coerce').fillna(0)
month_map = {'Apr': 'Apr-26', 'May': 'May-26', 'Jun': 'Jun-26', 'Jul': 'Jul-26', 'Aug': 'Aug-26',
             'Sep': 'Sep-26', 'Oct': 'Oct-26', 'Nov': 'Nov-26', 'Dec': 'Dec-26', 'Jan': 'Jan-27',
             'Feb': 'Feb-27', 'Mar': 'Mar-27'}
targets['Month_Key'] = targets['Month Y/Y'].astype(str).str.strip().map(month_map)
tgt_month = targets.groupby('Month_Key')['Value_Lakh'].sum()

def L(rs):
    """Rs -> Rs lakh."""
    return rs / 1e5

fy27 = sales[sales['Year'].astype(str) == 'FY 2026-27']
full = fy27[fy27['Month'] < '2026-11-01']
nov = fy27[fy27['Month'].dt.strftime('%Y-%m') == '2026-11']

ytd_actual = full['Revenue'].sum()
qtd_actual = fy27[fy27['Month'] >= '2026-10-01']['Revenue'].sum()
mtd_actual = nov['Revenue'].sum()
ytd_tests = full['Tests'].sum()
fy2526 = sales[sales['Year'].astype(str) == 'FY 2025-26']
ytd_tests_py = fy2526[fy2526['Month'] < '2026-11-01']['Tests'].sum()

tgt_ytd = sum(tgt_month.get(m, 0) for m in ['Apr-26', 'May-26', 'Jun-26', 'Jul-26', 'Aug-26', 'Sep-26', 'Oct-26'])
tgt_qtd = tgt_month.get('Oct-26', 0) + tgt_month.get('Nov-26', 0) * 0.5
tgt_mtd = tgt_month.get('Nov-26', 0) * 0.5

perf = pd.read_csv(DATA + r"\perf_region.csv")
perf = perf.sort_values('Actual_Rs', ascending=False).head(8)

nov_days = sales[sales['Month'].dt.strftime('%Y-%m') == '2026-11'].groupby('Days')['Revenue'].sum()

fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle('Executive Summary — FY 26-27 to date (Apr-26 to 15-Nov-26)',
             fontweight='bold', fontsize=16)

ax = axes[0, 0]
labels = ['YTD\n(Apr-Oct)', 'QTD\n(Oct + 50% Nov)', 'MTD\n(1-15 Nov)']
actual = [L(ytd_actual), L(qtd_actual), L(mtd_actual)]
target = [tgt_ytd, tgt_qtd, tgt_mtd]          # already Rs lakh
x = np.arange(3)
ax.bar(x - 0.2, actual, width=0.4, label='Actual', color='#1f4e79', alpha=0.9)
ax.bar(x + 0.2, target, width=0.4, label='Target', color='#f0ad4e', alpha=0.9)
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=10)
ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Revenue vs Target — MTD / QTD / YTD', fontweight='bold', fontsize=13)
ax.legend(); ax.grid(axis='y', alpha=0.3)
top = max(max(actual), max(target))
for i, (a, t) in enumerate(zip(actual, target)):
    ax.text(i, top + top * 0.05, f'{a:,.0f}L\nvs {t:,.0f}L', ha='center', fontsize=9, fontweight='bold')
ax.set_ylim(0, top * 1.28)

ax = axes[0, 1]
x = np.arange(2)
vals = [ytd_tests, ytd_tests_py]
ax.bar(x - 0.2, vals, width=0.4, label='FY 26-27 YTD', color='#2e7d32', alpha=0.9)
ax.bar(x + 0.2, [ytd_tests_py, ytd_tests_py], width=0.4, label='FY 25-26 same months', color='#90a4ae', alpha=0.9)
ax.set_xticks(x)
ax.set_xticklabels(['FY 26-27 YTD\n(Apr-Oct)', 'FY 25-26\n(Apr-Oct)'], fontsize=10)
ax.set_ylabel('Tests (thousands)', fontsize=11)
ax.set_title('Test Volumes — YTD vs Prior Year', fontweight='bold', fontsize=13)
ax.legend(); ax.grid(axis='y', alpha=0.3)
for i, v in enumerate(vals):
    ax.text(i, v + v * 0.03, f'{v/1000:,.0f}k', ha='center', fontsize=10, fontweight='bold')
ax.set_ylim(0, max(vals) * 1.18)

ax = axes[1, 0]
x = np.arange(len(perf))
ax.bar(x - 0.2, perf['Actual_Lakhs'], width=0.4, label='Actual', color='#1f4e79', alpha=0.9)
ax.bar(x + 0.2, perf['Target_Lakhs'], width=0.4, label='Target', color='#f0ad4e', alpha=0.9)
ax.set_xticks(x); ax.set_xticklabels(perf['Region'], rotation=30, ha='right', fontsize=9)
ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Region — Actual vs Target (FY 26-27 to date)', fontweight='bold', fontsize=13)
ax.legend(); ax.grid(axis='y', alpha=0.3)

ax = axes[1, 1]
if len(nov_days):
    ax.bar(nov_days.index, L(nov_days.values), color='#ef6c00', alpha=0.9, width=0.8)
ax.set_xlabel('Day of Nov-26', fontsize=11)
ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Daily Revenue — Nov-26 (1-15 Nov only)', fontweight='bold', fontsize=13)
ax.grid(axis='y', alpha=0.3)
if len(nov_days):
    avg = nov_days.mean()
    ax.axhline(L(avg), color='black', linestyle='--', label=f'Avg/day {L(avg):,.0f}L')
    ax.legend()

fig.tight_layout(rect=[0, 0, 1, 0.97])
out = CHART + r"\exec_summary_kpi.png"
fig.savefig(out, facecolor='white')
plt.close(fig)

from PIL import Image
with Image.open(out) as im:
    w, h = im.size
print('Saved:', out, os.path.getsize(out), 'px', w, 'x', h)
assert w < 4000 and h < 4000, f'canvas still exploded: {w}x{h}'
print('OK: canvas sane')
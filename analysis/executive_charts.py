# -*- coding: utf-8 -*-
"""Executive dashboard charts for the case-study brief (must-haves).
Creates outputs/charts/Executive/ with:
1. exec_summary_kpi.png        - MTD/QTD/YTD vs target, test volumes, region achievement, Nov pace
2. monthly_yoy_trend.png       - monthly revenue FY25-26 vs FY26-27 + YoY %
3. daily_run_rate_nov26.png    - daily revenue Nov-26 (1-15) + projected full month vs target
4. segment_asp_tests.png       - revenue by segment + top 10 tests with ASP
5. customer_concentration_gained_lost.png - Pareto top 20 + new/returning/lost monthly
6. bdm_hod_zbm_performance.png - BDM actual vs target + HOD/ZBM rollup
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
OUT = REPO + r"\outputs"
CHART = OUT + r"\charts\Executive"
DATA = REPO + r"\data"
os.makedirs(CHART, exist_ok=True)
plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD ----------
sales = pd.read_csv(DATA + r"\sales_cleaned.csv", low_memory=False)
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)
sales['Tests'] = pd.to_numeric(sales['Test Count'], errors='coerce').fillna(0)
sales['YM'] = sales['Month'].dt.to_period('M')

targets = pd.read_excel(DATA + r"\Sales_Target.xlsx")
targets['Value_Rs'] = pd.to_numeric(targets['Value (Net Sales)'], errors='coerce')
month_map = {'Apr':'Apr-26','May':'May-26','Jun':'Jun-26','Jul':'Jul-26','Aug':'Aug-26',
             'Sep':'Sep-26','Oct':'Oct-26','Nov':'Nov-26','Dec':'Dec-26','Jan':'Jan-27',
             'Feb':'Feb-27','Mar':'Mar-27'}
targets['Month_Key'] = targets['Month Y/Y'].astype(str).str.strip().map(month_map)
tgt_month = targets.groupby('Month_Key')['Value_Rs'].sum()

bdm = pd.read_csv(DATA + r"\bdm_targets_long.csv")
bdm = bdm[bdm['BDM Name'].notna()].copy()

fact = pd.read_csv(OUT + r"\fact_sales.csv", low_memory=False,
                  usecols=['Employee Code','Month Y/Y','Value (Net Sales)','Test Count','Sales type'])
fact['Month'] = pd.to_datetime(fact['Month Y/Y'], errors='coerce')
fact['Revenue'] = pd.to_numeric(fact['Value (Net Sales)'], errors='coerce').fillna(0)
fact['Tests'] = pd.to_numeric(fact['Test Count'], errors='coerce').fillna(0)
dim = pd.read_csv(OUT + r"\dim_employee.csv",
                 usecols=['Employee Code','BDM Name','HOD','ZBM','Zone','Region','Status (as of 15-Nov-26)'])
fact = fact.merge(dim, on='Employee Code', how='left')

def L(x):  # Rs to Lakhs
    return x / 1e5

def Cr(x):  # Rs to Crore
    return x / 1e7

# ---------- 1. EXEC SUMMARY KPI ----------
fy27 = sales[sales['Year'].astype(str) == 'FY 2026-27']
full = fy27[fy27['Month'] < '2026-11-01']
nov = fy27[fy27['Month'].dt.strftime('%Y-%m') == '2026-11']

ytd_actual = full['Revenue'].sum()
qtd_actual = fy27[fy27['Month'] >= '2026-10-01']['Revenue'].sum()
mtd_actual = nov['Revenue'].sum()
ytd_tests = full['Tests'].sum()
qtd_tests = fy27[fy27['Month'] >= '2026-10-01']['Tests'].sum()
mtd_tests = nov['Tests'].sum()

# prior-year same period for tests
fy26 = sales[sales['Year'].astype(str) == 'FY 2025-26']
py_full = fy26[fy26['Month'] < '2026-11-01']
ytd_tests_py = py_full['Tests'].sum()

tgt_ytd = sum(tgt_month.get(m, 0) for m in ['Apr-26','May-26','Jun-26','Jul-26','Aug-26','Sep-26','Oct-26'])
tgt_qtd = tgt_month.get('Oct-26', 0) + tgt_month.get('Nov-26', 0) * 0.5
tgt_mtd = tgt_month.get('Nov-26', 0) * 0.5

fig, axes = plt.subplots(2, 2, figsize=(16, 11))
fig.suptitle('Executive Summary — FY 26-27 to date (Apr-26 to 15-Nov-26)', fontweight='bold', fontsize=17, y=1.02)

ax = axes[0, 0]
labels = ['YTD\n(Apr-Oct)', 'QTD\n(Oct + 50% Nov)', 'MTD\n(1-15 Nov)']
actual = [L(ytd_actual), L(qtd_actual), L(mtd_actual)]
target = [L(tgt_ytd), L(tgt_qtd), L(tgt_mtd)]
x = np.arange(3)
ax.bar(x - 0.2, actual, width=0.4, label='Actual', color='#1f4e79', alpha=0.9)
ax.bar(x + 0.2, target, width=0.4, label='Target', color='#f0ad4e', alpha=0.9)
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=10)
ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Revenue vs Target — MTD / QTD / YTD', fontweight='bold', fontsize=13)
ax.legend(); ax.grid(axis='y', alpha=0.3)
for i, (a, t) in enumerate(zip(actual, target)):
    ax.text(i, max(a, t) + 2000, f'{a:,.0f}L\nvs {t:,.0f}L', ha='center', fontsize=9, fontweight='bold')

ax = axes[0, 1]
x = np.arange(2)
ax.bar(x - 0.2, [L(ytd_tests), L(ytd_tests_py)], width=0.4, label='FY 26-27 YTD', color='#2e7d32', alpha=0.9)
ax.bar(x + 0.2, [L(ytd_tests_py), L(ytd_tests_py)], width=0.4, label='FY 25-26 same months', color='#90a4ae', alpha=0.9)
ax.set_xticks(x)
ax.set_xticklabels(['FY 26-27 YTD\n(Apr-Oct)', 'FY 25-26\n(Apr-Oct)'], fontsize=10)
ax.set_ylabel('Tests (thousands)', fontsize=11)
ax.set_title('Test Volumes — YTD vs Prior Year', fontweight='bold', fontsize=13)
ax.legend(); ax.grid(axis='y', alpha=0.3)
for i, v in enumerate([L(ytd_tests), L(ytd_tests_py)]):
    ax.text(i, v + 5000, f'{v:,.0f}k', ha='center', fontsize=10, fontweight='bold')

ax = axes[1, 0]
reg = pd.read_csv(DATA + r"\perf_region.csv")
reg = reg.sort_values('Actual_Rs', ascending=False).head(8)
x = np.arange(len(reg))
ax.bar(x - 0.2, L(reg['Actual_Rs']), width=0.4, label='Actual', color='#1f4e79', alpha=0.9)
ax.bar(x + 0.2, L(reg['Target_Rs']), width=0.4, label='Target', color='#f0ad4e', alpha=0.9)
ax.set_xticks(x); ax.set_xticklabels(reg['Region'], rotation=30, ha='right', fontsize=9)
ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Region — Actual vs Target (FY 26-27 to date)', fontweight='bold', fontsize=13)
ax.legend(); ax.grid(axis='y', alpha=0.3)

ax = axes[1, 1]
nov_days = sales[sales['Month'].dt.strftime('%Y-%m') == '2026-11'].groupby('Days')['Revenue'].sum()
ax.bar(nov_days.index, L(nov_days.values), color='#ef6c00', alpha=0.9, width=0.8)
ax.set_xlabel('Day of Nov-26', fontsize=11)
ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Daily Revenue — Nov-26 (1-15 Nov only)', fontweight='bold', fontsize=13)
ax.grid(axis='y', alpha=0.3)
if len(nov_days):
    avg = nov_days.mean()
    ax.axhline(L(avg), color='black', linestyle='--', label=f'Avg/day {L(avg):,.0f}L')
    ax.legend()

plt.tight_layout()
plt.savefig(CHART + r"\exec_summary_kpi.png", bbox_inches='tight')
plt.close()
print('Saved exec_summary_kpi.png')

# ---------- 2. MONTHLY YOY TREND ----------
monthly = sales.groupby(sales['Month'].dt.to_period('M'))['Revenue'].sum()
monthly.index = monthly.index.astype(str)
labels_m = [pd.Period(m, 'M').strftime('%b-%y') for m in monthly.index]
cur = [monthly.get(str(pd.Period(f'2026-{m:02d}', 'M')), 0) for m in range(4, 12)]
prev = [monthly.get(str(pd.Period(f'2025-{m:02d}', 'M')), 0) for m in range(4, 12)]
mlabels = ['Apr','May','Jun','Jul','Aug','Sep','Oct','Nov']
x = np.arange(len(mlabels))
fig, ax1 = plt.subplots(figsize=(15, 7))
ax1.bar(x - 0.2, [Cr(v) for v in prev], width=0.4, label='FY 25-26', color='#90a4ae', alpha=0.9)
ax1.bar(x + 0.2, [Cr(v) for v in cur], width=0.4, label='FY 26-27', color='#1f4e79', alpha=0.9)
ax1.set_xticks(x); ax1.set_xticklabels(mlabels, fontsize=11)
ax1.set_ylabel('Revenue (Rs Crore)', fontsize=11)
ax1.set_title('Monthly Revenue — FY 25-26 vs FY 26-27 (Nov-26 = 1-15 Nov)', fontweight='bold', fontsize=14, pad=12)
ax1.grid(axis='y', alpha=0.3)
ax2 = ax1.twinx()
yoy = [((c - p) / p * 100) if p else np.nan for c, p in zip(cur, prev)]
ax2.plot(x, yoy, 'o-', color='#c62828', linewidth=2.5, markersize=7, label='YoY %')
ax2.axhline(0, color='gray', linestyle=':', alpha=0.7)
ax2.set_ylabel('YoY %', fontsize=11, color='#c62828')
ax2.tick_params(axis='y', colors='#c62828')
for i, v in enumerate(yoy):
    if pd.notna(v):
        ax2.text(i, v + 3, f'{v:+.1f}%', ha='center', fontsize=9, color='#c62828', fontweight='bold')
h1, l1 = ax1.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc='upper left', fontsize=11)
plt.tight_layout()
plt.savefig(CHART + r"\monthly_yoy_trend.png", bbox_inches='tight')
plt.close()
print('Saved monthly_yoy_trend.png')

# ---------- 3. DAILY RUN RATE NOV-26 ----------
nov_all = sales[sales['Month'].dt.strftime('%Y-%m') == '2026-11']
daily = nov_all.groupby('Days')['Revenue'].sum().reindex(range(1, 16), fill_value=0)
proj_full = daily.sum() * (30 / 15)
tgt_nov = tgt_month.get('Nov-26', 0)
fig, ax = plt.subplots(figsize=(15, 7))
ax.bar(daily.index, L(daily.values), color='#ef6c00', alpha=0.9, width=0.8, label='Actual daily revenue')
ax.plot(daily.index, L(daily.cumsum() / daily.index * 1), 'o-', color='#1f4e79', linewidth=2, label='Cumulative')
ax.axhline(L(tgt_nov / 30), color='#2e7d32', linestyle='--', linewidth=2, label=f'Nov target run-rate ({L(tgt_nov/30):,.0f}L/day)')
ax.axhline(L(proj_full / 30), color='#c62828', linestyle=':', linewidth=2, label=f'30-day projection ({L(proj_full):,.0f}L total)')
ax.set_xlabel('Day of Nov-26', fontsize=11)
ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Daily Run Rate — Nov-26 (1-15 Nov) and 30-Day Projection', fontweight='bold', fontsize=14, pad=12)
ax.set_xticks(range(1, 16))
ax.grid(axis='y', alpha=0.3)
ax.legend(fontsize=10)
plt.tight_layout()
plt.savefig(CHART + r"\daily_run_rate_nov26.png", bbox_inches='tight')
plt.close()
print('Saved daily_run_rate_nov26.png')

# ---------- 4. SEGMENT + ASP / TOP TESTS ----------
seg = pd.read_csv(DATA + r"\segment_summary.csv").sort_values('Actual_Rs', ascending=False)
top_tests = pd.read_csv(DATA + r"\top_tests.csv").head(10)
fig, axes = plt.subplots(1, 2, figsize=(17, 7))
ax = axes[0]
ax.barh(seg['Segment SFE Report'][::-1], L(seg['Actual_Rs'][::-1]), color='#1f4e79', alpha=0.9)
ax.set_xlabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Revenue by Segment — FY 26-27 to date', fontweight='bold', fontsize=13)
ax.grid(axis='x', alpha=0.3)
for i, (v, asp) in enumerate(zip(L(seg['Actual_Rs'][::-1]), seg['ASP'][::-1])):
    ax.text(v + 500, i, f'{v:,.0f}L  (ASP {asp:,.0f})', va='center', fontsize=9)

ax = axes[1]
ax.barh(top_tests['Test Name'][::-1], L(top_tests['Actual_Rs'][::-1]), color='#2e7d32', alpha=0.9)
ax.set_xlabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Top 10 Tests — Revenue and ASP', fontweight='bold', fontsize=13)
ax.grid(axis='x', alpha=0.3)
for i, (v, asp) in enumerate(zip(L(top_tests['Actual_Rs'][::-1]), top_tests['ASP'][::-1])):
    ax.text(v + 500, i, f'{v:,.0f}L  (ASP {asp:,.0f})', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(CHART + r"\segment_asp_tests.png", bbox_inches='tight')
plt.close()
print('Saved segment_asp_tests.png')

# ---------- 5. CUSTOMER CONCENTRATION + GAINED/LOST ----------
cust = pd.read_csv(DATA + r"\customer_summary.csv").sort_values('Actual_Rs', ascending=False)
total_rev = cust['Actual_Rs'].sum()
cust['CumShare'] = cust['Share'].cumsum()
top = cust.head(20)
# new / returning / lost monthly
cust_first = sales.groupby('Customer Code')['Month'].min()
sales2 = sales.merge(cust_first.rename('First_Month'), on='Customer Code', how='left')
sales2['Is_New'] = sales2['Month'] == sales2['First_Month']
monthly_new = sales2[sales2['Is_New']].groupby(sales2['Month'].dt.to_period('M'))['Revenue'].sum()
monthly_all = sales.groupby(sales['Month'].dt.to_period('M'))['Revenue'].sum()
# lost: customers with prior sales but no sale in a given month (simplify: prior-month active not current)
active = sales.groupby([sales['Customer Code'], sales['Month'].dt.to_period('M')])['Revenue'].sum().reset_index()
active.columns = ['Customer Code', 'Month', 'Revenue']
piv = active.pivot(index='Customer Code', columns='Month', values='Revenue').fillna(0)
months = list(piv.columns)
lost = []
for i, m in enumerate(months):
    if i == 0:
        lost.append(0)
    else:
        prev_m = months[i-1]
        lost.append(((piv[prev_m] > 0) & (piv[m] == 0)).sum())
lost = pd.Series(lost, index=months)

fig, axes = plt.subplots(1, 2, figsize=(17, 7))
ax = axes[0]
ax.bar(range(len(top)), L(top['Actual_Rs']), color='#1f4e79', alpha=0.9)
ax.set_xticks(range(len(top)))
ax.set_xticklabels([str(c)[:18] for c in top['Account name']], rotation=90, fontsize=7)
ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Top 20 Customers — Concentration', fontweight='bold', fontsize=13)
ax.grid(axis='y', alpha=0.3)
ax2 = ax.twinx()
ax2.plot(range(len(top)), top['CumShare'] * 100, 'o-', color='#c62828', linewidth=2, label='Cumulative %')
ax2.set_ylabel('Cumulative %', fontsize=11, color='#c62828')
ax2.legend(loc='upper right', fontsize=10)

ax = axes[1]
mlabels = [str(p) for p in monthly_all.index]
x = np.arange(len(mlabels))
ax.bar(x - 0.2, L(monthly_all.reindex(monthly_all.index).values), width=0.4, label='Total revenue', color='#1f4e79', alpha=0.9)
ax.bar(x + 0.2, L(monthly_new.reindex(monthly_all.index, fill_value=0).values), width=0.4, label='New customer revenue', color='#2e7d32', alpha=0.9)
ax2 = ax.twinx()
ax2.plot(x, lost.reindex(monthly_all.index, fill_value=0).values, 'o-', color='#c62828', linewidth=2, label='Lost customers (count)')
ax2.set_ylabel('Lost customers (count)', fontsize=11, color='#c62828')
ax.set_xticks(x); ax.set_xticklabels(mlabels, rotation=45, ha='right', fontsize=8)
ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=11)
ax.set_title('Monthly Revenue, New-Customer Revenue and Lost Customers', fontweight='bold', fontsize=13)
ax.grid(axis='y', alpha=0.3)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc='upper left', fontsize=9)
plt.tight_layout()
plt.savefig(CHART + r"\customer_concentration_gained_lost.png", bbox_inches='tight')
plt.close()
print('Saved customer_concentration_gained_lost.png')

# ---------- 6. BDM / HOD / ZBM PERFORMANCE ----------
# Actuals: FY 26-27 only (Apr-26 onward), excluding RUO and CRN
f27 = fact[fact['Month'] >= '2026-04-01'].copy()
core = f27[~f27['Sales type'].isin(['RUO', 'CRN'])].copy()
core['BDM Name'] = core['BDM Name'].fillna('RSM/Direct (unmapped)')
core['HOD'] = core['HOD'].fillna('Unmapped')

# BDM actuals vs FY26-27 BDM targets
bdm_act = core.groupby([core['Month'].dt.strftime('%b-%y'), 'BDM Name'])['Revenue'].sum().reset_index()
bdm_act.columns = ['Month_Key', 'BDM Name', 'Actual_Rs']
bdm_t = bdm.groupby(['BDM Name', 'Month_Key'], as_index=False)['Target_Rs'].sum()
bdm_m = pd.merge(bdm_act, bdm_t, on=['BDM Name', 'Month_Key'], how='left')
bdm_m['Target_Rs'] = bdm_m['Target_Rs'].fillna(0)
bdm_sum = bdm_m.groupby('BDM Name', as_index=False).agg(Actual_Rs=('Actual_Rs', 'sum'), Target_Rs=('Target_Rs', 'sum'))
bdm_sum = bdm_sum[bdm_sum['Target_Rs'] > 0].sort_values('Target_Rs', ascending=False).head(15)

# HOD rollup: target from BDM file, actual from dim mapping (5 HODs in data)
bdm_h = bdm.groupby(['HOD', 'Month_Key'], as_index=False)['Target_Rs'].sum()
hod_act = core.groupby([core['Month'].dt.strftime('%b-%y'), 'HOD'])['Revenue'].sum().reset_index()
hod_act.columns = ['Month_Key', 'HOD', 'Actual_Rs']
hod_m = pd.merge(hod_act, bdm_h, on=['HOD', 'Month_Key'], how='left')
hod_m['Target_Rs'] = hod_m['Target_Rs'].fillna(0)
hod_sum = hod_m.groupby('HOD', as_index=False).agg(Actual_Rs=('Actual_Rs', 'sum'), Target_Rs=('Target_Rs', 'sum'))
hod_sum = hod_sum[hod_sum['Target_Rs'] > 0].sort_values('Target_Rs', ascending=False).head(5)

def labelled_hbar(ax, df, name_col, color, tick_fs, label_fs):
    y = np.arange(len(df))
    ax.barh(y - 0.2, L(df['Actual_Rs']), height=0.4, label='Actual', color=color, alpha=0.9)
    ax.barh(y + 0.2, L(df['Target_Rs']), height=0.4, label='Target', color='#f0ad4e', alpha=0.9)
    ax.set_yticks(y); ax.set_yticklabels([str(n)[:28] for n in df[name_col]], fontsize=tick_fs)
    ax.invert_yaxis()
    ax.set_xlabel('Revenue (Rs Lakhs)', fontsize=11)
    ax.grid(axis='x', alpha=0.3)
    xmax = max(L(df['Actual_Rs']).max(), L(df['Target_Rs']).max())
    ax.set_xlim(0, xmax * 1.32)
    for yi, (a, t) in enumerate(zip(df['Actual_Rs'], df['Target_Rs'])):
        ax.text(L(a), yi - 0.2, f'{L(a):,.0f}', va='center', ha='left', fontsize=label_fs)
        ax.text(L(t), yi + 0.2, f'{L(t):,.0f}', va='center', ha='left', fontsize=label_fs)
        ax.text(xmax * 1.30, yi, f'Ach {a / t:.1%}', va='center', ha='right',
                fontsize=label_fs + 0.5, fontweight='bold', color='#333333')

fig, axes = plt.subplots(1, 2, figsize=(18, 8))
labelled_hbar(axes[0], bdm_sum, 'BDM Name', '#1f4e79', 9, 7)
axes[0].set_title('Top 15 BDMs — Actual vs Target (FY 26-27 to date)', fontweight='bold', fontsize=13)
axes[0].legend(loc='lower right')

labelled_hbar(axes[1], hod_sum, 'HOD', '#2e7d32', 11, 9)
axes[1].set_title('Top 5 HODs — Actual vs Target (BDM targets rolled up)', fontweight='bold', fontsize=13)
axes[1].legend(loc='lower right')

fig.text(0.5, 0.015,
         'FY 26-27 to date (Apr-26 onward) | RUO and CRN excluded from actuals | Targets from BDM file',
         ha='center', fontsize=10, style='italic')
plt.tight_layout(rect=[0, 0.03, 1, 1])
plt.savefig(CHART + r"\bdm_hod_zbm_performance.png", facecolor='white')
plt.close()
print('Saved bdm_hod_zbm_performance.png')
print('Done.')

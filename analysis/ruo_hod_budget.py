# -*- coding: utf-8 -*-
"""RUO (research-purpose only) spend by HOD: FY25-26 vs FY26-27 bar chart
+ a budget recommendation table (CSV) per HOD."""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
OUT = REPO + r"\outputs"
CHART = OUT + r"\charts\Executive"
os.makedirs(CHART, exist_ok=True)
plt.rcParams.update({'figure.dpi': 120, 'font.size': 10, 'figure.facecolor': 'white'})

df = pd.read_csv(REPO + r"\data\sales_cleaned.csv", low_memory=False,
                usecols=['Year', 'Value (Net Sales)', 'Sales type', 'HOD'])
ruo = df[df['Sales type'].astype(str).str.upper() == 'RUO'].copy()
ruo['Rev'] = pd.to_numeric(ruo['Value (Net Sales)'], errors='coerce').fillna(0)

piv = ruo.pivot_table(index='HOD', columns='Year', values='Rev', aggfunc='sum').fillna(0)
for y in ['FY 2025-26', 'FY 2026-27']:
    if y not in piv.columns:
        piv[y] = 0.0
piv = piv.reset_index().rename(columns={'FY 2025-26': 'FY25_26_RUO', 'FY 2026-27': 'FY26_27_RUO'})
piv['Total_RUO'] = piv['FY25_26_RUO'] + piv['FY26_27_RUO']

# Budget recommendation: research budget per HOD.
# Logic = carry forward the higher of last year / current year actual, plus a 20% growth buffer,
# floored at the prior-year actual so no HOD loses research funding.
piv['Recommended_RUO_Budget'] = (
    np.maximum(piv['FY25_26_RUO'], piv['FY26_27_RUO']) * 1.20
).round(2)
# If no prior year but current exists, still budget current*1.2; if both zero, 0
piv['Recommended_RUO_Budget'] = piv['Recommended_RUO_Budget'].where(piv['Recommended_RUO_Budget'] > 0, 0)

# Convert to Rs Lakhs for readability
for c in ['FY25_26_RUO', 'FY26_27_RUO', 'Total_RUO', 'Recommended_RUO_Budget']:
    piv[c + '_L'] = (piv[c] / 1e5).round(2)

print(piv[['HOD', 'FY25_26_RUO_L', 'FY26_27_RUO_L', 'Recommended_RUO_Budget_L']].to_string(index=False))

# ---------- CHART ----------
x = np.arange(len(piv))
w = 0.38
fig, ax = plt.subplots(figsize=(12, 7))
ax.bar(x - w / 2, piv['FY25_26_RUO_L'], width=w, label='FY 25-26 Actual', color='#90a4ae', alpha=0.9)
ax.bar(x + w / 2, piv['FY26_27_RUO_L'], width=w, label='FY 26-27 Actual (to 15-Nov)', color='#1f4e79', alpha=0.9)
ax.plot(x, piv['Recommended_RUO_Budget_L'], 'D-', color='#c62828', linewidth=2.5, markersize=9,
        label='Recommended RUO Research Budget')
ax.set_xticks(x)
ax.set_xticklabels(piv['HOD'], fontsize=12)
ax.set_ylabel('Rs Lakhs', fontsize=12)
ax.set_title('RUO (Research-Purpose Only) Spend by HOD — FY 25-26 vs FY 26-27 + Recommended Budget',
            fontweight='bold', fontsize=14, pad=12)
ax.grid(axis='y', alpha=0.3)
ax.legend(fontsize=11)
for i, (a, b, r) in enumerate(zip(piv['FY25_26_RUO_L'], piv['FY26_27_RUO_L'], piv['Recommended_RUO_Budget_L'])):
    ax.text(i, max(a, b, r) + 15, f'Recommended\nRs {r:,.1f}L', ha='center', fontsize=10, color='#c62828', fontweight='bold')
plt.tight_layout()
out = CHART + r"\ruo_spend_by_hod.png"
plt.savefig(out, bbox_inches='tight')
plt.close()
print('Saved:', out, os.path.getsize(out))

# ---------- BUDGET TABLE (CSV) ----------
table = piv[['HOD', 'FY25_26_RUO', 'FY26_27_RUO', 'Total_RUO', 'Recommended_RUO_Budget']].copy()
table.columns = ['HOD', 'FY25-26_RUO_Rs', 'FY26-27_RUO_Rs', 'Total_RUO_Rs', 'Recommended_RUO_Budget_Rs']
table['FY25-26_RUO_L'] = (table['FY25-26_RUO_Rs'] / 1e5).round(2)
table['FY26-27_RUO_L'] = (table['FY26-27_RUO_Rs'] / 1e5).round(2)
table['Recommended_RUO_Budget_L'] = (table['Recommended_RUO_Budget_Rs'] / 1e5).round(2)
table = table[['HOD', 'FY25-26_RUO_Rs', 'FY26-27_RUO_Rs', 'Total_RUO_Rs',
              'Recommended_RUO_Budget_Rs', 'FY25-26_RUO_L', 'FY26-27_RUO_L', 'Recommended_RUO_Budget_L']]
tbl_out = OUT + r"\ruo_budget_recommendation.csv"
table.to_csv(tbl_out, index=False)
print('Saved:', tbl_out, os.path.getsize(tbl_out))
print('Done.')

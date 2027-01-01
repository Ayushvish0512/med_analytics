# -*- coding: utf-8 -*-
"""1) Revenue by test (top tests) chart.
2) RUO budget recommendation as a table PNG (matplotlib table).
3) RUO spend by HOD annotated with the RUO test used (single RUO test).
All exclude CRN and RUO from normal revenue; RUO shown only in RUO views.
"""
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
                usecols=['Value (Net Sales)', 'Sales type', 'Test Code', 'Test Name',
                         'Top Test- New Review Format ', 'HOD', 'Year'])
df['Rev'] = pd.to_numeric(df['Value (Net Sales)'], errors='coerce').fillna(0)

# Exclude CRN and RUO from general revenue/test views
gen = df[~df['Sales type'].astype(str).str.upper().isin(['CRN', 'RUO'])].copy()

# ---------- 1. TOP TESTS BY REVENUE ----------
top = (gen.groupby(['Test Code', 'Test Name'], as_index=False)['Rev'].sum()
          .sort_values('Rev', ascending=False).head(15))
top['L'] = top['Rev'] / 1e5

fig, ax = plt.subplots(figsize=(15, 8))
labels = [str(n)[:45] if pd.notna(n) else str(c) for n, c in zip(top['Test Name'], top['Test Code'])]
ax.barh(range(len(top)), top['L'], color='#1f4e79', alpha=0.9)
ax.set_yticks(range(len(top)))
ax.set_yticklabels(labels, fontsize=9)
ax.invert_yaxis()
ax.set_xlabel('Revenue (Rs Lakhs)', fontsize=12)
ax.set_title('Top 15 Tests by Revenue — FY 25-26 to 15-Nov-26 (CRN/RUO excluded)',
            fontweight='bold', fontsize=14, pad=12)
ax.grid(axis='x', alpha=0.3)
for i, (v, code) in enumerate(zip(top['L'], top['Test Code'])):
    ax.text(v + 50, i, f'Rs {v:,.1f}L  ({code})', va='center', fontsize=9)
ax.set_xlim(0, top['L'].max() * 1.35)
plt.tight_layout()
out1 = CHART + r"\revenue_by_top_tests.png"
plt.savefig(out1, bbox_inches='tight')
plt.close()
print('Saved:', out1, os.path.getsize(out1))

# ---------- 2. RUO BUDGET TABLE PNG ----------
tbl = pd.read_csv(OUT + r"\ruo_budget_recommendation.csv")
tbl_disp = tbl.copy()
tbl_disp['FY25-26_RUO_L'] = tbl_disp['FY25-26_RUO_L'].map(lambda x: f'{x:,.2f}')
tbl_disp['FY26-27_RUO_L'] = tbl_disp['FY26-27_RUO_L'].map(lambda x: f'{x:,.2f}')
tbl_disp['Recommended_RUO_Budget_L'] = tbl_disp['Recommended_RUO_Budget_L'].map(lambda x: f'{x:,.2f}')
tbl_disp = tbl_disp[['HOD', 'FY25-26_RUO_L', 'FY26-27_RUO_L', 'Recommended_RUO_Budget_L']]
tbl_disp.columns = ['HOD', 'FY25-26 RUO (Rs L)', 'FY26-27 RUO (Rs L)', 'Recommended RUO Budget (Rs L)']

fig, ax = plt.subplots(figsize=(12, 4.5))
ax.axis('off')
ax.set_title('RUO Research Budget Recommendation by HOD\n(Recommended = higher of FY25-26 / FY26-27 actual × 1.20)',
            fontweight='bold', fontsize=14, pad=15)
table = ax.table(cellText=tbl_disp.values, colLabels=tbl_disp.columns, loc='center', cellLoc='center')
table.auto_set_font_size(False)
table.set_fontsize(13)
table.scale(1, 1.8)
# style header
for (r, c), cell in table.get_celld().items():
    if r == 0:
        cell.set_facecolor('#1f4e79')
        cell.set_text_props(color='white', fontweight='bold')
    elif r % 2 == 0:
        cell.set_facecolor('#eef2f7')
    cell.set_edgecolor('#b0b0b0')
plt.tight_layout()
out2 = CHART + r"\ruo_budget_table.png"
plt.savefig(out2, bbox_inches='tight')
plt.close()
print('Saved:', out2, os.path.getsize(out2))

# ---------- 3. RUO SPEND BY HOD with the RUO test used ----------
ruo = df[df['Sales type'].astype(str).str.upper() == 'RUO'].copy()
piv = (ruo.pivot_table(index='HOD', columns='Year', values='Rev', aggfunc='sum')
         .reindex(columns=['FY 2025-26', 'FY 2026-27']).fillna(0))
piv['Total'] = piv.sum(axis=1)
piv = piv.reset_index()
piv['Recommended'] = np.maximum(piv.get('FY 2025-26', 0), piv.get('FY 2026-27', 0)) * 1.20

test_name = ruo['Test Name'].dropna().unique()
test_label = test_name[0] if len(test_name) else 'RUO'
test_code = ruo['Test Code'].dropna().unique()
code_label = test_code[0] if len(test_code) else 'RUO'

x = np.arange(len(piv))
w = 0.38
fig, ax = plt.subplots(figsize=(12, 7))
ax.bar(x - w / 2, piv['FY 2025-26'] / 1e5, width=w, label='FY 25-26 Actual', color='#90a4ae', alpha=0.9)
ax.bar(x + w / 2, piv['FY 2026-27'] / 1e5, width=w, label='FY 26-27 Actual (to 15-Nov)', color='#1f4e79', alpha=0.9)
ax.plot(x, piv['Recommended'] / 1e5, 'D-', color='#c62828', linewidth=2.5, markersize=9,
        label='Recommended RUO Research Budget')
ax.set_xticks(x)
ax.set_xticklabels(piv['HOD'], fontsize=12)
ax.set_ylabel('Rs Lakhs', fontsize=12)
ax.set_title(f'RUO (Research-Purpose Only) Spend by HOD — Test: {code_label} / {test_label}\nFY 25-26 vs FY 26-27 + Recommended Budget',
            fontweight='bold', fontsize=13, pad=12)
ax.grid(axis='y', alpha=0.3)
ax.legend(fontsize=11)
for i, (a, b, r) in enumerate(zip(piv['FY 2025-26'] / 1e5, piv['FY 2026-27'] / 1e5, piv['Recommended'] / 1e5)):
    ax.text(i, max(a, b, r) + 15, f'Recommended\nRs {r:,.1f}L', ha='center', fontsize=10, color='#c62828', fontweight='bold')
plt.tight_layout()
out3 = CHART + r"\ruo_spend_by_hod.png"
plt.savefig(out3, bbox_inches='tight')
plt.close()
print('Saved:', out3, os.path.getsize(out3))
print('Done.')

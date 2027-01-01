# -*- coding: utf-8 -*-
"""RUO (research-purpose only) revenue by City — FY 25-26 vs FY 26-27."""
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
plt.rcParams.update({'figure.dpi': 120, 'font.size': 11, 'figure.facecolor': 'white'})

df = pd.read_csv(REPO + r"\data\sales_cleaned.csv", low_memory=False,
                usecols=['Value (Net Sales)', 'Sales type', 'City', 'Year'])
ruo = df[df['Sales type'].astype(str).str.upper() == 'RUO'].copy()
ruo['Rev'] = pd.to_numeric(ruo['Value (Net Sales)'], errors='coerce').fillna(0)

piv = (ruo.pivot_table(index='City', columns='Year', values='Rev', aggfunc='sum')
         .reindex(columns=['FY 2025-26', 'FY 2026-27'])
         .fillna(0))
piv['Total'] = piv.sum(axis=1)
piv = piv.reset_index()
piv = piv.sort_values('Total', ascending=False)

piv['FY25_26_L'] = piv['FY 2025-26'] / 1e5
piv['FY26_27_L'] = piv['FY 2026-27'] / 1e5

print(piv[['City', 'FY25_26_L', 'FY26_27_L', 'Total']].to_string())

x = np.arange(len(piv))
w = 0.38
fig, ax = plt.subplots(figsize=(13, 7))
ax.bar(x - w / 2, piv['FY25_26_L'], width=w, label='FY 25-26 Actual', color='#90a4ae', alpha=0.9)
ax.bar(x + w / 2, piv['FY26_27_L'], width=w, label='FY 26-27 Actual (to 15-Nov)', color='#1f4e79', alpha=0.9)
ax.set_xticks(x)
ax.set_xticklabels(piv['City'], rotation=20, ha='right', fontsize=11)
ax.set_ylabel('RUO Revenue (Rs Lakhs)', fontsize=12)
ax.set_title('RUO (Research-Purpose Only) Revenue by City — FY 25-26 vs FY 26-27',
            fontweight='bold', fontsize=14, pad=12)
ax.grid(axis='y', alpha=0.3)
ax.legend(fontsize=12)
for i, (a, b) in enumerate(zip(piv['FY25_26_L'], piv['FY26_27_L'])):
    ax.text(i, max(a, b) + 40, f'{a:,.1f} → {b:,.1f}', ha='center', fontsize=10, fontweight='bold')
ax.set_ylim(0, max(piv['FY25_26_L'].max(), piv['FY26_27_L'].max()) * 1.25)
plt.tight_layout()
out = CHART + r"\ruo_by_city.png"
plt.savefig(out, bbox_inches='tight')
plt.close()
print('Saved:', out, os.path.getsize(out))

# Also save a small CSV of the values
piv_out = piv[['City', 'FY 2025-26', 'FY 2026-27', 'Total']].rename(
    columns={'FY 2025-26': 'FY25-26_RUO_Rs', 'FY 2026-27': 'FY26-27_RUO_Rs', 'Total': 'Total_RUO_Rs'})
piv_out.to_csv(OUT + r"\ruo_by_city.csv", index=False)
print('Saved CSV:', OUT + r"\ruo_by_city.csv")
print('Done.')

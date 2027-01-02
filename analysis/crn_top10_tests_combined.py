# -*- coding: utf-8 -*-
"""Top 10 tests by combined CRN value (FY25-26 + FY26-27, absolute)."""
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"
CRN_DIR = OUT_DIR + r"\charts\CRN"
os.makedirs(CRN_DIR, exist_ok=True)
plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

crn = pd.read_csv(OUT_DIR + r"\crn_only.csv", low_memory=False)
crn['Revenue'] = pd.to_numeric(crn['Value (Net Sales)'], errors='coerce').fillna(0)

agg = crn.groupby(['Test Code', 'Test Name'], as_index=False)['Revenue'].sum()
agg['CRN_Abs'] = agg['Revenue'].abs()
agg = agg.sort_values('CRN_Abs', ascending=False).head(10)

fig, ax = plt.subplots(figsize=(12, 7))
y = range(len(agg))
bars = ax.barh(y, agg['CRN_Abs'] / 1e5, color='#c62828', alpha=0.9)
ax.set_yticks(y)
ax.set_yticklabels([f"{t[:32]} ({c})" for t, c in zip(agg['Test Name'], agg['Test Code'])], fontsize=9)
ax.invert_yaxis()
ax.set_xlabel('Credit Note Amount (Rs Lakhs, absolute)', fontsize=11)
ax.set_title('Top 10 Tests by Combined CRN Value (FY25-26 + FY26-27)', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='x', alpha=0.3)
for yi, v in enumerate(agg['CRN_Abs']):
    ax.text(v / 1e5, yi, f' {v / 1e5:,.1f}L', va='center', fontsize=9, fontweight='bold')

plt.tight_layout()
out = CRN_DIR + r"\crn_top10_tests_combined.png"
plt.savefig(out, bbox_inches='tight')
plt.close()
print("Saved:", out, os.path.getsize(out))
print(agg[['Test Code', 'Test Name', 'CRN_Abs']].to_string(index=False))
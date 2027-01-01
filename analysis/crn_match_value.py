# -*- coding: utf-8 -*-
"""Single combined chart for CRN match status — VALUE (Rs Lakhs) not count, fixed title overlap."""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"
CRN_DIR = OUT_DIR + r"\charts\CRN"

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD ----------
crn = pd.read_csv(OUT_DIR + r"\crn_only.csv", low_memory=False)
crn['Revenue'] = pd.to_numeric(crn['Value (Net Sales)'], errors='coerce').fillna(0)

# ---------- DATA BY VALUE (Rs Lakhs) ----------
statuses = ['Matched\n(sample only)', 'Matched\n(customer only)', 'Orphaned\n(no match)']
values_lakhs = [
    abs(crn[crn['Match_Status'] == 'Matched (sample only)']['Revenue'].sum()) / 1e5,
    abs(crn[crn['Match_Status'] == 'Matched (customer only)']['Revenue'].sum()) / 1e5,
    abs(crn[crn['Match_Status'] == 'Orphaned (no match)']['Revenue'].sum()) / 1e5,
]
total_val = abs(crn['Revenue'].sum()) / 1e5
colors = ['#f57c00', '#1f4e79', '#c62828']

print("Values (Rs Lakhs):", values_lakhs)
print("Total (Rs Lakhs):", total_val)

# ---------- CHART ----------
fig, ax = plt.subplots(figsize=(12, 8))
bars = ax.bar(statuses, values_lakhs, color=colors, width=0.6, alpha=0.9)
ax.set_ylabel('Leakage Value (Rs Lakhs)', fontsize=12)
ax.set_title('CRN Match Status — Value (excl Nov-26)', fontweight='bold', fontsize=15, pad=20)
ax.grid(axis='y', alpha=0.3)
ax.set_ylim(0, max(values_lakhs) * 1.35)

# Labels with value and percentage
for i, (v, c) in enumerate(zip(values_lakhs, colors)):
    pct = v / total_val * 100
    ax.text(i, v + total_val * 0.02, f'Rs {v:,.1f} L\n({pct:.1f}%)', ha='center', fontsize=13, fontweight='bold')

# Annotation
ax.text(0.5, 0.02, f'Total orphaned/partial value: Rs {sum(values_lakhs):,.1f} L (of Rs {total_val:,.1f} L CRN)',
        transform=ax.transAxes, ha='center', fontsize=10, color='#666666', style='italic')

plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_match_status_combined_value.png", bbox_inches='tight')
plt.close()

print("Saved: crn_match_status_combined_value.png")
print("Done.")

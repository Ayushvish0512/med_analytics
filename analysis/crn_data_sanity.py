# -*- coding: utf-8 -*-
"""Data sanity chart: CRN match issues only (excluding Matched both)."""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"
CRN_DIR = OUT_DIR + r"\charts\CRN"
os.makedirs(CRN_DIR, exist_ok=True)

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD ----------
crn = pd.read_csv(OUT_DIR + r"\crn_only.csv", low_memory=False)
crn['Revenue'] = pd.to_numeric(crn['Value (Net Sales)'], errors='coerce').fillna(0)

# ---------- DATA (only the 3 problem categories) ----------
statuses = ['Matched\n(sample only)', 'Matched\n(customer only)', 'Orphaned\n(no match)']
counts = [193, 363, 256]
values = [abs(crn[crn['Match_Status'] == 'Matched (sample only)']['Revenue'].sum()) / 1e5,
          abs(crn[crn['Match_Status'] == 'Matched (customer only)']['Revenue'].sum()) / 1e5,
          abs(crn[crn['Match_Status'] == 'Orphaned (no match)']['Revenue'].sum()) / 1e5]
colors = ['#f57c00', '#1f4e79', '#c62828']

# ---------- CHART ----------
fig, ax = plt.subplots(figsize=(12, 7))
bars = ax.bar(statuses, counts, color=colors, width=0.6, alpha=0.9)
ax.set_ylabel('CRN Row Count', fontsize=12)
ax.set_title('CRN Data Sanity Issues — Match by Sample ID & Customer Code', fontweight='bold', fontsize=15, pad=20)
ax.grid(axis='y', alpha=0.3)
ax.set_ylim(0, max(counts) * 1.3)

for i, (c, v) in enumerate(zip(counts, values)):
    pct = c / len(crn) * 100
    ax.text(i, c + 20, f'{c:,}\n({pct:.1f}%)\nRs {v:,.1f} L', ha='center', fontsize=11, fontweight='bold')

ax.text(0.5, 0.02, 'These 3 categories (812 rows) are data sanity/leakage issues. "Matched (both)" (3,574) is the only valid match.',
        transform=ax.transAxes, ha='center', fontsize=10, color='#666666', style='italic')

plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_data_sanity_match_status.png", bbox_inches='tight')
plt.close()

print("Saved: crn_data_sanity_match_status.png")
print("Done.")

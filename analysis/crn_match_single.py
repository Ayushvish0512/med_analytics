# -*- coding: utf-8 -*-
"""Single combined chart for CRN match status: sample-only, customer-only, orphaned."""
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

# ---------- DATA ----------
statuses = ['Matched (sample only)', 'Matched (customer only)', 'Orphaned (no match)']
counts = [193, 363, 256]
colors = ['#f57c00', '#1f4e79', '#c62828']

# ---------- CHART: Single combined bar chart ----------
fig, ax = plt.subplots(figsize=(12, 7))
bars = ax.bar(statuses, counts, color=colors, width=0.6, alpha=0.9)
ax.set_ylabel('CRN Row Count', fontsize=12)
ax.set_title('CRN Match Status — Data Sanity / Leakage', fontweight='bold', fontsize=15, pad=15)
ax.grid(axis='y', alpha=0.3)

# Labels with counts and percentages
for i, (v, c) in enumerate(zip(counts, colors)):
    pct = v / len(crn) * 100
    ax.text(i, v + 30, f'{v}\n({pct:.1f}%)', ha='center', fontsize=13, fontweight='bold')

# Annotation about the validity issue
ax.text(0.5, 0.02, 'Only "Matched (both)" (3,574) is fully valid. These 3 categories = 812 rows (18.5%) are data sanity/leakage issues.',
        transform=ax.transAxes, ha='center', fontsize=10, color='#666666', style='italic')

plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_match_status_combined.png", bbox_inches='tight')
plt.close()

print("Saved: crn_match_status_combined.png")
print("Done.")

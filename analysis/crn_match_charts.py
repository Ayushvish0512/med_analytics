# -*- coding: utf-8 -*-
"""3 CRN match-status charts: sample-only match, customer-only match, orphaned (no match)."""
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

status_counts = crn['Match_Status'].value_counts()
print("Match status counts:")
print(status_counts.to_string())

# ---------- CHART 1: Matched (sample only) — 193 rows ----------
sample_only = crn[crn['Match_Status'] == 'Matched (sample only)']
fig, ax = plt.subplots(figsize=(10, 7))
bars = ax.bar(['Matched (sample only)'], [len(sample_only)], color='#f57c00', width=0.5, alpha=0.9)
ax.set_ylabel('CRN Row Count', fontsize=11)
ax.set_title('CRN Matched by Sample ID Only (193 rows, 4.4%)\nData Sanity Issue: Customer Code NOT matched', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)
ax.text(0, len(sample_only) + 10, f'{len(sample_only)} rows\n({len(sample_only)/len(crn)*100:.1f}% of total)', ha='center', fontsize=12, fontweight='bold')
ax.text(0.5, 0.02, 'Warning: Sample ID matches but Customer Code does not — possible data integrity issue',
        transform=ax.transAxes, ha='center', fontsize=10, color='#c62828', style='italic')
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_match_sample_only.png", bbox_inches='tight')
plt.close()

# ---------- CHART 2: Matched (customer only) — 363 rows ----------
cust_only = crn[crn['Match_Status'] == 'Matched (customer only)']
fig, ax = plt.subplots(figsize=(10, 7))
bars = ax.bar(['Matched (customer only)'], [len(cust_only)], color='#1f4e79', width=0.5, alpha=0.9)
ax.set_ylabel('CRN Row Count', fontsize=11)
ax.set_title('CRN Matched by Customer Code Only (363 rows, 8.3%)\nData Sanity Issue: Sample ID NOT matched', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)
ax.text(0, len(cust_only) + 10, f'{len(cust_only)} rows\n({len(cust_only)/len(crn)*100:.1f}% of total)', ha='center', fontsize=12, fontweight='bold')
ax.text(0.5, 0.02, 'Warning: Customer Code matches but Sample ID does not — possible data integrity issue',
        transform=ax.transAxes, ha='center', fontsize=10, color='#c62828', style='italic')
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_match_customer_only.png", bbox_inches='tight')
plt.close()

# ---------- CHART 3: Orphaned (no match) — 256 rows ----------
orphaned = crn[crn['Match_Status'] == 'Orphaned (no match)']
fig, ax = plt.subplots(figsize=(10, 7))
bars = ax.bar(['Orphaned (no match)'], [len(orphaned)], color='#c62828', width=0.5, alpha=0.9)
ax.set_ylabel('CRN Row Count', fontsize=11)
ax.set_title('CRN Orphaned — No Match (256 rows, 5.8%)\nData Leakage / Sanity Issue: Neither Sample ID nor Customer Code found', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)
ax.text(0, len(orphaned) + 10, f'{len(orphaned)} rows\n({len(orphaned)/len(crn)*100:.1f}% of total)', ha='center', fontsize=12, fontweight='bold')
ax.text(0.5, 0.02, 'Critical: CRN cannot be traced to any sale — potential leakage / data corruption',
        transform=ax.transAxes, ha='center', fontsize=10, color='#c62828', style='italic')
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_match_orphaned.png", bbox_inches='tight')
plt.close()

# ---------- SUMMARY CHART: All statuses with "both" as the only valid match ----------
fig, ax = plt.subplots(figsize=(12, 7))
statuses = ['Matched (both)', 'Matched (sample only)', 'Matched (customer only)', 'Orphaned (no match)']
counts = [3574, 193, 363, 256]
colors = ['#2e7d32', '#f57c00', '#1f4e79', '#c62828']
bars = ax.bar(statuses, counts, color=colors, width=0.6, alpha=0.9)
ax.set_ylabel('CRN Row Count', fontsize=11)
ax.set_title('CRN Match Status — Only "Matched (both)" is Fully Valid', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)
for i, v in enumerate(counts):
    ax.text(i, v + 100, f'{v:,}\n({v/len(crn)*100:.1f}%)', ha='center', fontsize=10, fontweight='bold')
ax.text(0.5, 0.02, f'Total CRN: {len(crn):,} rows | Valid (both): 3,574 | Partial matches: 556 | Orphaned: 256',
        transform=ax.transAxes, ha='center', fontsize=10, color='#666666', style='italic')
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_match_status_summary.png", bbox_inches='tight')
plt.close()

print("\n3 charts + summary saved to:", CRN_DIR)
print("Done.")

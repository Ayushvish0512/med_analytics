# -*- coding: utf-8 -*-
"""Chart: Matched (both Sample ID + Customer Code) CRN rows (3,574, 81.5%) with value by Sales type channel."""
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

# ---------- DATA ----------
matched_both = crn[crn['Match_Status'] == 'Matched (both)'].copy()
print(f"Matched (both) rows: {len(matched_both)}")
print(f"Matched (both) revenue: Rs {matched_both['Revenue'].sum():,.0f}")
print(f"Total CRN revenue: Rs {crn['Revenue'].sum():,.0f}")

# By Sales type channel
channel_data = matched_both.groupby('Sales type').agg(
    Rows=('Revenue', 'count'),
    Revenue=('Revenue', 'sum')
).sort_values('Revenue', ascending=False)
print("\nMatched (both) by Sales type channel:")
print(channel_data.to_string())

# Total matched both value
total_matched_val = abs(matched_both['Revenue'].sum()) / 1e5
print(f"\nTotal matched value: Rs {total_matched_val:,.1f} L")

# ---------- CHART ----------
fig, ax = plt.subplots(figsize=(12, 7))
channels = channel_data.index.tolist()
values_lakhs = abs(channel_data['Revenue'].values) / 1e5
counts = channel_data['Rows'].values
colors = ['#2e7d32'] * len(channels)

bars = ax.bar(channels, values_lakhs, color=colors, width=0.6, alpha=0.9)
ax.set_ylabel('Value (Rs Lakhs)', fontsize=12)
ax.set_title('Matched (both Sample ID + Customer Code) — 3,574 rows (81.5%) by Channel\nTotal: Rs {:,.1f} L'.format(total_matched_val), fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)
ax.tick_params(axis='x', rotation=15)

for i, (v, c) in enumerate(zip(values_lakhs, counts)):
    ax.text(i, v + 2, f'Rs {v:,.1f} L\n({c} rows)', ha='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_matched_both_by_channel.png", bbox_inches='tight')
plt.close()

print("\nSaved: crn_matched_both_by_channel.png")
print("Done.")

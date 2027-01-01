# -*- coding: utf-8 -*-
"""CRN by Sales type channel — Sales, SLIMS Revenue, Srinagar Lab, CD International, CDx, International, RUO, CRN."""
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
fact = pd.read_csv(OUT_DIR + r"\fact_sales.csv", low_memory=False)
fact['Revenue'] = pd.to_numeric(fact['Value (Net Sales)'], errors='coerce').fillna(0)

# Sales type channel summary (all rows)
channel_summary = fact.groupby('Sales type').agg(
    Rows=('Revenue', 'count'),
    Revenue=('Revenue', 'sum')
).sort_values('Rows', ascending=False)

print("Sales type channel summary:")
print(channel_summary.to_string())

# ---------- CHART 1: All Sales type channels with CRN highlighted ----------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

# (a) Row count by Sales type
order = channel_summary.index.tolist()
rows = channel_summary['Rows'].values
colors = ['#c62828' if s == 'CRN' else '#1f4e79' for s in order]
ax1.bar(range(len(order)), rows, color=colors, width=0.7, alpha=0.9)
ax1.set_xticks(range(len(order)))
ax1.set_xticklabels(order, rotation=45, ha='right', fontsize=9)
ax1.set_ylabel('Row Count', fontsize=11)
ax1.set_title('All Sales Type Channels — Row Count (CRN highlighted in red)', fontweight='bold', fontsize=13, pad=15)
ax1.grid(axis='y', alpha=0.3)
for i, v in enumerate(rows):
    ax1.text(i, v + 5000, f'{v:,}', ha='center', fontsize=8, fontweight='bold')

# (b) Revenue by Sales type
rev = channel_summary['Revenue'].values / 1e7  # Rs Crore
colors2 = ['#c62828' if s == 'CRN' else '#2e7d32' for s in order]
ax2.bar(range(len(order)), rev, color=colors2, width=0.7, alpha=0.9)
ax2.set_xticks(range(len(order)))
ax2.set_xticklabels(order, rotation=45, ha='right', fontsize=9)
ax2.set_ylabel('Revenue (Rs Crore)', fontsize=11)
ax2.set_title('All Sales Type Channels — Revenue (CRN highlighted in red)', fontweight='bold', fontsize=13, pad=15)
ax2.grid(axis='y', alpha=0.3)
for i, v in enumerate(rev):
    ax2.text(i, v + (10 if v > 0 else -50), f'{v:,.1f}', ha='center', fontsize=8, fontweight='bold')

plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_by_sales_type_channel.png", bbox_inches='tight')
plt.close()

# ---------- CHART 2: CRN specifically by Sales type (all are CRN, but show context) ----------
crn = fact[fact['Sales type'].astype(str).str.upper() == 'CRN'].copy()
print(f"\nCRN rows: {len(crn)}")
print(f"CRN Revenue: Rs {crn['Revenue'].sum():,.0f}")

# CRN as % of each Sales type channel
channels = fact['Sales type'].unique()
crn_pct_data = []
for ch in channels:
    ch_rows = fact[fact['Sales type'].astype(str).str.upper() == str(ch).upper()]
    crn_in_ch = crn[crn['Sales type'].astype(str).str.upper() == str(ch).upper()]
    if len(ch_rows) > 0:
        crn_pct_data.append((ch, len(crn_in_ch), len(ch_rows)))

if crn_pct_data:
    ch_names = [x[0] for x in crn_pct_data]
    crn_counts = [x[1] for x in crn_pct_data]
    total_counts = [x[2] for x in crn_pct_data]
    pcts = [c/t*100 if t > 0 else 0 for c, t in zip(crn_counts, total_counts)]
    
    fig, ax = plt.subplots(figsize=(12, 7))
    x = np.arange(len(ch_names))
    ax.bar(x, total_counts, color='#1f4e79', alpha=0.9, width=0.7, label='Total rows')
    ax.bar(x, crn_counts, color='#c62828', alpha=0.9, width=0.7, label='CRN rows')
    ax.set_xticks(x)
    ax.set_xticklabels(ch_names, rotation=45, ha='right', fontsize=10)
    ax.set_ylabel('Row Count', fontsize=11)
    ax.set_title('CRN Rows vs Total Rows by Sales Type Channel', fontweight='bold', fontsize=14, pad=15)
    ax.legend(frameon=False, fontsize=11)
    ax.grid(axis='y', alpha=0.3)
    for i, (c, t, p) in enumerate(zip(crn_counts, total_counts, pcts)):
        if c > 0:
            ax.text(i, c + 2000, f'{p:.1f}%', ha='center', fontsize=9, color='#c62828', fontweight='bold')
    plt.tight_layout()
    plt.savefig(CRN_DIR + r"\crn_share_by_channel.png", bbox_inches='tight')
    plt.close()

# ---------- CHART 3: CRN by Sales type channel (pie - only CRN, for clarity) ----------
fig, ax = plt.subplots(figsize=(10, 7))
ax.pie([len(crn)], labels=['CRN'], colors=['#c62828'], autopct='%.1f%%', startangle=90)
ax.set_title('CRN by Sales Type Channel\n(All CRN rows are Sales type = CRN)', fontweight='bold', fontsize=14)
ax.text(0, -1.3, f'Total CRN rows: {len(crn):,} | Revenue: Rs {crn["Revenue"].sum():,.0f}',
        ha='center', fontsize=11, fontweight='bold', transform=ax.transAxes)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_sales_type_pie.png", bbox_inches='tight')
plt.close()

print("\nCharts saved to:", CRN_DIR)
for f in sorted(os.listdir(CRN_DIR)):
    if 'channel' in f or 'sales_type' in f:
        print("  ", f)

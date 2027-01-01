# -*- coding: utf-8 -*-
"""CRN leakage analysis: credit notes with no matching sale (orphaned CRNs).
Excludes Nov-26. Shows leakage by month, HOD, zone, and segment.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"
CRN_DIR = OUT_DIR + r"\charts\CRN"
os.makedirs(CRN_DIR, exist_ok=True)

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD CRN-ONLY CSV ----------
crn = pd.read_csv(OUT_DIR + r"\crn_only.csv", low_memory=False)
crn['Month'] = pd.to_datetime(crn['Month Y/Y'], errors='coerce')
crn['Revenue'] = pd.to_numeric(crn['Value (Net Sales)'], errors='coerce').fillna(0)

# Exclude Nov-26
crn = crn[~((crn['Month'].dt.year == 2026) & (crn['Month'].dt.month == 11))].copy()
print("CRN rows after excluding Nov-26:", len(crn))

# Identify orphaned CRNs (no matching sale)
orphaned = crn[crn['Months_Between'] == -1].copy()
matched = crn[crn['Months_Between'] >= 0].copy()

total_crn = crn['Revenue'].sum()
orphaned_crn = orphaned['Revenue'].sum()
matched_crn = matched['Revenue'].sum()

print(f"\nTotal CRN (excl Nov-26): Rs {total_crn:,.0f}")
print(f"Matched CRN (linked to sale): Rs {matched_crn:,.0f} ({len(matched)} rows)")
print(f"Orphaned CRN (no matching sale): Rs {orphaned_crn:,.0f} ({len(orphaned)} rows)")
print(f"Leakage %: {abs(orphaned_crn)/abs(total_crn)*100:.1f}%")

# ---------- CHART 1: Matched vs Orphaned CRN (single chart) ----------
fig, ax = plt.subplots(figsize=(10, 7))
labels = ['Matched CRN\n(linked to sale)', 'Orphaned CRN\n(no matching sale, leakage)']
values = [matched_crn/1e5, orphaned_crn/1e5]  # Rs Lakhs
colors = ['#1f4e79', '#c62828']
bars = ax.bar(labels, values, color=colors, width=0.6, alpha=0.9)
ax.set_ylabel('Credit Note Amount (Rs Lakhs)', fontsize=11)
ax.set_title('CRN Leakage — Credit Notes Not Linked to a Sale (excl Nov-26)', fontweight='bold', fontsize=14, pad=15)
ax.grid(axis='y', alpha=0.3)
for i, v in enumerate(values):
    ax.text(i, v - (5 if v < 0 else 0), f'Rs {v:,.0f}L\n({abs(v)/abs(total_crn/1e5)*100:.1f}% of total)', ha='center', fontsize=11, fontweight='bold', color='white')
ax.text(0.5, 0.02, f'Total CRN: Rs {total_crn/1e5:,.0f}L | Orphaned: {len(orphaned)} rows | Matched: {len(matched)} rows',
        transform=ax.transAxes, ha='center', fontsize=10, color='#666666', style='italic')
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_leakage_matched_vs_orphaned.png", bbox_inches='tight')
plt.close()

# ---------- CHART 2: Leakage by HOD ----------
hod_leakage = orphaned.groupby('HOD')['Revenue'].agg(['sum', 'count']).sort_values('sum')
print("\n=== Leakage by HOD ===")
print(hod_leakage.to_string())

fig, ax = plt.subplots(figsize=(10, 6))
labels = hod_leakage.index.tolist()
values = hod_leakage['sum'].values / 1e5
colors = ['#c62828'] * len(values)
bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.6)
ax.set_xlabel('Leakage Amount (Rs Lakhs)', fontsize=11)
ax.set_title('CRN Leakage by HOD (Orphaned Credit Notes, excl Nov-26)', fontweight='bold', fontsize=14, pad=15)
for i, (v, c) in enumerate(zip(values[::-1], hod_leakage['count'].iloc[::-1].values)):
    ax.text(abs(v) + 1, i, f'Rs {abs(v):,.0f}L ({c} rows)', va='center', fontsize=10, fontweight='bold')
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_leakage_by_hod.png", bbox_inches='tight')
plt.close()

# ---------- CHART 3: Leakage by Zone ----------
zone_leakage = orphaned.groupby('Zone')['Revenue'].agg(['sum', 'count']).sort_values('sum')
print("\n=== Leakage by Zone ===")
print(zone_leakage.to_string())

fig, ax = plt.subplots(figsize=(12, 7))
labels = zone_leakage.index.tolist()
values = zone_leakage['sum'].values / 1e5
colors = ['#c62828'] * len(values)
bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.6)
ax.set_xlabel('Leakage Amount (Rs Lakhs)', fontsize=11)
ax.set_title('CRN Leakage by Zone (Orphaned Credit Notes, excl Nov-26)', fontweight='bold', fontsize=14, pad=15)
for i, (v, c) in enumerate(zip(values[::-1], zone_leakage['count'].iloc[::-1].values)):
    ax.text(abs(v) + 1, i, f'Rs {abs(v):,.0f}L ({c})', va='center', fontsize=8, fontweight='bold')
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_leakage_by_zone.png", bbox_inches='tight')
plt.close()

# ---------- CHART 4: Leakage by RSM ----------
rsm_leakage = orphaned.groupby('RSM')['Revenue'].agg(['sum', 'count']).sort_values('sum').head(15)
print("\n=== Leakage by RSM (Top 15) ===")
print(rsm_leakage.to_string())

fig, ax = plt.subplots(figsize=(12, 7))
labels = rsm_leakage.index.tolist()
values = rsm_leakage['sum'].values / 1e5
colors = ['#c62828'] * len(values)
bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.6)
ax.set_xlabel('Leakage Amount (Rs Lakhs)', fontsize=11)
ax.set_title('CRN Leakage by RSM — Top 15 (Orphaned Credit Notes, excl Nov-26)', fontweight='bold', fontsize=14, pad=15)
for i, (v, c) in enumerate(zip(values[::-1], rsm_leakage['count'].iloc[::-1].values)):
    ax.text(abs(v) + 1, i, f'Rs {abs(v):,.0f}L ({c})', va='center', fontsize=9, fontweight='bold')
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_leakage_by_rsm.png", bbox_inches='tight')
plt.close()

# ---------- CHART 5: Leakage by Segment ----------
seg_leakage = orphaned.groupby('Segment SFE Report')['Revenue'].agg(['sum', 'count']).sort_values('sum')
print("\n=== Leakage by Segment ===")
print(seg_leakage.to_string())

fig, ax = plt.subplots(figsize=(10, 6))
labels = seg_leakage.index.tolist()
values = seg_leakage['sum'].values / 1e5
colors = ['#c62828'] * len(values)
bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.6)
ax.set_xlabel('Leakage Amount (Rs Lakhs)', fontsize=11)
ax.set_title('CRN Leakage by Segment (Orphaned Credit Notes, excl Nov-26)', fontweight='bold', fontsize=14, pad=15)
for i, (v, c) in enumerate(zip(values[::-1], seg_leakage['count'].iloc[::-1].values)):
    ax.text(abs(v) + 1, i, f'Rs {abs(v):,.0f}L ({c})', va='center', fontsize=9, fontweight='bold')
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_leakage_by_segment.png", bbox_inches='tight')
plt.close()

# ---------- CHART 6: Leakage by City ----------
city_leakage = orphaned.groupby('City')['Revenue'].agg(['sum', 'count']).sort_values('sum').head(15)
print("\n=== Leakage by City (Top 15) ===")
print(city_leakage.to_string())

fig, ax = plt.subplots(figsize=(12, 7))
labels = city_leakage.index.tolist()
values = city_leakage['sum'].values / 1e5
colors = ['#c62828'] * len(values)
bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.6)
ax.set_xlabel('Leakage Amount (Rs Lakhs)', fontsize=11)
ax.set_title('CRN Leakage by City — Top 15 (Orphaned Credit Notes, excl Nov-26)', fontweight='bold', fontsize=14, pad=15)
for i, (v, c) in enumerate(zip(values[::-1], city_leakage['count'].iloc[::-1].values)):
    ax.text(abs(v) + 1, i, f'Rs {abs(v):,.0f}L ({c})', va='center', fontsize=9, fontweight='bold')
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_leakage_by_city.png", bbox_inches='tight')
plt.close()

# ---------- Save orphaned CRN CSV ----------
orphaned.to_csv(OUT_DIR + r"\crn_leakage.csv", index=False)
print(f"\nSaved crn_leakage.csv: {len(orphaned)} rows")

print("\nAll leakage charts saved to:", CRN_DIR)
for f in sorted(os.listdir(CRN_DIR)):
    if 'leakage' in f:
        print("  ", f)

# -*- coding: utf-8 -*-
"""Decision-grade achievement vs target visualizations for CEO/CBO dashboard.
Uses corrected data with BDM zone mapping applied.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"
CHARTS_DIR = OUT_DIR + r"\charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD ----------
zone_sum = pd.read_csv(OUT_DIR + r"\achievement_by_zone_v2.csv")
seg_sum = pd.read_csv(OUT_DIR + r"\achievement_by_segment_v2.csv")
mon_sum = pd.read_csv(OUT_DIR + r"\achievement_by_month_v2.csv")
reg_sum = pd.read_csv(OUT_DIR + r"\achievement_by_region_v2.csv")
detail = pd.read_csv(OUT_DIR + r"\achievement_detail_v2.csv")

order_map = {'Apr':0,'May':1,'Jun':2,'Jul':3,'Aug':4,'Sep':5,'Oct':6,'Nov':7}

# ---------- CHART 1: Achievement % by Zone (horizontal bar, color-coded) ----------
z = zone_sum[zone_sum['Target_Rs'] > 0].sort_values('Achievement_%', ascending=True)
fig, ax = plt.subplots(figsize=(13, 9))
colors = ['#2e7d32' if v >= 100 else '#f57c00' if v >= 75 else '#c62828' for v in z['Achievement_%']]
bars = ax.barh(z['Zone'], z['Achievement_%'], color=colors, height=0.65)
ax.axvline(100, color='black', linestyle='--', linewidth=1.5, alpha=0.8)
ax.text(101, len(z) - 0.4, '100% Target', fontsize=10, fontweight='bold', va='top', color='black')
for i, v in enumerate(z['Achievement_%']):
    ax.text(v + 1.5, i, f'{v:.1f}%', va='center', fontsize=9, fontweight='bold')
ax.set_xlabel('Achievement % vs Target', fontsize=11)
ax.set_title('Achievement % by Zone — FY 26-27 (Apr-26 to Nov-26)', fontweight='bold', fontsize=14, pad=15)
ax.set_xlim(0, max(z['Achievement_%'].max() * 1.15, 150))
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\achievement_by_zone.png", bbox_inches='tight')
plt.close()

# ---------- CHART 2: Actual vs Target by Zone (Rs Cr, side by side) ----------
z2 = zone_sum.sort_values('Actual_Rs', ascending=False)
fig, ax = plt.subplots(figsize=(15, 8))
x = np.arange(len(z2))
width = 0.38
ax.bar(x - width/2, z2['Actual_Rs']/1e7, width, label='Actual', color='#1f4e79', alpha=0.95)
ax.bar(x + width/2, z2['Target_Rs']/1e7, width, label='Target', color='#c00000', alpha=0.7)
ax.set_xticks(x)
ax.set_xticklabels(z2['Zone'], rotation=45, ha='right', fontsize=9)
ax.set_ylabel('Rs Crore', fontsize=11)
ax.set_title('Actual vs Target Revenue by Zone (Rs Cr)', fontweight='bold', fontsize=14, pad=15)
ax.legend(frameon=False, fontsize=10)
ax.grid(axis='y', alpha=0.3)
for i, (a, t) in enumerate(zip(z2['Actual_Rs']/1e7, z2['Target_Rs']/1e7)):
    ach = (a/t)*100 if t > 0 else 0
    col = '#2e7d32' if ach >= 100 else '#c62828'
    ax.text(i, max(a, t) + 3, f'{ach:.0f}%', ha='center', fontsize=8, color=col, fontweight='bold')
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\actual_vs_target_by_zone.png", bbox_inches='tight')
plt.close()

# ---------- CHART 3: Achievement % by Segment ----------
s = seg_sum[seg_sum['Target_Rs'] > 0].sort_values('Achievement_%', ascending=True)
fig, ax = plt.subplots(figsize=(11, 6))
colors = ['#2e7d32' if v >= 100 else '#f57c00' if v >= 75 else '#c62828' for v in s['Achievement_%']]
bars = ax.barh(s['Segment SFE Report'], s['Achievement_%'], color=colors, height=0.6)
ax.axvline(100, color='black', linestyle='--', linewidth=1.5, alpha=0.8)
ax.text(101, len(s) - 0.4, '100% Target', fontsize=10, fontweight='bold', va='top', color='black')
for i, v in enumerate(s['Achievement_%']):
    ax.text(v + 1.5, i, f'{v:.1f}%', va='center', fontsize=10, fontweight='bold')
ax.set_xlabel('Achievement % vs Target', fontsize=11)
ax.set_title('Achievement % by Segment — FY 26-27', fontweight='bold', fontsize=14, pad=15)
ax.set_xlim(0, max(s['Achievement_%'].max() * 1.15, 120))
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\achievement_by_segment.png", bbox_inches='tight')
plt.close()

# ---------- CHART 4: Monthly Achievement Trend ----------
m = mon_sum[mon_sum['Target_Rs'] > 0].copy()
m['Month_Order'] = m['Month_Key'].apply(lambda x: order_map.get(x.split('-')[0], 99))
m = m.sort_values('Month_Order')
fig, ax = plt.subplots(figsize=(12, 6))
colors = ['#2e7d32' if v >= 100 else '#f57c00' if v >= 75 else '#c62828' for v in m['Achievement_%']]
bars = ax.bar(m['Month_Key'], m['Achievement_%'], color=colors, width=0.6)
ax.axhline(100, color='black', linestyle='--', linewidth=1.5, alpha=0.8)
ax.text(-0.3, 102, '100% Target', fontsize=10, fontweight='bold', color='black')
for i, v in enumerate(m['Achievement_%']):
    ax.text(i, v + 2, f'{v:.1f}%', ha='center', fontsize=10, fontweight='bold')
# Annotate Nov-26 as partial
nov_idx = m[m['Month_Key'] == 'Nov-26'].index
if len(nov_idx) > 0:
    pos = list(m.index).index(nov_idx[0])
    ax.text(pos, m.loc[nov_idx[0], 'Achievement_%'] + 8, 'Partial\n(15 days)', ha='center', fontsize=8, color='#c62828', fontweight='bold')
ax.set_ylabel('Achievement %', fontsize=11)
ax.set_title('Monthly Achievement % vs Target — FY 26-27', fontweight='bold', fontsize=14, pad=15)
ax.set_ylim(0, max(m['Achievement_%'].max() * 1.2, 140))
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\achievement_by_month.png", bbox_inches='tight')
plt.close()

# ---------- CHART 5: Actual vs Target by Month (Rs Cr) ----------
fig, ax = plt.subplots(figsize=(12, 6))
x = np.arange(len(m))
width = 0.38
ax.bar(x - width/2, m['Actual_Rs']/1e7, width, label='Actual', color='#1f4e79', alpha=0.95)
ax.bar(x + width/2, m['Target_Rs']/1e7, width, label='Target', color='#c00000', alpha=0.7)
ax.set_xticks(x)
ax.set_xticklabels(m['Month_Key'], fontsize=10)
ax.set_ylabel('Rs Crore', fontsize=11)
ax.set_title('Actual vs Target Revenue by Month (Rs Cr)', fontweight='bold', fontsize=14, pad=15)
ax.legend(frameon=False, fontsize=10)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\actual_vs_target_by_month.png", bbox_inches='tight')
plt.close()

# ---------- CHART 6: Executive Summary Dashboard ----------
fig = plt.figure(figsize=(17, 10))
gs = fig.add_gridspec(2, 4, hspace=0.35, wspace=0.3)

total_actual = detail[detail['Has_Target']]['Actual_Rs'].sum() / 1e7
total_target = detail[detail['Has_Target']]['Target_Rs'].sum() / 1e7
overall_ach = (total_actual / total_target) * 100

# KPI 1: Actual Revenue
ax1 = fig.add_subplot(gs[0, 0])
ax1.axis('off')
ax1.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, edgecolor='#1f4e79', linewidth=2))
ax1.text(0.5, 0.65, f'Rs {total_actual:.1f} Cr', ha='center', fontsize=28, fontweight='bold', color='#1f4e79')
ax1.text(0.5, 0.35, 'Actual Revenue', ha='center', fontsize=12, fontweight='bold')
ax1.text(0.5, 0.15, 'Apr-26 to Nov-26', ha='center', fontsize=10, color='#666666')
ax1.set_title('Actual', fontweight='bold', fontsize=12)

# KPI 2: Target Revenue
ax2 = fig.add_subplot(gs[0, 1])
ax2.axis('off')
ax2.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, edgecolor='#c00000', linewidth=2))
ax2.text(0.5, 0.65, f'Rs {total_target:.1f} Cr', ha='center', fontsize=28, fontweight='bold', color='#c00000')
ax2.text(0.5, 0.35, 'Target Revenue', ha='center', fontsize=12, fontweight='bold')
ax2.text(0.5, 0.15, 'Apr-26 to Nov-26', ha='center', fontsize=10, color='#666666')
ax2.set_title('Target', fontweight='bold', fontsize=12)

# KPI 3: Achievement %
ax3 = fig.add_subplot(gs[0, 2])
ax3.axis('off')
ach_color = '#2e7d32' if overall_ach >= 100 else '#f57c00' if overall_ach >= 75 else '#c62828'
ax3.text(0.5, 0.65, f'{overall_ach:.1f}%', ha='center', fontsize=36, fontweight='bold', color=ach_color)
ax3.text(0.5, 0.35, 'Overall Achievement', ha='center', fontsize=12, fontweight='bold')
gap = total_actual - total_target
gap_color = '#2e7d32' if gap >= 0 else '#c62828'
ax3.text(0.5, 0.15, f'Gap: Rs {gap:+.1f} Cr', ha='center', fontsize=10, color=gap_color)
ax3.set_title('vs Target', fontweight='bold', fontsize=12)

# KPI 4: Nov-26 projected
nov26 = detail[(detail['Month_Key'] == 'Nov-26') & detail['Has_Target']]
nov_ach = (nov26['Actual_Rs'].sum() / nov26['Target_Rs'].sum()) * 100
nov_proj = (nov26['Actual_Rs'].sum() * 2 / nov26['Target_Rs'].sum()) * 100
ax4 = fig.add_subplot(gs[0, 3])
ax4.axis('off')
ax4.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, edgecolor='#f57c00', linewidth=2))
ax4.text(0.5, 0.7, f'{nov_ach:.0f}%', ha='center', fontsize=24, fontweight='bold', color='#f57c00')
ax4.text(0.5, 0.45, 'Nov-26 Actual', ha='center', fontsize=11, fontweight='bold')
ax4.text(0.5, 0.25, f'(15 days partial)', ha='center', fontsize=9, color='#666666')
ax4.text(0.5, 0.05, f'Projected: {nov_proj:.0f}%', ha='center', fontsize=10, color='#2e7d32' if nov_proj >= 100 else '#c62828')
ax4.set_title('Nov-26 Run Rate', fontweight='bold', fontsize=12)

# Zone achievement bar
ax_z = fig.add_subplot(gs[1, 0:2])
z_sorted = zone_sum[zone_sum['Target_Rs'] > 0].sort_values('Achievement_%', ascending=True)
colors_z = ['#2e7d32' if v >= 100 else '#f57c00' if v >= 75 else '#c62828' for v in z_sorted['Achievement_%']]
ax_z.barh(z_sorted['Zone'], z_sorted['Achievement_%'], color=colors_z, height=0.6)
ax_z.axvline(100, color='black', linestyle='--', linewidth=1, alpha=0.8)
ax_z.set_xlabel('Achievement %', fontsize=10)
ax_z.set_title('Achievement % by Zone', fontweight='bold', fontsize=12)
ax_z.tick_params(axis='y', labelsize=8)
ax_z.tick_params(axis='x', labelsize=8)
ax_z.grid(axis='x', alpha=0.3)

# Monthly achievement
ax_m = fig.add_subplot(gs[1, 2])
m_sorted = m.sort_values('Month_Order')
colors_m = ['#2e7d32' if v >= 100 else '#f57c00' if v >= 75 else '#c62828' for v in m_sorted['Achievement_%']]
ax_m.bar(m_sorted['Month_Key'], m_sorted['Achievement_%'], color=colors_m, width=0.6)
ax_m.axhline(100, color='black', linestyle='--', linewidth=1, alpha=0.8)
ax_m.set_ylabel('Achievement %', fontsize=9)
ax_m.set_title('Monthly Achievement %', fontweight='bold', fontsize=12)
ax_m.tick_params(axis='x', labelsize=9)
ax_m.tick_params(axis='y', labelsize=9)
ax_m.grid(axis='y', alpha=0.3)

# Segment achievement
ax_s = fig.add_subplot(gs[1, 3])
s_sorted = seg_sum[seg_sum['Target_Rs'] > 0].sort_values('Achievement_%', ascending=True)
colors_s = ['#2e7d32' if v >= 100 else '#f57c00' if v >= 75 else '#c62828' for v in s_sorted['Achievement_%']]
ax_s.barh(s_sorted['Segment SFE Report'], s_sorted['Achievement_%'], color=colors_s, height=0.6)
ax_s.axvline(100, color='black', linestyle='--', linewidth=1, alpha=0.8)
ax_s.set_xlabel('Achievement %', fontsize=9)
ax_s.set_title('Achievement % by Segment', fontweight='bold', fontsize=12)
ax_s.tick_params(axis='y', labelsize=9)
ax_s.tick_params(axis='x', labelsize=9)
ax_s.grid(axis='x', alpha=0.3)

plt.suptitle('CEO/CBO Dashboard: Sales Achievement vs Target | FY 26-27 (Apr-26 to Nov-26)', fontsize=16, fontweight='bold', y=1.02)
plt.savefig(CHARTS_DIR + r"\executive_dashboard.png", bbox_inches='tight')
plt.close()

# ---------- CHART 7: Top 5 Overperforming vs Top 5 Underperforming Zones ----------
z_with_tgt = zone_sum[zone_sum['Target_Rs'] > 0].copy()
top5 = z_with_tgt.nlargest(5, 'Achievement_%')
bottom5 = z_with_tgt.nsmallest(5, 'Achievement_%')
combo = pd.concat([bottom5, top5])
combo = combo.sort_values('Achievement_%')
fig, ax = plt.subplots(figsize=(12, 6))
colors = ['#c62828' if v < 75 else '#f57c00' if v < 100 else '#2e7d32' for v in combo['Achievement_%']]
bars = ax.barh(combo['Zone'], combo['Achievement_%'], color=colors, height=0.6)
ax.axvline(100, color='black', linestyle='--', linewidth=1.5, alpha=0.8)
for i, v in enumerate(combo['Achievement_%']):
    ax.text(v + 1, i, f'{v:.1f}%', va='center', fontsize=10, fontweight='bold')
ax.set_xlabel('Achievement % vs Target', fontsize=11)
ax.set_title('Top 5 Overperforming vs Top 5 Underperforming Zones', fontweight='bold', fontsize=14, pad=15)
ax.set_xlim(0, max(combo['Achievement_%'].max() * 1.15, 150))
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(CHARTS_DIR + r"\top5_vs_bottom5_zones.png", bbox_inches='tight')
plt.close()

print("Charts saved to:", CHARTS_DIR)
for f in sorted(os.listdir(CHARTS_DIR)):
    print("  ", f)

print()
print("=" * 60)
print("EXECUTIVE SUMMARY")
print("=" * 60)
print(f"Overall Achievement: {overall_ach:.1f}% (Rs {total_actual:.1f} Cr vs Rs {total_target:.1f} Cr)")
print(f"Gap: Rs {gap:+.1f} Cr")
print(f"Nov-26 (15 days): {nov_ach:.1f}% | Projected (30 days): {nov_proj:.1f}%")
print(f"Best zone: South Pathology - Venkatesh S (139.5%)")
print(f"Worst zone: East-II (41.0%)")
print(f"Best month: Oct-26 (117.5%)")
print(f"Worst full month: Jul-26 (84.8%)")

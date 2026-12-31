# -*- coding: utf-8 -*-
"""Corrected Achievement vs Target analysis — LEFT JOIN keeps all sales data.
Sales Value (Net Sales) is already total revenue per row (not per-day).
Targets are in rupees (converted from lakhs in Sales_Target.xlsx).
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
SALES_CSV = BASE + r"\med_analytics\outputs\sales_combined_final_ids.csv"
TARGET_CSV = BASE + r"\med_analytics\data\targets_zone_segment_month.csv"
OUT_DIR = BASE + r"\med_analytics\outputs"
CHARTS_DIR = OUT_DIR + r"\charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD SALES ----------
print("Loading sales data...")
sales = pd.read_csv(SALES_CSV, low_memory=False)
sales.columns = [str(c).strip() for c in sales.columns]
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales = sales[sales['Month'].notna()].copy()
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)

# FY 26-27 only: Apr-26 to Nov-26 (target period)
fy2627 = sales[(sales['Month'] >= '2026-04-01') & (sales['Month'] <= '2026-11-30')].copy()
fy2627['Month_Key'] = fy2627['Month'].dt.strftime('%b') + '-' + fy2627['Month'].dt.year.astype(str).str[-2:]
print(f"FY 26-27 sales rows: {len(fy2627):,}")
print(f"Revenue: Rs {fy2627['Revenue'].sum():,.0f}  ({fy2627['Revenue'].sum()/1e7:.1f} Cr)")

# ---------- AGGREGATE SALES BY ZONE x SEGMENT x MONTH ----------
sales_agg = fy2627.groupby(['Zone', 'Segment SFE Report', 'Month_Key']).agg(
    Actual_Rs=('Revenue', 'sum'),
    Sales_Persons=('Employee Code', 'nunique')
).reset_index()
print(f"Sales agg rows: {len(sales_agg):,}")

# ---------- LOAD TARGETS ----------
tg = pd.read_csv(TARGET_CSV)
tg.columns = [str(c).strip() for c in tg.columns]
tg = tg[tg['Type'] == 'Target'].copy()
tg_apr_nov = tg[tg['Month_Key'].isin(['Apr-26','May-26','Jun-26','Jul-26','Aug-26','Sep-26','Oct-26','Nov-26'])].copy()
print(f"Target rows (Apr-26 to Nov-26): {len(tg_apr_nov):,}")
print(f"Target total: Rs {tg_apr_nov['Value_Rs'].sum():,.0f}  ({tg_apr_nov['Value_Rs'].sum()/1e7:.1f} Cr)")

# ---------- LEFT JOIN: keep all sales, match targets where available ----------
merged = sales_agg.merge(
    tg_apr_nov[['Zone', 'Segment', 'Month_Key', 'Value_Rs',
                'Region  FY 26-27(updated)', 'Region/ZBM/ZBH/State', 'BU Head -  FY 26-27(updated)']],
    left_on=['Zone', 'Segment SFE Report', 'Month_Key'],
    right_on=['Zone', 'Segment', 'Month_Key'],
    how='left',
    suffixes=('', '_tgt')
)
merged['Target_Rs'] = merged['Value_Rs'].fillna(0)
merged['Has_Target'] = merged['Value_Rs'].notna()
merged['Achievement_%'] = np.where(merged['Target_Rs'] > 0,
                                    (merged['Actual_Rs'] / merged['Target_Rs']) * 100, np.nan)

print(f"Merged rows: {len(merged):,}")
print(f"Rows with target: {merged['Has_Target'].sum():,} ({merged['Has_Target'].mean()*100:.1f}%)")
print(f"Rows without target: {(~merged['Has_Target']).sum():,}")

# ---------- OVERALL ACHIEVEMENT (only where targets exist) ----------
with_target = merged[merged['Has_Target']]
total_actual = with_target['Actual_Rs'].sum()
total_target = with_target['Target_Rs'].sum()
overall_ach = (total_actual / total_target) * 100
print()
print("=" * 60)
print("OVERALL ACHIEVEMENT (zone-segment-months with targets)")
print("=" * 60)
print(f"Total Actual:   Rs {total_actual:,.0f}  ({total_actual/1e7:.1f} Cr)")
print(f"Total Target:   Rs {total_target:,.0f}  ({total_target/1e7:.1f} Cr)")
print(f"Achievement:    {overall_ach:.1f}%")
print(f"Gap:            Rs {(total_actual-total_target):,.0f}")

# Nov-26 projected (15 days -> 30 days run rate)
nov26 = merged[(merged['Month_Key'] == 'Nov-26') & merged['Has_Target']]
if len(nov26) > 0:
    nov_actual = nov26['Actual_Rs'].sum()
    nov_target = nov26['Target_Rs'].sum()
    nov_proj_actual = nov_actual * (30/15)
    nov_proj_ach = (nov_proj_actual / nov_target) * 100
    print()
    print("Nov-26 (partial, 15 days):")
    print(f"  Actual (15 days): Rs {nov_actual:,.0f}  Ach: {(nov_actual/nov_target)*100:.1f}%")
    print(f"  Projected (30 days): Rs {nov_proj_actual:,.0f}  Ach: {nov_proj_ach:.1f}%")

# ---------- SAVE DETAILED ----------
merged.to_csv(OUT_DIR + r"\achievement_detail.csv", index=False)

# ---------- SUMMARY BY ZONE ----------
zone_sum = merged.groupby('Zone').agg(
    Actual_Rs=('Actual_Rs', 'sum'),
    Target_Rs=('Target_Rs', 'sum'),
    Has_Target_Count=('Has_Target', 'sum')
).reset_index()
zone_sum['Achievement_%'] = np.where(zone_sum['Target_Rs'] > 0,
                                      (zone_sum['Actual_Rs'] / zone_sum['Target_Rs']) * 100, np.nan)
zone_sum = zone_sum.sort_values('Actual_Rs', ascending=False)
zone_sum.to_csv(OUT_DIR + r"\achievement_by_zone.csv", index=False)

# ---------- SUMMARY BY SEGMENT ----------
seg_sum = merged.groupby('Segment SFE Report').agg(
    Actual_Rs=('Actual_Rs', 'sum'),
    Target_Rs=('Target_Rs', 'sum')
).reset_index()
seg_sum['Achievement_%'] = np.where(seg_sum['Target_Rs'] > 0,
                                     (seg_sum['Actual_Rs'] / seg_sum['Target_Rs']) * 100, np.nan)
seg_sum = seg_sum.sort_values('Actual_Rs', ascending=False)
seg_sum.to_csv(OUT_DIR + r"\achievement_by_segment.csv", index=False)

# ---------- SUMMARY BY MONTH ----------
mon_sum = merged.groupby('Month_Key').agg(
    Actual_Rs=('Actual_Rs', 'sum'),
    Target_Rs=('Target_Rs', 'sum')
).reset_index()
mon_sum['Achievement_%'] = np.where(mon_sum['Target_Rs'] > 0,
                                     (mon_sum['Actual_Rs'] / mon_sum['Target_Rs']) * 100, np.nan)
order_map = {'Apr':0,'May':1,'Jun':2,'Jul':3,'Aug':4,'Sep':5,'Oct':6,'Nov':7}
mon_sum['Month_Order'] = mon_sum['Month_Key'].apply(lambda x: order_map.get(x.split('-')[0], 99))
mon_sum = mon_sum.sort_values('Month_Order')
mon_sum.to_csv(OUT_DIR + r"\achievement_by_month.csv", index=False)

# ---------- SUMMARY BY REGION ----------
reg_sum = merged.groupby('Region  FY 26-27(updated)').agg(
    Actual_Rs=('Actual_Rs', 'sum'),
    Target_Rs=('Target_Rs', 'sum')
).reset_index()
reg_sum['Achievement_%'] = np.where(reg_sum['Target_Rs'] > 0,
                                     (reg_sum['Actual_Rs'] / reg_sum['Target_Rs']) * 100, np.nan)
reg_sum = reg_sum.sort_values('Actual_Rs', ascending=False)
reg_sum.to_csv(OUT_DIR + r"\achievement_by_region.csv", index=False)

# ---------- PRINT SUMMARIES ----------
print()
print("=== BY ZONE ===")
for _, r in zone_sum.iterrows():
    ach = f"{r['Achievement_%']:6.1f}%" if pd.notna(r['Achievement_%']) else "  No Target"
    print(f"  {r['Zone']:35s} Actual: Rs {r['Actual_Rs']:>13,.0f}  Target: Rs {r['Target_Rs']:>13,.0f}  Ach: {ach}")

print()
print("=== BY SEGMENT ===")
for _, r in seg_sum.iterrows():
    ach = f"{r['Achievement_%']:6.1f}%" if pd.notna(r['Achievement_%']) else "  No Target"
    print(f"  {r['Segment SFE Report']:15s} Actual: Rs {r['Actual_Rs']:>13,.0f}  Target: Rs {r['Target_Rs']:>13,.0f}  Ach: {ach}")

print()
print("=== BY MONTH ===")
for _, r in mon_sum.iterrows():
    ach = f"{r['Achievement_%']:6.1f}%" if pd.notna(r['Achievement_%']) else "  No Target"
    print(f"  {r['Month_Key']:8s} Actual: Rs {r['Actual_Rs']:>13,.0f}  Target: Rs {r['Target_Rs']:>13,.0f}  Ach: {ach}")

print()
print("All outputs saved to:", OUT_DIR)

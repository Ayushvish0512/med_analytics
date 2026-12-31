# -*- coding: utf-8 -*-
"""Step 1: Map unmapped BDM employees to zones using BDM master file.
Then redo achievement analysis with complete mapping.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
SALES_CSV = BASE + r"\med_analytics\outputs\sales_combined_final_ids.csv"
BDM_FILE = BASE + r"\med_analytics\data\BDM_Sales_Targets_FY26-27.xlsx"
TARGET_CSV = BASE + r"\med_analytics\data\targets_zone_segment_month.csv"
OUT_DIR = BASE + r"\med_analytics\outputs"
CHARTS_DIR = OUT_DIR + r"\charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD BDM MASTER ----------
print("Loading BDM master file...")
bdm = pd.read_excel(BDM_FILE, header=None)
# Row 3 (index 3) has column names; data starts from row 4
bdm.columns = bdm.iloc[3].tolist()
bdm = bdm.iloc[4:].reset_index(drop=True)
bdm.columns = [str(c).strip() for c in bdm.columns]
print("BDM columns count:", len(bdm.columns))
print("BDM shape:", bdm.shape)

# Clean: remove rows where Employee Code is NaN
bdm = bdm[bdm['Employee Code'].notna()].copy()
bdm['Employee Code'] = bdm['Employee Code'].astype(str).str.strip()
print("BDM rows after cleaning:", len(bdm))

# Create mapping: Employee Code -> Zone, Region, State, RSM, ZBM, HOD
bdm_map = bdm[['Employee Code', 'Zone', 'Region', 'State', 'RSM', 'ZBM', 'HOD']].drop_duplicates(subset=['Employee Code'])
print("Unique BDM employees:", len(bdm_map))

# ---------- LOAD SALES ----------
print("\nLoading sales data...")
sales = pd.read_csv(SALES_CSV, low_memory=False)
sales.columns = [str(c).strip() for c in sales.columns]
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales = sales[sales['Month'].notna()].copy()
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)
sales['Employee Code'] = sales['Employee Code'].astype(str).str.strip()

fy2627 = sales[(sales['Month'] >= '2026-04-01') & (sales['Month'] <= '2026-11-30')].copy()
print("FY 26-27 rows:", len(fy2627))
print("FY 26-27 revenue: Rs {:,.0f}".format(fy2627['Revenue'].sum()))

# ---------- APPLY BDM MAPPING TO UNMAPPED ROWS ----------
unmapped_mask = fy2627['Zone'].isna()
print("\nUnmapped rows:", unmapped_mask.sum())

# Map Employee Code to zone info
fy2627 = fy2627.merge(
    bdm_map,
    on='Employee Code',
    how='left',
    suffixes=('', '_bdm')
)

# For rows where Zone was already mapped, keep original; for unmapped, use BDM mapping
for col in ['Zone', 'Region', 'State', 'RSM', 'ZBM', 'HOD']:
    fy2627[col] = fy2627[col].fillna(fy2627[col + '_bdm'])
    fy2627 = fy2627.drop(columns=[col + '_bdm'])

still_unmapped = fy2627['Zone'].isna()
print("Still unmapped after BDM merge:", still_unmapped.sum())
print("Revenue still unmapped: Rs {:,.0f}".format(fy2627.loc[still_unmapped, 'Revenue'].sum()))

# Try city-based mapping for remaining unmapped
mapped_for_city = fy2627[fy2627['Zone'].notna()].dropna(subset=['City', 'Zone'])
city_zone_map = mapped_for_city.groupby('City')['Zone'].agg(lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0])
city_still_unmapped = fy2627[still_unmapped & fy2627['City'].notna()].copy()
city_still_unmapped['Zone_from_city'] = city_still_unmapped['City'].map(city_zone_map)
city_mapped_count = city_still_unmapped['Zone_from_city'].notna().sum()
print("Additional rows mapped via city:", city_mapped_count)

# Apply city mapping
fy2627.loc[still_unmapped, 'Zone'] = fy2627.loc[still_unmapped, 'Zone'].fillna(city_still_unmapped['Zone_from_city'])

still_unmapped2 = fy2627['Zone'].isna()
print("Still unmapped after city fallback:", still_unmapped2.sum())
print("Revenue still unmapped: Rs {:,.0f}".format(fy2627.loc[still_unmapped2, 'Revenue'].sum()))

# ---------- SAVE FULLY MAPPED FILE ----------
fy2627.to_csv(OUT_DIR + r"\sales_fy2627_mapped.csv", index=False)
print("\nSaved: sales_fy2627_mapped.csv")

# ---------- AGGREGATE AND JOIN WITH TARGETS ----------
fy2627['Month_Key'] = fy2627['Month'].dt.strftime('%b') + '-' + fy2627['Month'].dt.year.astype(str).str[-2:]

sales_agg = fy2627.groupby(['Zone', 'Segment SFE Report', 'Month_Key']).agg(
    Actual_Rs=('Revenue', 'sum')
).reset_index()
print("\nSales agg rows:", len(sales_agg))
print("Sales agg total: Rs {:,.0f}".format(sales_agg['Actual_Rs'].sum()))

tg = pd.read_csv(TARGET_CSV)
tg.columns = [str(c).strip() for c in tg.columns]
tg = tg[tg['Type'] == 'Target'].copy()
tg_apr_nov = tg[tg['Month_Key'].isin(['Apr-26','May-26','Jun-26','Jul-26','Aug-26','Sep-26','Oct-26','Nov-26'])].copy()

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

print("Merged rows:", len(merged))
print("Rows with target:", merged['Has_Target'].sum())
print("Rows without target:", (~merged['Has_Target']).sum())
print("Revenue without target: Rs {:,.0f}".format(merged.loc[~merged['Has_Target'], 'Actual_Rs'].sum()))

# ---------- OVERALL ACHIEVEMENT ----------
with_target = merged[merged['Has_Target']]
total_actual = with_target['Actual_Rs'].sum()
total_target = with_target['Target_Rs'].sum()
overall_ach = (total_actual / total_target) * 100

print()
print("=" * 60)
print("OVERALL ACHIEVEMENT (after BDM zone mapping)")
print("=" * 60)
print(f"Total Actual:   Rs {total_actual:,.0f}  ({total_actual/1e7:.1f} Cr)")
print(f"Total Target:   Rs {total_target:,.0f}  ({total_target/1e7:.1f} Cr)")
print(f"Achievement:    {overall_ach:.1f}%")
print(f"Gap:            Rs {(total_actual-total_target):,.0f}")

# Nov-26 projected
nov26 = merged[(merged['Month_Key'] == 'Nov-26') & merged['Has_Target']]
if len(nov26) > 0:
    nov_actual = nov26['Actual_Rs'].sum()
    nov_target = nov26['Target_Rs'].sum()
    nov_proj = nov_actual * (30/15)
    print(f"\nNov-26 (15 days): Rs {nov_actual:,.0f} ({(nov_actual/nov_target)*100:.1f}%)")
    print(f"Nov-26 (30-day proj): Rs {nov_proj:,.0f} ({(nov_proj/nov_target)*100:.1f}%)")

merged.to_csv(OUT_DIR + r"\achievement_detail_v2.csv", index=False)

# ---------- SUMMARIES ----------
zone_sum = merged.groupby('Zone').agg(
    Actual_Rs=('Actual_Rs', 'sum'),
    Target_Rs=('Target_Rs', 'sum')
).reset_index()
zone_sum['Achievement_%'] = np.where(zone_sum['Target_Rs'] > 0,
                                      (zone_sum['Actual_Rs'] / zone_sum['Target_Rs']) * 100, np.nan)
zone_sum = zone_sum.sort_values('Actual_Rs', ascending=False)
zone_sum.to_csv(OUT_DIR + r"\achievement_by_zone_v2.csv", index=False)

seg_sum = merged.groupby('Segment SFE Report').agg(
    Actual_Rs=('Actual_Rs', 'sum'),
    Target_Rs=('Target_Rs', 'sum')
).reset_index()
seg_sum['Achievement_%'] = np.where(seg_sum['Target_Rs'] > 0,
                                     (seg_sum['Actual_Rs'] / seg_sum['Target_Rs']) * 100, np.nan)
seg_sum = seg_sum.sort_values('Actual_Rs', ascending=False)
seg_sum.to_csv(OUT_DIR + r"\achievement_by_segment_v2.csv", index=False)

order_map = {'Apr':0,'May':1,'Jun':2,'Jul':3,'Aug':4,'Sep':5,'Oct':6,'Nov':7}
mon_sum = merged.groupby('Month_Key').agg(
    Actual_Rs=('Actual_Rs', 'sum'),
    Target_Rs=('Target_Rs', 'sum')
).reset_index()
mon_sum['Achievement_%'] = np.where(mon_sum['Target_Rs'] > 0,
                                     (mon_sum['Actual_Rs'] / mon_sum['Target_Rs']) * 100, np.nan)
mon_sum['Month_Order'] = mon_sum['Month_Key'].apply(lambda x: order_map.get(x.split('-')[0], 99))
mon_sum = mon_sum.sort_values('Month_Order')
mon_sum.to_csv(OUT_DIR + r"\achievement_by_month_v2.csv", index=False)

reg_sum = merged.groupby('Region  FY 26-27(updated)').agg(
    Actual_Rs=('Actual_Rs', 'sum'),
    Target_Rs=('Target_Rs', 'sum')
).reset_index()
reg_sum['Achievement_%'] = np.where(reg_sum['Target_Rs'] > 0,
                                     (reg_sum['Actual_Rs'] / reg_sum['Target_Rs']) * 100, np.nan)
reg_sum = reg_sum.sort_values('Actual_Rs', ascending=False)
reg_sum.to_csv(OUT_DIR + r"\achievement_by_region_v2.csv", index=False)

print()
print("=== BY ZONE ===")
for _, r in zone_sum.iterrows():
    ach = f"{r['Achievement_%']:6.1f}%" if pd.notna(r['Achievement_%']) else "  No Target"
    print(f"  {r['Zone']:35s} Actual: Rs {r['Actual_Rs']:>14,.0f}  Target: Rs {r['Target_Rs']:>14,.0f}  Ach: {ach}")

print()
print("=== BY SEGMENT ===")
for _, r in seg_sum.iterrows():
    ach = f"{r['Achievement_%']:6.1f}%" if pd.notna(r['Achievement_%']) else "  No Target"
    print(f"  {r['Segment SFE Report']:15s} Actual: Rs {r['Actual_Rs']:>14,.0f}  Target: Rs {r['Target_Rs']:>14,.0f}  Ach: {ach}")

print()
print("=== BY MONTH ===")
for _, r in mon_sum.iterrows():
    ach = f"{r['Achievement_%']:6.1f}%" if pd.notna(r['Achievement_%']) else "  No Target"
    print(f"  {r['Month_Key']:8s} Actual: Rs {r['Actual_Rs']:>14,.0f}  Target: Rs {r['Target_Rs']:>14,.0f}  Ach: {ach}")

print("\nAll outputs saved to:", OUT_DIR)

"""
STEP 5: Build final report - fix region targets via zone->region map, generate markdown report.
"""
import pandas as pd, os, numpy as np

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
DATA = REPO + r"\data"
OUT = REPO + r"\outputs"
os.makedirs(OUT, exist_ok=True)

print("=" * 70)
print("STEP 5: Final report generation")
print("=" * 70)

sales = pd.read_csv(DATA + r"\sales_cleaned.csv")
sales.columns = [str(c).strip() for c in sales.columns]
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce')
sales['Test Count'] = pd.to_numeric(sales['Test Count'], errors='coerce').fillna(0)
sales['Target Segment'] = np.where(sales['Sales type'].astype(str).str.strip() == 'CDx', 'CDx', sales['Segment SFE Report'].astype(str).str.strip())
sales['Month_Key_2627'] = sales['Month'].apply(lambda d: d.strftime('%b-%y') if pd.notna(d) else None)

# Zone -> Region map from cleaned sales
zone_region = sales.groupby('Zone')['Region'].first()
print("Zone->Region map:", zone_region.to_dict())

# Targets
targets = pd.read_excel(REPO + r"\data\Sales_Target.xlsx")
zc = [c for c in targets.columns if 'FY 26-27' in str(c) and 'Region' in str(c)]
zone_col = zc[0] if zc else 'Region  FY 26-27(updated)'
targets['Value_Rs'] = pd.to_numeric(targets['Value (Net Sales)'], errors='coerce') * 100000
targets['Zone'] = targets[zone_col].astype(str).str.strip()
targets['Segment'] = targets['Segment SFE Report'].astype(str).str.strip()
month_map = {'Apr':'Apr-26','May':'May-26','Jun':'Jun-26','Jul':'Jul-26','Aug':'Aug-26','Sep':'Sep-26','Oct':'Oct-26','Nov':'Nov-26','Dec':'Dec-26','Jan':'Jan-27','Feb':'Feb-27','Mar':'Mar-27'}
targets['Month_Key'] = targets['Month Y/Y'].astype(str).str.strip().map(month_map)
reg_col = [c for c in targets.columns if 'Region/ZBM/ZBH/State' in str(c)]
reg_col = reg_col[0] if reg_col else 'Region/ZBM/ZBH/State'
targets['Region'] = targets[reg_col].astype(str).str.strip()

# Map zone targets to region (aggregate zone targets to region)
# Build zone->region from targets too
targets['Region'] = targets['Zone'].map(zone_region).fillna(targets['Region'])

# Actuals by Region (from sales)
actual_r = sales.groupby('Region')['Revenue'].sum().reset_index()
actual_r.columns = ['Region','Actual_Rs']
tgt_r = targets.groupby('Region')['Value_Rs'].sum().reset_index()
tgt_r.columns = ['Region','Target_Rs']
reg_merge = pd.merge(actual_r, tgt_r, on='Region', how='left')
reg_merge['Target_Rs'] = reg_merge['Target_Rs'].fillna(0)
reg_merge['Achievement'] = np.where(reg_merge['Target_Rs']>0, reg_merge['Actual_Rs']/reg_merge['Target_Rs'], np.nan)
reg_merge['Actual_Lakhs'] = (reg_merge['Actual_Rs']/1e5).round(1)
reg_merge['Target_Lakhs'] = (reg_merge['Target_Rs']/1e5).round(1)
print("\n=== Region performance ===")
print(reg_merge[['Region','Actual_Lakhs','Target_Lakhs','Achievement']].to_string())
reg_merge.to_csv(DATA + r"\perf_region.csv", index=False)

# Zone performance
actual_z = sales.groupby('Zone')['Revenue'].sum().reset_index()
actual_z.columns = ['Zone','Actual_Rs']
tgt_z = targets.groupby('Zone')['Value_Rs'].sum().reset_index()
tgt_z.columns = ['Zone','Target_Rs']
zone_merge = pd.merge(actual_z, tgt_z, on='Zone', how='left')
zone_merge['Target_Rs'] = zone_merge['Target_Rs'].fillna(0)
zone_merge['Achievement'] = np.where(zone_merge['Target_Rs']>0, zone_merge['Actual_Rs']/zone_merge['Target_Rs'], np.nan)
zone_merge['Actual_Lakhs'] = (zone_merge['Actual_Rs']/1e5).round(1)
zone_merge['Target_Lakhs'] = (zone_merge['Target_Rs']/1e5).round(1)
print("\n=== Zone performance (all) ===")
print(zone_merge.sort_values('Actual_Rs', ascending=False)[['Zone','Actual_Lakhs','Target_Lakhs','Achievement']].to_string())
zone_merge.to_csv(DATA + r"\perf_zone.csv", index=False)

# State performance
actual_s = sales.groupby('State')['Revenue'].sum().reset_index()
actual_s.columns = ['State','Actual_Rs']
print("\n=== State performance (top 10) ===")
print(actual_s.sort_values('Actual_Rs', ascending=False).head(10).to_string())
actual_s.to_csv(DATA + r"\perf_state.csv", index=False)

# BDM targets (load from long-format CSV created in step 3)
bdm_targets = pd.read_csv(DATA + r"\bdm_targets_long.csv")

# BDM-level (from RSM/territory) - use mapping: attribute sales to BDM via mapping log name->zone/rsm
# For BDM achievement: sum sales by RSM/zone and compare to BDM targets (approx, since sales are by billing person)
# We'll show BDM target vs actual where billing person = BDM name (direct), and note RSM direct billing separately
print("\n=== BDM target vs direct BDM billing actuals (sample) ===")
# BDM target total
bdm_target_total = bdm_targets['Target_Rs'].sum()
print(f"BDM FY26-27 total target: Rs {bdm_target_total/1e5:,.1f}L")
# Actual for BDMs who billed directly (MatchType Direct BDM)
direct = sales[sales['MatchType']=='Direct BDM']
print(f"Direct BDM billing revenue: Rs {direct['Revenue'].sum()/1e5:,.1f}L")
print(f"RSM/departed billed revenue: Rs {(sales['Revenue'].sum()-direct['Revenue'].sum())/1e5:,.1f}L")

# Save BDM targets
bdm_targets.to_csv(DATA + r"\bdm_targets_long.csv", index=False)

print("\nReport tables saved.")

"""
STEP 4: Full analysis - all docx required analyses, write markdown report + CSV tables.
"""
import pandas as pd, os, numpy as np

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
DATA = REPO + r"\data"
OUT = REPO + r"\outputs"
os.makedirs(OUT, exist_ok=True)

print("=" * 70)
print("STEP 4: Full analysis")
print("=" * 70)

sales = pd.read_csv(DATA + r"\sales_cleaned.csv")
sales.columns = [str(c).strip() for c in sales.columns]
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce')
sales['Test Count'] = pd.to_numeric(sales['Test Count'], errors='coerce').fillna(0)
print(f"Sales rows: {len(sales):,}")

# ---- Targets ----
targets = pd.read_excel(REPO + r"\data\Sales_Target.xlsx")
zc = [c for c in targets.columns if 'FY 26-27' in str(c) and 'Region' in str(c)]
zone_col = zc[0] if zc else 'Region  FY 26-27(updated)'
targets['Value_Rs'] = pd.to_numeric(targets['Value (Net Sales)'], errors='coerce') * 100000
targets['Month_Text'] = targets['Month Y/Y'].astype(str).str.strip()
targets['Zone'] = targets[zone_col].astype(str).str.strip()
targets['Segment'] = targets['Segment SFE Report'].astype(str).str.strip()
month_map = {'Apr':'Apr-26','May':'May-26','Jun':'Jun-26','Jul':'Jul-26','Aug':'Aug-26',
             'Sep':'Sep-26','Oct':'Oct-26','Nov':'Nov-26','Dec':'Dec-26','Jan':'Jan-27',
             'Feb':'Feb-27','Mar':'Mar-27'}
targets['Month_Key'] = targets['Month_Text'].map(month_map)

# BDM targets
bdm = pd.read_excel(REPO + r"\data\BDM_Sales_Targets_FY26-27.xlsx", sheet_name="Target Summary", header=3)
bdm.columns = [str(c).strip() for c in bdm.columns]
month_cols = ['Apr-26','May-26','Jun-26','Jul-26','Aug-26','Sep-26','Oct-26','Nov-26','Dec-26','Jan-27','Feb-27','Mar-27']
bdm_long = []
for _, r in bdm.iterrows():
    for mc in month_cols:
        val = r.get(mc, 0)
        if pd.notna(val):
            bdm_long.append({'BDM Name': r['BDM Name'], 'RSM': r['RSM'], 'Zone': r['Zone'], 'Region': r['Region'],
                'State': r['State'], 'HOD': r['HOD'], 'ZBM': r['ZBM'], 'Month_Key': mc, 'Target_Rs': float(val)*100000})
bdm_targets = pd.DataFrame(bdm_long)

# ---- Segment matching: CDx sales type -> 'CDx' target segment; else Segment SFE Report ----
sales['Target Segment'] = np.where(sales['Sales type'].astype(str).str.strip() == 'CDx', 'CDx', sales['Segment SFE Report'].astype(str).str.strip())

# Actuals by Zone x Segment x Month
sales['Month_Key'] = sales['Month'].dt.strftime('%b-%y')  # Apr-25 format
# Map to target month format Apr-26 etc. For comparison, use FY26-27 months (Apr-26..Mar-27)
sales['Month_Key_2627'] = sales['Month'].apply(lambda d: d.strftime('%b-%y') if pd.notna(d) else None)
# Target months are Apr-26..Mar-27. Sales months are Apr-25..Nov-26. Overlap for target comparison = Apr-26..Nov-26.
actual = sales.groupby(['Zone','Target Segment','Month_Key_2627'], dropna=False)['Revenue'].sum().reset_index()
actual.columns = ['Zone','Segment','Month_Key','Actual_Rs']
tgt = targets.groupby(['Zone','Segment','Month_Key'], dropna=False)['Value_Rs'].sum().reset_index()
tgt.columns = ['Zone','Segment','Month_Key','Target_Rs']
merged = pd.merge(actual, tgt, on=['Zone','Segment','Month_Key'], how='left')
merged['Target_Rs'] = merged['Target_Rs'].fillna(0)
merged['Achievement'] = np.where(merged['Target_Rs']>0, merged['Actual_Rs']/merged['Target_Rs'], np.nan)
print(f"Zone x Segment x Month actuals: {len(actual)}, targets: {len(tgt)}, merged: {len(merged)}")
merged.to_csv(DATA + r"\perf_zone_segment_month.csv", index=False)

# ---- Region level actuals vs targets (region from Region/ZBM/ZBH/State col in targets) ----
# Target region col
reg_col = [c for c in targets.columns if 'Region/ZBM/ZBH/State' in str(c)]
reg_col = reg_col[0] if reg_col else 'Region/ZBM/ZBH/State'
targets['Region'] = targets[reg_col].astype(str).str.strip()
actual_r = sales.groupby('Region')['Revenue'].sum().reset_index()
actual_r.columns = ['Region','Actual_Rs']
tgt_r = targets.groupby('Region')['Value_Rs'].sum().reset_index()
tgt_r.columns = ['Region','Target_Rs']
reg_merge = pd.merge(actual_r, tgt_r, on='Region', how='left')
reg_merge['Target_Rs'] = reg_merge['Target_Rs'].fillna(0)
reg_merge['Achievement'] = np.where(reg_merge['Target_Rs']>0, reg_merge['Actual_Rs']/reg_merge['Target_Rs'], np.nan)
print("\nRegion performance:")
print(reg_merge.to_string())
reg_merge.to_csv(DATA + r"\perf_region.csv", index=False)

# ---- Zone level ----
actual_z = sales.groupby('Zone')['Revenue'].sum().reset_index()
actual_z.columns = ['Zone','Actual_Rs']
tgt_z = targets.groupby('Zone')['Value_Rs'].sum().reset_index()
tgt_z.columns = ['Zone','Target_Rs']
zone_merge = pd.merge(actual_z, tgt_z, on='Zone', how='left')
zone_merge['Target_Rs'] = zone_merge['Target_Rs'].fillna(0)
zone_merge['Achievement'] = np.where(zone_merge['Target_Rs']>0, zone_merge['Actual_Rs']/zone_merge['Target_Rs'], np.nan)
print("\nZone performance (top 10):")
print(zone_merge.sort_values('Actual_Rs', ascending=False).head(10).to_string())
zone_merge.to_csv(DATA + r"\perf_zone.csv", index=False)

# ---- Monthly trend ----
monthly = sales.groupby(sales['Month'].dt.to_period('M'))['Revenue'].sum().reset_index()
monthly.columns = ['Month','Actual_Rs']
monthly['Month'] = monthly['Month'].astype(str)
monthly['Actual_Lakhs'] = (monthly['Actual_Rs']/1e5).round(1)
# YoY: compare Apr-26..Nov-26 vs Apr-25..Nov-25
monthly['Year'] = monthly['Month'].str[-2:]
monthly['PrevYear'] = monthly.apply(lambda r: None, axis=1)
# Build YoY manually
m = sales.copy()
m['ym'] = m['Month'].dt.to_period('M')
monthly2 = m.groupby('ym')['Revenue'].sum().reset_index()
monthly2.columns = ['Month','Actual_Rs']
monthly2['Month'] = monthly2['Month'].astype(str)
monthly2['Lakhs'] = (monthly2['Actual_Rs']/1e5).round(1)
monthly2.to_csv(DATA + r"\monthly_trend.csv", index=False)
print("\nMonthly trend saved:", len(monthly2))

# YoY comparison: for months in FY26-27 (Apr-26..Nov-26), compare to same month FY25-26
print("\nYoY (by month):")
for mon in ['Apr-26','May-26','Jun-26','Jul-26','Aug-26','Sep-26','Oct-26','Nov-26']:
    cur = sales[sales['Month_Key_2627']==mon]['Revenue'].sum()
    prev_mon = mon.replace('-26','-25')
    prev = sales[sales['Month_Key_2627']==prev_mon]['Revenue'].sum()
    yoy = (cur-prev)/prev*100 if prev>0 else np.nan
    print(f"  {mon}: current Rs {cur/1e5:,.1f}L, prior Rs {prev/1e5:,.1f}L, YoY {yoy:,.1f}%")

# ---- Segments & tests ----
print("\n--- Segments & Tests ---")
seg = sales.groupby('Segment SFE Report').agg(Actual_Rs=('Revenue','sum'), Tests=('Test Count','sum')).reset_index()
seg['ASP'] = seg['Actual_Rs']/seg['Tests']
seg = seg.sort_values('Actual_Rs', ascending=False)
print(seg.to_string())
seg.to_csv(DATA + r"\segment_summary.csv", index=False)

# Top tests
top_tests = sales.groupby(['Test Code','Test Name']).agg(Actual_Rs=('Revenue','sum'), Tests=('Test Count','sum')).reset_index()
top_tests['ASP'] = top_tests['Actual_Rs']/top_tests['Tests']
top_tests = top_tests.sort_values('Actual_Rs', ascending=False).head(20)
print("\nTop 10 tests:")
print(top_tests.head(10).to_string())
top_tests.to_csv(DATA + r"\top_tests.csv", index=False)

# Top test groups
tg = sales.groupby('Top Test- New Review Format').agg(Actual_Rs=('Revenue','sum'), Tests=('Test Count','sum')).reset_index()
tg['ASP'] = tg['Actual_Rs']/tg['Tests']
tg = tg.sort_values('Actual_Rs', ascending=False)
print("\nTop test groups:")
print(tg.head(10).to_string())
tg.to_csv(DATA + r"\top_test_groups.csv", index=False)

# ---- Customers ----
print("\n--- Customers ---")
cust = sales.groupby(['Customer Code','Account name']).agg(Actual_Rs=('Revenue','sum'), Tests=('Test Count','sum')).reset_index()
cust = cust.sort_values('Actual_Rs', ascending=False)
total_rev = cust['Actual_Rs'].sum()
cust['Share'] = cust['Actual_Rs']/total_rev
print(f"Top 10 customers share: {cust.head(10)['Share'].sum()*100:.1f}%")
print(f"Top customer: {cust.iloc[0]['Account name']} - Rs {cust.iloc[0]['Actual_Rs']/1e5:,.1f}L ({cust.iloc[0]['Share']*100:.1f}%)")
cust.to_csv(DATA + r"\customer_summary.csv", index=False)

# Concentration: top 10, top 20, top 50
for n in [10,20,50]:
    print(f"  Top {n} customers share: {cust.head(n)['Share'].sum()*100:.1f}%")

# ---- Mapping log summary ----
map_log = pd.read_csv(DATA + r"\mapping_log.csv")
print("\n--- Mapping log ---")
print(map_log['MatchType'].value_counts())
print(f"Total mapped names: {len(map_log)}")
map_log.to_csv(DATA + r"\mapping_log.csv", index=False)

# ---- Save a consolidated summary JSON/markdown ----
print("\nAnalysis complete. CSVs saved to data/")

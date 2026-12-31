"""
STEP 3 (full): Load targets, compute all required analyses, write report.
"""
import pandas as pd, os, numpy as np

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
DATA = REPO + r"\data"
OUT = REPO + r"\outputs"
os.makedirs(OUT, exist_ok=True)

print("=" * 70)
print("STEP 3: Full analytical report")
print("=" * 70)

sales = pd.read_csv(DATA + r"\sales_cleaned.csv")
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales['Revenue'] = sales['Value (Net Sales)']
sales['Test Count'] = pd.to_numeric(sales['Test Count'], errors='coerce').fillna(0)
print(f"Sales rows: {len(sales):,}")
print(f"Revenue total: Rs {sales['Revenue'].sum():,.0f}")

# ---- Targets ----
targets = pd.read_excel(REPO + r"\data\Sales_Target.xlsx")
# Target columns: 'Region  FY 26-27(updated)' holds zone, 'Segment SFE Report' holds segment,
# 'Month Y/Y' holds month text, 'Value (Net Sales)' is Rs Lakhs
zone_col = 'Region  FY 26-27(updated)'
# find correct zone col
zc = [c for c in targets.columns if 'FY 26-27' in str(c) and 'Region' in str(c)]
print("Zone candidate cols:", zc)
zone_col = zc[0] if zc else 'Region  FY 26-27(updated)'
print("Using zone col:", zone_col)
print("Target cols sample:", list(targets.columns)[-8:])

# Normalize target: value in Lakhs -> Rs
targets['Value_Rs'] = targets['Value (Net Sales)'] * 100000
targets['Month_Text'] = targets['Month Y/Y'].astype(str).str.strip()
targets['Zone'] = targets[zone_col].astype(str).str.strip()
targets['Segment'] = targets['Segment SFE Report'].astype(str).str.strip()

month_map = {'Apr':'Apr-26','May':'May-26','Jun':'Jun-26','Jul':'Jul-26','Aug':'Aug-26',
             'Sep':'Sep-26','Oct':'Oct-26','Nov':'Nov-26','Dec':'Dec-26','Jan':'Jan-27',
             'Feb':'Feb-27','Mar':'Mar-27'}
targets['Month_Key'] = targets['Month_Text'].map(month_map)
targets['FY'] = 'FY 26-27'

# BDM target file
bdm = pd.read_excel(REPO + r"\data\BDM_Sales_Targets_FY26-27.xlsx", sheet_name="Target Summary", header=3)
bdm.columns = [str(c).strip() for c in bdm.columns]
month_cols = ['Apr-26','May-26','Jun-26','Jul-26','Aug-26','Sep-26','Oct-26','Nov-26','Dec-26','Jan-27','Feb-27','Mar-27']
# Long-format BDM targets
bdm_long = []
for _, r in bdm.iterrows():
    for mc in month_cols:
        val = r.get(mc, 0)
        if pd.notna(val):
            bdm_long.append({
                'BDM Name': r['BDM Name'], 'RSM': r['RSM'], 'Zone': r['Zone'], 'Region': r['Region'],
                'State': r['State'], 'HOD': r['HOD'], 'ZBM': r['ZBM'], 'Month_Key': mc,
                'Target_Rs': float(val) * 100000
            })
bdm_targets = pd.DataFrame(bdm_long)
print(f"BDM long targets: {len(bdm_targets)}")

# Save targets
targets.to_csv(DATA + r"\targets_zone_segment_month.csv", index=False)
bdm_targets.to_csv(DATA + r"\bdm_targets_long.csv", index=False)

# ---- Executive summary ----
print("\n--- Executive Summary ---")
print("Date range:", sales['Month'].min().date(), "to", sales['Month'].max().date())
print("Total revenue Rs:", f"{sales['Revenue'].sum():,.0f}")
print("Total test count:", f"{sales['Test Count'].sum():,.0f}")
print("Unique sales persons:", sales['Sales Person Name'].nunique())
print("Unique customers:", sales['Customer Code'].nunique())
print("Unique tests:", sales['Test Code'].nunique())
print("Sales types:", sales['Sales type'].value_counts().to_dict())
print("Segments:", sales['Segment SFE Report'].value_counts().head(20).to_dict())

# Monthly revenue
monthly = sales.groupby(sales['Month'].dt.to_period('M'))['Revenue'].sum().reset_index()
monthly['Month'] = monthly['Month'].astype(str)
print("\nMonthly revenue (Rs Lakhs):")
print((monthly.set_index('Month')['Revenue']/1e6).round(1).to_string())

# Save key aggregates
monthly.to_csv(DATA + r"\monthly_revenue.csv", index=False)
print("\nDone step 3 targets")

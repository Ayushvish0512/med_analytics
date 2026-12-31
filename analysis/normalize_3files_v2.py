# -*- coding: utf-8 -*-
"""Build 3 normalized tables from raw sales_combined_all.csv with full BDM hierarchy mapping.
1. Load raw sales + match Sales Person Name to BDM master (Employee Code)
2. Join BDM master → Zone/Region/State/RSM/ZBM/HOD
3. Handle multi-zone RSMs via city→zone
4. Create dim_employee, dim_test, fact_sales
"""
import os
import numpy as np
import pandas as pd

BASE = r"D:\case study"
IN_CSV = BASE + r"\med_analytics\outputs\sales_combined_all.csv"
BDM_FILE = BASE + r"\med_analytics\data\BDM_Sales_Targets_FY26-27.xlsx"
OUT_DIR = BASE + r"\med_analytics\outputs"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------- LOAD SALES ----------
print("Loading sales_combined_all.csv...")
df = pd.read_csv(IN_CSV, low_memory=False)
df.columns = [str(c).strip() for c in df.columns]
df['Employee Code'] = df['Employee Code'].astype(str).str.strip() if 'Employee Code' in df.columns else ''
print("Loaded:", df.shape)

# ---------- LOAD BDM MASTER ----------
print("Loading BDM master...")
bdm = pd.read_excel(BDM_FILE, header=None)
bdm.columns = bdm.iloc[3].tolist()
bdm = bdm.iloc[4:].reset_index(drop=True)
bdm.columns = [str(c).strip() for c in bdm.columns]
bdm = bdm[bdm['Employee Code'].notna()].copy()
bdm['Employee Code'] = bdm['Employee Code'].astype(str).str.strip()
bdm_map = bdm[['Employee Code', 'BDM Name', 'RSM', 'ZBM', 'HOD', 'Zone', 'Region', 'State', 'Location', 'Territory (cities)', 'Status (as of 15-Nov-26)']].drop_duplicates(subset=['Employee Code'])
print("BDM employees:", len(bdm_map))

# Name → Employee Code lookup (exact match)
name_to_emp = bdm_map.set_index('BDM Name')['Employee Code'].to_dict()

# ---------- MATCH NAMES ----------
print("Matching names to BDM master...")
df['Matched_Emp_Code'] = df['Sales Person Name'].map(name_to_emp)
matched = df['Matched_Emp_Code'].notna()
print("Direct name matches:", matched.sum(), "of", len(df))

# For unmatched, assign NW IDs
unmatched_names = df.loc[~matched, 'Sales Person Name'].unique()
nw_map = {name: f'NW{i+1:04d}' for i, name in enumerate(sorted(unmatched_names))}
print("Unmatched names assigned NW IDs:", len(nw_map))

df['Employee Code'] = np.where(matched, df['Matched_Emp_Code'], df['Sales Person Name'].map(nw_map))
df = df.drop(columns=['Matched_Emp_Code'])

# ---------- JOIN BDM HIERARCHY ----------
print("Joining BDM hierarchy...")
df = df.merge(
    bdm_map[['Employee Code', 'Zone', 'Region', 'State', 'RSM', 'ZBM', 'HOD', 'BDM Name', 'Status (as of 15-Nov-26)']],
    on='Employee Code',
    how='left',
    suffixes=('', '_bdm')
)

# Fill missing Zone/Region/State for multi-zone RSMs via city→zone
missing_zone = df['Zone'].isna()
print("Rows missing Zone after BDM join:", missing_zone.sum())

# City → zone mapping from mapped rows
mapped_for_city = df[df['Zone'].notna()].dropna(subset=['City', 'Zone'])
city_zone_map = mapped_for_city.groupby('City')['Zone'].agg(lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0])

city_missing = df[missing_zone & df['City'].notna()].copy()
city_missing['Zone_from_city'] = city_missing['City'].map(city_zone_map)
city_mapped = city_missing['Zone_from_city'].notna().sum()
print("Additional rows mapped via city:", city_mapped)

df.loc[missing_zone, 'Zone'] = df.loc[missing_zone, 'Zone'].fillna(city_missing['Zone_from_city'])

still_missing = df['Zone'].isna()
print("Still missing Zone:", still_missing.sum())
print("Revenue still missing Zone: Rs {:,.0f}".format(df.loc[still_missing, 'Value (Net Sales)'].sum()))

# ---------- DIM EMPLOYEE ----------
emp_agg = df.groupby('Employee Code').agg({
    'Sales Person Name': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'BDM Name': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Status (as of 15-Nov-26)': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Zone': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Region': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'State': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'RSM': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'ZBM': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'HOD': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
}).reset_index()

zone_counts = df.groupby('Employee Code')['Zone'].nunique()
multi_zone = zone_counts[zone_counts > 1]
emp_agg['Multi_Zone'] = emp_agg['Employee Code'].isin(multi_zone.index)
emp_agg = emp_agg.sort_values('Employee Code').reset_index(drop=True)
emp_agg.to_csv(OUT_DIR + r"\dim_employee.csv", index=False)
print(f"\ndim_employee.csv: {len(emp_agg)} rows saved")
print(f"Multi-zone employees: {len(multi_zone)}")
print("Missing Zone in dim_employee:", emp_agg['Zone'].isna().sum())

# ---------- DIM TEST ----------
test_agg = df.groupby('Test Code').agg({
    'Test Name': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Updated Test Name': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Segment SFE Report': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
    'Top Test- New Review Format': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],
}).reset_index()
seg_counts = df.groupby('Test Code')['Segment SFE Report'].nunique()
multi_seg = seg_counts[seg_counts > 1]
test_agg['Multi_Segment'] = test_agg['Test Code'].isin(multi_seg.index)
test_agg = test_agg.sort_values('Test Code').reset_index(drop=True)
test_agg.to_csv(OUT_DIR + r"\dim_test.csv", index=False)
print(f"dim_test.csv: {len(test_agg)} rows saved")

# ---------- FACT SALES ----------
drop_cols = [
    'Sales Person Name', 'BDM Name', 'Status (as of 15-Nov-26)',
    'Zone', 'Region', 'State', 'RSM', 'ZBM', 'HOD',
    'Test Name', 'Updated Test Name', 'Segment SFE Report', 'Top Test- New Review Format'
]
fact = df.drop(columns=drop_cols).copy()
fact.insert(0, 'Row_ID', range(1, len(fact) + 1))
fact['Employee Code'] = fact['Employee Code'].astype(str).str.strip()
fact['Test Code'] = fact['Test Code'].astype(str).str.strip()

col_order = ['Row_ID', 'Employee Code', 'Test Code',
             'Type', 'Sample ID', 'Customer Code', 'Account name', 'Doctor Name updated',
             'Days', 'Value (Net Sales)', 'Test Count', 'Sales type',
             'Month Y/Y', 'Year', 'Top Test for Annual PPT', 'City', 'MPH code', 'Month']
fact = fact[col_order]
fact.to_csv(OUT_DIR + r"\fact_sales.csv", index=False)
print(f"fact_sales.csv: {len(fact):,} rows x {len(fact.columns)} cols saved")

# ---------- SIZE & VERIFY ----------
import os as _os
orig = _os.path.getsize(IN_CSV) / 1e6
fe = _os.path.getsize(OUT_DIR + r"\dim_employee.csv") / 1e6
ft = _os.path.getsize(OUT_DIR + r"\dim_test.csv") / 1e6
fs = _os.path.getsize(OUT_DIR + r"\fact_sales.csv") / 1e6
print(f"\nOriginal: {orig:,.1f} MB | New total: {fe+ft+fs:,.1f} MB | Savings: {(1-(fe+ft+fs)/orig)*100:.1f}%")

# Verify join back
joined = fact.merge(emp_agg, on='Employee Code', how='left')
joined = joined.merge(test_agg, on='Test Code', how='left')
print(f"\nNull Zone after re-join: {joined['Zone'].isna().sum()}")
print(f"Revenue reconciles: {abs(fact['Value (Net Sales)'].sum() - joined['Value (Net Sales)'].sum()) < 0.01}")
print("\nDone.")

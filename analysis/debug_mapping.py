import pandas as pd
import numpy as np

BASE = r"D:\case study"
SALES_CSV = BASE + r"\med_analytics\outputs\sales_combined_final_ids.csv"

sales = pd.read_csv(SALES_CSV, low_memory=False)
sales.columns = [str(c).strip() for c in sales.columns]
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales = sales[sales['Month'].notna()].copy()
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)

fy2627 = sales[(sales['Month'] >= '2026-04-01') & (sales['Month'] <= '2026-11-30')].copy()

unmapped = fy2627[fy2627['Zone'].isna()]
mapped = fy2627[fy2627['Zone'].notna()]

print('=== UNMAPPED ROWS ANALYSIS ===')
print('Unmapped rows: {:,} ({:.1f}%)'.format(len(unmapped), (len(unmapped)/len(fy2627))*100))
print('Unmapped revenue: Rs {:,.0f} ({:.1f}%)'.format(unmapped['Revenue'].sum(), (unmapped['Revenue'].sum()/fy2627['Revenue'].sum())*100))
print()
print('City NaN count:', unmapped['City'].isna().sum())
print('City non-NaN unique values (top 20):')
print(unmapped['City'].dropna().value_counts().head(20).to_string())
print()
print('Sales Person Name unique (top 20):')
print(unmapped['Sales Person Name'].dropna().value_counts().head(20).to_string())
print()
print('Employee Code sample (unmapped):')
print(unmapped['Employee Code'].dropna().head(20).tolist())
print()
print('Employee Code starts with NW:', unmapped['Employee Code'].astype(str).str.startswith('NW').sum())
print('Employee Code NOT starts with NW:', (~unmapped['Employee Code'].astype(str).str.startswith('NW')).sum())

print()
print('=== MAPPED ROWS ANALYSIS ===')
print('Mapped rows: {:,} ({:.1f}%)'.format(len(mapped), (len(mapped)/len(fy2627))*100))
print('Mapped revenue: Rs {:,.0f}'.format(mapped['Revenue'].sum()))
print('Mapped Employee Code starts with NW:', mapped['Employee Code'].astype(str).str.startswith('NW').sum())
print('Mapped Employee Code NOT starts with NW:', (~mapped['Employee Code'].astype(str).str.startswith('NW')).sum())

print()
print('=== CAN CITY HELP MAP? ===')
city_zone = mapped.dropna(subset=['City', 'Zone']).groupby('City')['Zone'].nunique()
ambiguous_cities = city_zone[city_zone > 1]
print('Cities with multiple zones:', len(ambiguous_cities))
if len(ambiguous_cities) > 0:
    print(ambiguous_cities.head(10).to_string())

unmapped_cities = set(unmapped['City'].dropna().unique())
mapped_cities = set(mapped['City'].dropna().unique())
print('Unmapped cities that exist in mapped data:', len(unmapped_cities & mapped_cities))
print('Unmapped cities NOT in mapped data:', len(unmapped_cities - mapped_cities))

print()
print('=== CHECK BDM TARGET FILE ===')
bdm = pd.read_excel(BASE + "\\med_analytics\\data\\BDM_Sales_Targets_FY26-27.xlsx")
print('BDM file columns:', list(bdm.columns))
print('BDM file shape:', bdm.shape)
print(bdm.head(10).to_string())

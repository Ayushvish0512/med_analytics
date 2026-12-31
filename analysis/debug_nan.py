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

print('Total rows:', len(fy2627))
print('Total revenue: Rs {:,.0f}'.format(fy2627['Revenue'].sum()))

print()
print('=== NaN CHECK ===')
for col in ['Zone', 'Segment SFE Report', 'Region', 'State', 'RSM', 'Employee Code']:
    nan_count = fy2627[col].isna().sum()
    nan_pct = (nan_count / len(fy2627)) * 100
    nan_revenue = fy2627[fy2627[col].isna()]['Revenue'].sum()
    print('{}: {:,} NaN ({:.1f}%) | Revenue in NaN rows: Rs {:,.0f}'.format(col, nan_count, nan_pct, nan_revenue))

print()
print('=== Zone value counts (top 20) ===')
print(fy2627['Zone'].value_counts().head(20).to_string())

print()
print('=== Segment value counts ===')
print(fy2627['Segment SFE Report'].value_counts().to_string())

print()
print('=== Revenue by Zone (including NaN) ===')
zone_rev = fy2627.groupby('Zone')['Revenue'].sum().sort_values(ascending=False)
for zone, rev in zone_rev.items():
    print('  {}: Rs {:,.0f}'.format(str(zone), rev))

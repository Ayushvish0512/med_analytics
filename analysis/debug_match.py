import pandas as pd
import numpy as np

BASE = r"D:\case study"
SALES_CSV = BASE + r"\med_analytics\outputs\sales_combined_final_ids.csv"
TARGET_CSV = BASE + r"\med_analytics\data\targets_zone_segment_month.csv"

sales = pd.read_csv(SALES_CSV, low_memory=False)
sales.columns = [str(c).strip() for c in sales.columns]
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales = sales[sales['Month'].notna()].copy()
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)

fy2627 = sales[(sales['Month'] >= '2026-04-01') & (sales['Month'] <= '2026-11-30')].copy()
fy2627['Month_Key'] = fy2627['Month'].dt.strftime('%b') + '-' + fy2627['Month'].dt.year.astype(str).str[-2:]

print('Total FY 26-27 revenue: Rs {:,.0f}'.format(fy2627['Revenue'].sum()))

sales_agg = fy2627.groupby(['Zone', 'Segment SFE Report', 'Month_Key']).agg(
    Actual_Rs=('Revenue', 'sum')
).reset_index()
print('Sales agg sum: Rs {:,.0f}'.format(sales_agg['Actual_Rs'].sum()))
print('Sales agg rows:', len(sales_agg))

tg = pd.read_csv(TARGET_CSV)
tg.columns = [str(c).strip() for c in tg.columns]
tg = tg[tg['Type'] == 'Target'].copy()
tg_apr_nov = tg[tg['Month_Key'].isin(['Apr-26','May-26','Jun-26','Jul-26','Aug-26','Sep-26','Oct-26','Nov-26'])].copy()
print('Target sum: Rs {:,.0f}'.format(tg_apr_nov['Value_Rs'].sum()))
print('Target rows:', len(tg_apr_nov))

# Check zone mismatches
sales_zones = set(sales_agg['Zone'].unique())
target_zones = set(tg_apr_nov['Zone'].unique())
print()
print('Zones in sales but not in target:', sorted(sales_zones - target_zones))
print('Zones in target but not in sales:', sorted(target_zones - sales_zones))

# Check segment mismatches
sales_segs = set(sales_agg['Segment SFE Report'].unique())
target_segs = set(tg_apr_nov['Segment'].unique())
print()
print('Segments in sales but not in target:', sorted(sales_segs - target_segs))
print('Segments in target but not in sales:', sorted(target_segs - sales_segs))

# Check which sales rows have no target match
merged = sales_agg.merge(
    tg_apr_nov[['Zone', 'Segment', 'Month_Key', 'Value_Rs']],
    left_on=['Zone', 'Segment SFE Report', 'Month_Key'],
    right_on=['Zone', 'Segment', 'Month_Key'],
    how='left',
    indicator=True
)
no_target = merged[merged['_merge'] == 'left_only']
print()
print('Rows without target match:', len(no_target))
print('Revenue without target: Rs {:,.0f}'.format(no_target['Actual_Rs'].sum()))
print('Percentage of total: {:.1f}%'.format((no_target['Actual_Rs'].sum() / sales_agg['Actual_Rs'].sum())*100))
print()
print('Details of rows without target:')
print(no_target[['Zone', 'Segment SFE Report', 'Month_Key', 'Actual_Rs']].to_string())

# Check month mismatches
sales_months = set(sales_agg['Month_Key'].unique())
target_months = set(tg_apr_nov['Month_Key'].unique())
print()
print('Months in sales:', sorted(sales_months))
print('Months in target:', sorted(target_months))

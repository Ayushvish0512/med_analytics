import pandas as pd
import numpy as np

sales = pd.read_csv(r'D:\case study\med_analytics\outputs\sales_combined_final_ids.csv', low_memory=False)
sales.columns = [str(c).strip() for c in sales.columns]
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales = sales[sales['Month'].notna()].copy()
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)
sales['Days'] = pd.to_numeric(sales['Days'], errors='coerce').fillna(1)

print('=== TOTAL SALES REVENUE ===')
print('All periods: Rs {:,.0f}  ({:.1f} Cr)'.format(sales['Revenue'].sum(), sales['Revenue'].sum()/1e7))

fy2627 = sales[sales['Month'] >= '2026-04-01']
print('FY 26-27 (Apr-26+): Rs {:,.0f}  ({:.1f} Cr)'.format(fy2627['Revenue'].sum(), fy2627['Revenue'].sum()/1e7))

apr_nov26 = sales[(sales['Month'] >= '2026-04-01') & (sales['Month'] <= '2026-11-30')]
print('Apr-26 to Nov-26: Rs {:,.0f}  ({:.1f} Cr)'.format(apr_nov26['Revenue'].sum(), apr_nov26['Revenue'].sum()/1e7))

print()
print('=== DAYS COLUMN ===')
print('Days stats:', sales['Days'].describe().to_dict())
print('Days unique (first 20):', sorted(sales['Days'].dropna().unique().tolist())[:20])

print()
print('=== REVENUE vs DAYS CHECK ===')
sample = sales[sales['Revenue'] > 0].head(10)
for _, r in sample.iterrows():
    print('  Revenue={}, Days={}, Rev/Day={:.2f}'.format(r['Revenue'], r['Days'], r['Revenue']/r['Days']))

print()
# Total target for Apr-26 to Nov-26
tg = pd.read_csv(r'D:\case study\med_analytics\data\targets_zone_segment_month.csv')
tg_apr_nov = tg[tg['Month_Key'].isin(['Apr-26','May-26','Jun-26','Jul-26','Aug-26','Sep-26','Oct-26','Nov-26'])]
print('TARGET Apr-26 to Nov-26: Rs {:,.0f}  ({:.1f} Cr)'.format(tg_apr_nov['Value_Rs'].sum(), tg_apr_nov['Value_Rs'].sum()/1e7))

print()
print('Actual/Target ratio: {:.1f}%'.format((apr_nov26['Revenue'].sum() / tg_apr_nov['Value_Rs'].sum())*100))

# Check if Revenue per row might need * Days
print()
print('Revenue * Days sum (Apr-26 to Nov-26): Rs {:,.0f}'.format((apr_nov26['Revenue'] * apr_nov26['Days']).sum()))
print('Revenue * Days / Target: {:.1f}%'.format(((apr_nov26['Revenue'] * apr_nov26['Days']).sum() / tg_apr_nov['Value_Rs'].sum())*100))

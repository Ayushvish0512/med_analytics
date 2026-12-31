import pandas as pd, numpy as np
s = pd.read_csv(r"D:\case study\med_analytics\data\sales_cleaned.csv")
s.columns = [str(c).strip() for c in s.columns]
s['Month'] = pd.to_datetime(s['Month Y/Y'], errors='coerce')
s['Revenue'] = pd.to_numeric(s['Value (Net Sales)'], errors='coerce')
s['Test Count'] = pd.to_numeric(s['Test Count'], errors='coerce').fillna(0)
print("rows", len(s), "rev Rs", f"{s.Revenue.sum():,.0f}", "tests", f"{s['Test Count'].sum():,.0f}")
print("range", s.Month.min().date(), s.Month.max().date())
print("persons", s['Sales Person Name'].nunique(), "cust", s['Customer Code'].nunique(), "tests", s['Test Code'].nunique())
# FY split by April
def fy(d):
    return f"FY{d.year}-{str((d.year+1)%100).zfill(2)}" if d.month >= 4 else f"FY{d.year-1}-{str(d.year%100).zfill(2)}"
s['FY'] = s.Month.apply(fy)
print(s.FY.value_counts())
# Monthly revenue
m = s.groupby(s.Month.dt.to_period('M'))['Revenue'].sum()
print("\nMonthly (L):")
print((m/1e5).round(1))

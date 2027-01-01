# -*- coding: utf-8 -*-
"""Top 10 revenue days — reconstruct date from Month Y/Y + Days (day of month)."""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
OUT = REPO + r"\outputs"
CHART = OUT + r"\charts\Executive"
os.makedirs(CHART, exist_ok=True)
plt.rcParams.update({'figure.dpi': 120, 'font.size': 10, 'figure.facecolor': 'white'})

sales = pd.read_csv(REPO + r"\data\sales_cleaned.csv", low_memory=False,
                  usecols=['Month Y/Y', 'Days', 'Value (Net Sales)', 'Test Count', 'Customer Code', 'Sales Person Name', 'Sales type', 'Sample ID'])
# Remove credit-note (CRN) rows — these represent credit notes received, not billing
before = len(sales)
sales = sales[sales['Sales type'].astype(str).str.upper() != 'CRN'].copy()
# Also remove any Sample ID present in the CRN extract (crn_only.csv)
crn_ids = set(pd.read_csv(OUT + r"\crn_only.csv", usecols=['Sample ID'])['Sample ID'].dropna().unique())
before2 = len(sales)
sales = sales[~sales['Sample ID'].isin(crn_ids)].copy() if 'Sample ID' in sales.columns else sales
print(f'Excluded CRN rows: {before - len(sales):,} of {before:,}')
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)
sales['Tests'] = pd.to_numeric(sales['Test Count'], errors='coerce').fillna(0)
sales['Days'] = pd.to_numeric(sales['Days'], errors='coerce').fillna(1)

# Reconstruct full date: Month Y/Y is the first of the month; add Days-1
sales['Date'] = (sales['Month'] + pd.to_timedelta(sales['Days'] - 1, unit='D')).dt.normalize()

daily = sales.groupby('Date').agg(Revenue=('Revenue', 'sum'), Tests=('Tests', 'sum')).reset_index()
daily = daily.sort_values('Revenue', ascending=False)
top10 = daily.head(10).sort_values('Revenue')

print('Top 10 days:')
print(top10.to_string(index=False))

fig, ax = plt.subplots(figsize=(15, 7))
labels = [d.strftime('%d-%b-%Y') for d in top10['Date']]
bars = ax.bar(range(len(top10)), top10['Revenue'] / 1e5, color='#1f4e79', alpha=0.9, width=0.7)
ax.set_xticks(range(len(top10)))
ax.set_xticklabels(labels, rotation=30, ha='right', fontsize=10)
ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=12)
ax.set_title('Top 10 Revenue Days — All Time (Apr-25 to 15-Nov-26)', fontweight='bold', fontsize=15, pad=12)
ax.grid(axis='y', alpha=0.3)
for i, (v, t) in enumerate(zip(top10['Revenue'] / 1e5, top10['Tests'])):
    ax.text(i, v + 50, f'Rs {v:,.0f}L\n{t:,.0f} tests', ha='center', fontsize=9, fontweight='bold')
ax.set_ylim(0, (top10['Revenue'] / 1e5).max() * 1.25)
plt.tight_layout()
out = CHART + r"\top10_revenue_days.png"
plt.savefig(out, bbox_inches='tight')
plt.close()
print('Saved:', out, os.path.getsize(out))

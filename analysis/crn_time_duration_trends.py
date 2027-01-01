# -*- coding: utf-8 -*-
"""CRN Time Duration — pending trend by Customer and FY stacking."""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"
CRN_DIR = OUT_DIR + r"\charts\CRN"
os.makedirs(CRN_DIR, exist_ok=True)

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD ----------
crn = pd.read_csv(OUT_DIR + r"\crn_only.csv", low_memory=False)
crn['Revenue'] = pd.to_numeric(crn['Value (Net Sales)'], errors='coerce').fillna(0)
crn['Month'] = pd.to_datetime(crn['Month Y/Y'], errors='coerce')
crn['Is_Matched'] = crn['Months_Between'] >= 0
crn['Duration_Months'] = crn['Months_Between'].where(crn['Is_Matched'], np.nan)
crn['FY'] = crn['Month'].apply(lambda x: f"FY {x.year}-{x.year+1}" if x.month >= 4 else f"FY {x.year-1}-{x.year}")

matched = crn[crn['Is_Matched']].copy()
orphaned = crn[~crn['Is_Matched']].copy()

def bucket(months):
    if pd.isna(months):
        return 'Orphaned'
    elif months <= 1:
        return '0-1 mo'
    elif months <= 2:
        return '2 mo'
    elif months <= 3:
        return '3 mo'
    elif months <= 6:
        return '4-6 mo'
    elif months <= 12:
        return '7-12 mo'
    else:
        return '>12 mo'

matched['Bucket'] = matched['Duration_Months'].apply(bucket)
crn['Bucket'] = np.where(crn['Is_Matched'], crn['Duration_Months'].apply(bucket), 'Orphaned')

bucket_order = ['0-1 mo', '2 mo', '3 mo', '4-6 mo', '7-12 mo', '>12 mo', 'Orphaned']

# ---------- CHART 1: Pending trend by Customer (top customers by orphaned count) ----------
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# (a) Top customers by orphaned CRN
cust_orphaned = crn[~crn['Is_Matched']].groupby('Customer Code').size().sort_values(ascending=False).head(10)
cust_total = crn.groupby('Customer Code').size()
cust_names = [str(x)[:20] for x in cust_orphaned.index]
x = np.arange(len(cust_names))
axes[0].bar(x - 0.2, [cust_total.get(c, 0) for c in cust_orphaned.index], width=0.4, label='Total CRN', color='#1f4e79', alpha=0.9)
axes[0].bar(x + 0.2, cust_orphaned.values, width=0.4, label='Orphaned', color='#c62828', alpha=0.9)
axes[0].set_xticks(x)
axes[0].set_xticklabels(cust_names, rotation=45, ha='right', fontsize=8)
axes[0].set_ylabel('CRN Row Count', fontsize=11)
axes[0].set_title('Top 10 Customers: Total vs Orphaned CRN', fontweight='bold', fontsize=13)
axes[0].legend(frameon=False, fontsize=10)
axes[0].grid(axis='y', alpha=0.3)

# (b) Customer orphaned rate (top 10 by volume)
cust_vol = crn.groupby('Customer Code').size().sort_values(ascending=False).head(10)
cust_rate = []
for c in cust_vol.index:
    subset = crn[crn['Customer Code'] == c]
    rate = len(subset[~subset['Is_Matched']]) / len(subset) * 100 if len(subset) > 0 else 0
    cust_rate.append(rate)
axes[1].bar(range(len(cust_rate)), cust_rate, color=['#c62828' if v > 20 else '#f57c00' if v > 10 else '#2e7d32' for v in cust_rate], width=0.6, alpha=0.9)
axes[1].set_xticks(range(len(cust_rate)))
axes[1].set_xticklabels([str(c)[:20] for c in cust_vol.index], rotation=45, ha='right', fontsize=8)
axes[1].set_ylabel('Orphaned %', fontsize=11)
axes[1].set_title('Top 10 Customers by Volume: Orphaned Rate', fontweight='bold', fontsize=13)
axes[1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_time_duration_customer_trend.png", bbox_inches='tight')
plt.close()
print("Saved: crn_time_duration_customer_trend.png")

# ---------- CHART 2: Stacked by FY with orphaned split ----------
fig, ax = plt.subplots(figsize=(14, 7))
fy_data = crn.groupby(['FY', 'Bucket']).size().unstack(fill_value=0)
# Reorder buckets
for b in bucket_order:
    if b not in fy_data.columns:
        fy_data[b] = 0
fy_data = fy_data[bucket_order]
fy_data.plot(kind='bar', stacked=True, ax=ax, color=['#2e7d32', '#7cb342', '#f57c00', '#ef6c00', '#c62828', '#8e0000', '#616161'], alpha=0.9)
ax.set_xlabel('Financial Year', fontsize=11)
ax.set_ylabel('CRN Row Count', fontsize=11)
ax.set_title('CRN by Duration Bucket and Financial Year (Stacked)', fontweight='bold', fontsize=14, pad=15)
ax.legend(title='Duration Bucket', bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=0, fontsize=11)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_time_duration_by_fy.png", bbox_inches='tight')
plt.close()
print("Saved: crn_time_duration_by_fy.png")

# ---------- CHART 3: Pending trend by City and HOD (combined) ----------
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# (a) City pending: orphaned count by city
city_orphaned = crn[~crn['Is_Matched']].groupby('City').size().sort_values(ascending=False).head(12)
axes[0].bar(range(len(city_orphaned)), city_orphaned.values, color='#c62828', width=0.7, alpha=0.9)
axes[0].set_xticks(range(len(city_orphaned)))
axes[0].set_xticklabels(city_orphaned.index, rotation=45, ha='right', fontsize=9)
axes[0].set_ylabel('Orphaned CRN Count', fontsize=11)
axes[0].set_title('Top 12 Cities by Orphaned CRN', fontweight='bold', fontsize=13)
axes[0].grid(axis='y', alpha=0.3)

# (b) HOD pending: orphaned count by HOD
hod_orphaned = crn[~crn['Is_Matched']].groupby('HOD').size().sort_values(ascending=False).head(12)
axes[1].bar(range(len(hod_orphaned)), hod_orphaned.values, color='#f57c00', width=0.7, alpha=0.9)
axes[1].set_xticks(range(len(hod_orphaned)))
axes[1].set_xticklabels([str(h)[:20] for h in hod_orphaned.index], rotation=45, ha='right', fontsize=9)
axes[1].set_ylabel('Orphaned CRN Count', fontsize=11)
axes[1].set_title('Top 12 HODs by Orphaned CRN', fontweight='bold', fontsize=13)
axes[1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_time_duration_city_hod_pending.png", bbox_inches='tight')
plt.close()
print("Saved: crn_time_duration_city_hod_pending.png")
print("Done.")

import pandas as pd
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"
CRN_DIR = OUT_DIR + r"\charts\CRN"

crn = pd.read_csv(OUT_DIR + r"\crn_leakage.csv", low_memory=False)
total = abs(crn['Value (Net Sales)'].sum())
print("Total leakage: Rs {:,.0f}".format(total))

hod = crn.groupby('HOD')['Value (Net Sales)'].agg(['sum', 'count']).sort_values('sum')
print("\n=== HOD Distribution of Orphaned CRN ===")
for h, r in hod.iterrows():
    print("{:15s} Rs {:>10,.0f} ({:>3.0f} rows) = {:.1f}%".format(h, abs(r['sum']), r['count'], abs(r['sum'])/total*100))

# Pie chart
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

# Pie - share by HOD
ax1.pie(hod['sum'].abs(), labels=hod.index, autopct='%1.1f%%', colors=['#c62828','#e53935','#f44336','#ef5350','#f44336'],
        textprops={'fontsize': 10}, startangle=90)
ax1.set_title('Orphaned CRN Distribution by HOD\n(Share of Total Leakage)', fontweight='bold', fontsize=13)
ax1.text(0, -1.4, 'Total leakage: Rs {:,.0f} ({:,} rows)'.format(total, len(crn)),
         ha='center', fontsize=11, fontweight='bold', transform=ax1.transAxes)

# Horizontal bar with percentage
hod_sorted = hod.sort_values('sum')
labels = hod_sorted.index.tolist()
values = hod_sorted['sum'].values / 1e5  # Rs Lakhs
pcts = (hod_sorted['sum'].abs().values / total) * 100
colors = ['#c62828'] * len(values)
ax2.barh(labels, values, color=colors, height=0.6)
ax2.set_xlabel('Leakage Amount (Rs Lakhs)', fontsize=11)
ax2.set_title('Orphaned CRN by HOD — Absolute Amount (Rs Lakhs)', fontweight='bold', fontsize=13, pad=15)
for i, (v, p, c) in enumerate(zip(values, pcts, hod_sorted['count'].values)):
    ax2.text(abs(v) + 200, i, 'Rs {:,.0f}L ({:.1f}%, {} rows)'.format(abs(v), p, c), va='center', fontsize=10, fontweight='bold')
ax2.grid(axis='x', alpha=0.3)
ax2.set_xlim(0, max(values) * 1.4)

plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_leakage_by_hod_distribution.png", bbox_inches='tight')
plt.close()

print("\nChart saved: crn_leakage_by_hod_distribution.png")
print("Done.")

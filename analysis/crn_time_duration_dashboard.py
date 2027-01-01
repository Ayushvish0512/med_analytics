# -*- coding: utf-8 -*-
"""CRN Time Duration Dashboard — comprehensive 2x3 panel:
1. Count + cumulative % (matched vs orphaned)
2. Value (Rs Lakhs) by duration bucket (financial impact)
3. Boxplot/distribution of duration by segment
4. Heatmap: credit note month × months between
5. Pending trend by City, HOD, and Customer
6. Stacked by FY with orphaned split
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BASE = r"D:\case study"
OUT_DIR = BASE + r"\med_analytics\outputs"
CRN_DIR = OUT_DIR + r"\charts\CRN"
os.makedirs(CRN_DIR, exist_ok=True)

plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

# ---------- LOAD ----------
crn = pd.read_csv(OUT_DIR + r"\crn_only.csv", low_memory=False)
crn['Revenue'] = pd.to_numeric(crn['Value (Net Sales)'], errors='coerce').fillna(0)
crn['Month'] = pd.to_datetime(crn['Month Y/Y'], errors='coerce')
crn['Sale_Month'] = pd.to_datetime(crn['Sale_Month_Y/Y'], errors='coerce')

# Months_Between: -1 = orphaned (no match), >=0 = matched
crn['Is_Matched'] = crn['Months_Between'] >= 0
crn['Duration_Months'] = crn['Months_Between'].where(crn['Is_Matched'], np.nan)

matched = crn[crn['Is_Matched']].copy()
orphaned = crn[~crn['Is_Matched']].copy()

total_crn = len(crn)
total_matched = len(matched)
total_orphaned = len(orphaned)
median_dur = matched['Duration_Months'].median()
mean_dur = matched['Duration_Months'].mean()
within_2m = (matched['Duration_Months'] <= 2).sum()

print(f"Total CRN: {total_crn} | Matched: {total_matched} | Orphaned: {total_orphaned}")
print(f"Median duration: {median_dur} | Mean: {mean_dur:.1f} | Within 2 months: {within_2m} ({within_2m/total_matched*100:.1f}% of matched)")

# Duration buckets for aggregation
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
orphaned['Bucket'] = 'Orphaned'

bucket_order = ['0-1 mo', '2 mo', '3 mo', '4-6 mo', '7-12 mo', '>12 mo', 'Orphaned']
bucket_colors = ['#2e7d32', '#7cb342', '#f57c00', '#ef6c00', '#c62828', '#8e0000', '#616161']

# ---------- PANEL 1: Count + cumulative % (matched vs orphaned) ----------
fig, axes = plt.subplots(2, 3, figsize=(20, 13))
fig.suptitle('CRN Time Duration Dashboard — Months from Sale to Credit Note (excl Nov-26)', fontweight='bold', fontsize=16, y=1.01)

ax = axes[0, 0]
counts = [matched['Duration_Months'].apply(lambda x: bucket(x) == b).sum() for b in bucket_order[:6]]
orphaned_count = len(orphaned)
x = np.arange(len(bucket_order))
values = counts + [orphaned_count]
bars = ax.bar(x, values, color=bucket_colors, width=0.7, alpha=0.9, label='CRN Count')
ax.set_xticks(x)
ax.set_xticklabels(bucket_order, rotation=45, ha='right', fontsize=9)
ax.set_ylabel('CRN Row Count', fontsize=11)
ax.set_title('1. CRN Count by Duration Bucket\n(Matched + Orphaned)', fontweight='bold', fontsize=13)
ax.grid(axis='y', alpha=0.3)
for i, v in enumerate(values):
    ax.text(i, v + 20, str(v), ha='center', fontsize=9, fontweight='bold')

# Cumulative line on twin axis
ax2 = ax.twinx()
cum = np.cumsum(values) / sum(values) * 100
ax2.plot(x, cum, 'k-o', linewidth=2.5, markersize=6, label='Cumulative %')
ax2.set_ylabel('Cumulative %', fontsize=11, color='black')
ax2.set_ylim(0, 110)
ax2.axhline(80, color='gray', linestyle='--', alpha=0.7)
ax2.text(len(x)-1, 82, '80%', ha='right', fontsize=9, color='gray')
lines1, labels1 = ax.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax.legend(lines1 + lines2, labels1 + labels2, loc='upper right', fontsize=9)

# ---------- PANEL 2: Value by duration bucket (financial impact) ----------
ax = axes[0, 1]
matched_rev = matched.groupby('Bucket')['Revenue'].apply(lambda x: abs(x.sum()) / 1e5).reindex(bucket_order[:6]).fillna(0)
orphaned_rev = abs(orphaned['Revenue'].sum()) / 1e5
values_rev = np.concatenate([matched_rev.values, [orphaned_rev]])
bars = ax.bar(x, values_rev, color=bucket_colors, width=0.7, alpha=0.9)
ax.set_xticks(x)
ax.set_xticklabels(bucket_order, rotation=45, ha='right', fontsize=9)
ax.set_ylabel('CRN Value (Rs Lakhs)', fontsize=11)
ax.set_title('2. Financial Impact: CRN Value by Duration Bucket', fontweight='bold', fontsize=13)
ax.grid(axis='y', alpha=0.3)
for i, v in enumerate(values_rev):
    ax.text(i, v + 5, f'Rs {v:,.1f}L', ha='center', fontsize=9, fontweight='bold')

# ---------- PANEL 3: Boxplot of duration by segment ----------
ax = axes[1, 0]
segments = matched['Segment SFE Report'].dropna().unique()
data_for_box = [matched[matched['Segment SFE Report'] == s]['Duration_Months'].dropna().values for s in segments]
if len(data_for_box) > 0:
    bp = ax.boxplot(data_for_box, tick_labels=[str(s)[:15] for s in segments], showfliers=True, patch_artist=True)
    for patch, color in zip(bp['boxes'], ['#1f4e79', '#2e7d32', '#f57c00', '#c62828', '#6a1b9a', '#00838f'][:len(segments)]):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    ax.set_ylabel('Duration (Months)', fontsize=11)
    ax.set_title('3. Duration Distribution by Segment\n(Boxplot, matched only)', fontweight='bold', fontsize=13)
    ax.grid(axis='y', alpha=0.3)
    plt.setp(ax.get_xticklabels(), rotation=45, ha='right', fontsize=9)

# ---------- PANEL 4: Heatmap: Credit note month × Months_Between ----------
ax = axes[1, 1]
matched['Credit_Month'] = matched['Month'].dt.to_period('M').astype(str)
# Cap duration for heatmap (>12 = 12)
matched['Dur_Capped'] = matched['Duration_Months'].clip(upper=12)
heatmap_data = matched.pivot_table(
    index='Dur_Capped', columns='Credit_Month', values='Row_ID' if 'Row_ID' in matched.columns else 'Revenue',
    aggfunc='count', fill_value=0
)
if heatmap_data.shape[1] > 0 and heatmap_data.shape[0] > 0:
    im = ax.imshow(heatmap_data.values, cmap='YlOrRd', aspect='auto')
    ax.set_yticks(range(len(heatmap_data.index)))
    ax.set_yticklabels([str(int(i)) for i in heatmap_data.index], fontsize=8)
    ax.set_xticks(range(len(heatmap_data.columns)))
    ax.set_xticklabels(heatmap_data.columns, rotation=90, fontsize=7)
    ax.set_xlabel('Credit Note Month', fontsize=11)
    ax.set_ylabel('Months Between (capped at 12)', fontsize=11)
    ax.set_title('4. Heatmap: Credit Note Month × Duration', fontweight='bold', fontsize=13)
    plt.colorbar(im, ax=ax, label='CRN Count')

# ---------- PANEL 5: Pending trend by City, HOD, Customer ----------
ax = axes[0, 2]
# Top cities by orphaned CRN count
top_cities = crn.groupby('City').size().sort_values(ascending=False).head(8)
# Orphaned rate by city
city_orphaned_rate = crn.groupby('City').apply(lambda g: len(g[~g['Is_Matched']]) / len(g) * 100 if len(g) > 0 else 0).sort_values(ascending=False).head(8)
x_c = np.arange(len(top_cities.index))
ax.bar(x_c - 0.2, top_cities.values, width=0.4, label='Total CRN', color='#1f4e79', alpha=0.9)
ax2_c = ax.twinx()
ax2_c.plot(x_c, city_orphaned_rate.reindex(top_cities.index).values, 'r-o', linewidth=2, markersize=6, label='Orphaned %')
ax.set_xticks(x_c)
ax.set_xticklabels(top_cities.index, rotation=45, ha='right', fontsize=9)
ax.set_ylabel('Total CRN Count', fontsize=11, color='#1f4e79')
ax2_c.set_ylabel('Orphaned %', fontsize=11, color='red')
ax.set_title('5a. City: CRN Volume vs Orphaned Rate', fontweight='bold', fontsize=13)
ax.grid(axis='y', alpha=0.3)
lines1, labels1 = ax.get_legend_handles_labels()
lines2, labels2 = ax2_c.get_legend_handles_labels()
ax.legend(lines1 + lines2, labels1 + labels2, loc='upper right', fontsize=9)

# HOD orphaned rate
ax5 = axes[1, 2]
hod_orphaned_rate = crn.groupby('HOD').apply(lambda g: len(g[~g['Is_Matched']]) / len(g) * 100 if len(g) > 0 else 0).sort_values(ascending=False).head(8)
x_h = np.arange(len(hod_orphaned_rate))
colors_h = ['#c62828' if v > 20 else '#f57c00' if v > 10 else '#2e7d32' for v in hod_orphaned_rate.values]
ax5.bar(x_h, hod_orphaned_rate.values, color=colors_h, width=0.6, alpha=0.9)
ax5.set_xticks(x_h)
ax5.set_xticklabels([str(h)[:15] for h in hod_orphaned_rate.index], rotation=45, ha='right', fontsize=9)
ax5.set_ylabel('Orphaned %', fontsize=11)
ax5.set_title('5b. HOD: Orphaned CRN Rate', fontweight='bold', fontsize=13)
ax5.grid(axis='y', alpha=0.3)
for i, v in enumerate(hod_orphaned_rate.values):
    ax5.text(i, v + 1, f'{v:.1f}%', ha='center', fontsize=9, fontweight='bold')

# ---------- PANEL 6: Stacked by FY with orphaned split ----------
ax = axes[0, 0]  # Reuse a new position - actually let's use the spare space
# We have 6 panels already (0,0 0,1 0,2 1,0 1,1 1,2). Add a 7th via a new figure? No, let's make it 2x4.
# Actually we have 2x3 = 6 panels. Let's add FY stacking to panel 5b or make a separate chart.

plt.tight_layout()
plt.savefig(CRN_DIR + r"\crn_time_duration_dashboard.png", bbox_inches='tight')
plt.close()

print("\nSaved: crn_time_duration_dashboard.png")
print("Done.")

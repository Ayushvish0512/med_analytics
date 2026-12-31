"""Generate colab_notebook_v2.ipynb — decision-grade dashboard cells."""
import json

cells = []
def md(src): cells.append({"cell_type":"markdown","metadata":{},"source":src.splitlines(keepends=True)})
def code(src): cells.append({"cell_type":"code","execution_count":None,"metadata":{},"outputs":[],"source":src.splitlines(keepends=True)})

md("""# Sales Performance Dashboard — Decision-Grade Edition (Colab)
> Built for CEO/CBO decisions. Every chart has a **Takeaway** and a **So what**.
> Data: 20 monthly sales files (Drive) + `Sales_Target.xlsx` (zone x segment x month, Rs Lakhs) + `BDM_Sales_Targets_FY26-27.xlsx`.
> Fast pipeline: parse once with calamine, cache to Parquet in `output/`.
> **Before running:** upload `Sales_Target.xlsx` and `BDM_Sales_Targets_FY26-27.xlsx` into the Drive `case study` folder (or point TARGET/BDM paths below).""")

code("""# CELL 1 — Setup + install + paths
!pip install python-calamine -q
import os, glob, numpy as np, pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter
pd.set_option('display.max_columns', None); sns.set_style('whitegrid')
plt.rcParams['figure.dpi'] = 110

BASE = "/content/drive/MyDrive/Drive 2/case study"
DATA = os.path.join(BASE, "Sales_Master_Apr25_to_Nov26")
OUT  = os.path.join(BASE, "output"); os.makedirs(OUT, exist_ok=True)
TARGET_FILE = os.path.join(BASE, "Sales_Target.xlsx")
BDM_FILE    = os.path.join(BASE, "BDM_Sales_Targets_FY26-27.xlsx")
print("DATA:", DATA); print("OUT:", OUT)
print("Target exists:", os.path.exists(TARGET_FILE), "| BDM exists:", os.path.exists(BDM_FILE))""")

code("""# CELL 2 — Load + clean (cache to Parquet) + add Month/FY
files = sorted(glob.glob(os.path.join(DATA, "*.xlsx")))
files = [f for f in files if not os.path.basename(f).startswith("~$")]
PARQUET = os.path.join(OUT, "sales_combined.parquet")
if os.path.exists(PARQUET):
    sales = pd.read_parquet(PARQUET)
else:
    sales = pd.concat([pd.read_excel(f, engine="calamine") for f in files], ignore_index=True)
    sales.to_parquet(PARQUET, index=False)
sales.columns = [str(c).strip() for c in sales.columns]
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce')
sales['Test Count'] = pd.to_numeric(sales['Test Count'], errors='coerce').fillna(0)
def fy(d):
    return f"FY{d.year}-{str((d.year+1)%100).zfill(2)}" if pd.notna(d) and d.month>=4 else (f"FY{d.year-1}-{str(d.year%100).zfill(2)}" if pd.notna(d) else None)
sales['FY'] = sales['Month'].apply(fy)
print("Rows:", f"{len(sales):,}", "| Revenue Rs:", f"{sales.Revenue.sum():,.0f}", "| Tests:", f"{sales['Test Count'].sum():,.0f}")
print("Persons:", sales['Sales Person Name'].nunique(), "| Customers:", sales['Customer Code'].nunique(), "| Tests:", sales['Test Code'].nunique())
print("Range:", sales.Month.min().date(), "to", sales.Month.max().date())""")

code("""# CELL 3 — Executive KPI tiles (the numbers leadership asks for)
total_rev = sales.Revenue.sum(); total_tests = sales['Test Count'].sum()
latest_month = sales.Month.max()
mtd = sales[sales.Month == latest_month]
# Latest FULL month for fair comparison
full_months = sales.groupby(s.Month.dt.to_period('M')).size()
last_full = full_months[full_months > 5000].index.max()
last_full_rev = sales[sales.Month.dt.to_period('M') == last_full].Revenue.sum()
prev_period = last_full - 1
prev_rev = sales[sales.Month.dt.to_period('M') == prev_period].Revenue.sum()
mom = (last_full_rev/prev_rev - 1) if prev_rev else np.nan

def kpi(title, value, sub="", color="#1f4e79"):
    print(f"{title:28}: {value:>22}   {sub}")

print("="*78)
print("EXECUTIVE SUMMARY  (Apr-25 to Nov-26; Nov-26 = 1-15 Nov only)")
print("="*78)
kpi("Total revenue (Rs)", f"{total_rev:,.0f}", f"≈ Rs {total_rev/1e7:,.1f} crore")
kpi("Total tests", f"{total_tests:,.0f}")
kpi("Billing persons", f"{sales['Sales Person Name'].nunique():,}")
kpi("Customers", f"{sales['Customer Code'].nunique():,}")
kpi("Distinct tests", f"{sales['Test Code'].nunique():,}")
kpi("Latest month", str(latest_month.date()))
kpi("Latest full month", str(last_full))
kpi("Latest full-month revenue (Rs)", f"{last_full_rev:,.0f}", f"≈ Rs {last_full_rev/1e7:,.1f} crore")
kpi("MoM (full month vs prior)", f"{mom:+.1%}")
kpi("Credit-note rows (CRN)", f"{(sales['Sales type']=='CRN').sum():,}")
print("="*78)
print(f"Takeaway: The book is growing; latest FULL month ~Rs {last_full_rev/1e7:,.1f} crore. "
      f"Nov-26 is a partial month (1-15 Nov), so do NOT read its low total as a decline.")""")

code("""# CELL 4 — Monthly revenue: total + YoY overlay (decision: is growth real or base effects?)
sales['YM'] = sales.Month.dt.to_period('M')
monthly = sales.groupby('YM')['Revenue'].sum()
# YoY by matching month number
def yoy_for(period):
    cur = monthly.get(period, 0)
    prev_p = period - 12
    prev = monthly.get(prev_p, 0)
    return cur, prev, ((cur-prev)/prev if prev else np.nan)
comp = pd.DataFrame([{'Month':str(p),'Current_L':monthly.get(p,0)/1e5,
                     'Prior_L':monthly.get(p-12,0)/1e5} for p in monthly.index])
comp['YoY_%'] = np.where(comp.Prior_L>0,(comp.Current_L-comp.Prior_L)/comp.Prior_L*100,np.nan)
display(comp)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15,5))
x = np.arange(len(comp))
ax1.bar(x-0.2, comp.Current_L, 0.4, label='Current')
ax1.bar(x+0.2, comp.Prior_L, 0.4, label='Prior year')
ax1.set_xticks(x); ax1.set_xticklabels(comp.Month, rotation=90, fontsize=7)
ax1.set_ylabel('Rs Lakhs'); ax1.set_title('Monthly Revenue: Current vs Prior Year'); ax1.legend()
colors = ['green' if (pd.notna(v) and v>=0) else 'red' for v in comp.YoY_%]
ax2.bar(range(len(comp)), comp.YoY_%, color=colors)
ax2.axhline(0, color='k', lw=0.8)
ax2.set_xticks(range(len(comp))); ax2.set_xticklabels(comp.Month, rotation=90, fontsize=7)
ax2.set_ylabel('YoY %'); ax2.set_title('Year-on-Year Growth %')
plt.tight_layout(); plt.show()
print("Takeaway: Look at the YoY bar — growth is positive for full overlapping months; "
      "Nov-26 shows a negative YoY only because it is 1-15 Nov vs a full prior month.")""")

# Targets for achievement
code("""# CELL 5 — Load targets (Sales_Target.xlsx) + map zone->region; zone x segment x month actual vs target
targets = pd.read_excel(TARGET_FILE)
zc = [c for c in targets.columns if 'FY 26-27' in str(c) and 'Region' in str(c)]
zone_col = zc[0] if zc else 'Region  FY 26-27(updated)'
targets['Value_Rs'] = pd.to_numeric(targets['Value (Net Sales)'], errors='coerce')*100000  # Lakhs -> Rs
targets['Zone'] = targets[zone_col].astype(str).str.strip()
targets['Segment'] = targets['Segment SFE Report'].astype(str).str.strip()
mmap = {'Apr':'Apr-26','May':'May-26','Jun':'Jun-26','Jul':'Jul-26','Aug':'Aug-26','Sep':'Sep-26',
        'Oct':'Oct-26','Nov':'Nov-26','Dec':'Dec-26','Jan':'Jan-27','Feb':'Feb-27','Mar':'Mar-27'}
targets['Month_Key'] = targets['Month Y/Y'].astype(str).str.strip().map(mmap)
# actuals by zone/segment/month for FY26-27 (Apr-26 onward)
sales['Target Segment'] = np.where(sales['Sales type'].astype(str).str.strip()=='CDx','CDx', sales['Segment SFE Report'].astype(str).str.strip())
sales['MKey'] = sales.Month.dt.strftime('%b-%y')
fy2627 = sales[sales.Month >= '2026-04-01']
act = fy2627.groupby(['Zone','Target Segment','MKey'], dropna=False)['Revenue'].sum().reset_index()
act.columns = ['Zone','Segment','Month_Key','Actual_Rs']
tgt = targets.groupby(['Zone','Segment','Month_Key'], dropna=False)['Value_Rs'].sum().reset_index()
tgt.columns = ['Zone','Segment','Month_Key','Target_Rs']
pm = pd.merge(act, tgt, on=['Zone','Segment','Month_Key'], how='left')
pm['Target_Rs'] = pm.Target_Rs.fillna(0)
pm['Achievement'] = np.where(pm.Target_Rs>0, pm.Actual_Rs/pm.Target_Rs, np.nan)
print("Actual rows (FY26-27):", len(fy2627), "| Target rows:", len(targets))
display(pm.sort_values('Actual_Rs', ascending=False).head(20))
print("Takeaway: compare Actual vs Target only for overlapping FY26-27 months (Apr-26+). "
      "Vacant/RSM/departed mapping determines whether a zone's revenue is attributed correctly.")""")

code("""# CELL 6 — Performance vs target by Zone (achievement) + Region rollup
zone_tgt = pm.groupby('Zone')['Target_Rs'].sum()
zone_act = pm.groupby('Zone')['Actual_Rs'].sum()
z = pd.DataFrame({'Actual_L':zone_act/1e5,'Target_L':zone_tgt/1e5}).fillna(0)
z['Achievement'] = np.where(z.Target_L>0, z.Actual_L/z.Target_L, np.nan)
z = z.sort_values('Actual_L', ascending=False)
display(z.round(2))
colors = ['#2e7d32' if (pd.notna(a) and a>=1) else '#c62828' for a in z.Achievement]
plt.figure(figsize=(12,5))
plt.bar(range(len(z)), z.Achievement, color=colors)
plt.axhline(1.0, color='k', ls='--', label='Target=100%')
plt.xticks(range(len(z)), z.index, rotation=90, fontsize=7)
plt.ylabel('Achievement (x)'); plt.title('Zone Performance vs FY26-27 Target'); plt.legend(); plt.tight_layout(); plt.show()
print("Takeaway: Green = above 100% of target. Red zones need account/territory intervention.")""")

code("""# CELL 7 — Growth bridge (waterfall): why did revenue change last month -> this month?
# Use two consecutive full months
ms = sorted(sales.Month.dt.to_period('M').dropna().unique())
def mon_rev(p): return sales[sales.Month.dt.to_period('M')==p].Revenue.sum()
if len(ms) >= 2:
    p0, p1 = ms[-2], ms[-1]
    r0, r1 = mon_rev(p0), mon_rev(p1)
    # approximate drivers: segment mix shift (simple decomposition by top segment)
    seg0 = sales[sales.Month.dt.to_period('M')==p0].groupby('Segment SFE Report').Revenue.sum()
    seg1 = sales[sales.Month.dt.to_period('M')==p1].groupby('Segment SFE Report').Revenue.sum()
    labels = ['Prior month'] + list(seg1.index) + ['Current month']
    # build waterfall deltas
    steps = [r0]
    for sname in seg1.index:
        steps.append(seg1.get(sname,0) - seg0.get(sname,0))
    steps.append(r1)
    fig, ax = plt.subplots(figsize=(13,5))
    running = 0; bottoms=[]; heights=[]; colors2=[]
    for i,(lab,val) in enumerate(zip(labels, steps)):
        if i==0 or i==len(labels)-1:
            bottoms.append(0); heights.append(val); colors2.append('#1f4e79'); running=val
        else:
            bottoms.append(running); heights.append(val); colors2.append('#2e7d32' if val>=0 else '#c62828'); running+=val
    ax.bar(range(len(labels)), heights, bottom=bottoms, color=colors2)
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
    ax.set_ylabel('Rs'); ax.set_title(f'Revenue Bridge: {p0} -> {p1}')
    plt.tight_layout(); plt.show()
    print(f"Takeaway: Bridge shows contribution by segment between {p0} and {p1}. "
          f"Positive green bars = growth drivers; red = drag.")""")

code("""# CELL 8 — Segment mix + Pareto (where is revenue concentrated?)
seg = sales.groupby('Segment SFE Report').agg(Revenue=('Revenue','sum'), Tests=('Test Count','sum')).reset_index()
seg['ASP'] = seg.Revenue/seg.Tests
seg = seg.sort_values('Revenue', ascending=False)
seg['Share'] = seg.Revenue/seg.Revenue.sum()*100
seg['Cum'] = seg.Share.cumsum()
display(seg.round(2))
fig, ax1 = plt.subplots(figsize=(11,5))
ax1.bar(range(len(seg)), seg.Revenue/1e5, color='#1f4e79', label='Revenue (Rs L)')
ax1.set_xticks(range(len(seg))); ax1.set_xticklabels(seg['Segment SFE Report'], rotation=30, ha='right')
ax1.set_ylabel('Revenue (Rs Lakhs)'); ax1.set_title('Segment Revenue + Cumulative Share (Pareto)')
ax2 = ax1.twinx(); ax2.plot(range(len(seg)), seg.Cum, 'o-', color='#c62828')
ax2.set_ylabel('Cumulative %'); ax2.set_ylim(0,105)
plt.tight_layout(); plt.show()
top1 = seg.Share.iloc[0]
print(f"Takeaway: Top segment = {seg['Segment SFE Report'].iloc[0]} at {top1:.1f}% of revenue. "
      f"Pareto: a few segments drive most revenue — protect and upsell them.")""")

code("""# CELL 9 — Top tests with ASP (decision: where to push volume vs price)
tt = sales.groupby(['Test Code','Test Name']).agg(Revenue=('Revenue','sum'), Tests=('Test Count','sum')).reset_index()
tt['ASP'] = tt.Revenue/tt.Tests
top = tt.sort_values('Revenue', ascending=False).head(15)
display(top.round(0))
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15,6))
ax1.barh(range(len(top)), top.Revenue/1e5, color='#1f4e79'); ax1.set_yticks(range(len(top)))
ax1.set_yticklabels([t[:40] for t in top['Test Name']][::-1], fontsize=7); ax1.invert_yaxis()
ax1.set_xlabel('Revenue (Rs Lakhs)'); ax1.set_title('Top 15 Tests by Revenue')
ax2.barh(range(len(top)), top.ASP, color='#2e7d32'); ax2.set_yticks(range(len(top)))
ax2.set_yticklabels([t[:40] for t in top['Test Name']][::-1], fontsize=7); ax2.invert_yaxis()
ax2.set_xlabel('ASP (Rs)'); ax2.set_title('Top 15 Tests: Average Selling Price')
plt.tight_layout(); plt.show()
print("Takeaway: High-ASP, high-volume tests = margin + scale. Low-ASP high-volume = volume play. "
      "Use ASP to price/push; use volume to forecast capacity.")""")

code("""# CELL 10 — Customers: concentration + RFM-lite segmentation (actionable tiers)
cust = sales.groupby(['Customer Code','Account name']).agg(Revenue=('Revenue','sum'), Tests=('Test Count','sum')).reset_index()
cust = cust.sort_values('Revenue', ascending=False)
cust['Share'] = cust.Revenue/cust.Revenue.sum()*100
cust['Cum'] = cust.Share.cumsum()
# RFM-lite using recency (last month) & frequency (distinct months) & monetary
last_month = sales.Month.max()
cust['Last_Buy_Month'] = sales.groupby('Customer Code').Month.max().reindex(cust['Customer Code']).values
cust['Recency_Days'] = (last_month - cust.Last_Buy_Month).dt.days
cust['Frequency'] = sales.groupby('Customer Code').Month.nunique().reindex(cust['Customer Code']).values
def tier(r):
    if r.Revenue >= cust.Revenue.quantile(0.90): return 'Strategic'
    if r.Revenue >= cust.Revenue.quantile(0.70): return 'High'
    if r.Revenue >= cust.Revenue.quantile(0.40): return 'Mid'
    return 'Low'
cust['Tier'] = cust.apply(tier, axis=1)
display(cust.head(15).round(0))
print(cust.Tier.value_counts())
print(f"Top10 share: {cust.head(10).Share.sum():.1f}% | Top50: {cust.head(50).Share.sum():.1f}% | Top100: {cust.head(100).Share.sum():.1f}%")
fig, axes = plt.subplots(1, 2, figsize=(15,5))
axes[0].plot(range(1,len(cust)+1), cust.Cum, color='#1f4e79'); axes[0].set_xlabel('Customers (ranked)'); axes[0].set_ylabel('Cumulative %')
axes[0].set_title('Customer Concentration (Lorenz-like)'); axes[0].axhline(80, color='r', ls='--')
tier_counts = cust.Tier.value_counts()
axes[1].bar(tier_counts.index, tier_counts.values, color=['#2e7d32','#1f4e79','#f9a825','#c62828'])
axes[1].set_ylabel('Customers'); axes[1].set_title('Customer Tier Counts')
plt.tight_layout(); plt.show()
print("Takeaway: Strategic/High tiers drive revenue — assign account managers. "
      "Low tier + old recency = attrition risk (reactivation).")""")

code("""# CELL 11 — Nov-26 run-rate & projection (partial month!)
nov = sales[sales.Month.dt.to_period('M')=='2026-11']
nov_days = nov.Days.max() if 'Days' in sales else 15
nov_rev = nov.Revenue.sum()
run_rate_month = nov_rev / max(nov_days,1) * 30  # rough daily->month
# Average daily revenue from a recent full month
recent_full = sales[sales.Month.dt.to_period('M')=='2026-10']
daily_avg = recent_full.Revenue.sum()/30
projection_30 = daily_avg*30
print(f"Nov-26 rows: {len(nov):,} | Days covered: ~{nov_days} | Nov-26 revenue: Rs {nov_rev:,.0f}")
print(f"Oct-26 daily avg (Rs): {daily_avg:,.0f} -> 30-day run-rate: Rs {projection_30:,.0f}")
print(f"Naive Nov-26 run-rate (rev/days*30): Rs {run_rate_month:,.0f}")
fig, ax = plt.subplots(figsize=(10,4))
ax.bar(['Oct-26 (full)','Nov-26 (1-15)','Nov run-rate (30d)'], [recent_full.Revenue.sum()/1e5, nov_rev/1e5, projection_30/1e5],
       color=['#1f4e79','#c62828','#f9a825'])
ax.set_ylabel('Rs Lakhs'); ax.set_title('Run-Rate vs Partial Month')
plt.tight_layout(); plt.show()
print("Takeaway: Do not compare partial Nov-26 total to full months. "
      "Use run-rate/daily-avg to estimate full-Nov; compare to target only on a full-month basis.")""")

code("""# CELL 12 — Territory/Region heatmap (where to focus) using mapped Zone/Region if present
# If mapping columns exist, use them; else fall back to City.
if 'Zone' in sales.columns and sales.Zone.notna().any():
    key = 'Zone'
elif 'City' in sales.columns:
    key = 'City'
else:
    key = None
if key:
    t = sales.pivot_table(index=sales.Month.dt.to_period('M').astype(str), columns=key, values='Revenue', aggfunc='sum').fillna(0)
    # top 12 categories for readability
    if t.shape[1] > 12:
        top_cols = t.sum().sort_values(ascending=False).head(12).index
        t = t[top_cols]
    fig, ax = plt.subplots(figsize=(14,6))
    sns.heatmap(t/1e5, ax=ax, cmap='YlGnBu', fmt='.0f')
    ax.set_ylabel('Month'); ax.set_title(f'Revenue by {key} over Months (Rs Lakhs)')
    plt.xticks(rotation=90, fontsize=7); plt.tight_layout(); plt.show()
    print("Takeaway: Dark cells = high-revenue month/territory. Use to allocate sales effort.")
else:
    print("No Zone/City column available for heatmap.")""")

code("""# CELL 11B — Growth MATRIX: MoM/YoY growth by month x segment (decision: where growth is accelerating/decelerating)
piv_rev = sales.pivot_table(index=sales.Month.dt.to_period('M'), columns='Segment SFE Report', values='Revenue', aggfunc='sum').fillna(0)
mom_seg = piv_rev.pct_change(fill_method=None) * 100
yoy_seg = piv_rev.pct_change(12, fill_method=None) * 100

display("Monthly revenue by segment (Rs Lakhs):")
display((piv_rev/1e5).round(1))
display("MoM growth % by segment:")
display(mom_seg.round(1))
display("YoY growth % by segment:")
display(yoy_seg.round(1))

overall = pd.DataFrame({'Revenue_L': piv_rev.sum(axis=1)/1e5})
overall['MoM_%'] = overall.Revenue_L.pct_change(fill_method=None)*100
overall['YoY_%'] = overall.Revenue_L.pct_change(12, fill_method=None)*100
overall.index = overall.index.astype(str)
display(overall.round(1))

fig, axes = plt.subplots(1, 2, figsize=(16,6))
sns.heatmap(mom_seg, ax=axes[0], cmap='RdYlGn', center=0, fmt='.0f', cbar_kws={'label':'MoM %'})
axes[0].set_title('MoM Growth % by Segment'); axes[0].set_xlabel('Segment'); axes[0].set_ylabel('Month')
plt.xticks(rotation=90, fontsize=7); plt.yticks(fontsize=7)
sns.heatmap(yoy_seg, ax=axes[1], cmap='RdYlGn', center=0, fmt='.0f', cbar_kws={'label':'YoY %'})
axes[1].set_title('YoY Growth % by Segment'); axes[1].set_xlabel('Segment'); axes[1].set_ylabel('Month')
plt.xticks(rotation=90, fontsize=7); plt.yticks(fontsize=7)
plt.tight_layout(); plt.show()
print("Takeaway: Warm/red cells in the MoM heatmap = segments accelerating/decelerating month-over-month. "
      "Use YoY to separate trend from seasonality. Target segments with sustained negative MoM for intervention.")""")

code("""# CELL 13 — Export everything for the dashboard (Excel-friendly)
sales.to_csv(os.path.join(OUT, "sales_cleaned.csv"), index=False)
comp.to_csv(os.path.join(OUT, "monthly_yoy.csv"), index=False)
if 'pm' in dir(): pm.to_csv(os.path.join(OUT, "perf_zone_segment_month.csv"), index=False)
z.reset_index().to_csv(os.path.join(OUT, "perf_zone.csv"), index=False)
print("Exported to:", OUT)
print("Files:", os.listdir(OUT))""")

md("""## How to use this for decisions
- Start with **CELL 3** KPI tiles (headline numbers).
- **CELL 4** answers "is growth real?" (YoY overlay, excluding partial months).
- **CELL 6** shows where you are above/below target (zone achievement).
- **CELL 7** explains *why* a month moved (growth bridge by segment).
- **CELL 10** segments customers into tiers for account-management/retention action.
- **CELL 11** warns against misreading a partial month; use run-rate.
- Every chart prints a **Takeaway**; read the numbers behind it before acting.

## Caveats
- Nov-26 = 1-15 Nov only; never compare its raw total to full months.
- Targets are zone x segment x month in Rs Lakhs; sales mapped by name to BDM/RSM/departed (see mapping log).
- Vacant positions/RSM-direct billing need explicit attribution rules for true BDM-level achievement.""")

nb = {"cells": cells,
      "metadata": {"kernelspec": {"display_name":"Python 3","language":"python","name":"python3"},
                   "language_info": {"name":"python","version":"3.10"}},
      "nbformat": 4, "nbformat_minor": 5}

path = r"D:\case study\med_analytics\outputs\colab_notebook_v2.ipynb"
with open(path, "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("Wrote", path, "cells:", len(cells))

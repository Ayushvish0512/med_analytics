# -*- coding: utf-8 -*-
"""State-level and ZBM-level performance vs target (FY 26-27 to date).
Targets rolled up from BDM target file; actuals from sales_cleaned by State/ZBM."""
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
DATA = REPO + r"\data"
os.makedirs(CHART, exist_ok=True)
plt.rcParams.update({'figure.dpi': 120, 'font.size': 11, 'figure.facecolor': 'white'})

# Actuals
sales = pd.read_csv(DATA + r"\sales_cleaned.csv", low_memory=False,
                  usecols=['Month Y/Y', 'Value (Net Sales)', 'Sales type', 'State', 'ZBM'])
sales = sales[sales['Sales type'].astype(str).str.upper() != 'CRN'].copy()
sales['Rev'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce').fillna(0)
# Exclude RUO from revenue performance (research-purpose only)
sales = sales[sales['Sales type'].astype(str).str.upper() != 'RUO'].copy()
sales['YM'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce').dt.strftime('%b-%y')

# Targets from BDM file (roll up by State / ZBM)
bdm = pd.read_csv(DATA + r"\bdm_targets_long.csv")
bdm = bdm[bdm['BDM Name'].notna()].copy()

def perf(dim):
    act = sales.groupby(dim)['Rev'].sum().reset_index().rename(columns={'Rev': 'Actual_Rs'})
    tgt = bdm.groupby(dim)['Target_Rs'].sum().reset_index().rename(columns={'Target_Rs': 'Target_Rs'})
    m = pd.merge(act, tgt, on=dim, how='left')
    m['Target_Rs'] = m['Target_Rs'].fillna(0)
    m['Achievement'] = np.where(m['Target_Rs'] > 0, m['Actual_Rs'] / m['Target_Rs'], np.nan)
    return m.sort_values('Actual_Rs', ascending=False)

st = perf('State')
zb = perf('ZBM')

def chart(df, dim, title, out):
    d = df.head(15)
    x = np.arange(len(d))
    fig, ax = plt.subplots(figsize=(15, 7))
    ax.bar(x - 0.2, d['Actual_Rs'] / 1e5, width=0.4, label='Actual', color='#1f4e79', alpha=0.9)
    ax.bar(x + 0.2, d['Target_Rs'] / 1e5, width=0.4, label='Target', color='#f0ad4e', alpha=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels([str(v)[:22] for v in d[dim]], rotation=30, ha='right', fontsize=10)
    ax.set_ylabel('Revenue (Rs Lakhs)', fontsize=12)
    ax.set_title(title, fontweight='bold', fontsize=14, pad=12)
    ax.grid(axis='y', alpha=0.3)
    ax.legend(fontsize=12)
    # achievement labels
    for i, (a, t, ach) in enumerate(zip(d['Actual_Rs'] / 1e5, d['Target_Rs'] / 1e5, d['Achievement'])):
        if pd.notna(ach):
            ax.text(i, max(a, t) + 50, f'{ach:.2f}x', ha='center', fontsize=9,
                    color='#2e7d32' if ach >= 1 else '#c62828', fontweight='bold')
    plt.tight_layout()
    plt.savefig(out, bbox_inches='tight')
    plt.close()
    print('Saved:', out, os.path.getsize(out))

chart(st, 'State', 'State Performance vs Target — FY 26-27 to date (CRN/RUO excluded)', CHART + r"\state_performance.png")
chart(zb, 'ZBM', 'ZBM Performance vs Target — FY 26-27 to date (CRN/RUO excluded)', CHART + r"\zbm_performance.png")

# Save tables
st.to_csv(OUT + r"\state_performance.csv", index=False)
zb.to_csv(OUT + r"\zbm_performance.csv", index=False)
print('Saved CSVs.')
print('Done.')

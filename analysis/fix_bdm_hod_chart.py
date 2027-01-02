# -*- coding: utf-8 -*-
"""Regenerate bdm_hod_zbm_performance.png with corrections:
- FY 26-27 only (Apr-26 onward), excluding FY25-26 actuals
- Exclude RUO and CRN sales types
- HOD panel: top 5 (data has exactly 5 HODs), title says 5
- Show Actual/Target values and achievement on bars
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
OUT = REPO + r"\outputs"
DATA = REPO + r"\data"
CHART = OUT + r"\charts\Executive"
os.makedirs(CHART, exist_ok=True)
plt.rcParams.update({'figure.dpi': 120, 'font.size': 10})

fact = pd.read_csv(OUT + r"\fact_sales.csv", low_memory=False,
                  usecols=['Employee Code', 'Month Y/Y', 'Value (Net Sales)', 'Sales type'])
fact['Month'] = pd.to_datetime(fact['Month Y/Y'], errors='coerce')
fact['Revenue'] = pd.to_numeric(fact['Value (Net Sales)'], errors='coerce').fillna(0)
dim = pd.read_csv(OUT + r"\dim_employee.csv",
                 usecols=['Employee Code', 'BDM Name', 'HOD', 'ZBM'])
fact = fact.merge(dim, on='Employee Code', how='left')

# FY 26-27 only (Apr-26 onward); exclude RUO and CRN
f27 = fact[fact['Month'] >= '2026-04-01'].copy()
core = f27[~f27['Sales type'].isin(['RUO', 'CRN'])].copy()

bdm = pd.read_csv(DATA + r"\bdm_targets_long.csv")
bdm = bdm[bdm['BDM Name'].notna()].copy()

def L(x):
    return x / 1e5

def labelled_hbar(ax, df, name_col, actual_col, target_col, color, fontsize, label_fs):
    y = np.arange(len(df))
    ax.barh(y - 0.2, L(df[actual_col]), height=0.4, label='Actual', color=color, alpha=0.9)
    ax.barh(y + 0.2, L(df[target_col]), height=0.4, label='Target', color='#f0ad4e', alpha=0.9)
    ax.set_yticks(y)
    ax.set_yticklabels([str(n)[:28] for n in df[name_col]], fontsize=fontsize)
    ax.invert_yaxis()
    ax.set_xlabel('Revenue (Rs Lakhs)', fontsize=11)
    ax.grid(axis='x', alpha=0.3)
    xmax = max(L(df[actual_col]).max(), L(df[target_col]).max())
    ax.set_xlim(0, xmax * 1.32)
    for yi, (a, t) in enumerate(zip(df[actual_col], df[target_col])):
        ax.text(L(a), yi - 0.2, f'{L(a):,.0f}', va='center', ha='left', fontsize=label_fs)
        ax.text(L(t), yi + 0.2, f'{L(t):,.0f}', va='center', ha='left', fontsize=label_fs)
        ach = a / t if t else np.nan
        ax.text(xmax * 1.30, yi, f'Ach {ach:.1%}', va='center', ha='right',
                fontsize=label_fs + 0.5, fontweight='bold', color='#333333')

# BDM panel
bdm_act = core.groupby([core['Month'].dt.strftime('%b-%y'), 'BDM Name'])['Revenue'].sum().reset_index()
bdm_act.columns = ['Month_Key', 'BDM Name', 'Actual_Rs']
bdm['BDM Name'] = bdm['BDM Name'].fillna('RSM/Direct (unmapped)')
bdm_t = bdm.groupby(['BDM Name', 'Month_Key'], as_index=False)['Target_Rs'].sum()
bdm_m = pd.merge(bdm_act, bdm_t, on=['BDM Name', 'Month_Key'], how='left')
bdm_m['Target_Rs'] = bdm_m['Target_Rs'].fillna(0)
bdm_sum = bdm_m.groupby('BDM Name', as_index=False).agg(Actual_Rs=('Actual_Rs', 'sum'),
                                                        Target_Rs=('Target_Rs', 'sum'))
bdm_sum = bdm_sum[bdm_sum['Target_Rs'] > 0].sort_values('Target_Rs', ascending=False).head(15)

# HOD panel
bdm_h = bdm.groupby(['HOD', 'Month_Key'], as_index=False)['Target_Rs'].sum()
core['HOD'] = core['HOD'].fillna('Unmapped')
hod_act = core.groupby([core['Month'].dt.strftime('%b-%y'), 'HOD'])['Revenue'].sum().reset_index()
hod_act.columns = ['Month_Key', 'HOD', 'Actual_Rs']
hod_m = pd.merge(hod_act, bdm_h, on=['HOD', 'Month_Key'], how='left')
hod_m['Target_Rs'] = hod_m['Target_Rs'].fillna(0)
hod_sum = hod_m.groupby('HOD', as_index=False).agg(Actual_Rs=('Actual_Rs', 'sum'),
                                                   Target_Rs=('Target_Rs', 'sum'))
hod_sum = hod_sum[hod_sum['Target_Rs'] > 0].sort_values('Target_Rs', ascending=False).head(5)

fig, axes = plt.subplots(1, 2, figsize=(18, 8))
labelled_hbar(axes[0], bdm_sum, 'BDM Name', 'Actual_Rs', 'Target_Rs', '#1f4e79', 9, 7)
axes[0].set_title('Top 15 BDMs — Actual vs Target (FY 26-27 to date)', fontweight='bold', fontsize=13)
axes[0].legend(loc='lower right')

labelled_hbar(axes[1], hod_sum, 'HOD', 'Actual_Rs', 'Target_Rs', '#2e7d32', 11, 9)
axes[1].set_title('Top 5 HODs — Actual vs Target (BDM targets rolled up)', fontweight='bold', fontsize=13)
axes[1].legend(loc='lower right')

fig.text(0.5, 0.015,
         'FY 26-27 to date (Apr-26 onward) | RUO and CRN excluded from actuals | Targets from BDM file',
         ha='center', fontsize=10, style='italic')
fig.tight_layout(rect=[0, 0.03, 1, 1])
out = CHART + r"\bdm_hod_zbm_performance.png"
fig.savefig(out, facecolor='white')
plt.close(fig)
print('Saved', out, os.path.getsize(out))
print('BDM rows:', len(bdm_sum), 'HOD rows:', len(hod_sum))
print(hod_sum.to_string(index=False))
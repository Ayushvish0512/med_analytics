# -*- coding: utf-8 -*-
"""New vs recurring customer chart — proper split: first sale (new) vs repeat sales (recurring).
Shows unique customers, transaction counts, and revenue for each."""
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
fact = pd.read_csv(OUT_DIR + r"\fact_sales.csv", low_memory=False)
fact['Revenue'] = pd.to_numeric(fact['Value (Net Sales)'], errors='coerce').fillna(0)
fact['Month'] = pd.to_datetime(fact['Month Y/Y'], errors='coerce')

# Exclude CRN and RUO
exclude = ['CRN', 'RUO']
fact_f = fact[~fact['Sales type'].astype(str).str.upper().isin(exclude)].copy()

# ---------- CLASSIFY: New (first sale per customer) vs Recurring (repeat sales) ----------
fact_f = fact_f.sort_values(['Customer Code', 'Month'])
fact_f['Is_First_Sale'] = ~fact_f.duplicated(subset=['Customer Code'], keep='first')

# New = the first transaction for each customer
# Recurring = all subsequent transactions for the same customer
fact_f['Customer_Type'] = np.where(fact_f['Is_First_Sale'], 'New Customer (first sale)', 'Recurring Customer (repeat sale)')

# Summary
summary = fact_f.groupby('Customer_Type').agg(
    Rows=('Revenue', 'count'),
    Revenue=('Revenue', 'sum')
)
# Unique customers: for "New" it's distinct customers; for "Recurring" it's customers who have repeats
new_customers = fact_f[fact_f['Customer_Type'] == 'New Customer (first sale)']['Customer Code'].nunique()
# Recurring customers = customers with more than 1 row
cust_rows = fact_f.groupby('Customer Code').size()
recurring_customers = (cust_rows > 1).sum()

print("Summary:")
print(summary.to_string())
print(f"\nNew customers (first sale): {new_customers}")
print(f"Recurring customers (>1 row): {recurring_customers}")
print(f"Total unique customers: {new_customers}")

# Revenue split: new = sum of first sales, recurring = sum of all repeat sales
new_rev = fact_f[fact_f['Customer_Type'] == 'New Customer (first sale)']['Revenue'].sum()
recurring_rev = fact_f[fact_f['Customer_Type'] == 'Recurring Customer (repeat sale)']['Revenue'].sum()
print(f"\nNew customer revenue (first sales): Rs {new_rev:,.0f}")
print(f"Recurring customer revenue (repeat sales): Rs {recurring_rev:,.0f}")
print(f"Total: Rs {new_rev + recurring_rev:,.0f}")

# ---------- CHART ----------
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 7))

types = ['New Customer\n(first sale)', 'Recurring Customer\n(repeat sale)']
colors = ['#f57c00', '#1f4e79']

# (a) Unique customer count
# New: each customer has exactly 1 first sale -> 3,877 customers
# Recurring: same customers but counting those with repeats -> 3,874
ax1.bar(types, [new_customers, recurring_customers], color=colors, width=0.5, alpha=0.9)
ax1.set_ylabel('Unique Customers', fontsize=11)
ax1.set_title('Customer Count', fontweight='bold', fontsize=13)
ax1.grid(axis='y', alpha=0.3)
for i, v in enumerate([new_customers, recurring_customers]):
    ax1.text(i, v + 50, f'{v:,}', ha='center', fontsize=12, fontweight='bold')

# (b) Transaction row count
ax2.bar(types, [summary.loc['New Customer (first sale)', 'Rows'], summary.loc['Recurring Customer (repeat sale)', 'Rows']],
        color=colors, width=0.5, alpha=0.9)
ax2.set_ylabel('Transaction Rows', fontsize=11)
ax2.set_title('Transaction Count', fontweight='bold', fontsize=13)
ax2.grid(axis='y', alpha=0.3)
for i, v in enumerate([summary.loc['New Customer (first sale)', 'Rows'], summary.loc['Recurring Customer (repeat sale)', 'Rows']]):
    ax2.text(i, v + 5000, f'{v:,}', ha='center', fontsize=11, fontweight='bold')

# (c) Revenue
ax3.bar(types, [new_rev / 1e7, recurring_rev / 1e7], color=colors, width=0.5, alpha=0.9)
ax3.set_ylabel('Revenue (Rs Crore)', fontsize=11)
ax3.set_title('Revenue Generated', fontweight='bold', fontsize=13)
ax3.grid(axis='y', alpha=0.3)
for i, v in enumerate([new_rev / 1e7, recurring_rev / 1e7]):
    ax3.text(i, v + 1, f'Rs {v:,.2f} Cr', ha='center', fontsize=11, fontweight='bold')

fig.suptitle('New vs Recurring Customer Analysis (CRN and RUO excluded)', fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(CRN_DIR + r"\customer_acquisition_new_vs_recurring_v2.png", bbox_inches='tight')
plt.close()

# Save summary CSV
summary.to_csv(OUT_DIR + r"\customer_acquisition_summary.csv")
print("\nSaved: customer_acquisition_new_vs_recurring_v2.png")
print("Saved: customer_acquisition_summary.csv")
print("Done.")

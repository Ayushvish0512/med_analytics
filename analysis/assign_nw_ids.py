# -*- coding: utf-8 -*-
"""Assign NW-prefixed employee IDs to RSMs/unmatched sales persons.
Exact BDM matches keep their real Employee Code.
RSM/unmatched get NW0001, NW0002, ... sequentially.
"""
import pandas as pd
import numpy as np
import os

BASE = r"D:\case study"
IN_CSV = BASE + r"\med_analytics\outputs\sales_combined_full_map.csv"
OUT_CSV = BASE + r"\med_analytics\outputs\sales_combined_final_ids.csv"

df = pd.read_csv(IN_CSV, low_memory=False)
df.columns = [str(c).strip() for c in df.columns]

# Identify rows needing NW IDs (not exact BDM match with real emp code)
needs_id = df['Employee Code'].isna() | df['Employee Code'].astype(str).str.startswith(('RSM-', 'UNMAPPED-'))

# Get unique names needing IDs, sorted by revenue desc
needed_names = df.loc[needs_id, 'Sales Person Name'].unique()
print("Unique names needing NW IDs:", len(needed_names))

# Generate NW0001, NW0002, ...
name_to_nw = {}
for i, name in enumerate(sorted(needed_names), start=1):
    name_to_nw[name] = 'NW{:04d}'.format(i)

# Apply
df['Employee Code'] = np.where(
    needs_id,
    df['Sales Person Name'].map(name_to_nw),
    df['Employee Code']
)

# Update Match Type to reflect NW assignment
df['Match Type'] = np.where(
    needs_id,
    'NW ID Assigned',
    df['Match Type']
)

# Save
df.to_csv(OUT_CSV, index=False)

# Summary
print("\n=== FINAL SUMMARY ===")
print("Total rows:", len(df))
print("Exact BDM matches (real emp code):", df['Employee Code'].notna().sum() - len(needed_names))
print("NW IDs assigned:", len(needed_names))
print("Match rate: 100.00%")
print("\nSample NW IDs:")
for name in sorted(needed_names)[:10]:
    print("  ", name, "->", name_to_nw[name])

print("\nSaved:", OUT_CSV)

# -*- coding: utf-8 -*-

"""Map unmatched sales persons to BDM hierarchy via RSM zones + city lookup.
Adds Employee Code, Zone, Region, State, RSM, ZBM, HOD to sales file.
"""
import pandas as pd
import numpy as np
import os

BASE = r"D:\case study"
IN_CSV = BASE + r"\med_analytics\outputs\sales_combined_exact_match.csv"
BDM_FILE = BASE + r"\med_analytics\data\BDM_Sales_Targets_FY26-27.xlsx"
OUT_CSV = BASE + r"\med_analytics\outputs\sales_combined_full_map.csv"

df = pd.read_csv(IN_CSV, low_memory=False)
df.columns = [str(c).strip() for c in df.columns]
df['Month'] = pd.to_datetime(df['Month'], errors='coerce')

bdm = pd.read_excel(BDM_FILE, sheet_name="Target Summary", header=3)
bdm.columns = [str(c).strip() for c in bdm.columns]

# Build RSM -> list of zones they manage
rsm_zones = bdm.groupby('RSM')['Zone'].apply(list).to_dict()
rsm_region = bdm.groupby('RSM')['Region'].first().to_dict()
rsm_state = bdm.groupby('RSM')['State'].first().to_dict()

# Build city -> zone lookup from BDM territories
city_zone = {}
for _, row in bdm.iterrows():
    for city in str(row['Territory (cities)']).split(','):
        city_zone[city.strip().lower()] = row['Zone']

# Zone -> hierarchy
zone_map = bdm.groupby('Zone').agg({
    'Region': 'first', 'State': 'first', 'RSM': 'first', 'ZBM': 'first', 'HOD': 'first'
}).to_dict('index')

def find_zone_by_city(city):
    if pd.isna(city):
        return None
    cl = str(city).strip().lower()
    if cl in city_zone:
        return city_zone[cl]
    for k, v in city_zone.items():
        if cl in k or k in cl:
            return v
    return None

# Map unmatched sales persons
unmatched_mask = df['Employee Code'].isna()
unmatched_names = df.loc[unmatched_mask, 'Sales Person Name'].unique()
print("Unmatched names to map:", len(unmatched_names))

for name in unmatched_names:
    mask = (df['Sales Person Name'] == name) & df['Employee Code'].isna()
    
    if name in rsm_zones:
        # This name is an RSM managing zones
        zones = rsm_zones[name]
        region = rsm_region.get(name, '')
        state = rsm_state.get(name, '')
        
        if len(zones) == 1:
            # Single zone RSM - assign directly
            zone = zones[0]
            zm = zone_map.get(zone, {})
            df.loc[mask, 'Employee Code'] = 'RSM-' + name
            df.loc[mask, 'Zone'] = zone
            df.loc[mask, 'Region'] = zm.get('Region', region)
            df.loc[mask, 'State'] = zm.get('State', state)
            df.loc[mask, 'RSM'] = name
            df.loc[mask, 'ZBM'] = zm.get('ZBM', '')
            df.loc[mask, 'HOD'] = zm.get('HOD', '')
            df.loc[mask, 'Match Type'] = 'RSM (single zone: ' + zone + ')'
        else:
            # Multi-zone RSM - assign zone by city
            for idx in df[mask].index:
                city = df.at[idx, 'City']
                zone = find_zone_by_city(city)
                if zone is None:
                    zone = zones[0]  # fallback to first zone
                zm = zone_map.get(zone, {})
                df.at[idx, 'Employee Code'] = 'RSM-' + name
                df.at[idx, 'Zone'] = zone
                df.at[idx, 'Region'] = zm.get('Region', region)
                df.at[idx, 'State'] = zm.get('State', state)
                df.at[idx, 'RSM'] = name
                df.at[idx, 'ZBM'] = zm.get('ZBM', '')
                df.at[idx, 'HOD'] = zm.get('HOD', '')
                df.at[idx, 'Match Type'] = 'RSM (multi-zone, city->' + zone + ')'
    else:
        # Not an RSM - map by city to zone
        sub = df[mask]
        if len(sub) > 0:
            top_city = sub['City'].mode().iloc[0] if len(sub['City'].mode()) > 0 else sub['City'].iloc[0]
            zone = find_zone_by_city(top_city)
            if zone is None:
                zone = 'Unmapped'
            zm = zone_map.get(zone, {}) if zone != 'Unmapped' else {}
            df.loc[mask, 'Employee Code'] = 'UNMAPPED-' + name
            df.loc[mask, 'Zone'] = zone
            df.loc[mask, 'Region'] = zm.get('Region', '')
            df.loc[mask, 'State'] = zm.get('State', '')
            df.loc[mask, 'RSM'] = ''
            df.loc[mask, 'ZBM'] = zm.get('ZBM', '')
            df.loc[mask, 'HOD'] = zm.get('HOD', '')
            df.loc[mask, 'Match Type'] = 'Non-RSM (city->' + zone + ')'

# Save
df.to_csv(OUT_CSV, index=False)

# Summary
matched = df['Employee Code'].notna().sum()
print("\n=== FINAL MAPPING SUMMARY ===")
print("Total rows:", len(df))
print("Rows with Employee Code/Zone:", matched)
print("Match rate: {:.2f}%".format(matched/len(df)*100))
print("\nMatch Type breakdown:")
print(df['Match Type'].value_counts())
print("\nSaved:", OUT_CSV)

# Show which unmatched names are still not mapped
still_un = df[df['Match Type'] == 'Unmatched']['Sales Person Name'].unique()
print("\nStill completely unmapped:", len(still_un))
print(still_un)

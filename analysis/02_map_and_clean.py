"""
STEP 2: Build hierarchy mapping (BDM, RSM, departed staff) and clean sales data.
"""
import pandas as pd, os, glob
from difflib import get_close_matches

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
DATA = REPO + r"\data\Sales_Master_Apr25_to_Nov26"
OUT = REPO + r"\outputs"
os.makedirs(OUT, exist_ok=True)

print("=" * 70)
print("STEP 2: Load BDM target file and build mapping")
print("=" * 70)

# Load BDM target file (headers on row 4)
bdm = pd.read_excel(REPO + r"\data\BDM_Sales_Targets_FY26-27.xlsx", sheet_name="Target Summary", header=3)
bdm.columns = [str(c).strip() for c in bdm.columns]
print(f"BDM rows: {len(bdm)}")
print(f"Status: {bdm['Status (as of 15-Nov-26)'].value_counts().to_dict()}")

# Load sales combined (from step 1, or re-load)
sales = pd.read_csv(REPO + r"\data\sales_raw_combined.csv")
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
print(f"Sales rows: {len(sales)}")

# ---- Build name -> hierarchy mapping ----
mapping = {}

# 1. Direct BDM match (exclude vacant)
for _, r in bdm.iterrows():
    name = str(r['BDM Name']).strip()
    if name and name.lower() != 'vacant' and name not in mapping:
        mapping[name] = {
            'Zone': r['Zone'], 'Region': r['Region'], 'RSM': r['RSM'],
            'ZBM': r['ZBM'], 'HOD': r['HOD'], 'State': r['State'],
            'MatchType': 'Direct BDM'
        }

# 2. RSMs billing in own name (single zone)
for rsm, grp in bdm.groupby('RSM'):
    rsm = str(rsm).strip()
    zones = grp['Zone'].unique()
    if len(zones) == 1:
        mapping[rsm] = {
            'Zone': zones[0], 'Region': grp['Region'].iloc[0], 'RSM': rsm,
            'ZBM': grp['ZBM'].iloc[0], 'HOD': grp['HOD'].iloc[0], 'State': grp['State'].iloc[0],
            'MatchType': 'RSM (single zone)'
        }
    # multi-zone RSMs (e.g. Nidhi Sethi) handled by city later

# 3. City -> zone lookup from BDM territories
city_zone = {}
for _, r in bdm.iterrows():
    for city in str(r['Territory (cities)']).split(','):
        city_zone[city.strip().lower()] = r['Zone']

def find_zone_city(city):
    cl = str(city).strip().lower()
    if cl in city_zone:
        return city_zone[cl]
    for k, v in city_zone.items():
        if cl in k or k in cl:
            return v
    return None

# 4. Departed staff (not RSMs, not in BDM) -> map by top city
# Determine which sales persons are not in BDM names and not RSMs
bdm_names = set(bdm['BDM Name'].dropna().str.strip().unique())
rsm_names = set(bdm['RSM'].dropna().str.strip().unique())
all_names = set(sales['Sales Person Name'].dropna().unique())
unmapped = all_names - bdm_names - rsm_names
print(f"\nUnmapped sales persons: {len(unmapped)}")

# For each unmapped, find top city
departed_map = {}
for name in sorted(unmapped):
    sub = sales[sales['Sales Person Name'] == name]
    if len(sub) == 0:
        continue
    top_city = sub['City'].value_counts().index[0]
    zone = find_zone_city(top_city)
    if zone:
        subz = bdm[bdm['Zone'] == zone]
        mapping[name] = {
            'Zone': zone, 'Region': subz['Region'].iloc[0], 'RSM': subz['RSM'].iloc[0],
            'ZBM': subz['ZBM'].iloc[0], 'HOD': subz['HOD'].iloc[0], 'State': subz['State'].iloc[0],
            'MatchType': 'Departed (city->zone)'
        }
        departed_map[name] = {'top_city': top_city, 'zone': zone, 'rows': len(sub)}
    else:
        print(f"  WARNING: no zone for {name} (city={top_city})")

# 5. Nidhi Sethi (multi-zone RSM) - map by city
nidhi_mask = sales['Sales Person Name'] == 'Nidhi Sethi'
print(f"Nidhi Sethi rows: {nidhi_mask.sum()}")

print(f"\nTotal mapped names: {len(mapping)}")

# ---- Apply mapping to sales ----
def get_field(name, field):
    if name == 'Nidhi Sethi':
        return None
    info = mapping.get(name)
    if info and pd.notna(info.get(field)):
        return info[field]
    return None

for field in ['Zone','Region','RSM','ZBM','HOD','State','MatchType']:
    sales[field] = sales['Sales Person Name'].map(lambda n: get_field(n, field))

# 5. Multi-zone RSMs (Nidhi Sethi, Sanjay Jain, Faisal Negi, Senthil Jayaraman) - map by city
# These RSMs manage BDMs in multiple zones; assign zone per sale based on City.
multi_zone_rsms = ['Nidhi Sethi', 'Sanjay Jain', 'Faisal Negi', 'Senthil Jayaraman']

# Add these to the mapping dict (for the log) - will be overridden by city-based zone per sale
for rsm in multi_zone_rsms:
    if rsm not in mapping:
        rsm_zones = bdm[bdm['RSM'].astype(str).str.strip() == rsm]['Zone'].unique()
        if len(rsm_zones) > 0:
            mapping[rsm] = {
                'Zone': rsm_zones[0], 'Region': bdm[bdm['Zone']==rsm_zones[0]]['Region'].iloc[0],
                'RSM': rsm, 'ZBM': bdm[bdm['Zone']==rsm_zones[0]]['ZBM'].iloc[0],
                'HOD': bdm[bdm['Zone']==rsm_zones[0]]['HOD'].iloc[0],
                'State': bdm[bdm['Zone']==rsm_zones[0]]['State'].iloc[0],
                'MatchType': 'RSM (multi-zone)'
            }

# Build a city->zone lookup with multi-zone RSM fallback
# For multi-zone RSMs, use the zone that contains the city.
# If city not found, fall back to the RSM's most common zone or first zone.
# For multi-zone RSMs, use the zone that contains the city.
# If city not found, fall back to the RSM's most common zone or first zone.

# Special: Senthil Jayaraman is departed (not RSM), map by city -> South-IV
# Sanjay Jain, Faisal Negi are RSMs; map by city among their zones.

# We'll handle all four by city using find_zone_city, but for RSM names we need
# the zone to be one of the zones they manage. find_zone_city returns the zone
# for the city from ANY BDM, which is correct for RSM territory.

# Apply multi-zone RSM mapping by city (same logic as Nidhi)
multi_mask = sales['Sales Person Name'].isin(multi_zone_rsms)
print(f"Multi-zone RSM rows: {multi_mask.sum()}")

for idx in sales[multi_mask].index:
    name = sales.at[idx, 'Sales Person Name']
    city = sales.at[idx, 'City']
    zone = find_zone_city(city)
    if zone is None:
        # fallback: use first zone for this RSM from BDM
        if name == 'Senthil Jayaraman':
            zone = 'South-IV'
        else:
            # find zones this RSM manages
            rsm_zones = bdm[bdm['RSM'].astype(str).str.strip() == name]['Zone'].unique()
            zone = rsm_zones[0] if len(rsm_zones) > 0 else None
    if zone is None:
        continue
    sub = bdm[bdm['Zone'] == zone]
    if len(sub) == 0:
        continue
    sales.at[idx, 'Zone'] = zone
    sales.at[idx, 'Region'] = sub['Region'].iloc[0]
    sales.at[idx, 'RSM'] = name
    sales.at[idx, 'ZBM'] = sub['ZBM'].iloc[0]
    sales.at[idx, 'HOD'] = sub['HOD'].iloc[0]
    sales.at[idx, 'State'] = sub['State'].iloc[0]
    sales.at[idx, 'MatchType'] = 'RSM (multi-zone, city-based)'

# Remove Nidhi special case from earlier loop (now handled above)
# Check remaining unmapped
remaining = sales[sales['Zone'].isna()]['Sales Person Name'].unique()
print(f"Remaining unmapped sales persons: {len(remaining)}", list(remaining)[:20])

# ---- Segment matching rule ----
sales['Target Segment'] = sales.apply(
    lambda r: 'CDx' if str(r['Sales type']).strip() == 'CDx' else str(r['Segment SFE Report']).strip(),
    axis=1
)
sales['Revenue'] = sales['Value (Net Sales)']

# ---- Save cleaned data ----
sales.to_csv(REPO + r"\data\sales_cleaned.csv", index=False)
print(f"\nSaved cleaned sales: {len(sales):,} rows")

# ---- Save mapping log ----
rev = sales.groupby('Sales Person Name')['Revenue'].sum().reset_index()
rev.columns = ['Sales Person Name', 'Total Revenue (Rs)']
map_df = pd.DataFrame.from_dict(mapping, orient='index')
map_df.index.name = 'Sales Person Name'
map_df = map_df.reset_index()
map_df = map_df.merge(rev, on='Sales Person Name', how='left')
map_df.to_csv(REPO + r"\data\mapping_log.csv", index=False)
print(f"Saved mapping log: {len(map_df)} rows")
print(map_df['MatchType'].value_counts())

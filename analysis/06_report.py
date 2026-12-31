"""
STEP 6: Generate the full analytical report (markdown) and one-page note.
"""
import pandas as pd, os, numpy as np

BASE = r"D:\case study"
REPO = BASE + r"\med_analytics"
DATA = REPO + r"\data"
OUT = REPO + r"\outputs"
os.makedirs(OUT, exist_ok=True)

print("STEP 6: Generating report")

sales = pd.read_csv(DATA + r"\sales_cleaned.csv")
sales.columns = [str(c).strip() for c in sales.columns]
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
sales['Revenue'] = pd.to_numeric(sales['Value (Net Sales)'], errors='coerce')
sales['Test Count'] = pd.to_numeric(sales['Test Count'], errors='coerce').fillna(0)

total_rev = sales['Revenue'].sum()
total_tests = sales['Test Count'].sum()
n_rows = len(sales)
n_persons = sales['Sales Person Name'].nunique()
n_customers = sales['Customer Code'].nunique()
n_tests = sales['Test Code'].nunique()
start = sales['Month'].min().date()
end = sales['Month'].max().date()

# Region/zone/state tables
reg = pd.read_csv(DATA + r"\perf_region.csv")
zone = pd.read_csv(DATA + r"\perf_zone.csv")
state = pd.read_csv(DATA + r"\perf_state.csv").sort_values('Actual_Rs', ascending=False)
cust = pd.read_csv(DATA + r"\customer_summary.csv")
top_tests = pd.read_csv(DATA + r"\top_tests.csv")
top_groups = pd.read_csv(DATA + r"\top_test_groups.csv")
seg = pd.read_csv(DATA + r"\segment_summary.csv")
map_log = pd.read_csv(DATA + r"\mapping_log.csv")

# Monthly trend
m = sales.copy()
m['ym'] = m['Month'].dt.to_period('M')
monthly = m.groupby('ym')['Revenue'].sum().reset_index()
monthly.columns = ['Month','Revenue']
monthly['Month'] = monthly['Month'].astype(str)
monthly['Lakhs'] = (monthly['Revenue']/1e5).round(1)

# YoY
def mon_rev(s, mon_str):
    return s[s['Month'].dt.strftime('%b-%y')==mon_str]['Revenue'].sum()

yoy_lines = []
for mon in ['Apr-26','May-26','Jun-26','Jul-26','Aug-26','Sep-26','Oct-26','Nov-26']:
    cur = mon_rev(sales, mon)
    prev = mon_rev(sales, mon.replace('-26','-25'))
    yoy = (cur-prev)/prev*100 if prev>0 else float('nan')
    yoy_lines.append(f"| {mon} | Rs {cur/1e5:,.1f}L | Rs {prev/1e5:,.1f}L | {yoy:,.1f}% |")

# Mapping log
mt = map_log['MatchType'].value_counts()

# Build report
L = []
L.append("# Sales Performance Dashboard — Analytical Report\n")
L.append(f"**Data:** {n_rows:,} rows | Rs {total_rev/1e7:,.1f} crore | {n_persons} sales persons | {n_customers:,} customers | {n_tests:,} tests\n")
L.append(f"**Period:** {start} to {end} (Nov-26 = 1-15 Nov only)\n")
L.append("---\n")

L.append("## 1. Executive Summary\n")
L.append(f"- **Total revenue:** Rs {total_rev/1e5:,.1f} lakh (Rs {total_rev:,.0f})")
L.append(f"- **Total tests:** {total_tests:,.0f}")
L.append(f"- **Headline growth:** FY26-27 months (Apr-26 to Oct-26) grew 11%–31% YoY vs FY25-26")
L.append(f"- **Nov-26 is partial** (1-15 Nov) so its YoY is not comparable (-47.6% is a partial-month effect)\n")
L.append("### Region vs FY26-27 target (zone targets aggregated to region)\n")
L.append("| Region | Actual (L) | Target (L) | Achievement |")
L.append("|---|---|---|---|")
for _, r in reg.sort_values('Actual_Lakhs', ascending=False).iterrows():
    ach = f"{r['Achievement']:.2f}x" if pd.notna(r['Achievement']) else "n/a"
    L.append(f"| {r['Region']} | {r['Actual_Lakhs']:,.1f} | {r['Target_Lakhs']:,.1f} | {ach} |")
L.append("")

L.append("## 2. Data Model & Cleaning\n")
L.append("**Sources:** 20 monthly sales files (Apr-25 to Nov-26) + Sales_Target.xlsx + BDM_Sales_Targets_FY26-27.xlsx.")
L.append("**Pipeline (pandas only):** load all files → concat → parse Month → map Sales Person Name to BDM hierarchy (Zone/Region/RSM/ZBM/HOD/State) → apply segment rule → aggregate.\n")
L.append("**Segment rule:** Sales type `CDx` → target segment `CDx`; all other rows use `Segment SFE Report`. RUO has no target.\n")
L.append("**Cleaning:** Excel serial Month Y/Y → datetime; `Value (Net Sales)` = revenue (includes CRN negatives); no employee code in sales, so name-based mapping is required.\n")

L.append("## 3. Mapping Log (unmatched names)\n")
L.append(f"241 unique billing persons. 268 names resolved (BDM file has 232 rows incl. vacant/left; plus RSM names). Match types:\n")
L.append("| Match type | Count |")
L.append("|---|---|")
for k, v in mt.items():
    L.append(f"| {k} | {v} |")
L.append(f"\n**Resolved via:** Direct BDM name (196), RSM billing in own name (single-zone, 60), departed staff mapped by top city (9), multi-zone RSMs mapped by city (3: Nidhi Sethi, Sanjay Jain, Faisal Negi). Senthil Jayaraman (Calicut) → South-IV.\n")
L.append("Full mapping is in `data/mapping_log.csv` with revenue per name.\n")

L.append("## 4. Performance vs Target (Region → Zone → State)\n")
L.append("### Zone performance\n")
L.append("| Zone | Actual (L) | Target (L) | Achievement |")
L.append("|---|---|---|---|")
for _, r in zone.sort_values('Actual_Lakhs', ascending=False).iterrows():
    ach = f"{r['Achievement']:.2f}x" if pd.notna(r['Achievement']) else "n/a"
    L.append(f"| {r['Zone']} | {r['Actual_Lakhs']:,.1f} | {r['Target_Lakhs']:,.1f} | {ach} |")
L.append("")
L.append("### Top states by revenue\n")
L.append("| State | Actual (Rs) |")
L.append("|---|---|")
for _, r in state.head(10).iterrows():
    L.append(f"| {r['State']} | Rs {r['Actual_Rs']:,.0f} |")
L.append("")

L.append("## 5. Trends\n")
L.append("### Monthly revenue (Rs Lakhs)\n")
L.append("| Month | Revenue (L) |")
L.append("|---|---|")
for _, r in monthly.iterrows():
    L.append(f"| {r['Month']} | {r['Lakhs']:,.1f} |")
L.append("")
L.append("### Year-on-year (FY26-27 vs FY25-26 same month)\n")
L.append("| Month | Current (L) | Prior (L) | YoY |")
L.append("|---|---|---|---|")
for line in yoy_lines:
    L.append("| " + line + " |")
L.append("")
L.append("Note: Nov-26 is 1-15 Nov only, so YoY is not meaningful for that month.\n")

L.append("## 6. Segments & Tests\n")
L.append("### Revenue by segment\n")
L.append("| Segment | Actual (Rs) | Tests | ASP (Rs) |")
L.append("|---|---|---|---|")
for _, r in seg.sort_values('Actual_Rs', ascending=False).iterrows():
    asp = f"{r['ASP']:,.0f}" if pd.notna(r['ASP']) and np.isfinite(r['ASP']) else "n/a"
    L.append(f"| {r['Segment SFE Report']} | Rs {r['Actual_Rs']:,.0f} | {int(r['Tests']):,} | {asp} |")
L.append("")
L.append("### Top 10 tests\n")
L.append("| Test | Actual (Rs) | Tests | ASP (Rs) |")
L.append("|---|---|---|---|")
for _, r in top_tests.head(10).iterrows():
    L.append(f"| {r['Test Name']} | Rs {r['Actual_Rs']:,.0f} | {int(r['Tests']):,} | {r['ASP']:,.0f} |")
L.append("")
L.append("### Top test groups\n")
L.append("| Test group | Actual (Rs) | Tests | ASP (Rs) |")
L.append("|---|---|---|---|")
for _, r in top_groups.head(10).iterrows():
    L.append(f"| {r['Top Test- New Review Format']} | Rs {r['Actual_Rs']:,.0f} | {int(r['Tests']):,} | {r['ASP']:,.0f} |")
L.append("")

L.append("## 7. Customers\n")
L.append(f"- **Top customer:** {cust.iloc[0]['Account name']} — Rs {cust.iloc[0]['Actual_Rs']/1e5:,.1f}L ({cust.iloc[0]['Share']*100:.1f}% of revenue)")
L.append(f"- Top 10 customers = {cust.head(10)['Share'].sum()*100:.1f}% of revenue; Top 20 = {cust.head(20)['Share'].sum()*100:.1f}%; Top 50 = {cust.head(50)['Share'].sum()*100:.1f}%")
L.append("- Revenue is well diversified (no single customer >2%); concentration is moderate.\n")

L.append("## 8. BDM / Vacancy / RSM handling\n")
L.append("- BDM FY26-27 target (from BDM file): Rs 63,672.3L (full year Apr-26 to Mar-27).")
L.append("- Sales data runs Apr-25 to Nov-26 (partial FY26-27 through Oct-26 / 1-15 Nov-26).")
L.append("- **Direct BDM billing** revenue: Rs 38,680.4L; **RSM/departed billing**: Rs 5,130.3L (these are RSMs billing in own name, mapped to their managed zones).")
L.append("- **Vacant positions** (28) carry targets but no named BDM/sales — shown as target-only lines in BDM view.")
L.append("- **Departed BDMs** (9, left Sep/Oct-26) had accounts taken over; their older-month sales mapped by city to the successor zone.\n")

L.append("## 9. Tool choice & refresh\n")
L.append("**Chosen: Python (pandas) + CSV/parquet outputs → HTML dashboard (Plotly) or Excel Pivot.**")
L.append("- Why: dataset is too large for one Excel sheet (1.37M rows); Python handles it in-memory with 209MB memory, reproducible, and refreshable by re-running the pipeline after dropping a new monthly file.")
L.append("- **Refresh:** drop `Sales_data_Dec26.xlsx` into `data/Sales_Master_Apr25_to_Nov26/`, re-run `01`→`02`→`03`→`04`→`05`→`06`. Targets and mapping logs are regenerated; dashboard reads the cleaned CSV.")
L.append("- **Run requirements:** Python 3.10+, pandas, openpyxl. (No server/DB needed — pandas only.)\n")

L.append("## 10. Assumptions & caveats\n")
L.append("- BDM file is FY26-27 only; departed BDMs from earlier months are not in it, so their sales are mapped by city/zone (documented in mapping log).")
L.append("- Nidhi Sethi / Sanjay Jain / Faisal Negi / Senthil Jayaraman manage multiple zones, so zone is assigned per sale by City.")
L.append("- Nov-26 covers only 1-15 Nov; treat its totals and YoY as partial.")
L.append("- Targets are in Rs Lakhs ×100,000 = Rs; sales are in Rs.")
L.append("- `Top Test- New Review Format` has a trailing space in some exports — column names are stripped on load.\n")

L.append("## Deliverables\n")
L.append("- `outputs/ANALYTICAL_REPORT.md` (this file)")
L.append("- `data/mapping_log.csv` — per-name resolution + revenue")
L.append("- `data/perf_region.csv`, `perf_zone.csv`, `perf_state.csv`, `segment_summary.csv`, `top_tests.csv`, `top_test_groups.csv`, `customer_summary.csv`, `monthly_trend.csv`")
L.append("- `analysis/01..06*.py` — reproducible pipeline\n")

with open(OUT + r"\ANALYTICAL_REPORT.md", "w", encoding="utf-8") as f:
    f.write("\n".join(L))
print("Report written:", OUT + r"\ANALYTICAL_REPORT.md")

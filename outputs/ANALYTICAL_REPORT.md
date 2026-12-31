# Sales Performance Dashboard — Analytical Report

**Data:** 1,370,166 rows | Rs 438.1 crore | 241 sales persons | 3,901 customers | 2,424 tests

**Period:** 2025-04-01 to 2026-11-01 (Nov-26 = 1-15 Nov only)

---

## 1. Executive Summary

- **Total revenue:** Rs 43,810.7 lakh (Rs 4,381,067,138)
- **Total tests:** 1,365,166
- **Headline growth:** FY26-27 months (Apr-26 to Oct-26) grew 11%–31% YoY vs FY25-26
- **Nov-26 is partial** (1-15 Nov) so its YoY is not comparable (-47.6% is a partial-month effect)

### Region vs FY26-27 target (zone targets aggregated to region)

| Region | Actual (L) | Target (L) | Achievement |
|---|---|---|---|
| South | 22,270.3 | 15,830.4 | 1.41x |
| North | 10,100.0 | 7,214.4 | 1.40x |
| West | 5,071.4 | 3,874.8 | 1.31x |
| Pathology | 3,218.7 | 2,485.9 | 1.29x |
| East | 3,150.3 | 2,430.7 | 1.30x |

## 2. Data Model & Cleaning

**Sources:** 20 monthly sales files (Apr-25 to Nov-26) + Sales_Target.xlsx + BDM_Sales_Targets_FY26-27.xlsx.
**Pipeline (pandas only):** load all files → concat → parse Month → map Sales Person Name to BDM hierarchy (Zone/Region/RSM/ZBM/HOD/State) → apply segment rule → aggregate.

**Segment rule:** Sales type `CDx` → target segment `CDx`; all other rows use `Segment SFE Report`. RUO has no target.

**Cleaning:** Excel serial Month Y/Y → datetime; `Value (Net Sales)` = revenue (includes CRN negatives); no employee code in sales, so name-based mapping is required.

## 3. Mapping Log (unmatched names)

241 unique billing persons. 268 names resolved (BDM file has 232 rows incl. vacant/left; plus RSM names). Match types:

| Match type | Count |
|---|---|
| Direct BDM | 196 |
| RSM (single zone) | 60 |
| Departed (city->zone) | 9 |
| RSM (multi-zone) | 3 |

**Resolved via:** Direct BDM name (196), RSM billing in own name (single-zone, 60), departed staff mapped by top city (9), multi-zone RSMs mapped by city (3: Nidhi Sethi, Sanjay Jain, Faisal Negi). Senthil Jayaraman (Calicut) → South-IV.

Full mapping is in `data/mapping_log.csv` with revenue per name.

## 4. Performance vs Target (Region → Zone → State)

### Zone performance

| Zone | Actual (L) | Target (L) | Achievement |
|---|---|---|---|
| South-II | 7,149.6 | 4,562.7 | 1.57x |
| South-I | 6,098.6 | 4,531.2 | 1.35x |
| South-III Jithin | 3,948.4 | 2,666.0 | 1.48x |
| South-IV | 3,675.9 | 2,941.0 | 1.25x |
| West-III | 2,031.1 | 1,696.9 | 1.20x |
| North-II | 1,953.9 | 1,222.3 | 1.60x |
| North-III | 1,865.2 | 1,472.7 | 1.27x |
| North-VI | 1,857.9 | 1,273.0 | 1.46x |
| North-I | 1,689.7 | 1,404.4 | 1.20x |
| Pathology - Nidhi | 1,431.4 | 1,401.6 | 1.02x |
| North-IV | 1,411.5 | 956.7 | 1.48x |
| South-III Nithin | 1,397.8 | 1,129.4 | 1.24x |
| East-I | 1,388.4 | 1,078.1 | 1.29x |
| West-I | 1,322.8 | 908.6 | 1.46x |
| North-V | 1,294.3 | 865.2 | 1.50x |
| East-II | 884.7 | 708.0 | 1.25x |
| East-III | 877.2 | 644.6 | 1.36x |
| South Pathology - Venkatesh S | 839.0 | 498.8 | 1.68x |
| West-IV | 794.4 | 571.6 | 1.39x |
| Immuno - Deepa | 791.8 | 480.6 | 1.65x |
| West-II | 759.2 | 568.8 | 1.33x |
| Delhi Lab | 156.5 | 105.0 | 1.49x |
| West-V | 137.5 | 104.6 | 1.32x |
| New Team - Delhi NCR | 27.5 | 20.2 | 1.36x |
| West Mum New team | 26.3 | 24.4 | 1.08x |

### Top states by revenue

| State | Actual (Rs) |
|---|---|
| Tamil Nadu | Rs 701,355,819 |
| Karnataka | Rs 697,830,809 |
| AP/TS | Rs 534,624,534 |
| Delhi NCR | Rs 397,135,145 |
| Kerala | Rs 367,585,902 |
| West Bengal | Rs 227,310,226 |
| ROM | Rs 203,113,570 |
| Chandigarh | Rs 188,183,223 |
| Gujarat | Rs 185,792,786 |
| Uttar Pradesh | Rs 141,154,736 |

## 5. Trends

### Monthly revenue (Rs Lakhs)

| Month | Revenue (L) |
|---|---|
| 2025-04 | 1,890.1 |
| 2025-05 | 1,948.7 |
| 2025-06 | 1,796.3 |
| 2025-07 | 2,118.7 |
| 2025-08 | 2,098.2 |
| 2025-09 | 2,146.0 |
| 2025-10 | 2,102.5 |
| 2025-11 | 2,235.7 |
| 2025-12 | 2,172.9 |
| 2026-01 | 2,310.2 |
| 2026-02 | 2,339.9 |
| 2026-03 | 2,571.7 |
| 2026-04 | 2,246.7 |
| 2026-05 | 2,279.6 |
| 2026-06 | 2,345.2 |
| 2026-07 | 2,353.7 |
| 2026-08 | 2,545.5 |
| 2026-09 | 2,531.5 |
| 2026-10 | 2,606.9 |
| 2026-11 | 1,170.8 |

### Year-on-year (FY26-27 vs FY25-26 same month)

| Month | Current (L) | Prior (L) | YoY |
|---|---|---|---|
| | Apr-26 | Rs 2,246.7L | Rs 1,890.1L | 18.9% | |
| | May-26 | Rs 2,279.6L | Rs 1,948.7L | 17.0% | |
| | Jun-26 | Rs 2,345.2L | Rs 1,796.3L | 30.6% | |
| | Jul-26 | Rs 2,353.7L | Rs 2,118.7L | 11.1% | |
| | Aug-26 | Rs 2,545.5L | Rs 2,098.2L | 21.3% | |
| | Sep-26 | Rs 2,531.5L | Rs 2,146.0L | 18.0% | |
| | Oct-26 | Rs 2,606.9L | Rs 2,102.5L | 24.0% | |
| | Nov-26 | Rs 1,170.8L | Rs 2,235.7L | -47.6% | |

Note: Nov-26 is 1-15 Nov only, so YoY is not meaningful for that month.

## 6. Segments & Tests

### Revenue by segment

| Segment | Actual (Rs) | Tests | ASP (Rs) |
|---|---|---|---|
| Inherited | Rs 1,799,930,929 | 310,884 | 5,790 |
| Oncology | Rs 1,263,290,739 | 163,576 | 7,723 |
| Reproductive | Rs 995,389,899 | 319,562 | 3,115 |
| Path / Immu | Rs 261,488,512 | 556,604 | 470 |
| Infectious | Rs 48,612,837 | 14,540 | 3,343 |
| RUO | Rs 12,354,222 | 0 | n/a |

### Top 10 tests

| Test | Actual (Rs) | Tests | ASP (Rs) |
|---|---|---|---|
| Clinical Exome Sequencing | Rs 539,417,180 | 56,789 | 9,499 |
| Chromosomal Microarray | Rs 178,065,850 | 22,964 | 7,754 |
| Whole Genome Sequencing | Rs 138,448,243 | 10,435 | 13,268 |
| NIPT - Twin Pregnancy | Rs 135,107,587 | 21,903 | 6,168 |
| NIPT | Rs 124,395,700 | 18,638 | 6,674 |
| BRCA1/BRCA2 Testing | Rs 113,849,877 | 9,624 | 11,830 |
| Hereditary Cancer Panel - Comprehensive | Rs 111,228,784 | 9,039 | 12,305 |
| Maternal Serum Screening | Rs 84,506,900 | 118,848 | 711 |
| NIPT (EDTA Blood) | Rs 78,491,250 | 15,904 | 4,935 |
| Prenatal QF-PCR | Rs 61,577,170 | 6,577 | 9,363 |

### Top test groups

| Test group | Actual (Rs) | Tests | ASP (Rs) |
|---|---|---|---|
| Clinical Exome Sequencing | Rs 761,318,588 | 76,369 | 9,969 |
| NIPT | Rs 385,863,797 | 63,697 | 6,058 |
| Solid Tumour Mutation Testing | Rs 328,640,832 | 56,889 | 5,777 |
| Routine Pathology | Rs 298,639,903 | 564,382 | 529 |
| Hereditary Cancer Panels | Rs 190,544,617 | 19,739 | 9,653 |
| Chromosomal Microarray | Rs 178,065,850 | 22,964 | 7,754 |
| Whole Exome Sequencing | Rs 169,775,170 | 15,624 | 10,866 |
| Single Gene Testing | Rs 168,222,193 | 60,040 | 2,802 |
| Maternal Serum Screening | Rs 162,602,673 | 186,630 | 871 |
| Whole Genome Sequencing | Rs 159,244,945 | 11,576 | 13,756 |

## 7. Customers

- **Top customer:** Vashisht Nursing Home, Delhi — Rs 780.9L (1.8% of revenue)
- Top 10 customers = 11.1% of revenue; Top 20 = 16.7%; Top 50 = 27.7%
- Revenue is well diversified (no single customer >2%); concentration is moderate.

## 8. BDM / Vacancy / RSM handling

- BDM FY26-27 target (from BDM file): Rs 63,672.3L (full year Apr-26 to Mar-27).
- Sales data runs Apr-25 to Nov-26 (partial FY26-27 through Oct-26 / 1-15 Nov-26).
- **Direct BDM billing** revenue: Rs 38,680.4L; **RSM/departed billing**: Rs 5,130.3L (these are RSMs billing in own name, mapped to their managed zones).
- **Vacant positions** (28) carry targets but no named BDM/sales — shown as target-only lines in BDM view.
- **Departed BDMs** (9, left Sep/Oct-26) had accounts taken over; their older-month sales mapped by city to the successor zone.

## 9. Tool choice & refresh

**Chosen: Python (pandas) + CSV/parquet outputs → HTML dashboard (Plotly) or Excel Pivot.**
- Why: dataset is too large for one Excel sheet (1.37M rows); Python handles it in-memory with 209MB memory, reproducible, and refreshable by re-running the pipeline after dropping a new monthly file.
- **Refresh:** drop `Sales_data_Dec26.xlsx` into `data/Sales_Master_Apr25_to_Nov26/`, re-run `01`→`02`→`03`→`04`→`05`→`06`. Targets and mapping logs are regenerated; dashboard reads the cleaned CSV.
- **Run requirements:** Python 3.10+, pandas, openpyxl. (No server/DB needed — pandas only.)

## 10. Assumptions & caveats

- BDM file is FY26-27 only; departed BDMs from earlier months are not in it, so their sales are mapped by city/zone (documented in mapping log).
- Nidhi Sethi / Sanjay Jain / Faisal Negi / Senthil Jayaraman manage multiple zones, so zone is assigned per sale by City.
- Nov-26 covers only 1-15 Nov; treat its totals and YoY as partial.
- Targets are in Rs Lakhs ×100,000 = Rs; sales are in Rs.
- `Top Test- New Review Format` has a trailing space in some exports — column names are stripped on load.

## Deliverables

- `outputs/ANALYTICAL_REPORT.md` (this file)
- `data/mapping_log.csv` — per-name resolution + revenue
- `data/perf_region.csv`, `perf_zone.csv`, `perf_state.csv`, `segment_summary.csv`, `top_tests.csv`, `top_test_groups.csv`, `customer_summary.csv`, `monthly_trend.csv`
- `analysis/01..06*.py` — reproducible pipeline

# Sales Dashboard — Colab Notebook (Cell by Cell)
> Paste each cell into Colab (run top-to-bottom). pandas + matplotlib/seaborn.
> **Fast pipeline:** main Excel files stay in Google Drive; temp/cached data is written to a separate `output/` folder as Parquet. First run parses xlsx (calamine, fast); every later run loads Parquet in seconds.
> Set `BASE` to your Drive path. Data: 20 monthly sales files + 2 target files.
> **Fixes applied:** calamine installed in Cell 1; Cell 5 has no nested fences; continuous numbering 1–20; column names stripped to avoid the `'Top Test- New Review Format '` trailing-space trap.

```python
# CELL 1 — Setup (paths + install fast engine)
!pip install python-calamine -q
import os, glob, time
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
pd.set_option('display.max_columns', None)
sns.set_style('whitegrid')

BASE   = "/content/drive/MyDrive/Drive 2/case study"
DATA   = os.path.join(BASE, "Sales_Master_Apr25_to_Nov26")   # MAIN files (xlsx) live here
OUT    = os.path.join(BASE, "output")                        # SEPARATE output folder
TMP    = "/content/tmp"                                      # TEMP local scratch in Colab
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

print("MAIN (Drive, xlsx):", DATA)
print("OUTPUT (Drive, parquet/csv):", OUT)
print("TEMP (local /content):", TMP)
```

```python
# CELL 2 — Fast load (calamine) -> concat -> cache Parquet in output/
# First run parses xlsx; later runs load the cache in seconds.
files = sorted(glob.glob(os.path.join(DATA, "*.xlsx")))
files = [f for f in files if not os.path.basename(f).startswith("~$")]
print("Excel files found:", len(files))

PARQUET = os.path.join(OUT, "sales_combined.parquet")
if os.path.exists(PARQUET):
    sales = pd.read_parquet(PARQUET)
    print("Loaded cached Parquet:", len(sales))
else:
    sales = pd.concat([pd.read_excel(f, engine="calamine") for f in files], ignore_index=True)
    sales.to_parquet(PARQUET, index=False)
    print("Parsed and cached:", len(sales))

print("Rows:", f"{len(sales):,}", "| Columns:", sales.shape[1])
```

```python
# CELL 3 — (optional) per-file QA: schema + missing + duplicates for the first 3 files
# Slow (re-reads xlsx). Skip unless you need per-file checks.
for file in files[:3]:
    df = pd.read_excel(file, engine="calamine")
    print("\nFILE:", os.path.basename(file), "| Shape:", df.shape)
    print("Exact dups:", df.duplicated().sum())
    display(df.head(3))
```

```python
# CELL 4 — Missing values (on cached combined data)
miss = pd.DataFrame({
    "Missing": sales.isnull().sum(),
    "Missing %": (sales.isnull().mean()*100).round(2)
})
display(miss[miss['Missing']>0] if (miss['Missing']>0).any() else "No missing values")
```

```python
# CELL 5 — Duplicate analysis (3 parts in one cell): (a) business key, (b) exact, (c) why

# (a) BUSINESS KEY DUPLICATE ANALYSIS
KEY_COLUMNS = ["Sample ID", "Customer Code", "Test Code", "MPH code"]
combination_summary = (sales.groupby(KEY_COLUMNS, dropna=False).size().reset_index(name="Count"))
repeated_combinations = combination_summary[combination_summary["Count"] > 1].sort_values("Count", ascending=False)
print("Total records:", len(sales))
print("Unique combinations:", len(combination_summary))
print("Repeated combinations:", len(repeated_combinations))
print("Records in repeated combinations:", repeated_combinations["Count"].sum())
display(repeated_combinations.head(20))

# (b) EXACT DUPLICATE ANALYSIS (ALL columns identical)
exact_mask = sales.duplicated(keep="first")
exact_sum = exact_mask.sum()
all_duplicate_mask = sales.duplicated(keep=False)
all_duplicate_rows = sales[all_duplicate_mask]
print("\n" + "=" * 60)
print("EXACT DUPLICATE ANALYSIS")
print("=" * 60)
print(f"Total combined rows          : {len(sales):,}")
print(f"Unique rows                  : {len(sales.drop_duplicates()):,}")
print(f"Exact duplicate rows         : {exact_sum:,}")
print(f"Rows involved in duplicates  : {all_duplicate_mask.sum():,}")
print(f"Duplicate percentage         : {exact_sum / len(sales) * 100:.3f}%")
print("\nDefinition: Exact duplicates = ALL columns identical (ingest repeats,")
print("not necessarily duplicate real-world transactions).")
display(all_duplicate_rows.head(20))

# (c) WHY DUPLICATES EXIST — compare business-key vs exact
kb = sales[sales.duplicated(KEY_COLUMNS, keep=False)]
print("\nRows sharing a business key:", len(kb))
display(kb.sort_values(KEY_COLUMNS).head(20))
```

```python
# CELL 6 — Drop EXACT duplicates, strip column names, parse Month, save cleaned parquet
before = len(sales)
sales = sales.drop_duplicates()                 # drops only exact (all-column) duplicates
print(f"Rows before: {before:,} | after drop_duplicates: {len(sales):,} | removed: {before-len(sales):,}")

sales.columns = [str(c).strip() for c in sales.columns]   # fixes trailing spaces (e.g. 'Top Test- ... ')
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
print("Date range:", sales['Month'].min().date(), "to", sales['Month'].max().date())
print("Unique sales persons:", sales['Sales Person Name'].nunique())
print("Total revenue Rs:", f"{sales['Value (Net Sales)'].sum():,.0f}")

CLEAN = os.path.join(OUT, "sales_cleaned.parquet")
sales.to_parquet(CLEAN, index=False)
print("Saved cleaned parquet:", CLEAN)
```

```python
# CELL 7 — Monthly revenue trend
sales = pd.read_parquet(CLEAN)
monthly = sales.groupby(sales['Month'].dt.to_period('M'))['Value (Net Sales)'].sum().reset_index()
monthly.columns = ['Month','Revenue']
monthly['Month'] = monthly['Month'].astype(str)
monthly['Lakhs'] = monthly['Revenue']/1e5
display(monthly)
plt.figure(figsize=(12,5))
plt.bar(monthly['Month'], monthly['Lakhs'])
plt.title('Monthly Revenue (Rs Lakhs)'); plt.ylabel('Rs Lakhs'); plt.xticks(rotation=45); plt.tight_layout(); plt.show()
```

```python
# CELL 8 — Sales type mix (incl CRN negatives)
st = sales['Sales type'].value_counts()
print(st)
plt.figure(figsize=(10,4)); st.plot(kind='bar'); plt.title('Sales Type Count'); plt.tight_layout(); plt.show()
```

```python
# CELL 9 — Segment revenue & ASP
seg = sales.groupby('Segment SFE Report').agg(Revenue=('Value (Net Sales)','sum'), Tests=('Test Count','sum')).reset_index()
seg['ASP'] = seg['Revenue']/seg['Tests']
display(seg.sort_values('Revenue', ascending=False))
plt.figure(figsize=(10,4))
plt.bar(seg['Segment SFE Report'], seg['Revenue']/1e5)
plt.title('Revenue by Segment (Rs Lakhs)'); plt.xticks(rotation=45); plt.tight_layout(); plt.show()
```

```python
# CELL 10 — Top 15 tests by revenue
tt = sales.groupby(['Test Code','Test Name']).agg(Revenue=('Value (Net Sales)','sum'), Tests=('Test Count','sum')).reset_index()
tt['ASP'] = tt['Revenue']/tt['Tests']
top = tt.sort_values('Revenue', ascending=False).head(15)
display(top)
plt.figure(figsize=(12,6))
plt.barh(top['Test Name'][::-1], (top['Revenue']/1e5)[::-1])
plt.title('Top 15 Tests by Revenue (Rs Lakhs)'); plt.tight_layout(); plt.show()
```

```python
# CELL 11 — Top test groups (column stripped in Cell 6)
tg = sales.groupby('Top Test- New Review Format').agg(Revenue=('Value (Net Sales)','sum'), Tests=('Test Count','sum')).reset_index()
tg['ASP'] = tg['Revenue']/tg['Tests']
display(tg.sort_values('Revenue', ascending=False))
```

```python
# CELL 12 — Customers: top 15 & concentration
cust = sales.groupby(['Customer Code','Account name']).agg(Revenue=('Value (Net Sales)','sum'), Tests=('Test Count','sum')).reset_index()
cust = cust.sort_values('Revenue', ascending=False)
cust['Share'] = cust['Revenue']/cust['Revenue'].sum()
display(cust.head(15))
print("Top10 share:", f"{cust.head(10)['Share'].sum()*100:.1f}%")
print("Top50 share:", f"{cust.head(50)['Share'].sum()*100:.1f}%")
plt.figure(figsize=(10,4))
plt.plot(range(1, len(cust)+1), cust['Share'].cumsum()*100)
plt.title('Customer Cumulative Concentration'); plt.xlabel('Customers (ranked)'); plt.ylabel('Cumulative %'); plt.tight_layout(); plt.show()
```

```python
# CELL 13 — Correlation matrix (numeric columns)
num = sales.select_dtypes(include=[np.number])
corr = num.corr()
plt.figure(figsize=(12,9))
sns.heatmap(corr, annot=False, cmap='coolwarm', center=0)
plt.title('Correlation Matrix (numeric columns)'); plt.tight_layout(); plt.show()
print(corr['Value (Net Sales)'].sort_values(ascending=False).head(10))
```

```python
# CELL 14 — Value distribution & outliers
v = sales['Value (Net Sales)']
print("Describe:\n", v.describe())
print("Negative values (CRNs):", (v<0).sum(), "| Total negative Rs:", f"{v[v<0].sum():,.0f}")
plt.figure(figsize=(10,4))
plt.hist(v[v>0].clip(upper=v[v>0].quantile(0.99)), bins=100)
plt.title('Value Distribution (clipped at 99th pct)'); plt.tight_layout(); plt.show()
```

```python
# CELL 15 — Test count vs revenue relationship
plt.figure(figsize=(8,5))
plt.scatter(sales['Test Count'], sales['Value (Net Sales)'].clip(-1e6, 1e7), alpha=0.1, s=5)
plt.title('Test Count vs Value'); plt.xlabel('Test Count'); plt.ylabel('Value (Rs, clipped)'); plt.tight_layout(); plt.show()
```

```python
# CELL 16 — City top 15 by revenue
city = sales.groupby('City')['Value (Net Sales)'].sum().sort_values(ascending=False).head(15)
display(city)
plt.figure(figsize=(10,5))
plt.barh(city.index[::-1], (city/1e5)[::-1])
plt.title('Top 15 Cities by Revenue (Rs Lakhs)'); plt.tight_layout(); plt.show()
```

```python
# CELL 17 — Year / FY split
print(sales['Year'].value_counts())
plt.figure(figsize=(8,4)); sales['Year'].value_counts().plot(kind='bar'); plt.title('Rows by Year'); plt.tight_layout(); plt.show()
```

```python
# CELL 18 — Sales person: top 20 by revenue & count
sp = sales.groupby('Sales Person Name').agg(Revenue=('Value (Net Sales)','sum'), Tests=('Test Count','sum')).reset_index()
sp['ASP'] = sp['Revenue']/sp['Tests']
display(sp.sort_values('Revenue', ascending=False).head(20))
```

```python
# CELL 19 — Export cleaned data to output folder (CSV for Excel; parquet already cached)
sales.to_csv(os.path.join(OUT, "sales_cleaned.csv"), index=False)
print("Saved CSV:", os.path.join(OUT, "sales_cleaned.csv"), "| rows:", len(sales))
```

---

## File layout (main in Drive, temp/output separate)
- **MAIN (Drive):** `Sales_Master_Apr25_to_Nov26/*.xlsx` (read-only source)
- **OUTPUT (Drive, `output/`):** `sales_combined.parquet` (cache), `sales_cleaned.parquet`, `sales_cleaned.csv`
- **TEMP (Colab local `/content/tmp`):** scratch; deleted when runtime ends

## Notes for the interview
- **Speed:** `engine="calamine"` parses xlsx much faster than openpyxl; first run writes Parquet to `output/`, later runs load cached data in seconds. Temp files use local `/content/tmp`.
- **Duplicates:** business-key repeats (~1,018 combos) may be legitimate (same test billed multiple times per sample, differing Days/Value); exact duplicates (all 20 cols identical) are ingest repeats and are dropped. CRN negatives are legitimate credit notes, not duplicates.
- **Mapping:** sales files have no hierarchy; map `Sales Person Name` → BDM target file (direct BDM, RSMs billing in own name, departed staff by city, multi-zone RSMs by city). See `mapping_log.csv`.
- **Targets:** `Sales_Target.xlsx` is zone × segment × month in Rs Lakhs (×100,000 = Rs). Segment rule: Sales type `CDx` → segment `CDx`, else `Segment SFE Report`; RUO has no target.
- **Refresh:** drop `Sales_data_Dec26.xlsx` into the Drive folder, delete `output/sales_combined.parquet`, re-run from CELL 2.

# Sales Dashboard — Colab Notebook (Cell by Cell)
> Paste each cell into Colab (or run top-to-bottom). Uses pandas + matplotlib/seaborn.
> Set `BASE` to your Drive path. Data: 20 monthly sales files + 2 target files.

```python
# CELL 1 — Setup
import os, glob, numpy as np, pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
pd.set_option('display.max_columns', None)
sns.set_style('whitegrid')
BASE = "/content/drive/MyDrive/Drive 2/case study"
DATA = os.path.join(BASE, "Sales_Master_Apr25_to_Nov26")
OUT = os.path.join(BASE, "output")
os.makedirs(OUT, exist_ok=True)
print("Input:", DATA)
print("Output:", OUT)
```

```python
# CELL 2 — Load all files into a dict
files = sorted(glob.glob(os.path.join(DATA, "*.xlsx")))
files = [f for f in files if not os.path.basename(f).startswith("~$")]
frames = {}
for file in files:
    df = pd.read_excel(file)
    frames[os.path.basename(file)] = df
print("Files loaded:", len(frames))
print("Total rows:", sum(len(d) for d in frames.values()))
```

```python
# CELL 3 — Schema & sample per file 
for filename, df in frames.items():
    print("\n" + "="*70)
    print("FILE:", filename, "| Shape:", df.shape)
    print(df.dtypes)
    display(df.head(3))
```

```python
# CELL 4 — Missing values per file
for filename, df in frames.items():
    miss = pd.DataFrame({   
        "Missing": df.isnull().sum(),
        "Missing %": (df.isnull().mean()*100).round(2)
    })
    print("\nFile:", filename)
    display(miss[miss['Missing']>0] if (miss['Missing']>0).any() else "No missing values")
```

```python
# CELL 5 — Duplicate analysis (WHY duplicates exist)
for filename, df in frames.items():
    exact = df.duplicated().sum()
    # duplicates ignoring a likely unique key if present
    print(f"{filename}: rows={len(df):,} | exact dup rows={exact}")
print("\nNote: 'exact dup' = all 20 columns identical (same Sample ID + Days + Value).")
print("That indicates a billing-extract duplicate, not 2 real line items.")
```

```python
# CELL 6 — Inspect a duplicate example to confirm
df = frames["Sales_data_Apr25.xlsx"]
d = df[df.duplicated(keep=False)].sort_values(list(df.columns[:5]))
display(d.head(12))
```

```python
# CELL 7 — Combine all into one dataframe (drop exact duplicates)
sales = pd.concat(frames.values(), ignore_index=True)
before = len(sales)
sales = sales.drop_duplicates()
print(f"Rows before: {before:,} | after drop_duplicates: {len(sales):,} | removed: {before-len(sales):,}")
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
print("Date range:", sales['Month'].min().date(), "to", sales['Month'].max().date())
print("Unique sales persons:", sales['Sales Person Name'].nunique())
print("Total revenue Rs:", f"{sales['Value (Net Sales)'].sum():,.0f}")
```

```python
# CELL 8 — Monthly revenue trend
sales['Month'] = pd.to_datetime(sales['Month Y/Y'], errors='coerce')
monthly = sales.groupby(sales['Month'].dt.to_period('M'))['Value (Net Sales)'].sum().reset_index()
monthly.columns = ['Month','Revenue']
monthly['Month'] = monthly['Month'].astype(str)
monthly['Lakhs'] = monthly['Revenue']/1e5
display(monthly)
plt.figure(figsize=(12,5))
plt.bar(monthly['Month'], monthly['Lakhs'])
plt.title('Monthly Revenue (Rs Lakhs)')
plt.ylabel('Rs Lakhs'); plt.xticks(rotation=45); plt.tight_layout()
plt.show()
```

```python
# CELL 9 — Sales type mix (incl CRN negatives)
st = sales['Sales type'].value_counts()
print(st)
plt.figure(figsize=(10,4))
st.plot(kind='bar'); plt.title('Sales Type Count'); plt.tight_layout(); plt.show()
```

```python
# CELL 10 — Segment revenue & ASP
seg = sales.groupby('Segment SFE Report').agg(Revenue=('Value (Net Sales)','sum'), Tests=('Test Count','sum')).reset_index()
seg['ASP'] = seg['Revenue']/seg['Tests']
display(seg.sort_values('Revenue', ascending=False))
plt.figure(figsize=(10,4))
plt.bar(seg['Segment SFE Report'], seg['Revenue']/1e5)
plt.title('Revenue by Segment (Rs Lakhs)'); plt.xticks(rotation=45); plt.tight_layout(); plt.show()
```

```python
# CELL 11 — Top 15 tests by revenue
tt = sales.groupby(['Test Code','Test Name']).agg(Revenue=('Value (Net Sales)','sum'), Tests=('Test Count','sum')).reset_index()
tt['ASP'] = tt['Revenue']/tt['Tests']
top = tt.sort_values('Revenue', ascending=False).head(15)
display(top)
plt.figure(figsize=(12,6))
plt.barh(top['Test Name'][::-1], (top['Revenue']/1e5)[::-1])
plt.title('Top 15 Tests by Revenue (Rs Lakhs)'); plt.tight_layout(); plt.show()
```

```python
# CELL 12 — Top test groups
tg = sales.groupby('Top Test- New Review Format').agg(Revenue=('Value (Net Sales)','sum'), Tests=('Test Count','sum')).reset_index()
tg['ASP'] = tg['Revenue']/tg['Tests']
display(tg.sort_values('Revenue', ascending=False))
```

```python
# CELL 13 — Customers: top 15 & concentration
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
# CELL 14 — Correlation matrix (numeric columns)
num = sales.select_dtypes(include=[np.number])
corr = num.corr()
plt.figure(figsize=(12,9))
sns.heatmap(corr, annot=False, cmap='coolwarm', center=0)
plt.title('Correlation Matrix (numeric columns)'); plt.tight_layout(); plt.show()
print(corr['Value (Net Sales)'].sort_values(ascending=False).head(10))
```

```python
# CELL 15 — Value distribution & outliers
v = sales['Value (Net Sales)']
print("Describe:\n", v.describe())
print("Negative values (CRNs):", (v<0).sum(), "| Total negative Rs:", f"{v[v<0].sum():,.0f}")
plt.figure(figsize=(10,4))
plt.hist(v[v>0].clip(upper=v[v>0].quantile(0.99)), bins=100)
plt.title('Value Distribution (clipped at 99th pct)'); plt.tight_layout(); plt.show()
```

```python
# CELL 16 — Test count vs revenue relationship
plt.figure(figsize=(8,5))
plt.scatter(sales['Test Count'], sales['Value (Net Sales)'].clip(-1e6, 1e7), alpha=0.1, s=5)
plt.title('Test Count vs Value'); plt.xlabel('Test Count'); plt.ylabel('Value (Rs, clipped)'); plt.tight_layout(); plt.show()
```

```python
# CELL 17 — City top 15 by revenue
city = sales.groupby('City')['Value (Net Sales)'].sum().sort_values(ascending=False).head(15)
display(city)
plt.figure(figsize=(10,5))
plt.barh(city.index[::-1], (city/1e5)[::-1])
plt.title('Top 15 Cities by Revenue (Rs Lakhs)'); plt.tight_layout(); plt.show()
```

```python
# CELL 18 — Year / FY split
print(sales['Year'].value_counts())
plt.figure(figsize=(8,4))
sales['Year'].value_counts().plot(kind='bar'); plt.title('Rows by Year'); plt.tight_layout(); plt.show()
```

```python
# CELL 19 — Sales person: top 20 by revenue & count
sp = sales.groupby('Sales Person Name').agg(Revenue=('Value (Net Sales)','sum'), Tests=('Test Count','sum')).reset_index()
sp['ASP'] = sp['Revenue']/sp['Tests']
display(sp.sort_values('Revenue', ascending=False).head(20))
```

```python
# CELL 20 — Save cleaned combined data
sales.to_csv(os.path.join(OUT, "sales_cleaned.csv"), index=False)
print("Saved:", os.path.join(OUT, "sales_cleaned.csv"), "| rows:", len(sales))
```

---

## Notes for the interview
- **Duplicates:** `df.duplicated()` flags rows identical across ALL columns. In the raw extract, ~5–43 such rows per file are repeated billing lines (same Sample ID + Days + Value + MPH). They are ingest duplicates; dropping them prevents double-counting. Keep CRN negatives (they are legitimate credit notes, not duplicates).
- **Mapping:** sales files have no hierarchy; map `Sales Person Name` → BDM target file (direct BDM, RSMs billing in own name, departed staff by city, multi-zone RSMs by city). See `data/mapping_log.csv`.
- **Targets:** `Sales_Target.xlsx` is zone × segment × month in Rs Lakhs (×100,000 = Rs). Apply segment rule: Sales type `CDx` → segment `CDx`, else `Segment SFE Report`; RUO has no target.
- **Refresh:** drop `Sales_data_Dec26.xlsx` into the folder, re-run cells.

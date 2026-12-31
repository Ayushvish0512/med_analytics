import pandas as pd
df = pd.read_csv(r"D:\case study\med_analytics\data\sales_raw_combined.csv", nrows=5)
print(df['Month Y/Y'].dtype)
print(df['Month Y/Y'].head())
print(df['Year'].head())

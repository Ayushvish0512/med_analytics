import pandas as pd
import sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'D:\case study'
bdm = pd.read_excel(BASE + r'\med_analytics\data\BDM_Sales_Targets_FY26-27.xlsx', header=None)
print('Shape:', bdm.shape)
print()
print('Row 0 (first 5 cols):', bdm.iloc[0, :5].tolist())
print('Row 1 (first 5 cols):', bdm.iloc[1, :5].tolist())
print('Row 2 (first 5 cols):', bdm.iloc[2, :5].tolist())
print()
print('Row 2 all cols:')
for i, v in enumerate(bdm.iloc[2].tolist()):
    print(f'  {i}: [{repr(str(v))}]')
print()
print('Any NaN in row 2:', bdm.iloc[2].isna().sum())
print('Any duplicates in row 2:', bdm.iloc[2].duplicated().sum())

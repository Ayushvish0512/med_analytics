import pandas as pd
from difflib import SequenceMatcher

s = pd.read_csv(r'D:\case study\med_analytics\outputs\sales_combined_all.csv', low_memory=False)
s.columns = [str(c).strip() for c in s.columns]
b = pd.read_excel(r'D:\case study\med_analytics\data\BDM_Sales_Targets_FY26-27.xlsx', sheet_name='Target Summary', header=3)
b.columns = [str(c).strip() for c in b.columns]

sp = list(s['Sales Person Name'].dropna().unique())
bn = list(b['BDM Name'].dropna().unique())
match = set(sp) & set(bn)
unmatched = [n for n in sp if n not in match]

def ratio(a, bb):
    return SequenceMatcher(None, str(a).lower(), str(bb).lower()).ratio()

rev = s.groupby('Sales Person Name')['Value (Net Sales)'].sum()

print('=== UNAMATCHED SALES PERSONS (' + str(len(unmatched)) + ' names) ===')
for name in sorted(unmatched):
    scores = [(bdm, ratio(name, bdm)) for bdm in bn]
    scores.sort(key=lambda x: x[1], reverse=True)
    t0, t1, t2 = scores[0], scores[1], scores[2]
    print('{:<28} | Rev: {:>12,.0f} | Closest: {:<25} ({:.2f}) | {:<25} ({:.2f}) | {:<25} ({:.2f})'.format(
        name, rev.get(name, 0), t0[0], t0[1], t1[0], t1[1], t2[0], t2[1]))

print()
print('=== CLOSE MATCHES (similarity > 0.7) ===')
close = []
for name in unmatched:
    for bdm in bn:
        r = ratio(name, bdm)
        if r > 0.7:
            close.append((name, bdm, round(r, 2), rev.get(name, 0)))
close.sort(key=lambda x: -x[2])
if not close:
    print('None above 0.7 threshold')
for name, bdm, r, rev_amt in close:
    print('{:<28} ~ {:<28} similarity={} revenue={:,.0f}'.format(name, bdm, r, rev_amt))

print()
print('=== MEDIUM MATCHES (0.5 - 0.7) ===')
med = []
for name in unmatched:
    for bdm in bn:
        r = ratio(name, bdm)
        if 0.5 < r <= 0.7:
            med.append((name, bdm, round(r, 2), rev.get(name, 0)))
med.sort(key=lambda x: -x[2])
if not med:
    print('None in 0.5-0.7 range')
for name, bdm, r, rev_amt in med:
    print('{:<28} ~ {:<28} similarity={} revenue={:,.0f}'.format(name, bdm, r, rev_amt))

print()
print('=== LOW MATCHES (< 0.5) ===')
lo = []
for name in unmatched:
    for bdm in bn:
        r = ratio(name, bdm)
        if r <= 0.5:
            lo.append((name, bdm, round(r, 2), rev.get(name, 0)))
lo.sort(key=lambda x: -x[2])
count_lo = len(lo)
print('Total low-match pairs:', count_lo)

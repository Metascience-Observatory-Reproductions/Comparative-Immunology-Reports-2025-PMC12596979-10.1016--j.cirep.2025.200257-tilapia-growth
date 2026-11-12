"""Consistency checks on the published Growth sheet (mmc1_growth.csv) that need no generator,
plus one check on the lysozyme sheet (mmc2.xlsx, transcribed in screen/inputs/)."""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "mmc1_growth.csv", encoding="utf-8")))
GROUPS = ["Control", "AE", "GE", "GAF"]
col = lambda name: np.array([float(r[name]) for r in rows])
grp = np.array([r["Group"] for r in rows])
E, F, G, H = col("Initial_Weight_g"), col("WG_g"), col("Final_Weight_g"), col("Feed_Intake_g")
I, J, K, L = col("W1Feed_Intake_g"), col("14 d Feed_Intake_g"), col("%WG"), col("FCR")
by = {g: grp == g for g in GROUPS}

print("1. Table 2 recomputed from the sheet (mean ± SD, n per group):")
for g in GROUPS:
    m = by[g]
    print(f"   {g:8s} n={m.sum()}  WG (%) {K[m].mean():.2f} ± {K[m].std(ddof=1):.2f}"
          f"   FCR {L[m].mean():.2f} ± {L[m].std(ddof=1):.2f}")

print("2. One-way ANOVA across the four groups:")
for name, x in (("%WG", K), ("FCR", L), ("WG_g (grams)", F), ("Initial_Weight_g", E)):
    res = stats.f_oneway(*[x[by[g]] for g in GROUPS])
    print(f"   {name:18s} F = {res.statistic:.2f}, p = {res.pvalue:.3g}")

print("3. Weight gain in grams per group (mean ± SD, min-max):")
for g in GROUPS:
    m = by[g]
    print(f"   {g:8s} {F[m].mean():.3f} ± {F[m].std(ddof=1):.3f}  ({F[m].min():.2f}-{F[m].max():.2f})")
r_all = np.corrcoef(E, F)[0, 1]
r_within = [np.corrcoef(E[by[g]], F[by[g]])[0, 1] for g in GROUPS]
print(f"   correlation of weight gain with initial weight: r = {r_all:.3f} overall; "
      f"within groups {', '.join(f'{x:.3f}' for x in r_within)}")
print(f"   initial weight: {E.min():.2f}-{E.max():.2f} g, SD {E.std(ddof=1):.2f} g")

print("4. How the feed columns are built:")
d = np.abs(H - (1.3 * F - 6.5))
print(f"   Feed_Intake_g = 1.3 * WG_g - 6.5 in {np.sum(d < 1e-9)} of 240 rows (max deviation {d.max():.1e})")
d = np.abs(J - 0.7 * E)
print(f"   14 d Feed_Intake_g = 0.7 * Initial_Weight_g (5% of body weight x 14 days) in {np.sum(d < 1e-9)} of 240 rows")
d = np.abs(L - J / F)
print(f"   FCR = (14 d Feed_Intake_g) / WG_g in {np.sum(d < 1e-9)} of 240 rows")
d = np.abs(L - H / F)
print(f"   FCR = Feed_Intake_g / WG_g in {np.sum(d < 1e-9)} of 240 rows")
d = np.abs(G - E - F)
print(f"   WG_g = Final_Weight_g - Initial_Weight_g in {np.sum(d < 1e-9)} of 240 rows")

print("5. Fish with identical rows (initial weight, final weight, feed intake):")
seen = defaultdict(list)
for r in rows:
    seen[(r["Initial_Weight_g"], r["Final_Weight_g"], r["Feed_Intake_g"])].append(f"{r['Fish_ID']} (row {r['sheet_row']})")
dups = [v for v in seen.values() if len(v) > 1]
for v in dups:
    print("   " + " = ".join(v))
print(f"   {len(dups)} set(s) of identical rows")

print("6. Lysozyme sheet (mmc2.xlsx): identical 10-reading OD rows in different replicates:")
od = list(csv.DictReader(open(HERE / "screen/inputs/mmc2_lysozyme_od_columns.csv", encoding="utf-8")))
keyed = defaultdict(list)
for k, r in enumerate(od):
    keyed[tuple(v for c, v in r.items() if c != "sample")].append(f"{r['sample']} (reading row {k % 3 + 1})")
same = [v for v in keyed.values() if len(v) > 1]
for v in same:
    print("   " + " = ".join(v))
print(f"   {len(same)} pair(s) of identical rows among {len(od)}")
blocks = defaultdict(list)
for r in od:
    blocks[r["sample"]] += [v for c, v in r.items() if c != "sample"]
names = list(blocks)
for a in range(len(names)):
    for b in range(a + 1, len(names)):
        eq = sum(x == y for x, y in zip(blocks[names[a]], blocks[names[b]]))
        if eq >= 10:
            print(f"   replicates {names[a]} and {names[b]}: {eq} of {len(blocks[names[a]])} readings identical, in the same order")

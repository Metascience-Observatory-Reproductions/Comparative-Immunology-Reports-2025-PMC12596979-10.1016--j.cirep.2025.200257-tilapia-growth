"""Regenerate the Growth sheet of mmc1.xlsx (Supa-aksorn et al., Comparative Immunology Reports 9,
200257, 2025) and the growth columns of the paper's Table 2 with NumPy's legacy generator, seed 42.

Reads mmc1_growth.csv (the published sheet, transcribed), compares every numeric cell, writes
compare.csv and exits non-zero on any mismatch. NumPy only.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N_PER_GROUP = 60
GROUPS = ["Control", "AE", "GE", "GAF"]
WG_MEAN = [9.0, 9.5, 10.0, 10.5]          # weight-gain mean (g) per group, in sheet order

# --- the recipe ---------------------------------------------------------------------------
np.random.seed(42)
initial = np.random.uniform(10, 30, 4 * N_PER_GROUP)            # initial weight, 10-30 g

np.random.seed(42)                                               # reseeded: stream position 0 again
wg = np.concatenate([np.random.normal(m, 0.3, N_PER_GROUP) for m in WG_MEAN])   # weight gain

initial_r = np.round(initial, 2)                                 # stored to 2 decimals
wg_r = np.round(wg, 2)
final = initial_r + wg                                           # final weight = initial + gain
feed = 1.3 * wg_r - 6.5                                          # 'Feed_Intake_g', from the rounded gain

# the sheet's own formulas, applied to the stored (rounded) weights
final_r = initial_r + wg_r
w1 = initial_r * 5 / 100                                         # =E*5/100
d14 = w1 * 14                                                    # =I*14
pct_wg = ((final_r - initial_r) / initial_r) * 100               # =(((G-E)/E)*100)
fcr = d14 / (final_r - initial_r)                                # =J/F

# column -> (generated, kind); kind 'drawn' = rounded at the printed precision, 'formula' = exact
GEN = {
    "Initial_Weight_g": (initial, 0.005),
    "WG_g": (wg, 0.005),
    "Final_Weight_g": (final, 0.005),
    "Feed_Intake_g": (feed, None),
    "W1Feed_Intake_g": (w1, None),
    "14 d Feed_Intake_g": (d14, None),
    "%WG": (pct_wg, None),
    "FCR": (fcr, None),
}

# --- compare with the published sheet ------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "mmc1_growth.csv", encoding="utf-8")))
assert len(rows) == 240
tally = {c: 0 for c in GEN}
out = []
for i, r in enumerate(rows):
    rec = {"sheet_row": r["sheet_row"], "Group": r["Group"], "Fish_ID": r["Fish_ID"]}
    for col, (g, half_step) in GEN.items():
        pub, gen = float(r[col]), float(g[i])
        if half_step is not None:       # value typed or rounded at 2 decimals
            ok = abs(pub - gen) <= half_step + 1e-9 and abs(pub - round(gen, 2)) < 1e-9
        else:                           # derived value: equal up to floating-point noise
            ok = abs(pub - gen) <= 1e-9 * max(1.0, abs(pub))
        tally[col] += ok
        d = pub - gen
        rec[f"{col}_published"] = r[col]
        rec[f"{col}_generated"] = repr(gen)
        rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

# --- Table 2: WG (%) and FCR, mean +- SD per group (n = 60) -----------------------------------
TABLE2 = {   # as printed in the paper's Table 2
    "Control": ("51.23 ± 16.69", "1.51 ± 0.47"),
    "AE": ("53.00 ± 17.33", "1.45 ± 0.43"),
    "GE": ("57.28 ± 18.32", "1.35 ± 0.41"),
    "GAF": ("57.56 ± 19.37", "1.34 ± 0.39"),
}
t2_ok = 0
print("Table 2 (generated):")
for k, grp in enumerate(GROUPS):
    s = slice(k * N_PER_GROUP, (k + 1) * N_PER_GROUP)
    gen_pct = f"{pct_wg[s].mean():.2f} ± {pct_wg[s].std(ddof=1):.2f}"
    gen_fcr = f"{fcr[s].mean():.2f} ± {fcr[s].std(ddof=1):.2f}"
    print(f"  {grp:8s} WG (%) {gen_pct:15s} (printed {TABLE2[grp][0]})   FCR {gen_fcr} (printed {TABLE2[grp][1]})")
    for gen_s, pub_s in ((gen_pct, TABLE2[grp][0]), (gen_fcr, TABLE2[grp][1])):
        t2_ok += sum(a == b for a, b in zip(gen_s.split(" ± "), pub_s.split(" ± ")))
print()

pub = {c: np.array([float(r[c]) for r in rows]) for c in GEN}
print("Rounded vs unrounded inputs:")
print(f"  Feed_Intake_g from the unrounded gain: max deviation {np.abs(pub['Feed_Intake_g'] - (1.3 * wg - 6.5)).max():.4f}")
n_diff = np.sum(np.abs(np.round(initial + wg, 2) - pub["Final_Weight_g"]) > 1e-9)
print(f"  Final_Weight_g as round(unrounded initial + unrounded gain, 2): {n_diff} of 240 rows differ")
for c, k in (("W1Feed_Intake_g", 0.05), ("14 d Feed_Intake_g", 0.7)):
    print(f"  {c} from the unrounded initial weight: max deviation {np.abs(pub[c] - k * initial).max():.5f}")
print()
u45 = (initial[4:6] - 10) / 20
z45 = (wg[4:6] - 9.0) / 0.3
print(f"Draws 4 and 5 (Fish 5 and Fish 6): uniform {u45[0]:.8f}, {u45[1]:.8f}; "
      f"normal {z45[0]:.8f}, {z45[1]:.8f}\n")

for col in GEN:
    print(f"{col}: {tally[col]} of 240 cells reproduced")
print(f"Table 2 WG (%) and FCR: {t2_ok} of 16 printed numbers (8 means, 8 SDs) reproduced")
n_ok = sum(tally.values()) + t2_ok
n_all = 240 * len(GEN) + 16
print(f"\n{n_ok} of {n_all} published values reproduced (1920 sheet cells, 16 Table 2 numbers).")
sys.exit(0 if n_ok == n_all else 1)

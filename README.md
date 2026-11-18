# Reproducing data in "Synergistic effect of garlic and andrographis extracts on digestive enzyme activity, immune modulation, and anti- inflammation in nile tilapia (Oreochromis niloticus)" with a random number generator

## Summary

- The **Growth** sheet of the supplementary workbook `mmc1.xlsx` (240 fish) is reproduced
  completely: **1,920 of 1,920 numeric cells**, plus the 16 growth numbers (WG % and FCR,
  mean ± SD) in the paper's **Table 2**.
- Recipe: NumPy's legacy generator with seed 42. Initial weights are `uniform(10, 30)`; the
  generator is seeded with 42 again, and weight gains are `normal(mean, 0.3)` with mean 9, 9.5, 10
  and 10.5 g for the Control, AE, GE and GAF groups. Every other column is arithmetic on those two.
- The paper presents these as measurements of "240 juvenile Nile Tilapia" fed for 14 days, and
  reports their summaries in Table 2. It does not say any values were simulated.
- The automated kit reproduced only 504 of 520 values. Its 16 misses are in two spreadsheet-formula
  columns that the kit modelled as fresh uniform draws; computed from the rounded initial weights,
  as the sheet's formulas do, all 240 rows of both columns reproduce.

## Paper

Supa-aksorn M., Tongsiri S., Promya J., Hongnueng C., Amornlerdpison D. "Synergistic effect of
garlic and andrographis extracts on digestive enzyme activity, immune modulation, and anti-
inflammation in nile tilapia (Oreochromis niloticus)." *Comparative Immunology Reports* 2025; 9:
200257. [doi:10.1016/j.cirep.2025.200257](https://doi.org/10.1016/j.cirep.2025.200257) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12596979).

## Dataset

The article has three supplementary workbooks, each listed only as "Image, application 1/2/3".
`mmc1.xlsx` has the protein and digestive-enzyme sheets and a **Growth** sheet with one row per
fish: `Group`, `Replicate`, `Cage_ID`, `Fish_ID`, `Initial_Weight_g`, `WG_g`, `Final_Weight_g`,
`Feed_Intake_g`, `W1Feed_Intake_g`, `14 d Feed_Intake_g`, `%WG`, `FCR`. There are 4 groups ×
3 cages × 20 fish. `mmc1_growth.csv` transcribes the 240 data rows, with each cell as stored (for
formula cells, the value Excel saved).

What the paper says (Materials and methods, "Fish rearing"):

- "A total of 240 juvenile Nile Tilapia (Oreochromis niloticus), with an initial weight of 10–30 g,
  were divided into four groups".
- "All groups were fed once a day at 5 % body weight for 14 days."
- "WG was calculated as the difference between final and initial body weights" and "FCR was
  calculated as the ratio of feed intake to weight gain."

Table 2 is titled "Trypsin/ Chymotrypsin ratio and Growth performance of Nile tilapia after 14
days of feeding", with the footnote "Values are expressed as mean ± SD (n = 60 fish per group)."
The Results say "Although %WG and FCR did not differ significantly among groups ( p > 0.05), the
observed trend suggests a positive relationship between higher T/C ratio and improved growth
performance."

The Data Availability Statement says "The data supporting the findings of this study can be made
available upon reasonable request by contacting the authors."

## Finding

```python
import numpy as np
np.random.seed(42)
initial = np.round(np.random.uniform(10, 30, 240), 2)           # Initial_Weight_g
np.random.seed(42)
wg = np.round(np.concatenate([np.random.normal(m, 0.3, 60)
                              for m in (9, 9.5, 10, 10.5)]), 2)  # WG_g: Control, AE, GE, GAF
final = initial + wg                                             # Final_Weight_g
feed = 1.3 * wg - 6.5                                            # Feed_Intake_g
```

- **Initial weight** (240 cells): `uniform(10, 30)` rounded to 2 decimals, stream positions
  0–239, in sheet order. The range matches the Methods' "10–30 g".
- **Weight gain** (240 cells): the generator is reseeded with 42, so these are standard-normal
  draws 0–239 of the same stream, scaled to sd 0.3 g. Each group of 60 has its own mean: 9, 9.5,
  10, 10.5 g.
- **Final weight** (240 cells): the rounded initial weight plus the rounded weight gain. The
  sheet's `WG_g` column is the formula `=G-E` (final minus initial), which returns the generated
  gain.
- **Feed_Intake_g** (240 cells): exactly `1.3 × WG_g − 6.5`, computed from the *rounded* gain
  (computed from the unrounded gain, they are up to 0.0065 off). No formula in the sheet uses this
  column.
- **The four formula columns** (960 cells) follow from the rounded initial and final weights:
  `W1Feed_Intake_g = E*5/100`, `14 d Feed_Intake_g = I*14`, `%WG` and `FCR = J/F`. So the
  published FCR is 0.7 × initial weight ÷ weight gain, not `Feed_Intake_g` ÷ weight gain.
- **Table 2.** The WG (%) and FCR means and SDs of all four groups (16 numbers) equal the
  generated values.
- The paper does not say that any growth value was simulated.

Run `python replay.py`. It prints Table 2 from the generated values, the effect of rounding,
one line per column, and ends with:

    1936 of 1936 published values reproduced (1920 sheet cells, 16 Table 2 numbers).

## Published vs generated values

First and last fish of each group, and Fish 5 and 6 (see observation 5). `compare.csv` has every
cell of all eight numeric columns.

<table>
<tr><th rowspan="2">Row</th><th rowspan="2">Group</th><th rowspan="2">Fish_ID</th><th colspan="2">Initial_Weight_g</th><th colspan="2">WG_g</th><th colspan="2">Final_Weight_g</th><th colspan="2">Feed_Intake_g</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>Control</td><td>Fish 1</td><td>17.49</td><td>17.49</td><td>9.15</td><td>9.15</td><td>26.64</td><td>26.64</td><td>5.395</td><td>5.395</td></tr>
<tr><td>3</td><td>Control</td><td>Fish 2</td><td>29.01</td><td>29.01</td><td>8.96</td><td>8.96</td><td>37.97</td><td>37.97</td><td>5.148</td><td>5.148</td></tr>
<tr><td>6</td><td>Control</td><td>Fish 5</td><td>13.12</td><td>13.12</td><td>8.93</td><td>8.93</td><td>22.05</td><td>22.05</td><td>5.109</td><td>5.109</td></tr>
<tr><td>7</td><td>Control</td><td>Fish 6</td><td>13.12</td><td>13.12</td><td>8.93</td><td>8.93</td><td>22.05</td><td>22.05</td><td>5.109</td><td>5.109</td></tr>
<tr><td>61</td><td>Control</td><td>Fish 60</td><td>16.51</td><td>16.51</td><td>9.29</td><td>9.29</td><td>25.80</td><td>25.80</td><td>5.577</td><td>5.577</td></tr>
<tr><td>62</td><td>AE</td><td>Fish 61</td><td>17.77</td><td>17.77</td><td>9.36</td><td>9.36</td><td>27.13</td><td>27.13</td><td>5.668</td><td>5.668</td></tr>
<tr><td>121</td><td>AE</td><td>Fish 120</td><td>20.79</td><td>20.79</td><td>9.73</td><td>9.73</td><td>30.52</td><td>30.52</td><td>6.149</td><td>6.149</td></tr>
<tr><td>122</td><td>GE</td><td>Fish 121</td><td>26.15</td><td>26.15</td><td>10.24</td><td>10.24</td><td>36.39</td><td>36.39</td><td>6.812</td><td>6.812</td></tr>
<tr><td>181</td><td>GE</td><td>Fish 180</td><td>12.75</td><td>12.75</td><td>10.82</td><td>10.82</td><td>23.57</td><td>23.57</td><td>7.566</td><td>7.566</td></tr>
<tr><td>182</td><td>GAF</td><td>Fish 181</td><td>16.82</td><td>16.82</td><td>10.69</td><td>10.69</td><td>27.51</td><td>27.51</td><td>7.397</td><td>7.397</td></tr>
<tr><td>241</td><td>GAF</td><td>Fish 240</td><td>13.54</td><td>13.54</td><td>10.76</td><td>10.76</td><td>24.30</td><td>24.30</td><td>7.488</td><td>7.488</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Table 2's growth columns are the Growth sheet's summaries.** Recomputed from the sheet with
   n = 60 per group, WG (%) is 51.23 ± 16.69, 53.00 ± 17.33, 57.28 ± 18.32 and 57.56 ± 19.37, and
   FCR is 1.51 ± 0.47, 1.45 ± 0.43, 1.35 ± 0.41 and 1.34 ± 0.39 (Control, AE, GE, GAF), as printed.
2. **The test result in the text follows from these values.** One-way ANOVA gives p = 0.139 for
   %WG and p = 0.0746 for FCR, consistent with "p > 0.05". For weight gain in grams, which the
   paper does not report, p = 7.09e-83.
3. **Weight gain is narrow and does not depend on fish size.** Group means are 8.953, 9.499,
   10.028 and 10.517 g with SDs of 0.273–0.311 g, while initial weights span 10.10–29.74 g.
   The correlation of gain with initial weight is r = 0.036 overall (−0.184 to 0.184 within
   groups).
4. **The feed columns are arithmetic.** `Feed_Intake_g = 1.3 × WG_g − 6.5` in 240 of 240 rows.
   `14 d Feed_Intake_g = 0.7 × Initial_Weight_g` in 240 of 240 rows, and FCR equals
   `14 d Feed_Intake_g / WG_g` in 240 of 240 rows and `Feed_Intake_g / WG_g` in none.
5. **Two fish are identical.** Fish 5 and Fish 6 (rows 6 and 7) have the same initial weight
   (13.12), final weight (22.05) and feed intake (5.109). With seed 42, draws 4 and 5 are nearly
   equal in both streams: uniform 0.15601864 and 0.15599452, normal −0.23415337 and
   −0.23413696 (printed by `replay.py`).
6. **Lysozyme sheet (`mmc2.xlsx`).** Replicates T2R2 and T2R3 share 29 of their 30 absorbance
   readings, in the same order; only the last reading of the third row differs (1.178 vs 1.177).
   This sheet is not reproduced by any generator (see *Not explained*); the observation is listed
   for completeness.

## Not explained

- **Why weight gain was drawn per group but feed intake was not.** `Feed_Intake_g` is a fixed
  linear function of weight gain, the same for all groups, and nothing in the workbook or paper
  uses it.
- **The other sheets.** The screen tested 437 sequences from `mmc1.xlsx` and matched only the
  Growth sheet, so the protein, enzyme and T/C-ratio sheets have no generator match. Nor do the
  lysozyme readings (`mmc2.xlsx`) or the qPCR Ct values (`mmc3.xlsx`), screened here with
  `rngdetect screen --gpu --deep` on `screen/inputs/` (no hits; `screen/*.json`). These values
  are not claimed to be generated.

## Open checks

- The authors' Mendeley Data record for the study (dataset `zwy2xhjtmz`) was not downloaded or
  compared with `mmc1.xlsx`.
- No thesis or preprint version of the growth trial was found. A 2017 conference abstract by the
  first author on a garlic-extract product in tilapia was seen in a web search but not read.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## Technical notes

- `np.random.uniform(10, 30, n)` is `10 + 20 * random_sample(n)`, and `np.random.normal(m, 0.3,
  60)` is `m + 0.3 * z` with NumPy's legacy polar normals; the four per-group calls are draws
  0–59, 60–119, 120–179 and 180–239 of one stream.
- The uniform and normal streams both start at position 0 of `RandomState(42)`, so the program
  reseeded (or created a fresh generator) between the two columns.
- **The kit's 16 near-misses** (blocks F1B6–F1B11 below) are in `W1Feed_Intake_g` and
  `14 d Feed_Intake_g`, which are the formulas `=E*5/100` and `=I*14`. The kit fitted them as
  `0.5 + u` and `7 + 14u` on the unrounded draws. The sheet multiplies the initial weight *after*
  rounding to 2 decimals, which shifts these values by up to 0.00025 and 0.00349, more than half
  the last stored digit. `replay.py` computes them as the sheet does and reproduces all 240 rows
  of each column. The kit's flagged rows are only stretches of these columns (stream positions
  3–10, 120–126 and 151–157).
- Final weight = rounded initial + rounded gain in 240 of 240 rows; rounding the unrounded sum
  instead gives a different second decimal in 61 of 240 rows.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> published cell is reproduced.
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | mmc1.xlsx [Growth], column 'Initial_Weight_g' | `np.random.seed(42)`, then `10 + 20 * np.random.random_sample(240)` | `rng(42)`, then `10 + 20 * rand(240, 1)` | 0–239 | 240 of 240 |
| F1B2 | mmc1.xlsx [Growth], column 'WG_g' | `np.random.seed(42)`, then `np.random.normal(9, 0.3, 60)` | — | 0–59 | 60 of 60 |
| F1B3 | mmc1.xlsx [Growth], column 'WG_g' | `np.random.seed(42)`, then `np.random.normal(9.5, 0.3, 120)` | — | 60–119 | 60 of 60 |
| F1B4 | mmc1.xlsx [Growth], column 'WG_g' | `np.random.seed(42)`, then `np.random.normal(10, 0.3, 180)` | — | 120–179 | 60 of 60 |
| F1B5 | mmc1.xlsx [Growth], column 'WG_g' | `np.random.seed(42)`, then `np.random.normal(10.5, 0.3, 240)` | — | 180–239 | 60 of 60 |
| F1B6 | mmc1.xlsx [Growth], column 'W1Feed_Intake_g' | `np.random.seed(42)`, then `0.4999 + 0.9999 * np.random.random_sample(11)` | `rng(42)`, then `0.4999 + 0.9999 * rand(11, 1)` | 3–10 | 8 of 8 |
| F1B7 | mmc1.xlsx [Growth], column '14 d Feed_Intake_g' | `np.random.seed(42)`, then `6.999605104740732 + 13.99820808644676 * np.random.random_sample(11)` | `rng(42)`, then `6.999605104740732 + 13.99820808644676 * rand(11, 1)` | 3–10 | 2 of 7 |
| F1B8 | mmc1.xlsx [Growth], column 'W1Feed_Intake_g' | `np.random.seed(42)`, then `0.50002 + 1.00004 * np.random.random_sample(127)` | `rng(42)`, then `0.50002 + 1.00004 * rand(127, 1)` | 120–126 | 7 of 7 |
| F1B9 | mmc1.xlsx [Growth], column 'W1Feed_Intake_g' | `np.random.seed(42)`, then `0.5000329786187787 + 0.999889428584201 * np.random.random_sample(158)` | `rng(42)`, then `0.5000329786187787 + 0.999889428584201 * rand(158, 1)` | 151–157 | 3 of 6 |
| F1B10 | mmc1.xlsx [Growth], column '14 d Feed_Intake_g' | `np.random.seed(42)`, then `6.999738845664322 + 13.999879385491779 * np.random.random_sample(127)` | `rng(42)`, then `6.999738845664322 + 13.999879385491779 * rand(127, 1)` | 120–126 | 3 of 6 |
| F1B11 | mmc1.xlsx [Growth], column '14 d Feed_Intake_g' | `np.random.seed(42)`, then `7.000766377237479 + 13.997616141601263 * np.random.random_sample(158)` | `rng(42)`, then `7.000766377237479 + 13.997616141601263 * rand(158, 1)` | 151–157 | 1 of 6 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `mmc1_growth.csv` | the Growth sheet of `mmc1.xlsx`, 240 rows, cells as stored |
| `replay.py` | regenerates every numeric cell and Table 2's growth columns with NumPy; writes `compare.csv`; exits non-zero on any mismatch |
| `checks.py` | summaries, ANOVA, column relationships and duplicate rows, without the generator |
| `compare.csv` | published, generated (exact generator output) and diff for each of the eight numeric columns |
| `screen/` | `rngdetect screen` inputs (`mmc2`, `mmc3` columns) and outputs: no hits |
| `requirements.txt` | numpy, scipy |
| `sources/` | the downloaded `mmc2.xlsx` and `mmc3.xlsx`; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research received funding by The Thailand Research Fund (Research and Researchers for Industries–RRI) Program (Project Code: PHD58I00069) and the Center of Excellence in Agricultural Innovation for Graduate Entrepreneur, Maejo University, Chiang Mai Province, Thailand."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

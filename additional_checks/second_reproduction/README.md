# Reproducing data in "Tolerance analysis for automobile transmission shaft based on minimum cost and reliability target" with a random number generator

**Summary**

- 96 of the 100 values of Table 3 ("Transmission shaft diameters d (mm)", a 10 × 10 grid) equal, at the printed 3 decimals, `70 + 0.325 * randn` from MATLAB's default random stream, taking draws 101 to 200 and filling the table down its columns.
- The paper describes the values as "diameter sizes of 100 randomly collected trial shafts" and calls the example "a real case" (abstract). It does not say they were generated.
- The other 4 cells are 0.0006 to 0.0008 mm below the generated value (a half-step is 0.0005); they are not claimed.
- The mean and standard deviation printed under the table, 70 and 0.325, are the generating parameters. The table's own mean is 69.976 and its n − 1 standard deviation is 0.327.

## Paper

Jiao Luo, Xintian Liu, Haijie Wang, Xueguang Yu, Xiaobing Yang. "Tolerance analysis for automobile transmission shaft based on minimum cost and reliability target". *Science Progress* 103(4), Oct–Dec 2020.
DOI: [10.1177/0036850420959177](https://doi.org/10.1177/0036850420959177). Europe PMC: [PMC10450904](https://europepmc.org/article/PMC/PMC10450904) (PMID 33023402).

## Table

Table 3, page 8, caption "Transmission shaft diameters.", header "Transmission shaft diameters d (mm)": 100 values with three decimals, from 69.242 to 70.945.
The section "Example verification" says of them:

> "After being processed, the diameter size of the transmission shaft is a random variable. It can be assumed that the diameter size approximately follows normal distribution. The statistical results of diameter sizes of 100 randomly collected trial shafts are shown in Table 3."

It continues that the "frequency histogram and fitting distribution curve of diameter sizes of 100 randomly collected trial shafts in Table 3 are shown in Figure 3". Just before, it gives the setting: "the mean value of shaft diameter d is 70 mm". The abstract says "A 10.904% cost reduction under certain PCI range of a real case shows the effectiveness of the model and flowchart". The article has no data availability statement, no supplementary file and no Methods section; it does not mention simulation, a random-number generator or software for these values.

The values feed the paper's process-capability step: the mean and "sample standard deviation s" computed from Table 3 give "Cp = 1.806 > 1.67", and the paper then reduces the tolerance to a reasonable Cp range (Tables 5–7).

## Finding

```matlab
rng('default');                       % Mersenne Twister, seed 5489 (rng(0))
z = randn(200, 1);                    % draws 101-200 are used
d = reshape(70 + 0.325 * z(101:200), 10, 10);   % column c of Table 3 = d(:, c), printed to 3 decimals
```

- Distribution: normal, mean 70 mm, standard deviation 0.325 mm (`normrnd(70, 0.325)`), exactly these round parameters.
- Order: down the columns. Cell (row r, column c) is draw 100 + 10 (c − 1) + (r − 1), counting from 0. Reading along the rows does not match (checks.py, section 5).
- Stream positions: draws 0 to 99 are not used by this table; the 100 draws are one unbroken block.
- No derived columns: every cell is a direct draw. The values are rounded as printed, not truncated, in 44 cells where rounding and truncating differ (checks.py, section 3).
- The paper does not say the values were generated.
- The "Generator details" kit below fits each column on its own, with free `a` and `b`; for columns 2, 4 and 6 it uses non-round fitted maps (for example `69.99985 + 0.3249 * draw`), and its own run reports 95 of 98 values. The recipe here uses the single map `70 + 0.325 * draw` for all 100 cells, which is the one reported.

`python replay.py` regenerates all 100 cells, writes `compare.csv` and prints, as its last line:
`96 of 96 claimed cells reproduced exactly at their printed precision (3 decimals)`.
`octave --no-gui --quiet replay.m` prints the same line (MATLAB's own `randn` under MATLAB).

## Published vs generated values

Published value above, generated value (rounded to 3 decimals) below, from `compare.csv`. Bold cells are the four not reproduced (generated value shown to 4 decimals); the full-precision generated values and differences are in `compare.csv`.

<table>
<tr><th rowspan="2">row</th><th colspan="10">Transmission shaft diameters d (mm): published / generated</th></tr>
<tr><th>col1</th><th>col2</th><th>col3</th><th>col4</th><th>col5</th><th>col6</th><th>col7</th><th>col8</th><th>col9</th><th>col10</th></tr>
<tr><td>1</td><td>70.273<br>70.273</td><td>69.305<br>69.305</td><td>70.945<br>70.945</td><td>69.885<br>69.885</td><td>70.007<br>70.007</td><td>70.169<br>70.169</td><td>69.905<br>69.905</td><td>69.567<br>69.567</td><td>69.557<br>69.557</td><td>69.937<br>69.937</td></tr>
<tr><td>2</td><td>69.711<br>69.711</td><td>69.727<br>69.727</td><td>70.268<br>70.268</td><td>69.732<br>69.732</td><td>69.915<br>69.915</td><td>69.993<br>69.993</td><td>69.724<br>69.724</td><td><b>69.242<br>69.2428</b></td><td>70.148<br>70.148</td><td>69.929<br>69.929</td></tr>
<tr><td>3</td><td>70.033<br>70.033</td><td>70.440<br>70.440</td><td>70.448<br>70.448</td><td>69.487<br>69.487</td><td>69.431<br>69.431</td><td>69.989<br>69.989</td><td>69.636<br>69.636</td><td>69.529<br>69.529</td><td>69.724<br>69.724</td><td>69.901<br>69.901</td></tr>
<tr><td>4</td><td>69.823<br>69.823</td><td>69.652<br>69.652</td><td>69.656<br>69.656</td><td>70.165<br>70.165</td><td>69.907<br>69.907</td><td><b>69.740<br>69.7406</b></td><td>70.821<br>70.821</td><td>70.108<br>70.108</td><td>69.891<br>69.891</td><td>70.007<br>70.007</td></tr>
<tr><td>5</td><td>70.099<br>70.099</td><td>70.312<br>70.312</td><td>69.848<br>69.848</td><td><b>70.091<br>70.0916</b></td><td>69.730<br>69.730</td><td>70.331<br>70.331</td><td>70.538<br>70.538</td><td>70.127<br>70.127</td><td>70.180<br>70.180</td><td>70.017<br>70.017</td></tr>
<tr><td>6</td><td>69.805<br>69.805</td><td>70.040<br>70.040</td><td>69.911<br>69.911</td><td>70.011<br>70.011</td><td>69.682<br>69.682</td><td>69.957<br>69.957</td><td>70.100<br>70.100</td><td>70.147<br>70.147</td><td>70.338<br>70.338</td><td>70.268<br>70.268</td></tr>
<tr><td>7</td><td>70.159<br>70.159</td><td>70.467<br>70.467</td><td>70.357<br>70.357</td><td>69.567<br>69.567</td><td>69.624<br>69.624</td><td>69.768<br>69.768</td><td>69.591<br>69.591</td><td>69.958<br>69.958</td><td>69.637<br>69.637</td><td>70.496<br>70.496</td></tr>
<tr><td>8</td><td>70.240<br>70.240</td><td><b>69.362<br>69.3627</b></td><td>69.910<br>69.910</td><td>70.366<br>70.366</td><td>69.827<br>69.827</td><td>70.439<br>70.439</td><td>69.719<br>69.719</td><td>70.060<br>70.060</td><td>70.410<br>70.410</td><td>70.152<br>70.152</td></tr>
<tr><td>9</td><td>70.556<br>70.556</td><td>69.936<br>69.936</td><td>70.228<br>70.228</td><td>70.114<br>70.114</td><td>69.349<br>69.349</td><td>69.927<br>69.927</td><td>69.943<br>69.943</td><td>69.845<br>69.845</td><td>70.215<br>70.215</td><td>69.932<br>69.932</td></tr>
<tr><td>10</td><td>69.937<br>69.937</td><td>69.607<br>69.607</td><td>69.333<br>69.333</td><td>69.903<br>69.903</td><td>70.313<br>70.313</td><td>69.809<br>69.809</td><td>70.257<br>70.257</td><td>70.280<br>70.280</td><td>69.978<br>69.978</td><td>70.203<br>70.203</td></tr>
</table>

## Supporting observations (`python checks.py`)

Section numbers refer to the output of `checks.py`.

1. **Rebuilt `randn`** (§1). The first 10 draws agree with the values MATLAB documents for `rng('default'); randn`, to 4 decimals. The replay kit (below) holds 99 of the 100 draws exported from MATLAB itself; they agree with the NumPy rebuild to 4.2e-15.
2. **Statistics** (§2). The paper writes the sample standard deviation with divisor n − 1 and prints m = 70 and s = 0.325. The table gives mean 69.9763, SD (n − 1) 0.3267 and SD (divisor n) 0.3250. The generated, unrounded values give mean 69.9764 and SD (divisor n) 0.3250. With s = 0.325 the paper's Cp = T / 6s = 3.522 / 1.95 = 1.806 as printed; with the table's n − 1 SD it is 1.797.
3. **Rounding** (§3). Of the 100 cells, 44 equal the generated value rounded and not truncated, 52 are the same either way, and 4 equal the truncated value only (the four cells below).
4. **The four cells** (§4). Published minus generated is −7.93e-04, −5.97e-04, −6.45e-04 and −7.08e-04; the largest difference among the other 96 is 4.91e-04.
5. **Map, order and position** (§5).
   - No single pair (a, b) puts all 100 cells within half a step of `a + b·z` (linear programming, infeasible); the 96 reproduced cells are consistent with a = 70, b = 0.325. The detector's best fit to all 100 values, a = 69.99995, b = 0.325022, leaves a largest residual of 0.0007 (`screen/`).
   - Laying the same draws along rows instead of down columns matches 12 cells. The detector flags the column order as one block of 100 (`matlab:normal`, seed 0, start 100) and the sorted values as the same set.
   - The same map at any other start in draws 0 to 499 matches at most 2 of 100 cells; the 100 draws before the block (0 to 99) match 1.

## Not explained

- **Four cells**: row 2 column 8 (published 69.242, generated 69.2428), row 4 column 6 (69.740, 69.7406), row 5 column 4 (70.091, 70.0916) and row 8 column 2 (69.362, 69.3627). Each is the truncated value of the generated number while 44 other cells are rounded. Possible explanations, none tested: a different rounding step in a few cells, retyping, or later changes to the values.
- **Draws 0 to 99**: unused by this table. They could belong to an earlier call such as `randn(100,1)`; no other table or figure value matches them (checks.py, section 5).
- Why the printed m = 70 and s = 0.325 equal the generating parameters rather than the table's own statistics (checks.py, section 2).

## Open checks

- Figure 3 (histogram and fitted curve of Table 3) was not digitised, so it is not known whether it is drawn from these values or from m = 70, s = 0.325.
- No earlier version (thesis, preprint or conference paper by the same authors) was looked up.
- Tables 2 and 4–7 are small and follow from the paper's equations; they were not matched against the stream beyond the original screen, which flagged only Table 3.
- The authors' code and raw measurements, if any exist, were not available.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-17).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- MATLAB's `randn` uses a 256-layer ziggurat on the Mersenne Twister: two 32-bit words per attempt (a 53-bit signed mantissa and a layer index), with a wedge test or tail step that uses extra words when a draw is rejected. `replay.py` rebuilds this from NumPy's legacy `RandomState(5489)` words; `zig_randn_from_state.m` does the same in Octave from `mt19937_seed5489_state.txt`. Stream positions above count accepted `randn` values, not words.
- `rng('default')` and `rng(0)` give the same stream.
- Cells are compared with half the printed step, 0.0005 mm, as the tolerance.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10450904.1/PMC10450904.1.pdf [page 8], column 'p8 col@x55 y107' | `matlab:normal`, seed 0, value = `70 + 0.325 * draw` | — | 100–109 | 10 of 10 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10450904.1/PMC10450904.1.pdf [page 8], column 'p8 col@x91 y107' | `matlab:normal`, seed 0, value = `70.00007779451747 + 0.3251360412116837 * draw` | — | 110–119 | 7 of 10 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10450904.1/PMC10450904.1.pdf [page 8], column 'p8 col@x128 y107' | `matlab:normal`, seed 0, value = `70 + 0.325 * draw` | — | 120–129 | 10 of 10 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10450904.1/PMC10450904.1.pdf [page 8], column 'p8 col@x164 y107' | `matlab:normal`, seed 0, value = `69.99985 + 0.3249 * draw` | — | 130–139 | 10 of 10 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10450904.1/PMC10450904.1.pdf [page 8], column 'p8 col@x273 y107' | `matlab:normal`, seed 0, value = `70 + 0.325 * draw` | — | 160–169 | 10 of 10 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10450904.1/PMC10450904.1.pdf [page 8], column 'p8 col@x310 y107' | `matlab:normal`, seed 0, value = `69.9999 + 0.3252 * draw` | — | 170–179 | 10 of 10 |
| F1B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10450904.1/PMC10450904.1.pdf [page 8], column 'p8 col@x346 y107' | `matlab:normal`, seed 0, value = `70 + 0.325 * draw` | — | 180–189 | 10 of 10 |
| F1B8 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10450904.1/PMC10450904.1.pdf [page 8], column 'p8 col@x382 y107' | `matlab:normal`, seed 0, value = `70 + 0.325 * draw` | — | 190–199 | 10 of 10 |
| F1B9 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10450904.1/PMC10450904.1.pdf [page 8], column 'p8 col@x200 y107' | `matlab:normal`, seed 0, value = `70 + 0.325 * draw` | — | 140–148 | 9 of 9 |
| F1B10 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10450904.1/PMC10450904.1.pdf [page 8], column 'p8 col@x237 y107' | `matlab:normal`, seed 0, value = `70 + 0.325 * draw` | — | 150–159 | 9 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Science-Progress-2020-PMC10450904-10.1177--0036850420959177-transmission-shaft-diameters.csv` | Table 3 transcribed from the article XML (10 × 10, columns `col1`–`col10`) |
| `replay.py` | NumPy replay of all 100 cells; writes `compare.csv`, exits non-zero on any unexpected result |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | MATLAB / Octave replay (Octave rebuilds MATLAB's `randn` from the stored state) |
| `compare.csv` | published, generated (exact) and diff for every cell |
| `checks.py` | the supporting observations above |
| `screen/` | `rngdetect` CPU screen of the table in column and row order |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) disclosed receipt of the following financial support for the research, authorship, and/or publication of this article: This work is supported by the Program for the Research Fund for National Nature Science Foundation of China (NSFC 51675324)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

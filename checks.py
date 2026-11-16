"""Consistency checks for Table 3 (transmission shaft diameters) of Luo et al., Science Progress 103(4), 2020.
Checks 1-3 use only the published table and the numbers in the paper's text; checks 4-6 also use the draws
(replay.py's plain-NumPy randn)."""
import csv
import math
from pathlib import Path

import numpy as np

import replay

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "PMC10450904-transmission-shaft-diameters.csv", newline="")))
T = np.array([[float(r[f"col{c}"]) for c in range(1, 11)] for r in rows])      # 10 x 10, as printed
cm = T.T.reshape(-1)                                                            # read down the columns

# 1. the paper's own summary statistics vs the table ------------------------------------------------
mean, sd = cm.mean(), cm.std(ddof=1)
print("1. Table 3 (100 values): mean %.4f, sample SD %.4f, min %.3f, max %.3f" % (mean, sd, cm.min(), cm.max()))
print("   paper (Example verification): mu = 70, s = 0.325 'sample standard deviation'")
print("   -> the table's own mean is %.3f (not 70) and its sample SD is %.4f (not 0.325)" % (mean, sd))

# 2. process capability index -----------------------------------------------------------------------
T_TOL = 3.522
print("2. Cp = T / (6 s) with T = %.3f: s = 0.325 gives %.4f (paper: 1.806); the table's SD gives %.4f"
      % (T_TOL, T_TOL / (6 * 0.325), T_TOL / (6 * sd)))
print("   all 100 values lie within 70 +/- %.3f: %s" % (T_TOL / 2, bool(np.all(np.abs(cm - 70) <= T_TOL / 2))))

# 3. precision: every cell is printed with exactly three decimals ----------------------------------
print("3. cells printed with three decimals: %d of 100 (trailing zeros kept, e.g. '70.440')"
      % sum(len(r[f"col{c}"].split(".")[1]) == 3 for r in rows for c in range(1, 11)))

# 4. the draws behind the table: their sample statistics are what the table's are -------------------
z = replay.matlab_randn(replay.N_DRAWS)
w = z[replay.FIRST:replay.N_DRAWS]
print("4. draws 100-199: mean %.4f, SD %.4f -> 70 + 0.325 * these = %.4f and %.4f (table: %.4f, %.4f)"
      % (w.mean(), w.std(ddof=1), 70 + 0.325 * w.mean(), 0.325 * w.std(ddof=1), mean, sd))
print("   so 'mu = 70' and 's = 0.325' in the text equal the generator's parameters, not the table's statistics")

# 5. reading order: down the columns (stream order) vs along the rows -------------------------------
g = 70 + 0.325 * w
col_major = np.array([replay.printed(x, 3) for x in g]).reshape(10, 10, order="F")
row_major = np.array([replay.printed(x, 3) for x in g]).reshape(10, 10, order="C")
print("5. cells equal to the rounded draw: %d (filled down columns), %d (filled along rows)"
      % ((np.abs(col_major - T) < 1e-9).sum(), (np.abs(row_major - T) < 1e-9).sum()))

# 6. rounding vs truncation of the draws ------------------------------------------------------------
gc = g.reshape(10, 10, order="F")
rnd = np.vectorize(lambda x: replay.printed(x, 3))(gc)
trunc = np.floor(gc * 1000) / 1000
rounding_ok = np.abs(rnd - T) < 1e-9
trunc_ok = np.abs(trunc - T) < 1e-9
differ = np.abs(rnd - trunc) > 1e-9          # cells where rounding and truncation give different digits
print("6. rounding to 3 decimals reproduces %d cells; truncation reproduces %d" % (rounding_ok.sum(), trunc_ok.sum()))
print("   %d cells have a draw whose rounded and truncated values differ; rounding matches %d of them, truncation %d"
      % (differ.sum(), (rounding_ok & differ).sum(), (trunc_ok & differ).sum()))
print("   the 4 cells that are not the rounded draw all equal the truncated draw: %s"
      % bool(np.all(trunc_ok[~rounding_ok])))

# 7. no single linear map a + b*z reproduces all 100 cells ---------------------------------------------
from scipy.optimize import linprog
A = np.vstack([np.c_[np.ones(100), w], -np.c_[np.ones(100), w]])
ub = np.r_[cm + 0.0005, -(cm - 0.0005)]
res = linprog([0, 1], A_ub=A, b_ub=ub, bounds=[(None, None)] * 2)
print("7. any a, b with |a + b*z - printed| <= 0.0005 for all 100 cells? %s (linprog status %d)"
      % ("yes" if res.status == 0 else "no", res.status))

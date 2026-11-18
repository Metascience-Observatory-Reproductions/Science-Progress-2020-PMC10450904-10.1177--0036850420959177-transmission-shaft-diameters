"""Consistency checks on Table 3 that need no generator beyond the replay's own randn rebuild.

Run: python checks.py   (numpy, scipy)
"""

import csv
import glob
import math
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from replay import DATA, FIRST, HALF_STEP, MEAN, NOT_REPRODUCED, SD, matlab_randn

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
pub = np.array([[float(r[f"col{c}"]) for c in range(1, 11)] for r in rows])      # pub[r-1, c-1]
z = matlab_randn(FIRST + 100 + 400)
zt = np.array([[z[FIRST + 10 * c + r] for c in range(10)] for r in range(10)])     # same layout
gen = MEAN + SD * zt
diff = pub - gen

print("1. the randn rebuild")
doc = [0.5377, 1.8339, -2.2588, 0.8622, 0.3188, -1.3077, -0.4336, 0.3426, 3.5784, 2.7694]
print(f"   first 10 draws match the documented randn after rng('default') to 4 decimals: "
      f"{bool(np.allclose(np.round(z[:10], 4), doc, atol=1e-12))}")
kit = sorted(glob.glob(str(HERE / "rngdetect_replay_kit" / "matlab_matlab_normal_seed0_*.txt")))
if kit:
    worst, cnt = 0.0, 0
    for f in kit:
        a, b = (int(s) for s in Path(f).stem.rsplit("_", 1)[1].split("-"))
        worst = max(worst, float(np.abs(np.loadtxt(f, ndmin=1) - z[a:b + 1]).max()))
        cnt += b - a + 1
    print(f"   largest |difference| to the {cnt} draws (positions 100-199) the replay kit exported from MATLAB itself: {worst:.1e}")
else:
    print("   (replay kit with MATLAB-exported draws not present)")

print("2. summary statistics the paper reports (m = 70, s = 0.325, Cp = 1.806, T = 3.522 mm)")
v = pub.ravel()
g = gen.ravel()
print(f"   published values: mean {v.mean():.4f}, sample SD (n-1) {v.std(ddof=1):.4f}, SD with divisor n {v.std(ddof=0):.4f}")
print(f"   generated values (unrounded): mean {g.mean():.4f}, sample SD (n-1) {g.std(ddof=1):.4f}, SD with divisor n {g.std(ddof=0):.4f}")
print(f"   the paper's formula divides by n - 1; its printed s = 0.325 equals the divisor-n SD "
      f"({v.std(ddof=0):.3f}) and not the n-1 SD ({v.std(ddof=1):.3f}); its printed m = 70 vs {v.mean():.3f} from the table")
print(f"   Cp = T / (6 s) with T = 3.522: s = 0.325 gives {3.522 / (6 * 0.325):.3f} (paper: 1.806); "
      f"s = {v.std(ddof=1):.4f} (n-1 SD of Table 3) gives {3.522 / (6 * v.std(ddof=1)):.3f}")

print("3. rounding pattern of the printed values against the generated ones")
gf, pf = gen * 1000, np.round(pub * 1000)
by_round, by_floor = np.round(gf) == pf, np.floor(gf) == pf
print(f"   equal to round(g, 3) only: {int((by_round & ~by_floor).sum())}; equal to floor(g, 3) only: "
      f"{int((~by_round & by_floor).sum())}; equal to both (fractional part < 0.5): {int((by_round & by_floor).sum())}; neither: "
      f"{int((~by_round & ~by_floor).sum())}")

print("4. cells not reproduced at the printed precision")
miss = sorted((r + 1, c + 1) for r in range(10) for c in range(10) if abs(diff[r, c]) > HALF_STEP + 1e-12)
print(f"   {len(miss)} cells (row, column): {miss}; equals NOT_REPRODUCED: {set(miss) == NOT_REPRODUCED}")
for r, c in miss:
    print(f"   row {r}, column {c}: published {pub[r-1, c-1]:.3f}, generated {gen[r-1, c-1]:.5f}, diff {diff[r-1, c-1]:.2e}")
print(f"   all four are below the generated value by 0.0006-0.0008 (between 1.2 and 1.6 half-steps); largest |diff| elsewhere: "
      f"{max(abs(diff[r, c]) for r in range(10) for c in range(10) if (r + 1, c + 1) not in set(miss)):.2e} (half-step {HALF_STEP})")

print("5. is the match sensitive to the map, the order and the stream position?")
zz = zt.ravel(order="F")                                      # draws in column-major order
A = np.column_stack([np.ones(100), zz])
def feasible(idx):
    """is there any a, b with |a + b z - printed| <= 0.0005 for the cells idx?"""
    Aub = np.vstack([np.column_stack([A[idx], ]), np.column_stack([-A[idx]])])
    bub = np.concatenate([v_f[idx] + HALF_STEP, -(v_f[idx] - HALF_STEP)])
    return linprog(np.zeros(2), A_ub=Aub, b_ub=bub, bounds=[(None, None)] * 2, method="highs").status == 0
v_f = pub.ravel(order="F")
print(f"   any a, b with |a + b*z - printed| <= 0.0005 for all 100 cells? {feasible(np.arange(100))}")
keep = np.array([i for i in range(100) if (i % 10 + 1, i // 10 + 1) not in set(miss)])
print(f"   ... for the 96 cells that reproduce with a = 70, b = 0.325 (feasible, since that pair works)? {feasible(keep)}")
rowmajor = MEAN + SD * z[FIRST:FIRST + 100].reshape(10, 10)  # draws laid out along rows instead of down columns
print(f"   draws 100-199 laid along rows instead of down columns: {int((np.abs(pub - rowmajor) <= HALF_STEP + 1e-12).sum())} of 100 cells within the printed rounding")
best = []
for off in range(0, len(z) - 100):
    gg = MEAN + SD * z[off:off + 100]
    best.append((int((np.abs(v_f - gg) <= HALF_STEP + 1e-12).sum()), off))
best.sort(reverse=True)
print(f"   cells matched by the same map at other starting positions 0-{len(z) - 101} (column order): best are "
      f"{best[0]} at position {best[0][1]}; next {best[1][0]} at {best[1][1]}")
print(f"   positions 0-99 (the 100 draws before the block) would match: {int((np.abs(v_f - (MEAN + SD * z[0:100])) <= HALF_STEP + 1e-12).sum())} of 100")

print("6. range")
print(f"   published values run {v.min():.3f}-{v.max():.3f} mm; generated draws z run {zz.min():.3f} to {zz.max():.3f}")

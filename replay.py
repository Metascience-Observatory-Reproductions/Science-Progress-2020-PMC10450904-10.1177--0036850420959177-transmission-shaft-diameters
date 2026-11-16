"""Regenerate Table 3 of Luo et al., "Tolerance analysis for automobile transmission shaft based on
minimum cost and reliability target", Science Progress 103(4), 2020, https://doi.org/10.1177/0036850420959177,
from MATLAB's default random stream (NumPy only).

Recipe (MATLAB):   rng('default');  z = randn(200, 1);
                   d = reshape(70 + 0.325 * z(101:200), 10, 10);   % printed to 3 decimals
i.e. stream positions 100-199 (0-based), filled down the columns of the 10 x 10 table.

Writes compare.csv (published, generated, diff for every cell) and not_reproduced.csv (cells that
do not equal the rounded draw).  Exits non-zero unless the reproduced set is exactly the expected one.
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC10450904-transmission-shaft-diameters.csv"
MEAN, SD, DEC = 70.0, 0.325, 3
FIRST, N = 100, 100            # stream positions 100..199, read down the columns
N_DRAWS = FIRST + N

# Cells whose printed value is not round(draw, 3) (row, column; 1-based).  Listed in the README
# under "Not explained"; replay.py fails if this set changes.
EXPECTED_NOT_REPRODUCED = {(8, 2), (5, 4), (4, 6), (2, 8)}

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (Mersenne Twister, seed 5489).  Per draw: two
    32-bit words a, b; layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52
    (53 bits, signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


def printed(x, dec):
    """Round half away from zero to `dec` decimals (MATLAB's round)."""
    return math.floor(abs(x) * 10 ** dec + 0.5) / 10 ** dec * (1 if x >= 0 else -1)


def sci(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    z = matlab_randn(N_DRAWS)
    with open(DATA, newline="") as f:
        table = [r for r in csv.DictReader(f)]
    published = {(int(r["row"]), c): float(r[f"col{c}"]) for r in table for c in range(1, 11)}
    cells = {}
    for c in range(1, 11):
        for r in range(1, 11):
            pos = FIRST + (c - 1) * 10 + (r - 1)
            cells[(r, c)] = (pos, float(MEAN + SD * z[pos]))

    wide, bad = [], []
    for r in range(1, 11):
        rec = {"row": r}
        for c in range(1, 11):
            pos, g = cells[(r, c)]
            p = published[(r, c)]
            rec[f"col{c}_published"] = f"{p:.3f}"
            rec[f"col{c}_generated"] = repr(g)
            rec[f"col{c}_diff"] = sci(p - g)
            if abs(printed(g, DEC) - p) > 1e-9:
                bad.append(dict(row=r, column=c, stream_position=pos, published=f"{p:.3f}", generated=repr(g),
                                diff=sci(p - g), truncated_draw=f"{math.floor(g * 1000) / 1000:.3f}"))
        wide.append(rec)

    fields = ["row"] + [f"col{c}_{k}" for c in range(1, 11) for k in ("published", "generated", "diff")]
    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows(wide)
    bfields = ["row", "column", "stream_position", "published", "generated", "diff", "truncated_draw"]
    with open(HERE / "not_reproduced.csv", "w", newline="") as f:
        w = csv.DictWriter(f, bfields)
        w.writeheader()
        w.writerows(bad)

    found = {(b["row"], b["column"]) for b in bad}
    n_ok = 100 - len(bad)
    print(f"Table 3: 10 x 10 cells = z[{FIRST}:{N_DRAWS}] of MATLAB's default randn stream, 70 + 0.325 * z, read down the columns")
    for b in bad:
        trunc = "equal to the draw truncated to 3 decimals" if float(b["truncated_draw"]) == float(b["published"]) else "not equal to the truncated draw"
        print(f"  row {b['row']}, column {b['column']}: published {b['published']}, draw {float(b['generated']):.5f} "
              f"(diff {b['diff']}); {trunc}")
    if found != EXPECTED_NOT_REPRODUCED:
        print("unexpected difference in the non-reproduced set:", sorted(found ^ EXPECTED_NOT_REPRODUCED))
        print(f"0 of {n_ok} claimed cells accepted")
        return 1
    print(f"{len(bad)} cells differ from the rounded draw by 0.6-0.8 of the last printed digit (not_reproduced.csv)")
    print(f"{n_ok} of {n_ok} claimed cells reproduced exactly at their printed precision (3 decimals)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

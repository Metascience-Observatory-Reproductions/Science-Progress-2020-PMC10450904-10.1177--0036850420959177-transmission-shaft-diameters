"""Regenerate Table 3 ("Transmission shaft diameters", 100 values) of Luo, Liu, Wang, Yu & Yang,
"Tolerance analysis for automobile transmission shaft based on minimum cost and reliability
target", Science Progress 103(4), 2020, https://doi.org/10.1177/0036850420959177, from MATLAB's
default random stream.

One stream of standard normal draws, z = randn(200, 1) after rng('default') (the Mersenne Twister
seeded with 5489, MATLAB's ziggurat transform for randn), is read at positions 100-199 (0-based),
and the table is filled down its columns:
    d(row r, column c) = round(70 + 0.325 * z[100 + 10 * (c - 1) + (r - 1)], 3)      # mm
i.e. normrnd(70, 0.325) in MATLAB terms.

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit
outputs of the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those). The
re-implementation reproduces MATLAB's randn to about 1e-15 (checks.py prints the first draws against
the values MATLAB documents); replay.m uses MATLAB's own randn under MATLAB and a port of the same
recipe under GNU Octave.

Run:  python replay.py     (needs only numpy)
Writes compare.csv (all 100 cells: published, generated, diff). A cell counts as reproduced when it
equals the generated value rounded to the printed 3 decimals (|diff| <= 0.0005). The script exits
non-zero if any cell other than the four listed in NOT_REPRODUCED fails, or if one of those four
reproduces.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "Science-Progress-2020-PMC10450904-10.1177--0036850420959177-transmission-shaft-diameters.csv"
MEAN, SD = 70.0, 0.325
FIRST = 100            # stream position (0-based) of the first cell (row 1, column 1)
HALF_STEP = 0.0005     # half of the printed rounding step (3 decimals)
# (row, column) of the four printed cells that sit 0.0006-0.0008 below the generated value
NOT_REPRODUCED = {(8, 2), (5, 4), (4, 6), (2, 8)}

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
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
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


def main():
    with open(DATA, newline="", encoding="utf-8") as f:
        table = list(csv.DictReader(f))
    z = matlab_randn(FIRST + 100)
    header = ["row"]
    for c in range(1, 11):
        header += [f"col{c}_published", f"col{c}_generated", f"col{c}_diff"]
    out, ok, bad = [], 0, []
    for r in range(1, 11):
        line = [r]
        for c in range(1, 11):
            pub = float(table[r - 1][f"col{c}"])
            gen = MEAN + SD * float(z[FIRST + 10 * (c - 1) + (r - 1)])
            d = pub - gen
            line += [table[r - 1][f"col{c}"], repr(gen), "0" if d == 0 else f"{d:.2e}"]
            if abs(d) <= HALF_STEP + 1e-12:
                ok += 1
            else:
                bad.append((r, c, pub, gen, d))
        out.append(line)
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(out)
    for r, c, pub, gen, d in bad:
        print(f"not reproduced: row {r}, column {c}: published {pub:.3f}, generated {gen:.4f}, diff {d:.2e}")
    n = ok + len(bad)
    unexpected = {(r, c) for r, c, *_ in bad} ^ NOT_REPRODUCED
    if unexpected:
        print("cells whose status differs from NOT_REPRODUCED:", sorted(unexpected))
    print(f"{ok} of {n - len(bad)} claimed cells reproduced exactly at their printed precision (3 decimals)"
          if not unexpected else f"{ok} of {n} cells reproduced")
    sys.exit(0 if not unexpected else 1)


if __name__ == "__main__":
    main()

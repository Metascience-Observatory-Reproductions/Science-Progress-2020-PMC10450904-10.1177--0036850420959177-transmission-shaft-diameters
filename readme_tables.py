"""Print the README's 'Published vs generated' HTML table from compare.csv (run replay.py first)."""
import csv
import math
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).resolve().parent / "compare.csv", newline="")))


def printed(x):
    return math.floor(abs(x) * 1000 + 0.5) / 1000 * (1 if x >= 0 else -1)


out = ["<table>", "<tr><th rowspan=\"2\">row</th>" +
       "".join(f"<th colspan=\"2\">col {c}</th>" for c in range(1, 11)) + "</tr>",
       "<tr>" + "<th>pub.</th><th>gen.</th>" * 10 + "</tr>"]
for r in rows:
    cells = []
    for c in range(1, 11):
        p, g = r[f"col{c}_published"], printed(float(r[f"col{c}_generated"]))
        gs = f"{g:.3f}"
        same = abs(float(p) - g) < 1e-9
        cells.append(f"<td>{p}</td><td>{gs if same else '<b>' + gs + '</b>'}</td>")
    out.append(f"<tr><td>{r['row']}</td>" + "".join(cells) + "</tr>")
out.append("</table>")
print("\n".join(out))

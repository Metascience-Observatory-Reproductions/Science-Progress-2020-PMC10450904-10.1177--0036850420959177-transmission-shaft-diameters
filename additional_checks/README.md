# Additional checks

`second_reproduction/` is a second, independent reproduction of Table 3, made when the PMC PDF
screen found the same MATLAB `rng(0)` / `randn` draws among the 98 plotted values on page 8 of the
article PDF. It reaches the same result from the figure side and has its own `README.md`,
`replay.py`, `replay.m` and `checks.py`, plus an `rngdetect screen` of Table 3 in other value
orders (`screen/`). Run `python replay.py` and `python checks.py` inside `second_reproduction/`.

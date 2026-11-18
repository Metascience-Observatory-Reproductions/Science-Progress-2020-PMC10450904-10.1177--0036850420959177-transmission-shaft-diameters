# Additional checks

`second_reproduction/` is a second, independent reproduction of Table 3, made when the PMC PDF
screen found the same MATLAB `rng(0)` / `randn` draws among the 98 plotted values on page 8 of the
article PDF. It reaches the same result from the figure side and has its own `README.md`,
`replay.py`, `replay.m` and `checks.py`, plus an `rngdetect screen` of Table 3 in other value
orders (`screen/`). Run `python replay.py` and `python checks.py` inside `second_reproduction/`.

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

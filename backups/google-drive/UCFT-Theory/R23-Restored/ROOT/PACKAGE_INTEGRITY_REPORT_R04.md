# R04 PACKAGE INTEGRITY REPORT

## Pre-package verification

- Frozen R03 baseline ZIP integrity: PASS.
- Frozen R03 baseline SHA-256:
  `d906c88cd17d0f66c3bb197f2e68eb3f61befca2f2732a0698d6c9f2857c7329`.
- Deterministic R04 runs reproduced against R03: 55/55 PASS.
- R03 peak axial resistance and peak path parameter differences: both exactly zero in the retained comparison.
- Run-level SHA-256 manifests checked: 67.
- Files checked against run-level manifests: 38,426.
- Run-level SHA-256 failures: 0.
- Matrix NPZ files opened and required fields checked: 18,684; failures: 0.
- Material-state NPZ files opened and required fields checked: 18,684; failures: 0.
- Files before the root manifest was generated: 38,537.
- Uncompressed directory byte count before the root manifest was generated:
  10,968,940,123 bytes.

## Root and archive verification

`ALL_SHA256SUMS_R04.txt` is the root file manifest. The standard split ZIP
archive and its individual-volume hashes are generated only after this report
and all calculation records are frozen. Their verification results are recorded
in the sibling archive checksum file.

No theory, physical parameter, anonymous input, discretization level, nonlinear
solution rule, path-following rule, or R03 result was changed during these
checks. The isolated E7R5K2/M2 trace directory was deterministically replayed
once because two initially written material NPZ containers lacked a ZIP central
directory; its replacement reproduced the same R03 peak, path counters, and
full formal peak state, and all 1,711 files in its renewed manifest passed.

# NZ-SCCM ANALYTICAL MATRIX v0.6 D19C

This package is a direct continuation of D19/D19R.

## Identity

- Runtime production evaluation contains **no plate-surface or through-thickness Gauss quadrature**.
- D19R direct spatial integration is used **offline** to condense each frozen panel/mode/imperfection model into piecewise Chebyshev residual surfaces.
- The closure identity is `OFFLINE_CONDENSED_PIECEWISE_CHEBYSHEV`.
- It is **not** a proof of strict symbolic identity to every non-polynomial D19R material branch.

## Frozen Swartz production batch

- 24 panels;
- modes `m=1..5`;
- perfect and `b/400` same-mode imperfect models;
- 120 candidate structural models;
- no panel-specific tuning and no test-load back-fitting.

## Main outputs

- `NZ_SCCM_ANALYTICAL_MATRIX_v0.6_D19C_REPORT.md`
- `results/D19C_MACHINE_SUMMARY.json`
- `results/D19C_GATE_STATUS.json`
- `results/D19C_SWARTZ24_ALL_CANDIDATES.csv`
- `results/D19C_SWARTZ24_PANEL_ENVELOPES.csv`
- `results/D19C_SWARTZ24_PATHS.csv`
- `audit/D19C_DIRECT_GAUSS_EQUILIBRIUM_AUDIT_SUMMARY.json`
- `audit/D19C_M6_M7_UPPER_BOUND_DIAGNOSTIC.csv`

## Reproduction

From the package root:

```bash
python src/run_d19c_production.py
pytest -q
```

The archived coefficient surfaces permit runtime reproduction without spatial quadrature. Rebuilding those coefficient surfaces invokes the documented offline D19R quadrature stage.

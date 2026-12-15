# UCFT_L0_PATH_SOLVER_V2

This package is a newly generated **Layer-0 path-style production prototype** for UCFT plate axial-compression capacity calculations.

It is intentionally not an ACTIVESET solver and intentionally not a full black-box finite-difference Newton solver.

## Solver identity

```text
UCFT L0 solver = two-way plate second-order path updater
               + local panel state updater
               + event detector
               + path peak extractor
```

## Explicit non-goals

- No case-level S0/S1/S2 preclassification.
- No PBL independent axial load contribution.
- No explicit PBL spring energy.
- No full center-difference Jacobian as production default.
- No hidden calibration to Case-1 or Case-2 target capacities.

## Command

```bash
python -m ucft_l0_path_solver.cli configs/examples/case1_Q9V3L8.json output_case1
```

or after installation:

```bash
ucft-l0-path configs/examples/case1_Q9V3L8.json output_case1
```

## Output

The solver writes input echo, solver contract, local panel precomputation, path points, local panel states, event logs, summary, and SHA-256 checksums.

## Certification status

This is a code-generation package and a production-flow prototype, not a formal R03/R04 certified solver.  Its purpose is to preserve the correct computation order and prevent drift back into ACTIVESET / S0-S1-S2 case classification.

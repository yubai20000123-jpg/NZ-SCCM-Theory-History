# NZ-SCCM-BU ACQI v0.1 D10

## Purpose

Adaptive Continuum Quadrature Integration for the one-complete-control-halfwave reduced U channel.

## Run a gate case

```bash
PYTHONPATH=src python run_gate.py 21 --target 1.45 --max-level 1 --max-cells 64 --max-z-level 1
```

Optional local-root continuation audit:

```bash
PYTHONPATH=src python run_gate.py 21 --target 1.45 --material-policy continuation
```

## Frozen boundaries

- one B-channel-selected complete halfwave;
- one global amplitude A;
- b/200 imperfection;
- Nguyen source U/TC/TT/CC/TCX material equations;
- no cross-mode minimum-Pu selection;
- no constitutive smoothing or experimental calibration;
- new integration histories are built by full accepted-path replay.

## Current status

ACQI v0.1 is a gate-stage diagnostic implementation. It is not yet authorized for a published 24-panel production result until Case 1, 9, 23 and 21 gates and spatial/thickness convergence are complete.

## D10 corrected replay status

The current implementation re-equilibrates every previously accepted load level after any x-y or thickness quadrature refinement. Fixed-amplitude history replay is superseded. Case 1 and Case 9 early failure gates pass; Case 21 and Case 23 full peak gates remain pending because equilibrium-consistent replay exceeded the 15-minute execution gate.

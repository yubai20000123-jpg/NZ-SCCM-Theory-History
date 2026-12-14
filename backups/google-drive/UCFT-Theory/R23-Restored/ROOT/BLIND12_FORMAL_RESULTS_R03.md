# BLIND12 FORMAL RESULTS R03

**Numerical status: 12/12 FORMAL PASS**  
**Blind-isolation status: EXCEPTION (two non-numerical lines exposed by one broad search)**

The values below are the results of the independent R03 unified-residual implementation. No historical Case result, old solver output, or target capacity was read or used for calibration.

| Anonymous ID | Nu (MN) | lambda_u | Accepted discretization | Path pts | Newton | Matrices | Rejected |
|---|---:|---:|---|---:|---:|---:|---:|
| P7K4M2 | 6.053242475 | 0.0025042404 | `L4_G4_C20x20x9_S10x10` | 42 | 110 | 153 | 0 |
| Q9V3L8 | 7.332847898 | 0.0015757049 | `L4_G4_C20x20x9_S10x10` | 17 | 65 | 84 | 0 |
| R2H7X5 | 29.341639503 | 0.0038056647 | `L4_G4_C20x20x9_S10x10` | 28 | 96 | 179 | 1 |
| T6N1C9 | 3.364659930 | 0.0032870348 | `L4_G4_C20x20x9_S10x10` | 30 | 98 | 130 | 0 |
| W4B8J3 | 6.697965124 | 0.0008073749 | `L4_G4_C24x24x11_S12x12` | 14 | 45 | 623 | 2 |
| Y5D2F7 | 7.331104526 | 0.0016578385 | `L4_G4_C20x20x9_S10x10` | 17 | 64 | 81 | 0 |
| A8S6U1 | 19.385677991 | 0.0029775852 | `L4_G4_C20x20x9_S10x10` | 24 | 79 | 103 | 0 |
| C3G9P4 | 3.440703816 | 0.0028693224 | `L4_G4_C24x24x11_S12x12` | 38 | 106 | 147 | 0 |
| E7R5K2 | 7.448230600 | 0.0018349362 | `L4_G4_C32x32x15_S20x20` | 21 | 74 | 812 | 11 |
| H2M8V6 | 8.277587057 | 0.0015514876 | `L4_G4_C28x28x13_S16x16` | 17 | 67 | 90 | 0 |
| L9T4Q1 | 4.293845556 | 0.0027781517 | `L4_G4_C20x20x9_S10x10` | 36 | 97 | 133 | 0 |
| N6X3A8 | 3.777615069 | 0.0011150375 | `L4_G4_C20x20x9_S10x10` | 14 | 48 | 65 | 0 |

## Formal gates

- Theoretical blockers: 0.
- Zero-load, force–energy, 25-block Jacobian, symmetry, perfect-local, amplitude, rollback, and arclength checks: 8/8 PASS.
- Final accepted paths: 298 points, 949 Newton iterations, 2600 matrix assemblies, and 14 rejected steps.
- All convergence work: 55 complete path runs, 1393 accepted points, 4631 Newton iterations, 10478 matrix assemblies, and 50 rejected steps.

## Accepted adjacent convergence pairs

| Anonymous ID | Integration pair | Mode pair | Peak refinement |
|---|---|---|---|
| P7K4M2 | Q0->Q1 | M1->M2 | PASS (`Δlambda=5.501e-09`) |
| Q9V3L8 | Q0->Q1 | M1->M2 | PASS (`Δlambda=9.213e-09`) |
| R2H7X5 | Q0->Q1 | M1->M2 | PASS (`Δlambda=3.214e-09`) |
| T6N1C9 | Q0->Q1 | M1->M2 | PASS (`Δlambda=7.663e-09`) |
| W4B8J3 | Q1->Q2 | M1->M2 | PASS (`Δlambda=6.405e-09`) |
| Y5D2F7 | Q0->Q1 | M1->M2 | PASS (`Δlambda=4.270e-09`) |
| A8S6U1 | Q0->Q1 | M1->M2 | PASS (`Δlambda=8.562e-09`) |
| C3G9P4 | Q1->Q2 | M1->M2 | PASS (`Δlambda=3.463e-09`) |
| E7R5K2 | Q3->Q4 | M1->M2 | PASS (`Δlambda=7.698e-09`) |
| H2M8V6 | Q2->Q3 | M1->M2 | PASS (`Δlambda=3.506e-09`) |
| L9T4Q1 | Q0->Q1 | M1->M2 | PASS (`Δlambda=3.825e-09`) |
| N6X3A8 | Q0->Q1 | M1->M2 | PASS (`Δlambda=6.938e-09`) |

## Perfect-local interpretation

Q9V3L8 retained all 28 local increments on the exact zero-amplitude trivial branch to numerical magnitude below `1.3e-19 mm`. Its Schur-condensed local tangent did not cross zero before the ideal-plastic stress cap, so no artificial local non-trivial branch was created. This is the R03 continuous-residual result for this parameter set, not a skipped branch check.

## Result boundary

These are anonymous Layer-0 model results under the locked R03 kinematics, material laws, local Galerkin closure, quadrature, and modal convergence contract. They have not been compared with, relabeled as, or calibrated to any historical Case result. Layer-1 classification remains downstream.

## Blind-isolation exception

One broad Markdown terminology search inadvertently returned one non-numeric line from each of the two forbidden historical summary files. Neither line contained a capacity, path, parameter mapping, solver code, or numerical result, and neither was used. The numerical 12/12 PASS therefore remains an independent implementation result, but this package does not claim perfect zero-contact blind isolation.

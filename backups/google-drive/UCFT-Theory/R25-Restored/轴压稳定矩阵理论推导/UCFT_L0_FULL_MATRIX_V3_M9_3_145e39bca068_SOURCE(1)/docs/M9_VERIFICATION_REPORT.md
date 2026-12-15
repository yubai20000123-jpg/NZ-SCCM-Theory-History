# M9 verification report

## Scope

M9 completes the formal output and audit layer on top of the unchanged M8 unified equilibrium path. It provides:

- formal refinement of a valid path-force maximum and a unique `Nu`;
- complete JSON/CSV serialization of the equilibrium path and its force components;
- per-subplate output, including `rho_i(lambda)` as a derived post-processing quantity;
- pointwise direct-force versus energy-reaction closure;
- deterministic Ritz, quadrature, continuation-step, and imperfection-reduction studies;
- a transparent Excel workbook reconstructed from the immutable JSON/CSV outputs.

M9 does not feed `Nu`, `rho`, convergence labels, or a control-mechanism classification back into Layer-0. It does not create the M10 batch database.

## Formal peak refinement

The production peak search starts from the M8 discrete prepeak/peak/postpeak bracket. Each refinement trial is corrected on the same unified residual at a nearby load parameter; no response curve is manufactured by interpolation. The local load bracket is translated when necessary so that both ascending and descending corrected states are present, and then reduced until the parameter/force criteria are met.

For the deterministic M9 audit case:

```text
path mode                         imperfect_direct
path status                       postpeak_complete
Nu                                4,112,611.177473848 N
Nu                                4.112611177473847 MN
lambda_u                          0.0037998812917471184
left slope                        +1,121,870.398127032 N
right slope                       -1,093,875.025244131 N
peak parameter interval           1.626123751156689e-06
peak force interval               0.4306588349863887 N
```

The opposite signs of the left and right slopes verify a local force maximum. These values belong only to the deterministic M9 audit case; they are not Case-1 or Case-2 results.

## Formal output contract

The generated result set is:

```text
summary.json
path.csv
subplates.csv
rho.csv
force_energy.csv
dofs.csv
peak_core_states.csv
peak_shell_states.csv
convergence.csv
M9_TRANSPARENT_AUDIT.xlsx
```

The path output contains `lambda`, the complete dynamic `q`, `N`, `Nc`, `Ns+`, `Ns-`, residual metrics, step size, Newton iterations, continuation method, events, and the independently refined peak.

For every subplate and recorded path point, M9 exports:

- side and subplate index;
- selected half-wave;
- `A0`, incremental `A`, and total `A0+A`;
- mean longitudinal/compressive stress;
- yield ratio and `rho`;
- elastic critical stress;
- local residual/restoring quantities;
- material energy and axial-force contribution;
- width, thickness, width/thickness, and axial-length/width ratios.

The post-processing definition is

\[
\rho_i(\lambda)=\frac{\bar\sigma_{c,i}(\lambda)}{f_{y,i}}.
\]

It is not capped and is never passed back into the residual, Jacobian, or path solver.

## Pointwise force and energy-reaction closure

At every converged path point,

\[
N=N_c+N_s^++N_s^-
\]

is compared with

\[
N_{energy}=\frac{1}{a_c}\frac{\partial U}{\partial\lambda}.
\]

The deterministic audit gives:

```text
all path points pass              True
maximum absolute error            0 N
maximum relative error            0
```

The Excel workbook independently reproduces the force sum and `rho` definitions with cell formulas rather than copied values.

## Numerical convergence audit

### Ritz level

```text
Level-1 Nu                         4,112,611.177473848 N
Level-2 Nu                         4,112,611.177473847 N
relative change                   2.2646e-16
status                            PASS
```

### Through-thickness quadrature

```text
z2 Nu                              4,112,611.177473848 N
z3 Nu                              3,891,535.851787718 N
z4 Nu                              3,888,197.502076813 N
z2 -> z3 relative change          5.6809e-02
z3 -> z4 relative change          8.5859e-04
status                            PASS_FINE_PAIR_WITH_COARSE_ORDER_WARNING
```

The `z3 -> z4` pair is convergent at the recorded tolerance, but `z2` is not a production-converged thickness rule.

### Continuation step

```text
scale 1.00 Nu                      4,112,611.177473848 N
scale 0.95 Nu                      3,961,875.260233364 N
scale 0.90 Nu                      3,961,875.240694375 N
1.00 -> 0.95 relative change      3.8047e-02
0.95 -> 0.90 relative change      4.9318e-09
status                            PASS_FINE_PAIR_WITH_COARSE_BRANCH_SENSITIVITY
```

The two fine levels agree, but the original coarse step follows a different equilibrium-path neighborhood. The difference is retained as a branch-sensitivity warning rather than hidden.

### Imperfection reduction

```text
scale 1.00 Nu                      4,112,611.177473848 N
scale 0.80 Nu                      4,129,130.122822516 N
scale 0.60 Nu                      4,104,909.562140756 N
status                            CHECK_EXECUTED_NOT_YET_ASYMPTOTIC
```

The available sequence is nonmonotonic and does not yet demonstrate an asymptotic zero-imperfection limit. It is therefore an executed diagnostic, not a passed limiting study.

## Verification and release boundary

```text
M9 implementation                 PASS
formal JSON/CSV output            PASS
formal peak and unique Nu         PASS
per-subplate rho                  PASS_POSTPROCESS_ONLY
pointwise force-energy closure    PASS
Excel transparent audit           PASS
Ritz convergence                  PASS
quadrature fine-pair convergence  PASS_WITH_COARSE_WARNING
step fine-pair convergence        PASS_WITH_BRANCH_WARNING
imperfection-to-zero limit        OPEN
M10 authorization                 NO
```

M10 remains blocked until the coarse-step branch sensitivity and the non-asymptotic imperfection sequence are resolved or explicitly accepted as database-generation boundaries.

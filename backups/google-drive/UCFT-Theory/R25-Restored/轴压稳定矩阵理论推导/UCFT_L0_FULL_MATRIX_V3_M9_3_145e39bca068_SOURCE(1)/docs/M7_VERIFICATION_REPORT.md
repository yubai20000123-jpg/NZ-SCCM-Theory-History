# M7 verification report

## Scope

M7 completes the perfect-system flat branch, tangent-singularity monitoring,
critical-point refinement, full zero-mode reconstruction, positive/negative
nontrivial branch launch, and Nguyen Chapter-4 theory-limit check. It does not
implement the formal M8 continuation path, analytic Jacobian, peak search, `Nu`,
`rho`, or Excel output.

## Implemented objects

- `PerfectBifurcationSettings`;
- `PerfectFlatBranchPoint` and `PerfectFlatBranch`;
- `StabilitySpectrum`;
- `CriticalBifurcationPoint`;
- `BranchLaunchResult` and `BranchLaunchPair`;
- `NguyenChapter4LinearizedCheck`;
- perfect flat-branch Newton solver;
- complete-tangent exact Schur condensation;
- exact condensed real-eigenvalue and singular-value monitoring;
- bisection critical refinement;
- full right zero-mode reconstruction;
- augmented positive/negative branch corrector;
- Nguyen Chapter-4 tangent-pencil theory-limit audit.

## Deterministic audit case

The deterministic case has eight dynamic DOFs:

```text
in-plane Ritz DOFs             5
global out-of-plane DOFs       1
upper local DOFs               1
lower local DOFs               1
```

The upper and lower shells are physically symmetric so the perfect flat branch is an
exact invariant subspace. The lower local equation uses a different retained
half-wave candidate, which removes an otherwise simultaneous local eigenvalue
without changing the flat membrane equilibrium.

## Flat branch

```text
lambda                         N / N          minimum real eigenvalue
0                              0              99.52844179536672
0.0001                         176987.5247     78.92844179536671
0.0003                         530881.2849     37.72844179536670
0.00055                        973070.1928    -13.77155820463334
```

```text
maximum out-of-plane coordinate on flat branch    0
maximum transverse residual                        1.2363443602225743e-12
```

A deliberately extension–bending-asymmetric check changes the lower shell thickness
from `4.0 mm` to `4.5 mm`. Its zero-out-of-plane trial leaves a transverse residual of
`595.6514474031273`; M7 rejects that state as a non-invariant flat subspace instead of
continuing a false flat branch.

## Refined bifurcation

```text
critical lambda                 0.0004831477880477906
critical axial force            854846.6193809629 N
bracket width                   5.960464478753369e-11
refinement iterations           22
minimum real eigenvalue        -2.5424781804054834e-06
smallest singular value         2.5392266910106156e-06
||K_T phi||inf                  2.5392266920174286e-06
```

The independently available upper local Yun elastic condition gives

```text
lambda_cr,Yun                   0.0004831477757056587
relative difference             2.5545252505790685e-08
```

The critical full mode is dominated by the first upper local amplitude while
retaining its coupled global component. No DOF or coupling term is deleted.

The condensed tangent symmetry error is `0.22605166948204866`. This is recorded
rather than hidden. It confirms why the exact nonsymmetric tangent eigenvalue and
smallest singular value are used instead of treating the symmetrized tangent as the
production criterion before M8.

## Positive and negative branch launch

For a projection amplitude of `0.001 mm`:

```text
positive branch converged       True
positive corrector iterations   3
positive lambda                 0.0004831532017129928
positive scaled residual        2.0131793712371854e-12
positive projection             +0.001

negative branch converged       True
negative corrector iterations   3
negative lambda                 0.0004831425919968598
negative scaled residual        1.5447512077237442e-12
negative projection             -0.001
```

Both points solve the same unified residual with the scalar projection constraint.
Neither is a placeholder path point or a prescribed local-state switch.

## Nguyen Chapter-4 degeneration

The zero-load condensed tangent and the elastic flat-branch tangent at
`lambda=0.0001` define the first-order pencil `K0 + lambda Kg`.

```text
Chapter-4 pencil lambda_cr      0.00048314777570566335
M7 refined lambda_cr            0.0004831477880477906
relative error                  2.5545242203865805e-08
mode correlation                0.9986378451269934
```

This verifies the intended perfect-wall tangent-stability degeneration without
introducing Nguyen's ordinary-concrete material parameters or a separate case
solver.

## Test and static-audit result

```text
pytest                          159 passed
compileall                      PASS
clean-room runtime audit        PASS
git diff --check                PASS
```

## Boundary status

```text
PERFECT_FLAT_BRANCH             PASS
NONINVARIANT_FLAT_REJECTION     PASS
MINIMUM_EIGENVALUE_MONITOR      PASS
SMALLEST_SINGULAR_VALUE         PASS
CRITICAL_POINT_REFINEMENT       PASS
FULL_ZERO_MODE                  PASS
POSITIVE_BRANCH_LAUNCH          PASS
NEGATIVE_BRANCH_LAUNCH          PASS
NGUYEN_CH4_DEGENERATION         PASS
FORMAL_SOLVE_PATH               ABSENT_BY_DESIGN
ANALYTIC_JACOBIAN               DEFERRED_TO_M8
PEAK_NU_RHO                     ABSENT_BY_DESIGN
```

Machine-readable values are stored in `docs/M7_BIFURCATION_AUDIT.json`.

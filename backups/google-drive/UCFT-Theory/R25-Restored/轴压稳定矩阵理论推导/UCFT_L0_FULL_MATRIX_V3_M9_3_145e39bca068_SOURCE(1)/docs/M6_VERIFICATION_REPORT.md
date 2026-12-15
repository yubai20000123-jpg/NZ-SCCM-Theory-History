# M6 verification report

## Scope

M6 completes the physical residual assembly and the centered finite-difference
Jacobian development baseline.  It does not implement the formal path solver,
perfect-system bifurcation, analytic Jacobian, peak search, `Nu`, `rho`, or Excel
output.

## Implemented objects

- `FullResidualSystem`;
- `ResidualEvaluation` and compression-positive `AxialForceDecomposition`;
- deterministic transactional `MaterialStateBundle`;
- UHPC volume virtual-work integration;
- independent upper/lower longitudinal scalar shell virtual-work integration;
- actual subplate averaged compression stress passed to every M5 local row;
- complete residual ordering
  `[R_qu, R_qv, R_eta, R_A_plus, R_A_minus]`;
- centered finite-difference Jacobian and all 25 named blocks;
- load-parameter residual derivative;
- verification-only stable fixed-load Newton solve;
- Nguyen Chapter-6 small-imperfection tangent degeneration check.

## Test and static-audit result

```text
pytest                         152 passed
compileall                     PASS
clean-room runtime audit       CLEAN_ROOM_PASS
git diff --check               PASS
```

## Deterministic M6 audit

The formal example retains 20 dynamic DOFs:

```text
global equilibrium DOFs        13
local Galerkin DOFs             7
finite-difference blocks       25
```

Zero-load imperfect-reference closure:

```text
max |R(0,0;q0)|                0
N(0)                           0 N
energy reaction                0 N
```

Force and energy checks at the deterministic nonlinear audit state:

```text
N total                         73297.62131872811 N
N core                          35927.07663042844 N
N upper shell                   15584.03625129587 N
N lower shell                   21786.508437003788 N
direct vs virtual-work error    0 N
energy derivative abs. error    3.3817195799201727e-07 N
energy derivative rel. error    4.613682571246166e-12
```

Finite-difference Jacobian directional check:

```text
maximum absolute error          7.134675979614258e-04
relative error                  7.934405498654522e-12
condition number                5.860250346647444e+05
```

The condition number is reported as an audit property, not converted into a
mechanism classification or a path event.

## Low-load imperfect response

A reduced stable M6 regression case with simultaneous global and local imperfections
was solved at \(\lambda=10^{-7}\):

```text
converged                       True
Newton iterations               1
scaled residual norm            1.1612937256620924e-13
global amplitude                1.7685327512562356e-05 mm
upper local amplitude           1.0121657958541613e-05 mm
lower local amplitude           6.324420552152094e-06 mm
```

The nonzero amplitudes arise continuously from the same residual; no local activation
state or artificial branch equation is used.

## Nguyen Chapter-6 degeneration

Relative differences between the unified nonlinear equilibrium and its tangent
predictor for \(\lambda=10^{-6},10^{-7},10^{-8}\) are:

```text
3.827452991895121e-03
1.3964125057583578e-03
5.063586560601251e-04
```

The error decreases monotonically as the load tends to zero.  This verifies the
intended Nguyen Chapter-6 degeneration without introducing a separate Nguyen solver.

## Boundary status

```text
FULL_RESIDUAL_ZERO_IDENTITY     PASS
DIRECT_FORCE_DECOMPOSITION      PASS
ENERGY_REACTION_CLOSURE         PASS
ALL_25_FD_BLOCKS                PASS
LOW_LOAD_IMPERFECT_RESPONSE     PASS
NGUYEN_CH6_DEGENERATION         PASS
FORMAL_SOLVE_PATH               ABSENT_BY_DESIGN
PERFECT_BIFURCATION             DEFERRED_TO_M7
ANALYTIC_JACOBIAN               DEFERRED_TO_M8
PEAK_NU_RHO                     ABSENT_BY_DESIGN
```

The machine-readable values are recorded in `docs/M6_RESIDUAL_AUDIT.json`.

## Distribution validation

The committed full project archive is extracted into a clean directory and verified before
release. The source commit is recorded by the archive repository itself and by the incremental
update manifest.

```text
pytest                          152 passed
M6 deterministic audit         PASS
clean-room audit                CLEAN_ROOM_PASS
compileall                      PASS
```

The M6 incremental patch is also applied with `git am --3way` to an untouched M0-M5
repository at `f9e54f6` and independently verified:

```text
commit subject                  Implement M6 complete residual and finite-difference Jacobian
pytest                          152 passed
M6 deterministic audit         PASS
clean-room audit                CLEAN_ROOM_PASS
compileall                      PASS
```

A locally generated `git am` commit hash may differ from the source hash because local
committer metadata is recorded; patch content, parent baseline, commit subject and all
verification results are checked instead of assuming hash identity.

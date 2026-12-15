# M4 verification report

## Scope

M4 implements and verifies the stress-free imperfect reference configuration. It separates `w0` from `Delta w`, supports simultaneous global and independent upper/lower local imperfections, retains every global-local cross term, and provides exact kinematic derivatives.

M4 does not create a local Galerkin residual, global equilibrium residual, continuation path, peak, `Nu`, or `rho`. The complete residual identity `R(0,0;q0)=0` is reserved for M6; M4 verifies its necessary pointwise kinematic and constitutive prerequisite.

## Implemented checks

- global initial amplitudes match the global modal collection exactly;
- each subplate retains its own signed local initial amplitude;
- local initial defects are not scaled by global mode weights;
- positive local amplitude is outward on both shell sides;
- no local half-wave candidate is silently selected when multiple candidates remain;
- reference, increment, and current total fields satisfy `wt=w0+Delta w`;
- relative-reference von Karman strains retain all initial/increment and global/local cross terms;
- incremental curvature is generated only by `Delta w`;
- exact strain and curvature linearizations match centered finite differences;
- zero generalized increments and zero load give zero strain, zero curvature, zero UHPC stress, and zero steel stress despite nonzero imperfections.

## Deterministic audit results

| Metric | Result | Acceptance limit |
|---|---:|---:|
| Zero-reference maximum strain | 0 | 1.0e-13 |
| Zero-reference maximum curvature | 0 | 1.0e-13 |
| Zero-reference maximum UHPC stress / MPa | 0 | 1.0e-10 |
| Zero-reference maximum steel stress / MPa | 0 | 1.0e-10 |
| Core membrane-linearization maximum absolute error | 4.72196934331e-13 | 5.0e-8 |
| Core membrane-linearization maximum relative error | 4.72196934331e-13 | 5.0e-7 |
| Shell membrane-linearization maximum absolute error | 5.03212556802e-13 | 5.0e-8 |
| Shell membrane-linearization maximum relative error | 5.03212556802e-13 | 5.0e-7 |
| Curvature-linearization maximum absolute error | 7.06663155455e-15 | 5.0e-8 |
| `wt-w0-Delta w` maximum error | 1.11022302463e-16 | 1.0e-13 |
| Local half-wave candidates explicitly audited | 17 | all supplied candidates |

The outward sign check returned `+1.0` on the upper shell and `-1.0` in global-z on the lower shell for equal positive outward amplitudes.

## Repository-wide gate

The release gate includes:

```text
pytest
M4 deterministic kinematics audit
M3 deterministic material audit
M2 deterministic basis audit
clean-room import audit
compileall
wheel build
forbidden legacy-symbol scan
```

Final repository result: `117 passed`; clean-room audit: `CLEAN_ROOM_PASS`; compilation: `PASS`; wheel build with the already-installed local build backend and `--no-build-isolation`: `PASS`.

## Result

```text
M4_INITIAL_REFERENCE_CONFIGURATION_STATUS = PASS
ZERO_LOAD_POINTWISE_STRAIN_AND_STRESS = PASS
FULL_RESIDUAL_ZERO_IDENTITY = DEFERRED_TO_M6
PATH_PEAK_NU_OR_RHO_CREATED = FALSE
NEXT_MILESTONE = M5_UNIFIED_CONTINUOUS_LOCAL_GALERKIN_RESIDUAL
```

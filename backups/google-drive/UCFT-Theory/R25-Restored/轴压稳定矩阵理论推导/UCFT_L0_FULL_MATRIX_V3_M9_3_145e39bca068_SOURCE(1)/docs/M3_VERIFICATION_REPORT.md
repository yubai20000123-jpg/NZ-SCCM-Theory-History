# M3 verification report

## Scope

M3 implements and verifies only the current Layer-0 constitutive plugins and their transactional state contract. It does not implement M4 reference-configuration kinematics, M5 local Galerkin residuals, any global equilibrium path, a peak load, `Nu`, or `rho`.

## Implemented plugins

| Case material definition | Plugin model ID |
|---|---|
| `uhpc_core` | `uhpc_spectral_uniaxial_v1` |
| `steel_shell` | `steel_ideal_plastic_v1` |

## UHPC verification

The deterministic audit covers distinct biaxial compression, mixed tension-compression, repeated compression, and repeated tension. Every smooth-state analytic tangent passed centered finite-difference comparison.

| Metric | Result | Acceptance limit |
|---|---:|---:|
| Maximum tangent absolute error / MPa | 6.30246349829e-05 | 1.0e-2 |
| Maximum tangent relative error | 2.56600030137e-06 | 1.0e-4 |
| Maximum tangent asymmetry / MPa | 9.09494701773e-13 | 1.0e-10 |
| Maximum plane-stress closure residual / MPa | 7.24398319107e-12 | 1.0e-7 |
| Maximum energy-gradient error / MPa | 2.83569558945e-08 | 1.0e-5 |
| Zero-origin elastic tangent error / MPa | 0 | 1.0e-10 |

At exact zero strain, the locked elastic plane-stress tangent is selected. A centered finite difference is not treated as a differentiability check at that junction because the supplied tension and compression scalar laws can have different one-sided slopes. This exception is explicit and confined to the exact junction; all smooth nonzero audit states pass finite differences.

The UHPC plugin also passed:

- stress-free zero state;
- exact linear-elastic plane-stress limit in compression;
- principal-direction rotation covariance;
- repeated-principal-strain continuous-limit tangent;
- conservative energy-gradient equality;
- immutable response arrays;
- invalid-trial commit rejection.

## Steel verification

The audit covers elastic tension/compression and ideal-plastic tension/compression, away from the nondifferentiable yield corner.

| Metric | Result | Acceptance limit |
|---|---:|---:|
| Maximum tangent absolute error / MPa | 8.50923242979e-06 | 1.0e-4 |
| Maximum tangent relative error | 4.13069535427e-11 | 1.0e-6 |
| Maximum physical stress-cap error / MPa | 0 | 1.0e-12 |

The elastic tangent is `Es`; the ideal-plastic plateau tangent is physically zero. No Ramberg-Osgood law or hidden material-level tangent floor is present.

## Transactional state verification

| Check | Result |
|---|---|
| Trial did not mutate committed state | TRUE |
| Rollback preserved committed state | TRUE |
| Commit matched converged trial | TRUE |
| Rejected later trial did not pollute committed state | TRUE |

## Repository-wide verification

The final release gate runs:

```text
pytest
M3 deterministic material audit
clean-room import audit
compileall
forbidden legacy-symbol scan
```

Final release-gate result: `101 passed`; clean-room audit: `CLEAN_ROOM_PASS`; compilation: `PASS`. The Git hash is reported in the package handoff.

## Result

```text
M3_MATERIAL_PLUGIN_STATUS = PASS
PHYSICAL_TANGENT_REGULARIZATION_EMBEDDED = FALSE
PATH_PEAK_NU_OR_RHO_CREATED = FALSE
NEXT_MILESTONE = M4_INITIAL_IMPERFECTION_REFERENCE_CONFIGURATION
```

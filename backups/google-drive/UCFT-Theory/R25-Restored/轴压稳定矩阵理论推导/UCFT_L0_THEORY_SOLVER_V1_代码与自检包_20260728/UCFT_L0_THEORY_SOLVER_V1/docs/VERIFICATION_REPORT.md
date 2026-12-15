# V3 aggregate verification report

- Milestone: M0-M6 clean-room complete-residual foundation
- Package version: `0.6.0`
- Test command: `pytest -q`
- Result: `152 passed`
- M6 audit command: `PYTHONPATH=src python tools/verify_m6_residual.py`
- Result: `PASS`
- Clean-room command: `PYTHONPATH=src python tools/verify_clean_room.py`
- Result: `CLEAN_ROOM_PASS`
- Compile command: `python -m compileall -q src tests tools`
- Result: `PASS`
- Offline wheel command: `python -m pip wheel . --no-deps --no-build-isolation`
- Result: `PASS`, package `ucft_l0_theory-0.6.0-py3-none-any.whl`
- Git branch: `main`
- Runtime dependency on V2: none detected
- Files copied from V2: none
- Placeholder path/peak/`Nu`/`rho`: absent by design

## Milestone registers

- M2 basis and quadrature: `docs/M2_BASIS_AUDIT.json`
- M3 constitutive plugins: `docs/M3_MATERIAL_AUDIT.json`
- M4 initial-reference kinematics: `docs/M4_KINEMATICS_AUDIT.json`
- M5 local Galerkin equations: `docs/M5_LOCAL_GALERKIN_AUDIT.json`
- M6 complete residual/Jacobian: `docs/M6_RESIDUAL_AUDIT.json`

## M6 closure highlights

- Complete residual size follows the dynamic DOF layout.
- All 25 finite-difference Jacobian blocks are present.
- `R(0,0;q0)=0` is exact for simultaneous global/local imperfections.
- Direct stress-integrated force equals the virtual-work energy reaction exactly.
- Centered material-energy differentiation agrees with direct total force to a
  relative error of `4.613682571246166e-12` in the deterministic audit.
- Independent directional differentiation agrees with the assembled
  finite-difference Jacobian to a relative error of `7.934405498654522e-12`.
- Stable imperfect low-load global and local amplitudes are nonzero from the first
  tested load increment.
- Nguyen Chapter-6 tangent-predictor error decreases monotonically as load tends to
  zero.

The formal path solver remains absent. M7 begins with the perfect flat branch,
minimum-eigenvalue monitoring, critical-point refinement, zero eigenvector, and
positive/negative nontrivial branch launch.

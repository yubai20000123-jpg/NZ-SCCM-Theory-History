# Verification report

- Milestone: M0-M2 clean-room foundation
- Package version: `0.2.0`
- Test command: `pytest -q`
- Result: `68 passed`
- M2 audit command: `PYTHONPATH=src python tools/verify_m2_basis.py`
- Result: `PASS`
- Clean-room command: `PYTHONPATH=src python tools/verify_clean_room.py`
- Result: `CLEAN_ROOM_PASS`
- Compile command: `python -m compileall -q src tests tools`
- Result: `PASS`
- Git branch: `main`
- Runtime dependency on V2: none detected
- Files copied from V2: none
- Placeholder path/peak/`Nu`/`rho`: absent by design

## M2 numerical audit highlights

- Level-5 in-plane basis: 21 axial and 20 transverse functions.
- Maximum axial end-boundary residual: `0.0`.
- Maximum transverse area-mean residual: `9.111e-16`.
- Maximum in-plane RMS-squared error: `4.996e-15`.
- Maximum in-plane Gram identity error: `4.996e-15`.
- Minimum in-plane Gram singular value: `0.9999999999999972`.
- Maximum global sine boundary residual: `1.133e-15`.
- Maximum local clamped value/normal-slope boundary residual: `4.746e-17`.
- Maximum local raw RMS-squared error against `2.25`: `8.438e-15`.
- Maximum tested Gauss polynomial integral absolute error: `1.673e-10`.

The full deterministic register is stored in `docs/M2_BASIS_AUDIT.json`.

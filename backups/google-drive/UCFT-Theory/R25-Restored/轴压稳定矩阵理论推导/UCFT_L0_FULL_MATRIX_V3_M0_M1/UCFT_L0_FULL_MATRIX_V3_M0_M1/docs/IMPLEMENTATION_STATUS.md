# V3 implementation status

## Completed

### M0 — Engineering and locks

- Independent project/package/test layout.
- Authoritative Markdown and machine-readable locks.
- Hash manifest.
- Formal input schema foundation.
- Clean-room runtime dependency test.
- Forbidden legacy symbol test.
- Windows installation/bootstrap script.
- Independent Git repository baseline.

### M1 — Geometry and dynamic DOF foundation

- `stiffener_positions`.
- `subplate_widths`.
- `equal_internal_stiffeners`.
- Independent upper/lower shell partitions.
- Scalar or per-subplate thickness, material ID, imperfection, mid-surface position, and half-wave candidates.
- Automatic derivation of width/thickness and axial-length/width ratios.
- Dynamic DOF slices and labels.

## Explicitly absent

The following are not stubbed with fake outputs:

- unified physical residual;
- local Galerkin residual;
- Jacobian;
- Newton/continuation;
- bifurcation branch switching;
- path, peak, `Nu`, `rho`;
- Excel numerical audit.

These will enter only through M2-M9 in the order fixed by `THEORY_LOCK.md`.

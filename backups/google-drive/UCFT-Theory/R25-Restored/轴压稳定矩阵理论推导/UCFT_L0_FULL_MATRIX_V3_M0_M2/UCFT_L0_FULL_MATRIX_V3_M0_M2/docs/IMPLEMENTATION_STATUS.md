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

### M2 — Production basis and quadrature foundation

- Locked total-degree in-plane Ritz levels 1-5.
- Axial Jacobi(2,2)-bubble × transverse Legendre family.
- Transverse Legendre tensor family without the constant rigid-translation mode.
- Area-RMS normalization for both in-plane families.
- Four-edge simply supported global sine modes with unique mode-pair validation.
- Four-edge clamped compact-support local modes for every subplate and every candidate half-wave.
- Raw global peak-amplitude and raw Yun local-amplitude conventions preserved.
- Analytic value, first derivative, and second derivative fields.
- Mapped Gauss-Legendre interval and rectangular tensor-product quadrature.
- Boundary, zero-mean, RMS, orthogonality, Gram-rank, derivative, and integral verification.

## Explicitly absent

The following are not stubbed with fake outputs:

- UHPC or steel physical material plugins;
- initial-imperfection reference-configuration kinematics;
- unified physical residual;
- local Galerkin residual;
- Jacobian;
- Newton/continuation;
- bifurcation branch switching;
- path, peak, `Nu`, `rho`;
- Excel numerical audit.

These enter only through M3-M9 in the order fixed by `THEORY_LOCK.md`.

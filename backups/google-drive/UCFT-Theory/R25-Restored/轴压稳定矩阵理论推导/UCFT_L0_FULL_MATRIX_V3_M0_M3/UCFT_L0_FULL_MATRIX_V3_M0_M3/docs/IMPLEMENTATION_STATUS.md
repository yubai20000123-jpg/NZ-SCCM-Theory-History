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

### M3 — Constitutive material plugins

- Strict case schema for the two currently locked material plugins.
- Material-definition IDs separated from reusable plugin model IDs.
- `uhpc_spectral_uniaxial_v1` with:
  - locked UHPC compression and tension uniaxial curves;
  - tension-positive/compression-negative sign convention;
  - implicit principal plane-stress Poisson closure;
  - exact principal normal tangent;
  - exact spectral consistent tangent including principal-direction rotation;
  - repeated-principal-strain continuous limit;
  - conservative energy density and branch/event reporting.
- `steel_ideal_plastic_v1` with:
  - total-strain ideal elastic-perfectly-plastic stress cap;
  - elastic physical tangent `Es` and plateau physical tangent zero;
  - exact strain energy density and yield events.
- Immutable material responses and states.
- Transactional `trial/commit/rollback` lifecycle so rejected Newton/path attempts cannot alter the last committed state.
- Deterministic finite-difference tangent, energy-gradient, closure, stress-cap, and lifecycle audit.
- No material-level numerical tangent floor is hidden in the physical stress response.

## Explicitly absent

The following are not stubbed with fake outputs:

- initial-imperfection reference-configuration kinematics;
- unified physical residual;
- local Galerkin residual;
- global Jacobian;
- Newton/continuation;
- bifurcation branch switching;
- path, peak, `Nu`, `rho`;
- Excel numerical audit.

These enter only through M4-M9 in the order fixed by `THEORY_LOCK.md`.

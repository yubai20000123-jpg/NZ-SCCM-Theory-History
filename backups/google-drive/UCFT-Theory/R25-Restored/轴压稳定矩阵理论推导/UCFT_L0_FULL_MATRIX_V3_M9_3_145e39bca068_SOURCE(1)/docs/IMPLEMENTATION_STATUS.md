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


### M4 — Initial-imperfection reference configuration

- Immutable global imperfection amplitudes in the exact global-mode order.
- Independent signed local imperfection amplitudes for every upper/lower subplate.
- Explicit separation of reference geometry `w0`, loading increment `Delta w`, and current geometry `wt`.
- Positive local amplitudes defined outward from the UHPC core and mapped consistently to global z.
- Relative-reference von Karman membrane strain with all global/local and initial/increment cross terms.
- Incremental curvature generated only by loading increments.
- Exact dynamic-DOF kinematic linearization with respect to `q` and `lambda`.
- Explicit local half-wave candidate configuration without deleting unselected candidates.
- Zero-load pointwise strain, curvature, UHPC stress, and steel stress verification.

### M5 — Unique continuous local Galerkin residual

- Complete Yun `k_crx` and `k_p` coefficient implementation.
- Division-free local residual regular at the perfect-plate origin.
- Exact perfect trivial branch and natural critical-tangent condition.
- Continuous nonzero-imperfection forcing from the first nonzero load.
- Exact derivatives with respect to local amplitude and averaged compressive stress.
- Candidate catalog preserving every supplied half-wave.
- Exactly one explicitly selected equation per dynamic local DOF.
- Direct Rayleigh/Galerkin integral recovery of `k_crx`.
- Steel Poisson ratio added as a required local-plate elastic property.

### M6 — Complete residual and finite-difference Jacobian

- Complete residual assembly in the dynamic DOF order.
- UHPC core volume virtual work with full M4 strain derivatives.
- Independent upper/lower longitudinal scalar shell virtual work.
- Local shell bending condensed once in the Yun equation; no duplicate local bending energy.
- Actual subplate average compression stress coupled into each continuous M5 row.
- Direct `N_c`, `N_s+`, `N_s-`, and total force recovery.
- Material-energy reaction closure.
- Transactional material-state bundles at deterministic quadrature points.
- Centered finite-difference Jacobian with all 25 named blocks.
- Complete `R(0,0;q0)=0` residual identity.
- Stable low-load imperfect-response regression and Nguyen Chapter-6 tangent degeneration.

### M7 — Perfect-system bifurcation and branch launch

- Perfect-reference validation requiring all global and local initial imperfections to vanish.
- In-plane Newton solution of the flat axial branch with every out-of-plane coordinate fixed exactly at zero.
- Full-residual invariance gate: a flat point is accepted only when the complete transverse residual rows also vanish; extension–bending-asymmetric non-invariant sections are rejected.
- Complete finite-difference tangent partition and exact in-plane Schur condensation.
- Minimum numerically real eigenvalue of the exact condensed tangent as the signed crossing indicator.
- Smallest singular value, condensed symmetry error, condition numbers, and full null-mode residual as independent diagnostics.
- First sign-change bracket and bisection refinement of the critical load.
- Full right zero-vector reconstruction, including condensed-out in-plane coordinates.
- Augmented positive/negative branch correction using the same M6 residual and a scalar modal projection equation.
- Nguyen Chapter-4 elastic tangent-pencil degeneration check.

### M8 — Analytic Jacobian and unified path continuation

- Exact complete Jacobian `dR/dq` and load derivative `dR/dlambda`.
- Material and geometric tangent terms from the verified M3-M6 formulation.
- Exact second kinematic derivatives allocated on demand.
- All 25 named dynamic blocks retained.
- Exact local-row chain rule through the integrated subplate-average shell stress.
- Independent finite-difference `hybrid_check` for the tangent and load column.
- Unique public `solve_path(case)` entry point.
- Direct imperfect continuation from the stress-free zero-load reference.
- Perfect flat branch, analytic-tangent bifurcation refinement, positive/negative launch, and nontrivial continuation.
- Damped and line-searched Newton corrections.
- Adaptive load-control increments and scaled pseudo-arclength continuation.
- Trial/commit/rollback-safe rejected steps.
- Valid post-peak equilibria and provisional discrete peak bracketing.

### M9 — Formal outputs, peak, rho, and transparent audit

- Formal same-residual peak refinement and unique `Nu` over valid equilibria.
- JSON/CSV path, force component, DOF, material-state, and per-subplate exports.
- Pointwise `N = Nc + Ns+ + Ns-` and energy-reaction closure.
- Per-subplate `rho_i(lambda)` as output-only post-processing.
- Formula-based Excel transparent audit reconstructed from immutable outputs.
- Ritz, quadrature, continuation-step, and imperfection-reduction studies.
- Recorded warnings: coarse-step branch sensitivity and non-asymptotic imperfection sequence.
- M10 remains unauthorized pending resolution or explicit acceptance of those warnings.

## Explicitly absent

The following are not stubbed with fake outputs:

- batch parameter database and Layer-1 inputs.

M10 is deliberately absent. It remains blocked by the recorded M9 convergence warnings.

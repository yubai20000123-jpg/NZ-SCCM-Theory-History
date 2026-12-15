# Architecture decisions

1. The package namespace is `ucft_l0_theory`; no V2 package is imported.
2. Geometry, DOF, basis-function, and basis-system definitions are immutable after validation.
3. Upper and lower shell sides are represented independently.
4. Subplate counts are produced from input geometry, never from hard-coded case layouts.
5. DOF layout is produced from counts and mode collections, never from a fixed total.
6. Constitutive updates return trial responses and must not mutate committed state.
7. No fake default material behavior exists. M3 adds only the two explicitly locked plugin factories through a strict catalog; the generic registry remains an opt-in extension point.
8. `solve_path` is deliberately not exposed before the unified residual and continuation system exist.
9. In-plane Ritz indices use a nested total-degree order with no parity filtering.
10. In-plane functions are area-RMS normalized because their generalized coordinates are numerical Ritz coefficients.
11. Global sine modes retain raw peak-amplitude scaling, preserving the meaning of modal imperfection amplitudes.
12. Local clamped modes retain the Yun raw scaling `max(phi)=4`, preserving the local amplitude and imperfection convention required by the later Galerkin mapping.
13. Every supplied local half-wave candidate is represented; M2 does not preselect a candidate or classify the controlling mechanism.
14. Local modes are extended by zero outside their own subplate and satisfy zero value and zero normal slope at the support boundary.
15. Gauss-Legendre rules are stateless mathematical utilities and contain no physical solver logic.
16. M3 material-definition keys (for example `uhpc_core`) are case-local references; plugin model IDs (for example `uhpc_spectral_uniaxial_v1`) identify reusable constitutive implementations.
17. The UHPC plugin follows the complete-matrix lock: scalar UHPC curves are coupled only by the implicit principal plane-stress Poisson closure; no biaxial-strength enhancement, tension-compression reduction, confinement enhancement, or Nguyen ordinary-concrete parameter is introduced.
18. The UHPC consistent tangent includes both the implicit principal normal tangent and the spectral principal-direction rotation derivative. A diagonal principal tangent followed by a simple coordinate rotation is not accepted as the production tangent.
19. The repeated-principal-strain tangent uses the continuous spectral limit rather than direct division by the principal-strain gap.
20. The exact zero-strain UHPC state selects the locked elastic plane-stress tangent. Centered finite differences are not interpreted as a differentiability test at that scalar tension/compression junction when the supplied one-sided slopes differ.
21. The steel plugin is a total-strain ideal elastic-perfectly-plastic law. It is not a Ramberg-Osgood model and contains no S0/S1/S2 state machine or yield/buckling preclassification.
22. Material plugins return physical stress and physical consistent tangent. Optional tangent floors for later global Newton regularization must be applied explicitly outside the material law and must never alter physical stress or energy.
23. Material responses and states are immutable. A material point evaluates every trial from its committed state; only a converged valid trial may be committed, and rollback discards the trial without changing the committed state.
24. Constitutive energy is part of the plugin contract and is independently checked by verifying that its strain gradient equals the returned stress at smooth states.
25. Initial global and local imperfections are immutable geometry inputs. They do not occupy generalized solution DOFs and cannot be overwritten by loading increments.
26. M4 uses one common global-z coordinate while defining positive local amplitude as outward from the UHPC core. The side sign is therefore applied once at the local-field mapping boundary.
27. The local half-wave selection object identifies a kinematic/Galerkin candidate configuration only. It neither classifies the governing mechanism nor removes any supplied candidate; an implicit default exists only when every subplate has exactly one candidate.
28. Relative-reference von Karman strain is evaluated from `w0` and `Delta w` directly. No global/local cross term, initial/local term, or quadratic increment term is pre-deleted.
29. Incremental curvature is derived from `Delta w` only. M4 exposes total mathematical shell curvature but does not decide later residual-energy bookkeeping.
30. Exact kinematic linearizations are returned in the full dynamic DOF order. They are not mislabeled as the complete equilibrium Jacobian.
31. M4 verifies zero pointwise strain and constitutive stress at `q=0, lambda=0`; the assembled residual identity is intentionally deferred until the physical residual exists in M6.
32. M5 uses the algebraically undivided Yun equation as the production local residual. The divided average-stress formula is exposed only away from `A+A0=0`; no singular quotient is evaluated at the perfect origin.
33. The current averaged shell stress enters M5 as a compression-positive scalar supplied by the later global assembly. M5 does not approximate or fabricate that stress from a case label.
34. Every real local DOF has one and only one active continuous equation for an explicit half-wave candidate. The candidate catalog retains all alternatives for later candidate studies.
35. Steel Poisson ratio is a required elastic plate property in the material definition. Adding it does not change the scalar ideal-plastic stress law.
36. Yield strength does not switch or replace the M5 equation. Yielding, amplitude extrema, and controlling mechanisms are later path events.
37. M6 global rows are assembled by direct internal virtual work. UHPC uses the complete 2D stress vector through the core thickness; Layer-0 steel remains the locked longitudinal scalar material.
38. Shell scalar strain contains the complete local/global von Kármán membrane field but receives only global incremental curvature through `z_mid`; local plate bending is already condensed in the Yun-Galerkin row and is not counted twice.
39. Each local Galerkin row receives the actual compression-positive area-average of its own shell stress field. No guessed critical stress, `rho`, or case classification enters the residual.
40. Direct axial force is compression-positive and recovered by stress integration divided by axial length. The same value is independently available as the material-energy reaction because `d epsilon_x/d lambda=-1`.
41. M6 material states are bundled in deterministic quadrature order. Every residual and finite-difference perturbation starts from one committed bundle; only an explicitly accepted trial bundle may be committed.
42. The M6 finite-difference Jacobian retains all 25 block combinations. It is the development baseline, not the M8 production analytic Jacobian.
43. The M6 fixed-load Newton routine is a verification-only stable low-load tool. It is not named or exposed as `solve_path`, has no branch switching, adaptive continuation, arc length, peak search, `Nu`, or `rho`.
44. Nguyen Chapter-6 behavior is tested as the small-load tangent degeneration of the same unified imperfect residual, never as a separate case-specific solver.
45. M7 accepts a perfect flat branch only when every global and local initial imperfection is zero; a vanishing imperfection seed is a branch-selection device after bifurcation, not part of the perfect reference geometry.
46. Solving only the in-plane rows does not by itself establish a flat equilibrium. The full out-of-plane residual rows must also vanish within tolerance; otherwise the zero-out-of-plane subspace is non-invariant and M7 rejects it rather than manufacturing a flat branch.
47. Physical upper/lower asymmetry is supported by the complete residual, but an extension–bending-asymmetric perfect system may have no flat branch. Such a case must proceed through the general M8 nonlinear path rather than the M7 perfect-flat workflow.
48. The in-plane Ritz coordinates are eliminated from the complete tangent only by exact Schur condensation. This is an algebraic transformation of the same matrix and is not a physical DOF, mode, subplate, or coupling simplification.
49. Before the M8 analytic-Jacobian work, the exact condensed finite-difference tangent may be nonsymmetric because its rows combine different residual formulations and units. The production signed indicator is therefore the minimum numerically real eigenvalue of the exact condensed matrix; the symmetric-part spectrum is diagnostic only.
50. A critical point is not accepted from a sign change alone. M7 also records the smallest singular value and reconstructs a full right zero mode whose complete-tangent residual must satisfy the null tolerance.
51. The full right mode restores the condensed in-plane coordinates through `phi_m=-K_mm^{-1}K_mb phi_b`; a bifurcation vector containing only out-of-plane entries is not treated as the complete mode.
52. Positive and negative branch launches solve the same unified residual together with one modal-projection equation. The projection prevents Newton correction from collapsing to the trivial branch and does not constitute a new material state or local activity equation.
53. M7 branch launches are isolated corrected equilibria, not a formal continuation path. No peak, post-peak validity classification, `Nu`, or `rho` is inferred from them.
54. Nguyen Chapter-4 behavior is tested as the elastic perfect-branch tangent-pencil limit of the same V3 system, without importing Nguyen ordinary-concrete material parameters or a separate finite-element solver.
55. M8 differentiates the verified M6 residual; it does not redefine any M3 material response, M4 reference strain, M5 local equation, or M6 force convention.
56. The production global tangent retains both `B_i^T D B_j` and the exact stress-weighted second kinematic derivative. Omitting either term is not accepted as the complete M8 Jacobian.
57. Exact second kinematic derivatives are allocated only when requested by analytic-tangent assembly. This is a memory implementation choice, not a matrix or coupling simplification.
58. Every analytic Jacobian evaluation returns all 25 named block combinations even when a particular block happens to evaluate numerically to zero at a special state.
59. The local Yun row derivative is formed by exact chain rule through the actual area-averaged shell stress derivative; no critical-stress surrogate or effective-width derivative replaces it.
60. `hybrid_check` solves with the analytic tangent and compares against independent centered finite differences. Absolute and scale-aware relative errors are both retained.
61. `solve_path(case)` is the unique formal M8 path entry. Perfect and imperfect systems differ only in mathematical branch handling, not in physical residual or material equations.
62. An imperfect system starts at the assembled stress-free zero-load reference and develops global/local amplitudes continuously. No nominal buckling threshold activates a new equation.
63. Perfect-system flat-branch operations and branch launch use the M8 analytic tangent. If the zero-out-of-plane subspace is non-invariant, the system follows the general complete nonlinear path rather than a false perfect branch.
64. Load control uses a tangent predictor and damped/line-searched Newton corrector with adaptive increment growth/reduction. A rejected attempt rolls material states back to the last accepted equilibrium.
65. Pseudo-arclength adds one path-parameterization equation to the same physical residual. It is not a local activity condition, state transition, or replacement equilibrium model.
66. A discrete force decrease only creates a provisional peak bracket. A later higher force invalidates it; formal peak refinement and the name `Nu` are reserved for M9.
67. M8 path objects deliberately expose neither `Nu` nor `rho`. Valid post-peak equilibria are physical path data, not yet a finalized capacity or design reduction output.

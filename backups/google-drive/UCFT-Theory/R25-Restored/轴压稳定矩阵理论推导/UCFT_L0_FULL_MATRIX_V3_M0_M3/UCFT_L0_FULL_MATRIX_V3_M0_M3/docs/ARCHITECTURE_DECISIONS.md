# Architecture decisions

1. The package namespace is `ucft_l0_v3`; no V2 package is imported.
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

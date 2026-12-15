# Architecture decisions

1. The package namespace is `ucft_l0_v3`; no V2 package is imported.
2. Geometry, DOF, basis-function, and basis-system definitions are immutable after validation.
3. Upper and lower shell sides are represented independently.
4. Subplate counts are produced from input geometry, never from hard-coded case layouts.
5. DOF layout is produced from counts and mode collections, never from a fixed total.
6. Constitutive updates return trial responses and must not mutate committed state.
7. The material registry remains empty until M3; fake material behavior is prohibited.
8. `solve_path` is deliberately not exposed before the unified residual and continuation system exist.
9. In-plane Ritz indices use a nested total-degree order with no parity filtering.
10. In-plane functions are area-RMS normalized because their generalized coordinates are numerical Ritz coefficients.
11. Global sine modes retain raw peak-amplitude scaling, preserving the meaning of modal imperfection amplitudes.
12. Local clamped modes retain the Yun raw scaling `max(phi)=4`, preserving the local amplitude and imperfection convention required by the later Galerkin mapping.
13. Every supplied local half-wave candidate is represented; M2 does not preselect a candidate or classify the controlling mechanism.
14. Local modes are extended by zero outside their own subplate and satisfy zero value and zero normal slope at the support boundary.
15. Gauss-Legendre rules are stateless mathematical utilities and contain no physical solver logic.

# Architecture decisions

1. The package namespace is `ucft_l0_v3`; no V2 package is imported.
2. Geometry objects are immutable after validation.
3. Upper and lower shell sides are represented independently.
4. Subplate counts are produced from input geometry, never from hard-coded case layouts.
5. DOF layout is produced from counts and mode collections, never from a fixed total.
6. Constitutive updates return trial responses and must not mutate committed state.
7. The material registry is empty by default in M0/M1; fake material behavior is prohibited.
8. `solve_path` is deliberately not exposed before the unified residual and continuation system exist.

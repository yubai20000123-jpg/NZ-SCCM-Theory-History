# UCFT Layer-0 Solver Flow Contract V2

## 1. Correct computation order

1. Read geometry, materials, partitions, imperfections, integration, and path controls.
2. Validate Layer-0 contract:
   - PBL is boundary-only.
   - Total force is `N = Nc + Ns_plus + Ns_minus`.
   - Local subplates remain independent state objects.
3. Precompute Ritz/global shape data and local panel buckling parameters.
4. Advance along average compressive strain `lambda`.
5. At each path point, recover:
   - global deflection and second-order strain;
   - UHPC stress/tangent;
   - steel shell stress/tangent;
   - local panel effective stress/tangent/state;
   - `Nc`, `Ns+`, `Ns-`, `N`;
   - tangent bending stiffness and stability margins.
6. Detect events.
7. Extract `Nu = max N(lambda)` over the recorded path.

## 2. S0/S1/S2 boundary

S0/S1/S2 or similar wording may only be used as output labels for local states.  It may not select a case-level solver branch.

## 3. Perfect local panels

When `A0 = 0` and the panel is pre-critical, the local trivial branch is kept at `A = 0`; the solver must not perturb every `A_i` using a full finite-difference Jacobian in production mode.

## 4. Upgrade points

The present local post-buckling branch is intentionally isolated in `local_panel.update_local_panel`.  Future formula upgrades must replace that local law without changing the global path structure.

## 5. Evidence policy

This V2 package is not a formal certification result.  Formal use requires Case-1/Case-2 path regression, Jacobian audit, convergence audit, and independent implementation comparison.

# BLIND12 IMPLEMENTATION AUDIT R03

**Status:** PASS TO FORMAL CONVERGENCE

## Independence

The implementation was written under `src/ucft_blind12_r03` from the R03
equations. It does not import, call, inspect, copy, or read any UCFT solver
package, test directory, cache, path table, or historical capacity result.
The only case data used at run time are the inherited and SHA-verified
`ANONYMOUS_INPUTS.json`.

The separate source-isolation audit records one non-numerical two-line search
exception involving forbidden historical Markdown files. Those lines were not
capacity results, code, formulas used by the implementation, or run-time
inputs. Consequently the implementation/result independence tests pass, while
the stronger claim of zero file contact is explicitly withdrawn.

## Implemented equation chain

1. Area-RMS Jacobi/Legendre in-plane Ritz bases and the locked Level sequence.
2. Simply supported sine global modes and the locked G sequence.
3. Individually parameterized, clamped local subplate functions with
   \(\max\phi=4\).
4. Incremental von Kármán strains relative to the initially imperfect,
   stress-free configuration.
5. UHPC full-thickness quadrature with the signed uniaxial compression/tension
   skeleton, implicit Poisson spectral plane-stress closure, and consistent
   tangent including principal-direction rotation.
6. Upper/lower scalar ideal-elastoplastic shell integration without tangent
   floors, artificial hardening, or viscosity.
7. The unique division-free R03 Galerkin residual for every local subplate.
8. Full residual
   \([R_u,R_v,R_\eta,R_{A^+},R_{A^-}]^T\) and all 25 Jacobian block classes.
9. Rank-revealing SVD Newton, fixed row scales, locked line-search factors,
   adaptive load control, and locked scaled pseudo-arclength continuation.
10. Schur-condensed monitoring of perfect-local coordinates, critical-point
    refinement, reconstructed zero modes, and deterministic positive/negative
    seeding.
11. Direct force partition, material energy, peak refinement, and complete
    path records.

## Important mixed-residual boundary

The global \(u,v,\eta\) rows are continuum virtual-work equations. The local
rows are the locked semi-analytical Galerkin equations. Therefore the formal
Jacobian is generally non-symmetric. The implementation verifies
\(\partial R/\partial q\) directly and does not silently replace this system
with a symmetric Hessian.

## Trial/commit/rollback

The present steel and UHPC laws are path-independent but use the same
trial-only assembly contract that a stateful plugin would use. A failed
Newton/line-search evaluation returns no mutation to the accepted point.
The repeated-assembly rollback check is bitwise identical.

## Prohibited constructs audit

No occurrence is used in the formal equation path for:

- S0/S1/S2;
- active sets or \(R_A=A\) rows;
- \(A_u\) equation switching;
- elastic/inelastic buckling preclassification;
- Ramberg–Osgood steel;
- positive tangent floors or viscous regularization;
- fixed 80/360 mm geometry or fixed total DOF;
- Case-specific equations or target-capacity calibration.

## Pre-formal gate

`audit_results.json` and `BLIND12_SELF_CHECK_REPORT_R03.md` record PASS for
zero load, direct-force/energy closure, all 25 Jacobian blocks, reflected
upper/lower exchange, Q9V3L8 perfect-local behavior, Y5D2F7 amplitude
interpretation, rollback, and arclength direction continuity.

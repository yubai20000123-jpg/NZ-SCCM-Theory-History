# M7 perfect-system bifurcation

Implemented here:

- exact perfect flat branch with `eta=A+=A-=0`, accepted only when every complete transverse residual row also vanishes;
- rejection of non-invariant zero-out-of-plane states caused by physical extension–bending asymmetry;
- complete finite-difference tangent from the M6 residual;
- exact Schur elimination of in-plane Ritz coordinates;
- minimum signed eigenvalue and smallest singular value monitoring;
- critical-point bisection refinement;
- right zero-mode reconstruction in the full dynamic DOF space;
- physical positive/negative branch launch by an augmented projection corrector;
- Nguyen Chapter-4 `K + lambda S` theory-limit check.

Not implemented here:

- a formal `solve_path` API;
- adaptive continuation or pseudo-arc length;
- analytic Jacobian;
- peak search, `Nu`, `rho`, or post-peak classification.

Those remain M8-M9 work.

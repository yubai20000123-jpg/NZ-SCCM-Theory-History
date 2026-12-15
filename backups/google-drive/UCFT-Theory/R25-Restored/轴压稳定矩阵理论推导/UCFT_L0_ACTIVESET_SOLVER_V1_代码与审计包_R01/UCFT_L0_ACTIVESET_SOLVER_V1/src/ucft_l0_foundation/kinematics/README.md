# Kinematics package — implemented through M4

This package implements the imperfect, stress-free reference configuration used by the complete Layer-0 system.

Implemented objects:

- independent global imperfection amplitudes `eta0`;
- independent local imperfection amplitudes `A0_plus[i]`, `A0_minus[i]`;
- separate loading increments `eta`, `A_plus[i]`, `A_minus[i]`;
- explicit local half-wave candidate selection without deleting unselected candidates;
- common global-z mapping in which positive local amplitude means outward from the UHPC core on either shell side;
- relative-reference von Karman membrane strain;
- incremental curvature generated only by loading increments;
- exact first kinematic linearization with respect to every generalized coordinate and the path parameter;
- zero-load, zero-strain and zero-stress reference checks.

No local Galerkin residual, global equilibrium residual, path, peak, `Nu`, or `rho` is defined here.

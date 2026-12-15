# R02 local-wave data

State labels are mandatory:

- `DIAGNOSTIC_R02_KINEMATIC_FIELD`: yield-first cases. A reconstructed R02 wave is diagnostic, not a production terminal deformation.
- `R06_LOCAL_YIELD_CAPACITY_WAVE`: local-buckling-first cases. The wave belongs to the first-local-yield capacity state used by R06.

R06 does **not** provide the actual post-yield terminal deformation history `U(P)`. Therefore these values must not be compared to FE peak bulge as if they were identical physical observables.

No pointwise wave grid is fabricated in this package. A grid may be added only by executing the explicit R02 field formula from the frozen source.

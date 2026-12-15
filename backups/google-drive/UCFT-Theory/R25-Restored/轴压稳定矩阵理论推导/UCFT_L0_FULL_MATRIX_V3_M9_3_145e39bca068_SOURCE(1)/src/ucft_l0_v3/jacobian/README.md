# Jacobian implementation status

M6 provides a centered finite-difference Jacobian of the complete physical residual.
Every column is evaluated from the same committed material state, and all 25 named
blocks are retained.

The formal analytic Jacobian, `hybrid_check`, adaptive continuation, and pseudo-arc
length remain reserved for M8.

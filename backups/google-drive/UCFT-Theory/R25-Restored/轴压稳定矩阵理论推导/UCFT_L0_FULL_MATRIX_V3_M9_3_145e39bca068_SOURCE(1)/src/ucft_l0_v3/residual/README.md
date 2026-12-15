# Residual implementation status

## M5 local component

Every real upper/lower shell subplate has one division-free continuous Yun-Galerkin
row:

\[
R_A=C_\sigma\left[k_{crx}A+H(2A_0A+A^2)(A+A_0)\right]
-\bar\sigma_c(A+A_0).
\]

## M6 complete residual

`full_system.py` assembles

\[
\mathbf R=[\mathbf R_{q_u},\mathbf R_{q_v},\mathbf R_\eta,
\mathbf R_{A^+},\mathbf R_{A^-}]^T.
\]

The global rows are UHPC volume virtual work plus independent upper/lower
longitudinal scalar shell virtual work.  The local rows use the actual averaged
compression stress obtained from each shell subplate integration.  Direct
compression-positive axial-force decomposition and material-energy reaction are
returned with every evaluation.

Local plate bending is condensed in the Yun row and is not duplicated as a local
through-thickness shell-bending energy in the scalar shell material integration.

`low_load.py` is verification-only.  It is not the formal continuation solver and
contains no bifurcation, peak, `Nu`, or `rho` logic.

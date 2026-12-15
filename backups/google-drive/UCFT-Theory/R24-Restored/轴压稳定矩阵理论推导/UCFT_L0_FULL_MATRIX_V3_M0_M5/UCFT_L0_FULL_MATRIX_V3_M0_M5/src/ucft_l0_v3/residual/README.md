# Residual modules

Implemented through M5:

- `local_galerkin.py`: one continuous Yun large-deflection Galerkin residual for every real upper/lower shell subplate, after an explicit half-wave candidate is selected.

The M5 equation is division-free:

\[
R_A=C_\sigma\left[k_{crx}A+H(2A_0A+A^2)(A+A_0)\right]-\bar\sigma_c(A+A_0).
\]

Here \(\bar\sigma_c\) is positive in compression. For \(A+A_0\ne0\), dividing by \(A+A_0\) recovers Yun's average-stress formula. The undivided form is the production residual because it remains regular at the perfect-plate origin:

- \(A_0=0\): \(A=0\) is an exact trivial branch and its tangent vanishes naturally at the elastic local critical stress;
- \(A_0\ne0\): the term \(-\bar\sigma_cA_0\) provides continuous imperfection forcing from the first nonzero load;
- no empirical local equation switch is used.

Full global residual assembly is deliberately absent until M6.

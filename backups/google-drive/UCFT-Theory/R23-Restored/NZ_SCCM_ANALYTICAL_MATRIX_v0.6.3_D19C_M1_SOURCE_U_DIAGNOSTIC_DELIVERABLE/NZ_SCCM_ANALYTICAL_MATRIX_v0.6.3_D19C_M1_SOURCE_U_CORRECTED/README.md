# NZ-SCCM Analytical Matrix v0.6.3 — D19C m=1 source-U diagnostic

This package directly continues D19/D19R with the fixed one-complete-representative-halfwave rule (`m=1`).

Implemented corrections:

1. Nguyen Table 5.1 nominal total reinforcement ratio is mapped as `p/(2*n_layers)` per direction and layer.
2. The D19R ordinary-concrete U branch restores Nguyen's equivalent-uniaxial secant iteration, Darwin–Pecknold dilation, biaxial peak envelope and Saenz response.
3. Flat-branch `K_AA` and `Pcr` use exact sine-shape area/thickness moments and no spatial quadrature.
4. Imperfect nonlinear branches use pseudo-arclength continuation through folds.

Formal status:

- Exact flat `Pcr`: 24/24 roots, but population accuracy FAIL (mean C/E 1.1922; MAPE 22.08%).
- Nonlinear closed-path apparent peaks: 24/24 found, but 5/24 fail independent direct-equilibrium topology audit (cases 3, 4, 7, 8, 22).
- Therefore Pu population and final production release are NOT AUTHORIZED.
- The next locked implementation target is the D19 topology-preserving state-front moment evaluator; the current 2D piecewise Chebyshev nonlinear surface cannot be the final production matrix.

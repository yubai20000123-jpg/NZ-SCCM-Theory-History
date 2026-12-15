# M6 theory-to-code mapping: complete residual and finite-difference Jacobian

## 1. Governing M6 object

M6 implements the single Layer-0 residual required by the authoritative V3 lock:

\[
\mathbf R(\mathbf q,\lambda;\mathbf q_0)
=
\begin{bmatrix}
\mathbf R_{q_u}\\
\mathbf R_{q_v}\\
\mathbf R_{\eta}\\
\mathbf R_{A^+}\\
\mathbf R_{A^-}
\end{bmatrix}
=\mathbf0.
\]

The dynamic unknown order is supplied by `DofLayout`; no fixed total DOF count is
used.  `FullResidualSystem.evaluate` assembles every row from the actual geometry,
basis, material definitions, initial imperfections, selected half-wave configuration,
and quadrature settings.

The older complete-matrix narrative is used only where it is consistent with the
highest-priority V3 migration lock.  Its former S0/S1/S2 and active-row equations are
not implemented.  The M5 division-free continuous Yun equation replaces those
superseded local state-switching rows.

## 2. UHPC core virtual work

For each global equilibrium coordinate \(q_r\in[\mathbf q_u,\mathbf q_v,\boldsymbol\eta]\),
M6 evaluates

\[
R_{c,r}
=
\int_{V_c}\boldsymbol\sigma_c^T
\frac{\partial\boldsymbol\varepsilon_c}{\partial q_r}\,dV.
\]

The point strain is

\[
\boldsymbol\varepsilon_c(z)
=
\boldsymbol\varepsilon_m+z\boldsymbol\kappa,
\]

where both \(\boldsymbol\varepsilon_m\) and \(\boldsymbol\kappa\) come from the M4
stress-free initial-reference kinematics.  The exact M4 kinematic derivative is used:

\[
\mathbf B_{c,r}
=
\frac{\partial\boldsymbol\varepsilon_m}{\partial q_r}
+z\frac{\partial\boldsymbol\kappa}{\partial q_r}.
\]

The current UHPC plugin is called independently at every in-plane/thickness
Gauss point.  M6 does not replace the plugin stress by a secant approximation or a
case-specific effective modulus.

## 3. Longitudinal scalar steel-shell virtual work

Layer 0 retains the locked longitudinal scalar steel law.  For subplate \(i\) on
side \(\pm\),

\[
R_{s,i,r}^{\pm}
=t_{s,i}^{\pm}
\int_{\Omega_{\ell i}^{\pm}}
\sigma_{sX,i}^{\pm}
\frac{\partial\varepsilon_{sX,i}^{\pm}}{\partial q_r}\,d\Omega.
\]

The shell midsurface longitudinal strain is assembled as

\[
\varepsilon_{sX,i}^{\pm}
=
\varepsilon_{mX,i}^{\pm}
+z_{s,i}^{\pm}\kappa_{gX}.
\]

Here \(\varepsilon_{mX,i}^{\pm}\) contains all M4 initial/global/local and
increment/global/local von Kármán cross terms.  The eccentric curvature term uses
only the incremental **global** curvature.  Local plate bending is already condensed
in the Yun-Galerkin local equation and is therefore not inserted again as a local
through-thickness steel-bending energy.  This is the explicit M6 bookkeeping choice
that prevents double counting.

All upper and lower subplates are integrated separately.  Their contributions are
summed only after their identities, material definitions, thicknesses, locations,
local amplitudes, and selected half waves have been retained.

## 4. Global equilibrium rows

The global rows are

\[
\mathbf R_g
=
\mathbf R_c+
\sum_{\pm}\sum_i\mathbf R_{s,i}^{\pm}.
\]

Average axial strain is prescribed by \(\lambda\), so the non-path generalized
coordinates have no separate external generalized-force vector in M6.  Axial
reaction is recovered after evaluation from the stress integrals.

The nonlinear M4 strain derivative makes the global \(\eta\) rows contain, without
manual term deletion:

- core and shell composite bending through the thickness/eccentricity terms;
- current membrane-force geometric work;
- global initial-imperfection forcing;
- global-local interaction terms;
- independent upper/lower-shell response.

## 5. Local-amplitude rows

For every real subplate M6 inserts exactly one M5 residual:

\[
R_{A_i}
=C_{\sigma i}
\left[k_{crx,i}A_i
+H_i(2A_{0i}A_i+A_i^2)(A_i+A_{0i})\right]
-\bar\sigma_{c,i}(A_i+A_{0i}).
\]

The compression-positive averaged shell stress is obtained from the actual M6
steel integration:

\[
\bar\sigma_{c,i}
=-\frac{1}{a_i b_i}
\int_{\Omega_{\ell i}}\sigma_{sX,i}\,d\Omega.
\]

Thus the local row is coupled to every generalized coordinate through the current
shell field.  M6 does not use a guessed critical stress, an imposed `rho`, a local
activity flag, or a substitute `R_A=A` row.

## 6. Direct force decomposition and energy reaction

Compression-positive forces are recovered as

\[
N_c=-\frac1{a_c}\int_{V_c}\sigma_{cX}\,dV,
\]

\[
N_s^{\pm}
=-\frac1{a_c}
\sum_i t_{s,i}^{\pm}
\int_{\Omega_{\ell i}^{\pm}}\sigma_{sX,i}^{\pm}\,d\Omega,
\]

\[
N=N_c+N_s^++N_s^-.
\]

Because \(\partial\varepsilon_X/\partial\lambda=-1\), M6 also returns

\[
N_{energy}
=
\frac1{a_c}\frac{\partial U_{material}}{\partial\lambda}.
\]

The deterministic audit verifies direct-force, virtual-work reaction, and a centered
finite-difference derivative of material energy independently.

## 7. Transactional material state

`MaterialStateBundle` stores deterministic core and shell integration-point states.
Every residual or finite-difference perturbation is evaluated from the same committed
state.  `FullResidualSystem.commit` accepts only the returned trial states, while
`rollback` restores a clean committed baseline.  Finite-difference columns cannot
pollute one another.

## 8. Finite-difference Jacobian

M6 provides the development baseline

\[
\mathbf K_T^{FD}
\approx
\frac{\mathbf R(\mathbf q+h_j\mathbf e_j,\lambda)
-\mathbf R(\mathbf q-h_j\mathbf e_j,\lambda)}{2h_j}.
\]

`finite_difference_jacobian` differentiates every residual row with respect to every
coordinate.  It exposes all 25 named blocks formed by

```text
q_u, q_v, eta, local_plus, local_minus
```

without theoretical pre-pruning.  The formal analytic Jacobian and `hybrid_check`
mode remain M8 work.

## 9. Zero-load identity

M6 closes the identity deferred by M4 and M5:

\[
\boxed{\mathbf R(\mathbf0,0;\mathbf q_0)=\mathbf0}
\]

for simultaneous nonzero global and local imperfections.  The same state has zero
direct axial force, zero reaction, and zero material energy.

## 10. Nguyen Chapter-6 degeneration check

For a small imperfect response at fixed \(\lambda\), linearizing the same unified
residual at \(\mathbf q=\mathbf0\) gives

\[
\mathbf K_T(\mathbf0,\lambda;\mathbf q_0)\,\mathbf q_{tan}
=-\mathbf R(\mathbf0,\lambda;\mathbf q_0).
\]

This is the initial-reference counterpart of Nguyen's small-imperfection tangent
amplification equation.  `nguyen_chapter6_tangent_predictor` is only a regression
limit of the unified residual; it is not a second model.  The audit uses a material
parameter set with equal tensile/compressive initial one-sided slopes so that the
origin is differentiable, and confirms that the tangent-predictor error decreases
monotonically as \(\lambda\to0\).

## 11. Deliberate M6 exclusions

M6 contains no:

- formal `solve_path` entry point;
- perfect-system bifurcation detection or eigenvector branch launch;
- analytic Jacobian;
- adaptive continuation or pseudo-arc length;
- peak search, `Nu`, `rho`, or post-peak classification;
- placeholder path or placeholder result.

Those remain assigned to M7-M9 by `THEORY_LOCK.md`.

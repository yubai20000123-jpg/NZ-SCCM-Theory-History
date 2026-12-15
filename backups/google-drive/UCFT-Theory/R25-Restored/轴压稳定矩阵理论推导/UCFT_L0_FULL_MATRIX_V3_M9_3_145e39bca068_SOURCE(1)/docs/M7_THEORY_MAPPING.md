# M7 theory-to-code mapping: perfect flat branch and bifurcation launch

## 1. Scope

M7 implements the perfect-system branch required by the authoritative V3 lock:

\[
\mathbf q_0=\mathbf0,
\qquad
\text{flat axial branch}
\rightarrow
\det\mathbf K_T=0
\rightarrow
\mathbf K_T\boldsymbol\phi=\mathbf0
\rightarrow
\mathbf q_{cr}\pm\delta\boldsymbol\phi.
\]

It operates only on the M6 unified physical residual

\[
\mathbf R(\mathbf q,\lambda;\mathbf0)=\mathbf0.
\]

M7 does not introduce a second stability model, a local activation state, an
empirical amplitude equation, a placeholder path, a peak, `Nu`, or `rho`.

## 2. Perfect flat branch

For a strictly perfect reference configuration, all global and local out-of-plane
increments are held at zero:

\[
\boldsymbol\eta=\mathbf0,
\qquad
\mathbf A^+=\mathbf0,
\qquad
\mathbf A^-=\mathbf0.
\]

The in-plane Ritz coordinates are solved from their exact M6 equilibrium rows:

\[
\mathbf R_m(\mathbf q_m,\mathbf0,\lambda)=\mathbf0,
\qquad
\mathbf q_m=[\mathbf q_u,\mathbf q_v]^T.
\]

This does not delete out-of-plane coordinates from the theory. It identifies the
invariant flat equilibrium subspace of a perfect, extension-bending-symmetric
system. Every out-of-plane coordinate is retained in the complete tangent used for
stability analysis.

`solve_perfect_flat_point` rejects any nonzero global or local initial imperfection.
It uses reduced Newton iteration only for the in-plane coordinates, with all trial
material evaluations starting from one committed state. A point is accepted only if
the complete out-of-plane residual rows also vanish. This full-residual invariance gate
prevents a physically extension–bending-asymmetric section from being mislabeled as
a flat branch merely because its in-plane rows can be solved. `trace_perfect_flat_branch`
advances through a user-supplied increasing sequence of load parameters and commits
each accepted flat state.

## 3. Full tangent and exact in-plane condensation

M7 uses the M6 finite-difference development tangent:

\[
\mathbf K_T^{FD}
=
\frac{\partial\mathbf R}{\partial\mathbf q}.
\]

Partition the dynamic coordinates into in-plane and bifurcation sets:

\[
\mathbf q=
\begin{bmatrix}
\mathbf q_m\\
\mathbf q_b
\end{bmatrix},
\qquad
\mathbf q_b=[\boldsymbol\eta,\mathbf A^+,\mathbf A^-]^T,
\]

\[
\mathbf K_T=
\begin{bmatrix}
\mathbf K_{mm}&\mathbf K_{mb}\\
\mathbf K_{bm}&\mathbf K_{bb}
\end{bmatrix}.
\]

Provided the in-plane block is nonsingular, exact Schur elimination gives

\[
\boxed{
\mathbf K_b^{cond}
=
\mathbf K_{bb}
-
\mathbf K_{bm}\mathbf K_{mm}^{-1}\mathbf K_{mb}
}.
\]

This is exact algebraic elimination of the complete tangent, not a physical or modal
reduction. The full tangent is singular if and only if the condensed tangent is
singular under this condition.

## 4. Stability indicator and singularity diagnostics

The M6 residual combines virtual-work rows and a division-free Yun-Galerkin row.
Their equation scaling is not guaranteed to produce a numerically symmetric
Jacobian before the M8 analytic-consistency work. Therefore M7 does **not** use the
smallest eigenvalue of the symmetrized matrix as the production criterion; that can
create a false zero when the exact tangent is nonsymmetric.

M7 monitors:

1. the minimum numerically real eigenvalue of the exact condensed tangent as the
   signed branch-stability indicator;
2. the smallest singular value as the scale-independent zero-singularity check;
3. the symmetry error as an audit diagnostic;
4. the reconstructed full-mode residual \(\|\mathbf K_T\boldsymbol\phi\|_\infty\).

The symmetric-part eigenvalues remain available for diagnosis only.

## 5. Critical-point refinement

`find_first_bifurcation_bracket` identifies the first adjacent flat-branch points
for which the minimum real condensed eigenvalue changes from positive to
nonpositive. `refine_bifurcation_point` then bisects the load interval. Every trial
load is solved again on the exact flat branch before its complete tangent is
assembled.

A refined critical point is accepted only when all of the following hold:

\[
\lambda_U-\lambda_L\le\varepsilon_\lambda,
\]

\[
|\mu_{min}(\mathbf K_b^{cond})|\le\varepsilon_\mu,
\]

\[
\|\mathbf K_T\boldsymbol\phi\|_\infty\le\varepsilon_\phi.
\]

## 6. Full zero-vector reconstruction

Let \(\boldsymbol\phi_b\) be the right eigenvector of the condensed tangent
associated with the zero eigenvalue. The eliminated in-plane part is reconstructed
exactly:

\[
\boldsymbol\phi_m
=-\mathbf K_{mm}^{-1}\mathbf K_{mb}\boldsymbol\phi_b.
\]

Thus

\[
\boxed{
\boldsymbol\phi=
\begin{bmatrix}
\boldsymbol\phi_m\\
\boldsymbol\phi_b
\end{bmatrix}
}
\]

is a right zero mode of the complete dynamic tangent. The vector is normalized and
oriented deterministically by the largest-magnitude component.

## 7. Positive and negative branch launch

A raw bifurcation seed is

\[
\mathbf q_{seed}^{\pm}
=
\mathbf q_{cr}\pm\delta\boldsymbol\phi.
\]

A raw seed is not assumed to be an exact equilibrium. M7 corrects it using the same
M6 residual plus one scalar branch-selection equation:

\[
\mathbf R(\mathbf q,\lambda;\mathbf0)=\mathbf0,
\]

\[
\boldsymbol\phi^T(\mathbf q-\mathbf q_{cr})=\pm\delta.
\]

The unknowns are \((\mathbf q,\lambda)\). The augmented Newton matrix uses the M6
finite-difference tangent and finite-difference load derivative. The projection
constraint prevents correction from collapsing back onto the trivial flat branch.
The result is one corrected physical equilibrium on each selected side of the same
nonlinear residual. It is not yet a formal continuation path.

## 8. Nguyen Chapter-4 degeneration

On an elastic perfect branch, the tangent can be linearized as

\[
\mathbf K_b^{cond}(\lambda)
\approx
\mathbf K_0+\lambda\mathbf K_g.
\]

The zero condition

\[
(\mathbf K_0+\lambda_{cr}\mathbf K_g)\boldsymbol\phi=\mathbf0
\]

is the V3 counterpart of Nguyen's Chapter-4 perfect-wall tangent-stability
calculation. `nguyen_chapter4_linearized_check` constructs this pencil from the
zero-load tangent and one elastic reference point, solves the generalized zero
condition, and compares its critical load and mode with the nonlinear M7 refinement.
It is a theory-limit regression test, not a substitute solver.

## 9. Deliberate M7 exclusions

M7 contains no:

- formal `solve_path` API;
- adaptive load stepping;
- pseudo-arc-length continuation;
- analytic Jacobian or `hybrid_check` mode;
- peak detection, post-peak point counting, `Nu`, or `rho`;
- Excel or parameter-database output.

Those remain M8-M10 work in the locked order.

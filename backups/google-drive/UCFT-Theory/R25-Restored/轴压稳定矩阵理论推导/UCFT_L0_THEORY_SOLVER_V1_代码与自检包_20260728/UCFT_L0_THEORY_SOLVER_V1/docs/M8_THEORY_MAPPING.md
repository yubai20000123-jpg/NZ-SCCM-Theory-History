# M8 theory-to-code mapping

## 1. Locked mathematical role

M8 implements the locked sequence

\[
\mathbf R(\mathbf q,\lambda;\mathbf q_0)=\mathbf0
\rightarrow
\mathbf K_T=\frac{\partial\mathbf R}{\partial\mathbf q}
\rightarrow
\text{Newton/continuation}
\rightarrow
\text{fold/peak neighbourhood}
\rightarrow
\text{valid post-peak equilibria}.
\]

It does not alter the M3 material laws, M4 reference kinematics, M5 continuous
local equations, or M6 residual definition.

## 2. Exact kinematic second derivatives

**Theory**

The virtual-work derivative contains

\[
\boldsymbol\sigma^T
\frac{\partial^2\boldsymbol\varepsilon}
{\partial q_i\partial q_j}.
\]

For relative-reference von Kármán strains, these terms arise from the complete
quadratic global/local slope field and retain all overall-local coupling pairs.

**Code**

- `src/ucft_l0_theory/kinematics/fields.py`
- `src/ucft_l0_theory/kinematics/reference.py`

`KinematicLinearization.membrane_qq` stores the exact tensor. The
`include_second_derivatives` switch controls allocation only; it does not change
any residual equation.

## 3. Complete analytic Jacobian

**Theory**

\[
K_{ij}=\frac{\partial R_i}{\partial q_j},
\qquad
R_{i,\lambda}=\frac{\partial R_i}{\partial\lambda}.
\]

For global virtual work:

\[
K_{ij}^{global}=\int
\left(\mathbf B_i^T\mathbf D_t\mathbf B_j
+\boldsymbol\sigma^T\boldsymbol\varepsilon_{,ij}\right)d\Omega.
\]

For local rows:

\[
\frac{\partial R_{A_i}}{\partial q_j}
=
\frac{\partial R_{A_i}}{\partial A_i}\delta_{ij}
+
\frac{\partial R_{A_i}}{\partial\bar\sigma_i}
\frac{\partial\bar\sigma_i}{\partial q_j}.
\]

**Code**

- `src/ucft_l0_theory/jacobian/analytic.py`
- `AnalyticJacobianEvaluation`
- `analytic_jacobian(...)`

The core uses the UHPC plugin `consistent_tangent`. Each shell uses the exact
ideal-plastic tangent. The area-average compression derivative is assembled from
all subplate quadrature points. The returned block dictionary must contain every
combination of `q_u`, `q_v`, `eta`, `local_plus`, and `local_minus`.

## 4. Finite-difference hybrid verification

**Theory/engineering contract**

The analytic tangent is the production derivative. Finite difference remains an
independent development baseline and must not replace the physics silently.

**Code**

- `src/ucft_l0_theory/jacobian/hybrid_check.py`
- `HybridCheckSettings`
- `HybridCheckResult`
- `hybrid_check(...)`

Both `dR/dq` and `dR/dlambda` are compared with scale-aware absolute-or-relative
acceptance. Path mode `hybrid_check` solves with the analytic tangent and samples
this audit at the configured interval.

## 5. Unique public path solver

**Theory**

```python
solve_path(case)
```

must be the only formal route for both perfect and imperfect systems.

**Code**

- `src/ucft_l0_theory/continuation/path.py`
- `src/ucft_l0_theory/api.py`

`solve_path` constructs the same complete residual system and first verifies the
assembled stress-free zero-load identity.

## 6. Imperfect path

**Theory**

\[
\mathbf q_0\ne0:
\quad
(\mathbf0,0)
\rightarrow
\text{direct continuation of the unified residual}
\rightarrow
\text{peak neighbourhood}
\rightarrow
\text{post-peak}.
\]

No named critical-load activation is required.

**Code**

- `_trace_direct_branch`
- `_load_step`
- `_newton_fixed_load`

The tangent predictor uses

\[
\frac{d\mathbf q}{d\lambda}
=-\mathbf K_T^{\dagger}\mathbf R_{,\lambda},
\]

followed by line-searched Newton correction at fixed `lambda`. Step size grows or
shrinks from the observed corrector iteration count.

## 7. Perfect path

**Theory**

\[
\mathbf q_0=0:
\quad
\text{flat branch}
\rightarrow
\det\mathbf K_T=0
\rightarrow
\mathbf q_{cr}\pm\delta\boldsymbol\phi
\rightarrow
\text{same nonlinear residual}.
\]

**Code**

- `_solve_perfect`
- M7 `solve_perfect_flat_point`
- M7 analytic-mode `evaluate_stability_spectrum`
- M7 `refine_bifurcation_point`
- M7 `launch_bifurcation_branches`
- `_trace_from_two_points`

M8 configures the M7 mathematical bifurcation operations to use the analytic
Jacobian. Both corrected launch equilibria are then advanced by the same M8
pseudo-arclength routine.

If the zero-out-of-plane subspace is not invariant, the implementation rejects a
false flat path and falls back to general direct continuation of the complete
residual.

## 8. Pseudo-arclength continuation

**Theory**

Using scaled coordinates

\[
\mathbf z=\begin{bmatrix}\mathbf q/s_q\\ \lambda/s_\lambda\end{bmatrix},
\]

the corrector solves

\[
\begin{bmatrix}
\mathbf K_T & s_\lambda\mathbf R_{,\lambda}\\
\mathbf t_q^T/s_q & t_\lambda
\end{bmatrix}
\begin{bmatrix}\Delta\mathbf q\\\Delta\lambda/s_\lambda\end{bmatrix}
=
-\begin{bmatrix}\mathbf R\\g\end{bmatrix},
\]

with a secant tangent and scalar arclength constraint `g=0`.

**Code**

- `_arc_step`

The physical residual is unchanged. The additional scalar equation is path
parameterization, not a material/local-state switch.

## 9. Peak and post-peak boundary

M8 may record a provisional discrete bracket when a valid later point has a lower
force than the current path maximum. A later higher point invalidates the bracket.
M8 does not refine or name `Nu` and does not calculate `rho`; these are M9
postprocessing/audit responsibilities.

## 10. Tests

- `tests/unit/test_m8_analytic_jacobian.py`
- `tests/unit/test_m8_path.py`
- `tools/verify_m8_path.py`

The tests cover all 25 blocks, analytic/finite-difference agreement, exact
kinematic second derivatives, imperfect direct continuation through a discrete
peak and valid post-peak point, and perfect positive/negative post-bifurcation
pseudo-arclength continuation.

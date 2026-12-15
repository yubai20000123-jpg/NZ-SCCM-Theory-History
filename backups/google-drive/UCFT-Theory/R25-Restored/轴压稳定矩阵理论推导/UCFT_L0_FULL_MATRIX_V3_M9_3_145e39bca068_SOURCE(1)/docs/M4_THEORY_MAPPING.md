# M4 theory-to-code mapping

## 1. Milestone boundary

M4 implements only the initial-imperfection reference configuration fixed by `THEORY_LOCK.md`:

\[
w_{g0}=\sum_k\eta_{0k}W_k,
\qquad
\Delta w_g=\sum_k\eta_kW_k,
\]

\[
w_{\ell0,i}^{\pm}=e^{\pm}A_{0i}^{\pm}\phi_i^{\pm},
\qquad
\Delta w_{\ell,i}^{\pm}=e^{\pm}A_i^{\pm}\phi_i^{\pm},
\]

where `e_plus=+1` and `e_minus=-1` map a positive local amplitude, defined as outward from the UHPC core, into one common global-z coordinate.

The core has global deformation only. A shell subplate has

\[
w_0^{\pm}=w_{g0}+w_{\ell0}^{\pm},
\qquad
\Delta w^{\pm}=\Delta w_g+\Delta w_{\ell}^{\pm},
\qquad
w_t^{\pm}=w_0^{\pm}+\Delta w^{\pm}.
\]

Initial amplitudes are immutable case geometry. They are not inserted into the solution vector and are not replaced by loading amplitudes.

## 2. Input and branch-candidate contract

`ImperfectionConfiguration` reads:

- `imperfections.global_mode_amplitudes`, in the exact order of `basis.global_modes`;
- every upper/lower `geometry.shells.*.initial_imperfections` value independently.

`LocalModeSelection` identifies one half-wave candidate for evaluating a particular kinematic/Galerkin candidate configuration. It does **not** classify the governing failure mechanism and does not delete any supplied candidate. A caller may instead pass `half_wave` directly for one subplate; all candidates remain available for the M5 search.

The optional schema block is:

```json
"local_mode_half_waves": {
  "plus": [1, 2, 1, 1],
  "minus": [2, 2, 2]
}
```

A default is inferred only if every subplate has exactly one candidate. Multiple candidates are never silently reduced to the first one.

## 3. Relative-reference membrane strain

The axial path parameter is compression-positive, so the base axial displacement is `-lambda*x`. The loading strain relative to the imperfect, stress-free reference is

\[
\varepsilon_x=u_{,x}-\lambda+w_{0,x}\Delta w_{,x}
+\frac12(\Delta w_{,x})^2,
\]

\[
\varepsilon_y=v_{,y}+w_{0,y}\Delta w_{,y}
+\frac12(\Delta w_{,y})^2,
\]

\[
\gamma_{xy}=u_{,y}+v_{,x}
+w_{0,x}\Delta w_{,y}+w_{0,y}\Delta w_{,x}
+\Delta w_{,x}\Delta w_{,y}.
\]

`ReferenceKinematics.evaluate_core` applies these equations to the global field. `evaluate_shell_subplate` applies them to the complete global-plus-local field. Consequently, the shell expression retains:

- initial-global × global-increment;
- initial-global × local-increment;
- initial-local × global-increment;
- initial-local × local-increment;
- global-increment × local-increment;
- both pure quadratic increment terms.

No cross term is removed or represented by an empirical weight.

## 4. Incremental curvature

Only the loading increment creates bending strain relative to the reference configuration:

\[
\boldsymbol\kappa(\Delta w)=
[-\Delta w_{,xx},-\Delta w_{,yy},-2\Delta w_{,xy}]^T.
\]

M4 returns the mathematical total incremental shell curvature. Later modules decide which curvature components enter a material term or the local Galerkin term; M4 does not silently double-count or suppress energy.

## 5. Exact kinematic linearization

For each active out-of-plane generalized coordinate with shape `psi_j`,

\[
\frac{\partial\varepsilon_x}{\partial q_j}
=(w_{0,x}+\Delta w_{,x})\psi_{j,x},
\]

\[
\frac{\partial\varepsilon_y}{\partial q_j}
=(w_{0,y}+\Delta w_{,y})\psi_{j,y},
\]

\[
\frac{\partial\gamma_{xy}}{\partial q_j}
=(w_{0,x}+\Delta w_{,x})\psi_{j,y}
+(w_{0,y}+\Delta w_{,y})\psi_{j,x}.
\]

The in-plane Ritz columns and `d epsilon_x/d lambda=-1` are assembled in the same full dynamic DOF order. Curvature derivatives are also exact. These arrays are M4 kinematic objects, not the M6 global Jacobian.

## 6. Zero-load reference state

At

\[
\mathbf q=\mathbf0,\qquad\lambda=0,
\]

we have

\[
\Delta w=0,
\qquad
\boldsymbol\varepsilon=\mathbf0,
\qquad
\boldsymbol\kappa=\mathbf0
\]

for arbitrary signed global and local initial imperfections. The M4 audit passes these zero strains to the M3 UHPC and steel plugins and verifies zero stress and zero energy.

The complete statement

\[
\mathbf R(\mathbf0,0;\mathbf q_0)=\mathbf0
\]

requires the assembled physical residual and is therefore formally completed in M6, not fabricated in M4.

## 7. Executable mapping

- `kinematics/imperfections.py`: immutable imperfection and local candidate contracts;
- `kinematics/reference.py`: field assembly, relative strain, curvature and exact linearization;
- `kinematics/fields.py`: immutable result containers;
- `api.build_m0_m4_foundation`: M0–M4 public construction entry;
- `tools/verify_m4_kinematics.py`: deterministic M4 audit.

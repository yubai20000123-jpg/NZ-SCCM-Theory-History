# M3 theory-to-code mapping

## 1. Governing source boundary

M3 implements only the material-plugin milestone fixed by `THEORY_LOCK.md`. It does not introduce reference-configuration kinematics, a local Galerkin residual, a global equilibrium residual, a path solver, or any peak/`Nu`/`rho` output.

The active material identities are:

```text
UHPC:  uhpc_spectral_uniaxial_v1
Steel: steel_ideal_plastic_v1
```

Any older Ramberg-Osgood steel path, S0/S1/S2 state switching, active set, `R_A=A`, `Au` equation switching, placeholder material, or case-specific classification is excluded from executable V3 code.

## 2. Unified response contract

`src/ucft_l0_theory/materials/base.py`

```python
MaterialResponse(
    stress,
    tangent,
    trial_state,
    energy_density,
    valid,
    events,
)
```

`consistent_tangent` is the machine-lock alias of the canonical immutable `tangent` array. Every constitutive model implements:

```text
initial_state → update(trial) → commit(converged trial)
                              ↘ rollback(rejected trial)
```

An update never mutates the supplied committed state.

## 3. UHPC scalar curves

`src/ucft_l0_theory/materials/curves.py`

The code uses tension-positive and compression-negative signs. Compression is evaluated in positive magnitude with

\[
\xi_c=\frac{e_c}{\varepsilon_{c0}},\qquad
n_c=\frac{E_c\varepsilon_{c0}}{f_c},
\]

\[
\widehat\sigma_c=
\begin{cases}
f_c\dfrac{n_c\xi_c-\xi_c^2}{1+(n_c-2)\xi_c},&0\le\xi_c\le1,\\[6pt]
f_c\dfrac{\xi_c}{2(\xi_c-1)^2+\xi_c},&\xi_c>1.
\end{cases}
\]

The returned compression stress is `-sigma_hat_c`. The exact analytic scalar tangent is used, including the physical negative tangent in compression softening. The parameter set is rejected unless `Ec*eps_c0/fc > 1`, because otherwise the locked pre-peak rational curve develops a zero or negative denominator on its physical interval.

Tension uses

\[
\xi_t=\frac{\varepsilon_t}{\varepsilon_{t0}},\qquad
\sigma_t=f_{ct}\exp(1/m_t)\,\xi_t
\exp\!\left(-\frac{\xi_t^{m_t}}{m_t}\right),
\]

with exact analytic tangent. Scalar energy is integrated so that `dW/de = sigma`; compression uses analytic primitives and tension uses deterministic fixed Gauss-Legendre integration.

At exactly zero scalar strain the elastic-limit tangent `Ec` is selected. This is a defined junction tangent, not a claim that a centered derivative exists when the supplied tension and compression one-sided slopes differ.

## 4. UHPC principal plane-stress closure

`src/ucft_l0_theory/materials/uhpc_spectral_uniaxial_v1.py`

The engineering strain vector is

\[
\boldsymbol\varepsilon=[\varepsilon_x,\varepsilon_y,\gamma_{xy}]^T.
\]

After spectral decomposition, equivalent uniaxial strains are

\[
e_1^*=\varepsilon_1+\frac{\nu_c}{E_c}\sigma_2,
\qquad
e_2^*=\varepsilon_2+\frac{\nu_c}{E_c}\sigma_1.
\]

The principal stresses solve

\[
r_1=\sigma_1-\sigma_u(e_1^*)=0,
\qquad
r_2=\sigma_2-\sigma_u(e_2^*)=0.
\]

The material-point closure is solved by damped Newton. Failure to converge produces an invalid trial response and an explicit event; it is never silently committed.

## 5. UHPC exact consistent tangent

Let

\[
E_i^u=\frac{d\sigma_u(e_i^*)}{de_i^*},
\qquad
d_c=1-\nu_c^2\frac{E_1^uE_2^u}{E_c^2}.
\]

The principal normal tangent is

\[
\mathbf D_n=\frac1{d_c}
\begin{bmatrix}
E_1^u&\nu_cE_1^uE_2^u/E_c\\
\nu_cE_1^uE_2^u/E_c&E_2^u
\end{bmatrix}.
\]

For distinct principal strains,

\[
h_{12}=\frac{\sigma_1-\sigma_2}{\varepsilon_1-\varepsilon_2}.
\]

The spectral tangent includes the principal-direction rotation term. At repeated principal strains the code uses the continuous limit

\[
h_{12}=\frac12(D_{11}-D_{12}-D_{21}+D_{22}),
\]

rather than dividing by a vanishing eigenvalue gap. The fourth-order action is mapped exactly to engineering shear coordinates.

The UHPC energy is

\[
W=W_u(e_1^*)+W_u(e_2^*)-\frac{\nu_c}{E_c}\sigma_1\sigma_2,
\]

whose strain gradient is the returned global stress.

## 6. Steel ideal elastic-perfectly-plastic law

`src/ucft_l0_theory/materials/steel_ideal_plastic_v1.py`

\[
\sigma_s=\operatorname{clip}(E_s\varepsilon_s,-f_y,+f_y).
\]

The physical consistent tangent is

\[
E_{s,t}=\begin{cases}E_s,&|E_s\varepsilon_s|<f_y,\\0,&|E_s\varepsilon_s|>f_y.\end{cases}
\]

The nondifferentiable yield corner is treated as an event boundary and is not used for centered finite-difference verification. No numerical plateau tangent is embedded in the physical plugin. A later global solver may apply an explicit algorithmic floor, but that floor must not modify stress, energy, material identity, or event history.

## 7. Schema and material library

- `configs/schemas/case.schema.json` accepts only the two current locked plugin schemas.
- `configs/examples/geometry_and_dof_contract.json` contains complete nonempty material parameters; no placeholder material is accepted.
- `materials/catalog.py` constructs model instances from plugin IDs.
- `MaterialLibrary` resolves geometry references by case-local material-definition key. A plugin-ID fallback is allowed only when unique.

## 8. Verification mapping

- scalar peak/softening and energy tests;
- zero-stress and elastic-limit plane-stress tests;
- distinct-principal, mixed-sign, and repeated-principal UHPC tangent finite differences;
- rotation covariance;
- UHPC energy-gradient check;
- elastic and plateau steel finite differences away from the yield corner;
- stress cap and energy-gradient checks;
- immutable response-array checks;
- trial/commit/rollback non-pollution checks;
- strict schema/catalog/API tests;
- deterministic audit in `tools/verify_m3_materials.py`.

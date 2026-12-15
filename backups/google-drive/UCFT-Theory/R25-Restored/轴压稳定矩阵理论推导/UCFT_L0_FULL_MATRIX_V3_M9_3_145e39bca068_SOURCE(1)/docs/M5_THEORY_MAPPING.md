# M5 theory-to-code mapping

## 1. Milestone boundary

M5 implements only the unique continuous local equation for each real steel-shell subplate. It does not assemble the global Ritz equilibrium equations, does not solve a load path, and does not create a peak load, `Nu`, or `rho`.

For a selected local half-wave,

\[
\phi=(1-\cos(2m\pi x/a))(1-\cos(2\pi\bar y/b)),
\]

with loading increment \(A\phi\) and initial imperfection \(A_0\phi\), define

\[
Q=2A_0A+A^2,\qquad S=A+A_0.
\]

Yun's average-stress equation is

\[
\sigma_Y=C_\sigma\left[k_{crx}\frac{A}{S}+H Q\right],
\]

where

\[
C_\sigma=\frac{\pi^2Et^2}{12(1-\nu^2)b^2},\qquad
H=\frac{k_p(1-\nu^2)}{t^2}.
\]

The production equation in `YunLocalGalerkinResidual.evaluate` is the algebraically equivalent division-free Galerkin residual

\[
\boxed{R_A=C_\sigma[k_{crx}A+HQ S]-\bar\sigma_c S=0}.
\]

This equation has units MPa·mm and is not row-scaled in M5.

## 2. Perfect and imperfect limits

For \(A_0=0\),

\[
R_A=A\left[C_\sigma(k_{crx}+HA^2)-\bar\sigma_c\right].
\]

Therefore \(A=0\) is an exact trivial branch at every load, and

\[
\left.\frac{\partial R_A}{\partial A}\right|_{A=0}
=C_\sigma k_{crx}-\bar\sigma_c.
\]

The perfect local critical point is generated naturally when the tangent vanishes. No special zero-amplitude equation is inserted.

For \(A_0\ne0\),

\[
R_A(0)=-\bar\sigma_cA_0,
\]

so the initial imperfection produces a continuous forced response from the first nonzero compressive stress. At zero load, \(R_A(0)=0\), preserving the stress-free imperfect reference.

## 3. Exact local derivatives

Holding the current averaged compressive stress fixed,

\[
\frac{\partial R_A}{\partial A}
=C_\sigma\left[k_{crx}+H(3S^2-A_0^2)\right]-\bar\sigma_c,
\]

\[
\frac{\partial R_A}{\partial\bar\sigma_c}=-S,
\]

\[
\frac{\partial^2R_A}{\partial A^2}=6C_\sigma HS.
\]

M5 verifies these derivatives independently by centered finite differences. Their coupling to all global generalized coordinates is deferred to M6, where \(\bar\sigma_c(\mathbf q,\lambda)\) is obtained from the actual shell field.

## 4. Yun coefficients

`yun_k_crx` implements

\[
k_{crx}=\frac{4(3m^4+2m^2\beta^2+3\beta^4)}{3m^2\beta^2}
=4\frac{\beta^2}{m^2}+\frac83+4\frac{m^2}{\beta^2},
\qquad \beta=a/b.
\]

`yun_k_p` implements the complete closed rational polynomial in \(m\) and \(\beta\). It is evaluated using the invariant variable \(z=(m/\beta)^2\) and the symmetry \(z\leftrightarrow1/z\) to avoid unnecessary large powers. The equal-wave limit is

\[
k_p(m=\beta)=42.64.
\]

`rayleigh_k_crx` independently projects the plate bending and geometric terms using the actual M2 local mode and mapped Gauss quadrature. It is an audit function, not a competing production formula.

## 5. Candidate and residual topology

`LocalGalerkinCandidateCatalog` preserves every half-wave candidate supplied for every subplate. `LocalGalerkinSystem` contains exactly one selected continuous equation per actual local DOF. If a subplate has multiple candidates and no explicit candidate configuration is supplied, M5 refuses to build an active system. It never silently chooses the first candidate.

The selected half-wave identifies the candidate mathematical configuration only. It does not classify yielding, buckling control, or the final mechanism.

## 6. Material data

The local plate coefficients require \(E_s\), \(\nu_s\), and \(t_s\). M5 therefore adds `poisson_ratio` to the strict `steel_ideal_plastic_v1` parameter contract. The scalar steel stress update remains the same ideal elastic-perfectly-plastic law. Yield strength is retained for later event reporting but does not switch the M5 equation.

## 7. Explicit exclusions

M5 contains no historical local-state enumeration, no activity mask, no identity equation for inactive amplitudes, no amplitude-cap equation switch, no case-specific constants, and no preassigned reduction factor. Yielding and control mechanisms remain material/path events for later modules.

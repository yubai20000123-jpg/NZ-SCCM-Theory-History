# Swartz24 common-domain TT analytic certificate

## Frozen TT interaction

The recovered frozen NC TT interaction is

\[
\tau_i^*=\tau_i\left[1-a_{tt}\tau_j^8\right],
\qquad
a_{tt}=1-2^{-1/8},
\]

with the symmetric companion obtained by exchanging `i,j`. In the current normalized stress operator, the TT correction scale is therefore bounded by

\[
|\Delta s_i|\le \rho\,a_{tt}\,|T_i|\,|T_j|^8,
\qquad \rho=0.1.
\]

## Common kinematic bound

For the equivalent principal-strain matrix `X`,

\[
\lambda_{\min}\le \frac{\operatorname{tr}X}{2}.
\]

Using the generalized one-halfwave kinematics, `r=b/ell`, and the common compiler windows,

\[
\frac{\operatorname{tr}X}{2}
\le
-\frac D2+
\frac{C_m\max(1,r^2)+(1+r^2)|C_b|}{2(1-\nu)}.
\]

With actual Swartz24 extrema:

- cases 1–16 common window: `D>=0.90`, `q<=0.00090`, `r=0.5` -> `lambda_min <= -0.38980794`;
- cases 17–24 common window: `D>=0.70`, `q<=0.00217`, `r=1` -> `lambda_min <= -0.19774534`.

Hence throughout the common production windows at least one principal normalized strain satisfies

\[
\boxed{\lambda_{\min}\le -0.19774534}.
\]

At this negative strain the frozen scalar tension tail is

\[
T_-\le 1.5785333\times10^{-4}.
\]

Using the previously frozen material-domain bound `T_max<0.987`,

\[
|\Delta s_i|
\le 0.1(1-2^{-1/8})T_-(0.987)^8
<1.18\times10^{-6}.
\]

## Resultant and amplitude-residual bounds

Using the largest `fc*t` among the 24 panels:

\[
\boxed{|\Delta P_{TT}|<8.35\times10^{-4}\ \text{kN}}.
\]

A conservative bound on the normalized amplitude-residual integral uses

\[
|e_{x,q}|+|e_{y,q}|+|\gamma_{xy,q}|\le 298.16
\]

on the common domain, giving

\[
\boxed{|\Delta R_{q,TT}|<6.95\times10^{-3}}.
\]

This is an analytic error certificate, not a deletion of TT physics. It is panel-independent and uses the same common Swartz24 domain; no spatial quadrature enters the formal operator.

```text
TT_COMMON_DOMAIN_EXPRESSION_RECOVERED = YES
TT_COMMON_DOMAIN_STRESS_BOUND = PASS
TT_COMMON_DOMAIN_DIRECT_LOAD_BOUND = PASS
TT_COMMON_DOMAIN_RESIDUAL_BOUND = PASS_WITH_CERTIFICATE
TT_COMMON_DOMAIN_GATE = CLOSED_R2
```

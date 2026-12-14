# NZ-SCCM SPECTRAL REACHABLE DOMAIN REDUCTION R03

Date: 2026-08-10

## 1. Identity
Same-route G18/G20/G27 dimensional/reachable-domain reduction.
No route switch. No Case21/Swartz Pu calibration. No formal spatial quadrature.

## 2. Convention and exact sufficient separation inequality
This R03 fixes:
r = ell/b.
Thus cases 1-16 use r=2 and cases 17-24 use r=1.

For the generalized halfwave kinematics,
X11-X22 = D + Cm/(1+nu)*[(1-sin^2X)sin^2Y - r^(-2)sin^2X(1-sin^2Y)]
          + Cb(1-r^(-2))/(1+nu)*sinX sinY zeta.

Therefore, for q>=0 and r>=1,
X11-X22 >= D - Cm/[r^2(1+nu)] - |Cb|(1-r^(-2))/(1+nu).

Since lambda+ - lambda- = sqrt((X11-X22)^2+4 X12^2),
the sufficient all-space spectral-order condition is

D > D_sep(q) = Cm/[r^2(1+nu)] + |Cb|(1-r^(-2))/(1+nu).

## 3. Executed common diagnostic contract
D in [0.6,0.78], q in [0.0001,0.006].
This contains the historical Case21 regression box but is NOT frozen as final Swartz24 production reachability.

Across all 24 source panels, the above inequality certifies positive separation.
Worst panel: case 11.
Worst certified lower gap at D=0.6,q=0.006: 0.278502.
Its D_sep threshold is 0.321498.

Audit-only dense material-coordinate sampling found minimum gap
0.317933 in case 11.

Audit union:
lambda+ in [-0.479285, 0.479285]
lambda- in [-1.123467, -0.252159].

## 4. Interpretation
The earlier Case21 two-interval observation was not an accident. Under the present diagnostic D-q contract, ordered principal spectra remain globally separated for all 24 Swartz geometries.

However this is not yet a final Swartz24 production theorem because the final admissible D-q box has not been frozen. The useful output of R03 is the explicit inequality D>D_sep(q): any future structural search box can be tested analytically before a two-interval compiler is authorized.

## 5. Saddle-surface diagnostic
For the current reference principal surface s1(lambda1,lambda2), a finite-difference Hessian sign map over [-1.1,0.18]^2 gives:
- det(H)<0 fraction ~ 30.6%: locally saddle-like;
- convex-like fraction ~ 68.5%;
- concave-like fraction ~ 0.8%.

Hence the plotted surface does contain large saddle-like patches, but it is not one global hyperbolic paraboloid. A visual saddle resemblance alone does not determine the integral family.

## 6. Low-rank dimensional reduction
SVD of the current s1 surface shows:
- full square rank for 1e-3 relative Frobenius residual: 3
- ordered reachable rectangle rank for 1e-3: 2
- full square rank for 1e-4: 3
- ordered reachable rectangle rank for 1e-4: 2

Therefore low-rank separable representation is mathematically plausible as a material-coordinate compression, especially after reachable-domain restriction. It remains a material representation screen, not spatial quadrature.

## 7. Special-function master kernel actually validated
For
D(X,Y)=a+b sin^2X+c sin^2Y+d sin^2X sin^2Y,

the exact whole-domain master is
M = pi^2/sqrt[a(a+b)] *
    F1(1/2;1/2,1/2;1; -c/a, -(c+d)/(a+b)).

R03 demo:
formal Appell-F1 value = 6.61158867582362
audit-only Gauss value = 6.61158867582363
relative difference = 1.881e-15

The formal special-function expression uses zero spatial quadrature.
Parameter differentiation supplies squared-denominator/numerator moments.
When the reduced algebra is elliptic, Carlson symmetric RF/RD/RJ are preferred numerical backends because their symmetric duplication algorithms are stable and efficient.

## 8. Coalescence-safe 2x2 matrix-function representation
Even if a future broader D-q box allows lambda+ and lambda- to approach each other, the unified map need not become a state partition.

For X = mu I + Y, Y^2=rho_s^2 I,
f(X)=f_e(mu,rho_s) I + f_o(mu,rho_s) Y,

f_e=[f(mu+rho_s)+f(mu-rho_s)]/2,
f_o=[f(mu+rho_s)-f(mu-rho_s)]/(2 rho_s),

with f_o -> f'(mu) as rho_s->0.

This is the coalescence-safe Cayley-Hamilton/divided-difference form. It should replace fragile eigenvector branch logic if spectral separation becomes small.

## 9. R03 decision
SPECTRAL_REACHABLE_DOMAIN_REDUCTION_R03 = PASS_DIAGNOSTIC

- Same-route spectral/reachable-domain reduction is promoted.
- A two-interval scalar compiler is authorized only inside a D-q envelope that passes D>D_sep(q).
- Final Swartz24 production D-q box remains OPEN.
- Mild physical widening k=1.25 remains optional, not frozen.
- Low-rank A/B or f_e/f_o representations are promoted for the next material-coordinate screen.
- Appell F1/Carlson kernels are promoted only when the actual reduced denominator matches their algebraic class.
- No return to large Picard-Fuchs systems is authorized.

## 10. New exact dimensional-reduction result: the source-shaped principal surface is rank <= 4 exactly

This is stronger than the numerical SVD observation. The current reference map is algebraically separable:

s_plus(lp,lm)
= U(lp)
- a_cc C(lp)^2 C(lm)
+ C(lp) T(lm)
- rho a_t T(lp) T(lm)^8,

s_minus(lp,lm)
= U(lm)
- a_cc C(lm)^2 C(lp)
+ C(lm) T(lp)
- rho a_t T(lm) T(lp)^8.

Therefore each principal stress surface is a sum of at most four products of one-variable functions. No generic 2D surface fit is mathematically necessary for this reference architecture.

On the R03 audit reachable cloud:
| term                 |   max_abs_normalized_stress |   p95_abs_normalized_stress |   mean_abs_normalized_stress |
|:---------------------|----------------------------:|----------------------------:|-----------------------------:|
| splus_U              |                 0.77956     |                 0.427339    |                  0.0995678   |
| splus_CC             |                 0.0651463   |                 0.0190762   |                  0.00284402  |
| splus_C_times_Tminus |                 3.05283e-05 |                 1.62591e-05 |                  3.48135e-06 |
| splus_Tplus_Tminus8  |                 6.45159e-36 |                 1.65283e-37 |                  3.30782e-38 |
| sminus_U             |                 1.00001     |                 0.987652    |                  0.941105    |
| sminus_CC            |                 0.083548    |                 0.0433017   |                  0.00861624  |
| sminus_Cminus_Tplus  |                 0.97345     |                 0.808333    |                  0.118088    |
| sminus_Tminus_Tplus8 |                 3.91963e-07 |                 1.34062e-07 |                  1.56897e-08 |

The negative branch is strongly compression-dominated. Over the audit interval
lambda_minus in [-1.123467,-0.252159],
max |T(lambda_minus)| = 1.238e-04.

Consequently several mixed tensile terms are intrinsically tiny on this reachable contract. This is a structural/material-coordinate reason for reduction, not a fitted TT/TC state deletion.

## 11. Univariate branch-compiler implication

Once the current map is written in exact rank-4 form, the remaining approximation problem is one-dimensional on lambda_plus and lambda_minus separately. The diagnostic compiler screen is stored in `16_univariate_spectral_compiler_screen.csv`.

This changes the preferred production strategy from
`fit a difficult 2D surface`
to
`compile a few 1D scalar branch primitives -> exact finite separable contraction`.

The source function remains unified; lambda_plus/lambda_minus are ordered eigenvalues, not TT/TC/CC runtime states.

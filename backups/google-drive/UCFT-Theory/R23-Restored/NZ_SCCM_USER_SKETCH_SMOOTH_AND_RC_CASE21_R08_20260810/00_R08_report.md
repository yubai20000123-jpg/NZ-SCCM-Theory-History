# NZ-SCCM USER-SKETCH SMOOTH MATERIAL + EXPLICIT REINFORCEMENT R08

Date: 2026-08-10

## 1. Correction to R07R

The R07R rational candidates were smoother than the source in a global fitting sense, but they still created an artificial tensile overshoot/dip/return sequence.

That is NOT the intended material-data simplification.

The user's intended processing is simpler:

source/reference data
-> deliberately discard the sharp local peak/cut
-> replace it by a low-parameter monotone smooth cap
-> then assess the structural consequence.

R08 therefore removes the rational tensile oscillation entirely.

## 2. Explicit user-sketch scalar target

Compression:
- lambda < -10: residual -0.10 fc;
- -10 <= lambda < -1: retained R06 C2 source-faithful postpeak target;
- -1 <= lambda < 0: Saenz compression.

Tension:
- 0 <= lambda <= lambda_p: quintic Hermite rise;
- lambda_p <= lambda <= lambda_r: quintic Hermite decay;
- lambda >= lambda_r: residual 0.03 fc.

Material anchors:

lambda_p = xcr = 0.049987179454
u(lambda_p) = 0.090000

lambda_r = 10 xcr = 0.49987179454
u(lambda_r) = 0.030000

At the origin:
u(0)=0
u'(0)=kappa=2.00051295337

At lambda_p:
u' = 0

At lambda_r:
u' = 0

The actual quintic coefficients in local tau coordinates are:

rise:
[ 0.    0.1   0.    0.3  -0.55  0.24]

fall:
[ 0.09  0.    0.   -0.6   0.9  -0.36]

Shape audit:
{
  "rise_monotone_non_decreasing": true,
  "fall_monotone_non_increasing": true,
  "peak_sigma_over_fc": 0.0899999999999999,
  "peak_lambda": 0.04998967881294695,
  "residual_sigma_over_fc": 0.030000000000000138,
  "slope_at_origin": 2.0005129533678754,
  "slope_at_peak": -4.442031083779775e-15,
  "slope_at_residual": 0.0,
  "rise_coefficients_tau_power": [
    0.0,
    0.1,
    0.0,
    0.29999999999999916,
    -0.5499999999999988,
    0.23999999999999955
  ],
  "fall_coefficients_tau_power": [
    0.09,
    0.0,
    0.0,
    -0.5999999999999989,
    0.8999999999999984,
    -0.3599999999999993
  ]
}

Therefore the tensile target has no secondary undershoot or rebound.

## 3. Explicit reinforcement

Case21 source mapping:
rho_x = rho_y = 0.00375,
Es = 200000 MPa,
fy = 530 MPa.

Let
S=q0 q+q^2/2,
Cm=pi^2 S/eps0.

Then the loading-direction steel load is exactly

Ps(D,q)
= rho_y t b Es eps0 [D-Cm/4] / 1000  kN.

The steel amplitude residual is exactly

Rs(D,q)
= rho_y t Es pi^2 (q0+q)b ell
  [eps0 D(nu-1)/4 + 9 pi^2 S/32]
  /1000  kN mm.

Steel is therefore added to the SAME limit equations:

P = Pc + Ps,
R = Rc + Rs,

L = P_D R_q - P_q R_D.

No after-the-fact As fy addition is used.

## 4. Explicit concrete whole-structure target

The concrete Pc(D,q), Rc(D,q) surfaces are represented by finite degree (11,11) Chebyshev polynomials on

D in [0.35,1.3],
q in [0.001,0.03].

Runtime Pc, Rc and all their D/q derivatives are explicit.

Offline coefficient identification still uses high-accuracy spatial quadrature, exactly as disclosed in R07R. Therefore this remains an explicit-capacity proof-of-concept rather than the old formal D15 zero-quadrature identity.

Validation:

{
  "Pc_max_abs_kN": 2.7131523624956912,
  "Pc_p95_abs_kN": 1.8400773745327637,
  "Rc_max_abs_kNmm": 711.3329979717014,
  "Rc_p95_abs_kNmm": 421.4230494632873
}

## 5. RC Case21 stationary solution

Chosen continuous low-q main-branch stationary root:

D_u = 0.71943770663
q_u = 0.0169673738177
A_u = 20.700196 mm

Pc = 316.614864 kN
Ps = 18.432797 kN
Pu = 335.047660 kN

Rc = -865.448022 kN mm
Rs = 865.448022 kN mm
R_total = 1.361377e-08 kN mm

Experiment = 368.312750 kN
error = -9.031751 %

Independent underlying-material audit at the SAME D,q:

Pc_audit = 316.486794 kN
Ps_exact = 18.432797 kN
P_total_audit = 334.919590 kN
R_total_audit = -37.041562 kN mm

Equivalent principal spectra at the audit state:
lambda+ in [-0.726001,1.050890]
lambda- in [-1.446809,0.328041]

Steel elasticity check:
{
  "eps_y_rebar_min": -0.0015036248068561952,
  "eps_y_rebar_max": 0.0003357173225847927,
  "eps_x_rebar_min": 0.00027065246523411514,
  "eps_x_rebar_max": 0.002109994594675103,
  "yield_strain_abs": 0.00265,
  "all_rebar_elastic": true
}

## 6. Interpretation

The user's sketch is indeed smoother than the R07R rational curves in the intended physical sense.

The important distinction is:

- R07R: a smooth global rational regression, but it still introduced a local tensile undershoot/rebound;
- R08: a shape-preserving material-data simplification with one rounded tensile peak and one monotone decay to residual.

This R08 form is therefore preferred as the material-shape prototype.

The present Case21 RC result must still be interpreted as a MINIMAL scalar-multiaxial model: no additional CC/TC enhancement is yet included.

If the RC result remains below experiment, the next question is no longer "fit the peak more closely".
The next question is whether a SMALL source-grounded multiaxial compression/TC correction is mechanically required.

## 7. Status

USER_SKETCH_TENSION_SHAPE = PASS
R07R_RATIONAL_TENSILE_OSCILLATION = REJECTED_AS_UNNECESSARY
ANALYTIC_REINFORCEMENT_COUPLING = PASS
RC_CASE21_EXPLICIT_LIMIT = PASS_DIAGNOSTIC
FINAL_MULTAXIAL_NC = OPEN
FORMAL_ZERO_SPATIAL_QUADRATURE_PRODUCTION = HOLD (same explicit-global-target caveat as R07R)

Recommended next task:
R09_MINIMUM_SOURCE_GROUNDED_MULTIAXIAL_CORRECTION


## 8. Mandatory refinement before acceptance

The first coarse global degree-(11,11) target was NOT accepted because its Rc off-grid error was too large and its predicted stationary root did not close the underlying total residual closely enough.

R08 therefore executed a second-stage local explicit target around the mechanically located low-q equilibrium branch. The local box was chosen from an audit-only solution of the same material + reinforcement equations, NOT from the experimental load:

D in [0.6,0.84],
q in [0.012,0.0215].

Degree sequence 12,14,16,18 was executed.

 degree  Pc_max_abs_kN  Pc_p95_abs_kN  Rc_max_abs_kNmm  Rc_p95_abs_kNmm  success        D        q      A_mm      Pu_kN      Pc_kN     Ps_kN  R_explicit_kNmm    L_explicit  audit_total_P_kN_at_same_root  audit_total_R_kNmm_at_same_root  P_explicit_minus_audit_kN
     12       0.114036       0.072741        17.907647        11.451013     True 0.701948 0.016413 20.024399 335.674859 317.424398 18.250462     3.951459e-08  1.219279e-02                     335.738639                        10.625278                  -0.063780
     14       0.092249       0.057296        16.933842         9.556910     True 0.702950 0.016447 20.065517 335.632742 317.373075 18.259667    -5.931497e-09 -1.553476e-03                     335.659526                         4.644755                  -0.026785
     16       0.090718       0.067868        17.484157        11.022266     True 0.706556 0.016555 20.196874 335.598945 317.295355 18.303591    -6.821210e-13 -1.788139e-07                     335.595458                        -0.467684                   0.003487
     18       0.087275       0.059938        15.998997        10.895525     True 0.708109 0.016600 20.252122 335.589783 317.266522 18.323261    -5.583274e-09 -3.433824e-04                     335.585377                        -1.021793                   0.004406

Accepted local explicit target:
degree = 18

Final explicit RC Case21:
D_u = 0.70810861516
q_u = 0.0166001000745
A_u = 20.252122 mm
Pc = 317.266522 kN
Ps = 18.323261 kN
Pu = 335.589783 kN
experiment = 368.312750 kN
error = -8.884560 %

The first coarse-global value 335.047660 kN is therefore REJECTED and must not be used as the R08 result.

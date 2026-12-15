# NZ-SCCM R10 — 1D ENERGY SMOOTHING -> MULTIAXIAL REINSERTION -> CASE21

Date: 2026-08-10

## 1. Scope

This execution follows the corrected route:

multidimensional current operator
-> one-dimensional tensile scalar
-> energy smoothing of the narrow peak/transition
-> reinsert into the SAME multidimensional interaction
-> Case21 continuous-halfwave audit.

The multidimensional architecture is NOT refitted.
No Case21 experimental load is used to determine the scalar smoothing.

## 2. Source scalar

The source tensile scalar is the Foster algebraic branch used by the current operator:

rho*T(t),  t = Pi_eta(lambda),

T = r + (m_t-1) H(r,1) - m_t H(r,10),
r=t/xcr.

Material work on 0 <= t <= 10 xcr:

W_source = 0.0317412351812499.

Source peak:

max(rho*T) = 0.0986729120682 fc.

Residual at 10 xcr is approximately 0.03 fc.

## 3. Energy-smoothed C2 patch

The smoothing template is fixed, not freely regressed.

On 0 <= t <= xcr:
u_sm = sum a_i tau^i, tau=t/xcr,
with
u(0)=0, u'(0)=kappa, u''(0)=0,
u(xcr)=h, u'(xcr)=u''(xcr)=0.

On xcr <= t <= 10xcr:
u_sm = sum b_i tau^i,
with
u(xcr)=h, u'(xcr)=u''(xcr)=0,
u(10xcr)=0.03, u'(10xcr)=u''(10xcr)=0.

The single retained scalar h is fixed by

integral u_sm dt = integral rho*T_source dt.

This gives:

h = 0.097997504271973.

Exact adopted work:

W_smooth = 0.0317412351812499.

Peak reduction is only
0.684492 %,
but the sharp Foster transition is replaced by a broad C2 rounded path while total tensile work and residual level are retained.

Rise coefficients (derived, not free material parameters):
[ 0.              0.1             0.              0.37997504272
 -0.66996256408   0.287985025632]

Fall coefficients (derived, not free material parameters):
[ 0.097997504272  0.              0.             -0.67997504272
  1.01996256408  -0.407985025632]

## 4. Multiaxial reinsertion

Only T(t) changes.

The same current operator is retained:

U_i = kappa lambda_i - C_i + kappa c_i + rho T_i - kappa t_i,

s_+ = U_+ - a_cc C_+^2 C_- + C_+ T_- - rho a_t T_+ T_-^8,

s_- = U_- - a_cc C_-^2 C_+ + C_- T_+ - rho a_t T_- T_+^8.

Thus this is genuinely:

4D/current relation -> 1D scalar smoothing -> same 4D/current relation,

not a global-material-potential refit.

## 5. Case21 same-execution comparison

             model      D_u      q_u   A_u_mm      Pc_kN     Ps_kN       P_kN    Rc_kNmm     Rs_kNmm  R_total_kNmm  lambda_plus_min  lambda_plus_max  lambda_minus_min  lambda_minus_max  error_vs_experiment_percent
     SOURCE_FOSTER 0.704734 0.002192 2.674138 316.602713 25.667132 342.269845 279.980789 -279.412449      0.568340        -0.098921         0.099199         -0.803656         -0.605535                    -7.070867
ENERGY_SMOOTHED_1D 0.843223 0.001783 2.175150 337.881908 30.858496 368.740404 313.575763 -313.732120     -0.156357        -0.080469         0.080683         -0.923692         -0.762540                     0.116112

The source and smoothed runs use the SAME structural evaluator and SAME reinforcement model.

Change caused only by the 1D energy smoothing:

Delta Pu = 26.470558746 kN
Delta Pc = 21.279194759 kN
Delta Ps = 5.191363987 kN

The smoothed stationary point is:

D_u = 0.843222832062
q_u = 0.001782909501
A_u = 2.175149591 mm
Pc   = 337.881907588 kN
Ps   = 30.858496227 kN
Pu   = 368.740403815 kN

Experiment is used only now, after the material rule was fixed:

Pf = 368.312750 kN
error = 0.116112 %

This closeness is a consequence, not a calibration target.

## 6. Formal zero-spatial status

This R10 execution deliberately uses high-order full-halfwave Gauss integration ONLY as a same-equation audit/reinsertion calculation.

Therefore:

R10_1D_ENERGY_SMOOTHING = PASS
MULTIAXIAL_REINSERTION   = PASS
CASE21_REINSERTION_AUDIT = PASS

but

FORMAL_ZERO_SPATIAL_QUADRATURE_PRODUCTION = HOLD.

The next formal step is not another material change. It is to feed THIS FROZEN one-dimensional smooth scalar into the already-existing zero-spatial nested-D15 compiler and rerun the same Case21 equilibrium/limit equations.

No Swartz24 batch is started by R10.


## 7. High-order same-equation refinement

The final reported values below reclose the low-q equilibrium branch using 40x40x24 audit quadrature and evaluate the selected states with 48x48x28.

             model      D_u      q_u   A_u_mm      Pc_kN     Ps_kN       P_kN    Rc_kNmm     Rs_kNmm  R_total_kNmm  lambda_plus_min  lambda_plus_max  lambda_minus_min  lambda_minus_max  error_vs_experiment_percent
     SOURCE_FOSTER 0.705031 0.002192 2.674163 316.648566 25.678100 342.326666 279.623336 -279.540484      0.082853        -0.099118         0.099352         -0.804149         -0.605680                    -7.055440
ENERGY_SMOOTHED_1D 0.843371 0.001783 2.175640 337.863088 30.863892 368.726980 313.769708 -313.815084     -0.045375        -0.080645         0.080825         -0.924016         -0.762546                     0.112467

Final energy-smoothed Case21 audit:

D_u = 0.843371071911
q_u = 0.001783311848
A_u = 2.175640455 mm
Pc   = 337.863087746 kN
Ps   = 30.863892427 kN
Pu   = 368.726980173 kN
R    = -4.537517435e-02 kN mm
error vs experiment = 0.112467 %

The source baseline in the SAME execution is:

Pu_source = 342.326666140 kN
Delta Pu  = 26.400314033 kN

Again, this is an audit consequence of a material-only energy rule, not a capacity calibration.


## 8. Final 48x48x28 same-equation reclosure

For the final audit values, both D and q are reclosed with the same 48x48x28 evaluator.

             model      D_u      q_u   A_u_mm      Pc_kN     Ps_kN       P_kN    Rc_kNmm     Rs_kNmm  R_total_kNmm  lambda_plus_min  lambda_plus_max  lambda_minus_min  lambda_minus_max  error_vs_experiment_percent
     SOURCE_FOSTER 0.705727 0.002194 2.676738 316.630682 25.703347 342.334029 279.936345 -279.936345  1.421085e-12        -0.099213         0.099447         -0.804940          -0.60628                    -7.053440
ENERGY_SMOOTHED_1D 0.843270 0.001783 2.175523 337.863269 30.860195 368.723464 313.769766 -313.769766 -1.924968e-08        -0.080641         0.080821         -0.923911          -0.76245                     0.111512

Adopted R10 audit result:

D_u = 0.843270404669
q_u = 0.001783215182
A_u = 2.175522522 mm
Pc   = 337.863269121 kN
Ps   = 30.860195006 kN
Pu   = 368.723464127 kN
R    = -1.925e-08 kN mm
error vs experiment = 0.111512 %

Same-execution source baseline:
Pu_source = 342.334029463 kN

Delta Pu = 26.389434664 kN.

# NZ-SCCM R09A — TENSION SATURATION SENSITIVITY

Date: 2026-08-10

## 1. Question

Test the user's hypothesis directly:

> In axial compression stability, force equilibrium and tangent/stability equilibrium should be dominated by the compression side. Therefore the tensile branch may be simplified much more aggressively than in R08.

R09A changes ONLY the tensile branch. Compression, geometry, reinforcement and the explicit limit equations are kept fixed.

No saturation level is chosen from the Case21 experiment.

## 2. Tested tensile functions

R08 baseline:
rounded peak at about 0.09 fc followed by monotone decay to 0.03 fc.

R09A saturation family:

u_t(lambda)
= u_inf * r/(1+r),

r = kappa lambda/u_inf,

lambda >= 0.

Derivative:

u_t'(lambda)
= kappa/(1+kappa lambda/u_inf)^2.

Properties:
- u_t(0)=0;
- u_t'(0)=kappa;
- monotone increasing;
- no peak, no dip, no rebound;
- asymptotic plateau u_inf.

Executed:
SAT03: u_inf=0.03
SAT05: u_inf=0.05
SAT07: u_inf=0.07

## 3. Explicit RC chain

For each candidate, the same R08 architecture is used:

P = Pc + Ps,
R = Rc + Rs,

L = P_D R_q - P_q R_D.

Reinforcement is analytic and inserted before solving the limit state.

Concrete Pc(D,q), Rc(D,q) are represented locally by explicit degree-(16,16) Chebyshev surfaces around the mechanically located main branch. Their coefficients and analytic derivatives are part of the saved artifact.

The offline full-halfwave evaluation used for coefficient identification remains an audit/identification step; runtime limit-state evaluation is explicit.

## 4. Results

candidate  u_inf_over_fc      D_u      q_u    A_u_mm      Pc_kN     Ps_kN      Pu_kN  error_vs_experiment_percent  audit_P_kN_same_root  audit_R_kNmm_same_root  explicit_minus_audit_P_kN  lambda_plus_min  lambda_plus_max  lambda_minus_min  lambda_minus_max  steel_all_elastic  Pc_max_abs_kN  Pc_p95_abs_kN  Rc_max_abs_kNmm  Rc_p95_abs_kNmm
      R08            NaN 0.706185 0.016544 20.183383 317.303287 18.299093 335.602379                    -8.881140            335.601875               -0.024836                   0.000504        -0.708244         1.011510         -1.415726          0.302053               True       0.080042       0.048789        15.204136         8.470245
    SAT03           0.03 0.674303 0.016682 20.352646 305.395122 17.006820 322.401942                   -12.465169            322.401980                0.020661                  -0.000038        -0.714026         1.024344         -1.389721          0.345875               True       0.039744       0.023412         6.094611         3.230362
    SAT05           0.05 0.732368 0.017503 21.353308 316.373301 18.449678 334.822979                    -9.092754            334.823023                0.003797                  -0.000044        -0.748410         1.101621         -1.482251          0.365533               True       0.045422       0.020882         8.291180         3.090119
    SAT07           0.07 0.789742 0.018277 22.297809 325.931658 19.879457 345.811115                    -6.109383            345.810991                0.004502                   0.000124        -0.780802         1.176881         -1.572094          0.383845               True       0.043230       0.029272         8.467818         4.801751

Sensitivity across SAT03, SAT05, SAT07:

Pu span = 23.409173 kN
Pu span / mean Pu = 7.001495 %
D span = 0.11543949
q span = 0.00159440

## 5. Interpretation

The calculation directly measures whether the tensile law is a primary or secondary control variable for Case21.

If the SAT03–SAT07 Pu band remains narrow while Pc dominates the total load, the tensile branch should NOT be given a high-complexity source-faithful representation. A monotone saturation law is then mechanically sufficient for this class of axial-compression stability calculation.

If the band is wide, the tensile membrane contribution must remain an explicit calibrated physical component.

The comparison with the R08 rounded-peak law is included only after all three SAT candidates were predefined.

## 6. Status

R09A_TENSION_SATURATION_SENSITIVITY = EXECUTED
COMPRESSION_BRANCH = UNCHANGED
REINFORCEMENT = SAME ANALYTIC R08 FORM
EXPLICIT_P_R_L = PASS_DIAGNOSTIC
FORMAL_ZERO_QUADRATURE_PRODUCTION = HOLD (same offline-identification caveat)

The next action must be chosen from the actual sensitivity result, not assumed in advance.

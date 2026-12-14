# NZ-SCCM R07R — EXPLICIT SURFACE SIMPLIFICATION AND CAPACITY CHAIN

Date: 2026-08-10

## 1. Purpose

Execute the latest priority reset:

> do not pursue minimum pointwise material regression error;
> allow deliberate under-use of sharp material peaks;
> allow 4D current surfaces or whole/global target functions;
> require the final capacity to come from explicit formulas and explicit derivatives.

This R07R deliberately tests the simplest end-to-end route.

## 2. Explicit material family

For each candidate,

u(lambda)
= lambda N5(lambda) / D6(lambda),

N5(lambda)
= kappa + a1 lambda + a2 lambda^2 + a3 lambda^3 + a4 lambda^4 + a5 lambda^5,

D6(lambda)
= 1 + b1 lambda + b2 lambda^2 + b3 lambda^3
  + b4 lambda^4 + b5 lambda^5 + b6 lambda^6.

Derivative:

u'(lambda)
= [(N + lambda N')D - lambda N D'] / D^2.

The 2x2 current stress is the matrix/spectral function

sigma = fc u(Eu).

Therefore the principal stresses are simply

sigma_i = fc u(lambda_i),

and the full tensor is reconstructed with the standard 2x2 divided difference. No TT/TC/CC runtime state machine is used.

## 3. Deliberate material under-use candidates

These were frozen BEFORE any Case21 capacity evaluation:

A_FC100_FT90:
- compression peak retention = 100%
- tensile peak retention = 90%

B_FC97_FT90:
- compression peak retention = 97%
- tensile peak retention = 90%

C_FC95_FT80:
- compression peak retention = 95%
- tensile peak retention = 80%

All candidates retain:
- zero stress at the origin;
- initial slope through the fixed kappa coefficient;
- about 10% compression residual;
- about 3% tensile residual plateau;
- no pole in the material fitting window [-10,3].

Material screen:
   candidate  compression_peak_retention  tension_peak_retention  denominator_min_on_material_window  minimum_compression_sigma_over_fc  maximum_tension_sigma_over_fc  mean_abs_difference_vs_reference  p95_abs_difference_vs_reference  max_abs_difference_vs_reference                                                                                                                                                                                                                                           anchor_values  least_squares_evaluations
A_FC100_FT90                        1.00                     0.9                            0.608916                          -1.000300                       0.091368                          0.034163                         0.075119                         0.125461   {"-10.0": -0.10023314846680383, "-1.0": -0.9988267873791622, "0.0": 0.0, "0.04998717945397425": 0.08791395426712409, "0.49987179453974245": 0.029062369667121595, "1.0": 0.03248564191618409, "2.0": 0.02588525392148789, "3.0": 0.03254056121237009}                         55
 B_FC97_FT90                        0.97                     0.9                            0.601166                          -0.970283                       0.091388                          0.039435                         0.083214                         0.119868 {"-10.0": -0.10027411560242573, "-1.0": -0.9689336278501901, "0.0": 0.0, "0.04998717945397425": 0.08785179259809175, "0.49987179453974245": 0.029273218616946782, "1.0": 0.03224301518039129, "2.0": 0.025853342879730803, "3.0": 0.032668049596835357}                         50
 C_FC95_FT80                        0.95                     0.8                            0.799914                          -0.950244                       0.081494                          0.039885                         0.082524                         0.092605   {"-10.0": -0.10027095704659816, "-1.0": -0.9492121967027297, "0.0": 0.0, "0.04998717945397425": 0.07683588939025401, "0.49987179453974245": 0.02900604814875668, "1.0": 0.03237348380895877, "2.0": 0.025971925560532974, "3.0": 0.03256763685438128}                         55

This step intentionally does NOT force the fitted function to reproduce the sharp local source peak or transition ridge.

## 4. Minimal multiaxial choice in R07R

R07R deliberately starts from the minimal scalar matrix-function surface

sigma = fc u(Eu)

with NO additional J2/CC/TC enhancement.

This is not a claim that biaxial enhancement is unnecessary.
It is a controlled simplification experiment answering:

> how far can the explicit capacity theory go before extra multiaxial complexity is actually needed?

Any later multiaxial correction must improve a demonstrated deficiency rather than be carried automatically from the old source oracle.

## 5. Whole-structure explicit target

For each material candidate, high-accuracy full-halfwave response values were generated on a fixed D-q box and compressed into explicit finite Chebyshev surfaces:

P(D,q)
= sum_(i=0)^10 sum_(j=0)^10 p_ij T_i(xi_D) T_j(xi_q),

Rq(D,q)
= sum_(i=0)^10 sum_(j=0)^10 r_ij T_i(xi_D) T_j(xi_q).

D in [0.35,1.4]
q in [0.003,0.033]

Each surface has 121 coefficients.

The production evaluation of this candidate target uses no spatial integration: it evaluates the finite polynomial above.

The derivatives are obtained from the same coefficient arrays:

P_D, P_q, Rq_D, Rq_q,

and

L(D,q)=P_D Rq_q-P_q Rq_D.

## 6. Independent off-grid global-target validation

   candidate  P_validation_max_abs_kN  P_validation_p95_abs_kN  Rq_validation_max_abs_kN  Rq_validation_p95_abs_kN  P_coefficient_count  Rq_coefficient_count
A_FC100_FT90                 3.709120                 1.644143                  0.448113                  0.241978                  121                   121
 B_FC97_FT90                 3.758449                 1.618577                  0.454743                  0.249187                  121                   121
 C_FC95_FT80                 3.559361                 1.905909                  0.420768                  0.278135                  121                   121

The global target reproduces the underlying explicit material-surface audit in the present Case21 box to roughly the sub-kN / ~0.1-kN level.

## 7. Explicit stationary roots — concrete only

   candidate  root_success   D_star   q_star  A_star_mm  Pu_explicit_global_target_kN_concrete_only  Rq_at_explicit_root_kN  L_at_explicit_root  audit_material_surface_P_kN_at_same_root  audit_material_surface_Rq_kN_at_same_root  P_global_minus_audit_kN  lambda_plus_min_audit  lambda_plus_max_audit  lambda_minus_min_audit  lambda_minus_max_audit  Case21_experiment_RC_kN_for_scale_only  concrete_only_minus_RC_experiment_percent
A_FC100_FT90          True 0.914265 0.021045  25.674517                                  317.418575           -4.206413e-12       -1.761946e-07                                317.839586                                   0.081234                -0.421011              -0.896014               1.477207               -1.812314                0.546118                               368.31275                                 -13.818195
 B_FC97_FT90          True 0.912204 0.021105  25.748686                                  309.878057           -2.042366e-11       -1.307810e-06                                310.282302                                   0.078447                -0.404245              -0.898531               1.484265               -1.812792                0.554535                               368.31275                                 -15.865509
 C_FC95_FT80          True 0.886755 0.020636  25.175799                                  306.192784            2.140288e-11       -1.635053e-06                                306.649057                                   0.088821                -0.456273              -0.879039               1.430188               -1.767772                0.529170                               368.31275                                 -16.866092

Interpretation:

- these are NOT final RC Case21 capacities because reinforcement is not yet inserted into the same explicit P/Rq equations;
- the Case21 experimental value 368.312750 kN is shown only after all three material candidates were frozen;
- no candidate peak-retention parameter was chosen from that experimental value.

Relative to the old crack-free G31 476.936 kN baseline, deliberate smoothing/under-use alone reduces the concrete-only stationary capacity to roughly the 306–318 kN band.

This is a major mechanical consequence: the local material-shape simplification is not a cosmetic numerical change.

## 8. Formal-status caveat

The present global P/Rq coefficient identification used high-accuracy numerical full-halfwave integration OFFLINE.

The final runtime formula is fully explicit and differentiable, but this identification step is not yet identical to the older zero-quadrature D15 derivation doctrine.

Therefore R07R is classified as:

PASS_PROOF_OF_CONCEPT_EXPLICIT_END_TO_END_CHAIN

but

FORMAL_ZERO_QUADRATURE_PRODUCTION_STATUS = HOLD

until the project chooses one of two routes:

A. accept offline identification of an explicit whole-structure target as a legitimate data-processing step; or

B. regenerate the same P/Rq coefficient data with analytic D15 / named-kernel evaluation.

This distinction is intentionally visible and not hidden.

## 9. R07R decision

- ultra-close material point fitting: REJECTED as objective;
- explicit smooth low-parameter material formula: PASS proof of concept;
- explicit derivatives: PASS;
- explicit P(D,q), Rq(D,q): PASS proof of concept;
- explicit L(D,q): PASS;
- stationary concrete-only Case21 roots: PASS diagnostic;
- reinforcement: OPEN;
- source-grounded extra multiaxial enhancement: OPEN;
- final RC Pu: OPEN.

Recommended next task:

R08_EXPLICIT_REINFORCEMENT_AND_MINIMUM_MULTAXIAL_CORRECTION

First add reinforcement to the SAME explicit P/Rq/L chain.
Only after that, inspect whether a small source-grounded multiaxial correction is actually required.

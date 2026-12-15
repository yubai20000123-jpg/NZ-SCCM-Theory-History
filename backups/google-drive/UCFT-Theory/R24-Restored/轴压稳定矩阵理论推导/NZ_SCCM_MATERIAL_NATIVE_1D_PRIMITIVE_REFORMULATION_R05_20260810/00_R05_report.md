# NZ-SCCM MATERIAL-NATIVE 1D PRIMITIVE REFORMULATION R05

Date: 2026-08-10

## 1. Identity
Same G18/G20/G27 current-map route.
No 2D surface refit. No spatial quadrature. No Case21/Swartz Pu calibration.

## 2. Material-native NC scalar domain contract

Use dimensionless equivalent-uniaxial coordinate

lambda = eps_u / eps_p,c

with compression negative.

Material-source landmarks:
- compression residual scale: lambda = -gamma2 = -10
- compression peak: lambda = -1
- origin: lambda = 0
- cracking scale: lambda_cr = rho/kappa = 0.049987179454
- tension residual-onset scale: lambda = alpha1*lambda_cr = 0.49987179454

Thus the R05 source-native active-transition interval is

Lambda_M,NC^active = [-gamma2, alpha1*rho/kappa]
                   = [-10, 0.49987179454]

for the current ordinary-concrete material instance.

This interval is defined by material source landmarks, not by Swartz geometry.

## 3. Hard physical landmarks versus allowed regularization

HARD:
- sigma(0)=0
- initial elastic tangent
- compression peak location/value and zero tangent
- tensile cracking/peak scale

SOURCE LANDMARK / project regularization allowed:
- source postcrush transition to residual at gamma2*eps_p
- Foster transition to residual at alpha1*eps_cr
- finite source handoff jumps/history are not preserved as runtime state; C1/C2 conservative current-surface regularization remains allowed

## 4. Important blocker exposed by the material-native domain

A pure Saenz continuation at lambda=-10 gives

sigma/fc = -0.198060530451

whereas the Nguyen source postcrush residual landmark is about -0.1.

The magnitude ratio is 1.980605.

Therefore the old/simple Saenz continuation cannot by itself be promoted as the final NC scalar law on the full material-native postpeak interval. G21 already allowed a smooth conservative postpeak replacement, but that replacement must now be frozen explicitly at material level before final production coefficients are accepted.

## 5. Representation candidates actually screened

The frozen smooth source-shaped U was used only as a benchmark/oracle for representation complexity.

Candidate A:
global Chebyshev polynomial directly in lambda.

Candidate B:
material-scale compactification

chi(lambda)=lambda/sqrt(lambda^2+1),

followed by

U_n(lambda)=sum_(j=0)^n a_j T_j(z(chi)).

delta=1 is the compression-peak material scale; it was not calibrated to Case21/Swartz Pu.

Candidate C:
a degree-9 Hermite polynomial in chi enforcing value+tangent at five landmarks. It satisfies the interpolation constraints exactly but develops unacceptable global oscillation and is rejected.

## 6. Candidate B material benchmark metrics

n=24:
- stress max = 1.5627% fc
- stress P95 = 0.1276% fc
- tangent P95 = 2.3531% of initial tangent

n=32:
- stress max = 1.1274% fc
- stress P95 = 0.0692% fc
- tangent P95 = 1.9274% of initial tangent

These are benchmark representation errors, not a final source-fidelity certificate.

## 7. Why compactification is mathematically important

chi=lambda/sqrt(lambda^2+1) is only a single quadratic algebraic extension.

Any finite polynomial P_n(chi) remains in the same degree<=2 scalar field; polynomial degree does not increase the algebraic extension degree.

After lambda±=mu±sqrt(Q), the generic structural field degree is <=4.

This is materially simpler than the old source-shaped U with Pi+H1+H10, whose R04 structural generic upper degree was <=16.

Therefore the compactified representation is a real complexity reduction, not merely a coordinate replot.

## 8. R05 decision

MATERIAL_NATIVE_1D_PRIMITIVE_REFORMULATION_R05
= PASS_DOMAIN_AND_COMPACTIFICATION_SCREEN__HOLD_FINAL_NC_SCALAR

- material-native domain contract: PASS
- global lambda polynomial: NOT PREFERRED
- landmark Hermite in chi: FAIL SHAPE
- softsign/compactified chi, n=24: PREFERRED MATERIAL SCREEN CANDIDATE, NOT PRODUCTION
- n=32: diagnostic upper order only
- final NC scalar law: OPEN because deep-postpeak smooth-conservative closure must be frozen
- no structural Pu calculation

NEXT:
NC_POSTPEAK_SCALAR_CLOSURE_AND_SOFTSIGN_D15_KERNEL_PRECHECK_R06

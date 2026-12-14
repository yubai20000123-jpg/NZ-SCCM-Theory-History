# NZ-SCCM Current Target Geometric Regularization R01

Date: 2026-08-10

## Purpose
Same-route geometric diagnosis and target reformulation only.
No route switch, no structural Pu calibration, no formal spatial quadrature.

## Existing architecture retained
- G18/G27 invariant current-map architecture
- G20/G21 smooth conservative strength-domain philosophy
- G26 moment-first D15
- G28/G30 direct P-Rq-L kernel

## Key quantitative finding
The old summary "global scale ~3.17 versus tension rise scale ~0.05" was incomplete.
The actual current source-shaped map contains three much thinner regularization layers:
1. lambda ~ 0, controlled by eta_pi = xcr/20 = 0.00249935897
2. lambda ~ xcr = 0.0499871795, H transition r=1
3. lambda ~ 10*xcr = 0.499871795, H transition r=10

The H smoothing width in lambda is approximately
eta_r*xcr = 0.00249935897.

Against the qualification interval width 3.17073171,
the scale ratio is about 1268.6:1.

Therefore the current global approximation pressure is primarily a thin-layer / curvature-concentration problem,
not a generic failure of the invariant current-map architecture.

## Current target reformulation decision
### CC
Retain unchanged:
c_i* = c_i (1 + a_cc c1 c2), a_cc = 0.1072329249362415

### TC/CT
Retain the already-frozen conservative low-parameter target:
c* = c(1-tau), tensile component not amplified.

### TT
G20 p=8 remains the current admissible outer reference.
Diagnostic conservative inner candidates:
- p=8: equal biaxial = 0.917004 ft
- p=4: equal biaxial = 0.840896 ft; reduction vs p8 = 8.30%
- p=2: equal biaxial = 0.707107 ft; reduction vs p8 = 22.89%

R01 recommendation:
- p=4 is the moderate smoothing candidate to carry forward to material-only shape/error screening.
- p=2 is too aggressive to freeze now; retain only as a lower-bound diagnostic.
- No TT exponent is frozen by this step.

### Tensile current-map ridge
This is the primary remaining issue.
Shrinking only the TT/TC strength envelope does NOT remove the lambda-space thin layers.
The next material-only step must widen/regularize the current-map transition corridor while preserving:
- zero-stress origin
- initial elastic tangent
- uniaxial ft axis anchor
- no stress increase over the accepted material target
- same-map tangent
- no runtime material-state partition

## Gate result
TARGET_SURFACE_REFORMULATION_R01 = PASS_DIAGNOSTIC
ROUTE_SWITCH = NO
CC = RETAIN
TC = RETAIN_EXISTING_CONSERVATIVE_TARGET
TT_P4 = AUTHORIZED_FOR_MATERIAL_ONLY_SCREEN
TT_P2 = DIAGNOSTIC_ONLY
PRIMARY_BLOCKER = TENSILE_CURRENT_MAP_THIN_TRANSITION_LAYERS
CASE21_PU = NOT_RUN
SWARTZ24 = NOT_RUN

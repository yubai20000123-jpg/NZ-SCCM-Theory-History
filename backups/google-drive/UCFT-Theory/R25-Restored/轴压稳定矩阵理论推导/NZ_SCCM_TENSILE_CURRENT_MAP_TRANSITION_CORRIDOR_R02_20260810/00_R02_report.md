# NZ-SCCM TENSILE CURRENT MAP TRANSITION CORRIDOR R02

Date: 2026-08-10

## Identity
Same-route G18/G20/G27 current-map reformulation.
No structural Pu calibration. No formal spatial quadrature. No route switch.

## Candidate definition
eta_pi(k)=k*eta_pi0
eta_H(k)=k*eta_H0
and one material-only scalar alpha_T(k) is chosen so the uniaxial tensile peak remains equal to the baseline material anchor.

## Stage A
The originally proposed common-width screen k=1,2,4,8 was executed first.
k>=4 produced excessive TC/CC drift, so the screen was fail-fast refined to k=1.25,1.5,1.75,2.0.

## Stage B main result
k=1.25:
- mean reduction of the three curvature peaks = 19.77%
- TC stress P95 change = 0.210% fc
- TC tangent P95 change = 4.384% of initial normalized tangent

k=1.5:
- mean curvature reduction = 32.96%
- TC stress P95 change = 0.403% fc
- TC tangent P95 change = 9.734% of initial normalized tangent

Thus mild widening is physically plausible, but it cannot be made large enough to remove the analytic complexity without substantially changing the tangent surface.

## Stage C: widening alone does not fix global polynomial complexity
Baseline degree-32 full-domain T max normalized error = 31.81%.
Even k=2 remains approximately 31.32%.
Therefore the compiler difficulty is not removed by reasonable widening alone.

## Stage D: dimensional/spectral-domain reduction
Using the already-existing Case21 diagnostic separated principal spectra at D=0.75,q=0.002:
lambda+ in [-0.1051,0.13584]
lambda- in [-0.86569,-0.62473]

For the same baseline material function:
- full interval, degree 32: T max normalized error = 31.81%
- lambda+ interval, degree 32: T max normalized error = 2.28%
- lambda- interval, degree 6: absolute error = 5.192e-12

This is a much stronger complexity reduction than mild physical smoothing.

## R02 decision
TENSILE_CURRENT_MAP_TRANSITION_CORRIDOR_R02 = PASS_DIAGNOSTIC_WITH_REFRAME

- k=1.25 retained as a moderate physical regularization candidate, not frozen production material.
- k=1.5 retained as a stronger diagnostic candidate.
- k>=1.75 held because tangent disturbance grows too rapidly.
- Pure widening is NOT accepted as the sole solution.
- The next main action is spectral/reachable-domain reduction inside the SAME invariant current-map architecture.
- No runtime TT/TC/CC partition is authorized.
- No Case21/Swartz Pu was used.

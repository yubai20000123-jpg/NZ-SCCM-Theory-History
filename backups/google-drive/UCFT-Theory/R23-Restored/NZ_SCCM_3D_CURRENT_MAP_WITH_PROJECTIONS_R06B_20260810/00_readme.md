# 3D current-map visualization with three orthogonal projections

## What the figures mean
For a four-dimensional constitutive map
(epsilon1, epsilon2) -> (sigma1, sigma2),
a single 3D plot cannot display all four coordinates without ambiguity.

Therefore the correct visual pair is:
1. surface z=sigma1(epsilon1,epsilon2);
2. surface z=sigma2(epsilon1,epsilon2).

Each surface includes projections on all three coordinate planes:
- epsilon1-epsilon2 base plane;
- epsilon1-sigma_i side plane;
- epsilon2-sigma_i side plane.

Together the two figures give the complete geometric view of the 2D current-map manifold embedded in 4D stress-strain space.

## NC status
Figures 01/02/05 use the current NC reference map on lambda1,lambda2 in [-1.2,0.55].

Figures 03/04 show the signed effect of the R02 mild smoothing k=1.25 after retaining the same uniaxial tensile peak.
Positive Delta sigma means the smoothed map gives a larger signed stress; negative means smaller signed stress.

Quadrant metrics:
sector  max_abs_change_over_fc  p95_abs_change_over_fc  mean_signed_change_over_fc  max_positive_change_over_fc  max_negative_change_over_fc
    CC                0.001709                0.000416                    0.000057                     0.001709                     0.000002
 TC_CT                0.005680                0.002110                    0.000509                     0.002121                    -0.005680
    TT                0.000378                0.000268                    0.000165                     0.000378                    -0.000215

## UHPC status
A source-grounded full UHPC surface is intentionally NOT fabricated here.
The current UHPC source ledger states that the complete arbitrary biaxial/3D stress-strain operator is not frozen.
Available UHPC sources provide uniaxial curves, selected TC compression fragments, triaxial strength/failure constraints and test curves, but not yet a complete unified
(epsilon1,epsilon2)->(sigma1,sigma2)
current operator.

Once the UHPC operator is frozen, it should be plotted in exactly this same pair-of-surfaces + three-projection format.

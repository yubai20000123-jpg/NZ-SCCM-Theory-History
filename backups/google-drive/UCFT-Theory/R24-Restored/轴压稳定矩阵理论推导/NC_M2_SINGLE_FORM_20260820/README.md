# NC-M2 single-form constitutive candidate

Goal: one formula in each physical quadrant/cell of the user's 3x3 principal-strain map.

No internal sub-branching is used inside CC, TC, CT or TT.

## Scalar backbones

Compression:
C(c) = 2c/(1+c^2)

Tension:
T(t) = t/(1-t+t^2)

TC/CT softening:
beta(t) = 1/(1+0.15 t^2)

CC enhancement:
eta(c1,c2) = 1 + 0.16 C(c1) C(c2)

## Principal-stress laws

CC:
sigma_i = -fc * eta(c1,c2) * C(ci)

TC:
sigma_t = ft*T(t)
sigma_c = -fc*beta(t)*C(c)

CT: symmetric counterpart.

TT:
sigma_i = ft*T(ti)

Boundary cells epsilon_1=0 and/or epsilon_2=0 are natural limits, not separate material submodels.

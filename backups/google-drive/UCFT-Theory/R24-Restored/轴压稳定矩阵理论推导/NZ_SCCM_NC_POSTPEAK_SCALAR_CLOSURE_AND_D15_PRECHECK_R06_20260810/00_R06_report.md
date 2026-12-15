# NZ-SCCM NC POSTPEAK SCALAR CLOSURE AND D15 PRECHECK R06

Date: 2026-08-10

## 1. Source basis

Nguyen Eqs. 3.69–3.73 use a post-crushing bilinear law:
- peak state: `sigma=sigma_p` at `eps=eps_p`;
- linear descent to `0.1 sigma_p` at `eps=gamma2 eps_p`;
- current source baseline `gamma2=10`;
- residual plateau tangent = 0.

The source therefore contains tangent jumps at the peak and residual onset. G20/G21 already authorize C1/C2 regularization for the memoryless analytic current surface.

## 2. R06 C2 postpeak compression target

Define

`s=(-lambda-1)/9`, `0<=s<=1`,

and

`sigma/fc = -1 + 0.9 q(s)`.

The exact Nguyen source branch is `q=s`.

R06 retains that line exactly except for two endpoint C2 bridges of material-coordinate width

`delta_s=0.05`

(`Delta lambda=0.45` per end).

The normalized start bridge is

`g(tau) = 3*tau^5 - 8*tau^4 + 6*tau^3`,

with

`g(0)=g'(0)=g''(0)=0`,
`g(1)=1`, `g'(1)=1`, `g''(1)=0`.

The end bridge is the symmetric counterpart.

The width was selected only by a material-level gate: the local increase of compression magnitude relative to the exact source line must be <=1% fc.

Executed result:

- max additional compression = 0.888889% fc;
- max conservative reduction = 0.888889% fc;
- `U(-1)=-1`, `U'(-1)=0`;
- `U(-10)=-0.1`, `U'(-10)=0`.

Therefore:

`NC_POSTPEAK_C2_SCALAR_TARGET = PASS`.

This C2 target is a material target for the unified compiler, not a runtime spatial/material state branch.

## 3. Full R06 scalar target used for representation screening

- `[-10,-1]`: R06 C2 source-faithful postcrush target;
- `[-1,0]`: normalized Saenz compression;
- `[0,alpha1*xcr]`: retained current smooth tensile benchmark.

No structural Pu was used.

## 4. Candidate results

### 4.1 Direct polynomial in lambda

Degree 64 is the first tested direct polynomial that reaches the simple material screen:

- max stress error = 1.981970% fc;
- stress P95 = 0.185018% fc;
- tangent P95 = 3.365831% of initial tangent;
- tangent max remains 185.101% in narrow transition neighborhoods.

Its advantage is decisive mathematically: it is a true finite polynomial and therefore has guaranteed finite Beta/D15 closure after invariant reduction.

Its disadvantage is complexity: a generic degree-64 scalar matrix polynomial produces

- `A(J1,J2)`: 1025 unique invariant pairs;
- `B(J1,J2)`: 1056 unique invariant pairs;
- union: 1088 unique `(J1,J2)` pairs.

Thus material Gate B is promising but Gate C is not yet passed.

### 4.2 Softsign compactification

`chi_s=lambda/sqrt(1+lambda^2)`.

At degree 48:

- max stress error = 0.988210% fc;
- tangent P95 = 1.991297% of initial tangent.

It reduces approximation degree but leaves an algebraic structural kernel of generic degree <=4. Direct D15 closure has not been demonstrated.

### 4.3 Möbius compactification

`chi_M=lambda/(1-lambda)`.

For a 2x2 equivalent-uniaxial tensor `E`,

`chi_M(E)=E(I-E)^(-1)=(E-J2 I)/(1-J1+J2)`,

with one scalar invariant denominator

`Delta_M=1-J1+J2=(1-lambda_plus)(1-lambda_minus)`.

The NC material upper tensile landmark is 0.49987179454, so the pole at lambda=1 lies outside the material-native domain, and on the full material square

`Delta_M >= (1-lambda_M,max)^2 = 0.250128221897 > 0`.

Degree 24:
- max stress error = 2.081055% fc;
- tangent P95 = 4.417013% of initial tangent.

Degree 48:
- max stress error = 0.984912% fc;
- tangent P95 = 2.369704% of initial tangent.

After Case21 substitution,

`Delta_M=1-I1+I2=A0(s,t)+A1(s,t) zeta+A2(s,t) zeta^2`.

For fixed in-plane coordinates, integer-power thickness integrals of

`1/(a+b zeta+c zeta^2)^m`

are elementary-recursive, reducing to rational endpoint terms plus the `m=1` log/atan/artanh master.

But the remaining 2D master contains the quadratic discriminant as a nontrivial polynomial in `s=sin^2 X`, `t=sin^2 Y`. R06 has not proved a small Beta/Appell/Carlson closure.

Therefore:

`MOBIUS_D15_KERNEL = HOLD_NOT_YET_CLOSED`.

## 5. R06 comparison

The situation is now sharply defined:

- Direct lambda polynomial: **integration solved**, representation complexity high.
- Softsign: representation efficient, integration identity unresolved.
- Möbius: no spectral square root and only one invariant denominator, but exact remaining in-plane master unresolved.

There is no justification to select a compiler from material error alone.

## 6. Formal decision

`R06 = PASS_POSTPEAK_C2__HOLD_FINAL_COMPILER`

`NC_POSTPEAK_C2_SCALAR_TARGET = PASS`

`GLOBAL_LAMBDA_N64 = PASS_MATERIAL_SCREEN / HOLD_GATE_C`

`SOFTSIGN_N48 = PASS_MATERIAL_SCREEN / HOLD_KERNEL`

`MOBIUS_N24_N48 = PROMISING / HOLD_KERNEL`

`CASE21_PU = NOT_RUN`

`SWARTZ24_PU = NOT_RUN`

`ROUTE_SWITCH = NO`

## 7. Next task

`R07_HEAD_TO_HEAD_KERNEL_COMPLEXITY_DECISION_GLOBAL_POLY64_VS_MOBIUS24`

R07 must not fit another material family.

It will compare only two already executed candidates:

1. degree-64 direct polynomial:
   prove the exact moment count, recurrence and actual D15 operation count without naive full expansion;

2. degree-24 Möbius:
   perform exact thickness elimination of the master `Delta_M^0`, exploit parity/symmetry, and determine whether the remaining 2D master reduces to a small named kernel.

Decision rule:
- if Möbius needs PF/large ODE/master systems -> FAIL;
- if direct polynomial can be contracted with an auditable finite recurrence of acceptable size -> prefer direct polynomial;
- otherwise HOLD and return to the material target, not to blind compiler search.

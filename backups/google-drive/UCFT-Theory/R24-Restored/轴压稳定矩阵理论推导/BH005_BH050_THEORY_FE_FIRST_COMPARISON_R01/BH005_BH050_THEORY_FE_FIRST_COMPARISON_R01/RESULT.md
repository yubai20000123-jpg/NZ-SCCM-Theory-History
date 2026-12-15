# BH005–BH050 Theory–FE first mechanism comparison R01

## 1. Evidence boundary

This report compares:

- the frozen common-R06 theory-side quantities already archived before this FE extraction;
- the completed read-only R02 ODB extraction supplied for BH005, BH010, BH020, BH032 and BH050.

No FEM quantity is used to alter a theory root. No new section-force integration is claimed. FE face/UHPC “shares” below are explicitly **mean-stress diagnostics**, not verified formal membrane resultants.

## 2. Peak load comparison

| Model | Theory R06 / MN | FE / MN | Theory−FE |
|---|---:|---:|---:|
| BH005 | 2.462332 | 2.355811 | +4.52% |
| BH010 | 4.583373 | 4.304329 | +6.48% |
| BH020 | 8.557978 | 8.007901 | +6.87% |
| BH032 | 10.940535 | 10.990480 | -0.45% |
| BH050 | 13.356376 | 12.591227 | +6.08% |

The equal-contract BH050 comparison is therefore **+6.08%**, not the earlier +9.30% against the excluded legacy BH050 ODB.

## 3. First major result — the R06 event-order classification is qualitatively supported

The theory predicts:

- BH005/BH010/BH020: yield-first;
- BH032/BH050: local-buckling-first.

The FE event fields show the same family transition in deformation character.

At `0.50 Pu`, the maximum incremental local-wave amplitude relative to the initial local imperfection scale `A0=Lx/1600` is approximately:

- BH005: 0.36 A0
- BH010: 0.30 A0
- BH020: 0.72 A0
- BH032: 1.68 A0
- BH050: 11.31 A0

BH050 already has a large elastic/postbuckling wave at 0.50 Pu while TOP/BOTTOM face PEEQ is still zero. BH020, by contrast, remains below A0 at 0.50 Pu and develops the large wave later, after steel yielding has started. This is strong evidence that the theory's yield-first/local-buckling-first split captures a real FE mechanism transition.

## 4. Second major result — the local wavelength is not the obvious BH050 failure

For the strong central strips, the detected lobe spacing at peak is of the same order as the frozen theoretical `Ly=a/9`.

- BH020 BOTTOM: theory Ly=222.2 mm; detected strong-lobe mean spacing≈226.7 mm (+2.0%), with 4 strong lobes retained by the diagnostic peak detector.
- BH020 TOP: theory Ly=222.2 mm; detected strong-lobe mean spacing≈226.7 mm (+2.0%), with 4 strong lobes retained by the diagnostic peak detector.
- BH032 BOTTOM: theory Ly=355.6 mm; detected strong-lobe mean spacing≈365.7 mm (+2.9%), with 8 strong lobes retained by the diagnostic peak detector.
- BH032 TOP: theory Ly=355.6 mm; detected strong-lobe mean spacing≈405.3 mm (+14.0%), with 4 strong lobes retained by the diagnostic peak detector.
- BH050 BOTTOM: theory Ly=555.6 mm; detected strong-lobe mean spacing≈525.0 mm (-5.5%), with 9 strong lobes retained by the diagnostic peak detector.
- BH050 TOP: theory Ly=555.6 mm; detected strong-lobe mean spacing≈557.1 mm (+0.3%), with 8 strong lobes retained by the diagnostic peak detector.

Because the FE response localizes and suppresses some lobes, this is not an exact modal-identity proof. It is sufficient, however, to say that the frozen local longitudinal scale `a/9` is **not presently the leading suspect**. The more important discrepancies occur in terminal-state load redistribution and section kinematics.

## 5. Third major result — BH050 does not reach the frozen UHPC compression-peak contact at FE ultimate

The common theory terminal closure enforces a UHPC longitudinal compression-face strain of `-0.0035`.

From the actual FE UHPC fields, the approximate first crossing of `min(LE33)=-0.0035`, based only on the six extracted ascending-branch checkpoints, is:

- BH005: 0.579 Pu; FE peak min LE33=-0.008089
- BH010: 0.625 Pu; FE peak min LE33=-0.007928
- BH020: 0.691 Pu; FE peak min LE33=-0.007692
- BH032: 0.843 Pu; FE peak min LE33=-0.005154
- BH050: not reached by FE peak; FE peak min LE33=-0.002813

The decisive point is BH050:

`min LE33_FE(Pu) = -0.002813`

which is substantially less compressive than `-0.0035`. Therefore the FE structure reaches its global peak **before the theory's frozen UHPC compression-peak terminal contact is reached**.

BH032 is different: its FE field crosses `-0.0035` at approximately `0.843 Pu` and continues to the peak. This establishes a genuine BH032→BH050 change in the relevance of the frozen terminal active set.

## 6. Fourth major result — BH032 load sharing is close; BH050 reverses the trend

Using the raw section-point means only as a diagnostic:

### BH032

- theory: UHPC 64.24%, steel faces 31.45%, web 4.31%;
- FE mean-stress diagnostic: UHPC 61.42%, steel faces 31.81%, web 4.15%.

### BH050

- theory: UHPC 73.49%, steel faces 23.19%, web 3.33%;
- FE mean-stress diagnostic: UHPC 56.86%, steel faces 38.42%, web 3.32%.

These FE values are **not** a replacement for the still-missing formal section integration. Their importance is the direction of the trend: BH050 FE unloads the core relative to BH032 and retains/increases steel-face participation, whereas the frozen theory moves strongly in the opposite direction.

## 7. Fifth major result — the BH050 steel discrepancy is strongly face-asymmetric

At BH050 peak, the frozen theory face-mean longitudinal stresses are:

- TOP: `-75.74 MPa`
- BOTTOM: `-222.06 MPa`

The FE section-point means are:

- TOP: `-256.87 MPa`
- BOTTOM: `-226.94 MPa`

Thus the theory BOTTOM face is already close to the FE diagnostic mean, while the theory TOP face is under-compressed by about `181.1 MPa`.

The same pattern appears in transverse mean stress:

- theory TOP/BOTTOM: `+190.77 / -62.47 MPa`;
- FE TOP/BOTTOM section-point means: `+26.01 / +28.71 MPa`.

Meanwhile FE local transverse peaks reach about 410 MPa. Therefore the FE absolutely does develop strong transverse membrane/bending action, but it is **localized**, not a large opposite-signed full-face mean transverse state of the type produced by the frozen BH050 terminal root.

This makes a generic “R02 has no transverse membrane effect” explanation untenable. The stronger issue is the **spatial/section redistribution produced by the terminal coupled root**.

## 8. Sixth major result — first-local-yield capping is probably incomplete, but it cannot be the sole cause

BH050 FE at 0.50 Pu already has local waves of about 4 mm while both steel faces remain essentially elastic. At 0.75 Pu the faces begin yielding and the local waves are already roughly 8–11 mm. At the peak, face PEEQ remains only about 0.039/0.030, whereas the WEB/PBL family reaches about 0.122.

This means the slender face continues to carry substantial axial compression through a very large geometric postbuckling state with relatively modest face plastic strain.

The current R06 first-local-yield gate freezes a local-buckling-first face to the whole-width mean resultant at its first local-yield state. That is a plausible source of lost post-yield face capacity.

However it cannot be the whole BH050 error, because the **theory TOP face remains uncapped R02** and is nevertheless the face with the largest longitudinal mean-stress discrepancy. The primary problem must therefore sit at least partly upstream in the coupled terminal state/section kinematics.

## 9. Through-thickness kinematic diagnostic

A local linear fit of UHPC `LE33(Y)` was performed at every available x–z station using only stations with at least six distinct through-thickness element-centroid levels.

- BH032 theory `|kappa_L| = 4.79e-5 /mm`; FE maximum reliable local fitted `|dLE33/dY| ≈ 4.44e-05 /mm`.
- BH050 theory `|kappa_L| = 6.50e-5 /mm`; FE maximum reliable local fitted `|dLE33/dY| ≈ 2.21e-05 /mm`.

The BH032 magnitude is of the same order as an observed FE local section gradient. The BH050 theory curvature exceeds every corresponding six-level local fit by roughly a factor of `2.94`.

This diagnostic is not promoted to a formal generalized-coordinate equality because FE local warping makes `LE33(Y)` station-dependent. It nevertheless reinforces the same conclusion as the face-stress comparison: the BH050 frozen terminal root is producing too much through-thickness/face asymmetry.

## 10. Current mechanism ranking

### High confidence

1. **The local-buckling event-order gate is qualitatively correct.**
2. **The local longitudinal wavelength scale is broadly consistent with FE.**
3. **The BH050 frozen UHPC compression-peak terminal contact is not the FE ultimate mechanism.**
4. **BH050 theory shifts too much compression to UHPC and too little to the steel faces.**
5. **The largest face-mean mismatch is the uncapped theory TOP face, so the R06 local-yield cap alone cannot explain BH050.**

### Medium confidence

6. The BH050 terminal coupled root overstates the section curvature/asymmetry required by FE.
7. A post-local-yield continuation of the steel-face resultant is still needed eventually, because FE continues to carry load after first local yield.

### Not yet justified

8. Do not replace R06 with an empirical effective-width law.
9. Do not calibrate the terminal strain to the BH050 FE peak.
10. Do not alter `Ly=a/9` based on the present evidence.
11. Do not claim a formal five-case load-share comparison until the same section-resultant integration contract is executed on all ODBs.

## 11. Recommended next theoretical test

The next theory operation should be a **BH032–BH050 terminal-active-set audit**, not a new fit.

Hold fixed:

- R02 geometry and local wavelength;
- NC-M6 material operator;
- Airy backbone;
- zero formal spatial/thickness quadrature;
- current R06 yield/local-buckling event-order classification.

Then ask only:

> What internal path-free condition should terminate BH050 before the forced UHPC `eps_L=-0.0035` contact, while leaving BH032 essentially unchanged?

The first candidates to audit are the existing coupled Jacobian/tangent loss and admissibility margins along the BH032-connected branch. Only if those fail to identify the FE-supported mechanism should a new post-local-yield steel-face continuation law be introduced.

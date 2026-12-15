# BH005–BH050 THEORY COMPARE R01 — Result

## 1. Purpose

This package freezes the **theory-side observables** needed for later one-to-one comparison with the Abaqus ODB extraction of BH005, BH010, BH020, BH032 and BH050. It does not modify R06, re-fit parameters, use FEM in root selection, or introduce numerical spatial/thickness quadrature.

## 2. Common branch transition

| Case | b/H | Lx/ts | sigma_cr/fy | R06 branch | Pu_R06 (MN) |
|---|---:|---:|---:|---|---:|
| BH005 | 5 | 14.0625 | 28.2957 | YIELD_FIRST_R04 | 2.46233215 |
| BH010 | 10 | 28.1250 | 7.0739 | YIELD_FIRST_R04 | 4.58337285 |
| BH020 | 20 | 56.2500 | 1.7685 | YIELD_FIRST_R04 | 8.55797773 |
| BH032 | 32 | 90.0000 | 0.6908 | LOCAL_BUCKLING_FIRST_R02_R06 | 10.94053451 |
| BH050 | 50 | 140.6250 | 0.2830 | LOCAL_BUCKLING_FIRST_R02_R06 | 13.35637635 |

The current five-case family therefore crosses from yield-first to local-buckling-first between BH020 and BH032. This is a useful FE mechanism check independent of final-load error.

## 3. BH032 frozen terminal state

- `Pu = 10.9405345132294 MN`
- `q = 0.00137889961633743`
- `bq = 2.20623938614 mm`
- `eps_T0 = +1.60605822952534e-4`
- `eps_L0 = -0.00249442810080108`
- `kappa_T = 2.07125070401497e-5 /mm`
- `kappa_L = 4.78843761523297e-5 /mm`
- branch: `LOCAL_BUCKLING_FIRST_R02_R06`

BH032 theory/FE phase shares are already close: theory `(UHPC, steel faces, web) = (64.24%, 31.45%, 4.31%)`; FE `(66.49%, 28.95%, 4.56%)`.

## 4. BH050 frozen terminal state

- `Pu = 13.3563763545430 MN`
- preferred equal-contract FE comparator = `12.591227 MN`
- theory/FE difference = `6.0768%`
- `q = 0.004772819645833164`
- `bq = 11.9320491146 mm`
- `eps_T0 = +2.820431413e-5`
- `eps_L0 = -0.00213545799`
- `kappa_T = 4.402758337803803e-5 /mm`
- `kappa_L = 6.497819104663830e-5 /mm`
- active UHPC contact: `eps_L(z=-21 mm) = -0.0035`

### BH050 steel local-capacity data

Upper face at terminal state:

- `U+ = 0.169266885792264 mm`
- mean `(sigma_T, sigma_L, tau_LT) = (+190.77460961, -75.74344920, 0) MPa`
- local VM max = `239.872701525 MPa` at approximately `(u,v)=(-1, 0.69204902235)`

Lower face:

- raw full-strain R02 would give `U=4.99939554164 mm` and local VM max `960.317703343 MPa` — **inadmissible diagnostic state**
- R06 first-local-yield projection: `eta_y=0.384465068379632`
- active capacity wave: `U=2.93984591447788 mm`
- returned mean `(sigma_T, sigma_L, tau_LT)=(-62.47131505,-222.05557064,0) MPa`
- local VM max = `355 MPa` at `(u,v)=(0.757308975358,-1)`

R06 therefore supplies a **first-local-yield capacity state**, not the actual post-yield FE peak bulge history.

## 5. BH050 section/load-share diagnostic

Frozen theory longitudinal resultants per unit width:

- UHPC `N_L = -3775.20864050157 N/mm`
- steel faces `N_L = -1191.19607935637 N/mm`
- web `N_L = -170.904638861559 N/mm`
- total/demand `N_L = -5137.30935871948 N/mm`

Phase shares:

- Theory R06: UHPC `73.49%`, steel faces `23.19%`, web `3.33%`
- Equal-contract FEM: UHPC `55.80%`, steel faces `40.61%`, web `3.58%`

Thus the remaining BH050 anomaly is not primarily the web. The frozen theory shifts much more terminal compression to UHPC and much less to the two steel faces than the equal-contract FE model, even though total Pu disagreement has reduced to about 6.08%.

## 6. What is deliberately not fabricated

No unarchived BH005/BH010/BH020 terminal kinematics, phase resultants, R02 pointwise fields, or NC-M6 thickness stress fields have been guessed. Their cells are explicitly tagged `NOT_ARCHIVED_IN_CURRENT_R06_BATCH`.

No post-yield `U(P)`, PEEQ history, damage history, energy history, or plastic-zone propagation exists in the frozen path-free theory. These are tagged `NA_THEORY_ARCHITECTURE`, not zero.

## 7. Highest-value later FE comparison

The primary mechanism matrix should compare, for every case:

1. `Pu`
2. `sigma_cr/fy` and event order
3. local wave/bulge with the correct state label
4. `eps_T0, eps_L0, kappa_T, kappa_L`
5. local/mean `sigma_L` and `sigma_T`
6. UHPC / steel-face / web longitudinal force fractions
7. terminal active mechanism versus FE peak physical mechanism

The key question is **where BH050 first departs from the BH032-like mechanism**, not merely whether its final Pu is high or low.

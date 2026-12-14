# BLIND12 CONVERGENCE PROTOCOL R03

## Locked path solver

```text
initial load step       5.0e-5
minimum load step       1.0e-7
maximum load step       2.0e-4
growth / reduction      1.45 / 0.5
Newton tolerance        2.0e-8 (fixed row-scaled infinity norm)
Newton iterations       40
SVD rcond               1.0e-12
line-search factors     1, 1/2, ..., 2^-17
maximum lambda          0.006
maximum steps           180
arc scales              sq=1 mm, slambda=2.0e-4
arc radius              0.8 initial, 0.05 minimum, 2.0 maximum
```

Once switched, a branch remains under pseudo-arclength control. Tangents are
oriented by positive dot product with the preceding tangent; force increase is
not used as a direction rule.

## Integration sequence

| ID | UHPC in-plane | UHPC thickness | Shell x per local wave | Shell y |
|---|---:|---:|---:|---:|
| Q0 | 16×16 | 7 | 8 | 8 |
| Q1 | 20×20 | 9 | 10 | 10 |
| Q2 | 24×24 | 11 | 12 | 12 |
| Q3 if needed | 28×28 | 13 | 16 | 16 |

Q0 and Q1 are always run at M0. Higher Q levels are run only until the first
adjacent pair passes every metric.

## Ritz/global sequence

| ID | In-plane | Global modes |
|---|---|---|
| M0 | Level-2 | G2 |
| M1 | Level-3 | G3 |
| M2 | Level-4 | G4 |
| M3 | Level-5 | G5 |

The first adjacent passing pair selects its higher member. M0 is never accepted
without comparison.

## Simultaneous acceptance metrics

- \(N_u\) relative change \(\le5\times10^{-3}\);
- \(\lambda_u\) relative change \(\le5\times10^{-3}\);
- every force partition change divided by current total force
  \(\le5\times10^{-3}\);
- common global-mode and every local-amplitude change divided by \(B_c\)
  \(\le2\times10^{-4}\);
- peak branch identity unchanged;
- at least four valid postpeak points;
- direct force and energy derivative satisfy
  \(10^{-3}\,\mathrm N+10^{-6}\max(|N_d|,|N_e|)\).

Peak refinement uses at most 14 scalar equilibrium evaluations and requires a
lambda bracket no wider than \(10^{-8}\) and a final relative force change no
larger than \(10^{-9}\).

## Failure handling

For a failed step the record contains the branch, control mode, attempted
step/radius, and reason. The solver then reduces the path step without changing
any physical or theoretical parameter. Failure of Q3 or M3 to achieve an
adjacent passing pair is reported as non-converged; no lower-level value is
silently promoted to a formal result.

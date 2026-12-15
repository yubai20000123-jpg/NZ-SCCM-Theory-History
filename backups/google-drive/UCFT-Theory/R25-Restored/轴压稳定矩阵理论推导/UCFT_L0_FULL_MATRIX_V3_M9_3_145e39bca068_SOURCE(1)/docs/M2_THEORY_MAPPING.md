# M2 theory-to-code mapping

## In-plane coordinates and functions

The normalized coordinates are

```text
xi  = 2 X / a - 1
eta = 2 Y / B - 1
```

The implemented axial correction family is

```text
U_pq = C_U (1 - xi^2) Jacobi_p^(2,2)(xi) Legendre_q(eta)
```

and the transverse family is

```text
V_pq = C_V Legendre_p(xi) Legendre_q(eta),  (p,q) != (0,0)
```

The index set is `p >= 0`, `q >= 0`, `p + q <= D`, with `D = level`. Ordering is total degree first and increasing `p` within each degree. The resulting counts are exactly `(3,2)`, `(6,5)`, `(10,9)`, `(15,14)`, and `(21,20)`.

The constants `C_U` and `C_V` enforce unit area RMS. The constant transverse mode is absent, so every `V_pq` has zero area mean. No symmetry/parity filter is applied.

## Global modes

For each unique positive input pair `(m,n)`, M2 creates

```text
W_mn = sin(m pi X / a) sin(n pi Y / B)
```

with all first and second derivatives. The raw sine scaling is retained, so a coefficient is a peak modal amplitude. Its area RMS is `1/2`; a separate audit evaluator multiplies by `2` without changing production scaling.

## Local modes

For each shell subplate and each input half-wave candidate `m`, M2 creates

```text
phi = [1 - cos(2 m pi X_local / a_l)]
      [1 - cos(2 pi Ybar / b)]
```

with compact support on that subplate. It satisfies zero value and zero normal slope on all four local boundaries. The raw Yun convention is retained: `max(phi)=4`, area RMS `=3/2`. A separate audit evaluator multiplies by `2/3`; the local physical amplitude is not redefined.

## Scope boundary

M2 contains no material law, state transition, local equilibrium equation, residual, Jacobian, continuation, peak search, `Nu`, or `rho`. Half-wave candidates are carried forward without selection.

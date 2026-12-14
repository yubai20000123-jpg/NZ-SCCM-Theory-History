# BLIND12 SELF CHECK REPORT R03

**Overall:** PASS

| Check | Status | Decisive metric |
|---|---|---|
| Zero-load residual/force/energy | PASS | `R_inf=0.000e+00`, `N=0.000e+00 N` |
| Direct force–energy derivative | PASS | `Δ=2.137e-05 N`, `tol=2.722e+00 N` |
| 25 Jacobian blocks | PASS | `max(error/tol)=2.385e-01` |
| Upper/lower reflected exchange | PASS | `relative force diff=0.000e+00` |
| Q9V3L8 perfect-local trivial path | PASS | `max|A|=1.237e-19 mm`, bifurcations=0 |
| Y5D2F7 amplitude interpretation | PASS | `4A0=0.900000 mm` |
| Rejected-step rollback | PASS | `repeat ΔR=0.000e+00` |
| Arc direction continuity | PASS | `min dot=0.9792620117538061` |

The Q9V3L8 result is a PASS of the prescribed perfect-subplate logic: its exact trivial branch is retained and monitored, but no artificial non-trivial branch is created when the local elastic bifurcation stress exceeds the ideal-plastic cap.

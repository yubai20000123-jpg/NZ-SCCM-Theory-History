# NZ-SCCM nested-D15 Case21 reproducibility closure R1

This R1 package is a **reproducibility repair**, not a new physical theory.

It preserves the original N=60 nested moment-first D15 concrete implementation and the locked analytic Case21 reinforcement contribution. It fixes only the execution/provenance defects found in the 2026-08-09 audit:

- no `/mnt/data/nested_backend_test` hard-coded runtime path;
- formal default is `N=60`, `TOL=1e-6`, `fixed` support mask;
- fixed-mask call count must end exactly at `2021/2021`;
- the original frozen `final_case21_out.txt` and `342.10774 kN` scan are retained only under `legacy_snapshot/` because they are not reproducible from the shipped source/coefficient/mask combination;
- `run_case21_regression.py` rebuilds `D,q -> Pc,Rc -> Ps,Rs -> total Rq=0 -> local smooth limit` from the shipped files.

Formal spatial quadrature points remain zero.

Run:

```bash
python run_case21_regression.py
```

The regenerated result is written to `results/case21_repro_result.json` and the equilibrium scan to `results/peak_scan_regenerated.csv`.

The local limit is determined by solving total `Rq=0` at each D and applying a local quadratic extremum to `P(D)` on the smooth equilibrium branch. On a smooth branch this is equivalent to `L=0` provided `Rq,q != 0`.

## R1 regenerated Case21 result

The current shipped-source combination, after solving **total** `Rq = Rc + Rs = 0` at each D, regenerates:

```text
D_u       = 0.7079484365974951
q_u       = 0.002197905754608218
Pc        = 316.55381122079257 kN
Ps        = 25.784542299511205 kN
Pu        = 342.33835352030377 kN
R_total   = -7.878e-11
A_u       = 2.681445020622026 mm
A0 + A_u  = 5.731445020622027 mm
vs Pf_exp = -7.05226644467134 %
```

The old `342.10774 kN` is retained under `legacy_snapshot/` only. It is not the executable target of R1 because the original frozen raw state is not reproducible from the shipped source/coefficient/mask combination.

The reported independent high-order quadrature audit from the predecessor package is `342.32988 kN`; the R1 formal value differs by only about `+0.00248%`. Quadrature remains audit-only and is not used in the formal result.

**Scope limit:** R1 closes Case21 local reproducibility only. It does **not** authorize the Swartz24 formal production batch. A common state-independent Swartz24 support/compiler policy, TT common-domain qualification, and stress/tangent/Rq/L order-convergence gate remain open.

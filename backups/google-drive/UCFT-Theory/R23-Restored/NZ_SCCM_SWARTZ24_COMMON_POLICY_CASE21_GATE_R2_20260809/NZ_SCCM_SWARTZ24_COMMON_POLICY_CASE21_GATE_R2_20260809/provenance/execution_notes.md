# Execution notes

1. The generalized state generator was checked at `r=1` against the R1 Case21 generator. `I1,I2,Xyy,trq,Kq,G0,G1` were identical to machine precision (max absolute difference 0 for all seven emitted fields).
2. A fixed-mask evaluator was optimized by applying the already-frozen per-operation mask during each multiplication/addition rather than after constructing discarded terms. With the original Case21 local mask it reproduced the strict R1 evaluator at `D=0.71,q=0.00220821`: `intP=-12.487974024875703`, `intR=4.4157843889174195`, `2021/2021` mask calls.
3. A direct state-by-state mask expansion was tested and rejected as the common production policy: one group-1 boundary state added 154,513 retained keys; group-2 high-tension states caused intermediate `T` support growth and multi-minute/timeout behavior. This is precisely the state-dependence/cost pathology the common policy must avoid.
4. The adopted PTDC policy fills coefficient-magnitude holes within a fixed per-operation parity/total-degree envelope. It is one binary mask for every Swartz panel and state; no per-panel mask tuning exists.
5. Independent high-order spatial quadrature appears only in `audit_only` and only evaluates the same finite N60 series for verification. It is not called by the formal evaluator and is not part of `Pu` production.

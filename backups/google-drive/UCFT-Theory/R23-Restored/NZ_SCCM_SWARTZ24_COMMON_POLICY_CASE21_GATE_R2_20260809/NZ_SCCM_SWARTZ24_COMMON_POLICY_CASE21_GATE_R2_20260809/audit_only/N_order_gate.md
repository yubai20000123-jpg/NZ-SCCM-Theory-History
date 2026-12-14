# N-order material/compiler convergence audit

The scalar material-series audit on `x in [-1.25,0.15]` shows monotonic improvement in stress values from N40 to N100, but the **derivative/tangent error remains material**, especially for the tension transition function `T`.

At N60, the max normalized value errors are small (`U:4.64e-4`, `C:1.59e-3`, `T:1.57e-2`), but max derivative errors remain approximately (`U:0.235`, `C:0.945`, `T:9.25`). N100 still has non-negligible derivative errors.

Therefore the R1-required gate is not closed by a scalar `Pu` agreement alone:

```text
N60_STRESS_VALUE_REPRESENTATION = GOOD
N60_DERIVATIVE_TANGENT_CONVERGENCE = NOT_CLOSED
N_ORDER_TOTAL_STRESS_CONSISTENT_TANGENT_Rq_L_GATE = OPEN
```

This audit uses only one-dimensional material-domain sampling; no spatial integration is used here. It is diagnostic and cannot authorize the Swartz24 production batch.

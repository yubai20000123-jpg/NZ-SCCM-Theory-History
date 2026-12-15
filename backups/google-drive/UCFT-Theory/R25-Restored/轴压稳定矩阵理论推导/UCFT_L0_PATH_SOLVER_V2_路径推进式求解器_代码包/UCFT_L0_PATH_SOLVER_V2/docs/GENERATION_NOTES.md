# Generation notes

Generated in response to the requirement that the Layer-0 solver follow the path-update logic derived from Case-1/Case-2 exploration:

- two-way plate second-order path update;
- local panel state update at each step;
- event detection after the current step is recovered;
- no case-level S0/S1/S2 classification;
- no production full finite-difference Jacobian.

## Important limitation

This package is a runnable solver-flow prototype.  It is not a formal R03/R04-certified solver and should not be used as an independent proof of the locked numerical capacities until full regression and Jacobian audits are completed.

The formula block deliberately isolated for later upgrade is:

```text
src/ucft_l0_path_solver/local_panel.py::update_local_panel
```

Replacing the local post-buckling effective-stress law must not change the overall path flow.

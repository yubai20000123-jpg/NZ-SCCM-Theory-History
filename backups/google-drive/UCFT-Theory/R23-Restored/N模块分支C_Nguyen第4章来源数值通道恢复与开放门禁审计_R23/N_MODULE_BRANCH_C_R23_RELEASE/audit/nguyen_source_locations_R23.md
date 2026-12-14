# Nguyen source locations used in R23

Source: `Nguyen-011325526.pdf`.

- Chapter 4, printed pp. 110-125: four-node 16-DOF concrete plate and discrete reinforcement beam formulation.
- Chapter 4, printed pp. 126-130: Eqs. (4.39)-(4.46), load stepping, RECAP in-plane state, K+S assembly, determinant search, 0.5% criterion.
- Chapter 4, printed pp. 130-132: Eqs. (4.47)-(4.51), critical-mode recovery and PRT statement.
- Chapter 5, printed pp. 137-141: Swartz material parameters, in-plane/out-of-plane boundary descriptions, Figure 5.3, Table 5.1 definition `p = nominal total steel ratio (percent)`.
- Chapter 5, mode discussion near printed pp. 149-151: panels 17-24 reported with two sinusoidal half waves.
- Appendix B, printed pp. 280-315: STABILITY equation numbering, `id_stab`, uniform 100 right-hand side on active nodal-w equations, concrete/steel K+S assembly, `stab_conc` scratch output.

Unavailable in the thesis package:

1. Original RECAP load-increment input deck used for Table 5.2.
2. Original `id_stab` nodal boundary-flag input deck for the Swartz runs.
3. Original RECAP state/scratch files containing `emod4`, `estore`, `epsstore` and the values passed to STABILITY at every load step.

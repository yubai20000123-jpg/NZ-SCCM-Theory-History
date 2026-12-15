# NC-M6 UHPC through-thickness comparison contract

At a theory terminal state,

`eps_T(z) = eps_T0 + z*kappa_T`

`eps_L(z) = eps_L0 + z*kappa_L`

and the continuous strains are passed to the frozen NC-M6 current operator to obtain `sigma_T(z), sigma_L(z)` and branch variables.

This package preserves exact terminal kinematics where currently archived (BH032/BH050), but it does **not** fabricate NC-M6 stress profiles without executing the frozen material source. Future visualization points through thickness are allowed only as evaluations of the analytic operator; formal thickness quadrature remains zero.

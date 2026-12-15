# UCFT Layer-0 implementation contract

This solver evaluates one parameterized residual system

\[
\mathbf R(\mathbf q,\lambda;\mathbf p)=\mathbf 0,
\]

where `q` contains only generalized equilibrium unknowns, `lambda` is the path
parameter, and `p` contains geometry, materials, imperfections, modal choices and
numerical integration settings.

The code core must not branch on a case name and must not contain historical
capacity values.  Case files supply parameters only.

The production shell integration rule is composite and high-half-wave aware.
Every Newton evaluation, line-search trial, step acceptance/rejection, residual
vector, force decomposition, subplate summary and tangent matrix must be written
to the run trace directory.

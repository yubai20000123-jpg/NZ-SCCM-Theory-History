# M9 theory-to-code and audit mapping

## 1. Governing boundary

M9 does not alter

\[
\mathbf R(\mathbf q,\lambda;\mathbf q_0)=\mathbf0.
\]

It receives only converged M8 equilibria and produces formal outputs, peak refinement, force closure, subplate response histories, and convergence diagnostics.

## 2. Unique ultimate capacity

Theory:

\[
N_u=\max_{\lambda\in\mathcal P_{valid}}N(\lambda).
\]

Python:

```text
ucft_l0_theory.postprocess.results.solve_and_postprocess
ucft_l0_theory.postprocess.results._refine_branch_peak
ucft_l0_theory.postprocess.results.PeakResult
```

Audit outputs:

```text
results/m9_audit/summary.json
results/m9_audit/path.csv
Summary!Nu_N
Summary!Nu_MN
```

Tests:

```text
tests/unit/test_m9_outputs.py
```

## 3. Axial-force decomposition and energy reaction

Theory:

\[
N=N_c+N_s^++N_s^-.
\]

When `lambda` is the mean axial strain:

\[
N_{energy}=\frac{1}{a_c}\frac{\partial U}{\partial\lambda}.
\]

Python:

```text
ucft_l0_theory.postprocess.results._force_energy_check
ucft_l0_theory.postprocess.export._path_rows
```

Excel formulas:

```text
Path!N_check_N = Nc_N + Ns_plus_N + Ns_minus_N
Path!force_sum_error_N = N_N - N_check_N
Path!energy_error_check_N = N_N - energy_reaction_N
```

Machine audit:

```text
docs/M9_OUTPUT_AUDIT.json
results/m9_audit/force_energy.csv
```

## 4. Per-subplate response and rho

Theory/output definition:

\[
\rho_i(\lambda)=\frac{\bar\sigma_{c,i}(\lambda)}{f_{y,i}}.
\]

Python:

```text
ucft_l0_theory.postprocess.results._subplate_results
ucft_l0_theory.postprocess.results._subplate_results_from_peak
ucft_l0_theory.postprocess.export.export_m9_results
```

CSV:

```text
results/m9_audit/subplates.csv
results/m9_audit/rho.csv
```

Excel formula:

```text
Rho!rho_check = average_compression_stress_MPa / yield_strength_MPa
Rho!rho_error = rho - rho_check
```

Boundary:

```text
rho_feedback_to_layer0 = false
```

## 5. Complete path and state output

Python:

```text
ucft_l0_theory.postprocess.export._path_rows
ucft_l0_theory.postprocess.export._dof_rows
ucft_l0_theory.postprocess.export._peak_state_rows
```

Files:

```text
path.csv
dofs.csv
peak_core_states.csv
peak_shell_states.csv
```

The refined peak is appended to the path export as a separately labelled corrected equilibrium; the original M8 path points are retained unchanged.

## 6. Convergence audit

Python reusable API:

```text
ucft_l0_theory.postprocess.convergence.run_convergence_audit
```

Isolated worker:

```text
tools/m9_convergence_worker.py
```

Deterministic audit:

```text
results/m9_audit/convergence.csv
docs/M9_OUTPUT_AUDIT.json
Convergence worksheet
```

Families:

- in-plane Ritz level;
- through-thickness Gauss order;
- continuation-step scale;
- imperfection-amplitude reduction.

No observed `Nu` is ever reused as an input or a path constraint.

## 7. Transparent Excel reconstruction

Workbook and generator:

```text
results/m9_audit/M9_TRANSPARENT_AUDIT.xlsx
tools/build_m9_excel_audit.py
```

Source sheets are populated from immutable JSON/CSV output. Formula-based audit columns independently reconstruct:

- total force from component forces;
- direct-force/energy-reaction error;
- `rho` from stress and yield strength;
- the maximum force represented in the exported path.

The workbook is an audit/report layer only. It does not solve the nonlinear system and cannot modify the Python result files.

## 8. M10 gate

M9 code/output implementation is complete. M10 remains unauthorized because:

1. the coarse continuation step selected a different branch neighborhood than the two fine steps;
2. the available imperfection-reduction sequence is not asymptotic.

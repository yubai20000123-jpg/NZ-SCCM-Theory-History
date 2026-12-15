# UCFT_L0_FULL_MATRIX_V3

Clean-room V3 project for the UCFT complete Layer-0 unified matrix solver.

## Authoritative boundary

`THEORY_LOCK.md` is the highest-priority theory and engineering contract.  
`THEORY_LOCK.machine.json` is the machine-readable lock list.

The formal Windows project path is:

```text
C:\03SCI\UCFT_L0_FULL_MATRIX_V3
```

## Implemented through M9

### M0 — engineering and locks

- independent Python package namespace: `ucft_l0_v3`;
- authoritative theory lock and hash manifest;
- strict JSON Schema foundation;
- constitutive plugin protocol and registry foundation;
- automated runtime isolation from V2 and forbidden legacy identifiers.

### M1 — parameterized geometry and dynamic DOFs

- three shell-partition input modes;
- independent upper/lower shell geometry and subplate data;
- automatically derived width/thickness and axial-length/width ratios;
- dynamic DOF layout based on the selected Ritz level, global modes, and actual subplate counts.

### M2 — Ritz, global, local, and quadrature foundations

- production in-plane Ritz levels 1-5 using the locked Jacobi(2,2)-bubble/Legendre families;
- zero-area-mean transverse gauge by removal of the constant mode;
- area-RMS normalization of all in-plane basis functions;
- complete four-edge simply supported global sine-mode collection from case input;
- compact-support four-edge clamped local mode families for every real subplate and every supplied half-wave candidate;
- analytic values, first derivatives, and second derivatives;
- mapped Gauss-Legendre interval and rectangle quadrature;
- boundary, normalization, orthogonality, full-rank, derivative, and integral tests.

The global sine modes retain the peak-amplitude convention. The local Yun modes retain `max(phi)=4`, so their amplitudes are not silently redefined by RMS normalization. Separate RMS-normalized audit evaluators are available.

### M3 — constitutive material plugins

- strict plugin catalog and case-level material-definition library;
- `uhpc_spectral_uniaxial_v1`: locked UHPC compression/tension scalar curves, implicit principal plane-stress Poisson closure, spectral stress mapping, and exact consistent tangent including principal-direction rotation;
- `steel_ideal_plastic_v1`: total-strain ideal elastic-perfectly-plastic stress cap with exact physical tangent;
- immutable trial states and transactional `trial/commit/rollback` material-point lifecycle;
- constitutive energy density whose strain gradient matches stress;
- finite-difference consistent-tangent verification at smooth tension, compression, mixed, repeated-principal, elastic-steel, and plastic-steel states;
- exact stress laws remain unaltered by numerical tangent regularization; any later solver regularization must be explicit and external to these physical plugins.

At the exact UHPC zero-strain point the locked elastic plane-stress tangent is selected. A centered finite-difference derivative is not used there because the supplied tension and compression scalar curves can have unequal one-sided slopes; all smooth nonzero states are checked directly by finite difference.

### M4 — initial-imperfection reference configuration

- independent global modal imperfections and independent local imperfection amplitudes for every real upper/lower subplate;
- strict separation of the stress-free reference geometry `w0`, loading increment `Delta w`, and current geometry `wt`;
- relative-reference von Karman membrane strains with all initial/increment and global/local cross terms retained;
- incremental curvature from `Delta w` only;
- exact kinematic derivatives in the complete dynamic DOF order;
- explicit local half-wave candidate configuration without silent preselection;
- zero-load zero-strain, zero-curvature, zero-UHPC-stress, and zero-steel-stress audit.

A positive local amplitude is outward from the UHPC core on either shell side. The lower-shell local field therefore carries a negative sign in the common global-z coordinate. Initial amplitudes remain immutable geometry and are never inserted into the unknown vector.

The full residual identity `R(0,0;q0)=0` is completed only after M6 residual assembly. M4 verifies the pointwise kinematic and constitutive prerequisite and does not fabricate a residual.

### M5 — unique continuous local Galerkin equations

- one division-free Yun large-deflection Galerkin residual for every real upper/lower subplate;
- complete closed-form `k_crx` and membrane-effect `k_p`;
- all half-wave candidates retained, with an explicit candidate configuration required whenever selection is non-unique;
- exact perfect-plate trivial branch and natural tangent loss at the elastic local critical stress;
- continuous imperfection forcing from zero load for nonzero local initial imperfections;
- exact local derivatives with respect to amplitude and averaged compressive stress;
- direct Rayleigh/Galerkin integral audit of the elastic coefficient using the M2 local modes;
- no empirical local equation switching or amplitude cap.

The steel material parameter contract now includes Poisson ratio because local plate bending requires `Es`, `nu_s`, and thickness. The scalar ideal-plastic stress update itself is unchanged.

### M6 — complete residual and finite-difference Jacobian

- complete dynamic residual ordering `[R_qu, R_qv, R_eta, R_A_plus, R_A_minus]`;
- UHPC core volume virtual work with through-thickness integration;
- independent upper/lower scalar longitudinal shell virtual work for every real subplate;
- local/global and initial/increment coupling inherited directly from M4 kinematics;
- local plate bending retained once through the M5 Yun row rather than duplicated in shell through-thickness energy;
- actual subplate-averaged compression stress supplied to every local residual;
- direct compression-positive `N_c`, `N_s+`, `N_s-`, and total force recovery;
- direct-force, virtual-work reaction, and material-energy derivative closure;
- transactional integration-point state bundles;
- centered finite-difference Jacobian with all 25 named blocks;
- exact assembled identity `R(0,0;q0)=0`;
- low-load imperfect response and Nguyen Chapter-6 tangent degeneration audit.

M6 exposes no formal `solve_path`. The fixed-load Newton helper exists only for the stable low-load regression audit. Perfect-system bifurcation is M7 work; analytic Jacobian and formal continuation are M8 work. No peak, `Nu`, `rho`, or placeholder path is generated.

M5 contains no guessed shell stress; M6 now supplies each local row with the actual subplate-averaged compression stress from the integrated shell field.

### M7 — perfect-system bifurcation and nontrivial branch launch

- exact perfect flat axial branch with every global/local out-of-plane coordinate held at zero only when that subspace satisfies all complete residual rows;
- explicit rejection of non-invariant flat states, including physical extension–bending asymmetry that produces nonzero transverse equilibrium rows;
- complete M6 tangent partition and exact Schur condensation of the in-plane Ritz block;
- signed monitoring by the minimum numerically real eigenvalue of the exact condensed tangent, with smallest singular value, symmetry error, and full-mode residual retained as independent diagnostics;
- load-bracketed bisection refinement of the first tangent singularity;
- reconstruction of the full right zero eigenvector, including its eliminated in-plane components;
- corrected positive and negative nontrivial equilibria from `q_cr ± delta phi` using the same unified physical residual plus one scalar projection equation;
- Nguyen Chapter-4 perfect-wall tangent-pencil degeneration audit.

M7 does not independently define an ultimate load. Its corrected positive/negative points are branch-start equilibria that M8 now continues with the same unified residual.

### M8 — analytic Jacobian and unified continuation path

- exact complete `dR/dq` and `dR/dlambda`, including material and geometric tangent terms;
- all 25 named Jacobian blocks retained in the dynamic DOF layout;
- exact chain-rule derivatives of every continuous Yun local row through its own integrated shell-average compression stress;
- analytic/finite-difference `hybrid_check` for both the matrix and load column;
- unique public `solve_path(case)` entry point;
- imperfect systems continue directly from the stress-free zero-load reference;
- perfect systems follow the invariant flat branch, refine the analytic-tangent bifurcation, launch both zero-mode branches, and continue both nontrivial paths;
- damped Newton correction, line search, adaptive load increments, scaled pseudo-arclength continuation, and rollback-safe rejected steps;
- valid discrete post-peak equilibria and a provisional peak bracket without manufacturing a refined `Nu`.

### M9 — formal output and audit layer

- formal correction-based peak refinement and unique `Nu` on valid equilibria;
- complete JSON/CSV path and state outputs;
- per-subplate `rho_i(lambda)` as output-only post-processing;
- direct-force/component-force/energy-reaction closure at every point;
- formula-based Excel transparent audit;
- Ritz, quadrature, continuation-step, and imperfection-reduction studies.

M9 records two unresolved numerical boundaries: the coarse path step selects a different equilibrium neighborhood than the two finer steps, and the current imperfection-reduction sequence is not yet asymptotic. M10 is therefore not authorized.


## Install into the formal Windows path

Extract this project to a temporary directory, open PowerShell in the extracted root, and run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install_to_formal_project.ps1
```

The installer refuses to overwrite a non-empty formal project directory, creates a Windows virtual environment, installs the package in editable mode, preserves/initializes the independent Git repository, and runs the test suite.

## Local development

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest
```

## Current milestone

- M0: complete.
- M1: complete.
- M2: complete.
- M3: complete.
- M4: complete.
- M5: complete.
- M6: complete.
- M7: complete.
- M8: complete.
- M9: implementation complete with recorded convergence warnings.
- M10: not authorized and not represented by executable placeholder outputs or physics.


## M9.3 observability development branch

The `m9.3-observability` branch adds endpoint-level evidence for refined-peak
left/right slopes. It is an audit-only extension: no residual, Jacobian, path,
peak, `Nu`, or Layer-0 feedback equation is changed. See
`docs/M9_3_PEAK_SLOPE_OBSERVABILITY.md`. M10 remains unauthorized.

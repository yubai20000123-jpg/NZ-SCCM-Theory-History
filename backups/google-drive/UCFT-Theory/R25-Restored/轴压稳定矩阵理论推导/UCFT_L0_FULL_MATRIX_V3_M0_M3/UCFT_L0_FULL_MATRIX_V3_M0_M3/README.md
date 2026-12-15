# UCFT_L0_FULL_MATRIX_V3

Clean-room V3 project for the UCFT complete Layer-0 unified matrix solver.

## Authoritative boundary

`THEORY_LOCK.md` is the highest-priority theory and engineering contract.  
`THEORY_LOCK.machine.json` is the machine-readable lock list.

The formal Windows project path is:

```text
C:\03SCI\UCFT_L0_FULL_MATRIX_V3
```

## Implemented through M3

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

No initial-imperfection kinematics, residual equation, continuation path, peak load, `Nu`, or `rho` is fabricated. Those objects remain absent until their corresponding physical modules are implemented and verified in M4-M9.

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
- M4-M10: not represented by executable placeholder physics.

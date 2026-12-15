# UCFT Layer-0 Theory Solver V1

A parameterized implementation of the locked UCFT complete Layer-0 theory.

The solver core contains no Case-1/Case-2 branch and no embedded target capacity.
Geometry, materials, imperfections, mode selections and numerical settings are
provided only through JSON input.

## Windows installation

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install_to_formal_project.ps1
```

Default target:

```text
C:\03SCI\UCFT_L0_THEORY_SOLVER_V1
```

## Run one submitted parameter set

```powershell
.\.venv\Scripts\python.exe -m ucft_l0_theory `
  configs\templates\parameter_submission_template.json `
  results\RUN_001
```

The complete iteration trace is written under:

```text
results\RUN_001\iteration_trace
```

The trace includes every Newton evaluation, residual vector, generalized
coordinate vector, force decomposition, line-search trial, accepted/rejected
step and tangent-matrix snapshot.

## Self-check

```powershell
.\.venv\Scripts\python.exe tools\self_check.py `
  --case configs\examples\smoke_case.json `
  --output self_check_output
```

## Input contract

See:

- `PARAMETER_CONTRACT.md`
- `configs/schemas/case.schema.json`
- `configs/templates/parameter_submission_template.json`
- `CODEX_PARAMETER_RUN_PROTOCOL.md`

## Theory boundary

`THEORY_LOCK.md` and `THEORY_IMPLEMENTATION_CONTRACT.md` are authoritative.
The code must evaluate one parameterized system

\[
\mathbf R(\mathbf q,\lambda;\mathbf p)=\mathbf 0,
\]

where `q` contains equilibrium unknowns and `p` contains configurable physical
and numerical parameters.

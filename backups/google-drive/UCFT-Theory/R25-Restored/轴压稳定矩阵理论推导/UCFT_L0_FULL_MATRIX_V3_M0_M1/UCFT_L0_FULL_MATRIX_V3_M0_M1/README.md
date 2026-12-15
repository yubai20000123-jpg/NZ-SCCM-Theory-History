# UCFT_L0_FULL_MATRIX_V3

Clean-room V3 foundation for the UCFT complete Layer-0 unified matrix solver.

## Authoritative boundary

`THEORY_LOCK.md` is the highest-priority theory and engineering contract.  
`THEORY_LOCK.machine.json` is the machine-readable lock list.

The formal Windows project path is:

```text
C:\03SCI\UCFT_L0_FULL_MATRIX_V3
```

## Implemented in this package

- independent Python package namespace: `ucft_l0_v3`;
- authoritative theory lock and hash manifest;
- strict JSON Schema foundation for formal case inputs;
- three parameterized shell partition modes;
- asymmetric upper/lower shell geometry;
- per-subplate derived width/thickness and aspect ratios;
- dynamic DOF layout based on Ritz level, global modes, and actual subplate counts;
- constitutive plugin protocol, immutable response contract, and registry;
- automated tests blocking runtime imports from V2 and blocking forbidden legacy solver identifiers.

No residual equation, continuation path, peak load, `Nu`, or `rho` is fabricated in this foundation. Those objects are intentionally absent until their corresponding physical modules are implemented and verified in M2-M9.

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
- M1 foundation: complete for partition geometry and dynamic DOF layout.
- M2-M10: not yet represented by executable placeholder physics.

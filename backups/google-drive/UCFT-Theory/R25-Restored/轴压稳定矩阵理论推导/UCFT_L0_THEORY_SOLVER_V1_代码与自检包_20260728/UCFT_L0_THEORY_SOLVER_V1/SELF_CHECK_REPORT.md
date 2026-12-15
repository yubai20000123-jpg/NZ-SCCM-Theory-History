# UCFT Layer-0 Theory Solver V1 — code generation and self-check report

## Generated scope

A new independently named package, `ucft_l0_theory`, was generated.  The solver
uses parameter-only JSON input and contains no Case-1/Case-2 branch, capacity
target or hard-coded historical result.

The retained equilibrium unknown vector is dynamic and follows the locked
Layer-0 configuration.  Geometry, material data, shell partitions, imperfections,
Ritz level, modal selections, quadrature and continuation settings are external
inputs.

## Main implementation changes

1. Region-specific integration replaces one shared whole-domain order.
2. Shell integration is composite and high-half-wave aware.
3. The default shell partition uses the maximum active half-wave count across the
   shell system, preventing artificial upper/lower asymmetry caused only by using
   different quadrature point sets for otherwise symmetric perfect configurations.
4. A full streaming trace records every Newton evaluation, line-search trial,
   accepted/rejected step, q vector, residual vector, force decomposition,
   subplate summary and tangent matrix.
5. A JSON Schema, parameter template, Codex run protocol and Windows scripts are
   included.

## Static and runtime checks

- Python compileall: PASS.
- Package import and packaged-schema loading: PASS.
- Source scan for Case-1/Case-2 tokens or historical capacity values: none in
  `src/`.
- Runtime import/reference to `ucft_l0_v3`: none in `src/`.
- Zero-load residual identity: PASS.
- Analytic/centered finite-difference Jacobian relative error in the smoke state:
  `2.119884841014157e-09` — PASS.
- Full trace creation: PASS.
- Matrix snapshot creation: PASS.
- Imperfect short path: PASS.
- Perfect flat-branch/bifurcation critical tests: PASS.

## Critical tests executed

- basis/quadrature/reference kinematics/material/local residual/full residual:
  39 passed;
- perfect bifurcation tests: 7 passed;
- imperfect continuation path: 1 passed;
- perfect bifurcation continuation path: 1 passed;
- theory-lock hash tests: 2 passed.

Total explicitly executed critical tests: 50 passed.

The container's automatically loaded third-party pytest plugins caused process
teardown delays after the test summary.  Running with
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` removed the delay.  This is not a solver
failure.  The Windows installer invokes only the required project tests and is
not dependent on those container plugins.

## Environment adaptation

A normal editable installation initially failed in the offline container because
pip build isolation attempted to download `setuptools`.  Installation with
`--no-build-isolation` succeeded.  The Windows installer now automatically retries
with that option if the standard command fails.

PowerShell execution could not be performed in this Linux container because no
PowerShell runtime is installed.  The scripts were statically checked for paths,
arguments and failure handling, but their first real Windows execution remains
part of the Codex installation run.

## Smoke-run trace evidence

The smoke run generated:

- 3 accepted path points;
- 2 step attempts, both accepted;
- 3 Newton evaluation records;
- 1 line-search trial record;
- 3 compressed tangent-matrix snapshots.

The self-check result is stored at:

`self_check_output/self_check.json`

## Current boundary

No Case-1 or Case-2 parameter run was used to tune or validate this code.  The
next validation is intentionally the user's stated workflow: Codex submits
parameter JSON files, returns the untouched complete run directories, and the
full iteration records are then audited against the Layer-0 theory.

## Perfect-system trace check

A separate perfect-system smoke run was executed with trace enabled. It completed
as `perfect_bifurcation / postbifurcation_paths_complete` and recorded:

- 5 flat-branch points;
- 2 nontrivial branches, 4 points each;
- 58 Newton iteration records;
- 27 line-search trial records;
- 62 step-attempt records.

This confirms that the trace layer also covers perfect flat-branch solves,
bifurcation refinement, positive/negative branch launches and subsequent
arc-length continuation.

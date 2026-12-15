# UCFT_L0_PATH_SOLVER_V2 quick self-check

Environment self-check performed with package source through `PYTHONPATH=src`.

## Tests

```text
pytest: 1 passed
```

## Quick case runs

The bundled Case-1 and Case-2 configs both run to path summaries without the old symptom of stalling before the first Newton record.  This solver is path-style and does not write Newton records by default because it does not use a production full-variable Newton solve for the primary branch.

## Status

```text
prototype_not_formal_certification
```

The quick runs only prove that the generated package is executable and follows the intended flow structure.  They are not formal capacity certification.

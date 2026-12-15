# Codex parameter-run protocol

Codex should perform one task per submitted parameter file:

1. Copy the submitted JSON into `configs/submitted/<run_name>.json` without
   changing any value.
2. Validate it against `configs/schemas/case.schema.json`.
3. Run:

```powershell
.\run_codex_submission.ps1 `
  -CaseFile configs\submitted\<run_name>.json `
  -RunName <run_name>
```

4. Do not delete, condense or replace any trace file.
5. Return the entire `results/<run_name>` directory.
6. Report only execution facts: exit code, run status, path-point count, rejected
   step count and output hashes. Do not interpret the mechanics and do not tune
   parameters against any historical capacity.

The subsequent mechanical audit uses the complete `iteration_trace` directory,
not a peak-only table.

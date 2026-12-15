# Source index and provenance

Primary frozen evidence used to assemble this package:

1. `semantic_v2/20_theory/20260825_1530__NZSCCM__STEEL_SHELL_COMMON_R06_LOCAL_YIELD_RESULTANT_GATE_V1.md`
   - common R06 event-order rule and first-local-yield resultant gate.
2. `semantic_v2/40_execution/steel_shell/20260825_1622__NZSCCM__STEEL_SHELL_COMMON_R06_SSUHPC_7CASE_BH050_FULL_EXECUTION_R01.md`
   - seven-case branch/Pu table and full BH050 terminal/resultant/local-yield data.
3. `semantic_v2/40_execution/steel_shell/20260825_1550__NZSCCM__STEEL_SHELL_COMMON_R06_Z6_T360_BH032_BLIND_EXECUTION_R01.md` (project evidence previously inspected)
   - BH032 blind R06 root and terminal kinematics.
4. `semantic_v2/40_execution/steel_shell/20260826_1401__NZSCCM__BH032_BH050_LOAD_SHARE_AND_BH075_BH100_BLIND_PREFLIGHT_R01.md`
   - BH032/BH050 load-share diagnostics and corrected BH geometry context.
5. `current/CURRENT_STATE.md`
   - hard architecture: zero formal quadrature/material points, no load-path tracking/history state machine, initial full-composite Airy stiffness.
6. BH050 equal-contract archived execution evidence
   - preferred FE comparator `12.591227 MN` and equal-contract phase-share diagnostics.

## Provenance statuses

- `FROZEN_R06_EXACT`: explicitly preserved numerical result from the frozen R06 execution evidence.
- `FROZEN_R06`: direct frozen operator/branch rule.
- `DERIVED_FAMILY_CONTRACT`: algebraically derived from the common BH geometry contract; not independently re-read from a per-case raw input file in this package build.
- `DIAGNOSTIC_ONLY` / `ARCHIVED_DIAGNOSTIC`: useful comparison quantity, not a new production theory variable.
- `NOT_ARCHIVED_IN_CURRENT_R06_BATCH`: not present in the currently assembled evidence; intentionally left blank.
- `NA_THEORY_ARCHITECTURE`: quantity does not exist in the frozen path-free theory and must never be treated as zero.

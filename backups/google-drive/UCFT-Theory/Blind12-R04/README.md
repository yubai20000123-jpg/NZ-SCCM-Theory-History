# UCFT Blind12 R04: verified terminal-volume subset

This is a partial recovery, not the complete Blind12 archive. It contains H2M8V6/M1’s nine trace/index files recovered from the terminal volume, one matched matrix/material snapshot pair (assembly 2), and four source snapshot files. The matrix index refers to all 159 assemblies; only assembly 2 is included here. Source files are archival and have not been run.

The terminal ZIP volume was reassembled from three verified parts, SHA-256 `19b6fb0b392a56deecf14d41fc5892083d4a559ce05bfea417d08f9019f60f1c`. The central directory lists 38,539 non-directory entries across the split archive. This directory is not a full extraction or proof that all members can be restored.

## SHA-256 of recovered files

- `04ef2ab0924213ca15981e891c967a216f31dac2794598adb810327b23cb6bf2`  `results_full_trace/H2M8V6/M1/STEP_ATTEMPTS.jsonl`
- `150a47b72f7de82683ca313b9ddbd78d4caa5be82139b86389d233ffcb7c922e`  `results_full_trace/H2M8V6/M1/PATH_SUMMARY.json`
- `041e739687fc829b8a60c4a34a283bf18cfde2e2128779dbdfb904b88bae9df1`  `results_full_trace/H2M8V6/M1/INTEGRATION_POINTS_SUMMARY.csv`
- `824721663813352278a42fc88a0d269b182d5f931e4d33a050cc355fd433a502`  `results_full_trace/H2M8V6/M1/LOCAL_SUBPLATE_TRACE.jsonl`
- `264fcde72bbe65645b18d6b2b7a40bd45f8c7ea53553aa8ed8ac82da5aef6ce3`  `results_full_trace/H2M8V6/M1/BRANCH_CONTINUITY_TRACE.jsonl`
- `e3f00a9e55e65e5085688ea86b6e2e7068a0be13eb718e2b946f3b2e47327c92`  `results_full_trace/H2M8V6/M1/ACCEPTED_PATH_POINTS.jsonl`
- `b1345c2d7b48de14d13bd99ce2b75d6d3561033631a89256f16bdd53005310c2`  `results_full_trace/H2M8V6/M1/NEWTON_ITERATIONS.jsonl`
- `7dfb514c1743e3e0b0159a7e0dd2505e61342e4fc8562f9172af81aab9f442df`  `results_full_trace/H2M8V6/M1/THEORY_AND_NUMERICAL_SETTINGS.json`
- `69032cb2be356e47e7921f44c008e14de74f8414725ef9f04b4004f6bd37e4c9`  `results_full_trace/H2M8V6/M1/MATRIX_INDEX.csv`
- `6a7b90ce0ea03b86f64492bfc47e01ac486e35e21737d4848bea98f5c0ba3b20`  `SOURCE_SNAPSHOT_R04/run_formal.py`
- `f15635d3c22111799b1ac554f099988bc3d54480bbba23aa8185ff2ec71e6d02`  `SOURCE_SNAPSHOT_R04/__init__.py`
- `b7c12eeef9965a8d18271df13c42158eb03e05aa21a9753e39eed230bbb9c325`  `SOURCE_SNAPSHOT_R04/model.py`
- `70f728df670eef4bdfeb87d63ae4af900f32a841e1cae1dddb8823819d30f627`  `SOURCE_SNAPSHOT_R04/solver.py`
- `d2b86a5df11be5cd8e2a554b3708a6ad8424f2a3573c6a774e71f5f83c51ced0`  `results_full_trace/H2M8V6/M1/MATERIAL_STATE_SNAPSHOTS/assembly_000002.npz`
- `dbc365153fd81e0eb8733583816308eb35f380003bb4a7a1a81fdce0980d99b2`  `results_full_trace/H2M8V6/M1/MATRIX_SNAPSHOTS/assembly_000002.npz`

Five other reviewed calculation documents are exact duplicates of existing R23-Restored files:

- [00_FULL_THEORY_DERIVATION_R04.md](../R23-Restored/ROOT/00_FULL_THEORY_DERIVATION_R04.md)
- [FULL_CALCULATION_PROCESS_Q9V3L8_R04.md](../R23-Restored/ROOT/FULL_CALCULATION_PROCESS_Q9V3L8_R04.md)
- [UCFT_L0_BLIND12_FULL_CALCULATION_PROCESS_R04_VOLUME_01.md](../R23-Restored/ROOT/UCFT_L0_BLIND12_FULL_CALCULATION_PROCESS_R04_VOLUME_01.md)
- [FULL_CALCULATION_PROCESS_T6N1C9_R04.md](../R23-Restored/ROOT/FULL_CALCULATION_PROCESS_T6N1C9_R04.md)
- [FULL_CALCULATION_PROCESS_W4B8J3_R04.md](../R23-Restored/ROOT/FULL_CALCULATION_PROCESS_W4B8J3_R04.md)


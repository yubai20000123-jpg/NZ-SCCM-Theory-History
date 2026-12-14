# R03 RAW RECORD COMPLETENESS AUDIT R04

## 结论

R03 原始目录与最终 ZIP 完整、SHA 正确，但不含逐 Newton、逐线搜索、逐路径尝试、材料积分点轨迹或矩阵 NPZ，因此按 R04 第3.2条执行确定性原样复算。

| 要求对象 | 存在 | 检查位置 |
|---|---|---|
| STEP_ATTEMPTS.jsonl | False | R03根目录 |
| NEWTON_ITERATIONS.jsonl | False | R03根目录 |
| LINE_SEARCH_TRIALS.jsonl | False | R03根目录 |
| MATERIAL_STATE_TRACE.jsonl | False | R03根目录 |
| LOCAL_SUBPLATE_TRACE.jsonl | False | R03根目录 |
| MATRIX_SNAPSHOTS | False | R03根目录 |

- R03 文件总数：72
- R03 最终 ZIP SHA-256：`d906c88cd17d0f66c3bb197f2e68eb3f61befca2f2732a0698d6c9f2857c7329`
- 既有 ZIP 只含源码、12组最终路径、峰值、收敛摘要与审计报告。
- R03 原目录未被覆盖；R04 使用独立目录。

## R03只读清单

```text
ANONYMOUS_INPUTS.json
BLIND12_CONVERGENCE_PROTOCOL_R03.md
BLIND12_FORMAL_RESULTS_R03.json
BLIND12_FORMAL_RESULTS_R03.md
BLIND12_IMPLEMENTATION_AUDIT_R03.md
BLIND12_JACOBIAN_AUDIT_R03.md
BLIND12_SELF_CHECK_REPORT_R03.md
BLIND12_THEORY_SOURCE_AUDIT_R03.md
CHECKPOINT_STATUS_R03.md
SHA256SUMS_R03.txt
__pycache__/run_audits.cpython-312.pyc
__pycache__/run_formal.cpython-312.pyc
audit_results.json
finalize_reports.py
results/A8S6U1/convergence.json
results/A8S6U1/path.csv
results/A8S6U1/path.json
results/A8S6U1/peak_state.json
results/C3G9P4/convergence.json
results/C3G9P4/path.csv
results/C3G9P4/path.json
results/C3G9P4/peak_state.json
results/E7R5K2/convergence.json
results/E7R5K2/path.csv
results/E7R5K2/path.json
results/E7R5K2/peak_state.json
results/H2M8V6/convergence.json
results/H2M8V6/path.csv
results/H2M8V6/path.json
results/H2M8V6/peak_state.json
results/L9T4Q1/convergence.json
results/L9T4Q1/path.csv
results/L9T4Q1/path.json
results/L9T4Q1/peak_state.json
results/N6X3A8/convergence.json
results/N6X3A8/path.csv
results/N6X3A8/path.json
results/N6X3A8/peak_state.json
results/P7K4M2/convergence.json
results/P7K4M2/path.csv
results/P7K4M2/path.json
results/P7K4M2/peak_state.json
results/Q9V3L8/convergence.json
results/Q9V3L8/path.csv
results/Q9V3L8/path.json
results/Q9V3L8/peak_state.json
results/R2H7X5/convergence.json
results/R2H7X5/path.csv
results/R2H7X5/path.json
results/R2H7X5/peak_state.json
results/T6N1C9/convergence.json
results/T6N1C9/path.csv
results/T6N1C9/path.json
results/T6N1C9/peak_state.json
results/W4B8J3/convergence.json
results/W4B8J3/path.csv
results/W4B8J3/path.json
results/W4B8J3/peak_state.json
results/Y5D2F7/convergence.json
results/Y5D2F7/path.csv
results/Y5D2F7/path.json
results/Y5D2F7/peak_state.json
results/formal_summary.csv
results/formal_summary.json
run_audits.py
run_formal.py
src/ucft_blind12_r03/__init__.py
src/ucft_blind12_r03/__pycache__/__init__.cpython-312.pyc
src/ucft_blind12_r03/__pycache__/model.cpython-312.pyc
src/ucft_blind12_r03/__pycache__/solver.cpython-312.pyc
src/ucft_blind12_r03/model.py
src/ucft_blind12_r03/solver.py
```

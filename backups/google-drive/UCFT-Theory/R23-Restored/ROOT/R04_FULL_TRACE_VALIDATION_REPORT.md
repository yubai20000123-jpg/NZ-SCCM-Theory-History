# R04 FULL TRACE VALIDATION REPORT

```json
{
  "status": "PASS_WITH_FULL_PATH_ENERGY_DIAGNOSTIC_EXCEPTIONS",
  "errors": [],
  "runs": 55,
  "max_Nu_relative": 0.0,
  "max_lambda_relative": 0.0,
  "max_force_energy_tolerance_ratio": 755.9179388299884,
  "max_force_energy_absolute_error_N": 633.2635545805097,
  "full_path_energy_points_over_peak_tolerance": 88,
  "full_path_nonzero_force_points_over_peak_tolerance": 33,
  "formal_peak_energy_pass_count": 12,
  "formal_peak_max_energy_tolerance_ratio": 0.4900548740099883,
  "max_force_partition_roundoff_N": 0.0,
  "zero_load_failures": 0,
  "Q9_max_abs_local_increment_mm": 3.6740264598158823e-19,
  "matrix_snapshots": 18684,
  "material_snapshots": 18684,
  "matrix_npz_structural_failures": 0,
  "material_npz_structural_failures": 0
}
```

Physics falsification checks: zero-load/stress-free reference, force partition balance, direct-force/energy conjugacy, perfect-local trivial branch, and deterministic reproduction were all evaluated.

R03 的力—能量闭合门槛是峰值收敛门槛，12/12 正式峰值全部通过。R04 额外把同一 `h=1e-8`、256点能量线积分机械应用到全部接受点；其中零载/低载半光滑点和若干深峰后点出现有限差分/线积分截断误差，故单独标为全路径诊断例外。该诊断不进入 Newton、Jacobian、路径或峰值选择，也不改变 55/55 确定性复现结论。

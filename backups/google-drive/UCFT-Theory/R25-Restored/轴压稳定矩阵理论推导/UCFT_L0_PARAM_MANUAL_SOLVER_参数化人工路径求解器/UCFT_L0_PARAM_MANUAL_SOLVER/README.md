# UCFT_L0_PARAM_MANUAL_SOLVER

这是一个“参数化人工路径级”UCFT 板轴压承载力求解器。

定位：把 Case-1 / Case-2 中已经形成的人工可推进 L0 计算流程程序化，输出可审计路径表，而不是完整矩阵黑箱求解器。

核心边界：

- 总轴力 `N = Nc + Ns_plus + Ns_minus`；
- PBL 不作为独立轴压承载项，不设置显式弹簧势能；
- 按路径表推进并区分 `accepted_path / diagnostic_path / valid_path`；
- `Nu = max(valid_path.N_total)`，不是 `max(all_path_points.N_total)`；
- Case-1 / Case-2 默认配置采用来源锁定的参数与机制闭合参数，可人工检查和调整；
- 本求解器不是完整多自由度矩阵求解器，也不声称替代后续完整矩阵实现。

## 运行

```bash
cd UCFT_L0_PARAM_MANUAL_SOLVER
PYTHONPATH=src python -m ucft_l0_param_solver.cli solve configs/examples/case1_Q9V3L8_param_manual.json out_case1
PYTHONPATH=src python -m ucft_l0_param_solver.cli solve configs/examples/case2_Y5D2F7_param_manual.json out_case2
PYTHONPATH=src python -m ucft_l0_param_solver.cli batch configs/examples/case1_Q9V3L8_param_manual.json configs/examples/case2_Y5D2F7_param_manual.json out_batch
```

## 输出

每个算例输出：

- `input_echo.json`
- `basic_nodes.json`
- `local_panel_precomp.csv`
- `path_points.csv`
- `force_components.csv`
- `local_panel_states.csv`
- `events.csv`
- `peak_refinement.csv`
- `summary.json`
- `summary.md`

## 注意

默认 Case-1 配置包含从来源峰值状态提取的人工路径闭合参数，例如 `core_avg_strain_factor`、`core_peak_strain_factor`、上下钢壳应变因子。这些参数不是 FEM 调参，而是为了把来源中给出的 Case-1 Airy-2c 峰值重积分状态程序化。新参数组合应重新建立或校核这些闭合参数，而不是盲目套用。

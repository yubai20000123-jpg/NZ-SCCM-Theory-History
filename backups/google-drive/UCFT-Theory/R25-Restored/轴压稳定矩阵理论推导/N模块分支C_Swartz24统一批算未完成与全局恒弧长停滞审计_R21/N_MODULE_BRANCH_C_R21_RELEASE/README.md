# N模块完整分支C数值化 R20

本包关闭R19遗留的“无附加线性MPC的完整多自由度真实材料恒弧长”门禁。

## 范围

- 只执行N模块Nguyen完整分支C；Y模块关闭。
- 未计算任何Swartz试件。
- 材料、第4章离散、第6章残量和Nguyen来源切线均未改动。
- R20仅在`n_branch_c/source_path.py`中增加同一增广方程的量纲缩放、行均衡和有限深度多割线全局化。

## 结论

- `PRE-SWARTZ AUDIT CONTRACT = PASS`
- `READY FOR SWARTZ 24-PANEL CALCULATION = YES`
- `SWARTZ 24 PANELS STARTED = NO`

## 主要入口

- 报告：`N模块分支C_无MPC完整多自由度恒弧长与预Swartz最终门禁_R20.md`
- 状态：`audit/status_R20.json`
- 公式映射：`audit/equation_to_code_registry_R20.csv`
- 路径：`audit/r20_unconstrained_multidof_arc_path.csv`
- 审计摘要：`audit/r20_unconstrained_multidof_arc_audit.json`
- R19→R20差异：`audit/source_path_R19_to_R20.diff`
- 完整测试汇总：`audit/pytest_R20_summary.txt`

下一唯一任务是冻结R20并统一计算全部24块Swartz板；禁止单板预跑和逐板调参。

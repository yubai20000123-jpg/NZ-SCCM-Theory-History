# NZ-SCCM-BU v0.2 C0—C5执行包

本包包含：

- 双通道锁定合同；
- 弹性Navier退化试算；
- Case 21 `A=0`完美基态降级屈曲试算；
- 完整 `3×3` 模态切线矩阵；
- 面积积分和轴向步长收敛结果；
- 自动测试、执行日志、结果表和生产清单。

执行：

```bash
PYTHONPATH=src pytest -q tests
PYTHONPATH=src python scripts/run_c0_c5.py
```

结果身份：

```text
Pcr_NZ_REDUCED_A0
PASS_AS_REDUCED_DIAGNOSTIC_TRIAL_ONLY
```

本包不包含有限幅值极限承载力求解。

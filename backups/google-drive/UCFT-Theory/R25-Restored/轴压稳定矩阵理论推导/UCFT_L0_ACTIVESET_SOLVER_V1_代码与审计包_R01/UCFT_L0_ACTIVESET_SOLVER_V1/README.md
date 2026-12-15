# UCFT L0 Active-Set Solver V1

本工程是按“完整母系统 + 每块局部子板独立 S0/S1/S2 内部状态”重建的层0参考求解器。

它明确不采用：

- 按 Case 名称选择求解器；
- 求解前把整板分类为 S0、S1 或 S2；
- 同侧统一局部幅值；
- 连续 Galerkin 残量替换 S0/S1/S2；
- 删除局部自由度或矩阵块；
- 把旧求解器的承载力作为代码内目标值。

## 唯一正式入口

```bash
python -m pip install -e .
ucft-l0-mechanism configs/examples/smoke_case.json output/smoke
```

工程中不存在旧连续残量求解器入口。`ucft_l0_foundation` 只包含几何、基函数、运动学、积分和材料基础设施，不包含残量或路径求解器。

## 理论身份

未知向量始终保留：

```text
[q_u, q_v, eta, A_plus(each subplate), A_minus(each subplate)]
```

每块局部子板都使用同一套内部状态规则：

```text
S0: R_A = A
S1: R_A = eps_bar_kin - eps_Yun(A,A0)
S2: R_A = A - Au
```

状态是每块子板随加载演化的内部变量，不是三个总体求解路径。

## 当前审计状态

- 代码结构与锁定完整层0母系统：大部分一致；
- 旧连续残量替换：已移除；
- Case 预分类：已移除；
- 零载无应力与完整动态自由度：测试通过；
- Case-1/Case-2局部分支元数据：测试通过；
- 历史单算承载力精确回归：尚未完成；
- 因此本包是“机制保留型参考候选求解器”，不是已签发的最终生产求解器。

详见：

- `docs/THEORY_EXECUTION_CONTRACT.md`
- `docs/THEORY_CONSISTENCY_AUDIT.md`
- `docs/LEGACY_REGRESSION_AND_CERTIFICATION.md`

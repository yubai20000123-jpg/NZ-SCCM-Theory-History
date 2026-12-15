# NZ-SCCM-BU ACQI v0.1 D10：建立、平衡一致重放修正与门禁报告

## 1. 结论

ACQI（Adaptive Continuum Quadrature Integration）核心已经建立并通过基础程序测试。其身份是连续Ritz位移场上的自适应复合积分器，不是位移有限元；结构未知量仍只有一个幅值 `A`。

本轮同时发现并修正了一个关键实现问题：积分网格细分后，不能固定沿用粗网格已经接受的幅值路径来重放材料历史。正确做法是，在新积分网格上从零开始重新求解每一个既有荷载级的平衡幅值，并沿重新平衡后的路径重建全部材料历史。

经修正后：

- Case 1越过HM27S原 `factor=0.267168` 失败点，达到0.300；
- Case 9越过HM27S原 `factor=0.217051` 失败点，达到0.300；
- Case 21完成至0.500的平衡一致ACQI路径；
- Case 23完成至0.650的平衡一致ACQI路径；
- Case 21、23的完整峰值门禁由于平衡一致全路径重放计算量显著增加，单次超过15 min停机门限，已主动停止，未形成峰值裁决。

因此：

```text
ACQI_CORE_ESTABLISHED                    = PASS
ACQI_EQUILIBRIUM_CONSISTENT_REPLAY       = PASS / IMPLEMENTED
CASE01_EARLY_FAILURE_GATE                = PASS
CASE09_EARLY_FAILURE_GATE                = PASS
CASE21_FULL_PEAK_GATE                    = PENDING
CASE23_OLD_FAILURE_AND_PEAK_GATE         = PENDING
ACQI_24_PANEL_PRODUCTION_AUTHORIZATION   = NOT AUTHORIZED
```

## 2. ACQI连续—离散结构

一个完整控制半波内，连续运动学为

\[
\boldsymbol\varepsilon(x,y,z;\delta,A)
=\mathbf D(x,y,z)\delta+\mathbf B(x,y,z)A
+\frac12\mathbf C(x,y,z)A^2.
\]

连续域平衡为

\[
Q_A=\int_\Omega
\boldsymbol\sigma(\boldsymbol\varepsilon,\mathbf H)^T
(\mathbf B+\mathbf CA)\,dV+Q_A^s=0.
\]

ACQI在有限划分 \(\mathcal T_h\) 上计算

\[
Q_A^h=\sum_{c\in\mathcal T_h}\sum_g
W_{cg}\boldsymbol\sigma_{cg}^{T}(\mathbf B_{cg}+\mathbf C_{cg}A)+Q_A^s,
\]

\[
K_{AA}^h=\sum_{c,g}W_{cg}
\left[(\mathbf B+\mathbf CA)^T\mathbf C_t(\mathbf B+\mathbf CA)
+\boldsymbol\sigma^T\mathbf C\right]_{cg}+K_{AA}^s.
\]

网格细分只增加材料积分分辨率，不增加结构位移自由度。

## 3. 已实现的ACQI机制

1. 初始面内4×4复合积分子域；
2. 每子域2×2 Gauss积分；
3. 厚度第0级采用3点Gauss；
4. 面内确定性四叉树细分；
5. 必要时切换为2个厚度子域×2点Gauss；
6. 状态、来源分支、应力跨度、割线模量跨度和事件邻近度驱动细分；
7. 来源切线Newton负责光滑区求解；
8. 非光滑事件快速停止，优先触发空间细分；
9. 符号跳跃但残量未达到0.5 N的点不作为平衡根；
10. 局部多根连续延续保留为审计策略，未替换正式来源材料策略。

## 4. 关键修正：平衡一致历史重放

### 4.1 原原型的问题

原型在网格细分后，对新积分点沿粗网格已接受的 `(delta,A)` 序列直接评价并提交历史。该做法虽没有插值历史，但仍不严格，因为积分规则改变后：

\[
Q_A^{h_{new}}(\delta,A_{old})\ne0
\]

一般成立。粗网格幅值 `A_old` 不是新网格的平衡幅值。强制沿旧幅值路径提交历史，会把错误的应变路径写入新积分点。

### 4.2 修正后的规则

每次面内或厚度细分后：

1. 清空新网格材料历史；
2. 从零荷载开始；
3. 对每一个既有荷载级 \(\delta_n\)，重新求解

\[
Q_A^{h_{new}}(\delta_n,A_n^{new})=0;
\]

4. 仅在满足 \(|Q_A|\le0.5\,\mathrm N\) 后提交历史；
5. 用新的平衡幅值序列替换旧幅值序列；
6. 若新网格无法重建既有平衡路径，则拒绝本次细分并恢复原网格，不允许静默继续。

这一步使ACQI成为真正的“积分网格—平衡路径—材料历史”一致算法。

## 5. 修正后门禁结果

| Case | 门禁目标 | 最后factor | 最后荷载/kN | A/mm | Q/N | KAA/(N/mm) | 网格 | 裁决 |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 越过0.267168并到0.300 | 0.300 | 352.930 | 4.02457 | -0.22779 | 1243.46 | 64 cells / 1024 points | PASS |
| 9 | 越过0.217051并到0.300 | 0.300 | 304.885 | 2.29012 | -0.07817 | 1728.30 | 64 cells / 768 points | PASS |
| 21 | 中间回归到0.500 | 0.500 | 323.064 | 12.52521 | 0.48704 | 1204.98 | 64 cells / 768 points | PARTIAL PASS |
| 23 | 中间回归到0.650 | 0.650 | 355.521 | 13.42220 | -0.16163 | 1327.35 | 64 cells / 768 points | PARTIAL PASS |

Case 21和Case 23完整峰值运行在平衡一致重放下均持续高CPU计算超过15 min，按项目停机纪律终止。没有把中间状态当成峰值，也没有沿用修正前的不一致重放结果。

## 6. 修正前结果的身份

下列结果来自“固定旧幅值路径重放”的早期原型，只保留为实现错误审计，不得用于ACQI最终门禁：

- Case 21在factor约1.074停止；
- Case 23在factor约1.358停止；
- 进一步面内细分后Case 21反而更早停止。

这种非单调表现正是发现平衡一致重放问题的重要证据。相关JSON已标记为 `PRE_EQ_REPLAY_SUPERSEDED`。

## 7. 为什么连续化仍可手算，但不能预先压缩成一张固定矩阵

连续化后“无法手算”的说法不准确。任一有限ACQI层级都可以逐点、逐项、逐步手算：

\[
K_{AA}^{h,(k)}\Delta A^{(k)}=-Q_A^{h,(k)}.
\]

真正失去的是：

- 永久固定的积分点数；
- 永久固定的矩阵维数；
- 与加载历史无关的常系数；
- 一次写出即可覆盖全路径的闭式表达。

阻碍来自隐式局部本构根、空间历史场、未知移动状态边界、主方向旋转、状态前沿拓扑变化以及界面迁移切线项，而不是积分和极限理论失效。

## 8. 当前裁决

ACQI算法骨架和早期失效修复能力已经成立；但完整峰值生产计算还需要：

1. 增量检查点，避免每次细分从零重复计算全部路径造成超时；
2. 平衡一致重放缓存，但缓存只能复用确定性局部材料计算，不能复制历史；
3. 网格层级间路径误差估计；
4. Case 21完整峰值及网格/厚度收敛；
5. Case 23越过1.423604并得到峰后点。

在这些门禁完成前，不授权24板ACQI生产重算。

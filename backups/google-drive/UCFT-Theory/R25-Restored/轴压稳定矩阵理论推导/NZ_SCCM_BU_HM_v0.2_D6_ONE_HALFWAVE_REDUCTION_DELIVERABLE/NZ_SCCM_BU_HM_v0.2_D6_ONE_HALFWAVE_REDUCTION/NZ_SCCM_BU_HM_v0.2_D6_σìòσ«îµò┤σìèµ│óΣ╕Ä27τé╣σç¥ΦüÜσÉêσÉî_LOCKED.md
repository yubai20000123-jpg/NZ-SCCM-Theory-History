# NZ-SCCM-BU-HM v0.2 D6：单完整半波与对称凝聚手算矩阵合同（LOCKED）

## 1. 版本关系

- D4 `13×13×5` 数值基准继续冻结，不修改。
- D5 HM45 `5×5×3` 手算矩阵继续保留。
- D6只处理：一个完整代表半波、半波内部对称凝聚和进一步降点审计。
- 不扩展结构自由度；活动未知量仍只有 `A=A_2`。

## 2. 后续统一半波规则

后续相关算例默认执行：

1. 先依据经典临界条件、来源切线特征值或候选半波比较，确定可能控制的半波长度 `l_cr`；
2. 只计算该模态中的一个完整代表半波；
3. 重复、等价半波不得再次建立独立材料点；仅允许通过积分归一化恢复整板总能量、残量和刚度；
4. 该规则不是“所有整板一律取m=1”，而是把选定控制模态的一个半波作为局部计算域；
5. 若材料、边界、缺陷、配筋或加载破坏半波重复对称性，必须停止套用并报告。

## 3. Case 21冻结运动学

\[
w=w_0+A\Phi_2,\qquad w_0=\frac{b}{200}\Phi_2,
\]

\[
\Phi_2=\sin\frac{\pi x}{b}\sin\frac{2\pi y}{a}.
\]

代表半波：

\[
0\le y\le a/2.
\]

轴向位移控制下：

\[
Q_A(\delta,A)=0,\qquad K_{AA}\Delta A=-Q_A.
\]

## 4. D6候选与门禁

- HM27S：保留物理 `5×5×3` Gauss阶次，但利用 `x=b/2` 与 `y=a/4` 镜像，将独立混凝土历史从45降为27。
- 18点和12点候选允许改变实际Gauss阶次，但必须同时通过：
  - 路径连续；
  - 峰值括定；
  - 至少3个峰后点；
  - 相对D4峰值误差不超过5%；
  - 加载步缩减不产生不同分支结果。

## 5. 冻结结论

```text
D6_ONE_COMPLETE_HALFWAVE_RULE       = LOCKED
D6_HM27S_ADAPTIVE_REPEATABILITY     = PASS
D6_HM27S_PEAK_EQUIVALENCE_TO_HM45  = PASS
D6_HM18A                            = FAIL_PATH
D6_HM18B                            = FAIL_STEP_SENSITIVITY
D6_HM12                             = FAIL_PATH
D6_HM18C                            = FAIL_PATH
D6_HM18D                            = FAIL_ACCURACY
D6_HM24A                            = FAIL_PATH
D6_HM24B                            = FAIL_PATH
D6_MINIMUM_AUTHORIZED_HAND_MATRIX   = HM27S
```

HM27S冻结峰值：

\[
P_u^{HM27S}=411.428783\ \mathrm{kN}.
\]

结果身份：

`CASE21_B200_M2_ONE_HALFWAVE_HM27S_HAND_MATRIX_DIAGNOSTIC_PU`

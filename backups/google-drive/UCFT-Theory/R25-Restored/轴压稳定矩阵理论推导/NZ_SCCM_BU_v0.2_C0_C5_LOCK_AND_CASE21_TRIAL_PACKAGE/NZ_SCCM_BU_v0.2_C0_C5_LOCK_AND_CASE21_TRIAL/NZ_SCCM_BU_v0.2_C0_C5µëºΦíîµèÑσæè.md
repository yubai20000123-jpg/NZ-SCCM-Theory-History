# NZ-SCCM-BU v0.2：C0—C5合同锁定与Case 21降级屈曲试算报告

## 1. 本轮执行结论

本轮已完成：

```text
C0  NZ-SCCM-BU v0.2双通道合同锁定
C1  旧DRS生产规则废止登记
C2  弹性Navier退化试算
C3  Case 21非线性A=0基态屈曲试算
C4  完整矩阵、积分与步长审计
C5  门禁裁决
```

本轮没有执行：

- 有限幅值 `A` 根扫描；
- 正、负支路连接；
- 极限承载力路径；
- 24块板批量计算；
- 任何试验反标定。

最终状态：

```text
BUCKLING_REDUCED_TRIAL = PASS_AS_REDUCED_DIAGNOSTIC_TRIAL_ONLY
NGUYEN_CH4_SOURCE_EQUIVALENCE = NOT_CLAIMED
ULTIMATE_CHANNEL = NOT_AUTHORIZED
```

---

## 2. C0：新合同已锁定

新合同文件：

`NZ_SCCM_BU_v0.2_屈曲荷载_极限承载力分离双通道合同_LOCKED.md`

核心边界为：

\[
\text{通道B：}\quad
\mathbf A=\mathbf0
\rightarrow
\mathbf K_{\mathrm{bif}}
\rightarrow
P_{\mathrm{cr}},\boldsymbol\phi_{\mathrm{cr}},
\]

\[
\text{通道U：}\quad
\mathbf A\ne\mathbf0
\rightarrow
\mathbf Q_A=\mathbf0
\rightarrow
P_u.
\]

`A=0`不再因为“是零根”而被永久接受。其物理身份由：

\[
\lambda_{\min}(\mathbf K_{\mathrm{bif}})
\]

决定。首次过零后，平凡基态只保留为不稳定代数支路，不再用于极限承载力。

---

## 3. C1：旧DRS生产主线废止

下列旧结果已正式降级为错误机理诊断资料：

```text
D4全域A根扫描
D4C非零根模态筛选
D4D/D4E正负支路
约19 mm孤立幅值根
基于这些支路的荷载—挠度和承载力比较
```

保留的内容为：

- Nguyen恢复材料状态与来源切线；
- U、TC、TT、CC、TCX积分点状态；
- 材料刚度和当前应力几何刚度的积分结构；
- trial/commit历史原则；
- Swartz冻结输入。

---

## 4. C2：弹性Navier退化试算

### 4.1 试算目的

先以常弹性、四边简支Navier模态验证：

\[
\mathbf K_{\mathrm{bif}}
=\mathbf K_{\mathrm{mat}}+\mathbf K_{\mathrm{geo}}
\]

的模态积分、符号、正交性和积分收敛性。

解析对角项为：

\[
K_{mm}^{\mathrm{bend}}
=
D\frac{ab}{4}
\left[
\left(\frac{\pi}{b}\right)^2
+
\left(\frac{m\pi}{a}\right)^2
\right]^2,
\]

\[
K_{mm}^{\mathrm{geo}}
=-\frac{ab}{4}
\left[
N_x\left(\frac{\pi}{b}\right)^2
+N_y\left(\frac{m\pi}{a}\right)^2
\right].
\]

### 4.2 全板面积积分收敛

| 全板Gauss阶次 | 总矩阵相对误差 | 最大异模态项/(N/mm) | 裁决 |
|---:|---:|---:|---|
| 3×3 | 4.355×10⁻¹ | 5.804×10² | FAIL |
| 5×5 | 1.579×10⁻¹ | 1.603×10¹ | FAIL |
| 7×7 | 5.682×10⁻³ | 8.149×10⁻² | 未冻结 |
| 9×9 | 5.217×10⁻⁵ | 1.236×10⁻⁴ | 接近收敛 |
| 11×11 | 1.793×10⁻⁷ | 7.497×10⁻⁸ | PASS |
| 13×13 | 2.839×10⁻¹⁰ | 2.210×10⁻¹¹ | PASS/FROZEN |
| 15×15 | 2.368×10⁻¹³ | 9.082×10⁻¹⁴ | 参考极限 |

因此冻结：

```text
REDUCED_FULL_DOMAIN_AREA_QUADRATURE = 13×13
```

### 4.3 一个重要纠错

此前T0使用的是“整块板全域3×3积分”，这与Nguyen第4章“每个有限元单元内3×3积分”不是同一件事。

整板3×3积分对 `m=1,2,3` 全局三角模态不足，会产生：

- 高阶模态积分误差；
- `m=1`与`m=3`伪耦合；
- 错误特征值；
- 甚至错误的刚度正负号。

因此此前Case 21在 `delta/eps_c0=0.25`、整板3×3积分下得到的负刚度不能继续使用。采用13×13后，该加载点三个特征值均仍为正。

---

## 5. C3：Case 21降级屈曲试算

## 5.1 输入与试算身份

Case 21冻结输入：

| 参数 | 数值 |
|---|---:|
| 板宽 `b` | 1220 mm |
| 板长 `a` | 2440 mm |
| 板厚 `t` | 19.3 mm |
| 分析抗压强度 | 21.23 MPa |
| 初始模量 | 20321 MPa |
| 峰值压应变 `eps_c0` | 0.00209 |
| 钢筋率 | 0.75%/方向 |
| 钢筋层 | 中面1层 |
| 试验屈曲荷载 | 336.286 kN |
| Nguyen FE屈曲荷载 | 298 kN |

本轮基态采用：

\[
u=0,\qquad v=-\delta y,\qquad w_0=0,\qquad\mathbf A=\mathbf0.
\]

因此结果身份只能是：

```text
Pcr_NZ_REDUCED_A0
```

不能标记为Nguyen第4章精确复现。

## 5.2 临界状态

首次最小特征值过零发生于：

\[
\frac{\delta_{cr}}{\varepsilon_{c0}}
=0.2830153775,
\]

\[
\delta_{cr}=5.91502139\times10^{-4},
\]

\[
\Delta_{cr}=\delta_{cr}a
=1.443265\ \mathrm{mm}.
\]

降级屈曲荷载为：

\[
\boxed{P_{cr,NZ}^{reduced}=231.515\ \mathrm{kN}}
\]

临界模态特征向量为：

\[
\boldsymbol\phi_{cr}
\approx
\begin{bmatrix}0&-1&0\end{bmatrix}^{T},
\]

即：

\[
\boxed{m_{cr}=2}.
\]

临界点三个特征值为：

\[
\lambda_1\approx8.17\times10^{-8}\ \mathrm{N/mm},
\]

\[
\lambda_2=124.358\ \mathrm{N/mm},
\qquad
\lambda_3=145.704\ \mathrm{N/mm}.
\]

因此不是三个模态同时失稳，而是第二模态首先单独失去刚度。

## 5.3 临界矩阵

\[
\mathbf K_{\mathrm{bif}}
\approx
\begin{bmatrix}
145.7042 & 0 & 0\\
0 & 8.17\times10^{-8} & 0\\
0 & 0 & 124.3579
\end{bmatrix}
\ \mathrm{N/mm}.
\]

最大异模态项约为：

\[
1.76\times10^{-11}\ \mathrm{N/mm},
\]

矩阵对称误差为零至机器精度。

## 5.4 刚度分解

临界点各模态对角项：

| 模态 | 混凝土材料刚度 | 混凝土几何刚度 | 钢筋材料刚度 | 钢筋几何刚度 | 总刚度 | 单位 |
|---:|---:|---:|---:|---:|---:|---|
| m=1 | +560.535 | −393.705 | 0 | −21.126 | +145.704 | N/mm |
| m=2 | +1117.175 | −1032.672 | 0 | −84.503 | ≈0 | N/mm |
| m=3 | +2412.107 | −2097.616 | 0 | −190.133 | +124.358 | N/mm |

这清楚表明临界条件是：

\[
K_{22}^{c,mat}
+
K_{22}^{c,geo}
+
K_{22}^{s,geo}
=0.
\]

中面单层钢筋的弯曲材料项为零，是因为其层位置 `z=0`；钢筋仍通过当前压应力产生负几何刚度。

## 5.5 临界材料状态

临界点混凝土状态仍为：

```text
U
```

基态应力为：

\[
\sigma_x=-1.89745\ \mathrm{MPa},
\qquad
\sigma_y=-8.94520\ \mathrm{MPa},
\qquad
\tau_{xy}=0.
\]

因此本次降级试算的首次失稳发生在外部状态标签仍为U时，尚未进入TC、TT、CC或TCX空间共存阶段。

---

## 6. C4：数值审计

### 6.1 积分阶次敏感性

| 全板阶次 | `delta_cr/eps_c0` | `Pcr`/kN | 临界模态 |
|---:|---:|---:|---|
| 5×5 | 0.2797553 | 230.661 | m=2 |
| 7×7 | 0.2829987 | 231.511 | m=2 |
| 9×9 | 0.28301535 | 231.51487 | m=2 |
| 11×11 | 0.28301538 | 231.51488 | m=2 |
| 13×13 | 0.28301538 | 231.51488 | m=2 |
| 15×15 | 0.28301538 | 231.51488 | m=2 |

13×13与15×15的屈曲荷载在当前输出精度下完全一致。

### 6.2 轴向步长敏感性

| 粗步长 `Delta(delta/eps_c0)` | `Pcr`/kN |
|---:|---:|
| 0.0050 | 231.51488037 |
| 0.0025 | 231.51488037 |
| 0.0010 | 231.51488036 |
| 0.0005 | 231.51488036 |

屈曲事件由最小特征值二分定位，不依赖有限幅值根扫描。

### 6.3 对照值

| 对照 | 荷载/kN | 当前误差 |
|---|---:|---:|
| 当前降级试算 | 231.515 | — |
| Nguyen FE | 298.000 | −22.31% |
| 试验 | 336.286 | −31.16% |

该误差不用于调参。本轮只记录，不据此修改材料、积分、边界或模态。

---

## 7. C5：门禁裁决

```text
B0_ELASTIC_NAVIER_DEGRADATION       = PASS
B0_FULL_DOMAIN_QUADRATURE           = PASS / 13×13 FROZEN
B1_MATRIX_SYMMETRY                  = PASS
B1_MODAL_ORTHOGONALITY              = PASS
B1_EIGENVALUE_CROSSING              = PASS
B1_CRITICAL_MODE                    = PASS / m=2
B1_NO_QA_ROOT_SCAN                  = PASS
B1_NO_EXPERIMENTAL_TUNING           = PASS
B1_LOCAL_SOURCE_TANGENT_AVAILABLE   = PASS_AS_IMPLEMENTED
B1_SOURCE_TANGENT_EXACT_DERIVATIVE  = NOT_PASSED_FROM_T0
B1_NGUYEN_CH4_SOURCE_EQUIVALENCE    = NOT_CLAIMED
ULTIMATE_CHANNEL                    = NOT_AUTHORIZED
OVERALL                             = PASS_AS_REDUCED_DIAGNOSTIC_TRIAL_ONLY
```

---

## 8. 本轮发现的新增关键问题

### 8.1 此前3×3全板积分结论被推翻

此前T0在Case 21、`delta/eps_c0=0.25`处报告：

\[
K_{AA}^{m=2}<0.
\]

本轮证明该结论主要受全板3×3积分误差影响。采用收敛积分后，该点仍有：

\[
K_{22}>0.
\]

真正过零发生在：

\[
\delta/\varepsilon_{c0}=0.2830154.
\]

### 8.2 当前降级基态仍非Nguyen第4章完整基态

当前基态固定：

\[
u=0.
\]

因此产生：

\[
\sigma_x<0.
\]

Nguyen第4章则保留Q4面内自由度及相应边界条件，能够形成非均匀面内平衡和泊松变形。当前231.515 kN与Nguyen FE/试验的差异不能只归因于材料，也可能来自：

- 面内自由度被关闭；
- 当前均匀基态与Nguyen第4章面内应力场不同；
- 当前恢复材料切线尚未通过完整导数一致性门禁；
- 降级Navier模态空间与Hermite有限元空间不同。

所以本轮结果不能升级为正式屈曲预测值。

---

## 9. 当前生产状态

```text
C0_CONTRACT_LOCK                       = COMPLETE
C1_OLD_DRS_RETIREMENT                  = COMPLETE
C2_ELASTIC_FIXTURE                     = COMPLETE
C3_CASE21_REDUCED_BUCKLING_TRIAL       = COMPLETE
C4_MATRIX_AND_CONVERGENCE_AUDIT        = COMPLETE
C5_GATE_DECISION                       = COMPLETE

READY_FOR_SWARTZ24_REDUCED_PRODUCTION  = NO
READY_FOR_NGUYEN_CH4_SOURCE_PRODUCTION = NO
READY_FOR_ULTIMATE_CHANNEL             = NO
```

本轮完成的是**降级屈曲通道的可计算性验证和单板诊断试算**，不是24块板生产计算。

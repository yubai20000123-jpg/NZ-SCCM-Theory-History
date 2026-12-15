# NZ-SCCM-BU v0.2：屈曲荷载—极限承载力分离双通道合同（LOCKED）

## 0. 合同身份与生效范围

本合同取代 `NZ-SCCM-DRS v0.1` 中“对有限幅值全域扫描、把全部 `Q_A=0` 根统一送入支路筛选”的生产规则。

本合同锁定两个互不混用的计算通道：

- **通道 B（Buckling）**：只计算屈曲荷载与临界模态；
- **通道 U（Ultimate）**：只计算有限面外变形路径与极限承载力。

本轮仅授权通道 B 的降级试算。通道 U 继续关闭。

正式状态：

```text
CONTRACT = NZ-SCCM-BU v0.2 LOCKED
BUCKLING_CHANNEL_REDUCED_TRIAL = AUTHORIZED
BUCKLING_CHANNEL_NGUYEN_CH4_EXACT = TARGET_NOT_YET_CLAIMED
ULTIMATE_CHANNEL = NOT_AUTHORIZED
```

---

## 1. 最高原则：屈曲荷载与极限承载力严格分离

### 1.1 屈曲荷载

屈曲荷载研究的是基态对无穷小面外扰动的稳定性。对完美板基态：

\[
\mathbf A=\begin{bmatrix}A_1&A_2&A_3\end{bmatrix}^{T}=\mathbf 0.
\]

此时不求有限幅值，不扫描 `Q_A=0` 的非零根。只建立基态切线稳定矩阵：

\[
\mathbf K_{\mathrm{bif}}
=\mathbf K_{\mathrm{mat}}
+\mathbf K_{\mathrm{geo}}
+\mathbf K_{\mathrm{steel}}.
\]

临界条件为：

\[
\lambda_{\min}\!\left(\mathbf K_{\mathrm{bif}}\right)=0.
\]

输出：

\[
P_{\mathrm{cr}},\qquad
\boldsymbol\phi_{\mathrm{cr}},\qquad
m_{\mathrm{cr}}.
\]

### 1.2 极限承载力

极限承载力研究的是有限面外变形路径：

\[
\mathbf A\neq\mathbf 0,
\qquad
\mathbf Q_A(\delta,\mathbf A)=\mathbf 0.
\]

沿可达、连续、稳定的有限幅值路径求：

\[
P_u=\max_{\Gamma}P.
\]

通道 U 不得以通道 B 的屈曲荷载代替；通道 B 也不得以有限幅值路径中的最高反力代替屈曲荷载。

---

## 2. `A=0` 的锁定处理

### 2.1 屈曲前

当

\[
\lambda_{\min}(\mathbf K_{\mathrm{bif}})>0,
\]

`A=0` 是稳定基态，允许继续推进轴向加载。

### 2.2 临界点

当

\[
\lambda_{\min}(\mathbf K_{\mathrm{bif}})=0,
\]

登记屈曲荷载与临界模态。

### 2.3 临界后

当

\[
\lambda_{\min}(\mathbf K_{\mathrm{bif}})<0,
\]

`A=0` 即使仍满足代数平衡，也只登记为：

```text
UNSTABLE_TRIVIAL_BRANCH
```

不得继续进入极限承载力路径。

因此，“截断 `A=0`”的准确含义是：

> 切线首次过零之后，停止把平凡基态作为稳定承载路径；不是从方程中删除零根，也不是在零荷载时强制 `A≠0`。

---

## 3. 局部材料状态与全板切线积分

U、TC、TT、CC、TCX 是材料点状态，不是五种互斥的整板状态。

对每个材料点：

\[
(\boldsymbol\varepsilon_g,\mathbf H_{n,g})
\longrightarrow
(S_g,\boldsymbol\sigma_g,\mathbf C_g^t,\mathbf H_{\mathrm{trial},g}),
\]

其中

\[
S_g\in\{U,TC,TT,CC,TCX\}.
\]

不同状态允许在板面和厚度方向同时共存。每个点返回自己的当前应力与来源切线，再统一积分形成板切线。

不允许：

- 预先把整块板分类为 U 板、TC 板等；
- 为五种状态分别建立互斥的整板路径；
- 用经验平均模量替代积分点切线；
- 跨状态边界进行人为平滑。

---

## 4. 通道 B 的矩阵定义

### 4.1 候选模态

采用四边简支 Navier 候选模态：

\[
\Phi_m(x,y)=
\sin\frac{\pi x}{b}
\sin\frac{m\pi y}{a},
\qquad m=1,2,3.
\]

必须建立完整的 `3×3` 模态矩阵，不得预先只计算对角项。

### 4.2 基态运动学

本轮降级试算的基态冻结为：

\[
u=0,\qquad v=-\delta y,\qquad \mathbf A=\mathbf0,\qquad w_0=0.
\]

故基态应变为：

\[
\boldsymbol\varepsilon^0=
\begin{bmatrix}0&-\delta&0\end{bmatrix}^{T}.
\]

这只是当前降级试算基态，不声明与 Nguyen 第4章 Q4 面内自由度完全等价。

### 4.3 一阶模态应变

在 `A=0` 完美基态：

\[
\boldsymbol\varepsilon_{,A_m}
=z\begin{bmatrix}
-\Phi_{m,xx}\\
-\Phi_{m,yy}\\
-2\Phi_{m,xy}
\end{bmatrix}.
\]

### 4.4 二阶膜应变

\[
\boldsymbol\varepsilon_{,A_mA_n}
=
\begin{bmatrix}
\Phi_{m,x}\Phi_{n,x}\\
\Phi_{m,y}\Phi_{n,y}\\
\Phi_{m,x}\Phi_{n,y}+\Phi_{n,x}\Phi_{m,y}
\end{bmatrix}.
\]

### 4.5 材料切线矩阵

\[
K^{\mathrm{mat}}_{mn}
=
\int_V
\boldsymbol\varepsilon_{,A_m}^{T}
\mathbf C^t
\boldsymbol\varepsilon_{,A_n}\,dV.
\]

### 4.6 当前应力几何矩阵

\[
K^{\mathrm{geo}}_{mn}
=
\int_V
\boldsymbol\sigma^{T}
\boldsymbol\varepsilon_{,A_mA_n}\,dV.
\]

### 4.7 钢筋贡献

离散或等效钢筋按其方向、层位置、当前应力与当前切线分别组装：

\[
\mathbf K^{s}
=
\mathbf K^{s,\mathrm{mat}}
+
\mathbf K^{s,\mathrm{geo}}.
\]

### 4.8 总矩阵

\[
\boxed{
\mathbf K_{\mathrm{bif}}
=
\mathbf K^{c,\mathrm{mat}}
+
\mathbf K^{c,\mathrm{geo}}
+
\mathbf K^{s,\mathrm{mat}}
+
\mathbf K^{s,\mathrm{geo}}
}
\]

采用对称矩阵特征值求解。原始矩阵的非对称误差必须单独输出，不得先对称化后隐藏。

---

## 5. Nguyen 第4章来源通道与降级通道的身份边界

### 5.1 Nguyen 第4章来源通道

来源目标包括：

- Q4 面内单元；
- 四节点16自由度 Hermite 面外单元；
- 离散钢筋梁；
- 单元级 3×3 面积积分；
- `K+S` 总切线矩阵；
- 奇异点与临界模态。

其结果标签应为：

```text
Pcr_NGUYEN_CH4_SOURCE
```

### 5.2 本轮降级通道

本轮采用：

- 冻结均匀基态 `u=0, v=-delta*y`；
- Nguyen 恢复材料应力与来源切线；
- 全板 Navier 模态 `m=1,2,3`；
- 全域模态积分；
- `3×3` 模态切线矩阵。

其结果标签必须为：

```text
Pcr_NZ_REDUCED_A0
```

不得标记为 Nguyen 第4章精确复现。

---

## 6. 积分规则锁定

Nguyen 第4章的“3×3”是**单元级面积积分**。当前降级模型的模态函数覆盖整个板域，不能把整块板只用 3×3 点积分并声称与来源等价。

本轮弹性 Navier 退化试算表明：

- 全板 3×3 积分存在显著模态积分误差与伪耦合；
- 13×13 与解析结果及15×15结果收敛一致。

因此本合同冻结：

```text
REDUCED_FULL_DOMAIN_AREA_QUADRATURE = 13 × 13 Gauss
THICKNESS_INTEGRATION_AT_UNIFORM_A0_BASE = analytic t^3/12 + layer summation
```

该规则仅适用于当前降级全板模态投影，不修改 Nguyen 第4章单元级 3×3 积分。

---

## 7. 屈曲事件定位

轴向控制量为：

\[
\delta=\Delta/a.
\]

沿单调压缩基态推进，记录：

\[
\lambda_1(\delta)\le\lambda_2(\delta)\le\lambda_3(\delta).
\]

首次出现：

\[
\lambda_1(\delta_L)>0,
\qquad
\lambda_1(\delta_R)\le0
\]

后，只对轴向控制量二分：

\[
\lambda_1(\delta_{\mathrm{cr}})=0.
\]

禁止：

- 对有限幅值 `A` 扫描；
- 用 `Q_A=0` 根出现顺序判定屈曲；
- 根据试验已知模态预先选择 `m`；
- 根据试验荷载调整材料、积分阶次或步长。

---

## 8. 材料极限优先事件

基态推进中若材料可承载极限先于切线过零，必须登记：

```text
MATERIAL_LIMIT_PRECEDES_BUCKLING
NO_PREFAILURE_BUCKLING
```

不得强行继续寻找更高的屈曲荷载。

---

## 9. 本轮试算门禁

### B0：弹性 Navier 退化

必须通过：

- 解析弯曲刚度；
- 解析几何刚度；
- 矩阵对称性；
- 异模态正交性；
- 面积积分收敛性。

### B1：Case 21 非线性降级屈曲试算

必须输出：

- 全部轴向基态路径；
- 当前混凝土状态；
- 当前应力与材料切线；
- `Kmat`、`Kgeo`、`Ksteel_mat`、`Ksteel_geo`；
- 完整 `3×3 Kbif`；
- 三个特征值和特征向量；
- 首次特征值过零；
- 积分阶次与步长敏感性；
- 与试验和 Nguyen FE 值的逐板对照，但不得调参。

### B2：结果身份

本轮即使内部门禁通过，仍只能标记：

```text
PASS_AS_REDUCED_DIAGNOSTIC_TRIAL_ONLY
```

直到 Nguyen 第4章来源通道或等价面内平衡链闭合后，才可升级为生产屈曲计算。

---

## 10. 旧规则废止登记

以下规则停止作为生产依据：

- D4 全域幅值根扫描；
- D4C 由非零根首次出现筛选模态；
- D4D/D4E 正负支路连接；
- 约19 mm孤立幅值根；
- 由上述路径得到的荷载—挠度与极限承载力比较。

旧结果仅保留为错误机理审计资料。

以下成果继续继承：

- U、TC、TT、CC、TCX局部状态返回；
- 局部应力与来源切线；
- 材料刚度与当前应力几何刚度分解；
- 分层/面积积分框架；
- trial/commit/rollback原则；
- 输入冻结与逐板可审计输出。

---

## 11. 修改纪律

本合同冻结后：

1. 不得在同一版本内重新把 `Pcr` 与 `Pu` 合并；
2. 不得恢复以 `Q_A=0` 全根扫描作为屈曲判据；
3. 不得把降级结果冒充 Nguyen 第4章来源结果；
4. 不得以试验误差为理由逐板调参；
5. 任何修改必须提升版本号，并列出变更原因、方程变化和结果影响。

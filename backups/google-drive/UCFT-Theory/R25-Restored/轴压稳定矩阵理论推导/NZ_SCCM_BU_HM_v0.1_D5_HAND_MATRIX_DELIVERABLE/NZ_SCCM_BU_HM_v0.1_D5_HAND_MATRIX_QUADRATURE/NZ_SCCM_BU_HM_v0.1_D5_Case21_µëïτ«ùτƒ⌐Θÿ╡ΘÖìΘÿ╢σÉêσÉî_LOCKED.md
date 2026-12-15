# NZ-SCCM-BU-HM v0.1 D5：Case 21 单模态手算矩阵降阶合同（LOCKED）

## 1. 继承边界

本合同继承并不修改 `NZ-SCCM-BU v0.3 D4`：

- 试件：Case 21；
- 初始缺陷：\(w_0=(b/200)\Phi_2\)，\(A_0=6.1\,\mathrm{mm}\)；
- 活动模态：仅 \(m=2\)；
- 面内运动学：\(u=0,\ v=-\delta y\)；
- 材料：Nguyen来源一致U/TC/TT/CC/TCX混凝土与双线性钢筋；
- 平衡：\(Q_A(\delta,A)=0\)；
- 切线：\(K_{AA}=\partial Q_A/\partial A\)；
- 路径：上一接受状态初值、trial/commit、切线Newton与线搜索；
- 峰值：\(P_u=\max P(\delta)\)，且必须具有至少三个峰后平衡点。

D4的 `13×13×5` 结果 \(417.848\,\mathrm{kN}\)继续冻结为数值基准，不被手算矩阵替换。

## 2. 本轮唯一变更

仅降低数值积分规模，不增加或删除结构广义自由度，不修改材料、本构、状态、缺陷、求解准则或试验参数。

## 3. 候选与门禁

初始候选：18点与36点混凝土手算矩阵。精度门禁为：

\[
\frac{|P_u^{HM}-P_u^{D4}|}{P_u^{D4}}\le 5\%.
\]

审计确认：18点与36点只相差是否显式展开对称半波，积分阶次相同，故二者理论上应给出相同结果；36点不是高于18点的精度层级。

若18/36点失败，则允许在不改变理论边界的前提下提高积分阶次，寻找满足5%门禁的最小独立材料点矩阵。

## 4. 最终冻结的HM45积分

Case 21采用对称约化：

- 宽度方向：5点Gauss，左右对称合并为3个独立代表点；
- 纵向：只显式计算第一半波，采用5点Gauss，第二半波由严格对称映射计入双倍权重；
- 厚度：3点Gauss；
- 独立混凝土点数：\(3\times5\times3=45\)；
- 独立钢筋方向点数：\(3\times5\times2=30\)。

该对称约化仅对当前Case 21、单层中心配筋、同形 \(b/200\Phi_2\) 缺陷与活动模态有效；不得未经重新证明用于其他试件、双层偏置配筋或不同缺陷/模态。

## 5. 固定矩阵

每个混凝土点 \(g\) 的应变写为：

\[
\boldsymbol\varepsilon_g=\mathbf D_g\delta+\mathbf B_g A+\frac12\mathbf C_gA^2,
\]

\[
\boldsymbol\varepsilon_{g,A}=\mathbf B_g+\mathbf C_gA,
\qquad
\boldsymbol\varepsilon_{g,AA}=\mathbf C_g.
\]

将45点叠加后：

\[
\boldsymbol{\mathcal E}=\mathbf D\delta+\mathbf BA+\frac12\mathbf CA^2,
\]

其中 \(\boldsymbol{\mathcal E}\in\mathbb R^{135}\)，\(\mathbf D,\mathbf B,\mathbf C\in\mathbb R^{135\times1}\)。

权重矩阵 \(\mathbf W\in\mathbb R^{135\times135}\) 为块对角矩阵。材料切线矩阵族：

\[
\boldsymbol{\mathcal C}_t=\operatorname{diag}(\mathbf C_{t,1},\ldots,\mathbf C_{t,45}).
\]

\(\mathbf D,\mathbf B,\mathbf C,\mathbf W\)固定；\(\boldsymbol{\mathcal S}\)与\(\boldsymbol{\mathcal C}_t\)随材料历史更新。

## 6. 单步计算规则

在给定 \(\delta_n\) 下：

1. 以上一步 \(A_{n-1}\)作为初值；
2. 计算45个混凝土点与30个钢筋方向点的应变；
3. 按Nguyen材料规则逐点更新应力、状态和切线；
4. 组装 \(Q_A\) 与 \(K_{AA}\)；
5. 计算 \(\Delta A=-Q_A/K_{AA}\)并迭代；
6. 满足 \(|Q_A|\le0.5\,\mathrm N\)后提交历史；
7. 计算轴力 \(P_n\)；
8. 顺序推进直至峰值被括定并具有至少三个峰后点。

## 7. 结果身份

通过门禁后，仅允许使用：

`CASE21_B200_M2_HM45_HAND_MATRIX_DIAGNOSTIC_PU`

不得标记为Nguyen第6章完整解、Swartz 24板生产解或通用手算公式。

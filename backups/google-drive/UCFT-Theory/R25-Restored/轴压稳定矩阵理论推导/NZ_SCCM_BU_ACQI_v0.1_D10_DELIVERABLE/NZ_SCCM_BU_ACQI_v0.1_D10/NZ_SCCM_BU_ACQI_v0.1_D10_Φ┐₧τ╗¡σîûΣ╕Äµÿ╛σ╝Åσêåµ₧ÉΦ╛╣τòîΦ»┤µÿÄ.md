# ACQI连续化与显式分析边界说明

## 1. 连续数学对象已经存在

单完整半波内，Ritz运动学是显式连续函数：

\[
\boldsymbol\varepsilon(x,y,z;\delta,A)
=\mathbf D(x,y,z)\delta+\mathbf B(x,y,z)A
+\frac12\mathbf C(x,y,z)A^2.
\]

连续域平衡为：

\[
Q_A(\delta,A;\mathbf H)=
\int_\Omega \boldsymbol\sigma
\bigl(\boldsymbol\varepsilon,\mathbf H\bigr)^T
\boldsymbol\varepsilon_{,A}\,dV+Q_A^s=0.
\]

所以“连续化”并不存在理论障碍。困难是把该积分化成有限项闭式公式。

## 2. 闭式显式分析受阻的具体环节

### 2.1 应力不是应变的单一显式函数

U状态内部的TC和CC关系需要分别求解一维或二维隐式局部方程。因而即使应变场显式，
`stress(x,y,z)`仍包含点对点局部求根。

### 2.2 材料是历史依赖场

\[
\mathbf H=\mathbf H(x,y,z;\lambda)
\]

包含开裂应变、峰值应力/应变、压碎起点、割线模量和钢筋最大历史应变。当前应力不仅取决于当前 `(delta,A)`，还取决于从零加载到当前的完整路径。

### 2.3 状态积分域本身未知

\[
\Omega=\Omega_U\cup\Omega_{TC}\cup\Omega_{TT}\cup\Omega_{CC}\cup\Omega_{TCX}
\]

各区域边界由隐式事件方程确定，并随加载移动、产生、合并或消失。这是自由边界问题，不是已知上下限的普通定积分。

### 2.4 主方向旋转造成不可分离耦合

主应变和主应力方向由二维张量特征分解得到；其角度随 `x,y,z,delta,A,H`变化。一般不能把积分分离为三个独立的一维积分。

### 2.5 状态前沿导数需要界面迁移项

对平衡积分求导时除区域内部切线外，还有移动界面的贡献：

\[
\frac{dQ_A}{dA}=
\sum_r\int_{\Omega_r}\frac{\partial q_r}{\partial A}\,dV
+\sum_{\Gamma_{rs}}\int_{\Gamma_{rs}}
\llbracket q\rrbracket v_{n,A}\,dS.
\]

固定Gauss点切线没有显式解析第二项；ACQI通过使积分子域趋小来恢复其连续极限。

## 3. 为什么“积分是离散—连续转化”仍不等于有限手算

Riemann和Gauss理论说明离散和连续之间存在极限关系，但没有保证：

1. 任意非线性、隐式、历史依赖积分都有初等原函数；
2. 移动状态边界可用少数固定参数表达；
3. 在有限个手算点上即可达到指定误差；
4. 极限过程可以被一张固定常数矩阵替代。

因此必须区分：

- **数学连续性**：本问题可以严格写成连续域积分；
- **算法透明性**：ACQI每一步、每个子域和每个历史变量均可审计；
- **纸笔可执行性**：完整峰值路径需要大量局部求根、事件定位和历史更新，通常不现实；
- **闭式显式解**：在当前Nguyen二维历史本构下尚未获得。

## 4. 仍可发展的半解析路线

并非永远不能进一步显式化。可建立“状态前沿追踪半解析积分”：

1. 对固定 `(x,y)`，利用板应变关于厚度 `z`近似仿射的特点，求各状态界面深度 `z_r(x,y;lambda)`；
2. 在每个状态层内对厚度积分解析或高精度一维积分；
3. 只在面内追踪状态前沿；
4. 对弹性、理想双线性或无历史简化材料，可进一步得到闭式分段公式；
5. 对Nguyen完整二维历史材料，界面深度仍需局部隐式求根，因而属于半解析而非完全闭式。

该路线可以显著减少积分点，但不能在未删减材料机制的条件下保证形成一张永久固定的手算矩阵。

## 5. 一个最直接的对照：弹性板为什么能显式，Nguyen板为什么不能

若材料始终线弹性，且 `C_e`为空间常矩阵，则：

\[
\boldsymbol\sigma=\mathbf C_e\boldsymbol\varepsilon.
\]

代入单幅值运动学后：

\[
Q_A(\delta,A)=
\int_\Omega
(\mathbf B+\mathbf C A)^T\mathbf C_e
\left(\mathbf D\delta+\mathbf BA+\frac12\mathbf CA^2\right)dV.
\]

所有空间积分都可预先化为常系数，因此：

\[
Q_A=c_0\delta+c_1A+c_2\delta A+c_3A^2+c_4A^3.
\]

此时确实可以形成固定矩阵/常系数多项式，并用纸笔逐步求解。

Nguyen完整材料中，常矩阵 `C_e`被以下对象替代：

\[
\boldsymbol\sigma=
\mathcal M\left(\boldsymbol\varepsilon,
\mathbf H, S,\text{local root}\right),
\]

其中 `H`和状态 `S`在空间和加载路径上变化，局部根也可能多值。因此上述常系数 `c_i`不再是常数，而成为未知的历史场积分。阻碍显式分析的不是正弦函数或积分符号，而是本构映射的隐式、分段、历史和自由边界结构。

## 6. 极限承载力还包含“极限与最大值能否交换”的问题

对第 `l`级积分网格，得到路径 `P_l(delta)`。连续域目标是：

\[
P_u=\max_\delta P(\delta),\qquad
P(\delta)=\lim_{l\to\infty}P_l(\delta).
\]

不能只凭逐点收敛就自动写成：

\[
P_u=\lim_{l\to\infty}\max_\delta P_l(\delta).
\]

要交换“网格极限”和“路径最大值”，还需要峰值邻域的统一收敛或等价稳定性条件。因此ACQI必须同时检查完整路径、峰值位置和峰后点，而不能只在一个给定加载点比较积分值。这也是连续极限比单步手算更困难的另一原因。

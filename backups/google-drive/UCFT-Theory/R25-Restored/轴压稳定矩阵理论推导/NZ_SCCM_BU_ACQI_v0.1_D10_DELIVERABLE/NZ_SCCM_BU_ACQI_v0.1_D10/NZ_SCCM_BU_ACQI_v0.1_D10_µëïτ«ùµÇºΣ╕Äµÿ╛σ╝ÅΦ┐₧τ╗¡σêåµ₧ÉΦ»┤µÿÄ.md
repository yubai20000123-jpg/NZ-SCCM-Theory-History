# NZ-SCCM-BU ACQI v0.1 D10：手算性与显式连续分析说明

## 1. 结论先行

连续化之后并非“不能手算”。应区分三件不同的事：

1. **连续数学表达**：可以严格建立；
2. **任一有限精度层级的逐项手算**：原则上可以；
3. **预先压缩成一张固定矩阵并得到全路径闭式解**：在保留Nguyen完整二维历史材料关系时尚不能实现。

ACQI属于第二类：每个细分层级都是有限、透明、可逐项核算的矩阵求和；随着状态前沿移动，积分子域和材料历史点会变化，所以它不是一张永久不变的固定矩阵。

## 2. 连续问题

一个完整控制半波内，结构未知量仍只有幅值 $A$：

\[
\boldsymbol\varepsilon(x,y,z;\delta,A)
=\mathbf D(x,y,z)\delta+\mathbf B(x,y,z)A
+\frac12\mathbf C(x,y,z)A^2.
\]

连续域反力为

\[
Q_A(\delta,A;\mathbf H)
=\int_\Omega
\boldsymbol\sigma(\boldsymbol\varepsilon,\mathbf H)^T
(\mathbf B+\mathbf CA)\,dV+Q_A^s.
\]

轴力为

\[
P(\delta,A;\mathbf H)
=-\frac1\ell\int_\Omega\sigma_y\,dV+P_s.
\]

这些式子已经是连续模型，不依赖有限元节点或单元位移自由度。

## 3. ACQI有限层级仍可手算

对任一有限复合积分划分 $\mathcal T_h$，有

\[
Q_A^h=\sum_{c\in\mathcal T_h}\sum_{g=1}^{n_g}
W_{cg}\,\boldsymbol\sigma_{cg}^{T}
(\mathbf B_{cg}+\mathbf C_{cg}A)+Q_A^s,
\]

\[
K_{AA}^h=\sum_{c,g}W_{cg}
\left[
(\mathbf B+\mathbf CA)^T\mathbf C_t(\mathbf B+\mathbf CA)
+\boldsymbol\sigma^T\mathbf C
\right]_{cg}+K_{AA}^s.
\]

然后仍按

\[
K_{AA}^h\Delta A=-Q_A^h
\]

修正幅值。每个和式、每个材料点、每次历史提交均可列成表格逐项计算。因此“连续化不能手算”是不准确的；准确说法是：**可以按给定误差容限进行有限手算，但计算表的行数会随前沿自适应变化。**

## 4. 极限的数学意义并不保证有限闭式表达

积分理论给出

\[
Q_A=\lim_{h\to0}Q_A^h,
\qquad
P=\lim_{h\to0}P^h,
\]

但这只说明离散序列趋于连续对象，并不说明存在某个固定有限 $h$ 使结果严格等于极限，也不保证积分具有初等闭式原函数。

在工程手算中，可用相邻层级差控制误差：

\[
\eta_Q^{(l)}=|Q_A^{(l+1)}-Q_A^{(l)}|,
\qquad
\eta_P^{(l)}=|P^{(l+1)}-P^{(l)}|.
\]

满足容限后停止。这是有限、可审计的“按精度手算”，但不是无限精度闭式解。

## 5. 真正阻碍固定显式矩阵的对象

### 5.1 本构映射含隐式局部根

U状态内部的TC、CC响应需要求解局部非线性方程。即使应变场显式，

\[
\boldsymbol\sigma(x,y,z)
\]

也不是一个预先给定的单值初等函数。

### 5.2 历史变量是连续空间场

\[
\mathbf H=\mathbf H(x,y,z;\lambda)
\]

包含开裂、压碎、峰值、割线模量和钢筋历史。当前状态不能只由当前 $(\delta,A)$ 得到，而依赖从零加载到当前的完整路径。

### 5.3 状态区域是未知移动自由边界

可写成

\[
\boldsymbol\sigma
=\sum_r\chi_{\Omega_r(\lambda)}
\boldsymbol\sigma_r,
\qquad
r\in\{U,TC,TT,CC,TCX\}.
\]

但指示函数 $\chi_{\Omega_r}$ 本身未知。状态界面会产生、移动、合并、消失，积分上下限不是事先已知的常数。

### 5.4 一致导数含界面迁移项

\[
\frac{dQ_A}{dA}
=\sum_r\int_{\Omega_r}\frac{\partial q_r}{\partial A}\,dV
+\sum_{\Gamma_{rs}}\int_{\Gamma_{rs}}
\llbracket q\rrbracket v_{n,A}\,dS.
\]

固定材料切线只直接给出第一项。第二项取决于未知状态前沿的位置和移动速度。

### 5.5 精确前沿本身是函数未知量

若不使用积分点，而直接追踪界面，就必须求

\[
z=z_r(x,y;\lambda)
\]

或更一般的三维界面函数。它们不是几个标量，而是连续函数，即无限维未知量。若把它们表示为有限级数

\[
z_r(x,y;\lambda)\approx\sum_{j=1}^{N_f}\alpha_{rj}(\lambda)\psi_j(x,y),
\]

就重新引入了有限维离散或Ritz近似。因此“完全连续且只有一张有限固定矩阵”一般不能同时满足。

## 6. 线弹性为何可以完全显式

若

\[
\boldsymbol\sigma=\mathbf C_e\boldsymbol\varepsilon
\]

且 $\mathbf C_e$ 为常矩阵，则所有空间积分均可预先完成，得到

\[
Q_A=c_0\delta+c_1A+c_2\delta A+c_3A^2+c_4A^3,
\]

其中 $c_i$ 为常数。此时能够形成固定手算矩阵或常系数多项式。

Nguyen完整材料把常矩阵替换为

\[
\mathcal M(\boldsymbol\varepsilon,\mathbf H,S,\text{local root}),
\]

导致所谓“系数”本身成为未知的历史场积分。

## 7. 可继续发展的半解析显式路线

可以建立状态前沿追踪半解析法：

1. 保持一个完整控制半波和单一幅值 $A$；
2. 利用应变关于厚度 $z$ 的仿射结构；
3. 对固定 $(x,y)$ 求各状态界面深度 $z_r(x,y;\lambda)$；
4. 在各状态厚度区间内解析或高精度一维积分；
5. 面内只追踪状态前沿和少量前沿参数；
6. 与ACQI交叉校验。

对无历史弹塑性或简单双线性材料，该路线可能形成分段闭式公式。对Nguyen完整二维历史材料，界面位置仍由隐式历史方程决定，因此更准确的身份是“半解析前沿法”，不是完全闭式解。

## 8. ACQI的正式定位

- ACQI不是有限元位移离散；
- ACQI是连续Ritz位移场上的自适应积分；
- 任一有限层级可按矩阵和表格手算；
- 连续极限通过层级收敛定义；
- 当前不能压缩成永久固定矩阵的根本原因，是隐式历史本构与未知移动状态界面，而不是积分理论失效。

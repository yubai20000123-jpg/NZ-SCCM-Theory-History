# N模块Nguyen完整分支C数值化报告 R09

## 1. 本轮范围

本轮只完成Nguyen第6章式（6.27）—（6.36）的**分层混凝土矩形单元残量与结构切线**。N–Y体系中的Y模块关闭；分支A和分支P未作为生产路径；Swartz算例未启动。

Nguyen将完整分层虚功写成式（6.36），并明确该方程同时包含材料非线性和几何效应，需要Newton、修正Newton或恒弧长技术。R09直接离散这一虚功链，不采用第6.3.2节近似切线模量方程。

## 2. 原文公式到程序对象

### 2.1 未知向量

单元统一自由度为

\[
\mathbf q_e=
[\underbrace{u_1,v_1,\ldots,u_4,v_4}_{8},
\underbrace{w_1,w_{,x1},w_{,y1},w_{,xy1},\ldots}_{16}]^T.
\]

初始缺陷由固定的\(\mathbf q_{0e}\)表示，不属于Newton未知量。

### 2.2 层应变和截面返回

由Nguyen式（6.3）计算中面应变\(\boldsymbol\varepsilon^0\)，新增曲率为

\[
\boldsymbol\kappa=-
\begin{bmatrix}w_{,xx}&w_{,xy}\\w_{,xy}&w_{,yy}\end{bmatrix},
\qquad
\boldsymbol\varepsilon(z)=\boldsymbol\varepsilon^0+z\boldsymbol\kappa.
\]

分层材料返回经厚度积分形成

\[
\mathbf N,\quad\mathbf M,\quad\mathbf A,\quad\mathbf B,\quad\mathbf D.
\]

R09纠正了R08层积分中的一个一致性问题：若一层覆盖全部厚度，原中点应力积分会漏掉层内线性弯曲应力。现在按照Nguyen“层内应力线性变化”的假定加入当前切线产生的层内应力梯度，使线弹性单层严格恢复\(\mathbf M=\mathbf C\boldsymbol\kappa h^3/12\)。

### 2.3 统一残量

\[
\mathbf R_m^e=\int_{A_e}\mathbf B_m^T\mathbf N\,dA-\lambda\mathbf f_m^e,
\]

\[
\mathbf R_w^e=\int_{A_e}(\mathbf B_g^T\mathbf N+\mathbf B_\kappa^T\mathbf M)\,dA-\lambda\mathbf f_w^e.
\]

程序对象：`n_branch_c.residual.BranchCConcreteRectangle.evaluate`。

### 2.4 四个结构切线块

程序显式装配

\[
\mathbf K_e=
\begin{bmatrix}\mathbf K_{mm}&\mathbf K_{mw}\\\mathbf K_{wm}&\mathbf K_{ww}\end{bmatrix}.
\]

其中\(\mathbf K_{ww}\)同时含\(\mathbf A,\mathbf B,\mathbf D\)材料项和当前膜力的二阶几何项；初始缺陷通过\(w_0+w_m\)的一阶变分进入\(\mathbf B_g\)。

## 3. 闭合测试

自动测试结果：

```text
pytest      30 passed
compileall  PASS
```

关键数值审计：

```text
零荷载有缺陷参考构形残量                 0
线弹性完整几何切线方向导数相对误差       1.495e-13
```

这证明运动学、分层合力、四个结构块和几何刚度的离散闭合。

## 4. Nguyen来源切线的准确身份

对Nguyen非线性混凝土返回进行“完整重算映射”的中心差分时，得到：

```text
材料点：来源切线/完整重算导数相对差       1.4178e-2
单元：来源切线/完整重算导数相对差         6.5847e-3
```

这不是另一个材料模型缺失。Nguyen式（3.25）明确在一阶变分中把膨胀系数视为常数，式（3.30）又在主坐标变换的一阶变分中冻结变换矩阵。因此论文给出的是**来源算法切线**，不是每次重新求主方向和等效单轴迭代后的严格数学导数。

R09的裁决是：

- 生产路径保留Nguyen来源切线，后续按原文允许的Newton或修正Newton求解；
- 中心差分只作为审计，不替换材料关系、不替换残量、不形成第二条分支C；
- 不把该来源特征误报为“完整一致Jacobian已通过非线性方向导数”。

## 5. 当前门禁

\[
\boxed{\text{R09分层混凝土单元残量：PASS}}
\]

\[
\boxed{\text{R09线弹性/几何结构切线：PASS}}
\]

\[
\boxed{\text{非线性材料严格方向导数：SOURCE-DEFINED APPROXIMATE TANGENT}}
\]

尚未完成全局网格装配、离散钢筋贡献、边界条件、Newton/修正Newton、恒弧长和峰值路径，因此Swartz 24块板仍未获计算授权。

## 6. 下一阶段唯一任务

R10只执行：

1. 全局网格与自由度装配；
2. Nguyen第4章离散钢筋梁在完整分支C运动学下的残量和切线；
3. 施加四边简支及面内加载边界；
4. 使用Nguyen来源切线完成Newton/修正Newton的低荷载和材料非线性回归。

不计算Swartz，不引入Y模块，不退回分支A。

# N–Y系统：N模块Nguyen完整分支C全局装配、离散钢筋与Newton数值化 R10

## 0. 范围裁决

本轮只继续：

\[
\boxed{\mathrm N\text{模块Nguyen完整分支C}}
\]

严格保持：

- Nguyen第3章材料；
- Nguyen第4章Q4面内离散、16自由度Hermite板单元与二节点离散钢筋；
- Nguyen第6章分层全耦合运动学和式（6.36）；
- Y模块关闭；
- 分支P、A只作为后续退化校核；
- 未启动Swartz 24块板计算；
- 未实现恒弧长，因此尚未授权路径峰值与试验承载力计算。

本轮完成的是R09单元残量之后的唯一下一步：

\[
\boxed{
\text{全局装配}
+\text{Nguyen离散钢筋完整分支C贡献}
+\text{边界消元}
+\text{Newton/修正Newton低荷载路径}
}
\]

---

## 1. 原文公式→程序变量→代码函数→测试

### 1.1 Nguyen第4章式（4.21）—（4.28）：二节点钢筋梁插值

原文采用三次多项式：

\[
w(s)=a_1+a_2s+a_3s^2+a_4s^3,
\]

节点自由度为：

\[
\mathbf q_s=[w_1,w_{,s1},w_2,w_{,s2}]^T.
\]

程序映射：

- 变量：`q0_beam`、局部新增面外自由度 `[w1,slope1,w2,slope2]`；
- 函数：`reinforcement.hermite_beam_operators()`；
- 测试：端点位移与斜率Kronecker性质。

### 1.2 第4章式（4.30）—（4.38）与第6章式（6.3）：离散钢筋完整分支C应变

Nguyen第4章规定钢筋位于距中面 \(h_r\) 处，并由板曲率获得钢筋弯曲应变；第6章给出含初始缺陷的完整层应变。二者在同一来源体系内合并后，沿全局 \(x\) 方向的离散钢筋轴向应变为：

\[
\varepsilon_s
=u_{,x}+w_{0,x}w_{,x}+\frac12w_{,x}^2-h_rw_{,xx},
\]

沿 \(y\) 方向则将 \(u,x\) 替换为 \(v,y\)。

其一阶变分为：

\[
\delta\varepsilon_s
=\mathbf B_a\delta\mathbf q_a
+\left[(w_{0,s}+w_{,s})\mathbf B_1-h_r\mathbf B_2\right]
\delta\mathbf q_{s,w}.
\]

钢筋内力残量：

\[
\mathbf R_s^e=\int_l A_s\sigma_s\mathbf B_s^T\,ds.
\]

一致结构切线：

\[
\mathbf K_s^e
=\int_l A_s
\left(E_{t,s}\mathbf B_s^T\mathbf B_s
+\sigma_s\mathbf G_s\right)ds.
\]

在平直小扰动极限，它严格退化到Nguyen式（4.36）的 \(A_sh_r^2E_T\) 梁弯曲矩阵与式（4.37）的初应力稳定矩阵。

程序映射：

- 类：`BranchCReinforcementBeam`；
- 材料：`BilinearSteel`；
- 事务状态：`ReinforcementCommittedState`；
- 测试：完整残量方向导数、式（4.36）—（4.37）闭式矩阵恢复、trial不污染committed。

闭式矩阵相对误差：

\[
7.5364\times10^{-17}.
\]

### 1.3 第4章式（4.39）与第6章式（6.36）：全局装配

每个全局节点保持六个自由度：

\[
[u,v,w,w_{,x},w_{,y},w_{,xy}].
\]

这只是全局编号；单元内部仍分别调用：

- Q4的 \([u,v]\)；
- Nguyen Hermite16的 \([w,w_x,w_y,w_{xy}]\)。

混凝土局部24自由度顺序：

\[
\mathbf q_c^e=[\mathbf q_{uv}^e,\mathbf q_w^e]^T.
\]

钢筋局部6自由度顺序：

\[
\mathbf q_s^e=[a_1,a_2,w_1,w_{,s1},w_2,w_{,s2}]^T.
\]

全局残量和切线：

\[
\mathbf R
=\sum_e\mathbf A_e^T\mathbf R_c^e
+\sum_r\mathbf A_r^T\mathbf R_s^r
-\lambda\mathbf f_{ref},
\]

\[
\mathbf K
=\sum_e\mathbf A_e^T\mathbf K_c^e\mathbf A_e
+\sum_r\mathbf A_r^T\mathbf K_s^r\mathbf A_r.
\]

程序映射：

- `StructuredRectangleMesh`：节点、单元与自由度编号；
- `BranchCGlobalModel.evaluate()`：混凝土、钢筋和外荷载统一装配；
- `GlobalCommittedState`：全部混凝土层点与钢筋点提交状态。

含初始缺陷、混凝土层与双向离散钢筋的全局线弹性方向导数相对误差：

\[
9.2808\times10^{-15}.
\]

### 1.4 Nguyen第5章Swartz离散身份核验（未计算试件）

对于 \(8\times4\) 混凝土矩形网格：

\[
N_c=8\times4=32,
\]

沿 \(x\) 方向钢筋段：

\[
8(4+1)=40,
\]

沿 \(y\) 方向钢筋段：

\[
(8+1)4=36,
\]

总计：

\[
40+36=76.
\]

程序自动恢复了Nguyen第5章所述32个混凝土单元和76个钢筋梁单元。这里只核验离散身份，没有输入24块试件参数或输出承载力。

---

## 2. 边界条件数值化

`DirichletBoundary`完成常值本质边界的自由度消元：

\[
\mathcal F=\{1,\ldots,n_{dof}\}\setminus\mathcal C,
\]

Newton修正只解：

\[
\mathbf K_{FF}\Delta\mathbf q_F=-\mathbf R_F.
\]

反力保留为完整残量在约束自由度上的分量。低荷载审计中：

- 参考外力总和：\(-100\ \mathrm N\)；
- 固定边反力总和：\(+99.99999999999976\ \mathrm N\)；
- 平衡绝对误差：\(2.416\times10^{-13}\ \mathrm N\)。

---

## 3. Nguyen来源切线Newton与修正Newton

### 3.1 固定荷载步

`solve_fixed_load()`求解：

\[
\mathbf R(\mathbf q,\lambda_k;\boldsymbol\alpha_n)=\mathbf0.
\]

每次Newton和线搜索均从同一个已提交材料状态 \(\boldsymbol\alpha_n\) 重新试算。仅当整个荷载步收敛后，才采用本次 `trial_state` 作为下一步 `committed_state`。

实现了：

- 标准Newton：每次迭代更新Nguyen来源切线；
- 修正Newton：路径步内冻结第一次切线；
- 残量范数回溯线搜索；
- 奇异切线、线搜索失败和最大迭代次数的显式退出。

### 3.2 单调增量路径

`solve_load_steps()`按严格递增的 \(\lambda_k\) 执行：

\[
(\mathbf q_k,\boldsymbol\alpha_k)
\rightarrow
(\mathbf q_{k+1},\boldsymbol\alpha_{k+1}).
\]

该函数只完成荷载控制的Newton路径，是恒弧长之前的基础设施，不被用于越过极限点。

### 3.3 生产Nguyen混凝土低荷载审计

采用Nguyen混凝土插件、五个厚度层、初始缺陷和十个单调荷载步：

- 标准Newton：10/10步收敛；
- 修正Newton：10/10步收敛；
- 标准Newton最终自由残量：\(1.2892\times10^{-11}\)；
- 修正Newton最终自由残量：\(2.3874\times10^{-10}\)；
- 两者解向量相对差：\(6.0672\times10^{-19}\)。

该审计处于未开裂U状态，只证明全局装配、状态提交和来源切线Newton道路贯通；不构成开裂、压碎、极限点或Swartz试验验证。

---

## 4. 自动测试

\[
\boxed{41\ \text{passed}}
\]

\[
\boxed{\text{compileall PASS}}
\]

新增测试覆盖：

1. Nguyen钢筋三次插值；
2. 钢筋完整分支C残量方向导数；
3. 式（4.36）—（4.37）闭式恢复；
4. 钢筋trial/commit隔离；
5. 全局混凝土单元装配置换；
6. 全局混凝土—钢筋方向导数；
7. 32混凝土/76钢筋离散身份；
8. 本质边界消元；
9. 标准Newton；
10. 修正Newton；
11. Nguyen生产材料十步单调低荷载路径；
12. 外力—反力平衡。

---

## 5. R10门禁

\[
\boxed{\text{R10全局装配：PASS}}
\]

\[
\boxed{\text{R10离散钢筋完整分支C贡献：PASS}}
\]

\[
\boxed{\text{R10边界消元与反力恢复：PASS}}
\]

\[
\boxed{\text{R10来源切线Newton/修正Newton低荷载：PASS}}
\]

仍未完成：

- 恒弧长增广方程；
- 极限点、峰值和峰后确认；
- 分支P退化；
- 分支A退化；
- 完整路径残量/Jacobian在开裂、压碎和钢筋屈服状态下的全局审计；
- Swartz 24块板计算。

因此：

\[
\boxed{\text{Swartz正式计算授权：否}}
\]

下一阶段唯一任务：

\[
\boxed{
\text{R11：恒弧长增广系统}
+\text{路径步接受/拒绝}
+\text{极限点和峰值审计}
}
\]

在R11完成后，才进入P/A退化与完整求解器授权；不得提前计算24块板。

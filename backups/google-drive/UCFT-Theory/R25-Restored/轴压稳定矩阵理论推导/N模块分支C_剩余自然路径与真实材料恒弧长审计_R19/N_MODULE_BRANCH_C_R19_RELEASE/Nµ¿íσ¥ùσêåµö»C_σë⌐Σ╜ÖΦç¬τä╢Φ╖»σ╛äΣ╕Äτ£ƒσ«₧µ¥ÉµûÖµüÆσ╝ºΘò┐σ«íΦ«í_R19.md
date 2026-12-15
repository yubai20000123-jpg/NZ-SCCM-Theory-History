# N模块Nguyen完整分支C：剩余自然路径与真实材料恒弧长嵌套审计（R19）

## 1. 本阶段边界声明

本阶段仅执行N–Y系统中的N模块Nguyen完整分支C数值化审计：

\[
\mathrm{N\!{-}Y}=\mathrm N_{\text{Nguyen整体板理论}}+\mathrm Y_{\text{Yun局部钢壳响应}}.
\]

本轮Y模块关闭；没有建立、运行或保留任何Swartz单块板、代表板或部分板结果。分支P和分支A只通过既有回归测试继续承担退化校核，不进入生产路径。Nguyen第3章材料、第4章离散和第6章式（6.36）完整分层残量没有修改。

R19对R18的生产核心代码进行逐文件SHA-256核验。以下文件均与R18逐字节一致：

- `materials.py`；
- `layers.py`；
- `residual.py`；
- `global_model.py`；
- `solver.py`；
- `arc_length.py`；
- `source_path.py`；
- `degenerations.py`。

因此，本阶段新增内容只有审计夹具、自动测试和审计记录，不含新本构、新状态、新运动学或新控制方程。

## 2. 原文公式—程序变量—代码函数

### 2.1 自然状态转换的完整全局嵌套

Nguyen第3章的来源材料状态更新通过第6章分层积分进入：

\[
\boldsymbol\varepsilon
\rightarrow
\boldsymbol\sigma,\mathbf C_t
\rightarrow
\mathbf N,\mathbf M,\mathbf A,\mathbf B,\mathbf D
\rightarrow
\mathbf R(\mathbf q,\lambda),\mathbf K_s.
\]

程序映射为：

- 材料点：`NguyenConcreteMonotonic.update()`；
- 厚度分层：`ConcreteLayer`及分层积分；
- 单元残量：`BranchCConcreteRectangle.evaluate()`；
- 全局装配：`BranchCGlobalModel.evaluate()`；
- 固定控制量平衡：`solve_fixed_load()`；
- 全局未知量仍为每节点
  \([u,v,w,w_{,x},w_{,y},w_{,xy}]\)，没有改变Nguyen的Q4面内离散和16自由度Hermite面外单元。

本轮从零材料状态自然加载，不预置TC、CC或TCX状态，完成：

\[
U\rightarrow TC,
\qquad
U\rightarrow CC,
\qquad
U\rightarrow TC\rightarrow TCX.
\]

R18已经完成自然全局 \(U\rightarrow TT\)，本轮完整回归继续通过。

### 2.2 恒弧长审计夹具的严格身份

为隔离验证“真实材料返回—分层—单元—全局残量—来源切线—状态激活—恒弧长—峰后”的调用链，本轮采用一个**只用于审计的精确线性多点约束变换**：

\[
\mathbf q=a\mathbf T,
\]

\[
 r_a=\mathbf T^T\mathbf R_{\mathrm{full}}(a\mathbf T,\lambda),
\]

\[
 k_a=\mathbf T^T\mathbf K_s\mathbf T,
\qquad
 r_{a,\lambda}=\mathbf T^T\mathbf R_{,\lambda}.
\]

底层仍是完整的`BranchCGlobalModel`：1×1 Nguyen矩形板单元、5个厚度层、9个面内积分点，共45个混凝土材料点。恒弧长调用现有`solve_source_active_arc_step()`，材料关系、来源切线、残量和状态更新均未替换。

该变换等价于对完整全局方程施加线性MPC/Galerkin约束，能够审计真实材料状态事件、路径步事务、极限点和峰后，但它限制了全局可动空间。因此它**不能代替无该约束的完整多自由度恒弧长门禁**，也不能作为Swartz生产模型。

## 3. 数值审计结果

### 3.1 剩余自然全局路径

| 路径 | 步数 | 来源状态转换 | 最大自由残量范数 | 结论 |
|---|---:|---|---:|---|
| \(U\rightarrow TC\) | 20 | 第10步进入TC | \(3.65\times10^{-11}\) | PASS |
| \(U\rightarrow CC\) | 20 | 第17步进入CC | \(4.12\times10^{-11}\) | PASS |
| \(U\rightarrow TC\rightarrow TCX\) | 40 | 第8步进入TC；第21步进入TCX | \(1.49\times10^{-11}\) | PASS |
| \(U\rightarrow TT\) | R18继承 | 自然转换 | R18审计值 | PASS_REGRESSION |

这些路径均从`model.initial_state()`开始，状态由Nguyen来源更新自然形成，不是预设状态附近的Newton回算。

### 3.2 真实材料恒弧长调用链审计

精确线性MPC审计路径取得59个接受平衡点、0个自适应拒绝点：

- 第34个接受点：45个材料点同时由U进入TC；
- 第58个接受点：45个材料点同时由TC进入TCX；
- 来源状态事件总数：2；
- 第57个接受点出现离散荷载峰值：

\[
\lambda_{\max}=1.9212440184414898,
\qquad
 a=0.4950856852500192;
\]

- 随后两个已收敛峰后点：

\[
\lambda_{58}=1.915041469719339,
\qquad
\lambda_{59}=1.9068584828502972;
\]

- 最大收敛残量范数：\(1.93\times10^{-8}\)；
- 最大弧长约束绝对误差：\(2.30\times10^{-11}\)。

上述数值只属于求解器审计夹具，不是板件承载力、不是Swartz结果，也不具有试验物理量含义。

### 3.3 路径拒绝与事务回滚

另以严格到无法在一次校正内满足的容差和`max_iterations=1`故意制造拒绝步。返回结果为：

- `accepted = False`；
- `reason = MAX_ITERATIONS`；
- 返回 \(\mathbf q\) 与起点完全相同；
- 返回 \(\lambda\) 与起点完全相同；
- 返回的提交状态是原提交状态对象；
- 材料仍为45个U状态点。

因此，拒绝路径步不会污染提交材料状态，事务回滚门禁通过。

## 4. 自动测试与可复现证据

完整测试结果：

```text
74 tests collected
74 passed
compileall PASS
```

覆盖内容包括：

- Nguyen分象限局部材料；
- 二维材料域和自然材料路径；
- 来源状态交接；
- 分层、单元、统一残量和来源切线；
- 全局固定控制量Newton及来源Newton全局化；
- 自然全局U→TT、U→TC、U→CC、TC→TCX；
- 真实材料恒弧长事件、峰值、两个峰后点；
- 路径拒绝和材料状态回滚；
- 分支P/A退化回归。

逐项映射见`audit/equation_to_code_registry_R19.csv`。

## 5. 当前门禁裁决

已通过：

\[
\boxed{\text{Nguyen局部材料与来源交接：PASS}}
\]

\[
\boxed{\text{自然全局U→TT、U→TC、U→CC、TC→TCX：PASS}}
\]

\[
\boxed{\text{精确线性MPC下真实材料恒弧长事件、峰值与峰后：PASS\_AUDIT\_ONLY}}
\]

\[
\boxed{\text{路径拒绝与事务回滚：PASS}}
\]

仍未通过：

\[
\boxed{\text{无附加线性MPC的完整多自由度真实材料恒弧长路径：OPEN}}
\]

因此，本轮不能把受约束审计提升为完整生产能力：

\[
\boxed{\text{PRE-SWARTZ AUDIT CONTRACT：PARTIAL PASS}}
\]

\[
\boxed{\text{READY FOR SWARTZ 24-PANEL CALCULATION：NO}}
\]

没有计算任何Swartz板，也没有产生单块或部分结果。

## 6. 下一唯一任务

下一阶段只允许在现有Nguyen残量、来源切线和状态更新完全冻结的条件下，完成**无附加线性MPC的完整多自由度真实材料恒弧长嵌套审计**，要求实际穿越来源状态事件并取得极限点和至少一个已收敛峰后点。

只允许调整恒弧长Newton的数值组织，例如来源Newton全局化、线搜索、信赖域、步长切回和迭代控制；禁止修改材料公式、状态判据、Kirchhoff运动学、16自由度单元、完整残量或来源切线，禁止用受约束审计替代该门禁。

该门禁通过前，Swartz 24块板不得启动。

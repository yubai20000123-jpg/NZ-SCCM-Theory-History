# N模块分支C：无MPC完整多自由度恒弧长与预Swartz最终门禁（R20）

## 1. 本阶段边界声明

本阶段只执行“N–Y系统中N模块Nguyen完整分支C的忠实数值化”。

- N模块：Nguyen整体板理论，完整分支C；
- Y模块：关闭；
- 理论来源：Nguyen第3章材料、第4章有限元离散和第6章分层全耦合方程；
- 分支P和分支A：只保留退化回归测试；
- Swartz结构试件：本阶段未建立、未计算，也未产生任何单块或部分结果；
- 本阶段唯一目标：关闭R19遗留的“无附加线性MPC的完整多自由度真实材料恒弧长”门禁。

Nguyen来源文件：`Nguyen-011325526.pdf`。

## 2. R19遗留门禁及R20处理对象

R19已经完成自然全局路径、来源状态事件、真实材料恒弧长峰值与峰后审计，但恒弧长审计使用了精确线性MPC/Galerkin变换

\[
\mathbf q=a\mathbf T,
\qquad
r_a=\mathbf T^T\mathbf R_{\mathrm{full}},
\qquad
k_a=\mathbf T^T\mathbf K_s\mathbf T.
\]

该结果不能替代完整自由度系统，因此R19状态保持为：

\[
\text{FULL UNCONSTRAINED MULTI-DOF SOURCE ARC}=\text{OPEN}.
\]

R20直接调用`BranchCGlobalModel`，不使用上述投影，不增加线性MPC；恒弧长求解器直接作用于全部自由自由度。

## 3. 原文公式—程序变量—代码函数

### 3.1 完整分支C平衡方程

生产残量仍为Nguyen第6章式（6.36）对应的完整分层全局方程：

\[
\mathbf R(\mathbf q,\lambda)
=
\mathbf R_{\mathrm{int}}(\mathbf q)
-
\lambda\mathbf f_{\mathrm{ref}}
=
\mathbf 0.
\]

程序变量和对象：

| 原文对象 | 程序变量 | 代码对象 |
|---|---|---|
| 完整全局未知量 | `q` | `BranchCGlobalModel` |
| 荷载因子 | `load_factor` / `lambda` | `BranchCGlobalModel.evaluate()` |
| Nguyen来源残量 | `evaluation.residual` | `global_model.py`、`residual.py` |
| Nguyen来源切线 | `evaluation.tangent` | `materials.py`、`layers.py`、`residual.py` |
| 荷载导数 | `evaluation.residual_lambda` | `global_model.py` |
| 已提交/试算材料状态 | `committed_state` / `trial_state` | `materials.py`、`source_path.py` |

R20未修改上述任一物理对象。

### 3.2 恒弧长增广方程

沿用既有常弧长约束：

\[
g=
\Delta\mathbf q_f^T\mathbf W\Delta\mathbf q_f
+
\left(\frac{\Delta\lambda}{s_\lambda}\right)^2
-
\Delta s^2=0,
\]

增广Newton系统仍为：

\[
\begin{bmatrix}
\mathbf K_{ff} & \mathbf R_{,\lambda,f}\\
2\Delta\mathbf q_f^T\mathbf W & 2\Delta\lambda/s_\lambda^2
\end{bmatrix}
\begin{bmatrix}
\delta\mathbf q_f\\
\delta\lambda
\end{bmatrix}
=-
\begin{bmatrix}
\mathbf R_f\\
g
\end{bmatrix}.
\]

R20只改变这一**同一线性方程组的数值坐标和求解组织**：

1. 用已有`ArcLengthMetric`中的自由度尺度，把混合量纲未知量转换为无量纲线性代数变量；
2. 对同一增广方程进行行均衡；
3. 求解后映射回原始变量，返回的修正仍满足原始未缩放方程；
4. 对历次Nguyen来源Newton修正使用有限深度多割线候选；每个候选仍由原完整残量和原弧长约束接受或拒绝。

对应代码：

- `n_branch_c.source_path._equilibrated_scaled_solve()`；
- `n_branch_c.source_path._anderson_candidate()`；
- `n_branch_c.source_path.solve_source_active_arc_step()`。

没有采用中心差分Jacobian，没有替换Nguyen来源切线，没有改变材料方程、状态判据或第6章残量。

## 4. 生产代码冻结核验

R19至R20只有`n_branch_c/source_path.py`发生变化。以下生产文件逐字节一致：

- `materials.py`；
- `layers.py`；
- `residual.py`；
- `global_model.py`；
- `solver.py`；
- `arc_length.py`；
- `degenerations.py`；
- `swartz.py`。

逐文件哈希见：`audit/r20_core_hash_comparison.csv`；代码差异见：`audit/source_path_R19_to_R20.diff`。

## 5. 无MPC完整多自由度审计模型

该模型只用于求解器门禁，不是Swartz试件：

| 项目 | 设置 |
|---|---:|
| 全局模型 | 直接`BranchCGlobalModel` |
| Galerkin投影 | 无 |
| 线性MPC | 无 |
| 全局自由度 | 24 |
| 物理边界约束后的自由自由度 | 16 |
| Nguyen矩形板单元 | 1 |
| 厚度层 | 5 |
| 混凝土材料点 | 45 |
| 初始缺陷 | 小幅单鼓包，仅用于审计 |
| 加载 | 面内混合参考荷载，仅用于审计 |

自由度仍为Nguyen体系中的Q4面内自由度及四节点16自由度Hermite面外自由度，没有降为单幅值，也没有添加约束投影。

## 6. 数值路径结果

### 6.1 路径和来源状态

- 接受平衡点：15；
- 拒绝尝试：3；
- 三次拒绝原因均为`AUGMENTED_LINE_SEARCH_FAILED`；
- 拒绝后按统一缩步规则重试，没有修改材料或求解参数；
- 首个接受点状态：`U = 45`；
- 最后接受点状态：`TC = 45`；
- 来源状态事件批次：3。

### 6.2 极限点与峰后点

离散路径峰值出现在第13个接受点：

\[
\lambda_{\max}=0.64925710172493.
\]

其后存在两个已收敛峰后平衡点：

\[
\lambda_{14}=0.640005987012704,
\qquad
\lambda_{15}=0.6376626733363964.
\]

因此，该直接完整自由度系统实际完成了：

\[
U
\rightarrow
TC
\rightarrow
\text{离散极限点}
\rightarrow
\text{两个已接受峰后点}.
\]

这些荷载因子只属于审计模型，不是任何Swartz试件的屈曲荷载或极限承载力。

### 6.3 平衡与弧长误差

- 最大自由残量范数：
  \[
  2.2438403295922467\times10^{-3};
  \]
- 按当前荷载参考力归一化后的最大残量：
  \[
  2.476000479159057\times10^{-8};
  \]
- 最大弧长约束绝对误差：
  \[
  6.071532165918825\times10^{-18}.
  \]

完整逐步数据见`audit/r20_unconstrained_multidof_arc_path.csv`。

## 7. 自动测试与回归

一次性运行全部测试超过当前执行环境的单命令墙钟时限，因此把同一完整测试集合划分为四个互不重叠的确定性分组执行：

| 分组 | 通过数 |
|---|---:|
| 基础与既有回归组 | 58 |
| R19审计组 | 3 |
| R20无MPC多自由度组 | 1 |
| 其余回归组 | 13 |
| **总计** | **75/75** |

另有：

```text
compileall PASS
```

该结果不应表述为“一条pytest命令完成”，但确实覆盖了完整75项测试集合。原始日志位于`audit/pytest_R20_group*.txt`，汇总见`audit/pytest_R20_summary.txt`。

分支P/A退化、材料点、状态交接、分层、单元残量、全局装配、Newton、恒弧长、事务回滚和R19自然路径测试全部继续通过。

## 8. 最终门禁裁决

R20关闭了R19唯一未通过项：

\[
\boxed{
\text{FULL UNCONSTRAINED MULTI-DOF REAL-MATERIAL SOURCE ARC}
=
\text{PASS\_AUDIT\_ONLY}
}
\]

结合R16—R19已完成的材料域、自然状态转换、来源交接、分层—单元—全局嵌套、来源Newton、恒弧长、极限点、峰后和事务回滚审计，当前裁决为：

\[
\boxed{
\text{PRE-SWARTZ AUDIT CONTRACT}=\text{PASS}
}
\]

\[
\boxed{
\text{READY FOR SWARTZ 24-PANEL CALCULATION}=\text{YES}
}
\]

同时必须明确：

\[
\boxed{
\text{SWARTZ 24 PANELS STARTED}=\text{NO}
}
\]

这里的“READY”表示合同规定的计算能力审计已经闭合，不等于预先保证24块板全部能够完成。正式批量中若任一试件失败，仍须按合同停止整批发布并输出精确失败链。

## 9. 下一唯一任务

冻结R20全部代码、临时输入、网格、边界条件及求解控制，随后进行**一次统一的Swartz 24块板批量尝试**：

- 不得先算Case-1、代表试件或部分试件；
- 不得逐板调参；
- 不得改变`ft`、缺陷形状、网格或求解控制；
- 不得依据试验值反标定；
- 若任一板因程序问题失败，立即停止正式批量发布，报告失败试件、路径步、Newton迭代、积分点、材料状态、局部残量和调用链。

除上述统一24块批量计算外，不新增其他研究分支。

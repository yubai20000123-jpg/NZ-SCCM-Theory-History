# N–Y系统：N模块Nguyen完整分支C恒弧长与路径峰值数值化 R11

## 0. 范围裁决

本轮首要原则是**不发散边界**。仅继续：

\[
\boxed{\mathrm N\text{模块Nguyen完整分支C的忠实数值化}}
\]

保持不变：

- Nguyen第3章材料；
- Nguyen第4章Q4面内离散、四节点16自由度Hermite板单元与离散钢筋；
- Nguyen第6章分层全耦合方程；
- Y模块关闭；
- 分支P、A只作后续退化校核；
- 未启动Swartz 24块板计算；
- 未新增材料模型、运动学或物理分支。

R11只实现Nguyen在式（6.36）之后明确允许的恒弧长非线性求解道路：

\[
\boxed{\text{增广平衡方程}+\text{步接受/拒绝}+\text{极限点通过}+\text{峰值确认}}
\]

---

## 1. 原文方程 → 程序变量 → 代码函数 → 测试

### 1.1 原文基础

R10已经形成统一全局平衡：

\[
\mathbf R(\mathbf q,\lambda)=\mathbf R_{int}(\mathbf q)-\lambda\mathbf f_{ref}=\mathbf0,
\]

以及Nguyen来源结构切线：

\[
\mathbf K_T=\frac{\partial\mathbf R}{\partial\mathbf q},
\qquad
\mathbf R_{,\lambda}=-\mathbf f_{ref}.
\]

Nguyen在式（6.36）后指出，完整材料—几何非线性方程可采用Newton、修正Newton或恒弧长方法求解。R11没有修改上述物理残量，只把 \(\lambda\) 作为增广未知量。

### 1.2 恒弧长约束

采用数值尺度化的球形恒弧长约束：

\[
\boxed{
 g(\Delta\mathbf q,\Delta\lambda)
 =\Delta\mathbf q_f^T\mathbf W\Delta\mathbf q_f
 +\left(\frac{\Delta\lambda}{s_\lambda}\right)^2
 -\Delta s^2=0
}
\]

其中：

- \(\Delta\mathbf q=\mathbf q-\mathbf q_n\)：相对前一收敛点的自由度增量；
- \(\Delta\lambda=\lambda-\lambda_n\)；
- \(\mathbf W\)：只用于混合量纲自由度的数值尺度化；
- \(\Delta s\)：弧长步长。

尺度化不改变Nguyen残量、材料关系或有限元离散。

程序映射：

| 数学对象 | 程序变量/对象 |
|---|---|
| \(\mathbf q_n,\lambda_n\) | `q_start`, `load_factor_start` |
| committed材料状态 | `committed_state` |
| \(\Delta s\) | `step_size` |
| \(\mathbf W,s_\lambda\) | `ArcLengthMetric` |
| 增广Newton设置 | `ArcLengthOptions` |
| 接受路径步 | `ArcLengthStep(accepted=True)` |
| 拒绝路径步 | `ArcLengthStep(accepted=False)` |

代码：

- `n_branch_c.arc_length.ArcLengthMetric`；
- `solve_arc_length_step()`；
- `solve_arc_length_path()`。

### 1.3 增广Jacobian

R11逐次求解：

\[
\boxed{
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
\end{bmatrix}
}
\]

对应代码位于 `solve_arc_length_step()`。生产矩阵继续使用R09/R10的Nguyen来源切线，没有中心差分替换、没有新材料切线。

### 1.4 预测方向

在前一收敛点求：

\[
\mathbf K_{ff}\frac{d\mathbf q_f}{d\lambda}
=-\mathbf R_{,\lambda,f}.
\]

按弧长归一化得到预测增量。首步由指定正载荷方向开始，后续按增广增量与前一步的尺度化内积选择正负号，因此荷载因子可在极限点后自然下降，不强制单调增加。

### 1.5 事务式接受/拒绝

每个弧长步内，所有预测、Newton和线搜索试算均从同一 `committed_state` 评估：

```text
前一收敛状态
→ predictor
→ augmented Newton
→ line-search trial
→ 收敛：提交trial_state
→ 失败：保留原q、lambda和committed_state，缩小步长重试
```

材料局部迭代不收敛或试算超出当前可评估状态时，作为该次试算失败处理并缩小线搜索/路径步，不会导致程序崩溃，也不会污染已提交状态。

### 1.6 峰值确认

`audit_first_peak()`只在三个**已接受平衡点**满足：

\[
\lambda_{i-1}<\lambda_i,
\qquad
\lambda_{i+1}<\lambda_i
\]

时确认首次峰值。峰后必须存在一个已收敛、较低荷载的平衡点；Newton失败或最后收敛点不能被定义为峰值。

局部二次插值仅用于报告峰值估计，不替代已收敛路径点。

---

## 2. 混合量纲尺度

Nguyen全局节点自由度为：

\[
[u,v,w,w_{,x},w_{,y},w_{,xy}].
\]

R11按特征长度 \(\ell=\sqrt{h_xh_y}\) 设置数值尺度：

\[
[u,v,w]\sim d_0,
\qquad
[w_{,x},w_{,y}]\sim d_0/\ell,
\qquad
w_{,xy}\sim d_0/\ell^2.
\]

该尺度只进入弧长约束，不进入物理残量和Jacobian。

---

## 3. 自动审计

### 3.1 极限点通过算法审计

采用单自由度折点方程：

\[
R(q,\lambda)=q-q^3-\lambda=0
\]

作为**纯算法测试夹具**。它不属于N模块材料或结构模型，也没有进入生产代码。其唯一用途是独立验证增广求解器能否跨越已知极限点：

\[
\lambda_{peak}=\frac{2}{3\sqrt3}=0.38490017946.
\]

结果：

| 指标 | 结果 |
|---|---:|
| 接受路径点 | 45 |
| 路径是否通过极限点 | 是 |
| 收敛离散峰值 | 0.38472410493 |
| 局部二次峰值 | 0.38491528068 |
| 与解析峰值绝对差 | \(1.5101\times10^{-5}\) |
| 峰后已收敛荷载 | 0.37954331082 |
| 最大平衡残量 | \(7.8572\times10^{-12}\) |
| 最大弧长约束误差 | \(1.0909\times10^{-10}\) |
| 最小荷载增量 | \(-4.3338\times10^{-2}\) |

负荷载增量证明路径没有被强制限制为单调荷载控制。

### 3.2 接受/拒绝与步长回退审计

故意采用过大初始步长和极低Newton迭代上限：

- 拒绝尝试：5次；
- 拒绝原因：均为 `MAX_ITERATIONS`；
- 步长回退后：5个路径步全部接受；
- 首个接受步长：由0.5降至0.125。

所有拒绝步骤均返回原始 \(\mathbf q_n,\lambda_n\) 和原 committed 状态。

### 3.3 N模块完整分支C低荷载贯通审计

采用R10的Nguyen生产混凝土、五厚度层、完整初始缺陷运动学和统一全局残量，执行6个恒弧长步：

| 指标 | 结果 |
|---|---:|
| 接受路径点 | 6 |
| 最终荷载因子 | 0.47382282549 |
| 最大自由残量 | \(6.9207\times10^{-9}\) |
| 最大弧长约束误差 | \(7.9653\times10^{-12}\) |
| 材料来源状态 | U |

同一荷载因子下，恒弧长平衡点与R10固定荷载Newton结果一致。该审计证明R11已接入真实N模块完整分支C模型，但处于低荷载未开裂状态，不冒充极限承载力验证。

### 3.4 自动测试

\[
\boxed{46\ \text{passed}}
\]

\[
\boxed{\text{compileall PASS}}
\]

新增测试覆盖：

1. 增广Jacobian恒弧长路径；
2. 已知极限点通过；
3. 峰后平衡点确认；
4. 峰值未确认时拒绝输出；
5. 步失败后的事务回滚；
6. 自适应步长拒绝—缩步—重试；
7. N模块真实全局模型低荷载恒弧长；
8. 恒弧长与固定荷载Newton同一平衡点一致性。

---

## 4. R11门禁

\[
\boxed{\text{恒弧长增广方程：PASS}}
\]

\[
\boxed{\text{路径步接受/拒绝与状态事务：PASS}}
\]

\[
\boxed{\text{极限点跨越与峰后确认算法：PASS}}
\]

\[
\boxed{\text{N模块完整分支C低荷载恒弧长接入：PASS}}
\]

尚未完成：

- 分支P退化校核；
- 分支A退化校核；
- 开裂、压碎和钢筋屈服混合状态下的全局残量/Jacobian审计；
- N模块来源模型的正式峰值路径授权；
- Swartz 24块板计算。

因此：

\[
\boxed{\text{Swartz正式计算授权：否}}
\]

下一阶段唯一范围：

\[
\boxed{
\text{R12：分支P/A退化}
+\text{来源非线性状态全局审计}
+\text{完整求解器最终授权门禁}
}
\]

不得提前计算24块板。

# N模块分支C：Swartz 24块统一批算有限返回与全局恒弧长校正失败审计 R22

## 1. 本阶段边界

本轮只执行N–Y系统中的N模块Nguyen完整分支C。Y模块关闭；分支P和分支A未进入生产路径；未改变Nguyen第3章材料关系、第4章有限元离散、第6章完整分层残量、来源切线或恒弧长方程；未修改临时锁定的统一Swartz输入；未按试验结果反标定。

R22只补齐R21暴露的两个数值执行缺口：

1. 每个恒弧长尝试步的流式诊断；
2. 所有试件统一的单尝试步完整模型评价上限及事务安全失败返回。

另对Anderson候选的单方向回溯增加有限工作量终止条件。它只终止已经越过采样最小值、且仍劣于已接受来源Newton候选的继续减半，不改变Nguyen残量、来源切线或材料状态。

## 2. 保持不变的原方程

生产路径仍求解：

\[
\mathbf R(\mathbf q,\lambda)
=\mathbf R_{\mathrm{int}}(\mathbf q)-\lambda\mathbf f_{\mathrm{ref}}=\mathbf 0,
\]

以及恒弧长约束：

\[
g=
\Delta\mathbf q_f^T\mathbf W\Delta\mathbf q_f
+\left(\frac{\Delta\lambda}{s_\lambda}\right)^2
-\Delta s^2=0.
\]

增广校正系统仍为：

\[
\begin{bmatrix}
\mathbf K_{ff} & \mathbf R_{,\lambda,f}\\
2\Delta\mathbf q_f^T\mathbf W & 2\Delta\lambda/s_\lambda^2
\end{bmatrix}
\begin{bmatrix}\delta\mathbf q_f\\\delta\lambda\end{bmatrix}
=-
\begin{bmatrix}\mathbf R_f\\g\end{bmatrix}.
\]

新增的`model_evaluations`、`max_model_evaluations`和`trace_callback`只是求解过程控制与记录变量，不进入上述方程。

## 3. 代码映射

| 合同对象 | 程序变量 | 代码函数 | 证据 |
|---|---|---|---|
| 原完整残量与来源切线 | `evaluation.residual`, `evaluation.tangent` | `BranchCGlobalModel.evaluate()` | R20回归保持通过 |
| 恒弧长增广系统 | `dq_total`, `dl_total`, `weights`, `step_size` | `solve_source_active_arc_step()` | R20精确路径测试通过 |
| 单尝试步有限返回 | `model_evaluations`, `max_model_evaluations=400` | `_eval()`、`_result()` | R22预算拒绝测试通过 |
| 事务回滚 | 原`q_start`、`load_factor_start`、`committed_state` | 预算耗尽返回分支 | R22状态对象同一性测试通过 |
| 流式故障证据 | `trace_callback` | `run_r22_swartz24_unified_batch.py` | `attempt_trace.jsonl` |
| 有限Anderson回溯 | `previous_anderson_merit`, `best_merit` | `anderson_backtracking_turn_detected` | R20与R22回归通过 |

完整逐项表见`audit/equation_to_code_registry_R22.csv`。

## 4. 自动测试

- `compileall`：PASS；
- 测试收集：77项；
- 分组执行结果：71 + 3 + 1 + 2 = **77/77 PASS**。

因此R22控制与诊断改动没有破坏既有材料、分层、单元、残量、Newton、恒弧长和P/A退化测试。

## 5. 统一24块批算执行

全部24个任务在读取任何结果前一次性提交，统一采用：

- 4×8 Nguyen/Swartz混凝土板网格；
- 5个厚度层；
- \(f_t=0.10f_{c,\mathrm{analysis}}\)；
- \(w_0=(b/400)\sin(\pi x/b)\sin(\pi y/a)\)；
- 相同边界条件、来源Newton、恒弧长、容差、步长控制；
- 每个尝试步最多400次完整模型评价。

400次上限统一适用于24块板；其设定高于R20审计模型观测到的单步最大298次评价。它不是收敛容差，也不改变方程。

## 6. 首个正式失败：板3

板3首先返回正式失败：

- 已接受平衡点：25个；
- 失败尝试：第36次；
- 起始已接受荷载：\(145.17287503357642\,\mathrm{kN}\)；
- 请求弧长步：\(4.76837158203125\times10^{-5}\)；
- 完整模型评价：400次；
- 最后记录的Newton迭代：31；
- 平衡残量：\(4.7632836829\times10^{-2}\,\mathrm{N}\)；
- 相对残量：\(1.4879400289\times10^{-5}\)；
- 弧长约束误差：\(7.3597954553\times10^{-15}\)；
- 最后步长系数：\(1.220703125\times10^{-4}\)；
- 提交材料状态：\(U=1440\)；
- 本尝试中来源状态事件：0；
- 材料点异常：无。

最后一个已接受点自身满足：

\[
\frac{\|\mathbf R_f\|}{\max(|\lambda|\|\mathbf f_{\mathrm{ref}}\|,1)}
=2.5878664792\times10^{-11},
\qquad
|g|=6.8568309697\times10^{-20}.
\]

失败发生在其后的恒弧长校正中。弧长约束已近似满足，而平衡残量无法在有限评价内继续降至容差。

## 7. 第二个独立失败：板2

在执行受控停止前，板2也独立达到同一统一上限：

- 已接受平衡点：37个；
- 失败尝试：第45次；
- 起始已接受荷载：\(259.5410394337084\,\mathrm{kN}\)；
- 请求弧长步：\(7.62939453125\times10^{-4}\)；
- 完整模型评价：400次；
- 最后Newton迭代：18；
- 平衡残量：\(15.0367107243\,\mathrm{N}\)；
- 相对残量：\(8.0122960911\times10^{-3}\)；
- 弧长约束误差：\(3.8252567879\times10^{-10}\)；
- 提交材料状态：\(U=1440\)；
- 本尝试中来源状态事件：0；
- 材料点异常：无。

两块板均在所有混凝土材料点仍处于U状态时失败。因此本轮证据**不支持**把失败归因于U→TC、U→CC等材料状态转换，也没有发现局部材料方程异常。

## 8. 准确的失败性质

当前可证明的阻断为：

\[
\boxed{
\begin{aligned}
&\text{完整4×8多自由度来源恒弧长校正中，}\\
&\text{弧长约束近似闭合，但平衡残量停滞，}\\
&\text{尝试步达到统一模型评价上限。}
\end{aligned}}
\]

尚不能在没有精确失败状态重放的条件下断言根因究竟是：

- 来源结构切线在该状态的线性化误差；
- 增广矩阵的条件性或缩放；
- 预测/校正方向选择；
- 来源Newton、线搜索与多割线候选的全局化组织。

R22没有保存每个已接受点的完整\(\mathbf q\)、提交材料状态和上一增量对象。因此虽然故障位置已精确到板号、尝试步、Newton迭代和评价阶段，仍不能从现有文件直接确定性重放第36次尝试。这是R22剩余的诊断闭环缺口。

## 9. 批处理停止与无部分发布

板3成为首个正式失败后，待执行任务被取消；板2随后也独立返回相同类别失败。为执行“任一试件失败即立即停止”，剩余活动worker被受控终止。

因此原始批量审计中的：

- 板2、板3：实际求解器失败；
- 板1、4、5、6：受控停止时仍在活动，`BrokenProcessPool`不是新增求解失败；
- 板7—10：提交后未留下启动轨迹，进程池终止时失效；
- 板11—24：待执行future被取消。

未生成`swartz24_results`，未发布任何单板或部分板\(P_{cr,C}\)、\(P_{u,C}\)或路径结果。

## 10. 当前门禁

\[
\boxed{\text{R22流式诊断与有限返回：PASS}}
\]

\[
\boxed{\text{R22事务安全预算拒绝：PASS}}
\]

\[
\boxed{\text{完整4×8来源恒弧长校正：FAIL}}
\]

\[
\boxed{\text{READY FOR SWARTZ 24-PANEL CALCULATION：NO}}
\]

## 11. 下一唯一任务

不得调整材料公式、状态判据、临时输入或逐板参数。下一阶段只做：

1. 在每个已接受步保存完整可恢复检查点：\(\mathbf q\)、\(\lambda\)、提交材料状态、上一增量和弧长步长；
2. 从统一批算的正式失败检查点确定性重放失败尝试，不形成单板承载力结果；
3. 在同一冻结4×8状态审计：来源切线方向导数、增广矩阵条件性、预测/校正方向、线搜索及多割线merit历史；
4. 只修正同一Nguyen增广方程的数值组织；
5. 重新通过全部材料、分层、P/A退化、Newton和恒弧长回归；
6. 门禁闭合后，重新一次性提交全部24块板。

除上述故障闭环外，不新增研究分支。

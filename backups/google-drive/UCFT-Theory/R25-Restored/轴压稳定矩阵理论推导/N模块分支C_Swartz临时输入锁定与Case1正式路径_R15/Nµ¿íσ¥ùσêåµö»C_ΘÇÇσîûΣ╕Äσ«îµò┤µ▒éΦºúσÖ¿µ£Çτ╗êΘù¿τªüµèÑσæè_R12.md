# N–Y系统：N模块Nguyen完整分支C退化与完整求解器最终门禁 R12

## 0. 范围与裁决

本轮继续遵守唯一边界：

\[
\boxed{\mathrm N\text{模块Nguyen完整分支C的忠实数值化}}
\]

保持不变：

- 理论来源仅为Nguyen第3章材料、第4章有限元离散和第6章分层全耦合方程；
- Y模块关闭；
- LFEM不参与定义运动学、单元或材料；
- 分支P和分支A只作退化校核；
- 未启动Swartz 24块板计算；
- 未新增材料模型、破坏准则或试验反标定。

R12完成R11之后尚缺的三项：

\[
\boxed{\text{分支P退化}+\text{分支A退化}+\text{来源非线性状态全局审计}}
\]

最终裁决：

\[
\boxed{\text{PASS — READY FOR SWARTZ 24-PANEL CALCULATION}}
\]

该裁决只表示完整分支C数值化道路已通过规定门禁；不表示Swartz试验精度已经验证。

---

## 1. 原文公式 → 程序变量 → 代码函数 → 测试

### 1.1 分支P退化

退化条件：

\[
w_0=0,\qquad w_m=0.
\]

完整分支C面外切线退化为Nguyen第4章完美板稳定矩阵：

\[
\mathbf K_P=\mathbf K_b+\mathbf S,
\]

其中：

\[
\mathbf K_b=\int_A\mathbf B_\kappa^T\mathbf D\mathbf B_\kappa\,dA,
\]

\[
\mathbf S=\int_A\mathbf B_g^T\mathbf N\mathbf B_g\,dA
\]

并加入Nguyen离散钢筋梁的弯曲与初应力矩阵。

程序：

- `n_branch_c.degenerations.assemble_branch_p_transverse_tangent()`：独立装配分支P矩阵；
- `smallest_positive_linear_buckling_factor()`：求解最小正临界因子和模态；
- 不调用完整分支C的面外切线进行“自比较”。

测试：

- `test_complete_branch_c_degenerates_exactly_to_branch_p_matrix_and_eigenpair`。

结果：

| 项目 | 数值 |
|---|---:|
| 零荷载矩阵相对差 | 0 |
| 受压状态矩阵相对差 | 0 |
| 独立分支P临界因子 | 16.355505416509747 |
| 完整分支C临界因子 | 16.355505416509747 |
| 临界因子相对差 | 0 |
| 模态绝对相关系数 | 1.0 |

因此：

\[
\boxed{\text{Branch C}\xrightarrow[w_0=w_m=0]{}\text{Branch P：PASS}}
\]

### 1.2 分支A退化

在冻结面内状态、小初始缺陷条件下，独立装配Nguyen第6章近似分支A横向系统：

\[
\mathbf K_A\Delta\mathbf q_w=-\mathbf r_{0},
\]

其中只保留当前弯曲刚度和初应力矩阵；完整分支C中由初始缺陷产生的二次膜刚化项属于更高阶项。

程序：

- `assemble_branch_a_transverse_system()`；
- 独立形成零新增挠度时的缺陷残量和分支A横向矩阵。

测试：

- `test_complete_branch_c_asymptotically_degenerates_to_branch_a_small_imperfection`。

在固定为分支P临界状态30%的面内受压状态下，逐次将缺陷幅值减半：

| 缺陷幅值 | 分支C与A横向修正相对差 |
|---:|---:|
| 1.25 | 1.9858297492% |
| 0.625 | 0.5045050926% |
| 0.3125 | 0.1266396207% |
| 0.15625 | 0.0316921549% |

缺陷减半时，误差缩减比为：

\[
3.9362,\quad3.9838,\quad3.9959,
\]

即相对差按 \(O(w_0^2)\) 收敛。零新增挠度缺陷残量在所有幅值下完全一致。

因此：

\[
\boxed{\text{Branch C}\xrightarrow[w_0\to0]{\text{冻结面内状态}}\text{Branch A：PASS ASYMPTOTIC}}
\]

分支A仍只用于校核，未进入生产路径。

---

## 2. 来源非线性状态的全局残量/Jacobian审计

### 2.1 Nguyen五类混凝土状态

审计覆盖原文来源状态：

\[
U,\quad TC,\quad TT,\quad CC,\quad TCX.
\]

先分别由生产材料插件获得每一状态的：

\[
\boldsymbol\sigma,\qquad\mathbf C_t.
\]

随后在一个分层截面中同时放入五种来源返回，加入初始缺陷、全局几何非线性和首次屈服钢筋，对层积分、单元残量和全局装配做方向导数审计。

这里使用的“冻结来源返回”仅是Jacobian测试夹具：它将Nguyen材料在给定状态返回的应力和切线保持为局部仿射映射，用于隔离检查结构线性化；没有进入生产材料或计算路径。

结果：

\[
\boxed{
\frac{\|D\mathbf R[\mathbf p]-\mathbf K_T\mathbf p\|}
{1+\|D\mathbf R[\mathbf p]\|+\|\mathbf K_T\mathbf p\|}
=2.7530\times10^{-10}}
\]

这证明：

\[
\boxed{
\text{Nguyen来源切线}
\rightarrow\text{层 }\mathbf N,\mathbf M,\mathbf A,\mathbf B,\mathbf D
\rightarrow\text{全局四块Jacobian}
}
\]

的数值映射闭合。

### 2.2 Nguyen来源切线的准确身份

将生产材料的“来源切线”与每次重新求解主方向、等效单轴应变和状态调度后的完整残量中心差分比较，得到：

| 来源状态 | 全局来源切线/完整重算映射相对差 |
|---|---:|
| U | 9.9812% |
| TC | 4.4316% |
| TT | 26.4887% |
| CC | 15.6228% |
| TCX | 20.8212% |

该结果不用于修改材料或替换Jacobian。Nguyen式（3.25）在一阶变分中冻结膨胀系数，式（3.30）冻结主方向变换矩阵，因此其切线本来就是来源算法切线，而不是完整重算映射的严格导数。

正式裁决保持R09结论：

\[
\boxed{\text{SOURCE-DEFINED APPROXIMATE TANGENT — RETAINED}}
\]

数值求解采用Nguyen原文允许的Newton、修正Newton和恒弧长，不引入中心差分生产Jacobian。

---

## 3. Nguyen来源状态的全局Newton审计

针对每一种来源状态构造已知平衡点，并从邻近初值使用生产残量和来源切线求解。

| 状态 | 收敛 | 迭代记录数 | 自由残量范数 |
|---|---|---:|---:|
| U | 是 | 12 | \(1.419\times10^{-6}\) |
| TC | 是 | 4 | \(7.912\times10^{-10}\) |
| TT | 是 | 2 | \(6.301\times10^{-12}\) |
| CC | 是 | 14 | \(3.730\times10^{-7}\) |
| TCX | 是 | 2 | \(2.910\times10^{-11}\) |
| 钢筋首次屈服 | 是 | 4 | \(1.941\times10^{-9}\) |

钢筋首次屈服处存在Nguyen双线性来源折点，该项采用不带残量回溯的普通Newton；没有平滑折点，也没有加入新钢筋模型。

因此：

\[
\boxed{\text{Nguyen来源非线性状态的全局Newton道路：PASS}}
\]

---

## 4. 继承的恒弧长与峰值审计

R11已经通过：

- 恒弧长增广方程；
- 预测、校正与路径方向选择；
- 拒绝、缩步、重试和状态回滚；
- 已知极限点跨越；
- 峰值必须由已收敛峰后平衡点确认；
- 真实N模块完整分支C低荷载接入。

已知折点夹具结果：

| 项目 | 数值 |
|---|---:|
| 解析峰值 | 0.38490017946 |
| 二次细化峰值 | 0.38491528068 |
| 绝对误差 | \(1.5101\times10^{-5}\) |
| 最大平衡残量 | \(7.8572\times10^{-12}\) |
| 最大弧长误差 | \(1.0909\times10^{-10}\) |
| 峰后最小荷载增量 | \(-4.3338\times10^{-2}\) |

该夹具只检查求解器，不是N模块的新物理模型。

---

## 5. 自动测试

\[
\boxed{51\ \text{passed}}
\]

\[
\boxed{\text{compileall PASS}}
\]

R12新增测试覆盖：

1. 独立分支P矩阵退化；
2. 分支P临界因子和模态；
3. 分支A小缺陷渐近退化；
4. U、TC、TT、CC、TCX混合来源返回的全局结构Jacobian；
5. 五种混凝土状态的来源Newton平衡；
6. 钢筋首次屈服的来源Newton平衡。

---

## 6. 完整求解器最终门禁

| 门禁 | 裁决 |
|---|---|
| 原文运动学、材料、离散和分层残量 | PASS（R07—R10） |
| 结构残量/Jacobian | PASS |
| Nguyen来源切线身份 | SOURCE-DEFINED APPROXIMATE TANGENT，保留 |
| 分支P退化 | PASS |
| 分支A退化 | PASS ASYMPTOTIC |
| Newton/修正Newton | PASS |
| 恒弧长 | PASS（R11） |
| 极限点与峰后确认 | PASS（R11） |
| Y模块关闭 | PASS |
| Swartz结果反标定 | 未发生 |

最终：

\[
\boxed{\text{FULL SOLVER GATE = PASS}}
\]

\[
\boxed{\text{SWARTZ 24-PANEL CALCULATION = AUTHORIZED, NOT YET STARTED}}
\]

下一阶段只能执行：

1. 建立24块Swartz板逐件输入；
2. 初始缺陷统一取 \(b/400\)；
3. Y模块保持关闭；
4. 使用完整分支C生产路径计算：
   \[
   P_{cr,C},\quad P_{u,C},\quad P-w,
   \]
   以及层材料状态和破坏机制；
5. 分别与试验屈曲荷载和failure load比较；
6. 不使用分支P/A替代生产路径，不反标定参数。

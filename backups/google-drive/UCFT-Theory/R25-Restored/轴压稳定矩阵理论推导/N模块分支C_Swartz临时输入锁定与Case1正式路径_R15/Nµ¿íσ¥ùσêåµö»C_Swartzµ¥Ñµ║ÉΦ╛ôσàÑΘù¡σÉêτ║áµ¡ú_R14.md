# N–Y系统N模块Nguyen完整分支C：Swartz来源输入闭合纠正 R14

## 0. 边界

本轮只纠正R13的Swartz输入门禁，不重新打开R07—R12已通过的材料、有限元、统一残量、Jacobian、Newton、恒弧长和退化审计。Y模块关闭；分支P/A不作为生产路径。

## 1. R13纠正

R13将初始缺陷空间场列为未闭合，但账户内既有N模块注册表已经写明“Swartz暂取B/400单主鼓包”，先前分支C路径也按一阶简支双正弦场完成Hermite投影。Swartz原试验同时指出，虽然部分试件近似形成两个方形半波，但总体更常形成一个主要鼓包。

因此本轮正式锁定：

\[
w_0(x,y)=\frac{b}{400}\sin\frac{\pi x}{b}\sin\frac{\pi y}{a}.
\]

节点初始缺陷向量保留：

\[
[w_0,w_{0,x},w_{0,y},w_{0,xy}]_i,
\]

四边仅有 \(w_0=0\)，斜率自由度不置零。该决定只关闭分支C的固定输入 \(q_0\)，不调用分支P/A求解生产路径。

## 2. 唯一剩余阻断：混凝土抗拉强度 ft

Nguyen第3章的拉压包络、开裂判定和张拉刚化显式需要 \(f_t\)，附录B以 \(f_t=d(7)\) 读取。Nguyen第5章对Swartz 24板给出0.85圆柱抗压强度、峰值压应变、初始模量、泊松比及材料参数，但没有给出 \(f_t\)；Swartz原始Table 1也只报告圆柱抗压强度和峰值压应变。

因此：

\[
\boxed{q_0:\ PASS\_PROJECT\_LOCK}
\]

\[
\boxed{f_t:\ BLOCK}
\]

\[
\boxed{\text{24块板正式计算仍未启动}}
\]

草稿中使用过的 \(f_t=0.1f_c\) 仍不进入生产证据链。代码现在默认生成锁定的 \(q_0\)，但运行入口强制要求显式 `--ft`；缺失时在装配前停止。

## 3. 原文公式→程序变量→代码函数→测试

| 来源/锁定 | 变量 | 代码 | 测试 | 状态 |
|---|---|---|---|---|
| Nguyen 6.1–6.3 + 项目b/400单鼓包锁定 | \(q_0\) | `one_bulge_imperfection`, `build_swartz_model` | `test_locked_q0_has_b_over_400_peak_zero_boundary_w_and_nonzero_slopes` | PASS |
| Nguyen Ch.3/App.B | \(f_t=d(7)\) | `NguyenConcreteParameters.ft` | production guard | BLOCK：输入值缺失 |
| Nguyen Ch.4/5 | 4×8混凝土、76钢筋 | `swartz_mesh`, `swartz_reinforcement_lines` | R13/R14 mapping tests | PASS |

## 4. 下一步唯一动作

只允许取得或明确锁定24块板采用的 \(f_t\) 输入。该值闭合以前，不运行Case-1，不运行24块板，不生成临界荷载或极限承载力结果。

# 00 FULL THEORY DERIVATION R04

## 0. 适用边界与冻结声明

本文件逐式展开 R03 已冻结的层0完整残量。R04 没有新增、删除或修改任何物理项。单位统一为 mm、MPa、N。力学对象为 UHPC 连续核心板、上钢壳、下钢壳；PBL 仅进入局部子板边界/分区，不作为独立承载项或显式弹簧能量。

**来源：** R03 理论闭合补遗与理论来源审计。  
**实现：** `SOURCE_SNAPSHOT_R04/model.py` 与 `SOURCE_SNAPSHOT_R04/solver.py`。  
**证据：** 每个运行的 `INPUT_SNAPSHOT.json`、`THEORY_AND_NUMERICAL_SETTINGS.json`、NPZ 与 JSONL。

## 1. 坐标、未知量与符号

\[
\mathbf q=[\mathbf q_u,\mathbf q_v,\boldsymbol\eta,\mathbf A^+,\mathbf A^-]^T,\qquad
\lambda=\text{平均轴向压缩应变（压缩取正）}.
\]

\(x\in[0,a_c]\) 为加载方向，\(y\in[0,B_c]\) 为板宽方向，\(z\in[-t_c/2,t_c/2]\) 为 UHPC 厚度坐标。钢壳中面位于
\[
z^\pm=\pm\left(\frac{t_c}{2}+\frac{t_s^\pm}{2}\right).
\]

**变量：** \(\mathbf q_u,\mathbf q_v\) 为面内 Ritz 系数；\(\eta_{mn}\) 为整体挠曲增量；\(A_i^\pm\) 为每块上/下钢壳独立局部增量幅值。  
**来源：** 运动学与离散定义。  
**实现：** `Layout`、`CaseModel.__init__`。  
**证据：** `DOF_LAYOUT.json`、`DOF_LABELS.csv`。

## 2. 面内 Ritz 位移

令 \(\xi=2x/a_c-1,\ \zeta=2y/B_c-1\)。面积 RMS 归一化后，
\[
u(x,y)=\sum_{p+q\le L}q^u_{pq}\,c^u_{pq}(1-\xi^2)P_p^{(2,2)}(\xi)P_q(\zeta),
\]
\[
v(x,y)=\sum_{\substack{p+q\le L\\(p,q)\ne(0,0)}}q^v_{pq}\,c^v_{pq}P_p(\xi)P_q(\zeta).
\]

\(u\) 基在 \(x=0,a_c\) 自动为零；\(v\) 删除常数项以锁定横向刚体平移/零面积平均。Level-\(L\) 使用总次数 \(p+q\le L\) 的统一序列。

**来源：** R03 对 CP01“面内基与本质边界”的闭合。  
**实现：** `index_pairs`、`inplane_basis`、`_rms_norm_u`、`_rms_norm_v`。  
**证据：** 各层级 `DOF_LAYOUT.json` 与 M0→M2 收敛记录。

## 3. 整体初始缺陷与整体增量模态

\[
w_0^g(x,y)=\eta_0\sin\frac{\pi x}{a_c}\sin\frac{\pi y}{B_c},
\]
\[
\Delta w^g(x,y)=\sum_{m=1}^{G}\sum_{n=1}^{G}
\eta_{mn}\sin\frac{m\pi x}{a_c}\sin\frac{n\pi y}{B_c}.
\]

初始缺陷属于无应力参考构形；只有 \(\Delta w^g\) 进入增量未知量。所有整体模态独立保留，M0/M1/M2 分别为 G2/G3/G4。

**来源：** 四边简支整体板 Ritz/Galerkin 离散。  
**实现：** `global_modes`、`mode_basis`。  
**证据：** `DOF_LABELS.csv`、`ACCEPTED_PATH_POINTS.jsonl`。

## 4. 每块局部子板形函数

第 \(i\) 块宽度 \(b_i\)、轴向半波数 \(m_i\)，局部坐标 \(y_i\in[0,b_i]\)：
\[
\phi_i(x,y_i)=
\left(1-\cos\frac{2m_i\pi x}{a_c}\right)
\cdot\left(1-\cos\frac{2\pi y_i}{b_i}\right).
\]

局部形函数最大值为4。初始局部缺陷和加载增量严格区分：
\[
w_{0i}^{\ell}=A_{0i}\phi_i,\qquad
\Delta w_i^{\ell}=A_i\phi_i,\qquad
w_i^\ell=(A_{0i}+A_i)\phi_i.
\]

**来源：** R03 统一局部子板闭合；每块子板独立自由度。  
**实现：** `local_basis`、`CaseModel._prepare_shells`。  
**证据：** `INPUT_SNAPSHOT.json`、`LOCAL_SUBPLATE_TRACE.jsonl`。  
**注意：** 相邻括号表示乘积；源码 `local_basis` 是最终权威。

## 5. 增量 von Kármán 应变

UHPC 任意厚度点：
\[
\varepsilon_x=u_{,x}-\lambda+w^g_{0,x}\Delta w^g_{,x}
+\frac12(\Delta w^g_{,x})^2-z\Delta w^g_{,xx},
\]
\[
\varepsilon_y=v_{,y}+w^g_{0,y}\Delta w^g_{,y}
+\frac12(\Delta w^g_{,y})^2-z\Delta w^g_{,yy},
\]
\[
\gamma_{xy}=u_{,y}+v_{,x}+w^g_{0,x}\Delta w^g_{,y}
+w^g_{0,y}\Delta w^g_{,x}
+\Delta w^g_{,x}\Delta w^g_{,y}-2z\Delta w^g_{,xy}.
\]

钢壳子板的纵向应变采用
\[
\varepsilon_{x,i}^{s}
=u_{,x}-\lambda+
(w^g_{0,x}+A_{0i}\phi_{i,x})
(\Delta w^g_{,x}+A_i\phi_{i,x})
+\frac12(\Delta w^g_{,x}+A_i\phi_{i,x})^2
-z^\pm\Delta w^g_{,xx}.
\]

局部板弯曲项不在钢壳连续体能量中重复计入；其效应由唯一局部 Galerkin 行承担。

**来源：** 初始参考构形的增量 von Kármán 运动学。  
**实现：** `CaseModel._uhpc_kinematics`、`CaseModel.assemble`。  
**证据：** 材料状态 NPZ 中的 `uhpc_strain`、`shell_strain`。

## 6. UHPC 标量骨架与隐式泊松平面应力

压缩取负。令 \(x=-\varepsilon/\varepsilon_{c0}\)，
\[
\sigma=-f_c g(x),
\]
\[
g(x)=
\begin{cases}
\dfrac{nx-x^2}{1+(n-2)x},&x\le1,\\[4pt]
\dfrac{x}{2(x-1)^2+x},&x>1,
\end{cases}
\qquad n=\frac{E_c}{f_c/\varepsilon_{c0}}.
\]

拉伸支：
\[
x=\max(\varepsilon/\varepsilon_{tp},0),\qquad
\sigma=f_{ct}e^{1/m}x\,e^{-x^m/m}.
\]

面内应变张量谱分解得到主应变 \(e_1,e_2\)，主应力满足隐式泊松闭合
\[
\sigma_1=f(e_1+\nu_c\sigma_2/E_c),\qquad
\sigma_2=f(e_2+\nu_c\sigma_1/E_c).
\]

对上述两式局部 Newton 求解，并对主值与主方向旋转一致线性化，得到
\(\mathbf D_c=\partial\boldsymbol\sigma/\partial\boldsymbol\varepsilon\)。

**来源：** R03 UHPC 材料闭合。  
**实现：** `scalar_uhpc`、`uhpc_plane_stress`。  
**证据：** 材料状态 NPZ 的 `uhpc_stress`、`uhpc_tangent`。

## 7. 理想弹塑性钢材

\[
\sigma_s=\operatorname{clip}(E_s\varepsilon_s,-f_y,f_y),
\]
\[
D_s=
\begin{cases}
E_s,&|E_s\varepsilon_s|<f_y,\\
0,&|E_s\varepsilon_s|>f_y,\\
E_s/2,&|E_s\varepsilon_s|=f_y\quad\text{（加载一致半光滑成员）}.
\end{cases}
\]

无 Ramberg–Osgood、无硬化、无黏性、无正切线地板。

**来源：** R03 理想弹塑性统一路径。  
**实现：** `steel_response`、`steel_energy`。  
**证据：** 材料状态 NPZ 的 `shell_stress`、`shell_tangent`、`shell_yielded`。

## 8. 局部子板连续 Galerkin 残量

\[
R_{A_i}=C_{\sigma i}
\left[k_{cr,i}A_i+H_i(2A_{0i}A_i+A_i^2)(A_i+A_{0i})\right]
-\bar\sigma_{c,i}(A_i+A_{0i}),
\]
\[
C_{\sigma i}=\frac{\pi^2E_st_{si}^2}{12(1-\nu_s^2)b_i^2},\qquad
H_i=k_{p,i}\frac{1-\nu_s^2}{t_{si}^2},
\]
\[
k_{cr,i}=4\frac{3m_i^4+2m_i^2\beta_i^2+3\beta_i^4}
{3m_i^2\beta_i^2},\qquad \beta_i=\frac{a_c}{b_i}.
\]

令 \(r_i=m_i/\beta_i\)，R03 冻结源码中的齐次有理多项式为

\[
k_{p,i}=
\frac{
272r_i^{16}+2856r_i^{14}+11273r_i^{12}+23146r_i^{10}
+31506r_i^8+23146r_i^6+11273r_i^4+2856r_i^2+272
}{
r_i^2(r_i^2+1)^2(4r_i^2+1)^2(r_i^2+4)^2
}.
\]

该式无 \(A_i+A_{0i}\) 除法，适用于零缺陷平凡分支。旧 S0/S1/S2、活动集及 \(A_u\) 替换方程全部废止。

**来源：** R03 最高优先级唯一局部残量。  
**实现：** `kp_coefficient` 与 `CaseModel.assemble` 的 local-row replacement。  
**证据：** `LOCAL_SUBPLATE_TRACE.jsonl` 的局部残量和局部切线。

## 9. 全局虚功残量

\[
\mathbf R_g=
\int_{\Omega_c}\mathbf B_c^T\boldsymbol\sigma_c\,dV+
\sum_{\pm}\int_{\Omega_s^\pm}\mathbf B_s^T\sigma_s\,t_s\,dA=\mathbf0,
\]
\[
\mathbf R=
[R_u,R_v,R_\eta,R_{A^+},R_{A^-}]^T.
\]

其中 \(u,v,\eta\) 行来自连续体虚功，局部行来自半解析 Galerkin 方程；这是混合残量，不强制存在单一势能 Hessian，Jacobian 一般非对称。

**来源：** 平衡/虚功与局部 Galerkin 闭合。  
**实现：** `CaseModel.assemble`。  
**证据：** 每个 `MATRIX_SNAPSHOTS/*.npz` 中的 `R`。

## 10. Jacobian 的25类块与载荷导数

\[
\mathbf K=\frac{\partial\mathbf R}{\partial\mathbf q},\qquad
\mathbf R_\lambda=\frac{\partial\mathbf R}{\partial\lambda}.
\]

按五组未知量形成 \(5\times5=25\) 类块：行/列均依次为
\((u,v,\eta,A^+,A^-)\)。

| 残量行 \ 未知量列 | \(u\) | \(v\) | \(\eta\) | \(A^+\) | \(A^-\) |
|---|---|---|---|---|---|
| \(R_u\) | 01 \(K_{uu}\) | 02 \(K_{uv}\) | 03 \(K_{u\eta}\) | 04 \(K_{uA^+}\) | 05 \(K_{uA^-}\) |
| \(R_v\) | 06 \(K_{vu}\) | 07 \(K_{vv}\) | 08 \(K_{v\eta}\) | 09 \(K_{vA^+}\) | 10 \(K_{vA^-}\) |
| \(R_\eta\) | 11 \(K_{\eta u}\) | 12 \(K_{\eta v}\) | 13 \(K_{\eta\eta}\) | 14 \(K_{\eta A^+}\) | 15 \(K_{\eta A^-}\) |
| \(R_{A^+}\) | 16 \(K_{A^+u}\) | 17 \(K_{A^+v}\) | 18 \(K_{A^+\eta}\) | 19 \(K_{A^+A^+}\) | 20 \(K_{A^+A^-}\) |
| \(R_{A^-}\) | 21 \(K_{A^-u}\) | 22 \(K_{A^-v}\) | 23 \(K_{A^-\eta}\) | 24 \(K_{A^-A^+}\) | 25 \(K_{A^-A^-}\) |

理论零块也保留在完整矩阵中。材料切线项
\(\mathbf B^T\mathbf D\mathbf B\) 与 von Kármán 几何二阶项均进入解析 Jacobian。

R03 采用位移路径参数 \(\lambda\) 而非独立外力未知量；因此
\(\lambda\) 通过应变场进入内部虚功，约束反力轴力是其共轭量。
载荷列直接由 \(\mathbf R_\lambda=\partial\mathbf R/\partial\lambda\)
一致线性化得到，不用经验刚度替代。保守材料段可记
\(\Pi(\mathbf q,\lambda)=U(\mathbf q,\lambda)-W_{\mathrm{ext}}(\lambda)\)，
但混合“连续体虚功行—局部 Galerkin 行”不额外宣称为单一对称 Hessian。

**来源：** 一致线性化。  
**实现：** `CaseModel.assemble`。  
**证据：** `MATRIX_SNAPSHOTS/*.npz` 的 `K,R_lambda`；R03 25块中心差分审计。

## 11. Newton、残量缩放与线搜索

载荷控制 Newton：
\[
\mathbf K_k\Delta\mathbf q_k=-\mathbf R_k.
\]

固定行尺度
\[
s_i=\max\left(\max_j|K_{ij}^{(0)}|,1\right),\qquad
\|\mathbf R/\mathbf s\|_\infty\le2\times10^{-8}.
\]

SVD 截断阈值为 \(10^{-12}s_{\max}\)。线搜索
\[
\mathbf q_{k+1}=\mathbf q_k+\alpha\Delta\mathbf q_k,\qquad
\alpha\in\{1,2^{-1},\ldots,2^{-17}\},
\]
只接受缩放残量严格下降且材料状态有效的试算。

**来源：** R03 数值协议。  
**实现：** `_linear_solve`、`_scales`、`newton_fixed_lambda`。  
**证据：** `NEWTON_ITERATIONS.jsonl`、`LINE_SEARCH_TRIALS.jsonl`。

## 12. 载荷控制与伪弧长

载荷步初值 \(5\times10^{-5}\)，范围 \(10^{-7}\) 至 \(2\times10^{-4}\)，增长/缩减 1.45/0.5。弧长尺度
\[
s_q=1\ {\rm mm},\qquad s_\lambda=2\times10^{-4}.
\]

令
\[
\Delta\mathbf z=
\left[(\mathbf q-\mathbf q_n)/s_q,\;(\lambda-\lambda_n)/s_\lambda\right]^T,
\]
切线超平面约束
\[
g=\mathbf t^T\Delta\mathbf z-r=0.
\]

Newton 解增广系统 \([\mathbf R/\mathbf s,g]^T=\mathbf0\)。连续割线方向以相邻切线点积为正定向，不以荷载增减强制方向。

**来源：** R03 完美/峰后路径闭合。  
**实现：** `newton_arc`、`_continue_arc`、`solve_path`。  
**证据：** `STEP_ATTEMPTS.jsonl`、分支连续性 JSONL。

## 13. 完美局部子板分岔

对 \(A_0=0\) 的局部坐标集合 \(p\)，其余坐标为 \(c\)，Schur 凝聚
\[
\mathbf K_{\rm cond}=\mathbf K_{pp}-\mathbf K_{pc}\mathbf K_{cc}^{-1}\mathbf K_{cp}.
\]

当最小实特征值跨零时二分精化临界点，重构完整零模态并按冻结幅值序列对正/负方向确定性播种。若理想塑性材料积分使切线在屈服封顶前不跨零，则保持平凡分支，不人为制造分支。

**来源：** R03 对零缺陷分岔的数学闭合。  
**实现：** `_condensed_perfect`、`_refine_bifurcation`、`_seed_branch`。  
**证据：** `PATH_SUMMARY.json` 的 bifurcations/failures 与 Q9V3L8 局部轨迹。

## 14. 轴力、能量反力与闭合

压缩轴力分项
\[
N_c=-\frac1{a_c}\int_{\Omega_c}\sigma_x\,dV,\qquad
N_s^\pm=-\frac1{a_c}\int_{\Omega_s^\pm}\sigma_x t_s\,dA,
\]
\[
N=N_c+N_s^++N_s^-.
\]

材料能量 \(U\) 通过从零应变到当前应变的保守线积分计算；能量反力
\[
N_E=\frac1{a_c}\frac{U(\lambda+h)-U(\lambda-h)}{2h},
\qquad h=10^{-8}.
\]

闭合误差为 \(|N_E-N|\)，容限
\[
10^{-3}\ {\rm N}+10^{-6}\max(|N_E|,|N|).
\]

**来源：** 虚功—能量共轭检查。  
**实现：** `CaseModel.energy`、`_uhpc_energy_line` 与 R04 accepted-state 后处理。  
**证据：** `ACCEPTED_PATH_POINTS.jsonl`。

## 15. 峰值括区与细化

从接受路径的三点峰值括区出发，进行受限抛物线试算并对称收缩；每轮新点均重新解定 \(\lambda\) 平衡。接受条件：
\[
\Delta\lambda_{\rm bracket}\le10^{-8},\qquad
\frac{|N^{(k)}_{\max}-N^{(k-1)}_{\max}|}{\max(|N^{(k)}_{\max}|,1)}
\le10^{-9}.
\]

**来源：** R03 峰值细化协议。  
**实现：** `_refine_peak_load`。  
**证据：** `PEAK_REFINEMENT_TRACE.jsonl`、`PATH_SUMMARY.json`。

## 16. 积分与模态收敛

积分链：Q0 16×16×7/S8×8；Q1 20×20×9/S10×10；Q2 24×24×11/S12×12；必要时 Q3 28×28×13/S16×16、Q4 32×32×15/S20×20。

模态链：M0=L2/G2，M1=L3/G3，M2=L4/G4，必要时 M3=L5/G5。新增高阶模态在低阶向量中按0参与幅值差，不排除。

同时检查 \(N_u,\lambda_u\)、三项轴力、整体/局部幅值、分支身份、至少4个峰后点和力—能量闭合。

**来源：** R03 收敛协议。  
**实现：** `SOURCE_SNAPSHOT_R04/run_formal.py`。  
**证据：** R03 `convergence.json` 与 R04 每个层级的完整目录。

## 17. 分支连续性诊断

相邻接受点计算
\[
\|\Delta q\|_2,\quad \|\Delta q/s_q\|_2,\quad
\Delta\eta_{11},
\]
整体中心总挠度、局部幅值最大变化、预测点距离、前一点距离及整体模态相关系数。\(|\Delta\eta_{11}|>1\) mm 至少标记 `LARGE_STATE_JUMP`。诊断不改变 R03 结果。

**来源：** R04 只读诊断要求。  
**实现：** `run_full_trace.py::branch_continuity`。  
**证据：** `BRANCH_CONTINUITY_TRACE.jsonl` 与 `02_BRANCH_CONTINUITY_AUDIT_R04.md`。

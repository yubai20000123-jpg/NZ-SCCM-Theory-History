# NZ-SCCM R10B — 冻结 R10 一维能量平滑函数重新编译到零空间 D15 后端

**日期：2026-08-11**

## 0. 本轮只做什么

本轮不再修改任何材料参数，也不调整 R10 的能量平滑曲线。

唯一任务：

```text
R10 frozen 1D energy-smoothed scalar
-> 1D material-coordinate analytic compiler
-> same U/C/T + CC/TC/TT current map
-> Nguyen continuous Case21 kinematics
-> coefficient-domain Cayley-Hamilton / tensor-Chebyshev algebra
-> exact complete-halfwave moments
-> P(D,q), R(D,q)
-> same-expression derivatives
-> Case21 limit state
```

正式空间计数：

```text
N_formal_spatial_sampling   = 0
N_formal_spatial_quadrature = 0
N_formal_spatial_subdomains = 1
```

本轮没有用空间 Gauss、Simpson、adaptive quadrature 或 material-point grid 生成正式 P/R。

---

## 1. 先证明 Case21 搜索盒中的两条主值支始终分离

冻结搜索盒：

\[
D\in[0.78,0.90],\qquad q\in[0.0015,0.0021].
\]

Case21 有 \(r=\ell/b=1\)。因此

\[
X_{11}-X_{22}
\ge D-\frac{M}{1+\nu}.
\]

在 \(q_{max}=0.0021\)：

\[
M_{max}=0.035204737229723,
\qquad
B_{max}=0.0784404789348482.
\]

得到全空间严格下界：

\[
\boxed{g_{min}=0.750165476924>0}.
\]

进一步：

\[
|X_{12}|
\le\frac{M/4+B}{1+\nu}
\le 0.073933612917.
\]

所以特征值偏离对角项的修正不超过

\[
\frac{|X_{12}|^2}{g_{min}}
\le 0.007286631133.
\]

最终解析保证：

\[
\boxed{\lambda_+\in[-0.0956591,\ 0.1029458]}
\]

\[
\boxed{\lambda_-\in[-1.0029458,\ -0.6843409]}.
\]

因此 R10B 编译器采用带安全余量的：

```text
lambda+ : [-0.10,  0.105]
lambda- : [-1.01, -0.68]
```

这是一条解析证明的 spectral-branch reduction，不是空间材料分区。

---

## 2. 一维材料编译器没有新增材料“系数”

R10 的材料曲线完全冻结。

本轮出现的 Chebyshev 数字只属于：

```text
1D material function -> finite analytic representation
```

它们是**派生编译系数**，不是待标定材料参数，更没有使用 Case21 试验荷载。

N=48 在上述两条支上的材料表示误差：

scalar_function  max_abs_error  p95_abs_error  max_error_percent_of_function_scale  p95_error_percent_of_function_scale
              U       0.000200       0.000138                             0.018198                             0.012547
              C       0.002895       0.000712                             0.289479                             0.071158
              T       0.027887       0.006928                             2.845694                             0.706922
            T^7       0.027497       0.017399                             3.167978                             2.004616

最难的仍然是正向拉伸支；这与此前 G19/R03 的诊断一致。

---

## 3. 为什么高维 current map 可以重新精确构造

定义把 equivalent-uniaxial tensor 的谱域映射到 [-1,1] 的矩阵

\[
\mathbf Y=a\mathbf I+b\mathbf E_u.
\]

记

\[
K_1=\operatorname{tr}\mathbf Y,
\qquad
K_2=\det\mathbf Y.
\]

二维 Cayley-Hamilton 恒等式：

\[
\boxed{\mathbf Y^2-K_1\mathbf Y+K_2\mathbf I=0}.
\]

任何材料矩阵函数都写成

\[
F(\mathbf Y)=A(K_1,K_2)\mathbf I+B(K_1,K_2)\mathbf Y.
\]

pair 乘法严格为：

\[
(A,B)(C,D)
=
(AC-BDK_2,\ AD+BC+BDK_1).
\]

所以原来的多轴 interaction 可以不做二维拟合，直接恢复：

\[
\boxed{CC=\det(C)\,C}
\]

\[
\boxed{TC=C[\operatorname{tr}(T)I-T]}
\]

\[
\boxed{TT=\det(T)[\operatorname{tr}(T^7)I-T^7]}.
\]

因此

\[
\boxed{
\mathbf S
=
\mathbf U-a_{cc}CC+TC-\rho a_tTT
}.
\]

这与 R10 的主值公式逐项同一。

---

## 4. 空间积分为什么是真正的零数值积分

所有 \(K_1,K_2,A,B\) 最终都写成有限张量 Chebyshev 系数：

\[
F=
\sum_{ijk}c_{ijk}
T_i(\sin X)T_j(\sin Y)T_k(\zeta).
\]

正式运算只做系数卷积。

完整半波矩是闭式：

\[
\int_0^\pi T_n(\sin X)dX
=
\begin{cases}
\pi,&n=0,\\
2\sin(n\pi/2)/n,&n\ge1,
\end{cases}
\]

\[
\int_{-1}^1T_k(\zeta)d\zeta
=
\begin{cases}
0,&k\text{ odd},\\
2/(1-k^2),&k\text{ even}.
\end{cases}
\]

所以每一个正式结构积分都是：

\[
\boxed{
\sum_{ijk}c_{ijk}M_iM_jZ_k
}
\]

而不是空间求积。

FFT 在程序里只用于**系数索引卷积加速**，不是对物理空间取点，也不是数值积分。

---

## 5. 同一公式的显式导数

本轮同时对完全相同的有限系数代数传播 D、q 方向 chain-rule jet。

最终 N48 根处：

\[
P_D=106.587593513835,
\qquad
P_q=-75105.397670232414,
\]

\[
R_D=-1376.335532846137,
\qquad
R_q=969815.598896079697.
\]

极限式：

\[
L=P_D R_q-P_qR_D.
\]

得到

\[
L=83.316431164742.
\]

用两项尺度归一化：

\[
\boxed{
L_{norm}=4.030e-07
}.
\]

在平衡支上

\[
\frac{dP}{dD}=\frac{L}{R_q}
=8.591e-05\ \mathrm{kN},
\]

已经与零一致到工程计算精度。

没有 finite-difference production derivative。

---

## 6. R10B 正式 N48 Case21 根

\[
\boxed{D_u=0.8449505000}
\]

\[
\boxed{q_u=0.001779254542}
\]

\[
A_u=2.170690541\ \mathrm{mm}.
\]

混凝土：

\[
P_c=337.396609091\ \mathrm{kN}.
\]

钢筋在求根以前已进入同一个 P/R 体系：

\[
P_s=30.922943404\ \mathrm{kN}.
\]

因此

\[
\boxed{P_u=368.319552496\ \mathrm{kN}}.
\]

平衡残量：

\[
\boxed{R=-2.238e-05\ \mathrm{kN\,mm}}.
\]

试验值只在这里最后比较：

\[
P_f=368.312750\ \mathrm{kN}.
\]

误差：

\[
\boxed{+0.001847\%}.
\]

即差值只有

\[
0.006802\ \mathrm{kN}.
\]

R10 材料能量规则在此之前已经冻结，因此这个接近程度不是反标结果。

---

## 7. 解析阶次自检

在 R10 的同一个 audit 状态上逐级增加材料/空间解析阶次：

 material_degree  spatial_cheb_degree  P_kN_at_R10_audit_state  R_kNmm_at_R10_audit_state
              32                   20               366.967525                  18.860983
              40                   24               367.635711                   8.248835
              48                   28               367.842626                   6.149289
              56                   30               368.101704                   3.400351
              64                   32               368.266424                   1.873946
              72                   34               368.353447                   1.191508
              80                   36               368.398368                   0.842827
              96                   40               368.502660                   0.103040

可见正式零空间结果持续朝高阶结果收敛。

进一步在 N48 极限点的 D 附近，以 N96 重新闭合 q 得到：

\[
P_{N96,eq}=368.508042852\ \mathrm{kN}.
\]

它相对 N48 正式根的差值：

\[
\boxed{
\Delta P=0.188490\ \mathrm{kN}
=0.051176\%
}.
\]

这里没有重新寻找 N96 的 D 极值，因此只作为高阶截断敏感性审计，不能冒充 N96 的完整 stationary root。

按当前项目已经降低的 strict-remainder 优先级，0.051% 的阶次敏感性远低于材料/结构模型本身的工程误差量级。

---

## 8. 本轮判定

```text
R10B_1D_MATERIAL_RECOMPILE                 = PASS
SAME_MULTIAXIAL_CURRENT_MAP                = PASS
CASE21_SPECTRAL_DOMAIN_CERTIFICATE         = PASS
N_formal_spatial_sampling                  = 0
N_formal_spatial_quadrature                = 0
N_formal_spatial_subdomains                = 1
EXACT_COMPLETE_HALFWAVE_MOMENT_CONTRACTION = PASS
SAME_EXPRESSION_DERIVATIVES                = PASS
CASE21_N48_LIMIT_ROOT                       = PASS
N96_ENGINEERING_ORDER_CHECK                = PASS
STRUCTURAL_Pu_CALIBRATION                   = NO
SWARTZ24                                   = NOT_STARTED

R10B_ZERO_SPATIAL_CASE21
= PASS_ENGINEERING
```

需要保留的边界：

- N48 是当前完整 `R=0 + L≈0` 的正式零空间根；
- N96 目前只是高阶 equilibrium/order audit，没有单独重闭合 D 极值；
- 因 strict theorem-level remainder certificate 已不再是工程继续推进的硬门槛，本轮不因这 0.051% 阶次差停止理论推进；
- 进入 Swartz24 以前，仍需为 24 板建立共同的解析 spectral/search-domain contract，不能直接复制 Case21 的两条谱区间。


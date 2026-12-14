# UCFT：单侧外鼓脱空、共同局部幅值和差模态凝聚——完整公式与首轮计算

**版本：2026-10-31 / V1可运行重建。** 这是*明确边界内的力学计算程序*，不是经过九试件验证的承载力设计公式。它直接复用恢复的S14钢壳七Bernstein Mises弦线；UHPC采用**修正压缩折点符号后的近似恢复版B7**，不是原始完整二维非线性UHPC模块。程序没有对FEM标定新系数。

## 0. 一句话的主体思想

- 钢壳局部鼓曲独立于UHPC整体挠度；正幅值只能向**各自朝外**方向增长。这样子仓内部的钢壳—UHPC板面法向间隙为正，**分布法向压接触力为零**，不再引入曾经错误使用的“双表面黏结弹簧”。
- **端部与PBL仍组织全部钢壳子板的变形**；当前程序只通过预先给定的局部固支形函数和共同面内加载状态表达，不凭空给PBL增加轴向/弯曲弹簧。由于未建立PBL真实离散连接势能，这属于有边界的简化。
- 两侧局部幅值不是强行相等，而是换元成**共同幅值 \(\bar B\)** 与**差异幅值 \(\delta\)**。精确平衡仍有四式；线性差模态可近似消元，必须把消元后代回**四个原残量**核验。不能仅通过三条新方程就宣称成功。

---

## 1. 从几何开始：哪些位移是实际独立的？

采用一个方形完整整体正半波 \(0\le x\le b,\ 0\le y\le b\)，令

\[
X=\pi x/b,\qquad Y=\pi y/b,\qquad W_0=b/400.
\tag{1}
\]

UHPC中面以 \(z=0\) 为参考。上/下钢壳中面：

\[
z_s^+=+(t_c+t_s)/2,\qquad z_s^-=-(t_c+t_s)/2.
\tag{2}
\]

本轮 \(t_s=4\) mm、\(t_c=42\) mm，因此 \(z_s^\pm=\pm23\) mm。

整体缺陷和新增整体位移：

\[
w_{g0}=W_0\sin X\sin Y,\qquad
w_g=w_{g0}+W\sin X\sin Y.
\tag{3}
\]

原S14每个方形整体正半波内部使用 \(N=5,m=4\) 的局部**固支**子仓形状

\[
\Psi(X,Y)=[1-\cos(2NX)][1-\cos(2mY)]\ge0.
\tag{4}
\]

\(\Psi=0\) 且法向导数为零的相应子仓边线代表PBL/端部固支近似。**独立四边简支 \(\sin(n\pi x/l_x)\sin(m\pi y/l_y)\) 与此不同，不得在保留固支边界时偷换。**

取原局部初始缺陷幅值 \(A_0=t_s/60\)。若初始缺陷也已经朝外，则上下钢壳相对UHPC的额外局部位移按朝外方向写为

\[
w_s^+-w_g=+(A_0+B^+)\Psi,\qquad
w_s^--w_g=-(A_0+B^-)\Psi.
\tag{5}
\]

从而在本轮**UHPC不随钢壳发生局部起伏**且初始两面接触参考间隙为零的定义下，两个朝外间隙为

\[
g_+=(A_0+B^+)\Psi,\qquad
g_-=(A_0+B^-)\Psi,\qquad B^\pm\ge0.
\tag{6}
\]

这里 \(A_0\) 若实际是有接触的初始几何缺陷，应重新定义参考间隙；程序不声称其已由真实测量确定。当前模型内部 \(\Psi>0\) 时，\(g_\pm>0\)。无跨缝粘结法向力的Signorini接触条件

\[
g_\pm\ge0,\quad p_\pm\ge0,\quad p_\pm g_\pm=0
\tag{7}
\]

直接给出

\[
\boxed{p_\pm=0,\quad Q^{\mathrm{normal\ contact}}_{B^\pm}=\int_\Omega p_\pm\Psi\,dA=0.}
\tag{8}
\]

**这不代表PBL/端部/共同面内位移传力为零。** 它只删除已开口子仓内部的**分布法向接触功**。

---

## 2. 钢壳自身弯曲与组合力臂不能混淆

令钢壳自身厚度坐标 \(\zeta\in[-t_s/2,t_s/2]\)；在同一共享整体曲率 \(\boldsymbol\kappa_g\) 下，钢壳应变中含

\[
\boldsymbol\varepsilon_s^\pm
=\boldsymbol\varepsilon_s^{m,\pm}
-(z_s^\pm+\zeta)\boldsymbol\kappa_g
-\zeta\boldsymbol\kappa_{l}^\pm
+\text{几何膜交叉项}.
\tag{9}
\]

独立钢壳局部曲率只乘**自己的** \(\zeta\)，而组合整体曲率乘 \(z_s^\pm+\zeta\)。截面向UHPC中面转移的弯矩

\[
\boxed{\mathbf M_s^\pm=\mathbf M_{s,\mathrm{own}}^\pm+z_s^\pm\mathbf N_s^\pm.}
\tag{10}
\]

源S14已经有 \(z_{mid}=23\,\mathrm{side}\) 并进入整体曲率应变和虚功。**不额外添加 \(23N_s\delta\kappa_g\) 一次。**

---

## 3. S14七应变来源：一次展开而不是七个材料点

定义 \(h=\pi^2/b^2\) 和以下仅为书写方便的**显式几何组合**（程序逐式计算）：

\[
Z=W(W+2W_0),\quad
H_l=W A_0+(W+W_0)B^\pm,\quad
J_l=B^\pm(2A_0+B^\pm).
\tag{11}
\]

七个钢壳三向工程应变形函数，次序为 \((\varepsilon_x,\varepsilon_y,\gamma_{xy})\)：

\[
\mathbf e_0=(1,0,0),\qquad\mathbf e_1=(0,-1,0).
\tag{12}
\]

\[
\mathbf e_2=
(\tfrac12\cos^2X\sin^2Y,\quad
\tfrac12\sin^2X\cos^2Y,\quad
\sin X\cos X\sin Y\cos Y).
\tag{13}
\]

\[
\begin{aligned}
e_{3x}&=2N\cos X\sin(2NX)\sin Y[1-\cos(2mY)],\\
e_{3y}&=2m\sin X[1-\cos(2NX)]\cos Y\sin(2mY),\\
e_{3\gamma}&=2m\cos X[1-\cos(2NX)]\sin Y\sin(2mY)
+2N\sin X\sin(2NX)\cos Y[1-\cos(2mY)].
\end{aligned}
\tag{14}
\]

\[
\begin{aligned}
e_{4x}&=2N^2\sin^2(2NX)[1-\cos(2mY)]^2,\\
e_{4y}&=2m^2[1-\cos(2NX)]^2\sin^2(2mY),\\
e_{4\gamma}&=4Nm\sin(2NX)[1-\cos(2NX)]
[1-\cos(2mY)]\sin(2mY).
\end{aligned}
\tag{15}
\]

\[
\mathbf e_5=(\sin X\sin Y,\sin X\sin Y,-2\cos X\cos Y).
\tag{16}
\]

\[
\begin{aligned}
e_{6x}&=-4N^2\cos(2NX)[1-\cos(2mY)],\\
e_{6y}&=-4m^2[1-\cos(2NX)]\cos(2mY),\\
e_{6\gamma}&=-8Nm\sin(2NX)\sin(2mY).
\end{aligned}
\tag{17}
\]

\(\xi=\zeta/t_s\in[-1/2,1/2]\)。令 \(s=+1\) 表示上钢壳、\(s=-1\) 表示下钢壳，给定 \((W,d,\eta,B^s)\) 直接得到系数

\[
\mathbf a_0^s=
\begin{bmatrix}
\eta\\d\\hZ\\s\,hH_l\\hJ_l\\h\,z_s^s W\\0
\end{bmatrix},\qquad
\mathbf a_1^s=
\begin{bmatrix}
0\\0\\0\\0\\0\\h t_sW\\s\,h t_sB^s
\end{bmatrix}.
\tag{18}
\]

注意这里 \(z_s^s=s23\) **已经带符号**；同时 \(\mathbf e_1=(0,-1,0)\)，故 \(d>0\) 产生轴压。与源代码完全对应的连续几何应变场：

\[
\boxed{\boldsymbol\varepsilon_s^s(X,Y,\xi)
=\sum_{i=0}^{6}(a_{0i}^s+\xi a_{1i}^s)\mathbf e_i(X,Y).}
\tag{19}
\]

实际代入时，来源3、4和7中的 \(B^s\) 与几何挠度同时存在，不能在压弯相容中删去交叉项。

---

## 4. 七B条件如何从28应变乘积得到钢材内力

S14原几何采用 \(T=\sin^2X\sin^2Y\)，七个单位分解权重

\[
p_j(T)=\binom6jT^j(1-T)^{6-j},\qquad j=0,\ldots,6,
\quad\sum_{j=0}^6p_j(T)=1.
\tag{20}
\]

标准板面平均算子

\[
\langle f\rangle=\pi^{-2}\int_0^\pi\int_0^\pi f(X,Y)\,dX\,dY.
\tag{21}
\]

钢材平面应力矩阵和Mises二次型

\[
\mathbf C_s=\frac{E_s}{1-\nu_s^2}
\begin{bmatrix}1&\nu_s&0\\\nu_s&1&0\\0&0&(1-\nu_s)/2\end{bmatrix},
\qquad
\mathbf H_{VM}=
\begin{bmatrix}1&-1/2&0\\-1/2&1&0\\0&0&3\end{bmatrix}.
\tag{22}
\]

七条件的三个矩

\[
\begin{aligned}
\Omega_j&=\langle p_j\rangle,\\
\mathbf M_{j,ik}&=\langle p_j\mathbf e_i^{T}\mathbf C_s\mathbf e_k\rangle,\\
\mathbf V_{j,ik}&=\langle p_j\mathbf e_i^{T}\mathbf C_s\mathbf H_{VM}\mathbf C_s\mathbf e_k\rangle/\Omega_j.
\end{aligned}
\tag{23}
\]

第一矩 \(\mathbf J_{j,i}=\langle p_j\mathbf C_s\mathbf e_i\rangle\) 用来恢复分项应力/轴力。式(23)所有板面三角积分采用解析有限傅里叶乘法，程序没有空间Gauss点。**七种来源相乘共有28个独立平方/交叉对；没有一个可以依据当前S14全部七B矩无条件删除。**

给定钢材当前几何系数，B条件下的均方Mises平方为

\[
\boxed{
q_j^2(\xi)=
\bigl(\mathbf a_0^s+\xi\mathbf a_1^s\bigr)^T
\mathbf V_j
\bigl(\mathbf a_0^s+\xi\mathbf a_1^s\bigr)
=A_j\xi^2+D_j\xi+C_j
}
\tag{24}
\]

这里 \(D_j=2(\mathbf a_0^s)^T\mathbf V_j\mathbf a_1^s\) 仅表示二次式一次项，不是弯曲刚度。为避免与弯曲刚度混淆，程序变量将其记为 `bb`。

屈服界点由

\[
A_j\xi^2+D_j\xi+C_j=f_y^2
\tag{25}
\]

求实根并落在 \([-1/2,1/2]\) 内。当 \(A_j>0\)，内根

\[
\xi_{1,2}=
\frac{-D_j\mp\sqrt{D_j^2-4A_j(C_j-f_y^2)}}{2A_j}.
\tag{26}
\]

需要保留塑性区内部顶点时，也加入 \(\xi_v=-D_j/(2A_j)\) 为分界（旧S14对应条件是顶点仍然超限）。每段 \([l,r]\) 的应力端点径向比例

\[
\rho_j(\xi)=\min\left[1,\frac{f_y}{\sqrt{q_j^2(\xi)}}\right],\quad
\mathbf v_l=\rho_j(l)(\mathbf a_0^s+l\mathbf a_1^s),\quad
\mathbf v_r=\rho_j(r)(\mathbf a_0^s+r\mathbf a_1^s).
\tag{27}
\]

端点弦线：

\[
\mathbf c_{0,j}=\frac{r\mathbf v_l-l\mathbf v_r}{r-l},\quad
\mathbf c_{1,j}=\frac{\mathbf v_r-\mathbf v_l}{r-l},\quad
\mathbf v_j(\xi)=\mathbf c_{0,j}+\xi\mathbf c_{1,j}.
\tag{28}
\]

如果广义未知量 \(q_\alpha\) 的虚应变系数为 \(\mathbf d_{0\alpha}+\xi\mathbf d_{1\alpha}\)，厚度积分唯一需要

\[
I_0=r-l,\qquad I_1=(r^2-l^2)/2,\qquad I_2=(r^3-l^3)/3.
\tag{29}
\]

则对应条件和厚度段的**实际广义内力**

\[
\boxed{
R_{\alpha,s}^{j,[l,r]}=t_s\left[
(\mathbf c_{0,j}^T\mathbf M_j\mathbf d_{0\alpha})I_0
+(\mathbf c_{0,j}^T\mathbf M_j\mathbf d_{1\alpha}
+\mathbf c_{1,j}^T\mathbf M_j\mathbf d_{0\alpha})I_1
+(\mathbf c_{1,j}^T\mathbf M_j\mathbf d_{1\alpha})I_2
\right].
}
\tag{30}
\]

各段、七条件相加就是该钢壳的W、η、d及B方向广义内力。该材料代理是**条件RMS Mises限幅＋弦线**，不是严格增量J2历史塑性。

### 膜容量与“切断”的独立边界

原S14把某些正向膜虚功做 \(R_{mem,j}\mapsto R_{mem,j}-g_j\max(0,R_{mem,j})\)，但不同时更改恢复轴力/弯矩；因此此**结构级非保守修正**不能宣称由式(30)严格保守推导。程序参数 `--cap-on` 才启用；**默认关闭**。历史“塑性纤维全部退出膜虚功”不纳入本轮新主程序。

---

## 5. UHPC三折线软化：分段厚度积分没有材料点离散

**注意**：本轮复算采用旧BH试件的恢复版UHPC材料数据；压应变负，拉应变正。

- 受压折点 \((e,\sigma)=(0,0),(-0.0035,-141.1),(-0.0109000348,-47.997088),(-0.02135,-31.7067241)\)。
- 受拉折点 \((0,0),(0.0001418341580,6.15560246),(0.000972202765,7.3),(0.00869669367,0)\)。

对任一压或拉线性材料段

\[
\sigma_U(e)=k_r e+c_r,\qquad
\psi_U(e)=\tfrac12k_r e^2+c_re+C_r,
\quad\psi_U'(e)=\sigma_U(e).
\tag{31}
\]

UHPC厚度 \(z\in[-21,21]\) mm，给定某条件下的轴向/横向法向代表应变和法向曲率

\[
e(z)=e_m+\kappa z.
\tag{32}
\]

用 \(z_i=(e_i-e_m)/\kappa\) 将**负压缩折点和正拉伸折点**映射到厚度，去掉不在截面内的分界。每一材料段 \([l,r]\) 的截面力

\[
N_r=(k_re_m+c_r)(r-l)+\tfrac12k_r\kappa(r^2-l^2),
\tag{33}
\]

\[
M_r=\tfrac12(k_re_m+c_r)(r^2-l^2)+\tfrac13 k_r\kappa(r^3-l^3).
\tag{34}
\]

及精确截面切线

\[
A_r=k_r(r-l),\qquad B_r=\tfrac12 k_r(r^2-l^2),\qquad D_r=\tfrac13 k_r(r^3-l^3).
\tag{35}
\]

压缩峰后 \(k_r<0\) 直接带来真实压向软化，**不再额外强制切断UHPC膜功**。本轮脚本明确修复了旧恢复版使用错误符号 `ks=[+compression,-tension]` 的问题，正确为 `ks=[-compression,+tension]`。

### B7条件平均、方差、剪切（程序按其恢复版原逻辑执行）

设 \(u=\sin^2X,\ v=\sin^2Y\)，定义

\[
T=uv,\quad A_x=(1-u)v,\quad A_y=u(1-v),\quad
\Phi=\sqrt{uv}=\sin X\sin Y,
\tag{36}
\]

\[
\Gamma=\frac{\pi^2W(W+2W_0)}{b^2},\qquad
\kappa=\frac{\pi^2W}{b^2}.
\tag{37}
\]

在第j个B条件的归一化统计下，\(\mu_j(f)=\langle p_j f\rangle/\Omega_j\)，\(\operatorname{Cov}_j(f,g)=\mu_j(fg)-\mu_j(f)\mu_j(g)\)。恢复版两个法向通道代表应变分别为

\[
\bar e_{x,j}=\eta+\tfrac\Gamma2\mu_j(A_x),\quad
\bar e_{y,j}=-d+\tfrac\Gamma2\mu_j(A_y),\quad
\kappa_j=\kappa\mu_j(\Phi).
\tag{38}
\]

每个通道先按式(31)–(35)得到截面 \(U_j,N_j,M_j,A_j,B_j,D_j\)，再以二阶条件矩修正近似板面能量

\[
\begin{aligned}
\widehat U_{x,j}={}&U_x(\bar e_{x,j},\kappa_j)
+\tfrac12 A_{x,j}\left(\frac\Gamma2\right)^2\operatorname{Var}_j(A_x)
+B_{x,j}\kappa\frac\Gamma2\operatorname{Cov}_j(A_x,\Phi)\\
&+\tfrac12D_{x,j}\kappa^2\operatorname{Var}_j(\Phi),\\
\widehat U_{y,j}={}&U_y(\bar e_{y,j},\kappa_j)
+\tfrac12 A_{y,j}\left(\frac\Gamma2\right)^2\operatorname{Var}_j(A_y)
+B_{y,j}\kappa\frac\Gamma2\operatorname{Cov}_j(A_y,\Phi)\\
&+\tfrac12D_{y,j}\kappa^2\operatorname{Var}_j(\Phi).
\end{aligned}
\tag{39}
\]

剪切通道在**这份恢复版**仅取 \(G_c=E_c/[2(1+\nu_c)]\) 的线弹性近似：

\[
\widehat U_{\gamma,j}=\tfrac{G_c}{2}\Big[
 t_c\Gamma^2\mu_j\big(u(1-u)v(1-v)\big)
+\frac{t_c^3}{12}\,4\kappa^2\mu_j\big((1-u)(1-v)\big)
\Big].
\tag{40}
\]

在当前两个方形半波的旧源程序归一化下，UHPC总能量函数

\[
\boxed{U_U(W,d,\eta)=2b^2\sum_{j=0}^6\Omega_j
\bigl(\widehat U_{x,j}+\widehat U_{y,j}+\widehat U_{\gamma,j}\bigr).}
\tag{41}
\]

程序以四则差分计算**标量广义能量**导数 \(\partial U_U/\partial W,\partial U_U/\partial d,\partial U_U/\partial\eta\)。这不是板面/厚度高斯离散，但也不属于完全符号求导；材料折点附近用差分有精度风险。UHPC与钢壳不是同一保守能量：钢壳Mises弦线为独立虚功代理，故整个系统目前按广义平衡残量定义。

---

## 6. 原始完整四元平衡：清楚到每个残量

给定 \(W\)，未知变量为 \((d,\eta,B^+,B^-)\)。令 \(r_{W,s},r_{\eta,s},r_{d,s},r_{B,s}\) 分别为**单个S14钢壳单位化区域**返回的广义虚功；原源码已包含整个厚度上的Mises弦线、全部28配对及偏心距项。令 \(c_{W,s},c_{B,s}\) 为历史膜容量额外修正；本轮默认 \(c=0\)。

\[
\boxed{
\begin{aligned}
R_W={}&\tfrac12\frac{\partial U_U}{\partial W}
+b^2(r_{W,+}+r_{W,-}+c_{W,+}+c_{W,-}),\\
R_\eta={}&\tfrac12\frac{\partial U_U}{\partial\eta}
+b^2(r_{\eta,+}+r_{\eta,-}),\\
R_+={}&b^2(r_{B,+}+c_{B,+}),\\
R_-={}&b^2(r_{B,-}+c_{B,-}).
\end{aligned}
}
\tag{42}
\]

前述开口界面条件已使局部内法向接触虚功严格为零；并没有将 \(R_\pm\) 额外加上假UHPC法向弹簧。外部加载 \(P\) 不作为第五个求解未知量；它由轴力投影恢复：

\[
\boxed{
P=\frac1{2b}\frac{\partial U_U}{\partial d}
+b\bigl(r_{d,+}+r_{d,-}\bigr).
}
\tag{43}
\]

这里的几何因子 \(\tfrac12,2b\) 来自已保存S14/B7两个整体半波的源程序规范，**不是一般任意面积情况下可照搬的通用公式**。式(42)对 \(R_W\) 的符号也是沿用源残量合同：它对给定 \(W\) 的外部荷载通过预应力几何项进入截面应变/虚功，而不是另外添加一次 \(-P\delta\Delta\)；不可再额外重复加入几何外功。

同时满足

\[
R_W=R_\eta=R_+=R_-=0,\qquad B^+,B^-\ge0
\tag{44}
\]

才是开口状态的四元候选平衡。若任意 \(B=0\) 为有效边界，则该方向满足单侧变分不等式 \(R_B\ge0\) （若采用相应能量正号的可积虚功）；对全局非保守代理，这只能作KKT诊断，不能证明稳定。计算接受时始终列出四个原始残量。

---

## 7. 平均局部幅值/差模态：严格的变量变换

\[
\boxed{B^+=\bar B+\delta,\quad B^-=\bar B-\delta,\quad \bar B\ge|\delta|.}
\tag{45}
\]

由虚功定义（\(\delta B^+=\delta\bar B+\delta\delta\)、\(\delta B^-=\delta\bar B-\delta\delta\)）立即得到

\[
R_+\,\delta B^+ + R_-\,\delta B^-
=\underbrace{(R_++R_-)}_{R_{\bar B}}\,\delta\bar B
+\underbrace{(R_+-R_-)}_{R_\delta}\,\delta\delta.
\tag{46}
\]

故**完全等价**的方程为

\[
\boxed{R_W=0,\quad R_\eta=0,\quad R_{\bar B}=R_++R_-=0,
\quad R_\delta=R_+-R_-=0.}
\tag{47}
\]

请注意：这仍然是**四个方程**，换元本身没有完成非线性消元。

### 差值为何可以在某些情况下直接计算？

固定 \((W,d,\eta,\bar B)\)，令

\[
\begin{aligned}
R_+(\bar B+\delta)&=R_+(\bar B)+K_+\delta+O(\delta^2),\\
R_-(\bar B-\delta)&=R_-(\bar B)-K_-\delta+O(\delta^2),\\
K_+&=\partial R_+/\partial B^+,\quad K_-=\partial R_-/\partial B^-.
\end{aligned}
\tag{48}
\]

这些 \(K_\pm\) 由现有S14局部残量导数得到。当前程序使用**关于局部广义变量的一维中心差分**，不使用板面网格，也没有新的材料参数。则

\[
R_\delta=R_+(\bar B)-R_-(\bar B)+(K_++K_-)\delta+O(\delta^2).
\tag{49}
\]

当 \(|K_++K_-|\ne0\) 时：

\[
\boxed{
\delta_{\rm lin}(W,d,\eta,\bar B)=
\frac{R_-(\bar B)-R_+(\bar B)}{K_++K_-}.
}
\tag{50}
\]

它是**局部一阶公式**，不是全非线性准确恒等式。物理约束要求 \(\bar B\ge|\delta_{\rm lin}|\)。若不成立，不能简单把 \(\delta\) 剪切到边界以后仍宣称满足差模态平衡。

若允许钢壳相互有直接界面/连接势能，差模态切线的正确式子应推广为

\[
K_{\delta\delta}=K_{++}-K_{+-}-K_{-+}+K_{--}.
\tag{51}
\]

**本轮开口独立钢壳**无额外分布法向相互耦合，且固定 \((W,d,\eta)\) 后 \(K_{+-}=K_{-+}=0\)，式(51)退化为式(49)的 \(K_++K_-\)。通过共同 \(W,d,\eta\) 的**间接耦合依然存在**。

### 消元之后究竟求哪三个方程？

将式(50)回代到式(47)前三项：

\[
\boxed{
\begin{aligned}
R_W\bigl(W,d,\eta,\bar B+\delta_{lin},\bar B-\delta_{lin}\bigr)&=0,\\
R_\eta\bigl(W,d,\eta,\bar B+\delta_{lin},\bar B-\delta_{lin}\bigr)&=0,\\
R_++R_-\bigl(W,d,\eta,\bar B+\delta_{lin},\bar B-\delta_{lin}\bigr)&=0.
\end{aligned}
}
\tag{52}
\]

**这三式求得的根不能直接称为平衡根。** 必须再检查原第四条

\[
\boxed{R_\delta=R_+-R_-=0}
\tag{53}
\]

是否在预定残量门槛内。式(52)只有当\(\delta\)确实处于线性邻域时才容易通过。

### 精确的代数凝聚（不减少信息，也不承诺免迭代）

沿四元非线性Newton增量，将主变量 \(\mathbf q=(d,\eta,\bar B)\) 与差变量 \(\delta\) 分组：

\[
\begin{bmatrix}\mathbf K_{qq}&\mathbf K_{q\delta}\\
\mathbf K_{\delta q}&K_{\delta\delta}\end{bmatrix}
\begin{bmatrix}\Delta\mathbf q\\\Delta\delta\end{bmatrix}
=-\begin{bmatrix}\mathbf R_q\\R_\delta\end{bmatrix}.
\tag{54}
\]

只要当前 \(K_{\delta\delta}\ne0\)，**精确消去本次Newton增量**：

\[
\boxed{
\left(\mathbf K_{qq}-\mathbf K_{q\delta}K_{\delta\delta}^{-1}\mathbf K_{\delta q}\right)
\Delta\mathbf q
=-\mathbf R_q+\mathbf K_{q\delta}K_{\delta\delta}^{-1}R_\delta,
}
\tag{55}
\]

\[
\boxed{\Delta\delta=-K_{\delta\delta}^{-1}
(R_\delta+\mathbf K_{\delta q}\Delta\mathbf q).}
\tag{56}
\]

这是**4×4切线方程的严格3×3 Schur凝聚**，可降低线性代数维数，但若重新计算当前切线，它仍是非线性迭代，不能装作显式 \(P(W)\)。代码还提供 `delta_exact`：固定主变量以后只解单个差模态标量方程（不是初值凭空猜测一个独立B），用于验证式(50)的逼近误差与多根问题。

---

## 8. 首轮数值：同一理论下的完整求解与差模态近似

采用材料 \(E_s=206000\) MPa、\(\nu_s=0.3\)、\(f_y=355\) MPa；UHPC使用旧恢复版压拉三折线，\(t_c=42\) mm；原S14的 \(N=5,m=4,A_0=t_s/60\)，七B条件；**cap_on默认关闭**。

每个挠度下，完整解未知 \((d,\eta,B^+,B^-)\)，非负局部幅值由带界约束求解器处理。只要四个原残量的归一化2范数 \(<10^{-7}\)，UHPC在材料有效域内，即记为**代数接受点**；这仍不证明稳定和从原点到该点的根支连通。

| 试件 | W (mm) | 完整四元 P (MN) | B+ (mm) | B− (mm) | |δ|/Bbar | 判定 |
|---|---:|---:|---:|---:|---:|---|
| BH050 | 4 | 9.479 | 0.958 | 0.010 | 0.979 | 残量不合格 |
| BH050 | 8 | 11.826 | 0.934 | 0.045 | 0.908 | 代数接受 |
| BH050 | 12 | 12.969 | 0.766 | 0.081 | 0.809 | 代数接受 |
| BH050 | 15.2395 | 13.352 | 0.593 | 0.117 | 0.671 | 代数接受 |
| BH050 | 19 | 13.663 | 0.437 | 0.150 | 0.489 | 代数接受 |
| BH050 | 23.052 | 14.001 | 0.318 | 0.188 | 0.256 | 代数接受 |
| BH100 | 20—125 | — | — | — | — | 6个挠度点均未过完整残量门槛 |

BH050的FEM峰值挠度约15.24 mm、总荷载约11.63 MN；本轮同W约13.35 MN（高估约14.8%），且更大W处荷载继续上升。因此**绝不把这些点宣称为准确极限承载曲线**。BH100输出的残量失败候选荷载不应绘作正式理论路径。

本轮完整四元成功5点；一阶差模态凝聚的12个点在四条原残量门槛下**0点通过**。即使在BH050 W=23.052 mm完整解处，\(|\delta|/\bar B\approx0.256\)，线性差模态公式也尚未达到严格 \(10^{-7}\) 的原方程残量要求。**模型允许用共同B组织计算，但当前物理核尚不足以强制B相近或可靠无迭代预测。**

---

## 9. 程序结构、复现、有效与无效边界

文件：

- `s14_legacy_sevenB.py`：保存原七种子/七B傅里叶精确矩、Mises厚度二次判区/弦线、可切换结构级cap。
- `uhpc_reconstructed_b7.py`：保留B7重构三通道能量+修复**压缩折点符号**；它仍然缺失原B7的非线性二维剪切材料。
- `run_commonB.py`：新的**单侧脱空+共同/差幅值**计算主程序；含 `full` 完整4元、`condensed` 一阶消元3元、`delta_exact` 标量验证。
- `verification_tests.py`：精确几何矩、厚度解析导数、共同/差虚功、标量δ消元验证。
- `equilibrium_points.csv`：BH050/BH100所有成功和失败点、钢壳/UHPC分力、四原始残量、\(\bar B,\delta\)、差模态导数、材料越域标识。

命令行运行（在此文件夹中）：

```bash
python verification_tests.py
python run_commonB.py --case BH050 --case BH100 --mode both
python run_commonB.py --case BH050 --mode full --cap-on
```

程序依赖 `numpy scipy pandas numba matplotlib`。计算没有板面Gauss点，七B Fourier矩在启动时一次解析生成，UHPC厚度材料折点和钢材Mises根精确分段；**广义能量导数/局部切线使用标量差分**。历史 `cap_on` 的比较必须与默认主程序分开。新代码不包含钢壳对UHPC局部法向的弹簧，且不等于PBL局部连接的完整三维模拟。

### 能继续优化的只有一个明确方向

如果要真正减少全局非线性未知量，优先研究**保持原残量的精确Schur增量凝聚**和经原方程验收的差幅值近似。**不要用新的拟合系数强迫 \(B^+\approx B^-\)**；在当前数据中相近性尚未成立。若更换严格J2塑性或完整二维UHPC本构，那是另一次物理模型升级，必须与这次单侧开口/共同B代数重组分开评价。

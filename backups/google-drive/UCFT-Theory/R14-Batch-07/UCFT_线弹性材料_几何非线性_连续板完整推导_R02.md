# UCFT 连续组合板：纯线弹性材料 + von Kármán 几何非线性 R02

## 0. 理论身份及不能越过的边界

对象：整块连续 UHPC 中板 + 上下钢壳整面多波 + 张宁式等效 PBL 线弹簧。周思铭的整体弹性稳定骨架作线性回归；云露的单侧大挠度函数作钢壳局部试探函数；张宁连续弹簧只作用于相对局部鼓曲。完整耦合为本项目新建立的 Ritz 近似，并非三篇论文现成合并公式。

- 材料：UHPC 和钢壳都为**可恢复线弹性平面应力**，不考虑屈服、软化和材料非线性。
- 运动学：Kirchhoff–Love 横截面线性厚度应变，von Kármán 中面大挠度二次项，整个板域连续、无 UHPC 分区。
- 界面：采用公共整体面内坐标，附加钢壳外鼓；不计算接触压力/自由滑移/法向真实接触区。
- PBL：仅线弹性局部支承，无独立钢肋轴力；张宁论文还含加劲肋独立弯曲能，本稿未启用该部分。
- 约束：上、下局部外鼓幅值 A_+,A_-≥0。外边界零位移的余弦局部试探函数不自动满足简支边界精确弯矩自然条件。
- 给定端缩 Δ>0，是位移控制。变形能 U 总量为应变势能和弹簧势能；**在固定 Δ 的驻值问题中不写 −PΔ**，P 事后由 ∂U_red/∂Δ 计算。若用载荷控制才用 U−PΔ。

## 1. 几何与精确导数

整板 0≤x≤a，0≤y≤b，UHPC −t_c/2≤z≤t_c/2，上、下钢壳中面 z_s=±(t_c+t_s)/2，钢材本体 ζ∈[−t_s/2,t_s/2]。

令 α=π/a，β=π/b；整体 φ=sin(αx)sin(βy)，初始整体缺陷 W0φ，加载新增 Wφ。上、下钢壳的 Ψ_s=[1−cos(2m_sαx)][1−cos(2n_sβy)]（m_s,n_s 正整数，任意取），钢壳新增局部 ±A_sΨ_s；UHPC 只有连续整体位移。

\[w_{c,t}=(W_0+W)\phi,\quad w_{+,t}=(W_0+W)\phi+A_+\Psi_+,\quad w_{-,t}=(W_0+W)\phi-A_-\Psi_- .\]

面内 u=−Δx/a+U sin(2αx)sin(βy)；v=V0(y−b/2)+V sin(αx)sin(2βy)。

\[\begin{aligned}
\phi_x&=\alpha\cos(\alpha x)\sin(\beta y),&\phi_y&=\beta\sin(\alpha x)\cos(\beta y),\\
\phi_{xx}&=-\alpha^2\phi,&\phi_{yy}&=-\beta^2\phi,&\phi_{xy}&=\alpha\beta\cos(\alpha x)\cos(\beta y).
\end{aligned}\]

对每侧 k_s=2m_sα, l_s=2n_sβ：
\[\begin{aligned}
\Psi_{s,x}&=k_s\sin(k_sx)(1-\cos(l_sy)),\\
\Psi_{s,y}&=l_s(1-\cos(k_sx))\sin(l_sy),\\
\Psi_{s,xx}&=k_s^2\cos(k_sx)(1-\cos(l_sy)),\\
\Psi_{s,yy}&=l_s^2(1-\cos(k_sx))\cos(l_sy),\\
\Psi_{s,xy}&=k_sl_s\sin(k_sx)\sin(l_sy).
\end{aligned}\]

\[\begin{aligned}
u_x&=-\Delta/a+2\alpha U\cos(2\alpha x)\sin(\beta y),\\
u_y&=\beta U\sin(2\alpha x)\cos(\beta y),\\
v_x&=\alpha V\cos(\alpha x)\sin(2\beta y),\\
v_y&=V_0+2\beta V\sin(\alpha x)\cos(2\beta y).
\end{aligned}\]

## 2. 所有应变：无预先指定钢壳波数

每点拉应力、拉应变为正，工程剪应变 γxy=u_y+v_x+w_xw_y，初始应力零构形的梯度平方须扣除。

定义本节仅三个按字面展开的多项式组合：Q=W²+2W0W；H=W+W0；各侧 s=+1/−1。

UHPC 中面：
\[\begin{aligned}
e_{xc}&=-\Delta/a+2\alpha U\cos2\alpha x\sin\beta y+\frac{Q\alpha^2}{2}\cos^2\alpha x\sin^2\beta y,\\
e_{yc}&=V_0+2\beta V\sin\alpha x\cos2\beta y+\frac{Q\beta^2}{2}\sin^2\alpha x\cos^2\beta y,\\
g_c&=\beta U\sin2\alpha x\cos\beta y+\alpha V\cos\alpha x\sin2\beta y+Q\alpha\beta\cos\alpha x\sin\alpha x\sin\beta y\cos\beta y.
\end{aligned}\]

整体新增曲率（第三个分量为 2κxy 的功共轭形式）：
\[\boldsymbol\kappa_g=W\begin{bmatrix}\alpha^2\phi\\\beta^2\phi\\-2\alpha\beta\cos\alpha x\cos\beta y\end{bmatrix}.\]

UHPC 三维板内点： εxc(z)=exc+zκgx；εyc(z)=eyc+zκgy；γc(z)=gc+zκgγ。

钢壳 s=+1/−1 处：
\[\begin{aligned}
e_{xs}&=e_{xc}+\frac{A_s^2}{2}\Psi_{s,x}^2+sHA_s\phi_x\Psi_{s,x}+z_s\kappa_{gx},\\
e_{ys}&=e_{yc}+\frac{A_s^2}{2}\Psi_{s,y}^2+sHA_s\phi_y\Psi_{s,y}+z_s\kappa_{gy},\\
g_s&=g_c+A_s^2\Psi_{s,x}\Psi_{s,y}+sHA_s(\phi_x\Psi_{s,y}+\phi_y\Psi_{s,x})+z_s\kappa_{g\gamma}.
\end{aligned}\]

钢壳本身厚度曲率：
\[\boldsymbol\kappa_s=\boldsymbol\kappa_g+sA_s\begin{bmatrix}-\Psi_{s,xx}\\-\Psi_{s,yy}\\-2\Psi_{s,xy}\end{bmatrix}.\]

钢壳任一材料点：εxs(ζ)=exs+ζκsx；εys(ζ)=eys+ζκsy；γs(ζ)=gs+ζκsγ。

## 3. 线弹性材料与厚度解析积分

每种 j∈{c,s} 有
\[\sigma_x=\frac{E_j}{1-\nu_j^2}(\varepsilon_x+\nu_j\varepsilon_y),\quad\sigma_y=\frac{E_j}{1-\nu_j^2}(\varepsilon_y+\nu_j\varepsilon_x),\quad\tau=\frac{E_j}{2(1+\nu_j)}\gamma.\]

令 C_j=E_jt_j/(1−ν_j²)，G_j=E_jt_j/[2(1+ν_j)]，D_j=E_jt_j³/[12(1−ν_j²)]。全部为物理膜刚度、剪切膜刚度、弯曲刚度，不是材料修正系数。

UHPC 膜能：
\[U_{mc}=\frac{C_c}{2}\int_0^a\int_0^b[e_{xc}^2+e_{yc}^2+2\nu_c e_{xc}e_{yc}+\frac{1-\nu_c}{2}g_c^2]\,dy\,dx.\]

UHPC 弯曲能：
\[U_{bc}=\frac{D_c}{2}\int_0^a\int_0^b[\kappa_{gx}^2+\kappa_{gy}^2+2\nu_c\kappa_{gx}\kappa_{gy}+\frac{1-\nu_c}{2}\kappa_{g\gamma}^2]dy\,dx.\]

每侧钢壳（**e_s 内已经包括偏心 z_sκg**）：
\[U_{ms}=\frac{C_s}{2}\int_0^a\int_0^b[e_{xs}^2+e_{ys}^2+2\nu_s e_{xs}e_{ys}+\frac{1-\nu_s}{2}g_s^2]dy\,dx.\]
\[U_{bs}=\frac{D_s}{2}\int_0^a\int_0^b[\kappa_{sx}^2+\kappa_{sy}^2+2\nu_s\kappa_{sx}\kappa_{sy}+\frac{1-\nu_s}{2}\kappa_{s\gamma}^2]dy\,dx.\]

横截面中面偏心能不能再另外加入一遍 z_s²Et 的“整体钢壳弯曲刚度”，因为它已经处在 U_ms 的 e_s 平方项里；UHPC 的 z 厚度项已在 U_bc 里。

## 4. PBL 弹性支承精确积分及弹性弯曲能精确积分

第 j 条沿 x 轴的 PBL 连续支承位于 y=yj。它约束钢壳相对整体板而不是外部地面：
\[U_{PBL,s}=\frac12\sum_j \eta_jc_j\int_0^a(sA_s\Psi_s(x,y_j))^2dx,\quad c_j=k_{pj}/d_j.\]

对任意正整数 m：∫0^a(1−cos(2mπx/a))²dx=3a/2，所以
\[U_{PBL,s}=\frac{3aA_s^2}{4}\sum_j\eta_jc_j[1-\cos(2n_s\pi y_j/b)]^2.\]
\[\partial U_{PBL,s}/\partial A_s=\frac{3aA_s}{2}\sum_j\eta_jc_j[1-\cos(2n_s\pi y_j/b)]^2.\]

单条中心支承 yj=b/2：n 为奇数时 U_PBL=3ηcaA²；n 为偶数时 U_PBL=0。

整面钢壳的弹性弯曲能：
\[\begin{aligned}U_{bs}={}&\frac{D_sabW^2}{8}(\alpha^2+\beta^2)^2\\
&+sD_sWA_s\frac{64m_s^2n_s^2ab}{\pi^2(4m_s^2-1)(4n_s^2-1)}(\alpha^2+\beta^2)^2\\
&+\frac{D_sabA_s^2}{8}(3k_s^4+2k_s^2l_s^2+3l_s^4).
\end{aligned}\]

UHPC 弯曲能：U_bc = Dc abW²(α²+β²)²/8。

张宁式(8)回归：若只单独分析外压刚性基底上的钢板（此时没有组合板整体 W、UHPC 能量和共享面内自由度），取 m=n=1 且一个中心 PBL，得到
\[\sigma_{cr}=k\pi^2D_s/(b^2t_s),\quad k=\frac23[6/\beta_l^2+6\beta_l^2+3\gamma_p\beta_l^2+4],\quad\beta_l=a/b,\gamma_p=\eta cb^3/(\pi^4D_s).\]

这一回归不是把张宁的孤立钢板临界应力直接代作整块 UCFT 的极限承载力。

## 5. 完整六个虚功方程

面内膜力：每 j=c,+,− 分别计算
\[N_{xj}=C_j(e_{xj}+\nu_je_{yj}),\quad N_{yj}=C_j(e_{yj}+\nu_je_{xj}),\quad N_{xyj}=G_j g_j.\]

弯矩：每 j=c,+,− 分别计算
\[M_{xj}=D_j(\kappa_{xj}+\nu_j\kappa_{yj}),\quad M_{yj}=D_j(\kappa_{yj}+\nu_j\kappa_{xj}),\quad M_{xyj}=D_j(1-\nu_j)\kappa_{\gamma j}/2.\]

功项 Mx δκx+My δκy+Mxy δκγ。

面内 R_U=0：
\[\int_0^a\int_0^b[2\alpha\cos2\alpha x\sin\beta y(N_{xc}+N_{x+}+N_{x-})+\beta\sin2\alpha x\cos\beta y(N_{xyc}+N_{xy+}+N_{xy-})]dy dx=0.\]

横向均匀 R_V0=0：
\[\int_0^a\int_0^b[N_{yc}+N_{y+}+N_{y-}]dy dx=0.\]

R_V=0：
\[\int_0^a\int_0^b[2\beta\sin\alpha x\cos2\beta y(N_{yc}+N_{y+}+N_{y-})+\alpha\cos\alpha x\sin2\beta y(N_{xyc}+N_{xy+}+N_{xy-})]dy dx=0.\]

令 φx、φy、Ψsx、Ψsy 为第1节全部已展开三角表达，H=W+W0；则整体 R_W=0 全部项为
\[\begin{aligned}
R_W={}&\int_\Omega [N_{xc}H\phi_x^2+N_{yc}H\phi_y^2+2N_{xyc}H\phi_x\phi_y\\
&+M_{xc}\alpha^2\phi+M_{yc}\beta^2\phi-2M_{xyc}\alpha\beta\cos\alpha x\cos\beta y]d\Omega\\
&+\sum_{s=\pm1}\int_\Omega\Big\{N_{xs}[H\phi_x^2+sA_s\phi_x\Psi_{s,x}+z_s\alpha^2\phi]\\
&+N_{ys}[H\phi_y^2+sA_s\phi_y\Psi_{s,y}+z_s\beta^2\phi]\\
&+N_{xys}[2H\phi_x\phi_y+sA_s(\phi_x\Psi_{s,y}+\phi_y\Psi_{s,x})-2z_s\alpha\beta\cos\alpha x\cos\beta y]\\
&+M_{xs}\alpha^2\phi+M_{ys}\beta^2\phi-2M_{xys}\alpha\beta\cos\alpha x\cos\beta y\Big\}d\Omega=0.
\end{aligned}\]

每侧 R_As 为
\[\begin{aligned}
R_{A_s}={}&\int_\Omega\{N_{xs}[A_s\Psi_{s,x}^2+sH\phi_x\Psi_{s,x}]\\
&+N_{ys}[A_s\Psi_{s,y}^2+sH\phi_y\Psi_{s,y}]\\
&+N_{xys}[2A_s\Psi_{s,x}\Psi_{s,y}+sH(\phi_x\Psi_{s,y}+\phi_y\Psi_{s,x})]\\
&-sM_{xs}\Psi_{s,xx}-sM_{ys}\Psi_{s,yy}-2sM_{xys}\Psi_{s,xy}\}\,d\Omega\\
&+\frac{3aA_s}{2}\sum_j\eta_jc_j[1-\cos(2n_s\pi y_j/b)]^2.
\end{aligned}\]

**单侧约束 KKT**：A_s>0 ⇒ R_As=0；A_s=0 ⇒ R_As≥0，不能强制所有六个 R=0。若 W 也被指定为正向幅值，W 的边界需相同处理。

## 6. 三个面内变量精确解析凝聚

令 CΣ=Cc+2Cs，GΣ=Gc+2Gs，BΣ=νcCc+2νsCs。

由于每个 e 的 U,V0,V 均只一次，材料能量对它们为二次多项式；而几何变量 W,A± 最高进入二次。因此在给定 Δ,W,A± 后：
\[\begin{bmatrix}K_{UU}&0&K_{UV}\\0&K_{00}&0\\K_{UV}&0&K_{VV}\end{bmatrix}\begin{bmatrix}U\\V_0\\V\end{bmatrix}+\begin{bmatrix}f_U\\f_0\\f_V\end{bmatrix}=\mathbf 0.\]

全部常刚度系数已直接解析积分：
\[\begin{aligned}
K_{UU}&=ab(C_\Sigma\alpha^2+G_\Sigma\beta^2/4),\\
K_{00}&=ab C_\Sigma,\\
K_{VV}&=ab(C_\Sigma\beta^2+G_\Sigma\alpha^2/4),\\
K_{UV}&=\frac{16ab\alpha\beta}{9\pi^2}(B_\Sigma+G_\Sigma).
\end{aligned}\]

f_U,f_0,f_V 由令 U=V0=V=0 时的第5节三个残量直接获得；全部是给定 Δ,W,A± 的有限二次多项式，解析积分方法见下一节，**绝不进行空间采样**。

令 D0=K_UU K_VV−K_UV²>0，则
\[U=-(K_{VV}f_U-K_{UV}f_V)/D_0,\quad V=-(K_{UU}f_V-K_{UV}f_U)/D_0,\quad V_0=-f_0/K_{00}.\]

将三个表达代回 R_W,R_A+,R_A−，得到三个最高三次的代数驻值方程及两个单侧约束。可用精确代数根、非线性求解或能量极小化求当前状态；不存在对三维非线性代数方程可普遍保证非迭代根式求解的数学保证。

## 7. 无任何板面网格的完整精确三角积分后端

设 θ=πx/a, ϕ=πy/b。每个应变/曲率分量都可以被**有限次**欧拉公式的乘加表示为 exp[i(jθ+kϕ)] 的有限线性组合；系数可为复数，但最后结果为实数。

每个频率因子的一维积分：
\[I(0)=\pi,\quad I(q)=0 \ \text{当 }q\ne0\text{ 为偶整数},\quad I(q)=2i/q\ \text{当 }q\text{ 为奇整数}.\]

于是两个有限多项式 F(θ,ϕ)、G(θ,ϕ) 的全域乘积积分为
\[\int_\Omega FG\,d\Omega=\frac{ab}{\pi^2}\sum_{(j,k)\in\mathrm{freq}F}\sum_{(r,s)\in\mathrm{freq}G}c_{jk}d_{rs}I(j+r)I(k+s).\]

此为**有限整数频率的精确积分恒等式**。这里的和只遍历真实乘积后的有限谐波系数，不代表 Gauss 积分、有限元节点、网格或数值空间离散。

随附 `ucft_geometric_elastic_analytic.py` 用频率字典直接执行这一有限解析积分，包含所有膜—弯、偏心及整体—局部交叉项；没有任何空间积分点。对能量的 W,A± 数值差分和程序残量进行独立验证，得到约10⁻¹⁰的相对一致性，轴向反力和能量对端缩的差分同样一致。

**解析化不等于已把每个 m,n 的三元三次多项式都印成一条篇幅固定的公式**：频率碰撞与奇偶性会改变某些显式系数；源程序逐项生成准确的实际系数。若需固定 m,n 的逐项多项式清单，可以从此后端展开导出，不存在求积分的前置缺口。

## 8. 反力与线性回归

在得到平衡状态后：
\[P(\Delta)=-\frac1a\int_\Omega(N_{xc}+N_{x+}+N_{x-})d\Omega=\frac{dU_{\mathrm{red}}}{d\Delta}.\]

周思铭正交各向异性线性骨架在本稿**x 轴向**的正确坐标转换为：
\[N_{x,cr}(p)=\pi^2\left[D_x\frac{p^2}{a^2}+D_y\frac{a^2}{p^2b^4}+\frac{2(D_{xy}+D_\mu)}{b^2}\right].\]

原论文的纵向轴线与本稿的符号习惯不同，不能把 Dx,Dy 原样搬入上一版写反的表达。若已经逐材料截面体积分，不能将周思铭的等效弯曲能再独立叠加一次。

**没有材料软化时**，几何非线性可能表现为屈曲、后屈曲膜拉力与分支跳跃；不能预设会出现真实 UHPC/钢壳峰后损伤意义上的连续卸载段。弹性数学能量最小状态也不能简单认定为位移控制下实际可达到的 connected branch。

## 9. 九试件纯线弹性几何非线性：数值演示的严格身份

材料 Es=206000 MPa，νs=0.30，ts=4mm；Ec=43400 MPa，νc=0.20，tc=42mm。九件 b=250,500,1000,1600,2500,3000,3500,4250,5000mm，a=2b。整体 W0=b/400。**这些是演示采用的项目既有输入，不等于真实试件已逐个校对完成的唯一基准**。

由于还缺每件真实 PBL 刚度与布置，演示额外假定：每一侧一条中心 PBL，张宁无量纲 γp=1、整体 p=1、局部 m=2,n=1；钢壳局部初缺陷为0。对每个平均应变 λ=0.00025,0.0005,0.00075,0.001，固定 Δ=λa，解析积分+面内显式凝聚，再求 W,A± 的**能量最低的约束平衡点候选**。这一演示不是九试件正式拟合，也不是逐状态 connected-branch 验证，更不能据此断言 Pu。

数值结果见 `UCFT_线弹性几何非线性九件演示_假设中心PBL_gamma1.csv`。

BH100, λ=0.001, Δ=10mm 的演示状态：W=22.7012519235mm，A+=9.9578089731mm，A−=20.3873523287mm；U=0.0087186323mm，V0=0.000117242717，V=−0.0347179546mm；P_UHPC=9.0428386871MN，P_TOP=3.4829116227MN，P_BOTTOM=3.4011636126MN，合计 P=15.9269139223MN。

该点 UHPC 膜能 44,508,557.04 Nmm、弯曲能 218,929.48 Nmm；TOP 膜能 18,031,698.38、弯曲能17,789.08 Nmm；BOTTOM 膜能17,117,681.58、弯曲能59,593.79 Nmm；PBL 能14,530.33 Nmm，总能79,968,779.69 Nmm。

BH100 面内凝聚的 K（单位按变量量纲分别为 N/mm 或 N·mm）：
\[K_{UU}=25{,}182{,}715.90,\quad K_{UV}=4{,}118{,}031.75,\quad K_{VV}=74{,}946{,}284.86,\quad K_{00}=1.85486951\times10^{14}.\]

相应归一化面外残量最大约 4.7×10^-8，面内残量与解析消元一致。注意这一数值仅用于核验数学实现，不能与 FEM 在不同端缩状态下的峰值作准确率比较。

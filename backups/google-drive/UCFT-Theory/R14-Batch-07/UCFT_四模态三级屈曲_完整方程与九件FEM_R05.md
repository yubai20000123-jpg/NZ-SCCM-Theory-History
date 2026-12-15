# UCFT 统一几何非线性体系 R05：两整体模态与上下局部模态的三级路径判别

## 原则、坐标及误差边界

本文件承接下述 R03 完整单整体模态解析推导与 R04 九件 FEM 审计，并增加最低两个连续整体模态。在对话正文中也完整展示以下公式，本文件只是备份。所有公式为本项目组合模型的新推导，不冒称三位作者在原文中给出了同一个完整体系。材料线弹性，几何 von Kármán，UHPC 整块连续，不使用空间离散。

固定真实初始缺陷 $w_0=W_0\phi_1$，定义 $\phi_1=\sin(\pi x/a)\sin(\pi y/b)$，$\phi_2=\sin(2\pi x/a)\sin(\pi y/b)$，$\psi_s=[1-\cos(2m_s\pi x/a)][1-\cos(2n_s\pi y/b)]$，$s\in\{+1,-1\}$。令新增整体挠度 $W_1\phi_1+W_2\phi_2$，上下钢壳总挠度 $w_s=w_0+W_1\phi_1+W_2\phi_2+sA_s\psi_s$；UHPC 仅 $w_c=w_0+W_1\phi_1+W_2\phi_2$。

面内 $u=-\Delta x/a+U\sin(2\pi x/a)\sin(\pi y/b)$，$v=V_0(y-b/2)+V\sin(\pi x/a)\sin(2\pi y/b)$。定义 $H_x=(W_0+W_1)\phi_{1,x}+W_2\phi_{2,x}$，$H_y=(W_0+W_1)\phi_{1,y}+W_2\phi_{2,y}$。$H_{0x}=W_0\phi_{1,x}$，$H_{0y}=W_0\phi_{1,y}$。

UHPC 中面应变：

$$e_{xc}=u_x+\frac12(H_x^2-H_{0x}^2),\quad e_{yc}=v_y+\frac12(H_y^2-H_{0y}^2),\quad g_c=u_y+v_x+H_xH_y-H_{0x}H_{0y}.$$

钢壳中面应变（中面偏心为 $z_s=\pm(t_c+t_s)/2$）：

$$e_{xs}=e_{xc}+sA_sH_x\psi_{s,x}+\frac12 A_s^2\psi_{s,x}^2+z_s\kappa_{gx},$$
$$e_{ys}=e_{yc}+sA_sH_y\psi_{s,y}+\frac12 A_s^2\psi_{s,y}^2+z_s\kappa_{gy},$$
$$g_s=g_c+sA_s(H_x\psi_{s,y}+H_y\psi_{s,x})+A_s^2\psi_{s,x}\psi_{s,y}+z_s\kappa_{g\gamma}.$$

整体曲率 $\boldsymbol\kappa_g=-[W_1\phi_{1,xx}+W_2\phi_{2,xx},\,W_1\phi_{1,yy}+W_2\phi_{2,yy},\,2(W_1\phi_{1,xy}+W_2\phi_{2,xy})]^T$；钢壳 $\boldsymbol\kappa_s=\boldsymbol\kappa_g-sA_s[\psi_{s,xx},\psi_{s,yy},2\psi_{s,xy}]^T$。

材料点：UHPC $\boldsymbol\epsilon_c(z)=(e_{xc},e_{yc},g_c)^T+z\boldsymbol\kappa_g$，$z\in[-t_c/2,t_c/2]$；钢壳 $\boldsymbol\epsilon_s(\zeta)=(e_{xs},e_{ys},g_s)^T+\zeta\boldsymbol\kappa_s$，$\zeta\in[-t_s/2,t_s/2]$。

材料弹性能采用 R03 中逐层 $\int_{0}^a\int_{0}^b\int_{-t_h/2}^{t_h/2}$ 的明确上下限表达；PBL 采用 $\frac12\sum_j\eta_{sj}c_{sj}\int_0^a[sA_s\psi_s(x,y_j)]^2dx$。给定 $\Delta$，总势能对 $U,V_0,V,W_1,W_2,A_+,A_-$ 驻值；任意 $A_s\ge0$ 适用互补条件。

**新增模式的导数公式（无黑箱）：**令 $q_i\in(W_1,W_2,A_+,A_-)$，对各材料层定义 $f_{hi}$ 为第 i 个坐标的面外增量基函数。UHPC 的四个函数 $(\phi_1,\phi_2,0,0)$，上钢壳 $(\phi_1,\phi_2,\psi_+,0)$，下钢壳 $(\phi_1,\phi_2,0,-\psi_-)$。材料层总斜率 $h_x,h_y$ 为其当前总构形的导数；相应曲率导数 $\boldsymbol\kappa_{hi}=(-f_{hi,xx},-f_{hi,yy},-2f_{hi,xy})^T$。中面应变对坐标 q_i 的一阶变分：

$$\mathbf e_{hi}=\begin{bmatrix}h_x f_{hi,x}\\h_y f_{hi,y}\\h_x f_{hi,y}+h_y f_{hi,x}\end{bmatrix}+\mathbf1_{h\in\{+,-\}}z_h\begin{bmatrix}-\phi_{i,xx}\\-\phi_{i,yy}\\-2\phi_{i,xy}\end{bmatrix},$$

其中最后的偏心项仅对 i=W1,W2 非零。二阶变分：

$$\mathbf e_{hij}=\begin{bmatrix}f_{hi,x}f_{hj,x}\\f_{hi,y}f_{hj,y}\\f_{hi,x}f_{hj,y}+f_{hi,y}f_{hj,x}\end{bmatrix}.$$

由此全部一阶残量及二阶 Hessian 使用 R03 式 A.7、C.3 中同一个积分核精确构造，任意特定 m/n 的解析求积分由 R03 式 A.9 的 $I(k)$ 规则得到。

**三级路径判别：**不是 $W_1$、$W_2$ 或 $A_s$ 首次非零，而是当前同一平衡支路的局部活动约束残量过零，或自由切线出现新独立零特征向量。由上一活动模式集 $\mathcal A$ 对新候选方向 j 计算 $K_{j|\mathcal A}=K_{jj}-K_{j\mathcal A}K_{\mathcal A\mathcal A}^{-1}K_{\mathcal A j}$（当前活动矩阵可逆时）。对约束边界 $A_j=0$：$R_j>0$ 为未激活；$R_j=0,K_{j|\mathcal A}>0$ 并跨为可行内点是平滑释放，不是独立失稳；$R_j=0,K_{j|\mathcal A}=0$ 可成为二次分岔候选。若新整体模态在零幅值时已有 $R_{W_2}\ne0$，则已经受迫响应，不能定义成 $W_2=0$ 时的二次临界。必须沿真实连通支路追踪 Hessian 新失稳特征方向。

**验证与比较**：下方 R04 包括九件真实 b、a 和 180 个 GS_DIRECT FEM 帧同端缩比较。FEM 仅作为外部检验，理论计算没有使用 FEM 荷载拟合参数。真实上下 PBL 4/5 条线及实测刚度尚未导入，现有九件演示使用每侧中心单线 gamma_p=1；结果不能认证完整三级路径。

---



---

# R03：A–D基线全推导

# UCFT 连续组合板 A–D：线弹性几何非线性统一推导 R03

日期：2026-11-02。理论身份：周思铭连续整体正弦稳定骨架，云露单侧钢壳余弦大挠度，张宁 PBL 等效弹簧。这是三篇文献的**新组合 Ritz 假定**，不是任一论文已有的完整 UCFT 三维接触解。全程线弹性材料，von Kármán 几何非线性，Kirchhoff–Love 厚度一次应变，UHPC 连续，PBL 只作用于钢壳相对局部外鼓。无 Gauss/Simpson/有限元空间离散。

## A. 几何、材料、势能、非线性驻值

### A.1 物理区域及材料

坐标 x 轴向，y 横向，z 厚度。整个板面 \(0\le x\le a,0\le y\le b\)。UHPC \(-t_c/2\le z\le t_c/2\)；上、下钢壳自身厚度坐标 \(-t_s^\pm/2\le\zeta\le t_s^\pm/2\)，实际中面坐标 \(z_+=(t_c+t_s^+)/2,z_-=-(t_c+t_s^-)/2\)。UHPC 三维积分 \(\int_0^a\int_0^b\int_{-t_c/2}^{t_c/2}(\cdot)\,dz\,dy\,dx\)；钢壳 \(\int_0^a\int_0^b\int_{-t_s^\pm/2}^{t_s^\pm/2}(\cdot)\,d\zeta\,dy\,dx\)。

材料 j=c,+,−：\(E_j,\nu_j\)，拉正压负，\(\sigma_x=E_j(\epsilon_x+\nu_j\epsilon_y)/(1-\nu_j^2)\)，\(\sigma_y=E_j(\epsilon_y+\nu_j\epsilon_x)/(1-\nu_j^2)\)，\(\tau_{xy}=E_j\gamma_{xy}/[2(1+\nu_j)]\)。三个材料参数 \(C_j=E_jt_j/(1-\nu_j^2)\)，\(G_j=E_jt_j/[2(1+\nu_j)]\)，\(D_j=E_jt_j^3/[12(1-\nu_j^2)]\)。

### A.2 所有位移函数与边界

整数整体轴向波数 \(p\ge1\)，整体 \(\phi_p=\sin(p\pi x/a)\sin(\pi y/b)\)。上、下钢壳整面余弦模态 \(\psi_s=[1-\cos(2m_s\pi x/a)][1-\cos(2n_s\pi y/b)]\)，其中 \(m_s,n_s\ge1\) 正整数。选择上、下局部法向符号 \(s=+1,-1\)。

整体初始零应力参考缺陷 \(w_0=W_0\phi_p\)，加载新增整体位移 \(\widehat w_g=W\phi_p\)，总 \(w_g=(W_0+W)\phi_p\)。UHPC \(w_c=w_g\)。上下钢壳 \(w_s=(W_0+W)\phi_p+sA_s\psi_s\)，\(A_s\ge0\)。相应初始钢壳局部缺陷取零；若需初始局部缺陷，须同时更改初始梯度的扣除项。

全板面内运动学（固定端缩 \(\Delta\)）：

\[u=-\frac\Delta a x+U\sin\frac{2\pi x}{a}\sin\frac{\pi y}{b},\qquad v=V_0(y-b/2)+V\sin\frac{\pi x}{a}\sin\frac{2\pi y}{b}.\]

这里 \(U,V\) 单位 mm；\(V_0\) 无量纲。当前选择的是低阶可容 Ritz 空间，既不把 UHPC 划分为 PBL 小板，也不代表无限完整的面内协调空间。对于不同 p 需保持一致的比较标准；可增加面内谐波作收敛核验。

### A.3 形函数全部导数

定义 \(\alpha_p=p\pi/a\)、\(\beta=\pi/b\)，\(k_s=2m_s\pi/a\)、\(\ell_s=2n_s\pi/b\)。

\[\phi_x=\alpha_p\cos(\alpha_p x)\sin(\beta y),\ \phi_y=\beta\sin(\alpha_p x)\cos(\beta y),\]
\[\phi_{xx}=-\alpha_p^2\phi,\quad\phi_{yy}=-\beta^2\phi,\quad\phi_{xy}=\alpha_p\beta\cos(\alpha_p x)\cos(\beta y).\]
\[\psi_{s,x}=k_s\sin(k_sx)[1-\cos(\ell_sy)],\quad\psi_{s,y}=\ell_s[1-\cos(k_sx)]\sin(\ell_sy),\]
\[\psi_{s,xx}=k_s^2\cos(k_sx)[1-\cos(\ell_sy)],\quad\psi_{s,yy}=\ell_s^2[1-\cos(k_sx)]\cos(\ell_sy),\quad\psi_{s,xy}=k_s\ell_s\sin(k_sx)\sin(\ell_sy).\]
注：上述 \(\psi_{s,y}\) 行末多余方括号只属于排版；正式表达为 \(\ell_s(1-\cos k_sx)\sin\ell_sy\)。

\[u_x=-\Delta/a+(2\pi U/a)\cos(2\pi x/a)\sin(\pi y/b),\quad u_y=(\pi U/b)\sin(2\pi x/a)\cos(\pi y/b),\]
\[v_x=(\pi V/a)\cos(\pi x/a)\sin(2\pi y/b),\quad v_y=V_0+(2\pi V/b)\sin(\pi x/a)\cos(2\pi y/b).\]

### A.4 几何非线性应变与厚度弯曲

所有点的应变相对于初始零应力缺陷构形。UHPC 中面：

\[e_{xc}=u_x+\tfrac12[(W_0+W)^2-W_0^2]\phi_x^2,\quad e_{yc}=v_y+\tfrac12[(W_0+W)^2-W_0^2]\phi_y^2,\]
\[g_c=u_y+v_x+[(W_0+W)^2-W_0^2]\phi_x\phi_y.\]

新增整体工程曲率向量 \(\boldsymbol\kappa_g=(-W\phi_{xx},-W\phi_{yy},-2W\phi_{xy})^T\)。UHPC 材料点：

\[\epsilon_{xc}(z)=e_{xc}+z\kappa_{gx},\quad\epsilon_{yc}(z)=e_{yc}+z\kappa_{gy},\quad\gamma_c(z)=g_c+z\kappa_{g\gamma},\ -t_c/2\le z\le t_c/2.\]

对每侧 \(s=\pm1\)，\(z_s\) 采用实际相应中面坐标，钢壳自身中面完整应变：

\[e_{xs}=e_{xc}+s(W_0+W)A_s\phi_x\psi_{s,x}+\tfrac12A_s^2\psi_{s,x}^2+z_s\kappa_{gx},\]
\[e_{ys}=e_{yc}+s(W_0+W)A_s\phi_y\psi_{s,y}+\tfrac12A_s^2\psi_{s,y}^2+z_s\kappa_{gy},\]
\[g_s=g_c+s(W_0+W)A_s(\phi_x\psi_{s,y}+\phi_y\psi_{s,x})+A_s^2\psi_{s,x}\psi_{s,y}+z_s\kappa_{g\gamma}.\]

钢壳自身厚度曲率：\(\boldsymbol\kappa_s=(-W\phi_{xx}-sA_s\psi_{s,xx},-W\phi_{yy}-sA_s\psi_{s,yy},-2W\phi_{xy}-2sA_s\psi_{s,xy})^T\)。钢壳材料点：

\[\epsilon_{xs}(\zeta)=e_{xs}+\zeta\kappa_{sx},\quad\epsilon_{ys}(\zeta)=e_{ys}+\zeta\kappa_{sy},\quad\gamma_s(\zeta)=g_s+\zeta\kappa_{s\gamma},\ -t_s^s/2\le\zeta\le t_s^s/2.\]

注意：\(z_s\kappa_g\) 进入钢壳膜能（偏心整体现象），\(\zeta\kappa_s\) 进入钢壳自身厚度弯曲能；不得再额外叠加一次偏心复合抗弯刚度。

### A.5 完整三维体积分到精确厚度积分

任何材料层内：

\[\mathcal U_j=\int_0^a\int_0^b\int_{-t_j/2}^{t_j/2}\left\{\frac{E_j}{2(1-\nu_j^2)}[\epsilon_x(\xi)^2+\epsilon_y(\xi)^2+2\nu_j\epsilon_x(\xi)\epsilon_y(\xi)]+\frac{E_j}{4(1+\nu_j)}\gamma(\xi)^2\right\}d\xi\,dy\,dx.\]

由于 \(\int_{-t_j/2}^{t_j/2}d\xi=t_j\)、\(\int_{-t_j/2}^{t_j/2}\xi\,d\xi=0\)、\(\int_{-t_j/2}^{t_j/2}\xi^2d\xi=t_j^3/12\)，得到材料 j（\(e_x,e_y,g\) 和 \(\kappa_x,\kappa_y,\kappa_\gamma\) 按本层取）：

\[U_{mj}=\frac{C_j}{2}\int_0^a\int_0^b[e_x^2+e_y^2+2\nu_j e_x e_y+\tfrac12(1-\nu_j)g^2]dy\,dx,\]
\[U_{bj}=\frac{D_j}{2}\int_0^a\int_0^b[\kappa_x^2+\kappa_y^2+2\nu_j\kappa_x\kappa_y+\tfrac12(1-\nu_j)\kappa_\gamma^2]dy\,dx.\]

\(U_c=U_{mc}+U_{bc}\), \(U_s=U_{ms}+U_{bs}\)。每个积分的上下限固定为 \(x:0\to a\)、\(y:0\to b\)。

### A.6 PBL 完整定义（仅沿 x 的等效支承线）

第 j 条纵向 PBL 位于 \(y=y_j\in(0,b)\)。该连接线具有沿 x 的等效支承刚度 \(c_{sj}=k_{p,sj}/d_{sj}\)（单位 N/mm²，或力/长度/位移），以及张宁非均匀修正系数 \(\eta_{sj}\)。它只约束局部相对挠度 \(w_s-w_g=sA_s\psi_s\)。

\[U_{P,s}=\frac12\sum_{j=1}^{J_s}\eta_{sj}c_{sj}\int_{x=0}^{a}[sA_s\psi_s(x,y_j)]^2dx.\]

精确积分 \(\int_0^a[1-\cos(2m_s\pi x/a)]^2dx=3a/2\)，则：

\[U_{P,s}=\frac{3aA_s^2}{4}\sum_{j=1}^{J_s}\eta_{sj}c_{sj}[1-\cos(2n_s\pi y_j/b)]^2.\]

\[\partial U_{P,s}/\partial A_s=\frac{3aA_s}{2}\sum_{j=1}^{J_s}\eta_{sj}c_{sj}[1-\cos(2n_s\pi y_j/b)]^2,\quad \partial^2U_{P,s}/\partial A_s^2=\frac{3a}{2}\sum_j\eta_{sj}c_{sj}[1-\cos(2n_s\pi y_j/b)]^2.\]

该推广不等于完整连接件抗剪或接触模型，不计 PBL 钢肋独立轴力与自身纵向弯曲能；不得同时给同一局部自由度施加严格零位移固支约束和重复的有限弹簧能。

### A.7 总能量及全部六个残量

给定端缩 Δ 的总应变势能（不写 \(-P\Delta\)）：

\[\Pi(\Delta,U,V_0,V,W,A_+,A_-)=U_{mc}+U_{bc}+U_{m+}+U_{b+}+U_{m-}+U_{b-}+U_{P,+}+U_{P,-}.\]

对每层 j 定义厚度积分后的膜力及弯矩：

\[N_{xj}=C_j(e_{xj}+\nu_j e_{yj}),\quad N_{yj}=C_j(e_{yj}+\nu_j e_{xj}),\quad N_{xyj}=G_jg_j,\]
\[M_{xj}=D_j(\kappa_{xj}+\nu_j\kappa_{yj}),\quad M_{yj}=D_j(\kappa_{yj}+\nu_j\kappa_{xj}),\quad M_{xyj}=D_j(1-\nu_j)\kappa_{\gamma j}/2.\]

下列三个面内驻值方程（积分范围均 x=0…a, y=0…b）：

\[R_U=\int_0^a\int_0^b\bigg\{\frac{2\pi}{a}\cos\frac{2\pi x}{a}\sin\frac{\pi y}{b}(N_{xc}+N_{x+}+N_{x-})+\frac\pi b\sin\frac{2\pi x}{a}\cos\frac{\pi y}{b}(N_{xyc}+N_{xy+}+N_{xy-})\bigg\}dy\,dx=0.\]

\[R_{V_0}=\int_0^a\int_0^b(N_{yc}+N_{y+}+N_{y-})dy\,dx=0.\]

\[R_V=\int_0^a\int_0^b\bigg\{\frac{2\pi}{b}\sin\frac{\pi x}{a}\cos\frac{2\pi y}{b}(N_{yc}+N_{y+}+N_{y-})+\frac\pi a\cos\frac{\pi x}{a}\sin\frac{2\pi y}{b}(N_{xyc}+N_{xy+}+N_{xy-})\bigg\}dy\,dx=0.\]

定义 \(H=W_0+W\)。完整整体幅值的逐项虚功：

\[\begin{aligned}R_W={}&\int_0^a\int_0^b\{N_{xc}H\phi_x^2+N_{yc}H\phi_y^2+2N_{xyc}H\phi_x\phi_y-M_{xc}\phi_{xx}-M_{yc}\phi_{yy}-2M_{xyc}\phi_{xy}\}dy\,dx\\&+\sum_{s=+,-}\int_0^a\int_0^b\{N_{xs}[H\phi_x^2+sA_s\phi_x\psi_{s,x}-z_s\phi_{xx}]+N_{ys}[H\phi_y^2+sA_s\phi_y\psi_{s,y}-z_s\phi_{yy}]\\&\qquad+N_{xys}[2H\phi_x\phi_y+sA_s(\phi_x\psi_{s,y}+\phi_y\psi_{s,x})-2z_s\phi_{xy}]-M_{xs}\phi_{xx}-M_{ys}\phi_{yy}-2M_{xys}\phi_{xy}\}dy\,dx=0.\end{aligned}\]

上下钢壳逐侧：

\[\begin{aligned}R_{A_s}={}&\int_0^a\int_0^b\{N_{xs}[A_s\psi_{s,x}^2+sH\phi_x\psi_{s,x}]+N_{ys}[A_s\psi_{s,y}^2+sH\phi_y\psi_{s,y}]\\&\qquad+N_{xys}[2A_s\psi_{s,x}\psi_{s,y}+sH(\phi_x\psi_{s,y}+\phi_y\psi_{s,x})]-sM_{xs}\psi_{s,xx}-sM_{ys}\psi_{s,yy}-2sM_{xys}\psi_{s,xy}\}dy\,dx\\&+\frac{3aA_s}{2}\sum_{j=1}^{J_s}\eta_{sj}c_{sj}[1-\cos(2n_s\pi y_j/b)]^2.\end{aligned}\]

平衡：\(R_U=R_{V_0}=R_V=R_W=0\)；对局部幅值：\(A_s>0\implies R_{A_s}=0\)，\(A_s=0\implies R_{A_s}\ge0\)。若限制整体 W 的符号，也必须配套整体单侧 KKT，而非仍强制 R_W=0。

### A.8 精确面内凝聚与缩减总势能

采用面内变量 \(\mathbf r=(U,V_0,V)^T\)、面外变量 \(\mathbf q=(W,A_+,A_-)^T\)。令 \(C_\Sigma=C_c+C_++C_-\), \(G_\Sigma=G_c+G_++G_-\), \(B_\Sigma=\nu_c C_c+\nu_+C_++\nu_-C_-\)。为当前面内 Ritz 族：

\[\mathbf K_{rr}=\begin{bmatrix}K_{UU}&0&K_{UV}\\0&K_{00}&0\\K_{UV}&0&K_{VV}\end{bmatrix},\]

\[K_{UU}=ab\left(C_\Sigma\frac{\pi^2}{a^2}+G_\Sigma\frac{\pi^2}{4b^2}\right),\quad K_{00}=abC_\Sigma,\quad K_{VV}=ab\left(C_\Sigma\frac{\pi^2}{b^2}+G_\Sigma\frac{\pi^2}{4a^2}\right),\quad K_{UV}=\frac{16}{9}(B_\Sigma+G_\Sigma).\]

由于 \(\Pi\) 关于 \(\mathbf r\) 严格二次：

\[\Pi=\frac12\mathbf r^T\mathbf K_{rr}\mathbf r+\mathbf f(\Delta,\mathbf q)^T\mathbf r+\Pi_0(\Delta,\mathbf q),\]

\(\mathbf f\) 不是经验函数，而是用 A.7 三个面内残量在 \(U=V_0=V=0\) 时计算得到的准确有限三角积分：

\[f_U=R_U\big|_{U=V_0=V=0},\quad f_0=R_{V_0}\big|_{U=V_0=V=0},\quad f_V=R_V\big|_{U=V_0=V=0}.\]

同样 \(\Pi_0=\Pi|_{U=V_0=V=0}\) 且右边完全由 A.4–A.7 的确定性积分指定。精确凝聚：

\[\mathbf r_*=-\mathbf K_{rr}^{-1}\mathbf f,\qquad\Pi_{red}=\Pi_0-\frac12\mathbf f^T\mathbf K_{rr}^{-1}\mathbf f.\]

令 \(\mathcal D=K_{UU}K_{VV}-K_{UV}^2\)：

\[U=-(K_{VV}f_U-K_{UV}f_V)/\mathcal D,\quad V=-(K_{UU}f_V-K_{UV}f_U)/\mathcal D,\quad V_0=-f_0/K_{00}.\]

\[\Pi_{red}=\Pi_0-\frac{K_{VV}f_U^2-2K_{UV}f_Uf_V+K_{UU}f_V^2}{2\mathcal D}-\frac{f_0^2}{2K_{00}}.\]

于是驻值只剩 \(\partial_W\Pi_{red}=0\)、\(\partial_{A_+}\Pi_{red}=0\)、\(\partial_{A_-}\Pi_{red}=0\)（有约束时用 KKT）；当前材料线性使其为有限三次代数方程，整个体系不需要空间 Gauss 点。

### A.9 精确板面积分（含任意整数波数）

变量变换 \(\theta=\pi x/a\)、\(\varphi=\pi y/b\)，上下限均为 \(0\to\pi\)；\(dx\,dy=(ab/\pi^2)d\theta\,d\varphi\)。由于所有形函数为有限整数频率三角多项式，使用 \(e^{ik\theta}\) 表示基函数。

\[I(k)=\int_0^\pi e^{ik\theta}d\theta=\begin{cases}\pi,&k=0,\\0,&k\ne0\text{ 为偶整数},\\2i/k,&k\text{ 为奇整数}.\end{cases}\]

若 \(F=\sum_{j,k}c_{jk}e^{i(j\theta+k\varphi)}\)、\(H=\sum_{r,s}d_{rs}e^{i(r\theta+s\varphi)}\) 为真实存在的有限谐波字典，则

\[\int_0^a\int_0^bF H\,dy\,dx=\frac{ab}{\pi^2}\sum_{j,k}\sum_{r,s}c_{jk}d_{rs}I(j+r)I(k+s).\]

这里求和仅遍历解析代数的有限频率，而非积分节点。可以用 SymPy 完全展开指定的有限整数模式；不能声称存在对任意未限定 p,m,n 都具有同样固定长度的逐项多项式系数清单。

基本积分：\(\int_0^a\int_0^b\phi_x^2=(ab/4)(p\pi/a)^2\)，\(\int\phi_y^2=(ab/4)(\pi/b)^2\)，\(\int\psi_{s,x}^2=(3ab/4)k_s^2\)，\(\int\psi_{s,y}^2=(3ab/4)\ell_s^2\)。

特别对于 p=1，有 \(\int_0^a\int_0^b\phi\psi_s=(64ab/\pi^2)m_s^2n_s^2/[(4m_s^2-1)(4n_s^2-1)]\)，以及 \(\int\phi_x\psi_{s,x}=64(b/a)m_s^2n_s^2/[(4m_s^2-1)(4n_s^2-1)]\), \(\int\phi_y\psi_{s,y}=64(a/b)m_s^2n_s^2/[(4m_s^2-1)(4n_s^2-1)]\)。对于其他 p 必须按本节 I(k) 规则重算，不得沿用 p=1 系数。

## B. 完美参考板的线弹性临界稳定问题

### B.1 完美平直预屈曲基准

临界荷载参考结构首先设 \(W_0=0,A_+=A_-=W=0\)。均匀压应变 \(\varepsilon=\Delta/a\)，\(U=V=0\)。横向自由平均合力条件直接给出

\[V_0^{(0)}=\varepsilon\frac{B_\Sigma}{C_\Sigma}\quad\left(B_\Sigma=\nu_c C_c+\nu_+C_++\nu_-C_-\right).\]

材料层 j 的初始膜力：

\[N_{xj}^{(0)}=-\varepsilon C_j\left(1-\nu_j B_\Sigma/C_\Sigma\right),\quad N_{yj}^{(0)}=\varepsilon C_j\left(B_\Sigma/C_\Sigma-\nu_j\right),\quad N_{xyj}^{(0)}=0.\]

\(\sum_jN_{yj}^{(0)}=0\)，但不同材料层的 \(N_{yj}^{(0)}\) 不一定各自等于零。总预压轴力

\[P^{(0)}(\varepsilon)=b\varepsilon\left(C_\Sigma-B_\Sigma^2/C_\Sigma\right).\]

### B.2 从 A 的总能量二次变分得到精确切线

面外增量基函数（分层）：UHPC \(\mathbf f_c=(\phi,0,0)\)，上钢壳 \(\mathbf f_+=(\phi,\psi_+,0)\)，下钢壳 \(\mathbf f_-=(\phi,0,-\psi_-)\)，三项分别对应 \(W,A_+,A_-\)。记 \(f_{ji}\) 为材料层 j 中由第 i 个广义坐标诱导的**实际面外增量函数**，不包括中面位移。

对任何变形 \(h\)，工程曲率 \(\boldsymbol\kappa(h)=(-h_{xx},-h_{yy},-2h_{xy})\)。完整膜能的材料切线应变项与预应力几何刚度项：

\[K_{ij}^{mat}=\int_0^a\int_0^b\left\{\sum_{j=c,+,-}[\mathbb C_j\,\partial_i\mathbf e_j\cdot\partial_j\mathbf e_j+D_j\text{ 的曲率二次项}]\right\}dy\,dx,\]

为消除符号歧义，单一材料层的二次双线性型明确为：

\[\begin{aligned}\mathcal B_j(\mathbf e,\mathbf h)={}&\int_0^a\int_0^b\{C_j[e_xh_x+e_yh_y+\nu_j(e_xh_y+e_yh_x)]+G_jg_e g_h\}dy\,dx,\\\mathcal D_j(\mathbf k,\mathbf l)={}&\int_0^a\int_0^bD_j\{k_xl_x+k_yl_y+\nu_j(k_xl_y+k_yl_x)+\tfrac12(1-\nu_j)k_\gamma l_\gamma\}dy\,dx.\end{aligned}\]

在完美平直预屈曲状态，\(\partial_W\mathbf e_c=0\)，\(\partial_W\mathbf e_s=z_s\boldsymbol\kappa(\phi)\)，\(\partial_{A_s}\mathbf e_s=0\)。设 \(\mathbf b_{jW}=\{0\text{ 对UHPC};\ z_s\boldsymbol\kappa(\phi)\text{ 对钢壳}\}\)，而 \(\mathbf b_{jA_\pm}=0\)，则弹性恢复矩阵：

\[\boxed{B_{ij}=\mathcal B_c(\mathbf b_{ci},\mathbf b_{cj})+\mathcal B_+(\mathbf b_{+i},\mathbf b_{+j})+\mathcal B_-(\mathbf b_{-i},\mathbf b_{-j})+\sum_{h=c,+,-}\mathcal D_h(\boldsymbol\kappa(f_{hi}),\boldsymbol\kappa(f_{hj}))+\delta_{i,A_+}\delta_{j,A_+}K_{P,+}+\delta_{i,A_-}\delta_{j,A_-}K_{P,-}.}\]

其中 \(K_{P,s}=(3a/2)\sum_j\eta_{sj}c_{sj}[1-\cos(2n_s\pi y_j/b)]^2\)。对于不相同的上下钢壳，上式先形成未凝聚 \(B\)，再减去面内—面外的 Schur 项（见 B.4）。

预应力几何矩阵（拉正压负）：

\[\boxed{G_{ij}=-\sum_{h=c,+,-}\int_0^a\int_0^b\left[\frac{N_{xh}^{(0)}}\varepsilon f_{hi,x}f_{hj,x}+\frac{N_{yh}^{(0)}}\varepsilon f_{hi,y}f_{hj,y}\right]dy\,dx.}\]

由于初始应力为 \(N_h^{(0)}\propto\varepsilon\)，几何刚度在切线中是 \(-\varepsilon G\)。对于上下完全相同且对称的钢壳，\(z_++z_-=0\) 且面内—面外线性项抵消，故 \(K_T^{red}=B-\varepsilon G\)。不同材料/厚度情况必须用 B.4 的 Schur 补。

所有矩阵元素均为已给上下限的普通面积积分、具有 A.9 的精确有限三角展开。

### B.2a 对称双钢壳的完整 3×3 临界矩阵：每个系数直接展开

为便于手算核验，特取两层相同钢壳 \(t_+=t_-=t_s,E_+=E_-=E_s,\nu_+=\nu_-=\nu_s\)，但允许上下局部波数和 PBL 支承值不同。令 \(\nu_* = B_\Sigma/C_\Sigma\)、\(\alpha_p=p\pi/a\)、\(\beta=\pi/b\)、\(k_s=2m_s\pi/a\)、\(\ell_s=2n_s\pi/b\)。此时初始平直状态对三个面外坐标的面内—面外材料切线耦合精确抵消。定义三个明确的积分（上下限均 x=0…a, y=0…b）：

\[J_{0s}=\int_0^a\int_0^b\phi_p\psi_s\,dy\,dx,\quad J_{xs}=\int_0^a\int_0^b\phi_{p,x}\psi_{s,x}\,dy\,dx,\quad J_{ys}=\int_0^a\int_0^b\phi_{p,y}\psi_{s,y}\,dy\,dx.\]

所有 p,m,n 可由下列有限算式求出。定义 \(S(r)=\int_0^\pi\sin(r\theta)d\theta\)，对非零整数 r，\(S(r)=[1-(-1)^r]/r\)，r=0 时取0。令 \(J(p,m)=S(p)-[S(p+2m)+S(p-2m)]/2\)；特别 \(J(1,n)=8n^2/(4n^2-1)\)。于是：

\[J_{0s}=\frac{ab}{\pi^2}J(p,m_s)J(1,n_s),\]

\[J_{xs}=\frac{2pm_sb}{a}\frac{S(2m_s+p)+S(2m_s-p)}{2}J(1,n_s),\]

\[J_{ys}=\frac{2n_sa}{b}J(p,m_s)\frac{S(2n_s+1)+S(2n_s-1)}2.\]

这三个公式精确体现 p 的奇偶性，不得给 p=2、4 等套用 p=1 的系数。p=1 时退化为

\[J_{0s}=\frac{64ab m_s^2n_s^2}{\pi^2(4m_s^2-1)(4n_s^2-1)},\quad J_{xs}=\frac{64b m_s^2n_s^2}{a(4m_s^2-1)(4n_s^2-1)},\quad J_{ys}=\frac{64a m_s^2n_s^2}{b(4m_s^2-1)(4n_s^2-1)}.\]

无论 p 的奇偶性，只要局部 \(\psi_s\) 具有四周零位移且零边缘转角，分部积分得到 \(\mathcal D_s(\boldsymbol\kappa(\phi_p),\boldsymbol\kappa(\psi_s))=D_s(\alpha_p^2+\beta^2)^2 J_{0s}\)。因此恢复矩阵 **六个独立元素** 为：

\[\boxed{B_{WW}=\frac{ab}{4}(\alpha_p^2+\beta^2)^2[D_c+2D_s+2C_s z_s^2].}\]

\[\boxed{B_{W+}=+D_s(\alpha_p^2+\beta^2)^2J_{0+},\qquad B_{W-}=-D_s(\alpha_p^2+\beta^2)^2J_{0-}.}\]

\[\boxed{B_{++}=\frac{D_sab}{4}(3k_+^4+2k_+^2\ell_+^2+3\ell_+^4)+\frac{3a}{2}\sum_{j=1}^{J_+}\eta_{+j}c_{+j}[1-\cos(2n_+\pi y_{+j}/b)]^2.}\]

\[\boxed{B_{--}=\frac{D_sab}{4}(3k_-^4+2k_-^2\ell_-^2+3\ell_-^4)+\frac{3a}{2}\sum_{j=1}^{J_-}\eta_{-j}c_{-j}[1-\cos(2n_-\pi y_{-j}/b)]^2,\qquad B_{+-}=0.}\]

预压几何矩阵的 **六个独立元素** 为：

\[\boxed{G_{WW}=\frac{ab\alpha_p^2}{4}\left(C_\Sigma-\frac{B_\Sigma^2}{C_\Sigma}\right).}\]

\[\boxed{G_{W+}=+C_s[(1-\nu_s\nu_*)J_{x+}-(\nu_*-\nu_s)J_{y+}],\quad G_{W-}=-C_s[(1-\nu_s\nu_*)J_{x-}-(\nu_*-\nu_s)J_{y-}].}\]

\[\boxed{G_{++}=\frac{3ab C_s}{4}[(1-\nu_s\nu_*)k_+^2-(\nu_*-\nu_s)\ell_+^2],\quad G_{--}=\frac{3ab C_s}{4}[(1-\nu_s\nu_*)k_-^2-(\nu_*-\nu_s)\ell_-^2],\quad G_{+-}=0.}\]

因此三个直接可输入的弹性切线分量为

\[K_{WW}=B_{WW}-\varepsilon G_{WW},\ K_{W+}=B_{W+}-\varepsilon G_{W+},\ K_{W-}=B_{W-}-\varepsilon G_{W-},\ K_{++}=B_{++}-\varepsilon G_{++},\ K_{--}=B_{--}-\varepsilon G_{--},\ K_{+-}=0.\]

说明：这个显式矩阵专用于 **完美平直预压状态 + 上下对称截面 + 当前 Ritz 运动学**。进入 C 阶段的有限挠度后，非零的二阶膜应变及其材料项可使 \(K_{+-}\ne0\)，不能把该零值继续沿用至后屈曲。

### B.3 三维耦合临界方程

对不存在单侧约束的增量方向，临界广义特征方程为

\[\det(B-\varepsilon_{cr}G)=0,\quad(B-\varepsilon_{cr}G)\begin{bmatrix}\delta W\\\delta A_+\\\delta A_-\end{bmatrix}=0.\]

展开三阶行列式，记 \(H_{11}=B_{WW}-\varepsilon G_{WW},H_{12}=B_{W+}-\varepsilon G_{W+},H_{13}=B_{W-}-\varepsilon G_{W-}\)，其余同理：

\[\det H=H_{11}H_{22}H_{33}+2H_{12}H_{13}H_{23}-H_{11}H_{23}^2-H_{22}H_{13}^2-H_{33}H_{12}^2=0.\]

此为关于 \(\varepsilon\) 的最高三次代数方程，源于统一的二次变分而不是单独的局部 k 值拼接。对 \(A_\pm\ge0\) 的受限模型，只有满足可行锥 \(\delta A_\pm\ge0\) 的方向才可代表从平直状态可达的扰动：必须检查 \(\min_{\delta W\in\mathbb R,\delta A_\pm\ge0,\|\delta\mathbf q\|=1}\delta\mathbf q^T(B-\varepsilon G)\delta\mathbf q\)；无约束最小特征值不自动等于物理首屈曲。

### B.4 若上下钢壳不对称，必须做实际一致凝聚

令全部变量为 \((\mathbf r,\mathbf q)\)。原始二阶矩阵块为 \(K_{rr},K_{rq},K_{qr},K_{qq}\)，由相同的 A.7 面积积分得到。当前面内平衡允许 \(\delta\mathbf r=-K_{rr}^{-1}K_{rq}\delta\mathbf q\)，因此

\[\boxed{K_{qq}^{red}=K_{qq}-K_{qr}K_{rr}^{-1}K_{rq}.}\]

这一步同时避免将近似固定膜位移的刚度误称为可以释放面内协调后的稳定刚度。对于完美对称双钢壳以及所选面内 Ritz 空间，线性 \(K_{rq}=0\)，方可恢复 B.2 的 \(B-\varepsilon G\)。

### B.5 张宁孤立钢壳 k–β 是临界候选而非 UCFT 总荷载

孤立单侧混凝土刚基底钢壳局部余弦模式 \(w=A(1-\cos2\pi x/a_h)(1-\cos2\pi y/b)\)，单中心 PBL。钢材弯曲能的确定性积分给出

\[U_b=\frac{D_s a_h b A^2}{8}[3(2\pi/a_h)^4+2(2\pi/a_h)^2(2\pi/b)^2+3(2\pi/b)^4].\]

轴压力预应力势能 \(U_G=-N_x(3a_hbA^2/8)(2\pi/a_h)^2\)；中心 PBL \(U_P=3\eta c a_hA^2\)。令 \(\beta=a_h/b,\gamma_p=\eta cb^3/(\pi^4D_s)\) 得

\[k_1=\frac4{\beta^2}+4\beta^2+\frac83+2\gamma_p\beta^2,\quad \sigma_{cr}^{plate}=\frac{\pi^2 D_s}{b^2t_s}k_1.\]

\[\frac{dk_1}{d\beta}=-\frac8{\beta^3}+(8+4\gamma_p)\beta=0\implies\beta_{opt}=[2/(2+\gamma_p)]^{1/4},\quad k_{1,min}=8/3+8\sqrt{1+\gamma_p/2}.\]

对于横向双波 (n=2) 局部候选：\(k_2=4/\beta^2+64\beta^2+32/3\)，\(\beta_{2,opt}=1/2\)，\(k_{2,min}=128/3\)。连续波长优化下交叉 \(\gamma_p=48\)，有限长板必须改为整数 \(m\) 的 \(\beta=a_h/(mb)\)，多 PBL 及真正组合板须重新评价。张宁文献里的 \(k_u\approx42.68\) 只属于孤立钢壳中心支承的参考边界。

## C. 含缺陷几何非线性连续分支

### C.0 不同整体波数共享同一真实初始缺陷

A.2 中 \(W_0\phi_p\) 是**同形缺陷单模态版本**，适用于明确固定 p 的某一试探分支。若需要在含缺陷 C 阶段公平比较不同 p，必须把真实初始缺陷场固定为 \(w_0(x,y)\)（如测得的 \(b/400\sin(\pi x/a)\sin(\pi y/b)\)），而不是每比较一个 p 就把初始几何改成 \(W_0\phi_p\)。此时整体当前构形为 \(w_g=w_0+W\phi_p\)，非线性几何增量明确是

\[e_{xc}=u_x+\tfrac12[(w_{0,x}+W\phi_{p,x})^2-w_{0,x}^2]=u_x+Ww_{0,x}\phi_{p,x}+\tfrac12W^2\phi_{p,x}^2,\]
\[e_{yc}=v_y+Ww_{0,y}\phi_{p,y}+\tfrac12W^2\phi_{p,y}^2,\]
\[g_c=u_y+v_x+W(w_{0,x}\phi_{p,y}+w_{0,y}\phi_{p,x})+W^2\phi_{p,x}\phi_{p,y}.\]

钢壳对应将局部总挠度写为 \(w_s=w_0+W\phi_p+sA_s\psi_s\)，初始几何应变扣除 \(w_0\) 的斜率平方，得到 A.4 的局部交叉项由 \(s(W_0+W)A_s\phi_x\psi_x\) 改为 \(sA_s(w_{0,x}+W\phi_{p,x})\psi_{s,x}\)（y 与剪应变同理）。其余弯曲仍采用新增挠度。如此才是对同一真实试件的不同后屈曲模态进行物理公平比较。

### C.1 从零载开始，而不是在临界后换方程

真实分析保留 \(W_0\ne0\)。零载 \(\Delta=0\) 时取初始无应力参考 \(W=U=V_0=V=A_+=A_-=0\)。对于任意 \(\Delta\)，先按 A.8 消元 \(U,V_0,V\)，再求 \(R_W^{red}=\partial_W\Pi_{red}=0\)；局部 \(A_s>0\) 用 \(R_{A_s}=0\)，\(A_s=0\) 用 \(R_{A_s}\ge0\)。

从已接受解 \((\Delta_i,\mathbf q_i)\) 预测下一点 \(\Delta_{i+1}\)，求解同一组有限三次方程，并验证约束、不等式、残量及路径连续性。切线隐函数微分：

\[\boxed{\frac{d\mathbf q}{d\Delta}=-\left[\frac{\partial^2\Pi_{red}}{\partial\mathbf q^2}\right]^{-1}\frac{\partial^2\Pi_{red}}{\partial\mathbf q\partial\Delta}.}\]

若矩阵奇异，需要特征向量分支切换或弧长延拓，而不是更换材料/运动学方程；若局部幅值受约束则只在活动自由度子空间求导。

### C.2 一致非线性切线——明确材料项与当前应力几何项

在任一当前平衡状态，且对任意广义变量 \(q_i,q_j\)，总 Hessian 源于同一应变：

\[\boxed{\begin{aligned}K_{ij}^{full}={}&\sum_{h=c,+,-}\int_0^a\int_0^b\bigg\{C_h[e_{xh,i}e_{xh,j}+e_{yh,i}e_{yh,j}+\nu_h(e_{xh,i}e_{yh,j}+e_{yh,i}e_{xh,j})]+G_h g_{h,i}g_{h,j}\\&\qquad+N_{xh}e_{xh,ij}+N_{yh}e_{yh,ij}+N_{xyh}g_{h,ij}\\&\qquad+D_h[\kappa_{xh,i}\kappa_{xh,j}+\kappa_{yh,i}\kappa_{yh,j}+\nu_h(\kappa_{xh,i}\kappa_{yh,j}+\kappa_{yh,i}\kappa_{xh,j})+\tfrac12(1-\nu_h)\kappa_{\gamma h,i}\kappa_{\gamma h,j}]\bigg\}dy\,dx\\&+\delta_{ij}\,\delta_{iA_s}\,K_{P,s}.\end{aligned}}\]

全部一阶和二阶应变导数都能由 A.4 直接求出。对任何材料层，面外形函数 \(f_{hi}\) 与当前总曲面导数 \(w_{h,x}\) 有：

\[e_{xh,i}=w_{h,x}f_{hi,x}+\text{面内及钢壳偏心线性应变导数},\quad e_{yh,i}=w_{h,y}f_{hi,y}+\text{相应线性项},\]
\[g_{h,i}=w_{h,x}f_{hi,y}+w_{h,y}f_{hi,x}+\text{面内及偏心线性项},\]
\[e_{xh,ij}=f_{hi,x}f_{hj,x},\quad e_{yh,ij}=f_{hi,y}f_{hj,y},\quad g_{h,ij}=f_{hi,x}f_{hj,y}+f_{hi,y}f_{hj,x}.\]

这里 \(w_h\) 是当前总构形，在零应力初始缺陷构形下使用增量应变，二阶导数不包含初始缺陷扣除，因为其不依赖加载变量。曲率对于 W,A 为线性，因此 \(\kappa_{h,ij}=0\)。

在当前点将前三个面内自由度按 A.8 所述继续凝聚，可严格得到当前的 \(K^{red}_{qq}=K_{qq}-K_{qr}K_{rr}^{-1}K_{rq}\)。

### C.3 单侧外鼓的状态互补条件

对于每侧钢壳：\(A_s\ge0\)，\(R_{A_s}\ge0\)，\(A_s R_{A_s}=0\)。当 \(A_s=0\)、\(R_{A_s}>0\) 时局部幅值保持零；当边界残量变为零时可出现活动约束解除；若 \(A_s>0\)，后续求解始终使用同一大挠度方程。即使 R_A=0，也不一定表示新的屈曲分岔，可能是受其他模态强迫激活的连续增长。控制量 \(\Delta\) 是外加规定压缩量，而非必须另设一个材料硬化状态机。

### C.4 端缩反力和路径

当前材料截面轴向膜力：\(N_{xj}=C_j(e_{xj}+\nu_je_{yj})\)。给定端缩的共轭反力为

\[\boxed{P(\Delta)=-\frac1a\int_0^a\int_0^b[N_{xc}+N_{x+}+N_{x-}]dy\,dx=\frac{d\Pi_{red}(\Delta,\mathbf q(\Delta))}{d\Delta}.}\]

第一项中负号保证压缩轴力正值。UHPC 轴力 \(P_c=-a^{-1}\int_0^a\int_0^bN_{xc}\)，上下钢壳相同。平衡路径的 \(P\) 从当前结构逐点求得，而不是加总三个各自孤立的后屈曲荷载函数。

## D. 后屈曲稳定、竞争模态与峰值

### D.1 当前切线模态而非固定两个临界值

\(\mathbf K_T^{red}(\Delta)\) 为 C.2 的一致切线，求 \(K_T\mathbf v_i=\mu_i\mathbf v_i\)。区分三类：\(\mathbf v\) 以 W 主导的**组合板整体**变形；以 A+ 或 A− 主导的钢壳局部变形；或真正混合模态。分量大小需先无量纲规范化各幅值（例如以 b 或模态 L² 范数规范），不能用未缩放变量的数值大小直接定义“主导”。若存在单侧活动约束，则特征稳定性需限定到可行增量锥。

### D.2 第二临界模态及条件刚度

第一模态失稳后继续求全体系当前非线性平衡。若某个尚未激活的局部幅值 A+ 是边界变量，令其余可自由调整坐标为 r，例如 (W,A−)。在 \(K_{rr}\) 可逆时局部条件刚度为

\[K_{+,eff}=K_{++}-K_{+r}K_{rr}^{-1}K_{r+}.\]

仅当边界驻值条件满足、相应可行扰动存在且 \(K_{+,eff}=0\) 时才可称为局部二次临界。如果 \(R_+(A_+=0)\ne0\)，表示 A+=0 不是内部平衡；在单侧约束下的激活是 KKT 活动集改变，并不一定存在一个独立局部临界荷载。

### D.3 模态竞争不能只每步取 k 最小而任意换形函数

对各有限波数族 \((p;m_+,n_+;m_-,n_-)\) 分别获得 \(\Pi_{red}\)、临界点及可行的连续路径。模式临界接近时，若需要真实竞争和模式转换，应同时引入两种局部余弦函数 \(\psi_s^{(1)},\psi_s^{(2)}\)，并赋予独立系数；所有交叉项由 A.4 的平方直接得出，再求联合平衡；在已经屈曲的每一步直接切换为新的独立低阶形函数而不保存连续性，会制造人为的力/位移跳跃。

### D.4 荷载极值与稳定临界并非一个条件

沿任意光滑、可逆的内部平衡分支，\(\mathbf q'= -K_T^{-1}R_{q\Delta}\)，且 \(P=\Pi_\Delta\)，所以

\[\boxed{\frac{dP}{d\Delta}=\Pi_{\Delta\Delta}-\Pi_{\Delta q}\left[\Pi_{qq}\right]^{-1}\Pi_{q\Delta}.}\]

当此值为零且随后变负，在已跟踪路径的给定位移范围内才形成外荷载极大值。\(\det K_T=0\) 表示对给定 Δ 的内部稳定矩阵奇异；一般不等价于 \(dP/d\Delta=0\)。若 \(K_T\) 奇异，本式的逆不存在，应转向直接续接、扩展变量或弧长条件。对于纯弹性几何非线性，可能不存在有限峰值，也可能发生跳跃、软化与膜力再硬化，不得人为强制 P_u。

### D.5 与有限元或试验对照前的声明

固定波数和 PBL 数值需要真实连接布置和刚度，不能将演示单中心 PBL、\(\gamma_p=1\) 当作九试件材料输入。若只取最低能量点，不能自动证明这些点构成从零位移连续达到的 connected branch。若有限元显示明显 UHPC 厚度剪切变形、钢—UHPC 分离、PBL 局部切向滑移，则本模型的位移协调、单侧弹簧与 Kirchhoff–Love 板假定需要专门比较；数学闭合不能替代物理适用性证据。

## 计算一致性检查（已执行）

随附 `_ucft_stageB_audit.py` 对对称上下钢壳的 B,G 逐项使用有限谐波解析积分，所得 \(K_T=B-\varepsilon G\) 与独立从现有非线性能量驻值作中心差分的局部 Jacobian 一致，差别随差分步长缩小。BH100 型尺寸演示：a=10000mm、b=5000mm、t_c=42mm、t_s=4mm、E_c=43400MPa、E_s=206000MPa、ν_c=0.20、ν_s=0.30、p=1、局部 m=2,n=1、双侧中心 PBL γ_p=1。在 *无约束* 的候选广义特征计算中 \(\varepsilon_{cr}^{eig}=6.8263338\times10^{-6}\)，总轴力约 0.1187806MN。但最低无约束特征向量的 A+ 与 A− **异号**，违反当前两侧 \(A_\pm\ge0\) 的可行锥，故此数值**不得视为该外鼓约束模型的正式首屈曲预测**；可行锥及模式竞争必须进一步处理。该例仅说明 B 的组合板矩阵实际可算，不代表正式九试件临界荷载。


## 数值审计补充：已执行的 B/C/D 演示（不等于正式九件预测）

**单一、公开的演示输入**：a=10000 mm，b=5000 mm，t_c=42 mm，t_s^+=t_s^−=4 mm，E_c=43400 MPa，ν_c=0.20，E_s=206000 MPa，ν_s=0.30；每侧一条中心 PBL，γ_p=1；整体 p=1，局部 m=2,n=1；C 阶段整体初始缺陷 W0=12.5 mm，局部初始缺陷取零。

**B 临界结果**：同一几何完美参考 W0=0。解析恢复 B 和 G（按面外 q=(W,A+,A−)，单位一致的刚度分别为 N/mm）：

\[B=\begin{bmatrix}3773.2144684&8.47347916&-8.47347916\\8.47347916&357.5177680&0\\-8.47347916&0&357.5177680\end{bmatrix},\]
\[G=\begin{bmatrix}4293363.23368&2910682.67673&-2910682.67673\\2910682.67673&52363157.80953&0\\-2910682.67673&0&52363157.80953\end{bmatrix}.\]

G 是对单位均匀轴向平均压应变的几何刚度矩阵，数值单位也是 N/mm（应变无量纲）。无约束最小特征值 \(arepsilon_{cr}^{eig}=6.82633380\times10^{-6}\)，\(P_{cr}^{eig}=0.1187805686\) MN，但是对应 \(A_+,A_-\) 异号，违反当前两个非负外鼓幅值约束。针对允许 W 和单侧 A+ 的初始可行扰动，广义特征方程的首个候选为 \(arepsilon_{cr}^{cone}=6.82699601\times10^{-6}\)，\(P_{cr}^{cone}=0.1187920912\) MN，对应 \((\delta W,\delta A_+,\delta A_-)= (0.00304435,1,0)\) 比例，非活动的下钢壳方向具有正的 KKT 边界增量反力。镜像候选为 \((-0.00304435,0,1)\)。这是该受限三模态空间内的线性临界候选，而不是现实构件的精确临界值。

另外固定有限整体长度的模式竞争可由同一程序计算：\(m=2,n=1\) 的单横波与 \(m=4,n=2\) 的双横波，当 γp=0 时两者临界轴力候选约 0.1000 与 0.4001 MN；γp=1 时约 0.1188 与 0.4001 MN；γp=10 时约 0.2875 与 0.4001 MN；γp=30 时约 0.6618 与 0.4001 MN。由于这里固定整数波数，模式换序发生于 γp≈16 左右，而非允许连续纵向半波长的 γp=48；此处展示模式库比较原则，不代表同时含两类模式时完整非线性竞争已经求解。

**C/D 含缺陷演示**：\(W_0=12.5\) mm，在指定 p=1,m=2,n=1 的三幅值子空间中，以受限能量极小化结合上一点结果的初值进行位移续算，提取如下路径候选（使用解析 Fourier 积分，非空间积分点）：

| Δ/mm | P/MN | W/mm | A+/mm | A−/mm | UHPC 轴力/MN | TOP/MN | BOTTOM/MN | 可活动自由度 Hessian 最小特征值 / N·mm−1 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.02 | 0.034527 | 0.021850 | 0.041572 | 0 | 0.018041 | 0.007892 | 0.008594 | 1416.08 |
| 0.04 | 0.069033 | 0.043116 | 0.086734 | 0 | 0.036091 | 0.015755 | 0.017188 | 1388.76 |
| 0.10 | 0.172398 | 0.102579 | 0.244379 | 0 | 0.090297 | 0.039134 | 0.042967 | 1351.10 |
| 0.20 | 0.344048 | 0.183377 | 0.571893 | 0 | 0.180851 | 0.077293 | 0.085904 | 1443.35 |
| 0.50 | 0.854881 | 0.297296 | 1.669925 | 0 | 0.453646 | 0.186979 | 0.214256 | 2156.22 |
| 1.00 | 1.700482 | 0.268974 | 3.170117 | 0 | 0.909549 | 0.364020 | 0.426913 | 2486.35 |

在此区间，A−=0 但其 KKT 残量为正，故无需强制 R_A−=0。这些状态的内部活动 Hessian 为正定，并且 P 随 Δ 上升，不存在该区间内可声称的 Pu。虽然采用前一点初始化，但没有完成对所有其他可行根族的全局枚举，不能声称全域唯一的 connected branch；对于更大端缩的候选分支，还存在可能的模式跳跃，故本表止于1.0 mm。

**对两类“屈曲”的直接演示**：在有初始缺陷的同一模型中 Δ=0.02 mm、P约0.0345 MN 时 A+ 已经非零；该荷载低于无缺陷参考的 Pcr约0.11879 MN。因此，初始缺陷下不能把“达到完美板 Pcr 才由 A=0 切换成后屈曲方程”当作必需物理操作，必须从零载就求同一个非线性几何体系。

**多模态外鼓约束附注**：以上 A±≥0 仅适用于每侧单一非负余弦局部基函数。若同侧同时保留多个不同波数，正确的物理单侧不穿透限制是组合相对位移场 \(w_s-w_g=s\sum_k A_{sk}\psi_{sk}\) 对外鼓方向非负，而不一定要求每个相互竞争的系数都非负。若将所有系数都强制非负，会人为削去部分可容模态，改变临界特征方向与后屈曲路径；这一点在 D 阶段多模态扩展时必须修正。


---

# R04：三级路径与九件FEM对照

# UCFT 三重屈曲状态、后屈曲路径与九试件 GS_DIRECT FEM 同端缩核验 — R04

## 0. 计算身份与数据来源

**任务**：回答一侧钢壳局部先屈曲—整体组合板后屈曲—另一侧钢壳局部屈曲，以及两钢壳先后局部屈曲—整体再失稳等多级路径是否可被现有三广义坐标模型可靠识别；恢复九试件 FEM 数据并进行理论同端缩比较。

**理论**：仅线弹性材料 + von Kármán 几何非线性；整块 UHPC 连续，一阶整体幅值 W、上下钢壳整面局部余弦幅值 A+、A−；每侧假定一条中心纵向 PBL，等效 γp=1。采用严格有限傅里叶解析积分、三个面内变量 U/V0/V Schur 凝聚、三元约束非线性能量平衡。理论不使用 FEM 数据标定。

**FEM**：在用户账户 Library 中找到 `九试件_45鼓波_20帧加权二维膜力.csv`，900行，九件各20个不同frame、每个frame重复5个鼓波区域。每帧 `P_MN` 和 `shortening_mm` 在五波区域上完全相同，去重得到 180 个独立总反力—端缩锚点。关联记录 `README_九件动能轴缩真数据核查.md` 声称它已与 `DIRECT_9cases_force_share_fullpath.csv`（每件501帧）逐帧总反力核对；本轮没有取得后者的可导出原始字节，因而只使用可取得且已审计的180个锚点，不插值制造“501帧全程数据”。

**数据族边界**：这个可取得的数据属于 GS_DIRECT，和历史 base-family 峰值不同。例如 GS_DIRECT BH100 13.486243 MN vs base-family 15.454080 MN。图表不能混用不同计算族。

## 1. 必须更正的术语

当前位移场 
\[
 w_c=w_0+W\phi,\qquad w_+=w_0+W\phi+A_+\psi_+,\qquad w_-=w_0+W\phi-A_-\psi_-.
\]
因此所谓“UHPC 屈曲”不是 UHPC 独立于钢壳的第三种材料屈曲，而是 UHPC 参与的**组合板整体屈曲模态**；钢壳随之有整体变形。若严格要求 UHPC 与钢壳整体独立弯曲，则需增加界面相对位移及传力假定，已不属于目前的完全共同整体运动学。

在含整体初始缺陷 w0 的情况下 W 从零载起即可连续响应；钢壳 A± 也可因耦合出现受迫幅值。因此 W!=0 或 A±>0 不等同于独立临界失稳，更不能把初次非零的采样帧直接命名为 Pcr。

## 2. 同一能量中的三种失稳候选

取 \(q=(W,A_+,A_-)^T\)、\(r=(U,V_0,V)^T\)。给定端缩 \(\Delta\)，每层材料在实际厚度积分后线弹性能为
\[
 U_h=\int_0^a\int_0^b\left\{\frac{C_h}2(e_{x,h}^2+e_{y,h}^2+2\nu_he_{x,h}e_{y,h})+\frac{G_h}2 g_h^2+\frac{D_h}2(\kappa_{x,h}^2+\kappa_{y,h}^2+2\nu_h\kappa_{x,h}\kappa_{y,h}+\frac{1-\nu_h}2\kappa_{\gamma,h}^2)\right\}\,dy\,dx.
\]
\(h\in\{c,+,-\}\)，其中 C/G/D 均由 E、ν、厚度直接确定。PBL 为对钢壳相对 UHPC 整体位移的正二次弹簧能：
\[
U_{PBL,s}=\frac12\sum_j c_{sj}\int_{0}^{a}[sA_s\psi_s(x,y_j)]^2dx.
\]
完整总势能 \(\Pi(\Delta,r,q)=U_c+U_++U_-+U_{PBL,+}+U_{PBL,-}\)。材料线弹性且 r 仅线性进入几何应变，故精确凝聚
\[
 r_*=-K_{rr}^{-1}f(\Delta,q),\qquad \widehat\Pi(\Delta,q)=\Pi(\Delta,r_*,q)
\]
后所得总能量关于 q 最高四次，残量 \(R=\partial_q\widehat\Pi\) 最高三次。对非负局部波幅 A±，完整 KKT：
\[
 R_W=0;\quad A_\pm\ge0,\ R_\pm\ge0,\ A_\pm R_\pm=0.
\]
满足 KKT 仅表示受限驻值；还需在允许扰动方向上检查二阶变分和加载连通性。

当前一致切线必须包含面内变量释放：
\[
 K^\mathrm{red}_{qq}=K_{qq}-K_{qr}K_{rr}^{-1}K_{rq}.
\]
完整材料二阶变分按单层写为 \(\int_0^a\int_0^b[\partial e_i^T\mathbb C_h\partial e_j+N^T\partial^2e_{ij}+\partial\kappa_i^T\mathbb D_h\partial\kappa_j]\,dy\,dx\)，PBL Hessian 另加。所有输入积分上下限严格是 x:0→a、y:0→b、厚度按各层中面从 −t_h/2 到 +t_h/2。

## 3. 路径 I：第一侧局部失稳 → 整体新模态失稳 → 第二侧局部失稳

定义理论阶段符号：L+ 表示上钢壳局部主导失稳、G 表示组合板整体新模态失稳、L− 表示下钢壳局部主导失稳。各事件之后原有模态继续按**同一非线性能量**演化，不重新采用另一套后屈曲应力公式。

路径候选：
\[
\mathrm{pre}\to L_+^{cr}\to L_+^{post}+G^{cr}\to L_+^{post}+G^{post}+L_-^{cr}\to L_+^{post}+G^{post}+L_-^{post}.
\]

如果在某区间 \(A_+>0,A_-=0\)，当前活动集 \(\mathcal A=\{W,A_+\}\) 满足
\[
R_W=R_+=0,\quad R_-\ge0.
\]
下钢壳从零边界解除约束：要求 \(R_-(A_-=0)\to0\)，并评估允许新增扰动二阶刚度。在活动子矩阵可逆时，条件刚度为
\[
K_{-\mid\mathcal A}=K_{--}-K_{-,\mathcal A}K_{\mathcal A,\mathcal A}^{-1}K_{\mathcal A,-}.
\]
仅仅 A− 从0变为正而没有连续的残量条件，不能称作第二侧屈曲。

“G 在 L+ 后另一次临界”**不能只由当前唯一 W 振幅非零识别**；W 可早已作为 L+ 的伴随变形。因此必须加入至少一个可竞争的整体独立模态 \(W_2\phi_2\)（保持 UHPC 连续、钢壳共享整体模态），在已形成 L+ 后的平衡状态对新增整体模态求当前条件 Hessian：
\[
 K_{G_2\mid\mathcal A}=K_{G_2G_2}-K_{G_2,\mathcal A}K_{\mathcal A,\mathcal A}^{-1}K_{\mathcal A,G_2}.
\]
在相应约束、驻值及可行扰动条件满足时 \(K_{G_2\mid\mathcal A}=0\) 才是新整体分岔候选。若 \(R_{W_2}|_{W_2=0}\neq0\)，该幅值本身被连续激发而不是保持为零等待新临界；此时以 Hessian 的新失稳方向/能量拓扑而不是 W2 首次非零作事件定义。

路径 I 的顺序成立当且仅当存在同一真实连通支路上相应临界 \(\Delta_{L+}<\Delta_{G\mid L+}<\Delta_{L-\mid L+G}\)。不能拿三个独立平直板的 Pcr 大小排序替代上述后临界状态判别。

## 4. 路径 II：第一侧局部失稳 → 第二侧局部失稳 → 整体新模态失稳

候选路径：
\[
\mathrm{pre}\to L_+^{cr}\to L_+^{post}+L_-^{cr}\to L_+^{post}+L_-^{post}+G^{cr}\to L_+^{post}+L_-^{post}+G^{post}.
\]

必要顺序：\(\Delta_{L+}<\Delta_{L-\mid L+}<\Delta_{G\mid L+L-}\)。在两个局部通道已经发展后：
\[
R_W=R_+=R_-=0,\qquad \mathbf K_T=\frac{\partial^2\widehat\Pi}{\partial(W,A_+,A_-)^2}.
\]
若追踪的稳定分支遇到 \(\lambda_{min}(K_T)=0\)，仍需看其临界特征向量是新的整体控制模式，还是原来某个局部模式的再失稳/折叠。为明确“新整体模式”，应保留前述第二个整体模态并在所有已发展模态共同调整时计算条件切线。

上述两种路径可以上下侧互换，还存在先整体再两侧、以及混合主导的单个共同临界特征模态。当 K_{WA} 不为零，两个孤立临界荷载相等不是“同时屈曲”的必要条件；需检查耦合 Hessian 的特征向量和特征值重数。

## 5. 为什么现有三元数值还不能认定这些路径实际发生

三元现有 W 一直作为唯一整体模态，局部 A+、A− 为非负；在含初始缺陷时，即使所有局部模态的独立临界尚未达到，W和A可能已被连续激发。特别地，式 \(w_s=(W_0+W)\phi+sA_s\psi_s\) 的几何交叉应变使 \(K_{WA}\ne0\)。因此所谓“UHPC 前屈曲→后屈曲”不能从 W 的符号或正负来判断。

本轮基于20个 FEM 端缩锚点、对每一端缩执行受约束的能量驻值数值求解（用前一个状态作初值并有备用启动）。这不是严格弧长连续支路的证明。BH020、BH032、BH050、BH060、BH070、BH085、BH100 在稀疏采样间出现 A− 由零转正同时 W 变号的跳变。各点虽然一阶 KKT 小、当前活动子空间 Hessian 正，但这些孤立可行驻值之间可能发生**根族跳跃**，不能直接标成“第二钢壳临界荷载”。

要认证复杂屈曲次序，需保留至少两个整体候选模态，并在固定 PBL 参数下密集追踪同一个连通分支、定位 Hessian 零特征方向、KKT 活动集解除与可能的 snap-through。该工作不能由20个稀疏 FEM 端缩点“连线”代替。

## 6. 九试件真实尺寸与本次演示假定

九件宽度 b: 250, 500, 1000, 1600, 2500, 3000, 3500, 4250, 5000 mm；均取轴向长度 a=2b，钢壳厚度每侧4 mm、UHPC厚度42 mm，钢材 E=206000 MPa,ν=0.30；UHPC E=43400 MPa,ν=0.20；无应力整体初始缺陷幅值 b/400。

为了与前轮已运行的理论计算严格保持同一个数学对象，钢壳固定整面 m+=m−=2,n+=n−=1，整体一阶 p=1，每侧一条中心PBL，γp=1。这里 **PBL 位置、γp 均未依据各试件真实连接刚度校核**；没有额外计入项目已有钢肋/腹板总面积 Aw=1332 mm² 的独立轴压贡献，也没有塑性、UHPC损伤/裂缝、接触压力或横向局部分区。因此这次是**明确的纯弹性几何基线否证计算**，不是完整实际试件承载力预测。

## 7. 同端缩 FEM 曲线对比结果

|Case|b/mm|FEM峰值端缩/mm|GS_DIRECT FEM峰值/MN|理论同点/MN|相对差异|
|---|---:|---:|---:|---:|---:|
|BH005|250|1.952|2.324|3.356|+44.4%|
|BH010|500|3.740|4.315|6.302|+46.0%|
|BH020|1000|7.067|7.850|11.827|+50.7%|
|BH032|1600|7.756|10.480|12.473|+19.0%|
|BH050|2500|8.512|11.630|13.666|+17.5%|
|BH060|3000|9.012|11.805|14.453|+22.4%|
|BH070|3500|11.026|11.858|17.639|+48.8%|
|BH085|4250|14.868|12.527|23.625|+88.6%|
|BH100|5000|17.478|13.486|27.632|+104.9%|

这里的“同点”严格是 FEM 峰值端缩下的理论压力，不是理论峰值 Pu。九件均为纯线弹性几何非线性，模拟区间内理论荷载总体上升，不能复现 FEM 持续下降段；不可通过重标记几类屈曲事件强行生成下降曲线。

**二阶稳定审计**：180个驻值点的当前活动子空间 Hessian 最小特征值均为正，KKT一阶误差相对于总轴力尺度极小。它们是受限局部稳定候选；根族连通、完整局部接触、材料强度、PBL真实刚度尚未认证。

## 8. 复算材料

- `ucft_geometric_elastic_analytic.py`：原始有限傅里叶应力/能量/虚功表达，完全符号谐波卷积精确空间积分。
- `ucft_fast_elastic.py`：把上述有限谐波压缩成精确四次多项式能量；随机状态与原程序能量相对差 <10^-15，反力差 <10^-8 N。
- `ucft_nine_fem_compare_fast.py`：以真实宽度和每件20个 FEM 端缩锚点求受限弹性能量驻值；不使用 FEM 荷载反标定理论。
- `ucft_path_audit.py`：当前局部活动集 KKT 和 Hessian 检验，标记可能的根族跃迁。
- `UCFT_九试件_GS_DIRECT_理论FEM同端缩逐点对比.csv`：180点详细值。
- `UCFT_九试件_GS_DIRECT_对比摘要.csv`：9件 FEM 峰值同端缩对照。
- `UCFT_九件三模态活动集与切线核验.csv`：180点根支审计。
- `UCFT_九试件_GS_DIRECT_理论FEM曲线总览.png`、`UCFT_九试件_三幅值活动路径审计.png`、`UCFT_九件GS_DIRECT逐件曲线.zip`：可视化。

## 9. 项目明确结论

当前已有理论可以统一描述前屈曲、整体/局部耦合、几何后屈曲和单侧约束；但使用一个 W 的三元近似**无法证实用户要求的两类三级独立失稳次序**。在不对 UHPC 作 PBL 分区的前提下，最小合理扩展是添加新的独立整体候选模态（以及在需要时的钢壳竞争波形），然后对真实当前平衡点依次进行活动集/特征值/连通分支判别。九件 FEM 曲线表明，纯弹性材料不具备重现实际峰后材料卸载的能力；这一物理局限不应通过屈曲状态标签替代真实应力机制。

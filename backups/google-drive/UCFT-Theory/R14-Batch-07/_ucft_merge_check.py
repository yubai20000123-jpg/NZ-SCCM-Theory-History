from pathlib import Path
import csv, math
import sympy as sp
p=sp.pi
D,a,b,m,n,c,eta,A,Nx=sp.symbols('D a b m n c eta A Nx', positive=True, real=True)
kx=2*p*m/a; ky=2*p*n/b
# exact analytic integration from trig orthogonality, no area discretization
Ub=sp.factor(D*a*b*A*A/8*(3*kx**4+2*kx*kx*ky*ky+3*ky**4))
G=sp.factor(3*a*b*A*A*kx*kx/8)
Up=sp.factor(3*eta*c*a*A*A) # central PBL, n odd
kcrit=sp.simplify(sp.cancel(((Ub+Up)/G)*b*b/(p*p*D)))
beta,gamma=sp.symbols('beta gamma', positive=True)
k1=sp.factor(kcrit.subs({m:1,n:1,a:beta*b,eta*c:gamma*p**4*D/b**3}))
kZ=sp.Rational(2,3)*(6/beta**2+(6+3*gamma)*beta**2+4)
assert sp.simplify(k1-kZ)==0,(k1,kZ)
# bending and axial geometric coefficients compared directly against Zhang (6)
U_z=sp.pi**4*D*A**2*(6*b/a**3+6*a/b**3+4/(a*b))
G_z=sp.Rational(3,2)*Nx*sp.pi**2*b/a*A**2
assert sp.simplify(Ub.subs({m:1,n:1})-U_z)==0
assert sp.simplify(Nx*G.subs({m:1,n:1})-G_z)==0
# odd/even whole-domain coupling for global phi=sin(pi x/a)sin(pi y/b)
Ix=8*a*m*m/(p*(4*m*m-1)); Iy=8*b*n*n/(p*(4*n*n-1))
Iphipsi=sp.simplify(Ix*Iy)
Igradx=sp.simplify((p/a)**2*Iphipsi)
assert sp.simplify(Igradx-64*m*m*n*n*b/(a*(4*m*m-1)*(4*n*n-1)))==0
# table single midline spring; second transverse wave zero line deflection, continuum longitudinal m optimal
rows=[]
for gam in [0,1,4,10,20,30,40,48,60]:
  betaopt=(2/(2+gam))**.25
  k_one=(2/3)*(6/betaopt**2+(6+3*gam)*betaopt**2+4)
  k_double=128/3
  rows.append((gam,betaopt,k_one,k_double,'横向单波' if k_one<k_double else '横向双波'))
with open('/mnt/data/UCFT_张宁PBL解析屈曲对照.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['gamma_p','beta_opt_单横波','k_单横波','k_双横波','选取较低临界值']);w.writerows(rows)
contents = r'''# UCFT：周思铭整体稳定 + 云露钢壳多波大挠度 + 张宁PBL支承——连续板解析耦合执行稿

状态：**完成几何及虚功母式与线弹性积分复核；非线性九试件 P–Δ / Pu 未计算**。本稿不是原三篇论文现成组合式；跨文献的连续相对位移支承及当前态材料映射属于本项目新增假设。

## 0. 文献出发点及校核范围

- 周思铭，第五章式(5-2)～(5-5)、(5-19)：四边简支正交各向异性板能量、Navier整体模态与弹性临界载荷。原文式(5-2)与式(5-10)存在前置1/2表述不一致；以下取变分正确的标准能量写法，并用式(5-19)复核。
- 云露，式(2-19)～(2-23)：钢壳外鼓形函数、相同初缺陷函数、Kármán几何与Airy膜力兼容。云露原文含单一横向鼓波；此处横向整数波数n为明确推广，不冒充原文。
- 张宁，式(1)～(8)及(15)～(20)：线弹性钢壳弯曲/几何刚度、PBL连续支承c=k_p/d与可选加劲肋弯曲能。正文(19)与(20)有常数不一致；本稿只把(8)作为精确复核标尺，不混用(19)/(20)。

## 1. 唯一整板坐标和不按PBL切割的形函数

板面：0≤x≤a（轴压）、0≤y≤b（横向）。组合中面z=0；UHPC为−t_c/2≤z≤t_c/2；上、下钢壳中心 z_s^±=±(t_c+t_s^±)/2，钢壳自身厚度变量ζ∈[−t_s^±/2,t_s^±/2]。

演示用最低阶整体模态：φ=sin(πx/a)sin(πy/b)。如果整体稳定要求p个轴向半波，则只将第一正弦改为sin(pπx/a)；完整理论不把p和钢壳局部m混为一个波数。

云露整面多波推广：ψ_mn=(1−cos(2mπx/a))(1−cos(2nπy/b))，m,n∈正整数。

初始整体W_g0=W0φ；新增整体w_g=Wφ。UHPC只有整体w_c=w_g。

对于s=+1上、s=−1下：初始钢壳W_s0=W0φ+s A_s0ψ_msn_s；当前钢壳W_st=(W0+W)φ+s(A_s0+A_s)ψ_msn_s；新增钢壳w_s=Wφ+s A_s ψ_msn_s。

不设置UHPC局部分区幅值，也不把PBL当作整板外部固定支座。为表达单向外鼓，取A_s≥0，且ψ_mn≥0；该受限形函数不能自动给出真实接触压力或局部围压。

## 2. 位移与材料应变（从初始无应力几何计增量）

采用二维公共面内位移u=−(Δ/a)x+u_f(x,y)，v=v_f(x,y)。一个实际可执行的最小低阶实例为u_f=U sin(2πx/a)sin(πy/b)，v_f=V0(y−b/2)+V sin(πx/a)sin(2πy/b)。这只是小型试探空间；可增加面内谐波而不分割UHPC。

定义几何膜应变的三个分量：
ε_x^c=∂u/∂x+1/2[((W0+W)φ_x)^2−(W0φ_x)^2]；
ε_y^c=∂v/∂y+1/2[((W0+W)φ_y)^2−(W0φ_y)^2]；
γ_xy^c=∂u/∂y+∂v/∂x+[(W0+W)^2−W0²]φ_xφ_y。

整体新增曲率κ_g=[−Wφ_xx,−Wφ_yy,−2Wφ_xy]。UHPC任意厚度点：ε_c(z)=[ε_x^c,ε_y^c,γ_xy^c]+z κ_g。

钢壳s的中面额外几何项由其自身完整斜率平方**严格展开**：
Q_g=W²+2W0W；Q_l,s=A_s²+2A_s0A_s；Q_cross,s=WA_s+W0A_s+WA_s0。

ε_x^{s,m}=∂u/∂x+(Q_g/2)φ_x²+(Q_l,s/2)ψ_x²+s Q_cross,s φ_xψ_x；
ε_y^{s,m}=∂v/∂y+(Q_g/2)φ_y²+(Q_l,s/2)ψ_y²+s Q_cross,s φ_yψ_y；
γ_xy^{s,m}=∂u/∂y+∂v/∂x+Q_g φ_xφ_y+Q_l,s ψ_xψ_y+s Q_cross,s(φ_xψ_y+φ_yψ_x)。

钢壳厚度点：
ε_s(ζ)=[ε_x^{s,m},ε_y^{s,m},γ_xy^{s,m}]+z_s κ_g+ζ[κ_g+sκ_l,s]，
κ_l,s=[−A_s ψ_xx,−A_sψ_yy,−2 A_sψ_xy]。

这一表达是公共整体面内坐标 + 钢壳附加局部位移的受限运动学；**不代表钢-UHPC面在所有点完全粘结，也不计算真实界面剪滑/接触力分布**。

## 3. 材料映射及统一虚功

在上述每个材料点，UHPC取指定的二维平面应力当前态σ_c=M_c(ε_c)；钢壳取σ_s=M_s(ε_s)，须满足选定Mises规则。材料当前态若为具有路径依赖的J2塑性，不能凭空把σ写成唯一总应变势能；必须用应力虚功表示。

对每个广义变量q_j∈{U,V0,V,W,A+,A−}，方程：
R_j = ∫_{V_c}σ_c·∂ε_c/∂q_j dV + ∫_{V_s+}σ_s+·∂ε_s+/∂q_j dV + ∫_{V_s−}σ_s−·∂ε_s−/∂q_j dV + ∂U_PBL/∂q_j =0。

点号为[σ_x,σ_y,τ_xy]与[δε_x,δε_y,δγ_xy]的功共轭乘积。端缩Δ为控制量而非未知；总反力由：P=−(1/a)∫_{V_c∪V_s+∪V_s−}σ_x dV，若显式计算PBL钢肋的轴向受力才另加相应反力。

例如（给定一侧s，钢壳面外ψ=ψ_msns），对其局部幅值的完整内力虚功：
R_As=∫_{V_s}{σ_x[(A_s0+A_s)ψ_x²+s(W0+W)φ_xψ_x−sζψ_xx]+σ_y[(A_s0+A_s)ψ_y²+s(W0+W)φ_yψ_y−sζψ_yy]+τ_xy[2(A_s0+A_s)ψ_xψ_y+s(W0+W)(φ_xψ_y+φ_yψ_x)−2sζψ_xy]}dV +∂U_PBL/∂A_s=0。

注意其中含有WA_s、W0A_s及WA_s0的交叉项，不能把钢壳与UHPC作为独立P–W曲线相加。

## 4. 张宁PBL支承的相对位移推广

第j条纵向PBL线在y=y_j，等效弹性参数c_j=k_pj/d_j，η_j为模式非均匀系数。对s侧：
U_PBL,s = (1/2) Σ_j η_j c_j ∫_0^a [w_s(x,y_j)−w_g(x,y_j)]²dx。

不再将**整个组合板的整体Wφ**错误地纳入外部弹簧恢复能。

带入整面ψ_mn，解析积分：
∫_0^a(1−cos(2mπx/a))²dx=3a/2；
U_PBL,s=(3a/4) A_s² Σ_j η_jc_j [1−cos(2nπy_j/b)]²；
∂U_PBL,s/∂A_s=(3a/2)A_s Σ_j η_jc_j[1−cos(2nπy_j/b)]²。

单条中心PBL（y=b/2），n为奇数时：U_PBL=3ηca A_s²，正是张宁(6)式的对应项；n为偶数时该项严格为0，因为钢壳在中线无相对鼓曲。若钢壳在中线满足理想固支，此处应改用满足约束的n（如n=2），不能再对同一线重复加入无限刚度弹簧。

张宁式(15)/(16)另有加劲肋弯曲能/其受压外力势能。当前基线仅计PBL支承能，不独立计钢肋轴力。若将肋EI及肋轴压引入，须同时将对应钢肋材料体积、预压分配和端缩反力加入完整模型，不能仅加正刚度而不加轴压几何刚度。

## 5. 钢壳弹性屈曲：全部解析积分（不是Gauss）

设kx=2mπ/a，ky=2nπ/b；仅本节为了校核写出两个真实波数的波矢缩写。单侧钢壳各项系数：
U_b,s=D_s ab A_s²/8 [3kx⁴+2kx²ky²+3ky⁴]；
−V_geo,s=N_x,s·3ab A_s² kx²/8；
U_PBL,s=(3a/4)A_s² Σ_j η_jc_j[1−cos(2nπy_j/b)]²。

其中D_s=E_s t_s³/[12(1−ν_s²)]，N_x,s为钢壳单位横向宽度上的轴向压力。

非零局部临界状态给出：
N_cr,s=[D_s ab(3kx⁴+2kx²ky²+3ky⁴)/8+(3a/4)Σ_j η_jc_j(1−cos(2nπy_j/b))²]/[3ab kx²/8]。

以β=a/b，σ_cr=kπ²D_s/(b²t_s)定义一般整面多波的局部稳定系数：

k_mn = 4m²/β² + 8n²/3 + 4n⁴β²/m² + [β² b³/(2π⁴D_s m²)]Σ_j η_jc_j [1−cos(2nπy_j/b)]²。

对单中心线、m=n=1，γ_p=ηcb³/(π⁴D_s)，上式严格还原张宁(8)：
k=(2/3)[6/β²+6β²+3γ_pβ²+4]。

连续最优β=[2/(2+γ_p)]^(1/4)。无PBL：β=1，k=10.6666667；γ_p=1：β≈0.903602，k≈12.464626。中心PBL强约束后横向双波n=2的参考临界k=128/3≈42.666667，对应张宁原文报告四舍五入42.68。此处是连续最优半波长度的参考，实际有限a/b整数m必须单独比较。

## 6. 整体弹性回归（周思铭）

对四边简支连续整体 φ_p=sin(pπx/a)sin(πy/b)，正交各向异性有效刚度Dx,Dy,H（H=Dxy+Dμ）：
U_g=ab W²/8 [Dx(π/b)^4+Dy(pπ/a)^4+2H(pπ/a)²(π/b)²]；
V_g=−N_x,tot abW²(pπ/a)²/8。

从驻值：
N_cr,g(p)=π²[Dx a²/(p²b⁴)+Dy p²/a²+2H/b²]。

**防止双计刚度**：真正非线性分析中若已对UHPC及上下钢壳做完整厚度应力积分，就不再额外添加上式的整体U_g。Dx,Dy,H只用于线弹性回归检查或由三层截面解析积分获得后作为等效输入。

## 7. 同一整面面积内，整体–局部耦合是否消失？

以p=1整体模态，上下钢壳同一m,n局部模态，全域解析积分得：
∫_Ω φ ψ_mn dxdy =64m²n²ab/[π²(4m²−1)(4n²−1)]；
∫_Ω φ_x (ψ_mn)_x dxdy =64m²n² b/[a(4m²−1)(4n²−1)]。

例如m=n=1、a=b时，后者为64/9≈7.111111；不是0。总钢壳Kármán膜应变含有s(WA+W0A+WA0)φ_xψ_x和其横向、剪切对应项。

若整体轴向半波p为偶数，以上两个**均匀线弹性全域交叉积分**可因对称性为0；但局部几何交叉项在点上仍存在，非线性材料加权后不能直接宣布耦合为零。因此必须使用完整板域积分，而不是随意抽取一个局部子板后倍乘。

## 8. 耦合结构与当前执行结果

正式低阶6个广义变量是{U,V0,V,W,A+,A−}（Δ控制），六个R=0同时求；不先单独求钢壳曲线再加UHPC曲线。

在线性预屈曲且面内自由度已凝聚的局部–整体3×3校核矩阵中，允许的结构是：
[K_WW,K_W+,K_W−; K_+W,K_++,0; K_−W,0,K_−−]，其中K_W±既有钢壳弯曲/几何耦合又有材料导致的相容耦合，K_±±显式包含PBL支承项；凝聚面内自由度以后，K_+−一般不再等于0，不能把这一矩阵当成非线性完整Jacobian。

**本轮已核验**：不依赖材料参数的一般m,n钢壳积分；张宁(6)/(8)精确回归；中心线单横波/双横波切换；周思铭整体临界式；全域几何交叉积分。**尚未核验**：三种非线性材料算子的共同二维精确解析后端、九试件真实P–Δ路径和Pu。故当前不报告虚构的九试件峰值。'''
path=Path('/mnt/data/UCFT_周思铭云露张宁_连续板耦合解析母式_R01.md')
path.write_text(contents,encoding='utf-8')
print('SOURCE REPRODUCTIONS PASS: Zhang(6) energy, Zhang(8) k coefficient')
print('kcrit:',sp.sstr(kcrit))
print('coupling integral I_phi_x_psi_x:',sp.sstr(Igradx))
print('Wrote',path,'chars',len(contents))
for row in rows: print('%2d βopt=%.6f k1=%.6f k2=%.6f %s'%row)

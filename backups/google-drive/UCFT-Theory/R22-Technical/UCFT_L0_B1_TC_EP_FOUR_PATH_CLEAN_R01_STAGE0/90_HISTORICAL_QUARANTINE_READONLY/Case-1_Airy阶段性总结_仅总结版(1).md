# UCFT 板轴压承载力理论体系 v5-all-buckling：Case-1 Airy 阶段性总结

## 0. 文件定位

本文件用于固化 Case-1 的阶段性理论成果，作为后续 Case-2、Case-3 以及总体系整理时的项目来源补丁文件。

当前阶段不继续解释 FEM 位移差异。位移差异暂作为未闭合疑问保留，因为 FEM 加载参考点位移、端部柔度、接触压密、多模态局部化，以及 FEM 与试验位移不匹配等因素均可能影响位移口径。Case-1 当前优先固化承载力理论链条。

---

## 1. Case-1 固定参数与对象边界

Case-1 几何参数：

\[
B_c=1600\ \mathrm{mm},\quad a_c=1600\ \mathrm{mm}
\]

\[
t_c=42\ \mathrm{mm},\quad t_s=4\ \mathrm{mm}
\]

\[
t_{eq}=t_c+2t_s=50\ \mathrm{mm}
\]

\[
B_s=120\ \mathrm{mm},\quad B_s/t_s=30
\]

整板初始缺陷：

\[
\eta_0=\frac{B_c}{400}=4.0\ \mathrm{mm}
\]

局部钢壳初始缺陷：

\[
A_0^+=A_0^-=0.30\ \mathrm{mm}
\]

PBL 处理边界：

1. PBL 不作为独立轴压承载项；
2. PBL 不作为显式弹簧能量项；
3. PBL 只作为局部钢壳子板强固支边界；
4. 总轴力仍来自 UHPC 核心与上下钢壳：

\[
N=N_c+N_s^++N_s^-
\]

不得写成：

\[
N=N_c+N_s^++N_s^-+N_{PBL}
\]

---

## 2. 材料本构边界

UHPC 受压：

\[
f_c=141.1\ \mathrm{MPa}
\]

\[
E_c=43400\ \mathrm{MPa}
\]

\[
\varepsilon_{c0}=0.0035
\]

钢材：

\[
f_y=355\ \mathrm{MPa}
\]

\[
E_s=206000\ \mathrm{MPa}
\]

Ramberg–Osgood 参数：

\[
p=0.0005,\quad n=10
\]

钢材屈服平台正则：

\[
E_{s,t}^{pl}=10^{-5}E_s
\]

仅作为数值正则化，不得使钢应力超过：

\[
f_y=355\ \mathrm{MPa}
\]

---

## 3. Case-1 关键节点与理论层级

钢壳均匀屈服节点：

\[
N_y=10.974\ \mathrm{MN}
\]

弹性整板临界节点：

\[
N_{cr,g}^{E}=28.176\ \mathrm{MN}
\]

钢壳屈服左侧切线刚度下整板临界节点：

\[
N_{cr,g}^{T-}=11.950\ \mathrm{MN}
\]

均匀材料峰值上限：

\[
N_{mat,u}=14.026\ \mathrm{MN}
\]

其中：

\[
N_{mat,u}=A_cf_c+A_{s,total}f_y
\]

该值是材料均匀压缩上限，不是整板稳定控制极限。

---

## 4. Case-1 推导过程总结

### 4.1 Airy-1：整板 Airy-Galerkin 后屈曲骨架

整板挠度：

\[
w=\eta\psi
\]

初始缺陷：

\[
w_0=\eta_0\psi
\]

其中：

\[
\psi(X,Y)=\sin(\alpha X)\sin(\beta Y)
\]

\[
\alpha=\frac{\pi}{a_c},\quad \beta=\frac{\pi}{B_c}
\]

Kármán 几何源项为：

\[
\mathcal G(X,Y)
=
\frac12(\eta^2-\eta_0^2)\alpha^2\beta^2
[
\cos(2\alpha X)+\cos(2\beta Y)
]
\]

Airy 应力函数采用最小形式：

\[
\Phi
=
\frac12N_0Y^2
+
\phi_X\cos(2\alpha X)
+
\phi_Y\cos(2\beta Y)
\]

膜力：

\[
N_X=\Phi_{,YY},\quad N_Y=\Phi_{,XX},\quad N_{XY}=-\Phi_{,XY}
\]

方板 Case-1 下，得到 Airy-1 后屈曲骨架：

\[
N(\eta)
=
\frac{4\pi^2D_g}{B_c}
\frac{\eta-\eta_0}{\eta}
+
\frac{A_g\pi^2}{8B_c}
(\eta^2-\eta_0^2)
\]

该式说明 Airy 膜力场可以提供整板后屈曲承载储备，但若 \(A_g,D_g\) 保持常数，则路径不会自然出现材料非线性峰值。

---

### 4.2 Airy-2：非线性材料均匀轴力闭合的失败

Airy-2 采用：

\[
N_{mat}(\varepsilon_0)
=
B_c[
t_c\sigma_c(\varepsilon_0)
+
2t_s\sigma_s(\varepsilon_0)
]
\]

并令：

\[
N_{mat}(\varepsilon_0)=N_{Airy}(\eta,\varepsilon_0)
\]

计算得到：

\[
N_{u,1}^{Airy-2}=14.026\ \mathrm{MN}
\]

该值重新退化为：

\[
N_{mat,u}=14.026\ \mathrm{MN}
\]

原因是材料端仍然只认识均匀平均应变：

\[
\varepsilon_0
\]

而没有引入局部层合应变：

\[
\varepsilon_X(X,Y,z)
\]

因此 Airy-2 被判定为“均匀材料轴力闭合上限”，不能作为 Case-1 最终承载力。

---

### 4.3 Airy-2b：单向局部应变积分，下限候选

Airy-2b 将材料轴力升级为层合局部应变积分：

\[
\varepsilon_X(X,Y,z)
=
\varepsilon_X^0(X,Y)
-
z(\eta-\eta_0)\psi_{,XX}
\]

并用 UHPC、钢材本构对 \(X,Y,z\) 积分。

Airy-2b-u 结果：

\[
N_{u,1}^{Airy-2b}=9.788\ \mathrm{MN}
\]

对应：

\[
\eta_u=20.46\ \mathrm{mm}
\]

\[
\varepsilon_{0,u}=0.002007
\]

\[
\Delta_u=3.522\ \mathrm{mm}
\]

判断：

\[
N_{u,1}^{Airy-2b}<N_y
\]

说明它避免了均匀材料峰值退化，但由于只采用单向 \(\varepsilon_X\) 和 \(M_X\)，可能过度放大了局部曲率损伤，因此被定位为偏保守下限候选。

---

### 4.4 Airy-2c：完整层合平面应力与混合 Airy 项

Airy-2c 引入完整平面应变向量：

\[
\boldsymbol\varepsilon(X,Y,z)
=
\begin{bmatrix}
\varepsilon_X\\
\varepsilon_Y\\
\gamma_{XY}
\end{bmatrix}
\]

完整曲率向量：

\[
\boldsymbol\kappa
=
\begin{bmatrix}
\Delta\kappa_X\\
\Delta\kappa_Y\\
\Delta\kappa_{XY}
\end{bmatrix}
\]

并采用混合 Airy 项：

\[
\Phi
=
\frac12N_0Y^2
+
\phi_X\cos(2\alpha X)
+
\phi_Y\cos(2\beta Y)
+
\phi_{XY}\cos(2\alpha X)\cos(2\beta Y)
\]

对于 Case-1 方板一阶模态，兼容源项中没有：

\[
\cos(2\alpha X)\cos(2\beta Y)
\]

因此计算得到：

\[
\phi_{XY}=0
\]

Airy-2c 结果：

\[
N_{u,1}^{Airy-2c}=11.770\ \mathrm{MN}
\]

\[
\eta_u^{Airy-2c}=21.27\ \mathrm{mm}
\]

\[
\varepsilon_{0,u}^{Airy-2c}=0.002591
\]

\[
\Delta_u^{Airy-2c}=4.482\ \mathrm{mm}
\]

\[
\sigma_s^{max}=355.0\ \mathrm{MPa}
\]

\[
\sigma_c^{max}=141.10\ \mathrm{MPa}
\]

排序为：

\[
N_{u,1}^{Airy-2b}
<
N_y
<
N_{u,1}^{Airy-2c}
<
N_{cr,g}^{T-}
<
N_{u,1}^{2DOF}
<
N_{mat,u}
\]

即：

\[
9.788
<
10.974
<
11.770
<
11.950
<
12.882
<
14.026
\ \mathrm{MN}
\]

Airy-2c 被确定为 Case-1 当前推荐整板理论值。

---

### 4.5 Airy-3a：局部钢壳峰前稳定校核

解锁局部鼓曲自由度：

\[
A^+,\quad A^-
\]

但先沿 Airy-2c 路径做后处理局部稳定校核。

局部钢壳半波数：

\[
m_\ell=13
\]

局部模态长宽比：

\[
\lambda_\ell=\frac{a_c/m_\ell}{B_s}=1.026
\]

PBL 间强固支边界取：

\[
k_\ell=6.97
\]

弹性局部屈曲应力：

\[
\sigma_{cr,\ell}^{E}=1441.9\ \mathrm{MPa}
\]

R-O 屈服左侧切线局部屈曲应力：

\[
\sigma_{cr,\ell}^{T,y-}=369.6\ \mathrm{MPa}
\]

与：

\[
f_y=355\ \mathrm{MPa}
\]

比较，峰值点局部稳定指标：

\[
K_{AA}^{T,n}
=
\frac{369.6}{355}-1
=
0.041>0
\]

因此局部钢壳鼓曲未在 Airy-2c 峰值前发生。

所以：

\[
N_{u,1}^{Airy-3a}=N_{u,1}^{Airy-2c}=11.770\ \mathrm{MN}
\]

---

### 4.6 Airy-3b：峰后局部塑性鼓曲演化

Airy-3b 不折减峰值，只研究峰后局部钢壳塑性鼓曲发展。

结论：

\[
N_{u,1}^{Airy-3b}=11.770\ \mathrm{MN}
\]

峰值点：

\[
A_u^+=A_u^-=0.30\ \mathrm{mm}
\]

峰后局部鼓曲启动点约为：

\[
\eta_{\ell,start}\approx21.8\ \mathrm{mm}
\]

\[
N_{\ell,start}\approx11.76\ \mathrm{MN}
\]

\[
\Delta_{\ell,start}\approx4.51\ \mathrm{mm}
\]

峰后局部鼓曲对称发展：

\[
A^+=A^-
\]

典型峰后节点：

\[
A^\pm\approx1.0\ \mathrm{mm}
\quad\Rightarrow\quad
N\approx11.49\ \mathrm{MN}
\]

\[
A^\pm\approx2.0\ \mathrm{mm}
\quad\Rightarrow\quad
N\approx10.10\ \mathrm{MN}
\]

\[
A^\pm\approx2.7\ \mathrm{mm}
\quad\Rightarrow\quad
N\approx8.49\ \mathrm{MN}
\]

因此局部钢壳塑性鼓曲主要用于解释峰后路径变柔与承载退化，不用于峰前折减承载力。

---

### 4.7 Airy-4a：位移口径疑问暂存

Airy-4a 建立了理论端缩与 FEM 位移口径之间的映射：

\[
\Delta_{FE}
=
\Delta_g
+
\Delta_{end}
+
\Delta_{contact}
+
\Delta_{loc}
+
\Delta_{multi}
+
\Delta_{meas}
\]

Case-1 中：

\[
\Delta_{g,u}=4.482\ \mathrm{mm}
\]

\[
\Delta_{FE,u}=7.925\ \mathrm{mm}
\]

\[
\Delta_{gap}=3.443\ \mathrm{mm}
\]

局部鼓曲若单独解释该差值，需要：

\[
A_{req}=3.65\ \mathrm{mm}
\]

但峰值点：

\[
A_u=0.30\ \mathrm{mm}
\]

所以局部鼓曲不能单独解释 FEM 峰值位移偏大。该问题暂不继续解释，因为 FEM 位移本身可能包含端部、接触、加载参考点口径、数值设置及与试验位移不匹配等不确定性。Case-1 阶段性总结保留该疑问，不再用位移差异反向修改理论承载力。

---

## 5. Case-1 最终推荐结论

Case-1 推荐理论峰值：

\[
\boxed{
N_{u,1}^{theory}=11.770\ \mathrm{MN}
}
\]

对应：

\[
\boxed{
\eta_u=21.27\ \mathrm{mm}
}
\]

\[
\boxed{
\varepsilon_{0,u}=0.002591
}
\]

\[
\boxed{
\Delta_{g,u}=4.482\ \mathrm{mm}
}
\]

与 FEM 峰值比较：

\[
N_{u,FE}=11.723\ \mathrm{MN}
\]

相对偏差：

\[
\frac{11.770-11.723}{11.723}
=
0.4\%
\]

但该吻合不作为调参依据，只作为验证对比。

---

## 6. Case-1 最终机制描述

Case-1 的峰前控制机制：

\[
\boxed{
\text{局部钢壳屈服}
\rightarrow
\text{整板 Airy 膜力场发展}
\rightarrow
\text{UHPC 局部压区达到峰值}
\rightarrow
\text{整板路径达到峰值}
}
\]

Case-1 的峰后退化机制：

\[
\boxed{
\text{UHPC 局部峰后扩展}
+
\text{局部钢壳塑性鼓曲发展}
\rightarrow
\text{峰后路径变柔并承载下降}
}
\]

最终控制机制表述：

\[
\boxed{
\text{Case-1 为整板 Airy 后屈曲 + 层合局部材料峰值控制，局部钢壳鼓曲不在峰前控制承载力，但参与峰后退化。}
}
\]

---

## 7. Case-1 风险与边界

1. 本理论不是有限元；
2. FEM 只作为验证，不参与理论参数确定；
3. 不使用 \(\alpha=0.025\)、\(\chi=0.012\)；
4. PBL 不作为独立轴压承载项；
5. PBL 不作为显式弹簧能量项；
6. PBL 只作为局部钢壳子板强固支边界；
7. \(N_{mat,u}=14.026\ \mathrm{MN}\) 是均匀材料峰值上限，不作为稳定承载力；
8. \(N_{u,1}^{2DOF}=12.882\ \mathrm{MN}\) 是旧二自由度膜能模型上限候选；
9. \(N_{u,1}^{Airy-2b}=9.788\ \mathrm{MN}\) 是单向局部应变积分偏保守下限；
10. \(N_{u,1}^{Airy-2c}=N_{u,1}^{Airy-3a}=N_{u,1}^{Airy-3b}=11.770\ \mathrm{MN}\) 是当前 Case-1 推荐理论值；
11. 理论端缩 \(\Delta_g\) 与 FEM 参考点位移不是同一物理量；
12. 位移差异暂作为未闭合疑问保留，不用于反向修改承载力理论。

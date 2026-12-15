# D15R v0.5.5 手算校核：正交材料基与精确向量算子

## 1. 缩放区间

归一化单轴应变认证域为

\[
-1.60\le e\le 0.35.
\]

其中心和半区间为

\[
c=\frac{-1.60+0.35}{2}=-\frac58,
\qquad
h=\frac{0.35-(-1.60)}{2}=\frac{39}{40}.
\]

定义材料应变张量

\[
\mathbf E=
\begin{bmatrix}
\varepsilon_x & \gamma_{xy}/2\\
\gamma_{xy}/2 & \varepsilon_y
\end{bmatrix},
\qquad
\mathbf Q=\frac{\mathbf E-c\mathbf I}{h}.
\]

单轴Chebyshev基不先转换为高阶原始单项式，而是直接保持为

\[
T_n(\mathbf Q).
\]

## 2. 二阶Chebyshev算子的完整手算

Chebyshev递推为

\[
T_0(\mathbf Q)=\mathbf I,
\qquad
T_1(\mathbf Q)=\mathbf Q,
\qquad
T_2(\mathbf Q)=2\mathbf Q^2-\mathbf I.
\]

对于二维对称张量，Cayley–Hamilton恒等式为

\[
\mathbf E^2-I_1\mathbf E+I_2\mathbf I=\mathbf0,
\]

其中

\[
I_1=\operatorname{tr}\mathbf E,
\qquad
I_2=\det\mathbf E.
\]

所以

\[
\mathbf E^2=I_1\mathbf E-I_2\mathbf I.
\]

又有

\[
\mathbf Q^2
=\frac{\mathbf E^2-2c\mathbf E+c^2\mathbf I}{h^2},
\]

代入后得到

\[
T_2(\mathbf Q)
=
\left[
\frac{2(c^2-I_2)}{h^2}-1
\right]\mathbf I
+
\left[
\frac{2(I_1-2c)}{h^2}
\right]\mathbf E.
\]

代入

\[
c=-\frac58,
\qquad h=\frac{39}{40},
\]

可得

\[
\boxed{
T_2(\mathbf Q)=a_2(I_2)\mathbf I+b_2(I_1)\mathbf E
}
\]

其中

\[
a_2=rac{2\left(\frac{25}{64}-I_2\right)}{(39/40)^2}-1,
\]

\[
b_2=rac{2\left(I_1+\frac54\right)}{(39/40)^2}.
\]

这说明正交基可以直接转化为有限各向同性向量算子，不需要先形成病态的24阶原始单项式系数。

## 3. 不变量势 \(W=I_2\) 的向量算子

对于二维应变张量，

\[
\frac{\partial I_2}{\partial\mathbf E}
=I_1\mathbf I-\mathbf E.
\]

因此

\[
\boxed{
\boldsymbol\sigma^{(I_2)}=I_1\mathbf I-\mathbf E
}
\]

展开到工程分量：

\[
\sigma_x=\varepsilon_y,
\qquad
\sigma_y=\varepsilon_x,
\qquad
\tau_{xy}=-\frac{\gamma_{xy}}{2}.
\]

程序直接把该应力算子与

\[
\boldsymbol\varepsilon_{,r},
\qquad
\boldsymbol\varepsilon_{,q}
\]

相乘并使用精确三角矩和厚度矩消去空间变量。得到的两个残量多项式与历史D15中

\[
\int I_2\,dV
\]

分别对 \(r\)、\(q\) 求导的结果逐项完全相同。

## 4. 十二组符号等价校核

本轮对下列12个基分别建立两条独立路径：

1. 直接向量算子组装残量；
2. D15精确能量矩对广义变量求导。

基包括：

\[
\frac{p_2}{2},\frac{p_3}{3},\frac{p_4}{4},
\frac{p_5}{5},\frac{p_6}{6},
I_2,I_1I_2,I_1^2I_2,I_1^3I_2,I_2^2,I_1I_2^2,I_2^3.
\]

对每一项均检查

\[
R_r^{\mathrm{operator}}-R_r^{\mathrm{energy}}\equiv0,
\]

\[
R_q^{\mathrm{operator}}-R_q^{\mathrm{energy}}\equiv0.
\]

结果为

\[
\boxed{12/12\ \text{全部符号恒等通过}}.
\]

这里没有使用Gauss、Simpson、自适应积分或空间采样。

## 5. 一个材料点的人工代入

取

\[
e_1=0.20,
\qquad e_2=-1.00,
\]

则

\[
I_1=-0.80,
\qquad I_2=-0.20.
\]

### 普通混凝土

冻结源模型：

\[
(s_1,s_2)_{\mathrm{src}}=(0.0709722,-1.0000000).
\]

v0.5.5正交候选：

\[
(s_1,s_2)_{\mathrm{ortho}}=(0.0647886,-0.8665363).
\]

取 \(f_c=40\ \mathrm{MPa}\)，得到

\[
(\sigma_1,\sigma_2)
=(2.5915,-34.6615)\ \mathrm{MPa}.
\]

该点压向误差约为13.35%，说明普通混凝土候选尚不能冻结。

### UHPC

冻结源模型：

\[
(s_1,s_2)_{\mathrm{src}}=(0.1789952,-0.9662687).
\]

v0.5.5正交候选：

\[
(s_1,s_2)_{\mathrm{ortho}}=(0.1789127,-0.9299567).
\]

取 \(f_c=141.1\ \mathrm{MPa}\)，得到

\[
(\sigma_1,\sigma_2)
=(25.2446,-131.2169)\ \mathrm{MPa}.
\]

UHPC该点应力较接近冻结源，但共同体系仍必须由普通混凝土和UHPC同时通过后才能发布。

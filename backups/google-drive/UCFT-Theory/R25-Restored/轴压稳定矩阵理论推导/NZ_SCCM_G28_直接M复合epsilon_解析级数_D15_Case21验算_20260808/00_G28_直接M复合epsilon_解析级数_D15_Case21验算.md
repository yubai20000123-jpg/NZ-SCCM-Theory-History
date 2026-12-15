# NZ-SCCM G28：直接将二维材料关系代入连续应变场后的解析级数/D15闭合

## 0. 本轮边界

本轮不再构造材料点云，不拟新的二维代理面，不做空间高斯积分，也不做材料点 Newton。

正式数学链：

\[
\mathbf E(X,Y,\zeta;\delta,A)
\rightarrow
\boldsymbol\sigma=\mathcal M(\mathbf E)
\rightarrow
\text{解析级数}
\rightarrow
D15\text{逐项精确矩}
\rightarrow
P(\delta,A),R_A(\delta,A).
\]

Case 21 只作为**解析积分机制验算**，不是新的正式 Pcr/Pu 预测。

---

## 1. 当前可无争议直接闭式使用的 NC 核心

Nguyen 的未损伤混凝土采用 equivalent-uniaxial strain + Saenz 压缩骨架。
当前 G18 已接受的二维结构为：

\[
\boldsymbol\sigma=
U(\mathbf E_u)
+
J_2[A(J_1,J_2)\mathbf I+B(J_1,J_2)\mathbf E_u].
\]

其中

\[
J_1=\operatorname{tr}\mathbf E_u,\qquad J_2=\det\mathbf E_u.
\]

Case 21 的本轮验算取 A=0 的轴线状态。此时：

\[
\mathbf E_u/\varepsilon_p=
\begin{bmatrix}0&0\\0&-D\end{bmatrix},
\]

所以

\[
J_2=0
\]

严格成立，二维 interaction 项自动消失，无需假设任何尚未冻结的 A、B 系数。
因此本轮直接验证的是**正式二维架构在其单轴轴线上的 exact core**，不是另造材料模型。

---

## 2. Saenz 有理式直接写成矩阵函数

定义压缩为正的无量纲 equivalent-strain tensor：

\[
\mathbf X=-\frac{\mathbf E_u}{\varepsilon_p}.
\]

令

\[
\kappa=\frac{E_0\varepsilon_p}{f_p},
\qquad
\alpha=\kappa-2.
\]

Saenz 主值函数为：

\[
u(x)=\frac{\kappa x}{1+\alpha x+x^2}.
\]

因此不必先求主应变再逐点计算，可直接写成二维矩阵函数：

\[
\boxed{
\frac{\boldsymbol\sigma_c}{f_p}
=
\kappa\mathbf X
\left(\mathbf I+\alpha\mathbf X+\mathbf X^2\right)^{-1}
}
\]

这就是直接的 \(\mathcal M\circ\varepsilon\) 入口。

---

## 3. 解析级数，不是空间离散求和

记

\[
\mathbf Q=\alpha\mathbf X+\mathbf X^2.
\]

当

\[
\rho(\mathbf Q)<1
\]

时：

\[
(\mathbf I+\mathbf Q)^{-1}
=
\sum_{n=0}^\infty(-\mathbf Q)^n.
\]

于是

\[
\boxed{
\frac{\boldsymbol\sigma_c}{f_p}
=
\kappa
\sum_{n=0}^\infty
(-1)^n\mathbf X(\alpha\mathbf X+\mathbf X^2)^n
}
\]

进一步按二项式完全展开：

\[
\boxed{
\frac{\boldsymbol\sigma_c}{f_p}
=
\kappa
\sum_{n=0}^\infty
\sum_{k=0}^n
(-1)^n
\binom nk
\alpha^{\,n-k}
\mathbf X^{\,n+1+2k}
}
\]

这已经是显式一般项，不需要对空间点迭代。

---

## 4. 用 Cayley-Hamilton 把任意矩阵幂变成有限不变量多项式

二维矩阵恒有：

\[
\mathbf X^2=J_1\mathbf X-J_2\mathbf I.
\]

定义

\[
\phi_0=0,\qquad \phi_1=1,
\]

\[
\phi_m=J_1\phi_{m-1}-J_2\phi_{m-2},
\]

则：

\[
\boxed{
\mathbf X^m=
\phi_m(J_1,J_2)\mathbf X
-
J_2\phi_{m-1}(J_1,J_2)\mathbf I
}
\]

并且显式：

\[
\boxed{
\phi_m
=
\sum_{j=0}^{\lfloor(m-1)/2\rfloor}
(-1)^j
\binom{m-1-j}j
J_1^{m-1-2j}J_2^j
}
\]

因此每一个级数项最终都是 \(J_1,J_2\) 的有限多项式，而 \(J_1,J_2\) 本身来自连续 Nguyen 半波应变场。

---

## 5. D15 通项

采用

\[
X=\pi x/b,\quad Y=\pi y/\ell,\quad \zeta=2z/t.
\]

定义精确矩算子：

\[
\mathscr D[
\sin^pX\cos^qX
\sin^rY\cos^sY\zeta^h]
=
J_{pq}J_{rs}Z_h,
\]

其中

\[
J_{pq}
=
\int_0^\pi\sin^pX\cos^qX\,dX,
\]

\[
J_{pq}=0\quad(q\text{为奇数}),
\]

\[
J_{pq}
=
B\left(\frac{p+1}2,\frac{q+1}2\right)
\quad(q\text{为偶数}),
\]

以及

\[
Z_h=
\begin{cases}
0,&h\text{为奇数},\\
\frac{2}{h+1},&h\text{为偶数}.
\end{cases}
\]

于是压缩正号的混凝土轴力为

\[
\boxed{
P_N=
\frac{f_pbt}{2\pi^2}
\kappa
\sum_{n=0}^N\sum_{k=0}^n
(-1)^n\binom nk\alpha^{n-k}
\mathscr D[
(\mathbf X^{n+1+2k})_{yy}
]
}
\]

这是**解析级数项 × 精确 D15 矩**，不是空间节点求和。

---

## 6. \(R_A\) 通项

若

\[
q=A/b,
\qquad
\mathbf E_{,A}
=
\frac{\varepsilon_p}b\mathbf e_{,q},
\]

则物理应力取压缩为负号后：

\[
R_A=
\iiint_V\boldsymbol\sigma:\mathbf E_{,A}\,dV.
\]

相应截断式：

\[
\boxed{
R_{A,N}
=
-\frac{f_p\varepsilon_p\ell t}{2\pi^2}
\kappa
\sum_{n=0}^N\sum_{k=0}^n
(-1)^n\binom nk\alpha^{n-k}
\mathscr D[
\mathbf X^{n+1+2k}:\mathbf e_{,q}
]
}
\]

仍然没有任何空间离散点。

若将 G18 的 interaction 项恢复，只需再对

\[
J_2A(J_1,J_2),\qquad J_2B(J_1,J_2)\mathbf E_u
\]

分别作同样的 Taylor/幂级数并进入同一个 \(\mathscr D\) 即可；积分结构不改变。

---

## 7. 严格余项界

令

\[
\rho=
\sup_\Omega\|\mathbf Q\|_2<1,
\qquad
X_{\max}=
\sup_\Omega\|\mathbf X\|_2.
\]

Neumann 余项严格满足：

\[
\left\|
\frac{\boldsymbol\sigma-\boldsymbol\sigma_N}{f_p}
\right\|_2
\le
\kappa X_{\max}
\frac{\rho^{N+1}}{1-\rho}.
\]

所以

\[
\boxed{
|P-P_N|
\le
f_pbt\,
\kappa X_{\max}
\frac{\rho^{N+1}}{1-\rho}
}
\]

且令

\[
E_{A,\max}
=
\sup_\Omega\|\mathbf E_{,A}\|_F,
\]

则

\[
\boxed{
|R_A-R_{A,N}|
\le
f_pV E_{A,\max}
\kappa X_{\max}
\frac{\rho^{N+1}}{1-\rho}
}
\]

这就是严格截断门禁；不需要 degree sweep。

---

# 8. Case 21 简单验算

来源参数：

- b = 1220.0 mm
- full a = 2440.0 mm
- panels 17--24 取两个半波，所以代表完整半波 \(\ell=1220.0\) mm
- t = 19.30 mm
- analysis concrete strength = 21.23 MPa
- E0 = 20321 MPa
- eps_p = 0.00209
- A0=b/400 = 3.050 mm

只取验证状态：

\[
D=\varepsilon_u/\varepsilon_p=0.4,\qquad A=0.
\]

这不是 Pcr/Pu，只是验证解析级数/D15。

Case 21：

\[
\kappa=2.000512953368,
\qquad
\alpha=0.000512953368.
\]

轴线上：

\[
\theta=\alpha D+D^2=0.160205181347<1.
\]

所以 Saenz 关系严格变成：

\[
u(D)=
\kappa D\sum_{n=0}^\infty(-\theta)^n.
\]

闭式结果：

\[
\boxed{u=0.689710056645}
\]

\[
\boxed{P_c=344.773352858\ \text{kN}}
\]

由于初始缺陷 \(A_0=b/400\)，在 A=0 时 amplitude residual 并不为零。
对连续半波直接积分：

\[
\int e_{y,q}\,dXdYd\zeta
=
q_0\frac{\pi^2}{r^2\varepsilon_p}
\left(\frac\pi2\right)
\left(\frac\pi2\right)2
=
q_0\frac{\pi^4}{2r^2\varepsilon_p}.
\]

因此：

\[
\boxed{
R_A
=
-\frac{f_pbt\pi^2}{4r}q_0u(D)
=
-2.126735375\ \text{kN}
}
\]

整个 Case 21 结果使用的空间评价点数：

```text
0
```

使用的空间高斯点：

```text
0
```

材料 Newton：

```text
0
```

只有解析级数项和 D15 闭式矩。

---

## 9. 截断结果

|   N |    theta |      u_N |   u_exact |   abs_u_error |   exact_series_remainder_u |   strict_bound_u |   P_N_kN |   P_exact_kN |   abs_P_error_kN |   strict_P_error_bound_kN |   RA_N_kN |   RA_exact_kN |   abs_RA_error_kN |   strict_RA_error_bound_kN |
|----:|---------:|---------:|----------:|--------------:|---------------------------:|-----------------:|---------:|-------------:|-----------------:|--------------------------:|----------:|--------------:|------------------:|---------------------------:|
|   0 | 0.160205 | 0.800205 |   0.68971 |   0.110495    |                0.110495    |      0.152653    |  400.008 |      344.773 |     55.2345      |              76.3083      |  -2.46745 |      -2.12674 |       0.340714    |                0.470708    |
|   1 | 0.160205 | 0.672008 |   0.68971 |   0.0177019   |                0.0177019   |      0.0244558   |  335.925 |      344.773 |      8.84885     |              12.225       |  -2.07215 |      -2.12674 |       0.0545842   |                0.0754099   |
|   2 | 0.160205 | 0.692546 |   0.68971 |   0.00283593  |                0.00283593  |      0.00391794  |  346.191 |      344.773 |      1.41763     |               1.95851     |  -2.13548 |      -2.12674 |       0.00874466  |                0.0120811   |
|   3 | 0.160205 | 0.689256 |   0.68971 |   0.000454331 |                0.000454331 |      0.000627674 |  344.546 |      344.773 |      0.227112    |               0.313763    |  -2.12533 |      -2.12674 |       0.00140094  |                0.00193545  |
|   4 | 0.160205 | 0.689783 |   0.68971 |   7.27863e-05 |                7.27863e-05 |      0.000100557 |  344.81  |      344.773 |      0.0363845   |               0.0502664   |  -2.12696 |      -2.12674 |       0.000224438 |                0.000310069 |
|   5 | 0.160205 | 0.689698 |   0.68971 |   1.16607e-05 |                1.16607e-05 |      1.61097e-05 |  344.768 |      344.773 |      0.00582899  |               0.00805294  |  -2.1267  |      -2.12674 |       3.59561e-05 |                4.96746e-05 |
|   6 | 0.160205 | 0.689712 |   0.68971 |   1.86811e-06 |                1.86811e-06 |      2.58086e-06 |  344.774 |      344.773 |      0.000933834 |               0.00129012  |  -2.12674 |      -2.12674 |       5.76036e-06 |                7.95813e-06 |
|   8 | 0.160205 | 0.68971  |   0.68971 |   4.79464e-08 |                4.79464e-08 |      6.62395e-08 |  344.773 |      344.773 |      2.39675e-05 |               3.31119e-05 |  -2.12674 |      -2.12674 |       1.47844e-07 |                2.04251e-07 |
|  10 | 0.160205 | 0.68971  |   0.68971 |   1.23058e-09 |                1.23058e-09 |      1.70008e-09 |  344.773 |      344.773 |      6.15143e-07 |               8.49841e-07 |  -2.12674 |      -2.12674 |       3.79451e-09 |                5.24224e-09 |

到 N=5：

- P 的实际误差约 0.005829 kN；
- 严格上界 0.008053 kN；
- RA 的实际误差约 0.000035956 kN；
- 严格上界 0.000049675 kN。

到 N=8：

- P 的实际误差约 0.000023967 kN；
- 严格上界 0.000033112 kN。

所以这个例子已经证明：

\[
\boxed{
\text{有理二维材料函数}
\rightarrow
\text{解析幂级数}
\rightarrow
\text{D15逐项精确积分}
}
\]

完全可以不经过离散材料点或空间迭代求和。

---

## 10. 本轮没有证明什么

本轮没有宣称：

- G18 的 NC interaction A(J1,J2), B(J1,J2) 已经完成 production freeze；
- Case 21 的正式 Pcr/Pu 已经得到；
- Nguyen 全部 cracked/history branches 已经被一个 Saenz rational core 替代。

本轮只完成用户要求的关键数学验算：

**直接 M-compose-epsilon 的解析级数 + P/RA 通项 D15 + 严格余项 + Case21 零空间离散验证。**

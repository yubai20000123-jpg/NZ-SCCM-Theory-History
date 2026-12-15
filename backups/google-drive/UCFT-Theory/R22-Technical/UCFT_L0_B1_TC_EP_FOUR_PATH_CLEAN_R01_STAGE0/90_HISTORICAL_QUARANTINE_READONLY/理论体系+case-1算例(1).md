# UCFT 板轴压承载力理论体系 + Case-1 算例

> 文件用途：作为“UCFT 板轴压承载力理论体系 v5-all-buckling”后续计算、复核、扩展到 Case-2、Case-3 及其他参数组合时的统一理论素材包、计算基准和风险边界文件。
>
> 建议文件名：`理论体系+case-1算例.md`
>
> 当前基准结论：
>
> \[
> \boxed{N_{u,1}^{\mathrm{theory}}=11.770\ \mathrm{MN}}
> \]
>
> 当前控制机制：
>
> \[
> \boxed{\text{整板 Airy 后屈曲}+\text{层合局部材料峰值控制}}
> \]
>
> 峰值前，120 mm PBL 间局部钢壳子板未先发生局部屈曲；峰后，局部塑性鼓曲明显发展并加快承载力下降。

---

## 0. 文件定位、使用方式与证据层级

本文件不是有限元报告，不是试验拟合文件，也不是只针对 Case-1 的结果汇总。它同时承担四个功能：

1. 固化 UCFT 板轴压承载力理论体系中的对象边界、变量、材料本构、整板—局部稳定分工和承载力组成；
2. 完整复述 Case-1 从基础节点、切线稳定初判、Airy 后屈曲、层合材料积分、局部屈曲复核到峰后鼓曲发展的计算过程；
3. 说明每一步“为什么这样考虑”，以及若改成 Case-2、Case-3 或其他几何、材料、分区参数时应如何调整；
4. 建立后续算例的统一决策树，避免重新陷入对非控制性细节的无休止审计。

### 0.1 证据优先级

后续遇到公式冲突、参数冲突或历史结果冲突时，采用以下优先级：

\[
\boxed{\text{用户锁定边界}>\text{当前理论体系文件}>\text{原始来源文献}>\text{阶段性算例总结}>\text{历史对话印象}}
\]

### 0.2 计算问题分级

只有以下问题可以阻断主计算：

- 几何、材料参数或单位错误；
- PBL 被重复计入承载力或显式弹簧能量；
- 整板初始缺陷、局部初始缺陷或上下钢壳分侧遗漏；
- 局部子板宽度、边界条件或分支判别错误；
- 强度折减与刚度折减混为一体；
- 局部屈曲公式跨越适用范围使用；
- R–O 切线或代表应力选择造成数量级错误；
- 整板稳定事件、局部稳定事件和材料峰值的先后关系无法判断；
- 结果明显违背基本力学或既有基准。

以下问题可以记录为理论完善项，但不再自动阻断主计算：

- 是否完整恢复历史 Airy-2c 原程序；
- 每个历史残量的原始归一化系数；
- 弱式边界项是否与历史程序逐项等价；
- 标量约化板模型与标准平面应力连续体是否严格等价；
- 校核矩阵是否能写成严格一致 Hessian；
- 是否完成所有控制方式下 Jacobian 的完整 SVD；
- 不影响峰值和事件排序的少量数值实现差异。

### 0.3 总体计算路线

理论体系采用：

\[
\boxed{\text{强度路径}+\text{应力驱动切线刚度校核}}
\]

其中：

- 强度路径回答当前状态可提供多少轴向抗力；
- 刚度校核回答当前应力水平下还保留多少增量刚度，是否存在更早稳定门槛；
- 刚度校核不得反向修改原强度路径中的应力和总轴力；
- 稳定临界事件本身不自动等于极限承载力；
- 极限承载力最终仍按路径峰值确定：

\[
\boxed{N_u=\max_{\lambda}N(\lambda)}
\]

若稳定门槛先于强度峰值出现，则该门槛是分支切换点或后屈曲起点，不应直接写成最终极限承载力。

---

# 第一篇　理论体系总框架

## 1. 力学对象与结构边界

### 1.1 UCFT 板力学隔离体

理论对象由以下部分组成：

- 上钢壳；
- 连续 UHPC 核心板；
- 下钢壳；
- 上下交错布置的 PBL 加劲隔板所形成的局部钢壳强约束边界。

理论中不把 PBL 作为独立轴向承载构件，也不把 PBL 连续化为显式弹簧能量项。

### 1.2 PBL 的理论身份

PBL 的作用限定为：

\[
\boxed{\text{局部钢壳子板强固支边界}}
\]

因此：

\[
N_{PBL}=0
\]

作为独立承载项不计入；同时：

\[
U_{PBL}^{explicit}=0
\]

不设置显式弹簧势能。

### 1.3 总轴力组成

总轴力始终为：

\[
\boxed{N=N_c+N_s^++N_s^-}
\]

其中：

\[
N_c=\text{UHPC 核心板轴力}
\]

\[
N_s^+=\text{上钢壳轴力}
\]

\[
N_s^-=\text{下钢壳轴力}
\]

不得写成：

\[
N=N_c+N_s^++N_s^-+N_{PBL}
\]

### 1.4 为什么要这样处理

这样处理有三方面原因：

1. 避免 PBL 钢材与钢壳、UHPC 体系发生重复承载计入；
2. 保持整板解析模型连续，不在宏观承载力体系中额外引入难以辨识的离散连接刚度；
3. PBL 对局部稳定的核心作用是缩短钢壳局部子板宽度、提高边界约束，而不是直接提供可与整板钢壳等价叠加的轴向面积。

若未来研究对象确实需要显式考虑 PBL 弹簧、滑移或独立轴压承载，则必须作为新模型版本单独建立，不能在当前体系上静默加入。

---

## 2. 整板与局部板的层级划分

### 2.1 整板层级

整板层级描述 UCFT 板整体的面外变形、膜力重分布、层合材料局部应变与整体轴向承载路径。

整板挠度采用：

\[
W_c=\eta\psi_c
\]

初始缺陷：

\[
W_{c0}=\eta_0\psi_c
\]

一阶简支形函数：

\[
\psi_c(X,Y)=\sin\left(\frac{\pi X}{a_c}\right)\sin\left(\frac{\pi Y}{B_c}\right)
\]

### 2.2 局部钢壳层级

局部钢壳层级描述 PBL 间钢板子区的局部屈曲、局部大挠度鼓曲、弹塑性切线刚度和有效应力。

每个子板必须根据真实宽度、边界条件、初始缺陷和上下侧状态分别处理。

### 2.3 整板与局部板不能混为一体

整板稳定和局部稳定分别回答不同问题：

- 整板稳定：整个 UCFT 板的一阶或高阶面外模态是否先退化；
- 局部稳定：某一 PBL 间钢壳子板是否先进入局部屈曲或局部鼓曲。

整板最小特征值、局部屈曲裕度和材料峰值不能合并成一个指标。

---

## 3. 强度与刚度分离

### 3.1 强度折减

定义某一钢壳分区的强度折减：

\[
\rho_{\sigma,i}^{\pm}=\frac{\sigma_{s,i}^{avg,\pm}}{f_y}
\]

它描述该区域平均有效应力相对于屈服强度的比例。

### 3.2 刚度折减

定义切线刚度折减：

\[
\rho_{K,i}^{\pm}=\frac{E_{s,i}^{t,\pm}}{E_s}
\]

其中：

\[
E_{s,i}^{t,\pm}=E_t^{RO}(\sigma_{s,i}^{rep,\pm})
\]

### 3.3 二者不能相等化

强度折减和刚度折减具有不同物理意义：

- 强度折减由有效应力或后屈曲应力路径决定；
- 刚度折减由材料在当前应力水平下的增量响应决定。

例如在 Case-1 峰值附近：

\[
\rho_\sigma\approx1
\]

但：

\[
\rho_K\approx0.256
\]

因此不能用一个统一系数同时控制承载力和稳定刚度。

---

## 4. 钢材 Ramberg–Osgood 本构

钢材参数：

\[
f_y=355\ \mathrm{MPa}
\]

\[
E_s=206000\ \mathrm{MPa}
\]

\[
p=0.0005,\qquad n=10
\]

R–O 关系：

\[
\boxed{|\varepsilon_s|=\frac{\sigma}{E_s}+p\left(\frac{\sigma}{f_y}\right)^n}
\]

切线模量：

\[
\boxed{E_{s,t}^{RO}(\sigma)=\left[\frac1{E_s}+\frac{np}{f_y}\left(\frac{|\sigma|}{f_y}\right)^{n-1}\right]^{-1}}
\]

典型值：

| \(|\sigma_s|\) / MPa | \(E_{s,t}^{RO}\) / MPa | \(E_{s,t}^{RO}/E_s\) |
|---:|---:|---:|
| 0 | 206000.0 | 1.0000 |
| 300 | 125782.9 | 0.6106 |
| 301.75 | 123204.6 | 0.5981 |
| 330 | 82276.2 | 0.3994 |
| 355 | 52801.4 | 0.2563 |

强度路径中钢应力可截断于：

\[
|\sigma_s|\le f_y
\]

但刚度校核可继续采用：

\[
E_{s,t}^{RO}(f_y)
\]

这属于强度—刚度分离约定，不等于理想塑性平台的一致切线。

---

## 5. UHPC 单轴受压本构

材料参数：

\[
f_c=141.1\ \mathrm{MPa}
\]

\[
E_c=43400\ \mathrm{MPa}
\]

\[
\varepsilon_{c0}=0.0035
\]

定义：

\[
E_0=\frac{f_c}{\varepsilon_{c0}}=40314.286\ \mathrm{MPa}
\]

\[
n_c=\frac{E_c}{E_0}=1.076541
\]

\[
\xi_c=\frac{\varepsilon_c}{\varepsilon_{c0}}
\]

峰前：

\[
\boxed{\sigma_c=f_c\frac{n_c\xi_c-\xi_c^2}{1+(n_c-2)\xi_c}}
\]

峰后：

\[
\boxed{\sigma_c=f_c\frac{\xi_c}{2(\xi_c-1)^2+\xi_c}}
\]

峰前切线：

\[
\boxed{E_{c,t}^{pre}=\frac{f_c}{\varepsilon_{c0}}\frac{(n_c-2\xi_c)[1+(n_c-2)\xi_c]-(n_c\xi_c-\xi_c^2)(n_c-2)}{[1+(n_c-2)\xi_c]^2}}
\]

峰后切线：

\[
\boxed{E_{c,t}^{post}=\frac{f_c}{\varepsilon_{c0}}\frac{2(\xi_c-1)^2+\xi_c-\xi_c(4\xi_c-3)}{[2(\xi_c-1)^2+\xi_c]^2}}
\]

当：

\[
\xi_c>1
\]

时，可能出现：

\[
E_{c,t}^{post}<0
\]

这对应 UHPC 局部压区峰后软化。

---

## 6. 整板稳定的基本判据

整板稳定可用一阶模态切线刚度或完整矩阵检查。

一阶主模态近似：

\[
K_{\eta\eta}^{chk}=K_b^{chk}-K_g
\]

等效临界轴力：

\[
N_{cr,\eta}^{chk}=\frac{B_cK_b^{chk}}{\int_A\psi_{,X}^2dA}
\]

若：

\[
N_{cr,\eta}^{chk}>N^{str}
\]

则当前状态下整板一阶模态不先控制。

若完整矩阵可用，则可进一步考察：

\[
\widetilde K_T=S_R^{-1}K_T^{chk}S_x
\]

及：

\[
s_{min}(\widetilde K_T),\qquad \kappa_2(\widetilde K_T)
\]

但在没有完整矩阵时，一阶模态复核可以作为工程理论主线的第一层筛查。

---

# 第二篇　Case-1 固定输入

## 7. 几何参数

整板：

\[
a_c=B_c=1600\ \mathrm{mm}
\]

UHPC 核心厚度：

\[
t_c=42\ \mathrm{mm}
\]

上、下钢壳厚度：

\[
t_s=4\ \mathrm{mm}
\]

总厚度：

\[
t_{eq}=t_c+2t_s=50\ \mathrm{mm}
\]

UHPC：

\[
z\in[-21,21]\ \mathrm{mm}
\]

上钢壳：

\[
z\in[21,25]\ \mathrm{mm}
\]

下钢壳：

\[
z\in[-25,-21]\ \mathrm{mm}
\]

钢壳代表位置：

\[
z_s^+=+23\ \mathrm{mm}
\]

\[
z_s^-=-23\ \mathrm{mm}
\]

PBL 间局部钢壳子板：

\[
B_s=120\ \mathrm{mm}
\]

\[
\frac{B_s}{t_s}=30
\]

---

## 8. 初始缺陷

整板初始缺陷：

\[
\eta_0=\frac{B_c}{400}=4.0\ \mathrm{mm}
\]

局部钢壳初始缺陷：

\[
A_0^+=A_0^-=\frac{B_s}{400}=0.30\ \mathrm{mm}
\]

Case-1 中整板和局部缺陷均对称。

---

# 第三篇　基础材料与几何节点

## 9. 截面面积

UHPC 面积：

\[
A_c=B_ct_c=1600\times42=67200\ \mathrm{mm^2}
\]

单侧钢壳面积：

\[
A_s^+=A_s^-=B_ct_s=1600\times4=6400\ \mathrm{mm^2}
\]

总钢壳面积：

\[
A_{s,total}=12800\ \mathrm{mm^2}
\]

---

## 10. 均匀材料峰值上限

若 UHPC 全截面达到 \(f_c\)，钢壳全截面达到 \(f_y\)：

\[
N_{mat,u}=A_cf_c+A_{s,total}f_y
\]

UHPC：

\[
67200\times141.1=9.48192\ \mathrm{MN}
\]

钢壳：

\[
12800\times355=4.54400\ \mathrm{MN}
\]

所以：

\[
\boxed{N_{mat,u}=14.02592\ \mathrm{MN}\approx14.026\ \mathrm{MN}}
\]

该值只是均匀材料强度上限，未考虑整板弯曲造成的层合应变不均匀。

---

## 11. 整板一阶模态与理论端缩

形函数：

\[
\psi=\sin\left(\frac{\pi X}{a_c}\right)\sin\left(\frac{\pi Y}{B_c}\right)
\]

\[
w=\eta\psi
\]

\[
w_0=\eta_0\psi
\]

定义：

\[
\alpha=\frac{\pi}{a_c},\qquad \beta=\frac{\pi}{B_c}
\]

导数：

\[
\psi_{,X}=\alpha\cos(\alpha X)\sin(\beta Y)
\]

\[
\psi_{,Y}=\beta\sin(\alpha X)\cos(\beta Y)
\]

\[
\psi_{,XX}=-\alpha^2\psi
\]

\[
\psi_{,YY}=-\beta^2\psi
\]

\[
\psi_{,XY}=\alpha\beta\cos(\alpha X)\cos(\beta Y)
\]

区域平均：

\[
\left\langle\psi_{,X}^2\right\rangle=\frac{\pi^2}{4a_c^2}
\]

理论端缩：

\[
\boxed{\Delta_g=a_c\left[\varepsilon_0+\frac{\pi^2}{8a_c^2}(\eta^2-\eta_0^2)\right]}
\]

该式只包含平均膜压应变与整板几何附加缩短，不等于有限元加载参考点位移。

---

## 12. 弹性层合弯曲刚度

UHPC 二次矩：

\[
I_c=\frac{42^3}{12}=6174.0\ \mathrm{mm^3}
\]

钢壳二次矩：

\[
I_s=2\int_{21}^{25}z^2dz=4242.667\ \mathrm{mm^3}
\]

弹性弯曲刚度：

\[
D_g^E=E_cI_c+E_sI_s
\]

\[
E_cI_c=43400\times6174=267951600\ \mathrm{N\,mm}
\]

\[
E_sI_s=206000\times4242.667=873989333\ \mathrm{N\,mm}
\]

所以：

\[
\boxed{D_g^E=1.141940933\times10^9\ \mathrm{N\,mm}}
\]

方板一阶模态弹性临界力：

\[
\boxed{N_{cr,g}^{E}=\frac{4\pi^2D_g^E}{B_c}=28.176263\ \mathrm{MN}\approx28.176\ \mathrm{MN}}
\]

由于：

\[
N_{cr,g}^{E}\gg N_{mat,u}
\]

Case-1 不会由整板弹性屈曲先控制。

---

## 13. 钢壳屈服节点

R–O 屈服应变：

\[
\varepsilon_y^{RO}=\frac{f_y}{E_s}+p
\]

\[
\varepsilon_y^{RO}=\frac{355}{206000}+0.0005=0.002223301
\]

对应 UHPC 归一化应变：

\[
\xi_y=\frac{0.002223301}{0.0035}=0.635229
\]

代入 UHPC 峰前本构：

\[
\boxed{\sigma_c(\varepsilon_y^{RO})=95.6844\ \mathrm{MPa}}
\]

UHPC 轴力：

\[
N_{c,y}=67200\times95.6844=6.42999\ \mathrm{MN}
\]

钢壳轴力：

\[
N_{s,y}=12800\times355=4.54400\ \mathrm{MN}
\]

总轴力：

\[
\boxed{N_y=10.97399\ \mathrm{MN}\approx10.974\ \mathrm{MN}}
\]

因此第一个明确材料事件是钢壳进入屈服，而不是整板弹性屈曲。

---

## 14. 屈服左侧切线整板稳定节点

钢材屈服点 R–O 切线：

\[
\boxed{E_{s,t}^{RO}(f_y)=52801.44\ \mathrm{MPa}}
\]

UHPC 在 \(\varepsilon_y^{RO}\) 处切线：

\[
\boxed{E_{c,t}(\varepsilon_y^{RO})=42159.15\ \mathrm{MPa}}
\]

切线弯曲刚度：

\[
D_g^{T-}=E_{c,t}I_c+E_{s,t}^{RO}I_s
\]

\[
\boxed{D_g^{T-}=4.843095\times10^8\ \mathrm{N\,mm}}
\]

切线临界力：

\[
\boxed{N_{cr,g}^{T-}=\frac{4\pi^2D_g^{T-}}{B_c}=11.94986\ \mathrm{MN}\approx11.950\ \mathrm{MN}}
\]

与屈服节点相比：

\[
N_{cr,g}^{T-}-N_y=0.97587\ \mathrm{MN}>0
\]

钢壳屈服时整板仍具有正切线稳定余量。

---

# 第四篇　从简化模型到 Airy 主路径

## 15. G0T 初始切线稳定模型

G0T 只保留：

\[
\varepsilon_0,\qquad\eta,\qquad N
\]

冻结局部鼓曲：

\[
A^+=A^-=A_0
\]

材料轴力：

\[
N_{mat}(\varepsilon_0)=B_c[t_c\sigma_c(\varepsilon_0)+2t_s\sigma_s(\varepsilon_0)]
\]

切线弯曲刚度：

\[
D_g^T(\varepsilon_0)=E_{c,t}(\varepsilon_0)I_c+E_{s,t}(\varepsilon_0)I_s
\]

切线临界力：

\[
N_{cr,g}^T(\varepsilon_0)=\frac{4\pi^2D_g^T(\varepsilon_0)}{B_c}
\]

稳定裕度：

\[
\boxed{S(\varepsilon_0)=N_{cr,g}^T(\varepsilon_0)-N_{mat}(\varepsilon_0)}
\]

横向平衡：

\[
N=N_{cr,g}^T\frac{\eta-\eta_0}{\eta}
\]

故：

\[
\boxed{\eta(\varepsilon_0)=\frac{\eta_0}{1-N_{mat}(\varepsilon_0)/N_{cr,g}^T(\varepsilon_0)}}
\]

G0T 的作用是判断屈服与切线稳定谁先出现，但它不能反映 Airy 膜力重分布、层合局部应变和大挠度后屈曲储备。

---

## 16. 旧二自由度膜能模型

旧二自由度模型以：

\[
\varepsilon_0,\qquad\eta
\]

为主要自由度，曾得到：

\[
\boxed{N_{u,1}^{2DOF}=12.882\ \mathrm{MN}}
\]

其意义是：整板挠曲已使承载力从均匀材料上限 \(14.026\ \mathrm{MN}\) 降低，但由于缺少完整 Airy 膜力场和层合局部应变，仍偏向上限。

后续将其定位为：

\[
\boxed{\text{旧二自由度上限候选}}
\]

---

## 17. Airy-1：整板后屈曲骨架

Kármán 几何源项：

\[
\mathcal G=(w_{,XY}^2-w_{,XX}w_{,YY})-(w_{0,XY}^2-w_{0,XX}w_{0,YY})
\]

代入一阶模态：

\[
\boxed{\mathcal G=\frac12(\eta^2-\eta_0^2)\alpha^2\beta^2[\cos(2\alpha X)+\cos(2\beta Y)]}
\]

最小 Airy 函数：

\[
\Phi=\frac12N_0Y^2+\phi_X\cos(2\alpha X)+\phi_Y\cos(2\beta Y)
\]

对应：

\[
N_X=N_0-4\beta^2\phi_Y\cos(2\beta Y)
\]

\[
N_Y=-4\alpha^2\phi_X\cos(2\alpha X)
\]

\[
N_{XY}=0
\]

后屈曲路径：

\[
\boxed{N(\eta)=\frac{4\pi^2D_g}{B_c}\frac{\eta-\eta_0}{\eta}+\frac{A_g\pi^2}{8B_c}(\eta^2-\eta_0^2)}
\]

其中：

\[
A_g=E_ct_c+2E_st_s=3.4708\times10^6\ \mathrm{N/mm}
\]

第一项表示初始缺陷板弯曲平衡，第二项表示大挠度膜力后屈曲储备。

Airy-1 证明：整板出现面外挠曲后仍可依靠膜力重分布继续承载。

---

## 18. Airy-2：均匀材料闭合

Airy-2 将材料非线性引入，但仍用统一平均应变控制材料：

\[
N_{mat}(\varepsilon_0)=B_c[t_c\sigma_c(\varepsilon_0)+2t_s\sigma_s(\varepsilon_0)]
\]

结果：

\[
\boxed{N_{u,1}^{Airy-2}=14.026\ \mathrm{MN}}
\]

其恰好退化为均匀材料峰值，说明只引入 Airy 膜力而不引入厚度方向和面内位置的局部应变差异，仍不能避免全截面同步充分发挥的上限结果。

因此 Airy-2 被弃用为最终模型。

---

## 19. Airy-2b：单向层合局部应变积分

纵向应变：

\[
\boxed{\varepsilon_X(X,Y,z)=\varepsilon_X^0(X,Y)-z(\eta-\eta_0)\psi_{,XX}}
\]

即：

\[
\varepsilon_X=\varepsilon_X^0+z(\eta-\eta_0)\alpha^2\psi
\]

UHPC、上钢壳、下钢壳分别做厚度积分，并在平面域做 Gauss 积分。

Airy-2b 结果：

\[
\boxed{N_{u,1}^{Airy-2b}=9.788\ \mathrm{MN}}
\]

\[
\boxed{\eta_u^{Airy-2b}=20.46\ \mathrm{mm}}
\]

\[
\boxed{\varepsilon_{0,u}^{Airy-2b}=0.002007}
\]

端缩：

\[
\Delta_u^{Airy-2b}=1600\left[0.002007+\frac{\pi^2}{8\times1600^2}(20.46^2-4^2)\right]
\]

\[
\boxed{\Delta_u^{Airy-2b}=3.522\ \mathrm{mm}}
\]

该结果低于钢壳均匀屈服节点 \(10.974\ \mathrm{MN}\)，表明单向纵向曲率过度集中局部压应变，模型偏保守。

因此 Airy-2b 被定位为：

\[
\boxed{\text{单向层合偏保守下限候选}}
\]

---

# 第五篇　Airy-2c 完整层合主路径

## 20. 完整应变与曲率

完整应变向量：

\[
\boldsymbol\varepsilon=\begin{bmatrix}\varepsilon_X\\\varepsilon_Y\\\gamma_{XY}\end{bmatrix}
\]

完整曲率：

\[
\Delta\boldsymbol\kappa=\begin{bmatrix}\Delta\kappa_X\\\Delta\kappa_Y\\\Delta\kappa_{XY}\end{bmatrix}
\]

层合应变：

\[
\boxed{\boldsymbol\varepsilon=\boldsymbol\varepsilon^0-z\Delta\boldsymbol\kappa}
\]

其中：

\[
\Delta\kappa_X=-(w_{,XX}-w_{0,XX})
\]

\[
\Delta\kappa_Y=-(w_{,YY}-w_{0,YY})
\]

\[
\Delta\kappa_{XY}=-2(w_{,XY}-w_{0,XY})
\]

---

## 21. 混合 Airy 应力函数

\[
\boxed{\Phi=\frac12N_0Y^2+\phi_X\cos(2\alpha X)+\phi_Y\cos(2\beta Y)+\phi_{XY}\cos(2\alpha X)\cos(2\beta Y)}
\]

膜力：

\[
\boxed{N_X^\Phi=N_0-4\beta^2\phi_Y\cos(2\beta Y)-4\beta^2\phi_{XY}\cos(2\alpha X)\cos(2\beta Y)}
\]

\[
\boxed{N_Y^\Phi=-4\alpha^2\phi_X\cos(2\alpha X)-4\alpha^2\phi_{XY}\cos(2\alpha X)\cos(2\beta Y)}
\]

\[
\boxed{N_{XY}^\Phi=-4\alpha\beta\phi_{XY}\sin(2\alpha X)\sin(2\beta Y)}
\]

Case-1 中几何源项没有混合谐波，因此求解得到：

\[
\boxed{\phi_{XY}=0}
\]

这不是预先删除混合自由度，而是对称路径的求解结果。

---

## 22. Airy-2c 求解结构

以：

\[
\eta
\]

为路径扫描参数。

对每个给定 \(\eta\)，求解：

\[
\boxed{[N_0,\varepsilon_0,\phi_X,\phi_Y,\phi_{XY}]^T}
\]

残量骨架包括：

- 轴力或平均应变闭合；
- 三个 Airy 兼容/膜力投影残量；
- 横向平衡残量。

横向平衡：

\[
R_\eta=R_b+R_m=0
\]

\[
R_b=\int_{\Omega_c}[M_X\psi_{,XX}+M_Y\psi_{,YY}+2M_{XY}\psi_{,XY}]d\Omega
\]

\[
R_m=\int_{\Omega_c}[N_Xw_{,X}\psi_{,X}+N_Yw_{,Y}\psi_{,Y}+N_{XY}(w_{,X}\psi_{,Y}+w_{,Y}\psi_{,X})]d\Omega
\]

求解后：

\[
N(\eta)=N_0(\eta)B_c
\]

最终：

\[
\boxed{N_{u,1}^{Airy-2c}=\max_\eta N(\eta)}
\]

---

## 23. Airy-2c 峰值结果

\[
\boxed{N_{u,1}^{Airy-2c}=11.770\ \mathrm{MN}}
\]

\[
\boxed{\eta_u=21.27\ \mathrm{mm}}
\]

\[
\boxed{\varepsilon_{0,u}=0.002591}
\]

\[
\boxed{\sigma_s^{max}=355.0\ \mathrm{MPa}}
\]

\[
\boxed{\sigma_c^{max}=141.10\ \mathrm{MPa}}
\]

峰值端缩：

\[
\Delta_{g,u}=1600\left[0.002591+\frac{\pi^2}{8\times1600^2}(21.27^2-4^2)\right]
\]

膜应变端缩：

\[
1600\times0.002591=4.1456\ \mathrm{mm}
\]

几何附加端缩：

\[
\frac{\pi^2}{8\times1600}(21.27^2-4^2)=0.3365\ \mathrm{mm}
\]

所以：

\[
\boxed{\Delta_{g,u}=4.4821\ \mathrm{mm}\approx4.482\ \mathrm{mm}}
\]

---

## 24. 峰值轴力重积分交叉校核

冻结峰值状态重积分得到：

\[
N_c\approx7.4128\ \mathrm{MN}
\]

\[
N_s^+\approx2.2720\ \mathrm{MN}
\]

\[
N_s^-\approx2.0842\ \mathrm{MN}
\]

总轴力：

\[
N=7.4128+2.2720+2.0842=11.7690\ \mathrm{MN}
\]

与冻结值相差：

\[
0.0010\ \mathrm{MN}
\]

相对误差约：

\[
0.008\%
\]

说明峰值状态与材料层合积分自洽。

---

## 25. 为什么最终选 Airy-2c

主要节点排序：

\[
9.788<10.974<11.770<11.950<12.882<14.026\ \mathrm{MN}
\]

分别对应：

- Airy-2b 偏保守下限；
- 钢壳屈服节点；
- Airy-2c 主路径峰值；
- 屈服左侧切线整板稳定参考；
- 旧二自由度上限候选；
- 均匀材料强度上限。

Airy-2c 在偏保守下限与偏高上限之间，能够同时体现整板后屈曲、层合局部应变和材料峰值，因此作为 Case-1 推荐理论。

---

# 第六篇　局部钢壳峰前与峰后分析

## 26. 局部模态与长宽比

\[
B_s=120\ \mathrm{mm}
\]

取：

\[
m_\ell=13
\]

半波长度：

\[
a_\ell=\frac{1600}{13}=123.077\ \mathrm{mm}
\]

长宽比：

\[
\boxed{\lambda_\ell=\frac{a_\ell}{B_s}=1.02564\approx1.026}
\]

局部半波接近方形。

---

## 27. 弹性局部屈曲应力

四边固支系数：

\[
k_\ell=6.97
\]

弹性局部屈曲应力：

\[
\sigma_{cr,\ell}^{E}=k_\ell\frac{\pi^2E_s}{12(1-\nu_s^2)}\left(\frac{t_s}{B_s}\right)^2
\]

代入：

\[
\boxed{\sigma_{cr,\ell}^{E}=1441.90\ \mathrm{MPa}}
\]

显著高于：

\[
f_y=355\ \mathrm{MPa}
\]

故局部钢壳不可能在弹性阶段先屈曲。

---

## 28. R–O 切线局部稳定复核

峰值最大钢应力：

\[
\sigma_s^{max}=355\ \mathrm{MPa}
\]

切线比：

\[
\frac{E_t^{RO}(f_y)}{E_s}=0.256318
\]

工程简化切线局部屈曲应力：

\[
\sigma_{cr,\ell}^{T,y-}=\sigma_{cr,\ell}^{E}\frac{E_t^{RO}(f_y)}{E_s}
\]

\[
\boxed{\sigma_{cr,\ell}^{T,y-}=369.58\ \mathrm{MPa}\approx369.6\ \mathrm{MPa}}
\]

局部稳定裕度：

\[
K_{AA}^{T,n}=\frac{369.58}{355}-1
\]

\[
\boxed{K_{AA}^{T,n}=0.04108\approx0.041>0}
\]

因此峰值前局部钢壳不控制。

---

## 29. Airy-3a 峰前结论

由于局部稳定门槛晚于 Airy-2c 峰值：

\[
\boxed{N_{u,1}^{Airy-3a}=N_{u,1}^{Airy-2c}=11.770\ \mathrm{MN}}
\]

无需在峰值前联立新增局部鼓曲幅值自由度。

---

## 30. Airy-3b 峰后鼓曲

峰值点：

\[
A_u^+=A_u^-=0.30\ \mathrm{mm}
\]

峰后局部鼓曲约在：

\[
\eta_{\ell,start}\approx21.8\ \mathrm{mm}
\]

开始明显增长。

对应：

\[
N_{\ell,start}\approx11.76\ \mathrm{MN}
\]

\[
\Delta_{\ell,start}\approx4.51\ \mathrm{mm}
\]

典型峰后节点：

\[
A^\pm\approx1.0\ \mathrm{mm}\Rightarrow N\approx11.49\ \mathrm{MN}
\]

\[
A^\pm\approx2.0\ \mathrm{mm}\Rightarrow N\approx10.10\ \mathrm{MN}
\]

\[
A^\pm\approx2.7\ \mathrm{mm}\Rightarrow N\approx8.49\ \mathrm{MN}
\]

因此局部鼓曲不改变峰值，但显著参与峰后退化。

---

# 第七篇　强度—刚度分离复核

## 31. 峰值点上下钢壳切线

上钢壳平均应力：

\[
\sigma_s^{avg,+}=355.0\ \mathrm{MPa}
\]

\[
\boxed{E_{s,t}^{+,avg}=52801.44\ \mathrm{MPa}=0.25632E_s}
\]

下钢壳平均应力：

\[
\sigma_s^{avg,-}=325.66\ \mathrm{MPa}
\]

逐点映射平均切线约：

\[
\boxed{E_{s,t}^{-,avg}\approx88923\ \mathrm{MPa}=0.4317E_s}
\]

上下钢壳不能统一取一个切线模量。

---

## 32. 一阶整板稳定复核

采用上下钢壳分侧 R–O 切线与 UHPC 原始物理切线，得到：

\[
\boxed{N_{cr,\eta}^{chk,physical}\approx13.366\ \mathrm{MN}}
\]

稳定裕度：

\[
\mathcal M_g=\frac{13.366}{11.770}-1
\]

\[
\boxed{\mathcal M_g\approx13.6\%}
\]

采用 UHPC 正则化切线时：

\[
N_{cr,\eta}^{chk,reg}\approx13.460\ \mathrm{MN}
\]

物理切线本身已为正，不是正则化掩盖了峰前稳定事件。

---

## 33. Case-1 最终稳定判断

无论采用旧的较不利统一切线参考：

\[
N_{cr,g}^{T-}=11.950\ \mathrm{MN}
\]

还是采用分侧应力驱动复核：

\[
N_{cr,\eta}^{chk}\approx13.366\ \mathrm{MN}
\]

均有：

\[
N_{cr}>N_{u,1}=11.770\ \mathrm{MN}
\]

局部钢壳又满足：

\[
369.6>355\ \mathrm{MPa}
\]

故没有证据支持峰值前发生更早整板或局部稳定控制。

---

# 第八篇　位移口径与 FEM 对照

## 34. 理论端缩与有限元位移组成

有限元加载点位移可分解为：

\[
\Delta_{FE}=\Delta_g+\Delta_{end}+\Delta_{contact}+\Delta_{loc}+\Delta_{multi}+\Delta_{meas}
\]

Case-1 理论峰值端缩：

\[
\Delta_{g,u}=4.482\ \mathrm{mm}
\]

有限元峰值位移：

\[
\Delta_{FE,u}=7.925\ \mathrm{mm}
\]

差值：

\[
\Delta_{gap}=7.925-4.482=3.443\ \mathrm{mm}
\]

若全部由局部鼓曲解释，需要约：

\[
A_{req}=3.65\ \mathrm{mm}
\]

而理论峰值点：

\[
A_u=0.30\ \mathrm{mm}
\]

所以位移差不能全部归因于局部鼓曲，也不能用 FEM 位移反向修改理论承载力。

---

## 35. FEM 峰值后验验证

有限元峰值：

\[
N_{u,FE}=11.723\ \mathrm{MN}
\]

理论偏差：

\[
\delta_N=\frac{11.770-11.723}{11.723}\times100\%
\]

\[
\boxed{\delta_N\approx0.4\%}
\]

该接近仅作为后验验证，不参与理论参数反标定。

---

# 第九篇　Case-1 最终事件排序与结论

## 36. 事件排序

\[
\boxed{N_y=10.974\ \mathrm{MN}}
\]

钢壳进入屈服；随后整板 Airy 膜力重分布继续提供承载储备；UHPC 局部高压区逐步达到峰值；最终：

\[
\boxed{N_{u,1}=11.770\ \mathrm{MN}}
\]

峰后 UHPC 软化区扩展，局部钢壳塑性鼓曲明显发展，承载力持续下降。

---

## 37. 节点总表

| 理论层级或节点 | 承载力 / MN | 作用与判断 |
|---|---:|---|
| 钢壳均匀屈服节点 | 10.974 | 第一个明确材料事件 |
| 弹性整板临界力 | 28.176 | 远高于材料承载区，不控制 |
| 屈服左侧切线整板临界 | 11.950 | 简化低刚度参考，仍高于峰值 |
| 均匀材料峰值 | 14.026 | 材料强度上限 |
| 旧二自由度模型 | 12.882 | 上限候选 |
| Airy-2 均匀材料闭合 | 14.026 | 退化为均匀材料上限，弃用 |
| Airy-2b 单向层合 | 9.788 | 偏保守下限 |
| Airy-2c 完整层合 | 11.770 | 推荐峰值 |
| Airy-3a 峰前局部校核 | 11.770 | 局部不先控制 |
| Airy-3b 峰后局部鼓曲 | 11.770 | 不改峰值，只影响峰后 |
| 分侧 R–O 一阶稳定复核 | 13.366 | 未发现更早整板事件 |
| FEM 峰值 | 11.723 | 后验验证 |

---

## 38. 最终锁定结果

\[
\boxed{N_{u,1}^{Airy-2c}=N_{u,1}^{Airy-3a}=N_{u,1}^{Airy-3b}=11.770\ \mathrm{MN}}
\]

\[
\boxed{\eta_u=21.27\ \mathrm{mm}}
\]

\[
\boxed{\varepsilon_{0,u}=0.002591}
\]

\[
\boxed{\Delta_{g,u}=4.482\ \mathrm{mm}}
\]

\[
\boxed{\sigma_s^{max}=355.0\ \mathrm{MPa}}
\]

\[
\boxed{\sigma_c^{max}=141.10\ \mathrm{MPa}}
\]

局部峰前稳定：

\[
\boxed{\sigma_{cr,\ell}^{T,y-}=369.6\ \mathrm{MPa}>355\ \mathrm{MPa}}
\]

\[
\boxed{K_{AA}^{T,n}=0.041>0}
\]

最终机制：

\[
\boxed{\text{整板 Airy 后屈曲}+\text{层合局部材料峰值控制}}
\]

局部钢壳鼓曲：

\[
\boxed{\text{峰前不控制，峰后显著参与退化}}
\]

---

# 第十篇　为什么每一步这样考虑

## 39. 为什么先算均匀材料上限

均匀材料上限提供一个不可超越的材料强度基准：

\[
N_{mat,u}=A_cf_c+A_sf_y
\]

它可以快速发现以下问题：

- 截面面积错误；
- 材料强度单位错误；
- PBL 被重复计入；
- 理论承载力异常高于材料上限。

对于任意 Case，都应首先计算该上限。

---

## 40. 为什么先算钢壳屈服节点

钢壳屈服节点是材料非线性开始显著影响整板刚度和膜力分配的第一个明确事件。

若局部板或整板弹性屈曲早于该节点，则计算应优先进入稳定分支；若屈服先发生，则后续应采用弹塑性切线和材料峰值路径。

因此任意 Case 都应比较：

\[
N_{cr,g}^{E},\quad N_{cr,\ell}^{E},\quad N_y
\]

---

## 41. 为什么 Airy-2 会失败

Airy-2 虽引入整板膜力场，但材料强度仍由单一平均应变控制，导致全截面同步达到材料峰值。

其失败表明：

\[
\boxed{\text{有 Airy 膜力场}\neq\text{已经有层合局部材料响应}}
\]

后续算例若出现：

\[
N_u\approx N_{mat,u}
\]

应首先检查是否仍采用统一平均应变材料闭合。

---

## 42. 为什么 Airy-2b 可能过于保守

Airy-2b 只保留纵向应变与纵向曲率，容易把整板双向弯曲效应过度集中到纵向局部压区。

对于长宽比远离 1、横向约束较弱或剪切耦合较小的板，Airy-2b 可能更适合；对于方板或双向弯曲明显的板，应升级为完整层合 Airy 模型。

---

## 43. 为什么局部钢壳不直接联立到峰值前

Case-1 局部钢壳在峰值点仍有正稳定裕度：

\[
K_{AA}^{T,n}=0.041>0
\]

若提前把局部鼓曲幅值加入全联立自由度，会增加方程复杂度，却不改变峰值控制机制。

因此采用事件触发原则：

\[
\boxed{\text{局部稳定未触发}\Rightarrow\text{不解锁局部鼓曲自由度}}
\]

对于其他 Case，若局部稳定门槛低于强度峰值，则必须在门槛处解锁局部幅值并继续路径。

---

## 44. 为什么稳定临界不等于极限承载力

稳定临界通常表示当前平衡分支的切线刚度退化或新分支出现：

\[
\det K_T=0
\]

它不一定意味着总承载力立即下降到峰值。

只有在无法建立后屈曲路径、或明确采用保守截断设计时，才可把稳定门槛当作保守上限。

理论上：

\[
N_u=\max N(\lambda)
\]

而不是简单：

\[
N_u=N_{K_T=0}
\]

---

# 第十一篇　扩展到 Case-2、Case-3 和其他参数组合

## 45. 参数变化时的总决策顺序

任何新算例都按以下顺序：

1. 锁定几何、材料、初始缺陷和真实局部分区；
2. 计算均匀材料上限；
3. 计算钢壳屈服节点；
4. 计算整板弹性临界力；
5. 对每一种局部子板计算弹性局部屈曲应力；
6. 判断弹性屈曲、钢壳屈服和 UHPC 峰值的事件先后；
7. 选择强度分支；
8. 计算整板 Airy 强度路径；
9. 对局部子板进行峰前稳定复核；
10. 用当前应力水平映射 R–O 切线刚度；
11. 比较强度峰值与整板、局部稳定门槛；
12. 若稳定门槛先出现，则切换到后屈曲分支；
13. 若强度峰值先出现，则峰值锁定，局部鼓曲主要用于峰后分析。

---

## 46. Case-2 的考虑方式

Case-2 真实钢壳分区：

\[
[80,360,360,360,360,80]\ \mathrm{mm}
\]

必须分别处理 80 mm 边板与 360 mm 中板。

### 46.1 80 mm 边板

其宽厚比小，弹性局部屈曲应力通常远高于屈服强度，因此：

- 不进入云露弹性后屈曲分支；
- 强度按钢材 R–O / 屈服路径；
- 刚度按当前应力映射 R–O 切线。

### 46.2 360 mm 中板

其弹性局部屈曲应力：

\[
\sigma_{cr,360}^{E}=249.28\ \mathrm{MPa}<0.85f_y
\]

因此需要经历：

\[
\text{弹性屈曲前}\rightarrow\text{云露弹性大挠度后屈曲}\rightarrow\text{强度截断或原有效应力分支}
\]

云露参数：

\[
A_0=0.225\ \mathrm{mm}
\]

\[
k_{crx}=10.845
\]

\[
k_p=43.310
\]

不得使用 \(A_0=0.90\ \mathrm{mm}\)。

### 46.3 Case-2 的关键变化

Case-2 与 Case-1 最大差别不是整板几何，而是局部分区宽度显著增大，局部钢壳可能在整板材料峰值前进入后屈曲。

因此必须优先解决：

- 云露幅值 \(A\) 是新增幅值还是总幅值；
- 局部屈曲分支与整板应变兼容；
- S2 后原强度有效应力口径；
- 上下钢壳分侧；
- 80 mm 与 360 mm 分区不能平均化。

### 46.4 Case-2 的强度与刚度接口

强度：

\[
N=N_c+t_s[160(\sigma_{80}^++\sigma_{80}^-)+1440(\sigma_{360}^{avg,+}+\sigma_{360}^{avg,-})]
\]

刚度：

\[
E_{80}^{t,\pm}=E_t^{RO}(|\sigma_{80}^{\pm}|)
\]

\[
E_{360,up}^{t,\pm}=E_t^{RO}(|\sigma_{360}^{avg,\pm}|)
\]

保守下限：

\[
E_{360,low}^{t,\pm}=E_t^{RO}(\min[f_y,\sigma_{x,max}^{\pm}])
\]

---

## 47. Case-3 的建议考虑方式

Case-3 若对应更宽局部板、更小钢壳厚度、更高 UHPC 强度、更大整板缺陷或更复杂分区，应按事件排序重新判断，不得直接沿用 Case-1 或 Case-2 的控制机制。

### 47.1 更宽局部板

若：

\[
B_s/t_s\uparrow
\]

则：

\[
\sigma_{cr,\ell}^{E}\propto\left(\frac{t_s}{B_s}\right)^2\downarrow
\]

局部屈曲更可能先发生，必须更早解锁局部鼓曲幅值。

### 47.2 更厚钢壳

若：

\[
t_s\uparrow
\]

则局部屈曲应力提高、钢壳面积与弯曲刚度提高，整板承载力与稳定裕度通常上升。但钢壳占比增加也可能使钢壳屈服后的切线刚度下降对整板稳定更敏感。

### 47.3 更高 UHPC 强度

若只提高 \(f_c\) 而 \(E_c\) 与 \(\varepsilon_{c0}\) 不同比例提高，材料峰值、切线退化和峰后软化位置都会变化。

不能只按面积乘强度提高承载力；必须重新计算：

\[
E_0=\frac{f_c}{\varepsilon_{c0}},\qquad n_c=\frac{E_c}{E_0}
\]

以及整条 UHPC 应力—应变曲线。

### 47.4 更大整板初始缺陷

若：

\[
\eta_0\uparrow
\]

则整板从初始阶段就具有更大的面外变形与附加弯曲，应变不均匀加剧，理论峰值通常下降、峰值挠度路径改变。

### 47.5 上下钢壳不对称

若上下钢壳厚度、初始缺陷、材料或局部分区不同，则必须保持：

\[
N_s^+\neq N_s^-
\]

\[
E_t^+\neq E_t^-
\]

\[
A^+\neq A^-
\]

不能再用 Case-1 的对称结果。

---

## 48. 其他参数组合的通用判断表

| 参数变化 | 主要影响 | 优先复核对象 |
|---|---|---|
| \(B_s\) 增大 | 局部屈曲提前 | \(\sigma_{cr,\ell}^{E}\)、云露分支 |
| \(t_s\) 增大 | 钢壳强度与刚度提高 | 钢壳屈服、整板刚度、局部屈曲 |
| \(t_c\) 增大 | UHPC 面积与弯曲刚度提高 | 材料峰值、整板稳定 |
| \(f_c\) 增大 | UHPC 强度上限提高 | UHPC 峰值应变与软化 |
| \(E_c\) 增大 | 整板弹性刚度提高 | \(N_{cr,g}^{E}\)、峰前应变分布 |
| \(f_y\) 增大 | 钢壳屈服节点提高 | R–O 参数一致性、局部屈曲分支 |
| \(\eta_0\) 增大 | 整板弯曲提前 | Airy 路径、峰值端缩 |
| \(A_0\) 增大 | 局部鼓曲提前 | 云露幅值、局部后屈曲 |
| 局部分区不均匀 | 不同子板分支不同 | 分区求和、上下分侧 |
| 上下钢壳不对称 | 中性轴与切线刚度耦合 | \(N_s^\pm\)、\(B^T\)、\(D^T\) |

---

# 第十二篇　后续数值算法建议

## 49. 强度路径算法

对于给定路径控制参数 \(\lambda\) 或 \(\eta\)：

1. 更新整板挠度和曲率；
2. 求解 Airy 膜力参数；
3. 计算层合应变场；
4. 更新 UHPC、上钢壳、下钢壳应力；
5. 对每个局部分区判断 S0/S1/S2 分支；
6. 积分得到 \(N_c,N_s^+,N_s^-\)；
7. 计算总轴力；
8. 记录材料峰值、局部屈曲和整板稳定事件；
9. 沿路径搜索 \(N\) 的最大值。

---

## 50. 刚度校核算法

对每个强度路径状态：

1. 从强度路径读取当前应力；
2. 上下钢壳、各局部分区分别计算 R–O 切线；
3. UHPC 计算原始物理切线；
4. 组装一阶整板切线刚度或完整校核矩阵；
5. 计算整板稳定裕度；
6. 计算局部稳定裕度；
7. 与当前强度路径荷载比较；
8. 判断是否需要分支切换。

---

## 51. 事件判定原则

### 51.1 强度峰值先出现

若：

\[
N_u^{str}<N_{cr,g}^{chk}
\]

且所有局部板：

\[
\mathcal M_{\ell,i}>0
\]

则强度峰值控制。

### 51.2 整板稳定先出现

若：

\[
N_{cr,g}^{chk}<N_u^{str}
\]

则整板稳定事件先发生，需要继续后屈曲路径，不能直接把该值写成最终 \(N_u\)。

### 51.3 局部稳定先出现

若某一子板：

\[
\mathcal M_{\ell,i}\le0
\]

则在该节点解锁局部鼓曲幅值，进入局部后屈曲强度分支。

### 51.4 代表应力敏感

若平均应力口径稳定而最大应力口径不稳定，应标记为刚度口径敏感，优先恢复逐点应力积分，不应直接折减承载力。

---

# 第十三篇　理论边界与风险声明

## 52. 当前体系不包含的内容

- PBL 独立轴压承载；
- PBL 显式弹簧势能；
- 钢—UHPC 界面滑移；
- 完整三维本构；
- 残余应力和焊接缺陷的显式分布；
- 端板、加载头和接触柔度；
- 全局柱整体屈曲；
- FEM 或试验反标定参数。

---

## 53. 结果使用边界

Case-1 的 \(11.770\ \mathrm{MN}\) 是当前理论体系下的板级轴压承载力结果，不应外推为：

- 任意长细比构件的柱整体承载力；
- 含真实端部连接和滑移的完整构件承载力；
- 所有局部分区参数下的统一公式；
- 已经完成全部数学严格性证明的唯一精确解。

其正确身份是：

\[
\boxed{\text{在锁定几何、材料、缺陷和边界假定下，通过整板 Airy 后屈曲、层合材料峰值和局部钢壳稳定复核得到的理论路径峰值}}
\]

---

# 第十四篇　Case-1 可直接调用的最终摘要

## 54. 固定输入

\[
a_c=B_c=1600\ \mathrm{mm}
\]

\[
t_c=42\ \mathrm{mm},\qquad t_s=4\ \mathrm{mm}
\]

\[
\eta_0=4.0\ \mathrm{mm}
\]

\[
B_s=120\ \mathrm{mm},\qquad A_0=0.30\ \mathrm{mm}
\]

\[
f_c=141.1\ \mathrm{MPa},\quad E_c=43400\ \mathrm{MPa},\quad \varepsilon_{c0}=0.0035
\]

\[
f_y=355\ \mathrm{MPa},\quad E_s=206000\ \mathrm{MPa},\quad p=0.0005,\quad n=10
\]

---

## 55. 关键节点

\[
N_y=10.974\ \mathrm{MN}
\]

\[
N_{cr,g}^{E}=28.176\ \mathrm{MN}
\]

\[
N_{cr,g}^{T-}=11.950\ \mathrm{MN}
\]

\[
N_{mat,u}=14.026\ \mathrm{MN}
\]

\[
N_{u,1}^{2DOF}=12.882\ \mathrm{MN}
\]

\[
N_{u,1}^{Airy-2b}=9.788\ \mathrm{MN}
\]

\[
\boxed{N_{u,1}^{Airy-2c}=11.770\ \mathrm{MN}}
\]

---

## 56. 峰值状态

\[
\boxed{\eta_u=21.27\ \mathrm{mm}}
\]

\[
\boxed{\varepsilon_{0,u}=0.002591}
\]

\[
\boxed{\Delta_{g,u}=4.482\ \mathrm{mm}}
\]

\[
\boxed{\sigma_s^{max}=355.0\ \mathrm{MPa}}
\]

\[
\boxed{\sigma_c^{max}=141.10\ \mathrm{MPa}}
\]

---

## 57. 稳定复核

整板：

\[
\boxed{N_{cr,\eta}^{chk}\approx13.366\ \mathrm{MN}>11.770\ \mathrm{MN}}
\]

局部钢壳：

\[
\boxed{\sigma_{cr,\ell}^{T,y-}=369.6\ \mathrm{MPa}>355\ \mathrm{MPa}}
\]

\[
\boxed{K_{AA}^{T,n}=0.041>0}
\]

---

## 58. 最终结论

\[
\boxed{N_{u,1}^{\mathrm{theory}}=11.770\ \mathrm{MN}}
\]

\[
\boxed{\text{Case-1 属于整板 Airy 后屈曲与层合局部材料峰值控制；局部钢壳鼓曲峰前不控制，峰后显著参与退化。}}
\]

---

# 第十五篇　建议的后续文件调用规则

## 59. 用本文件开展 Case-2

后续 Case-2 应继承：

- 强度—刚度分离；
- PBL 只作为强固支边界；
- 总轴力组成；
- UHPC 和钢材材料本构；
- 整板 Airy 形函数与路径峰值定义；
- 上下钢壳分侧；
- 稳定临界不自动等于极限承载力。

不得直接继承：

- Case-1 的 120 mm 局部板结果；
- Case-1 的局部屈曲系数；
- Case-1 的峰值承载力；
- Case-1 的上下钢壳应力分布；
- Case-1 的局部鼓曲启动点。

## 60. 用本文件开展 Case-3 或参数分析

每次改变参数后，必须重新执行：

\[
N_{mat,u}\rightarrow N_y\rightarrow N_{cr,g}^{E}\rightarrow\sigma_{cr,\ell}^{E}\rightarrow\text{强度分支}\rightarrow\text{Airy 路径}\rightarrow\text{局部复核}\rightarrow\text{R–O 刚度复核}
\]

不能只按 Case-1 的结果比例缩放。

---

# 结语

Case-1 的理论计算不是由单一屈曲公式或单一材料强度公式直接得到，而是通过以下逐级筛选形成：

\[
\boxed{\text{材料上限校核}\rightarrow\text{屈服节点}\rightarrow\text{整板弹性与切线稳定}\rightarrow\text{Airy 后屈曲}\rightarrow\text{层合局部材料峰值}\rightarrow\text{局部钢壳峰前复核}\rightarrow\text{峰后鼓曲发展}}
\]

这一计算路径的核心价值在于：

- 先确定哪个物理事件可能控制；
- 只在事件触发后解锁更复杂自由度；
- 强度和刚度分别计算、单向耦合；
- 不因非控制性的数学细节停滞主计算；
- 最终以路径峰值而不是单个临界方程确定承载力。

因此，Case-1 的现行推荐值保持为：

\[
\boxed{N_{u,1}^{\mathrm{theory}}=11.770\ \mathrm{MN}}
\]

并作为 Case-2、Case-3 及后续参数研究的理论基准，而不是用于直接反标定或比例外推的经验常数。

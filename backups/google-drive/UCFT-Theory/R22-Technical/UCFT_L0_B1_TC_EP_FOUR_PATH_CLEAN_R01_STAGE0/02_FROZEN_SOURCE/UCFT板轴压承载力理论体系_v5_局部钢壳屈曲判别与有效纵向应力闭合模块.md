# UCFT 板轴压承载力理论体系 v5：局部钢壳屈曲判别与有效纵向应力闭合模块

> 文件状态：v5-all-buckling 模块一。  
> 模块性质：理论体系模块，不是最终论文正文，不是设计规范，不是数值算例。  
> 生成范围：仅处理 PBL 间局部钢壳子板的屈曲判别、弹性屈后修正、弹塑性屈曲闭合、分区分侧有效纵向应力与钢壳承载力接口。  
> 不处理范围：不生成 UHPC 本构详细模块、不生成整板稳定矩阵、不生成后屈曲路径总求解、不生成最终论文正文。  

---

## 0. 模块定位与文件状态

本模块用于建立 UCFT 板轴压承载力理论体系 v5-all-buckling 中的“局部钢壳屈曲判别与有效纵向应力闭合”部分。其任务不是直接给出构件总极限承载力，而是在给定上、下钢壳几何、材料、初始缺陷和 PBL 间局部子板划分后，得到每一侧、每一区间钢壳的有效纵向应力：

\[
\sigma_{s,eff,i}^{\pm}
\]

以及局部稳定折减系数：

\[
\rho_{s,i}^{\pm}
=
\frac{\sigma_{s,eff,i}^{\pm}}{f_y}
\]

并进一步作为后续总承载力路径：

\[
N(\lambda)=N_c(\lambda)+N_s^+(\lambda)+N_s^-(\lambda)
\]

中的钢壳承载力输入。

本模块严格保留路径型理论边界：

\[
N_u=\max_{\lambda}N(\lambda)
\]

因此，本模块中的任一局部屈曲应力、局部弹塑性屈曲应力、局部屈后平均应力或局部强度截断事件，都不直接等同于 UCFT 板总极限承载力 \(N_u\)。

---

## 1. 来源文件识别与本模块调用边界

### 1.1 实际读取与登记的来源文件

| 序号 | 文件名 | 是否可读取 | 与本模块的关系 | 是否作为正式依据 | 风险说明 |
|---|---|---|---|---|---|
| 1 | `UCFT板轴压承载力理论体系_v4-locked-B1_原则边界.md.txt` | 可读取 | 锁定 UCFT 板对象、PBL 边界化处理、路径型承载力、局部钢壳四边固支边界、排除项 | 正式上位原则依据 | v4 中局部屈后公式部分需按本轮云露原式修正；v4 不是最终公式全集 |
| 2 | `考虑薄膜效应的钢箱混凝土壁板局部屈曲行为研究_云露.pdf` | 可读取 | 弹性大挠度屈后路径、Kármán 方程、Airy 应力函数、Galerkin 路径、式（2-32）及 \(k_{crx}\)、\(k_p\) | 弹性局部屈曲分支正式依据 | 云露未考虑钢材塑性；其经验有效宽度修正不进入当前模块 |
| 3 | `PBL加劲型薄壁钢管混凝土...塔的计算理论与设计方法研究_孙立鹏.pdf` | 可读取 | 单侧约束平板非弹性屈曲；第 3.3.2 节 Bleich–Ramberg–Osgood 弹塑性屈曲系数 | 弹塑性局部屈曲分支正式依据 | 需区分孙立鹏 Bleich 型原式与直接 \(E_t\) 替换简化式 |
| 4 | `PBL加劲型矩形钢管混凝土轴压柱局部屈曲性能分析_张宁.pdf` | 可读取 | PBL 加劲肋对局部屈曲、能量法、极限屈曲系数、PBL 刚度影响的机理参考 | 备用扩展依据 | 当前 UCFT v5 主线不显式引入张宁 PBL 弹簧能量 |
| 5 | `PBL加劲型矩形钢管混凝土局部屈曲理论素材包_学习过程完整版.md` | 可读取 | 张宁论文学习、复现和风险登记 | 辅助依据 | 不高于张宁原始 PDF；不作为规范或最终设计公式 |
| 6 | `PBL加劲型矩形钢管混凝土局部屈曲理论素材包_v1_待修订.md` | 可读取 | 张宁理论素材包 v1 待修订版 | 辅助依据 | 文件自身标注待修订；仅用于风险提示与机理索引 |

### 1.2 来源优先级

本模块采用以下优先级：

\[
\text{用户本轮锁定边界}
>
\text{v4-locked-B1 原则文件}
>
\text{孙立鹏第 3.3.2 节}
>
\text{云露第二章理论公式}
>
\text{张宁 PBL 能量法论文}
>
\text{PBL 理论素材包}
>
\text{模型记忆或旧对话残留印象}
\]

### 1.3 本模块的关键来源边界

1. **孙立鹏第 3.3.2 节是弹塑性局部屈曲主依据。**  
   因此，v5 主线采用孙立鹏 Bleich–R-O 原式，不把“直接 \(E_t\) 替换 \(E_s\)”作为主线。

2. **云露论文是弹性大挠度屈后路径主依据。**  
   因此，弹性局部屈曲分支采用云露式（2-32）形式，而不是 v4 中曾出现的待替换旧式。

3. **张宁 PBL 能量法只作为备用扩展模块。**  
   当前 UCFT v5 主线不引入 PBL 显式弹簧能量，不把 PBL 钢材作为独立轴压承载项。张宁能量法仅在后续需要放松 PBL 强固支假定、考虑 PBL 柔性支承时启用。

4. **PBL 理论素材包只作为辅助学习材料。**  
   其价值在于机理索引、公式复现、风险登记；不得高于原文 PDF。

---

## 2. UCFT 局部钢壳子板定义

### 2.1 UCFT 板力学隔离体

本理论中的 UCFT 板为力学隔离体：

\[
\text{UCFT 板}
=
\text{上钢壳}
+
\text{UHPC 连续核心板}
+
\text{下钢壳}
+
\text{PBL 加劲隔板的边界约束作用}
\]

其中，PBL 的作用边界为：

1. PBL 对钢壳局部子板提供强固支边界；
2. PBL 将钢壳划分为若干 PBL 间局部子板；
3. PBL 与 UHPC 在核心板层面简化为连续核心板的一部分；
4. PBL 钢材不作为独立轴压承载项；
5. 不引入 PBL 显式弹簧能量；
6. 不引入 PBL 钢材单独高弹模、高强度轴压贡献；
7. 不采用云露或其他文献中的经验有效宽度修正系数。

不得写成：

\[
N_c=N_{UHPC}+N_{PBL,steel}
\]

应写成：

\[
N_c=\int_{A_c}\sigma_c(\varepsilon_c)dA
\]

### 2.2 上、下钢壳与局部子板编号

上钢壳记为：

\[
s^+
\]

下钢壳记为：

\[
s^-
\]

第 \(i\) 个 PBL 间局部钢壳子板记为：

\[
i=1,\ldots,n_s^\pm
\]

其中 \(+\) 表示上钢壳，\(-\) 表示下钢壳。

### 2.3 局部坐标与几何参数

局部轴压方向：

\[
X=\text{轴压方向}
\]

第 \(i\) 个局部子板内部横向坐标：

\[
\bar Y_i=\text{第 }i\text{ 个局部子板横向坐标}
\]

第 \(i\) 个 PBL 间局部子板宽度：

\[
B_{s,i}^{\pm}=\text{第 }i\text{ 个 PBL 间局部子板宽度}
\]

局部屈曲纵向计算长度：

\[
a_{\ell,i}^{\pm}=\text{局部屈曲纵向计算长度}
\]

局部长宽比：

\[
\beta_i^\pm=\frac{a_{\ell,i}^{\pm}}{B_{s,i}^{\pm}}
\]

### 2.4 局部四边固支边界

PBL 对局部钢壳子板的约束被前置为强固支边界。对局部子板边界：

\[
w_s=0,\qquad \frac{\partial w_s}{\partial n}=0
\]

该边界表示局部子板边界处的面外位移和转角均被约束。这里的固支边界是 PBL 作用在当前主线中的唯一显式体现。

### 2.5 局部固支形函数

第 \(i\) 个局部子板的固支形函数取：

\[
\psi_{\ell,i}^{\pm}(X,\bar Y_i)
=
\left[
1-\cos\left(\frac{2\pi mX}{a_{\ell,i}^{\pm}}\right)
\right]
\left[
1-\cos\left(\frac{2\pi \bar Y_i}{B_{s,i}^{\pm}}\right)
\right]
\]

其中：

\[
m=\text{纵向半波数}
\]

该形函数满足四边固支边界。具体地，当 \(X=0,a_{\ell,i}^{\pm}\) 或 \(\bar Y_i=0,B_{s,i}^{\pm}\) 时，面外位移为零；同时相应边界的一阶法向导数也为零。

---

## 3. 弹性局部屈曲基准

### 3.1 四边固支基准屈曲系数

对局部四边固支钢壳子板，采用基准屈曲系数：

\[
k_{cc}(m,\beta)
=
4\frac{\beta^2}{m^2}
+
\frac{8}{3}
+
4\frac{m^2}{\beta^2}
\]

当：

\[
\beta=m
\]

有：

\[
k_{cc,\min}
=
\frac{32}{3}
=
10.67
\]

该屈曲系数用于建立局部钢壳子板的弹性局部屈曲基准。

### 3.2 第 \(i\) 个局部子板的弹性屈曲应力

第 \(i\) 个局部子板、任意侧 \((\pm)\) 的弹性屈曲应力为：

\[
\sigma_{s,cr,i}^{E,\pm}
=
k_{cc,i}^{\pm}
\frac{\pi^2E_s}
{12(1-\nu_s^2)}
\left(
\frac{t_s^\pm}{B_{s,i}^{\pm}}
\right)^2
\]

其中：

\[
k_{cc,i}^{\pm}
=
k_{cc}(m_i^\pm,\beta_i^\pm)
\]

若取最小弹性屈曲系数，则：

\[
k_{cc,i}^{\pm}
=
\frac{32}{3}
\]

于是：

\[
\sigma_{s,cr,i}^{E,\pm}
=
\frac{32}{3}
\frac{\pi^2E_s}
{12(1-\nu_s^2)}
\left(
\frac{t_s^\pm}{B_{s,i}^{\pm}}
\right)^2
\]

### 3.3 物理含义与使用边界

\[
\sigma_{s,cr,i}^{E,\pm}
\]

只表示：若钢材始终保持线弹性，且局部子板可按四边固支处理，则该局部子板发生线弹性局部屈曲的理论临界应力。

该式不能直接作为 UCFT 板总极限承载力；也不能在钢材已进入明显非线性阶段后仍单独作为最终屈曲事件使用。它在本模块中的主要作用是：

1. 作为局部子板弹性屈曲基准；
2. 与比例极限 \(f_p=0.85f_y\) 比较，判别屈曲发生时钢材是否仍处于比例弹性阶段；
3. 为弹性屈后分支或弹塑性屈曲分支提供分流入口。

---

## 4. 比例极限分支判据

### 4.1 比例极限定义

采用钢材比例极限：

\[
f_p=0.85f_y
\]

其中 \(f_y\) 为钢材屈服强度。

### 4.2 分支判据

若：

\[
\sigma_{s,cr,i}^{E,\pm}\le f_p
\]

即：

\[
\sigma_{s,cr,i}^{E,\pm}\le0.85f_y
\]

则认为局部子板在比例弹性阶段发生局部屈曲，进入弹性局部屈曲分支，并允许调用云露弹性大挠度屈后理论。

若：

\[
\sigma_{s,cr,i}^{E,\pm}> f_p
\]

即：

\[
\sigma_{s,cr,i}^{E,\pm}>0.85f_y
\]

则说明按弹性屈曲基准估计时，局部屈曲事件已经落在钢材比例极限之后，进入弹塑性局部屈曲分支，并采用孙立鹏 Bleich–R-O 弹塑性屈曲主线。

### 4.3 判据的边界声明

\[
\boxed{
0.85f_y
\text{ 只用于判断局部屈曲发生时钢材是否仍处于比例弹性阶段，不用于截断弹性屈后路径。}
}
\]

因此，若进入弹性局部屈曲分支，后续屈后路径的强度截断仍由：

\[
\sigma_{eq,\max}(A_u,A_0)=f_y
\]

或单向压应力占优时的：

\[
|\sigma_{x,\min}(A_u,A_0)|=f_y
\]

控制，而不是由 \(0.85f_y\) 控制。

---

## 5. 弹性局部屈曲分支：云露大挠度屈后路径

### 5.1 启用条件

若：

\[
\sigma_{s,cr,i}^{E,\pm}\le0.85f_y
\]

则第 \(i\) 个局部子板、对应侧 \((\pm)\) 的局部屈曲发生于比例弹性阶段，可采用云露弹性大挠度屈后理论修正屈后纵向平均应力。

### 5.2 云露理论的可迁移内容

本模块仅迁移云露理论中的以下内容：

1. 单侧约束钢壁板只能向自由侧鼓曲的变形特征；
2. 固支边界下的挠曲函数；
3. 初始缺陷参与的大挠度屈曲路径；
4. Kármán 大挠度方程；
5. Airy 应力函数与 Galerkin 求解框架；
6. 屈后轴向平均应力表达；
7. \(k_{crx}\) 与 \(k_p\) 的闭式表达。

不迁移以下内容：

1. 云露经验有效宽度修正系数；
2. 云露数据库修正系数；
3. 弹塑性屈曲阶段的材料塑性描述；
4. 将云露普通钢箱混凝土壁板全部参数无条件套用于 UCFT。

### 5.3 挠度与初始缺陷

对局部子板，可写：

\[
w_i^\pm(X,\bar Y_i)
=
A_i^\pm\psi_{\ell,i}^{\pm}(X,\bar Y_i)
\]

初始缺陷：

\[
w_{0i}^\pm(X,\bar Y_i)
=
A_{0i}^\pm\psi_{\ell,i}^{\pm}(X,\bar Y_i)
\]

其中 \(A_i^\pm\) 为加载后局部鼓曲幅值，\(A_{0i}^\pm\) 为初始缺陷幅值。

### 5.4 云露式（2-32）对应的屈后轴向平均荷载

严格采用云露式（2-32）对应形式：

\[
p_x(A,A_0)
=
\left[
k_{crx}
\frac{A}{A+A_0}
+
k_p(1-\nu_s^2)
\left(
\frac{2A_0A+A^2}{t_s^2}
\right)
\right]
\frac{\pi^2D_s}{B_s^2}
\]

其中：

\[
D_s=\frac{E_st_s^3}{12(1-\nu_s^2)}
\]

屈后纵向平均应力为：

\[
\sigma_{s,post}^{avg}
=
\frac{p_x(A,A_0)}{t_s}
\]

代入 \(D_s\) 后：

\[
\sigma_{s,post}^{avg}(A,A_0)
=
\left[
k_{crx}
\frac{A}{A+A_0}
+
k_p(1-\nu_s^2)
\left(
\frac{2A_0A+A^2}{t_s^2}
\right)
\right]
\frac{\pi^2E_st_s^2}{12(1-\nu_s^2)B_s^2}
\]

该式由两部分组成：

第一部分：

\[
k_{crx}\frac{A}{A+A_0}
\]

为初始缺陷影响下的屈曲特征项。若 \(A_0=0\)，该项退化为 \(k_{crx}\)。

第二部分：

\[
k_p(1-\nu_s^2)
\left(
\frac{2A_0A+A^2}{t_s^2}
\right)
\]

为大挠度薄膜效应贡献项。该项来自 Kármán 几何非线性中形如：

\[
\frac12(w_X+w_{0,X})^2-\frac12w_{0,X}^2
\]

的二次项展开，其核心幅值组合为：

\[
2A_0A+A^2
\]

### 5.5 \(k_{crx}\) 闭式表达

云露闭式表达为：

\[
k_{crx}
=
\frac{
4(3m^4+2m^2\beta^2+3\beta^4)
}
{
3m^2\beta^2
}
\]

其中：

\[
\beta=\frac{a}{b}
\]

在 UCFT 局部子板中对应：

\[
\beta_i^\pm=\frac{a_{\ell,i}^{\pm}}{B_{s,i}^{\pm}}
\]

若将云露符号迁移为 UCFT 局部子板符号，则：

\[
k_{crx,i}^{\pm}
=
\frac{
4\left[3(m_i^\pm)^4+2(m_i^\pm)^2(\beta_i^\pm)^2+3(\beta_i^\pm)^4\right]
}
{
3(m_i^\pm)^2(\beta_i^\pm)^2
}
\]

当 \(a/b\) 为整数且 \(m=a/b\) 时：

\[
k_{crx}=10.67
\]

该数值与四边固支基准：

\[
k_{cc,\min}=\frac{32}{3}=10.67
\]

一致。

### 5.6 \(k_p\) 闭式表达

云露薄膜效应贡献系数：

\[
k_p
=
\frac{
272m^{16}
+
2856m^{14}\beta^2
+
11273m^{12}\beta^4
+
23146m^{10}\beta^6
+
31506m^8\beta^8
+
23146m^6\beta^{10}
+
11273m^4\beta^{12}
+
2856m^2\beta^{14}
+
272\beta^{16}
}
{
m^2\beta^2
(m^2+\beta^2)^2
(4m^2+\beta^2)^2
(m^2+4\beta^2)^2
}
\]

迁移到第 \(i\) 个 UCFT 局部子板时：

\[
k_{p,i}^{\pm}
=
k_p(m_i^\pm,\beta_i^\pm)
\]

当 \(a/b\) 为整数且 \(m=a/b\) 时：

\[
k_p=42.64
\]

### 5.7 极限幅值与强度截断

弹性屈后路径不能无限延伸。局部极限幅值 \(A_u\) 由钢材强度控制。

一般采用 von Mises 等效应力截断：

\[
\sigma_{eq,\max}(A_u,A_0)=f_y
\]

若单向压应力占优，可退化为：

\[
|\sigma_{x,\min}(A_u,A_0)|=f_y
\]

由此得到：

\[
\sigma_{s,u}^{avg}
=
\sigma_{s,post}^{avg}(A_u,A_0)
\]

局部稳定折减系数：

\[
\rho_s^{E-post}
=
\frac{\sigma_{s,u}^{avg}}{f_y}
\]

### 5.8 第 \(i\) 个区间的弹性屈后应力

考虑横向加权后：

\[
A_i^\pm=\omega_i^\pm A^\pm
\]

且：

\[
A_{0i}^\pm=A_0^\pm
\]

或独立给定。则第 \(i\) 个区间的屈后平均应力为：

\[
\sigma_{s,post,i}^{avg,\pm}
=
\left[
k_{crx,i}^{\pm}
\frac{\omega_i^\pm A^\pm}{\omega_i^\pm A^\pm+A_{0i}^\pm}
+
k_{p,i}^{\pm}(1-\nu_s^2)
\left(
\frac{
2A_{0i}^\pm\omega_i^\pm A^\pm
+
(\omega_i^\pm A^\pm)^2
}
{(t_s^\pm)^2}
\right)
\right]
\frac{\pi^2D_s^\pm}
{(B_{s,i}^{\pm})^2t_s^\pm}
\]

其中：

\[
D_s^\pm=\frac{E_s(t_s^\pm)^3}{12(1-\nu_s^2)}
\]

极限幅值由：

\[
\sigma_{eq,\max,i}^{\pm}(A_u^\pm,A_{0i}^\pm)=f_y
\]

或单向压应力控制式：

\[
|\sigma_{x,\min,i}^{\pm}(A_u^\pm,A_{0i}^\pm)|=f_y
\]

确定。

最终：

\[
\sigma_{s,u,i}^{avg,\pm}
=
\sigma_{s,post,i}^{avg,\pm}(A_u^\pm,A_{0i}^\pm)
\]

\[
\rho_{s,i}^{E-post,\pm}
=
\frac{\sigma_{s,u,i}^{avg,\pm}}{f_y}
\]

### 5.9 弹性分支的使用边界

\[
\boxed{
\text{云露弹性大挠度屈后公式只用于 } 
\sigma_{s,cr,i}^{E,\pm}\le0.85f_y
\text{ 的弹性局部屈曲分支。}
}
\]

若：

\[
\sigma_{s,cr,i}^{E,\pm}>0.85f_y
\]

不得继续使用云露弹性屈后公式修正屈后强度，应进入孙立鹏 Bleich–R-O 弹塑性屈曲分支。

---

## 6. 弹塑性局部屈曲分支：孙立鹏 Bleich–R-O 主线

### 6.1 启用条件

若：

\[
\sigma_{s,cr,i}^{E,\pm}>0.85f_y
\]

则说明按弹性基准判断时，局部屈曲不再发生于比例弹性阶段，应进入弹塑性局部屈曲分支。

### 6.2 钢材 Ramberg–Osgood 本构

采用孙立鹏第 3.3.2 节对应的 R-O 本构：

\[
\varepsilon
=
\varepsilon_e+\varepsilon_p
=
\frac{\sigma}{E_s}
+
p\left(\frac{\sigma}{f_y}\right)^n
\]

其中：

\[
p=\text{钢材屈服强度 }f_y\text{ 对应的塑性应变}
\]

\[
n=\text{应变硬化指数}
\]

### 6.3 切线模量

由：

\[
\varepsilon
=
\frac{\sigma}{E_s}
+
p\left(\frac{\sigma}{f_y}\right)^n
\]

对 \(\sigma\) 求导：

\[
\frac{d\varepsilon}{d\sigma}
=
\frac1{E_s}
+
\frac{np}{f_y}
\left(
\frac{\sigma}{f_y}
\right)^{n-1}
\]

因此切线模量为：

\[
E_t
=
\frac{d\sigma}{d\varepsilon}
=
\left[
\frac{1}{E_s}
+
\frac{np}{f_y}
\left(
\frac{\sigma}{f_y}
\right)^{n-1}
\right]^{-1}
\]

定义切线模量比：

\[
\eta=\frac{E_t}{E_s}
\]

### 6.4 孙立鹏 Bleich 型弹塑性平衡方程

孙立鹏采用 Bleich 法，将弹塑性钢板处理为正交异性板。其弹塑性平衡方程可写为：

\[
D\left(
\eta\frac{\partial^4\omega}{\partial x^4}
+
2\sqrt{\eta}\frac{\partial^4\omega}{\partial x^2\partial y^2}
+
\frac{\partial^4\omega}{\partial y^4}
\right)
+
N_x\frac{\partial^2\omega}{\partial x^2}
=
0
\]

其中：

\[
D=\frac{E_st_s^3}{12(1-\nu_s^2)}
\]

\[
\eta=\frac{E_t}{E_s}
\]

该方程与简单将 \(E_s\) 替换为 \(E_t\) 不同。其特征在于：纵向四阶项乘以 \(\eta\)，混合四阶项乘以 \(\sqrt{\eta}\)，横向四阶项仍保留弹性刚度基准。这是 Bleich 型正交异性弹塑性屈曲修正的核心。

### 6.5 弹塑性屈曲系数

弹塑性屈曲系数为：

\[
k_{ep}
=
\frac{4a^2}{b^2m^2}
+
\frac{4b^2m^2}{a^2}\eta
+
\frac{8}{3}\sqrt{\eta}
\]

写成长宽比形式：

\[
\beta=\frac{a}{b}
\]

则：

\[
k_{ep}(m,\beta,\eta)
=
4\frac{\beta^2}{m^2}
+
4\frac{m^2}{\beta^2}\eta
+
\frac{8}{3}\sqrt{\eta}
\]

当对 \(\beta\) 取极值时，最小弹塑性屈曲系数为：

\[
k_{ep,\min}
=
\frac{32}{3}\sqrt{\eta}
\]

该式表明，当钢材进入非线性阶段后：

\[
E_t<E_s
\]

\[
\eta<1
\]

从而：

\[
k_{ep,\min}<\frac{32}{3}
\]

即局部屈曲系数被材料非线性削弱。

### 6.6 弹塑性屈曲应力隐式方程

由于：

\[
\eta=\frac{E_t(\sigma)}{E_s}
\]

且 \(E_t\) 本身取决于应力 \(\sigma\)，弹塑性屈曲应力必须通过隐式方程求解：

\[
\sigma_{s,cr}^{ep}
=
k_{ep}
[
m,\beta,\eta(\sigma_{s,cr}^{ep})
]
\frac{\pi^2E_s}
{12(1-\nu_s^2)}
\left(
\frac{t_s}{B_s}
\right)^2
\]

对第 \(i\) 个区间、任意侧 \((\pm)\)，写为：

\[
\sigma_{s,cr,i}^{ep,\pm}
=
k_{ep,i}^{\pm}
[
m_i^\pm,\beta_i^\pm,\eta(\sigma_{s,cr,i}^{ep,\pm})
]
\frac{\pi^2E_s}
{12(1-\nu_s^2)}
\left(
\frac{t_s^\pm}{B_{s,i}^{\pm}}
\right)^2
\]

若采用最小屈曲系数，则：

\[
\sigma_{s,cr,i}^{ep,\pm}
=
\frac{32}{3}
\sqrt{
\frac{E_t(\sigma_{s,cr,i}^{ep,\pm})}{E_s}
}
\frac{\pi^2E_s}
{12(1-\nu_s^2)}
\left(
\frac{t_s^\pm}{B_{s,i}^{\pm}}
\right)^2
\]

### 6.7 弹塑性有效应力

当前阶段可直接取弹塑性屈曲应力作为有效应力：

\[
\sigma_{s,eff,i}^{ep,\pm}
=
\sigma_{s,cr,i}^{ep,\pm}
\]

设计保守时：

\[
\sigma_{s,eff,i}^{ep,\pm}
=
\min
\left(
\sigma_{s,cr,i}^{ep,\pm},
f_y
\right)
\]

对应折减系数：

\[
\rho_{s,i}^{ep,\pm}
=
\frac{\sigma_{s,eff,i}^{ep,\pm}}{f_y}
\]

### 6.8 弹塑性分支的物理解释

弹塑性分支的核心不是“屈曲后再大挠度强化”，而是“局部屈曲事件本身已经受到材料非线性的削弱”。因此，其基本逻辑为：

\[
\text{R-O 本构}
\rightarrow
E_t(\sigma)
\rightarrow
\eta(\sigma)
\rightarrow
k_{ep}(\eta)
\rightarrow
\sigma_{s,cr}^{ep}
\rightarrow
\sigma_{s,eff}^{ep}
\rightarrow
\rho_s^{ep}
\]

该路径与云露弹性大挠度屈后路径严格分离。

---

## 7. 工程简化对照：直接 \(E_t\) 替换式

### 7.1 简化式

作为工程简化对照，可写：

\[
\sigma_{s,cr}^{ep,simp}
=
k_{cc}
\frac{\pi^2E_t(\sigma_{s,cr}^{ep,simp})}
{12(1-\nu_s^2)}
\left(\frac{t_s}{B_s}\right)^2
\]

对第 \(i\) 个区间、任意侧：

\[
\sigma_{s,cr,i}^{ep,simp,\pm}
=
k_{cc,i}^{\pm}
\frac{\pi^2E_t(\sigma_{s,cr,i}^{ep,simp,\pm})}
{12(1-\nu_s^2)}
\left(
\frac{t_s^\pm}{B_{s,i}^{\pm}}
\right)^2
\]

### 7.2 简化式与主线差异

直接 \(E_t\) 替换式只是把弹性屈曲式：

\[
\sigma_{s,cr}^{E}
=
k_{cc}
\frac{\pi^2E_s}
{12(1-\nu_s^2)}
\left(\frac{t_s}{B_s}\right)^2
\]

中的 \(E_s\) 替换为 \(E_t\)。该处理没有体现孙立鹏 Bleich 型正交异性修正中的：

\[
\sqrt{\eta}
\]

耦合项，也没有体现：

\[
\eta\frac{\partial^4\omega}{\partial x^4}
+
2\sqrt{\eta}\frac{\partial^4\omega}{\partial x^2\partial y^2}
+
\frac{\partial^4\omega}{\partial y^4}
\]

这种弹塑性各向异性弯曲刚度结构。

因此：

\[
\boxed{
\text{直接 }E_t\text{ 替换式只作为工程简化对照或估算，不作为 v5 主线。}
}
\]

---

## 8. 多 PBL 间局部区间横向加权

### 8.1 加载后局部鼓曲幅值加权

同侧多个 PBL 间钢壳区间不应简单假定为完全相同变形和完全相同平均应力。当前采用横向加权修正：

\[
A_i^\pm=\omega_i^\pm A^\pm
\]

其中：

\[
A^\pm=\text{同侧统一局部鼓曲幅值参数}
\]

\[
\omega_i^\pm=\text{第 }i\text{ 个局部区间横向权重}
\]

若整体模态为：

\[
\psi_c(X,Y)
=
\sin\left(\frac{\pi X}{a_c}\right)
\sin\left(\frac{\pi Y}{B_c}\right)
\]

可取：

\[
\omega_i^\pm
=
\frac{\max_X|\psi_c(X,Y_i^\pm)|}
{\max_{X,Y}|\psi_c(X,Y)|}
\]

若同侧等分，则：

\[
\omega_i^\pm
=
\sin\left[
\frac{\pi}{n_s^\pm}
\left(
i-\frac12
\right)
\right]
\]

### 8.2 初始缺陷不加权

局部初始缺陷来源于制造误差、焊接变形、局部不平整或装配偏差，不应随整体一阶挠曲模态同步缩放。因此：

\[
A_{0i}^\pm\ne \omega_i^\pm A_0^\pm
\]

应写为：

\[
A_{0i}^\pm=A_0^\pm
\]

或保留独立缺陷：

\[
A_{0i}^\pm=\text{第 }i\text{ 个区间独立制造缺陷幅值}
\]

### 8.3 加权后的弹性屈后表达

对弹性屈曲分支，第 \(i\) 个区间的屈后平均应力应写为：

\[
\sigma_{s,post,i}^{avg,\pm}
=
\sigma_{s,post}^{avg}
\left(
\omega_i^\pm A^\pm,
A_{0i}^\pm
\right)
\]

即：

\[
\sigma_{s,post,i}^{avg,\pm}
=
\left[
k_{crx,i}^{\pm}
\frac{\omega_i^\pm A^\pm}{\omega_i^\pm A^\pm+A_{0i}^\pm}
+
k_{p,i}^{\pm}(1-\nu_s^2)
\left(
\frac{
2A_{0i}^\pm\omega_i^\pm A^\pm
+
(\omega_i^\pm A^\pm)^2
}
{(t_s^\pm)^2}
\right)
\right]
\frac{\pi^2D_s^\pm}
{(B_{s,i}^{\pm})^2t_s^\pm}
\]

该式保留了“加载后鼓曲幅值加权、初始缺陷不加权”的 B1 处理。

---

## 9. 分区分侧有效应力闭合

### 9.1 局部有效应力分支闭合

第 \(i\) 个局部区间、任意侧 \((\pm)\) 的有效应力为：

\[
\sigma_{s,eff,i}^{\pm}
=
\begin{cases}
\sigma_{s,u,i}^{avg,\pm},
&
\sigma_{s,cr,i}^{E,\pm}\le0.85f_y
\\[6pt]
\sigma_{s,eff,i}^{ep,\pm},
&
\sigma_{s,cr,i}^{E,\pm}>0.85f_y
\end{cases}
\]

其中：

\[
\sigma_{s,u,i}^{avg,\pm}
=
\text{云露弹性屈后路径在强度截断幅值处的纵向平均应力}
\]

\[
\sigma_{s,eff,i}^{ep,\pm}
=
\text{孙立鹏 Bleich–R-O 弹塑性屈曲分支得到的有效应力}
\]

### 9.2 局部稳定折减系数

定义：

\[
\rho_{s,i}^{\pm}
=
\frac{\sigma_{s,eff,i}^{\pm}}{f_y}
\]

因此：

\[
\sigma_{s,eff,i}^{\pm}
=
\rho_{s,i}^{\pm}f_y
\]

### 9.3 上钢壳承载力

上钢壳承载力：

\[
N_s^+
=
\sum_{i=1}^{n_s^+}
B_{s,i}^+t_s^+
\sigma_{s,eff,i}^{+}
\]

或：

\[
N_s^+
=
\sum_{i=1}^{n_s^+}
B_{s,i}^+t_s^+
\rho_{s,i}^{+}f_y
\]

### 9.4 下钢壳承载力

下钢壳承载力：

\[
N_s^-
=
\sum_{i=1}^{n_s^-}
B_{s,i}^-t_s^-
\sigma_{s,eff,i}^{-}
\]

或：

\[
N_s^-
=
\sum_{i=1}^{n_s^-}
B_{s,i}^-t_s^-
\rho_{s,i}^{-}f_y
\]

### 9.5 上下钢壳非对称边界

必须保留：

\[
A_i^+\ne A_i^-
\]

\[
\sigma_{s,i}^{+}\ne\sigma_{s,i}^{-}
\]

\[
\rho_{s,i}^{+}\ne\rho_{s,i}^{-}
\]

除非后续明确给出几何、材料、初始缺陷、边界和加载完全对称的附加假定。

---

## 10. 与总承载力路径的接口

本模块输出接口为：

\[
N_s^\pm(\lambda)
\]

\[
\sigma_{s,eff,i}^{\pm}(\lambda)
\]

\[
\rho_{s,i}^{\pm}(\lambda)
\]

总承载力路径由后续模块闭合：

\[
N(\lambda)=N_c(\lambda)+N_s^+(\lambda)+N_s^-(\lambda)
\]

\[
N_u=\max_\lambda N(\lambda)
\]

其中：

\[
N_c(\lambda)=\int_{A_c}\sigma_c[\varepsilon_c(\lambda)]dA
\]

而本模块只提供：

\[
N_s^+(\lambda),\qquad N_s^-(\lambda)
\]

不能把任意局部钢壳屈曲事件直接写成：

\[
N_u=N_{s,cr}+N_c
\]

也不能把：

\[
\sigma_{s,cr}^{E}
\]

或：

\[
\sigma_{s,cr}^{ep}
\]

直接等同于总承载力峰值。

---

## 11. 风险标记

### 11.1 公式使用风险

1. 云露弹性大挠度屈后公式只用于弹性屈曲分支：

\[
\sigma_{s,cr,i}^{E,\pm}\le0.85f_y
\]

2. 孙立鹏 Bleich–R-O 公式作为弹塑性屈曲主线：

\[
\sigma_{s,cr,i}^{E,\pm}>0.85f_y
\]

3. 直接 \(E_t\) 替换式只作为工程简化对照，不作为 v5 主线。

4. \(0.85f_y\) 只是分支判据，不是强度截断。

5. 云露式（2-32）中膜效应项应采用：

\[
k_p(1-\nu_s^2)
\left(
\frac{2A_0A+A^2}{t_s^2}
\right)
\]

不得继续采用与该式不一致的旧式表达。

### 11.2 PBL 处理风险

1. 张宁 PBL 能量法不进入当前主线；
2. PBL 不作为独立轴压承载项；
3. PBL 不作为显式弹簧能量项；
4. 张宁中的 \(\gamma_p,\gamma_s,\delta\) 等参数只在放松强固支边界时作为备用扩展；
5. 不采用张宁有效宽度经验公式作为当前 UCFT 主线。

### 11.3 缺陷与分区风险

1. 加载后局部鼓曲幅值可以按整体形函数横向权重加权；
2. 初始缺陷不随整体形函数横向权重缩放；
3. 不同局部区间不应默认具有相同平均应力；
4. 上下钢壳不应默认对称。

### 11.4 承载力定义风险

1. 局部钢壳有效应力不是总极限承载力；
2. 局部屈曲事件不是总极限承载力；
3. 弹塑性屈曲事件不是总极限承载力；
4. 总极限承载力必须由路径峰值确定：

\[
N_u=\max_\lambda N(\lambda)
\]

---

## 12. 本模块的最终公式链

本模块可压缩为以下公式链：

\[
\text{PBL 强固支边界}
\rightarrow
\psi_{\ell,i}^{\pm}
\rightarrow
k_{cc,i}^{\pm}
\rightarrow
\sigma_{s,cr,i}^{E,\pm}
\]

\[
\sigma_{s,cr,i}^{E,\pm}
\le0.85f_y
\Rightarrow
\text{云露弹性屈后分支}
\Rightarrow
\sigma_{s,u,i}^{avg,\pm}
\Rightarrow
\rho_{s,i}^{E-post,\pm}
\]

\[
\sigma_{s,cr,i}^{E,\pm}
>0.85f_y
\Rightarrow
\text{孙立鹏 Bleich–R-O 弹塑性分支}
\Rightarrow
\sigma_{s,cr,i}^{ep,\pm}
\Rightarrow
\sigma_{s,eff,i}^{ep,\pm}
\Rightarrow
\rho_{s,i}^{ep,\pm}
\]

\[
\sigma_{s,eff,i}^{\pm}
=
\begin{cases}
\sigma_{s,u,i}^{avg,\pm},
&
\sigma_{s,cr,i}^{E,\pm}\le0.85f_y
\\[6pt]
\sigma_{s,eff,i}^{ep,\pm},
&
\sigma_{s,cr,i}^{E,\pm}>0.85f_y
\end{cases}
\]

\[
N_s^\pm
=
\sum_i
B_{s,i}^{\pm}t_s^\pm
\sigma_{s,eff,i}^{\pm}
\]

\[
N(\lambda)
=
N_c(\lambda)+N_s^+(\lambda)+N_s^-(\lambda)
\]

\[
N_u
=
\max_\lambda N(\lambda)
\]

---

## 13. 后续模块接口

模块二应继续处理：

1. 胡文旭 UHPC 本构；
2. UHPC 切线模量；
3. 钢材 R-O 切线模量材料接口；
4. 上下钢壳非对称运动学；
5. 周俊 DP 与王淑楠 W-W 多轴破坏校核接口。

模块三应继续处理：

1. UCFT 整板四边简支形函数；
2. 上下钢壳总挠度；
3. 局部—整体耦合膜应变；
4. 切线刚度矩阵元素积分；
5. \(\det\mathbf K_T=0\) 稳定事件；
6. 后屈曲路径追踪；
7. \(N_u=\max_\lambda N(\lambda)\) 的路径峰值闭合。

---

## 14. 文件使用声明

本文件为 UCFT 板轴压承载力理论体系 v5-all-buckling 的模块一理论文件。其作用是为后续模块提供局部钢壳有效纵向应力输入，不是最终论文正文，不是设计规范，不是完整设计计算书。后续若退化为设计型简化公式，必须以路径型理论为上位基础，不得反向用简化公式替代理论路径。

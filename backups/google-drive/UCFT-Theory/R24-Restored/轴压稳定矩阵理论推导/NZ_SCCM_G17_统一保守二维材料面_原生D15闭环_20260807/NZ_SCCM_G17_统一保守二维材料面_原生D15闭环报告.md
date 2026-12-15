# NZ-SCCM G17：普通混凝土 / UHPC 共用二维保守材料面 → 原生 D15 零空间积分闭环

## 0. 本轮结论

本轮执行的是用户上一轮要求的正确路线，而不是载荷步进：

```text
NC二维材料面 ┐
             ├→ 同一种有限解析材料接口
UHPC二维材料面┘
             ↓
Nguyen二阶完整半波应变场
             ↓
原生D15精确矩
             ↓
P(δ,A), R_A(δ,A), L(δ,A)
```

没有执行：

- 给定 `δ` 后 Newton 求 `A`；
- 载荷步进；
- 路径峰值扫描；
- 空间 Gauss/Simpson/自适应积分；
- 材料点历史状态机。

本轮正式门禁：

```text
PASS_G17_CONSERVATIVE_SURFACE_AND_NATIVE_D15_COMPILATION
```

---

## 1. 统一材料语法

普通混凝土和 UHPC 现在使用完全相同的生产数学接口：

\[
\boxed{
\frac{\boldsymbol\sigma}{f_c}
=
a(I_1,I_2)\mathbf I
+
b(I_1,I_2)\mathbf E
}
\]

其中：

\[
I_1=\varepsilon_1+\varepsilon_2,
\qquad
I_2=\varepsilon_1\varepsilon_2.
\]

`a`、`b` 都使用同一个 **total-degree 16** 的二维 Chebyshev/多项式面。
每种材料共 306 个标量系数。

所以区别仅是：

```text
NC   -> 一组 a,b 系数
UHPC -> 另一组 a,b 系数
```

结构积分器完全不知道当前调用的是哪一种混凝土。

---

## 2. 为什么这次不是原来的 degree-70 问题

本轮没有分别建立：

```text
U(x) + xyD(x,y)
```

也没有先拟一维轴线、再补二维象限。

而是直接对二维 current material response 建立一个结构化的全域面。

同时用户已经允许类似规范 `N-M` 曲线的保守简化，所以本轮建立的是一个明确的 **conservative lower-bound branch**，而不是宣称完全恢复所有路径历史。

### NC 保守目标

- Madrid 型单轴压缩骨架；
- 不采用 CC 双压增强；
- 普通混凝土拉力取零；
- TC 只保留 smooth excess-strain 压缩软化。

### UHPC 保守目标

- 项目 UHPC 单轴压缩骨架；
- Hiew 拉伸骨架；
- 不采用 CC 双压增强；
- TC 压缩采用 excess-strain / Diab 型软化；
- 拉伸交互采用无历史、平滑、保守 current interaction。

这正是二维版本的“规范分段/包络简化”。

---

## 3. degree 16 的表示误差

### 普通混凝土

相对于上述保守 NC 目标面：

\[
e_{max}=0.04169f_c,
\]

\[
e_{RMS}=0.01019f_c,
\]

\[
e_{95\%}=0.02013f_c.
\]

对 Swartz 普通混凝土约 20 MPa 量级，
最大表示误差约为 0.8 MPa 量级，RMS 约 0.2 MPa。

### UHPC

固定：

\[
f_c=141.1\text{ MPa}.
\]

degree-16 面相对于 UHPC 保守目标：

\[
e_{max}=0.04802f_c
=6.776\text{ MPa},
\]

\[
e_{RMS}
=1.173\text{ MPa},
\]

95%点绝对误差不超过约：

\[
2.680\text{ MPa}.
\]

因此这里已经不存在“70阶以后仍连目标曲面都拟不准”的问题：
**16阶、306个标量系数即可把我们主动选定的保守二维目标面压到约5%最大误差、约1% RMS。**

---

## 4. 必须明确的一条边界

UHPC 保守目标没有采用 CC 双轴压缩增强。

因此它与 Liu 等部分 CC 原始试验点之间可能存在很大差距；
当前文件 `04_UHPC_source_vs_conservative_target.csv` 中最大差值约：

\[
106.7\text{ MPa}.
\]

这不是 degree-16 表示失败，而是**有意采取的保守物理简化**。

所以今后必须区分：

\[
\boxed{
\text{representation error}
\neq
\text{conservative-model bias}
}
\]

前者现在已经很小；后者是用户明确允许的“类似规范 N-M 折线”的保守模型选择。

若以后认为这个保守程度过大，只需要修改目标面中的 CC 增强项，
不需要更换 D15、求根器或重新引入状态机。

---

## 5. 原生 D15 通用编译器已经实际完成

本轮新写了：

`g17_generic_invariant_d15.cpp`

它不是只会处理某一个 U(x)。

它直接读取任意：

\[
a(I_1,I_2),
\qquad
b(I_1,I_2)
\]

的有限多项式系数。

对每个不变量单项：

\[
I_1^iI_2^j
\]

直接与 D15 标量矩收缩：

\[
J_{pq}
=
\int_0^\pi\sin^pX\cos^qX\,dX,
\qquad
Z_h=\int_{-1}^1\zeta^h d\zeta.
\]

它不会先生成一个巨大的完整应力空间场。

### 实测

|   D |   contract_time |   substitute_time |    L_time |   total_time |   P3 |   R3 |   P |   R |    L |   degP |   degR |   degL |   maxField |   a0 | material   |   conversion_max_abs_error |   wall_time_s | formal_spatial_numerical_quadrature   |
|----:|----------------:|------------------:|----------:|-------------:|-----:|-----:|----:|----:|-----:|-------:|-------:|-------:|-----------:|-----:|:-----------|---------------------------:|--------------:|:--------------------------------------|
|  16 |        0.312845 |         0.0213648 | 0.0115426 |     0.345752 | 2835 | 5670 | 756 | 774 | 2353 |     50 |     51 |     91 |      30858 | 0.01 | NC         |                3.47603e-06 |      0.355887 | NONE                                  |
|  16 |        0.347246 |         0.0216599 | 0.0111901 |     0.380096 | 2835 | 5670 | 756 | 774 | 2233 |     50 |     51 |     88 |      30858 | 0.01 | UHPC       |                9.77023e-07 |      0.390983 | NONE                                  |

因此：

- NC degree-16 从材料面到 `P,R_A,L`：约 **0.346 s**；
- UHPC：约 **0.380 s**。

这已经不是“理论上应该能编译”，而是实际执行完成。

---

## 6. 正式生成的代数对象

两种材料分别已经得到：

### NC

- `NC_G17_D15_P_delta_A_S.csv`
- `NC_G17_D15_R_A_delta_A_S.csv`
- `NC_G17_D15_P.csv`
- `NC_G17_D15_R_A.csv`
- `NC_G17_D15_L.csv`

### UHPC

- `UHPC_G17_D15_P_delta_A_S.csv`
- `UHPC_G17_D15_R_A_delta_A_S.csv`
- `UHPC_G17_D15_P.csv`
- `UHPC_G17_D15_R_A.csv`
- `UHPC_G17_D15_L.csv`

其中 `(δ,A,S)` 文件是在：

\[
S=A_0A+\frac12A^2
\]

代回之前保存的压缩代数形式。

这意味着实际板的不同初始缺陷 `A0` 可以直接代换，
**不需要重新做空间材料积分。**

当前同时输出的 `P,R_A,L` 使用 `a0=0.01`，
只是为了与 G15 原生编译器的规范化回归保持同口径；
正式板计算应由各板实际 `A0` 代换 raw `(δ,A,S)` 对象。

---

## 7. 编译器独立交叉核验

为了确认新 C++ 通用编译器没有“算得快但公式变了”，
本轮把两个材料面都截断到 degree 4，并与旧 Python D15 参考后端逐系数比较。

| material   | object   |   coeff_union |   max_abs_difference |   max_relative_scaled_difference |
|:-----------|:---------|--------------:|---------------------:|---------------------------------:|
| NC         | P        |            72 |          3.97904e-13 |                      1.94844e-13 |
| NC         | R_A      |            78 |          3.79807e-12 |                      2.89363e-12 |
| NC         | L        |           228 |          1.60617e-08 |                      1.18332e-09 |
| UHPC       | P        |            72 |          6.86118e-14 |                      4.15088e-14 |
| UHPC       | R_A      |            78 |          3.7903e-13  |                      2.61205e-13 |
| UHPC       | L        |           228 |          4.43606e-10 |                      1.38542e-11 |

最大 scaled relative coefficient difference：

\[
1.183e-09.
\]

因此：

```text
GENERIC NATIVE D15 vs PYTHON D15 = PASS
```

---

## 8. 当前理论状态

这次正式可以锁定：

```text
U+xyD mandatory material grammar       RETIRED

COMMON 2D MATERIAL ARCHITECTURE        PASS
NC CONSERVATIVE SURFACE                PASS
UHPC CONSERVATIVE SURFACE              PASS

PHYSICAL UNKNOWN DIMENSION             (δ,A)
RUNTIME TT/TC/CC SWITCH                NONE
RUNTIME MATERIAL ITERATION             NONE
LOAD STEPPING                           NONE
SPATIAL NUMERICAL QUADRATURE            NONE

NATIVE D15 P(δ,A,S)                    GENERATED
NATIVE D15 R_A(δ,A,S)                  GENERATED
P(δ,A), R_A(δ,A), L(δ,A)              GENERATED
LOW-DEGREE INDEPENDENT CROSSCHECK      PASS
```

所以这一轮已经完成了用户上一轮真正要求的关键事情：

\[
\boxed{
\text{普通混凝土和 UHPC 已经第一次真正进入同一套}
\;
\text{非迭代二维材料面 + D15 精确多重积分机器。}
}
\]

下一阶段不再需要重新讨论“二维曲面能不能表征”，
而只需把具体板的几何尺度、钢筋项和实际 `A0`
代入 raw 代数对象，并对：

\[
R_A=0,\qquad L=0
\]

执行有界全实根隔离。
这一步仍然不是加载路径迭代。

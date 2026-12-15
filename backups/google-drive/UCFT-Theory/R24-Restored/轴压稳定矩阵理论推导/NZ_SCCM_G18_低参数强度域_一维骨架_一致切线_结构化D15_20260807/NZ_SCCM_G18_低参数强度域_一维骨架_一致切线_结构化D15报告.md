# NZ-SCCM G18：低参数双轴强度域 + 一维骨架 + 一致切线 + 结构化 D15 材料架构

## 0. 本轮结论

本轮把上一轮的关键修正真正落地：

- 双轴强度域本身并不需要 300 多个系数；
- 普通混凝土与 UHPC 都可以用低参数 CC / TC / TT 强度边界描述；
- 强度域只回答“峰值/破坏边界在哪里”；
- 域内 current stress 由一维骨架和低阶双轴交互项生成；
- 切线严格从同一应力映射求导，不单独拟合。

推荐生产架构为：

\[
\mathbf E_u=
\frac{(1-\nu)\mathbf E+\nu\,\mathrm{tr}(\mathbf E)\mathbf I}
{1-\nu^2},
\]

\[
\boxed{
\boldsymbol\sigma
=
U(\mathbf E_u)
+
J_2\left[
A(J_1,J_2)\mathbf I+
B(J_1,J_2)\mathbf E_u
\right]
}
\]

其中：

\[
J_1=\mathrm{tr}\mathbf E_u,\qquad
J_2=\det\mathbf E_u.
\]

原 G17 的 306 系数因此降级为“全域二维自由编译器的上限/回退证明”，不再解释成双轴强度域本身需要 306 个参数。

## 1. 普通混凝土 CC 强度域

Nguyen Appendix-B 的 CC 峰值包络可写成：

\[
c_2^{src}(r)=\frac{1+3.65r}{(1+r)^2},\qquad
c_1^{src}=r c_2^{src}.
\]

本轮寻找最大 \(\alpha_c\)，使：

\[
c_1^2+c_2^2-\alpha_c c_1c_2=1
\]

在整个 \(r\in[0,1]\) 内都位于 Nguyen 源包络以内。

得到：

\[
\alpha_{c,NC}=1.184315862305,
\]

控制比约：

\[
r=0.687786.
\]

密集扫描的最小源减模型余量为：

\[
2.220e-16\ge 0.
\]

因此这是一个全 CC 区域的保守下包络，而不是几个离散点的拟合。

## 2. 普通混凝土 TC 强度域

定义：

\[
\tau=\sigma_t/f_t,\qquad c=\sigma_c/f_c.
\]

采用：

\[
\boxed{c+\tau^3=1}.
\]

对 Nguyen Appendix-B TC 峰值公式作密集扫描，最小：

\[
c_{src}-c_{model}=1.280e-05\ge0.
\]

因此该三次式在本轮扫描域中构成保守下界。

## 3. TT 强度域

采用：

\[
\boxed{
(t_1/f_t)^8+(t_2/f_t)^8=1
}.
\]

等双拉方向每个分量为：

\[
2^{-1/8}f_t\approx0.917f_t.
\]

它是一个简单、光滑且保守的边界表达，而不是要求整个材料本构都变成 8 阶全域自由函数。

## 4. UHPC：CC 增强恢复

项目固定：

\[
f_c=141.1\ \mathrm{MPa}.
\]

用已整理的 Liu CC 峰值点要求所有源点位于保守椭圆边界外侧，得到：

\[
\alpha_{c,UHPC}=1.158320006733.
\]

所以 UHPC CC 增强在新架构中不再删除。

TC 继续用：

\[
c+\tau^3=1,
\]

TT 用 8 次超椭圆。当前已整理的 Liu CC、TT、比例 TC 峰值点逐点门禁均通过。

这只证明强度边界的保守性，不等价于已经唯一确定 UHPC 域内所有 current stress-strain response。

## 5. 域内一维骨架

采用：

\[
\boxed{
B(x;\kappa)=
\frac{\kappa x}{1+(\kappa-2)x+x^2}
}
\]

其中：

\[
x=|\varepsilon_u|/\varepsilon_p,\qquad
\kappa=E_0\varepsilon_p/f_p.
\]

它自动满足：

\[
B(0)=0,\quad B'(0)=\kappa,\quad B(1)=1,\quad B'(1)=0.
\]

直接求导：

\[
\boxed{
B'(x)=
\frac{\kappa(1-x^2)}
{[1+(\kappa-2)x+x^2]^2}
}.
\]

数值差分只作为审计，最大 scaled difference 为：

\[
2.153e-09.
\]

因此切线不需要“画在强度包络图上”；它来自域内应力函数的解析导数。

## 6. 二维交互为什么不需要 300 多个系数

新结构中的：

\[
J_2[A\mathbf I+B\mathbf E_u]
\]

在 \(J_2=0\) 时自动消失，因此不会破坏单轴骨架。

普通混凝土材料锚点审计得到：

- q=4：18 个二维交互系数；
- q=6：32 个二维交互系数。

q=4 的 stress-anchor 误差为：

- RMS = 0.01459 \(f_c\)
- P95 = 0.03959 \(f_c\)
- Max = 0.05153 \(f_c\)

q=6 的 RMS 为：

- 0.01020 \(f_c\)

这说明二维“交互”本身是低阶的；高阶复杂度主要来自一维拉压骨架中不同的应变尺度、峰值与峰后形状。

## 7. 一致切线不独立拟合

对：

\[
\boldsymbol\sigma_{int}
=
J_2(A\mathbf I+B\mathbf E_u)
\]

有：

\[
dJ_1=\mathbf I:d\mathbf E_u,\qquad
dJ_2=\operatorname{cof}\mathbf E_u:d\mathbf E_u.
\]

令：

\[
\mathbf Q=A\mathbf I+B\mathbf E_u,
\]

则：

\[
\begin{aligned}
d\boldsymbol\sigma_{int}
={}&dJ_2\,\mathbf Q\\
&+J_2[
(A_1dJ_1+A_2dJ_2)\mathbf I
+(B_1dJ_1+B_2dJ_2)\mathbf E_u
+B\,d\mathbf E_u].
\end{aligned}
\]

所以整个切线只来自：

\[
U',\ A_1,A_2,\ B_1,B_2.
\]

q=4 普通混凝土结构化映射在 300 个随机双压点上的解析切线 vs 中心差分审计最大 scaled difference：

\[
5.267e-07.
\]

中心差分没有进入生产定义，只是独立核验解析导数。

## 8. 系数数目重新解释

| 架构 | 一维骨架 | 二维交互 | 总系数 |
|---|---:|---:|---:|
| G17 全二维 degree-16 | 0 | 306 | 306 |
| U54 + q4 | 55 | 18 | 73 |
| U54 + q6 | 55 | 32 | 87 |
| U70 + q4 | 71 | 18 | 89 |
| U70 + q6 | 71 | 32 | 103 |

这些是架构计数，不是最终生产系数冻结。

但已经足以证明：

\[
\boxed{
306\text{ 个系数不是双轴强度域本身的需要。}
}
\]

即使保留 70 阶一维骨架，真正二维交互仍只有 18–32 个系数。

## 9. D15 相容性

\(\mathbf E_u\) 是 \(\mathbf E\) 的固定线性变换；当 \(U,A,B\) 冻结为有限解析/多项式表示后：

\[
\boldsymbol\sigma
=
U(\mathbf E_u)+J_2(A\mathbf I+B\mathbf E_u)
\]

仍是有限应变不变量多项式。

因此可继续使用 G15 的 Cayley-Hamilton 高阶递推和 G17 的 invariant D15 编译器，保持：

```text
SPATIAL_NUMERICAL_QUADRATURE = NONE
MATERIAL_POINT_NEWTON        = NONE
LOAD_PATH_ITERATION          = NONE
PHYSICAL_UNKNOWN_DIMENSION   = 2 = (delta,A)
```

## 10. G18 门禁

```text
LOW_PARAMETER_STRENGTH_ENVELOPE                 PASS
NC_CC_CONSERVATIVE_ENVELOPE                     PASS
NC_TC_CONSERVATIVE_ENVELOPE                     PASS
UHPC_KNOWN_STRENGTH_POINT_CONSERVATIVE_AUDIT    PASS

COMPACT_EXPLICIT_BACKBONE                       PASS
CONSISTENT_TANGENT_FROM_SAME_STRESS_MAP         PASS
NC_BIAXIAL_INTERACTION_LOW_ORDER                 PASS_DIAGNOSTIC_MATERIAL_ONLY
STRUCTURED_D15_ARCHITECTURE                      PASS

NC_PRODUCTION_CURRENT_MAP_COEFFICIENT_FREEZE
= PENDING_FULL_DOMAIN_STRESS_AND_TANGENT_CERTIFICATE

UHPC_PRODUCTION_CURRENT_MAP_COEFFICIENT_FREEZE
= HOLD_SOURCE_REGULARIZATION

SWARTZ24_FORMAL_RECALC
= HOLD_UNTIL_NC_PRODUCTION_FREEZE
```

最后两项 HOLD 不意味着强度域、切线或 D15 有数学障碍。剩下的是把一维骨架和 18–32 项双轴修正放到结构可达材料域中，完成最终 stress+tangent 资格证书。

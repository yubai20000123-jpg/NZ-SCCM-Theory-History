# D15R v0.5.5：稳定正交材料基与精确向量算子编译执行报告

## 1. 本轮目标

本轮执行上一阶段确定的唯一任务：

\[
\boxed{
\text{保留D15精确矩引擎，重新建立数值稳定的缩放正交材料基，}
\text{并让矩阵编译器直接保持基结构。}
}
\]

没有计算Swartz 24板，没有加入云露模块，没有修改D19R普通混凝土或UHPC冻结材料源码，也没有使用板承载力识别材料系数。

## 2. 消除原始高阶单项式转换

v0.5.4将24/14阶正交候选展开为 \(I_1^pI_2^q\) 原始单项式后，出现 \(10^{10}\sim10^{11}\) 量级系数和灾难性消减。

v0.5.5取消该转换。正式材料表示始终保留为：

\[
f(e)=\sum_{n=0}^{24}c_nT_n(\hat e),
\]

以及

\[
a(I_1,I_2),\ b(I_1,I_2)
=\sum_{p,q}c_{pq}T_p(\xi)\eta^q.
\]

实际系数量级为：

| 材料 | 最大单轴Chebyshev系数 | 最大多轴正交系数 |
|---|---:|---:|
| 普通混凝土 | 0.5990 | 17.1534 |
| UHPC | 0.5579 | 2.8003 |

因此，原始单项式病态问题已被结构性消除，而不是通过更高精度浮点数掩盖。

## 3. 应力和切线共同识别

普通混凝土和UHPC统一采用：

- 单轴阶次24；
- 多轴阶次14；
- 单轴切线权重0.30；
- 多轴切线权重0.50；
- 相同认证域；
- 相同状态均衡权重；
- 相同锚点和误差定义。

所有系数仅由冻结材料点的应力和切线确定。

### 3.1 普通混凝土

\[
\text{应力RMS}=9.83\%,
\qquad
\text{应力最大误差}=38.65\%,
\]

\[
\text{切线RMS}=18.97\%,
\qquad
\text{切线最大误差}=130.29\%.
\]

单轴导数符号与冻结源显著不一致的点为：

\[
771/4945.
\]

普通混凝土应力、切线和形状门禁均失败。

### 3.2 UHPC

\[
\text{应力RMS}=2.91\%,
\qquad
\text{应力最大误差}=12.13\%,
\]

\[
\text{切线RMS}=5.61\%,
\qquad
\text{切线最大误差}=44.28\%.
\]

单轴导数符号不一致点为：

\[
44/4932.
\]

按本轮阈值，UHPC应力和切线均通过；但共同材料体系不能只冻结UHPC。

## 4. 硬形状约束审计

本轮没有凭印象规定UHPC拉伸峰值位置，而是直接从各自冻结源曲线的切线过零点确定形状区间：

- 普通混凝土拉向转折：\(e=0.0583333\)；
- UHPC拉向转折：\(e=0.3053411\)。

随后在同一24阶Chebyshev语法下施加压缩峰前、峰后及拉伸转折前后的导数符号约束。

结果：

| 材料 | 应力RMS | 应力最大误差 | 切线RMS | 切线最大误差 |
|---|---:|---:|---:|---:|
| 普通混凝土 | 42.34% | 255.15% | 56.31% | 296.85% |
| UHPC | 1.94% | 11.32% | 6.31% | 24.95% |

这表明同一光滑全域多项式能够较好描述当前UHPC冻结曲线，但无法同时再现普通混凝土的尖锐分段折点、应力和切线。继续单纯增加全域阶次不构成可靠修复。

## 5. 精确向量算子矩阵编译器

历史D15以能量势为入口，不能直接证明一般非对称向量材料算子的残量编译正确。本轮新增直接向量算子编译器：

\[
\boldsymbol\sigma=a(I_1,I_2)\mathbf I+b(I_1,I_2)\mathbf E.
\]

程序直接形成

\[
R_i=\int_V\boldsymbol\sigma:\boldsymbol\varepsilon_{,q_i}\,dV,
\]

再对所得有限广义多项式解析求导形成Jacobian。空间变量只通过精确三角矩和厚度矩消去。

对D15已有12个势函数基，分别比较：

1. 直接向量算子残量；
2. 精确能量矩对 \(r,q\) 求导。

结果：

```text
12个基
24个残量方向比较
全部符号恒等通过
```

因此：

\[
\boxed{
\text{D15精确矩引擎已经扩展为可审计的向量算子编译器。}
}
\]

## 6. 高阶精确编译的项数增长门禁

对谱应力基 \(\mathbf E^n\) 的未积分张量分量项数为：

| \(n\) | 总分量项数 |
|---:|---:|
| 1 | 13 |
| 2 | 60 |
| 3 | 196 |
| 4 | 508 |
| 5 | 1125 |

D15历史六阶能量体系对应最高五阶应力算子，当前编译可以完成并通过符号校核。但把24阶单轴候选直接全量编译，会产生远超历史D15规模的符号项增长。

因此本轮没有把“材料点上较准确的24/14阶候选”强行接入整板矩阵。该门禁标记为：

```text
FULL_24_14_EXACT_MATRIX_COMPILE = NOT_AUTHORIZED_TERM_GROWTH_GATE
```

这不是恢复数值积分，而是明确指出：正式材料基还必须在较低有限阶内获得足够精度，否则无法满足后续云露模块的计算规模要求。

## 7. 当前裁决

```text
D19R_FROZEN_SOURCE_IDENTITY             = PASS
NEW_MATERIAL_MECHANISM                   = NONE
COMMON_ORTHOGONAL_GRAMMAR                = PASS
RAW_MONOMIAL_CONVERSION                  = PROHIBITED_NOT_USED
RUNTIME_SPATIAL_NUMERICAL_INTEGRATION    = ZERO_BY_CONSTRUCTION
OFFLINE_SPATIAL_NUMERICAL_INTEGRATION    = ZERO
EXACT_VECTOR_OPERATOR_COMPILER           = PASS
EXACT_OPERATOR_VS_D15_ENERGY_DERIVATIVE  = PASS_12_OF_12

NSC_STRESS_GATE                          = FAIL
NSC_TANGENT_GATE                         = FAIL
UHPC_STRESS_GATE                         = PASS
UHPC_TANGENT_GATE                        = PASS
HARD_SOURCE_SHAPE_COMMON_RELEASE         = FAIL_NSC_KINK_INCOMPATIBILITY
FULL_24_14_EXACT_MATRIX_COMPILE          = NOT_AUTHORIZED_TERM_GROWTH_GATE

COMMON_MATERIAL_RELEASE                  = FAIL
SWARTZ24                                 = NOT_AUTHORIZED
YUNLU_COUPLING                           = NOT_STARTED
```

## 8. 本轮真正得到的结论

1. D15精确矩引擎可以直接使用，并已扩展到一般向量材料算子；
2. 保持缩放正交基，确实消除了原始高阶单项式的数值病态；
3. UHPC在当前共同语法下已经达到材料级应力和切线门禁；
4. 普通混凝土没有通过，且硬形状约束反而证明其尖锐分段关系与单一光滑全域多项式不兼容；
5. 不能为了普通混凝土临时增加UHPC没有的机制，也不能直接用24阶高阶项堆入矩阵；
6. 下一步应重新检查普通混凝土冻结源中哪些分段折点必须保留、哪些只是D19R临时路径表达，再建立双方同等级的低阶解析分区语法。该裁决必须先完成，不能立即计算24板。

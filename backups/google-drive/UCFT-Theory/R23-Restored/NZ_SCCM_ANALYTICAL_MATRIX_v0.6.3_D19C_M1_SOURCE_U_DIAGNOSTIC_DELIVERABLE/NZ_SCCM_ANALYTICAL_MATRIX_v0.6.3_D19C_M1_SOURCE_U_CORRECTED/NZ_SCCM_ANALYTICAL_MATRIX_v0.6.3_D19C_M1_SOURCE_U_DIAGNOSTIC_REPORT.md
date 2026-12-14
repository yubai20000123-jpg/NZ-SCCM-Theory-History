# NZ-SCCM ANALYTICAL MATRIX v0.6.3 D19C-m1 执行报告

## 1. 本轮任务

本轮直接执行固定 `m=1` 后的下一步诊断与修复，不恢复多模态包络，不按试验结果选模态，不逐板调参，也不使用试验承载力反标定材料参数。

本轮连续完成了四项实质修改：

1. 纠正Swartz表5.1名义总配筋率的方向—层映射；
2. 将D19R普通混凝土未损伤U状态由“两个主方向独立单轴曲线”修正为Nguyen来源等效单轴应变模型；
3. 建立完美平直路径的严格闭式几何稳定矩阵，取消Pcr对二维Chebyshev边界导数的依赖；
4. 对缺陷板路径采用伪弧长延续，跨越以轴向应变为控制量时无法通过的折点。

## 2. 已确认并修正的输入错误

Nguyen表5.1中的 `p` 是两个正交方向合计的 nominal total steel ratio。v0.6.1仍把完整 `p` 分别赋给两个方向，等价于把总钢筋量加倍。本轮统一改为：

```text
rho_direction_layer = p / (2*n_layers)
```

该修正适用于全部24块板，没有逐板例外。

## 3. 普通混凝土U状态修正

原D19R虽然把未开裂点标记为U，但实际应力仍按两个主方向独立曲线计算；在平直轴压路径 `eps_x=0, eps_y=-delta` 下，横向应力为零且横向切线长期保持 `E0`，不符合Nguyen第3章来源模型。

本轮恢复：

- 双轴峰值包络；
- 当前割线模量迭代；
- Darwin–Pecknold膨胀系数；
- 等效单轴应变；
- Saenz应力—应变关系；
- 完整二维一致切线。

材料自动微分测试仍为12组PASS，完整半波Jacobian测试为2组PASS。

## 4. 完美平直路径的精确闭式矩阵

平直状态下材料应力与切线在板面和厚度内均匀，因此不再从二维Chebyshev系数面在 `A=0` 处求导。采用正弦半波的精确面积矩与厚度矩直接形成：

- 材料弯曲刚度；
- 当前应力几何刚度；
- 两方向钢筋弯曲与几何刚度；
- 平直轴力。

24块板的闭式 `K_AA` 与18×18×14直接Gauss有限差分审计在临界点处：

- 最大轴力相对差：约 `2×10^-16`；
- 最大 `K_AA` 绝对差：约 `3.1×10^-8 N/mm`。

因此Pcr根缺失问题已经排除为Chebyshev边界求导误差。

## 5. Pcr统一结果

24/24块板均获得 `m=1` 平直路径首个 `K_AA=0` 根。

- 平均计算/试验比：1.192204
- MAPE：22.0784%
- RMSE：134.153 kN
- ±10%以内：7/24
- ±15%以内：10/24
- 最小计算/试验比：0.842480
- 最大计算/试验比：1.623833

分组表现：

- Case 1–8（b/t≈48）：平均比1.2435，MAPE 24.35%；
- Case 9–16（b/t≈38）：平均比1.3315，MAPE 33.15%；
- Case 17–24（b/t≈63）：平均比1.0016，MAPE 8.73%。

因此Pcr目前具有24/24可计算性，但总体精度门禁FAIL，偏高主要集中在前16块中厚板。

## 6. 缺陷板伪弧长路径

轴向应变控制在部分板中遇到 `delta-A` 路径折点，表现为相邻步幅值根从约6 mm跳至约30 mm。该现象不是“无根”，而是简单位移控制不能跨越折点。

本轮增加二维缩放伪弧长延续：

```text
R_A(delta,A)=0
预测：沿 grad(R_A) 的正交方向
校正：R_A=0 + 弧长正交约束
```

由此24/24块板均获得表观峰值及至少一个下降段点。

## 7. 非线性闭式系数面的独立审计

伪弧长求得的24个表观峰值随后全部用18×18×14直接Gauss残量重新求相邻平衡根。采用以下局部一致性门禁：

```text
|A_direct-A_closed| <= 1.0 mm
且
|P_direct-P_closed|/|P_direct| <= 2%
```

结果：

- 通过：19/24；
- 失败：5/24；
- 失败板：[3, 4, 7, 8, 22]；
- 最大幅值修正：26.860 mm；
- 95分位幅值修正：22.705 mm；
- 最大荷载相对差：21.67%；
- 95分位荷载相对差：15.82%。

Case 3、4、7、8、22的闭式系数面产生了与直接材料积分不同拓扑的平衡根。因此，虽然机器汇总中可以计算24个表观Pu，其总体统计不得作为正式理论精度结论。

表观统计仅保留为诊断：

- 平均计算/试验比：1.184098
- MAPE：19.4819%
- RMSE：122.857 kN

## 8. 当前门禁

```text
FIXED_M1_REPRESENTATIVE_HALFWAVE       PASS
NO_MODAL_ENVELOPE                      PASS
STEEL_RATIO_P_OVER_2N                  PASS
NGUYEN_SOURCE_EQUIVALENT_U             PASS
MATERIAL_TANGENT                       PASS
FULL_MATRIX_JACOBIAN                   PASS
FLAT_EXACT_ZERO_SPATIAL_QUADRATURE     PASS
PCR_ROOT_AVAILABILITY                  PASS_24_OF_24
PCR_POPULATION_ACCURACY                FAIL
IMPERFECT_PSEUDO_ARCLENGTH             PASS_24_OF_24_APPARENT
NONLINEAR_CHEBYSHEV_TOPOLOGY           FAIL_5_OF_24
PUIMP_FORMAL_RESULT                    NOT_AUTHORIZED
PERFECT_PU0                            INCOMPLETE_17_OF_24
STRICT_SYMBOLIC_NONLINEAR_IDENTITY     NOT_ACHIEVED
FINAL_PRODUCTION_RELEASE               NOT_AUTHORIZED
```

## 9. 当前唯一下一目标

当前不能继续把二维分段Chebyshev系数面称为最终非线性解析矩。下一实现目标已经收敛为：

```text
直接把D19精确状态前沿、拓扑事件和状态矩形状导数
接入非线性R_A、Q_delta与Jacobian，
替换会产生伪平衡根的二维Chebyshev状态切换面。
```

不再进行更高m搜索，不恢复D20，不重新开展材性综述，也不逐板调整参数。

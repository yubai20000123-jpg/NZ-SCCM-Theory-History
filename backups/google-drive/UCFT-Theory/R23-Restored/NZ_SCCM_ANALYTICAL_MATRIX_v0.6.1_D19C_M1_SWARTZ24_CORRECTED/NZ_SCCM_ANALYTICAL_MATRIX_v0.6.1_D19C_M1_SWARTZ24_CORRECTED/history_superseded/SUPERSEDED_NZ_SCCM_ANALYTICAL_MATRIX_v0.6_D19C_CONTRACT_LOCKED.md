# NZ-SCCM v0.6 D19C 计算合同

- 母体系：D19/D19R，不以D20为理论母体。
- 运行路径：单调轴压、四边简支、一个完整半波、同形缺陷。
- 材料：D19R路径闭合普通混凝土/UHPC。
- 生产凝结：离线分段Chebyshev；运行时零空间求积。
- 身份限制：不是严格符号恒等闭式矩阵。
- Swartz输入：来源24板；ft=0.10fc_analysis和b/400同形缺陷均为PROJECT_LOCKED_INPUT。
- 统一候选：m=1—5；无逐板调参；全部候选完成后才比较试验。
- 荷载身份严格分开：Pcr_exp、Pf_exp、Pcr_Nguyen_FE、Pcr_NZ、Pu0_NZ、Puimp_NZ。
- 当前批次：执行完成，但最终生产理论门禁未通过。

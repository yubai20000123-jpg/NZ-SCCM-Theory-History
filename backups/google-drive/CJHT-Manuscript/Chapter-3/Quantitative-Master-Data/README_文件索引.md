# 第三章定量研究计算包

以 `normalized_box.py` 原始内核直接计算，不修改材料参数、稳定分支和环板计重。数据为**2026年11月12日**执行结果。

- **可快速阅读**：`第三章定量结果分析报告.md`
- **可筛选摘要表**：`第三章_定量研究计算摘要.xlsx`
- **全量母表**：`data/3p2_UC180_完整效率母表.csv.gz`、`data/3p2_C60_完整效率母表.csv.gz`、`data/3p3_UC180_完整箱柱所有配置母表.csv.gz`。其余CSV为几何点摘要和代表点。`.csv.gz` 需解压后用Excel或Python打开。
- **可复算程序**：`source/normalized_box.py` + `source/build_chapter3_evidence.py`；Excel构建另需 `artifact_tool`。
- **校验清单**：`data/计算清单与数据校验.json`，包含SHA-256和参数范围。

**仅 Excel 摘要并非所有底层点**。完整网格共762023组，并在另外42个代表几何点进行高精度含钢率搜索。所有绝对荷载与自重必须结合实际箱宽B换算；当前程序保存的`norm`变量不能直接读作绝对kN值。

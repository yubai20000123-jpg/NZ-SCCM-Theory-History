# NZ-SCCM G15 package

本包完成此前因聊天中断而未交付的 G15：**native compressed D15 compiler**。

核心状态：

```text
PASS_COMPRESSED_D15_COMPILER
PRODUCTION_MATERIAL_COEFFICIENTS = NOT_FROZEN
Pcr_Pu = NOT_COMPUTED
```

主要入口：

- `NZ_SCCM_G15_原生压缩D15编译器_恢复完成报告.md`
- `g15_native_compressed_d15.cpp`
- `g15_reference_crosscheck.py`
- `g15_structured_U_crosscheck.py`
- `g15_D4_invariantization.py`
- `G15_native_compressed_benchmark.csv`
- `G15_low_order_crosscheck_summary.csv`
- `G15_structured_U_crosscheck_summary.csv`
- `G15_native_vs_python_crosscheck.csv`
- `G15_G14_structural_regression.csv`
- `G15_verification.json`
- degree-54 `P / R_A / L` coefficient files

本包不包含新的板承载力结果，也不把诊断材料系数定义为 production UHPC。

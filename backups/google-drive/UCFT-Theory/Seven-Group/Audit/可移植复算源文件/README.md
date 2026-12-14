# 复算说明

环境 Python 3.10+，需要 numpy pandas matplotlib scipy。

依次运行：

```bash
python overlap_exact_audit.py
python make_figures_report.py
```

输入为先前已保存的 `chord` 模型 486 个平衡点；本包不会调用求根器或 FEM。虽然依赖文件中保留有原始求根函数以供审查，本轮两个脚本并未调用它们。

复算会在此目录输出 3486 条七组两状态对照（498 对）和 498 条合计，包括六件×80 组相邻比较及六件×3 对峰位/峰后阶段比较。每个端点区间只用低阶代数式积分；正式步骤没有数值微分。

图表文件由作图脚本生成。

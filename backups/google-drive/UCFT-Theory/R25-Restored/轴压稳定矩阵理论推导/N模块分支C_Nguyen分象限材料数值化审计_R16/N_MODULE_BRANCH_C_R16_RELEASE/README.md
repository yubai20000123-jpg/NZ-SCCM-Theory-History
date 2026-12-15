# N_MODULE_BRANCH_C_R16

本包仅包含N模块Nguyen完整分支C的R16材料点局部数值化与审计。

- Y模块：关闭；
- 分支P/A：仅退化校核；
- Swartz结构板计算：未启动；
- 单板预跑：未包含；
- 本阶段门禁：分象限局部方程求解PASS；转换面闭合OPEN；材料局部门禁未完全闭合；全局真实材料嵌套未执行。

主报告：`N模块分支C_Nguyen分象限材料局部数值化审计_R16.md`

复现：

```bash
python -m pytest -q
python -m compileall -q n_branch_c tests audit/run_r16_material_audit.py
python audit/run_r16_material_audit.py
```

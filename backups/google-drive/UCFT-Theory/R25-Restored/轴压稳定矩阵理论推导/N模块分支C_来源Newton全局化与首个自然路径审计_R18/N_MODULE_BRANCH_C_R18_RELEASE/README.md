# N_MODULE_BRANCH_C_R18

R18仅对Nguyen完整分支C的来源Newton进行数值全局化，并完成首条从零状态自然发生的全局U→TT路径审计。

- 材料模型、状态判据、来源切线、单元和残量均未修改；
- `materials.py` 与R17逐字节一致；
- CC来源Newton全局化：PASS；
- 自然全局U→TT：PASS；
- 其余自然全局状态路径及真实材料恒弧长：OPEN；
- Swartz 24块板：未启动，未授权。

主报告：`N模块分支C_来源Newton全局化与首个自然路径审计_R18.md`

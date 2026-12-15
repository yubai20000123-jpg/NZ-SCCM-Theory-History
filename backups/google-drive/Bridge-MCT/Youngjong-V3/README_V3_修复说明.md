# Youngjong 2092 施工阶段 MCT：荷载组修复 V3

## 错误定位

用户导入 ERECTION 文件时报错：
`指定的荷载组名称((null))不存在。 Run Error : command in line 5042`

原始 MCT 第 5042 行属于 `*CONLOAD`，内容为
`134, 0, 0, -68.6661633, 0, 0, 0, CS_LOAD_LC_04`。
原文件的 `*LOAD-GROUP` 区却定义了 `CS_LOAD_LC04`，即漏掉 `LC` 和工况编号间的下划线。

**V3 统一采用数据记录中已有的 `CS_LOAD_LC_XX` 名称。**
因此只修改了12条 `*LOAD-GROUP` 声明及 `*STAGE` 中的 `ALOAD=` 引用，而没有改动任何节点、单元、材料、截面、荷载数值、施工工序或 `*INIFORCE`。

对应文件：
- `Youngjong_2092_CS_ERECTION_LOADGROUP_FIXED_V3.mct`（六阶段）
- `Youngjong_2092_CS_BASELINE_LOADGROUP_FIXED_V3.mct`（两阶段）

## 程序核验结果

- **Youngjong_2092_CS_ERECTION_LOADGROUP_FIXED_V3.mct**：行数 8119，修改行数 13，荷载组声明 13 个，核对荷载记录 1966 条；阶段荷载组引用 3 条；边界组引用 6 条；结构组引用 4 条；所有引用均存在。
- **Youngjong_2092_CS_BASELINE_LOADGROUP_FIXED_V3.mct**：行数 8097，修改行数 13，荷载组声明 13 个，核对荷载记录 1966 条；阶段荷载组引用 3 条；边界组引用 4 条；结构组引用 4 条；所有引用均存在。

核对依据：MIDAS Civil MCT Quick Reference 的 `*LOAD-GROUP`、`*CONLOAD`、`*BEAMLOAD`、`*STAGE`。

## 限制

本次属于文本数据和字段名一致性核验，**尚未经 MIDAS Civil 软件实际导入或计算求解**。由于原 MCB 不含真实施工阶段，阶段顺序与临时支座仍属建模假定；本次没有更改这些假定。若导入后出现下一条错误，请给出新的行号与原始报错。

# Youngjong 施工阶段 MCT V4：材料非线性荷载增加步数错误修复

## 报错

原 V3 导入时：`[错误] 施工阶段 数据内有错误。(项目:材料非线性分析的荷载增加步数)`，`Run Error : command in line 8102-8105`。

## 确认原因

用户提供的 MIDAS Civil 原生导出 `龙滩天湖特大桥试设计20241201.mct` 的 `*STAGE` 指令采用六字段格式：

```text
; NAME=NAME, DURATION, bSAVESTAGE, bSAVESTEP, bINCRESTEP, INCRESTEP
NAME=..., 35, YES, NO, NO, 5
```

而 V3 施工阶段的 `NAME=` 行仅四字段，缺少 `bINCRESTEP`（是否使用材料非线性分析荷载增加步）与 `INCRESTEP`（增加步数），因此本版每条阶段定义后添加 `, NO, 5`。这与原生导出示例一致，`NO` 表示未启用该设置；5 是格式要求下保留的合法步数占位值，不表示已开展材料非线性计算。

## 修复内容

- `ERECTION`（六阶段）：6条 `NAME=` 记录修改；其余全部不变
- `BASELINE`（两阶段）：2条 `NAME=` 记录修改；其余全部不变
- 保留源文件相同的行数和行号、节点、单元、材料、截面、原始索初力、荷载、荷载组、结构组、边界组及各施工阶段激活、钝化顺序
- 编码：ASCII、无BOM、CRLF

## 使用说明

优先尝试 `Youngjong_2092_CS_ERECTION_LOADGROUP_FIXED_V3_STAGE6_V4.mct`。两阶段基线也使用同一六字段语法，便于隔离施工阶段语法与模型逻辑。

**边界：** 此为真实参照 MCT 支持的语法修复及静态检验，尚未通过 MIDAS Civil 运行验证，也不构成非线性平衡或施工路径的力学正确性验证。原始 Youngjong 模型没有实际施工过程信息，本模型施工阶段、时长和临时支承仍属新增假定。

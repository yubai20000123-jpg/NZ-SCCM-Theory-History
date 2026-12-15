# NZ-SCCM v0.3 状态可达图谱

## 来源转换

- U -> TC
- U -> TT
- U -> CC
- TT -> TC（次主应变转压）
- TC -> TT（次主应变转拉）
- TC -> TCX（已开裂点压向越过压缩峰值）
- CC、TCX按Nguyen来源峰后关系保持其历史身份。

## 直接矩阵族中的规则

给定广义状态后，每个面积-厚度点先由Nguyen来源更新产生trial状态；完整组合alpha由所有点的状态序列唯一编码。根函数评价不提交到其他候选根。候选根只有在相同广义状态以trial历史再次评价后状态计数和残量算子保持一致，才满足`PROJECT_DERIVED_ACTIVE_SET_TRANSACTION_CLOSURE`。

TCX不得以无开裂历史的固定常数矩阵替代；状态种子仅用于单状态矩阵审计，生产组合由来源trial状态产生。

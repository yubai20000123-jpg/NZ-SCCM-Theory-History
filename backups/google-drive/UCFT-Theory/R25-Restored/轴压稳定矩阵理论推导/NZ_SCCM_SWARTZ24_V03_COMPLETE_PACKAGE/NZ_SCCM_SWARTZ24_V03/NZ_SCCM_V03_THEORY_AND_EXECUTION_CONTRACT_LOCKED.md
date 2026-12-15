# NZ-SCCM-U v0.3 理论与执行锁定合同

## 1. 身份

- 正式名称：Nguyen-Zhou State-Consistent Competing Critical Matrices — Full Matrix Family and 24-Panel Population Analysis
- 缩写：NZ-SCCM-U v0.3
- 理论身份：`PROJECT_DERIVED_EXTENSION`
- 锁定日期：2026-08-04

## 2. 唯一顺序

来源闭合 -> 材料状态矩阵 -> 厚度状态组合矩阵 -> 板面状态组合矩阵 -> 面内-面外耦合与凝聚矩阵 -> 分岔与极限点矩阵族 -> 状态适用域与历史可达图谱 -> 完整性测试 -> 生产冻结 -> Swartz 24块统一计算 -> 全样本诊断。

在生产冻结前不得计算真实Swartz板；冻结后不得设置代表板预验证或逐板调参。

## 3. 来源边界

- Nguyen第3章及附录B：U、TC、TT、CC、TCX和钢筋双线性材料。
- Nguyen第4章及稳定程序：材料切线、稳定矩阵和临界事件结构。
- Nguyen第6章：初始缺陷、von Karman应变、厚度分层、面内-面外耦合和全虚功。
- 周思铭：Dx、Dy、Dmu、Dxy、H及四边简支Navier模态结构。
- 新增低维投影、状态组合生成、Schur凝聚和直接极限点系统均标记`PROJECT_DERIVED_EXTENSION`。

## 4. 矩阵族

矩阵族是参数化对象，而不是五个常数矩阵：

\[
C_S^T(arepsilon,H) 	o (A_eta,B_eta,D_eta) 	o K_lpha 	o K_{eff,lpha} 	o K_{bif,lpha},J_{lim,lpha}.
\]

必须保留D16、D26；仅在其严格为零时退化为周的正交标量形式。

## 5. 统一模态与缺陷

\[
\Phi_m=\sin(m\pi y/a)\sin(\pi x/b),\quad m\in\{1,2,3\}.
\]

统一缺陷集合：0、(b/400)Phi1、(b/400)Phi2、(b/400)Phi3。b/400为`PROJECT_LOCKED_INPUT`，不是Swartz逐件实测缺陷。

## 6. 批算纪律

24块批算开始后，单板无根、异常根、模态不符或数值失败只登记，不停止全样本；冻结版本内不得修改代码、容差、积分、模态、缺陷或材料参数。比较数据在24块计算冻结后解封。

## 7. 停止点

完成完整矩阵族、测试、生产冻结、24块全根计算、全样本诊断、源码、测试、manifest和SHA-256后停止；不进入钢壳、Y模块、UCFT、经验公式或v0.4修正。

# N–Y系统N模块Nguyen完整分支C数值化执行报告 R08

## 1. 本轮范围

本轮严格执行R07合同的R07-2与R07-3：只把Nguyen第3章及附录B材料关系、以及第6章分层截面积分转化为可运行程序。N–Y系统总身份不变，但Swartz验证阶段Y模块关闭；分支P和A未进入生产路径。

## 2. 已完成的来源闭合

### 2.1 混凝土材料插件

实现了Nguyen来源中的五类状态：

- U：未损伤混凝土；
- TC：拉—压开裂；
- TT：双向拉裂；
- CC：双向压碎；
- TCX：开裂混凝土压碎。

公式链覆盖第3章式(3.17)–(3.80)及附录B `stmoduc`、`stmodtc`、`stmodtt`、`stmodcc` 的可执行分支。内部符号保持附录B的“受压为负”，外部参数以正强度幅值输入。

材料调用采用事务式接口：输入committed state，返回应力、来源切线及trial state；试算不修改已提交状态。该接口只完成原文数值化，不增加新材料理论。

### 2.2 钢筋材料插件

实现第3章式(3.81)–(3.83)双线性钢筋，并按附录B `stab_bar2` 恢复“达到历史最大绝对应变时沿包络加载、低于历史最大值时以初始模量卸载”的程序组织。

### 2.3 分层截面积分

对每一混凝土层中点调用来源材料更新，并以精确层厚矩积分：

\[
\mathbf N=\sum_ioldsymbol\sigma_i\Delta z_i,
\qquad
\mathbf M=\sum_ioldsymbol\sigma_irac{z_{i+1}^2-z_i^2}{2},
\]

\[
\mathbf A=\sum_i\mathbf C_i^t\Delta z_i,
\quad
\mathbf B=\sum_i\mathbf C_i^trac{z_{i+1}^2-z_i^2}{2},
\quad
\mathbf D=\sum_i\mathbf C_i^trac{z_{i+1}^3-z_i^3}{3}.
\]

线弹性对称分层测试严格恢复 \(\mathbf B=0\) 及 \(\mathbf D=\mathbf C h^3/12\)。

## 3. 重要数值化裁决

1. 第3章正文与附录B均属于唯一来源链；材料峰值包络按附录B实际执行分支编码，并在映射表中保留对应正文公式。
2. 附录B `stmoduc` 在进入等效单轴迭代前选定应力象限；程序在一次局部迭代内固定该route，避免数值迭代在象限边界非物理来回切换。
3. 已开裂材料点按照附录B `stab_conc` 的当前主应变象限在 `stmodtt` 与 `stmodtc` 间调度；没有另加循环裂缝模型。
4. R07运动学、Q4面内插值和Hermite16面外插值保持不变；LFEM没有改变自由度或运动学。

## 4. 自动测试

```text
pytest      24 passed
compileall  PASS
```

测试覆盖：零状态、坐标旋转协变性、Saenz峰值、峰值应变、张拉刚化、剪切保持、压碎下降、U/TC/TT/CC/TCX状态、自动状态转移、钢筋包络与来源卸载、trial状态不污染、Q4一致性、Hermite16插值、式(6.5)方向导数及分层A/B/D积分。

## 5. 当前门禁

\[
oxed{	ext{R08-2/R08-3 = PASS}}
\]

但完整分支C求解器尚未完成，因为下列来源环节仍按合同排队：

- R08-4：第6章式(6.27)–(6.36)统一单元/全局残量；
- R08-5：完整Jacobian及方向导数；
- R08-6：Newton、线搜索和Constant Arc-Length；
- R08-7：分支P/A退化与来源算例；
- R08-8：Swartz 24块板临界荷载及最终承载力。

因此：

\[
oxed{	ext{Swartz正式计算仍未授权。}}
\]

下一步唯一任务是把现有运动学、Q4/Hermite16插值和分层材料返回装入Nguyen式(6.27)–(6.36)的统一残量，不得使用分支A方程替代。

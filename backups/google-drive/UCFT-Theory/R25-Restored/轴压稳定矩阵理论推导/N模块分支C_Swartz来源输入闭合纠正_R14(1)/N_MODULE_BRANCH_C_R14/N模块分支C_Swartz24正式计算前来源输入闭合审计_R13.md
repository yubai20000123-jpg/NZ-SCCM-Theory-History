# N–Y系统N模块Nguyen完整分支C：Swartz 24块板正式计算前来源输入闭合审计 R13

## 0. 范围

本轮没有扩展分支C，也没有重新打开R07—R12已经通过的运动学、材料、残量、Jacobian、Newton和恒弧长。唯一任务是：在R12完整求解器门禁通过后，将Swartz 24块板的来源数据映射为分支C正式输入，并在缺失项处按合同停止。

Y模块保持关闭；分支P/A不作为生产路径。

## 1. 结论

\[
oxed{	ext{R12求解器门禁：PASS}}
\]

但正式算例还需要满足：

\[
oxed{	ext{Nguyen方程所需全部物理输入均由锁定来源或用户锁定给定}}
\]

本轮发现两个尚未闭合的必需输入，因此：

\[
oxed{	ext{R13来源输入门禁：BLOCKED BEFORE SWARTZ CALCULATION}}
\]

没有生成、接受或汇报任何24块板的正式分支C承载力结果。此前采用临时假定形成的Case-1探索路径全部作废，不进入验证证据链。

## 2. 阻断项S-01：混凝土抗拉强度 \(f_t\)

Nguyen第3章的双轴包络、开裂判定和张拉刚化均显式需要混凝土抗拉强度。附录B程序在材料数组中以：

\[
f_t=d(7)
\]

读取该输入。

但是：

- Nguyen第5章Table 5.1为24块Swartz板列出厚度、\(0.85f_{cyl}\)、峰值压应变、\(E_c\)、配筋等，没有给出\(f_t\)；
- Swartz原始Table 1只给圆柱抗压强度和对应峰值压应变，也没有混凝土抗拉试验值；
- 当前账户历史没有检索到此前已经锁定的统一\(f_t\)关系。

R13草稿代码曾写入：

\[
f_t=0.1f_c.
\]

该关系在当前锁定来源中没有找到直接依据，属于未授权输入假定。现已从生产模型入口删除。正式建模时如果不显式提供\(f_t\)，程序立即抛出 `SwartzSourceInputNotClosedError`，不会继续装配或求解。

## 3. 阻断项S-03：初始缺陷空间场 \(w_0(x,y)\)

用户已经锁定：

\[
w_{0,\max}=b/400=3.05\ \mathrm{mm}.
\]

这只确定幅值。Nguyen第6章完整分支C还需要完整空间场及其导数，即：

\[
w_0,\quad w_{0,x},\quad w_{0,y},\quad w_{0,xx},\quad w_{0,yy},\quad w_{0,xy},
\]

或者等价的16自由度Hermite节点投影 \(\mathbf q_0\)。

Swartz论文没有报告24块板加载前的实测缺陷场。Nguyen第7章只说明其另一个算例的缺陷“similar to the buckling mode”，并没有给出Swartz 24块板逐件缺陷场。账户历史也没有锁定“单鼓包正弦场”“双鼓包场”或“分支P模态场”中的任何一个作为正式生产输入。

因此，R13草稿中自动采用：

\[
w_0=(b/400)\sin(\pi x/b)\sin(\pi y/L)
\]

同样属于未授权形状假定，现已从生产入口删除。程序现在要求显式传入完整的 `imperfection_nodal_vector`。

## 4. 非阻断项：厚度分层数

Nguyen第6章定义了分层积分，但未完成Swartz分支C数值实现，因此没有给出唯一层数。层数属于数值离散，不是新材料或新理论。待两个物理输入闭合后，只需进行来源模型内的厚度层收敛审计，并锁定最小收敛层数。

不能用层数收敛掩盖\(f_t\)和缺陷形状的物理输入缺口。

## 5. 已闭合输入

以下项目已经从原文逐项映射并通过测试：

- \(4	imes8=32\)个混凝土矩形单元；
- 76个离散钢筋梁单元；
- 四边面外简支；
- 底边加载方向位移约束、两侧横向位移约束；
- 均布单轴压力；
- 24组几何、抗压材料、钢筋参数；
- 24组试验屈曲荷载、最终破坏荷载及屈曲识别方法。

## 6. 代码防偏离修改

生产函数现改为必须显式接收：

```python
build_swartz_model(
    panel,
    concrete_layers=...,
    tensile_strength_mpa=...,
    imperfection_nodal_vector=...,
)
```

缺少任一物理输入时，程序在模型建立前停止。Case-1正式入口试运行的实际结果为：

```text
SwartzSourceInputNotClosedError:
concrete tensile strength ft;
spatial initial-imperfection field q0
(amplitude b/400 alone is insufficient)
```

自动测试：

```text
58 passed
```

这些测试只验证数值化和防偏离机制；测试中显式给出的临时数值不具有生产输入身份。

## 7. 当前正式状态

\[
oxed{
egin{aligned}
&	ext{Nguyen完整分支C求解器：PASS；}\
&	ext{Swartz几何、边界、抗压材料和钢筋映射：PASS；}\
&	ext{初始缺陷幅值 }b/400	ext{：PASS；}\
&	ext{混凝土抗拉强度 }f_t	ext{：NOT SOURCE-CLOSED；}\
&	ext{初始缺陷空间场 }\mathbf q_0	ext{：NOT SOURCE-CLOSED；}\
&	ext{24块板正式计算：NOT STARTED。}
\end{aligned}}
\]

后续只允许闭合这两个输入，不得利用试验\(P_{cr}\)或\(P_f\)进行反标定，不得用分支P/A替代分支C，也不得新增材料关系。

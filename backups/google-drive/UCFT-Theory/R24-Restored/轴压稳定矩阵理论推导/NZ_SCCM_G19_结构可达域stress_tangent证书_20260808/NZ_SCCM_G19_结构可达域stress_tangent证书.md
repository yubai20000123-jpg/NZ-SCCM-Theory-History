# NZ-SCCM G19：结构可达域 stress+tangent 证书

## 结论

本轮真正执行了 G18 留下的“全结构可达域 stress+tangent certificate”。

结论不是 PASS，而是发现了一个必须在 Swartz24 正式全根计算前处理的问题：

**G18 的 q4/q6 双轴交互系数只能拟合峰值锚点，不能作为全域 current material map。**

在不使用任何 Swartz 试验荷载进行材料标定的前提下，本轮从 24 块板几何、`A0=b/400`、`delta/eps0 in [0,2.5]`、`A/b in [0,0.04]`、候选半波 1~3 和 Nguyen 二阶运动学生成了结构可达资格云。

G18 q4:
- 最大 `|sigma/fc| = 1.104e+04`

G18 q6:
- 最大 `|sigma/fc| = 1.965e+05`

因此两者均为：

```text
FAIL_FULL_DOMAIN_EXTRAPOLATION
```

这不是双轴强度域失败，而是“峰值锚点多项式外推”失败。

---

## 更换普通混凝土 current constitutive target

按用户允许的规范式保守简化，本轮不再强迫普通混凝土在拉区保留复杂的开裂后拉应力。

定义等效主应变归一化量 `x,y`，采用：

\[
U_c(x)=
egin{cases}
-\dfrac{2(-x)}{1+(-x)^2}, & x<0,\\
0, & x\ge0.
\end{cases}
\]

二维 current target 直接写为：

\[
\boxed{
F_1(x,y)=U_c(x)(1+0.05xy),
\qquad
F_2(x,y)=U_c(y)(1+0.05xy).
}
\]

只有 **1 个双轴交互参数 0.05**。

它的物理意义非常直接：

- CC：`xy>0`，有小幅双压增强；
- TC/CT：`xy<0`，压缩响应自动折减；
- TT：普通混凝土拉应力直接取零；
- 单轴轴线：`xy=0`，严格退化为单轴压缩骨架。

对 G18 已建立的 CC 椭圆 + TC 三次式 + TT 保守域，在完整 guard box

\[
x,y\in[-2.7,1.7]
\]

上密集检查：

\[
\boxed{
\max\Phi=0.999852665<1.
}
\]

所以这个**物理目标本身已经通过全域保守强度门禁**。

---

## 真正剩下的复杂性在哪里

本轮结果把“300多个系数为什么出现”进一步定位清楚了：

它不是二维强度域造成的，也不是切线造成的。

真正困难的是一维函数在 `x=0` 附近同时要求：

1. 压缩侧初始切线为 `E`;
2. 单轴峰值 `sigma=-fc`;
3. 裂后普通混凝土拉应力快速降到零；
4. 最终还必须被压成一个**无运行时分支的全局有限多项式**供 D15 使用。

这是一个一维边界层 / cracking-kink 问题。

本轮对该一维问题作了 degree 扫描，见 `04_uniaxial_cracking_kink_degree_sweep.csv`。

degree-70 checkpoint 强制：

\[
U(0)=0,\qquad U'(0)=2,\qquad U(-1)=-1.
\]

它的材料表示误差仍为：

- RMS = `0.00951 fc`
- P95 = `0.01986 fc`
- Max = `0.04813 fc`

解析切线由同一 degree-70 应力多项式直接求导，并与有限差分仅作审计：

\[
e_D^{max}=1.204e-09.
\]

所以切线的一致性没有问题。

但 degree-70 checkpoint 代回二维式后，在 root-admissible box

\[
[-2.6,1.6]^2
\]

仍存在最高强度域利用率：

\[
\Phi_{max}=1.111704>1.
\]

这来源于 crack-axis 多项式逼近的局部 overshoot，而不是二维包络参数错误。

因此本轮不允许把该 degree-70 checkpoint 冒充生产本构。

---

## G19 正式裁决

```text
G18 q4/q6 peak-anchor current map          FAIL
LOW-PARAMETER NC STRENGTH/CURRENT TARGET  PASS
Biaxial physical interaction parameters   1
TANGENT = derivative of same stress map   PASS
TANGENT internal consistency              PASS

GLOBAL POLYNOMIAL D15 MATERIAL FREEZE     HOLD
SWARTZ24 FORMAL ALL-ROOT CALCULATION      NOT STARTED
```

这一次的 HOLD 有非常具体的原因：

**需要处理普通混凝土 `x=0` 开裂轴的一维多项式 boundary layer，而不是继续增加二维材料面阶次。**

所以后续禁止再通过 q4→q6→q8 的二维交互升阶解决这个问题。

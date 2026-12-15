# NZ-SCCM G15：原生 compressed D15 compiler 恢复、完成与门禁报告

日期：2026-08-07  
身份：`G15 / COMPRESSED_D15_COMPILER`  
执行边界：只恢复并完成 G15；没有进入下一阶段，没有计算新的 `Pcr/Pu`，没有恢复 Swartz 24。

## 0. 最终裁决

```text
G15_FORENSIC_RESUME = PASS
NATIVE_COMPRESSED_D15_CORE = PASS
LOW_ORDER_EXACT_FOURIER_CROSSCHECK = PASS
DEPENDENT_FACTOR_COMPRESSION = PASS
D4_INTERACTION_INVARIANTIZATION = PASS
G14_SLOT_DEGREE_REGRESSION = PASS
DEGREE54_REFERENCE_COMPILE = PASS

PRODUCTION_MATERIAL_COEFFICIENTS = NOT_FROZEN
NEW_Pcr_Pu = NOT_COMPUTED
ALL_ROOT_PRODUCTION_SOLVE = NOT_RUN

G15_GATE = PASS_COMPRESSED_D15_COMPILER
```

G14 的失败对象仍保持不变：失败的是“先完全展开全部高阶空间乘积，再逐项积分”的 naive compiler，而不是 D15 精确矩理论。G15 现在已经把这一实现问题闭合。

---

## 1. 恢复断点

原始 Conversation JSON 的 G15 已经发生：用户授权、助手进入任务、两次工具执行均存在；但没有 G15 工件，也没有最终可见回复。恢复报告裁决为：

```text
G15_STATUS = TOOL_EXECUTION_PRESENT_FINAL_TEXT_ABSENT
G15_EXECUTION_COMPLETION = PARTIAL
```

中断前最后留下的是一个 preliminary compressed-field / generalized-polynomial support prototype。本轮没有把它误认为已经完成，而是把它作为恢复起点重新建立正式编译器。

---

## 2. G15 保持不变的理论对象

物理未知量仍只有：

\[
\boxed{q=(\delta,A)}.
\]

没有新增：

- 空间材料点未知量；
- 厚度层未知量；
- 状态前沿未知量；
- 子矩阵或 Schur 隐藏系统；
- 加载步/continuation；
- 空间数值积分。

正式空间积分语法仍为 D15：

\[
\boxed{J_{pq}\times J_{rs}\times Z_h}.
\]

其中

\[
J_{pq}=\int_0^\pi \sin^pX\cos^qX\,dX,
\]

\[
Z_h=\int_{-1}^{1}\zeta^h\,d\zeta
\]

在本轮归一化厚度坐标中使用。它们全部是 scalar moments，不是新的矩阵。

---

## 3. 从 G15 中断原型到正式压缩表示

### 3.1 恢复的 Nguyen 二阶半波应变结构

恢复断点中的广义幅值组合包含：

\[
S(A)=a_0A+\frac12A^2,
\qquad a_0=0.01
\]

（这里 `a0=0.01` 是 G15 断点使用的归一化诊断值；本轮不把它重新解释为新的材料参数。）

在令

\[
u=\sin^2X,\qquad v=\sin^2Y,\qquad r=\sin X\sin Y
\]

后，两个应变不变量可压缩为有限形式：

\[
I_1
=-\delta
+S(u+v-2uv)
+2Ar\zeta,
\]

以及一个只含 `delta, A, S` 与有限 `u,v,r,zeta` 单项式的 \(I_2\)。

关键观察是：形成 \(I_1,I_2\) 后，残余奇次 cosine 因子可以通过精确恒等式消去；这不是删项，而是利用

\[
\cos^2X=1-\sin^2X,
\qquad
\cos^2Y=1-\sin^2Y
\]

做精确基底归约。

### 3.2 不再提前展开 `S(A)`

naive 路线在每一次乘法时都把

\[
S(A)=a_0A+\frac12A^2
\]

展开成两条 A 项。高阶递推后，会反复复制相同的组合来源。

G15 改为把 `S` 作为**显式从属公共因子**暂存：

\[
(\delta,A,S)
\]

只是编译基底，不是新的物理未知量。所有精确积分完成以后，再一次性执行：

\[
A^jS^k
=
\sum_{r=0}^{k}
\binom{k}{r}
 a_0^{k-r}
2^{-r}
A^{j+k+r}.
\]

因此最终结果仍严格只依赖：

\[
\boxed{(\delta,A)}.
\]

这一 common-subexpression compression 是本轮通过 degree-54 的决定性实现修正。

---

## 4. 高阶单轴 U 的 Cayley–Hamilton / D15 递推

对于项目统一材料面的高阶单轴 backbone：

\[
U(x)=\sum_{n=1}^{d}u_nx^n,
\]

无需把每一个主应变幂先展开成大量空间项。

定义 complete-homogeneous sequence：

\[
H_0=1,
\qquad
H_1=I_1,
\]

\[
\boxed{
H_n=I_1H_{n-1}-I_2H_{n-2}
}.
\]

这是 2D Cayley–Hamilton / Newton 递推的直接形式。

若材料张量写为

\[
\boldsymbol\sigma_U
=a_U\mathbf I+b_U\mathbf E,
\]

则

\[
\boxed{
b_U=\sum_{n=1}^{d}u_nH_{n-1}
}
\]

和

\[
\boxed{
a_U=-I_2\sum_{n=2}^{d}u_nH_{n-2}.
}
\]

因此高阶 U 不需要逐个 principal-root radical，也不需要把所有 \(I_1^iI_2^j\) 组合独立完全展开。

随后直接与广义变分核收缩并查 D15 标量积分矩，得到：

\[
P(\delta,A),
\qquad
R_A(\delta,A).
\]

最后只在已经完全收缩的二维系数多项式上构造：

\[
\boxed{
L
=P_{,\delta}R_{A,A}
-P_{,A}R_{A,\delta}.
}
\]

---

## 5. D4 二维交互项没有被删除

G14 使用的是：高阶 `U` + **非零 degree-4 interaction diagnostic D**。

G15 没有因为高阶 U 是主要成本源而删除 D。对

\[
F(x,y)=U(x)+xyD(x,y)
\]

的交互部分，令主应变为 \(x,y\)，\(p=xy=I_2\)。其主应力交互项为：

\[
s_1^{(D)}=pD(x,y),
\qquad
s_2^{(D)}=pD(y,x).
\]

通过

\[
\boldsymbol\sigma_D=a_D\mathbf I+b_D\mathbf E
\]

可将任意有限 D 多项式精确转为 \(I_1,I_2\) 有限多项式。G15 对一个 15 项、degree-4、全部非零的诊断 D 做了独立审计：

```text
D monomials = 15
a_D invariant terms = 9
b_D invariant terms = 6
principal reconstruction worst abs error = 5.33e-14
Python compressed-D15 fixed D4 compile time ≈ 0.042 s
```

所以 D4 并没有被忽略；它是固定低阶补丁。高阶规模问题来自 U，而 U 与 D 的 P/R 贡献可以线性叠加，随后再统一构造 L。

注意：这里使用的 D4 数字系数仅用于 compiler diagnostic，**不是 production material coefficient freeze**。

---

## 6. 三层独立一致性校验

### 6.1 compressed D15 vs raw exact-Fourier

低阶 degree 2 / 4 / 6 使用两套独立空间积分后端：

1. G15 compressed D15：canonical trig powers + `Jpq/Jrs/Zh`；
2. raw exact-Fourier diagnostic：保留原始 sin/cos 乘积，再用复指数有限和精确积分。

最大系数差：

```text
max |P_D15 - P_Fourier|   <= 1.21e-13
max |R_D15 - R_Fourier| <= 3.87e-13
```

门禁：`PASS`。

### 6.2 S-factor compression vs fully expanded A

degree 2 / 4 / 6 将：

- `S` 保持为从属公共因子，最后一次代回；
- 每一步都把 `S=a0*A+A^2/2` 完全展开；

逐系数比较。

最大差：

```text
<= 4.26e-13
```

门禁：`PASS`。

这证明 `S` 压缩只是精确公共子表达式消元，不是近似、拟合或自由度降阶。

### 6.3 native C++ vs Python reference

degree 2 / 4 / 6 的 P 和 R_A 逐系数比较：

```text
max absolute difference <= 1.94e-13
```

门禁：`PASS`。

---

## 7. 对 G14 的直接回归

G14 的 effective degree 6 / 8 / 10 benchmark 给出了系数槽数量和总次数：

| d | G14 P slots | G14 R_A slots | G14 L | deg P | deg R_A | deg L |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 49 | 56 | 144 | 12 | 13 | 22 |
| 8 | 81 | 90 | 256 | 16 | 17 | 30 |
| 10 | 121 | 132 | 400 | 20 | 21 | 38 |

G15 native compiler以同一 dense-slot 计数口径逐项全部一致：

```text
G14_SLOT_DEGREE_REGRESSION = PASS
```

G15 的 structured-U 非零系数数目比 dense slot 少 1：例如 d=10 为 P=120、R_A=131。缺少的是原点常数项；由于 `U(0)=0`，该零项本来就不应被人为写成非零。这与 G14 的 dense coefficient-slot 计数并不冲突。

---

## 8. Native compiler 实测规模

同一当前运行环境的一次完整 benchmark：

| U degree | total time / s | nonzero P | nonzero R_A | nonzero L | deg P | deg R_A | deg L | max compressed support |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0.0168 | 48 | 55 | 144 | 12 | 13 | 22 | 206 |
| 8 | 0.0172 | 80 | 89 | 256 | 16 | 17 | 30 | 590 |
| 10 | 0.0189 | 120 | 131 | 400 | 20 | 21 | 38 | 1,355 |
| 20 | 0.0678 | 440 | 461 | 1,600 | 40 | 41 | 78 | 19,085 |
| 30 | 0.255 | 960 | 991 | 3,600 | 60 | 61 | 118 | 92,440 |
| 40 | 1.035 | 1,680 | 1,721 | 6,400 | 80 | 81 | 158 | 285,670 |
| 54 | 6.201 | 3,024 | 3,079 | 11,664 | 108 | 109 | 214 | 932,274 |

另一次专门输出 degree-54 全系数文件的运行得到约 **4.45 s**，因此 wall-time 存在正常运行波动；本报告采用完整 benchmark 表中的 6.20 s 作为统一口径。

最重要的不是某一个秒数，而是：

\[
\boxed{
\text{degree 54 已经实际完成编译，且没有先生成 G14 那种全空间百万级 raw expansion。}
}
\]

最终 degree-54 输出为：

\[
P:\ 3024\ \text{个非零系数},\quad \deg P=108,
\]

\[
R_A:\ 3079\ \text{个非零系数},\quad \deg R_A=109,
\]

\[
L:\ 11664\ \text{个非零系数},\quad \deg L=214.
\]

这与 G13 的通用上界 \(\deg R_A\le109\)、\(\deg L\le215\) 相容，并且没有形成任何高阶结构矩阵。

### 与 G14 20.35 s 的关系

G14 的 degree-10 direct-full-expansion 为约 20.35 s；G15 native degree-10 为约 0.019 s，并且 degree-54 也完成。

但二者不是严格同语言、同实现、同对象的 microbenchmark，因此**不把约千倍的数值直接声明为纯算法 speedup ratio**。它能可靠证明的是：G14 已定位的“先全部展开再积分”瓶颈已经被新的压缩架构消除到足以执行 degree-54 reference stress test 的程度。

---

## 9. G15 为什么现在可以判 PASS

G15 的任务不是冻结 UHPC 最终材料系数，而是验证：

> 在不减少 Nguyen 二阶完整半波、不减少 `(delta,A)` 物理信息、不恢复空间积分点的前提下，能否把高阶有限材料表示编译到正式 D15 moments，并避免 naive full expansion 的组合爆炸。

本轮已经满足：

1. 正式 D15 moment grammar 保持；
2. 无空间数值积分；
3. 无新增物理自由度；
4. 无加载步/初值 Newton；
5. raw exact-Fourier 低阶逐系数交叉校验通过；
6. 公共因子 `S` 压缩的精确等价性通过；
7. native C++ 与 Python reference 逐系数通过；
8. 非零 D4 interaction 的 invariantization 通过；
9. G14 d=6/8/10 系数槽与次数回归通过；
10. d=54 真实 reference compiler stress test 完成。

因此：

\[
\boxed{
\text{G15 = PASS\_COMPRESSED\_D15\_COMPILER}
}
\]

---

## 10. 本轮明确没有完成的东西

G15 PASS **不等于**：

```text
PRODUCTION_UHPC_MATERIAL = FROZEN
```

也不等于：

```text
Pcr / Pu = AVAILABLE
```

更不等于：

```text
SWARTZ24 = AUTHORIZED
```

仍然保持：

```text
G14_REFERENCE_MATERIAL_IDENTITY = FROZEN
PRODUCTION_U_D_COEFFICIENTS = NOT_FROZEN
```

所以本轮没有把诊断 U 系数 `u_n=1` 或诊断 D4 系数冒充实际 UHPC 材料。

---

## 11. G15之后的唯一合理下一任务（本轮未执行）

编译器瓶颈已经关闭以后，真正剩下的是材料身份，而不是再优化空间编译：

1. 基于 G14 已冻结的 source-reference/qualification set，完成真实 production `U,D` 系数及认证域冻结；
2. 不使用板 `Pcr/Pu` 反标材料；
3. 把冻结后的实际 `U,D` 送入本轮 G15 compiler；
4. 生成实际 `P(delta,A), R_A(delta,A), L(delta,A)`；
5. 再回到 G13 已通过原则门禁的 bounded all-real-root certification；
6. 在这些门禁完成以前，仍不计算新的板 `Pcr/Pu`。

本报告只确认下一任务，**没有自动进入下一阶段**。

# NZ-SCCM G21：普通混凝土一次性错漏总审计 + UHPC 同类风险转移

## 0. 总裁决

本轮按“不要再发现一个问题停一次”的要求，把普通混凝土从 Nguyen 来源机制到当前无历史解析 current-surface 之间的错漏一次性盘点。

```text
NC_MECHANISM_INVENTORY = CLOSED
NO_NEW_HIDDEN_NC_MECHANISM_EXPECTED_BEFORE_SWARTZ24 = YES
PASS_NC_ONE_SHOT_CONCEPTUAL_AUDIT
HOLD_ONLY_FOR_KNOWN_GLOBAL_POLYNOMIAL_IMPLEMENTATION
```

后续如果 Swartz24 出现系统误差，只允许在本报告预登记的“项目近似/表示门禁”内定位，不再允许突然增加一个此前未检查的普通混凝土基本机制。

## 1. 资格域覆盖

这些数值是确定性资格云覆盖率，不是求解后的真实体积分数或概率：

- TC/CT：77.2%
- 至少一向超过开裂应变：69.1%
- 至少一向压缩超过峰值：53.9%
- CC：16.6%
- TT：6.1%
- 开裂转折附近：7.8%

因此 TC、开裂后拉伸、crack transfer 和峰后压缩都必须预登记，不能以后再“突然发现”。

## 2. 普通混凝土一次性封账结果

已经闭合：
- 初始弹性；
- 单轴压缩峰值；
- 开裂前拉伸；
- 平滑 CC/TC/TT 强度包络；
- CC 双压增强；
- “切线必须来自同一应力式直接求导”的原则。

明确锁成项目近似，不再伪装成 Nguyen source-exact：
- current/rotating principal surface 代替 fixed-crack history；
- 不保留独立 beta shear-retention 状态变量；
- C1/C2 正则化取代来源有限跳变；
- Foster alpha2=0.3 作为保守项目值；
- 光滑保守峰后压缩代替 Nguyen gamma2=10 的精确双线性 crushing；
- 不建立独立 TCX 历史状态。

## 3. 共同错误：应力拟得准，不代表切线已经准

NC degree70:
- stress RMS = 0.002357
- tangent RMS = 0.099575
- tangent max = 1.047442

UHPC degree70:
- stress RMS = 0.004852
- tangent RMS = 0.130276
- tangent max = 1.154641

所以从 G21 起，NC 与 UHPC 一律禁止只凭 stress error 冻结材料。必须同时检查 stress、tangent、shape 和全域有界性。

## 4. NC 低参数二维物理目标已经冻结

- CC：c_i*=c_i[1+a_cc*c1*c2]，a_cc=0.107232925
- TC/CT：c*=c(1-tau)，拉向不额外放大
- TT：tau_i*=tau_i[1-a_t*tau_j^8]，a_t=0.082995957

这些是物理目标，不是最终运行时分区公式。下一步只需要把它们统一编译成一个全局有限 D15 多项式，不再重新识别 18、32、306 个自由二维系数。

## 5. NC 的错误会不会在 UHPC 上重复？

会重复的类别：
1. stress-only certificate：会，UHPC degree70 已出现；
2. interaction 校准区外失控：会，UHPC 也必须做 full-domain gate；
3. CC enhancement 被删掉：会，UHPC 必须保留试验中的双压增强；
4. memoryless surface 消掉裂缝历史/剪切传递：会，而且 Liu TC 路径效应使 UHPC 更敏感；
5. 峰后压缩使用了错误材料公式：会。

不能直接转移：
- NC Foster alpha2 tension stiffening 不是 UHPC 拉伸本构；
- UHPC 必须保留 Hiew fibre-bridged strain-hardening/softening；
- Saenz 普通混凝土压缩不能作为 141.1 MPa UHPC 的生产压缩公式；
- NC beta shear-retention 不能直接复制给 UHPC，因为纤维桥联改变 crack transfer；
- UHPC 还有第三主应力/围压资格边界。

## 6. 后续唯一允许的普通混凝土执行链

1. 把本轮冻结的低参数 NC 物理目标编译为单一全域 D15-compatible 多项式；
2. 一次性通过 stress + tangent + shape + strength-domain 全域证书；
3. 直接进入“1块板完整人工展开 + Swartz24 逐板 Pcr/Pu 全实根比较”。

普通混凝土材料机制层面到此封账；后续不再开新的普通混凝土物理分支。

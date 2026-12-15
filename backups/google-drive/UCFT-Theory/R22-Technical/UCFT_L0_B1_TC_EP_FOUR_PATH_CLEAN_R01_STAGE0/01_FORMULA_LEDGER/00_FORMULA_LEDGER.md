# 00_FORMULA_LEDGER — Stage 0公式身份台账

**结论：`FORMULA_IDENTITY_GATE = FAIL`**

原因不是数值收敛，而是用户锁定的“五变量历史B1”与当前允许来源中的“现行四变量B1锁定稿”不是同一数学系统；三轮检索未找到前者的完整基函数和残量。不得自行选择合理基函数补齐。

| # | 项目 | 当前可确认内容 | 来源身份 | 状态 | 代码函数 |
|---:|---|---|---|---|---|
|1|U1(X,Y)|未找到明确公式、边界归一化和量纲|三轮账户检索无结果|**MISSING / HARD BLOCK**|未建立|
|2|U2(X,Y)|未找到明确公式、边界归一化和量纲|同上|**MISSING / HARD BLOCK**|未建立|
|3|V1(X,Y)|未找到明确公式、边界归一化和量纲|同上|**MISSING / HARD BLOCK**|未建立|
|4|V2(X,Y)|未找到明确公式、边界归一化和量纲|同上|**MISSING / HARD BLOCK**|未建立|
|5|整体模态|`psi_g=sin(pi X/ac) sin(pi Y/Bc)`；总幅值口径本轮拟采用 `eta_t`|当前用户合同/B1锁定边界|CLOSED|`global_shape`|
|6|局部形函数|`psi_li=[1-cos(2m_i pi X/a_li)][1-cos(2pi Ybar/B_si)]`|B1锁定稿/云露|CLOSED|`local_shape`|
|7|B1权重|`A_i^±=omega_i^± A^±`, `omega_i=|sin(pi Y_i/Bc)|`; `A0_i`不乘权重|B1锁定稿|CLOSED|`b1_weight`|
|8|UHPC受压应力|`xi=eps/eps_c0`, `n=Ec eps_c0/fc`; 峰前 `sigma=fc(n xi-xi^2)/(1+(n-2)xi)`；峰后公式存在，但本轮有效路径在峰值边界终止|锁定材料模块|CLOSED|`uhpc_stress`|
|9|UHPC一致切线|峰前解析导数可确认；峰后不进入有效承载路径|锁定材料模块|CLOSED|`uhpc_tangent`|
|10|钢材理想弹塑性|`sigma=clip(Es eps,-fy,fy)`；物理切线弹性段Es、平台0；算法正则单独记录|B1锁定稿|CLOSED|`steel_update`|
|11|S1e平均应力—幅值|云露式可确认弹性大挠度平均应力：包含 `k_cr A/(A+A0)` 与 `k_p(2A0A+A^2)`|云露/允许局部模块|CLOSED FOR S1e|`s1e_average_stress`|
|12|S1p局部纤维积分|未找到历史五变量B1-TC-EP唯一纤维应变、塑性积分、局部残量及状态提交式；云露原文未考虑钢材塑性|允许来源审计|**MISSING / HARD BLOCK**|未建立|
|13|局部有效切线|S1e可由 `d sigma/dA` 与 `d eps/dA` 得到；S1p一致切线未闭合|允许来源|PARTIAL / BLOCKED|未建立|
|14|五个整体残量|`R_qu1,R_qu2,R_qv1,R_qv2,R_eta`逐项积分式均未找到|三轮账户检索|**MISSING / HARD BLOCK**|未建立|
|15|R_A+,R_A-|现行四变量B1稿有 `R_A±`，但它配套的是 `[epsY0,eta,A+,A-]`，不能移植到用户锁定五变量系统；历史S1p残量缺失|身份冲突|**NOT USABLE / HARD BLOCK**|未建立|
|16|局部凝聚导数链|因S1p残量及五变量耦合缺失，`dA/dq_g`和Schur项无法唯一建立|推论|**MISSING / HARD BLOCK**|未建立|
|17|总轴力|`N=Nc+Ns+ + Ns-`; PBL不进入轴力|统一合同|CLOSED|`recover_forces`|
|18|UHPC峰值边界|`max eps_c = eps_c0=0.0035`为有效路径终止事件|统一合同|CLOSED|`uhpc_peak_event`|
|19|有效路径裁决|收敛、状态有效、未越过UHPC边界、自由平衡且分支已正确切换|用户合同|CLOSED AS PROCEDURE|`is_valid_capacity_point`|
|20|峰值细化|峰值需左右有效点括住；UHPC先到时对`eps_c,max=eps_c0`作事件求根|用户合同|CLOSED AS PROCEDURE|`refine_peak`|

## 来源冲突裁决

1. 用户本轮锁定的是五个整体自由度：`[q_u1,q_u2,q_v1,q_v2,eta_t]`。
2. 当前允许读取的《层0局部—整体耦合矩阵模型锁定稿》明确给出的却是四变量最小向量：`[eps_Y^0,eta,A+,A-]`，残量为横向膜力、整体面外和两侧局部兼容。
3. 不能把四变量稿的残量移植为五变量稿，也不能用完整不降阶L0的一般`U_r,V_s`自行挑选四个基函数。
4. 因此当前不存在唯一可编码的L0-B1-TC-EP五变量方程组。

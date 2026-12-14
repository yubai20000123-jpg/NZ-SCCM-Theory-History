# UCFT Abaqus 参数化重建：五类核心部件全历程校验、合并与唯一工程基线

**版本：2026-07-31 / R58 前校验合并版**  
**适用环境：Abaqus R2019x / Windows / Abaqus Python 2.7**  
**工程根目录：** `C:\03SCI\abaqus-UCFT test`  
**当前自主 Goal：** `UCFT_PARAMETRIC_FAMILY_BH005_BH100_RECOVERY_V1`

> 本文件是在既有阶段总汇、当前工程基线、运行审计、BH032 受控停止审计包和账户来源中的历史锁定材料基础上完成的“证据级合并”。  
> 本轮没有重新运行 Abaqus、没有打开用户 Windows 本地 CAE/ODB、没有删除本地历史文件。文中“删除”仅指从**当前有效基线和正式主线**中删除；原始材料仍应保留在历史归档中，直至形成经过核验的清理清单。  
> 本文件取代《UCFT_Abaqus参数化重建_当前唯一工程基线_R57后_自主Goal暂停_PBL冲突_20260731.md》中已经被后续证据修正的两项状态：
>
> 1. `BH032_FULL_STATIC_STATUS=UNVERIFIED_AFTER_INTERRUPTION`；
> 2. `PBL_OPENING_VS_NO_OPENING_DIRECT_EVIDENCE_CONFLICT` 作为当前硬阻断。

---

# 0. 最终校验结论

```text
FULL_HISTORY_RECOVERY_LEVEL=
EVIDENCE_GROUNDED_CONSOLIDATION

LOCAL_WINDOWS_PROJECT_RESCAN_PERFORMED=NO
ABAQUS_RUN_PERFORMED=NO
CAE_MODIFIED=NO
ODB_MODIFIED=NO
HISTORICAL_FILES_DELETED=NO

PARAMETRIC_HISTORY_RECOVERED=YES
RESTART_FROM_ZERO=NO

GLOBAL_CORE_PART_COUNT=5
GLOBAL_CORE_PARTS=
c-s-shell
c-c
Part-25
Part-27
GS_SHELL_PART_V23

DB_AND_DB_JIAO=
DEPRECATED_GEOMETRY_REFERENCE_ONLY

CURRENT_ABAQUS_IMPLEMENTATION_PBL_EXPLICIT_HOLES=NO
PBL_HOLE_CONFLICT_AS_STAGE1_BLOCKER=REMOVED
PHYSICAL_PERFORATED_PBL_CONCEPT=MODEL_SCOPE_NOTE_ONLY

BH032_STANDARD_STATUS=
CONTROLLED_EXTERNAL_STOP_WITH_VALID_PREPEAK_RESULT

BH032_TECHNICAL_CONVERGENCE_PROSPECT=YES
BH032_ECONOMIC_COMPLETION_PROSPECT=NO
BH032_PARAMETRIC_BATCH_SUITABILITY=FAIL

R57_SHORT_EXPLICIT_COMPLETED=YES
R57_EXCESS_ROTATION=NONE
R57_LOAD_PATH_PASS=NO

R57D2_SET_EQUIVALENCE_CONCLUSION=
PICKEDSET_AND_NAMED_MIDLINE_HAVE_IDENTICAL_NODE_MEMBERSHIP
RAW_R57D2_REPORT_REOPENED_IN_THIS_SESSION=NO
CONCLUSION_SOURCE=LOCKED_HISTORICAL_ISSUE_SUMMARY

CURRENT_PRIMARY_PHYSICS_BLOCKER=
GS_RP_COUPLING_EXISTS_IN_INPUT_BUT_ACTIVE_LOAD_TRANSFER_IS_MISSING

CURRENT_SECONDARY_CONFIGURATION_GAP=
EIGHTH_CASE_DEFINITION_UNRESOLVED
```

本轮最重要的校验结果是：

1. **五类部件必须继续作为全局参数化架构的唯一结构核心。**
2. `Part-25`、`Part-27` 不能因为 BH 参数族简化分支未实例化而从全局架构删除。
3. 当前 Abaqus 正式实现中，`c-s-shell` 内的 PBL 采用**无显式孔几何**的壳肋/Embedded 表示；真实构造中的“PBL 开孔—UHPC 榫”属于物理概念与模型理想化边界，不再阻止当前无孔实现继续校验。
4. R57 已消除 Excessive Rotation，但 RP 位移未传递至 GS 和 UHPC，故主阻断已从“PBL 孔”转为**GS 约束执行与载荷传递闭合**。
5. BH032 完整 Standard 作业不是“状态未知”，而是已由受控外部请求终止；停止前结果有效、仍处峰前、技术上可继续收敛，但按一小时/模型预算不具备参数批量经济性。

---

# 1. 证据边界与裁决规则

## 1.1 本轮实际校验范围

本轮使用了以下类型的材料：

- Module 1—6 完整阶段总汇；
- 五类核心对象及 Stage-1/REV6 重置基线；
- R12、PBL Repair、V3R2 canonical 与 Data Check 锁定信息；
- R47—R57 GS 诊断链及直接 ODB 法证结果；
- `CAN_BH032_FULL_A01_STOP_AUDIT.zip` 中的 Standard 受控停止审计；
- 同一压缩包中的 Explicit pre-job 只读审计；
- 当前工程基线和续接基线；
- 用户长期锁定的结构认知与分支边界。

本轮未完成：

- 用户 Windows 工程根目录的全量文件系统重新扫描；
- 本地 CAE/ODB 的新一轮只读打开；
- R57D2 原始报告文件的直接重新打开；
- 新 Data Check、新 Explicit 或新 Standard 作业；
- 物理试验或论文图纸层面对 PBL 穿孔构造的重新定量设计。

因此，本文件是“**现有证据的合并基线**”，不是新的求解结果。

## 1.2 证据优先级

```text
1. dat/msg/sta/odb、受控停止审计、直接运行报告
2. 用户后续明确纠正、否决、接受或锁定
3. 正常结束并具有文件指纹的运行日志
4. canonical INP、CAE 只读审计和来源闭合报告
5. 本文件的合并结论
6. 较早阶段汇总
7. 脚本源码、计划和预期输出
8. 文件名、对象名或助手推测
```

永久区分：

```text
SCRIPT_EXISTS != SCRIPT_EXECUTED
DATACHECK_PASS != MODEL_PHYSICS_PASS
SHORT_EXPLICIT_COMPLETED != CAPACITY_RESULT
POSTPROCESS_FAILURE != SOLVER_FAILURE
WARNING_COUNT > 0 != JOB_FAILURE
TECHNICALLY_CONVERGING != ECONOMICALLY_USABLE
```

---

# 2. 唯一全局参数化架构：五类核心部件

| 顺序 | 物理对象 | Abaqus Part | 全局正式地位 | BH 参数族简化分支 | 主要作用 |
|---|---|---|---|---|---|
| 1 | 钢壳及一体化 PBL 加劲肋 | `c-s-shell` / `C-S-SHELL` | 必须保留 | 实例化 | 外钢壳、局部稳定分区、PBL 加劲与 UHPC 界面 |
| 2 | UHPC 核心 | `c-c` / `C-C` | 必须保留 | 实例化 | 主要受压核心、CDP 损伤、PBL Embedded host |
| 3 | 销轴—钢壳叉形连接器/吊耳 | `Part-25` | 必须保留 | 不实例化 | 真实非加载边销轴支承与钢壳之间的连接构造 |
| 4 | 销轴 | `Part-27` | 必须保留 | 不实例化 | 非加载边离散简支、销轴—孔壁接触和端面固定 |
| 5 | 通用刚度端部传力单元 | `GS_SHELL_PART_V23` | 必须保留 | 两端实例化 | 端部加载/固定、边界柔度和 RP—试件传力 |

## 2.1 被正式降级的历史对象

```text
DB
DB-Jiao
```

唯一地位：

```text
DEPRECATED_GEOMETRY_REFERENCE_ONLY
```

允许用途：

- 识别历史加载方向；
- 识别 GS 位置和端部参考平面；
- 理解历史 RP、Coupling、Tie 和边界条件语义。

禁止用途：

- 进入正式 Part 清单；
- 进入参数化核心；
- 进入批量模型实例；
- 继续做精确拓扑复刻；
- 作为 Stage-1 继续推进的门禁。

## 2.2 全局架构与 BH 分支不能混淆

全局完整机制模型使用五类部件；BH005—BH100 板宽厚比参数族是**局部板本体与端部加载机制验证分支**，允许只实例化：

```text
c-s-shell × 1
c-c × 1
GS × 2
```

该分支不实例化 `Part-25`、`Part-27`，只表示它采用基础非加载边 `U2=0` 的简化边界。它不构成对 `Part-25`、`Part-27` 的工程删除，更不能把两者从长期参数化架构中抹去。

---

# 3. 全历程合并时间线

## Phase A：来源认知与只读审计（Module 1—6）

已通过：

```text
MODULE_1=PASS
MODULE_2=PASS
MODULE_3=PASS
MODULE_4=PASS
MODULE_5=PASS

MODULE_6_INVENTORY_PREFLIGHT=PASS
MODULE_6_PART_A=PASS
MODULE_6_STATE_APPLICABILITY=PASS
MODULE_6_T360_CANONICAL_EXTERNAL_SOURCE=PASS
MODULE_6_PART_B_TYPE_SPECIFIC_PREFLIGHT_REV7=PASS
MODULE_6_PART_B_MAIN_REV2=PASS
```

该阶段闭合了：

- 几何与拓扑读取合同；
- 壳截面、法向、偏置与网格合同；
- 材料、Section 与本构表；
- Step、BC、Load、Output、Tie、Contact、InteractionState 的来源路由；
- R2019x 读取限制与 fail-closed 规则。

旧停点：

```text
NATIVE_CANONICAL_LOAD_SOURCE_CHAIN=NOT_CLOSED
```

其性质是**只读来源链缺口**，不是参数模型失败。后续受控 `writeInput`、canonical 导出和 Data Check 已经实质越过该停点。因此从当前主线删除其“当前阻断”地位，仅作为来源审计历史保留。

## Phase B：Stage-1B Native 复刻分支及其终止

Stage-1B 曾重建六个历史 Part、30 个活动实例、RP 和 canonical alias Set。该阶段证明了：

- canonical blueprint 可用于活动实例定位；
- `Part-27` 12 个活动实例必须保留；
- R2019x 原生几何数组、体积精度和变换误差的处理方法；
- 源模型中 58 个 suppressed 历史实例不进入正式活动装配。

随后工程目标被纠正：

```text
LEGACY_NATIVE_REPLICATION_BRANCH=STOPPED
DB_AND_DB_JIAO_TOPOLOGY_REBUILD_REQUIRED=NO
```

因此：

- Stage-1B 的 API 经验、几何配方和 canonical 解析器继续保留；
- “六 Part + 30 实例继续逐对象复刻”从正式主线删除；
- 不再以 114 个历史 Surface、`_PickedSet`、`_PickedSurf` 的精确复制作为参数化完成条件。

## Phase C：五类核心对象重置与最小完整模型（REV5—REV6）

主要失败—修复：

1. Section 复制误用 `objectToCopy`：修复；
2. `Part.Set` 接收普通 `tuple(Face)`：改用 Abaqus 原生几何序列；
3. GS 基础壳草图同时含外框和贯通分区线：改为“先 BaseShell，后 PartitionFaceBySketch”；
4. `seedEdgeByNumber` 使用普通 Python tuple：改用 `findAt` 返回的原生 `EdgeArray`。

形成：

```text
UCFT_T120_PARAMETRIC_MINIMUM_V1
```

最小完整结构：

```text
Parts=5
Instances=28
Interactions=16
Constraints=45
ReferencePoints=2
```

此处的 45 个 Constraint 由：

```text
36 个 Part-25—钢壳 Tie
1 个 PBL—UHPC Embedded
4 个 GS—UHPC Tie
2 个 GS—钢壳端 Tie
2 个 RP—GS Coupling
```

构成。该阶段证明五部件结构和完整装配可以从参数化工厂生成。

## Phase D：销轴端面固定与 R12 canonical（REV9—REV12）

形成：

```text
UCFT_T120_PARAMETRIC_PIN_END_FIXED_V1
UCFT_T120_PARAMETRIC_PIN_END_FIXED_V1_CANONICAL_R12.inp
```

R12 身份：

```text
SIZE_BYTES=1491360
SHA256=7d4f8a0e7a98166e198598a08c4f35127496ddd129c7f90946fec913dfec3f6d
```

新增销轴端面支承机制：

```text
12 根 Part-27
24 个完整端面—中心 RP Kinematic Coupling
24 个中心 RP
24 个 RP ENCASTRE
12 组销轴—孔壁无摩擦有限滑移接触
```

总约束由 45 增至 69。REV10 对空白 `*KINEMATIC` 数据行的“无自由度”判断属于误判；REV11 已确认其默认表示 1—6 自由度。

## Phase E：PBL Embedded 越界修复（R14—REV16—R23）

R14 发现：

```text
1550 embedded nodes outside UHPC host
```

根因不是 PBL 必须开孔，而是 PBL 网格皮肤侧节点越出 UHPC host。

REV16 采用“按 forbidden nodes 排除相交单元”的内侧选择规则，形成：

```text
PBL all elements=6100
PBL embedded interior elements=4575
PBL nonembedded skin-row elements=1525
PBL embedded unique nodes=6200
```

PBL Repair V3 canonical Data Check：

```text
JOB=UCFT_T120_PIN_END_FIXED_PBL_REPAIR_V3_CANONICAL_R21_DC_R23
STATUS=CHECK_COMPLETED
ERRORS=0
WARNINGS=19
PBL_OLD_FAILURE_SIGNATURE_COUNT=0
```

可复用规则：

```text
Embedded 选区必须由几何与 forbidden-node 关系计算；
不得把“内三排”硬编码为所有 B/H 的永久规则。
```

## Phase F：完整机制 V3R2 与 R34 Data Check

形成：

```text
UCFT_PARAMETRIC_FULL_MECHANISM_DEMO_V3R2
```

已验证仓库计数：

```text
Parts=5
Instances=28
Interactions=16
Properties=2
Constraints=69
ReferencePoints=26
AssemblySets=26
BoundaryConditions=27
StepsIncludingInitial=2
LoadsRepository=0
```

V3R2 分支使用另一套网格密度，PBL 计数为：

```text
PBL all=2160
PBL embedded=1566
PBL excluded=594
```

它与前述 `6100/4575/1525` 属于不同网格/分支，不应互相覆盖或误判为冲突。

R33 因审计逻辑及材料密度等问题未通过；R34 完成密度修复后：

```text
UCFT_V3R2_DENSITY_REPAIR_EXPORT_AND_DATA_CHECK_REV34=PASS
DATA_CHECK_STATUS=CHECK_COMPLETED
ERRORS=0
OLD_EMBEDDED_FAILURE=0
BLOCKING_MECHANISM_WARNINGS=0
CANONICAL_SIZE=1761860
CANONICAL_LINES=37035
CANONICAL_SHA256=
481c49a9a1da82ff029898d77043ef3c156266316c0bae4fbe4e01c5ad09721d
```

R34 的初始接触 overclosure 仍需按对象分类审计，但不能抹去其 Data Check 主门禁通过事实。

## Phase G：材料、Output、CAE-native 与参数族建立（R36—R47R2）

材料基线：

```text
Q355:
Density=7.85e-09
Elastic=(206000, 0.3)
Plastic=4 rows

UC141:
Density=2.5e-09
Elastic=(43400, 0.3)
CDP=(36, 0.1, 1.16, 0.6667, 1e-05)
CompressionHardening=30 rows
TensionStiffening=23 rows
CompressionDamage=30 rows
TensionDamage=23 rows
```

说明：

- `1e-5` 是当前来源材料黏性值，不是 Standard 任意参数研究的唯一真值；
- 正式 Standard 仍应比较 `0 / 1e-6 / 1e-5`；
- 任意材料等级输入 Schema 尚未完全闭合。

参数族已明确的七组：

```text
B/H=5, 10, 20, 32, 50, 75, 100
H=50 mm
L/B=2.0
```

R47R2 修复了 Abaqus 内核拒绝 generator `sum()` 的问题，改用 MeshNodeArray 显式索引累加。第八个 case 没有直接参数表证据，继续标记为 unresolved，不得猜测。

## Phase H：GS 载荷路径诊断链（R48—R57D2）

### R48—R50

代表模型短时 Explicit 暴露：

```text
ErrNodeExcessRotation-Step1
```

R49 的全六自由度 Coupling、R50 的继续诊断均未形成正式物理闭合。全六自由度 Coupling 只能保留为诊断分支。

### R51

R51 将钢壳端设为 main、GS 外周设为 secondary 的 perimeter Tie。Data Check 已完成；随后 `TypeError: not all arguments converted during string formatting` 只发生在审计打印层，不是 Data Check 失败。

但 perimeter Tie：

```text
R51_PERIMETER_TIE_BRANCH=DIAGNOSTIC_ONLY
```

不得传播为正式参数族基线。

### R56

回源审计恢复正式 GS 物理合同：

```text
GeneralStiffnessSection
21 项 stiffnessMatrix
MaterialOrientation
RP 仅 Coupling 到 GS 中线
Coupling DOF=U1/U2/U3/UR2/UR3
UR1=OFF
4 个 GS—UHPC Tie
不得默认增加 GS—钢壳额外 Tie
```

### R57

R57 恢复五自由度 Coupling 和 4 个 GS—UHPC Tie，0.1 s Explicit 完成：

```text
FINAL_TIME≈0.10000000149 s
EXCESS_ROTATION=NONE
LOAD_RP_U3≈0.00116428011 mm
```

直接 ODB 法证结果：

```text
LOAD_RP_MOVED=YES
GS_LOAD_MIDLINE_MOVED=NO
UHPC_CORE_LOAD_END_MOVED=NO
REACTION_NEAR_ZERO=YES
```

最终分类：

```text
RP_MOVES_BUT_NO_GS_LOAD_NODE_MOVES_ACTIVE_COUPLING_TRANSFER_MISSING
```

### R57D2

锁定的历史问题总汇已经记录：

```text
_PickedSet16 nodes=41
Named load midline nodes=41
Intersection=41
Sets are identical
```

因此删除以下错误修复假说：

```text
“_PickedSet 临时名称本身导致 Coupling 失效”
“只把 Coupling 换成命名 Set 即可解决载荷路径”
```

当前应检查的是：

- Coupling 节点与四道 GS—UHPC Tie secondary 节点的交集；
- Coupling 节点与 BC、MPC、Equation、Embedded、Rigid Body 的交集；
- Explicit 对多重运动学约束的执行/平均化/惩罚信息；
- dat/msg 中 ignored、removed、not enforced、overconstraint、redundant 等记录；
- Coupling 约束方程是否实际生成并作用；
- GS 中线全 6 分量位移/转角与 RP 的对应关系；
- GS 局部轴、法向和 GeneralStiffnessSection 的一致性；
- 后处理是否读取了实际 Coupling 节点而非仅命名集合。

## Phase I：`UCFT_PARAMETRIC_CANONICAL_V1` 与 BH032 Standard

正式目标：

```text
Abaqus/Standard
Static, General
NLGEOM=ON
Displacement control
Target U3=15 mm
Peak and sufficient post-peak response
```

`CAN_BH032_FULL_A01` attempt 12 已被受控终止，现状不是 unknown：

```text
STATUS=TERMINATED_BY_CONTROLLED_EXTERNAL_REQUEST
LAST_CONVERGED_INCREMENT=175
CURRENT_INCREMENT=176
STEP_TIME=0.272595465183
LOADING_U3=4.307153225 mm
TARGET_U3=15 mm
PROGRESS=28.714%
LOAD_RF3=6976002 N
FIX_RF3=-6976002 N
REACTION_IMBALANCE=0
WALL_TIME=4 h 16 min 14 s
```

停止前：

- 175 个 FULL_PATH 增量已接受；
- 47 次失败尝试由自动 cutback 处理；
- 停止前 Increment 175 正常收敛；
- 没有 solver Fatal 导致终止；
- 最终 `***ERROR` 是 Abaqus terminate 请求的预期记录。

最后 ODB 证据：

```text
PREPEAK_ONLY=YES
CURRENT_FORCE_IS_PEAK_TO_DATE=YES
STEEL_MAX_MISES≈355.032 MPa
STEEL_MAX_PEEQ≈0.00855457
SHELL_MAX_LATERAL_U≈2.100032 mm
UHPC_MAX_DAMAGEC≈0.250504
UHPC_MAX_DAMAGET≈0.0633037
MAX_CONTACT_PRESSURE≈55.8371 MPa
```

裁决：

```text
TECHNICAL_CONVERGENCE_PROSPECT=YES
ECONOMIC_COMPLETION_PROSPECT=NO
PARAMETRIC_BATCH_SUITABILITY=FAIL
FULL_15MM_RESULT=NO
PEAK_POSTPEAK_RESULT=NO
STOPPED_ODB_VALID_PREPEAK_EVIDENCE=YES
```

最近推进速度预测剩余运行约 33 h 14 min，计入接触/cutback 余量约 49 h 51 min，远超一小时/模型预算。

## Phase J：Explicit pre-job 审计

Explicit 尚未创建模型、未 Data Check、未提交作业。

当前结论：

```text
EXPLICIT_MODEL_COMPATIBILITY=
PROVISIONAL_WITH_BLOCKERS

GO_NO_GO=
NO_GO_PENDING_REVIEW
```

未闭合项：

1. R2019x 中 CDP 黏性与位移型拉伸损伤的 Explicit 解释；
2. Standard `SurfaceToSurfaceStd + Contact Controls` 到 Explicit 的物理等价映射；
3. S4R/C3D8R hourglass、bulk viscosity、精度设置；
4. 原始稳定时间增量与控制单元；
5. 质量缩放区域、目标时间增量和附加质量空间分布；
6. 20/30 domain 的可行性与实测并行效率；
7. 能量、惯性、反力和位移路径的准静态验收门禁。

---

# 4. 五类部件参数化合同

## 4.1 钢壳及 PBL：`c-s-shell`

### 结构地位

```text
GLOBAL_CORE_PART=YES
BH_FAMILY_INSTANCE=YES
PBL_INTEGRATED_IN_SAME_PART=YES
EXPLICIT_PBL_HOLE_GEOMETRY_IN_CURRENT_ABAQUS_IMPLEMENTATION=NO
```

### 已恢复几何锚点

早期 T120 精确配方：

```text
Cells=0
Faces=702
Edges=1458
Vertices=756
BBox=(0,0,0) to (1600,50,3000)
```

### 壳截面与物理位置

```text
Material=Q355
OuterShellThickness=4 mm
ReferenceSurface=BOTTOM_SURFACE
Normal=INWARD
PhysicalInnerSurfaceToUHPCOuterSurfaceGap=0
ElementFamily=S4R
```

### PBL 表示

- PBL web 属于 `c-s-shell`；
- 通过 `UCFT_PBL_WEB_FACES` 等语义区域识别；
- PBL 与 UHPC 通过 EmbeddedRegion 表示；
- Embedded 选区由几何关系生成；
- 当前模型中不建立 circle/hole/cut 型显式孔拓扑；
- “UHPC 榫”仅作为真实构造/物理概念说明，不能在没有孔径、孔距、边距和缩放合同的情况下加入当前模型。

### 参数化输入

至少包括：

```text
B
H
L
ts
PBL spacing
PBL count
PBL height
PBL thickness
upper/lower staggering
mesh size
shell offset/normal
Embedded exclusion tolerance
```

### 语义区域

```text
SHELL_INTERFACE_X_NEG
SHELL_INTERFACE_X_POS
SHELL_INTERFACE_Y_NEG
SHELL_INTERFACE_Y_POS
UCFT_PBL_WEB_FACES
SHELL_END_LOAD
SHELL_END_FIX
SIDE_SHELL_X_NEG
SIDE_SHELL_X_POS
```

### 当前开放项

- Shell—UHPC 界面历史上存在 Contact/Tie 分支；
- 当前 Standard canonical 采用接触，后续不得按“哪个源模型多”裁决；
- 需依据物理界面、反力传递、滑移/开闭和结果敏感性确定唯一正式合同。

## 4.2 UHPC：`c-c`

### 结构地位

```text
GLOBAL_CORE_PART=YES
BH_FAMILY_INSTANCE=YES
PBL_EMBEDDED_HOST=YES
```

### 已恢复几何锚点

早期 T120 精确配方：

```text
Cells=8
Faces=36
Edges=54
Vertices=27
BBox=(-796,-21,0) to (796,21,3000)
```

### 材料与网格

```text
Material=UC141
Density=2.5e-09
Elastic=(43400,0.3)
CDP=(36,0.1,1.16,0.6667,1e-5)
CompressionHardeningRows=30
TensionStiffeningRows=23
CompressionDamageRows=30
TensionDamageRows=23
ElementFamily=C3D8R
```

BH032 canonical 中 UHPC 网格为约 51,200 个 C3D8R 单元。

### 语义区域

```text
UHPC_END_LOAD_NEGY
UHPC_END_LOAD_POSY
UHPC_END_FIX_NEGY
UHPC_END_FIX_POSY
UHPC_INTERFACE_X_NEG
UHPC_INTERFACE_X_POS
UHPC_INTERFACE_Y_NEG
UHPC_INTERFACE_Y_POS
UHPC_HOST
```

### 参数化输入

```text
tc
fc
Ec
Poisson ratio
compression curve
tension softening/fracture energy
compression/tension damage
CDP angle/eccentricity/fb0-fc0/Kc/viscosity
mesh size
host tolerance
```

### 当前开放项

- 任意 UHPC 等级 Schema 仍需完整数据合法性校验；
- Standard 黏性参数需做敏感性；
- Explicit 兼容性尚未闭合；
- 断裂能/位移型软化必须与单元特征长度和 Abaqus 输入定义一致。

## 4.3 销轴—钢壳连接器：`Part-25`

### 结构地位

```text
GLOBAL_CORE_PART=YES
REAL_SPECIMEN_SUPPORT_COMPONENT=YES
DELETE_FROM_GLOBAL_ARCHITECTURE=NO
BH_FAMILY_INSTANCE=NO
```

### 物理含义

`Part-25` 是非加载边销轴简支构造中的叉形连接器/吊耳，不是无用加载附件。其作用是：

- 与钢壳连接；
- 容纳 `Part-27` 销轴；
- 把销轴正、负支反力传入试件；
- 支持不同位置出现相反支反力而不脱空。

### 已恢复几何锚点

```text
Cells=16
Faces=79
Edges=125
Vertices=62
BBox=(-175,-80,0) to (155,80,20)
```

### 完整机制实例与接口

```text
InstanceCount=12
ConnectorToSteelTies=36
TiePerConnector=3
HoleWallRegion=CONNECTOR_HOLE_WALL
Back/Lower/UpperRegions=
CONNECTOR_TIE_BACK
CONNECTOR_TIE_LOWER
CONNECTOR_TIE_UPPER
```

### 参数化输入

```text
connector width
plate thickness
fork spacing
hole radius
edge distance
steel-shell inset
support station positions
orientation
mesh size
tie semantic regions
```

### 当前开放项

- 不应仅从历史 Part 尺寸硬编码所有 B；
- 连接器位置应由板宽、非加载边位置和销轴站位派生；
- 正式设计中需核验孔壁接触、局部承压、连接器刚度和钢壳局部传力。

## 4.4 销轴：`Part-27`

### 结构地位

```text
GLOBAL_CORE_PART=YES
REAL_NONLOADED_EDGE_SUPPORT=YES
BH_FAMILY_INSTANCE=NO
```

### 已恢复几何锚点

```text
Cells=8
Faces=28
Edges=34
Vertices=15
BBox=(-25,-130,-25) to (25,130,25)
Axis=Global Z
InstanceCount=12
```

### 接触与边界

```text
PinHoleContacts=12
Contact=frictionless finite sliding
CompleteEndFacesPerPin=2
EndFaceCouplings=24
CenterReferencePoints=24
RPEncastreBCs=24
CouplingDOF=1-6
```

### 参数化输入

```text
pin radius
pin length
station count
station coordinates
plate-edge offset
contact clearance
end-face RP position
mesh size
```

### 可复用规则

- 实例位置以 canonical blueprint/参数派生坐标为权威；
- API 变换微小浮点差异不应被误判为几何失败；
- 销轴端面必须整体 Coupling 到中心 RP，再由 RP Encastre；
- 不能用单一方向约束替代真实销轴两端固定机制。

## 4.5 GS：`GS_SHELL_PART_V23`

### 结构地位

```text
GLOBAL_CORE_PART=YES
BH_FAMILY_INSTANCE_COUNT=2
CURRENT_PRIMARY_PHYSICS_BLOCKER=YES
```

### 源 T120 拓扑锚点

```text
Nodes=2313
S4R Elements=2048
Faces=4
Midline/partition structure generated after BaseShell
```

BH 参数族缩小 GS：

```text
Nodes=369
Elements=320
MidlineNodes=41
```

二者尺寸不同，不得仅按节点数或 Part 名称比较对错。

### 截面合同

```text
SectionType=GeneralStiffnessSection
StiffnessTerms=21
MaterialOrientation=REQUIRED
```

历史 T120 记录的 21 项矩阵可作为回归锚点，但正式参数化 GS 应从六类物理刚度和修正系数重建并验证：

- 单位；
- 对称性；
- 正定/半正定性；
- 独立 GS 单元算例；
- T120/T360 精度差异。

### 正式 RP—GS 合同

```text
ControlPoint=RP
Surface/Region=GS_MIDLINE
CouplingType=KINEMATIC
U1=ON
U2=ON
U3=ON
UR1=OFF
UR2=ON
UR3=ON
InfluenceRadius=WHOLE_SURFACE
LocalCsys=None
```

### GS—试件合同

```text
4 GS—UHPC ties
GS_TIE_NEGY
GS_TIE_POSY
No extra GS—steel tie by default
```

### 当前问题

R57 输入中 Coupling 关键字存在且指向 41 个正确中线节点，但 ODB 显示：

```text
RP moved
GS nodes did not move
UHPC did not move
reaction approximately zero
```

所以当前不能继续“换 Set 名称”或“增加 Tie”式试错。必须先完成节点—约束图和求解器约束执行审计。

---

# 5. 当前正式相互作用与约束架构

## 5.1 完整五部件机制模型

| 机制 | 数量 | 正式地位 |
|---|---:|---|
| 钢壳—UHPC 四面界面 | 4 | Contact/Tie 物理合同仍需唯一裁决；当前 canonical Standard 使用接触 |
| 销轴—孔壁接触 | 12 | 保留 |
| Part-25—钢壳 Tie | 36 | 保留并做 tied-node 审计 |
| PBL—UHPC Embedded | 1 | 保留；选区必须几何化 |
| GS—UHPC Tie | 4 | 正式源合同 |
| GS—钢壳端 Tie | 0 或 2（历史分支） | 当前正式源合同为 0；2 道仅历史/诊断 |
| RP—GS Coupling | 2 | 五自由度正式合同 |
| 销轴端面—RP Coupling | 24 | 保留 |
| 销轴端 RP Encastre | 24 BC | 保留 |

## 5.2 V3R2 仓库计数闭合

```text
Interactions=16
Constraints=69
ReferencePoints=26
AssemblySets=26
BoundaryConditions=27
```

69 个 Constraint 的完整五部件分解为：

```text
36 connector-shell ties
1 PBL embedded
4 GS-UHPC ties
2 GS-steel end ties（该 canonical 历史分支）
2 RP-GS couplings
24 pin-end couplings
=69
```

注意：仓库计数可以闭合，但某个历史 canonical 中存在 2 个 GS—钢壳 Tie，不意味着其应继续作为 R57 后正式物理合同。对象计数与最终物理选型必须分开。

---

# 6. 合并、降级与删除清单

下表中的“删除”指从**当前有效工程基线**删除，不删除磁盘历史文件。

| 历史内容 | 当前处置 | 原因 |
|---|---|---|
| DB / DB-Jiao 精确复刻 | 删除出正式主线；历史归档保留 | 不是 UCFT 本体 |
| Stage-1B 六 Part/30 实例持续复刻路线 | 降级为历史方法分支 | 已被 REV6 五部件重置取代 |
| Module-6 Native load source 未闭合 | 删除其当前阻断地位 | 后续 canonical/writeInput/Data Check 已越过 |
| R10 空白 `*KINEMATIC`=无 DOF | 删除为错误结论 | R11 确认默认 1—6 DOF |
| R14 PBL 越界=需要显式开孔 | 删除为错误归因 | 根因是 Embedded 选区越过 host |
| PBL 开孔/无孔冲突=Stage-1 硬阻断 | 删除 | 当前 Abaqus 实现明确采用无显式孔；真实构造概念另列模型边界 |
| R49 全六自由度 Coupling | 降级为诊断分支 | 不符合源 GS 五自由度合同 |
| R51 perimeter Tie | 降级为诊断分支 | 未形成正式源合同，不能传播 |
| “R57D2 仅有脚本、结果完全未知” | 修正 | 锁定历史问题总汇已给出 41/41 完全一致结论 |
| “_PickedSet 名称导致 Coupling 失效” | 删除 | 节点成员与命名中线完全一致 |
| “BH032 状态未知” | 删除 | 受控停止审计已闭合 |
| “BH032 solver 失败” | 删除 | 无 solver Fatal；由外部 terminate 请求停止 |
| “BH032 可直接作为正式完整结果” | 删除 | 仅至 4.307 mm，峰前，无峰后 |
| “Data Check 后打印 TypeError=Data Check 失败” | 删除 | 输出格式层错误 |
| TIEDSTATUS `other=100`=Tie 失败 | 删除 | 后处理数据类型解析错误；dat 证据优先 |
| solver_diagnostics 跨块关联 263 not tied | 删除 | 日志块关联错误 |
| 浏览器/附件恢复过程 | 不进入工程基线 | 与 Abaqus 物理和参数化合同无关 |
| 重复脚本、重复汇总、无新增证据的 REV | 合并为失败—修复规则 | 降低噪声与上下文成本 |

---

# 7. 当前仍有效的失败—修复规则

1. **R2019x repository/region 类型必须以运行时真实类型为准。**
2. **几何 Set/Surface 必须使用 Abaqus 原生数组，不传普通 Python tuple。**
3. **GS 先创建单一闭合壳，再做分区。**
4. **网格种子选择必须返回原生 EdgeArray。**
5. **不能按 dictionary iteration 顺序比较 Part 名称集合。**
6. **材料密度是 Explicit Data Check 的必要条件。**
7. **Embedded 选区必须排除与 forbidden exterior nodes 相交的元素。**
8. **Warning 必须按完整块和对象上下文解析。**
9. **Data Check、短时 Explicit、完整 Standard 是三个不同验收层级。**
10. **不能通过增加 Tie/BC/Coupling 解决未知载荷路径。**
11. **同名或 `_PickedSet` 不是有效性判据，节点成员和输入约束方程才是。**
12. **技术收敛与批量经济性必须分别评价。**

---

# 8. 当前有效参数族状态

```text
Verified B/H values=
5
10
20
32
50
75
100

H=50 mm
L/B=2.0
Target U3=15 mm
```

BH 分支共同边界：

```text
Nonloaded basic edges U2=0
Part-25 absent
Part-27 absent
GS at load and fixed ends
```

当前不能声称：

```text
EIGHT_CASES_FULLY_DEFINED
ALL_SEVEN_CASES_FULL_STATIC_PASS
BH032_FULL_PATH_PASS
EXPLICIT_ROUTE_READY
```

当前可以声称：

```text
SEVEN_CASE_PARAMETER_VALUES_RECOVERED=YES
BH032_PREPEAK_STANDARD_EVIDENCE_VALID=YES
BH032_STANDARD_BATCH_ECONOMICS_FAIL=YES
GS_LOAD_PATH_DIAGNOSTIC_REQUIRED=YES
```

---

# 9. 当前真正阻断项与非阻断项

## 9.1 硬阻断

### A. GS—RP—UHPC 载荷路径未闭合

```text
R57:
RP moves
GS midline does not move
UHPC end does not move
reaction near zero
```

在该问题解决前，任何短时 Explicit “完成”都不能视为载荷路径通过。

### B. 正式批量求解路线未选定

- Standard：技术上继续收敛，但速度不符合一小时/模型预算；
- Explicit：pre-job 审计仍为 NO_GO，多个物理与数值合同未闭合。

## 9.2 配置缺口

```text
EIGHTH_CASE_DEFINITION=UNRESOLVED
```

如果当前 Goal 实际只要求七个 B/H，则应将“8-case”表述更正为 7-case；若确有第八组，必须从配置文件恢复，不能猜。

## 9.3 非阻断

以下事项不再阻断当前无孔 Abaqus 参数化主线：

```text
PBL physical perforation concept
DB/DB-Jiao topology
Native canonical load source chain
R51 perimeter Tie branch
R57 set naming
BH032 stopped-job status
```

---

# 10. 下一步唯一校验路线

## Gate 1：GS 约束执行法证，不重建模型

对既有 R57/BH005 模型执行只读或最小复制诊断，必须输出：

```text
Coupling node set
Tie secondary/main node sets
BC node sets
MPC/Equation/RigidBody/Embedded node sets
All pairwise intersections
Constraint degree count per node
Input-file generated coupling equations
dat/msg ignored/removed/redundant/overconstraint records
RP and GS U1/U2/U3/UR1/UR2/UR3
RP and GS RF/RM
GS section orientation and local axes
```

只有定位到一个可证伪的首要根因后，才允许做单一修正。

## Gate 2：BH005 0.1 s 载荷路径回归

通过标准至少包括：

```text
Job completes
RP reaches prescribed short displacement
GS midline follows RP within tolerance
UHPC end transfer ratio >= 0.50
Nonzero reaction
No excessive rotation
No invalid constraint removal
```

Explicit 仍只用于机制诊断。

## Gate 3：代表模型传播

```text
BH005
→ BH032
→ BH100
```

三者均通过载荷路径后，才传播到其余 B/H。

## Gate 4：求解路线经济性决策

并行比较：

### Standard 优化分支

- 增量策略；
- 接触控制；
- CDP 黏性敏感性；
- 自动稳定；
- 输出频率；
- 网格和局部细化；
- 允许的模型时间预算。

### Explicit 合法化分支

- R2019x CDP 合同；
- 接触等价映射；
- 稳定时间增量；
- hourglass/bulk viscosity；
- 局部或全局质量缩放；
- 动能/内能、反力和惯性门禁；
- 20/30 domain 实测效率。

不能仅因 Standard 慢就直接升级 Explicit。

## Gate 5：正式参数批次

只有求解器和载荷路径均闭合后：

```text
7 个已定义 B/H
→ 统一 canonical 构建
→ Data Check
→ 启动门禁
→ 完整 15 mm
→ 峰值及峰后
→ 自动后处理
→ 文件哈希与接受状态
```

---

# 11. 当前唯一启动块

后续 GPT/Codex 首先读取本文件并输出：

```text
CURRENT_BASELINE_RESTORED=YES

CURRENT_BASELINE_VERSION=
20260731_FIVE_CORE_PARTS_CONSOLIDATED

GLOBAL_CORE_PARTS=
c-s-shell
c-c
Part-25
Part-27
GS_SHELL_PART_V23

DB_AND_DB_JIAO=
DEPRECATED_GEOMETRY_REFERENCE_ONLY

CURRENT_PBL_IMPLEMENTATION=
NO_EXPLICIT_HOLE_GEOMETRY
EMBEDDED_PBL_WEBS

PBL_HOLE_CONFLICT_AS_BLOCKER=NO

BH032_STATUS=
CONTROLLED_EXTERNAL_STOP
LAST_CONVERGED_INCREMENT_175
U3_4P307153225_MM
RF3_6P976002_MN
PREPEAK_ONLY
TECHNICALLY_CONVERGING
BATCH_ECONOMICS_FAIL

R57_STATUS=
0P1S_COMPLETED
NO_EXCESS_ROTATION
RP_MOVED
GS_AND_UHPC_NOT_MOVED
LOAD_PATH_FAIL

R57D2_STATUS=
PICKEDSET_EQUALS_NAMED_MIDLINE
SET_NAME_NOT_ROOT_CAUSE

CURRENT_PRIMARY_BLOCKER=
GS_ACTIVE_COUPLING_LOAD_TRANSFER_MISSING

NEXT_AUTHORIZED_ACTION=
GS_CONSTRAINT_GRAPH_AND_SOLVER_ENFORCEMENT_FORENSIC

RESTART_FROM_ZERO=NO
MODEL_REBUILD_AUTHORIZED=NO
DUPLICATE_JOB_SUBMISSION_AUTHORIZED=NO
```

---

# 12. 最终冻结块

```text
CURRENT_BASELINE_VERSION=
20260731_FIVE_CORE_PARTS_CONSOLIDATED_R58_PRECHECK

PARAMETRIC_HISTORY_RECOVERED=YES
DUPLICATE_HISTORY_MERGED=YES
USELESS_ACTIVE_BRANCHES_REMOVED=YES
RAW_HISTORY_FILES_DELETED=NO

FIVE_CORE_PART_ARCHITECTURE_LOCKED=YES
STEEL_SHELL_PBL_LOCKED=YES
UHPC_LOCKED=YES
PART25_LOCKED=YES
PART27_LOCKED=YES
GS_LOCKED=YES

T120_R12_CANONICAL_IDENTITY=VERIFIED
PBL_REPAIR_V3_DATACHECK=PASS_WITH_WARNINGS
V3R2_R34_DATACHECK=PASS
SEVEN_BH_VALUES_VERIFIED=YES

PBL_CURRENT_EXPLICIT_HOLES=NO
PBL_HOLE_CONFLICT_CURRENT_BLOCKER=NO

R51_PERIMETER_TIE=DIAGNOSTIC_ONLY
R49_ALL6_COUPLING=DIAGNOSTIC_ONLY

R57_EXCESS_ROTATION=RESOLVED_IN_SOURCE5DOF_BRANCH
R57_LOAD_TRANSFER=FAILED
R57_SET_NAME_ROOT_CAUSE=REJECTED

BH032_FULL_JOB=CAN_BH032_FULL_A01
BH032_STOP_TYPE=CONTROLLED_EXTERNAL_REQUEST
BH032_LAST_CONVERGED_INCREMENT=175
BH032_LAST_U3_MM=4.307153225
BH032_LAST_RF3_N=6976002
BH032_RESULT_SCOPE=VALID_PREPEAK_ONLY
BH032_FULL_PATH_PASS=NO
BH032_BATCH_SUITABILITY=FAIL

EXPLICIT_PREJOB_STATUS=NO_GO_PENDING_BLOCKERS

CURRENT_PRIMARY_BLOCKER=
GS_RP_COUPLING_ACTIVE_LOAD_TRANSFER_MISSING

CURRENT_SECONDARY_GAP=
EIGHTH_CASE_DEFINITION_UNRESOLVED

NEXT_ACTION=
READ_ONLY_GS_CONSTRAINT_GRAPH_AND_SOLVER_ENFORCEMENT_AUDIT
THEN_SINGLE_CAUSE_PATCH
THEN_BH005_SHORT_LOADPATH_REGRESSION

RESTART_FROM_ZERO=NO
MODEL_REBUILD_AUTHORIZED=NO
DUPLICATE_BH032_SUBMISSION_AUTHORIZED=NO
```

---

# 13. 来源文件指纹

| 文件 | 大小（bytes） | SHA-256 |
|---|---:|---|
| `UCFT_Abaqus参数化重建_当前唯一工程基线_R57后_自主Goal暂停_PBL冲突_20260731.md` | 15993 | `3095296d54c1859da9999b2e513a267de91a383d2590bfdd6393393260e7e7ed` |
| `UCFT_Abaqus参数化重建_完整阶段成果总汇_Module1-Module5通过_Module6_PartB通过_LoadOutput来源链停点_20260723(1).md` | 128003 | `854bce08e97d024e6c4c486ac08cb8850340cd621e61bca711ee4df1acfcf27a` |
| `Abaqus 收敛优化方案.txt` | 6500 | `6742b611f819d43f38449e0c70de8df49ef4b3f664e8c5c6e1ce1d62f5325ebb` |
| `UCFT_REV51R1_DataCheck已完成后审计格式错误_同库继续BH005短时显式验证并锁定后续完整静力路线合同_REV51R2_20260729(1).md` | 5432 | `bcd447b26b6cc7ea07b39d79b6305143520824af5a97ffddfe62dd3871841193` |
| `UCFT_Abaqus_Engineering_Baseline_v1.md` | 10585 | `394e49cd0ea7f64e34937848cc066d0cd0c400ccba26b410b8c04ec3532453e3` |
| `CAN_BH032_FULL_A01_STOP_AUDIT.zip` | 65384 | `614027524e806108cedf24fee5e5369ee523e1e6cb6c3e32cf0df7648d764c81` |


补充说明：

- `CAN_BH032_FULL_A01_STOP_AUDIT.zip` 的停止总结、最后收敛状态和 Explicit pre-job 审计已用于修正 BH032 状态。
- R57D2 的“41/41 完全一致”结论来自已锁定历史问题总汇；本轮未直接重新打开原始 R57D2 输出报告，因此保留该来源边界。
- 本文件生成后，应作为后续工程续接的第一读取文件；较早基线保留作历史证据，但不再作为当前状态主入口。

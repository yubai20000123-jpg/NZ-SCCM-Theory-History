# 2026-07-22 最新增量锁定：Part-B 前置探针 revision 4 安全失败，revision 5 已生成

> 本节优先级高于下文所有较早状态。上传日志包含多个连续运行块；当前最新有效运行块为 revision 4。

## A. revision 4 的运行结果

```text
SCRIPT_NAME=
UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV4.py

SCRIPT_REVISION=4
```

revision 4 已通过：

```text
EXACT_TARGET_VALIDATION=PASS
CANONICAL_T360_INPUT_SHA256_MATCH=YES
PART_B_INVENTORY_LOCK_CONTRACT=YES

ALL_CONSTRAINT_RUNTIME_TYPES_SUPPORTED=YES
ALL_CONSTRAINT_REGION_TUPLES_VALID=YES
ALL_CONSTRAINT_NAMES_MATCH_KEYS=YES
CONSTRAINT_TYPE_SPECIFIC_MEMBER_CONTRACT=YES
```

Interaction 公共成员读取也已推进并正向证明：

```text
SurfaceToSurfaceStd.name=可读取
SurfaceToSurfaceStd.master=可读取
SurfaceToSurfaceStd.slave=可读取
SurfaceToSurfaceStd.sliding=可读取
SurfaceToSurfaceStd.suppressed=可读取

createStepName=不可直接读取，已转源证据
interactionProperty=不可直接读取，已转 *CONTACT PAIR 源证据
```

唯一停止点：

```text
FAILED_STAGE=READ_SURFACE_TO_SURFACE_STD_MEMBERS

FAILED_MEMBER_NAME=
enforcement;thickness;contactControls;tied;
adjustMethod;adjustTolerance;initialClearance

FAILED_OBJECT_TYPE=SurfaceToSurfaceStd
FAILED_MODEL_NAME=Buckle-Test-T120-0707
FAILED_OBJECT_KEY=CP-1-c-s-shell-1-c-c-3

AttributeError:
'SurfaceToSurfaceStd' object has no attribute 'contactControls'
```

根据函数实际读取顺序：

```text
enforcement
thickness
contactControls
tied
adjustMethod
adjustTolerance
initialClearance
```

revision 4 已正向证明：

```text
enforcement=可读取
thickness=可读取
contactControls=不可直接读取

tied、adjustMethod、adjustTolerance、initialClearance
尚未由本次运行到达，不能据此判定
```

只读安全：

```text
MODEL_NAMES_UNCHANGED=YES
JOB_NAMES_UNCHANGED=YES
JOB_REPOSITORY_UNCHANGED=YES
MDB_PATH_NAME_UNCHANGED=YES
WORKING_DIRECTORY_UNCHANGED=YES
AUDITED_MODEL_AND_ASSEMBLY_REPOSITORIES_UNCHANGED=YES
CANONICAL_T360_INPUT_FILE_UNCHANGED=YES

READ_ONLY_INVARIANTS=PASS
READ_ONLY_INVARIANTS_AFTER_FAILURE=PASS
SCRIPT_END=NORMAL_AFTER_READ_FAILURE
```

正式结论：

```text
PART_B_PREFLIGHT_REVISION_4=
FAILED_SAFE_AT_R2019X_SURFACETOSURFACESTD_CONTACTCONTROLS

MODEL_FAILURE_INFERRED=NO
INTERACTION_DEFINITION_FAILURE_INFERRED=NO
CONTACT_CONTROLS_ABSENCE_IN_SOURCE_INFERRED=NO
```

目标 R2019x 运行时只证明：

```text
SurfaceToSurfaceStd.contactControls
direct member available=NO
```

并不证明模型中不存在接触控制定义。其来源合同延后到现有 KeywordBlock 或 canonical input。

## B. revision 5

已生成：

```text
UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV5.py

SCRIPT_REVISION=5

SHA256=
6cd9a4e18e1ddc59a89755e1416b27bdc262ae2daeff0fcd28453e1c34a3d5f5
```

revision 5 仅修正已证实的运行时不适用项：

```text
从 SurfaceToSurfaceStd 直接成员读取中删除：
object_value.contactControls
```

继续读取：

```text
enforcement
thickness
tied
adjustMethod
adjustTolerance
initialClearance
```

并明确输出：

```text
CONTACT_CONTROLS_DIRECT_MEMBER_AVAILABLE=NO
CONTACT_CONTROLS_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO
CONTACT_CONTROLS_SOURCE_ROUTE=
DEFERRED_TO_KEYWORDBLOCK_OR_CANONICAL_INPUT
```

Explicit 的 `object_value.contactControls` 尚无目标运行时证据，因此 revision 5 不擅自删除，继续等待实际运行结果。

静态审计：

```text
ASCII_ONLY=PASS
PYTHON_3_AST_PARSE=PASS
PYTHON_3_COMPILE=PASS
PY_COMPILE_TO_TMP=PASS
PYTHON_2_7_COMPATIBILITY_REVIEW=MANUAL_PASS

FUNCTION_COUNT=41
UNUSED_FUNCTION_COUNT=0
PYTHON_3_ONLY_AST_NODE_COUNT=0
ATTRIBUTE_ASSIGNMENT_COUNT=0
FORBIDDEN_TOKEN_COUNT=0
FILE_WRITE_MODE_TOKEN_COUNT=0

audit_std_interaction scope:
STD_CONTACTCONTROLS_ATTRIBUTE_READ_COUNT=0
STD_ENFORCEMENT_ATTRIBUTE_READ_COUNT=1
STD_THICKNESS_ATTRIBUTE_READ_COUNT=1
STD_TIED_ATTRIBUTE_READ_COUNT=1
STD_ADJUSTMETHOD_ATTRIBUTE_READ_COUNT=1
STD_ADJUSTTOLERANCE_ATTRIBUTE_READ_COUNT=1
STD_INITIALCLEARANCE_ATTRIBUTE_READ_COUNT=1

audit_exp_interaction scope:
EXP_CONTACTCONTROLS_ATTRIBUTE_READ_COUNT=1

EXACT_RUNTIME_FAILURE_ONLY_CORRECTED=YES
EXP_CONTACTCONTROLS_UNTOUCHED_PENDING_RUNTIME_EVIDENCE=YES
```

当前唯一下一步：

```text
RUN_UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV5
```

仍未授权：

```text
PART_B_MAIN_AUDIT_GENERATION=NO
MODULE_6_MAIN_SCRIPT_GENERATION=NO
SOURCE_FREEZE_PASS=False
STAGE1_BUILD_AUTHORIZED_NOW=False
```

---

# 2026-07-22 最新增量锁定：Part-B 前置探针 revision 3 安全失败，revision 4 已生成

> 本节优先级高于下文所有较早状态。上传日志包含连续的 revision 2 与 revision 3 两个运行块；本节只把第二个、即 revision 3 运行块作为最新结果。

## A. revision 3 的运行结果

```text
SCRIPT_NAME=
UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV3.py

SCRIPT_REVISION=3
```

revision 3 已再次通过：

```text
EXACT_TARGET_VALIDATION=PASS
CANONICAL_T360_INPUT_SHA256_MATCH=YES
PART_B_INVENTORY_LOCK_CONTRACT=YES

ALL_CONSTRAINT_RUNTIME_TYPES_SUPPORTED=YES
ALL_CONSTRAINT_REGION_TUPLES_VALID=YES
ALL_CONSTRAINT_NAMES_MATCH_KEYS=YES
CONSTRAINT_TYPE_SPECIFIC_MEMBER_CONTRACT=YES
```

唯一停止点：

```text
FAILED_STAGE=READ_COMMON_INTERACTION_MEMBERS

FAILED_MEMBER_NAME=
name;master;slave;sliding;interactionProperty;suppressed

FAILED_OBJECT_TYPE=SurfaceToSurfaceStd
FAILED_MODEL_NAME=Buckle-Test-T120-0707
FAILED_OBJECT_KEY=CP-1-c-s-shell-1-c-c-3

AttributeError:
'SurfaceToSurfaceStd' object has no attribute 'interactionProperty'
```

由于读取顺序为：

```text
name
master
slave
sliding
interactionProperty
suppressed
```

本次运行已经正向证明：

```text
name=可读取
master=可读取
slave=可读取
sliding=可读取
interactionProperty=不可直接读取
suppressed=尚未到达，不能据此判定
```

只读安全：

```text
MODEL_NAMES_UNCHANGED=YES
JOB_NAMES_UNCHANGED=YES
JOB_REPOSITORY_UNCHANGED=YES
MDB_PATH_NAME_UNCHANGED=YES
WORKING_DIRECTORY_UNCHANGED=YES
AUDITED_MODEL_AND_ASSEMBLY_REPOSITORIES_UNCHANGED=YES
CANONICAL_T360_INPUT_FILE_UNCHANGED=YES

READ_ONLY_INVARIANTS=PASS
READ_ONLY_INVARIANTS_AFTER_FAILURE=PASS
SCRIPT_END=NORMAL_AFTER_READ_FAILURE
```

正式结论：

```text
PART_B_PREFLIGHT_REVISION_3=
FAILED_SAFE_AT_R2019X_SURFACETOSURFACESTD_INTERACTIONPROPERTY

MODEL_FAILURE_INFERRED=NO
INTERACTION_DEFINITION_FAILURE_INFERRED=NO
CONTACT_PROPERTY_LINK_FAILURE_INFERRED=NO
```

目标 R2019x 运行时证明：

```text
SurfaceToSurfaceStd.interactionProperty
direct member available=NO
```

但 ContactProperty 链接不能因此丢失。其权威恢复路线改为：

```text
*CONTACT PAIR, INTERACTION=<property name>, ...
```

即从三个 KeywordBlock 和 T360 canonical input 的现有源文本恢复。

## B. revision 4

已生成：

```text
UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV4.py

SCRIPT_REVISION=4

SHA256=
01c269c79d05488e55e5808a9a502104992a6da697e33bb69350f92963432a90
```

revision 4 的直接成员修正：

```text
删除 object_value.interactionProperty 读取

继续读取：
name
master
slave
sliding
suppressed
```

ContactProperty 链接合同没有被取消，而是转移到源证据：

```text
1. 逐个识别 *CONTACT PAIR；
2. 从关键词行解析 INTERACTION=<property name>；
3. 与对应模型 model.interactionProperties.keys() 精确匹配；
4. 输出每一项 property name 和 resolve 状态；
5. 任一源引用缺失或无法解析，前置探针不得通过。
```

新增门禁：

```text
SOURCE_CONTACT_PAIR_PROPERTY_LINK_CONTRACT
MODEL_CONTACT_PAIR_PROPERTY_LINK_CONTRACT
UNRESOLVED_CONTACT_PAIR_PROPERTY_REFERENCE_COUNT
```

静态审计：

```text
ASCII_ONLY=PASS
PYTHON_3_AST_PARSE=PASS
PYTHON_3_COMPILE=PASS
PY_COMPILE_TO_TMP=PASS
PYTHON_2_7_COMPATIBILITY_REVIEW=MANUAL_PASS

FUNCTION_COUNT=41
UNUSED_FUNCTION_COUNT=0
PYTHON_3_ONLY_AST_NODE_COUNT=0
ATTRIBUTE_ASSIGNMENT_COUNT=0
FORBIDDEN_TOKEN_COUNT=0
FILE_WRITE_MODE_TOKEN_COUNT=0

INTERACTION_CREATESTEPNAME_ATTRIBUTE_READ_COUNT=0
INTERACTION_PROPERTY_ATTRIBUTE_READ_COUNT=0
COUPLING_ALPHA_ATTRIBUTE_READ_COUNT=0

SOURCE_CONTACT_PAIR_PROPERTY_HELPER_COUNT=1
SOURCE_PROPERTY_LINK_CONTRACT_TOKEN_COUNT=2
DIRECT_PROPERTY_SIGNATURE_INDEX_TOKEN_COUNT=0

EXACT_RUNTIME_FAILURE_ONLY_CORRECTED=YES
PROPERTY_LINK_EVIDENCE_ROUTE_PRESERVED=YES
```

当前唯一下一步：

```text
RUN_UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV4
```

仍未授权：

```text
PART_B_MAIN_AUDIT_GENERATION=NO
MODULE_6_MAIN_SCRIPT_GENERATION=NO
SOURCE_FREEZE_PASS=False
STAGE1_BUILD_AUTHORIZED_NOW=False
```

---

# 2026-07-22 最新增量锁定：Part-B 前置探针 revision 2 安全失败，revision 3 已生成

> 本节优先级高于下文所有较早状态。下文中“Part-B 前置探针 revision 2 待运行”的表述已经失效。

## A. revision 2 的运行结果

```text
SCRIPT_NAME=
UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV2.py

SCRIPT_REVISION=2
```

已通过：

```text
EXACT_TARGET_VALIDATION=PASS
CANONICAL_T360_INPUT_SHA256_MATCH=YES
PART_B_INVENTORY_LOCK_CONTRACT=YES

ALL_CONSTRAINT_RUNTIME_TYPES_SUPPORTED=YES
ALL_CONSTRAINT_REGION_TUPLES_VALID=YES
ALL_CONSTRAINT_NAMES_MATCH_KEYS=YES
CONSTRAINT_TYPE_SPECIFIC_MEMBER_CONTRACT=YES
```

四个模型的 Constraint 已全部完成读取。锁定的典型事实包括：

```text
Native Coupling:
KINEMATIC
WHOLE_SURFACE
U1/U2/U3/UR1/UR2/UR3=ON

Analysis Coupling:
KINEMATIC
WHOLE_SURFACE
U1/U2/U3=ON
UR1=OFF
UR2/UR3=ON

EmbeddedRegion:
weightFactorTolerance=1e-06
toleranceMethod=BOTH
absoluteTolerance=0.0
fractionalTolerance=0.05

Analysis GS end Tie:
adjust=OFF
positionToleranceMethod=COMPUTED
tieRotations=ON
constraintEnforcement=SURFACE_TO_SURFACE
thickness=ON
```

唯一停止点：

```text
FAILED_STAGE=READ_COMMON_INTERACTION_MEMBERS
FAILED_MEMBER_NAME=
name;createStepName;master;slave;sliding;
interactionProperty;suppressed

FAILED_OBJECT_TYPE=SurfaceToSurfaceStd
FAILED_MODEL_NAME=Buckle-Test-T120-0707
FAILED_OBJECT_KEY=CP-1-c-s-shell-1-c-c-3

AttributeError:
'SurfaceToSurfaceStd' object has no attribute 'createStepName'
```

只读安全：

```text
MODEL_NAMES_UNCHANGED=YES
JOB_NAMES_UNCHANGED=YES
JOB_REPOSITORY_UNCHANGED=YES
MDB_PATH_NAME_UNCHANGED=YES
WORKING_DIRECTORY_UNCHANGED=YES
AUDITED_MODEL_AND_ASSEMBLY_REPOSITORIES_UNCHANGED=YES
CANONICAL_T360_INPUT_FILE_UNCHANGED=YES

READ_ONLY_INVARIANTS=PASS
READ_ONLY_INVARIANTS_AFTER_FAILURE=PASS
SCRIPT_END=NORMAL_AFTER_READ_FAILURE
```

正式判定：

```text
PART_B_PREFLIGHT_REVISION_2=
FAILED_SAFE_AT_R2019X_SURFACETOSURFACESTD_CREATESTEPNAME

MODEL_FAILURE_INFERRED=NO
INTERACTION_FAILURE_INFERRED=NO
REGION_FAILURE_INFERRED=NO
CONTACT_PROPERTY_FAILURE_INFERRED=NO
```

目标 R2019x 运行时证明：

```text
SurfaceToSurfaceStd.createStepName direct member available=NO
```

该成员值不得通过异常轮询或跨版本文档猜测补齐；后续创建步归属只能从现有 KeywordBlock 或 canonical input 源路线恢复。

## B. revision 3

已生成：

```text
UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV3.py

SCRIPT_REVISION=3

SHA256=
5a04ce78dd3b5a4435f3bb085c09aa32ad57a6e8c4fed7271140f0dfd4aecbca
```

revision 3 只修正已证实的运行时不适用项：

```text
删除 object_value.createStepName 读取

保留：
name
master
slave
sliding
interactionProperty
suppressed

创建步归属标记为：
DEFERRED_TO_KEYWORDBLOCK_OR_CANONICAL_INPUT
```

由于公共签名移除了 `createStepName`，InteractionProperty 链接索引已从：

```text
common_signature[5]
```

调整为：

```text
common_signature[4]
```

静态审计：

```text
ASCII_ONLY=PASS
PYTHON_3_AST_PARSE=PASS
PYTHON_3_COMPILE=PASS
PY_COMPILE_TO_TMP=PASS
PYTHON_2_7_COMPATIBILITY_REVIEW=MANUAL_PASS

FUNCTION_COUNT=40
UNUSED_FUNCTION_COUNT=0
PYTHON_3_ONLY_AST_NODE_COUNT=0
ATTRIBUTE_ASSIGNMENT_COUNT=0
FORBIDDEN_TOKEN_COUNT=0
FILE_WRITE_MODE_TOKEN_COUNT=0

INTERACTION_CREATESTEPNAME_ATTRIBUTE_READ_COUNT=0
COUPLING_ALPHA_ATTRIBUTE_READ_COUNT=0
INTERACTION_PROPERTY_LINK_INDEX_4_COUNT=1
INTERACTION_PROPERTY_LINK_INDEX_5_COUNT=0
EXACT_RUNTIME_FAILURE_ONLY_CORRECTED=YES
```

当前唯一下一步：

```text
RUN_UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV3
```

仍未授权：

```text
PART_B_MAIN_AUDIT_GENERATION=NO
MODULE_6_MAIN_SCRIPT_GENERATION=NO
SOURCE_FREEZE_PASS=False
STAGE1_BUILD_AUTHORIZED_NOW=False
```

---

# 2026-07-22 最新增量锁定：Part-B 前置探针 revision 1 安全失败，revision 2 已生成

> 本节优先级高于下文所有较早状态。下文中“Part-B 前置探针 revision 1 待运行”的表述已经失效。

## A. revision 1 的运行结果

```text
SCRIPT_NAME=
UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE.py

SCRIPT_REVISION=1
```

前置门禁已通过：

```text
EXACT_CAE_PATH_MATCH=YES
CANONICAL_T360_INPUT_SHA256_MATCH=YES
PART_B_INVENTORY_LOCK_CONTRACT=YES
```

T120 Native 的 Tie 与 ShellSolidCoupling 已开始逐对象读取，已读取对象均满足：

```text
OBJECT_NAME_MATCHES_KEY=YES
REGION_TUPLE_CONTRACT=YES
```

唯一停止点：

```text
FAILED_STAGE=READ_COUPLING_TYPE_SPECIFIC_MEMBERS
FAILED_OBJECT_TYPE=Coupling
FAILED_MODEL_NAME=Buckle-Test-T120-0707
FAILED_OBJECT_KEY=Constraint-RP1

AttributeError:
'Coupling' object has no attribute 'alpha'
```

只读安全：

```text
MODEL_NAMES_UNCHANGED=YES
JOB_NAMES_UNCHANGED=YES
JOB_REPOSITORY_UNCHANGED=YES
MDB_PATH_NAME_UNCHANGED=YES
WORKING_DIRECTORY_UNCHANGED=YES
AUDITED_MODEL_AND_ASSEMBLY_REPOSITORIES_UNCHANGED=YES
CANONICAL_T360_INPUT_FILE_UNCHANGED=YES

READ_ONLY_INVARIANTS=PASS
READ_ONLY_INVARIANTS_AFTER_FAILURE=PASS
SCRIPT_END=NORMAL_AFTER_READ_FAILURE
```

正式结论：

```text
PART_B_PREFLIGHT_REVISION_1=
FAILED_SAFE_AT_R2019X_COUPLING_ALPHA

MODEL_FAILURE_INFERRED=NO
COUPLING_CONSTRAINT_FAILURE_INFERRED=NO
REGION_FAILURE_INFERRED=NO
```

目标 R2019x 运行时证明：

```text
Coupling.alpha direct member available=NO
```

该结果优先于跨版本文档或构造参数推测。

## B. revision 2

已生成：

```text
UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV2.py

SCRIPT_REVISION=2

SHA256=
0647a775a6fa03e29fb44528439993402e2e6818fbde32865e5ad7cdc9cfac28
```

revision 2 只修正已证实的运行时不适用项：

```text
删除 object_value.alpha 读取
保留 object_value.weightingMethod
保留 Coupling 其余直接成员
不更改任何其他 Constraint、Interaction、
ContactProperty 或来源关键词合同
```

静态审计：

```text
ASCII_ONLY=PASS
PYTHON_3_AST_PARSE=PASS
PYTHON_3_COMPILE=PASS
PY_COMPILE_TO_TMP=PASS
PYTHON_2_7_COMPATIBILITY_REVIEW=MANUAL_PASS

FUNCTION_COUNT=40
UNUSED_FUNCTION_COUNT=0
PYTHON_3_ONLY_AST_NODE_COUNT=0
ATTRIBUTE_ASSIGNMENT_COUNT=0
FORBIDDEN_TOKEN_COUNT=0
FILE_WRITE_MODE_TOKEN_COUNT=0

COUPLING_ALPHA_ATTRIBUTE_READ_COUNT=0
COUPLING_WEIGHTING_METHOD_ATTRIBUTE_READ_COUNT=1
EXACT_RUNTIME_FAILURE_ONLY_CORRECTED=YES
```

当前唯一下一步：

```text
RUN_UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV2
```

仍未授权：

```text
PART_B_MAIN_AUDIT_GENERATION=NO
MODULE_6_MAIN_SCRIPT_GENERATION=NO
SOURCE_FREEZE_PASS=False
STAGE1_BUILD_AUTHORIZED_NOW=False
```

---

# 2026-07-22 最新增量锁定：T360 Analysis 精确外部源提取审计已通过

> 本节优先级高于下文所有较早状态。下文中“T360 精确源提取待运行”的表述已经失效。

```text
MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_
EXTRACTION_AUDIT_REVISION_1=PASS

T360_INVENTORY_LOCK_CONTRACT=YES
EXACT_CANONICAL_SOURCE_EXTRACTION_CONTRACT=YES
MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_
REQUIRED_CONTRACTS_PASS=YES

MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_
GENERATION_AUTHORIZED=YES

MODULE_6_CONSTRAINT_INTERACTION_PART_B_
GENERATION_AUTHORIZED=YES

READ_ONLY_INVARIANTS_FINAL=PASS
SCRIPT_END=NORMAL
```

## A. Canonical source

```text
Job key:
Job_UCFT_T360_GS_EXPLICIT

Input:
C:\03SCI\abaqus-UCFT test\
Job_UCFT_T360_GS_EXPLICIT.inp

SHA256:
3468bc298654d681b94485ed0e9367e95a72825d98aaa3c3292cbdc8d78ce7d4
```

T120BASE 继续锁定为非 canonical alternate：

```text
Job_UCFT_T360_GS_EXPLICIT_T120BASE

SHA256:
f31727efb80e745c6b1fd0d6328916c3605e5706621cd27c46bdaa5eb08e1732

ALTERNATE_T120BASE_IS_CANONICAL_SOURCE=NO
```

## B. T360 Analysis 精确源定义

### 初始边界

```text
RP_FIX_GS:
U1,U2,U3,UR1,UR2,UR3 固定

RP_LOAD_GS:
U1,U2,UR1,UR2,UR3 固定
U3 未固定
```

另有 12 个非加载边缘节点集：

```text
NONLOADED_EDGE_FIXED_NSET_01
...
NONLOADED_EDGE_FIXED_NSET_12
```

每个节点集均固定 DOF 1—6。

### 初始缺陷

```text
*Imperfection,
file=Job_UCFT_T360_GS_BUCKLE,
step=1

mode=1
scale=4.125
```

### Explicit Step

```text
*Step, name=Step-1, nlgeom=YES
*Dynamic, Explicit
time period=5.0

*Fixed Mass Scaling, factor=500.

*Bulk Viscosity
0.06, 1.2
```

因此：

```text
T360_ANALYSIS_FIXED_MASS_SCALING_FACTOR=500
```

这不是 5000，但仍是显式固定质量缩放，后续必须纳入重建合同和物理合理性审查。

### 轴向位移

```text
*Boundary, amplitude=AMP-1
RP_LOAD_GS, 3, 3, 15.
```

Amplitude：

```text
AMP-1
SMOOTH STEP
0.,0. → 5.,1.
```

### 输出

```text
Field:
number interval=100

Node:
CF,RF,U

Element:
DAMAGEC,DAMAGESHR,DAMAGET,E,LE,NFORC,
PE,PEEQ,PEMAG,S,SF

History:
time interval=0.02

Energy:
ALLAE,ALLCW,ALLFD,ALLIE,ALLKE,
ALLMW,ALLPW,ALLSE,ALLVD,ALLWK,ETOTAL

RP_LOAD_GS:
U3,RF3

RP_FIX_GS:
U3,RF3
```

### 相互作用/约束关键词数量

Canonical 输入源：

```text
CONTACT PAIR=16
TIE=42
COUPLING=2
EMBEDDED ELEMENT=1
SURFACE INTERACTION=2
FRICTION=2
SURFACE BEHAVIOR=2
FIXED MASS SCALING=1
```

而 T360 Analysis MDB 仓库为：

```text
SurfaceToSurfaceExp=16
Tie=40
Coupling=2
EmbeddedRegion=1
ContactProperty=2
```

因此存在重要开放差异：

```text
CANONICAL_SOURCE_TIE_COUNT=42
MDB_TIE_OBJECT_COUNT=40
SOURCE_MINUS_MDB_TIE_COUNT=2
```

这两个 source-only Tie 不是自动错误，但必须在 Part-B 中通过名称、主从 Region 和来源注释精确识别。

## C. 已生成 Part-B 类型特有成员前置探针

```text
UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE.py

SCRIPT_REVISION=1

SHA256=
e570b89c980d3aef3e3f419c8a10df71aa23eafda15b2b1b0d9b03a3db8f52fe
```

探针范围：

```text
Tie
Coupling
EmbeddedRegion
ShellSolidCoupling

SurfaceToSurfaceStd
SurfaceToSurfaceExp

ContactProperty
NormalBehavior
ContactTangentialBehavior

四模型的来源关键词：
*TIE
*CONTACT PAIR
*COUPLING
*KINEMATIC
*EMBEDDED ELEMENT
*SHELL TO SOLID COUPLING
*SURFACE INTERACTION
*FRICTION
*SURFACE BEHAVIOR
```

探针将：

```text
1. 读取并校核类型特有直接成员；
2. 校核所有主从/控制点/嵌入/壳—实体 Region 五元组；
3. 校核 Interaction → ContactProperty 链接；
4. 读取法向和切向 ContactProperty 子对象；
5. 提取四个源路由中的关系关键词及前置注释；
6. 检查 Contact Pair 数量与 Interaction 仓库闭合；
7. 明确输出 T360 Analysis 的 2 个 source-only Tie；
8. 不把跨模型差异自动判为失败。
```

禁止：

```text
getattr/hasattr/dir/vars/inspect
异常轮询
模型或对象修改
KeywordBlock.synchVersions
输入文件写入
Job 提交
mdb.save
```

当前唯一下一步：

```text
RUN_UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_
TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE
```

Module-6 主脚本、Source Freeze 和 Stage-1 仍未授权。

---

# 2026-07-22 最新增量锁定：Module-6 混合源路由前置探针 revision 2 已通过

> 本节优先级高于下文所有较早状态。下文中“混合源路由待运行”的表述已经失效。

```text
MODULE_6_HYBRID_SOURCE_ROUTE_JOBFROMINPUTFILE_PREFLIGHT_REVISION_2=PASS

INVENTORY_LOCK_CONTRACT=YES
KEYWORDBLOCK_SOURCE_ROUTE_CONTRACT=YES
JOBFROMINPUTFILE_SOURCE_ROUTE_CONTRACT=YES
HYBRID_SOURCE_ROUTE_CONTRACT=YES

EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_EXTRACTION_GENERATION_AUTHORIZED=YES
READ_ONLY_INVARIANTS_FINAL=PASS
SCRIPT_END=NORMAL
```

## A. 四模型源路由已正式锁定

```text
T120_NATIVE       → KEYWORDBLOCK
T360_NATIVE       → KEYWORDBLOCK
T120_ANALYSIS     → KEYWORDBLOCK
T360_ANALYSIS     → CANONICAL_JOBFROMINPUTFILE
```

三个 KeywordBlock 路由继续满足：

```text
T120_NATIVE:   sieBlocks=703
T360_NATIVE:   sieBlocks=703
T120_ANALYSIS: sieBlocks=762

KEYWORD_SOURCE_AVAILABLE=YES
REQUIRED_SOURCE_KEYWORD_FAMILIES_PRESENT=YES
SOURCE_ROUTE_MATCH=YES
```

T360 Analysis 继续满足：

```text
sieBlocks=0
lastSynchCount=0.0
EXPECTED_SOURCE_ROUTE=JOBFROMINPUTFILE
SOURCE_ROUTE_MATCH=YES
```

## B. T360 Analysis canonical 外部源已闭合

```text
CANONICAL_JOB_KEY=
Job_UCFT_T360_GS_EXPLICIT

JOB_RUNTIME_TYPE=JobFromInputFile
JOB_STATUS=COMPLETED

job.inputFileName=
C:\03SCI\abaqus-UCFT test\Job_UCFT_T360_GS_EXPLICIT.inp

SHA256=
3468bc298654d681b94485ed0e9367e95a72825d98aaa3c3292cbdc8d78ce7d4

HEADER_JOB_NAME=Job_UCFT_T360_GS_EXPLICIT
HEADER_MODEL_NAME=UCFT_T360_GS_EXPLICIT
GENERATED_BY=Abaqus/CAE 2019

JOBFROMINPUTFILE_DIRECT_SOURCE_CONTRACT=YES
```

关键词计数：

```text
BOUNDARY=4
OUTPUT=2
NODE OUTPUT=3
ELEMENT OUTPUT=1
CONTACT PAIR=16
TIE=42
FIXED MASS SCALING=1
```

## C. T120BASE 已独立分类为非 canonical alternate

```text
ALTERNATE_JOB_KEY=
Job_UCFT_T360_GS_EXPLICIT_T120BASE

job.inputFileName=
C:\03SCI\abaqus-UCFT test\Job_UCFT_T360_GS_EXPLICIT_T120BASE.inp

SHA256=
f31727efb80e745c6b1fd0d6328916c3605e5706621cd27c46bdaa5eb08e1732

BOUNDARY=3
OUTPUT=3
NODE OUTPUT=5
ELEMENT OUTPUT=28
CONTACT PAIR=16
TIE=42
FIXED MASS SCALING=1
```

正式锁定：

```text
CANONICAL_AND_ALTERNATE_PATHS_DISTINCT=YES
CANONICAL_AND_ALTERNATE_HASHES_DISTINCT=YES
CANONICAL_SOURCE_SELECTED_BY_EXACT_JOB_KEY=YES
ALTERNATE_T120BASE_CLASSIFIED_SEPARATELY=YES
ALTERNATE_T120BASE_IS_CANONICAL_SOURCE=NO
```

## D. revision 1 的编码失败已被 revision 2 取代

revision 1 在初始 KeywordBlock 快照中因 Python 2.7 对含非 ASCII 字节的 `str(...).encode('utf-8')` 隐式 ASCII 解码而失败。

revision 2 使用二进制安全哈希后完整通过。因此：

```text
HYBRID_SOURCE_ROUTE_REVISION_1=
SUPERSEDED_ENCODING_FAILURE

HYBRID_SOURCE_ROUTE_REVISION_2=PASS
```

## E. 已生成当前唯一下一步脚本

```text
UCFT_MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_EXTRACTION_AUDIT.py
SCRIPT_REVISION=1

SHA256=
c71adf46480d8065f50f03f7189790b72e1b2e3404c41112a6572cd3c7732784
```

该脚本只读提取 canonical T360 Analysis 输入源中的：

```text
*AMPLITUDE
*BOUNDARY
*DYNAMIC
*BULK VISCOSITY
*FIXED MASS SCALING
*IMPERFECTION
*OUTPUT
*NODE OUTPUT
*ELEMENT OUTPUT
*ENERGY OUTPUT
*CONTACT OUTPUT
*RESTART / *PRINT
*STEP / *END STEP
```

并输出：

```text
关键词名称与参数
所属 Step
原始行号
前置 CAE 注释
完整块文本（ASCII backslash escape）
块 SHA-256
canonical/alternate 目标块序列差异
```

禁止：

```text
KeywordBlock.synchVersions
Job.writeInput
Job.submit
输入文件写入
模型修改
mdb.save
```

当前唯一下一步：

```text
RUN_UCFT_MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_EXTRACTION_AUDIT
```

---

# 2026-07-22 最新增量锁定：Module-6 外部输入源清单前置探针已通过

> 本节优先级高于下文所有较早状态。下文中“外部输入源清单待运行”的表述已经失效。

```text
MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_PREFLIGHT_REVISION_1=PASS

INVENTORY_LOCK_CONTRACT=YES
MODELJOB_DIRECT_MEMBER_CONTRACT=YES
EXTERNAL_INPUT_SOURCE_AUDIT_CONTRACT=YES
MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_RUNTIME_CONTRACTS_PASS=YES

EXTERNAL_INPUT_SOURCE_RESOLUTION_CONTRACT=NO
EXACT_EXTERNAL_INPUT_SOURCE_EXTRACTION_GENERATION_AUTHORIZED=NO
MANUAL_EXTERNAL_INPUT_SOURCE_SUPPLY_REQUIRED=YES

READ_ONLY_INVARIANTS=PASS
READ_ONLY_INVARIANTS_FINAL=PASS
SCRIPT_END=NORMAL
```

`EXTERNAL_INPUT_SOURCE_RESOLUTION_CONTRACT=NO` 不代表探针失败或模型失败。该结果来自脚本对四个目标模型统一要求“每个模型都必须具有唯一外部 .inp”的过宽门禁。当前正确的源路由应为：

```text
T120_NATIVE       → 现有 KeywordBlock
T360_NATIVE       → 现有 KeywordBlock
T120_ANALYSIS     → 现有 KeywordBlock
T360_ANALYSIS     → JobFromInputFile 的 canonical 外部 .inp
```

## A. Job 清单

```text
JOB_COUNT=8
MODELJOB_DIRECT_MEMBER_CONTRACT=YES
```

与当前目标直接相关：

```text
Job_UCFT_T120_GS_EXPLICIT
runtime type=ModelJob
model=UCFT_T120_GS_EXPLICIT
status=COMPLETED
scratch=C:\03SCI\abaqus-UCFT test\new temp

Job_UCFT_T360_GS_EXPLICIT
runtime type=JobFromInputFile
status=COMPLETED
scratch=C:\03SCI\abaqus-UCFT test\new temp

Job_UCFT_T360_GS_EXPLICIT_T120BASE
runtime type=JobFromInputFile
status=COMPLETED
scratch=C:\03SCI\abaqus-UCFT test\new temp
```

`JobFromInputFile` 不具有 `model` 成员，因此上一探针不能仅凭 Job 仓库把两个 T360 输入文件区分为 canonical 与 alternate。

## B. 已发现的输入文件

扫描根目录：

```text
C:\03SCI\abaqus-UCFT test
C:\03SCI\abaqus-UCFT test\new temp
```

共发现：

```text
DISCOVERED_INP_FILE_COUNT=10
```

T120 Analysis 唯一对应源：

```text
C:\03SCI\abaqus-UCFT test\new temp\
Job_UCFT_T120_GS_EXPLICIT.inp

SHA256=
db990260ea0793a04bbfa2b009a23274fb4e0781bc8c41926a95e22bfbe1022c

HEADER_MODEL_NAME=UCFT_T120_GS_EXPLICIT
SOURCE_KEYWORD_FAMILY_COMPLETE=YES
```

## C. T360 Analysis 的两个不同候选文件

### Canonical 名称候选

```text
C:\03SCI\abaqus-UCFT test\
Job_UCFT_T360_GS_EXPLICIT.inp

SHA256=
3468bc298654d681b94485ed0e9367e95a72825d98aaa3c3292cbdc8d78ce7d4

FILE_SIZE_BYTES=2105490
FILE_LINE_COUNT=42033

HEADER_JOB_NAME=Job_UCFT_T360_GS_EXPLICIT
HEADER_MODEL_NAME=UCFT_T360_GS_EXPLICIT
GENERATED_BY=Abaqus/CAE 2019

BOUNDARY=4
OUTPUT=2
NODE OUTPUT=3
ELEMENT OUTPUT=1
CONTACT PAIR=16
TIE=42
FIXED MASS SCALING=1

SOURCE_KEYWORD_FAMILY_COMPLETE=YES
```

### T120BASE alternate 候选

```text
C:\03SCI\abaqus-UCFT test\
Job_UCFT_T360_GS_EXPLICIT_T120BASE.inp

SHA256=
f31727efb80e745c6b1fd0d6328916c3605e5706621cd27c46bdaa5eb08e1732

FILE_SIZE_BYTES=2101349
FILE_LINE_COUNT=41967

HEADER_JOB_NAME=Job_UCFT_T360_GS_EXPLICIT
HEADER_MODEL_NAME=UCFT_T360_GS_EXPLICIT
GENERATED_BY=Abaqus/CAE 2019

BOUNDARY=3
OUTPUT=3
NODE OUTPUT=5
ELEMENT OUTPUT=28
CONTACT PAIR=16
TIE=42
FIXED MASS SCALING=1

SOURCE_KEYWORD_FAMILY_COMPLETE=YES
```

两个文件：

```text
PATHS_DISTINCT=YES
SHA256_DISTINCT=YES
KEYWORD_ARCHITECTURE_DISTINCT=YES
```

但两个 Header 均声称：

```text
Job name=Job_UCFT_T360_GS_EXPLICIT
Model name=UCFT_T360_GS_EXPLICIT
```

所以只凭 Header 无法区分 canonical 与 T120BASE alternate。

## D. Native 外部输入源未解析不是阻断项

脚本没有找到精确 Header/Job 映射到：

```text
Buckle-Test-T120-0707
Buckle-Test-T120-360-0707
```

的外部 `.inp`。

但这不构成 Native 源缺失，因为两者已有完整、非空且含必要关键词族的 `KeywordBlock.sieBlocks`。因此不能继续采用“全部四模型都必须具备唯一外部输入文件”的统一门禁。

## E. 已生成的混合源路由前置探针

```text
UCFT_MODULE_6_HYBRID_SOURCE_ROUTE_JOBFROMINPUTFILE_PREFLIGHT_PROBE.py
SCRIPT_REVISION=1

SHA256=
3602f053b85ed64550a9cb47dd1ebddc85ecfde3f23edec209bcd8d94916ca3c
```

该探针依据官方 `JobFromInputFile.inputFileName` 直接成员，执行：

```text
1. 再锁定四个目标模型仓库数量；
2. 再锁定三个 KeywordBlock 源路由；
3. 确认 T360 Analysis KeywordBlock 仍为空；
4. 对 exact job key
   Job_UCFT_T360_GS_EXPLICIT
   读取 inputFileName；
5. 对 alternate job key
   Job_UCFT_T360_GS_EXPLICIT_T120BASE
   读取 inputFileName；
6. 将 raw inputFileName 与精确路径、SHA-256、Header 对应；
7. 把 T120BASE 独立分类为 alternate；
8. 建立四模型混合源路由合同。
```

禁止：

```text
Job.writeInput
Job.submit
KeywordBlock.synchVersions
文件写入
模型修改
mdb.save
```

当前唯一下一步：

```text
RUN_UCFT_MODULE_6_HYBRID_SOURCE_ROUTE_
JOBFROMINPUTFILE_PREFLIGHT_PROBE
```

---

# 2026-07-22 最新增量锁定：Module-6 状态源证据前置探针已通过

> 本节优先级高于下文所有较早状态。下文保留历史过程，但其中“状态源证据探针待运行”的表述已经失效。

```text
MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_REVISION_1=PASS

INVENTORY_LOCK_CONTRACT=YES
KEYWORD_SOURCE_EVIDENCE_INVENTORY_CONTRACT=YES
CROSS_MODEL_COMPARISON_COMPLETED=YES
MODULE_6_STATE_SOURCE_EVIDENCE_RUNTIME_CONTRACTS_PASS=YES
READ_ONLY_INVARIANTS_FINAL=PASS
SCRIPT_END=NORMAL
```

## A. 四个目标模型的现有 KeywordBlock 状态

```text
T120_NATIVE:
edited=1
lastSynchCount=1785628349.41
sieBlocks=703
source available=YES
required source keyword families present=YES

T360_NATIVE:
edited=1
lastSynchCount=1785633564.41
sieBlocks=703
source available=YES
required source keyword families present=YES

T120_ANALYSIS:
edited=1
lastSynchCount=1785637972.41
sieBlocks=762
source available=YES
required source keyword families present=YES

T360_ANALYSIS:
edited=0
lastSynchCount=0.0
sieBlocks=0
source available=NO
required source keyword families present=NO
```

因此：

```text
ALL_TARGET_KEYWORD_SOURCES_AVAILABLE=NO
ALL_REQUIRED_SOURCE_KEYWORD_FAMILIES_PRESENT=NO
KEYWORD_SOURCE_FRESHNESS_PROVEN_FOR_ALL_MODELS=NO

EXACT_KEYWORD_SOURCE_EXTRACTION_GENERATION_AUTHORIZED=NO
EXTERNAL_INPUT_SOURCE_INVENTORY_GENERATION_AUTHORIZED=YES
KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO
```

## B. Native T120/T360 的已有关键词证据

两个 Native 模型均提取到 17 个目标源关键词块。对应的 Amplitude、Boundary、Cload 和 Output 块内容与 SHA-256 一致；块索引因模型内部其他关键词数量不同而发生平移。

锁定源数据：

```text
Amplitude:
0.,0. → 5.,1.

Initial Boundary:
RP2: U1,U2,UR1,UR2,UR3 固定
RP1: U1,U2,U3,UR1,UR2,UR3 固定
_PickedSet2613: DOF 1—6 固定
_PickedSet3014: DOF 1 固定

Buckle Step Boundary:
上述边界分别以 op=NEW、load case=1/2 写入

Cload:
RP2, DOF 3, magnitude 1.

Field Output:
CF, RF, U
DAMAGEC, DAMAGESHR, DAMAGET, E, LE, NFORC,
PE, PEEQ, PEMAG, S, SF
```

Native 全关键词计数仍保留已知差异：

```text
T120_NATIVE:
CONTACT PAIR=20
TIE=36

T360_NATIVE:
CONTACT PAIR=16
TIE=40
```

这再次支持“四组 Standard Contact 在 T360 Native 中变为 Tie”的库存事实，但仍不裁定物理正确性或参数化意图。

## C. T120 Analysis 的已有关键词证据

```text
Amplitude:
AMP-1, SMOOTH STEP
0.,0. → 5.,1.

Initial:
_PICKEDSET2613 的 DOF 1—6 分别固定
RP_FIX_GS 的 DOF 1—6 固定
RP_LOAD_GS 的 DOF 1、2、4、5、6 固定

Step-1:
RP_LOAD_GS, U3=15.
amplitude=AMP-1

Field Output:
number interval=200
CF, RF, U
DAMAGEC, DAMAGESHR, DAMAGET, E, LE, NFORC,
PE, PEEQ, PEMAG, S, SF

History Output:
time interval=0.01
RP_FIX_GS: RF3,U3
RP_LOAD_GS: RF3,U3
```

这些内容来自当前已有 `sieBlocks`，但其与 MDB 当前状态的同步新鲜度仍未证明。

## D. T360 Analysis 的证据缺口

```text
UCFT_T360_GS_EXPLICIT.keywordBlock.edited=0
lastSynchCount=0.0
sieBlocks=[]
```

因此不能从现有 KeywordBlock 恢复其：

```text
84 个 DisplacementBC 的精确自由度值
F-Output-1/2/3 的精确关键词
History Output 的精确关键词
质量缩放参数
其他 Step 源定义
```

不得调用 `KeywordBlock.synchVersions()` 补齐，因为该操作仍未授权。

## E. 已生成的当前唯一下一步脚本

```text
UCFT_MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_PREFLIGHT_PROBE.py
SCRIPT_REVISION=1

SHA256=
f94a5285827e44a0fec86429fb42f31fd62ccd34cd232c41561b0f7f25619a1c
```

脚本只读执行：

```text
mdb.jobs 类型与直接成员清单
MDB 目录、当前工作目录、非空 Job scratch 目录扫描
递归发现既有 .inp
读取既有 .inp 的 Header、关键词计数、文件大小、mtime、SHA-256
通过 Header Model name 与 Job basename 建立目标模型映射
检查每个目标模型是否具有唯一、完整的外部 input 源
```

禁止：

```text
写入或生成 .inp
Job.writeInput
Job.submit
KeywordBlock.synchVersions
模型修改
mdb.save
```

当前唯一下一步：

```text
RUN_UCFT_MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_PREFLIGHT_PROBE
```

Module-6 Part-B 虽已授权生成，但在当前顺序中先完成外部输入源清单，以闭合 T360 Analysis 的状态源证据。

---

# UCFT 板 Abaqus R2019x 参数化重建流程：阶段成果总汇  
## Module-1—Module-5 已通过；Module-6 状态源证据探针待运行

**汇总日期：2026-07-22**  
**唯一目标 CAE：** `C:\03SCI\abaqus-UCFT test\GS_boundary.cae`  
**固定工作目录：** `C:\03SCI\abaqus-UCFT test`  
**当前唯一下一步：** 运行 `UCFT_MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_PROBE.py`。  
**Stage-1 参数化重建仍未授权。**

本文件用于：

1. 防止当前聊天长度不足导致审计结论、脚本版本和证据边界丢失；
2. 作为新聊天的直接迁移基线；
3. 防止历史失败日志覆盖较新的成功运行结果；
4. 防止把运行时 API 不适用误判为模型错误；
5. 防止在 Source Freeze 之前越权进入 Stage-1；
6. 保存 Module-6 当前尚未闭合的状态值、关键词源、相互作用与约束问题。

---

# 0. 使用本文件时的证据优先级

后续聊天必须采用：

```text
最新、完整、具有 SCRIPT_END=NORMAL 的 R2019x 运行日志
> 最新成功运行的脚本及其 SHA-256
> 本汇总文件前半部分的“当前锁定结论”
> 本文件附录中的 Module-1—Module-4 历史基线
> 较早安全失败日志
> 文件名、对象名、Feature 名或经验推测
```

本文件附录保留了 2026-07-21 的 Module-1—Module-4 完整总汇。附录中任何已经过时的：

```text
NEXT_MODULE=MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT
```

均已被本文件前半部分的当前状态替代。

---

# 1. 当前总状态

```text
MODULE_1=PASS
MODULE_2=PASS
MODULE_3=PASS
MODULE_4=PASS
MODULE_5=PASS

MODULE_6_INVENTORY_PREFLIGHT_REVISION_1=PASS
MODULE_6_PART_A_REVISION_5=PASS
MODULE_6_STATE_STATUS_APPLICABILITY_REVISION_2=PASS

MODULE_6_COMMON_STATE_TYPE_SPECIFIC_REVISION_1=
FAILED_SAFE_AT_CREATED_BC3_U1

MODULE_6_COMMON_STATE_TYPE_SPECIFIC_REVISION_2_
GENERATION_AUTHORIZED=NO

STATUS_ALONE_IS_VALUE_APPLICABILITY_GATE=NO

MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_GENERATED=YES
MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_RUN_AUTHORIZED=YES
MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_RUNTIME_STATUS=NOT_RUN_YET

MODULE_6_CONSTRAINT_INTERACTION_PART_B_
GENERATION_AUTHORIZED=YES
MODULE_6_CONSTRAINT_INTERACTION_PART_B_GENERATED=NO

MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO
MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO

KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO
SOURCE_FREEZE_PASS=False
STAGE1_READY_AFTER_MANUAL_CLEANUP=False
STAGE1_BUILD_AUTHORIZED_NOW=False
```

---

# 2. 固定目标和禁止自动替换

## 2.1 精确模型

| 标签 | 精确模型名 |
|---|---|
| T120_NATIVE | `Buckle-Test-T120-0707` |
| T360_NATIVE | `Buckle-Test-T120-360-0707` |
| T120_ANALYSIS | `UCFT_T120_GS_EXPLICIT` |
| T360_ANALYSIS | `UCFT_T360_GS_EXPLICIT` |

不得自动选择名称相近的：

```text
Buckle-Test-T120-0707-EXP
Buckle-Test-T120-360-0707-EXP
UCFT_T120_GS_RIKS
UCFT_T360_GS_RIKS
UCFT_T360_GS_STATIC
UCFT_T360_GS_EXPLICIT_T120BASE
任何历史副本或临时修复模型
```

## 2.2 全流程只读合同

持续禁止：

```text
修改、删除或新建 Model/Part/Instance/Feature/Datum/Partition
修改 SectionAssignment、材料、Section、壳法向或网格
suppress/resume/regenerate
setValues
KeywordBlock.synchVersions
KeywordBlock.insert/replace
writeInput
创建或提交 Job
mdb.save / mdb.saveAs
改变工作目录
文件写出（审计脚本自身除外）
```

持续禁止反射或异常轮询式 API 探查：

```text
getattr
hasattr
dir
vars
inspect
__dict__
逐个候选成员或参数组合试错
依靠异常跳过对象后继续宣布通过
```

---

# 3. Module-1—Module-4 当前锁定状态

Module-1—Module-4 的完整细节保留在本文件附录。当前前置结论为：

```text
MODULE_1_FINAL_DECISION=PASS
MODULE_2_FINAL_DECISION=PASS
MODULE_3_FINAL_DECISION=PASS
MODULE_4_FINAL_DECISION=PASS
```

核心结果包括：

- Module-1：模型、Part、PartInstance/ModelInstance、几何/网格、Section Assignment、Set/Surface 基础清单闭合；
- Module-2：Feature、Partition、Instance 状态及基础几何关系闭合；
- Module-3：参数几何、Datum、Partition 空间层级、Remove Face 和 Copy2 拓扑关系闭合；
- Module-4：壳截面、参考面偏置、Face/Element 区域、法向、网格、Seed、Orientation 和有限 KeywordBlock 证据闭合。

锁定主脚本：

```text
Module-3:
UCFT_PARAMETER_GEOMETRY_TOPOLOGY_CONTRACT_AUDIT_REV2.py

Module-4:
UCFT_SHELL_SECTION_NORMAL_OFFSET_AND_MESH_CONTRACT_AUDIT.py
```

Stage-1 仍不能仅凭几何和网格模块通过而启动。

---

# 4. Module-5：材料—截面—本构合同最终通过

## 4.1 执行链

```text
材料/截面类型清单探针 revision 1
→ 安全失败并修订

材料/截面类型清单探针 revision 2
→ PASS

类型特有成员探针 revision 1
→ 因跨表示精确浮点比较过严而安全失败

类型特有成员探针 revision 2
→ 固定序列化容差后 PASS

Module-5 主审计
→ PASS
```

固定数值比较容差：

```text
SERIALIZATION_RELATIVE_TOLERANCE=5.0e-6
SERIALIZATION_ABSOLUTE_TOLERANCE=1.0e-12
```

## 4.2 最终门禁

```text
REPOSITORY_INVENTORY_CONTRACT=YES
MATERIAL_TYPE_SPECIFIC_MEMBER_CONTRACT=YES
SECTION_TYPE_SPECIFIC_MEMBER_CONTRACT=YES
SECTION_ASSIGNMENT_CLOSURE_CONTRACT=YES
TABLE_INTEGRITY_CONTRACT=YES
NATIVE_ANALYSIS_SECTION_MAPPING_CONTRACT=YES

MODULE_5_REQUIRED_CONTRACTS_PASS=YES
ALL_MODULE_5_PRIMARY_QUESTIONS_RESOLVED=YES

READ_ONLY_INVARIANTS=PASS
READ_ONLY_INVARIANTS_FINAL=PASS
MODULE_5_FINAL_DECISION=PASS
MODULE_5_COMPLETED_SUCCESSFULLY
MODULE_5_RERUN_REQUIRED=NO
SCRIPT_END=NORMAL
```

因此：

```text
MODULE_5=PASS
```

## 4.3 材料仓库

T120 Native：

```text
材料数=6
GT
Q355
Q355-200
Q355-355
UC141
UC141-Copy
```

其余三个模型：

```text
材料数=5
GT
Q355
Q355-200
Q355-355
UC141
```

行为架构：

```text
GT:
Density
Elastic

Q355:
Density
Elastic
Plastic，4 行

Q355-200:
Density
Elastic
Plastic，1 行

Q355-355:
Density
Elastic
Plastic，1 行

UC141:
Density
Elastic
ConcreteDamagedPlasticity
ConcreteCompressionHardening，30 行
ConcreteTensionStiffening，23 行
ConcreteCompressionDamage，30 行
ConcreteTensionDamage，23 行
```

锁定的关键配置：

```text
Density:
temperatureDependency=OFF
dependencies=0

Elastic:
type=ISOTROPIC
noCompression=OFF
noTension=OFF
temperatureDependency=OFF
dependencies=0
moduli=LONG_TERM

Plastic:
hardening=ISOTROPIC
rate=OFF
dataType=HALF_CYCLE
strainRangeDependency=OFF
numBackstresses=1
temperatureDependency=OFF
dependencies=0

UC141 CDP:
(36, 0.1, 1.16, 0.6667, 1e-05)

Tension stiffening:
type=STRAIN

Compression damage:
tensionRecovery=0

Tension damage:
compressionRecovery=1
type=STRAIN
```

Q355 Native 塑性表：

```text
355,0
355,0.015725679
439.375,0.052280377
490,0.162927482
```

Analysis 序列化值：

```text
355,0
355,0.0157257
439.375,0.0522804
490,0.162927
```

锁定结论：

```text
NATIVE_ANALYSIS_MATERIAL_EXACT_MATCH=NO
NATIVE_ANALYSIS_MATERIAL_SERIALIZATION_TOLERANCE_MATCH=YES
```

最大观测差异：

```text
Q355 plastic max abs diff=
4.820000000238522e-07

Q355 plastic max relative diff=
2.958371381593268e-06

UC141 overall max relative diff=
4.340108242273788e-06
```

这些属于已记录的有限数字序列化差异，不构成材料定义失败。

## 4.4 Section 仓库

Native：

```text
Section 总数=7
BeamSection=1
HomogeneousShellSection=1
HomogeneousSolidSection=5
```

Analysis：

```text
Section 总数=7
GeneralStiffnessSection=1
HomogeneousShellSection=3
HomogeneousSolidSection=3
```

两个 Native 模型 Section 精确一致。

两个 Analysis 模型中，六个 Section 精确一致；仅：

```text
Section-1-_PICKEDSET4
GeneralStiffnessSection
```

存在有限数字序列化差异：

```text
max abs diff=3000000
max relative diff=3.029146447133977e-06
```

最终：

```text
ANALYSIS_SECTION_EXACT_MATCH=NO
ANALYSIS_SECTION_SERIALIZATION_TOLERANCE_MATCH=YES
```

## 4.5 SectionAssignment 闭合

四个模型全部 SectionAssignment：

```text
T120_NATIVE=20
T360_NATIVE=18
T120_ANALYSIS=7
T360_ANALYSIS=7
GLOBAL=52
```

全部完成：

```text
sectionName 解析
suppressed 读取
offset/offsetType/offsetField/thicknessAssignment 读取
RS001 五元组 region 合同
Part Set 解析
区域实体计数
```

最终：

```text
SECTION_ASSIGNMENT_CLOSURE_CONTRACT=YES
```

## 4.6 数值表完整性

```text
MATERIAL_NUMERIC_TABLE_COUNT=72
SECTION_NUMERIC_TABLE_COUNT=6
TOTAL_RECORDED_DUPLICATE_ROW_COUNT=0

ALL_MATERIAL_TABLE_WIDTHS_UNIFORM=YES
ALL_SECTION_TABLE_WIDTHS_UNIFORM=YES
ALL_EXPECTED_SEQUENCE_LENGTHS_MATCH=YES
TABLE_INTEGRITY_CONTRACT=YES
```

## 4.7 Native—Analysis Section 映射

锁定的仓库层关系：

```text
Native Q355 solid
→ Analysis Section-2
→ Analysis Section-3

Native UC141 solid
→ Analysis Section-4

Native Q355-4mm shell
→ Analysis Section-5
→ Analysis Section-6
→ Analysis Section-7

Analysis Section-1
→ Analysis-only GeneralStiffnessSection
```

Native 中：

```text
GT
Q355-200
Q355-355
gj
```

被分类为未分配的仓库 Section。

该映射只代表：

```text
Section 类型
材料链接
直接成员
仓库关系
```

不能越权解释为物理区域完全等价或历史创建关系一致。

## 4.8 UC141-Copy

```text
UC141_COPY_SECTION_REFERENCE_COUNT=0
UC141_COPY_UNREFERENCED_BY_ALL_SECTIONS=YES
UC141_COPY_CLASSIFICATION=
UNREFERENCED_REPOSITORY_MATERIAL
```

这不构成清理或删除授权。

---

# 5. Module-6：总体范围

Module-6 名称：

```text
ASSEMBLY_STEP_INTERACTION_CONSTRAINT_LOAD_OUTPUT_CONTRACT
```

审计对象包括：

```text
Assembly / Instance / Set / Surface
Amplitude
Step
BoundaryCondition
BoundaryConditionState
Load / LoadState
Constraint
Interaction
InteractionProperty
Contact controls and state
Field/History Output Request
有限 KeywordBlock 或外部 input 源证据
```

Module-6 尚未完成，不能锁定：

```text
MODULE_6=PASS
```

---

# 6. Module-6 类型清单前置探针：PASS

有效脚本：

```text
UCFT_MODULE_6_ANALYSIS_ARCHITECTURE_TYPE_INVENTORY_PREFLIGHT_PROBE.py
SCRIPT_REVISION=1
```

最终：

```text
MODEL_REPOSITORY_INVENTORY_CONTRACT=YES
ASSEMBLY_REPOSITORY_INVENTORY_CONTRACT=YES
STEP_BASE_MEMBER_CONTRACT=YES
CROSS_MODEL_COMPARISON_COMPLETED=YES

MODULE_6_PREFLIGHT_REQUIRED_RUNTIME_CONTRACTS_PASS=YES
TYPE_SPECIFIC_MEMBER_PREFLIGHT_AUTHORIZED=YES
READ_ONLY_INVARIANTS_FINAL=PASS
SCRIPT_END=NORMAL
```

## 6.1 分析步架构

Native：

```text
Initial → InitialStep
Step-1  → BuckleStep

PROCEDURE_TYPE=BUCKLE
EXPLICIT=False
PERTURBATION=True
```

Analysis：

```text
Initial → InitialStep
Step-1  → ExplicitDynamicsStep

PROCEDURE_TYPE=DYNAMIC_EXPLICIT
EXPLICIT=True
PERTURBATION=False
```

T120/T360 同类型模型的 Step 公共签名一致。

## 6.2 Native 相互作用架构差异

T120 Native：

```text
constraints:
Tie=36
ShellSolidCoupling=2
Coupling=2
EmbeddedRegion=1

interactions:
SurfaceToSurfaceStd=20
```

T360 Native：

```text
constraints:
Tie=40
ShellSolidCoupling=2
Coupling=2
EmbeddedRegion=1

interactions:
SurfaceToSurfaceStd=16
```

差异集中于：

```text
CP-1-c-s-shell-1-c-c-3
CP-2-c-s-shell-1-c-c-3
CP-3-c-s-shell-1-c-c-3
CP-4-c-s-shell-1-c-c-3
```

锁定：

```text
T120_NATIVE_CP_1_TO_CP_4=SurfaceToSurfaceStd
T360_NATIVE_CP_1_TO_CP_4=Tie
```

尚未锁定：

```text
该差异是否为参数化设计的有意改变
双方 Region 是否完全对应
接触属性、滑移、调整和 Tie 参数是否等价
参数化重建应保留哪一种架构
```

这属于 Module-6 Part-B 的核心问题。

## 6.3 Analysis 边界条件差异

```text
T120_ANALYSIS DisplacementBC=10
T360_ANALYSIS DisplacementBC=84
```

T360 多 74 个边界条件。

不能根据数量直接判定为冗余或错误。

## 6.4 Analysis 输出请求差异

```text
T120_ANALYSIS FieldOutputRequest=1
T360_ANALYSIS FieldOutputRequest=3
```

T360 增加：

```text
F-Output-2
F-Output-3
```

History Output 均为 3。

## 6.5 Analysis Explicit 接触名称差异

两者均：

```text
SurfaceToSurfaceExp=16
```

但命名体系为：

```text
T120:
CLEAN_HARD_FRIC_MU04-1 ... -16

T360:
CLEAN_HARD_FRIC_MU04-1-1 ... -16-1
```

目前只能锁定：

```text
对象数量一致
运行时类型一致
仓库键不一致
```

不能仅凭名称判定语义等价。

## 6.6 Assembly 差异

Native Assembly 精确一致：

```text
PART_INSTANCE_COUNT=88
MODEL_INSTANCE_COUNT=0
```

Analysis：

```text
PART_INSTANCE_COUNT=28
MODEL_INSTANCE_COUNT=0
```

但 T120/T360 Analysis 的完整 Set、内部 Set 和 Surface 仓库不一致。T360 中存在与 GS 端部处理相关的对象，例如：

```text
GS_FIX_MIDLINE_NODE_SURF_CNS_
GS_LOAD_MIDLINE_NODE_SURF_CNS_

_GS_FIX_TIE_BAND_NEGY_SURF_SPOS
_GS_FIX_TIE_BAND_POSY_SURF_SPOS
_GS_LOAD_TIE_BAND_NEGY_SURF_SPOS
_GS_LOAD_TIE_BAND_POSY_SURF_SPOS
```

这些对象不能自动删除，也不能自动纳入最终重建合同。

---

# 7. Module-6 Part-A 探针修订历史

## 7.1 revision 1

脚本：

```text
UCFT_MODULE_6_STEP_BC_LOAD_OUTPUT_STATE_TYPE_PREFLIGHT_PROBE.py
```

安全失败：

```text
DisplacementBC.buckleCase
AttributeError
```

结论：

```text
R2019x 目标对象未公开该直接成员
模型失败=NO
```

## 7.2 revision 2

脚本：

```text
...PREFLIGHT_PROBE_REV2.py
```

删除 `buckleCase` 访问后，安全失败于：

```text
DisplacementBCState.amplitudeState
AbaqusException
BC-3 / Initial / CREATED
```

结论：

```text
状态公共成员存在运行时适用性限制
不能无条件读取
```

## 7.3 revision 3

状态仓库改为类型清单，但错误假定 `InitialStep` 具有：

```text
fieldOutputRequestState
historyOutputRequestState
```

安全失败于：

```text
InitialStep.fieldOutputRequestState
AttributeError
```

## 7.4 revision 4

按 Step 类型区分后，又错误假定 `BuckleStep` 具有输出状态仓库。

安全失败于：

```text
BuckleStep.fieldOutputRequestState
AttributeError
```

## 7.5 revision 5：PASS

有效脚本：

```text
UCFT_MODULE_6_STEP_BC_LOAD_OUTPUT_STATE_TYPE_PREFLIGHT_PROBE_REV5.py
```

仅清点已取得 R2019x 运行时证据的：

```text
boundaryConditionStates
loadStates
interactionStates
```

并保留输出请求的模型级对象清单。

最终：

```text
INVENTORY_LOCK_CONTRACT=YES
AMPLITUDE_MEMBER_CONTRACT=YES
STEP_TYPE_SPECIFIC_MEMBER_CONTRACT=YES
DISPLACEMENT_BC_DIRECT_MEMBER_CONTRACT=YES
STEP_STATE_REPOSITORY_RUNTIME_TYPE_CONTRACT=YES
COMMON_STEP_STATE_REPOSITORY_APPLICABILITY_CONTRACT=YES
LOAD_OUTPUT_OBJECT_TYPE_CONTRACT=YES
CROSS_MODEL_COMPARISON_COMPLETED=YES

MODULE_6_PART_A_REQUIRED_CONTRACTS_PASS=YES
READ_ONLY_INVARIANTS_FINAL=PASS
SCRIPT_END=NORMAL
```

因此：

```text
MODULE_6_PART_A_REVISION_5=PASS
```

---

# 8. Module-6 Part-A 已锁定的直接成员结果

## 8.1 Amplitude

四个模型均为：

```text
SmoothStepAmplitude=1
```

直接成员：

```text
name
timeSpan
data
```

已读取并通过。

## 8.2 Native BuckleStep

T120/T360 一致：

```text
NUM_EIGEN=10
EIGENSOLVER=SUBSPACE
VECTORS=18
MAX_ITERATIONS=300
MATRIX_STORAGE=SYMMETRIC
PREVIOUS=Initial
```

## 8.3 Analysis ExplicitDynamicsStep

T120/T360 一致：

```text
TIME_PERIOD=5.0
NLGEOM=ON
ADIABATIC=OFF
TIME_INCREMENTATION_METHOD=AUTOMATIC_GLOBAL
SCALE_FACTOR=1.0
LINEAR_BULK_VISCOSITY=0.06
QUAD_BULK_VISCOSITY=1.2
IMPROVED_DT_METHOD=True
```

日志中的：

```text
MASS_SCALING=['MassScaling object']
```

只证明存在质量缩放对象；其内部参数尚未审计，不能据此判断系数、时段或目标增量。

## 8.4 DisplacementBC 直接成员

全部 106 个 BC 对象：

```text
T120 Native=6
T360 Native=6
T120 Analysis=10
T360 Analysis=84
```

均已读取：

```text
name
distributionType
fixed
fieldName
category
region
localCsys
```

全部 Region：

```text
满足 RS001 五元组合同
在 Assembly Set/Surface 仓库中解析成功
```

最终：

```text
DISPLACEMENT_BC_DIRECT_MEMBER_CONTRACT=YES
```

---

# 9. Step State 运行时类型清单

## 9.1 T120 Native

`Initial` 和 `Step-1`：

```text
boundaryConditionStates:
DisplacementBCState=6

loadStates:
GravityState=1
ConcentratedForceState=1
PressureState=1

interactionStates:
SurfaceToSurfaceStdState=20
```

## 9.2 T360 Native

`Initial` 和 `Step-1`：

```text
boundaryConditionStates:
DisplacementBCState=6

loadStates:
GravityState=1
ConcentratedForceState=1
PressureState=1

interactionStates:
SurfaceToSurfaceStdState=16
```

## 9.3 T120 Analysis

`Initial` 和 `Step-1`：

```text
boundaryConditionStates:
DisplacementBCState=10

loadStates:
NONE

interactionStates:
SurfaceToSurfaceExpState=16
```

## 9.4 T360 Analysis

`Initial` 和 `Step-1`：

```text
boundaryConditionStates:
DisplacementBCState=84

loadStates:
NONE

interactionStates:
SurfaceToSurfaceExpState=16
```

---

# 10. 公共状态类型特有成员探针 revision 1：安全失败

脚本：

```text
UCFT_MODULE_6_COMMON_STATE_TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE.py
```

库存门禁通过后，T120 Native / Initial：

```text
BC-1
BC-2
```

的以下成员可读：

```text
u1/u2/u3
ur1/ur2/ur3
u1State/u2State/u3State
ur1State/ur2State/ur3State
```

但：

```text
BC-3
status=CREATED
```

在读取：

```text
u1
```

时抛出：

```text
AbaqusException:
边界条件是 CREATED (分析步: Initial)
```

正式结论：

```text
MODULE_6_COMMON_STATE_TYPE_SPECIFIC_REVISION_1=
FAILED_SAFE_AT_CREATED_BC3_U1

MODEL_FAILURE_INFERRED=NO
BOUNDARY_CONDITION_FAILURE_INFERRED=NO
STATE_REPOSITORY_CLOSURE_FAILURE_INFERRED=NO
```

同样的 `status=CREATED` 下，BC-1/BC-2 可读而 BC-3 不可读，因此：

```text
STATUS_ALONE_IS_VALUE_APPLICABILITY_GATE=NO
```

不再生成“按 status 放行类型特有值”的 revision 2。

---

# 11. 状态 status 适用性探针

## 11.1 revision 1：安全失败

脚本：

```text
UCFT_MODULE_6_STATE_STATUS_APPLICABILITY_PREFLIGHT_PROBE.py
```

T120 Native / Initial 的全部 BoundaryConditionState.status 可读：

```text
CREATED=5
INSTANCE_NOT_APPLICABLE=1
```

但：

```text
Initial.loadStates['Load-1'].status
GravityState
```

抛出：

```text
KeyError: 'Initial'
```

因此：

```text
INITIAL_STEP_LOAD_STATE_STATUS=
R2019X_DIRECT_ACCESS_NOT_AVAILABLE_ON_FIRST_AUDITED_OBJECT
```

不代表 Gravity 或模型错误。

## 11.2 revision 2：PASS

有效脚本：

```text
UCFT_MODULE_6_STATE_STATUS_APPLICABILITY_PREFLIGHT_PROBE_REV2.py
```

策略：

```text
BoundaryConditionState.status:
四个模型、所有 Step 全部读取

LoadState.status:
InitialStep 不读取
非 Initial Step 读取
```

最终：

```text
BOUNDARY_CONDITION_STATE_STATUS_READS_COMPLETE=YES
ANALYSIS_STEP_LOAD_STATE_STATUS_READS_COMPLETE=YES
INITIAL_STEP_LOAD_STATE_STATUS_ACCESS_ATTEMPTED=NO
INITIAL_STEP_LOAD_STATE_STATUS_CONTRACT=
DEFERRED_AFTER_RUNTIME_KEYERROR_INITIAL
ALL_READ_STATUS_VALUES_DOCUMENTED=YES
STATE_STATUS_APPLICABILITY_RUNTIME_CONTRACT=YES
MODULE_6_STATE_STATUS_APPLICABILITY_REQUIRED_CONTRACTS_PASS=YES
READ_ONLY_INVARIANTS_FINAL=PASS
SCRIPT_END=NORMAL
```

因此：

```text
MODULE_6_STATE_STATUS_APPLICABILITY_REVISION_2=PASS
```

---

# 12. 状态传播模式

## 12.1 Native T120/T360 精确一致

```text
T120_T360_NATIVE_STATE_STATUS_EXACT_MATCH=YES
```

Initial：

```text
BC-1、BC-2、BC-3、BC-4、BC-6 → CREATED
BC-Load → INSTANCE_NOT_APPLICABLE
```

Step-1：

```text
BC-1、BC-2、BC-3 → MODIFIED_FROM_BASE_STATE
BC-4、BC-6 → PROPAGATED_FROM_BASE_STATE
BC-Load → CREATED
```

Native Step-1 Loads：

```text
Load-1 / GravityState → CREATED
Load-2 / ConcentratedForceState → CREATED
Load-3 / PressureState → CREATED
```

## 12.2 T120 Analysis

Initial：

```text
CREATED=9
NOT_YET_ACTIVE=1
```

Step-1：

```text
PROPAGATED=9
CREATED=1
```

创建于 Step-1 的对象：

```text
Disp-BC-10
Initial → NOT_YET_ACTIVE
Step-1  → CREATED
```

## 12.3 T360 Analysis

Initial：

```text
CREATED=83
NOT_YET_ACTIVE=1
```

Step-1：

```text
PROPAGATED=83
CREATED=1
```

创建于 Step-1 的对象：

```text
Disp-BC-84
Initial → NOT_YET_ACTIVE
Step-1  → CREATED
```

## 12.4 Analysis 比较

```text
T120_T360_ANALYSIS_STATE_STATUS_EXACT_MATCH=NO
```

原因是对象数量和对象键不同，不是传播模式不同。

锁定的规则模式：

```text
T120:
9 个 Initial 创建并传播
1 个 Step-1 创建

T360:
83 个 Initial 创建并传播
1 个 Step-1 创建
```

尚未证明 T360 多出的 74 个对象是否为必要的逐节点边界条件、端部修复遗留或可参数化合并对象。

---

# 13. 当前状态值证据边界

下列值尚未形成完整可重建合同：

```text
DisplacementBCState:
u1/u2/u3
ur1/ur2/ur3
及各 State 成员

GravityState:
comp1/comp2/comp3
及各 State 成员

ConcentratedForceState:
cf1/cf2/cf3
及各 State 成员

PressureState:
magnitude
magnitudeState
以及静水压力专用参数

InteractionState:
接触属性传播、控制、干涉和过闭合状态

Output Request:
逐 Step 传播值
```

原因不是模型已确认错误，而是 R2019x State 对象对某些对象/步骤的成员访问存在运行时限制。

当前禁止继续：

```text
依靠 status 放行状态值成员
依靠异常逐个跳过不可读对象
把一个对象的可读性外推到同类型全部对象
```

---

# 14. 当前唯一下一步：状态源证据探针

已生成：

```text
UCFT_MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_PROBE.py
SCRIPT_REVISION=1
```

当前状态：

```text
GENERATED=YES
RUN_AUTHORIZED=YES
RUNTIME_STATUS=NOT_RUN_YET
```

## 14.1 探针读取范围

只读取现有：

```text
model.keywordBlock.edited
model.keywordBlock.lastSynchCount
model.keywordBlock.sieBlocks
```

不会调用：

```text
synchVersions
insert
replace
setValues
writeInput
submit
mdb.save
```

不会读取任何 State 数值或 status。

## 14.2 分类的关键词

```text
*AMPLITUDE
*BOUNDARY
*CLOAD
*DLOAD
*DSLOAD

*OUTPUT
*FIELD OUTPUT
*HISTORY OUTPUT
*NODE OUTPUT
*ELEMENT OUTPUT
*NODE PRINT
*ELEMENT PRINT
```

对每个匹配块输出：

```text
MODEL_LABEL
MODEL_NAME
BLOCK_INDEX
KEYWORD_NAME
BLOCK_LINE_COUNT
BLOCK_SHA256
BLOCK_TEXT
```

## 14.3 两条正常分支

### 分支 A：现有 KeywordBlock 足够

```text
ALL_TARGET_KEYWORD_SOURCES_AVAILABLE=YES
ALL_REQUIRED_SOURCE_KEYWORD_FAMILIES_PRESENT=YES

EXACT_KEYWORD_SOURCE_EXTRACTION_GENERATION_AUTHORIZED=YES
```

下一步进入精确关键词块提取与对象—关键词闭合。

### 分支 B：一个或多个模型 KeywordBlock 为空或不完整

```text
ALL_TARGET_KEYWORD_SOURCES_AVAILABLE=NO
```

或：

```text
ALL_REQUIRED_SOURCE_KEYWORD_FAMILIES_PRESENT=NO
```

但直接成员读取和分类正常时，脚本仍可正常结束，并授权：

```text
EXTERNAL_INPUT_SOURCE_INVENTORY_GENERATION_AUTHORIZED=YES
```

随后只清点已经存在的外部 `.inp`，不自动生成 input，也不授权同步 KeywordBlock。

## 14.4 新探针的关键证据限制

无论分支 A 或 B，本轮均明确：

```text
KEYWORD_SOURCE_FRESHNESS_PROVEN_FOR_ALL_MODELS=NO
KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO
```

现有 `sieBlocks` 即使非空，也只证明其存在，不证明它与当前 MDB 已完全同步。

---

# 15. Module-6 Part-B 尚未开始

当前已授权生成但尚未生成：

```text
MODULE_6_CONSTRAINT_INTERACTION_PART_B_GENERATION_AUTHORIZED=YES
MODULE_6_CONSTRAINT_INTERACTION_PART_B_GENERATED=NO
```

Part-B 必须覆盖：

```text
Tie
Coupling
ShellSolidCoupling
EmbeddedRegion

SurfaceToSurfaceStd
SurfaceToSurfaceExp

ContactProperty
NormalBehavior
TangentialBehavior
Friction
ContactControls
InteractionState

主从/主次 Region
Set/Surface 解析
调整、位置容差、滑移和厚度参数
T120/T360 Native 的四组 Contact/Tie 转换
Analysis Explicit 接触的名称差异
GS 端部 Tie/Set/Surface 对象
```

Part-B 通过之前，不得生成 Module-6 主审计。

---

# 16. 当前仍未解决的问题

以下问题明确保持开放：

1. T120 Native 的四组 Standard 接触与 T360 Native 的四组 Tie 是否为有意参数化差异；
2. T360 Analysis 的 84 个 BC 中，哪些是必要对象，哪些可能是端部修复或逐节点构造；
3. `DisplacementBCState` 类型特有值对不同对象的可读性为什么不同；
4. Native Load 的精确分量和 Pressure 数值；
5. Output Request 的精确变量、频率和逐 Step 传播；
6. Analysis Explicit 质量缩放对象的内部参数；
7. ContactProperty、摩擦、法向行为和接触控制；
8. InteractionState 的传播参数；
9. 现有 KeywordBlock 是否存在、是否完整、是否足以闭合状态源；
10. 若 KeywordBlock 不完整，外部 `.inp` 是否存在及其与模型/Job 的对应；
11. T360 Analysis KeywordBlock 先前未初始化的状态是否仍保持；
12. Source Freeze 条件是否可以最终满足；
13. Stage-1 如何只重建源合同，而不复制历史临时修复对象。

---

# 17. 当前脚本文件校验表

| 文件 | 行数 | 字节 | SHA-256 |
|---|---:|---:|---|
| `UCFT_PARAMETER_GEOMETRY_TOPOLOGY_CONTRACT_AUDIT_REV2.py` | 2871 | 104686 | `c47f2073d7ffc2005cf44d5d8db50fd999fc6e79c1ed4bc7d6516d44e6c90a6a` |
| `UCFT_SHELL_SECTION_NORMAL_OFFSET_AND_MESH_CONTRACT_AUDIT.py` | 4251 | 116388 | `deb82a0cc01490e09fcdeabba2f5c283ffec76719e00626d8242751b8e2576db` |
| `UCFT_MODULE_5_MATERIAL_SECTION_TYPE_INVENTORY_PREFLIGHT_PROBE_REV2.py` | 1534 | 44367 | `98c4438455c8ab7b4a44b3831099a67f52a7e2f475ad36d08777a9cff1a914fd` |
| `UCFT_MODULE_5_TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV2.py` | 2838 | 78023 | `4d16ce37ca1cb7aa095a7578e4b4361c9a0f2767e86a8defb8a1025eeb77a81f` |
| `UCFT_MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT_AUDIT.py` | 3955 | 112535 | `1b8a2042d1dcec769da09b2a29249ae488482c57ece9c6946a851cfd58aabbcf` |
| `UCFT_MODULE_6_ANALYSIS_ARCHITECTURE_TYPE_INVENTORY_PREFLIGHT_PROBE.py` | 1323 | 36982 | `3b58ad0fe54d3a9f859dc4540efc17d7cb01c4dfe23abe48e79ca8d88e1d3609` |
| `UCFT_MODULE_6_STEP_BC_LOAD_OUTPUT_STATE_TYPE_PREFLIGHT_PROBE_REV5.py` | 2210 | 65084 | `4250dfd609721db8a6f7bada34ef8de476a9e29ba7f7020d52a293e712f2d4b5` |
| `UCFT_MODULE_6_COMMON_STATE_TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE.py` | 2074 | 55716 | `9ee83d9762aea5115121e4790d4ae8674d1f797312c52c9ec8070b0fe7d25239` |
| `UCFT_MODULE_6_STATE_STATUS_APPLICABILITY_PREFLIGHT_PROBE_REV2.py` | 1354 | 38107 | `ccf80007a0430b68a357affc7fa61694c79bc19585d5049b0b55937b1d59208a` |
| `UCFT_MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_PROBE.py` | 1139 | 30420 | `e3759f0635a72e681072f12bec6ef827c6a29a03207cbf7d169f3fea8b19da29` |

---

# 18. 当前有效日志使用规则

后续日志可能包含多个脚本连续输出。必须先识别：

```text
SCRIPT_NAME
SCRIPT_REVISION
MODULE/PREFLIGHT_PART
SCRIPT_END
```

再决定哪一段是当前有效结果。

当前不得再把以下安全失败当作最新状态：

```text
Part-A revision 1:
DisplacementBC.buckleCase AttributeError

Part-A revision 2:
DisplacementBCState.amplitudeState AbaqusException

Part-A revision 3:
InitialStep.fieldOutputRequestState AttributeError

Part-A revision 4:
BuckleStep.fieldOutputRequestState AttributeError

公共状态类型特有成员 revision 1:
BC-3.u1 AbaqusException

状态 status revision 1:
Initial GravityState.status KeyError
```

这些失败均为：

```text
FAILED_SAFE
READ_ONLY_INVARIANTS_AFTER_FAILURE=PASS
MODEL_FAILURE_INFERRED=NO
```

当前有效成功基线为：

```text
Module-6 inventory preflight revision 1=PASS
Module-6 Part-A revision 5=PASS
State status applicability revision 2=PASS
```

---

# 19. 新聊天迁移指令

在新聊天中上传本文件后，可直接输入：

```text
请完整读取并锁定我上传的
《UCFT_Abaqus参数化重建_阶段成果总汇_Module1-Module5通过_Module6状态源证据待运行_20260722.md》。

本项目是连续工程任务。先复述以下状态并等待我确认，不得立即生成或修改任何 Abaqus 脚本：

1. Module-1—Module-5 均 PASS；
2. Module-6 类型清单前置探针 PASS；
3. Module-6 Part-A revision 5 PASS；
4. Module-6 状态 status 适用性 revision 2 PASS；
5. 公共状态类型特有成员 revision 1 属于安全失败，不是模型失败；
6. status 不能作为状态数值成员的唯一适用性门禁；
7. 当前唯一下一步是运行或审查
   UCFT_MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_PROBE.py；
8. KeywordBlock.synchVersions 仍未授权；
9. Module-6 Part-B 尚未生成；
10. Module-6 主脚本、Source Freeze 和 Stage-1 均未授权。

复述完成后，只输出：
CURRENT_BASELINE_RESTORED=YES/NO
UNRESOLVED_CONFLICTS=...
NEXT_AUTHORIZED_ACTION=...
不得自行进入下一步。
```

---

# 20. 当前最终锁定块

```text
MODULE_1=PASS
MODULE_2=PASS
MODULE_3=PASS
MODULE_4=PASS
MODULE_5=PASS

MODULE_5_FINAL_SCRIPT=
UCFT_MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT_AUDIT.py

MODULE_5_FINAL_DECISION=PASS
MODULE_5_RERUN_REQUIRED=NO

MODULE_6_INVENTORY_PREFLIGHT_REVISION_1=PASS
MODULE_6_PART_A_REVISION_5=PASS
MODULE_6_STATE_STATUS_APPLICABILITY_REVISION_2=PASS

NATIVE_STATE_STATUS_EXACT_MATCH=YES
ANALYSIS_STATE_STATUS_EXACT_MATCH=NO

STATUS_ALONE_IS_VALUE_APPLICABILITY_GATE=NO

MODULE_6_COMMON_STATE_TYPE_SPECIFIC_REVISION_1=
FAILED_SAFE_SUPERSEDED_BY_SOURCE_EVIDENCE_ROUTE

MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT=
UCFT_MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_PROBE.py

MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_GENERATED=YES
MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_RUN_AUTHORIZED=YES
MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_RUNTIME_STATUS=NOT_RUN_YET

MODULE_6_CONSTRAINT_INTERACTION_PART_B_
GENERATION_AUTHORIZED=YES
MODULE_6_CONSTRAINT_INTERACTION_PART_B_GENERATED=NO

MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO
MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO

KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO
SOURCE_FREEZE_PASS=False
STAGE1_READY_AFTER_MANUAL_CLEANUP=False
STAGE1_BUILD_AUTHORIZED_NOW=False

NEXT_AUTHORIZED_ACTION=
RUN_UCFT_MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_PROBE
```

---

# 附录 A：2026-07-21 Module-1—Module-4 完整阶段总汇

> 说明：以下内容按原文件完整保留，用于防止早期几何、拓扑、网格、法向和偏置证据丢失。  
> 附录中的旧“下一模块”字段已由本文件前半部分更新，不得覆盖当前状态。


# UCFT 板 Abaqus R2019x 参数化重建流程：阶段成果总汇（Module-1—Module-4）

**汇总日期：2026-07-21**  
**当前有效阶段：Module-1、Module-2、Module-3、Module-4 均已通过。**  
**当前唯一下一模块：`MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT`。**  
**Stage-1 仍未获授权。**

本文件用于：

- 防止聊天长度不足造成有效工程结论丢失；
- 作为新对话迁移基线；
- 作为后续材料、截面与本构合同审计的前置依据；
- 防止旧失败日志覆盖新成功结果；
- 防止将几何证据越权解释为历史创建关系或物理语义。

---

# 0. 证据优先级与使用规则

后续对话必须采用以下证据优先级：

```text
最新 R2019x 完整运行日志
> 最新已审计并成功运行的脚本
> 本阶段成果总汇
> 较早阶段成果总汇
> 较早失败日志
> 文件名、Feature 名称或经验猜测
```

当前日志中同时包含：

```text
Module-3 主脚本 revision 1 的历史失败段
Module-3 主脚本 revision 2 的完整成功段
```

必须采用：

```text
SCRIPT_NAME=UCFT_PARAMETER_GEOMETRY_TOPOLOGY_CONTRACT_AUDIT_REV2.py
SCRIPT_REVISION=2
MODULE_3_COMPLETED_SUCCESSFULLY
SCRIPT_END=NORMAL
```

不得再把 revision 1 的：

```text
MODULE_3_FAILED
FAILED_STAGE=READ_EDGE_GEOMETRY
FAILED_EDGE_INDEX=1457
SCRIPT_END=NORMAL_AFTER_READ_FAILURE
```

当作当前状态。

---

# 1. 当前总状态

```text
MODULE_1_FINAL_DECISION=PASS
MODULE_2_FINAL_DECISION=PASS
MODULE_3_FINAL_DECISION=PASS

MODULE_3_CURRENT_SCRIPT=
UCFT_PARAMETER_GEOMETRY_TOPOLOGY_CONTRACT_AUDIT_REV2.py

MODULE_3_REQUIRED_CONTRACTS_PASS=YES
MODULE_3_COMPLETED_SUCCESSFULLY=YES
MODULE_3_READ_ONLY_SAFETY=PASS
MODULE_3_RUNTIME_RESULT=PASS
MODULE_3_RERUN_REQUIRED=NO

DATUM_PLANE_PARAMETER_AUDITED=YES
DATUM_SPATIAL_LEVELS_AUDITED=YES
FINAL_PARTITION_SPATIAL_TRACE_AUDITED=YES
PARTITION_GEOMETRIC_LOCATION_RECONSTRUCTED=YES

REMOVE_FACE_REGION_RECONSTRUCTION=COMPLETE
P1_FACE_COUNT_DIFFERENCE_ACCOUNTED_FOR=YES
ACCOUNTED_DIFFERENCE=208
RESIDUAL_DIFFERENCE=0

COPY2_FACE_TOPOLOGY_BIJECTION=COMPLETE
COPY2_PURE_GEOMETRY_RELATION=
UNIFORM_OUTER_BOUNDARY_INSET_WITH_INTERNAL_Y_LEVEL_REPOSITIONING

ANALYSIS_MESH_COORDINATE_EVIDENCE_AUDITED=YES
ANALYSIS_MESH_COORDINATE_EVIDENCE_ACCEPTED=YES

ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=NO

MODULE_4_FINAL_DECISION=PASS
MODULE_4_REQUIRED_CONTRACTS_PASS=YES
MODULE_4_READ_ONLY_SAFETY=PASS
MODULE_4_RERUN_REQUIRED=NO

NEXT_MODULE=MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT

PICKLE_SELF_TEST_PASS=True
SOURCE_FREEZE_PASS=False
STAGE1_READY_AFTER_MANUAL_CLEANUP=False
STAGE1_BUILD_AUTHORIZED_NOW=False
```

`ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=NO` 是正确证据边界，不是 Module-3 失败。

---

# 2. 固定 CAE、目录和目标模型

## 2.1 唯一目标 CAE

```text
C:\03SCI\abaqus-UCFT test\GS_boundary.cae
```

## 2.2 固定工作目录

```text
C:\03SCI\abaqus-UCFT test
```

## 2.3 四个精确目标模型

| 标签 | 精确模型名 |
|---|---|
| T120_NATIVE | `Buckle-Test-T120-0707` |
| T360_NATIVE | `Buckle-Test-T120-360-0707` |
| T120_ANALYSIS | `UCFT_T120_GS_EXPLICIT` |
| T360_ANALYSIS | `UCFT_T360_GS_EXPLICIT` |

禁止自动选择：

```text
Buckle-Test-T120-0707-EXP
Buckle-Test-T120-360-0707-EXP
UCFT_T120_GS_RIKS
UCFT_T360_GS_RIKS
UCFT_T360_GS_STATIC
UCFT_T360_GS_EXPLICIT_T120BASE
其他历史模型或相似名称模型
```

---

# 3. 全流程只读安全合同

所有审计脚本均必须保持：

```text
MODEL_MODIFICATION_ATTEMPTED=NO
FEATURE_MODIFICATION_ATTEMPTED=NO
INSTANCE_MODIFICATION_ATTEMPTED=NO
FILE_WRITE_ATTEMPTED=NO
MDB_SAVE_ATTEMPTED=NO
JOB_ACTION_ATTEMPTED=NO
```

禁止：

```text
创建、删除或重命名 Model
创建、删除或重命名 Part
创建或删除 Instance
创建或删除 Feature
创建或修改 Datum
创建或修改 Partition
suppress/resume Feature
regenerate Part/Assembly
修改 SectionAssignment
修改 shell normal
修改 Section offset
修改 mesh
生成 mesh
保存 MDB
另存 MDB
写 input
创建或提交 Job
改变工作目录
```

持续禁止反射和异常式 API 探测：

```text
getattr
hasattr
dir
vars
inspect
__dict__
通过异常轮流尝试多个接口
```

脚本环境固定：

```text
Abaqus/CAE R2019x
Python 2.7 compatible
ASCII-only source
No f-string
No pathlib
No dataclasses
No type annotations
No file output
```

---

# 4. 当前脚本与日志文件校验

## 4.1 早期有效脚本

| 文件 | 用途 | 行数 | 字节 | SHA-256 |
|---|---|---:|---:|---|
| `UCFT_CONTACT_GEOMETRY_AUDIT.py` | Module-1 主清单 | 940 | 35,582 | `5d3570d478ab597852b2b34932c7bf8a2a8351e838deb33b3bb5f22c7e3941a8` |
| `UCFT_SECTION_ASSIGNMENT_REGION_CONTRACT_PROBE.py` | SectionAssignment.region 合同探针 | 1,068 | 34,648 | `049d06fe9902563f16de3bbcbbe96cdd98bd9fda6d1df25095588be59ab15399` |
| `UCFT_MODULE_2_RUNTIME_CONTRACT_PREFLIGHT_PROBE_REV2.py` | Module-2 前置探针 | 1,362 | 45,415 | `a5b66de20232cd4bde09cdc5e9711c7599a30354e3132bc32926882c47f65f17` |
| `UCFT_GEOMETRY_PARTITION_INSTANCE_STATE_AUDIT.py` | Module-2 主审计 | 2,085 | 77,724 | `3a9c874c72b13554645daea26e663a7c8c9ef825a47a51c33d5860104f818398` |

## 4.2 Module-3 前置探针最终有效版本

```text
UCFT_MODULE_3_RUNTIME_CONTRACT_PREFLIGHT_PROBE_REV6.py
```

校验：

```text
LINES=2787
BYTES=96097
SHA256=
132f013e292e4bff9c1a683d6426baa4963a4a9765aeee3dcd97adf1282e2720
```

最终：

```text
MODULE_3_PREFLIGHT_REVISION_6=PASS
CONTRACTS_ALLOW_MODULE_3_MAIN_SCRIPT=YES
SCRIPT_END=NORMAL
```

## 4.3 Module-3 主脚本 revision 1

```text
UCFT_PARAMETER_GEOMETRY_TOPOLOGY_CONTRACT_AUDIT.py
```

校验：

```text
LINES=2712
BYTES=97101
SHA256=
cf7b6439114905e75532c993fa8e3d04c218fc3309f0fafc17a4421224f6201a
```

运行结论：

```text
FAILED_SAFELY
```

失败原因不是模型或 Edge，而是最终逻辑门错误地要求开放问题全部解决。

## 4.4 Module-3 主脚本 revision 2：当前有效脚本

```text
UCFT_PARAMETER_GEOMETRY_TOPOLOGY_CONTRACT_AUDIT_REV2.py
```

校验：

```text
LINES=2871
BYTES=104686
SHA256=
c47f2073d7ffc2005cf44d5d8db50fd999fc6e79c1ed4bc7d6516d44e6c90a6a
```

运行结论：

```text
MODULE_3_COMPLETED_SUCCESSFULLY
SCRIPT_END=NORMAL
```

## 4.5 两次主脚本运行日志

revision 1 日志：

```text
粘贴的文本 (1)(28).txt
LINES=670
BYTES=74097
SHA256=
f32eeddd12c10978eaaec6f8cc14784f20998e3eb51e968cc8803298d9469524
```

revision 1 + revision 2 合并日志：

```text
粘贴的文本 (1)(29).txt
LINES=1412
BYTES=157564
SHA256=
8596cfa8e053bb52d82c75a02862744f159f7dbc93e6b12c7a702cca41cf0382
```

当前应采用第二份日志中的 revision 2 成功段。

---

# 5. Module-1 最终结果

## 5.1 初始问题

旧脚本错误假定：

```text
SectionAssignment.region 具有 .cells 属性
```

R2019x 实际结构为：

```text
SECTION_ASSIGNMENT_REGION_SIGNATURE_ID=RS001
SECTION_ASSIGNMENT_REGION_SIGNATURE=
__builtin__.tuple[5](str,str,int,int,int)
```

四模型合计 52 个 SectionAssignment 全部符合 RS001。

## 5.2 数量

| 模型 | SectionAssignment 数量 |
|---|---:|
| T120_NATIVE | 20 |
| T360_NATIVE | 18 |
| T120_ANALYSIS | 7 |
| T360_ANALYSIS | 7 |
| 合计 | 52 |

## 5.3 最终结论

```text
MODULE_1_FINAL_DECISION=PASS
MODULE_SCOPE=BASE_INVENTORY_ONLY
SECTION_ASSIGNMENT_REGION_RUNTIME_CONTRACT=PASS
READ_ONLY_INVARIANTS=PASS
SCRIPT_END=NORMAL
```

未审计：

```text
SECTION_ASSIGNMENT_REGION_VALUE_AUDITED=NO
SECTION_ASSIGNMENT_REGION_MEMBERSHIP_AUDITED=NO
SECTION_ASSIGNMENT_REGION_ENTITY_COUNTS_AUDITED=NO
SECTION_ASSIGNMENT_CORRECTNESS_CONFIRMED=NO
```

这些属于后续壳截面/offset 模块的重要输入边界。

---

# 6. Module-2 最终结果

## 6.1 总结

```text
MODULE_2_FINAL_DECISION=PASS
P1_C_S_SHELL_TOPOLOGY_DIFFERENCE_AUDITED=YES
P2_C_S_SHELL_COPY2_CURRENT_ROLE_AUDITED=YES
P3_ZERO_ENTITY_INSTANCE_STATE_AUDITED=YES
READ_ONLY_INVARIANTS=PASS
SCRIPT_END=NORMAL
```

---

## 6.2 P1：T120/T360 `c-s-shell` 数量差异

| 项目 | T120 Native | T360 Native | 差值 |
|---|---:|---:|---:|
| Faces | 702 | 494 | 208 |
| Edges | 1458 | 1026 | 432 |
| Vertices | 756 | 532 | 224 |
| Nodes | 10168 | 6200 | 3968 |
| Elements | 10004 | 6100 | 3904 |
| Element type | S4R | S4R | — |

共同 bbox：

```text
LOW=(2176.62985905,1250.31164551,0)
HIGH=(3776.62988281,1300.31164552,3000)
```

Feature repository 唯一显式差异：

```text
FEATURE_NAMES_ONLY_IN_T360=Remove faces-1
FEATURE_IDS_ONLY_IN_T360=143
```

Module-2 当时只能锁定：

```text
P1_PRIMARY_DIFFERENTIAL_FEATURE=Remove faces-1
P1_PRIMARY_DIFFERENTIAL_FEATURE_ASSOCIATION=
OBSERVED_NOT_CAUSALLY_QUANTIFIED
```

Module-3 已进一步完成最终几何差分重构，但仍未读取原始选面。

---

## 6.3 P2：`c-s-shell-Copy2`

```text
PART_EXISTS=YES
ASSEMBLY_REFERENCE_COUNT=0
CURRENT_ROLE=PART_REPOSITORY_ONLY
COPY_SOURCE_CONFIRMED_BY_PUBLIC_API=NO
HISTORICAL_ROLE_NOT_CONFIRMED=YES
P2_DELETION_AUTHORIZED=NO
```

bbox：

普通 `c-s-shell`：

```text
LOW=(2176.62985905,1250.31164551,0)
HIGH=(3776.62988281,1300.31164552,3000)
```

Copy2：

```text
LOW=(2180.62985905,1254.31164551,0)
HIGH=(3772.62988281,1296.31164552,3000)
```

外边界观察：

```text
X-min +4 mm
X-max -4 mm
Y-min +4 mm
Y-max -4 mm
Z-min unchanged
Z-max unchanged
```

---

## 6.4 P3：116 个零实体实例

两个 Native 模型各有：

```text
ZERO_ENTITY_INSTANCE_COUNT=58
```

合计：

```text
GLOBAL_ZERO_ENTITY_INSTANCE_COUNT=116
```

全部分类为：

```text
SUPPRESSED_INSTANCE_FEATURE
```

最终：

```text
GLOBAL_RESOLVED_COUNT=116
GLOBAL_UNRESOLVED_COUNT=0
```

不得再称其为损坏实例或空 source Part。

---

# 7. Module-3 前置探针最终关闭的运行时合同

## 7.1 DatumPlane

实际结构：

```text
DATUM_RUNTIME_TYPE=__builtin__.DatumPlane
DATUM_POINT_STRUCTURE=tuple[3](float,float,float)
DATUM_NORMAL_STRUCTURE=tuple[3](float,float,float)
```

已通过：

```text
DATUM_REPOSITORY_RUNTIME_CONTRACT=PASS
DATUM_GEOMETRY_RUNTIME_CONTRACT=PASS
FEATURE_ID_TO_DATUM_KEY_RUNTIME_MAPPING=PASS
```

## 7.2 Face

实际结构：

```text
Face.pointOn:
tuple[2](tuple[3],tuple[3])

Face.getCentroid():
tuple[1](tuple[3])

Face.getSize():
float

Face.getNormal():
tuple[3]

Face.getNormal(point=centroid):
tuple[3]

Face.getEdges():
tuple[4](int,int,int,int)

Face.getVertices():
tuple[4](int,int,int,int)

Face.getAdjacentFaces():
FaceArray
```

平面性采用：

```text
VERTEX_COPLANARITY_PLUS_DUAL_NORMAL
```

四个目标 Part 全部 Face 在固定 STRICT/BASE/RELAXED 容差下通过。

## 7.3 Edge 与 Vertex

```text
Vertex.pointOn=
tuple[1](tuple[3](float,float,float))

Edge.pointOn=
tuple[1](tuple[3](float,float,float))

Edge.getSize()=float
Edge.getVertices()=tuple[2](int,int)
```

所有目标 Edge：

```text
EDGE_LENGTH = ENDPOINT_CHORD_LENGTH
```

在三档固定容差下通过。

---

# 8. Module-3 主脚本 revision 1 的失败性质

revision 1 已完成绝大多数几何读取和输出，但最终主动抛出：

```text
AuditContractError: MODULE_3_PRIMARY_CONTRACT_FAILED
```

错误一：要求全部 21 个 Datum 都必须与最终 Vertex/Edge 重合。

错误二：把：

```text
ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=NO
```

当作模块失败，而项目合同允许历史/物理开放项保持未确认。

错误三：失败上下文没有在最终决策前重置，导致错误显示：

```text
FAILED_STAGE=READ_EDGE_GEOMETRY
FAILED_PART_NAME=c-s-shell-Copy
FAILED_EDGE_INDEX=1457
```

实际并不存在 Edge 1457 损坏。

revision 1 仍安全结束：

```text
READ_ONLY_INVARIANTS_AFTER_FAILURE=PASS
MODEL_MODIFICATION_ATTEMPTED=NO
FILE_WRITE_ATTEMPTED=NO
MDB_SAVE_ATTEMPTED=NO
JOB_ACTION_ATTEMPTED=NO
```

---

# 9. Module-3 revision 2 的修正

revision 2 将最终几何中的 Datum trace 分为：

```text
ALIGNED_FINAL_TOPOLOGY_TRACE
CROSSING_ONLY_NO_FINAL_TOPOLOGY_TRACE
UNRESOLVED
```

并分离：

```text
MODULE_3_REQUIRED_CONTRACTS_PASS
ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED
```

只有前者控制 Module-3 是否通过。

Analysis MeshNode 坐标旁证使用预先固定的：

```text
RELAXED coordinate tolerance = 1e-4 mm
```

以容纳 Native 几何坐标与 MeshNode 坐标约 `2.4e-5 mm` 的存储精度差异。

revision 2 最终：

```text
MODULE_3_REQUIRED_CONTRACTS_PASS=YES
ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=NO
MODULE_3_COMPLETED_SUCCESSFULLY
SCRIPT_END=NORMAL
```

---

# 10. Datum plane 参数和 T120/T360/Copy2 差异

## 10.1 T120 与 T360

21 个同名 Datum：

```text
COMMON_DATUM_FEATURE_COUNT=21
COMMON_DATUM_GEOMETRY_MATCH_COUNT=21
COMMON_DATUM_GEOMETRY_DIFFERENCE_COUNT=0
```

方向：

```text
X_DATUM_COUNT=2
Y_DATUM_COUNT=0
Z_DATUM_COUNT=19
GENERAL_DATUM_COUNT=0
```

X：

```text
2247.62985905
3705.62985905
```

Z：

```text
235
250
265
735
750
765
1235
1250
1265
1500
1735
1750
1765
2235
2250
2265
2735
2750
2765
```

T120/T360 的 Datum 数量、方向和位置一致。

## 10.2 Copy2

21 个同名 Datum 中：

```text
COMMON_DATUM_GEOMETRY_MATCH_COUNT=19
COMMON_DATUM_GEOMETRY_DIFFERENCE_COUNT=2
```

差异：

```text
Datum plane-1:
3705.62985905 -> 3701.62985905
delta=-4 mm

Datum plane-2:
2247.62985905 -> 2251.62985905
delta=+4 mm
```

19 个 Z Datum 不变。

---

# 11. Partition 最终空间 trace 合同

三个目标 Part：

```text
T120_NATIVE/c-s-shell
T360_NATIVE/c-s-shell
T120_NATIVE/c-s-shell-Copy2
```

均有：

```text
PARTITION_NAMED_FEATURE_COUNT=12
ALIGNED_FINAL_TOPOLOGY_DATUM_COUNT=12
CROSSING_ONLY_DATUM_COUNT=9
UNRESOLVED_DATUM_TRACE_COUNT=0
PARTITION_TRACE_PART_CONTRACT=YES
```

## 11.1 12 个与最终拓扑线重合的 Datum

```text
Datum plane-10
Datum plane-11
Datum plane-12
Datum plane-13
Datum plane-14
Datum plane-15
Datum plane-16
Datum plane-17
Datum plane-18
Datum plane-19
Datum plane-20
Datum plane-21
```

对应 Z：

```text
2765
2265
1765
1265
765
265
235
735
1235
1735
2235
2735
```

分类条件：

```text
VERTICES_ON > 0
EDGES_ON > 0
TRACE_LENGTH_MM > 0
TRACE_BBOX available
TRACE_CLASSIFICATION=ALIGNED_FINAL_TOPOLOGY_TRACE
```

每个 aligned 平面的 trace 长度：

```text
T120 c-s-shell: 4325 mm
T360 c-s-shell: 3669 mm
Copy2: 4293 mm
```

差异与 T360 删除部分竖向面、Copy2 X/Y 外边界内缩相一致。

## 11.2 9 个仅穿越几何的 Datum

```text
Datum plane-1
Datum plane-2
Datum plane-3
Datum plane-4
Datum plane-5
Datum plane-6
Datum plane-7
Datum plane-8
Datum plane-9
```

对应：

```text
X=3705.62985905
X=2247.62985905
Z=1500
Z=1250
Z=750
Z=250
Z=1750
Z=2250
Z=2750
```

分类条件：

```text
VERTICES_ON=0
EDGES_ON=0
EDGES_CROSSING>0
TRACE_CLASSIFICATION=CROSSING_ONLY_NO_FINAL_TOPOLOGY_TRACE
```

## 11.3 最终判定

```text
ALIGNED_DATUM_TRACE_NAME_SET_CONSISTENT_ACROSS_PARTS=YES
FINAL_PARTITION_SPATIAL_TRACE_AUDITED=YES
PARTITION_GEOMETRIC_LOCATION_RECONSTRUCTED=YES
FINAL_PARTITION_TRACE_TO_FEATURE_ASSOCIATION=
STRONG_FINAL_GEOMETRY_COUNT_AND_LOCATION_ASSOCIATION
```

但仍未直接确认：

```text
ORIGINAL_PARTITION_FEATURE_INPUT_AUDITED=NO
ORIGINAL_PARTITION_SELECTION_AUDITED=NO
PARTITION_FEATURE_TO_DATUM_DIRECT_MAPPING_AUDITED=NO
```

不能把 12 个 Datum 与 12 个 `Partition face-*` 做未经 API 支持的逐一历史映射。

---

# 12. P1：208 个 unmatched Face 的完整空间重构

## 12.1 匹配守恒

```text
T120_FACE_COUNT=702
T360_FACE_COUNT=494
UNIQUE_ONE_TO_ONE_MATCH_COUNT=494
T120_UNMATCHED_FACE_COUNT=208
T360_UNMATCHED_FACE_COUNT=0
AMBIGUOUS_GROUP_COUNT=0
T120_UNSUPPORTED_FACE_COUNT=0
T360_UNSUPPORTED_FACE_COUNT=0
T120_DUPLICATE_SIGNATURE_FACE_COUNT=0
T360_DUPLICATE_SIGNATURE_FACE_COUNT=0
```

## 12.2 总体区域

```text
UNMATCHED_REGION_AREA_SUM_MM2=1968000
UNMATCHED_REGION_AREA_MIN_MM2=1230
UNMATCHED_REGION_AREA_MAX_MM2=19270

UNMATCHED_REGION_BBOX=
LOW=(2316.629859,1250.311646,0)
HIGH=(3636.629859,1300.311646,3000)

UNMATCHED_REGION_PRINCIPAL_COUNTS=X=208
```

全部 208 个 Face 都是 X 向竖直平面。

## 12.3 16 个 X 平面层级

每个层级 13 个 unmatched Face：

```text
X=2316.629859
X=2376.629859
X=2496.629859
X=2556.629859
X=2676.629859
X=2736.629859
X=2856.629859
X=2916.629859
X=3036.629859
X=3096.629859
X=3216.629859
X=3276.629859
X=3396.629859
X=3456.629859
X=3576.629859
X=3636.629859
```

这些层级对应 8 对交错竖向内部板面位置。

## 12.4 连通分量

```text
UNMATCHED_REGION_CONNECTED_COMPONENT_COUNT=16
```

每个分量：

```text
FACE_COUNT=13
AREA_MM2=123000
Z_RANGE=0..3000
```

Y 范围交错为两类：

```text
1250.311646..1291.311646
1259.311646..1300.311646
```

守恒：

```text
UNMATCHED_COMPONENT_FACE_CONSERVATION=YES
UNMATCHED_COMPONENT_AREA_CONSERVATION=YES
```

## 12.5 与 12 个 aligned Datum 的关系

每个 Datum plane-10..21：

```text
COPLANAR_FACE_COUNT=0
BOUNDARY_INTERSECTION_FACE_COUNT=32
```

共：

```text
UNMATCHED_DATUM_OVERLAP_DATUM_COUNT=12
```

即 16 个竖向 unmatched 组件被 12 个 Z 向最终拓扑层级分段。

## 12.6 P1 最终结论

```text
REMOVE_FACE_REGION_RECONSTRUCTION=COMPLETE
P1_FACE_COUNT_DIFFERENCE_ACCOUNTED_FOR=YES
EXPECTED_DIFFERENCE=208
ACCOUNTED_DIFFERENCE=208
RESIDUAL_DIFFERENCE=0
REMOVE_FACES_FEATURE_SPATIAL_ASSOCIATION=STRONG
REMOVE_FACES_ORIGINAL_SELECTION_CONFIRMED=NO
```

允许：

```text
最终几何上，T360 相对 T120 缺失的 208 个 Face 已完整识别和空间重构。
```

禁止：

```text
Remove faces-1 原始 target-face 列表已经读取。
Remove faces-1 的历史选面已直接确认。
```

---

# 13. Copy2 的完整 Face 双射

## 13.1 Copy2 vs 普通 `c-s-shell`

```text
UNIQUE_FACE_PAIR_COUNT=702
FACE_BIJECTION_COMPLETE=YES
PRINCIPAL_CLASS_MISMATCH_COUNT=0
NORMAL_MISMATCH_COUNT=0
```

## 13.2 Copy2 vs `c-s-shell-Copy`

```text
UNIQUE_FACE_PAIR_COUNT=702
FACE_BIJECTION_COMPLETE=YES
PRINCIPAL_CLASS_MISMATCH_COUNT=0
NORMAL_MISMATCH_COUNT=0
```

因此：

```text
COPY2_FACE_TOPOLOGY_BIJECTION=COMPLETE
```

三个 T120 Part 具有相同的最终 rank-topology，但度量几何不同。

---

# 14. 三个 T120 Part 的坐标层级

三者均为：

```text
X_LEVEL_COUNT=27
Y_LEVEL_COUNT=4
Z_LEVEL_COUNT=14
COORDINATE_LEVEL_COUNTS_ALL_MATCH=YES
```

这表示：

```text
有序坐标层级数量一致
Face 顶点层级组合一致
```

不表示绝对坐标或面积相同。

---

# 15. Copy2 相对普通 `c-s-shell` 的纯几何关系

## 15.1 X

27 个 X 层级中：

```text
rank 0:
2180.629859 - 2176.629859 = +4 mm

rank 26:
3772.629859 - 3776.629859 = -4 mm
```

其余 25 个内部层级：

```text
delta=0
```

结论：

```text
X-min 外边界向内 4 mm
X-max 外边界向内 4 mm
内部 X 层级不变
```

## 15.2 Y

| Rank | Copy2 | 普通钢壳 | 差值 |
|---:|---:|---:|---:|
| 0 | 1254.311646 | 1250.311646 | +4 |
| 1 | 1255.311646 | 1259.311646 | -4 |
| 2 | 1295.311646 | 1291.311646 | +4 |
| 3 | 1296.311646 | 1300.311646 | -4 |

结论：

```text
Y-min 外边界向内 4 mm
Y-max 外边界向内 4 mm
两个内部 Y 层级重新定位
```

## 15.3 Z

14 个 Z 层级全部相同：

```text
0
235
265
735
765
1235
1265
1735
1765
2235
2265
2735
2765
3000
```

## 15.4 Face 对度量统计

Copy2 vs 普通 `c-s-shell`：

```text
PAIR_COUNT=702
X_FACE_PLANE_OFFSET_DELTA_DISTRIBUTION_MM=
-4:13;0:325;4:13

Y_FACE_PLANE_OFFSET_DELTA_DISTRIBUTION_MM=
-4:169;4:182

AREA_RATIO_MIN=0.84
AREA_RATIO_MAX=1
AREA_RATIO_MEAN=0.991164021164

CENTROID_DELTA_LENGTH_MIN_MM=4
CENTROID_DELTA_LENGTH_MAX_MM=4.472135955
CENTROID_DELTA_LENGTH_MEAN_MM=4.0349730337

BBOX_SPAN_DELTA_MIN_MM=-8
BBOX_SPAN_DELTA_MAX_MM=0
```

## 15.5 当前最精确分类

```text
COPY2_PURE_GEOMETRY_RELATION=
UNIFORM_OUTER_BOUNDARY_INSET_WITH_INTERNAL_Y_LEVEL_REPOSITIONING

COPY2_OUTER_BOUNDARY_INSET_DISTANCE_MM=4
COPY2_X_BOUNDARY_INSET_CONTRACT=YES
COPY2_Y_BOUNDARY_AND_INTERNAL_LEVEL_CONTRACT=YES
COPY2_Z_LEVELS_UNCHANGED_CONTRACT=YES
COPY2_GLOBAL_UNIFORM_OFFSET_TRANSFORMATION=NO
COPY2_GLOBAL_AFFINE_SCALING=NO
```

---

# 16. Copy2 相对 `c-s-shell-Copy`

X、Y 层级差异与普通 `c-s-shell` 对比相同。

Z：

```text
0 vs 0: 0

235 vs 240: -5
265 vs 260: +5

735 vs 740: -5
765 vs 760: +5

1235 vs 1240: -5
1265 vs 1260: +5

1735 vs 1740: -5
1765 vs 1760: +5

2235 vs 2240: -5
2265 vs 2260: +5

2735 vs 2740: -5
2765 vs 2760: +5

3000 vs 3000: 0
```

合同：

```text
COPY2_VS_C_S_SHELL_COPY_PERIODIC_Z_PLUS_MINUS_5_CONTRACT=YES
```

Face 度量：

```text
AREA_RATIO_MIN=0.8225
AREA_RATIO_MAX=1.5
AREA_RATIO_MEAN=1.20877535273

CENTROID_DELTA_LENGTH_MIN_MM=4
CENTROID_DELTA_LENGTH_MAX_MM=5.12347538298
CENTROID_DELTA_LENGTH_MEAN_MM=4.14453111351

BBOX_SPAN_DELTA_MIN_MM=-10
BBOX_SPAN_DELTA_MAX_MM=10
```

Copy2 在 Z 向更接近普通 `c-s-shell`，但这仍不证明历史复制来源。

---

# 17. Copy2 仍未确认的语义

必须保持：

```text
COPY2_PHYSICAL_SURFACE_RELATION=NOT_CONFIRMED
COPY2_HISTORICAL_ROLE=NOT_CONFIRMED
RELATION_TO_STEEL_THICKNESS=NOT_CONFIRMED
COPY_SOURCE_CONFIRMED_BY_PUBLIC_API=NO
P2_DELETION_AUTHORIZED=NO
```

禁止声称：

```text
Copy2 是钢壳内表面
Copy2 是钢壳外表面
Copy2 是钢壳中面
Copy2 是 UHPC 核心边界
4 mm 已证明就是钢板厚度偏置
Copy2 由 c-s-shell 直接复制
Copy2 由 c-s-shell-Copy 直接复制
Copy2 是冗余 Part，可以删除
```

---

# 18. Analysis 孤立网格坐标旁证

## 18.1 T120 Analysis

```text
NODE_COUNT=10168
ELEMENT_COUNT=10004
ELEMENT_TYPE_COUNTS=S4R=10004

MESH_BBOX=
LOW=(2176.62988281,1250.31164551,0)
HIGH=(3776.62988281,1300.31164551,3000)

ANALYSIS_X_LEVEL_COUNT=33
ANALYSIS_Y_LEVEL_COUNT=13
ANALYSIS_Z_LEVEL_COUNT=62
```

## 18.2 T360 Analysis

```text
NODE_COUNT=6200
ELEMENT_COUNT=6100
ELEMENT_TYPE_COUNTS=S4R=6100

MESH_BBOX=
LOW=(2176.62988281,1250.31164551,0)
HIGH=(3776.62988281,1300.31164551,3000)

ANALYSIS_X_LEVEL_COUNT=33
ANALYSIS_Y_LEVEL_COUNT=13
ANALYSIS_Z_LEVEL_COUNT=62
```

## 18.3 容差解释

BASE：

```text
1e-6 mm
```

Native 与 MeshNode 的坐标存储差约：

```text
2.4e-5 mm
```

所以 BASE 下 X 层级不能逐项匹配。

RELAXED：

```text
1e-4 mm
```

结果：

```text
MISSING_NATIVE_X_LEVELS_IN_ANALYSIS_AT_RELAXED=NONE
MISSING_NATIVE_Y_LEVELS_IN_ANALYSIS_AT_RELAXED=NONE
MISSING_NATIVE_Z_LEVELS_IN_ANALYSIS_AT_RELAXED=NONE

NATIVE_GEOMETRY_LEVELS_REFLECTED_IN_ANALYSIS_MESH_AT_RELAXED=YES
ANALYSIS_MESH_COORDINATE_EVIDENCE_ACCEPTED=YES
```

证据角色：

```text
ANALYSIS_MESH_EVIDENCE_ROLE=
CORROBORATIVE_NOT_DIRECT_COPY_PROOF

DIRECT_COPY_CONFIRMED=NO
```

---

# 19. Module-3 只读安全最终通过

revision 2 前后：

```text
MODEL_NAMES_UNCHANGED=YES
JOB_NAMES_UNCHANGED=YES
MDB_PATH_NAME_UNCHANGED=YES
WORKING_DIRECTORY_UNCHANGED=YES

PART_NAMES_UNCHANGED=YES
INSTANCE_NAMES_UNCHANGED=YES
ASSEMBLY_FEATURE_NAMES_UNCHANGED=YES
ASSEMBLY_FEATURE_IDS_UNCHANGED=YES

PART_FEATURE_NAMES_UNCHANGED=YES
PART_FEATURE_IDS_UNCHANGED=YES
PART_DATUM_KEYS_UNCHANGED=YES
PART_SET_NAMES_UNCHANGED=YES
PART_SURFACE_NAMES_UNCHANGED=YES

READ_ONLY_INVARIANTS=PASS
```

并且：

```text
MODEL_MODIFICATION_ATTEMPTED=NO
FEATURE_MODIFICATION_ATTEMPTED=NO
INSTANCE_MODIFICATION_ATTEMPTED=NO
FILE_WRITE_ATTEMPTED=NO
MDB_SAVE_ATTEMPTED=NO
JOB_ACTION_ATTEMPTED=NO
```

日志中的：

```text
模型数据库已保存到
C:\03SCI\abaqus-UCFT test\GS_boundary.cae
```

出现在 `MODULE_3_BEGIN` 之前，属于外部或人工保存，不是脚本内部保存。

后续文件哈希基线应采用该次保存后的 CAE。

---

# 20. 当前仍开放的问题

Module-3 成功后仍未确认：

```text
ORIGINAL_PARTITION_FEATURE_INPUT_AUDITED=NO
ORIGINAL_PARTITION_SELECTION_AUDITED=NO
PARTITION_FEATURE_TO_DATUM_DIRECT_MAPPING_AUDITED=NO

REMOVE_FACES_ORIGINAL_SELECTION_CONFIRMED=NO
FEATURE_FULL_PARAMETER_AUDITED=NO

COPY2_PHYSICAL_SURFACE_RELATION=NOT_CONFIRMED
COPY2_HISTORICAL_ROLE=NOT_CONFIRMED
COPY_SOURCE_CONFIRMED_BY_PUBLIC_API=NO

DIRECT_COPY_CONFIRMED=NO
```

这些开放项不得通过名称、尺寸巧合、Feature ID 或经验补齐。

---

# 21. 当前永久禁止的过度结论

```text
Remove faces-1 的原始选面已经读取。
Remove faces-1 已被证明为唯一历史原因。
12 个 Partition face-* 已与 12 个 Datum 逐一直接映射。
Copy2 是钢壳内表面。
Copy2 是钢壳中面。
Copy2 是 UHPC 核心边界。
4 mm 已证明为钢板厚度偏置。
Copy2 可以删除。
Analysis C-S-SHELL 已证明直接复制历史。
116 个零实体实例为损坏实例。
Feature ID 已证明严格创建时间顺序。
Module-3 通过意味着 Stage-1 可以开始。
```

---


# 22. Module-4 最终结果：壳截面、法向、偏置与网格合同

## 22.1 最终运行状态

当前有效主脚本：

```text
UCFT_SHELL_SECTION_NORMAL_OFFSET_AND_MESH_CONTRACT_AUDIT.py
SCRIPT_REVISION=1
```

最终运行日志：

```text
粘贴的文本 (1)(39).txt
LINES=1504
BYTES=51294
SHA256=3b57da1f6ac11c5e53aaf7f2404103b702665a13a5fbabe5814d0171a6055326
```

最终门禁：

```text
MODULE_4_FINAL_DECISION=PASS
MODULE_4_REQUIRED_CONTRACTS_PASS=YES
ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=NO
READ_ONLY_INVARIANTS_FINAL=PASS
MODULE_4_COMPLETED_SUCCESSFULLY
MODULE_4_RERUN_REQUIRED=NO
SCRIPT_END=NORMAL
```

Module-4 的“required contracts pass”和“全部问题完全解决”必须分开理解。前者为 YES，后者为 NO；开放证据边界不构成 Module-4 失败。

## 22.2 壳截面合同

已审计 8 个 `HomogeneousShellSection`：

```text
T120 Native: Q355-4mm
T360 Native: Q355-4mm

T120 Analysis:
Section-5-_PICKEDSET61
Section-6-_I2
Section-7-_I3

T360 Analysis:
Section-5-_PICKEDSET61
Section-6-_I2
Section-7-_I3
```

统一成员：

```text
MATERIAL=Q355
THICKNESS_MM=4
NUM_INT_PTS=5
THICKNESS_TYPE=UNIFORM
PRE_INTEGRATE=OFF
POISSON_DEFINITION=DEFAULT
POISSON=0.5
INTEGRATION_RULE=SIMPSON
TEMPERATURE=GRADIENT
IDEALIZATION=NO_IDEALIZATION
USE_DENSITY=OFF
DENSITY=0
```

合同：

```text
SHELL_SECTION_TARGET_COUNT=8
SHELL_SECTION_MATERIAL_RESOLUTION=YES
NATIVE_T120_T360_SECTION_SIGNATURE_MATCH=YES
NATIVE_SECTION_THICKNESS_IS_4_MM=YES
ANALYSIS_T120_T360_SECTION_PAIRS_MATCH=YES
ANALYSIS_THICKNESSES_MATCH_NATIVE=YES
SHELL_SECTION_MEMBER_CONTRACT=YES
```

## 22.3 SectionAssignment 与参考面偏置

目标壳赋值总数：

```text
GLOBAL_TARGET_SHELL_ASSIGNMENT_COUNT=14
```

所有目标赋值均满足：

```text
REGION_RESOLVED=YES
SECTION_RESOLVED=YES
SUPPRESSED=False
THICKNESS_ASSIGNMENT=FROM_SECTION
```

T120/T360 普通钢壳：

```text
_PickedSet139:
faces=377
elements=3904
offsetType=BOTTOM_SURFACE
reference shift=-2 mm

_PickedSet61:
T120 faces=325, elements=6100
T360 faces=117, elements=2196
offsetType=MIDDLE_SURFACE
reference shift=0
```

差值：

```text
T120_T360_MIDDLE_REGION_FACE_DIFFERENCE=208
T120_T360_MIDDLE_REGION_ELEMENT_DIFFERENCE=3904
```

Copy 与 Copy2：

```text
Copy _PickedSet139:
BOTTOM_SURFACE
reference shift=-2 mm

Copy2 _PickedSet139:
TOP_SURFACE
reference shift=+2 mm

TOP_MINUS_BOTTOM_SEPARATION=4 mm
SEPARATION_EQUALS_SECTION_THICKNESS=YES
```

`_PickedSet61` 在 Copy 与 Copy2 中均为 `MIDDLE_SURFACE`，参考面位移均为 0。

## 22.4 Copy2 偏置几何关系

全部比较在 `STRICT / BASE / RELAXED` 三档容差下稳定，Face 配对无歧义。

普通 `c-s-shell` vs Copy2：

```text
_PickedSet139:
pair count=377
normal projection=4 mm for all pairs
normal-component match=YES
pure-normal pairs=325
additional-tangential pairs=52
tangential residual max=2 mm

_PickedSet61:
pair count=325
normal projection=0
tangential residual=4 mm for all pairs
pure-normal translation=NO
```

`c-s-shell-Copy` vs Copy2：

```text
_PickedSet139:
pair count=377
normal projection=4 mm
pure-normal pairs=275
tangential residual max=3.20156211872 mm

_PickedSet61:
pair count=325
normal projection=0
tangential residual=4.0...4.71699056603 mm
```

锁定：

```text
COPY2_PICKEDSET139_NORMAL_COMPONENT_ASSOCIATION=STRONG
COPY2_GLOBAL_PURE_NORMAL_OFFSET_TRANSFORMATION=NO
COPY2_COMPLETE_GEOMETRY_CAUSAL_RELATION=NOT_CONFIRMED
```

不得把整个 Copy2 解释为全部 Face 沿法向平移 4 mm。

## 22.5 网格合同

T120：

```text
NODES=10168
ELEMENTS=10004
ELEMENT_TYPE=S4R
NORMAL_COUNTS:
+X=6344
-X=244
+Y=1708
-Y=1708
```

T360：

```text
NODES=6200
ELEMENTS=6100
ELEMENT_TYPE=S4R
NORMAL_COUNTS:
+X=2440
-X=244
+Y=1708
-Y=1708
```

Native 与 Analysis：

```text
T120_NATIVE_ANALYSIS_MESH_MATCH=YES
T360_NATIVE_ANALYSIS_MESH_MATCH=YES
```

全部 Native Face—Element 关系：

```text
FACE_NORMAL_FLIPPED_COUNT=0
INVALID_FACE_NORMAL_COUNT=0
DUPLICATE_FACE_ELEMENT_ASSOCIATION_COUNT=0
FACE_DOT_ELEMENT_NEGATIVE_COUNT=0
FACE_DOT_ELEMENT_ZERO_COUNT=0
```

T120/T360 差异：

```text
ELEMENT_COUNT_DIFFERENCE=3904
POSITIVE_X_NORMAL_COUNT_DIFFERENCE=3904
REMOVED_ELEMENT_NORMAL_CLASS_CONTRACT=YES
```

## 22.6 网格种子合同

活动 Native 实例：

```text
T120 c-s-shell-1:
edges=1458

T360 c-s-shell-1:
edges=1026
```

两者全局种子：

```text
SIZE=50
DEFAULT_SIZE=30
DEVIATION_FACTOR=0.1
MIN_SIZE_FACTOR=0.1
```

全部 Edge 均已查询：

```text
T120 EDGE_SEED_QUERY_COUNT=1458
T360 EDGE_SEED_QUERY_COUNT=1026
```

唯一 Edge seed 签名：

```text
METHOD=NONE
NUMBER=0
AVERAGE_SIZE=0.0
CONSTRAINT=NONE
DEVIATION=NONE
MINIMUM=NONE
```

当前边界：

```text
MESH_CONTROL_PUBLIC_API_AUDITED=NO
```

## 22.7 MaterialOrientation 与 1159 个方向警告

全部 7 个 Orientation 均通过：

```text
5 GLOBAL
2 SYSTEM
AXIS=AXIS_2
SELECTED_AXIS=(0,1,0)
```

有网格的四个目标：

```text
ORIENTATION_REGION_ELEMENT_COUNT=1281
SELECTED_AXIS_DOT_NORMAL_POSITIVE_COUNT=122
SELECTED_AXIS_DOT_NORMAL_NEGATIVE_COUNT=1159
SELECTED_AXIS_DOT_NORMAL_ZERO_COUNT=0
```

Native 区域：

```text
_PickedSet4
subset of _PickedSet139
overlap with _PickedSet61=0
```

Analysis 区域：

```text
_PickedSet9
overlap with _I3=1281
overlap with _PICKEDSET61=0
overlap with _I2=0
```

锁定：

```text
HISTORICAL_WARNING_CURRENT_MODEL_MECHANISM_ASSOCIATION=STRONG
HISTORICAL_WARNING_CAUSAL_IDENTITY_CONFIRMED=NO
NORMAL_FLIP_AUTHORIZED=NO
ORIENTATION_DELETION_AUTHORIZED=NO
```

## 22.8 KeywordBlock 证据边界

运行时合同：

```text
sieBlocks accepted runtime type=list or tuple
KEYWORDBLOCK_RUNTIME_CONTRACT=YES
```

已初始化模型：

```text
T120 Native: 703 blocks
T360 Native: 703 blocks
T120 Analysis: 762 blocks
```

以上三个模型均确认：

```text
*NORMAL count=0
element-normal keyword count=0
node line with normal components count=0
```

T360 Analysis：

```text
sieBlocks count=0
KEYWORDBLOCK_INITIALIZED=NO
NORMAL_DEFINITION_ABSENCE_INFERENCE_ALLOWED=NO
```

因此：

```text
T360_ANALYSIS_DIRECT_NORMAL_DEFINITION_ABSENCE_CONFIRMED=NO
```

这是证据边界，不是失败。

## 22.9 Module-4 开放证据边界

```text
OPEN_EVIDENCE_BOUNDARY_1=
T360_ANALYSIS_KEYWORDBLOCK_UNINITIALIZED

OPEN_EVIDENCE_BOUNDARY_2=
T360_ANALYSIS_DIRECT_NODAL_NORMAL_ABSENCE_NOT_CONFIRMED

OPEN_EVIDENCE_BOUNDARY_3=
COPY2_COMPLETE_GEOMETRY_CAUSAL_RELATION_NOT_CONFIRMED

OPEN_EVIDENCE_BOUNDARY_4=
HISTORICAL_WARNING_CAUSAL_IDENTITY_NOT_CONFIRMED

OPEN_EVIDENCE_BOUNDARY_5=
MESH_CONTROL_RUNTIME_CONTRACT_NOT_AUDITED
```

## 22.10 Module-4 只读安全

```text
MODEL_NAMES_UNCHANGED=YES
JOB_NAMES_UNCHANGED=YES
MDB_PATH_NAME_UNCHANGED=YES
WORKING_DIRECTORY_UNCHANGED=YES
MODEL_SECTION_PART_ORIENTATION_KEYWORDBLOCK_STATE_UNCHANGED=YES
READ_ONLY_INVARIANTS=PASS
READ_ONLY_INVARIANTS_FINAL=PASS
```

---

# 23. 下一模块固定范围

当前唯一下一模块：

```text
MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT
```

建议中文名称：

```text
Module-5：材料、截面与本构合同审计
```

选择该模块作为下一步的原因：

1. Module-4 仅完整关闭了钢壳 `Q355-4mm` 壳截面及其偏置/网格合同；
2. 参数化重建仍缺少全部材料仓库及全部非目标壳截面的可重建数据；
3. 在装配、相互作用、约束、分析步和荷载审计之前，必须先冻结材料—截面—Part 的承载属性链；
4. 不得仅凭材料名称或 Section 名称重建本构。

Module-5 应覆盖四个精确目标模型中的：

1. 全部 `materials` repository 名称、数量和运行时类型；
2. 全部 `sections` repository 名称、数量和运行时类型；
3. 每个 Section 的材料链接、厚度/面积/梁参数及其他类型特有成员；
4. 每个 Part 的全部 SectionAssignment 与 Section repository 的闭合关系；
5. 实际存在的材料行为对象类型清单；
6. 材料行为的类型特有直接成员和表格数据；
7. T120 vs T360 Native 的材料/截面完整一致性；
8. T120 vs T360 Analysis 的材料/截面完整一致性；
9. Native vs Analysis 的材料与截面映射关系；
10. 表格行数、列数、数据类型、顺序和重复项；
11. 温度、场变量或应变率依赖维度；
12. 密度、弹性、塑性、损伤、混凝土塑性损伤等行为——仅在实际存在时审计；
13. 所有只读不变量。

第一步不得直接生成主脚本。应先生成：

```text
MODULE_5_MATERIAL_SECTION_TYPE_INVENTORY_PREFLIGHT_PROBE
```

其目的仅是确定实际存在的 Section 类型和 Material behavior 类型，再据此建立唯一的类型特有 API 合同。

---

# 24. Module-5 前的严格边界

不得直接认定：

```text
材料名称相同 = 本构数据相同
Section 名称相同 = Section 成员相同
Native 与 Analysis 材料完全一致
T120 与 T360 材料完全一致
Q355 仅包含 Elastic/Plastic
UHPC 必然采用 CDP
任何表格单位可由数值自动推断
任何材料参数在物理上正确
未找到某成员 = 该行为不存在
```

必须执行：

```text
需求合同确认
→ 运行时类型清单探针
→ 官方 API/运行时合同核验
→ 类型特有前置探针
→ PRE-CODE VERIFICATION REPORT
→ 静态逻辑审计
→ 风险排除
→ 主脚本生成
→ 逐函数复核
→ 完整脚本运行
```

禁止反射 API、异常式成员猜测、多个候选参数轮流调用以及任何模型修改。

---

# 25. Stage-0B 锁定状态

Module-4 通过后，以下状态仍不变：

```text
PICKLE_SELF_TEST_PASS=True
SOURCE_FREEZE_PASS=False
STAGE1_READY_AFTER_MANUAL_CLEANUP=False
STAGE1_BUILD_AUTHORIZED_NOW=False
```

不得开始 Stage-1。

---

# 26. 新对话启动指示

将本文件上传到新对话后，输入：

```text
请完整读取《UCFT_Abaqus参数化重建_阶段成果总汇_Module1-Module4通过_下一模块材料截面本构合同_20260721.md》。

本轮先只做连续工程任务状态核对，不生成主脚本。请依次复述：

1. Module-1、Module-2、Module-3、Module-4 的最终 PASS 状态；
2. Module-4 主脚本名称、revision 和最终 SCRIPT_END=NORMAL；
3. 8 个目标壳截面的统一 Q355、4 mm、SIMPSON、5 积分点合同；
4. 14 个目标壳 SectionAssignment 的区域和参考面偏置合同；
5. T120/T360 `_PickedSet61` 的 208 Face 与 3904 Element 差异；
6. Copy/Copy2 `_PickedSet139` 的 BOTTOM/TOP 和 4 mm 理论间距；
7. Copy2 `_PickedSet139` 的 4 mm 法向分量与非全局纯法向变换；
8. T120/T360 Native 与 Analysis 的 S4R 网格、节点/单元数量和法向分布；
9. 两个 Native 实例的全 Edge seed 查询结果；
10. 1281 个 Orientation 区域中 122 同向、1159 反向的稳定结果；
11. Native `_PickedSet4` 与 Analysis `_PickedSet9/_I3` 的对应；
12. KeywordBlock 三个模型已初始化、T360 Analysis 未初始化的证据边界；
13. Module-4 的五个开放证据边界；
14. Stage-0B 的三个 False；
15. 当前唯一下一模块：
    MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT。

核对无误后，只进入 Module-5 的：
需求合同确认
→ 材料/截面运行时类型清单探针合同
→ PRE-CODE VERIFICATION REPORT。

不得重新运行 Module-1—Module-4；
不得直接修改 CAE；
不得开始 Stage-1；
不得根据名称猜测材料行为或本构表格。
```

---

# 27. 当前最终锁定块

```text
MODULE_1=PASS
MODULE_2=PASS
MODULE_3=PASS
MODULE_4=PASS

MODULE_4_CURRENT_SCRIPT=
UCFT_SHELL_SECTION_NORMAL_OFFSET_AND_MESH_CONTRACT_AUDIT.py

MODULE_4_REQUIRED_CONTRACTS_PASS=YES
MODULE_4_ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=NO
MODULE_4_READ_ONLY_SAFETY=PASS
MODULE_4_RERUN_REQUIRED=NO

SHELL_SECTION:
TARGET_COUNT=8
MATERIAL=Q355
THICKNESS_MM=4
NUM_INT_PTS=5
INTEGRATION_RULE=SIMPSON
CONTRACT=PASS

SHELL_ASSIGNMENT:
TARGET_COUNT=14
REGION_RESOLUTION=PASS
SECTION_RESOLUTION=PASS
T120_T360_MIDDLE_FACE_DIFFERENCE=208
T120_T360_MIDDLE_ELEMENT_DIFFERENCE=3904
COPY_COPY2_TOP_BOTTOM_SEPARATION_MM=4
CONTRACT=PASS

OFFSET_GEOMETRY:
FACE_BIJECTION=PASS
TOLERANCE_STABILITY=PASS
PICKEDSET139_NORMAL_COMPONENT_MM=4
GLOBAL_PURE_NORMAL_TRANSFORMATION=NO
COMPLETE_CAUSAL_RELATION_CONFIRMED=NO
CONTRACT=PASS

MESH:
T120_NODES=10168
T120_ELEMENTS=10004
T360_NODES=6200
T360_ELEMENTS=6100
ELEMENT_TYPE=S4R
NATIVE_ANALYSIS_MATCH=YES
REMOVED_POSITIVE_X_ELEMENT_COUNT=3904
CONTRACT=PASS

SEED:
T120_EDGE_COUNT=1458
T360_EDGE_COUNT=1026
SIZE=50
DEFAULT_SIZE=30
DEVIATION_FACTOR=0.1
MIN_SIZE_FACTOR=0.1
ALL_EDGES_QUERIED=YES
CONTRACT=PASS

ORIENTATION:
TARGET_COUNT=7
SELECTED_AXIS=(0,1,0)
MESHED_REGION_ELEMENT_COUNT=1281
POSITIVE_COUNT=122
NEGATIVE_COUNT=1159
NATIVE_ANALYSIS_MATCH=YES
HISTORICAL_CAUSAL_IDENTITY_CONFIRMED=NO
CONTRACT=PASS

KEYWORD_EVIDENCE:
INITIALIZED_MODEL_COUNT=3
UNINITIALIZED_MODEL_COUNT=1
T360_ANALYSIS_ABSENCE_CONFIRMED=NO
CONTRACT=PASS_WITH_PUBLIC_API_EVIDENCE_BOUNDARY

READ_ONLY_SAFETY=PASS

NEXT_MODULE=
MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT

NEXT_PREFLIGHT=
MODULE_5_MATERIAL_SECTION_TYPE_INVENTORY_PREFLIGHT_PROBE

PICKLE_SELF_TEST_PASS=True
SOURCE_FREEZE_PASS=False
STAGE1_READY_AFTER_MANUAL_CLEANUP=False
STAGE1_BUILD_AUTHORIZED_NOW=False
```

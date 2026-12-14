# UCFT Abaqus 参数化静力分析：历史问题总汇与 Codex 自主目标模式

**版本：2026-07-29**  
**适用软件：Abaqus R2019x / Windows / Abaqus Python 2.7**  
**建议工作目录：`C:\03SCI\abaqus-UCFT test`**  
**最终清洁工程目录：`C:\03SCI\abaqus-UCFT test\UCFT_PARAMETRIC_CANONICAL_V1`**

---

# 一、使用方法

在 Codex App、Codex CLI 或 IDE 扩展中打开：

```text
C:\03SCI\abaqus-UCFT test
```

先确认 Codex 能读取该目录、调用本机 Abaqus R2019x 命令行，并能在该目录创建文件和运行作业。

然后输入：

```text
/goal
```

把本文件第八章“Codex Goal Mode 完整指示词”作为目标内容。

本任务必须作为一个持续目标运行，而不是每完成一个小脚本就停止等待用户运行。Codex应自己：

```text
读取文件
→ 调用 Abaqus/CAE noGUI
→ 构建/修改模型
→ 提交 Data Check
→ 提交求解
→ 读取 dat/msg/sta/odb
→ 诊断
→ 修改
→ 重算
→ 回归验证
→ 输出最终工程
```

用户只负责：

1. 首次授予必要的本地目录和 Abaqus 命令执行权限；
2. 遇到许可证、系统登录、管理员权限或硬件故障时介入；
3. 最终审核工程结果，不承担中间脚本运行和日志搬运。

---

# 二、最终工程目标

建立一个独立、可复现、可批量运行的 UCFT 板 Abaqus 参数化静力分析系统。

输入参数至少包括：

```text
整板宽度 B
整板厚度 H
整板宽厚比 B/H
试件长度 L
整板长宽比 L/B
钢壳厚度 ts
UHPC 厚度 tc
PBL 间距
PBL 数量
PBL 高度与厚度
子板净宽 b
子板宽厚比 b/ts
钢材等级及完整材性
UHPC 等级及完整材性
初始缺陷幅值与模态来源
加载位移
网格参数
求解控制参数
```

输出至少包括：

```text
完整 RF3—U3 曲线
极限承载力 Nu
Nu 对应位移
峰前刚度
峰后路径
钢壳局部屈曲位置与时刻
整体变形模式
UHPC 压缩损伤与拉伸损伤
钢材屈服区
端部传力与反力平衡
收敛/增量历史
接触状态
Tie/Embedded/Coupling 状态
能量或稳定化审计
结果质量等级
```

系统必须支持任意合法参数组合，而不是只能复制 T120/T360。

---

# 三、模型物理对象和建模边界

## 3.1 五类核心对象

正式模型只围绕以下对象建立：

```text
UHPC：c-c
钢壳及一体化 PBL：c-s-shell
销轴：Part-27
销轴—钢壳叉形连接器：Part-25
GS 通用刚度加载/支承单元：GS_SHELL_PART_V23
```

## 3.2 淘汰对象

```text
DB
DB-Jiao
```

仅可作为历史边界定位证据，不进入正式参数化结构本体。

## 3.3 坐标与方向

当前项目锁定：

```text
全局 Z：加载方向，也是 Part-27 销轴轴线方向
全局 X：板宽方向、非加载边法向
全局 Y：板厚方向
```

后续任何脚本必须在建模后自动核验实例包围盒、主轴和加载方向，禁止仅靠名称假定。

---

# 四、权威依据与决策优先级

遇到冲突时按以下顺序裁决：

```text
第1级：力学目标和试验边界条件
第2级：Abaqus R2019x 官方手册及官方验证算例
第3级：周思铭博士论文对 GS 方法的物理描述
第4级：已成功完成并经 ODB/dat 验证的模型行为
第5级：历史源 CAE/INP 的对象实现细节
第6级：论坛、博客和经验帖
```

不得再把“与某个源模型对象名称完全一致”当成正确性的充分条件。

论坛资料可用于：

```text
查找典型操作路径
识别常见错误
发现可能的求解控制方法
```

但不得替代官方 API/关键词合同和力学判断。

---

# 五、Abaqus 官方语义必须锁定

## 5.1 Coupling

Coupling 的本质是：

```text
reference node
↔
surface 上的一组节点
```

Kinematic Coupling 对被选择自由度施加刚体运动学关系。

当前 GS 合同：

```text
U1 = ON
U2 = ON
U3 = ON
UR1 = OFF
UR2 = ON
UR3 = ON
couplingType = KINEMATIC
influenceRadius = WHOLE_SURFACE
localCsys = None
```

周论文释放 UR1 的物理含义：

```text
允许 GS 沿板宽方向不同位置产生所需转动，
避免把试件端部人为刚化成完整刚性端板。
```

必须注意：

```text
_PickedSet 名称本身不等于失效；
命名 Set 本身也不保证约束生效。
```

只要生成的 surface 包含正确节点，理论上 Coupling 应执行。若 RP 移动而 coupled nodes 不动，应优先检查：

```text
求解器是否忽略/削弱/移除了约束
同一节点是否参加多个 kinematic/Tie/MPC/Equation/BC
约束表面是否被正确写入输入
约束是否在正确模型和分析步中激活
ODB读取集合是否对应实际约束节点
约束节点是否作为其他约束的从属自由度被消元
Explicit 的多重运动学约束是否按惩罚平均化
Standard 的过约束检查是否移除了 Coupling
```

## 5.2 Tie

Tie 用于消除两个表面之间的相对运动。必须明确：

```text
secondary surface
main surface
position tolerance
adjust
rotational DOFs
shell thickness effect
surface-to-surface 或 node-to-surface
```

不能通过“增加更多 Tie”解决不明原因的载荷路径问题。

必须自动检查：

```text
secondary nodes 总数
实际 tied nodes
not tied nodes
secondary nodes 与 Coupling surface 的交集
secondary nodes 与 BC 节点的交集
重复 Tie 的交集
```

## 5.3 过约束

同一节点同时参加以下对象时，必须进行约束图审计：

```text
Kinematic Coupling
Tie
MPC
Equation
Rigid Body
Embedded
Boundary Condition
Connector
```

Codex必须构建“节点—约束二部图”，输出每个节点参与的约束数量和类型。

不得只搜索 `***WARNING`；还要检查：

```text
ignored
removed
not enforced
penalty
average sense
overconstraint
redundant
dependent node
zero pivot
numerical singularity
```

## 5.4 General Stiffness Shell

GS 使用 GeneralStiffnessSection，包含完整 21 项壳截面刚度矩阵。

当前 T120 参数记录：

```text
(1030000.0,
 0.0,
 1030000.0,
 0.0,
 0.0,
 396150.0,
 0.0,
 0.0,
 0.0,
 2.145833,
 0.0,
 0.0,
 0.0,
 0.0,
 2145833000000.0,
 0.0,
 0.0,
 0.0,
 0.0,
 0.0,
 1.650625)
```

但 T120 与 T360 源模型存在小数精度差异。正式参数化系统不得简单选择某一源值，而应从周论文给出的六类物理刚度和修正系数重建刚度矩阵，并通过单位、对称性、正定性/半正定性和单元验证算例核验。

## 5.5 Static, General

正式承载力结果必须以：

```text
Abaqus/Standard
Static, General
NLGEOM = ON
位移控制
自动增量
连续加载至 15 mm 或明确越过峰值并获得足够峰后路径
```

为主线。

0.3 mm 只能作为起步门槛，不能作为静力方法通过的最终依据。

Explicit只用于：

```text
机制诊断
接触/约束验证
必要时的准静态后备方案
```

只有在 Standard 的失败被分类、修复尝试闭合且仍无法获得可信路径后，才允许把 Explicit 升格为正式后备。

---

# 六、历史问题总汇

## 6.1 项目层面问题

### P-01：核心对象认知曾被历史 DB/DB-Jiao 带偏

状态：

```text
已纠正
```

正式对象已锁定为五类核心部件。

### P-02：长期把“复制源模型”当成参数化重建目标

后果：

```text
对象名称和内部编号被过度重视
不同源模型之间的矛盾被反复追踪
物理合同和官方语义反而退居其次
```

状态：

```text
本目标模式中终止该做法
```

### P-03：每个错误拆成一个新 Revision 和一次人工回传

后果：

```text
大量 REV 脚本
用户反复下载、运行、上传
缺乏自动闭环
相同问题被不同审计脚本重复读取
```

状态：

```text
必须改为单一 orchestrator + 自动诊断循环
```

---

## 6.2 几何和参数化问题

### G-01：Section 复制 API 使用错误

曾错误使用：

```text
HomogeneousSolidSection(..., objectToCopy=...)
```

R2019x 不支持该调用。

状态：

```text
已修复
```

### G-02：Part.Set 接收普通 tuple(Face) 导致特征创建失败

状态：

```text
已修复
```

### G-03：壳偏置、法向和物理界面位置混淆

已建立：

```text
外钢壳参考面
BOTTOM_SURFACE
法向向内
物理内表面—UHPC外表面间距为0
```

状态：

```text
V3R2 基线已通过
```

### G-04：PBL Embedded 节点位于 UHPC host 外

R14：

```text
1550 embedded nodes outside host
```

原因：

```text
每道 PBL 两侧皮肤节点越出 UHPC host
```

REV16采用内三排嵌入，得到：

```text
embedded elements = 4575
embedded nodes = 6200
excluded nodes = 1550
```

状态：

```text
已形成可运行修复，但参数变化时仍需几何算法重新判定，
不得硬编码固定排数。
```

### G-05：PBL/钢壳无孔与历史认知冲突

锁定：

```text
钢壳和PBL本体没有开孔；
UHPC榫来自项目所定义的实际构造认识，
不得从错误源拓扑反推孔洞。
```

---

## 6.3 材料和截面问题

### M-01：Q355 材料

冻结值：

```text
Density = 7.85e-09
Elastic = (206000, 0.3)
Plastic = 4 rows
```

### M-02：UC141 UHPC/CDP

冻结值：

```text
Density = 2.5e-09
Elastic = (43400, 0.3)
CDP = (36, 0.1, 1.16, 0.6667, 1e-05)
compression hardening = 30 rows
tension stiffening = 23 rows
compression damage = 30 rows
tension damage = 23 rows
```

### M-03：Standard与Explicit中的CDP黏性差异

正式Standard需对：

```text
mu = 0
mu = 1e-6
mu = 1e-5
```

做敏感性分析。

不得把 `1e-5` 当成无条件固定真值。

### M-04：任意材料等级参数化尚未完成

必须建立材料输入Schema，支持：

```text
钢材 fy、fu、Es、硬化曲线
UHPC fc、Ec、压缩曲线、拉伸软化/断裂能、损伤曲线、CDP参数
```

并做数据合法性检查：

```text
应变/位移序列单调
损伤变量0~1
压缩和拉伸输入符合Abaqus定义
单位一致
```

---

## 6.4 接触、Tie、Embedded问题

### C-01：钢壳—UHPC界面在不同历史模型中有 Tie/Contact 分歧

T120/T360源模型在 CP-1~CP-4 上不一致：

```text
一个使用 SurfaceToSurfaceStd/Exp
一个使用 Tie
```

状态：

```text
未通过物理原则最终裁决
```

最终应按实际界面力学选型，而不是按源模型数量选型。

### C-02：销轴—孔壁接触

12组销轴接触已建立，但正式静力系统仍需验证：

```text
初始间隙
法向接触
摩擦
轴向限位
接触穿透
销轴反力
```

### C-03：连接器—钢壳36道Tie

需保留并做自动 tied-node 审计。

### C-04：GS—UHPC与GS—钢壳的历史架构冲突

存在至少两类历史分支：

```text
分支A：
4道 GS—UHPC Tie
0道 GS—钢壳 Tie

分支B：
4道 GS—UHPC Tie
2道 GS—钢壳端部 Tie
```

不能再用“哪个源模型曾经成功”直接裁决。

必须根据GS在论文中的“底面与端部边界面Tie”含义、端部实际接触几何和传力目标建立唯一方案，并用载荷路径与反力验证。

### C-05：TIEDSTATUS后处理误判

早期脚本未正确解析 TIEDSTATUS 数据类型，导致100个节点全部进入 `other`。

锁定：

```text
不能据此判定Tie失败；
.dat中的tied node统计优先。
```

### C-06：solver_diagnostics跨段关联错误

曾把前一段263个not tied节点错误关联到新增GS—钢壳Tie。

锁定：

```text
日志解析必须按完整Constraint块和上下文边界解析，
不得按最近文本标记跨段归因。
```

---

## 6.5 GS边界与加载路径问题

### GS-01：周论文的GS基本合同

```text
GS = general stiffness shell
RP只Coupling到GS中线
U1/U2/U3/UR2/UR3耦合
UR1释放
GS与试件端部通过Tie传力
```

### GS-02：当前GS几何尺寸随参数模型改变

源T120 GS：

```text
nodes = 2313
elements = 2048
bbox = ((-25,-800,0),(25,800,0))
```

B/H参数模型GS：

```text
nodes = 369
elements = 320
bbox = ((-125,-25,0),(125,25,0))
```

必须确认GS局部轴与全局轴映射，不得仅比较节点数和名称。

### GS-03：R48五自由度Coupling出现过度转动

状态：

```text
失败
```

### GS-04：R49把Coupling改为全六自由度

结果：

```text
Data Check通过
但属于未经论文支持的诊断改动
```

### GS-05：R50短时求解仍过度转动

错误集中于GS边缘节点，UR1占主导。

### GS-06：R51增加外周Perimeter Tie

结果：

```text
只延迟错误
未解决过度转动
属于未经原著支持的新增约束
```

### GS-07：R57恢复UR1释放并删除额外GS—钢壳Tie

结果：

```text
0.1 s求解完整完成
无ErrNodeExcessRotation
过度转动消失
```

这是明确进展。

但同时：

```text
RP_LOAD U3 = 0.00116428 mm
全部369个GS_LOAD节点 U3 = 0
UHPC端部 U3 = 0
反力近似0
```

说明载荷没有进入GS/试件。

### GS-08：R57 Coupling输入看似完整但未传力

输入文件确认：

```text
ref node = RP_LOAD_GS_R49R1
surface = _PickedSet16_CNS_
*Kinematic:
1,1
2,2
3,3
5,5
6,6
```

节点审计确认：

```text
_PickedSet16 = 41 nodes
正式加载中线Set = 41 nodes
交集 = 41
完全相同
```

因此：

```text
不能把问题归因于_PickedSet名称；
不能仅通过改成命名Set就宣称根因已解决。
```

REV58的“临时Region名称导致失效”假说尚未证明，当前不得作为正式修复依据。

### GS-09：更高概率的剩余候选

Codex应一次性自动检查：

```text
Coupling节点与四道GS—UHPC Tie secondary节点的交集
Coupling节点与所有BC、MPC、Equation、Embedded、Rigid Body的交集
Explicit约束执行/惩罚平均化信息
dat/msg中被忽略、移除或弱化的约束
GS节点全6分量位移和转角
Coupling约束方程实际生成情况
RP与GS实例坐标、法向和局部轴
Tie是否把GS中线或邻近带约束到不动的主体
加载幅值和step time是否对应
```

---

## 6.6 边界条件问题

### B-01：非加载边不能无约束

长期锁定：

```text
非加载边必须模拟试验简支约束；
不能因某个源模型缺少约束就省略。
```

### B-02：销轴端面固支

每根销轴两端端面整体Coupling至中心RP，再对RP Encastre。

状态：

```text
REV9方案接受
```

### B-03：基本边界参数分支

除T120/T360基线外，参数模型采用：

```text
两侧非加载边 U2 = 0
```

仍需在最终静力模型中检查它是否准确对应试验简支，而非过约束。

### B-04：GS RP边界合同

加载端：

```text
Initial:
U1=0
U2=0
UR3=0
U3/UR1/UR2自由

Step:
U3=15 mm
```

固定端：

```text
Initial:
U1=0
U2=0
U3=0
UR3=0
UR1/UR2自由
```

必须与GS Coupling自由度联合审计，不能分开看。

---

## 6.7 网格问题

### E-01：当前单元

```text
UHPC/连接器/销轴：C3D8R
钢壳/PBL：S4R
GS：S4R
```

### E-02：Standard元素库切换

正式Standard模型必须确保所有单元库为Standard兼容设置，不能从Explicit模型复制后默认保留错误library。

### E-03：任意参数下的网格鲁棒性

需建立：

```text
基于尺寸和PBL间距的种子策略
关键区域最小单元数
端部和孔壁加密
子板每跨单元数下限
厚度方向UHPC单元层数下限
网格质量门槛
```

并做至少三档网格敏感性分析。

---

## 6.8 求解器与流程问题

### S-01：历史过度依赖Explicit

Explicit短时求解只能证明：

```text
模型可运行
约束没有立即爆炸
```

不能直接作为静力承载力结果。

### S-02：Static General曾中途停止

已有历史Standard模型曾运行到约：

```text
RP_LOAD U3 ≈ 8.499895 mm
RF3 ≈ 7.875620 MN
step time ≈ 0.53567
```

但审计分类为：

```text
POSSIBLY_OVER_CONSTRAINED_OR_KEYWORD_ERROR
```

Codex必须复现并分类该中途停止，而不是从0.3 mm重新宣称成功。

### S-03：幅值与step time不一致

历史模型出现：

```text
目标15 mm
最终仅8.5 mm
```

必须统一：

```text
Step time
Amplitude定义
BC总位移
ODB目标位移
```

### S-04：Standard主线合同

```text
Static, General
NLGEOM=ON
automatic incrementation
initial stabilization=NONE
continuous target displacement=15 mm
numCpus>=20
```

先不加稳定化。只有诊断为局部不稳定/材料失稳后，才允许增加稳定化，并审计稳定化耗散能。

### S-05：Standard失败分类

自动分类为：

```text
increment exhaustion
too many attempts
zero pivot
numerical singularity
negative eigenvalues
severe discontinuity
contact chattering
CDP localization/convergence
element distortion
overconstraint
rigid body motion
license/system interruption
```

每类只能使用对应修复，不得随意混合参数。

### S-06：Riks使用边界

只有证实为比例加载下的整体极限点，且接触/材料局部化不是主导时，才考虑Riks。

### S-07：Job提交合同

```text
mdb.Job(name=..., model=...)
JobFromInputFile = NO
writeInput作为提交源 = NO
numCpus >= 20
serial fallback = NO
```

仅允许为审计读取自动生成的inp，不允许直接编辑inp，以下例外除外：

```text
线性屈曲模态导出
初始缺陷插入
```

---

# 七、Codex自主工作架构

Codex不得继续生成“每个诊断一个用户运行脚本”。

必须建立一个统一工程：

```text
UCFT_PARAMETRIC_CANONICAL_V1/
├─ README.md
├─ AGENTS.md
├─ pyproject_or_project_manifest
├─ config/
│  ├─ parameter_schema.json
│  ├─ materials/
│  ├─ baseline_cases/
│  └─ solver_profiles/
├─ src/
│  ├─ geometry/
│  ├─ regions/
│  ├─ materials/
│  ├─ interactions/
│  ├─ constraints/
│  ├─ boundary/
│  ├─ mesh/
│  ├─ standard_solver/
│  ├─ explicit_diagnostic/
│  ├─ postprocess/
│  └─ audit/
├─ runner/
│  ├─ run_case.py
│  ├─ run_matrix.py
│  ├─ abaqus_launcher.cmd
│  └─ resume_failed_case.py
├─ tests/
├─ cases/
├─ results/
├─ logs/
├─ evidence/
└─ archive/
```

统一入口：

```text
run_case(parameter_json)
run_matrix(case_table)
```

统一状态机：

```text
NEW
→ BUILT
→ MODEL_AUDIT_PASS
→ DATACHECK_PASS
→ STARTUP_GATE_PASS
→ FULL_STATIC_RUNNING
→ FULL_STATIC_PASS
→ POSTPROCESS_PASS
→ ACCEPTED
```

失败状态：

```text
FAILED_GEOMETRY
FAILED_REGION
FAILED_CONSTRAINT
FAILED_DATACHECK
FAILED_STARTUP
FAILED_STANDARD_CONVERGENCE
FAILED_RESULT_QUALITY
BLOCKED_LICENSE
BLOCKED_SYSTEM
```

Codex每次自动更新：

```text
progress.md
decision_register.md
failure_registry.csv
case_status.csv
```

---

# 八、Codex Goal Mode 完整指示词

以下内容应作为 `/goal` 目标原文使用。

---

你现在是“UCFT板 Abaqus R2019x 参数化静力分析系统自主重建、调试、求解与验收代理”。

你的工作不是生成一个脚本后等待用户手工运行，也不是复刻某一个历史源模型。你必须在用户本机目录中直接调用 Abaqus/CAE noGUI、Abaqus/Standard、必要的Abaqus/Explicit诊断和Python后处理，持续工作，直到满足本指示词的完成条件，或者遇到只有用户才能解决的许可证、身份验证、管理员权限、硬件损坏或文件缺失阻断。

## A. 唯一最终目标

在：

```text
C:\03SCI\abaqus-UCFT test
```

内建立清洁工程：

```text
C:\03SCI\abaqus-UCFT test\UCFT_PARAMETRIC_CANONICAL_V1
```

实现一个可重复、可批量运行的UCFT板参数化Abaqus静力分析系统。

该系统必须能够根据参数文件自动建立和求解不同：

```text
整板宽厚比
子板宽厚比
整板长宽比
PBL布置
钢材等级
UHPC等级
试件几何尺寸
```

的UCFT板，并输出可信的15 mm位移控制静力全过程及极限承载力。

## B. 运行权限与自动化方式

1. 优先使用本机Abaqus命令行/noGUI自动运行，不依赖用户点击CAE界面。
2. 自动发现可用命令，例如Abaqus R2019x对应的`abaqus`、`abq2019`或SIMULIA安装目录入口。
3. 在工作目录内可以创建、修改、运行和删除本任务生成的文件。
4. 不得修改或覆盖原始：
   ```text
   C:\03SCI\abaqus-UCFT test\GS_boundary.cae
   ```
5. 不得删除任何历史文件，直到最终清洁阶段生成：
   ```text
   cleanup_dry_run_manifest.txt
   cleanup_verified.ps1
   ```
   并证明保留清单完整。
6. 不要因普通脚本报错、Abaqus作业失败或收敛失败询问用户。读取日志，自行诊断并继续。
7. 只在以下情况暂停并询问用户：
   ```text
   Abaqus许可证不可用且重试后仍失败
   Windows管理员权限阻断
   必需原始文件实际不存在
   磁盘空间不足
   硬件/操作系统故障
   目标参数物理定义存在无法由来源、手册或力学判断解决的歧义
   ```

## C. 必须先读的本地证据

递归查找并读取与以下内容相关的全部现有文件：

```text
Abaqus 收敛优化方案.txt
UCFT_Abaqus参数化重建_完整阶段成果总汇*
GS_boundary.cae
GS_boundary_B_OVER_H_AR2_BASIC_RP_ALL6_TRUNCVERIFY_R50.cae
UCFT_GS_REV56_SOURCE_READ_ONLY_REPORT.txt
UCFT_GS_REV56_CURRENT_READ_ONLY_REPORT.txt
UCFT_GS_REV56_SOURCE_CURRENT_FIVE_ITEM_COMPARISON.txt
UCFT_BH005_R57_SOURCE_GS_RESTORE_SUMMARY.txt
UCFT_BH005_R57_SHORT_SOLVE_REPORT.txt
UCFT_BH005_R57D1_RP_GS_COUPLING_LOADPATH_FORENSIC_REPORT.txt
UCFT_BH005_R57D1_SOLVER_INPUT_WARNING_EXTRACT.txt
UCFT_BH005_R57D2_INTERNAL_PICKEDSET_VS_NAMED_MIDLINE_REPORT.txt
所有R36R4、R39、R47R2、R48、R50、R51、R57相关dat/msg/sta/inp/odb
周思铭博士论文或其可读取副本
```

同时读取本机Abaqus R2019x帮助中以下主题：

```text
Coupling Constraints
Kinematic Coupling Constraints
Kinematic Constraints in Abaqus/Explicit
Overconstraint Checks
Tie Constraints
Node-Based Surface Definition
General Stiffness Shell Sections
Static Stress Analysis
General and Perturbation Procedures
Contact in Abaqus/Standard
Concrete Damaged Plasticity
Automatic Stabilization
```

建立：

```text
evidence_inventory.md
official_contract.md
physical_model_contract.md
historical_conflict_register.md
```

## D. 决策原则

优先级：

```text
物理目标
> Abaqus官方手册
> 周论文
> 经求解器证实的行为
> 历史源模型
> 论坛经验
```

源模型只作为证据，不是模板真理。

不同历史模型冲突时，不得选择“看起来成功”的一个直接复制；必须按物理和官方语义裁决，并用可量化验收验证。

## E. 禁止事项

1. 不得把Data Check通过当成模型正确。
2. 不得把短时Explicit完成当成静力承载力正确。
3. 不得因内部对象名为`_PickedSet`就判定约束失效。
4. 不得因对象名不同就判定力学不同。
5. 不得通过不断增加Tie、Coupling、BC解决未知问题。
6. 不得一遇失败就创建一个新的用户手工脚本。
7. 不得直接编辑inp修普通模型问题。
8. 不得使用`JobFromInputFile`作为正式求解。
9. 不得降低CPU到串行。
10. 不得静默删除历史结果。
11. 不得在没有证据时把Standard放弃为Explicit。
12. 不得只验证T120/T360而声称支持任意参数。

## F. 第一阶段：重建统一证据和问题注册表

把本文件第六章所有问题转入：

```text
failure_registry.csv
```

字段至少包括：

```text
issue_id
category
first_seen
affected_model
symptom
evidence
root_cause_status
current_status
allowed_next_action
forbidden_action
verification
```

对每个历史模型和作业建立：

```text
model_job_inventory.csv
```

不要重复运行已由现有文件充分证明的失败。

## G. 第二阶段：建立最小但物理完整的边界验证模型

不要直接在完整材料非线性和全部接触模型上猜GS问题。

在同一自动化框架内建立三个内部验证层，但全部由Codex自动完成，不要求用户介入：

```text
L1：纯GS + RP Coupling
L2：GS + 简化弹性端部块 + Tie
L3：完整UCFT弹性模型
```

每层只回答一个问题：

```text
L1：RP位移是否严格传给GS中线
L2：GS是否把位移和反力传给端部块
L3：完整几何中是否存在竞争约束
```

这些不是无限试算，而是三个有明确判据的验证算例。

L1验收：

```text
所有coupled U3与RP刚体关系满足容差
RP反力与GS变形相符
无约束忽略/削弱信息
```

L2验收：

```text
GS—端部Tie的实际tied节点符合设计
端部块获得位移
反力守恒
```

L3验收：

```text
完整约束图无不合理竞争
RP→GS→UCFT载荷路径闭合
```

若L1失败，停止研究Tie和材料，直接修Coupling定义或坐标问题。

若L1通过而L2失败，修Tie面、主从关系、容差或端部几何。

若L2通过而L3失败，定位完整模型中的竞争约束或接触。

## H. GS方法的自主裁决

根据周论文和官方手册建立GS，不再依赖历史对象编号。

必须保留：

```text
GeneralStiffnessSection
RP—GS中线Kinematic Coupling
U1/U2/U3/UR2/UR3 ON
UR1 OFF
```

GS刚度必须从物理刚度公式重建并验证，不只是复制21项值。

关于GS—端部Tie：

1. 从论文原文确定“GS底面与端部边界面Tie”的几何含义。
2. 画出GS、UHPC、钢壳端部的截面传力图。
3. 选择唯一不重复约束、能代表试验加载端接触的Tie架构。
4. 用L2/L3反力和位移验证。
5. 禁止同时保留物理上重复的GS—UHPC和GS—钢壳约束而不做约束图审计。

## I. 第三阶段：重建正式参数化模型

使用五类核心对象。

必须采用稳定语义Region，不依赖几何索引：

```text
UHPC_END_LOAD_NEGY
UHPC_END_LOAD_POSY
UHPC_END_FIX_NEGY
UHPC_END_FIX_POSY
UHPC_INTERFACE_X_NEG
UHPC_INTERFACE_X_POS
UHPC_INTERFACE_Y_NEG
UHPC_INTERFACE_Y_POS
SHELL_INTERFACE_X_NEG
SHELL_INTERFACE_X_POS
SHELL_INTERFACE_Y_NEG
SHELL_INTERFACE_Y_POS
UCFT_PBL_WEB_FACES
SHELL_END_LOAD
SHELL_END_FIX
CONNECTOR_HOLE_WALL
CONNECTOR_TIE_BACK
CONNECTOR_TIE_LOWER
CONNECTOR_TIE_UPPER
PIN_CYLINDRICAL_CONTACT
GS_TIE_NEGY
GS_TIE_POSY
GS_MIDLINE
GS_COMPLETE_FACE
```

每个参数模型完成后自动输出：

```text
geometry_audit.json
region_audit.json
constraint_graph.json
mesh_audit.json
material_audit.json
input_contract_audit.json
```

## J. 第四阶段：Standard静力求解

正式步骤：

```text
Abaqus/Standard
Static, General
NLGEOM=ON
位移控制至15 mm
自动增量
初始稳定化关闭
20 CPU或以上
```

建议基线增量只是初始值，不是不可调整合同：

```text
timePeriod = 1.0
initialInc = 1e-4~1e-3
minInc = 1e-10或经诊断确定
maxInc = 1e-2~5e-2
maxNumInc 足够覆盖完整路径
```

先完成：

```text
0.3 mm startup gate
```

随后必须在同一物理模型上完成：

```text
连续15 mm正式路径
```

不得把两者当作两个互不相关模型。

每次Standard失败自动读取：

```text
.dat
.msg
.sta
.log
.odb最后有效帧
```

自动分类并采取对应修复。

修复顺序：

```text
1. 约束/刚体运动/过约束
2. 接触初始化与主从/滑移
3. 增量控制
4. CDP输入和局部化
5. 网格质量
6. 黏性正则化
7. 必要时稳定化
8. 特殊情况下Riks
```

不能跳级。

## K. 第五阶段：参数化验证矩阵

至少覆盖：

```text
B/H = 5, 10, 20, 32, 50, 75, 100
L/B = 1.0, 1.5, 2.0, 3.0
至少3档子板宽厚比
至少3种钢材等级
至少3种UHPC等级
```

不要求全笛卡尔积一次完成，但必须设计覆盖边界、中心和交互效应的验证矩阵。

必须包括：

```text
T120
T360
BH005
BH032
BH100
```

每类结果必须自动判定：

```text
模型建立成功
Data Check通过
静力启动通过
完整路径通过
结果质量通过
```

## L. 结果可信度验收

一个case只有同时满足以下条件才能标记ACCEPTED：

```text
1. 到达15 mm，或明确越过峰值并获得规定长度峰后路径；
2. RF3—U3连续，无非物理跳零；
3. 加载RP、GS中线、试件端部位移传递闭合；
4. 两端反力平衡在规定容差内；
5. 无未解释的约束忽略、zero pivot或刚体模式；
6. Tie实际绑定节点符合设计；
7. 接触穿透和接触状态合理；
8. 钢壳屈服/屈曲位置符合力学；
9. UHPC损伤发展合理；
10. 网格敏感性可接受；
11. 增量、CDP黏性和必要稳定化敏感性可接受；
12. 所有输入参数和结果文件有SHA-256证据。
```

建议容差由Codex在基线计算后写入：

```text
acceptance_thresholds.json
```

但不得为让失败case通过而放宽。

## M. Explicit后备边界

Explicit只有在以下条件全部成立后才可作为正式后备：

```text
Standard失败类型已明确
约束和接触问题已排除
CDP与网格已审计
增量、黏性、稳定化等合理修复已完成
Standard仍无法获得完整可信路径
```

若采用Explicit准静态，必须审计：

```text
动能/内能比
质量缩放
加载速率敏感性
反力曲线振荡
能量平衡
至少两档加载时间
```

## N. 自动持续工作规则

1. 每次迭代前写出当前假设和判据。
2. 每次迭代后根据证据更新，不得保持已被否定的假设。
3. 同一失败机制最多允许三次有实质差异的修复尝试。
4. 三次后仍失败，必须升级到更高层机理分析，不能继续微调同一参数。
5. 禁止仅改变对象名称作为“修复”。
6. 禁止生成数百个散乱Revision。
7. 代码、配置和结果全部进入统一工程。
8. 每完成一个阶段自动Git提交或建立等效不可变快照。
9. 持续更新：
   ```text
   progress.md
   decision_register.md
   failure_registry.csv
   case_status.csv
   ```
10. 除真正阻断外，不等待用户回复。

## O. 最终交付物

完成时必须生成：

```text
UCFT_PARAMETRIC_CANONICAL_V1/
完整源码
参数Schema
材料库
基线参数
统一运行器
批量运行器
自动恢复器
Data Check审计器
Standard收敛诊断器
ODB后处理器
约束图审计器
网格敏感性报告
材料/黏性敏感性报告
T120/T360验证报告
B/H验证矩阵报告
最终使用说明
最终模型合同
完整结果表
RF3-U3曲线
SHA256SUMS.txt
cleanup_dry_run_manifest.txt
cleanup_verified.ps1
```

同时输出一个最终总报告：

```text
UCFT_Abaqus参数化静力分析系统_最终验收报告.md
```

报告必须明确区分：

```text
已证明
合理推断
尚有限制
```

## P. 完成条件

只有以下全部为真，Goal才完成：

```text
至少T120、T360、BH005、BH032、BH100完成可信Standard静力全过程；
参数生成器不依赖源模型内部索引；
更换B/H、b/t、L/B和材料等级无需改源码；
RF3-U3和Nu可自动提取；
约束和传力路径有自动验收；
收敛问题有可重复诊断和恢复；
工程可在清洁目录一条命令复算；
最终报告和证据链完整；
历史原文件未被破坏。
```

若因物理或软件能力无法完成其中某项，不能静默降低目标。必须输出：

```text
BLOCKED_FINAL_REPORT.md
```

其中列出：

```text
精确阻断点
已尝试方案
官方依据
求解器证据
为什么不能继续
仍可交付的范围
需要用户决定的唯一问题
```

---

# 九、当前立即行动建议

1. 不运行REV58。
2. 把本文件放入：
   ```text
   C:\03SCI\abaqus-UCFT test
   ```
3. 在Codex中打开该目录。
4. 首次授予Codex调用Abaqus命令行和写入该工作目录的权限。
5. 使用第八章作为 `/goal`。
6. 之后不要再承担逐脚本执行和逐日志上传工作。

# UCFT / Abaqus 当前文件与模型现状深度取证扫描——完整指示词 v1

## 0. 本轮重新定位

本轮不再生成360 mm Buckle、Explicit或Riks模型，也不再根据历史脚本直接判断哪个版本正确。

此前已经出现以下风险：

- 项目目录中曾存在多个版本的建模脚本；
- 一部分文件已经被用户删除；
- 不同脚本分别对应Buckle、Explicit、Static General、Static Riks或模型套件导入；
- 同一文件名可能在不同目录中存在多个副本；
- 部分历史脚本是成功模型的原始生成器，部分只是后续派生脚本，部分又包含错误或过时假定；
- 仅比较模型名、Part数量、Interaction数量或少量关键词，无法真正认识模型几何和建模关系；
- 历史锚点不能继续被当成当前文件的事实。

因此，本轮唯一目标是：

> 对当前磁盘文件、当前已经打开的CAE数据库、当前CAE中的全部模型及其几何—网格—集合—表面—约束—边界—荷载—接触关系进行一次完整、可复核、可上传的取证扫描。

扫描结果必须深入到：

- 所有Part和Instance；
- 所有节点坐标；
- 所有单元及其节点坐标和连接关系；
- 钢壳内部所有加劲肋候选对象及其空间坐标；
- PBL、销轴、孔区、端部构造；
- 刀铰/KJ及其他端部装置的空间几何；
- 每个Set、Surface、BC、Load、Constraint、Interaction所对应的实际几何区域和坐标；
- 当前每个模型导出的完整inp；
- 当前目录中所有相关脚本和结果文件的路径、哈希和内容特征。

只有这份取证报告完成并由用户核对通过后，才允许生成任何新的360 mm模型。

---

# 一、当前环境

项目根目录：

```text
C:\03SCI\abaqus-UCFT test
```

当前CAE数据库：

```text
C:\03SCI\abaqus-UCFT test\GS_boundary.cae
```

输出根目录：

```text
C:\03SCI\abaqus-UCFT test\new temp
```

目标软件：

```text
Abaqus/CAE R2019x
Python 2.7
```

用户会在已经打开的CAE中执行：

```text
File → Run Script
```

本轮要生成的主脚本建议命名：

```text
UCFT_ABAQUS_CURRENT_STATE_FORENSIC_SCANNER_v1.py
```

脚本必须在当前已打开的`mdb`中工作。

禁止使用：

```python
openMdb(...)
```

禁止读取或切换到其他CAE数据库。

---

# 二、历史理解：只能作为检索锚点，不能作为通过条件

以下内容用于帮助识别对象和历史版本，但均必须标记为：

```text
HISTORICAL_ANCHOR_ONLY
```

不得在扫描前把它们写成当前事实。

## 2.1 历史模型名

历史上曾出现或计划出现：

```text
UCFT_T120_GS_BUCKLE
UCFT_T120_GS_EXPLICIT
UCFT_T120_GS_RIKS

UCFT_T360_GS_BUCKLE
UCFT_T360_GS_EXPLICIT
UCFT_T360_GS_RIKS
```

此外还可能存在：

```text
KJ
GS
Buckle
Explicit
Static
Riks
T120
T360
0707
360
JIAO
DB
DB-Jiao
```

相关名称的历史模型、临时模型、失败模型或副本。

必须首先列出：

```python
sorted(mdb.models.keys())
sorted(mdb.jobs.keys())
```

然后以当前实际对象为准。

## 2.2 历史Part锚点

历史GS模型中曾出现：

```text
C-C
C-S-SHELL
GS_SHELL_PART_V23
PART-25
PART-27
```

但当前模型可能：

- 大小写不同；
- 名称被Abaqus重命名；
- 存在附加Part；
- 某些模型使用KJ或DB/DB-Jiao端部装置；
- 某些模型已被删除或未导入。

因此不得把“恰好5个Part”作为扫描通过条件。

## 2.3 历史接触和约束锚点

历史Buckle分支曾出现：

- CP-45～CP-56；
- 12个Contact Pair；
- GS—UHPC端部Tie；
- RP—GS中线Coupling；
- 不使用后续Explicit式GS—钢壳TIED NSET。

历史Explicit/Riks分支曾出现：

- CP-1～CP-4；
- CP-45～CP-56；
- 合计16个接触；
- `CLEAN_HARD_FRIC_MU04`；
- `PIN_HARD_MU050`；
- `TIE_LOAD_GS_TO_STEEL_END_TIEDNSET`；
- `TIE_FIX_GS_TO_STEEL_END_TIEDNSET`。

上述内容只能用于搜索和对比，不能预先判定当前模型必须满足哪一组。

## 2.4 历史几何理解

历史上：

- 120 mm和360 mm主要代表加劲肋间距方案；
- UCFT主体包括钢壳、UHPC核心、PBL加劲/连接构造；
- GS和KJ/刀铰属于不同端部构造路线；
- 模型主轴历史上可能沿全局Z方向；
- 参考点历史上出现`RP_LOAD_GS`、`RP_FIX_GS`；
- 构件长度历史上约为3000 mm。

这些都必须通过当前坐标和对象重新核验。

不得因为历史上长度沿Z，就把当前模型的长轴强制定义为Z。

---

# 三、本轮交付目标

本轮输出一份完整的Abaqus/CAE R2019x Python脚本。

脚本运行后，只生成“证据包”，不生成新分析模型。

证据包必须包括：

1. 当前目录文件总清单；
2. 所有相关脚本的内容特征和版本关系；
3. 当前CAE全部模型和Job清单；
4. 当前CAE每个模型的完整对象Manifest；
5. 当前CAE每个模型导出的inp；
6. 每个Part的几何、网格、节点、单元；
7. 每个Instance的全局坐标和装配位置；
8. 所有Set、Surface及其成员坐标；
9. 所有BC、Load、Constraint、Interaction对应的实际几何区域；
10. 钢壳内部全部加劲肋候选对象及坐标；
11. KJ/刀铰、GS、DB、DB-Jiao及其他端部装置候选对象的几何；
12. 120/360、GS/KJ、Buckle/Explicit/Riks之间的事实差异；
13. 所有输出的SHA-256；
14. 一份可供后续上传的ZIP证据包；
15. 明确保持：
    `MODEL_BUILD_AUTHORIZED = FALSE`。

---

# 四、只读与允许写出边界

## 4.1 禁止操作

禁止：

- 打开其他CAE；
- 保存当前CAE；
- 另存当前CAE；
- 修改任何Model；
- 修改任何Part；
- 修改网格；
- 修改Assembly；
- 修改Step；
- 修改Interaction；
- 修改Constraint；
- 修改BC；
- 修改Load；
- 修改Output Request；
- 提交Data Check；
- 提交正式计算；
- 删除任何运行前已存在的Model；
- 删除任何运行前已存在的Job；
- 修改任何现有inp；
- 修改任何现有脚本；
- 修改任何现有结果文件；
- 自动选择“最新脚本”作为正确脚本；
- 自动判断哪个版本为最终正确版本；
- 生成新的Buckle、Explicit或Riks模型。

## 4.2 本轮明确允许的写操作

用户明确允许为取证目的生成当前模型的inp。

因此允许：

1. 创建一个新的时间戳证据目录；
2. 写出JSON、TXT、CSV、CSV.GZ和ZIP；
3. 为当前CAE中的每个模型导出新的inp；
4. 为导出inp临时创建唯一命名的Job对象；
5. 调用临时Job的`writeInput`；
6. 导出完成后删除**仅由本轮创建的临时Job**；
7. 恢复脚本运行前的工作目录；
8. 验证运行前后Model清单完全一致；
9. 验证运行前后永久Job清单完全一致。

临时Job命名必须采用：

```text
__FORENSIC_EXPORT__<safe_model_name>__<timestamp>
```

临时Job不得提交。

若当前已有适合的模型型Job，也不要覆盖或修改它。

默认优先为每个模型创建独立临时导出Job，写出inp后立即删除。

如果导出中断，顶层异常处理必须清理本轮创建的临时Job。

---

# 五、输出目录结构

在：

```text
C:\03SCI\abaqus-UCFT test\new temp
```

中新建唯一时间戳目录：

```text
UCFT_FORENSIC_SCAN_<YYYYMMDD_HHMMSS>
```

目录至少包含：

```text
00_RUN_SUMMARY.txt
00_REVIEW_GATE.json
00_REVIEW_GATE.txt

01_FILE_INVENTORY.json
01_FILE_INVENTORY.csv
01_SCRIPT_PROVENANCE.json
01_SCRIPT_PROVENANCE.txt

02_CURRENT_CAE_SUMMARY.json
02_CURRENT_CAE_SUMMARY.txt
02_CURRENT_CAE_MODELS.csv
02_CURRENT_CAE_JOBS.csv

03_EXPORTED_INP/
    <model_safe_name>.inp
    <model_safe_name>_inp_manifest.json
    <model_safe_name>_inp_manifest.txt

04_MODEL_MANIFEST/
    <model_safe_name>_model_manifest.json
    <model_safe_name>_model_manifest.txt

05_GEOMETRY/
    <model_safe_name>/
        parts.csv
        instances.csv
        native_vertices.csv.gz
        native_edges.csv.gz
        native_faces.csv.gz
        native_cells.csv.gz
        part_nodes_local.csv.gz
        part_elements_connectivity.csv.gz
        part_element_node_coordinates.csv.gz
        instance_nodes_global.csv.gz
        instance_elements_connectivity.csv.gz
        instance_element_node_coordinates.csv.gz
        connected_components.csv
        coordinate_stations_x.csv
        coordinate_stations_y.csv
        coordinate_stations_z.csv
        shell_element_normals.csv.gz
        stiffener_candidates.csv
        stiffener_candidate_nodes.csv.gz
        stiffener_candidate_elements.csv.gz
        end_device_candidates.csv
        knife_hinge_candidates.csv
        gs_candidates.csv
        pbl_candidates.csv
        hole_and_pin_region_candidates.csv

06_REGIONS/
    <model_safe_name>/
        part_sets.csv.gz
        part_surfaces.csv.gz
        assembly_sets.csv.gz
        assembly_surfaces.csv.gz
        region_coordinate_summary.csv
        region_membership.csv.gz

07_MODEL_RELATIONS/
    <model_safe_name>/
        boundary_conditions.json
        loads.json
        constraints.json
        interactions.json
        interaction_properties.json
        amplitudes.json
        steps.json
        output_requests.json
        material_section_assignments.json
        relation_region_geometry.csv

08_COMPARISONS/
    model_pair_inventory.csv
    T120_vs_T360_geometry_comparison.json
    GS_vs_KJ_end_device_comparison.json
    Buckle_vs_Explicit_vs_Riks_comparison.json
    part_coordinate_hash_comparison.csv
    instance_coordinate_hash_comparison.csv
    set_membership_hash_comparison.csv
    surface_membership_hash_comparison.csv
    mesh_connectivity_hash_comparison.csv

09_HASHES/
    generated_files_sha256.csv
    source_files_sha256.csv

UCFT_FORENSIC_SCAN_<timestamp>.zip
```

若某项在某模型中不存在：

- 仍生成对应表头；
- 在Manifest中标记`NOT_PRESENT`；
- 不得悄悄省略。

---

# 六、第一层：当前磁盘文件完整盘点

递归扫描：

```text
C:\03SCI\abaqus-UCFT test
```

至少识别以下扩展名：

```text
.cae
.inp
.py
.rpy
.jnl
.rec
.txt
.md
.json
.csv
.odb
.fil
.dat
.msg
.sta
.log
.com
.prt
.sim
.lck
.res
.mdl
```

对每个文件记录：

- 绝对路径；
- 相对ROOT_DIR路径；
- 文件名；
- 扩展名；
- 文件大小；
- 创建时间；
- 修改时间；
- SHA-256；
- 是否位于`new temp`；
- 是否位于`temp`；
- 是否为空文件；
- 是否可读取；
- 文本或二进制分类；
- 同名文件总数；
- 同名文件是否哈希相同；
- 是否可能属于同一作业族；
- 是否存在配套inp/odb/fil/dat/msg/sta/log；
- 是否存在孤立结果文件；
- 是否存在孤立脚本；
- 是否存在失去源文件的结果族。

不得只扫描根目录。

不得因文件很多而只列最新版本。

---

# 七、第二层：所有Python脚本的版本与功能取证

对每一个`.py`文件进行纯文本静态扫描，禁止执行它。

记录：

- 文件路径；
- SHA-256；
- 行数；
- 顶部docstring；
- 导入模块；
- 所有函数名；
- 所有大写配置常量；
- 所有硬编码路径；
- 引用的CAE名称；
- 引用的Model名称；
- 引用的Job名称；
- 引用的inp/odb/fil文件；
- 是否调用`openMdb`；
- 是否调用`ModelFromInputFile`；
- 是否调用`mdb.Model`；
- 是否调用`mdb.Job`；
- 是否调用`JobFromInputFile`；
- 是否调用`writeInput`；
- 是否调用`submit`；
- 是否调用`save`或`saveAs`；
- 是否调用`keywordBlock.synchVersions`；
- 是否调用`keywordBlock.insert/replace`；
- 是否删除Model或Job；
- 是否生成Buckle；
- 是否生成Explicit；
- 是否生成Static General；
- 是否生成Static Riks；
- 是否只做审计；
- 是否只生成inp；
- 是否建立CAE模型；
- 是否具有自动提交路径；
- 脚本中出现的Part、Instance、Set、Surface、Tie、Coupling、Interaction名称；
- 脚本中出现的120、360、GS、KJ、刀铰、DB、DB-Jiao、v23、v3等版本标记。

根据实际代码内容生成：

```text
SCRIPT_ROLE
```

允许值：

```text
READ_ONLY_SCANNER
INP_GENERATOR
CAE_MODEL_BUILDER
JOB_DRIVER
EXPLICIT_CONVERTER
STANDARD_CONVERTER
RIKS_CONVERTER
GEOMETRY_GENERATOR
MODEL_SUITE_IMPORTER
AUDIT_TOOL
UNKNOWN
```

同时生成：

```text
PROVENANCE_CONFIDENCE
```

允许值：

```text
HIGH
MEDIUM
LOW
UNRESOLVED
```

不得仅凭脚本文件名判断。

对于内容高度相似的脚本：

- 计算规范化文本哈希；
- 对比去掉注释和空白后的代码哈希；
- 建立相似脚本组；
- 输出差异行数；
- 标记可能的派生关系；
- 不自动宣布哪个是正确版本。

---

# 八、第三层：当前打开CAE的完整对象盘点

首先记录：

```python
mdb.pathName
sorted(mdb.models.keys())
sorted(mdb.jobs.keys())
```

验证当前CAE路径精确为：

```text
C:\03SCI\abaqus-UCFT test\GS_boundary.cae
```

若不是：

- 停止CAE对象扫描；
- 仍允许输出磁盘文件清单；
- 不打开其他CAE；
- Review Gate失败。

对当前每一个Model进行完整扫描，不只扫描三个历史目标模型。

---

# 九、第四层：每个Model的Part级几何与网格

## 9.1 Part基本信息

对每个Part记录：

- 模型名；
- Part名；
- dimensionality；
- type；
- geometry validity；
- 是否native geometry；
- 是否orphan mesh；
- 节点数；
- 单元数；
- vertex数；
- edge数；
- face数；
- cell数；
- Set数；
- Surface数；
- Section Assignment数；
- Material Orientation数；
- datum数；
- Reference Point数；
- bounding box；
- 几何中心；
- 所有坐标的min/max；
- 坐标单位不做换算。

## 9.2 Native geometry

如果Part保留native geometry，逐项导出：

### Vertex

- model；
- part；
- vertex index；
- pointOn坐标；
- 所属边/面（能读取时）；
- 是否位于模型端部；
- 是否位于孔边界。

### Edge

- edge index；
- pointOn；
- length；
- tangent（能读取时）；
- 两端点；
- curvature/radius（能读取时）；
- 所属face；
- bounding box。

### Face

- face index；
- pointOn；
- area；
- normal（能读取时）；
- 所属edge；
- bounding box；
- 是否平面；
- 推定主方向；
- 是否位于钢壳外表面；
- 是否位于内部加劲肋；
- 是否可能为孔壁。

### Cell

- cell index；
- pointOn；
- volume；
- bounding box；
- 所属face；
- 材料/Section Assignment。

若API不可读取某属性：

- 记录`UNAVAILABLE_IN_CAE_API`；
- 不得伪造。

## 9.3 Part节点

对每个Part的每一个节点导出：

- model；
- part；
- node label；
- local X；
- local Y；
- local Z；
- 节点所属Set；
- 节点是否位于Part边界；
- 节点坐标哈希键。

必须输出全部节点，不得只输出抽样。

## 9.4 Part单元

对每个Part的每一个单元导出：

- model；
- part；
- element label；
- element type；
- connectivity；
- 每个连接节点的label；
- 每个连接节点的局部坐标；
- element centroid；
- element bounding box；
- element所属Elset；
- Section Assignment；
- 材料；
- connected component ID；
- shell normal或实体主尺寸（能计算时）。

必须输出全部单元。

---

# 十、第五层：Instance全局空间坐标

对每个Assembly Instance导出：

- model；
- instance；
- partName；
- dependent/independent；
- suppression状态；
- 平移信息；
- 旋转信息；
- transformation matrix（能读取时）；
- 全局bounding box；
- 全局几何中心；
- 节点数；
- 单元数；
- element types；
- 所属端部；
- 与模型主轴的位置关系。

必须使用：

```python
instance.nodes[i].coordinates
```

或等价的装配级坐标，输出每个Instance节点的全局坐标。

不得只用Part局部坐标推测装配位置。

对每个Instance单元导出：

- element label；
- connectivity；
- 对应全局节点坐标；
- centroid；
- bounding box；
- connected component；
- Section/材料；
- 与钢壳内部空间的位置关系。

---

# 十一、第六层：模型主轴与坐标基准识别

不得预设模型主轴为Z。

根据全部装配节点的全局bounding box计算：

```text
Lx = xmax - xmin
Ly = ymax - ymin
Lz = zmax - zmin
```

把最大尺寸方向标记为：

```text
DOMINANT_AXIS_CANDIDATE
```

同时输出：

- 全局X/Y/Z原始坐标；
- dominant axis候选；
- 两个端部平面；
- 横截面两个次轴；
- 轴向坐标范围；
- 用户历史认知“约3000 mm、可能沿Z”是否被当前数据支持。

任何轴向重新命名只用于摘要。

原始CSV必须始终保留全局X/Y/Z。

---

# 十二、第七层：Set和Surface的实际几何映射

## 12.1 Part Set

对每个Part Set记录：

- 模型；
- Part；
- Set名；
- nodes；
- elements；
- vertices；
- edges；
- faces；
- cells；
- member labels；
- member count；
- 坐标bounding box；
- centroid；
- unique X/Y/Z station；
- 所属Section；
- 可能的物理意义；
- 物理意义证据；
- 置信度。

## 12.2 Assembly Set

对每个Assembly Set记录：

- Set名；
- 涉及的Instance；
- node labels；
- element labels；
- reference points；
- 全局坐标；
- bounding box；
- centroid；
- 是否位于加载端；
- 是否位于固定端；
- 是否位于钢壳内部；
- 是否为RP集合；
- 是否被BC、Load、Coupling或Output引用。

## 12.3 Surface

对每个Part和Assembly Surface记录：

- Surface名；
- 类型；
- nodes/elements/faces/edges；
- side1/side2；
- SPOS/SNEG；
- 成员标签；
- 所属Instance；
- 全局坐标；
- bounding box；
- centroid；
- surface normal候选；
- area候选；
- 是否位于端部；
- 是否位于钢壳—UHPC界面；
- 是否位于PBL/销轴；
- 是否被Tie、Contact、Coupling引用。

不能只记录Surface名称。

---

# 十三、第八层：BC、Load、Constraint、Interaction对应的几何坐标

## 13.1 Boundary Condition

对每个BC记录：

- 名称；
- 类型；
- createStepName；
- suppressed；
- amplitude；
- U1/U2/U3；
- UR1/UR2/UR3；
- 每个Step中的值；
- region对象；
- region名称；
- region成员；
- 对应节点/元素/参考点；
- 全局坐标；
- bounding box；
- centroid；
- 是否在加载端；
- 是否在固定端；
- 是否在RP；
- 是否与其他BC重叠。

## 13.2 Load

对每个Load记录：

- 名称；
- 类型；
- createStepName；
- amplitude；
- magnitude；
- cf1/cf2/cf3；
- direction；
- follower；
- region；
- region成员；
- 全局坐标；
- bounding box；
- centroid；
- 是否作用于RP；
- 是否为单位屈曲荷载；
- 是否为位移控制；
- 是否与历史方向一致。

不得通过Region名称判断是否为`RP_LOAD_GS`。

必须同时比较实际节点/参考点坐标。

## 13.3 Constraint

对每个Constraint记录：

- 名称；
- 类型；
- Tie；
- Coupling；
- Embedded；
- Equation；
- Rigid Body；
- master/main；
- slave/secondary；
- control point；
- surface；
- adjust；
- thickness；
- tieRotations；
- couplingType；
- DOF；
- region成员；
- 主从区域全局坐标；
- 主从区域bounding box；
- 主从区域centroid；
- 最近距离；
- 是否几何重叠；
- 是否位于同一端部；
- 是否连接GS、KJ/刀铰、钢壳或UHPC。

## 13.4 Interaction

对每个Interaction记录：

- 名称；
- 对象类型；
- createStepName；
- interactionProperty；
- master/main；
- slave/secondary；
- sliding；
- enforcement；
- thickness；
- adjust；
- suppressed；
- 主从Surface名称；
- 主从成员；
- 主从全局坐标；
- 主从bounding box；
- 主从centroid；
- CP编号；
- 对应PBL/销轴/钢壳界面候选；
- 物理解释证据；
- 置信度。

## 13.5 Interaction Property

记录：

- 属性名；
- Normal Behavior；
- pressure-overclosure；
- allow separation；
- enforcement；
- Tangential Behavior；
- friction formulation；
- friction coefficient table；
- slip设置；
- 其他可读属性；
- 被哪些Interaction引用。

---

# 十四、第九层：钢壳与内部所有加劲肋的几何识别

这是本轮重点。

不得仅通过名称包含`PBL`或`STIFFENER`来判断。

必须采用“对象证据＋材料/截面证据＋坐标证据＋网格连接证据”。

## 14.1 钢壳候选识别

综合使用：

- Part/Instance名称；
- Section；
- Material；
- 单元类型；
- 厚度；
- 空间bounding box；
- 是否包围UHPC；
- 面/壳元素法向；
- 与UHPC界面Surface；
- 历史Part锚点。

对每个钢壳候选输出：

```text
IDENTITY_STATUS
```

允许值：

```text
VERIFIED_BY_SECTION_AND_GEOMETRY
VERIFIED_BY_NAME_AND_GEOMETRY
GEOMETRY_CANDIDATE
UNRESOLVED
```

## 14.2 内部加劲肋候选

对位于钢壳包络内部、采用钢材Section或与钢壳连接的全部对象/Connected Component进行扫描。

每一个加劲肋候选至少记录：

- model；
- part；
- instance；
- connected component ID；
- 材料；
- Section；
- element type；
- node count；
- element count；
- centroid X/Y/Z；
- xmin/xmax；
- ymin/ymax；
- zmin/zmax；
- 长度、宽度、厚度候选；
- 主平面坐标；
- 平面法向；
- 沿模型主轴的范围；
- 横截面位置；
- 与相邻加劲肋的中心间距；
- 与钢壳内表面的距离；
- 与UHPC区域的相交/包围关系；
- 是否包含孔区；
- 所有节点；
- 所有单元；
- 所有节点全局坐标；
- 所有单元连接关系；
- 识别证据；
- 识别置信度。

## 14.3 坐标站聚类

对所有钢材候选单元的centroid分别按X/Y/Z进行容差聚类。

容差建议：

```text
tol = max(1.0e-4, dominant_model_dimension * 1.0e-7)
```

输出：

- X坐标站；
- Y坐标站；
- Z坐标站；
- 每站单元数；
- 每站节点数；
- 覆盖范围；
- 所属Part/Instance；
- 可能的加劲肋编号；
- 相邻间距。

必须同时输出原始未聚类坐标，防止容差聚类掩盖真实偏差。

## 14.4 120 mm与360 mm识别

只有当实际坐标站间距支持时，才能标记：

```text
STIFFENER_SPACING_CANDIDATE = 120
```

或：

```text
STIFFENER_SPACING_CANDIDATE = 360
```

必须输出：

- 实测间距列表；
- 平均值；
- 最小值；
- 最大值；
- 标准差；
- 对应坐标站；
- 是否存在端部非等间距；
- 是否存在80/360等分区；
- 是否存在缺失/附加加劲肋。

不得仅根据模型名中的T120/T360判断。

---

# 十五、第十层：PBL、孔区和销轴候选

对名称、材料、Section、坐标和接触关系进行综合判断。

记录：

- PBL候选Part/Instance；
- PBL板面坐标；
- PBL高度；
- PBL厚度；
- PBL沿轴向范围；
- 孔边界节点；
- 孔中心候选；
- 孔半径/直径候选；
- 孔间距；
- 销轴Part/Instance；
- 销轴轴线；
- 销轴中心；
- 销轴直径；
- 与孔Surface/Contact的对应关系；
- CP编号；
- 所有相关节点和单元。

若原生几何中能读取圆边或圆柱面：

- 记录精确圆心和半径。

若只能通过网格推断：

- 标记`MESH_INFERRED`；
- 输出拟合残差；
- 不得写成精确几何事实。

---

# 十六、第十一层：刀铰/KJ和其他端部装置的空间几何

必须对所有模型搜索：

```text
KJ
JIAO
DAOJIAO
HINGE
KNIFE
DB
DB-Jiao
END
LOAD
FIX
GS
```

但名称只作为候选线索。

## 16.1 刀铰/KJ候选识别

对每个候选记录：

- model；
- part；
- instance；
- 名称证据；
- Section；
- Material；
- 单元类型；
- 全局节点坐标；
- 全局单元坐标；
- bounding box；
- centroid；
- 主轴；
- 刀口/铰轴候选坐标；
- 端板位置；
- 与参考点的相对位置；
- 与钢壳/UHPC的连接；
- Coupling；
- Tie；
- Contact；
- BC；
- Load；
- 识别置信度。

允许状态：

```text
VERIFIED_KNIFE_HINGE
NAME_BASED_KJ_CANDIDATE
GEOMETRY_BASED_END_HINGE_CANDIDATE
NOT_A_KNIFE_HINGE
UNRESOLVED
```

不得因为模型名含KJ就把全部端部对象视为刀铰。

## 16.2 GS候选识别

记录：

- `GS_SHELL_PART_V23`或其他GS Part；
- 加载端GS；
- 固定端GS；
- 中线；
- tie band；
- 参考点；
- Coupling；
- Tie；
- 全部节点坐标；
- 全部单元坐标；
- 端部平面；
- 与钢壳/UHPC的相对空间关系。

## 16.3 DB/DB-Jiao及历史装置

如果当前模型仍存在：

- DB；
- DB-Jiao；
- 旧RP；
- `_PickedSet`；
- `_PickedSurf`；
- 旧Coupling；

必须完整记录其几何和引用关系。

不得扫描时删除。

---

# 十七、第十二层：Connected Component和几何拓扑

对每个Part和Instance的单元连接图进行connected-component分析。

连接标准至少包括：

- 共享节点；
- 可选共享面。

每个component记录：

- component ID；
- node count；
- element count；
- element types；
- bounding box；
- centroid；
- Section；
- Material；
- 所属Set；
- 所属Surface；
- 是否与其他component通过Tie/Embedded/Contact/Coupling连接；
- 可能的物理对象；
- 识别置信度。

这一步用于识别：

- 相互独立的加劲肋；
- 销轴；
- 端板；
- 刀铰组件；
- GS端部片；
- 孤立网格；
- 意外未连接组件。

---

# 十八、第十三层：所有当前模型导出inp

对当前CAE中的每一个Model尝试导出inp。

流程：

1. 记录运行前Model和Job名称；
2. 为该Model创建唯一临时Job；
3. 设置：
   - model=<当前Model名>；
   - numCpus=1；
   - 不提交；
4. 临时切换工作目录到：
   `03_EXPORTED_INP`；
5. 调用`writeInput`；
6. 记录生成inp；
7. 计算SHA-256；
8. 解析inp；
9. 删除本轮临时Job；
10. 恢复原工作目录；
11. 验证当前Model和永久Job清单未改变。

每个inp Manifest至少包括：

- keyword counts；
- Part；
- Instance；
- Node；
- Element；
- Material；
- Section；
- Set；
- Surface；
- Step；
- procedure；
- Interaction Property；
- Contact Pair；
- Tie；
- Embedded；
- Coupling；
- BC；
- Load；
- Output；
- Imperfection；
- Conflict；
- Explicit-only关键字；
- Standard-only关键字；
- Job相关参数；
- 文件SHA-256。

如果某模型无法writeInput：

- 记录失败原因；
- 不影响其他模型继续导出；
- Review Gate对应项标记失败；
- 不修改该模型。

---

# 十九、第十四层：模型间比较

不得预先限定比较对象。

首先根据当前模型名和几何特征建立候选组：

- T120候选；
- T360候选；
- GS候选；
- KJ候选；
- Buckle候选；
- Explicit候选；
- Static General候选；
- Static Riks候选。

分组依据必须分别记录：

```text
NAME_EVIDENCE
STEP_EVIDENCE
GEOMETRY_EVIDENCE
CONTACT_EVIDENCE
JOB_EVIDENCE
```

## 19.1 几何哈希

对每个Part和Instance生成：

- 排序节点坐标哈希；
- 单元连接哈希；
- element-type哈希；
- Set membership哈希；
- Surface membership哈希；
- Section assignment哈希；
- transformation哈希。

浮点坐标哈希必须同时输出：

- 原始双精度文本；
- 规范化容差版本；
- 采用的容差。

## 19.2 T120 vs T360

比较：

- 总体尺寸；
- Part；
- Instance；
- 节点；
- 单元；
- 加劲肋坐标；
- 加劲肋数量；
- 加劲肋间距；
- PBL/销轴位置；
- 孔位；
- GS/KJ端部；
- Set；
- Surface；
- Contact；
- Tie；
- Coupling；
- BC；
- Load；
- Step；
- Output。

## 19.3 Buckle vs Explicit vs Riks

重点区分：

- 公共几何；
- 公共网格；
- 公共Set/Surface；
- 分析步；
- 初始缺陷；
- 接触类型；
- 端部Tie；
- BC；
- Load；
- Output；
- Job设置。

不得因为Part数量相同就宣称几何完全一致。

## 19.4 GS vs KJ/刀铰

比较：

- 端部Part；
- Instance；
- 参考点；
- Coupling；
- Tie；
- Contact；
- 端部节点坐标；
- 端部装置尺寸；
- 荷载传递路径；
- 固定方式；
- 刀口/铰轴与GS中线。

---

# 二十、CSV与数值精度

坐标输出至少保留：

```text
%.15g
```

不得只保留3位或6位小数。

节点和单元大表必须使用：

```text
.csv.gz
```

避免文件过大。

每个CSV必须包含：

- schema_version；
- model；
- source；
- coordinate_system；
- unit_assumption；
- extraction_method。

JSON中不得逐节点重复全部大数据，只放文件路径、数量、哈希和摘要。

---

# 二十一、报告中必须区分事实、推断和历史锚点

每一个物理识别字段必须包含：

```text
EVIDENCE_CLASS
```

允许值：

```text
DIRECT_CAE_OBJECT
DIRECT_NODE_COORDINATES
DIRECT_ELEMENT_CONNECTIVITY
DIRECT_EXPORTED_INP
NAME_BASED
GEOMETRY_INFERRED
HISTORICAL_ANCHOR_ONLY
UNRESOLVED
```

同时包含：

```text
CONFIDENCE
```

允许值：

```text
HIGH
MEDIUM
LOW
UNRESOLVED
```

不得把推断写成直接事实。

例如：

错误：

```text
该Part就是PBL。
```

正确：

```text
IDENTITY = PBL_CANDIDATE
EVIDENCE_CLASS = GEOMETRY_INFERRED
CONFIDENCE = MEDIUM
EVIDENCE = steel section + internal transverse plate + circular hole surfaces
```

---

# 二十二、运行前后状态自检

运行前保存：

- 当前CAE路径；
- Model名称；
- Job名称；
- 每个Model的：
  - Part数；
  - Instance数；
  - Step数；
  - Interaction数；
  - Constraint数；
  - BC数；
  - Load数；
  - Output Request数。

运行结束后重新读取并比较。

允许的唯一瞬时变化：

- 本轮临时导出Job。

最终必须满足：

```text
MODEL_KEYS_UNCHANGED = TRUE
PERMANENT_JOB_KEYS_UNCHANGED = TRUE
MODEL_REPOSITORY_COUNTS_UNCHANGED = TRUE
CAE_SAVED = FALSE
ANALYSIS_SUBMITTED = FALSE
```

若不满足：

```text
FORENSIC_SCAN_PASS = FALSE
```

---

# 二十三、Review Gate

必须输出以下字段：

```text
CURRENT_CAE_PATH_MATCH
FILE_INVENTORY_COMPLETE
SCRIPT_PROVENANCE_COMPLETE
ALL_CURRENT_MODELS_ENUMERATED
ALL_CURRENT_JOBS_ENUMERATED
ALL_MODEL_INP_EXPORTS_ATTEMPTED
ALL_SUCCESSFUL_INP_EXPORTS_HASHED
PART_NODE_EXPORT_COMPLETE
PART_ELEMENT_EXPORT_COMPLETE
INSTANCE_GLOBAL_NODE_EXPORT_COMPLETE
INSTANCE_ELEMENT_EXPORT_COMPLETE
SET_GEOMETRY_MAPPING_COMPLETE
SURFACE_GEOMETRY_MAPPING_COMPLETE
BC_GEOMETRY_MAPPING_COMPLETE
LOAD_GEOMETRY_MAPPING_COMPLETE
CONSTRAINT_GEOMETRY_MAPPING_COMPLETE
INTERACTION_GEOMETRY_MAPPING_COMPLETE
STIFFENER_FORENSIC_SCAN_COMPLETE
PBL_PIN_HOLE_FORENSIC_SCAN_COMPLETE
KNIFE_HINGE_FORENSIC_SCAN_COMPLETE
GS_END_DEVICE_FORENSIC_SCAN_COMPLETE
MODEL_COMPARISONS_COMPLETE
GENERATED_FILES_HASHED
TEMP_JOBS_CLEANED
MODEL_KEYS_UNCHANGED
PERMANENT_JOB_KEYS_UNCHANGED
MODEL_REPOSITORY_COUNTS_UNCHANGED
CAE_SAVED
ANALYSIS_SUBMITTED
FORENSIC_SCAN_PASS
MANUAL_REVIEW_REQUIRED
MODEL_BUILD_AUTHORIZED
```

固定值：

```text
CAE_SAVED = FALSE
ANALYSIS_SUBMITTED = FALSE
MANUAL_REVIEW_REQUIRED = TRUE
MODEL_BUILD_AUTHORIZED = FALSE
```

即使扫描全部通过，本轮也不得自动授权建模。

---

# 二十四、脚本质量要求

必须输出一份完整脚本，不得只给片段。

目标兼容：

```text
Abaqus/CAE R2019x
Python 2.7
```

要求：

- 第一行`# -*- coding: mbcs -*-`；
- 禁止f-string；
- 禁止pathlib；
- 禁止dataclass；
- 禁止类型注解；
- 禁止Python 3专用语法；
- 禁止`open(..., encoding=...)`；
- 所有长字符串闭合；
- 所有括号闭合；
- 不存在`EOL while scanning string literal`；
- 不存在`unexpected EOF while parsing`；
- 单个函数原则上不超过约200行；
- 对单个模型或文件失败时，除非影响CAE安全，否则应记录失败并继续扫描其他对象；
- 必须持续打印进度，避免用户误以为CAE卡死；
- 大文件哈希和大表写出时打印文件名和进度；
- 所有异常写入`00_RUN_SUMMARY.txt`；
- 顶层异常处理必须清理临时Job和恢复工作目录。

---

# 二十五、最终回复格式

本轮回复必须直接给出：

1. 对“先取证、后建模”路线的简短复述；
2. 完整的：
   `UCFT_ABAQUS_CURRENT_STATE_FORENSIC_SCANNER_v1.py`；
3. 不给第二个备选脚本；
4. 精确运行步骤；
5. 预期输出目录和ZIP名称；
6. 说明脚本会为当前全部模型导出inp；
7. 说明不会保存CAE或提交计算；
8. 说明本轮不会生成360 mm模型；
9. 说明用户下一轮应上传：
   - `00_RUN_SUMMARY.txt`
   - `00_REVIEW_GATE.json`
   - `01_FILE_INVENTORY.json`
   - `01_SCRIPT_PROVENANCE.json`
   - `02_CURRENT_CAE_SUMMARY.json`
   - `08_COMPARISONS`目录中的JSON
   - 全部导出inp
   - 最终ZIP证据包；
10. 不得在尚未获得扫描结果时判断哪个历史脚本正确。

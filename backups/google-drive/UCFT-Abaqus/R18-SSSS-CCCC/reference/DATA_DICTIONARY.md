# CCCC—SSSS 原始有限元交接数据定义

## 身份、单位与来源

48个工况=系列A/B × CCCC/SSSS × 12种宽厚比；8594个已保存有效历程帧。530是原匹配表的状态引用数，不是独立ODB帧数；重复工况/帧通过索引引用同一空间文件。核心包另包含六个系列A重点工况的131个独立真实帧。没有重新求解、拟合、插值空间场或修正原始内力。

全局x为轴压方向(300 mm)，y为宽向(150 mm)，z为面外；位移mm，力N，应力MPa，膜力/横剪N/mm，弯矩N·mm/mm，能量N·mm，应变及转角无量纲。应力/膜力拉正压负；P取压正。时间为原分析步时间，不应解释为试验物理时间。

## 历程与帧索引

`ALL_48_FULL_HISTORIES.csv`及各工况`FULL_HISTORY.csv`合并原FULL_MECHANICS、原荷载历程和只读ODB增量编号。保留原统计列名；源表也逐件保留。`ALL_8594_FRAME_INDEX.csv`映射case、global_frame到原始step/frame/increment/time。global_frame为缓存全局零基编号，frame_id为步内零基帧号，increment_id为ODB实际incrementNumber，不能互换。

`Delta_mm=left_U1-right_U1`，左端0、右端目标−40，最终相对端缩40。`P_N=(left_RF1-right_RF1)/2`，不是两端反力绝对值之和；`sigma_MPa=P/(150*t)`。原表`force`与P_N同义。U3及added_w为新增位移；total_w为初始缺陷与U3之和。极值字段保留正、负、绝对值。`added_w_abs_over_t`与`total_w_abs_over_t`不得混同。各能量项沿用原ODB名称ALLIE、ALLSE、ALLPD、ALLAE、ALLSD、ALLWK、ALLFD；空单元格表示未记录，不能当零。

`plastic_volume_fraction`使用原当前面积×当前厚度×厚度权重；`full_thickness_area_fraction`为原参考投影面积占比；`full_thickness_current_area_fraction`为当前面积占比。具体PEEQ阈值、区域边界、带识别定义以随包analyze_fields.py和DATA_DEFINITIONS.txt为准，不另外重新分类。LOBE_TRACKS保存波瓣身份和形态指标，PROFILES_ALL_FRAMES保存原剖面数组。统计结果不是原空间场的替代。

系列A/B的BT010 CCCC没有确认极限峰值；保留observed_max与peak_confirmed=false。不可把终帧/最大观测值自动定义为Pu。原current-cut与端反力最大误差约2.6093%，随原VALIDATION与逐帧表保留，不强制归一化。

## 每个空间NPZ与JSON

每个NPZ均有同名JSON，记录身份、step/frame/increment、P/Delta/w/t、全部数组形状和dtype、原始分量名、源路径及源NPZ SHA256。每个文件包含自身全部节点、单元、材料场和几何，无须依赖其他空间帧。标准原始数组S、LE、PE、PEEQ、U、UR、RF、SF、SM、STH、basis完整保留，其值和dtype逐一与源缓存比较。float64缓存中的部分值原出自单精度ODB；64位容器不意味着恢复了额外有效数字。补提块保留ODB实际数组dtype。

### 节点与边界

node_id对应U/RF/UR各行；initial_coordinates_mm为含初始几何缺陷的初始中面X0；initial_imperfection_mm为X0_z，名义平板基面z=0。current_coordinates_mm=X0+U。初始缺陷不是初始状态的新增U3。

node_boundary_flags为位掩码：1左x=0，2右x=300，4下y=0，8上y=150，可按位组合。node_BC_mask的六列为U1/U2/U3/UR1/UR2/UR3，0未约束、1零约束、2规定加载位移。两组共同：左U1=0、右U1规定，左下角U2=0，其余U2自由，四边U3=0；CCCC另加左右UR2=0、上下UR1=0；不锁UR3。最终实际INP与逐边DOF表是权威来源。

### 单元、积分点与几何

element_id对应单元数组各行；connectivity为四个原始节点ID而非数组下标。S4R每单元一个面内积分点，ip_id=1；厚度section_point_id=1..9。reference/current_area由初始/当前四节点双线性面2×2高斯积分计算，单位mm²。ip_reference/current_midsurface为四角形中心(面内自然坐标0,0)。这不是实体单元积分点。

9点z/t=[−.5,−.375,−.25,−.125,0,.125,.25,.375,.5]；Simpson厚度权重/t=[1,4,2,4,2,4,2,4,1]/24。section_z_reference/weight_reference用名义厚度；section_z_current/weight_current用ODB当前STH。current_normal=basis[:,2,:]；ip_thickness_current_coordinates=当前中面中心+z_current*current_normal，是壳运动学重建的位置，不能冒称ODB直接输出的实体材料点坐标。

### 原始材料与截面分量

S/LE/PE形状(ne,9,4)，最后维的实际标签见每帧JSON，通常11、22、33、12；PEEQ为(ne,9,1)。S为应力，LE为对数应变，PE为塑性应变。LE/PE的12是工程剪应变；构造应变张量时应先除2，S12不除2。不能直接把局部11称作全局x。

basis形状(ne,3,3)，行分别为局部e1/e2/e3在全局坐标中的分量。局部张量T到全局：T_global[i,j]=sum_ab basis[a,i]*T_local[a,b]*basis[b,j]。原始basis随帧保留；不以参考几何法向代替当前局部轴。

SF、SM保留Abaqus原始输出顺序，实际标签见JSON；常见SF=[SF1,SF2,SF6,SF3,SF4,SF5]、SM=[SM2,SM1,SM3]。SF1/2/3为局部膜力11/22/12，SF4/5为局部横剪；SF6仍原样保留。SM1/2/3对应局部弯矩11/22/12，不能按存储列顺序猜测。Q_global_tangent=SF4*e1+SF5*e2。

N_local_integrated=sum(S11,S22,S12)*weight_current；M_local_integrated=sum(S11,S22,S12)*z_current*weight_current。N/M_global_integrated按basis旋转；N/M_global_native由原SF/SM旋转，均保留。其每帧L2相对差记录在JSON；不得用积分值覆盖原生SF/SM。moment正负按原section z与SM约定保存。

### 当前截面牵引

current_cut_length_mm是当前单元横向中线长度；切向由相对两边中点连线定义。current_cut_normal在当前切平面内垂直此线，正向朝局部e1。令N为原生膜力张量，q1/q2为SF4/5，T=N+q1(e1⊗e3+e3⊗e1)+q2(e2⊗e3+e3⊗e2)，则current_cut_traction=T*n；current_cut_force_vector=traction*length。current_axial_Pcuts_N按原(nx,ny)网格分组汇总−force_x。它是当前构形牵引积分，不是将局部SF1直接乘参考宽度；不包括额外虚构的接触力。用于重积分时仍须保留其离散近似和原平衡误差。

### 真实屈服状态及反力矩补提

EXTRA###_DATA及相应NODE_ID/ELEMENT_ID数组来自现有ODB只读bulkDataBlocks。JSON的extra_blocks逐块给出field、components、position、section_point_number、description及标签数组。包括原缓存未保留的AC YIELD和RM；按原标签对齐，不假定块顺序等于element_id顺序。AC YIELD为实际输出的活动屈服状态，不用PEEQ阈值伪造。不存在的损伤变量不生成。

独立纯钢板没有混凝土、地基或接触；CPRESS/COPEN/CSTATUS、支撑反力均NOT_APPLICABLE，不填零冒称实测。逐帧FRAME_METADATA.json列出实际可用场。

## 状态选择、匹配与缺失

CORE_EVENTS来自真实已保存帧：原已有关键状态、初始/最后、确认峰值及峰前后比例、端缩目标、added及total w/t目标、原塑性带候选事件。选取真实越过目标附近帧，不插值场；事件名可多项对应一帧。CORE_UNAVAILABLE记录未达到或无法确认事件。塑性带宽度倍增只是原候选带检测量的事件，不等同已证明形成物理塑性铰。

530状态引用保留原condition/target/actual_value/residual；SAME_DELTA、SAME_ADDED_W、OWN_PEAK_RATIO不同匹配准则不得混用。各分卷MATCHED_STATE_INDEX提供本卷身份、原frame及成员路径，外部ALL_530_MATCHED_STATE_MAP提供全部映射。重复引用仅存一份case/frame文件，不删匹配记录。

## 复算与完整性

03包含实际48个INP、原始生成及提取源码、依赖源码、模型JSON、网格、材料曲线和原验证报告。INP独立包含节点/材料/边界/步；历史脚本中的绝对路径应按自己的环境配置。无需ODB即可重新划分空间区域并积分这些已导出的帧；若要其他未导出帧，需原ODB。

每ZIP含PAYLOAD_SHA256.csv(不含自身以避免递归哈希)，外部PACKAGE_SHA256给出ZIP哈希。所有成员字节SHA、ZIP CRC、嵌套NPZ CRC、NumPy无pickle读取及CSV解析均检查，并固定随机种子抽样解压。FILE_MANIFEST列所有包内文件；原有SHA256.csv属于源研究，不能误认为新ZIP哈希。包内源路径仅用于溯源，不影响独立读NPZ。

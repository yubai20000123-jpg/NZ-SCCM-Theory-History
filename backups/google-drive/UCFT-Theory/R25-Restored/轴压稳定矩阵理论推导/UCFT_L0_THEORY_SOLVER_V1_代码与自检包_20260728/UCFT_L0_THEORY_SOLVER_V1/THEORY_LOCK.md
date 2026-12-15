# UCFT完整层0统一理论与Python求解器V3最高优先级锁定汇总
## 新对话迁移版

> **定位**：本文件是“轴压稳定矩阵理论推导 / UCFT完整层0理论”及其Python求解器V3的当前最高优先级迁移文件。后续新对话、V3代码实现、Excel审计、参数数据库和Layer-1研究，均应优先服从本文件。正式工程为独立clean-room项目 `C:\03SCI\UCFT_L0_THEORY_SOLVER_V1`。V2只作为冻结的只读历史参考与经审计代码捐赠源，不再作为正式重构主线。若V2、旧汇总、旧代码、旧公式寄存器、旧审计报告或历史对话与本文件冲突，应将冲突内容视为过时、误标、探索性或已废止，除非用户后续明确修订。

---

# 1. 唯一母体系

完整层0只求解一个统一非线性平衡系统：

\[
\boxed{\mathbf R(\mathbf q,\lambda;\mathbf q_0)=\mathbf 0}
\]

其中：

\[
\mathbf q=[\mathbf q_u,\mathbf q_v,\boldsymbol\eta,\mathbf A^+,\mathbf A^-]^T
\]

- \(\mathbf q_u\)：面内轴向Ritz增量自由度；
- \(\mathbf q_v\)：面内横向Ritz增量自由度；
- \(\boldsymbol\eta\)：整体面外增量模态幅值；
- \(\mathbf A^+,\mathbf A^-\)：上、下钢壳各局部子板的增量幅值；
- \(\lambda\)：轴向平均应变或等价端缩控制参数；
- \(\mathbf q_0\)：整板及各局部子板的初始几何缺陷。

所有Case、所有参数组必须使用同一套材料、运动学、云露局部板理论、残量、Jacobian和路径求解器。不得在求解前划分“屈服控制、局部屈曲控制、Case-1、Case-2、S0、S1、S2”等不同物理模型。

---

# 2. 无初始缺陷与有初始缺陷

## 2.1 无初始缺陷

\[
\mathbf q_0=\mathbf 0
\]

路径为：

\[
\boxed{\text{平直轴压分支}\rightarrow\text{分岔识别}\rightarrow\text{零特征向量微扰}\rightarrow\text{同一非线性残量的非平凡分支}\rightarrow\text{后屈曲}\rightarrow N_u}
\]

分岔点由：

\[
\mathbf K_T\boldsymbol\phi=\mathbf0,
\qquad
\mathbf K_T=\partial\mathbf R/\partial\mathbf q
\]

确定。\(\det\mathbf K_T=0\)或最小特征值为零只表示分岔，不等于\(N_u\)。

分岔后使用：

\[
\mathbf q_{seed}=\mathbf q_{cr}\pm\delta\boldsymbol\phi,
\quad \delta\to0^+
\]

选择正、负非平凡分支，然后继续求解同一残量。

## 2.2 有初始缺陷

\[
\mathbf q_0\neq\mathbf0
\]

从零载无应力参考构形直接延拓：

\[
\boxed{\text{零载}\rightarrow\text{缺陷连续放大}\rightarrow\text{几何/材料耦合}\rightarrow\text{峰值}\rightarrow\text{峰后}}
\]

不需要人为状态切换，也不等待名义临界点后才允许局部或整体变形发展。

## 2.3 统一解释

过去“无缺陷分析失稳后接入含缺陷理论”的正确含义是：在分岔点用趋于零的缺陷种子或零特征向量微扰选择非平凡分支，随后继续求解与有缺陷体系相同的完整非线性残量。不是另换理论，也不是突然加入有限物理缺陷。

---

# 3. 与阮（Nguyen）理论的退化关系

1. \(\mathbf q_0=0\)，在平直构形附近线性化：恢复阮第4章理想墙切线稳定问题。
2. \(\mathbf q_0\neq0\)，仅保留加载增量的一阶项并采用面内—面外近似解耦：恢复阮第6章含缺陷二阶放大形式，例如
   \[
   (\mathbf K+\mathbf S)\mathbf q_m=\mathbf R_0-\mathbf S\mathbf q_0.
   \]
3. 保留全部交叉项、二次项、材料非线性、整体—局部耦合和各局部独立幅值：得到当前完整层0。

因此，阮第4章、第6章和当前完整层0是同一母体系的不同退化层级。

---

# 4. 初始缺陷参考构形

整体初始几何：

\[
w_{g0}=\sum_k\eta_{0k}W_k
\]

局部初始几何：

\[
w_{\ell0}^{\pm}=\sum_iA_{0i}^{\pm}\phi_i^{\pm}
\]

加载增量：

\[
\Delta w_g=\sum_k\eta_kW_k,
\qquad
\Delta w_{\ell}^{\pm}=\sum_iA_i^{\pm}\phi_i^{\pm}
\]

定义：

\[
w_0^{\pm}=w_{g0}+w_{\ell0}^{\pm},
\qquad
\Delta w^{\pm}=\Delta w_g+\Delta w_{\ell}^{\pm}
\]

相对于初始构形的典型增量von Kármán膜应变：

\[
\varepsilon_x^{\pm}=u_{,x}-\lambda+w_{0,x}^{\pm}\Delta w_{,x}^{\pm}+\tfrac12(\Delta w_{,x}^{\pm})^2
\]

\[
\varepsilon_y^{\pm}=v_{,y}+w_{0,y}^{\pm}\Delta w_{,y}^{\pm}+\tfrac12(\Delta w_{,y}^{\pm})^2
\]

\[
\gamma_{xy}^{\pm}=u_{,y}+v_{,x}+w_{0,x}^{\pm}\Delta w_{,y}^{\pm}+w_{0,y}^{\pm}\Delta w_{,x}^{\pm}+\Delta w_{,x}^{\pm}\Delta w_{,y}^{\pm}
\]

增量曲率仅由\(\Delta w\)产生。必须满足：

\[
\boxed{\mathbf R(\mathbf0,0;\mathbf q_0)=\mathbf0}
\]

即含初始缺陷参考构形严格无初始应力。

---

# 5. 动态自由度与Ritz层级

总自由度：

\[
\boxed{n_q=n_u+n_v+n_\eta+n_{\ell}^{+}+n_{\ell}^{-}}
\]

不得硬编码19、27、35或其他总数。

锁定面内Ritz层级：

| 层级 | \(n_u\) | \(n_v\) |
|---|---:|---:|
| Level-1 | 3 | 2 |
| Level-2 | 6 | 5 |
| Level-3 | 10 | 9 |
| Level-4 | 15 | 14 |
| Level-5 | 21 | 20 |

这些是数值精度层级，不是物理机制分类。

面内位移：

\[
u_0=-\lambda X+\sum_rq_{u,r}U_r,
\qquad
v_0=\sum_sq_{v,s}V_s
\]

横向刚体平移通过\(\int_\Omega v_0\,d\Omega=0\)规约消除，不任意固定一点。

锁定基函数：

\[
U_{pq}=C_{pq}^U(1-\xi^2)P_p^{(2,2)}(\xi)P_q(\eta)
\]

\[
V_{pq}=C_{pq}^VP_p(\xi)P_q(\eta)
\]

其中删除\(V\)的常数项，采用面积RMS归一化。

---

# 6. 局部子板完全参数化

80 mm、360 mm、每侧6块等只属于特定历史算例，不得写入求解器核心。

每块子板可变参数包括：

- 宽度\(b_i\)；
- 厚度\(t_i\)；
- 轴向长度\(a_i\)；
- 宽厚比\(b_i/t_i\)；
- 长宽比\(a_i/b_i\)；
- 初始缺陷\(A_{0i}\)及符号；
- 半波候选；
- 材料参数；
- 上下钢壳位置。

支持三种分区输入：

1. `stiffener_positions`：输入内部加劲肋坐标，程序自动补入两侧边界；
2. `subplate_widths`：直接输入子板宽度数组，严格校核\(\sum b_i=B\)；
3. `equal_internal_stiffeners`：输入内部加劲肋数\(n_r\)，若两侧边界均为边界线，则\(n_{sub}=n_r+1\)、\(b=B/(n_r+1)\)。

上下钢壳分区、厚度、材料、初始缺陷和半波候选可不同。

宽厚比由\(b_i,t_i\)自动计算，不作为固定输入常数。

---

# 7. 局部子板唯一固定的理论边界

每块真实子板唯一固定的局部理论处理为：

\[
\boxed{\text{独立子板}+\text{四边固支}+\text{云露连续大挠度/薄膜效应/Galerkin分析}}
\]

PBL仅用于子板分隔和局部固支边界，不计独立轴力、弹簧能、滑移自由度或独立材料承载力。

每块子板只有一个连续局部残量：

\[
\boxed{R_{A_i}(A_i;A_{0i},\mathbf q_u,\mathbf q_v,\boldsymbol\eta,\lambda,\text{material},\text{geometry},\text{half-wave})=0}
\]

- \(A_{0i}=0\)：\(A_i=0\)为平凡分支，临界点由\(\partial R_{A_i}/\partial A_i=0\)自然产生；
- \(A_{0i}\neq0\)：初始缺陷形成受迫项，\(A_i\)从加载初期连续发展。

---

# 8. 正式废止内容

正式求解器中删除/弃用：

- S0/S1/S2枚举；
- `branch_state`、`previous_branch_state`；
- `active_set`；
- \(R_A=A=0\)活动行；
- S0→S1、S1→S2转换；
- 为状态切换服务的单侧Jacobian；
- 以\(A_u\)控制方程切换；
- Case-1/Case-2专用求解器；
- 屈服/屈曲预分类；
- 预设\(\rho\)；
- 根据宽厚比预删局部自由度。

\(A_u\)、屈服顺序、分岔顺序和控制机制只能作为后处理事件。

---

# 9. 材料插件架构

核心求解器只依赖统一材料接口，不依赖某一固定UHPC公式。

统一响应至少包含：

```python
@dataclass
class MaterialResponse:
    stress: np.ndarray
    tangent: np.ndarray
    trial_state: object
    energy_density: float
    valid: bool
    events: tuple[str, ...]
```

统一协议：

```python
class ConstitutiveModel(Protocol):
    model_id: str
    def initial_state(self): ...
    def update(self, strain, previous_state, context): ...
    def commit(self, trial_state): ...
```

当前UHPC首个插件可为：`uhpc_spectral_uniaxial_v1`；当前钢材插件可为：`steel_ideal_plastic_v1`。

仅替换UHPC单轴受压/受拉曲线时，只需新增材料插件和参数schema，无需修改运动学、积分、残量拓扑、Newton、延拓和Excel主结构。

若更换为二维损伤/塑性或三轴约束本构，则扩展材料积分点状态、返回映射、平面应力闭合和一致切线，但仍不得重写求解器其余主框架。

材料必须支持trial/commit/rollback，Newton失败或缩步时不得污染已收敛状态。

---

# 10. 完整残量与Jacobian

\[
\mathbf R=
[\mathbf R_{q_u},\mathbf R_{q_v},\mathbf R_\eta,\mathbf R_{A^+},\mathbf R_{A^-}]^T
\]

- \(\mathbf R_{q_u},\mathbf R_{q_v}\)：UHPC、上钢壳、下钢壳完整膜内虚功；
- \(\mathbf R_\eta\)：整体弯曲、当前膜力几何刚度、整体初始缺陷、整体—局部耦合和上下非对称；
- \(\mathbf R_{A^\pm}\)：各局部子板唯一连续Galerkin残量。

\[
\mathbf K_T=\partial\mathbf R/\partial\mathbf q
\]

必须保留全部25类块；即使某些块理论上为零，也只能完整求导后证明，不得预删。

支持：

- `analytic`：正式求解；
- `finite_difference`：开发基准；
- `hybrid_check`：解析求解并抽样核验。

---

# 11. 路径求解器

唯一入口：

```python
solve_path(case)
```

内部流程：

1. 建模与输入校核；
2. 零载含缺陷参考构形无应力校核；
3. 有缺陷：从零载直接延拓统一残量；
4. 无缺陷：跟踪平直分支、检测分岔、提取零特征向量、启动正负非平凡分支；
5. Newton/阻尼/线搜索/自适应步长；
6. 峰值邻域或折返处切换伪弧长；
7. 后处理、分力校核、能量反力校核和峰值精化。

唯一允许的“分支切换”是完整平衡方程的数学分岔切换，不是局部经验状态切换。

---

# 12. 输入合同

正式案例至少输入：

1. 单位：mm、MPa、N；
2. 几何：轴向长度、板宽、UHPC厚度、上下钢壳分区与厚度、相对中面位置；
3. 材料：UHPC/上钢壳/下钢壳的`material_model_id`与参数；
4. 边界：均匀端缩、横向自由收缩、\(v\)零面积平均、整板面外边界、局部四边固支、加载板摩擦；
5. 初始缺陷：整体模态及幅值、每块局部子板\(A_{0i}\)；
6. 数值近似：Ritz层级、整体模态集合、积分阶次、半波候选；
7. 路径控制：步长、容限、弧长、峰值精化、峰后点数；
8. Layer-1：始终`enabled=false`。

不得输入：`case_type`、`buckling_controlled`、`yield_controlled`、S0/S1/S2、`rho_input`、`Nu_guess`。

---

# 13. 输出合同

求解器输出：

- 完整平衡路径：\(\lambda,\mathbf q,N,N_c,N_s^+,N_s^-\)、残量、步长、迭代数、控制模式；
- 无缺陷分岔：临界应变/轴力、最小特征值、零特征向量、整体/局部成分、正负分支；
- 唯一极限承载力：
  \[
  \boxed{N_u=\max_\lambda N(\lambda)}
  \]
- 峰值状态、左右斜率、峰后有效点；
- 每块子板：\(A_0,A,A_0+A\)、半波、应力、屈服比例、局部能量、轴力贡献、宽厚比、长宽比；
- \(\rho_i(\lambda)\)曲线；
- UHPC与钢材积分点状态；
- 控制机制后处理：屈服先后、分岔先后、整体—局部耦合、初始缺陷主导等。

\(\rho\)和控制机制均为输出，不反向进入层0。

---

# 14. 轴力与单位

\[
N=N_c+N_s^++N_s^-
\]

直接截面积分为首要轴力基准。

若\(\lambda\)为无量纲平均轴向应变，则：

\[
N_{energy}=\frac1{a_c}\frac{\partial U}{\partial\lambda}
\]

必须与直接积分一致。

---

# 15. Layer-1边界

Layer-1只能在完整层0路径完成后读取：几何、正则化宽厚比/长细比、\(\rho\)曲线、\(N_u\)、峰值状态、事件顺序、初始缺陷和模态组成。

正确顺序：

\[
\boxed{\text{完整层0路径}\rightarrow\text{样本后验分类}\rightarrow\text{Layer-1简化曲线}\rightarrow\text{R1/R2拟合}}
\]

不得在R0之前预分类。

---

# 16. 历史错误与污染隔离

长期标记为错误、误标、占位或已废止：

1. 用户从未要求“Case-2无局部屈曲、无初始缺陷Nguyen计算”；任何此类历史结果不得作为锁定Case-2结果。
2. 19 DOF、2×800 mm子板、占位正则软化材料及其\(4.400146641\) MN不是正式层0结果。
3. 旧版\(6.98\times10^9\) N为能量导数未除以轴向长度的量纲错误。
4. S0/S1/S2、活动集、\(R_A=A\)及相关状态切换Jacobian已废止。
5. 80/360 mm只是一组历史案例输入，不是理论参数。
6. 旧代码、旧寄存器或旧报告与本文件冲突时，本文件优先。

---

# 17. V3 clean-room工程决策

## 17.1 正式工程

新的唯一正式工程为：

```text
C:\03SCI\UCFT_L0_THEORY_SOLVER_V1
```

V3必须具备：

- 独立目录；
- 独立Git仓库；
- 独立Python虚拟环境；
- 独立包命名空间；
- 独立案例schema；
- 独立测试体系；
- 独立结果目录；
- 独立公式映射与理论锁定清单。

不得让V3在运行时：

- import V2包；
- 调用V2函数；
- 读取V2缓存或中间状态；
- 依赖V2配置schema；
- 复用V2结果文件作为求解输入；
- 通过软链接或相对路径把V2接入正式执行链。

## 17.2 V2的定位

V2冻结为：

```text
READ_ONLY_HISTORICAL_REFERENCE
```

V2不再继续修补，也不得作为V3主线上的依赖工程。

V2仅允许用于：

1. 查阅历史实现；
2. 提取曾经正确的公式来源线索；
3. 识别已经验证过的通用数学工具；
4. 对照旧错误，防止V3重复踩坑；
5. 作为独立审计证据保存Git历史。

## 17.3 代码复用规则

默认优先重新实现V3核心模块。

允许从V2复制的内容必须同时满足：

- 与本文件最高优先级理论完全一致；
- 不包含S0/S1/S2、活动集、状态切换或占位模型依赖；
- 不依赖V2全局状态、路径、配置、缓存或文件布局；
- 代码本身职责单一、可独立测试；
- 复制后进入V3命名空间；
- 在V3中重新编写测试并通过；
- 复制来源、改动和审计结论有明确记录。

可作为候选捐赠代码的类型包括：

- 无状态数学函数；
- 已核验的多项式/Ritz基函数；
- 数值积分与求积点工具；
- 单位转换和量纲校核工具；
- 已通过独立测试的材料标量曲线；
- 通用线性代数和测试辅助函数。

不得整目录、整包或整求解器复制。

## 17.4 必须在V3重建的核心

以下模块原则上必须按本文件从零重建：

1. 统一初始缺陷参考构形运动学；
2. 动态参数化子板几何；
3. 每块子板唯一连续云露Galerkin局部残量；
4. 完整整体—局部残量组装；
5. 完整Jacobian；
6. 无缺陷平直分支、分岔识别和特征向量分支启动；
7. 有缺陷从零载直接延拓；
8. Newton、线搜索、自适应步长与伪弧长；
9. 材料插件注册、trial/commit/rollback；
10. 统一输入schema；
11. 完整路径、峰值、分力、rho和Excel输出；
12. Layer-0到Layer-1的单向数据接口。

## 17.5 禁止进入V3的历史代码

以下内容不得复制到V3正式主线：

- S0/S1/S2枚举；
- `branch_state`；
- `previous_branch_state`；
- `active_set`；
- \(R_A=A=0\)活动行；
- S0→S1、S1→S2转换；
- 为状态切换建立的单侧Jacobian；
- 以\(A_u\)切换方程；
- Case-1/Case-2专用求解器；
- 屈服/屈曲预分类；
- 固定80/360 mm分区；
- 固定19/27/35 DOF；
- 占位软化材料；
- 占位峰值；
- 使用历史结果反向校准正式残量。

---

# 18. V3推荐目录结构

```text
C:\03SCI\UCFT_L0_THEORY_SOLVER_V1
├─ pyproject.toml
├─ README.md
├─ THEORY_LOCK.md
├─ configs
│  ├─ schemas
│  ├─ examples
│  └─ sweeps
├─ src
│  └─ ucft_l0_theory
│     ├─ geometry
│     │  ├─ panel.py
│     │  ├─ partitions.py
│     │  └─ subplates.py
│     ├─ basis
│     │  ├─ inplane_ritz.py
│     │  ├─ global_modes.py
│     │  └─ local_modes.py
│     ├─ kinematics
│     │  ├─ reference_configuration.py
│     │  └─ strain_curvature.py
│     ├─ materials
│     │  ├─ base.py
│     │  ├─ registry.py
│     │  ├─ uhpc_spectral_uniaxial_v1.py
│     │  ├─ steel_ideal_plastic_v1.py
│     │  └─ states.py
│     ├─ integration
│     │  ├─ quadrature.py
│     │  └─ domains.py
│     ├─ residual
│     │  ├─ inplane.py
│     │  ├─ global_out_of_plane.py
│     │  ├─ local_galerkin.py
│     │  └─ unified.py
│     ├─ jacobian
│     │  ├─ finite_difference.py
│     │  ├─ analytic.py
│     │  └─ hybrid_check.py
│     ├─ continuation
│     │  ├─ newton.py
│     │  ├─ load_control.py
│     │  ├─ bifurcation.py
│     │  ├─ branch_switch.py
│     │  └─ arc_length.py
│     ├─ postprocess
│     │  ├─ forces.py
│     │  ├─ peak.py
│     │  ├─ local_reduction.py
│     │  └─ events.py
│     ├─ io
│     │  ├─ case_loader.py
│     │  ├─ json_output.py
│     │  └─ excel_output.py
│     └─ api.py
├─ tests
│  ├─ unit
│  ├─ regression
│  ├─ theory_limits
│  └─ convergence
├─ tools
│  ├─ audit_v2_donor.py
│  ├─ generate_sweep.py
│  └─ inspect_results.py
└─ results
```

目录可在实现中调整，但必须保持：

- 理论模块解耦；
- 材料可插拔；
- 几何完全参数化；
- 路径求解与物理残量分离；
- V2零运行时依赖。

---

# 19. V3开发顺序

V3不得再次先造占位峰值再补物理模型。推荐顺序：

## M0：工程与锁定

- 创建独立目录、Git和虚拟环境；
- 写入本文件与机器可读锁定清单；
- 建立最小包和测试入口；
- 建立禁止导入V2的测试。

## M1：参数化几何与动态DOF

- 三种子板分区方式；
- 上下钢壳非对称；
- 动态DOF布局；
- 宽度、厚度、宽厚比、长宽比自动派生；
- 严格几何校核。

## M2：Ritz与形函数

- 面内Ritz层级；
- 整体模态；
- 四边固支局部形函数；
- RMS归一化；
- 导数与积分测试。

## M3：材料插件

- 统一材料接口；
- 当前UHPC插件；
- 理想弹塑性钢材插件；
- trial/commit/rollback；
- 一致切线与有限差分核验。

## M4：初始缺陷参考构形

- \(w_0\)、\(\Delta w\)分离；
- 相对初始构形应变；
- 零载无应力；
- 整体与局部缺陷同时支持。

## M5：统一连续局部Galerkin残量

- 每块子板唯一残量；
- 无S0/S1/S2；
- \(A_0=0\)平凡分支；
- \(A_0\neq0\)连续受迫响应；
- 云露公式逐项映射与测试。

## M6：完整残量与有限差分Jacobian

- 组装所有自由度残量；
- 直接轴力分解；
- 低载有缺陷路径；
- 阮第6章退化测试。

## M7：无缺陷分岔

- 平直分支；
- 最小特征值监测；
- 临界点精化；
- 零特征向量；
- 正负分支启动；
- 阮第4章退化测试。

## M8：解析Jacobian与路径

- 完整解析Jacobian；
- hybrid_check；
- 自适应步长；
- 峰值附近伪弧长；
- 峰后有效点。

## M9：输出与审计

- JSON/CSV；
- Excel透明审计；
- 子板逐项输出；
- \(\rho_i(\lambda)\)；
- 力与能量反力一致；
- Ritz、积分、步长和缺陷趋零收敛。

## M10：批量参数分析

只有M0—M9通过后，才生成参数数据库和Layer-1输入。

---

# 20. V3新对话启动指示词

```text
你现在继续“轴压稳定矩阵理论推导 / UCFT完整层0理论”的Python求解器V3 clean-room重建任务。

首先完整读取：
《UCFT完整层0统一理论与Python求解器V3最高优先级锁定汇总_新对话迁移版.md》

该文件是当前最高优先级理论与工程边界。若V2、旧汇总、旧代码、旧公式寄存器、旧审计报告或历史对话与其冲突，必须将冲突内容视为过时、误标、探索性或已废止，不得反向污染该汇总。

新的唯一正式工程：
C:\03SCI\UCFT_L0_THEORY_SOLVER_V1

工程原则：
1. V3独立目录、独立Git、独立虚拟环境、独立包和测试；
2. V3不得import或运行时依赖V2；
3. V2冻结为只读历史参考与经审计代码捐赠源；
4. 默认从零重建核心模块；
5. 只允许逐文件复制经审计确认与锁定理论一致的无状态通用代码，并在V3重新测试；
6. 严禁复制S0/S1/S2、活动集、R_A=A、状态转换、Au切换、占位材料、占位峰值、固定80/360分区和固定DOF代码。

第一阶段只完成：
- V3工程骨架；
- 理论锁定文件落盘；
- 输入schema骨架；
- 材料插件接口；
- 参数化几何与动态DOF；
- 禁止V2运行时依赖测试。

随后按汇总文件M1—M10顺序连续推进。

正式目标：
统一残量R(q,lambda;q0)
→ 有缺陷从零载直接延拓
→ 无缺陷平直分支与分岔/特征向量分支启动
→ 完整路径
→ Nu
→ 每块子板rho
→ Excel透明审计
→ 批量参数数据库。

不得先制造占位路径或占位Nu。
```

---

# 21. 最终锁定语句

\[
\boxed{\text{输入材料、几何、边界和初始缺陷，求同一个完整非线性矩阵平衡路径，再由路径得到分岔、屈服、局部响应、}\rho\text{和 }N_u}
\]

局部子板唯一固定的是：

\[
\boxed{\text{独立子板}+\text{四边固支}+\text{云露连续大挠度/薄膜效应/Galerkin分析}}
\]

其尺寸、厚度、宽厚比、长宽比、初始缺陷、材料和半波候选均为输入或派生变量。

UHPC材料必须通过可插拔本构接口加载；未来更换本构不应导致完整求解器重建。

**文件状态：V3最高优先级长期锁定。**

**工程状态：V2冻结只读；V3为唯一正式clean-room实现主线。**

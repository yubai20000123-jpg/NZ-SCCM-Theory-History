# 01 THEORY TO CODE MAPPING R04

| 理论公式/对象 | 残量块 | Jacobian块 | 冻结源码 | 函数 | 行号 | 自检 | 正式证据 |
|---|---|---|---|---|---|---|---|
| 面内 Jacobi/Legendre Ritz | u,v | u/v<-u/v | model.py | index_pairs; inplane_basis | 94–140 | M增阶 | DOF_LAYOUT/DOF_LABELS |
| 整体正弦模态 | eta | eta相关 | model.py | global_modes; mode_basis | 99–158 | M增阶 | ACCEPTED_PATH_POINTS |
| 局部子板形函数 | A± | A±相关 | model.py | local_basis | 161–169 | 局部幅值审计 | LOCAL_SUBPLATE_TRACE |
| UHPC von Kármán 应变 | u,v,eta | 全局行 | model.py | CaseModel._uhpc_kinematics | 403–443 | Jacobian 25块 | 材料NPZ |
| UHPC 标量骨架 | 材料 | 材料切线 | model.py | scalar_uhpc | 172–205 | 材料/能量 | uhpc_stress/tangent |
| UHPC 隐式平面应力 | 材料 | 材料切线 | model.py | uhpc_plane_stress | 208–294 | 解析-差分 | uhpc_stress/tangent |
| 钢材理想弹塑性 | 材料 | 壳体相关块 | model.py | steel_response | 297–304 | 屈服比例 | shell_stress/tangent |
| 局部 Galerkin 残量 | A± | A±<-* | model.py | CaseModel.assemble | 445–565 | Jacobian 25块 | R/K/LOCAL trace |
| 完整残量与 Jacobian | 全部 | 25块 | model.py | CaseModel.assemble | 445–565 | 25块审计 | MATRIX_SNAPSHOTS |
| SVD Newton/缩放/线搜索 | 全部 | 线性化 | solver.py | _linear_solve; _scales; newton_fixed_lambda | 72–139 | 复算计数 | NEWTON/LINE_SEARCH |
| 伪弧长 | q,lambda | 增广系统 | solver.py | newton_arc; _continue_arc | 142–435 | 割线点积 | STEP_ATTEMPTS |
| Schur 分岔 | 完美A | 凝聚块 | solver.py | _condensed_perfect; _refine_bifurcation; _seed_branch | 192–304 | Q9平凡分支 | PATH_SUMMARY |
| 峰值细化 | lambda | 定lambda平衡 | solver.py | _refine_peak_load | 317–384 | 峰值容限 | PEAK_REFINEMENT_TRACE |
| Q/M收敛 | 离散 | 跨运行比较 | run_formal.py | compare; run_one | 39–170 | 相邻层级 | convergence.json |

行号以 `SOURCE_SNAPSHOT_R04/` 中 SHA 锁定的 R03 原始源码为准；R04 观测代码不作为理论来源。

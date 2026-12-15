# NZ-SCCM 方程注册表 v0.1

| ID | 方程/对象 | 身份 | 程序对象 | 当前状态 |
|---|---|---|---|---|
| E01 | Nguyen二维混凝土状态 \(S\in\{U,TC,TT,CC,TCX\}\) | SOURCE | `NguyenConcreteMonotonic.update` | 复用并测试 |
| E02 | Nguyen钢筋双线性关系 | SOURCE | `BilinearSteel.update` | 复用并测试 |
| E03 | \(\mathbf D_T=\int z^2\mathbf C_T\,dz+\mathbf D_r\) | SOURCE_EQUIVALENT/PROJECT_ASSEMBLY | `PanelEvaluator.evaluate` | 已实现 |
| E04 | \(D_x=D_{11},D_y=D_{22},D_{xy}=2D_{66}\) | ZHOU_MAPPING | `PanelEvaluator.evaluate` | 已实现 |
| E05 | \(D_{\mu,eff}=(D_{12}+D_{21})/2\) | PROJECT_DERIVED_EXTENSION | `PanelEvaluator.evaluate` | 已实现，非对称切线保护 |
| E06 | \(H_{eff}=D_{\mu,eff}+D_{xy}\) | ZHOU_STRUCTURE + PROJECT_EXTENSION | `PanelEvaluator.evaluate` | 已实现 |
| E07 | \(m_*=(D_x/D_y)^{1/4}a/b\) | ZHOU | `candidate_modes` | 已实现，仅用于检查/扩充 |
| E08 | \(N_{cr,m}=\pi^2D_xa^2/(m^2b^4)+\pi^2D_ym^2/a^2+2\pi^2H/b^2\) | ZHOU | `modal_components` | 已实现 |
| E09 | \(F_{S,m}(\varepsilon)=N_{cr,m}(\varepsilon)-N(\varepsilon)=0\) | PROJECT_DERIVED_EXTENSION | `eigenvalue`, `isolate_roots` | 已实现 |
| E10 | 根合法性：同一材料状态区间内过零、\(N>0\)、有限、状态来源合法 | PROJECT_DERIVED_EXTENSION | `isolate_roots` | 部分实现 |
| E11 | 多模态一般各向异性小矩阵 \(\lambda_{min}[\mathbf K_{S,\mathcal M}]=0\) | PROJECT_DERIVED_EXTENSION | 未实现 | OPEN |
| E12 | Nguyen完整第4章矩阵与NZ-SCCM投影等价性 | REQUIRED_AUDIT | 未实现 | OPEN |

## 符号方向

程序内部 `eigenvalue` 返回

\[
\Lambda_{S,m}(\varepsilon)=N_{cr,m}^{T}(\varepsilon)-N(\varepsilon).
\]

保留根要求根前 \(\Lambda>0\)、根后 \(\Lambda<0\)，表示最小模态刚度从正值穿越零值。

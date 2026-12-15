# NZ-SCCM PR-GOVO v0.4.2：37项旧编译器复用与精确矩项增长报告

## 1. 本轮执行

本轮未建立新的D15编译器，而是复用历史v0.5.5的精确半波应变场、SparsePolynomial、精确三角矩、精确厚度矩及向量算子残量组装规则。

当前37个Chebyshev基先严格化为有限不变量单项式，再利用线性性逐项编译。

## 2. 重要尺度修正

旧D15应变场以压缩峰值应变归一化，因此物理算子中的应变比例项进入旧编译器时必须乘以 eps_c0。当前弹性b系数为：

```text
b_elastic = E * eps_c0 = 60 MPa
```

这修正了早期原型中把b_elastic误写为E的尺度错误。

## 3. 项增长

```text
ORIGINAL_CHEBYSHEV_BASIS = 37
A_INVARIANT_MONOMIALS     = 18
B_INVARIANT_MONOMIALS     = 20
COMPILE_TASKS             = 38
TOTAL_WORKER_CPU_SECONDS  = 169.602
MAX_SINGLE_SECONDS        = 22.126
```

精确残量：

```text
R_r terms = 80
R_q terms = 89
max r power = 8
max q power = 17
```

精确Jacobian：

```text
K_rr terms = 64
K_rq terms = 72
K_qr terms = 72
K_qq terms = 81
```

## 4. 复用等价性

代表性高阶项a*I1^7和b*I1*I2^3分别用旧通用组装与本轮线性专用组装计算，结果逐项完全相同：

```text
REPRESENTATIVE_REUSE_EQUIVALENCE = PASS
```

本轮唯一性能适配是延后中间因式分解；没有改动应变场、虚功、积分公式或最终残量。

## 5. Jacobian性质

```text
JACOBIAN_SYMMETRIC = False
ASYMMETRY_MAP_TERMS = 71
```

PR-GOVO是向量算子而非标量势，本轮精确编译确认交叉块不对称。这是解除保守势约束后的理论结果，不是编译错误。

## 6. 门禁

```text
EXACT_MATRIX_REUSE_COMPILE = PASS
SPATIAL_NUMERICAL_INTEGRATION = ZERO
NEW_PARALLEL_D15_COMPILER = NO
ORDER_ABOVE_N8 = NO
COEFFICIENT_MODIFICATION = NO
```

```json
{
  "all_38_invariant_monomials_compiled": true,
  "representative_reuse_equivalence": true,
  "total_worker_cpu_seconds_le_240": true,
  "max_single_compile_seconds_le_30": true,
  "combined_residual_terms_le_150_each": true,
  "combined_jacobian_terms_le_150_each": true,
  "weighted_order_not_increased": true,
  "coefficients_not_modified": true,
  "spatial_numerical_integration_zero": true,
  "new_parallel_compiler_not_created": true
}
```

## 7. 当前边界

本轮只证明37项材料算子能够生成有限、紧凑、可审计的精确残量和Jacobian。它没有证明结构极限点正确，也没有发布生产材料系数。

下一步仅允许执行一次不调参的N=4、6、8结构分支诊断，检查原点连通、首个极限点、材料域越界、阶次稳定性和非对称Jacobian引起的支路问题。失败时不得继续升阶或用板荷载调系数。

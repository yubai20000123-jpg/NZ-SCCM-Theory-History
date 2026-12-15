# NZ-SCCM G26：连续材料场的 moment-first D15 编译器

## 1. 本轮路线

本轮没有把材料场重新变成离散材料点。

正式材料仍然直接使用 G22 FINAL 连续解析式：

`sigma_i/fc = K180(e_i) * U70((e_i + nu e_j)/(1-nu^2)) * M90(e_j) + H180(e_i)`

形式链保持为：

`continuous strain field -> continuous stress/tangent field -> exact D15 contraction`.

数值空间积分只作为独立程序核验，不进入正式 P、R_A 算子。

## 2. moment-first 双权重恒等式

任意同轴矩阵多项式写成 `F = a I + b E`。
利用二维 Cayley-Hamilton：`E^2 = I1 E - I2 I`。
若最终线性泛函是 `L(F)=Integral(w_a a + w_b b)dV`，
则把一个同轴因子 `X=a_X I+b_X E` 从材料侧移到权重侧，严格得到：

`w_a_new = a_X*w_a + b_X*w_b`

`w_b_new = a_X*w_b + b_X*(I1*w_b - I2*w_a)`.

所以 K、U、M、H 的 Chebyshev recurrence 直接作用在终端积分权重上，而不是先生成巨大空间应力多项式。

## 3. 新的稳定 D15 空间基

为了避免高阶 raw monomial 的灾难性相消，本轮进一步利用半波运动学的奇偶闭包：

`s=sin^2(X), t=sin^2(Y), eta=zeta^2, chi=sin(X)sin(Y)zeta`, 且 `chi^2=s*t*eta`。

所有连续场可写成 `F_even(s,t,eta) + chi*F_odd(s,t,eta)`。
s、t 使用 shifted-Chebyshev；eta 使用 shifted-Jacobi `P_n^(0,-1/2)`。
这三组基分别与 D15 的 X、Y、厚度积分测度正交。

因此积分不再逐项调用数值积分；偶部最终只需取 `(0,0,0)` 基系数并乘 `2*pi^2`，奇部严格为零。
这和 D15 精确矩完全等价，但数值条件明显优于 raw-power 展开。

## 4. 连续低阶交叉检查

|   degree_prefix |   diagnostic_P |   moment_first_P |   moment_first_P_abs_error |   diagnostic_R |   moment_first_R |   moment_first_R_abs_error |   moment_first_wall_s |   moment_first_P_support |   moment_first_R_support |     naive_P |   naive_P_abs_error |     naive_R |   naive_R_abs_error |   naive_wall_s |
|----------------:|---------------:|-----------------:|---------------------------:|---------------:|-----------------:|---------------------------:|----------------------:|-------------------------:|-------------------------:|------------:|--------------------:|------------:|--------------------:|---------------:|
|               5 |       -14.2935 |         -14.2935 |                2.30926e-14 |       -59.1446 |         -59.1446 |                7.03437e-13 |              0.144313 |                     1914 |                     2362 |    -14.2935 |         2.4869e-14  |    -59.1446 |         8.17124e-13 |      0.0136526 |
|              10 |       -14.8177 |         -14.8177 |                1.43885e-13 |       -97.8054 |         -97.8054 |                1.47011e-10 |              1.28701  |                    13965 |                    15678 |    -14.8177 |         3.26733e-06 |    -97.8059 |         0.00045484  |      0.16929   |
|              15 |       -14.4985 |         -14.4985 |                1.17799e-10 |       -87.3221 |         -87.3221 |                7.13078e-09 |              5.02066  |                    33750 |                    39842 | -38678.7    |     38664.2         | 559585      |    559673           |      4.15525   |
|              20 |       -14.6169 |         -14.6169 |                6.90994e-09 |       -85.0584 |         -85.0584 |                2.09909e-07 |             12.3079   |                    53338 |                    63228 |    nan      |       nan           |    nan      |       nan           |    nan         |

主要结论：

- degree 5、10、15、20 的 parity-orthogonal moment-first 结果均与独立连续材料积分保持一致；
- degree 15 时旧的 expand-then-integrate 已出现灾难性相消，而新算法仍给出正确物理量级和高精度结果；
- 因此前一轮真正的问题是中间表示与相消，而不是连续材料理论本身。

## 5. 完整 G22 性能门禁

完整 U70/K180/H180/M90 固定状态受控测试：`TIMEOUT_20S_CONTROLLED_BENCHMARK`。

所以当前裁决不是重新拟合材料，而是：

`PASS_CONTINUOUS_MOMENT_FIRST_ALGEBRA / HOLD_FULL_DEGREE_PERFORMANCE`.

剩余问题仅为 parity-orthogonal 稀疏场的数据结构和张量收缩效率。
后续禁止再回到“材料点云 -> 代理面 -> D15”的路线。

## 6. 下一正式动作

继续优化同一个连续 dual/moment contraction：使用块张量、紧凑索引或直接矩算子，而不改变 G22 材料。
只有完整 fixed-state contraction 达到生产速度后，才生成 P(delta,A)、R_A(delta,A)、L(delta,A) 并进入 Swartz24 全实根计算。
# 历史单算回归与正式认证计划

## 1. 验收原则

历史Case-1、Case-2结果不是写入求解器的目标常数，但必须作为外部回归测试。

禁止：

- 通过改变材料或缺陷使峰值靠近历史值；
- 在核心代码中识别Case名称；
- 只比较最终Nu而不比较中间路径。

必须：

- 在外部测试中加载历史参数；
- 回放每个历史路径点；
- 比较应变、应力、分力、局部状态、残量和Jacobian；
- 找到第一个发生偏离的公式或数值步骤。

## 2. Case-1回归

Case-1应首先证明：

1. 120 mm及80 mm子板均满足局部弹性临界应力高于屈服；
2. 峰前全部局部新增幅值保持0；
3. S0材料路径及屈服封顶正确；
4. 旧低阶全局位移场可嵌入新完整母系统；
5. 在相同低阶子空间和相同路径口径下复现历史分力路径。

若Case-1不一致，问题必然位于全局位移场、UHPC积分、钢壳S0应力、初始构形或路径口径，而不能归咎于S1。

## 3. Case-2回归

Case-2应证明：

1. 80 mm边条保持直接材料控制；
2. 360 mm内部子板满足 \(\sigma_{cr}^{E}\approx249.28\) MPa；
3. 初始缺陷系数为0.225 mm；
4. S1云露平均应力和应变公式逐点一致；
5. \(A_u\)由局部最大压应力达到355 MPa确定；
6. S2采用固定 \(A_u\) 和平均极限应力；
7. 钢壳平均应力折减正确反馈到整体平衡。

## 4. 当前配置

提供：

- `configs/examples/case1_Q9V3L8.json`
- `configs/examples/case2_Y5D2F7.json`

这些配置只冻结当前已知几何、缺陷、材料和半波数。UHPC抗拉强度输入的历史来源仍需单独核对，因此配置文件已显式记录该问题。

## 5. 认证状态

当前：

```text
MECHANISM_CONTRACT = PASS
ZERO_LOAD_AND_DOF_TESTS = PASS
LOCAL_BRANCH_METADATA = PASS
LEGACY_PATH_REGRESSION = NOT RUN
FORMAL_LAYER0_CERTIFICATION = NOT ISSUED
```

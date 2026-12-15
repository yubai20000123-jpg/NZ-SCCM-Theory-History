# 紫线钢壳整体W+子波A 两元非线性重新移植及失败审计（2026-10-31）

这是实际运行的模型对比包，不是已经完成可靠 Pu 预测的生产版本。

## 使用方式

```bash
pip install numpy scipy pandas matplotlib
python test_transfer.py
python purple_corrected.py
python make_comparison.py
```

入口 `purple_corrected.py` 默认运行“横向平均弹性释放 + 模态正向膜功限幅 + 各自解析临界阈值”试算。`purple_base_lateral.py` 是完整的几何+七Lagrange节点+RMS Mises双弦+抗弯恢复算子；`fourier_exact.py` 使用有限Fourier代数实现面积解析积分；没有Gauss积分点。`test_transfer.py` 检验临界应变、矩阵对称、弹性横向合力、虚功能量梯度与有效候选的非负/残量/Qmin。

## 数学约定

- 单片纯钢壳、四边整体简支一阶 \(\Phi=\sin(\pi x/b)\sin(\pi y/a)\)，子仓固支且外鼓非负 \(\Psi=(1-\cos(2N\pi x/b))(1-\cos(2m\pi y/a))/4\)。
- 固定端缩平均应变 \(d\)，两个非线性未知量是整体增量W和局部增量A，轴力 \(P=-bt\sum_j\omega_jn_{y,j}\)。
- 几何基保持 \(G_G=\frac12(\Phi_x^2,\Phi_y^2,2\Phi_x\Phi_y)\)、 \(G_L=(\Phi_x\Psi_x,\Phi_y\Psi_y,\Phi_x\Psi_y+\Phi_y\Psi_x)\)、\(L_L=\frac12(\Psi_x^2,\Psi_y^2,2\Psi_x\Psi_y)\)。系数分别为 \(2W_0W+W^2\)、\(W_0A+A_0W+WA\)、\(2A_0A+A^2\)。
- 保留原紫线Lagrange七节点q_j和投影方式、穿厚度Mises二次判区、全厚塑性顶点双弦、弯曲遗漏量恢复。不能与Bernstein七B混称。
- 对局部函数按Rayleigh能量计算的压缩参考临界应变：

\[
\epsilon_{cr,A}=\frac{\pi^2t^2}{12(1-\nu^2)}\left[\frac{4a^2N^4}{m^2b^4}+\frac{4m^2}{a^2}+\frac{8N^2}{3b^2}\right].
\]

- 钢壳横向自由时，在线弹性预凝聚中每一非均匀几何应变基 \(G_i\) 的 \(\epsilon_x\) 常数项减去 \(\langle G_{i,x}+\nu G_{i,y}\rangle\)，确保在弹性阶段全域平均 \(N_x=0\)。这不是塑性状态的精确当前横向平衡条件。
- 新模型正向容量：对每个广义方向r，以原紫线的“投影膜功减均匀泊松响应”构造 \(I_{jr}\)；其激活参考尺度使用各自的Rayleigh临界应变；为防止广义切断大于实际正功，受限版本把 \(I_{jr}^+\) 限定在原节点该方向正向膜功以内。这是可解释的双模态扩展，不是原紫线原式的严格等价复制。

## 三类数据

1. `legacy_b2500.csv`, `legacy_b5000.csv`：旧双模态原算例；
2. `bounded_roots.csv`：解析局部阈值 + 正功上限（横向均匀应变仍固定为原值）；
3. `lateral_bounded_roots.csv`：解析局部阈值 + 正功上限 + 弹性横向自由释放；
4. `revised_roots.csv`：诊断性未限幅容量（非推荐），说明无上限投影会产生灾难性过扣减。

## 实测结论

两个板宽的逐点响应确有巨大分歧，但没有一条版本已取得可信的纯钢壳局部屈曲后 \(P_u\) 预测。未限幅会使W通道正功被基本抵消，轴力异常低；限幅但不横向释放维持了此前几何相似的近两倍荷载，仅5000板宽在较大端缩时找到A约0.038~0.158mm的小幅局部根；增加解析横向释放后，5000宽度轴力甚至降到2500宽度的一半，显示整个纯钢壳全局挠度能量通道非常敏感。这些曲线不能任意筛选成准确答案。

### 下一处真正的模型选择，不是再改数值系数

孤立钢壳的整体挠度W独立平衡与真实UCFT组合构件的W平衡不同。实际UCFT的W应由钢壳和UHPC的整体广义功共同承担；若纯钢壳的W发生巨大重排，再用两片壳轴力之和代表UCFT总轴力，将产生不可信的P-W尺度。后续应在这一点的物理合同上做选择：保留单壳的局部A子方程与非线性材料，但整体W方程须与UHPC共享；这仍不要求引入PBL分布压力或新增复杂自由度。

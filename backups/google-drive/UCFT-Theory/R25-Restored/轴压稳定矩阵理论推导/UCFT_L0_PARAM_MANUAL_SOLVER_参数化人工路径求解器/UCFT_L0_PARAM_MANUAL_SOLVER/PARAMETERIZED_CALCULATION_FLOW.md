# 参数化人工路径级 L0 计算流程

## 1. 输入

输入几何、材料、分区、初始缺陷、路径闭合参数和输出参数。输入阶段不生成 `case_type`，不做 S0/S1/S2 路径分类，不允许 PBL 进入承载力。

## 2. 基础节点

计算：

- `Ac = Bc * tc`
- `As_side = Bc * ts`
- `Nmat = Ac * fc + 2 * As_side * fy`
- `eps_y_ro = fy/Es + p_ro`
- `Ny = Ac * sigma_c(eps_y_ro) + 2 * As_side * fy`

并输出局部子板弹性屈曲参数。

## 3. 路径推进

采用平均路径参数 `lambda`：

```text
lambda_start -> lambda_end
```

每个路径点计算：

```text
eta(lambda)
core_avg_eps(lambda)
core_max_eps(lambda)
steel_plus_eps(lambda)
steel_minus_eps(lambda)
local panel stress and state
Nc, Ns_plus, Ns_minus, N_total
events
valid_for_capacity
```

## 4. UHPC

UHPC 使用单轴压缩曲线：

```text
E0 = fc / eps_c0
n_c = Ec / E0
xi = eps / eps_c0
```

峰前：

```text
sigma_c = fc * (n_c*xi - xi^2) / (1 + (n_c-2)*xi)
```

峰后：

```text
sigma_c = fc * xi / (2*(xi-1)^2 + xi)
```

## 5. 钢材

钢材采用 Ramberg-Osgood 反算：

```text
eps = sigma/Es + p_ro*(sigma/fy)^n_ro
sigma <= fy
```

## 6. 局部子板

局部子板逐块计算。默认支持：

- `steel_ro`：仅钢材 R-O，适合 80 mm / 120 mm 峰前不控制子板；
- `yun`：360 mm 云露局部平均本构，使用 `kcrx`、`kp`、`A0`、`Au` 等输入。

## 7. 有效路径

若 `stop_capacity_at_uhpc_peak=true`，则 `core_max_eps > eps_c0` 后的点标记为诊断点，不进入 `Nu`。

```text
Nu = max(valid_path.N_total)
```

## 8. 峰值细化

在粗网格峰值邻域自动加密，并重新计算局部路径点。细化不改变参数、不调参、不纳入无效点。

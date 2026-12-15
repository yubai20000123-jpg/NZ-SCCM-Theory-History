# NZ-SCCM v0.3 材料状态矩阵族

以下矩阵是Nguyen来源状态关系在给定应变和合法主动集种子上的数值实例。状态函数本身仍为参数化矩阵族，不是常数矩阵。

## U

- admissible: `True`
- reason: `ACTIVE_SET_SELF_CONSISTENT`
- strain: `[-0.0005, -0.0002, 0.0001]`
- stress MPa: `[-11.106502, -6.2839657, 0.80375604]`
- engineering tangent MPa:
```text
[18319.077, 3650.1742, 234.36973]
[3079.4919, 21481.323, 387.78512]
[139.25601, 292.6714, 8063.1296]
```

## TC

- admissible: `True`
- reason: `ACTIVE_SET_SELF_CONSISTENT`
- strain: `[0.0003, -0.001, 0]`
- stress MPa: `[2.1811111, -18.431635, 0]`
- engineering tangent MPa:
```text
[-1711.1111, 0, 0]
[0, 12452.472, 0]
[0, 0, 5845.951]
```

## TT

- admissible: `True`
- reason: `ACTIVE_SET_SELF_CONSISTENT`
- strain: `[0.0003, 0.0002, 0]`
- stress MPa: `[2.1811111, 2.3522222, 0]`
- engineering tangent MPa:
```text
[-1711.1111, 0, 0]
[0, -1711.1111, 0]
[0, 0, 932.20339]
```

## CC

- admissible: `True`
- reason: `ACTIVE_SET_SELF_CONSISTENT`
- strain: `[-0.004, -0.003, 0]`
- stress MPa: `[-22.5, -23.75, -7.6540425e-17]`
- engineering tangent MPa:
```text
[-1291.8561, -232.53411, 1.2621774e-29]
[-232.53411, -1291.8561, 2.4320392e-46]
[1.2621774e-29, -6.3108872e-30, -529.66102]
```

## TCX

- admissible: `True`
- reason: `ACTIVE_SET_SELF_CONSISTENT`
- strain: `[0.0003, -0.005, 0]`
- stress MPa: `[2.1811111, -22, 0]`
- engineering tangent MPa:
```text
[-1711.1111, 0, 0]
[0, -1100, 0]
[0, 0, 5845.951]
```

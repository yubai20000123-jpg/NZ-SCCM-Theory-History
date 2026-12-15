# 代码结构

```text
src/ucft_l0_foundation/
    basis/          面内Ritz、整体和局部形函数
    dof/            动态完整自由度编号
    geometry/       上下钢壳独立子板
    integration/    Gauss及每半波分段积分
    kinematics/     初始参考构形von Karman运动学
    materials/      UHPC和钢材基础材料接口
    foundation.py   只组装基础设施，不含控制方程

src/ucft_l0_mechanism/
    local_states.py S0/S1/S2、Yun公式、Au及有效应力
    system.py       唯一完整母残量与力恢复
    newton.py       固定活动集Newton、活动集更新、伪弧长Newton
    path.py         连续路径、远根拒绝、峰值识别
    trace.py        JSONL/NPZ全量证据
    cli.py          唯一运行入口
```

旧的统一连续Galerkin残量求解器源码未包含在本包中，避免误调用。

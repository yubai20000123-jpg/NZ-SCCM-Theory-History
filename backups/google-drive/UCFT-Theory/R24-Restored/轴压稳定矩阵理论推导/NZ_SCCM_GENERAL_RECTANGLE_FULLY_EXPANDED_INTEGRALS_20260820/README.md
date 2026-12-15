# NZ-SCCM 一般矩形混凝土板：完全展开后的解析积分账本

本包对应一般矩形板：

- `0 <= x <= b`
- `0 <= y <= ell`
- `-t/2 <= z <= t/2`

结构未知量仅为 `Delta, A, eps_m`。

## 关键说明

1. 所有 CSV 已完成 `x,y,z` 三重积分，表内无 `x,y,z`，无积分号。
2. 导出前已把内部计算用的 `Q=A^2-A0^2`、`R=A-A0` 完全展开，因此表内只保留基本量：
   `Delta,A,A0,eps_m,nu,b,ell,eps0,pi,t`。
3. TC 表：
   `quantity/fc = Σ C * Delta^eD * A^eA * A0^eA0 * eps_m^em * nu^enu * b^eb * ell^eell * eps0^ee0 * pi^epi * t^et`
4. CC 表多一列 `kappa_power`：
   `quantity/fc = Σ C * kappa^k * ...`，
   其中 `kappa=E0*eps0/fc`。
5. `numerator/denominator` 为相对于当前已给定的十进制 P6 系数的精确有理结果；`decimal` 仅便于阅读。
6. 本包只表示“分支公式在整个矩形域上延拓并积分”的闭式结果，不在此文件中处理 CC/TC/TT 分支选择逻辑。

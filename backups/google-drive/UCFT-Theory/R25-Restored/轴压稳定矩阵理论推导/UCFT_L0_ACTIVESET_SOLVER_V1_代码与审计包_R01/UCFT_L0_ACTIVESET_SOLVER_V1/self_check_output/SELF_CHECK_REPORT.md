# 自检报告

- pytest：8/8 PASS
- compileall：PASS
- smoke path：maximum_load_reached，接受点 3，拒绝步 0
- Case-1配置：DOF=43，零载残量=0.0，全部局部子板为直接材料控制分支
- Case-2配置：DOF=27，零载残量=0.0，四块360 mm内部子板进入S1候选
- 360 mm子板：sigma_crE=249.279401279 MPa，Au=1.091114286 mm，sigma_u_avg=301.871332223 MPa

## 正式状态

`FORMAL_LAYER0_CERTIFICATION = NOT_ISSUED`

原因：尚未完成历史单算全路径回归和解析Jacobian认证。

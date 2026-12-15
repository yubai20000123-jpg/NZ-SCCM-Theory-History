# NZ-SCCM v0.3 完整块矩阵族

广义坐标分为面外Navier幅值a、面内Ritz坐标m和轴向平均应变eta。固定eta时，平衡切线按

\[
K_lpha=egin{bmatrix}K_{ww}&K_{wm}\K_{mw}&K_{mm}\end{bmatrix}
\]

分块。每个块均由同一trial材料状态、同一厚度积分和同一Nguyen第6章运动学组装。程序同步保留材料切线部分和当前应力几何部分，并验证

\[
K=K_{material}+K_{geometric}.
\]

抽象夹具最大闭合相对误差见完整性报告。

# BH100：固定复合多波三元模型的 Airy 七源解析化（R17）

## 模型身份与计数

面外未知量：C、A_+、A_-（3个）。三个物理 Airy 应力函数：F_c、F_+、F_-。当 R_+=R_-=0、初始缺陷取零时，Airy 二次协调源由 UHPC 的1类、每侧钢壳的3类组成，合计 **7类已知空间源**；这不是7个未知幅值。源函数逐个具有2、8、7个三角谐波，局部钢壳活跃子板的每点源在同一相位表达中只有17项，并不需要266个独立函数。

**审计边界：**本文件仅建立并核验各开放子板内部 Airy 非齐次方程的显式特解。真正的 F=F_p+F_h 中，齐次部分必须根据外周面内边界、相邻子板内力/位移连续和实际肋线力传递决定。未闭合 F_h 前，不宣称完成真实 BH100 的三元非均匀膜虚功和全过程荷载。

## 一、完整几何函数

BH100 a=10000 mm，b=5000 mm，内部子板宽度 h=1125 mm。

\[\Phi=\sin(\pi x/10000)\sin(\pi y/5000),\]
\[\Psi_+=(1-\cos(18\pi x/10000))(1-\cos(2\pi(y-812.5)/1125))\quad (812.5\le y\le4187.5),\]
\[\Psi_-=(1-\cos(18\pi x/10000))(1-\cos(2\pi(y-250)/1125))\quad (250\le y\le4750),\]
在各自上述区间以外 \(\Psi_s=0\)。三层面外位移：\(w_c=C\Phi,w_+=C\Phi+A_+\Psi_+,w_-=C\Phi+A_-\Psi_-\)。同向复合多波共用幅值；钢肋弯曲能和预压几何刚度仍在总虚功内，线弹性有限PBL部分可返回五元或采用 R15 消元。

## 二、兼容方程

对各层（以应力 Airy 函数计）：
\[\nabla^4F_s=E_s(w_{s,xy}^2-w_{s,xx}w_{s,yy}),\quad N_x=t_sF_{s,yy},\ N_y=t_sF_{s,xx},\ N_{xy}=-t_sF_{s,xy}.\]
UHPC 的 E_s 换 E_c、t_s 换 t_c。定义 \(\mathcal S(f)=f_{xy}^2-f_{xx}f_{yy}\) 和 \(\mathcal B(f,g)=2f_{xy}g_{xy}-f_{xx}g_{yy}-g_{xx}f_{yy}\)，这些是下面明确展开的微分算子，不是待求函数。

于是
\[\nabla^4F_c=E_c C^2\mathcal S(\Phi),\]
\[\nabla^4F_+=E_s\{C^2\mathcal S(\Phi)+CA_+\mathcal B(\Phi,\Psi_+)+A_+^2\mathcal S(\Psi_+)\},\]
\[\nabla^4F_-=E_s\{C^2\mathcal S(\Phi)+CA_-\mathcal B(\Phi,\Psi_-)+A_-^2\mathcal S(\Psi_-)\}.\]

## 三、全部17项源函数（开放子板内部）

仅为书写紧凑，设 \(\alpha=\pi/10000,\beta=\pi/5000,k=18\pi/10000,l=2\pi/1125\)；\(X=\alpha x,Y=\beta y,U=kx,V=l(y-y_0)\)。上侧 \(y_0=812.5\)，下侧 \(y_0=250\)。

### 3.1 整体平方：2项

\[\boxed{\mathcal S(\Phi)=\frac{\alpha^2\beta^2}{2}\cos 2X+\frac{\alpha^2\beta^2}{2}\cos2Y}\]

### 3.2 局部平方：7项

\[\boxed{\begin{aligned}\mathcal S(\Psi)=k^2l^2\big[&-\tfrac12\cos2U-\tfrac12\cos2V-\cos U\cos V\\&+\tfrac12\cos U+\tfrac12\cos V+\tfrac12\cos2U\cos V+\tfrac12\cos U\cos2V\big].\end{aligned}}\]

### 3.3 整体—局部交叉：8项

\[\boxed{\begin{aligned}\mathcal B(\Phi,\Psi)={}&\frac{\alpha^2l^2}{2}\sin X\sin(Y+V)+\frac{\alpha^2l^2}{2}\sin X\sin(Y-V)\\&+\frac{\beta^2k^2}{2}\sin(X+U)\sin Y+\frac{\beta^2k^2}{2}\sin(X-U)\sin Y\\&+\left(\frac{\alpha\beta kl}{2}-\frac{\alpha^2l^2+\beta^2k^2}{4}\right)\sin(X+U)\sin(Y+V)\\&+\left(-\frac{\alpha\beta kl}{2}-\frac{\alpha^2l^2+\beta^2k^2}{4}\right)\sin(X+U)\sin(Y-V)\\&+\left(-\frac{\alpha\beta kl}{2}-\frac{\alpha^2l^2+\beta^2k^2}{4}\right)\sin(X-U)\sin(Y+V)\\&+\left(\frac{\alpha\beta kl}{2}-\frac{\alpha^2l^2+\beta^2k^2}{4}\right)\sin(X-U)\sin(Y-V).\end{aligned}}\]

直接求导还可得到完全等价的短式：
\[\mathcal B(\Phi,\Psi)=2\alpha\beta kl\cos X\cos Y\sin U\sin V+\alpha^2l^2\sin X\sin Y(1-\cos U)\cos V+\beta^2k^2\sin X\sin Y\cos U(1-\cos V).\]

## 四、特解无需未知系数

对任意谐波，\(\nabla^4[\cos(px)\cos(qy)]=(p^2+q^2)^2\cos(px)\cos(qy)\)；\(\sin(px+p_0)\sin(qy+q_0)\) 同理。

整体平方特解，系数 \(E_s C^2\) 抽出：
\[\boxed{F_{\Phi\Phi}^{p}=\frac{\beta^2}{32\alpha^2}\cos2X+\frac{\alpha^2}{32\beta^2}\cos2Y=\frac18\cos(2\pi x/10000)+\frac1{128}\cos(2\pi y/5000).}\]

局部平方特解，系数 \(E_s A_s^2\) 抽出：
\[\boxed{\begin{aligned}F_{\Psi\Psi}^{p}=k^2l^2\big[&-\frac{\cos2U}{2(2k)^4}-\frac{\cos2V}{2(2l)^4}-\frac{\cos U\cos V}{(k^2+l^2)^2}+\frac{\cos U}{2k^4}+\frac{\cos V}{2l^4}\\&+\frac{\cos2U\cos V}{2(4k^2+l^2)^2}+\frac{\cos U\cos2V}{2(k^2+4l^2)^2}\big].\end{aligned}}\]

交叉特解：从本文件 3.3 八个已列明的源谐波，逐项除以其波数模长四次方，系数 \(E_s C A_s\) 抽出。例如：
\[\frac{\alpha^2l^2}{2}\frac{\sin X\sin(Y+V)}{[\alpha^2+(\beta+l)^2]^2},\qquad \frac{\beta^2k^2}{2}\frac{\sin(X-U)\sin Y}{[(\alpha-k)^2+\beta^2]^2}.\]
另6项完全按相同分母规则计算，程序文件 `UCFT_R17_Airy_seven_source_audit.py` 中的 `cross_P_part_normalized` 已全部明确实现。

各层源特解由前述 1+3+3 个已知响应直接组合：
\[F_c^p=E_cC^2F_{\Phi\Phi}^p,\]
\[F_+^p=E_s[C^2F_{\Phi\Phi}^p+CA_+F_{\Phi\Psi_+}^p+A_+^2F_{\Psi_+\Psi_+}^p],\]
\[F_-^p=E_s[C^2F_{\Phi\Phi}^p+CA_-F_{\Phi\Psi_-}^p+A_-^2F_{\Psi_-\Psi_-}^p].\]

**重要**：\(F_s=F_s^p+F_s^h+F_s^{\mathrm{axial}}\)；\(\nabla^4F_s^h=0\)。各自由边、端部和真实肋线的膜内边界/相容条件尚未对 \(F_s^h\) 闭合，不得把内部特解当作最终应力场。不能由此声称已实际重算全路径或得出修正后峰值。

## 五、把 Airy 放进三条虚功方程

对于每层 \(s\)，其面内虚功对试函数 \(\varphi\) 的贡献精确为
\[\boxed{\delta W_{m,s}[\varphi]=t_s\iint_{\Omega_s}\left[F_{s,yy}w_{s,x}\varphi_x+F_{s,xx}w_{s,y}\varphi_y-F_{s,xy}(w_{s,y}\varphi_x+w_{s,x}\varphi_y)\right]dxdy.}\]
因此
\[R_C^{m}=\delta W_{m,c}[\Phi]+\delta W_{m,+}[\Phi]+\delta W_{m,-}[\Phi],\]
\[R_{A_+}^{m}=\delta W_{m,+}[\Psi_+],\qquad R_{A_-}^{m}=\delta W_{m,-}[\Psi_-].\]
再分别加原 R16 已显式核对的弯曲虚功、钢肋弯曲及轴压几何项，即是三条更新后的平衡方程；不需266个新外部未知量。由于真正 F 还缺边界/齐次部分，目前尚不能给出这些膜虚功的正确最终系数。

## 六、核验结果

用导数原式与 7 项/8 项三角等价式进行确定性点位代数校验；并以波数特征恒等式确认每项特解满足局部非齐次方程。自乘源最大绝对差 <2e-25，混合源最大绝对差 <2e-24，均在浮点舍入范围内。**点位只用于恒等式审计，不用于面积积分、积分权重或 FEM 拟合。**

**主线决定**：3元面外形函数不变；Airy 分3层、7个已知非线性源通道组织；首先采用这些明确的17谐波开放子板特解，边界齐次响应另作可审计线性消元，再回算三条非线性虚功方程。严格不把七类源理解为七个额外未知量，更不把266个乘积项直接作为求解维数。

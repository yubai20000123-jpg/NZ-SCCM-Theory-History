# 近期蓝色原弦线与 Thai 仅膜力软化：原理、项式、可加荷载与虚功分项

来源：当前实际程序 `/mnt/data/thai_membrane_only_trial_20261023/base_thai_algebraic_trial.py` 与 `/mnt/data/thai_membrane_only_trial_20261023/factorial_thai_AD_explicit.py`；Thai, Uy, Khan, JCSR 111 (2015), pp.57–69, PDF《屈曲应力(3)》第4–5页式(13)–(23)。

**重要版本区别**：本报告“原弦线”指近期蓝色 `chord` 冻结 Mises 弹性预测分区、显式平衡版本；不是早期棕色含 Airy 塑性源和 D 几何矩补偿、采用一元数值求根的版本。

## 1. 几何与截面应力

\(w=(A_0+A)(1-\cos X)(1-\cos Y)\)，\(A_0=t/60\)，\(h=2\pi/b\)，\(w_{max}=4A\)。\(\eta=h^2(2A_0A+A^2)\)，\(k=h^2tA\)。七组固定的三向膜应变及曲率向量分别为 \(\mathbf a_j,\mathbf b_j\)，面积权重 \(\omega_j\)。厚度坐标 \(\xi=z/t\)。

\[\boldsymbol\varepsilon_j(\xi)=-\varepsilon\mathbf e_x+\eta\mathbf a_j+\xi k\mathbf b_j,\quad \boldsymbol\sigma_j^0=\mathbf s_{0j}+\xi\mathbf s_{1j},\quad\mathbf s_{0j}=\mathbf C(-\varepsilon\mathbf e_x+\eta\mathbf a_j),\quad \mathbf s_{1j}=k\mathbf C\mathbf b_j.\]

严格区分：A,D 是同一三向应力通过膜力和弯矩对面外振幅的两条虚功路径，不是两份独立材料，也不是两个拟合刚度折减 \(\rho_A,\rho_D\)。

## 2. Mises 统计认证（弹性预测时冻结）

\[\varepsilon_0(A)=\frac{S_{aa}\eta\eta_A+(S_{bb}/12)kk_A}{S_{xa}\eta_A}.\]

弹性试算与各组预计算一、二阶偏差生成 \(q_{RMS,j}^2(\xi)=\alpha_j\xi^2+\beta_j\xi+\gamma_j\)，求 \(q_{RMS,j}=f_y\) 的二次根给出弹性区 \([l_j,u_j]\)。若全厚超限则在二次式极小值位置拆成两段塑性弦线。

原 `chord` 的应力端点为 \(\boldsymbol\sigma_{j,i}^p=(\mathbf s_{0j}+\xi_i\mathbf s_{1j})\min(1,f_y/q_{RMS,j}(\xi_i))\)。每个塑性区间 \([a,b]\)，两端直线连接，使用：

\[\mathbf n^p_{ab}=\frac{b-a}{2}(\boldsymbol\sigma_a^p+\boldsymbol\sigma_b^p),\quad \mathbf m^p_{ab}=\frac{b-a}{6}[(2a+b)\boldsymbol\sigma_a^p+(a+2b)\boldsymbol\sigma_b^p].\]

这里 \(\mathbf n=\mathbf N/t\)，\(\mathbf m=\mathbf M/t^2\)。弹性区使用
\[I_0=u-l,\quad I_1=(u^2-l^2)/2,\quad I_2=(u^3-l^3)/3,\quad \mathbf n^e=\mathbf s_0I_0+\mathbf s_1I_1,\quad\mathbf m^e=\mathbf s_0I_1+\mathbf s_1I_2.\]

## 3. 四个虚功项与最终轴向压应力

\[R_A^e=\eta_A\sum\omega_j\mathbf a_j^T\mathbf n_j^e,\quad R_A^p=\eta_A\sum\omega_j\mathbf a_j^T\mathbf n_j^p,\]
\[R_D^e=k_A\sum\omega_j\mathbf b_j^T\mathbf m_j^e,\quad R_D^p=k_A\sum\omega_j\mathbf b_j^T\mathbf m_j^p.\]

\[R_A^e+R_A^p+R_D^e+R_D^p=0.\]

弹性核心随 \(\varepsilon\) 线性变化，塑性分区及其端点反力固定在 \(\varepsilon_0\)。整体平衡 \(R_0+L(\varepsilon-\varepsilon_0)=0\)，\(\varepsilon=\varepsilon_0-R_0/L\)。最高方程为七个彼此独立的一元二次厚度判据，最后一个一元一次整体平衡；没有非线性求根。

轴向载荷分项严格可加：
\[\bar\sigma_x=\bar\sigma_x^e+\bar\sigma_x^p,\quad \bar\sigma_x^e=-\sum\omega_j n^e_{xj},\quad\bar\sigma_x^p=-\sum\omega_j n^p_{xj}.\]

**四项虚功不是四份可以直接相加的轴向荷载**。在同一平衡态四项和为零；想观察“缺少某项会怎样”，必须重新求平衡，本包另给出 `zero / plastic_N_only / plastic_M_only / chord` 的受控消融曲线。

## 4. Thai 来源及程序具体改动

Thai, Uy, Khan (2015) 的原模型是针对局部屈曲钢板有效宽度、有效平均轴向应力的**结构级单轴等效本构**，由能量等效 \(b_e/b=f/f_y=(U_1-U_2)/U_1\) 给出不同厚宽比和屈曲阶段的应力软化（原文式13–23）；原文并无按七组 RMS-Mises 塑化层单独缩放膜力的多轴局部材料定律。

近期试算的 `thai_N` 用原文式23启发的无量纲函数重新定义为局部超限量：
\[s_j=(q_{RMS,j}/f_y-1)_+,\quad r=\min(1,\sqrt{\sigma_{cr}/f_y}),\quad c=(1+r-r^2)/2,\quad\chi_j=\frac{s_j+c}{2s_j+c}.\]

然后，仅为**塑性膜力**的端点采取 \(\boldsymbol\sigma_{N,i}^{p,Thai}=\chi_j(\xi_i)\boldsymbol\sigma_{i}^{p,chord}\)，按一次端点弦线积分 \(\mathbf n_j^{p,Thai}\)。塑性弯矩仍采用未经 Thai 软化的原始 \(\mathbf m_j^{p,chord}\)。弹性区的 \(\mathbf n_j^e,\mathbf m_j^e\) 计算式不变，重新满足四项虚功平衡。

**物理限制**：对 \(\mathbf n_j^p\) 和 \(\mathbf m_j^p\) 分别采用不同应力代理，不再有一个可以同时积分出它们的唯一局部厚度应力场；所以该步骤属于结构级传力修正试算，不是统一 J2 弹塑性本构，也未证明整条路径的能量共轭。

## 5. 六幅图

1. `01_原弦线_弹性轴压_塑性轴压_六件.png`：蓝色总轴压=绿色弹性区轴压+橙色塑性区轴压，黑色 FEM AR2。
2. `02_原弦线_四项A_D虚功_六件.png`：四项真正进入平衡的广义虚功。
3. `03_Thai只软化膜力_弹性塑性总轴压_六件.png`：Thai 之后的总轴压、弹性区轴压、塑性区轴压，同原弦线比较。
4. `04_Thai_直接塑性膜轴压与再平衡的弹性轴压变化.png`：\(\Delta P=\Delta P_p+\Delta P_e\)，辨析直接与再平衡间接影响。
5. `05_塑性膜力_塑性弯矩_分别启用的平衡荷载曲线.png`：四个各自重新平衡的消融曲线（**不能加总**）。
6. `06_Thai仅软化塑性N_A_对A_D四项虚功的影响.png`：同挠度比较 \(\Delta R_A^e,\Delta R_A^p,\Delta R_D^e,\Delta R_D^p\)。\(\Delta R_D^p=0\)；但重新求解 \(\varepsilon\) 改变 \(R_D^e\)，因此整体 D 通道并非全无变化。

完整逐点 CSV 含七组的弹塑轴压以及 A/D 弹塑虚功的 x,y,xy 分量。对原文件复算误差：P 最大 \(1.42\times10^{-13}\) MPa、A/D 虚功最大 \(1.53\times10^{-16}\) MPa/mm；所有新曲线的平衡残差最大 \(5.55\times10^{-17}\) MPa/mm。

## 6. 忽略项

不含真实历史 J2 塑性流动、塑性累积初始应变和卸载重加载、应变硬化、实测焊接残余应力、塑性后的额外面内 Ritz 平衡及模态变化；七组 RMS 分区是预计算统计代理；最新显式模型没有早期棕色版的 Airy 塑性相容源或 D 几何补偿；Mises 分区参考冻结导致更新后实际屈服区域可能不一致；原弦线应力径向限幅本身一般不满足互易功共轭条件。Thai 改动不能据原文认定为已校准的多轴塑性本构。

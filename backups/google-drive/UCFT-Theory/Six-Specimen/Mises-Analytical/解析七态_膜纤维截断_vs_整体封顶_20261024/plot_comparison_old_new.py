from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
D=Path(__file__).parent
F=pd.read_csv(D/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
base=pd.read_csv(D/'原四种容量_基线全过程.csv')
old=pd.read_csv(D/'旧七组紫线_六件全过程.csv')
root=pd.read_csv(D/'六件_Mises塑性膜全退出_严格一维根_仅诊断.csv')
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if Path(font).exists():font_manager.fontManager.addfont(font);plt.rcParams['font.family']=font_manager.FontProperties(fname=font).get_name()
plt.rcParams['axes.unicode_minus']=False
fig,axs=plt.subplots(2,3,figsize=(16,9.6),layout='constrained')
for bt,ax in zip([60,80,90,100,125,150],axs.flat):
 for ar,c,ls in [(1,'#858585','-'),(2,'#278ec9','--'),(3,'#3d9b7d','-.')]:
  z=F[(F.bt==bt)&(F.ar==ar)].sort_values('w_over_t');ax.plot(z.w_over_t,z.sigma_MPa,c=c,ls=ls,lw=1.35,label=f'FEM AR={ar}')
 z=base[(base.bt==bt)&(base['mode']=='none')].sort_values('u');ax.plot(z.u,np.where(z.accepted,z.P,np.nan),color='#c88e30',ls='--',lw=1.85,label='解析七态原基线（无膜切断）')
 z=old[old.bt==bt].sort_values('u');ax.plot(z.u,np.where(z.valid_quad,z.P_quad,np.nan),color='#222222',ls=':',lw=1.7,label='旧七组紫线三状态')
 z=root[(root.bt==bt)&(root['mode']=='purple')].sort_values('u');ax.plot(z.u,z.P,color='#9860ba',lw=1.85,label='解析七态紫色比例容量（一维根）')
 z=root[(root.bt==bt)&(root['mode']=='plastic_full_positive')].sort_values('u');ax.plot(z.u,z.P,color='#db4d3f',lw=2.15,label='塑性区膜功全退出（一维诊断根）')
 ax.set(title=f'b/t={bt}',xlabel=r'$w_{max}/t$',ylabel='平均压应力 / MPa',xlim=(0,min(5.2,F[F.bt==bt].w_over_t.max()+.1)),ylim=(0,295));ax.grid(alpha=.2)
h,lab=axs.flat[0].get_legend_handles_labels()
fig.legend(h,lab,ncol=3,loc='outside lower center',fontsize=10,frameon=False)
fig.savefig(D/'六件_原解析橙线_旧紫线_塑性膜功退出_与FEM统一对比.png',dpi=175,bbox_inches='tight');plt.close(fig)

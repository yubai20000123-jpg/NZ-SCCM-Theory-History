"""Numerical scalar equilibrium roots: DIAGNOSTIC ONLY, not a three-state algebraic solution.
Search positive axial strains 0..0.035 and reject other branches. No FEM fitting.
"""
from pathlib import Path
import numpy as np,pandas as pd,math
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import analytic_seven_state as m
D=Path(__file__).parent
F=pd.read_csv(D/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
BT=[60,80,90,100,125,150];MODES=['purple','plastic_full_cut','plastic_full_positive']
rows=[];anchors=[]
for bt in BT:
 fb=F[F.bt==bt]; anchors_u=np.unique(fb[fb.point_kind=='source_anchor'].w_over_t.to_numpy())
 U=np.unique(np.r_[np.linspace(.002,float(fb.w_over_t.max())+.04,98),anchors_u])
 dd={}
 for mode in MODES:
  m.CAP_MODE=mode;pred={}
  for u in U:
   # Read the exact nonlinear residual, not frozen-partition tangent
   lo=0.;hi=.035
   try:
    r0=m.material(bt,float(u),lo)['R'];r1=m.material(bt,float(u),hi)['R']
    if r0*r1>0:continue
    ep=brentq(lambda e:m.material(bt,float(u),e)['R'],lo,hi,xtol=2e-13)
    x=m.material(bt,float(u),ep);x.update(bt=bt,u=u,mode=mode,root_eps=ep,accepted=x['P']>=0)
    rows.append(x);pred[round(float(u),12)]=x
   except (ValueError,OverflowError):continue
  dd[mode]=pred
  ok=list(pred.values());print('ROOTS',bt,mode,len(ok),'/',len(U),'at last',(ok[-1]['u'],ok[-1]['P']) if ok else None,flush=True)
 for z in fb.itertuples(index=False):
  if z.point_kind!='source_anchor':continue
  zdata={'bt':bt,'AR':z.ar,'u':z.w_over_t,'FEM':z.sigma_MPa}
  for mode in MODES:
   p=dd[mode].get(round(float(z.w_over_t),12))
   zdata['P_'+mode]=p['P'] if p and p['accepted'] else np.nan
  anchors.append(zdata)
X=pd.DataFrame(rows);G=pd.DataFrame(anchors)
X.to_csv(D/'六件_Mises塑性膜全退出_严格一维根_仅诊断.csv',index=False,encoding='utf-8-sig')
G.to_csv(D/'18FEM_一维参考根_相同锚点.csv',index=False,encoding='utf-8-sig')
com=G[['P_'+x for x in MODES]].notna().all(axis=1)
stat=[]
for bt in BT+['TOTAL']:
 S=G if bt=='TOTAL' else G[G.bt==bt];idx=S[['P_'+x for x in MODES]].notna().all(axis=1)
 for mode in MODES:
  T=S[idx]
  stat.append({'bt':bt,'mode':mode,'n_common':len(T),'rmse_common_MPa':math.sqrt(np.mean((T['P_'+mode]-T.FEM)**2)) if len(T) else np.nan})
R=pd.DataFrame(stat);R.to_csv(D/'六件_Mises塑性膜强切断_一维参考根_共点RMSE.csv',index=False,encoding='utf-8-sig')
print(R.to_string(index=False),flush=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if Path(font).exists():font_manager.fontManager.addfont(font);plt.rcParams['font.family']=font_manager.FontProperties(fname=font).get_name()
plt.rcParams['axes.unicode_minus']=False
fig,axs=plt.subplots(2,3,figsize=(15.3,9.5),layout='constrained')
for bt,ax in zip(BT,axs.flat):
 for ar,col,ls in [(1,'#797979','-'),(2,'#348fc6','--'),(3,'#299e74','-.')]:
  v=F[(F.bt==bt)&(F.ar==ar)].sort_values('w_over_t');ax.plot(v.w_over_t,v.sigma_MPa,color=col,ls=ls,lw=1.35,label=f'FEM AR={ar}')
 for mode,col,label in [('purple','#9062b2','紫色比例容量 · 一维根'),('plastic_full_cut','#d35247','塑性区有符号膜功全退出 · 一维根'),('plastic_full_positive','#128f8b','塑性区正向膜功全退出 · 一维根')]:
  v=X[(X.bt==bt)&(X['mode']==mode)].sort_values('u');ax.plot(v.u,v.P,lw=1.9,color=col,ls='--' if mode=='plastic_full_cut' else '-',label=label)
 ax.set(title=f'b/t={bt}',xlim=(0,min(5.2,F[F.bt==bt].w_over_t.max()+.12)),ylim=(0,290),xlabel=r'$w_{max}/t$',ylabel='平均压应力 / MPa');ax.grid(alpha=.17)
h,lab=axs.flat[0].get_legend_handles_labels();fig.legend(h,lab,ncol=3,loc='outside lower center',fontsize=9,frameon=False)
fig.savefig(D/'六件_真正平衡根诊断_塑性膜功全退出_非正式代数解.png',dpi=162,bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(10.4,6.2),layout='constrained')
for ar,col,ls in [(1,'#797979','-'),(2,'#348fc6','--'),(3,'#299e74','-.')]:
 v=F[(F.bt==150)&(F.ar==ar)].sort_values('w_over_t');ax.plot(v.w_over_t,v.sigma_MPa,color=col,ls=ls,lw=1.4,label=f'FEM AR={ar}')
for mode,col,label in [('purple','#9062b2','紫色比例容量 · 一维根'),('plastic_full_cut','#d35247','塑性区有符号膜功全退出 · 一维根'),('plastic_full_positive','#128f8b','塑性区正向膜功全退出 · 一维根')]:
 v=X[(X.bt==150)&(X['mode']==mode)].sort_values('u');ax.plot(v.u,v.P,lw=2,color=col,ls='--' if mode=='plastic_full_cut' else '-',label=label)
ax.set(title='b/t=150：完整平衡诊断根（需要数值求根，不是三状态正式预测）',xlim=(0,5.15),ylim=(0,225),xlabel=r'$w_{max}/t$',ylabel='平均压应力 / MPa');ax.legend(fontsize=9);ax.grid(alpha=.2)
fig.savefig(D/'150_真实根_塑性区膜功全退出_与FEM.png',dpi=170);plt.close(fig)

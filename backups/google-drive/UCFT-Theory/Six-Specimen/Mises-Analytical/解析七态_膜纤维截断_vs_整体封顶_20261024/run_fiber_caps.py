"""Unified actual recalculation of post-Mises direct fiber cap/plastic transfer cutting.
No FEM tuning, no online spatial integration; fixed 3-state algebraic residual fit.
Clinical/physical caveat: seven mathematical states are not actual physical fibers.
"""
from pathlib import Path
import csv,math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import analytic_seven_state as m
D=Path(__file__).resolve().parent
F=pd.read_csv(D/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
OLD=pd.read_csv(D/'旧七组紫线_六件全过程.csv')
BT=[60,80,90,100,125,150]
MODES=['purple','hard_positive','fiber_two_sided','fiber_positive','plastic_only_cut','plastic_positive_cut']
ALL=[]; ANCH=[]
for bt in BT:
 ff=F[F.bt==bt]
 anchors=ff[ff.point_kind=='source_anchor'].w_over_t.unique()
 xxmax=float(ff.w_over_t.max())
 us=np.unique(np.r_[0.002,np.linspace(.002,xxmax+.04,115),anchors])
 state={}
 for mode in MODES:
  m.CAP_MODE=mode
  path={}
  for u in us:
   z=m.three_state(bt,float(u))
   if z is None:continue
   accepted=bool(z['valid'] and abs(z['R_true'])<=.002 and z['P']>=0)
   out={k:(v.item() if isinstance(v,np.generic) else v) for k,v in z.items()}
   out.update(mode=mode,accepted=accepted)
   ALL.append(out);path[round(float(u),12)]=out
  state[mode]=path
  valid=[v for v in path.values() if v['accepted']]
  peak=max(valid,key=lambda x:x['P']) if valid else None
  print('COMPUTED',bt,mode,len(valid),'/',len(us),'peak', None if peak is None else (round(peak['u'],3),round(peak['P'],3)),flush=True)
 for z in ff.itertuples(index=False):
  if z.point_kind!='source_anchor':continue
  row={'bt':bt,'AR':int(z.ar),'u':float(z.w_over_t),'FEM':float(z.sigma_MPa)}
  for mode in MODES:
   pred=state[mode].get(round(float(z.w_over_t),12))
   row['P_'+mode]=pred['P'] if pred and pred['accepted'] else np.nan
   row['R_'+mode]=pred['R_true'] if pred else np.nan
  ANCH.append(row)
A=pd.DataFrame(ALL);B=pd.DataFrame(ANCH)
A.to_csv(D/'六件_三状态_膜纤维与硬上限_全过程.csv',index=False,encoding='utf-8-sig')
B.to_csv(D/'18条FEM_新旧膜封顶_同原始锚点.csv',index=False,encoding='utf-8-sig')
rows=[]
for bt in BT+['TOTAL']:
 for ar in [1,2,3,'ALL']:
  bb=B if bt=='TOTAL' else B[B.bt==bt]
  bb=bb if ar=='ALL' else bb[bb.AR==ar]
  common=bb[[f'P_{x}' for x in MODES]].notna().all(axis=1)
  for mode in MODES:
   x=bb[common]
   rows.append({'bt':bt,'AR':ar,'mode':mode,'n_common':len(x),'rmse_common_MPa':np.sqrt(np.mean((x[f'P_{mode}']-x.FEM)**2)) if len(x) else np.nan, 'n_available':bb[f'P_{mode}'].notna().sum()})
R=pd.DataFrame(rows);R.to_csv(D/'六件18条FEM_共同有效锚点RMSE.csv',index=False,encoding='utf-8-sig')
print('ALL MODES COMMON',B[[f'P_{x}' for x in MODES]].notna().all(axis=1).sum(),flush=True)
print(R[(R.bt=='TOTAL')&(R.AR=='ALL')][['mode','n_common','rmse_common_MPa','n_available']].to_string(index=False),flush=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if Path(font).exists():font_manager.fontManager.addfont(font);plt.rcParams['font.family']=font_manager.FontProperties(fname=font).get_name()
plt.rcParams['axes.unicode_minus']=False
cols={'purple':'#8756b1','hard_positive':'#d98c20','fiber_two_sided':'#b86f16','fiber_positive':'#dd3e2f','plastic_only_cut':'#268c94','plastic_positive_cut':'#138667'}
names={'purple':'七态·紫色比例折减','hard_positive':'七态·整组硬封顶','fiber_two_sided':'七态·厚度双向封顶','fiber_positive':'七态·厚度正向封顶','plastic_only_cut':'七态·仅塑性膜分项折减','plastic_positive_cut':'七态·塑性正向膜分项折减'}
fig,axs=plt.subplots(2,3,figsize=(16,10),layout='constrained')
for bt,ax in zip(BT,axs.flat):
 for ar,co,ls in [(1,'#808080','-'),(2,'#288ac2','--'),(3,'#35997d','-.')]:
  xx=F[(F.bt==bt)&(F.ar==ar)].sort_values('w_over_t');ax.plot(xx.w_over_t,xx.sigma_MPa,lw=1.3,ls=ls,color=co,alpha=.85,label=f'FEM AR={ar}')
 for mode in MODES:
  z=A[(A.bt==bt)&(A['mode']==mode)].sort_values('u')
  ax.plot(z.u,np.where(z.accepted,z.P,np.nan),lw=1.9 if mode in ('purple','fiber_positive','plastic_positive_cut') else 1.35,ls='--' if mode in ('hard_positive','fiber_two_sided','plastic_only_cut') else '-',color=cols[mode],label=names[mode])
 old=OLD[OLD.bt==bt].sort_values('u');ax.plot(old.u,np.where(old.valid_quad,old.P_quad,np.nan),lw=1.5,ls=':',color='#262626',label='旧七组紫线')
 ax.set(xlim=(0,min(5.25,float(F[F.bt==bt].w_over_t.max())+.15)),ylim=(0,305),title=f'b/t={bt}',xlabel=r'$w_{max}/t$',ylabel='平均轴向应力 / MPa');ax.grid(alpha=.18)
handles,labels=axs.flat[0].get_legend_handles_labels();fig.legend(handles,labels,ncol=4,loc='outside lower center',fontsize=9,frameon=False)
fig.savefig(D/'六组_解析七态_厚度膜纤维封顶_塑性分项削减_FEM.png',dpi=175,bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(11,6.6),layout='constrained');bt=150
for ar,co,ls in [(1,'#808080','-'),(2,'#288ac2','--'),(3,'#35997d','-.')]:
 xx=F[(F.bt==bt)&(F.ar==ar)].sort_values('w_over_t');ax.plot(xx.w_over_t,xx.sigma_MPa,lw=1.6,ls=ls,color=co,label=f'FEM AR={ar}')
for mode in MODES:
 z=A[(A.bt==bt)&(A['mode']==mode)].sort_values('u')
 ax.plot(z.u,np.where(z.accepted,z.P,np.nan),lw=2.05 if mode in ('purple','fiber_positive','plastic_positive_cut') else 1.5,ls='--' if mode in ('hard_positive','fiber_two_sided','plastic_only_cut') else '-',color=cols[mode],label=names[mode])
old=OLD[OLD.bt==bt].sort_values('u');ax.plot(old.u,np.where(old.valid_quad,old.P_quad,np.nan),lw=1.8,ls=':',color='#262626',label='旧七组紫线')
ax.set(xlim=(0,5.2),ylim=(0,245),title='b/t=150：Mises弦线后直接膜上限与厚度纤维容量消融',xlabel=r'$w_{max}/t$',ylabel='平均轴压 / MPa');ax.legend(fontsize=9,ncol=2);ax.grid(alpha=.2)
fig.savefig(D/'150_膜纤维封顶与塑性传力切断_放大.png',dpi=175);plt.close(fig)
# One mechanically transparent group ledger at key states
out=[]
for u in [2.2,2.6,3.2,4.0,4.69]:
 for mode in MODES:
  m.CAP_MODE=mode;z=m.three_state(150,u)
  if z:
   out.append({'bt':150,'u':u,'mode':mode,'P':z['P'],'true_R':z['R_true'],'eps':z['eps'],'mem':z['mem'],'bend':z['bend'],'mem_removed':z['Q_removed'],'plastic_Q_sum':z['plastic_Q_sum'],'cap_R':z['cap'],'Qcrit_total':z['Qcrit_sum'],'g_active':z['g_active']})
pd.DataFrame(out).to_csv(D/'150关键五挠度_膜弦线与容量平衡分项.csv',index=False,encoding='utf-8-sig')
print('FINISHED')

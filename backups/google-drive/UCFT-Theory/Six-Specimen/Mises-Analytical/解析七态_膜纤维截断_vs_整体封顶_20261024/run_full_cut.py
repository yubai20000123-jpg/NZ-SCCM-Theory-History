"""Two zero-fit idealized membrane-work extinctions in Mises plastic chord region.
Signed and positive projection, after constructing the same N,M Mises chord.
They are NOT steel-fracture constitutive laws. No spatial quadrature or Newton.
"""
from pathlib import Path
import numpy as np,pandas as pd,math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import analytic_seven_state as m
D=Path(__file__).parent
F=pd.read_csv(D/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
prev=pd.read_csv(D/'18条FEM_新旧膜封顶_同原始锚点.csv')
oldstate=pd.read_csv(D/'六件_三状态_膜纤维与硬上限_全过程.csv')
BT=[60,80,90,100,125,150];MODES=['plastic_full_cut','plastic_full_positive'];ALL=[];ROWS=[]
for bt in BT:
 ff=F[F.bt==bt]; anchor=np.unique(ff[ff.point_kind=='source_anchor'].w_over_t.to_numpy())
 xmax=ff.w_over_t.max();U=np.unique(np.r_[np.linspace(.002,xmax+.04,112),anchor])
 bymode={}
 for mode in MODES:
  m.CAP_MODE=mode;dd={}
  for u in U:
   out=m.three_state(bt,float(u))
   if out is None:continue
   valid=bool(out['valid'] and abs(out['R_true'])<=.002 and out['P']>=0)
   out={k:(v.item() if isinstance(v,np.generic) else v) for k,v in out.items()};out.update(mode=mode,accepted=valid)
   ALL.append(out);dd[round(float(u),12)]=out
  bymode[mode]=dd
  print('DONE',bt,mode,'valid',sum(t['accepted'] for t in dd.values()),'/',len(dd),flush=True)
 for z in ff.itertuples(index=False):
  if z.point_kind!='source_anchor':continue
  row={'bt':bt,'AR':z.ar,'u':z.w_over_t,'FEM':z.sigma_MPa}
  for mode in MODES:
   out=bymode[mode].get(round(float(z.w_over_t),12))
   row['P_'+mode]=out['P'] if out and out['accepted'] else np.nan
   row['R_'+mode]=out['R_true'] if out else np.nan
  ROWS.append(row)
X=pd.DataFrame(ALL);V=pd.DataFrame(ROWS)
X.to_csv(D/'六件_塑性区全部独立膜传力退出_全过程.csv',index=False,encoding='utf-8-sig')
V.to_csv(D/'18条FEM_塑性区膜传力全部退出_锚点.csv',index=False,encoding='utf-8-sig')
Z=prev.merge(V.drop(columns=['FEM']),on=['bt','AR','u'],validate='one_to_one')
com=['P_purple','P_hard_positive','P_fiber_positive','P_plastic_positive_cut','P_plastic_full_cut','P_plastic_full_positive']
rows=[]
for bt in BT+['TOTAL']:
 zz=Z if bt=='TOTAL' else Z[Z.bt==bt]
 common=zz[com].notna().all(axis=1)
 for col in com:
  both=zz[common];own=zz[zz[col].notna()]
  rows.append({'bt':bt,'mode':col,'n_common':len(both),'RMSE_same_anchor':np.sqrt(np.mean((both[col]-both.FEM)**2)) if len(both) else np.nan,'n_valid':len(own),'RMSE_own':np.sqrt(np.mean((own[col]-own.FEM)**2)) if len(own) else np.nan})
R=pd.DataFrame(rows)
R.to_csv(D/'六宽厚比_塑性膜全退出_与其余方案_共同锚点RMSE.csv',index=False,encoding='utf-8-sig')
Z.to_csv(D/'18条FEM_六方案统一共点.csv',index=False,encoding='utf-8-sig')
print(R.to_string(index=False),flush=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if Path(font).exists():font_manager.fontManager.addfont(font);plt.rcParams['font.family']=font_manager.FontProperties(fname=font).get_name()
plt.rcParams['axes.unicode_minus']=False
fig,axs=plt.subplots(2,3,figsize=(15,9.2),layout='constrained')
for bt,ax in zip(BT,axs.flat):
 for ar,c,l in [(1,'#777777','-'),(2,'#358ab8','--'),(3,'#429c7b','-.')]:
  a=F[(F.bt==bt)&(F.ar==ar)].sort_values('w_over_t');ax.plot(a.w_over_t,a.sigma_MPa,color=c,lw=1.3,ls=l,label=f'FEM AR={ar}')
 for mode,c,ls,label in [('purple','#9463be','-','原解析七态紫色'),('fiber_positive','#db7720','-','厚度膜纤维封顶')]:
  a=oldstate[(oldstate.bt==bt)&(oldstate['mode']==mode)].sort_values('u');ax.plot(a.u,np.where(a.accepted,a.P,np.nan),c=c,lw=1.7,ls=ls,label=label)
 for mode,c,ls,label in [('plastic_full_cut','#be3d3d','--','塑性区膜功全退出·有符号'),('plastic_full_positive','#159184','-','塑性区正向膜功全退出')]:
  a=X[(X.bt==bt)&(X['mode']==mode)].sort_values('u');ax.plot(a.u,np.where(a.accepted,a.P,np.nan),color=c,lw=2,ls=ls,label=label)
 ax.set(title=f'b/t={bt}',xlabel=r'$w_{max}/t$',ylabel='平均压应力 / MPa',xlim=(0,min(5.2,F[F.bt==bt].w_over_t.max()+.12)),ylim=(0,310));ax.grid(alpha=.2)
h,lab=axs.flat[0].get_legend_handles_labels();fig.legend(h,lab,ncol=3,loc='outside lower center',fontsize=10,frameon=False)
fig.savefig(D/'六件_塑性区膜传力切断_仅绘有效平衡_对照.png',dpi=155,bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(10.7,6.3),layout='constrained')
for ar,c,ls in [(1,'#777777','-'),(2,'#358ab8','--'),(3,'#429c7b','-.')]:
 a=F[(F.bt==150)&(F.ar==ar)].sort_values('w_over_t');ax.plot(a.w_over_t,a.sigma_MPa,color=c,lw=1.6,ls=ls,label=f'FEM AR={ar}')
for mode,c,lab in [('purple','#9463be','紫色比例限幅'),('fiber_positive','#db7720','厚度纤维硬封顶')]:
 a=oldstate[(oldstate.bt==150)&(oldstate['mode']==mode)].sort_values('u');ax.plot(a.u,np.where(a.accepted,a.P,np.nan),lw=2,color=c,label=lab)
for mode,c,ls,lab in [('plastic_full_cut','#be3d3d','--','塑性区膜功全退出·有符号'),('plastic_full_positive','#159184','-','塑性区正向膜功全退出')]:
 a=X[(X.bt==150)&(X['mode']==mode)].sort_values('u');ax.plot(a.u,np.where(a.accepted,a.P,np.nan),lw=2.1,color=c,ls=ls,label=lab)
ax.set(title='b/t=150：强切断只保留满足原平衡残差阈值的点',xlabel=r'$w_{max}/t$',ylabel='平均压应力 / MPa',xlim=(0,5.1),ylim=(0,245));ax.legend(ncol=2,fontsize=9);ax.grid(alpha=.2)
fig.savefig(D/'150_塑性膜纤维全部退出_实际平衡筛选.png',dpi=180);plt.close(fig)

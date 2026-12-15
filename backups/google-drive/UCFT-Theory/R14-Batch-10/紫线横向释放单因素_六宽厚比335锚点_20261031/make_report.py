from pathlib import Path
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
D=Path(__file__).resolve().parent
src=pd.read_csv(D/'all_335_anchor_comparison.csv')
z=src[src.u>0]
summary=[]
for r,grp in z.groupby('bt'):
    ro=np.sqrt(np.mean((grp.original_P-grp.FEM)**2))
    rf=np.sqrt(np.mean((grp.free_P-grp.FEM)**2))
    io=np.mean(abs(grp.original_P-grp.FEM))
    iff=np.mean(abs(grp.free_P-grp.FEM))
    nb=(abs(grp.free_P-grp.FEM)<abs(grp.original_P-grp.FEM)).sum()
    summary.append(dict(bt=int(r),n=len(grp),original_RMSE=ro,free_RMSE=rf,original_MAE=io,free_MAE=iff,improved=nb,worsened=len(grp)-nb,original_Nperp_mean=grp.original_Nperp.mean()))
    fig,ax=plt.subplots(figsize=(7.8,5))
    for ar,d in grp.groupby('AR'):
        d=d.sort_values('u')
        ax.plot(d.u,d.FEM,marker='.',ms=3,lw=1.1,label=f'FEM AR={ar}')
    a=grp[['u','original_P','free_P']].drop_duplicates().sort_values('u')
    ax.plot(a.u,a.original_P,'--',lw=2.1,label='Original purple')
    ax.plot(a.u,a.free_P,'-.',lw=2.1,label='Transverse mean N=0')
    ax.set(title=f'b/t = {int(r)} | equal-deflection comparison',xlabel='Incremental max deflection / thickness (u)',ylabel='Mean compressive stress (MPa)')
    ax.legend(fontsize=8,ncol=2);ax.grid(alpha=.25)
    fig.tight_layout();fig.savefig(D/f'bt_{int(r)}_curves.png',dpi=155);plt.close(fig)
report=pd.DataFrame(summary)
report.to_csv(D/'summary_six_bt.csv',index=False)
print(report.to_string(index=False,float_format=lambda v:f'{v:.4f}'))

"""Non-fitted controlled elimination of *orthogonal independent geometric membrane*
on top of tangent_NM_elastic_bend. A/D N-M sectional stresses unchanged at same eps.
Frozen reference RMS-Mises 7-group operators; single explicit affine equilibrium.
"""
from pathlib import Path
import math
from functools import lru_cache
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import base_thai_algebraic_trial as b
from tangent_with_mem_slope import one as tangent_one_uncached
@lru_cache(maxsize=None)
def tangent_one(bt,w,mod):
    return tangent_one_uncached(bt,w,mod)
O=Path(__file__).resolve().parent
BT=[60,80,90,100,125,150]
BASE='tangent_NM_elastic_bend'
Sg=b.Saa-b.Sxa*b.Sxa/b.Sxx
# 'theta' is a global multiplier on the unit Thai reduction (max geometric-membrane loss=theta/2).
MODS=[('baseline','none',0.),('core_T25','core',.25),('core_T50','core',.5),('core_T100','core',1.),
      ('full_T25','full',.25),('full_T50','full',.5),('full_T100','full',1.),
      ('full_F10','full_cut',.10),('full_F20','full_cut',.20),('full_F30','full_cut',.30),
      ('core_F20','core_cut',.20),('no_threshold20','plain',.20),
      ('fiber_F20','fiber_cut',.2),('fiber_F40','fiber_cut',.4),('fiber_F60','fiber_cut',.6),
      ('fiber_T40','fiber_thai',.4),('fiber_T80','fiber_thai',.8),
      ('fiber_VM60','fiber_VM',.6)]

def calculate(bt,w,model,operator,theta):
    v=tangent_one(bt,w,BASE)
    t,A,A0,eta,k,deta,dk,eps0=b.parameters(bt,w)
    epscr=4*math.pi**2/(12*(1-b.NU*b.NU)*bt**2)
    sigcr=b.E*epscr
    r=min(1.,math.sqrt(sigcr/b.FY))
    c=(1+r-r*r)/2
    s=max(0.,eta/epscr-1.)
    lossThai=s/(2*s+c) if s>0 else 0.
    lossCut=s/(s+c) if s>0 else 0.
    if operator=='none': K=0.;loss=0.
    elif operator=='core': K=v['Kg_e'];loss=theta*lossThai
    elif operator=='full': K=Sg;loss=theta*lossThai
    elif operator=='core_cut': K=v['Kg_e'];loss=theta*lossCut
    elif operator=='full_cut':K=Sg;loss=theta*lossCut
    elif operator=='plain':K=Sg;loss=theta
    elif operator.startswith('fiber_'):
        # Full-panel orthogonal projection, group-wise, not a softening of N or M.
        al=b.Sxa/b.Sxx
        ap=b.W_A-al*b.EX[None,:]
        Kj=b.WTS*np.einsum('ji,ik,jk->j',ap,b.C,ap)
        if operator=='fiber_VM':
            stress=eta*(ap@b.C)
            qg=np.sqrt(np.maximum(0.,np.einsum('ji,ik,jk->j',stress,b.H,stress)))
            sj=np.maximum(0.,qg/b.FY-1)
        else:
            sj=np.maximum(0.,eta*np.abs(ap[:,0])/epscr-1.)
        gj=sj/(2*sj+c) if operator=='fiber_thai' else sj/(sj+c)
        K=Sg;loss=theta*float(np.dot(Kj,gj))/Sg
    else:raise ValueError(operator)
    delta_R=-K*eta*deta*loss
    L=v['L']
    d_eps=-delta_R/L if np.isfinite(L) and abs(L)>1e-12 else np.nan
    eps=v['eps']+d_eps
    P=v['P']+v['P_eps_slope']*d_eps
    Pe=v['P_e']+float(b.WTS@(b.elastic_mises(bt,w,eps0)['hi']-b.elastic_mises(bt,w,eps0)['lo']))*b.CX[0]*d_eps if False else np.nan
    # frozen real N,M slope, including plastic N tangent, for fair direct/indirect separation
    # Direct effect of independently projected energy is zero on axial N; P changes by equilibrium eps only.
    valid=bool(np.isfinite(eps) and np.isfinite(P) and 0<=eps<=.035 and P>=-1e-6)
    mismatch=np.nan
    if np.isfinite(eps):
        d0=b.elastic_mises(bt,w,eps0);dn=b.elastic_mises(bt,w,eps)
        l0,h0=d0['lo'],d0['hi'];l1,h1=dn['lo'],dn['hi']
        overlap=np.maximum(0.,np.minimum(h0,h1)-np.maximum(l0,l1))
        mismatch=float(b.WTS@((h0-l0)+(h1-l1)-2*overlap))
    return dict(bt=bt,w=w,model=model,operator=operator,theta=theta,P=P,eps=eps,
      P_base=v['P'],eps_base=v['eps'],P_eps_slope=v['P_eps_slope'],
      delta_R=delta_R,delta_eps=d_eps,R_residual=v['R_eq']+v['L']*d_eps+delta_R,
      independent_K=K,Kg_e=v['Kg_e'],Sg=Sg,loss=loss,lossThai=lossThai,lossCut=lossCut,
      geom_eta=eta,eps_cr=epscr,plastic_area=v['plastic_area'],mismatch_area=mismatch,
      valid=valid,L=v['L'])

def interpolate(q,x,col='P'):
    grid=q.w.to_numpy(); y=q[col].to_numpy();good=q.valid.to_numpy(dtype=bool)
    k=np.clip(np.searchsorted(grid,x,side='right')-1,0,len(grid)-2)
    ok=(x>=grid[0])&(x<=grid[-1])&good[k]&good[k+1]
    ret=np.interp(x,grid,y,left=np.nan,right=np.nan)
    ret[~ok]=np.nan
    return ret

def run():
    fem=pd.read_csv(O/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
    wgrid=np.linspace(.002,5.2,241)
    rows=[];metrics=[];stages=[];compared=[]
    for bt in BT:
        f=fem[(fem.bt==bt)&(fem.ar==2)&(fem.point_kind=='source_anchor')].sort_values('w_over_t')
        x=f.w_over_t.to_numpy(); yf=f.sigma_MPa.to_numpy();wpeak=x[np.argmax(yf)]
        full=fem[(fem.bt==bt)&(fem.ar==2)].sort_values('w_over_t');fx=full.w_over_t.to_numpy();fy=full.sigma_MPa.to_numpy()
        for model,operator,theta in MODS:
            q=pd.DataFrame([calculate(bt,float(w),model,operator,theta) for w in wgrid]);rows.extend(q.to_dict('records'))
            P=interpolate(q,x)
            for w,Pf,Pth in zip(x,yf,P): compared.append(dict(bt=bt,model=model,w=w,FEM=Pf,P=Pth,error=Pth-Pf))
            ok=np.isfinite(P)
            def at(w,col='P'):return float(interpolate(q,np.array([w]),col=col)[0])
            ppost=at(wpeak+.5);p25=at(wpeak+.25)
            qq=q[q.valid];imax=qq.P.idxmax() if len(qq) else None
            metrics.append(dict(bt=bt,model=model,RMSE=float(np.sqrt(np.mean((P[ok]-yf[ok])**2))) if ok.sum() else np.nan,
               n=int(ok.sum()),total=len(x),pred_peak_w=float(q.loc[imax,'w']) if imax is not None else np.nan,
               pred_peak_P=float(q.loc[imax,'P']) if imax is not None else np.nan,
               P_FEMpeak=at(wpeak),err_FEMpeak=at(wpeak)-float(yf.max()),
               P_post05=ppost,err_post05=ppost-float(np.interp(wpeak+.5,fx,fy)),
               slope_post=(ppost-p25)/.25,slope_FEM=(float(np.interp(wpeak+.5,fx,fy))-float(np.interp(wpeak+.25,fx,fy)))/.25,
               max_residual=float(np.nanmax(abs(qq.R_residual))) if len(qq) else np.nan,
               n_valid=int(q.valid.sum()),
               max_abs_epsshift=float(np.nanmax(abs(qq.delta_eps))) if len(qq) else np.nan))
            for lab,z in [('FEM_half',wpeak/2),('FEM_peak',wpeak),('FEM_post05',wpeak+.5)]:
                stages.append(dict(bt=bt,model=model,stage=lab,w=z,FEM=float(np.interp(z,fx,fy)),P=at(z),
                   P_base=at(z,'P_base'),reduction=at(z,'P_base')-at(z),
                   loss=at(z,'loss'),independent_K=at(z,'independent_K'),delta_R=at(z,'delta_R'),
                   delta_eps=at(z,'delta_eps'),plastic_area=at(z,'plastic_area'),
                   mismatch_area=at(z,'mismatch_area')))
        print('bt',bt,'models done',flush=True)
    D=pd.DataFrame(rows);M=pd.DataFrame(metrics);S=pd.DataFrame(stages);C=pd.DataFrame(compared)
    D.to_csv(O/'仅独立膜削弱_六件全部状态.csv',index=False,encoding='utf-8-sig')
    M.to_csv(O/'仅独立膜削弱_六件FEM误差.csv',index=False,encoding='utf-8-sig')
    S.to_csv(O/'仅独立膜削弱_各阶段分项.csv',index=False,encoding='utf-8-sig')
    C.to_csv(O/'仅独立膜削弱_FEM原始锚点逐点.csv',index=False,encoding='utf-8-sig')
    # common data check
    A=C.pivot(index=['bt','w'],columns='model',values='P');F=C[C.model=='baseline'].set_index(['bt','w']).FEM
    cm=[]
    for bt in BT:
        bq=A.loc[bt]; f=F.loc[bt];good=np.isfinite(bq).all(axis=1)
        for model,_,_ in MODS:
            cm.append(dict(bt=bt,model=model,n_common=int(good.sum()),RMSE_common=float(np.sqrt(np.mean((bq.loc[good,model]-f.loc[good])**2))) if good.sum() else np.nan))
    pd.DataFrame(cm).to_csv(O/'仅独立膜削弱_共同锚点RMSE.csv',index=False,encoding='utf-8-sig')
    try:
        font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
        plt.rcParams.update({'font.family':font_manager.FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').get_name(),'axes.unicode_minus':False,'font.size':9})
    except:pass
    for grouping,variants in [('core',['baseline','core_T25','core_T50','core_T100']),
                              ('full',['baseline','full_T25','full_T50','full_T100']),
                              ('cut',['baseline','full_F10','full_F20','full_F30']),
                              ('fiber',['baseline','fiber_F20','fiber_F40','fiber_F60']),
                              ('fiber_thai',['baseline','fiber_T40','fiber_T80','fiber_VM60'])]:
        fig,axs=plt.subplots(2,3,figsize=(16,9.3),constrained_layout=True)
        for ax,bt in zip(axs.flat,BT):
            ff=fem[(fem.bt==bt)&(fem.ar==2)].sort_values('w_over_t')
            ax.plot(ff.w_over_t,ff.sigma_MPa,lw=2.2,color='#333333',label='FEM AR=2')
            colors=['#3478aa','#36916c','#dc9437','#c15a4a']
            for mod,color in zip(variants,colors):
                q=D[(D.bt==bt)&(D.model==mod)].sort_values('w').copy()
                q.loc[~q.valid,'P']=np.nan
                ax.plot(q.w,q.P,lw=1.7,color=color,label=mod)
            ax.set(title=f'b/t = {bt}',xlabel='wmax/t',ylabel='轴向平均压应力 MPa',xlim=(0,min(5.2,float(ff.w_over_t.max())+.2)))
            ax.grid(alpha=.2)
        hh,ll=axs.flat[0].get_legend_handles_labels()
        fig.legend(hh,ll,loc='outside lower center',ncol=5)
        fig.savefig(O/f'仅独立膜削弱_六件_{grouping}.png',dpi=155,bbox_inches='tight');plt.close(fig)
    print('\nRMSE:',M.pivot(index='bt',columns='model',values='RMSE').round(2).to_string())
    print('\nSlopes:',M.pivot(index='bt',columns='model',values='slope_post').round(1).to_string())
    print('\nStages 150:',S[(S.bt==150)&(S.stage=='FEM_post05')][['model','P','reduction','loss','independent_K']].round(3).to_string(index=False))
    return D,M,S

if __name__=='__main__':run()

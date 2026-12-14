"""Audit recent blue frozen-Mises 7-group chord and Thai_N on same A+D equilibrium.
No nonlinear root finding. Only explicit thickness endpoints and one linear equilibrium quotient.
"""
import os,sys,math
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
DIR=Path(__file__).resolve().parent
BASE=Path('/mnt/data/thai_membrane_only_trial_20261023')
sys.path.insert(0,str(BASE))
import base_thai_algebraic_trial as b
p=BASE/'2x2_six_241_equilibria.csv'; OLD=pd.read_csv(p)
FEM=pd.read_csv(BASE/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
WTS=b.WTS; WA=b.W_A;WB=b.W_B;C=b.C;CX=b.CX;FY=b.FY; E=b.E;NU=b.NU
font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
FONTNAME=font_manager.FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').get_name()
plt.rcParams.update({'font.family':FONTNAME,'axes.unicode_minus':False,'font.size':9,'axes.titlesize':11,'figure.dpi':130})
BTs=(60,80,90,100,125,150)

def integrate_chord(j,x0,x1,s0,s1,alpha,beta,gamma,soft):
    if x1-x0<1e-14:return np.zeros(3),np.zeros(3)
    def end(x):
        trial=s0[j]+x*s1[j]
        q=math.sqrt(max(0.,alpha[j]*x*x+beta[j]*x+gamma[j]));cap=min(1.,FY/q) if q>0 else 1.
        z=max(0.,q/FY-1.)
        # Thai factor on original 2015 paper inspired local extension
        sigcr=4*math.pi**2*E/(12*(1-NU**2)*bt**2)
        r=min(1.,math.sqrt(sigcr/FY));cc=(1+r-r*r)/2.
        chi=(z+cc)/(2*z+cc)
        return trial*cap*(chi if soft else 1.)
    sA=end(x0);sB=end(x1);d=x1-x0
    return d*(sA+sB)/2, d*((2*x0+x1)*sA+(x0+2*x1)*sB)/6

def recompute(bt,w,model):
    t,A,A0,eta,k,deta,dk,eps0=b.parameters(bt,w)
    e=b.elastic_mises(bt,w,eps0)
    s0,s1=e['s0'],e['s1'];lo,hi=e['lo'],e['hi'];alpha=e['alpha'];beta=e['beta'];gamma=e['gamma']
    I0=hi-lo;I1=(hi**2-lo**2)/2;I2=(hi**3-lo**3)/3
    ne0=s0*I0[:,None]+s1*I1[:,None];me0=s0*I1[:,None]+s1*I2[:,None]
    pn=np.zeros_like(ne0);pm=np.zeros_like(ne0)
    for j in range(7):
        def combined(soft):
            n0,m0=integrate_chord(j,-.5,float(lo[j]),s0,s1,alpha,beta,gamma,soft)
            n1,m1=integrate_chord(j,float(hi[j]),.5,s0,s1,alpha,beta,gamma,soft)
            return n0+n1,m0+m1
        nc,mc=combined(False)
        if model in ('thai_N','thai_NM','thai_M'):
            nt,mt=combined(True)
        else:nt,mt=nc,mc
        pn[j] = np.zeros(3) if model in ('zero','plastic_M_only') else (nt if model in ('thai_N','thai_NM') else nc)
        pm[j] = np.zeros(3) if model in ('zero','plastic_N_only') else (mt if model in ('thai_M','thai_NM') else mc)
    refRA_e=deta*np.einsum('j,ji,ji->',WTS,WA,ne0)
    refRA_p=deta*np.einsum('j,ji,ji->',WTS,WA,pn)
    refRD_e=dk*np.einsum('j,ji,ji->',WTS,WB,me0)
    refRD_p=dk*np.einsum('j,ji,ji->',WTS,WB,pm)
    L=-deta*np.einsum('j,ji,i,j->',WTS,WA,CX,I0)-dk*np.einsum('j,ji,i,j->',WTS,WB,CX,I1)
    if abs(L)<1e-12:ep=np.nan
    else:ep=eps0-(refRA_e+refRA_p+refRD_e+refRD_p)/L
    ne=ne0-(ep-eps0)*I0[:,None]*CX[None,:]
    me=me0-(ep-eps0)*I1[:,None]*CX[None,:]
    n=ne+pn;m=me+pm
    PA_e=-float(np.einsum('j,j->',WTS,ne[:,0])); PA_p=-float(np.einsum('j,j->',WTS,pn[:,0]))
    RA_e=deta*np.einsum('j,ji,ji->',WTS,WA,ne)
    RA_p=deta*np.einsum('j,ji,ji->',WTS,WA,pn)
    RD_e=dk*np.einsum('j,ji,ji->',WTS,WB,me)
    RD_p=dk*np.einsum('j,ji,ji->',WTS,WB,pm)
    PP=PA_e+PA_p
    valid=bool(np.isfinite(ep) and 0<=ep<=0.035 and np.isfinite(PP) and PP>=-1e-6)
    row=dict(bt=bt,w=w,model=model,valid=valid,eps0=eps0,eps=ep,P=PP,P_e=PA_e,P_p=PA_p,
             P_e_ref=-float(WTS@ne0[:,0]),P_e_balance_change=-float(WTS@(ne[:,0]-ne0[:,0])),
             R_A_e=float(RA_e),R_A_p=float(RA_p),R_D_e=float(RD_e),R_D_p=float(RD_p),
             R_A=float(RA_e+RA_p),R_D=float(RD_e+RD_p),R_total=float(RA_e+RA_p+RD_e+RD_p),
             L=L,plastic_area=float(WTS@(1-I0)),mises_ref_eps=eps0)
    for i,label in enumerate(['x','y','xy']):
        row['R_A_e_'+label]=float(deta*np.dot(WTS,WA[:,i]*ne[:,i]))
        row['R_A_p_'+label]=float(deta*np.dot(WTS,WA[:,i]*pn[:,i]))
        row['R_D_e_'+label]=float(dk*np.dot(WTS,WB[:,i]*me[:,i]))
        row['R_D_p_'+label]=float(dk*np.dot(WTS,WB[:,i]*pm[:,i]))
    for j in range(7):
        row[f'group{j+1}_P_e']=-float(WTS[j]*ne[j,0]);row[f'group{j+1}_P_p']=-float(WTS[j]*pn[j,0])
        row[f'group{j+1}_R_A_p']=float(deta*WTS[j]*WA[j]@pn[j])
        row[f'group{j+1}_R_D_p']=float(dk*WTS[j]*WB[j]@pm[j])
    return row

rows=[]
for bt in BTs:
    for model in ('chord','thai_N','plastic_N_only','plastic_M_only','zero'):
        for w in np.linspace(.002,5.2,241):
            rows.append(recompute(bt,float(w),model))
D=pd.DataFrame(rows)
D.to_csv(DIR/'六件_原弦线与Thai_弹塑膜弯全分项.csv',index=False,encoding='utf-8-sig')
old=OLD[OLD.model.isin(('chord','thai_N'))].sort_values(['bt','model','w'])
new=D[D.model.isin(('chord','thai_N'))].sort_values(['bt','model','w'])
for field,oldfield in [('P','P'),('P_e','P_elastic'),('P_p','P_plastic'),('eps','eps'),('R_A','RA'),('R_D','RD')]:
    err=np.abs(old[oldfield].values-new[field].values)
    print(field,'max discrepancy',np.nanmax(err))
print('max equilibrium residual',D[D.valid].R_total.abs().max())

# fig 1: physical additive decomposition, FEM AR2 only reference
fig,axs=plt.subplots(2,3,figsize=(16,9.3),constrained_layout=True)
for bt,ax in zip(BTs,axs.flat):
    q=D[(D.bt==bt)&(D.model=='chord')].copy();q.loc[~q.valid,['P','P_e','P_p']]=np.nan
    ff=FEM[(FEM.bt==bt)&(FEM.ar==2)].sort_values('w_over_t')
    ax.plot(ff.w_over_t,ff.sigma_MPa,color='#333333',lw=1.6,label='FEM AR=2')
    ax.plot(q.w,q.P,color='#1d6fa2',lw=2.2,label='原弦线总轴压')
    ax.plot(q.w,q.P_e,color='#448456',lw=1.8,label='弹性区轴压')
    ax.plot(q.w,q.P_p,color='#be7041',lw=1.8,label='超限区轴压')
    ax.set(title=f'b/t={bt}',xlabel='最大面外挠度 w/t',ylabel='平均轴向压应力 (MPa)',xlim=(0,min(5.2,ff.w_over_t.max()+.15)))
    ax.grid(alpha=.22)
fig.legend(*axs.flat[0].get_legend_handles_labels(),loc='outside lower center',ncol=4)
fig.savefig(DIR/'01_原弦线_弹性轴压_塑性轴压_六件.png',dpi=165,bbox_inches='tight');plt.close(fig)

# fig2: actual virtual work channel terms, plotted at the same self-balanced eps, four terms sum zero
fig,axs=plt.subplots(2,3,figsize=(16,9.3),constrained_layout=True)
clrs=['#2c7fad','#b57a43','#348b68','#ad4f66']; cols=['R_A_e','R_A_p','R_D_e','R_D_p']; labels=['A通道·弹性膜虚功','A通道·塑性膜虚功','D通道·弹性弯虚功','D通道·塑性弯虚功']
for bt,ax in zip(BTs,axs.flat):
    q=D[(D.bt==bt)&(D.model=='chord')].copy();q.loc[~q.valid,cols]=np.nan
    for c,col,lab in zip(cols,clrs,labels):ax.plot(q.w,q[c],color=col,lw=1.8,label=lab)
    ff=FEM[(FEM.bt==bt)&(FEM.ar==2)].sort_values('w_over_t')
    ax.axhline(0,color='k',lw=.6);ax.set(title=f'b/t={bt}',xlabel='最大面外挠度 w/t',ylabel='广义虚功系数 (MPa/mm)',xlim=(0,min(5.2,ff.w_over_t.max()+.15)));ax.grid(alpha=.22)
fig.legend(*axs.flat[0].get_legend_handles_labels(),loc='outside lower center',ncol=4)
fig.savefig(DIR/'02_原弦线_四项A_D虚功_六件.png',dpi=165,bbox_inches='tight');plt.close(fig)

# fig3: Thai_N physical axial load decompositions vs chord; no Thai_M addition
fig,axs=plt.subplots(2,3,figsize=(16,9.3),constrained_layout=True)
for bt,ax in zip(BTs,axs.flat):
    A=D[(D.bt==bt)&(D.model=='chord')].copy();T=D[(D.bt==bt)&(D.model=='thai_N')].copy()
    for q in [A,T]:q.loc[~q.valid,['P','P_e','P_p']]=np.nan
    ff=FEM[(FEM.bt==bt)&(FEM.ar==2)].sort_values('w_over_t')
    ax.plot(ff.w_over_t,ff.sigma_MPa,color='#555555',lw=1.5,label='FEM AR=2')
    ax.plot(A.w,A.P,color='#2c79ac',lw=1.9,label='原弦线·总')
    ax.plot(T.w,T.P,color='#bd3d30',lw=2.2,label='Thai仅软化塑性膜力·总')
    ax.plot(T.w,T.P_e,color='#4d9167',lw=1.55,ls='--',label='Thai后·弹性轴压')
    ax.plot(T.w,T.P_p,color='#cd8862',lw=1.55,ls='--',label='Thai后·塑性轴压')
    ax.set(title=f'b/t={bt}',xlabel='最大面外挠度 w/t',ylabel='平均轴向压应力 (MPa)',xlim=(0,min(5.2,ff.w_over_t.max()+.15)))
    ax.grid(alpha=.22)
fig.legend(*axs.flat[0].get_legend_handles_labels(),loc='outside lower center',ncol=5)
fig.savefig(DIR/'03_Thai只软化膜力_弹性塑性总轴压_六件.png',dpi=165,bbox_inches='tight');plt.close(fig)

# fig 4 differences on common valid states; P_total delta = delta P_e + delta P_p
fig,axs=plt.subplots(2,3,figsize=(16,9.3),constrained_layout=True)
for bt,ax in zip(BTs,axs.flat):
    A=D[(D.bt==bt)&(D.model=='chord')].reset_index(drop=True);T=D[(D.bt==bt)&(D.model=='thai_N')].reset_index(drop=True)
    ok=(A.valid&T.valid);ww=A.w
    for vals,label,color in ((T.P-A.P,'总荷载变化','#b33d32'),(T.P_e-A.P_e,'平衡重选导致的弹性轴压变化','#287846'),(T.P_p-A.P_p,'塑性膜力直接变化','#d08a4b')):
        q=vals.where(ok,np.nan);ax.plot(ww,q,label=label,color=color,lw=1.9)
    ff=FEM[(FEM.bt==bt)&(FEM.ar==2)].sort_values('w_over_t')
    ax.axhline(0,color='k',lw=.7);ax.set(title=f'b/t={bt}',xlabel='最大面外挠度 w/t',ylabel='Thai − 原弦线 (MPa)',xlim=(0,min(5.2,ff.w_over_t.max()+.15)));ax.grid(alpha=.22)
fig.legend(*axs.flat[0].get_legend_handles_labels(),loc='outside lower center',ncol=3)
fig.savefig(DIR/'04_Thai_直接塑性膜轴压与再平衡的弹性轴压变化.png',dpi=165,bbox_inches='tight');plt.close(fig)

# fig5: candidate counterfactual: plastic N and M on/off with same algebraic equilibrium
fig,axs=plt.subplots(2,3,figsize=(16,9.3),constrained_layout=True)
styles={'zero':('#898989',':','只有弹性区'),'plastic_N_only':('#ba713c','--','弹性区+塑性膜力（无塑性弯矩）'),'plastic_M_only':('#56875d','--','弹性区+塑性弯矩（无塑性膜力）'),'chord':('#2279ae','-','完整原弦线 N+M')}
for bt,ax in zip(BTs,axs.flat):
    ff=FEM[(FEM.bt==bt)&(FEM.ar==2)].sort_values('w_over_t')
    ax.plot(ff.w_over_t,ff.sigma_MPa,color='#222222',lw=1.5,label='FEM AR=2')
    for mod,(col,ls,lab) in styles.items():
        q=D[(D.bt==bt)&(D.model==mod)].copy();q.loc[~q.valid,'P']=np.nan
        ax.plot(q.w,q.P,lw=1.8,ls=ls,color=col,label=lab)
    ax.set(title=f'b/t={bt}',xlabel='最大面外挠度 w/t',ylabel='平均轴向压应力 (MPa)',xlim=(0,min(5.2,ff.w_over_t.max()+.15)));ax.grid(alpha=.22)
fig.legend(*axs.flat[0].get_legend_handles_labels(),loc='outside lower center',ncol=3)
fig.savefig(DIR/'05_塑性膜力_塑性弯矩_分别启用的平衡荷载曲线.png',dpi=165,bbox_inches='tight');plt.close(fig)

# fig 6 Thai effect on 4 generalized work contributions same equilibrated states
fig,axs=plt.subplots(2,3,figsize=(16,9.3),constrained_layout=True)
for bt,ax in zip(BTs,axs.flat):
    A=D[(D.bt==bt)&(D.model=='chord')].reset_index(drop=True);T=D[(D.bt==bt)&(D.model=='thai_N')].reset_index(drop=True)
    ok=(A.valid&T.valid)
    for c,col,lab in zip(cols,clrs,labels):ax.plot(A.w,(T[c]-A[c]).where(ok,np.nan),color=col,lw=1.8,label='Δ'+lab)
    ff=FEM[(FEM.bt==bt)&(FEM.ar==2)].sort_values('w_over_t')
    ax.axhline(0,color='k',lw=.7);ax.set(title=f'b/t={bt}',xlabel='最大面外挠度 w/t',ylabel='Thai改变的虚功 (MPa/mm)',xlim=(0,min(5.2,ff.w_over_t.max()+.15)));ax.grid(alpha=.22)
fig.legend(*axs.flat[0].get_legend_handles_labels(),loc='outside lower center',ncol=4)
fig.savefig(DIR/'06_Thai仅软化塑性N_A_对A_D四项虚功的影响.png',dpi=165,bbox_inches='tight');plt.close(fig)

# specific comparable FEM stage results
stages=[]
for bt in BTs:
    ff=FEM[(FEM.bt==bt)&(FEM.ar==2)&(FEM.point_kind=='source_anchor')].sort_values('w_over_t')
    fpeak=float(ff.loc[ff.sigma_MPa.idxmax(),'w_over_t'])
    for wl,label in [(fpeak,'FEM峰位'),(fpeak+.5,'FEM峰后0.5t')]:
        for model in ('chord','thai_N'):
            q=D[(D.bt==bt)&(D.model==model)].sort_values('w')
            ww=q.w.to_numpy();ii=np.clip(np.searchsorted(ww,wl)-1,0,len(ww)-2)
            if ww[ii]<=wl<=ww[ii+1] and bool(q.valid.iloc[ii] and q.valid.iloc[ii+1]):
                record={field:float(np.interp(wl,ww[ii:ii+2],q[field].to_numpy()[ii:ii+2])) for field in ('P','P_e','P_p','R_A_e','R_A_p','R_D_e','R_D_p')}
                stages.append(dict(bt=bt,w=wl,stage=label,model=model,**record))
ST=pd.DataFrame(stages);ST.to_csv(DIR/'FEM峰位峰后_原弦线与Thai_分项数值.csv',index=False,encoding='utf-8-sig')
print('Stages:')
print(ST.to_string(index=False,float_format=lambda x:f'{x:,.3f}'))
print('Finished',len(D),'rows')

"""Seven-group A/D: freeze Mises classification at explicit 7-group elastic predictor, then add plastic N/M.
Variants all have strictly explicit global equilibrium (one quotient), NO numerical root solver.
Zero: superyield traction=0. Chord: capped superyield endpoint chord. Thai: capped endpoint chord times bounded softness factor.
Thai factor is NEW local extension inspired by Thai, Uy, Khan (2015) section-level effective stress, NOT original local Mises law.
"""
from pathlib import Path
import numpy as np, pandas as pd, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT=Path(__file__).resolve().parent
FY=235.0; E=206000.0; NU=0.3; B=150.0; h=2*np.pi/B
G=E/(2*(1+NU))
C=np.array([[E/(1-NU**2), NU*E/(1-NU**2), 0.],
            [NU*E/(1-NU**2),E/(1-NU**2),0.], [0.,0.,G]])
H=np.array([[1.,-.5,0.],[-.5,1.,0.],[0.,0.,3.]])
geom=pd.read_csv(OUT/'steel7_multiaxial_precomputed_geometry_nodes.csv')
geom=geom[geom.K==7].copy()
WTS=geom.weight.to_numpy()
W_A=geom[['ex_eta','ey_eta','ga_eta']].to_numpy()
W_B=geom[['ex_k','ey_k','ga_k']].to_numpy()
pre=pd.read_csv(OUT/'green_AD_covariance_precomputed_7.csv')
V=pre[['Vaa_Mises','Vab_Mises','Vbb_Mises']].to_numpy()
err=pre[['mean_diff_'+str(i) for i in range(6)]].to_numpy()
EX=np.array([1.,0.,0.]); CX=C@EX
Sxx=float(np.dot(WTS,np.ones(7))*(EX@C@EX))
Sxa=float(np.einsum('j,ji,i->',WTS,W_A,CX))
Saa=float(np.einsum('j,ji,ik,jk->',WTS,W_A,C,W_A))
Sbb=float(np.einsum('j,ji,ik,jk->',WTS,W_B,C,W_B))

def mquad(x,y):
    return np.einsum('ji,ik,jk->j',x,H,y)

def core_interval(aa,bb,cc):
    lo=np.empty(7);hi=np.empty(7)
    for j,(a,b,c) in enumerate(zip(aa,bb,cc)):
        if a<1e-13:
            if abs(b)<1e-13:
                left,right=(-.5,.5) if c<=FY**2 else (0.,0.)
            else:
                cut=(FY**2-c)/b
                left,right=(-.5,min(.5,cut)) if b>0 else (max(-.5,cut),.5)
                left=max(-.5,min(.5,left));right=max(-.5,min(.5,right))
                if right<left:left=right=0.
        else:
            discr=b*b-4*a*(c-FY**2)
            if discr<0:left=right=0.
            else:
                root=math.sqrt(max(0.,discr))
                left=max(-.5,(-b-root)/(2*a));right=min(.5,(-b+root)/(2*a))
                if right<left:left=right=0.
        lo[j]=left;hi[j]=right
    return lo,hi

# Fully algebraic elastic seven-group Galerkin prediction
def parameters(bt,w):
    t=B/bt; A=w*t/4;A0=t/60
    eta=h*h*(2*A0*A+A*A); k=h*h*t*A
    deta=2*h*h*(A0+A); dk=h*h*t
    eps0=(Saa*eta*deta+(Sbb/12)*k*dk)/(Sxa*deta)
    return t,A,A0,eta,k,deta,dk,eps0

def elastic_mises(bt,w,eps):
    t,A,A0,eta,k,deta,dk,_=parameters(bt,w)
    em=np.column_stack((-np.full(7,eps)+eta*W_A[:,0],eta*W_A[:,1],eta*W_A[:,2]))
    s0=em@C;s1=(k*W_B)@C
    # precomputed group covariance and first moments
    dm0=(eta*err[:,:3])@C;dm1=(k*err[:,3:])@C
    alpha=mquad(s1,s1)+2*mquad(s1,dm1)+k*k*V[:,2]
    beta=2*(mquad(s0,s1)+mquad(s0,dm1)+mquad(s1,dm0)+eta*k*V[:,1])
    gamma=mquad(s0,s0)+2*mquad(s0,dm0)+eta*eta*V[:,0]
    lo,hi=core_interval(alpha,beta,gamma)
    is_fully=(hi-lo)<1e-13
    vertex=np.clip(-beta/(2*np.where(alpha>1e-12,alpha,1.)),-.5,.5)
    lo=np.where(is_fully,vertex,lo);hi=np.where(is_fully,vertex,hi)
    return {'s0':s0,'s1':s1,'alpha':alpha,'beta':beta,'gamma':gamma,'lo':lo,'hi':hi,'vertex':vertex,'is_full':is_fully}

def section_from_reference(bt,w,model):
    t,A,A0,eta,k,deta,dk,eps0=parameters(bt,w)
    e=elastic_mises(bt,w,eps0)
    s0=e['s0'];s1=e['s1'];alpha=e['alpha'];beta=e['beta'];gamma=e['gamma'];lo=e['lo'];hi=e['hi']
    I0=hi-lo; I1=(hi*hi-lo*lo)/2;I2=(hi**3-lo**3)/3
    ne=s0*I0[:,None]+s1*I1[:,None];me=s0*I1[:,None]+s1*I2[:,None]
    p_n=np.zeros_like(ne);p_m=np.zeros_like(me)
    sigcr=4*np.pi**2*E/(12*(1-NU**2)*bt**2)
    r=min(1.,np.sqrt(sigcr/FY)); c=(1+r-r*r)/2.
    def stress_at(j,z):
        trial=s0[j]+z*s1[j]
        q=float(np.sqrt(max(0.,alpha[j]*z*z+beta[j]*z+gamma[j])))
        cap=min(1.,FY/q) if q>0 else 1.
        s=max(0.,q/FY-1.)
        chi=(s+c)/(2*s+c)
        if model=='zero':fac=0.
        elif model=='chord':fac=cap
        elif model=='thai':fac=cap*chi
        else:raise ValueError(model)
        return trial*fac
    def piece(j,z0,z1):
        if z1-z0<=1e-14:return np.zeros(3),np.zeros(3)
        p0=stress_at(j,z0);p1=stress_at(j,z1)
        d=z1-z0
        return d*(p0+p1)/2, d*((2*z0+z1)*p0+(z0+2*z1)*p1)/6
    for j in range(7):
        # if no elastic core: split plastic chord at quadratic Mises min, ensuring continuous connection
        n0,m0=piece(j,-.5,float(lo[j]));n1,m1=piece(j,float(hi[j]),.5)
        p_n[j]=n0+n1;p_m[j]=m0+m1
    # reference generalized force; Ne(ε) and Me(ε) vary linearly, yielded N/M remain frozen at eps0
    n0=ne+p_n;m0=me+p_m
    RA0=deta*float(np.einsum('j,ji,ji->',WTS,W_A,n0))
    RD0=dk*float(np.einsum('j,ji,ji->',WTS,W_B,m0))
    slope= -deta*float(np.einsum('j,ji,i,j->',WTS,W_A,CX,I0))-dk*float(np.einsum('j,ji,i,j->',WTS,W_B,CX,I1))
    R0=RA0+RD0
    if abs(slope)<1e-12:
        ep=np.nan;P=np.nan;RA=RD=np.nan
    else:
        ep=eps0-R0/slope
        nm=ne-(ep-eps0)*I0[:,None]*CX[None,:]+p_n
        mm=me-(ep-eps0)*I1[:,None]*CX[None,:]+p_m
        RA=deta*float(np.einsum('j,ji,ji->',WTS,W_A,nm))
        RD=dk*float(np.einsum('j,ji,ji->',WTS,W_B,mm))
        P=-float(np.dot(WTS,nm[:,0]))
    valid=np.isfinite(ep) and 0<=ep<=.035 and np.isfinite(P) and P>=-1e-6
    # postsolve mismatch as weighted intersection symmetric difference; no iteration
    if valid:
        check=elastic_mises(bt,w,ep)
        e_lo=check['lo'];e_hi=check['hi']
        symmetric=(I0+(e_hi-e_lo)-2*np.maximum(0,np.minimum(hi,e_hi)-np.maximum(lo,e_lo)))
        mismatch=float(np.dot(WTS,symmetric))
        full_diff=int(np.sum(check['is_full']!=e['is_full']))
        p_re=float(-np.dot(WTS,p_n[:,0])); el_re=P-p_re
    else:
        mismatch=np.nan;full_diff=np.nan;p_re=el_re=np.nan
    # independent evaluate of old direct seven elastic from same fixed formulas (not frozen zones)
    pel=Sxx*eps0-Sxa*eta
    return dict(bt=bt,w=w,model=model,eps0=eps0,eps=ep,P=P,R=RA+RD,RA=RA,RD=RD,
                R0=R0,slope=slope,P7elastic=pel,plastic_area_ref=float(np.dot(WTS,1-I0)),
                elastic_area_ref=float(np.dot(WTS,I0)),P_plastic=p_re,P_elastic=el_re,
                mismatch_area=mismatch,full_yield_group_change=full_diff,
                chi_param_r=r,chi_param_c=c,valid=bool(valid),total_root_analytic=bool(abs(slope)>1e-12))

def run(nw=241):
    fem=pd.read_csv(OUT/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
    actual=fem[fem.point_kind=='source_anchor']
    results=[];metrics=[];summ=[];studies=[]
    wgrid=np.linspace(.002,5.2,nw)
    for bt in (60,80,90,100,125,150):
        for mod in ('zero','chord','thai'):
            batch=[section_from_reference(bt,float(w),mod) for w in wgrid]
            results.extend(batch)
            valid=[row for row in batch if row['valid']]
            mask=np.array([r['valid'] for r in batch]); ps=np.array([r['P'] for r in batch],float)
            # valid samples may have gaps; don't interpolate across invalid gaps in metric
            if valid:
                pm=max(valid,key=lambda r:r['P']);
                summ.append(dict(bt=bt,model=mod,n_valid=len(valid),n_total=nw,peak_P=pm['P'],peak_w=pm['w'],
                                 negative_slopes=int(np.nansum(np.diff(ps)<-1e-8)),
                                 max_absR=float(np.nanmax(np.abs([r['R'] for r in valid]))),
                                 median_Mises_mismatch=float(np.nanmedian([r['mismatch_area'] for r in valid])),
                                 max_Mises_mismatch=float(np.nanmax([r['mismatch_area'] for r in valid]))))
            for ar in (1,2,3):
                ff=actual[(actual.bt==bt)&(actual.ar==ar)].sort_values('w_over_t')
                x=ff.w_over_t.to_numpy(); y=ff.sigma_MPa.to_numpy()
                ploc=np.full(len(x),np.nan)
                for i,z in enumerate(x):
                    if z<wgrid[0] or z>wgrid[-1]:continue
                    ii=np.clip(np.searchsorted(wgrid,z,side='right')-1,0,nw-2)
                    if mask[ii] and mask[ii+1]:ploc[i]=np.interp(z,wgrid[ii:ii+2],ps[ii:ii+2])
                ok=np.isfinite(ploc)
                peakpoint=ff.loc[ff.sigma_MPa.idxmax()]
                peakw=float(peakpoint.w_over_t);peakp=float(peakpoint.sigma_MPa)
                def getv(v):
                    if v<wgrid[0] or v>wgrid[-1]:return np.nan
                    ii=np.clip(np.searchsorted(wgrid,v,side='right')-1,0,nw-2)
                    return float(np.interp(v,wgrid[ii:ii+2],ps[ii:ii+2])) if mask[ii] and mask[ii+1] else np.nan
                def getf(v):
                    seg=fem[(fem.bt==bt)&(fem.ar==ar)].sort_values('w_over_t')
                    return float(np.interp(v,seg.w_over_t,seg.sigma_MPa)) if (seg.w_over_t.min()<=v<=seg.w_over_t.max()) else np.nan
                p025=getv(peakw+.25);p050=getv(peakw+.5);f025=getf(peakw+.25);f050=getf(peakw+.5)
                metrics.append(dict(bt=bt,ar=ar,model=mod,n_valid_anchor=int(np.sum(ok)),n_anchor=len(x),
                    anchor_RMSE=float(np.sqrt(np.mean((ploc[ok]-y[ok])**2))) if ok.sum() else np.nan,
                    FEM_peak_w=peakw,FEM_peak_P=peakp,P_at_FEM_peak=getv(peakw),
                    err_at_peak=getv(peakw)-peakp,err_post025=p025-f025,err_post050=p050-f050,
                    slope_post_theory=(p050-p025)/.25,slope_post_FEM=(f050-f025)/.25))
                studies.extend([dict(bt=bt,ar=ar,model=mod,w=float(x[i]),FEM_P=float(y[i]),P=float(ploc[i]),err=float(ploc[i]-y[i]) if ok[i] else np.nan) for i in range(len(x))])
            print('COMPLETE',bt,mod,'valid',len(valid),'peak',round(pm['P'],2) if valid else None,'@',round(pm['w'],3) if valid else None,'area mismatch med',round(summ[-1]['median_Mises_mismatch'],3) if valid else None,flush=True)
    pd.DataFrame(results).to_csv(OUT/'thai_frozen_three_variants_6x241.csv',index=False)
    pd.DataFrame(metrics).to_csv(OUT/'FEM18_comparison_metrics.csv',index=False)
    pd.DataFrame(summ).to_csv(OUT/'six_peak_and_mismatch_summary.csv',index=False)
    pd.DataFrame(studies).to_csv(OUT/'FEM18_source_anchor_errors.csv',index=False)
    # all 18 FEM + models six figure (force readable)
    fig,axes=plt.subplots(2,3,figsize=(15.5,9.4),layout='constrained')
    D=pd.DataFrame(results)
    for ax,bt in zip(axes.flat,(60,80,90,100,125,150)):
        f=fem[fem.bt==bt]
        for ar,color in ((1,'#8b9fb0'),(2,'#2b4658'),(3,'#c6a073')):
            tmp=f[f.ar==ar].sort_values('w_over_t')
            ax.plot(tmp.w_over_t,tmp.sigma_MPa,color=color,lw=1.35,label=f'FEM AR={ar}')
        for mod,color,style in [('zero','#a66db3','--'),('chord','#347fbd','-.'),('thai','#bd543f','-')]:
            tmp=D[(D.bt==bt)&(D.model==mod)]
            ax.plot(tmp.w,tmp.P,color=color,linestyle=style,lw=1.9,label={'zero':'plastic zero','chord':'plastic full chord','thai':'Thai-inspired softened chord'}[mod])
        ax.set_xlim(0,min(5.2,max(1.1,f.w_over_t.max()+.18)))
        ax.set_ylim(bottom=-4)
        ax.set_title(f'b/t={bt}');ax.set_xlabel('wmax/t');ax.set_ylabel('Average axial compression (MPa)');ax.grid(alpha=.18)
    handles,labels=axes.flat[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside lower center',ncol=3,fontsize=10)
    fig.savefig(OUT/'thai_vs_fem18_six.png',dpi=190,bbox_inches='tight');plt.close(fig)
    # A separate graph of representative algebraic P vs loads and mismatches
    fig,axes=plt.subplots(1,2,figsize=(12.8,4.6),layout='constrained')
    for bt in (60,80,90,100,125,150):
        tmp=D[(D.bt==bt)&(D.model=='thai')];axes[0].plot(tmp.w,tmp.mismatch_area,label=f'b/t={bt}')
        axes[1].plot(tmp.w,tmp.plastic_area_ref,label=f'b/t={bt}')
    axes[0].set_title('Frozen-vs-updated Mises zone mismatch');axes[1].set_title('Reference classified plastic-area fraction')
    for ax in axes:ax.set_xlabel('wmax/t');ax.set_ylabel('7-group weighted thickness fraction');ax.grid(alpha=.2)
    axes[1].legend(fontsize=8)
    fig.savefig(OUT/'mises_frozen_region_mismatch.png',dpi=180);plt.close(fig)
    return pd.DataFrame(results),pd.DataFrame(metrics),pd.DataFrame(summ)

if __name__=='__main__':run()

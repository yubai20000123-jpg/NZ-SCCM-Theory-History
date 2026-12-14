"""Mises --> Ap fixed once (pre-existing seven-group endpoint rule) --> 7-group independent A and D recondenstation.
No new plastic iterations, no numerical integration, no root solving at any loading point.
Outputs fully auditable stages and FEM comparisons.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import math, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE=Path(__file__).resolve().parent
OUT=BASE; OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(BASE))
from ap_reference_trial import (E, NU, FY, B, C, HH, GEOM, PRE, WTS, A_GEOM, B_GEOM,
    exact_elastic_strain, rms_quadratic, clipped_intervals, chord_second_moment, calculate)

x=np.array([1.,0.,0.]);
Sxx=float(np.sum(WTS)*(x@C@x))
Sxa=float(np.einsum('j,i,ik,jk->',WTS,x,C,A_GEOM))
Saa=float(np.einsum('j,ji,ik,jk->',WTS,A_GEOM,C,A_GEOM))
Sbb=float(np.einsum('j,ji,ik,jk->',WTS,B_GEOM,C,B_GEOM))
# one independent elastic check vs original analytic full field energy
K=5*E/2184
Sxx_exact=2*K*240; Sxa_exact=K*234; Saa_exact=2*K*231; Sbb_exact=24*K*40

CONSTS={'Sxx':Sxx,'Sxa':Sxa,'Saa':Saa,'Sbb':Sbb,'Sxx_exact':Sxx_exact,'Sxa_exact':Sxa_exact,'Saa_exact':Saa_exact,'Sbb_exact':Sbb_exact}
pd.DataFrame([CONSTS]).to_csv(OUT/'seven_group_vs_full_field_energy_constants.csv',index=False)


def seven_AD(bt,w,Ap=0.0):
    t=B/bt; A=t*w/4.; A0=t/60
    eta=HH**2*((A0+A)**2-(A0+Ap)**2)
    k=HH**2*t*(A-Ap)
    deta=2*HH**2*(A0+A)
    dk=HH**2*t
    eps=(Saa*eta*deta+Sbb*k*dk/12)/(Sxa*deta)
    # 7 explicit independent section N and M
    em=np.column_stack((-np.full(7,eps)+eta*A_GEOM[:,0],eta*A_GEOM[:,1],eta*A_GEOM[:,2]))
    nm=em@C # N/t per group
    mm=(k/12)*(B_GEOM@C)  # M/t² per group
    RA=deta*np.sum(WTS*np.einsum('ji,ji->j',A_GEOM,nm))
    RD=dk*np.sum(WTS*np.einsum('ji,ji->j',B_GEOM,mm))
    pressure=-np.sum(WTS*nm[:,0])
    U=.5*Sxx*eps**2-Sxa*eps*eta+.5*Saa*eta**2+(Sbb*k*k)/24
    # independent energy-based expressions
    RA2=deta*(-Sxa*eps+Saa*eta)
    RD2=dk*k*Sbb/12
    pressure2=Sxx*eps-Sxa*eta
    # seven group each A/D contribution to axial pressure
    Axp=(-nm[:,0]*WTS)
    # D's direct axial net force integrates to zero along thickness for symmetric no membrane bending coupling
    return dict(bt=bt,w=w,A=A,A0=A0,Ap=Ap,Ap_over_A=Ap/A if A>0 else 0.,eta=eta,k=k,
                eta_A=deta,k_A=dk,eps=eps,P=pressure,U=U,RA=RA,RD=RD,R=RA+RD,
                RA_formula=RA2,RD_formula=RD2,P_formula=pressure2,
                Pmembrane_geometry_term=-Sxa*eta,P_axial_strain_term=Sxx*eps,
                group_axial_pressures=Axp,group_N=nm,group_M=mm)


def build():
    fep=BASE/'six_plastic_reference_paths.csv'
    initial=pd.read_csv(fep)
    oldfem=pd.read_csv(BASE/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
    rows=[]; groups=[]; sumrows=[]; errs=[]; pts=[]
    for z in initial.itertuples(index=False):
        bt=int(z.bt);w=float(z.w)
        ret=seven_AD(bt,w,float(z.Ap)); ctrl=seven_AD(bt,w,0.)
        # strictly identical Ap as in prior run, no Mises reinference
        d={k:v for k,v in ret.items() if not isinstance(v,np.ndarray)}
        d.update(Ap_from_prior=float(z.Ap),P_prior_full_field=float(z.P),P_seven_elastic_no_Ap=float(ctrl['P']),
                 eps_prior_full_field=float(z.eps_elastic_ref),
                 rms_plastic_fraction_after_prior=float(z.rms_plastic_fraction_after),
                 rms_plastic_fraction_before=float(z.rms_plastic_fraction_before),
                 Lambda=float(z.Lambda))
        rows.append(d)
        for j in range(7):
            a=ret['group_N'][j];b=ret['group_M'][j]
            groups.append(dict(bt=bt,w=w,Ap=float(z.Ap),eps=ret['eps'],group=j+1,weight=WTS[j],
                              nx_over_t=a[0],ny_over_t=a[1],nxy_over_t=a[2],
                              mx_over_t2=b[0],my_over_t2=b[1],mxy_over_t2=b[2],
                              RA_x=ret['eta_A']*WTS[j]*A_GEOM[j,0]*a[0],
                              RA_y=ret['eta_A']*WTS[j]*A_GEOM[j,1]*a[1],
                              RA_s=ret['eta_A']*WTS[j]*A_GEOM[j,2]*a[2],
                              RD_x=ret['k_A']*WTS[j]*B_GEOM[j,0]*b[0],
                              RD_y=ret['k_A']*WTS[j]*B_GEOM[j,1]*b[1],
                              RD_s=ret['k_A']*WTS[j]*B_GEOM[j,2]*b[2]))
    paths=pd.DataFrame(rows)
    paths.to_csv(OUT/'six_seven_AD_Ap_paths.csv',index=False)
    pd.DataFrame(groups).to_csv(OUT/'seven_group_channel_NM_analytical_1884states.csv',index=False)

    for bt in [60,80,90,100,125,150]:
        sub=paths[paths.bt==bt].sort_values('w')
        arg=sub.P.to_numpy().argmax();m=sub.iloc[arg]
        yp=sub.P.to_numpy();wp=sub.w.to_numpy()
        posdiff=np.diff(yp);inc=bool(np.all(posdiff>=-1e-9))
        sumrows.append(dict(bt=bt,n=len(sub),model_peak_P=m.P,model_peak_w=m.w,model_last_P=yp[-1],
                            monotonic_increasing=inc,max_abs_R=float(sub.R.abs().max()),
                            Ap_decrease_steps=int((np.diff(sub.Ap)<-1e-10).sum()),
                            peak_eps=m.eps,peak_Ap=m.Ap,peak_Ap_ratio=m.Ap_over_A,
                            mean_abs_D_contrib=float(sub.RD.abs().mean()),
                            first_peak_index=int(arg)))
        for ar in (1,2,3):
            f=oldfem[(oldfem.bt==bt)&(oldfem.ar==ar)].sort_values('w_over_t')
            x=f.w_over_t.to_numpy();y=f.sigma_MPa.to_numpy()
            sel=(x>=wp[0])&(x<=wp[-1]);x=x[sel];y=y[sel]
            model=np.interp(x,wp,yp)
            peak_idx=int(np.argmax(y));peakw=float(x[peak_idx]);peakP=float(y[peak_idx]);
            def predict(w):return float(np.interp(w,wp,yp))
            def fem(w):return float(np.interp(w,x,y))
            pos={}
            for q in (0.,.25,.5):
                t=peakw+q
                pos[f'error_{q}t']=predict(t)-fem(t) if (t<=wp[-1] and t<=x[-1]) else np.nan
            post=(peakw+.5<=x[-1] and peakw+.5<=wp[-1])
            fSlope=(fem(peakw+.5)-fem(peakw+.25))/.25 if post else np.nan
            mSlope=(predict(peakw+.5)-predict(peakw+.25))/.25 if post else np.nan
            errs.append(dict(bt=bt,ar=ar,FEM_peak=peakP,FEM_peak_w=peakw,
                             P_at_FEM_peak=predict(peakw),peak_w_err_at_FEM=pos['error_0.0t'],
                             RMSE=float(np.sqrt(np.mean((model-y)**2))),MAE=float(np.mean(abs(model-y))),
                             observed_points=len(x),FEM_post_slope=fSlope,model_post_slope=mSlope,
                             model_peak_P=m.P,model_peak_w=m.w,**pos))
            for xx,yy,pp in zip(x,y,model):pts.append(dict(bt=bt,ar=ar,w_over_t=xx,FEM_P=yy,model_P=pp,error=pp-yy))
    pd.DataFrame(sumrows).to_csv(OUT/'summary_six.csv',index=False)
    pd.DataFrame(errs).to_csv(OUT/'FEM18_metrics.csv',index=False)
    pd.DataFrame(pts).to_csv(OUT/'FEM18_identical_displacement_errors.csv',index=False)
    fig,axs=plt.subplots(2,3,figsize=(15,8.6),layout='constrained')
    for ax,bt in zip(axs.flat,[60,80,90,100,125,150]):
        s=paths[paths.bt==bt]
        for ar,c in ((1,'#89a1be'),(2,'#182e41'),(3,'#bda185')):
            ff=oldfem[(oldfem.bt==bt)&(oldfem.ar==ar)]
            ax.plot(ff.w_over_t,ff.sigma_MPa,c=c,alpha=.88,lw=1.35,label=f'FEM AR={ar}')
        ax.plot(s.w,s.P,'-',color='#bf472f',lw=2.2,label='7-group A+D + Ap')
        ax.plot(s.w,s.P_prior_full_field,'--',color='#4c7b72',lw=1.5,label='exact-field energy + Ap')
        ax.plot(s.w,s.P_seven_elastic_no_Ap,':',color='#987c49',lw=1.35,label='7-group elastic, no Ap')
        xxmax=min(5.2,max(1.1,float(oldfem[oldfem.bt==bt].w_over_t.max())+.12))
        ax.set_xlim(0,xxmax)
        if len(s[s.w<=xxmax]): ax.set_ylim(bottom=min(-8,float(s[s.w<=xxmax].P.min())*.82))
        ax.set_xlabel(r'$w_{max}/t$');ax.set_ylabel('Mean axial compression (MPa)');ax.set_title(f'$b/t={bt}$')
        ax.grid(alpha=.21)
    axs[0,0].legend(fontsize=7.6,loc='best')
    fig.suptitle('Mises-frozen plastic reference Ap: actual seven-group A + D recondenstation',fontsize=14)
    fig.savefig(OUT/'six_FEM18_seven_AD_Ap.png',dpi=185);plt.close(fig)

    fig,axs=plt.subplots(2,3,figsize=(15,8),layout='constrained')
    for ax,bt in zip(axs.flat,[60,80,90,100,125,150]):
        s=paths[paths.bt==bt]
        ax.plot(s.w,s.RA,label='membrane virtual work $R_A$',color='#3779a4')
        ax.plot(s.w,s.RD,label='bending virtual work $R_D$',color='#d27940')
        ax.plot(s.w,s.R,label='balance residual',color='#1b1b1b',ls=':',lw=1.0)
        ax.set_title(f'$b/t={bt}$');ax.set_xlabel(r'$w_{max}/t$');ax.set_ylabel('Work gradient (MPa/mm)');ax.grid(alpha=.2)
    axs[0,0].legend(fontsize=7.5)
    fig.savefig(OUT/'six_AD_virtual_work_balance.png',dpi=170);plt.close(fig)
    return paths,pd.DataFrame(sumrows),pd.DataFrame(errs)

if __name__=='__main__':
 print(CONSTS)
 p,s,m=build()
 print('\nSUMMARY\n',s.to_string(index=False))
 print('\nAR2 ERRORS\n',m[m.ar==2][['bt','FEM_peak','FEM_peak_w','P_at_FEM_peak','RMSE','error_0.5t','model_post_slope','FEM_post_slope']].to_string(index=False))
 print('\nCHECK:\n',p[['R','RA','RD']].abs().max())

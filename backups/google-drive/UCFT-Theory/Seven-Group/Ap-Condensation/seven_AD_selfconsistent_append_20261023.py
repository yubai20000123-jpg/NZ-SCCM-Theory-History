"""Adds self-consistent seven-group ELASTIC predictor -> RMS Mises -> frozen Ap -> seven-group A+D.
Still one pass, fully explicit. Compares with inherited exact-field predictor Ap variant.
"""
import sys,math
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import seven_AD_Ap_recondense_20261023 as m
from ap_reference_trial import rms_quadratic,clipped_intervals,chord_second_moment,WTS,HH,B,FY
GEOM=m.GEOM


def Ap_from_seven_predictor(bt,w):
    t=B/bt; A=t*w/4
    z=m.seven_AD(bt,w,0)
    aa,bb,cc=rms_quadratic(z['eps'],z['eta'],z['k'])
    M2=0.; plast_fraction=0.;nint=0
    for j in range(7):
        ints=clipped_intervals(float(aa[j]),float(bb[j]),float(cc[j]))
        for lo,hi in ints:
            I2,I0,_,_=chord_second_moment(float(aa[j]),float(bb[j]),float(cc[j]),lo,hi)
            M2+=WTS[j]*I2
            plast_fraction+=WTS[j]*(hi-lo)
            nint+=1
    lam=12*M2
    return A*lam,lam,plast_fraction,nint


def compute():
    old=pd.read_csv(ROOT/'six_seven_AD_Ap_paths.csv')
    fem=pd.read_csv(ROOT/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
    series=[]; summary=[]; met=[]
    for z in old.itertuples(index=False):
        ap,lam,fyfrac,nint=Ap_from_seven_predictor(int(z.bt),float(z.w))
        pred=m.seven_AD(int(z.bt),float(z.w),ap)
        sec_ap=int(z.bt) # dummy avoid
        aa,bb,cc=rms_quadratic(pred['eps'],pred['eta'],pred['k'])
        frac_after=sum(WTS[j]*sum(hi-lo for lo,hi in clipped_intervals(float(aa[j]),float(bb[j]),float(cc[j]))) for j in range(7))
        maxQ=math.sqrt(max(float(max(aa*.25+np.abs(bb)*.5+cc)),0))
        row={k:v for k,v in pred.items() if not isinstance(v,np.ndarray)}
        row.update(Lambda=lam,yielded_before=fyfrac,yielded_after=frac_after,max_q_after=maxQ,
                   n_intervals=nint,prior_Ap=z.Ap,prior_P7=z.P,prior_P_full=z.P_prior_full_field,
                   P7_elastic=z.P_seven_elastic_no_Ap,eps7_predictor=m.seven_AD(int(z.bt),float(z.w),0)['eps'],
                   epsfull_predictor=m.exact_elastic_strain(B/int(z.bt),float(z.w)*B/int(z.bt)/4.,0)[0])
        series.append(row)
    out=pd.DataFrame(series)
    out.to_csv(ROOT/'six_strict7_predictor_Ap_recondensed_paths.csv',index=False)
    for bt in [60,80,90,100,125,150]:
        ss=out[out.bt==bt].sort_values('w');w=ss.w.to_numpy();p=ss.P.to_numpy();arg=p.argmax()
        summary.append(dict(bt=bt,n=len(ss),peak_P=p[arg],peak_w=w[arg],last_P=p[-1],
                            num_negative_steps=int(sum(np.diff(p)<-1e-8)),num_Ap_decreases=int(sum(np.diff(ss.Ap)<-1e-10)),
                            max_abs_R=ss.R.abs().max(),max_yield_after=ss.yielded_after.max(),
                            avg_yield_after=ss.yielded_after.mean()))
        for ar in (1,2,3):
            f=fem[(fem.bt==bt)&(fem.ar==ar)].sort_values('w_over_t');xx=f.w_over_t.to_numpy();yy=f.sigma_MPa.to_numpy();sel=(xx>=w.min())&(xx<=w.max());xx=xx[sel];yy=yy[sel]
            pf=float(yy.max());wf=float(xx[yy.argmax()]);
            def itp(q):return float(np.interp(q,w,p))
            def femitp(q):return float(np.interp(q,xx,yy))
            def err(q):return itp(wf+q)-femitp(wf+q) if wf+q<=xx.max() else np.nan
            aSlope=(itp(wf+.5)-itp(wf+.25))/.25 if wf+.5<=xx.max() else np.nan
            fSlope=(femitp(wf+.5)-femitp(wf+.25))/.25 if wf+.5<=xx.max() else np.nan
            met.append(dict(bt=bt,ar=ar,FEM_peak=pf,FEM_peak_w=wf,theory_P_at_FEM_peak=itp(wf),
                            theory_peak_P=p.max(),theory_peak_w=w[arg],error_peak=err(0),
                            error_post025=err(.25),error_post05=err(.5),theory_post_slope=aSlope,
                            FEM_post_slope=fSlope,RMSE=np.sqrt(np.mean((np.interp(xx,w,p)-yy)**2)),
                            n_obs=len(xx),Ap_ratio_at_FEM_peak=float(np.interp(wf,w,ss.Ap_over_A)),
                            yield_after_at_FEM_peak=float(np.interp(wf,w,ss.yielded_after)),
                            max_q_after_at_FEM_peak=float(np.interp(wf,w,ss.max_q_after))))
    summary=pd.DataFrame(summary);met=pd.DataFrame(met)
    summary.to_csv(ROOT/'strict7_summary_six.csv',index=False)
    met.to_csv(ROOT/'strict7_FEM18_metrics.csv',index=False)
    fig,axs=plt.subplots(2,3,figsize=(15,8.7),layout='constrained')
    for ax,bt in zip(axs.flat,[60,80,90,100,125,150]):
        ss=out[out.bt==bt]
        for ar,col in [(1,'#91adc1'),(2,'#213e53'),(3,'#bc9c7a')]:
            f=fem[(fem.bt==bt)&(fem.ar==ar)]
            ax.plot(f.w_over_t,f.sigma_MPa,lw=1.45,color=col,label=f'FEM AR={ar}')
        ax.plot(ss.w,ss.P,color='#ad322d',lw=2.2,label='consistent 7 -> Ap -> 7 A+D')
        ax.plot(ss.w,ss.prior_P7,color='#c8864e',lw=1.8,ls='--',label='original Ap -> 7 A+D')
        ax.plot(ss.w,ss.P7_elastic,color='#64856e',lw=1.5,ls=':',label='7 A+D without Ap')
        xmax=min(5.2,max(1.2,float(fem[fem.bt==bt].w_over_t.max())+.15))
        ax.set_xlim(0,xmax)
        ax.set_xlabel(r'$w_{max}/t$');ax.set_ylabel('Axial compression (MPa)')
        ax.set_title(f'$b/t={bt}$');ax.grid(alpha=.21)
    axs[0,0].legend(fontsize=7.2)
    fig.suptitle('Fully consistent 7-group predictor, Mises plastic reference, then A+D recondenstation',fontsize=13.5)
    fig.savefig(ROOT/'six_FEM18_strict7_vs_inherited_Ap.png',dpi=180);plt.close(fig)
    return out,summary,met

if __name__=='__main__':
 a,s,met=compute()
 print('RESULT FULL 7 PREDICTOR')
 print(s.to_string(index=False))
 print('AR2 PEAK AND POST')
 print(met[met.ar==2][['bt','FEM_peak','theory_P_at_FEM_peak','error_peak','RMSE','error_post05','theory_post_slope','FEM_post_slope','yield_after_at_FEM_peak']].to_string(index=False))

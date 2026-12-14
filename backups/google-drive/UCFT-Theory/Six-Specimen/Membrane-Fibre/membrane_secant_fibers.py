"""Frozen-capped-secant independent geometric membrane fiber transmission only.
Retain elastic thickness fully; use Mises capped secant fy/q for plastic thickness.
No change to baseline N, M, or any membrane-bending cross operator.
"""
import math
import numpy as np
import pandas as pd
from pathlib import Path
import base_thai_algebraic_trial as b
from independent_membrane_trial_extended import calculate, interpolate
O=Path(__file__).resolve().parent
Sg=b.Saa-b.Sxa*b.Sxa/b.Sxx
WAP=b.W_A-(b.Sxa/b.Sxx)*b.EX[None,:]
Kj=b.WTS*np.einsum('ji,ik,jk->j',WAP,b.C,WAP)

def secant(bt,w,theta):
    d=calculate(bt,w,'fiber_sec', 'fiber_cut',theta)
    t,A,A0,eta,k,deta,dk,eps0=b.parameters(bt,w)
    etac=4*math.pi**2/(12*(1-b.NU**2)*bt**2)
    c= (lambda r: (1+r-r*r)/2)(min(1.,math.sqrt(b.E*etac/b.FY)))
    s=np.maximum(0.,eta*np.abs(WAP[:,0])/etac-1.)
    g=s/(s+c)
    e=b.elastic_mises(bt,w,eps0)
    el=e['hi']-e['lo'];sec=np.copy(el)
    for j in range(7):
        def cap(z):
            q=math.sqrt(max(0.,e['alpha'][j]*z*z+e['beta'][j]*z+e['gamma'][j]))
            return min(1.,b.FY/q) if q>0 else 1.
        for l,r in ((-.5,e['lo'][j]),(e['hi'][j],.5)):
            dz=r-l
            if dz>1.e-12: sec[j]+=dz*(cap(l)+cap(r))/2.
    Ksec=float(Kj@(sec*g))
    dR_sec=-eta*deta*theta*Ksec
    changed_R=dR_sec-d['delta_R']
    changed_eps=-changed_R/d['L']
    d['P']+=d['P_eps_slope']*changed_eps
    d['eps']+=changed_eps
    d['delta_R']=dR_sec
    d['delta_eps']+=changed_eps
    d['R_residual']=d['L']*(d['eps']-d['eps_base'])+dR_sec
    d['loss']=theta*Ksec/Sg
    d['independent_K']=Sg
    d['effective_Ksec']=float(Kj@sec)
    d['secant_area_fraction']=float(np.dot(b.WTS,sec))
    d['model']='secant_F'+str(int(theta*100))
    d['valid']=bool(np.isfinite(d['eps']) and np.isfinite(d['P']) and 0<=d['eps']<=.035 and d['P']>=-1e-6)
    return d

if __name__=='__main__':
    F=pd.read_csv(O/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
    ws=np.linspace(.002,5.2,241)
    metrics=[];states=[]
    for bt in (60,80,90,100,125,150):
        fa=F[(F.bt==bt)&(F.ar==2)&(F.point_kind=='source_anchor')].sort_values('w_over_t');full=F[(F.bt==bt)&(F.ar==2)].sort_values('w_over_t')
        peak=float(fa.loc[fa.sigma_MPa.idxmax(),'w_over_t'])
        for theta in (.2,.4,.6,.8,1.):
            q=pd.DataFrame([secant(bt,float(w),theta) for w in ws]);states.extend(q.to_dict('records'))
            p=interpolate(q,fa.w_over_t.to_numpy());ok=np.isfinite(p);y=fa.sigma_MPa.to_numpy()
            at=lambda w:float(interpolate(q,np.array([w]))[0])
            pp=at(peak+.5);p25=at(peak+.25)
            metrics.append(dict(bt=bt,theta=theta,model='secant_F'+str(int(theta*100)),RMSE=float(np.sqrt(np.mean((p[ok]-y[ok])**2))) if ok.sum() else np.nan,
               n=int(ok.sum()),error_peak=at(peak)-y.max(),err_post=pp-float(np.interp(peak+.5,full.w_over_t,full.sigma_MPa)),
               slope=(pp-p25)/.25,peak_w=float(q.loc[q.P.idxmax(),'w'])))
        print('bt',bt,'done',flush=True)
    pd.DataFrame(states).to_csv(O/'仅独立膜削弱_截断弦线膜纤维完整数据.csv',index=False,encoding='utf-8-sig')
    m=pd.DataFrame(metrics);m.to_csv(O/'仅独立膜削弱_截断弦线膜纤维指标.csv',index=False,encoding='utf-8-sig')
    print(m.pivot(index='bt',columns='theta',values='RMSE').round(2).to_string())
    print(m.pivot(index='bt',columns='theta',values='slope').round(2).to_string())

"""Independent membrane compression-only vs absolute-value fiber loss.
Same fixed reference seven-group solver; modifying only orthogonal eta^2 membrane force.
"""
import sys, numpy as np,pandas as pd,math
from pathlib import Path
import base_thai_algebraic_trial as b
from independent_membrane_trial_extended import calculate,interpolate
O=Path(__file__).parent
alpha=b.Sxa/b.Sxx; ap=b.W_A-alpha*b.EX[None,:]
Kj=b.WTS*np.einsum('ji,ik,jk->j',ap,b.C,ap)
Sg=float(Kj.sum())

def calc(bt,w,theta,side):
    d=calculate(bt,w,'fib_abs','fiber_cut',theta)
    t,A,A0,eta,k,deta,dk,eps0=b.parameters(bt,w)
    etac=4*math.pi**2/(12*(1-b.NU**2)*bt**2)
    r=min(1.,math.sqrt(b.E*etac/b.FY)); c=(1+r-r*r)/2
    direction=(-ap[:,0] if side=='compression' else ap[:,0])
    g=np.maximum(0.,eta*np.maximum(0.,direction)/etac-1.)
    g=g/(g+c)
    dRnew=-eta*deta*theta*float(Kj@g)
    deps=-(dRnew-d['delta_R'])/d['L']
    d['eps']+=deps;d['P']+=d['P_eps_slope']*deps
    d['delta_eps']+=deps;d['delta_R']=dRnew;d['loss']=theta*float(Kj@g)/Sg
    d['R_residual']=d['L']*(d['eps']-d['eps_base'])+d['delta_R']
    d['valid']=bool(np.isfinite(d['eps']) and np.isfinite(d['P']) and 0<=d['eps']<=.035 and d['P']>=-1e-6)
    d['side']=side;d['theta']=theta;d['model']=side+str(theta)
    return d

if __name__=='__main__':
    F=pd.read_csv(O/'FEM_18_full_digitized_curves_and_anchor_identity.csv');ws=np.linspace(.002,5.2,241)
    rows=[];states=[]
    for bt in [60,80,90,100,125,150]:
        fa=F[(F.bt==bt)&(F.ar==2)&(F.point_kind=='source_anchor')].sort_values('w_over_t');fg=F[(F.bt==bt)&(F.ar==2)].sort_values('w_over_t');x=fa.w_over_t.to_numpy();y=fa.sigma_MPa.to_numpy();peak=float(x[np.argmax(y)])
        for side in ('compression','tension'):
            for theta in (.4,.6,.8,1.):
                q=pd.DataFrame([calc(bt,float(w),theta,side) for w in ws]);states.extend(q.to_dict('records'))
                pred=interpolate(q,x);ok=np.isfinite(pred)
                at=lambda w:float(interpolate(q,np.array([w]))[0])
                post=at(peak+.5);post25=at(peak+.25)
                rows.append(dict(bt=bt,side=side,theta=theta,RMSE=float(np.sqrt(np.mean((pred[ok]-y[ok])**2))),n=int(ok.sum()),err_peak=at(peak)-y.max(),err_post=post-float(np.interp(peak+.5,fg.w_over_t,fg.sigma_MPa)),slope=(post-post25)/.25,peak_w=float(q.loc[q.P.idxmax(),'w']),max_resid=float(q.loc[q.valid,'R_residual'].abs().max())))
        print(bt,flush=True)
    M=pd.DataFrame(rows)
    M.to_csv(O/'仅独立膜削弱_压缩与拉伸纤维_六件指标.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(states).to_csv(O/'仅独立膜削弱_压缩与拉伸纤维_全状态.csv',index=False,encoding='utf-8-sig')
    print(M[M.theta.isin([.6,1.])].round(3).to_string(index=False))

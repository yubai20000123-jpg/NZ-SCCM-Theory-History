# R16-B400 forensic diagnostic: preserves original C,U,V, lambda and elastic constitutive law
# Analytical Fourier integration; NO spatial quadrature for area integrals.
import sys,time
from pathlib import Path
sys.path.insert(0,'/mnt/data')
import r16_b400_stress_audit_v1 as a
import pandas as pd, numpy as np
from scipy.optimize import root
P=Path('/mnt/data')
df=pd.read_csv(P/'BH100_R16_B400_双稳定分支_高密度全分项.csv')

# Exact complex Fourier laminate stress and differential equilibrium

def state(branch,delta):
    sub=df[df.branch==branch]
    z=sub.iloc[(sub.Delta_mm-delta).abs().argmin()]
    q=z[['C_mm','U_mm','V_mm']].to_numpy(dtype=float)
    if branch=='CU':
        sol=root(lambda v:a.rf([v[0],v[1],0.],delta)[:2],q[:2],jac=lambda v:a.rh([v[0],v[1],0.],delta)[:2,:2],tol=1e-11)
        if np.linalg.norm(sol.fun)>1e-5: raise ValueError((delta,branch,sol.message))
        return sol.x[0],sol.x[1],0.
    sol=root(lambda v:a.rf(v,delta),q,jac=lambda v:a.rh(v,delta),tol=1e-11)
    if np.linalg.norm(sol.fun)>1e-5: raise ValueError((delta,branch,sol.message))
    return tuple(sol.x)

# Material midplane membrane stress (only, not bending). These are N/t (MPa).
def local_regions(part,d,c,u,v):
    E,nu,t,ext=a.param[part]
    if part=='UHPC':intervals=[(-.5,.5,(a.C0+c)*a.phi)]
    else:
        full=(a.C0+c)*a.phi
        local=a.add_amp(part,c,u,v)
        intervals=[(-.5,-ext,full),(-ext,ext,local),(ext,.5,full)]
    w0=a.C0*a.phi
    lv=a.lam(part,d,c,u,v)
    outputs=[]
    for left,right,w in intervals:
        ez,ex,g,kz,kx,kg=a.strain_part(w,d,lv)
        sz=E/(1-nu**2)*(ez+nu*ex)
        sx=E/(1-nu**2)*(ex+nu*ez)
        sh=E/(2*(1+nu))*g
        # membrane equilibrium in each layer, no explicit in-plane applied distributed tractions
        rz=sz.deriv('Z')+sh.deriv('X')
        rx=sx.deriv('X')+sh.deriv('Z')
        outputs.append((left,right,sz,sx,sh,rz,rx))
    return outputs

def integ(fun,part):
    return sum(a.integrate(obj,l,r) for l,r,*objs in local_regions(part,*state_now) for obj in [])

def calc(d,branch,part):
    c,u,v=state(branch,d)
    E,nu,t,ext=a.param[part]
    areas=0.0; nX=0.; sX2=0.;sZ2=0.;sh2=0.;rX2=0.;rZ2=0.;int_abs_sx=0.
    for l,r,sz,sx,sh,rz,rx in local_regions(part,d,c,u,v):
        areas+=a.B*a.L*(r-l)
        nX+=a.integrate(sx,l,r)
        sX2+=a.integrate(sx*sx,l,r)
        sZ2+=a.integrate(sz*sz,l,r)
        sh2+=a.integrate(sh*sh,l,r)
        rX2+=a.integrate(rx*rx,l,r)
        rZ2+=a.integrate(rz*rz,l,r)
    sigx=np.sqrt(max(sX2/areas,0));sigz=np.sqrt(max(sZ2/areas,0));sigt=np.sqrt(max(sh2/areas,0))
    resx=np.sqrt(max(rX2/areas,0));resz=np.sqrt(max(rZ2/areas,0))
    # Cross-check exact lambda condensation: <sigma_X> must be zero
    out={'branch':branch,'Delta_mm':d,'part':part,'C_mm':c,'U_mm':u,'V_mm':v,
        'avg_sigmaX_MPa':nX/areas,'rms_sigmaX_MPa':sigx,'rms_sigmaZ_MPa':sigz,'rms_tau_MPa':sigt,
        'rms_div_sigmaX_MPa_per_mm':resx,'rms_div_sigmaZ_MPa_per_mm':resz,
        'eq_X_scaled':(a.L/9)*resx/max(sigx,sigz,1.e-10),
        'eq_Z_scaled':(a.L/9)*resz/max(sigx,sigz,1.e-10),
        'stress_scale_MPa':max(sigx,sigz)}
    return out

if __name__=='__main__':
    import argparse
    x=argparse.ArgumentParser();x.add_argument('--quick',action='store_true');ns=x.parse_args()
    ds=[('CU',2.2),('CU',5.),('CUV',5.),('CU',9.935417),('CUV',9.447790),('CU',10.),('CUV',10.)]
    if ns.quick:ds=[('CU',5.),('CUV',5.)]
    rows=[]
    for branch,d in ds:
        for part in ['UHPC','TOP','BOTTOM']:
            start=time.time()
            val=calc(d,branch,part)
            rows.append(val)
            print(branch,d,part,'rms(sigmaX)',val['rms_sigmaX_MPa'],'meanX',val['avg_sigmaX_MPa'],'eqX',val['rms_div_sigmaX_MPa_per_mm'],'eqZ',val['rms_div_sigmaZ_MPa_per_mm'],'dimlessX',val['eq_X_scaled'],'time',round(time.time()-start,1),flush=True)
    pd.DataFrame(rows).to_csv(P/'R16_B400_BH100_三层膜力微分平衡残差_解析积分.csv',index=False)

def composite_balance(branch,d):
    # Sum each layer's membrane resultants N=t*sigma, exact Fourier over 7 subdomains.
    c,u,v=state(branch,d)
    cache={p:local_regions(p,d,c,u,v) for p in ['UHPC','TOP','BOTTOM']}
    cuts=[-.5,-.45,-.3375,0.,.3375,.45,.5]
    sxx=0.;szz=0.;sum_n2=0.;max_parts=[]
    for l,r in zip(cuts[:-1],cuts[1:]):
        x=.5*(l+r)
        sx=a.Fourier();sz=a.Fourier();sh=a.Fourier();
        for p,segments in cache.items():
            _,_,t,_=a.param[p]
            found=[obj for obj in segments if obj[0]-1e-9<=x<=obj[1]+1e-9]
            assert len(found)==1,(p,x,len(found))
            _,_,z,xcomp,ss,rz,rx=found[0]
            sx=sx+xcomp*t;sz=sz+z*t;sh=sh+ss*t
        divX=sx.deriv('X')+sh.deriv('Z')
        divZ=sz.deriv('Z')+sh.deriv('X')
        sxx+=a.integrate(divX*divX,l,r)
        szz+=a.integrate(divZ*divZ,l,r)
        sum_n2+=a.integrate(sz*sz+sx*sx+sh*sh,l,r)
    length=a.L/9
    rmsx=np.sqrt(sxx/(a.B*a.L));rmsz=np.sqrt(szz/(a.B*a.L));
    return {'branch':branch,'Delta_mm':d,'rms_composite_div_N_X_N_per_mm2':rmsx,
            'rms_composite_div_N_Z_N_per_mm2':rmsz,
            'rms_composite_N_N_per_mm':np.sqrt(sum_n2/(a.B*a.L)),
            'scaled_composite_X':length*rmsx/np.sqrt(sum_n2/(a.B*a.L)),
            'scaled_composite_Z':length*rmsz/np.sqrt(sum_n2/(a.B*a.L))}

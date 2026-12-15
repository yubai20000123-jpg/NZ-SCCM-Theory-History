"""BH100 R16 separable smooth double-ring profile vs smooth no-ring profile.
Uses exact analytic 1D polynomial-trig projection; then exact full spatial Fourier integration in original R16 energy,
original local modes, original ribs, 3 external unknowns, no material nonlinearity.
"""
import importlib.util
from pathlib import Path
import math,csv,time
import numpy as np
import mpmath as mp
import sympy as sp
from scipy.optimize import root
p=Path('/mnt/data');spec=importlib.util.spec_from_file_location('oldfold',p/'R16_B400_折板弹性闭合_有限傅里叶.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
mp.mp.dps=55
h=0.5;lam=(2+math.sqrt(2*math.pi**2-12))/8

def hermite(a,b,f0,f1,d0,d1,dd0,dd1):
    length=b-a
    A=np.zeros((6,6));R=np.array([f0,d0*length,dd0*length*length,f1,d1*length,dd1*length*length])
    for k in range(6):
        A[0,k]=1 if k==0 else 0
        A[1,k]=1 if k==1 else 0
        A[2,k]=2 if k==2 else 0
        A[3,k]=1;A[4,k]=k;A[5,k]=k*(k-1)
    base=np.linalg.solve(A,R)
    scaled=np.polynomial.Polynomial(base)(np.polynomial.Polynomial([-a/length,1/length]))
    return list(scaled.coef)

ringpieces=[(0,h,hermite(0,h,1,lam,0,-1,-math.pi**2/4,0)),(h,1,hermite(h,1,lam,0,-1,-2*lam,0,0))]
no_ring=[(0,1,[1,0,-1.2,0,.2])]

def integral_power(n,a,b,k):
    ka=mp.mpf(k);aa=mp.mpf(a);bb=mp.mpf(b)
    z=1j*ka
    p0=(mp.exp(z*bb)-mp.exp(z*aa))/z
    for power in range(1,n+1):
        p0=(bb**power*mp.exp(z*bb)-aa**power*mp.exp(z*aa))/z-power*p0/z
    return p0

def fourier_coeffs(pieces,N):
    vals=[]
    for m in range(N):
        k=mp.pi*(2*m+1)/2
        value=mp.mpf(0)
        for left,right,coeff in pieces:
            for j,c in enumerate(coeff):
                if abs(c)>1e-14:value+=mp.mpf(str(c))*mp.re(integral_power(j,left,right,k))
        vals.append(float(2*value))
    vals=np.array(vals)
    return vals/np.sum(vals),vals

def shape(pieces,N):
    aa,_=fourier_coeffs(pieces,N)
    out=old.zF
    for i,ci in enumerate(aa):
        for j,cj in enumerate(aa):
            out=out+ci*cj*(-1)**j*old.caxis(2*i+1,'X')*old.saxis(2*j+1,'Z')
    return out,aa

def force_model(chi):
    t0=time.monotonic()
    vals=old.fourier_area_integrals(chi)
    print('integrated',len(vals),'monomials','time',round(time.monotonic()-t0,1),'sec',flush=True)
    D,C,U,V=sp.symbols('D C U V',real=True);variables=(D,C,U,V)
    expr=sum(sp.Float(v,16)*D**k[0]*C**k[1]*U**k[2]*V**k[3] for k,v in vals.items() if abs(v)>1e-17)
    args=variables
    fn=sp.lambdify(args,sp.Matrix([sp.diff(expr,q) for q in (C,U,V)]),'numpy',cse=True)
    js=sp.lambdify(args,sp.hessian(expr,(C,U,V)),'numpy',cse=True)
    pn=sp.lambdify(args,sp.diff(expr,D)/1000,'numpy',cse=True)
    def f(d,x):return np.asarray(fn(d,*x),float).reshape(3)
    def J(d,x):return np.asarray(js(d,*x),float).reshape(3,3)
    def P(d,x):return float(pn(d,*x))
    return f,J,P,vals

def solve_all(tag,chi,aa,ds):
    f,J,P,coeff=force_model(chi)
    ref={5:(17.619157,1.712832,1.846874),10:(27.638737,2.762819,3.009072),20:(43.659961,4.100893,4.475109),30:(56.4248,5.0,5.45)}
    out=[]
    for branch in ('CUV','CU'):
        last=np.array(ref[5] if branch=='CUV' else [22.931652,1.529417,0.])
        for d in (ds if branch=='CUV' else ds[:min(len(ds),5)]):
            idx=[0,1,2] if branch=='CUV' else [0,1]
            def X(y):return np.array([y[0],y[1],y[2] if branch=='CUV' else 0.])
            def fun(y):return f(d,X(y))[idx]
            def jac(y):return J(d,X(y))[np.ix_(idx,idx)]
            trials=[last[idx],np.array(ref.get(d,ref[5]))[idx],np.array(ref[5])[idx]]
            got=[]
            for yy in trials:
                sol=root(fun,yy,jac=jac,tol=1e-11)
                state=X(sol.x);res=np.linalg.norm(f(d,state)[idx]);eig=np.linalg.eigvalsh(jac(sol.x))[0]
                if res<1e-7 and np.all(state>=-1e-7) and eig>1e-6 and (branch=='CUV' or f(d,state)[2]>=-1e-6):
                    got.append((np.linalg.norm(state-last),state,res,eig))
            if not got:
                print('MISS',tag,branch,d,flush=True);continue
            _,state,res,eig=min(got,key=lambda y:y[0]);last=state
            r=dict(model=tag,branch=branch,Delta_mm=d,C_mm=state[0],U_mm=state[1],V_mm=state[2],P_MN=P(d,state),residual_kN=res,minHess_eigen=eig,RV_kN=f(d,state)[2])
            out.append(r)
            print(tag,branch,d,tuple(np.round(state,5)),'P',round(r['P_MN'],5),'res',res,flush=True)
    return out,coeff

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--n',type=int,default=3);a.add_argument('--which',choices=('ring','plain','all'),default='all');args=a.parse_args()
    allrows=[]
    for name,pieces in [('单带曲率无内环',no_ring),('双环连续耦合',ringpieces)]:
        if args.which=='ring' and name!='双环连续耦合':continue
        if args.which=='plain' and name!='单带曲率无内环':continue
        chi,aa=shape(pieces,args.n)
        print('START',name,'n',args.n,'shape',aa,'Fcenter',sum(aa),'Fmid',sum(aa[m]*math.cos((2*m+1)*math.pi/4) for m in range(args.n)), 'harmonic_terms',len(chi.d),flush=True)
        rows,coeff=solve_all(name,chi,aa,[5,7.5,10,12.5,15,20,25,30])
        allrows.extend(rows)
        import pandas as pd
        pd.DataFrame(rows).to_csv(p/f'R16_双环乘积_{name}_{args.n}模_三元平衡.csv',index=False)
        pd.DataFrame([{'monomial':str(k),'energy_kNmm_coeff':v} for k,v in coeff.items()]).to_csv(p/f'R16_双环乘积_{name}_{args.n}模_完整解析能量.csv',index=False)
    import pandas as pd
    pd.DataFrame(allrows).to_csv(p/f'R16_双环乘积_两候选_{args.n}模_全根支.csv',index=False)

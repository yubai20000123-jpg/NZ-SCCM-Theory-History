"""2-global modes p=1,2; same continuous UHPC and single local steel mode m,n.
Initial global imperfection is ONLY p=1. Orthogonal expansion integrated EXACTLY via finite Fourier.
"""
import sys
sys.path.insert(0,'/mnt/data')
from ucft_elastic_geometric_solver import ax,si,co,add,mul,sc,deriv,integral_pair,mom,E_s,nu_s,t_s,E_c,nu_c,t_c,q0,szs,names,widths
from scipy.optimize import minimize
import numpy as np,pandas as pd
from math import pi
from pathlib import Path
OUT=Path('/mnt/data')
D=9; N=19
# q = [u1,u2,v0,v1,v2,w1,w2,ap,am]
# h=[eps,q...,w1²,w1w2,w2²,w1ap,w1am,w2ap,w2am,ap²,am²]
def coeffs(a,b,m=3,n=1,gamma=10):
    sx=pi/a;sy=pi/b
    def xloc(mm):
        f=si(1);c=co(2*mm);o=dict(f)
        for k,v in f.items():
            for j,w in c.items():o[k+j]=o.get(k+j,0j)-v*w
        return {k:v for k,v in o.items() if abs(v)>1e-14}
    phi=[ax(si(p),si(1)) for p in [1,2]]
    psi=ax(xloc(m),xloc(n))
    def pack(f):
        dx=deriv(f,0,sx);dy=deriv(f,1,sy)
        return [f,dx,dy,deriv(dx,0,sx),deriv(dy,1,sy),deriv(dx,1,sy)]
    ph=[pack(f) for f in phi];ps=pack(psi)
    ub=[pack(ax(si(2*p),si(1))) for p in [1,2]]
    vb=[pack(ax(si(p),si(2))) for p in [1,2]]
    ONE={(0,0):1.}
    def strains(s):
        B=[[{} for _ in range(N)] for _ in range(3)]
        def put(i,j,f,alpha=1):B[i][j]=add(B[i][j],sc(f,alpha))
        put(0,0,ONE,-1)
        for idx,u in [(1,ub[0]),(2,ub[1])]:
            put(0,idx,u[1],b);put(2,idx,u[2],b)
        put(1,3,ONE)
        for idx,v in [(4,vb[0]),(5,vb[1])]:
            put(1,idx,v[2],b);put(2,idx,v[1],b)
        # global G nonlinear: linear W_i via initial φ1 only, quadratic global-global
        for i,gg in enumerate(ph):
            wi=6+i
            for component in [0,1]:
                d=1+component
                put(component,wi,mul(ph[0][d],gg[d]),b*b*q0)
            put(2,wi,add(mul(ph[0][1],gg[2]),mul(gg[1],ph[0][2])),b*b*q0)
            # centroid global bending at each layer
            if s:
                z=s*szs
                for comp,field in enumerate(gg[3:]):put(comp,wi,field,(-b*z if comp<2 else -2*b*z))
        # quadratic w1², w1w2,w2²
        for idx,(i,j,factor) in enumerate([(0,0,.5),(0,1,1.),(1,1,.5)]):
            mi=10+idx
            for comp in [0,1]:
                d=comp+1
                put(comp,mi,mul(ph[i][d],ph[j][d]),b*b*factor)
            if i==j:
                put(2,mi,mul(ph[i][1],ph[i][2]),b*b)
            else:
                put(2,mi,add(mul(ph[i][1],ph[j][2]),mul(ph[j][1],ph[i][2])),b*b)
        if s:
            ai=8 if s>0 else 9
            put(0,ai,mul(ph[0][1],ps[1]),s*b*b*q0)
            put(1,ai,mul(ph[0][2],ps[2]),s*b*b*q0)
            put(2,ai,add(mul(ph[0][1],ps[2]),mul(ph[0][2],ps[1])),s*b*b*q0)
            for i in [0,1]:
                mi=13+2*i+(0 if s>0 else 1)
                put(0,mi,mul(ph[i][1],ps[1]),s*b*b)
                put(1,mi,mul(ph[i][2],ps[2]),s*b*b)
                put(2,mi,add(mul(ph[i][1],ps[2]),mul(ph[i][2],ps[1])),s*b*b)
            mi=17 if s>0 else 18
            put(0,mi,mul(ps[1],ps[1]),b*b/2)
            put(1,mi,mul(ps[2],ps[2]),b*b/2)
            put(2,mi,mul(ps[1],ps[2]),b*b)
        return B
    def bend(s):
        B=[[{} for _ in range(N)] for _ in range(3)]
        for i in [0,1]:
            for comp,field in enumerate(ph[i][3:]):B[comp][6+i]=sc(field,-b if comp<2 else -2*b)
        if s:
            for comp,field in enumerate(ps[3:]):B[comp][8 if s>0 else 9]=sc(field,(-s*b if comp<2 else -2*s*b))
        return B
    def matQ(E,nu):return E/(1-nu**2)*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]])
    K=np.zeros((N,N)); layers=[]
    for s,E,nu,t in [(0,E_c,nu_c,t_c),(1,E_s,nu_s,t_s),(-1,E_s,nu_s,t_s)]:
        S=strains(s);B=bend(s);Q=matQ(E,nu);L=np.zeros_like(K)
        for i in range(3):
            for j in range(3):
                if Q[i,j]==0:continue
                for k in range(N):
                    if not S[i][k] and not B[i][k]:continue
                    for l in range(N):
                        if S[i][k] and S[j][l]:L[k,l]+=t*Q[i,j]*integral_pair(S[i][k],S[j][l],a,b)
                        if B[i][k] and B[j][l]:L[k,l]+=t**3/12*Q[i,j]*integral_pair(B[i][k],B[j][l],a,b)
        K+=L;layers.append(L)
    Ds=E_s*t_s**3/(12*(1-nu_s**2));c=gamma*pi**4*Ds/b**3
    f=xloc(m)
    IX=(a/pi)*sum(v*w*mom(k+r) for k,v in f.items() for r,w in f.items()).real
    fact=(1-np.cos(n*pi))**2
    for ai in [8,9]:K[ai,ai]+=(b**2)*c*IX*fact
    K=(K+K.T)/2
    return K,layers

def hfun(e,q):
    u1,u2,v0,v1,v2,w1,w2,ap,am=q
    return np.array([e,*q,w1*w1,w1*w2,w2*w2,w1*ap,w1*am,w2*ap,w2*am,ap*ap,am*am])
def jac(q):
    u1,u2,v0,v1,v2,w1,w2,ap,am=q
    J=np.zeros((N,D));
    for i in range(D):J[i+1,i]=1.
    J[10,5]=2*w1
    J[11,5]=w2; J[11,6]=w1
    J[12,6]=2*w2
    J[13,5]=ap;J[13,7]=w1
    J[14,5]=am;J[14,8]=w1
    J[15,6]=ap;J[15,7]=w2
    J[16,6]=am;J[16,8]=w2
    J[17,7]=2*ap;J[18,8]=2*am
    return J

def solve(K,eps,initial=None):
    if initial is None:initial=np.zeros(D)
    scales=np.array([.001,.001,.001,.001,.001,.01,.01,.01,.01])
    # allow w2 negative, all local A nonnegative
    bounds=[(None,None)]*6+[(None,None),(0,None),(0,None)]
    # w1 is also allowed negative; only initial W0 belongs to p=1
    Fnorm=K[0,0]*max(eps*eps,1e-8)
    def calc(t):
        q=t*scales;h=hfun(eps,q);v=K@h
        return .5*h@v/Fnorm,(jac(q).T@v)*scales/Fnorm
    seeds=[initial,np.zeros(D)]
    for w in [-.02,.0,.01,.03]:
        for w2 in [-.02,.02]:
            x=np.zeros(D);x[5]=w;x[6]=w2;seeds.append(x)
    for ap,am in [(0,.01),(.01,0),(.01,.01)]:
        x=np.zeros(D);x[7]=ap;x[8]=am;seeds.append(x)
    results=[]
    for x in seeds:
        sol=minimize(calc,x/scales,method='L-BFGS-B',jac=True,bounds=bounds,options={'ftol':1e-14,'gtol':1e-10,'maxiter':1200,'maxls':70});sol.x*=scales
        results.append(sol)
    return min(results,key=lambda r:.5*hfun(eps,r.x)@K@hfun(eps,r.x))

if __name__=='__main__':
    for name,b in zip(names,widths):
        K,layers=coeffs(2*b,b,3,1,10)
        eps=.001723300971
        res=solve(K,eps)
        h=hfun(eps,res.x);f=.5*h@K@h
        P=(K@h)[0]/(2*b)/1e6
        grad=jac(res.x).T@K@h
        print(name,'P',round(P,4),'E',round(f/1e6,4),'W1,W2,Ap,Am',np.round(res.x[[5,6,7,8]]*b,3),'grad',np.round(grad,2),flush=True)

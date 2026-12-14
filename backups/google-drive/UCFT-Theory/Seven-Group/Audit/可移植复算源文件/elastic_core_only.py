"""Exact-test finite end-point-only reduction of seven RMS states.
Two variants:
  slice: remove ALL stresses where RMS Mises>fy, integrate retained representative elastic stress ONLY.
  scale: decrease exact continuum elastic membrane/bending generalized stiffness by retained
         thickness 0th/2nd moments; no cross membrane/bending material coupling.
Neither is steel perfect-plastic constitutive physics; stress vanishes instantaneously at exceedance.
"""
import numpy as np, math, csv
from pathlib import Path
from scipy.optimize import brentq
ROOT=Path(__file__).resolve().parent
E=206000.;NU=.3;FY=235.;B=150.;G=E/(2*(1+NU));h=2*np.pi/B
C=np.array([[E/(1-NU**2),NU*E/(1-NU**2),0.],[NU*E/(1-NU**2),E/(1-NU**2),0.],[0.,0.,G]])
H=np.array([[1.,-.5,0.],[-.5,1.,0.],[0.,0.,3.]])
geom=pd=None
import pandas as pd
nd=pd.read_csv(str(ROOT/'steel7_multiaxial_precomputed_geometry_nodes.csv'))
nd=nd[nd.K==7].copy()
a=nd[['ex_eta','ey_eta','ga_eta']].to_numpy();b=nd[['ex_k','ey_k','ga_k']].to_numpy();wts=nd.weight.to_numpy()
assert len(wts)==7
pre=pd.read_csv(ROOT/'green_AD_covariance_precomputed_7.csv')
V=pre[['Vaa_Mises','Vab_Mises','Vbb_Mises']].to_numpy()
err=pre[['mean_diff_'+str(i) for i in range(6)]].to_numpy()

def mquad(x,y):return np.einsum('ji,ik,jk->j',x,H,y)

def core_interval(aa,bb,cc):
    """All q_eff²<=fy² intervals, quadratic convex. Return lb,ub of surviving elastic region."""
    lo=np.empty(len(aa)); hi=np.empty(len(aa));
    for i,(A,B,C0) in enumerate(zip(aa,bb,cc)):
        if A<1e-13:
            if abs(B)<1e-13:
                l,r=(-.5,.5) if C0<=FY*FY else (0.,0.)
            else:
                cut=(FY*FY-C0)/B
                if B>0:l,r=-.5,min(.5,cut)
                else:l,r=max(-.5,cut),.5
                l=max(-.5,min(.5,l));r=max(-.5,min(.5,r))
                if r<l:l=r=0.
        else:
            d=B*B-4*A*(C0-FY*FY)
            if d<0:l=r=0.
            else:
                v=np.sqrt(max(0,d));l=max(-.5,(-B-v)/(2*A));r=min(.5,(-B+v)/(2*A));
                if r<l:l=r=0.
        lo[i]=l;hi[i]=r
    return lo,hi

def parts(bt,w,eps,variant='slice',details=False):
    t=B/bt;A=w*t/4;A0=t/60
    eta=h*h*(2*A0*A+A*A);k=A*t*h*h; dep=2*h*h*(A0+A);dk=t*h*h
    emid=np.column_stack((-np.full(7,eps)+eta*a[:,0],eta*a[:,1],eta*a[:,2]))
    s0=emid@C;s1=(k*b)@C
    dm0=(eta*err[:,:3])@C;dm1=(k*err[:,3:])@C
    aa=mquad(s1,s1)+2*mquad(s1,dm1)+k*k*V[:,2]
    bb=2*(mquad(s0,s1)+mquad(s0,dm1)+mquad(s1,dm0)+eta*k*V[:,1])
    cc=mquad(s0,s0)+2*mquad(s0,dm0)+eta*eta*V[:,0]
    lo,hi=core_interval(aa,bb,cc)
    I0=hi-lo;I1=(hi*hi-lo*lo)/2;I2=(hi**3-lo**3)/3
    fA=float(np.dot(wts,I0)); fD=float(np.dot(wts,12*I2))
    if variant=='slice':
        n=s0*I0[:,None]+s1*I1[:,None]
        m=s0*I1[:,None]+s1*I2[:,None]
        Ra=dep*np.einsum('j,ji,ji->',wts,a,n)
        Rd=dk*np.einsum('j,ji,ji->',wts,b,m)
        P=-float(np.dot(wts,n[:,0]))
    elif variant=='scale':
        c=5*E/2184
        Ra=c*(-234*eps+462*eta)*dep*fA
        Rd=c*80*k*dk*fD
        P=c*(480*eps-234*eta)*fA
    else:raise ValueError(variant)
    r=Ra+Rd
    d={'bt':bt,'w':w,'eps':eps,'variant':variant,'P':P,'R':r,'mem_R':Ra,'bend_R':Rd,
       'elastic_fraction':fA,'bending_second_moment_fraction':fD,
       'fully_yielded_weight':float(np.dot(wts,I0<1e-12)),
       'min_elastic_core':float(np.min(I0)), 'max_elastic_core':float(np.max(I0))}
    if details:d.update(dict(I0=I0,I1=I1,I2=I2,lo=lo,hi=hi,s0=s0,s1=s1,aa=aa,bb=bb,cc=cc,eta=eta,k=k))
    return d

def allroots(bt,w,variant,maxeps=.035,prev=None,ngrid=130):
    # Scan then verify residual at root; zero stress everywhere creates spurious continuum R=0.
    egrid=np.r_[np.linspace(0,.005,ngrid),np.linspace(.00501,maxeps,ngrid)]
    if prev is not None:
        egrid=np.unique(np.r_[egrid,np.linspace(max(0,prev-.0005),min(maxeps,prev+.0005),121)])
    y=np.array([parts(bt,w,e,variant)['R'] for e in egrid]);roots=[]
    for i in range(len(egrid)-1):
        if y[i]*y[i+1]<0:
            e=brentq(lambda e: parts(bt,w,e,variant)['R'],egrid[i],egrid[i+1],xtol=1e-13,maxiter=80)
            z=parts(bt,w,e,variant)
            if abs(z['R'])<1e-7 and z['elastic_fraction']>1e-5 and all(abs(e-k)>1e-8 for k in roots):roots.append(e)
        if abs(y[i])<1e-10 and parts(bt,w,egrid[i],variant)['elastic_fraction']>1e-5:
            e=float(egrid[i]);
            if all(abs(e-k)>1e-8 for k in roots):roots.append(e)
    return sorted(roots)

def solve_curve(bt,variant,wgrid,ngrid=135):
    out=[];prev=None; stopped='complete'
    for w in wgrid:
        rt=allroots(bt,float(w),variant,prev=prev,ngrid=ngrid)
        if not rt:
            stopped=f'no_nontrivial_root_{w:.5f}'
            break
        e= min(rt) if prev is None else min(rt,key=lambda z:abs(z-prev))
        d=parts(bt,float(w),e,variant);d['root_count']=len(rt);d['jump_eps']=0 if prev is None else e-prev
        out.append(d);prev=e
    return out,stopped

if __name__=='__main__':
    ws=np.linspace(.02,4,81)
    allrows=[];sm=[]
    for var in ('slice','scale'):
        for bt in (60,80,90,100,125,150):
            curve,end=solve_curve(bt,var,ws)
            allrows+=curve
            if curve:
                pk=max(curve,key=lambda r:r['P']);last=curve[-1]
                s=dict(variant=var,bt=bt,points=len(curve),peak_P=pk['P'],peak_w=pk['w'],last_P=last['P'],last_w=last['w'],last_elastic_frac=last['elastic_fraction'],last_bending_frac=last['bending_second_moment_fraction'],stop_reason=end,maxR=max(abs(r['R']) for r in curve),num_multiroot=sum(r['root_count']>1 for r in curve))
            else:s=dict(variant=var,bt=bt,points=0,stop_reason=end)
            print(s,flush=True);sm.append(s)
    pd.DataFrame(allrows).to_csv(ROOT/'elastic_only_paths.csv',index=False)
    pd.DataFrame(sm).to_csv(ROOT/'summary.csv',index=False)

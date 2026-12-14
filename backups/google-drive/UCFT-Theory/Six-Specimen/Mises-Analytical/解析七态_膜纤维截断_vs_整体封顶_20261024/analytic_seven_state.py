"""Exact Fourier/trigonometric moments -> seven deterministic analytical cubature states
-> Mises endpoint chord and purple signed membrane-force cap -> fixed 3-state quadratic.

No spatial quadrature, clustering, numerical equilibrium solver or fitting to FEM.
The 7 moment-matching nodes are a NONUNIQUE cubature surrogate, not physical spatial points.
"""
from pathlib import Path
import numpy as np
from math import pi, sqrt, isfinite
from functools import lru_cache
import csv

DIR=Path(__file__).resolve().parent
mom=np.load(DIR/'解析矩_numpy.npz')
MU=mom['mu'];CV=mom['cov'];RAW=mom['raw']
E=206000.;NU=.3;FY=235.;B=150.;h=2*pi/B
C=np.array([[E/(1-NU**2),NU*E/(1-NU**2),0],
            [NU*E/(1-NU**2),E/(1-NU**2),0],
            [0,0,E/(2*(1+NU))]])
H=np.array([[1.,-.5,0],[-.5,1.,0],[0,0,3.]])
EX=np.array([1.,0,0.]);CX=C[:,0];N=7
CAP_MODE="purple" # none | purple | hard_two_sided | hard_positive
Sxa=float(MU[:3]@CX)
Sxx=float(C[0,0]);Saa=float(np.sum(C*RAW[:3,:3]));Sbb=float(np.sum(C*RAW[3:,3:]))
# Helmert basis of zero-mean 7-dimensional vectors: columns orthonormal.
helmert=np.zeros((N,N-1))
for j in range(N-1):
    k=j+1;s=sqrt(k*(k+1));helmert[:k,j]=1/s;helmert[k,j]=-k/s
assert np.allclose(helmert.T@helmert,np.eye(N-1))
# FIXED 7 representative vectors matching the first 2 moments EXACTLY.
# 7 equally weighted points: z=mu+sqrt(7)*H@chol(cov).T
L=np.linalg.cholesky(CV)
FEATURE=MU[None,:]+sqrt(N)*helmert@L.T
WEIGHT=np.full(N,1/N)
assert np.max(np.abs(FEATURE.mean(axis=0)-MU))<1e-12
assert np.max(np.abs(FEATURE.T@FEATURE/N-RAW))<1e-12
A=FEATURE[:,:3];CC=FEATURE[:,3:];ALPHA=Sxa/Sxx
AP=A-np.array([ALPHA,0,0])[None,:]

def geom(bt,u):
    t=B/bt;aw=u*t/4;A0=t/60
    eta=h*h*(2*A0*aw+aw*aw);k=h*h*t*aw
    etaA=2*h*h*(A0+aw);kA=h*h*t
    eps0=(Saa*eta*etaA+Sbb*k*kA/12)/(Sxa*etaA) if etaA else 0
    ec=4*pi*pi/(12*(1-NU*NU)*bt*bt)
    g=np.maximum(0,1-ec/np.maximum(eta*np.abs(AP[:,0]),1e-99)) if eta>0 else np.zeros(N)
    return eta,k,etaA,kA,eps0,g

def core_intervals(alpha,beta,gamma):
    lo=np.empty(N);hi=np.empty(N)
    for j in range(N):
        a=float(alpha[j]);bb=float(beta[j]);cc=float(gamma[j])-FY**2
        if a<=1e-13:
            if abs(bb)<1e-13:
                l,r=(-.5,.5) if cc<=0 else (0.,0.)
            else:
                cut=-cc/bb
                l,r=(-.5,min(.5,cut)) if bb>0 else (max(-.5,cut),.5)
                l=max(-.5,min(.5,l));r=max(-.5,min(.5,r))
                if r<l:l=r=0
        else:
            disc=bb*bb-4*a*cc
            if disc<0:l=r=0.
            else:
                sq=sqrt(max(disc,0.));l=max(-.5,(-bb-sq)/(2*a));r=min(.5,(-bb+sq)/(2*a))
                if r<l:l=r=0.
        if r-l<1e-12:
            v=np.clip(-beta[j]/(2*max(alpha[j],1e-12)),-.5,.5)
            l=r=v
        lo[j]=l;hi[j]=r
    return lo,hi

def integrate_fiber_clip(v0,v1,d0,d1,crit,mode):
    """Exact interval integral of hard-capped piecewise linear generalized membrane fiber,
    with consistent derivative for a *fixed elastic/plastic partition*.
    v0,v1 are weighted Q(ξ) at the segment endpoints; d0,d1 its eps-derivative.
    Each affine segment may split at up to two saturation crossings; no spatial quadrature.
    """
    cuts=[0.,1.]
    if abs(v1-v0)>1e-15:
        for y in ((-crit,crit) if mode=='fiber_two_sided' else (crit,)):
            x=(y-v0)/(v1-v0)
            if 1.e-14 <x<1.-1.e-14:cuts.append(float(x))
    cuts=sorted(set(cuts)); qlim=0.;dlim=0.
    for left,right in zip(cuts[:-1],cuts[1:]):
        t=(left+right)/2
        v=v0+(v1-v0)*t
        if mode=='fiber_two_sided':sat=(-crit<=v<=crit)
        else:sat=(v<=crit)
        def getc(x):
            z=v0+(v1-v0)*x
            return np.clip(z,-crit,crit) if mode=='fiber_two_sided' else min(z,crit)
        qlim+=(right-left)*(getc(left)+getc(right))/2
        if sat:
            dl=d0+(d1-d0)*left;dr=d0+(d1-d0)*right
            dlim+=(right-left)*(dl+dr)/2
    return qlim,dlim

def material(bt,u,ep):
    eta,k,etaA,kA,eps0,g=geom(bt,u)
    em=np.column_stack((-np.full(N,ep)+eta*A[:,0],eta*A[:,1],eta*A[:,2]))
    s0=em@C;s1=(k*CC)@C
    mq=lambda x,y:np.einsum('ji,ik,jk->j',x,H,y)
    al=mq(s1,s1);be=2*mq(s0,s1);ga=mq(s0,s0)
    lo,hi=core_intervals(al,be,ga)
    I0=hi-lo;I1=(hi*hi-lo*lo)/2;I2=(hi**3-lo**3)/3
    ne=s0*I0[:,None]+s1*I1[:,None]
    me=s0*I1[:,None]+s1*I2[:,None]
    pn=np.zeros((N,3));pm=pn.copy();dpn=pn.copy();dpm=pn.copy()
    def endpoint(j,z):
        ss=s0[j]+z*s1[j]
        qq=sqrt(max(0.,float(al[j]*z*z+be[j]*z+ga[j])))
        if qq<1e-14:return ss,-CX
        cap=FY/qq
        qqde=-float(CX@H@ss)/qq
        return cap*ss,cap*(-CX-ss*qqde/qq)
    for j in range(N):
        for l,r in ((-.5,float(lo[j])),(float(hi[j]),.5)):
            if r-l<1e-14:continue
            sleft,dleft=endpoint(j,l);sright,dright=endpoint(j,r)
            pn[j]+=(r-l)*(sleft+sright)/2
            dpn[j]+=(r-l)*(dleft+dright)/2
            pm[j]+=(r-l)*((2*l+r)*sleft+(l+2*r)*sright)/6
            dpm[j]+=(r-l)*((2*l+r)*dleft+(l+2*r)*dright)/6
    Nm=ne+pn;Mm=me+pm
    DN=-I0[:,None]*CX[None,:]+dpn;DM=-I1[:,None]*CX[None,:]+dpm
    q=WEIGHT*np.einsum('ji,ji->j',AP,Nm)
    dq=WEIGHT*np.einsum('ji,ji->j',AP,DN)
    # exact bending stiffness is already recovered by analytic moment contraction:
    extra=0.
    RA=etaA*float(np.einsum('j,ji,ji->',WEIGHT,A,Nm));RD=kA*float(np.einsum('j,ji,ji->',WEIGHT,CC,Mm))
    Le=etaA*float(np.einsum('j,ji,ji->',WEIGHT,A,DN))+kA*float(np.einsum('j,ji,ji->',WEIGHT,CC,DM))
    # CAP applied AFTER reconstructing the FULL Mises-chord membrane N.
    # Define the local elastic critical geometrical membrane amplitude, eta_cr,
    # independently of current plastic chord. This test adds NO tuned coefficient.
    eta_cr=4*np.pi*np.pi/(12*(1-NU*NU)*bt*bt)/np.maximum(np.abs(AP[:,0]),1.e-99)
    elastic_K=WEIGHT*np.einsum('ji,ik,jk->j',AP,C,AP)
    Qcrit=elastic_K*eta_cr
    if CAP_MODE=="none":
        removed=q*0.0; removed_prime=dq*0.0
    elif CAP_MODE=="purple":
        removed=g*q; removed_prime=g*dq
    elif CAP_MODE=="hard_two_sided":
        removed=q-np.clip(q,-Qcrit,Qcrit)
        removed_prime=dq*(np.abs(q)>Qcrit)
    elif CAP_MODE=="hard_positive":
        removed=np.maximum(q-Qcrit,0.0)
        removed_prime=dq*(q>Qcrit)
    elif CAP_MODE in ('fiber_two_sided','fiber_positive'):
        removed=np.zeros(N);removed_prime=np.zeros(N)
        for j in range(N):
            Qint=0.;Dint=0.
            pieces=((-.5,float(lo[j]),'plastic'),(float(lo[j]),float(hi[j]),'elastic'),(float(hi[j]),.5,'plastic'))
            for l,r,kind in pieces:
                if r-l<=1e-14:continue
                if kind=='elastic':
                    vl,vr=s0[j]+l*s1[j],s0[j]+r*s1[j]
                    dl=dr=-CX
                else:
                    vl,dl=endpoint(j,l);vr,dr=endpoint(j,r)
                v0=float(WEIGHT[j]*(AP[j]@vl));v1=float(WEIGHT[j]*(AP[j]@vr))
                d0=float(WEIGHT[j]*(AP[j]@dl));d1=float(WEIGHT[j]*(AP[j]@dr))
                lim,der=integrate_fiber_clip(v0,v1,d0,d1,float(Qcrit[j]),CAP_MODE)
                Qint+=(r-l)*lim;Dint+=(r-l)*der
            removed[j]=q[j]-Qint
            removed_prime[j]=dq[j]-Dint
    elif CAP_MODE in ('plastic_geom_cut','plastic_geom_positive'):
        # Plastic-chord excess over a uniform axially compressed constrained-stress reference.
        # It aims not to remove pre-existing homogeneous compression background; diagnostic proxy.
        sb=-ep*CX
        qbase=sqrt(max(0.,float(sb@H@sb)))
        if qbase<=FY or qbase<1e-14:
            sbase=sb;dsbase=-CX
        else:
            sbase=sb*(FY/qbase);dsbase=np.zeros(3)
        fracp=1-I0
        Ngeom=pn-fracp[:,None]*sbase
        Dgeom=dpn-fracp[:,None]*dsbase
        qp=WEIGHT*np.einsum('ji,ji->j',AP,Ngeom)
        dqp=WEIGHT*np.einsum('ji,ji->j',AP,Dgeom)
        if CAP_MODE=='plastic_geom_positive':
            removed=np.maximum(qp,0);removed_prime=dqp*(qp>0)
        else:
            removed=qp;removed_prime=dqp
    elif CAP_MODE in ('plastic_full_cut','plastic_full_positive'):
        # Trial of local membrane-work extinction once the Mises plastic chord is formed.
        # This is NOT a steel constitutive law, and it DOES NOT delete stresses from P.
        qp=WEIGHT*np.einsum('ji,ji->j',AP,pn)
        dqp=WEIGHT*np.einsum('ji,ji->j',AP,dpn)
        if CAP_MODE=='plastic_full_positive':
            removed=np.maximum(qp,0)
            removed_prime=dqp*(qp>0)
        else:
            removed=qp;removed_prime=dqp
    elif CAP_MODE=='plastic_only_cut':
        # ONLY Mises plastic chord increments are reduced; no elastic membrane transfer removed
        qp=WEIGHT*np.einsum('ji,ji->j',AP,pn)
        dqp=WEIGHT*np.einsum('ji,ji->j',AP,dpn)
        removed=g*qp;removed_prime=g*dqp
    elif CAP_MODE=='plastic_positive_cut':
        qp=WEIGHT*np.einsum('ji,ji->j',AP,pn)
        dqp=WEIGHT*np.einsum('ji,ji->j',AP,dpn)
        removed=g*np.maximum(qp,0);removed_prime=g*dqp*(qp>0)
    else:
        raise ValueError(CAP_MODE)
    cap=etaA*float(np.sum(removed));Lcap=etaA*float(np.sum(removed_prime))
    R=RA+RD+extra-cap;L=Le-Lcap
    P=-float(WEIGHT@Nm[:,0])
    return {'bt':bt,'u':u,'eps':ep,'eps0':eps0,'P':P,'R':R,'L':L,'mem':RA,'bend':RD,'cap':cap,
            'elastic_thickness':float(WEIGHT@I0),'g_active':int(np.sum(g>1e-12)),
            'Q_signed_sum':float(q.sum()),'Q_removed':float(removed.sum()),
            'plastic_Q_sum':float(np.sum(WEIGHT*np.einsum('ji,ji->j',AP,pn))), 'Qcrit_sum':float(Qcrit.sum()),'Q_overcrit_count':int((np.abs(q)>Qcrit).sum()),
            'Q1':float(q[0]),'Q2':float(q[1]),'Q3':float(q[2]),'Q4':float(q[3]),
            'Q5':float(q[4]),'Q6':float(q[5]),'Q7':float(q[6])}

def three_state(bt,u,verbose=False):
    eta,k,deta,dk,eps0,g=geom(bt,u)
    f0=material(bt,u,eps0);L0=f0['L']
    if abs(L0)<1e-12:return None
    a=eps0-f0['R']/L0
    aS=material(bt,u,a)
    if abs(aS['L'])<1e-12:return None
    bb=a-aS['R']/aS['L']
    bS=material(bt,u,bb)
    if abs(a-bb)<1e-12 or abs(aS['R']-bS['R'])<1e-12:
        c=bb
    else:c=a-aS['R']*(bb-a)/(bS['R']-aS['R'])
    cS=material(bt,u,c)
    if max(abs(a-bb),abs(bb-c),abs(c-a))<1e-13:
        ep=c
    else:
        scale=max(abs(a-bb),abs(bb-c),abs(c-a))
        zz=np.array([(a-c)/scale,(bb-c)/scale,0.]);rr=np.array([aS['R'],bS['R'],cS['R']]);
        if min(abs(zz[0]),abs(zz[1]),abs(zz[0]-zz[1]))<1e-11: ep=c
        else:
            # Explicit Lagrange divided differences, followed by an algebraic quadratic root.
            z0,z1=float(zz[0]),float(zz[1]);ra,rb,rc=map(float,rr)
            aa=((ra-rc)/z0-(rb-rc)/z1)/(z0-z1)
            bbcoef=(ra-rc)/z0-aa*z0
            options=[]
            if abs(aa)<1e-14:
                if abs(bbcoef)>1e-14:options=[c-scale*rc/bbcoef]
            else:
                disc=bbcoef*bbcoef-4*aa*rc
                if disc>=0:
                    options=[c+scale*(-bbcoef+sqrt(disc))/(2*aa),c+scale*(-bbcoef-sqrt(disc))/(2*aa)]
            options=[x for x in options if min(a,bb,c)-2*scale<=x<=max(a,bb,c)+2*scale]
            ep=min(options,key=lambda x:abs(x-c)) if options else c
    last=material(bt,u,ep)
    last.update(eps_a=a,eps_b=bb,eps_c=c,R_a=aS['R'],R_b=bS['R'],R_c=cS['R'],R_true=last['R'],valid=bool(isfinite(ep) and 0<=ep<=.035 and last['P']>=-1e-6))
    return last

def freeze_state(bt,u):
    """7-point analytic moment equivalent to original frozen purple method."""
    _,_,_,_,eps0,_=geom(bt,u)
    s=material(bt,u,eps0)
    if abs(s['L'])<1e-12:return None
    ep=eps0-s['R']/s['L']
    v=material(bt,u,ep)
    v.update(valid=(0<=ep<=.035 and v['P']>=-1e-6))
    return v

if __name__=='__main__':
    print('ANALYTIC STATIC',Sxx,Sxa,Saa,Sbb,'eig',np.linalg.eigvalsh(CV))
    for j in range(N):print('NODE',j+1,WEIGHT[j],*FEATURE[j])
    for bt,u in [(60,.1),(60,.2),(100,1.3),(150,2.6),(150,4.69)]:
        out=three_state(bt,u);print('STATE',bt,u,out)

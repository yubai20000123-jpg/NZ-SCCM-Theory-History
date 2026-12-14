import math, sys, numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from model import Model,ModelParams
import fourier_exact as f

m=Model(ModelParams())
# Shape: psi max exactly 1 and non-negative (product of one-cos).
assert abs(f.mean(m.phi)-4/math.pi**2)<1e-13
assert abs(f.mean(m.psi)-.25)<1e-13
assert abs(f.norm2(m.psi)-9/64)<1e-13
assert abs(f.norm2(m.phi)-.25)<1e-13
assert f.mean(f.mul(m.phix,m.phix))>0
# exact Bernstein partition in *untruncated* Fourier algebra, not material approximation
T=f.mul(f.mul(m.phi,m.phi),f.const())
from math import comb
P={}
for j in range(7):
    pj=f.const(1)
    for _ in range(j):pj=f.mul(pj,T)
    for _ in range(6-j):pj=f.mul(pj,f.add(f.const(),T,fb=-1))
    P=f.add(P,f.scale(pj,comb(6,j)))
assert abs(f.mean(f.add(P,f.const(),fb=-1)))<1e-12
assert f.norm2(f.add(P,f.const(),fb=-1))<1e-12

# At zero applied displacement, initial geometric field is reference => zero elastic energy.
q=m.new_q()
U,g,H=m.evaluate(q,True)
print('zero U',U,'norm g',np.linalg.norm(g))
assert abs(U)<1e-6 and np.linalg.norm(g)<1e-5
# Elastic pure compression, no initial imperfection influence at zero W/B.
q=m.new_q(d=1e-5,eta=0,W=0,Bp=0,Bm=0)
U,g,H=m.evaluate(q,True)
assert U>0
assert abs(H-H.T).max()<1e-4

# Exact direct variational derivatives vs central differences, and analytical Hessian.
q=m.new_q(d=.0015,eta=-.0002,W=6.,Bp=.23,Bm=.25)
q[5:]=np.array([.0001,-.0002,.0001,.0001,-.0001,.0002])
U,g,H=m.evaluate(q,True)
print('U',U,'P',g[0]/m.p.a/1e6,'maxH asym',np.max(abs(H-H.T)))
for i,h in [(0,1e-8),(1,1e-8),(2,1e-4),(3,1e-5),(4,1e-5),(5,1e-8)]:
    a=q.copy();b=q.copy();a[i]+=h;b[i]-=h
    ua,ga=m.evaluate(a);ub,gb=m.evaluate(b)
    err=abs((ua-ub)/(2*h)-g[i])/max(1,abs(g[i]))
    errh=np.linalg.norm((ga-gb)/(2*h)-H[:,i])/max(1,np.linalg.norm(H[:,i]))
    print('finite diff check',i,err,errh)
    assert err<1e-4 and errh<1e-5
# condense seven linear in-plane variables, verify exact stationarity
Ured,grad,Hred,qc,full=m.condensed(.0015,6.,.23,.25,True)
assert np.max(abs(full[list(m.inner_ids)]))<1e-5*max(1,np.max(abs(full)))
assert np.max(abs(Hred-Hred.T))<1e-6*max(1,np.max(abs(Hred)))
for j,h in enumerate([2e-4,2e-5,2e-5]):
    vals=[6.,.23,.25]; a=vals.copy(); b=vals.copy();a[j]+=h;b[j]-=h
    ua=m.condensed(.0015,*a)[0];ub=m.condensed(.0015,*b)[0]
    er=abs((ua-ub)/(2*h)-grad[j])/max(1,abs(grad[j]))
    print('condensed gradient',j,er)
    assert er<1e-5
# Elastic upper/lower face symmetry when W=0 and the two initial gaps equal
# note global face + sign flip. At W=0, q at Bp=Bm must have same energies.
mref=Model(ModelParams(W0=0.))
q=mref.new_q(d=.001, W=0,Bp=.3,Bm=.3)
_,gt,_=mref.evaluate(q,True)
print('symmetric local gradient',gt[3],gt[4])
assert abs(gt[3]-gt[4])<1e-6*max(1,abs(gt[3]),abs(gt[4]))
print('ALL TESTS PASSED')
# Proper normalization invariance: Psi_old=4 psi, B_old=Bmax/4, with
# exact rescaling of all local gradients and generalized derivatives.
m4=Model(ModelParams())
for attr in ('psi','psix','psiy','psixx','psiyy','psixy'):
    setattr(m4,attr,f.scale(getattr(m4,attr),4))
q=m.new_q(d=.001,eta=.0001,W=5.,Bp=.32,Bm=.38)
q4=q.copy();q4[3]/=4;q4[4]/=4
U,g,_=m.evaluate(q,True);U4,g4,_=m4.evaluate(q4,True)
assert abs(U-U4)/max(1,abs(U))<1e-12
assert abs(g4[3]/4-g[3])/max(1,abs(g[3]))<1e-12
assert abs(g4[4]/4-g[4])/max(1,abs(g[4]))<1e-12
print('shape normalization invariance PASSED')
# Both faces share real curvature offsets, but for zero global imperfection,
# zero W and symmetric materials there is exact face-swap symmetry.
# For global W0>0, exchanging sides alone is NOT a model symmetry.

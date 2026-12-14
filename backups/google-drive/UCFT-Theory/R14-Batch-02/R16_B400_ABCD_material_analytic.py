"""R16-B400 BH100: low-order, strictly analytic area/thickness integration of
candidate isotropic hyperelastic polynomial materials. A/B/C/D sensitivity only.
No FEM or spatial numerical quadrature. Uses original R30 baseline polynomial.
"""
from __future__ import annotations
import sys, os, time, math, itertools, pickle
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
import numpy as np
from scipy.optimize import root
OUT=Path('/mnt/data');sys.path.insert(0,str(OUT/'r16_abcd_sources'))
from r16_b400_stress_audit_v1 import rf,rh,rp,phi,psiT,psiB,Fourier,integrate,lam,C0,L,B
import fast_fourier_patch  # compiled exact spectral convolution, NOT spatial quadrature

E_C,NU_C,T_C=43400.,.2,42.
E_S,NU_S,T_S,FY=206000.,.3,4.,355.
FC_REF,EP_REF=186.,.00411 # Zhou U2-0; NOT BH100 strength
# Exact uniaxial stress and zero tangent at (-EP_REF,-FC_REF), imposing sigma_X=0
c0=E_C/(1-NU_C**2);expeak=-EP_REF+(1+NU_C)*FC_REF/E_C;Ipeak=-EP_REF+expeak
A3,A4=np.linalg.solve(np.array([[3*Ipeak**2,4*Ipeak**3],[6*Ipeak,12*Ipeak**2]]),np.array([-c0*(expeak-NU_C*EP_REF),-E_C/(2*(1-NU_C))]))
# Steel deviatoric Mises trial invariant: 1D target sigma=min(Ee,fy), polynomial proxy
ALPHA,BETA=.03967130289732625,.0019219142598344953

# Fourier-thickness polynomial functions: [f_0 + z f_1 + z^2 f_2 + ...]
zero=Fourier(); one=Fourier({(0,0):1.})
def add(A,B):
 n=max(len(A),len(B));return [(A[i] if i<len(A) else zero)+(B[i] if i<len(B) else zero) for i in range(n)]
def scale(A,c):return [x*c for x in A]
def mul(A,B):
 C=[zero for _ in range(len(A)+len(B)-1)]
 for i,a in enumerate(A):
  if not a.d:continue
  for j,b in enumerate(B):
   if not b.d:continue
   C[i+j]=C[i+j]+a*b
 return C
def integ(A,lo,hi,thick):
 vals=[float(thick**(i+1)/(2**i*(i+1))) if i%2==0 else 0. for i in range(len(A))]
 return sum(vals[i]*integrate(f,lo,hi) for i,f in enumerate(A) if vals[i] and f.d)

def intshape(f):return [f]
def make_strain_basis(part, psi):
 '''return three engineering strains as 7 basis fields; amplitude vector
    z=(D,lambda,C,T,U,(C+C0)U,U^2), T=C^2+2C0*C
 '''
 px,pz=phi.deriv('X'),phi.deriv('Z'); sx,sz=psi.deriv('X'),psi.deriv('Z')
 pxx,pzz,pxz=px.deriv('X'),pz.deriv('Z'),pz.deriv('X')
 sxx,szz,sxz=sx.deriv('X'),sz.deriv('Z'),sz.deriv('X')
 er=[[-one/L], [zero], [zero,-pzz], [pz*pz*.5], [zero,-szz], [pz*sz], [sz*sz*.5]]
 ex=[[zero],[one],[zero,-pxx],[px*px*.5],[zero,-sxx],[px*sx],[sx*sx*.5]]
 ga=[[zero],[zero],[zero,-2*pxz],[px*pz],[zero,-2*sxz],[px*sz+pz*sx],[sx*sz]]
 return er,ex,ga

def split(part):
 if part=='UHPC':return [(-.5,.5,zero)]
 ext=.3375 if part=='TOP' else .45
 ps=psiT if part=='TOP' else -psiB
 return [(-.5,-ext,zero),(-ext,ext,ps),(ext,.5,zero)]

n=7
@lru_cache(None)
def symexps(order):
 return list(itertools.combinations_with_replacement(range(n),order))
def exptuple(inds):
 arr=[0]*n
 for i in inds:arr[i]+=1
 return tuple(arr)

def precompute_uhpc():
 out3=defaultdict(float);out4=defaultdict(float)
 lo,hi,psi=split('UHPC')[0]; er,ex,ga=make_strain_basis('UHPC',psi)
 I=[add(er[i],ex[i]) for i in range(n)]
 # remove identically zero bases
 ids=[i for i in range(n) if any(f.d for f in I[i])]
 pairs={ (i,j):mul(I[i],I[j]) for i in ids for j in ids if i<=j }
 for deg,out in [(3,out3),(4,out4)]:
  for comb in itertools.combinations_with_replacement(ids,deg):
   coef=math.factorial(deg)
   for v in set(comb):coef//=math.factorial(comb.count(v))
   if deg==3:f=mul(pairs[(comb[0],comb[1])],I[comb[2]])
   else:f=mul(pairs[(comb[0],comb[1])],pairs[(comb[2],comb[3])])
   out[exptuple(comb)]+=coef*integ(f,lo,hi,T_C)
 return dict(out3),dict(out4)

def q2_polys(er,ex,ga):
 Es=E_S;nu=NU_S
 def stress_parts(i):
  sZ=scale(add(er[i],scale(ex[i],nu)),Es/(1-nu**2))
  sX=scale(add(ex[i],scale(er[i],nu)),Es/(1-nu**2))
  tau=scale(ga[i],Es/(2*(1+nu)))
  return sZ,sX,tau
 S=[stress_parts(i) for i in range(n)]
 ids=[i for i in range(n) if any(f.d for arr in S[i] for f in arr)]
 q2={}
 for i in ids:
  for j in ids:
   if i>j:continue
   Zi,Xi,Ti=S[i];Zj,Xj,Tj=S[j]
   tmp=add(add(mul(Zi,Zj),mul(Xi,Xj)),add(scale(add(mul(Zi,Xj),mul(Xi,Zj)),-.5),scale(mul(Ti,Tj),3.)))
   q2[exptuple([i,j])]=scale(tmp,2 if i!=j else 1)
 return q2

def poly_mul(A,B):
 out={}
 for a,x in A.items():
  for b,y in B.items():
   e=tuple(i+j for i,j in zip(a,b))
   v=mul(x,y)
   out[e]=add(out[e],v) if e in out else v
 return out

def precompute_steel(part,include_sixth=True):
 p4=defaultdict(float);p6=defaultdict(float)
 for lo,hi,psi in split(part):
  er,ex,ga=make_strain_basis(part,psi)
  q2=q2_polys(er,ex,ga)
  print('  ',part,'region',lo,hi,'q2 monoms',len(q2),flush=True)
  q4=poly_mul(q2,q2)
  for exp,ar in q4.items():p4[exp]+=integ(ar,lo,hi,T_S)
  if include_sixth:
   q6=poly_mul(q4,q2)
   for exp,ar in q6.items():p6[exp]+=integ(ar,lo,hi,T_S)
 return dict(p4),dict(p6)

_packed={}
def evalpoly(poly,z,gradient=False):
  key=id(poly)
  if key not in _packed:
    _packed[key]=(np.array(list(poly),dtype=np.int16),np.fromiter(poly.values(),dtype=np.float64,count=len(poly)))
  exps,coeff=_packed[key]
  powers=np.power(z[None,:],exps)
  basis=np.prod(powers,axis=1)
  total=float(np.dot(coeff,basis))
  if not gradient:return total
  grad=np.empty(n)
  for i in range(n):
    if abs(z[i])>1e-15:
      grad[i]=float(np.dot(coeff,basis*exps[:,i]))/z[i]
    else:
      prod=np.ones(len(coeff))
      for j in range(n):
        if i!=j:prod*=powers[:,j]
      grad[i]=float(np.dot(coeff*exps[:,i],prod*np.power(z[i],np.maximum(exps[:,i]-1,0))))
  return total,grad

def amplitude(part,D,q,lv):
 c,u,v=q;a=u if part=='TOP' else v if part=='BOTTOM' else 0.
 return np.array([D,lv,c,c*c+2*C0*c,a,(c+C0)*a,a*a])

def ampgrad(part,q):
 c,u,v=q;idx=1 if part=='TOP' else 2
 J=np.zeros((n,3));J[2,0]=1;J[3,0]=2*(c+C0)
 if part!='UHPC':J[4,idx]=1;J[5,0]=q[idx];J[5,idx]=c+C0;J[6,idx]=2*q[idx]
 return J

def elastic_lam(part,D,q):return lam(part,D,*map(float,q))

class Corrector:
 def __init__(self,cachepath=OUT/'r16_abcd_sources/material_moments.pkl'):
  if cachepath.exists():
   with cachepath.open('rb') as f:self.U3,self.U4,self.S=pickle.load(f)
  else:
   print('Starting UHPC exact Fourier moments',flush=True);t=time.time()
   self.U3,self.U4=precompute_uhpc();print('UHPC',len(self.U3),len(self.U4),time.time()-t,flush=True)
   self.S={}
   for part in ('TOP','BOTTOM'):
    t=time.time();self.S[part]=precompute_steel(part)
    print('STEEL',part,len(self.S[part][0]),len(self.S[part][1]),time.time()-t,flush=True)
   with cachepath.open('wb') as f:pickle.dump((self.U3,self.U4,self.S),f)
  print('MOMENT INTEGRALS READY',len(self.U3),len(self.U4),[(x,len(self.S[x][0]),len(self.S[x][1])) for x in self.S],flush=True)

 def layer(self,part,D,q,lv,gradient=False):
  z=amplitude(part,D,q,lv)
  if part=='UHPC':
   w3,g3=evalpoly(self.U3,z,True);w4,g4=evalpoly(self.U4,z,True)
   E=A3*w3+A4*w4;g=A3*g3+A4*g4
  else:
   s4,g4=evalpoly(self.S[part][0],z,True);s6,g6=evalpoly(self.S[part][1],z,True)
   E=-ALPHA/(E_S*FY**2)*s4+BETA/(E_S*FY**4)*s6
   g=-ALPHA/(E_S*FY**2)*g4+BETA/(E_S*FY**4)*g6
  return E,g

 def lam_exact(self,part,D,q):
  # analytic integral of squared slopes, precomputed shape moments
  if not hasattr(self,'Lmom'):self.Lmom={}
  E,nu,t=(E_C,NU_C,T_C) if part=='UHPC' else (E_S,NU_S,T_S)
  if part not in self.Lmom:
   px,pz=phi.deriv('X'),phi.deriv('Z')
   A00=integrate(px*px+nu*pz*pz,-.5,.5)
   psi=zero if part=='UHPC' else psiT if part=='TOP' else -psiB
   sx,sz=psi.deriv('X'),psi.deriv('Z')
   ext=.5 if part=='UHPC' else .3375 if part=='TOP' else .45
   A01=integrate(px*sx+nu*pz*sz,-ext,ext) if part!='UHPC' else 0.
   A11=integrate(sx*sx+nu*sz*sz,-ext,ext) if part!='UHPC' else 0.
   self.Lmom[part]=(A00,A01,A11)
  A00,A01,A11=self.Lmom[part]
  c,u,v=q; a=0. if part=='UHPC' else u if part=='TOP' else v
  le=nu*D/L-((c*c+2*C0*c)*A00+2*(C0+c)*a*A01+a*a*A11)/(2*B*L)
  dl=np.zeros(3)
  dl[0]=-((C0+c)*A00+a*A01)/(B*L)
  if part!='UHPC':dl[1 if part=='TOP' else 2]=-((C0+c)*A01+a*A11)/(B*L)
  return le,dl,nu/L

 def cond(self,part,D,q):
  E,nu,t=(E_C,NU_C,T_C) if part=='UHPC' else (E_S,NU_S,T_S)
  k=E*t*B*L/(1-nu**2)
  le,dl,dld=self.lam_exact(part,D,q)
  def eq(lv):
   w,g=self.layer(part,D,q,lv)
   return k*(lv-le)+g[1]
  # Track stationary branch closest to the elastic lambda, not an arbitrary
  # additional remote root of the nonconvex polynomial energy.
  lv=le
  for ii in range(16):
   r=eq(lv)
   if abs(r)<max(1e-5,1e-12*k):break
   h=1e-7
   slope=(eq(lv+h)-eq(lv-h))/(2*h)
   if slope<=0 or not np.isfinite(slope):raise RuntimeError('lambda local tangent nonpositive '+part)
   step=np.clip(-r/slope,-.0005,.0005)
   lv+=step
   if not np.isfinite(lv):raise RuntimeError('lambda divergence '+part)
  if abs(eq(lv))>max(.05,1e-10*k):raise RuntimeError('no lambda equilibrium '+part)
  # positive scalar tangent necessary for minimizing membrane energy
  if (eq(lv+1e-7)-eq(lv-1e-7))<=0:raise RuntimeError('lambda unstable '+part)
  return lv,le,k,dl,dld

 def diff(self,D,q,use_U,use_S):
  ener=0.;grad=np.zeros(3);dE_D=0.;inter={}
  for part in ('UHPC','TOP','BOTTOM'):
   active=use_U if part=='UHPC' else use_S
   if not active:continue
   lv,le,k,dl,dld=self.cond(part,D,q)
   wm,g=self.layer(part,D,q,lv)
   dv=lv-le;en=wm+.5*k*dv*dv;ener+=en
   J=ampgrad(part,q)
   grad+=g@J-k*dv*dl
   dE_D+=g[0]-k*dv*dld
   inter[part]={'lambda':lv,'lambda_el':le,'energy_Nmm':en,'deltaP_MN':(g[0]-k*dv*dld)/1e6}
  return ener/1000.,grad/1000.,dE_D/1e6,inter

 def eval(self,D,q,use_U,use_S):
  de,gr,dp,inter=self.diff(D,np.asarray(q,float),use_U,use_S)
  res=rf(q,D)+gr
  pp=rp(q,D)+dp
  return res,pp,de,inter

if __name__=='__main__':
 m=Corrector();print('COEFF',A3,A4)
 for g in ('A','B','C','D'):
  ru=g in 'BD';rs=g in 'CD'
  for d,q in [(0,[0,0,0]),(5,[22.9316517866,1.52941678085,0]),(5,[17.6191573188,1.712832415,1.846873615])]:
   tt=time.time();rr,pp,de,intern=m.eval(d,q,ru,rs)
   print(g,d,'res',rr,'P',pp,'de',de,'part',intern,'sec',time.time()-tt,flush=True)

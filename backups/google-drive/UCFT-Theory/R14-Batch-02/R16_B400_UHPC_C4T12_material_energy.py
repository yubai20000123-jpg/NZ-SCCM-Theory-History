"""R16 BH100 two-branch *trace-sign* isotropic finite-energy UHPC material envelope.
  Positive tensile stress, negative compressive stress.
  Energy is polynomial separately for tr(epsilon)>=0 and tr(epsilon)<=0;
  ONLY compression branch is analytically integrated in R16 BH100 states where trace<0
  everywhere. If trace changes sign in area, this solver raises an applicability
  limitation; it does NOT secretly integrate a spatial switching domain.
  Original steel candidate, R16 geometry, 3 structural DOF and ribs unchanged.
"""
from pathlib import Path
from functools import lru_cache
import pickle,math
import numpy as np
from numpy.polynomial import Polynomial as Polynomial
from scipy.optimize import brentq
import R16_B400_ABCD_material_analytic as base
from R16_B400_ABCD_material_analytic import make_strain_basis,zero,one,n,add,scale,poly_mul,integ,evalpoly,amplitude
E=43400.;nu=0.2; ec=.0035;et=.0009;fc=141.;ft=7.3
rc=E*ec/fc
# normalized compression sigma(x)/(E ec) = x+d2*x**2+d3*x**3, x=e/ec
d2=-(3.-2*rc)/rc;d3=(rc-2.)/rc
# tensile tangent is a positive degree-10 Bernstein polynomial on [0,et],
# with b0=1, b1 chosen for common third-order coupling across tr(eps)=0;
# all other Bernstein coefficients are nonnegative and b10=0.
from math import comb
NBERN=10; r=et/ec
# Six-term Bernstein envelope, constrained by the two peak values and
# the shared initial third-order coefficient. Remaining shape coefficients are
# candidate choices, NOT measured tensile postpeak data.
bern=np.zeros(NBERN+1)
bern[0]=1.
bern[1]=1.+(2*d2*r)/NBERN
bern[4]=0.04670479530301217
bern[5]=0.02646812164631601
bern[8]=0.010656582717264815
bern[9]=(NBERN+1)*ft/(E*et)-bern[0]-bern[1]-bern[4]-bern[5]-bern[8]
T=Polynomial([0.,1.])
tan_t=Polynomial([0.])
for i,coef in enumerate(bern):
 tan_t+=float(coef*comb(NBERN,i))*T**i*(1-T)**(NBERN-i)
sig_t=tan_t.integ()
# normalization x=e/ec: sigma/(E ec)=et/ec * integral_0^(x*ec/et) tangent(s)ds
sig_t_x=np.array((et/ec)*sig_t(Polynomial([0.,ec/et])).coef,dtype=float)

def hcoeff(sig_coeff):
 """Map one-dimensional stress-power coefficients exactly to 2D isotropic invariant
 potential with sigma_Xcorr==0 along ex=-nu ez, gamma=0.
 Basis Hn=I**n + a_n I**(n-2)*J, I=tr eps/ec, J=((ez-ex)**2+gamma**2)/ec**2.
 """
 out=[]
 for m in range(2,len(sig_coeff)):
  n=m+1
  d=float(sig_coeff[m]);
  if abs(d)<1e-13:continue
  a=-n*(1-nu)**2/((1+nu)*((n-2)*(1+nu)-2*(1-nu)))
  T=n*(1-nu)**(n-1)+a*((n-2)*(1-nu)**(n-3)*(1+nu)**2+2*(1-nu)**(n-2)*(1+nu))
  out.append((n,a,d/T))
 return out
HCOMP=hcoeff([0,1,d2,d3])
HTEN=hcoeff(sig_t_x)

def tensor_response(ez,ex,ga=0.,branch='auto'):
 """W, sz, sx, tau, transverse instantaneous modulus, shear tangent at zero gamma."""
 I=(ez+ex)/ec;D=(ez-ex)/ec;J=D*D+(ga/ec)**2
 if branch=='auto': branch='C' if I<=0 else 'T'
 C=HCOMP if branch=='C' else HTEN
 K=E/(1-nu**2);G=E/(2*(1+nu))
 W=K*.5*(ez*ez+ex*ex+2*nu*ez*ex)+.5*G*ga*ga
 sz=K*(ez+nu*ex);sx=K*(ex+nu*ez);tau=G*ga;hxx=K;hgg=G
 for n,a,k in C:
  W+=E*ec*ec*k*(I**n+a*I**(n-2)*J)
  sz+=E*ec*k*(n*I**(n-1)+a*((n-2)*I**(n-3)*J+2*I**(n-2)*D))
  sx+=E*ec*k*(n*I**(n-1)+a*((n-2)*I**(n-3)*J-2*I**(n-2)*D))
  tau+=2*E*k*a*I**(n-2)*ga
  hxx+=E*k*(n*(n-1)*I**(n-2)+a*(((n-2)*(n-3)*I**(n-4)*J if n>=4 else 0)-4*(n-2)*I**(n-3)*D+2*I**(n-2)))
  hgg+=2*E*k*a*I**(n-2)
 return W,sz,sx,tau,hxx,hgg

def polyfieldpower(A,m):
 z={(0,)*n:[one]}
 for _ in range(m):z=poly_mul(z,A)
 return z

def create_energy_coeff(H):
 er,ex,ga=make_strain_basis('UHPC',zero)
 I={};D={};G={}
 for i in range(n):
  aa=scale(add(er[i],ex[i]),1/ec)
  bb=scale(add(er[i],scale(ex[i],-1)),1/ec)
  gg=scale(ga[i],1/ec)
  ei=tuple(int(k==i) for k in range(n))
  if any(t.d for t in aa):I[ei]=aa
  if any(t.d for t in bb):D[ei]=bb
  if any(t.d for t in gg):G[ei]=gg
 J=poly_mul(D,D)
 for e,v in poly_mul(G,G).items():J[e]=add(J[e],v) if e in J else v
 powers={0:{(0,)*n:[one]}}
 for j in range(1,max(h[0] for h in H)+1):powers[j]=poly_mul(powers[j-1],I)
 out={}
 for m,a,k in H:
  pol=powers[m].copy()
  for e,v in poly_mul(powers[m-2],J).items():
   pol[e]=add(pol[e],scale(v,a)) if e in pol else scale(v,a)
  for e,v in pol.items():
   try:iv=integ(v,-.5,.5,42.)
   except Exception:raise
   out[e]=out.get(e,0.)+iv*E*ec*ec*k
 return {e:v for e,v in out.items() if abs(v)>1e-15}

class Model(base.Corrector):
 def __init__(self):
  super().__init__()
  cache=Path('/mnt/data/r16_abcd_sources/uhpc_envelope_comp_moments.pkl')
  if cache.exists():self.comp=pickle.loads(cache.read_bytes())
  else:
   print('Computing C4 exact moments ...',flush=True)
   self.comp=create_energy_coeff(HCOMP)
   cache.write_bytes(pickle.dumps(self.comp))
  print('C4 exact moment terms',len(self.comp),'HCOMP',HCOMP,'HTEN',HTEN,flush=True)
 def layer(self,part,D,q,lv,gradient=False):
  if part!='UHPC':return super().layer(part,D,q,lv,gradient)
  return evalpoly(self.comp,amplitude(part,D,q,lv),True)

if __name__=='__main__':
 print('bern',bern,'HCOMP',HCOMP,'HTEN',HTEN)
 for branch in ['C','T']:
  vals=[-.0042,-.004,-.0035,-.003,-.002,-.001,0,.0002,.0005,.0009,.001,.0012,.0015]
  for e in vals:
   if branch=='C' and e>0:continue
   if branch=='T' and e<0:continue
   W,z,x,t,hx,hg=tensor_response(e,-nu*e,0,branch)
   print(branch,'ε',e,'σ',z,'σx',x,'Hxx',hx,'G',hg)
 m=Model()
 for D,q in [(5.,[17.62,1.713,1.847]),(10.,[28.19,2.79,3.04])]:
  print('D',D,'pot delta',m.eval(D,q,True,False))

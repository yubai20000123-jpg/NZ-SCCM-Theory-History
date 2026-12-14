"""UHPC polynomial 2D isotropic-in-plane candidate based on invariants tr e, (ez-ex)^2+gamma^2.
Steel material correction and all R16 kinematics exactly retained. Input compression ref from Zhou U2-0;
illustrative tension envelope is not same mix data, nor a full test fit.
All area and thickness integrals are finite Fourier algebra; no spatial samples.
"""
import sys, pickle,time,math
from pathlib import Path
from collections import defaultdict
import numpy as np
sys.path.insert(0,'/mnt/data')
import R16_B400_ABCD_material_analytic as base
from R16_B400_ABCD_material_analytic import (Corrector,make_strain_basis,zero,one,n,integ,poly_mul,add,scale,mul,evalpoly,amplitude,ampgrad,B,L,T_C,E_C,NU_C)
O=Path('/mnt/data');EPS=.00411
# dimensionless coefficients corresponding to powers in named polynomial invariants
BASIS_NAMES=['I3','I_J','I4','I2_J','J2','I5','I3_J','I_J2','I6','I4_J','I2_J2','J3']
# deterministic scenario obtained from compression peak/lateral data + illustrative tensile and postpeak envelopes
# these are NOT independent same-mixture full material data; validity must be audited.
COEF=np.array([-0.775950000000,-0.152210000000,0.587160000000,-0.228940000000,-0.013670000000,0.193140000000,0.215020000000,-0.005000000000,-0.263410000000,-0.015030000000,0.017340000000,-0.000700000000])
# storage initial energy reference for original UHPC material

def polypow(A,k):
 identity={(0,)*n:[one]}
 if k==0:return identity
 if k==1:return A
 out=identity
 for _ in range(k):out=poly_mul(out,A)
 return out

def correction_polynomial():
 er,ex,ga=make_strain_basis('UHPC',zero)
 I={}; Q={}; G={}
 for j in range(n):
  a=scale(add(er[j],ex[j]),1./EPS)
  b=scale(add(er[j],scale(ex[j],-1)),1./EPS)
  c=scale(ga[j],1./EPS)
  e=tuple(1 if i==j else 0 for i in range(n))
  if any(t.d for t in a):I[e]=a
  if any(t.d for t in b):Q[e]=b
  if any(t.d for t in c):G[e]=c
 J=poly_mul(Q,Q)
 for e, val in poly_mul(G,G).items():J[e]=add(J[e],val) if e in J else val
 I2=polypow(I,2);I3=polypow(I,3);I4=polypow(I,4);I5=polypow(I,5);I6=polypow(I,6)
 J2=polypow(J,2);J3=polypow(J,3)
 polys=[I3,poly_mul(I,J),I4,poly_mul(I2,J),J2,I5,poly_mul(I3,J),poly_mul(I,J2),I6,poly_mul(I4,J),poly_mul(I2,J2),J3]
 accum={}
 for c,pp in zip(COEF,polys):
  if abs(c)<1e-16:continue
  for e,v in pp.items():
   vv=scale(v,c*E_C*EPS**2)
   accum[e]=add(accum[e],vv) if e in accum else vv
 print('UHPC polynomial expansion monomials',len(accum),'start integration',flush=True)
 t=time.time();mom={}
 for e,field in accum.items():
  x=integ(field,-.5,.5,T_C)
  if abs(x)>1e-13:mom[e]=x
 print('UHPC exact integrated monomials',len(mom),'seconds',round(time.time()-t,2),flush=True)
 return mom

class Improved(Corrector):
 def __init__(self):
  super().__init__()
  cache=O/'r16_abcd_sources/uhpc_moments_v2.pkl'
  if cache.exists():
   with open(cache,'rb') as f:self.u_new=pickle.load(f)
  else:
   self.u_new=correction_polynomial()
   with open(cache,'wb') as f:pickle.dump(self.u_new,f)
 def layer(self,part,D,q,lv,gradient=False):
  if part!='UHPC':return super().layer(part,D,q,lv,gradient)
  return evalpoly(self.u_new,amplitude(part,D,q,lv),True)

# numeric material stress/equilibrium, no numerical spatial integration

def material_response(ez,ex,ga=0.,coef=COEF):
 xx=ez/EPS;yy=ex/EPS;zz=ga/EPS
 I=xx+yy;J=(xx-yy)**2+zz*zz
 vals=np.array([I**3,I*J,I**4,I**2*J,J**2,I**5,I**3*J,I*J**2,I**6,I**4*J,I**2*J**2,J**3])
 pot=E_C*EPS*EPS*np.dot(coef,vals)+E_C/(2*(1-NU_C**2))*(ez*ez+ex*ex+2*NU_C*ez*ex+.5*(1-NU_C)*ga*ga)
 # energy chain rule on I and J
 dI=np.dot(coef,[3*I**2,J,4*I**3,2*I*J,0,5*I**4,3*I*I*J,J*J,6*I**5,4*I**3*J,2*I*J*J,0])
 dJ=np.dot(coef,[0,I,0,I*I,2*J,0,I**3,2*I*J,0,I**4,2*I*I*J,3*J*J])
 f=E_C*EPS
 sz=E_C/(1-NU_C**2)*(ez+NU_C*ex)+f*(dI+2*(xx-yy)*dJ)
 sx=E_C/(1-NU_C**2)*(ex+NU_C*ez)+f*(dI-2*(xx-yy)*dJ)
 tau=E_C/(2*(1+NU_C))*ga+f*2*zz*dJ
 return pot,sz,sx,tau

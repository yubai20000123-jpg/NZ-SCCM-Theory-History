"""Continuous UCFT plate, linear-elastic materials & von Karman geometrical nonlinearity.
No spatial quadrature, meshes, Gauss, Simpson or FEM: exact finite Fourier integration.
Demo support: one centered PBL line each side, gamma_p=eta*c*b^3/(pi^4 Ds).
Mode p=1 overall; independent integer (m,n) steel-local on top and bottom.
No PBL axial force, no contact pressure, no UHPC subdivision.
"""
from __future__ import annotations
from functools import lru_cache
from math import pi
from dataclasses import dataclass
import math
import numpy as np
from scipy.optimize import root

class F:
    def __init__(self, d=None):
        self.d={k:v for k,v in (d or {}).items() if abs(v)>1e-14}
    def __add__(self, o):
        if not isinstance(o,F): o=F({(0,0):o})
        z=self.d.copy()
        for k,v in o.d.items():z[k]=z.get(k,0j)+v
        return F(z)
    __radd__=__add__
    def __neg__(self): return self*(-1)
    def __sub__(self,o):return self+(-o if isinstance(o,F) else -float(o))
    def __rsub__(self,o):return (-self)+o
    def __mul__(self,o):
        if not isinstance(o,F):return F({k:v*o for k,v in self.d.items()})
        z={}
        for (j,k),v in self.d.items():
            for (r,s),w in o.d.items(): z[(j+r,k+s)]=z.get((j+r,k+s),0j)+v*w
        return F(z)
    __rmul__=__mul__
    def __truediv__(self,o):return self*(1/o)
    def diff(self,axis,scale):return F({(j,k):v*1j*(j if axis==0 else k)*scale for (j,k),v in self.d.items()})

Z=F()
ONE=F({(0,0):1.})
def sin(nx=0,ny=0):return F({(nx,ny):1/(2j),(-nx,-ny):-1/(2j)})
def cos(nx=0,ny=0):return F({(nx,ny):.5,(-nx,-ny):.5})
@lru_cache(None)
def intfreq(k):
    if k==0:return pi
    if k%2==0:return 0j
    return 2j/k
@lru_cache(None)
def mix(freq1,freq2):
    tot=0j
    for (j,k),v in freq1:
      for (r,s),w in freq2:
        tot+=v*w*intfreq(j+r)*intfreq(k+s)
    return tot.real/(pi*pi)

def integrate_product(f,g,a,b):
    return a*b*mix(tuple(sorted(f.d.items())),tuple(sorted(g.d.items())))

@dataclass
class Geometry:
    a:float
    b:float
    tc:float=42.0
    ts:float=4.0
    Es:float=206000.0
    nus:float=.3
    Ec:float=43400.0
    nuc:float=.2
    p:int=1
    m1:int=1
    n1:int=1
    m2:int=1
    n2:int=1
    W0:float=0
    gamma_p:float=0

class Model:
  def __init__(self,g):
    self.g=g
    self.alpha=pi/g.a;self.beta=pi/g.b
    aa=self.alpha;bb=self.beta
    self.phi=sin(g.p,0)*sin(0,1)
    self.local=[(ONE-cos(2*g.m1,0))*(ONE-cos(0,2*g.n1)),(ONE-cos(2*g.m2,0))*(ONE-cos(0,2*g.n2))]
    self.phx=self.phi.diff(0,aa);self.phy=self.phi.diff(1,bb)
    self.fx=[self.phx,self.phy]
    self.kg=(-(self.phi.diff(0,aa).diff(0,aa)), -(self.phi.diff(1,bb).diff(1,bb)), -2*self.phi.diff(0,aa).diff(1,bb))
    self.lp=[]; self.lk=[]
    for psi in self.local:
      px=psi.diff(0,aa);py=psi.diff(1,bb)
      self.lp.append((px,py))
      self.lk.append((-px.diff(0,aa),-py.diff(1,bb),-2*px.diff(1,bb)))
    # U, V0, V strain basis: (e_x, e_y, gamma)
    u=sin(2,0)*sin(0,1)
    v=sin(1,0)*sin(0,2)
    self.ebasis=[(u.diff(0,aa),Z,u.diff(1,bb)),(Z,ONE,Z),(Z,v.diff(1,bb),v.diff(0,aa))]
    self.Cc=g.Ec*g.tc/(1-g.nuc**2)
    self.Cs=g.Es*g.ts/(1-g.nus**2)
    self.Gc=g.Ec*g.tc/(2*(1+g.nuc))
    self.Gs=g.Es*g.ts/(2*(1+g.nus))
    self.Dc=g.Ec*g.tc**3/(12*(1-g.nuc**2))
    self.Ds=g.Es*g.ts**3/(12*(1-g.nus**2))
    self.zs=(g.tc+g.ts)/2
    self.K=np.empty((3,3))
    for i in range(3):
      for j in range(3):
        self.K[i,j]=self._inner_strain(self.ebasis[i],self.ebasis[j],self.Cc,g.nuc,self.Gc)+2*self._inner_strain(self.ebasis[i],self.ebasis[j],self.Cs,g.nus,self.Gs)
    assert np.linalg.eigvalsh(self.K).min()>0
    # base support energy coefficient U = kb*A^2/2: n odd -> 6 gamma*pi^4 D_s a / b^3
    self.support=[(6*g.gamma_p*pi**4*self.Ds*g.a/g.b**3 if nn%2 else 0.) for nn in [g.n1,g.n2]]

  def integ(self,f,h):return integrate_product(f,h,self.g.a,self.g.b)
  def _inner_strain(self,e,f,C,nu,G):
    return C*(self.integ(e[0],f[0])+self.integ(e[1],f[1])+nu*(self.integ(e[0],f[1])+self.integ(e[1],f[0])))+G*self.integ(e[2],f[2])
  def _inner_bend(self,k,h,D,nu):
    return D*(self.integ(k[0],h[0])+self.integ(k[1],h[1])+nu*(self.integ(k[0],h[1])+self.integ(k[1],h[0]))+(1-nu)/2*self.integ(k[2],h[2]))
  def _state(self,lam,W,Ap,Am):
    g=self.g
    qg=W*W+2*g.W0*W
    phx,phy=self.fx
    # source from prescribed end shortening, no in-plane adjustable U,V,V0
    ex=-lam*ONE+qg/2*(phx*phx)
    ey=qg/2*(phy*phy)
    gg=qg*(phx*phy)
    core=(ex,ey,gg)
    steel=[]
    for sign,amp,idx in [(1,Ap,0),(-1,Am,1)]:
      px,py=self.lp[idx]
      ht=(W+g.W0)*amp
      local=(ex+amp*amp/2*px*px+sign*ht*phx*px+sign*self.zs*W*self.kg[0],
            ey+amp*amp/2*py*py+sign*ht*phy*py+sign*self.zs*W*self.kg[1],
            gg+amp*amp*px*py+sign*ht*(phx*py+phy*px)+sign*self.zs*W*self.kg[2])
      k=(W*self.kg[0]+sign*amp*self.lk[idx][0],W*self.kg[1]+sign*amp*self.lk[idx][1],W*self.kg[2]+sign*amp*self.lk[idx][2])
      steel.append((local,k))
    return core,steel
  def _inner_stress(self,e,der,C,nu,G):return self._inner_strain(e,der,C,nu,G)
  def assemble(self,lam,W,Ap,Am,grad=True):
    g=self.g
    core,steel=self._state(lam,W,Ap,Am)
    # explicit f_i = dU/dq_i at u=0
    f=np.array([self._inner_stress(core,d,self.Cc,g.nuc,self.Gc)+sum(self._inner_stress(e,d,self.Cs,g.nus,self.Gs) for e,k in steel) for d in self.ebasis])
    uv=-np.linalg.solve(self.K,f)
    core=tuple(core[k]+sum(uv[i]*self.ebasis[i][k] for i in range(3)) for k in range(3))
    steel=[(tuple(e[k]+sum(uv[i]*self.ebasis[i][k] for i in range(3)) for k in range(3)),kk) for e,kk in steel]
    energy=.5*self._inner_strain(core,core,self.Cc,g.nuc,self.Gc)+.5*self._inner_bend(tuple(W*x for x in self.kg),tuple(W*x for x in self.kg),self.Dc,g.nuc)
    for idx,(e,k) in enumerate(steel):
      energy+=.5*self._inner_strain(e,e,self.Cs,g.nus,self.Gs)+.5*self._inner_bend(k,k,self.Ds,g.nus)
    energy+=.5*(self.support[0]*Ap**2+self.support[1]*Am**2)
    # end reaction from average axial strain (integrated membrane Nx)
    nx=self.Cc*self.integ(core[0]+g.nuc*core[1],ONE)
    for e,k in steel:nx+=self.Cs*self.integ(e[0]+g.nus*e[1],ONE)
    P=-nx/g.a
    # dU/dW and dU/dA at stationary in-plane vars, envelope theorem
    if not grad:return energy,uv,P
    phx,phy=self.fx
    H=W+g.W0
    dcore=(H*phx*phx,H*phy*phy,2*H*phx*phy)
    rw=self._inner_stress(core,dcore,self.Cc,g.nuc,self.Gc)+self._inner_bend(tuple(W*x for x in self.kg),self.kg,self.Dc,g.nuc)
    ras=[]
    for idx,(sign,amp) in enumerate(((1,Ap),(-1,Am))):
      e,k=steel[idx];px,py=self.lp[idx];lk=self.lk[idx]
      dw=(dcore[0]+sign*amp*phx*px+sign*self.zs*self.kg[0],dcore[1]+sign*amp*phy*py+sign*self.zs*self.kg[1],dcore[2]+sign*amp*(phx*py+phy*px)+sign*self.zs*self.kg[2])
      da=(amp*px*px+sign*H*phx*px,amp*py*py+sign*H*phy*py,2*amp*px*py+sign*H*(phx*py+phy*px))
      rw+=self._inner_stress(e,dw,self.Cs,g.nus,self.Gs)+self._inner_bend(k,self.kg,self.Ds,g.nus)
      ra=self._inner_stress(e,da,self.Cs,g.nus,self.Gs)+self._inner_bend(k,tuple(sign*h for h in lk),self.Ds,g.nus)+self.support[idx]*amp
      ras.append(ra)
    return np.array([rw,ras[0],ras[1]]),energy,uv,P

  def solve(self,Delta,previous=None):
    lam=Delta/self.g.a
    b=self.g.b
    x0=np.array(previous if previous is not None else (b*0.00001,0.0,0.0))
    scales=np.array([b,b,b],float)
    f=lambda z: self.assemble(lam,*(z*scales))[0]/(self.g.Es*self.g.ts) # divide only constant
    # if one sided cannot guarantee nonnegative A; unconstrained solve as algebraic diagnostic
    sol=root(f,x0/scales,method='hybr',tol=1e-8)
    if not sol.success and np.max(abs(f(sol.x)))>1e-7:return {'ok':False,'message':sol.message,'res':float(np.max(abs(f(sol.x))))}
    x=sol.x*scales
    _,en,uv,P=self.assemble(lam,*x)
    return {'ok':True,'Delta':Delta,'lambda':lam,'W':x[0],'Aplus':x[1],'Aminus':x[2],'U':uv[0],'V0':uv[1],'V':uv[2],'P_MN':P/1e6,'res':float(np.max(abs(f(sol.x))))}

if __name__=='__main__':
  g=Geometry(a=10000,b=5000,W0=12.5,gamma_p=1,m1=2,n1=1,m2=2,n2=1)
  model=Model(g)
  print('K',model.K)
  print('supports',model.support)
  x=None
  for d in [0,1,5,10,20,30,40]:
    y=model.solve(d,x)
    print(y)
    if y.get('ok'):x=[y['W'],y['Aplus'],y['Aminus']]

"""Concentrated-rotation 3-/5-point BH100 R16 replacement, analytic 1D piecewise polynomial x Fourier integrals.
No spatial quadrature, no empirical calibration, no material nonlinearity.
Three existing global amplitudes C,U,V. Geometric hinge widths are explicit inputs, not fitted.
"""
from pathlib import Path
from fractions import Fraction as Q
from functools import lru_cache
import math, itertools, csv, time, sys
import numpy as np
import mpmath as mp
import sympy as sp
from scipy.optimize import root
from collections import defaultdict
P=Path('/mnt/data'); B=5000.; L=10000.; C0=12.5
EC=43400.; NUC=.30; TC=42.; ES=206000.; NUS=.30; TS=4.
mp.mp.dps=45
# Energy polynomial keys D,C,U,V
ZERO=(0,0,0,0)
NMODE=4  # 0: phi, 1: chi, 2: top local, 3: -bottom local


def poly_add(a,b,coef=1):
 out=defaultdict(list)
 for k,v in a.items():out[k].extend(v)
 for k,v in b.items():out[k].extend([(coef*c,x,z) for c,x,z in v])
 return dict(out)

def term(coef, exp=ZERO,xf=(),zf=()):return {exp:[(coef,tuple(xf),tuple(zf))]}

def poly_scale(a,k):return {m:[(k*c,x,z) for c,x,z in v] for m,v in a.items()}

def poly_mul(a,b):
 o=defaultdict(list)
 for ka,va in a.items():
  for kb,vb in b.items():
   key=tuple(x+y for x,y in zip(ka,kb))
   for c,x,z in va:
    for d,u,v in vb:o[key].append((c*d,x+u,z+v))
 return dict(o)

def P2(a):return poly_mul(a,a)

class OneD:
 def __init__(self,mode,width0,widthh,alpha):
  self.mode=mode;self.d0=width0;self.dh=widthh;self.alpha=alpha
  self.knots=sorted({0.,1.,width0,.5-widthh,.5+widthh,.675,.9})
  if mode in ('three','three_c2'):self.m0=-1/(1-width0/2);self.dm=0.
  elif mode in ('five','five_c2'):
   # F(.5)=alpha, F(1)=0, F'(0)=0, all else exactly linear outside bands
   A_h=.5-width0/2; B_h=(3*widthh/16 if mode=='five_c2' else widthh/4)
   A_1=1-width0/2; B_1=.5
   m0,dm=np.linalg.solve([[A_h,B_h],[A_1,B_1]],[alpha-1,-1.])
   self.m0=float(m0);self.dm=float(dm)
  elif mode=='sine':self.m0=0;self.dm=0
  else: raise ValueError(mode)

 def seg(self,s,mode,deriv=0):
  """Return at 1D point s dict of rational pi-frequency -> polynomial in s.
  Frequencies e^(i*pi*freq*s). Physical length scale derivative applied separately.
  """
  if mode==0:  # orig cosine
   base={Q(1,2):np.array([.5+0j]),Q(-1,2):np.array([.5+0j])}
  elif mode==1:
   if self.mode=='sine':base={Q(1,2):np.array([.5+0j]),Q(-1,2):np.array([.5+0j])}
   else:
    d0=self.d0; dh=self.dh; h=.5
    if s<d0: # C1 quadratic or C2 quartic curvature band
     A=(np.array([0.,0.,0.,1/d0**2,-.5/d0**3]) if self.mode.endswith('c2') else np.array([0.,0.,1/(2*d0)]))
    else: A=np.array([-d0/2.,1.])
    if self.mode in ('five','five_c2'):
     if s<h-dh:Bpol=np.array([0.])
     elif s<h+dh:
      if self.mode=='five_c2':
       t=np.polynomial.Polynomial([(dh-h)/(2*dh),1/(2*dh)])
       Bpol=(2*dh*(t**3-.5*t**4)).coef
      else:Bpol=np.array([(dh-h)**2/(4*dh),(dh-h)/(2*dh),1/(4*dh)])
     else:Bpol=np.array([-h,1.])
    else:Bpol=np.array([0.])
    size=max(3,len(A),len(Bpol))
    pol=np.zeros(size)
    pol[0]=1;pol[:len(A)]+=self.m0*A;pol[:len(Bpol)]+=self.dm*Bpol
    base={Q(0):pol.astype(complex)}
  elif mode==2: # top local shape x positive part
   if s>.675:base={}
   else:base={Q(0):np.array([1.+0j]),Q(40,9):np.array([.5+0j]),Q(-40,9):np.array([.5+0j])}
  elif mode==3: # bottom signed local shape x
   if s>.9:base={}
   else:base={Q(0):np.array([-1.+0j]),Q(40,9):np.array([.5+0j]),Q(-40,9):np.array([.5+0j])}
  elif mode==4: # local z for both top/bot
   base={Q(0):np.array([1.+0j]),Q(9):np.array([.5+0j]),Q(-9):np.array([.5+0j])}
  else:raise ValueError(mode)
  if deriv==0:return base
  for _ in range(deriv):
   new={}
   for f,pol in base.items():
    pp=np.zeros(len(pol),dtype=complex)
    if len(pol)>1:pp[:-1]+=pol[1:]*np.arange(1,len(pol))
    pp+=1j*math.pi*float(f)*pol
    new[f]=pp
   base=new
  return base

class Integrals:
 def __init__(self,profile,d0,dh,alpha=1/math.sqrt(2)):
  self.profile=OneD(profile,d0,dh,alpha)
  self.cache={};self.eval_cache={};self.prim_cache={}
  self.breakpoints=self.profile.knots
  self.start=time.perf_counter()

 def basis_mode(self,direction,mode,order,s):
  # 0 phi cos cos; 1 chi F F; 2 top x TZ; 3 signed bottom x TZ
  m=(4 if direction=='z' and mode in (2,3) else mode)
  return self.profile.seg(s,m,order)

 def primitive(self,f,n,a,b):
  key=(f,n,a,b)
  if key in self.prim_cache:return self.prim_cache[key]
  aa=mp.mpf(str(a));bb=mp.mpf(str(b));
  if f==0:v=(bb**(n+1)-aa**(n+1))/(n+1)
  else:
   k=mp.pi*mp.mpf(f.numerator)/f.denominator; z=1j*k
   v=(mp.exp(z*bb)-mp.exp(z*aa))/z
   for j in range(1,n+1):v=(bb**j*mp.exp(z*bb)-aa**j*mp.exp(z*aa))/z-j*v/z
  val=complex(v);self.prim_cache[key]=val
  return val

 def integrate_factors(self,direction,factors):
  key=(direction,tuple(sorted(factors)))
  if key in self.cache:return self.cache[key]
  if not factors:return 1.
  acc=0j
  for a,b in zip(self.breakpoints[:-1],self.breakpoints[1:]):
   center=(a+b)/2
   combos={Q(0):np.array([1.+0j])}
   for mode,order in factors:
    v=self.basis_mode(direction,mode,order,center)
    new={}
    for f,c in combos.items():
     for g,d in v.items():
      j=f+g
      term=np.polynomial.polynomial.polymul(c,d)
      if j in new:
       length=max(len(term),len(new[j]));arr=np.zeros(length,dtype=complex)
       arr[:len(term)]+=term;arr[:len(new[j])]+=new[j];new[j]=arr
      else:new[j]=term
    combos=new
    if not combos:break
   for f,co in combos.items():
    for n,c in enumerate(co):
     if abs(c)>1e-15:acc+=c*self.primitive(f,n,a,b)
  if abs(acc.imag)>2e-6*max(abs(acc.real),1.):raise RuntimeError(f'integral imaginary {direction} {factors}: {acc}')
  self.cache[key]=acc.real
  return acc.real

 def eval_factors(self,direction,factors,s):
  key=(direction,tuple(sorted(factors)),round(s,12))
  if key in self.eval_cache:return self.eval_cache[key]
  v=1.+0j
  for mode,order in factors:
   part=self.basis_mode(direction,mode,order,s)
   val=sum(np.polynomial.polynomial.polyval(s,p)*np.exp(1j*math.pi*float(f)*s) for f,p in part.items())
   v*=val
  if abs(v.imag)>1e-6*max(1,abs(v.real)):raise RuntimeError(('ribimag',v,key))
  self.eval_cache[key]=v.real
  return v.real

 def area(self,pol):
  out=defaultdict(float)
  for m,terms in pol.items():
   for c,xf,zf in terms:
    if c:
     ix=self.integrate_factors('x',xf);iz=self.integrate_factors('z',zf)
     out[m]+=c*ix*iz*B*L/1000
  return dict(out) # kN mm

 def rib(self,pol,sx):
  out=defaultdict(float)
  for m,terms in pol.items():
   for c,xf,zf in terms:
    if c:
     ix=self.eval_factors('x',xf,sx);iz=self.integrate_factors('z',zf)
     out[m]+=c*ix*iz*L/1000
  return dict(out)


def integrate_energy(profile,d0,dh,alpha=1/math.sqrt(2)):
 I=Integrals(profile,d0,dh,alpha)
 I.components={}
 E=defaultdict(float)
 def add(d,fac):
  for k,v in d.items():E[k]+=fac*v
 # physical derivatives: sign effects vanish in energy terms of even parity
 def modes(mode,orderX,orderZ,physical):
  return term(physical, exp=(0,1,0,0) if mode==1 else ((0,0,1,0) if mode==2 else ((0,0,0,1) if mode==3 else ZERO)),xf=((mode,orderX),),zf=((mode,orderZ),))
 for name,es,nu,t,local in [('UHPC',EC,NUC,TC,None),('TOP',ES,NUS,TS,2),('BOTTOM',ES,NUS,TS,3)]:
  before=dict(E)
  wx=poly_add(modes(0,1,0,C0*2/B),modes(1,1,0,2/B))
  wz=poly_add(modes(0,0,1,C0*2/L),modes(1,0,1,2/L))
  if local is not None:
   wx=poly_add(wx,modes(local,1,0,2/B));wz=poly_add(wz,modes(local,0,1,2/L))
  wx0=modes(0,1,0,C0*2/B);wz0=modes(0,0,1,C0*2/L)
  gx=poly_scale(poly_add(P2(wx),P2(wx0),-1),.5)
  gz=poly_scale(poly_add(P2(wz),P2(wz0),-1),.5)
  gam=poly_add(poly_mul(wx,wz),poly_mul(wx0,wz0),-1)
  ez=poly_add(gz,term(-1/L,(1,0,0,0)))
  s=poly_add(gx,gz,nu)
  # exact lower-dimensional lambda condensed version
  add(I.area(P2(ez)),es*t/2)
  add(I.area(P2(s)),es*t/(2*(1-nu**2)))
  s_int=I.area(s)
  for a,va in s_int.items():
   for b,vb in s_int.items():
    k=tuple(x+y for x,y in zip(a,b))
    E[k]-=es*t/(2*(1-nu**2))*va*vb*1000/(B*L) # area() unit kNmm; restore 1e3
  add(I.area(P2(gam)),es*t/(4*(1+nu)))
  I.components[name+'_mem']={k:E[k]-before.get(k,0.) for k in E}
  before_bend=dict(E)
  bx=modes(1,2,0,4/B**2);bz=modes(1,0,2,4/L**2);bs=modes(1,1,1,4/(B*L))
  if local is not None:
   bx=poly_add(bx,modes(local,2,0,4/B**2));bz=poly_add(bz,modes(local,0,2,4/L**2));bs=poly_add(bs,modes(local,1,1,4/(B*L)))
  bend=poly_add(P2(bx),P2(bz))
  bend=poly_add(bend,poly_mul(bx,bz),2*nu)
  bend=poly_add(bend,P2(bs),2*(1-nu))
  add(I.area(bend),es*t**3/(24*(1-nu**2)))
  I.components[name+'_bend']={k:E[k]-before_bend.get(k,0.) for k in E}
  print('PART',profile,d0,dh,name,'moments',len(I.cache), 'seconds',round(time.perf_counter()-I.start,2),flush=True)
 # ribs at nine original x positions
 before_ribs=dict(E)
 for u in [-.3375,-.1125,.1125,.3375,0.,-.225,.225,-.45,.45]:
  sx=2*abs(u)
  zz=poly_add(modes(0,0,1,C0*2/L),modes(1,0,1,2/L))
  z0=modes(0,0,1,C0*2/L)
  gz=poly_scale(poly_add(P2(zz),P2(z0),-1),.5)
  ez=poly_add(gz,term(-1/L,(1,0,0,0)))
  add(I.rib(P2(ez),sx),ES*164./2)
  kz=modes(1,0,2,4/L**2)
  add(I.rib(P2(kz),sx),ES*105998.666667/2)
 I.components['RIBS']={k:E[k]-before_ribs.get(k,0.) for k in E}
 E={k:v for k,v in E.items() if abs(v)>5e-13}
 print('TOTAL',profile,d0,dh,'monomials',len(E),'moments',len(I.cache),'rib',len(I.eval_cache),'sec',round(time.perf_counter()-I.start,2),flush=True)
 return E,I


def solve(E,profile,d0,dh,ds=(3,5,10,20,30),branch='CUV'):
 D,C,U,V=sp.symbols('D C U V',real=True)
 vars=(D,C,U,V)
 expr=sp.Add(*(sp.Float(v,17)*sp.prod(var**pw for var,pw in zip(vars,k)) for k,v in E.items()))
 grad=sp.lambdify(vars,sp.Matrix([sp.diff(expr,x) for x in (C,U,V)]),'numpy',cse=True)
 hess=sp.lambdify(vars,sp.hessian(expr,(C,U,V)),'numpy',cse=True)
 axial=sp.lambdify(vars,sp.diff(expr,D)/1000,'numpy',cse=True)
 pot=sp.lambdify(vars,expr,'numpy',cse=True)
 def G(d,q):return np.asarray(grad(d,*q),float).reshape(3)
 def H(d,q):return np.asarray(hess(d,*q),float).reshape(3,3)
 def Pforce(d,q):return float(axial(d,*q))
 refs={3:[12.8,1.3,1.45],5:[17.04,1.7,1.85],10:[27.5,2.7,3.0],20:[44.,4.,4.4],30:[57.,5.1,5.5]}
 last=np.asarray(refs[5],float);out=[]
 for d in ds:
  idx=[0,1,2] if branch=='CUV' else [0,1]
  def pose(y):return np.asarray(y if branch=='CUV' else [y[0],y[1],0.],float)
  solutions=[]
  for guess in (last[idx],np.asarray(refs.get(d,refs[5]))[idx],[max(2.,20*d/5),1.5*d/5,1.8*d/5][:len(idx)],last[idx]*1.25):
   r=root(lambda x:G(d,pose(x))[idx],guess,jac=lambda x:H(d,pose(x))[np.ix_(idx,idx)],tol=1e-11)
   q=pose(r.x); rr=np.max(np.abs(G(d,q)[idx]));e=np.linalg.eigvalsh(H(d,q)[np.ix_(idx,idx)]).min()
   if rr<5e-6 and min(q)>-1e-8 and e>1e-7 and (branch=='CUV' or G(d,q)[2]>=-1e-6):solutions.append((np.linalg.norm(q-last),q,rr,e))
  if not solutions:
   print('FAIL_ROOT',profile,d0,dh,d,branch,flush=True);continue
  _,q,r,e=min(solutions,key=lambda x:x[0]);last=q
  row=dict(profile=profile,d0=d0,dh=dh,branch=branch,Delta_mm=d,C_mm=q[0],U_mm=q[1],V_mm=q[2],P_MN=Pforce(d,q),residual_kN=r,hessian_min=e,Pi_kNmm=float(pot(d,*q)))
  print('ROOT',profile,d0,dh,branch,d,'q',np.round(q,4),'P',round(row['P_MN'],7),'res',r,'hess',e,flush=True)
  out.append(row)
 return out,expr

if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('--profile',default='three',choices=['three','five','sine','three_c2','five_c2']);parser.add_argument('--d0',type=float,default=.1);parser.add_argument('--dh',type=float,default=.1)
 a=parser.parse_args()
 E,I=integrate_energy(a.profile,a.d0,a.dh)
 out,expr=solve(E,a.profile,a.d0,a.dh)
 import pandas as pd
 pd.DataFrame(out).to_csv(P/f'BH100_集中转动_{a.profile}_{a.d0:g}_{a.dh:g}_三元解.csv',index=False)
 pd.DataFrame([{'expD_C_U_V':str(k),'coef_kNmm':v} for k,v in sorted(E.items())]).to_csv(P/f'BH100_集中转动_{a.profile}_{a.d0:g}_{a.dh:g}_势能系数.csv',index=False)

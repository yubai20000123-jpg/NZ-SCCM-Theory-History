"""Low-param mixed complementary energy for BH100, verified by exact Fourier integration.
Only 3 external modes C,U,V; 5 internal stress scalars (mean axial force, 3 Airy membrane
modes, 1 bending moment amplitude). Enforce N-M limit at nine predefined locations.
Exact analytic spatial integration; SLSQP only in 5-dimensional coefficient space.
Trial capacity assumes independent directional normal-stress bounds; not full multiaxial yield.
"""
import numpy as np
import sys,time
from scipy.optimize import minimize,root
sys.path.insert(0,'/mnt/data')
import r16_b400_stress_audit_v1 as a
import R16_B400_九控制_静力许可Airy闭合 as m
from R16_B400_九控制_Airy截面NM能力检查 import coord
E,nu,t,_=a.param['UHPC']; B,L=a.B,a.L
Et=E*t; D0=E*t**3/(12*(1-nu**2)); fc,ft=141.,7.3
phi=a.phi
# normalized basis for 4 membrane coefficients: n0/1000, dimensional Airy coef /100
Nbasis=[]
Nzero=a.Fourier()
Nunit=a.Fourier({(a.F(0),a.F(0)):1})
Nbasis.append((Nzero,-1000*Nunit,Nzero)) # NX,NZ,NS
for fi in m.basis:
 Nbasis.append((Et*100*fi.deriv('Z').deriv('Z'), Et*100*fi.deriv('X').deriv('X'),-Et*100*fi.deriv('X').deriv('Z')))
# bending mode normalized b/50, with M_bend(C=50)
kbz=-50*phi.deriv('Z').deriv('Z'); kbx=-50*phi.deriv('X').deriv('X'); kbs=-100*phi.deriv('X').deriv('Z')
Mbasis=(D0*(kbz+nu*kbx), D0*(kbx+nu*kbz), D0*(1-nu)/2*kbs) # MZ,MX,MS

def membrane_H(x,y):
 NX,NZ,NS=x;PX,PZ,PS=y
 return m.area((NZ*PZ+NX*PX-nu*(NZ*PX+NX*PZ)+2*(1+nu)*NS*PS)/(Et))/1000
H=np.zeros((5,5))
for i in range(4):
 for j in range(4):H[i,j]=membrane_H(Nbasis[i],Nbasis[j])
MZ,MX,MS=Mbasis
H[4,4]=m.area((MZ*MZ+MX*MX-2*nu*MZ*MX)/(D0*(1-nu**2))+2*MS*MS/(D0*(1-nu)))/1000

def geom_kin(delta,C):
 # delta: mm, C: mm
 w=(a.C0+C)*phi
 ez,ex,g,kz,kx,ks=a.strain_part(w,delta,0.0)
 return ez,ex,g,kz,kx,ks

def lin(delta,C):
 ez,ex,g,kz,kx,ks=geom_kin(delta,C)
 out=np.zeros(5)
 for i,(NX,NZ,NS) in enumerate(Nbasis):out[i]=m.area(NZ*ez+NX*ex+NS*g)/1000
 out[4]=m.area(MZ*kz+MX*kx+MS*ks)/1000
 return out

def lin_grad(delta,C):
 w=(a.C0+C)*phi
 ezc=w.deriv('Z')*phi.deriv('Z')
 exc=w.deriv('X')*phi.deriv('X')
 gc=w.deriv('Z')*phi.deriv('X')+w.deriv('X')*phi.deriv('Z')
 kz=-phi.deriv('Z').deriv('Z');kx=-phi.deriv('X').deriv('X');ks=-2*phi.deriv('X').deriv('Z')
 out=np.zeros(5)
 for i,(NX,NZ,NS) in enumerate(Nbasis):out[i]=m.area(NZ*ezc+NX*exc+NS*gc)/1000
 out[4]=m.area(MZ*kz+MX*kx+MS*ks)/1000
 return out

# capacity quadratic inequalities at 9 controls and 2 directions: Mmax(N) +/- M>=0
site=[]
for name,(u,v) in coord.items():
 for d in ('X','Z'):
  n=np.zeros(5);mb=np.zeros(5)
  for i,(NX,NZ,NS) in enumerate(Nbasis):n[i]=float((NX if d=='X' else NZ)(u,v))
  mb[4]=float((MX if d=='X' else MZ)(u,v))
  site.append((name,d,n,mb))
S=fc+ft; Ncenter=(ft-fc)*t/2

def capacity(x):
 arr=[]
 for name,d,n,mb in site:
  N=n@x;M=mb@x
  Mmax=S*t*t/8-(N-Ncenter)**2/(2*S)
  arr.extend([(Mmax-M)/1000,(Mmax+M)/1000])
 return np.array(arr)
def capacity_jac(x):
 rows=[]
 for name,d,n,mb in site:
  N=n@x
  der=-(N-Ncenter)/S*n
  rows.extend([(der-mb)/1000,(der+mb)/1000])
 return np.array(rows)

# closed form (unconstrained) mixed stress stationarity

def free_state(delta,C):return np.linalg.solve(H,lin(delta,C))

def solve_inner(delta,C,init=None,maxiter=150,ftol=1e-11):
 l=lin(delta,C); xfree=np.linalg.solve(H,l)
 if capacity(xfree).min()>=-1e-9:return xfree,True,0,0.0
 # normalize objective such that scales O(1-100)
 scl=10000.
 def fun(x):return (0.5*(x-xfree)@H@(x-xfree))/scl
 def jac(x):return H@(x-xfree)/scl
 con={'type':'ineq','fun':capacity,'jac':capacity_jac}
 guesses=[xfree,init if init is not None else xfree, np.r_[xfree[:4],0.7*xfree[4]], np.zeros(5)]
 results=[]
 for initial in guesses:
  res=minimize(fun,initial,jac=jac,constraints=[con],method='SLSQP',options={'maxiter':maxiter,'ftol':ftol,'disp':False})
  viol=min(capacity(res.x));results.append((viol,fun(res.x),res))
  if res.success and viol>-1e-5:return res.x,True,res.nit,fun(res.x)
 feasible=sorted([q for q in results if q[0]>-1e-5],key=lambda q:q[1]);
 if feasible:res=feasible[0][2];return res.x,True,res.nit,fun(res.x)
 best=sorted(results,key=lambda q:q[0],reverse=True)[0][2]
 return best.x,False,best.nit,fun(best.x)

def forces(x):
 NX=a.Fourier();NZ=a.Fourier();NS=a.Fourier()
 for j,(nx,nz,ns) in enumerate(Nbasis):
  NX+=x[j]*nx;NZ+=x[j]*nz;NS+=x[j]*ns
 return NX,NZ,NS

def capacity_detail(x):
 rows=[]
 for name,d,n,mb in site:
  N=n@x;M=mb@x;Mmax=S*t*t/8-(N-Ncenter)**2/(2*S)
  rows.append(dict(site=name,axis=d,N=N,M=M,Mmax=Mmax,margin=Mmax-abs(M),utilization=abs(M)/Mmax if Mmax>0 else np.nan))
 return rows

def mixed_core_R(delta,C,x):return lin_grad(delta,C)@x

def new_residual(q,delta,x=None,active=None):
 C,U,V=q
 if x is None:x,ok,_,_=solve_inner(delta,C)
 else:ok=True
 r=a.rf(q,delta).copy();r[0]+=mixed_core_R(delta,C,x)-m.core_old_C_vir(delta,C)
 return r,x,ok

def new_P(q,delta,x=None):
 if x is None:x,ok,_,_=solve_inner(delta,q[0]);
 # l_delta from basis and dx= -1/L, so kN force from potential /1000
 pcore=-m.area(forces(x)[1])/L/1e6
 _,pieces,_=a.internal_virtual(delta,*q)
 return pcore+sum(pieces[1:])

def stablecheck(q,delta,act=(0,1,2)):
 # reduced potential might have kink when active set changes; finite differences of residual diagnostic only
 rr,x,ok=new_residual(q,delta)
 if not ok:return False,np.nan,np.nan
 J=np.zeros((3,3));h=2e-4
 for k in act:
  xp=q.copy();xm=q.copy();xp[k]+=h;xm[k]-=h
  rp,_,okp=new_residual(xp,delta);rm,_,okm=new_residual(xm,delta)
  if not(okp and okm):return False,np.nan,np.nan
  J[:,k]=(rp-rm)/(2*h)
 K=0.5*(J[np.ix_(act,act)]+J[np.ix_(act,act)].T)
 mine=np.linalg.eigvalsh(K)[0]
 kkt=rr[2] if 2 not in act else 0
 return bool(mine>0 and kkt>=-1e-6),mine,kkt

if __name__=='__main__':
 print('H:',H,'eig=',np.linalg.eigvalsh(H),flush=True)
 for delta,C in [(5.,35.7883),(6.9033813,45.7492),(10.,59.6136),(20.,93.7557)]:
  ts=time.time();xf=free_state(delta,C);x,ok,it,cost=solve_inner(delta,C)
  print('state',delta,C,'free',xf,'free cap min',capacity(xf).min(),'new',x,'ok',ok,'iter',it,'cap min',capacity(x).min(),'cost',cost,'ms',1e3*(time.time()-ts),flush=True)
  print('tight:', sorted(capacity_detail(x),key=lambda r:r['margin'])[:4],flush=True)

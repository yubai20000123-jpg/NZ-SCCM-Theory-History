"""Purple two-mode re-port / mechanism audit.

Source mechanical engine: 2026-10-31 purple_two_mode.Model (seven Lagrange
nodes, projected RMS Mises, thickness chords and split vertex, elastic D
restoration). Replaces solely old 2-mode membrane cap with geometry-derived
mode-specific formula and changes e_cr reference to exact local Rayleigh
quotient. No surface quadrature and no UHPC/PBL.
This is a stated *new 2-mode purple extension*, not an exact replication of
original 2026-10-25 one-mode formula.
"""
import os,sys,math, csv
import numpy as np
from scipy.optimize import root,brentq
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from purple_base_lateral import Model, Params, f

class Corrected(Model):
 def __init__(self, p):
  super().__init__(p)
  self.ecr_modes=[]
  for shape in (self.phi,self.psi):
   xx=f.deriv(f.deriv(shape,'x',p.b),'x',p.b)
   yy=f.deriv(f.deriv(shape,'y',p.a),'y',p.a)
   xy=f.deriv(f.deriv(shape,'x',p.b),'y',p.a)
   dy=f.deriv(shape,'y',p.a)
   bending=f.inner(xx,xx)+f.inner(yy,yy)+2*p.nu*f.inner(xx,yy)+2*(1-p.nu)*f.inner(xy,xy)
   geometrical=f.inner(dy,dy)
   self.ecr_modes.append(p.t*p.t*bending/(12*(1-p.nu*p.nu)*geometrical))
  self.ecr_modes=np.array(self.ecr_modes)
  self.old_ecr=self.ecr

 def audit_Qmin(self, state):
  q0=state['q0'];kv=state['kvec'];v=[]
  for j in range(7):
   c2=float(kv@self.Q11[j]@kv)
   c1=float(2*q0@self.Q01[j]@kv)
   c0=float(q0@self.Q00[j]@q0)
   vj=[c2/4-c1/2+c0,c2/4+c1/2+c0]
   if c2>0 and -.5<(-c1/(2*c2))<.5:vj.append(c0-c1*c1/(4*c2))
   v.append(min(vj))
  return min(v)

 def evalnew(self,d,W,A,variant='revised',strict_q=True):
  ss=super().evaluate(d,W,A,cap=False)
  if not ss['ok']:return ss
  q0=ss['q0'];p=self.p; n=ss['n'];
  ss['kvec']=np.array([W,A]); qmin=self.audit_Qmin(ss)
  if strict_q and qmin < -1e-7:
   return {'ok':False,'cause':f'signed Lagrange Q<0; min Q={qmin:.6g}'}
  U=p.W0+W;L=p.A0+A
  derivs=[np.array([0.,2*U,L,0.]),np.array([0.,0.,U,2*L])]
  # Nonuniform geometry is split into global, coupling and local parts.
  # The cross interaction is partitioned equally ONLY for capacity activation,
  # not for physical membrane power, which uses the full derivative.
  GW=np.array([q0[1],.5*q0[2],0.])
  GA=np.array([0.,.5*q0[2],q0[3]])
  geom_j=np.stack([self.geom_y@GW, self.geom_y@GA])
  mean_geom_y=np.array([self.geom_mean_y@GW,self.geom_mean_y@GA])
  mean_geom_x=np.array([self.geom_mean_x@GW,self.geom_mean_x@GA])
  gval=np.zeros((2,7));ind=np.zeros((2,7));cap_vec=np.zeros(2)
  for r,dr in enumerate(derivs):
   de=np.einsum('i,jik->jk',dr,self.m1)
   corth=float(self.omega@(de[:,1]+p.nu*de[:,0]))
   ind[r]=np.einsum('jk,jk->j',n,de)-corth*n[:,1]
   # Reproduce original PURPLE g=abs(eta*(a-corth)) in 1-mode symmetric limit.
   estrain=(np.abs(geom_j[r]-(mean_geom_y[r]+p.nu*mean_geom_x[r])) if variant!='bounded' else np.abs(self.geom_y@q0[1:]-(self.geom_mean_y+p.nu*self.geom_mean_x)@q0[1:]))
   er=self.ecr_modes[r] if variant!='old_ecr' else self.old_ecr
   gval[r]=np.maximum(0.,1-er/np.maximum(estrain,1e-30))
   if variant=='no_cap':gval[r]=0
   cap_vec[r]=-np.dot(self.omega,gval[r]*(np.maximum(ind[r],0.) if variant!='bounded' else np.minimum(np.maximum(ind[r],0.),np.maximum(np.einsum('jk,jk->j',n,de),0.))))
  old_parts=ss['parts'].copy()
  old_parts[:,3]=cap_vec
  ss.update(R=np.sum(old_parts,axis=1),parts=old_parts, g=gval, independent=ind, Qmin=qmin,
    ecrW=self.ecr_modes[0],ecrA=self.ecr_modes[1],cap=cap_vec)
  return ss

def solve_all(model,d,variant='revised',previous=None):
 p=model.p; Eps=model.evalnew
 # scaling: energy per area derivative of true e_m strain and bend
 scale=p.E*p.t/p.b**2
 found=[]
 def keep(w,a,kind):
  if w<0 or a<0:return
  ss=Eps(d,w,a,variant)
  if not ss.get('ok'):return
  rw,ra=ss['R'];
  if kind=='interior':
   if w<1e-7 or a<1e-7 or np.linalg.norm(ss['R'])>1e-7*scale:return
  elif kind=='A0':
   if abs(rw)>1e-7*scale or ra< -1e-8*scale:return
  elif kind=='W0':
   if abs(ra)>1e-7*scale or rw< -1e-8*scale:return
  else:return
  if any(math.hypot(w-u[0],a-u[1])<1e-3 for u in found):return
  found.append((w,a,kind,ss))
 # precise boundary scans with list of valid adjacent states; never bridge invalid
 for kind,lim,axis in [('A0',p.b*.12,0),('W0',max(p.t*100,p.b*.1),1)]:
  old=None
  for x in np.r_[0.,np.geomspace(1e-8,lim,115)]:
   s=Eps(d,float(x) if axis==0 else 0.,float(x) if axis==1 else 0.,variant)
   if not s.get('ok'):
    old=None
    continue
   rx=s['R'][axis]
   if old is not None and rx*old[1]<0:
    xa=old[0]
    try:
     val=brentq(lambda z:Eps(d,z,0.,variant)['R'][0] if axis==0 else Eps(d,0.,z,variant)['R'][1],xa,x,maxiter=60)
     keep(float(val) if axis==0 else 0.,float(val) if axis==1 else 0.,kind)
    except (ValueError,KeyError):pass
   if abs(rx)<1e-10*scale:keep(float(x) if axis==0 else 0.,float(x) if axis==1 else 0.,kind)
   old=(float(x),float(rx))
 # interior seeds from physical scales + continuation; no black-box root acceptance
 xseeds=[]
 if previous:
  for w,a,*rest in previous:
   if w>0 and a>0:xseeds.append((w,a))
 for w in [p.W0*.1,p.W0,p.W0*4,p.W0*12]:
  for a in [p.A0, p.t*.25,p.t*2,p.t*8,p.t*24]:xseeds.append((w,a))
 for w0,a0 in xseeds:
  def residual(x):
   # roots may briefly explore negative amplitudes during Newton but residual is mathematical;
   # accept only positive-root candidates at the end.
   s=Eps(d,float(x[0]),float(x[1]),variant)
   return s['R']/scale if s.get('ok') else np.array([1e5,1e5])
  try:
   sol=root(residual,np.array([w0,a0]),method='hybr',options={'maxfev':120})
   if np.all(np.isfinite(sol.x)):keep(sol.x[0],sol.x[1],'interior')
  except (ValueError,ArithmeticError):pass
 return found

def main():
 pdir=os.path.dirname(os.path.abspath(__file__))
 ds=[.0001,.0002,.0004,.0008,.0012,.0018,.0026,.004]
 out=[]
 for b in [2500.,5000.]:
  model=Corrected(Params(b=b,a=b))
  print('CRITICAL',b,'global',model.ecr_modes[0],'local',model.ecr_modes[1],flush=True)
  previous=None
  for d in ds:
   solutions=solve_all(model,d,variant='bounded',previous=previous)
   previous=solutions
   print('RESULT',b,d,len(solutions),[(round(w,3),round(a,3),k,round(s['MN'],4)) for w,a,k,s in solutions],flush=True)
   if not solutions:out.append(dict(b=b,d=d,kind='none'))
   for w,a,kind,s in solutions:
    vals=dict(b=b,d=d,W=w,A=a,kind=kind,P_MN=s['MN'],sigma_MPa=s['sigma'],qmin=s['Qmin'],chi=s['chi'],R_W=s['R'][0],R_A=s['R'][1],ecr_global=s['ecrW'],ecr_local=s['ecrA'],
    capW=s['cap'][0],capA=s['cap'][1],memW=s['parts'][0,0],memA=s['parts'][1,0],bendW=s['parts'][0,1],bendA=s['parts'][1,1],D_W=s['parts'][0,2],D_A=s['parts'][1,2],gWmax=max(s['g'][0]),gAmax=max(s['g'][1]))
    out.append(vals)
 with open(os.path.join(pdir,'lateral_bounded_roots.csv'),'w',newline='') as fp:
  cols=['b','d','W','A','kind','P_MN','sigma_MPa','qmin','chi','R_W','R_A','ecr_global','ecr_local','capW','capA','memW','memA','bendW','bendA','D_W','D_A','gWmax','gAmax']
  writer=csv.DictWriter(fp,cols);writer.writeheader();writer.writerows(out)

if __name__=='__main__':main()

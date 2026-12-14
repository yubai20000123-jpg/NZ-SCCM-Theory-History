"""BH100 zero-width concentrated-interface 3-/5-point mechanism preliminary execution.
Hybrid kinematics: faceted UHPC, smooth original-R16 steel/ribs meeting at 5-point controls.
No numerical spatial quadrature: facet elastic analytic area integrals; line-segment
representative strain uses exact F² average over physical 5-point control spans;
through-thickness 53-point UHPC envelope exact piecewise polynomial integration.
No fitting to FEM or hinge-width tuning. Gauge = physical point spacing, NOT band width.
This is a disclosed structural surrogate, not 3D CDP, strong equilibrium or Pu claim.
"""
import sys, math, time, importlib.util, csv
from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd
from scipy.optimize import root
from scipy.linalg import eigvalsh
import sympy as sp
from fractions import Fraction as Q
P=Path('/mnt/data');sys.path.insert(0,str(P))
from importlib import import_module
m=import_module('BH100_五点集中转动_精确解析三元模型')
mat=import_module('BH100_INP_材料多折线重构')
B,L,t,E,nu,C0=m.B,m.L,m.TC,m.EC,m.NUC,m.C0
Dplate=E*t**3/12 # coherent 1D normal-line law EI; separate facet torsion uses plate D
alpha=1/math.sqrt(2)
raw_init=m.OneD.__init__;raw_seg=m.OneD.seg

def new_init(self,mode,width0,widthh,alpha0):
    if mode.startswith('zero'):
        raw_init(self,'sine',width0,widthh,alpha0)
        self.mode=mode; self.knots=sorted(set(self.knots+[.5]))
    else:raw_init(self,mode,width0,widthh,alpha0)

def new_seg(self,s,mode,deriv=0):
    if mode==1 and self.mode.startswith('zero'):
        if self.mode=='zero3':
            slope=-1.;base=np.array([1.,-1.])
        elif s<.5:
            slope=2*(alpha-1);base=np.array([1.,slope])
        else:
            slope=-2*alpha;base=np.array([2*alpha,slope])
        for _ in range(deriv):base=np.polynomial.polynomial.polyder(base)
        if len(base)==0:base=np.array([0.])
        return {Q(0):base.astype(complex)}
    return raw_seg(self,s,mode,deriv)

m.OneD.__init__=new_init;m.OneD.seg=new_seg

E_sine,I_sine=m.integrate_energy('sine',.1,.1)
steel={}
for name in ('TOP_mem','TOP_bend','BOTTOM_mem','BOTTOM_bend','RIBS'):
    for k,v in I_sine.components[name].items():steel[k]=steel.get(k,0)+v

Evars=sp.symbols('d c u v')
def polyval(exps):
    exp=sp.Add(*[sp.Float(v,17)*sp.prod(q**p for q,p in zip(Evars,k)) for k,v in exps.items() if abs(v)>1e-13])
    return exp

steel_expr=polyval(steel)
steel_grad=sp.lambdify(Evars,sp.Matrix([sp.diff(steel_expr,x) for x in Evars]),'numpy',cse=True)
steel_hess=sp.lambdify(Evars,sp.hessian(steel_expr,Evars),'numpy',cse=True)
steel_energy=sp.lambdify(Evars,steel_expr,'numpy',cse=True)

uq=mat.UniAxial()
from BH100_零宽界面_面积分解析核 import exact_surface_integral
# Integrals exact for F(s) linear on physical control intervals.
def moment_f(p,q,a,b):
    # F(a)=p,F(b)=q, average F^2 and average F
    return (p*p+p*q+q*q)/3,(p+q)/2

def data_profile(profile):
    if profile=='zero5':
        nodes=[0.,.5,1.];Fvals=[1.,alpha,0.];
        slopes=np.array([2*(alpha-1), -2*alpha]);
        normal=[(0.,.25,0.,slopes[0]),(.5,.5,slopes[0],slopes[1]),(1.,.25,slopes[1],0.)]
    else:
        nodes=[0.,1.];Fvals=[1.,0.];slopes=np.array([-1.]);
        normal=[(0.,.5,0.,-1.),(1.,.5,-1.,0.)]
    # control stations along full span: center + symmetric interior + boundary; Voronoi length
    # i: normalized coordinate 0=center; 1=outside. Weight total over both half-spans, adjusted central.
    if profile=='zero5':
        # center physical tributary L/4; each inner line L/4; each boundary L/8
        stations=[('center',1,.25,slopes[0],slopes[0],2*slopes[0]),
                  ('quarter',2,.25,slopes[0],slopes[1],slopes[1]-slopes[0]),
                  ('edge',2,.125,slopes[1],slopes[1],0.)]
    else:
        stations=[('center',1,.5,-1.,-1.,-2.),('edge',2,.25,-1.,-1.,0.)]
    # weighted sum station multiplicity * dimensionless tributary length = 1
    assert abs(sum(nn*wt for _,nn,wt,*_ in stations)-1)<1e-10
    segs=[]
    for a,b,v0,v1 in zip(nodes[:-1],nodes[1:],Fvals[:-1],Fvals[1:]):
        av,_=moment_f(v0,v1,a,b);segs.append((a,b,av))
    J0=sum((b-a)*av for a,b,av in segs)
    J1=sum((b-a)*slope**2 for (a,b,_),slope in zip(segs,slopes))
    return stations,segs,J0,J1

# Exact semi-analytical membrane energy from full faceted piecewise displacement and
# original von Karman geometry; no spatial numerical integration.

def get_faceted_energy(profile):
    eco,integrals=m.integrate_energy(profile,.1,.1)
    uhmem=integrals.components['UHPC_mem']
    uhtwist=integrals.components['UHPC_bend'] # faceted Fxx=Fzz=0 within facets; only torsion
    return uhmem,uhtwist

def facet_membrane_energy(profile):
    # Exact in-surface 2D elastic membrane energy, with the **faceted** C0 shape as
    # the common initial configuration. Requires only five 1D moments.
    stations,segs,J0,J1=data_profile(profile)
    if profile=='zero3':
        fs=[1.,0.];ns=[0.,1.]
    else:fs=[1.,alpha,0.];ns=[0.,.5,1.]
    J04=J14=Jcross=0.
    for i,(a,b,avF2) in enumerate(segs):
        f0,f1=fs[i:i+2];sl=(f1-f0)/(b-a)
        J04+=(b-a)*sum(f0**(4-k)*f1**k for k in range(5))/5
        J14+=(b-a)*sl**4
        Jcross+=(b-a)*sl**2*avF2
    dd,cc=Evars[:2]
    AA=cc*(cc+2*C0)
    avg_gz=(AA/2)*(4/L**2)*J0*J1
    avg_S=(AA/2)*4*J0*J1*(1/B**2+nu/L**2)
    mean_gz2=(AA**2/4)*(16/L**4)*J04*J14
    mean_S2=(AA**2/4)*16*(J04*J14*(1/B**4+nu**2/L**4)+2*nu*Jcross**2/(B**2*L**2))
    mean_gam2=AA**2*(16/(B**2*L**2))*Jcross**2
    expr=E*t*B*L/(2*1000)*((dd/L)**2-2*(dd/L)*avg_gz+mean_gz2)
    expr+=E*t*B*L/(2*1000*(1-nu**2))*(mean_S2-avg_S**2)
    expr+=E*t*B*L/(4*1000*(1+nu))*mean_gam2
    return {tuple(int(p) for p in exps):float(v) for exps,v in sp.Poly(sp.expand(expr),Evars).terms()}

results=[];notes=[]
for profile in ('zero5',):
    s=time.perf_counter();_,bend_twist=get_faceted_energy(profile);mem=facet_membrane_energy(profile)
    stations,segs,J0,J1=data_profile(profile)
    base=steel.copy()
    for group in (mem,bend_twist):
      for k,v in group.items():base[k]=base.get(k,0)+v
    base_expr=polyval(base)
    base_grad=sp.lambdify(Evars,sp.Matrix([sp.diff(base_expr,x) for x in Evars]),'numpy',cse=True)
    base_hess=sp.lambdify(Evars,sp.hessian(base_expr,Evars),'numpy',cse=True)
    base_fun=sp.lambdify(Evars,base_expr,'numpy',cse=True)
    # elastic rotational surface energy computed from the relative rotation of zero-width faces.
    # gauge ℓ=L/4 (five), L/2 (three), is control-point distance, not hinge width.
    gauge_z=L/(4 if profile=='zero5' else 2)
    gauge_x=B/(4 if profile=='zero5' else 2)
    rotshape=sum(nn*jump**2 for _,nn,wt,ml,mr,jump in stations if jump!=0.)
    # theta(s)= 2*C / L * jump * Ftransverse(s)
    # U= D/2ℓ ∫Gamma theta² ds with both X/Z orientations. 
    kbz = Dplate/2 /gauge_z * B*J0*(2/L)**2 * rotshape/1000
    kbx = Dplate/2 /gauge_x * L*J0*(2/B)**2 * rotshape/1000
    krot=kbz+kbx
    # UR=C²*krot.
    base_fun0=base_fun
    def state(d,q,kind='elastic'):
        c,u,v=q
        vals=np.array([d,c,u,v],float)
        ene=float(base_fun0(*vals))+krot*c*c
        grad=np.asarray(base_grad(*vals),float).reshape(4)
        grad[1]+=2*krot*c
        records=[]
        if kind=='nonlinear':
            AA=(c+c*0+2*C0)*c
            for label,ncopies,wt,ml,mr,jump in stations:
                slope_sq=(ml*ml+mr*mr)/2
                ell_z=L*wt
                for ss0,ss1,avF2 in segs:
                    # F(s) is linear across each real control span, so f=F(s)
                    # turns the surface integral into elementary polynomials,
                    # with material transition roots obtained from quadratics in f.
                    f_a=np.interp(ss0,[0.,.5,1.] if profile=='zero5' else [0.,1.],
                                    [1.,alpha,0.] if profile=='zero5' else [1.,0.])
                    f_b=np.interp(ss1,[0.,.5,1.] if profile=='zero5' else [0.,1.],
                                    [1.,alpha,0.] if profile=='zero5' else [1.,0.])
                    flo,fhi=min(f_a,f_b),max(f_a,f_b)
                    density=ncopies*ell_z*B*(ss1-ss0)/(fhi-flo)
                    acoef=-d/L
                    bcoef=.5*AA*(2/L)**2*slope_sq
                    ccoef=-(2/L)*jump*c/ell_z
                    vals=exact_surface_integral(acoef,bcoef,ccoef,
                        uq.e[0],uq.s[0],uq.psi[0],uq.e,uq.ks,t,flo,fhi,E)
                    ene+=density*vals[0]/1000
                    grad[0]+=density*vals[1]*(-1/L)/1000
                    grad[1]+=density*(vals[2]*((c+C0)*(2/L)**2*slope_sq)
                              +vals[3]*(-(2/L)*jump/ell_z))/1000
                    # Surface integrals of stress corrections and generalized moment
                    records.append(dict(label=label,interval=f'{ss0:.1f}-{ss1:.1f}',
                      effective_area_mm2=ncopies*ell_z*B*(ss1-ss0),
                      axial_mean=-d/L+.5*AA*(2/L)**2*slope_sq*avF2,
                      through_depth_rotation=-(2/L)*jump*c/ell_z,
                      Ucorr_kNmm=density*vals[0]/1000,
                      gradD_kN=density*vals[1]*(-1/L)/1000,
                      gradC_kN=density*(vals[2]*((c+C0)*(2/L)**2*slope_sq)+vals[3]*(-(2/L)*jump/ell_z))/1000))
        return ene,grad,records

    for variant in ('elastic','nonlinear'):
        prev=np.array([16.,1.7,1.85]);last=None
        for d in (3,5,10,20,30,40):
            def f(q):return state(d,q,variant)[1][1:]
            solutions=[]
            for initial in (prev,prev*.8,prev*1.2,np.array([max(5,1.7*d+8),max(1.,.16*d),max(1.,.18*d)]),np.array([18.8,1.7,1.8])):
                rr=root(f,initial,method='hybr',options={'xtol':1e-10,'maxfev':120})
                q=rr.x
                res=np.max(np.abs(f(q)))
                if np.all(q>=-1e-8) and res<1e-5:
                    # No expensive numerical spatial quadrature. This finite diff only checks
                    # derivative of 3 variables at a solved point; not a spatial integration.
                    h=2e-4;hess=np.column_stack([(f(q+np.eye(3)[i]*h)-f(q-np.eye(3)[i]*h))/(2*h) for i in range(3)])
                    eig=np.linalg.eigvalsh((hess+hess.T)/2)
                    if eig.min()>1e-6:solutions.append((np.linalg.norm(q-prev),q,res,eig.min()))
            if not solutions:
                print('NO_ROOT',profile,variant,d,flush=True);continue
            _,q,res,eig=min(solutions,key=lambda a:a[0]);prev=q
            ene,grad,record=state(d,q,variant)
            results.append(dict(profile=profile,variant=variant,Delta_mm=d,C_mm=q[0],U_mm=q[1],V_mm=q[2],P_MN=grad[0]/1000,residual_kN=res,hessian_min=eig,Pi_kNmm=ene,rot_E_kNmm=krot*q[0]**2,elastic_rotation_coeff_kNmm_per_mm2=krot,membrane_captured='facet exact analytic elastic plus Z-interface INP nonlinear correction'))
            if variant=='nonlinear' and d in (5,20,30,50):
                for r in record:notes.append(dict(profile=profile,Delta_mm=d,**r))
            print('ROOT',profile,variant,d,'C',round(q[0],4),'P',round(grad[0]/1000,5),'res',f'{res:.1e}','eig',round(eig,5),flush=True)
    print('ASSEMBLED',profile,'krot',krot,'kbx',kbx,'kbz',kbz,'J0',J0,'J1',J1,'faceted moment count',len(I_sine.cache),'seconds',time.perf_counter()-s,flush=True)
    pd.DataFrame([dict(profile=profile,part='steel_plus_ribs_plus_UHPC_mem_twist',monomial=str(k),coef=v) for k,v in base.items()]).to_csv(P/f'BH100_零宽机构_{profile}_解析母能系数.csv',index=False)

pd.DataFrame(results).to_csv(P/'BH100_零宽五点_功共轭修正根支.csv',index=False)
pd.DataFrame(notes).to_csv(P/'BH100_零宽五点_功共轭修正界面状态.csv',index=False)
print('END_RESULTS',pd.DataFrame(results).to_string(index=False),flush=True)

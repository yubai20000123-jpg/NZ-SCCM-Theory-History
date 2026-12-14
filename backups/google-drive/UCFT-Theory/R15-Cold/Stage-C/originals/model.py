"""NEW FROM ZERO, energy-consistent kinematics and elastic reference layer.

NOT S14, not B7. Full nonlinear geometric strain; exact analytic Fourier-area
moments and exact thickness moments.  Unit mm, MPa, N. For the required
constitutive extensions see THEORY.md, which explicitly declares not-yet-
implemented J2 history and UHPC damage (rather than silently substituting
old, nonconservative seven-B caps).

The *relative* clamped displacement uses psi=(1-cos(2N X))*(1-cos(2m Y))/4;
0<=psi<=1. Steel gap=max(g0+(B0+B)*psi, 0) in the presumed-open family.
"""
from dataclasses import dataclass
import math
import numpy as np
import fourier_exact as f

@dataclass(frozen=True)
class ModelParams:
    b:float=2500.
    a:float=2500.
    tc:float=42.
    ts:float=4.
    Es:float=206000.
    nus:float=.3
    Ec:float=40314.28571428571
    nuc:float=.2
    N:int=5
    m:int=4
    W0:float|None=None
    # MAXIMUM local initial shell-core gap (default zero).
    # If B0>0 the UHPC initial surface is locally flat and gap=B0*psi;
    # a conforming initial core surface would require a separate reference model.
    B0_top:float=0.0
    B0_bottom:float=0.0
    def __post_init__(self):
        assert self.b>0 and self.a>0 and self.tc>0 and self.ts>0
        assert 0<self.nus<.5 and 0<self.nuc<.5
        assert self.N>=1 and self.m>=1
        assert self.B0_top>=0 and self.B0_bottom>=0

class Model:
    # q order, with d=Delta/a, transverse uniform strain eta, 2 core in-plane
    # relaxation coordinates + 4 independent steel in-plane relaxation coordinates.
    names=('d','eta','W','Bp','Bm','uc','vc','up','vp','um','vm')
    iq={k:i for i,k in enumerate(names)}
    inner_ids=(1,5,6,7,8,9,10)  # linearly condensable elastic variables
    outer_ids=(2,3,4)
    def __init__(self,p:ModelParams):
        self.p=p
        self.phi=f.mul(f.sinfreq(1,'x'),f.sinfreq(1,'y'))
        self.psi=f.scale(f.mul(f.add(f.const(),f.cosfreq(2*p.N,'x'),fb=-1.),
                                 f.add(f.const(),f.cosfreq(2*p.m,'y'),fb=-1.)),.25)
        self.phix=f.deriv(self.phi,'x',p.b)
        self.phiy=f.deriv(self.phi,'y',p.a)
        self.phixx=f.deriv(self.phix,'x',p.b)
        self.phiyy=f.deriv(self.phiy,'y',p.a)
        self.phixy=f.deriv(self.phix,'y',p.a)
        self.psix=f.deriv(self.psi,'x',p.b)
        self.psiy=f.deriv(self.psi,'y',p.a)
        self.psixx=f.deriv(self.psix,'x',p.b)
        self.psiyy=f.deriv(self.psiy,'y',p.a)
        self.psixy=f.deriv(self.psix,'y',p.a)
        # Vanish at all local bay boundaries. Six free coefficients can be
        # eliminated analytically in elasticity rather than iterated.
        ux=f.scale(f.mul(f.sinfreq(2*p.N,'x'),
              f.add(f.const(),f.cosfreq(2*p.m,'y'),fb=-1.)),p.b/(4*math.pi))
        vy=f.scale(f.mul(f.sinfreq(2*p.m,'y'),
              f.add(f.const(),f.cosfreq(2*p.N,'x'),fb=-1.)),p.a/(4*math.pi))
        self.ux_x=f.deriv(ux,'x',p.b);self.ux_y=f.deriv(ux,'y',p.a)
        self.vy_x=f.deriv(vy,'x',p.b);self.vy_y=f.deriv(vy,'y',p.a)
        self.Cc=self.C(p.Ec,p.nuc)
        self.Cs=self.C(p.Es,p.nus)
        self.layer_data=[('core',0,p.tc,0,self.Cc),
             ('top',1,p.ts,(p.tc+p.ts)/2,self.Cs),
             ('bottom',-1,p.ts,-(p.tc+p.ts)/2,self.Cs)]
        self._linearK=None
    @staticmethod
    def C(E,nu):
        return E/(1-nu**2)*np.array([[1,nu,0],[nu,1,0],
                                    [0,0,(1-nu)/2]],dtype=float)
    @staticmethod
    def zero3():return [{},{},{}]
    @staticmethod
    def add3(a,b):return [f.add(a[i],b[i]) for i in range(3)]
    @staticmethod
    def scale3(a,c):return [f.scale(ai,c) for ai in a]

    def layer(self,q,kind,side,zmid):
        p=self.p; n=len(q)
        W=q[2]
        B=q[3] if side==1 else (q[4] if side==-1 else 0.)
        B0=p.B0_top if side==1 else (p.B0_bottom if side==-1 else 0.)
        WG=p.W0 if p.W0 is not None else p.b/400
        w0x=f.add(f.scale(self.phix,WG),f.scale(self.psix,side*B0))
        w0y=f.add(f.scale(self.phiy,WG),f.scale(self.psiy,side*B0))
        wx=f.add(f.scale(self.phix,WG+W),f.scale(self.psix,side*(B0+B)))
        wy=f.add(f.scale(self.phiy,WG+W),f.scale(self.psiy,side*(B0+B)))
        # Exact incremental von Karman geometric part.
        e0=[f.scale(f.add(f.mul(wx,wx),f.mul(w0x,w0x),fb=-1),.5),
            f.scale(f.add(f.mul(wy,wy),f.mul(w0y,w0y),fb=-1),.5),
            f.add(f.mul(wx,wy),f.mul(w0x,w0y),fb=-1)]
        e0[0]=f.add(e0[0],f.const(q[1]))
        e0[1]=f.add(e0[1],f.const(-q[0]))
        # -zmid grad(W phi) from support-transmitted common rotation,
        # NOT a claim of interior normal adhesion.
        e0=self.add3(e0,self.scale3([self.phixx,self.phiyy,
                                     f.scale(self.phixy,2)],-zmid*W))
        key = (5,6) if side==0 else ((7,8) if side==1 else (9,10))
        e0[0]=f.add(e0[0],self.ux_x,fb=q[key[0]])
        e0[1]=f.add(e0[1],self.vy_y,fb=q[key[1]])
        e0[2]=f.add(e0[2],self.ux_y,fb=q[key[0]])
        e0[2]=f.add(e0[2],self.vy_x,fb=q[key[1]])
        kappa=[f.scale(f.add(f.scale(self.phixx,W),f.scale(self.psixx,side*B)),-1),
               f.scale(f.add(f.scale(self.phiyy,W),f.scale(self.psiyy,side*B)),-1),
               f.scale(f.add(f.scale(self.phixy,2*W),f.scale(self.psixy,2*side*B)),-1)]
        # derivatives of membrane strain and curvature wrt each q
        de=[self.zero3() for _ in range(n)]
        dk=[self.zero3() for _ in range(n)]
        de[0][1]=f.const(-1)
        de[1][0]=f.const(1)
        def slope_deriv(sx,sy):
            return [f.mul(wx,sx),f.mul(wy,sy),
                   f.add(f.mul(wx,sy),f.mul(wy,sx))]
        de[2]=self.add3(slope_deriv(self.phix,self.phiy),
                         self.scale3([self.phixx,self.phiyy,f.scale(self.phixy,2)],-zmid))
        dk[2]=self.scale3([self.phixx,self.phiyy,f.scale(self.phixy,2)],-1)
        if side:
            bi=3 if side==1 else 4
            de[bi]=self.scale3(slope_deriv(self.psix,self.psiy),side)
            dk[bi]=self.scale3([self.psixx,self.psiyy,f.scale(self.psixy,2)],-side)
        de[key[0]]=[self.ux_x,{},self.ux_y]
        de[key[1]]=[{},self.vy_y,self.vy_x]
        slopes={2:(self.phix,self.phiy)}
        if side:slopes[bi]=(f.scale(self.psix,side),f.scale(self.psiy,side))
        return e0,kappa,de,dk,slopes

    def bilinear(self,a,C,b):
        return sum(C[i,j]*f.inner(a[i],b[j]) for i in range(3) for j in range(3) if C[i,j])

    def evaluate(self,q,want_hessian=False):
        q=np.asarray(q,dtype=float)
        if q.shape!=(11,):raise ValueError('q must contain 11 parameters')
        A=self.p.b*self.p.a
        U=0.;g=np.zeros(11);H=np.zeros((11,11)) if want_hessian else None
        for kind,side,t,z,C in self.layer_data:
            e0,kap,de,dk,slopes=self.layer(q,kind,side,z)
            U+=.5*A*(t*self.bilinear(e0,C,e0)+t**3/12*self.bilinear(kap,C,kap))
            for i in range(11):
                g[i]+=A*(t*self.bilinear(de[i],C,e0)+
                           t**3/12*self.bilinear(dk[i],C,kap))
            if want_hessian:
                for i in range(11):
                    for j in range(i,11):
                        val=A*(t*self.bilinear(de[i],C,de[j])+t**3/12*self.bilinear(dk[i],C,dk[j]))
                        if i in slopes and j in slopes:
                            sxi,syi=slopes[i];sxj,syj=slopes[j]
                            e2=[f.mul(sxi,sxj),f.mul(syi,syj),
                                f.add(f.mul(sxi,syj),f.mul(sxj,syi))]
                            val+=A*t*self.bilinear(e0,C,e2)
                        H[i,j]+=val
                        if j!=i:H[j,i]+=val
        return (float(U),g,H) if want_hessian else (float(U),g)

    def new_q(self,d=0.,eta=0.,W=0.,Bp=0.,Bm=0.,B0=None):
        q=np.zeros(11)
        q[:5]=[d,eta,W,Bp,Bm]
        return q

    def condensed(self,d,W,Bp,Bm,want_hessian=False):
        """Exact Schur elimination of eta and all 6 in-plane modes in elasticity.
        At each given (d,W,B+,B-), no nonlinear solve of these 7 variables.
        """
        q=self.new_q(d=d,W=W,Bp=Bp,Bm=Bm)
        inn=np.array(self.inner_ids,dtype=int);out=np.array(self.outer_ids,dtype=int)
        _,g,H=self.evaluate(q,True)
        K=H[np.ix_(inn,inn)]
        # Since geometry includes only out-of-plane W/B in quadratic terms,
        # these in-plane coefficients enter U quadratically with constant K.
        init_inner_force=float(np.max(np.abs(g[inn])))
        if np.linalg.cond(K)>1.e12:
            raise ArithmeticError("membrane stiffness singular or nearly singular")
        q[inn]=-np.linalg.solve(K,g[inn])
        U,g,H=self.evaluate(q,True)
        err=np.max(np.abs(g[inn]))
        if err>1e-10*max(1.,init_inner_force)+1.e-4:
            raise ArithmeticError(f'analytical membrane condensation failed: err={err} init_force={init_inner_force} W={W} B+={Bp} B-={Bm} d={d}')
        Hred=H[np.ix_(out,out)]-H[np.ix_(out,inn)]@np.linalg.solve(H[np.ix_(inn,inn)],H[np.ix_(inn,out)])
        if want_hessian:return U,g[out],Hred,q,g
        return U,g[out],q,g

    def gap_check(self,q):
        # Exact in normal-graph small-slope geometry: g=(B0+B)*psi, psi>=0.
        return (q[3]+self.p.B0_top>=0 and
                q[4]+self.p.B0_bottom>=0)

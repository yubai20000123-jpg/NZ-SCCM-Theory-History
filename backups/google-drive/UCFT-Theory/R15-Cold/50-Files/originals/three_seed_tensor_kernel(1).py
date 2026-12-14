#!/usr/bin/env python3
# The exact analog of original Purple: 7 Lagrange conditions; 2 nonuniform
# vector seed fields A(X,Y) and B(X,Y); 3 seed-pair second-moment blocks.
# The blocks are tensor valued because UHPC uses independent normal channels
# and a shear channel, unlike the single steel Mises quadratic contraction.
from pathlib import Path
import sys
import numpy as np
from math import pi
ROOT=Path(__file__).resolve().parent
OLD=Path('/mnt/data/UHPC_L7_九试件分项曲线_20261031')
if not OLD.exists(): OLD=ROOT/'legacy'
sys.path.insert(0,str(OLD))
import uhpc_b3_b7_fixed_20261031 as core
import uhpc_l7_geometry_test as oldL

# Each conditional record represents 7 + 3 blocks, not 13 different seed-pairs.
def build(n,b,a):
    assert n==6, 'locked L7 degree 6'
    cx=pi*pi/(2*b*b);cy=pi*pi/(2*a*a)
    bx=pi*pi/(b*b);by=pi*pi/(a*a);sg=pi*pi/(a*b)
    out=[]
    for j in range(7):
        wm=oldL.meanL(j,core.ONE)
        Ex=oldL.meanL(j,core.AX)/wm
        Ey=oldL.meanL(j,core.AY)/wm
        Ep=oldL.meanL(j,core.PHI)/wm
        muA=np.array([cx*Ex,cy*Ey,0.])
        muB=np.array([bx*Ep,by*Ep,0.])
        # Raw joint second moments: <L A_i A_k>/omega, etc.
        qAA=np.zeros((3,3)); qAB=np.zeros((3,3)); qBB=np.zeros((3,3))
        af=[core.AX,core.AY];ap=[cx,cy]
        bf=[core.PHI,core.PHI];bp=[bx,by]
        for i in range(2):
            for k in range(2):
                qAA[i,k]=ap[i]*ap[k]*oldL.meanL(j,core.mul(af[i],af[k]))/wm
                qAB[i,k]=ap[i]*bp[k]*oldL.meanL(j,core.mul(af[i],bf[k]))/wm
                qBB[i,k]=bp[i]*bp[k]*oldL.meanL(j,core.mul(bf[i],bf[k]))/wm
        qAA[2,2]=sg**2*oldL.meanL(j,core.AG2)/wm
        qAB[2,2]=-2*sg**2*oldL.meanL(j,core.ABG)/wm
        qBB[2,2]=4*sg**2*oldL.meanL(j,core.BG2)/wm
        # Off-diagonal normal/shear terms vanish by parity on [0,pi]^2.
        # Represent the exact 3 groups of signed conditional covariances.
        out.append(dict(j=j,omega=wm,muA=muA,muB=muB,
                        Maa=qAA,Mab=qAB,Mbb=qBB))
    return out

def centered(t):
    """Compute covariances from the THREE raw projected second moment tensors."""
    a=t['muA'];b=t['muB']
    return (t['Maa']-np.outer(a,a),
            t['Mab']-np.outer(a,b),
            t['Mbb']-np.outer(b,b))

def adapter_three_tensors_to_old_interface(n,b,a):
    """Only the interface is old; source of ALL 13 slots is 3 tensors."""
    out=[]
    for t in build(n,b,a):
        aa,ab,bb=centered(t)
        out.append(dict(j=t['j'],omega=t['omega'],a=t['muA'][:2],b=t['muB'][:2],
                AA=aa[:2,:2],AB=ab[:2,:2],BB=bb[:2,:2],
                SAA=aa[2,2],SAB=ab[2,2],SBB=bb[2,2]))
    return out

def Q_of_seed_pair(t,beta,W,ez0=0.,d=0.,z=0.):
    """Useful invariant audit. Returns mean and second moment of e=(eta,-d,0)+beta*A+z*W*B."""
    uniform=np.array([ez0,-d,0.]);a=t['muA'];b=t['muB']
    em=uniform+beta*a+z*W*b
    aa,ab,bb=centered(t)
    covariance=beta**2*aa+beta*z*W*(ab+ab.T)+(z*W)**2*bb
    return em, np.outer(em,em)+covariance

def calculate_L7_direct(name,b,W,d,eta,a=None,W0=None):
    """Direct L7 UHPC constitutive pass using ONLY muA,muB,Vaa,Vab,Vbb.

    No AA/AB/BB/SAA/SAB/SBB legacy slot pre-expansion. The 3 moment
    blocks contain the required normal and shear channel components.
    This preserves the previous material/virtual-work approximation verbatim.
    """
    if a is None:a=b
    if W0 is None:W0=b/400
    nu=core.nu;beta=2*W0*W+W*W;betap=2*(W+W0)
    Nx=Ny=Mx=My=Rn=Rs=Rc=0.
    invalid=0
    for t in build(6,b,a):
        omega=t['omega'];av=t['muA'];bv=t['muB']
        pm=np.array([eta,-d])+beta*av[:2]
        kappa=W*bv[:2]
        p=np.array([(pm[0]+nu*pm[1])/(1-nu**2),(pm[1]+nu*pm[0])/(1-nu**2)])
        q=np.array([(kappa[0]+nu*kappa[1])/(1-nu**2),(kappa[1]+nu*kappa[0])/(1-nu**2)])
        fx=core.stress_thick(p[0],q[0]);fy=core.stress_thick(p[1],q[1])
        invalid+=fx['bad']+fy['bad']
        n=np.array([fx['N'],fy['N']]);m=np.array([fx['M'],fy['M']])
        Nx+=omega*n[0];Ny+=omega*n[1]
        Mx+=omega*m[0];My+=omega*m[1]
        Rn+=omega*(betap*np.dot(av[:2],n)+np.dot(bv[:2],m))
        # Whole tensor pair blocks: same 3 pair labels aa/ab/bb as purple.
        # Existing normal tangent U2 has potentially non-symmetric D.
        def D(ix,iy):return np.array([[ix,nu*ix],[nu*iy,iy]])/(1-nu**2)
        D0=D(fx['D0'],fy['D0']);D1=D(fx['D1'],fy['D1']);D2=D(fx['D2'],fy['D2'])
        AAm,ABm,BBm=centered(t)
        Caa=AAm[:2,:2];Cab=ABm[:2,:2];Cbb=BBm[:2,:2]
        Rc+=omega*(beta*betap*np.sum(D0*Caa)+beta*np.sum(D1*Cab.T)+W*betap*np.sum(D1*Cab)+W*np.sum(D2*Cbb))
        g,bad=core.shear_moments(p[0],q[0],p[1],q[1]);invalid+=bad
        Rs+=omega*(beta*betap*AAm[2,2]*g[0]
                   +(beta+W*betap)*ABm[2,2]*g[1]
                   +W*BBm[2,2]*g[2])
    area=a*b
    return dict(case=name,degree=6,number_of_conditions=7,b=b,a=a,W=W,d=d,eta=eta,
                Nx=Nx,Ny=Ny,Mx=Mx,My=My,P_U_MN=-b*Ny/1e6,
                R_normal_N=Rn*area,R_shear_N=Rs*area,R_correction_N=Rc*area,
                RW_total_N=(Rn+Rs+Rc)*area,invalid=invalid)

#!/usr/bin/env python3
"""UHPC L7 material kernel: exactly TWO nonuniform vector seeds and THREE raw
conditional second-moment blocks; material stages only at 7 Lagrange conditions.
No panel/thickness spatial quadrature; exact polynomial and 1/sqrt(quadratic)
primitives. Original Purple Mises analog uses *RMS of projected effective
strain* for event identification, while secant scales the projected mean stress.
This is a NEW proxy hypothesis, not a true material-area decomposition.
"""
from pathlib import Path
import sys, math
import numpy as np
import mpmath as mp
mp.mp.dps=58
ROOT=Path(__file__).resolve().parent
src=ROOT/'vendor'
sys.path.insert(0,str(src))
from three_seed_tensor_kernel import build
import uhpc_b3_b7_fixed_20261031 as mat

H=mat.tc/2
NU=mat.nu
E0=mat.E
BREAKS=[float(x) for x in mat.EPS if abs(x)>1e-15]

def mpJ(A,B,C,l,r):
    """Exact J0,J1,J2 = int_{l}^{r} x^k/sqrt(Ax²+Bx+C) dx.
    mp handles cancellation near nearly constant polynomials; Q>0 on (l,r).
    """
    A=mp.mpf(str(A)); B=mp.mpf(str(B));C=mp.mpf(str(C));
    l=mp.mpf(str(l));r=mp.mpf(str(r));
    if abs(A)<mp.mpf('1e-48'):
        if abs(B)<mp.mpf('1e-48'):
            if C<=0:raise ArithmeticError('negative square proxy')
            return tuple((r**(k+1)-l**(k+1))/((k+1)*mp.sqrt(C)) for k in range(3))
        def G(k,x):
            t=B*x+C
            if t<=0:raise ArithmeticError('nonpositive linear square proxy')
            return sum(mp.binomial(k,i)*(-C)**(k-i)*t**(mp.mpf(i)+mp.mpf('.5'))/(mp.mpf(i)+mp.mpf('.5')) for i in range(k+1))/B**(k+1)
        return tuple(G(k,r)-G(k,l) for k in range(3))
    def F0(x):
        q=A*x*x+B*x+C
        if q<0 and q>mp.mpf('-1e-48'):q=mp.mpf('0')
        if q<0:raise ArithmeticError('negative projected effective-strain square')
        if A>0:
            d=4*A*C-B*B
            if d>mp.mpf('1e-35'):
                return mp.asinh((2*A*x+B)/mp.sqrt(d))/mp.sqrt(A)
            lin=2*A*x+B
            t=2*mp.sqrt(A)*mp.sqrt(q)+abs(lin)
            if t==0:raise ArithmeticError('singular J0 end')
            return mp.sign(lin)*mp.log(t)/mp.sqrt(A)
        disc=B*B-4*A*C
        if disc<=0:raise ArithmeticError('concave Q discriminant')
        v=(2*A*x+B)/mp.sqrt(disc)
        if v>1 and v-1<mp.mpf('1e-30'):v=mp.mpf(1)
        if v< -1 and -1-v<mp.mpf('1e-30'):v=mp.mpf(-1)
        return -mp.asin(v)/mp.sqrt(-A)
    I0=F0(r)-F0(l)
    def sq(x):return mp.sqrt(max(0,A*x*x+B*x+C))
    I1=(sq(r)-sq(l))/A-B*I0/(2*A)
    K=((2*A*r+B)*sq(r)-(2*A*l+B)*sq(l))/(4*A)+(4*A*C-B*B)*I0/(8*A)
    I2=(K-B*I1-C*I0)/A
    return I0,I1,I2

def roots(poly,target,l=-1.,r=1.):
    """Roots of A z²+Bz+C=target in [-1,1] with stable scale handling."""
    A,B,C=(float(z) for z in poly); c=C-float(target)
    scale=max(abs(A),abs(B),abs(c),1e-30)
    aa,bb,cc=A/scale,B/scale,c/scale
    out=[]
    if abs(aa)<1e-15:
        if abs(bb)>1e-15:out=[-cc/bb]
    else:
        d=bb*bb-4*aa*cc
        if d>=0:
            h=math.sqrt(d)
            t=-0.5*(bb+math.copysign(h,bb))
            out=[t/aa,cc/t] if abs(t)>1e-30 else [-bb/(2*aa)]
    return [z for z in out if l+1e-12<z<r-1e-12]

def qc(t,beta,W,uniform,component):
    """Projected e_j(z)=p+q z, E[L e²]/omega=A z²+B z+C;
    z is normalized ξ in [-1,1], physical z=H ξ.
    """
    v=np.array(component,dtype=float)
    av=np.array(t['muA']);bv=np.array(t['muB'])
    u=np.array(uniform)
    p=float(v@(u+beta*av));q=float(v@(H*W*bv))
    Maa=t['Maa'];Mab=t['Mab'];Mbb=t['Mbb']
    C=float((v@u)**2+2*beta*(v@u)*(v@av)+beta**2*(v@Maa@v))
    B=float(2*H*W*((v@u)*(v@bv)+beta*(v@Mab@v)))
    A=float((H*W)**2*(v@Mbb@v))
    return p,q,(A,B,C)

def candidate_cuts(p,q,poly):
    arr=[-1.,1.]
    if abs(q)>1e-30:
        z=-p/q
        if -1+1e-12<z<1-1e-12:arr.append(z)
    arr+=roots(poly,0.)
    for e in BREAKS:arr+=roots(poly,e*e)
    # include near duplicate roots only once
    return sorted(set(round(z,13) for z in arr))

def integrate_scalar(p,q,poly):
    """Normal N and M from sigma(z)=mean_e(z)*f(sqrt(Q)*sign(mean_e)) /
    [sqrt(Q)*sign(mean_e)]; this matches f(mean_e) if Q=mean_e².
    Formula is exact thickness integral on each material segment, not interpolation.
    """
    A,B,C=poly
    cuts=candidate_cuts(p,q,poly)
    N=M=0.; bad=0; stage_counts={}; segments=[]
    for l,r in zip(cuts[:-1],cuts[1:]):
        if r-l<1e-12:continue
        t=(l+r)/2; Q=A*t*t+B*t+C
        if Q< -1e-21:
            bad+=1;segments.append(dict(l=l,r=r,reason='negative_condition_square',Q=Q));continue
        if Q<0:Q=0 # roundoff ONLY at 1e-21 threshold
        mean=p+q*t
        s=1 if mean>=0 else -1
        eff=s*math.sqrt(Q)
        sig,k,c,invalid=mat.mat_info(eff)
        if invalid:bad+=1
        stage=('compression' if s<0 else 'tension')+('_ascending' if k>=0 else '_descending')
        stage_counts[stage]=stage_counts.get(stage,0)+1
        i0=(r-l);i1=(r*r-l*l)/2;i2=(r*r*r-l*l*l)/3
        normal=k*(p*i0+q*i1)
        moment=k*(p*i1+q*i2)
        if abs(c)>1e-12:
            if Q<=0:bad+=1;continue
            try:
                j0,j1,j2=mpJ(A,B,C,l,r)
                normal+=(c/s)*float(p*j0+q*j1)
                moment+=(c/s)*float(p*j1+q*j2)
            except (ArithmeticError,ValueError,ZeroDivisionError) as err:
                bad+=1;segments.append(dict(l=l,r=r,reason=str(err)));continue
        N+=H*normal;M+=H*H*moment
        segments.append(dict(l=l,r=r,stage=stage,eff_mid=eff,k=k,c=c,invalid=bool(invalid)))
    return dict(N=N,M=M,invalid=bad,segments=segments,stages=stage_counts)

def shear_triple(components):
    """Compute Jk= int z^k G(z) dz, G=sum(f(e_eff)/e_eff)/(4(1+nu)),
    G is a condition-level secant selected via same signed RMS proxy.
    """
    acc=np.zeros(3);bad=0
    for (p,q,poly) in components:
        A,B,C=poly
        cut=candidate_cuts(p,q,poly)
        for l,r in zip(cut[:-1],cut[1:]):
            if r-l<1e-12:continue
            z=.5*(l+r);Q=A*z*z+B*z+C
            if Q < -1e-21:bad+=1;continue
            if Q<0:Q=0
            s=1 if p+q*z>=0 else -1
            eff=s*math.sqrt(Q)
            _,k,c,invalid=mat.mat_info(eff);bad+=int(invalid)
            for idx in range(3):
                base=(r**(idx+1)-l**(idx+1))/(idx+1)
                term=k*base
                if abs(c)>1e-12:
                    if Q<=0:bad+=1;continue
                    try:term+=(c/s)*float(mpJ(A,B,C,l,r)[idx])
                    except (ValueError,ArithmeticError,ZeroDivisionError):bad+=1;continue
                acc[idx]+=term*H**(idx+1)/(4*(1+NU))
    return acc,bad

def evaluate(name,b,W,d,eta,a=None,W0=None,include_shear=True,extra=False):
    if a is None:a=b
    if W0 is None:W0=b/400
    beta=2*W0*W+W*W;betap=2*(W0+W)
    uniform=(eta,-d,0)
    rows=build(6,b,a)
    Nx=Ny=Mx=My=Rnormal=Rshear=0.
    invalid=0;neg_square_segments=0;records=[]
    for t in rows:
        v1=[1,NU,0];v2=[NU,1,0];scale=1/(1-NU**2)
        x=qc(t,beta,W,uniform,[z*scale for z in v1]);y=qc(t,beta,W,uniform,[z*scale for z in v2])
        rx=integrate_scalar(*x);ry=integrate_scalar(*y)
        invalid+=rx['invalid']+ry['invalid']
        negative_count=sum(s.get('reason')=='negative_condition_square' for rr in (rx,ry) for s in rr['segments'])
        neg_square_segments+=negative_count
        omega=t['omega']; av=t['muA'];bv=t['muB']
        Nx+=omega*rx['N'];Ny+=omega*ry['N'];Mx+=omega*rx['M'];My+=omega*ry['M']
        Rnormal+=omega*(betap*(av[0]*rx['N']+av[1]*ry['N'])+bv[0]*rx['M']+bv[1]*ry['M'])
        if include_shear:
            g,ib=shear_triple([x,y]);invalid+=ib
            # aa/ab/bb raw shear tensor third component. W curvature second seed multiplied by H in ξ moments.
            aa,ab,bb=(t['Maa'][2,2],t['Mab'][2,2],t['Mbb'][2,2])
            # z physical = H ξ; G moments are physical powers.
            sh=beta*betap*aa*g[0]+(beta+W*betap)*ab*g[1]+W*bb*g[2]
            # correction: b vector is per mm, and g[1],g[2] account z dimensions
            Rs=omega*sh;Rshear+=Rs
        else:Rs=0.
        rec=dict(case=name,j=t['j'],omega=omega,e_x0=x[0],e_x1=x[1],e_y0=y[0],e_y1=y[1],
                 Q_x_A=x[2][0],Q_x_B=x[2][1],Q_x_C=x[2][2],
                 Q_y_A=y[2][0],Q_y_B=y[2][1],Q_y_C=y[2][2],
                 Nx=rx['N'],Ny=ry['N'],Mx=rx['M'],My=ry['M'],
                 x_sections=len(rx['segments']),y_sections=len(ry['segments']),
                 x_stages=';'.join(rx['stages']),y_stages=';'.join(ry['stages']),
                 invalid=rx['invalid']+ry['invalid'],negative_q_segments=negative_count,
                 shear_Rw_N=Rs*a*b,normal_Rw_N=omega*(betap*(av[0]*rx['N']+av[1]*ry['N'])+bv[0]*rx['M']+bv[1]*ry['M'])*a*b)
        records.append(rec)
    area=a*b
    partial_force=-b*Ny/1e6
    partial_R=(Rnormal+Rshear)*area
    # A negative signed projected *square* invalidates the Purple-like RMS
    # material stage: never publish an accumulated partial result as a force.
    status='VALID' if invalid==0 else 'INVALID_SIGNED_PROJECTION'
    summary=dict(case=name,b=b,a=a,W=W,d=d,eta=eta,status=status,
                 n_conditions=7,n_seed=2,n_raw_tensor_types=3,
                 Nx=Nx if invalid==0 else float('nan'),Ny=Ny if invalid==0 else float('nan'),
                 Mx=Mx if invalid==0 else float('nan'),My=My if invalid==0 else float('nan'),
                 P_U_MN=partial_force if invalid==0 else float('nan'),
                 partial_force_invalid_MN=partial_force if invalid else float('nan'),
                 R_normal_N=Rnormal*area if invalid==0 else float('nan'),
                 R_shear_N=Rshear*area if invalid==0 else float('nan'),
                 R_total_unrepaired_N=partial_R if invalid==0 else float('nan'),
                 invalid_segments=invalid,negative_square_segments=neg_square_segments)
    return summary,records

if __name__=='__main__':
    from pprint import pprint
    for x in [('linear',2500,2,.001,-.0009),('BH050_PEAK',2500,15.239541863,.001043,.000134),('BH050_LATE',2500,47.833088,.001708,.000226),('BH100_PEAK',5000,89.13092,.001782,.000259)]:
        print('====',x[0],flush=True)
        s,rs=evaluate(*x)
        pprint(s)
        print('nodes invalid',[(r['j'],r['invalid'],r['negative_q_segments']) for r in rs if r['invalid']],flush=True)

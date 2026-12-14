"""Exact analytical 2D line x thickness integration for e(f,z)=a+b f^2+c f z,
with UHPC 53-node signed total strain piecewise linear envelope.
Each positive-part polynomial is integrated as a Laurent polynomial after splitting
only at real quadratic material crossing roots in f. No Gauss/Simpson/grid.
Returns Ucorr (MPa*mm*f), da, db, dc for segment f in [flo,fhi].
"""
import numpy as np
from numpy.polynomial import polynomial as poly
from math import log


def integ_power(p,lo,hi,shift=0):
    # integral sum_j p[j] f^(j+shift) from lo to hi
    acc=0.
    for j,v in enumerate(p):
        if abs(v)<1e-17:continue
        expo=j+shift
        if expo == -1:
            if lo==0.0:
                if abs(v)<1e-11:continue
                raise ValueError('Uncancelled singular log at f=0')
            acc += v * log(hi/lo)
        else:acc+=v*(hi**(expo+1)-lo**(expo+1))/(expo+1)
    return acc


def roots_condition(d0,b,g,lo,hi):
    # q(f) = d0 + b f^2 + g f
    if abs(b)<1e-16:
        return [(-d0/g)] if abs(g)>1e-16 and lo<(-d0/g)<hi else []
    disc=g*g-4*b*d0
    if disc<0:return []
    r1=(-g-np.sqrt(disc))/(2*b);r2=(-g+np.sqrt(disc))/(2*b)
    return [x for x in (r1,r2) if lo+1e-13<x<hi-1e-13]


def positive_squared_integral(d0,b,c,h,lo,hi):
    # For one knot e_i: J=1/2∫(d0+b*f²+c*f*z)_+² dz df.
    # derivatives wrt a,b,c (a in d0=a-e_i).
    if hi-lo<=0:return np.zeros(4)
    C=abs(c)
    knots=[lo,hi]
    knots += roots_condition(d0,b,+C*h,lo,hi)
    knots += roots_condition(d0,b,-C*h,lo,hi)
    knots=sorted(set(knots))
    vals=np.zeros(4)
    for left,right in zip(knots[:-1],knots[1:]):
        f=(left+right)/2
        q=d0+b*f*f
        pmin=q-C*h*f;pmax=q+C*h*f
        if pmax<=0:continue
        d=poly.Polynomial([d0,0,b]); ff=poly.Polynomial([0,1]);
        if pmin>=0 or C<1e-15:
            # J=0.5*(2h*(d0+b*f²)^2 + (2/3)*h³*c²*f²)
            q2=(d*d).coef
            J= h*q2.copy();J=np.pad(J,(0,max(0,3-len(J))))
            J[2]+=C*C*h**3/3
            dJda=2*h*d.coef
            dJdb=(2*h*(d*ff*ff)).coef
            dJdc=np.array([0.,0.,2*c*h**3/3])
            vals+=np.array([integ_power(J,left,right),integ_power(dJda,left,right),integ_power(dJdb,left,right),integ_power(dJdc,left,right)])
        else:
            pp=poly.Polynomial([d0,C*h,b])
            p2=(pp*pp).coef;p3=(pp*pp*pp).coef
            J=p3/(6*C)
            dJda=p2/(2*C)
            dJdb=p2/(2*C)
            dJdc_1=p2*(np.sign(c)*h/(2*C))
            dJdc_2=-np.sign(c)*p3/(6*C*C)
            vals+=np.array([integ_power(J,left,right,-1),integ_power(dJda,left,right,-1),integ_power(dJdb,left,right,1),integ_power(dJdc_1,left,right)+integ_power(dJdc_2,left,right,-1)])
    return vals


def exact_surface_integral(a,b,c,emin,smin,psimin,nodes,ks,t,flo,fhi,E):
    """∫_{flo}^{fhi}∫_{-t/2}^{t/2}[psi(e)-.5*E*e²] dz df, plus derivatives to a,b,c.
    nodes sorted, slopes ks between adjacent nodes, constant extension outside.
    """
    h=t/2
    # ψ= ψ(emin)+smin(e-emin)+ sum .5*Δk(e-e_i)_+²
    # E[e^2] =2h(a+b f²)^2+(2h³/3)c² f².
    ff=poly.Polynomial([0.,1.]);ee=poly.Polynomial([a,0,b]);
    U_poly=(2*h*(psimin+smin*(ee-emin)-.5*E*ee*ee)-E*c*c*h**3/3*(ff*ff)).coef
    da_poly=(2*h*(smin-E*ee)).coef
    db_poly=(2*h*(smin-E*ee)*ff*ff).coef
    dc_poly=(-2*E*c*h**3/3*(ff*ff)).coef
    vals=np.array([integ_power(U_poly,flo,fhi),integ_power(da_poly,flo,fhi),integ_power(db_poly,flo,fhi),integ_power(dc_poly,flo,fhi)])
    prev=0.
    for i,node in enumerate(nodes):
        nxt=ks[i] if i<len(ks) else 0.
        dk=nxt-prev
        prev=nxt
        if abs(dk)<1e-10:continue
        vals+=dk*positive_squared_integral(a-node,b,c,h,flo,fhi)
    return vals

if __name__=='__main__':
    import sys
    sys.path.insert(0,'/mnt/data')
    import BH100_INP_材料多折线重构 as m
    U=m.UniAxial()
    candidates=[(-.0030,2e-4,.000001,0.,1.),(-.0030,0.0002,-.00001,.1,1.),(-.004,0.003,-.00015,.5,1.),(-.0001,0.00004,-.00001,0.,.5),(-.0029,0.0005,0.,0.,1.)]
    for a,b,c,lo,hi in candidates:
        vals=exact_surface_integral(a,b,c,U.e[0],U.s[0],U.psi[0],U.e,U.ks,42,lo,hi,43400)
        h=1e-7
        fd=np.array([(exact_surface_integral(*[a+(h if i==0 else 0),b+(h if i==1 else 0),c+(h if i==2 else 0)],U.e[0],U.s[0],U.psi[0],U.e,U.ks,42,lo,hi,43400)[0] - exact_surface_integral(*[a-(h if i==0 else 0),b-(h if i==1 else 0),c-(h if i==2 else 0)],U.e[0],U.s[0],U.psi[0],U.e,U.ks,42,lo,hi,43400)[0])/(2*h) for i in range(3)])
        print('TEST',a,b,c,'Ugrad',vals,'FD',fd,'dif',fd-vals[1:])

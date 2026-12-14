#!/usr/bin/env python3
# Data and derivation audit; avoids any plate-surface numerical quadrature.
import math, sys, csv
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent/'recovered_account'))
from s14_rederived import S14, Es, fy, ts, tc, PI
from b7_three_channels import thickness, stress, cpt, css, tpt, tss, DATA

def s14_chord_coefficients(b,W,d,eta,B,side,j=0,N=5,m=4):
    model=S14(N=N,m=m,cap_on=True)
    k2=(math.pi/b)**2; W0=b/400; A0=ts/60
    e0=np.array([eta,d,k2*W*(W+2*W0),side*k2*(W*A0+(W+W0)*B),k2*B*(2*A0+B),k2*23*side*W,0.])
    e1=np.array([0.,0.,0.,0.,0.,k2*W*ts,side*k2*B*ts])
    V=model.V[j]; a=e1@V@e1;bb=2*e0@V@e1;c=e0@V@e0
    disc=bb**2-4*a*(c-fy**2)
    roots=[]
    if a>1e-22 and disc>=0:
        roots=[(-bb-math.sqrt(disc))/(2*a),(-bb+math.sqrt(disc))/(2*a)]
    elif abs(bb)>1e-16:
        roots=[(fy**2-c)/bb]
    cuts=sorted([-0.5,0.5]+[float(r) for r in roots if -0.5<r<0.5])
    pieces=[]
    for l,r in zip(cuts[:-1],cuts[1:]):
        mid=(l+r)*0.5
        plastic=a*mid*mid+bb*mid+c>fy**2
        def v_at(x):
            ex=e0+x*e1; vm=math.sqrt(max(0,ex@V@ex));scale=min(1,fy/vm) if vm else 1
            return scale*ex
        vl=v_at(l);vr=v_at(r)
        c1=(vr-vl)/(r-l);c0=vl-l*c1
        i0=r-l;i1=(r*r-l*l)/2;i2=(r**3-l**3)/3
        # j-group axial force follows derivative to d: seed 1 has -1 in y
        dseed=np.zeros(7);dseed[1]=1.
        Nax=ts*((c0@model.M[j]@dseed)*i0+(c1@model.M[j]@dseed)*i1)
        pieces.append((l,r,plastic,float(Nax),float(i0),float(i1),float(i2)))
    return {'weight':float(model.O[j]),'a':float(a),'b':float(bb),'c':float(c),'cuts':cuts,'pieces':pieces}

def main():
    m=S14(cap_on=True)
    print('S14 7B weights sum:',float(sum(m.O)))
    print('S14 moment matrix symmetry:',float(np.max(abs(m.M-m.M.transpose(0,2,1)))))
    print('B7 weights sum:',sum(d['weight'] for d in DATA))
    print('Steel 4+42+4 section z_s:',(tc+ts)/2,'mm')
    example=s14_chord_coefficients(b=2500.,W=15.23954186,d=.001636994983,eta=.000215,B=.59596155,side=1,j=0)
    print('S14 BH050 B0 projected quadratic:',example)
    # B7 simple exact-thickness demonstration (compression is e<0)
    U,N,M,A,B,D,outside=thickness(-.004,2e-5)
    print('UHPC exact thickness for em=-0.004 k=2e-5:',dict(U=U,N=N,M=M,A=A,B=B,D=D,outside=outside))
    print('UHPC compressive branch',list(zip(cpt,css)))
    print('UHPC tensile branch',list(zip(tpt,tss)))
if __name__=='__main__':main()

# Independent corrected signed thickness operator. Original reconstruction
# b7_three_channels.py used ks = [positive compression knots, NEGATIVE tensile knots],
# inconsistent with stress(e) where compressive e<0 and tensile e>0.
# This audit function intentionally leaves that historical implementation unchanged.
def corrected_signed_thickness(e, k, h=42.):
    compression_knots=np.array([0.,.0035,.0109000348,.02135])
    tension_knots=np.array([0.,.00014183415800989,.0009722027649769,.008696693669871688])
    signed_knots=np.unique(np.r_[-compression_knots,tension_knots])
    cuts=[-h/2,h/2]
    if abs(k)>1e-16:
        cuts += [(ecrit-e)/k for ecrit in signed_knots if -h/2+1e-12 < (ecrit-e)/k < h/2-1e-12]
    cuts=sorted(set(cuts));U=N=M=A=B=D=0.
    for l,r in zip(cuts[:-1],cuts[1:]):
        center=(l+r)/2
        sigma,aa=stress(e+k*center)
        intercept=sigma-aa*(e+k*center)
        p=aa*e+intercept
        I0=r-l; I1=(r*r-l*l)/2; I2=(r**3-l**3)/3
        N+=p*I0+aa*k*I1
        M+=p*I1+aa*k*I2
        A+=aa*I0; B+=aa*I1; D+=aa*I2
    return dict(N=N,M=M,A=A,B=B,D=D,cut_count=len(cuts),cuts=cuts)

if __name__=='__main__':
    for em,k in [(-.0034,3e-5),(-.0035,3e-5),(-.004,2e-5)]:
        old=thickness(em,k)
        new=corrected_signed_thickness(em,k)
        print('SIGNED_KNOT_AUDIT',em,k,'old',old[1:6],'corrected',new)

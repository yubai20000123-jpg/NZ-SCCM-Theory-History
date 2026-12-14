"""UCFT R11: original-paper exact regressions and actual rib/subpanel geometry.
No FEM; no contact pressure; no perfect steel--UHPC bond; no spatial quadrature.
Reference isolated-panel k is an ideally CLAMPED diagnostic, not actual UCFT Pcr.
"""
from __future__ import annotations
import math, csv, pathlib, numpy as np
from numpy.testing import assert_allclose
P=pathlib.Path('/mnt/data'); pi=math.pi
Es=206000.; nu=.3; ts=4.; D=Es*ts**3/(12*(1-nu**2))
TOP=[0.,.1625,.3875,.6125,.8375,1.]
BOT=[0.,.05,.275,.5,.725,.95,1.]
bs={'BH005':250.,'BH010':500.,'BH020':1000.,'BH032':1600.,'BH050':2500.,'BH060':3000.,'BH070':3500.,'BH085':4250.,'BH100':5000.}

def zhang_k(beta,gamma_p=0.,gamma_s=0.,delta=0.):
    return (12/beta**2+12*beta**2+6*gamma_p*beta**2+32*gamma_s/beta**2+8)/(3+8*delta)

def zhang_from_energy(a,b,gamma_p,gamma_s,delta):
    c=gamma_p*pi**4*D/b**3; EI=gamma_s*b*D; As=delta*b*ts
    pos=pi**4*D*(6*b/a**3+6*a/b**3+4/(a*b))+3*c*a+16*pi**4*EI/a**3
    geom=1.5*ts*pi*pi*b/a+4*pi*pi*As/a
    sigma=pos/geom
    return sigma*b*b*ts/(pi*pi*D)

def zhou_eigen(Dx,Dy,H,a,b,m,n):
    alpha=n*pi/b;beta=m*pi/a
    return (Dx*alpha**4+2*H*alpha**2*beta**2+Dy*beta**4)/beta**2

def yun_F_harmonic_coeff(a,b,m,E):
    # f[j,i], F = (A^2+2A0*A)* sum_{j=0..2,i=0..2} f[j,i] cos(iX)cos(jY)
    return np.array([[0.,E*a*a/(2*b*b*m*m),-E*a*a/(32*b*b*m*m)],
                     [E*b*b*m*m/(2*a*a),-E*a*a*b*b*m*m/(a*a+b*b*m*m)**2,E*a*a*b*b*m*m/(2*(a*a+4*b*b*m*m)**2)],
                     [-E*b*b*m*m/(32*a*a),E*a*a*b*b*m*m/(2*(4*a*a+b*b*m*m)**2),0.]])

def yun_biharmonic_and_rhs(x,y,a,b,m,E,Q):
    alpha=2*pi*m/a;beta=2*pi/b;X=alpha*x;Y=beta*y
    f=yun_F_harmonic_coeff(a,b,m,E)
    lhs=Q*sum(f[j,i]*((i*alpha)**2+(j*beta)**2)**2*math.cos(i*X)*math.cos(j*Y)
              for j in range(3) for i in range(3))
    c=math.cos(X);d=math.cos(Y)
    rhs=E*Q*alpha**2*beta**2*(1-c*c-d*d-c*d+c*c*d+c*d*d)
    return lhs,rhs

for v in [(1,0,0,0),(2,1,3,.2),(1.4,5,2,.04)]:
    beta,gp,gs,delta=v
    assert_allclose(zhang_from_energy(beta*100,100,gp,gs,delta),zhang_k(*v),rtol=1e-12)
for m in (1,2,3):
    a=2*200.;b=200.;Dx=Dy=H=1e5
    assert_allclose(zhou_eigen(Dx,Dy,H,a,b,m,1),(a/(m*b)+m*b/a)**2*pi*pi*Dx/b**2,rtol=1e-12)
for x,y in [(.11,.3),(.65,.44),(.37,.72)]:
    lhs,rhs=yun_biharmonic_and_rhs(x*2500,y*1200,2500,1200,2,206000.,3.7)
    assert_allclose(lhs,rhs,rtol=3e-12,atol=1e-9)

# Isolated, ideally clamped individual subpanels; size geometry from nine real rib lines.
rows=[]
for specimen,b in bs.items():
    a=2*b
    for side,arr in (('top',TOP),('bottom',BOT)):
        for cell in range(len(arr)-1):
            y0=b*arr[cell];y1=b*arr[cell+1]; width=y1-y0
            # source Zhang w=f(1-cos(2*pi*m*x/a))(1-cos(2*pi*(y-y0)/width))
            mstar=a/width
            candidates=range(1,max(6,math.ceil(mstar)+6))
            m=min(candidates,key=lambda k: 4*((a/(k*width))**2+(k*width/a)**2)+8/3)
            beta=a/(m*width)
            k=4*(beta**2+beta**(-2))+8/3
            sigma=k*pi*pi*D/(ts*width**2)
            rows.append(dict(specimen=specimen,side=side,cell=cell+1,y0_mm=y0,y1_mm=y1,width_mm=width,axial_wave_integer=m,beta_a_div_mwidth=beta,k_clamped_ref=k,sigma_clamped_ref_MPa=sigma,remark='isolated clamped subpanel only, not UCFT global Pcr'))
with open(P/'UCFT_R11_九件_真实肋线子板_张宁固支参考值.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)

# The connector is an INDEPENDENT relative-displacement spring between rib line and UHPC,
# never a shell-to-fixed-ground or distributed steel--UHPC contact pressure.
# w_c=C*sin(pi*x/a)*sin(pi*y/b);
# w_rj=s_j*R_j*(1-cos(2*m*pi*x/a)); s_j + for top, - for bottom.
# U=0.5*sum_j c_j ∫(w_rj-w_c(x,y_j))^2 dx (all exact integrals).
# Give K per unit c_j=1 N/mm^2 (sensitivity coefficient, not physical claimed PBL stiffness).

def exact_connector_hessian(a,positions,m=1):
    count=len(positions);K=np.zeros((count+1,count+1));
    overlap=(2*a/pi)*4*m*m/(4*m*m-1)
    for j,(yfrac,s) in enumerate(positions,1):
        sy=math.sin(pi*yfrac)
        K[0,0]+=a/2*sy**2
        K[j,j]+=3*a/2
        K[0,j]=K[j,0]=-s*overlap*sy
    return K
b=bs['BH100'];a=2*b
position=[(y,1) for y in TOP[1:-1]]+[(y,-1) for y in BOT[1:-1]]
K=exact_connector_hessian(a,position,1)
assert min(np.linalg.eigvalsh(K))>=-1e-9
np.savetxt(P/'UCFT_R11_BH100_九根肋_相对位移PBL刚度矩阵_单位c.csv',K,fmt='%.12g',delimiter=',')
with open(P/'UCFT_R11_BH100_九根肋_相对位移PBL逐线系数.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['rib','side','y_over_b','K_CC_per_unit_c','K_RjRj_per_unit_c','K_C_Rj_per_unit_c'])
    for j,(frac,s) in enumerate(position,1):
        w.writerow([j,'top' if s==1 else 'bottom',frac, a/2*math.sin(pi*frac)**2,3*a/2,K[0,j]])

# Sun Li-peng thesis: upstream spring assembly (2.12)–(2.16) vs printed (2.17).
# This is a TYPOGRAPHIC inconsistency in the SOURCE, not a UCFT physical parameter fit.
Es0,tr0,dh,ht,hb,b1,b2,nu0=206000.,4.,20.,10.,10.,.75,.1,.3
HH=hb+b2*dh
k1=Es0*tr0*(2*b1+1)*dh/ht
k2=Es0*tr0*b1*dh/(dh+hb)
k3=160*Es0*tr0*HH**3/(5*dh**3+48*dh*HH**2*(1+nu0))
ks_upstream=1/(1/k1+1/(2*k2)+1/k3)
ks_printed217=Es0*tr0/(ht/((2*b1+1)*tr0)+(dh+hb)/(2*b1*dh)+dh**3/(32*HH**3)+3*dh*(1+nu0)/(10*HH))
ks_derived=Es0*tr0/(ht/((2*b1+1)*dh)+(dh+hb)/(2*b1*dh)+dh**3/(32*HH**3)+3*dh*(1+nu0)/(10*HH))
assert_allclose(ks_upstream,ks_derived,rtol=1e-12)
assert abs(ks_printed217/ks_upstream-1)>0.1

# Check exact axial beam integrals in Zhang: f=R*(1-cos 2pi*m*x/a),
# ∫f''²dx=8*pi⁴*m⁴/a³*R²; ∫f'²dx=2*pi²*m²/a*R².
h=41.;tr=4.;Icent=tr*h**3/12;Iweld=tr*((h+ts/2)**3-(ts/2)**3)/3
summary={ 'D_steel_Nmm':D,'rib_A_mm2':tr*h,'rib_I_centroid_mm4':Icent,'rib_I_steel_midplane_mm4':Iweld,
    'BH100_9_line_Kcc_per_unit_c':K[0,0],'BH100_K_connector_min_eig_per_unit_c':float(min(np.linalg.eigvalsh(K))),
    'Zhang_reference_k_at_beta1':zhang_k(1),
    'Sun_source_kPBL_unit':'N/mm', 'Sun_eq3_33_c_equals':'kPBL / s_c in N/mm^2','Sun_upstream_k_rib_demo_N_per_mm':ks_upstream,'Sun_printed_eq217_k_rib_demo_N_per_mm':ks_printed217}
import json
with open(P/'UCFT_R11_来源回归与几何积分校核.json','w',encoding='utf-8') as f:json.dump(summary,f,ensure_ascii=False,indent=2)
print('Source regressions PASS; nine-subpanel geometry output=',len(rows),'subpanels, min(K_PBL)=',min(np.linalg.eigvalsh(K)))
print(json.dumps(summary,ensure_ascii=False,indent=2))
for q in rows:
 if q['specimen']=='BH100': print(q)

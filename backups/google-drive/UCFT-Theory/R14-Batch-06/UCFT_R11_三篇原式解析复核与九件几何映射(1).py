"""R11: reproduce Zhou/Yun/Zhang source formulas, then map 4+5 rib lines.
No FEM inputs, no spatial quadrature / numerical mesh. All integrals evaluated by
closed trigonometric orthogonality and thickness moments. Geometry-mapping
benchmarks are not claims of actual UCFT coupled buckling or ultimate loads.
"""
import math, csv, pathlib
PI=math.pi
OUT=pathlib.Path('/mnt/data')
Es,Ec,ts,tc,vs,vc=206000.,43400.,4.,42.,.3,.2
TOP=(.1625,.3875,.6125,.8375)
BOT=(.05,.275,.50,.725,.95)
B_LIST=(('BH005',250.),('BH010',500.),('BH020',1000.),('BH032',1600.),('BH050',2500.),('BH060',3000.),('BH070',3500.),('BH085',4250.),('BH100',5000.))

def zhou_mode(Dx,Dy,H,a,b,m,n=1):
    # Zhou coordinates: y is axial, x transverse.
    kx=n*PI/b; ky=m*PI/a
    return (Dx*kx**4+2*H*kx*kx*ky*ky+Dy*ky**4)/(ky*ky)

def zhang_k(beta,gamma_p,gamma_s=0.,delta=0.):
    return (12/beta**2+12*beta**2+6*gamma_p*beta**2+32*gamma_s/beta**2+8)/(3+8*delta)

def zhang_from_energy(a,b,t,D,etac,EI,As):
    pos=PI**4*D*(6*b/a**3+6*a/b**3+4/(a*b))+3*etac*a+16*PI**4*EI/a**3
    neg=3*t*PI**2*b/(2*a)+4*As*PI**2/a
    sigma=pos/neg
    return sigma*b*b*t/(PI**2*D)

def yun_kcr(lam):
    # lam = m*b/a
    return 4*(lam*lam+lam**(-2)+2/3)

def yun_kp(lam):
    # Exact Fourier inversion of biharmonic compatibility and Galerkin projection
    return 17*(lam**2+lam**(-2)) + 32*lam**2/(1+lam**2)**2 + 8*lam**2/(1+4*lam**2)**2 + 8*lam**2/(4+lam**2)**2

def yun_kp_from_fourier(lam):
    # Compatibility RHS / alpha²beta² has 7 cosine harmonics;
    # orthogonality integrals h=1/2 for a single cosine, h=1/4 for products.
    coefs={(1,0):.5,(2,0):-.5,(0,1):.5,(0,2):-.5,(1,1):-1.,(2,1):.5,(1,2):.5}
    # alpha/beta = lam; choose beta=1, hence alpha=lam
    alpha,beta=lam,1.
    spectral=0.
    for (i,j),v in coefs.items():
        om2=(i*alpha)**2+(j*beta)**2
        norm=(.5 if (i==0 or j==0) else .25)
        spectral+=(v*v*norm)/(om2*om2)
    q=(alpha*beta)**4*spectral # <f Δ² f> with f=F_p/(E Q)
    # k_p is p_geometric / [E*t*pi² Q/(12*b²)]
    # I_x/(a*b)=3alpha²/4, b²/pi²=4/beta²
    return (24*4/beta**2)*q/(3*alpha**2/4)

checks=[]
for beta,gp,gs,delta in [(1.,0.,0.,0.),(1.,2.,1.,.1),(1.7,4.,.25,.05)]:
    b=100.;a=beta*b;t=4.;D=Es*t**3/(12*(1-vs**2))
    k0=zhang_from_energy(a,b,t,D,gp*PI**4*D/b**3,gs*b*D,delta*b*t)
    k1=zhang_k(beta,gp,gs,delta)
    assert abs(k0-k1)<1e-10
    checks.append(('Zhang (18)->(20)',f'β={beta},γp={gp},γs={gs},δ={delta}',k0,k1,k0-k1))
for gp,gs,delta in [(.4,2.,.03),(5.6,1.3,.1)]:
    betaopt=((6+16*gs)/(6+3*gp))**.25
    k21=(4*math.sqrt((6+3*gp)*(6+16*gs))+8)/(3+8*delta)
    kval=zhang_k(betaopt,gp,gs,delta)
    assert abs(k21-kval)<1e-10
    checks.append(('Zhang (20)->(21)',f'βopt={betaopt:.9f}',kval,k21,kval-k21))
for lam in (.5,.8,1.,1.4,2.3):
    k=yun_kp(lam);k2=yun_kp_from_fourier(lam)
    assert abs(k-k2)<1e-9
    checks.append(('Yun Fourier Airy->Galerkin kp',f'mb/a={lam}',k,k2,k-k2))
assert abs(yun_kcr(1.)-32/3)<1e-10
assert abs(yun_kp(1.)-42.64)<1e-10
for a,b,m in [(200.,100.,2),(250.,100.,2),(300.,100.,3)]:
    d=8.2e4; N=zhou_mode(d,d,d,a,b,m);baseline=(a/(m*b)+m*b/a)**2*PI**2*d/b**2
    assert abs(N-baseline)<1e-10
    checks.append(('Zhou (5-68)->(5-78)',f'a={a},b={b},m={m}',N,baseline,N-baseline))

# Bending modulus benchmark: a hypothetically fully bonded symmetric 3-layer plate,
# excluding ribs and interfacial separation. Do not label as real UCFT Pcr.
Dc=Ec/(1-vc*vc)*tc**3/12
Ds=2*Es/(1-vs*vs)*(((tc/2+ts)**3-(tc/2)**3)/3)
Db=Ds+Dc
# Rib geometric moments, where h measured inward from shell mid surface.
hr,tr=41.,4.
Ar=hr*tr
I_about_shell=tr*(((ts/2+hr)**3-(ts/2)**3)/3)

def line_factors(pos,n=1):
    return sum((1-math.cos(2*PI*n*y))**2 for y in pos)

rows=[]
for sample,b in B_LIST:
    a=2*b
    # Full-bond no-rib isotropic plate benchmark; Zhou m=2 first wave
    candidates=[(m,zhou_mode(Db,Db,Db,a,b,m,1)) for m in range(1,9)]
    mm,N=min(candidates,key=lambda t:t[1])
    P_benchmark=b*N/1e6
    for side,coords in [('upper',TOP),('lower',BOT)]:
        H=line_factors(coords,n=1)
        # For w=f(1-cos(2πmx/a))(1-cos(2πy/b)), take m=1 longitudinal crest
        # U_rib/f²=4π⁴ E I /a³ sum h_j²; geometrical V/(-σ f²)=π² A/a sum h_j²
        rows.append(dict(sample=sample,a_mm=a,b_mm=b,side=side,rib_count=len(coords),rib_y_over_b=';'.join(map(str,coords)),
                         hsum_for_n1=H,rib_area_each_mm2=Ar,rib_I_about_shell_mm4=I_about_shell,
                         Urib_per_f2_N_per_mm=4*PI**4*Es*I_about_shell*H/a**3,
                         Vgeom_per_sigma_f2_mm=PI**2*Ar*H/a,
                         Upbl_per_eta_c_f2_mm=3*a*H/4,
                         benchmark_D_3layer_Nmm=Db,benchmark_m_Zhou=mm,
                         benchmark_Pcr_perfect_bond_no_ribs_MN=P_benchmark,
                         benchmark_scope='NOT actual ribbed/contacting UCFT buckling'))

with (OUT/'UCFT_R11_文献原式解析检验.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(('reference','case','upstream_result','independent_result','residual'));w.writerows(checks)
with (OUT/'UCFT_R11_九试件肋线映射及严格限定对照.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(rows)
print('test_count',len(checks),'all passed')
print('Yun kp=42.64 test:',yun_kp(1.0),'kcr:',yun_kcr(1.))
print('Zhang pure clamped:',zhang_k(1,0))
print('Zhou benchmark D=',Db,'Nmms')
for row in rows:
    if row['side']=='upper': print(row['sample'],row['benchmark_m_Zhou'],round(row['benchmark_Pcr_perfect_bond_no_ribs_MN'],4))
print('line sums',line_factors(TOP),line_factors(BOT))
print('rib moment',I_about_shell)

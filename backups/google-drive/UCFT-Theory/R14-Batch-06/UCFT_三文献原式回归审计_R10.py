"""Independently check three paper originals against their own upstream equations.
No FEM, no spatial quadrature. 2026-11-02.
"""
import math, csv
from pathlib import Path
import numpy as np
pi=math.pi

def zhang_k(beta, gp, gs=0, delta=0):
    return (12/beta**2+12*beta**2+6*gp*beta**2+32*gs/beta**2+8)/(3+8*delta)
def zhang_k_from_original_18(a,b,t,D,ceta,EI,As):
    # coefficient of f² in original (18), C_positive - sigma*C_geometric
    positive=pi**4*D*(6*b/a**3+6*a/b**3+4/(a*b))+3*ceta*a+16*pi**4*EI/a**3
    geom=1.5*t*pi**2*b/a+4*pi**2*As/a
    sigma=positive/geom
    return sigma*b*b*t/(pi*pi*D)
def yun_f_coeff(a,b,m,E):
    # rows j=0,1,2 (y frequency), columns i=0,1,2 (x frequency)
    return np.array([[0., E*a*a/(2*b*b*m*m),-E*a*a/(32*b*b*m*m)],
    [E*b*b*m*m/(2*a*a),-E*a*a*b*b*m*m/(a*a+b*b*m*m)**2,E*a*a*b*b*m*m/(2*(a*a+4*b*b*m*m)**2)],
    [-E*b*b*m*m/(32*a*a), E*a*a*b*b*m*m/(2*(4*a*a+b*b*m*m)**2),0.]])
def yun_rhs_compat(x,y,a,b,m,E,H):
    X=2*pi*m*x/a; Y=2*pi*y/b
    alpha=2*pi*m/a; beta=2*pi/b
    cx,cy=math.cos(X),math.cos(Y)
    geom=1-cx*cx-cy*cy-cx*cy+cx*cx*cy+cx*cy*cy
    return E*H*alpha*alpha*beta*beta*geom
def yun_F_biharmonic(x,y,a,b,m,E,H):
    M=yun_f_coeff(a,b,m,E)
    alpha=2*pi*m/a;beta=2*pi/b
    return H*sum(M[j,i]*( (i*alpha)**2+(j*beta)**2)**2*math.cos(i*alpha*x)*math.cos(j*beta*y)
        for j in range(3) for i in range(3))
def yun_stress_from_table(x,y,a,b,m,E,H):
    M=yun_f_coeff(a,b,m,E);alpha=2*pi*m/a;beta=2*pi/b
    return -H*sum(M[j,i]*(j*beta)**2*math.cos(i*alpha*x)*math.cos(j*beta*y)
        for j in range(3) for i in range(3))
def yun_stress_as_printed_236(x,y,a,b,m,E,H):
    X=2*pi*m*x/a;Y=2*pi*y/b; factor=E*m*m*pi*pi*H
    return factor*(-2*math.cos(Y)/a**2+math.cos(2*Y)/(2*a*a)
      +4*a*a*math.cos(X)*math.cos(Y)/(a*a+b*b*m*m)**2
      -2*a*a*math.cos(2*X)*math.cos(Y)/(a*a+4*b*b*m*m)**2
      -8*a*a*math.cos(X)*math.cos(Y)/(4*a*a+4*b*b*m*m)**2)
def yun_stress_derivative_correct(x,y,a,b,m,E,H):
    X=2*pi*m*x/a;Y=2*pi*y/b; factor=E*m*m*pi*pi*H
    return factor*(-2*math.cos(Y)/a**2+math.cos(2*Y)/(2*a*a)
      +4*a*a*math.cos(X)*math.cos(Y)/(a*a+b*b*m*m)**2
      -2*a*a*math.cos(2*X)*math.cos(Y)/(a*a+4*b*b*m*m)**2
      -8*a*a*math.cos(X)*math.cos(2*Y)/(4*a*a+b*b*m*m)**2)
def zhou_N(Dx,Dy,H,a,b,m,n=1):
    # Zhou original axes x=width b, y=height a / axial
    return (Dx*(n*pi/b)**4+2*H*(n*pi/b)**2*(m*pi/a)**2+Dy*(m*pi/a)**4)/(m*pi/a)**2

rows=[]
for beta,gp,gs,delta in [(1,0,0,0),(1,2,1,.1),(1.7,4,.25,.05)]:
    b=100.;a=beta*b;t=4.;D=206000*t**3/(12*(1-.3**2));
    ceta=gp*pi**4*D/b**3;EI=gs*b*D;As=delta*b*t
    from_18=zhang_k_from_original_18(a,b,t,D,ceta,EI,As)
    k20=zhang_k(beta,gp,gs,delta)
    k19_misprint=k20-4/(3+8*delta)
    rows.append(dict(source='Zhang',case=f'beta={beta},gp={gp},gs={gs},delta={delta}',upstream=from_18,formula_correct=k20,
                     discrepancy_correct=from_18-k20,formula_as_misprinted=k19_misprint,discrepancy_printed=from_18-k19_misprint))
for beta,gp,gs,delta in [(1.3,0.4,2.,.03),(1.7,5.6,1.3,.1)]:
    beta_opt=((6+16*gs)/(6+3*gp))**.25
    kmin=zhang_k(beta_opt,gp,gs,delta)
    k21=(4*math.sqrt((6+3*gp)*(6+16*gs))+8)/(3+8*delta)
    rows.append(dict(source='Zhang_minimum',case=f'beta*={beta_opt},gp={gp},gs={gs},delta={delta}',upstream=kmin,formula_correct=k21,discrepancy_correct=kmin-k21))
for xfrac,yfrac in [(.137,.173),(.315,.417),(.512,.723)]:
    a=5000.;b=2500.;m=2;E=206000;H=6.0
    x=xfrac*a;y=yfrac*b
    direct=yun_F_biharmonic(x,y,a,b,m,E,H)
    rhs=yun_rhs_compat(x,y,a,b,m,E,H)
    sigma=yun_stress_from_table(x,y,a,b,m,E,H)
    corrected=yun_stress_derivative_correct(x,y,a,b,m,E,H)
    printed=yun_stress_as_printed_236(x,y,a,b,m,E,H)
    rows.append(dict(source='Yun_compatibility',case=f'x/a={xfrac},y/b={yfrac}',upstream=direct,formula_correct=rhs,discrepancy_correct=direct-rhs))
    rows.append(dict(source='Yun_sigma_x',case=f'x/a={xfrac},y/b={yfrac}',upstream=sigma,formula_correct=corrected,discrepancy_correct=sigma-corrected,formula_as_misprinted=printed,discrepancy_printed=sigma-printed))
for a,b,m in [(200,100,2),(300,100,3),(250,100,2)]:
    Dx=Dy=H=100000
    n=zhou_N(Dx,Dy,H,a,b,m)
    target=(a/(m*b)+m*b/a)**2*pi*pi*Dx/b**2
    rows.append(dict(source='Zhou_isotropic',case=f'a={a},b={b},m={m}',upstream=n,formula_correct=target,discrepancy_correct=n-target))
T=np.array([.1625,.3875,.6125,.8375]);B=np.array([.05,.275,.5,.725,.95])
for side,n,positions in [('upper',5,T),('lower',6,B)]:
    psi=1-np.cos(2*pi*n*positions)
    rows.append(dict(source='R08_rib_line_mode',case=f'{side}:n={n}',upstream=float(np.sum(psi**2)),formula_correct=float(np.max(abs(psi))),
                     discrepancy_correct='sum psi², max |psi|; neither 0: ribs are not nodal lines'))
p=Path('/mnt/data/UCFT_R10_三文献原式退化与勘误_数值核对.csv')
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    c=csv.DictWriter(f,fieldnames=['source','case','upstream','formula_correct','discrepancy_correct','formula_as_misprinted','discrepancy_printed']);c.writeheader();c.writerows(rows)
print(p)
for r in rows:print(r)
# Grounded regression checks
assert all(abs(float(r['discrepancy_correct'])) < 1e-7*max(1,abs(float(r['upstream']))) for r in rows if r['source'] not in ('R08_rib_line_mode',))

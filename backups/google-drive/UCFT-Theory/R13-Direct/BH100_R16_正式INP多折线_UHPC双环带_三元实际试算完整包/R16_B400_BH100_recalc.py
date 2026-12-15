"""BH100 R16 with C0=B/400: independent differentiation, root solve and plot.
Inputs: R30 signed polynomial coefficients, not original Fourier-integral kernel.
No FEM imported; output is theory only. Units: mm, MN, kN and kN*mm.
"""
import numpy as np
import sympy as sp
from scipy.optimize import root
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

out = Path('/mnt/data')
C,U,V,D=sp.symbols('C U V D', real=True)
monomials = [
    ('0.000313813267',4,0,0),
    ('0.000360291916',3,1,0),
    ('-0.000599430847',3,0,1),
    ('0.015690663334',3,0,0),
    ('0.041962827127',2,2,0),
    ('0.013510946840',2,1,0),
    ('0.077041603040',2,0,2),
    ('-0.022478656764',2,0,1),
    ('0.196133291678',2,0,0),
    ('0.192394315261',1,3,0),
    ('1.049070678180',1,2,0),
    ('0.112591223665',1,1,0),
    ('-0.190904585667',1,0,3),
    ('1.926040075990',1,0,2),
    ('-0.187322139697',1,0,1),
    ('13.070763489170',0,4,0),
    ('2.404928940759',0,3,0),
    ('7.012745118040',0,2,0),
    ('16.355332793534',0,0,4),
    ('-2.386307320836',0,0,3),
    ('11.578889857267',0,0,2),
]
Q=sum(sp.Rational(a)*C**i*U**j*V**k for a,i,j,k in monomials)
B=sp.Rational('0.861715094')*C**2 + sp.Rational('0.010562381654')*C*U - sp.Rational('0.011956892782')*C*V + sp.Rational('81.307067865')*U**2 + sp.Rational('108.409423819')*V**2
G=sp.Rational('4.356005149')*(C**2+25*C)+sp.Rational('2.921626921')*(C+sp.Rational('12.5'))*U - sp.Rational('3.307358225')*(C+sp.Rational('12.5'))*V+sp.Rational('666.971087098')*U**2+sp.Rational('889.294782798')*V**2
Pi=sp.Rational('882.9028')*D**2+sp.Rational('1')/2*B-D/20*G+Q
res=[sp.diff(Pi,x) for x in (C,U,V)]
H=sp.hessian(Pi,(C,U,V))
P=sp.diff(Pi,D)/1000
F=sp.lambdify((D,C,U,V),sp.Matrix(res),'numpy')
JF=sp.lambdify((D,C,U,V),H,'numpy')
PP=sp.lambdify((D,C,U,V),P,'numpy')
PB=sp.lambdify((C,U,V),sp.Matrix([sp.diff(B/2,x) for x in (C,U,V)]),'numpy')
PG=sp.lambdify((D,C,U,V),sp.Matrix([sp.diff(-D*G/20,x) for x in (C,U,V)]),'numpy')
PQ=sp.lambdify((C,U,V),sp.Matrix([sp.diff(Q,x) for x in (C,U,V)]),'numpy')
PF=sp.lambdify((D,C,U,V),Pi,'numpy')

def f(x,d):return np.asarray(F(d,*x),dtype=float).reshape(3)
def h(x,d):return np.asarray(JF(d,*x),dtype=float).reshape(3,3)
def p(x,d):return float(PP(d,*x))
def potential(x,d):return float(PF(d,*x))
def calc(x,d,active=(0,1,2)):
    R=f(x,d);T=h(x,d); eig=np.linalg.eigvalsh(T[np.ix_(active,active)])
    return {"residual":R,"eig":eig,"min_eig":eig[0],"p":p(x,d),"potential":potential(x,d)}

def solve(d, x0, active=(0,1,2)):
    active=np.array(active,dtype=int);init=np.asarray(x0,float)[active]
    def embed(y):
        x=np.zeros(3);x[active]=y;return x
    def fun(y):return f(embed(y),d)[active]
    def jac(y):return h(embed(y),d)[np.ix_(active,active)]
    sol=root(fun,init,jac=jac,tol=1e-11)
    x=embed(sol.x)
    return x,sol

# Validate source points A B C D E F G and E' E* without adopting their values as solved results
checks=[
 ('A',0.0,(0.,0.,0.),(0,)),
 ('B',1.0,(5.0088,.037955,0),(0,1)),
 ('C',2.2,(11.3096,.561317,0),(0,1)),
 ('D',2.619047619,(12.3794,.820508,.73505),(0,1,2)),
 ('E',5.0,(17.619157316,1.712832415,1.846873616),(0,1,2)),
 ('F',10.0,(27.6387,2.76282,3.00907),(0,1,2)),
 ('G',55.0,(81.3308,6.96488,7.60909),(0,1,2)),
 ("E'",5.0,(22.931652,1.529417,0),(0,1)),
 ('E*',5.0,(22.946231,1.528850,.040167),(0,1,2))
]
points=[]
for label,d,xguess,active in checks:
    x,sol=solve(d,xguess,active)
    chk=calc(x,d,active)
    wcore=12.5+x[0]
    wtop=wcore+4*x[1]
    wbottom=np.cos(.1125*np.pi)*wcore-4*x[2]
    points.append(dict(label=label,delta=d,C=x[0],U=x[1],V=x[2],Ctot=wcore,Top=wtop,Bottom=wbottom,P=chk['p'],eigmin=chk['min_eig'],residual=np.linalg.norm(chk['residual'][list(active)]),RV=chk['residual'][2],active=''.join('CUV'[j] for j in active),converged=sol.success))

print('INDEPENDENT SOLVED CHECK POINTS:')
for pt in points:print(f"{pt['label']:3s} D={pt['delta']:8.5f} C={pt['C']:11.7f} U={pt['U']:10.7f} V={pt['V']:10.7f} P={pt['P']:12.8f} T={pt['Top']:9.4f} Bt={pt['Bottom']:9.4f} eig={pt['eigmin']:11.6f} ||r||={pt['residual']:.2e} RV={pt['RV']:11.5f} {pt['active']}")

# Newton traces for E root, using analytical Hessian and full steps
x=np.array([16.,1.6,1.8]);d=5.;history=[]
for it in range(9):
    r=f(x,d);HH=h(x,d);nr=np.linalg.norm(r)
    history.append(dict(step=it,C=x[0],U=x[1],V=x[2],RC=r[0],RU=r[1],RV=r[2],norm=nr))
    if nr<1e-9:break
    dx=np.linalg.solve(HH,-r);x+=dx
print('\nNEWTON E:')
for v in history:print(v)
E=np.array([next(z for z in points if z['label']=='E')[v] for v in ('C','U','V')]);
print('\nE Hessian:',h(E,5),'\nE source terms b=',PB(*E).reshape(3),'g=',PG(5,*E).reshape(3),'q=',PQ(*E).reshape(3),'total=',f(E,5))
print('E P calculation: base=',1.7658056*5,'correction=',p(E,5)-1.7658056*5)


# Save only independently checked R30 anchors and the E-root Newton trace.
with open(out/'R16_B400_BH100_复算标记点.csv','w',encoding='utf-8-sig',newline='') as fd:
    w=csv.DictWriter(fd,fieldnames=points[0].keys());w.writeheader();w.writerows(points)
with open(out/'R16_B400_BH100_Newton_E点.csv','w',encoding='utf-8-sig',newline='') as fd:
    w=csv.DictWriter(fd,fieldnames=history[0].keys());w.writeheader();w.writerows(history)

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.unicode_minus':False,'figure.dpi':130})
fig,ax=plt.subplots(figsize=(8.2,5))
xx=np.arange(3);width=.22
bx=np.asarray(PB(*E)).reshape(3);gx=np.asarray(PG(5,*E)).reshape(3);qx=np.asarray(PQ(*E)).reshape(3)
ax.bar(xx-width,bx,width=width,label='bending channel')
ax.bar(xx,gx,width=width,label='geometric channel')
ax.bar(xx+width,qx,width=width,label='membrane channel')
ax.set_xticks(xx,['R_C','R_U','R_V']);ax.set_ylabel('Virtual-work residual (kN)')
ax.set_title('R16 B400 BH100 at E: three balanced channels')
ax.grid(True,axis='y',alpha=.2);ax.legend();fig.tight_layout()
fig.savefig(out/'BH100_图7_E点虚功三通道.png',bbox_inches='tight');plt.close(fig)

fig,ax=plt.subplots(figsize=(8.2,5))
ax.semilogy([v['step'] for v in history],[max(v['norm'],1e-14) for v in history],marker='o')
ax.set_xlabel('Newton step');ax.set_ylabel('Norm of residual (kN)')
ax.set_title('R16 B400 BH100 at E: Newton-Hessian convergence')
ax.grid(True,alpha=.25);fig.tight_layout()
fig.savefig(out/'BH100_图8_E点Newton收敛.png',bbox_inches='tight');plt.close(fig)

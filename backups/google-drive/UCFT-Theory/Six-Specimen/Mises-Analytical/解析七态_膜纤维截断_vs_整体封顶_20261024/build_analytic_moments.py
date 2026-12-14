"""Exact continuous trigonometric moments. No panel mesh/grid/quadrature.
Only selected one-mode kinematics and analytic cos/sin identities.
"""
from fractions import Fraction
from functools import lru_cache
import sympy as s
import numpy as np
from pathlib import Path
import json
D=Path(__file__).resolve().parent
cx,sx,cy,sy=s.symbols('cx sx cy sy')
p=s.Rational(3,20);q=s.Rational(7,40)
f=[p*cx+q*cx*cy+s.Rational(1,2)*sx**2*(1-cy)**2,
   p*cy+q*cx*cy+s.Rational(1,2)*(1-cx)**2*sy**2,
   sx*sy*((1-cx)*(1-cy)-2*q),-cx*(1-cy),-(1-cx)*cy,-2*sx*sy]
@lru_cache(None)
def m1(a,b):
    if a%2 or b%2:return s.Integer(0)
    ma=a//2;mb=b//2
    return s.factorial(2*ma)*s.factorial(2*mb)/(4**(ma+mb)*s.factorial(ma)*s.factorial(mb)*s.factorial(ma+mb))
def avg(z):
    po=s.Poly(s.expand(z),cx,sx,cy,sy);out=s.Integer(0)
    for ex,coeff in po.terms():out+=coeff*m1(ex[0],ex[1])*m1(ex[2],ex[3])
    return s.factor(out)
mu=s.Matrix([avg(fi) for fi in f]);raw=s.Matrix(6,6,lambda i,j:avg(f[i]*f[j]));cov=s.simplify(raw-mu*mu.T)
E=206000;nu=s.Rational(3,10)
C=s.Matrix([[E/(1-nu*nu),nu*E/(1-nu*nu),0],[nu*E/(1-nu*nu),E/(1-nu*nu),0],[0,0,E/(2*(1+nu))]])
Kaa=s.factor((raw[:3,:3]*C).trace());Kbb=s.factor((raw[3:6,3:6]*C).trace());Kab=s.factor((raw[:3,3:6]*C).trace())
print('mu',list(mu));print('Saa',Kaa,float(Kaa),'Sbb',Kbb,float(Kbb),'Sab',Kab,float(Kab))
print('cov eigen',[(str(k),v) for k,v in cov.eigenvals().items()]);print('Kaa,var membrane',(cov[:3,:3]*C).trace(), 'Kbb,var bending',(cov[3:6,3:6]*C).trace())
D.joinpath('完整解析矩_精确有理数.json').write_text(json.dumps({'mu':[str(x) for x in mu], 'raw':[[str(raw[i,j]) for j in range(6)] for i in range(6)],'cov':[[str(cov[i,j]) for j in range(6)] for i in range(6)],'Saa':str(Kaa),'Sbb':str(Kbb),'Sab':str(Kab)},indent=2),encoding='utf-8')
np.savez(D/'解析矩_numpy.npz',mu=np.array(mu,dtype=float).flatten(),raw=np.array(raw,dtype=float),cov=np.array(cov,dtype=float))

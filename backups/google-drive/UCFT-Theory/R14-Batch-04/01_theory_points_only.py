#!/usr/bin/env python3
# R30: original R28 analytic R16 model, only global initial imperfection B/400.
# No import or access to FEM data. Read original R28 theory-only paths for selecting demonstrative seeds.
from pathlib import Path
import numpy as np, pandas as pd, sympy as sp, math, itertools, json, hashlib
from scipy.optimize import root
import analytic_kernel as AK
P=Path(__file__).resolve().parent
DATA=Path('/mnt/data/R28_B400_R16_九试件理论重算与FEM隔离叠图')
Z=np.load(P/'00_R16九件纯理论输入与解析矩阵.npz')
a=10000.;b=5000.; C0=b/400.;EA=float(Z['BH100__EA']);
B=Z['BH100__B']/1000;G=Z['BH100__G']/1e6
K,_=AK.physical_kernels(a,b)
rib=3*206000*164*math.pi**4/(64*a**3)*sum(np.sin(math.pi*np.array([.1625,.3875,.6125,.8375,.05,.275,.5,.725,.95]))**4)
K[0,0,0,0]+=rib
K/=1000
q0=np.array([C0,0.,0.]);M0=np.outer(q0,q0)
path=pd.read_csv(DATA/'02_缺陷R16连续稳定路径_无FEM.csv'); path=path[path.case=='BH100'].sort_values('Delta_mm').reset_index(drop=True)

def RHP(d,q):
 x=d/10.; Q=q+q0;M=np.outer(Q,Q)-M0
 r=B@q-x*G@Q+4*np.einsum('ijkl,j,kl->i',K,Q,M,optimize=False)
 H=B-x*G+4*np.einsum('imkl,kl->im',K,M,optimize=False)+8*np.einsum('ijkl,j,l->ik',K,Q,Q,optimize=False)
 return r,(H+H.T)/2

def modal(d,q):
 x=d/10.;Q=q+q0;M=np.outer(Q,Q)-M0
 return .5*q@(B-x*G)@q-x*q0@G@q+np.einsum('ijkl,ij,kl->',K,M,M,optimize=False)

def calculate(d,q):
 Q=q+q0
 return (EA*d/a/1e6-(Q@G@Q-q0@G@q0)/20000.) # G in millions, denominator 2a

def load_terms(d,q):
 C,U,V=q;T=C0+C
 return {'P0': EA*d/a/1e6,
 'G_CC': -G[0,0]*(C*C+2*C0*C)/20000,
 'G_CU':-2*G[0,1]*(C+C0)*U/20000,
 'G_CV':-2*G[0,2]*(C+C0)*V/20000,
 'G_UU':-G[1,1]*U*U/20000,
 'G_VV':-G[2,2]*V*V/20000}

def _qfix(v,active):
 q=np.zeros(3);q[active]=v;return q

def solve(d,seed,active=(0,1,2)):
 seed=np.array(seed,float);ind=np.array(active,dtype=int)
 def ff(v):return RHP(d,_qfix(v,ind))[0][ind]
 def jj(v):return RHP(d,_qfix(v,ind))[1][np.ix_(ind,ind)]
 o=root(ff,seed[ind],jac=jj,method='hybr',options={'xtol':1e-12,'maxfev':300})
 q=_qfix(o.x,ind);rr,H=RHP(d,q)
 assert np.linalg.norm(rr[ind])<1e-7,('non root',d,q,rr,o.message)
 return q

def exact_point(label,d,branch_type='path'):
 z=path.iloc[np.argmin(abs(path.Delta_mm-d))]
 seed=[z.C_increment_mm,z.U_mm,z.V_mm]
 act=(0,1,2) if z.active_set=='CUV' else (0,1) if z.active_set=='CU' else (0,2) if z.active_set=='CV' else (0,)
 if branch_type=='CU':seed=[23,1.5,0];act=(0,1)
 if branch_type=='saddle':seed=[23,1.5,.04];act=(0,1,2)
 if d==0:seed=[0,0,0];act=(0,)
 q=solve(d,seed,act)
 rr,H=RHP(d,q)
 eig=np.linalg.eigvalsh(H[np.ix_(act,act)])
 C,U,V=q; Qt=C0+C
 terms=load_terms(d,q);Pw=sum(terms.values());Pd=calculate(d,q)
 assert abs(Pw-Pd)<1e-8
 return dict(label=label,Delta_mm=d,C_increment_mm=C,C_total_mm=Qt,U_mm=U,V_mm=V,TOP_w_total_mm=Qt+4*U,
 BOTTOM_right_bay_w_total_mm=math.cos(math.pi*.1125)*Qt-4*V,P_MN=Pd,modal_Pi_kNmm=modal(d,q),
 total_Pi_kNmm=EA*d*d/(2*a*1000)+modal(d,q),R_C_kN=rr[0],R_U_kN=rr[1],R_V_kN=rr[2],
 min_active_eig_kN_mm=eig.min(),active_set=''.join(['C']+['U' if i==1 else 'V' for i in act if i>0]),
 KKT_inactive_V_kN=rr[2] if 2 not in act else np.nan, H_CC=H[0,0],H_CU=H[0,1],H_CV=H[0,2],H_UU=H[1,1],H_UV=H[1,2],H_VV=H[2,2],
 **{'force_'+k+'_MN':v for k,v in terms.items()})

# direct exact points, no FEM reading
cases=[('A',0.),('B',1.),('C',2.2),('D',2.619047619047619),('E',5.),('F',10.),('G',55.)]
rows=[exact_point(label,d) for label,d in cases]
rows+=[exact_point("E'",5.,'CU'),exact_point('E*',5.,'saddle')]
df=pd.DataFrame(rows);df.to_csv(P/'R30_BH100_七个标记点与5mm三根.csv',index=False,encoding='utf-8-sig')
print(df[['label','Delta_mm','C_increment_mm','U_mm','V_mm','P_MN','TOP_w_total_mm','BOTTOM_right_bay_w_total_mm','min_active_eig_kN_mm','active_set']].to_string(index=False))

# Newton demonstrations at Delta=5 for stable CUV and competing CU
nlog=[]
for mode,seed,ind in [('E / CUV stable',[16.0,1.6,1.8],(0,1,2)),("E' / CU constrained",[23.0,1.5,0.0],(0,1))]:
 q=np.array(seed,float)
 for i in range(20):
  r,H=RHP(5.,q);eig=np.linalg.eigvalsh(H[np.ix_(ind,ind)])
  rec=dict(branch=mode,iteration=i,C_mm=q[0],U_mm=q[1],V_mm=q[2],
   R_C_kN=r[0],R_U_kN=r[1],R_V_kN=r[2],free_R_l2=float(np.linalg.norm(r[list(ind)])),min_eig=eig.min())
  if np.linalg.norm(r[list(ind)])<1e-10:
   rec.update(dC=0,dU=0,dV=0,alpha=0);nlog.append(rec);break
  v=-np.linalg.solve(H[np.ix_(ind,ind)],r[list(ind)])
  step=np.zeros(3);step[list(ind)]=v;alpha=1
  while np.linalg.norm(RHP(5.,q+alpha*step)[0][list(ind)])>np.linalg.norm(r[list(ind)]) and alpha>1/128:alpha*=.5
  rec.update(dC=alpha*step[0],dU=alpha*step[1],dV=alpha*step[2],alpha=alpha)
  nlog.append(rec);q=q+alpha*step
  if q[1]<0 or q[2]<0: print('WARNING sign',mode,i,q)
 else:raise RuntimeError('Newton did not converge '+mode)
pd.DataFrame(nlog).to_csv(P/'R30_BH100_Delta5_解析牛顿逐步迭代.csv',index=False,encoding='utf-8-sig')
print('\nNewton iterations:')
print(pd.DataFrame(nlog)[['branch','iteration','C_mm','U_mm','V_mm','free_R_l2','alpha']].to_string(index=False))

# quartic coefficient expansion from EXACT R28 K tensor
C,U,V=sp.symbols('C U V');QQ=[C+C0,U,V];mm=[[sp.expand(QQ[i]*QQ[j]-q0[i]*q0[j]) for j in range(3)] for i in range(3)]
poly=sp.Poly(0,C,U,V,domain='RR')
for i,j,k,l in itertools.product(range(3),repeat=4):
 v=float(K[i,j,k,l]);
 if abs(v)>1e-14:poly+=sp.Poly(mm[i][j]*mm[k][l],C,U,V,domain='RR').mul_ground(v)
coeff=[]
for idx,v in poly.terms():coeff.append(dict(pC=idx[0],pU=idx[1],pV=idx[2],coefficient=float(v)))
pd.DataFrame(coeff).to_csv(P/'R30_含C0的21项膜能多项式系数.csv',index=False,encoding='utf-8-sig')
print('\nPoly terms:')
for z in coeff:print((z['pC'],z['pU'],z['pV']),f"{z['coefficient']:+.12f}")

# exact per-term residual decomposition at Delta=5 E and E'
C,U,V=sp.symbols('C U V');symbolicB=sp.Matrix([C,U,V]);Q=symbolicB+sp.Matrix([C0,0,0]);x=sp.symbols('x')
energy_b=.5*(symbolicB.T*sp.Matrix(B)*symbolicB)[0]
energy_g=-x/2*((Q.T*sp.Matrix(G)*Q)[0]-C0*C0*G[0,0])
energy_q=poly.as_expr();energy_total=sp.expand(energy_b+energy_g+energy_q)
component=[]
for point_label in ['E',"E'"]:
 row=df[df.label==point_label].iloc[0];nums={C:row.C_increment_mm,U:row.U_mm,V:row.V_mm,x:.5}
 for typ,expression in [('B_bending',energy_b),('G_geometric',energy_g),('K_membrane',energy_q)]:
  for var in [C,U,V]:
   deriv=sp.expand(sp.diff(expression,var));val=float(deriv.subs(nums));component.append(dict(label=point_label,term=typ,residual_variable=str(var),contribution_kN=val))
 pd_res=RHP(5.,np.array([row.C_increment_mm,row.U_mm,row.V_mm]))[0]
 assert np.allclose([sum(z['contribution_kN'] for z in component if z['label']==point_label and z['residual_variable']==str(var)) for var in [C,U,V]],pd_res,atol=1e-8)
pd.DataFrame(component).to_csv(P/'R30_BH100_Delta5_虚功三通道逐项抵消.csv',index=False,encoding='utf-8-sig')

# reference path immutable hash
srcpath=DATA/'02_缺陷R16连续稳定路径_无FEM.csv'
sha=hashlib.sha256(srcpath.read_bytes()).hexdigest()
with open(P/'R30_理论阶段锁定_SHA256.json','w',encoding='utf-8') as f:json.dump(dict(case='BH100',C0_mm=12.5,model='R28 original analytic kernel',no_FEM_data_read=True,source_theory_path_sha256=sha,marked_table_sha256=hashlib.sha256((P/'R30_BH100_七个标记点与5mm三根.csv').read_bytes()).hexdigest(),newton_log_sha256=hashlib.sha256((P/'R30_BH100_Delta5_解析牛顿逐步迭代.csv').read_bytes()).hexdigest()),f,indent=2)

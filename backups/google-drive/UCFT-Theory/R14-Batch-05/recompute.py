# R24 independent BH100 reproduction of fixed R16 energy; independent of FEM.
from pathlib import Path
import numpy as np, csv, json
from scipy.optimize import root,brentq
from scipy.linalg import eigh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
O=Path('/mnt/data/R24_BH100_R16_虚功人工复算')
B=np.array([[.861715094350,.005281190827,-.005978446391],[.005281190827,81.3070678645,0],[-.005978446391,0,108.409423819]],float)
G=np.array([[4.35600514864,1.46081346051,-1.65367911261],[1.46081346051,666.971087098,0],[-1.65367911261,0,889.294782798]],float)
z=np.array([.000313813266685,.000360291915729,-.000599430847032,.0419628271272,.0770416030396,.192394315261,-.190904585667,13.0707634892,16.3553327935])
def energy(d,q):
 q=np.asarray(q,float);c,u,v=q; k=B-d/10*G
 q4=z[0]*c**4+z[1]*c**3*u+z[2]*c**3*v+z[3]*c*c*u*u+z[4]*c*c*v*v+z[5]*c*u**3+z[6]*c*v**3+z[7]*u**4+z[8]*v**4
 return .5*q@k@q+q4 # kNmm, modal only
def R(d,q):
 c,u,v=q; k=B-d/10*G
 return k@q+np.array([4*z[0]*c**3+3*z[1]*c*c*u+3*z[2]*c*c*v+2*z[3]*c*u*u+2*z[4]*c*v*v+z[5]*u**3+z[6]*v**3,
 z[1]*c**3+2*z[3]*c*c*u+3*z[5]*c*u*u+4*z[7]*u**3,
 z[2]*c**3+2*z[4]*c*c*v+3*z[6]*c*v*v+4*z[8]*v**3])
def H(d,q):
 c,u,v=q;k=B-d/10*G; h=k.copy()
 h[0,0]+=12*z[0]*c*c+6*z[1]*c*u+6*z[2]*c*v+2*z[3]*u*u+2*z[4]*v*v
 h[0,1]+=3*z[1]*c*c+4*z[3]*c*u+3*z[5]*u*u;h[1,0]=h[0,1]
 h[0,2]+=3*z[2]*c*c+4*z[4]*c*v+3*z[6]*v*v;h[2,0]=h[0,2]
 h[1,1]+=2*z[3]*c*c+6*z[5]*c*u+12*z[7]*u*u
 h[2,2]+=2*z[4]*c*c+6*z[6]*c*v+12*z[8]*v*v
 return h
def P(d,q):
 return 1.7658056*d-(q@G@q)/20000

def C0(d):
 return np.array([0, np.sqrt(max(0,(d/10*G[1,1]-B[1,1])/(4*z[7]))),np.sqrt(max(0,(d/10*G[2,2]-B[2,2])/(4*z[8])))])
def solve(d,init):
 r=root(lambda q:R(d,q),init,jac=lambda q:H(d,q),tol=1e-12)
 assert np.linalg.norm(R(d,r.x))<1e-8, (d,init,r.message)
 return r.x
def Kcond(d,q):
 h=H(d,q);return h[0,0]-h[0,1]**2/h[1,1]-h[0,2]**2/h[2,2]
def fold_fun(a):
 d=a[0];q=a[1:];return np.r_[R(d,q),Kcond(d,q)]
f=root(fold_fun,[4.12826,3.68,1.9063,1.992],tol=1e-12)
assert np.linalg.norm(fold_fun(f.x))<1e-7
fold=f.x
def high(d):
 seeds=[[5,1.9,2.0],[5.83,1.91,2.01],[11,2.0,2.2],[13.5,2.08,2.22],[20,2.3,2.5],[32,3.,3.2],[max(3.68,fold[1]+8*np.sqrt(max(0,d-fold[0]))),1.9+.1*(d-4.1),2+.1*(d-4.1)]]
 for seed in seeds:
  try:
   x=solve(d,seed)
   if x[0]>=fold[1]-0.0001 and min(x[1:])>0 and np.linalg.eigvalsh(H(d,x))[0]>-1e-6:return x
  except (AssertionError,ValueError):continue
 raise RuntimeError(('no stable high root',d))
def sad(d):
 return solve(d,[2.15 if d<4.4 else (.61 if d<5.4 else .2),1.95 if d<4.4 else 2.2,2.03 if d<4.4 else 2.25])
maxwell=brentq(lambda d:energy(d,high(d))-energy(d,C0(d)),4.17,4.22,xtol=1e-13)
D=[1.0,1.23,1.5,fold[0],4.15,maxwell,5.,10.]
recs=[]
for d in D:
 group=[]
 if d==1.0: group=[('平直参考',np.zeros(3))]
 else:
  group.append(('C=0受限',C0(d)))
  if abs(d-fold[0])<1e-10:group.append(('折叠重根',fold[1:]))
  elif d>fold[0]: group.extend([('不稳定连接',sad(d)),('大挠度稳定',high(d))])
 for name,q in group:
  r=R(d,q);h=H(d,q);c,u,v=q
  recs.append({'端缩Δ_mm':d,'根支':name,'C_mm':c,'U_mm':u,'V_mm':v,'P_MN':P(d,q),'上局部最大幅值4U_mm':4*u,'下局部最大幅值4V_mm':4*v,'顶板中心实位移C+4U_mm':c+4*u,
 'R_C_kN':r[0],'R_U_kN':r[1],'R_V_kN':r[2], 'λ_min_kN每mm':np.linalg.eigvalsh(h)[0], 'Kcond_kN每mm':Kcond(d,q),'模态势能_kNmm':energy(d,q),'总应变能_kNmm':882.9028*d*d+energy(d,q),
 '相比C0势能_kNmm':energy(d,q)-energy(d,C0(d)) if d>1.0 else 0,
 'K11':h[0,0],'K12':h[0,1],'K13':h[0,2],'K22':h[1,1],'K33':h[2,2]})
with (O/'R24_BH100_各示例点全部残量与切线.csv').open('w',newline='',encoding='utf-8-sig') as fl:
 w=csv.DictWriter(fl,recs[0].keys());w.writeheader();w.writerows(recs)
print('fold',fold,'maxwell',maxwell)
print('D=5 entries')
for x in recs:
 if abs(x['端缩Δ_mm']-5)<1e-9:
  print(x)
# Separate each term in C, U, V residual and axial relief for selected states
def terms(d,q):
 c,u,v=q;t=d/10
 ac=(B-G*t)@q
 rterm={'C线性项':ac[0],'C^3':4*z[0]*c**3,'C^2U':3*z[1]*c*c*u,'C^2V':3*z[2]*c*c*v,'CU^2':2*z[3]*c*u*u,'CV^2':2*z[4]*c*v*v,'U^3':z[5]*u**3,'V^3':z[6]*v**3,
 'U线性项':ac[1],'U方程C^3':z[1]*c**3,'U方程C²U':2*z[3]*c*c*u,'U方程CU²':3*z[5]*c*u*u,'U方程U³':4*z[7]*u**3,
 'V线性项':ac[2],'V方程C^3':z[2]*c**3,'V方程C²V':2*z[4]*c*c*v,'V方程CV²':3*z[6]*c*v*v,'V方程V³':4*z[8]*v**3,
 '无鼓曲参考P_MN':1.7658056*d,
 'C²减载_MN':-G[0,0]*c*c/20000,'CU减载_MN':-2*G[0,1]*c*u/20000,'CV减载_MN':-2*G[0,2]*c*v/20000,'U²减载_MN':-G[1,1]*u*u/20000,'V²减载_MN':-G[2,2]*v*v/20000}
 return rterm
breaks=[]
for x in recs:
 if x['端缩Δ_mm']>3.9:
  q=np.array([x['C_mm'],x['U_mm'],x['V_mm']]);row={'Δ_mm':x['端缩Δ_mm'],'根支':x['根支']};row.update(terms(x['端缩Δ_mm'],q));breaks.append(row)
with (O/'R24_BH100_虚功逐项代入展开.csv').open('w',newline='',encoding='utf-8-sig') as fl:
 w=csv.DictWriter(fl,breaks[0].keys());w.writeheader();w.writerows(breaks)
# iteration traces: fixed d=5, saddle and high, following explicit Newton steps
its=[]
for typ,init in [('鞍点',[.55,2.2,2.27]),('大挠度稳定',[12.,2.0,2.2])]:
 x=np.array(init,float)
 for i in range(9):
  rr=R(5,x);hv=H(5,x);dx=np.linalg.solve(hv,-rr)
  its.append({'根支':typ,'步':i,'C':x[0],'U':x[1],'V':x[2],'R_C':rr[0],'R_U':rr[1],'R_V':rr[2],'残量二范数_kN':np.linalg.norm(rr),'牛顿ΔC':dx[0],'牛顿ΔU':dx[1],'牛顿ΔV':dx[2]})
  if np.linalg.norm(rr)<1e-11:break
  x=x+dx
with (O/'R24_BH100_牛顿迭代逐步记录.csv').open('w',newline='',encoding='utf-8-sig') as fl:
 w=csv.DictWriter(fl,its[0].keys());w.writeheader();w.writerows(its)
# cross compare saved R21 data
import pandas as pd
old=pd.read_csv('/mnt/data/UCFT_R21_BH100_R16_三支路与理论谱系/R16_代表端缩_三支路手工核对.csv')
for r in recs:
 d=r['端缩Δ_mm'];typ=r['根支']
 if d==1 or d==1.23 or d==1.5:continue
 old_kind={'C=0受限':'低幅值C=0','折叠重根':'折叠点','不稳定连接':'不稳定连接支','大挠度稳定':'大幅值稳定支'}[typ]
 sub=old[(np.isclose(old.delta_mm,d,rtol=0,atol=2e-9))&(old.root==old_kind)]
 if len(sub):
  assert abs(sub.iloc[0].P_MN-r['P_MN'])<1e-9,(d,typ,sub.iloc[0].P_MN,r['P_MN'])
print('saved R21 check good')
# curves plotting no FEM
oldp=pd.read_csv('/mnt/data/UCFT_R21_BH100_R16_三支路与理论谱系/R16_三支路_完整平衡势能切线荷载.csv')
plt.rcParams['font.sans-serif']=['Noto Sans CJK JP','DejaVu Sans'];plt.rcParams['axes.unicode_minus']=False
fig,ax=plt.subplots(2,2,figsize=(13.0,9.0),layout='constrained')
labels={'低幅值C=0':'C=0 受限','不稳定连接支':'不稳定鞍点','大幅值稳定支':'大挠度稳定'}
styles=['--',':','-']
for j,(typ,style) in enumerate(zip(labels,styles)):
 tab=oldp[oldp.branch==typ].sort_values('Delta_mm'); lab=labels[typ]
 ax[0,0].plot(tab.Delta_mm,tab.P_MN,style,label=lab,linewidth=2)
 ax[0,1].plot(tab.C_mm,tab.P_MN,style,label=lab,linewidth=2)
 ax[1,0].plot(tab.Delta_mm,tab.C_mm,style,label=lab,linewidth=2)
 ax[1,1].plot(tab.Delta_mm,tab.relative_to_C0_kNmm,style,label=lab,linewidth=2)
for a,(x,y,xl,yl) in zip(ax.flat,[('Delta_mm','P_MN','端缩 Δ (mm)','轴力 P (MN)'),('C_mm','P_MN','整体幅值 C (mm)','轴力 P (MN)'),('Delta_mm','C_mm','端缩 Δ (mm)','整体幅值 C (mm)'),('Delta_mm','relative_to_C0_kNmm','端缩 Δ (mm)','相对 C=0 支模态能 (kN·mm)')]):
 a.set(xlabel=xl,ylabel=yl);a.grid(alpha=.22)
 a.legend(fontsize=8)
for x in recs:
 if abs(x['端缩Δ_mm']-5)<1e-8:
  ax[0,0].scatter(x['端缩Δ_mm'],x['P_MN'],s=52,zorder=4)
  ax[0,1].scatter(x['C_mm'],x['P_MN'],s=52,zorder=4)
  ax[1,0].scatter(x['端缩Δ_mm'],x['C_mm'],s=52,zorder=4)
  ax[1,1].scatter(x['端缩Δ_mm'],x['相比C0势能_kNmm'],s=52,zorder=4)
for a in [ax[0,0],ax[1,0],ax[1,1]]:
 a.axvline(fold[0],linestyle='-.',linewidth=1.1)
 a.axvline(maxwell,linestyle=':',linewidth=1.1)
ax[0,0].set_xlim(3.9,10.1);ax[0,1].set_xlim(-1,35);ax[1,0].set_xlim(3.9,10.1);ax[1,1].set_xlim(4.1,5.5)
fig.suptitle('BH100 · R16 三元虚功独立复算：三支路与端缩5mm示例点',fontsize=14)
fig.savefig(O/'BH100_R16_三根支四图与5mm点位.png',dpi=200);plt.close(fig)
fig2,ax2=plt.subplots(1,2,figsize=(12.5,5.0),layout='constrained')
for typ,style in zip(labels,styles):
 tab=oldp[oldp.branch==typ].sort_values('Delta_mm')
 ax2[0].plot(tab.C_mm+4*tab.U_mm,tab.P_MN,style,label=labels[typ],linewidth=2)
 ax2[1].plot(4*tab.V_mm,tab.P_MN,style,label=labels[typ],linewidth=2)
for a,xlabel in zip(ax2,['上钢壳板中心指定点位移 C+4U (mm)','下钢壳局部分量幅值 4V (mm)']):
 a.set(xlabel=xlabel,ylabel='轴力 P (MN)');a.grid(alpha=.22);a.legend(fontsize=8)
for x in recs:
 if abs(x['端缩Δ_mm']-5)<1e-8:
  ax2[0].scatter(x['顶板中心实位移C+4U_mm'],x['P_MN'],s=50,zorder=5)
  ax2[1].scatter(x['下局部最大幅值4V_mm'],x['P_MN'],s=50,zorder=5)
fig2.savefig(O/'BH100_R16_荷载指定位置挠度与下钢壳局部幅值.png',dpi=200);plt.close(fig2)
# energy barrier d=5; for each C positive choose U,V roots minimizing local U,V
from scipy.optimize import root
cs=np.linspace(0,17,250);uv=C0(5)[1:];profiles=[]
for c in cs:
 s=root(lambda y:R(5,[c,*y])[1:],uv,jac=lambda y:H(5,[c,*y])[1:,1:],tol=1e-12)
 assert np.linalg.norm(R(5,[c,*s.x])[1:])<1e-7
 uv=s.x
 profiles.append((c,energy(5,[c,*uv])-energy(5,C0(5))))
fig3,aa=plt.subplots(figsize=(9.0,5),layout='constrained')
aa.plot([x[0] for x in profiles],[x[1] for x in profiles],linewidth=2)
for x in recs:
 if abs(x['端缩Δ_mm']-5)<1e-8:
  aa.scatter(x['C_mm'],x['相比C0势能_kNmm'],s=70,label=x['根支']);
aa.set(xlabel='整体幅值 C (mm)',ylabel='相对 C=0 支模态能 (kN·mm)',title='BH100 端缩5mm：固定端缩的能量剖面');aa.legend();aa.grid(alpha=.25)
fig3.savefig(O/'BH100_R16_5mm_三驻值与能量屏障.png',dpi=200);plt.close(fig3)
# summary JSON
summ={'fold':[float(v) for v in fold],'maxwell':float(maxwell),'selected_states':recs}
(O/'R24_结果.json').write_text(json.dumps(summ,ensure_ascii=False,indent=2),encoding='utf-8')

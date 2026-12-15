import importlib.util,sys,math
from pathlib import Path
import numpy as np,pandas as pd
P=Path('/mnt/data');sys.path.insert(0,str(P))
import BH100_INP_双环控制带非线性试算 as b
from scipy.optimize import root
chi,aa=b.r.shape([(.0,.5,b.r.hermite(0,.5,1,2**-.5,0,-1,-np.pi**2/4,0)),(.5,1,b.r.hermite(.5,1,2**-.5,0,-1,-np.pi/2,0,0))],3)
m=b.Model(chi,'弹性基准',.125)
D=[1,2,3,4,5,7.5,10,12.5,15,17.5,20,22.5,25,27.5,30,32.5,35,37.5,40,45,50]
aa=pd.read_csv(P/'BH100_INP_nu030_双环弹性延伸至50mm.csv').to_dict('records')
baseline=pd.DataFrame(aa)
baseline.to_csv(P/'BH100_INP_nu030_双环弹性延伸至50mm.csv',index=False)
B=pd.read_csv(P/'BH100_INP_UHPC多折线_双环控制带三元敏感性.csv')
res=[]
for _,r in B[B.branch=='CUV'].iterrows():
    ell=m if False else None
    d=r.Delta_mm;c=r.C_mm
    a=r.ez; b0=r.ex; kz=r.kz; kx=r.kx
    ec0=119.49/43400.;et0=5.571309/43400.
    # Both top/bottom face, along thickness linear
    vals=dict(model=r.model,Delta_mm=d,mean_ex=b0,face_ex_min=b0-21*abs(kx),face_ex_max=b0+21*abs(kx),mean_ez=a,face_ez_min=a-21*abs(kz),face_ez_max=a+21*abs(kz),
              t_crack_started=(b0+21*abs(kx)>et0),t_peak_started=(b0+21*abs(kx)>.000804+7.3/43400),
              c_inelastic_started=(-a+21*abs(kz)>ec0),c_peak_started=(-a+21*abs(kz)>.000248848+141.1/43400))
    res.append(vals)
pd.DataFrame(res).to_csv(P/'BH100_INP_双环带代表截面厚度材料状态.csv',index=False)
# derivatives checks of potential (just UHPC correction; elastic potential analytic), save
checks=[]
models_chk={'.125':m,'.0625':b.Model(chi,'gradientcheck_small',.0625)}
for row in B[(B.branch=='CUV')&(B.Delta_mm.isin([5,20,30,40]))].itertuples():
    mm=models_chk['.125' if '0.125' in row.model else '.0625']
    q=np.array([row.C_mm,row.U_mm,row.V_mm]); d=row.Delta_mm
    def energy(d,q):
        c=q[0];lv,le,rl,st,xv,zv,zmid=mm.intern(d,c)
        # exact existing elastic R16 potential + exact section correction
        E0=sum(coef*np.prod(np.power(np.array([d,*q]),np.array(key))) for key,coef in mm.coefs.items())
        return E0+(mm.Ax*xv[0]+mm.Az*zv[0]+.5*mm.K*(lv-le)**2)/1000
    h=1e-3
    R,p,_=mm.reval(d,q,True)
    fdC=(energy(d,q+np.array([h,0,0]))-energy(d,q-np.array([h,0,0])))/(2*h)
    fdd=(energy(d+h,q)-energy(d-h,q))/(2*h)/1000
    checks.append(dict(model=row.model,Delta_mm=d,RC_kN=R[0],partial_P_MN=p,fd_Rc_kN=fdC,fd_P_MN=fdd,difference_RC_kN=R[0]-fdC,difference_P_MN=p-fdd))
pd.DataFrame(checks).to_csv(P/'BH100_INP_双环带功共轭有限差分核验.csv',index=False)
print('GRAD_CHECK',pd.DataFrame(checks).to_string(index=False))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family']='DejaVu Sans'
fig,ax=plt.subplots(1,2,figsize=(11,4.3))
A=baseline[baseline.branch=='CUV']
ax[0].plot(A.Delta_mm,A.P_MN,'k--',label='A: elastic (INP nu=0.30)')
ax[1].plot(A.Delta_mm,A.C_mm,'k--',label='A: elastic')
for model,group in B[B.branch=='CUV'].groupby('model'):
    tag='B: section bands 1/8' if '0.125' in model else 'B: section bands 1/16'
    ax[0].plot(group.Delta_mm,group.P_MN,'-o',ms=3,label=tag)
    ax[1].plot(group.Delta_mm,group.C_mm,'-o',ms=3,label=tag)
ax[0].set_ylabel('Axial reaction P (MN)');ax[1].set_ylabel('Overall increment C (mm)')
for a in ax:a.set_xlabel('End shortening Delta (mm)');a.grid(alpha=.25);a.legend(fontsize=9)
fig.tight_layout();fig.savefig(P/'BH100_INP_正式多折线_双环带弹性非线性对比.png',dpi=200)
fig,ax=plt.subplots(1,2,figsize=(11,4.3))
for model,group in B[B.branch=='CUV'].groupby('model'):
    tag='1/8' if '0.125' in model else '1/16'
    ax[0].plot(group.Delta_mm,group.ex,'o-',ms=3,label='X-band, width '+tag)
    ax[1].plot(group.Delta_mm,-group.ez,'o-',ms=3,label='Z-band, width '+tag)
ax[0].axhline(5.571309/43400,color='k',ls=':',lw=1,label='Initial cracking')
ax[0].axhline(.000804+7.3/43400,color='gray',ls='--',lw=1,label='Tensile peak')
ax[1].axhline(119.49/43400,color='k',ls=':',lw=1,label='Initial compressive inelastic')
ax[1].axhline(.000248848+141.1/43400,color='gray',ls='--',lw=1,label='Compressive peak')
ax[0].set_ylabel('Mean transverse ring strain');ax[1].set_ylabel('Mean longitudinal ring compression')
for a in ax:a.grid(alpha=.25);a.legend(fontsize=8);a.set_xlabel('End shortening Delta (mm)')
fig.tight_layout();fig.savefig(P/'BH100_INP_双环带平均应变与材料节点.png',dpi=190)

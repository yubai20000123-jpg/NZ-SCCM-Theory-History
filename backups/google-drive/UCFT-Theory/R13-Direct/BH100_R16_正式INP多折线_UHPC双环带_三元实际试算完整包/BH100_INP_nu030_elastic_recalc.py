import os,time,importlib.util,csv,json
from pathlib import Path
import numpy as np
from scipy.optimize import root
import sympy as sp
p=Path('/mnt/data')
s=importlib.util.spec_from_file_location('rings',p/'R16_B400_双环乘积函数_解析投影与三元计算.py');rings=importlib.util.module_from_spec(s);s.loader.exec_module(rings)
rings.old.nu_c=.30
ring,rcoef=rings.shape([(.0,.5,rings.hermite(0,.5,1,2**-.5,0,-1,-np.pi**2/4,0)),(.5,1,rings.hermite(.5,1,2**-.5,0,-1,-np.pi/2,0,0))],3)
phis=[('R16原半波',rings.old.phi),('五点高度匹配双环',ring)]
outputs=[];stats=[]
for name,shape in phis:
    t0=time.perf_counter();print('START',name,flush=True)
    f,J,P,energy=rings.force_model(shape)
    stats.append({'name':name,'nterms':len(energy),'elapsed_seconds':time.perf_counter()-t0})
    all_states={}
    for branch in ['CUV','CU']:
        prev=np.array([17.6,1.7,1.85]) if branch=='CUV' else np.array([22.9,1.5,0.])
        for delta in [1,2,3,4,5,7.5,10,12.5,15,17.5,20,25,30]:
            ids=np.arange(3 if branch=='CUV' else 2)
            def pose(y):return np.r_[y,0.] if branch=='CU' else np.asarray(y)
            sols=[]
            for guess in [prev[ids],np.array([12+10*delta/5,1.5+delta*.2,1.8+delta*.2])[ids],np.array([17.619157,1.712832,1.846874])[ids]]:
                rr=root(lambda y:f(delta,pose(y))[ids],guess,jac=lambda y:J(delta,pose(y))[np.ix_(ids,ids)],tol=1e-11)
                xx=pose(rr.x)
                resid=np.max(np.abs(f(delta,xx)[ids]));eig=np.linalg.eigvalsh(J(delta,xx)[np.ix_(ids,ids)]).min()
                kkt=branch=='CUV' or f(delta,xx)[2]>-1e-7
                if resid<1e-6 and xx.min()>-1e-7 and eig>0 and kkt: sols.append((np.linalg.norm(xx-prev),xx,resid,eig))
            if not sols:
                print('MISS',name,branch,delta,flush=True);continue
            _,xx,resid,eig=min(sols,key=lambda z:z[0]);prev=xx
            datum=dict(model=name,branch=branch,Delta_mm=delta,C_mm=xx[0],U_mm=xx[1],V_mm=xx[2],P_MN=P(delta,xx),resid_kN=resid,eigmin=eig,RV_kN=f(delta,xx)[2]);outputs.append(datum)
            print('SOLVED',name,branch,delta,round(datum['P_MN'],7),np.round(xx,4),flush=True)
    print('DONE',name,'seconds',time.perf_counter()-t0,flush=True)
import pandas as pd
pd.DataFrame(outputs).to_csv(p/'BH100_INP_nu030_R16与五点双环_线弹性重平衡.csv',index=False)
pd.DataFrame(stats).to_csv(p/'BH100_INP_nu030_线弹性积分统计.csv',index=False)
ref=pd.DataFrame(outputs);j=ref.pivot_table(index=['branch','Delta_mm'],columns='model',values=['C_mm','U_mm','V_mm','P_MN'])
for k in ['C_mm','U_mm','V_mm','P_MN']:
    if (k,'五点高度匹配双环') in j and (k,'R16原半波') in j:
        j[(k,'双环相对R16_%')]=(j[(k,'五点高度匹配双环')]/j[(k,'R16原半波')]-1)*100
j.to_csv(p/'BH100_INP_nu030_R16双环弹性误差.csv')
print('SUMMARY',j.round(5).to_string(),flush=True)

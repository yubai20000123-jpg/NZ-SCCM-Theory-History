import sys
from pathlib import Path
import numpy as np,pandas as pd
P=Path('/mnt/data');sys.path.insert(0,str(P))
import BH100_INP_双环控制带非线性试算 as b
r=b.r
chi,aa=r.shape([(.0,.5,r.hermite(0,.5,1,2**-.5,0,-1,-np.pi**2/4,0)),(.5,1,r.hermite(.5,1,2**-.5,0,-1,-np.pi/2,0,0))],3)
m=b.Model(chi,'NU_INP',.125)
band=pd.read_csv(P/'BH100_INP_UHPC多折线_双环控制带三元敏感性.csv');band=band[band.model.str.contains('0.125')]
arr=[]
for row in band.itertuples():
 d=row.Delta_mm;q=np.array([row.C_mm,row.U_mm,row.V_mm]);c=q[0]
 ee=sum(float(coef)*np.prod(np.power(np.array([d,*q]),np.array(key))) for key,coef in m.coefs.items())
 lv,le,rr,st,x,z,ez=m.intern(d,c)
 correction=(m.Ax*x[0]+m.Az*z[0]+.5*m.K*(lv-le)**2)/1000
 arr.append({'Delta_mm':d,'branch':row.branch,'P_MN':row.P_MN,'potential_kNmm':ee+correction,'elastic_part_kNmm':ee,'correction_kNmm':correction,'eigmin':row.eigmin})
df=pd.DataFrame(arr);df.to_csv(P/'BH100_INP_双环带CU_CUV稳态总能比较.csv',index=False)
print(df[df.Delta_mm.isin([3,4,5,7.5])].to_string(index=False))

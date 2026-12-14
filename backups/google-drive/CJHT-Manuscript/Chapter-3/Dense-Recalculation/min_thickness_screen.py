from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
raw=pd.read_csv(p/'01_加密全场_xi每0.25_alpha每0.05百分点.csv',usecols=['grade','section','xi','alpha','eta','t_s','t_u'])
rows=[]
for min_t in (6,8,10,12):
 sub=raw[raw.t_s>=min_t].copy()
 for (grade,section,xi),g in sub.groupby(['grade','section','xi']):
  j=g.eta.idxmax();r=raw.loc[j]
  rows.append(dict(grade=grade,section=section,xi=xi,min_face_thickness_mm=min_t,
                   alpha_opt=r.alpha,eta_opt=r.eta,steel_face_thickness_mm=r.t_s,
                   feasible_candidates=len(g)))
out=pd.DataFrame(rows)
out.to_csv(p/'08_钢面板最小厚度敏感性_6_8_10_12mm.csv',index=False,encoding='utf-8-sig')
print(out[(out.section=='wall')&(out.xi.isin([10,20,25,30,40,60,80]))&(out.min_face_thickness_mm==8)][['grade','xi','alpha_opt','eta_opt','steel_face_thickness_mm']].round(3).to_string(index=False))

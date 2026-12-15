from pathlib import Path
import sys, numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib import font_manager
font_manager.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
sys.path.insert(0,'/mnt/data')
from BH100_五点集中转动_精确解析三元模型 import OneD,Integrals, EC,NUC,TC,B,L
p=Path('/mnt/data'); plt.rcParams.update({'font.family':'Noto Sans CJK JP','axes.unicode_minus':False,'font.size':11,'figure.dpi':150})
allr=pd.read_csv(p/'BH100_五点三点集中转动_带宽扫描与三元平衡.csv')
sl=pd.read_csv(p/'BH100_集中转动_sine_0.1_0.1_三元解.csv')
c2=pd.read_csv(p/'BH100_集中转动_five_c2_0.1_0.1_三元解.csv')
c2b=pd.read_csv(p/'BH100_集中转动_five_c2_0.2_0.2_三元解.csv')
samples=[('原R16',sl),('三点 δ=0.10',allr.query("profile=='three' and abs(d0-0.1)<1e-8")),('五点 δ=0.10',allr.query("profile=='five' and abs(d0-0.1)<1e-8")),('五点 δ=0.20',allr.query("profile=='five' and abs(d0-0.2)<1e-8")),('五点 δ=0.24',allr.query("profile=='five' and abs(d0-0.24)<1e-8"))]
for col,title,ylab,stem in [('C_mm','整体新增鼓曲 C','C (mm)','挠度'),('P_MN','轴向荷载','轴力 P (MN)','荷载')]:
 fig,ax=plt.subplots(figsize=(8,5.2))
 for lab,df in samples:ax.plot(df.Delta_mm,df[col],marker='o',ms=4,label=lab)
 ax.set(xlabel='端缩 Δ (mm)',ylabel=ylab,title='BH100 线弹性三点／五点集中转动 — '+title)
 ax.grid(alpha=.25);ax.legend(ncol=2);fig.tight_layout()
 fig.savefig(p/f'BH100_集中转动_{stem}端缩解析对照.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5.2))
for lab,typ,d in [('原 R16','sine',.1),('三点 δ=0.10','three',.1),('五点 δ=0.10','five',.1),('五点 δ=0.20','five',.2),('五点 δ=0.24','five',.24)]:
 o=Integrals(typ,d,d)
 xx=np.linspace(0,1,701)
 yy=[o.eval_factors('x',((1,0),),float(s)) for s in xx]
 ax.plot(xx,yy,label=lab)
ax.axvline(.5,linestyle=':',alpha=.8)
ax.set(xlabel='归一化半跨坐标 s',ylabel='F(s)',title='轴向／横向母线形状（五点控制位置 s=0.5）')
ax.grid(alpha=.25);ax.legend();fig.tight_layout();fig.savefig(p/'BH100_集中转动_三五点母线形状.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5.2))
for lab,typ,d in [('原 R16','sine',.1),('五点 δ=0.10','five',.1),('五点 δ=0.20','five',.2),('五点 δ=0.24','five',.24)]:
 o=Integrals(typ,d,d)
 xx=np.linspace(0,1,1001)
 yy=[o.eval_factors('x',((1,2),),float(s)) for s in xx]
 ax.plot(xx,yy,label=lab)
ax.axvline(.5,linestyle=':',alpha=.8)
ax.set(xlabel='归一化半跨坐标 s',ylabel="F''(s)",title='法向曲率集中位置：拱顶区与四分控制带')
ax.grid(alpha=.25);ax.legend();fig.tight_layout();fig.savefig(p/'BH100_集中转动_曲率控制带分布.png',dpi=180);plt.close(fig)
# Table with baseline relative errors at Delta=5,10,20,30
r16=sl.set_index('Delta_mm');rows=[]
for name,d in samples:
 for _,r in d.iterrows():
  if r.Delta_mm not in r16.index:continue
  b=r16.loc[r.Delta_mm]
  rows.append(dict(model=name,Delta_mm=r.Delta_mm,C_mm=r.C_mm,P_MN=r.P_MN,dC_pct=(r.C_mm/b.C_mm-1)*100,dP_pct=(r.P_MN/b.P_MN-1)*100, U_mm=r.U_mm,V_mm=r.V_mm))
pd.DataFrame(rows).to_csv(p/'BH100_集中转动_三点五点与R16完整误差表.csv',index=False)

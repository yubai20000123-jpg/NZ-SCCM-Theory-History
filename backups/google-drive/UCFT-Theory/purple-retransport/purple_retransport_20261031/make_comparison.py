from pathlib import Path
import pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
q=Path(__file__).resolve().parent
old=q
allrows=[]
for name,loc in [('Legacy',old/'legacy_b2500.csv'),('Legacy',old/'legacy_b5000.csv'),('Bounded cap',q/'bounded_roots.csv'),('Lateral release + bounded cap',q/'lateral_bounded_roots.csv')]:
 df=pd.read_csv(loc)
 if name=='Legacy': b=2500 if '2500' in loc.name else 5000
 for row in df.dropna(subset=['W']).itertuples():
  if name=='Legacy' and row.kind!='boundary_A0':continue
  allrows.append(dict(variant=name,b=b if name=='Legacy' else row.b,d=row.d,W=row.W,A=row.A,P_MN=row.MN if name=='Legacy' else row.P_MN,kind=row.kind))
x=pd.DataFrame(allrows)
x.to_csv(q/'comparison.csv',index=False)
for b in [2500,5000]:
 fig,ax=plt.subplots(figsize=(8,5))
 for name,grp in x[x.b==b].groupby('variant'):
  a=grp.sort_values('d');ax.plot(a.d,a.P_MN,marker='o',label=name)
 ax.set(xlabel='Axial shortening strain d',ylabel='Steel shell axial force (MN)',title=f'b={b}mm: same two-mode skeleton, three cap/lateral treatments')
 ax.legend();ax.grid(alpha=.25);fig.tight_layout();fig.savefig(q/f'comparison_b{b}.png',dpi=180);plt.close(fig)
print(x.groupby(['variant','b']).size())

import pandas as pd,matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(8.4,5.3))
for b,marker in [(2500,'o'),(5000,'s')]:
 df=pd.read_csv(f'/mnt/data/purple_two_mode_20261031/BH_b{b}_two_mode_roots.csv')
 for kind,style in [('boundary_A0','-'),('interior','--')]:
  z=df[(df.kind==kind)&(df.projected_Q_nonnegative==True)].sort_values('d')
  if len(z):ax.plot(z.d,z.MN,marker=marker,ls=style,label=f'b={b} mm, '+('A=0' if kind=='boundary_A0' else 'W>0,A>0'))
  reject=df[(df.kind==kind)&(df.projected_Q_nonnegative==False)]
  if len(reject):ax.scatter(reject.d,reject.MN,marker='x',s=80,color='gray',label=f'b={b} negative projected Q')
ax.set(xlabel='Prescribed axial compressive strain d',ylabel='Axial force P (MN)',title='Two-mode purple transfer: accepted algebraic roots (not a verified path)')
ax.grid(alpha=.25);ax.legend(fontsize=8);fig.tight_layout();fig.savefig('/mnt/data/purple_two_mode_20261031/two_mode_roots.png',dpi=180)

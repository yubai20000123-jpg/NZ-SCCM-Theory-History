import math,csv,collections,sys,zipfile
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import brentq
from pathlib import Path
sys.path.insert(0,'/mnt/data');from v46_run import calc
R=Path('/mnt/data/V46_钢箱第2章交叉计算')
plt.rcParams['font.sans-serif']=['Noto Sans CJK SC','DejaVu Sans'];plt.rcParams['axes.unicode_minus']=False
# figure 6 long count best in selected parent geometry
best={}
with open(R/'07_去重统一原始母表.csv',encoding='utf-8-sig') as f:
 for z in csv.DictReader(f):
  if z['feasible']!='1' or float(z['fy'])!=355 or float(z['L'])!=3000 or float(z['xi_s'])!=40:continue
  br=z['branch'];nl=int(z['nl']);
  if br not in ('R0','FF','FR','RF','RR'):continue
  key=(br,nl)
  if key not in best or float(z['eta_m'])>float(best[key]['eta_m']):best[key]=z
fig,ax=plt.subplots(figsize=(8.8,5.5))
for br in ('R0','FF','FR','RF','RR'):
 points=sorted((nl,float(z['eta_m'])) for (b,nl),z in best.items() if b==br)
 if points:ax.plot(*zip(*points),marker='o',markersize=3,label=br+(' conditional' if br in ('FF','FR') else ' lower' if br=='RF' else ''))
ax.set(xlabel='Number of longitudinal ribs per wall nl',ylabel='Best sampled ηs (m)',title='Longitudinal rib count · Q355, ξs=40, L=3000 mm');ax.legend();ax.grid(True,alpha=.25);fig.tight_layout();fig.savefig(R/'图6_纵肋数量与四类效率.png',dpi=180);plt.close(fig)
# threshold root and table, this is a local close-up after full crossed group densities
fn=lambda x:calc(355,3000,40,1,1,7,1,1,x)['gamma_t']-calc(355,3000,40,1,1,7,1,1,x)['gamma_t_star']
root=brentq(fn,9.8,10,xtol=1e-13)
samples=[root-.1,root-.05,root-.01,root-.001,root-.0001,root-1e-6,root,root+1e-6,root+0.0001,root+.001]
rows=[calc(355,3000,40,1,1,7,1,1,r) for r in samples]
with open(R/'16_刚度临界附近_固定构造细化.csv','w',encoding='utf-8-sig',newline='') as f:
 hdr=['r_t','gamma_t','gamma_t_star','gamma_t_ratio','branch','eta_m','Nu_kN','g_total','formula','exactness','feasible'];w=csv.DictWriter(f,fieldnames=hdr);w.writeheader()
 for z in rows:w.writerow({k:z.get(k) for k in hdr})
print('BOUNDARY',root)
for z in rows:print('BOUNDARY_ROW',z['r_t'],z['branch'],z['gamma_t_ratio'],z['eta_m'],z['exactness'])
fig,ax=plt.subplots(figsize=(8.8,5.5))
xs=[root-.2+i*.002 for i in range(111)]
parts={'RF':[],'RR':[]}
for x in xs:
 if x>10:continue
 z=calc(355,3000,40,1,1,7,1,1,x)
 if z['feasible'] and z['branch'] in parts:parts[z['branch']].append((x,z['eta_m']))
for br,pts in parts.items():
 if pts:ax.plot(*zip(*pts),label=br+(' conservative lower' if br=='RF' else ' code cell'),marker='.',markersize=2)
ax.axvline(root,linestyle='--',label='gamma_t/gamma_t*=1')
ax.set(xlabel='Transverse stiffener height/thickness rt',ylabel='ηs (m)',title='Code-branch switch vs physical continuity · Q355, ξs=40');ax.legend();ax.grid(True,alpha=.25);fig.tight_layout();fig.savefig(R/'图7_横肋刚柔临界加密.png',dpi=180);plt.close(fig)
# figure 8 diaphragm variants with each 4 types; variable sample optimum by family
bestd=collections.defaultdict(dict)
with open(R/'14_横隔板不同重量_七类最高效率.csv',encoding='utf-8-sig') as f:
 for z in csv.DictReader(f):
  if float(z['fy'])==355 and float(z['L'])==3000:
   bestd[z['branch']][z['family']]=float(z['eta_m'])
fig,ax=plt.subplots(figsize=(8.6,5.1))
for br in ('N0','R0','FF','FR','RF','RR'):
 vv=bestd.get(br,{})
 if len(vv)==3:ax.plot((1,2,3),[vv[f'D{i}'] for i in (1,2,3)],marker='o',label=br)
ax.set(xticks=[1,2,3],xticklabels=['150×12','200×16','250×20'],xlabel='Full diaphragm ring width × thickness (mm)',ylabel='Best sampled ηs (m)',title='Diaphragm self-weight sensitivity · Q355, L=3000');ax.grid(True,alpha=.25);ax.legend();fig.tight_layout();fig.savefig(R/'图8_完整横隔板构造计重变化.png',dpi=180);plt.close(fig)
with zipfile.ZipFile('/mnt/data/V46_钢箱第2章完整交叉计算包.zip','a',zipfile.ZIP_DEFLATED,compresslevel=5) as f:
 for p in R.iterdir():
  if p.name.startswith(('15_','16_','图6_','图7_','图8_')):f.write(p,arcname=p.name)
 f.write('/mnt/data/v46_extra_figures.py','v46_extra_figures.py')
print('ZIP_MB',round(Path('/mnt/data/V46_钢箱第2章完整交叉计算包.zip').stat().st_size/1e6,2))

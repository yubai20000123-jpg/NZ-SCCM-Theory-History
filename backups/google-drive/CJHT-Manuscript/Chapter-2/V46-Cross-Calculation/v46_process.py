import csv,collections,math,json,zipfile,os
from pathlib import Path
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path('/mnt/data/V46_钢箱第2章交叉计算')
fromfiles=[R/'05_加密A_宽厚比15至40_Q355.csv',R/'06_加密B_宽厚比40至80_Q355.csv',R/'01_全参数原始计算母表.csv']
ALL=R/'07_去重统一原始母表.csv'
seen=set();counts=collections.Counter();good=collections.Counter();best={};bestby={}; best_norm={}; by_fy=collections.Counter();pareto_points=collections.defaultdict(list);real_corner=[]; stif_rows=[]
key_cols=['fy','L','xi_s','nl','mu_l','r_l','nt','mu_t','r_t']
nrows=0
with open(ALL,'w',encoding='utf-8-sig',newline='') as fo:
 for f in fromfiles:
  with open(f,'r',encoding='utf-8-sig') as fi:
   reader=csv.DictReader(fi)
   if not nrows:
    names=['case_id']+reader.fieldnames;writer=csv.DictWriter(fo,fieldnames=names);writer.writeheader()
   for z in reader:
    k=tuple(z[s] for s in key_cols)
    if k in seen:continue
    seen.add(k);nrows+=1;z={'case_id':f'V46-{nrows:07d}',**z};writer.writerow(z)
    br=z['branch'];counts[br]+=1
    if z['feasible']!='1':continue
    good[br]+=1;fy=float(z['fy']);L=int(float(z['L']));xi=float(z['xi_s']);eta=float(z['eta_m']);
    grp=(fy,L,br);grp2=(fy,L,xi,br)
    if math.isfinite(eta):
      if grp not in best or eta>float(best[grp]['eta_m']):best[grp]=z
      if grp2 not in bestby or eta>float(bestby[grp2]['eta_m']):bestby[grp2]=z
      if z['exactness'] in ('norm_cell','N0_norm'):
       if grp not in best_norm or eta>float(best_norm[grp]['eta_m']):best_norm[grp]=z
       if fy==355 and L in (1800,3000,6000) and xi in (20,40,60,80) and br in ('R0','RR','N0'):
        pareto_points[(L,xi)].append((float(z['g_total']),float(z['Nu_kN']),z['case_id'],br))
      if fy==355 and L==1800 and xi in (20,40,80) and br in ('FF','FR','RF','RR') and len(stif_rows)<5000:
       stif_rows.append(z)

print('UNION',nrows,counts,'GOOD',good)

def dump(path, headers, source):
 with open(path,'w',encoding='utf-8-sig',newline='') as fo:
  w=csv.DictWriter(fo,fieldnames=headers);w.writeheader()
  for k,z in sorted(source.items()):w.writerow({h:z.get(h,'') for h in headers})
headers=['case_id','phase','fy','L','xi_s','branch','nl','mu_l','r_l','nt','mu_t','r_t','ts','tl','hl','tt','ht','gamma_l','gamma_l_star','gamma_l_ratio','Al_single','Al_min','area_margin','gamma_t','gamma_t_star','gamma_t_ratio','k','rho','area_m_eff','area_l_eff','area_eff','Nu_kN','g_m','g_l','g_t','g_d','g_total','eta_m','eta_lower_m','eta_upper_m','formula','exactness','calc_status']
dump(R/'08_四类及基准_分类最优样本.csv',headers,best)
dump(R/'09_四类及基准_子板宽厚比包络.csv',headers,bestby)
dump(R/'10_直接规范板格_分类最优.csv',headers,best_norm)
with open(R/'11_可行域统计.json','w',encoding='utf-8') as f:json.dump({'raw_unique':nrows,'counts':counts,'feasible':good,'exact_norm_count':sum(1 for _ in best_norm)},f,indent=2,ensure_ascii=False)
for (fy,L,br),z in sorted(best.items()):
 if fy==355:print('BEST',int(fy),L,br,'eta',round(float(z['eta_m']),2),'Nu',round(float(z['Nu_kN']),1),'g',round(float(z['g_total']),2),'xi',z['xi_s'],'nl',z['nl'],'nt',z['nt'],'mu',z['mu_l'],'rl',z['r_l'],'mt',z['mu_t'],'rt',z['r_t'],'source',z['exactness'])

# Create nondominated design table by fixed nominal xi,L and full nonzero independent valid norm cases
fronts=[]
for (L,xi),v in pareto_points.items():
 s=sorted(v,key=lambda x:x[0]);mx=-1.0
 for gt,N,cid,br in s:
  if N>mx+1e-7:
   fronts.append(dict(L=L,xi=xi,g_kN_m=gt,Nu_kN=N,eta_m=N/gt,case_id=cid,branch=br));mx=N
with open(R/'12_可复核分支_承载力自重非支配边界.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['L','xi','g_kN_m','Nu_kN','eta_m','case_id','branch']);w.writeheader();w.writerows(fronts)
# plots
plt.rcParams['font.sans-serif']=['Noto Sans CJK SC','DejaVu Sans'];plt.rcParams['axes.unicode_minus']=False
brs=['N0','R0','RR','F0','FF','FR','RF']
for L in (1800,3000,6000):
 fig,ax=plt.subplots(figsize=(9.5,5.6))
 for br in brs:
  pts=sorted((xi,float(z['eta_m'])) for (fy,l,xi,b),z in bestby.items() if fy==355 and l==L and b==br)
  if not pts:continue
  lbl=br+(' (conditional)' if br in ('F0','FF','FR') else ' (RF lower)' if br=='RF' else '')
  ax.plot(*zip(*pts),label=lbl,linewidth=1.4,marker='.',markersize=3)
 ax.set(xlabel='Subpanel net width/thickness  ξs',ylabel='Best sampled ηs (m)',title=f'Q355, B0=H0=6000 mm, L={L} mm · branch-wise sampled envelope')
 ax.grid(True,alpha=.25);ax.legend(ncol=2,fontsize=8);fig.tight_layout();fig.savefig(R/f'图1_七类分支宽厚比包络_L{L}.png',dpi=180);plt.close(fig)
# structural upper theoretical
fig,ax=plt.subplots(figsize=(9.3,5.6))
for br in ('N0','R0','RR'):
 pts=sorted((xi,float(z['eta_m'])) for (fy,l,xi,b),z in bestby.items() if fy==355 and l==3000 and b==br)
 ax.plot(*zip(*pts),label=br,marker='o',markersize=3)
ax.axhline(355000/78.5,label='Q355 material ceiling',linestyle='--')
ax.set(xlabel='Net subpanel width/thickness ξs',ylabel='ηs (m)',title='Direct code-based plate-cell branches · Q355, L=3000 mm');ax.grid(True,alpha=.25);ax.legend();fig.tight_layout();fig.savefig(R/'图2_规范直接板格与材料上界.png',dpi=180);plt.close(fig)
# select Pareto for L=3000 xi=40
fig,ax=plt.subplots(figsize=(9.5,5.6))
selection=pareto_points[(3000,40)]
for br in ('N0','R0','RR'):
 pts=[(g,n) for g,n,c,b in selection if b==br]
 if pts: ax.scatter([x[0] for x in pts],[x[1] for x in pts],label=br,s=10,alpha=.35)
fpt=[(v['g_kN_m'],v['Nu_kN']) for v in fronts if v['L']==3000 and v['xi']==40]
if fpt:ax.plot(*zip(*fpt),label='non-dominated candidate frontier',linewidth=1.8)
ax.set(xlabel='Full box self-weight (kN/m)',ylabel='Nominal sectional compressive resistance (kN)',title='N–g trade-off · Q355, L=3000, ξs=40');ax.legend();ax.grid(True,alpha=.25);fig.tight_layout();fig.savefig(R/'图3_承载力自重与非支配边界.png',dpi=180);plt.close(fig)
# constraints ratios sample (positive, around stiff threshold only)
fig,ax=plt.subplots(figsize=(9,5.4))
for br in ('FF','FR','RF','RR'):
 p=[z for z in stif_rows if z['branch']==br and z['gamma_t_ratio'] and math.isfinite(float(z['gamma_t_ratio'])) and float(z['gamma_t_ratio'])<3]
 if p:ax.scatter([float(z['gamma_t_ratio']) for z in p],[float(z['eta_m']) for z in p],label=br,s=7,alpha=.35)
ax.axvline(1,linestyle='--',label='γt/γt*=1');ax.set(xlabel='Transverse stiffness ratio γt/γt*',ylabel='ηs (m)',title='Different full-section configurations · Q355, L=1800 mm');ax.legend();ax.grid(True,alpha=.25);fig.tight_layout();fig.savefig(R/'图4_横肋刚度临界与效率散点.png',dpi=180);plt.close(fig)
# number of feasible branches
fig,ax=plt.subplots(figsize=(9.5,5.2));cls=['FF','FR','RF','RR','F0','R0','N0'];ax.bar(cls,[good[b] for b in cls]);ax.set(xlabel='Branch',ylabel='Number of geometrically screened records',title='Full crossed parameter classification (coarse and two dense groups)');ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig(R/'图5_七类构造约束通过数.png',dpi=180);plt.close(fig)
# Zip dataset for user, 7 files relevant, keep CSV separate links too
with zipfile.ZipFile('/mnt/data/V46_钢箱第2章完整交叉计算包.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as zf:
 for name in ('07_去重统一原始母表.csv','08_四类及基准_分类最优样本.csv','09_四类及基准_子板宽厚比包络.csv','10_直接规范板格_分类最优.csv','11_可行域统计.json','12_可复核分支_承载力自重非支配边界.csv','图1_七类分支宽厚比包络_L1800.png','图1_七类分支宽厚比包络_L3000.png','图1_七类分支宽厚比包络_L6000.png','图2_规范直接板格与材料上界.png','图3_承载力自重与非支配边界.png','图4_横肋刚度临界与效率散点.png','图5_七类构造约束通过数.png'):
  zf.write(R/name,arcname=name)
 zf.write('/mnt/data/v46_run.py','统一计算程序_v46_run.py')
 zf.write('/mnt/data/v46_dense.py','两组加密_v46_dense.py')
 zf.write('/mnt/data/v46_process.py','母表合并和绘图_v46_process.py')
print('DONE_FILES',[(p.name,round(p.stat().st_size/1e6,1)) for p in sorted(R.iterdir()) if p.name.startswith('07_') or p.name.startswith('08_')]);print('FRONTS',len(fronts))

from pathlib import Path
import sys,csv,json,math,time,collections,statistics,zipfile,gzip,shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from artifact_tool import Workbook,SpreadsheetFile
ROOT=Path('/mnt/data/chapter2_full_domain'); F=ROOT/'figures';F.mkdir(exist_ok=True)
GRADES=['Q420','Q355','Q235'];BTS=[50,100,150,200,250];TS=[16,20,24,28,32,36,40]
COLORS={'Q420':'#265C92','Q355':'#168675','Q235':'#B04C45'}
with open(ROOT/'peak_15.csv',encoding='utf-8-sig') as f:pk=list(csv.DictReader(f))
with open(ROOT/'envelope_225_slots.csv',encoding='utf-8-sig') as f:ev=list(csv.DictReader(f))
with open(ROOT/'best_each_grade_bt_thickness.csv',encoding='utf-8-sig') as f:th=list(csv.DictReader(f))
with open(ROOT/'all_105_group_integer_scan_statistics.csv',encoding='utf-8-sig') as f:stats=list(csv.DictReader(f))
with open(ROOT/'best_7thickness_each_rib.csv',encoding='utf-8-sig') as f:each=list(csv.DictReader(f))
# Build arrays from every actually evaluated, feasible integer configuration (no sampling of scatter).
points=collections.defaultdict(lambda:[[],[]]);ct=collections.Counter();start=time.time()
for g in GRADES:
 with open(ROOT/f'full_outer_{g}_FINAL.csv',encoding='utf-8-sig',newline='') as fi:
  for r in csv.DictReader(fi):
   bt=int(r['B/t']);points[(bt,g)][0].append(int(r['n_l']));points[(bt,g)][1].append(float(r['eta/m']));ct[(bt,g)]+=1
with open(ROOT/'zero_rib_105_reference.csv',encoding='utf-8-sig',newline='') as f:
 for r in csv.DictReader(f):
  bt=int(r['B/t']);g=r['grade'];points[(bt,g)][0].append(0);points[(bt,g)][1].append(float(r['eta/m']));ct[(bt,g)]+=1
print('Loaded every full-domain feasible point in',round(time.time()-start,1),'s:',sum(ct.values()),flush=True)
plt.rcParams.update({'font.family':'Noto Sans CJK JP','axes.unicode_minus':False,'font.size':10.8,'svg.fonttype':'none'})
peaks={(r['grade'],int(r['B/t'])):r for r in pk}
ens={(r['grade'],int(r['B/t']),int(r['n_l'])):r for r in ev if r['status']=='feasible found'}
for bt in BTS:
 fig,ax=plt.subplots(figsize=(10.5,6.2),dpi=110)
 for gr in GRADES:
  xx=np.asarray(points[(bt,gr)][0],dtype=np.float32)
  yy=np.asarray(points[(bt,gr)][1],dtype=np.float32)
  # Plot EVERY point at its true geometry/response, without jitter or downsampling.
  ax.scatter(xx,yy,c=COLORS[gr],s=.8,alpha=.065,rasterized=True,zorder=1,linewidths=0)
  env=[ens[(gr,bt,n)] for n in range(bt//10) if (gr,bt,n) in ens]
  env.sort(key=lambda z:int(z['n_l']))
  ex=[int(z['n_l']) for z in env];ey=[float(z['eta/m']) for z in env]
  ax.plot(ex,ey,color=COLORS[gr],lw=2.1,marker='o',markersize=3.0,zorder=4,label=gr)
  k=peaks[(gr,bt)];ax.scatter([int(k['n_l'])],[float(k['eta/m'])],marker='o',s=105,edgecolor=COLORS[gr],facecolor='white',lw=1.7,zorder=6)
  missing=[n for n in range(bt//10) if (gr,bt,n) not in ens]
  if missing:
   ax.scatter(missing,[.032]*len(missing),marker='x',s=31,c=COLORS[gr],linewidths=1.4,transform=ax.get_xaxis_transform(),clip_on=False,zorder=7)
 ax.set_xlim(-.5,bt/10-.5)
 ax.set_ylim(0,5500)
 ax.set_xticks(np.arange(0,bt//10,1 if bt<=100 else (2 if bt<=200 else 3)))
 sec=ax.secondary_xaxis('top',functions=(lambda n:n/bt,lambda chi:chi*bt))
 xt=np.arange(0,bt//10,1 if bt<=100 else (2 if bt<=200 else 3));sec.set_xticks(xt/bt);sec.set_xticklabels([f'{v/bt:.3f}' for v in xt]);sec.set_xlabel('纵向加劲肋密度 $\chi_l=n_l/(B/t)$')
 ax.set_xlabel('单块壁板纵向加劲肋根数 $n_l$')
 ax.set_ylabel('轴压比承载力 $\eta=N_u/g$ / m')
 ax.grid(which='major',axis='y',alpha=.2)
 ax.spines['top'].set_visible(False);ax.spines['right'].set_visible(False)
 ax.set_title(f'$B/t={bt}$：最终约束设计域的全部可行构造散点与离散包络',fontsize=13,pad=16)
 ax.legend(loc='upper right',frameon=False,ncol=3)
 n=sum(ct[(bt,g)] for g in GRADES)
 ax.text(.02,.034,f'散点数 {n:,}（全部整数构造，无抽样）；空心圆：峰值；×：未找到可行构造',transform=ax.transAxes,fontsize=9,
         bbox=dict(facecolor='white',edgecolor='none',alpha=.87,pad=2.5))
 fig.subplots_adjust(left=.085,right=.984,top=.79,bottom=.12)
 for typ in ['png','svg']:
  fig.savefig(F/f'bt_{bt}_all_feasible_scatter_envelope.{typ}',dpi=260,bbox_inches='tight')
 plt.close(fig)
 print('fig',bt,n,flush=True)

# Peak comparison results: fully re-enumerated current constraint.
fig,ax=plt.subplots(figsize=(8.8,5.0),dpi=120)
for gr in GRADES:
 vals=[peaks[(gr,bt)] for bt in BTS]
 ax.plot(BTS,[float(r['eta/m']) for r in vals],'-o',lw=2.2,ms=6,color=COLORS[gr],label=gr)
 for bt,r in zip(BTS,vals):
  ax.annotate('n='+r['n_l'],(bt,float(r['eta/m'])),xytext=(0,8),textcoords='offset points',fontsize=8.5,ha='center',color=COLORS[gr])
ax.set(xlabel='整体壁板宽厚比 $B/t$',ylabel='已搜索构造的最高比承载力 $\eta_{max}$ / m')
ax.set_xticks(BTS);ax.set_ylim(2000,5400);ax.legend(frameon=False,ncol=3);ax.grid(axis='y',alpha=.2)
fig.tight_layout();fig.savefig(F/'peak_vs_slenderness.png',dpi=240);fig.savefig(F/'peak_vs_slenderness.svg');plt.close(fig)

# Fixed thickness slice derived AFTER the envelope, not independent source.
fig,axes=plt.subplots(1,2,figsize=(12.4,5.15),sharey=True,dpi=120)
for i,t in enumerate([20,40]):
 ax=axes[i]
 for gr in GRADES:
  vec=[]
  for bt in BTS:
   zz=[r for r in th if r['grade']==gr and int(r['B/t'])==bt and int(r['t/mm'])==t]
   q=max(zz,key=lambda r:float(r['eta/m']))
   vec.append(float(q['eta/m']))
  ax.plot([t*bt/1000 for bt in BTS],vec,'-o',color=COLORS[gr],lw=2,ms=5.5,label=gr)
 ax.set_title(f'母板厚度 $t={t}$ mm',pad=12)
 ax.set_xlabel('箱宽 $B$ / m');ax.grid(axis='y',alpha=.21)
 ax.set_xticks([t*bt/1000 for bt in BTS]);
 ax.spines[['top','right']].set_visible(False)
 top=ax.secondary_xaxis('top',functions=(lambda b:b*1000/t,lambda bt:bt*t/1000))
 top.set_xticks(BTS);top.set_xlabel('$B/t$')
axes[0].set_ylabel('固定厚度下的最高比承载力 / m');axes[0].set_ylim(2000,5400)
axes[1].legend(frameon=False,ncol=3,loc='upper right')
fig.subplots_adjust(left=.08,right=.975,top=.77,bottom=.16,wspace=.1)
fig.savefig(F/'fixed_thickness_box_width_after_envelopes.png',dpi=245,bbox_inches='tight');fig.savefig(F/'fixed_thickness_box_width_after_envelopes.svg',bbox_inches='tight');plt.close(fig)

# Counts plot ensures scatter completeness can be audited and inspected.
fig,axes=plt.subplots(5,1,figsize=(11.5,12),sharex=False,dpi=120)
for ax,bt in zip(axes,BTS):
 for gr in GRADES:
  npts=[sum(int(r['integer_combos_feasible']) for r in stats if r['grade']==gr and int(r['Bt'])==bt and int(r['n_l'])==nl)
     for nl in range(1,bt//10)]
  ax.plot(range(1,bt//10),npts,'-',lw=1.5,label=gr,color=COLORS[gr])
 ax.set_title(f'$B/t={bt}$，逐纵肋数可行整数构造数量',fontsize=10)
 ax.set_xlabel('$n_l$');ax.set_ylabel('构造数');ax.grid(axis='y',alpha=.18)
axes[0].legend(frameon=False,ncol=3,loc='upper left');fig.tight_layout();fig.savefig(F/'feasible_design_counts.png',dpi=220);plt.close(fig)

# Workbook summary only; all >1 million records are separately preserved in compressed CSV.
w=Workbook.create()
specs=[
 ('模型与全域统计',['项目','数值','说明'],[
  ['原计算模型','JTG D64—2015 局部稳定+原截面计重','未改变力学公式'],
  ['横隔板高度范围','0.10B～0.30B','环形横隔板'],
  ['横隔板腹板宽厚比','hD/tD ≤ 30√(345/fy)','按用户指定的T肋腹板限值'],
  ['横隔板厚度','0.4t～t，2 mm 增量','以满足刚度的最轻配置确定'],
  ['钢级','Q420、Q355、Q235','E=206000 MPa，ν=0.30'],
  ['母板厚度 / mm',','.join(map(str,TS)),'七档'],
  ['整体宽厚比',','.join(map(str,BTS)),'五组'],
  ['纵肋数量','n_l=0…B/t/10−1','p/t≥10；0肋采用既有基准'],
  ['整数构造枚举总量（不含0肋）',2300604,'纵肋厚度/根数、横隔间距、横肋根数/厚度'],
  ['可行整数构造总量（不含0肋）',1153248,'连续高度搜索得到可行值'],
  ['无纵肋基准',105,'采用既有无纵肋模型及横隔板计重更新'],
  ['最终保存可行记录（包含0肋）',1153353,'每个可行整数构造留存最高效率搜索点'],
  ['连续高度首轮步长','h_l/t_l:0.125；h_t/h_l:0.025','进一步三级局部细化'],
  ['峰值解释','已搜索设计域内较高值','非连续变量数学全局最优性证明'],
 ]),
 ('15组最高效率',['钢级','B/t','η峰值/m','n_l','t/mm','t_l/mm','h_l/t_l','L_D/B','n_t','t_t/mm','h_D/B','t_D/mm','rho'],
  [[r['grade'],int(r['B/t']),float(r['eta/m']),int(r['n_l']),int(r['t/mm']),float(r['t_l/mm']) if r['t_l/mm'] else None,float(r['h_l/t_l']) if r['h_l/t_l'] else None,float(r['L_D/B']),int(r['n_t']) if r['n_t'] else 0,float(r['t_t/mm']) if r['t_t/mm'] else 0,float(r['hd_over_B']),float(r['td_mm'])] + [float(r['rho']) if r['rho'] else None] for r in pk]),
 ('225个密度位置',['钢级','B/t','n_l','χ_l','是否有可行方案','η/m','t/mm','h_l/t_l','rho','N_u/kN','g/kN/m','h_D/B','t_D/mm'],
  [[r['grade'],int(r['B/t']),int(r['n_l']),float(r['chi_l']),r['status']=='feasible found',float(r['eta/m']) if r.get('eta/m') else None,int(r['t/mm']) if r.get('t/mm') else None,float(r['h_l/t_l']) if r.get('h_l/t_l') else None,float(r['rho']) if r.get('rho') else None,float(r['N_u/kN']) if r.get('N_u/kN') else None,float(r['g/(kN/m)']) if r.get('g/(kN/m)') else None,float(r['hd_over_B']) if r.get('hd_over_B') else None,float(r['td_mm']) if r.get('td_mm') else None] for r in ev]),
 ('逐厚度较高效率',['钢级','B/t','t/mm','n_l','η/m','ρ','t_l/mm','h_l/t_l','L_D/B','n_t','t_t/mm','h_D/B','t_D/mm'],
  [[r['grade'],int(r['B/t']),int(r['t/mm']),int(r['n_l']),float(r['eta/m']),float(r['rho']) if r.get('rho') else None,float(r['t_l/mm']) if r.get('t_l/mm') else None,float(r['h_l/t_l']) if r.get('h_l/t_l') else None,float(r['L_D/B']),int(r['n_t']) if r.get('n_t') else 0,float(r['t_t/mm']) if r.get('t_t/mm') else 0,float(r['hd_over_B']),float(r['td_mm'])] for r in each]),
 ('逐整数位置枚举统计',['钢级','B/t','t/mm','n_l','整数方案数','可行数','几何组合数','可行高度状态数'],
  [[r['grade'],int(r['Bt']),int(r['t_mm']),int(r['n_l']),int(r['integer_combos_tested']),int(r['integer_combos_feasible']),int(r['geometry_sets']),int(r['ring_feasible_height_sets'])] for r in stats])
]
for name,headers,rows in specs:
 s=w.worksheets.add(name);ncols=len(headers);matrix=[headers]+rows
 s.get_range_by_indexes(0,0,len(matrix),ncols).values=matrix
 s.get_range_by_indexes(0,0,1,ncols).format={'fill':'#213F62','font':{'bold':True,'color':'#FFFFFF'},'row_height':25}
 s.freeze_panes.freeze_rows(1)
 for j in range(ncols):
  col=s.get_range_by_indexes(0,j,min(len(matrix),100),1)
  col.format.column_width=16 if j<4 else 18
 s.get_range_by_indexes(1,0,len(rows),ncols).format.row_height=19
 if name=='模型与全域统计':
  s.get_range('A:A').format.column_width=31
  s.get_range('C:C').format.column_width=52
 if name=='15组最高效率':s.get_range('C2:C16').set_number_format('0.00')
 if name=='225个密度位置':s.get_range('F2:F226').set_number_format('0.00')
print('Workbook sheets',len(specs),flush=True)
SpreadsheetFile.export_xlsx(w).save(str(ROOT/'full_domain_summary.xlsx'))
print('Workbook saved',flush=True)

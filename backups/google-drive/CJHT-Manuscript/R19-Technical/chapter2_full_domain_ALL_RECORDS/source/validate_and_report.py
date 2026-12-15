from pathlib import Path
import sys,csv,json,math,random,collections
sys.path.insert(0,'/mnt/data')
import diaph_Tweb_solver as model
ROOT=Path('/mnt/data/chapter2_full_domain')
GRADES=['Q420','Q355','Q235'];BTS=[50,100,150,200,250]
summary=json.loads((ROOT/'summary.json').read_text())
errors=collections.Counter();count=collections.Counter();selected=[]
for gr in GRADES:
 fn=ROOT/f'full_outer_{gr}_FINAL.csv'
 with open(fn,encoding='utf-8-sig') as f:
  rd=csv.DictReader(f)
  for j,r in enumerate(rd):
   count[gr]+=1
   try:
    fy=model.STEEL[gr];bt=int(r['B/t']);t=int(r['t/mm']);nl=int(r['n_l']);tl=int(r['t_l/mm']);
    rr=float(r['h_l/t_l']);rf=float(r['h_t/h_l']);nt=int(r['n_t']);tt=int(r['t_t/mm'])
    hd=float(r['hd_mm']);td=float(r['td_mm']);rho=float(r['rho']);eta=float(r['eta/m'])
    if not (1<=nl<bt/10 and bt in BTS and t in model.TS and 5-1e-8<=rr<=10+1e-8 and 1-1e-8<=rf<=1.2+1e-8):errors['geometry_bound']+=1
    if not(.1-1e-9 <= hd/(bt*t) <=.3+1e-9 and .4*t-1e-9<=td<=t+1e-9 and hd/td <=30*math.sqrt(345/fy)+1e-7):errors['ring_bound']+=1
    if not(0-1e-9<=rho<=1+1e-9 and eta>0):errors['response_bound']+=1
    if float(r['ring_stiffness_ratio'])<1-1e-8:errors['ring_stiffness']+=1
    if random.Random(j+hash(gr)%499).random()<.00002 and len(selected)<80:
     selected.append((gr,bt,t,nl,tl,float(r['L_D/B']),rr,rf,nt,tt,eta))
   except Exception as e: errors['parse']+=1
random.seed(2201)
for gr in GRADES:
 fn=ROOT/f'full_outer_{gr}_FINAL.csv'
 with open(fn,encoding='utf-8-sig') as f:
  rows=list(csv.DictReader(f)); selected.extend([(gr,int(r['B/t']),int(r['t/mm']),int(r['n_l']),int(r['t_l/mm']),float(r['L_D/B']),float(r['h_l/t_l']),float(r['h_t/h_l']),int(r['n_t']),int(r['t_t/mm']),float(r['eta/m'])) for r in random.sample(rows,20)])
errs=[]
for gr,bt,t,nl,tl,alpha,rr,rf,nt,tt,eta in selected:
 x=model.evaluate((gr,bt,t,nl,tl,alpha,rr,rf,nt,tt))
 errs.append(abs(x-eta) if x is not None else float('inf'))
assert not errors,dict(errors)
assert sum(count.values())==1153248,(count,sum(count.values()))
assert len(selected)>=60,len(selected)
assert max(errs)<1e-5,max(errs)
print('QA fine: rows',dict(count),'random Python cross-check',len(selected),'max abs Δ',max(errs))

with open(ROOT/'peak_15.csv',encoding='utf-8-sig') as f: pk=list(csv.DictReader(f))
with open(ROOT/'envelope_225_slots.csv',encoding='utf-8-sig') as f: ev=list(csv.DictReader(f))
per_bt=collections.Counter()
for r in ev:per_bt[int(r['B/t'])]+=r['status']=='feasible found'
print('max slots',per_bt)
oldp={}
with open('/mnt/data/第二章_横隔板T肋腹板限值_五组包络与完整计算/15组_峰值对照.csv',encoding='utf-8-sig') as f:
 for r in csv.DictReader(f):oldp[(r['钢级'],int(r['B/t']))]=float(r['本次峰值η/m'])
report=['# 第二章：横隔板T肋腹板尺寸约束下的全域整数构造复算',
  '', '## 1. 计算域与执行范围',
  '沿用原JTG局部稳定、刚柔性判定、有效截面、轴压承载与三类构造计重关系。保持三种钢级（Q420、Q355、Q235）、七档母板厚度（16、20、24、28、32、36、40 mm）与五组整体宽厚比（50、100、150、200、250）。',
  '对n_l≥1逐一枚举整数纵肋数、纵肋厚度t_l（2 mm规格）、横隔板间距比L_D/B（0.5、0.75、2、3、4）、横肋数n_t及横肋厚度t_t（2 mm规格）。纵肋净板宽p=B/(n_l+1)，p/t≥10。',
  '每个整数构造在连续变量5≤h_l/t_l≤10、1≤h_t/h_l≤1.2内做0.125、0.025的首轮规则搜索，随后对每个找到的整数构造最大值进行三级局部加密（步长分别为0.025/0.005、0.005/0.001和0.001/0.0002），并与过去已保存且在当前约束下仍可行的设计直接比较，保留已知较高值。',
  '横隔板满足0.10B≤h_D≤0.30B、0.4t≤t_D≤t、h_D/t_D≤30√(345/f_y)，按既有等效线支承刚度模型选择同一设计中最轻的可行环形横隔板。',
  '无纵肋n_l=0延用105个已有基准的受力结果，仅重新落实相应横隔板刚度和自重；该类设计没有独立的纵肋高度变量，不与有纵肋设计混算。',
  '', '## 2. 全域整数构造与可行设计数量',
  '| 项目 | 数量 |', '|---|---:|',
  f"| 枚举有纵肋整数构造 | {summary['integer_combinations_tested_excluding_n0']:,} |",
  f"| 找到可行高度组合的有纵肋构造 | {summary['grid_feasible_integer_combinations_excluding_n0']:,} |",
  f"| 既有无纵肋基准 | {summary['n0_baselines']:,} |",
  f"| 最终逐构造留存记录 | {summary['total_saved_feasible_outer_including_n0']:,} |",
  f"| 225个允许的纵肋密度位置中有可行记录 | {summary['envelope_feasible_positions']} |",
  '', '| B/t | 全部可行构造记录（含0肋） |', '|---:|---:|']
for bt in BTS:
 report.append(f"| {bt} | {sum(int(summary['by_grade_bt'][str((gr,bt))]) for gr in GRADES):,} |")
report.extend(['','## 3. 当前设计域下的最高比承载力',
 '| B/t | Q420 η/m（n_l） | Q355 η/m（n_l） | Q235 η/m（n_l） |','|---:|---:|---:|---:|'])
for bt in BTS:
 row=[]
 for gr in GRADES:
  r=next(x for x in pk if x['grade']==gr and int(x['B/t'])==bt)
  row.append(f"{float(r['eta/m']):.2f}（{int(r['n_l'])}）")
 report.append(f"| {bt} | "+' | '.join(row)+' |')
report.extend(['','## 4. 与前轮已保存优选值的差别',
 '| 钢级 | B/t | 前次η/m | 本次η/m | 变化/% |','|---|---:|---:|---:|---:|'])
for r in pk:
 gr=r['grade'];bt=int(r['B/t']);v=float(r['eta/m']);o=oldp[(gr,bt)]
 report.append(f'| {gr} | {bt} | {o:.2f} | {v:.2f} | {(v/o-1)*100:+.2f} |')
report.extend(['','## 5. 数据和图件解释',
 '五张包络图中的彩色散点来自每一个可行整数构造对应的最高效率高度搜索点。所有散点按真实n_l与η坐标绘制；相同坐标的点自然重合，但全部记录逐行保留在完整CSV中。没有抽样或人为添加模拟点。',
 '折线为给定钢级、B/t及n_l下全部已搜索整数构造的最高效率，且包含7档厚度与曾经已保存、目前仍可行的构造。空心圆为15组钢级—整体宽厚比最高点；×表示给定n_l下未找到满足所有约束的可行构造。',
 '“所有整数构造”不等同于“连续高度变量的数学全局最优”：h_l/t_l和h_t/h_l为连续变量，无法枚举无限多个取值。当前通过公开的规则网格和三级局部加密搜索，并保存全部离散构造与其最高搜索结果。',
 '完整CSV分别按钢级提供，电子表格仅保存完整包络、225个位置、逐厚度最优、每组枚举数量和模型工况；对于百万级原始结果，Excel不适合作为唯一容器。',
 '', '## 6. 过程一致性',
 f'从最终记录中随机选取{len(selected)}个有纵肋构造，与原Python evaluate公式逐点比较，比承载力最大绝对差为 {max(errs):.3g} m。所有保存的有纵肋记录均满足几何、横隔板腹板尺寸与等效支承刚度的判定条件。',
 '', '## 7. 图表与论文顺序建议',
 '结果部分先展示五组全域散点与离散包络，再汇总15组效率峰值与最优纵肋数量，由此提取固定t=20、40 mm条件下实际箱宽的变化曲线。最后结合ρ、纵横肋和横隔板自重组成讨论峰值后的效率下降与可行域收缩。'])
(ROOT/'full_scan_technical_report.md').write_text('\n'.join(report)+'\n',encoding='utf8')
(ROOT/'validation_summary.json').write_text(json.dumps({'grades':dict(count),'sampled_python_recalc':len(selected),'max_abs_eta_difference_m':max(errs),'errors':dict(errors)},ensure_ascii=False,indent=2),encoding='utf8')
print('Report written')

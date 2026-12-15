#!/usr/bin/env python3
"""Full integer-domain scan postprocessing; reuse original physics and saved candidates."""
from pathlib import Path
import sys,csv,json,math,collections,time
sys.path.insert(0,'/mnt/data')
import diaph_Tweb_solver as model
ROOT=Path('/mnt/data/chapter2_full_domain')
STEEL=model.STEEL;GRADES=list(STEEL);BTS=model.BTS;TS=model.TS
CSVS=csv.field_size_limit(10**7)

# Existing candidate designs are used only as extra numerical search seeds.
# Preserve original confirmed physical model; recalculate each candidate with same functions.
seeds={};bad=collections.Counter()
for gr in GRADES:
    path=Path(f'/mnt/data/{gr}_Tweb_stage_results.json')
    for r in json.loads(path.read_text()):
        if int(r['n_l'])<=0:continue
        pars=(gr,int(r['B/t']),int(r['t/mm']),int(r['n_l']),int(r['t_l/mm']),float(r['L_D/B']),float(r['h_l/t_l']),float(r['h_t/h_l']),int(r['n_t']),int(r['t_t/mm']))
        ans=model.evaluate(pars,True)
        if ans is None:
            bad['old_seed_not_feasible']+=1;continue
        key=pars[:6]+pars[8:]
        if key not in seeds or ans['eta/m']>seeds[key]['eta/m']:
            seeds[key]=ans
# For old expanded candidates that stored full member geometry, incorporate if current constraints allow.
old=Path('/mnt/data/第二章_横隔板高度扩展_正式结果/扩展域_七厚度_完整记录.json')
for r in json.loads(old.read_text()):
    if int(r['n_l'])<=0 or not r.get('h_l/t_l') or not r.get('t_l/mm'):continue
    gr=r['grade'];bt=int(r['B/t']);t=int(r['t/mm']);nl=int(r['n_l']);tl=int(r['t_l/mm']);
    try:
        pars=(gr,bt,t,nl,tl,float(r['L_D/B']),float(r['h_l/t_l']),float(r['h_t/h_l']) if r.get('h_t/h_l') else 1.0,int(r['n_t']),int(r['t_t/mm']))
        ans=model.evaluate(pars,True)
        if ans is None:continue
        key=pars[:6]+pars[8:]
        if key not in seeds or ans['eta/m']>seeds[key]['eta/m']:seeds[key]=ans
    except (KeyError,ValueError,TypeError,ZeroDivisionError):bad['old_seed_incomplete']+=1
print('seed counts',len(seeds),'skipped',dict(bad),flush=True)

# Convert verified Python seed dictionaries to a full CSV row with same schema as C++ output.
fields=None
for gr in GRADES:
    with open(ROOT/f'full_outer_{gr}_ultrafine.csv') as f:
        fields=next(csv.reader(f));break
allfields=fields+['source']

def seed_as_row(x):
    gr=x['grade']; bt=int(x['B/t']);t=int(x['t/mm']);B=bt*t;nl=int(x['n_l']);
    return {
    'grade':gr,'fy_MPa':x['fy_MPa'],'B/t':bt,'t/mm':t,'B/mm':B,'n_l':nl,'chi_l':nl/bt,'p/t':x['p/t'],
    't_l/mm':x['t_l/mm'],'h_l/mm':x['h_l/mm'],'h_l/t_l':x['h_l/t_l'],'L_D/B':x['L_D/B'],
    'n_t':x['n_t'],'t_t/mm':x['t_t/mm'],'h_t/mm':x['h_t/mm'],'h_t/h_l':x['h_t/h_l'],
    'k_JTG':x['k_JTG'],'lambda_JTG':x['lambda_JTG'],'rho':x['rho'],'N_u/kN':x['N_u/kN'],
    'g0/(kN/m)':x['g0/(kN/m)'],'gT/(kN/m)':x['gT/(kN/m)'],'gD_kNm':x['gD_kNm'],
    'g/(kN/m)':x['g/(kN/m)'],'eta/m':x['eta/m'],'hd_mm':x['hd_mm'],'td_mm':x['td_mm'],
    'hd_over_B':x['hd_over_B'],'hD_over_tD':x['hD_over_tD'],
    'ring_I_required_mm4':x['ring_I_required_mm4'],'ring_I_actual_mm4':x['ring_I_actual_mm4'],
    'ring_stiffness_ratio':x['ring_stiffness_ratio'],'gamma_l':x['gamma_l'],
    'gamma_l_required':x['gamma_l_required'],'gamma_t':x['gamma_t'],
    'gamma_t_required':x['gamma_t_required'],'longitudinal_rigid':x['longitudinal_rigid'],
    'transverse_rigid':x['transverse_rigid'],'rr_step':.125,'rf_step':.025,'source':'archived feasible candidate at exact continuous ratios'
    }

# Statistics and evolving maxima dictionaries
best_slot={};best_thickness={};best_integer_by_grade={};grade_groups=collections.Counter();grade_by_bt=collections.Counter();replaced=collections.Counter();appended=collections.Counter();grade_counts=collections.Counter()

def consume(row):
    gr=row['grade']; bt=int(row['B/t']);t=int(row['t/mm']);nl=int(row['n_l']);v=float(row['eta/m']);
    for dic,k in [(best_slot,(gr,bt,nl)),(best_thickness,(gr,bt,t,nl)),(best_integer_by_grade,(gr,bt,t))]:
       if k not in dic or v>float(dic[k]['eta/m']):dic[k]=dict(row)
    grade_counts[gr]+=1;grade_by_bt[(gr,bt)]+=1

for gr in GRADES:
    start=time.time()
    source=ROOT/f'full_outer_{gr}_ultrafine.csv';target=ROOT/f'full_outer_{gr}_FINAL.csv'
    keys_seen=set();count=0
    with open(source,encoding='utf8',newline='') as inp,open(target,'w',encoding='utf-8-sig',newline='') as dest:
        reader=csv.DictReader(inp);writer=csv.DictWriter(dest,fieldnames=allfields)
        writer.writeheader()
        for row in reader:
            k=(gr,int(row['B/t']),int(row['t/mm']),int(row['n_l']),int(row['t_l/mm']),float(row['L_D/B']),int(row['n_t']),int(row['t_t/mm']))
            keys_seen.add(k)
            old=seeds.get(k)
            if old is not None and old['eta/m']>float(row['eta/m'])+1e-9:
                row=seed_as_row(old);replaced[gr]+=1
            else:
                row['source']='integer full enumeration + dense height scan + local refinement'
            writer.writerow(row);consume(row);count+=1
        # Isolated seeds in narrow feasible continuous bands not found in sampled grid
        for k,old in seeds.items():
            if k[0]!=gr or k in keys_seen:continue
            row=seed_as_row(old);writer.writerow(row);consume(row);appended[gr]+=1
    print('processed',gr,count,'replaced',replaced[gr],'seed extra',appended[gr],'elapsed',round(time.time()-start,2),flush=True)

# n_l=0: carry over independent original baseline, with only diaphragm mass updated.
old0=json.loads(Path('/mnt/data/旧设计域_七厚度逐根数.json').read_text())
zero=[]
for r in old0:
 if int(r['n_l'])!=0:continue
 gr=r['钢级'];fy=STEEL[gr];bt=int(r['B/t']);t=int(r['t/mm']);B=bt*t
 alpha=float(r['L_D/B']);LD=B*alpha;tdold=int(r['t_D/mm']);hd_old=.1*B
 old_gD=model.GS*4*(B*hd_old-hd_old**2)*tdold/LD/1e6
 ring=model.diaphragm_min(t,B,LD,0,0.,0.,fy)
 if ring is None:continue
 Nu=float(r['N_u/kN']); g=float(r['g/(kN/m)'])-old_gD+ring['gD_kNm'];eta=Nu/g
 row={'grade':gr,'fy_MPa':fy,'B/t':bt,'t/mm':t,'B/mm':B,'n_l':0,'chi_l':0,
  'p/t':bt,'t_l/mm':None,'h_l/mm':None,'h_l/t_l':None,'L_D/B':alpha,
  'n_t':None,'t_t/mm':None,'h_t/mm':None,'h_t/h_l':None,'k_JTG':None,'lambda_JTG':None,
  'rho':None,'N_u/kN':Nu,'g0/(kN/m)':None,'gT/(kN/m)':None,'gD_kNm':ring['gD_kNm'],
  'g/(kN/m)':g,'eta/m':eta,'hd_mm':ring['hd_mm'],'td_mm':ring['td_mm'],
  'hd_over_B':ring['hd_over_B'],'hD_over_tD':ring['hd_mm']/ring['td_mm'],
  'ring_I_required_mm4':ring['ring_I_required_mm4'],'ring_I_actual_mm4':ring['ring_I_actual_mm4'],
  'ring_stiffness_ratio':ring['ring_stiffness_ratio'],'gamma_l':0.,'gamma_l_required':None,
  'gamma_t':None,'gamma_t_required':None,'longitudinal_rigid':0,'transverse_rigid':None,
  'rr_step':None,'rf_step':None,'source':'zero-longitudinal-stiffener baseline inherited; diaphragm mass recalculated'}
 zero.append(row);consume(row)
assert len(zero)==105,len(zero)
with open(ROOT/'zero_rib_105_reference.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=allfields);w.writeheader();w.writerows(zero)

# exhaustive outer index: record each enumerated integer option as present or absent via source stats;
# store full attainable configuration list for all feasible and a separate count for infeasible.
sl=[]
for gr in GRADES:
 with open(ROOT/f'scan_stats_{gr}.csv') as f:
  for r in csv.DictReader(f):sl.append(r)
with open(ROOT/'all_105_group_integer_scan_statistics.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=['grade','Bt','t_mm','n_l','integer_combos_tested','integer_combos_feasible','geometry_sets','ring_feasible_height_sets']);w.writeheader();w.writerows(sl)

# clear high-impact saved support tables
slots=[]
for bt in BTS:
 for gr in GRADES:
  for nl in range(bt//10):
   row=best_slot.get((gr,bt,nl))
   if row:
    r={'grade':gr,'B/t':bt,'n_l':nl,'chi_l':nl/bt,'status':'feasible found',**{f:row.get(f) for f in allfields}}
   else:r={'grade':gr,'B/t':bt,'n_l':nl,'chi_l':nl/bt,'status':'no feasible integer geometry in sampled heights'}
   slots.append(r)
for fname,rows in [('envelope_225_slots.csv',slots),('best_7thickness_each_rib.csv',list(best_thickness.values())),('best_each_grade_bt_thickness.csv',list(best_integer_by_grade.values()))]:
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with open(ROOT/fname,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
peaks=[]
for gr in GRADES:
 for bt in BTS:
  arr=[r for r in slots if r['grade']==gr and r['B/t']==bt and r['status']=='feasible found']
  p=max(arr,key=lambda x:float(x['eta/m']))
  peaks.append(p)
with open(ROOT/'peak_15.csv','w',encoding='utf-8-sig',newline='') as f:
 keys=list(peaks[0]);w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(peaks)
with open(ROOT/'summary.json','w',encoding='utf8') as f:
 json.dump({'integer_combinations_tested_excluding_n0':sum(int(x['integer_combos_tested']) for x in sl),
 'grid_feasible_integer_combinations_excluding_n0':sum(int(x['integer_combos_feasible']) for x in sl),
 'total_saved_feasible_outer_including_n0':sum(grade_counts.values()),
 'grade_feasible_rows':dict(grade_counts),'by_grade_bt':{str(k):v for k,v in grade_by_bt.items()},
 'seed_replaced':dict(replaced),'seed_extras':dict(appended),
 'n0_baselines':len(zero),'envelope_feasible_positions':len(best_slot),'all_positions':225,
 'peak_15':[{k:r.get(k) for k in ['grade','B/t','eta/m','n_l','t/mm','rho','h_l/t_l','hd_over_B','td_mm']} for r in peaks]},f,ensure_ascii=False,indent=2)
print('FINAL SUMMARY',json.dumps(json.loads((ROOT/'summary.json').read_text()),ensure_ascii=False,indent=1)[:6000])

from pathlib import Path
import sys,csv,math,gzip,time,collections
sys.path.insert(0,'/mnt/data')
import diaph_Tweb_solver as m
ROOT=Path('/mnt/data/chapter2_full_domain');GRADES=['Q420','Q355','Q235']
BTMAP={b:i for i,b in enumerate(m.BTS)};TMAP={t:i for i,t in enumerate(m.TS)};AMAP={a:i for i,a in enumerate(m.ALPHAS)}
def pack(bt,t,nl,tl,alpha,nt,tt):
 a=AMAP[alpha]
 return ((((((BTMAP[bt]*8+TMAP[t])*32+nl)*64+tl)*8+a)*256+nt)*64+tt)
for g in GRADES:
 t0=time.time();feas=set()
 with open(ROOT/f'full_outer_{g}_FINAL.csv',encoding='utf-8-sig') as f:
  for r in csv.DictReader(f):feas.add(pack(int(r['B/t']),int(r['t/mm']),int(r['n_l']),int(r['t_l/mm']),float(r['L_D/B']),int(r['n_t']),int(r['t_t/mm'])))
 fail=0;ct=0;by_bt=collections.Counter()
 with gzip.open(ROOT/f'infeasible_integer_designs_{g}.csv.gz','wt',encoding='utf-8',newline='',compresslevel=6) as f:
  w=csv.writer(f);w.writerow(['grade','B/t','t/mm','n_l','t_l/mm','L_D/B','n_t','t_t/mm','status'])
  for bt in m.BTS:
   for t in m.TS:
    B=bt*t
    for nl in range(1,bt//10):
     p=B/(nl+1)
     for tl in range(m.even_lo(.6*t),m.even_hi(t)+1,2):
      for alpha in m.ALPHAS:
       LD=B*alpha;n0=max(0,math.ceil(LD/(2*p)-1e-10)-1);n1=math.floor(LD/(1.25*p)+1e-10)-1
       if n0>n1:continue
       ttlo=m.even_lo(max(.6*tl,.4*t));tthi=m.even_hi(1.2*tl)
       for nt in range(n0,n1+1):
        for tt in ([0] if nt==0 else range(ttlo,tthi+1,2)):
         ct+=1
         if pack(bt,t,nl,tl,alpha,nt,tt) not in feas:
          w.writerow([g,bt,t,nl,tl,alpha,nt,tt,'no admissible sampled height combination']);fail+=1;by_bt[bt]+=1
 assert ct==766868,(g,ct)
 assert fail==ct-len(feas),(g,fail,ct,len(feas))
 print(g,'feasible_integer_unique',len(feas),'tested',ct,'infeasible',fail,'by_Bt',dict(by_bt),'seconds',round(time.time()-t0,1),flush=True)

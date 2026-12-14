import csv,collections,math,zipfile
from pathlib import Path
R=Path('/mnt/data/V46_钢箱第2章交叉计算')
steel_gamma=78.5
FAMS=[('D1',150.,12.),('D2',200.,16.),('D3',250.,20.)]
by=collections.Counter();best={};tested=0
with open(R/'13_完整横隔板三构造_关联母表.csv','w',newline='',encoding='utf-8-sig') as fo:
 hdr=['parent_case_id','diaphragm_family','ring_width_mm','ring_thickness_mm','ring_volume_mm3','g_diaph_kN_m','g_box_total_kN_m','Nu_kN','eta_m','branch','feasible','model_status']
 w=csv.DictWriter(fo,fieldnames=hdr);w.writeheader()
 with open(R/'07_去重统一原始母表.csv',encoding='utf-8-sig') as fi:
  for z in csv.DictReader(fi):
   Bs=float(z['Bs']);L=float(z['L']);fy=float(z['fy']);N=float(z['Nu_kN']); g_except=float(z['g_total'])-float(z['g_d']);
   for name,ring,td in FAMS:
    vd=(Bs**2-(Bs-2*ring)**2)*td if Bs>2*ring else float('nan')
    gd=steel_gamma*vd/L*1e-6
    g=g_except+gd;eta=N/g if g>0 else float('nan')
    tag='IDEAL_DIAPHRAGM_SUPPORT_NOT_VERIFIED'
    d=dict(parent_case_id=z['case_id'],diaphragm_family=name,ring_width_mm=ring,ring_thickness_mm=td,ring_volume_mm3=vd,g_diaph_kN_m=gd,g_box_total_kN_m=g,Nu_kN=N,eta_m=eta,branch=z['branch'],feasible=z['feasible'],model_status=tag)
    w.writerow(d); tested+=1
    if z['feasible']=='1' and math.isfinite(eta):
     key=(name,int(fy),int(L),z['branch']);by[key]+=1
     if key not in best or eta>best[key][0]:best[key]=(eta,z,d)
print('DIAPHRAGM CROSS',tested,'eligible counts',sum(by.values()),flush=True)
with open(R/'14_横隔板不同重量_七类最高效率.csv','w',encoding='utf-8-sig',newline='') as f:
 hdr=['family','fy','L','branch','eta_m','Nu_kN','g_kN_m','xi_s','nl','nt','mu_l','r_l','mu_t','r_t','parent_case_id','exactness']
 w=csv.DictWriter(f,fieldnames=hdr);w.writeheader()
 for (name,fy,L,branch),(eta,z,d) in sorted(best.items()):
  row=dict(family=name,fy=fy,L=L,branch=branch,eta_m=eta,Nu_kN=d['Nu_kN'],g_kN_m=d['g_box_total_kN_m'],parent_case_id=z['case_id'])
  for h in ('xi_s','nl','nt','mu_l','r_l','mu_t','r_t','exactness'):row[h]=z[h]
  w.writerow(row)
  if name!='D2' and fy==355 and L==3000:print('FAMILY_BEST',name,branch,round(eta,1),z['xi_s'],z['nl'],z['nt'],flush=True)
# regenerate complete zip
with zipfile.ZipFile('/mnt/data/V46_钢箱第2章完整交叉计算包.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as zf:
 for p in R.iterdir():
  if p.suffix in ('.csv','.png','.json') and (p.name.startswith(('07_','08_','09_','10_','11_','12_','13_','14_','图'))):zf.write(p,arcname=p.name)
 for p,name in [('/mnt/data/v46_run.py','v46_run.py'),('/mnt/data/v46_dense.py','v46_dense.py'),('/mnt/data/v46_process.py','v46_process.py'),('/mnt/data/v46_diaphragm.py','v46_diaphragm.py')]:zf.write(p,arcname=name)
print('ZIP SIZE MB',round(Path('/mnt/data/V46_钢箱第2章完整交叉计算包.zip').stat().st_size/1e6,1))

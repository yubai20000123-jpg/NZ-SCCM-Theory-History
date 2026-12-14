#!/usr/bin/env python3
"""Experimental Youngjong cable-before-girder construction stage MCT generator.
Uses actual original-MCB-derived 1362 node / 2092 element V4 MCT.
Adds temporary tension-only ties and five distinct relief groups.
Not an executed finite element analysis or reverse engineered original construction history.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from pathlib import Path
import csv, json, math, re, zipfile, hashlib

ROOT=Path('/mnt/data')
SOURCE=ROOT/'Youngjong_施工阶段_字段修复_V4/Youngjong_2092_CS_ERECTION_LOADGROUP_FIXED_V3_STAGE6_V4.mct'
OUT=ROOT/'Youngjong_先缆后梁_临时地锚五级体系转换'
OUT.mkdir(exist_ok=True)
original=SOURCE.read_text(encoding='ascii').splitlines()

def idx(part):
 return next(i for i,s in enumerate(original) if s.startswith(part))

def get_block(lines, name):
 s=next(i for i,line in enumerate(lines) if line.split(',')[0].strip()==name)
 e=next((j for j in range(s+1,len(lines)) if lines[j].startswith('*')),len(lines))
 return lines[s+1:e]

def parse_members(block):
 return [s.strip() for s in block if s.strip() and not s.lstrip().startswith(';')]

nodes={}; elements={}; initial={}
for row in parse_members(get_block(original,'*NODE')):
 a=[q.strip() for q in row.split(',')];nodes[int(a[0])]=tuple(map(float,a[1:4]))
for row in parse_members(get_block(original,'*ELEMENT')):
 a=[q.strip() for q in row.split(',')]
 elements[int(a[0])]=(a[1],int(a[2]),int(a[3]),int(a[4]),int(a[5]))
for row in parse_members(get_block(original,'*INIFORCE')):
 a=[q.strip() for q in row.split(',')];initial[int(a[0])]=float(a[2])
assert len(nodes)==1362 and len(elements)==2092 and len(initial)==1648
assert Counter(typ for typ,mat,sec,i,j in elements.values())=={'BEAM':1930,'TRUSS':162}
TOWER=set(k for k,v in elements.items() if v[0]=='BEAM' and 10<=v[1]<=16)
CABLE=set(k for k,v in elements.items() if v[0]=='TRUSS' and v[1]==1)
HANGER=set(k for k,v in elements.items() if v[0]=='TRUSS' and v[1]==2)
GIRDER=set(elements)-TOWER-CABLE-HANGER
assert (len(TOWER),len(CABLE),len(HANGER),len(GIRDER))==(192,84,78,1738)

# Choose physically useful early end-anchor zones, then erect side spans and middle span
# from towers to mid-span (paired left/right installation).
def beam_phase(eid):
 typ,mat,sec,i,j=elements[eid]
 x=(nodes[i][0]+nodes[j][0])/2
 if x<=25.00000001 or x>=524.99999999:return 'CS_END_BLOCK'
 if x<75 or x>475:return 'CS_SIDE_OUT'
 if x<125 or x>425:return 'CS_SIDE_IN'
 # Main-span closure is kept separate from approach-to-midspan groups.
 if 262.5<=x<=287.5:return 'CS_CLOSURE'
 d=min(abs(x-125),abs(x-425))
 if d<30:return 'CS_MAIN_01'
 if d<60:return 'CS_MAIN_02'
 if d<90:return 'CS_MAIN_03'
 if d<120:return 'CS_MAIN_04'
 return 'CS_MAIN_05'

G={name:set() for name in ['CS_TOWER','CS_END_BLOCK','CS_SIDE_OUT','CS_SIDE_IN','CS_MAIN_01','CS_MAIN_02','CS_MAIN_03','CS_MAIN_04','CS_MAIN_05','CS_CLOSURE','CS_MAIN_CABLE']}
G['CS_TOWER']=set(TOWER);G['CS_MAIN_CABLE']=set(CABLE)
for eid in GIRDER:G[beam_phase(eid)].add(eid)

# Each hanger activates no earlier than a beam that uses the hanger bottom node.
beams_by_node=defaultdict(list)
for eid in GIRDER:
 _,_,_,i,j=elements[eid]
 beams_by_node[i].append(eid);beams_by_node[j].append(eid)
stage_index={name:i for i,name in enumerate(['CS_END_BLOCK','CS_SIDE_OUT','CS_SIDE_IN','CS_MAIN_01','CS_MAIN_02','CS_MAIN_03','CS_MAIN_04','CS_MAIN_05','CS_CLOSURE'])}
for eid in HANGER:
 _,_,_,i,j=elements[eid]
 # The hanger upper node belongs to a main cable; lower node is part of girder mesh.
 lower=next((v for v in [i,j] if v in beams_by_node),None)
 if lower is None:raise RuntimeError(f'No deck-connected lower hanger node: {eid} {i,j}')
 earliest=min((stage_index[beam_phase(beam)] for beam in beams_by_node[lower]),default=None)
 attach=['CS_END_BLOCK','CS_SIDE_OUT','CS_SIDE_IN','CS_MAIN_01','CS_MAIN_02','CS_MAIN_03','CS_MAIN_04','CS_MAIN_05','CS_CLOSURE'][earliest]
 hangname='CS_HANGER_'+attach[3:]
 G.setdefault(hangname,set()).add(eid)

# Independent 5x4 temporary ground anchor fans.
# Each group represents one 20% incremental tie-release (not a jacking control model).
endpoint_els={221:102,233:202,4421:143,4433:243}
E_MAT=199074995.0  # kN/m2, source MAT_1
A_CABLE=0.3705      # m2, source section 7101
A_TIE=A_CABLE/5
EA=E_MAT*A_TIE
new_nodes={};new_elems={};new_constraints=[];tie_rows=[]
for level in range(1,6):
 group=f'CS_TIE_{level:02d}'
 G[group]=set()
 for anchor,side_idx in [(221,0),(233,1),(4421,2),(4433,3)]:
  eid=9000+(level-1)*4+side_idx+1
  nid=eid
  x,y,z=nodes[anchor]
  isleft=x<275
  external_x=(-30-5*(level-1)) if isleft else (580+5*(level-1))
  external_z=36.415
  ground=(float(external_x),float(y),float(external_z))
  cable_eid=endpoint_els[anchor]
  origT=abs(initial[cable_eid]);_,_,_,i,j=elements[cable_eid]
  other=j if i==anchor else i
  dx_c=nodes[other][0]-x
  L_c=math.dist(nodes[other],nodes[anchor])
  H=origT*abs(dx_c)/L_c
  L_tie=math.dist((x,y,z),ground)
  cos_x=abs(ground[0]-x)/L_tie
  T_level=H/(5*cos_x)
  ratio=EA/(EA+T_level)
  assert 0.5<ratio<1.5
  new_nodes[nid]=ground
  new_elems[eid]=('TENSTR',1,9300,anchor,nid,ratio)
  G[group].add(eid)
  new_constraints.append((nid,'111111','CS_BN_TEMP_GROUND'))
  tie_rows.append(dict(level=level,group=group,element=eid,bridge_cable_end_node=anchor,earth_anchor_node=nid,
                       earth_x=external_x,earth_y=y,earth_z=external_z,orig_cable_segment=cable_eid,
                       orig_cable_axial_kN=origT,orig_horiz_kN=H,tie_length_m=L_tie,
                       tie_angle_deg=math.degrees(math.acos(cos_x)),area_m2=A_TIE,
                       axial_stiffness_kN=EA,estimated_tie_force_kN=T_level,Lu_over_L=ratio,
                       horizontal_force_kN=T_level*cos_x))

assert len(new_nodes)==20 and len(new_elems)==20
assert all(len(G[f'CS_TIE_{i:02d}'])==4 for i in range(1,6))
old_partition=G['CS_TOWER']|G['CS_END_BLOCK']|G['CS_SIDE_OUT']|G['CS_SIDE_IN']|G['CS_MAIN_01']|G['CS_MAIN_02']|G['CS_MAIN_03']|G['CS_MAIN_04']|G['CS_MAIN_05']|G['CS_CLOSURE']|G['CS_MAIN_CABLE']
assert len(old_partition)==len(elements)-len(HANGER)
assert sum(len(v) for key,v in G.items() if not key.startswith('CS_HANGER') and not key.startswith('CS_TIE'))==len(elements)-len(HANGER)
assert sum(len(v) for key,v in G.items() if key.startswith('CS_HANGER'))==78
assert len(set.union(*(v for v in G.values())))==2112
assert sum(len(v) for v in G.values())==2112

# Compact element ranges with the native MCT 101to120 format; wrap at manageable line lengths.
def compress_ids(ids):
 ids=sorted(ids);out=[];start=prev=None
 for v in ids+[None]:
  if v is not None and (prev is None or v==prev+1):
   if prev is None:start=v
   prev=v
   continue
  if prev is not None:
   if prev-start>=2:out.append(f'{start}to{prev}')
   elif prev>start:out.extend([str(start),str(prev)])
   else:out.append(str(start))
  start=prev=v
 return out

def group_line(name,ids):
 tokens=compress_ids(ids)
 # In *GROUP: NAME, NODE_LIST, ELEM_LIST, RESERVED. Empty node list.
 lines=[];part=f'{name}, , '
 for token in tokens:
  if len(part)+len(token)+5 > 115:
   lines.append(part.rstrip()+' \\')
   part='   '+token+' '
  else:part+=token+' '
 lines.append(part.rstrip()+', 0')
 return lines

# Existing-stage groups will be redefined; keep original recovered GROUP_1..GROUP_4.
base_start=next(i for i,s in enumerate(original) if 'Newly defined structure groups' in s)
base_end=idx('*BNDR-GROUP')
keep_group_prefix=original[idx('*GROUP'):base_start]
assert len(keep_group_prefix)>1

# Replace sectioned text using slices and exact command start/end offsets.
from collections import OrderedDict
raw=original[:]

# Staging plan definitions: 16 stages total = 1 base+1 cables+7 girder+1 closure+5 release+1 service.
stages=[]
def stage(name,days,activate=(), deactivate=(), activate_bndr=(),deactivate_bndr=(), activate_load=()):
 stages.append(dict(name=name,duration=days,AELEM=list(activate),DELEM=list(deactivate),ABNDR=list(activate_bndr),DBNDR=list(deactivate_bndr),ALOAD=list(activate_load)))

stage('CF01_TOWER_END',30,activate=['CS_TOWER','CS_END_BLOCK'],
      activate_bndr=['CS_BN_TOWER','CS_BN_DECK'],activate_load=['CS_LOAD_SELF'])
stage('CF02_CABLE_TIES',14,activate=['CS_MAIN_CABLE']+(["CS_HANGER_END_BLOCK"] if G.get("CS_HANGER_END_BLOCK") else [])+[f'CS_TIE_{i:02d}' for i in range(1,6)],
      activate_bndr=['CS_BN_TEMP_GROUND','CS_BN_RIGID'])
phase_list=['CS_SIDE_OUT','CS_SIDE_IN','CS_MAIN_01','CS_MAIN_02','CS_MAIN_03','CS_MAIN_04','CS_MAIN_05','CS_CLOSURE']
for k,grp in enumerate(phase_list,3):
 activate=[grp]
 hg='CS_HANGER_'+grp[3:]
 if hg in G and G[hg]:activate.append(hg)
 name=f'CF{k:02d}_'+grp[3:]
 bndr=['CS_BN_LINK'] if grp=='CS_SIDE_IN' else []
 stage(name,7 if grp=='CS_CLOSURE' else 10,activate=activate,activate_bndr=bndr)
for i in range(1,6):stage(f'CF{10+i:02d}_REL_{i:02d}',2,deactivate=[f'CS_TIE_{i:02d}'],deactivate_bndr=['CS_BN_TEMP_GROUND'] if i==5 else [])
stage('CF16_FINISH',7)
assert len(stages)==16

# Build final text without adding nonlinear control flags from unknown versions.
def assemble(add_optional_lc=False):
 lines=[]
 def add(lines_new):lines.extend(lines_new)
 # source header / nodes, then 20 new ground nodes
 add(original[:idx('*NODE')]); add(['; Additional 20 temporary earth-anchor nodes are NEW ASSUMPTIONS.'])
 add(original[idx('*NODE'):idx('*ELEMENT')]);
 add(['; TEMPORARY EARTH ANCHOR COORDINATES (source original node data above unchanged)'])
 add([f'{j}, {p[0]:.10g}, {p[1]:.10g}, {p[2]:.10g}' for j,p in sorted(new_nodes.items())]);add([''])
 # source elements then NEW TENSTR ties; original source elements untouched.
 add(original[idx('*ELEMENT'):idx('*GROUP')]);add(['; 20 temporary tension-only anchor ties. 5 parallel release levels x 4 cable ends.'])
 for j,(typ,mat,sec,u,v,r) in sorted(new_elems.items()):
  add([f'{j}, {typ}, {mat}, {sec}, {u}, {v}, 0, 3, {r:.12f}'])
 add([''])
 # Original recovered GROUP_1..GROUP_4; stage group definitions replace prior six-stage mapping.
 add(keep_group_prefix)
 add(['; NEW HYPOTHETICAL CONSTRUCTION GROUPS: no original historical construction data recovered.'])
 for group, ids in G.items():
  if ids:add(group_line(group,ids))
 add([''])
 add(['*BNDR-GROUP','CS_BN_TOWER','CS_BN_DECK','CS_BN_LINK','CS_BN_RIGID','CS_BN_TEMP_GROUND',''])
 # Preserve source load group names from old MCT after *BNDR-GROUP.
 add(original[idx('*LOAD-GROUP'):idx('*SECTION')]);
 # includes all MATERIAL data and SECTION header? Wait sequence *LOAD-GROUP -> *MATERIAL -> *SECTION.
 add(original[idx('*SECTION'):idx('*CONSTRAINT')]);
 add(['; Temporary tie section: each has 1/5 the area of original main cable section 7101.'])
 add([f'9300, VALUE, SEC_TEMP_TIE_1OF5, CC, 0, 0, 0, 0, 0, 0, YES, NO, SR, BUILT, {A_TIE:.8g}, 0, 0, 0, 0, 0, 0, 0, 0',''])
 # Remove assumptions from former six-stage model; preserve all original constraints.
 add(original[idx('*CONSTRAINT'):next(i for i,s in enumerate(original) if s.startswith('; ASSUMED vertical-only staging supports'))]);
 add(['; New temporary earth-anchor supports (NOT ORIGINAL).'])
 add([f'{nid}, {flag}, {bg}' for nid,flag,bg in new_constraints]);add([''])
 # Remainder after old *CONSTRAINT, skipping old 10 shoring supports; from *ELASTICLINK to old *STAGE.
 add(original[idx('*ELASTICLINK'):idx('*STAGE')]);
 add(['; CABLE-BEFORE-GIRDER HYPOTHESIS. NOT HISTORICAL STAGES OF ORIGINAL YOUNGJONG MCB.',
      '; FIRST INSTALL ANCHOR END BLOCKS AND TOWERS, THEN 84 MAIN CABLE ELEMENTS + 20 TEMP TIES.',
      '; SIDE/MAIN GIRDER ELEMENTS ARE ACTIVATED IN PAIRED INCREMENTS WITH RELATED HANGERS.',
      '; FIVE TEMP-TIE GROUPS ARE DEACTIVATED IN SERIES (20% EACH BY CAPACITY AT INITIAL STRESS).',
      '*STAGE'])
 for s in stages:
  if s['name']=='CF16_FINISH' and not add_optional_lc:continue
  add([f'NAME={s["name"]}, {s["duration"]}, YES, NO, NO, 5'])
  if s['AELEM']:add(['AELEM='+', '.join(f'{g}, 0' for g in s['AELEM'])])
  if s['DELEM']:add(['DELEM='+', '.join(f'{g}, 100' for g in s['DELEM'])])
  if s['ABNDR']:add(['ABNDR='+', '.join(f'{g}, ORIGINAL' for g in s['ABNDR'])])
  if s['DBNDR']:add(['DBNDR='+', '.join(s['DBNDR'])])
  if s['ALOAD']:add(['ALOAD='+', '.join(f'{g}, FIRST' for g in s['ALOAD'])])
  if s['name']=='CF16_FINISH' and add_optional_lc:
   add(['ALOAD=CS_LOAD_LC_02, FIRST, CS_LOAD_LC_03, FIRST'])
 add(['; LC04-LC15 are retained but not activated; LC02/03 are unverified classifications.',
      '; Source *INIFORCE represents ORIGINAL saved state, not reconstructed erection prestress.',
      '; RISK: NO STAGE ANALYSIS OR NONLINEAR FORM-FINDING HAS BEEN EXECUTED.',
      '','*ENDDATA'])
 text='\r\n'.join(lines)+'\r\n'
 assert all(ord(c)<128 for c in text)
 return text

for suffix,opt in [('SELFWEIGHT_ONLY',False),('LC02_LC03_TEST',True)]:
 count=15 if not opt else 16
 filename=f'Youngjong_CableFirst_{count}Stages_{suffix}.mct'
 (OUT/filename).write_bytes(assemble(opt).encode('ascii'))

# Validate all referential integrity, structural partitions, staged activation and release.
def validate(path):
 lines=path.read_text('ascii').splitlines()
 S=parse_members(get_block(lines,'*STAGE'))
 stage_names=[s.split('=')[1].split(',')[0] for s in S if s.startswith('NAME=')]
 assert len(stage_names)==(15 if 'SELFWEIGHT_ONLY' in path.name else 16)
 assert len(get_block(lines,'*NODE'))>=1382
 assert len(parse_members(get_block(lines,'*ELEMENT')))==2112
 assert sum(1 for x in parse_members(get_block(lines,'*SECTION')) if x.startswith('9300,'))==1
 assert Counter(s.split(',')[1].strip() for s in parse_members(get_block(lines,'*ELEMENT')) if s.split(',')[0].strip().isdigit())['TENSTR']==20
 # *STAGE refs have appeared in *GROUP etc.
 known_structure=set(G)
 known_boundary={'CS_BN_TOWER','CS_BN_DECK','CS_BN_LINK','CS_BN_RIGID','CS_BN_TEMP_GROUND'}
 known_load={'CS_LOAD_SELF','CS_LOAD_LC_02','CS_LOAD_LC_03'}
 active=set();inactive=set();n_release=0
 for item in S:
  if item.startswith('AELEM='):
   refs=[x.strip() for x in item[6:].split(',')][::2]
   assert all(r in known_structure for r in refs)
   for r in refs:
    assert r not in active
    active.add(r)
  if item.startswith('DELEM='):
   refs=[x.strip() for x in item[6:].split(',')][::2]
   assert all(r in active for r in refs)
   for r in refs:active.remove(r);inactive.add(r);n_release+=1
  if item.startswith('ABNDR='):
   refs=[x.strip() for x in item[6:].split(',')][::2]; assert all(r in known_boundary for r in refs)
  if item.startswith('DBNDR='):
   refs=[x.strip() for x in item[6:].split(',')]; assert all(r in known_boundary for r in refs)
  if item.startswith('ALOAD='):
   refs=[x.strip() for x in item[6:].split(',')][::2]; assert all(r in known_load for r in refs)
 assert n_release==5
 final=set.union(*(G[g] for g in active))
 assert final==set(elements)
 assert set(new_elems).isdisjoint(final)
 assert lines[0].startswith(';') and lines[-1]=='*ENDDATA'
 assert not path.read_bytes().startswith(b'\xef\xbb\xbf')
 assert b'\r\n' in path.read_bytes()
 return {'path':str(path),'stages':len(stage_names),'original_elements':len(elements),
         'extra_temp_ties':len(new_elems),'nodes':len(nodes)+len(new_nodes),'original_nodes':len(nodes),
         'temporary_earth_anchor_nodes':len(new_nodes),'final_active_elements':len(final),
         'deactivated_tie_groups':n_release,'source_initial_axial_force_entries':len(initial)}

checks=[]
for fn in sorted(OUT.glob('*.mct')):checks.append(validate(fn))
with (OUT/'TEMP_TIE_FORCES_AND_LuL.csv').open('w',newline='',encoding='utf-8-sig') as fp:
 writer=csv.DictWriter(fp,fieldnames=list(tie_rows[0]));writer.writeheader();writer.writerows(tie_rows)
with (OUT/'GIRDER_ELEMENT_STAGE_MAPPING.csv').open('w',newline='',encoding='utf-8-sig') as fp:
 names=['element_id','type','material','section','node_i','node_j','midspan_x_m','stage_group']
 wr=csv.DictWriter(fp,fieldnames=names);wr.writeheader()
 for eid,(t,m,sec,i,j) in sorted(elements.items()):
  if eid in TOWER:group='CS_TOWER'
  elif eid in CABLE:group='CS_MAIN_CABLE'
  elif eid in GIRDER:group=beam_phase(eid)
  else:group=next(k for k,v in G.items() if eid in v)
  wr.writerow(dict(element_id=eid,type=t,material=m,section=sec,node_i=i,node_j=j,midspan_x_m=(nodes[i][0]+nodes[j][0])/2,stage_group=group))
with (OUT/'STAGES_MAIN15_AND_OPTION16.csv').open('w',newline='',encoding='utf-8-sig') as fp:
 names=['step','name','duration_days','activate_elements','deactivate_elements','activate_boundaries','deactivate_boundaries','activate_loads']
 wr=csv.DictWriter(fp,fieldnames=names);wr.writeheader()
 for k,s in enumerate(stages,1):
  wr.writerow(dict(step=k,name=s['name'],duration_days=s['duration'],activate_elements=' | '.join(s['AELEM']),
                   deactivate_elements=' | '.join(s['DELEM']),activate_boundaries=' | '.join(s['ABNDR']),
                   deactivate_boundaries=' | '.join(s['DBNDR']),activate_loads=' | '.join(s['ALOAD'])))

# Cumulative active counts and temporary tie release checks for easy stage review.
with (OUT/'STAGE_ACTIVE_ELEMENT_COUNTS.csv').open('w',newline='',encoding='utf-8-sig') as fp:
 wr=csv.DictWriter(fp,fieldnames=['stage','name','newly_activated_elements','newly_removed_temp_elements','active_permanent_elements','active_temporary_elements','active_total_elements','remaining_nominal_temp_horizontal_force_per_anchor_kN'])
 wr.writeheader()
 current=set();base_h=next(iter(tie_rows))['orig_horiz_kN']
 for i,s in enumerate(stages,1):
  addnew=set.union(*(G[t] for t in s['AELEM'])) if s['AELEM'] else set()
  remove=set.union(*(G[t] for t in s['DELEM'])) if s['DELEM'] else set()
  current=(current|addnew)-remove
  current_perm=len(current & set(elements));current_temp=len(current & set(new_elems))
  wr.writerow({'stage':i,'name':s['name'],'newly_activated_elements':len(addnew),'newly_removed_temp_elements':len(remove),'active_permanent_elements':current_perm,'active_temporary_elements':current_temp,'active_total_elements':len(current),'remaining_nominal_temp_horizontal_force_per_anchor_kN':base_h*current_temp/20})
assert len(current)==2092

summary={'checks':checks,'source':str(SOURCE),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
         'original_element_types':dict(Counter(t for t,_,_,_,_ in elements.values())),
         'physical_categories':{n:len(s) for n,s in [('Tower',TOWER),('Girder',GIRDER),('Main cable',CABLE),('Hangers',HANGER)]},
         'new_assembly_group_counts':{n:len(s) for n,s in G.items()},'cable_endpoints':{str(nid):nodes[nid] for nid in endpoint_els},
         'stages':[s['name'] for s in stages],
         'source_shoring_constraints_removed':10,'source_original_tower_deck_constraints_preserved':10,
         'temp_tie_preload_method':'Axial Lu/L from measured saved IFGS cable force and analytical X projection; NOT rebalanced by FE',
         'remarks':'Static field/referential checks only, NOT MIDAS importer verified nor physical nonlinear equilibrium proved'}
(OUT/'STATIC_AUDIT.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')

report='''# Youngjong 先缆后梁 + 临时地锚 + 五级体系转换（实验性 MIDAS MCT）

## 来源与可追溯性
- 原始结构：`02_Youngjong_Detailed` 的原始 MCB 经前续转码生成的 V4 MCT；并非 Youngjong 原始施工工序。
- 保留1362个原节点和2092个原单元的连接、材料号、截面号及节点坐标。新增20个独立临时地锚节点、20个 TENSTR 临时拉索单元和1个临时拉索截面（原主缆截面7101的1/5面积）。
- 之前实验性六阶段MCT新增的10个竖向临时支承在本方案中删除；保留原有10项永久约束。
- 原始15个静力工况、1648条原始 *INIFORCE 保留；原始 IFGS 未经逐阶段索力反演，绝不视作已找平衡施工态。
- 原有6个弹性连接、4条节点弹簧、4个刚性连接保留（其原始位域转换的真实性另需往返核验）。

## 真实索系几何
主缆端点：左端节点221、233 (x=12.5m)，右端节点4421、4433 (x=537.5m)；原模型索面有两条，均连接主梁端锚段。源主缆近端轴力记录约49807.97535 kN。新增地锚分别布置在x=-30~ -50m和x=580~600m，按5级布置，两条索面每级4根临时拉索。

## 临时拉索的显式参数假定
原主缆材料 E=199074995 kN/m²；截面A=0.3705m²。每级单根临时拉索 A=0.0741 m²。以原索端单元保存的轴力T_c与其水平分量H=T_c·|Δx|/L_c估计单锚处所需外锚水平力；第k级按 H/5 供给。\n\n每根临时拉索的初始名义轴力 T_k=H/(5cosθ_k)，并置 Lu/L=EA/(EA+T_k)。这只是直杆弹性轴向初始应变近似；非原设计给定、未运行非线性找形。应在 MIDAS 内验证每根索的实际初始拉力、桥塔与主梁内力及锚固反力。

## 施工阶段定义（首选15阶段，附加荷载试验版16阶段）
'''
for i,s in enumerate(stages,1):
 report+=f"\n{i:02d}. **{s['name']}** ({s['duration']}天)："+('激活 '+', '.join(s['AELEM'])+'；' if s['AELEM'] else '')+('拆除 '+', '.join(s['DELEM'])+'；' if s['DELEM'] else '')+('边界激活 '+', '.join(s['ABNDR'])+'；' if s['ABNDR'] else '')+('边界移除 '+', '.join(s['DBNDR'])+'；' if s['DBNDR'] else '')+('载荷激活 '+', '.join(s['ALOAD'])+'。' if s['ALOAD'] else '')
report+='''

## 两个MCT文件的差别
- **SELFWEIGHT_ONLY（15阶段）**：除了原自重组 `CS_LOAD_SELF` 外不自动激活其它静载工况，避免未知含义的15个工况被误当恒载。这是首选导入与阶段查看版本。
- **LC02_LC03_TEST（16阶段）**：在最终CF16阶段增加对原LC_02/LC_03组的激活；仅用于探索性分析，原工况真实语义未确认，不能作为二期恒载认证。

## 严重工程限制——不要把施工阶段定义当成已完成的力学模拟
1. **施工工序为新增假设**，并非原Youngjong实际施工。临时地锚数量、索面积、布置、高程、预张力、分级比例全部为初步方案。
2. 原始 *INIFORCE 是成桥模型保存的内力，不是安装阶段的逐步张拉指令。激活新单元是否正确继承预力、何时需附加等效荷载及是否与 Lu/L 初始应变重复，需MIDAS中逐步检查。
3. MIDAS施工阶段自动平衡、缆索几何非线性找形及结构稳定性未运行。特别是无缆梁支承状态、锚固阶段及5级临时拉索卸载可能不收敛，不等于工法不可行。
4. `*DELEM=GROUP,100` 表示按软件的构件钝化内力重分配百分比处理，并不等同于采用千斤顶控制的同步卸载。正式工程应使用逐级张拉/卸载工况及位移控制校核。
5. 当前 MCT 未强行添加不确定的 `*STAGE-CTRL` 非线性求解参数。导入MIDAS后需按版本设置施工阶段分析控制、几何非线性并做逐级收敛/反力核验。
6. 首先检查导入后的临时地锚是否为固定地锚、拉索是否受拉、临时拉索的Lu/L、原主梁端锚节点，以及最终阶段仅剩2092个永久原单元。
7. 不能把原始MCB↔重新构建的MCT视为已证明完全等价；旧转码中非结构元数据尚未全部恢复。

## 已完成的静态核验
- 1362原始节点+20新节点=1382；2092原始单元+20临时索=2112。
- 所有2092原单元被划入独立施工激活组，78根吊索按其底端与已激活加劲梁相连的最早阶段分组。
- 5个临时索组各4条，分别在CF11~CF15退出；CF15结束时活跃单元恰为2092个原单元。可选版CF16再增加LC02/03荷载组。
- `*GROUP`、`*BNDR-GROUP`、`*LOAD-GROUP`及阶段引用一一检查；6字段 `NAME=` 格式按用户原生MCT；ASCII无BOM/CRLF已验证。
- **未**在MIDAS Civil中执行软件导入或几何非线性求解。
'''
(OUT/'README_工程假定与导入须知.md').write_text(report,encoding='utf-8')

z=ROOT/'Youngjong_先缆后梁_15阶段主体与16阶段测试_完整建模包.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as zp:
 for p in OUT.iterdir():
  if p.is_file():zp.write(p,arcname=p.name)
 zp.write(Path(__file__),arcname='build_youngjong_cable_first.py')
print(json.dumps({'outdir':str(OUT),'zip':str(z),'stage_count':len(stages),'phase_sizes':{k:len(v) for k,v in G.items()},'checks':checks},ensure_ascii=False,indent=2))

from pathlib import Path
import csv, json, hashlib, zipfile, os, shutil
from artifact_tool import Workbook, SpreadsheetFile
ROOT=Path('/mnt/data')
D=ROOT/'第二三章_计算数据补充恢复_20261116';D.mkdir(exist_ok=True)
P=D/'第二章_附表S1历史15组主要尺寸与稳定中间量_转录核对.csv'
with P.open(encoding='utf-8-sig',newline='') as f: hist=list(csv.DictReader(f))
assert len(hist)==15
current={('Q235',50):2889.33,('Q235',250):2481.55,('Q355',50):4316.84,('Q355',250):3488.10,('Q420',50):5086.20,('Q420',250):3942.64}
lookup={(r['grade'],int(r['Bt'])):r for r in hist}
comp=[]
for grade in ['Q235','Q355','Q420']:
 for bt in [50,100,150,200,250]:
  h=lookup[(grade,bt)]; e=current.get((grade,bt));v=float(h['eta_m'])
  comp.append({'钢级':grade,'B/t':bt,'现稿η/m':e,'历史S1η/m':v,
               '差值现稿-历史/m':e-v if e is not None else None,
               '差异占历史/%':100*(e/v-1) if e is not None else None,
               '历史t/mm':int(h['t_mm']),'历史B/mm':int(h['B_mm']),'历史纵肋根数':int(h['nl']),
               '历史横隔L_D/B':float(h['LD_over_B']),
               '现稿完整尺寸状态':'未取得同版原始记录',
               '使用规则':'历史构造与当前高效峰值不可混配'})
fn=D/'第二章_现稿与历史S1逐组数值差异及尺寸来源.csv'
with fn.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(comp[0]));w.writeheader();w.writerows(comp)
# Audit transcribed source internal algebra, without altering any source value.
audit=[]
for r in hist:
 nu=float(r['Nu_kN']);gg=float(r['g_total_kN_per_m']);g0=float(r['g0_kN_per_m']);gt=float(r['gT_kN_per_m']);gd=float(r['gD_kN_per_m']);eta=float(r['eta_m'])
 audit.append([r['grade'],int(r['Bt']),nu/gg-eta,g0+gt+gd-gg,
     float(r['ring_I_actual_mm4'])/float(r['ring_I_required_mm4'])-float(r['ring_stiffness_ratio'])])
a=D/'第二章_历史S1算术回代误差.csv'
with a.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['钢级','B/t','Nu/g与η差/m','三项自重合计与g差/(kN/m)','横隔板I比回代差']);w.writerows(audit)
print('audits',max(abs(x[2]) for x in audit),max(abs(x[3]) for x in audit),max(abs(x[4]) for x in audit))
wb=Workbook.create()
s=wb.worksheets.add('数据恢复状态')
status=[
['第二章与第三章计算数据补充恢复（2026-11-16）',''],
['本次补充','恢复11月15日附表S1共15组历史构造的主要尺寸、稳定中间量、分项自重及承载力；与现稿可核验6个峰值逐组对照'],
['第二章现稿','第二章_语言自然化优化(3).docx；报告1,153,353组可行构造；完整原始全量CSV尚未获得'],
['第二章历史S1','附表S1_15组最优设计全部参数.csv；历史构造记录，与现稿数值不同；不得代替现稿'],
['第二章历史15组','15行×43字段索引转录与部分回代补充字段（其中部分比值为按原字段推导，已另行标识）'],
['现稿可核验包络端点','6个：B/t 50、250 × Q235/Q355/Q420'],
['现稿中间峰值','B/t 100、150、200 × 三钢级，共9个，在当前账户中未获得同版原始逐点数据'],
['历史S1复核','Nu/g=eta、g0+gT+gD=g两条关系均与历史源记录吻合；不说明其可替代现稿'],
['第三章正式数据','169,440个直接计算点；已在原归档包内，尺寸、PBL、稳定与自重字段齐全'],
['组合柱第四章扩展候选','447,525组；已在原归档包内，另于第三章正式正文数据分开'],
['重要版本禁令','不得把S1历史尺寸和现稿η混配形成“真实构造”或用于第四章等外轮廓效率比较'],
['当前比较前提','需现稿同版本逐钢级、逐母板厚度、逐纵肋及横向构造记录，方能在同一外宽下重选高效方案'],
]
s.get_range_by_indexes(0,0,len(status),2).values=status
s.merge_cells('A1:B1');s.get_range('A1:B1').format={'fill':'#173F65','font':{'color':'#FFFFFF','bold':True,'size':14}}
s.get_range('A2:A12').format={'fill':'#E5F0F7','font':{'bold':True}}
s.get_range('A:A').format.column_width=28;s.get_range('B:B').format.column_width=94
s.get_range('A1:B12').format.wrap_text=True;s.get_range('A1:B12').format.row_height=31
ss=wb.worksheets.add('现稿与S1差异')
fields=['钢级','B/t','现稿η/m','历史S1η/m','差值现稿-历史/m','差异占历史/%','历史t/mm','历史B/mm','历史纵肋根数','历史横隔L_D/B','现稿完整尺寸状态','使用规则']
arr=[fields]+[[r[k] for k in fields] for r in comp]
ss.get_range_by_indexes(0,0,len(arr),len(fields)).values=arr
ss.freeze_panes.freeze_rows(1)
ss.get_range_by_indexes(0,0,1,len(fields)).format={'fill':'#173F65','font':{'color':'#FFFFFF','bold':True},'wrap_text':True}
ss.get_range('A:A').format.column_width=15;ss.get_range('K:L').format.column_width=30
ss.get_range('C:F').set_number_format('0.00')
sh=wb.worksheets.add('S1历史完整构造关键值')
cols=['grade','Bt','nl','t_mm','B_mm','p_over_t','tl_mm','hl_mm','h_l_over_t_l','LD_over_B','nt','tt_mm','ht_mm','h_t_over_h_l','hd_mm','td_mm','hd_over_B','hD_over_tD','k_JTG','lambda_JTG','rho','Nu_kN','g0_kN_per_m','gT_kN_per_m','gD_kN_per_m','g_total_kN_per_m','eta_m','ring_I_required_mm4','ring_I_actual_mm4','ring_stiffness_ratio','gamma_l','gamma_l_required','gamma_t','gamma_t_required','record_source']
vals=[cols]
for r in hist:
 row=[]
 for c in cols:
  x=r.get(c,'')
  if c in ('grade','record_source'):
   row.append(x)
  else:
   try:row.append(float(x))
   except:row.append(x)
 vals.append(row)
sh.get_range_by_indexes(0,0,len(vals),len(cols)).values=vals
sh.freeze_panes.freeze_rows(1)
sh.get_range_by_indexes(0,0,1,len(cols)).format={'fill':'#173F65','font':{'color':'#FFFFFF','bold':True},'wrap_text':True}
sh.get_range_by_indexes(0,0,len(vals),len(cols)).format.column_width=14
sh.get_range('AI:AI').format.column_width=55
notes=wb.worksheets.add('第四章数据配对规则')
rows=[['配对逻辑','实际要求/现状'],
['统一外轮廓','先固定同一B0、H0以及相同计重范围，不强行让钢箱柱与组合柱采用相同横隔板间距'],
['钢箱柱候选筛选','从当前版本全量候选按实际B_mm=目标外宽与t_mm等条件筛选；允许纵横加劲及横隔板在各自可行域内重选'],
['组合柱候选筛选','按同一B0将xi=b_c/T转化为T=B0/(xi+2)（须与真实角隅构造统一），保留alpha真实总含钢率、beta、PBL构造'],
['比较指标','eta_c/eta_s为相对效率，不把历史S1的t、B拼接到现稿峰值eta'],
['归一化机理','可分别记录N_u/N_0，结合N_0/g与稳定保留率分解R_eta；是否收敛由真实配对点判断'],
['造价辅助','材料单价敏感性仅作辅助，不将构造复杂度或施工造价简化为仅凭钢量的确定结论'],
['最大待恢复项','当前1,153,353条全量构造的原始CSV/Parquet或同版程序运行输出；历史15点不能代替'],
]
notes.get_range_by_indexes(0,0,len(rows),2).values=rows
notes.get_range('A1:B1').format={'fill':'#173F65','font':{'color':'#FFFFFF','bold':True}}
notes.get_range('A:A').format.column_width=25;notes.get_range('B:B').format.column_width=100
notes.get_range('A1:B8').format.wrap_text=True
book=D/'第二章_版本对照与第四章配对准备.xlsx'
SpreadsheetFile.export_xlsx(wb).save(str(book))
print('xlsx',book, book.stat().st_size)
# confirm exported zip's latest 6 current known values, historical 15, no false old-current matches
print('six differences', [(x['钢级'],x['B/t'],round(x['差值现稿-历史/m'],2)) for x in comp if x['现稿η/m'] is not None])

# -*- coding: utf-8 -*-
"""使用artifact_tool创建第三章可筛选Excel摘要，原始全量网格放在.csv.gz。"""
import csv, pathlib, json
from artifact_tool import Workbook,SpreadsheetFile
P=pathlib.Path(__file__).resolve().parent.parent
D=P/'data'
W=Workbook.create()

def read(name):
    with open(D/name,encoding='utf-8-sig',newline='') as f:
        rd=csv.DictReader(f)
        return list(rd)

def num(x):
    if x in ('','None',None):return None
    try: return float(x)
    except (ValueError,TypeError): return x

def sheet_table(name, title, specs, fname, calculated=None):
    sheet=W.worksheets.add(name)
    rows=read(fname)
    titles=[lab for lab,col in specs]
    field=[col for lab,col in specs]
    dat=[[num(r[c]) if c is not None else None for c in field] for r in rows]
    sheet.get_range_by_indexes(0,0,1,len(titles)).values=[titles]
    chunk=650
    for i in range(0,len(dat),chunk):
        sheet.get_range_by_indexes(i+1,0,len(dat[i:i+chunk]),len(titles)).values=dat[i:i+chunk]
    if calculated:
        for col_index, expression in calculated:
            letter='ABCDEFGHIJKLMNOPQRSTUVWXYZ'[col_index]
            rng=sheet.get_range(f'{letter}2:{letter}{len(rows)+1}')
            sheet.get_range(f'{letter}2').formulas=[[expression.format(row=2)]]
            rng.fill_down()
    sheet.get_range_by_indexes(0,0,1,len(titles)).format={
        'fill':'#17324D',
        'font':{'bold':True,'color':'#FFFFFF','size':10},
        'row_height':29,
        'horizontal_alignment':'center',
        'vertical_alignment':'center',
        'wrap_text':True,
    }
    sheet.freeze_panes.freeze_rows(1)
    sheet.get_range_by_indexes(0,0,len(rows)+1,len(titles)).format.column_width=15
    for i,label in enumerate(titles):
        w=min(29,max(13,int(len(label)*1.6)+5))
        sheet.get_range_by_indexes(0,i,len(rows)+1,1).format.column_width=w
    sheet.get_range_by_indexes(1,0,len(rows),len(titles)).format.row_height=18
    # Standard numeric style; keep 4-6 significant decimals accessible in underlying cells.
    for i,label in enumerate(titles):
        if label.startswith('α') or label.endswith('占比') or label.endswith('比例'):
            sheet.get_range_by_indexes(1,i,len(rows),1).set_number_format('0.0000')
        else:
            sheet.get_range_by_indexes(1,i,len(rows),1).set_number_format('0.000')
    print(name, len(rows), len(titles),flush=True)
    return sheet

intro=W.worksheets.add('阅读说明')
msgs=[
  ['第三章定量研究数据母表（2026-11-12）','以现行 normalized_box.py 为唯一计算核心；未修改稳定理论或构造参数'],
  ['资料组成','本Excel提供可筛选的几何点摘要、分项代表点和精细优化结果；完整逐点CSV见同一ZIP内的 data/*.csv.gz'],
  ['材料','Q355 fy=355 MPa, Es=206000 MPa, γs=78.5 kN/m³；UC180 fc=126 MPa, E=48600 MPa；C60 fc=42 MPa, E=36000 MPa；两类填充γ=25 kN/m³'],
  ['壁板几何','ξ=b/T，β=L/b，α=两侧连续钢面板总厚度/T；α不包括9道等效连续钢隔板'],
  ['横向环板','hD/B=0.20；环板沿柱高方向厚度等于T；9道内隔板/每侧；tweb/B=0.002'],
  ['3.2全量母表','ξ=10—40，步长1；β=0.50—2.00，步长0.05；α=0.060—0.240，步长0.001；两材料各173941组'],
  ['3.3全量母表','ξ=10—50，步长1；β=0.50—6.00，步长0.05；α=0.060—0.240，步长0.002；共414141组'],
  ['3.3精细搜索','ξ=10、15、20、30、40、50，β=0.5、1、1.4、2、3、4、6；α步长0.0001；共42组'],
  ['数值单位','比承载力 η单位m。N、g的“norm”变量是与符号箱宽B归一化后的程序内部量，不应直接当作某个B的kN或kN/m。'],
  ['研究变量','所有自变量（材料、几何、含钢率）和响应量（刚度、φ、承载与计重）均在工作表或全量文件中标明。'],
  ['使用限制','完整柱的横向环板假定提供理想简支支承；尚未独立校核其实际支承刚度或整体柱屈曲。'],
  ['版本追溯','核对了4个既有定量锚点；代码保留原normalized_box.py并进行分项与总量逐点平衡断言。'],
  ['无需额外阈值','没有将任意99.5%或0.1%近优区间作为设计分类；直接列出不同含钢率下的实际效率差。'],
  ['目录说明','3.1_材料刚度代表、3.2_UC180、3.2_C60、3.3_几何点优化、3.3_精细代表'],
]
intro.get_range_by_indexes(0,0,len(msgs),2).values=msgs
intro.get_range('A1:B1').format={'fill':'#17324D','font':{'bold':True,'color':'#FFFFFF','size':12},'row_height':36,'vertical_alignment':'center'}
intro.get_range('A1:A14').format.column_width=30
intro.get_range('B1:B14').format.column_width=105
intro.get_range('A2:B14').format.row_height=33
intro.get_range('A1:B14').format.wrap_text=True
intro.get_range('A2:A14').format.font.bold=True
intro.freeze_panes.freeze_rows(1)

s31=sheet_table('3.1_材料刚度代表','',[
('材料','material'),('ξ','xi'),('β','beta'),('α','alpha'),('稳定比承载力m','eta_wall_m'),
('名义比承载力m','eta0_m'),('稳定损失m','loss_m'),('钢面板Dx占比','Dx_skin_share'),
('钢等效Dy占比','Dy_skin_like_share'),('控制半波m','m'),('λ','lambda'),
('φ钢面板','phi_skin'),('φ芯层内隔板','phi_coreweb'),
('名义钢面轴力norm','N0_skin_norm'),('名义内隔板轴力norm','N0_web_norm'),('名义芯层轴力norm','N0_core_norm'),
('稳定钢面轴力norm','Nu_skin_norm'),('稳定内隔板轴力norm','Nu_web_norm'),('稳定芯层轴力norm','Nu_core_norm'),
('名义芯层轴力占比','N0_U_core_fraction'),('稳定芯层轴力占比','Nu_U_core_fraction'),
('纵向截面效率m','eta_long_m'),('完整箱柱效率m','eta_box_m'),
('横向环板重量占比','gD_share'),('箱柱轴力norm','Nbox_norm'),
('纵向重量norm','g_long_norm'),('横向重量norm','g_diaphragm_norm')],
'3p1_材料_刚度_承载代表点.csv')

names32=[('ξ','xi'),('β','beta'),('较优α','alpha_best'),
('较优η/m','eta_best_m'),('α6%对应η/m','eta_alpha6_m'),('α24%对应η/m','eta_alpha24_m'),
('η24-η6/m','delta_eta_24_minus_6_m'),('最优-α6/m','gain_best_vs_6_m'),('最优-α24/m','gain_best_vs_24_m'),
('控制半波m','m_best'),('φ钢面板','phi_skin_best'),('φ芯层内隔板','phi_core_best'),
('钢面板Dx占比','Dx_skin_share_best'),('芯层稳定轴力占比','Nu_core_fraction_best'),
('较优点名义η/m','eta0_best_m'),('较优点稳定损失m','stability_loss_best_m')]
# Formula cells G,H,I are recalculated from the visible source efficiency columns.
form32=[(6,'=F{row}-E{row}'),(7,'=D{row}-E{row}'),(8,'=D{row}-F{row}')]
for mat in ['UC180','C60']:
  src='3p2_几何点效率与较优配置摘要.csv'
  # For separate tabs filter in memory; produce temporary exact split CSV (preserved outside workbook).
  r=[x for x in read(src) if x['material']==mat]
  fp=D/f'3p2_{mat}_几何点优化摘要.csv'
  with open(fp,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(r[0].keys()));w.writeheader();w.writerows(r)
  sheet_table('3.2_'+mat,'',names32,fp.name,form32)

spec33=[('ξ','xi'),('β','beta'),('壁板较优α','alpha_opt_wall'),('纵向截面较优α','alpha_opt_long'),
('完整柱较优α','alpha_opt_box'),('壁板较优η/m','eta_wall_best_m'),('纵向较优η/m','eta_long_best_m'),
('完整柱较优η/m','eta_box_best_m'),('沿用壁板α时完整柱η/m','eta_box_at_wall_opt_m'),
('重新择优收益m','box_optimization_gain_vs_wallopt_m'),
('沿用纵向α时完整柱η/m','eta_box_at_long_opt_m'),
('再次择优增益m','box_optimization_gain_vs_longopt_m'),
('横向重量占比','gD_share_at_boxopt'),('箱柱轴力norm','Nu_box_norm_at_boxopt'),
('纵向重量norm','g_long_norm_at_boxopt'),('横向重量norm','g_D_norm_at_boxopt'),
('控制半波m','m_boxopt'),('φ钢面板','phi_skin_boxopt'),('φ芯层内隔板','phi_core_boxopt')]
# Column J is gain H-I, column L is H-K
sheet_table('3.3_几何点优化','',spec33,'3p3_几何点_壁板与完整柱最优对照.csv',[(9,'=H{row}-I{row}'),(11,'=H{row}-K{row}')])
sheet_table('3.3_精细代表','',[
('ξ','xi'),('β','beta'),('壁板较优α','alpha_plate_opt_refined'),('完整柱较优α','alpha_box_opt_refined'),
('壁板最优η/m','eta_wall_plate_opt_m'),('沿用壁板α时柱η/m','eta_box_at_plate_opt_m'),('完整柱最优η/m','eta_box_opt_m'),
('二次择优增益m','eta_gain_reoptimizing_box_m'),('二次择优增益%','eta_gain_percent'),
('纵向效率m','eta_long_at_boxopt_m'),('横向环板重量占比','gD_ratio_boxopt'),
('箱柱轴力norm','Nu_box_norm'),('纵向重量norm','g_long_norm'),('环板重量norm','g_D_norm'),
('半波m','mode_boxopt'),('纵向截面较优α','alpha_long_opt_refined'),
('沿用纵向α时柱效率m','eta_box_at_long_opt_m'),('二次择优对纵向增益m','eta_gain_vs_longopt_m')],
'3p3_代表工况_含钢率精细复核.csv',[(7,'=G{row}-F{row}'),(8,'=100*H{row}/F{row}'),(17,'=G{row}-Q{row}')])

# Compact inspection to verify table data and formula cells without exhaustive scanning.
for rng in ['3.2_UC180!A1:J4','3.3_几何点优化!A1:L3','3.3_精细代表!A1:I3']:
  try:
    check=W.inspect({'kind':'table','range':rng,'include':'values,formulas','table_max_rows':4,'table_max_cols':12})
    print('INSPECT',rng,check.ndjson[:1600],flush=True)
  except Exception as e:print('WARN inspect',rng,str(e)[:200],flush=True)
try:
  bad=W.inspect({'kind':'match','search_term':'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A','options':{'use_regex':True,'max_results':20}})
  print('SCAN',bad.ndjson[:1000],flush=True)
except Exception as e:print('WARN scan',str(e)[:200],flush=True)
output=P/'第三章_定量研究计算摘要.xlsx'
SpreadsheetFile.export_xlsx(W).save(str(output))
print('CREATED',output,output.stat().st_size,flush=True)

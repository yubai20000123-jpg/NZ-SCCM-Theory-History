# coding: utf-8
from pathlib import Path
import csv, math, json, zipfile, hashlib, io
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt, font_manager as fm
from artifact_tool import Workbook, Blob, SpreadsheetFile

ROOT=Path('/mnt/data')
OUT=ROOT/'第四章_最新15组真实尺寸配对_20261116'
with (OUT/'01_第二章钢箱柱最新15组真实尺寸与受力.csv').open(encoding='utf-8-sig',newline='') as f:
    steel=list(csv.DictReader(f))
with (OUT/'03_等名义外宽125组全参数配对.csv').open(encoding='utf-8-sig',newline='') as f:
    pairs=list(csv.DictReader(f))
steel_map={(r['grade'],int(float(r['Bt']))):r for r in steel}
rows=[]
for r in pairs:
    s=steel_map[(r['grade'],int(float(r['Bt'])))]
    N0s=float(s['fy'])*4*(float(s['B'])*float(s['t'])+float(s['nl'])*float(s['tl'])*float(s['hl']))/1000
    Ns=float(r['N_s_kN']);Nc=float(r['N_c_kN']);N0c=float(r['N0_c_kN'])
    gs=float(r['g_s_kNpm']);gc=float(r['g_c_kNpm'])
    psi_s=Ns/N0s;psi_c=Nc/N0c
    K=(N0c/gc)/(N0s/gs)
    S=psi_c/psi_s
    R=float(r['Reta'])
    assert abs(K*S-R)<2e-12
    rows.append(dict(grade=r['grade'],material=r['material'],Bt=int(float(r['Bt'])),xi=int(float(r['xi'])),
                     N0_s_kN=N0s,N_s_kN=Ns,psi_s=psi_s,N0_c_kN=N0c,N_c_kN=Nc,psi_c=psi_c,
                     eta_s=float(r['eta_s']),eta_c=float(r['eta_c']),
                     K_nominal=K,S_stability=S,Reta=R,Rcheck_error=K*S-R,
                     g_s_kNpm=gs,g_c_kNpm=gc))
columns=list(rows[0])
with (OUT/'05_效率比_名义强重比与稳定保留率分解125组.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows(rows)

fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family']=fm.FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').get_name()
plt.rcParams['axes.unicode_minus']=False
fig,ax=plt.subplots(figsize=(8.3,5.5),layout='constrained')
materials=['Q235–UC180','Q355–UC180','Q420–UC180','Q355–UC120','Q355–C60']
shapes=['o','s','^','D','v']
for shape,mat in zip(shapes,materials):
    z=[r for r in rows if r['material']==mat]
    ax.scatter([r['K_nominal'] for r in z],[r['S_stability'] for r in z],s=44,marker=shape,alpha=.9,label=mat)
xlims=(min(r['K_nominal'] for r in rows)*.92,max(r['K_nominal'] for r in rows)*1.07)
xx=np.linspace(*xlims,301)
ax.plot(xx,1/xx,'--',linewidth=1.4,label='等效率线 K×S=1')
ax.set_xlim(*xlims)
ax.set(xlabel=r'名义承载强重比之比 $K=(N_{0c}/g_c)/(N_{0s}/g_s)$',ylabel=r'稳定承载保留率之比 $S=\psi_c/\psi_s$',title='比承载力差异的两个物理组成项')
ax.grid(alpha=.22)
ax.legend(frameon=False,ncol=2,fontsize=9)
fig.savefig(OUT/'图4预研-5_名义强重比与稳定保留率分解.png',dpi=320,bbox_inches='tight')
fig.savefig(OUT/'图4预研-5_名义强重比与稳定保留率分解.pdf',bbox_inches='tight')
plt.close(fig)

xls_path=OUT/'第四章_最新15组钢箱柱与组合柱_等名义外宽配对母表.xlsx'
wb=SpreadsheetFile.import_xlsx(Blob.load(str(xls_path)))
s=wb.worksheets.add('比承载力分解125组')
s.get_range_by_indexes(0,0,1,len(columns)).values=[columns]
data=[[x[col] for col in columns] for x in rows]
s.get_range_by_indexes(1,0,len(data),len(columns)).values=data
s.get_range_by_indexes(0,0,1,len(columns)).format={'fill':'#193857','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':38}
s.get_range_by_indexes(0,0,len(data)+1,len(columns)).format.column_width=15
s.get_range('A:B').format.column_width=20
s.freeze_panes.freeze_rows(1)
print('audit xlsx',wb.inspect({'kind':'table','range':'比承载力分解125组!A1:D4','include':'values','table_max_rows':4,'table_max_cols':4}).ndjson[:1000])
SpreadsheetFile.export_xlsx(wb).save(str(xls_path))

# Narrative report and log source limits
from collections import Counter
screen_rows=list(csv.DictReader((OUT/'04_钢面板最小厚度筛选500组_辅助诊断.csv').open(encoding='utf-8-sig',newline='')))
pth=next(r for r in pairs if r['grade']=='Q355' and int(float(r['Bt']))==50 and r['material']=='Q355–UC180' and int(float(r['xi']))==20)
report=f'''# 第四章：第二、三章高效箱型柱等名义箱宽配对试算及构造可行性

## 1 数据来源与计算性质

- 钢箱柱：2026-11-15最新新设计域的15组钢级—整板宽厚比高效方案（由同版峰值表和204组纵肋包络恢复）。每条包含实际母板厚度、名义壁板宽、纵肋尺寸及数量、横隔板尺寸间距、有效宽度系数、轴力及三项自重。
- 组合柱：已保存的447525条候选状态，5组材料×5档组合壁板净宽厚比×81档真实总含钢率×221档β。选取每组效率最高的构造25条。
- 125组配对：同钢级对应材料；钢箱柱的名义单壁宽度B与组合柱模型的名义外宽B0对应，令B0=B，组合柱T=B0/(ξ+2)。同一对方案不强制采用相同横隔板间距。
- 本次不重算新的局部屈曲或承载力理论，恢复归一化模型的工程尺寸与轴压承载、自重并配对。钢箱柱角隅的精确实体外轮廓尚须工程构造定义，现阶段配对严格意义是**等名义箱宽**。

## 2 逐点计算公式

钢箱柱：

\\[N_s=4f_y[\\rho Bt+n_l t_lh_l]10^{{-3}}\\quad(\\mathrm{{kN}}),\\qquad g_s=g_0+g_T+g_D,\\qquad \\eta_s=N_s/g_s.\\]

组合柱：

\\[T=\\frac{{B_0}}{{\\xi+2}},\\quad b=\\xi T,\\quad t_s=\\left(\\frac{{t_s}}{{B_0}}\\right)B_0,\\quad L_D=\\beta b.\\]

\\[N_c=(N_c/B_0^2)_{{\\mathrm{{MPa}}}} B_0^2/1000\\ (\\mathrm{{kN}}),\\qquad g_c=(g_c/B_0^2)_{{\\mathrm{{weight}}}}(B_0/1000)^2\\ (\\mathrm{{kN/m}}).\\]

\\[R_\\eta=\\frac{{\\eta_c}}{{\\eta_s}}=\\frac{{N_c/N_s}}{{g_c/g_s}}.\\]

分项构造用量与实际总自重同时回代检验；单根PBL的实际厚度与钢面板等厚，横向环板的材料用量计入自重。

## 3 全部125组初步结果

|材料组合|25组中Rη>1数量|Rη范围|
|---|---:|---:|
'''
for mat in materials:
    dd=[x for x in rows if x['material']==mat]
    report+=f'|{mat}|{sum(x["Reta"]>1 for x in dd)}|{min(x["Reta"] for x in dd):.3f}～{max(x["Reta"] for x in dd):.3f}|\n'
report+=f'''
轴力与自重并非同步按同一比例变化。例如Q355钢箱柱B/t=50、B=2000mm，和Q355–UC180、ξ=20的高效方案比较：

- 钢箱柱：t={float(pth['t_s_mm']):.1f}mm，Nu={float(pth['N_s_kN']):.2f}kN，g={float(pth['g_s_kNpm']):.2f}kN/m。
- 组合柱：T={float(pth['T_c_mm']):.2f}mm，两侧钢面板各ts={float(pth['ts_c_mm']):.3f}mm，PBL={int(pth['nPBL'])}道/壁，Nu={float(pth['N_c_kN']):.2f}kN，g={float(pth['g_c_kNpm']):.2f}kN/m。
- Rη={float(pth['Reta']):.4f}，虽然组合柱轴力比仅{float(pth['Nratio']):.4f}，其自重比更低为{float(pth['gratio']):.4f}。

## 4 来自工程尺寸回算的重要发现

当前125组原比承载力高效方案中：

- **80/125** 的组合柱方案达到设计域β=6上限，需要在正式优势区间判定时作为边界最优记录。
- **20/125** 的组合柱方案钢面板厚度小于4mm（4mm仅作敏感性案例门槛，而非已给定规范下限）。
- 在既有候选库内额外施加ts下限，对125组基准尺寸配对分别有：4mm可选111组，6mm可选97组，8mm可选80组，12mm可选51组。筛选同时改变可达效率包络。
- t_s≥4mm的111组可行配对中，**58组**Rη>1；另14组在该厚度条件下无可行构造。此统计不能代替实际施工构造设计。

## 5 物理分解及第四章结构含义

由已计算名义轴力和局部稳定折减，得到

\\[R_\\eta=\\underbrace{{\\frac{{N_{{0,c}}/g_c}}{{N_{{0,s}}/g_s}}}}_{{\\text{{名义承载强重比}}}}\\underbrace{{\\frac{{N_c/N_{{0,c}}}}{{N_s/N_{{0,s}}}}}}_{{\\text{{稳定承载保留程度}}}}.\\]

其中g包含纵肋、横肋、横隔板、PBL与组合环板的分摊重量。该分解直接用于第四章解释材料、局部稳定及构造附重的作用，避免新设额外人为指标。全125组分解回代逐点严格一致。

建议保留第四章三节：4.1同一名义外轮廓下的高效构造与可比条件；4.2两类柱比承载力与优势区域；4.3名义强重比、稳定折减与构造费用敏感性。正文优先展示Rη、N/g组成与一张构造尺寸筛选图，完整125组和500组辅助筛选留附表。

## 6 计算结果边界与下一项工程配对

现有钢箱柱B是受压壁板的名义宽度，尚未把四角焊接、边板搭接等真实外轮廓细节统一成几何实体模型；本文的“同宽”由两类模型的名义B对齐得到。两类模型还未采用相同的轴力需求或构件长度做整体稳定验算。因此，125组用于确定趋势和筛除不合理尺寸，不宜直接以其中Rη=1交叉点发布工程建议区间。

第二章完整外层gzip在用户Library中已定位，但本次计算容器仍无法取得原始二进制；因此这轮钢箱柱端采用同版15组高效方案，没有对每个指定箱宽重新搜索全部钢箱柱次优候选。
'''
(OUT/'第四章_等名义箱宽配对计算与架构判断.md').write_text(report,encoding='utf-8')

# Source manifest for verifiability
manifest=[]
for p in sorted(OUT.rglob('*')):
    if p.is_file():
        h=hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
        manifest.append([p.relative_to(OUT).as_posix(),p.stat().st_size,h.hexdigest()])
manifest_file=OUT/'SHA256文件清单.csv'
with manifest_file.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['文件','大小_bytes','SHA256']);w.writerows(manifest)

# Zip with original data archive embedded; all independent replay inputs preserved
bundle=ROOT/'第四章_等名义箱宽配对_全套数据图表程序_20261116.zip'
with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4,allowZip64=True) as z:
    for f in sorted(OUT.rglob('*')):
        if f.is_file():z.write(f,arcname='第四章_等宽配对/'+f.relative_to(OUT).as_posix())
    z.write(ROOT/'build_ch4_equal_width.py',arcname='重算程序/build_ch4_equal_width.py')
    z.write(ROOT/'ch4_decompose_and_package.py',arcname='重算程序/ch4_decompose_and_package.py')
    z.write(ROOT/'第二章最新数据恢复_20261116/第二章_现稿15组高效构造_尺寸计重承载恢复.csv',arcname='源数据/第二章最新15组高效构造.csv')
    z.write(ROOT/'第四章_全部447525候选状态.zip',arcname='源数据/第四章_全部447525候选状态.zip')
with zipfile.ZipFile(bundle) as z:
    assert z.testzip() is None
    print('FILES',len(z.namelist()),'BUNDLE',bundle,round(bundle.stat().st_size/1024/1024,2),'MB')
print('decomp R err:',max(abs(r['Rcheck_error']) for r in rows))

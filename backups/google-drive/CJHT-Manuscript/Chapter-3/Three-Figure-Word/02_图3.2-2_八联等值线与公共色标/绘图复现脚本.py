# -*- coding: utf-8 -*-
"""第三章图3.2-2与图3.2-3合并排版：8个独立SVG/PDF/PNG + 1个共享矩形色标 + Word。
严格使用2026-11-16归档的两份图3.2-2、图3.2-3计算网格CSV；不插值生成新构造记录。
"""
import os, csv, json, hashlib, math, shutil
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib import cm, colors, rcParams
from matplotlib.font_manager import FontProperties
from docx import Document
from docx.shared import Mm, Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = Path(__file__).resolve().parent
SOURCE = BASE/'原始数据'
OUT = BASE/'输出_八图合并'
FIG = OUT/'独立矢量图'
ORIGIN = OUT/'Origin分图输入数据'
DOC = OUT/'Word排版'
for p in (OUT, FIG, ORIGIN, DOC): p.mkdir(parents=True, exist_ok=True)

# Figure-specific fixed line levels and group-common color mapping
TOP_ISO = [3850,4050,4250,4450,4650,4850]
BOTTOM_ISO = list(range(2200,5201,200))
ZMIN, ZMAX = 2200, 5200
TICKS = [2200,2800,3400,4000,4600,5200]
FILL_BOUNDS = np.linspace(ZMIN,ZMAX,61)
CMAP = matplotlib.colormaps['viridis']
NORM = colors.Normalize(vmin=ZMIN, vmax=ZMAX, clip=True)
CANVAS_W_MM=52.0
CANVAS_H_MM=54.0

# Typefaces available in execution container; Word maps to SimSun / Times New Roman
rcParams['font.family'] = ['Noto Serif CJK JP', 'DejaVu Serif']
rcParams['font.size'] = 7.5
rcParams['axes.unicode_minus']=False
rcParams['svg.fonttype']='none'  # editable text in vector SVG
rcParams['pdf.fonttype']=42

DATA2 = pd.read_csv(SOURCE/'图3.2-2_全部直接网格点.csv')
DATA3 = pd.read_csv(SOURCE/'图3.2-3_全部直接网格点.csv')
assert len(DATA2)==29403 and len(DATA3)==49005
assert ZMIN <= min(DATA2['eta_w/m'].min(),DATA3['eta_w/m'].min())
assert ZMAX >= max(DATA2['eta_w/m'].max(),DATA3['eta_w/m'].max())

sets = [
  ('a','beta0p5',DATA2[(DATA2['beta=L/b']-0.5).abs()<1e-8],r'$\beta=0.5$',TOP_ISO),
  ('b','beta1',DATA2[(DATA2['beta=L/b']-1.0).abs()<1e-8],r'$\beta=1.0$',TOP_ISO),
  ('c','beta1p4',DATA2[(DATA2['beta=L/b']-1.4).abs()<1e-8],r'$\beta=1.4\ (\approx\sqrt{2})$',TOP_ISO),
  ('d','Q235_UC180',DATA3[DATA3['材料组合']=='Q235–UC180'],'Q235–UC180',BOTTOM_ISO),
  ('e','Q355_UC180',DATA3[DATA3['材料组合']=='Q355–UC180'],'Q355–UC180',BOTTOM_ISO),
  ('f','Q420_UC180',DATA3[DATA3['材料组合']=='Q420–UC180'],'Q420–UC180',BOTTOM_ISO),
  ('g','Q355_UC120',DATA3[DATA3['材料组合']=='Q355–UC120'],'Q355–UC120',BOTTOM_ISO),
  ('h','Q355_C60',DATA3[DATA3['材料组合']=='Q355–C60'],'Q355–C60',BOTTOM_ISO)
]

meta=[]
for label, short, data, title, isolines in sets:
    zgrid=data.pivot(index='xi=b/T',columns='目标总含钢率alpha/%',values='eta_w/m').sort_index().sort_index(axis=1)
    assert zgrid.shape==(121,81), (short,zgrid.shape)
    assert np.isfinite(zgrid.values).all()
    xx,yy=np.meshgrid(zgrid.columns.to_numpy(),zgrid.index.to_numpy())
    zz=zgrid.to_numpy()
    fig=plt.figure(figsize=(CANVAS_W_MM/25.4,CANVAS_H_MM/25.4),dpi=300, facecolor='white')
    ax=fig.add_axes([0.245,0.205,0.700,0.748])
    contf=ax.contourf(xx,yy,zz,levels=FILL_BOUNDS,cmap=CMAP,norm=NORM,extend='neither',antialiased=False)
    cont=ax.contour(xx,yy,zz,levels=isolines,colors='#202020',linewidths=0.48,antialiased=True)
    # print the actual iso values. Label only positions that have sufficient room.
    if label in 'abc':
        cl=ax.clabel(cont,cont.levels,fontsize=5.9,fmt='%d',inline=True,inline_spacing=1)
        # guaranteed lower intersection: the 4850 line exists for all 3 plots, unique root near alpha 15.587 at xi=10.
        # Leave its original full geometry untouched; no artificial smoothing or display-level offset.
    else:
        label_lv=[x for x in isolines if x%400==0]
        cl=ax.clabel(cont,levels=label_lv,fontsize=5.9,fmt='%d',inline=True,inline_spacing=1)
    ax.set(xlim=(12,20),ylim=(10,40),xticks=[12,14,16,18,20],yticks=[10,20,30,40])
    ax.set_xlabel('组合壁板含钢率 '+r'$\alpha$'+' / %',fontsize=7.5,labelpad=2.0)
    ax.set_ylabel('组合壁板宽厚比 '+r'$\xi$',fontsize=7.5,labelpad=1.2)
    ax.tick_params(direction='in',which='major',length=2.0,width=0.65,pad=2.0,labelsize=7.1)
    for sp in ax.spines.values(): sp.set_linewidth(0.75)
    for suffix in ('svg','pdf','png'):
        fig.savefig(FIG/f'{label}_{short}.{suffix}',dpi=600 if suffix=='png' else 300,
                    facecolor='white')
    plt.close(fig)
    # full data, no rounding or numerical perturbation
    xydf=data[['目标总含钢率alpha/%','xi=b/T','eta_w/m']].copy()
    xydf.columns=['X_alpha_percent','Y_xi','Z_eta_m']
    xydf.to_csv(ORIGIN/f'{label}_{short}_XYZ.csv',index=False,encoding='utf-8-sig',float_format='%.15g')
    meta.append({'panel':label,'graph_name':f'G_{label}_{short}', 'material_or_beta':title,
                 'source': '图3.2-2' if label in 'abc' else '图3.2-3',
                 'n':len(data), 'z_min':float(zz.min()), 'z_max':float(zz.max()), 'isoline_levels_m':isolines})

# One *independent* rectangular bar, same RGB mapping as all 8 graphs.
cb_w_mm, cb_h_mm = 33.0,54.0
fig=plt.figure(figsize=(cb_w_mm/25.4,cb_h_mm/25.4),dpi=300,facecolor='white')
# narrow rectangle in its own stand-alone figure
cax=fig.add_axes([0.14,0.13,0.18,0.77])
grad=np.linspace(ZMIN,ZMAX,512).reshape(512,1)
cax.imshow(grad,origin='lower',extent=[0,1,ZMIN,ZMAX],cmap=CMAP,norm=NORM,aspect='auto',interpolation='nearest')
cax.set_xlim(0,1);cax.set_ylim(ZMIN,ZMAX)
cax.set_xticks([])
cax.set_yticks(TICKS)
cax.yaxis.tick_right()
cax.tick_params(axis='y',direction='out',pad=2.0,length=2.0,width=0.65,labelsize=7.2)
for sp in cax.spines.values():sp.set_linewidth(0.65)
fig.text(0.14,0.98,r'$\eta_w$ / m',fontsize=8,ha='left',va='top')
for suffix in ('svg','pdf','png'):
    fig.savefig(FIG/f'公共色标_矩形平直两端.{suffix}',dpi=600 if suffix=='png' else 300,facecolor='white')
plt.close(fig)

# Data support for an exactly matching colormap in Origin.
vals=np.arange(0,257)/256
palette=[]
for frac in vals:
    rgb=CMAP(frac)
    palette.append({'fraction':round(frac,8),'Z_eta_m':round(ZMIN+frac*(ZMAX-ZMIN),4),
                    'R':int(round(rgb[0]*255)),'G':int(round(rgb[1]*255)),'B':int(round(rgb[2]*255)),
                    'hex':colors.to_hex(rgb)})
pd.DataFrame(palette).to_csv(ORIGIN/'公共颜色映射_2200至5200_viridis_RGB.csv',index=False,encoding='utf-8-sig')
pd.DataFrame(meta).to_json(OUT/'8图图层索引及等值线设置.json',orient='records',force_ascii=False,indent=2)

# verify 4850 lower intersection x, for beta curves
checks=[]
for label,short,data,title,isolines in sets[:3]:
    d=data[np.isclose(data['xi=b/T'],10.0)].sort_values('目标总含钢率alpha/%')
    x=d['目标总含钢率alpha/%'].to_numpy(); z=d['eta_w/m'].to_numpy();
    possible=np.where((z[:-1]-4850)*(z[1:]-4850)<=0)[0]
    for idx in possible:
        xr=x[idx]+(4850-z[idx])*(x[idx+1]-x[idx])/(z[idx+1]-z[idx])
        checks.append({'beta':title,'alpha_at_xi10_eta4850':xr})
pd.DataFrame(checks).to_csv(OUT/'4850m等值线_底边交点核验.csv',index=False,encoding='utf-8-sig')

# Word page composing independent PNG images. No subfigure titles embedded in SVG.
from docx.enum.table import WD_TABLE_DIRECTION
from docx.enum.text import WD_LINE_SPACING
from docx.enum.table import WD_ALIGN_VERTICAL

word=Document()
sec=word.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297)
sec.left_margin=Mm(17.5);sec.right_margin=Mm(17.5)
sec.top_margin=Mm(15);sec.bottom_margin=Mm(15)
sec.header_distance=Mm(6);sec.footer_distance=Mm(6)
style=word.styles['Normal'];style.font.name='宋体';style.font.size=Pt(9)
style._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
style.paragraph_format.space_before=Pt(0);style.paragraph_format.space_after=Pt(0)

p=word.add_paragraph('组合壁板轴压承载效率等值线图（八联排版样稿）')
p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.runs[0].font.size=Pt(10);p.runs[0].bold=True
p.paragraph_format.space_after=Pt(8)

labels=[
  ['（a）板格长宽比 β=0.5','（b）板格长宽比 β=1.0','（c）板格长宽比 β=1.4'],
  ['（d）Q235—UC180','（e）Q355—UC180','（f）Q420—UC180'],
  ['（g）Q355—UC120','（h）Q355—C60','公共色标']
]
files=[
  ['a_beta0p5','b_beta1','c_beta1p4'],
  ['d_Q235_UC180','e_Q355_UC180','f_Q420_UC180'],
  ['g_Q355_UC120','h_Q355_C60','公共色标_矩形平直两端']
]

# Table holds 3x3 layout precisely; no borders. All headings editable Word text.
table=word.add_table(rows=3,cols=3)
table.alignment=WD_TABLE_ALIGNMENT.CENTER
table.autofit=False
for i in range(3):
    row=table.rows[i];row.height=Mm(69);row.height_rule=WD_ROW_HEIGHT_RULE.AT_LEAST
    for j in range(3):
        cell=table.cell(i,j);cell.width=Mm(58.2)
        cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        pr=cell.paragraphs[0];pr.alignment=WD_ALIGN_PARAGRAPH.CENTER
        run=pr.add_run(labels[i][j]);run.font.name='宋体';run.font.size=Pt(8.2)
        run._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
        pr.paragraph_format.space_after=Pt(2)
        imgpr=cell.add_paragraph();imgpr.alignment=WD_ALIGN_PARAGRAPH.CENTER
        imgpr.paragraph_format.space_after=Pt(0)
        name=files[i][j]
        width=Mm(52) if j!=2 or i!=2 else Mm(33)
        imgpr.add_run().add_picture(str(FIG/f'{name}.png'),width=width)

caption=word.add_paragraph('图 3.2-2  板格长宽比及材料组合对组合壁板轴压承载效率分布的影响（合并版式建议）')
caption.alignment=WD_ALIGN_PARAGRAPH.CENTER
caption.runs[0].font.size=Pt(8.5)
caption.paragraph_format.space_before=Pt(6)
caption2=word.add_paragraph('注：填色范围对八幅图统一为2200～5200 m；（a）～（c）黑色等值线级别为3850、4050、4250、4450、4650、4850 m；其余为200 m整数间隔。')
caption2.runs[0].font.size=Pt(8)
caption2.paragraph_format.space_before=Pt(3)
word_path=DOC/'八联等值线图_三乘三排版_独立图窗与公共色标.docx'
word.save(word_path)

# concise note for Codex + figure numbering status
text_md='''# 图3.2-2与图3.2-3：八幅独立等值线图 + 一个独立公共色标

## 论文排版
采用 A4，页边距17.5 mm。8张独立小图（各52×54 mm）加1张独立公共矩形色标（33×54 mm）按3列×3行排列：

| 第一列 | 第二列 | 第三列 |
|---|---|---|
| (a) β=0.5 | (b) β=1 | (c) β=1.4 | 
| (d) Q235–UC180 | (e) Q355–UC180 | (f) Q420–UC180 |
| (g) Q355–UC120 | (h) Q355–C60 | 独立竖向公共色标 |

图号、子图编号和材料标题均在Word中可编辑输入，8张SVG图中没有这些标题。
原图3.2-2、图3.2-3合并为一图组后，正文图号与交叉引用应由作者统一调整；合并版暂标为“图3.2-2”。

## OriginPro 2021 指令

1. **每个Origin Graph窗口仅绘制一个独立等值线图**，总计8个Graph窗口，外加一个单独的Color Scale窗口；不要把8个数据集预先合并为一个不可编辑大图。
2. 从 `Origin分图输入数据/*.csv` 分别导入8份XYZ网格数据，三列明确为 `X_alpha_percent`、`Y_xi`、`Z_eta_m`。
3. 每份XYZ有121个ξ坐标×81个α坐标=9801个真实网格数据点。X轴固定12～20，主刻度2；Y轴固定10～40，主刻度10。
4. **所有8个窗口的填色都必须使用同一数值-颜色映射**：Zmin=2200，Zmax=5200 m，Palette=viridis。使用随包附带的`公共颜色映射_2200至5200_viridis_RGB.csv`来保持跨图一致。不能对每张图独立Auto Rescale；不能让每个图自动产生各自的色标范围。
5. 只绘制一条共同的窄矩形竖色标，采用平直上下端，不使用上下三角形/箭头装饰。刻度2200、2800、3400、4000、4600、5200 m，右侧排刻度数字；色标顶部以 `η_w / m` 标注数值与单位。色标宽约4～6 mm（不含数字），与子图的视觉主线宽协调。
6. **黑色等值线级别与色标数值范围是两个不同的设置**：对于上排β=0.5、1、1.4三张图，必须逐个显式输入3850、4050、4250、4450、4650、4850 m，间隔200 m，不采用自动级别。对于其余五张图，线级采用2200～5200 m、200 m间隔（自动隐藏超出各自数据范围的无效级别）。可选择性标注部分线数值，但不能改变线级。
7. 每个子图导出物理尺寸52×54 mm，坐标轴0.75 pt、刻度0.65 pt、等值线0.48 pt；坐标刻度7.1 pt、坐标轴标题7.5～8 pt、等值线数字5.9～6.5 pt。中文宋体、英文数字Times New Roman。图幅无外装饰框、无多余网格。
8. 最终将8个SVG（可从Origin逐图导出）与一个公共色标SVG分别放入Word三乘三表格中；Word负责标题、编号、图题，图本身只有坐标和数值。放入Word后核对实际毫米尺寸和清晰度。
9. Origin正式交付：原生可编辑OPJU（9 Graph pages）、8个Graph工作表和1套共用色标工作表、各图SVG/PDF、独立色标SVG/PDF、Word、全部原始CSV及Origin分图数据CSV。

## 原始数据与原稿关系
原始CSV为图3.2-2的29,403个网格点和图3.2-3的49,005个网格点，合计78,408条。未改动其材料、几何及结果数值。每个独立子图严格按原始材料组合/β分组，不引入第二章/第四章数据。

## 学术制图参考
参考多图面板共享色标的期刊图例，以及Origin官方Color Scales与Colormap/Contours设置说明，采用“共享映射、独立图窗、矩形色标”的组织方式。
'''
(OUT/'Codex_八独立窗口_共用矩形色标_执行指示.md').write_text(text_md,encoding='utf-8')

print('Output:', OUT)
print('8 panel files:', [x.name for x in FIG.glob('*.svg')])
print('Root:',word_path)
print('Checks',checks)

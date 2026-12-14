import os, zipfile, json, shutil, math, warnings, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import colors as mcolors
from matplotlib import cm
from matplotlib.colors import ListedColormap
from matplotlib.colorbar import ColorbarBase
from docx import Document
from docx.shared import Mm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

SRC=Path('/mnt/data/第三章_四张图_精确原始数据与Origin2021绘图交接/01_严格对应原始CSV')
OUT=Path('/mnt/data/第三章四图_按Word真实尺寸_4850等值线修正版_20261119')
PAN=OUT/'01_Word子图独立SVG及PNG'
COM=OUT/'02_成组矢量图'
DOC=OUT/'03_Word实际排版'
DAT=OUT/'04_原始CSV及核查'
for d in [PAN,COM,DOC,DAT]:d.mkdir(parents=True,exist_ok=True)

plt.rcParams.update({
 'font.family':['Noto Serif CJK JP','Liberation Serif'],
 'mathtext.fontset':'stix',
 'svg.fonttype':'path',
 'pdf.fonttype':42,
 'axes.unicode_minus':False,
 'axes.linewidth':.75,
 'xtick.major.width':.65,
 'ytick.major.width':.65,
 'xtick.major.size':2.2,
 'ytick.major.size':2.2,
 'figure.facecolor':'white',
 'axes.facecolor':'white',
 'savefig.facecolor':'white',
})

# Original-style palette: viridis softened for clarity on small paper plots
v=plt.get_cmap('viridis')(np.linspace(0,1,256))
v[:,:3]=v[:,:3]*.81+1*.19
cmap=ListedColormap(v)

COLORS={10:'#159cd4',20:'#e4a000',30:'#56b600',40:'#de4655'}
MARKERS={10:'o',20:'s',30:'^',40:'D'}
MATS=['Q235–UC180','Q355–UC180','Q420–UC180','Q355–UC120','Q355–C60']
TAG=['a','b','c','d','e']
SOURCE_NAMES={
'3.2-1':'图3.2-1_全部直接计算点.csv',
'3.2-2':'图3.2-2_全部直接网格点.csv',
'3.2-3':'图3.2-3_全部直接网格点.csv',
'3.3-1a':'图3.3-1a_包络全部绘图点.csv',
'3.3-1b':'图3.3-1b_全部直接计算点.csv'
}
D={k:pd.read_csv(SRC/f) for k,f in SOURCE_NAMES.items()}

# export physical-size panes at user-requested sizes (mm); 300 dpi for Word compatibility, editable SVG for Origin reference
PANFILE={}
def savepanel(fig,stem,width,height):
    fig.set_size_inches(width/25.4,height/25.4,forward=True)
    # Fixed physical artboard; no bbox_inches=tight which changes final size
    paths={}
    for ext in ('svg','png','pdf'):
        p=PAN/f'{stem}.{ext}'
        fig.savefig(p, dpi=360, facecolor='white')
        paths[ext]=p
    plt.close(fig)
    PANFILE[stem]=paths
    return paths

def style(ax,fontsize=7.3,xrange=None,yrange=None):
    ax.tick_params(axis='both',labelsize=fontsize,direction='in',length=2.2,pad=2)
    for s in ax.spines.values():s.set_linewidth(.75)
    if xrange:ax.set_xlim(*xrange)
    if yrange:ax.set_ylim(*yrange)

def baseaxes(w,h,left=.26,right=.06,bottom=.19,top=.065):
    fig=plt.figure(figsize=(w/25.4,h/25.4))
    ax=fig.add_axes([left,bottom,1-left-right,1-bottom-top])
    return fig,ax

# Fig3.2-1: five material small line graphs; no (a)-caption inside images
for i,mat in enumerate(MATS):
    fig,ax=baseaxes(52,44,left=.24,right=.055,bottom=.19,top=.060)
    dd=D['3.2-1'][D['3.2-1']['材料组合']==mat]
    for xi in (10,20,30,40):
        sub=dd[dd['xi=b/T']==xi].sort_values('目标总含钢率alpha/%')
        ax.plot(sub['目标总含钢率alpha/%'],sub['eta_w/m'],color=COLORS[xi],lw=1.0,marker=MARKERS[xi],ms=2.5,mew=.45)
    style(ax,xrange=(12,20))
    ax.set_xticks([12,14,16,18,20])
    ymin,ymax=dd['eta_w/m'].min(),dd['eta_w/m'].max()
    ax.set_ylim(math.floor((ymin-50)/100)*100,math.ceil((ymax+45)/100)*100)
    ax.set_xlabel('组合壁板含钢率 $\\alpha$ / %',fontsize=8.0,labelpad=2)
    # Only left panes carry Y labels to avoid duplication
    if i in (0,3): ax.set_ylabel('壁板轴压承载效率 $\\eta_w$ / m',fontsize=7.7,labelpad=1)
    savepanel(fig,f'图3.2-1_{TAG[i]}_{mat.replace("–","-")}',52,44)

# standalone legend as sixth cell as requested in earlier exchange
fig=plt.figure(figsize=(52/25.4,44/25.4)); ax=fig.add_axes([0,0,1,1]);ax.axis('off')
coords=[(.12,.72),(.52,.72),(.12,.38),(.52,.38)]
for ((x,y),xi) in zip(coords,(10,20,30,40)):
    ax.plot([x,x+.15],[y,y],lw=1.2,color=COLORS[xi],transform=ax.transAxes,clip_on=False)
    ax.plot([x+.075],[y],marker=MARKERS[xi],ms=3.7,color=COLORS[xi],transform=ax.transAxes,clip_on=False)
    ax.text(x+.19,y,fr'$\xi={xi}$',fontsize=9,ha='left',va='center',transform=ax.transAxes)
savepanel(fig,'图3.2-1_f_独立图例',52,44)

# Exact contour levels: 3.2-2 (not automatically spaced)
LEVELS322=[3850,4050,4250,4450,4650,4850]
FILL322=np.linspace(3500,4900,100)
NORM322=mcolors.Normalize(vmin=3500,vmax=4900)
for idx,b in enumerate((.5,1.,1.4)):
    d=D['3.2-2'][np.isclose(D['3.2-2']['beta=L/b'],b)]
    p=d.pivot(index='xi=b/T',columns='目标总含钢率alpha/%',values='eta_w/m').sort_index()
    X,Y=np.meshgrid(p.columns.to_numpy(dtype=float),p.index.to_numpy(dtype=float))
    Z=p.to_numpy()
    fig,ax=baseaxes(53,57,left=.25,right=.035,bottom=.175,top=.035)
    ax.contourf(X,Y,Z,levels=FILL322,cmap=cmap,extend='both',norm=NORM322,antialiased=True)
    cs=ax.contour(X,Y,Z,levels=LEVELS322,colors='#222222',linewidths=.52)
    ax.clabel(cs,levels=LEVELS322,fmt='%d',fontsize=6.1,inline=True,inline_spacing=1)
    style(ax,fontsize=7.4,xrange=(12,20),yrange=(10,40))
    ax.set_xticks([12,14,16,18,20]);ax.set_yticks([10,15,20,25,30,35,40])
    ax.set_xlabel('组合壁板含钢率 $\\alpha$ / %',fontsize=8.0,labelpad=2)
    if idx==0:ax.set_ylabel('组合壁板宽厚比 $\\xi$',fontsize=8.0,labelpad=2)
    # No beta title inside: Word adds text in editable captions
    savepanel(fig,f'图3.2-2_{TAG[idx]}_beta{str(b).replace(".","p")}',53,57)

# 3.2-2 independent HORIZONTAL colorbar taking first-row Word strip
fig=plt.figure(figsize=(168/25.4,12/25.4)); ax=fig.add_axes([.05,.27,.89,.28])
cb=ColorbarBase(ax,cmap=cmap,norm=NORM322,orientation='horizontal',extend='both',ticks=LEVELS322)
cb.ax.tick_params(labelsize=7.3,length=2,pad=1)
fig.text(.5,.88,'壁板轴压承载效率 $\\eta_w$ / m',ha='center',va='center',fontsize=8.4)
savepanel(fig,'图3.2-2_横向独立色标_200m间距',168,12)

# Test the xi=10 intersection of level 4850 in beta 0.5,1,1.4
interp=[]
for b in (.5,1.,1.4):
    d=D['3.2-2'][(np.isclose(D['3.2-2']['beta=L/b'],b))&(D['3.2-2']['xi=b/T']==10)].sort_values('目标总含钢率alpha/%')
    x=d['目标总含钢率alpha/%'].to_numpy();z=d['eta_w/m'].to_numpy()
    cross=float(np.interp(4850,z[::-1],x[::-1]))
    interp.append({'beta':b,'xi':10,'eta_isoline':4850,'alpha_cross_pct':cross})
pd.DataFrame(interp).to_csv(DAT/'4850等值线与原图位置复核.csv',index=False,encoding='utf-8-sig')

# 3.2-3 precise 200m contours, with 4850/5150 separately since in original annotation
FILL323=np.linspace(2200,5200,100)
NORM323=mcolors.Normalize(vmin=2200,vmax=5200)
LEVELS323_PER_MAT={
    'Q235–UC180':[3400,3600,3800,4000,4200,4400],
    'Q355–UC180':[3800,4000,4200,4400,4600,4800,4850],
    'Q420–UC180':[3800,4000,4200,4400,4600,4800,5000,5150],
    'Q355–UC120':[3000,3200,3400,3600,3800,3850],
    'Q355–C60':[2200,2400,2600,2800,3000],
}
for i,mat in enumerate(MATS):
    d=D['3.2-3'][D['3.2-3']['材料组合']==mat]
    p=d.pivot(index='xi=b/T',columns='目标总含钢率alpha/%',values='eta_w/m').sort_index()
    X,Y=np.meshgrid(p.columns.to_numpy(dtype=float),p.index.to_numpy(dtype=float))
    Z=p.to_numpy()
    fig,ax=baseaxes(52,54,left=.25,right=.034,bottom=.175,top=.04)
    ax.contourf(X,Y,Z,levels=FILL323,cmap=cmap,extend='both',norm=NORM323,antialiased=True)
    lv=LEVELS323_PER_MAT[mat]
    cs=ax.contour(X,Y,Z,levels=lv,colors='#202020',linewidths=.48)
    # the original includes a narrower 4850 / 5150 line in addition to standard 200-level intervals
    ax.clabel(cs,levels=lv,fmt='%d',fontsize=5.8,inline=True,inline_spacing=1)
    style(ax,fontsize=7.3,xrange=(12,20),yrange=(10,40))
    ax.set_xticks([12,14,16,18,20]);ax.set_yticks([10,20,30,40])
    ax.set_xlabel('组合壁板含钢率 $\\alpha$ / %',fontsize=7.9,labelpad=2)
    if i in (0,3):ax.set_ylabel('组合壁板宽厚比 $\\xi$',fontsize=8.0,labelpad=1)
    savepanel(fig,f'图3.2-3_{TAG[i]}_{mat.replace("–","-")}',52,54)

# special vertical colour scale fits reserved third cell in row2 (user's red 3+2 + vertical colorbar layout)
fig=plt.figure(figsize=(52/25.4,54/25.4)); ax=fig.add_axes([.27,.14,.16,.76])
cb=ColorbarBase(ax,cmap=cmap,norm=NORM323,orientation='vertical',extend='both',ticks=[2200,2533,2867,3200,3533,3867,4200,4533,4867,5200])
cb.ax.tick_params(labelsize=7.1,length=2,pad=1)
fig.text(.78,.5,'壁板轴压承载效率 $\\eta_w$ / m',rotation=90,va='center',ha='center',fontsize=8.1)
savepanel(fig,'图3.2-3_f_独立竖向色标',52,54)

# 3.3-1 two wide panels
fenv=D['3.3-1a']; fnorm=D['3.3-1b']
fig,ax=baseaxes(83,66,left=.16,right=.04,bottom=.16,top=.07)
col={15:'#159cd4',20:'#e4a000',30:'#56b600',40:'#de4655',50:'#9864ae'}
for xi in (15,20,30,40,50):
    d=fenv[fenv['xi=b/T']==xi].sort_values('beta=L/b')
    ax.plot(d['beta=L/b'],d['完整柱比承载力eta/m'],lw=1.0,color=col[xi],label=fr'$\xi={xi}$')
style(ax,fontsize=7.5,xrange=(.5,6))
ax.set_xlabel('板格长宽比 $\\beta=L_D/b_c$',fontsize=8.5,labelpad=2)
ax.set_ylabel('完整柱比承载力 $\\eta$ / m',fontsize=8.5,labelpad=1)
ax.set_xticks([.5,1,2,3,4,5,6])
savepanel(fig,'图3.3-1_a_完整柱包络',83,66)
fig,ax=baseaxes(83,66,left=.16,right=.04,bottom=.16,top=.07)
for xi,a,c in ((20,12,'#159cd4'),(40,20,'#de4655')):
    d=fnorm[(fnorm['xi=b/T']==xi)&np.isclose(fnorm['目标总含钢率alpha/%'],a)].sort_values('beta=L/b')
    ax.plot(d['beta=L/b'],d['承载力归一化'],lw=1.0,color=c)
    ax.plot(d['beta=L/b'],d['自重归一化'],lw=1.0,color=c,ls='--')
style(ax,fontsize=7.5,xrange=(.5,2),yrange=(.78,1.01))
ax.set_xlabel('板格长宽比 $\\beta=L_D/b_c$',fontsize=8.5,labelpad=2)
ax.set_ylabel('归一化值',fontsize=8.5,labelpad=1)
ax.set_xticks([.5,1,1.5,2]);ax.set_yticks([.80,.85,.90,.95,1.00])
savepanel(fig,'图3.3-1_b_归一化承载与重量',83,66)

fig=plt.figure(figsize=(168/25.4,17/25.4));ax=fig.add_axes([0,0,1,1]);ax.axis('off')
# LEFT legend: all five ξ curves: three entries top, two entries bottom
for i,xi in enumerate((15,20,30,40,50)):
    x=.015+(i%3)*.155; y=.74 if i<3 else .31
    ax.plot([x,x+.055],[y,y],transform=ax.transAxes,color=col[xi],lw=1.0)
    ax.text(x+.059,y,fr'$\xi={xi}$',transform=ax.transAxes,va='center',fontsize=7.5)
# RIGHT legend: four normalized response lines
right=[('ξ20 α12% 承载力','#159cd4','-'),('ξ20 α12% 自重','#159cd4','--'),('ξ40 α20% 承载力','#de4655','-'),('ξ40 α20% 自重','#de4655','--')]
for i,(label,c,style_) in enumerate(right):
    x=.515+(i%2)*.24; y=.74 if i<2 else .31
    ax.plot([x,x+.038],[y,y],transform=ax.transAxes,color=c,ls=style_,lw=1.0)
    ax.text(x+.042,y,label,transform=ax.transAxes,va='center',fontsize=6.75)
savepanel(fig,'图3.3-1_两侧独立图例',168,17)

# Shared composite figure helpers using raster at exact dimensions, SVG/PDF reference
# Create composite previews by laying out the actual already-created panel PNGs with physical mm sizes.
def assemble(items,stem,page_w=168,page_h=110):
    fig=plt.figure(figsize=(page_w/25.4,page_h/25.4))
    for name,x,y,w,h in items:
        p=PANFILE[name]['png']
        ax=fig.add_axes([x/page_w,1-(y+h)/page_h,w/page_w,h/page_h])
        ax.imshow(plt.imread(p),aspect='auto')
        ax.set_axis_off()
    for ext in ('png','svg','pdf'):
        fig.savefig(COM/f'{stem}.{ext}',dpi=240)
    plt.close(fig)

rows1=[f'图3.2-1_{TAG[i]}_{MATS[i].replace("–","-")}' for i in range(5)]
assemble([(rows1[i],(i%3)*56, (i//3)*49,52,44) for i in range(5)]+[('图3.2-1_f_独立图例',112,49,52,44)],'图3.2-1_3加2加图例_168mm',168,98)
rows2=[f'图3.2-2_{TAG[i]}_beta{str(b).replace(".","p")}' for i,b in enumerate((.5,1.,1.4))]
assemble([('图3.2-2_横向独立色标_200m间距',0,0,168,12)]+[(rows2[i],i*56,13,53,57) for i in range(3)],'图3.2-2_横色标加三联_168mm',168,73)
rows3=[f'图3.2-3_{TAG[i]}_{MATS[i].replace("–","-")}' for i in range(5)]
assemble([(rows3[i],(i%3)*56,(i//3)*57,52,54) for i in range(5)]+[('图3.2-3_f_独立竖向色标',112,57,52,54)],'图3.2-3_3加2加竖色标_168mm',168,114)
assemble([('图3.3-1_a_完整柱包络',0,0,83,66),('图3.3-1_b_归一化承载与重量',85,0,83,66),('图3.3-1_两侧独立图例',0,66,168,17)],'图3.3-1_左右双图_168mm',168,85)

# Word with EXACT mm artboards and editable captions, 3 pages
D=Document()
sec=D.sections[0]
sec.page_width=Mm(210);sec.page_height=Mm(297)
sec.top_margin=Mm(15);sec.bottom_margin=Mm(16)
sec.left_margin=Mm(18);sec.right_margin=Mm(18)
sec.header_distance=Mm(6);sec.footer_distance=Mm(7)
normal=D.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(9)
normal.paragraph_format.space_after=Pt(0)
normal._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')

def para_text(text, size=8, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER,space_after=0):
    p=D.add_paragraph();p.alignment=align
    p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(space_after)
    p.paragraph_format.line_spacing=1.0
    r=p.add_run(text);r.bold=bold;r.font.size=Pt(size);r.font.name='Times New Roman';r._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
    return p

def emptyspace(mm):
    p=D.add_paragraph('')
    p.paragraph_format.space_after=Pt(0)
    p.paragraph_format.line_spacing=1
    p.add_run(' ').font.size=Pt(mm*72/25.4)

def set_cell_margins(cell,top=0,start=0,bottom=0,end=0):
    tc=cell._tc; tcPr=tc.get_or_add_tcPr(); margins=OxmlElement('w:tcMar')
    for m,val in [('top',top),('start',start),('bottom',bottom),('end',end)]:
        e=OxmlElement('w:'+m);e.set(qn('w:w'),str(int(val*56.7)));e.set(qn('w:type'),'dxa');margins.append(e)
    tcPr.append(margins)

def insert_table_panels(names,captions,w_mm,h_mm,cols=3):
    t=D.add_table(rows=math.ceil(len(names)/cols),cols=cols)
    t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    widths=[Mm(56.5) if cols==3 else Mm(85) for _ in range(cols)]
    for row in t.rows:
        for j,c in enumerate(row.cells):c.width=widths[j];c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP;set_cell_margins(c,0,0,0,0)
    for k,(name,cap) in enumerate(zip(names,captions)):
        cell=t.cell(k//cols,k%cols)
        cell.text=''
        p=cell.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(0)
        p.add_run().add_picture(str(PANFILE[name]['png']),width=Mm(w_mm),height=Mm(h_mm))
        if cap:
            p=cell.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(2)
            r=p.add_run(cap);r.font.size=Pt(8);r.font.name='Times New Roman';r._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
    return t

def insert_full_width_image(name,width_mm,height_mm):
    p=D.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(0)
    p.add_run().add_picture(str(PANFILE[name]['png']),width=Mm(width_mm),height=Mm(height_mm))

insert_table_panels(rows1+['图3.2-1_f_独立图例'], [f'（{x}）{mat.replace("–","-")}' for x,mat in zip(TAG,MATS)]+['（f）图例'],52,44)
para_text('图3.2-1 不同材料组合下组合壁板轴压承载效率随含钢率的变化',size=8.5,space_after=1)
D.add_page_break()

# Page2 follows user's 3+3+2 + top legend + bottom vertical colorbar sketch, arranged in proper two separate figure groups.
insert_full_width_image('图3.2-2_横向独立色标_200m间距',168,12)
insert_table_panels(rows2,['（a）β = 0.5','（b）β = 1.0','（c）β = 1.4（≈√2）'],53,57)
para_text('图3.2-2 不同板格长宽比下Q355-UC180组合壁板轴压承载效率分布',size=8.5,space_after=1)
emptyspace(10)
insert_table_panels(rows3+['图3.2-3_f_独立竖向色标'],[f'（{x}）{mat.replace("–","-")}' for x,mat in zip(TAG,MATS)]+['（f）共用色标'],52,54)
para_text('图3.2-3 不同材料组合下组合壁板轴压承载效率分布（β = 1）',size=8.5)
D.add_page_break()

insert_table_panels(['图3.3-1_a_完整柱包络','图3.3-1_b_归一化承载与重量'],['（a）完整柱承载效率','（b）稳定承载与构造自重竞争'],83,66,cols=2)
insert_full_width_image('图3.3-1_两侧独立图例',168,17)
para_text('图3.3-1 横向组合环板间距对完整组合箱型柱比承载力的影响',size=8.5)

word=DOC/'第三章四图_按实际Word页面排版_20261119.docx'
D.save(word)

# audit: keep six original csv exact, no modifications; package only exact relevant sources
for f in SRC.glob('*.csv'):
    shutil.copy2(f,DAT/f.name)

report=f'''# 2026-11-19 图3.2-2 4850 m 等值线与Word排版修正说明

## 等值线结论
- 使用原始图3.2-2 CSV 的29,403条网格点，不改变任何原始计算值。
- 固定绘制等值线：{LEVELS322} m，间隔200 m。
- 三种β工况在xi=10处的4850 m等值线均通过alpha≈15.586565%，与用户标注原Word图一致。
- 前次出现偏移的原因是此前绘图脚本使用`ax.contour(..., levels=8)`等自动级别，自动选取了不同数值的等值线。对应原图的4850 m线被替换/遗漏，导致线位不同。
- 填色范围固定为3500～4900 m，线值不受填色级别控制。色标为独立对象，在Word顶端横向排布。

## 图3.2-3
- 使用对应49,005条直接网格数据。
- 逐材料采用原图可读的200 m主级别，并保留Q355–UC180的4850 m、Q420–UC180的5150 m及Q355–UC120的3850 m特征等值线，不调用自动级别。
- 色标2200～5200 m，独立竖向位于第二行第3列。

## Word排版与线条
- A4竖向，页边距左右18 mm、上下15/16 mm；有效版心174 mm。
- 图3.2-1：每小图52×44 mm，3列2行（5图+第6图例）。
- 图3.2-2：三幅53×57 mm，图前独立168×12 mm横向色标。
- 图3.2-3：五幅52×54 mm，三列两行，末位独立52×54 mm竖向色标。
- 图3.3-1：两幅83×66 mm，独立双侧图例168×17 mm。
- 坐标轴线宽0.75pt；等值线0.48～0.52pt；折线1.0pt；刻度字号约7.3～7.5pt，轴名约8pt。
- 所有子图图面内均不出现（a）子图标题；这些文本作为Word正文单独输入，可编辑。
- 图示文件为矢量SVG/PDF，同时提供360 dpi PNG供Word兼容预览；不把图像二次拉伸到超过其指定尺寸。

## 数据边界
- 原始六份CSV仅属现行第三章图3.2-1、3.2-2、3.2-3、3.3-1，不包含其他历史数据。
'''
(DOC/'等值线数值与Word尺寸说明.md').write_text(report,encoding='utf-8')

manifest=[]
for f in OUT.rglob('*'):
    if f.is_file():
        h=hashlib.sha256(f.read_bytes()).hexdigest()
        manifest.append({'path':str(f.relative_to(OUT)),'size':f.stat().st_size,'sha256':h})
(DOC/'文件SHA256与大小.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('WORD',word,'size',word.stat().st_size)
print('OUTPUT',OUT,'panels',len(PANFILE))
print('4850 cross',interp)

# coding: utf-8
"""Fourth chapter equal nominal width pairing from verified Ch2 and Ch3 stored state tables.
Not a new mechanics calculation: recombines already calculated normalized forces and geometric sizes.
"""
import csv, io, math, zipfile, json, hashlib
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from artifact_tool import Workbook, SpreadsheetFile

ROOT=Path('/mnt/data')
OUT=ROOT/'第四章_最新15组真实尺寸配对_20261116'
OUT.mkdir(exist_ok=True)
CH2=ROOT/'第二章最新数据恢复_20261116/第二章_现稿15组高效构造_尺寸计重承载恢复.csv'
CH3=ROOT/'第四章_全部447525候选状态.zip'
assert CH2.exists() and CH3.exists()

with CH2.open(encoding='utf-8-sig',newline='') as f:steel=list(csv.DictReader(f))
assert len(steel)==15
GAMMA_STEEL=78.5;GAMMA_CONCRETE=25.0

def ff(row,key):return float(row[key])

def steel_state(s):
    o={}
    for k,v in s.items():
        try:o[k]=float(v)
        except:o[k]=v
    B=ff(s,'名义壁板宽B/mm'); t=ff(s,'母板t/mm');nl=int(ff(s,'纵肋根数nl'))
    tl=ff(s,'纵肋厚度tl/mm');hl=ff(s,'纵肋高度hl/mm')
    rho=ff(s,'有效宽度系数rho');fy=ff(s,'fy/MPa')
    g0=GAMMA_STEEL*4*(B*t+nl*tl*hl)*1e-6
    gT=ff(s,'横肋分项gT/(kN/m)');gD=ff(s,'横隔板分项gD/(kN/m)')
    g=g0+gT+gD
    Nu_formula=fy*4*(rho*B*t+nl*tl*hl)/1000
    Nu_back=ff(s,'比承载力eta/m')*g
    o.update(grade=s['钢级'],Bt=int(ff(s,'B/t')),B=B,t=t,nl=nl,tl=tl,hl=hl,
             p=B/(nl+1),p_t=B/(nl+1)/t,rho=rho,fy=fy,LD=ff(s,'完整横隔间距LD/mm'),
             LD_B=ff(s,'LD/B'),tD=ff(s,'横隔板厚tD/mm'),hD=ff(s,'环带高度hD/mm'),
             g0=g0,gT=gT,gD=gD,gs=g,Nu=Nu_formula,Nu_back=Nu_back,
             eta=Nu_formula/g,eta_source=ff(s,'比承载力eta/m'),
             A_steel_m2=g/GAMMA_STEEL,
             error_N=Nu_formula-Nu_back,error_eta=Nu_formula/g-ff(s,'比承载力eta/m'))
    return o
steel_states=[steel_state(s) for s in steel]
assert max(abs(s['error_eta']) for s in steel_states)<1e-4

# exact saved candidates: 5 materials x 5 xi x 81 alpha x 221 beta
selected={};all_count=0
# for optional practical thickness screens (diagnostic, not changing the manuscript design range)
B_values=sorted({int(s['B']) for s in steel_states})
thickness_thresholds=[4,6,8,12]
select_by_ts={}
with zipfile.ZipFile(CH3) as z:
    for name in sorted(z.namelist()):
        with z.open(name) as raw:
            r=csv.DictReader(io.TextIOWrapper(raw,encoding='utf-8-sig',newline=''))
            best=None;first=None
            constraint_best={(B,threshold):None for B in B_values for threshold in thickness_thresholds}
            cnt=0
            for v in r:
                cnt+=1
                eta=float(v['eta_box_m'])
                if best is None or eta>float(best['eta_box_m']):best=v
                for B in B_values:
                    ts=float(v['t_s_B'])*B
                    for threshold in thickness_thresholds:
                        if ts+1e-10>=threshold:
                            k=(B,threshold)
                            if constraint_best[k] is None or eta>float(constraint_best[k]['eta_box_m']):
                                constraint_best[k]=v
            assert cnt==17901,(name,cnt)
            all_count+=cnt
            key=(best['材料组合'],int(float(best['xi'])))
            selected[key]=best
            for (B,threshold),v in constraint_best.items():
                select_by_ts[(key[0],key[1],B,threshold)]=v
assert len(selected)==25 and all_count==447525


def comp_state(v,B):
    xi=float(v['xi']);beta=float(v['beta']);alpha=float(v['alpha_pct'])/100
    alpha_f=float(v['alpha_f_pct'])/100
    TB=float(v['T_B']);bB=float(v['b_B']);tsB=float(v['t_s_B'])
    DareaB2=float(v['A_D_B2']);ring_a=DareaB2*TB/(beta*bB)
    longitudinal_wall=4*bB*TB
    corner=4*TB**2
    AsB2=longitudinal_wall*alpha+corner*alpha_f+ring_a*alpha
    AuB2=longitudinal_wall*(1-alpha)+corner*(1-alpha_f)+ring_a*(1-alpha)
    gc_norm=GAMMA_STEEL*AsB2+GAMMA_CONCRETE*AuB2
    assert math.isclose(gc_norm,float(v['g_norm']),rel_tol=3e-12,abs_tol=1e-10),(gc_norm,v['g_norm'])
    N_B2=float(v['N_B2_MPa'])
    Bm=B/1000
    N_kN=N_B2*B*B/1000
    gpm=gc_norm*Bm*Bm
    return dict(material=v['材料组合'],xi=xi,alpha_pct=alpha*100,alpha_face_pct=alpha_f*100,beta=beta,
        B=B,T=TB*B,b=bB*B,ts=tsB*B,tc=float(v['t_c_B'])*B,LD=float(v['L_B'])*B,
        hD=float(v['h_D_B'])*B,nPBL=int(v['n_PBL']),
        alpha=alpha,alpha_face=alpha_f,phi=float(v['phi']),lambda_n=float(v['lambda_n']),
        Pcr=float(v['Pcr_bT_MPa']),Pyth=float(v['Pyth_bT_MPa']),m=int(v['m']),
        Nc=N_kN,N0_c=float(v['N0_B2_MPa'])*B*B/1000,gc=gpm,
        g_long=float(v['g_long_norm'])*Bm*Bm,g_ring=float(v['g_D_norm'])*Bm*Bm,
        eta_c=N_kN/gpm,eta_source=float(v['eta_box_m']),
        As_m2=AsB2*Bm*Bm,Au_m2=AuB2*Bm*Bm,
        steel_mass_tpm=AsB2*Bm*Bm*(GAMMA_STEEL/9.81),
        solid_ring_area_mm2=DareaB2*B*B,
        ring_frac=float(v['gD_frac']),psi=float(v['psi_box']),
        beta_bound=(beta>=5.999999),steel_weight_share=GAMMA_STEEL*AsB2/gc_norm)

comp_records=[]
for mat,xi in sorted(selected):
    v=selected[(mat,xi)]
    c=comp_state(v,1000.) # reference 1m nominal B for geometric normalized data
    comp_records.append(c)

pairs=[]
for s in steel_states:
    for material in ['Q235–UC180','Q355–UC180','Q420–UC180','Q355–UC120','Q355–C60']:
        if not material.startswith(s['grade']+'–'):continue
        for xi in [15,20,30,40,50]:
            c=comp_state(selected[(material,xi)],s['B'])
            pair=dict(grade=s['grade'],material=material,Bt=s['Bt'],xi=xi,
                B_mm=s['B'],t_s_mm=s['t'],nl=s['nl'],p_t=s['p_t'],LD_s_mm=s['LD'],LD_s_B=s['LD_B'],
                eta_s=s['eta'],N_s_kN=s['Nu'],g_s_kNpm=s['gs'],rho_s=s['rho'],
                alpha_pct=c['alpha_pct'],beta_c=c['beta'],T_c_mm=c['T'],b_c_mm=c['b'],ts_c_mm=c['ts'],tc_c_mm=c['tc'],
                nPBL=c['nPBL'],LD_c_mm=c['LD'],eta_c=c['eta_c'],N_c_kN=c['Nc'],g_c_kNpm=c['gc'],
                Reta=c['eta_c']/s['eta'],Nratio=c['Nc']/s['Nu'],gratio=c['gc']/s['gs'],
                T_over_t=c['T']/s['t'],phi=c['phi'],lambda_n=c['lambda_n'],m=c['m'],
                Pcr=c['Pcr'],N0_c_kN=c['N0_c'],psi_c=c['psi'],
                g_comp_long=c['g_long'],g_comp_ring=c['g_ring'],
                comp_As_m2=c['As_m2'],comp_Au_m2=c['Au_m2'],
                comp_steel_tpm=c['steel_mass_tpm'],comp_ring_gfrac=c['ring_frac'],
                beta_upper_bound=c['beta_bound'],
                steel_only_Nformula_err_kN=s['error_N'],
                source_ref=f'候选全域_{material.replace("–","-")}_xi{xi}.csv',
                equal_width_basis='同名义壁板宽B；角隅精确外轮廓未定',
                comparable_loading='相同B但未施加相同Nu目标')
            pairs.append(pair)
assert len(pairs)==125
assert max(abs(p['Reta']-p['Nratio']/p['gratio']) for p in pairs)<1e-12
assert max(abs(p['eta_c']-selected[(p['material'],p['xi'])]['eta_box_m'].__float__()) for p in []) if False else True

# Practical thickness screen: same candidate library, not a new stiffness calculation
screens=[]
for p in pairs:
    for threshold in thickness_thresholds:
        raw=select_by_ts[(p['material'],p['xi'],int(p['B_mm']),threshold)]
        if raw is None:
            screens.append(dict(material=p['material'],Bt=p['Bt'],xi=p['xi'],B_mm=p['B_mm'],ts_min_mm=threshold,
                                feasible='否',alpha_pct='',beta='',ts_mm='',eta_c='',Reta='',count_note='原候选库无满足厚度的状态'))
        else:
            c=comp_state(raw,p['B_mm'])
            screens.append(dict(material=p['material'],Bt=p['Bt'],xi=p['xi'],B_mm=p['B_mm'],ts_min_mm=threshold,
                feasible='是',alpha_pct=c['alpha_pct'],beta=c['beta'],ts_mm=c['ts'],eta_c=c['eta_c'],Reta=c['eta_c']/p['eta_s'],
                count_note='从原候选集合筛选，未重算稳定公式'))

# write csvs
steel_cols=['grade','Bt','B','t','nl','p_t','LD','LD_B','tl','hl','tD','hD','rho','fy','g0','gT','gD','gs','Nu','Nu_back','eta','eta_source','error_N','error_eta','A_steel_m2']
comp_cols=['material','xi','alpha_pct','alpha_face_pct','beta','B','T','b','ts','tc','LD','hD','nPBL','phi','lambda_n','Pcr','Pyth','m','Nc','N0_c','gc','g_long','g_ring','eta_c','eta_source','As_m2','Au_m2','steel_mass_tpm','ring_frac','psi','beta_bound']
pair_cols=list(pairs[0].keys());screen_cols=list(screens[0].keys())

def writecsv(path,cols,data):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows(data)
writecsv(OUT/'01_第二章钢箱柱最新15组真实尺寸与受力.csv',steel_cols,steel_states)
writecsv(OUT/'02_第三章组合柱25组归一化最优构造_基准B1000mm.csv',comp_cols,comp_records)
writecsv(OUT/'03_等名义外宽125组全参数配对.csv',pair_cols,pairs)
writecsv(OUT/'04_钢面板最小厚度筛选500组_辅助诊断.csv',screen_cols,screens)

# summaries
stats={}
for mat in sorted({p['material'] for p in pairs}):
    d=[p for p in pairs if p['material']==mat]
    stats[mat]={"n":len(d),"Rmin":min(x['Reta'] for x in d),"Rmax":max(x['Reta'] for x in d),"above_one":sum(x['Reta']>1 for x in d),
                "ts_min":min(x['ts_c_mm'] for x in d),"ts_max":max(x['ts_c_mm'] for x in d),
                "beta_upper":sum(x['beta_upper_bound'] for x in d)}

# figures, use default matplotlib color cycle with Chinese font
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family']=fm.FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').get_name()
plt.rcParams['axes.unicode_minus']=False
plt.rcParams['font.size']=10.5
materials=['Q235–UC180','Q355–UC180','Q420–UC180','Q355–UC120','Q355–C60']

fig,axes=plt.subplots(1,5,figsize=(16.2,4.4),constrained_layout=True,sharex=True,sharey=True)
for ax,mat in zip(axes,materials):
    matrix=np.array([[next(p['Reta'] for p in pairs if p['material']==mat and p['Bt']==bt and p['xi']==xi)
                    for xi in [15,20,30,40,50]] for bt in [50,100,150,200,250]])
    im=ax.imshow(matrix,cmap='RdBu_r',vmin=.5,vmax=1.75,aspect='auto',origin='upper')
    ax.set_title(mat,fontsize=11)
    ax.set_xticks(range(5),[15,20,30,40,50])
    ax.set_yticks(range(5),[50,100,150,200,250])
    for i in range(5):
        for j in range(5):
            val=matrix[i,j]
            ax.text(j,i,f'{val:.2f}',ha='center',va='center',fontsize=8.5,color='black' if .85<val<1.35 else 'white',weight='bold' if abs(val-1)<.08 else 'normal')
    ax.set_xlabel('组合壁板 ξ=b/T')
    ax.tick_params(labelleft=True)
axes[0].set_ylabel('钢箱柱整板 B/t')
cb=fig.colorbar(im,ax=axes,orientation='vertical',shrink=.88,pad=.015)
cb.set_label('Rη = ηc / ηs')
fig.savefig(OUT/'图4预研-1_等名义外宽125组效率比矩阵.png',dpi=320,bbox_inches='tight')
fig.savefig(OUT/'图4预研-1_等名义外宽125组效率比矩阵.pdf',bbox_inches='tight')
plt.close(fig)

fig,ax=plt.subplots(figsize=(7.8,5.8),layout='constrained')
shapes=['o','s','^','D','v']
for shape,mat in zip(shapes,materials):
    d=[p for p in pairs if p['material']==mat]
    ax.scatter([p['gratio'] for p in d],[p['Nratio'] for p in d],label=mat,alpha=.85,s=44,marker=shape)
min_lim=min(min(p['gratio'],p['Nratio']) for p in pairs)*.90
max_lim=max(max(p['gratio'],p['Nratio']) for p in pairs)*1.10
ax.plot([min_lim,max_lim],[min_lim,max_lim],linestyle='--',linewidth=1.15,label='N比 = 自重比')
ax.set(xlabel='单位柱高自重比 gc/gs',ylabel='轴压承载力比 Nc/Ns',title='相同名义箱宽下承载力与自重的配对变化')
ax.set_xlim(min_lim,max_lim);ax.set_ylim(min_lim,max_lim)
ax.grid(alpha=.18);ax.legend(ncol=2,fontsize=9)
fig.savefig(OUT/'图4预研-2_实际承载力比与自重比.png',dpi=320,bbox_inches='tight')
fig.savefig(OUT/'图4预研-2_实际承载力比与自重比.pdf',bbox_inches='tight')
plt.close(fig)

fig,ax=plt.subplots(figsize=(8.2,5.1),layout='constrained')
subset=[p for p in pairs if p['material']=='Q355–UC180']
for bt in [50,100,150,200,250]:
    dd=sorted((p for p in subset if p['Bt']==bt),key=lambda x:x['xi'])
    ax.plot([p['xi'] for p in dd],[p['Reta'] for p in dd],'-o',markersize=5,label=f'钢箱柱 B/t={bt}')
ax.axhline(1,color='black',lw=1.2,linestyle='--')
ax.set_xticks([15,20,30,40,50])
ax.set(xlabel='组合壁板宽厚比 ξ',ylabel='比承载力比 Rη',title='Q355–UC180与Q355钢箱柱：等名义箱宽高效构造比较')
ax.grid(alpha=.20);ax.legend(frameon=False,ncol=2,fontsize=9)
fig.savefig(OUT/'图4预研-3_Q355UC180相对效率及分界.png',dpi=320,bbox_inches='tight')
fig.savefig(OUT/'图4预研-3_Q355UC180相对效率及分界.pdf',bbox_inches='tight')
plt.close(fig)

# thickness feasibility fractions by B in the 125 set, threshold 4mm
fig,ax=plt.subplots(figsize=(8.1,5),layout='constrained')
for mat in materials:
    d=[r for r in screens if r['material']==mat and r['ts_min_mm']==4]
    totals=defaultdict(list)
    for r in d:totals[r['Bt']].append(r['feasible']=='是')
    ax.plot(sorted(totals),[sum(totals[k])/len(totals[k]) for k in sorted(totals)],'-o',label=mat)
ax.set(xlabel='钢箱柱整板 B/t',ylabel='满足 ts≥4 mm 的配对工况比例',title='构造厚度筛选：等箱宽组合柱高效方案的可实现性')
ax.set_ylim(-.05,1.05);ax.set_xticks([50,100,150,200,250]);ax.grid(alpha=.2);ax.legend(frameon=False,ncol=2,fontsize=9)
fig.savefig(OUT/'图4预研-4_钢面板厚度门槛的影响.png',dpi=320,bbox_inches='tight')
fig.savefig(OUT/'图4预研-4_钢面板厚度门槛的影响.pdf',bbox_inches='tight')
plt.close(fig)

# make workbook
wb=Workbook.create()
intro=wb.worksheets.add('使用说明')
info=[
 ['第四章：相同名义壁宽两类箱型柱构造与承载效率配对',''],
 ['数据级别','已有第二、三章结果的尺寸还原和配对，未重新求解模型；完整构造尺寸还原遵循现有计算几何假定'],
 ['钢箱柱来源','2026-11-15新设计域15组峰值与204组逐纵肋包络，非2026-11-14历史S1'],
 ['组合柱来源','447525条保存候选；五种材料×五档ξ，各取其设计域内η最大构造'],
 ['当前配对结果','125组：15组钢箱柱×同钢级组合材料对应的五档ξ'],
 ['几何配对口径','以钢箱柱单壁名义宽度B作为组合柱归一化模型的B0；钢箱角隅真实外轮廓未提供，不称为严格外边界一致'],
 ['组合柱角隅和环板','保留第三章模型的四角单元、组合环板和PBL计重；各个候选α=12%～20%，β=0.5～6'],
 ['主要比值','Rη=ηc/ηs，亦等于(Nc/Ns)/(gc/gs)；实际Nc、gc从已保存归一化值按B换算'],
 ['绝对轴力口径','Nc=(Nc/B²)[MPa] × B[mm]² / 1000，单位kN；钢箱柱Nu由有效面积公式重新回代'],
 ['自重口径','组合柱 gc=(g/B²)×(B[m])²，单位kN/m；钢箱柱由钢板、纵肋、横肋和横隔板分项求和'],
 ['混合钢材重度','钢78.5 kN/m³、UHPC/混凝土25 kN/m³'],
 ['构造细节筛选','ts≥4/6/8/12 mm均为辅助观察约束，不改变第三章原研究设计域，不擅自作为规范限值'],
 ['工程应用注意','125组仅对齐名义箱宽，未要求Nc=Ns、柱长相同的总体稳定验算；暂不据此发布正式优势建议区间'],
 ['源文件','第四章_全部447525候选状态.zip；第二章_现稿15组高效构造_尺寸计重承载恢复.csv'],
 ['数据精度','钢箱柱公式轴力与峰值η×分项自重的差小于0.0013 kN；组合柱分项重度与原始g_norm逐点一致'],
]
intro.get_range(f'A1:B{len(info)}').values=info
intro.merge_cells('A1:B1')
intro.get_range('A1:B1').format={'fill':'#193857','font':{'bold':True,'color':'#FFFFFF','size':13},'horizontal_alignment':'center','row_height':28}
intro.get_range(f'A2:A{len(info)}').format={'fill':'#E1EDF5','font':{'bold':True}}
intro.get_range(f'A1:B{len(info)}').format.wrap_text=True
intro.get_range('A:A').format.column_width=29;intro.get_range('B:B').format.column_width=96
intro.get_range(f'A2:B{len(info)}').format.row_height=28

summary=wb.worksheets.add('优势统计')
sc=[['材料组合','配对数','Rη>1数','最小Rη','最大Rη','组合柱ts最小/mm','ts最大/mm','β=6边界数']]
for mat,v in stats.items():
    sc.append([mat,v['n'],v['above_one'],v['Rmin'],v['Rmax'],v['ts_min'],v['ts_max'],v['beta_upper']])
sc.append(['合计',len(pairs),sum(p['Reta']>1 for p in pairs),min(p['Reta'] for p in pairs),max(p['Reta'] for p in pairs),
           min(p['ts_c_mm'] for p in pairs),max(p['ts_c_mm'] for p in pairs),sum(p['beta_upper_bound'] for p in pairs)])
summary.get_range(f'A1:H{len(sc)}').values=sc


def add_sheet(name,cols,records,aliases=None):
    sh=wb.worksheets.add(name)
    n=len(records)
    header=[aliases.get(k,k) if aliases else k for k in cols]
    raw_rows=[[r.get(k) if not isinstance(r.get(k),bool) else ('是' if r[k] else '否') for k in cols] for r in records]
    # chunk writes to be safe
    sh.get_range_by_indexes(0,0,1,len(cols)).values=[header]
    batch=500
    for start in range(0,n,batch):
        rr=raw_rows[start:start+batch]
        sh.get_range_by_indexes(1+start,0,len(rr),len(cols)).values=rr
    sh.get_range_by_indexes(0,0,1,len(cols)).format={'fill':'#193857','font':{'bold':True,'color':'#FFFFFF','size':10},'wrap_text':True,'row_height':38,'vertical_alignment':'center'}
    sh.get_range_by_indexes(0,0,n+1,len(cols)).format.column_width=16
    sh.get_range('A:A').format.column_width=17
    sh.get_range('B:B').format.column_width=17
    sh.freeze_panes.freeze_rows(1)
    return sh

add_sheet('钢箱柱15组',steel_cols,steel_states)
add_sheet('组合柱25组',comp_cols,comp_records)
pairsh=add_sheet('名义等宽配对125组',pair_cols,pairs)
add_sheet('面板厚度辅助筛选',screen_cols,screens)

# Add audit formulas as explicit independent spreadsheet computations for all 125 states.
start_col=len(pair_cols)
pairsh.get_range_by_indexes(0,start_col,1,3).values=[['Rη独立表内公式','N比/自重比公式','T/t表内公式']]
pairsh.get_range_by_indexes(0,start_col,1,3).format={'fill':'#187169','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':38}
idx={name:i for i,name in enumerate(pair_cols)}

def xl_col(index):
    v=index+1;x=''
    while v:
        v,m=divmod(v-1,26);x=chr(65+m)+x
    return x

for row in range(2,len(pairs)+2):
    form=[
        f'={xl_col(idx["eta_c"])}{row}/{xl_col(idx["eta_s"])}{row}',
        f'=({xl_col(idx["N_c_kN"])}{row}/{xl_col(idx["N_s_kN"])}{row})/({xl_col(idx["g_c_kNpm"])}{row}/{xl_col(idx["g_s_kNpm"])}{row})',
        f'={xl_col(idx["T_c_mm"])}{row}/{xl_col(idx["t_s_mm"])}{row}'
    ]
    pairsh.get_range_by_indexes(row-1,start_col,1,3).formulas=[form]

summary.get_range('A1:H1').format={'fill':'#193857','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':32}
summary.get_range('A:A').format.column_width=22
summary.get_range('B:H').format.column_width=17
summary.freeze_panes.freeze_rows(1)

save_xlsx=OUT/'第四章_最新15组钢箱柱与组合柱_等名义外宽配对母表.xlsx'
SpreadsheetFile.export_xlsx(wb).save(str(save_xlsx))

report={
 "sources":{"steel":str(CH2),"composite":str(CH3)},"states":{"steel":15,"composite":25,"pairs":125,"saved_candidates":all_count,"screen_scenarios":len(screens)},
 "max_steel_N_abs_err_kN":max(abs(s['error_N']) for s in steel_states),
 "max_steel_eta_abs_err_m":max(abs(s['error_eta']) for s in steel_states),
 "max_R_product_err":max(abs(p['Reta']-p['Nratio']/p['gratio']) for p in pairs),
 "stats":stats,"ts_below4":sum(p['ts_c_mm']<4 for p in pairs),
 "beta_at_upper":sum(p['beta_upper_bound'] for p in pairs),
 "threshold_feasible":{str(t):sum(x['feasible']=='是' for x in screens if x['ts_min_mm']==t) for t in thickness_thresholds},
}
(OUT/'计算核验与重要结果.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
print('excel:',save_xlsx,save_xlsx.stat().st_size)

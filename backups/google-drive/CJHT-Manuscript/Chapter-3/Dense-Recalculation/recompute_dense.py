# -*- coding: utf-8 -*-
"""Steel–UHPC box wall & whole-section dense sensitivity scan.
Reconstruct the independently checked 2026-10-22 calculation contract, then scan
2026-11-07 section 3.2 parameter domain at finer resolution. Does NOT claim
access to the 2026-11-07 original Python / PNG; no FE/experimental calibration.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import json

OUT=Path(__file__).resolve().parent
fonts=['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/truetype/wqy/wqy-microhei.ttc']
for f in fonts:
 try:
  if Path(f).exists(): font_manager.fontManager.addfont(f);break
 except Exception: pass
plt.rcParams.update({'font.family':'Noto Sans CJK JP','axes.unicode_minus':False,'font.size':9.5,'savefig.dpi':190})
# Source: 2026-10-22 '研究计算_章节结构与核查说明.md', independently matches checkpoint.
B=6000.0; E_S=206000.; E_U=48600.; F_U=126.; NU_S=.3; NU_U=.2
G_S=78.5;G_U=25.0
RIBS_PER_WALL=9; RIB_T=12.;NET_STEEL=.70;AXIAL_COVER=.60
DIA_RING_WIDTH=250.;DIA_T=16.

def evaluate(xi,alpha,fy,beta=1.0,pbl_scale=1.,section='wall',lambda_net=False,diaphragm=True):
    # inputs may be broadcast arrays. Physical dimension calculations are mm, MPa, kN/m.
    xi,alpha,beta=np.broadcast_arrays(np.asarray(xi,float),np.asarray(alpha,float),np.asarray(beta,float))
    T=B/(xi+1); bc=B-T; t_s=alpha*T/2; t_u=T-2*t_s; a=beta*bc
    if np.any(t_u<=0):raise ValueError('invalid thickness')
    # Recovered fully composite sandwich limit, with no extra PBL flexural rigidity.
    D=(E_S*(T**3-t_u**3)+E_U*t_u**3)/12.
    m=np.arange(1,8).reshape((7,)+(1,)*xi.ndim)
    k_matrix=(m/beta+beta/m)**2
    mode=np.argmin(k_matrix,axis=0)+1
    k=np.min(k_matrix,axis=0)
    ncr=np.pi**2*D*k/bc**2
    apbl_wall=RIBS_PER_WALL*RIB_T*t_u*NET_STEEL*AXIAL_COVER*pbl_scale
    as_wall=2*t_s*bc
    au_wall=t_u*bc-apbl_wall
    if np.any(au_wall<=0):raise ValueError('UHPC net area <=0')
    n0_wall=fy*as_wall+F_U*au_wall
    if lambda_net: lamb=np.sqrt(n0_wall/(ncr*bc))
    else: lamb=np.sqrt((fy*2*t_s+F_U*t_u)/ncr)  # reproduces 10/22 original checkpoint
    phi=(.684*lamb*lamb-.012*lamb+.5)
    discr=phi*phi-lamb*lamb
    if np.any(discr<-1e-9):raise ValueError(f'phi_c non-real: {np.min(discr)}')
    pc=1/(phi+np.sqrt(np.maximum(discr,0)))
    pp=np.where(lamb<=.673,1.0,(1.0-.22/lamb)/lamb)
    if section=='wall':
        as_sf=as_wall; au=au_wall; apbl=apbl_wall;darea=np.zeros_like(xi)
    elif section=='box':
        # Exact nonoverlapping concentric steel rings and UHPC ring minus PBL steel.
        as_sf=(B*B-(B-2*t_s)**2)+((B-2*(T-t_s))**2-(B-2*T)**2)
        apbl=4*apbl_wall
        au=(B-2*t_s)**2-(B-2*(T-t_s))**2-apbl
        clear=B-2*T
        ring=clear**2-(clear-2*DIA_RING_WIDTH)**2
        darea=np.where(diaphragm,ring*DIA_T/a,0)
    else:raise ValueError(section)
    n0=fy*as_sf+F_U*au
    n_sf=pp*fy*as_sf/1000.
    n_u=pc*F_U*au/1000.
    N=n_sf+n_u
    g_sf=G_S*as_sf/1e6
    g_u=G_U*au/1e6
    g_pbl=G_S*apbl/1e6
    g_d=G_S*darea/1e6
    g=g_sf+g_u+g_pbl+g_d
    return {'eta':N/g,'N':N,'N0':n0/1000,'n_sf':n_sf,'n_u':n_u,'g':g,'g_sf':g_sf,'g_u':g_u,'g_pbl':g_pbl,'g_d':g_d,
            'lambda':lamb,'phi_s':pp,'phi_u':pc,'k':k,'m':mode,'t_s':t_s,'t_u':t_u,'T':T,'bc':bc,'a':a,'D':D,'ncr':ncr}

# Exact checkpoint 2026-10-22 (beta defined relative to 5760 mm centerline width)
target={'lambda':0.5008240765895897,'phi_s':1,'phi_u':0.9058878665401343,'N':759870.4631701758,'g':171.57486064,'eta':4428.798370202632,'g_pbl':3.07649664}
bc0=B-240;ref=evaluate(bc0/240,.1,355,beta=4000/bc0,section='box')
for key,val in target.items():
 got=float(ref[key]);assert abs(got-val)<max(1e-7,abs(val)*1e-9),(key,got,val)
print('BENCHMARK PASS', {k:round(float(ref[k]),6) for k in target})

xis=np.round(np.arange(10,80.00001,.25),6)
alphas=np.round(np.arange(.06,.2400001,.0005),7)  # 0.05 percentage point
X,A=np.meshgrid(xis,alphas,indexing='ij')
summary=[];dense=[]
for fy in (235,355):
 for section in ('wall','box'):
  z=evaluate(X,A,fy,beta=1.0,section=section)
  flat={'grade':f'Q{fy}+UC180','section':section,'xi':X.ravel(),'alpha':A.ravel()}
  for key in ('eta','N','N0','n_sf','n_u','g','g_sf','g_u','g_pbl','g_d','lambda','phi_s','phi_u','k','m','t_s','t_u','T','bc','a','D','ncr'):
   flat[key]=np.asarray(z[key]).ravel()
  dense.append(pd.DataFrame(flat))
  eta=z['eta'];idx=np.argmax(eta,axis=1);arr=alphas[idx]
  near01=[];near05=[]
  for j,row in enumerate(eta):
   # near-optimal band: within 0.1% or 0.5% of best at same xi
   near01.append((alphas[row>=row.max()*.999].min(),alphas[row>=row.max()*.999].max()))
   near05.append((alphas[row>=row.max()*.995].min(),alphas[row>=row.max()*.995].max()))
  for i,xi in enumerate(xis):
   j=idx[i]
   summary.append(dict(grade=f'Q{fy}+UC180',section=section,xi=xi,optimal_alpha=arr[i],eta_opt=eta[i,j],eta_low=eta[i,0],eta_high=eta[i,-1],
      type='下限' if j==0 else '上限' if j==len(alphas)-1 else '内部',
      alpha01_lo=near01[i][0],alpha01_hi=near01[i][1],alpha05_lo=near05[i][0],alpha05_hi=near05[i][1],
      eta_diff_pct=(eta[i,j]/min(eta[i,0],eta[i,-1])-1)*100,
      phi_u=z['phi_u'][i,j],phi_s=z['phi_s'][i,j],m=int(z['m'][i,j])))
summary=pd.DataFrame(summary)
raw=pd.concat(dense,ignore_index=True)
raw.to_csv(OUT/'01_加密全场_xi每0.25_alpha每0.05百分点.csv',index=False,encoding='utf-8-sig',float_format='%.10g')
summary.to_csv(OUT/'02_较优含钢率与近平坦区间.csv',index=False,encoding='utf-8-sig',float_format='%.10g')
print('GRID',len(raw),'SUMMARY',len(summary))

# xi-beta maps: coarse conventional step = xi 1.0, beta 0.05; alpha 0.05ppt for each pair
xmap=np.arange(10,81,1,dtype=float); bmap=np.round(np.arange(.5,2.0001,.05),4)
xx,bb=np.meshgrid(xmap,bmap,indexing='ij'); M=[]
for fy in (235,355):
 for sect in ('wall','box'):
  for pbl_scale in (0.0,1.0,2.0):
   for j,bet in enumerate(bmap):
    X2,A2=np.meshgrid(xmap,alphas,indexing='ij')
    z=evaluate(X2,A2,fy,beta=bet,section=sect,pbl_scale=pbl_scale)
    mat=z['eta'];ind=np.argmax(mat,axis=1)
    for i,xi in enumerate(xmap):
     ridx=ind[i]; rr=mat[i]; near=alphas[rr>=rr[ridx]*.995]
     M.append(dict(grade=f'Q{fy}+UC180',section=sect,pbl_scale=pbl_scale,xi=xi,beta=bet,
      alpha_opt=alphas[ridx],eta_opt=rr[ridx],alpha_near_min=near[0],alpha_near_max=near[-1],
      endpoint='lower' if ridx==0 else 'upper' if ridx==len(alphas)-1 else 'interior',mode=int(z['m'][i,ridx])))
mapdf=pd.DataFrame(M)
mapdf.to_csv(OUT/'03_xi_beta_密集最优含钢率与PBL敏感性.csv',index=False,encoding='utf-8-sig',float_format='%.9g')
print('MAP',len(mapdf))

# Extended alpha check: boundary 24% may not be a true optimum
AEXT=np.arange(.04,.3000001,.0005)
XE,AE=np.meshgrid(xis,AEXT,indexing='ij')
extend=[]
for fy in (235,355):
 for sect in ('wall','box'):
  z=evaluate(XE,AE,fy,section=sect,beta=1.0)
  ind=np.argmax(z['eta'],axis=1)
  for i,xi in enumerate(xis):
   extend.append(dict(grade=f'Q{fy}+UC180',section=sect,xi=xi,alpha_ext=AEXT[ind[i]],eta_ext=z['eta'][i,ind[i]],
    extended_at_lower=ind[i]==0,extended_at_upper=ind[i]==len(AEXT)-1))
extdf=pd.DataFrame(extend)
extdf.to_csv(OUT/'04_外延4至30百分点_边界检验.csv',index=False,encoding='utf-8-sig',float_format='%.9g')

# finite grid sensitivity 2pp vs 0.2pp vs .05pp
refines=[]
for fy in (235,355):
 for sect in ('wall','box'):
  for xi in (10,15,20,25,30,35,40,50,60,70,80):
   for st in (.02,.002,.0005):
    aa=np.round(np.arange(.06,.24000001,st),7)
    rr=evaluate(xi,aa,fy,section=sect)['eta']; k=np.argmax(rr)
    refines.append(dict(grade=f'Q{fy}+UC180',section=sect,xi=xi,alpha_step=st,alpha_opt=aa[k],eta_opt=rr[k]))
pd.DataFrame(refines).to_csv(OUT/'05_网格加密稳定性_2pct_0p2pct_0p05pct.csv',index=False,encoding='utf-8-sig')

# model sensitivity: original lambda vs net axial area; grade, PBL 0x/1x/2x, wall vs full column
sensitivity=[]
for fy in (235,355):
 for sect in ('wall','box'):
  for xi in (10,20,30,40,60,80):
   for pbl in (0,1,2):
    for ln in (False,True):
     rr=evaluate(xi,alphas,fy,section=sect,pbl_scale=pbl,lambda_net=ln)
     idx=np.argmax(rr['eta'])
     sensitivity.append(dict(grade=f'Q{fy}+UC180',section=sect,xi=xi,pbl_scale=pbl,lambda_net=ln,
        alpha_opt=alphas[idx],eta_opt=rr['eta'][idx],eta_at_06=rr['eta'][0],eta_at_24=rr['eta'][-1]))
pd.DataFrame(sensitivity).to_csv(OUT/'06_PBL计重与正则长细比敏感性.csv',index=False,encoding='utf-8-sig')

# fig 1: traditional multisections, wall only
fig,axs=plt.subplots(1,2,figsize=(13.1,5),layout='constrained',sharey=True)
for ax,fy in zip(axs,(235,355)):
 for i,xi in enumerate((10,20,30,40,50,60,70,80)):
  df=raw[(raw.grade==f'Q{fy}+UC180')&(raw.section=='wall')&(np.isclose(raw.xi,xi))]
  ax.plot(df.alpha*100,df.eta,label=rf'$\xi_c={xi}$',lw=1.7)
 ax.set(title=f'Q{fy}+UC180',xlabel='连续钢面板含钢率 α / %',xlim=(6,24));ax.grid(alpha=.2)
axs[0].set_ylabel('单块组合壁板承载效率 $N_{u,w}/g_w$ / m')
axs[1].legend(frameon=False,ncol=2,fontsize=8)
fig.suptitle('图1  分项稳定模型：组合壁板含钢率与宽厚比（加密扫描）')
fig.savefig(OUT/'图1_含钢率八曲线_Q235_Q355.png',dpi=200,bbox_inches='tight');plt.close(fig)

# fig 2: alpha optimum and .5% near-optimal band
fig,axs=plt.subplots(1,2,figsize=(12.8,5),layout='constrained',sharey=True)
for ax,sect in zip(axs,('wall','box')):
 for fy,c in zip((235,355),('#126e99','#cd7135')):
  df=summary[(summary.grade==f'Q{fy}+UC180')&(summary.section==sect)].sort_values('xi')
  ax.fill_between(df.xi,100*df.alpha05_lo,100*df.alpha05_hi,color=c,alpha=.12)
  ax.plot(df.xi,100*df.optimal_alpha,label=f'Q{fy}+UC180',color=c,lw=2)
 ax.set(xlabel='壁板宽厚比 $\\xi_c$',title='单块壁板' if sect=='wall' else '完整箱型柱（含横隔板）',ylim=(4,27),xlim=(10,80)); ax.grid(alpha=.2)
axs[0].set_ylabel('当前扫描域内的最优连续钢面板含钢率 / %')
axs[1].legend(frameon=False,loc='lower right');fig.suptitle('图2  最优值及距最大效率0.5%以内的含钢率范围（阴影）')
fig.savefig(OUT/'图2_最优含钢率_近平坦区间.png',dpi=200,bbox_inches='tight');plt.close(fig)

# fig 3: beta-xi phase maps for each grade (wall 1x PBL)
fig,axs=plt.subplots(1,2,figsize=(13.2,5.7),layout='constrained')
for ax,fy in zip(axs,(235,355)):
 d=mapdf[(mapdf.grade==f'Q{fy}+UC180')&(mapdf.section=='wall')&(mapdf.pbl_scale==1)]
 mm=d.pivot(index='beta',columns='xi',values='alpha_opt')
 im=ax.pcolormesh(mm.columns,mm.index,mm.values*100,shading='nearest',vmin=6,vmax=24,cmap='viridis')
 ax.set(xlabel='壁板宽厚比 $\\xi_c$',ylabel='板格长宽比 $\\beta_c=L/b_c$',title=f'Q{fy}+UC180')
fig.colorbar(im,ax=axs,label='扫描域内最优含钢率 / %',shrink=.85)
fig.suptitle('图3  宽厚比—板格长宽比的较优含钢率分布（双材料对照）')
fig.savefig(OUT/'图3_xi_beta_最优含钢率分布.png',dpi=200,bbox_inches='tight');plt.close(fig)

# fig 4: PBL sensitivity
fig,axs=plt.subplots(1,2,figsize=(13,4.7),layout='constrained',sharey=True)
for ax,fy in zip(axs,(235,355)):
 for mult,sty in ((0.,'--'),(1.,'-'),(2.,':')):
  df=mapdf[(mapdf.grade==f'Q{fy}+UC180')&(mapdf.section=='wall')&(mapdf.pbl_scale==mult)&(np.isclose(mapdf.beta,1))].sort_values('xi')
  ax.plot(df.xi,100*df.alpha_opt,lw=2,ls=sty,label=f'PBL钢量 {mult:g}×')
 ax.set(title=f'Q{fy}+UC180',xlabel='壁板宽厚比 $\\xi_c$',xlim=(10,80),ylim=(5.5,24.5));ax.grid(alpha=.2)
axs[0].set_ylabel('最优连续钢面板含钢率 / %')
axs[1].legend(frameon=False)
fig.suptitle('图4  PBL净钢量假定对含钢率最优位置的敏感性')
fig.savefig(OUT/'图4_PBL净钢量敏感性.png',dpi=200,bbox_inches='tight');plt.close(fig)

# fig 5: accuracy vs alpha domain extension
fig,axs=plt.subplots(1,2,figsize=(12.5,4.7),layout='constrained',sharey=True)
for ax,fy in zip(axs,(235,355)):
 d=summary[(summary.grade==f'Q{fy}+UC180')&(summary.section=='wall')].sort_values('xi')
 e=extdf[(extdf.grade==f'Q{fy}+UC180')&(extdf.section=='wall')].sort_values('xi')
 ax.plot(d.xi,100*d.optimal_alpha,lw=2.2,label='原扫描域 6%～24%')
 ax.plot(e.xi,100*e.alpha_ext,'--',lw=2,label='扩展域 4%～30%')
 ax.set(xlabel='壁板宽厚比 $\\xi_c$',title=f'Q{fy}+UC180',xlim=(10,80),ylim=(3,31));ax.grid(alpha=.2)
axs[0].set_ylabel('较优含钢率 / %')
axs[1].legend(frameon=False)
fig.suptitle('图5  边界最优是否由扫描截断造成')
fig.savefig(OUT/'图5_边界外延检验.png',dpi=200,bbox_inches='tight');plt.close(fig)

# report: draw data values at predefined representative xi
lines=['# 第三章3.2：高密度参数复算及结论稳定性审计','',
'## 模型与出处','',
'本轮依据《研究计算_章节结构与核查说明.md》（2026-10-22）恢复的已验证数值基准，并采用2026-11-07章节规划进行更密集扫描。无法恢复最后一次11月7日绘图Python源文件，因此该复算是**可复现的独立重新计算**，而非声称1:1找回11月7日最后程序。',
'',
'基准：方箱外宽B=6000 mm，材料UC180：fu=126 MPa、Eu=48600 MPa；钢Q235或Q355：Es=206000 MPa；钢与UHPC重度分别为78.5、25 kN/m³。截面宽厚比ξ=(B-T)/T，板格长宽比β=L/(B-T)；钢面板含钢率α=2ts/T。PBL每壁9道、肋厚12 mm、开孔后净钢比例70%、轴向覆盖60%；PBL不提供直接轴力，实际净钢材体积从UHPC中扣除。双面钢板—UHPC按理想充分连接三明治夹芯截面D=[Es(T³-tu³)+Eu tu³]/12；没有附加PBL抗弯刚度。钢板Winter、UHPC Perry–Robertson分项稳定系数。',
'',
'**基准复核：** ξ=24、α=10%、β=4000/5760、Q355+UC180，得到λ=0.5008240766、φs=1、φu=0.9058878665、Nu=759870.46317 kN、g=171.57486064 kN/m、η=4428.79837020 m，全部与历史基准一致。',
'',
'## 参数密度','',
'- ξ=10～80，步长0.25，共281个点；α=6%～24%，步长0.05个百分点，共361个点。两钢种×壁板/完整箱型柱，共405764个正式工况，逐点保存N0、N、分项承载、各重量、λ、φ和控制半波数。',
'- β=0.50～2.00，步长0.05，共31档；ξ=10～80，步长1，共71档，逐点扫描361档α，Q235/Q355、壁板/箱型柱及PBL 0/1/2倍净钢量敏感性。所有β分组均对整数半波数m=1...7取实际最小值。',
'- 额外将α范围由6%～24%外扩到4%～30%，检查边界最优。',
'',
'## β=1下代表性最优含钢率（主指标：单块壁板Nu,w/gw）','',
'| ξ | Q235 αopt/% | Q235 η/m | Q235 类型 | Q355 αopt/% | Q355 η/m | Q355 类型 |','|---:|---:|---:|:---|---:|---:|:---|']
for xi in [10,15,20,25,30,35,40,50,60,70,80]:
 vals=[]
 for fy in (235,355):
  s=summary[(summary.grade==f'Q{fy}+UC180')&(summary.section=='wall')&(np.isclose(summary.xi,xi))].iloc[0]
  vals.extend([f'{s.optimal_alpha*100:.2f}',f'{s.eta_opt:.2f}',s.type])
 lines.append(f'| {xi} | '+ ' | '.join(vals)+' |')
for fy in (235,355):
 x=summary[(summary.grade==f'Q{fy}+UC180')&(summary.section=='wall')]
 lines+=['',f'Q{fy}壁板扫描域：下限最优 {int((x.type=="下限").sum())}/281、内部最优 {int((x.type=="内部").sum())}/281、上限最优 {int((x.type=="上限").sum())}/281；不能将边界最优定义为真正内部最优。']
lines+=['','## 结论与需保留的物理差异','',
'1. 这一已核验10月22日模型在Q235+UC180的ξ=10、20处，最优含钢率位于6%下边界，而并非先前口述约11%、13%。说明2026年11月7日最后图的具体模型条件或计算数据仍有缺口，不能把口述结果作为已重算定论。',
'2. 若最优值贴住24%边界，扩展到30%后仍提高，则24%只是当前扫描上限，不能称工程最优。',
'3. 0.5%近平坦带反映对含钢率离散选择的稳健性。若近平坦范围很宽，分区线即使数学上存在，也不具备明显的设计优势阈值。',
'4. 比较零PBL、基准PBL和双倍PBL净钢量，属于计重与净UHPC面积敏感性，不表明PBL构造能任意加倍而保持刚度或支承功能；不代替真实PBL开孔/间距/力学验证。',
'5. 理想充分连接截面及周思铭由普通混凝土组合墙移用的UHPC稳定拟合关系仍是计算假定；第三章论文结论需围绕实际证据限定。',
'',
'## 文件目录','',
'`01`完整逐点场CSV；`02`较优α与0.1%/0.5%近平坦带；`03`ξ–β–PBL敏感性；`04`α外延；`05`分辨率加密；`06`PBL与长细比计入口径；图1～图5 PNG；本Python脚本。']
(OUT/'07_计算结果与研究结论.md').write_text('\n'.join(lines),encoding='utf-8')
(OUT/'00_输入条件.json').write_text(json.dumps({'source':'2026-10-22 verified reference, not recovered 2026-11-07 original','B_mm':B,'E_steel_MPa':E_S,'E_uc180_MPa':E_U,'fc_uc180_MPa':F_U,'density_steel_kN_m3':G_S,'density_uhpc_kN_m3':G_U,'PBL_count_per_wall':RIBS_PER_WALL,'PBL_plate_t_mm':RIB_T,'PBL_net_steel_ratio':NET_STEEL,'PBL_axial_cover':AXIAL_COVER,'diaphragm_t_mm':DIA_T,'diaphragm_ring_width_mm':DIA_RING_WIDTH,'xi_grid':[10,80,.25],'alpha_grid':[.06,.24,.0005],'beta_grid':[.5,2,.05]},ensure_ascii=False,indent=2),encoding='utf-8')
print('DONE',OUT)

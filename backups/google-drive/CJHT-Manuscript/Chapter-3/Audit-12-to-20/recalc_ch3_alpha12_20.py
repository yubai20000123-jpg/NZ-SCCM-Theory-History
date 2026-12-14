# -*- coding: utf-8 -*-
from pathlib import Path
import math, csv, zipfile, shutil, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator
from docx import Document

ROOT=Path('/mnt/data')
OUT=ROOT/'第三章_总含钢率12至20重算'
OUT.mkdir(exist_ok=True)
SRC=ROOT/'第三章_真实含钢率修订稿.docx'
DEST=ROOT/'第三章_含钢率12至20统一重算稿.docx'

Es=206000.0; nu_s=0.3; nu_c=0.2; gamma_s=78.5; gamma_c=25.0
MATS={
'Q235–UC180':(235.,126.,48600.),
'Q355–UC180':(355.,126.,48600.),
'Q420–UC180':(420.,126.,48600.),
'Q355–UC120':(355.,84.,41900.),
'Q355–C60':(355.,42.,36000.),
}
MATERIALS=list(MATS)
XIS=[10,20,30,40]
BETAS=[.5,1.0,1.4]
ALPHA_LINE=np.arange(.12,.2001,.01)
ALPHA_GRID=np.linspace(.12,.20,81)
XI_GRID=np.linspace(10,40,121)

plt.rcParams.update({
    'font.sans-serif':['Noto Sans CJK SC','Noto Sans CJK JP','DejaVu Sans'],
    'axes.unicode_minus':False,'svg.fonttype':'none','pdf.fonttype':42,
    'savefig.facecolor':'white','axes.linewidth':1.15,
    'xtick.direction':'in','ytick.direction':'in','font.size':13,
})
COLORS={10:'#1499EA',20:'#E6A400',30:'#4CA51C',40:'#D94848'}
MARKERS={10:'o',20:'s',30:'^',40:'D'}
LS={10:'-',20:'--',30:'-',40:'-.'}

# ---- current equal-thickness staggered-PBL wall model ----
def wall_face(xi, af, beta, fy, fc, Ec):
    nr=max(0, math.ceil(2*xi/(15*af)-1e-12)-1)
    delta=af/(2*xi)
    at=af+nr*delta*(1-af)
    f0=fy*at+fc*(1-at)
    gamma0=gamma_s*at+gamma_c*(1-at)
    e=Ec/Es
    Dx=(1-(1-e)*(1-af)**3)/12
    Dy=Dx+(1-e)*nr*delta*(1-af)**3/12
    u=af/(2*xi); h=1/xi; v=(1-af)/xi
    a0=(1-u)*(h-u); p0=2*(1+h-2*u); r=v/(1-2*u)
    bshape=(1-.63*r+.052*r**5)/3
    Dxy=.5*((1/(2*(1+nu_s)))*4*a0*a0*u/(p0*h**3)
             +(e/(2*(1+nu_c)))*bshape*(1-2*u)*(1-af)**3)
    Dmu=(nu_s*(1-(1-af)**3)+nu_c*e*(1-nr*delta)*(1-af)**3)/12
    H=Dxy+Dmu
    vals=[]
    for mm in range(1,13):
        pcr=(math.pi**2*Es/xi**2)*(Dx*(beta/mm)**2+Dy*(mm/beta)**2+2*H)
        vals.append((pcr,mm))
    pcr,mm=min(vals,key=lambda x:x[0])
    lam=math.sqrt(f0/pcr)
    if lam<=.55:
        phi=1.0
    else:
        Phi=.454*lam**2+.192*lam+.416 if lam<=1 else -.140*lam**2+1.387*lam-.186
        phi=1/(Phi+math.sqrt(max(0.0,Phi**2-lam**2)))
    eta=1000*phi*f0/gamma0
    return dict(nr=nr,alpha_total=at,alpha_face=af,f0=f0,gamma0=gamma0,pcr=pcr,m=mm,lam=lam,phi=phi,eta_wall=eta)

# Given real total steel ratio A, select the feasible branch using the minimum PBL count / largest face-plate share.
def inverse_total_alpha(xi,A):
    amin=1/15
    if A<amin-1e-12: return None
    nmax=max(100,int(math.ceil(2*xi/(15*max(A-amin,1e-6))))+5000)
    for n in range(nmax+1):
        if n==0:
            roots=[A]
        else:
            q=n/(2*xi)
            disc=(1+q)**2-4*q*A
            if disc<-1e-12: continue
            disc=max(0.0,disc)
            roots=[((1+q)-math.sqrt(disc))/(2*q),((1+q)+math.sqrt(disc))/(2*q)]
        valid=[]
        for af in roots:
            if not (0<af<1): continue
            nc=max(0,math.ceil(2*xi/(15*af)-1e-12)-1)
            at=af+nc*af*(1-af)/(2*xi)
            if nc==n and abs(at-A)<2e-9: valid.append(af)
        if valid: return max(valid),n
    raise RuntimeError((xi,A))

def wall_total(xi,A,beta,fy,fc,Ec):
    af,n=inverse_total_alpha(float(xi),float(A))
    z=wall_face(float(xi),float(af),float(beta),float(fy),float(fc),float(Ec))
    if abs(z['alpha_total']-A)>1e-6: raise RuntimeError((xi,A,z['alpha_total']))
    return z

# Full box consistent with current 3.3 text: four flat walls + four corner zones + composite transverse ring.
# B normalized to 1; T=1/(xi+2), clear wall width b=xi/(xi+2); ring radial width = 0.2b.
def box_total(xi,A,beta,fy=355.,fc=126.,Ec=48600.):
    z=wall_total(xi,A,beta,fy,fc,Ec)
    af=z['alpha_face']
    T=1/(xi+2); b=xi/(xi+2)
    # four flat walls; PBL direct axial contribution already included through f0 per current 3.1 model
    nwall=z['phi']*z['f0']*b*T
    # corner zones use continuous face-layer proportion; no extra PBL area duplicated in corners
    fcorner=af*fy+(1-af)*fc
    ncorner=4*T*T*fcorner
    N=4*nwall+ncorner
    # longitudinal self-weight
    gl=4*z['gamma0']*b*T + 4*T*T*(af*gamma_s+(1-af)*gamma_c)
    # transverse composite ring: same total material ratio A, radial width 0.2b, thickness T
    hd=.20*b
    Ar=b*b-(b-2*hd)**2
    gamma_mix=A*gamma_s+(1-A)*gamma_c
    gr=gamma_mix*Ar*T/(beta*b)
    W=gl+gr
    eta=1000*N/W
    return dict(**z,N=N,gl=gl,gr=gr,W=W,eta_box=eta,ring_fraction=gr/W)

# ---- audit range ----
construct=[]
for xi in [10,15,20,30,40,50]:
    for A in [0.10,0.12,0.125,0.15,0.20]:
        af,n=inverse_total_alpha(xi,A)
        construct.append([xi,A*100,af*100,n])
pd.DataFrame(construct,columns=['xi','总含钢率/%','连续钢面板总厚度占比2ts/T/%','PBL总肋数']).to_csv(OUT/'含钢率范围构造审查.csv',index=False,encoding='utf-8-sig')

# ---- Fig 3.2-1 ----
rows=[]
for name,(fy,fc,Ec) in MATS.items():
    for xi in XIS:
        for A in ALPHA_LINE:
            z=wall_total(xi,A,1.,fy,fc,Ec)
            rows.append([name,xi,A*100,z['alpha_face']*100,z['nr'],z['eta_wall'],z['phi'],z['m'],z['pcr']])
df=pd.DataFrame(rows,columns=['材料组合','xi','总含钢率alpha/%','连续钢面板比例2ts/T/%','PBL总肋数','eta_w/m','phi','控制半波m','Pcr/(bt)/MPa'])
df.to_csv(OUT/'图3.2-1_总含钢率12至20_逐点数据.csv',index=False,encoding='utf-8-sig')

fig=plt.figure(figsize=(16.8,10.0))
gs=fig.add_gridspec(2,6,left=.065,right=.975,bottom=.11,top=.91,hspace=.55,wspace=.58)
axs=[fig.add_subplot(gs[0,0:2]),fig.add_subplot(gs[0,2:4]),fig.add_subplot(gs[0,4:6]),fig.add_subplot(gs[1,1:3]),fig.add_subplot(gs[1,3:5])]
for idx,(ax,name) in enumerate(zip(axs,MATERIALS)):
    sub=df[df['材料组合']==name]
    for xi in XIS:
        s=sub[sub.xi==xi]
        ax.plot(s['总含钢率alpha/%'],s['eta_w/m'],color=COLORS[xi],marker=MARKERS[xi],ls=LS[xi],lw=2.1,ms=5.4,mec=COLORS[xi],mew=.6)
    ylo=float(sub['eta_w/m'].min()); yhi=float(sub['eta_w/m'].max())
    lo=math.floor((ylo-100)/500)*500; hi=math.ceil((yhi+100)/500)*500
    if hi-lo<1000: hi=lo+1000
    ax.set_ylim(lo,hi); ax.yaxis.set_major_locator(MultipleLocator(500))
    ax.set_xlim(11.7,20.3); ax.set_xticks([12,14,16,18,20])
    ax.set_title(f'({chr(97+idx)}) {name}',fontsize=18,pad=10)
    ax.set_xlabel(r'组合壁板含钢率 $\alpha$ / %',fontsize=15,labelpad=9)
    if idx in (0,3): ax.set_ylabel(r'壁板轴压承载效率 $\eta_w$ / m',fontsize=15,labelpad=10)
    ax.tick_params(labelsize=11.5,length=5,width=1.0,pad=4)
    for sp in ax.spines.values(): sp.set_linewidth(1.1)
handles=[Line2D([0],[0],color=COLORS[x],marker=MARKERS[x],ls=LS[x],lw=2.2,ms=6,label=fr'$\xi={x}$') for x in XIS]
fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.51,.987),ncol=4,frameon=False,fontsize=14.5,columnspacing=2.6)
p1=OUT/'图3.2-1_总含钢率12至20_重算'
fig.savefig(str(p1)+'.png',dpi=360,bbox_inches='tight');fig.savefig(str(p1)+'.pdf',bbox_inches='tight');fig.savefig(str(p1)+'.svg',bbox_inches='tight');plt.close(fig)

# dense grid in real total alpha coordinate
AF=np.empty((len(XI_GRID),len(ALPHA_GRID))); NR=np.empty_like(AF)
for i,xi in enumerate(XI_GRID):
    for j,A in enumerate(ALPHA_GRID):
        af,n=inverse_total_alpha(float(xi),float(A)); AF[i,j]=af; NR[i,j]=n

# ---- Fig 3.2-2 ----
fig=plt.figure(figsize=(18,7.4))
gs=fig.add_gridspec(1,4,width_ratios=[1,1,1,.07],wspace=.15,left=.06,right=.95,bottom=.17,top=.90)
axs=[fig.add_subplot(gs[0,i]) for i in range(3)];cax=fig.add_subplot(gs[0,3])
Zs=[]
for beta in BETAS:
    Z=np.empty_like(AF)
    for i,xi in enumerate(XI_GRID):
        for j,A in enumerate(ALPHA_GRID):
            z=wall_face(float(xi),float(AF[i,j]),beta,355.,126.,48600.)
            Z[i,j]=z['eta_wall']
    Zs.append(Z)
allz=np.concatenate([z.ravel() for z in Zs]); flo=math.floor(allz.min()/100)*100; fhi=math.ceil(allz.max()/100)*100
fill_levels=np.linspace(flo,fhi,28); line_levels=np.arange(math.ceil(flo/300)*300,math.floor(fhi/300)*300+1,300)
cf=None
for k,(ax,beta,Z,title) in enumerate(zip(axs,BETAS,Zs,[r'$\beta=0.5$',r'$\beta=1$',r'$\beta=1.4\ (\approx\sqrt{2})$'])):
    cf=ax.contourf(ALPHA_GRID*100,XI_GRID,Z,levels=fill_levels,cmap='viridis',extend='both')
    cs=ax.contour(ALPHA_GRID*100,XI_GRID,Z,levels=line_levels,colors='#333333',linewidths=.85)
    ax.clabel(cs,inline=True,fontsize=9,fmt='%d')
    ax.set_xlim(12,20);ax.set_ylim(10,40);ax.set_xticks([12,14,16,18,20]);ax.set_yticks([10,15,20,25,30,35,40])
    ax.set_title(title,fontsize=21,pad=10);ax.set_xlabel(r'组合壁板含钢率 $\alpha$ / %',fontsize=15,labelpad=8)
    if k==0: ax.set_ylabel(r'组合壁板宽厚比 $\xi$',fontsize=17,labelpad=8)
    else: ax.set_yticklabels([])
    ax.tick_params(labelsize=11.5,length=5,width=1.0)
cb=fig.colorbar(cf,cax=cax);cb.ax.tick_params(labelsize=10.5);cb.set_label(r'壁板轴压承载效率 $\eta_w$ / m',fontsize=15,labelpad=10)
p2=OUT/'图3.2-2_总含钢率12至20_重算'
fig.savefig(str(p2)+'.png',dpi=360,bbox_inches='tight');fig.savefig(str(p2)+'.pdf',bbox_inches='tight');fig.savefig(str(p2)+'.svg',bbox_inches='tight');plt.close(fig)

# ---- Fig 3.2-3 ----
fig=plt.figure(figsize=(16.8,10.0))
gs=fig.add_gridspec(2,6,left=.073,right=.875,bottom=.11,top=.915,hspace=.50,wspace=.58)
axs=[fig.add_subplot(gs[0,0:2]),fig.add_subplot(gs[0,2:4]),fig.add_subplot(gs[0,4:6]),fig.add_subplot(gs[1,1:3]),fig.add_subplot(gs[1,3:5])]
matZ=[]
for name,(fy,fc,Ec) in MATS.items():
    Z=np.empty_like(AF)
    for i,xi in enumerate(XI_GRID):
        for j,A in enumerate(ALPHA_GRID):
            Z[i,j]=wall_face(float(xi),float(AF[i,j]),1.,fy,fc,Ec)['eta_wall']
    matZ.append(Z)
allz=np.concatenate([z.ravel() for z in matZ]);flo=math.floor(allz.min()/100)*100;fhi=math.ceil(allz.max()/100)*100
fill_levels=np.linspace(flo,fhi,36);line_levels=np.arange(math.ceil(flo/300)*300,math.floor(fhi/300)*300+1,300)
last=None
for idx,(ax,name,Z) in enumerate(zip(axs,MATERIALS,matZ)):
    last=ax.contourf(ALPHA_GRID*100,XI_GRID,Z,levels=fill_levels,cmap='viridis',extend='both')
    lv=line_levels[(line_levels>=Z.min())&(line_levels<=Z.max())]
    cs=ax.contour(ALPHA_GRID*100,XI_GRID,Z,levels=lv,colors='#2b2b2b',linewidths=.9)
    ax.clabel(cs,inline=True,fontsize=8.8,fmt='%d')
    ax.set_xlim(12,20);ax.set_ylim(10,40);ax.set_xticks([12,14,16,18,20]);ax.set_yticks([10,20,30,40])
    ax.set_title(f'({chr(97+idx)}) {name}',fontsize=18,pad=10);ax.set_xlabel(r'组合壁板含钢率 $\alpha$ / %',fontsize=15,labelpad=8)
    if idx in (0,3): ax.set_ylabel(r'组合壁板宽厚比 $\xi$',fontsize=15,labelpad=10)
    ax.tick_params(labelsize=11.5,length=5,width=1.0)
cax=fig.add_axes([.922,.20,.022,.61]);cb=fig.colorbar(last,cax=cax);cb.set_label(r'壁板轴压承载效率 $\eta_w$ / m',fontsize=15,labelpad=11);cb.ax.tick_params(labelsize=10.5)
p3=OUT/'图3.2-3_总含钢率12至20_重算'
fig.savefig(str(p3)+'.png',dpi=360,bbox_inches='tight');fig.savefig(str(p3)+'.pdf',bbox_inches='tight');fig.savefig(str(p3)+'.svg',bbox_inches='tight');plt.close(fig)

# ---- trends ----
summ=[]
for name in MATERIALS:
    for xi in XIS:
        s=df[(df['材料组合']==name)&(df.xi==xi)].sort_values('总含钢率alpha/%')
        y=s['eta_w/m'].to_numpy(); a=s['总含钢率alpha/%'].to_numpy(); j=int(np.argmax(y));d=np.diff(y)
        trend='单调增加' if np.all(d>0) else '单调降低' if np.all(d<0) else '存在转折/内部极值'
        summ.append([name,xi,y[0],y[-1],100*(y[-1]/y[0]-1),a[j],y[j],trend])
sdf=pd.DataFrame(summ,columns=['材料组合','xi','eta@12%','eta@20%','12→20%变化/%','较优总含钢率/%','较优eta','趋势'])
sdf.to_csv(OUT/'图3.2-1_12至20趋势汇总.csv',index=False,encoding='utf-8-sig')

# ---- Fig 3.3-1 ----
XI_BOX=[15,20,30,40,50]
BETA_BOX=np.linspace(.5,6.0,221)
A_SCAN=np.linspace(.12,.20,81)
boxrows=[]
curves={}
for xi in XI_BOX:
    ys=[]; opts=[]; modes=[]
    for beta in BETA_BOX:
        vals=[]
        for A in A_SCAN:
            z=box_total(xi,float(A),float(beta))
            vals.append(z['eta_box'])
        j=int(np.argmax(vals)); Aopt=float(A_SCAN[j]); z=box_total(xi,Aopt,float(beta))
        ys.append(z['eta_box']);opts.append(Aopt);modes.append(z['m'])
        boxrows.append([xi,beta,Aopt*100,z['alpha_face']*100,z['nr'],z['eta_box'],z['N'],z['gl'],z['gr'],z['ring_fraction'],z['m']])
    curves[xi]=(np.array(ys),np.array(opts),np.array(modes))
bdf=pd.DataFrame(boxrows,columns=['xi','beta','较优总含钢率/%','连续钢面板比例/%','PBL总肋数','完整柱比承载力eta/m','N/B2','纵向重量归一值','环板重量归一值','环板重量占比','m'])
bdf.to_csv(OUT/'图3.3-1_总含钢率12至20_包络逐点.csv',index=False,encoding='utf-8-sig')

# fixed configs for panel b
fixed=[(20,.12,'#1f77b4',r'$\xi=20,\ \alpha=12\%$'),(40,.20,'#d62728',r'$\xi=40,\ \alpha=20\%$')]
fig,axs=plt.subplots(1,2,figsize=(15.5,6.3),dpi=220)
colors_box={15:'#1f77b4',20:'#ff7f0e',30:'#2ca02c',40:'#d62728',50:'#9467bd'}
for xi in XI_BOX:
    y,op,mm=curves[xi]
    axs[0].plot(BETA_BOX,y,color=colors_box[xi],lw=2.0,label=fr'$\xi={xi}$')
    # visible computation markers every 0.5 beta
    bm=np.arange(.5,6.01,.5); ym=np.interp(bm,BETA_BOX,y)
    axs[0].plot(bm,ym,'o',ms=3.8,color=colors_box[xi])
axs[0].set_xlim(.5,6.0);axs[0].set_xticks(np.arange(.5,6.01,.5));axs[0].set_xlabel(r'板格长宽比 $\beta=L_D/b_c$',fontsize=12.5);axs[0].set_ylabel(r'完整柱比承载力 $\eta$ / m',fontsize=12.5);axs[0].set_title('(a) 完整柱承载效率',fontsize=13.5,pad=12)
axs[0].legend(loc='upper center',bbox_to_anchor=(.5,1.0),ncol=3,frameon=False,fontsize=9.5)
axs[0].tick_params(labelsize=9.5,direction='in')
for xi,A,c,label in fixed:
    bs=np.linspace(.5,2,121);Ns=[];Ws=[]
    for bta in bs:
        z=box_total(xi,A,float(bta));Ns.append(z['N']);Ws.append(z['W'])
    Ns=np.array(Ns);Ws=np.array(Ws)
    axs[1].plot(bs,Ns/Ns[0],color=c,lw=2.0,ls='-',label=label+' 承载力')
    axs[1].plot(bs,Ws/Ws[0],color=c,lw=2.0,ls='--',label=label+' 自重')
axs[1].set_xlim(.5,2.0);axs[1].set_xticks([.5,1.0,1.5,2.0]);axs[1].set_ylim(.78,1.02);axs[1].set_xlabel(r'板格长宽比 $\beta=L_D/b_c$',fontsize=12.5);axs[1].set_ylabel('归一化值',fontsize=12.5);axs[1].set_title('(b) 稳定承载—构造自重竞争',fontsize=13.5,pad=12);axs[1].legend(loc='upper center',bbox_to_anchor=(.5,1.0),ncol=2,frameon=False,fontsize=8.8);axs[1].tick_params(labelsize=9.5,direction='in')
for ax in axs:
    for sp in ax.spines.values():sp.set_linewidth(1.1)
fig.tight_layout(w_pad=2.2)
p33=OUT/'图3.3-1_总含钢率12至20_重算'
fig.savefig(str(p33)+'.png',dpi=360,bbox_inches='tight');fig.savefig(str(p33)+'.pdf',bbox_inches='tight');fig.savefig(str(p33)+'.svg',bbox_inches='tight');plt.close(fig)

# 3.3 summary values
sumrows=[]
for xi in XI_BOX:
    y,op,mm=curves[xi]
    for bta in [.5,1.0,1.4,2.0,3.0,6.0]:
        k=int(np.argmin(abs(BETA_BOX-bta)))
        sumrows.append([xi,float(BETA_BOX[k]),float(y[k]),float(op[k]*100),int(mm[k])])
pd.DataFrame(sumrows,columns=['xi','beta','eta_box/m','较优总含钢率/%','m']).to_csv(OUT/'图3.3-1_代表点汇总.csv',index=False,encoding='utf-8-sig')

# fixed response summary
fixrows=[]
for xi,A,_,_ in fixed:
    z0=box_total(xi,A,.5)
    for bta in [1.0,1.4,2.0]:
        z=box_total(xi,A,bta)
        fixrows.append([xi,A*100,bta,z['N']/z0['N'],z['W']/z0['W'],z['eta_box']/z0['eta_box'],z['m']])
pd.DataFrame(fixrows,columns=['xi','总含钢率/%','beta','承载力归一化','自重归一化','eta归一化','m']).to_csv(OUT/'图3.3-1_固定构造归一化.csv',index=False,encoding='utf-8-sig')

# ---- manuscript text values ----
# helpers
def sval(mat,xi,A):
    s=df[(df['材料组合']==mat)&(df.xi==xi)&(np.isclose(df['总含钢率alpha/%'],A*100))]
    return float(s['eta_w/m'].iloc[0])
def pct(a,b): return 100*(b/a-1)

# current paragraph replacements
doc=Document(SRC)
paras={p.text.strip():p for p in doc.paragraphs if p.text.strip()}
# exact replacement by starts to be robust
newtexts={
16:'组合壁板承载效率既取决于材料组成，也受局部稳定影响。壁板层采用轴压承载效率η_w=P_u/g_w，其中g_w为单块组合壁板单位长度自重，含钢率α按连续钢面板与PBL加劲肋的钢材面积之和占组合壁板截面面积的比例计算。若将总含钢率降低至10%，反解得到的两侧连续钢面板总厚度占比仅约3.6%～3.7%；当α=12%时，该比例约为5.8%，与前述连续钢面板构造下限基本一致。因此，后续统一取α=12%～20%，在给定α后反求连续钢面板厚度并按3.1节间距约束确定PBL肋板数量。选取Q235—UC180、Q355—UC180、Q420—UC180、Q355—UC120和Q355—C60五种材料组合，β=1时的计算结果见图3.2-1。',
18:'图3.2-1 不同材料组合下组合壁板轴压承载效率随含钢率的变化',
19:'注：β=1；含钢率α计入连续钢面板与PBL加劲肋全部钢量；圆点为实际整数PBL肋板数量对应的计算状态。',
20:f'材料组合改变了含钢率对承载效率的作用方向。以ξ=20为例，α由12%增至20%时，Q235—UC180、Q355—UC180和Q420—UC180的η_w分别变化{pct(sval("Q235–UC180",20,.12),sval("Q235–UC180",20,.20)):+.2f}%、{pct(sval("Q355–UC180",20,.12),sval("Q355–UC180",20,.20)):+.2f}%和{pct(sval("Q420–UC180",20,.12),sval("Q420–UC180",20,.20)):+.2f}%；固定钢材为Q355后，UC180、UC120和C60对应变化分别为{pct(sval("Q355–UC180",20,.12),sval("Q355–UC180",20,.20)):+.2f}%、{pct(sval("Q355–UC120",20,.12),sval("Q355–UC120",20,.20)):+.2f}%和{pct(sval("Q355–C60",20,.12),sval("Q355–C60",20,.20)):+.2f}%。随着ξ增大，提高含钢率的局部稳定收益逐渐增强。',
21:'这种转变来自材料效率与局部稳定收益的竞争。UC180的抗压强重比高于Q235和Q355钢，局部稳定影响较小时，提高含钢率会降低UHPC在受压截面中的比例，材料层面的单位自重承载能力随之下降；钢材强度提高至Q420，或填充材料由UC180降为UC120、C60后，这一材料代价逐渐减弱并转化为收益。随着ξ增大，局部稳定折减增强，较高含钢率对应更厚的外缘钢面板，抗弯刚度和弹性屈曲荷载随之提高，高效配置因而向较高含钢率迁移。',
22:'壁板宽厚比ξ和板格长宽比β进一步改变局部稳定程度。以Q355—UC180为代表，图3.2-2给出了α=12%～20%时不同β条件下η_w在(ξ，α)平面内的分布。',
25:'注：三幅图采用统一色标，横坐标为计入PBL加劲肋后的组合壁板总含钢率α，等值线间隔为300 m。',
27:'材料强度改变后，高效配置区域也随之变化。β=1时五种材料组合在(ξ，α)平面内的η_w分布见图3.2-3。',
30:'注：五幅图采用统一色标，含钢率范围为12%～20%，等值线间隔与图3.2-2一致。',
31:'沿Q235—UC180、Q355—UC180至Q420—UC180的钢材强度序列，高效配置区域逐步向较高含钢率扩展；固定钢材为Q355后，填充材料由UC180变为UC120和C60也呈现相同迁移方向。随着ξ增大，各材料组合均表现出通过提高含钢率、增加外缘钢面板比例来减小稳定损失的趋势。由此可见，材料强度不仅改变承载效率水平，也改变材料配置与局部稳定之间的平衡位置。',
35:'计算取ξ=15、20、30、40和50，β在0.5～6.0范围内变化，并将组合壁板总含钢率统一限制在12%～20%。图3.3-1(a)给出各β和ξ条件下搜索α所得的较高比承载力包络；图3.3-1(b)选取ξ=20、α=12%和ξ=40、α=20%两组代表构造，保持钢材配置不变，仅改变β，以分离环板间距对纵向稳定承载和总自重的影响。',
38:'注：材料采用Q355—UC180；(a)为α=12%～20%范围内的较高比承载力包络；(b)分别固定ξ=20、α=12%和ξ=40、α=20%，承载力与自重均以β=0.5时的数值归一化。'
}
# fill 26,39,40 from calculated values
zA=[box_total(40,.12,b) for b in [.5,1.0,1.4]]
newtexts[26]=f'较高η_w主要分布在较小ξ区域。ξ较小时稳定系数接近1，UC180的材料效率能够较充分发挥；随着ξ增大，局部稳定折减增强，较高含钢率逐渐成为维持承载效率的有利配置。β的作用呈非单调性：ξ=40、α=12%时，β=0.5、1.0和1.4对应η_w分别为{zA[0]["eta_wall"]:.2f}、{zA[1]["eta_wall"]:.2f}和{zA[2]["eta_wall"]:.2f} m。板格长度变化会使不同纵向半波数对应的弹性屈曲荷载交替成为控制值，因此增大β并不对应单一方向的效率变化。'
# beta=1 envelope values
vals1=[]
for xi in XI_BOX:
    y,op,mm=curves[xi];k=int(np.argmin(abs(BETA_BOX-1.0)));vals1.append(y[k])
newtexts[39]='完整柱较高比承载力仍随壁板宽薄化而降低。β=1.0时，ξ=15、20、30、40和50对应的较高比承载力分别为'+ '、'.join(f'{v:.2f}' for v in vals1)+' m。较小ξ下局部稳定折减有限，材料效率可较充分转化为完整柱效率；随着ξ增大，稳定承载损失逐渐增强，即使提高含钢率，单位自重承载效率仍明显下降。'
# key beta 0.5->2 envelope and fixed changes
def env_at(xi,bta):
    y,op,mm=curves[xi];k=int(np.argmin(abs(BETA_BOX-bta)));return y[k],op[k],mm[k]
e20a=env_at(20,.5);e20b=env_at(20,2.0);e50a=env_at(50,.5);e50_1=env_at(50,1.0);e50b=env_at(50,2.0)
z20_05=box_total(20,.12,.5);z20_2=box_total(20,.12,2.0);z40_05=box_total(40,.20,.5);z40_2=box_total(40,.20,2.0)
newtexts[40]=f'环板间距的影响取决于横向构造减重与纵向稳定承载损失的相对幅度。沿图3.3-1(a)的较高效率包络，ξ=20时β由0.5增至2.0，比承载力由{e20a[0]:.2f} m提高至{e20b[0]:.2f} m；ξ=50时则由{e50a[0]:.2f} m降至β=1.0时的{e50_1[0]:.2f} m，β=2.0时为{e50b[0]:.2f} m。固定构造计算表明，ξ=20、α=12%时，β由0.5增至2.0后纵向轴压承载力变化{100*(z20_2["N"]/z20_05["N"]-1):+.2f}%，总自重变化{100*(z20_2["W"]/z20_05["W"]-1):+.2f}%，比承载力变化{100*(z20_2["eta_box"]/z20_05["eta_box"]-1):+.2f}%；ξ=40、α=20%时相应变化分别为{100*(z40_2["N"]/z40_05["N"]-1):+.2f}%、{100*(z40_2["W"]/z40_05["W"]-1):+.2f}%和{100*(z40_2["eta_box"]/z40_05["eta_box"]-1):+.2f}%。因此，较宽薄壁板中控制半波数切换和稳定折减增强，会使承载损失与环板减重收益之间的竞争更为明显。'

for i,p in enumerate(doc.paragraphs):
    if i in newtexts:
        p.text=newtexts[i]
# ensure no old 29% range remains
for p in doc.paragraphs:
    t=p.text
    t=t.replace('约12%～29%','12%～20%').replace('12.3%～28.2%','12%～20%').replace('29.02%','20%')
    if t!=p.text:p.text=t

tmp=OUT/'tmp.docx';doc.save(tmp)
# replace figures in docx media mapping inherited from source
imgmap={'word/media/image2.png':Path(str(p2)+'.png'),
        'word/media/image5.png':Path(str(p1)+'.png'),
        'word/media/image6.png':Path(str(p3)+'.png'),
        'word/media/image3.png':Path(str(p33)+'.png')}
with zipfile.ZipFile(tmp,'r') as zin, zipfile.ZipFile(DEST,'w',zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        if item.filename in imgmap:
            zout.writestr(item,imgmap[item.filename].read_bytes())
        else:
            zout.writestr(item,zin.read(item.filename))

# concise calculation report
with open(OUT/'重算说明.md','w',encoding='utf-8') as f:
    f.write('# 第三章含钢率12%～20%统一重算\n\n')
    f.write('含钢率α定义为组合壁板中连续钢面板与PBL加劲肋全部钢材面积占比。给定目标α后，按PBL与连续钢面板等厚、两侧交错、单侧相邻肋板间距≤30t_s的规则反求连续钢面板厚度，并选取满足约束的最少PBL肋数分支。\n\n')
    f.write('选择12%作为下限的原因：α=12%时，在ξ=10～50范围内两侧连续钢面板总厚度占比约5.76%～5.90%，基本保持原分析中约6%的面板构造下限；α=10%时该比例仅约3.61%～3.72%，构造性质明显改变。\n\n')
    f.write('图3.2-1、图3.2-2、图3.2-3和图3.3-1均已使用相同的α=12%～20%定义域重新计算。\n')
print('DEST',DEST)
print('OUT',OUT)
print('3.3 beta=1',vals1)
print('3.3 paragraph40',newtexts[40])

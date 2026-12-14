import csv,itertools,math,collections,heapq,os,json,time
import numpy as np
from pathlib import Path
OUT=Path('/mnt/data/V46_钢箱第2章交叉计算');OUT.mkdir(exist_ok=True)
E=206000.;nu=.30;GAMMA=78.5; B0=H0=6000.; WEBD=200.; TD=16.;
FY=(235.,355.,390.,420.)
EPS=1e-10

def rho_calc(k,wt,fy):
    if k<=0 or not math.isfinite(k):return float('nan')
    lam=1.05*wt*math.sqrt(fy/(E*k))
    if lam<=.4: return 1.0
    eps=.8*(lam-.4)
    A=1+(1+eps)/lam**2
    return max(0,min(1,.5*(A-math.sqrt(max(0,A*A-4/lam**2)))))

def k_plate(alpha):return (alpha+1/alpha)**2 if alpha<1 else 4.
def glstar(n, delta, alpha, gamma_l):
    alpha0=(1+n*gamma_l)**.25
    if alpha<=alpha0:return (4*n*n*(1+n*delta)*alpha*alpha-(alpha*alpha+1)**2)/n
    return (((2*n*n*(1+n*delta)-1)**2)-1)/n

def kflex(alpha,n,gl,delta,gt=0,nt=0):
    if nt==0: cutoff=(1+n*gl)**.25
    else: cutoff=((1+n*gl)/(1+(nt+1)*gt))**.25
    if alpha<=cutoff:
        return ((1+alpha**2)**2+n*gl+((nt+1)*gt*alpha**4 if nt else 0))/(alpha**2*(1+n*delta))
    return 2*(1+math.sqrt((1+n*gl)*(1+(nt+1)*gt if nt else 1)))/(1+n*delta)

def geom(xi,nl,mu,rl):
    ts=B0/(2+(nl+1)*xi+nl*mu)
    Bs=B0-2*ts
    tl=mu*ts if nl else 0.0; hl=rl*tl if nl else 0.0
    p=xi*ts
    Am=4*ts*(B0-ts);Al=4*nl*tl*hl; Ac=4*ts*ts
    Aflat=4*Bs*ts
    Vd=((Bs*Bs)-(Bs-2*WEBD)**2)*TD
    # outer support to first rib center, and spacings of internal centers
    widths=([p+tl/2]+[p+tl]*(nl-1)+[p+tl/2]) if nl else [Bs]
    return locals()

def calc(fy,L,xi,nl,mu,rl,nt,mt,rt,phase='coarse'):
    z=geom(xi,nl,mu,rl);ts=z['ts'];Bs=z['Bs'];tl=z['tl'];hl=z['hl'];p=z['p'];Am=z['Am'];Al=z['Al'];Ac=z['Ac'];Vd=z['Vd'];widths=z['widths'];n=nl+1
    tt=mt*ts if nt else 0.;ht=rt*tt if nt else 0.; at=L/(nt+1)
    valid_geo = ts>=8-1e-8 and Bs>2*WEBD and (nl==0 or (tl>=8-1e-8 and hl<Bs/2)) and (nt==0 or (tt>=8-1e-8 and ht<Bs/2))
    # For full-through longitudinal bars, assume slotted transverse bar, require remaining continuous web at intersections
    slot_ok=nt==0 or nl==0 or ht>hl+1e-9
    # Conservative slot-section rigidity for local transverse bending; geometric consistency of net material volume
    Itgross=tt*((ht+ts/2)**3-(ts/2)**3)/3 if nt else 0.
    Itnet=tt*max(0,(ht+ts/2)**3-((hl if nl else 0)+ts/2)**3)/3 if nt else 0.
    D=E*ts**3/(12*(1-nu**2))
    gt=E*Itnet/(L*D) if nt else 0.
    Vt=4*nt*tt*(Bs*ht-nl*tl*min(hl,ht)) if nt else 0.
    g_m=GAMMA*Am*1e-6;g_l=GAMMA*Al*1e-6;g_t=GAMMA*Vt/L*1e-6;g_d=GAMMA*Vd/L*1e-6
    g=g_m+g_l+g_t+g_d
    rlmax=min(10,12*math.sqrt(345/fy));rtmax=rlmax
    rib_geom=(nl==0 or (5-1e-9<=rl<=rlmax+1e-9)) and (nt==0 or (5-1e-9<=rt<=rtmax+1e-9))
    Ic=tl*((hl+ts/2)**3-(ts/2)**3)/3 if nl else 0.
    gl=E*Ic/(Bs*D) if nl else 0.
    delta=tl*hl/(Bs*ts) if nl else 0.
    alpha=L/Bs
    gs=glstar(n,delta,alpha,gl) if nl else float('nan')
    area_req=Bs*ts/(10*n) if nl else 0
    area_margin=tl*hl-area_req if nl else float('nan')
    long_state=('R' if gl>=gs else 'F') if nl else '0'
    gtstar=(1+n*gs)/(4*(at/Bs)**3) if nl and nt else (1/(4*(at/Bs)**3) if nt else float('nan'))
    trans_state=('R' if gt>=gtstar else 'F') if nt else '0'
    branch=long_state+trans_state
    valid_area=(long_state!='R' or nl==0 or area_margin>=-1e-9)
    cheng_spacing=(nl and xi+mu<=22+1e-9)
    # actual plate branch
    valid_branch=True; note='';formula=''; k=float('nan'); kspan=float('nan'); alphaL=alpha
    effective_note=''; Aml=float('nan');All=float('nan');Aeff=float('nan');rho=float('nan');exactness=''
    post_long=long_state
    if nl==0 and nt==0:
        formula='B.0.1-2';k=k_plate(alpha);rho=rho_calc(k,Bs/ts,fy)
        Aml=4*Bs*ts*rho;All=0;exactness='N0_norm';branch='N0'
    elif nl==0:
        # Transverse stiffening of an un-stiffened plate is a geometry-specialized case; use conservative no transverse benefit below threshold.
        if trans_state=='R':
            k=k_plate(at/Bs);formula='B.0.1-2_transverse_rigid';exactness='NTR_conditional'
        else:
            k=k_plate(alpha);formula='B.0.1-2_transverse_ignored';exactness='NTF_lower'
        rho=rho_calc(k,Bs/ts,fy);Aml=4*Bs*ts*rho;All=0;branch='N'+trans_state
    elif long_state=='R':
        if nt==0: branch='R0';aa=L; formula='B.0.1-2_rigid_long_cells'; exactness='norm_cell'
        elif trans_state=='R': branch='RR';aa=at;formula='B.0.1-2_rigid_both_cells';exactness='norm_cell'
        else: branch='RF';aa=L;formula='B.0.1-2_ignored_flexible_transverse';exactness='RF_lower'
        rho_l=[rho_calc(k_plate(aa/w),w/ts,fy) for w in widths]
        Aml=4*ts*sum(w*r for w,r in zip(widths,rho_l)); All=Al
        rho=Aml/(4*Bs*ts);k=min(k_plate(aa/w) for w in widths)
    elif long_state=='F':
        if nt==0: branch='F0';formula='B.0.1-4';k=kflex(alpha,n,gl,delta)
        elif trans_state=='F': branch='FF';formula='B.0.1-8';k=kflex(alpha,n,gl,delta,gt,nt)
        else:
            # rigidity of cross stiffeners divides length; longitudinal requires recalculation
            gl_seg=glstar(n,delta,at/Bs,gl)
            if gl < gl_seg:
                branch='FR';post_long='F';formula='B.0.1-4_after_transverse_split';k=kflex(at/Bs,n,gl,delta)
            else:
                branch='FR';post_long='R';formula='B.0.1-2_after_split_R';
                rho_l=[rho_calc(k_plate(at/w),w/ts,fy) for w in widths]
                Aml=4*ts*sum(w*r for w,r in zip(widths,rho_l)); All=Al
                rho=Aml/(4*Bs*ts);k=min(k_plate(at/w) for w in widths)
                exactness='FR_postR_area_conditional'
        if not exactness:
            rho=rho_calc(k,Bs/ts,fy);Aml=4*Bs*ts*rho
            # V45 terminal-band conditional spatial intersections of each longitudinal rib; retain as estimate, plus lower/upper bounds
            r_positions=[(j+1)*p+(j+.5)*tl for j in range(nl)]
            bands=((0,.5*rho*Bs),(Bs-.5*rho*Bs,Bs))
            overlap=0
            for xp in r_positions:
                low=xp-tl/2;up=xp+tl/2
                overlap+=sum(max(0,min(up,b1)-max(low,b0)) for b0,b1 in bands)
            All=4*overlap*hl
            exactness='soft_endbands_conditional';effective_note='V45边界有效带情景；不是规范逐道实体面积最终核定'
    Aeff=Aml+All+Ac
    N=fy*Aeff/1000;eta=N/g if g else float('nan');bound=fy*1000/GAMMA
    # For flexible ribs, rigorous lower and upper limits on count; conditional in main eta
    if long_state=='F' and post_long=='F':
        lowA=Aml+Ac;highA=Aml+Al+Ac;etalow=fy*lowA/1000/g;etahi=fy*highA/1000/g
    else: etalow=eta;etahi=eta
    if exactness in ('RF_lower','NTF_lower'):
        # not an upper bound, k contribution of transverse omitted
        etalow=eta;etahi=float('nan')
    dimensionless=eta/bound
    feasible=bool(valid_geo and slot_ok and rib_geom and valid_area and math.isfinite(eta) and eta<=bound*(1+1e-8))
    if not valid_geo:note+='geometry_or_min_thickness;'
    if not slot_ok:note+='slotted_rib_no_continuous_web;'
    if not rib_geom:note+='rib_ht_ratio;'
    if not valid_area:note+='rigid_long_area_requirement_fail;'
    if eta>bound*(1+1e-8):note+='physical_eta_upper_bound;'
    if exactness.endswith('conditional'):note+='conditional_effective_area_or_support;'
    if exactness.endswith('lower'):note+='transverse_rib_ignored_lower_estimate;'
    if not note:note='geometrically_and_normatively_screened'
    return dict(phase=phase,fy=fy,L=L,L_B0=L/B0,xi_s=xi,nl=nl,mu_l=mu,r_l=rl,nt=nt,mu_t=mt,r_t=rt,
        Bs=Bs,ts=ts,ps=p,tl=tl,hl=hl,tt=tt,ht=ht,at=at,area_m=Am,area_l=Al,area_c=Ac,
        Al_single=tl*hl,Al_min=area_req,area_margin=area_margin,gamma_l=gl,gamma_l_star=gs,
        gamma_l_ratio=gl/gs if nl and gs>0 else float('nan'),gamma_t=gt,gamma_t_star=gtstar,
        gamma_t_ratio=gt/gtstar if nt and gtstar>0 else float('nan'),long_state=long_state,trans_state=trans_state,
        branch=branch,post_long=post_long,formula=formula,exactness=exactness,valid_geom=int(valid_geo),slot_ok=int(slot_ok),
        valid_rib_ratio=int(rib_geom),valid_rigid_area=int(valid_area),cheng_spacing=int(bool(cheng_spacing)),
        I_long=Ic,I_trans_net=Itnet,I_trans_gross=Itgross,Vt=Vt,Vd=Vd,
        k=k,rho=rho,area_m_eff=Aml,area_l_eff=All,area_eff=Aeff,
        N0_kN=fy*(Am+Al)/1000,Nu_kN=N,g_m=g_m,g_l=g_l,g_t=g_t,g_d=g_d,g_total=g,
        eta_m=eta,eta_lower_m=etalow,eta_upper_m=etahi,eta_div_steel_limit=dimensionless,
        feasible=int(feasible),calc_status=note)

FIELDS=list(calc(355.,1800.,20,2,.8,7.5,1,1.,7.5).keys())

def write_scan(grid,outpath,phase):
    t0=time.time();counter=collections.Counter();tot=0
    with open(outpath,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader()
        for fy,L,xi,nl,mu,rl,nt,mt,rt in grid:
            z=calc(fy,L,xi,nl,mu,rl,nt,mt,rt,phase)
            w.writerow(z); tot+=1
            counter[z['branch']]+=1;counter['feasible']+=z['feasible'];
            if z['feasible']:counter['feas_'+z['branch']]+=1
            if tot%100000==0:print('PASS',phase,tot,round(time.time()-t0,1),'s',flush=True)
    print('SCAN_DONE',phase,tot,round(time.time()-t0,1),'s',dict(counter),flush=True)
    return counter

def stage1():
    xis=(10,15,20,25,30,40,50,60,70,80)
    longs=(1,2,3,4,6,8)
    mus=(.6,.8,1.)
    rls=(5.,7.5,10.)
    # transverse ratio 4 alternatives x 3 heights, 0 / 1 / 2 internal
    def generate():
        for fy in FY:
          for L in (1800.,3000.,6000.):
           for xi in xis:
            yield fy,L,xi,0,0.,0.,0,0.,0.
            for nl,mu,rl in itertools.product(longs,mus,rls):
             yield fy,L,xi,nl,mu,rl,0,0.,0.
             for nt,mt,rt in itertools.product((1,2),(.8,1.,1.5,2.),(5.,7.5,10.)):
              yield fy,L,xi,nl,mu,rl,nt,mt,rt
    write_scan(generate(),OUT/'01_全参数原始计算母表.csv','coarse')

if __name__=='__main__':stage1()

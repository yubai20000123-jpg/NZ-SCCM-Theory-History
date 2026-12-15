# -*- coding: utf-8 -*-
"""T-web slenderness controlled diaphragm hD/B in [0.10,0.30].
Based on archived JTG no-Ritz + continuous-rib objective and the archived
full-annular-diaphragm line support proxy. Longitudinal domain corrected
n_l>=0, p=B/(n_l+1), p/t>=10 (no upper bound).
No modifications to other JTG or member-force models.
"""
import math, json, csv, os, sys, time
from collections import defaultdict
import numpy as np
from scipy.optimize import differential_evolution, minimize_scalar

E=206000.0
nu=0.3
GS=78.5
STEEL={'Q420':420.0,'Q355':355.0,'Q235':235.0}
BTS=[50,100,150,200,250]
TS=[16,20,24,28,32,36,40]
ALPHAS=[.5,.75,2.,3.,4.]

def even_lo(x):return int(2*math.ceil(x/2.-1e-12))
def even_hi(x):return int(2*math.floor(x/2.+1e-12))

def rho_lambda(lam):
    if lam<=.4:return 1.
    eps=.8*(lam-.4)
    z=1+(1+eps)/lam**2
    return max(0.,min(1.,.5*(z-math.sqrt(max(z*z-4/lam**2,0.)))))

def gamma_star(n,delta,alpha,gl):
    alpha0=(1+n*gl)**.25
    if alpha<=alpha0:
        return (4*n*n*(1+n*delta)*alpha**2-(alpha*alpha+1)**2)/n
    return (((2*n*n*(1+n*delta)-1)**2)-1)/n

def diaphragm_min(t,B,LD,nl,tl,hl,fy):
    """Exact minimum annular mass subject to original support proxy and
    hD/B in [.10,.30], even tD in [.4t,t], plus hD/tD<=30 sqrt(345/fy). Return ring fields, None if infeasible.
    """
    D=E*t**3/(12*(1-nu**2))
    n=nl+1
    delta=tl*hl/(B*t)
    gl=E*tl*hl**3/(3*B*D)
    alpha=LD/B
    glreq=gamma_star(n,delta,alpha,gl)
    gdreq=max(0.,(1+n*glreq)/(4*alpha**3))
    Ireq=gdreq*LD*D/E
    best=None
    T_WEB_LIMIT=30.0*math.sqrt(345.0/fy)
    for td in range(even_lo(.4*t),even_hi(t)+1,2):
        hd=max(.10*B,(3*Ireq/td)**(1./3.) if Ireq>0 else 0.)
        if hd>.30*B+1e-9 or hd>td*T_WEB_LIMIT+1e-9:continue
        gd=GS*4*(B*hd-hd*hd)*td/LD/1e6
        if best is None or gd<best['gD_kNm']-1e-12:
            best={'td_mm':td,'hd_mm':hd,'hd_over_B':hd/B,'gD_kNm':gd,
                  'ring_I_required_mm4':Ireq,'ring_I_actual_mm4':td*hd**3/3,
                  'ring_gamma_D_required':gdreq,'ring_gamma_l_required':glreq,
                  'ring_stiffness_ratio':td*hd**3/3/Ireq if Ireq>0 else 1e20}
    return best

def evaluate(par,meta=False):
    """par: grade,Bt,t,nl,tl,alpha,rr,rf,nt,tt (integer transverse size)."""
    gr,bt,t,nl,tl,alpha,rr,rf,nt,tt=par
    fy=STEEL[gr]; B=bt*t; p=B/(nl+1);LD=B*alpha; n=nl+1
    if p/t<10-1e-9 or rr<5-1e-9 or rr>10+1e-9 or rf<1-1e-9 or rf>1.2+1e-9:return None
    n0=max(0,math.ceil(LD/(2*p)-1e-10)-1)
    n1=math.floor(LD/(1.25*p)+1e-10)-1
    if n0>n1 or nt<n0 or nt>n1:return None
    ttlo=even_lo(max(.6*tl,.4*t)); tthi=even_hi(1.2*tl)
    if nt>0 and (tt<ttlo or tt>tthi or tt%2):return None
    if nt==0:tt=0;rf=1.
    hl=tl*rr;Al=tl*hl;ht=hl*rf if nt else 0.
    limit=12*math.sqrt(345/fy)
    if rr>limit+1e-8 or hl>=B/2 or (nt>0 and (ht/tt>limit+1e-8 or ht>=B/2)):return None
    ring=diaphragm_min(t,B,LD,nl,tl,hl,fy)
    if ring is None:return None
    D=E*t**3/(12*(1-nu**2));delta=Al/(B*t)
    gl=E*tl*hl**3/(3*B*D)
    area_ok=Al>=B*t/(10*n)-1e-8
    g0=GS*4*(B*t+nl*Al)/1e6
    gt=gt_req=0.;trig=False
    if nt==0:
        gl_req=gamma_star(n,delta,alpha,gl)
        lrig=(gl>=gl_req-1e-9 and area_ok)
        if lrig:
            k=4. if LD>=p else (LD/p+p/LD)**2; bp=p
        else:
            a0=(1+n*gl)**.25
            if alpha<=a0:k=((1+alpha**2)**2+n*gl)/(alpha**2*(1+n*delta))
            else:k=2*(1+math.sqrt(1+n*gl))/(1+n*delta)
            bp=B
        gT=0.
    else:
        at=LD/(nt+1)
        glreq_at=gamma_star(n,delta,at/B,gl)
        gt_req=(1+n*glreq_at)/(4*(at/B)**3)
        gt=E*tt*ht**3/(3*LD*D)
        trig=gt>=gt_req-1e-9
        a=at if trig else LD
        al=a/B
        gl_req=gamma_star(n,delta,al,gl)
        lrig=(gl>=gl_req-1e-9 and area_ok)
        if lrig:
            k=4. if a>=p else (a/p+p/a)**2;bp=p
        else:
            if trig:
                a0=(1+n*gl)**.25
                if al<=a0:k=((1+al**2)**2+n*gl)/(al**2*(1+n*delta))
                else:k=2*(1+math.sqrt(1+n*gl))/(1+n*delta)
            else:
                a0=((1+n*gl)/(1+(nt+1)*gt))**.25
                if al<=a0:k=((1+al**2)**2+n*gl+al**4*(nt+1)*gt)/(al**2*(1+n*delta))
                else:k=2*(1+math.sqrt((1+n*gl)*(1+(nt+1)*gt)))/(1+n*delta)
            bp=B
        gT=GS*4*(B*ht-ht*ht)*tt*nt/LD/1e6
    if k<=0:return None
    lam=1.05*(bp/t)*math.sqrt(fy/(E*k))
    rho=rho_lambda(lam)
    Nu=4*fy*(rho*B*t+nl*Al)/1000
    g=g0+gT+ring['gD_kNm']
    eta=Nu/g
    if not meta:return eta
    res={'grade':gr,'fy_MPa':fy,'B/t':bt,'t/mm':t,'B/mm':B,'n_l':nl,
        'chi_l':nl/bt,'p/t':p/t,'t_l/mm':tl,'h_l/mm':hl,'h_l/t_l':rr,
        'L_D/B':alpha,'n_t':nt,'t_t/mm':tt,'h_t/mm':ht,
        'h_t/h_l':rf,'gamma_l':gl,'gamma_l_required':gl_req,
        'gamma_t':gt,'gamma_t_required':gt_req,'longitudinal_rigid':int(lrig),
        'transverse_rigid':int(trig),'k_JTG':k,'lambda_JTG':lam,
        'rho':rho,'N_u/kN':Nu,'g0/(kN/m)':g0,'gT/(kN/m)':gT,
        'g/(kN/m)':g,'eta/m':eta}
    res.update(ring)
    res.update(hD_over_tD=ring['hd_mm']/ring['td_mm'],hD_over_tD_limit=30.*math.sqrt(345./fy),
               hD_height_cap=.3*B,ring_T_web_compliant=True)
    return res

def geometry_options(bt,t,nl):
    B=bt*t;p=B/(nl+1)
    for tl in range(even_lo(.6*t),even_hi(t)+1,2):
        for alpha in ALPHAS:
            LD=B*alpha
            n0=max(0,math.ceil(LD/(2*p)-1e-10)-1)
            n1=math.floor(LD/(1.25*p)+1e-10)-1
            if n0<=n1:
                yield tl,alpha,n0,n1

def scan_designs(gr,bt,t,nl,base=None):
    """Enumerate all integer outer designs with inexpensive deterministic
    internal seeds, then refine the promising designs. No physical changes."""
    limit=12*math.sqrt(345/STEEL[gr]);maxrr=min(10.,limit)
    seeds=[5.,5.75,6.5,7.5,8.5,9.5,maxrr]
    best=None; winners=[]
    if base and base.get('t/mm')==t and base.get('n_l')==nl:
        tlx=base['t_l/mm'];rrx=base['h_l/t_l'];rfx=base['h_t/mm']/(tlx*rrx) if base['n_t'] else 1.
        pars=(gr,bt,t,nl,tlx,base['L_D/B'],rrx,rfx,base['n_t'],base['t_t/mm'])
        val=evaluate(pars)
        if val is not None:best=(val,pars);winners.append((val,pars))
    for tl,alpha,n0,n1 in geometry_options(bt,t,nl):
        B=t*bt; LD=B*alpha
        ttlo=even_lo(max(.6*tl,.4*t));tthi=even_hi(1.2*tl)
        if tthi<ttlo:continue
        # A physical feasible longitudinal height scan; pick top candidates.
        promising=[]
        for rr in seeds:
            if rr>maxrr+1e-9 or tl*rr>=B/2:continue
            if diaphragm_min(t,B,LD,nl,tl,tl*rr,STEEL[gr]) is not None:promising.append(rr)
        if not promising:continue
        rrset=set([promising[0],promising[-1],promising[len(promising)//2]])
        candidates=[]
        if base and base.get('t/mm')==t and base.get('n_l')==nl and base.get('t_l/mm')==tl and abs(base.get('L_D/B')-alpha)<1e-9:
            rrset.add(base['h_l/t_l'])
        for rr in rrset:
            for nt in set([n0,n1,(n0+n1)//2]):
                for tt in ([0] if nt==0 else sorted(set([ttlo,tthi,even_lo((ttlo+tthi)/2)]))):
                    for rf in ([1.] if nt==0 else [1.,1.2]):
                        pars=(gr,bt,t,nl,tl,alpha,rr,rf,nt,tt)
                        score=evaluate(pars)
                        if score is not None:
                            candidates.append((score,pars))
        if not candidates:continue
        candidates.sort(key=lambda q:q[0],reverse=True)
        winners.extend(candidates[:2])
        if best is None or candidates[0][0]>best[0]:best=candidates[0]
    if best is None:return None
    # Top candidates from complete integer outer enumeration, not just a single outer.
    winners.sort(key=lambda q:q[0],reverse=True)
    selected=[];seen=set()
    for score,pars in winners:
        k=(pars[4],pars[5],pars[8],pars[9])
        if k in seen:continue
        selected.append((score,pars));seen.add(k)
        if len(selected)>=6:break
    for score,pars in selected:
        _,_,_,_,tl,alpha,rr,rf,nt,tt=pars
        # Refine continuous height h_l/t_l and h_t/h_l for each selected integer configuration.
        for rr_start in [rr]:
            def optr(x):
                v=evaluate((gr,bt,t,nl,tl,alpha,float(x),rf,nt,tt))
                return -v if v is not None else 1e9
            lo=5.;hi=maxrr
            res=minimize_scalar(optr,bounds=(lo,hi),method='bounded',options={'xatol':2e-3,'maxiter':65})
            # Branch discontinuities: best original + new min candidate.
            for ri in [rr,res.x,5.,maxrr]:
                if nt==0:
                    newpar=(gr,bt,t,nl,tl,alpha,float(ri),1.,nt,tt)
                    v=evaluate(newpar)
                    if v is not None and v>best[0]:best=(v,newpar)
                else:
                    def f2(x):
                        v=evaluate((gr,bt,t,nl,tl,alpha,float(ri),float(x),nt,tt))
                        return -v if v is not None else 1e9
                    fr=minimize_scalar(f2,bounds=(1.,1.2),method='bounded',options={'xatol':3e-3,'maxiter':16})
                    for rfv in [fr.x,rf,1.,1.1,1.2]:
                        newpar=(gr,bt,t,nl,tl,alpha,float(ri),float(rfv),nt,tt)
                        v=evaluate(newpar)
                        if v is not None and v>best[0]:best=(v,newpar)
    return evaluate(best[1],True)

if __name__=='__main__':
    t0=time.time();gr=sys.argv[1] if len(sys.argv)>1 else 'Q420'
    bts=[int(sys.argv[2])] if len(sys.argv)>2 else BTS
    with open(f'/mnt/data/{gr}_stage_results.json',encoding='utf8') as f: old_stage=json.load(f)
    bykey={(int(r['B/t']),int(r['t/mm']),int(r['n_l'])):r for r in old_stage if 'h_l/t_l' in r}
    outcomes=[];fail=[]
    for bt in bts:
        for nl in range(0,bt//10):
            for t in TS:
                rep=bykey.get((bt,t,nl))
                v=scan_designs(gr,bt,t,nl,rep)
                if v:outcomes.append(v)
                else:fail.append((gr,bt,t,nl))
            choices=[x for x in outcomes if x['B/t']==bt and x['n_l']==nl]
            best=max(choices,key=lambda x:x['eta/m']) if choices else None
            print(f'RUN {gr} bt={bt} nl={nl}/{bt//10-1}: '+('NONE' if best is None else f'eta={best["eta/m"]:.3f}, hD/B={best["hd_over_B"]:.3f}, td={best["td_mm"]}'),flush=True)
    print('ROWS',len(outcomes),'FAILED',len(fail),'elapsed',round(time.time()-t0,2))
    with open(f'/mnt/data/{gr}_Tweb_stage_results.json','w') as f:json.dump(outcomes,f,ensure_ascii=False,indent=1)
    with open(f'/mnt/data/{gr}_Tweb_fail.json','w') as f:json.dump(fail,f,ensure_ascii=False,indent=1)

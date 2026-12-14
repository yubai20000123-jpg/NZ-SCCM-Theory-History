"""No-fit controlled plastic reaction addition atop elastic-only seven RMS Mises core.
States w = wmax/t, epsilon >0 nominal compression, 7 spatial RMS Mises groups,
N and M recovered by polynomial piecewise endpoints, global variation R_A+R_D=0.
Variants:
  elastic: reference purple, no stress in superyield trial intervals.
  const: at yielded interval retain stress of core/interface point (full-yield min RMS), piecewise constant.
  chord: piecewise linear superyield stress connecting RMS-radially-capped endpoints.
  membrane: retain plastic N of chord, discard plastic M (audit only).
  bending: retain plastic M of chord, discard plastic N (audit only).
  axial: retain longitudinal plastic stress from chord, suppress transverse/shear components (audit only).
These are CURRENT-STATE SURROGATES, not exact J2 return mapping or historic plasticity.
"""
import sys, os, time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import brentq
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import elastic_core_only as base
WTS=base.wts; H=base.H; C=base.C; E=base.E;FY=base.FY;B=base.B; h=base.h
VARIANTS=['elastic','const','chord','membrane','bending','axial']

def details(bt,w,ep,mode='chord',detail=False):
    t=B/bt; A=w*t/4.;A0=t/60
    eta=h*h*(2*A0*A+A*A); k=A*t*h*h
    deta=2*h*h*(A0+A); dk=t*h*h
    emid=np.column_stack((-np.full(7,ep)+eta*base.a[:,0],eta*base.a[:,1],eta*base.a[:,2]))
    s0=emid@C;s1=(k*base.b)@C
    dm0=(eta*base.err[:,:3])@C;dm1=(k*base.err[:,3:])@C
    aa=base.mquad(s1,s1)+2*base.mquad(s1,dm1)+k*k*base.V[:,2]
    bb=2*(base.mquad(s0,s1)+base.mquad(s0,dm1)+base.mquad(s1,dm0)+eta*k*base.V[:,1])
    cc=base.mquad(s0,s0)+2*base.mquad(s0,dm0)+eta*eta*base.V[:,0]
    lo,hi=base.core_interval(aa,bb,cc)
    # Complete superyield: the quadratic minimum is the limiting merge point (clipped to section).
    absent=(hi-lo)<1e-12
    xi=np.clip(-bb/(2*np.where(aa>1e-10,aa,1.)),-.5,.5)
    lo=np.where(absent,xi,lo);hi=np.where(absent,xi,hi)
    corelen=hi-lo;I1=(hi*hi-lo*lo)/2;I2=(hi**3-lo**3)/3
    ne=s0*corelen[:,None]+s1*I1[:,None]
    me=s0*I1[:,None]+s1*I2[:,None]
    def at(z):return s0+z[:,None]*s1
    def cap(z):
        sz=at(z);q=np.sqrt(np.maximum(aa*z*z+bb*z+cc,1e-30))
        return sz*np.minimum(1,FY/q)[:,None]
    z0=np.full(7,-.5);z1=np.full(7,.5)
    # at true core interface, qRMS=fy so cap==elastic exactly (except the no-core state)
    slo=cap(lo);shi=cap(hi);sdn=cap(z0);sup=cap(z1)
    def chord(left,right,sv,ev):
        width=right-left
        n=width[:,None]*(sv+ev)/2
        m=width[:,None]*((2*left+right)[:,None]*sv+(left+2*right)[:,None]*ev)/6
        return n,m
    if mode=='const':
        np_=slo*(lo+.5)[:,None]+shi*(.5-hi)[:,None]
        mp_=slo*((lo*lo-.25)/2)[:,None]+shi*((.25-hi*hi)/2)[:,None]
    elif mode=='elastic':
        np_=np.zeros_like(ne);mp_=np.zeros_like(me)
    else:
        nl,ml=chord(z0,lo,sdn,slo);nu,mu=chord(hi,z1,shi,sup)
        np_=nl+nu;mp_=ml+mu
        if mode=='membrane':mp_=np.zeros_like(mp_)
        if mode=='bending':np_=np.zeros_like(np_)
        if mode=='axial':np_[:,1:]=0.;mp_[:,1:]=0.
        if mode=='Nfull_Mx':mp_[:,1:]=0.
        if mode=='Nx_Mfull':np_[:,1:]=0.
    n=ne+np_;m=me+mp_
    Ra=deta*np.einsum('j,ji,ji->',WTS,base.a,n)
    Rd=dk*np.einsum('j,ji,ji->',WTS,base.b,m)
    P=-np.dot(WTS,n[:,0]);Pe=-np.dot(WTS,ne[:,0]);Pp=-np.dot(WTS,np_[:,0]);R=Ra+Rd
    out={'bt':bt,'w':w,'eps':ep,'variant':mode,'P':float(P),'P_elastic':float(Pe),'P_plastic':float(Pp),
         'R':float(R),'R_mem':float(Ra),'R_bend':float(Rd),
         'R_mem_elastic':float(deta*np.einsum('j,ji,ji->',WTS,base.a,ne)),
         'R_mem_plastic':float(deta*np.einsum('j,ji,ji->',WTS,base.a,np_)),
         'R_bend_elastic':float(dk*np.einsum('j,ji,ji->',WTS,base.b,me)),
         'R_bend_plastic':float(dk*np.einsum('j,ji,ji->',WTS,base.b,mp_)),
         'elastic_fraction':float(np.dot(WTS,corelen)),
         'full_yielded_fraction':float(np.dot(WTS,corelen<1e-12)),
         'min_elastic_core':float(np.min(corelen)),
         'max_elastic_core':float(np.max(corelen))}
    if detail:out.update({'lo':lo,'hi':hi,'n_elastic':ne,'n_plastic':np_,'m_elastic':me,'m_plastic':mp_,
                         's0':s0,'s1':s1,'aa':aa,'bb':bb,'cc':cc})
    return out

def roots(bt,w,variant,prev=None,gridpts=76):
    # Search bounded strain scale preserving extremely close roots; verify R=0, no sign jumps.
    egrid=np.r_[np.linspace(0,.0035,gridpts), np.linspace(.0035,.018,gridpts//2)]
    if prev is not None:
        egrid=np.r_[egrid,np.linspace(max(0.,prev-.0003),min(.018,prev+.0003),28)]
    egrid=np.unique(egrid)
    yy=np.array([details(bt,w,e,variant)['R'] for e in egrid]);rr=[]
    for a,b,fa,fb in zip(egrid[:-1],egrid[1:],yy[:-1],yy[1:]):
        if fa*fb<0:
            root=brentq(lambda e:details(bt,w,e,variant)['R'],a,b,xtol=2e-13)
            vr=details(bt,w,root,variant)
            if abs(vr['R'])<1e-7 and all(abs(root-e)>1e-9 for e in rr): rr.append(root)
    return sorted(rr)

def curve(bt,variant,wgrid):
    records=[];prev=None;stop=None
    for w in wgrid:
        ro=roots(bt,float(w),variant,prev)
        if not ro:
            stop=f'missing_root_at_{w:.5f}'
            break
        ep=min(ro,key=lambda e:abs(e-prev)) if prev is not None else min(ro)
        d=details(bt,float(w),ep,variant)
        d['root_count']=len(ro)
        d['strain_jump']=0 if prev is None else ep-prev
        records.append(d);prev=ep
    return records,stop

if __name__=='__main__':
    wgrid=np.linspace(.02,4,81)
    records=[]; summ=[];t0=time.time()
    for mode in VARIANTS:
        for bt in (60,80,90,100,125,150):
            cc,stop=curve(bt,mode,wgrid)
            records.extend(cc)
            if cc:
                pk=max(cc,key=lambda q:q['P']);last=cc[-1]
                item=dict(variant=mode,bt=bt,n=len(cc),peak_P=pk['P'],peak_w=pk['w'],last_w=last['w'],last_P=last['P'],stop=stop or 'complete',maxR=max(abs(v['R']) for v in cc),multi_roots=sum(v['root_count']>1 for v in cc))
            else:item=dict(variant=mode,bt=bt,n=0,stop=stop)
            summ.append(item)
            print(mode,bt,'n',item['n'],'peak',round(item.get('peak_P',float('nan')),2),'w',round(item.get('peak_w',float('nan')),3),'stop',item['stop'],'time',round(time.time()-t0,1),flush=True)
    pd.DataFrame(records).to_csv(ROOT/'six_variants_81point_paths.csv',index=False)
    pd.DataFrame(summ).to_csv(ROOT/'six_variants_summary.csv',index=False)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UCFT independent outward steel bays + shared-B / difference-mode condensation.

Reproducible RESEARCH trial (not a validated P_u design model).
- 2 steel faces: original S14 seven-B projected Mises chord (cap OFF by default)
- UHPC: repaired-sign B7 *reconstructed* three-channel conditional energy
- local B>0: unilateral outward OPEN gap, zero distributed contact pressure
- PBL: only baked into the existing clamped local function Psi; no invented spring
- unknown at fixed W: d, eta, Bbar, delta (or B+,B- exact reference)
- analytic delta elimination to first order; verified against exact full residual
- numerical derivatives only of scalar generalized UHPC energy; NO plate-area Gauss.

Run: python run_commonB.py --case BH050 --case BH100 --mode both
"""
from __future__ import annotations
import argparse, math, csv, json, time
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares, brentq
import s14_legacy_sevenB as s
import uhpc_reconstructed_b7 as u

HERE=Path(__file__).resolve().parent
E_S=s.Es; FY=s.fy
SCALING_D=0.003
SCALING_ETA=0.003

def uhpc_energy(b,W,d,eta):
    return u.energy(b,W,d,eta,0)

def denergy(b,W,d,eta):
    """Scalar potential derivatives (NOT spatial integration).
    Central differences with fixed dimensionally meaningful increments.
    """
    hd=1.e-7; he=1.e-7; hw=max(0.0001,b*2e-7)
    U,bad=uhpc_energy(b,W,d,eta)
    ed=(uhpc_energy(b,W,d+hd,eta)[0]-uhpc_energy(b,W,d-hd,eta)[0])/(2*hd)
    ee=(uhpc_energy(b,W,d,eta+he)[0]-uhpc_energy(b,W,d,eta-he)[0])/(2*he)
    ew=(uhpc_energy(b,W+hw,d,eta)[0]-uhpc_energy(b,W-hw,d,eta)[0])/(2*hw)
    return U,ed,ee,ew,bad

class Model:
    def __init__(self, cap_on=False, degree=6, n=5, m=4):
        self.cap_on=int(cap_on)
        self.n=n; self.m=m; self.degree=degree
        self.O,self.M,self.V,self.J=s.quarter_7_matrices(n,m,degree)
        self.means=s.analytic_mean_e(n,m)
        self.A0=s.ts/60.

    def steel_side(self,b,W,d,eta,B,side):
        return s.calc_steel_side(float(b),float(W),float(d),float(eta),float(B),int(side),
                                 self.A0,self.O,self.M,self.V,self.J,self.means,
                                 self.cap_on,self.n,self.m)

    def state(self,b,W,d,eta,bp,bm):
        _,dd,de,dw,invalid=denergy(b,W,d,eta)
        top=self.steel_side(b,W,d,eta,bp,+1)
        bot=self.steel_side(b,W,d,eta,bm,-1)
        area=b*b
        # W,eta, local B+, local B- virtual-work residuals. Unit N for RW,
        # other residuals have their own physical units, scaled only when solving.
        RW=0.5*dw+area*(top[0]+bot[0]+top[6]+bot[6])
        Reta=0.5*de+area*(top[1]+bot[1])
        Rp=area*(top[3]+top[7])
        Rm=area*(bot[3]+bot[7])
        # Axial reaction is recovered, not solved as additional variable.
        P_U=dd/(2*b)
        P_top=b*top[2];P_bottom=b*bot[2]
        norm=np.array([RW, Reta, Rp, Rm])/self.rscales(b)
        return dict(b=b,W=W,d=d,eta=eta,Bplus=bp,Bminus=bm,Bbar=(bp+bm)/2,
                    delta=(bp-bm)/2,PU_MN=P_U/1e6,Ptop_MN=P_top/1e6,
                    Pbottom_MN=P_bottom/1e6,P_MN=(P_U+P_top+P_bottom)/1e6,
                    RW_N=RW,Reta=Reta,Rplus_N=Rp,Rminus_N=Rm,
                    Rbar_N=Rp+Rm,Rdelta_N=Rp-Rm,
                    norm_W=norm[0],norm_eta=norm[1],norm_plus=norm[2],norm_minus=norm[3],
                    residual_norm=float(np.linalg.norm(norm)),
                    UHPC_exceeds_domain=bool(invalid),
                    plastic_fraction=(top[8]+bot[8])/2,
                    capacity_active_weight=(top[9]+bot[9])/2)

    @staticmethod
    def rscales(b):
        return np.array([b*FY*25.,b*b*E_S*.005,b*FY*25.,b*FY*25.])

    def local_stiffness(self,b,W,d,eta,Bbar,delta=0.,h=None):
        """Partial derivative ∂(Rplus-Rminus)/∂delta at held (W,d,eta,Bbar).
        No coupling to UHPC B because local gap is OPEN.
        """
        if h is None:h=max(1.e-4,2e-5*max(1.,Bbar))
        def local(B,side):
            a=self.steel_side(b,W,d,eta,B,side)
            return b*b*(a[3]+a[7])
        kp=(local(Bbar+delta+h,+1)-local(Bbar+delta-h,+1))/(2*h)
        km=(local(Bbar-delta+h,-1)-local(Bbar-delta-h,-1))/(2*h)
        return float(kp),float(km)

    def delta_explicit(self,b,W,d,eta,Bbar,clip=False):
        """First-order antisymmetric-mode elimination at delta=0.
        Returns raw delta. If outside physical interval mark out_of_bounds.
        No empirical difference penalty. K here may have either sign.
        """
        p=self.steel_side(b,W,d,eta,Bbar,+1)
        m=self.steel_side(b,W,d,eta,Bbar,-1)
        RP=b*b*(p[3]+p[7]);RM=b*b*(m[3]+m[7])
        kp,km=self.local_stiffness(b,W,d,eta,Bbar)
        den=kp+km
        scale=max(abs(kp),abs(km),1.)
        singular=abs(den)<1e-8*scale
        raw=float('nan') if singular else (RM-RP)/den
        bounds=not np.isfinite(raw) or abs(raw)>Bbar+1e-12
        value=float(np.clip(raw,-Bbar,Bbar)) if clip and np.isfinite(raw) else raw
        return dict(delta_linear=value,delta_raw=raw,Kplus_Npm=kp,Kminus_Npm=km,
                    diff_residual0_N=RP-RM,near_singular=singular,
                    outside_positive_cone=bounds)

    def delta_exact(self,b,W,d,eta,Bbar,delta_hint=0.,scan=16):
        """Exact antisymmetric equilibrium at fixed (W,d,eta,Bbar).

        Returns (delta, interior_root_found, number_of_brackets).
        Root is NOT a free extra global state; a *scalar* inner root remains.
        May be multivalued; nearest-to-hint root is chosen for reproducibility.
        """
        if Bbar<=1e-12:
            st=self.state(b,W,d,eta,0.,0.)
            return 0.,abs(st['Rdelta_N']/self.rscales(b)[2])<1e-7,0
        points=np.linspace(-Bbar,Bbar,scan+1)
        def rdiff(delta):
            plus=self.steel_side(b,W,d,eta,Bbar+delta,+1)
            minus=self.steel_side(b,W,d,eta,Bbar-delta,-1)
            return b*b*(plus[3]+plus[7]-minus[3]-minus[7])
        values=[rdiff(x) for x in points]
        roots=[]
        for i in range(scan):
            if values[i]==0.:roots.append(float(points[i]))
            if values[i]*values[i+1]<0:
                roots.append(float(brentq(rdiff,float(points[i]),float(points[i+1]),
                                         xtol=1e-11,rtol=1e-12)))
        if values[-1]==0.:roots.append(float(points[-1]))
        if not roots:
            j=int(np.argmin(abs(np.asarray(values))))
            return float(points[j]),False,0
        roots.sort(key=lambda v:abs(v-delta_hint))
        return roots[0],True,len(roots)

    def residual_raw(self,b,W,x):
        d,eta,bp,bm=x
        st=self.state(b,W,d,eta,bp,bm)
        return np.array([st['norm_W'],st['norm_eta'],st['norm_plus'],st['norm_minus']]),st

    def solve_full(self,b,W,seed=None,max_nfev=100):
        """Exact four-unknown root with B+,B- >=0. No fitted coefficients.
        For B=0 uses constrained KKT diagnostic; stored residual norms are NOT
        redefined to zero by an active-set trick.
        """
        scales=np.array([.003,.003,max(1.,b*.002),max(1.,b*.002)])
        lo=np.array([0.,-.008,0.,0.])/scales
        hi=np.array([.018,.008,.025*b,.025*b])/scales
        if seed is None:seed=[.0015,0.,.15,.15]
        z0=np.clip(np.asarray(seed)/scales,lo+1e-10,hi-1e-10)
        def fun(z):return self.residual_raw(b,W,z*scales)[0]
        so=least_squares(fun,z0,bounds=(lo,hi),method='trf',max_nfev=max_nfev,
                         ftol=1e-10,xtol=1e-10,gtol=1e-10)
        x=so.x*scales
        nr,st=self.residual_raw(b,W,x)
        # As a boundary check, open B=0 implies R_B >= 0 in the chosen potential convention.
        kkt_plus=(x[2]>1e-7 or st['Rplus_N']>=-1e-6*self.rscales(b)[2]);
        kkt_minus=(x[3]>1e-7 or st['Rminus_N']>=-1e-6*self.rscales(b)[3]);
        st.update(mode='full',nfev=int(so.nfev),solver_status=int(so.status),
                  KKT_plus=bool(kkt_plus),KKT_minus=bool(kkt_minus),
                  accepted=bool(st['residual_norm']<1e-7 and not st['UHPC_exceeds_domain']
                                and st['P_MN']>=-1e-10 and kkt_plus and kkt_minus))
        if np.isfinite(st['delta']):
            kp,km=self.local_stiffness(b,W,st['d'],st['eta'],st['Bbar'],st['delta'])
            st['Kdelta_at_full_Npm']=kp+km
        return st

    def solve_condensed(self,b,W,seed=None,max_nfev=60):
        """Three-unknown leading-order elimination of difference mode.
        NOT exact if |delta| is substantial. Reject such roots; do not confuse
        a small symmetric residual with all four equilibrium equations.
        """
        scales=np.array([.003,.003,max(1.,b*.002)])
        lo=np.array([0.,-.008,0.])/scales
        hi=np.array([.018,.008,.025*b])/scales
        if seed is None:seed=[.0015,0.,.15]
        z0=np.clip(np.asarray(seed)/scales,lo+1e-10,hi-1e-10)
        def state_from(z):
            d,eta,bb=z*scales
            r=self.delta_explicit(b,W,d,eta,bb,clip=True)
            delta=r['delta_linear']
            if not np.isfinite(delta):delta=0.
            st=self.state(b,W,d,eta,bb+delta,bb-delta)
            return st,r
        def fun(z):
            st,_=state_from(z)
            return np.array([st['norm_W'],st['norm_eta'],
                             (st['norm_plus']+st['norm_minus'])/math.sqrt(2.)])
        so=least_squares(fun,z0,bounds=(lo,hi),max_nfev=max_nfev,
                         ftol=1e-9,xtol=1e-9,gtol=1e-9)
        st,cond=state_from(so.x)
        # Require ALL FOUR original residuals, not merely the 3 reduced ones.
        st.update(cond,mode='condensed-linear',nfev=int(so.nfev),
                  solver_status=int(so.status),
                  accepted=bool(st['residual_norm']<1e-7 and
                                not st['UHPC_exceeds_domain'] and
                                not cond['near_singular'] and
                                not cond['outside_positive_cone']))
        return st


def run(args):
    mdl=Model(cap_on=args.cap_on,degree=args.degree,n=args.N,m=args.m)
    cases={'BH050':(2500.,[4.,8.,12.,15.239541863,19.,23.052]),
           'BH100':(5000.,[20.,40.,60.,87.32346523,105.,125.])}
    rows=[];start=time.time()
    for case in args.case:
        b,values=cases[case]
        prev_full=None;prev_red=None
        for W in values:
            modes=['full','condensed'] if args.mode=='both' else [args.mode]
            for mode in modes:
                if mode=='full':
                    init=[prev_full['d'],prev_full['eta'],prev_full['Bplus'],prev_full['Bminus']] if prev_full and prev_full['accepted'] else None
                    result=mdl.solve_full(b,W,init,args.max_nfev)
                    if result['accepted']:prev_full=result
                else:
                    init=[prev_red['d'],prev_red['eta'],prev_red['Bbar']] if prev_red and prev_red['accepted'] else None
                    result=mdl.solve_condensed(b,W,init,args.max_nfev)
                    if result['accepted']:prev_red=result
                result['case']=case;result['cap_on']=int(args.cap_on);result['B_degree']=args.degree
                rows.append(result)
                print(case,mode,'W',round(W,3),'P',round(result['P_MN'],5),
                      'B+/-',round(result['Bplus'],4),round(result['Bminus'],4),
                      'R',f"{result['residual_norm']:.3g}",'OK',result['accepted'],flush=True)
    out=HERE/'equilibrium_points.csv'
    import pandas as pd
    df=pd.DataFrame(rows);df.to_csv(out,index=False,float_format='%.12g')
    summary={'elapsed_s':round(time.time()-start,3),'model':'trial S14 + corrected reconstructed B7',
             'cases':list(args.case),'cap_on':args.cap_on,'degree':args.degree,
             'total_states':len(rows),'accepted_states':int(sum(r['accepted'] for r in rows)),
             'full_accepted':int(sum(r['accepted'] for r in rows if r['mode']=='full')),
             'condensed_accepted':int(sum(r['accepted'] for r in rows if r['mode']=='condensed-linear')),
             'no_normal_contact_for_open_gap':True,'no_FEM_fit':True}
    (HERE/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    try:
        import matplotlib;matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        for case in args.case:
            fig,ax=plt.subplots(figsize=(7.8,4.6))
            for mode,marker in [('full','o'),('condensed-linear','s')]:
                sub=df[(df['case']==case)&(df['mode']==mode)]
                accepted=sub[sub['accepted']]
                if len(accepted):ax.scatter(accepted['W'],accepted['P_MN'],label=mode+' accepted',marker=marker)
                failed=sub[~sub['accepted']]
                if len(failed):ax.scatter(failed['W'],failed['P_MN'],label=mode+' rejected',marker='x',alpha=.6)
            ax.set(xlabel='W (mm)',ylabel='P (MN)',title=case+' open-gap common/difference B - diagnostic only')
            ax.grid(alpha=.25);ax.legend(fontsize=8)
            fig.tight_layout();fig.savefig(HERE/(case+'_diagnostic.png'),dpi=155);plt.close(fig)
    except Exception as exc:
        print('Plot unavailable:',repr(exc))
    print('SUMMARY',json.dumps(summary,ensure_ascii=False));print('CSV',out)
    return summary

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--case',action='append',choices=['BH050','BH100'],default=[])
    ap.add_argument('--mode',choices=['full','condensed','both'],default='both')
    ap.add_argument('--cap-on',action='store_true',help='HISTORICAL non-conservative membrane-cap approximation')
    ap.add_argument('--degree',type=int,default=6)
    ap.add_argument('--N',type=int,default=5)
    ap.add_argument('--m',type=int,default=4)
    ap.add_argument('--max-nfev',type=int,default=85)
    a=ap.parse_args()
    if not a.case:a.case=['BH050','BH100']
    run(a)

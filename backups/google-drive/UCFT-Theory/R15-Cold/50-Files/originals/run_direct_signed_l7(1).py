#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-10-31 UHPC L7: original Purple geometry (L7, 2 nonuniform seed vectors,
3 raw moment tensors), DIRECT SIGNED EFFECTIVE STRAIN trilinear constitutive.
No sqrt(projected strain square) used anywhere for material stage or force.
No current-tangent covariance repair. Shear (optional) is the old U2 condition-
secant shear times raw shear second moment; it is not a new extra seed.
Analytic beta/Fourier panel moments; analytic piecewise-affine thickness integrals;
no spatial Gauss/Simpson/quadrature or UHPC material history integration.
The calculation uses FEM-measured W and end-shortening, not independent prediction.
"""
import sys, math, json, csv, time
from pathlib import Path
from functools import lru_cache
import numpy as np
import pandas as pd
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT/'vendor'))
from three_seed_tensor_kernel import build
import uhpc_b3_b7_fixed_20261031 as mat

NU=mat.nu
TC=mat.tc
E0=mat.E
FEM=pd.read_csv(OUT/'input/FEM_20frame_extracted_reference.csv')
OLD=pd.read_csv(OUT/'input/old_L7_baseline_reference.csv')

@lru_cache(maxsize=None)
def geometry(b):
    return build(6, b, b)

def effective_components(row,b,W,d,eta):
    beta=2*(b/400)*W+W*W
    u=np.array([eta,-d,0.],dtype=float)
    # Real condition means, not simulated material points: p+z*q, z physical in mm
    mean=u+beta*row['muA']
    gradient=W*row['muB']
    p_x=(mean[0]+NU*mean[1])/(1-NU**2)
    p_y=(mean[1]+NU*mean[0])/(1-NU**2)
    q_x=(gradient[0]+NU*gradient[1])/(1-NU**2)
    q_y=(gradient[1]+NU*gradient[0])/(1-NU**2)
    return (p_x,q_x),(p_y,q_y)

def nx_candidate(eta,b,W,d):
    v=0.;bad=0
    for row in geometry(b):
        x,y=effective_components(row,b,W,d,eta)
        sx=mat.stress_thick(*x)
        v+=row['omega']*sx['N']
        bad+=sx['bad']
    return v,bad

def root_for_eta(b,W,d,previous=None):
    if W==0 and d==0:return 0.,1,'INITIAL'
    sample=np.array([-0.007,-0.005,-0.004,-0.003,-0.002,-.0015,-.001,-.00075,-.0005,-.00025,0.,.0001,.0002,.00035,.0005,.00075,.001,.0015,.002,.003,.004,.005,.006,.007])
    vals=[nx_candidate(ee,b,W,d) for ee in sample]
    roots=[]
    for i in range(len(sample)-1):
        y0,bad0=vals[i];y1,bad1=vals[i+1]
        if bad0 or bad1 or y0*y1>0:continue
        if y0==0:roots.append(float(sample[i]));continue
        try:
            rr=brentq(lambda e:nx_candidate(e,b,W,d)[0],float(sample[i]),float(sample[i+1]),xtol=2e-13)
            if not nx_candidate(rr,b,W,d)[1]:roots.append(rr)
        except ValueError:pass
    roots=sorted(set(round(q,12) for q in roots))
    if not roots:return float('nan'),0,'NO_ADMISSIBLE_NX_ROOT'
    ref=NU*d if previous is None else previous
    return min(roots,key=lambda x:abs(x-ref)),len(roots),'ROOT_FOUND'

def negative_Q_audit(row,b,W,d,eta):
    # Only audit the signed projected effective-strain second moment; never
    # use its negative or positive value to calculate current material stress.
    beta=2*(b/400)*W+W*W
    un=np.array([eta,-d,0.]); h=TC/2
    neg=0; minima=[]
    for v in (np.array([1.,NU,0.])/(1-NU*NU),np.array([NU,1.,0.])/(1-NU*NU)):
        Maa,Mab,Mbb=row['Maa'],row['Mab'],row['Mbb']
        C=(v@un)**2+2*beta*(v@un)*(v@row['muA'])+beta**2*(v@Maa@v)
        B=2*h*W*((v@un)*(v@row['muB'])+beta*(v@Mab@v))
        A=(h*W)**2*(v@Mbb@v)
        xs=[-1.,1.]
        if A!=0 and -1. < -B/(2*A) < 1.:xs.append(-B/(2*A))
        qmin=min(A*x*x+B*x+C for x in xs)
        minima.append(qmin)
        if qmin < -1e-18:neg+=1
    return neg,minima

def full_state(case,b,W,d,eta):
    beta=2*(b/400)*W+W*W
    betap=2*(b/400+W)
    result=dict(Nx=0.,Ny=0.,Mx=0.,My=0.,Rnormal=0.,Rshear=0.)
    detail=[];bad=0;neg_count=0;neg_shear=0
    # Do not use Q or current material tangent to change geometry or stress
    for row in geometry(b):
        omega=row['omega']; ax,bx=effective_components(row,b,W,d,eta)
        rx=mat.stress_thick(*ax);ry=mat.stress_thick(*bx)
        # each section is exact integral of f(p+q*z) on signed material knots
        bad+=rx['bad']+ry['bad']
        Nxs,Nys=rx['N'],ry['N']; Mxs,Mys=rx['M'],ry['M']
        for key,v in [('Nx',Nxs),('Ny',Nys),('Mx',Mxs),('My',Mys)]:result[key]+=omega*v
        rnorm=omega*(betap*(row['muA'][0]*Nxs+row['muA'][1]*Nys)+row['muB'][0]*Mxs+row['muB'][1]*Mys)
        result['Rnormal']+=rnorm
        # analytic shear secant, with 3 entries from the same aa/ab/bb tensor family
        G,badshear=mat.shear_moments(ax[0],ax[1],bx[0],bx[1]);bad+=badshear
        saa,sab,sbb=row['Maa'][2,2],row['Mab'][2,2],row['Mbb'][2,2]
        rs=omega*(beta*betap*saa*G[0]+(beta+W*betap)*sab*G[1]+W*sbb*G[2])
        result['Rshear']+=rs
        badq,qmins=negative_Q_audit(row,b,W,d,eta);neg_count+=badq
        if min(saa,sbb)<0:neg_shear+=1
        detail.append(dict(case=case,W_mm=W,d=d,eta=eta,j=row['j']+1,omega=omega,
          eff_x_p=ax[0],eff_x_q_mm_inv=ax[1],eff_y_p=bx[0],eff_y_q_mm_inv=bx[1],
          Nx_N_mm=Nxs,Ny_N_mm=Nys,Mx_N=Mxs,My_N=Mys,
          x_sections=rx['sections'],y_sections=ry['sections'],
          x_compression=rx['n_com'],y_compression=ry['n_com'],
          x_tension=rx['n_tens'],y_tension=ry['n_tens'],
          x_softening=rx['n_soft'],y_softening=ry['n_soft'],
          material_outside_calibration=rx['bad']+ry['bad']+badshear,
          signed_Q_negative_x=qmins[0]<-1e-18,signed_Q_negative_y=qmins[1]<-1e-18,
          Qmin_x=qmins[0],Qmin_y=qmins[1],negative_shear_raw_moment=min(saa,sbb)<0,
          Rnormal_N=rnorm*b*b,Rshear_N=rs*b*b))
    result.update(P_U_MN=-b*result['Ny']/1e6,Rnormal_N=result['Rnormal']*b*b,
      Rshear_N=result['Rshear']*b*b,RW_unrepaired_N=(result['Rnormal']+result['Rshear'])*b*b,
      invalid_material_count=bad,negative_Q_components=neg_count,negative_shear_nodes=neg_shear)
    return result,detail

def main():
    entries=[];details=[]
    for case,g in FEM.groupby('case',sort=True):
        b=float(int(case[-3:])*50)
        prev=None
        for _,row in g.sort_values('frame').iterrows():
            W=float(row.W_mm);d=float(row.shortening_mm)/(2*b)
            eta,nroots,status=root_for_eta(b,W,d,prev)
            if np.isfinite(eta):
                prev=eta
                calc,detail=full_state(case,b,W,d,eta)
                for r in detail:
                    r.update(frame=int(row.frame));details.append(r)
            else:calc={k:float('nan') for k in ['P_U_MN','Nx','Ny','Mx','My','Rnormal_N','Rshear_N','RW_unrepaired_N','invalid_material_count','negative_Q_components','negative_shear_nodes']}
            entry=dict(case=case,frame=int(row.frame),W_mm=W,shortening_mm=float(row.shortening_mm),d=d,
                fem_PU_MN=float(row.P_U_FEM_MN),fem_R2=float(row.R2) if np.isfinite(row.R2) else np.nan,
                eta=eta,eta_root_count=nroots,eta_status=status,**calc)
            entry['calc_minus_FEM_MN']=entry['P_U_MN']-entry['fem_PU_MN']
            entry['constitutive_usable']=(entry['invalid_material_count']==0) and np.isfinite(entry['P_U_MN'])
            entry['comparison_usable']=bool(entry['constitutive_usable'] and np.isfinite(entry['fem_R2']) and entry['fem_R2']>=0.9 and row.frame>0)
            old=OLD[(OLD.case==case)&(OLD.frame==int(row.frame))&(OLD.model=='L7')]
            entry['old_mean_strain_model_PU_MN']=float(old.iloc[0].calc_PU_MN) if len(old) else float('nan')
            entry['reproduce_old_mean_strain_abs_MN']=abs(entry['P_U_MN']-entry['old_mean_strain_model_PU_MN'])
            entries.append(entry)
        print(case,'20 states done',flush=True)
    df=pd.DataFrame(entries); detail=pd.DataFrame(details)
    df.to_csv(OUT/'all_180_states_signed_L7_vs_FEM.csv',index=False,encoding='utf-8-sig')
    detail.to_csv(OUT/'7_node_180_state_material_stages.csv',index=False,encoding='utf-8-sig')
    st=[]
    for case,g in df.groupby('case',sort=True):
        peak=g.loc[g.fem_PU_MN.idxmax()]
        v=g[g.comparison_usable]
        st.append(dict(case=case,states=len(g),successful_material_states=int((g.constitutive_usable).sum()),
            usable_R2_ge_0_9=int(len(v)),negative_Q_states=int((g.negative_Q_components.fillna(0)>0).sum()),
            FEM_UHPC_peak_MN=peak.fem_PU_MN,peak_W_mm=peak.W_mm,
            signed_L7_at_FEM_peak_MN=peak.P_U_MN,peak_diff_pct=100*(peak.P_U_MN-peak.fem_PU_MN)/abs(peak.fem_PU_MN),
            MAE_MN=np.mean(abs(v.calc_minus_FEM_MN)) if len(v) else float('nan'),
            RMSE_MN=np.sqrt(np.mean(v.calc_minus_FEM_MN**2)) if len(v) else float('nan')))
    summary=pd.DataFrame(st);summary.to_csv(OUT/'nine_case_summary.csv',index=False,encoding='utf-8-sig')
    valid=df[df.comparison_usable]
    stats=dict(states=len(df),material_valid=int(df.constitutive_usable.sum()),material_invalid=int((~df.constitutive_usable).sum()),
       negative_Q_states=int((df.negative_Q_components.fillna(0)>0).sum()),
       usable_comparison_count=int(len(valid)),MAE_MN=float(np.mean(abs(valid.calc_minus_FEM_MN))),
       RMSE_MN=float(np.sqrt(np.mean(valid.calc_minus_FEM_MN**2))),
       max_old_reproduction_diff_MN=float(df.reproduce_old_mean_strain_abs_MN.max()),
       model='L7/2 vector fields/3 raw second-moment tensors; signed mean strain trilinear; no RMS stage, no tangent correction',
       eta='FEM end-shortening + independent UHPC Nx=0 diagnostic, not UCFT equilibrium',
       version='2026-10-31',E0=E0,nu=NU,tc=TC)
    (OUT/'run_metadata.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
    fig,axs=plt.subplots(3,3,figsize=(16,12),layout='constrained')
    for ax,(case,g) in zip(axs.flat,df.groupby('case',sort=True)):
        g=g.sort_values('frame')
        ax.plot(g.W_mm,g.fem_PU_MN,'k-o',ms=2.5,lw=1.3,label='FEM UHPC contribution')
        ax.plot(g.W_mm,g.P_U_MN,'o-',ms=2.2,lw=1.1,color='tab:blue',label='Signed-strain L7 (FEM kinematics)')
        bad=g[~g.constitutive_usable]
        if len(bad):ax.scatter(bad.W_mm,bad.P_U_MN,c='tab:red',marker='x',s=25)
        ax.set_title(case);ax.set_xlabel('Global W (mm)');ax.set_ylabel('UHPC force (MN)');ax.grid(alpha=.25)
    axs.flat[0].legend(fontsize=7)
    fig.savefig(OUT/'nine_specimen_UHPC_signed_L7_vs_FEM.png',dpi=160);plt.close(fig)
    print(json.dumps(stats,indent=2,ensure_ascii=False));print(summary.to_string(index=False))

if __name__=='__main__':main()

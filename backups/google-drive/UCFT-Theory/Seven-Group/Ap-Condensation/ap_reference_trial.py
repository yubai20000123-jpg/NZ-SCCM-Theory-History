"""Seven-group RMS-Mises-to-plastic-reference-amplitude trial (single pass, no root finding).
Calculation stages at prescribed w_max/t:
(1) elastic-reference closed-form epsilon0(A); seven-group RMS q²(xi) from initial model;
(2) yielded intervals from quadratic roots; r=max(0,1-fy/q) linear chord per interval;
(3) Lambda=12 sum(weight*int[xi²*r]dxi) and Ap=A*Lambda;
(4) freeze Ap and solve a NEW elastic-reference energy exactly for epsilon_e via one division;
(5) pressure from same frozen-reference energy, no nonlinear solver.
This is a current-state engineering hypothesis, NOT a verified J2 plasticity return map.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import math

ROOT=Path(__file__).resolve().parent
E=206000.; NU=.3; FY=235.; B=150.; G=E/(2*(1+NU)); HH=2*np.pi/B
C=np.array([[E/(1-NU**2),NU*E/(1-NU**2),0.],[NU*E/(1-NU**2),E/(1-NU**2),0.],[0.,0.,G]])
H=np.array([[1.,-.5,0.],[-.5,1.,0.],[0.,0.,3.]])
GEOM=pd.read_csv(ROOT/'geometry_7.csv')
GEOM=GEOM[GEOM.K==7]
PRE=pd.read_csv(ROOT/'green_AD_covariance_precomputed_7.csv')
WTS=GEOM.weight.to_numpy()
A_GEOM=GEOM[['ex_eta','ey_eta','ga_eta']].to_numpy()
B_GEOM=GEOM[['ex_k','ey_k','ga_k']].to_numpy()
V=PRE[['Vaa_Mises','Vab_Mises','Vbb_Mises']].to_numpy()
DIFF=PRE[[f'mean_diff_{i}' for i in range(6)]].to_numpy()
assert len(WTS)==7 and abs(sum(WTS)-1)<1e-12
assert np.allclose(WTS,PRE.weight.to_numpy(),atol=1e-10)

ELCONST=5*E/2184

def mquad(u,v):
    return np.einsum('ji,ik,jk->j',u,H,v)

def eta_k(t,A,Ap=0.0):
    A0=t/60.
    eta=HH**2*((A0+A)**2-(A0+Ap)**2)
    k=HH**2*t*(A-Ap)
    deta=2*HH**2*(A0+A)   # d/dA at frozen Ap
    dk=HH**2*t
    return eta,k,deta,dk

def exact_elastic_strain(t,A,Ap=0.0):
    eta,k,deta,dk=eta_k(t,A,Ap)
    ep=(462*eta*deta+80*k*dk)/(234*deta)
    P=ELCONST*(480*ep-234*eta)
    R=ELCONST*((-234*ep+462*eta)*deta+80*k*dk)
    U=ELCONST*(240*ep**2-234*ep*eta+231*eta**2+40*k*k)
    return ep,P,R,U,eta,k,deta,dk

def rms_quadratic(ep,eta,k):
    mid=np.column_stack((-np.full(7,ep)+eta*A_GEOM[:,0],eta*A_GEOM[:,1],eta*A_GEOM[:,2]))
    s0=mid@C
    s1=(k*B_GEOM)@C
    dm0=(eta*DIFF[:,:3])@C
    dm1=(k*DIFF[:,3:])@C
    alpha=mquad(s1,s1)+2*mquad(s1,dm1)+k*k*V[:,2]
    beta=2*(mquad(s0,s1)+mquad(s0,dm1)+mquad(s1,dm0)+eta*k*V[:,1])
    gamma=mquad(s0,s0)+2*mquad(s0,dm0)+eta*eta*V[:,0]
    return alpha,beta,gamma

def clipped_intervals(aa,bb,cc):
    # q(xi)^2=aa xi²+bb xi+cc; physically convex in xi, tiny negative roundoff -> zero.
    def qsq(z):return max(0., aa*z*z+bb*z+cc)
    cuts=[-.5,.5]
    disc=bb*bb-4*aa*(cc-FY*FY)
    if aa>1e-12 and disc>=0:
        root=math.sqrt(max(0,disc))
        for z in ((-bb-root)/(2*aa),(-bb+root)/(2*aa)):
            if -.5+1e-12<z<.5-1e-12:cuts.append(z)
    elif abs(aa)<=1e-12 and abs(bb)>1e-12:
        z=(FY*FY-cc)/bb
        if -.5+1e-12<z<.5-1e-12:cuts.append(z)
    cuts.sort()
    # Split an all-plastic convex interval at vertex to retain spatial variation.
    vertex=-bb/(2*aa) if aa>1e-12 else 0.0
    if -.5+1e-12<vertex<.5-1e-12 and qsq(vertex)>FY*FY:
        cuts.append(vertex)
        cuts.sort()
    pairs=[]
    for left,right in zip(cuts[:-1],cuts[1:]):
        if right-left<1e-13:continue
        mid=(left+right)/2
        if qsq(mid)>FY*FY*(1+1e-13):pairs.append((left,right))
    return pairs

def chord_second_moment(aa,bb,cc,left,right):
    def q(z):return math.sqrt(max(0., aa*z*z+bb*z+cc))
    ra=max(0.,1-FY/max(q(left),1e-20))
    rb=max(0.,1-FY/max(q(right),1e-20))
    slope=(rb-ra)/(right-left)
    intercept=ra-slope*left
    I2=intercept*(right**3-left**3)/3+slope*(right**4-left**4)/4
    I0=(right-left)*(ra+rb)/2
    return I2,I0,ra,rb

def calculate(bt,w,full_group=False):
    t=B/bt; A=w*t/4.; A0=t/60.
    e0,P0,R0,U0,eta0,k0,*_=exact_elastic_strain(t,A,0)
    aa,bb,cc=rms_quadratic(e0,eta0,k0)
    fractions=np.zeros(7)
    rmeans=np.zeros(7)
    mom2=np.zeros(7)
    rows=[]
    for j in range(7):
        intervals=clipped_intervals(aa[j],bb[j],cc[j])
        for left,right in intervals:
            im,i0,rl,rr=chord_second_moment(aa[j],bb[j],cc[j],left,right)
            mom2[j]+=im
            fractions[j]+=right-left
            rmeans[j]+=i0
            if full_group:rows.append(dict(bt=bt,w=w,j=j+1,lower=left,upper=right,r_left=rl,r_right=rr,second_moment=im))
    Lambda=12*float(WTS@mom2)
    Ap=A*Lambda
    ep,P,R,U,eta,k,*_=exact_elastic_strain(t,A,Ap)
    # Since average transverse force and axial plastic permanent shortening not defined in this single-Ap model,
    # pressure is conjugate to elastic compression strain of frozen-reference energy.
    aaa,bbb,ccc=rms_quadratic(ep,eta,k)
    afteryield=0.
    for j in range(7):
        afteryield+=WTS[j]*sum(right-left for left,right in clipped_intervals(aaa[j],bbb[j],ccc[j]))
    out=dict(bt=bt,w=w,A=A,A0=A0,Ap=Ap,Ap_over_A=(Ap/A if A else 0.),Lambda=Lambda,
             eps0=e0,eps_elastic_ref=ep,P=P,P_original_elastic=P0,R=R,U=U,
             eta_ref=eta,k_ref=k,eta0=eta0,k0=k0,
             rms_plastic_fraction_before=float(WTS@fractions),rmean=float(WTS@rmeans),
             rms_plastic_fraction_after=afteryield,
             max_q0_at_surface=float(np.sqrt(np.maximum(aa*.25+np.abs(bb)*.5+cc,0)).max()),
             status='single_pass_reference_current_state')
    return (out,rows) if full_group else out

def main():
    bts=(60,80,90,100,125,150)
    # Include early post-yield small w and long descending portion, no loading-time quadrature.
    ws=np.unique(np.r_[np.linspace(0,.35,71),np.linspace(.36,5.2,243)])
    rows=[];groups=[];summary=[]
    for bt in bts:
        vals=[]
        for w in ws:
            p,gr=calculate(bt,float(w),True)
            vals.append(p);groups.extend(gr)
        rows.extend(vals)
        valsdf=pd.DataFrame(vals)
        pidx=int(valsdf.P.to_numpy().argmax())
        peak=valsdf.iloc[pidx]
        p0=float(valsdf.iloc[-1].P)
        last=valsdf.iloc[-1]
        dAp=np.diff(valsdf.Ap.to_numpy());nneg=int(np.sum(dAp< -1e-10))
        sm=dict(bt=bt,peak_P=float(peak.P),peak_w=float(peak.w),last_P=p0,
                npoints=len(vals),Ap_end=float(last.Ap),Ap_ratio_end=float(last.Ap_over_A),
                max_Lambda=float(valsdf.Lambda.max()),Ap_decrease_steps=nneg,
                first_Ap_decrease_w=float(valsdf.w.to_numpy()[1:][np.where(dAp < -1e-10)[0][0]]) if nneg else float('nan'),
                max_abs_R=float(valsdf.R.abs().max()),rms_yield_after_last=float(last.rms_plastic_fraction_after))
        summary.append(sm)
        print(sm,flush=True)
    pd.DataFrame(rows).to_csv(ROOT/'six_plastic_reference_paths.csv',index=False)
    pd.DataFrame(groups).to_csv(ROOT/'seven_group_plastic_reference_intervals.csv',index=False)
    pd.DataFrame(summary).to_csv(ROOT/'six_summary.csv',index=False)
    fem=pd.read_csv(ROOT/'FEM_18_full_digitized_curves_and_anchor_identity.csv')
    vals=pd.DataFrame(rows)
    fm=[]
    for bt in bts:
        pred=vals[vals.bt==bt].sort_values('w')
        wpre=pred.w.to_numpy();ppre=pred.P.to_numpy()
        for ar in (1,2,3):
            f=fem[(fem.bt==bt)&(fem.ar==ar)].sort_values('w_over_t')
            xx=f.w_over_t.to_numpy(); yy=f.sigma_MPa.to_numpy()
            good=(xx>=wpre.min())&(xx<=wpre.max())
            xx=xx[good];yy=yy[good]
            pinterp=np.interp(xx,wpre,ppre)
            peakf=np.argmax(yy);wf=float(xx[peakf]);pf=float(yy[peakf]);
            ypeak=float(np.interp(wf,wpre,ppre))
            local={}
            for plus in (0,.25,.5):
                z=wf+plus
                if z<=wpre.max() and z<=xx.max():
                    local[f'local_error_+{plus}t']=float(np.interp(z,wpre,ppre)-np.interp(z,xx,yy))
                else:local[f'local_error_+{plus}t']=np.nan
            fm.append(dict(bt=bt,ar=ar,FEM_peak=pf,FEM_peak_w=wf,model_peak=float(pred.P.max()),
                        model_peak_w=float(pred.loc[pred.P.idxmax(),'w']),
                        RMSE=float(np.sqrt(np.mean((pinterp-yy)**2))),
                        nobs=len(xx),pred_at_FEM_peak=ypeak,**local))
    pd.DataFrame(fm).to_csv(ROOT/'FEM18_same_deflection_metrics.csv',index=False)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axs=plt.subplots(2,3,figsize=(15,8.6),layout='constrained')
    for ax,bt in zip(axs.flat,bts):
        pred=vals[vals.bt==bt]
        for ar,c in [(1,'#6993bb'),(2,'#1d3144'),(3,'#b59b7f')]:
            f=fem[(fem.bt==bt)&(fem.ar==ar)]
            ax.plot(f.w_over_t,f.sigma_MPa,color=c,linewidth=1.3,alpha=.9,label=f'FEM AR={ar}')
        ax.plot(pred.w,pred.P,color='#d34b42',lw=2.2,label='single-pass Ap reference')
        ax.plot(pred.w,pred.P_original_elastic,color='#6f8e6b',lw=1.15,ls='--',alpha=.85,label='elastic reference')
        xmax=min(5.2,max(1.65,float(fem[fem.bt==bt].w_over_t.max())+.15))
        ax.set_xlim(0,xmax)
        ax.set_ylim(bottom=min(-5,float(pred[pred.w<=xmax].P.min())*.85))
        ax.set_title(f'b/t = {bt}')
        ax.set_xlabel(r'$w_{max}/t$');ax.set_ylabel('Axial pressure (MPa)')
        ax.grid(alpha=.25)
    axs[0,0].legend(fontsize=8,loc='best');fig.suptitle('Single-pass Mises-based plastic reference shift vs FEM (18 curves)',fontsize=14)
    fig.savefig(ROOT/'six_FEM18_plastic_reference.png',dpi=180);plt.close(fig)
    fig,axs=plt.subplots(2,3,figsize=(15,8.0),layout='constrained')
    for ax,bt in zip(axs.flat,bts):
        pred=vals[vals.bt==bt]
        ax.plot(pred.w,pred.Ap_over_A,label='Ap/A',color='#ab503e')
        ax.plot(pred.w,pred.rms_plastic_fraction_before,label='yielded thickness fraction',color='#386e9c',ls='--')
        ax.plot(pred.w,pred.rms_plastic_fraction_after,label='after reset yielded fraction',color='#59925a',ls=':')
        ax.set_title(f'b/t = {bt}')
        ax.set_ylim(-.03,1.1); ax.set_xlabel(r'$w_{max}/t$');ax.grid(alpha=.25)
    axs[0,0].legend(fontsize=8);fig.suptitle('Mises fraction and reference-shift diagnostics',fontsize=14)
    fig.savefig(ROOT/'plastic_reference_progression.png',dpi=175);plt.close(fig)
    return pd.DataFrame(summary),pd.DataFrame(fm)
if __name__=='__main__':
 s,m=main()
 print('\nFEM AR2 METRICS\n',m[m.ar==2][['bt','FEM_peak','model_peak','FEM_peak_w','model_peak_w','RMSE','local_error_+0t','local_error_+0.25t','local_error_+0.5t']].to_string(index=False))

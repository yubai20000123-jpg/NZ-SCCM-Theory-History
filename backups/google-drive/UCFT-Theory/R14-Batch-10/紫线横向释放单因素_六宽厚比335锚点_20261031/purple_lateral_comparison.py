"""Pure purple 2026-10-25 source-contract reconstructed from official handoff and full precision seven-node CSV.
Controlled ablation: original e_transverse=0 vs imposing N_transverse=0, retaining same p,q, 7-point geometrical projection, Mises Q, two-chord, membrane cap and D recovery.
Axes: x = axial compression, y = transverse. All normal stresses tension positive. N normalized by t.
No board-area quadrature. Each node uses exact affine thickness integration and analytic yield roots.
"""
from pathlib import Path
import numpy as np, pandas as pd, math, csv, sys
from scipy.optimize import root, brentq, least_squares
ROOT=Path(__file__).resolve().parent
SRC=Path('/mnt/data/_purple_source_audit')
D=pd.read_csv(SRC/'七节点_解析三向膜曲率_RMS_Mises.csv')
W=D.omega.to_numpy(); a=D.ax.to_numpy(); b=D.bx.to_numpy()
Vaa=D.Vaa.to_numpy();Vab=D.Vab.to_numpy();Vbb=D.Vbb.to_numpy()
E=206000.;nu=.3;fy=235.; Dt=E/(1-nu**2);S=E/(1-nu)
DELTA_D=177069.9485232527; orth=.4875
assert abs(sum(W)-1)<1e-12

def geometry(u,r):
    eta=np.pi**2/r**2*(u/30+u*u/4)
    k=np.pi**2*u/r**2
    lam=1/30+u/2
    ecr=4*np.pi**2/(12*(1-nu**2)*r*r)
    return eta,k,lam,ecr

def seg_lin(l,h,a0,b0):
    # a0+b0*xi; return integral sigma and integral xi sigma
    return a0*(h-l)+.5*b0*(h*h-l*l),.5*a0*(h*h-l*l)+b0/3*(h**3-l**3)

def seg_chord(l,h,sl,sh):
    return (h-l)*(sl+sh)/2,(h-l)/6*((2*l+h)*sl+(l+2*h)*sh)

def state(r,u,eps,eperp=0.,details=False):
    eta,k,lam,ecr=geometry(u,r)
    # Transverse extension is separate uniform in-plane degree epsperp*y.
    # It has no A-derivative at fixed epsperp. Original = 0.
    sx0=S*eta*a-Dt*eps+nu*Dt*eperp
    sy0=S*eta*a-nu*Dt*eps+Dt*eperp
    sx1=S*k*b
    sy1=S*k*b
    sum0=sx0+sy0
    sum1=sx1+sy1
    # Q from continuous Mises quadratic projection, not representative stresses.
    vx0=Dt*(-eps+nu*eperp)
    vy0=Dt*(-nu*eps+eperp)
    vHv=vx0*vx0-vx0*vy0+vy0*vy0
    al=k*k*Vbb
    be=2*k*eta*Vab + k*S*S*b*(eperp-eps)
    ga=vHv+eta*S*S*a*(eperp-eps)+eta*eta*Vaa
    nx=np.zeros(7); ny=np.zeros(7);npplus=np.zeros(7);mp=np.zeros(7); i2=np.zeros(7)
    qmin=1e200;has_neg=False; splits=0; invalid_count=0
    for j in range(7):
        A=al[j];B=be[j];C=ga[j]
        def qz(z):return (A*z+B)*z+C
        vs=[qz(-.5),qz(.5)]
        if abs(A)>1.e-22:
            star=-B/(2*A)
            if -.5<star<.5:vs.append(qz(star))
        elif abs(B)>1.e-22:
            star=None
        else:star=None
        qmin=min(qmin,*vs)
        if min(vs)<-1e-7:
            has_neg=True;invalid_count+=1
            # Keep evaluating with sqrt guard so numerical root can report invalidity.
        roots=[-.5,.5]
        disc=B*B-4*A*(C-fy*fy)
        if abs(A)>1.e-22 and disc>0:
            zz1=(-B-np.sqrt(disc))/(2*A);zz2=(-B+np.sqrt(disc))/(2*A)
            for z in (zz1,zz2):
                if -.5+1e-12<z<.5-1e-12:roots.append(float(z))
        elif abs(A)<=1.e-22 and abs(B)>1e-22:
            z=(fy*fy-C)/B
            if -.5+1e-12<z<.5-1e-12:roots.append(float(z))
        roots=sorted(set(round(float(z),14) for z in roots))
        if len(roots)==2 and star is not None and -.5<star<.5 and A>1e-16 and qz(star)>fy*fy:
            roots=[-.5,float(star),.5]; splits+=1
        for l,h in zip(roots[:-1],roots[1:]):
            mid=(l+h)*.5
            if qz(mid)<=fy*fy:
                nxx,mxx=seg_lin(l,h,sx0[j],sx1[j]);nyy,myy=seg_lin(l,h,sy0[j],sy1[j]);npp,mpp=seg_lin(l,h,sum0[j],sum1[j]);i2[j]+=(h**3-l**3)/3
            else:
                def cap(z):
                    q=qz(z)
                    fac=fy/np.sqrt(max(q,1e-24))
                    return fac*(sx0[j]+sx1[j]*z), fac*(sy0[j]+sy1[j]*z),fac*(sum0[j]+sum1[j]*z)
                L=cap(l);H=cap(h)
                nxx,mxx=seg_chord(l,h,L[0],H[0]);nyy,myy=seg_chord(l,h,L[1],H[1]);npp,mpp=seg_chord(l,h,L[2],H[2])
            nx[j]+=nxx;ny[j]+=nyy;npplus[j]+=npp;mp[j]+=mpp
    chi=12*np.dot(W,i2)
    g=np.zeros(7)
    if eta>0:
        den=eta*np.abs(a-orth)
        sel=den>1e-30
        g[sel]=np.maximum(0,1-ecr/den[sel])
    rm=lam*np.dot(W,a*npplus)
    rb=np.dot(W,b*mp)
    rcut=-lam*np.dot(W,g*np.maximum(a*npplus-orth*nx,0))
    rd=k*DELTA_D*chi/12
    RR=rm+rb+rcut+rd
    P=-np.dot(W,nx);Py=np.dot(W,ny)
    if details: return {'eps':eps,'eps_perp':eperp,'P':P,'Nperp':Py,'R':RR,'Rm':rm,'Rb':rb,'Rcut':rcut,'RD':rd,'chiD':chi,'qmin':qmin,'bad_q':has_neg,'bad_count':invalid_count,'vertex_splits':splits,'eta':eta,'k':k,'g_weighted':np.dot(W,g),'n_perp_by_node':ny,'n_ax_by_node':nx}
    return RR,Py,P,qmin

def original_root(r,u):
    if u<=1e-14:return 0.,'zero'
    # Obtain all sign-change candidates in [0,0.02], choose root by reference original 26 logarithmic brackets, then use closest continuation via later.
    # For current report compute all roots and retain smallest nonnegative root.
    vv=np.r_[0,np.geomspace(1e-9,.03,64)]
    rv=np.array([state(r,u,e)[0] for e in vv]);cand=[]
    for i in range(len(vv)-1):
        if np.isfinite(rv[i]) and np.isfinite(rv[i+1]) and rv[i]*rv[i+1]<0:
            rt=brentq(lambda e:state(r,u,e)[0],vv[i],vv[i+1],xtol=1e-14)
            if np.isfinite(rt):cand.append(rt)
    if cand:return min(cand),'root'
    return np.nan,'no_bracket'

def released_root(r,u,eps0):
    if u<=1e-14:return (0.,0.,'zero')
    # Solve R=0, mean transverse N=0, same exact Mises and virtual work; no change p,q or g/chi.
    # scale stresses residual by 100MPa, retain multistart in case nonlinear roots.
    def f(z):
        rr,nn,pp,qq=state(r,u,float(z[0]),float(z[1]))
        return np.array([rr/100., nn/100.])
    candidates=[]
    seeds=[(eps0,max(-.005,min(.005,nu*eps0))), (eps0,0),(.001,0),(.003,.001),(.0001,0),(.01,.002)]
    for e,ep in seeds:
        try:
            ans=root(f,[e,ep],tol=1e-10)
            if np.linalg.norm(f(ans.x))<1e-9 and ans.x[0]>=-1e-8 and ans.x[0]<.06 and abs(ans.x[1])<.05:
                candidates.append((ans.x[0],ans.x[1]))
        except Exception:pass
    if not candidates:return (np.nan,np.nan,'no_root')
    candidates.sort(key=lambda v:(abs(v[0]-eps0),abs(v[1])))
    return (*candidates[0],'root')

def main():
    r=150.;u=2.6; eps=.0009555133521003048
    z=state(r,u,eps,details=True)
    print('REFERENCE r150 u2.6', {q:round(z[q],12) for q in ['P','Nperp','Rm','Rb','Rcut','RD','R','chiD','qmin']}, flush=True)
    assert abs(z['P']-126.1831149947846)<.004, 'original purple source contract not reconstructed'
    assert abs(z['Nperp']-21.454547)<.05
    anchor=pd.read_csv(SRC/'335个FEM锚点_解析膜切断与旧七组紫线对比.csv',encoding='utf-8-sig')
    unique=anchor[['bt','u']].drop_duplicates().sort_values(['bt','u'])
    rows=[]
    import time
    s0=time.time()
    for rr,group in unique.groupby('bt'):
        for no,(_,row) in enumerate(group.iterrows()):
            u=float(row.u); eps,status0=original_root(rr,u)
            if not np.isfinite(eps):
                rows.append(dict(bt=rr,u=u,orig_status=status0,free_status='not_attempted'));continue
            orig=state(rr,u,eps,details=True)
            e,ep,st=released_root(rr,u,eps)
            if np.isfinite(e):
                free=state(rr,u,e,ep,details=True)
                # relaxed solutions with qmin invalid are not physically accepted
            else:free=None
            R=dict(bt=int(rr),u=u,eps_original=eps,original_P=orig['P'],original_Nperp=orig['Nperp'],original_R=orig['R'],orig_qmin=orig['qmin'],orig_bad=orig['bad_q'],original_chi=orig['chiD'],orig_status=status0,free_status=st)
            if free:
                R.update(eps_free=e,eperp_free=ep,free_P=free['P'],free_Nperp=free['Nperp'],free_R=free['R'],free_qmin=free['qmin'],free_bad=free['bad_q'],free_chi=free['chiD'],free_Rm=free['Rm'],free_Rb=free['Rb'],free_Rcut=free['Rcut'],free_RD=free['RD'],original_Rm=orig['Rm'],original_Rb=orig['Rb'],original_Rcut=orig['Rcut'],original_RD=orig['RD'])
            rows.append(R)
        print('r',rr,'done',len(rows),'elapsed',round(time.time()-s0,2),flush=True)
    unique_df=pd.DataFrame(rows)
    unique_df.to_csv(ROOT/'unique_theory_states.csv',index=False)
    merged=anchor.merge(unique_df,on=['bt','u'],how='left',validate='many_to_one')
    merged['orig_error']=merged.original_P-merged.FEM
    merged['free_error']=merged.free_P-merged.FEM
    merged.to_csv(ROOT/'all_335_anchor_comparison.csv',index=False)
    valid=merged.query('u>0').copy()
    sm=[]
    for (r,ar),gp in valid.groupby(['bt','AR']):
        for kind in ['original','free']:
            keep=gp[gp[kind+'_P'].notna()&(~gp[kind+'_bad'].fillna(True))] if kind=='free' else gp[gp.original_P.notna()&(~gp.orig_bad.fillna(True))]
            sm.append(dict(bt=r,AR=ar,model=kind,total=len(gp),valid=len(keep),rmse=np.sqrt(np.mean((keep[kind+'_P']-keep.FEM)**2)) if len(keep) else np.nan,mae=np.mean(abs(keep[kind+'_P']-keep.FEM)) if len(keep) else np.nan,mean_P=np.mean(keep[kind+'_P']) if len(keep) else np.nan))
    pd.DataFrame(sm).to_csv(ROOT/'by_bt_AR_metrics.csv',index=False)
    print('summary',pd.DataFrame(sm).groupby('model').agg(valid=('valid','sum'),total=('total','sum')))
    for model in ('original','free'):
        accepted=valid[valid[model+'_P'].notna() & (~valid[('orig_bad' if model=='original' else 'free_bad')].fillna(True))]
        print(model,'valid',len(accepted),'rmse',np.sqrt(np.mean((accepted[model+'_P']-accepted.FEM)**2)) if len(accepted) else None,'mae',np.mean(abs(accepted[model+'_P']-accepted.FEM)) if len(accepted) else None)
    print('unique results',unique_df.groupby('bt').agg(n=('u','size'),n_orig=('original_P','count'),n_free=('free_P','count')))

if __name__=='__main__':main()

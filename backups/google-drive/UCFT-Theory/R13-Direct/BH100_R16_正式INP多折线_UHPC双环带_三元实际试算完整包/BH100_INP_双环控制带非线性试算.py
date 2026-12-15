"""BH100: original 3DOF R16 with formal INP UHPC multi-segment 1D envelope,
monotonic energy, X and Z ring-line average strain (no spatial quadrature).
Not full 2D UHPC CDP. Band widths fixed geometrically B/8, L/8; sensitivity required.
Exact Fourier integration for elastic 3DOF, exact line averages and piecewise exact
thickness integrations for UHPC modification. Steel shells remain linear elastic.
"""
import importlib.util,sys,os,math,time
from pathlib import Path
import numpy as np,pandas as pd
from scipy.optimize import root
P=Path('/mnt/data');sys.path.insert(0,str(P))
import BH100_INP_材料多折线重构 as material
spec=importlib.util.spec_from_file_location('r',P/'R16_B400_双环乘积函数_解析投影与三元计算.py')
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
r.old.nu_c=.30
E,nu,t,B,L,C0=43400.,.30,42.,5000.,10000.,12.5
u=material.UniAxial()
def line_avg(f,axis_fixed,s0,lo,hi):
    # Normalized coordinate, Fourier complex exponentials integrated analytically
    acc=0j
    for (a,b),coef in f.d.items():
        if axis_fixed=='X': z=coef*np.exp(1j*np.pi*float(a)*s0)*r.old.intmode(b,lo,hi)/(hi-lo)
        else: z=coef*r.old.intmode(a,lo,hi)/(hi-lo)*np.exp(1j*np.pi*float(b)*s0)
        acc+=z
    assert abs(acc.imag)<max(1,abs(acc.real))*1e-8
    return acc.real

class Model:
    def __init__(self,chi,name,rel_width=.125):
        self.name=name;self.width_ratio=rel_width
        self.f,self.J,self.force,self.coefs=r.force_model(chi)
        chix=chi.deriv('X');chiz=chi.deriv('Z');px=r.old.phi.deriv('X');pz=r.old.phi.deriv('Z')
        self.ax= r.old.integrate(chix*px+nu*chiz*pz,-.5,.5)/(B*L)
        self.bx= r.old.integrate(chix*chix+nu*chiz*chiz,-.5,.5)/(B*L)
        self.xcross=line_avg(chix*px,'X',.25,.25,.75)
        self.xquad=line_avg(chix*chix,'X',.25,.25,.75)
        self.xcurv=-line_avg(chix.deriv('X'),'X',.25,.25,.75)
        self.zcross=line_avg(chiz*pz,'Z',.25,-.25,.25)
        self.zquad=line_avg(chiz*chiz,'Z',.25,-.25,.25)
        self.zcurv=-line_avg(chiz.deriv('Z'),'Z',.25,-.25,.25)
        # geometric width fraction: strip width B/8 and L/8 by default
        self.Ax=B*L*rel_width  # two side lines each L/2, width = rel_width*B
        self.Az=B*L*rel_width  # two axial lines each B/2, width = rel_width*L
        self.K=E*t*B*L/(1-nu**2)
        print('MOMENTS',name,'ax',self.ax,'bx',self.bx,'X',self.xcross,self.xquad,self.xcurv,'Z',self.zcross,self.zquad,self.zcurv,'area(each)',self.Ax,flush=True)
    def le(self,d,c):return nu*d/L-C0*c*self.ax-.5*c*c*self.bx
    def gleC(self,c):return -C0*self.ax-c*self.bx
    def intern(self,d,c):
        le=self.le(d,c)
        def term_x(lv):
            ex=lv+C0*c*self.xcross+.5*c*c*self.xquad
            kx=c*self.xcurv
            return u.thickness(ex,kx,t)
        # internal lambda stationary; safeguarded iteration from elastic
        lv=le
        for j in range(22):
            v,force,moment=term_x(lv)
            residue=self.K*(lv-le)+self.Ax*force
            if abs(residue)<1.e-5:break
            h=1.e-8
            slope=self.K+self.Ax*(term_x(lv+h)[1]-term_x(lv-h)[1])/(2*h)
            if slope<1.e-6:break
            dl=np.clip(-residue/slope,-0.0008,0.0008)
            lv+=dl
        eout,fx,mx=term_x(lv)
        zmid=-d/L+C0*c*self.zcross+.5*c*c*self.zquad
        zout,fz,mz=u.thickness(zmid,c*self.zcurv,t)
        residual=self.K*(lv-le)+self.Ax*fx
        slope=self.K+self.Ax*(term_x(lv+1.e-8)[1]-term_x(lv-1.e-8)[1])/(2.e-8)
        return lv,le,residual,slope,(eout,fx,mx),(zout,fz,mz),zmid
    def reval(self,d,q,include=True):
        c,U,V=q
        R=self.f(d,q).copy();p=self.force(d,q)
        if not include:return R,p,{'lambda':self.le(d,c)}
        lv,le,rl,st,xvals,zvals,zmid=self.intern(d,c)
        _ux,fx,mx=xvals;_uz,fz,mz=zvals
        cc=self.Ax*(fx*(C0*self.xcross+c*self.xquad)+mx*self.xcurv) \
          +self.Az*(fz*(C0*self.zcross+c*self.zquad)+mz*self.zcurv) \
          -self.K*(lv-le)*self.gleC(c)
        R[0]+=cc/1000
        p+=(self.Az*fz*(-1/L)-self.K*(lv-le)*nu/L)/1e6
        diag={'lambda':lv,'lambda_el':le,'lambda_residual_Nmm':rl,'lambda_tangent_Nmm':st,
              'ex':lv+C0*c*self.xcross+.5*c*c*self.xquad,'kx':c*self.xcurv,
              'ez':zmid,'kz':c*self.zcurv,'UHPC_corr_kNmm':(self.Ax*_ux+self.Az*_uz+.5*self.K*(lv-le)**2)/1000,
              'UHPC_corr_P_MN':(self.Az*fz*(-1/L)-self.K*(lv-le)*nu/L)/1e6,
              'UHPC_X_band_force_N_per_mm':fx,'UHPC_Z_band_force_N_per_mm':fz,
              'UHPC_X_band_moment_N':mx,'UHPC_Z_band_moment_N':mz}
        return R,p,diag
    def solve(self,deltas,nonlinear=True):
        outs=[]
        for branch in ['CUV','CU']:
            prev=np.array([17.6,1.7,1.8]) if branch=='CUV' else np.array([22,1.6,0.])
            for d in deltas:
                ids=np.arange(3 if branch=='CUV' else 2)
                def pose(y):return np.r_[y,0.] if branch=='CU' else np.asarray(y)
                def fun(y):return self.reval(d,pose(y),nonlinear)[0][ids]
                trials=[prev[ids],np.array([d*2.0+5.,d*.2+.5,d*.2+.5])[ids]]
                solutions=[]
                for yy in trials:
                    sr=root(fun,yy,method='hybr',options={'xtol':1e-10,'maxfev':500})
                    xx=pose(sr.x);res=np.linalg.norm(fun(sr.x));
                    if res>2e-6 or np.min(xx)<-1e-6:continue
                    # effective Hessian via numerical differentiation of analytic exact residuals
                    Jac=np.empty((len(ids),len(ids)))
                    for j in ids:
                        h=1e-4*(1+abs(xx[j]));shift=np.zeros(3);shift[j]=h
                        Jac[:,j]=(self.reval(d,xx+shift,nonlinear)[0][ids]-self.reval(d,xx-shift,nonlinear)[0][ids])/(2*h)
                    eig=np.linalg.eigvalsh((Jac+Jac.T)/2).min()
                    rv=self.reval(d,xx,nonlinear)[0][2]
                    if eig>1e-7 and (branch=='CUV' or rv>-1e-6):
                        solutions.append((np.linalg.norm(xx-prev),xx,res,eig,rv))
                if solutions:
                    _,xx,res,eig,rv=min(solutions,key=lambda z:z[0]);prev=xx
                    R,load,diag=self.reval(d,xx,nonlinear)
                    out=dict(model=self.name,nonlinear=nonlinear,branch=branch,Delta_mm=d,C_mm=xx[0],U_mm=xx[1],V_mm=xx[2],P_MN=load,residual_kN=res,eigmin=eig,RV_kN=rv)
                    out.update(diag);outs.append(out)
                    print('STATE',self.name,'nonlinear',nonlinear,branch,d,'P',round(load,5),'C',round(xx[0],3),'U',round(xx[1],3),'V',round(xx[2],3),'ein',round(diag.get('ez',0),6),'ex',round(diag.get('ex',0),6),flush=True)
                else:print('MISS',self.name,nonlinear,branch,d,flush=True)
        return outs

if __name__=='__main__':
    chi,aa=r.shape([(.0,.5,r.hermite(0,.5,1,2**-.5,0,-1,-np.pi**2/4,0)),(.5,1,r.hermite(.5,1,2**-.5,0,-1,-np.pi/2,0,0))],3)
    ds=[1,2,3,4,5,7.5,10,12.5,15,17.5,20,22.5,25,27.5,30,32.5,35,37.5,40,45,50]
    all=[]
    for width in [.125,.0625]:
        mod=Model(chi,'双环分段带宽_'+str(width),width)
        all+=mod.solve(ds,True)
    df=pd.DataFrame(all);df.to_csv(P/'BH100_INP_UHPC多折线_双环控制带三元敏感性.csv',index=False)
    print('FINAL',df[['model','branch','Delta_mm','P_MN','C_mm','ex','ez','lambda_tangent_Nmm']].to_string(index=False),flush=True)

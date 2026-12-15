"""UHPC_UC141 from user-supplied formal DIRECT INP: full 30+23 tabular pairs.
Only for monotonic single-axis envelope. Stress positive in tension, negative in compression.
No Abaqus CDP multiaxial behavior or plastic state assumed.
"""
import numpy as np,pandas as pd
from pathlib import Path
P=Path('/mnt/data');E=43400.
C=np.array([
(119.49,0,0),(132.75,.0000913521,.014607),(141.10,.000248848,.0362051),(138.58,.000656904,.0892994),
(132.28,.00115204,.148118),(123.94,.00169426,.207765),(114.85,.00225371,.265113),(112.11,.00242185,.281590),
(108.49,.00264516,.302951),(105.83,.00281164,.318494),(101.49,.00308658,.343460),(98.96,.00324981,.357869),
(97.31,.00335783,.367238),(89.50,.00388770,.411269),(87.31,.00404324,.423590),(84.49,.00424814,.439408),
(82.46,.00439998,.450827),(76.16,.00489512,.486296),(70.55,.00537442,.518103),(53.58,.00716538,.616623),
(42.57,.00881905,.683619),(35.06,.01039230,.731449),(29.67,.01191630,.767066),(25.65,.01340890,.794518),
(22.56,.01488020,.816278),(20.11,.01633670,.833927),(19.99,.01641340,.834769),(16.49,.01922010,.860772),
(15.12,.02065170,.871207),(12.50,.02421190,.891565)
],float)
T=np.array([
(5.571309,0,0),(6.203384,.000246,.393674),(6.631260,.000333,.439294),(6.919437,.000424,.477144),
(7.107793,.000517,.509385),(7.222692,.000611,.537378),(7.282395,.000707,.562037),(7.3,.000804,.584009),
(7.285159,.000901,.603772),(7.245135,.000999,.621684),(7.185490,.001098,.638025),(7.110544,.001197,.653016),
(7.023690,.001296,.666835),(6.927620,.001396,.679628),(6.824487,.001495,.691516),(6.716025,.001595,.702599),
(6.603636,.001695,.712964),(6.488463,.001794,.722682),(5.898099,.002294,.763513),(5.3246,.002793,.794881),
(4.793703,.003292,.819813),(4.312849,.003789,.840127),(2.851377,.005766,.893861)
],float)

def make_signed():
    # combine negative compression and positive tension, with a unique origin
    c=np.c_[-(C[:,1]+C[:,0]/E), -C[:,0], C[:,2], np.ones(len(C))]
    t=np.c_[T[:,1]+T[:,0]/E,T[:,0],T[:,2],np.zeros(len(T))]
    c0=np.array([[0.,0.,0.,-1]])
    t0=np.array([[0.,0.,0.,0.]])
    arr=np.vstack([c,c0,t0,t]);ind=np.argsort(arr[:,0]);arr=arr[ind]
    # combine duplicate zero
    arr=arr[np.r_[True,np.diff(arr[:,0])!=0]]
    return arr

class UniAxial:
    def __init__(self):
        arr=make_signed(); self.e=arr[:,0];self.s=arr[:,1]
        self.ks=np.diff(self.s)/np.diff(self.e)
        self.psi=np.zeros(len(self.e))
        zero=int(np.argmin(abs(self.e)))
        for i in range(zero,len(self.e)-1): self.psi[i+1]=self.psi[i]+(self.s[i]+self.s[i+1])*.5*(self.e[i+1]-self.e[i])
        for i in range(zero-1,-1,-1): self.psi[i]=self.psi[i+1]-(self.s[i]+self.s[i+1])*.5*(self.e[i+1]-self.e[i])
        assert np.all(np.diff(self.e)>0)
    def point(self,e):
        i=np.searchsorted(self.e,e,side='right')-1
        i=max(0,min(i,len(self.ks)-1))
        if e<self.e[0]:return self.s[0],self.psi[0]+self.s[0]*(e-self.e[0]),0.
        if e>self.e[-1]:return self.s[-1],self.psi[-1]+self.s[-1]*(e-self.e[-1]),0.
        de=e-self.e[i];return self.s[i]+self.ks[i]*de, self.psi[i]+self.s[i]*de+.5*self.ks[i]*de**2,self.ks[i]
    def segment_coeff(self,e):
        i=max(0,min(np.searchsorted(self.e,e,side='right')-1,len(self.ks)-1))
        if e<self.e[0]:return self.s[0],0.,self.psi[0]-self.s[0]*self.e[0]
        if e>self.e[-1]:return self.s[-1],0.,self.psi[-1]-self.s[-1]*self.e[-1]
        k=self.ks[i];a=self.s[i]-k*self.e[i]
        c=self.psi[i]-a*self.e[i]-.5*k*self.e[i]**2
        return a,k,c
    def thickness(self,e0,kappa,t=42.):
        """Exact (analytic segment) (Ucorr in MPa*mm, force in MPa*mm, moment MPa*mm2)
           where Ucorr=integral (psi - E*e**2/2), S0=dUcorr/de0, S1=dUcorr/dkappa.
        """
        xa,xb=-t/2,t/2
        if abs(kappa)<1.e-17:
            sig,psi,_=self.point(e0);return t*(psi-.5*E*e0**2),t*(sig-E*e0),0.
        cs=[xa,xb]+[(p-e0)/kappa for p in self.e if xa+1e-10 < (p-e0)/kappa <xb-1e-10]
        cs=np.sort(np.array(cs));cs=np.unique(cs)
        ene=stress0=moment=0.
        for x0,x1 in zip(cs[:-1],cs[1:]):
            if x1-x0<1e-12:continue
            em=e0+kappa*(x1+x0)/2
            a,b,c=self.segment_coeff(em)
            S0=x1-x0;S1=(x1*x1-x0*x0)/2;S2=(x1**3-x0**3)/3
            J1=e0*S0+kappa*S1;J2=e0**2*S0+2*e0*kappa*S1+kappa**2*S2
            ene+=c*S0+a*J1+.5*(b-E)*J2
            stress0+=a*S0+(b-E)*J1
            moment+=(a+(b-E)*e0)*S1+(b-E)*kappa*S2
        return ene,stress0,moment

if __name__=='__main__':
    u=UniAxial();arr=make_signed();
    rows=[]
    for i,(e,s,d,isc) in enumerate(arr):
        rows.append({'index':i,'sign':'compression' if e<0 else 'tension' if e>0 else 'zero', 'total_strain_signed':e, 'stress_signed_MPa':s, 'damage_input':d,'axial_energy_MPa':u.psi[i], 'next_segment_tangent_MPa':u.ks[i] if i<len(u.ks) else np.nan})
    pd.DataFrame(rows).to_csv(P/'BH100_UHPC_UC141_正式INP总应变完整多折线与能量.csv',index=False)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams['font.family']='DejaVu Sans'
    fig,axs=plt.subplots(1,2,figsize=(10,4)); cc=arr[arr[:,0]<0];tt=arr[arr[:,0]>0]
    axs[0].plot(-np.r_[cc[:,0],0],-np.r_[cc[:,1],0],'.-',label='INP converted envelope')
    axs[1].plot(np.r_[0,tt[:,0]],np.r_[0,tt[:,1]],'.-',label='INP converted envelope')
    axs[0].set_xlabel('Compressive total strain');axs[0].set_ylabel('Compression magnitude (MPa)')
    axs[1].set_xlabel('Tensile total strain');axs[1].set_ylabel('Tension (MPa)')
    for ax in axs:ax.grid(alpha=.25)
    fig.tight_layout();fig.savefig(P/'BH100_UHPC_UC141_正式INP多折线应力应变包络.png',dpi=180)
    print('tensile peak',max([(x,y) for x,y in zip(u.e,u.s)] if False else [('x',0)])) if False else None
    for e in [-.0035,.000972203,.000128371]:print('MATERIAL',e,'SIG PSI K',u.point(e))
    for e,k in [(-.0030,-.00004),(-.0010,.00004),(.00015,.00002)]:
        A,B,C=u.thickness(e,k);h=1e-8
        Ap=u.thickness(e+h,k)[0];Am=u.thickness(e-h,k)[0]
        print('THICKNESS',e,k,'energy',A,'force',B,'moment',C,'finiteD', (Ap-Am)/(2*h),'error',B-(Ap-Am)/(2*h))

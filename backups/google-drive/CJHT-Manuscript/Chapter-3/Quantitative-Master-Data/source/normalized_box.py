# -*- coding: utf-8 -*-
"""Scale-free model of UCFT sandwich box: all geometry normalized by symbolic B.
No absolute B is supplied in the structural calculation.
Zhou Siming equivalent longitudinal webs and diaphragms use t_web/B=delta.
Returns nbar=Nbox/B^2 (N/mm^2), wbar=gbox*1e6/B^2 (kN/m^3), eta=1000*nbar/wbar (m).
Original fixed-B reference can be reproduced by B=6000 mm and delta=12/6000.
"""
from __future__ import annotations
import numpy as np

Es=206000.; nu_s=.3; nu_u=.2; gam_s=78.5; gam_u=25.


def calculate(xi, alpha, beta, fy=355., fu=126., Eu=48600., kappa=.20, delta=.002, nweb=9):
    xi,alpha,beta=np.broadcast_arrays(np.asarray(xi,float),np.asarray(alpha,float),np.asarray(beta,float))
    tau=1/(xi+2)  # T/B
    rho=xi/(xi+2) # b/B
    ell=beta*rho   # L/B
    tf=alpha*tau/2
    hc=(1-alpha)*tau
    # Single longitudinal panel areas normalized by B^2.
    a_sf=alpha*tau*rho
    a_web=nweb*delta*hc*np.ones_like(xi)
    a_U=hc*rho-a_web
    if np.any(a_U<=0):raise ValueError('equivalent web area exceeds core area')
    # Orthotropic flexural stiffnesses normalized by B^3.
    sx=Es*(tau**3-hc**3)/12
    sy=sx+Es*a_web*hc**2/(12*rho)
    cy=Eu*hc**3/12*(1-a_web/(hc*rho))
    Dx=sx+Eu*hc**3/12
    Dy=sy+cy
    Gs=Es/(2*(1+nu_s)); Gu=Eu/(2*(1+nu_u))
    a0=(rho-tf)*(tau-tf)
    p_over_t=2*((rho-tf)+(tau-tf))/tf
    q=hc/(rho-2*tf)
    bshape=(1-.63*q+.052*q**5)/3
    Dxy=.5*(Gs*4*a0**2/(rho*p_over_t)+Gu*bshape*(rho-2*tf)*hc**3/rho)
    H=Dxy+nu_s*sx+nu_u*cy
    # Exact ratio of force to B^2 (N/mm^2); min over half-wave count.
    mm=np.arange(1,13,dtype=float).reshape((12,)+(1,)*xi.ndim)
    ncr_line=(np.pi**2)*(Dx*ell**2/(mm**2*rho**4)+Dy*mm**2/(ell**2)+2*H/rho**2)
    mode=np.argmin(ncr_line,axis=0)+1
    ncr=np.min(ncr_line,axis=0)
    n0=fy*(a_sf+a_web)+fu*a_U
    lam=np.sqrt(n0/(ncr*rho))
    phip=np.where(lam<=.673,1.,(1-.22/np.maximum(lam,1e-30))/np.maximum(lam,1e-30))
    phip=np.minimum(1.,phip)
    Phi=.684*lam**2-.012*lam+.5
    phi_c=1/(Phi+np.sqrt(np.maximum(0.,Phi**2-lam**2)))
    nwall=phip*fy*a_sf+phi_c*(fu*a_U+fy*a_web)
    ncorner=4*tau**2*(alpha*fy+(1-alpha)*fu)
    nbox=4*nwall+ncorner
    # Per-longitudinal-length areal weight normalized by B^2.
    wlong=4*(gam_s*(a_sf+a_web)+gam_u*a_U)+4*tau**2*(alpha*gam_s+(1-alpha)*gam_u)
    # Composite horizontal ring, with 9 transverse interior webs on EACH of four sides.
    ring_a=rho**2-(rho-2*kappa)**2
    vweb=4*nweb*delta*hc*kappa
    vskin=ring_a*alpha*tau
    vu=ring_a*hc-vweb
    if np.any(rho-2*kappa<=0) or np.any(vu<=0):raise ValueError('invalid ring geometry/volume')
    wdiaph=(gam_s*(vskin+vweb)+gam_u*vu)/ell
    wbox=wlong+wdiaph
    return dict(xi=xi,alpha=alpha,beta=beta,kappa=kappa,delta=delta,
                tau=tau,rho=rho,ell=ell,tf_over_B=tf,tc_over_B=hc,
                nwall=nwall,ncorner=ncorner,nbox=nbox,
                wlong=wlong,wdiaph=wdiaph,wbox=wbox,
                eta_wall=1000*nwall/(gam_s*(a_sf+a_web)+gam_u*a_U),
                eta_long=1000*nbox/wlong,
                eta_box=1000*nbox/wbox,
                mode=mode,lam=lam,phi_p=phip,phi_c=phi_c,ring_a=ring_a,
                gD_ratio=wdiaph/wbox)

if __name__=='__main__':
    a=calculate(40.,.12,1.)
    print('xi=40 alpha=.12 beta=1 B symbolic: eta=',a['eta_box'])

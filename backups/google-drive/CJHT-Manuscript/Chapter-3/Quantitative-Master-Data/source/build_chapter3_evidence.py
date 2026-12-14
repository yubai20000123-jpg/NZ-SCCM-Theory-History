#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三章现行normalized_box.py的只读向量化证据导出。
主内核calculate()原样调用；辅助中间量严格复写原核代数以供数值分项审计。
无绝对箱宽B；内部连续等效隔板 nweb=9、t_web/B=0.002；组合环板h_D/B=0.2，轴向厚度T。
运行: python build_chapter3_evidence.py --out /your/dir
依赖numpy标准库。xlsx单独由artifact_tool脚本从本输出摘要生成。
"""
from __future__ import annotations
import argparse, csv, gzip, json, math, pathlib, hashlib
import numpy as np
from normalized_box import calculate, Es, nu_s, nu_u, gam_s, gam_u

FY=355.0
FU={'UC180':126.0,'C60':42.0}
EU={'UC180':48600.0,'C60':36000.0}
DELTA=0.002
NWEB=9
KAPPA=0.2


def detailed(xi, alpha, beta, material='UC180'):
    """现行程序的输入及输出；分项按相同代数计算，并逐点强制核对。"""
    fu,Eu=FU[material],EU[material]
    r=calculate(xi,alpha,beta,fy=FY,fu=fu,Eu=Eu,kappa=KAPPA,delta=DELTA,nweb=NWEB)
    xi,alpha,beta=np.broadcast_arrays(np.asarray(xi,float),np.asarray(alpha,float),np.asarray(beta,float))
    tau=1/(xi+2); rho=xi/(xi+2); ell=beta*rho; tf=alpha*tau/2; hc=(1-alpha)*tau
    asf=alpha*tau*rho; aw=NWEB*DELTA*hc; au=hc*rho-aw
    sx=Es*(tau**3-hc**3)/12
    cxb=Eu*hc**3/12
    sy=sx+Es*aw*hc**2/(12*rho)
    cy=Eu*hc**3/12*(1-aw/(hc*rho))
    dx=sx+cxb; dy=sy+cy
    Gs=Es/(2*(1+nu_s)); Gu=Eu/(2*(1+nu_u))
    a0=(rho-tf)*(tau-tf)
    p_over_t=2*((rho-tf)+(tau-tf))/tf
    q=hc/(rho-2*tf)
    bshape=(1-.63*q+.052*q**5)/3
    dxy=.5*(Gs*4*a0**2/(rho*p_over_t)+Gu*bshape*(rho-2*tf)*hc**3/rho)
    H=dxy+nu_s*sx+nu_u*cy
    mm=np.arange(1,13,dtype=float).reshape((12,)+(1,)*xi.ndim)
    ncrs=(np.pi**2)*(dx*ell**2/(mm**2*rho**4)+dy*mm**2/ell**2+2*H/rho**2)
    ncr=ncrs.min(axis=0)
    ns0=FY*asf; nw0=FY*aw; nu0=fu*au; n0=ns0+nw0+nu0
    ns=r['phi_p']*ns0
    nw=r['phi_c']*nw0
    nu=r['phi_c']*nu0
    nw_calc=ns+nw+nu
    gw=gam_s*(asf+aw)+gam_u*au
    eta0=1000*n0/gw
    checks={
        'Dxa': np.max(abs(r['lam']-np.sqrt(n0/(ncr*rho)))),
        'Nwall':np.max(abs(r['nwall']-nw_calc)),
        'eta_wall':np.max(abs(r['eta_wall']-1000*nw_calc/gw)),
        'mode':np.max(abs(r['mode']-np.argmin(ncrs,axis=0)-1)),
        'eta_box':np.max(abs(r['eta_box']-1000*r['nbox']/(r['wlong']+r['wdiaph']))),
        'Nu_box':np.max(abs(r['nbox']-(4*r['nwall']+r['ncorner']))),
        'g_box':np.max(abs(r['wbox']-(r['wlong']+r['wdiaph']))),
    }
    for k,v in checks.items():
        if v>1e-8: raise ArithmeticError((k,float(v)))
    return dict(r=r,xi=xi,alpha=alpha,beta=beta,
        tau=tau,rho=rho,ell=ell,asf=asf,aw=aw,au=au,
        dx=dx,dy=dy,H=H,dxy=dxy,
        Dxs=sx,Dxu=cxb,Dy_s=sy,Dy_u=cy,steel_dx_fraction=sx/dx,
        ncr=ncr,n0=n0,ns0=ns0,nw0=nw0,nu0=nu0,ns=ns,nw=nw,nu=nu,
        gw=gw,eta0=eta0,loss=eta0-r['eta_wall'],
        frac_N0_U=nu0/n0,frac_N0_skin=ns0/n0,frac_N0_web=nw0/n0,
        frac_Nu_U=nu/nw_calc,frac_Nu_skin=ns/nw_calc,frac_Nu_web=nw/nw_calc)


def write_rows(gzhandle, hdr, arrays):
    if len(arrays)!=len(hdr):raise ValueError('headers mismatch')
    block=np.column_stack([np.asarray(x).ravel() for x in arrays])
    np.savetxt(gzhandle,block,delimiter=',',fmt='%.11g')
    return len(block)


def mother32(out):
    xi_vals=np.arange(10,40.0001,1.0)
    beta_vals=np.arange(.5,2.0001,.05)
    alpha_vals=np.arange(.06,.2400001,.001)
    header=['xi_b_over_T','beta_L_over_b','alpha_face','T_over_B','b_over_B','L_over_B',
        'Askin_over_B2','Aweb_over_B2','Acore_over_B2','Dx_over_B3','Dy_over_B3','H_over_B3',
        'Dx_skin_share','Ncr_line_normalized','m_control','lambda_normal','phi_skin','phi_coreweb',
        'N0_skin_norm','N0_web_norm','N0_core_norm','N0_wall_norm',
        'Nu_skin_norm','Nu_web_norm','Nu_core_norm','Nu_wall_norm',
        'N0_core_fraction','Nu_core_fraction','g_wall_norm','eta0_wall_m','eta_wall_m','stability_loss_m']
    summary=[]; rows={}
    for material in ['UC180','C60']:
        p=out/f'3p2_{material}_完整效率母表.csv.gz'
        with gzip.open(p,'wt',encoding='utf-8',newline='',compresslevel=5) as fh:
            fh.write(','.join(header)+'\n')
            total=0
            for xi in xi_vals:
                A,B=np.broadcast_arrays(alpha_vals[None,:],beta_vals[:,None])
                X=np.full_like(A,xi)
                d=detailed(X,A,B,material)
                r=d['r']
                vals=[d['xi'],d['beta'],d['alpha'],d['tau'],d['rho'],d['ell'],
                    d['asf'],d['aw'],d['au'],d['dx'],d['dy'],d['H'],d['steel_dx_fraction'],
                    d['ncr'],r['mode'],r['lam'],r['phi_p'],r['phi_c'],
                    d['ns0'],d['nw0'],d['nu0'],d['n0'],d['ns'],d['nw'],d['nu'],r['nwall'],
                    d['frac_N0_U'],d['frac_Nu_U'],d['gw'],d['eta0'],r['eta_wall'],d['loss']]
                total+=write_rows(fh,header,vals)
                eta=np.asarray(r['eta_wall'])
                for ib,beta in enumerate(beta_vals):
                    yy=eta[ib]; idx=int(np.argmax(yy)); best_alpha=alpha_vals[idx]
                    maxgain=float(yy[idx]-yy[0])
                    gain_24vs6=float(yy[-1]-yy[0])
                    s=[material,xi,round(float(beta),4),float(best_alpha),float(yy[idx]),
                        float(yy[0]),float(yy[-1]),gain_24vs6,maxgain,
                        float(yy[idx]-yy[-1]),
                        int(r['mode'][ib,idx]),float(r['phi_p'][ib,idx]),float(r['phi_c'][ib,idx]),
                        float(d['steel_dx_fraction'][ib,idx]),float(d['frac_Nu_U'][ib,idx]),
                        float(d['eta0'][ib,idx]),float(d['loss'][ib,idx])]
                    summary.append(s)
        rows[material]=total
    hdr=['material','xi','beta','alpha_best','eta_best_m','eta_alpha6_m','eta_alpha24_m',
         'delta_eta_24_minus_6_m','gain_best_vs_6_m','gain_best_vs_24_m',
         'm_best','phi_skin_best','phi_core_best','Dx_skin_share_best','Nu_core_fraction_best',
         'eta0_best_m','stability_loss_best_m']
    with open(out/'3p2_几何点效率与较优配置摘要.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(hdr);w.writerows(summary)
    return dict(xi_count=len(xi_vals),beta_count=len(beta_vals),alpha_count=len(alpha_vals),rows=rows,summary=summary,summary_header=hdr)


def mother33(out):
    xi_vals=np.arange(10,50.0001,1.0)
    beta_vals=np.arange(.5,6.0001,.05)
    alpha_vals=np.arange(.06,.2400001,.002)
    hdr=['xi','beta','alpha_face','m_control','phi_skin','phi_coreweb',
       'N0_wall_norm','Nu_wall_norm','Nu_corner_norm','Nu_box_norm',
       'g_wall_norm','g_long_norm','g_diaphragm_norm','g_box_norm','diaphragm_weight_share',
       'eta_wall_m','eta_long_m','eta_box_m','Dx_skin_share',
       'N0_core_fraction','Nu_core_fraction','T_over_B','b_over_B','L_over_B']
    summary=[]; total=0
    p=out/'3p3_UC180_完整箱柱所有配置母表.csv.gz'
    with gzip.open(p,'wt',encoding='utf-8',newline='',compresslevel=5) as fh:
        fh.write(','.join(hdr)+'\n')
        for xi in xi_vals:
            A,B=np.broadcast_arrays(alpha_vals[None,:],beta_vals[:,None]);X=np.full_like(A,xi)
            d=detailed(X,A,B,'UC180');r=d['r']
            vals=[d['xi'],d['beta'],d['alpha'],r['mode'],r['phi_p'],r['phi_c'],d['n0'],
                r['nwall'],r['ncorner'],r['nbox'],d['gw'],r['wlong'],r['wdiaph'],r['wbox'],r['gD_ratio'],
                r['eta_wall'],r['eta_long'],r['eta_box'],d['steel_dx_fraction'],
                d['frac_N0_U'],d['frac_Nu_U'],d['tau'],d['rho'],d['ell']]
            total+=write_rows(fh,hdr,vals)
            for ib,beta in enumerate(beta_vals):
                eb=r['eta_box'][ib,:]; ew=r['eta_wall'][ib,:]; el=r['eta_long'][ib,:]
                iw=int(np.argmax(ew));il=int(np.argmax(el));ic=int(np.argmax(eb))
                v=[float(xi),float(beta),float(alpha_vals[iw]),float(alpha_vals[il]),float(alpha_vals[ic]),
                   float(ew[iw]),float(el[il]),float(eb[ic]),float(eb[iw]),float(eb[il]),
                   float(eb[ic]-eb[iw]),float(eb[ic]-eb[il]),
                   float(r['gD_ratio'][ib,ic]),float(r['nbox'][ib,ic]),float(r['wlong'][ib,ic]),
                   float(r['wdiaph'][ib,ic]),int(r['mode'][ib,ic]),float(r['phi_p'][ib,ic]),float(r['phi_c'][ib,ic])]
                summary.append(v)
    summary_hdr=['xi','beta','alpha_opt_wall','alpha_opt_long','alpha_opt_box','eta_wall_best_m',
         'eta_long_best_m','eta_box_best_m','eta_box_at_wall_opt_m','eta_box_at_long_opt_m',
         'box_optimization_gain_vs_wallopt_m','box_optimization_gain_vs_longopt_m',
         'gD_share_at_boxopt','Nu_box_norm_at_boxopt','g_long_norm_at_boxopt',
         'g_D_norm_at_boxopt','m_boxopt','phi_skin_boxopt','phi_core_boxopt']
    with open(out/'3p3_几何点_壁板与完整柱最优对照.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(summary_hdr);w.writerows(summary)
    return dict(xi_count=len(xi_vals),beta_count=len(beta_vals),alpha_count=len(alpha_vals),rows=total,summary=summary,summary_header=summary_hdr)


def benchmarks(out):
    selection=[('UC180',10,1,.06),('UC180',10,1,.24),('UC180',20,1,.06),
        ('UC180',20,1,.12),('UC180',20,1,.1755),('UC180',20,1,.24),
        ('UC180',30,1,.06),('UC180',30,1,.24),('UC180',40,1,.06),
        ('UC180',40,1,.24),('UC180',20,.5,.089),('UC180',20,1.4,.1515),
        ('UC180',20,2,.1755),('UC180',40,.5,.24),('UC180',40,2,.24),
        ('C60',10,1,.06),('C60',10,1,.24),('C60',20,1,.06),('C60',20,1,.24),
        ('C60',30,1,.06),('C60',30,1,.24),('C60',40,1,.06),('C60',40,1,.24)]
    hdr=['material','xi','beta','alpha','eta_wall_m','eta0_m','loss_m',
        'Dx_skin_share','Dy_skin_like_share','m','lambda','phi_skin','phi_coreweb',
        'N0_skin_norm','N0_web_norm','N0_core_norm','Nu_skin_norm','Nu_web_norm','Nu_core_norm',
        'N0_U_core_fraction','Nu_U_core_fraction','eta_long_m','eta_box_m','gD_share',
        'Nbox_norm','g_long_norm','g_diaphragm_norm']
    rows=[]
    for mat,xi,beta,alpha in selection:
        d=detailed(xi,alpha,beta,mat);r=d['r']
        rows.append([mat,xi,beta,alpha,*[float(v) for v in [r['eta_wall'],d['eta0'],d['loss'],
            d['steel_dx_fraction'],d['Dy_s']/d['dy']]],int(r['mode']),
            *[float(v) for v in [r['lam'],r['phi_p'],r['phi_c'],
             d['ns0'],d['nw0'],d['nu0'],d['ns'],d['nw'],d['nu'],
             d['frac_N0_U'],d['frac_Nu_U'],r['eta_long'],r['eta_box'],r['gD_ratio'],
             r['nbox'],r['wlong'],r['wdiaph']]]])
    with open(out/'3p1_材料_刚度_承载代表点.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(hdr);w.writerows(rows)
    return hdr,rows


def detailed_box_cases(out):
    hdr=['xi','beta','alpha_plate_opt_refined','alpha_box_opt_refined',
         'eta_wall_plate_opt_m','eta_box_at_plate_opt_m','eta_box_opt_m',
         'eta_gain_reoptimizing_box_m','eta_gain_percent',
         'eta_long_at_boxopt_m','gD_ratio_boxopt','Nu_box_norm','g_long_norm','g_D_norm',
         'mode_boxopt','alpha_long_opt_refined','eta_box_at_long_opt_m','eta_gain_vs_longopt_m']
    rows=[]
    aa=np.arange(.06,.2400001,.0001)
    for xi in [10,15,20,30,40,50]:
      for beta in [.5,1,1.4,2,3,4,6]:
        d=detailed(xi,aa,beta,'UC180');r=d['r']
        iw=int(np.argmax(r['eta_wall']));ic=int(np.argmax(r['eta_box']));il=int(np.argmax(r['eta_long']))
        den=float(r['eta_box'][iw]); opt=float(r['eta_box'][ic]);gain=opt-den
        rows.append([xi,beta,float(aa[iw]),float(aa[ic]),float(r['eta_wall'][iw]),den,opt,gain,
          100*gain/den,float(r['eta_long'][ic]),float(r['gD_ratio'][ic]),
          float(r['nbox'][ic]),float(r['wlong'][ic]),float(r['wdiaph'][ic]),int(r['mode'][ic]),
          float(aa[il]),float(r['eta_box'][il]),float(r['eta_box'][ic]-r['eta_box'][il])])
    with open(out/'3p3_代表工况_含钢率精细复核.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(hdr);w.writerows(rows)
    return hdr,rows


def validate_previous():
    # points already included in previously released third chapter, fixed by current model.
    checks=[('UC180',20,.1755,1,4635.342441949763,3987.5128796895096),
      ('UC180',20,.18,.5,4709.784265455848,3546.6932012838765),
      ('UC180',40,.12,2,3476.253078061404,3244.977845469418),
      ('UC180',40,.24,2,3834.15270495152,3566.5314063146743)]
    for mat,xi,a,b,wall,box in checks:
      r=calculate(xi,a,b,FY,FU[mat],EU[mat])
      if abs(float(r['eta_wall'])-wall)>1e-8 or abs(float(r['eta_box'])-box)>1e-8:raise ArithmeticError((xi,a,b))
    return len(checks)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args()
    out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
    ncheck=validate_previous()
    s32=mother32(out);s33=mother33(out);h1,r1=benchmarks(out);h3,r3=detailed_box_cases(out)
    manifest=dict(model='normalized_box.py / calculate() / copied unchanged',date='2026-11-12',
         materials={'Q355':{'fy_MPa':FY,'Es_MPa':Es,'nu':nu_s,'gamma_kN_m3':gam_s},
            'UC180':{'fu_MPa':126,'Eu_MPa':48600,'nu':nu_u,'gamma_kN_m3':gam_u},
            'C60':{'fu_MPa':42,'Eu_MPa':36000,'nu':nu_u,'gamma_kN_m3':gam_u}},
         delta_tweb_over_B=DELTA,n_equiv_web_per_wall=NWEB,kappa_ring_depth_over_B=KAPPA,
         alpha_definition='2 steel face plates combined thickness / T; excludes equivalent interior webs',
         xi_definition='b/T, b=B-2T',beta_definition='L/b',
         grid32={k:v for k,v in s32.items() if k not in ('summary','summary_header')},
         grid33={k:v for k,v in s33.items() if k not in ('summary','summary_header')},
         n_representative_3p1=len(r1),n_representative_3p3=len(r3),historical_benchmarks_passed=ncheck)
    manifest['files']={p.name:{'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
       for p in out.iterdir() if p.is_file() and p.suffix in ('.csv','.gz')}
    (out/'计算清单与数据校验.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in manifest.items() if k!='files'},ensure_ascii=False,indent=2))

if __name__=='__main__':main()

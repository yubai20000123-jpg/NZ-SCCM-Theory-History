import sys,numpy as np, math
sys.path.insert(0,'/mnt/data/purple_two_mode_20261031');from purple_two_mode import Model, Params, f
for b in [2500,5000]:
 m=Model(Params(b=b,a=b));p=m.p;nu=p.nu
 for name,sh in [('global',m.phi),('local',m.psi)]:
  xx=f.deriv(f.deriv(sh,'x',b),'x',b); yy=f.deriv(f.deriv(sh,'y',b),'y',b); xy=f.deriv(f.deriv(sh,'x',b),'y',b); dy=f.deriv(sh,'y',b)
  bend=f.inner(xx,xx)+f.inner(yy,yy)+2*nu*f.inner(xx,yy)+2*(1-nu)*f.inner(xy,xy)
  G=f.inner(dy,dy)
  ecr=p.t**2/(12*(1-nu**2))*bend/G
  print(b,name,'ecr',ecr,'bend',bend,'geo',G,'old',m.ecr,'ratio',ecr/m.ecr)

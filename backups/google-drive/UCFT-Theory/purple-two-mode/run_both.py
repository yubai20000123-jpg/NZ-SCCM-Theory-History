import sys,csv
sys.path.insert(0,'/mnt/data/purple_two_mode_20261031')
from purple_two_mode import Model, Params, scan
import numpy as np
for b in [2500,5000]:
 p=Params(b=float(b),a=float(b))
 dat=scan(p,[.00005,.0001,.0002,.0004,.0008,.0012,.0018,.0026,.004,.006],cap=True)
 with open(f'/mnt/data/purple_two_mode_20261031/BH_b{b}_two_mode_roots.csv','w') as fh:
  wr=csv.DictWriter(fh,fieldnames=list(dat[0]));wr.writeheader();wr.writerows(dat)

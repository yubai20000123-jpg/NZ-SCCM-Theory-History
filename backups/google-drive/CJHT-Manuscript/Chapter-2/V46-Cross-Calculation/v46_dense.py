import itertools,sys
from pathlib import Path
sys.path.insert(0,'/mnt/data')
from v46_run import write_scan,OUT

def gen_A():
 # Group A: xi 15-40, normalized longitudinal & transverse densities both refined. Full crossed families (not isolated points).
 for L,xi,nl,mu,rl in itertools.product((1800.,3000.),(15.,17.5,20.,22.5,25.,27.5,30.,32.5,35.,37.5,40.),(1,2,3,4,6,8),(.6,.8,1.),(5.,6.,7.,8.,9.,10.)):
  yield (355.,L,xi,nl,mu,rl,0,0.,0.)
  for nt,mt,rt in itertools.product((1,2),(.8,1.,1.25,1.5),(5.,6.,7.,8.,9.,10.)):
   yield (355.,L,xi,nl,mu,rl,nt,mt,rt)

def gen_B():
 for L,xi,nl,mu,rl in itertools.product((1800.,6000.),(40.,45.,50.,55.,60.,65.,70.,75.,80.),(1,2,3,4,6,8),(.6,.8,1.),(5.,7.5,10.)):
  yield (355.,L,xi,nl,mu,rl,0,0.,0.)
  for nt,mt,rt in itertools.product((1,2),(.8,1.,1.5,2.),(5.,6.,7.,8.,9.,10.)):
   yield (355.,L,xi,nl,mu,rl,nt,mt,rt)

if __name__=='__main__':
 write_scan(gen_A(),OUT/'05_加密A_宽厚比15至40_Q355.csv','denseA')
 write_scan(gen_B(),OUT/'06_加密B_宽厚比40至80_Q355.csv','denseB')

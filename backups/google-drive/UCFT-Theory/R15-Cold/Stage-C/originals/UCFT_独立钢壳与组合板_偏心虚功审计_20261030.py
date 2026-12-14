#!/usr/bin/env python3
# S14 offset contribution in the elastic B=0 reference case.
# Uses S14 original 7-B matrices with no spatial quadrature.
import sys, pathlib, csv, math
sys.path.insert(0,'/mnt/data/recovered_account')
import s14_rederived as s
O,M,V,J=s.quarter_7_matrices(N=5,m=4,degree=6)
assert abs(O.sum()-1)<1e-10
M55=M[:,5,5].sum()
assert abs(M55-s.Es/(1-s.nu*s.nu))<1e-7
pairs=[('BH050',2500,15.239541863),('BH100',5000,87.32346523)]
rows=[]
for name,b,W in pairs:
  z=(s.tc+s.ts)/2
  D_ind=2*s.Es/(1-s.nu**2)*s.ts**3/12
  D_offset=2*s.Es/(1-s.nu**2)*s.ts*z*z
  k2=(math.pi/b)**2
  # One S14 complete square half-wave, i.e. area=b^2.
  R_ind=D_ind*(k2*k2)*b*b*W
  R_off=D_offset*(k2*k2)*b*b*W
  R_exact=2*s.ts*z*z*(k2*k2)*W*M55*b*b
  assert abs(R_exact-R_off)<1e-6
  rows.append(dict(case=name,b_mm=b,W_mm=W,zmid_mm=z,one_halfwave_area_mm2=b*b,
      D_ind_2shell_Nmm=D_ind,D_coupled_2shell_Nmm=D_ind+D_offset,
      R_ind_bending_one_halfwave_N=R_ind,
      R_offset_one_halfwave_N=R_off,
      R_offset_from_S14_matrix_N=R_exact,
      R_coupled_bending_one_halfwave_N=R_ind+R_off,
      offset_to_ind_ratio=D_offset/D_ind))
path='/mnt/data/UCFT_独立钢壳_偏心虚功_原S14矩阵验证_20261030.csv'
with open(path,'w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
for row in rows:print(row)
print(path)

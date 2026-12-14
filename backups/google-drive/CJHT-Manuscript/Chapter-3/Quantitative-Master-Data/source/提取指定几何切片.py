#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从完整.csv.gz母表中抽取固定 ξ 或 β 的逐点记录（不修改任何计算值）。
示例：python 提取指定几何切片.py --input ../data/3p2_UC180_完整效率母表.csv.gz --xi 20 --beta 1 --out ../xi20_beta1.csv
"""
import argparse,gzip,csv,pathlib

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--xi',type=float)
 ap.add_argument('--beta',type=float);ap.add_argument('--alpha',type=float);ap.add_argument('--out',required=True)
 args=ap.parse_args();pathlib.Path(args.out).parent.mkdir(parents=True,exist_ok=True)
 with gzip.open(args.input,'rt',encoding='utf8') as inp,open(args.out,'w',encoding='utf-8-sig',newline='') as ou:
  rd=csv.DictReader(inp); wr=csv.DictWriter(ou,fieldnames=rd.fieldnames);wr.writeheader();n=0
  for d in rd:
   match=True
   for param,field in [('xi','xi_b_over_T' if 'xi_b_over_T' in rd.fieldnames else 'xi'),
                       ('beta','beta_L_over_b' if 'beta_L_over_b' in rd.fieldnames else 'beta'),
                       ('alpha','alpha_face')]:
    value=getattr(args,param)
    if value is not None and abs(float(d[field])-value)>1e-8:match=False;break
   if match:wr.writerow(d);n+=1
 print(f'选中 {n} 条数据；写入 {args.out}')

if __name__=='__main__':main()

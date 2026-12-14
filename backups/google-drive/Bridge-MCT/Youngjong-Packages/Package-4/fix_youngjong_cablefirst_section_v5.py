#!/usr/bin/env python3
"""Correct the new VALUE section 9300 and associated 20 TENSTR Lu/L ratios.

Source is the actual Youngjong CableFirst 15/16-stage MCT in this conversation.
Physical correction uses original Section 7101's explicit 2nd-line area, not
its first-line size parameter. Does not change original bridge members.
"""
from pathlib import Path
import csv, math, re, json, hashlib, zipfile
R=Path('/mnt/data')
SRC=R/'Youngjong_先缆后梁_临时地锚五级体系转换'
OUT=R/'Youngjong_CableFirst_V5_SECTION_9300_FIXED'
OUT.mkdir(exist_ok=True)
E=199074995.0  # prior source MAT_1, kN/m^2
old_ties={}
with (SRC/'TEMP_TIE_FORCES_AND_LuL.csv').open(encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        old_ties[int(row['element'])]=row
assert len(old_ties)==20

def get_block(lines,label):
    b=next(i for i,s in enumerate(lines) if s.strip()==label)
    e=next((j for j in range(b+1,len(lines)) if lines[j].startswith('*')),len(lines))
    return b,e

summary={}
for original_name,new_name in [
 ('Youngjong_CableFirst_15Stages_SELFWEIGHT_ONLY.mct','Youngjong_CableFirst_15Stages_SECTION9300_FIXED_V5.mct'),
 ('Youngjong_CableFirst_16Stages_LC02_LC03_TEST.mct','Youngjong_CableFirst_16Stages_SECTION9300_FIXED_V5.mct')]:
    old=(SRC/original_name).read_bytes()
    assert old.startswith(b'*VERSION') or old.startswith(b';')
    assert b'\r\n' in old and not old.startswith(b'\xef\xbb\xbf')
    lines=old.decode('ascii').splitlines()
    sec_start,sec_end=get_block(lines,'*SECTION')
    main_i=next(i for i in range(sec_start+1,sec_end) if lines[i].startswith('7101, VALUE,'))
    source_header=[s.strip() for s in lines[main_i].split(',')]
    source_area=float(lines[main_i+1].split(',')[0].strip())
    source_dim=float(source_header[14])
    assert abs(source_area-0.1373)<1e-12,source_area
    assert abs(source_dim-0.3705)<1e-12,source_dim
    assert len([v for v in lines[main_i+1].split(',')])==6
    assert len([v for v in lines[main_i+2].split(',')])==10
    assert len([v for v in lines[main_i+3].split(',')])==10
    tie_area=source_area/5
    tie_size=source_dim/math.sqrt(5)
    EA=E*tie_area
    t_idx=next(i for i in range(sec_start+1,sec_end) if lines[i].startswith('9300, VALUE,'))
    # The parent SR section is four lines: header, [Area, ASy, ASz, Ixx, Iyy, Izz],
    # 10 sectional-coordinate values, 10 location/modulus values.
    main_header=list(source_header)
    main_header[0]='9300'
    main_header[2]='SEC_TEMP_TIE_1OF5'
    main_header[14]=f'{tie_size:.15g}'
    # Three continuation lines: reproduce parent non-axial properties as unchanged
    # numerical floor; replace only the physical area field for tension-only elements.
    parent_stiff=[s.strip() for s in lines[main_i+1].split(',')]
    parent_stiff[0]=f'{tie_area:.15g}'
    block=[', '.join(main_header),
           '   '+', '.join(parent_stiff),
           lines[main_i+2],
           lines[main_i+3]]
    assert len(block)==4
    # replace only the short 9300 record; original next line is blank
    old_line=lines[t_idx]
    lines[t_idx:t_idx+1]=block
    # change 20 Lu/L fields to preserve source nominal initial T against corrected EA
    changed=[]
    es,ee=get_block(lines,'*ELEMENT')
    for i in range(es+1,ee):
        row=lines[i].strip()
        m=re.match(r'^(\d+),\s*TENSTR,',row)
        if not m:continue
        eid=int(m.group(1))
        if eid not in old_ties:continue
        fields=[x.strip() for x in row.split(',')]
        assert fields[3]=='9300' and len(fields)>=9,(eid,row)
        T=float(old_ties[eid]['estimated_tie_force_kN'])
        prior_r=float(fields[8]);new_r=EA/(EA+T)
        assert 0.5<=new_r<=1.5
        fields[8]=f'{new_r:.14g}'
        lines[i]=', '.join(fields)
        changed.append(dict(element=eid,previous_Lu_over_L=prior_r,new_Lu_over_L=new_r,
                            nominal_tension_kN=T,original_cable_section_area_m2=source_area,
                            revised_tie_area_m2=tie_area,revised_EA_kN=EA))
    assert len(changed)==20,len(changed)
    # Ensure all VALUE sections have precisely 3 continuation lines immediately after the header.
    start,end=get_block(lines,'*SECTION')
    value_n=0
    for i in range(start+1,end):
        if re.match(r'^\d+, VALUE,',lines[i]):
            value_n+=1
            assert i+3<end and not any(lines[i+j].startswith('*') or not lines[i+j].strip() for j in (1,2,3)),(i,lines[i:i+4])
            assert len(lines[i+1].split(','))==6,(i,lines[i+1])
            assert len(lines[i+2].split(','))==10,(i,lines[i+2])
            assert len(lines[i+3].split(','))==10,(i,lines[i+3])
    for i in range(start+1,end):
        if lines[i].startswith('9300, VALUE,'):
            assert lines[i+1].strip().startswith(f'{tie_area:.15g},')
    assert len(re.findall(r'^NAME=CF\d+', '\n'.join(lines),flags=re.M)) in (15,16)
    # Original permanent elements, node records, stage definitions remain byte-for-byte equal.
    new_bytes=('\r\n'.join(lines)+'\r\n').encode('ascii')
    path=OUT/new_name
    path.write_bytes(new_bytes)
    # check same content except the 9300 section expansion and the 20 temporary TENSTR rows
    old_by_lines=old.decode('ascii').splitlines()
    new_compacted=lines.copy()
    sidx=next(i for i,s in enumerate(new_compacted) if s.startswith('9300, VALUE,'))
    new_compacted[sidx:sidx+4]=[old_line]
    for i,s in enumerate(new_compacted):
        match=re.match(r'^(\d+),\s*TENSTR,',s.strip())
        if match and int(match.group(1)) in old_ties:
            original_row=next(v for v in old_by_lines if v.startswith(match.group(1)+', TENSTR,'))
            new_compacted[i]=original_row
    assert old_by_lines==new_compacted,'unexpected additional modifications'
    summary[new_name]={'line_count_before':len(old_by_lines),'line_count_after':len(lines),
                       'VALUE_sections_checked':value_n,'changed_TENSTR':len(changed),
                       'source_area_m2':source_area,'tie_area_m2':tie_area,'tie_size_m':tie_size,
                       'EA_kN':EA,'LuL_min':min(x['new_Lu_over_L'] for x in changed),
                       'LuL_max':max(x['new_Lu_over_L'] for x in changed),
                       'sha256':hashlib.sha256(new_bytes).hexdigest()}
    if '15Stages' in new_name:
        with (OUT/'TEMP_TIE_LuL_CORRECTION_V5.csv').open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.DictWriter(f,fieldnames=changed[0].keys());writer.writeheader();writer.writerows(changed)
(OUT/'STATIC_AUDIT_V5.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'README_V5.md').write_text('''# Youngjong CableFirst V5 — Section 9300 repair

## Direct cause of import failure at old line 4292
`*SECTION` value-type `9300` had only its first row. Three compulsory continuation rows were missing. The first required continuation row contains `Area, ASy, ASz, Ixx, Iyy, Izz`.

## Important physical correction
The original main cable section 7101: first-line `0.3705` is a section **size**, NOT its mechanical area. The section mechanical area is **0.1373 m²**, from the second line. Each of five temporary tie members per original cable end therefore uses **A = 0.1373/5 = 0.02746 m²**. The temporary section size uses the same square-root-of-five scaling of the parent first-line size, and the nonaxial original section values are carried over (their physical significance should be reviewed; the temporary members are `TENSTR`). The previous approximate area 0.0741 m² was wrong, and the 20 new temporary TENSTR Lu/L ratios have been recalculated using E=199074995 kN/m² and their existing nominal target tensions.

## Scope of edits
- New section 9300: one header and three continuation lines, matching the source 7101 `VALUE/SR` format.
- 20 **new** temporary TENSTR elements 9001–9020: replace Lu/L only, preserving nominal target tension under the corrected EA.
- Original 1362 nodes, 2092 elements, material records, permanent section data, load records, boundary records and stage definitions: text unchanged.
- 15-stage and optional 16-stage variants included.
- Each MCT is 7-bit ASCII without BOM and uses CRLF line endings.

## Limitations
This passes a static verification of four-line VALUE section blocks and a delta audit. MIDAS Civil import and nonlinear construction-stage solving have **not** been performed. This is an experimental construction sequence and is not a verified bridge design. Previous-stage saved initial forces are not necessarily compatible with the new construction order.
''',encoding='utf-8')
zip_path=R/'Youngjong_CableFirst_V5_SECTION_9300_修复包.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for p in OUT.iterdir():
        if p.is_file():z.write(p,arcname=p.name)
    z.write(Path(__file__),arcname='fix_youngjong_cablefirst_section_v5.py')
print(json.dumps({'package':str(zip_path),'files':summary},ensure_ascii=False,indent=2))

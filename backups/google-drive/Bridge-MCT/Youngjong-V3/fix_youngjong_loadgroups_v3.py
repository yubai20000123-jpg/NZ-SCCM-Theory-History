from pathlib import Path
import re, json, zipfile, difflib, collections, hashlib

BASE=Path('/mnt/data/Youngjong_施工阶段重建')
OUT=Path('/mnt/data/Youngjong_施工阶段荷载组修复_V3')
OUT.mkdir(exist_ok=True)
inputs=[BASE/'Youngjong_2092_CS_ERECTION.mct', BASE/'Youngjong_2092_CS_BASELINE.mct']

pattern=re.compile(r'CS_LOAD_LC(\d\d)(?!\d)')
repair=[]
for p in inputs:
    raw=p.read_bytes()
    assert b'\xef\xbb\xbf' not in raw[:3]
    original=raw.decode('ascii')
    eols='\r\n' if b'\r\n' in raw else '\n'
    lines=original.splitlines()
    patched=[]
    changed=[]
    for i,l in enumerate(lines,1):
        new,n=pattern.subn(r'CS_LOAD_LC_\1', l)
        patched.append(new)
        if n: changed.append({'line':i,'old':l,'new':new,'replacements':n})
    output='\r\n'.join(patched)+'\r\n'
    name=p.stem+'_LOADGROUP_FIXED_V3.mct'
    dest=OUT/name
    dest.write_bytes(output.encode('ascii'))
    # validate exact field names in section and references in payload, and STAGE
    def segment_after(needle):
        i=next(j for j,s in enumerate(patched) if s.strip()==needle)
        k=next((j for j in range(i+1,len(patched)) if patched[j].lstrip().startswith('*')),len(patched))
        return patched[i+1:k]
    defined_loads={s.strip() for s in segment_after('*LOAD-GROUP') if s.strip() and not s.lstrip().startswith(';')}
    defined_bounds={s.strip() for s in segment_after('*BNDR-GROUP') if s.strip() and not s.lstrip().startswith(';')}
    defined_struct=set()
    # structural groups include long continued lists, collect first tokens at group lines
    for s in segment_after('*GROUP'):
        if s and not s[0].isspace() and not s.startswith(';') and ',' in s:
            defined_struct.add(s.split(',')[0].strip())
    all_load_tokens=collections.Counter(x for row in patched for x in re.findall(r'\bCS_LOAD_[A-Z0-9_]+\b',row))
    unknown_load={key:n for key,n in all_load_tokens.items() if key not in defined_loads}
    assert not unknown_load, unknown_load
    section=''
    record_groups=[]
    for lineno,l in enumerate(patched,1):
        a=l.strip()
        if a.startswith('*'):
            section=a.split(',')[0].upper().split()[0]
            continue
        if a.startswith(';') or not a: continue
        if section in ['*SELFWEIGHT','*CONLOAD','*BEAMLOAD']:
            v=a.split(',')[-1].strip()
            if v.startswith('CS_LOAD_'): record_groups.append((lineno, section, v))
    invalid_records=[z for z in record_groups if z[2] not in defined_loads]
    assert not invalid_records, invalid_records[:10]
    stageidx=next(j for j,s in enumerate(patched) if s.strip()=='*STAGE')
    stage_load=[]; stage_boundary=[]; stage_elem=[]
    for i in range(stageidx+1,len(patched)):
        l=patched[i].strip()
        if l.startswith('*'):break
        for prefix,acc in [('ALOAD=',stage_load),('DLOAD=',stage_load),('ABNDR=',stage_boundary),('DBNDR=',stage_boundary),('AELEM=',stage_elem),('DELEM=',stage_elem)]:
            if l.startswith(prefix):
                fields=[v.strip() for v in l[len(prefix):].split(',')]
                if prefix in ['ALOAD=','DLOAD=','ABNDR=','AELEM=','DELEM=']:
                    acc.extend(fields[::2] if prefix!='DBNDR=' else fields)
                else:acc.extend(fields)
    assert all(x in defined_loads for x in stage_load), (stage_load,defined_loads)
    assert all(x in defined_bounds for x in stage_boundary), (stage_boundary,defined_bounds)
    assert all(x in defined_struct for x in stage_elem), (stage_elem,defined_struct)
    assert len(lines)==len(patched)
    # compare all rows ignoring changed token; guarantee numeric content and all unchanged
    assert all(pattern.sub(r'CS_LOAD_LC_\1', l)==modified for l,modified in zip(lines,patched))
    changes=collections.Counter()
    for c in changed:
        if c['line'] in range(next(i+1 for i,z in enumerate(lines) if z.strip()=='*LOAD-GROUP'), next(i+1 for i,z in enumerate(lines) if z.strip()=='*MATERIAL')):changes['load_group_declaration']+=1
        elif c['old'].startswith('ALOAD='):changes['stage_activation_line']+=1
        else:changes['other']+=1
    repair.append({'source':p.name,'output':dest.name, 'source_sha256':hashlib.sha256(raw).hexdigest(),'result_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'original_lines':len(lines),'changed_lines':len(changed),'categories':dict(changes),'defined_load_groups':len(defined_loads),'load_records_validated':len(record_groups),'stage_load_group_refs_validated':len(stage_load),'stage_boundary_refs_validated':len(stage_boundary),'stage_element_refs_validated':len(stage_elem),'unmatched_load_group_refs':unknown_load,'edits':changed})

readme=f'''# Youngjong 2092 施工阶段 MCT：荷载组修复 V3\n\n## 错误定位\n\n用户导入 ERECTION 文件时报错：\n`指定的荷载组名称((null))不存在。 Run Error : command in line 5042`\n\n原始 MCT 第 5042 行属于 `*CONLOAD`，内容为\n`134, 0, 0, -68.6661633, 0, 0, 0, CS_LOAD_LC_04`。\n原文件的 `*LOAD-GROUP` 区却定义了 `CS_LOAD_LC04`，即漏掉 `LC` 和工况编号间的下划线。\n\n**V3 统一采用数据记录中已有的 `CS_LOAD_LC_XX` 名称。**\n因此只修改了12条 `*LOAD-GROUP` 声明及 `*STAGE` 中的 `ALOAD=` 引用，而没有改动任何节点、单元、材料、截面、荷载数值、施工工序或 `*INIFORCE`。\n\n对应文件：\n- `Youngjong_2092_CS_ERECTION_LOADGROUP_FIXED_V3.mct`（六阶段）\n- `Youngjong_2092_CS_BASELINE_LOADGROUP_FIXED_V3.mct`（两阶段）\n\n## 程序核验结果\n\n'''
for a in repair:
    readme+=f"- **{a['output']}**：行数 {a['original_lines']}，修改行数 {a['changed_lines']}，荷载组声明 {a['defined_load_groups']} 个，核对荷载记录 {a['load_records_validated']} 条；阶段荷载组引用 {a['stage_load_group_refs_validated']} 条；边界组引用 {a['stage_boundary_refs_validated']} 条；结构组引用 {a['stage_element_refs_validated']} 条；所有引用均存在。\n"
readme+='''\n核对依据：MIDAS Civil MCT Quick Reference 的 `*LOAD-GROUP`、`*CONLOAD`、`*BEAMLOAD`、`*STAGE`。\n\n## 限制\n\n本次属于文本数据和字段名一致性核验，**尚未经 MIDAS Civil 软件实际导入或计算求解**。由于原 MCB 不含真实施工阶段，阶段顺序与临时支座仍属建模假定；本次没有更改这些假定。若导入后出现下一条错误，请给出新的行号与原始报错。\n'''
(OUT/'README_V3_修复说明.md').write_text(readme,encoding='utf-8')
(OUT/'V3_字段核验.json').write_text(json.dumps(repair,ensure_ascii=False,indent=2),encoding='utf-8')
zipout=Path('/mnt/data/Youngjong_施工阶段_荷载组修复_V3.zip')
with zipfile.ZipFile(zipout,'w',zipfile.ZIP_DEFLATED) as z:
    for p in OUT.iterdir():z.write(p,p.name)
    z.write(Path(__file__), Path(__file__).name)
print('OUTPUTS:',[str(p) for p in OUT.iterdir()])
print('ZIP',zipout,zipout.stat().st_size)
for a in repair:
 print({k:v for k,v in a.items() if k!='edits'})
 print('First changes:',a['edits'][:2], 'Last:',a['edits'][-2:])

"""Minimal V3 -> V4 correction to MIDAS Civil *STAGE six-field NAME records.
Source authority: uploaded native 龙滩天湖特大桥试设计20241201.mct:
; NAME=NAME, DURATION, bSAVESTAGE, bSAVESTEP, bINCRESTEP, INCRESTEP
NAME=..., 35, YES, NO, NO, 5
No geometry, load, boundary or activation logic is changed.
"""
from pathlib import Path
import re, json, difflib, hashlib, zipfile, collections
ROOT=Path('/mnt/data')
IN=ROOT/'Youngjong_施工阶段荷载组修复_V3'
OUT=ROOT/'Youngjong_施工阶段_字段修复_V4'
OUT.mkdir(exist_ok=True)
files=[
 IN/'Youngjong_2092_CS_ERECTION_LOADGROUP_FIXED_V3.mct',
 IN/'Youngjong_2092_CS_BASELINE_LOADGROUP_FIXED_V3.mct',
]
ref=(ROOT/'龙滩天湖特大桥试设计20241201.mct').read_text(encoding='gb18030',errors='replace')
assert '; NAME=NAME, DURATION, bSAVESTAGE, bSAVESTEP, bINCRESTEP, INCRESTEP' in ref
reports=[]
for path in files:
    original=path.read_bytes()
    assert original.startswith(b'*') or original.startswith(b';')
    assert not original.startswith(b'\xef\xbb\xbf')
    assert b'\r\n' in original
    lines=original.decode('ascii').splitlines()
    stage=False; fixes=[]; newlines=[]
    for no, line in enumerate(lines,1):
        stripped=line.strip()
        if stripped.startswith('*'):
            stage=(stripped=='*STAGE')
        patched=line
        if stage and stripped.upper().startswith('NAME='):
            # Stage NAME=NAME, DURATION, bSAVESTAGE, bSAVESTEP, bINCRESTEP, INCRESTEP
            parts=[v.strip() for v in stripped.split(',')]
            if len(parts)!=4:
                raise ValueError(f'Unexpected original stage record: {no}: {line}')
            assert re.match(r'NAME=[\w_-]+$',parts[0]),(no,parts)
            assert float(parts[1])>0
            assert parts[2] in ('YES','NO') and parts[3] in ('YES','NO')
            patched=line+', NO, 5'
            fixes.append(dict(line=no,before=line,after=patched))
        newlines.append(patched)
    assert len(lines)==len(newlines)
    if 'ERECTION' in path.name: assert len(fixes)==6
    else: assert len(fixes)==2
    # No other changes accepted
    assert all(a==b for a,b in zip(lines,newlines) if not a.strip().startswith('NAME='))
    assert all(len([x for x in ln.split(',')])==6 for ln in newlines if ln.strip().startswith('NAME='))
    dest=OUT/(path.stem+'_STAGE6_V4.mct')
    dest.write_bytes(('\r\n'.join(newlines)+'\r\n').encode('ascii'))
    r={
      'source':path.name,'output':dest.name,'changed_lines':len(fixes),
      'source_sha256':hashlib.sha256(original).hexdigest(),
      'output_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),
      'total_lines':len(newlines),'modifications':fixes,
      'file_encoding':'ASCII without BOM, CRLF',
      'fixed_fields':{'bINCRESTEP':'NO','INCRESTEP':5}
    }
    reports.append(r)
    print(f'{dest} ({dest.stat().st_size} bytes): {len(fixes)} records corrected')
(OUT/'V4_修改明细.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'README_V4_施工阶段字段修复.md').write_text('''# Youngjong 施工阶段 MCT V4：材料非线性荷载增加步数错误修复

## 报错

原 V3 导入时：`[错误] 施工阶段 数据内有错误。(项目:材料非线性分析的荷载增加步数)`，`Run Error : command in line 8102-8105`。

## 确认原因

用户提供的 MIDAS Civil 原生导出 `龙滩天湖特大桥试设计20241201.mct` 的 `*STAGE` 指令采用六字段格式：

```text
; NAME=NAME, DURATION, bSAVESTAGE, bSAVESTEP, bINCRESTEP, INCRESTEP
NAME=..., 35, YES, NO, NO, 5
```

而 V3 施工阶段的 `NAME=` 行仅四字段，缺少 `bINCRESTEP`（是否使用材料非线性分析荷载增加步）与 `INCRESTEP`（增加步数），因此本版每条阶段定义后添加 `, NO, 5`。这与原生导出示例一致，`NO` 表示未启用该设置；5 是格式要求下保留的合法步数占位值，不表示已开展材料非线性计算。

## 修复内容

- `ERECTION`（六阶段）：6条 `NAME=` 记录修改；其余全部不变
- `BASELINE`（两阶段）：2条 `NAME=` 记录修改；其余全部不变
- 保留源文件相同的行数和行号、节点、单元、材料、截面、原始索初力、荷载、荷载组、结构组、边界组及各施工阶段激活、钝化顺序
- 编码：ASCII、无BOM、CRLF

## 使用说明

优先尝试 `Youngjong_2092_CS_ERECTION_LOADGROUP_FIXED_V3_STAGE6_V4.mct`。两阶段基线也使用同一六字段语法，便于隔离施工阶段语法与模型逻辑。

**边界：** 此为真实参照 MCT 支持的语法修复及静态检验，尚未通过 MIDAS Civil 运行验证，也不构成非线性平衡或施工路径的力学正确性验证。原始 Youngjong 模型没有实际施工过程信息，本模型施工阶段、时长和临时支承仍属新增假定。
''',encoding='utf-8')
archive=ROOT/'Youngjong_施工阶段_V4_荷载增加步数字段修复.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for path in sorted(OUT.iterdir()):
        z.write(path,arcname=path.name)
    z.write(Path(__file__),arcname=Path(__file__).name)
print('PACKAGE',archive,archive.stat().st_size)

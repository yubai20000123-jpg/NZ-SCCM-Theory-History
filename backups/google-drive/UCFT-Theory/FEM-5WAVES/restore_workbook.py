#!/usr/bin/env python3
"""Rebuild one public workbook from its adjacent manifest and native parts."""
import hashlib, json, lzma, pathlib, re, sys, zipfile
p=pathlib.Path(sys.argv[1]).resolve()
d=json.loads(p.read_text(encoding='utf-8'))
if p.name!='manifest.json' or not re.fullmatch(r'BH[0-9]{3}_20F_5WAVES_public[.]xlsx',d['workbook']):
    raise ValueError('unexpected manifest or workbook name')
expected={'[Content_Types].xml','_rels/.rels','xl/_rels/workbook.xml.rels','xl/workbook.xml','xl/styles.xml','xl/theme/theme1.xml','docProps/core.xml','docProps/app.xml'}|{'xl/worksheets/sheet'+str(i)+'.xml' for i in range(1,18)}
if set(d['part_sha256'])!=expected:
    raise ValueError('unexpected XLSX structure')
h=lambda b:hashlib.sha256(b).hexdigest()
seen=set()
parts={}
for item in d['components']:
    name=item['file']
    if not re.fullmatch(r'(?:workbook_core[.]zip|sheet[0-9]{1,2}[.]xml[.]xz)',name) or name in seen:
        raise ValueError('unexpected component name')
    seen.add(name)
    blob=(p.parent/name).read_bytes()
    if len(blob)!=item['size'] or h(blob)!=item['sha256']:
        raise ValueError('component checksum mismatch: '+name)
    if name.endswith('.xz'):
        target='xl/worksheets/'+name.removesuffix('.xz')
        if target in parts: raise ValueError('duplicate part')
        payload=lzma.decompress(blob)
        if len(payload)!=item['decoded_size']: raise ValueError('decoded size mismatch')
        parts[target]=payload
    else:
        import io
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            for part in z.namelist():
                if part in parts or part not in d['part_sha256']:
                    raise ValueError('duplicate or unexpected XML part')
                parts[part]=z.read(part)
if set(parts)!=set(d['part_sha256']) or any(h(v)!=d['part_sha256'][k] for k,v in parts.items()):
    raise ValueError('decoded XML member checksum mismatch')
output=pathlib.Path(d['workbook'])
with zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED) as z:
    for k in sorted(parts): z.writestr(k,parts[k])
print('已核验工作簿 XML 全部成员：',output)

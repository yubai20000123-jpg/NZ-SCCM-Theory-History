#!/usr/bin/env python3
"""Verify all fragments of an archived Q table and recreate its original CSV."""
import hashlib, json, lzma, pathlib, re, sys
from tempfile import TemporaryFile

manifest=pathlib.Path(sys.argv[1]).resolve()
m=json.loads(manifest.read_text(encoding='utf-8'))
name=m['output']
if manifest.name!='manifest.json' or not re.fullmatch(r'full_outer_Q(?:355|420)[.]csv',name):
    raise ValueError('Unexpected supported table name')
if not 0<m['decoded_size']<=104857600:
    raise ValueError('Unexpected decoded size')
def check(f, expected_size, expected_hash):
    f.seek(0)
    sha=hashlib.sha256(); size=0
    while block:=f.read(1024**2):
        size+=len(block);sha.update(block)
    if size!=expected_size or sha.hexdigest()!=expected_hash:
        raise ValueError('Size or checksum mismatch')
    f.seek(0)

with TemporaryFile() as archive, TemporaryFile() as csv:
    for i,item in enumerate(m['parts'],1):
        part=item['file']
        if part!=f'{name}.xz.{i:03d}':
            raise ValueError('Unexpected part name or order')
        with (manifest.parent/part).open('rb') as f:
            check(f,item['size'],item['sha256'])
            while block:=f.read(1024**2):archive.write(block)
    check(archive,m['archive_size'],m['archive_sha256'])
    size=0
    with lzma.LZMAFile(archive) as r:
        while block:=r.read(1024**2):
            size+=len(block)
            if size>m['decoded_size']:raise ValueError('Unexpected output size')
            csv.write(block)
    check(csv,m['decoded_size'],m['decoded_sha256'])
    with pathlib.Path(name).open('xb') as o:
        while block:=csv.read(1024**2):o.write(block)
print('已按原始 SHA-256 核验并恢复：',name)

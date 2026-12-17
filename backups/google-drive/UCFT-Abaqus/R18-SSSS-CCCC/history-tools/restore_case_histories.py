"""Restore original case CSVs from the R18 combined CSV.xz and check SHA-256."""
import argparse
import collections
import csv
import hashlib
import json
import lzma
from pathlib import Path
import re

here = Path(__file__).resolve().parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('output', type=Path, help='new directory for the restored case tables')
a = p.parse_args()
m = json.loads((here / 'history-restore-manifest.json').read_text(encoding='utf-8'))
b = lzma.open(here.parent / 'ALL_48_FULL_HISTORIES.csv.xz', 'rb').read()
if hashlib.sha256(b).hexdigest() != m['combined_csv_sha256']:
    raise SystemExit('Combined CSV checksum mismatch')
header, *lines = b.splitlines(keepends=True)
col = next(csv.reader([header.decode('utf-8')])).index('case_id')
rows = collections.defaultdict(list)
for line in lines:
    rows[next(csv.reader([line.decode('utf-8')]))[col]].append(line)
outputs = {}
if set(rows) != set(m['cases']):
    raise SystemExit('Case list mismatch')
for key, spec in m['cases'].items():
    data = header + b''.join(rows[key])
    if not re.fullmatch(r'BT[0-9]+_[A-Z0-9_]+', key) or len(rows[key]) != spec['rows'] or hashlib.sha256(data).hexdigest() != spec['sha256']:
        raise SystemExit('Case verification failed: ' + key)
    outputs[key] = data
a.output.mkdir(parents=True, exist_ok=False)
for key, data in outputs.items():
    folder = a.output / key
    folder.mkdir()
    (folder / 'FULL_HISTORY.csv').write_bytes(data)
print(f"Verified and restored {len(outputs)} tables ({len(lines)} rows).")

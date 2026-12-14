# UCFT 360 mm GS 屈曲前处理模型生成脚本——下一轮完整指示词

## 0. 本轮任务性质

下面首先给出一份**已经成功使用过的完整脚本代码**。该脚本的原始功能是：基于既有 Buckle 主体输入和成功的 GS 模板，生成 GS 端部屈曲输入。

你必须把这份成功脚本视为：

- 已验证的建模逻辑来源；
- GS 屈曲分支与 Explicit 分支边界的依据；
- 对 Part、Instance、Set、Surface、Tie、Coupling、参考点和屈曲荷载映射关系的依据。

但本轮目标与该脚本不同：

> 本轮不是再生成一个 `.inp` 文件，而是生成一份可以在当前 Abaqus/CAE 前处理环境中运行的 Python 脚本。该脚本运行后，必须在当前打开的 CAE 数据库中建立一个可在 Model Tree 中查看、选择、编辑和人工操作的 360 mm GS 线性屈曲模型，并创建基于该 CAE 模型的 Job。

不得只输出输入文件生成器。

---

# 第一部分：已成功脚本的完整代码

文件名：

`make_T120_0707_GS_Buckle_like_success_v23_fix1.py`

```python
# -*- coding: mbcs -*-
"""
make_T120_0707_GS_Buckle_like_success_v23_fix1.py

Generate a T120-0707 GS-end Buckle input following the successful Buckle
case logic, not the Explicit TIEDNSET logic.

Mother input:
    Buckle-Test-T120-0707.inp

Preferred GS Buckle template:
    Buckle-Test-T120-360-0707-GS-Buckle-CAE-v23-fix1.inp

Fallback template, only for GS part/instance geometry if the preferred file is
not found:
    Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp

Main rule:
    - keep T120-0707 body geometry, PBL, c-c, c-s-shell, Part-25, Part-27;
    - remove DB / DB-Jiao end loading device;
    - insert GS_SHELL_PART_V23, GS_LOAD-1 and GS_FIX-1;
    - use RP_LOAD_GS / RP_FIX_GS;
    - keep Buckle step and map RP2 Cload to RP_LOAD_GS;
    - remove inactive _PickedSet3014 / ASSEMBLY__PICKEDSET3014 lines;
    - preserve GS-UHPC end ties and RP-GS midline couplings;
    - deliberately DO NOT add Explicit-style GS-steel TIEDNSET ties.

No job is submitted. No source file is overwritten. No subdirectory is created.
"""

from __future__ import print_function

import os
import re
import sys
import datetime
import traceback

ROOT_DIR = r'C:\03SCI\abaqus-UCFT test'
BASE_BUCKLE_FILENAME = 'Buckle-Test-T120-0707.inp'
PREFERRED_GS_TEMPLATE = 'Buckle-Test-T120-360-0707-GS-Buckle-CAE-v23-fix1.inp'
FALLBACK_GS_TEMPLATE = 'Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp'
NEW_PREFIX = 'Buckle-Test-T120-0707-GS-BUCKLE-v23fix1-style'

LOAD_RP_NAME = 'RP_LOAD_GS'
FIX_RP_NAME = 'RP_FIX_GS'

REMOVE_PARTS = set(['DB', 'DB-Jiao'])
REMOVE_INSTANCE_PARTS = set(['DB', 'DB-Jiao'])

INACTIVE_MARKERS = [
    '_PickedSet3014', 'ASSEMBLY__PICKEDSET3014',
    'assembly__pickedset3014', '_pickedset3014'
]
OLD_DEVICE_MARKERS = [
    '_PickedSet1910', '_PickedSet1912', '_PickedSurf1909', '_PickedSurf1911',
    '__PickedSurf1909', '__PickedSurf1911', 'Constraint-RP1', 'Constraint-RP2'
]
EXPLICIT_ONLY_MARKERS = [
    'STEEL_LOAD_END_ALL_NODES_TIED',
    'STEEL_FIX_END_ALL_NODES_TIED',
    'STEEL_LOAD_END_ALL_NODE_SURF_TIED',
    'STEEL_FIX_END_ALL_NODE_SURF_TIED',
    'GS_LOAD_COMPLETE_FACE_ELEMENTS_TIED',
    'GS_FIX_COMPLETE_FACE_ELEMENTS_TIED',
    'GS_LOAD_COMPLETE_FACE_SURF_TIED',
    'GS_FIX_COMPLETE_FACE_SURF_TIED',
    'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
    'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
    'TIEDSTATUS',
    'TIEADJUST'
]

COPY_SET_NAMES = set([
    'gs_fix_midline', 'gs_load_midline',
    'gs_fix_tie_band_negy_elset', 'gs_fix_tie_band_posy_elset',
    'gs_load_tie_band_negy_elset', 'gs_load_tie_band_posy_elset'
])

REQUIRED_TEXT = [
    '*Part, name=GS_SHELL_PART_V23',
    '*Instance, name=GS_LOAD-1, part=GS_SHELL_PART_V23',
    '*Instance, name=GS_FIX-1, part=GS_SHELL_PART_V23',
    '*Nset, nset=RP_LOAD_GS',
    '*Nset, nset=RP_FIX_GS',
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
    'COUP_RP_LOAD_TO_GS_MIDLINE',
    'COUP_RP_FIX_TO_GS_MIDLINE',
    '*Buckle',
    'RP_LOAD_GS, 3, 1.'
]

FORBIDDEN_TEXT = [
    '*Part, name=DB', '*Part, name=DB-Jiao',
    '*Instance, name=DB-', '*Instance, name=DB-Jiao',
    '_PickedSet3014', 'ASSEMBLY__PICKEDSET3014',
    'Constraint-RP1', 'Constraint-RP2',
    'RP1,', 'RP2,',
    '*Dynamic, Explicit', '*Imperfection'
] + EXPLICIT_ONLY_MARKERS


def is_py2():
    return sys.version_info[0] < 3


def now_stamp():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S')


def read_lines(path):
    with open(path, 'rb') as f:
        data = f.read()
    if not isinstance(data, str):
        data = data.decode('latin-1', errors='ignore')
    return data.splitlines(True)


def write_lines(path, lines):
    if os.path.exists(path):
        raise RuntimeError('Refusing to overwrite existing file: %s' % path)
    with open(path, 'wb') as f:
        if is_py2():
            f.writelines(lines)
        else:
            f.write(''.join(lines).encode('latin-1', errors='ignore'))


def write_text(path, text):
    if os.path.exists(path):
        raise RuntimeError('Refusing to overwrite existing file: %s' % path)
    with open(path, 'wb') as f:
        if is_py2():
            f.write(text)
        else:
            f.write(text.encode('utf-8'))


def lower_no_space(s):
    return s.strip().lower().replace(' ', '')


def is_keyword(line):
    s = line.lstrip()
    return s.startswith('*') and not s.startswith('**')


def starts_keyword(line, keyword):
    return lower_no_space(line).startswith(keyword.lower().replace(' ', ''))


def keyword_name(line):
    s = line.lstrip()
    if not s.startswith('*') or s.startswith('**'):
        return ''
    return s.split(',', 1)[0].strip().upper()


def parse_params(line):
    params = {}
    if ',' not in line:
        return params
    for token in line.split(',', 1)[1].split(','):
        token = token.strip()
        if '=' in token:
            k, v = token.split('=', 1)
            params[k.strip().lower()] = v.strip()
    return params


def param(line, key):
    return parse_params(line).get(key.lower(), '')


def split_blocks(lines):
    blocks = []
    cur = []
    for line in lines:
        if is_keyword(line) and cur:
            blocks.append(cur)
            cur = [line]
        else:
            cur.append(line)
    if cur:
        blocks.append(cur)
    return blocks


def block_text(block):
    return ''.join(block)


def count_keyword(lines, keyword):
    target = keyword.upper()
    count = 0
    for line in lines:
        if keyword_name(line) == target:
            count += 1
    return count


def find_end_keyword(lines, start, end_keyword):
    for i in range(start + 1, len(lines)):
        if starts_keyword(lines[i], end_keyword):
            return i
    raise RuntimeError('Cannot find %s after line %d' % (end_keyword, start + 1))


def first_keyword_index(lines, keyword):
    for i, line in enumerate(lines):
        if starts_keyword(line, keyword):
            return i
    return None


def all_inp_files():
    out = []
    if not os.path.isdir(ROOT_DIR):
        return out
    for root, dirs, files in os.walk(ROOT_DIR):
        for fn in files:
            if fn.lower().endswith('.inp'):
                p = os.path.join(root, fn)
                try:
                    mt = os.path.getmtime(p)
                    sz = os.path.getsize(p)
                except Exception:
                    mt, sz = 0.0, 0
                out.append((fn, p, mt, sz))
    return out


def find_inp(filename):
    cands = []
    for fn, p, mt, sz in all_inp_files():
        if fn.lower() == filename.lower():
            cands.append((p, mt, sz))
    cands.sort(key=lambda x: x[1], reverse=True)
    if cands:
        return cands[0][0], cands
    return None, []


def resolve_inputs():
    base, base_cands = find_inp(BASE_BUCKLE_FILENAME)
    if base is None:
        raise RuntimeError('Cannot find base input: %s under %s' % (BASE_BUCKLE_FILENAME, ROOT_DIR))

    gs, gs_cands = find_inp(PREFERRED_GS_TEMPLATE)
    template_name = PREFERRED_GS_TEMPLATE
    if gs is None:
        gs, gs_cands = find_inp(FALLBACK_GS_TEMPLATE)
        template_name = FALLBACK_GS_TEMPLATE
    if gs is None:
        raise RuntimeError('Cannot find GS template: %s or %s' % (PREFERRED_GS_TEMPLATE, FALLBACK_GS_TEMPLATE))

    debug = [
        'BASE_BUCKLE = %s [newest of %d]' % (base, len(base_cands)),
        'GS_TEMPLATE = %s [using %s, newest of %d]' % (gs, template_name, len(gs_cands))
    ]
    return base, gs, template_name, debug


def get_part_block(lines, part_name):
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Part'):
            name = param(lines[i], 'name')
            end = find_end_keyword(lines, i, '*End Part')
            if name.lower() == part_name.lower():
                return lines[i:end + 1]
            i = end + 1
        else:
            i += 1
    raise RuntimeError('Part not found: %s' % part_name)


def get_instance_block(lines, inst_name):
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Instance'):
            name = param(lines[i], 'name')
            end = find_end_keyword(lines, i, '*End Instance')
            if name.lower() == inst_name.lower():
                return lines[i:end + 1]
            i = end + 1
        else:
            i += 1
    raise RuntimeError('Instance not found: %s' % inst_name)


def extract_gs_set_blocks(lines):
    out = []
    found = set()
    for b in split_blocks(lines):
        if not b:
            continue
        key = keyword_name(b[0])
        name = ''
        if key == '*NSET':
            name = param(b[0], 'nset')
        elif key == '*ELSET':
            name = param(b[0], 'elset')
        if name.lower() in COPY_SET_NAMES:
            out.extend(b)
            found.add(name.lower())
    missing = sorted(COPY_SET_NAMES - found)
    return out, missing


def unique_paths():
    stamp = now_stamp()
    job = NEW_PREFIX + '_' + stamp
    inp = os.path.join(ROOT_DIR, job + '.inp')
    audit = os.path.join(ROOT_DIR, job + '_audit.txt')
    i = 2
    while os.path.exists(inp) or os.path.exists(audit):
        job = NEW_PREFIX + '_' + stamp + '_v%d' % i
        inp = os.path.join(ROOT_DIR, job + '.inp')
        audit = os.path.join(ROOT_DIR, job + '_audit.txt')
        i += 1
    return job, inp, audit


def gs_rp_blocks():
    return [
        '*Node\n',
        '      1,           0.,           0.,         -2.5\n',
        '*Node\n',
        '      2,           0.,           0.,       3002.5\n',
        '*Nset, nset=RP_FIX_GS\n',
        '   2,\n',
        '*Nset, nset=RP_LOAD_GS\n',
        '   1,\n',
    ]


def gs_buckle_transfer_blocks():
    return [
        '** ================================================================\n',
        '** Buckle-style GS transfer: GS-UHPC ties + RP-GS couplings only\n',
        '** No Explicit-style GS-steel TIEDNSET is used in this Buckle model.\n',
        '** ================================================================\n',
        '*Surface, type=ELEMENT, name=GS_LOAD_TIE_BAND_NEGY_SURF\n',
        'GS_LOAD_TIE_BAND_NEGY_ELSET, SPOS\n',
        '*Surface, type=ELEMENT, name=GS_LOAD_TIE_BAND_POSY_SURF\n',
        'GS_LOAD_TIE_BAND_POSY_ELSET, SPOS\n',
        '*Surface, type=ELEMENT, name=GS_FIX_TIE_BAND_NEGY_SURF\n',
        'GS_FIX_TIE_BAND_NEGY_ELSET, SNEG\n',
        '*Surface, type=ELEMENT, name=GS_FIX_TIE_BAND_POSY_SURF\n',
        'GS_FIX_TIE_BAND_POSY_ELSET, SNEG\n',
        '*Surface, type=NODE, name=GS_LOAD_MIDLINE_NODE_SURF\n',
        'GS_LOAD_MIDLINE, 1.\n',
        '*Surface, type=NODE, name=GS_FIX_MIDLINE_NODE_SURF\n',
        'GS_FIX_MIDLINE, 1.\n',
        '*Tie, name=TIE_LOAD_GS_NEGY_TO_UHPC_END, adjust=NO\n',
        'GS_LOAD_TIE_BAND_NEGY_SURF, CP-5-c-c-3\n',
        '*Tie, name=TIE_LOAD_GS_POSY_TO_UHPC_END, adjust=NO\n',
        'GS_LOAD_TIE_BAND_POSY_SURF, CP-5-c-c-3\n',
        '*Tie, name=TIE_FIX_GS_NEGY_TO_UHPC_END, adjust=NO\n',
        'GS_FIX_TIE_BAND_NEGY_SURF, CP-6-c-c-3\n',
        '*Tie, name=TIE_FIX_GS_POSY_TO_UHPC_END, adjust=NO\n',
        'GS_FIX_TIE_BAND_POSY_SURF, CP-6-c-c-3\n',
        '*Coupling, constraint name=COUP_RP_LOAD_TO_GS_MIDLINE, ref node=RP_LOAD_GS, surface=GS_LOAD_MIDLINE_NODE_SURF\n',
        '*Kinematic\n',
        '1, 3\n',
        '5, 6\n',
        '*Coupling, constraint name=COUP_RP_FIX_TO_GS_MIDLINE, ref node=RP_FIX_GS, surface=GS_FIX_MIDLINE_NODE_SURF\n',
        '*Kinematic\n',
        '1, 3\n',
        '5, 6\n',
        '** ================================================================\n',
    ]


def remove_parts_insert_gs_part(src, gs_part):
    out = []
    inserted = False
    i = 0
    while i < len(src):
        if starts_keyword(src[i], '*Part'):
            name = param(src[i], 'name')
            end = find_end_keyword(src, i, '*End Part')
            if not inserted:
                out.append('** ================================================================\n')
                out.append('** GS_SHELL_PART_V23 inserted from successful GS template\n')
                out.append('** ================================================================\n')
                out.extend(gs_part)
                inserted = True
            if name in REMOVE_PARTS:
                i = end + 1
                continue
            out.extend(src[i:end + 1])
            i = end + 1
        else:
            out.append(src[i])
            i += 1
    return out


def remove_old_node_block(block):
    if keyword_name(block[0]) != '*NODE':
        return False
    data = []
    for line in block[1:]:
        s = line.strip()
        if s and not s.startswith('**'):
            data.append(s)
    if len(data) != 1:
        return False
    raw = [x.strip() for x in data[0].split(',') if x.strip()]
    if len(raw) < 4:
        return False
    try:
        lab = int(float(raw[0]))
    except Exception:
        return False
    return lab in (1, 2)


def contains_any(text, markers):
    low = text.lower()
    for m in markers:
        if m.lower() in low:
            return True
    return False


def should_remove_set(block):
    key = keyword_name(block[0])
    if key not in ('*NSET', '*ELSET'):
        return False
    text = block_text(block)
    name = param(block[0], 'nset') if key == '*NSET' else param(block[0], 'elset')
    inst = param(block[0], 'instance')
    if name in ('RP1', 'RP2'):
        return True
    if inst.startswith('DB') or inst.startswith('DB-Jiao'):
        return True
    return contains_any(text, INACTIVE_MARKERS + OLD_DEVICE_MARKERS + EXPLICIT_ONLY_MARKERS)


def should_remove_surface(block):
    if keyword_name(block[0]) != '*SURFACE':
        return False
    name = param(block[0], 'name')
    text = block_text(block)
    if name in ('CP-5-c-c-3', 'CP-6-c-c-3'):
        return False
    if 'DB-' in text or 'DB-Jiao' in text:
        return True
    return contains_any(text, INACTIVE_MARKERS + OLD_DEVICE_MARKERS + EXPLICIT_ONLY_MARKERS)


def should_remove_coupling(block):
    if keyword_name(block[0]) != '*COUPLING':
        return False
    return contains_any(block_text(block), ['Constraint-RP1', 'Constraint-RP2'] + INACTIVE_MARKERS + OLD_DEVICE_MARKERS)


def should_remove_contact_pair(block):
    if keyword_name(block[0]) != '*CONTACT PAIR':
        return False
    text = block_text(block)
    return ('DB-' in text) or ('DB-Jiao' in text) or ('CP-43-' in text) or ('CP-44-' in text)


def map_rp(line):
    line = re.sub(r'^\s*RP2\s*,', 'RP_LOAD_GS,', line)
    line = re.sub(r'^\s*RP1\s*,', 'RP_FIX_GS,', line)
    return line


def transform_assembly(lines, gs_lines):
    a0 = first_keyword_index(lines, '*Assembly')
    if a0 is None:
        raise RuntimeError('No *Assembly found')
    a1 = find_end_keyword(lines, a0, '*End Assembly')
    before = lines[:a0 + 1]
    body = lines[a0 + 1:a1]
    after = lines[a1:]

    gs_load = get_instance_block(gs_lines, 'GS_LOAD-1')
    gs_fix = get_instance_block(gs_lines, 'GS_FIX-1')
    gs_sets, missing_sets = extract_gs_set_blocks(gs_lines)

    out = []
    log = []
    inserted_gs = False
    inserted_rp = False

    for block in split_blocks(body):
        key = keyword_name(block[0]) if block else ''

        if key == '*INSTANCE':
            part = param(block[0], 'part')
            if part in REMOVE_INSTANCE_PARTS:
                log.append('removed old instance: ' + block[0].strip())
                continue
            out.extend(block)
            continue

        if not inserted_gs:
            out.append('** ================================================================\n')
            out.append('** GS_LOAD-1 and GS_FIX-1 inserted\n')
            out.append('** ================================================================\n')
            out.extend(gs_load)
            out.append('**\n')
            out.extend(gs_fix)
            out.append('**\n')
            inserted_gs = True

        if key == '*NODE' and remove_old_node_block(block):
            if not inserted_rp:
                out.extend(gs_rp_blocks())
                inserted_rp = True
            log.append('removed old RP assembly node block')
            continue

        if should_remove_set(block):
            log.append('removed old/inactive set block: ' + block[0].strip())
            continue
        if should_remove_surface(block):
            log.append('removed old/inactive surface block: ' + block[0].strip())
            continue
        if should_remove_coupling(block):
            log.append('removed old RP coupling block: ' + block[0].strip())
            continue
        if contains_any(block_text(block), EXPLICIT_ONLY_MARKERS):
            log.append('removed explicit-only block: ' + block[0].strip())
            continue

        out.extend(block)

    if not inserted_gs:
        out.extend(gs_load)
        out.extend(gs_fix)
    if not inserted_rp:
        out.extend(gs_rp_blocks())

    out.append('** ================================================================\n')
    out.append('** GS midline/tie-band sets copied from template\n')
    out.append('** ================================================================\n')
    out.extend(gs_sets)
    out.extend(gs_buckle_transfer_blocks())

    if missing_sets:
        log.append('WARNING missing GS set blocks: ' + ', '.join(missing_sets))

    return before + out + after, log


def transform_tail(lines):
    out = []
    log = []
    for block in split_blocks(lines):
        key = keyword_name(block[0]) if block else ''
        text = block_text(block)
        if should_remove_contact_pair(block):
            log.append('removed old contact pair: ' + block[0].strip())
            continue
        if contains_any(text, INACTIVE_MARKERS):
            log.append('removed inactive residue block: ' + block[0].strip())
            continue
        if contains_any(text, OLD_DEVICE_MARKERS):
            log.append('removed old device residue block: ' + block[0].strip())
            continue
        if contains_any(text, EXPLICIT_ONLY_MARKERS):
            log.append('removed explicit-only tail block: ' + block[0].strip())
            continue
        if key in ('*BOUNDARY', '*CLOAD'):
            out.extend([map_rp(x) for x in block])
        else:
            out.extend([map_rp(x) for x in block])
    return out, log


def build_model(src, gs):
    gs_part = get_part_block(gs, 'GS_SHELL_PART_V23')
    lines = remove_parts_insert_gs_part(src, gs_part)
    lines, log1 = transform_assembly(lines, gs)
    a1 = first_keyword_index(lines, '*End Assembly')
    if a1 is None:
        raise RuntimeError('No *End Assembly after transform')
    head = lines[:a1 + 1]
    tail = lines[a1 + 1:]
    tail2, log2 = transform_tail(tail)
    return head + tail2, log1 + log2


def validate(lines):
    low = ''.join(lines).lower()
    errors = []
    warnings = []
    for item in REQUIRED_TEXT:
        if item.lower() not in low:
            errors.append('Missing required item: ' + item)
    for item in FORBIDDEN_TEXT:
        if item.lower() in low:
            errors.append('Forbidden item remains: ' + item)
    if count_keyword(lines, '*Buckle') != 1:
        errors.append('*Buckle count = %d; expected 1' % count_keyword(lines, '*Buckle'))
    if count_keyword(lines, '*Dynamic') != 0:
        errors.append('*Dynamic count = %d; expected 0' % count_keyword(lines, '*Dynamic'))
    if count_keyword(lines, '*Imperfection') != 0:
        errors.append('*Imperfection count = %d; expected 0' % count_keyword(lines, '*Imperfection'))
    if count_keyword(lines, '*Cload') != 1:
        errors.append('*Cload count = %d; expected 1' % count_keyword(lines, '*Cload'))
    if count_keyword(lines, '*Tie') != 40:
        warnings.append('*Tie count = %d; expected 40 = 36 original + 4 GS-UHPC' % count_keyword(lines, '*Tie'))
    if count_keyword(lines, '*Contact Pair') != 16:
        warnings.append('*Contact Pair count = %d; expected 16' % count_keyword(lines, '*Contact Pair'))
    return errors, warnings


def make_audit(job, source, template, template_used, out_path, log, errors, warnings, lines):
    out = []
    out.append('T120-0707 GS Buckle generation audit: successful v23-fix1 style\n')
    out.append('=' * 100 + '\n')
    out.append('Time: %s\n' % datetime.datetime.now())
    out.append('Job: %s\n' % job)
    out.append('Source input: %s\n' % source)
    out.append('GS template: %s\n' % template)
    out.append('Template used: %s\n' % template_used)
    out.append('Generated input: %s\n\n' % out_path)
    out.append('Modeling rule\n')
    out.append('-' * 100 + '\n')
    out.append('Follow the successful Buckle case: remove inactive BC/_PickedSet3014 residues.\n')
    out.append('Do not add Explicit-style GS-steel TIEDNSET ties.\n')
    out.append('Keep T120-0707 body geometry and replace DB/DB-Jiao with GS end units.\n\n')
    out.append('Removed/transformed blocks\n')
    out.append('-' * 100 + '\n')
    if log:
        for item in log:
            out.append(str(item) + '\n')
    else:
        out.append('NONE\n')
    out.append('\nKeyword counts\n')
    out.append('-' * 100 + '\n')
    for kw in ['*Part', '*Instance', '*Tie', '*Contact Pair', '*Buckle', '*Dynamic', '*Imperfection', '*Cload', '*Boundary', '*Coupling', '*Embedded Element']:
        out.append('%s = %d\n' % (kw, count_keyword(lines, kw)))
    out.append('\nErrors\n')
    out.append('-' * 100 + '\n')
    out.extend(['ERROR: %s\n' % e for e in errors] if errors else ['NONE\n'])
    out.append('\nWarnings\n')
    out.append('-' * 100 + '\n')
    out.extend(['WARNING: %s\n' % w for w in warnings] if warnings else ['NONE\n'])
    out.append('\nDecision\n')
    out.append('-' * 100 + '\n')
    out.append('AUDIT_PASS = %s\n' % ('TRUE' if not errors else 'FALSE'))
    return ''.join(out)


def main():
    source_path, gs_path, template_used, debug = resolve_inputs()
    print('=' * 100)
    print('Resolved input files:')
    for d in debug:
        print('  ' + d)

    src = read_lines(source_path)
    gs = read_lines(gs_path)

    job, out_path, audit_path = unique_paths()
    print('Building successful-case-style GS Buckle model...')
    new_lines, log = build_model(src, gs)
    errors, warnings = validate(new_lines)

    audit = make_audit(job, source_path, gs_path, template_used, out_path, log, errors, warnings, new_lines)
    write_text(audit_path, audit)

    if errors:
        print('AUDIT FAILED. Input was not written.')
        print('Audit:')
        print(audit_path)
        return

    write_lines(out_path, new_lines)
    print('=' * 100)
    print('Model generated successfully.')
    print('Input:')
    print(out_path)
    print('Audit:')
    print(audit_path)
    print('No job was submitted. No source file was modified. No subdirectory was created.')
    print('=' * 100)


try:
    main()
except Exception as err:
    print('')
    print('=' * 100)
    print('SCRIPT STOPPED: %s' % err)
    print(traceback.format_exc())
    print('No source input file was modified.')
    print('=' * 100)

```

---

# 第二部分：根据上述成功代码生成新的 CAE 前处理模型脚本

## 1. 最终交付目标

你需要输出一份**完整、可直接运行、不得省略任何函数**的 Abaqus/CAE R2019x Python 脚本，建议文件名：

`BUILD_UCFT_T360_GS_BUCKLE_CAE_FROM_SUCCESS_v1.py`

用户将在当前打开的 Abaqus/CAE 中执行：

`File → Run Script`

当前 CAE：

`C:\03SCI\abaqus-UCFT test\GS_boundary.cae`

脚本运行完成后，当前 CAE 中必须新增：

- 模型：`UCFT_T360_GS_BUCKLE`
- 作业：`Job_UCFT_T360_GS_BUCKLE`

作业必须是：

```python
mdb.Job(
    name='Job_UCFT_T360_GS_BUCKLE',
    model='UCFT_T360_GS_BUCKLE',
    ...
)
```

不得使用 `JobFromInputFile` 作为最终 Job。

不得自动提交作业。

不得自动保存或另存 CAE。

---

## 2. “可人工操作的模型”的明确含义

最终对象必须出现在当前 CAE 的 Model Tree 中，并能够人工进入以下模块检查：

- Part；
- Property；
- Assembly；
- Step；
- Interaction；
- Load；
- Mesh；
- Job。

必须能够在 CAE 中看到并选择：

- 5个主体/构造 Part；
- GS Part；
- 全部装配 Instance；
- Material；
- Section；
- Set；
- Surface；
- Reference Point；
- Tie；
- Embedded；
- Coupling；
- Contact interaction；
- Boundary condition；
- Cload；
- Buckle Step；
- Field/History Output；
- Job。

允许最终 Part 为 orphan-mesh Part，因为从成功输入导入时参数化草图和特征树通常无法恢复；但它仍必须是可在 CAE 前处理中查看和人工修改的模型。

不得把“生成了 `.inp`”当作任务完成。

---

## 3. 推荐且优先的可靠建模路径

本轮目标是复现**已经成功的360 mm GS Buckle模型**，不是重新把120 mm几何变成360 mm。

优先精确使用成功源文件：

`C:\03SCI\abaqus-UCFT test\temp\GS_boundary_v23_geometry_20260710_141232\Buckle-Test-T120-360-0707-GS-Buckle-CAE-v23-fix1.inp`

如果该精确路径不存在，可检查：

`C:\03SCI\abaqus-UCFT test\Buckle-Test-T120-360-0707-GS-Buckle-CAE-v23-fix1.inp`

如果存在多个同名且内容不同的文件：

- 不得选择“最新”；
- 不得选择“路径最短”；
- 不得按字母顺序选第一个；
- 必须停止并列出全部路径和 SHA-256。

可靠实现路径应为：

1. 对成功360 mm Buckle源输入做只读预检；
2. 确认其确实是线性屈曲输入；
3. 使用：

```python
mdb.ModelFromInputFile(
    name='UCFT_T360_GS_BUCKLE',
    inputFileName=verified_source_path
)
```

把它导入当前 CAE，成为前处理模型；

4. 对导入后的 CAE 对象进行对象级审计；
5. 创建基于模型的 `mdb.Job`；
6. 不写出新的正式 `.inp`；
7. 不提交；
8. 不保存 CAE。

`ModelFromInputFile` 只是把成功模型导入 CAE 的运输方式；最终成果必须是 `mdb.models['UCFT_T360_GS_BUCKLE']`，而不是输入文件本身。

---

## 4. 成功代码中必须继承的物理和建模边界

### 4.1 分析类型

目标是：

- Abaqus/Standard；
- 线性特征值屈曲；
- `Step-1`；
- `procedureType=BUCKLE`；
- 请求10阶模态。

不得生成：

- Dynamic Explicit；
- Static General；
- Static Riks；
- 初始缺陷分析；
- 极限承载力非线性分析。

### 4.2 360 mm模型本体

应以成功的360 mm `v23-fix1` 输入为唯一几何和网格事实来源。

不得：

- 从120 mm模型全局缩放；
- 根据文件名猜测加劲肋位置；
- 重新推算PBL数量；
- 自行改变Part-25或Part-27；
- 自行重建钢壳、UHPC、PBL或销轴网格；
- 将T120脚本中的主体变换逻辑机械应用到360 mm模型。

成功参考脚本用于理解端部GS屈曲逻辑；成功360 mm输入用于导入实际360 mm模型。

### 4.3 GS屈曲分支连接逻辑

必须保留成功Buckle分支的：

- `GS_SHELL_PART_V23`
- `GS_LOAD-1`
- `GS_FIX-1`
- `RP_LOAD_GS`
- `RP_FIX_GS`

GS—UHPC端部4条Tie：

- `TIE_LOAD_GS_NEGY_TO_UHPC_END`
- `TIE_LOAD_GS_POSY_TO_UHPC_END`
- `TIE_FIX_GS_NEGY_TO_UHPC_END`
- `TIE_FIX_GS_POSY_TO_UHPC_END`

RP—GS中线2条Coupling：

- `COUP_RP_LOAD_TO_GS_MIDLINE`
- `COUP_RP_FIX_TO_GS_MIDLINE`

不得加入Explicit分支的：

- `TIE_LOAD_GS_TO_STEEL_END_TIEDNSET`
- `TIE_FIX_GS_TO_STEEL_END_TIEDNSET`
- `STEEL_LOAD_END_ALL_NODES_TIED`
- `STEEL_FIX_END_ALL_NODES_TIED`
- `TIEDSTATUS`
- `TIEADJUST`

### 4.4 接触

成功360 mm Buckle基线历史上为：

- 12个Contact Pair；
- CP编号：45～56；
- 不含CP-1～CP-4。

脚本不能先假定16个Contact Pair，再拿此条件否决源文件。

必须从成功源输入读取和验证实际接触关系，然后导入 CAE。

导入后至少核查：

- Interaction数量；
- 每个Interaction的主区域；
- 从区域；
- Interaction Property；
- CP编号；
- suppressed状态。

### 4.5 屈曲荷载与边界

必须保留成功基线中的：

- `RP_LOAD_GS`；
- `RP_FIX_GS`；
- DOF3单位参考荷载；
- `RP_LOAD_GS, 3, 1.` 或数值等价形式；
- 固定端约束；
- 加载端其他必要自由度约束。

不得复制非线性分析的：

- `U3=15 mm`；
- Explicit amplitude；
- Riks最大位移终止条件。

### 4.6 模态输出

后续Explicit/Riks将使用第一阶模态作为初始缺陷来源，因此必须确保：

- 10阶模态可求解；
- `*Node File` 中包含 `U`，或成功源中的等价模态文件输出被完整保留；
- Buckle模型本身没有 `*Imperfection`。

如果 `ModelFromInputFile` 未把文件输出显示为普通CAE Output Request，允许它作为导入模型的关键字定义保留；不得因CAE对象界面不显示就擅自删除。

---

## 5. 对当前CAE的操作边界

### 5.1 允许

- 读取当前 `mdb`；
- 精确检查当前CAE路径；
- 使用 `ModelFromInputFile` 创建一个最终目标模型；
- 创建一个基于模型的Job；
- 读取模型对象；
- 生成新的TXT审计报告。

### 5.2 禁止

- `openMdb`；
- `save`；
- `saveAs`；
- 自动提交；
- 自动Data Check；
- 删除任何已有模型；
- 删除任何已有Job；
- 修改现有120 mm模型；
- 修改源 `.inp`；
- 覆盖源文件；
- 创建多个中间CAE模型；
- 创建Explicit或Riks模型；
- 把最终Job设为 `JobFromInputFile`。

如果以下名称已经存在：

- `UCFT_T360_GS_BUCKLE`
- `Job_UCFT_T360_GS_BUCKLE`

必须停止并报告，不得自动删除或覆盖。

---

## 6. 导入前预检

在创建模型之前，必须先只读解析成功源输入，并至少确认：

- 只有一个正式 `*Step`；
- 有且只有一个 `*Buckle`；
- 请求模态数为10；
- 没有 `*Dynamic, Explicit`；
- 没有 `*Static, Riks`；
- 没有 `*Imperfection`；
- 没有质量缩放；
- 没有 `TIEDSTATUS`；
- 没有 `TIEADJUST`；
- 没有 `*Conflicts`；
- 有 `GS_SHELL_PART_V23`；
- 有 `GS_LOAD-1`；
- 有 `GS_FIX-1`；
- 有 `RP_LOAD_GS`；
- 有 `RP_FIX_GS`；
- 有4条GS—UHPC Tie；
- 有2条RP—GS Coupling；
- 有12个Contact Pair；
- CP IDs为45～56；
- 有DOF3单位参考荷载；
- 有模态位移文件输出。

任何一项失败：

- 不创建模型；
- 不创建Job；
- 输出明确错误；
- 不产生部分目标对象。

---

## 7. 导入后的CAE对象审计

导入后必须检查并记录：

### 7.1 模型基本数量

- Parts；
- Materials；
- Sections；
- Instances；
- Assembly Sets；
- Assembly Surfaces；
- Steps；
- Interaction Properties；
- Interactions；
- Constraints；
- Boundary Conditions；
- Loads；
- Field Output Requests；
- History Output Requests。

不得只打印数量，还要打印名称清单。

### 7.2 Part与网格

对每个Part记录：

- 节点数；
- 单元数；
- 单元类型；
- Set；
- Surface；
- Section Assignment。

重点确认：

- `C-C`
- `C-S-SHELL`
- `GS_SHELL_PART_V23`
- `PART-25`
- `PART-27`

实际大小写以导入后对象为准。

### 7.3 装配

至少确认：

- `GS_LOAD-1`
- `GS_FIX-1`
- `RP_LOAD_GS`
- `RP_FIX_GS`

并列出全部Instance、Set和Surface。

### 7.4 Step

确认：

- 仅有 `Initial` 和一个Buckle分析步；
- 分析步类型为 `BUCKLE`；
- 请求10阶模态；
- 不存在Explicit或Riks Step。

### 7.5 Constraint

确认4条GS—UHPC Tie和2条RP—GS Coupling。

同时列出全部Constraint。

不得硬编码Constraint总数作为唯一通过标准。

### 7.6 Interaction

确认：

- 实际为12个接触相互作用，或由导入对象明确对应成功输入的12个Contact Pair；
- CP IDs为45～56；
- 不存在CP-1～CP-4。

### 7.7 BC和Load

确认：

- `RP_LOAD_GS`
- `RP_FIX_GS`
- DOF3单位Cload；
- 没有15 mm位移加载。

### 7.8 Job

创建：

- `Job_UCFT_T360_GS_BUCKLE`
- `model='UCFT_T360_GS_BUCKLE'`
- Standard分析；
- `numCpus=1`
- memory可设90%
- scratch：
  `C:\03SCI\abaqus-UCFT test\new temp`

不提交。

---

## 8. 事务安全

脚本流程必须是：

1. 检查源路径；
2. 计算源SHA-256；
3. 完成全部输入预检；
4. 检查目标模型和目标Job名称均不存在；
5. 创建最终目标模型；
6. 完成CAE对象审计；
7. 只有CAE对象审计通过才创建Job；
8. 写审计TXT；
9. 不保存、不提交。

若导入后CAE对象审计失败：

- 不得自动删除用户原有对象；
- 因目标模型是本轮新建对象，可以在明确的异常回滚逻辑中仅删除本轮新建的目标模型；
- 但不得删除任何运行前已存在的模型或Job；
- 审计报告必须说明是否执行了回滚。

---

## 9. 审计输出

仅允许新建：

`C:\03SCI\abaqus-UCFT test\new temp\UCFT_T360_GS_BUCKLE_CAE_BUILD_AUDIT_v1_<timestamp>.txt`

审计至少包括：

- 当前CAE路径；
- 源输入绝对路径；
- 源SHA-256；
- 预检结果；
- 新模型名称；
- 新Job名称；
- 各Repository数量；
- Part名称及网格；
- Instance；
- Set；
- Surface；
- Step；
- Interaction；
- Constraint；
- BC；
- Load；
- Output；
- Job参数；
- 是否保存CAE：False；
- 是否提交：False；
- 是否生成Explicit：False；
- 是否生成Riks：False；
- 最终结论：PASS/FAIL。

---

## 10. 代码质量要求

目标：

- Abaqus/CAE R2019x；
- Python 2.7兼容；
- 第一行：`# -*- coding: mbcs -*-`；
- 禁止f-string；
- 禁止pathlib；
- 禁止dataclass；
- 禁止类型注解；
- 禁止Python 3专用语法。

必须给出一份完整脚本，不能只给修改片段。

在输出代码前，先完成内部检查：

- 字符串闭合；
- 括号闭合；
- 缩进正确；
- 未使用禁止API；
- 所有函数均已定义；
- 不存在未定义变量；
- 不存在 `EOL while scanning string literal`；
- 不存在 `unexpected EOF while parsing`。

---

## 11. 本轮回复格式

本轮直接输出：

1. 对任务和成功脚本逻辑的简短复述；
2. 一份完整的 `BUILD_UCFT_T360_GS_BUCKLE_CAE_FROM_SUCCESS_v1.py`；
3. 精确运行步骤；
4. 预期在CAE中出现的模型和Job；
5. 不输出第二份备选脚本；
6. 不生成Explicit或Riks代码；
7. 不把答案停留在 `.inp` 生成层面。

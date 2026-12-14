# -*- coding: mbcs -*-
"""
make_T120_0707_GS_Buckle_and_EXP_from_initial.py

Purpose
-------
Generate the GS-end-bearing Buckle and Explicit elastoplastic models directly
from the original T120-0707 initial files:

    Buckle-Test-T120-0707.inp
    Buckle-Test-T120-0707-EXP.inp

Reference / template:
    Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp

Core idea
---------
This script is NOT a PBL modification script. It keeps the T120-0707 body
geometry as the mother model, including:
    - c-s-shell
    - c-c
    - PBL topology
    - Part-25 / Part-27
    - embedded constraint
    - original specimen mesh

It changes the end-loading system according to the previously verified GS
workflow:
    - remove DB / DB-Jiao end loading device;
    - insert GS_SHELL_PART_V23, GS_LOAD-1, GS_FIX-1 from verified v3 template;
    - rebuild RP_LOAD_GS / RP_FIX_GS;
    - rebuild GS-to-UHPC end ties;
    - rebuild GS-to-steel-shell end ties using TYPE=NODE TO SURFACE + TIED NSET;
    - remove inactive _PickedSet3014 / ASSEMBLY__PICKEDSET3014 BC lines.

Generated models
----------------
1. Buckle model:
       Buckle-Test-T120-0707-GS-BUCKLE-END-BEARING-TIEDNSET-v2_<time>.inp

   Maintains:
       *Buckle
       RP_LOAD_GS, 3, 1.

2. Explicit elastoplastic model:
       Buckle-Test-T120-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v2_<time>.inp

   Maintains/sets:
       *Dynamic, Explicit
       5 s step
       *Fixed Mass Scaling, factor=5000
       clean hard friction mu = 0.4
       RP_LOAD_GS U3 = 15 mm
       *IMPERFECTION, FILE=<new GS Buckle job>, STEP=1
       1, 4.125000

No source file is modified.
No subdirectory is created.
No Abaqus job is submitted by default.
"""

from __future__ import print_function

import os
import re
import sys
import datetime
import traceback

try:
    import __builtin__ as _bi
except ImportError:
    import builtins as _bi


# ============================================================
# 0. User settings
# ============================================================

ROOT_DIR = os.environ.get(
    'UCFT_GS_ROOT',
    r'C:\03SCI\abaqus-UCFT test'
)

BASE_BUCKLE_FILENAME = 'Buckle-Test-T120-0707.inp'
BASE_EXP_FILENAME = 'Buckle-Test-T120-0707-EXP.inp'
GS_TEMPLATE_FILENAME = (
    'Buckle-Test-T120-360-0707-'
    'GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp'
)

BUCKLE_PREFIX = 'Buckle-Test-T120-0707-GS-BUCKLE-END-BEARING-TIEDNSET-v2'
EXP_PREFIX = 'Buckle-Test-T120-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v2'

# Generation only by default.
# Use submit scripts after checking generated audit files.
AUTO_SUBMIT = False

C_SHELL_PART = 'c-s-shell'
C_SHELL_INSTANCE = 'c-s-shell-1'

LOAD_END_Z = 0.0
FIX_END_Z = 3000.0
END_NODE_Z_TOL = 1.0e-6

LOAD_RP_NODE_LABEL = 1
FIX_RP_NODE_LABEL = 2
LOAD_RP_NAME = 'RP_LOAD_GS'
FIX_RP_NAME = 'RP_FIX_GS'

DISPLACEMENT_U3 = 15.000000
IMPERFECTION_SCALE = 4.125000

DYNAMIC_TIME = 5.000000
MASS_SCALING_FACTOR = 5000.000000
FRICTION_MU = 0.400000

TIE_STATUS_OUTPUT_INTERVAL = 20

REMOVE_PARTS = set(['DB', 'DB-Jiao'])
REMOVE_INSTANCE_PARTS = set(['DB', 'DB-Jiao'])

INACTIVE_OR_OLD_MARKERS = [
    '_PickedSet3014',
    'ASSEMBLY__PICKEDSET3014',
    'assembly__pickedset3014',
    '_pickedset3014',
    '_PickedSet1910',
    '_PickedSet1912',
    '_PickedSurf1909',
    '_PickedSurf1911',
    '__PickedSurf1909',
    '__PickedSurf1911',
    'Constraint-RP1',
    'Constraint-RP2',
]

# In the old T120-0707 EXP model, this picked set is the loading RP set.
OLD_EXP_LOAD_SET_MARKERS = [
    '_PickedSet2094',
    'ASSEMBLY__PICKEDSET2094',
    'assembly__pickedset2094',
]

COPY_GS_ASSEMBLY_SET_NAMES = [
    'GS_FIX_MIDLINE',
    'GS_FIX_TIE_BAND_NEGY_ELSET',
    'GS_FIX_TIE_BAND_POSY_ELSET',
    'GS_LOAD_MIDLINE',
    'GS_LOAD_TIE_BAND_NEGY_ELSET',
    'GS_LOAD_TIE_BAND_POSY_ELSET',
    'GS_LOAD_COMPLETE_FACE_ELEMENTS_TIED',
    'GS_FIX_COMPLETE_FACE_ELEMENTS_TIED',
]


# ============================================================
# 1. Basic helpers
# ============================================================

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


def write_lines_no_overwrite(path, lines):
    if os.path.exists(path):
        raise RuntimeError('Refusing to overwrite existing file:\n%s' % path)
    with open(path, 'wb') as f:
        if is_py2():
            f.writelines(lines)
        else:
            f.write(''.join(lines).encode('latin-1', errors='ignore'))


def write_text_no_overwrite(path, text):
    if os.path.exists(path):
        raise RuntimeError('Refusing to overwrite existing file:\n%s' % path)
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
    flags = []
    if ',' not in line:
        return params, flags
    tail = line.split(',', 1)[1]
    for token in tail.split(','):
        token = token.strip()
        if not token:
            continue
        if '=' in token:
            a, b = token.split('=', 1)
            params[a.strip().lower()] = b.strip()
        else:
            flags.append(token.strip().lower())
    return params, flags


def param_value(line, key):
    params, flags = parse_params(line)
    return params.get(key.lower(), '')


def block_text(block):
    return ''.join(block)


def normalized_text(lines):
    return ''.join(lines).lower()


def count_keyword(lines, keyword):
    target = keyword.upper()
    n = 0
    for line in lines:
        if keyword_name(line) == target:
            n += 1
    return n


def count_text(lines, text):
    target = text.lower()
    n = 0
    for line in lines:
        if target in line.lower():
            n += 1
    return n


def format_int_list(labels, per_line=16):
    lines = []
    cur = []
    for value in labels:
        cur.append('%8d' % int(value))
        if len(cur) >= per_line:
            lines.append(','.join(cur) + '\n')
            cur = []
    if cur:
        lines.append(','.join(cur) + '\n')
    return lines


def unique_output_path(prefix, ext):
    stamp = now_stamp()
    base = prefix + '_' + stamp
    path = os.path.join(ROOT_DIR, base + ext)
    counter = 2
    while os.path.exists(path):
        base = prefix + '_' + stamp + '_v%d' % counter
        path = os.path.join(ROOT_DIR, base + ext)
        counter += 1
    return base, path


def all_inp_files():
    out = []
    if not os.path.isdir(ROOT_DIR):
        return out
    for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
        for filename in filenames:
            if filename.lower().endswith('.inp'):
                path = os.path.join(dirpath, filename)
                try:
                    mtime = os.path.getmtime(path)
                    size = os.path.getsize(path)
                except Exception:
                    mtime = 0.0
                    size = 0
                out.append((filename, path, mtime, size))
    out.sort(key=lambda item: (item[0].lower(), -item[2]))
    return out


def find_inp_by_filename(filename):
    target = filename.lower()
    candidates = []
    for fn, path, mtime, size in all_inp_files():
        if fn.lower() == target:
            candidates.append((path, mtime, size))
    if not candidates:
        return None, []
    candidates.sort(key=lambda item: item[1], reverse=True)
    return candidates[0][0], candidates


def resolve_inputs():
    if not os.path.isdir(ROOT_DIR):
        raise RuntimeError('ROOT_DIR does not exist:\n%s' % ROOT_DIR)

    required = [
        ('BASE_BUCKLE', BASE_BUCKLE_FILENAME),
        ('BASE_EXP', BASE_EXP_FILENAME),
        ('GS_TEMPLATE', GS_TEMPLATE_FILENAME),
    ]

    paths = {}
    debug = []
    missing = []

    for label, filename in required:
        path, candidates = find_inp_by_filename(filename)
        if path is None:
            missing.append(filename)
        else:
            paths[label] = path
            debug.append('%s = %s [newest of %d]' % (label, path, len(candidates)))

    if missing:
        msg = []
        msg.append('Required input file(s) not found:')
        for item in missing:
            msg.append('  ' + item)
        msg.append('')
        msg.append('Search root:')
        msg.append('  ' + ROOT_DIR)
        msg.append('')
        msg.append('Existing .inp files:')
        for fn, path, mtime, size in all_inp_files()[:300]:
            msg.append('  %s | %.3f MB | %s' % (
                path,
                size / 1024.0 / 1024.0,
                datetime.datetime.fromtimestamp(mtime)
            ))
        raise RuntimeError('\n'.join(msg))

    return paths, debug


# ============================================================
# 2. Keyword block helpers
# ============================================================

def split_keyword_blocks(lines):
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


def first_keyword_index(lines, keyword):
    for i, line in enumerate(lines):
        if starts_keyword(line, keyword):
            return i
    return None


def find_keyword_end(lines, start, end_keyword):
    i = start + 1
    while i < len(lines):
        if starts_keyword(lines[i], end_keyword):
            return i
        i += 1
    raise RuntimeError('Cannot find %s after line %d.' % (end_keyword, start + 1))


def get_part_block(lines, part_name):
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Part'):
            name = param_value(lines[i], 'name')
            start = i
            end = find_keyword_end(lines, i, '*End Part')
            if name.lower() == part_name.lower():
                return lines[start:end + 1]
            i = end + 1
        else:
            i += 1
    raise RuntimeError('Part not found: %s' % part_name)


def get_instance_block(lines, instance_name):
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Instance'):
            name = param_value(lines[i], 'name')
            start = i
            end = find_keyword_end(lines, i, '*End Instance')
            if name.lower() == instance_name.lower():
                return lines[start:end + 1]
            i = end + 1
        else:
            i += 1
    raise RuntimeError('Instance not found: %s' % instance_name)


def extract_named_blocks(lines, wanted_names):
    wanted = set([x.lower() for x in wanted_names])
    blocks = []

    for block in split_keyword_blocks(lines):
        if not block:
            continue

        key = keyword_name(block[0])
        if key == '*NSET':
            name = param_value(block[0], 'nset')
        elif key == '*ELSET':
            name = param_value(block[0], 'elset')
        elif key == '*SURFACE':
            name = param_value(block[0], 'name')
        else:
            continue

        if name.lower() in wanted:
            blocks.append(block)

    found = set()
    for block in blocks:
        key = keyword_name(block[0])
        if key == '*NSET':
            found.add(param_value(block[0], 'nset').lower())
        elif key == '*ELSET':
            found.add(param_value(block[0], 'elset').lower())
        elif key == '*SURFACE':
            found.add(param_value(block[0], 'name').lower())

    missing = wanted - found
    if missing:
        raise RuntimeError('Missing GS template named blocks: %s' % ', '.join(sorted(missing)))

    return blocks


def extract_contact_pair_blocks(lines):
    blocks = []
    for block in split_keyword_blocks(lines):
        if keyword_name(block[0]) == '*CONTACT PAIR':
            blocks.append(block)
    return blocks


# ============================================================
# 3. Geometry parsing
# ============================================================

def parse_part_nodes(lines, part_name):
    nodes = {}
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Part') and param_value(lines[i], 'name').lower() == part_name.lower():
            end = find_keyword_end(lines, i, '*End Part')
            j = i + 1
            while j < end:
                if starts_keyword(lines[j], '*Node'):
                    j += 1
                    while j < end and not is_keyword(lines[j]):
                        s = lines[j].strip()
                        if s and not s.startswith('**'):
                            raw = [x.strip() for x in s.split(',') if x.strip()]
                            if len(raw) >= 4:
                                try:
                                    nodes[int(float(raw[0]))] = (
                                        float(raw[1]), float(raw[2]), float(raw[3])
                                    )
                                except Exception:
                                    pass
                        j += 1
                else:
                    j += 1
            return nodes
        i += 1
    raise RuntimeError('Part nodes not found: %s' % part_name)


def parse_instance_translation(lines, instance_name):
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Instance') and param_value(lines[i], 'name').lower() == instance_name.lower():
            j = i + 1
            while j < len(lines) and not starts_keyword(lines[j], '*End Instance'):
                s = lines[j].strip()
                if s and not s.startswith('**') and not is_keyword(lines[j]):
                    raw = [x.strip() for x in s.split(',') if x.strip()]
                    if len(raw) >= 3:
                        return (float(raw[0]), float(raw[1]), float(raw[2]))
                j += 1
            return (0.0, 0.0, 0.0)
        i += 1
    raise RuntimeError('Instance translation not found: %s' % instance_name)


def collect_c_shell_end_nodes(lines):
    nodes = parse_part_nodes(lines, C_SHELL_PART)
    tr = parse_instance_translation(lines, C_SHELL_INSTANCE)

    load = []
    fix = []

    for label, xyz in nodes.items():
        gz = xyz[2] + tr[2]
        if abs(gz - LOAD_END_Z) <= END_NODE_Z_TOL:
            load.append(label)
        if abs(gz - FIX_END_Z) <= END_NODE_Z_TOL:
            fix.append(label)

    load.sort()
    fix.sort()

    if not load:
        raise RuntimeError('No load-end steel-shell nodes found at z=%s.' % LOAD_END_Z)
    if not fix:
        raise RuntimeError('No fix-end steel-shell nodes found at z=%s.' % FIX_END_Z)

    return load, fix


# ============================================================
# 4. Shared GS conversion blocks
# ============================================================

def remove_parts_and_insert_gs_part(base_lines, gs_part_block):
    out = []
    inserted = False
    i = 0

    while i < len(base_lines):
        if starts_keyword(base_lines[i], '*Part'):
            name = param_value(base_lines[i], 'name')
            start = i
            end = find_keyword_end(base_lines, i, '*End Part')

            if not inserted:
                out.append('** ================================================================\n')
                out.append('** GS shell end-bearing part inserted from verified v3 template\n')
                out.append('** ================================================================\n')
                out.extend(gs_part_block)
                inserted = True

            if name in REMOVE_PARTS:
                i = end + 1
                continue

            out.extend(base_lines[start:end + 1])
            i = end + 1
        else:
            out.append(base_lines[i])
            i += 1

    if not inserted:
        raise RuntimeError('No *Part block was found while inserting GS part.')

    return out


def gs_reference_node_blocks():
    return [
        '*Node\n',
        '%7d,           0.,           0.,         -2.5\n' % LOAD_RP_NODE_LABEL,
        '*Node\n',
        '%7d,           0.,           0.,       3002.5\n' % FIX_RP_NODE_LABEL,
        '*Nset, nset=%s\n' % FIX_RP_NAME,
        '%4d,\n' % FIX_RP_NODE_LABEL,
        '*Nset, nset=%s\n' % LOAD_RP_NAME,
        '%4d,\n' % LOAD_RP_NODE_LABEL,
    ]


def steel_end_nset_blocks(load_labels, fix_labels):
    out = []
    out.append('** ================================================================\n')
    out.append('** Steel-shell end TIED NSETs generated from current T120-0707 c-s-shell mesh\n')
    out.append('** ================================================================\n')
    out.append('*Nset, nset=STEEL_LOAD_END_ALL_NODES_TIED, instance=%s\n' % C_SHELL_INSTANCE)
    out.extend(format_int_list(load_labels))
    out.append('*Nset, nset=STEEL_FIX_END_ALL_NODES_TIED, instance=%s\n' % C_SHELL_INSTANCE)
    out.extend(format_int_list(fix_labels))
    return out


def gs_tie_surface_coupling_blocks():
    return [
        '** ================================================================\n',
        '** GS-UHPC end-bearing tie surfaces\n',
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
        '** ================================================================\n',
        '** RP-to-GS-midline kinematic couplings\n',
        '** ================================================================\n',
        '*Coupling, constraint name=COUP_RP_LOAD_TO_GS_MIDLINE, ref node=RP_LOAD_GS, surface=GS_LOAD_MIDLINE_NODE_SURF\n',
        '*Kinematic\n',
        '1, 3\n',
        '5, 6\n',
        '*Coupling, constraint name=COUP_RP_FIX_TO_GS_MIDLINE, ref node=RP_FIX_GS, surface=GS_FIX_MIDLINE_NODE_SURF\n',
        '*Kinematic\n',
        '1, 3\n',
        '5, 6\n',
        '** ================================================================\n',
        '** GS-to-steel-shell end ties using forced TIED NSET\n',
        '** This is the corrected path; do not rely on automatic tie tolerance.\n',
        '** ================================================================\n',
        '*Surface, type=NODE, name=STEEL_LOAD_END_ALL_NODE_SURF_TIED\n',
        'STEEL_LOAD_END_ALL_NODES_TIED, 1.\n',
        '*Surface, type=NODE, name=STEEL_FIX_END_ALL_NODE_SURF_TIED\n',
        'STEEL_FIX_END_ALL_NODES_TIED, 1.\n',
        '*Surface, type=ELEMENT, name=GS_LOAD_COMPLETE_FACE_SURF_TIED\n',
        'GS_LOAD_COMPLETE_FACE_ELEMENTS_TIED, SPOS\n',
        '*Surface, type=ELEMENT, name=GS_FIX_COMPLETE_FACE_SURF_TIED\n',
        'GS_FIX_COMPLETE_FACE_ELEMENTS_TIED, SNEG\n',
        '*Tie, name=TIE_LOAD_GS_TO_STEEL_END_TIEDNSET, type=NODE TO SURFACE, tied nset=STEEL_LOAD_END_ALL_NODES_TIED, adjust=NO, no thickness\n',
        'STEEL_LOAD_END_ALL_NODE_SURF_TIED, GS_LOAD_COMPLETE_FACE_SURF_TIED\n',
        '*Tie, name=TIE_FIX_GS_TO_STEEL_END_TIEDNSET, type=NODE TO SURFACE, tied nset=STEEL_FIX_END_ALL_NODES_TIED, adjust=NO, no thickness\n',
        'STEEL_FIX_END_ALL_NODE_SURF_TIED, GS_FIX_COMPLETE_FACE_SURF_TIED\n',
    ]


def remove_old_assembly_node_block(block):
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
        label = int(float(raw[0]))
    except Exception:
        return False

    return label in (1, 2)


def should_remove_named_set_block(block):
    key = keyword_name(block[0])
    if key not in ('*NSET', '*ELSET'):
        return False

    if key == '*NSET':
        name = param_value(block[0], 'nset')
    else:
        name = param_value(block[0], 'elset')

    instance = param_value(block[0], 'instance')
    text = block_text(block)

    if name in ('RP1', 'RP2'):
        return True

    if instance.startswith('DB') or instance.startswith('DB-Jiao'):
        return True

    for marker in INACTIVE_OR_OLD_MARKERS + OLD_EXP_LOAD_SET_MARKERS:
        if marker.lower() in text.lower():
            return True

    return False


def should_remove_surface_block(block):
    if keyword_name(block[0]) != '*SURFACE':
        return False

    name = param_value(block[0], 'name')
    text = block_text(block)

    # Keep UHPC end surfaces; they are reused by GS-UHPC ties.
    if name in ('CP-5-c-c-3', 'CP-6-c-c-3'):
        return False

    if 'DB-' in text or 'DB-Jiao' in text:
        return True

    for marker in INACTIVE_OR_OLD_MARKERS + OLD_EXP_LOAD_SET_MARKERS:
        if marker.lower() in text.lower():
            return True

    return False


def should_remove_coupling_block(block):
    if keyword_name(block[0]) != '*COUPLING':
        return False
    text = block_text(block).lower()
    if 'constraint-rp1' in text or 'constraint-rp2' in text:
        return True
    for marker in INACTIVE_OR_OLD_MARKERS:
        if marker.lower() in text:
            return True
    return False


def should_remove_contact_pair_block(block):
    if keyword_name(block[0]) != '*CONTACT PAIR':
        return False

    # Only inspect the actual keyword/data lines of this contact pair.
    # CAE writes the next interaction comment immediately before the next
    # *Contact Pair keyword; if comments are inspected, CP-4 can be wrongly
    # removed because the following comment mentions CP-5-DB.
    useful = []
    for line in block:
        s = line.strip()
        if not s:
            continue
        if s.startswith('**'):
            continue
        useful.append(line)
    text = ''.join(useful)

    if 'DB-' in text or 'DB-Jiao' in text:
        return True
    if 'CP-43-' in text or 'CP-44-' in text:
        return True
    return False


def map_rp_line(line):
    line2 = re.sub(r'^\s*RP2\s*,', LOAD_RP_NAME + ',', line)
    line2 = re.sub(r'^\s*RP1\s*,', FIX_RP_NAME + ',', line2)
    return line2


def filter_boundary_block_for_buckle(block):
    if keyword_name(block[0]) != '*BOUNDARY':
        return block

    out = [block[0]]
    kept = 0

    for line in block[1:]:
        low = line.lower()
        if any(marker.lower() in low for marker in INACTIVE_OR_OLD_MARKERS + OLD_EXP_LOAD_SET_MARKERS):
            continue

        out.append(map_rp_line(line))
        s = line.strip()
        if s and not s.startswith('**') and not is_keyword(line):
            kept += 1

    if kept == 0:
        return None

    return out


def transform_assembly(base_lines, gs_lines, load_labels, fix_labels):
    assembly_start = first_keyword_index(base_lines, '*Assembly')
    if assembly_start is None:
        raise RuntimeError('No *Assembly block.')
    assembly_end = find_keyword_end(base_lines, assembly_start, '*End Assembly')

    before = base_lines[:assembly_start + 1]
    body = base_lines[assembly_start + 1:assembly_end]
    after = base_lines[assembly_end:]

    gs_load_inst = get_instance_block(gs_lines, 'GS_LOAD-1')
    gs_fix_inst = get_instance_block(gs_lines, 'GS_FIX-1')
    gs_named_blocks = extract_named_blocks(gs_lines, COPY_GS_ASSEMBLY_SET_NAMES)

    blocks = split_keyword_blocks(body)
    out = []
    gs_instances_inserted = False
    gs_ref_nodes_inserted = False

    for block in blocks:
        if not block:
            continue

        key = keyword_name(block[0])

        if key == '*INSTANCE':
            part = param_value(block[0], 'part')
            if part in REMOVE_INSTANCE_PARTS:
                continue
            out.extend(block)
            continue

        if not gs_instances_inserted:
            out.append('** ================================================================\n')
            out.append('** GS_LOAD-1 / GS_FIX-1 inserted from verified v3 template\n')
            out.append('** ================================================================\n')
            out.extend(gs_load_inst)
            out.append('**\n')
            out.extend(gs_fix_inst)
            out.append('**\n')
            gs_instances_inserted = True

        if key == '*NODE' and remove_old_assembly_node_block(block):
            if not gs_ref_nodes_inserted:
                out.extend(gs_reference_node_blocks())
                gs_ref_nodes_inserted = True
            continue

        if should_remove_named_set_block(block):
            continue

        if should_remove_surface_block(block):
            continue

        if should_remove_coupling_block(block):
            continue

        # Remove any remaining assembly block that still references the old
        # DB/RP coupling device. In the original CAE input, comments such as
        # "** Constraint: Constraint-RP1" can be attached to the preceding
        # keyword block, so checking only the *Coupling keyword is not enough.
        if any(marker.lower() in block_text(block).lower() for marker in INACTIVE_OR_OLD_MARKERS + OLD_EXP_LOAD_SET_MARKERS):
            continue

        out.extend(block)

    if not gs_instances_inserted:
        out.append('** ================================================================\n')
        out.append('** GS_LOAD-1 / GS_FIX-1 inserted from verified v3 template\n')
        out.append('** ================================================================\n')
        out.extend(gs_load_inst)
        out.extend(gs_fix_inst)

    if not gs_ref_nodes_inserted:
        out.extend(gs_reference_node_blocks())

    out.append('** ================================================================\n')
    out.append('** GS set/elset blocks copied from verified v3 template\n')
    out.append('** ================================================================\n')
    for b in gs_named_blocks:
        out.extend(b)

    out.extend(steel_end_nset_blocks(load_labels, fix_labels))
    out.extend(gs_tie_surface_coupling_blocks())

    return before + out + after


# ============================================================
# 5. Buckle model transform
# ============================================================

def transform_buckle_tail(lines):
    out = []
    for block in split_keyword_blocks(lines):
        if not block:
            continue

        key = keyword_name(block[0])
        text = block_text(block)

        if should_remove_contact_pair_block(block):
            continue

        if key == '*BOUNDARY':
            filtered = filter_boundary_block_for_buckle(block)
            if filtered is not None:
                out.extend(filtered)
            continue

        if key == '*CLOAD':
            out.extend([map_rp_line(x) for x in block])
            continue

        if any(marker.lower() in text.lower() for marker in INACTIVE_OR_OLD_MARKERS + OLD_EXP_LOAD_SET_MARKERS):
            continue

        out.extend([map_rp_line(x) for x in block])

    return out


def build_buckle_model(base_buckle_lines, gs_lines, load_labels, fix_labels):
    gs_part = get_part_block(gs_lines, 'GS_SHELL_PART_V23')
    lines1 = remove_parts_and_insert_gs_part(base_buckle_lines, gs_part)
    lines2 = transform_assembly(lines1, gs_lines, load_labels, fix_labels)

    assembly_end = first_keyword_index(lines2, '*End Assembly')
    if assembly_end is None:
        raise RuntimeError('No *End Assembly after buckle assembly transform.')

    head = lines2[:assembly_end + 1]
    tail = lines2[assembly_end + 1:]
    tail2 = transform_buckle_tail(tail)
    return head + tail2


# ============================================================
# 6. Explicit model transform
# ============================================================

def is_surface_interaction_or_friction_block(block):
    key = keyword_name(block[0])
    if key == '*SURFACE INTERACTION':
        return True
    if key == '*FRICTION':
        return True
    return False


def clean_interaction_property_block():
    return [
        '** Clean unified contact property for all rebuilt contact pairs\n',
        '*Surface Interaction, name=CLEAN_HARD_FRIC_MU04\n',
        '*Friction\n',
        '%.6f,\n' % FRICTION_MU,
    ]


def clean_rp_boundary_block():
    return [
        '** Clean RP boundary conditions for GS explicit loading\n',
        '*Boundary\n',
        'RP_FIX_GS, 1, 6\n',
        'RP_LOAD_GS, 1, 2\n',
        'RP_LOAD_GS, 4, 6\n',
    ]


def imperfection_block(new_buckle_job_name):
    return [
        '** Clean imperfection block; generated GS Buckle job must provide the .fil file\n',
        '*IMPERFECTION, FILE=%s, STEP=1\n' % new_buckle_job_name,
        '1, %.6f\n' % IMPERFECTION_SCALE,
    ]


def transform_exp_pre_step(lines, new_buckle_job_name):
    out = []
    inserted_clean_interaction = False
    inserted_clean_boundary = False
    inserted_imperfection = False

    blocks = split_keyword_blocks(lines)

    for block in blocks:
        if not block:
            continue

        key = keyword_name(block[0])
        text = block_text(block)
        low = text.lower()

        if is_surface_interaction_or_friction_block(block):
            # Insert the clean contact property once, suppress old IntProp-1/2.
            if not inserted_clean_interaction:
                out.extend(clean_interaction_property_block())
                inserted_clean_interaction = True
            continue

        if key == '*BOUNDARY':
            # Remove old RP1/RP2 and inactive _PickedSet3014 boundary.
            # Keep side-support _PickedSet2613, but insert clean RP boundary once.
            block_has_side_support = '_pickedset2613' in low
            if block_has_side_support:
                filtered = []
                for line in block:
                    if any(marker.lower() in line.lower() for marker in INACTIVE_OR_OLD_MARKERS + OLD_EXP_LOAD_SET_MARKERS):
                        continue
                    if 'RP1' in line or 'RP2' in line:
                        continue
                    filtered.append(line)
                if filtered:
                    out.extend(filtered)

            if not inserted_clean_boundary:
                out.extend(clean_rp_boundary_block())
                inserted_clean_boundary = True
            continue

        if key == '*IMPERFECTION':
            if not inserted_imperfection:
                out.extend(imperfection_block(new_buckle_job_name))
                inserted_imperfection = True
            continue

        if any(marker.lower() in low for marker in INACTIVE_OR_OLD_MARKERS + OLD_EXP_LOAD_SET_MARKERS):
            continue

        out.extend([map_rp_line(x) for x in block])

    if not inserted_clean_interaction:
        out.extend(clean_interaction_property_block())
    if not inserted_clean_boundary:
        out.extend(clean_rp_boundary_block())
    if not inserted_imperfection:
        out.extend(imperfection_block(new_buckle_job_name))

    return out


def extract_step_block(lines):
    step_start = first_keyword_index(lines, '*Step')
    if step_start is None:
        raise RuntimeError('No *Step block.')
    step_end = find_keyword_end(lines, step_start, '*End Step')
    return lines[:step_start], lines[step_start:step_end + 1], lines[step_end + 1:]


def rebuilt_exp_contact_pair_blocks(gs_lines):
    # Use verified v3 as the contact-pair source, because it already removes
    # DB/DB-Jiao contacts and uses CLEAN_HARD_FRIC_MU04.
    pairs = extract_contact_pair_blocks(gs_lines)
    clean_pairs = []
    for block in pairs:
        text = block_text(block)
        if 'DB-' in text or 'DB-Jiao' in text:
            continue
        clean_pairs.append(block)

    if len(clean_pairs) != 16:
        # Fallback: still return what exists; audit will flag if count is unexpected.
        pass

    out = []
    out.append('** Rebuilt contact pairs from verified GS explicit v3 contact definition\n')
    for b in clean_pairs:
        out.extend(b)
    return out


def exp_step_boundary_block():
    return [
        '** Clean explicit displacement loading\n',
        '*Boundary, amplitude=Amp-1\n',
        'RP_LOAD_GS, 3, 3, %.6f\n' % DISPLACEMENT_U3,
    ]


def tie_verification_output_block():
    return [
        '** ================================================================\n',
        '** Tie effectiveness verification output\n',
        '** TIEDSTATUS: 1=tied, 2=not tied, 0=not a secondary tie node\n',
        '** ================================================================\n',
        '*Output, field, number interval=%d\n' % TIE_STATUS_OUTPUT_INTERVAL,
        '*Node Output, nset=STEEL_LOAD_END_ALL_NODES_TIED\n',
        'U, TIEDSTATUS, TIEADJUST\n',
        '*Node Output, nset=STEEL_FIX_END_ALL_NODES_TIED\n',
        'U, TIEDSTATUS, TIEADJUST\n',
        '** ================================================================\n',
    ]


def normalize_exp_step_procedure_blocks(block):
    key = keyword_name(block[0])
    if key == '*DYNAMIC':
        return [
            '*Dynamic, Explicit\n',
            ', %.6f\n' % DYNAMIC_TIME,
        ]
    if key == '*FIXED MASS SCALING':
        return [
            '*Fixed Mass Scaling, factor=%.6f\n' % MASS_SCALING_FACTOR,
        ]
    return block


def transform_exp_step(step_lines, gs_lines):
    blocks = split_keyword_blocks(step_lines)
    out = []
    inserted_loading_and_contacts = False

    contact_blocks = rebuilt_exp_contact_pair_blocks(gs_lines)

    for block in blocks:
        if not block:
            continue

        key = keyword_name(block[0])

        if key == '*BOUNDARY':
            continue

        if key == '*CONTACT PAIR':
            continue

        if key == '*CLOAD' or key == '*DLOAD' or key == '*DSLOAD':
            continue

        if key == '*OUTPUT' and not inserted_loading_and_contacts:
            out.extend(exp_step_boundary_block())
            out.extend(contact_blocks)
            inserted_loading_and_contacts = True

        if key == '*END STEP' and not inserted_loading_and_contacts:
            out.extend(exp_step_boundary_block())
            out.extend(contact_blocks)
            inserted_loading_and_contacts = True

        out.extend(normalize_exp_step_procedure_blocks(block))

    return out


def insert_before_end_step(lines, block_to_insert):
    out = []
    inserted = False
    for line in lines:
        if not inserted and starts_keyword(line, '*End Step'):
            out.extend(block_to_insert)
            inserted = True
        out.append(line)
    if not inserted:
        raise RuntimeError('No *End Step found.')
    return out


def build_exp_model(base_exp_lines, gs_lines, load_labels, fix_labels, new_buckle_job_name):
    gs_part = get_part_block(gs_lines, 'GS_SHELL_PART_V23')
    lines1 = remove_parts_and_insert_gs_part(base_exp_lines, gs_part)
    lines2 = transform_assembly(lines1, gs_lines, load_labels, fix_labels)

    pre, step, post = extract_step_block(lines2)

    assembly_end = first_keyword_index(pre, '*End Assembly')
    if assembly_end is None:
        raise RuntimeError('No *End Assembly in explicit pre-step section.')

    head = pre[:assembly_end + 1]
    tail_pre = pre[assembly_end + 1:]

    new_tail_pre = transform_exp_pre_step(tail_pre, new_buckle_job_name)
    new_step = transform_exp_step(step, gs_lines)

    lines = head + new_tail_pre + new_step + post
    lines = insert_before_end_step(lines, tie_verification_output_block())

    return lines


# ============================================================
# 7. Audits
# ============================================================

def common_required_text():
    return [
        '*Part, name=GS_SHELL_PART_V23',
        '*Instance, name=GS_LOAD-1, part=GS_SHELL_PART_V23',
        '*Instance, name=GS_FIX-1, part=GS_SHELL_PART_V23',
        '*Nset, nset=RP_LOAD_GS',
        '*Nset, nset=RP_FIX_GS',
        '*Nset, nset=STEEL_LOAD_END_ALL_NODES_TIED',
        '*Nset, nset=STEEL_FIX_END_ALL_NODES_TIED',
        'TIE_LOAD_GS_NEGY_TO_UHPC_END',
        'TIE_LOAD_GS_POSY_TO_UHPC_END',
        'TIE_FIX_GS_NEGY_TO_UHPC_END',
        'TIE_FIX_GS_POSY_TO_UHPC_END',
        'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
        'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
        'tied nset=STEEL_LOAD_END_ALL_NODES_TIED',
        'tied nset=STEEL_FIX_END_ALL_NODES_TIED',
        'adjust=NO',
        'no thickness',
        'COUP_RP_LOAD_TO_GS_MIDLINE',
        'COUP_RP_FIX_TO_GS_MIDLINE',
    ]


def common_forbidden_text():
    return [
        '*Part, name=DB',
        '*Part, name=DB-Jiao',
        '*Instance, name=DB-',
        '*Instance, name=DB-Jiao',
        '_PickedSet3014',
        'ASSEMBLY__PICKEDSET3014',
        '_PickedSet2094',
        'ASSEMBLY__PICKEDSET2094',
        'Constraint-RP1',
        'Constraint-RP2',
        'RP1,',
        'RP2,',
    ]


def validate_buckle(lines, load_labels, fix_labels):
    low = normalized_text(lines)
    errors = []
    warnings = []

    for item in common_required_text():
        if item.lower() not in low:
            errors.append('Missing required common item: %s' % item)

    for item in common_forbidden_text():
        if item.lower() in low:
            errors.append('Forbidden old item remains: %s' % item)

    required = [
        '*Buckle',
        'RP_LOAD_GS, 3, 1.',
    ]
    for item in required:
        if item.lower() not in low:
            errors.append('Missing buckle item: %s' % item)

    if count_keyword(lines, '*Buckle') != 1:
        errors.append('Buckle keyword count = %d; expected 1.' % count_keyword(lines, '*Buckle'))
    if count_keyword(lines, '*Dynamic') != 0:
        errors.append('Dynamic keyword exists in buckle model.')
    if count_keyword(lines, '*Imperfection') != 0:
        errors.append('Imperfection keyword exists in buckle model; expected 0.')
    if count_keyword(lines, '*Cload') != 1:
        errors.append('Cload keyword count = %d; expected 1.' % count_keyword(lines, '*Cload'))
    if count_keyword(lines, '*Contact Pair') != 16:
        warnings.append('Contact Pair count = %d; expected 16.' % count_keyword(lines, '*Contact Pair'))
    if count_keyword(lines, '*Tie') != 42:
        warnings.append('Tie count = %d; expected 42.' % count_keyword(lines, '*Tie'))

    return errors, warnings


def validate_exp(lines, load_labels, fix_labels, buckle_job_name):
    low = normalized_text(lines)
    errors = []
    warnings = []

    for item in common_required_text():
        if item.lower() not in low:
            errors.append('Missing required common item: %s' % item)

    for item in common_forbidden_text():
        if item.lower() in low:
            errors.append('Forbidden old item remains: %s' % item)

    required = [
        '*Dynamic, Explicit',
        '*Fixed Mass Scaling',
        'factor=%.6f' % MASS_SCALING_FACTOR,
        '*Surface Interaction, name=CLEAN_HARD_FRIC_MU04',
        '*Friction',
        '%.6f,' % FRICTION_MU,
        '*IMPERFECTION, FILE=%s, STEP=1' % buckle_job_name,
        '1, %.6f' % IMPERFECTION_SCALE,
        'RP_FIX_GS, 1, 6',
        'RP_LOAD_GS, 1, 2',
        'RP_LOAD_GS, 4, 6',
        'RP_LOAD_GS, 3, 3, %.6f' % DISPLACEMENT_U3,
        'TIEDSTATUS',
        'TIEADJUST',
    ]
    for item in required:
        if item.lower() not in low:
            errors.append('Missing explicit item: %s' % item)

    if count_keyword(lines, '*Dynamic') != 1:
        errors.append('Dynamic keyword count = %d; expected 1.' % count_keyword(lines, '*Dynamic'))
    if count_keyword(lines, '*Buckle') != 0:
        errors.append('Buckle keyword exists in explicit model.')
    if count_keyword(lines, '*Imperfection') != 1:
        errors.append('Imperfection keyword count = %d; expected 1.' % count_keyword(lines, '*Imperfection'))
    if count_keyword(lines, '*Cload') != 0:
        errors.append('Cload keyword exists in explicit model.')
    if count_keyword(lines, '*Contact Pair') != 16:
        warnings.append('Contact Pair count = %d; expected 16.' % count_keyword(lines, '*Contact Pair'))
    if count_keyword(lines, '*Tie') != 42:
        warnings.append('Tie count = %d; expected 42.' % count_keyword(lines, '*Tie'))

    return errors, warnings


def make_audit_text(title, source_path, template_path, output_path, load_labels, fix_labels, errors, warnings, lines):
    out = []
    out.append(title + '\n')
    out.append('=' * 100 + '\n')
    out.append('Source input: %s\n' % source_path)
    out.append('GS template: %s\n' % template_path)
    out.append('Generated input: %s\n' % output_path)
    out.append('\n')
    out.append('Generation rule\n')
    out.append('-' * 100 + '\n')
    out.append('The T120-0707 body geometry is preserved. DB / DB-Jiao end device is removed.\n')
    out.append('GS_LOAD / GS_FIX shell end units are inserted from the verified v3 template.\n')
    out.append('GS-to-steel end connection uses TYPE=NODE TO SURFACE + TIED NSET.\n')
    out.append('Inactive _PickedSet3014 / ASSEMBLY__PICKEDSET3014 references are removed.\n')
    out.append('\n')
    out.append('Steel end node selection\n')
    out.append('-' * 100 + '\n')
    out.append('STEEL_LOAD_END_ALL_NODES_TIED count = %d\n' % len(load_labels))
    out.append('STEEL_FIX_END_ALL_NODES_TIED count  = %d\n' % len(fix_labels))
    out.append('First 20 load labels: %s\n' % ', '.join([str(x) for x in load_labels[:20]]))
    out.append('First 20 fix labels: %s\n' % ', '.join([str(x) for x in fix_labels[:20]]))
    out.append('\n')
    out.append('Keyword counts\n')
    out.append('-' * 100 + '\n')
    for kw in ['*Part', '*Instance', '*Tie', '*Contact Pair', '*Buckle', '*Dynamic', '*Imperfection', '*Cload', '*Boundary', '*Coupling', '*Embedded Element']:
        out.append('%s = %d\n' % (kw, count_keyword(lines, kw)))
    out.append('\n')
    out.append('Errors\n')
    out.append('-' * 100 + '\n')
    if errors:
        for e in errors:
            out.append('ERROR: %s\n' % e)
    else:
        out.append('NONE\n')
    out.append('\n')
    out.append('Warnings\n')
    out.append('-' * 100 + '\n')
    if warnings:
        for w in warnings:
            out.append('WARNING: %s\n' % w)
    else:
        out.append('NONE\n')
    out.append('\n')
    out.append('Decision\n')
    out.append('-' * 100 + '\n')
    out.append('AUDIT_PASS = %s\n' % ('TRUE' if not errors else 'FALSE'))
    return ''.join(out)


# ============================================================
# 8. Main
# ============================================================

def main():
    paths, debug = resolve_inputs()

    print('=' * 100)
    print('Resolved input files:')
    for d in debug:
        print('  ' + d)

    base_buckle_lines = read_lines(paths['BASE_BUCKLE'])
    base_exp_lines = read_lines(paths['BASE_EXP'])
    gs_lines = read_lines(paths['GS_TEMPLATE'])

    print('Parsing T120-0707 c-s-shell end nodes from base Buckle input...')
    load_labels, fix_labels = collect_c_shell_end_nodes(base_buckle_lines)
    print('  load-end steel shell nodes: %d' % len(load_labels))
    print('  fix-end steel shell nodes : %d' % len(fix_labels))

    buckle_job_name, buckle_path = unique_output_path(BUCKLE_PREFIX, '.inp')
    exp_job_name, exp_path = unique_output_path(EXP_PREFIX, '.inp')

    print('Building GS Buckle model...')
    buckle_lines = build_buckle_model(base_buckle_lines, gs_lines, load_labels, fix_labels)
    b_errors, b_warnings = validate_buckle(buckle_lines, load_labels, fix_labels)

    buckle_audit_path = os.path.join(ROOT_DIR, buckle_job_name + '_audit.txt')
    write_text_no_overwrite(
        buckle_audit_path,
        make_audit_text(
            'T120-0707 GS Buckle model generation audit',
            paths['BASE_BUCKLE'],
            paths['GS_TEMPLATE'],
            buckle_path,
            load_labels,
            fix_labels,
            b_errors,
            b_warnings,
            buckle_lines
        )
    )

    if b_errors:
        print('Buckle audit failed; Buckle input not written.')
        print('Audit: %s' % buckle_audit_path)
    else:
        write_lines_no_overwrite(buckle_path, buckle_lines)
        print('Buckle input written:')
        print(buckle_path)
        print('Buckle audit:')
        print(buckle_audit_path)

    print('Building GS Explicit elastoplastic model...')
    exp_lines = build_exp_model(base_exp_lines, gs_lines, load_labels, fix_labels, buckle_job_name)
    e_errors, e_warnings = validate_exp(exp_lines, load_labels, fix_labels, buckle_job_name)

    exp_audit_path = os.path.join(ROOT_DIR, exp_job_name + '_audit.txt')
    write_text_no_overwrite(
        exp_audit_path,
        make_audit_text(
            'T120-0707 GS Explicit elastoplastic model generation audit',
            paths['BASE_EXP'],
            paths['GS_TEMPLATE'],
            exp_path,
            load_labels,
            fix_labels,
            e_errors,
            e_warnings,
            exp_lines
        )
    )

    if e_errors:
        print('Explicit audit failed; Explicit input not written.')
        print('Audit: %s' % exp_audit_path)
    else:
        write_lines_no_overwrite(exp_path, exp_lines)
        print('Explicit input written:')
        print(exp_path)
        print('Explicit audit:')
        print(exp_audit_path)

    print('=' * 100)
    print('Generation completed.')
    print('Buckle audit pass : %s' % ('TRUE' if not b_errors else 'FALSE'))
    print('Explicit audit pass: %s' % ('TRUE' if not e_errors else 'FALSE'))
    print('')
    print('IMPORTANT:')
    print('  The Explicit imperfection line references the generated Buckle job:')
    print('  *IMPERFECTION, FILE=%s, STEP=1' % buckle_job_name)
    print('  1, %.6f' % IMPERFECTION_SCALE)
    print('  Run the generated Buckle job first so that its .fil exists before running Explicit.')
    print('No source file was modified. No subdirectory was created.')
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

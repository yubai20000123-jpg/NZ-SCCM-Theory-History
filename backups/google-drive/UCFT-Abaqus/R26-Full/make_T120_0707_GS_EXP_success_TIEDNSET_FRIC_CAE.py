# -*- coding: mbcs -*-
"""
make_T120_0707_GS_EXP_success_TIEDNSET_FRIC_CAE.py

Purpose
-------
Generate a new Abaqus/CAE model file for the T120-0707 GS-end-bearing
Explicit elastoplastic model.

This script is for:
    Abaqus/CAE -> File -> Run Script

It does NOT only write an .inp file. It also imports the generated .inp into
Abaqus/CAE as a new model and saves a new .cae database, so the user can
manually edit parts/interactions/steps in the CAE preprocessor.

Workflow
--------
1. Use T120-0707 Explicit input as mother model:
       Buckle-Test-T120-0707-EXP.inp

2. Use successful Explicit v3 GS-end-bearing template:
       Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp

3. Generate corrected Explicit .inp:
       - keep T120-0707 body geometry and PBL;
       - remove DB / DB-Jiao end device;
       - insert GS_SHELL_PART_V23 and GS_LOAD-1 / GS_FIX-1;
       - use GS-to-steel-shell TYPE=NODE TO SURFACE + TIED NSET;
       - keep GS-UHPC end ties;
       - use clean hard friction mu=0.4;
       - use Dynamic Explicit 5 s;
       - use Fixed Mass Scaling factor=5000;
       - use RP_LOAD_GS U3=15 mm;
       - add TIEDSTATUS/TIEADJUST/U output;
       - use successful imperfection source by default:
         Buckle-Test-T120-360-0707-GS-Buckle-CAE-v23-fix1.fil

4. Import the generated .inp into a new CAE model:
       mdb.ModelFromInputFile(...)

5. Save a new .cae file:
       T120_0707_GS_EXP_SUCCESS_TIEDNSET_FRIC_CAE_<timestamp>.cae

6. Create, but do not submit, an Abaqus Job in the saved .cae database.

Important
---------
Input-file import into CAE normally creates orphan-mesh parts rather than the
original sketch/extrusion feature tree. This is still a CAE preprocessor model:
parts, instances, sets, surfaces, interactions and steps can be inspected and
edited in Model Tree, but parametric CAD features may not be recoverable.

No source file is overwritten.
No job is submitted by default.
No subdirectory is created.
"""

from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
import os
import re
import sys
import shutil
import datetime
import traceback


# ============================================================
# 0. User settings
# ============================================================

ROOT_DIR = r'C:\03SCI\abaqus-UCFT test'

BASE_EXP_FILENAME = 'Buckle-Test-T120-0707-EXP.inp'

GS_TEMPLATE_FILENAME = (
    'Buckle-Test-T120-360-0707-'
    'GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp'
)

NEW_PREFIX = 'Buckle-Test-T120-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-success-cae'

CAE_PREFIX = 'T120_0707_GS_EXP_SUCCESS_TIEDNSET_FRIC_CAE'

MODEL_NAME_PREFIX = 'T120_0707_GS_EXP_SUCCESS_TIEDNSET_FRIC'

# This follows the successful Explicit v3 case.
# If you later want to use a T120-0707-specific buckling imperfection file,
# change only this job name and make sure the .fil is in ROOT_DIR.
IMPERFECTION_JOB_NAME = 'Buckle-Test-T120-360-0707-GS-Buckle-CAE-v23-fix1'
IMPERFECTION_FIL_NAME = IMPERFECTION_JOB_NAME + '.fil'
IMPERFECTION_SCALE = 4.125000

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
DYNAMIC_TIME = 5.000000
MASS_SCALING_FACTOR = 5000.000000
FRICTION_MU = 0.400000
TIE_STATUS_OUTPUT_INTERVAL = 20

AUTO_SUBMIT = False
CREATE_JOB_IN_CAE = True

WAIT_FOR_COMPLETION = False
N_CPUS = 26
N_DOMAINS = 26
MEMORY_PERCENT = 90

REMOVE_PARTS = set(['DB', 'DB-Jiao'])
REMOVE_INSTANCE_PARTS = set(['DB', 'DB-Jiao'])

INACTIVE_MARKERS = [
    '_PickedSet3014',
    'ASSEMBLY__PICKEDSET3014',
    'assembly__pickedset3014',
    '_pickedset3014',
]

OLD_END_DEVICE_MARKERS = [
    '_PickedSet1910',
    '_PickedSet1912',
    '_PickedSurf1909',
    '_PickedSurf1911',
    '__PickedSurf1909',
    '__PickedSurf1911',
    'Constraint-RP1',
    'Constraint-RP2',
]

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


def block_text(block):
    return ''.join(block)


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


def format_labels(labels, per_line=16):
    out = []
    cur = []
    for label in labels:
        cur.append(str(int(label)))
        if len(cur) >= per_line:
            out.append(', '.join(cur) + '\n')
            cur = []
    if cur:
        out.append(', '.join(cur) + '\n')
    return out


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


def all_inp_files():
    out = []
    if not os.path.isdir(ROOT_DIR):
        return out

    for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
        for fn in filenames:
            if fn.lower().endswith('.inp'):
                path = os.path.join(dirpath, fn)
                try:
                    mt = os.path.getmtime(path)
                    size = os.path.getsize(path)
                except Exception:
                    mt = 0.0
                    size = 0
                out.append((fn, path, mt, size))

    out.sort(key=lambda x: (x[0].lower(), -x[2]))
    return out


def find_inp_by_name(filename):
    cands = []
    for fn, path, mt, size in all_inp_files():
        if fn.lower() == filename.lower():
            cands.append((path, mt, size))
    if not cands:
        return None, []
    cands.sort(key=lambda x: x[1], reverse=True)
    return cands[0][0], cands


def find_file_under_root(filename):
    for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
        for fn in filenames:
            if fn.lower() == filename.lower():
                return os.path.join(dirpath, fn)
    return None


def resolve_inputs():
    if not os.path.isdir(ROOT_DIR):
        raise RuntimeError('ROOT_DIR does not exist:\n%s' % ROOT_DIR)

    base, base_cands = find_inp_by_name(BASE_EXP_FILENAME)
    gs, gs_cands = find_inp_by_name(GS_TEMPLATE_FILENAME)

    missing = []
    if base is None:
        missing.append(BASE_EXP_FILENAME)
    if gs is None:
        missing.append(GS_TEMPLATE_FILENAME)

    if missing:
        msg = []
        msg.append('Required input file(s) not found:')
        for m in missing:
            msg.append('  ' + m)
        msg.append('ROOT_DIR:')
        msg.append('  ' + ROOT_DIR)
        msg.append('')
        msg.append('Available inp files:')
        for fn, path, mt, size in all_inp_files()[:300]:
            msg.append('  %s | %.3f MB | %s' % (
                path,
                size / 1024.0 / 1024.0,
                datetime.datetime.fromtimestamp(mt)
            ))
        raise RuntimeError('\n'.join(msg))

    debug = []
    debug.append('BASE_EXP = %s [newest of %d]' % (base, len(base_cands)))
    debug.append('GS_TEMPLATE = %s [newest of %d]' % (gs, len(gs_cands)))

    return base, gs, debug


def unique_output_paths():
    stamp = now_stamp()
    job = NEW_PREFIX + '_' + stamp
    model_name = MODEL_NAME_PREFIX + '_' + stamp
    cae_name = CAE_PREFIX + '_' + stamp

    inp = os.path.join(ROOT_DIR, job + '.inp')
    audit = os.path.join(ROOT_DIR, job + '_audit.txt')
    cae = os.path.join(ROOT_DIR, cae_name + '.cae')

    counter = 2
    while os.path.exists(inp) or os.path.exists(audit) or os.path.exists(cae):
        job = NEW_PREFIX + '_' + stamp + '_v%d' % counter
        model_name = MODEL_NAME_PREFIX + '_' + stamp + '_v%d' % counter
        cae_name = CAE_PREFIX + '_' + stamp + '_v%d' % counter
        inp = os.path.join(ROOT_DIR, job + '.inp')
        audit = os.path.join(ROOT_DIR, job + '_audit.txt')
        cae = os.path.join(ROOT_DIR, cae_name + '.cae')
        counter += 1

    return job, model_name, inp, audit, cae


# ============================================================
# 2. Template extraction and geometry
# ============================================================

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
    found = set()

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
            found.add(name.lower())

    missing = wanted - found
    if missing:
        raise RuntimeError('Template missing required GS set/elset blocks: %s' % ', '.join(sorted(missing)))

    return blocks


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


def extract_gs_complete_face_elset_labels(gs_lines, elset_name):
    labels = []
    capture = False

    for line in gs_lines:
        if is_keyword(line):
            if starts_keyword(line, '*Elset') and param_value(line, 'elset').lower() == elset_name.lower():
                capture = True
                continue
            if capture:
                break

        if capture:
            s = line.strip()
            if not s or s.startswith('**'):
                continue
            raw = [x.strip() for x in s.split(',') if x.strip()]
            for r in raw:
                try:
                    labels.append(int(float(r)))
                except Exception:
                    pass

    if not labels:
        raise RuntimeError('Could not extract GS complete-face elset labels from template: %s' % elset_name)

    labels = sorted(list(set(labels)))
    return labels


# ============================================================
# 3. Assembly and model-building blocks
# ============================================================

def remove_parts_and_insert_gs_part(base_lines, gs_part):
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
                out.append('** GS shell end-bearing part inserted from successful Explicit v3 template\n')
                out.append('** ================================================================\n')
                out.extend(gs_part)
                out.append('** ================================================================\n')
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
        raise RuntimeError('No *Part block found while inserting GS part.')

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
    return label in (LOAD_RP_NODE_LABEL, FIX_RP_NODE_LABEL)


def should_remove_named_set_block(block):
    key = keyword_name(block[0])
    if key not in ('*NSET', '*ELSET'):
        return False

    text = block_text(block)
    low = text.lower()

    if key == '*NSET':
        name = param_value(block[0], 'nset')
    else:
        name = param_value(block[0], 'elset')

    instance = param_value(block[0], 'instance')

    if name in ('RP1', 'RP2'):
        return True
    if instance.startswith('DB') or instance.startswith('DB-Jiao'):
        return True

    for marker in INACTIVE_MARKERS + OLD_END_DEVICE_MARKERS + OLD_EXP_LOAD_SET_MARKERS:
        if marker.lower() in low:
            return True

    return False


def should_remove_surface_block(block):
    if keyword_name(block[0]) != '*SURFACE':
        return False

    name = param_value(block[0], 'name')
    text = block_text(block)
    low = text.lower()

    if name in ('CP-5-c-c-3', 'CP-6-c-c-3'):
        return False

    if 'DB-' in text or 'DB-Jiao' in text:
        return True

    for marker in INACTIVE_MARKERS + OLD_END_DEVICE_MARKERS + OLD_EXP_LOAD_SET_MARKERS:
        if marker.lower() in low:
            return True

    return False


def should_remove_coupling_block(block):
    if keyword_name(block[0]) != '*COUPLING':
        return False

    low = block_text(block).lower()

    if 'constraint-rp1' in low or 'constraint-rp2' in low:
        return True

    for marker in INACTIVE_MARKERS + OLD_END_DEVICE_MARKERS:
        if marker.lower() in low:
            return True

    return False


def map_old_rp_to_gs(line):
    out = re.sub(r'^\s*RP2\s*,', LOAD_RP_NAME + ',', line)
    out = re.sub(r'^\s*RP1\s*,', FIX_RP_NAME + ',', out)
    return out


def build_success_tiednset_block(load_nodes, fix_nodes, gs_load_elements, gs_fix_elements):
    block = []

    block.append('** ================================================================\n')
    block.append('** END-BEARING-TIEDNSET-FRIC-success\n')
    block.append('** Follows successful Explicit v3 case.\n')
    block.append('** Steel-shell end nodes are explicitly included by TIED NSET.\n')
    block.append('** ================================================================\n')

    block.append('*Nset, nset=STEEL_LOAD_END_ALL_NODES_TIED, instance=%s\n' % C_SHELL_INSTANCE)
    block.extend(format_labels(load_nodes))

    block.append('*Nset, nset=STEEL_FIX_END_ALL_NODES_TIED, instance=%s\n' % C_SHELL_INSTANCE)
    block.extend(format_labels(fix_nodes))

    block.append('*Surface, type=NODE, name=STEEL_LOAD_END_ALL_NODE_SURF_TIED\n')
    block.append('STEEL_LOAD_END_ALL_NODES_TIED, 1.\n')

    block.append('*Surface, type=NODE, name=STEEL_FIX_END_ALL_NODE_SURF_TIED\n')
    block.append('STEEL_FIX_END_ALL_NODES_TIED, 1.\n')

    block.append('*Elset, elset=GS_LOAD_COMPLETE_FACE_ELEMENTS_TIED, instance=GS_LOAD-1\n')
    block.extend(format_labels(gs_load_elements))

    block.append('*Elset, elset=GS_FIX_COMPLETE_FACE_ELEMENTS_TIED, instance=GS_FIX-1\n')
    block.extend(format_labels(gs_fix_elements))

    block.append('*Surface, type=ELEMENT, name=GS_LOAD_COMPLETE_FACE_SURF_TIED\n')
    block.append('GS_LOAD_COMPLETE_FACE_ELEMENTS_TIED, SPOS\n')

    block.append('*Surface, type=ELEMENT, name=GS_FIX_COMPLETE_FACE_SURF_TIED\n')
    block.append('GS_FIX_COMPLETE_FACE_ELEMENTS_TIED, SNEG\n')

    block.append('*Tie, name=TIE_LOAD_GS_TO_STEEL_END_TIEDNSET, type=NODE TO SURFACE, tied nset=STEEL_LOAD_END_ALL_NODES_TIED, adjust=NO, no thickness\n')
    block.append('STEEL_LOAD_END_ALL_NODE_SURF_TIED, GS_LOAD_COMPLETE_FACE_SURF_TIED\n')

    block.append('*Tie, name=TIE_FIX_GS_TO_STEEL_END_TIEDNSET, type=NODE TO SURFACE, tied nset=STEEL_FIX_END_ALL_NODES_TIED, adjust=NO, no thickness\n')
    block.append('STEEL_FIX_END_ALL_NODE_SURF_TIED, GS_FIX_COMPLETE_FACE_SURF_TIED\n')

    block.append('** ================================================================\n')

    return block


def gs_uhpc_surfaces_ties_couplings():
    return [
        '** ================================================================\n',
        '** GS-UHPC end ties and RP-to-GS midline couplings\n',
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


def transform_assembly(base_lines, gs_lines, load_nodes, fix_nodes, gs_load_elements, gs_fix_elements):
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

    out = []
    gs_inserted = False
    rp_inserted = False
    removal_log = []

    for block in split_keyword_blocks(body):
        if not block:
            continue

        key = keyword_name(block[0])

        if key == '*INSTANCE':
            part = param_value(block[0], 'part')
            if part in REMOVE_INSTANCE_PARTS:
                removal_log.append('removed old end-device instance: %s' % block[0].strip())
                continue
            out.extend(block)
            continue

        if not gs_inserted:
            out.append('** ================================================================\n')
            out.append('** GS_LOAD-1 / GS_FIX-1 inserted from successful Explicit v3 template\n')
            out.append('** ================================================================\n')
            out.extend(gs_load_inst)
            out.append('**\n')
            out.extend(gs_fix_inst)
            out.append('**\n')
            gs_inserted = True

        if key == '*NODE' and remove_old_assembly_node_block(block):
            if not rp_inserted:
                out.extend(gs_reference_node_blocks())
                rp_inserted = True
            removal_log.append('removed old assembly RP node block')
            continue

        if should_remove_named_set_block(block):
            removal_log.append('removed old/inactive nset/elset: %s' % block[0].strip())
            continue

        if should_remove_surface_block(block):
            removal_log.append('removed old/inactive surface: %s' % block[0].strip())
            continue

        if should_remove_coupling_block(block):
            removal_log.append('removed old RP coupling: %s' % block[0].strip())
            continue

        out.extend(block)

    if not gs_inserted:
        out.extend(gs_load_inst)
        out.extend(gs_fix_inst)

    if not rp_inserted:
        out.extend(gs_reference_node_blocks())

    out.append('** ================================================================\n')
    out.append('** GS set/elset blocks copied from successful Explicit v3 template\n')
    out.append('** ================================================================\n')
    for b in gs_named_blocks:
        out.extend(b)

    out.extend(gs_uhpc_surfaces_ties_couplings())
    out.extend(build_success_tiednset_block(load_nodes, fix_nodes, gs_load_elements, gs_fix_elements))

    return before + out + after, removal_log


# ============================================================
# 4. Explicit step and model data
# ============================================================

def clean_interaction_property_block():
    return [
        '** Clean unified contact property for rebuilt contact pairs\n',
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


def imperfection_block():
    return [
        '** Imperfection source follows successful Explicit v3 case\n',
        '*IMPERFECTION, FILE=%s, STEP=1\n' % IMPERFECTION_JOB_NAME,
        '1, %.6f\n' % IMPERFECTION_SCALE,
    ]


def should_remove_contact_pair_block(block):
    if keyword_name(block[0]) != '*CONTACT PAIR':
        return False
    text = block_text(block)
    if 'DB-' in text or 'DB-Jiao' in text:
        return True
    if 'CP-43-' in text or 'CP-44-' in text:
        return True
    return False


def extract_clean_contact_pairs_from_template(gs_lines):
    pairs = []
    for block in split_keyword_blocks(gs_lines):
        if keyword_name(block[0]) == '*CONTACT PAIR':
            text = block_text(block)
            if 'DB-' in text or 'DB-Jiao' in text:
                continue
            pairs.append(block)

    out = []
    out.append('** Contact pairs copied from successful Explicit v3 template\n')
    for b in pairs:
        out.extend(b)

    return out


def transform_pre_step_after_assembly(pre_lines):
    out = []
    inserted_interaction = False
    inserted_boundary = False
    inserted_imperfection = False
    removal_log = []

    for block in split_keyword_blocks(pre_lines):
        if not block:
            continue

        key = keyword_name(block[0])
        low = block_text(block).lower()

        if key == '*SURFACE INTERACTION' or key == '*FRICTION':
            if not inserted_interaction:
                out.extend(clean_interaction_property_block())
                inserted_interaction = True
            removal_log.append('replaced old surface interaction/friction block: %s' % block[0].strip())
            continue

        if key == '*BOUNDARY':
            filtered = []
            for line in block:
                l = line.lower()
                if any(m.lower() in l for m in INACTIVE_MARKERS + OLD_EXP_LOAD_SET_MARKERS):
                    continue
                if re.search(r'^\s*RP1\s*,', line) or re.search(r'^\s*RP2\s*,', line):
                    continue
                filtered.append(line)

            data_count = 0
            for line in filtered[1:] if len(filtered) > 1 else []:
                s = line.strip()
                if s and not s.startswith('**') and not is_keyword(line):
                    data_count += 1

            if data_count > 0:
                out.extend(filtered)

            if not inserted_boundary:
                out.extend(clean_rp_boundary_block())
                inserted_boundary = True

            removal_log.append('rebuilt RP boundary block')
            continue

        if key == '*IMPERFECTION':
            if not inserted_imperfection:
                out.extend(imperfection_block())
                inserted_imperfection = True
            removal_log.append('replaced old imperfection block')
            continue

        if any(m.lower() in low for m in INACTIVE_MARKERS + OLD_END_DEVICE_MARKERS + OLD_EXP_LOAD_SET_MARKERS):
            removal_log.append('removed inactive/old end-device pre-step block: %s' % block[0].strip())
            continue

        out.extend([map_old_rp_to_gs(x) for x in block])

    if not inserted_interaction:
        out.extend(clean_interaction_property_block())
    if not inserted_boundary:
        out.extend(clean_rp_boundary_block())
    if not inserted_imperfection:
        out.extend(imperfection_block())

    return out, removal_log


def extract_step_block(lines):
    step_start = first_keyword_index(lines, '*Step')
    if step_start is None:
        raise RuntimeError('No *Step block.')
    step_end = find_keyword_end(lines, step_start, '*End Step')
    return lines[:step_start], lines[step_start:step_end + 1], lines[step_end + 1:]


def explicit_loading_block():
    return [
        '** Clean explicit displacement loading\n',
        '*Boundary, amplitude=Amp-1\n',
        'RP_LOAD_GS, 3, 3, %.6f\n' % DISPLACEMENT_U3,
    ]


def normalize_step_procedure_block(block):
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


def transform_step(step_lines, gs_lines):
    out = []
    inserted_loading_and_contact = False
    contact_pairs = extract_clean_contact_pairs_from_template(gs_lines)
    removal_log = []

    for block in split_keyword_blocks(step_lines):
        if not block:
            continue

        key = keyword_name(block[0])

        if key == '*BOUNDARY':
            removal_log.append('removed old step boundary block')
            continue

        if key == '*CONTACT PAIR':
            removal_log.append('removed old step contact pair block')
            continue

        if key in ('*CLOAD', '*DLOAD', '*DSLOAD'):
            removal_log.append('removed old load block: %s' % block[0].strip())
            continue

        if key == '*OUTPUT' and not inserted_loading_and_contact:
            out.extend(explicit_loading_block())
            out.extend(contact_pairs)
            inserted_loading_and_contact = True

        if key == '*END STEP' and not inserted_loading_and_contact:
            out.extend(explicit_loading_block())
            out.extend(contact_pairs)
            inserted_loading_and_contact = True

        out.extend(normalize_step_procedure_block(block))

    return out, removal_log


def tie_output_block():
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


def patch_preprint_model_yes(lines):
    out = []
    patched = False
    heading_found = False
    inserted = False

    for line in lines:
        if starts_keyword(line, '*Heading'):
            heading_found = True
            out.append(line)
            continue

        if starts_keyword(line, '*Preprint'):
            if not patched:
                out.append('*Preprint, echo=NO, model=YES, history=NO\n')
                patched = True
                inserted = True
            continue

        if heading_found and not inserted and is_keyword(line):
            out.append('*Preprint, echo=NO, model=YES, history=NO\n')
            inserted = True

        out.append(line)

    if not inserted:
        out.insert(0, '*Preprint, echo=NO, model=YES, history=NO\n')

    return out


def build_exp_model(base_lines, gs_lines, load_nodes, fix_nodes, gs_load_elements, gs_fix_elements):
    gs_part = get_part_block(gs_lines, 'GS_SHELL_PART_V23')
    lines1 = remove_parts_and_insert_gs_part(base_lines, gs_part)
    lines2, log_assembly = transform_assembly(lines1, gs_lines, load_nodes, fix_nodes, gs_load_elements, gs_fix_elements)

    pre, step, post = extract_step_block(lines2)

    assembly_end = first_keyword_index(pre, '*End Assembly')
    if assembly_end is None:
        raise RuntimeError('No *End Assembly in pre-step section.')

    head = pre[:assembly_end + 1]
    tail_pre = pre[assembly_end + 1:]

    new_tail_pre, log_pre = transform_pre_step_after_assembly(tail_pre)
    new_step, log_step = transform_step(step, gs_lines)

    lines = head + new_tail_pre + new_step + post
    lines = insert_before_end_step(lines, tie_output_block())
    lines = patch_preprint_model_yes(lines)

    return lines, log_assembly + log_pre + log_step


# ============================================================
# 5. Imperfection FIL
# ============================================================

def ensure_imperfection_fil_in_root():
    target = os.path.join(ROOT_DIR, IMPERFECTION_FIL_NAME)
    if os.path.exists(target):
        return target, target, 'already in ROOT_DIR'

    source = find_file_under_root(IMPERFECTION_FIL_NAME)
    if source is None or not os.path.exists(source):
        return None, target, 'not found'

    shutil.copyfile(source, target)
    return source, target, 'copied to ROOT_DIR'


# ============================================================
# 6. Validation and audit
# ============================================================

def validate(lines, load_nodes, fix_nodes):
    low = ''.join(lines).lower()
    errors = []
    warnings = []

    required = [
        '*Part, name=GS_SHELL_PART_V23',
        '*Instance, name=GS_LOAD-1, part=GS_SHELL_PART_V23',
        '*Instance, name=GS_FIX-1, part=GS_SHELL_PART_V23',
        '*Nset, nset=RP_LOAD_GS',
        '*Nset, nset=RP_FIX_GS',
        'STEEL_LOAD_END_ALL_NODES_TIED',
        'STEEL_FIX_END_ALL_NODES_TIED',
        'STEEL_LOAD_END_ALL_NODE_SURF_TIED',
        'STEEL_FIX_END_ALL_NODE_SURF_TIED',
        'GS_LOAD_COMPLETE_FACE_SURF_TIED',
        'GS_FIX_COMPLETE_FACE_SURF_TIED',
        'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
        'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
        'type=NODE TO SURFACE',
        'tied nset=STEEL_LOAD_END_ALL_NODES_TIED',
        'tied nset=STEEL_FIX_END_ALL_NODES_TIED',
        'adjust=NO',
        'no thickness',
        'TIE_LOAD_GS_NEGY_TO_UHPC_END',
        'TIE_LOAD_GS_POSY_TO_UHPC_END',
        'TIE_FIX_GS_NEGY_TO_UHPC_END',
        'TIE_FIX_GS_POSY_TO_UHPC_END',
        'COUP_RP_LOAD_TO_GS_MIDLINE',
        'COUP_RP_FIX_TO_GS_MIDLINE',
        '*Dynamic, Explicit',
        '*Fixed Mass Scaling',
        '*Surface Interaction, name=CLEAN_HARD_FRIC_MU04',
        '*Friction',
        '%.6f,' % FRICTION_MU,
        '*IMPERFECTION, FILE=%s, STEP=1' % IMPERFECTION_JOB_NAME,
        '1, %.6f' % IMPERFECTION_SCALE,
        'RP_LOAD_GS, 3, 3, %.6f' % DISPLACEMENT_U3,
        'TIEDSTATUS',
        'TIEADJUST',
        '*Preprint, echo=NO, model=YES, history=NO',
    ]

    forbidden = [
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
        '*Buckle',
        '*Cload',
        '*Dload',
        '*Dsload',
        'sliptolerance',
        'LOAD_GS_UNIT_CF3',
        'TIE_LOAD_GS_RECT_TO_STEEL_RECT_END',
        'TIE_FIX_GS_RECT_TO_STEEL_RECT_END',
    ]

    for item in required:
        if item.lower() not in low:
            errors.append('Missing required item: %s' % item)

    for item in forbidden:
        if item.lower() in low:
            errors.append('Forbidden item remains: %s' % item)

    if count_keyword(lines, '*Step') != 1:
        errors.append('*Step count = %d; expected 1.' % count_keyword(lines, '*Step'))
    if count_keyword(lines, '*Dynamic') != 1:
        errors.append('*Dynamic count = %d; expected 1.' % count_keyword(lines, '*Dynamic'))
    if count_keyword(lines, '*Imperfection') != 1:
        errors.append('*Imperfection count = %d; expected 1.' % count_keyword(lines, '*Imperfection'))
    if count_keyword(lines, '*Tie') != 42:
        warnings.append('*Tie count = %d; expected 42 = 36 original + 4 GS-UHPC + 2 GS-steel TIEDNSET.' % count_keyword(lines, '*Tie'))
    if count_keyword(lines, '*Contact Pair') != 16:
        warnings.append('*Contact Pair count = %d; expected 16.' % count_keyword(lines, '*Contact Pair'))

    if len(load_nodes) != len(fix_nodes):
        warnings.append('Load/fix steel end node counts differ: %d vs %d.' % (len(load_nodes), len(fix_nodes)))

    return errors, warnings


def make_audit(job_name, model_name, cae_path, source_path, template_path, out_path, removal_log, load_nodes, fix_nodes, gs_load_elements, gs_fix_elements, fil_source, fil_target, fil_status, import_success, import_error, errors, warnings, lines):
    out = []
    out.append('T120-0707 GS Explicit CAE model audit: success TIEDNSET FRIC style\n')
    out.append('=' * 100 + '\n')
    out.append('Time: %s\n' % datetime.datetime.now())
    out.append('Generated job: %s\n' % job_name)
    out.append('Generated CAE model name: %s\n' % model_name)
    out.append('Generated CAE path: %s\n' % cae_path)
    out.append('Source EXP input: %s\n' % source_path)
    out.append('GS template input: %s\n' % template_path)
    out.append('Generated intermediate input: %s\n' % out_path)
    out.append('\n')

    out.append('Modeling decision\n')
    out.append('-' * 100 + '\n')
    out.append('This is an Explicit elastoplastic model generated according to the successful v3 script logic.\n')
    out.append('The T120-0707 body geometry and PBL are preserved.\n')
    out.append('DB / DB-Jiao end devices are removed.\n')
    out.append('GS-to-steel-shell end bearing uses TYPE=NODE TO SURFACE + TIED NSET.\n')
    out.append('The generated .inp is imported back into Abaqus/CAE to create an editable preprocessor model.\n')
    out.append('Imported parts are expected to be orphan-mesh parts, not original parametric CAD features.\n')
    out.append('\n')

    out.append('Geometry / selected labels\n')
    out.append('-' * 100 + '\n')
    out.append('STEEL_LOAD_END_ALL_NODES_TIED count = %d\n' % len(load_nodes))
    out.append('STEEL_FIX_END_ALL_NODES_TIED count  = %d\n' % len(fix_nodes))
    out.append('GS_LOAD_COMPLETE_FACE_ELEMENTS_TIED count = %d\n' % len(gs_load_elements))
    out.append('GS_FIX_COMPLETE_FACE_ELEMENTS_TIED count  = %d\n' % len(gs_fix_elements))
    out.append('First 20 load nodes: %s\n' % ', '.join([str(x) for x in load_nodes[:20]]))
    out.append('First 20 fix nodes : %s\n' % ', '.join([str(x) for x in fix_nodes[:20]]))
    out.append('\n')

    out.append('Imperfection FIL\n')
    out.append('-' * 100 + '\n')
    out.append('Requested imperfection job: %s\n' % IMPERFECTION_JOB_NAME)
    out.append('FIL source: %s\n' % str(fil_source))
    out.append('FIL target: %s\n' % str(fil_target))
    out.append('FIL status: %s\n' % fil_status)
    out.append('\n')

    out.append('CAE import result\n')
    out.append('-' * 100 + '\n')
    out.append('import_success: %s\n' % import_success)
    out.append('import_error: %s\n' % str(import_error))
    out.append('\n')

    out.append('Removed / transformed blocks\n')
    out.append('-' * 100 + '\n')
    if removal_log:
        for item in removal_log:
            out.append(str(item) + '\n')
    else:
        out.append('NONE\n')
    out.append('\n')

    out.append('Keyword counts in generated input\n')
    out.append('-' * 100 + '\n')
    for kw in ['*Part', '*Instance', '*Tie', '*Contact Pair', '*Step', '*Dynamic', '*Imperfection', '*Cload', '*Boundary', '*Coupling', '*Embedded Element', '*Output']:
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
    out.append('AUDIT_PASS = %s\n' % ('TRUE' if (not errors and import_success) else 'FALSE'))
    return ''.join(out)


# ============================================================
# 7. CAE import and job creation
# ============================================================

def import_inp_to_cae_model(model_name, inp_path):
    if model_name in mdb.models.keys():
        del mdb.models[model_name]

    print('Importing generated input into CAE model:')
    print('  model = %s' % model_name)
    print('  input = %s' % inp_path)

    mdb.ModelFromInputFile(
        name=model_name,
        inputFileName=inp_path
    )

    return mdb.models[model_name]


def create_job_in_cae(job_name, model_name):
    if not CREATE_JOB_IN_CAE:
        return

    if job_name in mdb.jobs.keys():
        del mdb.jobs[job_name]

    mdb.Job(
        name=job_name,
        model=model_name,
        type=ANALYSIS,
        memory=MEMORY_PERCENT,
        memoryUnits=PERCENTAGE,
        getMemoryFromAnalysis=True,
        explicitPrecision=SINGLE,
        nodalOutputPrecision=SINGLE,
        userSubroutine='',
        scratch=ROOT_DIR,
        resultsFormat=ODB,
        multiprocessingMode=DEFAULT,
        numCpus=N_CPUS,
        numDomains=N_DOMAINS,
        numGPUs=0
    )


# ============================================================
# 8. Main
# ============================================================

def main():
    os.chdir(ROOT_DIR)

    source_path, template_path, debug = resolve_inputs()

    print('=' * 100)
    print('Resolved input files:')
    for d in debug:
        print('  ' + d)

    base_lines = read_lines(source_path)
    gs_lines = read_lines(template_path)

    print('Selecting steel-shell end nodes from T120-0707 c-s-shell...')
    load_nodes, fix_nodes = collect_c_shell_end_nodes(base_lines)
    print('  load-end nodes: %d' % len(load_nodes))
    print('  fix-end nodes : %d' % len(fix_nodes))

    print('Extracting complete GS face element labels from successful template...')
    gs_load_elements = extract_gs_complete_face_elset_labels(gs_lines, 'GS_LOAD_COMPLETE_FACE_ELEMENTS_TIED')
    gs_fix_elements = extract_gs_complete_face_elset_labels(gs_lines, 'GS_FIX_COMPLETE_FACE_ELEMENTS_TIED')
    print('  GS_LOAD face elements: %d' % len(gs_load_elements))
    print('  GS_FIX face elements : %d' % len(gs_fix_elements))

    job_name, model_name, inp_path, audit_path, cae_path = unique_output_paths()

    print('Building Explicit elastoplastic input...')
    new_lines, removal_log = build_exp_model(
        base_lines,
        gs_lines,
        load_nodes,
        fix_nodes,
        gs_load_elements,
        gs_fix_elements
    )

    fil_source, fil_target, fil_status = ensure_imperfection_fil_in_root()

    errors, warnings = validate(new_lines, load_nodes, fix_nodes)

    if fil_status == 'not found':
        warnings.append(
            'Imperfection FIL was not found under ROOT_DIR. '
            'The CAE model can still be generated, but Abaqus will need %s '
            'in the working directory or a corrected FILE= name before analysis.'
            % IMPERFECTION_FIL_NAME
        )

    if errors:
        import_success = False
        import_error = 'Input validation failed; CAE import skipped.'
        audit = make_audit(
            job_name, model_name, cae_path, source_path, template_path, inp_path,
            removal_log, load_nodes, fix_nodes, gs_load_elements, gs_fix_elements,
            fil_source, fil_target, fil_status,
            import_success, import_error, errors, warnings, new_lines
        )
        write_text_no_overwrite(audit_path, audit)
        print('AUDIT FAILED. Generated input and CAE were not written.')
        print('Audit:')
        print(audit_path)
        return

    write_lines_no_overwrite(inp_path, new_lines)

    import_success = False
    import_error = 'NONE'

    try:
        import_inp_to_cae_model(model_name, inp_path)
        create_job_in_cae(job_name, model_name)
        mdb.saveAs(pathName=cae_path)
        import_success = True
    except Exception as exc:
        import_success = False
        import_error = traceback.format_exc()

    audit = make_audit(
        job_name, model_name, cae_path, source_path, template_path, inp_path,
        removal_log, load_nodes, fix_nodes, gs_load_elements, gs_fix_elements,
        fil_source, fil_target, fil_status,
        import_success, import_error, errors, warnings, new_lines
    )
    write_text_no_overwrite(audit_path, audit)

    print('=' * 100)
    print('Script completed.')
    print('Generated input:')
    print(inp_path)
    print('Generated audit:')
    print(audit_path)

    if import_success:
        print('Generated CAE:')
        print(cae_path)
        print('CAE model name:')
        print(model_name)
        print('Job name in CAE:')
        print(job_name)
        print('No job was submitted.')
    else:
        print('CAE import failed. See audit file for import_error.')
        print('The generated .inp was still written for inspection.')

    print('No source file was modified.')
    print('No subdirectory was created.')
    print('=' * 100)

    if AUTO_SUBMIT and import_success:
        print('AUTO_SUBMIT=True. Submitting job from CAE database...')
        mdb.jobs[job_name].submit(consistencyChecking=OFF)
        if WAIT_FOR_COMPLETION:
            mdb.jobs[job_name].waitForCompletion()


try:
    main()
except Exception as err:
    print('')
    print('=' * 100)
    print('SCRIPT STOPPED: %s' % err)
    print(traceback.format_exc())
    print('No source input file was modified.')
    print('=' * 100)

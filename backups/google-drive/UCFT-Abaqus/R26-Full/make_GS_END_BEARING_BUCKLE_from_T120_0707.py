# -*- coding: utf-8 -*-
"""
make_GS_END_BEARING_BUCKLE_from_T120_0707.py

Purpose
-------
Generate a GS end-bearing / GS loading-end buckling model from the initial
hinge-and-bearing-plate model:

    Buckle-Test-T120-0707.inp

This script follows the verified v3 input-level workflow. It does not isolate
or modify PBL. It keeps the original INITIAL_BUCKLE body geometry, c-s-shell
mesh, PBL topology, UHPC core, Part-25 / Part-27 components, and Buckle step.
It removes the original DB / DB-Jiao end-bearing parts and replaces their
end-loading mechanism with the GS shell end units used in the verified v3 model.

Source files searched recursively under ROOT_DIR:
    1. Buckle-Test-T120-0707.inp
    2. Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp

Generated output:
    Buckle-Test-T120-0707-GS-BUCKLE-END-BEARING-TIEDNSET-v1_<timestamp>.inp
    Buckle-Test-T120-0707-GS-BUCKLE-END-BEARING-TIEDNSET-v1_<timestamp>_audit.txt

No source file is modified.
No subdirectory is created.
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
GS_TEMPLATE_FILENAME = (
    'Buckle-Test-T120-360-0707-'
    'GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp'
)

NEW_JOB_PREFIX = (
    'Buckle-Test-T120-0707-'
    'GS-BUCKLE-END-BEARING-TIEDNSET-v1'
)

# Keep this as False. The task here is model generation.
# Set True only after the generated input has been inspected.
SUBMIT_DATACHECK = False

N_CPUS = 8
MEMORY_PERCENT = 90

# The original initial model has node 2 at the lower loading side and
# node 1 at the upper fixed side. The GS-v3 convention uses:
# node 1 = RP_LOAD_GS at z=-2.5
# node 2 = RP_FIX_GS  at z=3002.5
LOAD_RP_NODE_LABEL = 1
FIX_RP_NODE_LABEL = 2

LOAD_RP_NAME = 'RP_LOAD_GS'
FIX_RP_NAME = 'RP_FIX_GS'

C_SHELL_INSTANCE = 'c-s-shell-1'
C_SHELL_PART = 'c-s-shell'

LOAD_END_Z = 0.0
FIX_END_Z = 3000.0
END_NODE_Z_TOL = 1.0e-6

# Existing initial model reference names to remove.
REMOVE_PARTS = set(['DB', 'DB-Jiao'])
REMOVE_INSTANCE_PARTS = set(['DB', 'DB-Jiao'])

REMOVE_NAMES_EXACT = set([
    'RP1',
    'RP2',
    '_PickedSet1910',
    '_PickedSet1912',
    '_PickedSet3014',
    '_PickedSurf1909',
    '_PickedSurf1911',
    '__PickedSurf1909_S1',
    '__PickedSurf1909_S6',
    '__PickedSurf1911_S1',
    '__PickedSurf1911_S6',
])

REMOVE_TEXT_MARKERS = [
    '_PickedSet1910',
    '_PickedSet1912',
    '_PickedSet3014',
    '_PickedSurf1909',
    '_PickedSurf1911',
    '__PickedSurf1909',
    '__PickedSurf1911',
    'Constraint-RP1',
    'Constraint-RP2',
]

# GS blocks copied from the verified v3 template.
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

REQUIRED_FINAL_TEXT = [
    '*Part, name=GS_SHELL_PART_V23',
    '*Instance, name=GS_LOAD-1, part=GS_SHELL_PART_V23',
    '*Instance, name=GS_FIX-1, part=GS_SHELL_PART_V23',
    '*Nset, nset=RP_LOAD_GS',
    '*Nset, nset=RP_FIX_GS',
    '*Nset, nset=STEEL_LOAD_END_ALL_NODES_TIED',
    '*Nset, nset=STEEL_FIX_END_ALL_NODES_TIED',
    '*Surface, type=ELEMENT, name=GS_LOAD_TIE_BAND_NEGY_SURF',
    '*Surface, type=ELEMENT, name=GS_LOAD_TIE_BAND_POSY_SURF',
    '*Surface, type=ELEMENT, name=GS_FIX_TIE_BAND_NEGY_SURF',
    '*Surface, type=ELEMENT, name=GS_FIX_TIE_BAND_POSY_SURF',
    '*Tie, name=TIE_LOAD_GS_NEGY_TO_UHPC_END, adjust=NO',
    '*Tie, name=TIE_LOAD_GS_POSY_TO_UHPC_END, adjust=NO',
    '*Tie, name=TIE_FIX_GS_NEGY_TO_UHPC_END, adjust=NO',
    '*Tie, name=TIE_FIX_GS_POSY_TO_UHPC_END, adjust=NO',
    '*Tie, name=TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
    '*Tie, name=TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
    '*Coupling, constraint name=COUP_RP_LOAD_TO_GS_MIDLINE',
    '*Coupling, constraint name=COUP_RP_FIX_TO_GS_MIDLINE',
    '*Buckle',
    'RP_LOAD_GS, 3, 1.',
]

FORBIDDEN_FINAL_TEXT = [
    '*Part, name=DB',
    '*Part, name=DB-Jiao',
    '*Instance, name=DB-',
    '*Instance, name=DB-Jiao',
    '_PickedSet3014',
    '_PickedSet1910',
    '_PickedSet1912',
    '_PickedSurf1909',
    '_PickedSurf1911',
    'Constraint-RP1',
    'Constraint-RP2',
    'CP-43-DB',
    'CP-44-DB',
    'CP-5-DB',
    'CP-6-DB',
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
        data = data.decode('latin-1')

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
    stripped = line.lstrip()
    return stripped.startswith('*') and not stripped.startswith('**')


def starts_keyword(line, keyword):
    return lower_no_space(line).startswith(keyword.lower().replace(' ', ''))


def keyword_name(line):
    stripped = line.lstrip()
    if not stripped.startswith('*') or stripped.startswith('**'):
        return ''
    return stripped.split(',', 1)[0].strip().upper()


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


def param_name(line, key):
    params, flags = parse_params(line)
    return params.get(key.lower(), '')


def block_text(block):
    return ''.join(block)


def noncomment_block_text(block):
    out = []
    for line in block:
        if line.lstrip().startswith('**'):
            continue
        out.append(line)
    return ''.join(out)


def format_int_list(labels, per_line=16):
    lines = []
    current = []
    for value in labels:
        current.append('%8d' % int(value))
        if len(current) >= per_line:
            lines.append(','.join(current) + '\n')
            current = []
    if current:
        lines.append(','.join(current) + '\n')
    return lines


def unique_output_path(prefix, ext):
    stamp = now_stamp()
    filename = prefix + '_' + stamp + ext
    path = os.path.join(ROOT_DIR, filename)

    counter = 2
    while os.path.exists(path):
        filename = prefix + '_' + stamp + '_v%d' % counter + ext
        path = os.path.join(ROOT_DIR, filename)
        counter += 1

    return filename[:-len(ext)], path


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


def resolve_input_files():
    if not os.path.isdir(ROOT_DIR):
        raise RuntimeError('ROOT_DIR does not exist:\n%s' % ROOT_DIR)

    base, base_candidates = find_inp_by_filename(BASE_BUCKLE_FILENAME)
    gs, gs_candidates = find_inp_by_filename(GS_TEMPLATE_FILENAME)

    missing = []
    if base is None:
        missing.append(BASE_BUCKLE_FILENAME)
    if gs is None:
        missing.append(GS_TEMPLATE_FILENAME)

    if missing:
        msg = []
        msg.append('Required input file(s) not found:')
        for m in missing:
            msg.append('  %s' % m)
        msg.append('')
        msg.append('Search root:')
        msg.append('  %s' % ROOT_DIR)
        msg.append('')
        msg.append('Available inp files:')
        for fn, path, mtime, size in all_inp_files()[:300]:
            msg.append(
                '  %s | %.3f MB | %s'
                % (path, size / 1024.0 / 1024.0, datetime.datetime.fromtimestamp(mtime))
            )
        raise RuntimeError('\n'.join(msg))

    debug = []
    debug.append('BASE_BUCKLE = %s [newest of %d]' % (base, len(base_candidates)))
    debug.append('GS_TEMPLATE = %s [newest of %d]' % (gs, len(gs_candidates)))

    return base, gs, debug


# ============================================================
# 2. Keyword block helpers
# ============================================================

def split_keyword_blocks(lines):
    blocks = []
    current = []

    for line in lines:
        if is_keyword(line) and current:
            blocks.append(current)
            current = [line]
        else:
            current.append(line)

    if current:
        blocks.append(current)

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
            name = param_name(lines[i], 'name')
            start = i
            end = find_keyword_end(lines, i, '*End Part')
            block = lines[start:end + 1]
            if name.lower() == part_name.lower():
                return block
            i = end + 1
        else:
            i += 1

    raise RuntimeError('Part block not found: %s' % part_name)


def get_instance_block(lines, instance_name):
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Instance'):
            name = param_name(lines[i], 'name')
            start = i
            end = find_keyword_end(lines, i, '*End Instance')
            block = lines[start:end + 1]
            if name.lower() == instance_name.lower():
                return block
            i = end + 1
        else:
            i += 1

    raise RuntimeError('Instance block not found: %s' % instance_name)


def extract_named_blocks(lines, wanted_names):
    wanted = set([x.lower() for x in wanted_names])
    blocks = []

    for block in split_keyword_blocks(lines):
        if not block:
            continue

        head = block[0]
        key = keyword_name(head)
        if key not in ('*NSET', '*ELSET', '*SURFACE'):
            continue

        name = ''
        if key == '*NSET':
            name = param_name(head, 'nset')
        elif key == '*ELSET':
            name = param_name(head, 'elset')
        elif key == '*SURFACE':
            name = param_name(head, 'name')

        if name.lower() in wanted:
            blocks.append(block)

    found = set()
    for block in blocks:
        head = block[0]
        key = keyword_name(head)
        if key == '*NSET':
            found.add(param_name(head, 'nset').lower())
        elif key == '*ELSET':
            found.add(param_name(head, 'elset').lower())
        elif key == '*SURFACE':
            found.add(param_name(head, 'name').lower())

    missing = wanted - found
    if missing:
        raise RuntimeError('Named template blocks missing in GS template: %s' % ', '.join(sorted(missing)))

    return blocks


def remove_parts_and_insert_gs_part(base_lines, gs_part_block):
    out = []
    inserted = False
    i = 0

    while i < len(base_lines):
        if starts_keyword(base_lines[i], '*Part'):
            name = param_name(base_lines[i], 'name')
            start = i
            end = find_keyword_end(base_lines, i, '*End Part')

            if not inserted:
                out.append('** ================================================================\n')
                out.append('** GS shell end-bearing part inserted from verified v3 template\n')
                out.append('** ================================================================\n')
                out.extend(gs_part_block)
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
        raise RuntimeError('No *Part block found in base input.')

    return out


def remove_gs_template_comments(block):
    return block


# ============================================================
# 3. Geometry parsing for c-s-shell end nodes
# ============================================================

def parse_part_nodes(lines, part_name):
    nodes = {}
    i = 0

    while i < len(lines):
        if starts_keyword(lines[i], '*Part') and param_name(lines[i], 'name').lower() == part_name.lower():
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
                                    label = int(float(raw[0]))
                                    nodes[label] = (
                                        float(raw[1]),
                                        float(raw[2]),
                                        float(raw[3]),
                                    )
                                except Exception:
                                    pass
                        j += 1
                else:
                    j += 1
            return nodes
        i += 1

    raise RuntimeError('Could not parse nodes for part: %s' % part_name)


def parse_instance_translation(lines, instance_name):
    i = 0

    while i < len(lines):
        if starts_keyword(lines[i], '*Instance') and param_name(lines[i], 'name').lower() == instance_name.lower():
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


def collect_c_shell_end_nodes(base_lines):
    nodes = parse_part_nodes(base_lines, C_SHELL_PART)
    translation = parse_instance_translation(base_lines, C_SHELL_INSTANCE)

    load_labels = []
    fix_labels = []

    for label, xyz in nodes.items():
        gx = xyz[0] + translation[0]
        gy = xyz[1] + translation[1]
        gz = xyz[2] + translation[2]

        if abs(gz - LOAD_END_Z) <= END_NODE_Z_TOL:
            load_labels.append(label)

        if abs(gz - FIX_END_Z) <= END_NODE_Z_TOL:
            fix_labels.append(label)

    load_labels.sort()
    fix_labels.sort()

    if len(load_labels) == 0:
        raise RuntimeError('No c-s-shell load-end nodes found at z=%.6g.' % LOAD_END_Z)

    if len(fix_labels) == 0:
        raise RuntimeError('No c-s-shell fix-end nodes found at z=%.6g.' % FIX_END_Z)

    return load_labels, fix_labels


# ============================================================
# 4. Assembly transformation
# ============================================================

def should_remove_named_set_block(block):
    head = block[0]
    key = keyword_name(head)
    if key not in ('*NSET', '*ELSET'):
        return False

    if key == '*NSET':
        name = param_name(head, 'nset')
    else:
        name = param_name(head, 'elset')

    instance = param_name(head, 'instance')

    if name in REMOVE_NAMES_EXACT:
        return True

    if 'DB-' in name or name.startswith('DB') or 'DB-Jiao' in name:
        return True

    if instance.startswith('DB') or instance.startswith('DB-Jiao'):
        return True

    text = noncomment_block_text(block)
    for marker in REMOVE_TEXT_MARKERS:
        if marker in text:
            return True

    return False


def should_remove_surface_block(block):
    head = block[0]
    if keyword_name(head) != '*SURFACE':
        return False

    name = param_name(head, 'name')
    text = noncomment_block_text(block)

    # Keep the UHPC end surfaces CP-5-c-c-3 and CP-6-c-c-3.
    # The GS-UHPC ties use these surfaces.
    if name in ('CP-5-c-c-3', 'CP-6-c-c-3'):
        return False

    if 'DB-' in text or 'DB-Jiao' in text:
        return True

    for marker in REMOVE_TEXT_MARKERS:
        if marker in text:
            return True

    return False


def should_remove_coupling_block(block):
    if keyword_name(block[0]) != '*COUPLING':
        return False

    text = noncomment_block_text(block)
    for marker in REMOVE_TEXT_MARKERS:
        if marker in text:
            return True

    if 'Constraint-RP1' in text or 'Constraint-RP2' in text:
        return True

    return False


def should_remove_contact_pair_block(block):
    if keyword_name(block[0]) != '*CONTACT PAIR':
        return False

    text = noncomment_block_text(block)
    if 'DB-' in text or 'DB-Jiao' in text:
        return True

    if 'CP-43-' in text or 'CP-44-' in text:
        return True

    return False


def should_remove_shell_to_solid_coupling_block(block):
    if keyword_name(block[0]) != '*SHELL TO SOLID COUPLING':
        return False

    text = noncomment_block_text(block)
    if 'DB-' in text or 'DB-Jiao' in text:
        return True

    return False


def filter_boundary_block(block):
    if keyword_name(block[0]) != '*BOUNDARY':
        return block

    out = [block[0]]
    kept = 0

    for line in block[1:]:
        stripped = line.strip()

        if not stripped or stripped.startswith('**'):
            out.append(line)
            continue

        if '_PickedSet3014' in line:
            continue

        line2 = line
        # Initial model mapping:
        # RP2 = lower loading reference point -> RP_LOAD_GS
        # RP1 = upper fixed reference point -> RP_FIX_GS
        line2 = re.sub(r'^\s*RP2\s*,', LOAD_RP_NAME + ',', line2)
        line2 = re.sub(r'^\s*RP1\s*,', FIX_RP_NAME + ',', line2)

        out.append(line2)
        kept += 1

    if kept == 0:
        return None

    return out


def replace_rp_in_general_block(block):
    out = []
    for line in block:
        line2 = re.sub(r'^\s*RP2\s*,', LOAD_RP_NAME + ',', line)
        line2 = re.sub(r'^\s*RP1\s*,', FIX_RP_NAME + ',', line2)
        out.append(line2)
    return out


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
    out.append('** Steel-shell end node sets generated from the INITIAL_BUCKLE c-s-shell mesh\n')
    out.append('** All shell nodes at z=0 and z=3000 are explicitly tied to the GS faces\n')
    out.append('** ================================================================\n')

    out.append('*Nset, nset=STEEL_LOAD_END_ALL_NODES_TIED, instance=%s\n' % C_SHELL_INSTANCE)
    out.extend(format_int_list(load_labels, per_line=16))

    out.append('*Nset, nset=STEEL_FIX_END_ALL_NODES_TIED, instance=%s\n' % C_SHELL_INSTANCE)
    out.extend(format_int_list(fix_labels, per_line=16))

    return out


def gs_surface_tie_coupling_blocks():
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
        '** Steel-shell node surfaces and GS complete face surfaces for TIED NSET\n',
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


def transform_assembly(base_lines, gs_lines, load_labels, fix_labels):
    assembly_start = first_keyword_index(base_lines, '*Assembly')
    if assembly_start is None:
        raise RuntimeError('Base input has no *Assembly block.')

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

        head = block[0]
        key = keyword_name(head)

        # Remove old DB / DB-Jiao instances.
        if key == '*INSTANCE':
            part = param_name(head, 'part')
            if part in REMOVE_INSTANCE_PARTS:
                continue

            # Insert GS instances after the last original instance block, before
            # the first assembly-level non-instance keyword.
            out.extend(block)
            continue

        # At the first non-instance keyword, inject GS instances and GS reference nodes.
        if not gs_instances_inserted:
            out.append('** ================================================================\n')
            out.append('** GS end units inserted from verified v3 template\n')
            out.append('** ================================================================\n')
            out.extend(gs_load_inst)
            out.append('**  \n')
            out.extend(gs_fix_inst)
            out.append('**  \n')
            gs_instances_inserted = True

        # Remove old reference node blocks 1/2 and insert GS reference nodes instead.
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

        if should_remove_shell_to_solid_coupling_block(block):
            continue

        # Base input contains *Kinematic blocks only for removed old RP-to-DB couplings.
        # New GS coupling kinematic definitions are inserted explicitly below.
        if key == '*KINEMATIC':
            continue

        # Keep remaining block.
        out.extend(block)

    if not gs_instances_inserted:
        out.append('** ================================================================\n')
        out.append('** GS end units inserted from verified v3 template\n')
        out.append('** ================================================================\n')
        out.extend(gs_load_inst)
        out.append('**  \n')
        out.extend(gs_fix_inst)
        out.append('**  \n')

    if not gs_ref_nodes_inserted:
        # If old *Node blocks were not detected, still insert required GS RP nodes.
        out.extend(gs_reference_node_blocks())

    # Insert copied GS set/elset blocks and newly generated steel end nsets before *End Assembly.
    out.append('** ================================================================\n')
    out.append('** GS set/elset blocks copied from verified v3 template\n')
    out.append('** ================================================================\n')

    for b in gs_named_blocks:
        name = ''
        if keyword_name(b[0]) == '*NSET':
            name = param_name(b[0], 'nset')
        elif keyword_name(b[0]) == '*ELSET':
            name = param_name(b[0], 'elset')
        # Do not copy RP or steel end node sets from v3; they are generated for the current base model.
        if name in ('RP_LOAD_GS', 'RP_FIX_GS', 'STEEL_LOAD_END_ALL_NODES_TIED', 'STEEL_FIX_END_ALL_NODES_TIED'):
            continue
        out.extend(b)

    out.extend(steel_end_nset_blocks(load_labels, fix_labels))
    out.extend(gs_surface_tie_coupling_blocks())

    return before + out + after


# ============================================================
# 5. Post-assembly model-data transformation
# ============================================================

def transform_model_data_after_assembly(lines):
    out = []
    blocks = split_keyword_blocks(lines)

    for block in blocks:
        if not block:
            continue

        key = keyword_name(block[0])
        text = noncomment_block_text(block)

        if should_remove_contact_pair_block(block):
            continue

        if key == '*BOUNDARY':
            filtered = filter_boundary_block(block)
            if filtered is not None:
                out.extend(filtered)
            continue

        if key == '*CLOAD':
            out.extend(replace_rp_in_general_block(block))
            continue

        # Remove any leftover block referencing DB-Jiao-only removed sets.
        if any(marker in text for marker in REMOVE_TEXT_MARKERS):
            continue

        # General mapping for any surviving RP1/RP2 reference.
        out.extend(replace_rp_in_general_block(block))

    return out


def apply_after_assembly_transform(all_lines):
    assembly_end = first_keyword_index(all_lines, '*End Assembly')
    if assembly_end is None:
        raise RuntimeError('No *End Assembly after assembly transformation.')

    head = all_lines[:assembly_end + 1]
    tail = all_lines[assembly_end + 1:]

    tail2 = transform_model_data_after_assembly(tail)

    return head + tail2


# ============================================================
# 6. Counts and validation
# ============================================================

def count_keyword(lines, keyword):
    target = keyword.upper()
    n = 0
    for line in lines:
        if keyword_name(line) == target:
            n += 1
    return n


def count_contact_pairs(lines):
    return count_keyword(lines, '*Contact Pair')


def count_ties(lines):
    return count_keyword(lines, '*Tie')


def count_instances(lines):
    return count_keyword(lines, '*Instance')


def validate_output(lines, load_labels, fix_labels):
    text = ''.join(lines)
    noncomment_text_all = ''.join([ln for ln in lines if not ln.lstrip().startswith('**')])
    low = text.lower()
    low_noncomment = noncomment_text_all.lower()
    errors = []
    warnings = []

    for item in REQUIRED_FINAL_TEXT:
        if item.lower() not in low:
            errors.append('Required text missing: %s' % item)

    for item in FORBIDDEN_FINAL_TEXT:
        if item.lower() in low_noncomment:
            errors.append('Forbidden old end-bearing text remains: %s' % item)

    if count_keyword(lines, '*Buckle') != 1:
        errors.append('Expected exactly one *Buckle keyword, found %d.' % count_keyword(lines, '*Buckle'))

    if count_keyword(lines, '*Dynamic') != 0:
        errors.append('Generated Buckle model unexpectedly contains *Dynamic.')

    if count_contact_pairs(lines) != 16:
        warnings.append('Contact Pair count is %d; expected 16 after removing DB/DB-Jiao contacts.' % count_contact_pairs(lines))

    if count_ties(lines) != 42:
        warnings.append('Tie count is %d; expected 42 = original 36 + 6 GS ties.' % count_ties(lines))

    if 'RP1,' in noncomment_text_all or 'RP2,' in noncomment_text_all:
        errors.append('Legacy RP1/RP2 data-line reference remains.')

    if len(load_labels) <= 0 or len(fix_labels) <= 0:
        errors.append('Steel end node sets are empty.')

    if 'STEEL_LOAD_END_ALL_NODES_TIED' not in text:
        errors.append('STEEL_LOAD_END_ALL_NODES_TIED missing.')
    if 'STEEL_FIX_END_ALL_NODES_TIED' not in text:
        errors.append('STEEL_FIX_END_ALL_NODES_TIED missing.')

    return errors, warnings


def make_audit_text(new_job, base_path, gs_path, new_inp_path, load_labels, fix_labels, errors, warnings, lines):
    out = []
    out.append('GS end-bearing Buckle model generation audit\n')
    out.append('=' * 100 + '\n')
    out.append('New job: %s\n' % new_job)
    out.append('Base Buckle input: %s\n' % base_path)
    out.append('GS template input: %s\n' % gs_path)
    out.append('Generated input: %s\n' % new_inp_path)
    out.append('\n')
    out.append('Generated concept\n')
    out.append('-' * 100 + '\n')
    out.append('Base geometry: Buckle-Test-T120-0707.inp\n')
    out.append('Removed old end-bearing parts: DB, DB-Jiao\n')
    out.append('Inserted GS shell part and GS_LOAD-1 / GS_FIX-1 from verified v3 template\n')
    out.append('Kept base c-c, c-s-shell, PBL, Part-25, Part-27 and Buckle step\n')
    out.append('Generated steel-shell end TIED NSETs from the current base c-s-shell mesh\n')
    out.append('\n')
    out.append('Steel end node sets\n')
    out.append('-' * 100 + '\n')
    out.append('STEEL_LOAD_END_ALL_NODES_TIED count = %d\n' % len(load_labels))
    out.append('STEEL_FIX_END_ALL_NODES_TIED count  = %d\n' % len(fix_labels))
    out.append('First 20 load labels: %s\n' % ', '.join([str(x) for x in load_labels[:20]]))
    out.append('First 20 fix labels: %s\n' % ', '.join([str(x) for x in fix_labels[:20]]))
    out.append('\n')
    out.append('Keyword counts\n')
    out.append('-' * 100 + '\n')
    out.append('*Part = %d\n' % count_keyword(lines, '*Part'))
    out.append('*Instance = %d\n' % count_instances(lines))
    out.append('*Tie = %d\n' % count_ties(lines))
    out.append('*Contact Pair = %d\n' % count_contact_pairs(lines))
    out.append('*Buckle = %d\n' % count_keyword(lines, '*Buckle'))
    out.append('*Dynamic = %d\n' % count_keyword(lines, '*Dynamic'))
    out.append('*Coupling = %d\n' % count_keyword(lines, '*Coupling'))
    out.append('*Embedded Element = %d\n' % count_keyword(lines, '*Embedded Element'))
    out.append('\n')
    out.append('Validation errors\n')
    out.append('-' * 100 + '\n')
    if errors:
        for e in errors:
            out.append('ERROR: %s\n' % e)
    else:
        out.append('NONE\n')
    out.append('\n')
    out.append('Validation warnings\n')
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
# 7. Optional submission
# ============================================================

def submit_datacheck_if_requested(new_job, new_inp_path):
    if not SUBMIT_DATACHECK:
        return

    try:
        from abaqus import mdb
        from abaqusConstants import ANALYSIS, PERCENTAGE, OFF, DEFAULT, ODB

        if new_job in mdb.jobs.keys():
            del mdb.jobs[new_job]

        os.chdir(ROOT_DIR)

        mdb.JobFromInputFile(
            name=new_job,
            inputFileName=new_inp_path,
            type=ANALYSIS,
            memory=MEMORY_PERCENT,
            memoryUnits=PERCENTAGE,
            getMemoryFromAnalysis=False,
            userSubroutine='',
            scratch=ROOT_DIR,
            resultsFormat=ODB,
            multiprocessingMode=DEFAULT,
            numCpus=N_CPUS,
            numDomains=N_CPUS,
            numGPUs=0
        )

        mdb.jobs[new_job].submit(consistencyChecking=OFF, datacheckJob=True)
        print('Submitted datacheck job: %s' % new_job)

    except Exception as exc:
        print('Datacheck submission failed: %s' % str(exc))
        print(traceback.format_exc())


# ============================================================
# 8. Main
# ============================================================

def main():
    base_path, gs_path, resolve_debug = resolve_input_files()

    print('Resolved input files:')
    for d in resolve_debug:
        print('  ' + d)

    base_lines = read_lines(base_path)
    gs_lines = read_lines(gs_path)

    print('Parsing base c-s-shell end nodes...')
    load_labels, fix_labels = collect_c_shell_end_nodes(base_lines)
    print('  load-end steel shell nodes: %d' % len(load_labels))
    print('  fix-end steel shell nodes : %d' % len(fix_labels))

    print('Extracting GS shell part from verified v3 template...')
    gs_part_block = get_part_block(gs_lines, 'GS_SHELL_PART_V23')

    print('Removing DB/DB-Jiao parts and inserting GS part...')
    lines1 = remove_parts_and_insert_gs_part(base_lines, gs_part_block)

    print('Transforming assembly: removing DB/DB-Jiao instances and adding GS end units...')
    lines2 = transform_assembly(lines1, gs_lines, load_labels, fix_labels)

    print('Transforming boundary/load/contact model data after assembly...')
    new_lines = apply_after_assembly_transform(lines2)

    new_job, new_inp_path = unique_output_path(NEW_JOB_PREFIX, '.inp')
    audit_path = os.path.join(ROOT_DIR, new_job + '_audit.txt')

    errors, warnings = validate_output(new_lines, load_labels, fix_labels)

    audit_text = make_audit_text(
        new_job,
        base_path,
        gs_path,
        new_inp_path,
        load_labels,
        fix_labels,
        errors,
        warnings,
        new_lines
    )

    write_text_no_overwrite(audit_path, audit_text)

    if errors:
        print('')
        print('=' * 100)
        print('AUDIT FAILED. Input file was not written.')
        print('Audit file:')
        print(audit_path)
        print('=' * 100)
        return

    write_lines_no_overwrite(new_inp_path, new_lines)

    print('')
    print('=' * 100)
    print('GS end-bearing Buckle model generated successfully.')
    print('Input:')
    print(new_inp_path)
    print('Audit:')
    print(audit_path)
    print('No source file was modified. No subdirectory was created.')
    print('=' * 100)

    submit_datacheck_if_requested(new_job, new_inp_path)


try:
    main()
except Exception as err:
    print('')
    print('=' * 100)
    print('SCRIPT STOPPED: %s' % err)
    print(traceback.format_exc())
    print('No source file was modified.')
    print('=' * 100)

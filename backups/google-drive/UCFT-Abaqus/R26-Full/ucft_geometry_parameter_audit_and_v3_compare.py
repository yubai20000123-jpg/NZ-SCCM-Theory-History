# -*- coding: utf-8 -*-
from __future__ import print_function
"""
ucft_geometry_parameter_audit_and_v3_compare.py

Purpose
-------
Read the two initial knife-hinge/pad INP files and compare their geometry,
orientation, keyword inventory and PBL-related shell geometry with the verified
final v3 Explicit input.

This script is a read-only audit tool. It does not modify, submit, or regenerate
any Abaqus model.

Default files expected under BASE_DIR:
    Buckle-Test-T120-0707.inp
    Buckle-Test-T120-0707-EXP.inp

The v3 input is searched recursively under BASE_DIR by name:
    Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp

Outputs are written directly under BASE_DIR. No subdirectory is created:
    UCFT_GEOMETRY_AUDIT_<timestamp>.txt
    UCFT_GEOMETRY_AUDIT_<timestamp>_instances.csv
    UCFT_GEOMETRY_AUDIT_<timestamp>_parts.csv
    UCFT_GEOMETRY_AUDIT_<timestamp>.json

Run
---
Can be run with normal Python or Abaqus Python. For Windows/Abaqus:
    abaqus python ucft_geometry_parameter_audit_and_v3_compare.py
or from Abaqus/CAE:
    File -> Run Script

The script is compatible with Abaqus R2019x Python 2.7.
"""

import os
import re
import math
import json
import hashlib
import datetime
import traceback

try:
    import __builtin__ as _bi
except ImportError:
    import builtins as _bi

# ============================================================
# 0. User settings
# ============================================================

BASE_DIR = os.environ.get(
    'UCFT_AUDIT_BASE_DIR',
    r'C:\03SCI\abaqus-UCFT test'
)

INITIAL_BUCKLE_INP = 'Buckle-Test-T120-0707.inp'
INITIAL_EXP_INP = 'Buckle-Test-T120-0707-EXP.inp'
V3_INP_NAME = 'Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp'

ROUND_COORD_DIGITS = 6
DIFF_TOL = 1.0e-6
PLANE_CLUSTER_TOL = 1.0e-4

MAIN_INSTANCE_CANDIDATES = [
    'c-c-3', 'c-c-1', 'c-c',
    'c-s-shell-1', 'c-s-shell',
]

SPECIAL_PART_NAMES = [
    'c-c', 'c-s-shell', 'GS_SHELL_PART_V23',
    'DB', 'DB-Jiao', 'Part-25', 'Part-27',
]

SPECIAL_ELSETS = [
    'PBL', 'C', 'C-S-1', 'C-S-2',
    'STEEL_LOAD_END_ALL_NODES_TIED',
    'STEEL_FIX_END_ALL_NODES_TIED',
]

# ============================================================
# 1. Basic utilities
# ============================================================

def read_lines(path):
    # Abaqus INP files exported from CAE may contain locale-specific bytes in comments.
    # Decode as latin-1 to preserve every byte without failing; keyword parsing is ASCII-based.
    with open(path, 'rb') as f:
        data = f.read()
    if not isinstance(data, str):
        data = data.decode('latin-1')
    return data.splitlines(True)


def write_text(path, text):
    with open(path, 'w') as f:
        f.write(text)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().upper()


def now_stamp():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S')


def lower_no_space(s):
    return s.strip().lower().replace(' ', '')


def is_keyword(line):
    return line.lstrip().startswith('*')


def keyword_name(line):
    stripped = line.lstrip()
    if not stripped.startswith('*') or stripped.startswith('**'):
        return ''
    return stripped.split(',', 1)[0].strip().upper()


def starts_keyword(line, keyword):
    return lower_no_space(line).startswith(keyword.lower().replace(' ', ''))


def parse_keyword(line):
    stripped = line.strip()
    body = stripped[1:] if stripped.startswith('*') else stripped
    tokens = [t.strip() for t in body.split(',')]
    name = tokens[0].upper()
    params = {}
    flags = []
    for token in tokens[1:]:
        if not token:
            continue
        if '=' in token:
            a, b = token.split('=', 1)
            params[a.strip().lower()] = b.strip()
        else:
            flags.append(token.strip().lower())
    return name, params, flags


def parse_float_list(line):
    out = []
    for token in line.replace('D', 'E').replace('d', 'e').split(','):
        token = token.strip()
        if token:
            out.append(float(token))
    return out


def parse_int_list(line):
    out = []
    for token in line.split(','):
        token = token.strip()
        if token:
            out.append(int(float(token)))
    return out


def safe_name(s):
    return re.sub(r'[^A-Za-z0-9_\-]+', '_', s)


def fmt_num(x):
    if x is None:
        return ''
    return ('%.6f' % float(x)).rstrip('0').rstrip('.')


def bbox_from_points(points):
    if not points:
        return None
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    zs = [p[2] for p in points]
    return {
        'xmin': min(xs), 'xmax': max(xs),
        'ymin': min(ys), 'ymax': max(ys),
        'zmin': min(zs), 'zmax': max(zs),
        'dx': max(xs) - min(xs),
        'dy': max(ys) - min(ys),
        'dz': max(zs) - min(zs),
        'cx': 0.5 * (max(xs) + min(xs)),
        'cy': 0.5 * (max(ys) + min(ys)),
        'cz': 0.5 * (max(zs) + min(zs)),
    }


def bbox_to_text(bb):
    if bb is None:
        return 'N/A'
    return (
        'x=[%s,%s], y=[%s,%s], z=[%s,%s], dims=(%s,%s,%s), center=(%s,%s,%s)'
        % (
            fmt_num(bb['xmin']), fmt_num(bb['xmax']),
            fmt_num(bb['ymin']), fmt_num(bb['ymax']),
            fmt_num(bb['zmin']), fmt_num(bb['zmax']),
            fmt_num(bb['dx']), fmt_num(bb['dy']), fmt_num(bb['dz']),
            fmt_num(bb['cx']), fmt_num(bb['cy']), fmt_num(bb['cz']),
        )
    )


def round_point(p):
    return tuple(round(float(v), ROUND_COORD_DIGITS) for v in p)


def vec_norm(v):
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def rotate_about_axis(point, axis_point, axis_dir, angle_degree):
    angle = math.radians(angle_degree)
    n = vec_norm(axis_dir)
    if n <= 0.0:
        return point
    ux, uy, uz = axis_dir[0] / n, axis_dir[1] / n, axis_dir[2] / n
    px, py, pz = axis_point
    x, y, z = point
    vx, vy, vz = x - px, y - py, z - pz
    c = math.cos(angle)
    s = math.sin(angle)
    dot = ux * vx + uy * vy + uz * vz
    cx = uy * vz - uz * vy
    cy = uz * vx - ux * vz
    cz = ux * vy - uy * vx
    return (
        px + vx * c + cx * s + ux * dot * (1.0 - c),
        py + vy * c + cy * s + uy * dot * (1.0 - c),
        pz + vz * c + cz * s + uz * dot * (1.0 - c),
    )


def apply_instance_transform(local_point, data_lines):
    # Abaqus instance data convention used by CAE-generated INP:
    # first data line is translation. Optional second data line defines
    # rotation axis point A, axis point B, and rotation angle.
    x, y, z = local_point
    if len(data_lines) >= 1 and len(data_lines[0]) >= 3:
        t = data_lines[0]
        x += t[0]
        y += t[1]
        z += t[2]
    if len(data_lines) >= 2 and len(data_lines[1]) >= 7:
        r = data_lines[1]
        axis_point = (r[0], r[1], r[2])
        axis_dir = (r[3] - r[0], r[4] - r[1], r[5] - r[2])
        x, y, z = rotate_about_axis((x, y, z), axis_point, axis_dir, r[6])
    return (x, y, z)


def cluster_values(values, tol):
    if not values:
        return []
    values = sorted([float(v) for v in values])
    clusters = []
    cur = [values[0]]
    for v in values[1:]:
        if abs(v - cur[-1]) <= tol:
            cur.append(v)
        else:
            clusters.append(cur)
            cur = [v]
    clusters.append(cur)
    out = []
    for c in clusters:
        out.append({
            'value': sum(c) / float(len(c)),
            'count': len(c),
            'min': min(c),
            'max': max(c),
        })
    return out


def top_clusters(values, tol, limit=20):
    clusters = cluster_values(values, tol)
    clusters.sort(key=lambda c: c['count'], reverse=True)
    return clusters[:limit]


def count_keyword(lines, key):
    target = key.upper()
    return sum(1 for line in lines if keyword_name(line) == target)

# ============================================================
# 2. INP parser
# ============================================================

def expand_generate(vals):
    if len(vals) < 3:
        return vals
    start, end, inc = vals[0], vals[1], vals[2]
    if inc == 0:
        return vals
    return list(range(start, end + 1, inc))


def collect_block_lines(lines, start_index):
    block = [lines[start_index]]
    i = start_index + 1
    while i < len(lines) and not is_keyword(lines[i]):
        block.append(lines[i])
        i += 1
    return block, i


def parse_inp(path, label):
    lines = read_lines(path)

    model = {
        'label': label,
        'path': path,
        'file_name': os.path.basename(path),
        'sha256': sha256_file(path),
        'size_bytes': os.path.getsize(path),
        'parts': {},
        'instances': {},
        'assembly_nodes': {},
        'assembly_nsets': {},
        'assembly_elsets': {},
        'surfaces': [],
        'ties': [],
        'contact_pairs': [],
        'materials': [],
        'shell_sections': [],
        'solid_sections': [],
        'orientations': [],
        'steps': [],
        'keyword_counts': {},
        'raw_line_count': len(lines),
    }

    # Generic keyword counts.
    for line in lines:
        kn = keyword_name(line)
        if kn:
            model['keyword_counts'][kn] = model['keyword_counts'].get(kn, 0) + 1

    current_part = None
    current_instance = None
    inside_assembly = False
    mode = None
    elem_type = None
    set_name = None
    set_instance = None
    set_generate = False
    section_pending = None
    current_step = None

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped.startswith('**'):
            i += 1
            continue

        if is_keyword(line):
            name, params, flags = parse_keyword(line)
            mode = None
            set_name = None
            set_instance = None
            set_generate = False
            elem_type = None
            section_pending = None

            if name == 'PART':
                current_part = params.get('name', '')
                model['parts'][current_part] = {
                    'name': current_part,
                    'nodes': {},
                    'elements': {},
                    'element_types': {},
                    'nsets': {},
                    'elsets': {},
                    'node_count': 0,
                    'element_count': 0,
                    'bbox_local': None,
                }
            elif name == 'END PART':
                current_part = None
            elif name == 'ASSEMBLY':
                inside_assembly = True
            elif name == 'END ASSEMBLY':
                inside_assembly = False
            elif name == 'INSTANCE':
                current_instance = params.get('name', '')
                model['instances'][current_instance] = {
                    'name': current_instance,
                    'part': params.get('part', ''),
                    'data': [],
                    'bbox_global': None,
                }
                mode = 'instance_data'
            elif name == 'END INSTANCE':
                current_instance = None
            elif name == 'NODE':
                mode = 'node'
            elif name == 'ELEMENT':
                mode = 'element'
                elem_type = params.get('type', '')
            elif name in ('NSET', 'ELSET'):
                mode = name.lower()
                set_name = params.get(name.lower(), '')
                set_instance = params.get('instance', '')
                set_generate = ('generate' in flags)
                if current_part:
                    target = model['parts'][current_part]['nsets' if name == 'NSET' else 'elsets']
                    target.setdefault(set_name, [])
                else:
                    key = set_name + '@' + set_instance
                    target = model['assembly_nsets' if name == 'NSET' else 'assembly_elsets']
                    target.setdefault(key, {'name': set_name, 'instance': set_instance, 'labels': []})
            elif name == 'SURFACE':
                block, next_i = collect_block_lines(lines, i)
                model['surfaces'].append({
                    'header': line.strip(),
                    'params': params,
                    'lines': [b.strip() for b in block[1:] if b.strip() and not b.strip().startswith('**')],
                })
                i = next_i
                continue
            elif name == 'TIE':
                block, next_i = collect_block_lines(lines, i)
                model['ties'].append({
                    'header': line.strip(),
                    'name': params.get('name', ''),
                    'params': params,
                    'lines': [b.strip() for b in block[1:] if b.strip() and not b.strip().startswith('**')],
                })
                i = next_i
                continue
            elif name == 'CONTACT PAIR':
                block, next_i = collect_block_lines(lines, i)
                model['contact_pairs'].append({
                    'header': line.strip(),
                    'params': params,
                    'lines': [b.strip() for b in block[1:] if b.strip() and not b.strip().startswith('**')],
                })
                i = next_i
                continue
            elif name == 'MATERIAL':
                model['materials'].append(params.get('name', ''))
            elif name == 'ORIENTATION':
                model['orientations'].append({'header': line.strip(), 'params': params})
            elif name == 'SHELL SECTION':
                section_pending = {
                    'header': line.strip(),
                    'elset': params.get('elset', ''),
                    'material': params.get('material', ''),
                    'orientation': params.get('orientation', ''),
                    'offset': params.get('offset', ''),
                    'thickness': None,
                }
                mode = 'shell_section_data'
            elif name == 'SOLID SECTION':
                model['solid_sections'].append({
                    'header': line.strip(),
                    'elset': params.get('elset', ''),
                    'material': params.get('material', ''),
                })
            elif name == 'STEP':
                current_step = {
                    'header': line.strip(),
                    'name': params.get('name', ''),
                    'procedure': '',
                    'procedure_line': '',
                }
                model['steps'].append(current_step)
            elif current_step is not None and name in ('DYNAMIC', 'STATIC', 'BUCKLE', 'VISCO', 'FREQUENCY'):
                current_step['procedure'] = name
                current_step['procedure_line'] = line.strip()
            elif name == 'END STEP':
                current_step = None

            i += 1
            continue

        # Data lines.
        if mode == 'node':
            vals = parse_float_list(line)
            if len(vals) >= 4:
                label_i = int(vals[0])
                coord = (vals[1], vals[2], vals[3])
                if current_part:
                    model['parts'][current_part]['nodes'][label_i] = coord
                elif inside_assembly:
                    model['assembly_nodes'][label_i] = coord
        elif mode == 'element':
            vals = parse_int_list(line)
            if len(vals) >= 2 and current_part:
                eid = vals[0]
                model['parts'][current_part]['elements'][eid] = vals[1:]
                model['parts'][current_part]['element_types'][eid] = elem_type
        elif mode in ('nset', 'elset') and set_name:
            vals = parse_int_list(line)
            labels = expand_generate(vals) if set_generate else vals
            if current_part:
                target = model['parts'][current_part]['nsets' if mode == 'nset' else 'elsets']
                target.setdefault(set_name, []).extend(labels)
            else:
                key = set_name + '@' + set_instance
                target = model['assembly_nsets' if mode == 'nset' else 'assembly_elsets']
                target.setdefault(key, {'name': set_name, 'instance': set_instance, 'labels': []})
                target[key]['labels'].extend(labels)
        elif mode == 'instance_data' and current_instance:
            vals = parse_float_list(line)
            if vals:
                model['instances'][current_instance]['data'].append(vals)
        elif mode == 'shell_section_data' and section_pending is not None:
            vals = parse_float_list(line)
            if vals:
                section_pending['thickness'] = vals[0]
                model['shell_sections'].append(section_pending)
                section_pending = None
                mode = None

        i += 1

    # Finalize part counts and local bbox.
    for part_name, part in model['parts'].items():
        part['node_count'] = len(part['nodes'])
        part['element_count'] = len(part['elements'])
        part['bbox_local'] = bbox_from_points(list(part['nodes'].values()))
        et_counts = {}
        for eid, et in part['element_types'].items():
            et_counts[et] = et_counts.get(et, 0) + 1
        part['element_type_counts'] = et_counts

    # Compute instance global bboxes.
    for inst_name, inst in model['instances'].items():
        p_name = inst.get('part', '')
        if p_name in model['parts']:
            pts = []
            for coord in model['parts'][p_name]['nodes'].values():
                pts.append(apply_instance_transform(coord, inst['data']))
            inst['bbox_global'] = bbox_from_points(pts)

    # Analyze PBL and named sets.
    model['special_geometry'] = analyze_special_geometry(model)

    return model

# ============================================================
# 3. Special geometry analysis
# ============================================================

def get_instance_node_point(model, instance_name, local_node_label):
    if instance_name not in model['instances']:
        return None
    inst = model['instances'][instance_name]
    p_name = inst.get('part', '')
    if p_name not in model['parts']:
        return None
    part = model['parts'][p_name]
    if local_node_label not in part['nodes']:
        return None
    return apply_instance_transform(part['nodes'][local_node_label], inst['data'])


def element_cloud_for_assembly_elset(model, elset_name, instance_hint=None):
    clouds = []
    for key, entry in model['assembly_elsets'].items():
        if entry['name'].lower() != elset_name.lower():
            continue
        if instance_hint and entry['instance'].lower() != instance_hint.lower():
            continue
        inst_name = entry['instance']
        if inst_name not in model['instances']:
            continue
        inst = model['instances'][inst_name]
        part_name = inst.get('part', '')
        if part_name not in model['parts']:
            continue
        part = model['parts'][part_name]
        labels = entry['labels']
        pts = []
        used_elements = 0
        used_nodes = {}
        for eid in labels:
            conn = part['elements'].get(eid)
            if not conn:
                continue
            used_elements += 1
            for n in conn:
                if n in part['nodes']:
                    used_nodes[n] = True
        for n in used_nodes.keys():
            pts.append(apply_instance_transform(part['nodes'][n], inst['data']))
        clouds.append({
            'elset': elset_name,
            'instance': inst_name,
            'part': part_name,
            'requested_labels': len(labels),
            'used_elements': used_elements,
            'used_nodes': len(used_nodes),
            'bbox': bbox_from_points(pts),
            'points': pts,
        })
    return clouds


def analyze_repeated_instances(model, part_name):
    rows = []
    for inst_name, inst in sorted(model['instances'].items()):
        if inst.get('part', '') != part_name:
            continue
        bb = inst.get('bbox_global')
        rows.append({
            'instance': inst_name,
            'part': part_name,
            'translation': inst['data'][0] if len(inst['data']) >= 1 else [],
            'rotation': inst['data'][1] if len(inst['data']) >= 2 else [],
            'bbox': bb,
            'center_z': bb['cz'] if bb else None,
            'center_x': bb['cx'] if bb else None,
            'center_y': bb['cy'] if bb else None,
        })
    rows.sort(key=lambda r: (r['center_z'] if r['center_z'] is not None else -1e99,
                             r['center_x'] if r['center_x'] is not None else -1e99,
                             r['instance']))
    return rows


def estimate_planes_from_cloud(cloud):
    points = cloud.get('points', [])
    result = {
        'top_x_planes': [],
        'top_y_planes': [],
        'top_z_planes': [],
        'unique_x_count': 0,
        'unique_y_count': 0,
        'unique_z_count': 0,
    }
    if not points:
        return result
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    zs = [p[2] for p in points]
    result['top_x_planes'] = top_clusters(xs, PLANE_CLUSTER_TOL, 15)
    result['top_y_planes'] = top_clusters(ys, PLANE_CLUSTER_TOL, 15)
    result['top_z_planes'] = top_clusters(zs, PLANE_CLUSTER_TOL, 15)
    result['unique_x_count'] = len(cluster_values(xs, PLANE_CLUSTER_TOL))
    result['unique_y_count'] = len(cluster_values(ys, PLANE_CLUSTER_TOL))
    result['unique_z_count'] = len(cluster_values(zs, PLANE_CLUSTER_TOL))
    return result


def analyze_special_geometry(model):
    out = {}
    # Major instances by part.
    out['part25_instances'] = analyze_repeated_instances(model, 'Part-25')
    out['part27_instances'] = analyze_repeated_instances(model, 'Part-27')
    out['db_instances'] = analyze_repeated_instances(model, 'DB')
    out['db_jiao_instances'] = analyze_repeated_instances(model, 'DB-Jiao')

    # c-c/c-s-shell main bboxes.
    out['main_instances'] = {}
    for inst_name, inst in model['instances'].items():
        if inst_name in MAIN_INSTANCE_CANDIDATES or inst.get('part', '') in ('c-c', 'c-s-shell', 'GS_SHELL_PART_V23'):
            out['main_instances'][inst_name] = {
                'part': inst.get('part', ''),
                'bbox': inst.get('bbox_global'),
                'transform': inst.get('data', []),
            }

    # PBL cloud.
    clouds = element_cloud_for_assembly_elset(model, 'PBL')
    out['pbl_clouds'] = []
    for c in clouds:
        d = dict(c)
        d['plane_estimate'] = estimate_planes_from_cloud(c)
        d.pop('points', None)
        out['pbl_clouds'].append(d)

    # Shell section summary.
    out['shell_sections'] = model['shell_sections']

    return out

# ============================================================
# 4. Comparison helpers
# ============================================================

def find_files():
    paths = {}
    for name, fname in [('INITIAL_BUCKLE', INITIAL_BUCKLE_INP), ('INITIAL_EXP', INITIAL_EXP_INP)]:
        p = os.path.join(BASE_DIR, fname)
        if not os.path.isfile(p):
            raise RuntimeError('Required file not found: %s' % p)
        paths[name] = p

    v3_candidates = []
    for root, dirs, files in os.walk(BASE_DIR):
        for fn in files:
            if fn.lower() == V3_INP_NAME.lower():
                v3_candidates.append(os.path.join(root, fn))
    if not v3_candidates:
        raise RuntimeError('V3 input was not found recursively under BASE_DIR: %s' % V3_INP_NAME)
    v3_candidates.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    paths['V3_EXP'] = v3_candidates[0]
    return paths


def set_diff(a, b):
    sa = set(a)
    sb = set(b)
    return sorted(sa - sb), sorted(sb - sa), sorted(sa & sb)


def bbox_diff_text(bb1, bb2):
    if bb1 is None and bb2 is None:
        return 'both N/A'
    if bb1 is None or bb2 is None:
        return 'one N/A'
    keys = ['xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax', 'dx', 'dy', 'dz', 'cx', 'cy', 'cz']
    diffs = []
    for k in keys:
        d = bb2[k] - bb1[k]
        if abs(d) > DIFF_TOL:
            diffs.append('%s:%s' % (k, fmt_num(d)))
    return ', '.join(diffs) if diffs else 'same within tolerance'


def compare_models(a, b):
    comp = {
        'a': a['label'],
        'b': b['label'],
        'parts_only_in_a': [],
        'parts_only_in_b': [],
        'instances_only_in_a': [],
        'instances_only_in_b': [],
        'common_part_changes': [],
        'common_instance_bbox_changes': [],
        'keyword_count_changes': [],
        'pbl_changes': [],
    }

    only_a, only_b, common = set_diff(a['parts'].keys(), b['parts'].keys())
    comp['parts_only_in_a'] = only_a
    comp['parts_only_in_b'] = only_b
    for p in common:
        pa = a['parts'][p]
        pb = b['parts'][p]
        changes = []
        if pa['node_count'] != pb['node_count']:
            changes.append('nodes %d -> %d' % (pa['node_count'], pb['node_count']))
        if pa['element_count'] != pb['element_count']:
            changes.append('elements %d -> %d' % (pa['element_count'], pb['element_count']))
        bd = bbox_diff_text(pa['bbox_local'], pb['bbox_local'])
        if bd != 'same within tolerance':
            changes.append('bbox ' + bd)
        if changes:
            comp['common_part_changes'].append({'part': p, 'changes': changes})

    only_a, only_b, common = set_diff(a['instances'].keys(), b['instances'].keys())
    comp['instances_only_in_a'] = only_a
    comp['instances_only_in_b'] = only_b
    for inst_name in common:
        ia = a['instances'][inst_name]
        ib = b['instances'][inst_name]
        changes = []
        if ia.get('part', '') != ib.get('part', ''):
            changes.append('part %s -> %s' % (ia.get('part', ''), ib.get('part', '')))
        bd = bbox_diff_text(ia.get('bbox_global'), ib.get('bbox_global'))
        if bd != 'same within tolerance':
            changes.append('bbox ' + bd)
        if changes:
            comp['common_instance_bbox_changes'].append({'instance': inst_name, 'changes': changes})

    keys = sorted(set(a['keyword_counts'].keys()) | set(b['keyword_counts'].keys()))
    for k in keys:
        ca = a['keyword_counts'].get(k, 0)
        cb = b['keyword_counts'].get(k, 0)
        if ca != cb:
            comp['keyword_count_changes'].append({'keyword': k, 'a': ca, 'b': cb})

    # PBL clouds comparison by first cloud if present.
    pa = a['special_geometry'].get('pbl_clouds', [])
    pb = b['special_geometry'].get('pbl_clouds', [])
    if pa or pb:
        ca = pa[0] if pa else None
        cb = pb[0] if pb else None
        comp['pbl_changes'].append({
            'a_has_pbl': bool(ca),
            'b_has_pbl': bool(cb),
            'a_used_elements': ca.get('used_elements') if ca else None,
            'b_used_elements': cb.get('used_elements') if cb else None,
            'a_used_nodes': ca.get('used_nodes') if ca else None,
            'b_used_nodes': cb.get('used_nodes') if cb else None,
            'bbox_diff': bbox_diff_text(ca.get('bbox') if ca else None, cb.get('bbox') if cb else None),
        })

    return comp

# ============================================================
# 5. Report writers
# ============================================================

def csv_escape(x):
    if x is None:
        s = ''
    else:
        s = str(x)
    s = s.replace('"', '""')
    if ',' in s or '\n' in s or '"' in s:
        return '"' + s + '"'
    return s


def write_csv(path, header, rows):
    with open(path, 'w') as f:
        f.write(','.join([csv_escape(h) for h in header]) + '\n')
        for row in rows:
            f.write(','.join([csv_escape(row.get(h, '')) for h in header]) + '\n')


def model_summary_table(models):
    rows = []
    for m in models:
        rows.append({
            'model': m['label'],
            'file': m['file_name'],
            'parts': len(m['parts']),
            'instances': len(m['instances']),
            'nodes_in_parts': sum(p['node_count'] for p in m['parts'].values()),
            'elements_in_parts': sum(p['element_count'] for p in m['parts'].values()),
            'assembly_nodes': len(m['assembly_nodes']),
            'ties': len(m['ties']),
            'contact_pairs': len(m['contact_pairs']),
            'surfaces': len(m['surfaces']),
            'materials': len(m['materials']),
            'shell_sections': len(m['shell_sections']),
            'steps': '; '.join([s.get('procedure', '') or s.get('header', '') for s in m['steps']]),
        })
    return rows


def instance_rows(models):
    rows = []
    for m in models:
        for inst_name, inst in sorted(m['instances'].items()):
            bb = inst.get('bbox_global')
            trans = inst['data'][0] if len(inst.get('data', [])) >= 1 else []
            rot = inst['data'][1] if len(inst.get('data', [])) >= 2 else []
            rows.append({
                'model': m['label'],
                'instance': inst_name,
                'part': inst.get('part', ''),
                'translation': trans,
                'rotation': rot,
                'xmin': fmt_num(bb['xmin']) if bb else '',
                'xmax': fmt_num(bb['xmax']) if bb else '',
                'ymin': fmt_num(bb['ymin']) if bb else '',
                'ymax': fmt_num(bb['ymax']) if bb else '',
                'zmin': fmt_num(bb['zmin']) if bb else '',
                'zmax': fmt_num(bb['zmax']) if bb else '',
                'dx': fmt_num(bb['dx']) if bb else '',
                'dy': fmt_num(bb['dy']) if bb else '',
                'dz': fmt_num(bb['dz']) if bb else '',
                'cx': fmt_num(bb['cx']) if bb else '',
                'cy': fmt_num(bb['cy']) if bb else '',
                'cz': fmt_num(bb['cz']) if bb else '',
            })
    return rows


def part_rows(models):
    rows = []
    for m in models:
        for part_name, p in sorted(m['parts'].items()):
            bb = p.get('bbox_local')
            rows.append({
                'model': m['label'],
                'part': part_name,
                'nodes': p['node_count'],
                'elements': p['element_count'],
                'element_types': p.get('element_type_counts', {}),
                'elsets': len(p.get('elsets', {})),
                'nsets': len(p.get('nsets', {})),
                'xmin': fmt_num(bb['xmin']) if bb else '',
                'xmax': fmt_num(bb['xmax']) if bb else '',
                'ymin': fmt_num(bb['ymin']) if bb else '',
                'ymax': fmt_num(bb['ymax']) if bb else '',
                'zmin': fmt_num(bb['zmin']) if bb else '',
                'zmax': fmt_num(bb['zmax']) if bb else '',
                'dx': fmt_num(bb['dx']) if bb else '',
                'dy': fmt_num(bb['dy']) if bb else '',
                'dz': fmt_num(bb['dz']) if bb else '',
            })
    return rows


def append_table(lines, title, rows, cols):
    lines.append('\n' + title)
    lines.append('-' * len(title))
    if not rows:
        lines.append('  None')
        return
    widths = {}
    for c in cols:
        widths[c] = max(len(c), max(len(str(r.get(c, ''))) for r in rows))
    header = ' | '.join(c.ljust(widths[c]) for c in cols)
    lines.append(header)
    lines.append('-' * len(header))
    for r in rows:
        lines.append(' | '.join(str(r.get(c, '')).ljust(widths[c]) for c in cols))


def format_plane_clusters(clusters):
    if not clusters:
        return 'N/A'
    parts = []
    for c in clusters:
        parts.append('%s(n=%d)' % (fmt_num(c['value']), c['count']))
    return ', '.join(parts)


def write_report(models, comparisons, report_path):
    lines = []
    lines.append('=' * 100)
    lines.append('UCFT INP GEOMETRY / ORIENTATION / V3 DIFFERENCE AUDIT')
    lines.append('=' * 100)
    lines.append('BASE_DIR: %s' % BASE_DIR)
    lines.append('Generated: %s' % datetime.datetime.now().isoformat())
    lines.append('This is a read-only report. No model file is modified or submitted.')

    lines.append('\nFILES')
    lines.append('-' * 100)
    for m in models:
        lines.append('%s:' % m['label'])
        lines.append('  path   = %s' % m['path'])
        lines.append('  sha256 = %s' % m['sha256'])
        lines.append('  bytes  = %d' % m['size_bytes'])

    append_table(
        lines,
        'GLOBAL MODEL INVENTORY',
        model_summary_table(models),
        ['model', 'parts', 'instances', 'nodes_in_parts', 'elements_in_parts', 'assembly_nodes', 'ties', 'contact_pairs', 'surfaces', 'shell_sections', 'steps']
    )

    for m in models:
        lines.append('\n' + '=' * 100)
        lines.append('MODEL: %s' % m['label'])
        lines.append('=' * 100)

        rows = []
        for part_name in SPECIAL_PART_NAMES:
            if part_name in m['parts']:
                p = m['parts'][part_name]
                rows.append({
                    'part': part_name,
                    'nodes': p['node_count'],
                    'elements': p['element_count'],
                    'types': p.get('element_type_counts', {}),
                    'bbox': bbox_to_text(p.get('bbox_local')),
                })
        append_table(lines, 'SPECIAL PARTS', rows, ['part', 'nodes', 'elements', 'types', 'bbox'])

        rows = []
        for inst_name, info in sorted(m['special_geometry']['main_instances'].items()):
            rows.append({
                'instance': inst_name,
                'part': info['part'],
                'transform': info['transform'],
                'bbox_global': bbox_to_text(info['bbox']),
            })
        append_table(lines, 'MAIN INSTANCE GLOBAL GEOMETRY', rows, ['instance', 'part', 'transform', 'bbox_global'])

        rows = []
        for item in m['special_geometry']['part25_instances']:
            rows.append({
                'instance': item['instance'], 'cx': fmt_num(item['center_x']),
                'cy': fmt_num(item['center_y']), 'cz': fmt_num(item['center_z']),
                'bbox': bbox_to_text(item['bbox']), 'rot': item['rotation']
            })
        append_table(lines, 'PART-25 REPEATED INSTANCES', rows, ['instance', 'cx', 'cy', 'cz', 'bbox', 'rot'])

        rows = []
        for item in m['special_geometry']['part27_instances']:
            rows.append({
                'instance': item['instance'], 'cx': fmt_num(item['center_x']),
                'cy': fmt_num(item['center_y']), 'cz': fmt_num(item['center_z']),
                'bbox': bbox_to_text(item['bbox']), 'rot': item['rotation']
            })
        append_table(lines, 'PART-27 REPEATED INSTANCES', rows, ['instance', 'cx', 'cy', 'cz', 'bbox', 'rot'])

        rows = []
        for item in m['special_geometry']['db_instances'] + m['special_geometry']['db_jiao_instances']:
            rows.append({
                'instance': item['instance'], 'part': item['part'],
                'cx': fmt_num(item['center_x']), 'cy': fmt_num(item['center_y']), 'cz': fmt_num(item['center_z']),
                'bbox': bbox_to_text(item['bbox']), 'rot': item['rotation']
            })
        append_table(lines, 'DB / DB-JIAO INSTANCES', rows, ['instance', 'part', 'cx', 'cy', 'cz', 'bbox', 'rot'])

        lines.append('\nPBL / INTERNAL STEEL-SHELL ELSET GEOMETRY')
        lines.append('-' * 100)
        pbls = m['special_geometry'].get('pbl_clouds', [])
        if not pbls:
            lines.append('  No assembly-level PBL elset found.')
        for pbl in pbls:
            pe = pbl.get('plane_estimate', {})
            lines.append('  elset=PBL instance=%s part=%s' % (pbl.get('instance'), pbl.get('part')))
            lines.append('    requested element labels = %s' % pbl.get('requested_labels'))
            lines.append('    matched elements         = %s' % pbl.get('used_elements'))
            lines.append('    used nodes               = %s' % pbl.get('used_nodes'))
            lines.append('    global bbox              = %s' % bbox_to_text(pbl.get('bbox')))
            lines.append('    unique coordinate planes = x:%s y:%s z:%s' % (
                pe.get('unique_x_count'), pe.get('unique_y_count'), pe.get('unique_z_count')))
            lines.append('    top x planes             = %s' % format_plane_clusters(pe.get('top_x_planes', [])))
            lines.append('    top y planes             = %s' % format_plane_clusters(pe.get('top_y_planes', [])))
            lines.append('    top z planes             = %s' % format_plane_clusters(pe.get('top_z_planes', [])))

        append_table(lines, 'SHELL SECTIONS', m['shell_sections'], ['elset', 'material', 'orientation', 'offset', 'thickness'])

    lines.append('\n' + '=' * 100)
    lines.append('COMPARISONS')
    lines.append('=' * 100)
    for comp in comparisons:
        lines.append('\n%s  ->  %s' % (comp['a'], comp['b']))
        lines.append('-' * 100)
        lines.append('Parts only in %s: %s' % (comp['a'], comp['parts_only_in_a']))
        lines.append('Parts only in %s: %s' % (comp['b'], comp['parts_only_in_b']))
        lines.append('Instances only in %s: %s' % (comp['a'], comp['instances_only_in_a']))
        lines.append('Instances only in %s: %s' % (comp['b'], comp['instances_only_in_b']))
        lines.append('\nCommon part changes:')
        if comp['common_part_changes']:
            for c in comp['common_part_changes']:
                lines.append('  %s: %s' % (c['part'], '; '.join(c['changes'])))
        else:
            lines.append('  None')
        lines.append('\nCommon instance bbox/part changes:')
        if comp['common_instance_bbox_changes']:
            for c in comp['common_instance_bbox_changes']:
                lines.append('  %s: %s' % (c['instance'], '; '.join(c['changes'])))
        else:
            lines.append('  None')
        lines.append('\nPBL changes:')
        if comp['pbl_changes']:
            for c in comp['pbl_changes']:
                lines.append('  %s' % c)
        else:
            lines.append('  None')
        lines.append('\nKeyword count changes:')
        for c in comp['keyword_count_changes']:
            if c['keyword'] in ('*PART', '*INSTANCE', '*NODE', '*ELEMENT', '*NSET', '*ELSET', '*SURFACE', '*TIE', '*CONTACT PAIR', '*STEP', '*DYNAMIC', '*BUCKLE', '*STATIC', '*SHELL SECTION', '*SOLID SECTION', '*MATERIAL'):
                lines.append('  %s: %s -> %s' % (c['keyword'], c['a'], c['b']))

    lines.append('\n' + '=' * 100)
    lines.append('INTERPRETATION NOTES')
    lines.append('=' * 100)
    lines.append('1. The audit is based on INP geometry: part-local nodes/elements and assembly instance transforms.')
    lines.append('2. Instance rotations are interpreted from Abaqus CAE-generated instance data lines: translation first, then optional rotation about the specified global axis.')
    lines.append('3. The PBL audit is based on assembly-level elset=PBL and the transformed node cloud of the referenced c-s-shell elements.')
    lines.append('4. Differences in DB/DB-Jiao indicate knife-hinge and pad modelling differences; differences in c-s-shell/PBL indicate steel-shell/PBL mesh or internal stiffener definition differences.')
    lines.append('5. This script does not decide which model is mechanically correct; it identifies exact geometry/orientation differences for later parametric modelling.')

    write_text(report_path, '\n'.join(lines) + '\n')

# ============================================================
# 6. JSON cleanup
# ============================================================

def json_slim_model(m):
    # Remove heavy raw node/element dictionaries but keep counts, bboxes and special geometry.
    out = {
        'label': m['label'],
        'path': m['path'],
        'file_name': m['file_name'],
        'sha256': m['sha256'],
        'size_bytes': m['size_bytes'],
        'raw_line_count': m['raw_line_count'],
        'keyword_counts': m['keyword_counts'],
        'parts': {},
        'instances': {},
        'assembly_nodes_count': len(m['assembly_nodes']),
        'assembly_nsets_count': len(m['assembly_nsets']),
        'assembly_elsets_count': len(m['assembly_elsets']),
        'surfaces_count': len(m['surfaces']),
        'ties_count': len(m['ties']),
        'contact_pairs_count': len(m['contact_pairs']),
        'materials': m['materials'],
        'shell_sections': m['shell_sections'],
        'solid_sections_count': len(m['solid_sections']),
        'orientations': m['orientations'],
        'steps': m['steps'],
        'special_geometry': m['special_geometry'],
    }
    for pn, p in m['parts'].items():
        out['parts'][pn] = {
            'node_count': p['node_count'],
            'element_count': p['element_count'],
            'element_type_counts': p.get('element_type_counts', {}),
            'bbox_local': p.get('bbox_local'),
            'nsets_count': len(p.get('nsets', {})),
            'elsets_count': len(p.get('elsets', {})),
            'special_elset_counts': dict((k, len(v)) for k, v in p.get('elsets', {}).items() if k in SPECIAL_ELSETS),
        }
    for iname, inst in m['instances'].items():
        out['instances'][iname] = {
            'part': inst.get('part', ''),
            'data': inst.get('data', []),
            'bbox_global': inst.get('bbox_global'),
        }
    return out

# ============================================================
# 7. Main
# ============================================================

def main():
    if not os.path.isdir(BASE_DIR):
        raise RuntimeError('BASE_DIR does not exist: %s' % BASE_DIR)
    os.chdir(BASE_DIR)

    paths = find_files()
    labels = ['INITIAL_BUCKLE', 'INITIAL_EXP', 'V3_EXP']
    models = []
    for label in labels:
        print('Parsing %s: %s' % (label, paths[label]))
        models.append(parse_inp(paths[label], label))

    comparisons = [
        compare_models(models[0], models[1]),
        compare_models(models[1], models[2]),
        compare_models(models[0], models[2]),
    ]

    stamp = now_stamp()
    report_path = os.path.join(BASE_DIR, 'UCFT_GEOMETRY_AUDIT_%s.txt' % stamp)
    instance_csv = os.path.join(BASE_DIR, 'UCFT_GEOMETRY_AUDIT_%s_instances.csv' % stamp)
    part_csv = os.path.join(BASE_DIR, 'UCFT_GEOMETRY_AUDIT_%s_parts.csv' % stamp)
    json_path = os.path.join(BASE_DIR, 'UCFT_GEOMETRY_AUDIT_%s.json' % stamp)

    write_report(models, comparisons, report_path)

    write_csv(instance_csv,
              ['model', 'instance', 'part', 'translation', 'rotation', 'xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax', 'dx', 'dy', 'dz', 'cx', 'cy', 'cz'],
              instance_rows(models))
    write_csv(part_csv,
              ['model', 'part', 'nodes', 'elements', 'element_types', 'elsets', 'nsets', 'xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax', 'dx', 'dy', 'dz'],
              part_rows(models))

    json_obj = {
        'base_dir': BASE_DIR,
        'generated': datetime.datetime.now().isoformat(),
        'models': [json_slim_model(m) for m in models],
        'comparisons': comparisons,
    }
    with open(json_path, 'w') as f:
        json.dump(json_obj, f, indent=2, sort_keys=True)

    print('=' * 100)
    print('UCFT geometry audit completed.')
    print('Report : %s' % report_path)
    print('CSV 1  : %s' % instance_csv)
    print('CSV 2  : %s' % part_csv)
    print('JSON   : %s' % json_path)
    print('No model file was modified. No subdirectory was created.')
    print('=' * 100)


try:
    main()
except Exception as exc:
    print('')
    print('=' * 100)
    print('SCRIPT STOPPED: %s' % exc)
    print(traceback.format_exc())
    print('No model file was modified.')
    print('=' * 100)
    raise

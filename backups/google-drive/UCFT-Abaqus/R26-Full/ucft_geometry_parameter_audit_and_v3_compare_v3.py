# -*- coding: mbcs -*-
"""
ucft_geometry_parameter_audit_and_v3_compare_v2.py

Read-only geometry/keyword audit for UCFT initial hinge/pad models and verified
EXP-v3 model.

This script does NOT modify any INP/CAE/ODB file, does NOT submit any job, and
does NOT create subdirectories.

It recursively searches under:
    C:\03SCI\abaqus-UCFT test

for:
    1. Buckle-Test-T120-0707.inp
    2. Buckle-Test-T120-0707-EXP.inp
    3. Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp

If multiple files with the same name are found, the newest modified file is used.

Outputs are written directly under:
    C:\03SCI\abaqus-UCFT test
"""

from __future__ import print_function

import os
import re
import json
import csv
import math
import datetime
import traceback

try:
    import __builtin__ as _bi
except ImportError:
    import builtins as _bi


# ============================================================
# 0. User settings
# ============================================================

ROOT_DIR = r'C:\03SCI\abaqus-UCFT test'

REQUIRED_FILES = {
    'INITIAL_BUCKLE': 'Buckle-Test-T120-0707.inp',
    'INITIAL_EXP': 'Buckle-Test-T120-0707-EXP.inp',
    'V3_EXP': 'Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp',
}

# Optional: fill one or more absolute paths here if you want to override search.
# Example:
# MANUAL_PATHS = {
#     'INITIAL_BUCKLE': r'C:\...\Buckle-Test-T120-0707.inp',
# }
MANUAL_PATHS = {}

# Coordinate clustering tolerance, mm.
COORD_CLUSTER_TOL = 1.0e-6

# Output basename.
OUTPUT_PREFIX = 'UCFT_GEOMETRY_AUDIT'


# ============================================================
# 1. Basic helpers
# ============================================================

def now_stamp():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S')


def safe_open_text(path):
    try:
        with open(path, 'r') as f:
            return f.readlines()
    except UnicodeDecodeError:
        with open(path, 'r', encoding='latin-1') as f:
            return f.readlines()


def norm_line(line):
    return line.strip().lower().replace(' ', '')


def is_keyword(line):
    return line.lstrip().startswith('*') and not line.lstrip().startswith('**')


def keyword_name(line):
    s = line.lstrip()
    if not s.startswith('*') or s.startswith('**'):
        return ''
    return s.split(',', 1)[0].strip().upper()


def starts_keyword(line, keyword):
    return norm_line(line).startswith(keyword.lower().replace(' ', ''))


def parse_params(line):
    params = {}
    if ',' not in line:
        return params
    tail = line.split(',', 1)[1]
    for item in tail.split(','):
        item = item.strip()
        if not item:
            continue
        if '=' in item:
            k, v = item.split('=', 1)
            params[k.strip().lower()] = v.strip()
        else:
            params[item.strip().lower()] = True
    return params


def count_keyword(lines, keyword):
    key = keyword.upper()
    n = 0
    for line in lines:
        if keyword_name(line) == key:
            n += 1
    return n


def count_text(lines, text):
    return ''.join(lines).lower().count(text.lower())


def find_all_inp_under_root():
    found = []
    if not os.path.isdir(ROOT_DIR):
        return found
    for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
        for fn in filenames:
            if fn.lower().endswith('.inp'):
                path = os.path.join(dirpath, fn)
                try:
                    mtime = os.path.getmtime(path)
                    size = os.path.getsize(path)
                except Exception:
                    mtime = 0
                    size = 0
                found.append((fn, path, mtime, size))
    found.sort(key=lambda x: (x[0].lower(), -x[2]))
    return found


def find_file_by_name(file_name):
    target = file_name.lower()

    candidates = []
    for fn, path, mtime, size in find_all_inp_under_root():
        if fn.lower() == target:
            candidates.append((path, mtime, size))

    if not candidates:
        return None, []

    candidates.sort(key=lambda x: x[1], reverse=True)
    return candidates[0][0], candidates


def find_files():
    paths = {}
    debug = []

    for label, filename in REQUIRED_FILES.items():
        if label in MANUAL_PATHS and MANUAL_PATHS[label]:
            path = MANUAL_PATHS[label]
            if not os.path.isfile(path):
                raise RuntimeError(
                    'Manual path for %s does not exist:\n%s'
                    % (label, path)
                )
            paths[label] = path
            debug.append('%s = %s [manual]' % (label, path))
            continue

        path, candidates = find_file_by_name(filename)
        if path is None:
            all_inp = find_all_inp_under_root()
            msg = []
            msg.append('Required file not found by recursive search.')
            msg.append('Label: %s' % label)
            msg.append('Required file name: %s' % filename)
            msg.append('Search root: %s' % ROOT_DIR)
            msg.append('')
            msg.append('All .inp files found under search root:')
            if not all_inp:
                msg.append('  <none>')
            else:
                for fn, p, mt, size in all_inp[:300]:
                    msg.append('  %s | %.3f MB | %s' % (p, size / 1024.0 / 1024.0, datetime.datetime.fromtimestamp(mt)))
                if len(all_inp) > 300:
                    msg.append('  ... %d more omitted' % (len(all_inp) - 300))
            raise RuntimeError('\n'.join(msg))

        paths[label] = path
        if len(candidates) == 1:
            debug.append('%s = %s [found]' % (label, path))
        else:
            debug.append('%s = %s [newest of %d same-name files]' % (label, path, len(candidates)))

    return paths, debug


def first_keyword_index(lines, keyword):
    for i, line in enumerate(lines):
        if starts_keyword(line, keyword):
            return i
    return None


def next_data_lines(lines, start):
    data = []
    i = start + 1
    while i < len(lines):
        if is_keyword(lines[i]):
            break
        s = lines[i].strip()
        if s and not s.startswith('**'):
            data.append(s)
        i += 1
    return data


def floats_from_line(line):
    vals = []
    for item in line.split(','):
        item = item.strip()
        if not item:
            continue
        try:
            vals.append(float(item))
        except Exception:
            pass
    return vals


def parse_node_block(lines, start_index):
    params = parse_params(lines[start_index])
    nset = params.get('nset', '')
    instance = params.get('instance', '')
    labels = []
    i = start_index + 1
    while i < len(lines) and not is_keyword(lines[i]):
        s = lines[i].strip()
        if s and not s.startswith('**'):
            for item in s.split(','):
                item = item.strip()
                if not item:
                    continue
                try:
                    labels.append(int(float(item)))
                except Exception:
                    pass
        i += 1
    return nset, instance, labels, i


def parse_elset_block(lines, start_index):
    params = parse_params(lines[start_index])
    name = params.get('elset', '')
    instance = params.get('instance', '')
    generate = 'generate' in params
    labels = []
    i = start_index + 1
    while i < len(lines) and not is_keyword(lines[i]):
        s = lines[i].strip()
        if s and not s.startswith('**'):
            raw = [x.strip() for x in s.split(',') if x.strip()]
            if generate and len(raw) >= 3:
                try:
                    a = int(float(raw[0]))
                    b = int(float(raw[1]))
                    c = int(float(raw[2]))
                    labels.extend(list(range(a, b + 1, c)))
                except Exception:
                    pass
            else:
                for item in raw:
                    try:
                        labels.append(int(float(item)))
                    except Exception:
                        pass
        i += 1
    return name, instance, labels, i


def parse_nodes_in_part(lines, start, end):
    nodes = {}
    i = start
    while i < end:
        if starts_keyword(lines[i], '*Node'):
            i += 1
            while i < end and not is_keyword(lines[i]):
                s = lines[i].strip()
                if s and not s.startswith('**'):
                    vals = [x.strip() for x in s.split(',') if x.strip()]
                    if len(vals) >= 4:
                        try:
                            label = int(float(vals[0]))
                            coords = (float(vals[1]), float(vals[2]), float(vals[3]))
                            nodes[label] = coords
                        except Exception:
                            pass
                i += 1
        else:
            i += 1
    return nodes


def parse_elements_in_part(lines, start, end):
    elements = {}
    elem_types = {}
    i = start
    while i < end:
        if starts_keyword(lines[i], '*Element'):
            params = parse_params(lines[i])
            etype = params.get('type', '')
            i += 1
            while i < end and not is_keyword(lines[i]):
                s = lines[i].strip()
                if s and not s.startswith('**'):
                    vals = [x.strip() for x in s.split(',') if x.strip()]
                    if len(vals) >= 2:
                        try:
                            label = int(float(vals[0]))
                            conn = []
                            for v in vals[1:]:
                                try:
                                    conn.append(int(float(v)))
                                except Exception:
                                    pass
                            elements[label] = conn
                            elem_types[label] = etype
                        except Exception:
                            pass
                i += 1
        else:
            i += 1
    return elements, elem_types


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


def rotate_point_about_axis(p, point, axis, angle_deg):
    # Abaqus instance rotation uses a point, direction vector, and angle.
    x, y, z = p
    px, py, pz = point
    ax, ay, az = axis

    vx, vy, vz = x - px, y - py, z - pz
    norm = math.sqrt(ax * ax + ay * ay + az * az)

    if norm == 0:
        return p

    ux, uy, uz = ax / norm, ay / norm, az / norm
    th = math.radians(angle_deg)
    c = math.cos(th)
    s = math.sin(th)

    dot = ux * vx + uy * vy + uz * vz
    cx = uy * vz - uz * vy
    cy = uz * vx - ux * vz
    cz = ux * vy - uy * vx

    rx = vx * c + cx * s + ux * dot * (1 - c)
    ry = vy * c + cy * s + uy * dot * (1 - c)
    rz = vz * c + cz * s + uz * dot * (1 - c)

    return (rx + px, ry + py, rz + pz)


def transform_point(p, instance):
    q = p
    for rot in instance.get('rotations', []):
        q = rotate_point_about_axis(q, rot['point'], rot['axis'], rot['angle'])
    tr = instance.get('translation', (0.0, 0.0, 0.0))
    return (q[0] + tr[0], q[1] + tr[1], q[2] + tr[2])


def cluster_values(values, tol):
    if not values:
        return []
    vals = sorted(values)
    clusters = []
    current = [vals[0]]
    for v in vals[1:]:
        if abs(v - current[-1]) <= tol:
            current.append(v)
        else:
            clusters.append(sum(current) / len(current))
            current = [v]
    clusters.append(sum(current) / len(current))
    return clusters


def limited_values(values, n=30):
    vals = sorted(values)
    if len(vals) <= n:
        return vals
    return vals[:n//2] + ['...'] + vals[-n//2:]


# ============================================================
# 2. INP parser
# ============================================================

def parse_inp(path):
    lines = safe_open_text(path)

    result = {
        'path': path,
        'file_name': os.path.basename(path),
        'keyword_counts': {},
        'parts': {},
        'instances': {},
        'assembly_elsets': {},
        'assembly_nsets': {},
        'procedures': [],
        'raw_counts': {},
        'pbl': {},
        'db_instances': [],
        'part25_instances': [],
        'part27_instances': [],
    }

    # Keyword counts
    for key in [
        '*Part', '*End Part', '*Instance', '*End Instance', '*Node', '*Element',
        '*Nset', '*Elset', '*Surface', '*Tie', '*Contact Pair',
        '*Buckle', '*Dynamic', '*Static', '*Static, Riks', '*Imperfection',
        '*Embedded Element', '*Coupling', '*Shell Section', '*Solid Section',
    ]:
        result['keyword_counts'][key] = count_keyword(lines, key)

    if count_keyword(lines, '*Buckle'):
        result['procedures'].append('BUCKLE')
    if count_keyword(lines, '*Dynamic'):
        result['procedures'].append('DYNAMIC')
    if count_keyword(lines, '*Static'):
        result['procedures'].append('STATIC')

    # Parse parts
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Part'):
            params = parse_params(lines[i])
            part_name = params.get('name', '')
            start = i + 1
            j = start
            while j < len(lines) and not starts_keyword(lines[j], '*End Part'):
                j += 1
            if not part_name:
                part_name = 'UNKNOWN_PART_%d' % i

            nodes = parse_nodes_in_part(lines, start, j)
            elements, elem_types = parse_elements_in_part(lines, start, j)

            part = {
                'name': part_name,
                'nodes': nodes,
                'elements': elements,
                'element_types': elem_types,
                'node_count': len(nodes),
                'element_count': len(elements),
                'bbox_local': bbox_from_points(list(nodes.values())),
                'elsets': {},
                'nsets': {},
            }

            k = start
            while k < j:
                if starts_keyword(lines[k], '*Elset'):
                    name, inst, labels, next_k = parse_elset_block(lines, k)
                    if name:
                        part['elsets'][name] = labels
                    k = next_k
                elif starts_keyword(lines[k], '*Nset'):
                    name, inst, labels, next_k = parse_node_block(lines, k)
                    if name:
                        part['nsets'][name] = labels
                    k = next_k
                else:
                    k += 1

            result['parts'][part_name] = part
            i = j + 1
        else:
            i += 1

    # Parse instances
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Instance'):
            params = parse_params(lines[i])
            inst_name = params.get('name', '')
            part_name = params.get('part', '')
            if not inst_name:
                inst_name = 'UNKNOWN_INSTANCE_%d' % i

            j = i + 1
            data_lines = []
            while j < len(lines) and not starts_keyword(lines[j], '*End Instance'):
                if not is_keyword(lines[j]):
                    s = lines[j].strip()
                    if s and not s.startswith('**'):
                        data_lines.append(s)
                j += 1

            translation = (0.0, 0.0, 0.0)
            rotations = []

            if data_lines:
                vals = floats_from_line(data_lines[0])
                if len(vals) >= 3:
                    translation = (vals[0], vals[1], vals[2])

            for dline in data_lines[1:]:
                vals = floats_from_line(dline)
                if len(vals) >= 7:
                    rotations.append({
                        'point': (vals[0], vals[1], vals[2]),
                        'axis': (vals[3], vals[4], vals[5]),
                        'angle': vals[6],
                    })

            inst = {
                'name': inst_name,
                'part': part_name,
                'translation': translation,
                'rotations': rotations,
                'bbox_global': None,
                'center_global': None,
            }

            if part_name in result['parts']:
                pts = []
                for p in result['parts'][part_name]['nodes'].values():
                    pts.append(transform_point(p, inst))
                bbox = bbox_from_points(pts)
                inst['bbox_global'] = bbox
                if bbox:
                    inst['center_global'] = (bbox['cx'], bbox['cy'], bbox['cz'])

            result['instances'][inst_name] = inst
            i = j + 1
        else:
            i += 1

    # Assembly-level elsets/nsets
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Elset'):
            name, inst, labels, next_i = parse_elset_block(lines, i)
            if name and inst:
                result['assembly_elsets'].setdefault(name, []).append({
                    'instance': inst,
                    'labels': labels,
                })
            i = next_i
        elif starts_keyword(lines[i], '*Nset'):
            name, inst, labels, next_i = parse_node_block(lines, i)
            if name and inst:
                result['assembly_nsets'].setdefault(name, []).append({
                    'instance': inst,
                    'labels': labels,
                })
            i = next_i
        else:
            i += 1

    # Instance categories
    for name, inst in result['instances'].items():
        part_lower = inst['part'].lower()
        name_lower = name.lower()

        if part_lower in ('db', 'db-jiao') or name_lower.startswith('db'):
            result['db_instances'].append(name)

        if part_lower == 'part-25':
            result['part25_instances'].append(name)

        if part_lower == 'part-27':
            result['part27_instances'].append(name)

    # PBL elset/global bbox
    pbl_records = []
    for ename, records in result['assembly_elsets'].items():
        if ename.lower() == 'pbl':
            pbl_records.extend(records)

    pbl_points = []
    pbl_element_count = 0
    pbl_node_labels = set()

    for rec in pbl_records:
        inst_name = rec['instance']
        labels = rec['labels']
        if inst_name not in result['instances']:
            continue
        inst = result['instances'][inst_name]
        part_name = inst['part']
        if part_name not in result['parts']:
            continue
        part = result['parts'][part_name]

        for elabel in labels:
            if elabel not in part['elements']:
                continue
            pbl_element_count += 1
            for nlabel in part['elements'][elabel]:
                if nlabel in part['nodes']:
                    pbl_node_labels.add((inst_name, nlabel))
                    pbl_points.append(transform_point(part['nodes'][nlabel], inst))

    pbl_bbox = bbox_from_points(pbl_points)
    result['pbl'] = {
        'assembly_records': len(pbl_records),
        'matched_element_count': pbl_element_count,
        'used_node_count': len(pbl_node_labels),
        'bbox_global': pbl_bbox,
        'x_planes': limited_values(cluster_values([p[0] for p in pbl_points], COORD_CLUSTER_TOL), 50),
        'y_planes': limited_values(cluster_values([p[1] for p in pbl_points], COORD_CLUSTER_TOL), 50),
        'z_planes': limited_values(cluster_values([p[2] for p in pbl_points], COORD_CLUSTER_TOL), 50),
    }

    result['raw_counts'] = {
        'parts': len(result['parts']),
        'instances': len(result['instances']),
        'ties': count_keyword(lines, '*Tie'),
        'contact_pairs': count_keyword(lines, '*Contact Pair'),
        'surfaces': count_keyword(lines, '*Surface'),
        'shell_sections': count_keyword(lines, '*Shell Section'),
        'solid_sections': count_keyword(lines, '*Solid Section'),
        'embedded': count_keyword(lines, '*Embedded Element'),
        'coupling': count_keyword(lines, '*Coupling'),
        'imperfection': count_keyword(lines, '*Imperfection'),
    }

    return result


def to_jsonable(obj):
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, set):
        return sorted([to_jsonable(v) for v in obj])
    return obj


def write_csv_instances(path, parsed_map):
    with open(path, 'wb') as f:
        w = csv.writer(f)
        w.writerow([
            'model', 'instance', 'part',
            'tx', 'ty', 'tz',
            'rotation_count',
            'cx', 'cy', 'cz',
            'xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax',
            'dx', 'dy', 'dz',
        ])

        for label, parsed in parsed_map.items():
            for name, inst in sorted(parsed['instances'].items()):
                bbox = inst.get('bbox_global') or {}
                center = inst.get('center_global') or ('', '', '')
                tr = inst.get('translation') or ('', '', '')
                w.writerow([
                    label, name, inst.get('part', ''),
                    tr[0], tr[1], tr[2],
                    len(inst.get('rotations', [])),
                    center[0], center[1], center[2],
                    bbox.get('xmin', ''), bbox.get('xmax', ''),
                    bbox.get('ymin', ''), bbox.get('ymax', ''),
                    bbox.get('zmin', ''), bbox.get('zmax', ''),
                    bbox.get('dx', ''), bbox.get('dy', ''), bbox.get('dz', ''),
                ])


def write_csv_parts(path, parsed_map):
    with open(path, 'wb') as f:
        w = csv.writer(f)
        w.writerow([
            'model', 'part', 'node_count', 'element_count',
            'xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax',
            'dx', 'dy', 'dz',
            'elset_names', 'nset_names',
        ])

        for label, parsed in parsed_map.items():
            for pname, part in sorted(parsed['parts'].items()):
                bbox = part.get('bbox_local') or {}
                w.writerow([
                    label, pname, part['node_count'], part['element_count'],
                    bbox.get('xmin', ''), bbox.get('xmax', ''),
                    bbox.get('ymin', ''), bbox.get('ymax', ''),
                    bbox.get('zmin', ''), bbox.get('zmax', ''),
                    bbox.get('dx', ''), bbox.get('dy', ''), bbox.get('dz', ''),
                    ';'.join(sorted(part.get('elsets', {}).keys())),
                    ';'.join(sorted(part.get('nsets', {}).keys())),
                ])


def write_text_report(path, parsed_map, find_debug):
    lines = []
    lines.append('UCFT geometry parameter audit and v3 comparison\n')
    lines.append('=' * 100 + '\n')
    lines.append('Search root: %s\n' % ROOT_DIR)
    lines.append('\nResolved files\n')
    lines.append('-' * 100 + '\n')
    for item in find_debug:
        lines.append(item + '\n')

    lines.append('\nModel summary\n')
    lines.append('-' * 100 + '\n')
    for label, p in parsed_map.items():
        lines.append('%s\n' % label)
        lines.append('  file: %s\n' % p['path'])
        lines.append('  procedure: %s\n' % (', '.join(p['procedures']) if p['procedures'] else 'UNKNOWN'))
        rc = p['raw_counts']
        lines.append('  parts=%d, instances=%d, ties=%d, contact_pairs=%d, surfaces=%d\n'
                     % (rc['parts'], rc['instances'], rc['ties'], rc['contact_pairs'], rc['surfaces']))
        lines.append('  shell_sections=%d, solid_sections=%d, embedded=%d, coupling=%d, imperfection=%d\n'
                     % (rc['shell_sections'], rc['solid_sections'], rc['embedded'], rc['coupling'], rc['imperfection']))
        lines.append('  DB/DB-Jiao instances=%d: %s\n' % (len(p['db_instances']), ', '.join(p['db_instances'])))
        lines.append('  Part-25 instances=%d: %s\n' % (len(p['part25_instances']), ', '.join(p['part25_instances'])))
        lines.append('  Part-27 instances=%d: %s\n' % (len(p['part27_instances']), ', '.join(p['part27_instances'])))
        lines.append('  PBL records=%d, PBL matched elements=%d, PBL used nodes=%d\n'
                     % (p['pbl']['assembly_records'], p['pbl']['matched_element_count'], p['pbl']['used_node_count']))
        lines.append('  PBL bbox=%s\n' % str(p['pbl']['bbox_global']))
        lines.append('\n')

    labels = list(parsed_map.keys())
    if 'INITIAL_EXP' in parsed_map and 'V3_EXP' in parsed_map:
        a = parsed_map['INITIAL_EXP']
        b = parsed_map['V3_EXP']
        lines.append('\nINITIAL_EXP -> V3_EXP key differences\n')
        lines.append('-' * 100 + '\n')
        lines.append('parts: %d -> %d\n' % (a['raw_counts']['parts'], b['raw_counts']['parts']))
        lines.append('instances: %d -> %d\n' % (a['raw_counts']['instances'], b['raw_counts']['instances']))
        lines.append('ties: %d -> %d\n' % (a['raw_counts']['ties'], b['raw_counts']['ties']))
        lines.append('contact pairs: %d -> %d\n' % (a['raw_counts']['contact_pairs'], b['raw_counts']['contact_pairs']))
        lines.append('PBL matched elements: %d -> %d\n'
                     % (a['pbl']['matched_element_count'], b['pbl']['matched_element_count']))
        lines.append('PBL used nodes: %d -> %d\n'
                     % (a['pbl']['used_node_count'], b['pbl']['used_node_count']))

        apart = set(a['parts'].keys())
        bpart = set(b['parts'].keys())
        ainst = set(a['instances'].keys())
        binst = set(b['instances'].keys())

        lines.append('parts only in INITIAL_EXP: %s\n' % ', '.join(sorted(apart - bpart)))
        lines.append('parts only in V3_EXP: %s\n' % ', '.join(sorted(bpart - apart)))
        lines.append('instances only in INITIAL_EXP: %s\n' % ', '.join(sorted(ainst - binst)))
        lines.append('instances only in V3_EXP: %s\n' % ', '.join(sorted(binst - ainst)))

    with open(path, 'w') as f:
        f.writelines(lines)


def main():
    if not os.path.isdir(ROOT_DIR):
        raise RuntimeError('ROOT_DIR does not exist:\n%s' % ROOT_DIR)

    paths, find_debug = find_files()

    parsed = {}
    for label, path in paths.items():
        print('Parsing %s:\n  %s' % (label, path))
        parsed[label] = parse_inp(path)

    stamp = now_stamp()
    txt_path = os.path.join(ROOT_DIR, OUTPUT_PREFIX + '_' + stamp + '.txt')
    inst_csv_path = os.path.join(ROOT_DIR, OUTPUT_PREFIX + '_' + stamp + '_instances.csv')
    parts_csv_path = os.path.join(ROOT_DIR, OUTPUT_PREFIX + '_' + stamp + '_parts.csv')
    json_path = os.path.join(ROOT_DIR, OUTPUT_PREFIX + '_' + stamp + '.json')

    write_text_report(txt_path, parsed, find_debug)
    write_csv_instances(inst_csv_path, parsed)
    write_csv_parts(parts_csv_path, parsed)

    # Write a compact JSON summary. Do not dump every node/element dictionary;
    # the full geometric tables are already written to CSV and TXT.
    compact_models = {}
    for label, p in parsed.items():
        compact_models[label] = {
            'path': p['path'],
            'file_name': p['file_name'],
            'procedures': p['procedures'],
            'raw_counts': p['raw_counts'],
            'keyword_counts': p['keyword_counts'],
            'part_names': sorted(p['parts'].keys()),
            'instance_names': sorted(p['instances'].keys()),
            'db_instances': p['db_instances'],
            'part25_instances': p['part25_instances'],
            'part27_instances': p['part27_instances'],
            'pbl': p['pbl'],
            'parts': {},
            'instances': {},
        }

        for pname, part in p['parts'].items():
            compact_models[label]['parts'][pname] = {
                'node_count': part['node_count'],
                'element_count': part['element_count'],
                'bbox_local': part['bbox_local'],
                'elset_names': sorted(part.get('elsets', {}).keys()),
                'nset_names': sorted(part.get('nsets', {}).keys()),
            }

        for iname, inst in p['instances'].items():
            compact_models[label]['instances'][iname] = {
                'part': inst.get('part', ''),
                'translation': inst.get('translation', ()),
                'rotations': inst.get('rotations', []),
                'bbox_global': inst.get('bbox_global', None),
                'center_global': inst.get('center_global', None),
            }

    json_payload = {
        'search_root': ROOT_DIR,
        'resolved_files': paths,
        'models': compact_models,
    }
    with open(json_path, 'w') as f:
        json.dump(to_jsonable(json_payload), f, indent=2, sort_keys=True)

    print('=' * 100)
    print('Geometry audit completed.')
    print('Text report:')
    print(txt_path)
    print('Instance CSV:')
    print(inst_csv_path)
    print('Part CSV:')
    print(parts_csv_path)
    print('JSON:')
    print(json_path)
    print('No source file was modified. No subdirectory was created.')
    print('=' * 100)


try:
    main()
except Exception as err:
    print('')
    print('=' * 100)
    print('SCRIPT STOPPED: %s' % err)
    print(traceback.format_exc())
    print('No source file was modified.')
    print('=' * 100)

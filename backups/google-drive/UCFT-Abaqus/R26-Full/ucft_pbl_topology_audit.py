# -*- coding: utf-8 -*-
"""
ucft_pbl_topology_audit.py

Read-only PBL topology audit for UCFT initial hinge/pad models and verified v3.

Purpose
-------
Identify the actual PBL/internal stiffener topology inside the c-s-shell part
from Abaqus INP files before any PBL-number parametric modelling.

The script reads:
    Buckle-Test-T120-0707.inp
    Buckle-Test-T120-0707-EXP.inp
    Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp

It recursively searches under:
    C:\03SCI\abaqus-UCFT test

It does NOT:
    - modify any source INP;
    - submit any Abaqus job;
    - create any subdirectory;
    - regenerate geometry.

It writes directly under ROOT_DIR:
    UCFT_PBL_TOPOLOGY_AUDIT_<timestamp>.txt
    UCFT_PBL_TOPOLOGY_RIBS_<timestamp>.csv
    UCFT_PBL_TOPOLOGY_ELEMENTS_<timestamp>.csv
    UCFT_PBL_TOPOLOGY_SUMMARY_<timestamp>.json

Run:
    abaqus python ucft_pbl_topology_audit.py
or:
    Abaqus/CAE -> File -> Run Script
"""

from __future__ import print_function

import os
import re
import csv
import sys
import json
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

ROOT_DIR = os.environ.get(
    'UCFT_PBL_AUDIT_ROOT',
    r'C:\03SCI\abaqus-UCFT test'
)

REQUIRED_FILES = {
    'INITIAL_BUCKLE': 'Buckle-Test-T120-0707.inp',
    'INITIAL_EXP': 'Buckle-Test-T120-0707-EXP.inp',
    'V3_EXP': 'Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp',
}

# Optional manual override for one or more labels.
# Example:
# MANUAL_PATHS = {
#     'INITIAL_EXP': r'C:\...\Buckle-Test-T120-0707-EXP.inp',
# }
MANUAL_PATHS = {}

PBL_ELSET_NAME = 'PBL'

# PBL rib grouping:
# In this UCFT model the longitudinal PBL ribs are expected to be shell plates
# in approximate y-z planes; therefore their element centroids should cluster
# by x coordinate.
RIB_CLUSTER_AXIS = 'x'
RIB_CENTER_TOL = 1.0e-4       # mm
PLANE_THICKNESS_TOL = 1.0e-4  # mm; used for element orientation classification.
Z_INTERVAL_GAP_TOL = 1.0e-4   # mm; used to merge z coverage intervals.

OUTPUT_PREFIX = 'UCFT_PBL_TOPOLOGY'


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


def write_text(path, text):
    with open(path, 'w') as f:
        f.write(text)


def open_csv_for_write(path):
    if is_py2():
        return open(path, 'wb')
    return open(path, 'w', newline='')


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


def float_tokens(line):
    out = []
    for token in line.replace('D', 'E').replace('d', 'e').split(','):
        token = token.strip()
        if not token:
            continue
        try:
            out.append(float(token))
        except Exception:
            pass
    return out


def int_tokens(line):
    out = []
    for token in line.split(','):
        token = token.strip()
        if not token:
            continue
        try:
            out.append(int(float(token)))
        except Exception:
            pass
    return out


def count_keyword(lines, keyword):
    target = keyword.upper()
    n = 0
    for line in lines:
        if keyword_name(line) == target:
            n += 1
    return n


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


def centroid(points):
    if not points:
        return (None, None, None)
    n = float(len(points))
    return (
        sum([p[0] for p in points]) / n,
        sum([p[1] for p in points]) / n,
        sum([p[2] for p in points]) / n,
    )


def rotate_point_about_axis(p, point, axis, angle_deg):
    x, y, z = p
    px, py, pz = point
    ax, ay, az = axis

    vx, vy, vz = x - px, y - py, z - pz
    n = math.sqrt(ax * ax + ay * ay + az * az)
    if n == 0.0:
        return p

    ux, uy, uz = ax / n, ay / n, az / n
    th = math.radians(angle_deg)
    c = math.cos(th)
    s = math.sin(th)

    dot = ux * vx + uy * vy + uz * vz
    cx = uy * vz - uz * vy
    cy = uz * vx - ux * vz
    cz = ux * vy - uy * vx

    rx = vx * c + cx * s + ux * dot * (1.0 - c)
    ry = vy * c + cy * s + uy * dot * (1.0 - c)
    rz = vz * c + cz * s + uz * dot * (1.0 - c)

    return (rx + px, ry + py, rz + pz)


def transform_point(p, instance):
    q = p
    for rot in instance.get('rotations', []):
        q = rotate_point_about_axis(
            q,
            rot['point'],
            rot['axis'],
            rot['angle']
        )
    t = instance.get('translation', (0.0, 0.0, 0.0))
    return (q[0] + t[0], q[1] + t[1], q[2] + t[2])


def classify_element_orientation(bbox):
    if bbox is None:
        return 'UNKNOWN'
    dx = abs(bbox['dx'])
    dy = abs(bbox['dy'])
    dz = abs(bbox['dz'])

    if dx <= PLANE_THICKNESS_TOL and dy > PLANE_THICKNESS_TOL and dz > PLANE_THICKNESS_TOL:
        return 'YZ_PLANE_X_CONST'
    if dy <= PLANE_THICKNESS_TOL and dx > PLANE_THICKNESS_TOL and dz > PLANE_THICKNESS_TOL:
        return 'XZ_PLANE_Y_CONST'
    if dz <= PLANE_THICKNESS_TOL and dx > PLANE_THICKNESS_TOL and dy > PLANE_THICKNESS_TOL:
        return 'XY_PLANE_Z_CONST'

    dims = [('x', dx), ('y', dy), ('z', dz)]
    dims.sort(key=lambda item: item[1])
    return 'NEAR_%s_CONST' % dims[0][0].upper()


def axis_value(point, axis):
    if axis == 'x':
        return point[0]
    if axis == 'y':
        return point[1]
    if axis == 'z':
        return point[2]
    raise RuntimeError('Unsupported axis: %s' % axis)


def merge_intervals(intervals, gap_tol):
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = [list(intervals[0])]
    for a, b in intervals[1:]:
        last = merged[-1]
        if a <= last[1] + gap_tol:
            if b > last[1]:
                last[1] = b
        else:
            merged.append([a, b])
    return [(m[0], m[1]) for m in merged]


def interval_length(intervals):
    total = 0.0
    for a, b in intervals:
        total += max(0.0, b - a)
    return total


def fmt(v):
    if v is None:
        return ''
    if isinstance(v, float):
        return '%.9g' % v
    return str(v)


# ============================================================
# 2. File search
# ============================================================

def all_inp_files():
    result = []
    if not os.path.isdir(ROOT_DIR):
        return result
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
                result.append((filename, path, mtime, size))
    result.sort(key=lambda item: (item[0].lower(), -item[2]))
    return result


def find_file(filename):
    target = filename.lower()
    candidates = []
    for fn, path, mtime, size in all_inp_files():
        if fn.lower() == target:
            candidates.append((path, mtime, size))
    if not candidates:
        return None, []
    candidates.sort(key=lambda item: item[1], reverse=True)
    return candidates[0][0], candidates


def resolve_files():
    paths = {}
    debug = []

    for label, filename in REQUIRED_FILES.items():
        if label in MANUAL_PATHS and MANUAL_PATHS[label]:
            path = MANUAL_PATHS[label]
            if not os.path.isfile(path):
                raise RuntimeError('Manual path does not exist for %s:\n%s' % (label, path))
            paths[label] = path
            debug.append('%s = %s [manual]' % (label, path))
            continue

        path, candidates = find_file(filename)
        if path is None:
            msg = []
            msg.append('Required INP file not found by recursive search.')
            msg.append('label=%s' % label)
            msg.append('required filename=%s' % filename)
            msg.append('search root=%s' % ROOT_DIR)
            msg.append('')
            msg.append('Available .inp files:')
            files = all_inp_files()
            if not files:
                msg.append('  <none>')
            else:
                for fn, p, mt, size in files[:300]:
                    msg.append('  %s | %.3f MB | %s' % (
                        p,
                        size / 1024.0 / 1024.0,
                        datetime.datetime.fromtimestamp(mt),
                    ))
                if len(files) > 300:
                    msg.append('  ... %d more omitted' % (len(files) - 300))
            raise RuntimeError('\n'.join(msg))

        paths[label] = path
        if len(candidates) == 1:
            debug.append('%s = %s [found]' % (label, path))
        else:
            debug.append('%s = %s [newest of %d same-name files]' % (label, path, len(candidates)))

    return paths, debug


# ============================================================
# 3. INP parser
# ============================================================

def parse_elset_block(lines, start_index):
    params, flags = parse_params(lines[start_index])
    name = params.get('elset', '')
    instance = params.get('instance', '')
    generate = 'generate' in flags or 'generate' in params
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
                for value in raw:
                    try:
                        labels.append(int(float(value)))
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
                i += 1
        else:
            i += 1
    return nodes


def parse_elements_in_part(lines, start, end):
    elements = {}
    element_types = {}
    i = start
    while i < end:
        if starts_keyword(lines[i], '*Element'):
            params, flags = parse_params(lines[i])
            etype = params.get('type', '')
            i += 1
            while i < end and not is_keyword(lines[i]):
                s = lines[i].strip()
                if s and not s.startswith('**'):
                    raw = [x.strip() for x in s.split(',') if x.strip()]
                    if len(raw) >= 2:
                        try:
                            label = int(float(raw[0]))
                            conn = []
                            for v in raw[1:]:
                                try:
                                    conn.append(int(float(v)))
                                except Exception:
                                    pass
                            elements[label] = conn
                            element_types[label] = etype
                        except Exception:
                            pass
                i += 1
        else:
            i += 1
    return elements, element_types


def parse_part_elsets(lines, start, end):
    elsets = {}
    i = start
    while i < end:
        if starts_keyword(lines[i], '*Elset'):
            name, instance, labels, next_i = parse_elset_block(lines, i)
            if name:
                elsets.setdefault(name, []).extend(labels)
            i = next_i
        else:
            i += 1
    return elsets


def parse_parts(lines):
    parts = {}
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Part'):
            params, flags = parse_params(lines[i])
            name = params.get('name', '')
            if not name:
                name = 'UNKNOWN_PART_%d' % i

            start = i + 1
            j = start
            while j < len(lines) and not starts_keyword(lines[j], '*End Part'):
                j += 1

            nodes = parse_nodes_in_part(lines, start, j)
            elements, element_types = parse_elements_in_part(lines, start, j)
            elsets = parse_part_elsets(lines, start, j)

            parts[name] = {
                'name': name,
                'nodes': nodes,
                'elements': elements,
                'element_types': element_types,
                'elsets': elsets,
                'node_count': len(nodes),
                'element_count': len(elements),
                'bbox_local': bbox_from_points(list(nodes.values())),
            }

            i = j + 1
        else:
            i += 1
    return parts


def parse_instances(lines, parts):
    instances = {}
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Instance'):
            params, flags = parse_params(lines[i])
            name = params.get('name', '')
            part = params.get('part', '')
            if not name:
                name = 'UNKNOWN_INSTANCE_%d' % i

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
                vals = float_tokens(data_lines[0])
                if len(vals) >= 3:
                    translation = (vals[0], vals[1], vals[2])

            for dline in data_lines[1:]:
                vals = float_tokens(dline)
                if len(vals) >= 7:
                    rotations.append({
                        'point': (vals[0], vals[1], vals[2]),
                        'axis': (vals[3], vals[4], vals[5]),
                        'angle': vals[6],
                    })

            inst = {
                'name': name,
                'part': part,
                'translation': translation,
                'rotations': rotations,
            }

            if part in parts:
                pts = []
                for p in parts[part]['nodes'].values():
                    pts.append(transform_point(p, inst))
                inst['bbox_global'] = bbox_from_points(pts)
            else:
                inst['bbox_global'] = None

            instances[name] = inst
            i = j + 1
        else:
            i += 1

    return instances


def parse_assembly_elsets(lines):
    records = []
    i = 0
    while i < len(lines):
        if starts_keyword(lines[i], '*Elset'):
            name, instance, labels, next_i = parse_elset_block(lines, i)
            if name and instance:
                records.append({
                    'name': name,
                    'instance': instance,
                    'labels': labels,
                })
            i = next_i
        else:
            i += 1
    return records


def parse_model(label, path):
    lines = read_lines(path)
    parts = parse_parts(lines)
    instances = parse_instances(lines, parts)
    assembly_elsets = parse_assembly_elsets(lines)

    return {
        'label': label,
        'path': path,
        'file_name': os.path.basename(path),
        'lines': lines,
        'parts': parts,
        'instances': instances,
        'assembly_elsets': assembly_elsets,
        'keyword_counts': {
            '*Part': count_keyword(lines, '*Part'),
            '*Instance': count_keyword(lines, '*Instance'),
            '*Tie': count_keyword(lines, '*Tie'),
            '*Contact Pair': count_keyword(lines, '*Contact Pair'),
            '*Buckle': count_keyword(lines, '*Buckle'),
            '*Dynamic': count_keyword(lines, '*Dynamic'),
            '*Static': count_keyword(lines, '*Static'),
            '*Imperfection': count_keyword(lines, '*Imperfection'),
            '*Embedded Element': count_keyword(lines, '*Embedded Element'),
            '*Coupling': count_keyword(lines, '*Coupling'),
        }
    }


# ============================================================
# 4. PBL extraction and rib grouping
# ============================================================

def collect_pbl_label_records(model):
    records = []

    for rec in model['assembly_elsets']:
        if rec['name'].lower() == PBL_ELSET_NAME.lower():
            records.append({
                'source': 'assembly_elset',
                'instance': rec['instance'],
                'part': model['instances'].get(rec['instance'], {}).get('part', ''),
                'labels': rec['labels'],
            })

    # Fallback: part-level PBL elset in c-s-shell-like parts.
    for part_name, part in model['parts'].items():
        for elset_name, labels in part.get('elsets', {}).items():
            if elset_name.lower() == PBL_ELSET_NAME.lower():
                for inst_name, inst in model['instances'].items():
                    if inst.get('part', '') == part_name:
                        records.append({
                            'source': 'part_elset',
                            'instance': inst_name,
                            'part': part_name,
                            'labels': labels,
                        })

    return records


def pbl_elements_for_record(model, record):
    out = []

    inst_name = record['instance']
    if inst_name not in model['instances']:
        return out

    inst = model['instances'][inst_name]
    part_name = inst['part']
    if part_name not in model['parts']:
        return out

    part = model['parts'][part_name]
    label_set = set(record['labels'])

    for elabel in sorted(label_set):
        if elabel not in part['elements']:
            continue
        conn = part['elements'][elabel]
        pts = []
        missing = False
        for nlabel in conn:
            if nlabel not in part['nodes']:
                missing = True
                continue
            pts.append(transform_point(part['nodes'][nlabel], inst))

        if missing or not pts:
            continue

        b = bbox_from_points(pts)
        c = centroid(pts)
        orient = classify_element_orientation(b)

        out.append({
            'model': model['label'],
            'record_source': record['source'],
            'instance': inst_name,
            'part': part_name,
            'element_label': elabel,
            'element_type': part['element_types'].get(elabel, ''),
            'node_labels': conn,
            'node_count': len(conn),
            'cx': c[0],
            'cy': c[1],
            'cz': c[2],
            'bbox': b,
            'orientation': orient,
        })

    return out


def collect_pbl_elements(model):
    records = collect_pbl_label_records(model)
    elements = []
    for rec in records:
        elements.extend(pbl_elements_for_record(model, rec))
    return records, elements


def cluster_elements_by_axis(elements, axis, tol):
    sorted_elements = sorted(elements, key=lambda e: axis_value((e['cx'], e['cy'], e['cz']), axis))
    clusters = []

    for elem in sorted_elements:
        val = axis_value((elem['cx'], elem['cy'], elem['cz']), axis)

        if not clusters:
            clusters.append({
                'values': [val],
                'elements': [elem],
            })
            continue

        current_center = sum(clusters[-1]['values']) / float(len(clusters[-1]['values']))
        if abs(val - current_center) <= tol:
            clusters[-1]['values'].append(val)
            clusters[-1]['elements'].append(elem)
        else:
            clusters.append({
                'values': [val],
                'elements': [elem],
            })

    return clusters


def summarize_cluster(model_label, rib_index, cluster):
    elems = cluster['elements']
    pts_bbox = []
    node_keys = set()
    element_types = {}
    orientations = {}
    z_intervals = []

    for e in elems:
        b = e['bbox']
        if b is not None:
            pts_bbox.append((b['xmin'], b['ymin'], b['zmin']))
            pts_bbox.append((b['xmax'], b['ymax'], b['zmax']))
            z_intervals.append((b['zmin'], b['zmax']))

        for n in e['node_labels']:
            node_keys.add((e['instance'], n))

        et = e.get('element_type', '')
        element_types[et] = element_types.get(et, 0) + 1

        ornt = e.get('orientation', '')
        orientations[ornt] = orientations.get(ornt, 0) + 1

    bbox = bbox_from_points(pts_bbox)
    merged = merge_intervals(z_intervals, Z_INTERVAL_GAP_TOL)
    zcov = interval_length(merged)
    dz = bbox['dz'] if bbox else 0.0
    zratio = zcov / dz if dz > 0.0 else 0.0

    val = sum(cluster['values']) / float(len(cluster['values']))

    return {
        'model': model_label,
        'rib_index': rib_index,
        'axis': RIB_CLUSTER_AXIS,
        'axis_center': val,
        'element_count': len(elems),
        'node_count': len(node_keys),
        'bbox': bbox,
        'z_interval_count': len(merged),
        'z_coverage_length': zcov,
        'z_coverage_ratio': zratio,
        'element_types': element_types,
        'orientation_counts': orientations,
    }


def audit_pbl_topology(model):
    records, elements = collect_pbl_elements(model)
    clusters = cluster_elements_by_axis(elements, RIB_CLUSTER_AXIS, RIB_CENTER_TOL)

    ribs = []
    for idx, cluster in enumerate(clusters, 1):
        ribs.append(summarize_cluster(model['label'], idx, cluster))

    all_points = []
    for e in elements:
        b = e['bbox']
        if b:
            all_points.append((b['xmin'], b['ymin'], b['zmin']))
            all_points.append((b['xmax'], b['ymax'], b['zmax']))

    return {
        'records': records,
        'elements': elements,
        'ribs': ribs,
        'pbl_bbox': bbox_from_points(all_points),
    }


# ============================================================
# 5. Output
# ============================================================

def write_ribs_csv(path, topo_map):
    f = open_csv_for_write(path)
    try:
        w = csv.writer(f)
        w.writerow([
            'model', 'rib_index', 'cluster_axis', 'axis_center',
            'element_count', 'node_count',
            'xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax',
            'dx', 'dy', 'dz',
            'z_interval_count', 'z_coverage_length', 'z_coverage_ratio',
            'element_types', 'orientation_counts',
        ])
        for label in sorted(topo_map.keys()):
            for rib in topo_map[label]['ribs']:
                b = rib['bbox'] or {}
                w.writerow([
                    label,
                    rib['rib_index'],
                    rib['axis'],
                    fmt(rib['axis_center']),
                    rib['element_count'],
                    rib['node_count'],
                    fmt(b.get('xmin')), fmt(b.get('xmax')),
                    fmt(b.get('ymin')), fmt(b.get('ymax')),
                    fmt(b.get('zmin')), fmt(b.get('zmax')),
                    fmt(b.get('dx')), fmt(b.get('dy')), fmt(b.get('dz')),
                    rib['z_interval_count'],
                    fmt(rib['z_coverage_length']),
                    fmt(rib['z_coverage_ratio']),
                    json.dumps(rib['element_types'], sort_keys=True),
                    json.dumps(rib['orientation_counts'], sort_keys=True),
                ])
    finally:
        f.close()


def write_elements_csv(path, topo_map):
    f = open_csv_for_write(path)
    try:
        w = csv.writer(f)
        w.writerow([
            'model', 'instance', 'part', 'element_label', 'element_type',
            'cx', 'cy', 'cz',
            'xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax',
            'dx', 'dy', 'dz', 'orientation',
        ])
        for label in sorted(topo_map.keys()):
            for e in topo_map[label]['elements']:
                b = e['bbox'] or {}
                w.writerow([
                    label,
                    e.get('instance', ''),
                    e.get('part', ''),
                    e.get('element_label', ''),
                    e.get('element_type', ''),
                    fmt(e.get('cx')), fmt(e.get('cy')), fmt(e.get('cz')),
                    fmt(b.get('xmin')), fmt(b.get('xmax')),
                    fmt(b.get('ymin')), fmt(b.get('ymax')),
                    fmt(b.get('zmin')), fmt(b.get('zmax')),
                    fmt(b.get('dx')), fmt(b.get('dy')), fmt(b.get('dz')),
                    e.get('orientation', ''),
                ])
    finally:
        f.close()


def compare_rib_positions(ribs_a, ribs_b, tol):
    a = [r['axis_center'] for r in ribs_a]
    b = [r['axis_center'] for r in ribs_b]
    out = {
        'count_a': len(a),
        'count_b': len(b),
        'same_count': len(a) == len(b),
        'max_abs_difference': None,
        'differences': [],
    }
    if len(a) == len(b):
        diffs = []
        for i in range(len(a)):
            d = b[i] - a[i]
            diffs.append(d)
            out['differences'].append(d)
        out['max_abs_difference'] = max([abs(d) for d in diffs]) if diffs else 0.0
        out['within_tolerance'] = out['max_abs_difference'] <= tol
    else:
        out['within_tolerance'] = False
    return out


def jsonable_topology(topo_map):
    out = {}
    for label, topo in topo_map.items():
        out[label] = {
            'record_count': len(topo['records']),
            'records': topo['records'],
            'element_count': len(topo['elements']),
            'rib_count': len(topo['ribs']),
            'pbl_bbox': topo['pbl_bbox'],
            'ribs': topo['ribs'],
        }
    return out


def write_text_report(path, paths, find_debug, model_map, topo_map):
    lines = []
    lines.append('UCFT PBL topology audit\n')
    lines.append('=' * 100 + '\n')
    lines.append('Search root: %s\n' % ROOT_DIR)
    lines.append('PBL elset name: %s\n' % PBL_ELSET_NAME)
    lines.append('Rib clustering: centroid %s, tolerance %.9g mm\n' % (RIB_CLUSTER_AXIS, RIB_CENTER_TOL))
    lines.append('\nResolved files\n')
    lines.append('-' * 100 + '\n')
    for item in find_debug:
        lines.append(item + '\n')

    lines.append('\nModel-level PBL summary\n')
    lines.append('-' * 100 + '\n')

    for label in sorted(model_map.keys()):
        model = model_map[label]
        topo = topo_map[label]
        kc = model['keyword_counts']
        lines.append('%s\n' % label)
        lines.append('  file: %s\n' % model['path'])
        lines.append('  parts=%d, instances=%d, ties=%d, contact_pairs=%d\n'
                     % (kc['*Part'], kc['*Instance'], kc['*Tie'], kc['*Contact Pair']))
        lines.append('  buckle=%d, dynamic=%d, static=%d, imperfection=%d\n'
                     % (kc['*Buckle'], kc['*Dynamic'], kc['*Static'], kc['*Imperfection']))
        lines.append('  PBL records=%d\n' % len(topo['records']))
        for rec in topo['records']:
            lines.append('    record source=%s, instance=%s, part=%s, requested labels=%d\n'
                         % (rec['source'], rec['instance'], rec['part'], len(rec['labels'])))
        lines.append('  PBL matched elements=%d\n' % len(topo['elements']))
        lines.append('  PBL rib clusters=%d\n' % len(topo['ribs']))
        lines.append('  PBL global bbox=%s\n' % str(topo['pbl_bbox']))
        if topo['ribs']:
            centers = [r['axis_center'] for r in topo['ribs']]
            lines.append('  Rib %s-centers: %s\n' % (
                RIB_CLUSTER_AXIS,
                ', '.join(['%.9g' % c for c in centers])
            ))
        lines.append('\n')

    lines.append('\nRib table\n')
    lines.append('-' * 100 + '\n')
    lines.append('model | rib | x_center | element_count | node_count | bbox | orientation_counts\n')
    for label in sorted(topo_map.keys()):
        for rib in topo_map[label]['ribs']:
            lines.append('%s | %d | %.9g | %d | %d | %s | %s\n'
                         % (
                             label,
                             rib['rib_index'],
                             rib['axis_center'],
                             rib['element_count'],
                             rib['node_count'],
                             str(rib['bbox']),
                             str(rib['orientation_counts']),
                         ))

    lines.append('\nComparisons\n')
    lines.append('-' * 100 + '\n')

    if 'INITIAL_BUCKLE' in topo_map and 'INITIAL_EXP' in topo_map:
        comp = compare_rib_positions(
            topo_map['INITIAL_BUCKLE']['ribs'],
            topo_map['INITIAL_EXP']['ribs'],
            RIB_CENTER_TOL
        )
        lines.append('INITIAL_BUCKLE -> INITIAL_EXP\n')
        lines.append('  rib count: %d -> %d\n' % (comp['count_a'], comp['count_b']))
        lines.append('  same count: %s\n' % comp['same_count'])
        lines.append('  max abs center difference: %s\n' % fmt(comp['max_abs_difference']))
        lines.append('  within tolerance: %s\n' % comp['within_tolerance'])

    if 'INITIAL_EXP' in topo_map and 'V3_EXP' in topo_map:
        comp = compare_rib_positions(
            topo_map['INITIAL_EXP']['ribs'],
            topo_map['V3_EXP']['ribs'],
            RIB_CENTER_TOL
        )
        lines.append('\nINITIAL_EXP -> V3_EXP\n')
        lines.append('  rib count: %d -> %d\n' % (comp['count_a'], comp['count_b']))
        lines.append('  same count: %s\n' % comp['same_count'])
        lines.append('  max abs center difference: %s\n' % fmt(comp['max_abs_difference']))
        lines.append('  within tolerance: %s\n' % comp['within_tolerance'])
        lines.append('  NOTE: same rib center positions do not imply identical PBL mesh; compare element/node counts and rib-level element counts.\n')

    lines.append('\nInterpretation note\n')
    lines.append('-' * 100 + '\n')
    lines.append('1. This script identifies PBL topology from the transformed node cloud of elset=PBL elements.\n')
    lines.append('2. Longitudinal PBL ribs are inferred by clustering PBL element centroids along the x direction.\n')
    lines.append('3. This script is an audit tool only; it does not decide a new parametric rib layout.\n')
    lines.append('4. Use the rib centers and counts here as the locked baseline before changing the PBL rib number.\n')

    write_text(path, ''.join(lines))


def write_summary_json(path, paths, topo_map):
    payload = {
        'root_dir': ROOT_DIR,
        'resolved_files': paths,
        'rib_cluster_axis': RIB_CLUSTER_AXIS,
        'rib_center_tolerance': RIB_CENTER_TOL,
        'models': jsonable_topology(topo_map),
    }
    with open(path, 'w') as f:
        json.dump(payload, f, indent=2, sort_keys=True)


# ============================================================
# 6. Main
# ============================================================

def main():
    if not os.path.isdir(ROOT_DIR):
        raise RuntimeError('ROOT_DIR does not exist:\n%s' % ROOT_DIR)

    paths, find_debug = resolve_files()

    model_map = {}
    topo_map = {}

    for label in ['INITIAL_BUCKLE', 'INITIAL_EXP', 'V3_EXP']:
        print('Parsing %s:\n  %s' % (label, paths[label]))
        model = parse_model(label, paths[label])
        topo = audit_pbl_topology(model)
        model_map[label] = model
        topo_map[label] = topo

    stamp = now_stamp()

    report_path = os.path.join(ROOT_DIR, OUTPUT_PREFIX + '_AUDIT_' + stamp + '.txt')
    ribs_csv_path = os.path.join(ROOT_DIR, OUTPUT_PREFIX + '_RIBS_' + stamp + '.csv')
    elements_csv_path = os.path.join(ROOT_DIR, OUTPUT_PREFIX + '_ELEMENTS_' + stamp + '.csv')
    json_path = os.path.join(ROOT_DIR, OUTPUT_PREFIX + '_SUMMARY_' + stamp + '.json')

    write_text_report(report_path, paths, find_debug, model_map, topo_map)
    write_ribs_csv(ribs_csv_path, topo_map)
    write_elements_csv(elements_csv_path, topo_map)
    write_summary_json(json_path, paths, topo_map)

    print('=' * 100)
    print('PBL topology audit completed.')
    print('Report:')
    print(report_path)
    print('Rib CSV:')
    print(ribs_csv_path)
    print('Element CSV:')
    print(elements_csv_path)
    print('JSON summary:')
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

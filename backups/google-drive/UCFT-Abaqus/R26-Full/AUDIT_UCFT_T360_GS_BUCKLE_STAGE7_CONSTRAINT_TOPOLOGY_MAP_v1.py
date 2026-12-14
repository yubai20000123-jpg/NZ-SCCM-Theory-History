# -*- coding: mbcs -*-
"""
AUDIT_UCFT_T360_GS_BUCKLE_STAGE7_CONSTRAINT_TOPOLOGY_MAP_v1.py

Read-only topology map after Stage-6 warning closure.

Purpose
-------
1. Preserve ODB instance identity when reading solver-generated Warn* sets.
2. Map the 1052 missing-intersection nodes to the four new GS-UHPC Ties.
3. Map the 316 repeated Tie-secondary nodes to the exact existing Tie objects.
4. Determine whether any repeated-secondary warning involves the four new
   GS-UHPC Ties.
5. Inspect GS secondary surfaces and UHPC master surfaces geometrically:
      - node counts;
      - coordinate bounds;
      - constant-plane axis;
      - in-plane bounding-box inclusion;
      - exact coordinate coincidences;
      - warned-node coordinate patterns.
6. Map WarnElem3DirOppElemNormalStep1Inc1 by instance.
7. Produce a repair-ready report without editing the Model or Job.

Safety
------
- No openMdb.
- No Model/Job edit.
- No KeywordBlock synchronization or edit.
- No save/saveAs.
- No submission.
- No result-file deletion.
"""

from __future__ import print_function

from abaqus import mdb

import datetime
import math
import os
import re
import sys
import traceback


ROOT_DIR = r'C:\03SCI\abaqus-UCFT test'
WORK_DIR = os.path.join(ROOT_DIR, 'new temp')
EXPECTED_CAE = os.path.join(ROOT_DIR, 'GS_boundary.cae')

MODEL_NAME = 'UCFT_T360_GS_BUCKLE'
JOB_NAME = 'Job_UCFT_T360_GS_BUCKLE'
ODB_PATH = os.path.join(WORK_DIR, JOB_NAME + '.odb')

REPORT_PREFIX = (
    'UCFT_T360_GS_BUCKLE_STAGE7_CONSTRAINT_TOPOLOGY_MAP_v1'
)

NEW_GS_TIES = [
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
]

GS_SECONDARY_SURFACES = {
    'TIE_LOAD_GS_NEGY_TO_UHPC_END':
        'GS_LOAD_TIE_BAND_NEGY_SURF',
    'TIE_LOAD_GS_POSY_TO_UHPC_END':
        'GS_LOAD_TIE_BAND_POSY_SURF',
    'TIE_FIX_GS_NEGY_TO_UHPC_END':
        'GS_FIX_TIE_BAND_NEGY_SURF',
    'TIE_FIX_GS_POSY_TO_UHPC_END':
        'GS_FIX_TIE_BAND_POSY_SURF',
}

MASTER_SEARCH_TOKENS = {
    'TIE_LOAD_GS_NEGY_TO_UHPC_END': ['CP-5', 'C-C-3'],
    'TIE_LOAD_GS_POSY_TO_UHPC_END': ['CP-5', 'C-C-3'],
    'TIE_FIX_GS_NEGY_TO_UHPC_END': ['CP-6', 'C-C-3'],
    'TIE_FIX_GS_POSY_TO_UHPC_END': ['CP-6', 'C-C-3'],
}

WARN_MISSING_SET = 'WarnNodeMissMasterIntersect'
WARN_OVERCON_SET = 'WarnNodeOverconTieSlave'
WARN_INACTIVE_DOF_SET = 'WarnNodeBCInactiveDof'
WARN_ORIENTATION_SET = 'WarnElem3DirOppElemNormalStep1Inc1'

ROUND_DIGITS = 6
BOUND_TOL = 1.0e-6


def safe_str(value):
    try:
        return str(value)
    except Exception:
        try:
            return repr(value)
        except Exception:
            return '<unprintable>'


def safe_getattr(obj, name, default=None):
    try:
        return getattr(obj, name)
    except Exception:
        return default


def repo_keys(repository):
    try:
        return list(repository.keys())
    except Exception:
        return []


def safe_len(value):
    try:
        return len(value)
    except Exception:
        return 0


def ensure_dir(path):
    if not os.path.isdir(path):
        os.makedirs(path)


def now_stamp():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S')


def progress(message):
    print(
        '[%s][NATIVE STAGE 7 TOPOLOGY MAP] %s'
        % (
            datetime.datetime.now().strftime('%H:%M:%S'),
            message,
        )
    )


def write_new_text(path, text):
    if os.path.exists(path):
        raise RuntimeError(
            'Refusing to overwrite existing report: %s' % path
        )

    with open(path, 'wb') as stream:
        if sys.version_info[0] < 3:
            stream.write(text)
        else:
            stream.write(text.encode('utf-8'))


def normalize_name(value):
    return safe_str(value).strip().upper()


def object_instance_name(obj, inherited=''):
    candidates = [
        safe_getattr(obj, 'instanceName', None),
        safe_getattr(obj, 'instance_name', None),
    ]

    instance_obj = safe_getattr(obj, 'instance', None)

    if instance_obj is not None:
        candidates.extend([
            safe_getattr(instance_obj, 'name', None),
            safe_getattr(instance_obj, 'instanceName', None),
        ])

    for candidate in candidates:
        if candidate is not None:
            text = safe_str(candidate).strip()

            if text:
                return text

    return inherited


def object_coordinates(obj):
    value = safe_getattr(obj, 'coordinates', None)

    if value is None:
        return None

    try:
        coordinates = tuple([
            float(component)
            for component in value
        ])
    except Exception:
        return None

    if len(coordinates) < 3:
        return None

    return coordinates[:3]


def member_record(obj, inherited_instance=''):
    label = safe_getattr(obj, 'label', None)

    if label is None:
        return None

    try:
        label = int(label)
    except Exception:
        return None

    return {
        'instance': object_instance_name(
            obj,
            inherited_instance,
        ),
        'label': label,
        'coordinates': object_coordinates(obj),
        'type': safe_str(obj.__class__.__name__),
    }


def flatten_members(value, inherited_instance='', depth=0):
    """
    Recursively flatten CAE/ODB MeshNodeArray, MeshElementArray, tuples,
    and Region member containers while preserving member-level instance names.
    """
    if value is None or depth > 12:
        return []

    direct = member_record(
        value,
        inherited_instance,
    )

    if direct is not None:
        return [direct]

    current_instance = object_instance_name(
        value,
        inherited_instance,
    )

    try:
        items = list(value)
    except Exception:
        return []

    result = []

    for item in items:
        result.extend(
            flatten_members(
                item,
                current_instance,
                depth + 1,
            )
        )

    return result


def unique_records(records):
    result = {}
    collisions = []

    for record in records:
        key = (
            normalize_name(record.get('instance', '')),
            int(record['label']),
        )

        if key in result:
            prior = result[key]
            prior_coordinates = prior.get('coordinates')
            new_coordinates = record.get('coordinates')

            if (
                prior_coordinates is not None
                and new_coordinates is not None
                and prior_coordinates != new_coordinates
            ):
                collisions.append({
                    'key': key,
                    'first': prior_coordinates,
                    'second': new_coordinates,
                })
            continue

        result[key] = record

    return result, collisions


def get_region_records(region, member_attr):
    members = safe_getattr(region, member_attr, None)
    records = flatten_members(members)
    unique, collisions = unique_records(records)

    return {
        'records': unique,
        'collisions': collisions,
        'raw_count': len(records),
        'unique_count': len(unique),
        'repr': safe_str(region),
    }


def get_node_records(region):
    return get_region_records(region, 'nodes')


def get_element_records(region):
    return get_region_records(region, 'elements')


def resolve_repo_name(repository, requested_name):
    keys = repo_keys(repository)

    for key in keys:
        if normalize_name(key) == normalize_name(requested_name):
            return key

    requested_upper = normalize_name(requested_name)

    matches = [
        key for key in keys
        if requested_upper in normalize_name(key)
    ]

    if len(matches) == 1:
        return matches[0]

    return None


def resolve_surface_by_tokens(repository, tokens):
    matches = []

    for key in repo_keys(repository):
        upper = normalize_name(key)

        if all(
            normalize_name(token) in upper
            for token in tokens
        ):
            matches.append(key)

    if len(matches) == 1:
        return matches[0]

    exact_end_matches = [
        key for key in matches
        if normalize_name(key).endswith(
            '-'.join([
                normalize_name(token)
                for token in tokens
            ])
        )
    ]

    if len(exact_end_matches) == 1:
        return exact_end_matches[0]

    return None


def get_constraint_region(constraint, role):
    """
    Abaqus releases expose Tie regions with different attribute names.
    """
    if role == 'secondary':
        names = [
            'secondary',
            'slave',
            'slaveRegion',
            'secondaryRegion',
        ]
    else:
        names = [
            'main',
            'master',
            'masterRegion',
            'mainRegion',
        ]

    for name in names:
        region = safe_getattr(
            constraint,
            name,
            None,
        )

        if region is not None:
            return {
                'attribute': name,
                'region': region,
                'repr': safe_str(region),
            }

    return {
        'attribute': None,
        'region': None,
        'repr': None,
    }


def inspect_odb_warning_sets():
    result = {
        'opened': False,
        'path': ODB_PATH,
        'node_sets': {},
        'element_sets': {},
        'errors': [],
    }

    if not os.path.isfile(ODB_PATH):
        result['errors'].append(
            'ODB missing: %s' % ODB_PATH
        )
        return result

    odb = None

    try:
        from odbAccess import openOdb

        odb = openOdb(
            path=ODB_PATH,
            readOnly=True,
        )
        result['opened'] = True
        assembly = odb.rootAssembly

        for set_name in sorted(assembly.nodeSets.keys()):
            if not normalize_name(set_name).startswith('WARN'):
                continue

            data = get_node_records(
                assembly.nodeSets[set_name]
            )
            result['node_sets'][set_name] = {
                'unique_count': data['unique_count'],
                'raw_count': data['raw_count'],
                'collisions': data['collisions'],
                'by_instance': group_records_by_instance(
                    data['records']
                ),
                'records': data['records'],
            }

        for set_name in sorted(assembly.elementSets.keys()):
            if not normalize_name(set_name).startswith('WARN'):
                continue

            data = get_element_records(
                assembly.elementSets[set_name]
            )
            result['element_sets'][set_name] = {
                'unique_count': data['unique_count'],
                'raw_count': data['raw_count'],
                'collisions': data['collisions'],
                'by_instance': group_records_by_instance(
                    data['records']
                ),
                'records': data['records'],
            }

    except Exception:
        result['errors'].append(traceback.format_exc())

    finally:
        if odb is not None:
            try:
                odb.close()
            except Exception:
                pass

    return result


def group_records_by_instance(records):
    result = {}

    for key in records:
        instance = key[0]
        label = key[1]
        result.setdefault(instance, [])
        result[instance].append(label)

    for instance in result:
        result[instance].sort()

    return result


def coordinate_bounds(records):
    coordinates = [
        record['coordinates']
        for record in records.values()
        if record.get('coordinates') is not None
    ]

    if not coordinates:
        return None

    axes = []

    for axis in range(3):
        values = [
            coordinate[axis]
            for coordinate in coordinates
        ]
        axes.append({
            'min': min(values),
            'max': max(values),
            'range': max(values) - min(values),
            'unique_rounded_count': len(set([
                round(value, ROUND_DIGITS)
                for value in values
            ])),
            'sample_unique_rounded': limited_list(
                sorted(set([
                    round(value, ROUND_DIGITS)
                    for value in values
                ])),
                24,
            ),
        })

    constant_axis = min(
        range(3),
        key=lambda axis: axes[axis]['range'],
    )

    return {
        'count_with_coordinates': len(coordinates),
        'axes': axes,
        'constant_axis': constant_axis,
        'constant_axis_range': axes[
            constant_axis
        ]['range'],
    }


def rounded_coordinate_key(coordinates):
    if coordinates is None:
        return None

    return tuple([
        round(value, ROUND_DIGITS)
        for value in coordinates
    ])


def geometry_relation(secondary_records, master_records):
    secondary_bounds = coordinate_bounds(
        secondary_records
    )
    master_bounds = coordinate_bounds(
        master_records
    )

    result = {
        'secondary_bounds': secondary_bounds,
        'master_bounds': master_bounds,
        'exact_coordinate_match_count': 0,
        'plane_axis': None,
        'plane_distance': None,
        'outside_master_bbox_counts': {},
    }

    if (
        secondary_bounds is None
        or master_bounds is None
    ):
        return result

    master_coordinate_keys = set()

    for record in master_records.values():
        key = rounded_coordinate_key(
            record.get('coordinates')
        )

        if key is not None:
            master_coordinate_keys.add(key)

    for record in secondary_records.values():
        key = rounded_coordinate_key(
            record.get('coordinates')
        )

        if key in master_coordinate_keys:
            result['exact_coordinate_match_count'] += 1

    plane_axis = master_bounds['constant_axis']
    result['plane_axis'] = plane_axis

    master_plane_values = [
        record['coordinates'][plane_axis]
        for record in master_records.values()
        if record.get('coordinates') is not None
    ]

    secondary_plane_values = [
        record['coordinates'][plane_axis]
        for record in secondary_records.values()
        if record.get('coordinates') is not None
    ]

    if master_plane_values and secondary_plane_values:
        master_plane = sum(master_plane_values) / float(
            len(master_plane_values)
        )
        distances = [
            abs(value - master_plane)
            for value in secondary_plane_values
        ]
        result['plane_distance'] = {
            'master_plane_mean': master_plane,
            'secondary_abs_distance_min': min(distances),
            'secondary_abs_distance_max': max(distances),
            'secondary_abs_distance_mean': (
                sum(distances) / float(len(distances))
            ),
        }

    for axis in range(3):
        if axis == plane_axis:
            continue

        master_min = master_bounds['axes'][axis]['min']
        master_max = master_bounds['axes'][axis]['max']

        below = 0
        above = 0
        inside = 0

        for record in secondary_records.values():
            coordinates = record.get('coordinates')

            if coordinates is None:
                continue

            value = coordinates[axis]

            if value < master_min - BOUND_TOL:
                below += 1
            elif value > master_max + BOUND_TOL:
                above += 1
            else:
                inside += 1

        result['outside_master_bbox_counts'][axis] = {
            'below': below,
            'above': above,
            'inside': inside,
        }

    return result


def records_subset(records, keys):
    return {
        key: records[key]
        for key in keys
        if key in records
    }


def tie_topology(model, odb_warning_sets):
    assembly = model.rootAssembly
    missing_records = {}
    overcon_records = {}

    missing_set = odb_warning_sets[
        'node_sets'
    ].get(WARN_MISSING_SET)

    if missing_set is not None:
        missing_records = missing_set['records']

    overcon_set = odb_warning_sets[
        'node_sets'
    ].get(WARN_OVERCON_SET)

    if overcon_set is not None:
        overcon_records = overcon_set['records']

    result = {
        'new_gs_ties': {},
        'all_tie_secondary_overlap': {},
        'errors': [],
    }

    all_tie_secondary = {}
    tie_secondary_sources = {}

    for constraint_name in sorted(
        repo_keys(model.constraints)
    ):
        constraint = model.constraints[constraint_name]

        if constraint.__class__.__name__ != 'Tie':
            continue

        secondary_info = get_constraint_region(
            constraint,
            'secondary',
        )
        secondary_region = secondary_info['region']

        if secondary_region is None:
            result['errors'].append(
                'Could not read secondary region for Tie %s.'
                % constraint_name
            )
            continue

        secondary_data = get_node_records(
            secondary_region
        )
        all_tie_secondary[constraint_name] = (
            secondary_data['records']
        )

        for key in secondary_data['records']:
            tie_secondary_sources.setdefault(key, [])
            tie_secondary_sources[key].append(
                constraint_name
            )

    duplicate_keys = {
        key: names
        for key, names in tie_secondary_sources.items()
        if len(names) > 1
    }

    duplicates_involving_new = {}
    duplicates_base_only = {}

    for key in duplicate_keys:
        names = duplicate_keys[key]

        if any(name in NEW_GS_TIES for name in names):
            duplicates_involving_new[key] = names
        else:
            duplicates_base_only[key] = names

    result['all_tie_secondary_overlap'] = {
        'tie_count_readable': len(all_tie_secondary),
        'duplicate_node_key_count': len(duplicate_keys),
        'duplicates_involving_new_gs_ties_count': len(
            duplicates_involving_new
        ),
        'base_only_duplicate_node_key_count': len(
            duplicates_base_only
        ),
        'warn_overcon_set_key_count': len(overcon_records),
        'duplicate_keys_matching_warn_set_count': len(
            set(duplicate_keys.keys()).intersection(
                set(overcon_records.keys())
            )
        ),
        'duplicates_involving_new_gs_ties': (
            summarize_duplicate_map(
                duplicates_involving_new
            )
        ),
        'base_only_duplicate_tie_pairs': (
            summarize_duplicate_pairs(
                duplicates_base_only
            )
        ),
    }

    for tie_name in NEW_GS_TIES:
        tie_result = {
            'constraint_exists': tie_name in repo_keys(
                model.constraints
            ),
            'secondary_surface_requested': (
                GS_SECONDARY_SURFACES[tie_name]
            ),
            'secondary_surface_resolved': None,
            'master_surface_resolved': None,
            'secondary_node_count': None,
            'master_node_count': None,
            'warn_missing_node_count': None,
            'warn_overcon_node_count': None,
            'warn_missing_by_instance': {},
            'warn_missing_coordinate_bounds': None,
            'warn_tied_candidate_coordinate_bounds': None,
            'geometry_relation_all_secondary_to_master': None,
            'geometry_relation_missing_to_master': None,
            'constraint_repr': None,
            'constraint_region_api': {},
            'errors': [],
        }

        result['new_gs_ties'][tie_name] = tie_result

        if not tie_result['constraint_exists']:
            tie_result['errors'].append(
                'Constraint missing.'
            )
            continue

        constraint = model.constraints[tie_name]
        tie_result['constraint_repr'] = safe_str(
            constraint
        )

        secondary_info = get_constraint_region(
            constraint,
            'secondary',
        )
        master_info = get_constraint_region(
            constraint,
            'master',
        )
        tie_result['constraint_region_api'] = {
            'secondary_attribute': (
                secondary_info['attribute']
            ),
            'secondary_repr': secondary_info['repr'],
            'master_attribute': master_info['attribute'],
            'master_repr': master_info['repr'],
        }

        secondary_surface_name = resolve_repo_name(
            assembly.surfaces,
            GS_SECONDARY_SURFACES[tie_name],
        )

        if secondary_surface_name is None:
            tie_result['errors'].append(
                'Could not resolve GS secondary Surface.'
            )
            continue

        tie_result[
            'secondary_surface_resolved'
        ] = secondary_surface_name
        secondary_data = get_node_records(
            assembly.surfaces[secondary_surface_name]
        )
        secondary_records = secondary_data['records']
        tie_result['secondary_node_count'] = len(
            secondary_records
        )

        master_surface_name = resolve_surface_by_tokens(
            assembly.surfaces,
            MASTER_SEARCH_TOKENS[tie_name],
        )

        if master_surface_name is None:
            tie_result['errors'].append(
                'Could not uniquely resolve UHPC master Surface '
                'using tokens %s.'
                % safe_str(
                    MASTER_SEARCH_TOKENS[tie_name]
                )
            )
            continue

        tie_result[
            'master_surface_resolved'
        ] = master_surface_name
        master_data = get_node_records(
            assembly.surfaces[master_surface_name]
        )
        master_records = master_data['records']
        tie_result['master_node_count'] = len(
            master_records
        )

        secondary_keys = set(secondary_records.keys())
        missing_keys = secondary_keys.intersection(
            set(missing_records.keys())
        )
        overcon_keys = secondary_keys.intersection(
            set(overcon_records.keys())
        )
        tied_candidate_keys = secondary_keys.difference(
            missing_keys
        )

        tie_result['warn_missing_node_count'] = len(
            missing_keys
        )
        tie_result['warn_overcon_node_count'] = len(
            overcon_keys
        )
        tie_result['warn_missing_by_instance'] = (
            group_records_by_instance(
                records_subset(
                    secondary_records,
                    missing_keys,
                )
            )
        )
        tie_result[
            'warn_missing_coordinate_bounds'
        ] = coordinate_bounds(
            records_subset(
                secondary_records,
                missing_keys,
            )
        )
        tie_result[
            'warn_tied_candidate_coordinate_bounds'
        ] = coordinate_bounds(
            records_subset(
                secondary_records,
                tied_candidate_keys,
            )
        )
        tie_result[
            'geometry_relation_all_secondary_to_master'
        ] = geometry_relation(
            secondary_records,
            master_records,
        )
        tie_result[
            'geometry_relation_missing_to_master'
        ] = geometry_relation(
            records_subset(
                secondary_records,
                missing_keys,
            ),
            master_records,
        )

    return result


def summarize_duplicate_map(duplicate_map):
    result = []

    for key in sorted(duplicate_map.keys()):
        result.append({
            'instance': key[0],
            'label': key[1],
            'ties': sorted(duplicate_map[key]),
        })

    return result


def summarize_duplicate_pairs(duplicate_map):
    pair_counts = {}

    for key in duplicate_map:
        names = sorted(duplicate_map[key])

        for index in range(len(names)):
            for other_index in range(index + 1, len(names)):
                pair = (
                    names[index],
                    names[other_index],
                )
                pair_counts[pair] = (
                    pair_counts.get(pair, 0) + 1
                )

    result = []

    for pair in sorted(pair_counts.keys()):
        result.append({
            'tie_a': pair[0],
            'tie_b': pair[1],
            'shared_secondary_node_count': pair_counts[pair],
        })

    result.sort(
        key=lambda item: (
            -item['shared_secondary_node_count'],
            item['tie_a'],
            item['tie_b'],
        )
    )

    return result


def orientation_summary(odb_warning_sets):
    data = odb_warning_sets[
        'element_sets'
    ].get(WARN_ORIENTATION_SET)

    if data is None:
        return {
            'set_found': False,
            'unique_count': 0,
            'by_instance': {},
        }

    return {
        'set_found': True,
        'unique_count': data['unique_count'],
        'raw_count': data['raw_count'],
        'by_instance': data['by_instance'],
        'collisions': data['collisions'],
    }


def repair_gate(topology_result, orientation_result):
    new_ties = topology_result['new_gs_ties']
    missing_total = 0
    new_overlap_count = topology_result[
        'all_tie_secondary_overlap'
    ][
        'duplicates_involving_new_gs_ties_count'
    ]
    errors = list(topology_result['errors'])

    for tie_name in NEW_GS_TIES:
        tie_data = new_ties[tie_name]

        if tie_data['warn_missing_node_count'] is not None:
            missing_total += tie_data[
                'warn_missing_node_count'
            ]

        errors.extend([
            '%s: %s' % (tie_name, error)
            for error in tie_data['errors']
        ])

    topology_map_complete = (
        not errors
        and missing_total == 1052
    )

    return {
        'topology_map_complete': topology_map_complete,
        'mapped_missing_node_total': missing_total,
        'expected_missing_node_total': 1052,
        'new_gs_tie_duplicate_secondary_node_count': (
            new_overlap_count
        ),
        'orientation_warn_element_count': (
            orientation_result['unique_count']
        ),
        'errors': errors,
        'repair_authorized': topology_map_complete,
        'full_analysis_authorized': False,
        'next_action': (
            'GENERATE_TARGETED_GS_TIE_REPAIR'
            if topology_map_complete
            else 'REFINE_TOPOLOGY_PROBE'
        ),
    }


def limited_list(values, limit=60):
    values = list(values)

    if len(values) <= limit:
        return values

    half = limit // 2

    return (
        values[:half]
        + ['...']
        + values[-half:]
    )


def sanitize_for_report(value, key_name=''):
    if isinstance(value, dict):
        result = {}

        for key in sorted(value.keys()):
            if key == 'records':
                continue

            result[key] = sanitize_for_report(
                value[key],
                safe_str(key),
            )

        return result

    if isinstance(value, set):
        return limited_list(sorted(value))

    if isinstance(value, list):
        sanitized = [
            sanitize_for_report(item)
            for item in value
        ]

        if len(sanitized) > 100:
            return limited_list(sanitized, 100)

        return sanitized

    return value


def mapping_lines(value, indent=''):
    lines = []

    if value is None:
        lines.append(indent + 'NONE')
        return lines

    if isinstance(value, dict):
        for key in sorted(value.keys()):
            item = value[key]

            if isinstance(item, dict):
                lines.append(indent + safe_str(key) + ':')
                lines.extend(
                    mapping_lines(item, indent + '  ')
                )
            else:
                lines.append(
                    indent
                    + safe_str(key)
                    + ': '
                    + safe_str(item)
                )
    else:
        lines.append(indent + safe_str(value))

    return lines


def render_report(
    status,
    current_cae,
    odb_warning_sets,
    topology_result,
    orientation_result,
    gate,
    failure_text,
):
    separator = '=' * 118
    lines = []

    lines.append(separator)
    lines.append(
        'UCFT T360 GS BUCKLE STAGE 7 '
        'CONSTRAINT TOPOLOGY MAP v1'
    )
    lines.append('Status: %s' % status)
    lines.append('Time: %s' % safe_str(datetime.datetime.now()))
    lines.append(separator)
    lines.append('')

    lines.append('SCOPE / SAFETY')
    lines.append('-' * 118)
    lines.append('Current CAE: %s' % current_cae)
    lines.append('Model: %s' % MODEL_NAME)
    lines.append('ODB: %s' % ODB_PATH)
    lines.append('Read-only audit: TRUE')
    lines.append('Model/Job edited: FALSE')
    lines.append('KeywordBlock edited/synchronized: FALSE')
    lines.append('CAE save/saveAs called: FALSE')
    lines.append('Data Check or analysis submitted: FALSE')
    lines.append('')

    sections = [
        (
            'ODB WARN* SETS WITH INSTANCE IDENTITY',
            odb_warning_sets,
        ),
        (
            'TIE SECONDARY OVERLAP AND GS-UHPC MAP',
            topology_result,
        ),
        (
            'ORIENTATION WARNING MAP',
            orientation_result,
        ),
        (
            'REPAIR READINESS GATE',
            gate,
        ),
    ]

    for title, value in sections:
        lines.append(title)
        lines.append('-' * 118)
        lines.extend(
            mapping_lines(
                sanitize_for_report(value),
                '  ',
            )
        )
        lines.append('')

    lines.append('INTERPRETATION RULES')
    lines.append('-' * 118)
    lines.append(
        '1. DAT aggregate counts remain authoritative: '
        '1052 missing-intersection nodes and 316 repeated Tie-secondary nodes.'
    )
    lines.append(
        '2. The Stage-6 ODB counts 526 and 6 collapsed identical labels '
        'across different instances; this Stage preserves member-level '
        'instance identity.'
    )
    lines.append(
        '3. Existing base-model repeated-secondary warnings are separated '
        'from duplicates involving the four new GS-UHPC Ties.'
    )
    lines.append(
        '4. No repair is applied in this Stage.'
    )
    lines.append('')

    lines.append('FAILURE')
    lines.append('-' * 118)
    lines.append(failure_text if failure_text else 'NONE')
    lines.append('')

    lines.append('FINAL DECISION')
    lines.append('-' * 118)

    if status == 'PASS':
        lines.append('TOPOLOGY_MAP_EXECUTION_PASS = TRUE')
        lines.append(
            'TOPOLOGY_MAP_COMPLETE = %s'
            % safe_str(
                gate['topology_map_complete']
            ).upper()
        )
        lines.append(
            'TARGETED_REPAIR_AUTHORIZED = %s'
            % safe_str(
                gate['repair_authorized']
            ).upper()
        )
        lines.append('FULL_ANALYSIS_AUTHORIZED = FALSE')
        lines.append(
            'NEXT_ACTION = %s'
            % gate['next_action']
        )
    else:
        lines.append('TOPOLOGY_MAP_EXECUTION_PASS = FALSE')
        lines.append('TOPOLOGY_MAP_COMPLETE = FALSE')
        lines.append('TARGETED_REPAIR_AUTHORIZED = FALSE')
        lines.append('FULL_ANALYSIS_AUTHORIZED = FALSE')
        lines.append('NEXT_ACTION = DIAGNOSE_STAGE7_FAILURE')

    lines.append('CAE_SAVED_BY_SCRIPT = FALSE')
    lines.append('ANALYSIS_SUBMITTED = FALSE')
    lines.append(separator)

    return '\n'.join(lines) + '\n'


def main():
    ensure_dir(WORK_DIR)

    stamp = now_stamp()
    report_path = os.path.join(
        WORK_DIR,
        REPORT_PREFIX + '_' + stamp + '.txt',
    )

    current_cae = safe_str(
        safe_getattr(mdb, 'pathName', '')
    )
    odb_warning_sets = None
    topology_result = None
    orientation_result = None
    gate = None
    failure_text = None

    try:
        current_norm = os.path.normcase(
            os.path.abspath(current_cae)
        )
        expected_norm = os.path.normcase(
            os.path.abspath(EXPECTED_CAE)
        )

        if current_norm != expected_norm:
            raise RuntimeError(
                'Current CAE=%s; expected=%s.'
                % (
                    current_cae,
                    EXPECTED_CAE,
                )
            )

        if MODEL_NAME not in repo_keys(mdb.models):
            raise RuntimeError(
                'Required Model missing: %s.'
                % MODEL_NAME
            )

        progress(
            'Reading ODB Warn* sets with member-level instance identity...'
        )
        odb_warning_sets = inspect_odb_warning_sets()

        if not odb_warning_sets['opened']:
            raise RuntimeError(
                'Could not open Data Check ODB:\n'
                + '\n'.join(
                    odb_warning_sets['errors']
                )
            )

        progress(
            'Mapping all Tie secondary-node overlaps and four GS-UHPC Ties...'
        )
        topology_result = tie_topology(
            mdb.models[MODEL_NAME],
            odb_warning_sets,
        )

        progress(
            'Mapping orientation warning elements by instance...'
        )
        orientation_result = orientation_summary(
            odb_warning_sets
        )

        gate = repair_gate(
            topology_result,
            orientation_result,
        )

        report = render_report(
            'PASS',
            current_cae,
            odb_warning_sets,
            topology_result,
            orientation_result,
            gate,
            failure_text,
        )
        write_new_text(report_path, report)

        print('=' * 118)
        print(
            'UCFT T360 GS BUCKLE STAGE 7 '
            'CONSTRAINT TOPOLOGY MAP: PASS'
        )
        print(
            'Mapped missing-intersection nodes: %d / 1052'
            % gate['mapped_missing_node_total']
        )
        print(
            'Repeated secondary nodes involving new GS Ties: %d'
            % gate[
                'new_gs_tie_duplicate_secondary_node_count'
            ]
        )
        print(
            'TOPOLOGY_MAP_COMPLETE = %s'
            % safe_str(
                gate['topology_map_complete']
            ).upper()
        )
        print(
            'TARGETED_REPAIR_AUTHORIZED = %s'
            % safe_str(
                gate['repair_authorized']
            ).upper()
        )
        print('FULL_ANALYSIS_AUTHORIZED = FALSE')
        print('NEXT_ACTION = %s' % gate['next_action'])
        print('Report: %s' % report_path)
        print('MODEL_OR_JOB_EDITED = FALSE')
        print('ANALYSIS_SUBMITTED = FALSE')
        print('=' * 118)

    except Exception:
        failure_text = traceback.format_exc()

        if gate is None:
            gate = {
                'topology_map_complete': False,
                'repair_authorized': False,
                'full_analysis_authorized': False,
                'next_action': 'DIAGNOSE_STAGE7_FAILURE',
            }

        report = render_report(
            'FAIL',
            current_cae,
            odb_warning_sets,
            topology_result,
            orientation_result,
            gate,
            failure_text,
        )

        try:
            write_new_text(report_path, report)
        except Exception:
            pass

        print('=' * 118)
        print(
            'UCFT T360 GS BUCKLE STAGE 7 '
            'CONSTRAINT TOPOLOGY MAP: FAIL'
        )
        print(failure_text)
        print('Report: %s' % report_path)
        print('TARGETED_REPAIR_AUTHORIZED = FALSE')
        print('FULL_ANALYSIS_AUTHORIZED = FALSE')
        print('MODEL_OR_JOB_EDITED = FALSE')
        print('ANALYSIS_SUBMITTED = FALSE')
        print('=' * 118)


main()

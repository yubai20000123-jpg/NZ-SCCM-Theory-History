# -*- coding: ascii -*-
from __future__ import print_function

import math
import os
import traceback

from abaqus import mdb


EXPECTED_CAE_PATH = r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'

MODEL_SPECS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT'),
)

TARGET_PART_SPECS = (
    ('T120_NATIVE', 'c-s-shell'),
    ('T360_NATIVE', 'c-s-shell'),
    ('T120_NATIVE', 'c-s-shell-Copy2'),
    ('T120_NATIVE', 'c-s-shell-Copy'),
)

DATUM_TARGET_PART_SPECS = (
    ('T120_NATIVE', 'c-s-shell'),
    ('T360_NATIVE', 'c-s-shell'),
    ('T120_NATIVE', 'c-s-shell-Copy2'),
)

EXPECTED_DATUM_FEATURE_NAMES = tuple(
    ['Datum plane-%d' % index for index in range(1, 22)])

EXPECTED_PARTITION_NAMED_FEATURE_COUNT = 12
EXPECTED_ALIGNED_DATUM_TRACE_COUNT = 12
EXPECTED_CROSSING_ONLY_DATUM_COUNT = 9

TOLERANCE_PROFILES = (
    (
        'STRICT',
        {
            'coordinate_mm': 1.0e-8,
            'plane_mm': 1.0e-8,
            'normal': 1.0e-10,
            'area_abs_mm2': 1.0e-6,
            'area_rel': 1.0e-12,
            'centroid_mm': 1.0e-8,
            'bbox_mm': 1.0e-8,
            'edge_length_mm': 1.0e-8,
            'curvature_per_mm': 1.0e-12,
            'dimensionless': 1.0e-10,
        },
    ),
    (
        'BASE',
        {
            'coordinate_mm': 1.0e-6,
            'plane_mm': 1.0e-6,
            'normal': 1.0e-8,
            'area_abs_mm2': 1.0e-4,
            'area_rel': 1.0e-10,
            'centroid_mm': 1.0e-6,
            'bbox_mm': 1.0e-6,
            'edge_length_mm': 1.0e-6,
            'curvature_per_mm': 1.0e-10,
            'dimensionless': 1.0e-8,
        },
    ),
    (
        'RELAXED',
        {
            'coordinate_mm': 1.0e-4,
            'plane_mm': 1.0e-4,
            'normal': 1.0e-6,
            'area_abs_mm2': 1.0e-2,
            'area_rel': 1.0e-8,
            'centroid_mm': 1.0e-4,
            'bbox_mm': 1.0e-4,
            'edge_length_mm': 1.0e-4,
            'curvature_per_mm': 1.0e-8,
            'dimensionless': 1.0e-6,
        },
    ),
)

MAX_COMPONENT_DETAIL_RECORDS = 40
MAX_DISTRIBUTION_DETAIL_RECORDS = 80

ANALYSIS_SHELL_PART_SPECS = (
    ('T120_ANALYSIS', 'C-S-SHELL'),
    ('T360_ANALYSIS', 'C-S-SHELL'),
)

EXPECTED_GEOMETRY_COUNTS = {
    'T120_NATIVE/c-s-shell': (702, 1458, 756),
    'T360_NATIVE/c-s-shell': (494, 1026, 532),
    'T120_NATIVE/c-s-shell-Copy2': (702, 1458, 756),
    'T120_NATIVE/c-s-shell-Copy': (702, 1458, 756),
}


FACE_RECORD_REQUIRED_KEYS = (
    'index',
    'point_on_structure',
    'centroid_structure',
    'size_structure',
    'normal_default_structure',
    'normal_centroid_structure',
    'edge_ids_structure',
    'vertex_ids_structure',
    'adjacency_structure',
    'point_on',
    'centroid',
    'area',
    'normal_default',
    'normal_centroid',
    'canonical_normal',
    'plane_offset',
    'principal_class',
    'edge_ids',
    'vertex_ids',
    'adjacent_indices',
    'bbox',
    'max_vertex_plane_residual',
    'point_on_plane_residual',
    'normal_component_delta_max',
    'runtime_valid',
)

CURRENT_STAGE = 'INITIALIZATION'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_FEATURE_NAME = 'NONE'
CURRENT_FEATURE_ID = -1
CURRENT_DATUM_ID = -1
CURRENT_FACE_INDEX = -1
CURRENT_EDGE_INDEX = -1
CURRENT_VERTEX_INDEX = -1
CURRENT_MATCH_GROUP = 'NONE'


class AuditContractError(Exception):
    pass


class SafetyViolationError(Exception):
    pass


def set_context(stage, object_type, model_name, part_name,
                feature_name, feature_id, datum_id,
                face_index, edge_index, vertex_index,
                match_group):
    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_PART_NAME
    global CURRENT_FEATURE_NAME
    global CURRENT_FEATURE_ID
    global CURRENT_DATUM_ID
    global CURRENT_FACE_INDEX
    global CURRENT_EDGE_INDEX
    global CURRENT_VERTEX_INDEX
    global CURRENT_MATCH_GROUP

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_PART_NAME = part_name
    CURRENT_FEATURE_NAME = feature_name
    CURRENT_FEATURE_ID = feature_id
    CURRENT_DATUM_ID = datum_id
    CURRENT_FACE_INDEX = face_index
    CURRENT_EDGE_INDEX = edge_index
    CURRENT_VERTEX_INDEX = vertex_index
    CURRENT_MATCH_GROUP = match_group


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def format_values(values):
    if not values:
        return 'NONE'
    return ';'.join([str(value) for value in values])


def format_float(value):
    return '%.12g' % float(value)


def format_vector(vector):
    if vector is None:
        return 'NOT_AVAILABLE'
    return '(%s,%s,%s)' % (
        format_float(vector[0]),
        format_float(vector[1]),
        format_float(vector[2]),
    )


def format_bbox(bbox_value):
    if bbox_value is None:
        return 'NOT_AVAILABLE'
    return 'LOW=%s;HIGH=%s' % (
        format_vector(bbox_value[0]),
        format_vector(bbox_value[1]),
    )


def format_key_value_pairs(pairs):
    if not pairs:
        return 'NONE'
    values = []
    for key, value in pairs:
        values.append('%s=%s' % (str(key), str(value)))
    return ';'.join(values)


def canonical_path(path_name):
    return os.path.normcase(
        os.path.normpath(os.path.abspath(path_name)))


def type_descriptor(value):
    value_type = type(value)
    module_name = value_type.__module__
    type_name = value_type.__name__
    if module_name:
        return module_name + '.' + type_name
    return type_name


def structure_signature(value, depth):
    descriptor = type_descriptor(value)
    if depth >= 2:
        return descriptor
    if isinstance(value, tuple):
        item_signatures = []
        for item in value:
            item_signatures.append(
                structure_signature(item, depth + 1))
        return '%s[%d](%s)' % (
            descriptor,
            len(value),
            ','.join(item_signatures),
        )
    if isinstance(value, list):
        item_signatures = []
        for item in value:
            item_signatures.append(
                structure_signature(item, depth + 1))
        return '%s[%d](%s)' % (
            descriptor,
            len(value),
            ','.join(item_signatures),
        )
    if isinstance(value, dict):
        keys = sorted(value.keys())
        return '%s[%d](KEYS=%s)' % (
            descriptor,
            len(keys),
            format_values(keys),
        )
    return descriptor


def add_count(counts, key):
    counts[key] = counts.get(key, 0) + 1


def sorted_count_pairs(counts):
    pairs = []
    for key in sorted(counts.keys()):
        pairs.append((key, counts[key]))
    return pairs


def is_number(value):
    return isinstance(value, (int, long, float))


def is_finite_number(value):
    if not is_number(value):
        return False
    numeric_value = float(value)
    if math.isnan(numeric_value):
        return False
    if math.isinf(numeric_value):
        return False
    return True


def vector3_or_none(value):
    if not isinstance(value, tuple):
        return None
    if len(value) != 3:
        return None
    values = []
    for item in value:
        if not is_finite_number(item):
            return None
        values.append(float(item))
    return tuple(values)


def coordinate_vector3_or_none(value):
    direct_value = vector3_or_none(value)
    if direct_value is not None:
        return direct_value
    if not isinstance(value, tuple):
        return None
    if len(value) < 1:
        return None
    return vector3_or_none(value[0])


def integer_tuple_or_none(value):
    if not isinstance(value, tuple):
        return None
    values = []
    for item in value:
        if not isinstance(item, (int, long)):
            return None
        values.append(int(item))
    return tuple(values)


def vector_subtract(left, right):
    return (
        left[0] - right[0],
        left[1] - right[1],
        left[2] - right[2],
    )


def vector_scale(vector, scale_value):
    return (
        vector[0] * scale_value,
        vector[1] * scale_value,
        vector[2] * scale_value,
    )


def vector_dot(left, right):
    return (
        left[0] * right[0] +
        left[1] * right[1] +
        left[2] * right[2]
    )


def vector_length(vector):
    return math.sqrt(vector_dot(vector, vector))


def distance_between(left, right):
    return vector_length(vector_subtract(left, right))


def normalize_vector_or_none(vector):
    length_value = vector_length(vector)
    if length_value <= 0.0:
        return None
    return vector_scale(vector, 1.0 / length_value)


def canonical_normal_or_none(normal_vector):
    unit_normal = normalize_vector_or_none(normal_vector)
    if unit_normal is None:
        return None
    flip = False
    for component in unit_normal:
        if abs(component) > 1.0e-14:
            if component < 0.0:
                flip = True
            break
    if flip:
        return vector_scale(unit_normal, -1.0)
    return unit_normal


def principal_class(normal_vector, tolerance):
    if normal_vector is None:
        return 'UNRESOLVED'
    absolute_values = (
        abs(normal_vector[0]),
        abs(normal_vector[1]),
        abs(normal_vector[2]),
    )
    maximum_value = max(absolute_values)
    maximum_index = absolute_values.index(maximum_value)
    for index in range(3):
        if index == maximum_index:
            if abs(absolute_values[index] - 1.0) > tolerance:
                return 'GENERAL'
        else:
            if absolute_values[index] > tolerance:
                return 'GENERAL'
    if maximum_index == 0:
        return 'X'
    if maximum_index == 1:
        return 'Y'
    return 'Z'


def quantize(value, tolerance):
    return int(round(float(value) / float(tolerance)))


def profile_by_name(profile_name):
    for candidate_name, profile in TOLERANCE_PROFILES:
        if candidate_name == profile_name:
            return profile
    raise KeyError(profile_name)


def model_name_by_label(model_label):
    for candidate_label, model_name in MODEL_SPECS:
        if candidate_label == model_label:
            return model_name
    raise KeyError(model_label)


def target_part_names_by_model_label(model_label):
    names = []
    safety_specs = TARGET_PART_SPECS + ANALYSIS_SHELL_PART_SPECS
    for candidate_label, part_name in safety_specs:
        if candidate_label == model_label:
            names.append(part_name)
    return tuple(sorted(names))


def part_spec_key(model_label, part_name):
    return '%s/%s' % (model_label, part_name)


def capture_safety_snapshot():
    snapshot = {
        'model_names': tuple(sorted(mdb.models.keys())),
        'job_names': tuple(sorted(mdb.jobs.keys())),
        'mdb_path_name': mdb.pathName,
        'working_directory': os.getcwd(),
        'models': {},
    }

    for model_label, model_name in MODEL_SPECS:
        if model_name not in mdb.models:
            continue
        model = mdb.models[model_name]
        assembly = model.rootAssembly
        model_snapshot = {
            'part_names': tuple(sorted(model.parts.keys())),
            'instance_names': tuple(sorted(assembly.instances.keys())),
            'assembly_feature_names':
                tuple(sorted(assembly.features.keys())),
            'assembly_feature_ids':
                tuple(sorted(assembly.featuresById.keys())),
            'target_parts': {},
        }
        for part_name in target_part_names_by_model_label(model_label):
            if part_name not in model.parts:
                continue
            part = model.parts[part_name]
            model_snapshot['target_parts'][part_name] = {
                'feature_names': tuple(sorted(part.features.keys())),
                'feature_ids': tuple(sorted(part.featuresById.keys())),
                'datum_keys': tuple(sorted(part.datums.keys())),
                'set_names': tuple(sorted(part.sets.keys())),
                'surface_names': tuple(sorted(part.surfaces.keys())),
            }
        snapshot['models'][model_label] = model_snapshot

    return snapshot


def print_safety_snapshot(prefix, snapshot):
    print('%s_MODEL_NAMES=%s' % (
        prefix,
        format_values(snapshot['model_names'])))
    print('%s_JOB_NAMES=%s' % (
        prefix,
        format_values(snapshot['job_names'])))
    print('%s_MDB_PATH_NAME=%s' % (
        prefix,
        snapshot['mdb_path_name']))
    print('%s_WORKING_DIRECTORY=%s' % (
        prefix,
        snapshot['working_directory']))

    for model_label in sorted(snapshot['models'].keys()):
        model_snapshot = snapshot['models'][model_label]
        print('%s_%s_PART_NAMES=%s' % (
            prefix,
            model_label,
            format_values(model_snapshot['part_names'])))
        print('%s_%s_INSTANCE_NAMES=%s' % (
            prefix,
            model_label,
            format_values(model_snapshot['instance_names'])))
        print('%s_%s_ASSEMBLY_FEATURE_NAMES=%s' % (
            prefix,
            model_label,
            format_values(model_snapshot['assembly_feature_names'])))
        print('%s_%s_ASSEMBLY_FEATURE_IDS=%s' % (
            prefix,
            model_label,
            format_values(model_snapshot['assembly_feature_ids'])))

        for part_name in sorted(model_snapshot['target_parts'].keys()):
            part_snapshot = model_snapshot['target_parts'][part_name]
            base_name = '%s_%s_%s' % (
                prefix,
                model_label,
                part_name,
            )
            print('%s_PART_FEATURE_NAMES=%s' % (
                base_name,
                format_values(part_snapshot['feature_names'])))
            print('%s_PART_FEATURE_IDS=%s' % (
                base_name,
                format_values(part_snapshot['feature_ids'])))
            print('%s_PART_DATUM_KEYS=%s' % (
                base_name,
                format_values(part_snapshot['datum_keys'])))
            print('%s_PART_SET_NAMES=%s' % (
                base_name,
                format_values(part_snapshot['set_names'])))
            print('%s_PART_SURFACE_NAMES=%s' % (
                base_name,
                format_values(part_snapshot['surface_names'])))


def compare_safety_snapshots(before_snapshot, after_snapshot):
    differences = []

    for key in (
            'model_names',
            'job_names',
            'mdb_path_name',
            'working_directory'):
        if before_snapshot[key] != after_snapshot[key]:
            differences.append((
                'GLOBAL',
                key,
                before_snapshot[key],
                after_snapshot[key],
            ))

    all_model_labels = sorted(
        set(before_snapshot['models'].keys()) |
        set(after_snapshot['models'].keys()))

    for model_label in all_model_labels:
        if model_label not in before_snapshot['models']:
            differences.append((
                model_label,
                'model_snapshot',
                'MISSING_BEFORE',
                'PRESENT_AFTER',
            ))
            continue
        if model_label not in after_snapshot['models']:
            differences.append((
                model_label,
                'model_snapshot',
                'PRESENT_BEFORE',
                'MISSING_AFTER',
            ))
            continue

        before_model = before_snapshot['models'][model_label]
        after_model = after_snapshot['models'][model_label]
        for key in (
                'part_names',
                'instance_names',
                'assembly_feature_names',
                'assembly_feature_ids'):
            if before_model[key] != after_model[key]:
                differences.append((
                    model_label,
                    key,
                    before_model[key],
                    after_model[key],
                ))

        all_part_names = sorted(
            set(before_model['target_parts'].keys()) |
            set(after_model['target_parts'].keys()))
        for part_name in all_part_names:
            scope_name = '%s/%s' % (model_label, part_name)
            if part_name not in before_model['target_parts']:
                differences.append((
                    scope_name,
                    'part_snapshot',
                    'MISSING_BEFORE',
                    'PRESENT_AFTER',
                ))
                continue
            if part_name not in after_model['target_parts']:
                differences.append((
                    scope_name,
                    'part_snapshot',
                    'PRESENT_BEFORE',
                    'MISSING_AFTER',
                ))
                continue

            before_part = before_model['target_parts'][part_name]
            after_part = after_model['target_parts'][part_name]
            for key in (
                    'feature_names',
                    'feature_ids',
                    'datum_keys',
                    'set_names',
                    'surface_names'):
                if before_part[key] != after_part[key]:
                    differences.append((
                        scope_name,
                        key,
                        before_part[key],
                        after_part[key],
                    ))

    return differences


def print_safety_comparison(before_snapshot, after_snapshot):
    differences = compare_safety_snapshots(
        before_snapshot,
        after_snapshot)

    model_names_unchanged = (
        before_snapshot['model_names'] ==
        after_snapshot['model_names'])
    job_names_unchanged = (
        before_snapshot['job_names'] ==
        after_snapshot['job_names'])
    mdb_path_unchanged = (
        before_snapshot['mdb_path_name'] ==
        after_snapshot['mdb_path_name'])
    working_directory_unchanged = (
        before_snapshot['working_directory'] ==
        after_snapshot['working_directory'])

    category_status = {
        'part_names': True,
        'instance_names': True,
        'assembly_feature_names': True,
        'assembly_feature_ids': True,
        'feature_names': True,
        'feature_ids': True,
        'datum_keys': True,
        'set_names': True,
        'surface_names': True,
    }

    for difference in differences:
        difference_key = difference[1]
        if difference_key in category_status:
            category_status[difference_key] = False
        if difference_key == 'part_snapshot':
            category_status['feature_names'] = False
            category_status['feature_ids'] = False
            category_status['datum_keys'] = False
            category_status['set_names'] = False
            category_status['surface_names'] = False
        if difference_key == 'model_snapshot':
            for key in category_status:
                category_status[key] = False

    print('MODEL_NAMES_UNCHANGED=%s' %
          yes_no(model_names_unchanged))
    print('JOB_NAMES_UNCHANGED=%s' %
          yes_no(job_names_unchanged))
    print('MDB_PATH_NAME_UNCHANGED=%s' %
          yes_no(mdb_path_unchanged))
    print('WORKING_DIRECTORY_UNCHANGED=%s' %
          yes_no(working_directory_unchanged))
    print('PART_NAMES_UNCHANGED=%s' %
          yes_no(category_status['part_names']))
    print('INSTANCE_NAMES_UNCHANGED=%s' %
          yes_no(category_status['instance_names']))
    print('ASSEMBLY_FEATURE_NAMES_UNCHANGED=%s' %
          yes_no(category_status['assembly_feature_names']))
    print('ASSEMBLY_FEATURE_IDS_UNCHANGED=%s' %
          yes_no(category_status['assembly_feature_ids']))
    print('PART_FEATURE_NAMES_UNCHANGED=%s' %
          yes_no(category_status['feature_names']))
    print('PART_FEATURE_IDS_UNCHANGED=%s' %
          yes_no(category_status['feature_ids']))
    print('PART_DATUM_KEYS_UNCHANGED=%s' %
          yes_no(category_status['datum_keys']))
    print('PART_SET_NAMES_UNCHANGED=%s' %
          yes_no(category_status['set_names']))
    print('PART_SURFACE_NAMES_UNCHANGED=%s' %
          yes_no(category_status['surface_names']))

    if differences:
        print('READ_ONLY_INVARIANTS=FAIL')
        for scope_name, difference_key, before_value, after_value in differences:
            print('SAFETY_VIOLATION')
            print('SAFETY_DIFFERENCE_SCOPE=%s' % scope_name)
            print('SAFETY_DIFFERENCE_KEY=%s' % difference_key)
            print('SAFETY_BEFORE=%s' % str(before_value))
            print('SAFETY_AFTER=%s' % str(after_value))
        return False

    print('READ_ONLY_INVARIANTS=PASS')
    return True


def validate_exact_targets():
    print('EXACT_TARGET_VALIDATION_BEGIN')
    print('EXPECTED_CAE_PATH=%s' % EXPECTED_CAE_PATH)
    print('ACTUAL_CAE_PATH=%s' % mdb.pathName)
    path_match = (
        canonical_path(mdb.pathName) ==
        canonical_path(EXPECTED_CAE_PATH))
    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(path_match))
    if not path_match:
        raise AuditContractError('EXACT_CAE_PATH_MISMATCH')

    missing_models = []
    for model_label, model_name in MODEL_SPECS:
        present = model_name in mdb.models
        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(present)))
        if not present:
            missing_models.append('%s:%s' % (
                model_label,
                model_name))

    if missing_models:
        print('MISSING_MODEL_TARGETS=%s' %
              format_values(missing_models))
        print('CURRENT_MODEL_NAMES=%s' %
              format_values(tuple(sorted(mdb.models.keys()))))
        raise AuditContractError('EXACT_MODEL_TARGET_MISSING')

    missing_parts = []
    for model_label, part_name in TARGET_PART_SPECS:
        model_name = model_name_by_label(model_label)
        model = mdb.models[model_name]
        present = part_name in model.parts
        print('PART_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            part_name,
            yes_no(present)))
        if not present:
            missing_parts.append('%s:%s' % (
                model_label,
                part_name))

    if missing_parts:
        print('MISSING_PART_TARGETS=%s' %
              format_values(missing_parts))
        raise AuditContractError('EXACT_PART_TARGET_MISSING')

    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')


def part_by_spec(model_label, part_name):
    model_name = model_name_by_label(model_label)
    return mdb.models[model_name].parts[part_name]


def part_bbox_from_vertices(part):
    minimum_value = None
    maximum_value = None
    runtime_valid = True
    structure_counts = {}

    for vertex in part.vertices:
        set_context(
            'READ_VERTEX_POINT',
            'Vertex.pointOn',
            CURRENT_MODEL_NAME,
            CURRENT_PART_NAME,
            'NONE',
            -1,
            -1,
            -1,
            -1,
            vertex.index,
            'NONE')
        raw_point = vertex.pointOn
        add_count(structure_counts, structure_signature(raw_point, 0))
        point = coordinate_vector3_or_none(raw_point)
        if point is None:
            runtime_valid = False
            continue
        if minimum_value is None:
            minimum_value = point
            maximum_value = point
        else:
            minimum_value = (
                min(minimum_value[0], point[0]),
                min(minimum_value[1], point[1]),
                min(minimum_value[2], point[2]),
            )
            maximum_value = (
                max(maximum_value[0], point[0]),
                max(maximum_value[1], point[1]),
                max(maximum_value[2], point[2]),
            )

    if minimum_value is None:
        return {
            'bbox': None,
            'runtime_valid': False,
            'structure_counts': structure_counts,
        }

    return {
        'bbox': (minimum_value, maximum_value),
        'runtime_valid': runtime_valid,
        'structure_counts': structure_counts,
    }




def face_bbox_from_vertex_ids(part, vertex_ids):
    minimum_value = None
    maximum_value = None
    for vertex_id in vertex_ids:
        set_context(
            'READ_FACE_VERTEX_POINT',
            'Vertex.pointOn',
            CURRENT_MODEL_NAME,
            CURRENT_PART_NAME,
            'NONE',
            -1,
            -1,
            CURRENT_FACE_INDEX,
            -1,
            vertex_id,
            'NONE')
        point_value = coordinate_vector3_or_none(part.vertices[vertex_id].pointOn)
        if point_value is None:
            return None
        if minimum_value is None:
            minimum_value = point_value
            maximum_value = point_value
        else:
            minimum_value = (
                min(minimum_value[0], point_value[0]),
                min(minimum_value[1], point_value[1]),
                min(minimum_value[2], point_value[2]),
            )
            maximum_value = (
                max(maximum_value[0], point_value[0]),
                max(maximum_value[1], point_value[1]),
                max(maximum_value[2], point_value[2]),
            )
    if minimum_value is None:
        return None
    return (minimum_value, maximum_value)


def maximum_vertex_plane_residual(part, vertex_ids,
                                  canonical_normal,
                                  plane_offset):
    if vertex_ids is None:
        return None
    maximum_residual = 0.0
    for vertex_id in vertex_ids:
        vertex_point = coordinate_vector3_or_none(
            part.vertices[vertex_id].pointOn)
        if vertex_point is None:
            return None
        residual = abs(
            vector_dot(canonical_normal, vertex_point) -
            plane_offset)
        if residual > maximum_residual:
            maximum_residual = residual
    return maximum_residual


def normal_component_delta_max(left_normal, right_normal):
    if left_normal is None or right_normal is None:
        return None
    return max(
        abs(left_normal[0] - right_normal[0]),
        abs(left_normal[1] - right_normal[1]),
        abs(left_normal[2] - right_normal[2]))


def face_planar_under_profile(record, profile):
    if not record['runtime_valid']:
        return False
    if record['max_vertex_plane_residual'] is None:
        return False
    if record['point_on_plane_residual'] is None:
        return False
    if record['normal_component_delta_max'] is None:
        return False
    return (
        record['max_vertex_plane_residual'] <= profile['plane_mm'] and
        record['point_on_plane_residual'] <= profile['plane_mm'] and
        record['normal_component_delta_max'] <= profile['normal']
    )


def build_face_record(part, face):
    set_context(
        'READ_FACE_GEOMETRY',
        'Face',
        CURRENT_MODEL_NAME,
        CURRENT_PART_NAME,
        'NONE',
        -1,
        -1,
        face.index,
        -1,
        -1,
        'NONE')

    raw_point_on = face.pointOn
    raw_centroid = face.getCentroid()
    raw_area = face.getSize(printResults=False)
    raw_normal_default = face.getNormal()
    raw_edge_ids = face.getEdges()
    raw_vertex_ids = face.getVertices()
    adjacent_faces = face.getAdjacentFaces()

    point_on = coordinate_vector3_or_none(raw_point_on)
    centroid = coordinate_vector3_or_none(raw_centroid)

    raw_normal_centroid = None
    if centroid is not None:
        raw_normal_centroid = face.getNormal(point=centroid)

    normal_default = vector3_or_none(raw_normal_default)
    normal_centroid = vector3_or_none(raw_normal_centroid)

    canonical_normal_default = None
    if normal_default is not None:
        canonical_normal_default = canonical_normal_or_none(
            normal_default)

    canonical_normal_centroid = None
    if normal_centroid is not None:
        canonical_normal_centroid = canonical_normal_or_none(
            normal_centroid)

    edge_ids = integer_tuple_or_none(raw_edge_ids)
    vertex_ids = integer_tuple_or_none(raw_vertex_ids)

    area = None
    if is_finite_number(raw_area):
        area = float(raw_area)

    adjacent_indices = []
    for adjacent_face in adjacent_faces:
        adjacent_indices.append(int(adjacent_face.index))
    adjacent_indices = tuple(sorted(adjacent_indices))

    bbox_value = None
    if vertex_ids is not None:
        bbox_value = face_bbox_from_vertex_ids(part, vertex_ids)

    plane_offset = None
    principal = 'UNRESOLVED'
    if canonical_normal_centroid is not None and centroid is not None:
        plane_offset = vector_dot(
            canonical_normal_centroid,
            centroid)
        principal = principal_class(
            canonical_normal_centroid,
            1.0e-8)

    max_vertex_residual = None
    point_on_residual = None
    if (
            canonical_normal_centroid is not None and
            plane_offset is not None):
        max_vertex_residual = maximum_vertex_plane_residual(
            part,
            vertex_ids,
            canonical_normal_centroid,
            plane_offset)
        if point_on is not None:
            point_on_residual = abs(
                vector_dot(
                    canonical_normal_centroid,
                    point_on) -
                plane_offset)

    normal_delta = normal_component_delta_max(
        canonical_normal_default,
        canonical_normal_centroid)

    runtime_valid = (
        point_on is not None and
        centroid is not None and
        area is not None and
        canonical_normal_default is not None and
        canonical_normal_centroid is not None and
        edge_ids is not None and
        vertex_ids is not None and
        bbox_value is not None and
        plane_offset is not None and
        max_vertex_residual is not None and
        point_on_residual is not None and
        normal_delta is not None
    )

    return {
        'index': int(face.index),
        'point_on_structure': structure_signature(
            raw_point_on, 0),
        'centroid_structure': structure_signature(
            raw_centroid, 0),
        'size_structure': structure_signature(
            raw_area, 0),
        'normal_default_structure': structure_signature(
            raw_normal_default, 0),
        'normal_centroid_structure': structure_signature(
            raw_normal_centroid, 0),
        'edge_ids_structure': structure_signature(
            raw_edge_ids, 0),
        'vertex_ids_structure': structure_signature(
            raw_vertex_ids, 0),
        'adjacency_structure': structure_signature(
            adjacent_faces, 0),
        'point_on': point_on,
        'centroid': centroid,
        'area': area,
        'normal_default': normal_default,
        'normal_centroid': normal_centroid,
        'canonical_normal': canonical_normal_centroid,
        'plane_offset': plane_offset,
        'principal_class': principal,
        'edge_ids': edge_ids,
        'vertex_ids': vertex_ids,
        'adjacent_indices': adjacent_indices,
        'bbox': bbox_value,
        'max_vertex_plane_residual': max_vertex_residual,
        'point_on_plane_residual': point_on_residual,
        'normal_component_delta_max': normal_delta,
        'runtime_valid': runtime_valid,
    }


def face_record_schema_missing_keys(record):
    missing = []
    for key in FACE_RECORD_REQUIRED_KEYS:
        if key not in record:
            missing.append(key)
    return tuple(missing)






def edge_straight_under_profile(edge_record, profile):
    if edge_record['length'] is None:
        return False
    if edge_record['chord_length'] is None:
        return False
    tolerance = profile['edge_length_mm']
    return abs(
        edge_record['length'] -
        edge_record['chord_length']) <= tolerance


def build_edge_record(part, edge):
    set_context(
        'READ_EDGE_GEOMETRY',
        'Edge',
        CURRENT_MODEL_NAME,
        CURRENT_PART_NAME,
        'NONE',
        -1,
        -1,
        -1,
        edge.index,
        -1,
        'NONE')

    raw_point_on = edge.pointOn
    raw_length = edge.getSize(printResults=False)
    raw_vertex_ids = edge.getVertices()
    raw_face_ids = edge.getFaces()

    point_on = coordinate_vector3_or_none(raw_point_on)
    length_value = None
    if is_finite_number(raw_length):
        length_value = float(raw_length)
    vertex_ids = integer_tuple_or_none(raw_vertex_ids)
    face_ids = integer_tuple_or_none(raw_face_ids)

    endpoint_values = None
    chord_length = None
    if vertex_ids is not None and len(vertex_ids) == 2:
        first_point = coordinate_vector3_or_none(
            part.vertices[vertex_ids[0]].pointOn)
        second_point = coordinate_vector3_or_none(
            part.vertices[vertex_ids[1]].pointOn)
        if first_point is not None and second_point is not None:
            endpoint_values = (first_point, second_point)
            chord_length = distance_between(first_point, second_point)

    runtime_valid = (
        point_on is not None and
        length_value is not None and
        vertex_ids is not None and
        face_ids is not None
    )

    return {
        'index': int(edge.index),
        'point_on_structure': structure_signature(raw_point_on, 0),
        'length_structure': structure_signature(raw_length, 0),
        'vertex_ids_structure': structure_signature(raw_vertex_ids, 0),
        'face_ids_structure': structure_signature(raw_face_ids, 0),
        'point_on': point_on,
        'length': length_value,
        'vertex_ids': vertex_ids,
        'face_ids': face_ids,
        'endpoints': endpoint_values,
        'chord_length': chord_length,
        'runtime_valid': runtime_valid,
    }






def area_quantum(area_value, profile):
    relative_value = abs(area_value) * profile['area_rel']
    return max(profile['area_abs_mm2'], relative_value)


def absolute_face_signature(record, profile):
    if not record['runtime_valid']:
        return None
    if not face_planar_under_profile(record, profile):
        return None
    normal_value = record['canonical_normal']
    centroid_value = record['centroid']
    bbox_value = record['bbox']
    area_value = record['area']
    return (
        'PLANAR',
        tuple([
            quantize(component, profile['normal'])
            for component in normal_value]),
        quantize(record['plane_offset'], profile['plane_mm']),
        quantize(area_value, area_quantum(area_value, profile)),
        tuple([
            quantize(component, profile['centroid_mm'])
            for component in centroid_value]),
        tuple([
            quantize(component, profile['bbox_mm'])
            for component in bbox_value[0] + bbox_value[1]]),
        len(record['edge_ids']),
        len(record['vertex_ids']),
    )


def normalized_coordinate(value, low_value, high_value):
    span = high_value - low_value
    if abs(span) <= 0.0:
        return None
    return (value - low_value) / span


def normalized_bbox_values(face_bbox, part_bbox):
    values = []
    for axis in range(3):
        low_value = normalized_coordinate(
            face_bbox[0][axis],
            part_bbox[0][axis],
            part_bbox[1][axis])
        high_value = normalized_coordinate(
            face_bbox[1][axis],
            part_bbox[0][axis],
            part_bbox[1][axis])
        if low_value is None or high_value is None:
            return None
        values.append(low_value)
        values.append(high_value)
    return tuple(values)


def normalized_area_scale(record, part_bbox):
    spans = (
        part_bbox[1][0] - part_bbox[0][0],
        part_bbox[1][1] - part_bbox[0][1],
        part_bbox[1][2] - part_bbox[0][2],
    )
    if record['principal_class'] == 'X':
        return spans[1] * spans[2]
    if record['principal_class'] == 'Y':
        return spans[0] * spans[2]
    if record['principal_class'] == 'Z':
        return spans[0] * spans[1]
    return None


def normalized_face_signature(record, profile, part_bbox):
    if not record['runtime_valid']:
        return None
    if not face_planar_under_profile(record, profile):
        return None
    if part_bbox is None:
        return None
    if record['principal_class'] not in ('X', 'Y', 'Z'):
        return None

    centroid_values = []
    for axis in range(3):
        normalized_value = normalized_coordinate(
            record['centroid'][axis],
            part_bbox[0][axis],
            part_bbox[1][axis])
        if normalized_value is None:
            return None
        centroid_values.append(normalized_value)

    normalized_bbox = normalized_bbox_values(
        record['bbox'],
        part_bbox)
    if normalized_bbox is None:
        return None

    area_scale = normalized_area_scale(record, part_bbox)
    if area_scale is None or area_scale <= 0.0:
        return None
    normalized_area = record['area'] / area_scale
    dimensionless_tolerance = profile['dimensionless']

    return (
        'PLANAR_NORMALIZED',
        record['principal_class'],
        tuple([
            quantize(component, profile['normal'])
            for component in record['canonical_normal']]),
        quantize(normalized_area, dimensionless_tolerance),
        tuple([
            quantize(component, dimensionless_tolerance)
            for component in centroid_values]),
        tuple([
            quantize(component, dimensionless_tolerance)
            for component in normalized_bbox]),
        len(record['edge_ids']),
        len(record['vertex_ids']),
    )



def cluster_coordinate_levels(values, tolerance):
    levels = []
    sorted_values = sorted(values)
    for value in sorted_values:
        if not levels:
            levels.append(float(value))
        elif abs(float(value) - levels[-1]) > tolerance:
            levels.append(float(value))
    return tuple(levels)


def coordinate_level_rank(value, levels, tolerance):
    matched_rank = None
    for rank_index in range(len(levels)):
        if abs(float(value) - levels[rank_index]) <= tolerance:
            if matched_rank is not None:
                return None
            matched_rank = rank_index
    return matched_rank


def build_coordinate_rank_context(part, profile):
    coordinate_tolerance = profile['coordinate_mm']
    values_by_axis = [[], [], []]
    vertex_points = {}

    for vertex in part.vertices:
        raw_point = vertex.pointOn
        point = coordinate_vector3_or_none(raw_point)
        if point is None:
            return {
                'runtime_valid': False,
                'levels': ((), (), ()),
                'vertex_ranks': {},
                'invalid_vertex_indices': (int(vertex.index),),
            }
        vertex_index = int(vertex.index)
        vertex_points[vertex_index] = point
        for axis in range(3):
            values_by_axis[axis].append(point[axis])

    levels = []
    for axis in range(3):
        levels.append(cluster_coordinate_levels(
            values_by_axis[axis],
            coordinate_tolerance))
    levels = tuple(levels)

    vertex_ranks = {}
    invalid_vertex_indices = []
    for vertex_index in sorted(vertex_points.keys()):
        point = vertex_points[vertex_index]
        rank_triplet = []
        valid = True
        for axis in range(3):
            rank_value = coordinate_level_rank(
                point[axis],
                levels[axis],
                coordinate_tolerance)
            if rank_value is None:
                valid = False
                break
            rank_triplet.append(rank_value)
        if valid:
            vertex_ranks[vertex_index] = tuple(rank_triplet)
        else:
            invalid_vertex_indices.append(vertex_index)

    return {
        'runtime_valid': len(invalid_vertex_indices) == 0,
        'levels': levels,
        'vertex_ranks': vertex_ranks,
        'invalid_vertex_indices': tuple(invalid_vertex_indices),
    }


def rank_topology_face_signature(record, rank_context):
    if not record['runtime_valid']:
        return None
    if not rank_context['runtime_valid']:
        return None
    if record['principal_class'] not in ('X', 'Y', 'Z'):
        return None
    if record['vertex_ids'] is None:
        return None
    if record['edge_ids'] is None:
        return None

    vertex_rank_triplets = []
    for vertex_id in record['vertex_ids']:
        if vertex_id not in rank_context['vertex_ranks']:
            return None
        vertex_rank_triplets.append(
            rank_context['vertex_ranks'][vertex_id])

    return (
        'PLANAR_RANK_TOPOLOGY',
        record['principal_class'],
        tuple(sorted(vertex_rank_triplets)),
        len(record['edge_ids']),
        len(record['vertex_ids']),
        len(record['adjacent_indices']),
    )


def build_rank_topology_signature_map(records, rank_context):
    signature_map = {}
    unsupported_indices = []
    for record in records:
        signature = rank_topology_face_signature(
            record,
            rank_context)
        if signature is None:
            unsupported_indices.append(record['index'])
            continue
        signature_map.setdefault(signature, []).append(
            record['index'])
    for signature in signature_map:
        signature_map[signature] = tuple(
            sorted(signature_map[signature]))
    return signature_map, tuple(sorted(unsupported_indices))








def build_signature_map(records, profile, signature_kind, part_bbox):
    signature_map = {}
    unsupported_indices = []
    for record in records:
        if signature_kind == 'ABSOLUTE':
            signature = absolute_face_signature(record, profile)
        elif signature_kind == 'BBOX_NORMALIZED':
            signature = normalized_face_signature(
                record,
                profile,
                part_bbox)
        else:
            raise KeyError(signature_kind)
        if signature is None:
            unsupported_indices.append(record['index'])
            continue
        signature_map.setdefault(signature, []).append(record['index'])
    for signature in signature_map:
        signature_map[signature] = tuple(
            sorted(signature_map[signature]))
    return signature_map, tuple(sorted(unsupported_indices))


def signature_map_duplicate_face_count(signature_map):
    count_value = 0
    for face_indices in signature_map.values():
        if len(face_indices) > 1:
            count_value += len(face_indices)
    return count_value













def bbox_union(left_bbox, right_bbox):
    if left_bbox is None:
        return right_bbox
    if right_bbox is None:
        return left_bbox
    return (
        (
            min(left_bbox[0][0], right_bbox[0][0]),
            min(left_bbox[0][1], right_bbox[0][1]),
            min(left_bbox[0][2], right_bbox[0][2]),
        ),
        (
            max(left_bbox[1][0], right_bbox[1][0]),
            max(left_bbox[1][1], right_bbox[1][1]),
            max(left_bbox[1][2], right_bbox[1][2]),
        ),
    )


def bbox_span(bbox_value):
    if bbox_value is None:
        return None
    return (
        bbox_value[1][0] - bbox_value[0][0],
        bbox_value[1][1] - bbox_value[0][1],
        bbox_value[1][2] - bbox_value[0][2],
    )


def record_map_by_index(records):
    result = {}
    for record in records:
        result[record['index']] = record
    return result


def finite_sequence_statistics(values):
    if not values:
        return None
    total_value = 0.0
    minimum_value = None
    maximum_value = None
    for value in values:
        numeric_value = float(value)
        total_value += numeric_value
        if minimum_value is None or numeric_value < minimum_value:
            minimum_value = numeric_value
        if maximum_value is None or numeric_value > maximum_value:
            maximum_value = numeric_value
    return {
        'count': len(values),
        'minimum': minimum_value,
        'maximum': maximum_value,
        'mean': total_value / float(len(values)),
        'sum': total_value,
    }


def quantized_distribution(values, tolerance):
    counts = {}
    representatives = {}
    for value in values:
        key = quantize(value, tolerance)
        add_count(counts, key)
        if key not in representatives:
            representatives[key] = float(value)
    records = []
    for key in sorted(counts.keys()):
        records.append((representatives[key], counts[key]))
    return tuple(records)


def format_numeric_distribution(records, maximum_records):
    if not records:
        return 'NONE'
    values = []
    for value, count in records[:maximum_records]:
        values.append('%s:%d' % (format_float(value), count))
    if len(records) > maximum_records:
        values.append('TRUNCATED_TOTAL_UNIQUE=%d' % len(records))
    return ';'.join(values)


def build_datum_records(model_label, part_name):
    model_name = model_name_by_label(model_label)
    part = part_by_spec(model_label, part_name)
    records = []
    for feature_name in EXPECTED_DATUM_FEATURE_NAMES:
        if feature_name not in part.features:
            raise AuditContractError(
                'Missing datum Feature %s in %s/%s.' % (
                    feature_name, model_label, part_name))
        feature = part.features[feature_name]
        feature_id = int(feature.id)
        if feature_id not in part.datums:
            raise AuditContractError(
                'Datum Feature ID is not a datum key: %s.' % feature_name)
        datum_object = part.datums[feature_id]
        point_value = vector3_or_none(datum_object.pointOn)
        normal_value = vector3_or_none(datum_object.normal)
        canonical_normal = None
        if normal_value is not None:
            canonical_normal = canonical_normal_or_none(normal_value)
        if point_value is None or canonical_normal is None:
            raise AuditContractError(
                'Invalid DatumPlane point or normal: %s.' % feature_name)
        plane_offset = vector_dot(canonical_normal, point_value)
        records.append({
            'feature_name': feature_name,
            'feature_id': feature_id,
            'suppressed': feature.isSuppressed(),
            'point': point_value,
            'normal': canonical_normal,
            'plane_offset': plane_offset,
            'principal_class': principal_class(
                canonical_normal, 1.0e-8),
        })
    return {
        'model_label': model_label,
        'model_name': model_name,
        'part_name': part_name,
        'part': part,
        'records': tuple(records),
    }


def datum_records_by_name(datum_result):
    result = {}
    for record in datum_result['records']:
        result[record['feature_name']] = record
    return result


def print_datum_summary(datum_result):
    counts = {'X': 0, 'Y': 0, 'Z': 0, 'GENERAL': 0}
    levels = {'X': [], 'Y': [], 'Z': [], 'GENERAL': []}
    print('DATUM_SPATIAL_SUMMARY_BEGIN')
    print('MODEL_LABEL=%s' % datum_result['model_label'])
    print('PART_NAME=%s' % datum_result['part_name'])
    print('DATUM_RECORD_COUNT=%d' % len(datum_result['records']))
    for record in datum_result['records']:
        class_name = record['principal_class']
        if class_name not in counts:
            class_name = 'GENERAL'
        counts[class_name] += 1
        levels[class_name].append(record['plane_offset'])
        print('DATUM_RECORD=%s|ID=%d|CLASS=%s|NORMAL=%s|OFFSET_MM=%s|SUPPRESSED=%s' % (
            record['feature_name'],
            record['feature_id'],
            record['principal_class'],
            format_vector(record['normal']),
            format_float(record['plane_offset']),
            yes_no(record['suppressed'])))
    print('X_DATUM_COUNT=%d' % counts['X'])
    print('Y_DATUM_COUNT=%d' % counts['Y'])
    print('Z_DATUM_COUNT=%d' % counts['Z'])
    print('GENERAL_DATUM_COUNT=%d' % counts['GENERAL'])
    print('X_DATUM_LEVELS=%s' % format_values(tuple(sorted(levels['X']))))
    print('Y_DATUM_LEVELS=%s' % format_values(tuple(sorted(levels['Y']))))
    print('Z_DATUM_LEVELS=%s' % format_values(tuple(sorted(levels['Z']))))
    print('GENERAL_DATUM_LEVELS=%s' % format_values(tuple(sorted(levels['GENERAL']))))
    print('DATUM_SPATIAL_SUMMARY_END')


def compare_datum_geometry(left_result, right_result, label):
    profile = profile_by_name('BASE')
    left_map = datum_records_by_name(left_result)
    right_map = datum_records_by_name(right_result)
    common_names = sorted(set(left_map.keys()) & set(right_map.keys()))
    differences = []
    for feature_name in common_names:
        left_record = left_map[feature_name]
        right_record = right_map[feature_name]
        normal_delta = normal_component_delta_max(
            left_record['normal'], right_record['normal'])
        offset_delta = (
            left_record['plane_offset'] - right_record['plane_offset'])
        if (
                normal_delta > profile['normal'] or
                abs(offset_delta) > profile['plane_mm'] or
                left_record['principal_class'] !=
                right_record['principal_class'] or
                left_record['suppressed'] != right_record['suppressed']):
            differences.append((
                feature_name,
                normal_delta,
                offset_delta,
                left_record['principal_class'],
                right_record['principal_class'],
            ))
    print('DATUM_GEOMETRY_COMPARISON_BEGIN')
    print('COMPARISON_LABEL=%s' % label)
    print('COMMON_DATUM_FEATURE_COUNT=%d' % len(common_names))
    print('DATUM_FEATURES_ONLY_IN_LEFT=%s' % format_values(tuple(sorted(
        set(left_map.keys()) - set(right_map.keys())))))
    print('DATUM_FEATURES_ONLY_IN_RIGHT=%s' % format_values(tuple(sorted(
        set(right_map.keys()) - set(left_map.keys())))))
    print('COMMON_DATUM_GEOMETRY_MATCH_COUNT=%d' % (
        len(common_names) - len(differences)))
    print('COMMON_DATUM_GEOMETRY_DIFFERENCE_COUNT=%d' % len(differences))
    for difference in differences:
        print('DATUM_GEOMETRY_DIFFERENCE=%s|NORMAL_DELTA=%s|OFFSET_DELTA_MM=%s|LEFT_CLASS=%s|RIGHT_CLASS=%s' % (
            difference[0],
            format_float(difference[1]),
            format_float(difference[2]),
            difference[3],
            difference[4]))
    print('DATUM_GEOMETRY_COMPARISON_END')
    return tuple(differences)


def collect_part_geometry(model_label, part_name):
    model_name = model_name_by_label(model_label)
    part = part_by_spec(model_label, part_name)
    set_context(
        'COLLECT_PART_GEOMETRY', 'Part', model_name, part_name,
        'NONE', -1, -1, -1, -1, -1, 'NONE')
    bbox_result = part_bbox_from_vertices(part)
    if not bbox_result['runtime_valid']:
        raise AuditContractError(
            'Part vertex bbox runtime contract failed for %s/%s.' % (
                model_label, part_name))
    face_records = []
    for face in part.faces:
        record = build_face_record(part, face)
        missing_keys = face_record_schema_missing_keys(record)
        if missing_keys:
            raise AuditContractError(
                'Face record schema missing keys: %s.' %
                format_values(missing_keys))
        face_records.append(record)
    edge_records = []
    for edge in part.edges:
        edge_records.append(build_edge_record(part, edge))
    base_profile = profile_by_name('BASE')
    invalid_faces = []
    nonplanar_faces = []
    for record in face_records:
        if not record['runtime_valid']:
            invalid_faces.append(record['index'])
        if not face_planar_under_profile(record, base_profile):
            nonplanar_faces.append(record['index'])
    invalid_edges = []
    nonstraight_edges = []
    for record in edge_records:
        if not record['runtime_valid']:
            invalid_edges.append(record['index'])
        if not edge_straight_under_profile(record, base_profile):
            nonstraight_edges.append(record['index'])
    rank_context = build_coordinate_rank_context(part, base_profile)
    key = part_spec_key(model_label, part_name)
    expected_counts = EXPECTED_GEOMETRY_COUNTS[key]
    actual_counts = (
        len(part.faces), len(part.edges), len(part.vertices))
    count_match = actual_counts == expected_counts
    print('PART_GEOMETRY_COLLECTION_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('PART_NAME=%s' % part_name)
    print('FACE_COUNT=%d' % actual_counts[0])
    print('EDGE_COUNT=%d' % actual_counts[1])
    print('VERTEX_COUNT=%d' % actual_counts[2])
    print('EXPECTED_COUNTS=%d;%d;%d' % expected_counts)
    print('EXPECTED_COUNTS_MATCH=%s' % yes_no(count_match))
    print('PART_BBOX=%s' % format_bbox(bbox_result['bbox']))
    print('INVALID_FACE_COUNT=%d' % len(invalid_faces))
    print('NONPLANAR_FACE_COUNT=%d' % len(nonplanar_faces))
    print('INVALID_EDGE_COUNT=%d' % len(invalid_edges))
    print('NONSTRAIGHT_EDGE_COUNT=%d' % len(nonstraight_edges))
    print('COORDINATE_RANK_CONTEXT_VALID=%s' %
          yes_no(rank_context['runtime_valid']))
    print('X_LEVEL_COUNT=%d' % len(rank_context['levels'][0]))
    print('Y_LEVEL_COUNT=%d' % len(rank_context['levels'][1]))
    print('Z_LEVEL_COUNT=%d' % len(rank_context['levels'][2]))
    print('PART_GEOMETRY_COLLECTION_END')
    if (
            not count_match or invalid_faces or nonplanar_faces or
            invalid_edges or nonstraight_edges or
            not rank_context['runtime_valid']):
        raise AuditContractError(
            'Target Part geometry contract failed for %s.' % key)
    return {
        'key': key,
        'model_label': model_label,
        'model_name': model_name,
        'part_name': part_name,
        'part': part,
        'bbox': bbox_result['bbox'],
        'face_records': tuple(face_records),
        'face_map': record_map_by_index(face_records),
        'edge_records': tuple(edge_records),
        'edge_map': record_map_by_index(edge_records),
        'rank_context': rank_context,
    }


def unique_absolute_face_pairs(left_result, right_result):
    profile = profile_by_name('BASE')
    left_map, left_unsupported = build_signature_map(
        left_result['face_records'], profile, 'ABSOLUTE',
        left_result['bbox'])
    right_map, right_unsupported = build_signature_map(
        right_result['face_records'], profile, 'ABSOLUTE',
        right_result['bbox'])
    left_duplicates = signature_map_duplicate_face_count(left_map)
    right_duplicates = signature_map_duplicate_face_count(right_map)
    pairs = []
    left_only = []
    right_only = []
    ambiguous = []
    all_signatures = sorted(set(left_map.keys()) | set(right_map.keys()))
    for signature in all_signatures:
        left_indices = tuple(left_map.get(signature, ()))
        right_indices = tuple(right_map.get(signature, ()))
        if len(left_indices) == 1 and len(right_indices) == 1:
            pairs.append((left_indices[0], right_indices[0]))
        elif left_indices and not right_indices:
            left_only.extend(left_indices)
        elif right_indices and not left_indices:
            right_only.extend(right_indices)
        elif left_indices or right_indices:
            ambiguous.append((left_indices, right_indices))
    return {
        'pairs': tuple(sorted(pairs)),
        'left_only': tuple(sorted(left_only)),
        'right_only': tuple(sorted(right_only)),
        'ambiguous': tuple(ambiguous),
        'left_unsupported': left_unsupported,
        'right_unsupported': right_unsupported,
        'left_duplicate_count': left_duplicates,
        'right_duplicate_count': right_duplicates,
    }


def unique_rank_topology_face_pairs(left_result, right_result):
    profile = profile_by_name('BASE')
    left_context = build_coordinate_rank_context(
        left_result['part'], profile)
    right_context = build_coordinate_rank_context(
        right_result['part'], profile)
    left_map, left_unsupported = build_rank_topology_signature_map(
        left_result['face_records'], left_context)
    right_map, right_unsupported = build_rank_topology_signature_map(
        right_result['face_records'], right_context)
    left_duplicates = signature_map_duplicate_face_count(left_map)
    right_duplicates = signature_map_duplicate_face_count(right_map)
    pairs = []
    left_only = []
    right_only = []
    ambiguous = []
    all_signatures = sorted(set(left_map.keys()) | set(right_map.keys()))
    for signature in all_signatures:
        left_indices = tuple(left_map.get(signature, ()))
        right_indices = tuple(right_map.get(signature, ()))
        if len(left_indices) == 1 and len(right_indices) == 1:
            pairs.append((left_indices[0], right_indices[0]))
        elif left_indices and not right_indices:
            left_only.extend(left_indices)
        elif right_indices and not left_indices:
            right_only.extend(right_indices)
        elif left_indices or right_indices:
            ambiguous.append((left_indices, right_indices))
    return {
        'pairs': tuple(sorted(pairs)),
        'left_only': tuple(sorted(left_only)),
        'right_only': tuple(sorted(right_only)),
        'ambiguous': tuple(ambiguous),
        'left_unsupported': left_unsupported,
        'right_unsupported': right_unsupported,
        'left_duplicate_count': left_duplicates,
        'right_duplicate_count': right_duplicates,
        'left_context': left_context,
        'right_context': right_context,
    }




def connected_face_components(face_indices, face_map):
    remaining = set(face_indices)
    components = []
    while remaining:
        seed = min(remaining)
        remaining.remove(seed)
        component = [seed]
        queue = [seed]
        while queue:
            current = queue.pop(0)
            for adjacent_index in face_map[current]['adjacent_indices']:
                if adjacent_index in remaining:
                    remaining.remove(adjacent_index)
                    component.append(adjacent_index)
                    queue.append(adjacent_index)
        components.append(tuple(sorted(component)))
    components.sort(key=lambda value: (-len(value), value[0]))
    return tuple(components)


def component_record(component, face_map):
    area_values = []
    principal_counts = {}
    plane_records = []
    bbox_value = None
    for face_index in component:
        record = face_map[face_index]
        area_values.append(record['area'])
        add_count(principal_counts, record['principal_class'])
        plane_records.append('%s@%s' % (
            record['principal_class'],
            format_float(record['plane_offset'])))
        bbox_value = bbox_union(bbox_value, record['bbox'])
    statistics = finite_sequence_statistics(area_values)
    return {
        'face_count': len(component),
        'area_sum': statistics['sum'],
        'bbox': bbox_value,
        'principal_counts': principal_counts,
        'plane_records': tuple(sorted(set(plane_records))),
        'indices': component,
    }


def vertex_point_map(part):
    result = {}
    for vertex in part.vertices:
        point = coordinate_vector3_or_none(vertex.pointOn)
        if point is None:
            raise AuditContractError('Invalid Vertex.pointOn.')
        result[int(vertex.index)] = point
    return result


def point_plane_signed_distance(point, normal, offset):
    return vector_dot(normal, point) - offset


def datum_trace_record(part_result, datum_record):
    profile = profile_by_name('BASE')
    tolerance = profile['plane_mm']
    point_map = vertex_point_map(part_result['part'])
    vertices_on = []
    for vertex_index in sorted(point_map.keys()):
        if abs(point_plane_signed_distance(
                point_map[vertex_index],
                datum_record['normal'],
                datum_record['plane_offset'])) <= tolerance:
            vertices_on.append(vertex_index)
    edges_on = []
    edges_crossing = []
    trace_length = 0.0
    for edge_record in part_result['edge_records']:
        endpoints = edge_record['endpoints']
        if endpoints is None:
            continue
        first_distance = point_plane_signed_distance(
            endpoints[0], datum_record['normal'],
            datum_record['plane_offset'])
        second_distance = point_plane_signed_distance(
            endpoints[1], datum_record['normal'],
            datum_record['plane_offset'])
        first_on = abs(first_distance) <= tolerance
        second_on = abs(second_distance) <= tolerance
        if first_on and second_on:
            edges_on.append(edge_record['index'])
            trace_length += edge_record['length']
        elif (
                first_on or second_on or
                first_distance * second_distance < 0.0):
            edges_crossing.append(edge_record['index'])
    coplanar_faces = []
    boundary_intersection_faces = []
    for face_record in part_result['face_records']:
        normal_delta = normal_component_delta_max(
            face_record['canonical_normal'], datum_record['normal'])
        coplanar = (
            normal_delta <= profile['normal'] and
            abs(face_record['plane_offset'] -
                datum_record['plane_offset']) <= tolerance)
        if coplanar:
            coplanar_faces.append(face_record['index'])
        else:
            on_count = 0
            for vertex_id in face_record['vertex_ids']:
                if abs(point_plane_signed_distance(
                        point_map[vertex_id],
                        datum_record['normal'],
                        datum_record['plane_offset'])) <= tolerance:
                    on_count += 1
            if on_count > 0:
                boundary_intersection_faces.append(face_record['index'])
    trace_bbox = None
    for vertex_index in vertices_on:
        point = point_map[vertex_index]
        point_bbox = (point, point)
        trace_bbox = bbox_union(trace_bbox, point_bbox)
    return {
        'vertices_on': tuple(vertices_on),
        'edges_on': tuple(edges_on),
        'edges_crossing': tuple(edges_crossing),
        'coplanar_faces': tuple(coplanar_faces),
        'boundary_intersection_faces': tuple(boundary_intersection_faces),
        'trace_length': trace_length,
        'trace_bbox': trace_bbox,
    }


def datum_trace_classification(trace):
    aligned = (
        len(trace['vertices_on']) > 0 and
        len(trace['edges_on']) > 0 and
        trace['trace_length'] > 0.0 and
        trace['trace_bbox'] is not None)
    crossing_only = (
        len(trace['vertices_on']) == 0 and
        len(trace['edges_on']) == 0 and
        len(trace['edges_crossing']) > 0 and
        len(trace['coplanar_faces']) == 0 and
        len(trace['boundary_intersection_faces']) == 0)
    if aligned:
        return 'ALIGNED_FINAL_TOPOLOGY_TRACE'
    if crossing_only:
        return 'CROSSING_ONLY_NO_FINAL_TOPOLOGY_TRACE'
    return 'UNRESOLVED_TRACE_STATE'


def named_partition_feature_names(part):
    result = []
    for feature_name in part.features.keys():
        if str(feature_name).startswith('Partition face-'):
            result.append(str(feature_name))
    result.sort()
    return tuple(result)


def audit_partition_spatial_trace(part_results, datum_results):
    all_pass = True
    trace_results = {}
    aligned_feature_sets = []
    print('PARTITION_SPATIAL_TRACE_AUDIT_BEGIN')
    print('PARTITION_TRACE_CLASSIFICATION_METHOD='
          'ALIGNED_FINAL_TOPOLOGY_TRACE_VS_CROSSING_ONLY')
    print('EXPECTED_PARTITION_NAMED_FEATURE_COUNT=%d' %
          EXPECTED_PARTITION_NAMED_FEATURE_COUNT)
    print('EXPECTED_ALIGNED_DATUM_TRACE_COUNT=%d' %
          EXPECTED_ALIGNED_DATUM_TRACE_COUNT)
    print('EXPECTED_CROSSING_ONLY_DATUM_COUNT=%d' %
          EXPECTED_CROSSING_ONLY_DATUM_COUNT)
    for datum_result in datum_results:
        key = part_spec_key(
            datum_result['model_label'], datum_result['part_name'])
        part_result = part_results[key]
        partition_names = named_partition_feature_names(
            part_result['part'])
        print('PARTITION_TRACE_PART_BEGIN')
        print('MODEL_LABEL=%s' % datum_result['model_label'])
        print('PART_NAME=%s' % datum_result['part_name'])
        print('PARTITION_NAMED_FEATURE_COUNT=%d' %
              len(partition_names))
        print('PARTITION_NAMED_FEATURES=%s' %
              format_values(partition_names))
        part_trace = {}
        aligned_names = []
        crossing_only_names = []
        unresolved_names = []
        for datum_record in datum_result['records']:
            trace = datum_trace_record(part_result, datum_record)
            classification = datum_trace_classification(trace)
            trace['classification'] = classification
            part_trace[datum_record['feature_name']] = trace
            if classification == 'ALIGNED_FINAL_TOPOLOGY_TRACE':
                aligned_names.append(datum_record['feature_name'])
            elif classification == 'CROSSING_ONLY_NO_FINAL_TOPOLOGY_TRACE':
                crossing_only_names.append(datum_record['feature_name'])
            else:
                unresolved_names.append(datum_record['feature_name'])
            print('PARTITION_TRACE_RECORD=%s|CLASS=%s|OFFSET_MM=%s|TRACE_CLASSIFICATION=%s|VERTICES_ON=%d|EDGES_ON=%d|EDGES_CROSSING=%d|COPLANAR_FACES=%d|BOUNDARY_INTERSECTION_FACES=%d|TRACE_LENGTH_MM=%s|TRACE_BBOX=%s' % (
                datum_record['feature_name'],
                datum_record['principal_class'],
                format_float(datum_record['plane_offset']),
                classification,
                len(trace['vertices_on']),
                len(trace['edges_on']),
                len(trace['edges_crossing']),
                len(trace['coplanar_faces']),
                len(trace['boundary_intersection_faces']),
                format_float(trace['trace_length']),
                format_bbox(trace['trace_bbox'])))
        aligned_names = tuple(aligned_names)
        crossing_only_names = tuple(crossing_only_names)
        unresolved_names = tuple(unresolved_names)
        aligned_feature_sets.append(aligned_names)
        part_pass = (
            len(partition_names) ==
            EXPECTED_PARTITION_NAMED_FEATURE_COUNT and
            len(aligned_names) == EXPECTED_ALIGNED_DATUM_TRACE_COUNT and
            len(crossing_only_names) ==
            EXPECTED_CROSSING_ONLY_DATUM_COUNT and
            len(unresolved_names) == 0 and
            len(aligned_names) + len(crossing_only_names) ==
            len(datum_result['records']))
        if not part_pass:
            all_pass = False
        print('ALIGNED_FINAL_TOPOLOGY_DATUM_COUNT=%d' %
              len(aligned_names))
        print('ALIGNED_FINAL_TOPOLOGY_DATUM_NAMES=%s' %
              format_values(aligned_names))
        print('CROSSING_ONLY_DATUM_COUNT=%d' %
              len(crossing_only_names))
        print('CROSSING_ONLY_DATUM_NAMES=%s' %
              format_values(crossing_only_names))
        print('UNRESOLVED_DATUM_TRACE_COUNT=%d' %
              len(unresolved_names))
        print('UNRESOLVED_DATUM_TRACE_NAMES=%s' %
              format_values(unresolved_names))
        print('ALIGNED_DATUM_COUNT_MATCHES_PARTITION_NAMED_FEATURE_COUNT=%s' %
              yes_no(len(aligned_names) == len(partition_names)))
        print('PARTITION_TRACE_PART_CONTRACT=%s' % yes_no(part_pass))
        trace_results[key] = part_trace
        print('PARTITION_TRACE_PART_END')
    aligned_sets_consistent = True
    if aligned_feature_sets:
        first_set = aligned_feature_sets[0]
        for aligned_set in aligned_feature_sets[1:]:
            if aligned_set != first_set:
                aligned_sets_consistent = False
                break
    else:
        aligned_sets_consistent = False
    if not aligned_sets_consistent:
        all_pass = False
    print('ALIGNED_DATUM_TRACE_NAME_SET_CONSISTENT_ACROSS_PARTS=%s' %
          yes_no(aligned_sets_consistent))
    if aligned_feature_sets:
        print('COMMON_ALIGNED_DATUM_TRACE_NAMES=%s' %
              format_values(aligned_feature_sets[0]))
    else:
        print('COMMON_ALIGNED_DATUM_TRACE_NAMES=NONE')
    t120_key = part_spec_key('T120_NATIVE', 'c-s-shell')
    t360_key = part_spec_key('T360_NATIVE', 'c-s-shell')
    print('T120_T360_PARTITION_TRACE_DIFFERENCE_BEGIN')
    difference_count = 0
    for feature_name in EXPECTED_DATUM_FEATURE_NAMES:
        left = trace_results[t120_key][feature_name]
        right = trace_results[t360_key][feature_name]
        left_tuple = (
            left['classification'],
            len(left['vertices_on']), len(left['edges_on']),
            len(left['edges_crossing']), len(left['coplanar_faces']),
            len(left['boundary_intersection_faces']))
        right_tuple = (
            right['classification'],
            len(right['vertices_on']), len(right['edges_on']),
            len(right['edges_crossing']), len(right['coplanar_faces']),
            len(right['boundary_intersection_faces']))
        if left_tuple != right_tuple:
            difference_count += 1
            print('PARTITION_TRACE_DIFFERENCE=%s|T120=%s|T360=%s' % (
                feature_name,
                format_values(left_tuple),
                format_values(right_tuple)))
    print('T120_T360_PARTITION_TRACE_DIFFERENCE_COUNT=%d' % difference_count)
    print('T120_T360_PARTITION_TRACE_DIFFERENCE_END')
    print('ORIGINAL_PARTITION_FEATURE_INPUT_AUDITED=NO')
    print('ORIGINAL_PARTITION_SELECTION_AUDITED=NO')
    print('PARTITION_FEATURE_TO_DATUM_DIRECT_MAPPING_AUDITED=NO')
    print('FINAL_PARTITION_TRACE_TO_FEATURE_ASSOCIATION='
          'STRONG_FINAL_GEOMETRY_COUNT_AND_LOCATION_ASSOCIATION')
    print('FINAL_PARTITION_SPATIAL_TRACE_AUDITED=%s' % yes_no(all_pass))
    print('PARTITION_GEOMETRIC_LOCATION_RECONSTRUCTED=%s' %
          ('YES' if all_pass else 'PARTIAL'))
    print('PARTITION_SPATIAL_TRACE_AUDIT_END')
    return {
        'all_pass': all_pass,
        'trace_results': trace_results,
        't120_t360_difference_count': difference_count,
        'aligned_sets_consistent': aligned_sets_consistent,
        'aligned_feature_names': (
            aligned_feature_sets[0] if aligned_feature_sets else tuple()),
    }


def audit_unmatched_region(t120_result, t360_result,
                           t120_datum_result):
    match_result = unique_absolute_face_pairs(
        t120_result, t360_result)
    unmatched = match_result['left_only']
    face_map = t120_result['face_map']
    profile = profile_by_name('BASE')
    print('REMOVE_FACE_REGION_AUDIT_BEGIN')
    print('T120_FACE_COUNT=%d' % len(t120_result['face_records']))
    print('T360_FACE_COUNT=%d' % len(t360_result['face_records']))
    print('UNIQUE_ONE_TO_ONE_MATCH_COUNT=%d' % len(match_result['pairs']))
    print('T120_UNMATCHED_FACE_COUNT=%d' % len(unmatched))
    print('T360_UNMATCHED_FACE_COUNT=%d' % len(match_result['right_only']))
    print('AMBIGUOUS_GROUP_COUNT=%d' % len(match_result['ambiguous']))
    print('T120_UNSUPPORTED_FACE_COUNT=%d' % len(match_result['left_unsupported']))
    print('T360_UNSUPPORTED_FACE_COUNT=%d' % len(match_result['right_unsupported']))
    print('T120_DUPLICATE_SIGNATURE_FACE_COUNT=%d' % match_result['left_duplicate_count'])
    print('T360_DUPLICATE_SIGNATURE_FACE_COUNT=%d' % match_result['right_duplicate_count'])
    complete = (
        len(match_result['pairs']) == 494 and
        len(unmatched) == 208 and
        not match_result['right_only'] and
        not match_result['ambiguous'] and
        not match_result['left_unsupported'] and
        not match_result['right_unsupported'] and
        match_result['left_duplicate_count'] == 0 and
        match_result['right_duplicate_count'] == 0)
    area_values = []
    principal_counts = {}
    plane_counts = {}
    bbox_value = None
    for face_index in unmatched:
        record = face_map[face_index]
        area_values.append(record['area'])
        add_count(principal_counts, record['principal_class'])
        plane_key = '%s@%s' % (
            record['principal_class'],
            format_float(record['plane_offset']))
        add_count(plane_counts, plane_key)
        bbox_value = bbox_union(bbox_value, record['bbox'])
    area_statistics = finite_sequence_statistics(area_values)
    print('UNMATCHED_REGION_AREA_SUM_MM2=%s' %
          format_float(area_statistics['sum']))
    print('UNMATCHED_REGION_AREA_MIN_MM2=%s' %
          format_float(area_statistics['minimum']))
    print('UNMATCHED_REGION_AREA_MAX_MM2=%s' %
          format_float(area_statistics['maximum']))
    print('UNMATCHED_REGION_BBOX=%s' % format_bbox(bbox_value))
    print('UNMATCHED_REGION_PRINCIPAL_COUNTS=%s' %
          format_key_value_pairs(sorted_count_pairs(principal_counts)))
    print('UNMATCHED_REGION_PLANE_LEVEL_COUNTS=%s' %
          format_key_value_pairs(sorted_count_pairs(plane_counts)))
    components = connected_face_components(unmatched, face_map)
    print('UNMATCHED_REGION_CONNECTED_COMPONENT_COUNT=%d' % len(components))
    component_face_total = 0
    component_area_total = 0.0
    for component_index in range(len(components)):
        component = components[component_index]
        record = component_record(component, face_map)
        component_face_total += record['face_count']
        component_area_total += record['area_sum']
        if component_index < MAX_COMPONENT_DETAIL_RECORDS:
            print('UNMATCHED_COMPONENT=%d|FACE_COUNT=%d|AREA_MM2=%s|BBOX=%s|PRINCIPAL_COUNTS=%s|PLANE_LEVELS=%s|FACE_INDICES=%s' % (
                component_index + 1,
                record['face_count'],
                format_float(record['area_sum']),
                format_bbox(record['bbox']),
                format_key_value_pairs(sorted_count_pairs(
                    record['principal_counts'])),
                format_values(record['plane_records']),
                format_values(record['indices'])))
    if len(components) > MAX_COMPONENT_DETAIL_RECORDS:
        print('UNMATCHED_COMPONENT_DETAIL_TRUNCATED=YES')
        print('UNMATCHED_COMPONENT_DETAIL_TOTAL=%d' % len(components))
    else:
        print('UNMATCHED_COMPONENT_DETAIL_TRUNCATED=NO')
    print('UNMATCHED_COMPONENT_FACE_CONSERVATION=%s' %
          yes_no(component_face_total == len(unmatched)))
    print('UNMATCHED_COMPONENT_AREA_CONSERVATION=%s' %
          yes_no(abs(component_area_total - area_statistics['sum']) <=
                 profile['area_abs_mm2']))
    point_map = vertex_point_map(t120_result['part'])
    print('UNMATCHED_DATUM_OVERLAP_BEGIN')
    datum_overlap_count = 0
    for datum_record in t120_datum_result['records']:
        coplanar_count = 0
        boundary_count = 0
        for face_index in unmatched:
            face_record = face_map[face_index]
            normal_delta = normal_component_delta_max(
                face_record['canonical_normal'], datum_record['normal'])
            if (
                    normal_delta <= profile['normal'] and
                    abs(face_record['plane_offset'] -
                        datum_record['plane_offset']) <=
                    profile['plane_mm']):
                coplanar_count += 1
            else:
                on_count = 0
                for vertex_id in face_record['vertex_ids']:
                    if (
                            abs(point_plane_signed_distance(
                                point_map[vertex_id],
                                datum_record['normal'],
                                datum_record['plane_offset'])) <=
                            profile['plane_mm']):
                        on_count += 1
                if on_count > 0:
                    boundary_count += 1
        if coplanar_count or boundary_count:
            datum_overlap_count += 1
            print('UNMATCHED_DATUM_OVERLAP=%s|COPLANAR_FACE_COUNT=%d|BOUNDARY_INTERSECTION_FACE_COUNT=%d' % (
                datum_record['feature_name'],
                coplanar_count,
                boundary_count))
    print('UNMATCHED_DATUM_OVERLAP_DATUM_COUNT=%d' % datum_overlap_count)
    print('UNMATCHED_DATUM_OVERLAP_END')
    print('REMOVE_FACE_REGION_RECONSTRUCTION=%s' % (
        'COMPLETE' if complete else 'PARTIAL'))
    print('P1_FACE_COUNT_DIFFERENCE_ACCOUNTED_FOR=%s' %
          ('YES' if complete else 'PARTIAL'))
    print('EXPECTED_DIFFERENCE=208')
    print('ACCOUNTED_DIFFERENCE=%d' % len(unmatched))
    print('RESIDUAL_DIFFERENCE=%d' % (208 - len(unmatched)))
    print('REMOVE_FACES_FEATURE_SPATIAL_ASSOCIATION=%s' %
          ('STRONG' if complete else 'PARTIAL'))
    print('REMOVE_FACES_ORIGINAL_SELECTION_CONFIRMED=NO')
    print('REMOVE_FACE_REGION_AUDIT_END')
    return {
        'complete': complete,
        'match_result': match_result,
        'unmatched': unmatched,
        'area_sum': area_statistics['sum'],
        'bbox': bbox_value,
        'components': components,
    }


def print_coordinate_level_delta_summary(label,
                                         left_context,
                                         right_context):
    axis_names = ('X', 'Y', 'Z')
    all_counts_match = True
    delta_results = []
    print('COORDINATE_LEVEL_DELTA_SUMMARY_BEGIN')
    print('COMPARISON_LABEL=%s' % label)
    for axis in range(3):
        left_levels = left_context['levels'][axis]
        right_levels = right_context['levels'][axis]
        counts_match = len(left_levels) == len(right_levels)
        if not counts_match:
            all_counts_match = False
        print('%s_LEVEL_COUNT_LEFT=%d' % (
            axis_names[axis], len(left_levels)))
        print('%s_LEVEL_COUNT_RIGHT=%d' % (
            axis_names[axis], len(right_levels)))
        print('%s_LEVEL_COUNT_MATCH=%s' % (
            axis_names[axis], yes_no(counts_match)))
        axis_deltas = []
        if counts_match:
            records = []
            for rank_index in range(len(left_levels)):
                delta = left_levels[rank_index] - right_levels[rank_index]
                axis_deltas.append(delta)
                records.append('%d:%s|%s|%s' % (
                    rank_index,
                    format_float(left_levels[rank_index]),
                    format_float(right_levels[rank_index]),
                    format_float(delta)))
            print('%s_LEVEL_RANK_MAPPING_LEFT_RIGHT_DELTA=%s' % (
                axis_names[axis], format_values(tuple(records))))
        else:
            print('%s_LEVEL_RANK_MAPPING_LEFT_RIGHT_DELTA=NOT_AVAILABLE' %
                  axis_names[axis])
        delta_results.append(tuple(axis_deltas))
    print('COORDINATE_LEVEL_COUNTS_ALL_MATCH=%s' %
          yes_no(all_counts_match))
    print('COORDINATE_LEVEL_DELTA_SUMMARY_END')
    return {
        'counts_match': all_counts_match,
        'deltas': tuple(delta_results),
    }


def audit_face_pair_metrics(label, pair_result,
                            left_result, right_result):
    profile = profile_by_name('BASE')
    plane_delta_by_class = {'X': [], 'Y': [], 'Z': [], 'GENERAL': []}
    area_ratios = []
    centroid_delta_lengths = []
    bbox_span_delta_values = []
    principal_mismatch_count = 0
    normal_mismatch_count = 0
    for left_index, right_index in pair_result['pairs']:
        left_record = left_result['face_map'][left_index]
        right_record = right_result['face_map'][right_index]
        class_name = left_record['principal_class']
        if class_name not in plane_delta_by_class:
            class_name = 'GENERAL'
        if left_record['principal_class'] != right_record['principal_class']:
            principal_mismatch_count += 1
        normal_delta = normal_component_delta_max(
            left_record['canonical_normal'],
            right_record['canonical_normal'])
        if normal_delta > profile['normal']:
            normal_mismatch_count += 1
        plane_delta_by_class[class_name].append(
            left_record['plane_offset'] - right_record['plane_offset'])
        if right_record['area'] != 0.0:
            area_ratios.append(left_record['area'] / right_record['area'])
        centroid_delta_lengths.append(distance_between(
            left_record['centroid'], right_record['centroid']))
        left_span = bbox_span(left_record['bbox'])
        right_span = bbox_span(right_record['bbox'])
        bbox_span_delta_values.extend((
            left_span[0] - right_span[0],
            left_span[1] - right_span[1],
            left_span[2] - right_span[2]))
    area_statistics = finite_sequence_statistics(area_ratios)
    centroid_statistics = finite_sequence_statistics(centroid_delta_lengths)
    bbox_statistics = finite_sequence_statistics(bbox_span_delta_values)
    print('FACE_PAIR_METRIC_AUDIT_BEGIN')
    print('COMPARISON_LABEL=%s' % label)
    print('PAIR_COUNT=%d' % len(pair_result['pairs']))
    print('PRINCIPAL_CLASS_MISMATCH_COUNT=%d' % principal_mismatch_count)
    print('NORMAL_MISMATCH_COUNT=%d' % normal_mismatch_count)
    for class_name in ('X', 'Y', 'Z', 'GENERAL'):
        distribution = quantized_distribution(
            plane_delta_by_class[class_name],
            profile['coordinate_mm'])
        print('%s_FACE_PLANE_OFFSET_DELTA_DISTRIBUTION_MM=%s' % (
            class_name,
            format_numeric_distribution(
                distribution, MAX_DISTRIBUTION_DETAIL_RECORDS)))
    print('AREA_RATIO_COUNT=%d' % area_statistics['count'])
    print('AREA_RATIO_MIN=%s' % format_float(area_statistics['minimum']))
    print('AREA_RATIO_MAX=%s' % format_float(area_statistics['maximum']))
    print('AREA_RATIO_MEAN=%s' % format_float(area_statistics['mean']))
    print('CENTROID_DELTA_LENGTH_MIN_MM=%s' %
          format_float(centroid_statistics['minimum']))
    print('CENTROID_DELTA_LENGTH_MAX_MM=%s' %
          format_float(centroid_statistics['maximum']))
    print('CENTROID_DELTA_LENGTH_MEAN_MM=%s' %
          format_float(centroid_statistics['mean']))
    print('BBOX_SPAN_DELTA_MIN_MM=%s' %
          format_float(bbox_statistics['minimum']))
    print('BBOX_SPAN_DELTA_MAX_MM=%s' %
          format_float(bbox_statistics['maximum']))
    print('FACE_PAIR_METRIC_AUDIT_END')
    return {
        'principal_mismatch_count': principal_mismatch_count,
        'normal_mismatch_count': normal_mismatch_count,
        'area_statistics': area_statistics,
    }


def values_all_close(values, target, tolerance):
    for value in values:
        if abs(value - target) > tolerance:
            return False
    return True


def audit_copy2_geometry(copy2_result, shell_result,
                         shell_copy_result):
    profile = profile_by_name('BASE')
    shell_pair = unique_rank_topology_face_pairs(
        copy2_result, shell_result)
    copy_pair = unique_rank_topology_face_pairs(
        copy2_result, shell_copy_result)
    shell_complete = (
        len(shell_pair['pairs']) == 702 and
        not shell_pair['left_only'] and
        not shell_pair['right_only'] and
        not shell_pair['ambiguous'] and
        not shell_pair['left_unsupported'] and
        not shell_pair['right_unsupported'] and
        shell_pair['left_duplicate_count'] == 0 and
        shell_pair['right_duplicate_count'] == 0)
    copy_complete = (
        len(copy_pair['pairs']) == 702 and
        not copy_pair['left_only'] and
        not copy_pair['right_only'] and
        not copy_pair['ambiguous'] and
        not copy_pair['left_unsupported'] and
        not copy_pair['right_unsupported'] and
        copy_pair['left_duplicate_count'] == 0 and
        copy_pair['right_duplicate_count'] == 0)
    print('COPY2_GEOMETRY_AUDIT_BEGIN')
    print('COPY2_VS_C_S_SHELL_UNIQUE_FACE_PAIR_COUNT=%d' %
          len(shell_pair['pairs']))
    print('COPY2_VS_C_S_SHELL_FACE_BIJECTION_COMPLETE=%s' %
          yes_no(shell_complete))
    print('COPY2_VS_C_S_SHELL_COPY_UNIQUE_FACE_PAIR_COUNT=%d' %
          len(copy_pair['pairs']))
    print('COPY2_VS_C_S_SHELL_COPY_FACE_BIJECTION_COMPLETE=%s' %
          yes_no(copy_complete))
    shell_levels = print_coordinate_level_delta_summary(
        'COPY2_VS_C_S_SHELL',
        shell_pair['left_context'],
        shell_pair['right_context'])
    copy_levels = print_coordinate_level_delta_summary(
        'COPY2_VS_C_S_SHELL_COPY',
        copy_pair['left_context'],
        copy_pair['right_context'])
    shell_metrics = audit_face_pair_metrics(
        'COPY2_VS_C_S_SHELL', shell_pair,
        copy2_result, shell_result)
    copy_metrics = audit_face_pair_metrics(
        'COPY2_VS_C_S_SHELL_COPY', copy_pair,
        copy2_result, shell_copy_result)
    x_deltas = shell_levels['deltas'][0]
    y_deltas = shell_levels['deltas'][1]
    z_deltas = shell_levels['deltas'][2]
    x_condition = (
        len(x_deltas) == 27 and
        abs(x_deltas[0] - 4.0) <= profile['coordinate_mm'] and
        abs(x_deltas[-1] + 4.0) <= profile['coordinate_mm'] and
        values_all_close(x_deltas[1:-1], 0.0,
                         profile['coordinate_mm']))
    y_condition = (
        len(y_deltas) == 4 and
        abs(y_deltas[0] - 4.0) <= profile['coordinate_mm'] and
        abs(y_deltas[1] + 4.0) <= profile['coordinate_mm'] and
        abs(y_deltas[2] - 4.0) <= profile['coordinate_mm'] and
        abs(y_deltas[3] + 4.0) <= profile['coordinate_mm'])
    z_condition = values_all_close(
        z_deltas, 0.0, profile['coordinate_mm'])
    pure_relation_confirmed = (
        shell_complete and x_condition and y_condition and z_condition)
    copy_z_deltas = copy_levels['deltas'][2]
    expected_copy_z_deltas = (
        0.0, -5.0, 5.0, -5.0, 5.0, -5.0, 5.0,
        -5.0, 5.0, -5.0, 5.0, -5.0, 5.0, 0.0)
    copy_z_pattern_confirmed = (
        len(copy_z_deltas) == len(expected_copy_z_deltas))
    if copy_z_pattern_confirmed:
        for index in range(len(copy_z_deltas)):
            if (
                    abs(copy_z_deltas[index] -
                        expected_copy_z_deltas[index]) >
                    profile['coordinate_mm']):
                copy_z_pattern_confirmed = False
                break
    print('COPY2_X_BOUNDARY_INSET_CONTRACT=%s' % yes_no(x_condition))
    print('COPY2_Y_BOUNDARY_AND_INTERNAL_LEVEL_CONTRACT=%s' %
          yes_no(y_condition))
    print('COPY2_Z_LEVELS_UNCHANGED_CONTRACT=%s' % yes_no(z_condition))
    print('COPY2_VS_C_S_SHELL_COPY_PERIODIC_Z_PLUS_MINUS_5_CONTRACT=%s' %
          yes_no(copy_z_pattern_confirmed))
    print('COPY2_PURE_GEOMETRY_RELATION=%s' % (
        'UNIFORM_OUTER_BOUNDARY_INSET_WITH_INTERNAL_Y_LEVEL_REPOSITIONING'
        if pure_relation_confirmed else 'UNRESOLVED'))
    print('COPY2_OUTER_BOUNDARY_INSET_DISTANCE_MM=%s' %
          ('4' if pure_relation_confirmed else 'NOT_CONFIRMED'))
    print('COPY2_FACE_TOPOLOGY_BIJECTION=%s' %
          ('COMPLETE' if shell_complete else 'UNRESOLVED'))
    print('COPY2_GLOBAL_UNIFORM_OFFSET_TRANSFORMATION=NO')
    print('COPY2_GLOBAL_AFFINE_SCALING=NO')
    print('COPY2_PHYSICAL_SURFACE_RELATION=NOT_CONFIRMED')
    print('COPY2_HISTORICAL_ROLE=NOT_CONFIRMED')
    print('RELATION_TO_STEEL_THICKNESS=NOT_CONFIRMED')
    print('COPY_SOURCE_CONFIRMED_BY_PUBLIC_API=NO')
    print('P2_DELETION_AUTHORIZED=NO')
    print('COPY2_GEOMETRY_AUDIT_END')
    return {
        'shell_complete': shell_complete,
        'copy_complete': copy_complete,
        'pure_relation_confirmed': pure_relation_confirmed,
        'copy_z_pattern_confirmed': copy_z_pattern_confirmed,
        'shell_metrics': shell_metrics,
        'copy_metrics': copy_metrics,
    }


def mesh_bbox_from_nodes(nodes):
    bbox_value = None
    for node in nodes:
        coordinates = node.coordinates
        if len(coordinates) != 3:
            raise AuditContractError(
                'MeshNode coordinates are not three-dimensional.')
        point = (
            float(coordinates[0]),
            float(coordinates[1]),
            float(coordinates[2]))
        bbox_value = bbox_union(bbox_value, (point, point))
    return bbox_value


def mesh_coordinate_levels(nodes, tolerance):
    values = [[], [], []]
    for node in nodes:
        coordinates = node.coordinates
        if len(coordinates) != 3:
            raise AuditContractError(
                'MeshNode coordinates are not three-dimensional.')
        for axis in range(3):
            values[axis].append(float(coordinates[axis]))
    return (
        cluster_coordinate_levels(values[0], tolerance),
        cluster_coordinate_levels(values[1], tolerance),
        cluster_coordinate_levels(values[2], tolerance),
    )


def levels_are_subset(native_levels, analysis_levels, tolerance):
    missing = []
    for native_value in native_levels:
        found = False
        for analysis_value in analysis_levels:
            if abs(native_value - analysis_value) <= tolerance:
                found = True
                break
        if not found:
            missing.append(native_value)
    return tuple(missing)


def element_type_counts(elements):
    counts = {}
    for element in elements:
        add_count(counts, str(element.type))
    return tuple(sorted_count_pairs(counts))


def audit_analysis_mesh_evidence(native_result,
                                 analysis_model_label):
    base_profile = profile_by_name('BASE')
    mesh_profile = profile_by_name('RELAXED')
    model_name = model_name_by_label(analysis_model_label)
    model = mdb.models[model_name]
    part_name = 'C-S-SHELL'
    if part_name not in model.parts:
        raise AuditContractError(
            'Analysis C-S-SHELL Part is missing in %s.' % model_name)
    part = model.parts[part_name]
    base_levels = mesh_coordinate_levels(
        part.nodes, base_profile['coordinate_mm'])
    relaxed_levels = mesh_coordinate_levels(
        part.nodes, mesh_profile['coordinate_mm'])
    bbox_value = mesh_bbox_from_nodes(part.nodes)
    missing_base = []
    missing_relaxed = []
    for axis in range(3):
        missing_base.append(levels_are_subset(
            native_result['rank_context']['levels'][axis],
            base_levels[axis], base_profile['coordinate_mm']))
        missing_relaxed.append(levels_are_subset(
            native_result['rank_context']['levels'][axis],
            relaxed_levels[axis], mesh_profile['coordinate_mm']))
    all_reflected_base = not any(missing_base)
    all_reflected_relaxed = not any(missing_relaxed)
    print('ANALYSIS_MESH_COORDINATE_EVIDENCE_BEGIN')
    print('ANALYSIS_MODEL_LABEL=%s' % analysis_model_label)
    print('ANALYSIS_PART_NAME=%s' % part_name)
    print('NODE_COUNT=%d' % len(part.nodes))
    print('ELEMENT_COUNT=%d' % len(part.elements))
    print('ELEMENT_TYPE_COUNTS=%s' %
          format_key_value_pairs(element_type_counts(part.elements)))
    print('MESH_BBOX=%s' % format_bbox(bbox_value))
    print('ANALYSIS_MESH_COORDINATE_EVIDENCE_BASE_PROFILE=BASE')
    print('ANALYSIS_MESH_COORDINATE_EVIDENCE_ACCEPTANCE_PROFILE=RELAXED')
    print('BASE_COORDINATE_TOLERANCE_MM=%s' %
          format_float(base_profile['coordinate_mm']))
    print('RELAXED_COORDINATE_TOLERANCE_MM=%s' %
          format_float(mesh_profile['coordinate_mm']))
    print('ANALYSIS_X_LEVEL_COUNT_BASE=%d' % len(base_levels[0]))
    print('ANALYSIS_Y_LEVEL_COUNT_BASE=%d' % len(base_levels[1]))
    print('ANALYSIS_Z_LEVEL_COUNT_BASE=%d' % len(base_levels[2]))
    print('ANALYSIS_X_LEVEL_COUNT_RELAXED=%d' % len(relaxed_levels[0]))
    print('ANALYSIS_Y_LEVEL_COUNT_RELAXED=%d' % len(relaxed_levels[1]))
    print('ANALYSIS_Z_LEVEL_COUNT_RELAXED=%d' % len(relaxed_levels[2]))
    print('MISSING_NATIVE_X_LEVELS_IN_ANALYSIS_AT_BASE=%s' %
          format_values(missing_base[0]))
    print('MISSING_NATIVE_Y_LEVELS_IN_ANALYSIS_AT_BASE=%s' %
          format_values(missing_base[1]))
    print('MISSING_NATIVE_Z_LEVELS_IN_ANALYSIS_AT_BASE=%s' %
          format_values(missing_base[2]))
    print('MISSING_NATIVE_X_LEVELS_IN_ANALYSIS_AT_RELAXED=%s' %
          format_values(missing_relaxed[0]))
    print('MISSING_NATIVE_Y_LEVELS_IN_ANALYSIS_AT_RELAXED=%s' %
          format_values(missing_relaxed[1]))
    print('MISSING_NATIVE_Z_LEVELS_IN_ANALYSIS_AT_RELAXED=%s' %
          format_values(missing_relaxed[2]))
    print('NATIVE_GEOMETRY_LEVELS_REFLECTED_IN_ANALYSIS_MESH_AT_BASE=%s' %
          yes_no(all_reflected_base))
    print('NATIVE_GEOMETRY_LEVELS_REFLECTED_IN_ANALYSIS_MESH_AT_RELAXED=%s' %
          yes_no(all_reflected_relaxed))
    print('ANALYSIS_MESH_COORDINATE_EVIDENCE_ACCEPTED=%s' %
          yes_no(all_reflected_relaxed))
    print('ANALYSIS_MESH_EVIDENCE_ROLE=CORROBORATIVE_NOT_DIRECT_COPY_PROOF')
    print('DIRECT_COPY_CONFIRMED=NO')
    print('ANALYSIS_MESH_COORDINATE_EVIDENCE_END')
    return {
        'all_reflected': all_reflected_relaxed,
        'all_reflected_base': all_reflected_base,
        'all_reflected_relaxed': all_reflected_relaxed,
        'bbox': bbox_value,
        'levels': relaxed_levels,
    }


def print_main_failure_context():
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print('FAILED_OBJECT_TYPE=%s' % CURRENT_OBJECT_TYPE)
    print('FAILED_MODEL_NAME=%s' % CURRENT_MODEL_NAME)
    print('FAILED_PART_NAME=%s' % CURRENT_PART_NAME)
    print('FAILED_FEATURE_NAME=%s' % CURRENT_FEATURE_NAME)
    print('FAILED_FEATURE_ID=%s' % CURRENT_FEATURE_ID)
    print('FAILED_DATUM_ID=%s' % CURRENT_DATUM_ID)
    print('FAILED_FACE_INDEX=%s' % CURRENT_FACE_INDEX)
    print('FAILED_EDGE_INDEX=%s' % CURRENT_EDGE_INDEX)
    print('FAILED_VERTEX_INDEX=%s' % CURRENT_VERTEX_INDEX)
    print('FAILED_MATCH_GROUP=%s' % CURRENT_MATCH_GROUP)


def main():
    before_snapshot = None
    completed = False
    try:
        print('MODULE_3_BEGIN')
        print('SCRIPT_NAME=UCFT_PARAMETER_GEOMETRY_TOPOLOGY_CONTRACT_AUDIT_REV2.py')
        print('SCRIPT_REVISION=2')
        print('MODULE_SCOPE=PARAMETER_GEOMETRY_TOPOLOGY_CONTRACT_ONLY')
        print('PREFLIGHT_RUNTIME_CONTRACT_SOURCE=MODULE_3_PREFLIGHT_REVISION_6_PASS')
        print('REVISION_1_PRIMARY_GATE_CLASSIFICATION_ERROR=OBSERVED')
        print('PARTITION_TRACE_CLASSIFICATION=ALIGNED_VS_CROSSING_ONLY')
        print('ANALYSIS_MESH_EVIDENCE_ACCEPTANCE_PROFILE=RELAXED')
        print('READ_ONLY_AUDIT=YES')
        print('MODEL_MODIFICATION_ATTEMPTED=NO')
        print('FEATURE_MODIFICATION_ATTEMPTED=NO')
        print('INSTANCE_MODIFICATION_ATTEMPTED=NO')
        print('FILE_WRITE_ATTEMPTED=NO')
        print('MDB_SAVE_ATTEMPTED=NO')
        print('JOB_ACTION_ATTEMPTED=NO')
        print('REFLECTION_API_USED=NO')
        print('EXCEPTION_STYLE_API_PROBING_USED=NO')
        print('FEATURE_INPUT_PARAMETER_API_CONFIRMED=NO')
        print('ORIGINAL_PARTITION_SELECTION_AUDITED=NO')
        print('REMOVE_FACES_ORIGINAL_SELECTION_AUDITED=NO')
        print('PHYSICAL_RELATION_GATE=NOT_EXECUTED')

        before_snapshot = capture_safety_snapshot()
        print_safety_snapshot('BEFORE', before_snapshot)
        validate_exact_targets()

        datum_results = (
            build_datum_records('T120_NATIVE', 'c-s-shell'),
            build_datum_records('T360_NATIVE', 'c-s-shell'),
            build_datum_records('T120_NATIVE', 'c-s-shell-Copy2'),
        )
        for datum_result in datum_results:
            print_datum_summary(datum_result)
        t120_t360_datum_differences = compare_datum_geometry(
            datum_results[0], datum_results[1],
            'T120_C_S_SHELL_VS_T360_C_S_SHELL')
        copy2_shell_datum_differences = compare_datum_geometry(
            datum_results[2], datum_results[0],
            'COPY2_VS_C_S_SHELL')

        part_results = {}
        for model_label, part_name in TARGET_PART_SPECS:
            result = collect_part_geometry(model_label, part_name)
            part_results[result['key']] = result

        partition_result = audit_partition_spatial_trace(
            part_results, datum_results)

        t120_result = part_results[
            part_spec_key('T120_NATIVE', 'c-s-shell')]
        t360_result = part_results[
            part_spec_key('T360_NATIVE', 'c-s-shell')]
        copy2_result = part_results[
            part_spec_key('T120_NATIVE', 'c-s-shell-Copy2')]
        shell_copy_result = part_results[
            part_spec_key('T120_NATIVE', 'c-s-shell-Copy')]

        unmatched_result = audit_unmatched_region(
            t120_result, t360_result, datum_results[0])
        copy2_result_summary = audit_copy2_geometry(
            copy2_result, t120_result, shell_copy_result)

        t120_analysis_result = audit_analysis_mesh_evidence(
            t120_result, 'T120_ANALYSIS')
        t360_analysis_result = audit_analysis_mesh_evidence(
            t360_result, 'T360_ANALYSIS')

        datum_pass = (
            len(t120_t360_datum_differences) == 0 and
            len(datum_results[0]['records']) == 21 and
            len(datum_results[1]['records']) == 21 and
            len(datum_results[2]['records']) == 21)
        copy2_datum_expected = (
            len(copy2_shell_datum_differences) == 2)
        analysis_evidence_pass = (
            t120_analysis_result['all_reflected_relaxed'] and
            t360_analysis_result['all_reflected_relaxed'])
        module_required_contracts_pass = (
            datum_pass and copy2_datum_expected and
            partition_result['all_pass'] and
            unmatched_result['complete'] and
            copy2_result_summary['shell_complete'] and
            copy2_result_summary['copy_complete'] and
            copy2_result_summary['pure_relation_confirmed'] and
            copy2_result_summary['copy_z_pattern_confirmed'])

        set_context(
            'EVALUATE_MODULE_3_REQUIRED_CONTRACTS',
            'AuditContract',
            'NONE', 'NONE', 'NONE', -1, -1,
            -1, -1, -1, 'MODULE_3_REQUIRED_CONTRACTS')
        print('MODULE_3_PRIMARY_DECISION_SUMMARY_BEGIN')
        print('DATUM_PLANE_PARAMETER_AUDITED=%s' % yes_no(datum_pass))
        print('DATUM_SPATIAL_LEVELS_AUDITED=%s' % yes_no(datum_pass))
        print('FINAL_PARTITION_SPATIAL_TRACE_AUDITED=%s' %
              yes_no(partition_result['all_pass']))
        print('REMOVE_FACE_REGION_RECONSTRUCTION=%s' %
              ('COMPLETE' if unmatched_result['complete'] else 'PARTIAL'))
        print('P1_FACE_COUNT_DIFFERENCE_ACCOUNTED_FOR=%s' %
              yes_no(unmatched_result['complete']))
        print('COPY2_FACE_TOPOLOGY_BIJECTION=%s' %
              ('COMPLETE' if copy2_result_summary['shell_complete']
               else 'UNRESOLVED'))
        print('COPY2_PURE_GEOMETRY_RELATION=%s' % (
            'UNIFORM_OUTER_BOUNDARY_INSET_WITH_INTERNAL_Y_LEVEL_REPOSITIONING'
            if copy2_result_summary['pure_relation_confirmed']
            else 'UNRESOLVED'))
        print('COPY2_PHYSICAL_SURFACE_RELATION=NOT_CONFIRMED')
        print('COPY2_HISTORICAL_ROLE=NOT_CONFIRMED')
        print('ORIGINAL_PARTITION_SELECTION_AUDITED=NO')
        print('REMOVE_FACES_ORIGINAL_SELECTION_CONFIRMED=NO')
        print('FEATURE_FULL_PARAMETER_AUDITED=NO')
        print('ANALYSIS_MESH_COORDINATE_EVIDENCE_AUDITED=YES')
        print('ANALYSIS_MESH_COORDINATE_EVIDENCE_ACCEPTED=%s' %
              yes_no(analysis_evidence_pass))
        print('MODULE_3_REQUIRED_CONTRACTS_PASS=%s' %
              yes_no(module_required_contracts_pass))
        print('ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=NO')
        print('MODULE_3_PRIMARY_DECISION_SUMMARY_END')
        if not module_required_contracts_pass:
            raise AuditContractError(
                'MODULE_3_REQUIRED_CONTRACT_FAILED')

        after_snapshot = capture_safety_snapshot()
        print_safety_snapshot('AFTER', after_snapshot)
        safety_pass = print_safety_comparison(
            before_snapshot, after_snapshot)
        if not safety_pass:
            raise SafetyViolationError(
                'READ_ONLY_INVARIANTS_CHANGED')

        print('MODEL_MODIFICATION_ATTEMPTED=NO')
        print('FEATURE_MODIFICATION_ATTEMPTED=NO')
        print('INSTANCE_MODIFICATION_ATTEMPTED=NO')
        print('FILE_WRITE_ATTEMPTED=NO')
        print('MDB_SAVE_ATTEMPTED=NO')
        print('JOB_ACTION_ATTEMPTED=NO')
        print('MODULE_3_COMPLETED_SUCCESSFULLY')
        print('MODULE_SCOPE=PARAMETER_GEOMETRY_TOPOLOGY_CONTRACT_ONLY')
        print('DATUM_PLANE_PARAMETER_AUDITED=%s' % yes_no(datum_pass))
        print('DATUM_SPATIAL_LEVELS_AUDITED=%s' % yes_no(datum_pass))
        print('FINAL_PARTITION_SPATIAL_TRACE_AUDITED=%s' %
              yes_no(partition_result['all_pass']))
        print('REMOVE_FACE_REGION_RECONSTRUCTION=%s' %
              ('COMPLETE' if unmatched_result['complete'] else 'PARTIAL'))
        print('P1_FACE_COUNT_DIFFERENCE_ACCOUNTED_FOR=%s' %
              yes_no(unmatched_result['complete']))
        print('ACCOUNTED_DIFFERENCE=%d' %
              len(unmatched_result['unmatched']))
        print('RESIDUAL_DIFFERENCE=%d' %
              (208 - len(unmatched_result['unmatched'])))
        print('REMOVE_FACES_FEATURE_SPATIAL_ASSOCIATION=%s' %
              ('STRONG' if unmatched_result['complete'] else 'PARTIAL'))
        print('REMOVE_FACES_ORIGINAL_SELECTION_CONFIRMED=NO')
        print('COPY2_FACE_TOPOLOGY_BIJECTION=%s' %
              ('COMPLETE' if copy2_result_summary['shell_complete']
               else 'UNRESOLVED'))
        print('COPY2_PURE_GEOMETRY_RELATION=%s' % (
            'UNIFORM_OUTER_BOUNDARY_INSET_WITH_INTERNAL_Y_LEVEL_REPOSITIONING'
            if copy2_result_summary['pure_relation_confirmed']
            else 'UNRESOLVED'))
        print('COPY2_OUTER_BOUNDARY_INSET_DISTANCE_MM=%s' %
              ('4' if copy2_result_summary['pure_relation_confirmed']
               else 'NOT_CONFIRMED'))
        print('COPY2_PHYSICAL_SURFACE_RELATION=NOT_CONFIRMED')
        print('COPY2_HISTORICAL_ROLE=NOT_CONFIRMED')
        print('P2_DELETION_AUTHORIZED=NO')
        print('ORIGINAL_PARTITION_SELECTION_AUDITED=NO')
        print('PARTITION_FEATURE_TO_DATUM_DIRECT_MAPPING_AUDITED=NO')
        print('FINAL_PARTITION_TRACE_TO_FEATURE_ASSOCIATION='
              'STRONG_FINAL_GEOMETRY_COUNT_AND_LOCATION_ASSOCIATION')
        print('FEATURE_FULL_PARAMETER_AUDITED=NO')
        print('ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('NEXT_MODULE=SHELL_SECTION_NORMAL_OFFSET_AND_MESH_CONTRACT')
        print('MODULE_3_END')
        print('SCRIPT_END=NORMAL')
        completed = True

    except SafetyViolationError:
        print('MODULE_3_FINAL_STATUS=SAFETY_VIOLATION')
        print_main_failure_context()
        print('ORIGINAL_TRACEBACK_BEGIN')
        traceback.print_exc()
        print('ORIGINAL_TRACEBACK_END')
        print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
        raise

    except Exception:
        print('MODULE_3_FAILED')
        print_main_failure_context()
        print('ORIGINAL_TRACEBACK_BEGIN')
        traceback.print_exc()
        print('ORIGINAL_TRACEBACK_END')
        if before_snapshot is not None:
            try:
                after_failure_snapshot = capture_safety_snapshot()
                print_safety_snapshot(
                    'AFTER_FAILURE', after_failure_snapshot)
                failure_safety_pass = print_safety_comparison(
                    before_snapshot, after_failure_snapshot)
            except Exception:
                print('FAILURE_SAFETY_CHECK_INTERNAL_ERROR')
                print('FAILURE_SAFETY_TRACEBACK_BEGIN')
                traceback.print_exc()
                print('FAILURE_SAFETY_TRACEBACK_END')
                print('MODULE_3_FINAL_STATUS=SAFETY_CHECK_FAILED')
                print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
                raise
            if not failure_safety_pass:
                print('MODULE_3_FINAL_STATUS=SAFETY_VIOLATION')
                print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
                raise SafetyViolationError(
                    'READ_ONLY_INVARIANTS_CHANGED_AFTER_FAILURE')
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE=PASS')
        print('MODEL_MODIFICATION_ATTEMPTED=NO')
        print('FEATURE_MODIFICATION_ATTEMPTED=NO')
        print('INSTANCE_MODIFICATION_ATTEMPTED=NO')
        print('FILE_WRITE_ATTEMPTED=NO')
        print('MDB_SAVE_ATTEMPTED=NO')
        print('JOB_ACTION_ATTEMPTED=NO')
        print('MODULE_3_FINAL_STATUS=FAILED')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')

    if not completed:
        return


main()

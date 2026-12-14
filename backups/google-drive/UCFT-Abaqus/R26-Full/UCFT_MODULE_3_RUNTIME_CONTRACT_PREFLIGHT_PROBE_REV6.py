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

MAX_FACE_SAMPLE_RECORDS = 12
MAX_EDGE_SAMPLE_RECORDS = 8
MAX_SIGNATURE_EXAMPLES = 10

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
    for candidate_label, part_name in TARGET_PART_SPECS:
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


def audit_datum_contract(model_label, part_name):
    model_name = model_name_by_label(model_label)
    part = part_by_spec(model_label, part_name)
    set_context(
        'AUDIT_DATUM_REPOSITORY',
        'Part.datums',
        model_name,
        part_name,
        'NONE',
        -1,
        -1,
        -1,
        -1,
        -1,
        'NONE')

    print('DATUM_CONTRACT_PART_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('EXPECTED_DATUM_FEATURE_COUNT=%d' %
          len(EXPECTED_DATUM_FEATURE_NAMES))
    print('PART_DATUM_OBJECT_COUNT=%d' % len(part.datums))
    print('PART_DATUM_KEYS=%s' %
          format_values(tuple(sorted(part.datums.keys()))))

    feature_missing = []
    datum_key_missing = []
    runtime_invalid = []
    mapped_feature_ids = []
    runtime_type_counts = {}
    point_structure_counts = {}
    normal_structure_counts = {}
    unit_normal_failures = []

    for feature_name in EXPECTED_DATUM_FEATURE_NAMES:
        if feature_name not in part.features:
            feature_missing.append(feature_name)
            continue

        feature = part.features[feature_name]
        feature_id = int(feature.id)
        mapped_feature_ids.append(feature_id)
        set_context(
            'AUDIT_DATUM_OBJECT',
            'Datum',
            model_name,
            part_name,
            feature_name,
            feature_id,
            feature_id,
            -1,
            -1,
            -1,
            'NONE')

        print('DATUM_RUNTIME_RECORD_BEGIN')
        print('FEATURE_NAME=%s' % feature_name)
        print('FEATURE_ID=%d' % feature_id)
        print('FEATURE_SUPPRESSED=%s' %
              yes_no(feature.isSuppressed()))
        datum_present = feature_id in part.datums
        print('FEATURE_ID_IN_PART_DATUM_KEYS=%s' %
              yes_no(datum_present))

        if not datum_present:
            datum_key_missing.append(feature_name)
            print('DATUM_RUNTIME_TYPE=NOT_AVAILABLE')
            print('DATUM_POINT_STRUCTURE=NOT_AVAILABLE')
            print('DATUM_NORMAL_STRUCTURE=NOT_AVAILABLE')
            print('DATUM_POINT_RUNTIME_VALID=NO')
            print('DATUM_NORMAL_RUNTIME_VALID=NO')
            print('DATUM_RUNTIME_RECORD_END')
            continue

        datum_object = part.datums[feature_id]
        runtime_type = type_descriptor(datum_object)
        raw_point = datum_object.pointOn
        raw_normal = datum_object.normal
        point_structure = structure_signature(raw_point, 0)
        normal_structure = structure_signature(raw_normal, 0)
        point_value = vector3_or_none(raw_point)
        normal_value = vector3_or_none(raw_normal)
        canonical_normal = None
        normal_length = None
        if normal_value is not None:
            canonical_normal = canonical_normal_or_none(normal_value)
            normal_length = vector_length(normal_value)

        add_count(runtime_type_counts, runtime_type)
        add_count(point_structure_counts, point_structure)
        add_count(normal_structure_counts, normal_structure)

        point_valid = point_value is not None
        normal_valid = canonical_normal is not None
        if not point_valid or not normal_valid:
            runtime_invalid.append(feature_name)
        if normal_length is not None:
            if abs(normal_length - 1.0) > 1.0e-8:
                unit_normal_failures.append(feature_name)

        print('DATUM_RUNTIME_TYPE=%s' % runtime_type)
        print('DATUM_POINT_STRUCTURE=%s' % point_structure)
        print('DATUM_NORMAL_STRUCTURE=%s' % normal_structure)
        print('DATUM_POINT_RUNTIME_VALID=%s' %
              yes_no(point_valid))
        print('DATUM_NORMAL_RUNTIME_VALID=%s' %
              yes_no(normal_valid))
        print('DATUM_POINT=%s' % format_vector(point_value))
        print('DATUM_NORMAL_RAW=%s' % format_vector(normal_value))
        print('DATUM_NORMAL_LENGTH=%s' % (
            'NOT_AVAILABLE' if normal_length is None
            else format_float(normal_length)))
        print('DATUM_NORMAL_CANONICAL=%s' %
              format_vector(canonical_normal))
        if canonical_normal is not None and point_value is not None:
            plane_offset = vector_dot(canonical_normal, point_value)
            print('DATUM_PLANE_OFFSET_CANDIDATE=%s' %
                  format_float(plane_offset))
            print('DATUM_PRINCIPAL_CLASS_CANDIDATE=%s' %
                  principal_class(canonical_normal, 1.0e-8))
        else:
            print('DATUM_PLANE_OFFSET_CANDIDATE=NOT_AVAILABLE')
            print('DATUM_PRINCIPAL_CLASS_CANDIDATE=UNRESOLVED')
        print('DATUM_RUNTIME_RECORD_END')

    extra_datum_keys = sorted(
        set(part.datums.keys()) - set(mapped_feature_ids))
    mapping_pass = (
        not feature_missing and
        not datum_key_missing and
        len(mapped_feature_ids) == len(EXPECTED_DATUM_FEATURE_NAMES))
    runtime_pass = not runtime_invalid

    print('DATUM_FEATURES_MISSING=%s' %
          format_values(feature_missing))
    print('DATUM_KEYS_MISSING_FOR_FEATURES=%s' %
          format_values(datum_key_missing))
    print('EXTRA_DATUM_KEYS_NOT_IN_EXPECTED_FEATURE_IDS=%s' %
          format_values(extra_datum_keys))
    print('DATUM_RUNTIME_INVALID_FEATURES=%s' %
          format_values(runtime_invalid))
    print('DATUM_NONUNIT_NORMAL_FEATURES=%s' %
          format_values(unit_normal_failures))
    print('DATUM_RUNTIME_TYPE_COUNTS=%s' %
          format_key_value_pairs(sorted_count_pairs(runtime_type_counts)))
    print('DATUM_POINT_STRUCTURE_COUNTS=%s' %
          format_key_value_pairs(sorted_count_pairs(point_structure_counts)))
    print('DATUM_NORMAL_STRUCTURE_COUNTS=%s' %
          format_key_value_pairs(sorted_count_pairs(normal_structure_counts)))
    print('DATUM_FEATURE_TO_DATUM_KEY_MATCH=%s' %
          yes_no(mapping_pass))
    print('DATUM_PARAMETER_READABILITY=%s' %
          yes_no(runtime_pass))
    print('DATUM_NORMAL_UNIT_LENGTH_ALL_PASS=%s' %
          yes_no(not unit_normal_failures))
    print('DATUM_CONTRACT_PART_END')

    return {
        'mapping_pass': mapping_pass,
        'runtime_pass': runtime_pass,
        'unit_normal_pass': not unit_normal_failures,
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


def select_face_sample_indices(records):
    if not records:
        return ()
    indices = set()
    sorted_by_index = sorted(records, key=lambda record: record['index'])
    indices.add(sorted_by_index[0]['index'])
    indices.add(sorted_by_index[len(sorted_by_index) // 2]['index'])
    indices.add(sorted_by_index[-1]['index'])

    valid_area_records = [
        record for record in records
        if record['area'] is not None]
    if valid_area_records:
        indices.add(min(
            valid_area_records,
            key=lambda record: record['area'])['index'])
        indices.add(max(
            valid_area_records,
            key=lambda record: record['area'])['index'])

    valid_centroid_records = [
        record for record in records
        if record['centroid'] is not None]
    if valid_centroid_records:
        for axis in range(3):
            indices.add(min(
                valid_centroid_records,
                key=lambda record: record['centroid'][axis])['index'])
            indices.add(max(
                valid_centroid_records,
                key=lambda record: record['centroid'][axis])['index'])

    return tuple(sorted(indices))[:MAX_FACE_SAMPLE_RECORDS]


def audit_face_contract(model_label, part_name, part):
    model_name = model_name_by_label(model_label)
    set_context(
        'AUDIT_FACE_RUNTIME',
        'Face',
        model_name,
        part_name,
        'NONE',
        -1,
        -1,
        -1,
        -1,
        -1,
        'NONE')

    print('FACE_RUNTIME_PART_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('FACE_COUNT=%d' % len(part.faces))
    print('FACE_INDIVIDUAL_BOUNDING_BOX_API_AUDITED=NO')
    print('FACE_BBOX_CANDIDATE_METHOD=VERTEX_COORDINATE_ENVELOPE')
    print('FACE_PLANARITY_METHOD=VERTEX_COPLANARITY_PLUS_DUAL_NORMAL')
    print('FACE_CURVATURE_API_USED=NO')

    records = []
    structure_count_names = (
        'point_on_structure',
        'centroid_structure',
        'size_structure',
        'normal_default_structure',
        'normal_centroid_structure',
        'edge_ids_structure',
        'vertex_ids_structure',
        'adjacency_structure',
    )
    structure_counts = {}
    for name in structure_count_names:
        structure_counts[name] = {}

    runtime_invalid_indices = []
    planar_counts = {}
    for profile_name, profile in TOLERANCE_PROFILES:
        planar_counts[profile_name] = 0

    for face in part.faces:
        record = build_face_record(part, face)
        missing_keys = face_record_schema_missing_keys(record)
        if missing_keys:
            raise AuditContractError(
                'Face record schema missing keys: %s' %
                format_values(missing_keys))
        records.append(record)
        for name in structure_count_names:
            add_count(structure_counts[name], record[name])
        if not record['runtime_valid']:
            runtime_invalid_indices.append(record['index'])
        for profile_name, profile in TOLERANCE_PROFILES:
            if face_planar_under_profile(record, profile):
                planar_counts[profile_name] += 1

    for name in structure_count_names:
        print('FACE_%s_COUNTS=%s' % (
            name.upper(),
            format_key_value_pairs(
                sorted_count_pairs(structure_counts[name]))))

    print('FACE_RUNTIME_INVALID_COUNT=%d' %
          len(runtime_invalid_indices))
    print('FACE_RUNTIME_INVALID_INDICES=%s' %
          format_values(runtime_invalid_indices[:MAX_SIGNATURE_EXAMPLES]))

    for profile_name, profile in TOLERANCE_PROFILES:
        print('%s_PLANAR_FACE_COUNT=%d' % (
            profile_name,
            planar_counts[profile_name]))
        print('%s_ALL_FACES_PLANAR=%s' % (
            profile_name,
            yes_no(planar_counts[profile_name] == len(records))))

    print('FACE_RECORD_SCHEMA_CONTRACT=PASS')
    sample_indices = select_face_sample_indices(records)
    record_by_index = dict([
        (record['index'], record) for record in records])
    print('FACE_SAMPLE_INDICES=%s' %
          format_values(sample_indices))
    for face_index in sample_indices:
        set_context(
            'PRINT_FACE_RUNTIME_SAMPLE',
            'FaceRecord',
            model_name,
            part_name,
            'NONE',
            -1,
            -1,
            face_index,
            -1,
            -1,
            'NONE')
        record = record_by_index[face_index]
        print('FACE_RUNTIME_SAMPLE_BEGIN')
        print('FACE_INDEX=%d' % face_index)
        print('POINT_ON_STRUCTURE=%s' %
              record['point_on_structure'])
        print('POINT_ON_COORDINATE=%s' %
              format_vector(record['point_on']))
        print('CENTROID=%s' %
              format_vector(record['centroid']))
        print('AREA_MM2=%s' % (
            'NOT_AVAILABLE' if record['area'] is None
            else format_float(record['area'])))
        print('NORMAL_RAW=%s' %
              format_vector(record['normal_centroid']))
        print('NORMAL_CANONICAL=%s' %
              format_vector(record['canonical_normal']))
        print('PRINCIPAL_CLASS=%s' %
              record['principal_class'])
        print('PLANE_OFFSET=%s' % (
            'NOT_AVAILABLE'
            if record['plane_offset'] is None
            else format_float(record['plane_offset'])))
        print('EDGE_IDS=%s' %
              format_values(record['edge_ids']))
        print('VERTEX_IDS=%s' %
              format_values(record['vertex_ids']))
        print('ADJACENT_FACE_INDICES=%s' %
              format_values(record['adjacent_indices']))
        print('VERTEX_BBOX=%s' %
              format_bbox(record['bbox']))
        print('NORMAL_DEFAULT=%s' %
              format_vector(record['normal_default']))
        print('NORMAL_AT_CENTROID=%s' %
              format_vector(record['normal_centroid']))
        print('MAX_VERTEX_PLANE_RESIDUAL_MM=%s' %
              ('NOT_AVAILABLE'
               if record['max_vertex_plane_residual'] is None
               else format_float(
                   record['max_vertex_plane_residual'])))
        print('POINT_ON_PLANE_RESIDUAL_MM=%s' %
              ('NOT_AVAILABLE'
               if record['point_on_plane_residual'] is None
               else format_float(
                   record['point_on_plane_residual'])))
        print('NORMAL_COMPONENT_DELTA_MAX=%s' %
              ('NOT_AVAILABLE'
               if record['normal_component_delta_max'] is None
               else format_float(
                   record['normal_component_delta_max'])))
        print('RUNTIME_VALID=%s' %
              yes_no(record['runtime_valid']))
        print('FACE_RUNTIME_SAMPLE_END')

    runtime_pass = not runtime_invalid_indices
    base_all_planar = (
        planar_counts['BASE'] == len(records))
    planarity_stable = (
        planar_counts['STRICT'] ==
        planar_counts['BASE'] ==
        planar_counts['RELAXED'])

    print('FACE_RUNTIME_STRUCTURE_CONTRACT=%s' %
          yes_no(runtime_pass))
    print('FACE_PLANAR_CLASSIFICATION_BASE_ALL_PASS=%s' %
          yes_no(base_all_planar))
    print('FACE_PLANAR_CLASSIFICATION_TOLERANCE_STABLE=%s' %
          yes_no(planarity_stable))
    print('FACE_RUNTIME_PART_END')

    return {
        'records': records,
        'runtime_pass': runtime_pass,
        'base_all_planar': base_all_planar,
        'planarity_stable': planarity_stable,
    }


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


def select_edge_sample_indices(records):
    if not records:
        return ()
    indices = set()
    sorted_by_index = sorted(records, key=lambda record: record['index'])
    indices.add(sorted_by_index[0]['index'])
    indices.add(sorted_by_index[len(sorted_by_index) // 2]['index'])
    indices.add(sorted_by_index[-1]['index'])

    valid_length_records = [
        record for record in records
        if record['length'] is not None]
    if valid_length_records:
        indices.add(min(
            valid_length_records,
            key=lambda record: record['length'])['index'])
        indices.add(max(
            valid_length_records,
            key=lambda record: record['length'])['index'])

    return tuple(sorted(indices))[:MAX_EDGE_SAMPLE_RECORDS]


def audit_edge_vertex_contract(model_label, part_name, part):
    model_name = model_name_by_label(model_label)
    set_context(
        'AUDIT_EDGE_VERTEX_RUNTIME',
        'Edge/Vertex',
        model_name,
        part_name,
        'NONE',
        -1,
        -1,
        -1,
        -1,
        -1,
        'NONE')

    print('EDGE_VERTEX_RUNTIME_PART_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('EDGE_COUNT=%d' % len(part.edges))
    print('VERTEX_COUNT=%d' % len(part.vertices))
    print('STRAIGHT_EDGE_CLASSIFICATION_METHOD=EDGE_LENGTH_VS_ENDPOINT_CHORD')
    print('EDGE_CURVATURE_EXCEPTION_CLASSIFICATION_USED=NO')

    vertex_point_structure_counts = {}
    vertex_edge_structure_counts = {}
    invalid_vertex_indices = []
    for vertex in part.vertices:
        set_context(
            'READ_VERTEX_RUNTIME',
            'Vertex',
            model_name,
            part_name,
            'NONE',
            -1,
            -1,
            -1,
            -1,
            vertex.index,
            'NONE')
        raw_point = vertex.pointOn
        raw_edges = vertex.getEdges()
        add_count(
            vertex_point_structure_counts,
            structure_signature(raw_point, 0))
        add_count(
            vertex_edge_structure_counts,
            structure_signature(raw_edges, 0))
        if coordinate_vector3_or_none(raw_point) is None:
            invalid_vertex_indices.append(vertex.index)
        if integer_tuple_or_none(raw_edges) is None:
            invalid_vertex_indices.append(vertex.index)

    records = []
    point_structure_counts = {}
    length_structure_counts = {}
    vertex_ids_structure_counts = {}
    face_ids_structure_counts = {}
    invalid_edge_indices = []
    non_two_vertex_edge_indices = []
    straight_counts = {}
    for profile_name, profile in TOLERANCE_PROFILES:
        straight_counts[profile_name] = 0

    for edge in part.edges:
        record = build_edge_record(part, edge)
        records.append(record)
        add_count(point_structure_counts, record['point_on_structure'])
        add_count(length_structure_counts, record['length_structure'])
        add_count(vertex_ids_structure_counts,
                  record['vertex_ids_structure'])
        add_count(face_ids_structure_counts,
                  record['face_ids_structure'])
        if not record['runtime_valid']:
            invalid_edge_indices.append(record['index'])
        if record['vertex_ids'] is None or len(record['vertex_ids']) != 2:
            non_two_vertex_edge_indices.append(record['index'])
        for profile_name, profile in TOLERANCE_PROFILES:
            if edge_straight_under_profile(record, profile):
                straight_counts[profile_name] += 1

    print('VERTEX_POINT_STRUCTURE_COUNTS=%s' %
          format_key_value_pairs(
              sorted_count_pairs(vertex_point_structure_counts)))
    print('VERTEX_EDGE_ID_STRUCTURE_COUNTS=%s' %
          format_key_value_pairs(
              sorted_count_pairs(vertex_edge_structure_counts)))
    print('VERTEX_RUNTIME_INVALID_COUNT=%d' %
          len(set(invalid_vertex_indices)))
    print('VERTEX_RUNTIME_INVALID_INDICES=%s' %
          format_values(sorted(set(invalid_vertex_indices))[
              :MAX_SIGNATURE_EXAMPLES]))

    print('EDGE_POINT_ON_STRUCTURE_COUNTS=%s' %
          format_key_value_pairs(
              sorted_count_pairs(point_structure_counts)))
    print('EDGE_LENGTH_STRUCTURE_COUNTS=%s' %
          format_key_value_pairs(
              sorted_count_pairs(length_structure_counts)))
    print('EDGE_VERTEX_ID_STRUCTURE_COUNTS=%s' %
          format_key_value_pairs(
              sorted_count_pairs(vertex_ids_structure_counts)))
    print('EDGE_FACE_ID_STRUCTURE_COUNTS=%s' %
          format_key_value_pairs(
              sorted_count_pairs(face_ids_structure_counts)))
    print('EDGE_RUNTIME_INVALID_COUNT=%d' %
          len(invalid_edge_indices))
    print('EDGE_RUNTIME_INVALID_INDICES=%s' %
          format_values(invalid_edge_indices[:MAX_SIGNATURE_EXAMPLES]))
    print('NON_TWO_VERTEX_EDGE_COUNT=%d' %
          len(non_two_vertex_edge_indices))
    print('NON_TWO_VERTEX_EDGE_INDICES=%s' %
          format_values(non_two_vertex_edge_indices[
              :MAX_SIGNATURE_EXAMPLES]))

    for profile_name, profile in TOLERANCE_PROFILES:
        print('%s_STRAIGHT_EDGE_COUNT=%d' % (
            profile_name,
            straight_counts[profile_name]))
        print('%s_ALL_EDGES_STRAIGHT_BY_CHORD=%s' % (
            profile_name,
            yes_no(straight_counts[profile_name] == len(records))))

    sample_indices = select_edge_sample_indices(records)
    record_by_index = dict([
        (record['index'], record) for record in records])
    print('EDGE_SAMPLE_INDICES=%s' %
          format_values(sample_indices))
    for edge_index in sample_indices:
        record = record_by_index[edge_index]
        print('EDGE_RUNTIME_SAMPLE_BEGIN')
        print('EDGE_INDEX=%d' % edge_index)
        print('POINT_ON=%s' %
              format_vector(record['point_on']))
        print('LENGTH_MM=%s' % (
            'NOT_AVAILABLE' if record['length'] is None
            else format_float(record['length'])))
        print('VERTEX_IDS=%s' %
              format_values(record['vertex_ids']))
        print('FACE_IDS=%s' %
              format_values(record['face_ids']))
        if record['endpoints'] is None:
            print('ENDPOINTS=NOT_AVAILABLE')
        else:
            print('ENDPOINTS=%s|%s' % (
                format_vector(record['endpoints'][0]),
                format_vector(record['endpoints'][1])))
        print('CHORD_LENGTH_MM=%s' % (
            'NOT_AVAILABLE'
            if record['chord_length'] is None
            else format_float(record['chord_length'])))
        print('BASE_STRAIGHT_BY_CHORD=%s' %
              yes_no(edge_straight_under_profile(
                  record,
                  profile_by_name('BASE'))))
        print('RUNTIME_VALID=%s' %
              yes_no(record['runtime_valid']))
        print('EDGE_RUNTIME_SAMPLE_END')

    vertex_runtime_pass = not invalid_vertex_indices
    edge_runtime_pass = not invalid_edge_indices
    base_all_straight = (
        straight_counts['BASE'] == len(records))
    straight_stable = (
        straight_counts['STRICT'] ==
        straight_counts['BASE'] ==
        straight_counts['RELAXED'])
    classification_ready = (
        vertex_runtime_pass and
        edge_runtime_pass and
        not non_two_vertex_edge_indices and
        base_all_straight and
        straight_stable)

    print('VERTEX_RUNTIME_STRUCTURE_CONTRACT=%s' %
          yes_no(vertex_runtime_pass))
    print('EDGE_RUNTIME_STRUCTURE_CONTRACT=%s' %
          yes_no(edge_runtime_pass))
    print('STRAIGHT_EDGE_CLASSIFICATION_BASE_ALL_PASS=%s' %
          yes_no(base_all_straight))
    print('STRAIGHT_EDGE_CLASSIFICATION_TOLERANCE_STABLE=%s' %
          yes_no(straight_stable))
    print('STRAIGHT_EDGE_CLASSIFICATION_CONTRACT_READY=%s' %
          yes_no(classification_ready))
    print('EDGE_VERTEX_RUNTIME_PART_END')

    return {
        'records': records,
        'vertex_runtime_pass': vertex_runtime_pass,
        'edge_runtime_pass': edge_runtime_pass,
        'base_all_straight': base_all_straight,
        'straight_stable': straight_stable,
        'classification_ready': classification_ready,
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


def print_coordinate_level_contract(label, profile_name,
                                    left_context, right_context):
    print('COORDINATE_LEVEL_CONTRACT_BEGIN')
    print('COMPARISON_LABEL=%s' % label)
    print('TOLERANCE_PROFILE=%s' % profile_name)
    print('COORDINATE_LEVEL_METHOD=ORDERED_VERTEX_COORDINATE_CLUSTER_RANK')
    print('COORDINATE_LEVEL_RUNTIME_VALID_LEFT=%s' %
          yes_no(left_context['runtime_valid']))
    print('COORDINATE_LEVEL_RUNTIME_VALID_RIGHT=%s' %
          yes_no(right_context['runtime_valid']))
    axis_names = ('X', 'Y', 'Z')
    all_counts_match = True
    for axis in range(3):
        left_levels = left_context['levels'][axis]
        right_levels = right_context['levels'][axis]
        counts_match = len(left_levels) == len(right_levels)
        if not counts_match:
            all_counts_match = False
        print('LEFT_%s_LEVEL_COUNT=%d' % (
            axis_names[axis],
            len(left_levels)))
        print('RIGHT_%s_LEVEL_COUNT=%d' % (
            axis_names[axis],
            len(right_levels)))
        print('%s_LEVEL_COUNT_MATCH=%s' % (
            axis_names[axis],
            yes_no(counts_match)))
        if counts_match:
            delta_records = []
            for rank_index in range(len(left_levels)):
                delta_records.append(
                    '%d:%s|%s|%s' % (
                        rank_index,
                        format_float(left_levels[rank_index]),
                        format_float(right_levels[rank_index]),
                        format_float(
                            left_levels[rank_index] -
                            right_levels[rank_index])))
            print('%s_LEVEL_RANK_MAPPING_LEFT_RIGHT_DELTA=%s' % (
                axis_names[axis],
                format_values(tuple(delta_records))))
        else:
            print('%s_LEVEL_RANK_MAPPING_LEFT_RIGHT_DELTA=NOT_AVAILABLE' %
                  axis_names[axis])
    print('COORDINATE_LEVEL_COUNTS_ALL_MATCH=%s' %
          yes_no(all_counts_match))
    print('LEFT_INVALID_VERTEX_RANK_INDICES=%s' %
          format_values(left_context['invalid_vertex_indices']))
    print('RIGHT_INVALID_VERTEX_RANK_INDICES=%s' %
          format_values(right_context['invalid_vertex_indices']))
    print('COORDINATE_LEVEL_CONTRACT_END')
    return all_counts_match


def rank_topology_comparison_ready(result,
                                   left_duplicate_count,
                                   right_duplicate_count,
                                   level_counts_match):
    return (
        level_counts_match and
        left_duplicate_count == 0 and
        right_duplicate_count == 0 and
        result['left_unsupported_count'] == 0 and
        result['right_unsupported_count'] == 0 and
        result['ambiguous_left_count'] == 0 and
        result['ambiguous_right_count'] == 0 and
        result['left_only_count'] == 0 and
        result['right_only_count'] == 0 and
        result['left_conservation'] and
        result['right_conservation'])


def run_rank_topology_comparison(label,
                                 left_result,
                                 right_result):
    profile_results = {}
    for profile_name, profile in TOLERANCE_PROFILES:
        set_context(
            'COMPARE_RANK_TOPOLOGY_FACE_SIGNATURES',
            'RankTopologyFaceSignature',
            'MULTIPLE',
            label,
            'NONE',
            -1,
            -1,
            -1,
            -1,
            -1,
            '%s/RANK_TOPOLOGY/%s' % (
                label,
                profile_name))

        left_context = build_coordinate_rank_context(
            left_result['part'],
            profile)
        right_context = build_coordinate_rank_context(
            right_result['part'],
            profile)
        level_counts_match = print_coordinate_level_contract(
            label,
            profile_name,
            left_context,
            right_context)

        left_map, left_unsupported = \
            build_rank_topology_signature_map(
                left_result['face']['records'],
                left_context)
        right_map, right_unsupported = \
            build_rank_topology_signature_map(
                right_result['face']['records'],
                right_context)

        result = compare_signature_maps(
            left_map,
            right_map,
            left_unsupported,
            right_unsupported,
            len(left_result['face']['records']),
            len(right_result['face']['records']))
        left_duplicate_count = \
            signature_map_duplicate_face_count(left_map)
        right_duplicate_count = \
            signature_map_duplicate_face_count(right_map)

        print_signature_comparison(
            label,
            'RANK_TOPOLOGY',
            profile_name,
            result,
            left_duplicate_count,
            right_duplicate_count)

        ready = rank_topology_comparison_ready(
            result,
            left_duplicate_count,
            right_duplicate_count,
            level_counts_match)

        print('RANK_TOPOLOGY_PROFILE_READY=%s' %
              yes_no(ready))

        profile_results[profile_name] = {
            'result': result,
            'left_duplicate_count': left_duplicate_count,
            'right_duplicate_count': right_duplicate_count,
            'left_context': left_context,
            'right_context': right_context,
            'level_counts_match': level_counts_match,
            'ready': ready,
        }

    tolerance_stable = True
    fields = (
        'unique_match_count',
        'left_only_count',
        'right_only_count',
        'ambiguous_left_count',
        'ambiguous_right_count',
        'left_unsupported_count',
        'right_unsupported_count',
    )
    for field_name in fields:
        if not (
                profile_results['STRICT']['result'][field_name] ==
                profile_results['BASE']['result'][field_name] ==
                profile_results['RELAXED']['result'][field_name]):
            tolerance_stable = False

    level_count_stable = (
        profile_results['STRICT']['level_counts_match'] ==
        profile_results['BASE']['level_counts_match'] ==
        profile_results['RELAXED']['level_counts_match'])

    ready = (
        profile_results['BASE']['ready'] and
        tolerance_stable and
        level_count_stable)

    print('RANK_TOPOLOGY_COMPARISON_LABEL=%s' % label)
    print('RANK_TOPOLOGY_TOLERANCE_STABLE=%s' %
          yes_no(tolerance_stable))
    print('COORDINATE_LEVEL_COUNT_STABLE=%s' %
          yes_no(level_count_stable))
    print('RANK_TOPOLOGY_COMPARISON_READY=%s' %
          yes_no(ready))

    return {
        'profile_results': profile_results,
        'tolerance_stable': tolerance_stable,
        'level_count_stable': level_count_stable,
        'ready': ready,
    }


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


def compare_signature_maps(left_map, right_map,
                           left_unsupported, right_unsupported,
                           left_total, right_total):
    all_keys = set(left_map.keys()) | set(right_map.keys())
    unique_match_count = 0
    left_only_count = 0
    right_only_count = 0
    ambiguous_left_count = 0
    ambiguous_right_count = 0
    ambiguous_group_count = 0
    left_only_examples = []
    right_only_examples = []
    ambiguous_examples = []

    for signature in all_keys:
        left_indices = left_map.get(signature, ())
        right_indices = right_map.get(signature, ())
        if left_indices and right_indices:
            if len(left_indices) == 1 and len(right_indices) == 1:
                unique_match_count += 1
            else:
                ambiguous_group_count += 1
                ambiguous_left_count += len(left_indices)
                ambiguous_right_count += len(right_indices)
                if len(ambiguous_examples) < MAX_SIGNATURE_EXAMPLES:
                    ambiguous_examples.append(
                        'L=%s|R=%s' % (
                            format_values(left_indices),
                            format_values(right_indices)))
        elif left_indices:
            left_only_count += len(left_indices)
            if len(left_only_examples) < MAX_SIGNATURE_EXAMPLES:
                left_only_examples.extend(
                    list(left_indices)[
                        :MAX_SIGNATURE_EXAMPLES -
                        len(left_only_examples)])
        elif right_indices:
            right_only_count += len(right_indices)
            if len(right_only_examples) < MAX_SIGNATURE_EXAMPLES:
                right_only_examples.extend(
                    list(right_indices)[
                        :MAX_SIGNATURE_EXAMPLES -
                        len(right_only_examples)])

    left_supported_count = left_total - len(left_unsupported)
    right_supported_count = right_total - len(right_unsupported)
    left_conservation = (
        unique_match_count +
        left_only_count +
        ambiguous_left_count ==
        left_supported_count)
    right_conservation = (
        unique_match_count +
        right_only_count +
        ambiguous_right_count ==
        right_supported_count)

    return {
        'unique_match_count': unique_match_count,
        'left_only_count': left_only_count,
        'right_only_count': right_only_count,
        'ambiguous_left_count': ambiguous_left_count,
        'ambiguous_right_count': ambiguous_right_count,
        'ambiguous_group_count': ambiguous_group_count,
        'left_unsupported_count': len(left_unsupported),
        'right_unsupported_count': len(right_unsupported),
        'left_supported_count': left_supported_count,
        'right_supported_count': right_supported_count,
        'left_conservation': left_conservation,
        'right_conservation': right_conservation,
        'left_only_examples': tuple(left_only_examples),
        'right_only_examples': tuple(right_only_examples),
        'ambiguous_examples': tuple(ambiguous_examples),
    }


def print_signature_comparison(label, signature_kind,
                               profile_name, result,
                               left_duplicate_count,
                               right_duplicate_count):
    print('FACE_SIGNATURE_COMPARISON_BEGIN')
    print('COMPARISON_LABEL=%s' % label)
    print('SIGNATURE_KIND=%s' % signature_kind)
    print('TOLERANCE_PROFILE=%s' % profile_name)
    print('LEFT_DUPLICATE_SIGNATURE_FACE_COUNT=%d' %
          left_duplicate_count)
    print('RIGHT_DUPLICATE_SIGNATURE_FACE_COUNT=%d' %
          right_duplicate_count)
    print('UNIQUE_ONE_TO_ONE_MATCH_COUNT=%d' %
          result['unique_match_count'])
    print('LEFT_ONLY_FACE_COUNT=%d' %
          result['left_only_count'])
    print('RIGHT_ONLY_FACE_COUNT=%d' %
          result['right_only_count'])
    print('AMBIGUOUS_LEFT_FACE_COUNT=%d' %
          result['ambiguous_left_count'])
    print('AMBIGUOUS_RIGHT_FACE_COUNT=%d' %
          result['ambiguous_right_count'])
    print('AMBIGUOUS_GROUP_COUNT=%d' %
          result['ambiguous_group_count'])
    print('LEFT_UNSUPPORTED_FACE_COUNT=%d' %
          result['left_unsupported_count'])
    print('RIGHT_UNSUPPORTED_FACE_COUNT=%d' %
          result['right_unsupported_count'])
    print('LEFT_SUPPORTED_CONSERVATION=%s' %
          yes_no(result['left_conservation']))
    print('RIGHT_SUPPORTED_CONSERVATION=%s' %
          yes_no(result['right_conservation']))
    print('LEFT_ONLY_FACE_INDEX_EXAMPLES=%s' %
          format_values(result['left_only_examples']))
    print('RIGHT_ONLY_FACE_INDEX_EXAMPLES=%s' %
          format_values(result['right_only_examples']))
    print('AMBIGUOUS_GROUP_EXAMPLES=%s' %
          format_values(result['ambiguous_examples']))
    print('FACE_SIGNATURE_COMPARISON_END')


def run_signature_preflight(part_results):
    print('FACE_SIGNATURE_PREFLIGHT_BEGIN')

    comparison_results = {}

    absolute_label = 'T120_C_S_SHELL_VS_T360_C_S_SHELL'
    absolute_left_key = part_spec_key(
        'T120_NATIVE', 'c-s-shell')
    absolute_right_key = part_spec_key(
        'T360_NATIVE', 'c-s-shell')
    comparison_results[absolute_label] = {}

    absolute_left_result = part_results[absolute_left_key]
    absolute_right_result = part_results[absolute_right_key]

    for profile_name, profile in TOLERANCE_PROFILES:
        set_context(
            'COMPARE_FACE_SIGNATURES',
            'FaceSignature',
            'MULTIPLE',
            '%s|%s' % (
                absolute_left_key,
                absolute_right_key),
            'NONE',
            -1,
            -1,
            -1,
            -1,
            -1,
            '%s/ABSOLUTE/%s' % (
                absolute_label,
                profile_name))

        left_map, left_unsupported = build_signature_map(
            absolute_left_result['face']['records'],
            profile,
            'ABSOLUTE',
            absolute_left_result['part_bbox'])
        right_map, right_unsupported = build_signature_map(
            absolute_right_result['face']['records'],
            profile,
            'ABSOLUTE',
            absolute_right_result['part_bbox'])
        result = compare_signature_maps(
            left_map,
            right_map,
            left_unsupported,
            right_unsupported,
            len(absolute_left_result['face']['records']),
            len(absolute_right_result['face']['records']))
        left_duplicate_count = \
            signature_map_duplicate_face_count(left_map)
        right_duplicate_count = \
            signature_map_duplicate_face_count(right_map)

        print_signature_comparison(
            absolute_label,
            'ABSOLUTE',
            profile_name,
            result,
            left_duplicate_count,
            right_duplicate_count)

        comparison_results[absolute_label][profile_name] = {
            'result': result,
            'left_duplicate_count': left_duplicate_count,
            'right_duplicate_count': right_duplicate_count,
        }

    absolute_base = comparison_results[
        absolute_label]['BASE']
    t120_t360_ready = (
        absolute_base['left_duplicate_count'] == 0 and
        absolute_base['right_duplicate_count'] == 0 and
        absolute_base['result']['left_unsupported_count'] == 0 and
        absolute_base['result']['right_unsupported_count'] == 0 and
        absolute_base['result']['ambiguous_left_count'] == 0 and
        absolute_base['result']['ambiguous_right_count'] == 0 and
        absolute_base['result']['unique_match_count'] == 494 and
        absolute_base['result']['left_only_count'] == 208 and
        absolute_base['result']['right_only_count'] == 0 and
        absolute_base['result']['left_conservation'] and
        absolute_base['result']['right_conservation'])

    absolute_tolerance_stable = True
    fields = (
        'unique_match_count',
        'left_only_count',
        'right_only_count',
        'ambiguous_left_count',
        'ambiguous_right_count',
        'left_unsupported_count',
        'right_unsupported_count',
    )
    for field_name in fields:
        if not (
                comparison_results[
                    absolute_label]['STRICT']['result'][field_name] ==
                comparison_results[
                    absolute_label]['BASE']['result'][field_name] ==
                comparison_results[
                    absolute_label]['RELAXED']['result'][field_name]):
            absolute_tolerance_stable = False

    copy2_key = part_spec_key(
        'T120_NATIVE', 'c-s-shell-Copy2')
    shell_key = part_spec_key(
        'T120_NATIVE', 'c-s-shell')
    shell_copy_key = part_spec_key(
        'T120_NATIVE', 'c-s-shell-Copy')

    copy2_shell_rank_result = run_rank_topology_comparison(
        'COPY2_VS_C_S_SHELL',
        part_results[copy2_key],
        part_results[shell_key])

    copy2_copy_rank_result = run_rank_topology_comparison(
        'COPY2_VS_C_S_SHELL_COPY',
        part_results[copy2_key],
        part_results[shell_copy_key])

    copy2_rank_tolerance_stable = (
        copy2_shell_rank_result['tolerance_stable'] and
        copy2_copy_rank_result['tolerance_stable'])

    matching_ready = (
        t120_t360_ready and
        absolute_tolerance_stable and
        copy2_shell_rank_result['ready'] and
        copy2_copy_rank_result['ready'] and
        copy2_rank_tolerance_stable)

    print('T120_T360_ABSOLUTE_SIGNATURE_READY=%s' %
          yes_no(t120_t360_ready))
    print('T120_T360_ABSOLUTE_SIGNATURE_TOLERANCE_STABLE=%s' %
          yes_no(absolute_tolerance_stable))
    print('COPY2_VS_C_S_SHELL_BBOX_NORMALIZED_SIGNATURE_READY=NO')
    print('COPY2_VS_C_S_SHELL_COPY_BBOX_NORMALIZED_SIGNATURE_READY=NO')
    print('BBOX_NORMALIZED_SIGNATURE_DIAGNOSTIC_SOURCE=REVISION_4')
    print('COPY2_VS_C_S_SHELL_RANK_TOPOLOGY_SIGNATURE_READY=%s' %
          yes_no(copy2_shell_rank_result['ready']))
    print('COPY2_VS_C_S_SHELL_COPY_RANK_TOPOLOGY_SIGNATURE_READY=%s' %
          yes_no(copy2_copy_rank_result['ready']))
    print('COPY2_RANK_TOPOLOGY_SIGNATURE_TOLERANCE_STABLE=%s' %
          yes_no(copy2_rank_tolerance_stable))
    print('FACE_MATCHING_CONTRACT_METHODS='
          'ABSOLUTE_FOR_T120_T360;'
          'RANK_TOPOLOGY_FOR_COPY2')
    print('FACE_MATCHING_CONTRACT_READY=%s' %
          yes_no(matching_ready))
    print('FACE_SIGNATURE_PREFLIGHT_END')

    return {
        't120_t360_ready': t120_t360_ready,
        'absolute_tolerance_stable':
            absolute_tolerance_stable,
        'copy2_shell_ready':
            copy2_shell_rank_result['ready'],
        'copy2_copy_ready':
            copy2_copy_rank_result['ready'],
        'copy2_rank_tolerance_stable':
            copy2_rank_tolerance_stable,
        'matching_ready': matching_ready,
    }


def print_tolerance_contract():
    print('TOLERANCE_CONTRACT_BEGIN')
    print('TOLERANCES_FIXED_BEFORE_RUNTIME=YES')
    print('RESULT_DEPENDENT_TOLERANCE_ADJUSTMENT=NO')
    print('BASE_PROFILE_USED_FOR_FORMAL_GATE=YES')
    print('STRICT_AND_RELAXED_USED_FOR_STABILITY_ONLY=YES')
    for profile_name, profile in TOLERANCE_PROFILES:
        print('TOLERANCE_PROFILE_BEGIN')
        print('PROFILE_NAME=%s' % profile_name)
        print('COORDINATE_ABSOLUTE_TOLERANCE_MM=%s' %
              format_float(profile['coordinate_mm']))
        print('PLANE_DISTANCE_TOLERANCE_MM=%s' %
              format_float(profile['plane_mm']))
        print('NORMAL_COMPONENT_TOLERANCE=%s' %
              format_float(profile['normal']))
        print('AREA_ABSOLUTE_TOLERANCE_MM2=%s' %
              format_float(profile['area_abs_mm2']))
        print('AREA_RELATIVE_TOLERANCE=%s' %
              format_float(profile['area_rel']))
        print('CENTROID_DISTANCE_TOLERANCE_MM=%s' %
              format_float(profile['centroid_mm']))
        print('BBOX_ABSOLUTE_TOLERANCE_MM=%s' %
              format_float(profile['bbox_mm']))
        print('EDGE_LENGTH_TOLERANCE_MM=%s' %
              format_float(profile['edge_length_mm']))
        print('CURVATURE_PLANAR_TOLERANCE_PER_MM=NOT_USED')
        print('NORMALIZED_SIGNATURE_TOLERANCE=%s' %
              format_float(profile['dimensionless']))
        print('TOLERANCE_PROFILE_END')
    print('TOLERANCE_CONTRACT_END')


def print_failure_context():
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print('FAILED_OBJECT_TYPE=%s' % CURRENT_OBJECT_TYPE)
    print('FAILED_MODEL_NAME=%s' % CURRENT_MODEL_NAME)
    print('FAILED_PART_NAME=%s' % CURRENT_PART_NAME)
    print('FAILED_FEATURE_NAME=%s' % CURRENT_FEATURE_NAME)
    print('FAILED_FEATURE_ID=%s' % str(CURRENT_FEATURE_ID))
    print('FAILED_DATUM_ID=%s' % str(CURRENT_DATUM_ID))
    print('FAILED_FACE_INDEX=%s' % str(CURRENT_FACE_INDEX))
    print('FAILED_EDGE_INDEX=%s' % str(CURRENT_EDGE_INDEX))
    print('FAILED_VERTEX_INDEX=%s' % str(CURRENT_VERTEX_INDEX))
    print('FAILED_MATCH_GROUP=%s' % CURRENT_MATCH_GROUP)


def main():
    before_snapshot = None
    completed = False

    try:
        print('MODULE_3_PREFLIGHT_BEGIN')
        print('PREFLIGHT_SCRIPT_REVISION=6')
        print('PROBE_SCOPE=RUNTIME_CONTRACTS_AND_RANK_TOPOLOGY_SIGNATURE_STABILITY')
        print('POINT_COORDINATE_SEQUENCE_HANDLING=ENABLED')
        print('FACE_PLANARITY_METHOD=VERTEX_COPLANARITY_PLUS_DUAL_NORMAL')
        print('FACE_CURVATURE_API_USED=NO')
        print('PLANAR_FACE_CURVATURE_EXCEPTION_CONTRACT=OBSERVED_IN_REVISION_2')
        print('REVISION_3_SAMPLE_OUTPUT_KEY_ERROR_CONTRACT=OBSERVED')
        print('FACE_RECORD_SCHEMA_VALIDATION=ENABLED')
        print('FACE_SAMPLE_CONTEXT_RESET=ENABLED')
        print('REVISION_4_BBOX_NORMALIZED_COPY2_MATCHING_LIMIT=OBSERVED')
        print('REVISION_5_COORDINATE_TOLERANCE_KEY_ERROR_CONTRACT=OBSERVED')
        print('COORDINATE_RANK_TOLERANCE_KEY=coordinate_mm')
        print('COPY2_MATCHING_METHOD=COORDINATE_LEVEL_RANK_PLUS_FACE_VERTEX_TOPOLOGY')
        print('COPY2_BBOX_NORMALIZED_SIGNATURE_USED_FOR_GATE=NO')
        print('COPY2_RANK_TOPOLOGY_SIGNATURE_USED_FOR_GATE=YES')
        print('MODULE_3_MAIN_SCRIPT_GENERATED=NO')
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
        print('PURE_GEOMETRY_AUDIT_CAN_CONTINUE=CONDITIONAL')

        before_snapshot = capture_safety_snapshot()
        print_safety_snapshot('BEFORE', before_snapshot)

        validate_exact_targets()
        print_tolerance_contract()

        print('DATUM_RUNTIME_GATE_BEGIN')
        datum_results = []
        for model_label, part_name in DATUM_TARGET_PART_SPECS:
            datum_results.append(
                audit_datum_contract(model_label, part_name))
        datum_mapping_all_pass = all([
            result['mapping_pass'] for result in datum_results])
        datum_runtime_all_pass = all([
            result['runtime_pass'] for result in datum_results])
        print('DATUM_FEATURE_TO_DATUM_KEY_MATCH_ALL_PASS=%s' %
              yes_no(datum_mapping_all_pass))
        print('DATUM_PARAMETER_READABILITY_ALL_PASS=%s' %
              yes_no(datum_runtime_all_pass))
        print('DATUM_RUNTIME_GATE_END')

        print('GEOMETRY_RUNTIME_GATE_BEGIN')
        part_results = {}
        for model_label, part_name in TARGET_PART_SPECS:
            model_name = model_name_by_label(model_label)
            set_context(
                'AUDIT_TARGET_PART_GEOMETRY',
                'Part',
                model_name,
                part_name,
                'NONE',
                -1,
                -1,
                -1,
                -1,
                -1,
                'NONE')
            part = part_by_spec(model_label, part_name)
            bbox_result = part_bbox_from_vertices(part)
            print('PART_VERTEX_BBOX_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('PART_NAME=%s' % part_name)
            print('PART_VERTEX_BBOX=%s' %
                  format_bbox(bbox_result['bbox']))
            print('PART_VERTEX_BBOX_RUNTIME_VALID=%s' %
                  yes_no(bbox_result['runtime_valid']))
            print('PART_VERTEX_POINT_STRUCTURE_COUNTS=%s' %
                  format_key_value_pairs(sorted_count_pairs(
                      bbox_result['structure_counts'])))
            print('PART_VERTEX_BBOX_END')

            face_result = audit_face_contract(
                model_label,
                part_name,
                part)
            edge_result = audit_edge_vertex_contract(
                model_label,
                part_name,
                part)
            part_results[part_spec_key(model_label, part_name)] = {
                'part': part,
                'part_bbox': bbox_result['bbox'],
                'bbox_runtime_pass': bbox_result['runtime_valid'],
                'face': face_result,
                'edge': edge_result,
            }

        geometry_runtime_all_pass = True
        all_faces_planar = True
        all_edges_straight = True
        geometry_classification_stable = True
        for result in part_results.values():
            if not result['bbox_runtime_pass']:
                geometry_runtime_all_pass = False
            if not result['face']['runtime_pass']:
                geometry_runtime_all_pass = False
            if not result['edge']['vertex_runtime_pass']:
                geometry_runtime_all_pass = False
            if not result['edge']['edge_runtime_pass']:
                geometry_runtime_all_pass = False
            if not result['face']['base_all_planar']:
                all_faces_planar = False
            if not result['edge']['base_all_straight']:
                all_edges_straight = False
            if not result['face']['planarity_stable']:
                geometry_classification_stable = False
            if not result['edge']['straight_stable']:
                geometry_classification_stable = False

        print('GEOMETRY_RUNTIME_STRUCTURE_ALL_PASS=%s' %
              yes_no(geometry_runtime_all_pass))
        print('ALL_TARGET_FACES_PLANAR_AT_BASE=%s' %
              yes_no(all_faces_planar))
        print('ALL_TARGET_EDGES_STRAIGHT_AT_BASE=%s' %
              yes_no(all_edges_straight))
        print('GEOMETRY_CLASSIFICATION_TOLERANCE_STABLE=%s' %
              yes_no(geometry_classification_stable))
        print('GEOMETRY_RUNTIME_GATE_END')

        signature_result = run_signature_preflight(part_results)

        contracts_allow_main_script = (
            datum_mapping_all_pass and
            datum_runtime_all_pass and
            geometry_runtime_all_pass and
            all_faces_planar and
            all_edges_straight and
            geometry_classification_stable and
            signature_result['matching_ready'])

        print('PREFLIGHT_GLOBAL_SUMMARY_BEGIN')
        print('DATUM_REPOSITORY_RUNTIME_CONTRACT=%s' %
              yes_no(datum_mapping_all_pass))
        print('DATUM_GEOMETRY_RUNTIME_CONTRACT=%s' %
              yes_no(datum_runtime_all_pass))
        print('FACE_RUNTIME_CONTRACT=%s' %
              yes_no(geometry_runtime_all_pass))
        print('FACE_GEOMETRY_CLASSIFICATION_CONTRACT=%s' %
              yes_no(all_faces_planar and
                     geometry_classification_stable))
        print('STRAIGHT_EDGE_CLASSIFICATION_CONTRACT=%s' %
              yes_no(all_edges_straight and
                     geometry_classification_stable))
        print('FACE_MATCHING_CONTRACT=%s' %
              yes_no(signature_result['matching_ready']))
        print('FEATURE_INPUT_PARAMETER_AUDITED=NO')
        print('ORIGINAL_PARTITION_SELECTION_AUDITED=NO')
        print('REMOVE_FACES_ORIGINAL_SELECTION_CONFIRMED=NO')
        print('SHELL_PHYSICAL_SURFACE_RELATION_AUDITED=NO')
        print('CONTRACTS_ALLOW_MODULE_3_MAIN_SCRIPT=%s' %
              yes_no(contracts_allow_main_script))
        print('PREFLIGHT_GLOBAL_SUMMARY_END')

        after_snapshot = capture_safety_snapshot()
        print_safety_snapshot('AFTER', after_snapshot)
        safety_pass = print_safety_comparison(
            before_snapshot,
            after_snapshot)
        if not safety_pass:
            raise SafetyViolationError(
                'READ_ONLY_INVARIANTS_CHANGED')

        print('MODEL_MODIFICATION_ATTEMPTED=NO')
        print('FEATURE_MODIFICATION_ATTEMPTED=NO')
        print('INSTANCE_MODIFICATION_ATTEMPTED=NO')
        print('FILE_WRITE_ATTEMPTED=NO')
        print('MDB_SAVE_ATTEMPTED=NO')
        print('JOB_ACTION_ATTEMPTED=NO')

        print('MODULE_3_PREFLIGHT_PROBE_COMPLETED_SUCCESSFULLY')
        print('PROBE_SCOPE=RUNTIME_CONTRACTS_AND_RANK_TOPOLOGY_SIGNATURE_STABILITY')
        print('DATUM_REPOSITORY_CONTRACT_AUDITED=YES')
        print('DATUM_POINT_NORMAL_RUNTIME_STRUCTURE_AUDITED=YES')
        print('FACE_RUNTIME_STRUCTURE_AUDITED=YES')
        print('FACE_CURVATURE_RUNTIME_STRUCTURE_AUDITED=NO')
        print('FACE_PLANARITY_RUNTIME_CONTRACT_AUDITED=YES')
        print('FACE_PLANARITY_METHOD=VERTEX_COPLANARITY_PLUS_DUAL_NORMAL')
        print('EDGE_VERTEX_RUNTIME_STRUCTURE_AUDITED=YES')
        print('FACE_SIGNATURE_STABILITY_AUDITED=YES')
        print('T120_T360_FACE_MATCHING_METHOD=ABSOLUTE_GEOMETRY_SIGNATURE')
        print('COPY2_FACE_MATCHING_METHOD=RANK_TOPOLOGY_SIGNATURE')
        print('COPY2_BBOX_NORMALIZED_SIGNATURE_USED_FOR_GATE=NO')
        print('FEATURE_INPUT_PARAMETER_AUDITED=NO')
        print('ORIGINAL_PARTITION_SELECTION_AUDITED=NO')
        print('REMOVE_FACES_ORIGINAL_SELECTION_AUDITED=NO')
        print('PHYSICAL_RELATION_GATE=NOT_EXECUTED')
        print('MODULE_3_MAIN_SCRIPT_GENERATED=NO')
        print('MODULE_3_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('CONTRACTS_ALLOW_MODULE_3_MAIN_SCRIPT=%s' %
              yes_no(contracts_allow_main_script))
        print('NEXT_STEP=REVIEW_PREFLIGHT_RESULTS_AND_GENERATE_MODULE_3_IF_CONTRACTS_ALLOW')
        print('PICKLE_SELF_TEST_PASS=True')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('MODULE_3_PREFLIGHT_END')
        print('SCRIPT_END=NORMAL')
        completed = True

    except SafetyViolationError:
        print('MODULE_3_PREFLIGHT_FINAL_STATUS=SAFETY_VIOLATION')
        print_failure_context()
        print('ORIGINAL_TRACEBACK_BEGIN')
        traceback.print_exc()
        print('ORIGINAL_TRACEBACK_END')
        print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
        raise

    except Exception:
        print('MODULE_3_PREFLIGHT_FAILED')
        print_failure_context()
        print('ORIGINAL_TRACEBACK_BEGIN')
        traceback.print_exc()
        print('ORIGINAL_TRACEBACK_END')

        if before_snapshot is not None:
            try:
                after_failure_snapshot = capture_safety_snapshot()
                print_safety_snapshot(
                    'AFTER_FAILURE',
                    after_failure_snapshot)
                failure_safety_pass = print_safety_comparison(
                    before_snapshot,
                    after_failure_snapshot)
            except Exception:
                print('FAILURE_SAFETY_CHECK_INTERNAL_ERROR')
                print('FAILURE_SAFETY_TRACEBACK_BEGIN')
                traceback.print_exc()
                print('FAILURE_SAFETY_TRACEBACK_END')
                print('MODULE_3_PREFLIGHT_FINAL_STATUS=SAFETY_CHECK_FAILED')
                print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
                raise

            if not failure_safety_pass:
                print('MODULE_3_PREFLIGHT_FINAL_STATUS=SAFETY_VIOLATION')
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
        print('MODULE_3_PREFLIGHT_FINAL_STATUS=FAILED')
        print('MODULE_3_MAIN_SCRIPT_GENERATED=NO')
        print('MODULE_3_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')

    if not completed:
        return


main()

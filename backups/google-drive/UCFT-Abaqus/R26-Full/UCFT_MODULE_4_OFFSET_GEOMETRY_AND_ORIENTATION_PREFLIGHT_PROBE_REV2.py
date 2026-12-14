# -*- coding: ascii -*-
from abaqus import mdb
import math
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_4_OFFSET_GEOMETRY_AND_'
    'ORIENTATION_PREFLIGHT_PROBE_REV2.py')
SCRIPT_REVISION = 2

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

MODEL_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT'),
)

TARGET_PARTS = (
    ('T120_NATIVE_REF', 'Buckle-Test-T120-0707',
     'c-s-shell'),
    ('T120_NATIVE_COPY', 'Buckle-Test-T120-0707',
     'c-s-shell-Copy'),
    ('T120_NATIVE_COPY2', 'Buckle-Test-T120-0707',
     'c-s-shell-Copy2'),
    ('T360_NATIVE_REF', 'Buckle-Test-T120-360-0707',
     'c-s-shell'),
    ('T360_NATIVE_COPY', 'Buckle-Test-T120-360-0707',
     'c-s-shell-Copy'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT',
     'C-S-SHELL'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT',
     'C-S-SHELL'),
)

GEOMETRY_COMPARISONS = (
    (
        'REFERENCE_VS_COPY2',
        'Buckle-Test-T120-0707',
        'c-s-shell',
        'c-s-shell-Copy2',
    ),
    (
        'COPY_VS_COPY2',
        'Buckle-Test-T120-0707',
        'c-s-shell-Copy',
        'c-s-shell-Copy2',
    ),
)

REGION_SET_NAMES = (
    '_PickedSet139',
    '_PickedSet61',
)

TOLERANCE_PROFILES = (
    (
        'STRICT',
        {
            'coordinate_mm': 1.0e-8,
            'normal': 1.0e-10,
            'projection_mm': 1.0e-8,
            'tangential_mm': 1.0e-8,
        },
    ),
    (
        'BASE',
        {
            'coordinate_mm': 1.0e-6,
            'normal': 1.0e-8,
            'projection_mm': 1.0e-6,
            'tangential_mm': 1.0e-6,
        },
    ),
    (
        'RELAXED',
        {
            'coordinate_mm': 1.0e-4,
            'normal': 1.0e-6,
            'projection_mm': 1.0e-4,
            'tangential_mm': 1.0e-4,
        },
    ),
)

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_REGION_NAME = 'NONE'
CURRENT_FACE_INDEX = -1
CURRENT_ORIENTATION_INDEX = -1
CURRENT_COMPARISON_LABEL = 'NONE'


class AuditContractError(Exception):
    pass


def set_context(stage, object_type, model_name, part_name,
                region_name, face_index,
                orientation_index, comparison_label):
    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_PART_NAME
    global CURRENT_REGION_NAME
    global CURRENT_FACE_INDEX
    global CURRENT_ORIENTATION_INDEX
    global CURRENT_COMPARISON_LABEL

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_PART_NAME = part_name
    CURRENT_REGION_NAME = region_name
    CURRENT_FACE_INDEX = face_index
    CURRENT_ORIENTATION_INDEX = orientation_index
    CURRENT_COMPARISON_LABEL = comparison_label


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def scalar_text(value):
    if value is None:
        return 'None'
    return str(value)


def sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort()
    return tuple(keys)


def type_name(value):
    return type(value).__name__


def type_qualified_name(value):
    value_type = type(value)
    return '%s.%s' % (
        value_type.__module__, value_type.__name__)


def structure_signature(value, depth):
    qualified = type_qualified_name(value)

    if isinstance(value, tuple):
        if depth >= 2:
            return '%s[%d]' % (
                qualified, len(value))

        child_signatures = []
        for item in value:
            child_signatures.append(
                structure_signature(item, depth + 1))

        return '%s[%d](%s)' % (
            qualified,
            len(value),
            ','.join(child_signatures))

    return qualified


def sequence_text(values):
    if not values:
        return 'NONE'
    return ';'.join([scalar_text(value) for value in values])


def format_float(value):
    if value is None:
        return 'NOT_AVAILABLE'
    return '%.12g' % float(value)


def vector3_or_none(value):
    if not isinstance(value, tuple):
        return None
    if len(value) != 3:
        return None

    result = []
    for item in value:
        if not isinstance(item, (int, float)):
            return None
        result.append(float(item))
    return tuple(result)


def coordinate_vector3_or_none(value):
    direct = vector3_or_none(value)
    if direct is not None:
        return direct

    if not isinstance(value, tuple):
        return None
    if len(value) < 1:
        return None

    return vector3_or_none(value[0])


def integer_tuple_or_none(value):
    if not isinstance(value, tuple):
        return None

    result = []
    for item in value:
        if type(item).__name__ != 'int':
            return None
        result.append(int(item))
    return tuple(result)


def vector_add(left, right):
    return (
        left[0] + right[0],
        left[1] + right[1],
        left[2] + right[2],
    )


def vector_subtract(left, right):
    return (
        left[0] - right[0],
        left[1] - right[1],
        left[2] - right[2],
    )


def vector_scale(value, factor):
    return (
        value[0] * factor,
        value[1] * factor,
        value[2] * factor,
    )


def vector_dot(left, right):
    return (
        left[0] * right[0] +
        left[1] * right[1] +
        left[2] * right[2]
    )


def vector_norm(value):
    return math.sqrt(vector_dot(value, value))


def normalize_vector_or_none(value):
    length = vector_norm(value)
    if length <= 1.0e-20:
        return None

    return (
        value[0] / length,
        value[1] / length,
        value[2] / length,
    )


def principal_axis_class(normal_value, tolerance):
    if normal_value is None:
        return 'INVALID'

    absolute_values = (
        abs(normal_value[0]),
        abs(normal_value[1]),
        abs(normal_value[2]),
    )
    maximum = max(absolute_values)

    if maximum <= tolerance:
        return 'DEGENERATE'

    axis_index = absolute_values.index(maximum)
    other_values = []
    index = 0
    while index < 3:
        if index != axis_index:
            other_values.append(absolute_values[index])
        index += 1

    if max(other_values) > tolerance:
        return 'GENERAL'

    return ('X', 'Y', 'Z')[axis_index]


def signed_principal_class(normal_value, tolerance):
    axis_class = principal_axis_class(
        normal_value, tolerance)

    if axis_class not in ('X', 'Y', 'Z'):
        return axis_class

    axis_index = ('X', 'Y', 'Z').index(axis_class)
    sign_text = '+'
    if normal_value[axis_index] < 0.0:
        sign_text = '-'

    return '%s%s' % (sign_text, axis_class)


def normalized_offset(offset_type, offset_value):
    offset_type_text = str(offset_type)

    if offset_type_text == 'TOP_SURFACE':
        return 0.5
    if offset_type_text == 'BOTTOM_SURFACE':
        return -0.5
    if offset_type_text == 'MIDDLE_SURFACE':
        return 0.0
    if offset_type_text == 'SINGLE_VALUE':
        return float(offset_value)

    return None


def capture_snapshot():
    snapshot = {
        'model_names': sorted_keys(mdb.models),
        'job_names': sorted_keys(mdb.jobs),
        'mdb_path_name': str(mdb.pathName),
        'working_directory': os.getcwd(),
        'models': {},
    }

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        model_record = {
            'part_names': sorted_keys(model.parts),
            'section_names': sorted_keys(model.sections),
            'material_names': sorted_keys(model.materials),
            'parts': {},
        }

        for part_name in model_record['part_names']:
            part = model.parts[part_name]
            orientation_records = []

            orientation_index = 0
            while orientation_index < len(
                    part.materialOrientations):
                orientation_object = (
                    part.materialOrientations[
                        orientation_index])
                orientation_records.append((
                    type_qualified_name(
                        orientation_object),
                    str(orientation_object.orientationType),
                    str(orientation_object.axis),
                    str(orientation_object.angle),
                    str(orientation_object.stackDirection),
                    str(orientation_object.fieldName),
                    str(orientation_object.additionalRotationType),
                    str(orientation_object.additionalRotationField),
                    str(orientation_object.region),
                ))
                orientation_index += 1

            model_record['parts'][part_name] = (
                len(part.cells),
                len(part.faces),
                len(part.edges),
                len(part.vertices),
                len(part.nodes),
                len(part.elements),
                len(part.sectionAssignments),
                len(part.materialOrientations),
                sorted_keys(part.compositeLayups),
                tuple(orientation_records),
            )

        snapshot['models'][model_label] = model_record

    return snapshot


def compare_snapshots(before_snapshot, after_snapshot):
    checks = (
        (
            'MODEL_NAMES_UNCHANGED',
            before_snapshot['model_names'] ==
            after_snapshot['model_names'],
        ),
        (
            'JOB_NAMES_UNCHANGED',
            before_snapshot['job_names'] ==
            after_snapshot['job_names'],
        ),
        (
            'MDB_PATH_NAME_UNCHANGED',
            before_snapshot['mdb_path_name'] ==
            after_snapshot['mdb_path_name'],
        ),
        (
            'WORKING_DIRECTORY_UNCHANGED',
            before_snapshot['working_directory'] ==
            after_snapshot['working_directory'],
        ),
        (
            'MODEL_PART_ORIENTATION_STATE_UNCHANGED',
            before_snapshot['models'] ==
            after_snapshot['models'],
        ),
    )

    all_pass = True
    for check_name, check_value in checks:
        print('%s=%s' % (
            check_name,
            yes_no(check_value)))
        if not check_value:
            all_pass = False

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if all_pass else 'FAIL'))

    return all_pass


def validate_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'MDB',
        'NONE',
        'NONE',
        'NONE',
        -1,
        -1,
        'NONE')

    print('EXACT_TARGET_VALIDATION_BEGIN')
    print('EXPECTED_CAE_PATH=%s' % EXPECTED_CAE_PATH)
    print('ACTUAL_CAE_PATH=%s' % str(mdb.pathName))

    path_match = (
        os.path.normcase(
            os.path.normpath(str(mdb.pathName))) ==
        os.path.normcase(
            os.path.normpath(EXPECTED_CAE_PATH)))

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))

    all_pass = path_match

    for model_label, model_name in MODEL_TARGETS:
        present = model_name in mdb.models.keys()

        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(present)))

        if not present:
            all_pass = False

    for part_label, model_name, part_name in (
            TARGET_PARTS):
        present = False

        if model_name in mdb.models.keys():
            present = (
                part_name in
                mdb.models[model_name].parts.keys())

        print('PART_TARGET=%s|%s|%s|PRESENT=%s' % (
            part_label,
            model_name,
            part_name,
            yes_no(present)))

        if not present:
            all_pass = False

    print('EXACT_TARGET_VALIDATION=%s' % (
        'PASS' if all_pass else 'FAIL'))
    print('EXACT_TARGET_VALIDATION_END')

    if not all_pass:
        raise AuditContractError(
            'EXACT_TARGET_VALIDATION_FAILED')


def resolve_internal_or_public_set(part, set_name):
    if set_name in part.allSets.keys():
        return {
            'repository': 'PART_ALLSETS',
            'set_object': part.allSets[set_name],
        }

    if set_name in part.allInternalSets.keys():
        return {
            'repository': 'PART_ALLINTERNALSETS',
            'set_object': part.allInternalSets[set_name],
        }

    return None


def section_assignment_for_set(part, set_name):
    matched_assignments = []

    assignment_index = 0
    while assignment_index < len(part.sectionAssignments):
        assignment = part.sectionAssignments[
            assignment_index]
        region = assignment.region

        if (
                isinstance(region, tuple) and
                len(region) == 5 and
                type_name(region[0]) == 'str' and
                str(region[0]) == str(set_name)):
            matched_assignments.append((
                assignment_index,
                assignment,
            ))

        assignment_index += 1

    if len(matched_assignments) != 1:
        return None

    return matched_assignments[0]


def section_thickness_and_offset(model, part, set_name):
    assignment_record = section_assignment_for_set(
        part, set_name)

    if assignment_record is None:
        return None

    assignment_index = assignment_record[0]
    assignment = assignment_record[1]
    section_name = assignment.sectionName

    if section_name not in model.sections.keys():
        return None

    section_object = model.sections[section_name]

    if type_name(section_object) != (
            'HomogeneousShellSection'):
        return None

    thickness = float(section_object.thickness)
    normalized_value = normalized_offset(
        assignment.offsetType,
        assignment.offset)

    if normalized_value is None:
        return None

    return {
        'assignment_index': assignment_index,
        'section_name': section_name,
        'thickness': thickness,
        'offset_type': str(assignment.offsetType),
        'offset_value': float(assignment.offset),
        'normalized_offset': normalized_value,
        'reference_shift':
            normalized_value * thickness,
    }


def face_record(part, face):
    set_context(
        'READ_FACE_GEOMETRY',
        'Face',
        CURRENT_MODEL_NAME,
        CURRENT_PART_NAME,
        CURRENT_REGION_NAME,
        int(face.index),
        -1,
        CURRENT_COMPARISON_LABEL)

    raw_centroid = face.getCentroid()
    centroid = coordinate_vector3_or_none(
        raw_centroid)

    if centroid is None:
        return None

    raw_normal = face.getNormal(
        point=centroid)
    normal_value = vector3_or_none(
        raw_normal)

    if normal_value is None:
        return None

    normal_value = normalize_vector_or_none(
        normal_value)

    if normal_value is None:
        return None

    raw_vertex_ids = face.getVertices()
    raw_edge_ids = face.getEdges()

    vertex_ids = integer_tuple_or_none(
        raw_vertex_ids)
    edge_ids = integer_tuple_or_none(
        raw_edge_ids)

    if vertex_ids is None or edge_ids is None:
        return None

    adjacent_faces = face.getAdjacentFaces()
    adjacent_indices = []

    for adjacent_face in adjacent_faces:
        adjacent_indices.append(
            int(adjacent_face.index))

    return {
        'index': int(face.index),
        'centroid': centroid,
        'normal': normal_value,
        'principal_class':
            principal_axis_class(
                normal_value, 1.0e-8),
        'signed_principal_class':
            signed_principal_class(
                normal_value, 1.0e-8),
        'vertex_ids': vertex_ids,
        'edge_ids': edge_ids,
        'adjacent_indices':
            tuple(sorted(adjacent_indices)),
        'area': float(
            face.getSize(printResults=False)),
    }


def cluster_coordinate_levels(values, tolerance):
    levels = []
    sorted_values = sorted(values)

    for value in sorted_values:
        float_value = float(value)

        if not levels:
            levels.append(float_value)
        elif abs(float_value - levels[-1]) > tolerance:
            levels.append(float_value)

    return tuple(levels)


def coordinate_level_rank(value, levels, tolerance):
    matched_rank = None

    rank_index = 0
    while rank_index < len(levels):
        if abs(float(value) - levels[rank_index]) <= (
                tolerance):
            if matched_rank is not None:
                return None
            matched_rank = rank_index
        rank_index += 1

    return matched_rank


def coordinate_rank_context(part, tolerance):
    values_by_axis = [[], [], []]
    vertex_points = {}

    for vertex in part.vertices:
        point = coordinate_vector3_or_none(
            vertex.pointOn)

        if point is None:
            return None

        vertex_index = int(vertex.index)
        vertex_points[vertex_index] = point

        axis = 0
        while axis < 3:
            values_by_axis[axis].append(
                point[axis])
            axis += 1

    levels = []
    axis = 0
    while axis < 3:
        levels.append(
            cluster_coordinate_levels(
                values_by_axis[axis],
                tolerance))
        axis += 1

    levels = tuple(levels)
    vertex_ranks = {}

    for vertex_index in sorted(
            vertex_points.keys()):
        point = vertex_points[vertex_index]
        rank_triplet = []

        axis = 0
        while axis < 3:
            rank_value = coordinate_level_rank(
                point[axis],
                levels[axis],
                tolerance)

            if rank_value is None:
                return None

            rank_triplet.append(rank_value)
            axis += 1

        vertex_ranks[vertex_index] = tuple(
            rank_triplet)

    return {
        'levels': levels,
        'vertex_ranks': vertex_ranks,
    }


def rank_topology_signature(record, rank_context):
    if record is None or rank_context is None:
        return None

    if record['principal_class'] not in (
            'X', 'Y', 'Z'):
        return None

    rank_triplets = []

    for vertex_id in record['vertex_ids']:
        if vertex_id not in (
                rank_context['vertex_ranks']):
            return None

        rank_triplets.append(
            rank_context['vertex_ranks'][
                vertex_id])

    return (
        'PLANAR_RANK_TOPOLOGY',
        record['principal_class'],
        tuple(sorted(rank_triplets)),
        len(record['edge_ids']),
        len(record['vertex_ids']),
        len(record['adjacent_indices']),
    )


def build_region_signature_map(part, set_name,
                               rank_context):
    set_record = resolve_internal_or_public_set(
        part, set_name)

    if set_record is None:
        return None

    set_object = set_record['set_object']
    signature_map = {}
    records_by_index = {}
    unsupported_indices = []

    for face in set_object.faces:
        record = face_record(part, face)

        if record is None:
            unsupported_indices.append(
                int(face.index))
            continue

        signature = rank_topology_signature(
            record, rank_context)

        if signature is None:
            unsupported_indices.append(
                record['index'])
            continue

        signature_map.setdefault(
            signature, []).append(
                record['index'])
        records_by_index[
            record['index']] = record

    for signature in signature_map:
        signature_map[signature] = tuple(
            sorted(signature_map[signature]))

    return {
        'repository': set_record['repository'],
        'face_count': len(set_object.faces),
        'signature_map': signature_map,
        'records_by_index': records_by_index,
        'unsupported_indices':
            tuple(sorted(unsupported_indices)),
    }


def compare_signature_maps(left_record, right_record):
    left_map = left_record['signature_map']
    right_map = right_record['signature_map']

    all_signatures = sorted(
        set(left_map.keys()) |
        set(right_map.keys()))

    unique_pairs = []
    left_only = []
    right_only = []
    ambiguous_signatures = []

    for signature in all_signatures:
        left_indices = left_map.get(signature, ())
        right_indices = right_map.get(signature, ())

        if (
                len(left_indices) == 1 and
                len(right_indices) == 1):
            unique_pairs.append((
                left_indices[0],
                right_indices[0],
            ))
        elif (
                len(left_indices) > 0 and
                len(right_indices) == 0):
            left_only.extend(left_indices)
        elif (
                len(right_indices) > 0 and
                len(left_indices) == 0):
            right_only.extend(right_indices)
        else:
            ambiguous_signatures.append((
                signature,
                left_indices,
                right_indices,
            ))

    return {
        'unique_pairs':
            tuple(sorted(unique_pairs)),
        'left_only':
            tuple(sorted(left_only)),
        'right_only':
            tuple(sorted(right_only)),
        'ambiguous_signatures':
            tuple(ambiguous_signatures),
    }


def minimum_value(values):
    if not values:
        return None
    return min(values)


def maximum_value(values):
    if not values:
        return None
    return max(values)


def mean_value(values):
    if not values:
        return None
    return sum(values) / float(len(values))


def audit_geometry_comparison_profile(
        comparison_label,
        model_name,
        left_part_name,
        right_part_name,
        set_name,
        profile_name,
        profile):

    set_context(
        'AUDIT_OFFSET_GEOMETRY_COMPARISON',
        'FacePair',
        model_name,
        'MULTIPLE',
        set_name,
        -1,
        -1,
        comparison_label)

    model = mdb.models[model_name]
    left_part = model.parts[left_part_name]
    right_part = model.parts[right_part_name]

    left_context = coordinate_rank_context(
        left_part,
        profile['coordinate_mm'])
    right_context = coordinate_rank_context(
        right_part,
        profile['coordinate_mm'])

    if left_context is None or right_context is None:
        raise AuditContractError(
            'COORDINATE_RANK_CONTEXT_FAILED')

    left_level_counts = tuple([
        len(levels)
        for levels in left_context['levels']])
    right_level_counts = tuple([
        len(levels)
        for levels in right_context['levels']])

    level_counts_match = (
        left_level_counts ==
        right_level_counts)

    left_region = build_region_signature_map(
        left_part,
        set_name,
        left_context)
    right_region = build_region_signature_map(
        right_part,
        set_name,
        right_context)

    if left_region is None or right_region is None:
        raise AuditContractError(
            'OFFSET_REGION_SET_RESOLUTION_FAILED')

    comparison = compare_signature_maps(
        left_region,
        right_region)

    left_assignment = section_thickness_and_offset(
        model,
        left_part,
        set_name)
    right_assignment = section_thickness_and_offset(
        model,
        right_part,
        set_name)

    if left_assignment is None or right_assignment is None:
        raise AuditContractError(
            'OFFSET_ASSIGNMENT_RESOLUTION_FAILED')

    thickness_match = abs(
        left_assignment['thickness'] -
        right_assignment['thickness']) <= (
            profile['projection_mm'])

    expected_projection = (
        right_assignment['reference_shift'] -
        left_assignment['reference_shift'])

    normal_dot_values = []
    projection_values = []
    tangential_values = []
    normal_alignment_fail_count = 0
    expected_projection_match_count = 0
    tangential_zero_match_count = 0
    combined_expected_match_count = 0

    for left_index, right_index in (
            comparison['unique_pairs']):
        left_face = left_region[
            'records_by_index'][left_index]
        right_face = right_region[
            'records_by_index'][right_index]

        normal_dot = vector_dot(
            left_face['normal'],
            right_face['normal'])
        normal_dot_values.append(normal_dot)

        normal_aligned = (
            normal_dot >=
            1.0 - profile['normal'])

        if not normal_aligned:
            normal_alignment_fail_count += 1

        delta = vector_subtract(
            right_face['centroid'],
            left_face['centroid'])

        projection = vector_dot(
            delta,
            left_face['normal'])

        tangential_vector = vector_subtract(
            delta,
            vector_scale(
                left_face['normal'],
                projection))

        tangential = vector_norm(
            tangential_vector)

        projection_values.append(projection)
        tangential_values.append(tangential)

        projection_match = (
            abs(
                projection -
                expected_projection) <=
            profile['projection_mm'])

        tangential_match = (
            tangential <=
            profile['tangential_mm'])

        if projection_match:
            expected_projection_match_count += 1

        if tangential_match:
            tangential_zero_match_count += 1

        if (
                normal_aligned and
                projection_match and
                tangential_match):
            combined_expected_match_count += 1

    unique_pair_count = len(
        comparison['unique_pairs'])

    signature_bijection = (
        left_region['face_count'] ==
        right_region['face_count'] and
        unique_pair_count ==
        left_region['face_count'] and
        len(comparison['left_only']) == 0 and
        len(comparison['right_only']) == 0 and
        len(comparison['ambiguous_signatures']) == 0 and
        len(left_region['unsupported_indices']) == 0 and
        len(right_region['unsupported_indices']) == 0)

    measurement_complete = (
        signature_bijection and
        len(projection_values) ==
        unique_pair_count and
        len(tangential_values) ==
        unique_pair_count)

    normal_projection_component_pass = (
        measurement_complete and
        thickness_match and
        normal_alignment_fail_count == 0 and
        expected_projection_match_count ==
        unique_pair_count)

    pure_normal_translation_pass = (
        normal_projection_component_pass and
        tangential_zero_match_count ==
        unique_pair_count)

    expected_relation_pass = (
        pure_normal_translation_pass)

    print('OFFSET_GEOMETRY_PROFILE_RESULT_BEGIN')
    print('COMPARISON_LABEL=%s' % (
        comparison_label))
    print('MODEL_NAME=%s' % model_name)
    print('LEFT_PART_NAME=%s' % left_part_name)
    print('RIGHT_PART_NAME=%s' % right_part_name)
    print('REGION_SET_NAME=%s' % set_name)
    print('TOLERANCE_PROFILE=%s' % profile_name)
    print('LEFT_REGION_REPOSITORY=%s' % (
        left_region['repository']))
    print('RIGHT_REGION_REPOSITORY=%s' % (
        right_region['repository']))
    print('LEFT_REGION_FACE_COUNT=%d' % (
        left_region['face_count']))
    print('RIGHT_REGION_FACE_COUNT=%d' % (
        right_region['face_count']))
    print('LEFT_COORDINATE_LEVEL_COUNTS=%s' % (
        sequence_text(left_level_counts)))
    print('RIGHT_COORDINATE_LEVEL_COUNTS=%s' % (
        sequence_text(right_level_counts)))
    print('COORDINATE_LEVEL_COUNTS_MATCH=%s' % yes_no(
        level_counts_match))
    print('UNIQUE_FACE_PAIR_COUNT=%d' % (
        unique_pair_count))
    print('LEFT_ONLY_FACE_COUNT=%d' % (
        len(comparison['left_only'])))
    print('RIGHT_ONLY_FACE_COUNT=%d' % (
        len(comparison['right_only'])))
    print('AMBIGUOUS_SIGNATURE_COUNT=%d' % (
        len(
            comparison['ambiguous_signatures'])))
    print('LEFT_UNSUPPORTED_FACE_COUNT=%d' % (
        len(
            left_region['unsupported_indices'])))
    print('RIGHT_UNSUPPORTED_FACE_COUNT=%d' % (
        len(
            right_region['unsupported_indices'])))
    print('FACE_SIGNATURE_BIJECTION=%s' % yes_no(
        signature_bijection))
    print('LEFT_OFFSET_TYPE=%s' % (
        left_assignment['offset_type']))
    print('RIGHT_OFFSET_TYPE=%s' % (
        right_assignment['offset_type']))
    print('LEFT_SECTION_THICKNESS_MM=%s' % format_float(
        left_assignment['thickness']))
    print('RIGHT_SECTION_THICKNESS_MM=%s' % format_float(
        right_assignment['thickness']))
    print('SECTION_THICKNESS_MATCH=%s' % yes_no(
        thickness_match))
    print('LEFT_REFERENCE_SHIFT_MM=%s' % format_float(
        left_assignment['reference_shift']))
    print('RIGHT_REFERENCE_SHIFT_MM=%s' % format_float(
        right_assignment['reference_shift']))
    print('EXPECTED_RIGHT_MINUS_LEFT_NORMAL_'
          'PROJECTION_MM=%s' % format_float(
              expected_projection))
    print('NORMAL_DOT_MIN=%s' % format_float(
        minimum_value(normal_dot_values)))
    print('NORMAL_DOT_MAX=%s' % format_float(
        maximum_value(normal_dot_values)))
    print('NORMAL_ALIGNMENT_FAIL_COUNT=%d' % (
        normal_alignment_fail_count))
    print('CENTROID_DELTA_NORMAL_PROJECTION_MIN_MM=%s' % (
        format_float(
            minimum_value(projection_values))))
    print('CENTROID_DELTA_NORMAL_PROJECTION_MAX_MM=%s' % (
        format_float(
            maximum_value(projection_values))))
    print('CENTROID_DELTA_NORMAL_PROJECTION_MEAN_MM=%s' % (
        format_float(
            mean_value(projection_values))))
    print('CENTROID_DELTA_TANGENTIAL_MIN_MM=%s' % (
        format_float(
            minimum_value(tangential_values))))
    print('CENTROID_DELTA_TANGENTIAL_MAX_MM=%s' % (
        format_float(
            maximum_value(tangential_values))))
    print('CENTROID_DELTA_TANGENTIAL_MEAN_MM=%s' % (
        format_float(
            mean_value(tangential_values))))
    print('EXPECTED_PROJECTION_MATCH_COUNT=%d' % (
        expected_projection_match_count))
    print('ZERO_TANGENTIAL_MATCH_COUNT=%d' % (
        tangential_zero_match_count))
    print('COMBINED_EXPECTED_RELATION_MATCH_COUNT=%d' % (
        combined_expected_match_count))
    print('OFFSET_GEOMETRY_MEASUREMENT_COMPLETE=%s' % yes_no(
        measurement_complete))
    print('NORMAL_PROJECTION_COMPONENT_MATCHES_'
          'REFERENCE_SURFACE_SEPARATION=%s' % yes_no(
              normal_projection_component_pass))
    print('PURE_NORMAL_TRANSLATION_FOR_ALL_FACE_PAIRS=%s' % yes_no(
        pure_normal_translation_pass))
    print('SAME_PHYSICAL_LAYER_REFERENCE_SURFACE_'
          'RELATION_PASS=%s' % yes_no(
              expected_relation_pass))
    print('GEOMETRY_CAUSAL_RELATION_CONFIRMED=NO')
    print('OFFSET_GEOMETRY_PROFILE_RESULT_END')

    return {
        'profile_name': profile_name,
        'signature_bijection':
            signature_bijection,
        'measurement_complete':
            measurement_complete,
        'normal_projection_component_pass':
            normal_projection_component_pass,
        'pure_normal_translation_pass':
            pure_normal_translation_pass,
        'expected_relation_pass':
            expected_relation_pass,
        'unique_pair_count':
            unique_pair_count,
        'expected_projection':
            expected_projection,
        'projection_min':
            minimum_value(projection_values),
        'projection_max':
            maximum_value(projection_values),
        'tangential_max':
            maximum_value(tangential_values),
        'normal_alignment_fail_count':
            normal_alignment_fail_count,
    }


def profile_results_stable(profile_results):
    strict_result = profile_results['STRICT']
    base_result = profile_results['BASE']
    relaxed_result = profile_results['RELAXED']

    fields = (
        'signature_bijection',
        'measurement_complete',
        'normal_projection_component_pass',
        'pure_normal_translation_pass',
        'expected_relation_pass',
        'unique_pair_count',
        'normal_alignment_fail_count',
    )

    for field_name in fields:
        if not (
                strict_result[field_name] ==
                base_result[field_name] ==
                relaxed_result[field_name]):
            return False

    return True


def audit_offset_geometry_relations():
    print('OFFSET_GEOMETRY_RELATION_AUDIT_BEGIN')

    all_measurements_complete = True
    result_matrix = {}

    for (
            comparison_label,
            model_name,
            left_part_name,
            right_part_name) in (
                GEOMETRY_COMPARISONS):

        for set_name in REGION_SET_NAMES:
            profile_results = {}

            for profile_name, profile in (
                    TOLERANCE_PROFILES):
                profile_result = (
                    audit_geometry_comparison_profile(
                        comparison_label,
                        model_name,
                        left_part_name,
                        right_part_name,
                        set_name,
                        profile_name,
                        profile))
                profile_results[
                    profile_name] = profile_result

            stable = profile_results_stable(
                profile_results)
            base_result = profile_results['BASE']

            if not base_result[
                    'measurement_complete']:
                all_measurements_complete = False

            result_key = (
                comparison_label,
                set_name)
            result_matrix[result_key] = {
                'stable': stable,
                'base': base_result,
            }

            print('OFFSET_GEOMETRY_COMPARISON_SUMMARY_BEGIN')
            print('COMPARISON_LABEL=%s' % (
                comparison_label))
            print('REGION_SET_NAME=%s' % (
                set_name))
            print('TOLERANCE_STABLE=%s' % yes_no(
                stable))
            print('BASE_FACE_SIGNATURE_BIJECTION=%s' % yes_no(
                base_result['signature_bijection']))
            print('BASE_MEASUREMENT_COMPLETE=%s' % yes_no(
                base_result['measurement_complete']))
            print('BASE_NORMAL_PROJECTION_COMPONENT_MATCH=%s' % yes_no(
                base_result[
                    'normal_projection_component_pass']))
            print('BASE_PURE_NORMAL_TRANSLATION_FOR_ALL_PAIRS=%s' % yes_no(
                base_result[
                    'pure_normal_translation_pass']))
            print('BASE_EXPECTED_REFERENCE_SURFACE_'
                  'RELATION_PASS=%s' % yes_no(
                      base_result[
                          'expected_relation_pass']))
            print('GEOMETRY_CAUSAL_RELATION_CONFIRMED=NO')
            print('OFFSET_GEOMETRY_COMPARISON_SUMMARY_END')

    print('OFFSET_GEOMETRY_RELATION_MEASUREMENT_'
          'CONTRACT=%s' % yes_no(
              all_measurements_complete))
    print('OFFSET_GEOMETRY_RELATION_AUDIT_END')

    return {
        'all_measurements_complete':
            all_measurements_complete,
        'result_matrix': result_matrix,
    }


def orientation_region_tuple_contract(region):
    descriptor = type_qualified_name(region)
    signature = structure_signature(region, 0)

    contract_valid = False
    set_name = None
    owner_name = None
    flags = None

    if isinstance(region, tuple) and len(region) == 5:
        item_type_names = tuple([
            type_name(item) for item in region
        ])

        if item_type_names == (
                'str', 'str', 'int', 'int', 'int'):
            contract_valid = True
            set_name = region[0]
            owner_name = region[1]
            flags = (
                int(region[2]),
                int(region[3]),
                int(region[4]),
            )

    return {
        'runtime_type': descriptor,
        'signature': signature,
        'contract_valid': contract_valid,
        'set_name': set_name,
        'owner_name': owner_name,
        'flags': flags,
    }


def resolve_orientation_region(part, region):
    tuple_record = orientation_region_tuple_contract(
        region)

    resolution_repository = 'NOT_RESOLVED'
    set_object = None

    if tuple_record['contract_valid']:
        set_name = tuple_record['set_name']

        if set_name in part.allSets.keys():
            resolution_repository = 'PART_ALLSETS'
            set_object = part.allSets[set_name]
        elif set_name in part.allInternalSets.keys():
            resolution_repository = (
                'PART_ALLINTERNALSETS')
            set_object = part.allInternalSets[set_name]

    return {
        'tuple_record': tuple_record,
        'resolution_repository':
            resolution_repository,
        'set_object': set_object,
        'resolved': set_object is not None,
    }


def orientation_region_counts(set_object):
    if set_object is None:
        return {
            'cells': -1,
            'faces': -1,
            'edges': -1,
            'vertices': -1,
            'nodes': -1,
            'elements': -1,
        }

    return {
        'cells': len(set_object.cells),
        'faces': len(set_object.faces),
        'edges': len(set_object.edges),
        'vertices': len(set_object.vertices),
        'nodes': len(set_object.nodes),
        'elements': len(set_object.elements),
    }


def format_entity_counts(counts):
    return (
        'cells=%d;faces=%d;edges=%d;'
        'vertices=%d;nodes=%d;elements=%d' %
        (
            counts['cells'],
            counts['faces'],
            counts['edges'],
            counts['vertices'],
            counts['nodes'],
            counts['elements'],
        ))



def orientation_object_record(
        model_name,
        part_name,
        part,
        orientation_index,
        orientation_object):

    set_context(
        'READ_MATERIAL_ORIENTATION_MEMBERS',
        'MaterialOrientation',
        model_name,
        part_name,
        'NONE',
        -1,
        orientation_index,
        'NONE')

    region = orientation_object.region
    region_resolution = resolve_orientation_region(
        part, region)
    region_counts = orientation_region_counts(
        region_resolution['set_object'])
    tuple_record = region_resolution[
        'tuple_record']

    record = {
        'runtime_type':
            type_qualified_name(
                orientation_object),
        'region_runtime_type':
            tuple_record['runtime_type'],
        'region_structure_signature':
            tuple_record['signature'],
        'region_tuple_contract_valid':
            tuple_record['contract_valid'],
        'region_set_name':
            tuple_record['set_name'],
        'region_owner_name':
            tuple_record['owner_name'],
        'region_flags':
            tuple_record['flags'],
        'region_resolved':
            region_resolution['resolved'],
        'region_resolution_repository':
            region_resolution[
                'resolution_repository'],
        'region_counts': region_counts,
        'localCsys':
            orientation_object.localCsys,
        'axis':
            orientation_object.axis,
        'angle':
            orientation_object.angle,
        'stackDirection':
            orientation_object.stackDirection,
        'fieldName':
            orientation_object.fieldName,
        'orientationType':
            orientation_object.orientationType,
        'additionalRotationType':
            orientation_object.additionalRotationType,
        'additionalRotationField':
            orientation_object.additionalRotationField,
        'normalAxisDirection':
            orientation_object.normalAxisDirection,
        'normalAxisDefinition':
            orientation_object.normalAxisDefinition,
        'normalAxisRegion':
            orientation_object.normalAxisRegion,
        'normalAxisDatum':
            orientation_object.normalAxisDatum,
        'flipNormalDirection':
            orientation_object.flipNormalDirection,
        'normalAxisVector':
            orientation_object.normalAxisVector,
        'primaryAxisDirection':
            orientation_object.primaryAxisDirection,
        'primaryAxisDefinition':
            orientation_object.primaryAxisDefinition,
        'primaryAxisRegion':
            orientation_object.primaryAxisRegion,
        'primaryAxisDatum':
            orientation_object.primaryAxisDatum,
        'flipPrimaryDirection':
            orientation_object.flipPrimaryDirection,
        'primaryAxisVector':
            orientation_object.primaryAxisVector,
    }

    return record


def print_orientation_record(
        model_label,
        model_name,
        part_name,
        orientation_index,
        record):

    print('MATERIAL_ORIENTATION_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('ORIENTATION_INDEX=%d' % (
        orientation_index))
    print('ORIENTATION_RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('REGION_RUNTIME_TYPE=%s' % (
        record['region_runtime_type']))
    print('REGION_STRUCTURE_SIGNATURE=%s' % (
        record['region_structure_signature']))
    print('REGION_RS001_VALUE_CONTRACT=%s' % yes_no(
        record['region_tuple_contract_valid']))
    print('REGION_SET_NAME=%s' % scalar_text(
        record['region_set_name']))
    print('REGION_OWNER_NAME=%s' % scalar_text(
        record['region_owner_name']))
    if record['region_flags'] is None:
        print('REGION_FLAGS=NOT_AVAILABLE')
    else:
        print('REGION_FLAGS=%d;%d;%d' % (
            record['region_flags'][0],
            record['region_flags'][1],
            record['region_flags'][2]))
    print('REGION_SET_RESOLVED=%s' % yes_no(
        record['region_resolved']))
    print('REGION_SET_RESOLUTION_REPOSITORY=%s' % (
        record['region_resolution_repository']))
    print('REGION_ENTITY_COUNTS=%s' % (
        format_entity_counts(
            record['region_counts'])))
    print('LOCAL_CSYS_RUNTIME_TYPE=%s' % (
        type_qualified_name(
            record['localCsys'])
        if record['localCsys'] is not None
        else 'None'))
    print('LOCAL_CSYS_VALUE=%s' % scalar_text(
        record['localCsys']))
    print('AXIS=%s' % scalar_text(
        record['axis']))
    print('ANGLE=%s' % scalar_text(
        record['angle']))
    print('STACK_DIRECTION=%s' % scalar_text(
        record['stackDirection']))
    print('FIELD_NAME=%s' % scalar_text(
        record['fieldName']))
    print('ORIENTATION_TYPE=%s' % scalar_text(
        record['orientationType']))
    print('ADDITIONAL_ROTATION_TYPE=%s' % scalar_text(
        record['additionalRotationType']))
    print('ADDITIONAL_ROTATION_FIELD=%s' % scalar_text(
        record['additionalRotationField']))
    print('NORMAL_AXIS_DIRECTION=%s' % scalar_text(
        record['normalAxisDirection']))
    print('NORMAL_AXIS_DEFINITION=%s' % scalar_text(
        record['normalAxisDefinition']))
    print('NORMAL_AXIS_REGION_RUNTIME_TYPE=%s' % (
        type_qualified_name(
            record['normalAxisRegion'])
        if record['normalAxisRegion'] is not None
        else 'None'))
    print('NORMAL_AXIS_DATUM_RUNTIME_TYPE=%s' % (
        type_qualified_name(
            record['normalAxisDatum'])
        if record['normalAxisDatum'] is not None
        else 'None'))
    print('FLIP_NORMAL_DIRECTION=%s' % scalar_text(
        record['flipNormalDirection']))
    print('NORMAL_AXIS_VECTOR=%s' % scalar_text(
        record['normalAxisVector']))
    print('PRIMARY_AXIS_DIRECTION=%s' % scalar_text(
        record['primaryAxisDirection']))
    print('PRIMARY_AXIS_DEFINITION=%s' % scalar_text(
        record['primaryAxisDefinition']))
    print('PRIMARY_AXIS_REGION_RUNTIME_TYPE=%s' % (
        type_qualified_name(
            record['primaryAxisRegion'])
        if record['primaryAxisRegion'] is not None
        else 'None'))
    print('PRIMARY_AXIS_DATUM_RUNTIME_TYPE=%s' % (
        type_qualified_name(
            record['primaryAxisDatum'])
        if record['primaryAxisDatum'] is not None
        else 'None'))
    print('FLIP_PRIMARY_DIRECTION=%s' % scalar_text(
        record['flipPrimaryDirection']))
    print('PRIMARY_AXIS_VECTOR=%s' % scalar_text(
        record['primaryAxisVector']))
    print('ORIENTATION_VECTOR_RELATION_TO_'
          'ELEMENT_NORMAL_AUDITED=NO')
    print('MATERIAL_ORIENTATION_RECORD_END')


def audit_material_orientation_inventory():
    print('MATERIAL_ORIENTATION_INVENTORY_BEGIN')

    total_orientation_count = 0
    target_orientation_count = 0
    all_runtime_records_valid = True
    orientation_type_counts = {}

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]

        for part_name in sorted_keys(model.parts):
            part = model.parts[part_name]
            count = len(part.materialOrientations)
            composite_layup_count = len(
                part.compositeLayups)
            ori_feature_present = (
                'ORI-1' in part.features.keys())

            print('PART_ORIENTATION_INVENTORY='
                  '%s|%s|%s|'
                  'MATERIAL_ORIENTATION_COUNT=%d|'
                  'COMPOSITE_LAYUP_COUNT=%d|'
                  'ORI_1_FEATURE_PRESENT=%s' %
                  (
                      model_label,
                      model_name,
                      part_name,
                      count,
                      composite_layup_count,
                      yes_no(
                          ori_feature_present),
                  ))

            total_orientation_count += count

            is_target_part = False
            for (
                    part_label,
                    target_model_name,
                    target_part_name) in (
                        TARGET_PARTS):
                if (
                        model_name ==
                        target_model_name and
                        part_name ==
                        target_part_name):
                    is_target_part = True
                    break

            if is_target_part:
                target_orientation_count += count

            orientation_index = 0
            while orientation_index < count:
                orientation_object = (
                    part.materialOrientations[
                        orientation_index])

                record = orientation_object_record(
                    model_name,
                    part_name,
                    part,
                    orientation_index,
                    orientation_object)

                print_orientation_record(
                    model_label,
                    model_name,
                    part_name,
                    orientation_index,
                    record)

                orientation_type_text = str(
                    record['orientationType'])
                orientation_type_counts[
                    orientation_type_text] = (
                        orientation_type_counts.get(
                            orientation_type_text,
                            0) + 1)

                if (
                        record['runtime_type'] !=
                        '__builtin__.MaterialOrientation'):
                    all_runtime_records_valid = False

                if not record[
                        'region_tuple_contract_valid']:
                    all_runtime_records_valid = False

                if not record['region_resolved']:
                    all_runtime_records_valid = False

                orientation_index += 1

    rendered_type_counts = []
    for orientation_type_text in sorted(
            orientation_type_counts.keys()):
        rendered_type_counts.append(
            '%s=%d' % (
                orientation_type_text,
                orientation_type_counts[
                    orientation_type_text]))

    print('GLOBAL_MATERIAL_ORIENTATION_COUNT=%d' % (
        total_orientation_count))
    print('TARGET_PART_MATERIAL_ORIENTATION_COUNT=%d' % (
        target_orientation_count))
    print('MATERIAL_ORIENTATION_TYPE_COUNTS=%s' % (
        sequence_text(
            rendered_type_counts)))
    print('MATERIAL_ORIENTATION_DIRECT_MEMBER_'
          'RUNTIME_CONTRACT=%s' % yes_no(
              all_runtime_records_valid))
    print('MATERIAL_ORIENTATION_VECTOR_RELATION_'
          'TO_ELEMENT_NORMAL_AUDITED=NO')
    print('MATERIAL_ORIENTATION_INVENTORY_END')

    return {
        'total_orientation_count':
            total_orientation_count,
        'target_orientation_count':
            target_orientation_count,
        'runtime_contract':
            all_runtime_records_valid,
        'orientation_type_counts':
            orientation_type_counts,
    }


def evaluate_contracts(
        geometry_result,
        orientation_result):

    set_context(
        'EVALUATE_OFFSET_GEOMETRY_AND_'
        'ORIENTATION_PREFLIGHT_CONTRACTS',
        'AuditContract',
        'NONE',
        'NONE',
        'NONE',
        -1,
        -1,
        'NONE')

    geometry_contract = (
        geometry_result[
            'all_measurements_complete'])
    orientation_runtime_contract = (
        orientation_result[
            'runtime_contract'])

    required_contracts_pass = (
        geometry_contract and
        orientation_runtime_contract)

    if orientation_result[
            'total_orientation_count'] > 0:
        next_step = (
            'GENERATE_MODULE_4_ORIENTATION_'
            'VECTOR_RELATION_PROBE')
    else:
        next_step = (
            'REVIEW_ABSENCE_OF_MATERIAL_'
            'ORIENTATION_ASSIGNMENTS')

    print('MODULE_4_OFFSET_GEOMETRY_AND_'
          'ORIENTATION_CONTRACT_SUMMARY_BEGIN')
    print('OFFSET_GEOMETRY_MEASUREMENT_CONTRACT=%s' % yes_no(
        geometry_contract))
    print('MATERIAL_ORIENTATION_DIRECT_MEMBER_'
          'RUNTIME_CONTRACT=%s' % yes_no(
              orientation_runtime_contract))
    print('GLOBAL_MATERIAL_ORIENTATION_COUNT=%d' % (
        orientation_result[
            'total_orientation_count']))
    print('TARGET_PART_MATERIAL_ORIENTATION_COUNT=%d' % (
        orientation_result[
            'target_orientation_count']))
    print('COPY2_4MM_GEOMETRY_TO_SECTION_OFFSET_'
          'CAUSAL_RELATION=NOT_AUTOMATICALLY_CONFIRMED')
    print('MATERIAL_ORIENTATION_VECTOR_RELATION_'
          'TO_ELEMENT_NORMAL_AUDITED=NO')
    print('EXPLICIT_ELEMENT_NORMAL_ASSIGNMENT_'
          'REPOSITORY_AUDITED=NO')
    print('NODAL_NORMAL_DEFINITION_REPOSITORY_AUDITED=NO')
    print('REQUIRED_PREFLIGHT_CONTRACTS_PASS=%s' % yes_no(
        required_contracts_pass))
    print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
    print('NEXT_STEP=%s' % next_step)
    print('MODULE_4_OFFSET_GEOMETRY_AND_'
          'ORIENTATION_CONTRACT_SUMMARY_END')

    return required_contracts_pass


def print_header():
    print('MODULE_4_OFFSET_GEOMETRY_AND_'
          'ORIENTATION_PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_SCOPE='
          'OFFSET_GEOMETRY_RELATION_AND_'
          'MATERIAL_ORIENTATION_RUNTIME_INVENTORY')
    print('PREVIOUS_PREFLIGHT_STATE='
          'MODULE_4_SHELL_SECTION_MEMBER_'
          'PREFLIGHT_PASS')
    print('READ_ONLY_AUDIT=YES')
    print('FACE_PAIRING_METHOD='
          'ORDERED_COORDINATE_RANK_PLUS_'
          'FACE_TOPOLOGY')
    print('OFFSET_GEOMETRY_TOLERANCE_PROFILES='
          'STRICT_BASE_RELAXED_FIXED')
    print('FORMAL_GATE_TOLERANCE_PROFILE=BASE')
    print('MATERIAL_ORIENTATION_ACCESS_METHOD='
          'EXPLICIT_DIRECT_MEMBERS_ONLY')
    print('REVISION_1_MATERIAL_ORIENTATION_REGION_'
          'TUPLE_CONTRACT=OBSERVED')
    print('MATERIAL_ORIENTATION_REGION_EXPECTED_SIGNATURE='
          '__builtin__.tuple[5](str,str,int,int,int)')
    print('MATERIAL_ORIENTATION_REGION_RESOLUTION='
          'PART_ALLSETS_OR_PART_ALLINTERNALSETS')
    print('GEOMETRY_RELATION_CLASSIFICATION='
          'NORMAL_COMPONENT_VS_PURE_NORMAL_TRANSLATION')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('FEATURE_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_ASSIGNMENT_MODIFICATION_ATTEMPTED=NO')
    print('MATERIAL_ORIENTATION_MODIFICATION_'
          'ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('MODULE_4_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_4_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')


def print_success_footer(
        required_contracts_pass,
        read_only_pass):

    print('MODULE_4_OFFSET_GEOMETRY_AND_'
          'ORIENTATION_PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('REQUIRED_PREFLIGHT_CONTRACTS_PASS=%s' % yes_no(
        required_contracts_pass))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_4_OFFSET_GEOMETRY_AND_'
          'ORIENTATION_PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_4_OFFSET_GEOMETRY_AND_'
          'ORIENTATION_PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
    print('FAILED_PART_NAME=%s' % (
        CURRENT_PART_NAME))
    print('FAILED_REGION_NAME=%s' % (
        CURRENT_REGION_NAME))
    print('FAILED_FACE_INDEX=%d' % (
        CURRENT_FACE_INDEX))
    print('FAILED_ORIENTATION_INDEX=%d' % (
        CURRENT_ORIENTATION_INDEX))
    print('FAILED_COMPARISON_LABEL=%s' % (
        CURRENT_COMPARISON_LABEL))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = capture_snapshot()

    try:
        validate_targets()

        geometry_result = (
            audit_offset_geometry_relations())
        orientation_result = (
            audit_material_orientation_inventory())

        required_contracts_pass = evaluate_contracts(
            geometry_result,
            orientation_result)

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_4_OFFSET_GEOMETRY_AND_'
                  'ORIENTATION_PREFLIGHT_FINAL_STATUS='
                  'SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not required_contracts_pass:
            raise AuditContractError(
                'REQUIRED_OFFSET_GEOMETRY_AND_'
                'ORIENTATION_PREFLIGHT_'
                'CONTRACT_FAILED')

        print_success_footer(
            required_contracts_pass,
            read_only_pass)

    except Exception:
        print_failure_context()

        after_failure_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_failure_snapshot)

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS' if read_only_pass else 'FAIL'))
        print('MODULE_4_OFFSET_GEOMETRY_AND_'
              'ORIENTATION_PREFLIGHT_FINAL_STATUS=FAILED')
        print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print('SCRIPT_END='
                  'NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')


main()

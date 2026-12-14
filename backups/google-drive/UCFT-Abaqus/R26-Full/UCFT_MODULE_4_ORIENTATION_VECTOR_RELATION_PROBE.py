# -*- coding: ascii -*-
from abaqus import mdb
import math
import os
import traceback


SCRIPT_NAME = 'UCFT_MODULE_4_ORIENTATION_VECTOR_RELATION_PROBE.py'
SCRIPT_REVISION = 1

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

MODEL_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT'),
)

ORIENTATION_TARGETS = (
    (
        'T120_NATIVE_REF',
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'c-s-shell',
        0,
        'MESHED_NATIVE',
    ),
    (
        'T120_NATIVE_COPY',
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'c-s-shell-Copy',
        0,
        'UNMESHED_GEOMETRY',
    ),
    (
        'T120_NATIVE_COPY2',
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'c-s-shell-Copy2',
        0,
        'UNMESHED_GEOMETRY',
    ),
    (
        'T360_NATIVE_REF',
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        'c-s-shell',
        0,
        'MESHED_NATIVE',
    ),
    (
        'T360_NATIVE_COPY',
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        'c-s-shell-Copy',
        0,
        'UNMESHED_GEOMETRY',
    ),
    (
        'T120_ANALYSIS',
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        'C-S-SHELL',
        0,
        'ORPHAN_MESH',
    ),
    (
        'T360_ANALYSIS',
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        'C-S-SHELL',
        0,
        'ORPHAN_MESH',
    ),
)

HISTORICAL_OPPOSITE_DIRECTION_ELEMENT_COUNT = 1159
DOT_TOLERANCE = 1.0e-8
ORTHONORMAL_TOLERANCE = 1.0e-8

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_TARGET_LABEL = 'NONE'
CURRENT_ORIENTATION_INDEX = -1
CURRENT_ELEMENT_INDEX = -1
CURRENT_ELEMENT_LABEL = -1
CURRENT_FACE_INDEX = -1
CURRENT_DATUM_KEY = -1


class AuditContractError(Exception):
    pass


def set_context(stage, object_type, model_name, part_name,
                target_label, orientation_index,
                element_index, element_label,
                face_index, datum_key):
    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_PART_NAME
    global CURRENT_TARGET_LABEL
    global CURRENT_ORIENTATION_INDEX
    global CURRENT_ELEMENT_INDEX
    global CURRENT_ELEMENT_LABEL
    global CURRENT_FACE_INDEX
    global CURRENT_DATUM_KEY

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_PART_NAME = part_name
    CURRENT_TARGET_LABEL = target_label
    CURRENT_ORIENTATION_INDEX = orientation_index
    CURRENT_ELEMENT_INDEX = element_index
    CURRENT_ELEMENT_LABEL = element_label
    CURRENT_FACE_INDEX = face_index
    CURRENT_DATUM_KEY = datum_key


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


def sequence_text(values):
    if not values:
        return 'NONE'
    return ';'.join([scalar_text(value) for value in values])


def format_float(value):
    if value is None:
        return 'NOT_AVAILABLE'
    return '%.12g' % float(value)


def format_vector(value):
    if value is None:
        return 'NOT_AVAILABLE'
    return '(%.12g,%.12g,%.12g)' % (
        value[0], value[1], value[2])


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


def vector_subtract(left, right):
    return (
        left[0] - right[0],
        left[1] - right[1],
        left[2] - right[2],
    )


def vector_cross(left, right):
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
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


def vector_close(left, right, tolerance):
    return (
        abs(left[0] - right[0]) <= tolerance and
        abs(left[1] - right[1]) <= tolerance and
        abs(left[2] - right[2]) <= tolerance)


def dot_class(dot_value, tolerance):
    if dot_value > tolerance:
        return 'POSITIVE'
    if dot_value < -tolerance:
        return 'NEGATIVE'
    return 'ZERO'


def signed_principal_class(normal_value, tolerance):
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

    sign_text = '+'
    if normal_value[axis_index] < 0.0:
        sign_text = '-'

    return '%s%s' % (
        sign_text,
        ('X', 'Y', 'Z')[axis_index])


def region_tuple_contract(region):
    signature = structure_signature(region, 0)
    contract_valid = False
    set_name = None
    owner_name = None
    flags = None

    if isinstance(region, tuple) and len(region) == 5:
        item_types = tuple([
            type_name(item) for item in region
        ])

        if item_types == (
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
        'signature': signature,
        'contract_valid': contract_valid,
        'set_name': set_name,
        'owner_name': owner_name,
        'flags': flags,
    }


def resolve_region_set(part, region):
    tuple_record = region_tuple_contract(region)
    repository = 'NOT_RESOLVED'
    set_object = None

    if tuple_record['contract_valid']:
        set_name = tuple_record['set_name']

        if set_name in part.allSets.keys():
            repository = 'PART_ALLSETS'
            set_object = part.allSets[set_name]
        elif set_name in part.allInternalSets.keys():
            repository = 'PART_ALLINTERNALSETS'
            set_object = part.allInternalSets[set_name]

    return {
        'tuple_record': tuple_record,
        'repository': repository,
        'set_object': set_object,
        'resolved': set_object is not None,
    }


def region_entity_counts(set_object):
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
                    str(orientation_object.region),
                    str(orientation_object.localCsys),
                    str(orientation_object.axis),
                    str(orientation_object.angle),
                    str(orientation_object.orientationType),
                    str(orientation_object.additionalRotationType),
                    str(orientation_object.normalAxisVector),
                    str(orientation_object.primaryAxisVector),
                ))

                orientation_index += 1

            datum_records = []

            for datum_key in sorted(
                    [int(key) for key in part.datums.keys()]):
                datum_object = part.datums[datum_key]
                datum_records.append((
                    datum_key,
                    type_qualified_name(datum_object),
                ))

            model_record['parts'][part_name] = (
                len(part.cells),
                len(part.faces),
                len(part.edges),
                len(part.vertices),
                len(part.nodes),
                len(part.elements),
                len(part.materialOrientations),
                tuple(orientation_records),
                tuple(datum_records),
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
            'MODEL_PART_ORIENTATION_DATUM_STATE_UNCHANGED',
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
        -1,
        -1,
        -1)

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

    for (
            target_label,
            model_label,
            model_name,
            part_name,
            orientation_index,
            target_role) in ORIENTATION_TARGETS:

        part_present = False
        orientation_present = False

        if model_name in mdb.models.keys():
            model = mdb.models[model_name]
            part_present = part_name in model.parts.keys()

            if part_present:
                part = model.parts[part_name]
                orientation_present = (
                    orientation_index >= 0 and
                    orientation_index <
                    len(part.materialOrientations))

        print('ORIENTATION_TARGET='
              '%s|%s|%s|%s|INDEX=%d|ROLE=%s|'
              'PART_PRESENT=%s|ORIENTATION_PRESENT=%s' %
              (
                  target_label,
                  model_label,
                  model_name,
                  part_name,
                  orientation_index,
                  target_role,
                  yes_no(part_present),
                  yes_no(orientation_present),
              ))

        if not part_present or not orientation_present:
            all_pass = False

    print('EXACT_TARGET_VALIDATION=%s' % (
        'PASS' if all_pass else 'FAIL'))
    print('EXACT_TARGET_VALIDATION_END')

    if not all_pass:
        raise AuditContractError(
            'EXACT_TARGET_VALIDATION_FAILED')


def datum_axis_direction(axis_object):
    direction = vector3_or_none(
        axis_object.direction)

    if direction is None:
        return None

    return normalize_vector_or_none(direction)


def read_datum_csys_basis(part, datum_key):
    set_context(
        'READ_DATUM_CSYS_BASIS',
        'DatumCsys',
        CURRENT_MODEL_NAME,
        CURRENT_PART_NAME,
        CURRENT_TARGET_LABEL,
        CURRENT_ORIENTATION_INDEX,
        -1,
        -1,
        -1,
        datum_key)

    if datum_key not in part.datums.keys():
        return None

    datum_object = part.datums[datum_key]

    if type_name(datum_object) != 'DatumCsys':
        return None

    axis1 = datum_axis_direction(
        datum_object.axis1)
    axis2 = datum_axis_direction(
        datum_object.axis2)
    axis3 = datum_axis_direction(
        datum_object.axis3)

    if axis1 is None or axis2 is None or axis3 is None:
        return None

    pair_dot_12 = vector_dot(axis1, axis2)
    pair_dot_13 = vector_dot(axis1, axis3)
    pair_dot_23 = vector_dot(axis2, axis3)

    cross_12 = normalize_vector_or_none(
        vector_cross(axis1, axis2))

    right_handed = False
    if cross_12 is not None:
        right_handed = vector_close(
            cross_12,
            axis3,
            ORTHONORMAL_TOLERANCE)

    orthonormal = (
        abs(pair_dot_12) <= ORTHONORMAL_TOLERANCE and
        abs(pair_dot_13) <= ORTHONORMAL_TOLERANCE and
        abs(pair_dot_23) <= ORTHONORMAL_TOLERANCE and
        abs(vector_norm(axis1) - 1.0) <=
        ORTHONORMAL_TOLERANCE and
        abs(vector_norm(axis2) - 1.0) <=
        ORTHONORMAL_TOLERANCE and
        abs(vector_norm(axis3) - 1.0) <=
        ORTHONORMAL_TOLERANCE)

    return {
        'datum_key': datum_key,
        'runtime_type':
            type_qualified_name(datum_object),
        'axis1_runtime_type':
            type_qualified_name(datum_object.axis1),
        'axis2_runtime_type':
            type_qualified_name(datum_object.axis2),
        'axis3_runtime_type':
            type_qualified_name(datum_object.axis3),
        'axis1': axis1,
        'axis2': axis2,
        'axis3': axis3,
        'orthonormal': orthonormal,
        'right_handed': right_handed,
        'dot12': pair_dot_12,
        'dot13': pair_dot_13,
        'dot23': pair_dot_23,
    }


def selected_orientation_axis(
        part,
        orientation_object):

    orientation_type = str(
        orientation_object.orientationType)
    axis_text = str(orientation_object.axis)

    global_axes = {
        'AXIS_1': (1.0, 0.0, 0.0),
        'AXIS_2': (0.0, 1.0, 0.0),
        'AXIS_3': (0.0, 0.0, 1.0),
    }

    if axis_text not in global_axes:
        return None

    if orientation_type == 'GLOBAL':
        return {
            'source': 'GLOBAL_COORDINATE_SYSTEM',
            'local_csys_key': None,
            'datum_record': None,
            'selected_axis': global_axes[axis_text],
        }

    if orientation_type == 'SYSTEM':
        local_csys_value = orientation_object.localCsys

        if type_name(local_csys_value) != 'int':
            return None

        datum_key = int(local_csys_value)
        datum_record = read_datum_csys_basis(
            part,
            datum_key)

        if datum_record is None:
            return None

        selected_axis = None

        if axis_text == 'AXIS_1':
            selected_axis = datum_record['axis1']
        elif axis_text == 'AXIS_2':
            selected_axis = datum_record['axis2']
        elif axis_text == 'AXIS_3':
            selected_axis = datum_record['axis3']

        return {
            'source': 'PART_DATUM_CSYS',
            'local_csys_key': datum_key,
            'datum_record': datum_record,
            'selected_axis': selected_axis,
        }

    return None


def compute_element_normal(part, element):
    connectivity = element.connectivity
    nodes = element.getNodes()

    if not isinstance(connectivity, tuple):
        return None

    if not isinstance(nodes, tuple):
        return None

    if len(connectivity) != len(nodes):
        return None

    coordinates = []

    position = 0
    while position < len(connectivity):
        node_index = connectivity[position]

        if type_name(node_index) != 'int':
            return None

        if node_index < 0 or node_index >= len(part.nodes):
            return None

        indexed_node = part.nodes[node_index]
        returned_node = nodes[position]

        if int(indexed_node.label) != int(returned_node.label):
            return None

        coordinate = vector3_or_none(
            returned_node.coordinates)

        if coordinate is None:
            return None

        coordinates.append(coordinate)
        position += 1

    if len(coordinates) < 3:
        return None

    edge_12 = vector_subtract(
        coordinates[1],
        coordinates[0])
    edge_13 = vector_subtract(
        coordinates[2],
        coordinates[0])

    return normalize_vector_or_none(
        vector_cross(edge_12, edge_13))


def face_normal(face):
    centroid = coordinate_vector3_or_none(
        face.getCentroid())

    if centroid is None:
        return None

    normal_value = vector3_or_none(
        face.getNormal(point=centroid))

    if normal_value is None:
        return None

    return normalize_vector_or_none(
        normal_value)


def classify_element_axis_relation(
        part,
        set_object,
        selected_axis):

    positive_count = 0
    negative_count = 0
    zero_count = 0
    invalid_count = 0
    signed_normal_counts = {}
    dot_values = []

    element_index_in_region = 0

    for element in set_object.elements:
        set_context(
            'COMPARE_ORIENTATION_AXIS_TO_ELEMENT_NORMAL',
            'MeshElement',
            CURRENT_MODEL_NAME,
            CURRENT_PART_NAME,
            CURRENT_TARGET_LABEL,
            CURRENT_ORIENTATION_INDEX,
            element_index_in_region,
            int(element.label),
            -1,
            CURRENT_DATUM_KEY)

        normal_value = compute_element_normal(
            part,
            element)

        if normal_value is None:
            invalid_count += 1
            element_index_in_region += 1
            continue

        signed_class = signed_principal_class(
            normal_value,
            DOT_TOLERANCE)
        signed_normal_counts[signed_class] = (
            signed_normal_counts.get(
                signed_class, 0) + 1)

        dot_value = vector_dot(
            selected_axis,
            normal_value)
        dot_values.append(dot_value)

        classification = dot_class(
            dot_value,
            DOT_TOLERANCE)

        if classification == 'POSITIVE':
            positive_count += 1
        elif classification == 'NEGATIVE':
            negative_count += 1
        else:
            zero_count += 1

        element_index_in_region += 1

    rendered_normal_counts = []

    for class_name in sorted(
            signed_normal_counts.keys()):
        rendered_normal_counts.append(
            '%s=%d' % (
                class_name,
                signed_normal_counts[class_name]))

    return {
        'entity_count': len(set_object.elements),
        'positive_count': positive_count,
        'negative_count': negative_count,
        'zero_count': zero_count,
        'invalid_count': invalid_count,
        'signed_normal_counts':
            tuple(rendered_normal_counts),
        'dot_min':
            min(dot_values) if dot_values else None,
        'dot_max':
            max(dot_values) if dot_values else None,
        'dot_mean':
            (
                sum(dot_values) /
                float(len(dot_values))
                if dot_values else None),
    }


def classify_face_axis_relation(
        set_object,
        selected_axis):

    positive_count = 0
    negative_count = 0
    zero_count = 0
    invalid_count = 0
    signed_normal_counts = {}
    dot_values = []

    face_index_in_region = 0

    for face in set_object.faces:
        set_context(
            'COMPARE_ORIENTATION_AXIS_TO_FACE_NORMAL',
            'Face',
            CURRENT_MODEL_NAME,
            CURRENT_PART_NAME,
            CURRENT_TARGET_LABEL,
            CURRENT_ORIENTATION_INDEX,
            -1,
            -1,
            int(face.index),
            CURRENT_DATUM_KEY)

        normal_value = face_normal(face)

        if normal_value is None:
            invalid_count += 1
            face_index_in_region += 1
            continue

        signed_class = signed_principal_class(
            normal_value,
            DOT_TOLERANCE)
        signed_normal_counts[signed_class] = (
            signed_normal_counts.get(
                signed_class, 0) + 1)

        dot_value = vector_dot(
            selected_axis,
            normal_value)
        dot_values.append(dot_value)

        classification = dot_class(
            dot_value,
            DOT_TOLERANCE)

        if classification == 'POSITIVE':
            positive_count += 1
        elif classification == 'NEGATIVE':
            negative_count += 1
        else:
            zero_count += 1

        face_index_in_region += 1

    rendered_normal_counts = []

    for class_name in sorted(
            signed_normal_counts.keys()):
        rendered_normal_counts.append(
            '%s=%d' % (
                class_name,
                signed_normal_counts[class_name]))

    return {
        'entity_count': len(set_object.faces),
        'positive_count': positive_count,
        'negative_count': negative_count,
        'zero_count': zero_count,
        'invalid_count': invalid_count,
        'signed_normal_counts':
            tuple(rendered_normal_counts),
        'dot_min':
            min(dot_values) if dot_values else None,
        'dot_max':
            max(dot_values) if dot_values else None,
        'dot_mean':
            (
                sum(dot_values) /
                float(len(dot_values))
                if dot_values else None),
    }


def element_label_set(elements):
    labels = []

    for element in elements:
        labels.append(int(element.label))

    return set(labels)


def audit_orientation_section_overlap(
        part,
        orientation_set):

    orientation_labels = element_label_set(
        orientation_set.elements)
    overlap_records = []
    union_overlap_labels = set()

    assignment_index = 0

    while assignment_index < len(
            part.sectionAssignments):
        assignment = part.sectionAssignments[
            assignment_index]
        region_record = resolve_region_set(
            part,
            assignment.region)

        if not region_record['resolved']:
            raise AuditContractError(
                'SECTION_ASSIGNMENT_REGION_RESOLUTION_FAILED')

        section_set = region_record['set_object']
        section_labels = element_label_set(
            section_set.elements)
        overlap_labels = (
            orientation_labels &
            section_labels)

        union_overlap_labels.update(
            overlap_labels)

        overlap_records.append({
            'assignment_index': assignment_index,
            'section_name':
                str(assignment.sectionName),
            'region_set_name':
                region_record[
                    'tuple_record']['set_name'],
            'region_repository':
                region_record['repository'],
            'section_element_count':
                len(section_labels),
            'overlap_element_count':
                len(overlap_labels),
        })

        assignment_index += 1

    conservation = (
        len(union_overlap_labels) ==
        len(orientation_labels))

    return {
        'orientation_element_count':
            len(orientation_labels),
        'records': tuple(overlap_records),
        'union_overlap_element_count':
            len(union_overlap_labels),
        'conservation': conservation,
    }


def audit_single_orientation_target(
        target_label,
        model_label,
        model_name,
        part_name,
        orientation_index,
        target_role):

    set_context(
        'READ_ORIENTATION_TARGET',
        'MaterialOrientation',
        model_name,
        part_name,
        target_label,
        orientation_index,
        -1,
        -1,
        -1,
        -1)

    model = mdb.models[model_name]
    part = model.parts[part_name]
    orientation_object = (
        part.materialOrientations[
            orientation_index])

    region_record = resolve_region_set(
        part,
        orientation_object.region)

    if not region_record['resolved']:
        raise AuditContractError(
            'ORIENTATION_REGION_RESOLUTION_FAILED')

    set_object = region_record['set_object']
    counts = region_entity_counts(set_object)

    axis_record = selected_orientation_axis(
        part,
        orientation_object)

    if axis_record is None:
        raise AuditContractError(
            'SELECTED_ORIENTATION_AXIS_RESOLUTION_FAILED')

    selected_axis = axis_record['selected_axis']

    if selected_axis is None:
        raise AuditContractError(
            'SELECTED_ORIENTATION_AXIS_INVALID')

    datum_record = axis_record['datum_record']
    datum_key = axis_record['local_csys_key']

    if datum_key is not None:
        set_context(
            'READ_ORIENTATION_TARGET',
            'MaterialOrientation',
            model_name,
            part_name,
            target_label,
            orientation_index,
            -1,
            -1,
            -1,
            datum_key)

    relation_entity = 'NONE'
    relation_record = None

    if counts['elements'] > 0:
        relation_entity = 'ELEMENT_NORMAL'
        relation_record = classify_element_axis_relation(
            part,
            set_object,
            selected_axis)
    elif counts['faces'] > 0:
        relation_entity = 'GEOMETRY_FACE_NORMAL'
        relation_record = classify_face_axis_relation(
            set_object,
            selected_axis)
    else:
        raise AuditContractError(
            'ORIENTATION_REGION_HAS_NO_AUDITABLE_ENTITIES')

    section_overlap = None

    if counts['elements'] > 0:
        section_overlap = audit_orientation_section_overlap(
            part,
            set_object)

    print('ORIENTATION_VECTOR_RELATION_RECORD_BEGIN')
    print('TARGET_LABEL=%s' % target_label)
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('TARGET_ROLE=%s' % target_role)
    print('ORIENTATION_INDEX=%d' % orientation_index)
    print('ORIENTATION_TYPE=%s' % scalar_text(
        orientation_object.orientationType))
    print('LOCAL_CSYS_VALUE=%s' % scalar_text(
        orientation_object.localCsys))
    print('AXIS_MEMBER=%s' % scalar_text(
        orientation_object.axis))
    print('AXIS_MEMBER_INTERPRETATION='
          'SHELL_APPROXIMATE_NORMAL_DIRECTION')
    print('ANGLE_DEGREES=%s' % scalar_text(
        orientation_object.angle))
    print('ADDITIONAL_ROTATION_TYPE=%s' % scalar_text(
        orientation_object.additionalRotationType))
    print('ADDITIONAL_ROTATION_EFFECT_ON_SELECTED_'
          'NORMAL_AXIS=NO')
    print('REGION_STRUCTURE_SIGNATURE=%s' % (
        region_record['tuple_record']['signature']))
    print('REGION_RS001_VALUE_CONTRACT=%s' % yes_no(
        region_record[
            'tuple_record']['contract_valid']))
    print('REGION_SET_NAME=%s' % (
        region_record[
            'tuple_record']['set_name']))
    print('REGION_OWNER_NAME=%s' % (
        region_record[
            'tuple_record']['owner_name']))
    print('REGION_SET_REPOSITORY=%s' % (
        region_record['repository']))
    print('REGION_ENTITY_COUNTS=%s' % (
        format_entity_counts(counts)))
    print('SELECTED_AXIS_SOURCE=%s' % (
        axis_record['source']))
    print('SELECTED_AXIS_VECTOR=%s' % (
        format_vector(selected_axis)))
    print('SELECTED_AXIS_SIGNED_PRINCIPAL_CLASS=%s' % (
        signed_principal_class(
            selected_axis,
            DOT_TOLERANCE)))

    if datum_record is None:
        print('DATUM_CSYS_AUDITED=NO_NOT_APPLICABLE_GLOBAL')
    else:
        print('DATUM_CSYS_AUDITED=YES')
        print('DATUM_CSYS_KEY=%d' % (
            datum_record['datum_key']))
        print('DATUM_CSYS_RUNTIME_TYPE=%s' % (
            datum_record['runtime_type']))
        print('DATUM_AXIS1_RUNTIME_TYPE=%s' % (
            datum_record['axis1_runtime_type']))
        print('DATUM_AXIS2_RUNTIME_TYPE=%s' % (
            datum_record['axis2_runtime_type']))
        print('DATUM_AXIS3_RUNTIME_TYPE=%s' % (
            datum_record['axis3_runtime_type']))
        print('DATUM_AXIS1_VECTOR=%s' % (
            format_vector(datum_record['axis1'])))
        print('DATUM_AXIS2_VECTOR=%s' % (
            format_vector(datum_record['axis2'])))
        print('DATUM_AXIS3_VECTOR=%s' % (
            format_vector(datum_record['axis3'])))
        print('DATUM_AXIS1_DOT_AXIS2=%s' % (
            format_float(datum_record['dot12'])))
        print('DATUM_AXIS1_DOT_AXIS3=%s' % (
            format_float(datum_record['dot13'])))
        print('DATUM_AXIS2_DOT_AXIS3=%s' % (
            format_float(datum_record['dot23'])))
        print('DATUM_CSYS_ORTHONORMAL=%s' % yes_no(
            datum_record['orthonormal']))
        print('DATUM_CSYS_RIGHT_HANDED=%s' % yes_no(
            datum_record['right_handed']))

    print('RELATION_ENTITY=%s' % relation_entity)
    print('RELATION_ENTITY_COUNT=%d' % (
        relation_record['entity_count']))
    print('SELECTED_AXIS_DOT_NORMAL_POSITIVE_COUNT=%d' % (
        relation_record['positive_count']))
    print('SELECTED_AXIS_DOT_NORMAL_NEGATIVE_COUNT=%d' % (
        relation_record['negative_count']))
    print('SELECTED_AXIS_DOT_NORMAL_ZERO_COUNT=%d' % (
        relation_record['zero_count']))
    print('INVALID_NORMAL_COUNT=%d' % (
        relation_record['invalid_count']))
    print('SELECTED_AXIS_DOT_NORMAL_MIN=%s' % (
        format_float(relation_record['dot_min'])))
    print('SELECTED_AXIS_DOT_NORMAL_MAX=%s' % (
        format_float(relation_record['dot_max'])))
    print('SELECTED_AXIS_DOT_NORMAL_MEAN=%s' % (
        format_float(relation_record['dot_mean'])))
    print('SIGNED_NORMAL_CLASS_COUNTS=%s' % (
        sequence_text(
            relation_record[
                'signed_normal_counts'])))

    if relation_entity == 'ELEMENT_NORMAL':
        print('PREDICTED_OPPOSITE_DIRECTION_'
              'ELEMENT_COUNT=%d' % (
                  relation_record['negative_count']))
        print('HISTORICAL_REFERENCE_OPPOSITE_'
              'DIRECTION_ELEMENT_COUNT=%d' % (
                  HISTORICAL_OPPOSITE_DIRECTION_ELEMENT_COUNT))
        print('CURRENT_TARGET_COUNT_MATCHES_'
              'HISTORICAL_REFERENCE=%s' % yes_no(
                  relation_record['negative_count'] ==
                  HISTORICAL_OPPOSITE_DIRECTION_ELEMENT_COUNT))
    else:
        print('PREDICTED_OPPOSITE_DIRECTION_'
              'ELEMENT_COUNT=NOT_APPLICABLE_UNMESHED_PART')
        print('HISTORICAL_REFERENCE_COMPARISON='
              'NOT_APPLICABLE_UNMESHED_PART')

    if section_overlap is None:
        print('ORIENTATION_SECTION_OVERLAP_AUDITED='
              'NO_NOT_APPLICABLE_UNMESHED_PART')
    else:
        print('ORIENTATION_SECTION_OVERLAP_AUDITED=YES')
        print('ORIENTATION_REGION_ELEMENT_COUNT=%d' % (
            section_overlap[
                'orientation_element_count']))

        for overlap_record in section_overlap['records']:
            print('ORIENTATION_SECTION_OVERLAP='
                  'ASSIGNMENT_INDEX=%d|'
                  'SECTION_NAME=%s|'
                  'REGION_SET_NAME=%s|'
                  'REGION_REPOSITORY=%s|'
                  'SECTION_ELEMENT_COUNT=%d|'
                  'OVERLAP_ELEMENT_COUNT=%d' %
                  (
                      overlap_record[
                          'assignment_index'],
                      overlap_record[
                          'section_name'],
                      overlap_record[
                          'region_set_name'],
                      overlap_record[
                          'region_repository'],
                      overlap_record[
                          'section_element_count'],
                      overlap_record[
                          'overlap_element_count'],
                  ))

        print('ORIENTATION_SECTION_OVERLAP_UNION_COUNT=%d' % (
            section_overlap[
                'union_overlap_element_count']))
        print('ORIENTATION_SECTION_OVERLAP_CONSERVATION=%s' % yes_no(
            section_overlap[
                'conservation']))

    print('ORIENTATION_VECTOR_RELATION_RECORD_END')

    target_contract = (
        relation_record['invalid_count'] == 0 and
        relation_record['entity_count'] ==
        (
            relation_record['positive_count'] +
            relation_record['negative_count'] +
            relation_record['zero_count']))

    if datum_record is not None:
        target_contract = (
            target_contract and
            datum_record['orthonormal'] and
            datum_record['right_handed'])

    if section_overlap is not None:
        target_contract = (
            target_contract and
            section_overlap['conservation'])

    return {
        'target_label': target_label,
        'model_label': model_label,
        'model_name': model_name,
        'part_name': part_name,
        'target_role': target_role,
        'orientation_type':
            str(orientation_object.orientationType),
        'axis_member':
            str(orientation_object.axis),
        'selected_axis': selected_axis,
        'relation_entity': relation_entity,
        'positive_count':
            relation_record['positive_count'],
        'negative_count':
            relation_record['negative_count'],
        'zero_count':
            relation_record['zero_count'],
        'invalid_count':
            relation_record['invalid_count'],
        'entity_count':
            relation_record['entity_count'],
        'section_overlap': section_overlap,
        'target_contract': target_contract,
    }


def records_count_signature_match(left, right):
    return (
        left['axis_member'] ==
        right['axis_member'] and
        vector_close(
            left['selected_axis'],
            right['selected_axis'],
            ORTHONORMAL_TOLERANCE) and
        left['relation_entity'] ==
        right['relation_entity'] and
        left['positive_count'] ==
        right['positive_count'] and
        left['negative_count'] ==
        right['negative_count'] and
        left['zero_count'] ==
        right['zero_count'] and
        left['invalid_count'] ==
        right['invalid_count'] and
        left['entity_count'] ==
        right['entity_count'])


def audit_orientation_vector_relations():
    print('ORIENTATION_VECTOR_RELATION_AUDIT_BEGIN')

    records = {}
    all_target_contracts = True

    for (
            target_label,
            model_label,
            model_name,
            part_name,
            orientation_index,
            target_role) in ORIENTATION_TARGETS:

        record = audit_single_orientation_target(
            target_label,
            model_label,
            model_name,
            part_name,
            orientation_index,
            target_role)

        records[target_label] = record

        if not record['target_contract']:
            all_target_contracts = False

    native_t120_t360_match = records_count_signature_match(
        records['T120_NATIVE_REF'],
        records['T360_NATIVE_REF'])

    analysis_t120_t360_match = records_count_signature_match(
        records['T120_ANALYSIS'],
        records['T360_ANALYSIS'])

    native_analysis_count_match_t120 = (
        records['T120_NATIVE_REF']['positive_count'] ==
        records['T120_ANALYSIS']['positive_count'] and
        records['T120_NATIVE_REF']['negative_count'] ==
        records['T120_ANALYSIS']['negative_count'] and
        records['T120_NATIVE_REF']['zero_count'] ==
        records['T120_ANALYSIS']['zero_count'] and
        records['T120_NATIVE_REF']['entity_count'] ==
        records['T120_ANALYSIS']['entity_count'])

    native_analysis_count_match_t360 = (
        records['T360_NATIVE_REF']['positive_count'] ==
        records['T360_ANALYSIS']['positive_count'] and
        records['T360_NATIVE_REF']['negative_count'] ==
        records['T360_ANALYSIS']['negative_count'] and
        records['T360_NATIVE_REF']['zero_count'] ==
        records['T360_ANALYSIS']['zero_count'] and
        records['T360_NATIVE_REF']['entity_count'] ==
        records['T360_ANALYSIS']['entity_count'])

    all_meshed_negative_counts = (
        records['T120_NATIVE_REF']['negative_count'],
        records['T360_NATIVE_REF']['negative_count'],
        records['T120_ANALYSIS']['negative_count'],
        records['T360_ANALYSIS']['negative_count'],
    )

    historical_count_reproduced_all_meshed = True

    for count_value in all_meshed_negative_counts:
        if (
                count_value !=
                HISTORICAL_OPPOSITE_DIRECTION_ELEMENT_COUNT):
            historical_count_reproduced_all_meshed = False

    print('ORIENTATION_VECTOR_RELATION_COMPARISON_BEGIN')
    print('T120_T360_NATIVE_ORIENTATION_COUNT_'
          'SIGNATURE_MATCH=%s' % yes_no(
              native_t120_t360_match))
    print('T120_T360_ANALYSIS_ORIENTATION_COUNT_'
          'SIGNATURE_MATCH=%s' % yes_no(
              analysis_t120_t360_match))
    print('T120_NATIVE_ANALYSIS_OPPOSITE_COUNT_MATCH=%s' % yes_no(
        native_analysis_count_match_t120))
    print('T360_NATIVE_ANALYSIS_OPPOSITE_COUNT_MATCH=%s' % yes_no(
        native_analysis_count_match_t360))
    print('ALL_MESHED_TARGET_NEGATIVE_COUNTS=%s' % (
        sequence_text(
            all_meshed_negative_counts)))
    print('HISTORICAL_REFERENCE_COUNT_REPRODUCED_'
          'IN_ALL_MESHED_TARGETS=%s' % yes_no(
              historical_count_reproduced_all_meshed))
    print('HISTORICAL_WARNING_CAUSAL_IDENTITY_CONFIRMED=NO')
    print('HISTORICAL_WARNING_CURRENT_MODEL_'
          'GEOMETRIC_MECHANISM_ASSOCIATION=%s' % (
              'STRONG'
              if historical_count_reproduced_all_meshed
              else 'NOT_ESTABLISHED'))
    print('ORIENTATION_VECTOR_RELATION_COMPARISON_END')

    required_contract = (
        all_target_contracts and
        native_t120_t360_match and
        analysis_t120_t360_match and
        native_analysis_count_match_t120 and
        native_analysis_count_match_t360)

    print('ALL_ORIENTATION_TARGET_RUNTIME_CONTRACTS=%s' % yes_no(
        all_target_contracts))
    print('ORIENTATION_VECTOR_RELATION_REQUIRED_CONTRACT=%s' % yes_no(
        required_contract))
    print('ORIENTATION_VECTOR_RELATION_AUDIT_END')

    return {
        'required_contract': required_contract,
        'records': records,
        'historical_count_reproduced_all_meshed':
            historical_count_reproduced_all_meshed,
    }


def evaluate_contracts(orientation_result):
    set_context(
        'EVALUATE_ORIENTATION_VECTOR_RELATION_CONTRACTS',
        'AuditContract',
        'NONE',
        'NONE',
        'NONE',
        -1,
        -1,
        -1,
        -1,
        -1)

    required_contracts_pass = (
        orientation_result['required_contract'])

    print('MODULE_4_ORIENTATION_VECTOR_RELATION_'
          'CONTRACT_SUMMARY_BEGIN')
    print('ORIENTATION_VECTOR_RELATION_REQUIRED_'
          'CONTRACT=%s' % yes_no(
              required_contracts_pass))
    print('HISTORICAL_REFERENCE_COUNT_REPRODUCED_'
          'IN_ALL_MESHED_TARGETS=%s' % yes_no(
              orientation_result[
                  'historical_count_reproduced_all_meshed']))
    print('HISTORICAL_WARNING_CAUSAL_IDENTITY_CONFIRMED=NO')
    print('EXPLICIT_ELEMENT_NORMAL_ASSIGNMENT_'
          'REPOSITORY_AUDITED=NO')
    print('NODAL_NORMAL_DEFINITION_REPOSITORY_AUDITED=NO')
    print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
    print('NEXT_STEP='
          'GENERATE_MODULE_4_EXPLICIT_ELEMENT_NORMAL_'
          'AND_NODAL_NORMAL_PREFLIGHT_PROBE')
    print('MODULE_4_ORIENTATION_VECTOR_RELATION_'
          'CONTRACT_SUMMARY_END')

    return required_contracts_pass


def print_header():
    print('MODULE_4_ORIENTATION_VECTOR_RELATION_PROBE_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_SCOPE='
          'MATERIAL_ORIENTATION_SELECTED_NORMAL_AXIS_'
          'VS_SHELL_ELEMENT_NORMAL')
    print('PREVIOUS_PREFLIGHT_STATE='
          'MODULE_4_OFFSET_GEOMETRY_AND_'
          'ORIENTATION_PREFLIGHT_REV2_PASS')
    print('READ_ONLY_AUDIT=YES')
    print('SHELL_ORIENTATION_AXIS_INTERPRETATION='
          'COORDINATE_SYSTEM_AXIS_APPROXIMATING_'
          'SHELL_NORMAL')
    print('GLOBAL_AXIS_MAPPING='
          'AXIS_1_GLOBAL_X;AXIS_2_GLOBAL_Y;'
          'AXIS_3_GLOBAL_Z')
    print('SYSTEM_AXIS_MAPPING='
          'PART_DATUM_CSYS_AXIS_DIRECTION')
    print('ELEMENT_NORMAL_METHOD='
          'RIGHT_HAND_RULE_FROM_GETNODES_ORDER')
    print('OPPOSITE_DIRECTION_CLASSIFICATION='
          'SELECTED_AXIS_DOT_ELEMENT_NORMAL_LT_'
          'NEGATIVE_TOLERANCE')
    print('HISTORICAL_REFERENCE_OPPOSITE_'
          'DIRECTION_ELEMENT_COUNT=%d' % (
              HISTORICAL_OPPOSITE_DIRECTION_ELEMENT_COUNT))
    print('HISTORICAL_REFERENCE_ROLE='
          'CORROBORATIVE_NOT_CAUSAL_IDENTITY')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('FEATURE_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_MODIFICATION_ATTEMPTED=NO')
    print('MATERIAL_ORIENTATION_MODIFICATION_ATTEMPTED=NO')
    print('ELEMENT_NORMAL_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('MODULE_4_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_4_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')


def print_success_footer(required_contracts_pass,
                         read_only_pass):
    print('MODULE_4_ORIENTATION_VECTOR_RELATION_'
          'PROBE_COMPLETED_SUCCESSFULLY')
    print('REQUIRED_ORIENTATION_VECTOR_RELATION_'
          'CONTRACTS_PASS=%s' % yes_no(
              required_contracts_pass))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_4_ORIENTATION_VECTOR_RELATION_PROBE_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_4_ORIENTATION_VECTOR_RELATION_PROBE_FAILED')
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print('FAILED_OBJECT_TYPE=%s' % CURRENT_OBJECT_TYPE)
    print('FAILED_MODEL_NAME=%s' % CURRENT_MODEL_NAME)
    print('FAILED_PART_NAME=%s' % CURRENT_PART_NAME)
    print('FAILED_TARGET_LABEL=%s' % CURRENT_TARGET_LABEL)
    print('FAILED_ORIENTATION_INDEX=%d' % (
        CURRENT_ORIENTATION_INDEX))
    print('FAILED_ELEMENT_INDEX=%d' % (
        CURRENT_ELEMENT_INDEX))
    print('FAILED_ELEMENT_LABEL=%d' % (
        CURRENT_ELEMENT_LABEL))
    print('FAILED_FACE_INDEX=%d' % CURRENT_FACE_INDEX)
    print('FAILED_DATUM_KEY=%d' % CURRENT_DATUM_KEY)
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = capture_snapshot()

    try:
        validate_targets()

        orientation_result = (
            audit_orientation_vector_relations())

        required_contracts_pass = evaluate_contracts(
            orientation_result)

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_4_ORIENTATION_VECTOR_RELATION_'
                  'PROBE_FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            return

        if not required_contracts_pass:
            raise AuditContractError(
                'REQUIRED_ORIENTATION_VECTOR_RELATION_'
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
        print('MODULE_4_ORIENTATION_VECTOR_RELATION_'
              'PROBE_FINAL_STATUS=FAILED')
        print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')


main()

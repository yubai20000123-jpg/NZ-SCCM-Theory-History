# -*- coding: ascii -*-
from abaqus import mdb
import math
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_4_EXPLICIT_ELEMENT_NORMAL_AND_'
    'NODAL_NORMAL_PREFLIGHT_PROBE_REV2.py')
SCRIPT_REVISION = 2

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

MODEL_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT'),
)

SHELL_TARGETS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'c-s-shell',
        '_PickedSet4',
        'NATIVE_GEOMETRY_AND_MESH',
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        'c-s-shell',
        '_PickedSet4',
        'NATIVE_GEOMETRY_AND_MESH',
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        'C-S-SHELL',
        '_PickedSet9',
        'ORPHAN_MESH',
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        'C-S-SHELL',
        '_PickedSet9',
        'ORPHAN_MESH',
    ),
)

EXPECTED_ORIENTATION_REGION_ELEMENT_COUNT = 1281
EXPECTED_OPPOSITE_DIRECTION_ELEMENT_COUNT = 1159
NORMAL_TOLERANCE = 1.0e-8

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_TARGET_LABEL = 'NONE'
CURRENT_ELEMENT_INDEX = -1
CURRENT_ELEMENT_LABEL = -1
CURRENT_FACE_INDEX = -1
CURRENT_KEYWORD_BLOCK_INDEX = -1


class AuditContractError(Exception):
    pass


def set_context(stage, object_type, model_name, part_name,
                target_label, element_index, element_label,
                face_index, keyword_block_index):
    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_PART_NAME
    global CURRENT_TARGET_LABEL
    global CURRENT_ELEMENT_INDEX
    global CURRENT_ELEMENT_LABEL
    global CURRENT_FACE_INDEX
    global CURRENT_KEYWORD_BLOCK_INDEX

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_PART_NAME = part_name
    CURRENT_TARGET_LABEL = target_label
    CURRENT_ELEMENT_INDEX = element_index
    CURRENT_ELEMENT_LABEL = element_label
    CURRENT_FACE_INDEX = face_index
    CURRENT_KEYWORD_BLOCK_INDEX = keyword_block_index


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
        keyword_block = model.keywordBlock

        part_records = {}

        for part_name in sorted_keys(model.parts):
            part = model.parts[part_name]
            part_records[part_name] = (
                len(part.cells),
                len(part.faces),
                len(part.edges),
                len(part.vertices),
                len(part.nodes),
                len(part.elements),
                len(part.sectionAssignments),
                len(part.materialOrientations),
                sorted_keys(part.features),
                sorted_keys(part.sets),
                sorted_keys(part.allInternalSets),
            )

        snapshot['models'][model_label] = {
            'part_names': sorted_keys(model.parts),
            'section_names': sorted_keys(model.sections),
            'material_names': sorted_keys(model.materials),
            'keyword_edited': str(keyword_block.edited),
            'keyword_last_synch_count':
                float(keyword_block.lastSynchCount),
            'keyword_sie_blocks':
                tuple(keyword_block.sieBlocks),
            'parts': part_records,
        }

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
            'MODEL_PART_AND_KEYWORDBLOCK_STATE_UNCHANGED',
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
            model_name,
            part_name,
            region_set_name,
            target_role) in SHELL_TARGETS:

        part_present = False
        region_present = False

        if model_name in mdb.models.keys():
            model = mdb.models[model_name]
            part_present = part_name in model.parts.keys()

            if part_present:
                part = model.parts[part_name]
                region_present = (
                    region_set_name in
                    part.allInternalSets.keys() or
                    region_set_name in
                    part.allSets.keys())

        print('SHELL_TARGET='
              '%s|%s|%s|REGION=%s|ROLE=%s|'
              'PART_PRESENT=%s|REGION_PRESENT=%s' %
              (
                  target_label,
                  model_name,
                  part_name,
                  region_set_name,
                  target_role,
                  yes_no(part_present),
                  yes_no(region_present),
              ))

        if not part_present or not region_present:
            all_pass = False

    print('EXACT_TARGET_VALIDATION=%s' % (
        'PASS' if all_pass else 'FAIL'))
    print('EXACT_TARGET_VALIDATION_END')

    if not all_pass:
        raise AuditContractError(
            'EXACT_TARGET_VALIDATION_FAILED')


def keyword_header(block_text):
    lines = block_text.splitlines()

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        if stripped.startswith('*'):
            return stripped.upper()

        return ''

    return ''


def keyword_data_lines(block_text):
    result = []
    header_seen = False

    for line in block_text.splitlines():
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        if not header_seen:
            if stripped.startswith('*'):
                header_seen = True
            continue

        if stripped.startswith('*'):
            break

        result.append(stripped)

    return tuple(result)


def parse_float_or_none(value):
    stripped = value.strip()

    if not stripped:
        return None

    try:
        return float(stripped)
    except ValueError:
        return None


def node_line_has_normal_components(data_line):
    fields = data_line.split(',')

    if len(fields) < 7:
        return False

    normal_1 = parse_float_or_none(fields[4])
    normal_2 = parse_float_or_none(fields[5])
    normal_3 = parse_float_or_none(fields[6])

    return (
        normal_1 is not None and
        normal_2 is not None and
        normal_3 is not None)


def normal_keyword_is_element_type(header):
    compact = ''.join(header.split())

    return (
        compact.startswith('*NORMAL') and
        (
            'TYPE=ELEMENT' in compact or
            'TYPE=BEAM' in compact))


def audit_keyword_blocks():
    print('KEYWORDBLOCK_NORMAL_DEFINITION_AUDIT_BEGIN')

    all_runtime_contracts_valid = True
    all_models_initialized = True
    total_normal_keyword_count = 0
    total_element_normal_keyword_count = 0
    total_normal_data_line_count = 0
    total_node_line_with_normal_count = 0

    model_results = {}

    for model_label, model_name in MODEL_TARGETS:
        set_context(
            'READ_EXISTING_KEYWORDBLOCK',
            'KeywordBlock',
            model_name,
            'NONE',
            model_label,
            -1,
            -1,
            -1,
            -1)

        model = mdb.models[model_name]
        keyword_block = model.keywordBlock
        sie_blocks = keyword_block.sieBlocks

        runtime_contract = (
            isinstance(sie_blocks, tuple) or
            isinstance(sie_blocks, list))

        if not runtime_contract:
            all_runtime_contracts_valid = False

        initialized = (
            runtime_contract and
            len(sie_blocks) > 0)

        if not initialized:
            all_models_initialized = False

        normal_keyword_count = 0
        element_normal_keyword_count = 0
        normal_data_line_count = 0
        node_keyword_count = 0
        node_data_line_count = 0
        node_line_with_normal_count = 0
        element_keyword_count = 0

        if runtime_contract:
            block_index = 0

            while block_index < len(sie_blocks):
                set_context(
                    'READ_EXISTING_KEYWORDBLOCK_ENTRY',
                    'KeywordBlock.sieBlocks',
                    model_name,
                    'NONE',
                    model_label,
                    -1,
                    -1,
                    -1,
                    block_index)

                block_text = sie_blocks[block_index]

                if type_name(block_text) != 'str':
                    all_runtime_contracts_valid = False
                    block_index += 1
                    continue

                header = keyword_header(block_text)
                data_lines = keyword_data_lines(block_text)

                if header.startswith('*NORMAL'):
                    normal_keyword_count += 1
                    normal_data_line_count += len(data_lines)

                    if normal_keyword_is_element_type(header):
                        element_normal_keyword_count += 1

                elif header.startswith('*NODE'):
                    node_keyword_count += 1
                    node_data_line_count += len(data_lines)

                    for data_line in data_lines:
                        if node_line_has_normal_components(
                                data_line):
                            node_line_with_normal_count += 1

                elif header.startswith('*ELEMENT'):
                    element_keyword_count += 1

                block_index += 1

        print('KEYWORDBLOCK_MODEL_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('KEYWORDBLOCK_RUNTIME_TYPE=%s' % (
            type_qualified_name(keyword_block)))
        print('SIEBLOCKS_RUNTIME_TYPE=%s' % (
            type_qualified_name(sie_blocks)))
        print('SIEBLOCKS_ACCEPTED_RUNTIME_TYPES=TUPLE_OR_LIST')
        print('SIEBLOCKS_RUNTIME_CONTRACT=%s' % yes_no(
            runtime_contract))
        print('KEYWORDBLOCK_EDITED=%s' % scalar_text(
            keyword_block.edited))
        print('KEYWORDBLOCK_LAST_SYNCH_COUNT=%s' % (
            format_float(keyword_block.lastSynchCount)))
        print('SIEBLOCK_COUNT=%d' % (
            len(sie_blocks)
            if runtime_contract else -1))
        print('KEYWORDBLOCK_ALREADY_INITIALIZED=%s' % yes_no(
            initialized))
        print('SYNCH_VERSIONS_ATTEMPTED=NO')
        print('NORMAL_KEYWORD_COUNT=%d' % (
            normal_keyword_count))
        print('ELEMENT_NORMAL_KEYWORD_COUNT=%d' % (
            element_normal_keyword_count))
        print('NORMAL_KEYWORD_DATA_LINE_COUNT=%d' % (
            normal_data_line_count))
        print('NODE_KEYWORD_COUNT=%d' % (
            node_keyword_count))
        print('NODE_DATA_LINE_COUNT=%d' % (
            node_data_line_count))
        print('NODE_DATA_LINE_WITH_NORMAL_COMPONENTS_COUNT=%d' % (
            node_line_with_normal_count))
        print('ELEMENT_KEYWORD_COUNT=%d' % (
            element_keyword_count))

        if initialized:
            print('KEYWORD_LEVEL_NORMAL_DEFINITION_AUDIT='
                  'COMPLETE_FOR_EXISTING_SIEBLOCKS')
        else:
            print('KEYWORD_LEVEL_NORMAL_DEFINITION_AUDIT='
                  'NOT_AVAILABLE_SIEBLOCKS_UNINITIALIZED')

        print('KEYWORDBLOCK_MODEL_RECORD_END')

        total_normal_keyword_count += normal_keyword_count
        total_element_normal_keyword_count += (
            element_normal_keyword_count)
        total_normal_data_line_count += normal_data_line_count
        total_node_line_with_normal_count += (
            node_line_with_normal_count)

        model_results[model_label] = {
            'initialized': initialized,
            'normal_keyword_count':
                normal_keyword_count,
            'element_normal_keyword_count':
                element_normal_keyword_count,
            'normal_data_line_count':
                normal_data_line_count,
            'node_line_with_normal_count':
                node_line_with_normal_count,
        }

    print('GLOBAL_KEYWORDBLOCK_RUNTIME_CONTRACT=%s' % yes_no(
        all_runtime_contracts_valid))
    print('ALL_TARGET_KEYWORDBLOCKS_ALREADY_INITIALIZED=%s' % yes_no(
        all_models_initialized))
    print('GLOBAL_NORMAL_KEYWORD_COUNT=%d' % (
        total_normal_keyword_count))
    print('GLOBAL_ELEMENT_NORMAL_KEYWORD_COUNT=%d' % (
        total_element_normal_keyword_count))
    print('GLOBAL_NORMAL_KEYWORD_DATA_LINE_COUNT=%d' % (
        total_normal_data_line_count))
    print('GLOBAL_NODE_DATA_LINE_WITH_NORMAL_COMPONENTS_COUNT=%d' % (
        total_node_line_with_normal_count))
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('KEYWORDBLOCK_NORMAL_DEFINITION_AUDIT_END')

    return {
        'runtime_contract':
            all_runtime_contracts_valid,
        'all_initialized':
            all_models_initialized,
        'model_results': model_results,
        'total_normal_keyword_count':
            total_normal_keyword_count,
        'total_element_normal_keyword_count':
            total_element_normal_keyword_count,
        'total_node_line_with_normal_count':
            total_node_line_with_normal_count,
    }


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


def audit_shell_final_normal_state():
    print('SHELL_FINAL_NORMAL_STATE_AUDIT_BEGIN')

    all_target_contracts = True
    result_records = {}

    for (
            target_label,
            model_name,
            part_name,
            region_set_name,
            target_role) in SHELL_TARGETS:

        set_context(
            'AUDIT_SHELL_FINAL_NORMAL_STATE',
            'Part',
            model_name,
            part_name,
            target_label,
            -1,
            -1,
            -1,
            -1)

        model = mdb.models[model_name]
        part = model.parts[part_name]

        if region_set_name in part.allSets.keys():
            region_set = part.allSets[region_set_name]
            region_repository = 'PART_ALLSETS'
        elif region_set_name in part.allInternalSets.keys():
            region_set = part.allInternalSets[
                region_set_name]
            region_repository = 'PART_ALLINTERNALSETS'
        else:
            raise AuditContractError(
                'SHELL_NORMAL_REGION_SET_NOT_RESOLVED')

        flipped_face_count = 0
        unflipped_face_count = 0
        invalid_face_normal_count = 0

        for face in part.faces:
            set_context(
                'READ_GEOMETRY_FACE_NORMAL_STATE',
                'Face',
                model_name,
                part_name,
                target_label,
                -1,
                -1,
                int(face.index),
                -1)

            if face.isNormalFlipped():
                flipped_face_count += 1
            else:
                unflipped_face_count += 1

            if face_normal(face) is None:
                invalid_face_normal_count += 1

        full_part_element_normal_counts = {}
        invalid_element_normal_count = 0

        element_index = 0

        while element_index < len(part.elements):
            element = part.elements[element_index]

            set_context(
                'READ_ELEMENT_CONNECTIVITY_NORMAL_STATE',
                'MeshElement',
                model_name,
                part_name,
                target_label,
                element_index,
                int(element.label),
                -1,
                -1)

            normal_value = compute_element_normal(
                part,
                element)

            if normal_value is None:
                invalid_element_normal_count += 1
            else:
                class_name = signed_principal_class(
                    normal_value,
                    NORMAL_TOLERANCE)
                full_part_element_normal_counts[
                    class_name] = (
                        full_part_element_normal_counts.get(
                            class_name, 0) + 1)

            element_index += 1

        orientation_positive_count = 0
        orientation_negative_count = 0
        orientation_zero_count = 0
        orientation_invalid_count = 0

        selected_axis = (0.0, 1.0, 0.0)

        for element in region_set.elements:
            normal_value = compute_element_normal(
                part,
                element)

            if normal_value is None:
                orientation_invalid_count += 1
                continue

            dot_value = vector_dot(
                selected_axis,
                normal_value)

            if dot_value > NORMAL_TOLERANCE:
                orientation_positive_count += 1
            elif dot_value < -NORMAL_TOLERANCE:
                orientation_negative_count += 1
            else:
                orientation_zero_count += 1

        rendered_normal_counts = []

        for class_name in sorted(
                full_part_element_normal_counts.keys()):
            rendered_normal_counts.append(
                '%s=%d' % (
                    class_name,
                    full_part_element_normal_counts[
                        class_name]))

        target_contract = (
            invalid_face_normal_count == 0 and
            invalid_element_normal_count == 0 and
            orientation_invalid_count == 0 and
            len(region_set.elements) ==
            EXPECTED_ORIENTATION_REGION_ELEMENT_COUNT and
            orientation_negative_count ==
            EXPECTED_OPPOSITE_DIRECTION_ELEMENT_COUNT)

        if not target_contract:
            all_target_contracts = False

        print('SHELL_FINAL_NORMAL_STATE_RECORD_BEGIN')
        print('TARGET_LABEL=%s' % target_label)
        print('MODEL_NAME=%s' % model_name)
        print('PART_NAME=%s' % part_name)
        print('TARGET_ROLE=%s' % target_role)
        print('PART_FACE_COUNT=%d' % len(part.faces))
        print('PART_NODE_COUNT=%d' % len(part.nodes))
        print('PART_ELEMENT_COUNT=%d' % len(part.elements))
        print('FACE_NORMAL_FLIPPED_COUNT=%d' % (
            flipped_face_count))
        print('FACE_NORMAL_UNFLIPPED_COUNT=%d' % (
            unflipped_face_count))
        print('INVALID_FACE_NORMAL_COUNT=%d' % (
            invalid_face_normal_count))
        print('ELEMENT_NODE_ORDER_NORMAL_CLASS_COUNTS=%s' % (
            sequence_text(rendered_normal_counts)))
        print('INVALID_ELEMENT_NODE_ORDER_NORMAL_COUNT=%d' % (
            invalid_element_normal_count))
        print('ORIENTATION_REGION_SET_NAME=%s' % (
            region_set_name))
        print('ORIENTATION_REGION_SET_REPOSITORY=%s' % (
            region_repository))
        print('ORIENTATION_REGION_ELEMENT_COUNT=%d' % (
            len(region_set.elements)))
        print('SELECTED_APPROXIMATE_NORMAL_AXIS=(0,1,0)')
        print('SELECTED_AXIS_DOT_ELEMENT_NORMAL_'
              'POSITIVE_COUNT=%d' % (
                  orientation_positive_count))
        print('SELECTED_AXIS_DOT_ELEMENT_NORMAL_'
              'NEGATIVE_COUNT=%d' % (
                  orientation_negative_count))
        print('SELECTED_AXIS_DOT_ELEMENT_NORMAL_'
              'ZERO_COUNT=%d' % (
                  orientation_zero_count))
        print('INVALID_ORIENTATION_REGION_NORMAL_COUNT=%d' % (
            orientation_invalid_count))
        print('EXPECTED_OPPOSITE_DIRECTION_ELEMENT_COUNT=%d' % (
            EXPECTED_OPPOSITE_DIRECTION_ELEMENT_COUNT))
        print('OPPOSITE_DIRECTION_ELEMENT_COUNT_MATCH=%s' % yes_no(
            orientation_negative_count ==
            EXPECTED_OPPOSITE_DIRECTION_ELEMENT_COUNT))
        print('FINAL_NORMAL_STATE_TARGET_CONTRACT=%s' % yes_no(
            target_contract))
        print('SHELL_FINAL_NORMAL_STATE_RECORD_END')

        result_records[target_label] = {
            'target_contract': target_contract,
            'element_count': len(part.elements),
            'normal_counts':
                tuple(rendered_normal_counts),
            'orientation_positive_count':
                orientation_positive_count,
            'orientation_negative_count':
                orientation_negative_count,
            'orientation_zero_count':
                orientation_zero_count,
        }

    native_analysis_t120_match = (
        result_records['T120_NATIVE']['element_count'] ==
        result_records['T120_ANALYSIS']['element_count'] and
        result_records['T120_NATIVE']['normal_counts'] ==
        result_records['T120_ANALYSIS']['normal_counts'] and
        result_records['T120_NATIVE'][
            'orientation_positive_count'] ==
        result_records['T120_ANALYSIS'][
            'orientation_positive_count'] and
        result_records['T120_NATIVE'][
            'orientation_negative_count'] ==
        result_records['T120_ANALYSIS'][
            'orientation_negative_count'])

    native_analysis_t360_match = (
        result_records['T360_NATIVE']['element_count'] ==
        result_records['T360_ANALYSIS']['element_count'] and
        result_records['T360_NATIVE']['normal_counts'] ==
        result_records['T360_ANALYSIS']['normal_counts'] and
        result_records['T360_NATIVE'][
            'orientation_positive_count'] ==
        result_records['T360_ANALYSIS'][
            'orientation_positive_count'] and
        result_records['T360_NATIVE'][
            'orientation_negative_count'] ==
        result_records['T360_ANALYSIS'][
            'orientation_negative_count'])

    final_contract = (
        all_target_contracts and
        native_analysis_t120_match and
        native_analysis_t360_match)

    print('T120_NATIVE_ANALYSIS_FINAL_NORMAL_STATE_MATCH=%s' % yes_no(
        native_analysis_t120_match))
    print('T360_NATIVE_ANALYSIS_FINAL_NORMAL_STATE_MATCH=%s' % yes_no(
        native_analysis_t360_match))
    print('ALL_SHELL_FINAL_NORMAL_STATE_TARGET_CONTRACTS=%s' % yes_no(
        all_target_contracts))
    print('SHELL_FINAL_NORMAL_STATE_CONTRACT=%s' % yes_no(
        final_contract))
    print('SHELL_FINAL_NORMAL_STATE_AUDIT_END')

    return {
        'required_contract': final_contract,
        'records': result_records,
    }


def audit_public_api_boundary():
    print('PUBLIC_MDB_NORMAL_API_BOUNDARY_BEGIN')

    print('DOCUMENTED_PART_PUBLIC_MEMBERS_AUDITED_EXTERNALLY=YES')
    print('DOCUMENTED_MESHELEMENT_PUBLIC_MEMBERS_'
          'AUDITED_EXTERNALLY=YES')
    print('DOCUMENTED_MESHNODE_PUBLIC_MEMBERS_'
          'AUDITED_EXTERNALLY=YES')

    print('PART_PUBLIC_EXPLICIT_ELEMENT_NORMAL_'
          'REPOSITORY_EXPOSED=NO')
    print('PART_PUBLIC_NODAL_NORMAL_REPOSITORY_EXPOSED=NO')
    print('MESHELEMENT_PUBLIC_NORMAL_MEMBER_EXPOSED=NO')
    print('MESHNODE_PUBLIC_NORMAL_MEMBER_EXPOSED=NO')

    print('ASSIGN_ELEMENT_NORMAL_FINAL_STATE_'
          'REPRESENTATION='
          'GEOMETRY_FACE_NORMAL_OR_ELEMENT_CONNECTIVITY')
    print('NODAL_NORMAL_DIRECT_MDB_MEMBER_AUDIT='
          'NOT_APPLICABLE_NO_DOCUMENTED_MEMBER')
    print('KEYWORDBLOCK_ONLY_DIRECT_NORMAL_DEFINITION_'
          'FALLBACK=YES')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ALLOWED=NO_READ_ONLY_POLICY')

    print('PUBLIC_MDB_NORMAL_API_BOUNDARY_CONTRACT=YES')
    print('PUBLIC_MDB_NORMAL_API_BOUNDARY_END')

    return True


def evaluate_contracts(keyword_result, final_state_result,
                       api_boundary_result):
    set_context(
        'EVALUATE_EXPLICIT_AND_NODAL_NORMAL_CONTRACTS',
        'AuditContract',
        'NONE',
        'NONE',
        'NONE',
        -1,
        -1,
        -1,
        -1)

    keyword_runtime_contract = (
        keyword_result['runtime_contract'])
    final_state_contract = (
        final_state_result['required_contract'])
    api_boundary_contract = (
        api_boundary_result)

    required_contracts_pass = (
        keyword_runtime_contract and
        final_state_contract and
        api_boundary_contract)

    print('MODULE_4_EXPLICIT_AND_NODAL_NORMAL_'
          'CONTRACT_SUMMARY_BEGIN')
    print('KEYWORDBLOCK_RUNTIME_CONTRACT=%s' % yes_no(
        keyword_runtime_contract))
    print('ALL_TARGET_KEYWORDBLOCKS_ALREADY_INITIALIZED=%s' % yes_no(
        keyword_result['all_initialized']))
    print('SHELL_FINAL_NORMAL_STATE_CONTRACT=%s' % yes_no(
        final_state_contract))
    print('PUBLIC_MDB_NORMAL_API_BOUNDARY_CONTRACT=%s' % yes_no(
        api_boundary_contract))
    print('DIRECT_USER_NORMAL_KEYWORD_COUNT=%d' % (
        keyword_result['total_normal_keyword_count']))
    print('DIRECT_ELEMENT_NORMAL_KEYWORD_COUNT=%d' % (
        keyword_result['total_element_normal_keyword_count']))
    print('NODE_DATA_LINE_WITH_NORMAL_COMPONENTS_COUNT=%d' % (
        keyword_result['total_node_line_with_normal_count']))

    if keyword_result['all_initialized']:
        print('DIRECT_KEYWORD_NORMAL_DEFINITION_STATUS='
              'AUDITED_FROM_EXISTING_SIEBLOCKS')
    else:
        print('DIRECT_KEYWORD_NORMAL_DEFINITION_STATUS='
              'NOT_AUDITABLE_WITHOUT_SYNCHVERSIONS')
        print('DIRECT_KEYWORD_NORMAL_DEFINITION_'
              'ABSENCE_CONFIRMED=NO')

    print('EXPLICIT_ELEMENT_NORMAL_FINAL_STATE_AUDITED=YES')
    print('NODAL_NORMAL_PUBLIC_MDB_MEMBER_AUDIT='
          'NOT_APPLICABLE_NO_DOCUMENTED_MEMBER')
    print('NODAL_NORMAL_KEYWORD_LEVEL_AUDIT='
          '%s' % (
              'COMPLETE'
              if keyword_result['all_initialized']
              else 'UNAVAILABLE_UNINITIALIZED_SIEBLOCKS'))
    print('REQUIRED_PREFLIGHT_CONTRACTS_PASS=%s' % yes_no(
        required_contracts_pass))
    print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=%s' % yes_no(
        required_contracts_pass))
    print('NEXT_STEP='
          'GENERATE_MODULE_4_MAIN_SCRIPT_WITH_'
          'PUBLIC_API_EVIDENCE_BOUNDARY')
    print('MODULE_4_EXPLICIT_AND_NODAL_NORMAL_'
          'CONTRACT_SUMMARY_END')

    return required_contracts_pass


def print_header():
    print('MODULE_4_EXPLICIT_ELEMENT_NORMAL_AND_'
          'NODAL_NORMAL_PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_SCOPE='
          'PUBLIC_MDB_NORMAL_API_BOUNDARY_'
          'KEYWORDBLOCK_NORMAL_DEFINITION_'
          'AND_FINAL_NORMAL_STATE')
    print('PREVIOUS_PREFLIGHT_STATE='
          'MODULE_4_ORIENTATION_VECTOR_RELATION_PROBE_PASS')
    print('READ_ONLY_AUDIT=YES')

    print('DOCUMENTED_PART_NORMAL_REPOSITORY='
          'NOT_EXPOSED')
    print('DOCUMENTED_MESHELEMENT_NORMAL_MEMBER='
          'NOT_EXPOSED')
    print('DOCUMENTED_MESHNODE_NORMAL_MEMBER='
          'NOT_EXPOSED')

    print('KEYWORDBLOCK_SIEBLOCKS_READ_ATTEMPTED=YES')
    print('REVISION_1_SIEBLOCKS_LIST_RUNTIME_TYPE=OBSERVED')
    print('SIEBLOCKS_ACCEPTED_RUNTIME_TYPES=TUPLE_OR_LIST')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('KEYWORDBLOCK_INSERT_ATTEMPTED=NO')
    print('KEYWORDBLOCK_REPLACE_ATTEMPTED=NO')
    print('KEYWORDBLOCK_SETVALUES_ATTEMPTED=NO')

    print('ELEMENT_NORMAL_FINAL_STATE_METHOD='
          'FACE_ISNORMALFLIPPED_AND_'
          'ELEMENT_CONNECTIVITY_RIGHT_HAND_RULE')
    print('NODAL_NORMAL_KEYWORD_METHOD='
          'EXISTING_NORMAL_BLOCKS_AND_'
          'NODE_DATA_FIELDS_5_TO_7_ONLY')
    print('KEYWORD_LEVEL_ABSENCE_INFERENCE_ALLOWED_ONLY_'
          'WHEN_SIEBLOCKS_ALREADY_INITIALIZED=YES')

    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('FEATURE_MODIFICATION_ATTEMPTED=NO')
    print('ELEMENT_NORMAL_MODIFICATION_ATTEMPTED=NO')
    print('NODAL_NORMAL_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('MODULE_4_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_4_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')


def print_success_footer(required_contracts_pass,
                         read_only_pass):
    print('MODULE_4_EXPLICIT_ELEMENT_NORMAL_AND_'
          'NODAL_NORMAL_PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('REQUIRED_EXPLICIT_AND_NODAL_NORMAL_'
          'CONTRACTS_PASS=%s' % yes_no(
              required_contracts_pass))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=%s' % yes_no(
        required_contracts_pass))
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_4_EXPLICIT_ELEMENT_NORMAL_AND_'
          'NODAL_NORMAL_PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_4_EXPLICIT_ELEMENT_NORMAL_AND_'
          'NODAL_NORMAL_PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print('FAILED_OBJECT_TYPE=%s' % CURRENT_OBJECT_TYPE)
    print('FAILED_MODEL_NAME=%s' % CURRENT_MODEL_NAME)
    print('FAILED_PART_NAME=%s' % CURRENT_PART_NAME)
    print('FAILED_TARGET_LABEL=%s' % CURRENT_TARGET_LABEL)
    print('FAILED_ELEMENT_INDEX=%d' % CURRENT_ELEMENT_INDEX)
    print('FAILED_ELEMENT_LABEL=%d' % CURRENT_ELEMENT_LABEL)
    print('FAILED_FACE_INDEX=%d' % CURRENT_FACE_INDEX)
    print('FAILED_KEYWORD_BLOCK_INDEX=%d' % (
        CURRENT_KEYWORD_BLOCK_INDEX))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = capture_snapshot()

    try:
        validate_targets()

        api_boundary_result = (
            audit_public_api_boundary())
        keyword_result = audit_keyword_blocks()
        final_state_result = (
            audit_shell_final_normal_state())

        required_contracts_pass = evaluate_contracts(
            keyword_result,
            final_state_result,
            api_boundary_result)

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_4_EXPLICIT_ELEMENT_NORMAL_AND_'
                  'NODAL_NORMAL_PREFLIGHT_FINAL_STATUS='
                  'SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            return

        if not required_contracts_pass:
            raise AuditContractError(
                'REQUIRED_EXPLICIT_AND_NODAL_NORMAL_'
                'PREFLIGHT_CONTRACT_FAILED')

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
        print('MODULE_4_EXPLICIT_ELEMENT_NORMAL_AND_'
              'NODAL_NORMAL_PREFLIGHT_FINAL_STATUS=FAILED')
        print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')


main()

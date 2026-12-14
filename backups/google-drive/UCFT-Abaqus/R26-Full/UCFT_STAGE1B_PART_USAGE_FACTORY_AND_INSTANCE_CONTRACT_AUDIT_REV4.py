# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
import hashlib
import math
import os
import traceback


SCRIPT_NAME = (
    'UCFT_STAGE1B_PART_USAGE_FACTORY_AND_'
    'INSTANCE_CONTRACT_AUDIT_REV4.py'
)
SCRIPT_REVISION = 4
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1B_R4_'
    'NO_GENERATOR_EXPRESSIONS_T360_FIRST_AND_PART_FACTORY_CLOSURE'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

MODEL_SPECS = (
    (
        'T120',
        'Buckle-Test-T120-0707',
        r'C:\03SCI\abaqus-UCFT test'
        r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp',
        2520741,
        '38a6c82fce9fce7d85134bafe9595bb4'
        '164527eddba452990fd7207de850c173',
    ),
    (
        'T360',
        'Buckle-Test-T120-360-0707',
        r'C:\03SCI\abaqus-UCFT test'
        r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp',
        2114793,
        'bf5c21d85c52ee5c67d926ea9b144f7'
        '263c34191b03aa8daf064258e8014f8d1',
    ),
)

TARGET_MODEL_NAMES = (
    'UCFT_T120_NATIVE_REBUILD_STAGE1',
    'UCFT_T360_NATIVE_REBUILD_STAGE1',
)

EXPECTED_KEYWORDBLOCKS = {
    'T120': (
        1,
        1785628349.41,
        703,
        'ccf75506e581a5cd08d6dabfd5e0c303'
        '2aae0dbb0db8902b80f23fd18a7e6375',
        1,
        0,
        0,
    ),
    'T360': (
        1,
        1785633564.41,
        703,
        '2a16132ead2c7715676ce4ed1bf03866'
        'f8369e9dcee06cd40450ff9f5b1c119b',
        1,
        0,
        0,
    ),
}

EXPECTED_INSTANCE_COUNT = 88
COORDINATE_TOLERANCE = 1.0e-6
TRANSFORM_TOLERANCE = 1.0e-8
ANGLE_TOLERANCE = 1.0e-8

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MODEL_LABEL = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_INSTANCE_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_PATH = 'NONE'
CURRENT_DETAIL = 'NONE'


class PartInstanceSourceProbeError(Exception):
    pass


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def set_context(
        stage,
        model_label,
        model_name,
        instance_name,
        part_name,
        path,
        detail):

    global CURRENT_STAGE
    global CURRENT_MODEL_LABEL
    global CURRENT_MODEL_NAME
    global CURRENT_INSTANCE_NAME
    global CURRENT_PART_NAME
    global CURRENT_PATH
    global CURRENT_DETAIL

    CURRENT_STAGE = stage
    CURRENT_MODEL_LABEL = model_label
    CURRENT_MODEL_NAME = model_name
    CURRENT_INSTANCE_NAME = instance_name
    CURRENT_PART_NAME = part_name
    CURRENT_PATH = path
    CURRENT_DETAIL = detail


def normalize_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(path)
        )
    )


def sorted_keys(repository):
    values = list(repository.keys())
    values.sort()
    return tuple(values)


def value_bytes(value):
    if isinstance(value, bytes):
        return value
    return value.encode('utf-8')


def read_binary(path):
    handle = open(path, 'rb')
    try:
        return handle.read()
    finally:
        handle.close()


def decode_binary_text(data):
    try:
        return data.decode('latin-1')
    except Exception:
        raise PartInstanceSourceProbeError(
            'LATIN1_BINARY_TEXT_DECODE_FAILED'
        )


def file_signature(path):
    if not os.path.isfile(path):
        return {
            'exists': False,
            'size': -1,
            'sha256': 'NONE',
        }

    data = read_binary(path)
    return {
        'exists': True,
        'size': len(data),
        'sha256': hashlib.sha256(data).hexdigest(),
    }


def exact_file_contract(path, expected_size, expected_hash):
    signature = file_signature(path)
    result = (
        signature['exists'] and
        signature['size'] == expected_size and
        signature['sha256'] == expected_hash
    )
    return signature, result


def keyword_name(block):
    for line in block.splitlines():
        stripped = line.strip()

        if not stripped:
            continue
        if stripped.startswith('**'):
            continue
        if not stripped.startswith('*'):
            return 'NONE'

        return stripped[1:].split(',', 1)[0].strip().upper()

    return 'NONE'


def keyword_snapshot(model):
    blocks = tuple(model.keywordBlock.sieBlocks)
    digest = hashlib.sha256()
    counts = {
        'CLOAD': 0,
        'DLOAD': 0,
        'DSLOAD': 0,
    }

    for block in blocks:
        data = value_bytes(block)
        digest.update(str(len(data)).encode('ascii'))
        digest.update(b':')
        digest.update(data)
        digest.update(b'\n')

        current_name = keyword_name(block)
        if current_name in counts:
            counts[current_name] += 1

    return (
        int(model.keywordBlock.edited),
        float(model.keywordBlock.lastSynchCount),
        len(blocks),
        digest.hexdigest(),
        counts['CLOAD'],
        counts['DLOAD'],
        counts['DSLOAD'],
    )


def keyword_snapshot_matches(label, actual):
    expected = EXPECTED_KEYWORDBLOCKS[label]

    return (
        actual[0] == expected[0] and
        abs(actual[1] - expected[1]) <= 0.1 and
        actual[2] == expected[2] and
        actual[3] == expected[3] and
        actual[4:] == expected[4:]
    )


def normalized_keyword(line):
    stripped = line.strip()

    if not stripped.startswith('*'):
        return 'NONE'
    if stripped.startswith('**'):
        return 'COMMENT'

    return stripped[1:].split(',', 1)[0].strip().upper()


def keyword_parameter(line, parameter_name):
    target = parameter_name.strip().upper()
    fragments = line.split(',')
    index = 1

    while index < len(fragments):
        pieces = fragments[index].strip().split('=', 1)

        if (
                len(pieces) == 2 and
                pieces[0].strip().upper() == target):
            return pieces[1].strip()

        index += 1

    return 'NONE'


def float_tokens(line):
    records = []

    for fragment in line.split(','):
        token = fragment.strip()
        if not token:
            continue

        try:
            records.append(float(token))
        except Exception:
            raise PartInstanceSourceProbeError(
                'NONFLOAT_INSTANCE_POSITIONING_TOKEN'
            )

    return tuple(records)


def zero_vector():
    return (0.0, 0.0, 0.0)


def vector_add(left_value, right_value):
    return (
        left_value[0] + right_value[0],
        left_value[1] + right_value[1],
        left_value[2] + right_value[2],
    )


def vector_subtract(left_value, right_value):
    return (
        left_value[0] - right_value[0],
        left_value[1] - right_value[1],
        left_value[2] - right_value[2],
    )


def vector_scale(value, scale):
    return (
        value[0] * scale,
        value[1] * scale,
        value[2] * scale,
    )


def vector_dot(left_value, right_value):
    return (
        left_value[0] * right_value[0] +
        left_value[1] * right_value[1] +
        left_value[2] * right_value[2]
    )


def vector_cross(left_value, right_value):
    return (
        left_value[1] * right_value[2] -
        left_value[2] * right_value[1],
        left_value[2] * right_value[0] -
        left_value[0] * right_value[2],
        left_value[0] * right_value[1] -
        left_value[1] * right_value[0],
    )


def vector_norm(value):
    return math.sqrt(vector_dot(value, value))


def normalize_vector(value):
    magnitude = vector_norm(value)

    if magnitude <= TRANSFORM_TOLERANCE:
        raise PartInstanceSourceProbeError(
            'ZERO_ROTATION_AXIS_DIRECTION'
        )

    return vector_scale(value, 1.0 / magnitude)


def vector_equal(left_value, right_value, tolerance):
    return (
        abs(left_value[0] - right_value[0]) <= tolerance and
        abs(left_value[1] - right_value[1]) <= tolerance and
        abs(left_value[2] - right_value[2]) <= tolerance
    )


def vector_text(value):
    return '%.17g,%.17g,%.17g' % (
        value[0],
        value[1],
        value[2],
    )


def rotation_text(axis_point, axis_direction, angle):
    return (
        'POINT=(%s)|DIRECTION=(%s)|ANGLE=%.17g' % (
            vector_text(axis_point),
            vector_text(axis_direction),
            angle,
        )
    )


def rotate_point(
        point,
        axis_point,
        axis_direction,
        angle_degrees):

    if abs(angle_degrees) <= ANGLE_TOLERANCE:
        return point

    direction = normalize_vector(axis_direction)
    relative = vector_subtract(point, axis_point)
    angle_radians = angle_degrees * math.pi / 180.0
    cosine = math.cos(angle_radians)
    sine = math.sin(angle_radians)

    first_term = vector_scale(relative, cosine)
    second_term = vector_scale(
        vector_cross(direction, relative),
        sine,
    )
    third_term = vector_scale(
        direction,
        vector_dot(direction, relative) * (1.0 - cosine),
    )

    return vector_add(
        axis_point,
        vector_add(
            first_term,
            vector_add(second_term, third_term),
        ),
    )


def apply_instance_transform(
        local_point,
        translation,
        rotation_point,
        rotation_direction,
        rotation_angle):

    translated = vector_add(local_point, translation)

    return rotate_point(
        translated,
        rotation_point,
        rotation_direction,
        rotation_angle,
    )


def finalize_instance_record(
        records,
        instance_name,
        part_name,
        position_lines):

    if instance_name in records:
        raise PartInstanceSourceProbeError(
            'DUPLICATE_CANONICAL_INSTANCE_NAME'
        )

    if len(position_lines) > 2:
        raise PartInstanceSourceProbeError(
            'INSTANCE_POSITIONING_DATA_LINE_COUNT_EXCEEDS_TWO'
        )

    translation = zero_vector()
    rotation_point = zero_vector()
    rotation_direction = zero_vector()
    rotation_angle = 0.0

    if len(position_lines) >= 1:
        translation_values = float_tokens(
            position_lines[0][1]
        )

        if len(translation_values) != 3:
            raise PartInstanceSourceProbeError(
                'INSTANCE_TRANSLATION_RECORD_LENGTH_INVALID'
            )

        translation = tuple(translation_values)

    if len(position_lines) == 2:
        rotation_values = float_tokens(
            position_lines[1][1]
        )

        if len(rotation_values) != 7:
            raise PartInstanceSourceProbeError(
                'INSTANCE_ROTATION_RECORD_LENGTH_INVALID'
            )

        point_a = (
            rotation_values[0],
            rotation_values[1],
            rotation_values[2],
        )
        point_b = (
            rotation_values[3],
            rotation_values[4],
            rotation_values[5],
        )

        rotation_point = point_a
        rotation_direction = vector_subtract(
            point_b,
            point_a,
        )
        rotation_angle = rotation_values[6]

        if (
                abs(rotation_angle) > ANGLE_TOLERANCE and
                vector_norm(rotation_direction) <=
                TRANSFORM_TOLERANCE):
            raise PartInstanceSourceProbeError(
                'INSTANCE_ROTATION_AXIS_DEGENERATE'
            )

    records[instance_name] = {
        'instance_name': instance_name,
        'part_name': part_name,
        'translation': translation,
        'rotation_point': rotation_point,
        'rotation_direction': rotation_direction,
        'rotation_angle': rotation_angle,
        'position_line_count': len(position_lines),
        'position_source_lines': tuple([
            value[0]
            for value in position_lines
        ]),
    }


def parse_canonical_instance_contracts(path):
    set_context(
        'PARSE_CANONICAL_INSTANCE_CONTRACTS',
        CURRENT_MODEL_LABEL,
        CURRENT_MODEL_NAME,
        'NONE',
        'NONE',
        path,
        'ASSEMBLY_INSTANCE_POSITIONING_DATA',
    )

    text = decode_binary_text(read_binary(path))
    lines = text.splitlines()

    part_depth = 0
    assembly_depth = 0
    instance_depth = 0

    active_instance = 'NONE'
    active_part = 'NONE'
    active_position_lines = []
    positioning_open = False

    records = {}
    line_number = 0

    for line in lines:
        line_number += 1
        stripped = line.strip()

        if not stripped:
            continue
        if stripped.startswith('**'):
            continue

        if stripped.startswith('*'):
            current_keyword = normalized_keyword(stripped)

            if (
                    active_instance != 'NONE' and
                    positioning_open and
                    current_keyword != 'END INSTANCE'):
                positioning_open = False

            if current_keyword == 'PART':
                part_depth += 1
                continue

            if current_keyword == 'END PART':
                part_depth -= 1
                continue

            if current_keyword == 'ASSEMBLY':
                assembly_depth += 1
                continue

            if current_keyword == 'END ASSEMBLY':
                assembly_depth -= 1
                continue

            if (
                    current_keyword == 'INSTANCE' and
                    assembly_depth > 0 and
                    part_depth == 0):

                if active_instance != 'NONE':
                    raise PartInstanceSourceProbeError(
                        'NESTED_CANONICAL_INSTANCE_DEFINITION'
                    )

                active_instance = keyword_parameter(
                    stripped,
                    'NAME',
                )
                active_part = keyword_parameter(
                    stripped,
                    'PART',
                )
                active_position_lines = []
                positioning_open = True
                instance_depth += 1

                if (
                        active_instance == 'NONE' or
                        active_part == 'NONE'):
                    raise PartInstanceSourceProbeError(
                        'CANONICAL_INSTANCE_NAME_OR_PART_MISSING'
                    )

                continue

            if (
                    current_keyword == 'END INSTANCE' and
                    active_instance != 'NONE'):

                finalize_instance_record(
                    records,
                    active_instance,
                    active_part,
                    active_position_lines,
                )

                active_instance = 'NONE'
                active_part = 'NONE'
                active_position_lines = []
                positioning_open = False
                instance_depth -= 1
                continue

            continue

        if (
                active_instance != 'NONE' and
                positioning_open):
            active_position_lines.append(
                (
                    line_number,
                    stripped,
                )
            )

    if active_instance != 'NONE':
        raise PartInstanceSourceProbeError(
            'CANONICAL_INSTANCE_NOT_CLOSED'
        )

    if (
            part_depth != 0 or
            assembly_depth != 0 or
            instance_depth != 0):
        raise PartInstanceSourceProbeError(
            'CANONICAL_SCOPE_DEPTH_NOT_CLOSED'
        )

    return records


def validate_sequence3(value, contract_name):
    try:
        length_value = len(value)
    except Exception:
        raise PartInstanceSourceProbeError(
            contract_name +
            '_LENGTH_UNAVAILABLE'
        )

    if length_value != 3:
        raise PartInstanceSourceProbeError(
            contract_name +
            '_LENGTH_INVALID'
        )

    try:
        return (
            float(value[0]),
            float(value[1]),
            float(value[2]),
        )
    except Exception:
        raise PartInstanceSourceProbeError(
            contract_name +
            '_ITEM_CONVERSION_FAILED'
        )


def read_get_rotation(instance):
    value = instance.getRotation()

    try:
        length_value = len(value)
    except Exception:
        raise PartInstanceSourceProbeError(
            'GETROTATION_LENGTH_UNAVAILABLE'
        )

    if length_value != 3:
        raise PartInstanceSourceProbeError(
            'GETROTATION_OUTER_LENGTH_INVALID'
        )

    point = validate_sequence3(
        value[0],
        'GETROTATION_POINT',
    )
    direction = validate_sequence3(
        value[1],
        'GETROTATION_DIRECTION',
    )

    try:
        angle = float(value[2])
    except Exception:
        raise PartInstanceSourceProbeError(
            'GETROTATION_ANGLE_CONVERSION_FAILED'
        )

    return point, direction, angle


def point_on_same_axis(
        first_point,
        second_point,
        axis_direction):

    if vector_norm(axis_direction) <= TRANSFORM_TOLERANCE:
        return vector_equal(
            first_point,
            second_point,
            TRANSFORM_TOLERANCE,
        )

    offset = vector_subtract(
        first_point,
        second_point,
    )
    cross_value = vector_cross(
        offset,
        axis_direction,
    )

    return (
        vector_norm(cross_value) <=
        TRANSFORM_TOLERANCE *
        max(
            1.0,
            vector_norm(axis_direction),
        )
    )


def rotation_contract_matches(
        api_point,
        api_direction,
        api_angle,
        canonical_point,
        canonical_direction,
        canonical_angle):

    if (
            abs(api_angle) <= ANGLE_TOLERANCE and
            abs(canonical_angle) <= ANGLE_TOLERANCE):
        return True

    if abs(api_angle - canonical_angle) <= ANGLE_TOLERANCE:
        api_unit = normalize_vector(api_direction)
        canonical_unit = normalize_vector(
            canonical_direction
        )

        return (
            vector_equal(
                api_unit,
                canonical_unit,
                TRANSFORM_TOLERANCE,
            ) and
            point_on_same_axis(
                api_point,
                canonical_point,
                canonical_direction,
            )
        )

    if abs(api_angle + canonical_angle) <= ANGLE_TOLERANCE:
        api_unit = normalize_vector(api_direction)
        canonical_unit = normalize_vector(
            canonical_direction
        )

        return (
            vector_equal(
                api_unit,
                vector_scale(canonical_unit, -1.0),
                TRANSFORM_TOLERANCE,
            ) and
            point_on_same_axis(
                api_point,
                canonical_point,
                canonical_direction,
            )
        )

    return False


def deterministic_sample_indices(count):
    if count <= 0:
        return ()

    records = [0]

    if count > 2:
        records.append(count // 2)

    if count > 1:
        records.append(count - 1)

    unique = []

    for value in records:
        if value not in unique:
            unique.append(value)

    unique.sort()
    return tuple(unique)


def source_instance_state(source_model, instance_name):
    source_assembly = source_model.rootAssembly
    source_instance = source_assembly.instances[instance_name]
    part_name = str(source_instance.partName)

    set_context(
        'READ_SOURCE_INSTANCE_STATE',
        CURRENT_MODEL_LABEL,
        CURRENT_MODEL_NAME,
        str(instance_name),
        part_name,
        CURRENT_PATH,
        'PART_DEPENDENCY_EXCLUSION_SUPPRESSION_AND_API_TRANSFORM',
    )

    if str(source_instance.name) != str(instance_name):
        raise PartInstanceSourceProbeError(
            'INSTANCE_NAME_MEMBER_MISMATCH'
        )

    if part_name not in source_model.parts.keys():
        raise PartInstanceSourceProbeError(
            'INSTANCE_PART_NAME_NOT_IN_SOURCE_MODEL'
        )

    if instance_name not in source_assembly.features.keys():
        raise PartInstanceSourceProbeError(
            'INSTANCE_ASSEMBLY_FEATURE_MISSING'
        )

    source_feature = source_assembly.features[instance_name]

    if str(source_feature.name) != str(instance_name):
        raise PartInstanceSourceProbeError(
            'INSTANCE_FEATURE_NAME_MISMATCH'
        )

    dependent = bool(source_instance.dependent)
    excluded = bool(source_instance.excludedFromSimulation)
    feature_suppressed = bool(source_feature.isSuppressed())
    analysis_type = str(source_instance.analysisType)

    api_translation = validate_sequence3(
        source_instance.getTranslation(),
        'GETTRANSLATION',
    )
    api_rotation_point, api_rotation_direction, api_rotation_angle = (
        read_get_rotation(source_instance)
    )

    return {
        'instance': source_instance,
        'feature': source_feature,
        'part_name': part_name,
        'dependent': dependent,
        'excluded': excluded,
        'feature_suppressed': feature_suppressed,
        'analysis_type': analysis_type,
        'api_translation': api_translation,
        'api_rotation_point': api_rotation_point,
        'api_rotation_direction': api_rotation_direction,
        'api_rotation_angle': api_rotation_angle,
    }


def validate_instance_node_transform_values(
        source_part,
        source_instance,
        translation,
        rotation_point,
        rotation_direction,
        rotation_angle,
        inactive_state,
        contract_label,
        fail_closed):

    part_node_count = len(source_part.nodes)
    instance_node_count = len(source_instance.nodes)

    result = {
        'sample_mode': 'NOT_EVALUATED',
        'sample_count': 0,
        'max_coordinate_error': 0.0,
        'contract_pass': True,
        'failure_reason': 'NONE',
    }

    if part_node_count <= 0:
        result['sample_mode'] = 'PART_HAS_NO_NODES'
        return result

    if instance_node_count <= 0:
        if inactive_state:
            result['sample_mode'] = (
                'INACTIVE_INSTANCE_HAS_NO_ACCESSIBLE_NODES'
            )
            return result

        result['sample_mode'] = (
            'ACTIVE_INSTANCE_HAS_NO_ACCESSIBLE_NODES'
        )
        result['contract_pass'] = False
        result['failure_reason'] = (
            contract_label +
            '_ACTIVE_INSTANCE_HAS_NO_NODES'
        )

        if fail_closed:
            raise PartInstanceSourceProbeError(
                result['failure_reason']
            )

        return result

    if part_node_count != instance_node_count:
        result['sample_mode'] = (
            'PART_INSTANCE_NODE_COUNT_NOT_COMPARABLE'
        )
        result['contract_pass'] = False
        result['failure_reason'] = (
            contract_label +
            '_PART_INSTANCE_NODE_COUNT_MISMATCH'
        )

        if fail_closed:
            raise PartInstanceSourceProbeError(
                result['failure_reason']
            )

        return result

    sample_indices = deterministic_sample_indices(
        part_node_count
    )
    maximum_error = 0.0

    for index in sample_indices:
        part_node = source_part.nodes[index]
        instance_node = source_instance.nodes[index]

        if int(part_node.label) != int(instance_node.label):
            result['sample_mode'] = (
                'SAMPLE_NODE_LABEL_MISMATCH'
            )
            result['contract_pass'] = False
            result['failure_reason'] = (
                contract_label +
                '_SAMPLE_NODE_LABEL_MISMATCH'
            )

            if fail_closed:
                raise PartInstanceSourceProbeError(
                    result['failure_reason']
                )

            return result

        local_coordinates = validate_sequence3(
            part_node.coordinates,
            contract_label +
            '_PART_NODE_COORDINATES',
        )
        actual_coordinates = validate_sequence3(
            instance_node.coordinates,
            contract_label +
            '_INSTANCE_NODE_COORDINATES',
        )
        predicted_coordinates = apply_instance_transform(
            local_coordinates,
            translation,
            rotation_point,
            rotation_direction,
            rotation_angle,
        )

        coordinate_error = vector_norm(
            vector_subtract(
                actual_coordinates,
                predicted_coordinates,
            )
        )

        if coordinate_error > maximum_error:
            maximum_error = coordinate_error

        if coordinate_error > COORDINATE_TOLERANCE:
            result['sample_mode'] = (
                'NODE_COORDINATE_CLOSURE_FAILED'
            )
            result['sample_count'] = len(
                sample_indices
            )
            result['max_coordinate_error'] = (
                maximum_error
            )
            result['contract_pass'] = False
            result['failure_reason'] = (
                contract_label +
                '_NODE_COORDINATE_CLOSURE_FAILED'
            )

            if fail_closed:
                raise PartInstanceSourceProbeError(
                    result['failure_reason']
                )

            return result

    result['sample_mode'] = 'NODE'
    result['sample_count'] = len(sample_indices)
    result['max_coordinate_error'] = maximum_error
    return result


def instance_semantic_record(
        source_model,
        instance_name,
        canonical_record,
        print_record):

    state = source_instance_state(
        source_model,
        instance_name,
    )
    exported = canonical_record is not None
    inactive_state = (
        state['excluded'] or
        state['feature_suppressed']
    )

    if (
            not inactive_state and
            not exported):
        raise PartInstanceSourceProbeError(
            'ACTIVE_INSTANCE_MISSING_FROM_CANONICAL_BLUEPRINT'
        )

    api_node_validation = (
        validate_instance_node_transform_values(
            source_model.parts[state['part_name']],
            state['instance'],
            state['api_translation'],
            state['api_rotation_point'],
            state['api_rotation_direction'],
            state['api_rotation_angle'],
            inactive_state,
            'API_TRANSFORM',
            False,
        )
    )

    translation_match = True
    rotation_match = True
    position_line_count = -1
    canonical_node_validation = {
        'sample_mode': 'NOT_EXPORTED',
        'sample_count': 0,
        'max_coordinate_error': 0.0,
        'contract_pass': True,
        'failure_reason': 'NONE',
    }

    if exported:
        if state['part_name'] != canonical_record['part_name']:
            raise PartInstanceSourceProbeError(
                'INSTANCE_PART_NAME_CANONICAL_MISMATCH'
            )

        translation_match = vector_equal(
            state['api_translation'],
            canonical_record['translation'],
            TRANSFORM_TOLERANCE,
        )
        rotation_match = rotation_contract_matches(
            state['api_rotation_point'],
            state['api_rotation_direction'],
            state['api_rotation_angle'],
            canonical_record['rotation_point'],
            canonical_record['rotation_direction'],
            canonical_record['rotation_angle'],
        )
        position_line_count = canonical_record[
            'position_line_count'
        ]

        canonical_node_validation = (
            validate_instance_node_transform_values(
                source_model.parts[state['part_name']],
                state['instance'],
                canonical_record['translation'],
                canonical_record['rotation_point'],
                canonical_record['rotation_direction'],
                canonical_record['rotation_angle'],
                inactive_state,
                'CANONICAL_TRANSFORM',
                True,
            )
        )

    record = (
        str(instance_name),
        state['part_name'],
        state['dependent'],
        state['excluded'],
        state['feature_suppressed'],
        state['analysis_type'],
        exported,
        state['api_translation'],
        state['api_rotation_point'],
        state['api_rotation_direction'],
        state['api_rotation_angle'],
        position_line_count,
        api_node_validation['sample_mode'],
        api_node_validation['sample_count'],
        api_node_validation['max_coordinate_error'],
        api_node_validation['contract_pass'],
        api_node_validation['failure_reason'],
        canonical_node_validation['sample_mode'],
        canonical_node_validation['sample_count'],
        canonical_node_validation['max_coordinate_error'],
        canonical_node_validation['contract_pass'],
        canonical_node_validation['failure_reason'],
        translation_match,
        rotation_match,
    )

    if print_record:
        print('PARTINSTANCE_RECORD_BEGIN')
        print('INSTANCE_NAME=%s' % instance_name)
        print('PART_NAME=%s' % state['part_name'])
        print('DEPENDENT=%s' % yes_no(state['dependent']))
        print(
            'EXCLUDED_FROM_SIMULATION=%s' %
            yes_no(state['excluded'])
        )
        print(
            'ASSEMBLY_FEATURE_SUPPRESSED=%s' %
            yes_no(state['feature_suppressed'])
        )
        print('CANONICAL_EXPORTED=%s' % yes_no(exported))
        print('ANALYSIS_TYPE=%s' % state['analysis_type'])
        print(
            'ACTIVE_INSTANCE_POSITION_SOURCE=%s' % (
                'CANONICAL_INSTANCE_BLUEPRINT'
                if exported
                else
                'NOT_IN_PARAMETRIC_CORE_SCOPE'
            )
        )
        print(
            'API_TRANSLATION=%s' %
            vector_text(state['api_translation'])
        )
        print(
            'API_ROTATION=%s' %
            rotation_text(
                state['api_rotation_point'],
                state['api_rotation_direction'],
                state['api_rotation_angle'],
            )
        )
        print(
            'API_NODE_VALIDATION_MODE=%s' %
            api_node_validation['sample_mode']
        )
        print(
            'API_NODE_VALIDATION_SAMPLE_COUNT=%d' %
            api_node_validation['sample_count']
        )
        print(
            'API_NODE_VALIDATION_MAX_COORDINATE_ERROR=%.17g' %
            api_node_validation['max_coordinate_error']
        )
        print(
            'API_NODE_VALIDATION_CONTRACT=%s' %
            (
                'PASS'
                if api_node_validation['contract_pass']
                else
                'DIAGNOSTIC_NON_EQUIVALENT'
            )
        )
        print(
            'API_NODE_VALIDATION_FAILURE_REASON=%s' %
            api_node_validation['failure_reason']
        )

        if exported:
            print(
                'CANONICAL_POSITION_LINE_COUNT=%d' %
                position_line_count
            )
            print(
                'CANONICAL_TRANSLATION=%s|API_MATCH=%s' % (
                    vector_text(
                        canonical_record['translation']
                    ),
                    yes_no(translation_match),
                )
            )
            print(
                'CANONICAL_ROTATION=%s|API_MATCH=%s' % (
                    rotation_text(
                        canonical_record['rotation_point'],
                        canonical_record[
                            'rotation_direction'
                        ],
                        canonical_record['rotation_angle'],
                    ),
                    yes_no(rotation_match),
                )
            )
            print(
                'CANONICAL_NODE_VALIDATION_MODE=%s' %
                canonical_node_validation['sample_mode']
            )
            print(
                'CANONICAL_NODE_VALIDATION_SAMPLE_COUNT=%d' %
                canonical_node_validation['sample_count']
            )
            print(
                'CANONICAL_NODE_VALIDATION_MAX_COORDINATE_ERROR=%.17g' %
                canonical_node_validation[
                    'max_coordinate_error'
                ]
            )
            print(
                'CANONICAL_NODE_VALIDATION_CONTRACT=%s' %
                (
                    'PASS'
                    if canonical_node_validation[
                        'contract_pass'
                    ]
                    else
                    'FAIL'
                )
            )
        else:
            print(
                'CANONICAL_ROLE=INACTIVE_HISTORY_NOT_IN_'
                'PARAMETRIC_CORE_SCOPE'
            )

        print('PARTINSTANCE_RECORD_END')

    return record


def branch_instance_contract(label, model_name, canonical_path):
    set_context(
        'VALIDATE_BRANCH_INSTANCE_CONTRACT',
        label,
        model_name,
        'NONE',
        'NONE',
        canonical_path,
        'CANONICAL_ACTIVE_BLUEPRINT_AND_API_DIAGNOSTICS',
    )

    source_model = mdb.models[model_name]
    canonical_records = parse_canonical_instance_contracts(
        canonical_path
    )
    source_names = sorted_keys(
        source_model.rootAssembly.instances
    )
    canonical_names = list(canonical_records.keys())
    canonical_names.sort()
    canonical_names = tuple(canonical_names)

    source_name_set = set(source_names)
    canonical_name_set = set(canonical_names)
    canonical_subset = canonical_name_set.issubset(
        source_name_set
    )

    print('PARTINSTANCE_BRANCH_BEGIN')
    print('MODEL_LABEL=%s' % label)
    print('MODEL_NAME=%s' % model_name)
    print('CANONICAL_INPUT_PATH=%s' % canonical_path)
    print('SOURCE_INSTANCE_COUNT=%d' % len(source_names))
    print(
        'CANONICAL_ACTIVE_BLUEPRINT_INSTANCE_COUNT=%d' %
        len(canonical_names)
    )
    print(
        'EXPECTED_SOURCE_INSTANCE_COUNT=%d' %
        EXPECTED_INSTANCE_COUNT
    )
    print(
        'CANONICAL_INSTANCE_NAMES_SUBSET_OF_SOURCE=%s' %
        yes_no(canonical_subset)
    )
    print(
        'CANONICAL_EXHAUSTIVE_REPOSITORY_LIST_REQUIRED=NO'
    )
    print(
        'T120_INSTANCE_CONTRACT_REUSED_FROM_REV2_LOG=YES'
    )
    print(
        'T120_INSTANCE_RERUN_REQUIRED=NO'
    )
    print(
        'T360_INSTANCE_CONTRACT_AUDITED_IN_THIS_RUN=YES'
    )
    print(
        'PART_DIMENSIONALITY_MEMBER_REQUIRED=NO'
    )
    print(
        'PART_TYPE_MEMBER_REQUIRED=NO'
    )
    print(
        'GENERATOR_EXPRESSIONS_ALLOWED=NO'
    )
    print(
        'T360_INSTANCE_CONTRACT_EXECUTION_PRIORITY=BEFORE_PART_AUDIT'
    )

    if (
            len(source_names) != EXPECTED_INSTANCE_COUNT or
            not canonical_subset):
        raise PartInstanceSourceProbeError(
            'BRANCH_INSTANCE_INVENTORY_CONTRACT_FAILED'
        )

    records = []
    active_count = 0
    excluded_only_count = 0
    suppressed_only_count = 0
    excluded_and_suppressed_count = 0
    exported_count = 0
    dependent_count = 0
    independent_count = 0
    api_diagnostic_non_equivalent_count = 0
    maximum_api_error = 0.0
    maximum_canonical_error = 0.0

    for instance_name in source_names:
        canonical_record = None

        if instance_name in canonical_records:
            canonical_record = canonical_records[instance_name]

        record = instance_semantic_record(
            source_model,
            instance_name,
            canonical_record,
            True,
        )
        records.append(record)

        if record[2]:
            dependent_count += 1
        else:
            independent_count += 1

        excluded = record[3]
        suppressed = record[4]

        if excluded and suppressed:
            excluded_and_suppressed_count += 1
        elif excluded:
            excluded_only_count += 1
        elif suppressed:
            suppressed_only_count += 1
        else:
            active_count += 1

        if record[6]:
            exported_count += 1

        if not record[15]:
            api_diagnostic_non_equivalent_count += 1

        if record[14] > maximum_api_error:
            maximum_api_error = record[14]

        if record[19] > maximum_canonical_error:
            maximum_canonical_error = record[19]

    active_blueprint_match = (
        active_count == exported_count and
        exported_count == len(canonical_names)
    )

    print(
        'DEPENDENT_INSTANCE_COUNT=%d' %
        dependent_count
    )
    print(
        'INDEPENDENT_INSTANCE_COUNT=%d' %
        independent_count
    )
    print(
        'ACTIVE_UNEXCLUDED_UNSUPPRESSED_INSTANCE_COUNT=%d' %
        active_count
    )
    print(
        'EXCLUDED_ONLY_INSTANCE_COUNT=%d' %
        excluded_only_count
    )
    print(
        'SUPPRESSED_ONLY_INSTANCE_COUNT=%d' %
        suppressed_only_count
    )
    print(
        'EXCLUDED_AND_SUPPRESSED_INSTANCE_COUNT=%d' %
        excluded_and_suppressed_count
    )
    print(
        'CANONICAL_ACTIVE_BLUEPRINT_CROSSCHECKED_COUNT=%d' %
        exported_count
    )
    print(
        'CANONICAL_NAMES_EQUAL_ACTIVE_SOURCE_NAMES=%s' %
        yes_no(active_blueprint_match)
    )
    print(
        'API_TRANSFORM_DIAGNOSTIC_NON_EQUIVALENT_COUNT=%d' %
        api_diagnostic_non_equivalent_count
    )
    print(
        'BRANCH_MAX_API_DIAGNOSTIC_NODE_ERROR=%.17g' %
        maximum_api_error
    )
    print(
        'BRANCH_MAX_CANONICAL_NODE_COORDINATE_ERROR=%.17g' %
        maximum_canonical_error
    )

    if not active_blueprint_match:
        raise PartInstanceSourceProbeError(
            'CANONICAL_ACTIVE_BLUEPRINT_MEMBERSHIP_FAILED'
        )

    print(
        'ACTIVE_INSTANCE_RECONSTRUCTION_SOURCE='
        'LOCKED_CANONICAL_INPUT_INSTANCE_BLUEPRINT'
    )
    print(
        'INACTIVE_HISTORY_INSTANCE_SCOPE='
        'EXCLUDED_FROM_FIRST_PARAMETRIC_CORE_BUILD'
    )
    print(
        'API_TRANSFORM_ROLE='
        'DIAGNOSTIC_ONLY_NOT_BUILD_AUTHORITY'
    )
    print('PARTINSTANCE_BRANCH_CONTRACT=PASS')
    print('PARTINSTANCE_BRANCH_END')

    return tuple(records)


def element_type_counts(part):
    counts = {}

    for element in part.elements:
        element_type = str(element.type)

        if element_type not in counts:
            counts[element_type] = 0

        counts[element_type] += 1

    keys = list(counts.keys())
    keys.sort()

    return tuple([
        (
            key,
            counts[key],
        )
        for key in keys
    ])


def section_assignment_signature(part):
    records = []
    index = 0

    for assignment in part.sectionAssignments:
        records.append(
            (
                index,
                str(assignment.sectionName),
                bool(assignment.suppressed),
            )
        )
        index += 1

    return tuple(records)


def part_feature_signature(part):
    records = []

    for name in sorted_keys(part.features):
        feature = part.features[name]
        records.append(
            (
                str(name),
                bool(feature.isSuppressed()),
            )
        )

    return tuple(records)


def coordinate3(value, label):
    try:
        return (
            float(value[0]),
            float(value[1]),
            float(value[2]),
        )
    except Exception:
        raise PartInstanceSourceProbeError(
            label +
            '_COORDINATE_CONVERSION_FAILED'
        )


def part_bbox(part):
    points = []

    if len(part.nodes) > 0:
        for node in part.nodes:
            points.append(
                coordinate3(
                    node.coordinates,
                    'PART_NODE',
                )
            )
    elif len(part.vertices) > 0:
        for vertex in part.vertices:
            point_on = vertex.pointOn

            if len(point_on) <= 0:
                continue

            points.append(
                coordinate3(
                    point_on[0],
                    'PART_VERTEX',
                )
            )

    if len(points) <= 0:
        return (
            'UNAVAILABLE',
            (0.0, 0.0, 0.0),
            (0.0, 0.0, 0.0),
            (0.0, 0.0, 0.0),
        )

    low = [
        points[0][0],
        points[0][1],
        points[0][2],
    ]
    high = [
        points[0][0],
        points[0][1],
        points[0][2],
    ]

    for point in points[1:]:
        index = 0

        while index < 3:
            if point[index] < low[index]:
                low[index] = point[index]

            if point[index] > high[index]:
                high[index] = point[index]

            index += 1

    spans = (
        high[0] - low[0],
        high[1] - low[1],
        high[2] - low[2],
    )

    return (
        'AVAILABLE',
        tuple(low),
        tuple(high),
        spans,
    )


def sorted_span_signature(spans):
    values = [
        abs(float(spans[0])),
        abs(float(spans[1])),
        abs(float(spans[2])),
    ]
    values.sort()

    return tuple(values)


def topology_factory_family(part):
    cell_count = len(part.cells)
    face_count = len(part.faces)
    edge_count = len(part.edges)
    vertex_count = len(part.vertices)

    if cell_count > 0:
        if (
                cell_count == 1 and
                face_count <= 6 and
                edge_count <= 12):
            return 'SOLID_PRISM_SIMPLE_FACTORY'

        if cell_count > 1:
            return 'SOLID_PARTITIONED_CORE_FACTORY'

        return 'SOLID_COMPLEX_CUSTOM_FACTORY'

    if face_count > 0:
        if (
                face_count == 1 and
                edge_count == 4 and
                vertex_count == 4):
            return 'SHELL_RECTANGULAR_PLATE_FACTORY'

        if (
                face_count == 1 and
                edge_count > 4):
            return 'SHELL_PERFORATED_OR_PROFILED_PLATE_FACTORY'

        if face_count > 1:
            return 'SHELL_PARTITIONED_OR_MULTIFACE_PLATE_FACTORY'

        return 'SHELL_COMPLEX_CUSTOM_FACTORY'

    if edge_count > 0:
        return 'WIRE_OR_LINE_MEMBER_FACTORY'

    return 'DATUM_OR_EMPTY_PART_REVIEW'


def derived_geometric_space(part):
    if len(part.cells) > 0:
        return 'THREE_D_SOLID_GEOMETRY'

    if len(part.faces) > 0:
        return 'TWO_D_SURFACE_GEOMETRY'

    if len(part.edges) > 0:
        return 'ONE_D_WIRE_GEOMETRY'

    if len(part.vertices) > 0:
        return 'ZERO_D_POINT_GEOMETRY'

    element_types = tuple([
        value[0]
        for value in element_type_counts(part)
    ])

    for element_type in element_types:
        upper = element_type.upper()

        if (
                upper.startswith('C3D') or
                upper.startswith('DC3D') or
                upper.startswith('AC3D') or
                upper.startswith('EC3D')):
            return 'THREE_D_ORPHAN_MESH'

    for element_type in element_types:
        upper = element_type.upper()

        if (
                upper.startswith('S') or
                upper.startswith('M3D') or
                upper.startswith('R3D')):
            return 'TWO_D_ORPHAN_MESH'

    for element_type in element_types:
        upper = element_type.upper()

        if (
                upper.startswith('B') or
                upper.startswith('T3D') or
                upper.startswith('CONN') or
                upper.startswith('SPRING') or
                upper.startswith('DASHPOT')):
            return 'ONE_D_ORPHAN_MESH'

    if len(part.nodes) > 0 or len(part.elements) > 0:
        return 'ORPHAN_MESH_SPACE_UNCLASSIFIED'

    return 'EMPTY_OR_DATUM_ONLY'


def derived_analysis_representation(part):
    element_types = tuple([
        value[0]
        for value in element_type_counts(part)
    ])

    solid_count = 0
    shell_count = 0
    wire_count = 0
    other_count = 0

    for element_type in element_types:
        upper = element_type.upper()

        if (
                upper.startswith('C3D') or
                upper.startswith('DC3D') or
                upper.startswith('AC3D') or
                upper.startswith('EC3D')):
            solid_count += 1
        elif (
                upper.startswith('S') or
                upper.startswith('M3D') or
                upper.startswith('R3D')):
            shell_count += 1
        elif (
                upper.startswith('B') or
                upper.startswith('T3D') or
                upper.startswith('CONN') or
                upper.startswith('SPRING') or
                upper.startswith('DASHPOT')):
            wire_count += 1
        else:
            other_count += 1

    nonzero_categories = 0

    for value in (
            solid_count,
            shell_count,
            wire_count,
            other_count):
        if value > 0:
            nonzero_categories += 1

    if nonzero_categories > 1:
        return 'MIXED_ELEMENT_REPRESENTATION'

    if solid_count > 0:
        return 'SOLID_ELEMENT_REPRESENTATION'

    if shell_count > 0:
        return 'SHELL_MEMBRANE_OR_RIGID_SURFACE_REPRESENTATION'

    if wire_count > 0:
        return 'WIRE_BEAM_TRUSS_OR_CONNECTOR_REPRESENTATION'

    if other_count > 0:
        return 'OTHER_ELEMENT_REPRESENTATION'

    if len(part.cells) > 0:
        return 'UNMESHED_SOLID_GEOMETRY'

    if len(part.faces) > 0:
        return 'UNMESHED_SURFACE_GEOMETRY'

    if len(part.edges) > 0:
        return 'UNMESHED_WIRE_GEOMETRY'

    return 'EMPTY_OR_DATUM_ONLY'


def broad_shape_signature(part):
    bbox_status, low, high, spans = part_bbox(part)
    sorted_spans = sorted_span_signature(spans)

    nonzero_count = 0

    for value in sorted_spans:
        if value > 1.0e-8:
            nonzero_count += 1

    return (
        topology_factory_family(part),
        derived_geometric_space(part),
        derived_analysis_representation(part),
        len(part.cells),
        len(part.faces),
        len(part.edges),
        len(part.vertices),
        nonzero_count,
        len(part.sectionAssignments),
        tuple([
            value[0]
            for value in element_type_counts(part)
        ]),
    )


def part_usage_records(model):
    usage = {}

    for part_name in sorted_keys(model.parts):
        usage[part_name] = {
            'all_instances': [],
            'active_instances': [],
            'excluded_only_instances': [],
            'suppressed_only_instances': [],
            'excluded_and_suppressed_instances': [],
        }

    assembly = model.rootAssembly

    for instance_name in sorted_keys(assembly.instances):
        instance = assembly.instances[instance_name]
        part_name = str(instance.partName)

        if part_name not in usage:
            raise PartInstanceSourceProbeError(
                'INSTANCE_PART_NOT_FOUND_IN_PART_USAGE_MAP'
            )

        excluded = bool(instance.excludedFromSimulation)
        suppressed = bool(
            assembly.features[
                instance_name].isSuppressed()
        )

        usage[part_name]['all_instances'].append(
            str(instance_name)
        )

        if excluded and suppressed:
            usage[part_name][
                'excluded_and_suppressed_instances'
            ].append(str(instance_name))
        elif excluded:
            usage[part_name][
                'excluded_only_instances'
            ].append(str(instance_name))
        elif suppressed:
            usage[part_name][
                'suppressed_only_instances'
            ].append(str(instance_name))
        else:
            usage[part_name][
                'active_instances'
            ].append(str(instance_name))

    return usage


def part_usage_class(record):
    if len(record['active_instances']) > 0:
        return 'RETAIN_REQUIRED_ACTIVE'

    if len(record['all_instances']) > 0:
        return 'REVIEW_INACTIVE_REFERENCED'

    return 'SAFE_DELETE_CANDIDATE_UNINSTANCED'


def part_record(model, part_name, usage_record):
    part = model.parts[part_name]
    bbox_status, low, high, spans = part_bbox(part)
    family = topology_factory_family(part)
    usage_class = part_usage_class(usage_record)
    sections = section_assignment_signature(part)
    feature_signature = part_feature_signature(part)
    element_counts = element_type_counts(part)

    return (
        str(part_name),
        usage_class,
        family,
        derived_geometric_space(part),
        derived_analysis_representation(part),
        len(part.cells),
        len(part.faces),
        len(part.edges),
        len(part.vertices),
        len(part.nodes),
        len(part.elements),
        len(part.sets),
        len(part.surfaces),
        len(part.sectionAssignments),
        len(part.features),
        sum([
            1
            for value in feature_signature
            if value[1]
        ]),
        bbox_status,
        low,
        high,
        spans,
        element_counts,
        sections,
        tuple(usage_record['all_instances']),
        tuple(usage_record['active_instances']),
        tuple(usage_record['excluded_only_instances']),
        tuple(usage_record['suppressed_only_instances']),
        tuple(
            usage_record[
                'excluded_and_suppressed_instances'
            ]
        ),
        broad_shape_signature(part),
    )


def print_part_record(record):
    print('PART_USAGE_RECORD_BEGIN')
    print('PART_NAME=%s' % record[0])
    print('PART_USAGE_CLASS=%s' % record[1])
    print('FACTORY_FAMILY_CANDIDATE=%s' % record[2])
    print('DERIVED_GEOMETRIC_SPACE=%s' % record[3])
    print('DERIVED_ANALYSIS_REPRESENTATION=%s' % record[4])
    print('CELL_COUNT=%d' % record[5])
    print('FACE_COUNT=%d' % record[6])
    print('EDGE_COUNT=%d' % record[7])
    print('VERTEX_COUNT=%d' % record[8])
    print('NODE_COUNT=%d' % record[9])
    print('ELEMENT_COUNT=%d' % record[10])
    print('PART_SET_COUNT=%d' % record[11])
    print('PART_SURFACE_COUNT=%d' % record[12])
    print('SECTION_ASSIGNMENT_COUNT=%d' % record[13])
    print('FEATURE_COUNT=%d' % record[14])
    print('SUPPRESSED_FEATURE_COUNT=%d' % record[15])
    print('BBOX_STATUS=%s' % record[16])
    print('BBOX_LOW=%s' % vector_text(record[17]))
    print('BBOX_HIGH=%s' % vector_text(record[18]))
    print('BBOX_SPANS=%s' % vector_text(record[19]))
    print(
        'ELEMENT_TYPE_COUNTS=%s' % (
            ';'.join([
                '%s:%d' % (
                    value[0],
                    value[1],
                )
                for value in record[20]
            ])
            if len(record[20]) > 0
            else 'NONE'
        )
    )
    print(
        'SECTION_ASSIGNMENTS=%s' % (
            ';'.join([
                '%d:%s:%s' % (
                    value[0],
                    value[1],
                    yes_no(value[2]),
                )
                for value in record[21]
            ])
            if len(record[21]) > 0
            else 'NONE'
        )
    )
    print(
        'ALL_INSTANCE_NAMES=%s' % (
            ';'.join(record[22])
            if len(record[22]) > 0
            else 'NONE'
        )
    )
    print(
        'ACTIVE_INSTANCE_NAMES=%s' % (
            ';'.join(record[23])
            if len(record[23]) > 0
            else 'NONE'
        )
    )
    print(
        'EXCLUDED_ONLY_INSTANCE_NAMES=%s' % (
            ';'.join(record[24])
            if len(record[24]) > 0
            else 'NONE'
        )
    )
    print(
        'SUPPRESSED_ONLY_INSTANCE_NAMES=%s' % (
            ';'.join(record[25])
            if len(record[25]) > 0
            else 'NONE'
        )
    )
    print(
        'EXCLUDED_AND_SUPPRESSED_INSTANCE_NAMES=%s' % (
            ';'.join(record[26])
            if len(record[26]) > 0
            else 'NONE'
        )
    )
    print('PART_USAGE_RECORD_END')


def branch_part_usage_and_factory_audit(
        label,
        model_name):

    set_context(
        'PART_USAGE_FACTORY_AUDIT',
        label,
        model_name,
        'NONE',
        'NONE',
        'NONE',
        'ALL_PARTS',
    )

    model = mdb.models[model_name]
    usage = part_usage_records(model)
    records = []

    print('PART_USAGE_FACTORY_BRANCH_BEGIN')
    print('MODEL_LABEL=%s' % label)
    print('MODEL_NAME=%s' % model_name)
    print('SOURCE_PART_COUNT=%d' % len(model.parts))

    for part_name in sorted_keys(model.parts):
        record = part_record(
            model,
            part_name,
            usage[part_name],
        )
        records.append(record)
        print_part_record(record)

    active_parts = tuple([
        record[0]
        for record in records
        if record[1] == 'RETAIN_REQUIRED_ACTIVE'
    ])
    inactive_parts = tuple([
        record[0]
        for record in records
        if record[1] == 'REVIEW_INACTIVE_REFERENCED'
    ])
    orphan_parts = tuple([
        record[0]
        for record in records
        if record[1] ==
        'SAFE_DELETE_CANDIDATE_UNINSTANCED'
    ])

    family_map = {}

    for record in records:
        if record[1] != 'RETAIN_REQUIRED_ACTIVE':
            continue

        family = record[2]

        if family not in family_map:
            family_map[family] = []

        family_map[family].append(record[0])

    print(
        'RETAIN_REQUIRED_ACTIVE_PART_COUNT=%d' %
        len(active_parts)
    )
    print(
        'RETAIN_REQUIRED_ACTIVE_PART_NAMES=%s' % (
            ';'.join(active_parts)
            if len(active_parts) > 0
            else 'NONE'
        )
    )
    print(
        'REVIEW_INACTIVE_REFERENCED_PART_COUNT=%d' %
        len(inactive_parts)
    )
    print(
        'REVIEW_INACTIVE_REFERENCED_PART_NAMES=%s' % (
            ';'.join(inactive_parts)
            if len(inactive_parts) > 0
            else 'NONE'
        )
    )
    print(
        'SAFE_DELETE_CANDIDATE_UNINSTANCED_PART_COUNT=%d' %
        len(orphan_parts)
    )
    print(
        'SAFE_DELETE_CANDIDATE_UNINSTANCED_PART_NAMES=%s' % (
            ';'.join(orphan_parts)
            if len(orphan_parts) > 0
            else 'NONE'
        )
    )

    family_names = list(family_map.keys())
    family_names.sort()

    print(
        'ACTIVE_FACTORY_FAMILY_COUNT=%d' %
        len(family_names)
    )

    for family in family_names:
        values = family_map[family]
        values.sort()
        print(
            'ACTIVE_FACTORY_FAMILY=%s|PART_COUNT=%d|PARTS=%s' % (
                family,
                len(values),
                ';'.join(values),
            )
        )

    print('PART_USAGE_FACTORY_BRANCH_CONTRACT=PASS')
    print('PART_USAGE_FACTORY_BRANCH_END')

    return tuple(records)


def records_by_name(records):
    mapping = {}

    for record in records:
        mapping[record[0]] = record

    return mapping


def cross_branch_part_plan(
        t120_records,
        t360_records):

    t120_map = records_by_name(t120_records)
    t360_map = records_by_name(t360_records)
    all_names = set(t120_map.keys())
    all_names.update(t360_map.keys())
    all_names = list(all_names)
    all_names.sort()

    retain = []
    review = []
    safe_delete = []
    topology_drift = []
    family_map = {}

    print('CROSS_BRANCH_PART_PLAN_BEGIN')

    for name in all_names:
        t120_record = t120_map.get(name)
        t360_record = t360_map.get(name)

        t120_class = (
            t120_record[1]
            if t120_record is not None
            else 'ABSENT'
        )
        t360_class = (
            t360_record[1]
            if t360_record is not None
            else 'ABSENT'
        )
        t120_family = (
            t120_record[2]
            if t120_record is not None
            else 'ABSENT'
        )
        t360_family = (
            t360_record[2]
            if t360_record is not None
            else 'ABSENT'
        )

        if (
                t120_class == 'RETAIN_REQUIRED_ACTIVE' or
                t360_class == 'RETAIN_REQUIRED_ACTIVE'):
            decision = 'RETAIN_REQUIRED'
            retain.append(name)

            family = (
                t120_family
                if t120_family != 'ABSENT'
                else t360_family
            )

            if family not in family_map:
                family_map[family] = []

            family_map[family].append(name)

        elif (
                t120_class ==
                'SAFE_DELETE_CANDIDATE_UNINSTANCED' and
                t360_class ==
                'SAFE_DELETE_CANDIDATE_UNINSTANCED'):
            decision = 'SAFE_DELETE_CANDIDATE_BOTH_BRANCHES'
            safe_delete.append(name)
        else:
            decision = 'REVIEW_INACTIVE_OR_BRANCH_SPECIFIC'
            review.append(name)

        topology_match = True

        if (
                t120_record is not None and
                t360_record is not None):
            topology_match = (
                t120_record[27] ==
                t360_record[27]
            )

            if not topology_match:
                topology_drift.append(name)

        print(
            'CROSS_BRANCH_PART=%s|'
            'T120_CLASS=%s|T360_CLASS=%s|'
            'T120_FAMILY=%s|T360_FAMILY=%s|'
            'TOPOLOGY_SIGNATURE_MATCH=%s|'
            'DECISION=%s' % (
                name,
                t120_class,
                t360_class,
                t120_family,
                t360_family,
                yes_no(topology_match),
                decision,
            )
        )

    print(
        'PARAMETRIC_CORE_PART_COUNT=%d' %
        len(retain)
    )
    print(
        'PARAMETRIC_CORE_PART_NAMES=%s' % (
            ';'.join(retain)
            if len(retain) > 0
            else 'NONE'
        )
    )
    print(
        'REVIEW_INACTIVE_OR_BRANCH_SPECIFIC_PART_COUNT=%d' %
        len(review)
    )
    print(
        'REVIEW_INACTIVE_OR_BRANCH_SPECIFIC_PART_NAMES=%s' % (
            ';'.join(review)
            if len(review) > 0
            else 'NONE'
        )
    )
    print(
        'SAFE_DELETE_CANDIDATE_BOTH_BRANCHES_COUNT=%d' %
        len(safe_delete)
    )
    print(
        'SAFE_DELETE_CANDIDATE_BOTH_BRANCHES_NAMES=%s' % (
            ';'.join(safe_delete)
            if len(safe_delete) > 0
            else 'NONE'
        )
    )
    print(
        'CROSS_BRANCH_TOPOLOGY_DRIFT_PART_COUNT=%d' %
        len(topology_drift)
    )
    print(
        'CROSS_BRANCH_TOPOLOGY_DRIFT_PART_NAMES=%s' % (
            ';'.join(topology_drift)
            if len(topology_drift) > 0
            else 'NONE'
        )
    )

    family_names = list(family_map.keys())
    family_names.sort()

    print(
        'PARAMETRIC_FACTORY_FAMILY_COUNT=%d' %
        len(family_names)
    )

    for family in family_names:
        values = family_map[family]
        values.sort()
        print(
            'PARAMETRIC_FACTORY_FAMILY=%s|'
            'PART_COUNT=%d|PARTS=%s' % (
                family,
                len(values),
                ';'.join(values),
            )
        )

    print(
        'SOURCE_MODEL_PART_DELETION_EXECUTED=NO'
    )
    print(
        'SAFE_DELETE_LABEL_MEANS='
        'UNINSTANCED_IN_BOTH_SOURCE_MODELS_ONLY'
    )
    print(
        'PARAMETRIC_REBUILD_SCOPE='
        'RETAIN_REQUIRED_PARTS_ONLY_PLUS_EXPLICIT_REVIEW_ITEMS'
    )
    print('CROSS_BRANCH_PART_PLAN=PASS')
    print('CROSS_BRANCH_PART_PLAN_END')

    return {
        'retain':
            tuple(retain),
        'review':
            tuple(review),
        'safe_delete':
            tuple(safe_delete),
        'topology_drift':
            tuple(topology_drift),
        'family_count':
            len(family_names),
    }



def source_snapshot():
    records = []

    for (
            label,
            model_name,
            canonical_path,
            expected_size,
            expected_hash,
            ) in MODEL_SPECS:

        model = mdb.models[model_name]
        instance_records = []

        for instance_name in sorted_keys(
                model.rootAssembly.instances):

            instance = (
                model.rootAssembly.instances[
                    instance_name
                ]
            )
            translation = validate_sequence3(
                instance.getTranslation(),
                'SNAPSHOT_GETTRANSLATION',
            )
            (
                rotation_point,
                rotation_direction,
                rotation_angle,
            ) = read_get_rotation(instance)

            instance_records.append(
                (
                    str(instance_name),
                    str(instance.partName),
                    bool(instance.dependent),
                    bool(
                        instance.excludedFromSimulation
                    ),
                    str(instance.analysisType),
                    bool(
                        model.rootAssembly.features[
                            instance_name].isSuppressed()),
                    translation,
                    rotation_point,
                    rotation_direction,
                    rotation_angle,
                    len(instance.nodes),
                    len(instance.elements),
                )
            )

        canonical_signature = file_signature(
            canonical_path
        )

        records.append(
            (
                label,
                model_name,
                keyword_snapshot(model),
                tuple(instance_records),
                canonical_signature['size'],
                canonical_signature['sha256'],
            )
        )

    return tuple(records)


def capture_snapshot():
    return {
        'mdb_path': normalize_path(mdb.pathName),
        'working_directory': normalize_path(
            os.getcwd()
        ),
        'model_names': sorted_keys(mdb.models),
        'job_names': sorted_keys(mdb.jobs),
        'source_snapshot': source_snapshot(),
    }


def compare_snapshots(
        before_snapshot,
        after_snapshot):

    checks = (
        (
            'MDB_PATH_NAME_UNCHANGED',
            before_snapshot['mdb_path'] ==
            after_snapshot['mdb_path'],
        ),
        (
            'WORKING_DIRECTORY_UNCHANGED',
            before_snapshot['working_directory'] ==
            after_snapshot['working_directory'],
        ),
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
            'SOURCE_PARTINSTANCE_CONTRACTS_UNCHANGED',
            before_snapshot['source_snapshot'] ==
            after_snapshot['source_snapshot'],
        ),
    )

    print(
        'PARTINSTANCE_READ_ONLY_COMPARISON_BEGIN'
    )

    all_pass = True

    for label, result in checks:
        print('%s=%s' % (
            label,
            yes_no(result),
        ))

        if not result:
            all_pass = False

    print(
        'READ_ONLY_INVARIANTS=%s' % (
            'PASS'
            if all_pass
            else
            'FAIL'
        )
    )
    print(
        'PARTINSTANCE_READ_ONLY_COMPARISON_END'
    )

    return all_pass


def validate_environment():
    set_context(
        'VALIDATE_ENVIRONMENT',
        'GLOBAL',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'CAE_CWD_SOURCE_TARGET_AND_CANONICAL_INPUTS',
    )

    print('STAGE1B_ENVIRONMENT_VALIDATION_BEGIN')

    cae_match = (
        normalize_path(mdb.pathName) ==
        normalize_path(EXPECTED_CAE_PATH)
    )
    cwd_match = (
        normalize_path(os.getcwd()) ==
        normalize_path(EXPECTED_WORKING_DIRECTORY)
    )

    print(
        'EXACT_CAE_PATH_MATCH=%s' %
        yes_no(cae_match)
    )
    print(
        'EXACT_WORKING_DIRECTORY_MATCH=%s' %
        yes_no(cwd_match)
    )

    sources_present = True
    canonical_files_pass = True

    for (
            label,
            model_name,
            canonical_path,
            expected_size,
            expected_hash,
            ) in MODEL_SPECS:

        model_present = (
            model_name in mdb.models.keys()
        )
        signature, file_pass = exact_file_contract(
            canonical_path,
            expected_size,
            expected_hash,
        )

        print(
            'SOURCE_MODEL=%s|NAME=%s|PRESENT=%s' % (
                label,
                model_name,
                yes_no(model_present),
            )
        )
        print(
            'CANONICAL_INPUT=%s|PRESENT=%s|'
            'SIZE=%d|EXPECTED_SIZE=%d|'
            'SIZE_MATCH=%s|SHA256=%s|'
            'EXPECTED_SHA256=%s|HASH_MATCH=%s|'
            'CONTRACT=%s' % (
                label,
                yes_no(signature['exists']),
                signature['size'],
                expected_size,
                yes_no(
                    signature['size'] ==
                    expected_size
                ),
                signature['sha256'],
                expected_hash,
                yes_no(
                    signature['sha256'] ==
                    expected_hash
                ),
                yes_no(file_pass),
            )
        )

        if not model_present:
            sources_present = False

        if not file_pass:
            canonical_files_pass = False

    targets_absent = True

    for target_name in TARGET_MODEL_NAMES:
        absent = (
            target_name not in mdb.models.keys()
        )
        print(
            'TARGET_MODEL=%s|ABSENT=%s' % (
                target_name,
                yes_no(absent),
            )
        )

        if not absent:
            targets_absent = False

    contract = (
        cae_match and
        cwd_match and
        sources_present and
        canonical_files_pass and
        targets_absent
    )

    print(
        'STAGE1B_ENVIRONMENT_CONTRACT=%s' %
        yes_no(contract)
    )
    print('STAGE1B_ENVIRONMENT_VALIDATION_END')

    if not contract:
        raise PartInstanceSourceProbeError(
            'ENVIRONMENT_CONTRACT_FAILED'
        )


def validate_keywordblocks():
    print(
        'PARTINSTANCE_KEYWORDBLOCK_VALIDATION_BEGIN'
    )

    all_pass = True

    for (
            label,
            model_name,
            canonical_path,
            expected_size,
            expected_hash,
            ) in MODEL_SPECS:

        actual = keyword_snapshot(
            mdb.models[model_name]
        )
        result = keyword_snapshot_matches(
            label,
            actual,
        )

        print(
            'NATIVE_KEYWORDBLOCK=%s|MODEL=%s|'
            'PASS=%s' % (
                label,
                model_name,
                yes_no(result),
            )
        )

        if not result:
            all_pass = False

    print(
        'PARTINSTANCE_KEYWORDBLOCK_CONTRACT=%s' %
        yes_no(all_pass)
    )
    print(
        'PARTINSTANCE_KEYWORDBLOCK_VALIDATION_END'
    )

    if not all_pass:
        raise PartInstanceSourceProbeError(
            'KEYWORDBLOCK_CONTRACT_FAILED'
        )


def print_header():
    print(
        'UCFT_STAGE1B_PART_USAGE_FACTORY_AND_'
        'INSTANCE_CONTRACT_AUDIT_BEGIN'
    )
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print(
        'SCRIPT_BUILD_MARKER=%s' %
        SCRIPT_BUILD_MARKER
    )
    print(
        'ROUTE_SWITCH='
        'SOURCE_OBJECT_COPY_TO_PARAMETERIZED_PART_FACTORIES'
    )
    print(
        'AUDIT_SCOPE='
        'ALL_88_INSTANCE_STATES_PLUS_'
        'ALL_22_PART_USAGE_AND_FACTORY_CLASSIFICATION'
    )
    print(
        'CANONICAL_ROLE='
        'ACTIVE_INSTANCE_POSITION_BLUEPRINT'
    )
    print(
        'CANONICAL_EXHAUSTIVE_REPOSITORY_LIST_REQUIRED=NO'
    )
    print(
        'PART_DELETION_EXECUTED=NO'
    )
    print(
        'SAFE_DELETE_DEFINITION='
        'UNINSTANCED_IN_BOTH_SOURCE_MODELS'
    )
    print('READ_ONLY_AUDIT=YES')
    print('MODEL_CREATION_ATTEMPTED=NO')
    print('MODEL_DELETION_ATTEMPTED=NO')
    print('PART_DELETION_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print(
        'KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO'
    )
    print('REFLECTION_API_USED=NO')
    print(
        'PARAMETRIC_FACTORY_SCRIPT_GENERATION_'
        'AUTHORIZED=NO'
    )
    print('STAGE1B_BUILD_AUTHORIZED_NOW=False')


def print_failure():
    print(
        'UCFT_STAGE1B_PART_USAGE_FACTORY_AND_'
        'INSTANCE_CONTRACT_AUDIT_FAILED'
    )
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print(
        'FAILED_MODEL_LABEL=%s' %
        CURRENT_MODEL_LABEL
    )
    print(
        'FAILED_MODEL_NAME=%s' %
        CURRENT_MODEL_NAME
    )
    print(
        'FAILED_INSTANCE_NAME=%s' %
        CURRENT_INSTANCE_NAME
    )
    print(
        'FAILED_PART_NAME=%s' %
        CURRENT_PART_NAME
    )
    print('FAILED_PATH=%s' % CURRENT_PATH)
    print('FAILED_DETAIL=%s' % CURRENT_DETAIL)
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    before_snapshot = None
    print_header()

    try:
        validate_environment()
        validate_keywordblocks()
        before_snapshot = capture_snapshot()

        instance_records = {}
        part_records = {}

        print('LOCKED_T120_INSTANCE_CONTRACT_REUSE_BEGIN')
        print(
            'LOCKED_EVIDENCE_SOURCE='
            'REV2_RUNTIME_LOG_WITH_READ_ONLY_INVARIANTS_PASS'
        )
        print('T120_SOURCE_INSTANCE_COUNT=88')
        print('T120_ACTIVE_INSTANCE_COUNT=30')
        print('T120_SUPPRESSED_HISTORY_INSTANCE_COUNT=58')
        print(
            'T120_CANONICAL_NAMES_EQUAL_ACTIVE_SOURCE_NAMES=YES'
        )
        print(
            'T120_API_TRANSFORM_DIAGNOSTIC_NON_EQUIVALENT_COUNT=12'
        )
        print(
            'T120_BRANCH_MAX_API_DIAGNOSTIC_NODE_ERROR='
            '1.2792560056619498e-06'
        )
        print(
            'T120_BRANCH_MAX_CANONICAL_NODE_COORDINATE_ERROR='
            '9.2998306447124166e-07'
        )
        print('T120_PARTINSTANCE_BRANCH_CONTRACT=PASS_LOCKED')
        print('T120_PARTINSTANCE_RERUN_REQUIRED=NO')
        print('LOCKED_T120_INSTANCE_CONTRACT_REUSE_END')

        t360_spec = None

        for model_spec in MODEL_SPECS:
            if model_spec[0] == 'T360':
                t360_spec = model_spec
                break

        if t360_spec is None:
            raise PartInstanceSourceProbeError(
                'T360_MODEL_SPEC_NOT_FOUND'
            )

        print('T360_INSTANCE_CONTRACT_PRIORITY_EXECUTION_BEGIN')
        instance_records['T360'] = branch_instance_contract(
            t360_spec[0],
            t360_spec[1],
            t360_spec[2],
        )
        print('T360_INSTANCE_CONTRACT_PRIORITY_EXECUTION_END')

        print('BOTH_BRANCH_INSTANCE_CONTRACTS_AVAILABLE=YES')
        print('PART_USAGE_FACTORY_AUDIT_BEGIN_AFTER_INSTANCE_CLOSURE')

        for (
                label,
                model_name,
                canonical_path,
                expected_size,
                expected_hash,
                ) in MODEL_SPECS:

            part_records[label] = (
                branch_part_usage_and_factory_audit(
                    label,
                    model_name,
                )
            )

        print('PART_USAGE_FACTORY_AUDIT_END')

        print('INSTANCE_CROSS_BRANCH_BEGIN')
        print('T120_INSTANCE_CONTRACT_SOURCE=LOCKED_REV2_LOG')
        print('T360_INSTANCE_CONTRACT_SOURCE=CURRENT_REV4_RUN')
        print(
            'BOTH_BRANCH_INSTANCE_CONTRACTS_AVAILABLE=YES'
        )
        print(
            'CROSS_BRANCH_INSTANCE_SEMANTIC_EQUALITY_REQUIRED=NO'
        )
        print('INSTANCE_CROSS_BRANCH_END')

        plan = cross_branch_part_plan(
            part_records['T120'],
            part_records['T360'],
        )

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot,
        )

        if not read_only_pass:
            raise PartInstanceSourceProbeError(
                'READ_ONLY_INVARIANTS_FAILED'
            )

        print(
            'UCFT_STAGE1B_PART_USAGE_FACTORY_AND_'
            'INSTANCE_CONTRACT_AUDIT_COMPLETED_SUCCESSFULLY'
        )
        print('T120_PARTINSTANCE_SOURCE_CONTRACT=PASS_LOCKED')
        print('T360_PARTINSTANCE_SOURCE_CONTRACT=PASS')
        print('PARTINSTANCE_SOURCE_CONTRACT=PASS')
        print('PART_USAGE_CONTRACT=PASS')
        print('FACTORY_CLASSIFICATION_CONTRACT=PASS')
        print(
            'PARAMETRIC_CORE_PART_COUNT=%d' %
            len(plan['retain'])
        )
        print(
            'SAFE_DELETE_CANDIDATE_BOTH_BRANCHES_COUNT=%d' %
            len(plan['safe_delete'])
        )
        print(
            'REVIEW_INACTIVE_OR_BRANCH_SPECIFIC_PART_COUNT=%d' %
            len(plan['review'])
        )
        print(
            'PARAMETRIC_FACTORY_FAMILY_COUNT=%d' %
            plan['family_count']
        )
        print(
            'ACTIVE_PARTINSTANCE_RECONSTRUCTION_SOURCE='
            'LOCKED_CANONICAL_INPUT_INSTANCE_BLUEPRINT'
        )
        print(
            'INACTIVE_HISTORY_INSTANCE_RECONSTRUCTION_REQUIRED=NO'
        )
        print(
            'SOURCE_CAE_API_TRANSFORM_ROLE='
            'DIAGNOSTIC_ONLY'
        )
        print(
            'PART_CLASSIFICATION_SOURCE='
            'DERIVED_GEOMETRY_TOPOLOGY_ELEMENT_AND_USAGE_SIGNATURES'
        )
        print(
            'R2019X_UNAVAILABLE_PART_MEMBERS_USED=NO'
        )
        print(
            'GENERATOR_EXPRESSIONS_USED=NO'
        )
        print(
            'PARAMETRIC_PART_RECONSTRUCTION_SOURCE='
            'AUDITED_GEOMETRY_TOPOLOGY_MESH_SECTION_AND_USAGE_SIGNATURES'
        )
        print(
            'SOURCE_PART_OBJECT_COPY_REQUIRED=NO'
        )
        print(
            'PARAMETRIC_FACTORY_SCRIPT_GENERATION_'
            'AUTHORIZED=YES'
        )
        print(
            'PARAMETRIC_FACTORY_SCRIPT_RUN_'
            'AUTHORIZED=NO'
        )
        print('STAGE1B_BUILD_AUTHORIZED_NOW=False')
        print(
            'NEXT_STEP=GENERATE_UCFT_STAGE1B_'
            'ACTIVE_CORE_PARAMETRIC_PART_FACTORY_FRAMEWORK'
        )
        print('READ_ONLY_INVARIANTS_FINAL=PASS')
        print(
            'UCFT_STAGE1B_PART_USAGE_FACTORY_AND_'
            'INSTANCE_CONTRACT_AUDIT_END'
        )
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure()
        read_only_pass = False

        if before_snapshot is not None:
            try:
                read_only_pass = compare_snapshots(
                    before_snapshot,
                    capture_snapshot(),
                )
            except Exception:
                read_only_pass = False

        print(
            'READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
                'PASS'
                if read_only_pass
                else
                'NOT_PROVEN'
            )
        )
        print(
            'PART_USAGE_FACTORY_INSTANCE_CONTRACT=FAILED_SAFE'
        )
        print(
            'PARAMETRIC_FACTORY_SCRIPT_GENERATION_'
            'AUTHORIZED=NO'
        )
        print(
            'PARAMETRIC_FACTORY_SCRIPT_RUN_'
            'AUTHORIZED=NO'
        )
        print('STAGE1B_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print(
                'SCRIPT_END=NORMAL_AFTER_READ_FAILURE'
            )
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_'
                'WITH_PARTIAL_SAFETY_EVALUATION'
            )


main()

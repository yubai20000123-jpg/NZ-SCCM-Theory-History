# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import ON
import hashlib
import math
import os
import sys
import traceback


SCRIPT_NAME = (
    'UCFT_STAGE1B_T120_ACTIVE_INSTANCE_ASSEMBLY_'
    'CONTROLLED_BUILD_AND_POSTBUILD_AUDIT_REV2.py'
)
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1B_T120_ASSEMBLY_R2_'
    'ASCII_REPOSITORY_KEYS_AND_LOCKED_CANONICAL_'
    '30_DEPENDENT_INSTANCES'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

SOURCE_MODEL_NAME = 'Buckle-Test-T120-0707'
TARGET_MODEL_NAME = 'UCFT_T120_NATIVE_REBUILD_STAGE1'

CANONICAL_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp'
)
CANONICAL_INPUT_SIZE = 2520741
CANONICAL_INPUT_SHA256 = (
    '38a6c82fce9fce7d85134bafe9595bb4'
    '164527eddba452990fd7207de850c173'
)

IMPLEMENTATION_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1B_EXACT_GEOMETRY_'
    r'RECIPE_IMPLEMENTATION_REV3.py'
)
IMPLEMENTATION_SIZE = 45809
IMPLEMENTATION_SHA256 = (
    '99d955e93c9eb71d7c417bca0b0af82a'
    '6420a7519e445b48296a89c560f13795'
)

ACTIVE_CORE_PART_NAMES = (
    'DB',
    'DB-Jiao',
    'Part-25',
    'Part-27',
    'c-c',
    'c-s-shell',
)

EXPECTED_PART_TOPOLOGY = {
    'DB': (
        16,
        68,
        96,
        45,
    ),
    'DB-Jiao': (
        12,
        48,
        69,
        34,
    ),
    'Part-25': (
        16,
        79,
        125,
        62,
    ),
    'Part-27': (
        8,
        28,
        34,
        15,
    ),
    'c-c': (
        8,
        36,
        54,
        27,
    ),
    'c-s-shell': (
        0,
        702,
        1458,
        756,
    ),
}

EXPECTED_PART_BBOX = {
    'DB': (
        (-50.0, 0.0, 0.0),
        (50.0, 40.0, 1690.0),
    ),
    'DB-Jiao': (
        (-30.0, 0.0, 0.0),
        (30.0, 70.0, 1690.0),
    ),
    'Part-25': (
        (-175.0, -80.0, 0.0),
        (155.0, 80.0, 20.0),
    ),
    'Part-27': (
        (-25.0, -130.0, -25.0),
        (25.0, 130.0, 25.0),
    ),
    'c-c': (
        (-796.0, -21.0, 0.0),
        (796.0, 21.0, 3000.0),
    ),
    'c-s-shell': (
        (0.0, 0.0, 0.0),
        (1600.0, 50.0, 3000.0),
    ),
}

EXPECTED_INSTANCE_DISTRIBUTION = {
    'DB': 2,
    'DB-Jiao': 2,
    'Part-25': 12,
    'Part-27': 12,
    'c-c': 1,
    'c-s-shell': 1,
}

EXPECTED_SOURCE_INSTANCE_COUNT = 88
EXPECTED_ACTIVE_INSTANCE_COUNT = 30
EXPECTED_SUPPRESSED_HISTORY_INSTANCE_COUNT = 58
EXPECTED_TARGET_INSTANCE_COUNT_BEFORE = 0
EXPECTED_TARGET_INSTANCE_COUNT_AFTER = 30

PART_BBOX_TOLERANCE = 1.0e-8
INSTANCE_VERTEX_COORDINATE_TOLERANCE = 1.0e-6
TRANSFORM_ZERO_TOLERANCE = 1.0e-12
ANGLE_ZERO_TOLERANCE = 1.0e-12

CANONICAL_TEXT_DECODE = 'LATIN_1'
ABAQUS_REPOSITORY_KEY_TYPE = 'PYTHON_2_NATIVE_STR'
CANONICAL_NAME_ENCODING = 'ASCII'

# source_point = rotation * recipe_point + translation
RECIPE_TO_SOURCE_TRANSFORM = {
    'DB': {
        'rotation': (
            (0.0, 0.0, 1.0),
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
        ),
        'translation': (
            2513.949097,
            1799.938599,
            0.0,
        ),
        'assembly_rotation_axis_point': (
            0.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_axis_direction': (
            1.0,
            1.0,
            1.0,
        ),
        'assembly_rotation_angle': 120.0,
    },
    'DB-Jiao': {
        'rotation': (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        ),
        'translation': (
            -17.5,
            31.25,
            0.0,
        ),
        'assembly_rotation_axis_point': (
            0.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_axis_direction': (
            1.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_angle': 0.0,
    },
    'Part-25': {
        'rotation': (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        ),
        'translation': (
            0.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_axis_point': (
            0.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_axis_direction': (
            1.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_angle': 0.0,
    },
    'Part-27': {
        'rotation': (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        ),
        'translation': (
            0.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_axis_point': (
            0.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_axis_direction': (
            1.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_angle': 0.0,
    },
    'c-c': {
        'rotation': (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        ),
        'translation': (
            3051.949067,
            1246.438617,
            0.0,
        ),
        'assembly_rotation_axis_point': (
            0.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_axis_direction': (
            1.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_angle': 0.0,
    },
    'c-s-shell': {
        'rotation': (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        ),
        'translation': (
            2176.629859,
            1250.311646,
            0.0,
        ),
        'assembly_rotation_axis_point': (
            0.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_axis_direction': (
            1.0,
            0.0,
            0.0,
        ),
        'assembly_rotation_angle': 0.0,
    },
}

CURRENT_STAGE = 'INITIALIZATION'
CURRENT_INSTANCE_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_DETAIL = 'NONE'


class ControlledAssemblyBuildError(Exception):
    pass


class AssemblyPostbuildContractError(Exception):
    pass


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def set_context(
        stage,
        instance_name,
        part_name,
        detail):

    global CURRENT_STAGE
    global CURRENT_INSTANCE_NAME
    global CURRENT_PART_NAME
    global CURRENT_DETAIL

    CURRENT_STAGE = stage
    CURRENT_INSTANCE_NAME = instance_name
    CURRENT_PART_NAME = part_name
    CURRENT_DETAIL = detail


def sorted_keys(repository):
    values = list(repository.keys())
    values.sort()
    return tuple(values)


def normalize_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(path)
        )
    )


def value_bytes(value):
    if isinstance(value, bytes):
        return value
    return value.encode('utf-8')


def abaqus_repository_key(value):
    try:
        encoded = value.encode(
            CANONICAL_NAME_ENCODING
        )
    except Exception:
        raise ControlledAssemblyBuildError(
            'CANONICAL_NAME_NOT_ASCII'
        )

    if sys.version_info[0] < 3:
        return encoded

    return encoded.decode(
        CANONICAL_NAME_ENCODING
    )


def read_binary(path):
    handle = open(path, 'rb')
    try:
        return handle.read()
    finally:
        handle.close()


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


def exact_file_contract(
        path,
        expected_size,
        expected_sha256):

    signature = file_signature(path)
    result = (
        signature['exists'] and
        signature['size'] == expected_size and
        signature['sha256'] == expected_sha256
    )

    print(
        'FILE_CONTRACT='
        'PATH:%s|PRESENT:%s|SIZE:%d|EXPECTED_SIZE:%d|'
        'SIZE_MATCH:%s|SHA256:%s|EXPECTED_SHA256:%s|'
        'HASH_MATCH:%s|PASS:%s' % (
            path,
            yes_no(signature['exists']),
            signature['size'],
            expected_size,
            yes_no(signature['size'] == expected_size),
            signature['sha256'],
            expected_sha256,
            yes_no(
                signature['sha256'] ==
                expected_sha256
            ),
            yes_no(result),
        )
    )

    return result


def coordinate3(value):
    return (
        float(value[0]),
        float(value[1]),
        float(value[2]),
    )


def vertex_coordinate(vertex):
    value = vertex.pointOn

    if len(value) <= 0:
        raise AssemblyPostbuildContractError(
            'VERTEX_POINTON_EMPTY'
        )

    return coordinate3(value[0])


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
    return math.sqrt(
        vector_dot(value, value)
    )


def vector_is_zero(value):
    return (
        vector_norm(value) <=
        TRANSFORM_ZERO_TOLERANCE
    )


def vector_text(value):
    return '%.17g,%.17g,%.17g' % (
        value[0],
        value[1],
        value[2],
    )


def matrix_vector_multiply(matrix, vector):
    return (
        matrix[0][0] * vector[0] +
        matrix[0][1] * vector[1] +
        matrix[0][2] * vector[2],
        matrix[1][0] * vector[0] +
        matrix[1][1] * vector[1] +
        matrix[1][2] * vector[2],
        matrix[2][0] * vector[0] +
        matrix[2][1] * vector[1] +
        matrix[2][2] * vector[2],
    )


def normalize_vector(value):
    magnitude = vector_norm(value)

    if magnitude <= TRANSFORM_ZERO_TOLERANCE:
        raise ControlledAssemblyBuildError(
            'ROTATION_AXIS_DIRECTION_ZERO'
        )

    return vector_scale(
        value,
        1.0 / magnitude,
    )


def rotate_point(
        point,
        axis_point,
        axis_direction,
        angle_degrees):

    if abs(angle_degrees) <= ANGLE_ZERO_TOLERANCE:
        return point

    direction = normalize_vector(
        axis_direction
    )
    relative = vector_subtract(
        point,
        axis_point,
    )
    angle_radians = (
        angle_degrees *
        math.pi /
        180.0
    )
    cosine = math.cos(angle_radians)
    sine = math.sin(angle_radians)

    first_term = vector_scale(
        relative,
        cosine,
    )
    second_term = vector_scale(
        vector_cross(
            direction,
            relative,
        ),
        sine,
    )
    third_term = vector_scale(
        direction,
        vector_dot(
            direction,
            relative,
        ) *
        (1.0 - cosine),
    )

    return vector_add(
        axis_point,
        vector_add(
            first_term,
            vector_add(
                second_term,
                third_term,
            ),
        ),
    )


def recipe_to_source_coordinate(
        part_name,
        recipe_coordinate):

    transform = RECIPE_TO_SOURCE_TRANSFORM[
        part_name
    ]

    return vector_add(
        matrix_vector_multiply(
            transform['rotation'],
            recipe_coordinate,
        ),
        transform['translation'],
    )


def canonical_global_coordinate(
        source_coordinate,
        canonical_record):

    translated = vector_add(
        source_coordinate,
        canonical_record['translation'],
    )

    return rotate_point(
        translated,
        canonical_record['rotation_point'],
        canonical_record['rotation_direction'],
        canonical_record['rotation_angle'],
    )


def expected_global_coordinate(
        part_name,
        recipe_coordinate,
        canonical_record):

    return canonical_global_coordinate(
        recipe_to_source_coordinate(
            part_name,
            recipe_coordinate,
        ),
        canonical_record,
    )


def coordinate_bbox(coordinates):
    if len(coordinates) <= 0:
        raise AssemblyPostbuildContractError(
            'EMPTY_COORDINATE_COLLECTION'
        )

    low = [
        coordinates[0][0],
        coordinates[0][1],
        coordinates[0][2],
    ]
    high = [
        coordinates[0][0],
        coordinates[0][1],
        coordinates[0][2],
    ]

    for coordinate in coordinates[1:]:
        index = 0

        while index < 3:
            if coordinate[index] < low[index]:
                low[index] = coordinate[index]

            if coordinate[index] > high[index]:
                high[index] = coordinate[index]

            index += 1

    return (
        tuple(low),
        tuple(high),
    )


def bbox_text(bbox_value):
    return (
        'LOW:(%s)|HIGH:(%s)' % (
            vector_text(bbox_value[0]),
            vector_text(bbox_value[1]),
        )
    )


def bbox_matches(
        actual_bbox,
        expected_bbox,
        tolerance):

    axis_index = 0

    while axis_index < 3:
        if (
                abs(
                    actual_bbox[0][axis_index] -
                    expected_bbox[0][axis_index]
                ) > tolerance or
                abs(
                    actual_bbox[1][axis_index] -
                    expected_bbox[1][axis_index]
                ) > tolerance):
            return False

        axis_index += 1

    return True


def keyword_name(line):
    stripped = line.strip()

    if not stripped.startswith('*'):
        return 'NONE'
    if stripped.startswith('**'):
        return 'COMMENT'

    return (
        stripped[1:]
        .split(',', 1)[0]
        .strip()
        .upper()
    )


def keyword_parameter(
        line,
        parameter_name):

    target_name = (
        parameter_name
        .strip()
        .upper()
    )
    fragments = line.split(',')
    index = 1

    while index < len(fragments):
        pieces = (
            fragments[index]
            .strip()
            .split('=', 1)
        )

        if (
                len(pieces) == 2 and
                pieces[0].strip().upper() ==
                target_name):
            return pieces[1].strip()

        index += 1

    return 'NONE'


def float_tokens(line):
    values = []

    for fragment in line.split(','):
        stripped = fragment.strip()

        if not stripped:
            continue

        try:
            values.append(
                float(stripped)
            )
        except Exception:
            raise ControlledAssemblyBuildError(
                'NONFLOAT_INSTANCE_POSITIONING_TOKEN'
            )

    return tuple(values)


def finalize_canonical_record(
        records,
        order,
        instance_name,
        part_name,
        position_lines):

    if instance_name in records:
        raise ControlledAssemblyBuildError(
            'DUPLICATE_CANONICAL_INSTANCE_NAME'
        )

    if len(position_lines) > 2:
        raise ControlledAssemblyBuildError(
            'INSTANCE_POSITIONING_LINE_COUNT_EXCEEDS_TWO'
        )

    translation = (
        0.0,
        0.0,
        0.0,
    )
    rotation_point = (
        0.0,
        0.0,
        0.0,
    )
    rotation_direction = (
        0.0,
        0.0,
        0.0,
    )
    rotation_angle = 0.0

    if len(position_lines) >= 1:
        values = float_tokens(
            position_lines[0]
        )

        if len(values) != 3:
            raise ControlledAssemblyBuildError(
                'INSTANCE_TRANSLATION_RECORD_LENGTH_INVALID'
            )

        translation = tuple(values)

    if len(position_lines) == 2:
        values = float_tokens(
            position_lines[1]
        )

        if len(values) != 7:
            raise ControlledAssemblyBuildError(
                'INSTANCE_ROTATION_RECORD_LENGTH_INVALID'
            )

        point_a = (
            values[0],
            values[1],
            values[2],
        )
        point_b = (
            values[3],
            values[4],
            values[5],
        )

        rotation_point = point_a
        rotation_direction = vector_subtract(
            point_b,
            point_a,
        )
        rotation_angle = values[6]

        if (
                abs(rotation_angle) >
                ANGLE_ZERO_TOLERANCE and
                vector_is_zero(rotation_direction)):
            raise ControlledAssemblyBuildError(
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
    }
    order.append(instance_name)


def parse_canonical_instance_blueprint(path):
    data = read_binary(path)

    try:
        text = data.decode('latin-1')
    except Exception:
        raise ControlledAssemblyBuildError(
            'CANONICAL_INPUT_LATIN1_DECODE_FAILED'
        )

    lines = text.splitlines()

    part_depth = 0
    assembly_depth = 0
    instance_depth = 0

    active_instance_name = 'NONE'
    active_part_name = 'NONE'
    active_position_lines = []
    positioning_open = False

    records = {}
    order = []

    for raw_line in lines:
        stripped = raw_line.strip()

        if not stripped:
            continue
        if stripped.startswith('**'):
            continue

        if stripped.startswith('*'):
            current_keyword = keyword_name(
                stripped
            )

            if (
                    active_instance_name != 'NONE' and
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

                if active_instance_name != 'NONE':
                    raise ControlledAssemblyBuildError(
                        'NESTED_CANONICAL_INSTANCE_DEFINITION'
                    )

                active_instance_name = (
                    abaqus_repository_key(
                        keyword_parameter(
                            stripped,
                            'NAME',
                        )
                    )
                )
                active_part_name = (
                    abaqus_repository_key(
                        keyword_parameter(
                            stripped,
                            'PART',
                        )
                    )
                )
                active_position_lines = []
                positioning_open = True
                instance_depth += 1

                if (
                        active_instance_name == 'NONE' or
                        active_part_name == 'NONE'):
                    raise ControlledAssemblyBuildError(
                        'CANONICAL_INSTANCE_NAME_OR_PART_MISSING'
                    )

                continue

            if (
                    current_keyword == 'END INSTANCE' and
                    active_instance_name != 'NONE'):

                finalize_canonical_record(
                    records,
                    order,
                    active_instance_name,
                    active_part_name,
                    active_position_lines,
                )

                active_instance_name = 'NONE'
                active_part_name = 'NONE'
                active_position_lines = []
                positioning_open = False
                instance_depth -= 1
                continue

            continue

        if (
                active_instance_name != 'NONE' and
                positioning_open):
            active_position_lines.append(
                stripped
            )

    if active_instance_name != 'NONE':
        raise ControlledAssemblyBuildError(
            'CANONICAL_INSTANCE_NOT_CLOSED'
        )

    if (
            part_depth != 0 or
            assembly_depth != 0 or
            instance_depth != 0):
        raise ControlledAssemblyBuildError(
            'CANONICAL_SCOPE_DEPTH_NOT_CLOSED'
        )

    return records, tuple(order)


def canonical_distribution(records):
    result = {}

    for instance_name in records:
        part_name = records[
            instance_name
        ]['part_name']

        if part_name not in result:
            result[part_name] = 0

        result[part_name] += 1

    return result


def distribution_text(distribution):
    names = list(distribution.keys())
    names.sort()
    values = []

    for name in names:
        values.append(
            '%s:%d' % (
                name,
                distribution[name],
            )
        )

    return ';'.join(values)


def part_topology(part):
    return (
        len(part.cells),
        len(part.faces),
        len(part.edges),
        len(part.vertices),
    )


def part_bbox(part):
    coordinates = []

    for vertex in part.vertices:
        coordinates.append(
            vertex_coordinate(vertex)
        )

    return coordinate_bbox(
        tuple(coordinates)
    )


def validate_target_part_contract(
        target_model,
        part_name):

    part = target_model.parts[
        part_name
    ]
    actual_topology = part_topology(
        part
    )
    expected_topology = (
        EXPECTED_PART_TOPOLOGY[
            part_name
        ]
    )
    topology_match = (
        actual_topology ==
        expected_topology
    )

    actual_bbox = part_bbox(part)
    expected_bbox = EXPECTED_PART_BBOX[
        part_name
    ]
    bbox_match = bbox_matches(
        actual_bbox,
        expected_bbox,
        PART_BBOX_TOLERANCE,
    )
    section_assignment_count = len(
        part.sectionAssignments
    )

    print(
        'TARGET_PART_PREFLIGHT='
        'PART:%s|TOPOLOGY:%s|EXPECTED:%s|'
        'TOPOLOGY_MATCH:%s|BBOX:%s|EXPECTED_BBOX:%s|'
        'BBOX_MATCH:%s|SECTION_ASSIGNMENT_COUNT:%d|'
        'PASS:%s' % (
            part_name,
            str(actual_topology),
            str(expected_topology),
            yes_no(topology_match),
            bbox_text(actual_bbox),
            bbox_text(expected_bbox),
            yes_no(bbox_match),
            section_assignment_count,
            yes_no(
                topology_match and
                bbox_match and
                section_assignment_count == 0
            ),
        )
    )

    if (
            not topology_match or
            not bbox_match or
            section_assignment_count != 0):
        raise ControlledAssemblyBuildError(
            'TARGET_PART_PREFLIGHT_CONTRACT_FAILED:' +
            part_name
        )


def active_source_instance_names(source_model):
    assembly = source_model.rootAssembly
    active_names = []
    suppressed_names = []

    for instance_name in sorted_keys(
            assembly.instances):

        instance = assembly.instances[
            instance_name
        ]

        if instance_name not in assembly.features:
            raise ControlledAssemblyBuildError(
                'SOURCE_INSTANCE_FEATURE_MISSING:' +
                instance_name
            )

        feature = assembly.features[
            instance_name
        ]
        suppressed = bool(
            feature.isSuppressed()
        )
        excluded = bool(
            instance.excludedFromSimulation
        )

        if suppressed:
            suppressed_names.append(
                instance_name
            )
        elif not excluded:
            active_names.append(
                instance_name
            )
        else:
            raise ControlledAssemblyBuildError(
                'SOURCE_ACTIVE_STATE_UNEXPECTED_EXCLUDED_ONLY:' +
                instance_name
            )

        if not bool(instance.dependent):
            raise ControlledAssemblyBuildError(
                'SOURCE_INSTANCE_NOT_DEPENDENT:' +
                instance_name
            )

    return (
        tuple(active_names),
        tuple(suppressed_names),
    )


def repository_signature(repository):
    return sorted_keys(repository)


def source_snapshot():
    source_model = mdb.models[
        SOURCE_MODEL_NAME
    ]
    source_assembly = (
        source_model.rootAssembly
    )

    feature_records = []

    for name in sorted_keys(
            source_assembly.features):

        feature_records.append(
            (
                name,
                bool(
                    source_assembly.features[
                        name
                    ].isSuppressed()
                ),
            )
        )

    return (
        str(mdb.pathName),
        os.getcwd(),
        sorted_keys(mdb.jobs),
        repository_signature(
            source_model.parts
        ),
        repository_signature(
            source_model.materials
        ),
        repository_signature(
            source_model.sections
        ),
        repository_signature(
            source_assembly.instances
        ),
        tuple(feature_records),
        repository_signature(
            source_assembly.sets
        ),
        repository_signature(
            source_assembly.surfaces
        ),
        repository_signature(
            source_model.constraints
        ),
        repository_signature(
            source_model.interactions
        ),
        repository_signature(
            source_model.loads
        ),
        repository_signature(
            source_model.boundaryConditions
        ),
    )


def compare_source_snapshots(
        before_snapshot,
        after_snapshot):

    labels = (
        'MDB_PATH_NAME_UNCHANGED',
        'WORKING_DIRECTORY_UNCHANGED',
        'JOB_NAMES_UNCHANGED',
        'SOURCE_PART_NAMES_UNCHANGED',
        'SOURCE_MATERIAL_NAMES_UNCHANGED',
        'SOURCE_SECTION_NAMES_UNCHANGED',
        'SOURCE_INSTANCE_NAMES_UNCHANGED',
        'SOURCE_ASSEMBLY_FEATURE_STATE_UNCHANGED',
        'SOURCE_ASSEMBLY_SET_NAMES_UNCHANGED',
        'SOURCE_ASSEMBLY_SURFACE_NAMES_UNCHANGED',
        'SOURCE_CONSTRAINT_NAMES_UNCHANGED',
        'SOURCE_INTERACTION_NAMES_UNCHANGED',
        'SOURCE_LOAD_NAMES_UNCHANGED',
        'SOURCE_BOUNDARY_CONDITION_NAMES_UNCHANGED',
    )

    all_pass = True
    index = 0

    print(
        'SOURCE_READ_ONLY_INVARIANT_COMPARISON_BEGIN'
    )

    while index < len(labels):
        match_value = (
            before_snapshot[index] ==
            after_snapshot[index]
        )

        print(
            '%s=%s' % (
                labels[index],
                yes_no(match_value),
            )
        )

        if not match_value:
            all_pass = False

        index += 1

    print(
        'SOURCE_READ_ONLY_INVARIANTS=%s' %
        (
            'PASS'
            if all_pass
            else
            'FAIL'
        )
    )
    print(
        'SOURCE_READ_ONLY_INVARIANT_COMPARISON_END'
    )

    return all_pass


def validate_environment():
    set_context(
        'VALIDATE_ENVIRONMENT',
        'NONE',
        'NONE',
        'EXACT_PATH_MODEL_AND_TARGET_STATE',
    )

    current_cae_path = normalize_path(
        str(mdb.pathName)
    )
    expected_cae_path = normalize_path(
        EXPECTED_CAE_PATH
    )
    current_working_directory = normalize_path(
        os.getcwd()
    )
    expected_working_directory = normalize_path(
        EXPECTED_WORKING_DIRECTORY
    )

    cae_match = (
        current_cae_path ==
        expected_cae_path
    )
    working_directory_match = (
        current_working_directory ==
        expected_working_directory
    )
    source_present = (
        SOURCE_MODEL_NAME in
        mdb.models
    )
    target_present = (
        TARGET_MODEL_NAME in
        mdb.models
    )

    print(
        'T120_ACTIVE_INSTANCE_ASSEMBLY_ENVIRONMENT_BEGIN'
    )
    print(
        'EXACT_CAE_PATH_MATCH=%s' %
        yes_no(cae_match)
    )
    print(
        'EXACT_WORKING_DIRECTORY_MATCH=%s' %
        yes_no(working_directory_match)
    )
    print(
        'SOURCE_MODEL_PRESENT=%s' %
        yes_no(source_present)
    )
    print(
        'TARGET_MODEL_PRESENT=%s' %
        yes_no(target_present)
    )

    canonical_pass = exact_file_contract(
        CANONICAL_INPUT_PATH,
        CANONICAL_INPUT_SIZE,
        CANONICAL_INPUT_SHA256,
    )
    implementation_pass = exact_file_contract(
        IMPLEMENTATION_PATH,
        IMPLEMENTATION_SIZE,
        IMPLEMENTATION_SHA256,
    )

    contract = (
        cae_match and
        working_directory_match and
        source_present and
        target_present and
        canonical_pass and
        implementation_pass
    )

    print(
        'T120_ACTIVE_INSTANCE_ASSEMBLY_ENVIRONMENT=%s' %
        (
            'PASS'
            if contract
            else
            'FAIL'
        )
    )
    print(
        'T120_ACTIVE_INSTANCE_ASSEMBLY_ENVIRONMENT_END'
    )

    if not contract:
        raise ControlledAssemblyBuildError(
            'ENVIRONMENT_CONTRACT_FAILED'
        )


def validate_target_precondition(
        target_model):

    set_context(
        'VALIDATE_TARGET_PRECONDITION',
        'NONE',
        'NONE',
        'SIX_PART_GEOMETRY_STAGE_TARGET_REQUIRED',
    )

    target_part_names = sorted_keys(
        target_model.parts
    )
    expected_part_names = list(
        ACTIVE_CORE_PART_NAMES
    )
    expected_part_names.sort()
    expected_part_names = tuple(
        expected_part_names
    )

    assembly = target_model.rootAssembly

    conditions = (
        target_part_names == expected_part_names,
        len(assembly.instances) ==
        EXPECTED_TARGET_INSTANCE_COUNT_BEFORE,
        len(assembly.referencePoints) == 0,
        len(assembly.sets) == 0,
        len(assembly.surfaces) == 0,
        len(target_model.materials) == 0,
        len(target_model.sections) == 0,
        len(target_model.constraints) == 0,
        len(target_model.interactions) == 0,
        len(target_model.loads) == 0,
        len(target_model.boundaryConditions) == 0,
        len(target_model.steps) == 1,
    )

    labels = (
        'TARGET_PART_NAMES_EXACT',
        'TARGET_INSTANCE_COUNT_ZERO',
        'TARGET_REFERENCE_POINT_COUNT_ZERO',
        'TARGET_ASSEMBLY_SET_COUNT_ZERO',
        'TARGET_ASSEMBLY_SURFACE_COUNT_ZERO',
        'TARGET_MATERIAL_COUNT_ZERO',
        'TARGET_SECTION_COUNT_ZERO',
        'TARGET_CONSTRAINT_COUNT_ZERO',
        'TARGET_INTERACTION_COUNT_ZERO',
        'TARGET_LOAD_COUNT_ZERO',
        'TARGET_BOUNDARY_CONDITION_COUNT_ZERO',
        'TARGET_INITIAL_STEP_ONLY',
    )

    all_pass = True
    index = 0

    print(
        'TARGET_GEOMETRY_STAGE_PRECONDITION_BEGIN'
    )

    while index < len(labels):
        print(
            '%s=%s' % (
                labels[index],
                yes_no(conditions[index]),
            )
        )

        if not conditions[index]:
            all_pass = False

        index += 1

    for part_name in ACTIVE_CORE_PART_NAMES:
        validate_target_part_contract(
            target_model,
            part_name,
        )

    print(
        'TARGET_GEOMETRY_STAGE_PRECONDITION=%s' %
        (
            'PASS'
            if all_pass
            else
            'FAIL'
        )
    )
    print(
        'TARGET_GEOMETRY_STAGE_PRECONDITION_END'
    )

    if not all_pass:
        raise ControlledAssemblyBuildError(
            'TARGET_GEOMETRY_STAGE_PRECONDITION_FAILED'
        )


def validate_canonical_blueprint(
        source_model,
        canonical_records,
        canonical_order):

    set_context(
        'VALIDATE_CANONICAL_BLUEPRINT',
        'NONE',
        'NONE',
        '30_ACTIVE_DEPENDENT_INSTANCES',
    )

    canonical_names = list(
        canonical_records.keys()
    )
    canonical_names.sort()
    canonical_names = tuple(
        canonical_names
    )

    active_names, suppressed_names = (
        active_source_instance_names(
            source_model
        )
    )

    distribution = canonical_distribution(
        canonical_records
    )
    canonical_part_names = list(
        distribution.keys()
    )
    canonical_part_names.sort()
    canonical_part_names = tuple(
        canonical_part_names
    )

    expected_part_names = list(
        ACTIVE_CORE_PART_NAMES
    )
    expected_part_names.sort()
    expected_part_names = tuple(
        expected_part_names
    )

    canonical_name_match = (
        canonical_names ==
        active_names
    )
    order_unique = (
        len(canonical_order) ==
        len(set(canonical_order))
    )
    distribution_match = (
        distribution ==
        EXPECTED_INSTANCE_DISTRIBUTION
    )

    native_string_type_pass = True

    for instance_name in canonical_records:
        record = canonical_records[
            instance_name
        ]

        if (
                not isinstance(instance_name, str) or
                not isinstance(
                    record['part_name'],
                    str
                )):
            native_string_type_pass = False

    print(
        'CANONICAL_ACTIVE_INSTANCE_BLUEPRINT_BEGIN'
    )
    print(
        'CANONICAL_REPOSITORY_KEY_TYPE_CONTRACT=%s' %
        (
            'PASS'
            if native_string_type_pass
            else
            'FAIL'
        )
    )
    print(
        'SOURCE_INSTANCE_COUNT=%d' %
        len(source_model.rootAssembly.instances)
    )
    print(
        'SOURCE_ACTIVE_INSTANCE_COUNT=%d' %
        len(active_names)
    )
    print(
        'SOURCE_SUPPRESSED_HISTORY_INSTANCE_COUNT=%d' %
        len(suppressed_names)
    )
    print(
        'CANONICAL_INSTANCE_COUNT=%d' %
        len(canonical_records)
    )
    print(
        'CANONICAL_ORDER_COUNT=%d' %
        len(canonical_order)
    )
    print(
        'CANONICAL_ORDER_UNIQUE=%s' %
        yes_no(order_unique)
    )
    print(
        'CANONICAL_PART_NAMES=%s' %
        ';'.join(canonical_part_names)
    )
    print(
        'CANONICAL_PART_DISTRIBUTION=%s' %
        distribution_text(distribution)
    )
    print(
        'EXPECTED_PART_DISTRIBUTION=%s' %
        distribution_text(
            EXPECTED_INSTANCE_DISTRIBUTION
        )
    )
    print(
        'CANONICAL_NAMES_EQUAL_ACTIVE_SOURCE_NAMES=%s' %
        yes_no(canonical_name_match)
    )
    print(
        'CANONICAL_PART_DISTRIBUTION_MATCH=%s' %
        yes_no(distribution_match)
    )

    contract = (
        len(source_model.rootAssembly.instances) ==
        EXPECTED_SOURCE_INSTANCE_COUNT and
        len(active_names) ==
        EXPECTED_ACTIVE_INSTANCE_COUNT and
        len(suppressed_names) ==
        EXPECTED_SUPPRESSED_HISTORY_INSTANCE_COUNT and
        len(canonical_records) ==
        EXPECTED_ACTIVE_INSTANCE_COUNT and
        len(canonical_order) ==
        EXPECTED_ACTIVE_INSTANCE_COUNT and
        order_unique and
        canonical_part_names ==
        expected_part_names and
        canonical_name_match and
        distribution_match and
        native_string_type_pass
    )

    print(
        'CANONICAL_ACTIVE_INSTANCE_BLUEPRINT=%s' %
        (
            'PASS'
            if contract
            else
            'FAIL'
        )
    )
    print(
        'CANONICAL_ACTIVE_INSTANCE_BLUEPRINT_END'
    )

    if not contract:
        raise ControlledAssemblyBuildError(
            'CANONICAL_ACTIVE_INSTANCE_BLUEPRINT_FAILED'
        )


def apply_instance_position(
        assembly,
        instance_name,
        part_name,
        canonical_record):

    recipe_transform = (
        RECIPE_TO_SOURCE_TRANSFORM[
            part_name
        ]
    )

    recipe_rotation_angle = float(
        recipe_transform[
            'assembly_rotation_angle'
        ]
    )

    if (
            abs(recipe_rotation_angle) >
            ANGLE_ZERO_TOLERANCE):

        assembly.rotate(
            instanceList=(
                instance_name,
            ),
            axisPoint=recipe_transform[
                'assembly_rotation_axis_point'
            ],
            axisDirection=recipe_transform[
                'assembly_rotation_axis_direction'
            ],
            angle=recipe_rotation_angle,
        )

    recipe_translation = (
        recipe_transform[
            'translation'
        ]
    )

    if not vector_is_zero(
            recipe_translation):

        assembly.translate(
            instanceList=(
                instance_name,
            ),
            vector=recipe_translation,
        )

    canonical_translation = (
        canonical_record[
            'translation'
        ]
    )

    if not vector_is_zero(
            canonical_translation):

        assembly.translate(
            instanceList=(
                instance_name,
            ),
            vector=canonical_translation,
        )

    canonical_angle = float(
        canonical_record[
            'rotation_angle'
        ]
    )

    if (
            abs(canonical_angle) >
            ANGLE_ZERO_TOLERANCE):

        assembly.rotate(
            instanceList=(
                instance_name,
            ),
            axisPoint=canonical_record[
                'rotation_point'
            ],
            axisDirection=canonical_record[
                'rotation_direction'
            ],
            angle=canonical_angle,
        )


def audit_instance_vertex_closure(
        target_model,
        instance_name,
        canonical_record):

    part_name = canonical_record[
        'part_name'
    ]
    part = target_model.parts[
        part_name
    ]
    instance = (
        target_model.rootAssembly.instances[
            instance_name
        ]
    )

    if len(part.vertices) != len(instance.vertices):
        raise AssemblyPostbuildContractError(
            'PART_INSTANCE_VERTEX_COUNT_MISMATCH:' +
            instance_name
        )

    maximum_error = 0.0
    maximum_error_index = -1
    index = 0

    while index < len(part.vertices):
        expected_coordinate = (
            expected_global_coordinate(
                part_name,
                vertex_coordinate(
                    part.vertices[index]
                ),
                canonical_record,
            )
        )
        actual_coordinate = (
            vertex_coordinate(
                instance.vertices[index]
            )
        )
        error = vector_norm(
            vector_subtract(
                actual_coordinate,
                expected_coordinate,
            )
        )

        if error > maximum_error:
            maximum_error = error
            maximum_error_index = index

        index += 1

    contract = (
        maximum_error <=
        INSTANCE_VERTEX_COORDINATE_TOLERANCE
    )

    expected_coordinates = []

    for vertex in part.vertices:
        expected_coordinates.append(
            expected_global_coordinate(
                part_name,
                vertex_coordinate(vertex),
                canonical_record,
            )
        )

    actual_coordinates = []

    for vertex in instance.vertices:
        actual_coordinates.append(
            vertex_coordinate(vertex)
        )

    expected_bbox = coordinate_bbox(
        tuple(expected_coordinates)
    )
    actual_bbox = coordinate_bbox(
        tuple(actual_coordinates)
    )
    bbox_contract = bbox_matches(
        actual_bbox,
        expected_bbox,
        INSTANCE_VERTEX_COORDINATE_TOLERANCE,
    )

    print(
        'INSTANCE_POSTBUILD_AUDIT='
        'NAME:%s|PART:%s|DEPENDENT:%s|'
        'VERTEX_COUNT:%d|MAX_COORDINATE_ERROR:%.17g|'
        'MAX_ERROR_VERTEX_INDEX:%d|'
        'COORDINATE_TOLERANCE:%.17g|'
        'VERTEX_CLOSURE:%s|BBOX_CLOSURE:%s|'
        'PASS:%s' % (
            instance_name,
            part_name,
            yes_no(bool(instance.dependent)),
            len(instance.vertices),
            maximum_error,
            maximum_error_index,
            INSTANCE_VERTEX_COORDINATE_TOLERANCE,
            yes_no(contract),
            yes_no(bbox_contract),
            yes_no(
                contract and
                bbox_contract and
                bool(instance.dependent) and
                str(instance.partName) ==
                part_name
            ),
        )
    )

    if (
            not contract or
            not bbox_contract or
            not bool(instance.dependent) or
            str(instance.partName) !=
            part_name):
        raise AssemblyPostbuildContractError(
            'INSTANCE_POSTBUILD_CONTRACT_FAILED:' +
            instance_name
        )

    return maximum_error


def build_instances(
        target_model,
        canonical_records,
        canonical_order,
        created_names):

    assembly = target_model.rootAssembly

    for instance_name in canonical_order:
        canonical_record = (
            canonical_records[
                instance_name
            ]
        )
        part_name = canonical_record[
            'part_name'
        ]

        set_context(
            'CREATE_TARGET_INSTANCE',
            instance_name,
            part_name,
            'DEPENDENT_INSTANCE_FROM_TARGET_PART',
        )

        print(
            'TARGET_INSTANCE_BUILD_BEGIN=%s' %
            instance_name
        )
        print(
            'TARGET_INSTANCE_PART=%s' %
            part_name
        )
        print(
            'TARGET_INSTANCE_CANONICAL_TRANSLATION=%s' %
            vector_text(
                canonical_record[
                    'translation'
                ]
            )
        )
        print(
            'TARGET_INSTANCE_CANONICAL_ROTATION='
            'POINT:(%s)|DIRECTION:(%s)|ANGLE:%.17g' % (
                vector_text(
                    canonical_record[
                        'rotation_point'
                    ]
                ),
                vector_text(
                    canonical_record[
                        'rotation_direction'
                    ]
                ),
                canonical_record[
                    'rotation_angle'
                ],
            )
        )

        assembly.Instance(
            name=instance_name,
            part=target_model.parts[
                part_name
            ],
            dependent=ON,
        )
        created_names.append(
            instance_name
        )

        set_context(
            'POSITION_TARGET_INSTANCE',
            instance_name,
            part_name,
            'RECIPE_TO_SOURCE_THEN_CANONICAL_TRANSLATE_ROTATE',
        )

        apply_instance_position(
            assembly,
            instance_name,
            part_name,
            canonical_record,
        )

        set_context(
            'AUDIT_TARGET_INSTANCE',
            instance_name,
            part_name,
            'VERTEX_COORDINATE_AND_BBOX_CLOSURE',
        )

        maximum_error = (
            audit_instance_vertex_closure(
                target_model,
                instance_name,
                canonical_record,
            )
        )

        print(
            'TARGET_INSTANCE_BUILD_AND_AUDIT_PASS='
            '%s|MAX_COORDINATE_ERROR:%.17g' % (
                instance_name,
                maximum_error,
            )
        )


def audit_target_assembly_final(
        target_model,
        canonical_records):

    set_context(
        'AUDIT_TARGET_ASSEMBLY_FINAL',
        'NONE',
        'NONE',
        '30_INSTANCE_MEMBERSHIP_AND_EMPTY_REGION_REPOSITORIES',
    )

    assembly = target_model.rootAssembly
    actual_names = sorted_keys(
        assembly.instances
    )
    expected_names = list(
        canonical_records.keys()
    )
    expected_names.sort()
    expected_names = tuple(
        expected_names
    )

    dependent_count = 0
    part_distribution = {}

    for instance_name in actual_names:
        instance = assembly.instances[
            instance_name
        ]

        if bool(instance.dependent):
            dependent_count += 1

        part_name = str(
            instance.partName
        )

        if part_name not in part_distribution:
            part_distribution[part_name] = 0

        part_distribution[part_name] += 1

    conditions = (
        len(actual_names) ==
        EXPECTED_TARGET_INSTANCE_COUNT_AFTER,
        actual_names == expected_names,
        dependent_count ==
        EXPECTED_TARGET_INSTANCE_COUNT_AFTER,
        part_distribution ==
        EXPECTED_INSTANCE_DISTRIBUTION,
        len(assembly.referencePoints) == 0,
        len(assembly.sets) == 0,
        len(assembly.surfaces) == 0,
        len(target_model.materials) == 0,
        len(target_model.sections) == 0,
        len(target_model.constraints) == 0,
        len(target_model.interactions) == 0,
        len(target_model.loads) == 0,
        len(target_model.boundaryConditions) == 0,
    )

    labels = (
        'TARGET_INSTANCE_COUNT_30',
        'TARGET_INSTANCE_NAMES_EQUAL_CANONICAL',
        'TARGET_DEPENDENT_INSTANCE_COUNT_30',
        'TARGET_INSTANCE_PART_DISTRIBUTION_MATCH',
        'TARGET_REFERENCE_POINT_COUNT_ZERO',
        'TARGET_ASSEMBLY_SET_COUNT_ZERO',
        'TARGET_ASSEMBLY_SURFACE_COUNT_ZERO',
        'TARGET_MATERIAL_COUNT_ZERO',
        'TARGET_SECTION_COUNT_ZERO',
        'TARGET_CONSTRAINT_COUNT_ZERO',
        'TARGET_INTERACTION_COUNT_ZERO',
        'TARGET_LOAD_COUNT_ZERO',
        'TARGET_BOUNDARY_CONDITION_COUNT_ZERO',
    )

    print(
        'TARGET_ACTIVE_INSTANCE_ASSEMBLY_FINAL_AUDIT_BEGIN'
    )
    print(
        'TARGET_INSTANCE_PART_DISTRIBUTION=%s' %
        distribution_text(
            part_distribution
        )
    )

    all_pass = True
    index = 0

    while index < len(labels):
        print(
            '%s=%s' % (
                labels[index],
                yes_no(conditions[index]),
            )
        )

        if not conditions[index]:
            all_pass = False

        index += 1

    print(
        'TARGET_ACTIVE_INSTANCE_ASSEMBLY_FINAL_AUDIT=%s' %
        (
            'PASS'
            if all_pass
            else
            'FAIL'
        )
    )
    print(
        'TARGET_ACTIVE_INSTANCE_ASSEMBLY_FINAL_AUDIT_END'
    )

    if not all_pass:
        raise AssemblyPostbuildContractError(
            'TARGET_ACTIVE_INSTANCE_ASSEMBLY_FINAL_AUDIT_FAILED'
        )


def rollback_created_instances(
        target_model,
        created_names):

    print(
        'TARGET_INSTANCE_ASSEMBLY_ROLLBACK_BEGIN'
    )

    assembly = target_model.rootAssembly
    existing_created_names = []

    for instance_name in created_names:
        if instance_name in assembly.features:
            existing_created_names.append(
                instance_name
            )

    rollback_call_returned = True

    if len(existing_created_names) > 0:
        try:
            assembly.deleteFeatures(
                featureNames=tuple(
                    existing_created_names
                )
            )
        except Exception:
            rollback_call_returned = False
            traceback.print_exc()

    remaining_instance_count = len(
        assembly.instances
    )
    remaining_created_names = []

    for instance_name in created_names:
        if (
                instance_name in assembly.instances or
                instance_name in assembly.features):
            remaining_created_names.append(
                instance_name
            )

    target_part_names = sorted_keys(
        target_model.parts
    )
    expected_part_names = list(
        ACTIVE_CORE_PART_NAMES
    )
    expected_part_names.sort()
    expected_part_names = tuple(
        expected_part_names
    )

    rollback_pass = (
        rollback_call_returned and
        remaining_instance_count == 0 and
        len(remaining_created_names) == 0 and
        target_part_names == expected_part_names
    )

    print(
        'ROLLBACK_DELETEFEATURES_CALL_RETURNED=%s' %
        yes_no(rollback_call_returned)
    )
    print(
        'TARGET_INSTANCE_COUNT_AFTER_ROLLBACK=%d' %
        remaining_instance_count
    )
    print(
        'CREATED_INSTANCE_FEATURES_REMAINING=%d' %
        len(remaining_created_names)
    )
    print(
        'TARGET_SIX_PART_GEOMETRY_RETAINED=%s' %
        yes_no(
            target_part_names ==
            expected_part_names
        )
    )
    print(
        'TARGET_INSTANCE_ASSEMBLY_ROLLBACK=%s' %
        (
            'PASS'
            if rollback_pass
            else
            'FAIL'
        )
    )
    print(
        'TARGET_INSTANCE_ASSEMBLY_ROLLBACK_END'
    )

    return rollback_pass


def print_header():
    print(
        'UCFT_STAGE1B_T120_ACTIVE_INSTANCE_ASSEMBLY_'
        'CONTROLLED_BUILD_AND_POSTBUILD_AUDIT_BEGIN'
    )
    print(
        'SCRIPT_NAME=%s' %
        SCRIPT_NAME
    )
    print(
        'SCRIPT_REVISION=%d' %
        SCRIPT_REVISION
    )
    print(
        'SCRIPT_BUILD_MARKER=%s' %
        SCRIPT_BUILD_MARKER
    )
    print(
        'SOURCE_MODEL_NAME=%s' %
        SOURCE_MODEL_NAME
    )
    print(
        'TARGET_MODEL_NAME=%s' %
        TARGET_MODEL_NAME
    )
    print(
        'CANONICAL_INSTANCE_BLUEPRINT_SOURCE=%s' %
        CANONICAL_INPUT_PATH
    )
    print(
        'CANONICAL_INSTANCE_BLUEPRINT_EXPECTED_COUNT=%d' %
        EXPECTED_ACTIVE_INSTANCE_COUNT
    )
    print(
        'TARGET_INSTANCE_DEPENDENCY=DEPENDENT_ON'
    )
    print(
        'INSTANCE_POSITION_OPERATION_ORDER='
        'RECIPE_ROTATE;RECIPE_TRANSLATE;'
        'CANONICAL_TRANSLATE;CANONICAL_ROTATE'
    )
    print(
        'CANONICAL_INPUT_POSITION_RULE='
        'TRANSLATION_BEFORE_ROTATION'
    )
    print(
        'CANONICAL_TEXT_DECODE=%s' %
        CANONICAL_TEXT_DECODE
    )
    print(
        'CANONICAL_NAME_ENCODING=%s' %
        CANONICAL_NAME_ENCODING
    )
    print(
        'ABAQUS_REPOSITORY_KEY_TYPE=%s' %
        ABAQUS_REPOSITORY_KEY_TYPE
    )
    print(
        'REV1_FAILURE_CLASS='
        'UNICODE_USED_AS_ABAQUS_REPOSITORY_KEY'
    )
    print(
        'REV2_CHANGE_SCOPE='
        'CANONICAL_INSTANCE_AND_PART_NAME_TYPE_ONLY'
    )
    print(
        'RECIPE_TO_SOURCE_TRANSFORM_COMPOSITION=REQUIRED'
    )
    print(
        'DB_RECIPE_ROTATION='
        'AXIS_POINT:(0,0,0)|AXIS_DIRECTION:(1,1,1)|ANGLE:120'
    )
    print(
        'SOURCE_MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'TARGET_PART_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'TARGET_INSTANCE_CREATION_AUTHORIZED=YES'
    )
    print(
        'TARGET_REFERENCE_POINT_CREATION_AUTHORIZED=NO'
    )
    print(
        'TARGET_SET_SURFACE_CREATION_AUTHORIZED=NO'
    )
    print(
        'MATERIAL_SECTION_ASSIGNMENT_AUTHORIZED=NO'
    )
    print(
        'MESH_CREATION_AUTHORIZED=NO'
    )
    print(
        'STEP_LOAD_INTERACTION_CONSTRAINT_CREATION_AUTHORIZED=NO'
    )
    print(
        'JOB_CREATION_AUTHORIZED=NO'
    )
    print(
        'INPUT_WRITE_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )
    print(
        'FAILURE_ROLLBACK_SCOPE=CREATED_INSTANCE_FEATURES_ONLY'
    )
    print(
        'TARGET_MODEL_DELETION_AUTHORIZED=NO'
    )
    print(
        'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
    )


def print_failure():
    print(
        'UCFT_STAGE1B_T120_ACTIVE_INSTANCE_ASSEMBLY_'
        'CONTROLLED_BUILD_AND_POSTBUILD_AUDIT_FAILED'
    )
    print(
        'FAILED_STAGE=%s' %
        CURRENT_STAGE
    )
    print(
        'FAILED_INSTANCE_NAME=%s' %
        CURRENT_INSTANCE_NAME
    )
    print(
        'FAILED_PART_NAME=%s' %
        CURRENT_PART_NAME
    )
    print(
        'FAILED_DETAIL=%s' %
        CURRENT_DETAIL
    )
    print(
        'ORIGINAL_TRACEBACK_BEGIN'
    )
    traceback.print_exc()
    print(
        'ORIGINAL_TRACEBACK_END'
    )


def main():
    before_source_snapshot = None
    created_names = []
    target_model = None

    print_header()

    try:
        validate_environment()

        source_model = mdb.models[
            SOURCE_MODEL_NAME
        ]
        target_model = mdb.models[
            TARGET_MODEL_NAME
        ]

        before_source_snapshot = (
            source_snapshot()
        )

        validate_target_precondition(
            target_model
        )

        set_context(
            'PARSE_CANONICAL_BLUEPRINT',
            'NONE',
            'NONE',
            'LOCKED_T120_CANONICAL_INPUT',
        )

        canonical_records, canonical_order = (
            parse_canonical_instance_blueprint(
                CANONICAL_INPUT_PATH
            )
        )

        validate_canonical_blueprint(
            source_model,
            canonical_records,
            canonical_order,
        )

        set_context(
            'BUILD_TARGET_ACTIVE_INSTANCE_ASSEMBLY',
            'NONE',
            'NONE',
            'CREATE_30_DEPENDENT_INSTANCES',
        )

        build_instances(
            target_model,
            canonical_records,
            canonical_order,
            created_names,
        )

        audit_target_assembly_final(
            target_model,
            canonical_records,
        )

        after_source_snapshot = (
            source_snapshot()
        )
        source_unchanged = (
            compare_source_snapshots(
                before_source_snapshot,
                after_source_snapshot,
            )
        )

        if not source_unchanged:
            raise AssemblyPostbuildContractError(
                'SOURCE_MODEL_CHANGED_DURING_ASSEMBLY_BUILD'
            )

        print(
            'UCFT_STAGE1B_T120_ACTIVE_INSTANCE_ASSEMBLY_'
            'CONTROLLED_BUILD_AND_POSTBUILD_AUDIT_'
            'COMPLETED_SUCCESSFULLY'
        )
        print(
            'TARGET_MODEL_RETAINED_IN_CURRENT_SESSION=YES'
        )
        print(
            'MDB_SAVE_ACTION_BY_THIS_SCRIPT=NO'
        )
        print(
            'TARGET_PART_COUNT=6'
        )
        print(
            'TARGET_ACTIVE_INSTANCE_COUNT=30'
        )
        print(
            'TARGET_DEPENDENT_INSTANCE_COUNT=30'
        )
        print(
            'TARGET_REFERENCE_POINT_COUNT=0'
        )
        print(
            'TARGET_ASSEMBLY_SET_COUNT=0'
        )
        print(
            'TARGET_ASSEMBLY_SURFACE_COUNT=0'
        )
        print(
            'TARGET_MATERIAL_COUNT=0'
        )
        print(
            'TARGET_SECTION_COUNT=0'
        )
        print(
            'ALL_30_TARGET_INSTANCE_CANONICAL_POSITION_CONTRACTS=PASS'
        )
        print(
            'SOURCE_READ_ONLY_INVARIANTS_FINAL=PASS'
        )
        print(
            'T120_ACTIVE_INSTANCE_ASSEMBLY_STAGE=PASS'
        )
        print(
            'T120_REFERENCE_POINT_AND_ASSEMBLY_REGION_BUILD_AUTHORIZED=YES'
        )
        print(
            'T120_MATERIAL_SECTION_MESH_BUILD_AUTHORIZED=NO'
        )
        print(
            'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
        )
        print(
            'NEXT_STEP=GENERATE_CONTROLLED_T120_REFERENCE_POINT_'
            'AND_ASSEMBLY_REGION_BLUEPRINT_BUILD'
        )
        print(
            'UCFT_STAGE1B_T120_ACTIVE_INSTANCE_ASSEMBLY_'
            'CONTROLLED_BUILD_AND_POSTBUILD_AUDIT_END'
        )
        print(
            'SCRIPT_END=NORMAL'
        )

    except Exception:
        print_failure()

        rollback_pass = False

        if target_model is not None:
            rollback_pass = (
                rollback_created_instances(
                    target_model,
                    created_names,
                )
            )

        source_unchanged = False

        if before_source_snapshot is not None:
            try:
                source_unchanged = (
                    compare_source_snapshots(
                        before_source_snapshot,
                        source_snapshot(),
                    )
                )
            except Exception:
                source_unchanged = False

        print(
            'SOURCE_READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' %
            (
                'PASS'
                if source_unchanged
                else
                'NOT_PROVEN'
            )
        )
        print(
            'TARGET_INSTANCE_ASSEMBLY_ROLLBACK_AFTER_FAILURE=%s' %
            (
                'PASS'
                if rollback_pass
                else
                'FAIL'
            )
        )
        print(
            'TARGET_SIX_PART_GEOMETRY_RETAINED_AFTER_FAILURE=%s' %
            (
                'PASS'
                if rollback_pass
                else
                'NOT_PROVEN'
            )
        )
        print(
            'T120_ACTIVE_INSTANCE_ASSEMBLY_STAGE=FAILED_SAFE'
        )
        print(
            'T120_REFERENCE_POINT_AND_ASSEMBLY_REGION_BUILD_AUTHORIZED=NO'
        )
        print(
            'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
        )

        if (
                source_unchanged and
                rollback_pass):
            print(
                'SCRIPT_END=NORMAL_AFTER_SAFE_INSTANCE_ROLLBACK'
            )
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_'
                'WITH_PARTIAL_SAFETY_EVALUATION'
            )


main()

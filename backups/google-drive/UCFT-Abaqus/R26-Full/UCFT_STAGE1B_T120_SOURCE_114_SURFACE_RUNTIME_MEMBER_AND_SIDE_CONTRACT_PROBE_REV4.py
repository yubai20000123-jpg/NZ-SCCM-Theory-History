# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import BOTH_SIDES
import hashlib
import math
import os
import sys
import traceback


SCRIPT_NAME = (
    'UCFT_STAGE1B_T120_SOURCE_114_SURFACE_'
    'RUNTIME_MEMBER_AND_SIDE_CONTRACT_PROBE_REV4.py'
)
SCRIPT_REVISION = 4
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1B_T120_SURFACE_RUNTIME_R4_'
    'STRICT_FACE_MAPPING_RESIDUAL_DIAGNOSTIC_'
    'WITHOUT_TOLERANCE_RELAXATION'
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

EXPECTED_TARGET_PART_COUNT = 6
EXPECTED_TARGET_INSTANCE_COUNT = 30
EXPECTED_TARGET_REFERENCE_POINT_COUNT = 2
EXPECTED_TARGET_RP_ALIAS_SET_COUNT = 5
EXPECTED_TARGET_ASSEMBLY_SURFACE_COUNT = 0

EXPECTED_SOURCE_REFERENCE_POINT_COUNT = 2
EXPECTED_SOURCE_ASSEMBLY_SET_COUNT = 6
EXPECTED_SOURCE_ASSEMBLY_SURFACE_COUNT = 114
EXPECTED_REMAINING_SOURCE_SET_COUNT = 4
EXPECTED_REMAINING_SOURCE_SET_NAMES = (
    'C',
    'C-S-1',
    'C-S-2',
    'PBL',
)
EXPECTED_SOURCE_RP_SET_NAMES = (
    'RP1',
    'RP2',
)
EXPECTED_CANONICAL_UNIQUE_SURFACE_COUNT = 116
EXPECTED_CANONICAL_ONLY_SURFACE_COUNT = 2
EXPECTED_SOURCE_ONLY_SURFACE_COUNT = 0

EXPECTED_CANONICAL_ONLY_SURFACE_NAMES = (
    '_PickedSurf1909',
    '_PickedSurf1911',
)

PRIOR_BLUEPRINT_AUDIT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1B_T120_REMAINING_ASSEMBLY_SET_'
    r'AND_SURFACE_CANONICAL_BLUEPRINT_'
    r'READ_ONLY_AUDIT_REV3.py'
)
PRIOR_BLUEPRINT_AUDIT_SIZE = 43550
PRIOR_BLUEPRINT_AUDIT_SHA256 = (
    'f4fecf484aa618eca124e9d61693639f'
    'f445ed2a26beb7ad0ba18bd52d58c565'
)

COORDINATE_TOLERANCE = 1.0e-8
LENGTH_TOLERANCE = 1.0e-8
AREA_TOLERANCE = 1.0e-6
NORMAL_TOLERANCE = 1.0e-10
MAX_DIFFERENCE_PREVIEW = 5

MAPPING_DIAGNOSTIC_TOP_K = 3
MAPPING_DIAGNOSTIC_COORDINATE_CEILING = 1.0e-6
MAPPING_DIAGNOSTIC_AREA_CEILING = 1.0e-6
MAPPING_DIAGNOSTIC_NORMAL_CEILING = 1.0e-8

RP_ALIAS_SET_NAMES = (
    'RP1',
    'RP2',
    '_PickedSet1910',
    '_PickedSet1912',
    '_PickedSet2094',
)

CURRENT_STAGE = 'INITIALIZATION'
CURRENT_OBJECT_NAME = 'NONE'
CURRENT_DETAIL = 'NONE'


class SurfaceRuntimeProbeError(Exception):
    pass


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def set_context(
        stage,
        object_name,
        detail):

    global CURRENT_STAGE
    global CURRENT_OBJECT_NAME
    global CURRENT_DETAIL

    CURRENT_STAGE = stage
    CURRENT_OBJECT_NAME = object_name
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
        'sha256': hashlib.sha256(
            data
        ).hexdigest(),
    }


def exact_file_contract(
        path,
        expected_size,
        expected_sha256):

    signature = file_signature(path)
    result = (
        signature['exists'] and
        signature['size'] ==
        expected_size and
        signature['sha256'] ==
        expected_sha256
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
            yes_no(
                signature['size'] ==
                expected_size
            ),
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


def abaqus_repository_key(value):
    try:
        encoded = value.encode('ascii')
    except Exception:
        raise SurfaceRuntimeProbeError(
            'CANONICAL_NAME_NOT_ASCII'
        )

    if sys.version_info[0] < 3:
        return encoded

    return encoded.decode('ascii')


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
            return abaqus_repository_key(
                pieces[1].strip()
            )

        index += 1

    return 'NONE'


def keyword_has_flag(
        line,
        flag_name):

    target = flag_name.strip().upper()
    fragments = line.split(',')
    index = 1

    while index < len(fragments):
        current = (
            fragments[index]
            .strip()
            .upper()
        )

        if current == target:
            return True

        index += 1

    return False


def split_member_tokens(line):
    values = []

    for fragment in line.split(','):
        stripped = fragment.strip()

        if stripped:
            values.append(
                abaqus_repository_key(
                    stripped
                )
            )

    return tuple(values)


def append_set_block(
        set_blocks,
        set_name,
        keyword_type,
        instance_name,
        generate_flag,
        member_lines):

    if set_name not in set_blocks:
        set_blocks[set_name] = []

    set_blocks[set_name].append({
        'keyword_type': keyword_type,
        'instance_name': instance_name,
        'generate': generate_flag,
        'member_lines': tuple(member_lines),
    })


def append_surface_block(
        surface_blocks,
        surface_name,
        surface_type,
        member_lines):

    if surface_name in surface_blocks:
        raise SurfaceRuntimeProbeError(
            'DUPLICATE_CANONICAL_SURFACE_NAME:' +
            surface_name
        )

    surface_blocks[surface_name] = {
        'surface_type': surface_type,
        'member_lines': tuple(member_lines),
    }


def parse_canonical_region_blueprint(path):
    data = read_binary(path)

    try:
        text = data.decode('latin-1')
    except Exception:
        raise SurfaceRuntimeProbeError(
            'CANONICAL_INPUT_LATIN1_DECODE_FAILED'
        )

    lines = text.splitlines()

    part_depth = 0
    assembly_depth = 0
    instance_depth = 0

    current_block = 'NONE'
    current_name = 'NONE'
    current_keyword_type = 'NONE'
    current_instance_name = 'NONE'
    current_generate = False
    current_surface_type = 'ELEMENT'
    current_member_lines = []

    set_blocks = {}
    surface_blocks = {}

    set_block_count = 0
    surface_block_count = 0

    def finalize_current():
        if current_block == 'SET':
            append_set_block(
                set_blocks,
                current_name,
                current_keyword_type,
                current_instance_name,
                current_generate,
                current_member_lines,
            )
        elif current_block == 'SURFACE':
            append_surface_block(
                surface_blocks,
                current_name,
                current_surface_type,
                current_member_lines,
            )

    for raw_line in lines:
        stripped = raw_line.strip()

        if not stripped:
            continue
        if stripped.startswith('**'):
            continue

        if stripped.startswith('*'):
            finalize_current()

            current_block = 'NONE'
            current_name = 'NONE'
            current_keyword_type = 'NONE'
            current_instance_name = 'NONE'
            current_generate = False
            current_surface_type = 'ELEMENT'
            current_member_lines = []

            current_keyword = keyword_name(
                stripped
            )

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

            if current_keyword == 'INSTANCE':
                instance_depth += 1
                continue

            if current_keyword == 'END INSTANCE':
                instance_depth -= 1
                continue

            at_assembly_level = (
                assembly_depth > 0 and
                part_depth == 0 and
                instance_depth == 0
            )

            if (
                    current_keyword in (
                        'NSET',
                        'ELSET',
                    ) and
                    at_assembly_level):

                set_name = keyword_parameter(
                    stripped,
                    current_keyword,
                )

                if set_name == 'NONE':
                    raise SurfaceRuntimeProbeError(
                        'CANONICAL_ASSEMBLY_SET_NAME_MISSING'
                    )

                current_block = 'SET'
                current_name = set_name
                current_keyword_type = current_keyword
                current_instance_name = (
                    keyword_parameter(
                        stripped,
                        'INSTANCE',
                    )
                )
                current_generate = (
                    keyword_has_flag(
                        stripped,
                        'GENERATE',
                    )
                )
                set_block_count += 1
                continue

            if (
                    current_keyword == 'SURFACE' and
                    at_assembly_level):

                surface_name = keyword_parameter(
                    stripped,
                    'NAME',
                )

                if surface_name == 'NONE':
                    raise SurfaceRuntimeProbeError(
                        'CANONICAL_ASSEMBLY_SURFACE_NAME_MISSING'
                    )

                surface_type = keyword_parameter(
                    stripped,
                    'TYPE',
                )

                if surface_type == 'NONE':
                    surface_type = 'ELEMENT'

                current_block = 'SURFACE'
                current_name = surface_name
                current_surface_type = (
                    surface_type.upper()
                )
                surface_block_count += 1
                continue

            continue

        if current_block in (
                'SET',
                'SURFACE',
        ):
            current_member_lines.append(
                split_member_tokens(
                    stripped
                )
            )

    finalize_current()

    if (
            part_depth != 0 or
            assembly_depth != 0 or
            instance_depth != 0):
        raise SurfaceRuntimeProbeError(
            'CANONICAL_SCOPE_DEPTH_NOT_CLOSED'
        )

    return {
        'set_block_count': set_block_count,
        'surface_block_count':
            surface_block_count,
        'set_blocks': set_blocks,
        'surface_blocks': surface_blocks,
    }


def source_snapshot():
    model = mdb.models[
        SOURCE_MODEL_NAME
    ]
    assembly = model.rootAssembly

    feature_records = []

    for name in sorted_keys(
            assembly.features):
        feature_records.append(
            (
                name,
                bool(
                    assembly.features[
                        name
                    ].isSuppressed()
                ),
            )
        )

    return (
        str(mdb.pathName),
        os.getcwd(),
        sorted_keys(mdb.jobs),
        sorted_keys(model.parts),
        sorted_keys(assembly.instances),
        tuple(feature_records),
        sorted_keys(
            assembly.referencePoints
        ),
        sorted_keys(assembly.sets),
        sorted_keys(assembly.surfaces),
        sorted_keys(model.constraints),
        sorted_keys(model.interactions),
        sorted_keys(model.loads),
        sorted_keys(
            model.boundaryConditions
        ),
    )


def target_snapshot():
    model = mdb.models[
        TARGET_MODEL_NAME
    ]
    assembly = model.rootAssembly

    instance_records = []

    for name in sorted_keys(
            assembly.instances):
        instance = assembly.instances[name]

        instance_records.append(
            (
                name,
                str(instance.partName),
                bool(instance.dependent),
            )
        )

    return (
        sorted_keys(model.parts),
        tuple(instance_records),
        sorted_keys(
            assembly.referencePoints
        ),
        sorted_keys(assembly.sets),
        sorted_keys(assembly.surfaces),
        sorted_keys(model.materials),
        sorted_keys(model.sections),
        sorted_keys(model.constraints),
        sorted_keys(model.interactions),
        sorted_keys(model.loads),
        sorted_keys(
            model.boundaryConditions
        ),
        sorted_keys(model.steps),
    )


def compare_snapshots(
        before_value,
        after_value,
        label):

    match_value = (
        before_value ==
        after_value
    )

    print(
        '%s=%s' % (
            label,
            yes_no(match_value),
        )
    )

    return match_value


def validate_environment():
    set_context(
        'VALIDATE_ENVIRONMENT',
        'NONE',
        'EXACT_PATH_MODELS_AND_CANONICAL_INPUT',
    )

    cae_match = (
        normalize_path(
            str(mdb.pathName)
        ) ==
        normalize_path(
            EXPECTED_CAE_PATH
        )
    )
    working_directory_match = (
        normalize_path(
            os.getcwd()
        ) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY
        )
    )
    source_present = (
        SOURCE_MODEL_NAME in mdb.models
    )
    target_present = (
        TARGET_MODEL_NAME in mdb.models
    )

    print(
        'T120_REMAINING_REGION_BLUEPRINT_ENVIRONMENT_BEGIN'
    )
    print(
        'EXACT_CAE_PATH_MATCH=%s' %
        yes_no(cae_match)
    )
    print(
        'EXACT_WORKING_DIRECTORY_MATCH=%s' %
        yes_no(
            working_directory_match
        )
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

    contract = (
        cae_match and
        working_directory_match and
        source_present and
        target_present and
        canonical_pass
    )

    print(
        'T120_REMAINING_REGION_BLUEPRINT_ENVIRONMENT=%s' %
        (
            'PASS'
            if contract
            else
            'FAIL'
        )
    )
    print(
        'T120_REMAINING_REGION_BLUEPRINT_ENVIRONMENT_END'
    )

    if not contract:
        raise SurfaceRuntimeProbeError(
            'ENVIRONMENT_CONTRACT_FAILED'
        )


def validate_target_precondition(
        target_model):

    set_context(
        'VALIDATE_TARGET_PRECONDITION',
        'NONE',
        'SIX_PART_THIRTY_INSTANCE_TWO_RP_FIVE_SET_STAGE',
    )

    assembly = target_model.rootAssembly
    dependent_count = 0

    for name in assembly.instances.keys():
        if bool(
                assembly.instances[
                    name
                ].dependent):
            dependent_count += 1

    actual_set_names = sorted_keys(
        assembly.sets
    )
    expected_set_names = list(
        RP_ALIAS_SET_NAMES
    )
    expected_set_names.sort()
    expected_set_names = tuple(
        expected_set_names
    )

    conditions = (
        len(target_model.parts) ==
        EXPECTED_TARGET_PART_COUNT,
        len(assembly.instances) ==
        EXPECTED_TARGET_INSTANCE_COUNT,
        dependent_count ==
        EXPECTED_TARGET_INSTANCE_COUNT,
        len(assembly.referencePoints) ==
        EXPECTED_TARGET_REFERENCE_POINT_COUNT,
        len(actual_set_names) ==
        EXPECTED_TARGET_RP_ALIAS_SET_COUNT,
        actual_set_names ==
        expected_set_names,
        len(assembly.surfaces) ==
        EXPECTED_TARGET_ASSEMBLY_SURFACE_COUNT,
        len(target_model.materials) == 0,
        len(target_model.sections) == 0,
        len(target_model.constraints) == 0,
        len(target_model.interactions) == 0,
        len(target_model.loads) == 0,
        len(target_model.boundaryConditions) == 0,
        len(target_model.steps) == 1,
    )

    labels = (
        'TARGET_PART_COUNT_6',
        'TARGET_INSTANCE_COUNT_30',
        'TARGET_DEPENDENT_INSTANCE_COUNT_30',
        'TARGET_REFERENCE_POINT_COUNT_2',
        'TARGET_RP_ALIAS_SET_COUNT_5',
        'TARGET_RP_ALIAS_SET_NAMES_EXACT',
        'TARGET_ASSEMBLY_SURFACE_COUNT_ZERO',
        'TARGET_MATERIAL_COUNT_ZERO',
        'TARGET_SECTION_COUNT_ZERO',
        'TARGET_CONSTRAINT_COUNT_ZERO',
        'TARGET_INTERACTION_COUNT_ZERO',
        'TARGET_LOAD_COUNT_ZERO',
        'TARGET_BOUNDARY_CONDITION_COUNT_ZERO',
        'TARGET_INITIAL_STEP_ONLY',
    )

    print(
        'TARGET_REMAINING_REGION_BLUEPRINT_PRECONDITION_BEGIN'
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
        'TARGET_REMAINING_REGION_BLUEPRINT_PRECONDITION=%s' %
        (
            'PASS'
            if all_pass
            else
            'FAIL'
        )
    )
    print(
        'TARGET_REMAINING_REGION_BLUEPRINT_PRECONDITION_END'
    )

    if not all_pass:
        raise SurfaceRuntimeProbeError(
            'TARGET_PRECONDITION_FAILED'
        )


def remaining_source_set_names(
        source_assembly):

    source_set_names = list(
        source_assembly.sets.keys()
    )
    source_set_names.sort()

    remaining = []

    for name in source_set_names:
        if name not in RP_ALIAS_SET_NAMES:
            remaining.append(name)

    return tuple(remaining)


def combined_set_member_line_count(
        blocks):

    count = 0

    for block in blocks:
        count += len(
            block['member_lines']
        )

    return count


def canonical_surface_reference_record(
        member_tokens,
        active_instance_names,
        canonical_set_names):

    if len(member_tokens) <= 0:
        return {
            'valid': False,
            'reference_name': 'NONE',
            'side_token': 'NONE',
            'reference_class':
                'EMPTY_MEMBER_RECORD',
            'resolved': False,
        }

    reference_name = member_tokens[0]
    side_token = 'NONE'

    if len(member_tokens) >= 2:
        side_token = member_tokens[1]

    reference_class = 'UNQUALIFIED_REFERENCE'
    resolved = False

    if '.' in reference_name:
        instance_name = (
            reference_name
            .split('.', 1)[0]
        )
        reference_class = (
            'INSTANCE_QUALIFIED_REFERENCE'
        )
        resolved = (
            instance_name in
            active_instance_names
        )
    elif reference_name in canonical_set_names:
        reference_class = (
            'ASSEMBLY_SET_REFERENCE'
        )
        resolved = True
    else:
        reference_class = (
            'UNQUALIFIED_NONREPOSITORY_REFERENCE'
        )
        resolved = True

    return {
        'valid': True,
        'reference_name': reference_name,
        'side_token': side_token,
        'reference_class': reference_class,
        'resolved': resolved,
    }



def text_value(value):
    if isinstance(value, tuple):
        if len(value) == 1:
            return str(value[0])
    return str(value)


def coordinate3(value):
    direct = value

    if (
            isinstance(direct, tuple) and
            len(direct) > 0 and
            isinstance(direct[0], tuple)):
        direct = direct[0]

    if not isinstance(direct, tuple):
        raise SurfaceRuntimeProbeError(
            'COORDINATE_NOT_TUPLE'
        )

    if len(direct) != 3:
        raise SurfaceRuntimeProbeError(
            'COORDINATE_NOT_LENGTH_THREE'
        )

    return (
        float(direct[0]),
        float(direct[1]),
        float(direct[2]),
    )


def vector_subtract(left, right):
    return (
        left[0] - right[0],
        left[1] - right[1],
        left[2] - right[2],
    )


def vector_dot(left, right):
    return (
        left[0] * right[0] +
        left[1] * right[1] +
        left[2] * right[2]
    )


def vector_length(vector):
    return math.sqrt(
        vector_dot(vector, vector)
    )


def unit_vector(vector):
    length_value = vector_length(vector)

    if length_value <= 0.0:
        raise SurfaceRuntimeProbeError(
            'ZERO_LENGTH_VECTOR'
        )

    return (
        vector[0] / length_value,
        vector[1] / length_value,
        vector[2] / length_value,
    )


def canonical_normal(vector):
    result = unit_vector(vector)
    flip = False
    index = 0

    while index < 3:
        if abs(result[index]) > NORMAL_TOLERANCE:
            if result[index] < 0.0:
                flip = True
            break
        index += 1

    if flip:
        return (
            -result[0],
            -result[1],
            -result[2],
        )

    return result


def scalar_close(left, right, tolerance):
    return abs(float(left) - float(right)) <= tolerance


def vector_close(left, right, tolerance):
    return (
        scalar_close(left[0], right[0], tolerance) and
        scalar_close(left[1], right[1], tolerance) and
        scalar_close(left[2], right[2], tolerance)
    )


def coordinate_sequence_close(
        left_values,
        right_values,
        tolerance):

    if len(left_values) != len(right_values):
        return False

    index = 0

    while index < len(left_values):
        if not vector_close(
                left_values[index],
                right_values[index],
                tolerance):
            return False
        index += 1

    return True


def quantize(value, tolerance):
    return int(
        round(
            float(value) /
            float(tolerance)
        )
    )


def quantized_coordinate(value, tolerance):
    return (
        quantize(value[0], tolerance),
        quantize(value[1], tolerance),
        quantize(value[2], tolerance),
    )


def sha256_text_lines(lines):
    normalized = []

    for line in lines:
        normalized.append(str(line))

    normalized.sort()
    payload = ('\n'.join(normalized)).encode('ascii')
    return hashlib.sha256(payload).hexdigest()


def tuple_records_sha256(records):
    lines = []

    for record in records:
        values = []

        for value in record:
            values.append(str(value))

        lines.append('|'.join(values))

    return sha256_text_lines(lines)


def numeric_token_or_none(token):
    try:
        return int(token)
    except Exception:
        return None


def qualified_label_or_none(token):
    if '.' not in token:
        return None

    pieces = token.rsplit('.', 1)

    if len(pieces) != 2:
        return None

    label_value = numeric_token_or_none(
        pieces[1]
    )

    if label_value is None:
        return None

    return (
        pieces[0],
        label_value,
    )


def expand_canonical_set(
        set_name,
        keyword_type,
        set_blocks,
        active_stack):

    stack_key = (
        set_name,
        keyword_type,
    )

    if stack_key in active_stack:
        raise SurfaceRuntimeProbeError(
            'CANONICAL_SET_RECURSION:' +
            set_name
        )

    if set_name not in set_blocks:
        return {
            'records': tuple(),
            'unresolved': (
                'SET_NOT_FOUND:' + set_name,
            ),
        }

    next_stack = list(active_stack)
    next_stack.append(stack_key)

    records = []
    unresolved = []

    for block in set_blocks[set_name]:
        if block['keyword_type'] != keyword_type:
            continue

        instance_name = block['instance_name']

        if block['generate']:
            for member_line in block['member_lines']:
                if len(member_line) % 3 != 0:
                    unresolved.append(
                        'GENERATE_TOKEN_COUNT:' +
                        set_name
                    )
                    continue

                token_index = 0

                while token_index < len(member_line):
                    start_value = numeric_token_or_none(
                        member_line[token_index]
                    )
                    end_value = numeric_token_or_none(
                        member_line[token_index + 1]
                    )
                    step_value = numeric_token_or_none(
                        member_line[token_index + 2]
                    )

                    if (
                            start_value is None or
                            end_value is None or
                            step_value is None or
                            step_value <= 0 or
                            instance_name == 'NONE'):
                        unresolved.append(
                            'GENERATE_RECORD_UNRESOLVED:' +
                            set_name
                        )
                    else:
                        label_value = start_value

                        while label_value <= end_value:
                            records.append(
                                (
                                    instance_name,
                                    label_value,
                                )
                            )
                            label_value += step_value

                    token_index += 3

            continue

        for member_line in block['member_lines']:
            for token in member_line:
                numeric_value = numeric_token_or_none(
                    token
                )

                if numeric_value is not None:
                    if instance_name == 'NONE':
                        unresolved.append(
                            'UNQUALIFIED_NUMERIC_LABEL:' +
                            set_name + ':' + token
                        )
                    else:
                        records.append(
                            (
                                instance_name,
                                numeric_value,
                            )
                        )
                    continue

                qualified_value = qualified_label_or_none(
                    token
                )

                if qualified_value is not None:
                    records.append(
                        qualified_value
                    )
                    continue

                nested = expand_canonical_set(
                    token,
                    keyword_type,
                    set_blocks,
                    tuple(next_stack),
                )

                for record in nested['records']:
                    records.append(record)

                for unresolved_record in nested[
                        'unresolved']:
                    unresolved.append(
                        unresolved_record
                    )

    records = list(set(records))
    records.sort()
    unresolved = list(set(unresolved))
    unresolved.sort()

    return {
        'records': tuple(records),
        'unresolved': tuple(unresolved),
    }


def normalize_canonical_side_token(token):
    value = str(token).strip().upper()

    if value.startswith('FACE'):
        suffix = value[4:]

        if suffix in (
                '1', '2', '3',
                '4', '5', '6'):
            return 'S' + suffix

    if value in (
            'SIDE1',
            'SPOS'):
        return 'SPOS'

    if value in (
            'SIDE2',
            'SNEG'):
        return 'SNEG'

    if value in (
            'END1',
            'E1'):
        return 'E1'

    if value in (
            'END2',
            'E2'):
        return 'E2'

    if value.startswith('S'):
        return value

    if value.startswith('E'):
        return value

    return value


def expand_canonical_surface(
        surface_name,
        surface_blocks,
        set_blocks):

    if surface_name not in surface_blocks:
        return {
            'records': tuple(),
            'unresolved': (
                'SURFACE_NOT_FOUND:' +
                surface_name,
            ),
        }

    surface_record = surface_blocks[
        surface_name
    ]
    records = []
    unresolved = []

    for member_line in surface_record[
            'member_lines']:
        if len(member_line) < 2:
            unresolved.append(
                'SURFACE_MEMBER_TOO_SHORT:' +
                surface_name
            )
            continue

        reference_name = member_line[0]
        side_token = normalize_canonical_side_token(
            member_line[1]
        )

        if reference_name in set_blocks:
            expanded = expand_canonical_set(
                reference_name,
                'ELSET',
                set_blocks,
                tuple(),
            )

            for record in expanded['records']:
                records.append(
                    (
                        record[0],
                        record[1],
                        side_token,
                    )
                )

            for unresolved_record in expanded[
                    'unresolved']:
                unresolved.append(
                    unresolved_record
                )

            continue

        qualified_value = qualified_label_or_none(
            reference_name
        )

        if qualified_value is not None:
            records.append(
                (
                    qualified_value[0],
                    qualified_value[1],
                    side_token,
                )
            )
            continue

        unresolved.append(
            'SURFACE_REFERENCE_UNRESOLVED:' +
            surface_name + ':' +
            reference_name
        )

    records = list(set(records))
    records.sort()
    unresolved = list(set(unresolved))
    unresolved.sort()

    return {
        'records': tuple(records),
        'unresolved': tuple(unresolved),
    }


def runtime_node_records(nodes):
    records = []

    for node in nodes:
        records.append(
            (
                text_value(node.instanceName),
                int(node.label),
            )
        )

    records = list(set(records))
    records.sort()
    return tuple(records)


def runtime_element_records(elements):
    records = []

    for element in elements:
        records.append(
            (
                text_value(element.instanceName),
                int(element.label),
            )
        )

    records = list(set(records))
    records.sort()
    return tuple(records)


def difference_preview(
        left_records,
        right_records,
        left_label,
        right_label):

    left_only = list(
        set(left_records) -
        set(right_records)
    )
    right_only = list(
        set(right_records) -
        set(left_records)
    )
    left_only.sort()
    right_only.sort()

    print(
        'RECORD_DIFFERENCE_COUNTS='
        '%s_ONLY:%d|%s_ONLY:%d' % (
            left_label,
            len(left_only),
            right_label,
            len(right_only),
        )
    )

    index = 0

    while (
            index < len(left_only) and
            index < MAX_DIFFERENCE_PREVIEW):
        print(
            'RECORD_DIFFERENCE_PREVIEW='
            'CLASS:%s_ONLY|RECORD:%s' % (
                left_label,
                str(left_only[index]),
            )
        )
        index += 1

    index = 0

    while (
            index < len(right_only) and
            index < MAX_DIFFERENCE_PREVIEW):
        print(
            'RECORD_DIFFERENCE_PREVIEW='
            'CLASS:%s_ONLY|RECORD:%s' % (
                right_label,
                str(right_only[index]),
            )
        )
        index += 1


def probe_remaining_source_sets(
        source_model,
        blueprint):

    source_assembly = source_model.rootAssembly
    set_blocks = blueprint['set_blocks']
    all_pass = True
    all_classified = True
    premesh_geometry_set_count = 0
    postmesh_element_set_count = 0

    source_set_names = sorted_keys(
        source_assembly.sets
    )
    actual_remaining_set_names = (
        remaining_source_set_names(
            source_assembly
        )
    )

    actual_source_rp_set_names = []

    for source_set_name in source_set_names:
        if source_set_name in (
                EXPECTED_SOURCE_RP_SET_NAMES):
            actual_source_rp_set_names.append(
                source_set_name
            )

    actual_source_rp_set_names.sort()
    actual_source_rp_set_names = tuple(
        actual_source_rp_set_names
    )

    source_set_partition_contract = (
        len(source_set_names) ==
        EXPECTED_SOURCE_ASSEMBLY_SET_COUNT and
        actual_source_rp_set_names ==
        EXPECTED_SOURCE_RP_SET_NAMES and
        actual_remaining_set_names ==
        EXPECTED_REMAINING_SOURCE_SET_NAMES
    )

    print(
        'T120_REMAINING_SOURCE_SET_RUNTIME_CONTRACT_BEGIN'
    )
    print(
        'REV2_FINDING='
        'RUNTIME_NODE_VIEW_MAY_EXIST_WITHOUT_CANONICAL_NSET'
    )
    print(
        'REV2_FINDING_2='
        'C-S-1_AND_C-S-2_HAVE_GEOMETRY_AND_MESH_VIEWS'
    )
    print(
        'REV3_SET_CHANGE_SCOPE='
        'EXPLICIT_NSET_ELSET_EXPORT_SEMANTICS_AND_PHASE_CLASSIFICATION'
    )
    print(
        'SOURCE_SET_REFERENCEPOINTS_MEMBER_ACCESS_ATTEMPTED=NO'
    )
    print(
        'SOURCE_SET_REFERENCE_POINT_EXCLUSION_AUTHORITY='
        'LOCKED_SOURCE_SET_NAME_PARTITION'
    )
    print(
        'SOURCE_SET_NAME_PARTITION='
        'ALL:%s|RP:%s|REMAINING:%s|PASS:%s' % (
            ';'.join(source_set_names),
            ';'.join(
                actual_source_rp_set_names
            ),
            ';'.join(
                actual_remaining_set_names
            ),
            yes_no(
                source_set_partition_contract
            ),
        )
    )

    if not source_set_partition_contract:
        raise SurfaceRuntimeProbeError(
            'SOURCE_SET_NAME_PARTITION_CONTRACT_FAILED'
        )

    for set_name in EXPECTED_REMAINING_SOURCE_SET_NAMES:
        set_context(
            'PROBE_REMAINING_SOURCE_SET',
            set_name,
            'RUNTIME_MEMBER_FAMILY_AND_CANONICAL_EXPORT_SEMANTICS',
        )

        region = source_assembly.sets[
            set_name
        ]

        node_records = runtime_node_records(
            region.nodes
        )
        element_records = runtime_element_records(
            region.elements
        )

        vertex_count = len(region.vertices)
        edge_count = len(region.edges)
        face_count = len(region.faces)
        cell_count = len(region.cells)
        geometry_count = (
            vertex_count +
            edge_count +
            face_count +
            cell_count
        )

        reference_point_exclusion_contract = (
            set_name in
            actual_remaining_set_names and
            set_name not in
            actual_source_rp_set_names
        )
        reference_point_count = 0

        canonical_nodes = expand_canonical_set(
            set_name,
            'NSET',
            set_blocks,
            tuple(),
        )
        canonical_elements = expand_canonical_set(
            set_name,
            'ELSET',
            set_blocks,
            tuple(),
        )

        canonical_nset_present = False
        canonical_elset_present = False

        if set_name in set_blocks:
            for set_block in set_blocks[
                    set_name]:
                if set_block[
                        'keyword_type'] == 'NSET':
                    canonical_nset_present = True

                if set_block[
                        'keyword_type'] == 'ELSET':
                    canonical_elset_present = True

        raw_node_match = (
            node_records ==
            canonical_nodes['records']
        )
        raw_element_match = (
            element_records ==
            canonical_elements['records']
        )

        if canonical_nset_present:
            node_contract = raw_node_match
            node_contract_mode = (
                'EXACT_EXPLICIT_CANONICAL_NSET'
            )
        else:
            node_contract = True
            node_contract_mode = (
                'RUNTIME_NODE_VIEW_NON_GATING_'
                'NO_EXPLICIT_CANONICAL_NSET'
            )

        if canonical_elset_present:
            element_contract = raw_element_match
            element_contract_mode = (
                'EXACT_EXPLICIT_CANONICAL_ELSET'
            )
        else:
            element_contract = (
                len(element_records) == 0
            )
            element_contract_mode = (
                'NO_EXPLICIT_CANONICAL_ELSET_'
                'RUNTIME_ELEMENTS_MUST_BE_EMPTY'
            )

        unresolved_count = (
            len(canonical_nodes['unresolved']) +
            len(canonical_elements['unresolved'])
        )

        geometry_family_count = 0

        if vertex_count > 0:
            geometry_family_count += 1
        if edge_count > 0:
            geometry_family_count += 1
        if face_count > 0:
            geometry_family_count += 1
        if cell_count > 0:
            geometry_family_count += 1

        phase_class = 'UNRESOLVED'
        phase_recognized = False

        if (
                geometry_count == 0 and
                canonical_elset_present and
                len(element_records) > 0):
            phase_class = (
                'POSTMESH_ELEMENT_SET_WITH_'
                'RUNTIME_NODE_VIEW'
            )
            phase_recognized = True
            postmesh_element_set_count += 1

        elif geometry_count > 0:
            if (
                    face_count > 0 and
                    vertex_count == 0 and
                    edge_count == 0 and
                    cell_count == 0):
                phase_class = (
                    'PREMESH_GEOMETRY_FACE_SET_'
                    'WITH_MESH_PROJECTION'
                )
            elif (
                    edge_count > 0 and
                    vertex_count == 0 and
                    face_count == 0 and
                    cell_count == 0):
                phase_class = (
                    'PREMESH_GEOMETRY_EDGE_SET_'
                    'WITH_MESH_PROJECTION'
                )
            elif (
                    cell_count > 0 and
                    vertex_count == 0 and
                    edge_count == 0 and
                    face_count == 0):
                phase_class = (
                    'PREMESH_GEOMETRY_CELL_SET_'
                    'WITH_MESH_PROJECTION'
                )
            elif (
                    vertex_count > 0 and
                    edge_count == 0 and
                    face_count == 0 and
                    cell_count == 0):
                phase_class = (
                    'PREMESH_GEOMETRY_VERTEX_SET_'
                    'WITH_MESH_PROJECTION'
                )
            else:
                phase_class = (
                    'PREMESH_MIXED_GEOMETRY_SET_'
                    'WITH_MESH_PROJECTION'
                )

            phase_recognized = True
            premesh_geometry_set_count += 1

        set_pass = (
            node_contract and
            element_contract and
            unresolved_count == 0 and
            reference_point_exclusion_contract and
            phase_recognized
        )

        print(
            'SOURCE_SET_RUNTIME_CONTRACT='
            'NAME:%s|NODE_COUNT:%d|ELEMENT_COUNT:%d|'
            'VERTEX_COUNT:%d|EDGE_COUNT:%d|FACE_COUNT:%d|'
            'CELL_COUNT:%d|GEOMETRY_COUNT:%d|'
            'GEOMETRY_FAMILY_COUNT:%d|REFERENCE_POINT_COUNT:%d|'
            'REFERENCE_POINT_COUNT_BASIS:'
            'LOCKED_SOURCE_SET_NAME_PARTITION|'
            'REFERENCE_POINT_EXCLUSION_CONTRACT:%s|'
            'CANONICAL_NSET_PRESENT:%s|'
            'CANONICAL_ELSET_PRESENT:%s|'
            'NODE_SHA256:%s|ELEMENT_SHA256:%s|'
            'CANONICAL_NODE_COUNT:%d|'
            'CANONICAL_ELEMENT_COUNT:%d|'
            'CANONICAL_NODE_SHA256:%s|'
            'CANONICAL_ELEMENT_SHA256:%s|'
            'RAW_NODE_MATCH:%s|RAW_ELEMENT_MATCH:%s|'
            'NODE_CONTRACT_MODE:%s|NODE_CONTRACT:%s|'
            'ELEMENT_CONTRACT_MODE:%s|ELEMENT_CONTRACT:%s|'
            'UNRESOLVED_COUNT:%d|PHASE_CLASS:%s|'
            'PHASE_RECOGNIZED:%s|PASS:%s' % (
                set_name,
                len(node_records),
                len(element_records),
                vertex_count,
                edge_count,
                face_count,
                cell_count,
                geometry_count,
                geometry_family_count,
                reference_point_count,
                yes_no(
                    reference_point_exclusion_contract
                ),
                yes_no(
                    canonical_nset_present
                ),
                yes_no(
                    canonical_elset_present
                ),
                tuple_records_sha256(
                    node_records
                ),
                tuple_records_sha256(
                    element_records
                ),
                len(canonical_nodes['records']),
                len(canonical_elements['records']),
                tuple_records_sha256(
                    canonical_nodes['records']
                ),
                tuple_records_sha256(
                    canonical_elements['records']
                ),
                yes_no(raw_node_match),
                yes_no(raw_element_match),
                node_contract_mode,
                yes_no(node_contract),
                element_contract_mode,
                yes_no(element_contract),
                unresolved_count,
                phase_class,
                yes_no(phase_recognized),
                yes_no(set_pass),
            )
        )

        if (
                canonical_nset_present and
                not raw_node_match):
            difference_preview(
                node_records,
                canonical_nodes['records'],
                'RUNTIME_NODE',
                'CANONICAL_NODE',
            )

        if (
                canonical_elset_present and
                not raw_element_match):
            difference_preview(
                element_records,
                canonical_elements['records'],
                'RUNTIME_ELEMENT',
                'CANONICAL_ELEMENT',
            )

        if not set_pass:
            all_pass = False

        if not phase_recognized:
            all_classified = False

    if (
            premesh_geometry_set_count > 0 and
            postmesh_element_set_count > 0):
        overall_phase = (
            'MIXED_PREMESH_GEOMETRY_AND_POSTMESH_ELEMENT'
        )
    elif premesh_geometry_set_count > 0:
        overall_phase = 'PREMESH_GEOMETRY_ONLY'
    elif postmesh_element_set_count > 0:
        overall_phase = 'POSTMESH_ELEMENT_ONLY'
    else:
        overall_phase = 'UNRESOLVED'

    print(
        'T120_REMAINING_SOURCE_SET_PREMESH_GEOMETRY_COUNT=%d' %
        premesh_geometry_set_count
    )
    print(
        'T120_REMAINING_SOURCE_SET_POSTMESH_ELEMENT_COUNT=%d' %
        postmesh_element_set_count
    )
    print(
        'T120_REMAINING_SOURCE_SET_CANONICAL_RUNTIME_CLOSURE=%s' %
        (
            'PASS'
            if all_pass
            else 'FAIL'
        )
    )
    print(
        'T120_REMAINING_SOURCE_SET_PHASE_CLASSIFICATION=%s' %
        overall_phase
    )
    print(
        'T120_REMAINING_SOURCE_SET_ALL_CLASSIFIED=%s' %
        yes_no(all_classified)
    )
    print(
        'T120_REMAINING_SOURCE_SET_RUNTIME_CONTRACT_END'
    )

    return {
        'pass': all_pass,
        'all_classified': all_classified,
        'overall_phase': overall_phase,
        'premesh_geometry_set_count':
            premesh_geometry_set_count,
        'postmesh_element_set_count':
            postmesh_element_set_count,
    }


def instance_vertex_coordinate(
        instance,
        vertex_index):

    return coordinate3(
        instance.vertices[
            int(vertex_index)
        ].pointOn
    )



def quantized_coordinate_records(values, tolerance):
    records = []

    for value in values:
        records.append(
            quantized_coordinate(
                value,
                tolerance,
            )
        )

    return tuple(records)

def face_geometry_record(
        instance,
        face):

    centroid = coordinate3(
        face.getCentroid()
    )
    normal = unit_vector(
        coordinate3(
            face.getNormal(
                point=centroid
            )
        )
    )
    vertex_coordinates = []

    for vertex_index in face.getVertices():
        vertex_coordinates.append(
            instance_vertex_coordinate(
                instance,
                vertex_index,
            )
        )

    vertex_coordinates.sort()

    signature_lines = [
        'AREA=%d' % quantize(
            face.getSize(
                printResults=False
            ),
            AREA_TOLERANCE,
        ),
        'CENTROID=%s' % str(
            quantized_coordinate(
                centroid,
                COORDINATE_TOLERANCE,
            )
        ),
        'NORMAL=%s' % str(
            quantized_coordinate(
                canonical_normal(normal),
                NORMAL_TOLERANCE,
            )
        ),
        'VERTICES=%s' % str(
            quantized_coordinate_records(
                vertex_coordinates,
                COORDINATE_TOLERANCE,
            )
        ),
    ]

    return {
        'index': int(face.index),
        'area': float(
            face.getSize(
                printResults=False
            )
        ),
        'centroid': centroid,
        'normal': normal,
        'canonical_normal':
            canonical_normal(normal),
        'vertices': tuple(
            vertex_coordinates
        ),
        'signature_sha256':
            sha256_text_lines(
                signature_lines
            ),
        'object': face,
    }


def face_geometry_equal(left, right):
    return (
        scalar_close(
            left['area'],
            right['area'],
            AREA_TOLERANCE,
        ) and
        vector_close(
            left['centroid'],
            right['centroid'],
            COORDINATE_TOLERANCE,
        ) and
        vector_close(
            left['canonical_normal'],
            right['canonical_normal'],
            NORMAL_TOLERANCE,
        ) and
        coordinate_sequence_close(
            left['vertices'],
            right['vertices'],
            COORDINATE_TOLERANCE,
        )
    )


def edge_geometry_record(
        instance,
        edge):

    ordered_vertices = []

    for vertex_index in edge.getVertices():
        ordered_vertices.append(
            instance_vertex_coordinate(
                instance,
                vertex_index,
            )
        )

    sorted_vertices = list(
        ordered_vertices
    )
    sorted_vertices.sort()
    point_on = coordinate3(
        edge.pointOn
    )
    length_value = float(
        edge.getSize(
            printResults=False
        )
    )

    signature_lines = [
        'LENGTH=%d' % quantize(
            length_value,
            LENGTH_TOLERANCE,
        ),
        'POINT_ON=%s' % str(
            quantized_coordinate(
                point_on,
                COORDINATE_TOLERANCE,
            )
        ),
        'VERTICES=%s' % str(
            quantized_coordinate_records(
                sorted_vertices,
                COORDINATE_TOLERANCE,
            )
        ),
    ]

    return {
        'index': int(edge.index),
        'length': length_value,
        'point_on': point_on,
        'ordered_vertices': tuple(
            ordered_vertices
        ),
        'vertices': tuple(
            sorted_vertices
        ),
        'signature_sha256':
            sha256_text_lines(
                signature_lines
            ),
        'object': edge,
    }


def edge_geometry_equal(left, right):
    return (
        scalar_close(
            left['length'],
            right['length'],
            LENGTH_TOLERANCE,
        ) and
        coordinate_sequence_close(
            left['vertices'],
            right['vertices'],
            COORDINATE_TOLERANCE,
        )
    )


def face_orientation_relation(left, right):
    dot_value = vector_dot(
        left['normal'],
        right['normal'],
    )

    if scalar_close(
            dot_value,
            1.0,
            NORMAL_TOLERANCE):
        return 'SAME'

    if scalar_close(
            dot_value,
            -1.0,
            NORMAL_TOLERANCE):
        return 'REVERSED'

    return 'UNRESOLVED'


def edge_orientation_relation(left, right):
    if (
            len(left['ordered_vertices']) != 2 or
            len(right['ordered_vertices']) != 2):
        return 'UNRESOLVED'

    same = (
        vector_close(
            left['ordered_vertices'][0],
            right['ordered_vertices'][0],
            COORDINATE_TOLERANCE,
        ) and
        vector_close(
            left['ordered_vertices'][1],
            right['ordered_vertices'][1],
            COORDINATE_TOLERANCE,
        )
    )

    if same:
        return 'SAME'

    reversed_value = (
        vector_close(
            left['ordered_vertices'][0],
            right['ordered_vertices'][1],
            COORDINATE_TOLERANCE,
        ) and
        vector_close(
            left['ordered_vertices'][1],
            right['ordered_vertices'][0],
            COORDINATE_TOLERANCE,
        )
    )

    if reversed_value:
        return 'REVERSED'

    return 'UNRESOLVED'


def mapped_face_side(
        source_side,
        orientation_relation):

    side_text = text_value(
        source_side
    ).upper()

    if orientation_relation == 'SAME':
        return side_text

    if orientation_relation != 'REVERSED':
        return 'UNRESOLVED'

    if side_text == 'SIDE1':
        return 'SIDE2'

    if side_text == 'SIDE2':
        return 'SIDE1'

    if side_text == 'SIDE12':
        return 'SIDE12'

    return 'UNRESOLVED'


def mapped_edge_side(
        source_side,
        orientation_relation):

    side_text = text_value(
        source_side
    ).upper()

    if orientation_relation == 'SAME':
        return side_text

    if orientation_relation != 'REVERSED':
        return 'UNRESOLVED'

    swaps = {
        'SIDE1': 'SIDE2',
        'SIDE2': 'SIDE1',
        'END1': 'END2',
        'END2': 'END1',
        'CIRCUM': 'CIRCUM',
    }

    if side_text not in swaps:
        return 'UNRESOLVED'

    return swaps[side_text]


def target_face_records(
        target_assembly,
        instance_name,
        cache):

    if instance_name in cache:
        return cache[instance_name]

    target_instance_name_set = set(
        sorted_keys(
            target_assembly.instances
        )
    )

    if instance_name not in target_instance_name_set:
        raise SurfaceRuntimeProbeError(
            'TARGET_INSTANCE_NOT_FOUND:' +
            instance_name
        )

    instance = target_assembly.instances[
        instance_name
    ]
    records = []

    for face in instance.faces:
        records.append(
            face_geometry_record(
                instance,
                face,
            )
        )

    cache[instance_name] = tuple(records)
    return cache[instance_name]


def target_edge_records(
        target_assembly,
        instance_name,
        cache):

    if instance_name in cache:
        return cache[instance_name]

    target_instance_name_set = set(
        sorted_keys(
            target_assembly.instances
        )
    )

    if instance_name not in target_instance_name_set:
        raise SurfaceRuntimeProbeError(
            'TARGET_INSTANCE_NOT_FOUND:' +
            instance_name
        )

    instance = target_assembly.instances[
        instance_name
    ]
    records = []

    for edge in instance.edges:
        records.append(
            edge_geometry_record(
                instance,
                edge,
            )
        )

    cache[instance_name] = tuple(records)
    return cache[instance_name]


def max_abs_vector_difference(
        left,
        right):

    if len(left) != len(right):
        return float('inf')

    maximum = 0.0
    index = 0

    while index < len(left):
        current = abs(
            float(left[index]) -
            float(right[index])
        )

        if current > maximum:
            maximum = current

        index += 1

    return maximum


def max_abs_coordinate_sequence_difference(
        left,
        right):

    if len(left) != len(right):
        return float('inf')

    maximum = 0.0
    index = 0

    while index < len(left):
        current = max_abs_vector_difference(
            left[index],
            right[index],
        )

        if current > maximum:
            maximum = current

        index += 1

    return maximum


def face_mapping_residual_record(
        source_record,
        target_record):

    area_abs = abs(
        float(source_record['area']) -
        float(target_record['area'])
    )
    centroid_max_abs = (
        max_abs_vector_difference(
            source_record['centroid'],
            target_record['centroid'],
        )
    )
    canonical_normal_max_abs = (
        max_abs_vector_difference(
            source_record[
                'canonical_normal'
            ],
            target_record[
                'canonical_normal'
            ],
        )
    )
    vertex_count_match = (
        len(source_record['vertices']) ==
        len(target_record['vertices'])
    )
    vertex_max_abs = (
        max_abs_coordinate_sequence_difference(
            source_record['vertices'],
            target_record['vertices'],
        )
    )

    if not vertex_count_match:
        normalized_score = float('inf')
    else:
        normalized_score = max(
            area_abs /
            MAPPING_DIAGNOSTIC_AREA_CEILING,
            centroid_max_abs /
            MAPPING_DIAGNOSTIC_COORDINATE_CEILING,
            canonical_normal_max_abs /
            MAPPING_DIAGNOSTIC_NORMAL_CEILING,
            vertex_max_abs /
            MAPPING_DIAGNOSTIC_COORDINATE_CEILING,
        )

    within_diagnostic_ceiling = (
        vertex_count_match and
        area_abs <=
        MAPPING_DIAGNOSTIC_AREA_CEILING and
        centroid_max_abs <=
        MAPPING_DIAGNOSTIC_COORDINATE_CEILING and
        canonical_normal_max_abs <=
        MAPPING_DIAGNOSTIC_NORMAL_CEILING and
        vertex_max_abs <=
        MAPPING_DIAGNOSTIC_COORDINATE_CEILING
    )

    return {
        'target_index':
            target_record['index'],
        'area_abs': area_abs,
        'centroid_max_abs':
            centroid_max_abs,
        'canonical_normal_max_abs':
            canonical_normal_max_abs,
        'vertex_count_match':
            vertex_count_match,
        'vertex_max_abs':
            vertex_max_abs,
        'normalized_score':
            normalized_score,
        'within_diagnostic_ceiling':
            within_diagnostic_ceiling,
    }


def face_mapping_residual_sort_key(record):
    return (
        0
        if record[
            'vertex_count_match'
        ]
        else 1,
        record['normalized_score'],
        record['centroid_max_abs'],
        record['area_abs'],
        record[
            'canonical_normal_max_abs'
        ],
        record['vertex_max_abs'],
        record['target_index'],
    )


def face_mapping_residual_diagnostics(
        source_record,
        target_records):

    records = []

    for target_record in target_records:
        records.append(
            face_mapping_residual_record(
                source_record,
                target_record,
            )
        )

    records.sort(
        key=face_mapping_residual_sort_key
    )

    top_records = tuple(
        records[
            :MAPPING_DIAGNOSTIC_TOP_K
        ]
    )

    unique_nearest = False
    nearest_within_ceiling = False

    if len(top_records) > 0:
        nearest_within_ceiling = (
            top_records[0][
                'within_diagnostic_ceiling'
            ]
        )

        if len(top_records) == 1:
            unique_nearest = True
        else:
            first_key = (
                face_mapping_residual_sort_key(
                    top_records[0]
                )[:-1]
            )
            second_key = (
                face_mapping_residual_sort_key(
                    top_records[1]
                )[:-1]
            )
            unique_nearest = (
                first_key != second_key
            )

    return {
        'records': top_records,
        'unique_nearest':
            unique_nearest,
        'nearest_within_ceiling':
            nearest_within_ceiling,
    }


def unique_target_face_mapping(
        source_record,
        source_side,
        target_assembly,
        instance_name,
        cache):

    target_records = target_face_records(
        target_assembly,
        instance_name,
        cache,
    )
    candidates = []

    for target_record in target_records:
        if face_geometry_equal(
                source_record,
                target_record):
            candidates.append(
                target_record
            )

    if len(candidates) != 1:
        diagnostics = (
            face_mapping_residual_diagnostics(
                source_record,
                target_records,
            )
        )

        return {
            'pass': False,
            'candidate_count':
                len(candidates),
            'target_index': -1,
            'orientation': 'UNRESOLVED',
            'target_side': 'UNRESOLVED',
            'diagnostic_records':
                diagnostics['records'],
            'diagnostic_unique_nearest':
                diagnostics[
                    'unique_nearest'
                ],
            'diagnostic_nearest_within_ceiling':
                diagnostics[
                    'nearest_within_ceiling'
                ],
        }

    target_record = candidates[0]
    orientation = face_orientation_relation(
        source_record,
        target_record,
    )
    target_side = mapped_face_side(
        source_side,
        orientation,
    )

    return {
        'pass': (
            orientation != 'UNRESOLVED' and
            target_side != 'UNRESOLVED'
        ),
        'candidate_count': 1,
        'target_index':
            target_record['index'],
        'orientation': orientation,
        'target_side': target_side,
        'diagnostic_records': tuple(),
        'diagnostic_unique_nearest': False,
        'diagnostic_nearest_within_ceiling': False,
    }



def unique_target_edge_mapping(
        source_record,
        source_side,
        target_assembly,
        instance_name,
        cache):

    candidates = []

    for target_record in target_edge_records(
            target_assembly,
            instance_name,
            cache):
        if edge_geometry_equal(
                source_record,
                target_record):
            candidates.append(
                target_record
            )

    if len(candidates) != 1:
        return {
            'pass': False,
            'candidate_count': len(candidates),
            'target_index': -1,
            'orientation': 'UNRESOLVED',
            'target_side': 'UNRESOLVED',
        }

    target_record = candidates[0]
    orientation = edge_orientation_relation(
        source_record,
        target_record,
    )
    target_side = mapped_edge_side(
        source_side,
        orientation,
    )

    return {
        'pass': (
            orientation != 'UNRESOLVED' and
            target_side != 'UNRESOLVED'
        ),
        'candidate_count': 1,
        'target_index':
            target_record['index'],
        'orientation': orientation,
        'target_side': target_side,
    }


def structural_surface_element_type(element_type):
    value = text_value(
        element_type
    ).upper()
    prefixes = (
        'S',
        'M3D',
        'STRI',
        'R3D',
        'RAX',
        'DS',
        'SFM',
        'MAX',
        'MGAX',
    )

    for prefix_value in prefixes:
        if value.startswith(prefix_value):
            return True

    return False


def normalized_mesh_face_tokens(
        mesh_face_token,
        runtime_surface_side,
        element_type):

    face_text = text_value(
        mesh_face_token
    ).upper()
    runtime_text = text_value(
        runtime_surface_side
    ).upper()

    if structural_surface_element_type(
            element_type):
        if runtime_text == 'SIDE1':
            return ('SPOS',)

        if runtime_text == 'SIDE2':
            return ('SNEG',)

        if runtime_text == 'SIDE12':
            return (
                'SPOS',
                'SNEG',
            )

    if face_text.startswith('FACE'):
        suffix = face_text[4:]

        if suffix in (
                '1', '2', '3',
                '4', '5', '6'):
            return ('S' + suffix,)

    if face_text in (
            'SIDE1',
            'SPOS'):
        return ('SPOS',)

    if face_text in (
            'SIDE2',
            'SNEG'):
        return ('SNEG',)

    if runtime_text == 'SIDE1':
        return ('SPOS',)

    if runtime_text == 'SIDE2':
        return ('SNEG',)

    if runtime_text == 'SIDE12':
        return (
            'SPOS',
            'SNEG',
        )

    return (
        normalize_canonical_side_token(
            face_text
        ),
    )


def geometry_face_runtime_facet_records(
        source_face,
        source_side):

    side_text = text_value(
        source_side
    ).upper()

    if side_text == 'SIDE12':
        mesh_faces = source_face.getElementFaces(
            faceSide=BOTH_SIDES
        )
        requested_side_none = (
            mesh_faces is None
        )
        both_sides_fallback_used = False
    else:
        mesh_faces = source_face.getElementFaces(
            faceSide=source_side
        )
        requested_side_none = (
            mesh_faces is None
        )
        both_sides_fallback_used = False

        if requested_side_none:
            mesh_faces = source_face.getElementFaces(
                faceSide=BOTH_SIDES
            )
            both_sides_fallback_used = True

    both_sides_none = (
        mesh_faces is None
    )

    if both_sides_none:
        return {
            'records': tuple(),
            'requested_side_none':
                requested_side_none,
            'both_sides_fallback_used':
                both_sides_fallback_used,
            'both_sides_none': True,
            'mesh_face_count': 0,
            'unresolved_count': 0,
            'pass': False,
            'status':
                'NONE_AFTER_ALLOWED_BOTH_SIDES_FALLBACK',
        }

    records = []
    unresolved_count = 0
    mesh_face_count = 0

    for mesh_face in mesh_faces:
        mesh_face_count += 1
        element_candidates = (
            mesh_face.getElements()
        )

        if element_candidates is None:
            unresolved_count += 1
            continue

        owning_element = None

        for element in element_candidates:
            if int(element.label) == int(
                    mesh_face.label):
                owning_element = element
                break

        if owning_element is None:
            unresolved_count += 1
            continue

        tokens = normalized_mesh_face_tokens(
            mesh_face.face,
            source_side,
            owning_element.type,
        )

        for token in tokens:
            records.append(
                (
                    text_value(
                        owning_element.instanceName
                    ),
                    int(owning_element.label),
                    token,
                )
            )

    records = list(set(records))
    records.sort()

    extraction_pass = (
        mesh_face_count > 0 and
        unresolved_count == 0 and
        len(records) > 0
    )

    if extraction_pass:
        status = 'FACET_RECORDS_EXTRACTED'
    elif mesh_face_count == 0:
        status = 'EMPTY_MESH_FACE_SEQUENCE'
    else:
        status = 'FACET_OWNERSHIP_UNRESOLVED'

    return {
        'records': tuple(records),
        'requested_side_none':
            requested_side_none,
        'both_sides_fallback_used':
            both_sides_fallback_used,
        'both_sides_none': False,
        'mesh_face_count':
            mesh_face_count,
        'unresolved_count':
            unresolved_count,
        'pass': extraction_pass,
        'status': status,
    }


def geometry_edge_runtime_element_records(
        source_edge):

    records = []

    for element in source_edge.getElements():
        records.append(
            (
                text_value(element.instanceName),
                int(element.label),
            )
        )

    records = list(set(records))
    records.sort()
    return tuple(records)


def runtime_element_surface_facet_records(
        elements,
        sides):

    if len(elements) != len(sides):
        raise SurfaceRuntimeProbeError(
            'ELEMENT_SURFACE_SIDE_ALIGNMENT_FAILED'
        )

    records = []
    index = 0

    while index < len(elements):
        element = elements[index]
        side_text = text_value(
            sides[index]
        ).upper()
        tokens = normalized_mesh_face_tokens(
            side_text,
            side_text,
            element.type,
        )

        for token in tokens:
            records.append(
                (
                    text_value(element.instanceName),
                    int(element.label),
                    token,
                )
            )

        index += 1

    records = list(set(records))
    records.sort()
    return tuple(records)


def canonical_side_set(surface_record):
    values = []

    for member_line in surface_record[
            'member_lines']:
        if len(member_line) >= 2:
            values.append(
                normalize_canonical_side_token(
                    member_line[1]
                )
            )

    values = list(set(values))
    values.sort()
    return tuple(values)


def surface_runtime_family(surface):
    face_count = len(surface.faces)
    edge_count = len(surface.edges)
    element_count = len(surface.elements)
    node_count = len(surface.nodes)

    if face_count > 0 and edge_count == 0:
        return 'GEOMETRY_FACE'

    if edge_count > 0 and face_count == 0:
        return 'GEOMETRY_EDGE'

    if face_count > 0 and edge_count > 0:
        return 'GEOMETRY_MIXED_FACE_EDGE'

    if element_count > 0:
        return 'MESH_ELEMENT'

    if node_count > 0:
        return 'MESH_NODE'

    return 'EMPTY_OR_UNRESOLVED'


def probe_source_surfaces(
        source_model,
        target_model,
        blueprint):

    source_assembly = source_model.rootAssembly
    target_assembly = target_model.rootAssembly
    source_instance_name_set = set(
        sorted_keys(
            source_assembly.instances
        )
    )
    surface_blocks = blueprint[
        'surface_blocks'
    ]
    set_blocks = blueprint[
        'set_blocks'
    ]

    source_names = sorted_keys(
        source_assembly.surfaces
    )
    canonical_names = list(
        surface_blocks.keys()
    )
    canonical_names.sort()
    canonical_names = tuple(
        canonical_names
    )

    source_name_set = set(source_names)
    canonical_name_set = set(
        canonical_names
    )
    source_only = list(
        source_name_set -
        canonical_name_set
    )
    canonical_only = list(
        canonical_name_set -
        source_name_set
    )
    common = list(
        source_name_set &
        canonical_name_set
    )
    source_only.sort()
    canonical_only.sort()
    common.sort()

    name_contract = (
        len(source_names) ==
        EXPECTED_SOURCE_ASSEMBLY_SURFACE_COUNT and
        len(canonical_names) ==
        EXPECTED_CANONICAL_UNIQUE_SURFACE_COUNT and
        tuple(source_only) == tuple() and
        tuple(canonical_only) ==
        EXPECTED_CANONICAL_ONLY_SURFACE_NAMES and
        len(common) ==
        EXPECTED_SOURCE_ASSEMBLY_SURFACE_COUNT
    )

    print(
        'T120_SOURCE_114_SURFACE_RUNTIME_CONTRACT_BEGIN'
    )
    print(
        'SOURCE_SURFACE_NAME_PARTITION='
        'SOURCE:%d|CANONICAL:%d|COMMON:%d|'
        'SOURCE_ONLY:%d|CANONICAL_ONLY:%d|PASS:%s' % (
            len(source_names),
            len(canonical_names),
            len(common),
            len(source_only),
            len(canonical_only),
            yes_no(name_contract),
        )
    )
    print(
        'CANONICAL_ONLY_SURFACE_NAMES=%s' %
        ';'.join(canonical_only)
    )
    print(
        'CANONICAL_ONLY_SURFACE_RUNTIME_PROBE_ATTEMPTED=NO'
    )
    print(
        'CANONICAL_ONLY_SURFACE_BUILD_AUTHORIZED=NO'
    )

    if not name_contract:
        raise SurfaceRuntimeProbeError(
            'SURFACE_NAME_PARTITION_CONTRACT_FAILED'
        )

    target_face_cache = {}
    target_edge_cache = {}
    family_counts = {}
    premsh_geometry_surface_count = 0
    postmesh_surface_count = 0
    unresolved_surface_count = 0
    total_runtime_member_count = 0
    total_target_mapping_count = 0
    total_canonical_facet_count = 0
    face_requested_side_none_count = 0
    face_both_sides_fallback_used_count = 0
    face_both_sides_none_count = 0
    face_facet_extraction_failure_count = 0
    face_facet_unresolved_count = 0
    strict_face_mapping_failure_count = 0
    diagnostic_unique_nearest_count = 0
    diagnostic_nearest_within_ceiling_count = 0
    diagnostic_nearest_outside_ceiling_count = 0
    all_surface_pass = True
    all_geometry_buildable = True

    for surface_name in common:
        set_context(
            'PROBE_SOURCE_SURFACE_RUNTIME',
            surface_name,
            'MEMBER_FAMILY_SIDE_CANONICAL_AND_TARGET_MAPPING',
        )

        surface = source_assembly.surfaces[
            surface_name
        ]
        canonical_surface_record = surface_blocks[
            surface_name
        ]
        canonical_expansion = expand_canonical_surface(
            surface_name,
            surface_blocks,
            set_blocks,
        )
        canonical_records = canonical_expansion[
            'records'
        ]
        canonical_unresolved = canonical_expansion[
            'unresolved'
        ]
        canonical_sides = canonical_side_set(
            canonical_surface_record
        )

        family = surface_runtime_family(
            surface
        )

        if family not in family_counts:
            family_counts[family] = 0

        family_counts[family] += 1

        face_count = len(surface.faces)
        edge_count = len(surface.edges)
        element_count = len(surface.elements)
        node_count = len(surface.nodes)
        side_count = len(surface.sides)
        surface_instance_values = []

        for surface_instance_value in surface.instances:
            surface_instance_values.append(
                text_value(
                    surface_instance_value
                )
            )

        surface_instance_values.sort()
        primary_count = 0

        if family == 'GEOMETRY_FACE':
            primary_count = face_count
        elif family == 'GEOMETRY_EDGE':
            primary_count = edge_count
        elif family == 'MESH_ELEMENT':
            primary_count = element_count
        elif family == 'MESH_NODE':
            primary_count = node_count

        side_alignment = (
            primary_count > 0 and
            side_count == primary_count
        )
        runtime_side_values = []

        for side_value in surface.sides:
            runtime_side_values.append(
                text_value(side_value).upper()
            )

        runtime_side_set = list(
            set(runtime_side_values)
        )
        runtime_side_set.sort()

        runtime_facet_records = tuple()
        runtime_membership_records = tuple()
        mapping_pass = True
        facet_extraction_pass = True
        canonical_comparison_mode = 'UNRESOLVED'
        canonical_match = False
        member_ordinal = 0

        if family == 'GEOMETRY_FACE':
            if not side_alignment:
                mapping_pass = False
            else:
                runtime_facet_list = []

                while member_ordinal < face_count:
                    source_face = surface.faces[
                        member_ordinal
                    ]
                    source_side = surface.sides[
                        member_ordinal
                    ]
                    instance_name = text_value(
                        source_face.instanceName
                    )

                    if instance_name not in source_instance_name_set:
                        raise SurfaceRuntimeProbeError(
                            'SOURCE_FACE_INSTANCE_NOT_RESOLVED:' +
                            instance_name
                        )

                    source_instance = source_assembly.instances[
                        instance_name
                    ]
                    source_record = face_geometry_record(
                        source_instance,
                        source_face,
                    )
                    target_mapping = unique_target_face_mapping(
                        source_record,
                        source_side,
                        target_assembly,
                        instance_name,
                        target_face_cache,
                    )

                    facet_result = (
                        geometry_face_runtime_facet_records(
                            source_face,
                            source_side,
                        )
                    )
                    facet_records = facet_result[
                        'records'
                    ]

                    for facet_record in facet_records:
                        runtime_facet_list.append(
                            facet_record
                        )

                    if facet_result[
                            'requested_side_none']:
                        face_requested_side_none_count += 1

                    if facet_result[
                            'both_sides_fallback_used']:
                        face_both_sides_fallback_used_count += 1

                    if facet_result[
                            'both_sides_none']:
                        face_both_sides_none_count += 1

                    face_facet_unresolved_count += (
                        facet_result[
                            'unresolved_count'
                        ]
                    )

                    if not facet_result['pass']:
                        facet_extraction_pass = False
                        face_facet_extraction_failure_count += 1

                    print(
                        'SOURCE_FACE_RUNTIME_FACET_EXTRACTION='
                        'SURFACE:%s|ORDINAL:%d|INSTANCE:%s|'
                        'SOURCE_INDEX:%d|SOURCE_SIDE:%s|'
                        'REQUESTED_SIDE_NONE:%s|'
                        'BOTH_SIDES_FALLBACK_USED:%s|'
                        'BOTH_SIDES_NONE:%s|MESH_FACE_COUNT:%d|'
                        'RECORD_COUNT:%d|UNRESOLVED_COUNT:%d|'
                        'STATUS:%s|PASS:%s' % (
                            surface_name,
                            member_ordinal,
                            instance_name,
                            source_record['index'],
                            text_value(
                                source_side
                            ).upper(),
                            yes_no(
                                facet_result[
                                    'requested_side_none'
                                ]
                            ),
                            yes_no(
                                facet_result[
                                    'both_sides_fallback_used'
                                ]
                            ),
                            yes_no(
                                facet_result[
                                    'both_sides_none'
                                ]
                            ),
                            facet_result[
                                'mesh_face_count'
                            ],
                            len(facet_records),
                            facet_result[
                                'unresolved_count'
                            ],
                            facet_result['status'],
                            yes_no(
                                facet_result['pass']
                            ),
                        )
                    )

                    print(
                        'SOURCE_TARGET_SURFACE_MEMBER_MAPPING='
                        'SURFACE:%s|ORDINAL:%d|FAMILY:FACE|'
                        'INSTANCE:%s|SOURCE_INDEX:%d|TARGET_INDEX:%d|'
                        'SOURCE_SIDE:%s|TARGET_SIDE:%s|'
                        'ORIENTATION:%s|CANDIDATE_COUNT:%d|'
                        'GEOMETRY_SHA256:%s|PASS:%s' % (
                            surface_name,
                            member_ordinal,
                            instance_name,
                            source_record['index'],
                            target_mapping['target_index'],
                            text_value(source_side).upper(),
                            target_mapping['target_side'],
                            target_mapping['orientation'],
                            target_mapping['candidate_count'],
                            source_record[
                                'signature_sha256'
                            ],
                            yes_no(
                                target_mapping['pass']
                            ),
                        )
                    )

                    if not target_mapping['pass']:
                        mapping_pass = False
                        strict_face_mapping_failure_count += 1

                        if target_mapping[
                                'diagnostic_unique_nearest']:
                            diagnostic_unique_nearest_count += 1

                        if target_mapping[
                                'diagnostic_nearest_within_ceiling']:
                            diagnostic_nearest_within_ceiling_count += 1
                        else:
                            diagnostic_nearest_outside_ceiling_count += 1

                        diagnostic_rank = 0

                        for diagnostic_record in target_mapping[
                                'diagnostic_records']:
                            diagnostic_rank += 1

                            print(
                                'TARGET_FACE_MAPPING_RESIDUAL_DIAGNOSTIC='
                                'SURFACE:%s|ORDINAL:%d|INSTANCE:%s|'
                                'SOURCE_INDEX:%d|RANK:%d|'
                                'TARGET_INDEX:%d|AREA_ABS:%.17g|'
                                'CENTROID_MAX_ABS:%.17g|'
                                'CANONICAL_NORMAL_MAX_ABS:%.17g|'
                                'VERTEX_COUNT_MATCH:%s|'
                                'VERTEX_MAX_ABS:%.17g|'
                                'NORMALIZED_SCORE:%.17g|'
                                'WITHIN_DIAGNOSTIC_CEILING:%s|'
                                'UNIQUE_NEAREST:%s|'
                                'STRICT_MAPPING_PASS:NO' % (
                                    surface_name,
                                    member_ordinal,
                                    instance_name,
                                    source_record['index'],
                                    diagnostic_rank,
                                    diagnostic_record[
                                        'target_index'
                                    ],
                                    diagnostic_record[
                                        'area_abs'
                                    ],
                                    diagnostic_record[
                                        'centroid_max_abs'
                                    ],
                                    diagnostic_record[
                                        'canonical_normal_max_abs'
                                    ],
                                    yes_no(
                                        diagnostic_record[
                                            'vertex_count_match'
                                        ]
                                    ),
                                    diagnostic_record[
                                        'vertex_max_abs'
                                    ],
                                    diagnostic_record[
                                        'normalized_score'
                                    ],
                                    yes_no(
                                        diagnostic_record[
                                            'within_diagnostic_ceiling'
                                        ]
                                    ),
                                    yes_no(
                                        target_mapping[
                                            'diagnostic_unique_nearest'
                                        ]
                                    ),
                                )
                            )
                    else:
                        total_target_mapping_count += 1

                    member_ordinal += 1

                runtime_facet_list = list(
                    set(runtime_facet_list)
                )
                runtime_facet_list.sort()
                runtime_facet_records = tuple(
                    runtime_facet_list
                )
                canonical_comparison_mode = (
                    'EXACT_ELEMENT_FACE_TOKEN'
                )
                canonical_match = (
                    runtime_facet_records ==
                    canonical_records
                )

        elif family == 'GEOMETRY_EDGE':
            if not side_alignment:
                mapping_pass = False
            else:
                runtime_membership_list = []

                while member_ordinal < edge_count:
                    source_edge = surface.edges[
                        member_ordinal
                    ]
                    source_side = surface.sides[
                        member_ordinal
                    ]
                    instance_name = text_value(
                        source_edge.instanceName
                    )

                    if instance_name not in source_instance_name_set:
                        raise SurfaceRuntimeProbeError(
                            'SOURCE_EDGE_INSTANCE_NOT_RESOLVED:' +
                            instance_name
                        )

                    source_instance = source_assembly.instances[
                        instance_name
                    ]
                    source_record = edge_geometry_record(
                        source_instance,
                        source_edge,
                    )
                    target_mapping = unique_target_edge_mapping(
                        source_record,
                        source_side,
                        target_assembly,
                        instance_name,
                        target_edge_cache,
                    )

                    element_records = (
                        geometry_edge_runtime_element_records(
                            source_edge
                        )
                    )

                    for element_record in element_records:
                        runtime_membership_list.append(
                            element_record
                        )

                    print(
                        'SOURCE_TARGET_SURFACE_MEMBER_MAPPING='
                        'SURFACE:%s|ORDINAL:%d|FAMILY:EDGE|'
                        'INSTANCE:%s|SOURCE_INDEX:%d|TARGET_INDEX:%d|'
                        'SOURCE_SIDE:%s|TARGET_SIDE:%s|'
                        'ORIENTATION:%s|CANDIDATE_COUNT:%d|'
                        'GEOMETRY_SHA256:%s|PASS:%s' % (
                            surface_name,
                            member_ordinal,
                            instance_name,
                            source_record['index'],
                            target_mapping['target_index'],
                            text_value(source_side).upper(),
                            target_mapping['target_side'],
                            target_mapping['orientation'],
                            target_mapping['candidate_count'],
                            source_record[
                                'signature_sha256'
                            ],
                            yes_no(
                                target_mapping['pass']
                            ),
                        )
                    )

                    if not target_mapping['pass']:
                        mapping_pass = False
                    else:
                        total_target_mapping_count += 1

                    member_ordinal += 1

                runtime_membership_list = list(
                    set(runtime_membership_list)
                )
                runtime_membership_list.sort()
                runtime_membership_records = tuple(
                    runtime_membership_list
                )
                canonical_membership_records = []

                for canonical_record in canonical_records:
                    canonical_membership_records.append(
                        (
                            canonical_record[0],
                            canonical_record[1],
                        )
                    )

                canonical_membership_records = list(
                    set(canonical_membership_records)
                )
                canonical_membership_records.sort()
                canonical_membership_records = tuple(
                    canonical_membership_records
                )
                canonical_comparison_mode = (
                    'EXACT_ELEMENT_MEMBERSHIP_WITH_SOURCE_RUNTIME_EDGE_SIDE'
                )
                canonical_match = (
                    runtime_membership_records ==
                    canonical_membership_records
                )

        elif family == 'MESH_ELEMENT':
            postmesh_surface_count += 1
            all_geometry_buildable = False

            if side_alignment:
                runtime_facet_records = (
                    runtime_element_surface_facet_records(
                        surface.elements,
                        surface.sides,
                    )
                )
                canonical_comparison_mode = (
                    'EXACT_ELEMENT_FACE_TOKEN'
                )
                canonical_match = (
                    runtime_facet_records ==
                    canonical_records
                )
            else:
                mapping_pass = False

        else:
            mapping_pass = False
            canonical_match = False
            all_geometry_buildable = False
            unresolved_surface_count += 1

        if family in (
                'GEOMETRY_FACE',
                'GEOMETRY_EDGE'):
            premsh_geometry_surface_count += 1

        total_runtime_member_count += primary_count
        total_canonical_facet_count += len(
            canonical_records
        )

        canonical_unresolved_count = len(
            canonical_unresolved
        )
        surface_pass = (
            side_alignment and
            mapping_pass and
            facet_extraction_pass and
            canonical_unresolved_count == 0 and
            canonical_match and
            family not in (
                'GEOMETRY_MIXED_FACE_EDGE',
                'MESH_NODE',
                'EMPTY_OR_UNRESOLVED',
            )
        )

        runtime_record_hash = tuple_records_sha256(
            runtime_facet_records
            if len(runtime_facet_records) > 0
            else runtime_membership_records
        )

        print(
            'SOURCE_SURFACE_RUNTIME_CONTRACT='
            'NAME:%s|FAMILY:%s|FACE_COUNT:%d|EDGE_COUNT:%d|'
            'ELEMENT_COUNT:%d|NODE_COUNT:%d|SIDE_COUNT:%d|'
            'SURFACE_INSTANCES:%s|PRIMARY_COUNT:%d|SIDE_ALIGNMENT:%s|'
            'RUNTIME_SIDE_SET:%s|CANONICAL_SIDE_SET:%s|'
            'CANONICAL_TYPE:%s|CANONICAL_MEMBER_LINE_COUNT:%d|'
            'CANONICAL_FACET_COUNT:%d|CANONICAL_SHA256:%s|'
            'RUNTIME_COMPARISON_RECORD_COUNT:%d|'
            'RUNTIME_COMPARISON_SHA256:%s|'
            'CANONICAL_COMPARISON_MODE:%s|CANONICAL_MATCH:%s|'
            'CANONICAL_UNRESOLVED_COUNT:%d|'
            'TARGET_MAPPING_PASS:%s|'
            'FACET_EXTRACTION_PASS:%s|PASS:%s' % (
                surface_name,
                family,
                face_count,
                edge_count,
                element_count,
                node_count,
                side_count,
                (
                    ';'.join(surface_instance_values)
                    if len(surface_instance_values) > 0
                    else 'NONE'
                ),
                primary_count,
                yes_no(side_alignment),
                ';'.join(runtime_side_set),
                ';'.join(canonical_sides),
                canonical_surface_record[
                    'surface_type'
                ],
                len(
                    canonical_surface_record[
                        'member_lines'
                    ]
                ),
                len(canonical_records),
                tuple_records_sha256(
                    canonical_records
                ),
                (
                    len(runtime_facet_records)
                    if len(runtime_facet_records) > 0
                    else len(runtime_membership_records)
                ),
                runtime_record_hash,
                canonical_comparison_mode,
                yes_no(canonical_match),
                canonical_unresolved_count,
                yes_no(mapping_pass),
                yes_no(
                    facet_extraction_pass
                ),
                yes_no(surface_pass),
            )
        )

        if (
                canonical_unresolved_count == 0 and
                not canonical_match):
            if canonical_comparison_mode == (
                    'EXACT_ELEMENT_FACE_TOKEN'):
                difference_preview(
                    runtime_facet_records,
                    canonical_records,
                    'RUNTIME',
                    'CANONICAL',
                )
            elif canonical_comparison_mode == (
                    'EXACT_ELEMENT_MEMBERSHIP_WITH_SOURCE_RUNTIME_EDGE_SIDE'):
                canonical_membership_records = []

                for canonical_record in canonical_records:
                    canonical_membership_records.append(
                        (
                            canonical_record[0],
                            canonical_record[1],
                        )
                    )

                canonical_membership_records = list(
                    set(canonical_membership_records)
                )
                canonical_membership_records.sort()
                difference_preview(
                    runtime_membership_records,
                    tuple(canonical_membership_records),
                    'RUNTIME',
                    'CANONICAL',
                )

        if not surface_pass:
            all_surface_pass = False

    family_names = list(
        family_counts.keys()
    )
    family_names.sort()

    for family_name in family_names:
        print(
            'SOURCE_SURFACE_RUNTIME_FAMILY_COUNT='
            'FAMILY:%s|COUNT:%d' % (
                family_name,
                family_counts[
                    family_name
                ],
            )
        )

    all_geometry_buildable = (
        all_geometry_buildable and
        premsh_geometry_surface_count ==
        EXPECTED_SOURCE_ASSEMBLY_SURFACE_COUNT and
        postmesh_surface_count == 0 and
        unresolved_surface_count == 0
    )

    print(
        'SOURCE_SURFACE_RUNTIME_TOTAL_MEMBER_COUNT=%d' %
        total_runtime_member_count
    )
    print(
        'SOURCE_SURFACE_TARGET_UNIQUE_MAPPING_COUNT=%d' %
        total_target_mapping_count
    )
    print(
        'SOURCE_SURFACE_CANONICAL_TOTAL_FACET_COUNT=%d' %
        total_canonical_facet_count
    )
    print(
        'SOURCE_FACE_REQUESTED_SIDE_NONE_COUNT=%d' %
        face_requested_side_none_count
    )
    print(
        'SOURCE_FACE_BOTH_SIDES_FALLBACK_USED_COUNT=%d' %
        face_both_sides_fallback_used_count
    )
    print(
        'SOURCE_FACE_BOTH_SIDES_NONE_COUNT=%d' %
        face_both_sides_none_count
    )
    print(
        'SOURCE_FACE_FACET_EXTRACTION_FAILURE_COUNT=%d' %
        face_facet_extraction_failure_count
    )
    print(
        'SOURCE_FACE_FACET_UNRESOLVED_COUNT=%d' %
        face_facet_unresolved_count
    )
    print(
        'STRICT_FACE_MAPPING_FAILURE_COUNT=%d' %
        strict_face_mapping_failure_count
    )
    print(
        'DIAGNOSTIC_UNIQUE_NEAREST_COUNT=%d' %
        diagnostic_unique_nearest_count
    )
    print(
        'DIAGNOSTIC_NEAREST_WITHIN_CEILING_COUNT=%d' %
        diagnostic_nearest_within_ceiling_count
    )
    print(
        'DIAGNOSTIC_NEAREST_OUTSIDE_CEILING_COUNT=%d' %
        diagnostic_nearest_outside_ceiling_count
    )
    print(
        'MAPPING_DIAGNOSTIC_CEILINGS='
        'COORD:%.17g|AREA:%.17g|NORMAL:%.17g|'
        'AUTHORITY:DIAGNOSTIC_ONLY_NOT_PASS_GATE' % (
            MAPPING_DIAGNOSTIC_COORDINATE_CEILING,
            MAPPING_DIAGNOSTIC_AREA_CEILING,
            MAPPING_DIAGNOSTIC_NORMAL_CEILING,
        )
    )
    print(
        'PREMESH_GEOMETRY_SURFACE_COUNT=%d' %
        premsh_geometry_surface_count
    )
    print(
        'POSTMESH_SURFACE_COUNT=%d' %
        postmesh_surface_count
    )
    print(
        'UNRESOLVED_SURFACE_COUNT=%d' %
        unresolved_surface_count
    )
    print(
        'ALL_114_SOURCE_SURFACES_PREMESH_GEOMETRY_BUILDABLE=%s' %
        yes_no(all_geometry_buildable)
    )
    print(
        'T120_SOURCE_114_SURFACE_RUNTIME_MEMBER_SIDE_'
        'CANONICAL_TARGET_MAPPING_CONTRACT=%s' %
        (
            'PASS'
            if all_surface_pass
            else 'FAIL'
        )
    )
    print(
        'T120_SOURCE_114_SURFACE_RUNTIME_CONTRACT_END'
    )

    return {
        'pass': all_surface_pass,
        'all_geometry_buildable':
            all_geometry_buildable,
        'premesh_geometry_surface_count':
            premsh_geometry_surface_count,
        'postmesh_surface_count':
            postmesh_surface_count,
        'unresolved_surface_count':
            unresolved_surface_count,
        'face_requested_side_none_count':
            face_requested_side_none_count,
        'face_both_sides_fallback_used_count':
            face_both_sides_fallback_used_count,
        'face_both_sides_none_count':
            face_both_sides_none_count,
        'face_facet_extraction_failure_count':
            face_facet_extraction_failure_count,
        'face_facet_unresolved_count':
            face_facet_unresolved_count,
        'strict_face_mapping_failure_count':
            strict_face_mapping_failure_count,
        'diagnostic_unique_nearest_count':
            diagnostic_unique_nearest_count,
        'diagnostic_nearest_within_ceiling_count':
            diagnostic_nearest_within_ceiling_count,
        'diagnostic_nearest_outside_ceiling_count':
            diagnostic_nearest_outside_ceiling_count,
    }


def print_header():
    print(
        'UCFT_STAGE1B_T120_SOURCE_114_SURFACE_RUNTIME_'
        'MEMBER_AND_SIDE_CONTRACT_PROBE_BEGIN'
    )
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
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
    print('READ_ONLY_PROBE=YES')
    print(
        'REV1_FAILURE_CLASS='
        'R2019X_SET_OBJECT_HAS_NO_REFERENCEPOINTS_ATTRIBUTE'
    )
    print(
        'REV3_FINDINGS='
        'ALL_114_SURFACES_CLASSIFIED_AND_116_STRICT_FACE_MAPPING_FAILURES'
    )
    print(
        'REV4_CHANGE_SCOPE='
        'STRICT_FACE_MAPPING_RESIDUAL_DIAGNOSTIC_ONLY'
    )
    print(
        'TARGET_FACE_MAPPING_TOLERANCE_RELAXATION=NO'
    )
    print(
        'RESIDUAL_DIAGNOSTIC_CHANGES_MAPPING_PASS=NO'
    )
    print(
        'MAPPING_DIAGNOSTIC_TOP_K=%d' %
        MAPPING_DIAGNOSTIC_TOP_K
    )
    print(
        'FACE_GETELEMENTFACES_ALLOWED_FALLBACK='
        'REQUESTED_SIDE_TO_BOTH_SIDES_ONLY'
    )
    print(
        'FACE_GETELEMENTFACES_NONE_CAUSES_CRASH=NO'
    )
    print(
        'SOURCE_SET_REFERENCEPOINTS_MEMBER_ACCESS_ATTEMPTED=NO'
    )
    print(
        'SOURCE_SET_REFERENCE_POINT_EXCLUSION_AUTHORITY='
        'LOCKED_SOURCE_SET_NAME_PARTITION'
    )
    print(
        'SOURCE_SURFACE_DIRECT_DOCUMENTED_MEMBERS='
        'faces;edges;elements;nodes;sides;instances'
    )
    print(
        'SOURCE_GEOMETRY_DIRECT_DOCUMENTED_METHODS='
        'Face.getCentroid;Face.getNormal;Face.getSize;'
        'Face.getVertices;Face.getElementFaces;'
        'Edge.getSize;Edge.getVertices;Edge.getElements'
    )
    print(
        'TARGET_MAPPING_AUTHORITY='
        'GLOBAL_GEOMETRY_SIGNATURE_WITH_TOLERANT_UNIQUE_MATCH'
    )
    print(
        'CANONICAL_CORRESPONDENCE_AUTHORITY='
        'LOCKED_INPUT_ELSET_LABEL_AND_ELEMENT_FACE_TOKEN_EXPANSION'
    )
    print(
        'CANONICAL_TYPE_ELEMENT_DOES_NOT_PRECLASSIFY_'
        'NATIVE_MDB_SURFACE_FAMILY=YES'
    )
    print(
        'COORDINATE_TOLERANCE=%.16g' %
        COORDINATE_TOLERANCE
    )
    print(
        'LENGTH_TOLERANCE=%.16g' %
        LENGTH_TOLERANCE
    )
    print(
        'AREA_TOLERANCE=%.16g' %
        AREA_TOLERANCE
    )
    print(
        'NORMAL_TOLERANCE=%.16g' %
        NORMAL_TOLERANCE
    )
    print(
        'SOURCE_MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'TARGET_MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print('SET_CREATION_AUTHORIZED=NO')
    print('SURFACE_CREATION_AUTHORIZED=NO')
    print('MESH_ACTION_AUTHORIZED=NO')
    print('FILE_WRITE_AUTHORIZED=NO')
    print('MDB_SAVE_AUTHORIZED=NO')
    print('JOB_ACTION_AUTHORIZED=NO')
    print(
        'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
    )


def validate_probe_environment():
    validate_environment()

    prior_pass = exact_file_contract(
        PRIOR_BLUEPRINT_AUDIT_PATH,
        PRIOR_BLUEPRINT_AUDIT_SIZE,
        PRIOR_BLUEPRINT_AUDIT_SHA256,
    )

    print(
        'PRIOR_BLUEPRINT_AUDIT_REV3_FILE_CONTRACT=%s' %
        (
            'PASS'
            if prior_pass
            else 'FAIL'
        )
    )

    if not prior_pass:
        raise SurfaceRuntimeProbeError(
            'PRIOR_BLUEPRINT_AUDIT_FILE_CONTRACT_FAILED'
        )


def print_failure():
    print(
        'UCFT_STAGE1B_T120_SOURCE_114_SURFACE_RUNTIME_'
        'MEMBER_AND_SIDE_CONTRACT_PROBE_FAILED'
    )
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print(
        'FAILED_OBJECT_NAME=%s' %
        CURRENT_OBJECT_NAME
    )
    print('FAILED_DETAIL=%s' % CURRENT_DETAIL)
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    before_source_snapshot = None
    before_target_snapshot = None

    print_header()

    try:
        validate_probe_environment()

        source_model = mdb.models[
            SOURCE_MODEL_NAME
        ]
        target_model = mdb.models[
            TARGET_MODEL_NAME
        ]

        before_source_snapshot = source_snapshot()
        before_target_snapshot = target_snapshot()

        validate_target_precondition(
            target_model
        )

        set_context(
            'PARSE_CANONICAL_REGION_BLUEPRINT',
            'NONE',
            'ASSEMBLY_SET_AND_SURFACE_BLOCKS',
        )

        blueprint = parse_canonical_region_blueprint(
            CANONICAL_INPUT_PATH
        )

        set_result = probe_remaining_source_sets(
            source_model,
            blueprint,
        )
        surface_result = probe_source_surfaces(
            source_model,
            target_model,
            blueprint,
        )

        source_unchanged = compare_snapshots(
            before_source_snapshot,
            source_snapshot(),
            'SOURCE_READ_ONLY_INVARIANTS',
        )
        target_unchanged = compare_snapshots(
            before_target_snapshot,
            target_snapshot(),
            'TARGET_READ_ONLY_INVARIANTS',
        )

        if (
                not source_unchanged or
                not target_unchanged):
            raise SurfaceRuntimeProbeError(
                'READ_ONLY_INVARIANTS_FAILED'
            )

        probe_pass = (
            set_result['pass'] and
            set_result['all_classified'] and
            surface_result['pass']
        )
        surface_build_script_generation = (
            probe_pass and
            surface_result[
                'all_geometry_buildable'
            ]
        )

        print(
            'T120_SOURCE_114_SURFACE_RUNTIME_MEMBER_AND_SIDE_'
            'CONTRACT_PROBE=%s' %
            (
                'PASS'
                if probe_pass
                else 'FAIL'
            )
        )
        print(
            'SOURCE_READ_ONLY_INVARIANTS_FINAL=PASS'
        )
        print(
            'TARGET_READ_ONLY_INVARIANTS_FINAL=PASS'
        )
        print(
            'T120_REMAINING_FOUR_ASSEMBLY_SETS_PHASE=%s' %
            set_result['overall_phase']
        )
        print(
            'T120_REMAINING_PREMESH_GEOMETRY_SET_COUNT=%d' %
            set_result[
                'premesh_geometry_set_count'
            ]
        )
        print(
            'T120_REMAINING_POSTMESH_ELEMENT_SET_COUNT=%d' %
            set_result[
                'postmesh_element_set_count'
            ]
        )
        print(
            'T120_REMAINING_FOUR_ASSEMBLY_SET_BUILD_AUTHORIZED=NO'
        )
        print(
            'T120_CANONICAL_ONLY_INTERNAL_SURFACE_BUILD_AUTHORIZED=NO'
        )
        print(
            'T120_SOURCE_114_SURFACE_CONTROLLED_BUILD_SCRIPT_'
            'GENERATION_AUTHORIZED=%s' %
            yes_no(
                surface_build_script_generation
            )
        )
        print(
            'T120_SOURCE_114_SURFACE_RUNTIME_BUILD_AUTHORIZED=NO'
        )
        print(
            'T120_REMAINING_ASSEMBLY_REGION_BUILD_AUTHORIZED=NO'
        )
        print(
            'T120_MATERIAL_SECTION_MESH_BUILD_AUTHORIZED=NO'
        )
        print(
            'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
        )

        if not probe_pass:
            set_context(
                'EVALUATE_STRICT_TARGET_FACE_MAPPING',
                'MULTIPLE_SOURCE_FACE_MEMBERS',
                'STRICT_MAPPING_FAILURES_WITH_RESIDUAL_DIAGNOSTICS',
            )
            raise SurfaceRuntimeProbeError(
                'SOURCE_SURFACE_RUNTIME_CONTRACT_FAILED'
            )

        if surface_build_script_generation:
            print(
                'NEXT_STEP=GENERATE_T120_SOURCE_114_NATIVE_'
                'GEOMETRY_SURFACE_CONTROLLED_BUILD_AND_'
                'POSTBUILD_AUDIT'
            )
        else:
            print(
                'NEXT_STEP=CLASSIFY_NON_GEOMETRY_SURFACES_AND_'
                'LOCK_POSTMESH_REGION_REBUILD_PHASE'
            )

        print(
            'UCFT_STAGE1B_T120_SOURCE_114_SURFACE_RUNTIME_'
            'MEMBER_AND_SIDE_CONTRACT_PROBE_END'
        )
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure()

        source_unchanged = False
        target_unchanged = False

        if before_source_snapshot is not None:
            try:
                source_unchanged = (
                    before_source_snapshot ==
                    source_snapshot()
                )
            except Exception:
                source_unchanged = False

        if before_target_snapshot is not None:
            try:
                target_unchanged = (
                    before_target_snapshot ==
                    target_snapshot()
                )
            except Exception:
                target_unchanged = False

        print(
            'SOURCE_READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' %
            (
                'PASS'
                if source_unchanged
                else 'NOT_PROVEN'
            )
        )
        print(
            'TARGET_READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' %
            (
                'PASS'
                if target_unchanged
                else 'NOT_PROVEN'
            )
        )
        print(
            'T120_SOURCE_114_SURFACE_RUNTIME_MEMBER_AND_SIDE_'
            'CONTRACT_PROBE=FAILED_SAFE'
        )
        print(
            'T120_SOURCE_114_SURFACE_CONTROLLED_BUILD_SCRIPT_'
            'GENERATION_AUTHORIZED=NO'
        )
        print(
            'T120_SOURCE_114_SURFACE_RUNTIME_BUILD_AUTHORIZED=NO'
        )
        print(
            'T120_REMAINING_ASSEMBLY_REGION_BUILD_AUTHORIZED=NO'
        )
        print(
            'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
        )

        if source_unchanged and target_unchanged:
            print(
                'SCRIPT_END=NORMAL_AFTER_READ_ONLY_FAILURE'
            )
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_WITH_'
                'PARTIAL_READ_ONLY_EVALUATION'
            )


main()

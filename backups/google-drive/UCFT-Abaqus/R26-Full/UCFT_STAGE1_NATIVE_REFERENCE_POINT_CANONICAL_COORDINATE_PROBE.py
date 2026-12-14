# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_STAGE1_NATIVE_REFERENCE_POINT_'
    'CANONICAL_COORDINATE_PROBE.py')
SCRIPT_REVISION = 1
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1_NATIVE_RP_CANONICAL_R1_'
    'LOCKED_INPUT_ASSEMBLY_NODE_NSET_CLOSURE')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')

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

BUILD_SCRIPT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_NATIVE_OBJECT_REBUILD_SCRIPT.py')
EXPECTED_BUILD_SCRIPT_SIZE = 58972
EXPECTED_BUILD_SCRIPT_SHA256 = (
    '74c77046eb900bf79c61f9f5674a389a'
    'e6a9791b1e6461dba78bbd9f0f627c46')

REV2_PROBE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_NATIVE_REFERENCE_POINT_'
    r'SOURCE_CONTRACT_PROBE_REV2.py')
EXPECTED_REV2_PROBE_SIZE = 29011
EXPECTED_REV2_PROBE_SHA256 = (
    '40f4ae81728e5ca282a56fab0e958959'
    'a7252374aa57a338152c41279298dc3d')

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

EXPECTED_REFERENCE_POINT_COUNT = 2
EXPECTED_COUPLING_COUNT = 2
COORDINATE_TOLERANCE = 1.0e-8

REGION_EXPECTED_OUTER_MODULE = '__builtin__'
REGION_EXPECTED_OUTER_NAME = 'tuple'
REGION_EXPECTED_LENGTH = 5
REGION_EXPECTED_ITEM_TYPES = (
    (
        '__builtin__',
        'str',
    ),
    (
        '__builtin__',
        'str',
    ),
    (
        '__builtin__',
        'int',
    ),
    (
        '__builtin__',
        'int',
    ),
    (
        '__builtin__',
        'int',
    ),
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MODEL_LABEL = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_OBJECT_NAME = 'NONE'
CURRENT_PATH = 'NONE'
CURRENT_DETAIL = 'NONE'


class CanonicalReferencePointProbeError(Exception):
    pass


def yes_no(value):
    if value:
        return 'YES'

    return 'NO'


def set_context(
        stage,
        model_label,
        model_name,
        object_type,
        object_name,
        path,
        detail):

    global CURRENT_STAGE
    global CURRENT_MODEL_LABEL
    global CURRENT_MODEL_NAME
    global CURRENT_OBJECT_TYPE
    global CURRENT_OBJECT_NAME
    global CURRENT_PATH
    global CURRENT_DETAIL

    CURRENT_STAGE = stage
    CURRENT_MODEL_LABEL = model_label
    CURRENT_MODEL_NAME = model_name
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_OBJECT_NAME = object_name
    CURRENT_PATH = path
    CURRENT_DETAIL = detail


def normalize_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(
                path)))


def sorted_keys(repository):
    values = list(
        repository.keys())
    values.sort()

    return tuple(
        values)


def value_bytes(value):
    if isinstance(
            value,
            bytes):

        return value

    return value.encode(
        'utf-8')


def read_binary(path):
    handle = open(
        path,
        'rb')

    try:
        return handle.read()
    finally:
        handle.close()


def decode_ascii(data):
    try:
        return data.decode(
            'ascii')
    except Exception:
        raise CanonicalReferencePointProbeError(
            'NON_ASCII_CANONICAL_INPUT')


def file_signature(path):
    if not os.path.isfile(
            path):

        return {
            'exists':
                False,
            'size':
                -1,
            'sha256':
                'NONE',
            'ascii':
                False,
        }

    data = read_binary(
        path)
    ascii_pass = True

    try:
        data.decode(
            'ascii')
    except Exception:
        ascii_pass = False

    return {
        'exists':
            True,
        'size':
            len(
                data),
        'sha256':
            hashlib.sha256(
                data).hexdigest(),
        'ascii':
            ascii_pass,
    }


def exact_file_contract(
        path,
        expected_size,
        expected_hash):

    signature = file_signature(
        path)

    return (
        signature,
        signature[
            'exists'] and
        signature[
            'size'] ==
        expected_size and
        signature[
            'sha256'] ==
        expected_hash and
        signature[
            'ascii'])


def keyword_name(block):
    for line in block.splitlines():
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith(
                '**'):

            continue

        if not stripped.startswith(
                '*'):

            return 'NONE'

        return (
            stripped[1:].split(
                ',',
                1)[0].strip().upper())

    return 'NONE'


def keyword_snapshot(model):
    blocks = tuple(
        model.keywordBlock.sieBlocks)
    digest = hashlib.sha256()
    counts = {
        'CLOAD':
            0,
        'DLOAD':
            0,
        'DSLOAD':
            0,
    }

    for block in blocks:
        data = value_bytes(
            block)
        digest.update(
            str(
                len(
                    data)).encode(
                        'ascii'))
        digest.update(
            b':')
        digest.update(
            data)
        digest.update(
            b'\n')

        current_name = keyword_name(
            block)

        if current_name in counts:
            counts[
                current_name] += 1

    return (
        int(
            model.keywordBlock.edited),
        float(
            model.keywordBlock.lastSynchCount),
        len(
            blocks),
        digest.hexdigest(),
        counts[
            'CLOAD'],
        counts[
            'DLOAD'],
        counts[
            'DSLOAD'],
    )


def keyword_snapshot_matches(
        label,
        actual):

    expected = (
        EXPECTED_KEYWORDBLOCKS[
            label])

    return (
        actual[
            0] ==
        expected[
            0] and
        abs(
            actual[
                1] -
            expected[
                1]) <=
        0.1 and
        actual[
            2] ==
        expected[
            2] and
        actual[
            3] ==
        expected[
            3] and
        actual[
            4:] ==
        expected[
            4:])


def normalized_keyword(line):
    stripped = line.strip()

    if not stripped.startswith(
            '*'):

        return 'NONE'

    if stripped.startswith(
            '**'):

        return 'COMMENT'

    return (
        stripped[1:].split(
            ',',
            1)[0].strip().upper())


def keyword_parameter(
        line,
        parameter_name):

    target = (
        parameter_name.strip().upper())
    fragments = line.split(
        ',')
    index = 1

    while index < len(
            fragments):

        current = (
            fragments[
                index].strip())
        pieces = current.split(
            '=',
            1)

        if (
                len(
                    pieces) ==
                2 and
                pieces[
                    0].strip().upper() ==
                target):

            return (
                pieces[
                    1].strip())

        index += 1

    return 'NONE'


def integer_tokens(line):
    records = []

    for fragment in line.split(
            ','):

        token = fragment.strip()

        if not token:
            continue

        try:
            records.append(
                int(
                    token))
        except Exception:
            raise CanonicalReferencePointProbeError(
                'NONINTEGER_ASSEMBLY_NSET_TOKEN')

    return tuple(
        records)


def expand_generate(values):
    if len(
            values) not in (
                2,
                3):

        raise CanonicalReferencePointProbeError(
            'INVALID_NSET_GENERATE_RECORD')

    start_value = values[
        0]
    end_value = values[
        1]
    increment = (
        values[
            2]
        if len(
            values) ==
        3
        else
        1)

    if increment == 0:
        raise CanonicalReferencePointProbeError(
            'ZERO_NSET_GENERATE_INCREMENT')

    records = []
    current = start_value

    if increment > 0:
        while current <= end_value:
            records.append(
                current)
            current += increment
    else:
        while current >= end_value:
            records.append(
                current)
            current += increment

    return tuple(
        records)


def parse_node_record(
        line,
        line_number):

    fragments = line.split(
        ',')

    if (
            len(
                fragments) <
            4):

        raise CanonicalReferencePointProbeError(
            'ASSEMBLY_NODE_RECORD_TOO_SHORT')

    try:
        label = int(
            fragments[
                0].strip())
        coordinates = (
            float(
                fragments[
                    1].strip()),
            float(
                fragments[
                    2].strip()),
            float(
                fragments[
                    3].strip()),
        )
    except Exception:
        raise CanonicalReferencePointProbeError(
            'ASSEMBLY_NODE_RECORD_PARSE_FAILED')

    return (
        label,
        coordinates,
        line_number,
    )


def parse_canonical_assembly_contract(
        path):

    set_context(
        'PARSE_CANONICAL_ASSEMBLY_CONTRACT',
        CURRENT_MODEL_LABEL,
        CURRENT_MODEL_NAME,
        'CanonicalInput',
        'ASSEMBLY_NODE_NSET',
        path,
        'READ_ONLY_PARSE')

    data = read_binary(
        path)
    text = decode_ascii(
        data)
    lines = text.splitlines()

    part_depth = 0
    assembly_depth = 0
    instance_depth = 0
    active_mode = 'NONE'
    active_nset = 'NONE'
    active_generate = False
    active_nset_has_instance = False
    active_node_nset = 'NONE'

    nodes = {}
    node_source_lines = {}
    nsets = {}
    nset_source_lines = {}
    assembly_node_block_count = 0
    assembly_nset_block_count = 0
    skipped_instance_nset_block_count = 0
    line_number = 0

    for line in lines:
        line_number += 1
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith(
                '**'):

            continue

        if stripped.startswith(
                '*'):

            current_keyword = normalized_keyword(
                stripped)
            active_mode = 'NONE'
            active_nset = 'NONE'
            active_generate = False
            active_nset_has_instance = False
            active_node_nset = 'NONE'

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

            if (
                    assembly_depth >
                    0 and
                    instance_depth ==
                    0 and
                    part_depth ==
                    0):

                if current_keyword == 'NODE':
                    active_mode = (
                        'ASSEMBLY_NODE')
                    active_node_nset = (
                        keyword_parameter(
                            stripped,
                            'NSET'))
                    assembly_node_block_count += 1

                    if (
                            active_node_nset !=
                            'NONE' and
                            active_node_nset not in
                            nsets):

                        nsets[
                            active_node_nset] = []
                        nset_source_lines[
                            active_node_nset] = []

                elif current_keyword == 'NSET':
                    active_nset = (
                        keyword_parameter(
                            stripped,
                            'NSET'))
                    instance_parameter = (
                        keyword_parameter(
                            stripped,
                            'INSTANCE'))
                    active_nset_has_instance = (
                        instance_parameter !=
                        'NONE')
                    active_generate = (
                        ', GENERATE' in
                        stripped.upper() or
                        stripped.upper().endswith(
                            ',GENERATE'))

                    if active_nset == 'NONE':
                        raise CanonicalReferencePointProbeError(
                            'ASSEMBLY_NSET_NAME_MISSING')

                    if active_nset_has_instance:
                        active_mode = (
                            'SKIP_INSTANCE_NSET')
                        skipped_instance_nset_block_count += 1
                    else:
                        active_mode = (
                            'ASSEMBLY_NSET')
                        assembly_nset_block_count += 1

                        if active_nset not in nsets:
                            nsets[
                                active_nset] = []
                            nset_source_lines[
                                active_nset] = []

            continue

        if active_mode == 'ASSEMBLY_NODE':
            label, coordinates, source_line = (
                parse_node_record(
                    line,
                    line_number))

            if label in nodes:
                if nodes[
                        label] != coordinates:

                    raise CanonicalReferencePointProbeError(
                        'DUPLICATE_ASSEMBLY_NODE_LABEL_WITH_DIFFERENT_COORDINATES')
            else:
                nodes[
                    label] = coordinates
                node_source_lines[
                    label] = source_line

            if active_node_nset != 'NONE':
                nsets[
                    active_node_nset].append(
                        label)
                nset_source_lines[
                    active_node_nset].append(
                        line_number)

        elif active_mode == 'ASSEMBLY_NSET':
            values = integer_tokens(
                line)

            if active_generate:
                values = expand_generate(
                    values)

            nsets[
                active_nset].extend(
                    values)
            nset_source_lines[
                active_nset].append(
                    line_number)

        elif active_mode == 'SKIP_INSTANCE_NSET':
            continue

    normalized_nsets = {}
    normalized_nset_lines = {}

    for name in nsets.keys():
        normalized_nsets[
            name] = tuple(
                nsets[
                    name])
        normalized_nset_lines[
            name] = tuple(
                nset_source_lines[
                    name])

    return {
        'path':
            path,
        'line_count':
            len(
                lines),
        'part_depth':
            part_depth,
        'assembly_depth':
            assembly_depth,
        'instance_depth':
            instance_depth,
        'assembly_node_block_count':
            assembly_node_block_count,
        'assembly_nset_block_count':
            assembly_nset_block_count,
        'skipped_instance_nset_block_count':
            skipped_instance_nset_block_count,
        'nodes':
            nodes,
        'node_source_lines':
            node_source_lines,
        'nsets':
            normalized_nsets,
        'nset_source_lines':
            normalized_nset_lines,
    }


def qualified_type(value):
    value_type = type(
        value)

    return (
        value_type.__module__,
        value_type.__name__,
    )


def validate_region_tuple(
        value):

    outer_type = qualified_type(
        value)
    length_pass = False
    length_value = -1

    try:
        length_value = len(
            value)
        length_pass = (
            length_value ==
            REGION_EXPECTED_LENGTH)
    except Exception:
        length_pass = False

    print(
        'CONTROL_POINT_REGION_OUTER_TYPE=%s.%s' % (
            outer_type[
                0],
            outer_type[
                1]))
    print(
        'CONTROL_POINT_REGION_LENGTH=%d' % (
            length_value))

    outer_pass = (
        outer_type ==
        (
            REGION_EXPECTED_OUTER_MODULE,
            REGION_EXPECTED_OUTER_NAME,
        ))
    items_pass = True
    items = []

    if length_pass:
        index = 0

        while index < (
                REGION_EXPECTED_LENGTH):

            current_item = value[
                index]
            current_type = qualified_type(
                current_item)
            expected_type = (
                REGION_EXPECTED_ITEM_TYPES[
                    index])
            type_match = (
                current_type ==
                expected_type)

            print(
                'CONTROL_POINT_REGION_ITEM=%d|'
                'TYPE=%s.%s|EXPECTED=%s.%s|'
                'MATCH=%s|VALUE=%s' % (
                    index,
                    current_type[
                        0],
                    current_type[
                        1],
                    expected_type[
                        0],
                    expected_type[
                        1],
                    yes_no(
                        type_match),
                    str(
                        current_item)))

            if not type_match:
                items_pass = False

            items.append(
                current_item)
            index += 1
    else:
        items_pass = False

    contract = (
        outer_pass and
        length_pass and
        items_pass)

    print(
        'CONTROL_POINT_REGION_CONTRACT=%s' % (
            yes_no(
                contract)))

    if not contract:
        raise CanonicalReferencePointProbeError(
            'CONTROL_POINT_REGION_CONTRACT_FAILED')

    return tuple(
        items)


def normalized_name(value):
    return (
        str(
            value).strip().upper())


def region_name_candidates(
        region_name):

    records = [
        region_name,
    ]

    if normalized_name(
            region_name).startswith(
                'ASSEMBLY_'):

        records.append(
            region_name[
                len(
                    'ASSEMBLY_'):])
    else:
        records.append(
            'ASSEMBLY_' +
            region_name)

    unique = {}

    for value in records:
        unique[
            normalized_name(
                value)] = value

    keys = list(
        unique.keys())
    keys.sort()

    return tuple(
        unique[
            key]
        for key in keys)


def coordinate_equal(
        left_value,
        right_value):

    return (
        abs(
            left_value[
                0] -
            right_value[
                0]) <=
        COORDINATE_TOLERANCE and
        abs(
            left_value[
                1] -
            right_value[
                1]) <=
        COORDINATE_TOLERANCE and
        abs(
            left_value[
                2] -
            right_value[
                2]) <=
        COORDINATE_TOLERANCE)


def coordinate_text(value):
    return (
        '%.17g,%.17g,%.17g' % (
            value[
                0],
            value[
                1],
            value[
                2]))


def resolve_control_point(
        parsed,
        region_name):

    candidates = region_name_candidates(
        region_name)
    matched_nsets = []

    for nset_name in sorted(
            parsed[
                'nsets'].keys()):

        nset_normalized = normalized_name(
            nset_name)
        matched = False

        for candidate in candidates:
            if (
                    nset_normalized ==
                    normalized_name(
                        candidate)):

                matched = True
                break

        if matched:
            matched_nsets.append(
                (
                    nset_name,
                    parsed[
                        'nsets'][
                            nset_name],
                ))

    print(
        'CONTROL_POINT_REGION_NAME=%s' % (
            region_name))
    print(
        'CONTROL_POINT_NSET_CANDIDATES=%s' % (
            ';'.join(
                candidates)))
    print(
        'CONTROL_POINT_MATCHED_NSET_COUNT=%d' % (
            len(
                matched_nsets)))

    coordinate_candidates = []

    for nset_name, labels in (
            matched_nsets):

        print(
            'CONTROL_POINT_MATCHED_NSET=%s|'
            'LABEL_COUNT=%d|LABELS=%s' % (
                nset_name,
                len(
                    labels),
                ';'.join(
                    str(
                        value)
                    for value in
                    labels)
                if labels
                else
                'NONE'))

        if (
                len(
                    labels) ==
                1 and
                labels[
                    0] in
                parsed[
                    'nodes']):

            node_label = labels[
                0]
            coordinate_candidates.append(
                (
                    nset_name,
                    node_label,
                    parsed[
                        'nodes'][
                            node_label],
                ))

    print(
        'CONTROL_POINT_COORDINATE_CANDIDATE_COUNT=%d' % (
            len(
                coordinate_candidates)))

    for (
            nset_name,
            node_label,
            coordinates) in (
                coordinate_candidates):

        print(
            'CONTROL_POINT_COORDINATE_CANDIDATE='
            '%s|NODE_LABEL=%d|XYZ=%s|'
            'NODE_SOURCE_LINE=%d' % (
                nset_name,
                node_label,
                coordinate_text(
                    coordinates),
                parsed[
                    'node_source_lines'][
                        node_label]))

    unique_labels = []
    unique_coordinates = []

    for (
            nset_name,
            node_label,
            coordinates) in (
                coordinate_candidates):

        if node_label not in unique_labels:
            unique_labels.append(
                node_label)

        found = False

        for current in unique_coordinates:
            if coordinate_equal(
                    current,
                    coordinates):

                found = True
                break

        if not found:
            unique_coordinates.append(
                coordinates)

    resolved = (
        len(
            coordinate_candidates) >
        0 and
        len(
            unique_labels) ==
        1 and
        len(
            unique_coordinates) ==
        1)

    print(
        'CONTROL_POINT_UNIQUE_NODE_LABEL_COUNT=%d' % (
            len(
                unique_labels)))
    print(
        'CONTROL_POINT_UNIQUE_COORDINATE_COUNT=%d' % (
            len(
                unique_coordinates)))
    print(
        'CONTROL_POINT_COORDINATE_RESOLVED=%s' % (
            yes_no(
                resolved)))
    print(
        'CONTROL_POINT_RESOLVED_XYZ=%s' % (
            coordinate_text(
                unique_coordinates[
                    0])
            if resolved
            else
            'NONE'))

    if not resolved:
        raise CanonicalReferencePointProbeError(
            'CONTROL_POINT_COORDINATE_NOT_UNIQUELY_RESOLVED')

    return (
        unique_labels[
            0],
        unique_coordinates[
            0],
        tuple(
            matched_nsets),
    )


def alias_single_node_nsets(
        parsed,
        node_label):

    records = []

    for nset_name in sorted(
            parsed[
                'nsets'].keys()):

        labels = (
            parsed[
                'nsets'][
                    nset_name])

        if (
                len(
                    labels) ==
                1 and
                labels[
                    0] ==
                node_label):

            records.append(
                nset_name)

    return tuple(
        records)


def feature_signature(assembly):
    records = []

    for key in sorted_keys(
            assembly.featuresById):

        feature = (
            assembly.featuresById[
                key])

        if str(
                feature.name).upper().startswith(
                    'RP-'):

            records.append(
                (
                    int(
                        key),
                    str(
                        feature.name),
                    int(
                        feature.id),
                    bool(
                        feature.isSuppressed()),
                ))

    return tuple(
        records)


def read_model_control_point_contract(
        label,
        model_name,
        canonical_path):

    set_context(
        'READ_MODEL_CONTROL_POINT_CONTRACT',
        label,
        model_name,
        'Coupling',
        'ALL',
        canonical_path,
        'NATIVE_REGION_TO_CANONICAL_NODE_NSET')

    model = mdb.models[
        model_name]
    parsed = (
        parse_canonical_assembly_contract(
            canonical_path))
    assembly = model.rootAssembly
    records = []
    coupling_count = 0

    print(
        'CANONICAL_RP_MODEL_BEGIN')
    print(
        'MODEL_LABEL=%s' % (
            label))
    print(
        'MODEL_NAME=%s' % (
            model_name))
    print(
        'CANONICAL_INPUT_PATH=%s' % (
            canonical_path))
    print(
        'CANONICAL_INPUT_LINE_COUNT=%d' % (
            parsed[
                'line_count']))
    print(
        'FINAL_PART_DEPTH=%d' % (
            parsed[
                'part_depth']))
    print(
        'FINAL_ASSEMBLY_DEPTH=%d' % (
            parsed[
                'assembly_depth']))
    print(
        'FINAL_INSTANCE_DEPTH=%d' % (
            parsed[
                'instance_depth']))
    print(
        'ASSEMBLY_NODE_BLOCK_COUNT=%d' % (
            parsed[
                'assembly_node_block_count']))
    print(
        'ASSEMBLY_NSET_BLOCK_COUNT=%d' % (
            parsed[
                'assembly_nset_block_count']))
    print(
        'SKIPPED_INSTANCE_NSET_BLOCK_COUNT=%d' % (
            parsed[
                'skipped_instance_nset_block_count']))
    print(
        'ASSEMBLY_NODE_COUNT=%d' % (
            len(
                parsed[
                    'nodes'])))
    print(
        'ASSEMBLY_NODE_LABELS=%s' % (
            ';'.join(
                str(
                    value)
                for value in
                sorted(
                    parsed[
                        'nodes'].keys()))
            if parsed[
                'nodes']
            else
            'NONE'))
    print(
        'ASSEMBLY_NSET_COUNT=%d' % (
            len(
                parsed[
                    'nsets'])))
    print(
        'REFERENCE_POINT_REPOSITORY_COUNT=%d' % (
            len(
                assembly.referencePoints)))
    print(
        'REFERENCE_POINT_REPOSITORY_KEYS=%s' % (
            ';'.join(
                str(
                    value)
                for value in
                sorted_keys(
                    assembly.referencePoints))))
    print(
        'RP_FEATURE_SIGNATURE=%s' % (
            ';'.join(
                '%d:%s:%d:%s' % (
                    record[
                        0],
                    record[
                        1],
                    record[
                        2],
                    str(
                        record[
                            3]))
                for record in
                feature_signature(
                    assembly))
            if feature_signature(
                assembly)
            else
            'NONE'))

    scope_closed = (
        parsed[
            'part_depth'] ==
        0 and
        parsed[
            'assembly_depth'] ==
        0 and
        parsed[
            'instance_depth'] ==
        0)

    print(
        'CANONICAL_SCOPE_DEPTH_CLOSED=%s' % (
            yes_no(
                scope_closed)))

    if not scope_closed:
        raise CanonicalReferencePointProbeError(
            'CANONICAL_SCOPE_DEPTH_NOT_CLOSED')

    for constraint_name in sorted_keys(
            model.constraints):

        constraint = (
            model.constraints[
                constraint_name])

        if type(
                constraint).__name__ != (
                    'Coupling'):

            continue

        coupling_count += 1
        set_context(
            'READ_COUPLING_CONTROL_POINT',
            label,
            model_name,
            'Coupling',
            str(
                constraint_name),
            canonical_path,
            'OFFICIAL_CONTROLPOINT_REGION')

        print(
            'COUPLING_CONTROL_POINT_RECORD_BEGIN')
        print(
            'COUPLING_NAME=%s' % (
                constraint_name))
        print(
            'COUPLING_RUNTIME_TYPE=%s.%s' % (
                type(
                    constraint).__module__,
                type(
                    constraint).__name__))

        region_items = validate_region_tuple(
            constraint.controlPoint)
        region_name = str(
            region_items[
                0])
        node_label, coordinates, matched_nsets = (
            resolve_control_point(
                parsed,
                region_name))
        aliases = alias_single_node_nsets(
            parsed,
            node_label)

        print(
            'CONTROL_POINT_NODE_LABEL=%d' % (
                node_label))
        print(
            'CONTROL_POINT_ALIAS_NSET_COUNT=%d' % (
                len(
                    aliases)))
        print(
            'CONTROL_POINT_ALIAS_NSET_NAMES=%s' % (
                ';'.join(
                    aliases)
                if aliases
                else
                'NONE'))
        print(
            'COUPLING_CONTROL_POINT_RECORD_END')

        records.append(
            (
                str(
                    constraint_name),
                region_name,
                tuple(
                    region_items[
                        1:]),
                int(
                    node_label),
                coordinates,
                aliases,
            ))

    unique_node_labels = sorted(
        set(
            record[
                3]
            for record in
            records))
    unique_coordinates = []

    for record in records:
        coordinates = record[
            4]
        found = False

        for current in unique_coordinates:
            if coordinate_equal(
                    current,
                    coordinates):

                found = True
                break

        if not found:
            unique_coordinates.append(
                coordinates)

    print(
        'COUPLING_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
            coupling_count,
            EXPECTED_COUPLING_COUNT,
            yes_no(
                coupling_count ==
                EXPECTED_COUPLING_COUNT)))
    print(
        'UNIQUE_CONTROL_POINT_NODE_LABEL_COUNT=%d' % (
            len(
                unique_node_labels)))
    print(
        'UNIQUE_CONTROL_POINT_NODE_LABELS=%s' % (
            ';'.join(
                str(
                    value)
                for value in
                unique_node_labels)))
    print(
        'UNIQUE_CONTROL_POINT_COORDINATE_COUNT=%d' % (
            len(
                unique_coordinates)))
    print(
        'UNIQUE_CONTROL_POINT_COORDINATES=%s' % (
            ';'.join(
                coordinate_text(
                    value)
                for value in
                unique_coordinates)))

    model_contract = (
        len(
            assembly.referencePoints) ==
        EXPECTED_REFERENCE_POINT_COUNT and
        len(
            feature_signature(
                assembly)) ==
        EXPECTED_REFERENCE_POINT_COUNT and
        coupling_count ==
        EXPECTED_COUPLING_COUNT and
        len(
            records) ==
        EXPECTED_COUPLING_COUNT and
        len(
            unique_node_labels) ==
        EXPECTED_REFERENCE_POINT_COUNT and
        len(
            unique_coordinates) ==
        EXPECTED_REFERENCE_POINT_COUNT and
        len(
            parsed[
                'nodes']) >=
        EXPECTED_REFERENCE_POINT_COUNT)

    print(
        'CANONICAL_RP_MODEL_CONTRACT=%s' % (
            yes_no(
                model_contract)))
    print(
        'CANONICAL_RP_MODEL_END')

    if not model_contract:
        raise CanonicalReferencePointProbeError(
            'MODEL_CANONICAL_RP_CONTRACT_FAILED')

    return tuple(
        records)


def semantic_coordinate_signature(records):
    values = []

    for record in records:
        values.append(
            (
                record[
                    0],
                record[
                    2],
                record[
                    3],
                record[
                    4],
            ))

    values.sort()

    return tuple(
        values)


def source_snapshot():
    records = []

    for (
            label,
            model_name,
            canonical_path,
            expected_size,
            expected_hash) in (
                MODEL_SPECS):

        model = mdb.models[
            model_name]
        coupling_regions = []

        for constraint_name in sorted_keys(
                model.constraints):

            constraint = (
                model.constraints[
                    constraint_name])

            if type(
                    constraint).__name__ == (
                        'Coupling'):

                coupling_regions.append(
                    (
                        str(
                            constraint_name),
                        tuple(
                            constraint.controlPoint),
                    ))

        canonical_signature = file_signature(
            canonical_path)

        records.append(
            (
                label,
                model_name,
                keyword_snapshot(
                    model),
                sorted_keys(
                    model.rootAssembly.referencePoints),
                feature_signature(
                    model.rootAssembly),
                tuple(
                    coupling_regions),
                canonical_signature[
                    'size'],
                canonical_signature[
                    'sha256'],
            ))

    return tuple(
        records)


def capture_snapshot():
    build_signature = file_signature(
        BUILD_SCRIPT_PATH)
    rev2_signature = file_signature(
        REV2_PROBE_PATH)

    return {
        'mdb_path':
            normalize_path(
                mdb.pathName),
        'working_directory':
            normalize_path(
                os.getcwd()),
        'model_names':
            sorted_keys(
                mdb.models),
        'job_names':
            sorted_keys(
                mdb.jobs),
        'source_snapshot':
            source_snapshot(),
        'build_script':
            (
                build_signature[
                    'size'],
                build_signature[
                    'sha256'],
            ),
        'rev2_probe':
            (
                rev2_signature[
                    'size'],
                rev2_signature[
                    'sha256'],
            ),
    }


def compare_snapshots(
        before_snapshot,
        after_snapshot):

    checks = (
        (
            'MDB_PATH_NAME_UNCHANGED',
            before_snapshot[
                'mdb_path'] ==
            after_snapshot[
                'mdb_path'],
        ),
        (
            'WORKING_DIRECTORY_UNCHANGED',
            before_snapshot[
                'working_directory'] ==
            after_snapshot[
                'working_directory'],
        ),
        (
            'MODEL_NAMES_UNCHANGED',
            before_snapshot[
                'model_names'] ==
            after_snapshot[
                'model_names'],
        ),
        (
            'JOB_NAMES_UNCHANGED',
            before_snapshot[
                'job_names'] ==
            after_snapshot[
                'job_names'],
        ),
        (
            'SOURCE_MODELS_AND_CANONICAL_INPUTS_UNCHANGED',
            before_snapshot[
                'source_snapshot'] ==
            after_snapshot[
                'source_snapshot'],
        ),
        (
            'BUILD_SCRIPT_UNCHANGED',
            before_snapshot[
                'build_script'] ==
            after_snapshot[
                'build_script'],
        ),
        (
            'REV2_PROBE_UNCHANGED',
            before_snapshot[
                'rev2_probe'] ==
            after_snapshot[
                'rev2_probe'],
        ),
    )

    print(
        'CANONICAL_RP_READ_ONLY_COMPARISON_BEGIN')

    all_pass = True

    for label, result in checks:
        print(
            '%s=%s' % (
                label,
                yes_no(
                    result)))

        if not result:
            all_pass = False

    print(
        'READ_ONLY_INVARIANTS=%s' % (
            'PASS'
            if all_pass
            else
            'FAIL'))
    print(
        'CANONICAL_RP_READ_ONLY_COMPARISON_END')

    return all_pass


def validate_environment():
    set_context(
        'VALIDATE_ENVIRONMENT',
        'GLOBAL',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'CAE_CWD_SOURCE_TARGET_AND_LOCKED_FILES')

    print(
        'CANONICAL_RP_ENVIRONMENT_VALIDATION_BEGIN')

    cae_match = (
        normalize_path(
            mdb.pathName) ==
        normalize_path(
            EXPECTED_CAE_PATH))
    cwd_match = (
        normalize_path(
            os.getcwd()) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY))

    print(
        'EXACT_CAE_PATH_MATCH=%s' % (
            yes_no(
                cae_match)))
    print(
        'EXACT_WORKING_DIRECTORY_MATCH=%s' % (
            yes_no(
                cwd_match)))

    sources_present = True
    canonical_files_pass = True

    for (
            label,
            model_name,
            canonical_path,
            expected_size,
            expected_hash) in (
                MODEL_SPECS):

        model_present = (
            model_name in
            mdb.models.keys())
        signature, file_pass = exact_file_contract(
            canonical_path,
            expected_size,
            expected_hash)

        print(
            'SOURCE_MODEL=%s|NAME=%s|PRESENT=%s' % (
                label,
                model_name,
                yes_no(
                    model_present)))
        print(
            'CANONICAL_INPUT=%s|PATH=%s|'
            'PRESENT=%s|SIZE=%d|EXPECTED_SIZE=%d|'
            'SIZE_MATCH=%s|SHA256=%s|'
            'EXPECTED_SHA256=%s|HASH_MATCH=%s|'
            'ASCII=%s|CONTRACT=%s' % (
                label,
                canonical_path,
                yes_no(
                    signature[
                        'exists']),
                signature[
                    'size'],
                expected_size,
                yes_no(
                    signature[
                        'size'] ==
                    expected_size),
                signature[
                    'sha256'],
                expected_hash,
                yes_no(
                    signature[
                        'sha256'] ==
                    expected_hash),
                yes_no(
                    signature[
                        'ascii']),
                yes_no(
                    file_pass)))

        if not model_present:
            sources_present = False

        if not file_pass:
            canonical_files_pass = False

    targets_absent = True

    for target_name in (
            TARGET_MODEL_NAMES):

        absent = (
            target_name not in
            mdb.models.keys())
        print(
            'TARGET_MODEL=%s|ABSENT=%s' % (
                target_name,
                yes_no(
                    absent)))

        if not absent:
            targets_absent = False

    build_signature, build_pass = exact_file_contract(
        BUILD_SCRIPT_PATH,
        EXPECTED_BUILD_SCRIPT_SIZE,
        EXPECTED_BUILD_SCRIPT_SHA256)
    rev2_signature, rev2_pass = exact_file_contract(
        REV2_PROBE_PATH,
        EXPECTED_REV2_PROBE_SIZE,
        EXPECTED_REV2_PROBE_SHA256)

    print(
        'BUILD_SCRIPT_CONTRACT=%s|SIZE=%d|SHA256=%s' % (
            yes_no(
                build_pass),
            build_signature[
                'size'],
            build_signature[
                'sha256']))
    print(
        'REV2_PROBE_CONTRACT=%s|SIZE=%d|SHA256=%s' % (
            yes_no(
                rev2_pass),
            rev2_signature[
                'size'],
            rev2_signature[
                'sha256']))

    contract = (
        cae_match and
        cwd_match and
        sources_present and
        canonical_files_pass and
        targets_absent and
        build_pass and
        rev2_pass)

    print(
        'CANONICAL_RP_ENVIRONMENT_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'CANONICAL_RP_ENVIRONMENT_VALIDATION_END')

    if not contract:
        raise CanonicalReferencePointProbeError(
            'ENVIRONMENT_CONTRACT_FAILED')


def validate_keywordblocks():
    print(
        'CANONICAL_RP_KEYWORDBLOCK_VALIDATION_BEGIN')

    all_pass = True

    for (
            label,
            model_name,
            canonical_path,
            expected_size,
            expected_hash) in (
                MODEL_SPECS):

        actual = keyword_snapshot(
            mdb.models[
                model_name])
        result = keyword_snapshot_matches(
            label,
            actual)

        print(
            'NATIVE_KEYWORDBLOCK=%s|MODEL=%s|PASS=%s' % (
                label,
                model_name,
                yes_no(
                    result)))

        if not result:
            all_pass = False

    print(
        'CANONICAL_RP_KEYWORDBLOCK_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'CANONICAL_RP_KEYWORDBLOCK_VALIDATION_END')

    if not all_pass:
        raise CanonicalReferencePointProbeError(
            'KEYWORDBLOCK_CONTRACT_FAILED')


def print_header():
    print(
        'STAGE1_NATIVE_REFERENCE_POINT_'
        'CANONICAL_COORDINATE_PROBE_BEGIN')
    print(
        'SCRIPT_NAME=%s' % (
            SCRIPT_NAME))
    print(
        'SCRIPT_REVISION=%d' % (
            SCRIPT_REVISION))
    print(
        'SCRIPT_BUILD_MARKER=%s' % (
            SCRIPT_BUILD_MARKER))
    print(
        'PREVIOUS_PROBE_RESULT=FAILED_SAFE')
    print(
        'PREVIOUS_FAILURE='
        'UNSYNCHRONIZED_KEYWORDBLOCK_HAS_NO_ASSEMBLY_NODE_COORDINATES')
    print(
        'NATIVE_COUPLING_CONTROLPOINT_REGION_READ_AUTHORIZED=YES')
    print(
        'LOCKED_CANONICAL_INPUT_READ_AUTHORIZED=YES')
    print(
        'CANONICAL_INPUT_USAGE_SCOPE='
        'REFERENCE_POINT_COORDINATE_CLOSURE_ONLY')
    print(
        'CANONICAL_INPUT_MODEL_IMPORT_AUTHORIZED=NO')
    print(
        'REFERENCE_POINT_DIRECT_MEMBER_ACCESS_ALLOWED=NO')
    print(
        'SET_REFERENCEPOINTS_MEMBER_ACCESS_ALLOWED=NO')
    print(
        'READ_ONLY_AUDIT=YES')
    print(
        'KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print(
        'MODEL_CREATION_ATTEMPTED=NO')
    print(
        'MODEL_DELETION_ATTEMPTED=NO')
    print(
        'JOB_ACTION_ATTEMPTED=NO')
    print(
        'FILE_WRITE_ATTEMPTED=NO')
    print(
        'MDB_SAVE_ATTEMPTED=NO')
    print(
        'REFLECTION_API_USED=NO')
    print(
        'BUILD_SCRIPT_REVISION_2_GENERATION_AUTHORIZED=NO')
    print(
        'STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_failure():
    print(
        'STAGE1_NATIVE_REFERENCE_POINT_'
        'CANONICAL_COORDINATE_PROBE_FAILED')
    print(
        'FAILED_STAGE=%s' % (
            CURRENT_STAGE))
    print(
        'FAILED_MODEL_LABEL=%s' % (
            CURRENT_MODEL_LABEL))
    print(
        'FAILED_MODEL_NAME=%s' % (
            CURRENT_MODEL_NAME))
    print(
        'FAILED_OBJECT_TYPE=%s' % (
            CURRENT_OBJECT_TYPE))
    print(
        'FAILED_OBJECT_NAME=%s' % (
            CURRENT_OBJECT_NAME))
    print(
        'FAILED_PATH=%s' % (
            CURRENT_PATH))
    print(
        'FAILED_DETAIL=%s' % (
            CURRENT_DETAIL))
    print(
        'ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print(
        'ORIGINAL_TRACEBACK_END')


def main():
    before_snapshot = None

    print_header()

    try:
        validate_environment()
        validate_keywordblocks()
        before_snapshot = (
            capture_snapshot())

        branch_records = {}

        for (
                label,
                model_name,
                canonical_path,
                expected_size,
                expected_hash) in (
                    MODEL_SPECS):

            branch_records[
                label] = (
                    read_model_control_point_contract(
                        label,
                        model_name,
                        canonical_path))

        t120_signature = (
            semantic_coordinate_signature(
                branch_records[
                    'T120']))
        t360_signature = (
            semantic_coordinate_signature(
                branch_records[
                    'T360']))
        cross_branch_match = (
            t120_signature ==
            t360_signature)

        print(
            'CANONICAL_RP_CROSS_BRANCH_BEGIN')
        print(
            'T120_T360_SEMANTIC_COORDINATE_'
            'SIGNATURE_MATCH=%s' % (
                yes_no(
                    cross_branch_match)))
        print(
            'T120_RECORD_COUNT=%d' % (
                len(
                    branch_records[
                        'T120'])))
        print(
            'T360_RECORD_COUNT=%d' % (
                len(
                    branch_records[
                        'T360'])))
        print(
            'CROSS_BRANCH_MATCH_REQUIRED_FOR_'
            'PER_BRANCH_SOURCE_CLOSURE=NO')
        print(
            'CANONICAL_RP_CROSS_BRANCH_END')

        after_snapshot = (
            capture_snapshot())
        read_only_pass = (
            compare_snapshots(
                before_snapshot,
                after_snapshot))

        if not read_only_pass:
            raise CanonicalReferencePointProbeError(
                'READ_ONLY_INVARIANTS_FAILED')

        print(
            'STAGE1_NATIVE_REFERENCE_POINT_'
            'CANONICAL_COORDINATE_PROBE_'
            'COMPLETED_SUCCESSFULLY')
        print(
            'REFERENCE_POINT_SOURCE_CONTRACT=PASS')
        print(
            'REFERENCE_POINT_COORDINATE_SOURCE='
            'LOCKED_NATIVE_CANONICAL_INPUT_'
            'ASSEMBLY_NODE_NSET')
        print(
            'NATIVE_CONTROL_POINT_BINDING_SOURCE='
            'COUPLING_CONTROLPOINT_REGION_TUPLE')
        print(
            'CANONICAL_INPUT_USAGE_SCOPE='
            'REFERENCE_POINT_COORDINATE_CLOSURE_ONLY')
        print(
            'CANONICAL_INPUT_MODEL_IMPORT_ATTEMPTED=NO')
        print(
            'CANONICAL_INPUT_MODEL_IMPORT_AUTHORIZED=NO')
        print(
            'REFERENCE_POINT_DIRECT_MEMBER_ACCESS_ALLOWED=NO')
        print(
            'SET_REFERENCEPOINTS_MEMBER_ACCESS_ALLOWED=NO')
        print(
            'BUILD_SCRIPT_REVISION_2_GENERATION_AUTHORIZED=YES')
        print(
            'BUILD_SCRIPT_REVISION_2_RUN_AUTHORIZED=NO')
        print(
            'STAGE1_BUILD_AUTHORIZED_NOW=False')
        print(
            'NEXT_STEP=GENERATE_STAGE1_NATIVE_'
            'OBJECT_REBUILD_SCRIPT_REVISION_2')
        print(
            'READ_ONLY_INVARIANTS_FINAL=PASS')
        print(
            'STAGE1_NATIVE_REFERENCE_POINT_'
            'CANONICAL_COORDINATE_PROBE_END')
        print(
            'SCRIPT_END=NORMAL')

    except Exception:
        print_failure()
        read_only_pass = False

        if before_snapshot is not None:
            try:
                read_only_pass = compare_snapshots(
                    before_snapshot,
                    capture_snapshot())
            except Exception:
                read_only_pass = False

        print(
            'READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
                'PASS'
                if read_only_pass
                else
                'NOT_PROVEN'))
        print(
            'REFERENCE_POINT_SOURCE_CONTRACT=FAILED_SAFE')
        print(
            'BUILD_SCRIPT_REVISION_2_GENERATION_AUTHORIZED=NO')
        print(
            'BUILD_SCRIPT_REVISION_2_RUN_AUTHORIZED=NO')
        print(
            'STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print(
                'SCRIPT_END=NORMAL_AFTER_READ_FAILURE')
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_'
                'WITH_PARTIAL_SAFETY_EVALUATION')


main()

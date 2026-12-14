# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
import hashlib
import os
import re
import traceback


SCRIPT_NAME = (
    'UCFT_STAGE1_NATIVE_REFERENCE_POINT_'
    'SOURCE_CONTRACT_PROBE_REV2.py')
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1_NATIVE_RP_SOURCE_R2_'
    'COUPLING_CONTROLPOINT_REGION_TO_ASSEMBLY_NODE')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')

MODEL_SPECS = (
    ('T120', 'Buckle-Test-T120-0707'),
    ('T360', 'Buckle-Test-T120-360-0707'),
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

EXPECTED_KEYWORDBLOCKS = {
    'T120': (
        1,
        1785628349.41,
        703,
        'ccf75506e581a5cd08d6dabfd5e0c303'
        '2aae0dbb0db8902b80f23fd18a7e6375',
        1, 0, 0,
    ),
    'T360': (
        1,
        1785633564.41,
        703,
        '2a16132ead2c7715676ce4ed1bf03866'
        'f8369e9dcee06cd40450ff9f5b1c119b',
        1, 0, 0,
    ),
}

COORDINATE_TOLERANCE = 1.0e-8

EXPECTED_REFERENCE_POINT_COUNT = 2
EXPECTED_COUPLING_COUNT = 2
REGION_OUTER_MODULE = '__builtin__'
REGION_OUTER_NAME = 'tuple'
REGION_LENGTH = 5
REGION_ITEM_TYPES = (
    ('__builtin__', 'str'),
    ('__builtin__', 'str'),
    ('__builtin__', 'int'),
    ('__builtin__', 'int'),
    ('__builtin__', 'int'),
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MODEL_LABEL = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_OBJECT = 'NONE'
CURRENT_DETAIL = 'NONE'


class ProbeError(Exception):
    pass


def yes_no(value):
    return 'YES' if value else 'NO'


def set_context(stage, label, model_name, current_object, detail):
    global CURRENT_STAGE
    global CURRENT_MODEL_LABEL
    global CURRENT_MODEL_NAME
    global CURRENT_OBJECT
    global CURRENT_DETAIL

    CURRENT_STAGE = stage
    CURRENT_MODEL_LABEL = label
    CURRENT_MODEL_NAME = model_name
    CURRENT_OBJECT = current_object
    CURRENT_DETAIL = detail


def normalize_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(path)))


def sorted_keys(repository):
    values = list(repository.keys())
    values.sort()
    return tuple(values)


def value_bytes(value):
    if isinstance(value, bytes):
        return value
    return value.encode('utf-8')


def sha256_file(path):
    handle = open(path, 'rb')
    try:
        return hashlib.sha256(handle.read()).hexdigest()
    finally:
        handle.close()


def keyword_name(block):
    for line in block.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith('**'):
            continue
        if not stripped.startswith('*'):
            return 'NONE'
        return stripped[1:].split(',', 1)[0].strip().upper()
    return 'NONE'


def keyword_snapshot(model):
    blocks = tuple(model.keywordBlock.sieBlocks)
    digest = hashlib.sha256()
    counts = {'CLOAD': 0, 'DLOAD': 0, 'DSLOAD': 0}

    for block in blocks:
        data = value_bytes(block)
        digest.update(str(len(data)).encode('ascii'))
        digest.update(b':')
        digest.update(data)
        digest.update(b'\n')

        name = keyword_name(block)
        if name in counts:
            counts[name] += 1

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


def flattened_lines(model):
    records = []
    for block in model.keywordBlock.sieBlocks:
        records.extend(block.splitlines())
    return tuple(records)


def normalized_keyword(line):
    stripped = line.strip()
    if not stripped.startswith('*'):
        return 'NONE'
    if stripped.startswith('**'):
        return 'COMMENT'
    return stripped[1:].split(',', 1)[0].strip().upper()


def keyword_parameter(line, name):
    target = name.upper()
    pieces = line.split(',')
    index = 1

    while index < len(pieces):
        item = pieces[index].strip().split('=', 1)
        if len(item) == 2 and item[0].strip().upper() == target:
            return item[1].strip()
        index += 1

    return 'NONE'


def integer_tokens(line):
    values = []
    for fragment in line.split(','):
        token = fragment.strip()
        if token:
            values.append(int(token))
    return tuple(values)


def expand_generate(values):
    if len(values) not in (2, 3):
        raise ProbeError('INVALID_NSET_GENERATE_RECORD')

    start_value = values[0]
    end_value = values[1]
    increment = values[2] if len(values) == 3 else 1

    if increment == 0:
        raise ProbeError('ZERO_NSET_GENERATE_INCREMENT')

    result = []
    current = start_value

    if increment > 0:
        while current <= end_value:
            result.append(current)
            current += increment
    else:
        while current >= end_value:
            result.append(current)
            current += increment

    return tuple(result)


def parse_assembly_keyword_contract(model):
    lines = flattened_lines(model)
    assembly_depth = 0
    instance_depth = 0
    active = 'NONE'
    active_nset = 'NONE'
    active_generate = False
    nodes = {}
    nsets = {}

    for line in lines:
        stripped = line.strip()

        if not stripped or stripped.startswith('**'):
            continue

        if stripped.startswith('*'):
            name = normalized_keyword(stripped)
            active = 'NONE'

            if name == 'ASSEMBLY':
                assembly_depth += 1
                continue
            if name == 'END ASSEMBLY':
                assembly_depth -= 1
                continue
            if name == 'INSTANCE':
                instance_depth += 1
                continue
            if name == 'END INSTANCE':
                instance_depth -= 1
                continue

            if assembly_depth > 0 and instance_depth == 0:
                if name == 'NODE':
                    active = 'NODE'
                elif name == 'NSET':
                    active = 'NSET'
                    active_nset = keyword_parameter(stripped, 'NSET')
                    active_generate = (
                        ', GENERATE' in stripped.upper() or
                        stripped.upper().endswith(',GENERATE')
                    )
                    if active_nset == 'NONE':
                        raise ProbeError('ASSEMBLY_NSET_NAME_MISSING')
                    if active_nset not in nsets:
                        nsets[active_nset] = []
            continue

        if active == 'NODE':
            fragments = line.split(',')
            if len(fragments) < 4:
                raise ProbeError('ASSEMBLY_NODE_RECORD_TOO_SHORT')

            label = int(fragments[0].strip())
            nodes[label] = (
                float(fragments[1].strip()),
                float(fragments[2].strip()),
                float(fragments[3].strip()),
            )

        elif active == 'NSET':
            values = integer_tokens(line)
            if active_generate:
                values = expand_generate(values)
            nsets[active_nset].extend(values)

    normalized_nsets = {}
    for name in nsets.keys():
        normalized_nsets[name] = tuple(nsets[name])

    return (
        nodes,
        normalized_nsets,
        assembly_depth,
        instance_depth,
        len(lines),
    )


def qualified_type(value):
    value_type = type(value)
    return (value_type.__module__, value_type.__name__)


def validate_region_tuple(value):
    outer_type = qualified_type(value)
    length_available = True
    length_value = -1

    try:
        length_value = len(value)
    except Exception:
        length_available = False

    print(
        'CONTROL_POINT_REGION_OUTER_TYPE=%s.%s' %
        (outer_type[0], outer_type[1])
    )
    print(
        'CONTROL_POINT_REGION_LENGTH_AVAILABLE=%s' %
        yes_no(length_available)
    )
    print('CONTROL_POINT_REGION_LENGTH=%d' % length_value)

    outer_pass = outer_type == (REGION_OUTER_MODULE, REGION_OUTER_NAME)
    length_pass = length_available and length_value == REGION_LENGTH
    items_pass = True
    items = []

    if length_pass:
        index = 0
        while index < REGION_LENGTH:
            item = value[index]
            actual_type = qualified_type(item)
            expected_type = REGION_ITEM_TYPES[index]
            item_match = actual_type == expected_type
            print(
                'CONTROL_POINT_REGION_ITEM=%d|TYPE=%s.%s|'
                'EXPECTED=%s.%s|TYPE_MATCH=%s|VALUE=%s' %
                (
                    index,
                    actual_type[0], actual_type[1],
                    expected_type[0], expected_type[1],
                    yes_no(item_match), str(item),
                )
            )
            if not item_match:
                items_pass = False
            items.append(item)
            index += 1
    else:
        items_pass = False

    contract = outer_pass and length_pass and items_pass
    print('CONTROL_POINT_REGION_CONTRACT=%s' % yes_no(contract))

    if not contract:
        raise ProbeError('COUPLING_CONTROL_POINT_REGION_CONTRACT_FAILED')

    return tuple(items)

def normalized_name(value):
    return str(value).strip().upper()


def candidate_names(region_name):
    values = [region_name]

    if normalized_name(region_name).startswith('ASSEMBLY_'):
        values.append(region_name[len('ASSEMBLY_'):])
    else:
        values.append('ASSEMBLY_' + region_name)

    unique = {}
    for value in values:
        unique[normalized_name(value)] = value

    keys = list(unique.keys())
    keys.sort()
    return tuple(unique[key] for key in keys)

def coordinate_equal(left_value, right_value):
    return (
        abs(left_value[0] - right_value[0]) <= COORDINATE_TOLERANCE and
        abs(left_value[1] - right_value[1]) <= COORDINATE_TOLERANCE and
        abs(left_value[2] - right_value[2]) <= COORDINATE_TOLERANCE
    )


def coordinate_text(value):
    return '%.17g,%.17g,%.17g' % value


def resolve_region_name_to_node(nodes, nsets, region_name):
    names = candidate_names(region_name)
    matched_records = []

    for nset_name in sorted_keys(nsets):
        matched = False
        for candidate in names:
            if normalized_name(nset_name) == normalized_name(candidate):
                matched = True
                break

        if matched:
            matched_records.append((nset_name, nsets[nset_name]))

    print('CONTROL_POINT_REGION_NAME=%s' % region_name)
    print('CONTROL_POINT_NSET_CANDIDATES=%s' % ';'.join(names))
    print('CONTROL_POINT_MATCHED_NSET_COUNT=%d' % len(matched_records))

    coordinate_candidates = []

    for nset_name, labels in matched_records:
        print(
            'CONTROL_POINT_MATCHED_NSET=%s|LABEL_COUNT=%d|LABELS=%s' %
            (
                nset_name,
                len(labels),
                ';'.join(str(value) for value in labels)
                if labels else 'NONE',
            )
        )

        if len(labels) == 1 and labels[0] in nodes:
            coordinate_candidates.append(
                (nset_name, labels[0], nodes[labels[0]])
            )

    unique_coordinates = []

    for nset_name, node_label, coordinates in coordinate_candidates:
        found = False
        for current in unique_coordinates:
            if coordinate_equal(current, coordinates):
                found = True
                break
        if not found:
            unique_coordinates.append(coordinates)

    print(
        'CONTROL_POINT_COORDINATE_CANDIDATE_COUNT=%d' %
        len(coordinate_candidates)
    )
    for nset_name, node_label, coordinates in coordinate_candidates:
        print(
            'CONTROL_POINT_COORDINATE_CANDIDATE=%s|'
            'NODE_LABEL=%d|XYZ=%s' %
            (nset_name, node_label, coordinate_text(coordinates))
        )

    resolved = (
        len(coordinate_candidates) > 0 and
        len(unique_coordinates) == 1
    )
    print(
        'CONTROL_POINT_UNIQUE_COORDINATE_COUNT=%d' %
        len(unique_coordinates)
    )
    print('CONTROL_POINT_COORDINATE_RESOLVED=%s' % yes_no(resolved))
    print(
        'CONTROL_POINT_RESOLVED_XYZ=%s' %
        (coordinate_text(unique_coordinates[0]) if resolved else 'NONE')
    )

    if not resolved:
        raise ProbeError('CONTROL_POINT_COORDINATE_NOT_UNIQUELY_RESOLVED')

    node_labels = []
    for nset_name, node_label, coordinates in coordinate_candidates:
        if node_label not in node_labels:
            node_labels.append(node_label)

    if len(node_labels) != 1:
        raise ProbeError('CONTROL_POINT_NODE_LABEL_NOT_UNIQUE')

    return (node_labels[0], unique_coordinates[0], tuple(matched_records))


def alias_nsets_for_node(nsets, node_label):
    records = []
    for nset_name in sorted_keys(nsets):
        labels = nsets[nset_name]
        if len(labels) == 1 and labels[0] == node_label:
            records.append(nset_name)
    return tuple(records)


def rp_feature_signature(assembly):
    records = []
    for key in sorted_keys(assembly.featuresById):
        feature = assembly.featuresById[key]
        if str(feature.name).upper().startswith('RP-'):
            records.append(
                (
                    int(key),
                    str(feature.name),
                    int(feature.id),
                    bool(feature.isSuppressed()),
                )
            )
    return tuple(records)

def infer_model_contract(label, model_name):
    set_context(
        'INFER_MODEL_RP_CONTRACT',
        label,
        model_name,
        'model.constraints',
        'COUPLING_CONTROLPOINT_TO_KEYWORDBLOCK_NSET_NODE_MAPPING')

    model = mdb.models[model_name]
    assembly = model.rootAssembly
    nodes, nsets, assembly_depth, instance_depth, line_count = (
        parse_assembly_keyword_contract(model)
    )
    records = []
    coupling_count = 0

    print('NATIVE_RP_MODEL_BEGIN')
    print('MODEL_LABEL=%s' % label)
    print('MODEL_NAME=%s' % model_name)
    print('REFERENCE_POINT_COUNT=%d' % len(assembly.referencePoints))
    print(
        'REFERENCE_POINT_KEYS=%s' %
        ';'.join(str(value) for value in sorted_keys(assembly.referencePoints))
    )
    features = rp_feature_signature(assembly)
    print(
        'RP_FEATURE_RECORDS=%s' %
        (
            ';'.join(
                '%d:%s:%d:%s' %
                (item[0], item[1], item[2], str(item[3]))
                for item in features
            )
            if features else 'NONE'
        )
    )
    print('ASSEMBLY_NODE_COUNT=%d' % len(nodes))
    print(
        'ASSEMBLY_NODE_LABELS=%s' %
        (';'.join(str(value) for value in sorted(nodes.keys())) if nodes else 'NONE')
    )
    print('ASSEMBLY_NSET_COUNT=%d' % len(nsets))
    print('KEYWORDBLOCK_LINE_COUNT=%d' % line_count)
    print('FINAL_ASSEMBLY_DEPTH=%d' % assembly_depth)
    print('FINAL_INSTANCE_DEPTH=%d' % instance_depth)

    if assembly_depth != 0 or instance_depth != 0:
        raise ProbeError('KEYWORDBLOCK_SCOPE_DEPTH_NOT_CLOSED')

    for constraint_name in sorted_keys(model.constraints):
        constraint = model.constraints[constraint_name]
        if type(constraint).__name__ != 'Coupling':
            continue

        coupling_count += 1
        set_context(
            'READ_COUPLING_CONTROL_POINT',
            label,
            model_name,
            'Coupling',
            str(constraint_name))

        print('COUPLING_CONTROL_POINT_RECORD_BEGIN')
        print('COUPLING_NAME=%s' % constraint_name)
        print(
            'COUPLING_RUNTIME_TYPE=%s.%s' %
            (type(constraint).__module__, type(constraint).__name__)
        )
        region_items = validate_region_tuple(constraint.controlPoint)
        region_name = str(region_items[0])
        node_label, coordinates, matched_nsets = resolve_region_name_to_node(
            nodes,
            nsets,
            region_name,
        )
        aliases = alias_nsets_for_node(nsets, node_label)

        print('CONTROL_POINT_NODE_LABEL=%d' % node_label)
        print('CONTROL_POINT_ALIAS_NSET_COUNT=%d' % len(aliases))
        print(
            'CONTROL_POINT_ALIAS_NSET_NAMES=%s' %
            (';'.join(aliases) if aliases else 'NONE')
        )
        print('COUPLING_CONTROL_POINT_RECORD_END')

        records.append(
            (
                str(constraint_name),
                region_name,
                tuple(region_items[1:]),
                int(node_label),
                coordinates,
                aliases,
            )
        )

    unique_node_labels = sorted(set(item[3] for item in records))
    unique_coordinates = []

    for item in records:
        coordinates = item[4]
        found = False
        for current in unique_coordinates:
            if coordinate_equal(current, coordinates):
                found = True
                break
        if not found:
            unique_coordinates.append(coordinates)

    print(
        'COUPLING_COUNT=%d|EXPECTED=%d|MATCH=%s' %
        (coupling_count, EXPECTED_COUPLING_COUNT,
         yes_no(coupling_count == EXPECTED_COUPLING_COUNT))
    )
    print(
        'UNIQUE_CONTROL_POINT_NODE_LABEL_COUNT=%d' %
        len(unique_node_labels)
    )
    print(
        'UNIQUE_CONTROL_POINT_NODE_LABELS=%s' %
        ';'.join(str(value) for value in unique_node_labels)
    )
    print(
        'UNIQUE_CONTROL_POINT_COORDINATE_COUNT=%d' %
        len(unique_coordinates)
    )
    print(
        'UNIQUE_CONTROL_POINT_COORDINATES=%s' %
        ';'.join(coordinate_text(value) for value in unique_coordinates)
    )

    model_pass = (
        len(assembly.referencePoints) == EXPECTED_REFERENCE_POINT_COUNT and
        len(features) == EXPECTED_REFERENCE_POINT_COUNT and
        coupling_count == EXPECTED_COUPLING_COUNT and
        len(unique_node_labels) == EXPECTED_REFERENCE_POINT_COUNT and
        len(unique_coordinates) == EXPECTED_REFERENCE_POINT_COUNT and
        len(records) == EXPECTED_COUPLING_COUNT
    )

    print('NATIVE_RP_MODEL_CONTRACT=%s' % yes_no(model_pass))
    print('NATIVE_RP_MODEL_END')

    if not model_pass:
        raise ProbeError('MODEL_COUPLING_CONTROL_POINT_CONTRACT_FAILED')

    return tuple(records)

def records_equal(left_records, right_records):
    if len(left_records) != len(right_records):
        return False

    index = 0
    while index < len(left_records):
        left_value = left_records[index]
        right_value = right_records[index]

        if (
            left_value[0] != right_value[0] or
            left_value[1] != right_value[1] or
            left_value[2] != right_value[2] or
            left_value[3] != right_value[3] or
            not coordinate_equal(left_value[4], right_value[4]) or
            left_value[5] != right_value[5]
        ):
            return False

        index += 1

    return True

def capture_snapshot():
    source_records = []

    for label, model_name in MODEL_SPECS:
        model = mdb.models[model_name]
        coupling_regions = []

        for constraint_name in sorted_keys(model.constraints):
            constraint = model.constraints[constraint_name]
            if type(constraint).__name__ == 'Coupling':
                coupling_regions.append(
                    (str(constraint_name), tuple(constraint.controlPoint))
                )

        source_records.append(
            (
                label,
                keyword_snapshot(model),
                sorted_keys(model.rootAssembly.referencePoints),
                rp_feature_signature(model.rootAssembly),
                tuple(coupling_regions),
            )
        )

    return (
        normalize_path(mdb.pathName),
        normalize_path(os.getcwd()),
        sorted_keys(mdb.models),
        sorted_keys(mdb.jobs),
        tuple(source_records),
        os.path.getsize(BUILD_SCRIPT_PATH),
        sha256_file(BUILD_SCRIPT_PATH),
    )

def compare_snapshots(before_snapshot, after_snapshot):
    labels = (
        'MDB_PATH_NAME_UNCHANGED',
        'WORKING_DIRECTORY_UNCHANGED',
        'MODEL_NAMES_UNCHANGED',
        'JOB_NAMES_UNCHANGED',
        'SOURCE_COUPLING_RP_CONTRACTS_UNCHANGED',
        'BUILD_SCRIPT_SIZE_UNCHANGED',
        'BUILD_SCRIPT_SHA256_UNCHANGED',
    )

    print('NATIVE_RP_READ_ONLY_COMPARISON_BEGIN')
    all_pass = True

    index = 0
    while index < len(labels):
        result = before_snapshot[index] == after_snapshot[index]
        print('%s=%s' % (labels[index], yes_no(result)))

        if not result:
            all_pass = False

        index += 1

    print(
        'READ_ONLY_INVARIANTS=%s' %
        ('PASS' if all_pass else 'FAIL')
    )
    print('NATIVE_RP_READ_ONLY_COMPARISON_END')

    return all_pass


def validate_environment():
    print('NATIVE_RP_ENVIRONMENT_VALIDATION_BEGIN')

    cae_match = (
        normalize_path(mdb.pathName) ==
        normalize_path(EXPECTED_CAE_PATH)
    )
    cwd_match = (
        normalize_path(os.getcwd()) ==
        normalize_path(EXPECTED_WORKING_DIRECTORY)
    )

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(cae_match))
    print('EXACT_WORKING_DIRECTORY_MATCH=%s' % yes_no(cwd_match))

    sources_present = True

    for label, model_name in MODEL_SPECS:
        present = model_name in mdb.models.keys()
        print(
            'SOURCE_MODEL=%s|NAME=%s|PRESENT=%s' %
            (label, model_name, yes_no(present))
        )

        if not present:
            sources_present = False

    targets_absent = True

    for target_name in TARGET_MODEL_NAMES:
        absent = target_name not in mdb.models.keys()
        print(
            'TARGET_MODEL=%s|ABSENT=%s' %
            (target_name, yes_no(absent))
        )

        if not absent:
            targets_absent = False

    build_present = os.path.isfile(BUILD_SCRIPT_PATH)
    build_size = (
        os.path.getsize(BUILD_SCRIPT_PATH)
        if build_present else -1
    )
    build_hash = (
        sha256_file(BUILD_SCRIPT_PATH)
        if build_present else 'NONE'
    )
    build_match = (
        build_present and
        build_size == EXPECTED_BUILD_SCRIPT_SIZE and
        build_hash == EXPECTED_BUILD_SCRIPT_SHA256
    )

    print('BUILD_SCRIPT_PRESENT=%s' % yes_no(build_present))
    print(
        'BUILD_SCRIPT_SIZE=%d|EXPECTED=%d|MATCH=%s' %
        (
            build_size,
            EXPECTED_BUILD_SCRIPT_SIZE,
            yes_no(build_size == EXPECTED_BUILD_SCRIPT_SIZE),
        )
    )
    print(
        'BUILD_SCRIPT_SHA256=%s|EXPECTED=%s|MATCH=%s' %
        (
            build_hash,
            EXPECTED_BUILD_SCRIPT_SHA256,
            yes_no(build_hash == EXPECTED_BUILD_SCRIPT_SHA256),
        )
    )

    contract = (
        cae_match and
        cwd_match and
        sources_present and
        targets_absent and
        build_match
    )

    print('NATIVE_RP_ENVIRONMENT_CONTRACT=%s' % yes_no(contract))
    print('NATIVE_RP_ENVIRONMENT_VALIDATION_END')

    if not contract:
        raise ProbeError('ENVIRONMENT_CONTRACT_FAILED')


def validate_keywordblocks():
    print('NATIVE_RP_KEYWORDBLOCK_VALIDATION_BEGIN')
    all_pass = True

    for label, model_name in MODEL_SPECS:
        actual = keyword_snapshot(mdb.models[model_name])
        result = keyword_snapshot_matches(label, actual)
        print(
            'NATIVE_KEYWORDBLOCK=%s|MODEL=%s|PASS=%s' %
            (label, model_name, yes_no(result))
        )

        if not result:
            all_pass = False

    print('NATIVE_RP_KEYWORDBLOCK_CONTRACT=%s' % yes_no(all_pass))
    print('NATIVE_RP_KEYWORDBLOCK_VALIDATION_END')

    if not all_pass:
        raise ProbeError('KEYWORDBLOCK_CONTRACT_FAILED')


def print_header():
    print('STAGE1_NATIVE_REFERENCE_POINT_SOURCE_CONTRACT_PROBE_REV2_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('SCRIPT_BUILD_MARKER=%s' % SCRIPT_BUILD_MARKER)
    print('PREVIOUS_PROBE_RESULT=FAILED_SAFE')
    print('PREVIOUS_FAILURE=R2019_SET_HAS_NO_REFERENCEPOINTS_MEMBER')
    print('REFERENCE_POINT_DIRECT_MEMBER_ACCESS_ALLOWED=NO')
    print('SET_REFERENCEPOINTS_MEMBER_ACCESS_ALLOWED=NO')
    print('COUPLING_CONTROLPOINT_MEMBER_ACCESS_AUTHORIZED=YES')
    print(
        'COUPLING_CONTROLPOINT_EXPECTED_RUNTIME_CONTRACT='
        '__builtin__.tuple[5](str,str,int,int,int)'
    )
    print('READ_ONLY_AUDIT=YES')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_CREATION_ATTEMPTED=NO')
    print('MODEL_DELETION_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('REFLECTION_API_USED=NO')
    print('BUILD_SCRIPT_REVISION_2_GENERATION_AUTHORIZED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')

def main():
    before_snapshot = None
    print_header()

    try:
        validate_environment()
        validate_keywordblocks()
        before_snapshot = capture_snapshot()

        t120_records = infer_model_contract(
            'T120',
            'Buckle-Test-T120-0707')
        t360_records = infer_model_contract(
            'T360',
            'Buckle-Test-T120-360-0707')

        cross_branch_match = records_equal(
            t120_records,
            t360_records)

        print('NATIVE_RP_REV2_CROSS_BRANCH_BEGIN')
        print(
            'T120_T360_COUPLING_CONTROL_POINT_CONTRACT_MATCH=%s' %
            yes_no(cross_branch_match)
        )
        print('NATIVE_RP_REV2_CROSS_BRANCH_END')

        if not cross_branch_match:
            raise ProbeError('T120_T360_CONTROL_POINT_CONTRACT_MISMATCH')

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            raise ProbeError('READ_ONLY_INVARIANTS_FAILED')

        print(
            'STAGE1_NATIVE_REFERENCE_POINT_'
            'SOURCE_CONTRACT_PROBE_COMPLETED_SUCCESSFULLY'
        )
        print('REFERENCE_POINT_SOURCE_CONTRACT=PASS')
        print(
            'REFERENCE_POINT_COORDINATE_SOURCE='
            'COUPLING_CONTROLPOINT_REGION_NAME_TO_NATIVE_KEYWORDBLOCK_ASSEMBLY_NSET_NODE'
        )
        print(
            'REFERENCE_POINT_ALIAS_SET_SOURCE='
            'ALL_SINGLE_NODE_ASSEMBLY_NSETS_FOR_RESOLVED_CONTROL_POINT_NODE_LABEL'
        )
        print('REFERENCE_POINT_DIRECT_MEMBER_ACCESS_ALLOWED=NO')
        print('REFERENCE_POINT_POINT_ATTRIBUTE_ALLOWED=NO')
        print('BUILD_SCRIPT_REVISION_2_GENERATION_AUTHORIZED=YES')
        print('BUILD_SCRIPT_REVISION_2_RUN_AUTHORIZED=NO')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print(
            'NEXT_STEP=GENERATE_STAGE1_NATIVE_'
            'OBJECT_REBUILD_SCRIPT_REVISION_2'
        )
        print('READ_ONLY_INVARIANTS_FINAL=PASS')
        print('STAGE1_NATIVE_REFERENCE_POINT_SOURCE_CONTRACT_PROBE_REV2_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print(
            'STAGE1_NATIVE_REFERENCE_POINT_'
            'SOURCE_CONTRACT_PROBE_FAILED'
        )
        print('FAILED_STAGE=%s' % CURRENT_STAGE)
        print('FAILED_MODEL_LABEL=%s' % CURRENT_MODEL_LABEL)
        print('FAILED_MODEL_NAME=%s' % CURRENT_MODEL_NAME)
        print('FAILED_OBJECT=%s' % CURRENT_OBJECT)
        print('FAILED_DETAIL=%s' % CURRENT_DETAIL)
        print('ORIGINAL_TRACEBACK_BEGIN')
        traceback.print_exc()
        print('ORIGINAL_TRACEBACK_END')

        read_only_pass = False

        if before_snapshot is not None:
            try:
                read_only_pass = compare_snapshots(
                    before_snapshot,
                    capture_snapshot())
            except Exception:
                read_only_pass = False

        print(
            'READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' %
            ('PASS' if read_only_pass else 'NOT_PROVEN')
        )
        print('REFERENCE_POINT_SOURCE_CONTRACT=FAILED_SAFE')
        print('BUILD_SCRIPT_REVISION_2_GENERATION_AUTHORIZED=NO')
        print('BUILD_SCRIPT_REVISION_2_RUN_AUTHORIZED=NO')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_'
                'WITH_PARTIAL_SAFETY_EVALUATION'
            )


main()

# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = 'UCFT_STAGE1_NATIVE_OBJECT_REBUILD_SCRIPT_REV2.py'
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1_NATIVE_REBUILD_R2_'
    'CANONICAL_REFERENCE_POINT_COORDINATE_CLOSURE')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')
SECONDARY_SCAN_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test\new temp')

T120_SOURCE_MODEL = 'Buckle-Test-T120-0707'
T360_SOURCE_MODEL = 'Buckle-Test-T120-360-0707'

T120_TARGET_MODEL = 'UCFT_T120_NATIVE_REBUILD_STAGE1'
T360_TARGET_MODEL = 'UCFT_T360_NATIVE_REBUILD_STAGE1'

T120_TARGET_JOB = 'Job_UCFT_T120_NATIVE_REBUILD_STAGE1'
T360_TARGET_JOB = 'Job_UCFT_T360_NATIVE_REBUILD_STAGE1'

TARGET_MODEL_NAMES = (
    T120_TARGET_MODEL,
    T360_TARGET_MODEL,
)
TARGET_JOB_NAMES = (
    T120_TARGET_JOB,
    T360_TARGET_JOB,
)

BUILD_SEQUENCE = (
    (
        'T120',
        T120_SOURCE_MODEL,
        T120_TARGET_MODEL,
    ),
    (
        'T360',
        T360_SOURCE_MODEL,
        T360_TARGET_MODEL,
    ),
)

MODEL_DESCRIPTION_SENTINEL = (
    'UCFT_STAGE1_NATIVE_REBUILD_CONTROLLED_BUILD_R2')

FINAL_FREEZE_TEXT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE_FINAL.txt')
FINAL_FREEZE_TEXT_SIZE = 5237
FINAL_FREEZE_TEXT_SHA256 = (
    '4b5316620fc44c64c9b7771200b786ab'
    '602136fae0a23f943b8f29a7ccd25e5b')

FINAL_FREEZE_PICKLE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE_FINAL.pkl')
FINAL_FREEZE_PICKLE_SIZE = 37530
FINAL_FREEZE_PICKLE_SHA256 = (
    '949879756a8f41536188cb0d26d54882'
    '6f10e5bed116292ed38207fc6163d241')

NAMESPACE_LOCK_TEXT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_TARGET_NAMESPACE_LOCK.txt')
NAMESPACE_LOCK_TEXT_SIZE = 2504
NAMESPACE_LOCK_TEXT_SHA256 = (
    '0af7a2f9b3d93515d9d0c4a079ce9d12'
    'c453b074a8477ce8091d31a9f57dfb20')

NAMESPACE_LOCK_PICKLE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_TARGET_NAMESPACE_LOCK.pkl')
NAMESPACE_LOCK_PICKLE_SIZE = 5768
NAMESPACE_LOCK_PICKLE_SHA256 = (
    'a44a0ab7173f7ce241262d184d6b1b69'
    'c1cd2485faaabc956ebf71469fb6c70a')

BUILD_PREFLIGHT_REV2_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_BUILD_ROUTE_AND_'
    r'TRANSACTION_PREFLIGHT_REV2.py')
BUILD_PREFLIGHT_REV2_SIZE = 59230
BUILD_PREFLIGHT_REV2_SHA256 = (
    'e53a478af2165058942c1993bfd0084e'
    'eb9a86f29e1a461a1b48eaef81a1f95e')

MODULE_1_CURRENT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_CONTACT_GEOMETRY_AUDIT.py')
MODULE_1_CURRENT_SIZE = 41407
MODULE_1_CURRENT_SHA256 = (
    '630d72b2af5bf117b5e0b7771ae48805'
    '9c1675ebc2bde87da2f692080268609c')

MODULE_2_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_GEOMETRY_PARTITION_INSTANCE_STATE_AUDIT.py')
MODULE_2_SIZE = 77724
MODULE_2_SHA256 = (
    '3a9c874c72b13554645daea26e663a7c'
    '8c9ef825a47a51c33d5860104f818398')

MODULE_3_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_PARAMETER_GEOMETRY_TOPOLOGY_'
    r'CONTRACT_AUDIT_REV2.py')
MODULE_3_SIZE = 104686
MODULE_3_SHA256 = (
    'c47f2073d7ffc2005cf44d5d8db50fd9'
    '99fc6e79c1ed4bc7d6516d44e6c90a6a')

MODULE_4_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_SHELL_SECTION_NORMAL_OFFSET_'
    r'AND_MESH_CONTRACT_AUDIT.py')
MODULE_4_SIZE = 116388
MODULE_4_SHA256 = (
    'deb82a0cc01490e09fcdeabba2f5c283f'
    'fec76719e00626d8242751b8e2576db')

MODULE_5_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_MATERIAL_SECTION_AND_'
    r'CONSTITUTIVE_CONTRACT_AUDIT.py')
MODULE_5_SIZE = 112535
MODULE_5_SHA256 = (
    '1b8a2042d1dcec769da09b2a29249ae4'
    '88482c57ece9c6946a851cfd58aabbcf')

MODULE_6_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
    r'LOAD_OUTPUT_CONTRACT_AUDIT.py')
MODULE_6_SIZE = 151717
MODULE_6_SHA256 = (
    '348149a8f4ad33326b2050eae1f644fb'
    '3bfa507f606a5f99bb5d57d22447c539')

T120_CANONICAL_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp')
T120_CANONICAL_INPUT_SIZE = 2520741
T120_CANONICAL_INPUT_SHA256 = (
    '38a6c82fce9fce7d85134bafe9595bb4'
    '164527eddba452990fd7207de850c173')

T360_CANONICAL_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp')
T360_CANONICAL_INPUT_SIZE = 2114793
T360_CANONICAL_INPUT_SHA256 = (
    'bf5c21d85c52ee5c67d926ea9b144f7'
    '263c34191b03aa8daf064258e8014f8d1')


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

REFERENCE_POINT_CONTRACTS = {
    'T120': (
        (
            1907,
            'RP-1',
            'Constraint-RP1',
            '_PickedSet1910',
            (
                'Assembly',
                1,
                1,
                1,
            ),
            1,
            (
                0.0,
                1.77635684e-14,
                3105.0,
            ),
            (
                'RP1',
                '_PickedSet1910',
            ),
        ),
        (
            1908,
            'RP-2',
            'Constraint-RP2',
            '_PickedSet1912',
            (
                'Assembly',
                1,
                1,
                1,
            ),
            2,
            (
                0.0,
                0.0,
                -105.0,
            ),
            (
                'RP2',
                '_PickedSet1912',
                '_PickedSet2094',
            ),
        ),
    ),
    'T360': (
        (
            1907,
            'RP-1',
            'Constraint-RP1',
            '_PickedSet1910',
            (
                'Assembly',
                1,
                1,
                1,
            ),
            1,
            (
                0.0,
                1.77635684e-14,
                3105.0,
            ),
            (
                'RP1',
                '_PickedSet1910',
            ),
        ),
        (
            1908,
            'RP-2',
            'Constraint-RP2',
            '_PickedSet1912',
            (
                'Assembly',
                1,
                1,
                1,
            ),
            2,
            (
                0.0,
                0.0,
                -105.0,
            ),
            (
                'RP2',
                '_PickedSet1912',
                '_PickedSet2094',
            ),
        ),
    ),
}

REFERENCE_POINT_CANONICAL_INPUT_PATHS = {
    'T120':
        T120_CANONICAL_INPUT_PATH,
    'T360':
        T360_CANONICAL_INPUT_PATH,
}

REFERENCE_POINT_CANONICAL_PARSE_CACHE = {}
CREATED_REFERENCE_POINT_RECORDS = {}

LOCKED_FILE_SPECS = (
    (
        'FINAL_SOURCE_FREEZE_TEXT',
        FINAL_FREEZE_TEXT_PATH,
        FINAL_FREEZE_TEXT_SIZE,
        FINAL_FREEZE_TEXT_SHA256,
    ),
    (
        'FINAL_SOURCE_FREEZE_PICKLE',
        FINAL_FREEZE_PICKLE_PATH,
        FINAL_FREEZE_PICKLE_SIZE,
        FINAL_FREEZE_PICKLE_SHA256,
    ),
    (
        'STAGE1_NAMESPACE_LOCK_TEXT',
        NAMESPACE_LOCK_TEXT_PATH,
        NAMESPACE_LOCK_TEXT_SIZE,
        NAMESPACE_LOCK_TEXT_SHA256,
    ),
    (
        'STAGE1_NAMESPACE_LOCK_PICKLE',
        NAMESPACE_LOCK_PICKLE_PATH,
        NAMESPACE_LOCK_PICKLE_SIZE,
        NAMESPACE_LOCK_PICKLE_SHA256,
    ),
    (
        'STAGE1_BUILD_PREFLIGHT_REV2',
        BUILD_PREFLIGHT_REV2_PATH,
        BUILD_PREFLIGHT_REV2_SIZE,
        BUILD_PREFLIGHT_REV2_SHA256,
    ),
    (
        'MODULE_1_CURRENT_SEMANTIC_EVIDENCE',
        MODULE_1_CURRENT_PATH,
        MODULE_1_CURRENT_SIZE,
        MODULE_1_CURRENT_SHA256,
    ),
    (
        'MODULE_2_FINAL_SCRIPT',
        MODULE_2_PATH,
        MODULE_2_SIZE,
        MODULE_2_SHA256,
    ),
    (
        'MODULE_3_FINAL_SCRIPT',
        MODULE_3_PATH,
        MODULE_3_SIZE,
        MODULE_3_SHA256,
    ),
    (
        'MODULE_4_FINAL_SCRIPT',
        MODULE_4_PATH,
        MODULE_4_SIZE,
        MODULE_4_SHA256,
    ),
    (
        'MODULE_5_FINAL_SCRIPT',
        MODULE_5_PATH,
        MODULE_5_SIZE,
        MODULE_5_SHA256,
    ),
    (
        'MODULE_6_FINAL_SCRIPT',
        MODULE_6_PATH,
        MODULE_6_SIZE,
        MODULE_6_SHA256,
    ),
    (
        'T120_NATIVE_CANONICAL_INPUT',
        T120_CANONICAL_INPUT_PATH,
        T120_CANONICAL_INPUT_SIZE,
        T120_CANONICAL_INPUT_SHA256,
    ),
    (
        'T360_NATIVE_CANONICAL_INPUT',
        T360_CANONICAL_INPUT_PATH,
        T360_CANONICAL_INPUT_SIZE,
        T360_CANONICAL_INPUT_SHA256,
    ),
)

EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES = {
    'T120': {
        'model_name':
            T120_SOURCE_MODEL,
        'edited':
            1,
        'last_synch_count':
            1785628349.41,
        'last_synch_tolerance':
            0.1,
        'sieblock_count':
            703,
        'sequence_sha256':
            'ccf75506e581a5cd08d6dabfd5e0c303'
            '2aae0dbb0db8902b80f23fd18a7e6375',
        'cload_count':
            1,
        'dload_count':
            0,
        'dsload_count':
            0,
    },
    'T360': {
        'model_name':
            T360_SOURCE_MODEL,
        'edited':
            1,
        'last_synch_count':
            1785633564.41,
        'last_synch_tolerance':
            0.1,
        'sieblock_count':
            703,
        'sequence_sha256':
            '2a16132ead2c7715676ce4ed1bf03866'
            'f8369e9dcee06cd40450ff9f5b1c119b',
        'cload_count':
            1,
        'dload_count':
            0,
        'dsload_count':
            0,
    },
}

EXPECTED_NATIVE_INVENTORY = {
    'T120': {
        'part_instance_count':
            88,
        'model_instance_count':
            0,
        'constraint_type_counts': {
            'Coupling':
                2,
            'EmbeddedRegion':
                1,
            'ShellSolidCoupling':
                2,
            'Tie':
                36,
        },
        'interaction_type_counts': {
            'SurfaceToSurfaceStd':
                20,
        },
        'interaction_property_type_counts': {
            'ContactProperty':
                2,
        },
        'amplitude_type_counts': {
            'SmoothStepAmplitude':
                1,
        },
        'boundary_condition_type_counts': {
            'DisplacementBC':
                6,
        },
        'load_type_counts': {
            'ConcentratedForce':
                1,
            'Gravity':
                1,
            'Pressure':
                1,
        },
        'step_type_counts': {
            'InitialStep':
                1,
            'BuckleStep':
                1,
        },
        'field_output_type_counts': {
            'FieldOutputRequest':
                1,
        },
        'history_output_type_counts': {
            'HistoryOutputRequest':
                3,
        },
    },
    'T360': {
        'part_instance_count':
            88,
        'model_instance_count':
            0,
        'constraint_type_counts': {
            'Coupling':
                2,
            'EmbeddedRegion':
                1,
            'ShellSolidCoupling':
                2,
            'Tie':
                40,
        },
        'interaction_type_counts': {
            'SurfaceToSurfaceStd':
                16,
        },
        'interaction_property_type_counts': {
            'ContactProperty':
                2,
        },
        'amplitude_type_counts': {
            'SmoothStepAmplitude':
                1,
        },
        'boundary_condition_type_counts': {
            'DisplacementBC':
                6,
        },
        'load_type_counts': {
            'ConcentratedForce':
                1,
            'Gravity':
                1,
            'Pressure':
                1,
        },
        'step_type_counts': {
            'InitialStep':
                1,
            'BuckleStep':
                1,
        },
        'field_output_type_counts': {
            'FieldOutputRequest':
                1,
        },
        'history_output_type_counts': {
            'HistoryOutputRequest':
                3,
        },
    },
}

RESERVED_ANALYSIS_EXTENSIONS = (
    '.inp',
    '.odb',
    '.dat',
    '.msg',
    '.sta',
    '.com',
    '.prt',
    '.sim',
    '.res',
    '.lck',
    '.log',
    '.pac',
    '.sel',
    '.stt',
    '.mdl',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_BRANCH = 'NONE'
CURRENT_REPOSITORY = 'NONE'
CURRENT_KEY = 'NONE'
CURRENT_PATH = 'NONE'
CREATED_TARGET_MODELS = []


class Stage1NativeRebuildError(Exception):
    pass


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def set_context(
        stage,
        branch,
        repository,
        key,
        path):

    global CURRENT_STAGE
    global CURRENT_BRANCH
    global CURRENT_REPOSITORY
    global CURRENT_KEY
    global CURRENT_PATH

    CURRENT_STAGE = stage
    CURRENT_BRANCH = branch
    CURRENT_REPOSITORY = repository
    CURRENT_KEY = key
    CURRENT_PATH = path


def normalize_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(path)))


def sorted_keys(repository):
    values = list(
        repository.keys())
    values.sort()
    return tuple(
        values)


def type_name(value):
    return type(
        value).__name__


def qualified_type_name(value):
    value_type = type(
        value)

    return '%s.%s' % (
        value_type.__module__,
        value_type.__name__)


def type_counts(repository):
    counts = {}

    for key in sorted_keys(
            repository):

        current_type = type_name(
            repository[
                key])
        counts[
            current_type] = (
                counts.get(
                    current_type,
                    0) +
                1)

    return counts


def count_text(counts):
    keys = list(
        counts.keys())
    keys.sort()
    values = []

    for key in keys:
        values.append(
            '%s:%d' % (
                key,
                counts[
                    key]))

    if not values:
        return 'NONE'

    return ';'.join(
        values)


def value_bytes(value):
    if isinstance(
            value,
            bytes):

        return value

    return value.encode(
        'utf-8')


def sha256_bytes(data):
    return hashlib.sha256(
        data).hexdigest()


def read_file_bytes(path):
    set_context(
        'READ_LOCKED_FILE',
        CURRENT_BRANCH,
        CURRENT_REPOSITORY,
        CURRENT_KEY,
        path)

    handle = open(
        path,
        'rb')

    try:
        return handle.read()
    finally:
        handle.close()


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
        }

    data = read_file_bytes(
        path)

    return {
        'exists':
            True,
        'size':
            len(
                data),
        'sha256':
            sha256_bytes(
                data),
    }


def keyword_name_from_block(block):
    lines = block.splitlines()

    for line in lines:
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


def keyword_block_snapshot(model):
    keyword_block = model.keywordBlock
    blocks = tuple(
        keyword_block.sieBlocks)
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

        keyword_name = (
            keyword_name_from_block(
                block))

        if keyword_name in counts:
            counts[
                keyword_name] += 1

    return {
        'edited':
            int(
                keyword_block.edited),
        'last_synch_count':
            float(
                keyword_block.lastSynchCount),
        'sieblock_count':
            len(
                blocks),
        'sequence_sha256':
            digest.hexdigest(),
        'cload_count':
            counts[
                'CLOAD'],
        'dload_count':
            counts[
                'DLOAD'],
        'dsload_count':
            counts[
                'DSLOAD'],
    }


def repository_signature(repository):
    records = []

    for key in sorted_keys(
            repository):

        records.append(
            (
                str(
                    key),
                qualified_type_name(
                    repository[
                        key]),
            ))

    return tuple(
        records)


def element_type_counts(elements):
    counts = {}

    for element in elements:
        current_type = str(
            element.type)
        counts[
            current_type] = (
                counts.get(
                    current_type,
                    0) +
                1)

    keys = list(
        counts.keys())
    keys.sort()
    records = []

    for key in keys:
        records.append(
            (
                key,
                counts[
                    key],
            ))

    return tuple(
        records)


def part_signature(part):
    return (
        len(
            part.cells),
        len(
            part.faces),
        len(
            part.edges),
        len(
            part.vertices),
        len(
            part.nodes),
        len(
            part.elements),
        element_type_counts(
            part.elements),
        sorted_keys(
            part.features),
        sorted_keys(
            part.sets),
        sorted_keys(
            part.surfaces),
        len(
            part.sectionAssignments),
    )


def part_repository_signature(model):
    records = []

    for key in sorted_keys(
            model.parts):

        records.append(
            (
                str(
                    key),
                part_signature(
                    model.parts[
                        key]),
            ))

    return tuple(
        records)


def decode_binary_text(data):
    try:
        return data.decode(
            'latin-1')
    except Exception:
        raise Stage1NativeRebuildError(
            'LATIN1_BINARY_TEXT_DECODE_FAILED')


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
            raise Stage1NativeRebuildError(
                'NONINTEGER_ASSEMBLY_NSET_TOKEN')

    return tuple(
        records)


def expand_generate(values):
    if len(
            values) not in (
                2,
                3):

        raise Stage1NativeRebuildError(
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
        raise Stage1NativeRebuildError(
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


def parse_node_record(line):
    fragments = line.split(
        ',')

    if (
            len(
                fragments) <
            4):

        raise Stage1NativeRebuildError(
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
        raise Stage1NativeRebuildError(
            'ASSEMBLY_NODE_RECORD_PARSE_FAILED')

    return (
        label,
        coordinates,
    )


def parse_canonical_assembly_contract(
        branch):

    if branch in (
            REFERENCE_POINT_CANONICAL_PARSE_CACHE):

        return (
            REFERENCE_POINT_CANONICAL_PARSE_CACHE[
                branch])

    path = (
        REFERENCE_POINT_CANONICAL_INPUT_PATHS[
            branch])
    set_context(
        'PARSE_CANONICAL_REFERENCE_POINT_CONTRACT',
        branch,
        'canonical_input',
        'ASSEMBLY_NODE_NSET',
        path)

    data = read_file_bytes(
        path)
    decoded = decode_binary_text(
        data)
    lines = decoded.splitlines()

    part_depth = 0
    assembly_depth = 0
    instance_depth = 0
    active_mode = 'NONE'
    active_nset = 'NONE'
    active_generate = False
    active_node_nset = 'NONE'

    nodes = {}
    nsets = {}
    assembly_node_block_count = 0
    assembly_nset_block_count = 0
    skipped_instance_nset_block_count = 0

    for line in lines:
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

                elif current_keyword == 'NSET':
                    active_nset = (
                        keyword_parameter(
                            stripped,
                            'NSET'))
                    instance_parameter = (
                        keyword_parameter(
                            stripped,
                            'INSTANCE'))
                    active_generate = (
                        ', GENERATE' in
                        stripped.upper() or
                        stripped.upper().endswith(
                            ',GENERATE'))

                    if active_nset == 'NONE':
                        raise Stage1NativeRebuildError(
                            'ASSEMBLY_NSET_NAME_MISSING')

                    if instance_parameter != 'NONE':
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

            continue

        if active_mode == 'ASSEMBLY_NODE':
            node_label, coordinates = (
                parse_node_record(
                    line))

            if (
                    node_label in nodes and
                    not coordinate_equal(
                        nodes[
                            node_label],
                        coordinates)):

                raise Stage1NativeRebuildError(
                    'DUPLICATE_ASSEMBLY_NODE_LABEL_WITH_DIFFERENT_COORDINATES')

            nodes[
                node_label] = coordinates

            if active_node_nset != 'NONE':
                nsets[
                    active_node_nset].append(
                        node_label)

        elif active_mode == 'ASSEMBLY_NSET':
            values = integer_tokens(
                line)

            if active_generate:
                values = expand_generate(
                    values)

            nsets[
                active_nset].extend(
                    values)

        elif active_mode == 'SKIP_INSTANCE_NSET':
            continue

    if (
            part_depth !=
            0 or
            assembly_depth !=
            0 or
            instance_depth !=
            0):

        raise Stage1NativeRebuildError(
            'CANONICAL_INPUT_SCOPE_DEPTH_NOT_CLOSED')

    normalized_nsets = {}

    for name in nsets.keys():
        normalized_nsets[
            name] = tuple(
                nsets[
                    name])

    result = {
        'nodes':
            nodes,
        'nsets':
            normalized_nsets,
        'assembly_node_block_count':
            assembly_node_block_count,
        'assembly_nset_block_count':
            assembly_nset_block_count,
        'skipped_instance_nset_block_count':
            skipped_instance_nset_block_count,
    }

    REFERENCE_POINT_CANONICAL_PARSE_CACHE[
        branch] = result

    return result


def qualified_type(value):
    value_type = type(
        value)

    return (
        value_type.__module__,
        value_type.__name__,
    )


def validate_region_tuple(
        value):

    if qualified_type(
            value) != (
                REGION_EXPECTED_OUTER_MODULE,
                REGION_EXPECTED_OUTER_NAME):

        raise Stage1NativeRebuildError(
            'CONTROL_POINT_REGION_OUTER_TYPE_MISMATCH')

    try:
        length_value = len(
            value)
    except Exception:
        raise Stage1NativeRebuildError(
            'CONTROL_POINT_REGION_LENGTH_UNAVAILABLE')

    if length_value != (
            REGION_EXPECTED_LENGTH):

        raise Stage1NativeRebuildError(
            'CONTROL_POINT_REGION_LENGTH_MISMATCH')

    items = []
    index = 0

    while index < (
            REGION_EXPECTED_LENGTH):

        current_item = value[
            index]

        if qualified_type(
                current_item) != (
                    REGION_EXPECTED_ITEM_TYPES[
                        index]):

            raise Stage1NativeRebuildError(
                'CONTROL_POINT_REGION_ITEM_TYPE_MISMATCH')

        items.append(
            current_item)
        index += 1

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

        current_normalized = normalized_name(
            nset_name)
        matched = False

        for candidate in candidates:
            if (
                    current_normalized ==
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

    coordinate_candidates = []

    for nset_name, labels in (
            matched_nsets):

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

    unique_labels = []
    unique_coordinates = []

    for (
            nset_name,
            node_label,
            coordinates) in (
                coordinate_candidates):

        if node_label not in (
                unique_labels):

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

    if not (
            len(
                coordinate_candidates) >
            0 and
            len(
                unique_labels) ==
            1 and
            len(
                unique_coordinates) ==
            1):

        raise Stage1NativeRebuildError(
            'CONTROL_POINT_COORDINATE_NOT_UNIQUELY_RESOLVED')

    return (
        unique_labels[
            0],
        unique_coordinates[
            0],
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


def source_rp_feature_signature(
        assembly):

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


def expected_source_rp_feature_signature(
        branch):

    records = []

    for contract in (
            REFERENCE_POINT_CONTRACTS[
                branch]):

        records.append(
            (
                contract[
                    0],
                contract[
                    1],
                contract[
                    0],
                False,
            ))

    return tuple(
        records)


def source_reference_point_contract(
        model,
        branch,
        print_details):

    set_context(
        'VALIDATE_SOURCE_REFERENCE_POINT_CONTRACT',
        branch,
        'rootAssembly.referencePoints',
        'ALL',
        REFERENCE_POINT_CANONICAL_INPUT_PATHS[
            branch])

    assembly = model.rootAssembly
    parsed = (
        parse_canonical_assembly_contract(
            branch))
    actual_feature_signature = (
        source_rp_feature_signature(
            assembly))
    expected_feature_signature = (
        expected_source_rp_feature_signature(
            branch))

    if (
            actual_feature_signature !=
            expected_feature_signature):

        raise Stage1NativeRebuildError(
            'SOURCE_REFERENCE_POINT_FEATURE_SIGNATURE_MISMATCH')

    if (
            len(
                assembly.referencePoints) !=
            len(
                REFERENCE_POINT_CONTRACTS[
                    branch])):

        raise Stage1NativeRebuildError(
            'SOURCE_REFERENCE_POINT_COUNT_MISMATCH')

    semantic_records = []

    if print_details:
        print(
            'SOURCE_REFERENCE_POINT_CONTRACT_BEGIN')
        print(
            'BRANCH=%s' % (
                branch))
        print(
            'CANONICAL_INPUT_PATH=%s' % (
                REFERENCE_POINT_CANONICAL_INPUT_PATHS[
                    branch]))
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

    for contract in (
            REFERENCE_POINT_CONTRACTS[
                branch]):

        (
            source_key,
            feature_name,
            coupling_name,
            region_name,
            region_tail,
            expected_node_label,
            expected_coordinates,
            expected_aliases) = contract

        if coupling_name not in (
                model.constraints.keys()):

            raise Stage1NativeRebuildError(
                'SOURCE_REFERENCE_POINT_COUPLING_MISSING')

        coupling = (
            model.constraints[
                coupling_name])

        if type(
                coupling).__name__ != (
                    'Coupling'):

            raise Stage1NativeRebuildError(
                'SOURCE_REFERENCE_POINT_COUPLING_TYPE_MISMATCH')

        region_items = validate_region_tuple(
            coupling.controlPoint)

        if (
                str(
                    region_items[
                        0]) !=
                region_name or
                tuple(
                    region_items[
                        1:]) !=
                region_tail):

            raise Stage1NativeRebuildError(
                'SOURCE_CONTROL_POINT_REGION_VALUE_MISMATCH')

        node_label, coordinates = (
            resolve_control_point(
                parsed,
                region_name))
        aliases = alias_single_node_nsets(
            parsed,
            node_label)

        if (
                node_label !=
                expected_node_label or
                not coordinate_equal(
                    coordinates,
                    expected_coordinates) or
                aliases !=
                expected_aliases):

            raise Stage1NativeRebuildError(
                'SOURCE_REFERENCE_POINT_CANONICAL_CONTRACT_MISMATCH')

        semantic_records.append(
            (
                feature_name,
                coupling_name,
                region_name,
                region_tail,
                node_label,
                expected_coordinates,
                expected_aliases,
            ))

        if print_details:
            print(
                'SOURCE_RP_RECORD='
                'KEY=%d|FEATURE=%s|COUPLING=%s|'
                'REGION=%s|NODE=%d|XYZ=%s|ALIASES=%s' % (
                    source_key,
                    feature_name,
                    coupling_name,
                    region_name,
                    node_label,
                    coordinate_text(
                        expected_coordinates),
                    ';'.join(
                        expected_aliases)))

    if print_details:
        print(
            'SOURCE_REFERENCE_POINT_CONTRACT=PASS')
        print(
            'SOURCE_REFERENCE_POINT_CONTRACT_END')

    return tuple(
        semantic_records)


def created_reference_point_contract(
        model,
        branch):

    if branch not in (
            CREATED_REFERENCE_POINT_RECORDS):

        raise Stage1NativeRebuildError(
            'CREATED_REFERENCE_POINT_RECORDS_MISSING')

    assembly = model.rootAssembly
    created_records = (
        CREATED_REFERENCE_POINT_RECORDS[
            branch])
    expected_contracts = (
        REFERENCE_POINT_CONTRACTS[
            branch])

    if (
            len(
                created_records) !=
            len(
                expected_contracts) or
            len(
                assembly.referencePoints) !=
            len(
                expected_contracts)):

        raise Stage1NativeRebuildError(
            'TARGET_REFERENCE_POINT_COUNT_MISMATCH')

    actual_reference_point_keys = (
        sorted_keys(
            assembly.referencePoints))
    expected_reference_point_keys = []
    semantic_records = []

    index = 0

    while index < len(
            expected_contracts):

        expected = expected_contracts[
            index]
        created = created_records[
            index]

        (
            source_key,
            feature_name,
            coupling_name,
            region_name,
            region_tail,
            node_label,
            coordinates,
            aliases) = expected
        (
            created_feature_id,
            created_feature_name,
            created_coordinates) = created

        if (
                created_feature_name !=
                feature_name or
                not coordinate_equal(
                    created_coordinates,
                    coordinates)):

            raise Stage1NativeRebuildError(
                'TARGET_CREATED_REFERENCE_POINT_RECORD_MISMATCH')

        if created_feature_id not in (
                assembly.referencePoints.keys()):

            raise Stage1NativeRebuildError(
                'TARGET_REFERENCE_POINT_REPOSITORY_KEY_MISSING')

        if created_feature_id not in (
                assembly.featuresById.keys()):

            raise Stage1NativeRebuildError(
                'TARGET_REFERENCE_POINT_FEATURE_ID_MISSING')

        feature = (
            assembly.featuresById[
                created_feature_id])

        if (
                str(
                    feature.name) !=
                feature_name or
                int(
                    feature.id) !=
                created_feature_id or
                bool(
                    feature.isSuppressed())):

            raise Stage1NativeRebuildError(
                'TARGET_REFERENCE_POINT_FEATURE_CONTRACT_MISMATCH')

        if coupling_name not in (
                model.constraints.keys()):

            raise Stage1NativeRebuildError(
                'TARGET_REFERENCE_POINT_COUPLING_MISSING')

        coupling = (
            model.constraints[
                coupling_name])
        region_items = validate_region_tuple(
            coupling.controlPoint)

        if (
                str(
                    region_items[
                        0]) !=
                region_name or
                tuple(
                    region_items[
                        1:]) !=
                region_tail):

            raise Stage1NativeRebuildError(
                'TARGET_CONTROL_POINT_REGION_VALUE_MISMATCH')

        expected_reference_point_keys.append(
            created_feature_id)
        semantic_records.append(
            (
                feature_name,
                coupling_name,
                region_name,
                region_tail,
                node_label,
                coordinates,
                aliases,
            ))

        index += 1

    expected_reference_point_keys.sort()

    if (
            tuple(
                expected_reference_point_keys) !=
            actual_reference_point_keys):

        raise Stage1NativeRebuildError(
            'TARGET_REFERENCE_POINT_KEY_SET_MISMATCH')

    return tuple(
        semantic_records)


def reference_point_signature(
        model,
        branch,
        role):

    if role == 'SOURCE':
        return (
            source_reference_point_contract(
                model,
                branch,
                False))

    if role == 'TARGET':
        return (
            created_reference_point_contract(
                model,
                branch))

    raise Stage1NativeRebuildError(
        'REFERENCE_POINT_SIGNATURE_ROLE_INVALID')


def assembly_signature(
        model,
        branch,
        role):

    assembly = model.rootAssembly

    return {
        'instances':
            repository_signature(
                assembly.instances),
        'model_instances':
            repository_signature(
                assembly.modelInstances),
        'sets':
            sorted_keys(
                assembly.sets),
        'surfaces':
            sorted_keys(
                assembly.surfaces),
        'all_sets':
            sorted_keys(
                assembly.allSets),
        'all_surfaces':
            sorted_keys(
                assembly.allSurfaces),
        'reference_points':
            reference_point_signature(
                model,
                branch,
                role),
    }


def model_contract_signature(
        model,
        branch,
        role):

    return {
        'sketches':
            repository_signature(
                model.sketches),
        'profiles':
            repository_signature(
                model.profiles),
        'materials':
            repository_signature(
                model.materials),
        'sections':
            repository_signature(
                model.sections),
        'parts':
            part_repository_signature(
                model),
        'assembly':
            assembly_signature(
                model,
                branch,
                role),
        'amplitudes':
            repository_signature(
                model.amplitudes),
        'steps':
            repository_signature(
                model.steps),
        'interaction_properties':
            repository_signature(
                model.interactionProperties),
        'constraints':
            repository_signature(
                model.constraints),
        'interactions':
            repository_signature(
                model.interactions),
        'boundary_conditions':
            repository_signature(
                model.boundaryConditions),
        'loads':
            repository_signature(
                model.loads),
        'field_output_requests':
            repository_signature(
                model.fieldOutputRequests),
        'history_output_requests':
            repository_signature(
                model.historyOutputRequests),
    }


def validate_reference_point_source_contracts():
    print(
        'STAGE1_REFERENCE_POINT_SOURCE_'
        'CONTRACT_VALIDATION_BEGIN')

    records = {}

    for branch, source_name, target_name in (
            BUILD_SEQUENCE):

        records[
            branch] = (
                source_reference_point_contract(
                    mdb.models[
                        source_name],
                    branch,
                    True))

    cross_branch_match = (
        records[
            'T120'] ==
        records[
            'T360'])

    print(
        'T120_T360_REFERENCE_POINT_'
        'SEMANTIC_CONTRACT_MATCH=%s' % (
            yes_no(
                cross_branch_match)))
    print(
        'CANONICAL_INPUT_USAGE_SCOPE='
        'REFERENCE_POINT_COORDINATE_CLOSURE_ONLY')
    print(
        'REFERENCE_POINT_DIRECT_MEMBER_ACCESS_ALLOWED=NO')
    print(
        'REFERENCE_POINT_POINT_ATTRIBUTE_ALLOWED=NO')
    print(
        'SET_REFERENCEPOINTS_MEMBER_ACCESS_ALLOWED=NO')
    print(
        'STAGE1_REFERENCE_POINT_SOURCE_CONTRACT=PASS')
    print(
        'STAGE1_REFERENCE_POINT_SOURCE_'
        'CONTRACT_VALIDATION_END')

    return True


def reserved_output_paths():
    records = []
    directories = (
        EXPECTED_WORKING_DIRECTORY,
        SECONDARY_SCAN_DIRECTORY,
    )

    for directory in directories:
        for job_name in TARGET_JOB_NAMES:
            for extension in (
                    RESERVED_ANALYSIS_EXTENSIONS):

                records.append(
                    os.path.join(
                        directory,
                        job_name +
                        extension))

    records.sort()
    return tuple(
        records)


def reserved_output_snapshot():
    records = []

    for path in reserved_output_paths():
        if not os.path.exists(
                path):

            continue

        if os.path.isfile(
                path):

            signature = file_signature(
                path)
            records.append(
                (
                    normalize_path(
                        path),
                    signature[
                        'size'],
                    signature[
                        'sha256'],
                ))
        else:
            records.append(
                (
                    normalize_path(
                        path),
                    -2,
                    'NON_FILE_PATH',
                ))

    records.sort()
    return tuple(
        records)


def locked_files_snapshot():
    records = []

    for (
            label,
            path,
            expected_size,
            expected_hash) in (
                LOCKED_FILE_SPECS):

        signature = file_signature(
            path)
        records.append(
            (
                label,
                normalize_path(
                    path),
                signature[
                    'exists'],
                signature[
                    'size'],
                signature[
                    'sha256'],
            ))

    return tuple(
        records)


def source_models_snapshot():
    records = []

    for branch, source_name, target_name in (
            BUILD_SEQUENCE):

        if source_name in (
                mdb.models.keys()):

            records.append(
                (
                    branch,
                    source_name,
                    model_contract_signature(
                        mdb.models[
                            source_name],
                        branch,
                        'SOURCE'),
                    keyword_block_snapshot(
                        mdb.models[
                            source_name]),
                ))
        else:
            records.append(
                (
                    branch,
                    source_name,
                    'MISSING',
                    'MISSING',
                ))

    return tuple(
        records)


def capture_protected_snapshot():
    return {
        'mdb_path':
            normalize_path(
                mdb.pathName),
        'working_directory':
            normalize_path(
                os.getcwd()),
        'job_names':
            sorted_keys(
                mdb.jobs),
        'locked_files':
            locked_files_snapshot(),
        'reserved_outputs':
            reserved_output_snapshot(),
        'source_models':
            source_models_snapshot(),
    }


def compare_protected_snapshots(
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
            'JOB_NAMES_UNCHANGED',
            before_snapshot[
                'job_names'] ==
            after_snapshot[
                'job_names'],
        ),
        (
            'LOCKED_SOURCE_FILES_UNCHANGED',
            before_snapshot[
                'locked_files'] ==
            after_snapshot[
                'locked_files'],
        ),
        (
            'RESERVED_OUTPUTS_UNCHANGED',
            before_snapshot[
                'reserved_outputs'] ==
            after_snapshot[
                'reserved_outputs'],
        ),
        (
            'SOURCE_MODELS_UNCHANGED',
            before_snapshot[
                'source_models'] ==
            after_snapshot[
                'source_models'],
        ),
    )

    print(
        'STAGE1_BUILD_PROTECTED_'
        'INVARIANT_COMPARISON_BEGIN')

    all_pass = True

    for label, result in checks:
        print('%s=%s' % (
            label,
            yes_no(
                result)))

        if not result:
            all_pass = False

    print(
        'PROTECTED_INVARIANTS=%s' % (
            'PASS'
            if all_pass
            else
            'FAIL'))
    print(
        'STAGE1_BUILD_PROTECTED_'
        'INVARIANT_COMPARISON_END')

    return all_pass


def validate_environment():
    set_context(
        'VALIDATE_ENVIRONMENT',
        'GLOBAL',
        'NONE',
        'NONE',
        'NONE')

    print(
        'STAGE1_NATIVE_REBUILD_'
        'ENVIRONMENT_VALIDATION_BEGIN')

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

    source_pass = True

    for branch, source_name, target_name in (
            BUILD_SEQUENCE):

        present = (
            source_name in
            mdb.models.keys())
        print(
            'SOURCE_MODEL=%s|NAME=%s|PRESENT=%s' % (
                branch,
                source_name,
                yes_no(
                    present)))

        if not present:
            source_pass = False

    target_models_absent = True

    for name in TARGET_MODEL_NAMES:
        absent = (
            name not in
            mdb.models.keys())
        print(
            'TARGET_MODEL=%s|ABSENT=%s' % (
                name,
                yes_no(
                    absent)))

        if not absent:
            target_models_absent = False

    target_jobs_absent = True

    for name in TARGET_JOB_NAMES:
        absent = (
            name not in
            mdb.jobs.keys())
        print(
            'TARGET_JOB=%s|ABSENT=%s' % (
                name,
                yes_no(
                    absent)))

        if not absent:
            target_jobs_absent = False

    output_snapshot = (
        reserved_output_snapshot())
    outputs_absent = (
        len(
            output_snapshot) ==
        0)

    print(
        'RESERVED_OUTPUT_CONFLICT_COUNT=%d' % (
            len(
                output_snapshot)))

    contract = (
        cae_match and
        cwd_match and
        source_pass and
        target_models_absent and
        target_jobs_absent and
        outputs_absent)

    print(
        'STAGE1_NATIVE_REBUILD_'
        'ENVIRONMENT_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'STAGE1_NATIVE_REBUILD_'
        'ENVIRONMENT_VALIDATION_END')

    if not contract:
        raise Stage1NativeRebuildError(
            'ENVIRONMENT_CONTRACT_FAILED')

    return True


def validate_locked_source_chain():
    print(
        'STAGE1_NATIVE_REBUILD_'
        'SOURCE_CHAIN_VALIDATION_BEGIN')

    all_pass = True

    for (
            label,
            path,
            expected_size,
            expected_hash) in (
                LOCKED_FILE_SPECS):

        set_context(
            'VALIDATE_LOCKED_SOURCE_RECORD',
            'GLOBAL',
            label,
            'NONE',
            path)

        signature = file_signature(
            path)
        size_match = (
            signature[
                'size'] ==
            expected_size)
        hash_match = (
            signature[
                'sha256'] ==
            expected_hash)
        record_pass = (
            signature[
                'exists'] and
            size_match and
            hash_match)

        print(
            'SOURCE_CHAIN_RECORD_BEGIN')
        print(
            'SOURCE_LABEL=%s' % (
                label))
        print(
            'SOURCE_PATH=%s' % (
                path))
        print(
            'SOURCE_PRESENT=%s' % (
                yes_no(
                    signature[
                        'exists'])))
        print(
            'SOURCE_SIZE_BYTES=%d|EXPECTED=%d|MATCH=%s' % (
                signature[
                    'size'],
                expected_size,
                yes_no(
                    size_match)))
        print(
            'SOURCE_SHA256=%s|EXPECTED=%s|MATCH=%s' % (
                signature[
                    'sha256'],
                expected_hash,
                yes_no(
                    hash_match)))
        print(
            'SOURCE_CHAIN_RECORD=%s' % (
                'PASS'
                if record_pass
                else
                'FAIL'))
        print(
            'SOURCE_CHAIN_RECORD_END')

        if not record_pass:
            all_pass = False

    print(
        'STAGE1_NATIVE_REBUILD_'
        'SOURCE_CHAIN_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'STAGE1_NATIVE_REBUILD_'
        'SOURCE_CHAIN_VALIDATION_END')

    if not all_pass:
        raise Stage1NativeRebuildError(
            'SOURCE_CHAIN_CONTRACT_FAILED')

    return True


def validate_native_keywordblocks():
    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_KEYWORDBLOCK_VALIDATION_BEGIN')

    all_pass = True

    for branch in (
            'T120',
            'T360'):

        expected = (
            EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES[
                branch])
        model_name = (
            expected[
                'model_name'])
        actual = keyword_block_snapshot(
            mdb.models[
                model_name])

        record_pass = (
            actual[
                'edited'] ==
            expected[
                'edited'] and
            abs(
                actual[
                    'last_synch_count'] -
                expected[
                    'last_synch_count']) <=
            expected[
                'last_synch_tolerance'] and
            actual[
                'sieblock_count'] ==
            expected[
                'sieblock_count'] and
            actual[
                'sequence_sha256'] ==
            expected[
                'sequence_sha256'] and
            actual[
                'cload_count'] ==
            expected[
                'cload_count'] and
            actual[
                'dload_count'] ==
            expected[
                'dload_count'] and
            actual[
                'dsload_count'] ==
            expected[
                'dsload_count'])

        print(
            'NATIVE_KEYWORDBLOCK=%s|MODEL=%s|PASS=%s' % (
                branch,
                model_name,
                yes_no(
                    record_pass)))

        if not record_pass:
            all_pass = False

    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_KEYWORDBLOCK_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_KEYWORDBLOCK_VALIDATION_END')

    if not all_pass:
        raise Stage1NativeRebuildError(
            'NATIVE_KEYWORDBLOCK_CONTRACT_FAILED')

    return True


def validate_native_inventory():
    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_INVENTORY_VALIDATION_BEGIN')

    all_pass = True

    for branch, source_name, target_name in (
            BUILD_SEQUENCE):

        model = mdb.models[
            source_name]
        assembly = model.rootAssembly
        expected = (
            EXPECTED_NATIVE_INVENTORY[
                branch])

        records = (
            (
                'PART_INSTANCE_COUNT',
                len(
                    assembly.instances),
                expected[
                    'part_instance_count'],
            ),
            (
                'MODEL_INSTANCE_COUNT',
                len(
                    assembly.modelInstances),
                expected[
                    'model_instance_count'],
            ),
        )

        print(
            'NATIVE_INVENTORY_BRANCH_BEGIN')
        print(
            'BRANCH=%s' % (
                branch))
        print(
            'SOURCE_MODEL=%s' % (
                source_name))

        branch_pass = True

        for label, actual, expected_value in records:
            match = (
                actual ==
                expected_value)
            print(
                '%s=%d|EXPECTED=%d|MATCH=%s' % (
                    label,
                    actual,
                    expected_value,
                    yes_no(
                        match)))

            if not match:
                branch_pass = False

        repository_checks = (
            (
                'CONSTRAINT_TYPE_COUNTS',
                type_counts(
                    model.constraints),
                expected[
                    'constraint_type_counts'],
            ),
            (
                'INTERACTION_TYPE_COUNTS',
                type_counts(
                    model.interactions),
                expected[
                    'interaction_type_counts'],
            ),
            (
                'INTERACTION_PROPERTY_TYPE_COUNTS',
                type_counts(
                    model.interactionProperties),
                expected[
                    'interaction_property_type_counts'],
            ),
            (
                'AMPLITUDE_TYPE_COUNTS',
                type_counts(
                    model.amplitudes),
                expected[
                    'amplitude_type_counts'],
            ),
            (
                'BOUNDARY_CONDITION_TYPE_COUNTS',
                type_counts(
                    model.boundaryConditions),
                expected[
                    'boundary_condition_type_counts'],
            ),
            (
                'LOAD_TYPE_COUNTS',
                type_counts(
                    model.loads),
                expected[
                    'load_type_counts'],
            ),
            (
                'STEP_TYPE_COUNTS',
                type_counts(
                    model.steps),
                expected[
                    'step_type_counts'],
            ),
            (
                'FIELD_OUTPUT_TYPE_COUNTS',
                type_counts(
                    model.fieldOutputRequests),
                expected[
                    'field_output_type_counts'],
            ),
            (
                'HISTORY_OUTPUT_TYPE_COUNTS',
                type_counts(
                    model.historyOutputRequests),
                expected[
                    'history_output_type_counts'],
            ),
        )

        for label, actual, expected_value in (
                repository_checks):

            match = (
                actual ==
                expected_value)
            print(
                '%s=%s|EXPECTED=%s|MATCH=%s' % (
                    label,
                    count_text(
                        actual),
                    count_text(
                        expected_value),
                    yes_no(
                        match)))

            if not match:
                branch_pass = False

        print(
            'NATIVE_INVENTORY_BRANCH_CONTRACT=%s' % (
                yes_no(
                    branch_pass)))
        print(
            'NATIVE_INVENTORY_BRANCH_END')

        if not branch_pass:
            all_pass = False

    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_INVENTORY_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_INVENTORY_VALIDATION_END')

    if not all_pass:
        raise Stage1NativeRebuildError(
            'NATIVE_INVENTORY_CONTRACT_FAILED')

    return True


def copy_sketches(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.sketches):

        set_context(
            'COPY_SKETCH',
            branch,
            'sketches',
            str(
                key),
            'NONE')
        target.ConstrainedSketch(
            name=str(
                key),
            objectToCopy=source.sketches[
                key])


def copy_profiles(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.profiles):

        set_context(
            'COPY_PROFILE',
            branch,
            'profiles',
            str(
                key),
            'NONE')
        target.Profile(
            name=str(
                key),
            objectToCopy=source.profiles[
                key])


def copy_materials(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.materials):

        set_context(
            'COPY_MATERIAL',
            branch,
            'materials',
            str(
                key),
            'NONE')
        target.Material(
            name=str(
                key),
            objectToCopy=source.materials[
                key])


def copy_sections(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.sections):

        set_context(
            'COPY_SECTION',
            branch,
            'sections',
            str(
                key),
            'NONE')
        target.Section(
            name=str(
                key),
            objectToCopy=source.sections[
                key])


def copy_parts(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.parts):

        set_context(
            'COPY_PART',
            branch,
            'parts',
            str(
                key),
            'NONE')
        target.Part(
            name=str(
                key),
            objectToCopy=source.parts[
                key],
            compressFeatureList=OFF)


def copy_assembly_instances(
        source,
        target,
        branch):

    source_assembly = (
        source.rootAssembly)
    target_assembly = (
        target.rootAssembly)

    for key in sorted_keys(
            source_assembly.instances):

        set_context(
            'COPY_ASSEMBLY_INSTANCE',
            branch,
            'rootAssembly.instances',
            str(
                key),
            'NONE')
        target_assembly.Instance(
            name=str(
                key),
            objectToCopy=source_assembly.instances[
                key])


def copy_assembly_reference_points(
        source,
        target,
        branch):

    target_assembly = (
        target.rootAssembly)
    contract_records = (
        REFERENCE_POINT_CONTRACTS[
            branch])
    created_records = []

    print(
        'COPY_ASSEMBLY_REFERENCE_POINTS_BEGIN')
    print(
        'BRANCH=%s' % (
            branch))
    print(
        'REFERENCE_POINT_COORDINATE_SOURCE='
        'LOCKED_NATIVE_CANONICAL_INPUT_ASSEMBLY_NODE_NSET')

    for contract in contract_records:
        (
            source_key,
            feature_name,
            coupling_name,
            region_name,
            region_tail,
            node_label,
            coordinates,
            aliases) = contract

        set_context(
            'COPY_ASSEMBLY_REFERENCE_POINT',
            branch,
            'rootAssembly.referencePoints',
            feature_name,
            REFERENCE_POINT_CANONICAL_INPUT_PATHS[
                branch])

        feature = (
            target_assembly.ReferencePoint(
                point=(
                    float(
                        coordinates[
                            0]),
                    float(
                        coordinates[
                            1]),
                    float(
                        coordinates[
                            2]),
                )))

        feature_id = int(
            feature.id)
        actual_feature_name = str(
            feature.name)

        if actual_feature_name != (
                feature_name):

            raise Stage1NativeRebuildError(
                'TARGET_REFERENCE_POINT_FEATURE_NAME_MISMATCH')

        if feature_id not in (
                target_assembly.referencePoints.keys()):

            raise Stage1NativeRebuildError(
                'TARGET_REFERENCE_POINT_CREATION_NOT_IN_REPOSITORY')

        created_records.append(
            (
                feature_id,
                actual_feature_name,
                coordinates,
            ))

        print(
            'REFERENCE_POINT_CREATED='
            'SOURCE_KEY=%d|TARGET_FEATURE_ID=%d|'
            'FEATURE=%s|NODE_LABEL=%d|XYZ=%s|'
            'COUPLING=%s|REGION=%s|ALIASES=%s' % (
                source_key,
                feature_id,
                actual_feature_name,
                node_label,
                coordinate_text(
                    coordinates),
                coupling_name,
                region_name,
                ';'.join(
                    aliases)))

    CREATED_REFERENCE_POINT_RECORDS[
        branch] = tuple(
            created_records)

    print(
        'COPY_ASSEMBLY_REFERENCE_POINT_COUNT=%d' % (
            len(
                created_records)))
    print(
        'COPY_ASSEMBLY_REFERENCE_POINTS_END')



def copy_assembly_sets(
        source,
        target,
        branch):

    source_assembly = (
        source.rootAssembly)
    target_assembly = (
        target.rootAssembly)

    for key in sorted_keys(
            source_assembly.sets):

        set_context(
            'COPY_ASSEMBLY_SET',
            branch,
            'rootAssembly.sets',
            str(
                key),
            'NONE')
        target_assembly.Set(
            name=str(
                key),
            objectToCopy=source_assembly.sets[
                key])


def copy_assembly_surfaces(
        source,
        target,
        branch):

    source_assembly = (
        source.rootAssembly)
    target_assembly = (
        target.rootAssembly)

    for key in sorted_keys(
            source_assembly.surfaces):

        set_context(
            'COPY_ASSEMBLY_SURFACE',
            branch,
            'rootAssembly.surfaces',
            str(
                key),
            'NONE')
        target_assembly.Surface(
            name=str(
                key),
            objectToCopy=source_assembly.surfaces[
                key])


def copy_amplitudes(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.amplitudes):

        set_context(
            'COPY_AMPLITUDE',
            branch,
            'amplitudes',
            str(
                key),
            'NONE')
        target.Amplitude(
            name=str(
                key),
            objectToCopy=source.amplitudes[
                key])


def copy_steps(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.steps):

        if type_name(
                source.steps[
                    key]) == (
                        'InitialStep'):

            continue

        set_context(
            'COPY_STEP',
            branch,
            'steps',
            str(
                key),
            'NONE')
        target.Step(
            name=str(
                key),
            objectToCopy=source.steps[
                key])


def copy_interaction_properties(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.interactionProperties):

        set_context(
            'COPY_INTERACTION_PROPERTY',
            branch,
            'interactionProperties',
            str(
                key),
            'NONE')
        target.InteractionProperty(
            name=str(
                key),
            objectToCopy=source.interactionProperties[
                key])


def copy_constraints(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.constraints):

        set_context(
            'COPY_CONSTRAINT',
            branch,
            'constraints',
            str(
                key),
            'NONE')
        target.Constraint(
            name=str(
                key),
            objectToCopy=source.constraints[
                key])


def copy_interactions(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.interactions):

        set_context(
            'COPY_INTERACTION',
            branch,
            'interactions',
            str(
                key),
            'NONE')
        target.Interaction(
            name=str(
                key),
            objectToCopy=source.interactions[
                key])


def copy_boundary_conditions(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.boundaryConditions):

        set_context(
            'COPY_BOUNDARY_CONDITION',
            branch,
            'boundaryConditions',
            str(
                key),
            'NONE')
        target.BoundaryCondition(
            name=str(
                key),
            objectToCopy=source.boundaryConditions[
                key])


def copy_loads(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.loads):

        set_context(
            'COPY_LOAD',
            branch,
            'loads',
            str(
                key),
            'NONE')
        target.Load(
            name=str(
                key),
            objectToCopy=source.loads[
                key])


def copy_field_output_requests(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.fieldOutputRequests):

        set_context(
            'COPY_FIELD_OUTPUT_REQUEST',
            branch,
            'fieldOutputRequests',
            str(
                key),
            'NONE')
        target.FieldOutputRequest(
            name=str(
                key),
            objectToCopy=source.fieldOutputRequests[
                key])


def copy_history_output_requests(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.historyOutputRequests):

        set_context(
            'COPY_HISTORY_OUTPUT_REQUEST',
            branch,
            'historyOutputRequests',
            str(
                key),
            'NONE')
        target.HistoryOutputRequest(
            name=str(
                key),
            objectToCopy=source.historyOutputRequests[
                key])


def print_branch_source_inventory(
        branch,
        source):

    print(
        'STAGE1_BRANCH_SOURCE_INVENTORY_BEGIN')
    print(
        'BRANCH=%s' % (
            branch))
    print(
        'SOURCE_MODEL=%s' % (
            source.name))
    print(
        'SKETCH_COUNT=%d' % (
            len(
                source.sketches)))
    print(
        'PROFILE_COUNT=%d' % (
            len(
                source.profiles)))
    print(
        'MATERIAL_COUNT=%d' % (
            len(
                source.materials)))
    print(
        'SECTION_COUNT=%d' % (
            len(
                source.sections)))
    print(
        'PART_COUNT=%d' % (
            len(
                source.parts)))
    print(
        'INSTANCE_COUNT=%d' % (
            len(
                source.rootAssembly.instances)))
    print(
        'REFERENCE_POINT_COUNT=%d' % (
            len(
                source.rootAssembly.referencePoints)))
    print(
        'ASSEMBLY_SET_COUNT=%d' % (
            len(
                source.rootAssembly.sets)))
    print(
        'ASSEMBLY_SURFACE_COUNT=%d' % (
            len(
                source.rootAssembly.surfaces)))
    print(
        'AMPLITUDE_COUNT=%d' % (
            len(
                source.amplitudes)))
    print(
        'STEP_COUNT=%d' % (
            len(
                source.steps)))
    print(
        'INTERACTION_PROPERTY_COUNT=%d' % (
            len(
                source.interactionProperties)))
    print(
        'CONSTRAINT_COUNT=%d' % (
            len(
                source.constraints)))
    print(
        'INTERACTION_COUNT=%d' % (
            len(
                source.interactions)))
    print(
        'BOUNDARY_CONDITION_COUNT=%d' % (
            len(
                source.boundaryConditions)))
    print(
        'LOAD_COUNT=%d' % (
            len(
                source.loads)))
    print(
        'FIELD_OUTPUT_REQUEST_COUNT=%d' % (
            len(
                source.fieldOutputRequests)))
    print(
        'HISTORY_OUTPUT_REQUEST_COUNT=%d' % (
            len(
                source.historyOutputRequests)))
    print(
        'STAGE1_BRANCH_SOURCE_INVENTORY_END')


def create_empty_target_model(
        target_name,
        branch):

    set_context(
        'CREATE_EMPTY_TARGET_MODEL',
        branch,
        'mdb.models',
        target_name,
        'NONE')

    target = mdb.Model(
        name=target_name,
        description=(
            MODEL_DESCRIPTION_SENTINEL),
        modelType=STANDARD_EXPLICIT)

    CREATED_TARGET_MODELS.append(
        target_name)

    return target


def build_branch(
        branch,
        source_name,
        target_name):

    source = mdb.models[
        source_name]

    print(
        'STAGE1_BRANCH_BUILD_BEGIN')
    print(
        'BRANCH=%s' % (
            branch))
    print(
        'SOURCE_MODEL=%s' % (
            source_name))
    print(
        'TARGET_MODEL=%s' % (
            target_name))

    print_branch_source_inventory(
        branch,
        source)

    source_signature = (
        model_contract_signature(
            source,
            branch,
            'SOURCE'))

    target = create_empty_target_model(
        target_name,
        branch)

    copy_sketches(
        source,
        target,
        branch)
    copy_profiles(
        source,
        target,
        branch)
    copy_materials(
        source,
        target,
        branch)
    copy_sections(
        source,
        target,
        branch)
    copy_parts(
        source,
        target,
        branch)
    copy_assembly_instances(
        source,
        target,
        branch)
    copy_assembly_reference_points(
        source,
        target,
        branch)
    copy_assembly_sets(
        source,
        target,
        branch)
    copy_assembly_surfaces(
        source,
        target,
        branch)
    copy_amplitudes(
        source,
        target,
        branch)
    copy_steps(
        source,
        target,
        branch)
    copy_interaction_properties(
        source,
        target,
        branch)
    copy_constraints(
        source,
        target,
        branch)
    copy_interactions(
        source,
        target,
        branch)
    copy_boundary_conditions(
        source,
        target,
        branch)
    copy_loads(
        source,
        target,
        branch)
    copy_field_output_requests(
        source,
        target,
        branch)
    copy_history_output_requests(
        source,
        target,
        branch)

    set_context(
        'INTERNAL_BRANCH_POSTCONDITION',
        branch,
        'model',
        target_name,
        'NONE')

    target_signature = (
        model_contract_signature(
            target,
            branch,
            'TARGET'))
    signature_match = (
        target_signature ==
        source_signature)
    description_match = (
        str(
            target.description) ==
        MODEL_DESCRIPTION_SENTINEL)

    print(
        'TARGET_DESCRIPTION_MATCH=%s' % (
            yes_no(
                description_match)))
    print(
        'SOURCE_TARGET_CONTRACT_SIGNATURE_MATCH=%s' % (
            yes_no(
                signature_match)))
    print(
        'T120_USED_AS_T360_TEMPLATE=NO')
    print(
        'T360_USED_AS_T120_TEMPLATE=NO')
    print(
        'MODEL_LEVEL_OBJECTTOCOPY_USED=NO')
    print(
        'MODEL_FROM_INPUT_FILE_USED=NO')
    print(
        'KEYWORDBLOCK_SYNCH_VERSIONS_USED=NO')

    branch_pass = (
        description_match and
        signature_match)

    print(
        '%s_INTERNAL_POSTCONDITION=%s' % (
            branch,
            'PASS'
            if branch_pass
            else
            'FAIL'))
    print(
        'STAGE1_BRANCH_BUILD_END')

    if not branch_pass:
        raise Stage1NativeRebuildError(
            'BRANCH_INTERNAL_POSTCONDITION_FAILED')

    return True


def rollback_created_targets():
    print(
        'STAGE1_BUILD_ROLLBACK_BEGIN')
    rollback_pass = True

    index = (
        len(
            CREATED_TARGET_MODELS) -
        1)

    while index >= 0:
        name = (
            CREATED_TARGET_MODELS[
                index])
        present = (
            name in
            mdb.models.keys())
        sentinel_match = False

        if present:
            sentinel_match = (
                str(
                    mdb.models[
                        name].description) ==
                MODEL_DESCRIPTION_SENTINEL)

        print(
            'ROLLBACK_TARGET=%s|PRESENT=%s|'
            'SENTINEL_MATCH=%s' % (
                name,
                yes_no(
                    present),
                yes_no(
                    sentinel_match)))

        if present and sentinel_match:
            set_context(
                'ROLLBACK_DELETE_CURRENT_RUN_TARGET',
                'GLOBAL',
                'mdb.models',
                name,
                'NONE')
            del mdb.models[
                name]

            for branch, source_name, target_name in (
                    BUILD_SEQUENCE):

                if (
                        target_name ==
                        name and
                        branch in
                        CREATED_REFERENCE_POINT_RECORDS):

                    del CREATED_REFERENCE_POINT_RECORDS[
                        branch]

            print(
                'ROLLBACK_TARGET=%s|DELETED=YES' % (
                    name))
        elif present:
            rollback_pass = False
            print(
                'ROLLBACK_TARGET=%s|DELETED=NO|'
                'REASON=SENTINEL_MISMATCH' % (
                    name))
        else:
            print(
                'ROLLBACK_TARGET=%s|DELETED=NO|'
                'REASON=ALREADY_ABSENT' % (
                    name))

        index -= 1

    all_absent = True

    for name in CREATED_TARGET_MODELS:
        if name in mdb.models.keys():
            all_absent = False

    rollback_pass = (
        rollback_pass and
        all_absent)

    print(
        'ROLLBACK_CREATED_TARGETS_ABSENT=%s' % (
            yes_no(
                all_absent)))
    print(
        'STAGE1_BUILD_ROLLBACK=%s' % (
            'PASS'
            if rollback_pass
            else
            'FAIL'))
    print(
        'STAGE1_BUILD_ROLLBACK_END')

    return rollback_pass


def print_header():
    print(
        'STAGE1_NATIVE_OBJECT_REBUILD_SCRIPT_BEGIN')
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
        'PREVIOUS_GATE=STAGE1_BUILD_PREFLIGHT_PASS')
    print(
        'STAGE1_BUILD_PREFLIGHT_PASS=True')
    print(
        'STAGE1_BUILD_SCRIPT_GENERATION_AUTHORIZED=YES')
    print(
        'STAGE1_BUILD_SCRIPT_RUN_AUTHORIZED=YES')
    print(
        'MODEL_CREATION_AUTHORIZED=YES')
    print(
        'AUTHORIZED_TARGET_MODEL_COUNT=2')
    print(
        'AUTHORIZED_TARGET_MODEL_1=%s' % (
            T120_TARGET_MODEL))
    print(
        'AUTHORIZED_TARGET_MODEL_2=%s' % (
            T360_TARGET_MODEL))
    print(
        'MODEL_LEVEL_COPY_AUTHORIZED=NO')
    print(
        'REFERENCE_POINT_COORDINATE_SOURCE='
        'LOCKED_NATIVE_CANONICAL_INPUT_ASSEMBLY_NODE_NSET')
    print(
        'REFERENCE_POINT_DIRECT_MEMBER_ACCESS_ALLOWED=NO')
    print(
        'REFERENCE_POINT_POINT_ATTRIBUTE_ALLOWED=NO')
    print(
        'SET_REFERENCEPOINTS_MEMBER_ACCESS_ALLOWED=NO')
    print(
        'CANONICAL_INPUT_USAGE_SCOPE='
        'REFERENCE_POINT_COORDINATE_CLOSURE_ONLY')
    print(
        'COMPONENT_COPY_CONSTRUCTORS_AUTHORIZED=YES')
    print(
        'JOB_CREATION_AUTHORIZED=NO')
    print(
        'INPUT_FILE_WRITE_AUTHORIZED=NO')
    print(
        'JOB_SUBMISSION_AUTHORIZED=NO')
    print(
        'MDB_SAVE_AUTHORIZED=NO')
    print(
        'KEYWORDBLOCK_SYNCH_AUTHORIZED=NO')
    print(
        'FILE_WRITE_AUTHORIZED=NO')
    print(
        'ROLLBACK_MODEL_DELETE_AUTHORIZED='
        'CURRENT_RUN_EXACT_SENTINEL_TARGETS_ONLY')
    print(
        'STAGE1_FINAL_PASS=False')


def print_failure():
    print(
        'STAGE1_NATIVE_OBJECT_REBUILD_SCRIPT_FAILED')
    print(
        'FAILED_STAGE=%s' % (
            CURRENT_STAGE))
    print(
        'FAILED_BRANCH=%s' % (
            CURRENT_BRANCH))
    print(
        'FAILED_REPOSITORY=%s' % (
            CURRENT_REPOSITORY))
    print(
        'FAILED_KEY=%s' % (
            CURRENT_KEY))
    print(
        'FAILED_PATH=%s' % (
            CURRENT_PATH))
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
        validate_locked_source_chain()
        validate_native_keywordblocks()
        validate_native_inventory()
        validate_reference_point_source_contracts()

        before_snapshot = (
            capture_protected_snapshot())

        for (
                branch,
                source_name,
                target_name) in (
                    BUILD_SEQUENCE):

            build_branch(
                branch,
                source_name,
                target_name)

        after_snapshot = (
            capture_protected_snapshot())
        protected_pass = (
            compare_protected_snapshots(
                before_snapshot,
                after_snapshot))

        if not protected_pass:
            raise Stage1NativeRebuildError(
                'PROTECTED_INVARIANTS_FAILED')

        target_presence_pass = True

        for name in TARGET_MODEL_NAMES:
            present = (
                name in
                mdb.models.keys())
            sentinel_match = False

            if present:
                sentinel_match = (
                    str(
                        mdb.models[
                            name].description) ==
                    MODEL_DESCRIPTION_SENTINEL)

            print(
                'FINAL_TARGET=%s|PRESENT=%s|'
                'SENTINEL_MATCH=%s' % (
                    name,
                    yes_no(
                        present),
                    yes_no(
                        sentinel_match)))

            if not (
                    present and
                    sentinel_match):

                target_presence_pass = False

        if not target_presence_pass:
            raise Stage1NativeRebuildError(
                'FINAL_TARGET_PRESENCE_CONTRACT_FAILED')

        print(
            'STAGE1_NATIVE_OBJECT_REBUILD_'
            'SCRIPT_COMPLETED_SUCCESSFULLY')
        print(
            'STAGE1_TARGET_MODELS_CREATED=YES')
        print(
            'T120_INTERNAL_POSTCONDITION=PASS')
        print(
            'T360_INTERNAL_POSTCONDITION=PASS')
        print(
            'SOURCE_MODELS_UNCHANGED=YES')
        print(
            'REFERENCE_POINT_SOURCE_CONTRACT=PASS')
        print(
            'REFERENCE_POINT_TARGET_CONTRACT=PASS')
        print(
            'REFERENCE_POINT_COORDINATE_SOURCE='
            'LOCKED_NATIVE_CANONICAL_INPUT_ASSEMBLY_NODE_NSET')
        print(
            'REFERENCE_POINT_POINT_ATTRIBUTE_ACCESSED=NO')
        print(
            'JOB_NAMES_UNCHANGED=YES')
        print(
            'LOCKED_FILES_UNCHANGED=YES')
        print(
            'RESERVED_OUTPUTS_UNCHANGED=YES')
        print(
            'MDB_SAVE_ATTEMPTED=NO')
        print(
            'JOB_CREATION_ATTEMPTED=NO')
        print(
            'INPUT_FILE_WRITE_ATTEMPTED=NO')
        print(
            'JOB_SUBMISSION_ATTEMPTED=NO')
        print(
            'KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
        print(
            'STAGE1_POSTBUILD_AUDIT_GENERATION_AUTHORIZED=YES')
        print(
            'STAGE1_POSTBUILD_AUDIT_RUN_AUTHORIZED=NO')
        print(
            'STAGE1_FINAL_PASS=False')
        print(
            'STAGE1_BUILD_AUTHORIZED_NOW=False')
        print(
            'NEXT_STEP=GENERATE_STAGE1_'
            'POSTBUILD_READ_ONLY_AUDIT')
        print(
            'STAGE1_NATIVE_OBJECT_REBUILD_SCRIPT_END')
        print(
            'SCRIPT_END=NORMAL')

    except Exception:
        print_failure()

        rollback_pass = (
            rollback_created_targets())

        protected_pass = False

        if before_snapshot is not None:
            try:
                after_failure = (
                    capture_protected_snapshot())
                protected_pass = (
                    compare_protected_snapshots(
                        before_snapshot,
                        after_failure))
            except Exception:
                protected_pass = False

        print(
            'ROLLBACK_AFTER_FAILURE=%s' % (
                'PASS'
                if rollback_pass
                else
                'FAIL'))
        print(
            'PROTECTED_INVARIANTS_AFTER_FAILURE=%s' % (
                'PASS'
                if protected_pass
                else
                'NOT_PROVEN'))
        print(
            'STAGE1_BUILD_RESULT=FAILED_SAFE')
        print(
            'STAGE1_POSTBUILD_AUDIT_GENERATION_AUTHORIZED=NO')
        print(
            'STAGE1_POSTBUILD_AUDIT_RUN_AUTHORIZED=NO')
        print(
            'STAGE1_FINAL_PASS=False')
        print(
            'STAGE1_BUILD_AUTHORIZED_NOW=False')

        if (
                rollback_pass and
                protected_pass):

            print(
                'SCRIPT_END=NORMAL_AFTER_'
                'FAILED_SAFE_ROLLBACK')
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_'
                'WITH_PARTIAL_SAFETY_EVALUATION')


main()

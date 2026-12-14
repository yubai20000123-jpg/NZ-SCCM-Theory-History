# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import pickletools
import re
import traceback


SCRIPT_NAME = (
    'UCFT_STAGE1_BUILD_ROUTE_AND_'
    'TRANSACTION_PREFLIGHT.py')
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1_BUILD_PREFLIGHT_R1_'
    'EMPTY_MODEL_NATIVE_OBJECT_RECONSTRUCTION')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')
SECONDARY_SCAN_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test\new temp')

T120_SOURCE_MODEL = (
    'Buckle-Test-T120-0707')
T360_SOURCE_MODEL = (
    'Buckle-Test-T120-360-0707')

T120_TARGET_MODEL = (
    'UCFT_T120_NATIVE_REBUILD_STAGE1')
T360_TARGET_MODEL = (
    'UCFT_T360_NATIVE_REBUILD_STAGE1')

T120_TARGET_JOB = (
    'Job_UCFT_T120_NATIVE_REBUILD_STAGE1')
T360_TARGET_JOB = (
    'Job_UCFT_T360_NATIVE_REBUILD_STAGE1')

TARGET_MODEL_NAMES = (
    T120_TARGET_MODEL,
    T360_TARGET_MODEL,
)
TARGET_JOB_NAMES = (
    T120_TARGET_JOB,
    T360_TARGET_JOB,
)

TEMPORARY_EXPORT_JOB_NAMES = (
    'UCFT_T120_NATIVE_CANONICAL_EXPORT',
    'UCFT_T360_NATIVE_CANONICAL_EXPORT',
)

FINAL_FREEZE_TEXT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE_FINAL.txt')
EXPECTED_FINAL_FREEZE_TEXT_SIZE = 5237
EXPECTED_FINAL_FREEZE_TEXT_SHA256 = (
    '4b5316620fc44c64c9b7771200b786ab'
    '602136fae0a23f943b8f29a7ccd25e5b')

FINAL_FREEZE_PICKLE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE_FINAL.pkl')
EXPECTED_FINAL_FREEZE_PICKLE_SIZE = 37530
EXPECTED_FINAL_FREEZE_PICKLE_SHA256 = (
    '949879756a8f41536188cb0d26d54882'
    '6f10e5bed116292ed38207fc6163d241')

STAGE1_READINESS_PREFLIGHT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_READINESS_AND_TARGET_'
    r'NAMESPACE_PREFLIGHT.py')
EXPECTED_STAGE1_READINESS_PREFLIGHT_SIZE = 41272
EXPECTED_STAGE1_READINESS_PREFLIGHT_SHA256 = (
    'b3dd9206ed6edcf1e1c7aeb1865ef474'
    '8dabe34109f48e5c54fc55904a54b9c7')

NAMESPACE_LOCK_WRITER_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_TARGET_NAMESPACE_'
    r'LOCK_WRITER.py')
EXPECTED_NAMESPACE_LOCK_WRITER_SIZE = 46304
EXPECTED_NAMESPACE_LOCK_WRITER_SHA256 = (
    'fd2a52fcd39f1b2262a1d9b31575820'
    'd168d51c0a21f2c06647d67a13e12a48e')

NAMESPACE_LOCK_TEXT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_TARGET_NAMESPACE_LOCK.txt')
EXPECTED_NAMESPACE_LOCK_TEXT_SIZE = 2504
EXPECTED_NAMESPACE_LOCK_TEXT_SHA256 = (
    '0af7a2f9b3d93515d9d0c4a079ce9d12'
    'c453b074a8477ce8091d31a9f57dfb20')

NAMESPACE_LOCK_PICKLE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_TARGET_NAMESPACE_LOCK.pkl')
EXPECTED_NAMESPACE_LOCK_PICKLE_SIZE = 5768
EXPECTED_NAMESPACE_LOCK_PICKLE_SHA256 = (
    'a44a0ab7173f7ce241262d184d6b1b69'
    'c1cd2485faaabc956ebf71469fb6c70a')

NAMESPACE_LOCK_TEXT_TEMP_PATH = (
    NAMESPACE_LOCK_TEXT_PATH + '.tmp')
NAMESPACE_LOCK_PICKLE_TEMP_PATH = (
    NAMESPACE_LOCK_PICKLE_PATH + '.tmp')

MODULE_1_CURRENT_SCRIPT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_CONTACT_GEOMETRY_AUDIT.py')
EXPECTED_MODULE_1_CURRENT_SCRIPT_SIZE = 41407
EXPECTED_MODULE_1_CURRENT_SCRIPT_SHA256 = (
    '630d72b2af5bf117b5e0b7771ae48805'
    '9c1675ebc2bde87da2f692080268609c')

HISTORICAL_MODULE_1_LOCKED_SCRIPT_SIZE = 35582
HISTORICAL_MODULE_1_LOCKED_SCRIPT_SHA256 = (
    '5d3570d478ab597852b2b34932c7bf8a'
    '2a8351e838deb33b3bb5f22c7e3941a8')

MODULE_1_REQUIRED_MARKERS = (
    'MODULE_1_COMPLETED_SUCCESSFULLY',
    'MODULE_SCOPE=BASE_INVENTORY_ONLY',
    'SECTION_ASSIGNMENT_REGION_RUNTIME_CONTRACT',
    'SECTION_ASSIGNMENT_REGION_SIGNATURE_ID',
    'RS001',
    'READ_ONLY_INVARIANTS',
    'MODULE_1_END',
    'SCRIPT_END=NORMAL',
)

MODULE_1_REQUIRED_MODEL_NAMES = (
    'Buckle-Test-T120-0707',
    'Buckle-Test-T120-360-0707',
    'UCFT_T120_GS_EXPLICIT',
    'UCFT_T360_GS_EXPLICIT',
)

MODULE_1_REQUIRED_REGION_MARKERS = (
    'REGION_SIGNATURE_ID',
    'REGION_SIGNATURE_TEXT',
    'REGION_EXPECTED_OUTER_MODULE',
    'REGION_EXPECTED_OUTER_NAME',
    'REGION_EXPECTED_ITEM_TYPES',
    '__builtin__.tuple[5](str,str,int,int,int)',
    'type_descriptor',
    'format_region_item_types',
    'inspect_region_runtime_structure',
    'validate_section_assignment_region_signature',
    'len(region)',
)

MODULE_1_PROHIBITED_PATTERNS = (
    (
        'MDB_SAVE',
        r'\bmdb\s*\.\s*save\s*\(',
    ),
    (
        'MDB_SAVE_AS',
        r'\bmdb\s*\.\s*saveAs\s*\(',
    ),
    (
        'MDB_MODEL_CREATE',
        r'\bmdb\s*\.\s*Model\s*\(',
    ),
    (
        'MODEL_FROM_INPUT_FILE',
        r'\bmdb\s*\.\s*ModelFromInputFile\s*\(',
    ),
    (
        'MODEL_FROM_ODB_FILE',
        r'\bmdb\s*\.\s*ModelFromOdbFile\s*\(',
    ),
    (
        'OPEN_AUX_MDB',
        r'\bmdb\s*\.\s*openAuxMdb\s*\(',
    ),
    (
        'COPY_AUX_MODEL',
        r'\bmdb\s*\.\s*copyAuxMdbModel\s*\(',
    ),
    (
        'DELETE_MODEL',
        r'\bdel\s+mdb\s*\.\s*models\s*\[',
    ),
    (
        'DELETE_JOB',
        r'\bdel\s+mdb\s*\.\s*jobs\s*\[',
    ),
    (
        'JOB_CREATE',
        r'\bmdb\s*\.\s*Job\s*\(',
    ),
    (
        'WRITE_INPUT',
        r'\.\s*writeInput\s*\(',
    ),
    (
        'SUBMIT_JOB',
        r'\.\s*submit\s*\(',
    ),
    (
        'KEYWORDBLOCK_REPLACE',
        r'\.\s*keywordBlock\s*\.\s*replace\s*\(',
    ),
    (
        'KEYWORDBLOCK_INSERT',
        r'\.\s*keywordBlock\s*\.\s*insert\s*\(',
    ),
    (
        'KEYWORDBLOCK_SYNCH',
        r'\.\s*keywordBlock\s*\.\s*synchVersions\s*\(',
    ),
    (
        'PART_CREATE',
        r'\.\s*Part\s*\(',
    ),
    (
        'INSTANCE_CREATE',
        r'\.\s*Instance\s*\(',
    ),
    (
        'SET_CREATE',
        r'\.\s*Set\s*\(',
    ),
    (
        'SURFACE_CREATE',
        r'\.\s*Surface\s*\(',
    ),
    (
        'SECTION_ASSIGNMENT_CREATE',
        r'\.\s*SectionAssignment\s*\(',
    ),
    (
        'SET_VALUES',
        r'\.\s*setValues\s*\(',
    ),
    (
        'SUPPRESS',
        r'\.\s*suppress\s*\(',
    ),
    (
        'RESUME',
        r'\.\s*resume\s*\(',
    ),
    (
        'GENERATE_MESH',
        r'\.\s*generateMesh\s*\(',
    ),
    (
        'OS_CHDIR',
        r'\bos\s*\.\s*chdir\s*\(',
    ),
    (
        'FILE_WRITE_MODE',
        r'\bopen\s*\([^,\n]+,\s*[\'"]'
        r'[wax+]',
    ),
    (
        'GETATTR',
        r'\bgetattr\s*\(',
    ),
    (
        'HASATTR',
        r'\bhasattr\s*\(',
    ),
    (
        'DIR',
        r'\bdir\s*\(',
    ),
    (
        'VARS',
        r'\bvars\s*\(',
    ),
    (
        'INSPECT',
        r'\binspect\b',
    ),
    (
        'DICT_DUNDER',
        r'__dict__',
    ),
)

MODULE_2_SCRIPT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_GEOMETRY_PARTITION_INSTANCE_STATE_AUDIT.py')
EXPECTED_MODULE_2_SCRIPT_SIZE = 77724
EXPECTED_MODULE_2_SCRIPT_SHA256 = (
    '3a9c874c72b13554645daea26e663a7c'
    '8c9ef825a47a51c33d5860104f818398')

MODULE_3_SCRIPT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_PARAMETER_GEOMETRY_TOPOLOGY_'
    r'CONTRACT_AUDIT_REV2.py')
EXPECTED_MODULE_3_SCRIPT_SIZE = 104686
EXPECTED_MODULE_3_SCRIPT_SHA256 = (
    'c47f2073d7ffc2005cf44d5d8db50fd9'
    '99fc6e79c1ed4bc7d6516d44e6c90a6a')

MODULE_4_SCRIPT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_SHELL_SECTION_NORMAL_OFFSET_'
    r'AND_MESH_CONTRACT_AUDIT.py')
EXPECTED_MODULE_4_SCRIPT_SIZE = 116388
EXPECTED_MODULE_4_SCRIPT_SHA256 = (
    'deb82a0cc01490e09fcdeabba2f5c283f'
    'fec76719e00626d8242751b8e2576db')

MODULE_5_SCRIPT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_MATERIAL_SECTION_AND_'
    r'CONSTITUTIVE_CONTRACT_AUDIT.py')
EXPECTED_MODULE_5_SCRIPT_SIZE = 112535
EXPECTED_MODULE_5_SCRIPT_SHA256 = (
    '1b8a2042d1dcec769da09b2a29249ae4'
    '88482c57ece9c6946a851cfd58aabbcf')

MODULE_6_SCRIPT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
    r'LOAD_OUTPUT_CONTRACT_AUDIT.py')
EXPECTED_MODULE_6_SCRIPT_SIZE = 151717
EXPECTED_MODULE_6_SCRIPT_SHA256 = (
    '348149a8f4ad33326b2050eae1f644fb'
    '3bfa507f606a5f99bb5d57d22447c539')

T120_NATIVE_CANONICAL_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp')
EXPECTED_T120_NATIVE_CANONICAL_SIZE = 2520741
EXPECTED_T120_NATIVE_CANONICAL_SHA256 = (
    '38a6c82fce9fce7d85134bafe9595bb4'
    '164527eddba452990fd7207de850c173')

T360_NATIVE_CANONICAL_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp')
EXPECTED_T360_NATIVE_CANONICAL_SIZE = 2114793
EXPECTED_T360_NATIVE_CANONICAL_SHA256 = (
    'bf5c21d85c52ee5c67d926ea9b144f7'
    '263c34191b03aa8daf064258e8014f8d1')

LOCKED_FILE_SPECS = (
    (
        'FINAL_SOURCE_FREEZE_TEXT',
        FINAL_FREEZE_TEXT_PATH,
        EXPECTED_FINAL_FREEZE_TEXT_SIZE,
        EXPECTED_FINAL_FREEZE_TEXT_SHA256,
    ),
    (
        'FINAL_SOURCE_FREEZE_PICKLE',
        FINAL_FREEZE_PICKLE_PATH,
        EXPECTED_FINAL_FREEZE_PICKLE_SIZE,
        EXPECTED_FINAL_FREEZE_PICKLE_SHA256,
    ),
    (
        'STAGE1_READINESS_PREFLIGHT',
        STAGE1_READINESS_PREFLIGHT_PATH,
        EXPECTED_STAGE1_READINESS_PREFLIGHT_SIZE,
        EXPECTED_STAGE1_READINESS_PREFLIGHT_SHA256,
    ),
    (
        'STAGE1_NAMESPACE_LOCK_WRITER',
        NAMESPACE_LOCK_WRITER_PATH,
        EXPECTED_NAMESPACE_LOCK_WRITER_SIZE,
        EXPECTED_NAMESPACE_LOCK_WRITER_SHA256,
    ),
    (
        'STAGE1_NAMESPACE_LOCK_TEXT',
        NAMESPACE_LOCK_TEXT_PATH,
        EXPECTED_NAMESPACE_LOCK_TEXT_SIZE,
        EXPECTED_NAMESPACE_LOCK_TEXT_SHA256,
    ),
    (
        'STAGE1_NAMESPACE_LOCK_PICKLE',
        NAMESPACE_LOCK_PICKLE_PATH,
        EXPECTED_NAMESPACE_LOCK_PICKLE_SIZE,
        EXPECTED_NAMESPACE_LOCK_PICKLE_SHA256,
    ),
    (
        'MODULE_1_CURRENT_SEMANTIC_EVIDENCE_SCRIPT',
        MODULE_1_CURRENT_SCRIPT_PATH,
        EXPECTED_MODULE_1_CURRENT_SCRIPT_SIZE,
        EXPECTED_MODULE_1_CURRENT_SCRIPT_SHA256,
    ),
    (
        'MODULE_2_FINAL_SCRIPT',
        MODULE_2_SCRIPT_PATH,
        EXPECTED_MODULE_2_SCRIPT_SIZE,
        EXPECTED_MODULE_2_SCRIPT_SHA256,
    ),
    (
        'MODULE_3_FINAL_SCRIPT',
        MODULE_3_SCRIPT_PATH,
        EXPECTED_MODULE_3_SCRIPT_SIZE,
        EXPECTED_MODULE_3_SCRIPT_SHA256,
    ),
    (
        'MODULE_4_FINAL_SCRIPT',
        MODULE_4_SCRIPT_PATH,
        EXPECTED_MODULE_4_SCRIPT_SIZE,
        EXPECTED_MODULE_4_SCRIPT_SHA256,
    ),
    (
        'MODULE_5_FINAL_SCRIPT',
        MODULE_5_SCRIPT_PATH,
        EXPECTED_MODULE_5_SCRIPT_SIZE,
        EXPECTED_MODULE_5_SCRIPT_SHA256,
    ),
    (
        'MODULE_6_FINAL_SCRIPT',
        MODULE_6_SCRIPT_PATH,
        EXPECTED_MODULE_6_SCRIPT_SIZE,
        EXPECTED_MODULE_6_SCRIPT_SHA256,
    ),
    (
        'T120_NATIVE_CANONICAL_INPUT',
        T120_NATIVE_CANONICAL_PATH,
        EXPECTED_T120_NATIVE_CANONICAL_SIZE,
        EXPECTED_T120_NATIVE_CANONICAL_SHA256,
    ),
    (
        'T360_NATIVE_CANONICAL_INPUT',
        T360_NATIVE_CANONICAL_PATH,
        EXPECTED_T360_NATIVE_CANONICAL_SIZE,
        EXPECTED_T360_NATIVE_CANONICAL_SHA256,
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

LOCK_REQUIRED_BOOLEAN_ASSIGNMENTS = {
    'SOURCE_FREEZE_PASS':
        True,
    'STAGE1_READINESS_NAMESPACE_INVENTORY_PASS':
        True,
    'STAGE1_TARGET_NAMESPACE_LOCK_PASS':
        True,
    'MODEL_CREATION_AUTHORIZED_NOW':
        False,
    'JOB_CREATION_AUTHORIZED_NOW':
        False,
    'ANALYSIS_OUTPUT_WRITE_AUTHORIZED_NOW':
        False,
    'STAGE1_BUILD_PREFLIGHT_GENERATION_AUTHORIZED':
        True,
    'STAGE1_BUILD_PREFLIGHT_RUN_AUTHORIZED':
        False,
    'STAGE1_READY_AFTER_MANUAL_CLEANUP':
        False,
    'STAGE1_BUILD_AUTHORIZED_NOW':
        False,
}

LOCK_REQUIRED_INTEGER_ASSIGNMENTS = {
    'BROAD_NAMESPACE_CONFLICT_COUNT':
        0,
    'EXACT_TARGET_CONFLICT_COUNT':
        0,
}

LOCK_REQUIRED_NAME_VALUES = {
    'T120_SOURCE_MODEL':
        T120_SOURCE_MODEL,
    'T120_STAGE1_MODEL':
        T120_TARGET_MODEL,
    'T120_STAGE1_JOB':
        T120_TARGET_JOB,
    'T360_SOURCE_MODEL':
        T360_SOURCE_MODEL,
    'T360_STAGE1_MODEL':
        T360_TARGET_MODEL,
    'T360_STAGE1_JOB':
        T360_TARGET_JOB,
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

STAGE1_BUILD_ROUTE = (
    'EMPTY_MODEL_NATIVE_OBJECT_RECONSTRUCTION')
STAGE1_BRANCH_BUILDER_PATTERN = (
    'ONE_GENERIC_BUILDER_TWO_INDEPENDENT_SOURCE_RECORDS')
STAGE1_BUILD_SEQUENCE = (
    'T120_THEN_T360')
STAGE1_MODEL_DESCRIPTION_SENTINEL = (
    'UCFT_STAGE1_NATIVE_REBUILD_'
    'CONTROLLED_BUILD_R1')

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_PATH = 'NONE'
CURRENT_DETAIL = 'NONE'


class Stage1BuildPreflightError(Exception):
    pass


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def set_context(
        stage,
        path,
        detail):

    global CURRENT_STAGE
    global CURRENT_PATH
    global CURRENT_DETAIL

    CURRENT_STAGE = stage
    CURRENT_PATH = path
    CURRENT_DETAIL = detail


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


def value_bytes(value):
    if isinstance(value, bytes):
        return value

    return value.encode(
        'utf-8')


def sha256_bytes(data):
    return hashlib.sha256(
        data).hexdigest()


def read_file_bytes(path):
    set_context(
        'READ_FILE_BYTES',
        path,
        'BINARY_READ')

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
            len(data),
        'sha256':
            sha256_bytes(
                data),
    }


def decode_ascii_text(data):
    try:
        return data.decode(
            'ascii')
    except Exception:
        raise Stage1BuildPreflightError(
            'NAMESPACE_LOCK_TEXT_NOT_ASCII')


def parse_boolean_token(value):
    normalized = value.strip().upper()

    if normalized == 'TRUE':
        return True

    if normalized == 'FALSE':
        return False

    raise Stage1BuildPreflightError(
        'BOOLEAN_TOKEN_INVALID')


def parse_namespace_lock_text(text):
    boolean_pattern = re.compile(
        r'^\s*([A-Za-z_][A-Za-z0-9_]*)'
        r'\s*=\s*(True|False)\s*$')
    integer_pattern = re.compile(
        r'^\s*([A-Za-z_][A-Za-z0-9_]*)'
        r'\s*=\s*(-?[0-9]+)\s*$')
    name_pattern = re.compile(
        r'^\s*(T120_SOURCE_MODEL|T120_STAGE1_MODEL|'
        r'T120_STAGE1_JOB|T360_SOURCE_MODEL|'
        r'T360_STAGE1_MODEL|T360_STAGE1_JOB)'
        r'\s*:\s*(.*?)\s*$')
    machine_path_prefix = (
        'Machine contract path:')
    machine_size_pattern = re.compile(
        r'^\s*Machine contract bytes:\s*(\d+)\s*$')
    machine_hash_pattern = re.compile(
        r'^\s*Machine contract SHA-256:\s*'
        r'([0-9a-fA-F]{64})\s*$')

    booleans = {}
    integers = {}
    names = {}
    machine_path = 'NONE'
    machine_size = -1
    machine_hash = 'NONE'
    lines = text.splitlines()

    for line in lines:
        stripped = line.strip()
        boolean_match = (
            boolean_pattern.match(
                line))

        if boolean_match is not None:
            booleans[
                boolean_match.group(1)] = (
                    parse_boolean_token(
                        boolean_match.group(2)))

        integer_match = (
            integer_pattern.match(
                line))

        if (
                integer_match is not None and
                integer_match.group(1) not in
                booleans):

            integers[
                integer_match.group(1)] = int(
                    integer_match.group(2))

        name_match = (
            name_pattern.match(
                line))

        if name_match is not None:
            names[
                name_match.group(1)] = (
                    name_match.group(2))

        if stripped.startswith(
                machine_path_prefix):

            machine_path = (
                stripped[
                    len(
                        machine_path_prefix):].strip())

        size_match = (
            machine_size_pattern.match(
                line))

        if size_match is not None:
            machine_size = int(
                size_match.group(1))

        hash_match = (
            machine_hash_pattern.match(
                line))

        if hash_match is not None:
            machine_hash = (
                hash_match.group(1).lower())

    return {
        'booleans':
            booleans,
        'integers':
            integers,
        'names':
            names,
        'machine_path':
            machine_path,
        'machine_size':
            machine_size,
        'machine_hash':
            machine_hash,
        'line_count':
            len(lines),
    }



def literal_marker_lines(
        text,
        marker):

    records = []
    lines = text.splitlines()
    index = 0

    while index < len(lines):
        if marker in lines[index]:
            records.append(
                index + 1)

        index += 1

    return tuple(
        records)


def regex_pattern_lines(
        text,
        pattern):

    compiled = re.compile(
        pattern)
    records = []
    lines = text.splitlines()
    index = 0

    while index < len(lines):
        if compiled.search(
                lines[index]) is not None:

            records.append(
                index + 1)

        index += 1

    return tuple(
        records)


def final_freeze_has_module_pass(
        text,
        module_number):

    pattern = re.compile(
        r'^\s*MODULE_%d\s*=\s*PASS\s*$' % (
            module_number))

    for line in text.splitlines():
        if pattern.match(
                line) is not None:

            return True

    return False


def final_freeze_has_true_assignment(
        text,
        key):

    pattern = re.compile(
        r'^\s*%s\s*=\s*True\s*$' % (
            re.escape(
                key)))

    for line in text.splitlines():
        if pattern.match(
                line) is not None:

            return True

    return False


def validate_module1_runtime_and_semantic_evidence():
    set_context(
        'VALIDATE_MODULE1_RUNTIME_AND_SEMANTIC_EVIDENCE',
        MODULE_1_CURRENT_SCRIPT_PATH,
        'SOURCE_FREEZE_RUNTIME_PASS_PLUS_CURRENT_READ_ONLY_SCRIPT')

    print(
        'MODULE1_RUNTIME_AND_SEMANTIC_'
        'EVIDENCE_VALIDATION_BEGIN')

    freeze_data = read_file_bytes(
        FINAL_FREEZE_TEXT_PATH)
    freeze_text = decode_ascii_text(
        freeze_data)

    module1_pass = (
        final_freeze_has_module_pass(
            freeze_text,
            1))
    source_freeze_pass = (
        final_freeze_has_true_assignment(
            freeze_text,
            'SOURCE_FREEZE_PASS'))
    finalization_completed = (
        final_freeze_has_true_assignment(
            freeze_text,
            'SOURCE_FREEZE_FINALIZATION_COMPLETED'))

    print(
        'FINAL_FREEZE_MODULE_1_PASS_PRESENT=%s' % (
            yes_no(
                module1_pass)))
    print(
        'FINAL_FREEZE_SOURCE_FREEZE_PASS_TRUE=%s' % (
            yes_no(
                source_freeze_pass)))
    print(
        'FINAL_FREEZE_FINALIZATION_COMPLETED_TRUE=%s' % (
            yes_no(
                finalization_completed)))

    script_data = read_file_bytes(
        MODULE_1_CURRENT_SCRIPT_PATH)
    script_text = decode_ascii_text(
        script_data)

    raw_compile_pass = True
    raw_compile_detail = 'NONE'

    try:
        compile(
            script_data,
            MODULE_1_CURRENT_SCRIPT_PATH,
            'exec')
    except Exception:
        raw_compile_pass = False
        raw_compile_detail = (
            traceback.format_exc())

    print(
        'MODULE1_CURRENT_RAW_BYTE_COMPILE=%s' % (
            'PASS'
            if raw_compile_pass
            else
            'FAIL'))

    if not raw_compile_pass:
        print(
            'MODULE1_RAW_BYTE_COMPILE_TRACEBACK_BEGIN')
        print(
            raw_compile_detail)
        print(
            'MODULE1_RAW_BYTE_COMPILE_TRACEBACK_END')

    required_marker_pass = True

    print(
        'MODULE1_CURRENT_REQUIRED_MARKERS_BEGIN')

    for marker in (
            MODULE_1_REQUIRED_MARKERS):

        lines = literal_marker_lines(
            script_text,
            marker)
        present = (
            len(lines) > 0)

        print(
            'MARKER=%s|PRESENT=%s|'
            'OCCURRENCE_COUNT=%d|LINES=%s' % (
                marker,
                yes_no(
                    present),
                len(
                    lines),
                ';'.join(
                    [
                        str(value)
                        for value in
                        lines
                    ])
                if lines
                else
                'NONE'))

        if not present:
            required_marker_pass = False

    print(
        'MODULE1_CURRENT_REQUIRED_MARKERS_CONTRACT=%s' % (
            yes_no(
                required_marker_pass)))
    print(
        'MODULE1_CURRENT_REQUIRED_MARKERS_END')

    model_name_pass = True

    print(
        'MODULE1_CURRENT_MODEL_NAMES_BEGIN')

    for marker in (
            MODULE_1_REQUIRED_MODEL_NAMES):

        lines = literal_marker_lines(
            script_text,
            marker)
        present = (
            len(lines) > 0)

        print(
            'MODEL_NAME=%s|PRESENT=%s|'
            'OCCURRENCE_COUNT=%d|LINES=%s' % (
                marker,
                yes_no(
                    present),
                len(
                    lines),
                ';'.join(
                    [
                        str(value)
                        for value in
                        lines
                    ])
                if lines
                else
                'NONE'))

        if not present:
            model_name_pass = False

    print(
        'MODULE1_CURRENT_MODEL_NAMES_CONTRACT=%s' % (
            yes_no(
                model_name_pass)))
    print(
        'MODULE1_CURRENT_MODEL_NAMES_END')

    region_marker_pass = True

    print(
        'MODULE1_CURRENT_REGION_CONTRACT_BEGIN')

    for marker in (
            MODULE_1_REQUIRED_REGION_MARKERS):

        lines = literal_marker_lines(
            script_text,
            marker)
        present = (
            len(lines) > 0)

        print(
            'REGION_MARKER=%s|PRESENT=%s|'
            'OCCURRENCE_COUNT=%d|LINES=%s' % (
                marker,
                yes_no(
                    present),
                len(
                    lines),
                ';'.join(
                    [
                        str(value)
                        for value in
                        lines
                    ])
                if lines
                else
                'NONE'))

        if not present:
            region_marker_pass = False

    print(
        'MODULE1_CURRENT_REGION_CONTRACT=%s' % (
            yes_no(
                region_marker_pass)))
    print(
        'MODULE1_CURRENT_REGION_CONTRACT_END')

    prohibited_count = 0

    print(
        'MODULE1_CURRENT_PROHIBITED_PATTERN_AUDIT_BEGIN')

    for label, pattern in (
            MODULE_1_PROHIBITED_PATTERNS):

        lines = regex_pattern_lines(
            script_text,
            pattern)
        prohibited_count += len(
            lines)

        print(
            'PATTERN=%s|OCCURRENCE_COUNT=%d|LINES=%s' % (
                label,
                len(
                    lines),
                ';'.join(
                    [
                        str(value)
                        for value in
                        lines
                    ])
                if lines
                else
                'NONE'))

    print(
        'MODULE1_CURRENT_PROHIBITED_PATTERN_TOTAL=%d' % (
            prohibited_count))
    print(
        'MODULE1_CURRENT_PROHIBITED_PATTERN_AUDIT_END')

    historical_identity_replaced = (
        EXPECTED_MODULE_1_CURRENT_SCRIPT_SIZE ==
        HISTORICAL_MODULE_1_LOCKED_SCRIPT_SIZE and
        EXPECTED_MODULE_1_CURRENT_SCRIPT_SHA256 ==
        HISTORICAL_MODULE_1_LOCKED_SCRIPT_SHA256)

    print(
        'HISTORICAL_MODULE1_LOCKED_SIZE=%d' % (
            HISTORICAL_MODULE_1_LOCKED_SCRIPT_SIZE))
    print(
        'HISTORICAL_MODULE1_LOCKED_SHA256=%s' % (
            HISTORICAL_MODULE_1_LOCKED_SCRIPT_SHA256))
    print(
        'CURRENT_MODULE1_HASH_ADOPTED_AS_HISTORICAL_LOCK=%s' % (
            yes_no(
                historical_identity_replaced)))
    print(
        'MODULE1_RUNTIME_PASS_SOURCE='
        'FINAL_SOURCE_FREEZE_EXACT_HASH_AND_SEMANTIC_MARKER')
    print(
        'MODULE1_CURRENT_SCRIPT_ROLE='
        'EXACT_HASHED_READ_ONLY_SEMANTIC_EVIDENCE')
    print(
        'MODULE1_HISTORICAL_HASH_REPLACEMENT_AUTHORIZED=NO')

    contract = (
        module1_pass and
        source_freeze_pass and
        finalization_completed and
        raw_compile_pass and
        required_marker_pass and
        model_name_pass and
        region_marker_pass and
        prohibited_count == 0 and
        not historical_identity_replaced)

    print(
        'MODULE1_RUNTIME_AND_SEMANTIC_'
        'EVIDENCE_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'MODULE1_RUNTIME_AND_SEMANTIC_'
        'EVIDENCE_VALIDATION_END')

    if not contract:
        raise Stage1BuildPreflightError(
            'MODULE1_RUNTIME_OR_SEMANTIC_'
            'EVIDENCE_CONTRACT_FAILED')

    return True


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
    keyword_block = (
        model.keywordBlock)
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
            len(blocks),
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


def scan_reserved_output_conflicts():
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


def capture_snapshot():
    locked_files = []

    for label, path, size, digest in (
            LOCKED_FILE_SPECS):

        signature = file_signature(
            path)
        locked_files.append(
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

    native_records = []

    for label in (
            'T120',
            'T360'):

        expected = (
            EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES[
                label])
        model_name = (
            expected[
                'model_name'])

        if model_name in (
                mdb.models.keys()):

            snapshot = (
                keyword_block_snapshot(
                    mdb.models[
                        model_name]))
        else:
            snapshot = (
                'MISSING')

        native_records.append(
            (
                label,
                model_name,
                snapshot,
            ))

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
        'locked_files':
            tuple(
                locked_files),
        'native_records':
            tuple(
                native_records),
        'reserved_output_conflicts':
            scan_reserved_output_conflicts(),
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
            'LOCKED_SOURCE_FILES_UNCHANGED',
            before_snapshot[
                'locked_files'] ==
            after_snapshot[
                'locked_files'],
        ),
        (
            'NATIVE_KEYWORDBLOCKS_UNCHANGED',
            before_snapshot[
                'native_records'] ==
            after_snapshot[
                'native_records'],
        ),
        (
            'RESERVED_OUTPUT_CONFLICTS_UNCHANGED',
            before_snapshot[
                'reserved_output_conflicts'] ==
            after_snapshot[
                'reserved_output_conflicts'],
        ),
    )

    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'READ_ONLY_COMPARISON_BEGIN')

    all_pass = True

    for label, result in checks:
        print('%s=%s' % (
            label,
            yes_no(
                result)))

        if not result:
            all_pass = False

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS'
        if all_pass
        else
        'FAIL'))
    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'READ_ONLY_COMPARISON_END')

    return all_pass


def validate_environment_and_target_absence():
    set_context(
        'VALIDATE_ENVIRONMENT_AND_TARGET_ABSENCE',
        'NONE',
        'CAE_CWD_SOURCES_TARGETS_JOBS_OUTPUTS')

    print(
        'STAGE1_BUILD_PREFLIGHT_'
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
    t120_source_present = (
        T120_SOURCE_MODEL in
        mdb.models.keys())
    t360_source_present = (
        T360_SOURCE_MODEL in
        mdb.models.keys())

    print('EXACT_CAE_PATH_MATCH=%s' % (
        yes_no(
            cae_match)))
    print('EXACT_WORKING_DIRECTORY_MATCH=%s' % (
        yes_no(
            cwd_match)))
    print('T120_SOURCE_MODEL_PRESENT=%s' % (
        yes_no(
            t120_source_present)))
    print('T360_SOURCE_MODEL_PRESENT=%s' % (
        yes_no(
            t360_source_present)))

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

    temporary_jobs_absent = True

    for name in TEMPORARY_EXPORT_JOB_NAMES:
        absent = (
            name not in
            mdb.jobs.keys())
        print(
            'TEMPORARY_EXPORT_JOB=%s|ABSENT=%s' % (
                name,
                yes_no(
                    absent)))

        if not absent:
            temporary_jobs_absent = False

    lock_temp_absent = (
        not os.path.exists(
            NAMESPACE_LOCK_TEXT_TEMP_PATH) and
        not os.path.exists(
            NAMESPACE_LOCK_PICKLE_TEMP_PATH))

    print(
        'NAMESPACE_LOCK_TEXT_TEMP_ABSENT=%s' % (
            yes_no(
                not os.path.exists(
                    NAMESPACE_LOCK_TEXT_TEMP_PATH))))
    print(
        'NAMESPACE_LOCK_PICKLE_TEMP_ABSENT=%s' % (
            yes_no(
                not os.path.exists(
                    NAMESPACE_LOCK_PICKLE_TEMP_PATH))))

    output_conflicts = (
        scan_reserved_output_conflicts())

    print(
        'RESERVED_ANALYSIS_OUTPUT_CONFLICT_COUNT=%d' % (
            len(
                output_conflicts)))

    for path, size, digest in output_conflicts:
        print(
            'RESERVED_ANALYSIS_OUTPUT_CONFLICT='
            '%s|SIZE=%d|SHA256=%s' % (
                path,
                size,
                digest))

    contract = (
        cae_match and
        cwd_match and
        t120_source_present and
        t360_source_present and
        target_models_absent and
        target_jobs_absent and
        temporary_jobs_absent and
        lock_temp_absent and
        len(
            output_conflicts) == 0)

    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'ENVIRONMENT_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'ENVIRONMENT_VALIDATION_END')

    if not contract:
        raise Stage1BuildPreflightError(
            'ENVIRONMENT_OR_TARGET_ABSENCE_'
            'CONTRACT_FAILED')

    return True


def validate_locked_source_chain():
    set_context(
        'VALIDATE_LOCKED_SOURCE_CHAIN',
        'NONE',
        'EXACT_SIZE_AND_SHA256')

    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'SOURCE_CHAIN_VALIDATION_BEGIN')

    all_pass = True

    for label, path, expected_size, expected_hash in (
            LOCKED_FILE_SPECS):

        set_context(
            'VALIDATE_LOCKED_SOURCE_RECORD',
            path,
            label)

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
        print('SOURCE_LABEL=%s' % (
            label))
        print('SOURCE_PATH=%s' % (
            path))
        print('SOURCE_PRESENT=%s' % (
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
        'STAGE1_BUILD_PREFLIGHT_'
        'SOURCE_CHAIN_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'SOURCE_CHAIN_VALIDATION_END')

    if not all_pass:
        set_context(
            'VALIDATE_LOCKED_SOURCE_CHAIN',
            'NONE',
            'ONE_OR_MORE_SOURCE_RECORDS_FAILED')
        raise Stage1BuildPreflightError(
            'SOURCE_CHAIN_CONTRACT_FAILED')

    return True


def validate_namespace_lock_text():
    set_context(
        'VALIDATE_NAMESPACE_LOCK_TEXT',
        NAMESPACE_LOCK_TEXT_PATH,
        'SEMANTIC_NAMES_GATES_AND_PICKLE_LINK')

    print(
        'STAGE1_NAMESPACE_LOCK_TEXT_'
        'SEMANTIC_VALIDATION_BEGIN')

    data = read_file_bytes(
        NAMESPACE_LOCK_TEXT_PATH)
    text = decode_ascii_text(
        data)
    parsed = parse_namespace_lock_text(
        text)

    boolean_contract = True
    keys = list(
        LOCK_REQUIRED_BOOLEAN_ASSIGNMENTS.keys())
    keys.sort()

    for key in keys:
        expected = (
            LOCK_REQUIRED_BOOLEAN_ASSIGNMENTS[
                key])
        present = (
            key in parsed[
                'booleans'])
        actual = (
            parsed[
                'booleans'].get(
                    key,
                    None))
        match = (
            present and
            actual == expected)

        print(
            'LOCK_BOOLEAN=%s|PRESENT=%s|'
            'ACTUAL=%s|EXPECTED=%s|MATCH=%s' % (
                key,
                yes_no(
                    present),
                str(
                    actual),
                str(
                    expected),
                yes_no(
                    match)))

        if not match:
            boolean_contract = False

    integer_contract = True
    keys = list(
        LOCK_REQUIRED_INTEGER_ASSIGNMENTS.keys())
    keys.sort()

    for key in keys:
        expected = (
            LOCK_REQUIRED_INTEGER_ASSIGNMENTS[
                key])
        present = (
            key in parsed[
                'integers'])
        actual = (
            parsed[
                'integers'].get(
                    key,
                    None))
        match = (
            present and
            actual == expected)

        print(
            'LOCK_INTEGER=%s|PRESENT=%s|'
            'ACTUAL=%s|EXPECTED=%s|MATCH=%s' % (
                key,
                yes_no(
                    present),
                str(
                    actual),
                str(
                    expected),
                yes_no(
                    match)))

        if not match:
            integer_contract = False

    name_contract = True
    keys = list(
        LOCK_REQUIRED_NAME_VALUES.keys())
    keys.sort()

    for key in keys:
        expected = (
            LOCK_REQUIRED_NAME_VALUES[
                key])
        present = (
            key in parsed[
                'names'])
        actual = (
            parsed[
                'names'].get(
                    key,
                    'NONE'))
        match = (
            present and
            actual == expected)

        print(
            'LOCK_NAME=%s|PRESENT=%s|'
            'ACTUAL=%s|EXPECTED=%s|MATCH=%s' % (
                key,
                yes_no(
                    present),
                actual,
                expected,
                yes_no(
                    match)))

        if not match:
            name_contract = False

    pickle_path_match = (
        normalize_path(
            parsed[
                'machine_path']) ==
        normalize_path(
            NAMESPACE_LOCK_PICKLE_PATH))
    pickle_size_match = (
        parsed[
            'machine_size'] ==
        EXPECTED_NAMESPACE_LOCK_PICKLE_SIZE)
    pickle_hash_match = (
        parsed[
            'machine_hash'] ==
        EXPECTED_NAMESPACE_LOCK_PICKLE_SHA256)

    print('LOCK_TEXT_LINE_COUNT=%d' % (
        parsed[
            'line_count']))
    print('LOCK_REPORTED_PICKLE_PATH=%s' % (
        parsed[
            'machine_path']))
    print('LOCK_REPORTED_PICKLE_PATH_MATCH=%s' % (
        yes_no(
            pickle_path_match)))
    print('LOCK_REPORTED_PICKLE_SIZE=%d' % (
        parsed[
            'machine_size']))
    print('LOCK_REPORTED_PICKLE_SIZE_MATCH=%s' % (
        yes_no(
            pickle_size_match)))
    print('LOCK_REPORTED_PICKLE_SHA256=%s' % (
        parsed[
            'machine_hash']))
    print('LOCK_REPORTED_PICKLE_SHA256_MATCH=%s' % (
        yes_no(
            pickle_hash_match)))

    contract = (
        boolean_contract and
        integer_contract and
        name_contract and
        pickle_path_match and
        pickle_size_match and
        pickle_hash_match)

    print(
        'STAGE1_NAMESPACE_LOCK_TEXT_'
        'SEMANTIC_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'STAGE1_NAMESPACE_LOCK_TEXT_'
        'SEMANTIC_VALIDATION_END')

    if not contract:
        raise Stage1BuildPreflightError(
            'NAMESPACE_LOCK_TEXT_SEMANTIC_'
            'CONTRACT_FAILED')

    return True


def validate_namespace_lock_pickle():
    set_context(
        'VALIDATE_NAMESPACE_LOCK_PICKLE',
        NAMESPACE_LOCK_PICKLE_PATH,
        'OPAQUE_OPCODE_PARSE')

    print(
        'STAGE1_NAMESPACE_LOCK_PICKLE_'
        'VALIDATION_BEGIN')

    data = read_file_bytes(
        NAMESPACE_LOCK_PICKLE_PATH)
    opcode_count = 0
    stop_count = 0
    constructor_count = 0

    for opcode, argument, position in (
            pickletools.genops(
                data)):

        opcode_count += 1

        if opcode.name == 'STOP':
            stop_count += 1

        if opcode.name in (
                'GLOBAL',
                'STACK_GLOBAL',
                'REDUCE',
                'BUILD',
                'OBJ',
                'INST',
                'NEWOBJ',
                'NEWOBJ_EX'):

            constructor_count += 1

    contract = (
        opcode_count > 0 and
        stop_count == 1 and
        constructor_count == 0)

    print('LOCK_PICKLE_OPCODE_COUNT=%d' % (
        opcode_count))
    print('LOCK_PICKLE_STOP_COUNT=%d' % (
        stop_count))
    print(
        'LOCK_PICKLE_CONSTRUCTOR_OPCODE_COUNT=%d' % (
            constructor_count))
    print('LOCK_PICKLE_OPCODE_CONTRACT=%s' % (
        yes_no(
            contract)))
    print('PICKLE_DESERIALIZATION_ATTEMPTED=NO')
    print('PICKLE_SEMANTIC_OBJECT_CONSTRUCTION=NO')
    print(
        'STAGE1_NAMESPACE_LOCK_PICKLE_'
        'VALIDATION_END')

    if not contract:
        raise Stage1BuildPreflightError(
            'NAMESPACE_LOCK_PICKLE_'
            'CONTRACT_FAILED')

    return True


def validate_native_keywordblocks():
    set_context(
        'VALIDATE_NATIVE_KEYWORDBLOCKS',
        'NONE',
        'FIXED_SOURCE_FREEZE_BASELINES')

    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'NATIVE_KEYWORDBLOCK_VALIDATION_BEGIN')

    all_pass = True

    for label in (
            'T120',
            'T360'):

        expected = (
            EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES[
                label])
        actual = keyword_block_snapshot(
            mdb.models[
                expected[
                    'model_name']])

        edited_match = (
            actual[
                'edited'] ==
            expected[
                'edited'])
        synch_match = (
            abs(
                actual[
                    'last_synch_count'] -
                expected[
                    'last_synch_count']) <=
            expected[
                'last_synch_tolerance'])
        block_count_match = (
            actual[
                'sieblock_count'] ==
            expected[
                'sieblock_count'])
        hash_match = (
            actual[
                'sequence_sha256'] ==
            expected[
                'sequence_sha256'])
        load_match = (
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

        record_pass = (
            edited_match and
            synch_match and
            block_count_match and
            hash_match and
            load_match)

        print(
            'NATIVE_KEYWORDBLOCK_RECORD_BEGIN')
        print('BRANCH=%s' % (
            label))
        print('MODEL_NAME=%s' % (
            expected[
                'model_name']))
        print('EDITED_MATCH=%s' % (
            yes_no(
                edited_match)))
        print('LAST_SYNCH_COUNT_MATCH=%s' % (
            yes_no(
                synch_match)))
        print('SIEBLOCK_COUNT_MATCH=%s' % (
            yes_no(
                block_count_match)))
        print('SEQUENCE_SHA256_MATCH=%s' % (
            yes_no(
                hash_match)))
        print('CLOAD_DLOAD_DSLOAD_MATCH=%s' % (
            yes_no(
                load_match)))
        print(
            'NATIVE_KEYWORDBLOCK_RECORD=%s' % (
                'PASS'
                if record_pass
                else
                'FAIL'))
        print(
            'NATIVE_KEYWORDBLOCK_RECORD_END')

        if not record_pass:
            all_pass = False

    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'NATIVE_KEYWORDBLOCK_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'NATIVE_KEYWORDBLOCK_VALIDATION_END')

    if not all_pass:
        raise Stage1BuildPreflightError(
            'NATIVE_KEYWORDBLOCK_'
            'CONTRACT_FAILED')

    return True


def validate_runtime_creation_api_contract():
    set_context(
        'VALIDATE_RUNTIME_CREATION_API_CONTRACT',
        'NONE',
        'CALLABLE_WITHOUT_INVOCATION')

    print(
        'STAGE1_BUILD_RUNTIME_API_'
        'CONTRACT_BEGIN')

    model_constructor_callable = (
        callable(
            mdb.Model))
    input_import_callable = (
        callable(
            mdb.ModelFromInputFile))

    print('MDB_MODEL_CONSTRUCTOR_CALLABLE=%s' % (
        yes_no(
            model_constructor_callable)))
    print('MDB_MODEL_FROM_INPUT_FILE_CALLABLE=%s' % (
        yes_no(
            input_import_callable)))
    print('MODEL_CONSTRUCTOR_INVOCATION_ATTEMPTED=NO')
    print('MODEL_COPY_OBJECTTOCOPY_ATTEMPTED=NO')
    print('MODEL_FROM_INPUT_FILE_ATTEMPTED=NO')
    print('MODEL_FROM_ODB_FILE_ATTEMPTED=NO')
    print(
        'OFFICIAL_MODEL_CREATION_API_CONTRACT='
        'MDB_MODEL_NAME_CREATES_MODEL')
    print(
        'OFFICIAL_INPUT_IMPORT_API_CONTRACT='
        'MDB_MODELFROMINPUTFILE_CREATES_MODEL_FROM_KEYWORDS')

    contract = (
        model_constructor_callable and
        input_import_callable)

    print(
        'STAGE1_BUILD_RUNTIME_API_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'STAGE1_BUILD_RUNTIME_API_'
        'CONTRACT_END')

    if not contract:
        raise Stage1BuildPreflightError(
            'RUNTIME_CREATION_API_'
            'CONTRACT_FAILED')

    return True


def print_build_route_contract():
    print(
        'STAGE1_BUILD_ROUTE_CONTRACT_BEGIN')
    print('STAGE1_BUILD_ROUTE=%s' % (
        STAGE1_BUILD_ROUTE))
    print('STAGE1_BRANCH_BUILDER_PATTERN=%s' % (
        STAGE1_BRANCH_BUILDER_PATTERN))
    print('STAGE1_BUILD_SEQUENCE=%s' % (
        STAGE1_BUILD_SEQUENCE))
    print('T120_SOURCE_MODEL=%s' % (
        T120_SOURCE_MODEL))
    print('T120_TARGET_MODEL=%s' % (
        T120_TARGET_MODEL))
    print('T360_SOURCE_MODEL=%s' % (
        T360_SOURCE_MODEL))
    print('T360_TARGET_MODEL=%s' % (
        T360_TARGET_MODEL))
    print(
        'SOURCE_DATA_EXTRACTION_MODE='
        'READ_EXACT_OFFICIAL_MEMBERS_FROM_'
        'EACH_NATIVE_SOURCE_MODEL')
    print(
        'T120_USED_AS_T360_TEMPLATE=NO')
    print(
        'T360_USED_AS_T120_TEMPLATE=NO')
    print(
        'MODEL_COPY_OBJECTTOCOPY_ALLOWED=NO')
    print(
        'MODEL_FROM_INPUT_FILE_ALLOWED=NO')
    print(
        'MODEL_FROM_ODB_FILE_ALLOWED=NO')
    print(
        'CANONICAL_INPUT_ROLE='
        'IMMUTABLE_AUDIT_REFERENCE_ONLY')
    print(
        'EMPTY_MODEL_CREATION_API='
        'MDB_MODEL_NAME_DESCRIPTION_MODELTYPE')
    print(
        'EMPTY_MODEL_MODELTYPE='
        'STANDARD_EXPLICIT')
    print(
        'CREATED_MODEL_DESCRIPTION_SENTINEL=%s' % (
            STAGE1_MODEL_DESCRIPTION_SENTINEL))
    print(
        'COMPONENT_RECONSTRUCTION_SOURCE='
        'MODULE_1_TO_MODULE_6_LOCKED_CONTRACTS')
    print(
        'STAGE1_BUILD_ROUTE_CONTRACT=PASS')
    print(
        'STAGE1_BUILD_ROUTE_CONTRACT_END')


def print_transaction_contract():
    print(
        'STAGE1_BUILD_TRANSACTION_CONTRACT_BEGIN')
    print(
        'TARGET_MODELS_MUST_BE_ABSENT_BEFORE_BUILD=YES')
    print(
        'TARGET_JOBS_MUST_BE_ABSENT_BEFORE_BUILD=YES')
    print(
        'RESERVED_OUTPUTS_MUST_BE_ABSENT_BEFORE_BUILD=YES')
    print(
        'BUILD_SCRIPT_CREATES_TARGET_MODELS_ONLY=YES')
    print(
        'BUILD_SCRIPT_CREATES_JOBS=NO')
    print(
        'BUILD_SCRIPT_WRITES_INPUT=NO')
    print(
        'BUILD_SCRIPT_SUBMITS_JOB=NO')
    print(
        'BUILD_SCRIPT_SAVES_MDB=NO')
    print(
        'BUILD_SCRIPT_SYNCHRONIZES_KEYWORDBLOCK=NO')
    print(
        'BUILD_SCRIPT_MODIFIES_SOURCE_MODELS=NO')
    print(
        'ROLLBACK_DELETE_SCOPE='
        'CURRENT_RUN_CREATED_TARGET_MODELS_'
        'WITH_EXACT_NAME_AND_DESCRIPTION_SENTINEL_ONLY')
    print(
        'ROLLBACK_SOURCE_MODEL_DELETE_ALLOWED=NO')
    print(
        'ROLLBACK_PREEXISTING_MODEL_DELETE_ALLOWED=NO')
    print(
        'ROLLBACK_JOB_DELETE_ALLOWED=NO')
    print(
        'ROLLBACK_FILE_DELETE_ALLOWED=NO')
    print(
        'ROLLBACK_MDB_SAVE_ALLOWED=NO')
    print(
        'INTERNAL_BRANCH_POSTCONDITION_AUDIT_REQUIRED=YES')
    print(
        'EXTERNAL_POSTBUILD_READ_ONLY_AUDIT_REQUIRED=YES')
    print(
        'BUILD_SCRIPT_MAY_DECLARE_STAGE1_FINAL_PASS=NO')
    print(
        'STAGE1_BUILD_TRANSACTION_CONTRACT=PASS')
    print(
        'STAGE1_BUILD_TRANSACTION_CONTRACT_END')


def print_header():
    print(
        'STAGE1_BUILD_ROUTE_AND_TRANSACTION_'
        'PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('PREVIOUS_GATE='
          'STAGE1_TARGET_NAMESPACE_LOCK_PASS')
    print('SOURCE_FREEZE_PASS=True')
    print(
        'STAGE1_TARGET_NAMESPACE_LOCK_PASS=True')
    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'GENERATION_AUTHORIZED=YES')
    print(
        'STAGE1_BUILD_PREFLIGHT_'
        'RUN_AUTHORIZED=NO')
    print('READ_ONLY_AUDIT=YES')
    print('MODEL_CREATION_ATTEMPTED=NO')
    print('MODEL_COPY_ATTEMPTED=NO')
    print('MODEL_IMPORT_ATTEMPTED=NO')
    print('MODEL_DELETION_ATTEMPTED=NO')
    print('JOB_CREATION_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('FILE_DELETE_ATTEMPTED=NO')
    print('FILE_RENAME_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print(
        'KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('WORKING_DIRECTORY_CHANGE_ATTEMPTED=NO')
    print(
        'MODULE1_HISTORICAL_RUNTIME_PASS_EVIDENCE='
        'FINAL_SOURCE_FREEZE')
    print(
        'MODULE1_CURRENT_SCRIPT_ROLE='
        'EXACT_HASHED_READ_ONLY_SEMANTIC_EVIDENCE')
    print(
        'MODULE1_HISTORICAL_HASH_REPLACEMENT_AUTHORIZED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_failure():
    print(
        'STAGE1_BUILD_ROUTE_AND_TRANSACTION_'
        'PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_PATH=%s' % (
        CURRENT_PATH))
    print('FAILED_DETAIL=%s' % (
        CURRENT_DETAIL))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    before_snapshot = None

    print_header()

    try:
        before_snapshot = (
            capture_snapshot())

        validate_environment_and_target_absence()
        validate_locked_source_chain()
        validate_module1_runtime_and_semantic_evidence()
        validate_namespace_lock_text()
        validate_namespace_lock_pickle()
        validate_native_keywordblocks()
        validate_runtime_creation_api_contract()
        print_build_route_contract()
        print_transaction_contract()

        after_snapshot = (
            capture_snapshot())
        read_only_pass = (
            compare_snapshots(
                before_snapshot,
                after_snapshot))

        if not read_only_pass:
            raise Stage1BuildPreflightError(
                'READ_ONLY_INVARIANTS_FAILED')

        print(
            'STAGE1_BUILD_PREFLIGHT_SUMMARY_BEGIN')
        print('SOURCE_FREEZE_CHAIN_VALID=YES')
        print(
            'MODULE_1_RUNTIME_AND_SEMANTIC_EVIDENCE_VALID=YES')
        print(
            'MODULE_2_TO_MODULE_6_SCRIPT_CHAIN_VALID=YES')
        print(
            'STAGE1_TARGET_NAMESPACE_LOCK_VALID=YES')
        print(
            'STAGE1_TARGET_MODELS_ABSENT=YES')
        print(
            'STAGE1_TARGET_JOBS_ABSENT=YES')
        print(
            'STAGE1_RESERVED_OUTPUTS_ABSENT=YES')
        print(
            'STAGE1_BUILD_ROUTE=%s' % (
                STAGE1_BUILD_ROUTE))
        print(
            'STAGE1_BUILD_PREFLIGHT_PASS=True')
        print(
            'STAGE1_BUILD_SCRIPT_GENERATION_AUTHORIZED=YES')
        print(
            'STAGE1_BUILD_SCRIPT_RUN_AUTHORIZED=NO')
        print(
            'STAGE1_READY_AFTER_MANUAL_CLEANUP=True')
        print(
            'MANUAL_CLEANUP_REQUIRED=NO')
        print(
            'STAGE1_BUILD_AUTHORIZED_NOW=False')
        print(
            'NEXT_STEP=GENERATE_STAGE1_NATIVE_'
            'OBJECT_REBUILD_SCRIPT')
        print(
            'STAGE1_BUILD_PREFLIGHT_SUMMARY_END')
        print(
            'STAGE1_BUILD_ROUTE_AND_TRANSACTION_'
            'PREFLIGHT_COMPLETED_SUCCESSFULLY')
        print('READ_ONLY_INVARIANTS_FINAL=PASS')
        print(
            'STAGE1_BUILD_ROUTE_AND_TRANSACTION_'
            'PREFLIGHT_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure()

        read_only_pass = False

        if before_snapshot is not None:
            try:
                after_failure = (
                    capture_snapshot())
                read_only_pass = (
                    compare_snapshots(
                        before_snapshot,
                        after_failure))
            except Exception:
                read_only_pass = False

        print(
            'READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
                'PASS'
                if read_only_pass
                else
                'NOT_PROVEN'))
        print(
            'STAGE1_BUILD_PREFLIGHT_FINAL_STATUS='
            'FAILED_SAFE')
        print(
            'STAGE1_BUILD_SCRIPT_GENERATION_AUTHORIZED=NO')
        print(
            'STAGE1_BUILD_SCRIPT_RUN_AUTHORIZED=NO')
        print(
            'STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print(
            'STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print(
                'SCRIPT_END=NORMAL_AFTER_'
                'READ_FAILURE')
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_'
                'WITH_PARTIAL_SAFETY_EVALUATION')


main()

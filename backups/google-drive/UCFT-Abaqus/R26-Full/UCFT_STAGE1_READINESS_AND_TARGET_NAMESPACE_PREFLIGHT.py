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
    'UCFT_STAGE1_READINESS_AND_TARGET_'
    'NAMESPACE_PREFLIGHT.py')
SCRIPT_REVISION = 1
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1_READINESS_R1_'
    'FINAL_FREEZE_AND_NAMESPACE_INVENTORY')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')
SECONDARY_SCAN_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test\new temp')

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

FINAL_FREEZE_TEXT_TEMP_PATH = (
    FINAL_FREEZE_TEXT_PATH + '.tmp')
FINAL_FREEZE_PICKLE_TEMP_PATH = (
    FINAL_FREEZE_PICKLE_PATH + '.tmp')

SOURCE_FREEZE_WRITER_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_SOURCE_FREEZE_FINALIZATION_'
    r'WRITER.py')
EXPECTED_SOURCE_FREEZE_WRITER_SIZE = 50975
EXPECTED_SOURCE_FREEZE_WRITER_SHA256 = (
    'e8cd78af0752f2c8d2d8a8f77177cd02'
    'a9d15e3bc89069a9fb8991e4360a8dfb')

SOURCE_FREEZE_PREFLIGHT_REV3_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_SOURCE_FREEZE_FINALIZATION_'
    r'PREFLIGHT_AUDIT_REV3.py')
EXPECTED_SOURCE_FREEZE_PREFLIGHT_REV3_SIZE = 46168
EXPECTED_SOURCE_FREEZE_PREFLIGHT_REV3_SHA256 = (
    '1b1858f50086eda3ce00d81ef3e6ffdd'
    '60ca243c59037ce357b0d8227f574a65')

MODULE_6_FINAL_SCRIPT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
    r'LOAD_OUTPUT_CONTRACT_AUDIT.py')
EXPECTED_MODULE_6_FINAL_SCRIPT_SIZE = 151717
EXPECTED_MODULE_6_FINAL_SCRIPT_SHA256 = (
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

T360_ANALYSIS_CANONICAL_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\Job_UCFT_T360_GS_EXPLICIT.inp')
EXPECTED_T360_ANALYSIS_CANONICAL_SIZE = 2105490
EXPECTED_T360_ANALYSIS_CANONICAL_SHA256 = (
    '3468bc298654d681b94485ed0e9367e9'
    '5a72825d98aaa3c3292cbdc8d78ce7d4')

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
        'SOURCE_FREEZE_WRITER',
        SOURCE_FREEZE_WRITER_PATH,
        EXPECTED_SOURCE_FREEZE_WRITER_SIZE,
        EXPECTED_SOURCE_FREEZE_WRITER_SHA256,
    ),
    (
        'SOURCE_FREEZE_PREFLIGHT_REV3',
        SOURCE_FREEZE_PREFLIGHT_REV3_PATH,
        EXPECTED_SOURCE_FREEZE_PREFLIGHT_REV3_SIZE,
        EXPECTED_SOURCE_FREEZE_PREFLIGHT_REV3_SHA256,
    ),
    (
        'MODULE_6_FINAL_SCRIPT',
        MODULE_6_FINAL_SCRIPT_PATH,
        EXPECTED_MODULE_6_FINAL_SCRIPT_SIZE,
        EXPECTED_MODULE_6_FINAL_SCRIPT_SHA256,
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
    (
        'T360_ANALYSIS_CANONICAL_INPUT',
        T360_ANALYSIS_CANONICAL_PATH,
        EXPECTED_T360_ANALYSIS_CANONICAL_SIZE,
        EXPECTED_T360_ANALYSIS_CANONICAL_SHA256,
    ),
)

TARGET_MODELS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
    ),
)

EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES = {
    'T120_NATIVE': {
        'model_name':
            'Buckle-Test-T120-0707',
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
    'T360_NATIVE': {
        'model_name':
            'Buckle-Test-T120-360-0707',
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

TEMPORARY_EXPORT_JOB_NAMES = (
    'UCFT_T120_NATIVE_CANONICAL_EXPORT',
    'UCFT_T360_NATIVE_CANONICAL_EXPORT',
)

NAMESPACE_TOKENS = (
    'STAGE1',
    'STAGE_1',
    'STAGE-1',
    'NATIVE_REBUILD',
    'PARAMETRIC_REBUILD',
    'PARAMETRIC',
    'REBUILD',
)

ANALYSIS_OUTPUT_EXTENSIONS = (
    '.cae',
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

FINAL_TEXT_REQUIRED_BOOLEAN_ASSIGNMENTS = {
    'MODULE_6_RERUN_REQUIRED':
        False,
    'MODEL_MODIFIED':
        False,
    'ASSEMBLY_MODIFIED':
        False,
    'KEYWORDBLOCK_SYNCH_VERSIONS':
        False,
    'MDB_SAVED':
        False,
    'JOB_SUBMITTED':
        False,
    'ABAQUS_INPUT_WRITTEN':
        False,
    'LEGACY_FILE_OVERWRITTEN':
        False,
    'LEGACY_FILE_DELETED':
        False,
    'SOURCE_FREEZE_PREFLIGHT_REVISION_3_PASS':
        True,
    'SOURCE_FREEZE_FINALIZATION_COMPLETED':
        True,
    'SOURCE_FREEZE_PASS':
        True,
    'STAGE1_READINESS_PREFLIGHT_GENERATION_AUTHORIZED':
        True,
    'STAGE1_READINESS_PREFLIGHT_RUN_AUTHORIZED':
        False,
    'STAGE1_READY_AFTER_MANUAL_CLEANUP':
        False,
    'STAGE1_BUILD_AUTHORIZED_NOW':
        False,
}

FINAL_TEXT_REQUIRED_MODULE_MARKERS = (
    'MODULE_1=PASS',
    'MODULE_2=PASS',
    'MODULE_3=PASS',
    'MODULE_4=PASS',
    'MODULE_5=PASS',
    'MODULE_6=PASS',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_PATH = 'NONE'
CURRENT_DETAIL = 'NONE'


class Stage1ReadinessPreflightError(Exception):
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
    return tuple(values)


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
            'path':
                path,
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
        'path':
            path,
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
        raise Stage1ReadinessPreflightError(
            'FINAL_FREEZE_TEXT_NOT_ASCII')


def parse_boolean_token(value):
    normalized = value.strip().upper()

    if normalized == 'TRUE':
        return True

    if normalized == 'FALSE':
        return False

    raise Stage1ReadinessPreflightError(
        'BOOLEAN_TOKEN_INVALID')


def parse_final_freeze_text(text):
    assignment_pattern = re.compile(
        r'^\s*([A-Za-z_][A-Za-z0-9_]*)'
        r'\s*=\s*(True|False)\s*$')
    machine_path_prefix = (
        'Machine contract path:')
    machine_bytes_pattern = re.compile(
        r'^\s*Machine contract bytes:\s*(\d+)\s*$')
    machine_hash_pattern = re.compile(
        r'^\s*Machine contract SHA-256:\s*'
        r'([0-9a-fA-F]{64})\s*$')

    assignments = {}
    machine_path = 'NONE'
    machine_size = -1
    machine_hash = 'NONE'
    module_markers = {}
    lines = text.splitlines()
    index = 0

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()

        assignment_match = (
            assignment_pattern.match(
                line))

        if assignment_match is not None:
            assignments[
                assignment_match.group(1)] = (
                    parse_boolean_token(
                        assignment_match.group(2)))

        if stripped.startswith(
                machine_path_prefix):

            machine_path = (
                stripped[
                    len(
                        machine_path_prefix):].strip())

        bytes_match = (
            machine_bytes_pattern.match(
                line))

        if bytes_match is not None:
            machine_size = int(
                bytes_match.group(1))

        hash_match = (
            machine_hash_pattern.match(
                line))

        if hash_match is not None:
            machine_hash = (
                hash_match.group(1).lower())

        if stripped in (
                FINAL_TEXT_REQUIRED_MODULE_MARKERS):

            module_markers[
                stripped] = True

        index += 1

    return {
        'assignments':
            assignments,
        'machine_path':
            machine_path,
        'machine_size':
            machine_size,
        'machine_hash':
            machine_hash,
        'module_markers':
            module_markers,
        'line_count':
            len(lines),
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
        block_bytes = value_bytes(
            block)
        digest.update(
            str(
                len(
                    block_bytes)).encode(
                        'ascii'))
        digest.update(
            b':')
        digest.update(
            block_bytes)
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


def repository_signature(model):
    assembly = (
        model.rootAssembly)

    return (
        sorted_keys(
            model.parts),
        sorted_keys(
            model.materials),
        sorted_keys(
            model.sections),
        sorted_keys(
            model.constraints),
        sorted_keys(
            model.interactions),
        sorted_keys(
            model.interactionProperties),
        sorted_keys(
            model.amplitudes),
        sorted_keys(
            model.boundaryConditions),
        sorted_keys(
            model.loads),
        sorted_keys(
            model.steps),
        sorted_keys(
            model.fieldOutputRequests),
        sorted_keys(
            model.historyOutputRequests),
        sorted_keys(
            assembly.instances),
        sorted_keys(
            assembly.sets),
        sorted_keys(
            assembly.surfaces),
    )


def name_matches_namespace(value):
    upper_value = value.upper()
    index = 0

    while index < len(
            NAMESPACE_TOKENS):

        if NAMESPACE_TOKENS[
                index] in upper_value:

            return True

        index += 1

    return False


def scan_model_namespace():
    names = sorted_keys(
        mdb.models)
    matches = []
    index = 0

    while index < len(names):
        name = names[index]

        if name_matches_namespace(
                str(
                    name)):

            matches.append(
                str(
                    name))

        index += 1

    return tuple(
        matches)


def scan_job_namespace():
    names = sorted_keys(
        mdb.jobs)
    matches = []
    index = 0

    while index < len(names):
        name = names[index]

        if name_matches_namespace(
                str(
                    name)):

            matches.append(
                str(
                    name))

        index += 1

    return tuple(
        matches)


def analysis_output_candidate(
        file_name):

    base_name, extension = (
        os.path.splitext(
            file_name))
    extension = (
        extension.lower())

    if extension not in (
            ANALYSIS_OUTPUT_EXTENSIONS):

        return False

    return name_matches_namespace(
        base_name)


def scan_file_namespace():
    directories = (
        EXPECTED_WORKING_DIRECTORY,
        SECONDARY_SCAN_DIRECTORY,
    )
    records = []
    directory_index = 0

    while directory_index < len(
            directories):

        directory = directories[
            directory_index]

        if os.path.isdir(
                directory):

            names = os.listdir(
                directory)
            names.sort()
            index = 0

            while index < len(names):
                name = names[index]
                full_path = os.path.join(
                    directory,
                    name)

                if (
                        os.path.isfile(
                            full_path) and
                        analysis_output_candidate(
                            name)):

                    signature = (
                        file_signature(
                            full_path))
                    records.append(
                        (
                            normalize_path(
                                full_path),
                            signature[
                                'size'],
                            signature[
                                'sha256'],
                        ))

                index += 1

        directory_index += 1

    records.sort()

    return tuple(
        records)


def capture_snapshot():
    target_records = []

    for model_label, model_name in (
            TARGET_MODELS):

        if model_name not in (
                mdb.models.keys()):

            target_records.append(
                (
                    model_label,
                    model_name,
                    'MISSING',
                ))
            continue

        model = (
            mdb.models[
                model_name])

        if model_label in (
                'T120_NATIVE',
                'T360_NATIVE'):

            keyword_snapshot = (
                keyword_block_snapshot(
                    model))
        else:
            keyword_snapshot = (
                'NOT_CAPTURED',
            )

        target_records.append(
            (
                model_label,
                model_name,
                repository_signature(
                    model),
                keyword_snapshot,
            ))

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
        'target_records':
            tuple(
                target_records),
        'locked_files':
            tuple(
                locked_files),
        'model_namespace':
            scan_model_namespace(),
        'job_namespace':
            scan_job_namespace(),
        'file_namespace':
            scan_file_namespace(),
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
            'TARGET_MODEL_REPOSITORIES_UNCHANGED',
            before_snapshot[
                'target_records'] ==
            after_snapshot[
                'target_records'],
        ),
        (
            'LOCKED_FILES_UNCHANGED',
            before_snapshot[
                'locked_files'] ==
            after_snapshot[
                'locked_files'],
        ),
        (
            'MODEL_NAMESPACE_INVENTORY_UNCHANGED',
            before_snapshot[
                'model_namespace'] ==
            after_snapshot[
                'model_namespace'],
        ),
        (
            'JOB_NAMESPACE_INVENTORY_UNCHANGED',
            before_snapshot[
                'job_namespace'] ==
            after_snapshot[
                'job_namespace'],
        ),
        (
            'FILE_NAMESPACE_INVENTORY_UNCHANGED',
            before_snapshot[
                'file_namespace'] ==
            after_snapshot[
                'file_namespace'],
        ),
    )

    print(
        'STAGE1_READINESS_READ_ONLY_'
        'COMPARISON_BEGIN')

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
        'STAGE1_READINESS_READ_ONLY_'
        'COMPARISON_END')

    return all_pass


def validate_environment():
    set_context(
        'VALIDATE_ENVIRONMENT',
        'NONE',
        'CAE_CWD_MODELS_TEMP_JOBS')

    print(
        'STAGE1_READINESS_ENVIRONMENT_'
        'VALIDATION_BEGIN')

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

    print('EXACT_CAE_PATH_MATCH=%s' % (
        yes_no(
            cae_match)))
    print('EXACT_WORKING_DIRECTORY_MATCH=%s' % (
        yes_no(
            cwd_match)))

    models_present = True

    for model_label, model_name in (
            TARGET_MODELS):

        present = (
            model_name in
            mdb.models.keys())

        print(
            'TARGET_MODEL=%s|%s|PRESENT=%s' % (
                model_label,
                model_name,
                yes_no(
                    present)))

        if not present:
            models_present = False

    temporary_jobs_absent = True

    for job_name in (
            TEMPORARY_EXPORT_JOB_NAMES):

        absent = (
            job_name not in
            mdb.jobs.keys())

        print(
            'TEMPORARY_EXPORT_JOB=%s|ABSENT=%s' % (
                job_name,
                yes_no(
                    absent)))

        if not absent:
            temporary_jobs_absent = False

    final_temp_absent = (
        not os.path.exists(
            FINAL_FREEZE_TEXT_TEMP_PATH) and
        not os.path.exists(
            FINAL_FREEZE_PICKLE_TEMP_PATH))

    print('FINAL_FREEZE_TEXT_TEMP_ABSENT=%s' % (
        yes_no(
            not os.path.exists(
                FINAL_FREEZE_TEXT_TEMP_PATH))))
    print('FINAL_FREEZE_PICKLE_TEMP_ABSENT=%s' % (
        yes_no(
            not os.path.exists(
                FINAL_FREEZE_PICKLE_TEMP_PATH))))

    contract = (
        cae_match and
        cwd_match and
        models_present and
        temporary_jobs_absent and
        final_temp_absent)

    print(
        'STAGE1_READINESS_ENVIRONMENT_'
        'VALIDATION_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'STAGE1_READINESS_ENVIRONMENT_'
        'VALIDATION_END')

    if not contract:
        raise Stage1ReadinessPreflightError(
            'ENVIRONMENT_CONTRACT_FAILED')

    return True


def validate_locked_files():
    set_context(
        'VALIDATE_LOCKED_FILES',
        'NONE',
        'EXACT_SIZE_AND_SHA256')

    print(
        'STAGE1_READINESS_LOCKED_FILE_'
        'VALIDATION_BEGIN')

    all_pass = True

    for label, path, expected_size, expected_hash in (
            LOCKED_FILE_SPECS):

        signature = file_signature(
            path)
        present = (
            signature[
                'exists'])
        size_match = (
            signature[
                'size'] ==
            expected_size)
        hash_match = (
            signature[
                'sha256'] ==
            expected_hash)
        record_pass = (
            present and
            size_match and
            hash_match)

        print(
            'LOCKED_FILE_RECORD_BEGIN')
        print('SOURCE_LABEL=%s' % (
            label))
        print('SOURCE_PATH=%s' % (
            path))
        print('SOURCE_PRESENT=%s' % (
            yes_no(
                present)))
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
            'LOCKED_FILE_RECORD=%s' % (
                'PASS'
                if record_pass
                else
                'FAIL'))
        print(
            'LOCKED_FILE_RECORD_END')

        if not record_pass:
            all_pass = False

    print(
        'STAGE1_READINESS_LOCKED_FILE_'
        'CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'STAGE1_READINESS_LOCKED_FILE_'
        'VALIDATION_END')

    if not all_pass:
        raise Stage1ReadinessPreflightError(
            'LOCKED_FILE_CONTRACT_FAILED')

    return True


def validate_final_freeze_text():
    set_context(
        'VALIDATE_FINAL_FREEZE_TEXT',
        FINAL_FREEZE_TEXT_PATH,
        'SEMANTIC_GATE_AND_PICKLE_LINK')

    print(
        'FINAL_SOURCE_FREEZE_TEXT_'
        'SEMANTIC_VALIDATION_BEGIN')

    data = read_file_bytes(
        FINAL_FREEZE_TEXT_PATH)
    text = decode_ascii_text(
        data)
    parsed = parse_final_freeze_text(
        text)

    assignments_pass = True
    assignment_keys = list(
        FINAL_TEXT_REQUIRED_BOOLEAN_ASSIGNMENTS.keys())
    assignment_keys.sort()
    index = 0

    while index < len(
            assignment_keys):

        key = assignment_keys[index]
        expected = (
            FINAL_TEXT_REQUIRED_BOOLEAN_ASSIGNMENTS[
                key])
        present = (
            key in parsed[
                'assignments'])
        actual = (
            parsed[
                'assignments'].get(
                    key,
                    None))
        match = (
            present and
            actual == expected)

        print(
            'FINAL_FREEZE_ASSIGNMENT=%s|'
            'PRESENT=%s|ACTUAL=%s|EXPECTED=%s|'
            'MATCH=%s' % (
                key,
                yes_no(
                    present),
                str(
                    actual),
                str(
                    expected),
                yes_no(
                    match),
            ))

        if not match:
            assignments_pass = False

        index += 1

    module_markers_pass = True
    index = 0

    while index < len(
            FINAL_TEXT_REQUIRED_MODULE_MARKERS):

        marker = (
            FINAL_TEXT_REQUIRED_MODULE_MARKERS[
                index])
        present = (
            marker in parsed[
                'module_markers'])

        print(
            'FINAL_FREEZE_MODULE_MARKER=%s|PRESENT=%s' % (
                marker,
                yes_no(
                    present)))

        if not present:
            module_markers_pass = False

        index += 1

    pickle_path_match = (
        normalize_path(
            parsed[
                'machine_path']) ==
        normalize_path(
            FINAL_FREEZE_PICKLE_PATH))
    pickle_size_match = (
        parsed[
            'machine_size'] ==
        EXPECTED_FINAL_FREEZE_PICKLE_SIZE)
    pickle_hash_match = (
        parsed[
            'machine_hash'] ==
        EXPECTED_FINAL_FREEZE_PICKLE_SHA256)

    print('FINAL_FREEZE_TEXT_LINE_COUNT=%d' % (
        parsed[
            'line_count']))
    print('FINAL_FREEZE_REPORTED_PICKLE_PATH=%s' % (
        parsed[
            'machine_path']))
    print('FINAL_FREEZE_REPORTED_PICKLE_PATH_MATCH=%s' % (
        yes_no(
            pickle_path_match)))
    print('FINAL_FREEZE_REPORTED_PICKLE_SIZE=%d' % (
        parsed[
            'machine_size']))
    print('FINAL_FREEZE_REPORTED_PICKLE_SIZE_MATCH=%s' % (
        yes_no(
            pickle_size_match)))
    print('FINAL_FREEZE_REPORTED_PICKLE_SHA256=%s' % (
        parsed[
            'machine_hash']))
    print('FINAL_FREEZE_REPORTED_PICKLE_SHA256_MATCH=%s' % (
        yes_no(
            pickle_hash_match)))

    contract = (
        assignments_pass and
        module_markers_pass and
        pickle_path_match and
        pickle_size_match and
        pickle_hash_match)

    print(
        'FINAL_SOURCE_FREEZE_TEXT_'
        'SEMANTIC_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'FINAL_SOURCE_FREEZE_TEXT_'
        'SEMANTIC_VALIDATION_END')

    if not contract:
        raise Stage1ReadinessPreflightError(
            'FINAL_FREEZE_TEXT_SEMANTIC_'
            'CONTRACT_FAILED')

    return True


def validate_final_freeze_pickle():
    set_context(
        'VALIDATE_FINAL_FREEZE_PICKLE',
        FINAL_FREEZE_PICKLE_PATH,
        'OPAQUE_HASH_AND_OPCODE_PARSE')

    print(
        'FINAL_SOURCE_FREEZE_PICKLE_'
        'VALIDATION_BEGIN')

    data = read_file_bytes(
        FINAL_FREEZE_PICKLE_PATH)
    opcode_count = 0
    stop_count = 0
    constructor_style_count = 0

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

            constructor_style_count += 1

    contract = (
        opcode_count > 0 and
        stop_count == 1 and
        constructor_style_count == 0)

    print('PICKLE_OPCODE_COUNT=%d' % (
        opcode_count))
    print('PICKLE_STOP_COUNT=%d' % (
        stop_count))
    print(
        'PICKLE_CONSTRUCTOR_STYLE_OPCODE_COUNT=%d' % (
            constructor_style_count))
    print('PICKLE_OPCODE_CONTRACT=%s' % (
        yes_no(
            contract)))
    print('PICKLE_DESERIALIZATION_ATTEMPTED=NO')
    print('PICKLE_SEMANTIC_OBJECT_CONSTRUCTION=NO')
    print(
        'FINAL_SOURCE_FREEZE_PICKLE_'
        'VALIDATION_END')

    if not contract:
        raise Stage1ReadinessPreflightError(
            'FINAL_FREEZE_PICKLE_'
            'CONTRACT_FAILED')

    return True


def validate_native_keywordblocks():
    set_context(
        'VALIDATE_NATIVE_KEYWORDBLOCKS',
        'NONE',
        'FIXED_RECOVERY_BASELINE')

    print(
        'STAGE1_READINESS_NATIVE_'
        'KEYWORDBLOCK_VALIDATION_BEGIN')

    all_pass = True

    for model_label in (
            'T120_NATIVE',
            'T360_NATIVE'):

        expected = (
            EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES[
                model_label])
        model_name = (
            expected[
                'model_name'])
        actual = keyword_block_snapshot(
            mdb.models[
                model_name])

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
        count_match = (
            actual[
                'sieblock_count'] ==
            expected[
                'sieblock_count'])
        sequence_match = (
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
            count_match and
            sequence_match and
            load_match)

        print(
            'NATIVE_KEYWORDBLOCK_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print('EDITED_MATCH=%s' % (
            yes_no(
                edited_match)))
        print('LAST_SYNCH_COUNT_MATCH=%s' % (
            yes_no(
                synch_match)))
        print('SIEBLOCK_COUNT_MATCH=%s' % (
            yes_no(
                count_match)))
        print('SEQUENCE_SHA256_MATCH=%s' % (
            yes_no(
                sequence_match)))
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
        'STAGE1_READINESS_NATIVE_'
        'KEYWORDBLOCK_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'STAGE1_READINESS_NATIVE_'
        'KEYWORDBLOCK_VALIDATION_END')

    if not all_pass:
        raise Stage1ReadinessPreflightError(
            'NATIVE_KEYWORDBLOCK_'
            'CONTRACT_FAILED')

    return True


def print_namespace_inventory(
        model_matches,
        job_matches,
        file_matches):

    print(
        'STAGE1_TARGET_NAMESPACE_'
        'INVENTORY_BEGIN')
    print('NAMESPACE_TOKEN_POLICY=%s' % (
        ';'.join(
            NAMESPACE_TOKENS)))
    print('MODEL_NAMESPACE_MATCH_COUNT=%d' % (
        len(
            model_matches)))

    index = 0

    while index < len(
            model_matches):

        print('MODEL_NAMESPACE_MATCH=%s' % (
            model_matches[
                index]))
        index += 1

    print('JOB_NAMESPACE_MATCH_COUNT=%d' % (
        len(
            job_matches)))

    index = 0

    while index < len(
            job_matches):

        print('JOB_NAMESPACE_MATCH=%s' % (
            job_matches[
                index]))
        index += 1

    print('FILE_NAMESPACE_MATCH_COUNT=%d' % (
        len(
            file_matches)))

    index = 0

    while index < len(
            file_matches):

        path, size, digest = (
            file_matches[
                index])
        print(
            'FILE_NAMESPACE_MATCH=%s|SIZE=%d|SHA256=%s' % (
                path,
                size,
                digest))
        index += 1

    conflict_count = (
        len(
            model_matches) +
        len(
            job_matches) +
        len(
            file_matches))

    print(
        'TARGET_NAMESPACE_CONFLICT_CANDIDATE_COUNT=%d' % (
            conflict_count))
    print(
        'TARGET_NAMESPACE_CONFLICT_CANDIDATES_PRESENT=%s' % (
            yes_no(
                conflict_count > 0)))
    print(
        'STAGE1_EXACT_TARGET_NAMESPACE_STATUS='
        'NOT_YET_LOCKED_BY_SOURCE_CONTRACT')
    print(
        'STAGE1_TARGET_NAMESPACE_INVENTORY_COMPLETE=YES')
    print(
        'STAGE1_TARGET_NAMESPACE_INVENTORY_END')

    return {
        'conflict_count':
            conflict_count,
        'model_count':
            len(
                model_matches),
        'job_count':
            len(
                job_matches),
        'file_count':
            len(
                file_matches),
    }


def print_header():
    print(
        'STAGE1_READINESS_AND_TARGET_'
        'NAMESPACE_PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('PREVIOUS_GATE='
          'SOURCE_FREEZE_FINALIZATION_WRITER_PASS')
    print('SOURCE_FREEZE_PASS=True')
    print(
        'STAGE1_READINESS_PREFLIGHT_'
        'GENERATION_AUTHORIZED=YES')
    print(
        'STAGE1_READINESS_PREFLIGHT_'
        'RUN_AUTHORIZED=NO')
    print('READ_ONLY_AUDIT=YES')
    print('FINAL_FREEZE_TEXT_READ_AUTHORIZED=YES')
    print('FINAL_FREEZE_PICKLE_BYTE_READ_AUTHORIZED=YES')
    print('PICKLE_DESERIALIZATION_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('ASSEMBLY_MODIFICATION_ATTEMPTED=NO')
    print(
        'KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('FILE_DELETE_ATTEMPTED=NO')
    print('FILE_RENAME_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('WORKING_DIRECTORY_CHANGE_ATTEMPTED=NO')
    print('EXACT_STAGE1_TARGET_NAMES_ASSUMED=NO')
    print(
        'STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_failure():
    print(
        'STAGE1_READINESS_AND_TARGET_'
        'NAMESPACE_PREFLIGHT_FAILED')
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
        before_snapshot = capture_snapshot()

        validate_environment()
        validate_locked_files()
        validate_final_freeze_text()
        validate_final_freeze_pickle()
        validate_native_keywordblocks()

        model_matches = (
            scan_model_namespace())
        job_matches = (
            scan_job_namespace())
        file_matches = (
            scan_file_namespace())
        namespace_result = (
            print_namespace_inventory(
                model_matches,
                job_matches,
                file_matches))

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            raise Stage1ReadinessPreflightError(
                'READ_ONLY_INVARIANTS_FAILED')

        print(
            'STAGE1_READINESS_PREFLIGHT_'
            'SUMMARY_BEGIN')
        print('SOURCE_FREEZE_CHAIN_VALID=YES')
        print('SOURCE_FREEZE_PASS=True')
        print(
            'STAGE1_TARGET_NAMESPACE_'
            'INVENTORY_COMPLETE=YES')
        print(
            'STAGE1_TARGET_NAMESPACE_'
            'CONFLICT_CANDIDATE_COUNT=%d' % (
                namespace_result[
                    'conflict_count']))
        print(
            'STAGE1_TARGET_NAMESPACE_'
            'LOCK_GENERATION_AUTHORIZED=YES')
        print(
            'STAGE1_TARGET_NAMESPACE_'
            'LOCK_RUN_AUTHORIZED=NO')
        print(
            'STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print(
            'NEXT_STEP=LOCK_EXACT_STAGE1_'
            'TARGET_NAMESPACE_AND_CLASSIFY_CONFLICTS')
        print(
            'STAGE1_READINESS_PREFLIGHT_'
            'SUMMARY_END')
        print(
            'STAGE1_READINESS_AND_TARGET_'
            'NAMESPACE_PREFLIGHT_COMPLETED_SUCCESSFULLY')
        print('READ_ONLY_INVARIANTS_FINAL=PASS')
        print(
            'STAGE1_READINESS_AND_TARGET_'
            'NAMESPACE_PREFLIGHT_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure()

        read_only_pass = False

        if before_snapshot is not None:
            try:
                after_failure_snapshot = (
                    capture_snapshot())
                read_only_pass = (
                    compare_snapshots(
                        before_snapshot,
                        after_failure_snapshot))
            except Exception:
                read_only_pass = False

        print(
            'READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
                'PASS'
                if read_only_pass
                else
                'NOT_PROVEN'))
        print(
            'STAGE1_READINESS_PREFLIGHT_'
            'FINAL_STATUS=FAILED_SAFE')
        print(
            'STAGE1_TARGET_NAMESPACE_'
            'LOCK_GENERATION_AUTHORIZED=NO')
        print(
            'STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print(
                'SCRIPT_END=NORMAL_AFTER_'
                'READ_FAILURE')
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_'
                'WITH_PARTIAL_SAFETY_EVALUATION')


main()

# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import pickletools
import traceback


SCRIPT_NAME = (
    'UCFT_SOURCE_FREEZE_FINALIZATION_'
    'PREFLIGHT_AUDIT_REV2.py')
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_SOURCE_FREEZE_FINALIZATION_PREFLIGHT_R2_'
    'CANONICAL_LENGTH_PREFIX_KEYWORDBLOCK_HASH')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')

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

T120_NATIVE_NAME = (
    'Buckle-Test-T120-0707')
T360_NATIVE_NAME = (
    'Buckle-Test-T120-360-0707')

TEMPORARY_EXPORT_JOB_NAMES = (
    'UCFT_T120_NATIVE_CANONICAL_EXPORT',
    'UCFT_T360_NATIVE_CANONICAL_EXPORT',
)

LEGACY_FREEZE_TEXT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE.txt')
LEGACY_FREEZE_PICKLE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE.pkl')

MODULE_6_FINAL_SCRIPT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
    r'LOAD_OUTPUT_CONTRACT_AUDIT.py')
EXPECTED_MODULE_6_FINAL_SCRIPT_SHA256 = (
    '348149a8f4ad33326b2050eae1f644fb'
    '3bfa507f606a5f99bb5d57d22447c539')

T120_NATIVE_CANONICAL_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp')
EXPECTED_T120_NATIVE_CANONICAL_SHA256 = (
    '38a6c82fce9fce7d85134bafe9595bb4'
    '164527eddba452990fd7207de850c173')

T360_NATIVE_CANONICAL_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp')
EXPECTED_T360_NATIVE_CANONICAL_SHA256 = (
    'bf5c21d85c52ee5c67d926ea9b144f7'
    '263c34191b03aa8daf064258e8014f8d1')

T360_ANALYSIS_CANONICAL_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\Job_UCFT_T360_GS_EXPLICIT.inp')
EXPECTED_T360_ANALYSIS_CANONICAL_SHA256 = (
    '3468bc298654d681b94485ed0e9367e9'
    '5a72825d98aaa3c3292cbdc8d78ce7d4')

EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES = {
    'T120_NATIVE': {
        'model_name':
            T120_NATIVE_NAME,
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
            T360_NATIVE_NAME,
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

LEGACY_TEXT_REQUIRED_MARKERS = (
    'PICKLE_SELF_TEST_PASS=True',
    'SOURCE_FREEZE_PASS=False',
    'STAGE1_READY_AFTER_MANUAL_CLEANUP=False',
    'STAGE1_BUILD_AUTHORIZED_NOW=False',
)

MODULE_PASS_LOCK = (
    'MODULE_1=PASS',
    'MODULE_2=PASS',
    'MODULE_3=PASS',
    'MODULE_4=PASS',
    'MODULE_5=PASS',
    'MODULE_6=PASS',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_PATH = 'NONE'
CURRENT_MODEL_LABEL = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_DETAIL = 'NONE'


class SourceFreezePreflightError(Exception):
    pass


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def set_context(
        stage,
        path,
        model_label,
        model_name,
        detail):

    global CURRENT_STAGE
    global CURRENT_PATH
    global CURRENT_MODEL_LABEL
    global CURRENT_MODEL_NAME
    global CURRENT_DETAIL

    CURRENT_STAGE = stage
    CURRENT_PATH = path
    CURRENT_MODEL_LABEL = model_label
    CURRENT_MODEL_NAME = model_name
    CURRENT_DETAIL = detail


def normalize_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(path)))


def sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort()
    return tuple(keys)


def value_bytes(value):
    if isinstance(value, bytes):
        return value

    try:
        return value.encode(
            'utf-8')
    except Exception:
        return str(value)


def sha256_bytes(value):
    return hashlib.sha256(
        value_bytes(value)).hexdigest()


def read_file_bytes(path):
    set_context(
        'READ_FILE_BYTES',
        path,
        'NONE',
        'NONE',
        'OPEN_BINARY_READ')

    handle = open(path, 'rb')

    try:
        return handle.read()
    finally:
        handle.close()


def file_signature(path):
    exists = os.path.isfile(path)

    if not exists:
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


def decode_text_bytes(data):
    decoding_order = (
        'utf-8',
        'gb18030',
        'latin1',
    )

    for encoding_name in decoding_order:
        try:
            return (
                data.decode(
                    encoding_name),
                encoding_name)
        except Exception:
            pass

    raise SourceFreezePreflightError(
        'LEGACY_FREEZE_TEXT_DECODING_FAILED')




def keyword_name_from_block(block):
    lines = block.splitlines()

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        if not stripped.startswith('*'):
            return 'NONE'

        keyword_text = (
            stripped[1:].split(
                ',',
                1)[0].strip().upper())

        return keyword_text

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
        current_bytes = value_bytes(
            block)

        digest.update(
            str(
                len(
                    current_bytes)).encode(
                        'ascii'))
        digest.update(
            b':')
        digest.update(
            current_bytes)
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

        target_records.append(
            (
                model_label,
                model_name,
                repository_signature(
                    model),
            ))

    native_keyword_records = []

    for model_label in (
            'T120_NATIVE',
            'T360_NATIVE'):

        baseline = (
            EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES[
                model_label])
        model_name = (
            baseline[
                'model_name'])

        if model_name not in (
                mdb.models.keys()):

            native_keyword_records.append(
                (
                    model_label,
                    model_name,
                    'MISSING',
                ))
            continue

        snapshot = (
            keyword_block_snapshot(
                mdb.models[
                    model_name]))

        native_keyword_records.append(
            (
                model_label,
                model_name,
                snapshot[
                    'edited'],
                snapshot[
                    'last_synch_count'],
                snapshot[
                    'sieblock_count'],
                snapshot[
                    'sequence_sha256'],
                snapshot[
                    'cload_count'],
                snapshot[
                    'dload_count'],
                snapshot[
                    'dsload_count'],
            ))

    file_paths = (
        LEGACY_FREEZE_TEXT_PATH,
        LEGACY_FREEZE_PICKLE_PATH,
        MODULE_6_FINAL_SCRIPT_PATH,
        T120_NATIVE_CANONICAL_PATH,
        T360_NATIVE_CANONICAL_PATH,
        T360_ANALYSIS_CANONICAL_PATH,
    )

    file_records = []

    for path in file_paths:
        signature = (
            file_signature(
                path))

        file_records.append(
            (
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
        'native_keyword_records':
            tuple(
                native_keyword_records),
        'file_records':
            tuple(
                file_records),
    }


def compare_snapshots(
        before_snapshot,
        after_snapshot):

    print(
        'SOURCE_FREEZE_PREFLIGHT_'
        'READ_ONLY_COMPARISON_BEGIN')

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
            'TARGET_REPOSITORIES_UNCHANGED',
            before_snapshot[
                'target_records'] ==
            after_snapshot[
                'target_records'],
        ),
        (
            'NATIVE_KEYWORDBLOCKS_UNCHANGED',
            before_snapshot[
                'native_keyword_records'] ==
            after_snapshot[
                'native_keyword_records'],
        ),
        (
            'AUDITED_SOURCE_FILES_UNCHANGED',
            before_snapshot[
                'file_records'] ==
            after_snapshot[
                'file_records'],
        ),
    )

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
        'SOURCE_FREEZE_PREFLIGHT_'
        'READ_ONLY_COMPARISON_END')

    return all_pass


def print_header():
    print(
        'SOURCE_FREEZE_FINALIZATION_'
        'PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('PREVIOUS_PROVEN_MODULE_RESULT='
          'MODULE_1_TO_MODULE_6_PASS')
    print('PREVIOUS_PROVEN_MODULE_6_RESULT='
          'MODULE_6_FINAL_DECISION_PASS')
    print('PREVIOUS_PROVEN_MODULE_6_READ_ONLY='
          'PASS')
    print('PREVIOUS_PROVEN_MODULE_6_RERUN_REQUIRED=NO')
    print('SOURCE_FREEZE_REASSESSMENT_AUTHORIZED=YES')
    print('READ_ONLY_AUDIT=YES')
    print('LEGACY_FREEZE_TEXT_READ_AUTHORIZED=YES')
    print('LEGACY_FREEZE_PICKLE_BYTE_READ_AUTHORIZED=YES')
    print('PICKLE_DESERIALIZATION_ATTEMPTED=NO')
    print('PICKLE_OPCODE_PARSE_ATTEMPTED=YES')
    print('KEYWORDBLOCK_SEQUENCE_HASH_ALGORITHM='
          'LENGTH_PREFIXED_BLOCK_BYTES_SHA256')
    print('KEYWORDBLOCK_SEQUENCE_HASH_COMPATIBILITY='
          'MATCHES_MODULE_6_RECOVERY_BASELINE')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('ASSEMBLY_MODIFICATION_ATTEMPTED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('OUTPUT_MANIFEST_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('WORKING_DIRECTORY_CHANGE_ATTEMPTED=NO')
    print('SOURCE_FREEZE_FINALIZATION_WRITER_GENERATED=NO')
    print('SOURCE_FREEZE_FINALIZATION_WRITER_RUN_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def validate_environment():
    set_context(
        'VALIDATE_ENVIRONMENT',
        'NONE',
        'NONE',
        'NONE',
        'CAE_PATH_AND_WORKING_DIRECTORY')

    print(
        'SOURCE_FREEZE_ENVIRONMENT_'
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

    model_names = (
        mdb.models.keys())
    all_models_present = True

    for model_label, model_name in (
            TARGET_MODELS):

        present = (
            model_name in model_names)

        print(
            'MODEL_TARGET=%s|%s|PRESENT=%s' % (
                model_label,
                model_name,
                yes_no(
                    present)))

        if not present:
            all_models_present = False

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

    contract = (
        cae_match and
        cwd_match and
        all_models_present and
        temporary_jobs_absent)

    print(
        'SOURCE_FREEZE_ENVIRONMENT_'
        'VALIDATION_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'SOURCE_FREEZE_ENVIRONMENT_'
        'VALIDATION_END')

    if not contract:
        raise SourceFreezePreflightError(
            'SOURCE_FREEZE_ENVIRONMENT_'
            'CONTRACT_FAILED')

    return True


def audit_native_keywordblock_baselines():
    print(
        'NATIVE_KEYWORDBLOCK_FREEZE_'
        'BASELINE_AUDIT_BEGIN')

    all_pass = True

    for model_label in (
            'T120_NATIVE',
            'T360_NATIVE'):

        baseline = (
            EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES[
                model_label])
        model_name = (
            baseline[
                'model_name'])

        set_context(
            'AUDIT_NATIVE_KEYWORDBLOCK_BASELINE',
            'NONE',
            model_label,
            model_name,
            'KEYWORDBLOCK_FIXED_BASELINE')

        snapshot = (
            keyword_block_snapshot(
                mdb.models[
                    model_name]))

        edited_match = (
            snapshot[
                'edited'] ==
            baseline[
                'edited'])
        last_synch_match = (
            abs(
                snapshot[
                    'last_synch_count'] -
                baseline[
                    'last_synch_count']) <=
            baseline[
                'last_synch_tolerance'])
        count_match = (
            snapshot[
                'sieblock_count'] ==
            baseline[
                'sieblock_count'])
        sequence_match = (
            snapshot[
                'sequence_sha256'] ==
            baseline[
                'sequence_sha256'])
        load_counts_match = (
            snapshot[
                'cload_count'] ==
            baseline[
                'cload_count'] and
            snapshot[
                'dload_count'] ==
            baseline[
                'dload_count'] and
            snapshot[
                'dsload_count'] ==
            baseline[
                'dsload_count'])

        record_pass = (
            edited_match and
            last_synch_match and
            count_match and
            sequence_match and
            load_counts_match)

        print(
            'NATIVE_KEYWORDBLOCK_FREEZE_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print(
            'EDITED=%d|EXPECTED=%d|MATCH=%s' % (
                snapshot[
                    'edited'],
                baseline[
                    'edited'],
                yes_no(
                    edited_match)))
        print(
            'LAST_SYNCH_COUNT=%.12g|EXPECTED=%.12g|'
            'TOLERANCE=%.12g|MATCH=%s' % (
                snapshot[
                    'last_synch_count'],
                baseline[
                    'last_synch_count'],
                baseline[
                    'last_synch_tolerance'],
                yes_no(
                    last_synch_match)))
        print(
            'SIEBLOCK_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
                snapshot[
                    'sieblock_count'],
                baseline[
                    'sieblock_count'],
                yes_no(
                    count_match)))
        print(
            'SEQUENCE_SHA256=%s|EXPECTED=%s|MATCH=%s' % (
                snapshot[
                    'sequence_sha256'],
                baseline[
                    'sequence_sha256'],
                yes_no(
                    sequence_match)))
        print(
            'CLOAD_DLOAD_DSLOAD=%d;%d;%d|'
            'EXPECTED=%d;%d;%d|MATCH=%s' % (
                snapshot[
                    'cload_count'],
                snapshot[
                    'dload_count'],
                snapshot[
                    'dsload_count'],
                baseline[
                    'cload_count'],
                baseline[
                    'dload_count'],
                baseline[
                    'dsload_count'],
                yes_no(
                    load_counts_match)))
        print(
            'NATIVE_KEYWORDBLOCK_FREEZE_RECORD=%s' % (
                'PASS'
                if record_pass
                else
                'FAIL'))

        if (
                edited_match and
                last_synch_match and
                count_match and
                load_counts_match and
                not sequence_match):

            print(
                'NATIVE_KEYWORDBLOCK_FAILURE_CLASS='
                'SEQUENCE_CONTENT_HASH_MISMATCH')
        elif not record_pass:
            print(
                'NATIVE_KEYWORDBLOCK_FAILURE_CLASS='
                'MULTI_FIELD_BASELINE_MISMATCH')
        else:
            print(
                'NATIVE_KEYWORDBLOCK_FAILURE_CLASS=NONE')
        print(
            'NATIVE_KEYWORDBLOCK_FREEZE_RECORD_END')

        if not record_pass:
            all_pass = False

    print(
        'NATIVE_KEYWORDBLOCK_FREEZE_'
        'BASELINE_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'NATIVE_KEYWORDBLOCK_FREEZE_'
        'BASELINE_AUDIT_END')

    if not all_pass:
        raise SourceFreezePreflightError(
            'NATIVE_KEYWORDBLOCK_'
            'FREEZE_BASELINE_FAILED')

    return True


def audit_fixed_hash_file(
        label,
        path,
        expected_sha256):

    set_context(
        'AUDIT_FIXED_HASH_FILE',
        path,
        'NONE',
        'NONE',
        label)

    signature = (
        file_signature(
            path))
    hash_match = (
        signature[
            'exists'] and
        signature[
            'sha256'] ==
        expected_sha256)

    print(
        'FIXED_HASH_SOURCE_RECORD_BEGIN')
    print('SOURCE_LABEL=%s' % (
        label))
    print('SOURCE_PATH=%s' % (
        path))
    print('SOURCE_FILE_PRESENT=%s' % (
        yes_no(
            signature[
                'exists'])))
    print('SOURCE_SIZE_BYTES=%d' % (
        signature[
            'size']))
    print('SOURCE_SHA256=%s' % (
        signature[
            'sha256']))
    print('EXPECTED_SHA256=%s' % (
        expected_sha256))
    print('SOURCE_SHA256_MATCH=%s' % (
        yes_no(
            hash_match)))
    print(
        'FIXED_HASH_SOURCE_RECORD_END')

    return hash_match


def audit_locked_source_files():
    print(
        'LOCKED_SOURCE_FILE_AUDIT_BEGIN')

    checks = (
        audit_fixed_hash_file(
            'MODULE_6_FINAL_SCRIPT',
            MODULE_6_FINAL_SCRIPT_PATH,
            EXPECTED_MODULE_6_FINAL_SCRIPT_SHA256),
        audit_fixed_hash_file(
            'T120_NATIVE_CANONICAL_INPUT',
            T120_NATIVE_CANONICAL_PATH,
            EXPECTED_T120_NATIVE_CANONICAL_SHA256),
        audit_fixed_hash_file(
            'T360_NATIVE_CANONICAL_INPUT',
            T360_NATIVE_CANONICAL_PATH,
            EXPECTED_T360_NATIVE_CANONICAL_SHA256),
        audit_fixed_hash_file(
            'T360_ANALYSIS_CANONICAL_INPUT',
            T360_ANALYSIS_CANONICAL_PATH,
            EXPECTED_T360_ANALYSIS_CANONICAL_SHA256),
    )

    contract = (
        checks[0] and
        checks[1] and
        checks[2] and
        checks[3])

    print(
        'LOCKED_SOURCE_FILE_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'LOCKED_SOURCE_FILE_AUDIT_END')

    if not contract:
        raise SourceFreezePreflightError(
            'LOCKED_SOURCE_FILE_'
            'CONTRACT_FAILED')

    return True


def audit_legacy_freeze_text():
    set_context(
        'AUDIT_LEGACY_FREEZE_TEXT',
        LEGACY_FREEZE_TEXT_PATH,
        'NONE',
        'NONE',
        'TEXT_MARKERS')

    print(
        'LEGACY_FREEZE_TEXT_AUDIT_BEGIN')

    signature = (
        file_signature(
            LEGACY_FREEZE_TEXT_PATH))

    print('LEGACY_FREEZE_TEXT_PATH=%s' % (
        LEGACY_FREEZE_TEXT_PATH))
    print('LEGACY_FREEZE_TEXT_PRESENT=%s' % (
        yes_no(
            signature[
                'exists'])))
    print('LEGACY_FREEZE_TEXT_SIZE_BYTES=%d' % (
        signature[
            'size']))
    print('LEGACY_FREEZE_TEXT_SHA256=%s' % (
        signature[
            'sha256']))

    if not signature[
            'exists']:

        raise SourceFreezePreflightError(
            'LEGACY_FREEZE_TEXT_MISSING')

    data = read_file_bytes(
        LEGACY_FREEZE_TEXT_PATH)
    text, encoding_name = (
        decode_text_bytes(
            data))

    print(
        'LEGACY_FREEZE_TEXT_DECODE_ENCODING=%s' % (
            encoding_name))

    all_markers_present = True

    for marker in (
            LEGACY_TEXT_REQUIRED_MARKERS):

        present = (
            marker in text)

        print(
            'LEGACY_TEXT_MARKER=%s|PRESENT=%s' % (
                marker,
                yes_no(
                    present)))

        if not present:
            all_markers_present = False

    module_pass_marker_count = 0

    for marker in (
            MODULE_PASS_LOCK):

        if marker in text:
            module_pass_marker_count += 1

    legacy_source_freeze_false = (
        'SOURCE_FREEZE_PASS=False' in
        text)
    legacy_source_freeze_true = (
        'SOURCE_FREEZE_PASS=True' in
        text)

    print(
        'LEGACY_MODULE_PASS_MARKER_COUNT=%d' % (
            module_pass_marker_count))
    print(
        'LEGACY_SOURCE_FREEZE_FALSE_PRESENT=%s' % (
            yes_no(
                legacy_source_freeze_false)))
    print(
        'LEGACY_SOURCE_FREEZE_TRUE_PRESENT=%s' % (
            yes_no(
                legacy_source_freeze_true)))

    legacy_classification = (
        'STALE_BY_DESIGN_REQUIRES_REGENERATION')

    if not all_markers_present:
        legacy_classification = (
            'INCOMPLETE_LEGACY_MANIFEST_'
            'REQUIRES_REVIEW')
    elif legacy_source_freeze_true:
        legacy_classification = (
            'UNEXPECTED_PREEXISTING_TRUE_'
            'REQUIRES_REVIEW')

    print(
        'LEGACY_SOURCE_FREEZE_MANIFEST_'
        'CLASSIFICATION=%s' % (
            legacy_classification))
    print(
        'LEGACY_FREEZE_TEXT_REQUIRED_'
        'CONTRACT=%s' % (
            yes_no(
                all_markers_present and
                legacy_source_freeze_false and
                not legacy_source_freeze_true)))
    print(
        'LEGACY_FREEZE_TEXT_AUDIT_END')

    contract = (
        all_markers_present and
        legacy_source_freeze_false and
        not legacy_source_freeze_true)

    if not contract:
        raise SourceFreezePreflightError(
            'LEGACY_FREEZE_TEXT_'
            'CONTRACT_FAILED')

    return {
        'sha256':
            signature[
                'sha256'],
        'size':
            signature[
                'size'],
        'encoding':
            encoding_name,
        'module_pass_marker_count':
            module_pass_marker_count,
        'classification':
            legacy_classification,
        'contract':
            contract,
    }


def audit_legacy_freeze_pickle():
    set_context(
        'AUDIT_LEGACY_FREEZE_PICKLE',
        LEGACY_FREEZE_PICKLE_PATH,
        'NONE',
        'NONE',
        'SAFE_OPCODE_PARSE')

    print(
        'LEGACY_FREEZE_PICKLE_AUDIT_BEGIN')

    signature = (
        file_signature(
            LEGACY_FREEZE_PICKLE_PATH))

    print('LEGACY_FREEZE_PICKLE_PATH=%s' % (
        LEGACY_FREEZE_PICKLE_PATH))
    print('LEGACY_FREEZE_PICKLE_PRESENT=%s' % (
        yes_no(
            signature[
                'exists'])))
    print('LEGACY_FREEZE_PICKLE_SIZE_BYTES=%d' % (
        signature[
            'size']))
    print('LEGACY_FREEZE_PICKLE_SHA256=%s' % (
        signature[
            'sha256']))

    if not signature[
            'exists']:

        raise SourceFreezePreflightError(
            'LEGACY_FREEZE_PICKLE_MISSING')

    data = read_file_bytes(
        LEGACY_FREEZE_PICKLE_PATH)

    opcode_count = 0
    stop_count = 0
    global_opcode_count = 0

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

            global_opcode_count += 1

    opcode_parse_pass = (
        opcode_count > 0 and
        stop_count == 1)

    print(
        'PICKLE_OPCODE_COUNT=%d' % (
            opcode_count))
    print(
        'PICKLE_STOP_OPCODE_COUNT=%d' % (
            stop_count))
    print(
        'PICKLE_CONSTRUCTOR_STYLE_OPCODE_COUNT=%d' % (
            global_opcode_count))
    print(
        'PICKLE_OPCODE_PARSE=%s' % (
            'PASS'
            if opcode_parse_pass
            else
            'FAIL'))
    print(
        'PICKLE_DESERIALIZATION_ATTEMPTED=NO')
    print(
        'PICKLE_SEMANTIC_CONTENT_AUDITED=NO')
    print(
        'LEGACY_FREEZE_PICKLE_AUDIT_END')

    if not opcode_parse_pass:
        raise SourceFreezePreflightError(
            'LEGACY_FREEZE_PICKLE_'
            'OPCODE_PARSE_FAILED')

    return {
        'sha256':
            signature[
                'sha256'],
        'size':
            signature[
                'size'],
        'opcode_count':
            opcode_count,
        'constructor_style_opcode_count':
            global_opcode_count,
        'contract':
            opcode_parse_pass,
    }


def evaluate_preflight_contracts(
        environment_pass,
        native_baseline_pass,
        source_file_pass,
        legacy_text_result,
        legacy_pickle_result):

    print(
        'SOURCE_FREEZE_FINALIZATION_'
        'PREFLIGHT_SUMMARY_BEGIN')

    required_pass = (
        environment_pass and
        native_baseline_pass and
        source_file_pass and
        legacy_text_result[
            'contract'] and
        legacy_pickle_result[
            'contract'])

    print('MODULE_PASS_LOCK='
          'MODULE_1;MODULE_2;MODULE_3;'
          'MODULE_4;MODULE_5;MODULE_6')
    print('MODULE_PASS_LOCK_SOURCE='
          'LATEST_COMPLETE_RUNTIME_LOG_CHAIN')
    print('MODULE_1_TO_MODULE_6_PASS=YES')
    print('MODULE_6_RERUN_REQUIRED=NO')
    print('LEGACY_STAGE0B_FREEZE_ARTIFACTS_PRESENT=YES')
    print('LEGACY_STAGE0B_FREEZE_TEXT_SHA256=%s' % (
        legacy_text_result[
            'sha256']))
    print('LEGACY_STAGE0B_FREEZE_PICKLE_SHA256=%s' % (
        legacy_pickle_result[
            'sha256']))
    print('LEGACY_FREEZE_MANIFEST_REUSE_AS_FINAL=NO')
    print('LEGACY_FREEZE_MANIFEST_REGENERATION_REQUIRED=YES')
    print(
        'SOURCE_FREEZE_FINALIZATION_PREFLIGHT_'
        'REQUIRED_CONTRACTS_PASS=%s' % (
            yes_no(
                required_pass)))
    print(
        'SOURCE_FREEZE_FINALIZATION_WRITER_'
        'GENERATION_AUTHORIZED=%s' % (
            yes_no(
                required_pass)))
    print(
        'SOURCE_FREEZE_FINALIZATION_WRITER_'
        'RUN_AUTHORIZED=NO')
    print(
        'SOURCE_FREEZE_FINALIZATION_OUTPUT_'
        'WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')

    if required_pass:
        print(
            'NEXT_STEP=GENERATE_SOURCE_FREEZE_'
            'FINALIZATION_WRITER')
    else:
        print(
            'NEXT_STEP=STOP_AND_REVIEW_SOURCE_'
            'FREEZE_PREFLIGHT_FAILURE')

    print(
        'SOURCE_FREEZE_FINALIZATION_'
        'PREFLIGHT_SUMMARY_END')

    return required_pass


def print_failure_context():
    print(
        'SOURCE_FREEZE_FINALIZATION_'
        'PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_PATH=%s' % (
        CURRENT_PATH))
    print('FAILED_MODEL_LABEL=%s' % (
        CURRENT_MODEL_LABEL))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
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

        environment_pass = (
            validate_environment())
        native_baseline_pass = (
            audit_native_keywordblock_baselines())
        source_file_pass = (
            audit_locked_source_files())
        legacy_text_result = (
            audit_legacy_freeze_text())
        legacy_pickle_result = (
            audit_legacy_freeze_pickle())

        required_pass = (
            evaluate_preflight_contracts(
                environment_pass,
                native_baseline_pass,
                source_file_pass,
                legacy_text_result,
                legacy_pickle_result))

        after_snapshot = (
            capture_snapshot())
        read_only_pass = (
            compare_snapshots(
                before_snapshot,
                after_snapshot))

        print(
            'SOURCE_FREEZE_FINALIZATION_'
            'PREFLIGHT_READ_ONLY_INVARIANTS=%s' % (
                'PASS'
                if read_only_pass
                else
                'FAIL'))

        if not read_only_pass:
            raise SourceFreezePreflightError(
                'SOURCE_FREEZE_PREFLIGHT_'
                'READ_ONLY_INVARIANTS_FAILED')

        if not required_pass:
            raise SourceFreezePreflightError(
                'SOURCE_FREEZE_PREFLIGHT_'
                'REQUIRED_CONTRACTS_FAILED')

        print(
            'SOURCE_FREEZE_FINALIZATION_'
            'PREFLIGHT_COMPLETED_SUCCESSFULLY')
        print(
            'SOURCE_FREEZE_FINALIZATION_PREFLIGHT_'
            'REQUIRED_CONTRACTS_PASS=YES')
        print(
            'SOURCE_FREEZE_FINALIZATION_WRITER_'
            'GENERATION_AUTHORIZED=YES')
        print(
            'SOURCE_FREEZE_FINALIZATION_WRITER_'
            'RUN_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print(
            'SOURCE_FREEZE_FINALIZATION_'
            'PREFLIGHT_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure_context()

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
            'SOURCE_FREEZE_FINALIZATION_PREFLIGHT_'
            'FINAL_STATUS=FAILED_SAFE')
        print(
            'SOURCE_FREEZE_FINALIZATION_WRITER_'
            'GENERATION_AUTHORIZED=NO')
        print(
            'SOURCE_FREEZE_FINALIZATION_WRITER_'
            'RUN_AUTHORIZED=NO')
        print(
            'SOURCE_FREEZE_FINALIZATION_OUTPUT_'
            'WRITE_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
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

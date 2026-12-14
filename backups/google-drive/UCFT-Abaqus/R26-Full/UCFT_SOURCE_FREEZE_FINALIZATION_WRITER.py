# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import pickle
import pickletools
import time
import traceback


SCRIPT_NAME = (
    'UCFT_SOURCE_FREEZE_FINALIZATION_'
    'WRITER.py')
SCRIPT_REVISION = 1
SCRIPT_BUILD_MARKER = (
    'UCFT_SOURCE_FREEZE_FINALIZATION_WRITER_R1_'
    'TWO_NEW_ARTIFACTS_NO_LEGACY_OVERWRITE')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')

FINAL_TEXT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE_FINAL.txt')
FINAL_PICKLE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE_FINAL.pkl')

TEMP_TEXT_PATH = (
    FINAL_TEXT_PATH + '.tmp')
TEMP_PICKLE_PATH = (
    FINAL_PICKLE_PATH + '.tmp')

LEGACY_TEXT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE.txt')
LEGACY_PICKLE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE.pkl')

MODULE_6_FINAL_SCRIPT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
    r'LOAD_OUTPUT_CONTRACT_AUDIT.py')
SOURCE_FREEZE_PREFLIGHT_REV3_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_SOURCE_FREEZE_FINALIZATION_'
    r'PREFLIGHT_AUDIT_REV3.py')

T120_NATIVE_CANONICAL_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp')
T360_NATIVE_CANONICAL_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp')
T360_ANALYSIS_CANONICAL_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\Job_UCFT_T360_GS_EXPLICIT.inp')

LOCKED_FILE_SPECS = (
    (
        'MODULE_6_FINAL_SCRIPT',
        MODULE_6_FINAL_SCRIPT_PATH,
        151717,
        '348149a8f4ad33326b2050eae1f644fb'
        '3bfa507f606a5f99bb5d57d22447c539',
    ),
    (
        'SOURCE_FREEZE_PREFLIGHT_REV3',
        SOURCE_FREEZE_PREFLIGHT_REV3_PATH,
        46168,
        '1b1858f50086eda3ce00d81ef3e6ffdd'
        '60ca243c59037ce357b0d8227f574a65',
    ),
    (
        'T120_NATIVE_CANONICAL_INPUT',
        T120_NATIVE_CANONICAL_PATH,
        2520741,
        '38a6c82fce9fce7d85134bafe9595bb4'
        '164527eddba452990fd7207de850c173',
    ),
    (
        'T360_NATIVE_CANONICAL_INPUT',
        T360_NATIVE_CANONICAL_PATH,
        2114793,
        'bf5c21d85c52ee5c67d926ea9b144f7'
        '263c34191b03aa8daf064258e8014f8d1',
    ),
    (
        'T360_ANALYSIS_CANONICAL_INPUT',
        T360_ANALYSIS_CANONICAL_PATH,
        2105490,
        '3468bc298654d681b94485ed0e9367e9'
        '5a72825d98aaa3c3292cbdc8d78ce7d4',
    ),
    (
        'LEGACY_STAGE0B_TEXT',
        LEGACY_TEXT_PATH,
        3405,
        '269d93d8016bb27528df1ffb725ec2d0'
        '2c15586488c06f7ded9f84b546007dfd',
    ),
    (
        'LEGACY_STAGE0B_PICKLE',
        LEGACY_PICKLE_PATH,
        4303191,
        'f93f5d210a6ef0f534849eb88908905d'
        'f2a8b47dc70741e56f7a90a8c6841740',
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

TEMPORARY_EXPORT_JOB_NAMES = (
    'UCFT_T120_NATIVE_CANONICAL_EXPORT',
    'UCFT_T360_NATIVE_CANONICAL_EXPORT',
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

MODULE_PASS_LOCK = (
    'MODULE_1=PASS',
    'MODULE_2=PASS',
    'MODULE_3=PASS',
    'MODULE_4=PASS',
    'MODULE_5=PASS',
    'MODULE_6=PASS',
)

PICKLE_PROTOCOL = 2
MANIFEST_SCHEMA_VERSION = 1

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_PATH = 'NONE'
CURRENT_DETAIL = 'NONE'

CREATED_TEMP_PATHS = []
COMMITTED_FINAL_PATHS = []


class SourceFreezeFinalizationWriterError(Exception):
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
    exists = os.path.isfile(
        path)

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
        (
            'parts',
            sorted_keys(
                model.parts),
        ),
        (
            'materials',
            sorted_keys(
                model.materials),
        ),
        (
            'sections',
            sorted_keys(
                model.sections),
        ),
        (
            'constraints',
            sorted_keys(
                model.constraints),
        ),
        (
            'interactions',
            sorted_keys(
                model.interactions),
        ),
        (
            'interaction_properties',
            sorted_keys(
                model.interactionProperties),
        ),
        (
            'amplitudes',
            sorted_keys(
                model.amplitudes),
        ),
        (
            'boundary_conditions',
            sorted_keys(
                model.boundaryConditions),
        ),
        (
            'loads',
            sorted_keys(
                model.loads),
        ),
        (
            'steps',
            sorted_keys(
                model.steps),
        ),
        (
            'field_output_requests',
            sorted_keys(
                model.fieldOutputRequests),
        ),
        (
            'history_output_requests',
            sorted_keys(
                model.historyOutputRequests),
        ),
        (
            'assembly_instances',
            sorted_keys(
                assembly.instances),
        ),
        (
            'assembly_sets',
            sorted_keys(
                assembly.sets),
        ),
        (
            'assembly_surfaces',
            sorted_keys(
                assembly.surfaces),
        ),
    )


def capture_model_snapshot():
    records = []

    for model_label, model_name in (
            TARGET_MODELS):

        if model_name not in (
                mdb.models.keys()):

            records.append(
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

        records.append(
            (
                model_label,
                model_name,
                repository_signature(
                    model),
                keyword_snapshot,
            ))

    return tuple(
        records)


def capture_protected_snapshot():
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
        'model_snapshot':
            capture_model_snapshot(),
        'locked_files':
            tuple(
                locked_files),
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
                'model_snapshot'] ==
            after_snapshot[
                'model_snapshot'],
        ),
        (
            'LOCKED_SOURCE_FILES_UNCHANGED',
            before_snapshot[
                'locked_files'] ==
            after_snapshot[
                'locked_files'],
        ),
    )

    all_pass = True

    print(
        'SOURCE_FREEZE_WRITER_'
        'PROTECTED_INVARIANT_COMPARISON_BEGIN')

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
        'SOURCE_FREEZE_WRITER_'
        'PROTECTED_INVARIANT_COMPARISON_END')

    return all_pass


def validate_environment_and_output_absence():
    set_context(
        'VALIDATE_ENVIRONMENT_AND_OUTPUT_ABSENCE',
        'NONE',
        'EXACT_PATH_MODELS_JOBS_AND_NEW_OUTPUTS')

    print(
        'SOURCE_FREEZE_WRITER_'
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

    jobs_absent = True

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
            jobs_absent = False

    output_paths = (
        FINAL_TEXT_PATH,
        FINAL_PICKLE_PATH,
        TEMP_TEXT_PATH,
        TEMP_PICKLE_PATH,
    )
    outputs_absent = True

    for path in output_paths:
        absent = (
            not os.path.exists(
                path))

        print(
            'NEW_OUTPUT_TARGET=%s|ABSENT=%s' % (
                path,
                yes_no(
                    absent)))

        if not absent:
            outputs_absent = False

    contract = (
        cae_match and
        cwd_match and
        models_present and
        jobs_absent and
        outputs_absent)

    print(
        'SOURCE_FREEZE_WRITER_'
        'ENVIRONMENT_VALIDATION_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'SOURCE_FREEZE_WRITER_'
        'ENVIRONMENT_VALIDATION_END')

    if not contract:
        raise SourceFreezeFinalizationWriterError(
            'ENVIRONMENT_OR_OUTPUT_ABSENCE_'
            'CONTRACT_FAILED')

    return True


def validate_locked_files():
    set_context(
        'VALIDATE_LOCKED_FILES',
        'NONE',
        'EXACT_SIZE_AND_SHA256')

    print(
        'SOURCE_FREEZE_WRITER_'
        'LOCKED_FILE_VALIDATION_BEGIN')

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
        'SOURCE_FREEZE_WRITER_'
        'LOCKED_FILE_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'SOURCE_FREEZE_WRITER_'
        'LOCKED_FILE_VALIDATION_END')

    if not all_pass:
        raise SourceFreezeFinalizationWriterError(
            'LOCKED_FILE_CONTRACT_FAILED')

    return True


def validate_native_keywordblock_baselines():
    set_context(
        'VALIDATE_NATIVE_KEYWORDBLOCK_BASELINES',
        'NONE',
        'FIXED_RECOVERY_BASELINES')

    print(
        'SOURCE_FREEZE_WRITER_'
        'NATIVE_KEYWORDBLOCK_VALIDATION_BEGIN')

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
        print(
            'EDITED=%d|EXPECTED=%d|MATCH=%s' % (
                actual[
                    'edited'],
                expected[
                    'edited'],
                yes_no(
                    edited_match)))
        print(
            'LAST_SYNCH_COUNT=%.12g|EXPECTED=%.12g|'
            'TOLERANCE=%.12g|MATCH=%s' % (
                actual[
                    'last_synch_count'],
                expected[
                    'last_synch_count'],
                expected[
                    'last_synch_tolerance'],
                yes_no(
                    synch_match)))
        print(
            'SIEBLOCK_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
                actual[
                    'sieblock_count'],
                expected[
                    'sieblock_count'],
                yes_no(
                    count_match)))
        print(
            'SEQUENCE_SHA256=%s|EXPECTED=%s|MATCH=%s' % (
                actual[
                    'sequence_sha256'],
                expected[
                    'sequence_sha256'],
                yes_no(
                    sequence_match)))
        print(
            'CLOAD_DLOAD_DSLOAD=%d;%d;%d|'
            'EXPECTED=%d;%d;%d|MATCH=%s' % (
                actual[
                    'cload_count'],
                actual[
                    'dload_count'],
                actual[
                    'dsload_count'],
                expected[
                    'cload_count'],
                expected[
                    'dload_count'],
                expected[
                    'dsload_count'],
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
        'SOURCE_FREEZE_WRITER_'
        'NATIVE_KEYWORDBLOCK_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'SOURCE_FREEZE_WRITER_'
        'NATIVE_KEYWORDBLOCK_VALIDATION_END')

    if not all_pass:
        raise SourceFreezeFinalizationWriterError(
            'NATIVE_KEYWORDBLOCK_'
            'CONTRACT_FAILED')

    return True


def build_locked_file_manifest_records():
    records = []

    for label, path, expected_size, expected_hash in (
            LOCKED_FILE_SPECS):

        records.append(
            (
                (
                    'label',
                    label,
                ),
                (
                    'path',
                    path,
                ),
                (
                    'size_bytes',
                    expected_size,
                ),
                (
                    'sha256',
                    expected_hash,
                ),
            ))

    return tuple(
        records)


def build_model_manifest_records():
    records = []

    for model_label, model_name in (
            TARGET_MODELS):

        model = (
            mdb.models[
                model_name])
        record = [
            (
                'model_label',
                model_label,
            ),
            (
                'model_name',
                model_name,
            ),
            (
                'repository_signature',
                repository_signature(
                    model),
            ),
        ]

        if model_label in (
                'T120_NATIVE',
                'T360_NATIVE'):

            keyword_snapshot = (
                keyword_block_snapshot(
                    model))
            record.append(
                (
                    'keywordblock_snapshot',
                    (
                        (
                            'edited',
                            keyword_snapshot[
                                'edited'],
                        ),
                        (
                            'last_synch_count',
                            keyword_snapshot[
                                'last_synch_count'],
                        ),
                        (
                            'sieblock_count',
                            keyword_snapshot[
                                'sieblock_count'],
                        ),
                        (
                            'sequence_sha256',
                            keyword_snapshot[
                                'sequence_sha256'],
                        ),
                        (
                            'cload_count',
                            keyword_snapshot[
                                'cload_count'],
                        ),
                        (
                            'dload_count',
                            keyword_snapshot[
                                'dload_count'],
                        ),
                        (
                            'dsload_count',
                            keyword_snapshot[
                                'dsload_count'],
                        ),
                    ),
                ))

        records.append(
            tuple(
                record))

    return tuple(
        records)


def writer_script_runtime_signature():
    runtime_path = (
        os.path.join(
            os.getcwd(),
            SCRIPT_NAME))

    signature = file_signature(
        runtime_path)

    return (
        (
            'path',
            runtime_path,
        ),
        (
            'exists',
            signature[
                'exists'],
        ),
        (
            'size_bytes',
            signature[
                'size'],
        ),
        (
            'sha256',
            signature[
                'sha256'],
        ),
    )


def build_manifest():
    created_time = (
        time.strftime(
            '%Y-%m-%d %H:%M:%S'))

    manifest = (
        (
            'schema_name',
            'UCFT_NATIVE_REBUILD_SOURCE_FREEZE_FINAL',
        ),
        (
            'schema_version',
            MANIFEST_SCHEMA_VERSION,
        ),
        (
            'created_local_time',
            created_time,
        ),
        (
            'writer_script',
            writer_script_runtime_signature(),
        ),
        (
            'cae_path',
            EXPECTED_CAE_PATH,
        ),
        (
            'working_directory',
            EXPECTED_WORKING_DIRECTORY,
        ),
        (
            'module_pass_lock',
            MODULE_PASS_LOCK,
        ),
        (
            'module_6_rerun_required',
            False,
        ),
        (
            'source_freeze_preflight_revision_3_pass',
            True,
        ),
        (
            'source_freeze_pass',
            True,
        ),
        (
            'source_freeze_finalization_completed',
            True,
        ),
        (
            'legacy_stage0b_classification',
            'HISTORICAL_FAILED_SAFE_SUPERSEDED',
        ),
        (
            'legacy_manifest_reuse_as_final',
            False,
        ),
        (
            'legacy_pickle_reuse_as_final',
            False,
        ),
        (
            'locked_source_files',
            build_locked_file_manifest_records(),
        ),
        (
            'models',
            build_model_manifest_records(),
        ),
        (
            'safety_contract',
            (
                (
                    'model_modified',
                    False,
                ),
                (
                    'assembly_modified',
                    False,
                ),
                (
                    'keywordblock_synch_versions',
                    False,
                ),
                (
                    'mdb_saved',
                    False,
                ),
                (
                    'job_submitted',
                    False,
                ),
                (
                    'abaqus_input_written',
                    False,
                ),
                (
                    'legacy_file_overwritten',
                    False,
                ),
                (
                    'legacy_file_deleted',
                    False,
                ),
            ),
        ),
        (
            'stage1_readiness_preflight_generation_authorized',
            True,
        ),
        (
            'stage1_readiness_preflight_run_authorized',
            False,
        ),
        (
            'stage1_ready_after_manual_cleanup',
            False,
        ),
        (
            'stage1_build_authorized_now',
            False,
        ),
    )

    return (
        manifest,
        created_time)


def validate_pickle_bytes(
        pickle_bytes):

    opcode_count = 0
    stop_count = 0
    constructor_style_count = 0

    for opcode, argument, position in (
            pickletools.genops(
                pickle_bytes)):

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
        stop_count == 1)

    return {
        'opcode_count':
            opcode_count,
        'stop_count':
            stop_count,
        'constructor_style_count':
            constructor_style_count,
        'contract':
            contract,
    }


def build_text_bytes(
        manifest,
        created_time,
        pickle_hash,
        pickle_size):

    separator = (
        '=' * 118)
    dash = (
        '-' * 118)
    lines = []

    lines.append(
        separator)
    lines.append(
        'UCFT T120/T360 NATIVE REBUILD SOURCE FREEZE - FINAL')
    lines.append(
        'Created local time: %s' % (
            created_time))
    lines.append(
        separator)
    lines.append('')
    lines.append(
        'FINALIZATION CONTRACT')
    lines.append(
        dash)
    lines.append(
        'Schema name: '
        'UCFT_NATIVE_REBUILD_SOURCE_FREEZE_FINAL')
    lines.append(
        'Schema version: %d' % (
            MANIFEST_SCHEMA_VERSION))
    lines.append(
        'Writer script: %s' % (
            SCRIPT_NAME))
    lines.append(
        'CAE path: %s' % (
            EXPECTED_CAE_PATH))
    lines.append(
        'Working directory: %s' % (
            EXPECTED_WORKING_DIRECTORY))
    lines.append('')
    lines.append(
        'MODULE PASS LOCK')
    lines.append(
        dash)

    for marker in MODULE_PASS_LOCK:
        lines.append(
            marker)

    lines.append(
        'MODULE_6_RERUN_REQUIRED = False')
    lines.append('')
    lines.append(
        'MACHINE CONTRACT')
    lines.append(
        dash)
    lines.append(
        'Machine contract: Python pickle protocol %d' % (
            PICKLE_PROTOCOL))
    lines.append(
        'Machine contract path: %s' % (
            FINAL_PICKLE_PATH))
    lines.append(
        'Machine contract bytes: %d' % (
            pickle_size))
    lines.append(
        'Machine contract SHA-256: %s' % (
            pickle_hash))
    lines.append(
        'Pickle opcode parse: PASS')
    lines.append(
        'Pickle deserialization during write: NO')
    lines.append('')
    lines.append(
        'LOCKED SOURCE FILES')
    lines.append(
        dash)

    for label, path, size, digest in (
            LOCKED_FILE_SPECS):

        lines.append(
            '%s path: %s' % (
                label,
                path))
        lines.append(
            '%s bytes: %d' % (
                label,
                size))
        lines.append(
            '%s SHA-256: %s' % (
                label,
                digest))

    lines.append('')
    lines.append(
        'NATIVE KEYWORDBLOCK BASELINES')
    lines.append(
        dash)

    for model_label in (
            'T120_NATIVE',
            'T360_NATIVE'):

        expected = (
            EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES[
                model_label])
        lines.append(
            '%s model: %s' % (
                model_label,
                expected[
                    'model_name']))
        lines.append(
            '%s edited: %d' % (
                model_label,
                expected[
                    'edited']))
        lines.append(
            '%s lastSynchCount: %.12g' % (
                model_label,
                expected[
                    'last_synch_count']))
        lines.append(
            '%s sieBlocks: %d' % (
                model_label,
                expected[
                    'sieblock_count']))
        lines.append(
            '%s sequence SHA-256: %s' % (
                model_label,
                expected[
                    'sequence_sha256']))
        lines.append(
            '%s CLOAD/DLOAD/DSLOAD: %d/%d/%d' % (
                model_label,
                expected[
                    'cload_count'],
                expected[
                    'dload_count'],
                expected[
                    'dsload_count']))

    lines.append('')
    lines.append(
        'LEGACY STAGE 0B')
    lines.append(
        dash)
    lines.append(
        'Legacy classification: '
        'HISTORICAL_FAILED_SAFE_SUPERSEDED')
    lines.append(
        'Legacy manifest reuse as final: NO')
    lines.append(
        'Legacy pickle reuse as final: NO')
    lines.append(
        'Legacy final-file overwrite: NO')
    lines.append('')
    lines.append(
        'SAFETY')
    lines.append(
        dash)
    lines.append(
        'MODEL_MODIFIED = False')
    lines.append(
        'ASSEMBLY_MODIFIED = False')
    lines.append(
        'KEYWORDBLOCK_SYNCH_VERSIONS = False')
    lines.append(
        'MDB_SAVED = False')
    lines.append(
        'JOB_SUBMITTED = False')
    lines.append(
        'ABAQUS_INPUT_WRITTEN = False')
    lines.append(
        'LEGACY_FILE_OVERWRITTEN = False')
    lines.append(
        'LEGACY_FILE_DELETED = False')
    lines.append('')
    lines.append(
        'GATE')
    lines.append(
        dash)
    lines.append(
        'SOURCE_FREEZE_PREFLIGHT_REVISION_3_PASS = True')
    lines.append(
        'SOURCE_FREEZE_FINALIZATION_COMPLETED = True')
    lines.append(
        'SOURCE_FREEZE_PASS = True')
    lines.append(
        'STAGE1_READINESS_PREFLIGHT_GENERATION_AUTHORIZED = True')
    lines.append(
        'STAGE1_READINESS_PREFLIGHT_RUN_AUTHORIZED = False')
    lines.append(
        'STAGE1_READY_AFTER_MANUAL_CLEANUP = False')
    lines.append(
        'STAGE1_BUILD_AUTHORIZED_NOW = False')
    lines.append('')
    lines.append(
        'Final text and machine contract are new files.')
    lines.append(
        'The historical Stage-0B text and pickle remain unchanged.')
    lines.append(
        separator)

    text_value = (
        '\n'.join(
            lines) + '\n')

    return value_bytes(
        text_value)


def exclusive_write_bytes(
        path,
        data):

    set_context(
        'EXCLUSIVE_WRITE_TEMP_FILE',
        path,
        'OS_OPEN_O_EXCL')

    flags = (
        os.O_WRONLY |
        os.O_CREAT |
        os.O_EXCL)

    if os.name == 'nt':
        flags = (
            flags |
            os.O_BINARY)

    descriptor = os.open(
        path,
        flags,
        0o666)
    handle = os.fdopen(
        descriptor,
        'wb')

    try:
        handle.write(
            data)
        handle.flush()
    finally:
        handle.close()

    CREATED_TEMP_PATHS.append(
        path)


def verify_exact_file_bytes(
        path,
        expected_bytes):

    actual = read_file_bytes(
        path)

    return (
        actual ==
        expected_bytes and
        len(actual) ==
        len(expected_bytes) and
        sha256_bytes(
            actual) ==
        sha256_bytes(
            expected_bytes))


def safe_remove_created_temp(
        path,
        expected_bytes):

    if path not in CREATED_TEMP_PATHS:
        return False

    if not os.path.isfile(
            path):

        return True

    actual = read_file_bytes(
        path)

    if actual != expected_bytes:
        return False

    os.remove(
        path)

    return (
        not os.path.exists(
            path))


def cleanup_created_temp_files(
        temp_payloads):

    print(
        'SOURCE_FREEZE_WRITER_'
        'TEMP_CLEANUP_BEGIN')

    all_pass = True

    for path, expected_bytes in (
            temp_payloads):

        if path in CREATED_TEMP_PATHS:
            removed = (
                safe_remove_created_temp(
                    path,
                    expected_bytes))
        else:
            removed = (
                not os.path.exists(
                    path))

        print(
            'TEMP_PATH=%s|CLEAN=%s' % (
                path,
                yes_no(
                    removed)))

        if not removed:
            all_pass = False

    print(
        'SOURCE_FREEZE_WRITER_'
        'TEMP_CLEANUP=%s' % (
            'PASS'
            if all_pass
            else
            'FAIL'))
    print(
        'SOURCE_FREEZE_WRITER_'
        'TEMP_CLEANUP_END')

    return all_pass


def commit_temp_file(
        temp_path,
        final_path,
        expected_bytes):

    set_context(
        'COMMIT_TEMP_FILE',
        final_path,
        'ATOMIC_RENAME_NO_OVERWRITE_PREFLIGHT')

    if os.path.exists(
            final_path):

        raise SourceFreezeFinalizationWriterError(
            'FINAL_OUTPUT_ALREADY_EXISTS')

    if not verify_exact_file_bytes(
            temp_path,
            expected_bytes):

        raise SourceFreezeFinalizationWriterError(
            'TEMP_FILE_VERIFICATION_FAILED')

    os.rename(
        temp_path,
        final_path)
    COMMITTED_FINAL_PATHS.append(
        final_path)

    if not verify_exact_file_bytes(
            final_path,
            expected_bytes):

        raise SourceFreezeFinalizationWriterError(
            'FINAL_FILE_VERIFICATION_FAILED')


def print_header():
    print(
        'SOURCE_FREEZE_FINALIZATION_WRITER_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('PREVIOUS_GATE='
          'SOURCE_FREEZE_FINALIZATION_'
          'PREFLIGHT_REVISION_3_PASS')
    print(
        'SOURCE_FREEZE_FINALIZATION_WRITER_'
        'GENERATION_AUTHORIZED=YES')
    print(
        'USER_EXPLICIT_RUN_AUTHORIZATION_REQUIRED=YES')
    print(
        'SOURCE_FREEZE_FINALIZATION_WRITER_'
        'RUN_AUTHORIZED=NO')
    print(
        'SOURCE_FREEZE_FINALIZATION_OUTPUT_'
        'WRITE_AUTHORIZED=NO')
    print('AUTHORIZED_FINAL_TEXT_PATH=%s' % (
        FINAL_TEXT_PATH))
    print('AUTHORIZED_FINAL_PICKLE_PATH=%s' % (
        FINAL_PICKLE_PATH))
    print('AUTHORIZED_TEMP_TEXT_PATH=%s' % (
        TEMP_TEXT_PATH))
    print('AUTHORIZED_TEMP_PICKLE_PATH=%s' % (
        TEMP_PICKLE_PATH))
    print('OVERWRITE_EXISTING_FILE_AUTHORIZED=NO')
    print('LEGACY_FILE_OVERWRITE_AUTHORIZED=NO')
    print('LEGACY_FILE_DELETE_AUTHORIZED=NO')
    print('AUTHORIZED_FILE_CREATE_SCOPE='
          'TWO_TEMP_AND_TWO_FINAL_PATHS_ONLY')
    print('AUTHORIZED_FILE_RENAME_SCOPE='
          'TEMP_TO_CORRESPONDING_FINAL_ONLY')
    print('AUTHORIZED_FILE_DELETE_SCOPE='
          'SCRIPT_CREATED_HASH_MATCHED_TEMP_ONLY')
    print('FINAL_OUTPUT_DELETE_AUTHORIZED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('ASSEMBLY_MODIFICATION_ATTEMPTED=NO')
    print(
        'KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('ABAQUS_INPUT_WRITE_ATTEMPTED=NO')
    print('WORKING_DIRECTORY_CHANGE_ATTEMPTED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print(
        'STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_failure():
    print(
        'SOURCE_FREEZE_FINALIZATION_WRITER_FAILED')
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
    pickle_bytes = b''
    text_bytes = b''
    temp_payloads = ()

    print_header()

    try:
        before_snapshot = (
            capture_protected_snapshot())
        validate_environment_and_output_absence()
        validate_locked_files()
        validate_native_keywordblock_baselines()

        manifest, created_time = (
            build_manifest())
        pickle_bytes = pickle.dumps(
            manifest,
            protocol=PICKLE_PROTOCOL)
        pickle_validation = (
            validate_pickle_bytes(
                pickle_bytes))

        print(
            'FINAL_PICKLE_BUILD_BEGIN')
        print('PICKLE_PROTOCOL=%d' % (
            PICKLE_PROTOCOL))
        print('PICKLE_BYTES=%d' % (
            len(
                pickle_bytes)))
        print('PICKLE_SHA256=%s' % (
            sha256_bytes(
                pickle_bytes)))
        print('PICKLE_OPCODE_COUNT=%d' % (
            pickle_validation[
                'opcode_count']))
        print('PICKLE_STOP_COUNT=%d' % (
            pickle_validation[
                'stop_count']))
        print(
            'PICKLE_CONSTRUCTOR_STYLE_OPCODE_COUNT=%d' % (
                pickle_validation[
                    'constructor_style_count']))
        print('PICKLE_OPCODE_PARSE=%s' % (
            'PASS'
            if pickle_validation[
                'contract']
            else
            'FAIL'))
        print(
            'PICKLE_DESERIALIZATION_ATTEMPTED=NO')
        print(
            'FINAL_PICKLE_BUILD_END')

        if not pickle_validation[
                'contract']:

            raise SourceFreezeFinalizationWriterError(
                'PICKLE_BUILD_CONTRACT_FAILED')

        text_bytes = build_text_bytes(
            manifest,
            created_time,
            sha256_bytes(
                pickle_bytes),
            len(
                pickle_bytes))

        print(
            'FINAL_TEXT_BUILD_BEGIN')
        print('TEXT_BYTES=%d' % (
            len(
                text_bytes)))
        print('TEXT_SHA256=%s' % (
            sha256_bytes(
                text_bytes)))
        print('TEXT_ASCII_ONLY=%s' % (
            yes_no(
                all(
                    value < 128
                    for value in
                    bytearray(
                        text_bytes)))))
        print(
            'FINAL_TEXT_BUILD_END')

        if not all(
                value < 128
                for value in
                bytearray(
                    text_bytes)):

            raise SourceFreezeFinalizationWriterError(
                'FINAL_TEXT_NOT_ASCII')

        temp_payloads = (
            (
                TEMP_PICKLE_PATH,
                pickle_bytes,
            ),
            (
                TEMP_TEXT_PATH,
                text_bytes,
            ),
        )

        exclusive_write_bytes(
            TEMP_PICKLE_PATH,
            pickle_bytes)
        exclusive_write_bytes(
            TEMP_TEXT_PATH,
            text_bytes)

        temp_pickle_pass = (
            verify_exact_file_bytes(
                TEMP_PICKLE_PATH,
                pickle_bytes))
        temp_text_pass = (
            verify_exact_file_bytes(
                TEMP_TEXT_PATH,
                text_bytes))

        print(
            'TEMP_OUTPUT_VERIFICATION_BEGIN')
        print('TEMP_PICKLE_VERIFIED=%s' % (
            yes_no(
                temp_pickle_pass)))
        print('TEMP_TEXT_VERIFIED=%s' % (
            yes_no(
                temp_text_pass)))
        print(
            'TEMP_OUTPUT_VERIFICATION_END')

        if not (
                temp_pickle_pass and
                temp_text_pass):

            raise SourceFreezeFinalizationWriterError(
                'TEMP_OUTPUT_VERIFICATION_FAILED')

        commit_temp_file(
            TEMP_PICKLE_PATH,
            FINAL_PICKLE_PATH,
            pickle_bytes)
        commit_temp_file(
            TEMP_TEXT_PATH,
            FINAL_TEXT_PATH,
            text_bytes)

        final_pickle_signature = (
            file_signature(
                FINAL_PICKLE_PATH))
        final_text_signature = (
            file_signature(
                FINAL_TEXT_PATH))

        outputs_pass = (
            final_pickle_signature[
                'sha256'] ==
            sha256_bytes(
                pickle_bytes) and
            final_pickle_signature[
                'size'] ==
            len(
                pickle_bytes) and
            final_text_signature[
                'sha256'] ==
            sha256_bytes(
                text_bytes) and
            final_text_signature[
                'size'] ==
            len(
                text_bytes) and
            not os.path.exists(
                TEMP_PICKLE_PATH) and
            not os.path.exists(
                TEMP_TEXT_PATH))

        after_snapshot = (
            capture_protected_snapshot())
        protected_pass = (
            compare_protected_snapshots(
                before_snapshot,
                after_snapshot))

        print(
            'SOURCE_FREEZE_FINAL_OUTPUT_'
            'VERIFICATION_BEGIN')
        print('FINAL_PICKLE_PATH=%s' % (
            FINAL_PICKLE_PATH))
        print('FINAL_PICKLE_SIZE_BYTES=%d' % (
            final_pickle_signature[
                'size']))
        print('FINAL_PICKLE_SHA256=%s' % (
            final_pickle_signature[
                'sha256']))
        print('FINAL_TEXT_PATH=%s' % (
            FINAL_TEXT_PATH))
        print('FINAL_TEXT_SIZE_BYTES=%d' % (
            final_text_signature[
                'size']))
        print('FINAL_TEXT_SHA256=%s' % (
            final_text_signature[
                'sha256']))
        print('TEMP_PICKLE_ABSENT=%s' % (
            yes_no(
                not os.path.exists(
                    TEMP_PICKLE_PATH))))
        print('TEMP_TEXT_ABSENT=%s' % (
            yes_no(
                not os.path.exists(
                    TEMP_TEXT_PATH))))
        print('FINAL_OUTPUT_CONTRACT=%s' % (
            yes_no(
                outputs_pass)))
        print('PROTECTED_INVARIANTS=%s' % (
            yes_no(
                protected_pass)))
        print(
            'SOURCE_FREEZE_FINAL_OUTPUT_'
            'VERIFICATION_END')

        if not outputs_pass:
            raise SourceFreezeFinalizationWriterError(
                'FINAL_OUTPUT_CONTRACT_FAILED')

        if not protected_pass:
            raise SourceFreezeFinalizationWriterError(
                'PROTECTED_INVARIANTS_FAILED')

        print(
            'SOURCE_FREEZE_FINALIZATION_'
            'WRITER_COMPLETED_SUCCESSFULLY')
        print(
            'SOURCE_FREEZE_FINALIZATION_WRITER=PASS')
        print(
            'SOURCE_FREEZE_FINAL_OUTPUTS_AVAILABLE=YES')
        print(
            'SOURCE_FREEZE_FINAL_TEXT_SHA256=%s' % (
                final_text_signature[
                    'sha256']))
        print(
            'SOURCE_FREEZE_FINAL_PICKLE_SHA256=%s' % (
                final_pickle_signature[
                    'sha256']))
        print('SOURCE_FREEZE_PASS=True')
        print(
            'SOURCE_FREEZE_FINALIZATION_COMPLETED=True')
        print(
            'STAGE1_READINESS_PREFLIGHT_'
            'GENERATION_AUTHORIZED=YES')
        print(
            'STAGE1_READINESS_PREFLIGHT_'
            'RUN_AUTHORIZED=NO')
        print(
            'STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print(
            'NEXT_STEP=GENERATE_STAGE1_'
            'READINESS_PREFLIGHT')
        print(
            'SOURCE_FREEZE_FINALIZATION_WRITER_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure()

        temp_cleanup_pass = (
            cleanup_created_temp_files(
                temp_payloads))

        protected_pass = False

        if before_snapshot is not None:
            try:
                after_failure_snapshot = (
                    capture_protected_snapshot())
                protected_pass = (
                    compare_protected_snapshots(
                        before_snapshot,
                        after_failure_snapshot))
            except Exception:
                protected_pass = False

        final_text_exists = (
            os.path.exists(
                FINAL_TEXT_PATH))
        final_pickle_exists = (
            os.path.exists(
                FINAL_PICKLE_PATH))
        partial_final = (
            final_text_exists !=
            final_pickle_exists)

        print(
            'SOURCE_FREEZE_WRITER_FAILURE_'
            'SAFETY_BEGIN')
        print('TEMP_CLEANUP=%s' % (
            'PASS'
            if temp_cleanup_pass
            else
            'FAIL'))
        print('PROTECTED_INVARIANTS=%s' % (
            'PASS'
            if protected_pass
            else
            'NOT_PROVEN'))
        print('FINAL_TEXT_EXISTS=%s' % (
            yes_no(
                final_text_exists)))
        print('FINAL_PICKLE_EXISTS=%s' % (
            yes_no(
                final_pickle_exists)))
        print('PARTIAL_FINAL_OUTPUT=%s' % (
            yes_no(
                partial_final)))
        print(
            'FINAL_OUTPUT_DELETE_ATTEMPTED=NO')
        print(
            'SOURCE_FREEZE_WRITER_FAILURE_'
            'SAFETY_END')
        print(
            'SOURCE_FREEZE_FINALIZATION_WRITER=FAILED_SAFE')
        print('SOURCE_FREEZE_PASS=False')
        print(
            'STAGE1_READINESS_PREFLIGHT_'
            'GENERATION_AUTHORIZED=NO')
        print(
            'STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        no_final_outputs = (
            not final_text_exists and
            not final_pickle_exists)

        print('NO_FINAL_OUTPUTS_AFTER_FAILURE=%s' % (
            yes_no(
                no_final_outputs)))

        if (
                temp_cleanup_pass and
                protected_pass and
                no_final_outputs):

            print(
                'SCRIPT_END=NORMAL_AFTER_'
                'CONTROLLED_WRITE_FAILURE')
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_'
                'WITH_MANUAL_OUTPUT_REVIEW_REQUIRED')


main()

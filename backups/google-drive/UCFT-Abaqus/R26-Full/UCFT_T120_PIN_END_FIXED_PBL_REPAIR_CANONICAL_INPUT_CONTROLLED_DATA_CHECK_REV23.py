# -*- coding: ascii -*-
from abaqus import mdb
from abaqusConstants import ANALYSIS
from abaqusConstants import OFF

import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_T120_PIN_END_FIXED_PBL_REPAIR_CANONICAL_INPUT_'
    'CONTROLLED_DATA_CHECK_REV23.py'
)
SCRIPT_REVISION = 23
SCRIPT_BUILD_MARKER = (
    'UCFT_T120_R23_PBL_REPAIR_V3_CANONICAL_INPUT_'
    'JOBFROMINPUTFILE_DATACHECK_ONLY'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)
EXPECTED_SCRATCH_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test\new temp'
)

CANONICAL_INPUT_BASENAME = (
    'UCFT_T120_PARAMETRIC_PIN_END_FIXED_'
    'PBL_REPAIR_V3_CANONICAL_R21'
)
CANONICAL_INPUT_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    CANONICAL_INPUT_BASENAME + '.inp',
)
CANONICAL_SHA256_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    CANONICAL_INPUT_BASENAME + '.sha256.txt',
)

EXPECTED_CANONICAL_INPUT_SIZE = 1960498
EXPECTED_CANONICAL_INPUT_SHA256 = (
    '0a67f88890febaa41b71dda26cf129e6b8dcf8d4822310c7fa90919403aec9ff'
)
EXPECTED_CANONICAL_INPUT_LINE_COUNT = 41516

DATA_CHECK_JOB_NAME = (
    'UCFT_T120_PIN_END_FIXED_PBL_REPAIR_'
    'V3_CANONICAL_R21_DC_R23'
)
DATA_CHECK_MANIFEST_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '.evidence.sha256.txt',
)

DATA_CHECK_FILE_EXTENSIONS = (
    '.023',
    '.abq',
    '.cid',
    '.com',
    '.dat',
    '.inp',
    '.ipm',
    '.lck',
    '.log',
    '.mdl',
    '.msg',
    '.odb',
    '.pac',
    '.par',
    '.pes',
    '.pmg',
    '.prt',
    '.res',
    '.sim',
    '.sta',
    '.stt',
)

TEXT_DIAGNOSTIC_EXTENSIONS = (
    '.com',
    '.dat',
    '.log',
    '.msg',
    '.prt',
    '.sta',
)

ERROR_MARKERS = (
    '***ERROR',
    'ABAQUS ERROR',
    'EXITED WITH AN ERROR',
    'EXITED WITH ERRORS',
    'ERRORS ENCOUNTERED',
    'ABORTED DUE TO ERRORS',
    'ANALYSIS INPUT FILE PROCESSOR ABORTED',
    'TERMINATED DUE TO ERRORS',
    'ANALYSIS HAS BEEN TERMINATED',
    'A FATAL ERROR',
    '***FATAL',
)

WARNING_MARKERS = (
    '***WARNING',
    'ABAQUS WARNING',
)

PBL_OLD_FAILURE_MARKERS = (
    'ERRNODEEMBEDDEDNODE',
    (
        'NODES ON AN EMBEDDED ELEMENT '
        'DO NOT LIE IN ANY HOST ELEMENT'
    ),
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'

JOB_CREATED = False
JOB_SUBMITTED = False
JOB_WAIT_RETURNED = False
JOB_STATUS_TEXT = 'UNAVAILABLE'

CANONICAL_HASH_AFTER = 'UNAVAILABLE'
CANONICAL_SIZE_AFTER = -1

DIAGNOSTIC_ERROR_OCCURRENCE_COUNT = 0
DIAGNOSTIC_ERROR_UNIQUE_COUNT = 0
DIAGNOSTIC_WARNING_OCCURRENCE_COUNT = 0
DIAGNOSTIC_WARNING_UNIQUE_COUNT = 0
PBL_OLD_FAILURE_SIGNATURE_COUNT = 0
EVIDENCE_FILE_COUNT = 0

DATA_CHECK_EXECUTION_PASS = False
MANIFEST_CREATED = False


def text(value):
    try:
        return str(value)
    except Exception:
        try:
            return repr(value)
        except Exception:
            return '<UNPRINTABLE>'


def fail(message):
    raise RuntimeError(message)


def require(condition, message):
    if not condition:
        fail(message)


def set_context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT

    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(value)
        )
    )


def native_sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort(
        key=lambda item: text(item).upper()
    )
    return keys


def get_mdb_path():
    for member_name in (
            'pathName',
            'name'):
        try:
            value = getattr(
                mdb,
                member_name,
            )
        except Exception:
            continue

        if value:
            return text(value)

    return ''


def sha256_file(path):
    digest = hashlib.sha256()
    handle = open(
        path,
        'rb',
    )

    try:
        while True:
            chunk = handle.read(
                1048576
            )

            if not chunk:
                break

            digest.update(
                chunk
            )
    finally:
        handle.close()

    return digest.hexdigest()


def read_text_lines(path):
    handle = open(
        path,
        'r',
    )

    try:
        return tuple(
            handle.readlines()
        )
    finally:
        handle.close()


def exact_sidecar_expected_line():
    return (
        EXPECTED_CANONICAL_INPUT_SHA256 +
        '  ' +
        CANONICAL_INPUT_BASENAME +
        '.inp'
    )


def candidate_output_paths():
    paths = []

    for extension in DATA_CHECK_FILE_EXTENSIONS:
        paths.append(
            os.path.join(
                EXPECTED_WORKING_DIRECTORY,
                DATA_CHECK_JOB_NAME + extension,
            )
        )
        paths.append(
            os.path.join(
                EXPECTED_SCRATCH_DIRECTORY,
                DATA_CHECK_JOB_NAME + extension,
            )
        )

    paths.append(
        DATA_CHECK_MANIFEST_PATH
    )

    return tuple(
        paths
    )


def audit_preflight():
    set_context(
        'PREFLIGHT',
        DATA_CHECK_JOB_NAME,
    )

    actual_mdb_path = get_mdb_path()
    actual_cwd = os.getcwd()

    require(
        normalize_path(
            actual_mdb_path
        ) ==
        normalize_path(
            EXPECTED_CAE_PATH
        ),
        (
            'CAE_PATH_MISMATCH:ACTUAL=%s:EXPECTED=%s' % (
                actual_mdb_path,
                EXPECTED_CAE_PATH,
            )
        ),
    )
    require(
        normalize_path(
            actual_cwd
        ) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY
        ),
        (
            'CWD_MISMATCH:ACTUAL=%s:EXPECTED=%s' % (
                actual_cwd,
                EXPECTED_WORKING_DIRECTORY,
            )
        ),
    )
    require(
        os.path.isdir(
            EXPECTED_SCRATCH_DIRECTORY
        ),
        (
            'SCRATCH_DIRECTORY_NOT_PRESENT:%s' %
            EXPECTED_SCRATCH_DIRECTORY
        ),
    )
    require(
        os.access(
            EXPECTED_WORKING_DIRECTORY,
            os.R_OK,
        ),
        'WORKING_DIRECTORY_NOT_READABLE',
    )
    require(
        os.access(
            EXPECTED_WORKING_DIRECTORY,
            os.W_OK,
        ),
        'WORKING_DIRECTORY_NOT_WRITABLE',
    )
    require(
        os.access(
            EXPECTED_SCRATCH_DIRECTORY,
            os.R_OK,
        ),
        'SCRATCH_DIRECTORY_NOT_READABLE',
    )
    require(
        os.access(
            EXPECTED_SCRATCH_DIRECTORY,
            os.W_OK,
        ),
        'SCRATCH_DIRECTORY_NOT_WRITABLE',
    )
    require(
        os.path.isfile(
            CANONICAL_INPUT_PATH
        ),
        (
            'CANONICAL_INPUT_NOT_PRESENT:%s' %
            CANONICAL_INPUT_PATH
        ),
    )
    require(
        os.path.isfile(
            CANONICAL_SHA256_PATH
        ),
        (
            'CANONICAL_SHA256_SIDECAR_NOT_PRESENT:%s' %
            CANONICAL_SHA256_PATH
        ),
    )

    input_size = os.path.getsize(
        CANONICAL_INPUT_PATH
    )
    input_sha256 = sha256_file(
        CANONICAL_INPUT_PATH
    )
    input_line_count = len(
        read_text_lines(
            CANONICAL_INPUT_PATH
        )
    )

    require(
        input_size ==
        EXPECTED_CANONICAL_INPUT_SIZE,
        (
            'CANONICAL_INPUT_SIZE_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_CANONICAL_INPUT_SIZE,
                input_size,
            )
        ),
    )
    require(
        input_sha256 ==
        EXPECTED_CANONICAL_INPUT_SHA256,
        (
            'CANONICAL_INPUT_SHA256_MISMATCH:'
            'EXPECTED=%s:ACTUAL=%s' % (
                EXPECTED_CANONICAL_INPUT_SHA256,
                input_sha256,
            )
        ),
    )
    require(
        input_line_count ==
        EXPECTED_CANONICAL_INPUT_LINE_COUNT,
        (
            'CANONICAL_INPUT_LINE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_CANONICAL_INPUT_LINE_COUNT,
                input_line_count,
            )
        ),
    )

    sidecar_nonempty = []

    for line in read_text_lines(
            CANONICAL_SHA256_PATH):
        stripped = line.strip()

        if stripped:
            sidecar_nonempty.append(
                stripped
            )

    require(
        len(sidecar_nonempty) == 1,
        (
            'SIDECAR_NONEMPTY_LINE_COUNT_MISMATCH:'
            'EXPECTED=1:ACTUAL=%d' %
            len(sidecar_nonempty)
        ),
    )
    require(
        sidecar_nonempty[0] ==
        exact_sidecar_expected_line(),
        (
            'SIDECAR_CONTENT_MISMATCH:ACTUAL=%s:EXPECTED=%s' % (
                sidecar_nonempty[0],
                exact_sidecar_expected_line(),
            )
        ),
    )
    require(
        DATA_CHECK_JOB_NAME not in
        native_sorted_keys(
            mdb.jobs
        ),
        (
            'DATA_CHECK_JOB_ALREADY_PRESENT:%s' %
            DATA_CHECK_JOB_NAME
        ),
    )

    existing_paths = []

    for path in candidate_output_paths():
        if os.path.exists(
                path):
            existing_paths.append(
                path
            )

    require(
        len(existing_paths) == 0,
        (
            'DATA_CHECK_OUTPUT_NAMESPACE_NOT_CLEAR:%s' %
            text(
                existing_paths
            )
        ),
    )

    job_from_input_member = getattr(
        mdb,
        'JobFromInputFile',
        None,
    )
    require(
        job_from_input_member is not None,
        'MDB_JOBFROMINPUTFILE_MEMBER_NOT_AVAILABLE',
    )
    require(
        callable(
            job_from_input_member
        ),
        'MDB_JOBFROMINPUTFILE_MEMBER_NOT_CALLABLE',
    )

    print(
        'PREFLIGHT='
        'EXACT_CAE_PATH:YES|EXACT_CWD:YES|'
        'SCRATCH_PRESENT:YES|'
        'WORKING_DIRECTORY_READ_WRITE:YES|'
        'SCRATCH_READ_WRITE:YES|'
        'CANONICAL_INPUT_IDENTITY:PASS|'
        'CANONICAL_INPUT_LINES:41516|'
        'SIDECAR_EXACT:YES|'
        'DATA_CHECK_JOB_ABSENT:YES|'
        'OUTPUT_NAMESPACE_CLEAR:YES|'
        'JOBFROMINPUTFILE_CALLABLE:YES|PASS:YES'
    )


def create_data_check_job():
    global JOB_CREATED

    set_context(
        'CREATE_JOB_FROM_INPUT_FILE',
        DATA_CHECK_JOB_NAME,
    )

    mdb.JobFromInputFile(
        name=DATA_CHECK_JOB_NAME,
        inputFileName=CANONICAL_INPUT_PATH,
        type=ANALYSIS,
        scratch=EXPECTED_SCRATCH_DIRECTORY,
    )
    JOB_CREATED = True

    require(
        DATA_CHECK_JOB_NAME in
        native_sorted_keys(
            mdb.jobs
        ),
        'JOBFROMINPUTFILE_CREATION_NOT_VISIBLE',
    )

    print(
        'JOB_FROM_INPUT_FILE_CREATE=PASS|'
        'JOB_NAME:%s|INPUT:%s|SCRATCH:%s' % (
            DATA_CHECK_JOB_NAME,
            CANONICAL_INPUT_PATH,
            EXPECTED_SCRATCH_DIRECTORY,
        )
    )


def submit_data_check_only():
    global JOB_SUBMITTED
    global JOB_WAIT_RETURNED
    global JOB_STATUS_TEXT

    set_context(
        'SUBMIT_DATA_CHECK_ONLY',
        DATA_CHECK_JOB_NAME,
    )

    job = mdb.jobs[
        DATA_CHECK_JOB_NAME
    ]

    job.submit(
        consistencyChecking=OFF,
        datacheckJob=True,
    )
    JOB_SUBMITTED = True

    print(
        'DATA_CHECK_SUBMIT_CALL_RETURNED=YES|'
        'DATACHECK_JOB_ARGUMENT:TRUE|'
        'CONSISTENCY_CHECKING:OFF'
    )

    set_context(
        'WAIT_FOR_DATA_CHECK_COMPLETION',
        DATA_CHECK_JOB_NAME,
    )

    job.waitForCompletion()
    JOB_WAIT_RETURNED = True
    JOB_STATUS_TEXT = text(
        job.status
    ).upper()

    print(
        'DATA_CHECK_WAIT_FOR_COMPLETION_RETURNED=YES|'
        'JOB_STATUS:%s' %
        JOB_STATUS_TEXT
    )


def existing_evidence_paths():
    paths = []
    recorded = {}

    for extension in DATA_CHECK_FILE_EXTENSIONS:
        for directory in (
                EXPECTED_WORKING_DIRECTORY,
                EXPECTED_SCRATCH_DIRECTORY):
            path = os.path.join(
                directory,
                DATA_CHECK_JOB_NAME + extension,
            )
            normalized = normalize_path(
                path
            )

            if (
                    os.path.isfile(path) and
                    normalized not in recorded):
                recorded[normalized] = True
                paths.append(
                    path
                )

    paths.sort(
        key=lambda item: item.upper()
    )

    return tuple(
        paths
    )


def diagnostic_records():
    records = []
    recorded_paths = {}

    for extension in TEXT_DIAGNOSTIC_EXTENSIONS:
        for directory in (
                EXPECTED_WORKING_DIRECTORY,
                EXPECTED_SCRATCH_DIRECTORY):
            path = os.path.join(
                directory,
                DATA_CHECK_JOB_NAME + extension,
            )
            normalized = normalize_path(
                path
            )

            if normalized in recorded_paths:
                continue

            if not os.path.isfile(
                    path):
                continue

            recorded_paths[
                normalized
            ] = True

            for line_number, line in enumerate(
                    read_text_lines(
                        path
                    ),
                    1):
                records.append(
                    (
                        path,
                        line_number,
                        line.rstrip(
                            '\r\n'
                        ),
                    )
                )

    return tuple(
        records
    )


def line_contains_marker(
        line,
        markers):

    upper = line.upper()

    for marker in markers:
        if marker in upper:
            return True

    return False


def summarize_matching_records(
        records,
        markers):

    occurrence_count = 0
    unique = {}

    for path, line_number, line in records:
        if not line_contains_marker(
                line,
                markers):
            continue

        occurrence_count += 1
        key = line.strip()

        if key not in unique:
            unique[key] = {
                'count': 0,
                'first_path': path,
                'first_line': line_number,
            }

        unique[key][
            'count'
        ] += 1

    keys = list(
        unique.keys()
    )
    keys.sort(
        key=lambda item: item.upper()
    )

    return (
        occurrence_count,
        tuple(
            (
                key,
                unique[key]['count'],
                unique[key]['first_path'],
                unique[key]['first_line'],
            )
            for key in keys
        ),
    )


def print_unique_diagnostics(
        label,
        unique_records):

    for index, item in enumerate(
            unique_records,
            1):
        print(
            '%s=INDEX:%d|OCCURRENCES:%d|'
            'FIRST_FILE:%s|FIRST_LINE:%d|TEXT:%s' % (
                label,
                index,
                item[1],
                item[2],
                item[3],
                item[0],
            )
        )


def audit_data_check_evidence():
    global CANONICAL_HASH_AFTER
    global CANONICAL_SIZE_AFTER
    global DIAGNOSTIC_ERROR_OCCURRENCE_COUNT
    global DIAGNOSTIC_ERROR_UNIQUE_COUNT
    global DIAGNOSTIC_WARNING_OCCURRENCE_COUNT
    global DIAGNOSTIC_WARNING_UNIQUE_COUNT
    global PBL_OLD_FAILURE_SIGNATURE_COUNT
    global EVIDENCE_FILE_COUNT
    global DATA_CHECK_EXECUTION_PASS

    set_context(
        'AUDIT_DATA_CHECK_EVIDENCE',
        DATA_CHECK_JOB_NAME,
    )

    require(
        JOB_CREATED,
        'JOB_CREATED_FLAG_FALSE',
    )
    require(
        JOB_SUBMITTED,
        'JOB_SUBMITTED_FLAG_FALSE',
    )
    require(
        JOB_WAIT_RETURNED,
        'JOB_WAIT_RETURNED_FLAG_FALSE',
    )

    CANONICAL_HASH_AFTER = sha256_file(
        CANONICAL_INPUT_PATH
    )
    CANONICAL_SIZE_AFTER = os.path.getsize(
        CANONICAL_INPUT_PATH
    )

    require(
        CANONICAL_HASH_AFTER ==
        EXPECTED_CANONICAL_INPUT_SHA256,
        (
            'CANONICAL_INPUT_CHANGED_DURING_DATA_CHECK:'
            'EXPECTED=%s:ACTUAL=%s' % (
                EXPECTED_CANONICAL_INPUT_SHA256,
                CANONICAL_HASH_AFTER,
            )
        ),
    )
    require(
        CANONICAL_SIZE_AFTER ==
        EXPECTED_CANONICAL_INPUT_SIZE,
        (
            'CANONICAL_INPUT_SIZE_CHANGED_DURING_DATA_CHECK:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_CANONICAL_INPUT_SIZE,
                CANONICAL_SIZE_AFTER,
            )
        ),
    )

    evidence_paths = existing_evidence_paths()
    EVIDENCE_FILE_COUNT = len(
        evidence_paths
    )

    require(
        EVIDENCE_FILE_COUNT > 0,
        'NO_DATA_CHECK_EVIDENCE_FILES_FOUND',
    )

    dat_present = False
    log_present = False
    msg_present = False
    sta_present = False

    for path in evidence_paths:
        lower = path.lower()

        if lower.endswith('.dat'):
            dat_present = True
        elif lower.endswith('.log'):
            log_present = True
        elif lower.endswith('.msg'):
            msg_present = True
        elif lower.endswith('.sta'):
            sta_present = True

    require(
        dat_present or log_present,
        'NEITHER_DAT_NOR_LOG_EVIDENCE_PRESENT',
    )

    records = diagnostic_records()

    (
        DIAGNOSTIC_ERROR_OCCURRENCE_COUNT,
        unique_errors,
    ) = summarize_matching_records(
        records,
        ERROR_MARKERS,
    )
    (
        DIAGNOSTIC_WARNING_OCCURRENCE_COUNT,
        unique_warnings,
    ) = summarize_matching_records(
        records,
        WARNING_MARKERS,
    )
    (
        PBL_OLD_FAILURE_SIGNATURE_COUNT,
        unique_pbl_old_failures,
    ) = summarize_matching_records(
        records,
        PBL_OLD_FAILURE_MARKERS,
    )

    DIAGNOSTIC_ERROR_UNIQUE_COUNT = len(
        unique_errors
    )
    DIAGNOSTIC_WARNING_UNIQUE_COUNT = len(
        unique_warnings
    )

    print_unique_diagnostics(
        'DIAGNOSTIC_ERROR_UNIQUE_LINE',
        unique_errors,
    )
    print_unique_diagnostics(
        'DIAGNOSTIC_WARNING_UNIQUE_LINE',
        unique_warnings,
    )
    print_unique_diagnostics(
        'PBL_OLD_FAILURE_SIGNATURE_LINE',
        unique_pbl_old_failures,
    )

    status_completed = (
        'COMPLETED' in
        JOB_STATUS_TEXT
    )
    status_aborted = (
        'ABORTED' in
        JOB_STATUS_TEXT
    )
    status_terminated = (
        'TERMINATED' in
        JOB_STATUS_TEXT
    )

    DATA_CHECK_EXECUTION_PASS = (
        status_completed and
        not status_aborted and
        not status_terminated and
        DIAGNOSTIC_ERROR_OCCURRENCE_COUNT == 0 and
        PBL_OLD_FAILURE_SIGNATURE_COUNT == 0
    )

    print(
        'DATA_CHECK_EVIDENCE_AUDIT='
        'JOB_STATUS:%s|'
        'STATUS_COMPLETED:%s|'
        'STATUS_ABORTED:%s|'
        'STATUS_TERMINATED:%s|'
        'EVIDENCE_FILE_COUNT:%d|'
        'DAT_PRESENT:%s|LOG_PRESENT:%s|'
        'MSG_PRESENT:%s|STA_PRESENT:%s|'
        'DIAGNOSTIC_ERROR_OCCURRENCES:%d|'
        'DIAGNOSTIC_ERROR_UNIQUE:%d|'
        'DIAGNOSTIC_WARNING_OCCURRENCES:%d|'
        'DIAGNOSTIC_WARNING_UNIQUE:%d|'
        'PBL_OLD_FAILURE_SIGNATURE_COUNT:%d|'
        'CANONICAL_INPUT_UNCHANGED:YES|'
        'EXECUTION_PASS:%s' % (
            JOB_STATUS_TEXT,
            (
                'YES'
                if status_completed
                else 'NO'
            ),
            (
                'YES'
                if status_aborted
                else 'NO'
            ),
            (
                'YES'
                if status_terminated
                else 'NO'
            ),
            EVIDENCE_FILE_COUNT,
            (
                'YES'
                if dat_present
                else 'NO'
            ),
            (
                'YES'
                if log_present
                else 'NO'
            ),
            (
                'YES'
                if msg_present
                else 'NO'
            ),
            (
                'YES'
                if sta_present
                else 'NO'
            ),
            DIAGNOSTIC_ERROR_OCCURRENCE_COUNT,
            DIAGNOSTIC_ERROR_UNIQUE_COUNT,
            DIAGNOSTIC_WARNING_OCCURRENCE_COUNT,
            DIAGNOSTIC_WARNING_UNIQUE_COUNT,
            PBL_OLD_FAILURE_SIGNATURE_COUNT,
            (
                'YES'
                if DATA_CHECK_EXECUTION_PASS
                else 'NO'
            ),
        )
    )

    return evidence_paths


def write_evidence_manifest(
        evidence_paths,
        result_label):

    global MANIFEST_CREATED

    set_context(
        'WRITE_DATA_CHECK_EVIDENCE_MANIFEST',
        DATA_CHECK_MANIFEST_PATH,
    )

    require(
        not os.path.exists(
            DATA_CHECK_MANIFEST_PATH
        ),
        (
            'DATA_CHECK_MANIFEST_ALREADY_EXISTS:%s' %
            DATA_CHECK_MANIFEST_PATH
        ),
    )

    handle = open(
        DATA_CHECK_MANIFEST_PATH,
        'w',
    )

    try:
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'SCRIPT_REVISION=%d\n' %
            SCRIPT_REVISION
        )
        handle.write(
            'RESULT=%s\n' %
            result_label
        )
        handle.write(
            'DATA_CHECK_JOB_NAME=%s\n' %
            DATA_CHECK_JOB_NAME
        )
        handle.write(
            'JOB_STATUS=%s\n' %
            JOB_STATUS_TEXT
        )
        handle.write(
            'CANONICAL_INPUT_PATH=%s\n' %
            CANONICAL_INPUT_PATH
        )
        handle.write(
            'CANONICAL_INPUT_SIZE=%d\n' %
            os.path.getsize(
                CANONICAL_INPUT_PATH
            )
        )
        handle.write(
            'CANONICAL_INPUT_SHA256=%s\n' %
            sha256_file(
                CANONICAL_INPUT_PATH
            )
        )
        handle.write(
            'DIAGNOSTIC_ERROR_OCCURRENCE_COUNT=%d\n' %
            DIAGNOSTIC_ERROR_OCCURRENCE_COUNT
        )
        handle.write(
            'DIAGNOSTIC_ERROR_UNIQUE_COUNT=%d\n' %
            DIAGNOSTIC_ERROR_UNIQUE_COUNT
        )
        handle.write(
            'DIAGNOSTIC_WARNING_OCCURRENCE_COUNT=%d\n' %
            DIAGNOSTIC_WARNING_OCCURRENCE_COUNT
        )
        handle.write(
            'DIAGNOSTIC_WARNING_UNIQUE_COUNT=%d\n' %
            DIAGNOSTIC_WARNING_UNIQUE_COUNT
        )
        handle.write(
            'PBL_OLD_FAILURE_SIGNATURE_COUNT=%d\n' %
            PBL_OLD_FAILURE_SIGNATURE_COUNT
        )
        handle.write(
            'EVIDENCE_FILE_COUNT=%d\n' %
            len(
                evidence_paths
            )
        )

        for path in evidence_paths:
            handle.write(
                'EVIDENCE_SHA256=%s  %s\n' % (
                    sha256_file(
                        path
                    ),
                    path,
                )
            )
    finally:
        handle.close()

    require(
        os.path.isfile(
            DATA_CHECK_MANIFEST_PATH
        ),
        'DATA_CHECK_MANIFEST_NOT_CREATED',
    )

    MANIFEST_CREATED = True

    print(
        'DATA_CHECK_EVIDENCE_MANIFEST=PASS|'
        'RESULT:%s|PATH:%s|FILE_COUNT:%d' % (
            result_label,
            DATA_CHECK_MANIFEST_PATH,
            len(
                evidence_paths
            ),
        )
    )


def delete_job_object_only():
    set_context(
        'DELETE_JOB_OBJECT_ONLY',
        DATA_CHECK_JOB_NAME,
    )

    delete_error = None

    if DATA_CHECK_JOB_NAME in native_sorted_keys(
            mdb.jobs):
        try:
            del mdb.jobs[
                DATA_CHECK_JOB_NAME
            ]
        except Exception as exception:
            delete_error = (
                type(exception).__name__,
                text(exception),
            )

    job_absent = (
        DATA_CHECK_JOB_NAME not in
        native_sorted_keys(
            mdb.jobs
        )
    )

    if delete_error is not None:
        print(
            'JOB_OBJECT_DELETE_ERROR='
            'EXCEPTION_TYPE:%s|MESSAGE:%s' % (
                delete_error[0],
                delete_error[1],
            )
        )

    print(
        'JOB_OBJECT_CLEANUP='
        'JOB_REPOSITORY_ABSENT:%s|'
        'DATA_CHECK_FILES_RETAINED:YES' %
        (
            'YES'
            if job_absent
            else 'NO'
        )
    )

    return (
        delete_error is None and
        job_absent
    )


def print_header():
    print(
        'UCFT_T120_PIN_END_FIXED_PBL_REPAIR_CANONICAL_INPUT_'
        'CONTROLLED_DATA_CHECK_BEGIN'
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
        'CANONICAL_INPUT_PATH=%s' %
        CANONICAL_INPUT_PATH
    )
    print(
        'EXPECTED_CANONICAL_INPUT_SIZE=%d' %
        EXPECTED_CANONICAL_INPUT_SIZE
    )
    print(
        'EXPECTED_CANONICAL_INPUT_SHA256=%s' %
        EXPECTED_CANONICAL_INPUT_SHA256
    )
    print(
        'EXPECTED_CANONICAL_INPUT_LINE_COUNT=%d' %
        EXPECTED_CANONICAL_INPUT_LINE_COUNT
    )
    print(
        'DATA_CHECK_JOB_NAME=%s' %
        DATA_CHECK_JOB_NAME
    )
    print(
        'DATA_CHECK_SCRATCH=%s' %
        EXPECTED_SCRATCH_DIRECTORY
    )
    print(
        'JOB_CREATE_AUTHORIZED=YES_FOR_JOBFROMINPUTFILE_ONLY'
    )
    print(
        'JOB_SUBMIT_AUTHORIZED=YES_FOR_DATACHECKJOB_TRUE_ONLY'
    )
    print(
        'DATA_CHECK_AUTHORIZED=YES'
    )
    print(
        'FORMAL_ANALYSIS_SUBMIT_AUTHORIZED=NO'
    )
    print(
        'MODEL_CREATE_OR_MODIFY_AUTHORIZED=NO'
    )
    print(
        'WRITEINPUT_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )
    print(
        'KEYWORDBLOCK_EDIT_AUTHORIZED=NO'
    )
    print(
        'CANONICAL_INPUT_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'DATA_CHECK_OUTPUT_RETENTION=YES'
    )
    print(
        'JOB_OBJECT_RETENTION=NO'
    )
    print(
        'FAILURE_POLICY=RETAIN_DIAGNOSTIC_FILES_AND_'
        'MANIFEST_DELETE_JOB_OBJECT_ONLY'
    )
    print(
        'REV14_DIAGNOSTIC_LIMITATION='
        'ABORTED_STATUS_GATE_PRECEDED_DIAGNOSTIC_PARSE'
    )
    print(
        'REV23_DIAGNOSTIC_POLICY='
        'PARSE_ERRORS_WARNINGS_AND_PBL_SIGNATURE_BEFORE_PASS_FAIL'
    )


def main():
    print_header()

    top_level_exception = None
    job_cleanup_pass = False
    evidence_paths = tuple()

    try:
        audit_preflight()
        create_data_check_job()
        submit_data_check_only()
        evidence_paths = audit_data_check_evidence()

    except Exception as exception:
        top_level_exception = exception

        print(
            'FAILED_STAGE=%s' %
            CURRENT_STAGE
        )
        print(
            'FAILED_OBJECT=%s' %
            CURRENT_OBJECT
        )
        print(
            'EXCEPTION_TYPE=%s' %
            type(exception).__name__
        )
        print(
            'EXCEPTION_MESSAGE=%s' %
            text(exception)
        )
        traceback.print_exc()

        if len(
                evidence_paths
        ) == 0:
            evidence_paths = (
                existing_evidence_paths()
            )

        if (
                os.path.isfile(
                    CANONICAL_INPUT_PATH
                ) and
                CANONICAL_HASH_AFTER ==
                'UNAVAILABLE'):
            try:
                globals()[
                    'CANONICAL_HASH_AFTER'
                ] = sha256_file(
                    CANONICAL_INPUT_PATH
                )
                globals()[
                    'CANONICAL_SIZE_AFTER'
                ] = os.path.getsize(
                    CANONICAL_INPUT_PATH
                )
            except Exception:
                pass

    try:
        if len(
                evidence_paths
        ) > 0:
            result_label = (
                'PASS'
                if (
                    DATA_CHECK_EXECUTION_PASS and
                    top_level_exception is None
                )
                else 'FAILED'
            )
            write_evidence_manifest(
                evidence_paths,
                result_label,
            )
        else:
            print(
                'DATA_CHECK_EVIDENCE_MANIFEST=NOT_CREATED|'
                'REASON:NO_EVIDENCE_FILES'
            )
    except Exception as manifest_exception:
        print(
            'FAILED_EVIDENCE_MANIFEST_WRITE='
            'EXCEPTION_TYPE:%s|MESSAGE:%s' % (
                type(
                    manifest_exception
                ).__name__,
                text(
                    manifest_exception
                ),
            )
        )
        traceback.print_exc()

    job_cleanup_pass = (
        delete_job_object_only()
    )

    canonical_hash_final = 'UNAVAILABLE'
    canonical_size_final = -1

    if os.path.isfile(
            CANONICAL_INPUT_PATH):
        canonical_hash_final = sha256_file(
            CANONICAL_INPUT_PATH
        )
        canonical_size_final = os.path.getsize(
            CANONICAL_INPUT_PATH
        )

    canonical_unchanged = (
        canonical_hash_final ==
        EXPECTED_CANONICAL_INPUT_SHA256 and
        canonical_size_final ==
        EXPECTED_CANONICAL_INPUT_SIZE
    )

    final_evidence_paths = (
        existing_evidence_paths()
    )

    print(
        'FINAL_CANONICAL_INPUT_SHA256=%s' %
        canonical_hash_final
    )
    print(
        'FINAL_CANONICAL_INPUT_SIZE=%d' %
        canonical_size_final
    )
    print(
        'CANONICAL_INPUT_UNCHANGED=%s' %
        (
            'YES'
            if canonical_unchanged
            else 'NO'
        )
    )
    print(
        'FINAL_JOB_STATUS=%s' %
        JOB_STATUS_TEXT
    )
    print(
        'FINAL_DIAGNOSTIC_ERROR_OCCURRENCE_COUNT=%d' %
        DIAGNOSTIC_ERROR_OCCURRENCE_COUNT
    )
    print(
        'FINAL_DIAGNOSTIC_ERROR_UNIQUE_COUNT=%d' %
        DIAGNOSTIC_ERROR_UNIQUE_COUNT
    )
    print(
        'FINAL_DIAGNOSTIC_WARNING_OCCURRENCE_COUNT=%d' %
        DIAGNOSTIC_WARNING_OCCURRENCE_COUNT
    )
    print(
        'FINAL_DIAGNOSTIC_WARNING_UNIQUE_COUNT=%d' %
        DIAGNOSTIC_WARNING_UNIQUE_COUNT
    )
    print(
        'FINAL_PBL_OLD_FAILURE_SIGNATURE_COUNT=%d' %
        PBL_OLD_FAILURE_SIGNATURE_COUNT
    )
    print(
        'FINAL_EVIDENCE_FILE_COUNT=%d' %
        len(
            final_evidence_paths
        )
    )

    final_pass = (
        top_level_exception is None and
        DATA_CHECK_EXECUTION_PASS and
        MANIFEST_CREATED and
        job_cleanup_pass and
        canonical_unchanged
    )

    if final_pass:
        print(
            'PBL_REPAIR_CANONICAL_INPUT_DATA_CHECK_REV23=PASS'
        )
        print(
            'DATA_CHECK_JOB_COMPLETED=YES'
        )
        print(
            'DATA_CHECK_DIAGNOSTIC_ERROR_OCCURRENCES=0'
        )
        print(
            'DATA_CHECK_DIAGNOSTIC_WARNING_OCCURRENCES=%d' %
            DIAGNOSTIC_WARNING_OCCURRENCE_COUNT
        )
        print(
            'PBL_OLD_ERRNODEEMBEDDEDNODE_SIGNATURE_CLOSED=YES'
        )
        print(
            'PBL_OLD_FAILURE_SIGNATURE_COUNT=0'
        )
        print(
            'DATA_CHECK_EVIDENCE_RETAINED=YES'
        )
        print(
            'DATA_CHECK_MANIFEST_CREATED=YES'
        )
        print(
            'DATA_CHECK_JOB_OBJECT_DELETED=YES'
        )
        print(
            'FORMAL_ANALYSIS_PERFORMED=NO'
        )
        print(
            'FORMAL_ANALYSIS_AUTHORIZED_NOW=NO'
        )
        print(
            'NEXT_STEP=REVIEW_REV23_DAT_MSG_STA_LOG_'
            'AND_WARNING_INVENTORY_BEFORE_FORMAL_SOLVE_PREFLIGHT'
        )
        print(
            'SCRIPT_END=NORMAL'
        )
        return

    print(
        'PBL_REPAIR_CANONICAL_INPUT_DATA_CHECK_REV23=FAILED_SAFE'
    )
    print(
        'PBL_OLD_ERRNODEEMBEDDEDNODE_SIGNATURE_CLOSED=%s' %
        (
            'YES'
            if PBL_OLD_FAILURE_SIGNATURE_COUNT == 0
            else 'NO'
        )
    )
    print(
        'DATA_CHECK_EVIDENCE_RETAINED=%s' %
        (
            'YES'
            if len(
                final_evidence_paths
            ) > 0
            else 'NO'
        )
    )
    print(
        'DATA_CHECK_MANIFEST_CREATED=%s' %
        (
            'YES'
            if MANIFEST_CREATED
            else 'NO'
        )
    )
    print(
        'FORMAL_ANALYSIS_PERFORMED=NO'
    )
    print(
        'FORMAL_ANALYSIS_AUTHORIZED_NOW=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

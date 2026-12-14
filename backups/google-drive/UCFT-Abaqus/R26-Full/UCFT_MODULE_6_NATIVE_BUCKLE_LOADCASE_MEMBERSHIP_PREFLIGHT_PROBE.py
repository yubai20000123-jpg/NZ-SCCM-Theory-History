# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_NATIVE_BUCKLE_LOADCASE_'
    'MEMBERSHIP_PREFLIGHT_PROBE.py')
SCRIPT_REVISION = 1
SCRIPT_BUILD_MARKER = (
    'UCFT_M6_NATIVE_BUCKLE_LOADCASE_R1_'
    'RESTORED_BASELINE_READ_ONLY_MEMBERSHIP')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')

T120_EXPORT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp')
T360_EXPORT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp')

EXPECTED_T120_EXPORT_SHA256 = (
    '38a6c82fce9fce7d85134bafe9595bb4'
    '164527eddba452990fd7207de850c173')

TEMPORARY_EXPORT_JOB_NAMES = (
    'UCFT_T120_NATIVE_CANONICAL_EXPORT',
    'UCFT_T360_NATIVE_CANONICAL_EXPORT',
)

MODEL_TARGETS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
    ),
)

EXPECTED_KEYWORDBLOCK_BASELINES = {
    'T120_NATIVE': {
        'edited_text': '1',
        'last_synch_count': 1785628349.41,
        'sieblock_count': 703,
        'cload_count': 1,
        'dload_count': 0,
        'dsload_count': 0,
    },
    'T360_NATIVE': {
        'edited_text': '1',
        'last_synch_count': 1785633564.41,
        'sieblock_count': 703,
        'cload_count': 1,
        'dload_count': 0,
        'dsload_count': 0,
    },
}

LAST_SYNCH_COUNT_ABSOLUTE_TOLERANCE = 0.1

EXPECTED_LOAD_KEYS = (
    'Load-1',
    'Load-2',
    'Load-3',
)

EXPECTED_BOUNDARY_KEYS = (
    'BC-1',
    'BC-2',
    'BC-3',
    'BC-4',
    'BC-6',
    'BC-Load',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MEMBER_NAME = 'NONE'
CURRENT_MODEL_LABEL = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_STEP_NAME = 'NONE'
CURRENT_LOADCASE_KEY = 'NONE'
CURRENT_SOURCE_PATH = 'NONE'

MODEL_MODIFICATION_ATTEMPTED = False
JOB_ACTION_ATTEMPTED = False
KEYWORDBLOCK_SYNCH_ATTEMPTED = False
FILE_WRITE_ATTEMPTED = False
MDB_SAVE_ATTEMPTED = False
WORKING_DIRECTORY_CHANGE_ATTEMPTED = False


class AuditContractError(Exception):
    pass


try:
    TEXT_TYPE = unicode
    BINARY_TYPE = str
    INTEGER_TYPES = (int, long)
except NameError:
    TEXT_TYPE = str
    BINARY_TYPE = bytes
    INTEGER_TYPES = (int,)

NUMERIC_TYPES = INTEGER_TYPES + (float, complex)


def set_context(
        stage,
        member_name,
        model_label,
        model_name,
        step_name,
        loadcase_key,
        source_path):

    global CURRENT_STAGE
    global CURRENT_MEMBER_NAME
    global CURRENT_MODEL_LABEL
    global CURRENT_MODEL_NAME
    global CURRENT_STEP_NAME
    global CURRENT_LOADCASE_KEY
    global CURRENT_SOURCE_PATH

    CURRENT_STAGE = stage
    CURRENT_MEMBER_NAME = member_name
    CURRENT_MODEL_LABEL = model_label
    CURRENT_MODEL_NAME = model_name
    CURRENT_STEP_NAME = step_name
    CURRENT_LOADCASE_KEY = loadcase_key
    CURRENT_SOURCE_PATH = source_path


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def type_name(value):
    return type(value).__name__


def type_qualified_name(value):
    return '%s.%s' % (
        type(value).__module__,
        type(value).__name__,
    )


def text_value(value):
    if isinstance(value, TEXT_TYPE):
        return value

    if isinstance(value, BINARY_TYPE):
        try:
            return value.decode('utf-8')
        except UnicodeDecodeError:
            return value.decode('latin-1')

    return TEXT_TYPE(value)


def ascii_safe_text(value):
    escaped = text_value(value).encode(
        'unicode_escape')

    if isinstance(escaped, TEXT_TYPE):
        return escaped

    return escaped.decode('ascii')


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            text_value(value)))


def sorted_keys(repository):
    values = list(repository.keys())
    values.sort(key=text_value)
    return tuple(values)


def value_bytes(value):
    if isinstance(value, BINARY_TYPE):
        return value

    if isinstance(value, TEXT_TYPE):
        return value.encode('utf-8')

    return TEXT_TYPE(value).encode('utf-8')


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def read_binary_file(path_name):
    stream = open(path_name, 'rb')

    try:
        return stream.read()
    finally:
        stream.close()


def repository_signature(repository):
    keys = sorted_keys(repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        records.append(
            (
                text_value(key),
                type_qualified_name(
                    repository[key]),
            ))
        index += 1

    return tuple(records)


def keyword_name_from_line(line):
    value = line.strip()

    if isinstance(value, bytes):
        if not value.startswith(b'*'):
            return ''

        if value.startswith(b'**'):
            return ''

        value = value[1:]
        comma_index = value.find(b',')

        if comma_index >= 0:
            value = value[:comma_index]

        try:
            return value.strip().decode(
                'ascii').upper()
        except UnicodeDecodeError:
            return ''

    if not value.startswith('*'):
        return ''

    if value.startswith('**'):
        return ''

    value = value[1:]
    comma_index = value.find(',')

    if comma_index >= 0:
        value = value[:comma_index]

    return value.strip().upper()


def keyword_counts_from_blocks(blocks):
    counts = {}
    block_index = 0

    while block_index < len(blocks):
        lines = value_bytes(
            blocks[block_index]).splitlines()
        line_index = 0

        while line_index < len(lines):
            keyword = keyword_name_from_line(
                lines[line_index])

            if keyword:
                counts[keyword] = (
                    counts.get(
                        keyword,
                        0) + 1)

            line_index += 1

        block_index += 1

    return counts


def keyword_block_state(model):
    blocks = model.keywordBlock.sieBlocks
    counts = keyword_counts_from_blocks(
        blocks)

    return {
        'edited_text':
            text_value(
                model.keywordBlock.edited),
        'last_synch_count':
            float(
                model.keywordBlock.lastSynchCount),
        'sieblock_count':
            len(blocks),
        'cload_count':
            counts.get('CLOAD', 0),
        'dload_count':
            counts.get('DLOAD', 0),
        'dsload_count':
            counts.get('DSLOAD', 0),
    }


def target_step_signature(model):
    step_object = model.steps['Step-1']

    return (
        type_qualified_name(step_object),
        repository_signature(
            step_object.loadCases),
        repository_signature(
            step_object.boundaryConditionStates),
        repository_signature(
            step_object.loadStates),
    )


def capture_snapshot():
    model_names = list(mdb.models.keys())
    model_names.sort(key=text_value)
    job_names = list(mdb.jobs.keys())
    job_names.sort(key=text_value)
    target_records = []
    index = 0

    while index < len(MODEL_TARGETS):
        model_label = MODEL_TARGETS[index][0]
        model_name = MODEL_TARGETS[index][1]
        model = mdb.models[model_name]

        target_records.append(
            (
                model_label,
                model_name,
                repository_signature(
                    model.loads),
                repository_signature(
                    model.boundaryConditions),
                target_step_signature(
                    model),
                keyword_block_state(
                    model),
            ))

        index += 1

    return {
        'mdb_path':
            text_value(mdb.pathName),
        'working_directory':
            text_value(os.getcwd()),
        'model_names':
            tuple(model_names),
        'job_names':
            tuple(job_names),
        'job_repository':
            repository_signature(
                mdb.jobs),
        'target_records':
            tuple(target_records),
        't120_export_hash':
            sha256_bytes(
                read_binary_file(
                    T120_EXPORT_PATH)),
        't360_export_exists':
            os.path.exists(
                T360_EXPORT_PATH),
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
            'JOB_REPOSITORY_UNCHANGED',
            before_snapshot[
                'job_repository'] ==
            after_snapshot[
                'job_repository'],
        ),
        (
            'TARGET_LOAD_BC_STEP_LOADCASE_AND_'
            'KEYWORDBLOCK_STATE_UNCHANGED',
            before_snapshot[
                'target_records'] ==
            after_snapshot[
                'target_records'],
        ),
        (
            'T120_EXPORT_FILE_UNCHANGED',
            before_snapshot[
                't120_export_hash'] ==
            after_snapshot[
                't120_export_hash'],
        ),
        (
            'T360_EXPORT_FILE_STATE_UNCHANGED',
            before_snapshot[
                't360_export_exists'] ==
            after_snapshot[
                't360_export_exists'],
        ),
    )

    all_pass = True
    index = 0

    while index < len(checks):
        print('%s=%s' % (
            checks[index][0],
            yes_no(checks[index][1]),
        ))

        if not checks[index][1]:
            all_pass = False

        index += 1

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if all_pass else 'FAIL'))

    return all_pass


def validate_environment_and_recovery():
    set_context(
        'VALIDATE_ENVIRONMENT_AND_RECOVERY',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('ENVIRONMENT_AND_RECOVERY_PREFLIGHT_BEGIN')

    cae_match = (
        normalize_path(mdb.pathName) ==
        normalize_path(EXPECTED_CAE_PATH))
    cwd_match = (
        normalize_path(os.getcwd()) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY))
    t120_export_present = os.path.isfile(
        T120_EXPORT_PATH)
    t360_export_absent = not os.path.exists(
        T360_EXPORT_PATH)
    temp_jobs_absent = True
    index = 0

    while index < len(
            TEMPORARY_EXPORT_JOB_NAMES):

        if (
                TEMPORARY_EXPORT_JOB_NAMES[
                    index] in
                mdb.jobs.keys()):

            temp_jobs_absent = False

        index += 1

    model_names = set(mdb.models.keys())
    both_models_present = True
    index = 0

    while index < len(MODEL_TARGETS):
        if (
                MODEL_TARGETS[index][1] not in
                model_names):

            both_models_present = False

        index += 1

    print('EXACT_CAE_PATH_MATCH=%s' % (
        yes_no(cae_match)))
    print('EXACT_WORKING_DIRECTORY_MATCH=%s' % (
        yes_no(cwd_match)))
    print('BOTH_NATIVE_MODELS_PRESENT=%s' % (
        yes_no(both_models_present)))
    print('BOTH_TEMPORARY_EXPORT_JOBS_ABSENT=%s' % (
        yes_no(temp_jobs_absent)))
    print('T120_EXPORT_FILE_PRESENT=%s' % (
        yes_no(t120_export_present)))
    print('T360_EXPORT_FILE_ABSENT=%s' % (
        yes_no(t360_export_absent)))

    if not cae_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    if not cwd_match:
        raise AuditContractError(
            'EXACT_WORKING_DIRECTORY_MISMATCH')

    if not both_models_present:
        raise AuditContractError(
            'REQUIRED_NATIVE_MODEL_MISSING')

    if not temp_jobs_absent:
        raise AuditContractError(
            'TEMPORARY_EXPORT_JOB_STILL_PRESENT')

    if not t120_export_present:
        raise AuditContractError(
            'T120_EXPORT_FILE_MISSING')

    if not t360_export_absent:
        raise AuditContractError(
            'T360_EXPORT_FILE_ALREADY_PRESENT')

    t120_hash = sha256_bytes(
        read_binary_file(
            T120_EXPORT_PATH))
    hash_match = (
        t120_hash ==
        EXPECTED_T120_EXPORT_SHA256)

    print('T120_EXPORT_SHA256=%s' % (
        t120_hash))
    print('T120_EXPORT_SHA256_MATCH=%s' % (
        yes_no(hash_match)))

    if not hash_match:
        raise AuditContractError(
            'T120_EXPORT_SHA256_MISMATCH')

    recovery_pass = True
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        model = mdb.models[model_name]
        actual = keyword_block_state(
            model)
        expected = (
            EXPECTED_KEYWORDBLOCK_BASELINES[
                model_label])

        edited_match = (
            actual['edited_text'] ==
            expected['edited_text'])
        last_synch_match = (
            abs(
                actual[
                    'last_synch_count'] -
                expected[
                    'last_synch_count']) <=
            LAST_SYNCH_COUNT_ABSOLUTE_TOLERANCE)
        sieblock_match = (
            actual['sieblock_count'] ==
            expected['sieblock_count'])
        cload_match = (
            actual['cload_count'] ==
            expected['cload_count'])
        dload_match = (
            actual['dload_count'] ==
            expected['dload_count'])
        dsload_match = (
            actual['dsload_count'] ==
            expected['dsload_count'])

        model_recovered = (
            edited_match and
            last_synch_match and
            sieblock_match and
            cload_match and
            dload_match and
            dsload_match)

        print('RECOVERY_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print('EDITED=%s|EXPECTED=%s|MATCH=%s' % (
            actual['edited_text'],
            expected['edited_text'],
            yes_no(edited_match),
        ))
        print('LAST_SYNCH_COUNT=%.17g|'
              'EXPECTED=%.17g|TOLERANCE=%.17g|'
              'MATCH=%s' % (
                  actual['last_synch_count'],
                  expected['last_synch_count'],
                  LAST_SYNCH_COUNT_ABSOLUTE_TOLERANCE,
                  yes_no(last_synch_match),
              ))
        print('SIEBLOCK_COUNT=%d|EXPECTED=%d|'
              'MATCH=%s' % (
                  actual['sieblock_count'],
                  expected['sieblock_count'],
                  yes_no(sieblock_match),
              ))
        print('RAW_CLOAD_COUNT=%d|EXPECTED=%d|'
              'MATCH=%s' % (
                  actual['cload_count'],
                  expected['cload_count'],
                  yes_no(cload_match),
              ))
        print('RAW_DLOAD_COUNT=%d|EXPECTED=%d|'
              'MATCH=%s' % (
                  actual['dload_count'],
                  expected['dload_count'],
                  yes_no(dload_match),
              ))
        print('RAW_DSLOAD_COUNT=%d|EXPECTED=%d|'
              'MATCH=%s' % (
                  actual['dsload_count'],
                  expected['dsload_count'],
                  yes_no(dsload_match),
              ))
        print('MODEL_KEYWORDBLOCK_RECOVERED=%s' % (
            yes_no(model_recovered)))
        print('RECOVERY_RECORD_END')

        if not model_recovered:
            recovery_pass = False

        target_index += 1

    print('CAE_SESSION_REOPEN_WITHOUT_SAVE_'
          'RECOVERY_CONTRACT=%s' % (
              'PASS'
              if recovery_pass
              else
              'FAIL'))

    if not recovery_pass:
        print('CAE_REOPEN_WITHOUT_SAVE_REQUIRED=YES')
        raise AuditContractError(
            'CAE_SESSION_NOT_RESTORED_TO_'
            'PRE_WRITEINPUT_BASELINE')

    print('CAE_REOPEN_WITHOUT_SAVE_REQUIRED=NO')
    print('ENVIRONMENT_AND_RECOVERY_PREFLIGHT=PASS')
    print('ENVIRONMENT_AND_RECOVERY_PREFLIGHT_END')


def normalize_pair_sequence(
        value,
        repository_name,
        valid_keys):

    set_context(
        'NORMALIZE_LOADCASE_PAIR_SEQUENCE',
        repository_name,
        CURRENT_MODEL_LABEL,
        CURRENT_MODEL_NAME,
        CURRENT_STEP_NAME,
        CURRENT_LOADCASE_KEY,
        'MDB')

    if not isinstance(value, tuple):
        raise AuditContractError(
            'LOADCASE_MEMBER_NOT_TUPLE')

    records = []
    index = 0

    while index < len(value):
        item = value[index]

        if not isinstance(item, tuple):
            raise AuditContractError(
                'LOADCASE_PAIR_ITEM_NOT_TUPLE')

        if len(item) != 2:
            raise AuditContractError(
                'LOADCASE_PAIR_ITEM_LENGTH_NOT_TWO')

        object_name = text_value(
            item[0])
        scale_factor = item[1]
        name_present = (
            object_name in valid_keys)
        numeric_factor = isinstance(
            scale_factor,
            NUMERIC_TYPES)
        nonzero_factor = (
            numeric_factor and
            scale_factor != 0)

        print('LOADCASE_PAIR_RECORD=%s|INDEX=%d|'
              'OBJECT_NAME=%s|SCALE_TYPE=%s|'
              'SCALE_VALUE=%s|NAME_RESOLVED=%s|'
              'NUMERIC_FACTOR=%s|NONZERO_FACTOR=%s' % (
                  repository_name,
                  index,
                  ascii_safe_text(object_name),
                  type_qualified_name(
                      scale_factor),
                  ascii_safe_text(
                      scale_factor),
                  yes_no(name_present),
                  yes_no(numeric_factor),
                  yes_no(nonzero_factor),
              ))

        if not name_present:
            raise AuditContractError(
                'LOADCASE_OBJECT_REFERENCE_'
                'NOT_RESOLVED')

        if not numeric_factor:
            raise AuditContractError(
                'LOADCASE_SCALE_FACTOR_NOT_NUMERIC')

        if not nonzero_factor:
            raise AuditContractError(
                'LOADCASE_SCALE_FACTOR_ZERO')

        records.append(
            (
                object_name,
                scale_factor,
            ))
        index += 1

    return tuple(records)


def audit_model_loadcases(
        model_label,
        model_name):

    global CURRENT_MODEL_LABEL
    global CURRENT_MODEL_NAME
    global CURRENT_STEP_NAME
    global CURRENT_LOADCASE_KEY

    CURRENT_MODEL_LABEL = model_label
    CURRENT_MODEL_NAME = model_name
    CURRENT_STEP_NAME = 'Step-1'
    CURRENT_LOADCASE_KEY = 'NONE'

    set_context(
        'AUDIT_MODEL_BUCKLE_LOADCASES',
        'loadCases',
        model_label,
        model_name,
        'Step-1',
        'NONE',
        'MDB')

    model = mdb.models[model_name]
    step_object = model.steps['Step-1']
    step_type_match = (
        type_name(step_object) ==
        'BuckleStep')

    print('MODEL_BUCKLE_LOADCASE_AUDIT_BEGIN')
    print('MODEL_LABEL=%s' % (
        model_label))
    print('MODEL_NAME=%s' % (
        model_name))
    print('STEP_NAME=Step-1')
    print('STEP_RUNTIME_TYPE=%s' % (
        type_qualified_name(
            step_object)))
    print('STEP_RUNTIME_TYPE_MATCH=%s' % (
        yes_no(step_type_match)))

    if not step_type_match:
        raise AuditContractError(
            'STEP_1_RUNTIME_TYPE_NOT_BUCKLESTEP')

    load_keys = tuple(
        text_value(value)
        for value in
        sorted_keys(model.loads))
    boundary_keys = tuple(
        text_value(value)
        for value in
        sorted_keys(
            model.boundaryConditions))
    load_keys_match = (
        load_keys ==
        EXPECTED_LOAD_KEYS)
    boundary_keys_match = (
        boundary_keys ==
        EXPECTED_BOUNDARY_KEYS)

    print('MODEL_LOAD_KEYS=%s' % (
        ';'.join(load_keys)))
    print('MODEL_LOAD_KEYS_MATCH=%s' % (
        yes_no(load_keys_match)))
    print('MODEL_BOUNDARY_KEYS=%s' % (
        ';'.join(boundary_keys)))
    print('MODEL_BOUNDARY_KEYS_MATCH=%s' % (
        yes_no(boundary_keys_match)))

    if not load_keys_match:
        raise AuditContractError(
            'MODEL_LOAD_KEYS_MISMATCH')

    if not boundary_keys_match:
        raise AuditContractError(
            'MODEL_BOUNDARY_KEYS_MISMATCH')

    loadcase_repository = (
        step_object.loadCases)
    loadcase_keys = sorted_keys(
        loadcase_repository)
    print('LOADCASE_COUNT=%d' % (
        len(loadcase_keys)))
    print('LOADCASE_KEYS=%s' % (
        ';'.join(
            text_value(value)
            for value in loadcase_keys)
        if loadcase_keys
        else
        'NONE'))

    all_records = []
    loadcase_index = 0

    while loadcase_index < len(
            loadcase_keys):

        loadcase_key = loadcase_keys[
            loadcase_index]
        CURRENT_LOADCASE_KEY = text_value(
            loadcase_key)
        loadcase_object = (
            loadcase_repository[
                loadcase_key])
        runtime_type_match = (
            type_name(loadcase_object) ==
            'LoadCase')

        print('LOADCASE_RECORD_BEGIN')
        print('INDEX=%d' % (
            loadcase_index))
        print('LOADCASE_KEY=%s' % (
            ascii_safe_text(
                loadcase_key)))
        print('LOADCASE_RUNTIME_TYPE=%s' % (
            type_qualified_name(
                loadcase_object)))
        print('LOADCASE_RUNTIME_TYPE_MATCH=%s' % (
            yes_no(runtime_type_match)))

        if not runtime_type_match:
            raise AuditContractError(
                'LOADCASE_RUNTIME_TYPE_MISMATCH')

        set_context(
            'READ_LOADCASE_MEMBER',
            'name',
            model_label,
            model_name,
            'Step-1',
            CURRENT_LOADCASE_KEY,
            'MDB')
        name_value = text_value(
            loadcase_object.name)
        name_match = (
            name_value ==
            CURRENT_LOADCASE_KEY)
        print('LOADCASE_NAME_MEMBER=%s' % (
            ascii_safe_text(
                name_value)))
        print('LOADCASE_NAME_MEMBER_MATCH=%s' % (
            yes_no(name_match)))

        if not name_match:
            raise AuditContractError(
                'LOADCASE_NAME_MEMBER_MISMATCH')

        set_context(
            'READ_LOADCASE_MEMBER',
            'loads',
            model_label,
            model_name,
            'Step-1',
            CURRENT_LOADCASE_KEY,
            'MDB')
        load_pairs_raw = (
            loadcase_object.loads)
        print('LOADCASE_LOADS_RUNTIME_TYPE=%s' % (
            type_qualified_name(
                load_pairs_raw)))
        print('LOADCASE_LOADS_PAIR_COUNT=%d' % (
            len(load_pairs_raw)
            if isinstance(
                load_pairs_raw,
                tuple)
            else
            -1))
        load_pairs = normalize_pair_sequence(
            load_pairs_raw,
            'loads',
            set(load_keys))

        set_context(
            'READ_LOADCASE_MEMBER',
            'boundaryConditions',
            model_label,
            model_name,
            'Step-1',
            CURRENT_LOADCASE_KEY,
            'MDB')
        boundary_pairs_raw = (
            loadcase_object.
            boundaryConditions)
        print('LOADCASE_BOUNDARY_CONDITIONS_'
              'RUNTIME_TYPE=%s' % (
                  type_qualified_name(
                      boundary_pairs_raw)))
        print('LOADCASE_BOUNDARY_CONDITIONS_'
              'PAIR_COUNT=%d' % (
                  len(boundary_pairs_raw)
                  if isinstance(
                      boundary_pairs_raw,
                      tuple)
                  else
                  -1))
        boundary_pairs = normalize_pair_sequence(
            boundary_pairs_raw,
            'boundaryConditions',
            set(boundary_keys))

        set_context(
            'READ_LOADCASE_MEMBER',
            'includeActiveBaseStateBC',
            model_label,
            model_name,
            'Step-1',
            CURRENT_LOADCASE_KEY,
            'MDB')
        include_base = (
            loadcase_object.
            includeActiveBaseStateBC)
        print('INCLUDE_ACTIVE_BASE_STATE_BC_'
              'RUNTIME_TYPE=%s' % (
                  type_qualified_name(
                      include_base)))
        print('INCLUDE_ACTIVE_BASE_STATE_BC=%s' % (
            ascii_safe_text(
                include_base)))

        set_context(
            'READ_LOADCASE_MEMBER',
            'suppressed',
            model_label,
            model_name,
            'Step-1',
            CURRENT_LOADCASE_KEY,
            'MDB')
        suppressed = (
            loadcase_object.suppressed)
        print('SUPPRESSED_RUNTIME_TYPE=%s' % (
            type_qualified_name(
                suppressed)))
        print('SUPPRESSED=%s' % (
            ascii_safe_text(
                suppressed)))
        print('LOADCASE_RECORD_END')

        all_records.append(
            (
                CURRENT_LOADCASE_KEY,
                load_pairs,
                boundary_pairs,
                text_value(include_base),
                text_value(suppressed),
            ))
        loadcase_index += 1

    load_membership = {}
    expected_index = 0

    while expected_index < len(
            EXPECTED_LOAD_KEYS):

        load_membership[
            EXPECTED_LOAD_KEYS[
                expected_index]] = {
                    'all_count': 0,
                    'unsuppressed_count': 0,
                }
        expected_index += 1

    record_index = 0

    while record_index < len(
            all_records):

        record = all_records[
            record_index]
        suppressed_text = record[4]
        is_suppressed = (
            suppressed_text.upper() in (
                'TRUE',
                'ON',
                '1',
            ))
        load_pair_index = 0

        while load_pair_index < len(
                record[1]):

            load_name = record[1][
                load_pair_index][0]
            load_membership[
                load_name][
                    'all_count'] += 1

            if not is_suppressed:
                load_membership[
                    load_name][
                        'unsuppressed_count'] += 1

            load_pair_index += 1

        record_index += 1

    expected_index = 0

    while expected_index < len(
            EXPECTED_LOAD_KEYS):

        load_name = EXPECTED_LOAD_KEYS[
            expected_index]
        print('LOADCASE_MEMBERSHIP_SUMMARY=%s|'
              'ALL_LOADCASE_COUNT=%d|'
              'UNSUPPRESSED_LOADCASE_COUNT=%d' % (
                  load_name,
                  load_membership[
                      load_name][
                          'all_count'],
                  load_membership[
                      load_name][
                          'unsuppressed_count'],
              ))
        expected_index += 1

    print('MODEL_BUCKLE_LOADCASE_AUDIT_END')

    return {
        'records':
            tuple(all_records),
        'membership':
            load_membership,
    }


def compare_native_loadcase_results(
        t120_result,
        t360_result):

    exact_match = (
        t120_result['records'] ==
        t360_result['records'])

    print('NATIVE_LOADCASE_COMPARISON_BEGIN')
    print('T120_T360_LOADCASE_SIGNATURE_'
          'EXACT_MATCH=%s' % (
              yes_no(exact_match)))

    expected_index = 0

    while expected_index < len(
            EXPECTED_LOAD_KEYS):

        load_name = EXPECTED_LOAD_KEYS[
            expected_index]
        t120_membership = (
            t120_result[
                'membership'][
                    load_name])
        t360_membership = (
            t360_result[
                'membership'][
                    load_name])
        match = (
            t120_membership ==
            t360_membership)

        print('LOAD_MEMBERSHIP_COMPARISON=%s|'
              'T120_ALL=%d|T120_UNSUPPRESSED=%d|'
              'T360_ALL=%d|T360_UNSUPPRESSED=%d|'
              'MATCH=%s' % (
                  load_name,
                  t120_membership[
                      'all_count'],
                  t120_membership[
                      'unsuppressed_count'],
                  t360_membership[
                      'all_count'],
                  t360_membership[
                      'unsuppressed_count'],
                  yes_no(match),
              ))
        expected_index += 1

    t120_load1_active = (
        t120_result[
            'membership'][
                'Load-1'][
                    'unsuppressed_count'] > 0)
    t120_load2_active = (
        t120_result[
            'membership'][
                'Load-2'][
                    'unsuppressed_count'] > 0)
    t120_load3_active = (
        t120_result[
            'membership'][
                'Load-3'][
                    'unsuppressed_count'] > 0)
    t360_load1_active = (
        t360_result[
            'membership'][
                'Load-1'][
                    'unsuppressed_count'] > 0)
    t360_load2_active = (
        t360_result[
            'membership'][
                'Load-2'][
                    'unsuppressed_count'] > 0)
    t360_load3_active = (
        t360_result[
            'membership'][
                'Load-3'][
                    'unsuppressed_count'] > 0)

    both_cforce_only = (
        not t120_load1_active and
        t120_load2_active and
        not t120_load3_active and
        not t360_load1_active and
        t360_load2_active and
        not t360_load3_active)

    both_all_active = (
        t120_load1_active and
        t120_load2_active and
        t120_load3_active and
        t360_load1_active and
        t360_load2_active and
        t360_load3_active)

    if both_cforce_only:
        classification = (
            'GRAVITY_AND_PRESSURE_REPOSITORY_ONLY_'
            'NOT_REFERENCED_BY_UNSUPPRESSED_LOADCASE')
        omission_explained = True
        load_state_value_probe_authorized = True
    elif both_all_active:
        classification = (
            'ALL_THREE_LOADS_REFERENCED_BY_'
            'UNSUPPRESSED_LOADCASE_BUT_T120_'
            'WRITEINPUT_OMITTED_DLOAD')
        omission_explained = False
        load_state_value_probe_authorized = True
    else:
        classification = (
            'MIXED_OR_DIFFERENT_LOADCASE_MEMBERSHIP_'
            'REQUIRES_REVIEW')
        omission_explained = False
        load_state_value_probe_authorized = False

    print('WRITEINPUT_DLOAD_OMISSION_EXPLAINED_BY_'
          'LOADCASE_MEMBERSHIP=%s' % (
              yes_no(omission_explained)))
    print('NATIVE_LOADCASE_CLASSIFICATION=%s' % (
        classification))
    print('NATIVE_STEP1_LOAD_STATE_VALUE_PREFLIGHT_'
          'ELIGIBLE_AFTER_READ_ONLY_SAFETY=%s' % (
              yes_no(
                  load_state_value_probe_authorized)))
    print('T360_CONTROLLED_EXPORT_GENERATION_'
          'AUTHORIZED=NO')
    print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
          'GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_'
          'AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED_FOR_NEXT_STEP=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('NATIVE_LOADCASE_COMPARISON_END')

    return {
        'exact_match':
            exact_match,
        'classification':
            classification,
        'omission_explained':
            omission_explained,
        'load_state_value_probe_authorized':
            load_state_value_probe_authorized,
    }


def print_header():
    print('MODULE_6_NATIVE_BUCKLE_LOADCASE_'
          'MEMBERSHIP_PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('PREVIOUS_PROVEN_RESULT='
          'T120_WRITEINPUT_STRUCTURE_PASS_'
          'RAW_CLOAD_1_RAW_DLOAD_0_RAW_DSLOAD_0')
    print('REQUIRED_MANUAL_PRECONDITION='
          'CLOSE_CURRENT_CAE_WITHOUT_SAVE_AND_'
          'REOPEN_EXACT_GS_BOUNDARY_CAE')
    print('AUDIT_SCOPE='
          'STEP1_BUCKLE_LOADCASE_REPOSITORY;'
          'LOAD_MEMBERSHIP;BOUNDARY_MEMBERSHIP;'
          'INCLUDE_ACTIVE_BASE_STATE_BC;SUPPRESSED')
    print('READ_ONLY_AUDIT=YES')
    print('LOAD_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('WORKING_DIRECTORY_CHANGE_ATTEMPTED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED_FOR_THIS_SCRIPT=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_action_flags():
    print('READ_ONLY_ACTION_FLAGS_BEGIN')
    print('MODEL_MODIFICATION_ATTEMPTED=%s' % (
        yes_no(
            MODEL_MODIFICATION_ATTEMPTED)))
    print('JOB_ACTION_ATTEMPTED=%s' % (
        yes_no(
            JOB_ACTION_ATTEMPTED)))
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=%s' % (
        yes_no(
            KEYWORDBLOCK_SYNCH_ATTEMPTED)))
    print('FILE_WRITE_ATTEMPTED=%s' % (
        yes_no(
            FILE_WRITE_ATTEMPTED)))
    print('MDB_SAVE_ATTEMPTED=%s' % (
        yes_no(
            MDB_SAVE_ATTEMPTED)))
    print('WORKING_DIRECTORY_CHANGE_ATTEMPTED=%s' % (
        yes_no(
            WORKING_DIRECTORY_CHANGE_ATTEMPTED)))
    print('READ_ONLY_ACTION_FLAGS_END')


def print_failure():
    print('MODULE_6_NATIVE_BUCKLE_LOADCASE_'
          'MEMBERSHIP_PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MEMBER_NAME=%s' % (
        CURRENT_MEMBER_NAME))
    print('FAILED_MODEL_LABEL=%s' % (
        CURRENT_MODEL_LABEL))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
    print('FAILED_STEP_NAME=%s' % (
        CURRENT_STEP_NAME))
    print('FAILED_LOADCASE_KEY=%s' % (
        CURRENT_LOADCASE_KEY))
    print('FAILED_SOURCE_PATH=%s' % (
        CURRENT_SOURCE_PATH))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = None
    operation_error = None
    comparison_result = None

    try:
        validate_environment_and_recovery()
        before_snapshot = capture_snapshot()

        t120_result = audit_model_loadcases(
            MODEL_TARGETS[0][0],
            MODEL_TARGETS[0][1])
        t360_result = audit_model_loadcases(
            MODEL_TARGETS[1][0],
            MODEL_TARGETS[1][1])

        comparison_result = (
            compare_native_loadcase_results(
                t120_result,
                t360_result))

    except Exception:
        operation_error = True
        print_failure()

    if before_snapshot is None:
        print('FINAL_READ_ONLY_SNAPSHOT_EVALUATED=NO')
        read_only_invariants = (
            not MODEL_MODIFICATION_ATTEMPTED and
            not JOB_ACTION_ATTEMPTED and
            not KEYWORDBLOCK_SYNCH_ATTEMPTED and
            not FILE_WRITE_ATTEMPTED and
            not MDB_SAVE_ATTEMPTED and
            not WORKING_DIRECTORY_CHANGE_ATTEMPTED)
    else:
        after_snapshot = capture_snapshot()
        print('FINAL_READ_ONLY_SNAPSHOT_EVALUATED=YES')
        read_only_invariants = compare_snapshots(
            before_snapshot,
            after_snapshot)

    print_action_flags()

    prohibited_actions_not_attempted = (
        not MODEL_MODIFICATION_ATTEMPTED and
        not JOB_ACTION_ATTEMPTED and
        not KEYWORDBLOCK_SYNCH_ATTEMPTED and
        not FILE_WRITE_ATTEMPTED and
        not MDB_SAVE_ATTEMPTED and
        not WORKING_DIRECTORY_CHANGE_ATTEMPTED)

    print('PROHIBITED_ACTIONS_NOT_ATTEMPTED=%s' % (
        yes_no(
            prohibited_actions_not_attempted)))

    safety_pass = (
        read_only_invariants and
        prohibited_actions_not_attempted)

    print('READ_ONLY_SAFETY_CONTRACT=%s' % (
        'PASS' if safety_pass else 'FAIL'))

    if operation_error is not None:
        print('NATIVE_STEP1_LOAD_STATE_VALUE_PREFLIGHT_'
              'GENERATION_AUTHORIZED=NO')
        print('T360_CONTROLLED_EXPORT_GENERATION_'
              'AUTHORIZED=NO')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_'
              'AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
        print('INPUT_FILE_WRITE_AUTHORIZED_FOR_NEXT_STEP=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if safety_pass:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END=ABORTED_READ_ONLY_'
                  'SAFETY_VIOLATION')

        return

    if comparison_result is None:
        print('SCRIPT_END=NORMAL_AFTER_UNRESOLVED_RESULT')
        return

    final_value_probe_authorized = (
        safety_pass and
        comparison_result[
            'load_state_value_probe_authorized'])

    print('NATIVE_STEP1_LOAD_STATE_VALUE_PREFLIGHT_'
          'GENERATION_AUTHORIZED=%s' % (
              yes_no(
                  final_value_probe_authorized)))

    if safety_pass:
        print('MODULE_6_NATIVE_BUCKLE_LOADCASE_'
              'MEMBERSHIP_PREFLIGHT_COMPLETED')
        print('SCRIPT_END=NORMAL')
    else:
        print('SCRIPT_END=ABORTED_READ_ONLY_'
              'SAFETY_VIOLATION')


main()

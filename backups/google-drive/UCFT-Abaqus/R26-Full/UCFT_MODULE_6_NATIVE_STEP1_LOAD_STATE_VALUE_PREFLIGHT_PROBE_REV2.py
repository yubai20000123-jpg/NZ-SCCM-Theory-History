# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_NATIVE_STEP1_LOAD_STATE_'
    'VALUE_PREFLIGHT_PROBE.py')
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_M6_NATIVE_LOAD_STATE_VALUE_R2_'
    'INITIALSTEP_LOADCASES_RUNTIME_GUARD')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')

T120_MODEL_LABEL = 'T120_NATIVE'
T120_MODEL_NAME = 'Buckle-Test-T120-0707'
T360_MODEL_LABEL = 'T360_NATIVE'
T360_MODEL_NAME = 'Buckle-Test-T120-360-0707'

T120_EXPORT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp')
T360_EXPORT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp')

EXPECTED_T120_EXPORT_SHA256 = (
    '38a6c82fce9fce7d85134bafe9595bb4'
    '164527eddba452990fd7207de850c173')

EXPECTED_KEYWORDBLOCK_BASELINES = {
    T120_MODEL_LABEL: {
        'edited_text': '1',
        'last_synch_count': 1785628349.41,
        'sieblock_count': 703,
        'cload_count': 1,
        'dload_count': 0,
        'dsload_count': 0,
    },
    T360_MODEL_LABEL: {
        'edited_text': '1',
        'last_synch_count': 1785633564.41,
        'sieblock_count': 703,
        'cload_count': 1,
        'dload_count': 0,
        'dsload_count': 0,
    },
}

KEYWORDBLOCK_LAST_SYNCH_TOLERANCE = 0.1
ZERO_TOLERANCE = 1.0e-15

EXPECTED_LOAD_KEYS = (
    'Load-1',
    'Load-2',
    'Load-3',
)

EXPECTED_LOAD_RUNTIME_TYPES = {
    'Load-1': 'Gravity',
    'Load-2': 'ConcentratedForce',
    'Load-3': 'Pressure',
}

EXPECTED_STATE_RUNTIME_TYPES = {
    'Load-1': 'GravityState',
    'Load-2': 'ConcentratedForceState',
    'Load-3': 'PressureState',
}

EXPECTED_STEP1_STATE_STATUS = 'CREATED'
EXPECTED_STEP1_RUNTIME_TYPE = 'BuckleStep'

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MODEL_LABEL = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_LOAD_KEY = 'NONE'
CURRENT_STATE_RUNTIME_TYPE = 'NONE'
CURRENT_MEMBER_NAME = 'NONE'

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


def set_context(
        stage,
        model_label,
        model_name,
        load_key,
        state_runtime_type,
        member_name):

    global CURRENT_STAGE
    global CURRENT_MODEL_LABEL
    global CURRENT_MODEL_NAME
    global CURRENT_LOAD_KEY
    global CURRENT_STATE_RUNTIME_TYPE
    global CURRENT_MEMBER_NAME

    CURRENT_STAGE = stage
    CURRENT_MODEL_LABEL = model_label
    CURRENT_MODEL_NAME = model_name
    CURRENT_LOAD_KEY = load_key
    CURRENT_STATE_RUNTIME_TYPE = state_runtime_type
    CURRENT_MEMBER_NAME = member_name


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
            return value.decode(
                'utf-8')
        except UnicodeDecodeError:
            return value.decode(
                'latin-1')

    return TEXT_TYPE(value)


def ascii_safe_text(value):
    escaped = text_value(
        value).encode(
            'unicode_escape')

    if isinstance(escaped, TEXT_TYPE):
        return escaped

    return escaped.decode(
        'ascii')


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            text_value(value)))


def sorted_keys(repository):
    values = list(
        repository.keys())
    values.sort(
        key=text_value)
    return tuple(values)


def value_bytes(value):
    if isinstance(value, BINARY_TYPE):
        return value

    if isinstance(value, TEXT_TYPE):
        return value.encode(
            'utf-8')

    return TEXT_TYPE(value).encode(
        'utf-8')


def sha256_bytes(data):
    return hashlib.sha256(
        data).hexdigest()


def sha256_text_sequence(values):
    digest = hashlib.sha256()
    index = 0

    while index < len(values):
        item = value_bytes(
            values[index])
        digest.update(
            str(len(item)).encode(
                'ascii'))
        digest.update(
            b':')
        digest.update(
            item)
        digest.update(
            b'\n')
        index += 1

    return digest.hexdigest()


def read_binary_file(path_name):
    stream = open(
        path_name,
        'rb')

    try:
        return stream.read()
    finally:
        stream.close()


def keyword_name_from_line(line):
    value = line.strip()

    if isinstance(value, bytes):
        if not value.startswith(
                b'*'):
            return ''

        if value.startswith(
                b'**'):
            return ''

        value = value[1:]
        comma_index = value.find(
            b',')

        if comma_index >= 0:
            value = value[
                :comma_index]

        try:
            return value.strip().decode(
                'ascii').upper()
        except UnicodeDecodeError:
            return ''

    if not value.startswith(
            '*'):
        return ''

    if value.startswith(
            '**'):
        return ''

    value = value[1:]
    comma_index = value.find(
        ',')

    if comma_index >= 0:
        value = value[
            :comma_index]

    return value.strip().upper()


def parse_keyword_counts(lines):
    counts = {}
    index = 0

    while index < len(lines):
        keyword = keyword_name_from_line(
            lines[index])

        if keyword:
            counts[
                keyword] = (
                    counts.get(
                        keyword,
                        0) + 1)

        index += 1

    return counts


def repository_signature(repository):
    keys = sorted_keys(
        repository)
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


def keyword_block_snapshot(model):
    blocks = model.keywordBlock.sieBlocks
    lines = []
    index = 0

    while index < len(blocks):
        lines.extend(
            value_bytes(
                blocks[index]).splitlines())
        index += 1

    counts = parse_keyword_counts(
        lines)

    return (
        text_value(
            model.keywordBlock.edited),
        float(
            model.keywordBlock.lastSynchCount),
        len(blocks),
        sha256_text_sequence(
            blocks),
        counts.get(
            'CLOAD',
            0),
        counts.get(
            'DLOAD',
            0),
        counts.get(
            'DSLOAD',
            0),
    )


def state_repository_signature(step_object):
    return (
        repository_signature(
            step_object.boundaryConditionStates),
        repository_signature(
            step_object.loadStates),
        repository_signature(
            step_object.interactionStates),
    )


def step_loadcase_snapshot_signature(
        step_name,
        step_object):

    runtime_type = type_name(
        step_object)

    if (
            step_name == 'Initial' and
            runtime_type == 'InitialStep'):

        return (
            'R2019X_INITIALSTEP_LOADCASES_'
            'DIRECT_MEMBER_NOT_READ',
        )

    if (
            step_name == 'Step-1' and
            runtime_type == 'BuckleStep'):

        return repository_signature(
            step_object.loadCases)

    raise AuditContractError(
        'UNEXPECTED_STEP_NAME_OR_RUNTIME_TYPE_'
        'IN_SNAPSHOT')


def target_nonvalue_signature(model):
    step_keys = sorted_keys(
        model.steps)
    step_records = []
    index = 0

    while index < len(step_keys):
        step_name = step_keys[index]
        step_object = model.steps[
            step_name]
        step_records.append(
            (
                text_value(
                    step_name),
                type_qualified_name(
                    step_object),
                state_repository_signature(
                    step_object),
                step_loadcase_snapshot_signature(
                    step_name,
                    step_object),
            ))
        index += 1

    return (
        repository_signature(
            model.parts),
        repository_signature(
            model.materials),
        repository_signature(
            model.sections),
        repository_signature(
            model.amplitudes),
        repository_signature(
            model.steps),
        repository_signature(
            model.boundaryConditions),
        repository_signature(
            model.loads),
        repository_signature(
            model.constraints),
        repository_signature(
            model.interactions),
        repository_signature(
            model.interactionProperties),
        repository_signature(
            model.fieldOutputRequests),
        repository_signature(
            model.historyOutputRequests),
        repository_signature(
            model.rootAssembly.instances),
        repository_signature(
            model.rootAssembly.modelInstances),
        repository_signature(
            model.rootAssembly.sets),
        repository_signature(
            model.rootAssembly.surfaces),
        tuple(step_records),
    )


def file_signature(path_name):
    if not os.path.isfile(
            path_name):
        return (
            normalize_path(
                path_name),
            False,
            0,
            'NONE',
        )

    data = read_binary_file(
        path_name)

    return (
        normalize_path(
            path_name),
        True,
        len(data),
        sha256_bytes(
            data),
    )


def capture_snapshot():
    return {
        'mdb_path':
            text_value(
                mdb.pathName),
        'working_directory':
            text_value(
                os.getcwd()),
        'model_repository':
            repository_signature(
                mdb.models),
        'job_repository':
            repository_signature(
                mdb.jobs),
        't120_nonvalue':
            target_nonvalue_signature(
                mdb.models[
                    T120_MODEL_NAME]),
        't360_nonvalue':
            target_nonvalue_signature(
                mdb.models[
                    T360_MODEL_NAME]),
        't120_keyword':
            keyword_block_snapshot(
                mdb.models[
                    T120_MODEL_NAME]),
        't360_keyword':
            keyword_block_snapshot(
                mdb.models[
                    T360_MODEL_NAME]),
        't120_export':
            file_signature(
                T120_EXPORT_PATH),
        't360_export':
            file_signature(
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
            'MODEL_REPOSITORY_UNCHANGED',
            before_snapshot[
                'model_repository'] ==
            after_snapshot[
                'model_repository'],
        ),
        (
            'JOB_REPOSITORY_UNCHANGED',
            before_snapshot[
                'job_repository'] ==
            after_snapshot[
                'job_repository'],
        ),
        (
            'T120_NONVALUE_STATE_UNCHANGED',
            before_snapshot[
                't120_nonvalue'] ==
            after_snapshot[
                't120_nonvalue'],
        ),
        (
            'T360_NONVALUE_STATE_UNCHANGED',
            before_snapshot[
                't360_nonvalue'] ==
            after_snapshot[
                't360_nonvalue'],
        ),
        (
            'T120_KEYWORDBLOCK_UNCHANGED',
            before_snapshot[
                't120_keyword'] ==
            after_snapshot[
                't120_keyword'],
        ),
        (
            'T360_KEYWORDBLOCK_UNCHANGED',
            before_snapshot[
                't360_keyword'] ==
            after_snapshot[
                't360_keyword'],
        ),
        (
            'T120_EXPORT_FILE_UNCHANGED',
            before_snapshot[
                't120_export'] ==
            after_snapshot[
                't120_export'],
        ),
        (
            'T360_EXPORT_FILE_STATE_UNCHANGED',
            before_snapshot[
                't360_export'] ==
            after_snapshot[
                't360_export'],
        ),
    )

    all_pass = True
    index = 0

    while index < len(checks):
        print('%s=%s' % (
            checks[index][0],
            yes_no(
                checks[index][1]),
        ))

        if not checks[index][1]:
            all_pass = False

        index += 1

    return all_pass


def validate_keyword_baseline(
        model_label,
        model_name):

    model = mdb.models[
        model_name]
    snapshot = keyword_block_snapshot(
        model)
    baseline = (
        EXPECTED_KEYWORDBLOCK_BASELINES[
            model_label])

    edited_match = (
        snapshot[0] ==
        baseline[
            'edited_text'])
    last_synch_match = (
        abs(
            snapshot[1] -
            baseline[
                'last_synch_count']) <=
        KEYWORDBLOCK_LAST_SYNCH_TOLERANCE)
    block_count_match = (
        snapshot[2] ==
        baseline[
            'sieblock_count'])
    cload_match = (
        snapshot[4] ==
        baseline[
            'cload_count'])
    dload_match = (
        snapshot[5] ==
        baseline[
            'dload_count'])
    dsload_match = (
        snapshot[6] ==
        baseline[
            'dsload_count'])

    print('KEYWORDBLOCK_BASELINE_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % (
        model_label))
    print('MODEL_NAME=%s' % (
        model_name))
    print('EDITED=%s|EXPECTED=%s|MATCH=%s' % (
        snapshot[0],
        baseline[
            'edited_text'],
        yes_no(
            edited_match),
    ))
    print('LAST_SYNCH_COUNT=%.12g|EXPECTED=%.12g|'
          'TOLERANCE=%.12g|MATCH=%s' % (
              snapshot[1],
              baseline[
                  'last_synch_count'],
              KEYWORDBLOCK_LAST_SYNCH_TOLERANCE,
              yes_no(
                  last_synch_match),
          ))
    print('SIEBLOCK_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
        snapshot[2],
        baseline[
            'sieblock_count'],
        yes_no(
            block_count_match),
    ))
    print('SIEBLOCK_SEQUENCE_SHA256=%s' % (
        snapshot[3]))
    print('RAW_CLOAD_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
        snapshot[4],
        baseline[
            'cload_count'],
        yes_no(
            cload_match),
    ))
    print('RAW_DLOAD_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
        snapshot[5],
        baseline[
            'dload_count'],
        yes_no(
            dload_match),
    ))
    print('RAW_DSLOAD_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
        snapshot[6],
        baseline[
            'dsload_count'],
        yes_no(
            dsload_match),
    ))
    print('KEYWORDBLOCK_BASELINE_RECORD_END')

    return (
        edited_match and
        last_synch_match and
        block_count_match and
        cload_match and
        dload_match and
        dsload_match)


def validate_environment_and_recovered_baseline():
    set_context(
        'VALIDATE_ENVIRONMENT_AND_RECOVERED_BASELINE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('ENVIRONMENT_AND_RECOVERED_BASELINE_BEGIN')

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
    models_present = (
        T120_MODEL_NAME in
        mdb.models.keys() and
        T360_MODEL_NAME in
        mdb.models.keys())
    t120_export_present = (
        os.path.isfile(
            T120_EXPORT_PATH))
    t360_export_absent = (
        not os.path.exists(
            T360_EXPORT_PATH))

    print('EXACT_CAE_PATH_MATCH=%s' % (
        yes_no(
            cae_match)))
    print('EXACT_WORKING_DIRECTORY_MATCH=%s' % (
        yes_no(
            cwd_match)))
    print('BOTH_NATIVE_MODELS_PRESENT=%s' % (
        yes_no(
            models_present)))
    print('T120_EXPORT_FILE_PRESENT=%s' % (
        yes_no(
            t120_export_present)))
    print('T360_EXPORT_FILE_ABSENT=%s' % (
        yes_no(
            t360_export_absent)))

    if not cae_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    if not cwd_match:
        raise AuditContractError(
            'EXACT_WORKING_DIRECTORY_MISMATCH')

    if not models_present:
        raise AuditContractError(
            'REQUIRED_NATIVE_MODEL_MISSING')

    if not t120_export_present:
        raise AuditContractError(
            'T120_EXPORT_FILE_MISSING')

    if not t360_export_absent:
        raise AuditContractError(
            'UNEXPECTED_T360_EXPORT_FILE_PRESENT')

    t120_hash = file_signature(
        T120_EXPORT_PATH)[3]
    hash_match = (
        t120_hash ==
        EXPECTED_T120_EXPORT_SHA256)

    print('T120_EXPORT_SHA256=%s' % (
        t120_hash))
    print('T120_EXPORT_SHA256_MATCH=%s' % (
        yes_no(
            hash_match)))

    if not hash_match:
        raise AuditContractError(
            'T120_EXPORT_SHA256_MISMATCH')

    t120_baseline = validate_keyword_baseline(
        T120_MODEL_LABEL,
        T120_MODEL_NAME)
    t360_baseline = validate_keyword_baseline(
        T360_MODEL_LABEL,
        T360_MODEL_NAME)

    baseline_pass = (
        t120_baseline and
        t360_baseline)

    print('CAE_SESSION_RECOVERED_BASELINE=%s' % (
        'PASS'
        if baseline_pass
        else
        'FAIL'))

    if not baseline_pass:
        raise AuditContractError(
            'CAE_SESSION_NOT_AT_RECOVERED_BASELINE')

    print('ENVIRONMENT_AND_RECOVERED_BASELINE=PASS')
    print('ENVIRONMENT_AND_RECOVERED_BASELINE_END')


def value_kind(value):
    if value is None:
        return 'NONE'

    if isinstance(
            value,
            INTEGER_TYPES):
        return 'INTEGER'

    if isinstance(
            value,
            float):
        return 'FLOAT'

    if isinstance(
            value,
            complex):
        return 'COMPLEX'

    return type_qualified_name(
        value)


def numeric_value(value):
    return isinstance(
        value,
        INTEGER_TYPES + (
            float,
            complex,
        ))


def numeric_abs(value):
    if numeric_value(
            value):
        return abs(value)

    return None


def numeric_nonzero(value):
    magnitude = numeric_abs(
        value)

    if magnitude is None:
        return False

    return magnitude > ZERO_TOLERANCE


def state_marker_allows_value(
        marker_text):

    return marker_text not in (
        'UNSET',
        'FREED',
    )


def print_member_record(
        member_name,
        value):

    print('STATE_MEMBER_RECORD=%s|'
          'RUNTIME_TYPE=%s|VALUE=%s|'
          'NUMERIC=%s|ABS=%s|NONZERO=%s' % (
              member_name,
              value_kind(
                  value),
              ascii_safe_text(
                  value),
              yes_no(
                  numeric_value(
                      value)),
              (
                  'NONE'
                  if numeric_abs(
                      value) is None
                  else
                  '%.17g' % (
                      numeric_abs(
                          value))
              ),
              yes_no(
                  numeric_nonzero(
                      value)),
          ))


def read_gravity_state(
        state_object,
        model_label,
        model_name,
        load_key):

    runtime_type = type_name(
        state_object)
    values = {}

    set_context(
        'READ_GRAVITY_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'comp1')
    values['comp1'] = state_object.comp1
    print_member_record(
        'comp1',
        values[
            'comp1'])

    set_context(
        'READ_GRAVITY_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'comp2')
    values['comp2'] = state_object.comp2
    print_member_record(
        'comp2',
        values[
            'comp2'])

    set_context(
        'READ_GRAVITY_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'comp3')
    values['comp3'] = state_object.comp3
    print_member_record(
        'comp3',
        values[
            'comp3'])

    set_context(
        'READ_GRAVITY_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'comp1State')
    values['comp1State'] = (
        text_value(
            state_object.comp1State))
    print('STATE_MARKER_RECORD=comp1State|VALUE=%s' % (
        values[
            'comp1State']))

    set_context(
        'READ_GRAVITY_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'comp2State')
    values['comp2State'] = (
        text_value(
            state_object.comp2State))
    print('STATE_MARKER_RECORD=comp2State|VALUE=%s' % (
        values[
            'comp2State']))

    set_context(
        'READ_GRAVITY_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'comp3State')
    values['comp3State'] = (
        text_value(
            state_object.comp3State))
    print('STATE_MARKER_RECORD=comp3State|VALUE=%s' % (
        values[
            'comp3State']))

    set_context(
        'READ_GRAVITY_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'amplitude')
    values['amplitude'] = (
        text_value(
            state_object.amplitude))
    print('STATE_TEXT_RECORD=amplitude|VALUE=%s' % (
        ascii_safe_text(
            values[
                'amplitude'])))

    set_context(
        'READ_GRAVITY_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'amplitudeState')
    values['amplitudeState'] = (
        text_value(
            state_object.amplitudeState))
    print('STATE_MARKER_RECORD=amplitudeState|VALUE=%s' % (
        values[
            'amplitudeState']))

    active = (
        (
            numeric_nonzero(
                values[
                    'comp1']) and
            state_marker_allows_value(
                values[
                    'comp1State'])
        ) or
        (
            numeric_nonzero(
                values[
                    'comp2']) and
            state_marker_allows_value(
                values[
                    'comp2State'])
        ) or
        (
            numeric_nonzero(
                values[
                    'comp3']) and
            state_marker_allows_value(
                values[
                    'comp3State'])
        ))

    values[
        'effective_nonzero'] = active

    print('GRAVITY_EFFECTIVE_NONZERO_COMPONENT_PRESENT=%s' % (
        yes_no(
            active)))

    return values


def read_concentrated_force_state(
        state_object,
        model_label,
        model_name,
        load_key):

    runtime_type = type_name(
        state_object)
    values = {}

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'cf1')
    values['cf1'] = state_object.cf1
    print_member_record(
        'cf1',
        values[
            'cf1'])

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'cf2')
    values['cf2'] = state_object.cf2
    print_member_record(
        'cf2',
        values[
            'cf2'])

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'cf3')
    values['cf3'] = state_object.cf3
    print_member_record(
        'cf3',
        values[
            'cf3'])

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'cf1State')
    values['cf1State'] = (
        text_value(
            state_object.cf1State))
    print('STATE_MARKER_RECORD=cf1State|VALUE=%s' % (
        values[
            'cf1State']))

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'cf2State')
    values['cf2State'] = (
        text_value(
            state_object.cf2State))
    print('STATE_MARKER_RECORD=cf2State|VALUE=%s' % (
        values[
            'cf2State']))

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'cf3State')
    values['cf3State'] = (
        text_value(
            state_object.cf3State))
    print('STATE_MARKER_RECORD=cf3State|VALUE=%s' % (
        values[
            'cf3State']))

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'amplitude')
    values['amplitude'] = (
        text_value(
            state_object.amplitude))
    print('STATE_TEXT_RECORD=amplitude|VALUE=%s' % (
        ascii_safe_text(
            values[
                'amplitude'])))

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'amplitudeState')
    values['amplitudeState'] = (
        text_value(
            state_object.amplitudeState))
    print('STATE_MARKER_RECORD=amplitudeState|VALUE=%s' % (
        values[
            'amplitudeState']))

    active = (
        (
            numeric_nonzero(
                values[
                    'cf1']) and
            state_marker_allows_value(
                values[
                    'cf1State'])
        ) or
        (
            numeric_nonzero(
                values[
                    'cf2']) and
            state_marker_allows_value(
                values[
                    'cf2State'])
        ) or
        (
            numeric_nonzero(
                values[
                    'cf3']) and
            state_marker_allows_value(
                values[
                    'cf3State'])
        ))

    values[
        'effective_nonzero'] = active

    print('CONCENTRATED_FORCE_EFFECTIVE_NONZERO_'
          'COMPONENT_PRESENT=%s' % (
              yes_no(
                  active)))

    return values


def read_pressure_state(
        state_object,
        model_label,
        model_name,
        load_key):

    runtime_type = type_name(
        state_object)
    values = {}

    set_context(
        'READ_PRESSURE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'magnitude')
    values['magnitude'] = (
        state_object.magnitude)
    print_member_record(
        'magnitude',
        values[
            'magnitude'])

    set_context(
        'READ_PRESSURE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'magnitudeState')
    values['magnitudeState'] = (
        text_value(
            state_object.magnitudeState))
    print('STATE_MARKER_RECORD=magnitudeState|VALUE=%s' % (
        values[
            'magnitudeState']))

    set_context(
        'READ_PRESSURE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'hZero')
    values['hZero'] = (
        state_object.hZero)
    print_member_record(
        'hZero',
        values[
            'hZero'])

    set_context(
        'READ_PRESSURE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'hZeroState')
    values['hZeroState'] = (
        text_value(
            state_object.hZeroState))
    print('STATE_MARKER_RECORD=hZeroState|VALUE=%s' % (
        values[
            'hZeroState']))

    set_context(
        'READ_PRESSURE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'hReference')
    values['hReference'] = (
        state_object.hReference)
    print_member_record(
        'hReference',
        values[
            'hReference'])

    set_context(
        'READ_PRESSURE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'hReferenceState')
    values['hReferenceState'] = (
        text_value(
            state_object.hReferenceState))
    print('STATE_MARKER_RECORD=hReferenceState|VALUE=%s' % (
        values[
            'hReferenceState']))

    set_context(
        'READ_PRESSURE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'amplitude')
    values['amplitude'] = (
        text_value(
            state_object.amplitude))
    print('STATE_TEXT_RECORD=amplitude|VALUE=%s' % (
        ascii_safe_text(
            values[
                'amplitude'])))

    set_context(
        'READ_PRESSURE_STATE_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'amplitudeState')
    values['amplitudeState'] = (
        text_value(
            state_object.amplitudeState))
    print('STATE_MARKER_RECORD=amplitudeState|VALUE=%s' % (
        values[
            'amplitudeState']))

    active = (
        numeric_nonzero(
            values[
                'magnitude']) and
        state_marker_allows_value(
            values[
                'magnitudeState']))

    values[
        'effective_nonzero'] = active

    print('PRESSURE_EFFECTIVE_NONZERO_MAGNITUDE_PRESENT=%s' % (
        yes_no(
            active)))

    return values


def read_load_object_common_members(
        load_object,
        model_label,
        model_name,
        load_key):

    runtime_type = type_name(
        load_object)
    values = {}

    set_context(
        'READ_LOAD_OBJECT_COMMON_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'name')
    values['name'] = text_value(
        load_object.name)

    set_context(
        'READ_LOAD_OBJECT_COMMON_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'distributionType')
    values['distributionType'] = text_value(
        load_object.distributionType)

    set_context(
        'READ_LOAD_OBJECT_COMMON_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'field')
    values['field'] = text_value(
        load_object.field)

    set_context(
        'READ_LOAD_OBJECT_COMMON_MEMBERS',
        model_label,
        model_name,
        load_key,
        runtime_type,
        'region')
    values['region'] = (
        load_object.region)

    region_is_tuple = isinstance(
        values[
            'region'],
        tuple)
    region_values = []

    if region_is_tuple:
        index = 0

        while index < len(
                values[
                    'region']):

            region_values.append(
                ascii_safe_text(
                    values[
                        'region'][index]))
            index += 1

    print('LOAD_OBJECT_COMMON_RECORD='
          'NAME=%s|RUNTIME_TYPE=%s|'
          'DISTRIBUTION_TYPE=%s|FIELD=%s|'
          'REGION_RUNTIME_TYPE=%s|'
          'REGION_IS_TUPLE=%s|'
          'REGION_LENGTH=%d|REGION_VALUES=%s' % (
              values[
                  'name'],
              runtime_type,
              values[
                  'distributionType'],
              ascii_safe_text(
                  values[
                      'field']),
              type_qualified_name(
                  values[
                      'region']),
              yes_no(
                  region_is_tuple),
              (
                  len(
                      values[
                          'region'])
                  if region_is_tuple
                  else
                  -1
              ),
              (
                  ';'.join(
                      region_values)
                  if region_values
                  else
                  'NONE'
              ),
          ))

    return values


def audit_model_state_values(
        model_label,
        model_name):

    set_context(
        'AUDIT_MODEL_STEP1_LOAD_STATE_VALUES',
        model_label,
        model_name,
        'NONE',
        'NONE',
        'NONE')

    model = mdb.models[
        model_name]
    step_object = model.steps[
        'Step-1']
    step_runtime_type = type_name(
        step_object)
    step_type_match = (
        step_runtime_type ==
        EXPECTED_STEP1_RUNTIME_TYPE)
    loadcase_count = len(
        step_object.loadCases)
    load_keys = sorted_keys(
        model.loads)
    state_keys = sorted_keys(
        step_object.loadStates)

    print('MODEL_STEP1_LOAD_STATE_VALUE_AUDIT_BEGIN')
    print('MODEL_LABEL=%s' % (
        model_label))
    print('MODEL_NAME=%s' % (
        model_name))
    print('STEP_RUNTIME_TYPE=%s' % (
        step_runtime_type))
    print('STEP_RUNTIME_TYPE_MATCH=%s' % (
        yes_no(
            step_type_match)))
    print('LOADCASE_COUNT=%d' % (
        loadcase_count))
    print('LOADCASE_ROUTE_APPLICABLE=%s' % (
        yes_no(
            loadcase_count > 0)))
    print('MODEL_LOAD_KEYS=%s' % (
        ';'.join(
            load_keys)))
    print('STEP1_LOAD_STATE_KEYS=%s' % (
        ';'.join(
            state_keys)))

    keys_match = (
        load_keys ==
        EXPECTED_LOAD_KEYS and
        state_keys ==
        EXPECTED_LOAD_KEYS)

    print('LOAD_AND_STATE_KEYS_MATCH=%s' % (
        yes_no(
            keys_match)))

    if not step_type_match:
        raise AuditContractError(
            'STEP1_RUNTIME_TYPE_MISMATCH')

    if loadcase_count != 0:
        raise AuditContractError(
            'UNEXPECTED_NONZERO_LOADCASE_COUNT')

    if not keys_match:
        raise AuditContractError(
            'LOAD_OR_STATE_KEYS_MISMATCH')

    results = {}
    index = 0

    while index < len(
            EXPECTED_LOAD_KEYS):

        load_key = EXPECTED_LOAD_KEYS[
            index]
        load_object = model.loads[
            load_key]
        state_object = step_object.loadStates[
            load_key]
        load_runtime_type = type_name(
            load_object)
        state_runtime_type = type_name(
            state_object)
        expected_load_type = (
            EXPECTED_LOAD_RUNTIME_TYPES[
                load_key])
        expected_state_type = (
            EXPECTED_STATE_RUNTIME_TYPES[
                load_key])

        set_context(
            'VALIDATE_LOAD_AND_STATE_RUNTIME_TYPES',
            model_label,
            model_name,
            load_key,
            state_runtime_type,
            'status')

        status_text = text_value(
            state_object.status)
        load_type_match = (
            load_runtime_type ==
            expected_load_type)
        state_type_match = (
            state_runtime_type ==
            expected_state_type)
        status_match = (
            status_text ==
            EXPECTED_STEP1_STATE_STATUS)

        print('LOAD_STATE_VALUE_RECORD_BEGIN')
        print('LOAD_KEY=%s' % (
            load_key))
        print('LOAD_RUNTIME_TYPE=%s|EXPECTED=%s|'
              'MATCH=%s' % (
                  load_runtime_type,
                  expected_load_type,
                  yes_no(
                      load_type_match),
              ))
        print('STATE_RUNTIME_TYPE=%s|EXPECTED=%s|'
              'MATCH=%s' % (
                  state_runtime_type,
                  expected_state_type,
                  yes_no(
                      state_type_match),
              ))
        print('STATE_STATUS=%s|EXPECTED=%s|MATCH=%s' % (
            status_text,
            EXPECTED_STEP1_STATE_STATUS,
            yes_no(
                status_match),
        ))

        if (
                not load_type_match or
                not state_type_match or
                not status_match):

            raise AuditContractError(
                'LOAD_STATE_RUNTIME_CONTRACT_MISMATCH')

        object_values = (
            read_load_object_common_members(
                load_object,
                model_label,
                model_name,
                load_key))

        if load_key == 'Load-1':
            state_values = read_gravity_state(
                state_object,
                model_label,
                model_name,
                load_key)
        elif load_key == 'Load-2':
            state_values = (
                read_concentrated_force_state(
                    state_object,
                    model_label,
                    model_name,
                    load_key))
        else:
            state_values = read_pressure_state(
                state_object,
                model_label,
                model_name,
                load_key)

        results[
            load_key] = {
                'object_values':
                    object_values,
                'state_values':
                    state_values,
                'status':
                    status_text,
            }

        print('LOAD_STATE_VALUE_RECORD_END')
        index += 1

    print('MODEL_STEP1_LOAD_STATE_VALUE_AUDIT=PASS')
    print('MODEL_STEP1_LOAD_STATE_VALUE_AUDIT_END')

    return results


def comparable_scalar(value):
    if numeric_value(
            value):
        return (
            'NUMERIC',
            complex(
                value).real,
            complex(
                value).imag,
        )

    return (
        'TEXT',
        ascii_safe_text(
            value),
    )


def normalized_model_result(result):
    records = []
    load_keys = list(
        result.keys())
    load_keys.sort()
    load_index = 0

    while load_index < len(
            load_keys):

        load_key = load_keys[
            load_index]
        state_values = result[
            load_key][
                'state_values']
        keys = list(
            state_values.keys())
        keys.sort()
        value_records = []
        key_index = 0

        while key_index < len(keys):
            key = keys[key_index]
            value_records.append(
                (
                    key,
                    comparable_scalar(
                        state_values[
                            key]),
                ))
            key_index += 1

        object_values = result[
            load_key][
                'object_values']
        region_value = object_values[
            'region']

        if isinstance(
                region_value,
                tuple):

            region_record = tuple(
                ascii_safe_text(
                    item)
                for item in
                region_value)
        else:
            region_record = (
                type_qualified_name(
                    region_value),
            )

        records.append(
            (
                load_key,
                result[
                    load_key][
                        'status'],
                object_values[
                    'name'],
                object_values[
                    'distributionType'],
                object_values[
                    'field'],
                region_record,
                tuple(
                    value_records),
            ))
        load_index += 1

    return tuple(records)


def evaluate_state_value_results(
        t120_result,
        t360_result):

    set_context(
        'EVALUATE_NATIVE_LOAD_STATE_VALUE_RESULTS',
        'CROSS_MODEL',
        'T120_AND_T360_NATIVE',
        'Load-1;Load-2;Load-3',
        'ALL',
        'ALL')

    t120_signature = normalized_model_result(
        t120_result)
    t360_signature = normalized_model_result(
        t360_result)
    exact_match = (
        t120_signature ==
        t360_signature)

    t120_gravity_active = (
        t120_result[
            'Load-1'][
                'state_values'][
                    'effective_nonzero'])
    t120_cforce_active = (
        t120_result[
            'Load-2'][
                'state_values'][
                    'effective_nonzero'])
    t120_pressure_active = (
        t120_result[
            'Load-3'][
                'state_values'][
                    'effective_nonzero'])

    t360_gravity_active = (
        t360_result[
            'Load-1'][
                'state_values'][
                    'effective_nonzero'])
    t360_cforce_active = (
        t360_result[
            'Load-2'][
                'state_values'][
                    'effective_nonzero'])
    t360_pressure_active = (
        t360_result[
            'Load-3'][
                'state_values'][
                    'effective_nonzero'])

    active_pattern_match = (
        t120_gravity_active ==
        t360_gravity_active and
        t120_cforce_active ==
        t360_cforce_active and
        t120_pressure_active ==
        t360_pressure_active)

    print('NATIVE_LOAD_STATE_VALUE_COMPARISON_BEGIN')
    print('T120_T360_LOAD_STATE_VALUE_SIGNATURE_'
          'EXACT_MATCH=%s' % (
              yes_no(
                  exact_match)))
    print('ACTIVE_PATTERN_COMPARISON='
          'Load-1|T120=%s|T360=%s|MATCH=%s' % (
              yes_no(
                  t120_gravity_active),
              yes_no(
                  t360_gravity_active),
              yes_no(
                  t120_gravity_active ==
                  t360_gravity_active),
          ))
    print('ACTIVE_PATTERN_COMPARISON='
          'Load-2|T120=%s|T360=%s|MATCH=%s' % (
              yes_no(
                  t120_cforce_active),
              yes_no(
                  t360_cforce_active),
              yes_no(
                  t120_cforce_active ==
                  t360_cforce_active),
          ))
    print('ACTIVE_PATTERN_COMPARISON='
          'Load-3|T120=%s|T360=%s|MATCH=%s' % (
              yes_no(
                  t120_pressure_active),
              yes_no(
                  t360_pressure_active),
              yes_no(
                  t120_pressure_active ==
                  t360_pressure_active),
          ))
    print('ACTIVE_PATTERN_EXACT_MATCH=%s' % (
        yes_no(
            active_pattern_match)))

    zero_dload_pattern = (
        not t120_gravity_active and
        t120_cforce_active and
        not t120_pressure_active and
        not t360_gravity_active and
        t360_cforce_active and
        not t360_pressure_active)

    nonzero_omitted_pattern = (
        (
            t120_gravity_active or
            t120_pressure_active
        ) and
        t120_cforce_active)

    if (
            exact_match and
            zero_dload_pattern):

        classification = (
            'WRITEINPUT_DLOAD_OMISSION_EXPLAINED_'
            'BY_INACTIVE_OR_ZERO_GRAVITY_AND_PRESSURE_'
            'STATE_VALUES')
        next_probe_authorized = True
    elif (
            active_pattern_match and
            nonzero_omitted_pattern):

        classification = (
            'NONZERO_GRAVITY_OR_PRESSURE_STATE_PRESENT_'
            'BUT_T120_WRITEINPUT_OMITTED_DLOAD')
        next_probe_authorized = True
    elif not active_pattern_match:
        classification = (
            'T120_T360_NATIVE_LOAD_STATE_ACTIVE_PATTERN_'
            'DIFFERENCE_REQUIRES_REVIEW')
        next_probe_authorized = False
    else:
        classification = (
            'LOAD_STATE_VALUE_PATTERN_REQUIRES_'
            'ADDITIONAL_INTERPRETATION')
        next_probe_authorized = True

    print('NATIVE_LOAD_STATE_VALUE_CLASSIFICATION=%s' % (
        classification))
    print('NATIVE_LOAD_OUTPUT_SOURCE_CLOSURE_'
          'REVISION_2_PREFLIGHT_ELIGIBLE=%s' % (
              yes_no(
                  next_probe_authorized)))
    print('T360_CONTROLLED_EXPORT_GENERATION_AUTHORIZED=NO')
    print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
          'GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED_FOR_NEXT_STEP=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('NATIVE_LOAD_STATE_VALUE_COMPARISON_END')

    return classification


def print_header():
    print('MODULE_6_NATIVE_STEP1_LOAD_STATE_VALUE_'
          'PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('PREVIOUS_PROVEN_RESULT='
          'BOTH_NATIVE_BUCKLESTEP_LOADCASE_COUNT_0;'
          'LOADCASE_ROUTE_NOT_APPLICABLE;'
          'T120_WRITEINPUT_RAW_CLOAD_1_RAW_DLOAD_0_'
          'RAW_DSLOAD_0')
    print('AUDIT_SCOPE='
          'GRAVITYSTATE_COMP1_COMP2_COMP3_AND_STATES;'
          'CONCENTRATEDFORCESTATE_CF1_CF2_CF3_AND_STATES;'
          'PRESSURESTATE_MAGNITUDE_HZERO_HREFERENCE_AND_STATES;'
          'AMPLITUDE_AND_AMPLITUDESTATE;'
          'LOAD_COMMON_OBJECT_MEMBERS')
    print('READ_ONLY_AUDIT=YES')
    print('FIXED_DIRECT_MEMBER_SEQUENCE=YES')
    print('INITIALSTEP_LOADCASES_DIRECT_MEMBER_'
          'ACCESS_ATTEMPTED=NO')
    print('BUCKLESTEP_LOADCASES_DIRECT_MEMBER_'
          'ACCESS_ATTEMPTED=YES')
    print('REFLECTION_OR_EXCEPTION_MEMBER_POLLING=NO')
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
    print('MODULE_6_NATIVE_STEP1_LOAD_STATE_VALUE_'
          'PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MODEL_LABEL=%s' % (
        CURRENT_MODEL_LABEL))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
    print('FAILED_LOAD_KEY=%s' % (
        CURRENT_LOAD_KEY))
    print('FAILED_STATE_RUNTIME_TYPE=%s' % (
        CURRENT_STATE_RUNTIME_TYPE))
    print('FAILED_MEMBER_NAME=%s' % (
        CURRENT_MEMBER_NAME))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = None
    operation_error = None
    t120_result = None
    t360_result = None

    try:
        validate_environment_and_recovered_baseline()

        set_context(
            'CAPTURE_INITIAL_READ_ONLY_SNAPSHOT',
            'BOTH_NATIVE_MODELS',
            'T120_AND_T360_NATIVE',
            'NONE',
            'NONE',
            'NONE')
        before_snapshot = capture_snapshot()

        t120_result = audit_model_state_values(
            T120_MODEL_LABEL,
            T120_MODEL_NAME)
        t360_result = audit_model_state_values(
            T360_MODEL_LABEL,
            T360_MODEL_NAME)

    except Exception:
        operation_error = True
        print_failure()

    if before_snapshot is None:
        print('FINAL_READ_ONLY_SNAPSHOT_EVALUATED=NO')
        snapshot_pass = (
            not MODEL_MODIFICATION_ATTEMPTED and
            not JOB_ACTION_ATTEMPTED and
            not KEYWORDBLOCK_SYNCH_ATTEMPTED and
            not FILE_WRITE_ATTEMPTED and
            not MDB_SAVE_ATTEMPTED and
            not WORKING_DIRECTORY_CHANGE_ATTEMPTED)
    else:
        set_context(
            'CAPTURE_FINAL_READ_ONLY_SNAPSHOT',
            'BOTH_NATIVE_MODELS',
            'T120_AND_T360_NATIVE',
            'NONE',
            'NONE',
            'NONE')
        after_snapshot = capture_snapshot()
        print('FINAL_READ_ONLY_SNAPSHOT_EVALUATED=YES')
        snapshot_pass = compare_snapshots(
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

    read_only_safety = (
        snapshot_pass and
        prohibited_actions_not_attempted)

    print('READ_ONLY_SAFETY_CONTRACT=%s' % (
        'PASS'
        if read_only_safety
        else
        'FAIL'))

    if operation_error is not None:
        print('NATIVE_LOAD_STATE_TYPE_SPECIFIC_MEMBER_'
              'CONTRACT=FAILED_SAFE')
        print('NATIVE_LOAD_OUTPUT_SOURCE_CLOSURE_'
              'REVISION_2_PREFLIGHT_ELIGIBLE=NO')
        print('T360_CONTROLLED_EXPORT_GENERATION_AUTHORIZED=NO')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_safety:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END=ABORTED_READ_ONLY_'
                  'SAFETY_VIOLATION')

        return

    evaluate_state_value_results(
        t120_result,
        t360_result)

    print('NATIVE_LOAD_STATE_TYPE_SPECIFIC_MEMBER_'
          'CONTRACT=PASS')
    print('MODULE_6_NATIVE_STEP1_LOAD_STATE_VALUE_'
          'PREFLIGHT_COMPLETED')

    if read_only_safety:
        print('SCRIPT_END=NORMAL')
    else:
        print('SCRIPT_END=ABORTED_READ_ONLY_'
              'SAFETY_VIOLATION')


main()

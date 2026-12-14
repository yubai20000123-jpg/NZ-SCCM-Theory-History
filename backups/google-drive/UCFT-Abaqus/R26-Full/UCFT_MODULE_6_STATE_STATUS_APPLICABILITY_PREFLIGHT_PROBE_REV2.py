# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_STATE_STATUS_APPLICABILITY_'
    'PREFLIGHT_PROBE_REV2.py')
SCRIPT_REVISION = 2

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

MODEL_TARGETS = (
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

EXPECTED_MODEL_COUNTS = {
    'T120_NATIVE': {
        'boundaryConditions': 6,
        'loads': 3,
        'steps': 2,
        'fieldOutputRequests': 1,
        'historyOutputRequests': 3,
    },
    'T360_NATIVE': {
        'boundaryConditions': 6,
        'loads': 3,
        'steps': 2,
        'fieldOutputRequests': 1,
        'historyOutputRequests': 3,
    },
    'T120_ANALYSIS': {
        'boundaryConditions': 10,
        'loads': 0,
        'steps': 2,
        'fieldOutputRequests': 1,
        'historyOutputRequests': 3,
    },
    'T360_ANALYSIS': {
        'boundaryConditions': 84,
        'loads': 0,
        'steps': 2,
        'fieldOutputRequests': 3,
        'historyOutputRequests': 3,
    },
}

EXPECTED_STEP_RUNTIME_TYPES = {
    'T120_NATIVE': {
        'Initial': 'InitialStep',
        'Step-1': 'BuckleStep',
    },
    'T360_NATIVE': {
        'Initial': 'InitialStep',
        'Step-1': 'BuckleStep',
    },
    'T120_ANALYSIS': {
        'Initial': 'InitialStep',
        'Step-1': 'ExplicitDynamicsStep',
    },
    'T360_ANALYSIS': {
        'Initial': 'InitialStep',
        'Step-1': 'ExplicitDynamicsStep',
    },
}

EXPECTED_STATE_COUNTS = {
    'T120_NATIVE': {
        'Initial': {
            'boundaryConditionStates': 6,
            'loadStates': 3,
        },
        'Step-1': {
            'boundaryConditionStates': 6,
            'loadStates': 3,
        },
    },
    'T360_NATIVE': {
        'Initial': {
            'boundaryConditionStates': 6,
            'loadStates': 3,
        },
        'Step-1': {
            'boundaryConditionStates': 6,
            'loadStates': 3,
        },
    },
    'T120_ANALYSIS': {
        'Initial': {
            'boundaryConditionStates': 10,
            'loadStates': 0,
        },
        'Step-1': {
            'boundaryConditionStates': 10,
            'loadStates': 0,
        },
    },
    'T360_ANALYSIS': {
        'Initial': {
            'boundaryConditionStates': 84,
            'loadStates': 0,
        },
        'Step-1': {
            'boundaryConditionStates': 84,
            'loadStates': 0,
        },
    },
}

EXPECTED_STATE_TYPE_COUNTS = {
    'T120_NATIVE': {
        'Initial': {
            'boundaryConditionStates': {
                'DisplacementBCState': 6,
            },
            'loadStates': {
                'GravityState': 1,
                'ConcentratedForceState': 1,
                'PressureState': 1,
            },
        },
        'Step-1': {
            'boundaryConditionStates': {
                'DisplacementBCState': 6,
            },
            'loadStates': {
                'GravityState': 1,
                'ConcentratedForceState': 1,
                'PressureState': 1,
            },
        },
    },
    'T360_NATIVE': {
        'Initial': {
            'boundaryConditionStates': {
                'DisplacementBCState': 6,
            },
            'loadStates': {
                'GravityState': 1,
                'ConcentratedForceState': 1,
                'PressureState': 1,
            },
        },
        'Step-1': {
            'boundaryConditionStates': {
                'DisplacementBCState': 6,
            },
            'loadStates': {
                'GravityState': 1,
                'ConcentratedForceState': 1,
                'PressureState': 1,
            },
        },
    },
    'T120_ANALYSIS': {
        'Initial': {
            'boundaryConditionStates': {
                'DisplacementBCState': 10,
            },
            'loadStates': {},
        },
        'Step-1': {
            'boundaryConditionStates': {
                'DisplacementBCState': 10,
            },
            'loadStates': {},
        },
    },
    'T360_ANALYSIS': {
        'Initial': {
            'boundaryConditionStates': {
                'DisplacementBCState': 84,
            },
            'loadStates': {},
        },
        'Step-1': {
            'boundaryConditionStates': {
                'DisplacementBCState': 84,
            },
            'loadStates': {},
        },
    },
}

STATE_REPOSITORY_NAMES = (
    'boundaryConditionStates',
    'loadStates',
)

BOUNDARY_CONDITION_STATUS_VALUES = (
    'NOT_YET_ACTIVE',
    'CREATED',
    'PROPAGATED',
    'MODIFIED',
    'DEACTIVATED',
    'NO_LONGER_ACTIVE',
    'TYPE_NOT_APPLICABLE',
    'INSTANCE_NOT_APPLICABLE',
    'PROPAGATED_FROM_BASE_STATE',
    'MODIFIED_FROM_BASE_STATE',
    'DEACTIVATED_FROM_BASE_STATE',
    'BUILT_INTO_MODES',
)

LOAD_STATUS_VALUES = (
    'NOT_YET_ACTIVE',
    'CREATED',
    'PROPAGATED',
    'MODIFIED',
    'DEACTIVATED',
    'NO_LONGER_ACTIVE',
    'TYPE_NOT_APPLICABLE',
    'INSTANCE_NOT_APPLICABLE',
    'BUILT_INTO_BASE_STATE',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MEMBER_NAME = 'NONE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_STEP_NAME = 'NONE'
CURRENT_REPOSITORY_NAME = 'NONE'
CURRENT_OBJECT_KEY = 'NONE'


class AuditContractError(Exception):
    pass


def set_context(
        stage,
        member_name,
        object_type,
        model_name,
        step_name,
        repository_name,
        object_key):

    global CURRENT_STAGE
    global CURRENT_MEMBER_NAME
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_STEP_NAME
    global CURRENT_REPOSITORY_NAME
    global CURRENT_OBJECT_KEY

    CURRENT_STAGE = stage
    CURRENT_MEMBER_NAME = member_name
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_STEP_NAME = step_name
    CURRENT_REPOSITORY_NAME = repository_name
    CURRENT_OBJECT_KEY = object_key


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def key_text(value):
    return str(value)


def type_name(value):
    return type(value).__name__


def type_qualified_name(value):
    return '%s.%s' % (
        type(value).__module__,
        type(value).__name__,
    )


def sorted_repository_keys(repository):
    keys = list(repository.keys())
    keys.sort(
        key=key_text)
    return tuple(keys)


def type_count_map(repository):
    result = {}
    keys = sorted_repository_keys(
        repository)
    index = 0

    while index < len(keys):
        runtime_type = type_name(
            repository[keys[index]])
        result[runtime_type] = (
            result.get(
                runtime_type, 0) + 1)
        index += 1

    return result


def count_text(counts):
    if not counts:
        return 'NONE'

    names = list(counts.keys())
    names.sort()
    values = []
    index = 0

    while index < len(names):
        name = names[index]
        values.append(
            '%s=%d' % (
                name,
                counts[name],
            ))
        index += 1

    return ';'.join(values)


def model_repository(
        model,
        repository_name):

    if repository_name == (
            'boundaryConditions'):
        return model.boundaryConditions

    if repository_name == 'loads':
        return model.loads

    if repository_name == 'steps':
        return model.steps

    if repository_name == (
            'fieldOutputRequests'):
        return model.fieldOutputRequests

    if repository_name == (
            'historyOutputRequests'):
        return model.historyOutputRequests

    raise AuditContractError(
        'UNSUPPORTED_MODEL_REPOSITORY')


def state_repository(
        step_object,
        repository_name):

    if repository_name == (
            'boundaryConditionStates'):
        return (
            step_object.boundaryConditionStates)

    if repository_name == 'loadStates':
        return step_object.loadStates

    raise AuditContractError(
        'UNSUPPORTED_STATE_REPOSITORY')


def repository_key_type_signature(
        repository):

    keys = sorted_repository_keys(
        repository)
    result = []
    index = 0

    while index < len(keys):
        key = keys[index]
        result.append(
            (
                key_text(key),
                type_qualified_name(
                    repository[key]),
            ))
        index += 1

    return tuple(result)


def capture_model_snapshot(
        model):

    repository_names = (
        'boundaryConditions',
        'loads',
        'steps',
        'fieldOutputRequests',
        'historyOutputRequests',
    )
    model_records = []
    index = 0

    while index < len(
            repository_names):

        repository_name = (
            repository_names[index])
        repository = model_repository(
            model,
            repository_name)
        model_records.append(
            (
                repository_name,
                repository_key_type_signature(
                    repository),
            ))
        index += 1

    step_keys = sorted_repository_keys(
        model.steps)
    state_records = []
    step_index = 0

    while step_index < len(step_keys):
        step_key = step_keys[
            step_index]
        step_object = model.steps[
            step_key]
        repository_index = 0

        while repository_index < len(
                STATE_REPOSITORY_NAMES):

            repository_name = (
                STATE_REPOSITORY_NAMES[
                    repository_index])
            repository = state_repository(
                step_object,
                repository_name)
            state_records.append(
                (
                    key_text(step_key),
                    repository_name,
                    repository_key_type_signature(
                        repository),
                ))
            repository_index += 1

        step_index += 1

    return (
        tuple(model_records),
        tuple(state_records),
    )


def capture_snapshot():
    model_names = list(
        mdb.models.keys())
    model_names.sort()

    job_names = list(
        mdb.jobs.keys())
    job_names.sort()

    model_records = []
    index = 0

    while index < len(MODEL_TARGETS):
        model_label = (
            MODEL_TARGETS[index][0])
        model_name = (
            MODEL_TARGETS[index][1])
        model_records.append(
            (
                model_label,
                model_name,
                capture_model_snapshot(
                    mdb.models[model_name]),
            ))
        index += 1

    return {
        'model_names':
            tuple(model_names),
        'job_names':
            tuple(job_names),
        'mdb_path':
            str(mdb.pathName),
        'working_directory':
            str(os.getcwd()),
        'model_records':
            tuple(model_records),
    }


def compare_snapshots(
        before_snapshot,
        after_snapshot):

    model_names_match = (
        before_snapshot['model_names'] ==
        after_snapshot['model_names'])
    job_names_match = (
        before_snapshot['job_names'] ==
        after_snapshot['job_names'])
    mdb_path_match = (
        before_snapshot['mdb_path'] ==
        after_snapshot['mdb_path'])
    working_directory_match = (
        before_snapshot[
            'working_directory'] ==
        after_snapshot[
            'working_directory'])
    model_records_match = (
        before_snapshot[
            'model_records'] ==
        after_snapshot[
            'model_records'])

    print('MODEL_NAMES_UNCHANGED=%s' % yes_no(
        model_names_match))
    print('JOB_NAMES_UNCHANGED=%s' % yes_no(
        job_names_match))
    print('MDB_PATH_NAME_UNCHANGED=%s' % yes_no(
        mdb_path_match))
    print('WORKING_DIRECTORY_UNCHANGED=%s' % yes_no(
        working_directory_match))
    print('AUDITED_MODEL_AND_STATE_'
          'REPOSITORIES_UNCHANGED=%s' % yes_no(
              model_records_match))

    read_only_pass = (
        model_names_match and
        job_names_match and
        mdb_path_match and
        working_directory_match and
        model_records_match)

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if read_only_pass else
        'FAIL'))

    return read_only_pass


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            str(value)))


def validate_exact_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'NONE',
        'Mdb',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('EXACT_TARGET_VALIDATION_BEGIN')

    expected_path = normalize_path(
        EXPECTED_CAE_PATH)
    actual_path = normalize_path(
        mdb.pathName)
    path_match = (
        expected_path ==
        actual_path)

    print('EXPECTED_CAE_PATH=%s' % (
        EXPECTED_CAE_PATH))
    print('ACTUAL_CAE_PATH=%s' % (
        str(mdb.pathName)))
    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))

    if not path_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    model_names = set(
        mdb.models.keys())
    index = 0

    while index < len(MODEL_TARGETS):
        model_label = (
            MODEL_TARGETS[index][0])
        model_name = (
            MODEL_TARGETS[index][1])
        present = (
            model_name in model_names)

        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(present),
        ))

        if not present:
            raise AuditContractError(
                'REQUIRED_MODEL_MISSING')

        index += 1

    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')


def validate_inventory_lock():
    set_context(
        'VALIDATE_INVENTORY_LOCK',
        'NONE',
        'Repository',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('INVENTORY_LOCK_VALIDATION_BEGIN')

    model_counts_match = True
    step_types_match = True
    state_counts_match = True
    state_types_match = True
    state_keys_close = True
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        model = mdb.models[
            model_name]

        print('MODEL_INVENTORY_LOCK_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        expected_model_counts = (
            EXPECTED_MODEL_COUNTS[
                model_label])
        repository_names = list(
            expected_model_counts.keys())
        repository_names.sort()
        repository_index = 0

        while repository_index < len(
                repository_names):

            repository_name = (
                repository_names[
                    repository_index])
            repository = model_repository(
                model,
                repository_name)
            expected_count = (
                expected_model_counts[
                    repository_name])
            actual_count = len(
                repository)
            match = (
                expected_count ==
                actual_count)

            print('MODEL_REPOSITORY_COUNT=%s|'
                  'EXPECTED=%d|ACTUAL=%d|MATCH=%s' % (
                      repository_name,
                      expected_count,
                      actual_count,
                      yes_no(match),
                  ))

            if not match:
                model_counts_match = False

            repository_index += 1

        expected_step_types = (
            EXPECTED_STEP_RUNTIME_TYPES[
                model_label])
        step_names = list(
            expected_step_types.keys())
        step_names.sort()
        step_index = 0

        while step_index < len(step_names):
            step_name = step_names[
                step_index]
            step_object = model.steps[
                step_name]
            actual_step_type = type_name(
                step_object)
            expected_step_type = (
                expected_step_types[
                    step_name])
            step_match = (
                actual_step_type ==
                expected_step_type)

            print('STEP_TYPE_LOCK=%s|'
                  'EXPECTED=%s|ACTUAL=%s|MATCH=%s' % (
                      step_name,
                      expected_step_type,
                      actual_step_type,
                      yes_no(step_match),
                  ))

            if not step_match:
                step_types_match = False

            repository_index = 0

            while repository_index < len(
                    STATE_REPOSITORY_NAMES):

                repository_name = (
                    STATE_REPOSITORY_NAMES[
                        repository_index])
                repository = state_repository(
                    step_object,
                    repository_name)
                expected_count = (
                    EXPECTED_STATE_COUNTS[
                        model_label][
                            step_name][
                                repository_name])
                actual_count = len(
                    repository)
                count_match = (
                    expected_count ==
                    actual_count)
                expected_types = (
                    EXPECTED_STATE_TYPE_COUNTS[
                        model_label][
                            step_name][
                                repository_name])
                actual_types = type_count_map(
                    repository)
                type_match = (
                    expected_types ==
                    actual_types)

                print('STATE_REPOSITORY_LOCK=%s|%s|'
                      'EXPECTED_COUNT=%d|ACTUAL_COUNT=%d|'
                      'COUNT_MATCH=%s|EXPECTED_TYPES=%s|'
                      'ACTUAL_TYPES=%s|TYPE_MATCH=%s' % (
                          step_name,
                          repository_name,
                          expected_count,
                          actual_count,
                          yes_no(count_match),
                          count_text(
                              expected_types),
                          count_text(
                              actual_types),
                          yes_no(type_match),
                      ))

                if not count_match:
                    state_counts_match = False

                if not type_match:
                    state_types_match = False

                if repository_name == (
                        'boundaryConditionStates'):

                    object_repository = (
                        model.boundaryConditions)
                else:
                    object_repository = (
                        model.loads)

                state_keys = tuple(
                    key_text(value)
                    for value in
                    sorted_repository_keys(
                        repository))
                object_keys = tuple(
                    key_text(value)
                    for value in
                    sorted_repository_keys(
                        object_repository))
                keys_match = (
                    state_keys ==
                    object_keys)

                print('STATE_REPOSITORY_KEY_CLOSURE=%s|%s|'
                      'MATCH=%s' % (
                          step_name,
                          repository_name,
                          yes_no(keys_match),
                      ))

                if not keys_match:
                    state_keys_close = False

                repository_index += 1

            step_index += 1

        print('MODEL_INVENTORY_LOCK_END')
        target_index += 1

    required_contract = (
        model_counts_match and
        step_types_match and
        state_counts_match and
        state_types_match and
        state_keys_close)

    print('ALL_MODEL_REPOSITORY_COUNTS_MATCH=%s' % yes_no(
        model_counts_match))
    print('ALL_STEP_RUNTIME_TYPES_MATCH=%s' % yes_no(
        step_types_match))
    print('ALL_STATE_REPOSITORY_COUNTS_MATCH=%s' % yes_no(
        state_counts_match))
    print('ALL_STATE_RUNTIME_TYPE_COUNTS_MATCH=%s' % yes_no(
        state_types_match))
    print('ALL_STATE_REPOSITORY_KEYS_CLOSE_TO_'
          'MODEL_OBJECT_REPOSITORIES=%s' % yes_no(
              state_keys_close))
    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        required_contract))
    print('INVENTORY_LOCK_VALIDATION_END')

    return {
        'required_contract':
            required_contract,
    }


def allowed_status_values(
        repository_name):

    if repository_name == (
            'boundaryConditionStates'):
        return (
            BOUNDARY_CONDITION_STATUS_VALUES)

    if repository_name == 'loadStates':
        return LOAD_STATUS_VALUES

    raise AuditContractError(
        'UNSUPPORTED_STATUS_REPOSITORY')


def audit_state_status_members():
    set_context(
        'AUDIT_STATE_STATUS_MEMBERS',
        'status',
        'StateObject',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('STATE_STATUS_MEMBER_AUDIT_BEGIN')

    boundary_condition_status_reads_complete = True
    analysis_step_load_status_reads_complete = True
    all_status_values_documented = True
    initial_step_load_status_skipped = True
    records = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        model = mdb.models[
            model_name]
        step_keys = sorted_repository_keys(
            model.steps)
        model_records = []
        step_index = 0

        print('MODEL_STATE_STATUS_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while step_index < len(step_keys):
            step_key = step_keys[
                step_index]
            step_object = model.steps[
                step_key]
            step_runtime_type = type_name(
                step_object)
            repository_index = 0

            while repository_index < len(
                    STATE_REPOSITORY_NAMES):

                repository_name = (
                    STATE_REPOSITORY_NAMES[
                        repository_index])
                repository = state_repository(
                    step_object,
                    repository_name)
                state_keys = sorted_repository_keys(
                    repository)
                status_counts = {}
                state_index = 0

                print('STEP_STATE_STATUS_GROUP_BEGIN')
                print('STEP_NAME=%s' % (
                    key_text(step_key)))
                print('STEP_RUNTIME_TYPE=%s' % (
                    type_qualified_name(
                        step_object)))
                print('STATE_REPOSITORY_NAME=%s' % (
                    repository_name))
                print('STATE_OBJECT_COUNT=%d' % (
                    len(state_keys)))

                status_access_applicable = (
                    repository_name !=
                    'loadStates' or
                    step_runtime_type !=
                    'InitialStep')

                if not status_access_applicable:
                    print('LOAD_STATE_STATUS_MEMBER_'
                          'ACCESS_ATTEMPTED=NO')
                    print('LOAD_STATE_STATUS_MEMBER_'
                          'APPLICABILITY='
                          'DEFERRED_FOR_INITIALSTEP')
                    print('DEFERRED_RUNTIME_EVIDENCE='
                          'REVISION_1_GRAVITYSTATE_STATUS_'
                          'KEYERROR_INITIAL')
                    print('STATE_STATUS_COUNTS=DEFERRED')
                    print('STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
                    print('STEP_STATE_STATUS_GROUP_END')

                    model_records.append(
                        (
                            key_text(step_key),
                            repository_name,
                            'STATUS_DEFERRED_INITIALSTEP',
                            step_runtime_type,
                        ))

                    repository_index += 1
                    continue

                while state_index < len(
                        state_keys):

                    state_key = state_keys[
                        state_index]
                    state_object = repository[
                        state_key]
                    runtime_type = type_name(
                        state_object)

                    set_context(
                        'READ_STATE_STATUS_MEMBER',
                        'status',
                        runtime_type,
                        model_name,
                        key_text(step_key),
                        repository_name,
                        key_text(state_key))

                    status_value = (
                        state_object.status)
                    status_runtime_type = (
                        type_qualified_name(
                            status_value))
                    status_text = str(
                        status_value)
                    documented = (
                        status_text in
                        allowed_status_values(
                            repository_name))

                    status_counts[
                        status_text] = (
                            status_counts.get(
                                status_text, 0) + 1)

                    print('STATE_STATUS_RECORD='
                          '%s|%s|%s|%s|%s|'
                          'STATUS_TYPE=%s|STATUS=%s|'
                          'DOCUMENTED=%s' % (
                              model_label,
                              key_text(step_key),
                              repository_name,
                              key_text(state_key),
                              type_qualified_name(
                                  state_object),
                              status_runtime_type,
                              status_text,
                              yes_no(documented),
                          ))

                    if not documented:
                        all_status_values_documented = False

                    model_records.append(
                        (
                            key_text(step_key),
                            repository_name,
                            key_text(state_key),
                            runtime_type,
                            status_runtime_type,
                            status_text,
                        ))

                    state_index += 1

                print('STATE_STATUS_COUNTS=%s' % (
                    count_text(
                        status_counts)))
                print('STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
                print('STEP_STATE_STATUS_GROUP_END')

                repository_index += 1

            step_index += 1

        records[model_label] = tuple(
            model_records)
        print('MODEL_STATE_STATUS_GROUP_END')
        target_index += 1

    required_contract = (
        boundary_condition_status_reads_complete and
        analysis_step_load_status_reads_complete and
        all_status_values_documented and
        initial_step_load_status_skipped)

    print('BOUNDARY_CONDITION_STATE_STATUS_READS_COMPLETE=%s' % yes_no(
        boundary_condition_status_reads_complete))
    print('ANALYSIS_STEP_LOAD_STATE_STATUS_READS_COMPLETE=%s' % yes_no(
        analysis_step_load_status_reads_complete))
    print('INITIAL_STEP_LOAD_STATE_STATUS_ACCESS_ATTEMPTED=NO')
    print('INITIAL_STEP_LOAD_STATE_STATUS_CONTRACT='
          'DEFERRED_AFTER_RUNTIME_KEYERROR_INITIAL')
    print('ALL_READ_STATUS_VALUES_DOCUMENTED=%s' % yes_no(
        all_status_values_documented))
    print('STATE_STATUS_APPLICABILITY_RUNTIME_CONTRACT=%s' % yes_no(
        required_contract))
    print('STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('STATE_STATUS_MEMBER_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            required_contract,
    }


def audit_cross_model_status_comparisons(
        status_result):

    set_context(
        'AUDIT_CROSS_MODEL_STATUS_COMPARISONS',
        'NONE',
        'Comparison',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('CROSS_MODEL_STATE_STATUS_COMPARISON_BEGIN')

    records = status_result[
        'records']
    native_match = (
        records['T120_NATIVE'] ==
        records['T360_NATIVE'])
    analysis_match = (
        records['T120_ANALYSIS'] ==
        records['T360_ANALYSIS'])

    print('T120_T360_NATIVE_STATE_STATUS_'
          'EXACT_MATCH=%s' % yes_no(
              native_match))
    print('T120_T360_ANALYSIS_STATE_STATUS_'
          'EXACT_MATCH=%s' % yes_no(
              analysis_match))
    print('STATUS_DIFFERENCES_ARE_FINDINGS_'
          'NOT_AUTOMATIC_FAILURE=YES')
    print('CROSS_MODEL_STATE_STATUS_COMPARISON_END')

    return {
        'comparison_completed': True,
        'native_match':
            native_match,
        'analysis_match':
            analysis_match,
    }


def evaluate_contracts(
        inventory_result,
        status_result,
        comparison_result):

    required_contracts_pass = (
        inventory_result[
            'required_contract'] and
        status_result[
            'required_contract'] and
        comparison_result[
            'comparison_completed'])

    print('MODULE_6_STATE_STATUS_APPLICABILITY_'
          'CONTRACT_SUMMARY_BEGIN')
    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        inventory_result[
            'required_contract']))
    print('STATE_STATUS_APPLICABILITY_RUNTIME_'
          'CONTRACT=%s' % yes_no(
              status_result[
                  'required_contract']))
    print('CROSS_MODEL_COMPARISON_COMPLETED=%s' % yes_no(
        comparison_result[
            'comparison_completed']))
    print('STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('AMPLITUDE_STATE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('AMPLITUDE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('MODULE_6_STATE_STATUS_APPLICABILITY_'
          'REQUIRED_CONTRACTS_PASS=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_REV2_'
          'GENERATION_AUTHORIZED=NO')
    print('STATUS_ALONE_IS_VALUE_APPLICABILITY_GATE=NO')
    print('MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('NEXT_STEP='
          'GENERATE_STATE_SOURCE_EVIDENCE_PREFLIGHT_'
          'NOT_STATUS_GATED_VALUE_MEMBER_PROBE')
    print('MODULE_6_STATE_STATUS_APPLICABILITY_'
          'CONTRACT_SUMMARY_END')

    return required_contracts_pass


def print_header():
    print('MODULE_6_STATE_STATUS_APPLICABILITY_'
          'PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
          'LOAD_OUTPUT_CONTRACT')
    print('PREFLIGHT_PART='
          'PART_A_STATE_STATUS_APPLICABILITY')
    print('PREVIOUS_RUNTIME_STATE='
          'STATE_STATUS_APPLICABILITY_REV1_'
          'FAILED_SAFE_AT_INITIAL_GRAVITY_STATUS')
    print('REVISION_2_CORRECTION='
          'BOUNDARY_CONDITION_STATUS_ALL_STEPS_'
          'LOAD_STATUS_NONINITIAL_STEPS_ONLY')
    print('PROBE_SCOPE='
          'BOUNDARY_CONDITION_STATE_STATUS_ALL_STEPS_'
          'AND_LOAD_STATE_STATUS_NONINITIAL_STEPS_ONLY')
    print('STATUS_MEMBER_SOURCE='
          'DOCUMENTED_COMMON_STATE_MEMBER')
    print('INITIAL_STEP_LOAD_STATE_STATUS_'
          'ACCESS_ATTEMPTED=NO')
    print('INITIAL_STEP_LOAD_STATE_STATUS_'
          'DEFERRED_RUNTIME_EVIDENCE='
          'REVISION_1_KEYERROR_INITIAL')
    print('BOUNDARY_CONDITION_STATE_VALUE_'
          'MEMBER_ACCESS_ATTEMPTED=NO')
    print('LOAD_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('AMPLITUDE_STATE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('AMPLITUDE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INTERACTION_STATE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('OUTPUT_REQUEST_STATE_REPOSITORY_'
          'ACCESS_ATTEMPTED=NO')
    print('READ_ONLY_AUDIT=YES')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('STEP_MODIFICATION_ATTEMPTED=NO')
    print('BOUNDARY_CONDITION_MODIFICATION_ATTEMPTED=NO')
    print('LOAD_MODIFICATION_ATTEMPTED=NO')
    print('INTERACTION_MODIFICATION_ATTEMPTED=NO')
    print('OUTPUT_REQUEST_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_success_footer(
        required_contracts_pass,
        read_only_pass):

    print('MODULE_6_STATE_STATUS_APPLICABILITY_'
          'PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('MODULE_6_STATE_STATUS_APPLICABILITY_'
          'REQUIRED_CONTRACTS_PASS=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_REV2_'
          'GENERATION_AUTHORIZED=NO')
    print('STATUS_ALONE_IS_VALUE_APPLICABILITY_GATE=NO')
    print('MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contracts_pass))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else
        'FAIL'))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_6_STATE_STATUS_APPLICABILITY_'
          'PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_6_STATE_STATUS_APPLICABILITY_'
          'PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MEMBER_NAME=%s' % (
        CURRENT_MEMBER_NAME))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
    print('FAILED_STEP_NAME=%s' % (
        CURRENT_STEP_NAME))
    print('FAILED_REPOSITORY_NAME=%s' % (
        CURRENT_REPOSITORY_NAME))
    print('FAILED_OBJECT_KEY=%s' % (
        CURRENT_OBJECT_KEY))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = capture_snapshot()

    try:
        validate_exact_targets()

        inventory_result = (
            validate_inventory_lock())
        status_result = (
            audit_state_status_members())
        comparison_result = (
            audit_cross_model_status_comparisons(
                status_result))
        required_contracts_pass = (
            evaluate_contracts(
                inventory_result,
                status_result,
                comparison_result))

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_6_STATE_STATUS_APPLICABILITY_'
                  'FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not required_contracts_pass:
            raise AuditContractError(
                'MODULE_6_STATE_STATUS_APPLICABILITY_'
                'REQUIRED_RUNTIME_CONTRACT_FAILED')

        print_success_footer(
            required_contracts_pass,
            read_only_pass)

    except Exception:
        print_failure_context()

        after_failure_snapshot = (
            capture_snapshot())
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_failure_snapshot)

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS' if read_only_pass else
            'FAIL'))
        print('MODULE_6_STATE_STATUS_APPLICABILITY_'
              'FINAL_STATUS=FAILED')
        print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_REV2_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_STATE_SOURCE_EVIDENCE_PREFLIGHT_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print('SCRIPT_END='
                  'NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')


main()

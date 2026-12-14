# -*- coding: ascii -*-

from abaqus import *
from abaqusConstants import *
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_COMMON_STATE_TYPE_SPECIFIC_MEMBER_'
    'PREFLIGHT_PROBE.py')
SCRIPT_REVISION = 1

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
            'interactionStates': 20,
        },
        'Step-1': {
            'boundaryConditionStates': 6,
            'loadStates': 3,
            'interactionStates': 20,
        },
    },
    'T360_NATIVE': {
        'Initial': {
            'boundaryConditionStates': 6,
            'loadStates': 3,
            'interactionStates': 16,
        },
        'Step-1': {
            'boundaryConditionStates': 6,
            'loadStates': 3,
            'interactionStates': 16,
        },
    },
    'T120_ANALYSIS': {
        'Initial': {
            'boundaryConditionStates': 10,
            'loadStates': 0,
            'interactionStates': 16,
        },
        'Step-1': {
            'boundaryConditionStates': 10,
            'loadStates': 0,
            'interactionStates': 16,
        },
    },
    'T360_ANALYSIS': {
        'Initial': {
            'boundaryConditionStates': 84,
            'loadStates': 0,
            'interactionStates': 16,
        },
        'Step-1': {
            'boundaryConditionStates': 84,
            'loadStates': 0,
            'interactionStates': 16,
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
            'interactionStates': {
                'SurfaceToSurfaceStdState': 20,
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
            'interactionStates': {
                'SurfaceToSurfaceStdState': 20,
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
            'interactionStates': {
                'SurfaceToSurfaceStdState': 16,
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
            'interactionStates': {
                'SurfaceToSurfaceStdState': 16,
            },
        },
    },
    'T120_ANALYSIS': {
        'Initial': {
            'boundaryConditionStates': {
                'DisplacementBCState': 10,
            },
            'loadStates': {},
            'interactionStates': {
                'SurfaceToSurfaceExpState': 16,
            },
        },
        'Step-1': {
            'boundaryConditionStates': {
                'DisplacementBCState': 10,
            },
            'loadStates': {},
            'interactionStates': {
                'SurfaceToSurfaceExpState': 16,
            },
        },
    },
    'T360_ANALYSIS': {
        'Initial': {
            'boundaryConditionStates': {
                'DisplacementBCState': 84,
            },
            'loadStates': {},
            'interactionStates': {
                'SurfaceToSurfaceExpState': 16,
            },
        },
        'Step-1': {
            'boundaryConditionStates': {
                'DisplacementBCState': 84,
            },
            'loadStates': {},
            'interactionStates': {
                'SurfaceToSurfaceExpState': 16,
            },
        },
    },
}

STATE_REPOSITORY_NAMES = (
    'boundaryConditionStates',
    'loadStates',
    'interactionStates',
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
    return 'YES' if value else 'NO'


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


def type_count_text(type_counts):
    if not type_counts:
        return 'NONE'

    names = list(type_counts.keys())
    names.sort()
    result = []
    index = 0

    while index < len(names):
        name = names[index]
        result.append(
            '%s=%d' % (
                name,
                type_counts[name],
            ))
        index += 1

    return ';'.join(result)


def value_signature(value):
    return (
        type_qualified_name(value),
        str(value),
    )


def signature_text(signature):
    return '%s|%s' % (
        signature[0],
        signature[1],
    )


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

    if repository_name == (
            'interactionStates'):
        return step_object.interactionStates

    raise AuditContractError(
        'UNSUPPORTED_STATE_REPOSITORY')


def capture_model_repository_snapshot(
        model):

    result = []
    names = (
        'boundaryConditions',
        'loads',
        'steps',
        'fieldOutputRequests',
        'historyOutputRequests',
    )
    index = 0

    while index < len(names):
        repository_name = names[index]
        repository = model_repository(
            model,
            repository_name)
        result.append(
            (
                repository_name,
                repository_key_type_signature(
                    repository),
            ))
        index += 1

    return tuple(result)


def capture_step_state_snapshot(
        model):

    result = []
    step_keys = sorted_repository_keys(
        model.steps)
    step_index = 0

    while step_index < len(step_keys):
        step_key = step_keys[step_index]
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

            result.append(
                (
                    key_text(step_key),
                    repository_name,
                    repository_key_type_signature(
                        repository),
                ))

            repository_index += 1

        step_index += 1

    return tuple(result)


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
        model = mdb.models[model_name]

        model_records.append(
            (
                model_label,
                model_name,
                capture_model_repository_snapshot(
                    model),
                capture_step_state_snapshot(
                    model),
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
    print('AUDITED_MODEL_AND_STEP_STATE_'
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

    repository_counts_match = True
    step_types_match = True
    state_counts_match = True
    state_type_counts_match = True
    repository_key_closure = True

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
                repository_counts_match = False

            repository_index += 1

        expected_step_types = (
            EXPECTED_STEP_RUNTIME_TYPES[
                model_label])
        step_names = list(
            expected_step_types.keys())
        step_names.sort()
        step_index = 0

        while step_index < len(
                step_names):

            step_name = step_names[
                step_index]
            step_present = (
                step_name in
                model.steps.keys())

            if not step_present:
                step_types_match = False
                print('STEP_TYPE_LOCK=%s|'
                      'PRESENT=NO|MATCH=NO' % (
                          step_name))
                step_index += 1
                continue

            actual_type = type_name(
                model.steps[step_name])
            expected_type = (
                expected_step_types[
                    step_name])
            match = (
                actual_type ==
                expected_type)

            print('STEP_TYPE_LOCK=%s|'
                  'EXPECTED=%s|ACTUAL=%s|MATCH=%s' % (
                      step_name,
                      expected_type,
                      actual_type,
                      yes_no(match),
                  ))

            if not match:
                step_types_match = False

            expected_state_counts = (
                EXPECTED_STATE_COUNTS[
                    model_label][
                        step_name])
            expected_type_counts = (
                EXPECTED_STATE_TYPE_COUNTS[
                    model_label][
                        step_name])
            state_repository_index = 0

            while state_repository_index < len(
                    STATE_REPOSITORY_NAMES):

                repository_name = (
                    STATE_REPOSITORY_NAMES[
                        state_repository_index])
                repository = state_repository(
                    model.steps[step_name],
                    repository_name)
                expected_count = (
                    expected_state_counts[
                        repository_name])
                actual_count = len(
                    repository)
                count_match = (
                    expected_count ==
                    actual_count)
                actual_type_counts = (
                    type_count_map(
                        repository))
                expected_repository_types = (
                    expected_type_counts[
                        repository_name])
                type_match = (
                    actual_type_counts ==
                    expected_repository_types)

                print('STATE_REPOSITORY_LOCK=%s|%s|'
                      'EXPECTED_COUNT=%d|ACTUAL_COUNT=%d|'
                      'COUNT_MATCH=%s|EXPECTED_TYPES=%s|'
                      'ACTUAL_TYPES=%s|TYPE_MATCH=%s' % (
                          step_name,
                          repository_name,
                          expected_count,
                          actual_count,
                          yes_no(count_match),
                          type_count_text(
                              expected_repository_types),
                          type_count_text(
                              actual_type_counts),
                          yes_no(type_match),
                      ))

                if not count_match:
                    state_counts_match = False

                if not type_match:
                    state_type_counts_match = False

                if repository_name == (
                        'boundaryConditionStates'):

                    expected_keys = tuple(
                        key_text(value)
                        for value in
                        sorted_repository_keys(
                            model.boundaryConditions))
                elif repository_name == (
                        'loadStates'):

                    expected_keys = tuple(
                        key_text(value)
                        for value in
                        sorted_repository_keys(
                            model.loads))
                else:
                    expected_keys = tuple(
                        key_text(value)
                        for value in
                        sorted_repository_keys(
                            model.interactions))

                actual_keys = tuple(
                    key_text(value)
                    for value in
                    sorted_repository_keys(
                        repository))
                keys_match = (
                    expected_keys ==
                    actual_keys)

                print('STATE_REPOSITORY_KEY_CLOSURE=%s|%s|'
                      'MATCH=%s' % (
                          step_name,
                          repository_name,
                          yes_no(keys_match),
                      ))

                if not keys_match:
                    repository_key_closure = False

                state_repository_index += 1

            step_index += 1

        print('MODEL_INVENTORY_LOCK_END')
        target_index += 1

    required_contract = (
        repository_counts_match and
        step_types_match and
        state_counts_match and
        state_type_counts_match and
        repository_key_closure)

    print('ALL_MODEL_REPOSITORY_COUNTS_MATCH=%s' % yes_no(
        repository_counts_match))
    print('ALL_STEP_RUNTIME_TYPES_MATCH=%s' % yes_no(
        step_types_match))
    print('ALL_STATE_REPOSITORY_COUNTS_MATCH=%s' % yes_no(
        state_counts_match))
    print('ALL_STATE_RUNTIME_TYPE_COUNTS_MATCH=%s' % yes_no(
        state_type_counts_match))
    print('ALL_STATE_REPOSITORY_KEYS_CLOSE_TO_'
          'MODEL_OBJECT_REPOSITORIES=%s' % yes_no(
              repository_key_closure))
    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        required_contract))
    print('INVENTORY_LOCK_VALIDATION_END')

    return {
        'required_contract':
            required_contract,
    }


def read_displacement_bc_state_signature(
        state_object,
        model_name,
        step_name,
        object_key):

    runtime_type = type_name(
        state_object)

    if runtime_type != (
            'DisplacementBCState'):
        raise AuditContractError(
            'UNEXPECTED_BOUNDARY_CONDITION_'
            'STATE_RUNTIME_TYPE')

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'u1',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    u1 = state_object.u1

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'u2',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    u2 = state_object.u2

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'u3',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    u3 = state_object.u3

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'ur1',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    ur1 = state_object.ur1

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'ur2',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    ur2 = state_object.ur2

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'ur3',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    ur3 = state_object.ur3

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'u1State',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    u1_state = state_object.u1State

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'u2State',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    u2_state = state_object.u2State

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'u3State',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    u3_state = state_object.u3State

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'ur1State',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    ur1_state = state_object.ur1State

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'ur2State',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    ur2_state = state_object.ur2State

    set_context(
        'READ_DISPLACEMENT_BC_STATE_MEMBER',
        'ur3State',
        runtime_type,
        model_name,
        step_name,
        'boundaryConditionStates',
        object_key)
    ur3_state = state_object.ur3State

    return (
        value_signature(u1),
        value_signature(u2),
        value_signature(u3),
        value_signature(ur1),
        value_signature(ur2),
        value_signature(ur3),
        value_signature(u1_state),
        value_signature(u2_state),
        value_signature(u3_state),
        value_signature(ur1_state),
        value_signature(ur2_state),
        value_signature(ur3_state),
    )


def print_displacement_bc_state_signature(
        signature):

    names = (
        'U1',
        'U2',
        'U3',
        'UR1',
        'UR2',
        'UR3',
        'U1_STATE',
        'U2_STATE',
        'U3_STATE',
        'UR1_STATE',
        'UR2_STATE',
        'UR3_STATE',
    )
    index = 0

    while index < len(names):
        print('%s=%s' % (
            names[index],
            signature_text(
                signature[index]),
        ))
        index += 1


def read_gravity_state_signature(
        state_object,
        model_name,
        step_name,
        object_key):

    runtime_type = type_name(
        state_object)

    if runtime_type != 'GravityState':
        raise AuditContractError(
            'UNEXPECTED_GRAVITY_STATE_'
            'RUNTIME_TYPE')

    set_context(
        'READ_GRAVITY_STATE_MEMBER',
        'comp1',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    comp1 = state_object.comp1

    set_context(
        'READ_GRAVITY_STATE_MEMBER',
        'comp2',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    comp2 = state_object.comp2

    set_context(
        'READ_GRAVITY_STATE_MEMBER',
        'comp3',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    comp3 = state_object.comp3

    set_context(
        'READ_GRAVITY_STATE_MEMBER',
        'comp1State',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    comp1_state = state_object.comp1State

    set_context(
        'READ_GRAVITY_STATE_MEMBER',
        'comp2State',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    comp2_state = state_object.comp2State

    set_context(
        'READ_GRAVITY_STATE_MEMBER',
        'comp3State',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    comp3_state = state_object.comp3State

    return (
        value_signature(comp1),
        value_signature(comp2),
        value_signature(comp3),
        value_signature(comp1_state),
        value_signature(comp2_state),
        value_signature(comp3_state),
    )


def read_concentrated_force_state_signature(
        state_object,
        model_name,
        step_name,
        object_key):

    runtime_type = type_name(
        state_object)

    if runtime_type != (
            'ConcentratedForceState'):
        raise AuditContractError(
            'UNEXPECTED_CONCENTRATED_FORCE_'
            'STATE_RUNTIME_TYPE')

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBER',
        'cf1',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    cf1 = state_object.cf1

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBER',
        'cf2',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    cf2 = state_object.cf2

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBER',
        'cf3',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    cf3 = state_object.cf3

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBER',
        'cf1State',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    cf1_state = state_object.cf1State

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBER',
        'cf2State',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    cf2_state = state_object.cf2State

    set_context(
        'READ_CONCENTRATED_FORCE_STATE_MEMBER',
        'cf3State',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    cf3_state = state_object.cf3State

    return (
        value_signature(cf1),
        value_signature(cf2),
        value_signature(cf3),
        value_signature(cf1_state),
        value_signature(cf2_state),
        value_signature(cf3_state),
    )


def read_pressure_state_signature(
        state_object,
        model_name,
        step_name,
        object_key):

    runtime_type = type_name(
        state_object)

    if runtime_type != 'PressureState':
        raise AuditContractError(
            'UNEXPECTED_PRESSURE_STATE_'
            'RUNTIME_TYPE')

    set_context(
        'READ_PRESSURE_STATE_MEMBER',
        'magnitude',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    magnitude = state_object.magnitude

    set_context(
        'READ_PRESSURE_STATE_MEMBER',
        'magnitudeState',
        runtime_type,
        model_name,
        step_name,
        'loadStates',
        object_key)
    magnitude_state = (
        state_object.magnitudeState)

    return (
        value_signature(magnitude),
        value_signature(
            magnitude_state),
    )


def print_load_state_signature(
        runtime_type,
        signature):

    if runtime_type == 'GravityState':
        names = (
            'COMP1',
            'COMP2',
            'COMP3',
            'COMP1_STATE',
            'COMP2_STATE',
            'COMP3_STATE',
        )
    elif runtime_type == (
            'ConcentratedForceState'):
        names = (
            'CF1',
            'CF2',
            'CF3',
            'CF1_STATE',
            'CF2_STATE',
            'CF3_STATE',
        )
    elif runtime_type == 'PressureState':
        names = (
            'MAGNITUDE',
            'MAGNITUDE_STATE',
        )
    else:
        raise AuditContractError(
            'UNSUPPORTED_LOAD_STATE_'
            'SIGNATURE_PRINT_TYPE')

    index = 0

    while index < len(names):
        print('%s=%s' % (
            names[index],
            signature_text(
                signature[index]),
        ))
        index += 1


def audit_displacement_bc_state_members():
    set_context(
        'AUDIT_DISPLACEMENT_BC_STATE_MEMBERS',
        'NONE',
        'DisplacementBCState',
        'NONE',
        'NONE',
        'boundaryConditionStates',
        'NONE')

    print('DISPLACEMENT_BC_STATE_MEMBER_AUDIT_BEGIN')

    records = {}
    member_access_complete = True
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

        print('MODEL_DISPLACEMENT_BC_STATE_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while step_index < len(
                step_keys):

            step_key = step_keys[
                step_index]
            repository = (
                model.steps[
                    step_key].
                boundaryConditionStates)
            state_keys = sorted_repository_keys(
                repository)
            state_index = 0

            print('STEP_DISPLACEMENT_BC_STATE_GROUP_BEGIN')
            print('STEP_NAME=%s' % (
                key_text(step_key)))
            print('STATE_COUNT=%d' % (
                len(state_keys)))

            while state_index < len(
                    state_keys):

                state_key = state_keys[
                    state_index]
                state_object = repository[
                    state_key]
                signature = (
                    read_displacement_bc_state_signature(
                        state_object,
                        model_name,
                        key_text(step_key),
                        key_text(state_key)))

                print('DISPLACEMENT_BC_STATE_RECORD_BEGIN')
                print('MODEL_LABEL=%s' % (
                    model_label))
                print('MODEL_NAME=%s' % (
                    model_name))
                print('STEP_NAME=%s' % (
                    key_text(step_key)))
                print('STATE_KEY=%s' % (
                    key_text(state_key)))
                print('STATE_RUNTIME_TYPE=%s' % (
                    type_qualified_name(
                        state_object)))
                print_displacement_bc_state_signature(
                    signature)
                print('COMMON_AMPLITUDE_AND_STATUS_'
                      'MEMBER_ACCESS_ATTEMPTED=NO')
                print('DISPLACEMENT_BC_STATE_RECORD_END')

                model_records.append(
                    (
                        key_text(step_key),
                        key_text(state_key),
                        type_name(
                            state_object),
                        signature,
                    ))

                state_index += 1

            print('STEP_DISPLACEMENT_BC_STATE_GROUP_END')
            step_index += 1

        records[model_label] = tuple(
            model_records)

        print('MODEL_DISPLACEMENT_BC_STATE_GROUP_END')
        target_index += 1

    print('DISPLACEMENT_BC_STATE_MEMBER_ACCESS_COMPLETE=%s' % yes_no(
        member_access_complete))
    print('DISPLACEMENT_BC_STATE_MEMBER_CONTRACT=%s' % yes_no(
        member_access_complete))
    print('DISPLACEMENT_BC_STATE_MEMBER_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            member_access_complete,
    }


def audit_load_state_members():
    set_context(
        'AUDIT_LOAD_STATE_MEMBERS',
        'NONE',
        'LoadState',
        'NONE',
        'NONE',
        'loadStates',
        'NONE')

    print('LOAD_STATE_MEMBER_AUDIT_BEGIN')

    records = {}
    member_access_complete = True
    supported_runtime_types = True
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

        print('MODEL_LOAD_STATE_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while step_index < len(
                step_keys):

            step_key = step_keys[
                step_index]
            repository = (
                model.steps[
                    step_key].
                loadStates)
            state_keys = sorted_repository_keys(
                repository)
            state_index = 0

            print('STEP_LOAD_STATE_GROUP_BEGIN')
            print('STEP_NAME=%s' % (
                key_text(step_key)))
            print('STATE_COUNT=%d' % (
                len(state_keys)))

            while state_index < len(
                    state_keys):

                state_key = state_keys[
                    state_index]
                state_object = repository[
                    state_key]
                runtime_type = type_name(
                    state_object)

                if runtime_type == (
                        'GravityState'):

                    signature = (
                        read_gravity_state_signature(
                            state_object,
                            model_name,
                            key_text(step_key),
                            key_text(state_key)))
                elif runtime_type == (
                        'ConcentratedForceState'):

                    signature = (
                        read_concentrated_force_state_signature(
                            state_object,
                            model_name,
                            key_text(step_key),
                            key_text(state_key)))
                elif runtime_type == (
                        'PressureState'):

                    signature = (
                        read_pressure_state_signature(
                            state_object,
                            model_name,
                            key_text(step_key),
                            key_text(state_key)))
                else:
                    supported_runtime_types = False
                    raise AuditContractError(
                        'UNSUPPORTED_LOAD_STATE_'
                        'RUNTIME_TYPE')

                print('LOAD_STATE_RECORD_BEGIN')
                print('MODEL_LABEL=%s' % (
                    model_label))
                print('MODEL_NAME=%s' % (
                    model_name))
                print('STEP_NAME=%s' % (
                    key_text(step_key)))
                print('STATE_KEY=%s' % (
                    key_text(state_key)))
                print('STATE_RUNTIME_TYPE=%s' % (
                    type_qualified_name(
                        state_object)))
                print_load_state_signature(
                    runtime_type,
                    signature)
                print('COMMON_AMPLITUDE_AND_STATUS_'
                      'MEMBER_ACCESS_ATTEMPTED=NO')
                print('LOAD_STATE_RECORD_END')

                model_records.append(
                    (
                        key_text(step_key),
                        key_text(state_key),
                        runtime_type,
                        signature,
                    ))

                state_index += 1

            print('STEP_LOAD_STATE_GROUP_END')
            step_index += 1

        records[model_label] = tuple(
            model_records)

        print('MODEL_LOAD_STATE_GROUP_END')
        target_index += 1

    required_contract = (
        member_access_complete and
        supported_runtime_types)

    print('ALL_LOAD_STATE_RUNTIME_TYPES_SUPPORTED=%s' % yes_no(
        supported_runtime_types))
    print('LOAD_STATE_MEMBER_ACCESS_COMPLETE=%s' % yes_no(
        member_access_complete))
    print('LOAD_STATE_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('PRESSURE_HYDROSTATIC_ONLY_STATE_'
          'MEMBERS_ACCESSED=NO')
    print('LOAD_STATE_MEMBER_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            required_contract,
    }


def audit_interaction_state_type_boundary():
    set_context(
        'AUDIT_INTERACTION_STATE_TYPE_BOUNDARY',
        'NONE',
        'InteractionState',
        'NONE',
        'NONE',
        'interactionStates',
        'NONE')

    print('INTERACTION_STATE_TYPE_BOUNDARY_AUDIT_BEGIN')

    records = {}
    runtime_types_supported = True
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

        while step_index < len(
                step_keys):

            step_key = step_keys[
                step_index]
            repository = (
                model.steps[
                    step_key].
                interactionStates)
            state_keys = sorted_repository_keys(
                repository)
            state_index = 0

            while state_index < len(
                    state_keys):

                state_key = state_keys[
                    state_index]
                state_object = repository[
                    state_key]
                runtime_type = type_name(
                    state_object)
                supported = (
                    runtime_type in (
                        'SurfaceToSurfaceStdState',
                        'SurfaceToSurfaceExpState',
                    ))

                print('INTERACTION_STATE_TYPE_BOUNDARY_RECORD='
                      '%s|%s|%s|%s|SUPPORTED=%s' % (
                          model_label,
                          key_text(step_key),
                          key_text(state_key),
                          type_qualified_name(
                              state_object),
                          yes_no(supported),
                      ))

                if not supported:
                    runtime_types_supported = False

                model_records.append(
                    (
                        key_text(step_key),
                        key_text(state_key),
                        runtime_type,
                    ))

                state_index += 1

            step_index += 1

        records[model_label] = tuple(
            model_records)
        target_index += 1

    print('INTERACTION_STATE_RUNTIME_TYPES_SUPPORTED=%s' % yes_no(
        runtime_types_supported))
    print('INTERACTION_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INTERACTION_STATE_VALUE_MEMBER_CONTRACT='
          'DEFERRED_TO_MODULE_6_PART_B')
    print('INTERACTION_STATE_TYPE_BOUNDARY_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            runtime_types_supported,
    }


def audit_cross_model_comparisons(
        displacement_result,
        load_result,
        interaction_result):

    set_context(
        'AUDIT_CROSS_MODEL_COMPARISONS',
        'NONE',
        'Comparison',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('CROSS_MODEL_STATE_MEMBER_COMPARISON_BEGIN')

    native_displacement_match = (
        displacement_result[
            'records'][
                'T120_NATIVE'] ==
        displacement_result[
            'records'][
                'T360_NATIVE'])
    analysis_displacement_match = (
        displacement_result[
            'records'][
                'T120_ANALYSIS'] ==
        displacement_result[
            'records'][
                'T360_ANALYSIS'])
    native_load_match = (
        load_result[
            'records'][
                'T120_NATIVE'] ==
        load_result[
            'records'][
                'T360_NATIVE'])
    analysis_load_match = (
        load_result[
            'records'][
                'T120_ANALYSIS'] ==
        load_result[
            'records'][
                'T360_ANALYSIS'])
    native_interaction_type_match = (
        interaction_result[
            'records'][
                'T120_NATIVE'] ==
        interaction_result[
            'records'][
                'T360_NATIVE'])
    analysis_interaction_type_match = (
        interaction_result[
            'records'][
                'T120_ANALYSIS'] ==
        interaction_result[
            'records'][
                'T360_ANALYSIS'])

    print('T120_T360_NATIVE_DISPLACEMENT_BC_STATE_'
          'MEMBER_EXACT_MATCH=%s' % yes_no(
              native_displacement_match))
    print('T120_T360_ANALYSIS_DISPLACEMENT_BC_STATE_'
          'MEMBER_EXACT_MATCH=%s' % yes_no(
              analysis_displacement_match))
    print('T120_T360_NATIVE_LOAD_STATE_MEMBER_'
          'EXACT_MATCH=%s' % yes_no(
              native_load_match))
    print('T120_T360_ANALYSIS_LOAD_STATE_MEMBER_'
          'EXACT_MATCH=%s' % yes_no(
              analysis_load_match))
    print('T120_T360_NATIVE_INTERACTION_STATE_TYPE_'
          'EXACT_MATCH=%s' % yes_no(
              native_interaction_type_match))
    print('T120_T360_ANALYSIS_INTERACTION_STATE_TYPE_'
          'EXACT_MATCH=%s' % yes_no(
              analysis_interaction_type_match))
    print('EXPECTED_CROSS_MODEL_DIFFERENCES_ARE_'
          'FINDINGS_NOT_AUTOMATIC_FAILURE=YES')
    print('CROSS_MODEL_STATE_MEMBER_COMPARISON_END')

    return {
        'comparison_completed': True,
        'native_displacement_match':
            native_displacement_match,
        'analysis_displacement_match':
            analysis_displacement_match,
        'native_load_match':
            native_load_match,
        'analysis_load_match':
            analysis_load_match,
        'native_interaction_type_match':
            native_interaction_type_match,
        'analysis_interaction_type_match':
            analysis_interaction_type_match,
    }


def evaluate_contracts(
        inventory_result,
        displacement_result,
        load_result,
        interaction_result,
        comparison_result):

    required_contracts_pass = (
        inventory_result[
            'required_contract'] and
        displacement_result[
            'required_contract'] and
        load_result[
            'required_contract'] and
        interaction_result[
            'required_contract'] and
        comparison_result[
            'comparison_completed'])

    print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_'
          'CONTRACT_SUMMARY_BEGIN')
    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        inventory_result[
            'required_contract']))
    print('DISPLACEMENT_BC_STATE_MEMBER_CONTRACT=%s' % yes_no(
        displacement_result[
            'required_contract']))
    print('LOAD_STATE_MEMBER_CONTRACT=%s' % yes_no(
        load_result[
            'required_contract']))
    print('INTERACTION_STATE_TYPE_BOUNDARY_CONTRACT=%s' % yes_no(
        interaction_result[
            'required_contract']))
    print('CROSS_MODEL_COMPARISON_COMPLETED=%s' % yes_no(
        comparison_result[
            'comparison_completed']))
    print('COMMON_AMPLITUDE_AND_STATUS_MEMBER_'
          'ACCESS_ATTEMPTED=NO')
    print('OUTPUT_REQUEST_STATE_REPOSITORY_'
          'ACCESS_ATTEMPTED=NO')
    print('INTERACTION_STATE_VALUE_MEMBER_'
          'ACCESS_ATTEMPTED=NO')
    print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_'
          'REQUIRED_CONTRACTS_PASS=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_PART_A_DETAILED_AUDIT_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('OPEN_EVIDENCE_BOUNDARY_1='
          'COMMON_STATE_AMPLITUDE_STATUS_MEMBERS_'
          'UNAVAILABLE_OR_NOT_AUDITED')
    print('OPEN_EVIDENCE_BOUNDARY_2='
          'PRESSURE_HYDROSTATIC_PARAMETERS_'
          'REQUIRE_DIRECT_LOAD_APPLICABILITY_AUDIT')
    print('OPEN_EVIDENCE_BOUNDARY_3='
          'OUTPUT_REQUEST_PROPAGATION_REQUIRES_'
          'DIRECT_OBJECT_AND_KEYWORD_EVIDENCE')
    print('OPEN_EVIDENCE_BOUNDARY_4='
          'INTERACTION_STATE_VALUES_REQUIRE_PART_B')
    print('NEXT_STEP='
          'GENERATE_MODULE_6_CONSTRAINT_INTERACTION_'
          'PART_B_PREFLIGHT_AFTER_THIS_PROBE_PASS')
    print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_'
          'CONTRACT_SUMMARY_END')

    return required_contracts_pass


def print_header():
    print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
          'LOAD_OUTPUT_CONTRACT')
    print('PREFLIGHT_PART=PART_A_STATE_TYPE_SPECIFIC')
    print('PREVIOUS_PREFLIGHT_STATE='
          'MODULE_6_PART_A_REVISION_5_PASS')
    print('PROBE_SCOPE='
          'DISPLACEMENT_BC_STATE_COMPONENT_MEMBERS_'
          'AND_NATIVE_LOAD_STATE_TYPE_SPECIFIC_MEMBERS')
    print('DISPLACEMENT_BC_STATE_SCHEMA='
          'U1_U2_U3_UR1_UR2_UR3_AND_COMPONENT_STATES')
    print('LOAD_STATE_SCHEMA='
          'GRAVITY_CONCENTRATED_FORCE_PRESSURE_'
          'TYPE_SPECIFIC_MEMBERS')
    print('BOUNDARY_CONDITION_STATE_COMMON_MEMBER_'
          'ACCESS_ATTEMPTED=NO')
    print('LOAD_STATE_COMMON_MEMBER_ACCESS_ATTEMPTED=NO')
    print('PRESSURE_HYDROSTATIC_ONLY_STATE_'
          'MEMBER_ACCESS_ATTEMPTED=NO')
    print('INTERACTION_STATE_VALUE_MEMBER_'
          'ACCESS_ATTEMPTED=NO')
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

    print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_'
          'REQUIRED_CONTRACTS_PASS=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_PART_A_DETAILED_AUDIT_'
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
    print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_MEMBER_'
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
        displacement_result = (
            audit_displacement_bc_state_members())
        load_result = (
            audit_load_state_members())
        interaction_result = (
            audit_interaction_state_type_boundary())
        comparison_result = (
            audit_cross_model_comparisons(
                displacement_result,
                load_result,
                interaction_result))

        required_contracts_pass = (
            evaluate_contracts(
                inventory_result,
                displacement_result,
                load_result,
                interaction_result,
                comparison_result))

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_'
                  'FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not required_contracts_pass:
            raise AuditContractError(
                'MODULE_6_COMMON_STATE_TYPE_SPECIFIC_'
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
        print('MODULE_6_COMMON_STATE_TYPE_SPECIFIC_'
              'FINAL_STATUS=FAILED')
        print('MODULE_6_PART_A_DETAILED_AUDIT_'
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

# -*- coding: ascii -*-

from abaqus import *
from abaqusConstants import *
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_STEP_BC_LOAD_OUTPUT_STATE_TYPE_'
    'PREFLIGHT_PROBE_REV4.py')
SCRIPT_REVISION = 4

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
        'amplitudes': 1,
        'boundaryConditions': 6,
        'loads': 3,
        'steps': 2,
        'fieldOutputRequests': 1,
        'historyOutputRequests': 3,
    },
    'T360_NATIVE': {
        'amplitudes': 1,
        'boundaryConditions': 6,
        'loads': 3,
        'steps': 2,
        'fieldOutputRequests': 1,
        'historyOutputRequests': 3,
    },
    'T120_ANALYSIS': {
        'amplitudes': 1,
        'boundaryConditions': 10,
        'loads': 0,
        'steps': 2,
        'fieldOutputRequests': 1,
        'historyOutputRequests': 3,
    },
    'T360_ANALYSIS': {
        'amplitudes': 1,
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

STATE_REPOSITORY_NAMES = (
    'boundaryConditionStates',
    'loadStates',
    'interactionStates',
    'fieldOutputRequestState',
    'historyOutputRequestState',
)

INITIAL_STEP_STATE_REPOSITORY_NAMES = (
    'boundaryConditionStates',
    'loadStates',
    'interactionStates',
)

ANALYSIS_STEP_STATE_REPOSITORY_NAMES = (
    'boundaryConditionStates',
    'loadStates',
    'interactionStates',
    'fieldOutputRequestState',
    'historyOutputRequestState',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_STEP_NAME = 'NONE'
CURRENT_REPOSITORY_NAME = 'NONE'
CURRENT_OBJECT_KEY = 'NONE'


class AuditContractError(Exception):
    pass


def set_context(
        stage,
        object_type,
        model_name,
        step_name,
        repository_name,
        object_key):

    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_STEP_NAME
    global CURRENT_REPOSITORY_NAME
    global CURRENT_OBJECT_KEY

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_STEP_NAME = step_name
    CURRENT_REPOSITORY_NAME = repository_name
    CURRENT_OBJECT_KEY = object_key


def yes_no(value):
    return 'YES' if value else 'NO'


def type_name(value):
    return type(value).__name__


def type_qualified_name(value):
    return '%s.%s' % (
        type(value).__module__,
        type(value).__name__,
    )


def key_text(value):
    return str(value)


def sorted_repository_keys(repository):
    keys = list(repository.keys())
    keys.sort(
        key=key_text)
    return tuple(keys)


def text_key_sequence(keys):
    result = []
    index = 0

    while index < len(keys):
        result.append(
            key_text(keys[index]))
        index += 1

    return tuple(result)


def sequence_text(values):
    if not values:
        return 'NONE'

    result = []
    index = 0

    while index < len(values):
        result.append(
            str(values[index]))
        index += 1

    return ';'.join(result)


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


def repository_signature(repository):
    keys = sorted_repository_keys(
        repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        value = repository[key]
        records.append(
            (
                key_text(key),
                type_qualified_name(value),
            ))
        index += 1

    return tuple(records)


def audited_model_repository(
        model,
        repository_name):

    if repository_name == 'amplitudes':
        return model.amplitudes

    if repository_name == 'boundaryConditions':
        return model.boundaryConditions

    if repository_name == 'loads':
        return model.loads

    if repository_name == 'steps':
        return model.steps

    if repository_name == 'fieldOutputRequests':
        return model.fieldOutputRequests

    if repository_name == 'historyOutputRequests':
        return model.historyOutputRequests

    raise AuditContractError(
        'UNSUPPORTED_AUDITED_MODEL_REPOSITORY')


def assembly_named_region_repository(
        assembly,
        repository_name):

    if repository_name == 'sets':
        return assembly.sets

    if repository_name == 'allSets':
        return assembly.allSets

    if repository_name == 'allInternalSets':
        return assembly.allInternalSets

    if repository_name == 'surfaces':
        return assembly.surfaces

    if repository_name == 'allSurfaces':
        return assembly.allSurfaces

    if repository_name == 'allInternalSurfaces':
        return assembly.allInternalSurfaces

    raise AuditContractError(
        'UNSUPPORTED_ASSEMBLY_REGION_REPOSITORY')


def state_repository_names_for_step(
        step_object):

    runtime_type = type_name(
        step_object)

    if runtime_type == 'InitialStep':
        return INITIAL_STEP_STATE_REPOSITORY_NAMES

    if runtime_type == 'BuckleStep':
        return ANALYSIS_STEP_STATE_REPOSITORY_NAMES

    if runtime_type == (
            'ExplicitDynamicsStep'):
        return ANALYSIS_STEP_STATE_REPOSITORY_NAMES

    raise AuditContractError(
        'UNSUPPORTED_STEP_RUNTIME_TYPE_FOR_'
        'STATE_REPOSITORY_APPLICABILITY')


def step_state_repository(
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

    if repository_name == (
            'fieldOutputRequestState'):
        return (
            step_object.fieldOutputRequestState)

    if repository_name == (
            'historyOutputRequestState'):
        return (
            step_object.historyOutputRequestState)

    raise AuditContractError(
        'UNSUPPORTED_STEP_STATE_REPOSITORY')


def capture_snapshot():
    model_repository_names = (
        'amplitudes',
        'boundaryConditions',
        'loads',
        'steps',
        'fieldOutputRequests',
        'historyOutputRequests',
    )
    assembly_repository_names = (
        'sets',
        'allSets',
        'allInternalSets',
        'surfaces',
        'allSurfaces',
        'allInternalSurfaces',
    )

    snapshot = {
        'model_names':
            tuple(sorted(mdb.models.keys())),
        'job_names':
            tuple(sorted(mdb.jobs.keys())),
        'mdb_path':
            str(mdb.pathName),
        'working_directory':
            str(os.getcwd()),
        'model_repositories': {},
        'assembly_region_repositories': {},
    }

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        model_snapshot = {}
        assembly_snapshot = {}
        repository_index = 0

        while repository_index < len(
                model_repository_names):

            repository_name = (
                model_repository_names[
                    repository_index])
            repository = (
                audited_model_repository(
                    model,
                    repository_name))
            model_snapshot[
                repository_name] = (
                    repository_signature(
                        repository))
            repository_index += 1

        repository_index = 0

        while repository_index < len(
                assembly_repository_names):

            repository_name = (
                assembly_repository_names[
                    repository_index])
            repository = (
                assembly_named_region_repository(
                    model.rootAssembly,
                    repository_name))
            assembly_snapshot[
                repository_name] = (
                    repository_signature(
                        repository))
            repository_index += 1

        snapshot['model_repositories'][
            model_label] = model_snapshot
        snapshot[
            'assembly_region_repositories'][
                model_label] = (
                    assembly_snapshot)

    return snapshot


def compare_snapshots(
        before_snapshot,
        after_snapshot):

    model_names_unchanged = (
        before_snapshot['model_names'] ==
        after_snapshot['model_names'])
    job_names_unchanged = (
        before_snapshot['job_names'] ==
        after_snapshot['job_names'])
    mdb_path_unchanged = (
        before_snapshot['mdb_path'] ==
        after_snapshot['mdb_path'])
    working_directory_unchanged = (
        before_snapshot[
            'working_directory'] ==
        after_snapshot[
            'working_directory'])
    model_repositories_unchanged = (
        before_snapshot[
            'model_repositories'] ==
        after_snapshot[
            'model_repositories'])
    assembly_regions_unchanged = (
        before_snapshot[
            'assembly_region_repositories'] ==
        after_snapshot[
            'assembly_region_repositories'])

    read_only_pass = (
        model_names_unchanged and
        job_names_unchanged and
        mdb_path_unchanged and
        working_directory_unchanged and
        model_repositories_unchanged and
        assembly_regions_unchanged)

    print('MODEL_NAMES_UNCHANGED=%s' % yes_no(
        model_names_unchanged))
    print('JOB_NAMES_UNCHANGED=%s' % yes_no(
        job_names_unchanged))
    print('MDB_PATH_NAME_UNCHANGED=%s' % yes_no(
        mdb_path_unchanged))
    print('WORKING_DIRECTORY_UNCHANGED=%s' % yes_no(
        working_directory_unchanged))
    print('AUDITED_MODEL_REPOSITORIES_UNCHANGED=%s' % yes_no(
        model_repositories_unchanged))
    print('AUDITED_ASSEMBLY_REGION_REPOSITORIES_UNCHANGED=%s' % yes_no(
        assembly_regions_unchanged))
    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if read_only_pass else 'FAIL'))

    return read_only_pass


def validate_exact_targets():
    set_context(
        'EXACT_TARGET_VALIDATION',
        'Mdb',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('EXACT_TARGET_VALIDATION_BEGIN')
    print('EXPECTED_CAE_PATH=%s' % (
        EXPECTED_CAE_PATH))
    print('ACTUAL_CAE_PATH=%s' % (
        str(mdb.pathName)))

    path_match = (
        os.path.normcase(
            os.path.normpath(
                str(mdb.pathName))) ==
        os.path.normcase(
            os.path.normpath(
                EXPECTED_CAE_PATH)))

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))

    if not path_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    all_models_present = True

    for model_label, model_name in MODEL_TARGETS:
        present = (
            model_name in
            mdb.models.keys())

        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(present),
        ))

        if not present:
            all_models_present = False

    if not all_models_present:
        raise AuditContractError(
            'ONE_OR_MORE_TARGET_MODELS_MISSING')

    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')


def validate_inventory_lock():
    set_context(
        'VALIDATE_INVENTORY_LOCK',
        'RepositoryCounts',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('INVENTORY_LOCK_VALIDATION_BEGIN')

    all_counts_match = True
    all_step_types_match = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        expected_counts = (
            EXPECTED_MODEL_COUNTS[
                model_label])
        repository_names = (
            'amplitudes',
            'boundaryConditions',
            'loads',
            'steps',
            'fieldOutputRequests',
            'historyOutputRequests',
        )
        repository_index = 0

        print('MODEL_INVENTORY_LOCK_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while repository_index < len(
                repository_names):

            repository_name = (
                repository_names[
                    repository_index])
            repository = (
                audited_model_repository(
                    model,
                    repository_name))
            expected_count = (
                expected_counts[
                    repository_name])
            actual_count = len(repository)
            count_match = (
                actual_count ==
                expected_count)

            print('INVENTORY_LOCK_RECORD='
                  '%s|EXPECTED=%d|ACTUAL=%d|MATCH=%s' % (
                      repository_name,
                      expected_count,
                      actual_count,
                      yes_no(count_match),
                  ))

            if not count_match:
                all_counts_match = False

            repository_index += 1

        expected_step_types = (
            EXPECTED_STEP_RUNTIME_TYPES[
                model_label])
        step_keys = sorted_repository_keys(
            model.steps)
        step_index = 0

        while step_index < len(step_keys):
            step_key = step_keys[step_index]
            step_object = model.steps[
                step_key]
            actual_type = type_name(
                step_object)
            expected_type = (
                expected_step_types[
                    key_text(step_key)])
            type_match = (
                actual_type ==
                expected_type)

            print('STEP_TYPE_LOCK_RECORD='
                  '%s|EXPECTED=%s|ACTUAL=%s|MATCH=%s' % (
                      key_text(step_key),
                      expected_type,
                      actual_type,
                      yes_no(type_match),
                  ))

            if not type_match:
                all_step_types_match = False

            step_index += 1

        print('MODEL_INVENTORY_LOCK_END')

    required_contract = (
        all_counts_match and
        all_step_types_match)

    print('ALL_EXPECTED_REPOSITORY_COUNTS_MATCH=%s' % yes_no(
        all_counts_match))
    print('ALL_EXPECTED_STEP_RUNTIME_TYPES_MATCH=%s' % yes_no(
        all_step_types_match))
    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        required_contract))
    print('INVENTORY_LOCK_VALIDATION_END')

    return {
        'required_contract':
            required_contract,
    }


def region_tuple_contract(region):
    is_tuple = isinstance(
        region,
        tuple)
    tuple_length = (
        len(region)
        if is_tuple
        else -1)
    type_names = ()

    if is_tuple:
        values = []
        index = 0

        while index < len(region):
            values.append(
                type_name(
                    region[index]))
            index += 1

        type_names = tuple(values)

    contract_valid = (
        is_tuple and
        tuple_length == 5 and
        type_names == (
            'str',
            'str',
            'int',
            'int',
            'int',
        ))

    if contract_valid:
        return {
            'contract_valid': True,
            'set_or_surface_name':
                region[0],
            'owner_name':
                region[1],
            'flags': (
                int(region[2]),
                int(region[3]),
                int(region[4]),
            ),
            'type_names':
                type_names,
            'tuple_length':
                tuple_length,
        }

    return {
        'contract_valid': False,
        'set_or_surface_name': None,
        'owner_name': None,
        'flags': None,
        'type_names': type_names,
        'tuple_length': tuple_length,
    }


def resolve_assembly_named_region(
        assembly,
        region_name):

    repository_names = (
        'sets',
        'allSets',
        'allInternalSets',
        'surfaces',
        'allSurfaces',
        'allInternalSurfaces',
    )
    matches = []
    repository_index = 0

    while repository_index < len(
            repository_names):

        repository_name = (
            repository_names[
                repository_index])
        repository = (
            assembly_named_region_repository(
                assembly,
                repository_name))

        if region_name in repository.keys():
            matches.append(
                (
                    repository_name,
                    type_qualified_name(
                        repository[
                            region_name]),
                ))

        repository_index += 1

    return tuple(matches)


def audit_amplitude_members():
    set_context(
        'AUDIT_AMPLITUDE_MEMBERS',
        'SmoothStepAmplitude',
        'NONE',
        'NONE',
        'amplitudes',
        'NONE')

    print('AMPLITUDE_MEMBER_AUDIT_BEGIN')

    records = {}
    all_runtime_types_expected = True
    all_names_match_keys = True
    all_data_nonempty = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        keys = sorted_repository_keys(
            model.amplitudes)
        model_records = []
        index = 0

        print('MODEL_AMPLITUDE_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('AMPLITUDE_COUNT=%d' % len(keys))

        while index < len(keys):
            key = keys[index]
            amplitude = (
                model.amplitudes[key])

            set_context(
                'READ_AMPLITUDE_MEMBERS',
                type_name(amplitude),
                model_name,
                'NONE',
                'amplitudes',
                key_text(key))

            runtime_type = type_name(
                amplitude)
            name_member = str(
                amplitude.name)
            time_span = str(
                amplitude.timeSpan)
            data = tuple(
                amplitude.data)
            runtime_type_expected = (
                runtime_type ==
                'SmoothStepAmplitude')
            name_match = (
                name_member ==
                key_text(key))
            data_nonempty = (
                len(data) > 0)

            print('AMPLITUDE_MEMBER_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('MODEL_NAME=%s' % model_name)
            print('AMPLITUDE_KEY=%s' % (
                key_text(key)))
            print('AMPLITUDE_RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    amplitude)))
            print('RUNTIME_TYPE_EXPECTED=%s' % yes_no(
                runtime_type_expected))
            print('NAME_MEMBER=%s' % (
                name_member))
            print('NAME_MATCHES_KEY=%s' % yes_no(
                name_match))
            print('TIME_SPAN=%s' % (
                time_span))
            print('DATA_RUNTIME_TYPE=%s' % (
                type_qualified_name(data)))
            print('DATA_ROW_COUNT=%d' % (
                len(data)))
            print('DATA=%s' % str(data))
            print('DATA_NONEMPTY=%s' % yes_no(
                data_nonempty))
            print('AMPLITUDE_MEMBER_RECORD_END')

            model_records.append(
                (
                    key_text(key),
                    runtime_type,
                    name_member,
                    time_span,
                    str(data),
                ))

            if not runtime_type_expected:
                all_runtime_types_expected = False

            if not name_match:
                all_names_match_keys = False

            if not data_nonempty:
                all_data_nonempty = False

            index += 1

        records[model_label] = tuple(
            model_records)

        print('MODEL_AMPLITUDE_GROUP_END')

    required_contract = (
        all_runtime_types_expected and
        all_names_match_keys and
        all_data_nonempty)

    print('ALL_AMPLITUDE_RUNTIME_TYPES_EXPECTED=%s' % yes_no(
        all_runtime_types_expected))
    print('ALL_AMPLITUDE_NAMES_MATCH_KEYS=%s' % yes_no(
        all_names_match_keys))
    print('ALL_AMPLITUDE_DATA_NONEMPTY=%s' % yes_no(
        all_data_nonempty))
    print('AMPLITUDE_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('AMPLITUDE_MEMBER_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            required_contract,
    }


def initial_step_signature(
        step_object):

    return (
        str(step_object.name),
        str(step_object.procedureType),
        str(step_object.suppressed),
        str(step_object.explicit),
        str(step_object.perturbation),
        str(step_object.nonmechanical),
    )


def buckle_step_signature(
        step_object):

    return (
        str(step_object.name),
        str(step_object.numEigen),
        str(step_object.eigensolver),
        str(step_object.minEigen),
        str(step_object.maxEigen),
        str(step_object.vectors),
        str(step_object.maxIterations),
        str(step_object.blockSize),
        str(step_object.maxBlocks),
        str(step_object.matrixStorage),
        str(step_object.previous),
        str(step_object.description),
        str(step_object.procedureType),
        str(step_object.suppressed),
        str(step_object.explicit),
        str(step_object.perturbation),
        str(step_object.nonmechanical),
    )


def explicit_step_signature(
        step_object):

    return (
        str(step_object.name),
        str(step_object.timePeriod),
        str(step_object.nlgeom),
        str(step_object.adiabatic),
        str(
            step_object.timeIncrementationMethod),
        str(step_object.maxIncrement),
        str(step_object.scaleFactor),
        str(step_object.massScaling),
        str(
            step_object.linearBulkViscosity),
        str(
            step_object.quadBulkViscosity),
        str(step_object.userDefinedInc),
        str(step_object.improvedDtMethod),
        str(step_object.previous),
        str(step_object.description),
        str(step_object.procedureType),
        str(step_object.suppressed),
        str(step_object.explicit),
        str(step_object.perturbation),
        str(step_object.nonmechanical),
    )


def print_step_signature_members(
        runtime_type,
        signature):

    if runtime_type == 'InitialStep':
        print('NAME=%s' % signature[0])
        print('PROCEDURE_TYPE=%s' % signature[1])
        print('SUPPRESSED=%s' % signature[2])
        print('EXPLICIT=%s' % signature[3])
        print('PERTURBATION=%s' % signature[4])
        print('NONMECHANICAL=%s' % signature[5])
        return

    if runtime_type == 'BuckleStep':
        print('NAME=%s' % signature[0])
        print('NUM_EIGEN=%s' % signature[1])
        print('EIGENSOLVER=%s' % signature[2])
        print('MIN_EIGEN=%s' % signature[3])
        print('MAX_EIGEN=%s' % signature[4])
        print('VECTORS=%s' % signature[5])
        print('MAX_ITERATIONS=%s' % signature[6])
        print('BLOCK_SIZE=%s' % signature[7])
        print('MAX_BLOCKS=%s' % signature[8])
        print('MATRIX_STORAGE=%s' % signature[9])
        print('PREVIOUS=%s' % signature[10])
        print('DESCRIPTION=%s' % signature[11])
        print('PROCEDURE_TYPE=%s' % signature[12])
        print('SUPPRESSED=%s' % signature[13])
        print('EXPLICIT=%s' % signature[14])
        print('PERTURBATION=%s' % signature[15])
        print('NONMECHANICAL=%s' % signature[16])
        return

    if runtime_type == (
            'ExplicitDynamicsStep'):

        print('NAME=%s' % signature[0])
        print('TIME_PERIOD=%s' % signature[1])
        print('NLGEOM=%s' % signature[2])
        print('ADIABATIC=%s' % signature[3])
        print('TIME_INCREMENTATION_METHOD=%s' % signature[4])
        print('MAX_INCREMENT=%s' % signature[5])
        print('SCALE_FACTOR=%s' % signature[6])
        print('MASS_SCALING=%s' % signature[7])
        print('LINEAR_BULK_VISCOSITY=%s' % signature[8])
        print('QUAD_BULK_VISCOSITY=%s' % signature[9])
        print('USER_DEFINED_INC=%s' % signature[10])
        print('IMPROVED_DT_METHOD=%s' % signature[11])
        print('PREVIOUS=%s' % signature[12])
        print('DESCRIPTION=%s' % signature[13])
        print('PROCEDURE_TYPE=%s' % signature[14])
        print('SUPPRESSED=%s' % signature[15])
        print('EXPLICIT=%s' % signature[16])
        print('PERTURBATION=%s' % signature[17])
        print('NONMECHANICAL=%s' % signature[18])
        return

    raise AuditContractError(
        'UNSUPPORTED_STEP_RUNTIME_TYPE')


def audit_step_type_specific_members():
    set_context(
        'AUDIT_STEP_TYPE_SPECIFIC_MEMBERS',
        'Step',
        'NONE',
        'NONE',
        'steps',
        'NONE')

    print('STEP_TYPE_SPECIFIC_MEMBER_AUDIT_BEGIN')

    records = {}
    all_types_supported = True
    all_names_match_keys = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        keys = sorted_repository_keys(
            model.steps)
        model_records = []
        index = 0

        print('MODEL_STEP_TYPE_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('STEP_COUNT=%d' % len(keys))

        while index < len(keys):
            key = keys[index]
            step_object = model.steps[key]
            runtime_type = type_name(
                step_object)

            set_context(
                'READ_STEP_TYPE_SPECIFIC_MEMBERS',
                runtime_type,
                model_name,
                key_text(key),
                'steps',
                key_text(key))

            if runtime_type == 'InitialStep':
                signature = (
                    initial_step_signature(
                        step_object))
            elif runtime_type == (
                    'BuckleStep'):
                signature = (
                    buckle_step_signature(
                        step_object))
            elif runtime_type == (
                    'ExplicitDynamicsStep'):
                signature = (
                    explicit_step_signature(
                        step_object))
            else:
                all_types_supported = False
                raise AuditContractError(
                    'UNSUPPORTED_STEP_RUNTIME_TYPE')

            name_match = (
                signature[0] ==
                key_text(key))

            print('STEP_TYPE_SPECIFIC_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('MODEL_NAME=%s' % model_name)
            print('STEP_KEY=%s' % (
                key_text(key)))
            print('STEP_RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    step_object)))
            print('NAME_MATCHES_KEY=%s' % yes_no(
                name_match))
            print_step_signature_members(
                runtime_type,
                signature)
            print('STEP_TYPE_SPECIFIC_RECORD_END')

            model_records.append(
                (
                    key_text(key),
                    runtime_type,
                    signature,
                ))

            if not name_match:
                all_names_match_keys = False

            index += 1

        records[model_label] = tuple(
            model_records)

        print('MODEL_STEP_TYPE_GROUP_END')

    required_contract = (
        all_types_supported and
        all_names_match_keys)

    print('ALL_STEP_RUNTIME_TYPES_SUPPORTED=%s' % yes_no(
        all_types_supported))
    print('ALL_STEP_NAMES_MATCH_KEYS=%s' % yes_no(
        all_names_match_keys))
    print('STEP_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('STEP_TYPE_SPECIFIC_MEMBER_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            required_contract,
    }


def audit_displacement_bc_direct_members():
    set_context(
        'AUDIT_DISPLACEMENT_BC_DIRECT_MEMBERS',
        'DisplacementBC',
        'NONE',
        'NONE',
        'boundaryConditions',
        'NONE')

    print('DISPLACEMENT_BC_DIRECT_MEMBER_AUDIT_BEGIN')

    records = {}
    all_runtime_types_expected = True
    all_names_match_keys = True
    all_region_tuples_valid = True
    all_regions_resolved = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        assembly = model.rootAssembly
        keys = sorted_repository_keys(
            model.boundaryConditions)
        model_records = []
        index = 0

        print('MODEL_DISPLACEMENT_BC_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('BOUNDARY_CONDITION_COUNT=%d' % (
            len(keys)))

        while index < len(keys):
            key = keys[index]
            boundary_condition = (
                model.boundaryConditions[key])
            runtime_type = type_name(
                boundary_condition)

            set_context(
                'READ_DISPLACEMENT_BC_DIRECT_MEMBERS',
                runtime_type,
                model_name,
                'NONE',
                'boundaryConditions',
                key_text(key))

            runtime_type_expected = (
                runtime_type ==
                'DisplacementBC')
            name_member = str(
                boundary_condition.name)
            distribution_type = str(
                boundary_condition.distributionType)
            fixed = str(
                boundary_condition.fixed)
            field_name = str(
                boundary_condition.fieldName)
            category = str(
                boundary_condition.category)
            local_csys = str(
                boundary_condition.localCsys)
            region = (
                boundary_condition.region)
            region_record = (
                region_tuple_contract(region))
            name_match = (
                name_member ==
                key_text(key))
            region_matches = ()

            if region_record[
                    'contract_valid']:
                region_matches = (
                    resolve_assembly_named_region(
                        assembly,
                        region_record[
                            'set_or_surface_name']))

            region_resolved = (
                len(region_matches) > 0)

            print('DISPLACEMENT_BC_DIRECT_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('MODEL_NAME=%s' % model_name)
            print('BOUNDARY_CONDITION_KEY=%s' % (
                key_text(key)))
            print('BOUNDARY_CONDITION_RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    boundary_condition)))
            print('RUNTIME_TYPE_EXPECTED=%s' % yes_no(
                runtime_type_expected))
            print('NAME_MEMBER=%s' % (
                name_member))
            print('NAME_MATCHES_KEY=%s' % yes_no(
                name_match))
            print('DISTRIBUTION_TYPE=%s' % (
                distribution_type))
            print('FIXED=%s' % fixed)
            print('BUCKLE_CASE_DIRECT_MEMBER_RUNTIME_STATUS='
                  'NOT_AVAILABLE_ON_FIRST_AUDITED_R2019X_'
                  'DISPLACEMENTBC_OBJECT')
            print('BUCKLE_CASE_DIRECT_MEMBER_READ_ATTEMPTED=NO')
            print('BUCKLE_CASE_RECONSTRUCTION_EVIDENCE='
                  'DEFERRED_TO_KEYWORD_OR_CREATION_CONTRACT')
            print('FIELD_NAME=%s' % (
                field_name))
            print('CATEGORY=%s' % category)
            print('LOCAL_CSYS=%s' % (
                local_csys))
            print('REGION_RUNTIME_TYPE=%s' % (
                type_qualified_name(region)))
            print('REGION_TUPLE_LENGTH=%d' % (
                region_record[
                    'tuple_length']))
            print('REGION_ITEM_TYPES=%s' % (
                sequence_text(
                    region_record[
                        'type_names'])))
            print('REGION_RS001_CONTRACT=%s' % yes_no(
                region_record[
                    'contract_valid']))

            if region_record[
                    'contract_valid']:
                print('REGION_NAME=%s' % (
                    region_record[
                        'set_or_surface_name']))
                print('REGION_OWNER_NAME=%s' % (
                    region_record[
                        'owner_name']))
                print('REGION_FLAGS=%d;%d;%d' % (
                    region_record[
                        'flags'][0],
                    region_record[
                        'flags'][1],
                    region_record[
                        'flags'][2]))

            print('REGION_RESOLUTION_MATCH_COUNT=%d' % (
                len(region_matches)))
            print('REGION_RESOLUTION_MATCHES=%s' % (
                sequence_text(
                    region_matches)))
            print('REGION_RESOLVED=%s' % yes_no(
                region_resolved))
            print('DISPLACEMENT_BC_DIRECT_RECORD_END')

            model_records.append(
                (
                    key_text(key),
                    runtime_type,
                    name_member,
                    distribution_type,
                    fixed,
                    field_name,
                    category,
                    local_csys,
                    str(region),
                    str(region_matches),
                ))

            if not runtime_type_expected:
                all_runtime_types_expected = False

            if not name_match:
                all_names_match_keys = False

            if not region_record[
                    'contract_valid']:
                all_region_tuples_valid = False

            if not region_resolved:
                all_regions_resolved = False

            index += 1

        records[model_label] = tuple(
            model_records)

        print('MODEL_DISPLACEMENT_BC_GROUP_END')

    required_contract = (
        all_runtime_types_expected and
        all_names_match_keys and
        all_region_tuples_valid and
        all_regions_resolved)

    print('ALL_BOUNDARY_CONDITION_RUNTIME_TYPES_EXPECTED=%s' % yes_no(
        all_runtime_types_expected))
    print('ALL_BOUNDARY_CONDITION_NAMES_MATCH_KEYS=%s' % yes_no(
        all_names_match_keys))
    print('ALL_BOUNDARY_CONDITION_REGION_TUPLES_VALID=%s' % yes_no(
        all_region_tuples_valid))
    print('ALL_BOUNDARY_CONDITION_REGIONS_RESOLVED=%s' % yes_no(
        all_regions_resolved))
    print('DISPLACEMENT_BC_DIRECT_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('DISPLACEMENT_BC_DIRECT_MEMBER_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            required_contract,
    }


def audit_boundary_condition_state_common_members(
        model_label,
        model_name,
        step_name,
        repository):

    keys = sorted_repository_keys(
        repository)
    records = []
    type_counts = {}
    all_runtime_types_expected = True
    index = 0

    while index < len(keys):
        key = keys[index]
        state_object = repository[key]
        runtime_type = type_name(
            state_object)
        qualified_type = (
            type_qualified_name(
                state_object))

        set_context(
            'READ_BOUNDARY_CONDITION_STATE_RUNTIME_TYPE',
            runtime_type,
            model_name,
            step_name,
            'boundaryConditionStates',
            key_text(key))

        runtime_type_expected = (
            runtime_type ==
            'DisplacementBCState')

        type_counts[runtime_type] = (
            type_counts.get(
                runtime_type, 0) + 1)

        print('BOUNDARY_CONDITION_STATE_TYPE_RECORD='
              '%s|%s|%s|%s|EXPECTED=%s' % (
                  model_label,
                  step_name,
                  key_text(key),
                  qualified_type,
                  yes_no(
                      runtime_type_expected),
              ))

        records.append(
            (
                key_text(key),
                qualified_type,
            ))

        if not runtime_type_expected:
            all_runtime_types_expected = False

        index += 1

    print('BOUNDARY_CONDITION_STATE_TYPE_COUNTS=%s' % (
        type_count_text(type_counts)))
    print('ALL_BOUNDARY_CONDITION_STATE_TYPES_EXPECTED=%s' % yes_no(
        all_runtime_types_expected))
    print('BOUNDARY_CONDITION_STATE_COMMON_MEMBER_ACCESS_ATTEMPTED=NO')
    print('BOUNDARY_CONDITION_STATE_VALUE_MEMBERS_DEFERRED_TO_'
          'TYPE_SPECIFIC_PREFLIGHT=YES')

    return {
        'records': tuple(records),
        'type_counts': type_counts,
        'required_contract':
            all_runtime_types_expected,
    }


def audit_field_output_request_state_members(
        model_label,
        model_name,
        step_name,
        repository):

    keys = sorted_repository_keys(
        repository)
    records = []
    type_counts = {}
    all_runtime_types_expected = True
    index = 0

    while index < len(keys):
        key = keys[index]
        state_object = repository[key]
        runtime_type = type_name(
            state_object)
        qualified_type = (
            type_qualified_name(
                state_object))

        set_context(
            'READ_FIELD_OUTPUT_REQUEST_STATE_RUNTIME_TYPE',
            runtime_type,
            model_name,
            step_name,
            'fieldOutputRequestState',
            key_text(key))

        runtime_type_expected = (
            runtime_type ==
            'FieldOutputRequestState')

        type_counts[runtime_type] = (
            type_counts.get(
                runtime_type, 0) + 1)

        print('FIELD_OUTPUT_REQUEST_STATE_TYPE_RECORD='
              '%s|%s|%s|%s|EXPECTED=%s' % (
                  model_label,
                  step_name,
                  key_text(key),
                  qualified_type,
                  yes_no(
                      runtime_type_expected),
              ))

        records.append(
            (
                key_text(key),
                qualified_type,
            ))

        if not runtime_type_expected:
            all_runtime_types_expected = False

        index += 1

    print('FIELD_OUTPUT_REQUEST_STATE_TYPE_COUNTS=%s' % (
        type_count_text(type_counts)))
    print('ALL_FIELD_OUTPUT_REQUEST_STATE_TYPES_EXPECTED=%s' % yes_no(
        all_runtime_types_expected))
    print('FIELD_OUTPUT_REQUEST_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('FIELD_OUTPUT_REQUEST_STATE_VALUE_MEMBERS_DEFERRED_TO_'
          'TYPE_SPECIFIC_PREFLIGHT=YES')

    return {
        'records': tuple(records),
        'type_counts': type_counts,
        'required_contract':
            all_runtime_types_expected,
    }


def audit_generic_state_repository_types(
        model_label,
        model_name,
        step_name,
        repository_name,
        repository):

    keys = sorted_repository_keys(
        repository)
    records = []
    type_counts = {}
    all_types_nonempty = True
    index = 0

    while index < len(keys):
        key = keys[index]
        state_object = repository[key]
        runtime_type = type_name(
            state_object)
        qualified_type = (
            type_qualified_name(
                state_object))

        set_context(
            'READ_GENERIC_STATE_RUNTIME_TYPE',
            runtime_type,
            model_name,
            step_name,
            repository_name,
            key_text(key))

        type_counts[runtime_type] = (
            type_counts.get(
                runtime_type, 0) + 1)

        print('GENERIC_STATE_OBJECT='
              '%s|%s|%s|%s|%s' % (
                  model_label,
                  step_name,
                  repository_name,
                  key_text(key),
                  qualified_type,
              ))

        records.append(
            (
                key_text(key),
                qualified_type,
            ))

        if not qualified_type:
            all_types_nonempty = False

        index += 1

    print('GENERIC_STATE_REPOSITORY_TYPE_COUNTS='
          '%s|%s' % (
              repository_name,
              type_count_text(type_counts),
          ))

    return {
        'records': tuple(records),
        'type_counts': type_counts,
        'required_contract':
            all_types_nonempty,
    }


def audit_step_state_repositories():
    set_context(
        'AUDIT_STEP_STATE_REPOSITORIES',
        'StepStateRepositories',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('STEP_STATE_REPOSITORY_AUDIT_BEGIN')

    records = {}
    all_repositories_read = True
    all_state_types_nonempty = True
    bc_state_type_contract = True
    field_state_type_contract = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        step_keys = sorted_repository_keys(
            model.steps)
        model_records = {}
        step_index = 0

        print('MODEL_STEP_STATE_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while step_index < len(step_keys):
            step_key = step_keys[
                step_index]
            step_name = key_text(
                step_key)
            step_object = model.steps[
                step_key]
            step_records = {}
            applicable_repository_names = (
                state_repository_names_for_step(
                    step_object))
            repository_index = 0

            print('STEP_STATE_GROUP_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('MODEL_NAME=%s' % model_name)
            print('STEP_NAME=%s' % step_name)
            print('STEP_RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    step_object)))
            print('APPLICABLE_STATE_REPOSITORIES=%s' % (
                sequence_text(
                    applicable_repository_names)))
            print('FIELD_OUTPUT_REQUEST_STATE_APPLICABLE=%s' % yes_no(
                'fieldOutputRequestState' in
                applicable_repository_names))
            print('HISTORY_OUTPUT_REQUEST_STATE_APPLICABLE=%s' % yes_no(
                'historyOutputRequestState' in
                applicable_repository_names))

            while repository_index < len(
                    applicable_repository_names):

                repository_name = (
                    applicable_repository_names[
                        repository_index])
                repository = (
                    step_state_repository(
                        step_object,
                        repository_name))
                keys = sorted_repository_keys(
                    repository)

                set_context(
                    'INVENTORY_STEP_STATE_REPOSITORY',
                    'Repository',
                    model_name,
                    step_name,
                    repository_name,
                    'NONE')

                print('STEP_STATE_REPOSITORY_BEGIN')
                print('MODEL_LABEL=%s' % model_label)
                print('MODEL_NAME=%s' % model_name)
                print('STEP_NAME=%s' % step_name)
                print('STATE_REPOSITORY_NAME=%s' % (
                    repository_name))
                print('STATE_REPOSITORY_RUNTIME_TYPE=%s' % (
                    type_qualified_name(
                        repository)))
                print('STATE_OBJECT_COUNT=%d' % (
                    len(keys)))
                print('STATE_OBJECT_KEYS=%s' % (
                    sequence_text(
                        text_key_sequence(
                            keys))))

                if repository_name == (
                        'boundaryConditionStates'):

                    result = (
                        audit_boundary_condition_state_common_members(
                            model_label,
                            model_name,
                            step_name,
                            repository))

                    if not result[
                            'required_contract']:
                        bc_state_type_contract = False

                elif repository_name == (
                        'fieldOutputRequestState'):

                    result = (
                        audit_field_output_request_state_members(
                            model_label,
                            model_name,
                            step_name,
                            repository))

                    if not result[
                            'required_contract']:
                        field_state_type_contract = False

                else:
                    result = (
                        audit_generic_state_repository_types(
                            model_label,
                            model_name,
                            step_name,
                            repository_name,
                            repository))

                if not result[
                        'required_contract']:
                    all_state_types_nonempty = False

                step_records[
                    repository_name] = result[
                        'records']

                print('STEP_STATE_REPOSITORY_END')

                repository_index += 1

            model_records[
                step_name] = step_records

            print('STEP_STATE_GROUP_END')

            step_index += 1

        records[model_label] = (
            model_records)

        print('MODEL_STEP_STATE_GROUP_END')

    required_contract = (
        all_repositories_read and
        all_state_types_nonempty and
        bc_state_type_contract and
        field_state_type_contract)

    print('ALL_STEP_STATE_REPOSITORIES_READ=%s' % yes_no(
        all_repositories_read))
    print('ALL_STEP_STATE_RUNTIME_TYPES_NONEMPTY=%s' % yes_no(
        all_state_types_nonempty))
    print('BOUNDARY_CONDITION_STATE_RUNTIME_TYPE_CONTRACT=%s' % yes_no(
        bc_state_type_contract))
    print('FIELD_OUTPUT_REQUEST_STATE_RUNTIME_TYPE_CONTRACT=%s' % yes_no(
        field_state_type_contract))
    print('STEP_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('STEP_STATE_REPOSITORY_CONTRACT=%s' % yes_no(
        required_contract))
    print('STEP_STATE_REPOSITORY_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            required_contract,
    }


def audit_model_load_and_output_object_types():
    set_context(
        'AUDIT_MODEL_LOAD_AND_OUTPUT_OBJECT_TYPES',
        'RepositoryObjects',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('MODEL_LOAD_OUTPUT_OBJECT_TYPE_AUDIT_BEGIN')

    repository_names = (
        'loads',
        'fieldOutputRequests',
        'historyOutputRequests',
    )
    records = {}
    all_types_nonempty = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        model_records = {}
        repository_index = 0

        print('MODEL_LOAD_OUTPUT_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while repository_index < len(
                repository_names):

            repository_name = (
                repository_names[
                    repository_index])
            repository = (
                audited_model_repository(
                    model,
                    repository_name))
            keys = sorted_repository_keys(
                repository)
            type_counts = {}
            repository_records = []
            index = 0

            print('MODEL_LOAD_OUTPUT_REPOSITORY_BEGIN')
            print('REPOSITORY_NAME=%s' % (
                repository_name))
            print('OBJECT_COUNT=%d' % (
                len(keys)))
            print('OBJECT_KEYS=%s' % (
                sequence_text(
                    text_key_sequence(
                        keys))))

            while index < len(keys):
                key = keys[index]
                value = repository[key]
                qualified_type = (
                    type_qualified_name(
                        value))
                runtime_type = type_name(
                    value)

                set_context(
                    'READ_MODEL_LOAD_OUTPUT_OBJECT_TYPE',
                    runtime_type,
                    model_name,
                    'NONE',
                    repository_name,
                    key_text(key))

                type_counts[runtime_type] = (
                    type_counts.get(
                        runtime_type, 0) + 1)

                print('MODEL_LOAD_OUTPUT_OBJECT='
                      '%s|%s|%s|%s' % (
                          model_label,
                          repository_name,
                          key_text(key),
                          qualified_type,
                      ))

                repository_records.append(
                    (
                        key_text(key),
                        qualified_type,
                    ))

                if not qualified_type:
                    all_types_nonempty = False

                index += 1

            print('RUNTIME_TYPE_COUNTS=%s' % (
                type_count_text(
                    type_counts)))
            print('MODEL_LOAD_OUTPUT_REPOSITORY_END')

            model_records[
                repository_name] = tuple(
                    repository_records)
            repository_index += 1

        records[model_label] = (
            model_records)

        print('MODEL_LOAD_OUTPUT_GROUP_END')

    print('ALL_LOAD_OUTPUT_OBJECT_TYPES_NONEMPTY=%s' % yes_no(
        all_types_nonempty))
    print('LOAD_OUTPUT_OBJECT_TYPE_CONTRACT=%s' % yes_no(
        all_types_nonempty))
    print('LOAD_TYPE_SPECIFIC_DIRECT_MEMBERS_AUDITED=NO')
    print('HISTORY_OUTPUT_REQUEST_STATE_TYPE_SPECIFIC_MEMBERS_AUDITED=NO')
    print('INTERACTION_STATE_TYPE_SPECIFIC_MEMBERS_AUDITED=NO')
    print('MODEL_LOAD_OUTPUT_OBJECT_TYPE_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            all_types_nonempty,
    }


def compare_pair_records(
        comparison_label,
        left_records,
        right_records):

    exact_match = (
        left_records ==
        right_records)

    print('PAIR_SIGNATURE_COMPARISON='
          '%s|EXACT_MATCH=%s' % (
              comparison_label,
              yes_no(exact_match),
          ))

    return exact_match


def audit_cross_model_type_specific_comparisons(
        amplitude_result,
        step_result,
        boundary_condition_result,
        state_result,
        load_output_result):

    set_context(
        'AUDIT_CROSS_MODEL_TYPE_SPECIFIC_COMPARISONS',
        'Comparison',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    print('CROSS_MODEL_TYPE_SPECIFIC_COMPARISON_BEGIN')

    native_amplitude_match = (
        compare_pair_records(
            'T120_NATIVE_VS_T360_NATIVE_AMPLITUDE',
            amplitude_result[
                'records']['T120_NATIVE'],
            amplitude_result[
                'records']['T360_NATIVE']))

    analysis_amplitude_match = (
        compare_pair_records(
            'T120_ANALYSIS_VS_T360_ANALYSIS_AMPLITUDE',
            amplitude_result[
                'records']['T120_ANALYSIS'],
            amplitude_result[
                'records']['T360_ANALYSIS']))

    native_step_match = (
        compare_pair_records(
            'T120_NATIVE_VS_T360_NATIVE_STEP',
            step_result[
                'records']['T120_NATIVE'],
            step_result[
                'records']['T360_NATIVE']))

    analysis_step_match = (
        compare_pair_records(
            'T120_ANALYSIS_VS_T360_ANALYSIS_STEP',
            step_result[
                'records']['T120_ANALYSIS'],
            step_result[
                'records']['T360_ANALYSIS']))

    native_bc_match = (
        compare_pair_records(
            'T120_NATIVE_VS_T360_NATIVE_BC_DIRECT',
            boundary_condition_result[
                'records']['T120_NATIVE'],
            boundary_condition_result[
                'records']['T360_NATIVE']))

    analysis_bc_match = (
        compare_pair_records(
            'T120_ANALYSIS_VS_T360_ANALYSIS_BC_DIRECT',
            boundary_condition_result[
                'records']['T120_ANALYSIS'],
            boundary_condition_result[
                'records']['T360_ANALYSIS']))

    native_state_match = (
        compare_pair_records(
            'T120_NATIVE_VS_T360_NATIVE_STEP_STATE',
            state_result[
                'records']['T120_NATIVE'],
            state_result[
                'records']['T360_NATIVE']))

    analysis_state_match = (
        compare_pair_records(
            'T120_ANALYSIS_VS_T360_ANALYSIS_STEP_STATE',
            state_result[
                'records']['T120_ANALYSIS'],
            state_result[
                'records']['T360_ANALYSIS']))

    native_load_output_match = (
        compare_pair_records(
            'T120_NATIVE_VS_T360_NATIVE_LOAD_OUTPUT_TYPES',
            load_output_result[
                'records']['T120_NATIVE'],
            load_output_result[
                'records']['T360_NATIVE']))

    analysis_load_output_match = (
        compare_pair_records(
            'T120_ANALYSIS_VS_T360_ANALYSIS_LOAD_OUTPUT_TYPES',
            load_output_result[
                'records']['T120_ANALYSIS'],
            load_output_result[
                'records']['T360_ANALYSIS']))

    print('CROSS_MODEL_EXACT_DIFFERENCES_ARE_'
          'PREFLIGHT_FINDINGS_NOT_AUTOMATIC_FAILURE=YES')
    print('CROSS_MODEL_TYPE_SPECIFIC_COMPARISON_END')

    return {
        'native_amplitude_match':
            native_amplitude_match,
        'analysis_amplitude_match':
            analysis_amplitude_match,
        'native_step_match':
            native_step_match,
        'analysis_step_match':
            analysis_step_match,
        'native_bc_match':
            native_bc_match,
        'analysis_bc_match':
            analysis_bc_match,
        'native_state_match':
            native_state_match,
        'analysis_state_match':
            analysis_state_match,
        'native_load_output_match':
            native_load_output_match,
        'analysis_load_output_match':
            analysis_load_output_match,
        'required_contract': True,
    }


def evaluate_preflight_contracts(
        inventory_lock_result,
        amplitude_result,
        step_result,
        boundary_condition_result,
        state_result,
        load_output_result,
        comparison_result):

    set_context(
        'EVALUATE_MODULE_6_PART_A_PREFLIGHT_CONTRACTS',
        'AuditContract',
        'NONE',
        'NONE',
        'NONE',
        'NONE')

    required_contracts_pass = (
        inventory_lock_result[
            'required_contract'] and
        amplitude_result[
            'required_contract'] and
        step_result[
            'required_contract'] and
        boundary_condition_result[
            'required_contract'] and
        state_result[
            'required_contract'] and
        load_output_result[
            'required_contract'] and
        comparison_result[
            'required_contract'])

    print('MODULE_6_PART_A_CONTRACT_SUMMARY_BEGIN')
    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        inventory_lock_result[
            'required_contract']))
    print('AMPLITUDE_MEMBER_CONTRACT=%s' % yes_no(
        amplitude_result[
            'required_contract']))
    print('STEP_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        step_result[
            'required_contract']))
    print('DISPLACEMENT_BC_DIRECT_MEMBER_CONTRACT=%s' % yes_no(
        boundary_condition_result[
            'required_contract']))
    print('DISPLACEMENT_BC_BUCKLECASE_DIRECT_MEMBER_CONTRACT='
          'DEFERRED_AFTER_RUNTIME_ATTRIBUTEERROR')
    print('STEP_STATE_REPOSITORY_RUNTIME_TYPE_CONTRACT=%s' % yes_no(
        state_result[
            'required_contract']))
    print('STEP_STATE_REPOSITORY_APPLICABILITY_CONTRACT=YES')
    print('INITIAL_STEP_OUTPUT_REQUEST_STATE_REPOSITORIES_SKIPPED=YES')
    print('STEP_STATE_VALUE_MEMBER_CONTRACT='
          'DEFERRED_TO_TYPE_SPECIFIC_PREFLIGHT')
    print('LOAD_OUTPUT_OBJECT_TYPE_CONTRACT=%s' % yes_no(
        load_output_result[
            'required_contract']))
    print('CROSS_MODEL_COMPARISON_COMPLETED=%s' % yes_no(
        comparison_result[
            'required_contract']))
    print('T120_T360_NATIVE_AMPLITUDE_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'native_amplitude_match']))
    print('T120_T360_ANALYSIS_AMPLITUDE_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'analysis_amplitude_match']))
    print('T120_T360_NATIVE_STEP_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'native_step_match']))
    print('T120_T360_ANALYSIS_STEP_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'analysis_step_match']))
    print('T120_T360_NATIVE_BC_DIRECT_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'native_bc_match']))
    print('T120_T360_ANALYSIS_BC_DIRECT_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'analysis_bc_match']))
    print('T120_T360_NATIVE_STEP_STATE_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'native_state_match']))
    print('T120_T360_ANALYSIS_STEP_STATE_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'analysis_state_match']))
    print('T120_T360_NATIVE_LOAD_OUTPUT_TYPE_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'native_load_output_match']))
    print('T120_T360_ANALYSIS_LOAD_OUTPUT_TYPE_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'analysis_load_output_match']))
    print('CROSS_MODEL_EXACT_DIFFERENCES_ARE_'
          'PREFLIGHT_FINDINGS_NOT_AUTOMATIC_FAILURE=YES')
    print('MODULE_6_PART_A_REQUIRED_CONTRACTS_PASS=%s' % yes_no(
        required_contracts_pass))
    print('MODULE_6_STATE_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_GENERATION_AUTHORIZED=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('OPEN_EVIDENCE_BOUNDARY_1='
          'DISPLACEMENT_BC_DOF_VALUES_REQUIRE_'
          'STATE_TYPE_SPECIFIC_MEMBER_AUDIT')
    print('OPEN_EVIDENCE_BOUNDARY_2='
          'LOAD_MAGNITUDES_REQUIRE_LOAD_STATE_'
          'TYPE_SPECIFIC_MEMBER_AUDIT')
    print('OPEN_EVIDENCE_BOUNDARY_3='
          'HISTORY_OUTPUT_PROPAGATION_VALUES_REQUIRE_'
          'STATE_TYPE_SPECIFIC_MEMBER_AUDIT')
    print('OPEN_EVIDENCE_BOUNDARY_4='
          'CONSTRAINT_INTERACTION_CONTACT_PROPERTY_'
          'MEMBERS_REQUIRE_PART_B')
    print('NEXT_STEP='
          'GENERATE_MODULE_6_STATE_TYPE_SPECIFIC_'
          'MEMBER_PREFLIGHT_FROM_RUNTIME_TYPES')
    print('MODULE_6_PART_A_CONTRACT_SUMMARY_END')

    return required_contracts_pass


def print_header():
    print('MODULE_6_STEP_BC_LOAD_OUTPUT_STATE_TYPE_'
          'PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
          'LOAD_OUTPUT_CONTRACT')
    print('PREFLIGHT_PART=PART_A')
    print('PROBE_SCOPE='
          'AMPLITUDE_STEP_DISPLACEMENT_BC_DIRECT_MEMBERS_'
          'PLUS_STEP_STATE_RUNTIME_TYPES_ONLY')
    print('PREVIOUS_PREFLIGHT_STATE='
          'MODULE_6_ANALYSIS_ARCHITECTURE_TYPE_'
          'INVENTORY_PREFLIGHT_REVISION_1_PASS')
    print('REVISION_1_RUNTIME_STATE='
          'FAILED_SAFE_AT_DISPLACEMENTBC_BUCKLECASE_'
          'DIRECT_MEMBER')
    print('REVISION_2_RUNTIME_STATE='
          'FAILED_SAFE_AT_DISPLACEMENTBCSTATE_'
          'AMPLITUDESTATE_FOR_CREATED_INITIAL_STATE')
    print('REVISION_3_RUNTIME_STATE='
          'FAILED_SAFE_AT_INITIALSTEP_'
          'FIELDOUTPUTREQUESTSTATE_ATTRIBUTE')
    print('REVISION_4_CORRECTION='
          'STEP_TYPE_SPECIFIC_STATE_REPOSITORY_'
          'APPLICABILITY_LOCK')
    print('READ_ONLY_AUDIT=YES')
    print('DISPLACEMENT_BC_DIRECT_DOF_MEMBERS_EXPECTED=NO')
    print('DISPLACEMENT_BC_DOF_VALUES_SOURCE='
          'BOUNDARY_CONDITION_STATE_TYPE_SPECIFIC_MEMBERS')
    print('DISPLACEMENT_BC_BUCKLECASE_DIRECT_MEMBER_EXPECTED=NO')
    print('DISPLACEMENT_BC_BUCKLECASE_RUNTIME_EVIDENCE='
          'REVISION_1_ATTRIBUTEERROR_ON_TARGET_R2019X')
    print('DISPLACEMENT_BC_BUCKLECASE_ABSENCE_IS_MODEL_FAILURE=NO')
    print('BOUNDARY_CONDITION_STATE_COMMON_MEMBER_'
          'AUDIT_INCLUDED=NO')
    print('FIELD_OUTPUT_REQUEST_STATE_FULL_PUBLIC_MEMBER_'
          'AUDIT_INCLUDED=NO')
    print('ALL_STEP_STATE_REPOSITORIES_TYPE_ONLY=YES')
    print('INITIAL_STEP_OUTPUT_REQUEST_STATE_REPOSITORIES_'
          'APPLICABLE=NO')
    print('ANALYSIS_STEP_OUTPUT_REQUEST_STATE_REPOSITORIES_'
          'APPLICABLE=YES')
    print('HISTORY_OUTPUT_REQUEST_STATE_TYPE_ONLY=YES')
    print('LOAD_STATE_TYPE_ONLY=YES')
    print('INTERACTION_STATE_TYPE_ONLY=YES')
    print('REGION_EXPECTED_SIGNATURE='
          '__builtin__.tuple[5](str,str,int,int,int)')
    print('REGION_RESOLUTION_REPOSITORIES='
          'ASSEMBLY_SETS_ALLSETS_ALLINTERNALSETS_'
          'SURFACES_ALLSURFACES_ALLINTERNALSURFACES')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('ASSEMBLY_MODIFICATION_ATTEMPTED=NO')
    print('STEP_MODIFICATION_ATTEMPTED=NO')
    print('BOUNDARY_CONDITION_MODIFICATION_ATTEMPTED=NO')
    print('LOAD_MODIFICATION_ATTEMPTED=NO')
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

    print('MODULE_6_STEP_BC_LOAD_OUTPUT_STATE_TYPE_'
          'PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('MODULE_6_PART_A_REQUIRED_CONTRACTS_PASS=%s' % yes_no(
        required_contracts_pass))
    print('MODULE_6_STATE_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_GENERATION_AUTHORIZED=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contracts_pass))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_6_STEP_BC_LOAD_OUTPUT_STATE_TYPE_'
          'PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_6_STEP_BC_LOAD_OUTPUT_STATE_TYPE_'
          'PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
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

        inventory_lock_result = (
            validate_inventory_lock())
        amplitude_result = (
            audit_amplitude_members())
        step_result = (
            audit_step_type_specific_members())
        boundary_condition_result = (
            audit_displacement_bc_direct_members())
        state_result = (
            audit_step_state_repositories())
        load_output_result = (
            audit_model_load_and_output_object_types())
        comparison_result = (
            audit_cross_model_type_specific_comparisons(
                amplitude_result,
                step_result,
                boundary_condition_result,
                state_result,
                load_output_result))

        required_contracts_pass = (
            evaluate_preflight_contracts(
                inventory_lock_result,
                amplitude_result,
                step_result,
                boundary_condition_result,
                state_result,
                load_output_result,
                comparison_result))

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_6_PART_A_FINAL_STATUS='
                  'SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not required_contracts_pass:
            raise AuditContractError(
                'MODULE_6_PART_A_REQUIRED_'
                'RUNTIME_CONTRACT_FAILED')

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
            'PASS' if read_only_pass else 'FAIL'))
        print('MODULE_6_PART_A_FINAL_STATUS=FAILED')
        print('MODULE_6_STATE_TYPE_SPECIFIC_MEMBER_'
              'PREFLIGHT_GENERATION_AUTHORIZED=NO')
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

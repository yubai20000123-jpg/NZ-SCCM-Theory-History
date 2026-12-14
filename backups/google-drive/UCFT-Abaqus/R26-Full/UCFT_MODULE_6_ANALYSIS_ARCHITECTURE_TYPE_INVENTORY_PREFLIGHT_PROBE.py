# -*- coding: ascii -*-

from abaqus import *
from abaqusConstants import *
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_ANALYSIS_ARCHITECTURE_TYPE_'
    'INVENTORY_PREFLIGHT_PROBE.py')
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

MODEL_REPOSITORY_NAMES = (
    'amplitudes',
    'analyticalFields',
    'discreteFields',
    'boundaryConditions',
    'constraints',
    'predefinedFields',
    'interactions',
    'interactionProperties',
    'contactControls',
    'contactInitializations',
    'contactStabilizations',
    'loads',
    'steps',
    'adaptiveMeshConstraints',
    'adaptiveMeshControls',
    'remeshingRules',
    'timePoints',
    'filters',
    'integratedOutputSections',
    'fieldOutputRequests',
    'historyOutputRequests',
)

ASSEMBLY_REPOSITORY_NAMES = (
    'instances',
    'modelInstances',
    'features',
    'surfaces',
    'allSurfaces',
    'allInternalSurfaces',
    'sets',
    'allSets',
    'allInternalSets',
    'skins',
    'stringers',
    'referencePoints',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_REPOSITORY_NAME = 'NONE'
CURRENT_OBJECT_KEY = 'NONE'


class AuditContractError(Exception):
    pass


def set_context(
        stage,
        object_type,
        model_name,
        repository_name,
        object_key):

    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_REPOSITORY_NAME
    global CURRENT_OBJECT_KEY

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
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


def model_repository(
        model,
        repository_name):

    if repository_name == 'amplitudes':
        return model.amplitudes

    if repository_name == 'analyticalFields':
        return model.analyticalFields

    if repository_name == 'discreteFields':
        return model.discreteFields

    if repository_name == 'boundaryConditions':
        return model.boundaryConditions

    if repository_name == 'constraints':
        return model.constraints

    if repository_name == 'predefinedFields':
        return model.predefinedFields

    if repository_name == 'interactions':
        return model.interactions

    if repository_name == 'interactionProperties':
        return model.interactionProperties

    if repository_name == 'contactControls':
        return model.contactControls

    if repository_name == 'contactInitializations':
        return model.contactInitializations

    if repository_name == 'contactStabilizations':
        return model.contactStabilizations

    if repository_name == 'loads':
        return model.loads

    if repository_name == 'steps':
        return model.steps

    if repository_name == 'adaptiveMeshConstraints':
        return model.adaptiveMeshConstraints

    if repository_name == 'adaptiveMeshControls':
        return model.adaptiveMeshControls

    if repository_name == 'remeshingRules':
        return model.remeshingRules

    if repository_name == 'timePoints':
        return model.timePoints

    if repository_name == 'filters':
        return model.filters

    if repository_name == 'integratedOutputSections':
        return model.integratedOutputSections

    if repository_name == 'fieldOutputRequests':
        return model.fieldOutputRequests

    if repository_name == 'historyOutputRequests':
        return model.historyOutputRequests

    raise AuditContractError(
        'UNSUPPORTED_MODEL_REPOSITORY_NAME')


def assembly_repository(
        assembly,
        repository_name):

    if repository_name == 'instances':
        return assembly.instances

    if repository_name == 'modelInstances':
        return assembly.modelInstances

    if repository_name == 'features':
        return assembly.features

    if repository_name == 'surfaces':
        return assembly.surfaces

    if repository_name == 'allSurfaces':
        return assembly.allSurfaces

    if repository_name == 'allInternalSurfaces':
        return assembly.allInternalSurfaces

    if repository_name == 'sets':
        return assembly.sets

    if repository_name == 'allSets':
        return assembly.allSets

    if repository_name == 'allInternalSets':
        return assembly.allInternalSets

    if repository_name == 'skins':
        return assembly.skins

    if repository_name == 'stringers':
        return assembly.stringers

    if repository_name == 'referencePoints':
        return assembly.referencePoints

    raise AuditContractError(
        'UNSUPPORTED_ASSEMBLY_REPOSITORY_NAME')


def capture_snapshot():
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
        'assembly_repositories': {},
    }

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        model_snapshot = {}
        assembly_snapshot = {}

        repository_index = 0

        while repository_index < len(
                MODEL_REPOSITORY_NAMES):

            repository_name = (
                MODEL_REPOSITORY_NAMES[
                    repository_index])
            repository = model_repository(
                model,
                repository_name)
            model_snapshot[
                repository_name] = (
                    repository_signature(
                        repository))
            repository_index += 1

        repository_index = 0

        while repository_index < len(
                ASSEMBLY_REPOSITORY_NAMES):

            repository_name = (
                ASSEMBLY_REPOSITORY_NAMES[
                    repository_index])
            repository = assembly_repository(
                model.rootAssembly,
                repository_name)
            assembly_snapshot[
                repository_name] = (
                    repository_signature(
                        repository))
            repository_index += 1

        snapshot['model_repositories'][
            model_label] = model_snapshot
        snapshot['assembly_repositories'][
            model_label] = assembly_snapshot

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
    assembly_repositories_unchanged = (
        before_snapshot[
            'assembly_repositories'] ==
        after_snapshot[
            'assembly_repositories'])

    read_only_pass = (
        model_names_unchanged and
        job_names_unchanged and
        mdb_path_unchanged and
        working_directory_unchanged and
        model_repositories_unchanged and
        assembly_repositories_unchanged)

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
    print('AUDITED_ASSEMBLY_REPOSITORIES_UNCHANGED=%s' % yes_no(
        assembly_repositories_unchanged))
    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if read_only_pass else 'FAIL'))

    return read_only_pass


def validate_exact_targets():
    set_context(
        'EXACT_TARGET_VALIDATION',
        'Mdb',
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


def inventory_repository(
        scope_label,
        model_label,
        model_name,
        repository_name,
        repository):

    set_context(
        'INVENTORY_REPOSITORY',
        scope_label,
        model_name,
        repository_name,
        'NONE')

    keys = sorted_repository_keys(
        repository)
    type_counts = {}
    records = []
    index = 0

    print('REPOSITORY_INVENTORY_RECORD_BEGIN')
    print('SCOPE=%s' % scope_label)
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('REPOSITORY_NAME=%s' % (
        repository_name))
    print('REPOSITORY_RUNTIME_TYPE=%s' % (
        type_qualified_name(repository)))
    print('OBJECT_COUNT=%d' % len(keys))
    print('OBJECT_KEYS=%s' % (
        sequence_text(
            text_key_sequence(keys))))

    while index < len(keys):
        key = keys[index]
        value = repository[key]
        runtime_type = type_name(value)
        qualified_type = type_qualified_name(
            value)

        set_context(
            'READ_REPOSITORY_OBJECT_TYPE',
            scope_label,
            model_name,
            repository_name,
            key_text(key))

        type_counts[runtime_type] = (
            type_counts.get(
                runtime_type, 0) + 1)
        record = (
            key_text(key),
            qualified_type,
        )
        records.append(record)

        print('REPOSITORY_OBJECT='
              '%s|%s|%s|%s|%s' % (
                  scope_label,
                  model_label,
                  repository_name,
                  key_text(key),
                  qualified_type,
              ))
        index += 1

    print('RUNTIME_TYPE_COUNTS=%s' % (
        type_count_text(type_counts)))
    print('REPOSITORY_INVENTORY_RECORD_END')

    return {
        'keys': text_key_sequence(keys),
        'signature': tuple(records),
        'count': len(keys),
        'type_counts': type_counts,
    }


def audit_model_repository_inventory():
    set_context(
        'AUDIT_MODEL_REPOSITORY_INVENTORY',
        'ModelRepositories',
        'NONE',
        'NONE',
        'NONE')

    print('MODEL_REPOSITORY_INVENTORY_AUDIT_BEGIN')

    records = {}
    all_repositories_read = True
    all_object_types_nonempty = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        model_records = {}
        repository_index = 0

        print('MODEL_REPOSITORY_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while repository_index < len(
                MODEL_REPOSITORY_NAMES):

            repository_name = (
                MODEL_REPOSITORY_NAMES[
                    repository_index])
            repository = model_repository(
                model,
                repository_name)
            record = inventory_repository(
                'MODEL',
                model_label,
                model_name,
                repository_name,
                repository)
            model_records[
                repository_name] = record

            record_index = 0

            while record_index < len(
                    record['signature']):

                if not record[
                        'signature'][
                            record_index][1]:
                    all_object_types_nonempty = False

                record_index += 1

            repository_index += 1

        records[model_label] = (
            model_records)

        print('MODEL_REPOSITORY_GROUP_END')

    required_contract = (
        all_repositories_read and
        all_object_types_nonempty)

    print('ALL_MODEL_REPOSITORIES_READ=%s' % yes_no(
        all_repositories_read))
    print('ALL_MODEL_REPOSITORY_OBJECT_TYPES_NONEMPTY=%s' % yes_no(
        all_object_types_nonempty))
    print('MODEL_REPOSITORY_INVENTORY_CONTRACT=%s' % yes_no(
        required_contract))
    print('MODEL_REPOSITORY_INVENTORY_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            required_contract,
    }


def audit_assembly_repository_inventory():
    set_context(
        'AUDIT_ASSEMBLY_REPOSITORY_INVENTORY',
        'AssemblyRepositories',
        'NONE',
        'NONE',
        'NONE')

    print('ASSEMBLY_REPOSITORY_INVENTORY_AUDIT_BEGIN')

    records = {}
    all_repositories_read = True
    all_object_types_nonempty = True
    part_model_instance_separation_audited = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        assembly = model.rootAssembly
        assembly_records = {}
        repository_index = 0

        print('ASSEMBLY_REPOSITORY_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while repository_index < len(
                ASSEMBLY_REPOSITORY_NAMES):

            repository_name = (
                ASSEMBLY_REPOSITORY_NAMES[
                    repository_index])
            repository = assembly_repository(
                assembly,
                repository_name)
            record = inventory_repository(
                'ASSEMBLY',
                model_label,
                model_name,
                repository_name,
                repository)
            assembly_records[
                repository_name] = record

            record_index = 0

            while record_index < len(
                    record['signature']):

                if not record[
                        'signature'][
                            record_index][1]:
                    all_object_types_nonempty = False

                record_index += 1

            repository_index += 1

        instance_names = set(
            assembly_records[
                'instances']['keys'])
        model_instance_names = set(
            assembly_records[
                'modelInstances']['keys'])
        overlap = tuple(sorted(
            instance_names.intersection(
                model_instance_names)))

        print('PART_INSTANCE_COUNT=%d' % (
            assembly_records[
                'instances']['count']))
        print('MODEL_INSTANCE_COUNT=%d' % (
            assembly_records[
                'modelInstances']['count']))
        print('INSTANCE_REPOSITORY_NAME_OVERLAP=%s' % (
            sequence_text(overlap)))
        print('PART_AND_MODEL_INSTANCE_REPOSITORIES_'
              'SEPARATELY_AUDITED=YES')

        records[model_label] = (
            assembly_records)

        print('ASSEMBLY_REPOSITORY_GROUP_END')

    required_contract = (
        all_repositories_read and
        all_object_types_nonempty and
        part_model_instance_separation_audited)

    print('ALL_ASSEMBLY_REPOSITORIES_READ=%s' % yes_no(
        all_repositories_read))
    print('ALL_ASSEMBLY_REPOSITORY_OBJECT_TYPES_NONEMPTY=%s' % yes_no(
        all_object_types_nonempty))
    print('PART_MODEL_INSTANCE_SEPARATION_AUDITED=%s' % yes_no(
        part_model_instance_separation_audited))
    print('ASSEMBLY_REPOSITORY_INVENTORY_CONTRACT=%s' % yes_no(
        required_contract))
    print('ASSEMBLY_REPOSITORY_INVENTORY_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            required_contract,
    }


def audit_step_base_members(
        model_repository_result):

    set_context(
        'AUDIT_STEP_BASE_MEMBERS',
        'Step',
        'NONE',
        'steps',
        'NONE')

    print('STEP_BASE_MEMBER_AUDIT_BEGIN')

    all_step_base_members_read = True
    all_step_names_match_keys = True
    records = {}

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        step_keys = sorted_repository_keys(
            model.steps)
        model_records = []
        index = 0

        print('MODEL_STEP_BASE_MEMBER_GROUP_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('STEP_COUNT=%d' % len(step_keys))
        print('STEP_KEYS=%s' % (
            sequence_text(
                text_key_sequence(
                    step_keys))))

        while index < len(step_keys):
            step_key = step_keys[index]
            step_object = model.steps[
                step_key]

            set_context(
                'READ_STEP_BASE_MEMBERS',
                'Step',
                model_name,
                'steps',
                key_text(step_key))

            name_member = str(
                step_object.name)
            procedure_type = str(
                step_object.procedureType)
            suppressed = str(
                step_object.suppressed)
            explicit = str(
                step_object.explicit)
            perturbation = str(
                step_object.perturbation)
            nonmechanical = str(
                step_object.nonmechanical)
            name_match = (
                name_member ==
                key_text(step_key))

            print('STEP_BASE_MEMBER_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('MODEL_NAME=%s' % model_name)
            print('STEP_KEY=%s' % (
                key_text(step_key)))
            print('STEP_RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    step_object)))
            print('STEP_NAME_MEMBER=%s' % (
                name_member))
            print('STEP_NAME_MATCHES_KEY=%s' % yes_no(
                name_match))
            print('PROCEDURE_TYPE=%s' % (
                procedure_type))
            print('SUPPRESSED=%s' % (
                suppressed))
            print('EXPLICIT=%s' % explicit)
            print('PERTURBATION=%s' % (
                perturbation))
            print('NONMECHANICAL=%s' % (
                nonmechanical))
            print('STEP_BASE_MEMBER_RECORD_END')

            model_records.append(
                (
                    key_text(step_key),
                    type_qualified_name(
                        step_object),
                    name_member,
                    procedure_type,
                    suppressed,
                    explicit,
                    perturbation,
                    nonmechanical,
                ))

            if not name_match:
                all_step_names_match_keys = False

            index += 1

        records[model_label] = tuple(
            model_records)

        print('MODEL_STEP_BASE_MEMBER_GROUP_END')

    required_contract = (
        all_step_base_members_read and
        all_step_names_match_keys)

    print('ALL_STEP_BASE_MEMBERS_READ=%s' % yes_no(
        all_step_base_members_read))
    print('ALL_STEP_NAMES_MATCH_REPOSITORY_KEYS=%s' % yes_no(
        all_step_names_match_keys))
    print('STEP_BASE_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('STEP_BASE_MEMBER_AUDIT_END')

    return {
        'records': records,
        'required_contract':
            required_contract,
    }


def compare_repository_pair(
        comparison_label,
        left_records,
        right_records,
        repository_names):

    print('CROSS_MODEL_REPOSITORY_PAIR_BEGIN')
    print('COMPARISON_LABEL=%s' % (
        comparison_label))

    exact_all = True
    shared_type_all = True
    repository_index = 0

    while repository_index < len(
            repository_names):

        repository_name = (
            repository_names[
                repository_index])
        left_signature = (
            left_records[
                repository_name][
                    'signature'])
        right_signature = (
            right_records[
                repository_name][
                    'signature'])

        exact_match = (
            left_signature ==
            right_signature)

        left_type_map = {}
        right_type_map = {}

        record_index = 0

        while record_index < len(
                left_signature):
            record = left_signature[
                record_index]
            left_type_map[
                record[0]] = record[1]
            record_index += 1

        record_index = 0

        while record_index < len(
                right_signature):
            record = right_signature[
                record_index]
            right_type_map[
                record[0]] = record[1]
            record_index += 1

        left_names = set(
            left_type_map.keys())
        right_names = set(
            right_type_map.keys())
        shared_names = tuple(sorted(
            left_names.intersection(
                right_names)))
        left_only = tuple(sorted(
            left_names.difference(
                right_names)))
        right_only = tuple(sorted(
            right_names.difference(
                left_names)))

        shared_type_match = True
        shared_index = 0

        while shared_index < len(
                shared_names):
            name = shared_names[
                shared_index]

            if left_type_map[name] != (
                    right_type_map[name]):
                shared_type_match = False

            shared_index += 1

        print('REPOSITORY_COMPARISON='
              '%s|EXACT_NAME_TYPE_MATCH=%s|'
              'SHARED_TYPE_MATCH=%s|'
              'SHARED_NAMES=%s|'
              'LEFT_ONLY_NAMES=%s|'
              'RIGHT_ONLY_NAMES=%s' % (
                  repository_name,
                  yes_no(exact_match),
                  yes_no(shared_type_match),
                  sequence_text(
                      shared_names),
                  sequence_text(
                      left_only),
                  sequence_text(
                      right_only),
              ))

        if not exact_match:
            exact_all = False

        if not shared_type_match:
            shared_type_all = False

        repository_index += 1

    print('EXACT_ALL_REPOSITORIES_MATCH=%s' % yes_no(
        exact_all))
    print('SHARED_OBJECT_TYPES_MATCH_ACROSS_ALL_'
          'REPOSITORIES=%s' % yes_no(
              shared_type_all))
    print('CROSS_MODEL_DIFFERENCE_IS_INVENTORY_'
          'FINDING_NOT_AUTOMATIC_FAILURE=YES')
    print('CROSS_MODEL_REPOSITORY_PAIR_END')

    return {
        'exact_all': exact_all,
        'shared_type_all':
            shared_type_all,
    }


def audit_cross_model_comparisons(
        model_repository_result,
        assembly_repository_result,
        step_result):

    set_context(
        'AUDIT_CROSS_MODEL_COMPARISONS',
        'Comparison',
        'NONE',
        'NONE',
        'NONE')

    print('CROSS_MODEL_INVENTORY_COMPARISON_BEGIN')

    model_records = (
        model_repository_result[
            'records'])
    assembly_records = (
        assembly_repository_result[
            'records'])

    native_model_result = (
        compare_repository_pair(
            'T120_NATIVE_VS_T360_NATIVE_MODEL',
            model_records['T120_NATIVE'],
            model_records['T360_NATIVE'],
            MODEL_REPOSITORY_NAMES))

    analysis_model_result = (
        compare_repository_pair(
            'T120_ANALYSIS_VS_T360_ANALYSIS_MODEL',
            model_records['T120_ANALYSIS'],
            model_records['T360_ANALYSIS'],
            MODEL_REPOSITORY_NAMES))

    native_assembly_result = (
        compare_repository_pair(
            'T120_NATIVE_VS_T360_NATIVE_ASSEMBLY',
            assembly_records['T120_NATIVE'],
            assembly_records['T360_NATIVE'],
            ASSEMBLY_REPOSITORY_NAMES))

    analysis_assembly_result = (
        compare_repository_pair(
            'T120_ANALYSIS_VS_T360_ANALYSIS_ASSEMBLY',
            assembly_records['T120_ANALYSIS'],
            assembly_records['T360_ANALYSIS'],
            ASSEMBLY_REPOSITORY_NAMES))

    native_step_exact_match = (
        step_result['records'][
            'T120_NATIVE'] ==
        step_result['records'][
            'T360_NATIVE'])
    analysis_step_exact_match = (
        step_result['records'][
            'T120_ANALYSIS'] ==
        step_result['records'][
            'T360_ANALYSIS'])

    print('T120_T360_NATIVE_STEP_BASE_SIGNATURE_MATCH=%s' % yes_no(
        native_step_exact_match))
    print('T120_T360_ANALYSIS_STEP_BASE_SIGNATURE_MATCH=%s' % yes_no(
        analysis_step_exact_match))
    print('CROSS_MODEL_INVENTORY_COMPARISON_END')

    return {
        'native_model_exact':
            native_model_result[
                'exact_all'],
        'analysis_model_exact':
            analysis_model_result[
                'exact_all'],
        'native_assembly_exact':
            native_assembly_result[
                'exact_all'],
        'analysis_assembly_exact':
            analysis_assembly_result[
                'exact_all'],
        'native_step_exact':
            native_step_exact_match,
        'analysis_step_exact':
            analysis_step_exact_match,
        'required_contract': True,
    }


def evaluate_preflight_contracts(
        model_repository_result,
        assembly_repository_result,
        step_result,
        comparison_result):

    set_context(
        'EVALUATE_MODULE_6_PREFLIGHT_CONTRACTS',
        'AuditContract',
        'NONE',
        'NONE',
        'NONE')

    required_contracts_pass = (
        model_repository_result[
            'required_contract'] and
        assembly_repository_result[
            'required_contract'] and
        step_result[
            'required_contract'] and
        comparison_result[
            'required_contract'])

    print('MODULE_6_PREFLIGHT_CONTRACT_SUMMARY_BEGIN')
    print('MODEL_REPOSITORY_INVENTORY_CONTRACT=%s' % yes_no(
        model_repository_result[
            'required_contract']))
    print('ASSEMBLY_REPOSITORY_INVENTORY_CONTRACT=%s' % yes_no(
        assembly_repository_result[
            'required_contract']))
    print('STEP_BASE_MEMBER_CONTRACT=%s' % yes_no(
        step_result[
            'required_contract']))
    print('CROSS_MODEL_COMPARISON_COMPLETED=%s' % yes_no(
        comparison_result[
            'required_contract']))
    print('T120_T360_NATIVE_MODEL_REPOSITORY_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'native_model_exact']))
    print('T120_T360_ANALYSIS_MODEL_REPOSITORY_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'analysis_model_exact']))
    print('T120_T360_NATIVE_ASSEMBLY_REPOSITORY_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'native_assembly_exact']))
    print('T120_T360_ANALYSIS_ASSEMBLY_REPOSITORY_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'analysis_assembly_exact']))
    print('T120_T360_NATIVE_STEP_BASE_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'native_step_exact']))
    print('T120_T360_ANALYSIS_STEP_BASE_EXACT_MATCH=%s' % yes_no(
        comparison_result[
            'analysis_step_exact']))
    print('CROSS_MODEL_EXACT_DIFFERENCES_ARE_'
          'INVENTORY_FINDINGS_NOT_AUTOMATIC_FAILURE=YES')
    print('MODULE_6_PREFLIGHT_REQUIRED_RUNTIME_'
          'CONTRACTS_PASS=%s' % yes_no(
              required_contracts_pass))
    print('TYPE_SPECIFIC_MEMBER_PREFLIGHT_AUTHORIZED=%s' % yes_no(
        required_contracts_pass))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('OPEN_EVIDENCE_BOUNDARY_1='
          'OBJECT_TYPE_SPECIFIC_MEMBERS_NOT_YET_AUDITED')
    print('OPEN_EVIDENCE_BOUNDARY_2='
          'REGION_TUPLE_AND_STEP_STATE_MEMBERS_NOT_YET_AUDITED')
    print('OPEN_EVIDENCE_BOUNDARY_3='
          'INTERACTION_PROPERTY_SUBOPTIONS_NOT_YET_AUDITED')
    print('OPEN_EVIDENCE_BOUNDARY_4='
          'LOAD_BC_CONSTRAINT_INTERACTION_PHYSICAL_'
          'CORRECTNESS_NOT_YET_ADJUDICATED')
    print('NEXT_STEP='
          'GENERATE_MODULE_6_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_AFTER_RUNTIME_INVENTORY_PASS')
    print('MODULE_6_PREFLIGHT_CONTRACT_SUMMARY_END')

    return required_contracts_pass


def print_header():
    print('MODULE_6_ANALYSIS_ARCHITECTURE_TYPE_'
          'INVENTORY_PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
          'LOAD_OUTPUT_CONTRACT')
    print('PROBE_SCOPE='
          'MODEL_AND_ASSEMBLY_REPOSITORY_RUNTIME_TYPES_'
          'PLUS_COMMON_STEP_BASE_MEMBERS')
    print('PREVIOUS_MODULE_STATE='
          'MODULE_1_MODULE_2_MODULE_3_MODULE_4_MODULE_5_PASS')
    print('READ_ONLY_AUDIT=YES')
    print('OFFICIAL_MODEL_REPOSITORIES_AUDITED=%s' % (
        sequence_text(
            MODEL_REPOSITORY_NAMES)))
    print('OFFICIAL_ASSEMBLY_REPOSITORIES_AUDITED=%s' % (
        sequence_text(
            ASSEMBLY_REPOSITORY_NAMES)))
    print('PARTINSTANCE_AND_MODELINSTANCE_REPOSITORIES_'
          'SEPARATELY_AUDITED=YES')
    print('STEP_COMMON_MEMBERS_AUDITED='
          'name;procedureType;suppressed;explicit;'
          'perturbation;nonmechanical')
    print('TYPE_SPECIFIC_MEMBER_ACCESS_ATTEMPTED=NO')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('ASSEMBLY_MODIFICATION_ATTEMPTED=NO')
    print('STEP_MODIFICATION_ATTEMPTED=NO')
    print('INTERACTION_MODIFICATION_ATTEMPTED=NO')
    print('CONSTRAINT_MODIFICATION_ATTEMPTED=NO')
    print('LOAD_MODIFICATION_ATTEMPTED=NO')
    print('BOUNDARY_CONDITION_MODIFICATION_ATTEMPTED=NO')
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

    print('MODULE_6_ANALYSIS_ARCHITECTURE_TYPE_'
          'INVENTORY_PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('MODULE_6_PREFLIGHT_REQUIRED_RUNTIME_'
          'CONTRACTS_PASS=%s' % yes_no(
              required_contracts_pass))
    print('TYPE_SPECIFIC_MEMBER_PREFLIGHT_AUTHORIZED=%s' % yes_no(
        required_contracts_pass))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_6_ANALYSIS_ARCHITECTURE_TYPE_'
          'INVENTORY_PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_6_ANALYSIS_ARCHITECTURE_TYPE_'
          'INVENTORY_PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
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

        model_repository_result = (
            audit_model_repository_inventory())
        assembly_repository_result = (
            audit_assembly_repository_inventory())
        step_result = (
            audit_step_base_members(
                model_repository_result))
        comparison_result = (
            audit_cross_model_comparisons(
                model_repository_result,
                assembly_repository_result,
                step_result))

        required_contracts_pass = (
            evaluate_preflight_contracts(
                model_repository_result,
                assembly_repository_result,
                step_result,
                comparison_result))

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_6_PREFLIGHT_FINAL_STATUS='
                  'SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not required_contracts_pass:
            raise AuditContractError(
                'MODULE_6_PREFLIGHT_REQUIRED_'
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
        print('MODULE_6_PREFLIGHT_FINAL_STATUS=FAILED')
        print('TYPE_SPECIFIC_MEMBER_PREFLIGHT_AUTHORIZED=NO')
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

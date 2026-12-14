# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_STATE_SOURCE_EVIDENCE_'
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

SOURCE_KEYWORD_NAMES = (
    'AMPLITUDE',
    'BOUNDARY',
    'CLOAD',
    'DLOAD',
    'DSLOAD',
    'OUTPUT',
    'FIELD OUTPUT',
    'HISTORY OUTPUT',
    'NODE OUTPUT',
    'ELEMENT OUTPUT',
    'NODE PRINT',
    'ELEMENT PRINT',
)

LOAD_KEYWORD_NAMES = (
    'CLOAD',
    'DLOAD',
    'DSLOAD',
)

OUTPUT_KEYWORD_NAMES = (
    'OUTPUT',
    'FIELD OUTPUT',
    'HISTORY OUTPUT',
    'NODE OUTPUT',
    'ELEMENT OUTPUT',
    'NODE PRINT',
    'ELEMENT PRINT',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MEMBER_NAME = 'NONE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_BLOCK_INDEX = -1


class AuditContractError(Exception):
    pass


def set_context(
        stage,
        member_name,
        object_type,
        model_name,
        block_index):

    global CURRENT_STAGE
    global CURRENT_MEMBER_NAME
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_BLOCK_INDEX

    CURRENT_STAGE = stage
    CURRENT_MEMBER_NAME = member_name
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_BLOCK_INDEX = block_index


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


def repository_signature(repository):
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


def text_bytes(value):
    if isinstance(value, bytes):
        return value

    try:
        return value.encode('utf-8')
    except AttributeError:
        return str(value).encode('utf-8')


def sha256_text(value):
    return hashlib.sha256(
        text_bytes(value)).hexdigest()


def keyword_block_snapshot(
        keyword_block):

    blocks = keyword_block.sieBlocks
    block_hashes = []
    index = 0

    while index < len(blocks):
        block_hashes.append(
            sha256_text(
                blocks[index]))
        index += 1

    return (
        str(keyword_block.edited),
        str(keyword_block.lastSynchCount),
        len(blocks),
        tuple(block_hashes),
    )


def capture_model_snapshot(model):
    repository_names = (
        'boundaryConditions',
        'loads',
        'steps',
        'fieldOutputRequests',
        'historyOutputRequests',
    )
    repository_records = []
    index = 0

    while index < len(
            repository_names):

        repository_name = (
            repository_names[index])
        repository_records.append(
            (
                repository_name,
                repository_signature(
                    model_repository(
                        model,
                        repository_name)),
            ))
        index += 1

    return (
        tuple(repository_records),
        keyword_block_snapshot(
            model.keywordBlock),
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
    print('AUDITED_REPOSITORIES_AND_KEYWORDBLOCKS_'
          'UNCHANGED=%s' % yes_no(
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
        -1)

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
        -1)

    print('INVENTORY_LOCK_VALIDATION_BEGIN')

    all_counts_match = True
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
        expected_counts = (
            EXPECTED_MODEL_COUNTS[
                model_label])
        repository_names = list(
            expected_counts.keys())
        repository_names.sort()
        repository_index = 0

        print('MODEL_INVENTORY_LOCK_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while repository_index < len(
                repository_names):

            repository_name = (
                repository_names[
                    repository_index])
            repository = model_repository(
                model,
                repository_name)
            expected_count = (
                expected_counts[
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
                all_counts_match = False

            repository_index += 1

        print('MODEL_INVENTORY_LOCK_END')
        target_index += 1

    print('ALL_MODEL_REPOSITORY_COUNTS_MATCH=%s' % yes_no(
        all_counts_match))
    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        all_counts_match))
    print('INVENTORY_LOCK_VALIDATION_END')

    return {
        'required_contract':
            all_counts_match,
    }


def first_nonempty_line(text):
    lines = str(text).splitlines()
    index = 0

    while index < len(lines):
        stripped = lines[index].strip()

        if stripped:
            return stripped

        index += 1

    return ''


def keyword_name_from_block(block):
    first_line = first_nonempty_line(
        block)

    if not first_line.startswith('*'):
        return 'COMMENT_OR_DATA'

    keyword_line = first_line[1:]
    comma_index = keyword_line.find(',')

    if comma_index >= 0:
        keyword_line = keyword_line[
            :comma_index]

    return keyword_line.strip().upper()


def line_count(value):
    return len(
        str(value).splitlines())


def increment_count(
        counts,
        name):

    counts[name] = (
        counts.get(name, 0) + 1)


def keyword_count_text(counts):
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


def has_any_keyword(
        counts,
        names):

    index = 0

    while index < len(names):
        if counts.get(
                names[index], 0) > 0:
            return True

        index += 1

    return False


def audit_keyword_source_evidence():
    set_context(
        'AUDIT_KEYWORD_SOURCE_EVIDENCE',
        'sieBlocks',
        'KeywordBlock',
        'NONE',
        -1)

    print('KEYWORD_SOURCE_EVIDENCE_AUDIT_BEGIN')

    all_keyword_members_read = True
    all_source_classifications_complete = True
    all_target_sources_available = True
    all_required_keyword_families_present = True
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
        keyword_block = (
            model.keywordBlock)

        set_context(
            'READ_KEYWORDBLOCK_MEMBER',
            'edited',
            type_name(keyword_block),
            model_name,
            -1)
        edited = keyword_block.edited

        set_context(
            'READ_KEYWORDBLOCK_MEMBER',
            'lastSynchCount',
            type_name(keyword_block),
            model_name,
            -1)
        last_synch_count = (
            keyword_block.lastSynchCount)

        set_context(
            'READ_KEYWORDBLOCK_MEMBER',
            'sieBlocks',
            type_name(keyword_block),
            model_name,
            -1)
        blocks = keyword_block.sieBlocks

        source_available = (
            len(blocks) > 0)
        keyword_counts = {}
        source_records = []
        source_block_count = 0
        block_index = 0

        print('MODEL_KEYWORD_SOURCE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('KEYWORDBLOCK_RUNTIME_TYPE=%s' % (
            type_qualified_name(
                keyword_block)))
        print('KEYWORDBLOCK_EDITED=%s' % (
            str(edited)))
        print('KEYWORDBLOCK_LAST_SYNCH_COUNT=%s' % (
            str(last_synch_count)))
        print('SIEBLOCKS_RUNTIME_TYPE=%s' % (
            type_qualified_name(
                blocks)))
        print('SIEBLOCK_COUNT=%d' % (
            len(blocks)))
        print('KEYWORD_SOURCE_AVAILABLE=%s' % yes_no(
            source_available))
        print('KEYWORD_SOURCE_FRESHNESS_PROVEN=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')

        while block_index < len(blocks):
            block = blocks[
                block_index]

            set_context(
                'CLASSIFY_KEYWORD_SOURCE_BLOCK',
                'sieBlocks',
                type_name(keyword_block),
                model_name,
                block_index)

            keyword_name = (
                keyword_name_from_block(
                    block))
            increment_count(
                keyword_counts,
                keyword_name)

            if keyword_name in (
                    SOURCE_KEYWORD_NAMES):

                source_block_count += 1
                block_hash = sha256_text(
                    block)
                source_records.append(
                    (
                        block_index,
                        keyword_name,
                        block_hash,
                        line_count(block),
                    ))

                print('SOURCE_KEYWORD_BLOCK_BEGIN')
                print('MODEL_LABEL=%s' % (
                    model_label))
                print('MODEL_NAME=%s' % (
                    model_name))
                print('BLOCK_INDEX=%d' % (
                    block_index))
                print('KEYWORD_NAME=%s' % (
                    keyword_name))
                print('BLOCK_LINE_COUNT=%d' % (
                    line_count(block)))
                print('BLOCK_SHA256=%s' % (
                    block_hash))
                print('BLOCK_TEXT_BEGIN')
                print(str(block))
                print('BLOCK_TEXT_END')
                print('SOURCE_KEYWORD_BLOCK_END')

            block_index += 1

        boundary_required = (
            len(model.boundaryConditions) > 0)
        load_required = (
            len(model.loads) > 0)
        output_required = (
            len(model.fieldOutputRequests) > 0 or
            len(model.historyOutputRequests) > 0)

        boundary_present = (
            keyword_counts.get(
                'BOUNDARY', 0) > 0)
        load_present = has_any_keyword(
            keyword_counts,
            LOAD_KEYWORD_NAMES)
        output_present = has_any_keyword(
            keyword_counts,
            OUTPUT_KEYWORD_NAMES)

        boundary_contract = (
            not boundary_required or
            boundary_present)
        load_contract = (
            not load_required or
            load_present)
        output_contract = (
            not output_required or
            output_present)

        required_families_present = (
            boundary_contract and
            load_contract and
            output_contract)

        print('ALL_KEYWORD_COUNTS=%s' % (
            keyword_count_text(
                keyword_counts)))
        print('SOURCE_KEYWORD_BLOCK_COUNT=%d' % (
            source_block_count))
        print('BOUNDARY_KEYWORD_REQUIRED=%s' % yes_no(
            boundary_required))
        print('BOUNDARY_KEYWORD_PRESENT=%s' % yes_no(
            boundary_present))
        print('LOAD_KEYWORD_REQUIRED=%s' % yes_no(
            load_required))
        print('LOAD_KEYWORD_PRESENT=%s' % yes_no(
            load_present))
        print('OUTPUT_KEYWORD_REQUIRED=%s' % yes_no(
            output_required))
        print('OUTPUT_KEYWORD_PRESENT=%s' % yes_no(
            output_present))
        print('REQUIRED_SOURCE_KEYWORD_FAMILIES_PRESENT=%s' % yes_no(
            required_families_present))
        print('KEYWORD_SOURCE_CLASSIFICATION_COMPLETE=YES')
        print('MODEL_KEYWORD_SOURCE_END')

        if not source_available:
            all_target_sources_available = False

        if not required_families_present:
            all_required_keyword_families_present = False

        records[model_label] = {
            'source_available':
                source_available,
            'required_families_present':
                required_families_present,
            'keyword_counts':
                keyword_counts,
            'source_records':
                tuple(source_records),
            'edited':
                str(edited),
            'last_synch_count':
                str(last_synch_count),
        }

        target_index += 1

    audit_contract = (
        all_keyword_members_read and
        all_source_classifications_complete)

    print('ALL_KEYWORDBLOCK_DIRECT_MEMBERS_READ=%s' % yes_no(
        all_keyword_members_read))
    print('ALL_KEYWORD_SOURCE_CLASSIFICATIONS_COMPLETE=%s' % yes_no(
        all_source_classifications_complete))
    print('ALL_TARGET_KEYWORD_SOURCES_AVAILABLE=%s' % yes_no(
        all_target_sources_available))
    print('ALL_REQUIRED_SOURCE_KEYWORD_FAMILIES_PRESENT=%s' % yes_no(
        all_required_keyword_families_present))
    print('KEYWORD_SOURCE_FRESHNESS_PROVEN_FOR_ALL_MODELS=NO')
    print('KEYWORD_SOURCE_EVIDENCE_INVENTORY_CONTRACT=%s' % yes_no(
        audit_contract))
    print('KEYWORD_SOURCE_EVIDENCE_AUDIT_END')

    return {
        'records': records,
        'audit_contract':
            audit_contract,
        'all_sources_available':
            all_target_sources_available,
        'all_required_families_present':
            all_required_keyword_families_present,
    }


def audit_cross_model_source_comparisons(
        source_result):

    set_context(
        'AUDIT_CROSS_MODEL_SOURCE_COMPARISONS',
        'NONE',
        'Comparison',
        'NONE',
        -1)

    print('CROSS_MODEL_KEYWORD_SOURCE_COMPARISON_BEGIN')

    records = source_result[
        'records']

    native_availability_match = (
        records['T120_NATIVE'][
            'source_available'] ==
        records['T360_NATIVE'][
            'source_available'])

    analysis_availability_match = (
        records['T120_ANALYSIS'][
            'source_available'] ==
        records['T360_ANALYSIS'][
            'source_available'])

    native_keyword_counts_match = (
        records['T120_NATIVE'][
            'keyword_counts'] ==
        records['T360_NATIVE'][
            'keyword_counts'])

    analysis_keyword_counts_match = (
        records['T120_ANALYSIS'][
            'keyword_counts'] ==
        records['T360_ANALYSIS'][
            'keyword_counts'])

    print('T120_T360_NATIVE_KEYWORD_SOURCE_'
          'AVAILABILITY_MATCH=%s' % yes_no(
              native_availability_match))
    print('T120_T360_ANALYSIS_KEYWORD_SOURCE_'
          'AVAILABILITY_MATCH=%s' % yes_no(
              analysis_availability_match))
    print('T120_T360_NATIVE_KEYWORD_COUNTS_'
          'EXACT_MATCH=%s' % yes_no(
              native_keyword_counts_match))
    print('T120_T360_ANALYSIS_KEYWORD_COUNTS_'
          'EXACT_MATCH=%s' % yes_no(
              analysis_keyword_counts_match))
    print('KEYWORD_COUNT_DIFFERENCES_ARE_FINDINGS_'
          'NOT_AUTOMATIC_FAILURE=YES')
    print('CROSS_MODEL_KEYWORD_SOURCE_COMPARISON_END')

    return {
        'comparison_completed': True,
    }


def evaluate_contracts(
        inventory_result,
        source_result,
        comparison_result):

    audit_runtime_contracts_pass = (
        inventory_result[
            'required_contract'] and
        source_result[
            'audit_contract'] and
        comparison_result[
            'comparison_completed'])

    exact_keyword_extraction_authorized = (
        audit_runtime_contracts_pass and
        source_result[
            'all_sources_available'] and
        source_result[
            'all_required_families_present'])

    external_input_source_inventory_authorized = (
        audit_runtime_contracts_pass and
        not exact_keyword_extraction_authorized)

    print('MODULE_6_STATE_SOURCE_EVIDENCE_'
          'CONTRACT_SUMMARY_BEGIN')
    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        inventory_result[
            'required_contract']))
    print('KEYWORD_SOURCE_EVIDENCE_INVENTORY_CONTRACT=%s' % yes_no(
        source_result[
            'audit_contract']))
    print('CROSS_MODEL_COMPARISON_COMPLETED=%s' % yes_no(
        comparison_result[
            'comparison_completed']))
    print('ALL_TARGET_KEYWORD_SOURCES_AVAILABLE=%s' % yes_no(
        source_result[
            'all_sources_available']))
    print('ALL_REQUIRED_SOURCE_KEYWORD_FAMILIES_PRESENT=%s' % yes_no(
        source_result[
            'all_required_families_present']))
    print('KEYWORD_SOURCE_FRESHNESS_PROVEN_FOR_ALL_MODELS=NO')
    print('MODULE_6_STATE_SOURCE_EVIDENCE_'
          'RUNTIME_CONTRACTS_PASS=%s' % yes_no(
              audit_runtime_contracts_pass))
    print('EXACT_KEYWORD_SOURCE_EXTRACTION_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              exact_keyword_extraction_authorized))
    print('EXTERNAL_INPUT_SOURCE_INVENTORY_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              external_input_source_inventory_authorized))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              audit_runtime_contracts_pass))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')

    if exact_keyword_extraction_authorized:
        print('NEXT_STEP='
              'GENERATE_EXACT_KEYWORD_SOURCE_'
              'EXTRACTION_AUDIT')
    else:
        print('NEXT_STEP='
              'GENERATE_EXTERNAL_INPUT_SOURCE_'
              'INVENTORY_PREFLIGHT')

    print('MODULE_6_STATE_SOURCE_EVIDENCE_'
          'CONTRACT_SUMMARY_END')

    return {
        'audit_runtime_contracts_pass':
            audit_runtime_contracts_pass,
        'exact_keyword_extraction_authorized':
            exact_keyword_extraction_authorized,
        'external_input_inventory_authorized':
            external_input_source_inventory_authorized,
    }


def print_header():
    print('MODULE_6_STATE_SOURCE_EVIDENCE_'
          'PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
          'LOAD_OUTPUT_CONTRACT')
    print('PREFLIGHT_PART='
          'PART_A_STATE_SOURCE_EVIDENCE')
    print('PREVIOUS_PREFLIGHT_STATE='
          'STATE_STATUS_APPLICABILITY_REVISION_2_PASS')
    print('PROBE_SCOPE='
          'EXISTING_KEYWORDBLOCK_DIRECT_MEMBERS_'
          'AND_SOURCE_KEYWORD_INVENTORY')
    print('KEYWORDBLOCK_DIRECT_MEMBERS='
          'edited;lastSynchCount;sieBlocks')
    print('SOURCE_KEYWORD_FAMILIES='
          'AMPLITUDE;BOUNDARY;CLOAD;DLOAD;DSLOAD;'
          'OUTPUT;FIELD_OUTPUT;HISTORY_OUTPUT;'
          'NODE_OUTPUT;ELEMENT_OUTPUT')
    print('SOURCE_BLOCK_TEXT_OUTPUT=YES')
    print('KEYWORD_SOURCE_FRESHNESS_PROVEN=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('STATUS_MEMBER_ACCESS_ATTEMPTED=NO')
    print('EXTERNAL_FILE_READ_ATTEMPTED=NO')
    print('READ_ONLY_AUDIT=YES')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('KEYWORDBLOCK_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_success_footer(
        decision_result,
        read_only_pass):

    print('MODULE_6_STATE_SOURCE_EVIDENCE_'
          'PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('MODULE_6_STATE_SOURCE_EVIDENCE_'
          'RUNTIME_CONTRACTS_PASS=%s' % yes_no(
              decision_result[
                  'audit_runtime_contracts_pass']))
    print('EXACT_KEYWORD_SOURCE_EXTRACTION_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              decision_result[
                  'exact_keyword_extraction_authorized']))
    print('EXTERNAL_INPUT_SOURCE_INVENTORY_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              decision_result[
                  'external_input_inventory_authorized']))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else
        'FAIL'))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_6_STATE_SOURCE_EVIDENCE_'
          'PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_6_STATE_SOURCE_EVIDENCE_'
          'PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MEMBER_NAME=%s' % (
        CURRENT_MEMBER_NAME))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
    print('FAILED_BLOCK_INDEX=%d' % (
        CURRENT_BLOCK_INDEX))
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
        source_result = (
            audit_keyword_source_evidence())
        comparison_result = (
            audit_cross_model_source_comparisons(
                source_result))
        decision_result = (
            evaluate_contracts(
                inventory_result,
                source_result,
                comparison_result))

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_6_STATE_SOURCE_EVIDENCE_'
                  'FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not decision_result[
                'audit_runtime_contracts_pass']:

            raise AuditContractError(
                'MODULE_6_STATE_SOURCE_EVIDENCE_'
                'RUNTIME_CONTRACT_FAILED')

        print_success_footer(
            decision_result,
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
        print('MODULE_6_STATE_SOURCE_EVIDENCE_'
              'FINAL_STATUS=FAILED')
        print('EXACT_KEYWORD_SOURCE_EXTRACTION_'
              'GENERATION_AUTHORIZED=NO')
        print('EXTERNAL_INPUT_SOURCE_INVENTORY_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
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

# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
    'LOAD_OUTPUT_CONTRACT_AUDIT.py')
SCRIPT_REVISION = 1
SCRIPT_BUILD_MARKER = (
    'UCFT_M6_FINAL_R1_PARTB_R2_PLUS_LOAD_OUTPUT_R2_'
    'READ_ONLY_COMBINED_CONTRACT')

MODULE_NAME = (
    'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
    'LOAD_OUTPUT_CONTRACT')

PART_B_COMPONENT_SOURCE_SHA256 = (
    '47b72649de974858cea9307cdab1e6810'
    '0b9c661f6d3c00a1521d79c6732da43')
LOAD_OUTPUT_COMPONENT_SOURCE_SHA256 = (
    'b38c3d5d8333c90c41c47d3a13c8be'
    '1038cf9fb46ffb4e737c2348c4a05c3fe0')

MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED = True
MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED = False
USER_EXPLICIT_RUN_AUTHORIZATION_REQUIRED = True

FINAL_STAGE = 'NOT_STARTED'
FINAL_COMPONENT = 'NONE'
FINAL_DETAIL = 'NONE'


class Module6FinalAuditError(Exception):
    pass


def final_yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def set_final_context(
        stage,
        component,
        detail):

    global FINAL_STAGE
    global FINAL_COMPONENT
    global FINAL_DETAIL

    FINAL_STAGE = stage
    FINAL_COMPONENT = component
    FINAL_DETAIL = detail


def print_final_header():
    print('MODULE_6_FINAL_CONTRACT_AUDIT_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('MODULE_NAME=%s' % (
        MODULE_NAME))
    print('PREVIOUS_REQUIRED_GATE='
          'MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
          'REVISION_2_PASS')
    print('PART_B_COMPONENT='
          'UCFT_MODULE_6_CONSTRAINT_INTERACTION_'
          'PART_B_MAIN_AUDIT_REV2.py')
    print('PART_B_COMPONENT_SOURCE_SHA256=%s' % (
        PART_B_COMPONENT_SOURCE_SHA256))
    print('LOAD_OUTPUT_COMPONENT='
          'UCFT_MODULE_6_LOAD_OUTPUT_SOURCE_'
          'CLOSURE_AUDIT_REV2.py')
    print('LOAD_OUTPUT_COMPONENT_SOURCE_SHA256=%s' % (
        LOAD_OUTPUT_COMPONENT_SOURCE_SHA256))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=%s' % (
        final_yes_no(
            MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED)))
    print('USER_EXPLICIT_RUN_AUTHORIZATION_REQUIRED=%s' % (
        final_yes_no(
            USER_EXPLICIT_RUN_AUTHORIZATION_REQUIRED)))
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=%s' % (
        final_yes_no(
            MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED)))
    print('READ_ONLY_AUDIT=YES')
    print('AUDIT_SCOPE='
          'ASSEMBLY_REGION_RESOLUTION;AMPLITUDE;STEP;'
          'BOUNDARY_AND_STATE;LOAD_AND_STATE;'
          'CONSTRAINT;INTERACTION;INTERACTION_PROPERTY;'
          'INTERACTION_STATE;FIELD_AND_HISTORY_OUTPUT;'
          'CANONICAL_SOURCE_CLOSURE')
    print('SOURCE_ROUTE_POLICY='
          'PART_B_ESTABLISHED_MIXED_SOURCE_PLUS_'
          'LOAD_OUTPUT_CANONICAL_NATIVE_SOURCE')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('ASSEMBLY_MODIFICATION_ATTEMPTED=NO')
    print('CONSTRAINT_MODIFICATION_ATTEMPTED=NO')
    print('INTERACTION_MODIFICATION_ATTEMPTED=NO')
    print('CONTACT_PROPERTY_MODIFICATION_ATTEMPTED=NO')
    print('BOUNDARY_CONDITION_MODIFICATION_ATTEMPTED=NO')
    print('LOAD_MODIFICATION_ATTEMPTED=NO')
    print('OUTPUT_REQUEST_MODIFICATION_ATTEMPTED=NO')
    print('STEP_MODIFICATION_ATTEMPTED=NO')
    print('INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_UNKNOWN_MEMBER_PROBING_USED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def run_part_b_component():
    set_final_context(
        'RUN_PART_B_COMPONENT',
        'PART_B_REVISION_2',
        'CONSTRAINT_INTERACTION_PROPERTY_STATE')

    print('MODULE_6_FINAL_PART_B_COMPONENT_BEGIN')

    pb_validate_exact_targets()
    before_snapshot = (
        pb_capture_part_b_main_snapshot())
    inventory_contract = (
        pb_validate_inventory_lock())
    source_records = (
        pb_main_parse_all_sources())
    tie_result = (
        pb_main_audit_tie_source_closure(
            source_records))
    interaction_result = (
        pb_main_audit_contact_pair_source_closure(
            source_records))
    property_result = (
        pb_main_audit_contact_property_source_closure(
            source_records))
    state_result = (
        pb_main_audit_interaction_state_source_closure(
            interaction_result))
    comparison_result = (
        pb_main_audit_cross_model_findings(
            tie_result,
            interaction_result,
            property_result,
            state_result))
    required_contract = (
        pb_evaluate_part_b_main_contracts(
            inventory_contract,
            tie_result,
            interaction_result,
            property_result,
            state_result,
            comparison_result))
    after_snapshot = (
        pb_capture_part_b_main_snapshot())
    read_only_pass = (
        pb_compare_part_b_main_snapshots(
            before_snapshot,
            after_snapshot))

    print('FINAL_PART_B_INVENTORY_CONTRACT=%s' % (
        final_yes_no(
            inventory_contract)))
    print('FINAL_PART_B_TIE_CONTRACT=%s' % (
        final_yes_no(
            tie_result[
                'required_contract'])))
    print('FINAL_PART_B_CONTACT_PAIR_CONTRACT=%s' % (
        final_yes_no(
            interaction_result[
                'required_contract'])))
    print('FINAL_PART_B_CONTACT_PROPERTY_CONTRACT=%s' % (
        final_yes_no(
            property_result[
                'required_contract'])))
    print('FINAL_PART_B_INTERACTION_STATE_CONTRACT=%s' % (
        final_yes_no(
            state_result[
                'required_contract'])))
    print('FINAL_PART_B_REQUIRED_CONTRACTS_PASS=%s' % (
        final_yes_no(
            required_contract)))
    print('FINAL_PART_B_READ_ONLY_INVARIANTS=%s' % (
        'PASS'
        if read_only_pass
        else
        'FAIL'))
    print('MODULE_6_FINAL_PART_B_COMPONENT_END')

    if not required_contract:
        raise Module6FinalAuditError(
            'PART_B_REQUIRED_CONTRACT_FAILED')

    if not read_only_pass:
        raise Module6FinalAuditError(
            'PART_B_READ_ONLY_INVARIANT_FAILED')

    return {
        'before_snapshot':
            before_snapshot,
        'required_contract':
            required_contract,
        'read_only_pass':
            read_only_pass,
    }


def run_load_output_component():
    set_final_context(
        'RUN_LOAD_OUTPUT_COMPONENT',
        'LOAD_OUTPUT_REVISION_2',
        'ASSEMBLY_STEP_BC_LOAD_OUTPUT_SOURCE')

    print('MODULE_6_FINAL_LOAD_OUTPUT_COMPONENT_BEGIN')

    lo_validate_exact_targets()
    before_snapshot = (
        lo_capture_snapshot())
    inventory_contract = (
        lo_validate_inventory_lock())
    source_results = (
        lo_parse_all_sources())
    amplitude_result = (
        lo_audit_amplitude_source_closure(
            source_results))
    step_result = (
        lo_audit_step_source_closure(
            source_results))
    boundary_result = (
        lo_audit_boundary_source_closure(
            source_results))
    load_result = (
        lo_audit_load_source_closure(
            source_results))
    output_result = (
        lo_audit_output_source_architecture(
            source_results))
    state_result = (
        lo_audit_state_status_applicability())
    cross_model_result = (
        lo_audit_cross_model_findings(
            amplitude_result,
            boundary_result,
            load_result,
            output_result,
            state_result))
    required_contract = (
        lo_evaluate_required_contracts(
            inventory_contract,
            amplitude_result,
            step_result,
            boundary_result,
            load_result,
            output_result,
            state_result,
            cross_model_result))
    after_snapshot = (
        lo_capture_snapshot())
    read_only_pass = (
        lo_compare_snapshots(
            before_snapshot,
            after_snapshot))

    print('FINAL_LOAD_OUTPUT_INVENTORY_CONTRACT=%s' % (
        final_yes_no(
            inventory_contract)))
    print('FINAL_AMPLITUDE_SOURCE_CONTRACT=%s' % (
        final_yes_no(
            amplitude_result[
                'required_contract'])))
    print('FINAL_STEP_SOURCE_CONTRACT=%s' % (
        final_yes_no(
            step_result[
                'required_contract'])))
    print('FINAL_BOUNDARY_SOURCE_CONTRACT=%s' % (
        final_yes_no(
            boundary_result[
                'required_contract'])))
    print('FINAL_LOAD_SOURCE_CONTRACT=%s' % (
        final_yes_no(
            load_result[
                'required_contract'])))
    print('FINAL_OUTPUT_SOURCE_ARCHITECTURE_CONTRACT=%s' % (
        final_yes_no(
            output_result[
                'required_contract'])))
    print('FINAL_LOAD_OUTPUT_STATE_STATUS_CONTRACT=%s' % (
        final_yes_no(
            state_result[
                'required_contract'])))
    print('FINAL_LOAD_OUTPUT_REQUIRED_CONTRACTS_PASS=%s' % (
        final_yes_no(
            required_contract)))
    print('FINAL_LOAD_OUTPUT_READ_ONLY_INVARIANTS=%s' % (
        'PASS'
        if read_only_pass
        else
        'FAIL'))
    print('MODULE_6_FINAL_LOAD_OUTPUT_COMPONENT_END')

    if not required_contract:
        raise Module6FinalAuditError(
            'LOAD_OUTPUT_REQUIRED_CONTRACT_FAILED')

    if not read_only_pass:
        raise Module6FinalAuditError(
            'LOAD_OUTPUT_READ_ONLY_INVARIANT_FAILED')

    return {
        'before_snapshot':
            before_snapshot,
        'required_contract':
            required_contract,
        'read_only_pass':
            read_only_pass,
    }


def evaluate_final_cross_component_invariants(
        part_b_result,
        load_output_result):

    set_final_context(
        'EVALUATE_FINAL_CROSS_COMPONENT_INVARIANTS',
        'MODULE_6_FINAL',
        'BEFORE_TO_FINAL_SNAPSHOTS')

    print('MODULE_6_FINAL_CROSS_COMPONENT_INVARIANTS_BEGIN')

    part_b_final_snapshot = (
        pb_capture_part_b_main_snapshot())
    load_output_final_snapshot = (
        lo_capture_snapshot())

    part_b_still_unchanged = (
        pb_compare_part_b_main_snapshots(
            part_b_result[
                'before_snapshot'],
            part_b_final_snapshot))
    load_output_still_unchanged = (
        lo_compare_snapshots(
            load_output_result[
                'before_snapshot'],
            load_output_final_snapshot))

    all_pass = (
        part_b_still_unchanged and
        load_output_still_unchanged)

    print('PART_B_INITIAL_TO_FINAL_INVARIANTS=%s' % (
        'PASS'
        if part_b_still_unchanged
        else
        'FAIL'))
    print('LOAD_OUTPUT_INITIAL_TO_FINAL_INVARIANTS=%s' % (
        'PASS'
        if load_output_still_unchanged
        else
        'FAIL'))
    print('MODULE_6_FINAL_CROSS_COMPONENT_INVARIANTS=%s' % (
        'PASS'
        if all_pass
        else
        'FAIL'))
    print('MODULE_6_FINAL_CROSS_COMPONENT_INVARIANTS_END')

    return all_pass


def print_final_success(
        part_b_result,
        load_output_result,
        final_invariants):

    print('MODULE_6_FINAL_CONTRACT_SUMMARY_BEGIN')
    print('MODULE_6_PART_B_REQUIRED_CONTRACTS_PASS=%s' % (
        final_yes_no(
            part_b_result[
                'required_contract'])))
    print('MODULE_6_LOAD_OUTPUT_REQUIRED_CONTRACTS_PASS=%s' % (
        final_yes_no(
            load_output_result[
                'required_contract'])))
    print('MODULE_6_FINAL_CROSS_COMPONENT_INVARIANTS_PASS=%s' % (
        final_yes_no(
            final_invariants)))
    print('MODULE_6_REQUIRED_CONTRACTS_PASS=YES')
    print('MODULE_6_CONTRACT_SCOPE_CLOSED=YES')
    print('MODULE_6_FINAL_DECISION=PASS')
    print('MODULE_6=PASS')
    print('MODULE_6_READ_ONLY_INVARIANTS_FINAL=PASS')
    print('MODULE_6_COMPLETED_SUCCESSFULLY')
    print('MODULE_6_RERUN_REQUIRED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATED=YES')
    print('MODULE_6_MAIN_SCRIPT_RUN_COMPLETED=YES')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('SOURCE_FREEZE_REASSESSMENT_AUTHORIZED=YES')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('NEXT_ACTION='
          'LOCK_MODULE_6_RESULT_AND_DEFINE_'
          'SOURCE_FREEZE_FINALIZATION')
    print('MODULE_6_FINAL_CONTRACT_SUMMARY_END')
    print('MODULE_6_FINAL_CONTRACT_AUDIT_END')
    print('SCRIPT_END=NORMAL')


def print_final_failure():
    print('MODULE_6_FINAL_CONTRACT_AUDIT_FAILED')
    print('FAILED_STAGE=%s' % (
        FINAL_STAGE))
    print('FAILED_COMPONENT=%s' % (
        FINAL_COMPONENT))
    print('FAILED_DETAIL=%s' % (
        FINAL_DETAIL))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')
    print('MODULE_6_FINAL_DECISION=FAILED_SAFE')
    print('MODULE_6=NOT_PASS')
    print('MODULE_6_RERUN_REQUIRED=YES')
    print('MODULE_6_MAIN_SCRIPT_RUN_COMPLETED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('SOURCE_FREEZE_REASSESSMENT_AUTHORIZED=NO')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def module_6_main():
    print_final_header()

    part_b_result = None
    load_output_result = None

    try:
        part_b_result = (
            run_part_b_component())
        load_output_result = (
            run_load_output_component())
        final_invariants = (
            evaluate_final_cross_component_invariants(
                part_b_result,
                load_output_result))

        if not final_invariants:
            set_final_context(
                'FINAL_CROSS_COMPONENT_INVARIANT_EVALUATION',
                'MODULE_6_FINAL',
                'READ_ONLY_INVARIANT_FAILED')
            raise Module6FinalAuditError(
                'FINAL_CROSS_COMPONENT_INVARIANT_FAILED')

        print_final_success(
            part_b_result,
            load_output_result,
            final_invariants)

    except Exception:
        print_final_failure()

        part_b_failure_safety = False
        load_output_failure_safety = False

        if part_b_result is not None:
            try:
                part_b_failure_safety = (
                    pb_compare_part_b_main_snapshots(
                        part_b_result[
                            'before_snapshot'],
                        pb_capture_part_b_main_snapshot()))
            except Exception:
                part_b_failure_safety = False

        if load_output_result is not None:
            try:
                load_output_failure_safety = (
                    lo_compare_snapshots(
                        load_output_result[
                            'before_snapshot'],
                        lo_capture_snapshot()))
            except Exception:
                load_output_failure_safety = False

        print('PART_B_READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS'
            if part_b_failure_safety
            else
            'NOT_PROVEN'))
        print('LOAD_OUTPUT_READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS'
            if load_output_failure_safety
            else
            'NOT_PROVEN'))

        if (
                part_b_result is not None and
                load_output_result is not None and
                part_b_failure_safety and
                load_output_failure_safety
        ):
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END=NORMAL_AFTER_FAILURE_'
                  'WITH_PARTIAL_SAFETY_EVALUATION')


# ==============================================
# Embedded Part-B Revision 2 implementation
# ==============================================

import hashlib
import os
import traceback
pb_SCRIPT_NAME = 'UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_MAIN_AUDIT_REV2.py'
pb_SCRIPT_REVISION = 2
pb_EXPECTED_CAE_PATH = 'C:\\03SCI\\abaqus-UCFT test\\GS_boundary.cae'
pb_CANONICAL_T360_INPUT_PATH = 'C:\\03SCI\\abaqus-UCFT test\\Job_UCFT_T360_GS_EXPLICIT.inp'
pb_CANONICAL_T360_INPUT_SHA256 = '3468bc298654d681b94485ed0e9367e95a72825d98aaa3c3292cbdc8d78ce7d4'
pb_MODEL_TARGETS = (('T120_NATIVE', 'Buckle-Test-T120-0707', {'Coupling': 2, 'EmbeddedRegion': 1, 'ShellSolidCoupling': 2, 'Tie': 36}, {'SurfaceToSurfaceStd': 20}, {'ContactProperty': 2}, 'KEYWORDBLOCK', 703), ('T360_NATIVE', 'Buckle-Test-T120-360-0707', {'Coupling': 2, 'EmbeddedRegion': 1, 'ShellSolidCoupling': 2, 'Tie': 40}, {'SurfaceToSurfaceStd': 16}, {'ContactProperty': 2}, 'KEYWORDBLOCK', 703), ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT', {'Coupling': 2, 'EmbeddedRegion': 1, 'Tie': 40}, {'SurfaceToSurfaceExp': 16}, {'ContactProperty': 2}, 'KEYWORDBLOCK', 762), ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT', {'Coupling': 2, 'EmbeddedRegion': 1, 'Tie': 40}, {'SurfaceToSurfaceExp': 16}, {'ContactProperty': 2}, 'CANONICAL_EXTERNAL_INPUT', 0))
pb_SOURCE_RELATION_KEYWORDS = ('CONTACT PAIR', 'COUPLING', 'EMBEDDED ELEMENT', 'FRICTION', 'KINEMATIC', 'SHELL TO SOLID COUPLING', 'SURFACE BEHAVIOR', 'SURFACE INTERACTION', 'TIE')
pb_CURRENT_STAGE = 'NOT_STARTED'
pb_CURRENT_MEMBER = 'NONE'
pb_CURRENT_OBJECT_TYPE = 'NONE'
pb_CURRENT_MODEL = 'NONE'
pb_CURRENT_REPOSITORY = 'NONE'
pb_CURRENT_OBJECT_KEY = 'NONE'
pb_CURRENT_SOURCE_ROUTE = 'NONE'
pb_CURRENT_SOURCE_INDEX = -1

class pb_AuditContractError(Exception):
    pass
try:
    pb_TEXT_TYPE = unicode
    pb_BINARY_TYPE = str
except NameError:
    pb_TEXT_TYPE = str
    pb_BINARY_TYPE = bytes

def pb_set_context(stage, member, object_type, model_name, repository_name, object_key, source_route, source_index):
    global pb_CURRENT_STAGE
    global pb_CURRENT_MEMBER
    global pb_CURRENT_OBJECT_TYPE
    global pb_CURRENT_MODEL
    global pb_CURRENT_REPOSITORY
    global pb_CURRENT_OBJECT_KEY
    global pb_CURRENT_SOURCE_ROUTE
    global pb_CURRENT_SOURCE_INDEX
    pb_CURRENT_STAGE = stage
    pb_CURRENT_MEMBER = member
    pb_CURRENT_OBJECT_TYPE = object_type
    pb_CURRENT_MODEL = model_name
    pb_CURRENT_REPOSITORY = repository_name
    pb_CURRENT_OBJECT_KEY = object_key
    pb_CURRENT_SOURCE_ROUTE = source_route
    pb_CURRENT_SOURCE_INDEX = source_index

def pb_yes_no(value):
    if value:
        return 'YES'
    return 'NO'

def pb_type_name(value):
    return type(value).__name__

def pb_type_qualified_name(value):
    return '%s.%s' % (type(value).__module__, type(value).__name__)

def pb_value_bytes(value):
    if isinstance(value, pb_BINARY_TYPE):
        return value
    if isinstance(value, pb_TEXT_TYPE):
        return value.encode('utf-8')
    return pb_TEXT_TYPE(value).encode('utf-8')

def pb_ascii_safe(value):
    if isinstance(value, pb_TEXT_TYPE):
        return value.encode('ascii', 'backslashreplace')
    if isinstance(value, pb_BINARY_TYPE):
        try:
            text = value.decode('utf-8')
        except UnicodeDecodeError:
            text = value.decode('latin-1')
        return text.encode('ascii', 'backslashreplace')
    return pb_TEXT_TYPE(value).encode('ascii', 'backslashreplace')

def pb_sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()

def pb_normalize_path(value):
    return os.path.normcase(os.path.normpath(str(value)))

def pb_sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort(key=str)
    return tuple(keys)

def pb_type_count_map(repository):
    counts = {}
    keys = pb_sorted_keys(repository)
    index = 0
    while index < len(keys):
        runtime_type = pb_type_name(repository[keys[index]])
        counts[runtime_type] = counts.get(runtime_type, 0) + 1
        index += 1
    return counts

def pb_count_text(counts):
    if not counts:
        return 'NONE'
    names = list(counts.keys())
    names.sort()
    values = []
    index = 0
    while index < len(names):
        name = names[index]
        values.append('%s=%d' % (name, counts[name]))
        index += 1
    return ';'.join(values)

def pb_repository_signature(repository):
    keys = pb_sorted_keys(repository)
    records = []
    index = 0
    while index < len(keys):
        key = keys[index]
        records.append((str(key), pb_type_qualified_name(repository[key])))
        index += 1
    return tuple(records)

def pb_keyword_block_signature(keyword_block):
    blocks = keyword_block.sieBlocks
    hashes = []
    index = 0
    while index < len(blocks):
        hashes.append(pb_sha256_bytes(pb_value_bytes(blocks[index])))
        index += 1
    return (str(keyword_block.edited), str(keyword_block.lastSynchCount), len(blocks), tuple(hashes))

def pb_file_signature(file_path):
    stream = open(file_path, 'rb')
    try:
        data = stream.read()
    finally:
        stream.close()
    return (os.path.getsize(file_path), os.path.getmtime(file_path), pb_sha256_bytes(data))

def pb_capture_snapshot():
    model_names = list(mdb.models.keys())
    model_names.sort()
    job_names = list(mdb.jobs.keys())
    job_names.sort()
    model_records = []
    target_index = 0
    while target_index < len(pb_MODEL_TARGETS):
        model_label = pb_MODEL_TARGETS[target_index][0]
        model_name = pb_MODEL_TARGETS[target_index][1]
        model = mdb.models[model_name]
        assembly = model.rootAssembly
        model_records.append((model_label, model_name, pb_repository_signature(model.constraints), pb_repository_signature(model.interactions), pb_repository_signature(model.interactionProperties), pb_repository_signature(assembly.allSets), pb_repository_signature(assembly.allSurfaces), pb_repository_signature(assembly.allInternalSets), pb_repository_signature(assembly.allInternalSurfaces), pb_keyword_block_signature(model.keywordBlock)))
        target_index += 1
    return {'model_names': tuple(model_names), 'job_names': tuple(job_names), 'job_repository': pb_repository_signature(mdb.jobs), 'mdb_path': str(mdb.pathName), 'working_directory': str(os.getcwd()), 'model_records': tuple(model_records), 'canonical_input': pb_file_signature(pb_CANONICAL_T360_INPUT_PATH)}

def pb_compare_snapshots(before_snapshot, after_snapshot):
    checks = (('MODEL_NAMES_UNCHANGED', before_snapshot['model_names'] == after_snapshot['model_names']), ('JOB_NAMES_UNCHANGED', before_snapshot['job_names'] == after_snapshot['job_names']), ('JOB_REPOSITORY_UNCHANGED', before_snapshot['job_repository'] == after_snapshot['job_repository']), ('MDB_PATH_NAME_UNCHANGED', before_snapshot['mdb_path'] == after_snapshot['mdb_path']), ('WORKING_DIRECTORY_UNCHANGED', before_snapshot['working_directory'] == after_snapshot['working_directory']), ('AUDITED_MODEL_AND_ASSEMBLY_REPOSITORIES_UNCHANGED', before_snapshot['model_records'] == after_snapshot['model_records']), ('CANONICAL_T360_INPUT_FILE_UNCHANGED', before_snapshot['canonical_input'] == after_snapshot['canonical_input']))
    all_pass = True
    index = 0
    while index < len(checks):
        name = checks[index][0]
        value = checks[index][1]
        print('%s=%s' % (name, pb_yes_no(value)))
        if not value:
            all_pass = False
        index += 1
    print('READ_ONLY_INVARIANTS=%s' % ('PASS' if all_pass else 'FAIL'))
    return all_pass

def pb_validate_exact_targets():
    pb_set_context('VALIDATE_EXACT_TARGETS', 'NONE', 'Mdb', 'NONE', 'NONE', 'NONE', 'NONE', -1)
    print('EXACT_TARGET_VALIDATION_BEGIN')
    path_match = pb_normalize_path(pb_EXPECTED_CAE_PATH) == pb_normalize_path(mdb.pathName)
    canonical_file_present = os.path.isfile(pb_CANONICAL_T360_INPUT_PATH)
    print('EXACT_CAE_PATH_MATCH=%s' % pb_yes_no(path_match))
    print('CANONICAL_T360_INPUT_FILE_PRESENT=%s' % pb_yes_no(canonical_file_present))
    if not path_match:
        raise pb_AuditContractError('EXACT_CAE_PATH_MISMATCH')
    if not canonical_file_present:
        raise pb_AuditContractError('CANONICAL_T360_INPUT_FILE_MISSING')
    model_names = set(mdb.models.keys())
    target_index = 0
    while target_index < len(pb_MODEL_TARGETS):
        model_label = pb_MODEL_TARGETS[target_index][0]
        model_name = pb_MODEL_TARGETS[target_index][1]
        present = model_name in model_names
        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (model_label, model_name, pb_yes_no(present)))
        if not present:
            raise pb_AuditContractError('REQUIRED_MODEL_MISSING')
        target_index += 1
    canonical_hash = pb_file_signature(pb_CANONICAL_T360_INPUT_PATH)[2]
    canonical_hash_match = canonical_hash == pb_CANONICAL_T360_INPUT_SHA256
    print('CANONICAL_T360_INPUT_SHA256=%s' % canonical_hash)
    print('CANONICAL_T360_INPUT_SHA256_MATCH=%s' % pb_yes_no(canonical_hash_match))
    if not canonical_hash_match:
        raise pb_AuditContractError('CANONICAL_T360_INPUT_HASH_MISMATCH')
    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')

def pb_validate_inventory_lock():
    pb_set_context('VALIDATE_INVENTORY_LOCK', 'NONE', 'Repository', 'NONE', 'NONE', 'NONE', 'NONE', -1)
    print('PART_B_INVENTORY_LOCK_BEGIN')
    all_match = True
    target_index = 0
    while target_index < len(pb_MODEL_TARGETS):
        target = pb_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        expected_constraints = target[2]
        expected_interactions = target[3]
        expected_properties = target[4]
        expected_route = target[5]
        expected_blocks = target[6]
        model = mdb.models[model_name]
        actual_constraints = pb_type_count_map(model.constraints)
        actual_interactions = pb_type_count_map(model.interactions)
        actual_properties = pb_type_count_map(model.interactionProperties)
        block_count = len(model.keywordBlock.sieBlocks)
        constraints_match = actual_constraints == expected_constraints
        interactions_match = actual_interactions == expected_interactions
        properties_match = actual_properties == expected_properties
        block_match = block_count == expected_blocks
        print('MODEL_PART_B_INVENTORY_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('EXPECTED_CONSTRAINT_TYPES=%s' % pb_count_text(expected_constraints))
        print('ACTUAL_CONSTRAINT_TYPES=%s' % pb_count_text(actual_constraints))
        print('CONSTRAINT_TYPES_MATCH=%s' % pb_yes_no(constraints_match))
        print('EXPECTED_INTERACTION_TYPES=%s' % pb_count_text(expected_interactions))
        print('ACTUAL_INTERACTION_TYPES=%s' % pb_count_text(actual_interactions))
        print('INTERACTION_TYPES_MATCH=%s' % pb_yes_no(interactions_match))
        print('EXPECTED_INTERACTION_PROPERTY_TYPES=%s' % pb_count_text(expected_properties))
        print('ACTUAL_INTERACTION_PROPERTY_TYPES=%s' % pb_count_text(actual_properties))
        print('INTERACTION_PROPERTY_TYPES_MATCH=%s' % pb_yes_no(properties_match))
        print('EXPECTED_SOURCE_ROUTE=%s' % expected_route)
        print('EXPECTED_SIEBLOCK_COUNT=%d' % expected_blocks)
        print('ACTUAL_SIEBLOCK_COUNT=%d' % block_count)
        print('SOURCE_ROUTE_BLOCK_COUNT_MATCH=%s' % pb_yes_no(block_match))
        print('MODEL_PART_B_INVENTORY_END')
        if not (constraints_match and interactions_match and properties_match and block_match):
            all_match = False
        target_index += 1
    print('PART_B_INVENTORY_LOCK_CONTRACT=%s' % pb_yes_no(all_match))
    print('PART_B_INVENTORY_LOCK_END')
    return all_match

def pb_keyword_name_from_line(line):
    value = line.strip()
    if not value.startswith('*'):
        return ''
    if value.startswith('**'):
        return ''
    value = value[1:]
    comma_index = value.find(',')
    if comma_index >= 0:
        value = value[:comma_index]
    return value.strip().upper()

def pb_read_source_text(model_label, model_name, source_route):
    if source_route == 'CANONICAL_EXTERNAL_INPUT':
        pb_set_context('READ_CANONICAL_T360_SOURCE', 'binary_content', 'InputFile', model_name, 'NONE', 'NONE', source_route, -1)
        stream = open(pb_CANONICAL_T360_INPUT_PATH, 'rb')
        try:
            data = stream.read()
        finally:
            stream.close()
        try:
            text = data.decode('utf-8')
        except UnicodeDecodeError:
            text = data.decode('latin-1')
        return (text, 'CANONICAL_EXTERNAL_INPUT')
    else:
        blocks = mdb.models[model_name].keywordBlock.sieBlocks
        text_blocks = []
        index = 0
        while index < len(blocks):
            block = blocks[index]
            if isinstance(block, pb_TEXT_TYPE):
                text_blocks.append(block)
            elif isinstance(block, pb_BINARY_TYPE):
                try:
                    text_blocks.append(block.decode('utf-8'))
                except UnicodeDecodeError:
                    text_blocks.append(block.decode('latin-1'))
            else:
                text_blocks.append(pb_TEXT_TYPE(block))
            index += 1
        return ('\n'.join(text_blocks), 'KEYWORDBLOCK')

pb_EXPECTED_T360_SOURCE_ONLY_TIES = (('TIE_LOAD_GS_TO_STEEL_END_TIEDNSET', 'STEEL_LOAD_END_ALL_NODE_SURF_TIED', 'GS_LOAD_COMPLETE_FACE_SURF_TIED', 'STEEL_LOAD_END_ALL_NODES_TIED'), ('TIE_FIX_GS_TO_STEEL_END_TIEDNSET', 'STEEL_FIX_END_ALL_NODE_SURF_TIED', 'GS_FIX_COMPLETE_FACE_SURF_TIED', 'STEEL_FIX_END_ALL_NODES_TIED'))

def pb_main_keyword_parameters(keyword_line):
    parts = keyword_line.split(',')
    parameters = {}
    flags = []
    index = 1
    while index < len(parts):
        item = parts[index].strip()
        if item:
            pair = item.split('=', 1)
            if len(pair) == 2:
                parameters[pair[0].strip().upper()] = pair[1].strip()
            else:
                flags.append(item.upper())
        index += 1
    return (parameters, tuple(flags))

def pb_main_source_data_lines(lines, keyword_index):
    result = []
    index = keyword_index + 1
    while index < len(lines):
        value = lines[index].strip()
        if value.startswith('*'):
            break
        if value and (not value.startswith('**')):
            result.append(value)
        index += 1
    return tuple(result)

def pb_main_preceding_comments(lines, keyword_index):
    start = keyword_index
    while start > 0 and lines[start - 1].lstrip().startswith('**'):
        start -= 1
    return tuple(lines[start:keyword_index])

def pb_main_comment_interaction_name(comments):
    index = 0
    while index < len(comments):
        value = comments[index]
        marker = 'Interaction:'
        marker_index = value.find(marker)
        if marker_index >= 0:
            return value[marker_index + len(marker):].strip()
        index += 1
    return 'NONE'

def pb_main_region_pair(data_lines):
    if not data_lines:
        return ('NONE', 'NONE')
    values = data_lines[0].split(',')
    if len(values) < 2:
        return (values[0].strip() if values else 'NONE', 'NONE')
    return (values[0].strip(), values[1].strip())

def pb_main_parse_source_model(model_label, model_name, source_route):
    pb_set_context('PART_B_MAIN_PARSE_SOURCE_MODEL', 'keyword_parameters;data_lines;step_scope', 'SourceText', model_name, 'NONE', 'NONE', source_route, -1)
    text, actual_route = pb_read_source_text(model_label, model_name, source_route)
    lines = text.splitlines()
    counts = {}
    ties = []
    contact_pairs = []
    properties = {}
    current_step = 'Initial'
    current_property = 'NONE'
    index = 0
    while index < len(lines):
        line = lines[index]
        keyword = pb_keyword_name_from_line(line)
        if keyword:
            counts[keyword] = counts.get(keyword, 0) + 1
            parameters, flags = pb_main_keyword_parameters(line)
            data_lines = pb_main_source_data_lines(lines, index)
            comments = pb_main_preceding_comments(lines, index)
            if keyword == 'STEP':
                current_step = parameters.get('NAME', 'UNNAMED_STEP')
                current_property = 'NONE'
            elif keyword == 'END STEP':
                current_property = 'NONE'
            elif keyword == 'SURFACE INTERACTION':
                property_name = parameters.get('NAME', 'NONE')
                current_property = property_name
                if property_name in properties:
                    raise pb_AuditContractError('DUPLICATE_SOURCE_CONTACT_PROPERTY_NAME')
                properties[property_name] = {'name': property_name, 'line_number': index + 1, 'keyword_line': line.strip(), 'friction_records': [], 'normal_records': []}
            elif keyword == 'FRICTION':
                if current_property == 'NONE':
                    raise pb_AuditContractError('FRICTION_WITHOUT_SURFACE_INTERACTION_PARENT')
                properties[current_property]['friction_records'].append({'line_number': index + 1, 'keyword_line': line.strip(), 'parameters': parameters, 'flags': flags, 'data_lines': data_lines})
            elif keyword == 'SURFACE BEHAVIOR':
                if current_property == 'NONE':
                    raise pb_AuditContractError('SURFACE_BEHAVIOR_WITHOUT_SURFACE_INTERACTION_PARENT')
                properties[current_property]['normal_records'].append({'line_number': index + 1, 'keyword_line': line.strip(), 'parameters': parameters, 'flags': flags, 'data_lines': data_lines})
            elif keyword == 'TIE':
                region_1, region_2 = pb_main_region_pair(data_lines)
                ties.append({'name': parameters.get('NAME', 'NONE'), 'line_number': index + 1, 'keyword_line': line.strip(), 'parameters': parameters, 'flags': flags, 'data_lines': data_lines, 'region_1': region_1, 'region_2': region_2, 'step_scope': current_step})
                current_property = 'NONE'
            elif keyword == 'CONTACT PAIR':
                region_1, region_2 = pb_main_region_pair(data_lines)
                source_name = parameters.get('CPSET', 'NONE')
                if source_name == 'NONE':
                    source_name = pb_main_comment_interaction_name(comments)
                contact_pairs.append({'name': source_name, 'line_number': index + 1, 'keyword_line': line.strip(), 'parameters': parameters, 'flags': flags, 'data_lines': data_lines, 'region_1': region_1, 'region_2': region_2, 'property_name': parameters.get('INTERACTION', 'NONE'), 'step_scope': current_step})
                current_property = 'NONE'
            elif keyword in ('COUPLING', 'EMBEDDED ELEMENT', 'SHELL TO SOLID COUPLING', 'BOUNDARY', 'CLOAD', 'DLOAD', 'DSLOAD', 'OUTPUT', 'FIELD OUTPUT', 'HISTORY OUTPUT'):
                current_property = 'NONE'
        index += 1
    print('PART_B_MAIN_SOURCE_MODEL_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SOURCE_ROUTE=%s' % actual_route)
    print('SOURCE_TIE_COUNT=%d' % len(ties))
    print('SOURCE_CONTACT_PAIR_COUNT=%d' % len(contact_pairs))
    print('SOURCE_CONTACT_PROPERTY_COUNT=%d' % len(properties))
    print('SOURCE_FRICTION_COUNT=%d' % counts.get('FRICTION', 0))
    print('SOURCE_SURFACE_BEHAVIOR_COUNT=%d' % counts.get('SURFACE BEHAVIOR', 0))
    print('PART_B_MAIN_SOURCE_MODEL_END')
    return {'route': actual_route, 'counts': counts, 'ties': tuple(ties), 'contact_pairs': tuple(contact_pairs), 'properties': properties}

def pb_main_parse_all_sources():
    print('PART_B_MAIN_SOURCE_PARSE_BEGIN')
    records = {}
    target_index = 0
    while target_index < len(pb_MODEL_TARGETS):
        target = pb_MODEL_TARGETS[target_index]
        records[target[0]] = pb_main_parse_source_model(target[0], target[1], target[5])
        target_index += 1
    print('PART_B_MAIN_SOURCE_PARSE_END')
    return records

def pb_main_region_first_item(region_value, role_name, model_name, object_key):
    runtime_type = pb_type_name(region_value)
    if runtime_type != 'tuple' or len(region_value) != 5:
        pb_set_context('PART_B_MAIN_READ_REGION', role_name, runtime_type, model_name, 'NONE', object_key, 'MODEL_REPOSITORY', -1)
        raise pb_AuditContractError('REGION_TUPLE_CONTRACT_FAILED')
    return str(region_value[0])

def pb_main_identifier_normalized(value):
    return str(value).strip().upper()

def pb_main_identifier_equal(left_value, right_value):
    return pb_main_identifier_normalized(left_value) == pb_main_identifier_normalized(right_value)

def pb_main_name_variants(value):
    normalized = pb_main_identifier_normalized(value)
    variants = [normalized]
    if normalized.endswith('-1'):
        variants.append(normalized[:-2])
    else:
        variants.append(normalized + '-1')
    return tuple(variants)

def pb_main_name_compatible(repository_name, source_name):
    repository_variants = pb_main_name_variants(repository_name)
    source_variants = pb_main_name_variants(source_name)
    repository_index = 0
    while repository_index < len(repository_variants):
        source_index = 0
        while source_index < len(source_variants):
            if repository_variants[repository_index] == source_variants[source_index]:
                return True
            source_index += 1
        repository_index += 1
    return False

def pb_main_contact_pair_source_order(interaction_runtime_type):
    if interaction_runtime_type == 'SurfaceToSurfaceStd':
        return 'SECONDARY_MAIN'
    if interaction_runtime_type == 'SurfaceToSurfaceExp':
        return 'CURRENT_MODEL_FIRST_SECOND_MATCHES_MASTER_SLAVE'
    raise pb_AuditContractError('UNSUPPORTED_INTERACTION_RUNTIME_TYPE_FOR_CONTACT_PAIR_SOURCE_ORDER')

def pb_main_contact_pair_region_match(repository_record, source_record):
    runtime_type = repository_record['runtime_type']
    if runtime_type == 'SurfaceToSurfaceStd':
        return pb_main_identifier_equal(source_record['region_1'], repository_record['slave']) and pb_main_identifier_equal(source_record['region_2'], repository_record['master'])
    if runtime_type == 'SurfaceToSurfaceExp':
        return pb_main_identifier_equal(source_record['region_1'], repository_record['master']) and pb_main_identifier_equal(source_record['region_2'], repository_record['slave'])
    raise pb_AuditContractError('UNSUPPORTED_INTERACTION_RUNTIME_TYPE_FOR_CONTACT_PAIR_REGION_MATCH')

def pb_main_repository_tie_records(model_name):
    repository = mdb.models[model_name].constraints
    keys = pb_sorted_keys(repository)
    records = []
    index = 0
    while index < len(keys):
        key = keys[index]
        object_value = repository[key]
        if pb_type_name(object_value) == 'Tie':
            pb_set_context('PART_B_MAIN_READ_TIE', 'name;master;slave;suppressed;adjust;positionToleranceMethod;positionTolerance;tieRotations;constraintRatioMethod;constraintRatio;constraintEnforcement;thickness', 'Tie', model_name, 'constraints', str(key), 'MODEL_REPOSITORY', -1)
            record = {'key': str(key), 'name': str(object_value.name), 'master': pb_main_region_first_item(object_value.master, 'MASTER', model_name, str(key)), 'slave': pb_main_region_first_item(object_value.slave, 'SLAVE', model_name, str(key)), 'suppressed': str(object_value.suppressed), 'adjust': str(object_value.adjust), 'position_tolerance_method': str(object_value.positionToleranceMethod), 'position_tolerance': str(object_value.positionTolerance), 'tie_rotations': str(object_value.tieRotations), 'constraint_ratio_method': str(object_value.constraintRatioMethod), 'constraint_ratio': str(object_value.constraintRatio), 'constraint_enforcement': str(object_value.constraintEnforcement), 'thickness': str(object_value.thickness)}
            records.append(record)
        index += 1
    return tuple(records)

def pb_main_audit_tie_source_closure(source_records):
    print('PART_B_MAIN_TIE_SOURCE_CLOSURE_BEGIN')
    all_models_close = True
    all_t360_source_only_exact = True
    results = {}
    target_index = 0
    while target_index < len(pb_MODEL_TARGETS):
        target = pb_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        repository_records = pb_main_repository_tie_records(model_name)
        source_ties = list(source_records[model_label]['ties'])
        matched_source_indices = set()
        unmatched_repository = []
        repository_index = 0
        print('MODEL_TIE_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('SOURCE_IDENTIFIER_COMPARISON=ASCII_CASE_INSENSITIVE')
        print('OBJECT_NAME_COMPATIBILITY=EXACT_OR_SINGLE_TRAILING_DASH_ONE_WITH_UNIQUE_CANDIDATE')
        while repository_index < len(repository_records):
            repository_record = repository_records[repository_index]
            candidates = []
            source_index = 0
            while source_index < len(source_ties):
                source_record = source_ties[source_index]
                if pb_main_name_compatible(repository_record['name'], source_record['name']) and pb_main_identifier_equal(source_record['region_1'], repository_record['slave']) and pb_main_identifier_equal(source_record['region_2'], repository_record['master']):
                    candidates.append(source_index)
                source_index += 1
            print('TIE_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('REPOSITORY_TIE_KEY=%s' % pb_ascii_safe(repository_record['key']))
            print('REPOSITORY_MASTER=%s' % pb_ascii_safe(repository_record['master']))
            print('REPOSITORY_SLAVE=%s' % pb_ascii_safe(repository_record['slave']))
            print('MATCHED_SOURCE_TIE_COUNT=%d' % len(candidates))
            if len(candidates) == 1:
                source_index = candidates[0]
                source_record = source_ties[source_index]
                matched_source_indices.add(source_index)
                print('SOURCE_TIE_NAME=%s' % pb_ascii_safe(source_record['name']))
                print('SOURCE_TIE_LINE_NUMBER=%d' % source_record['line_number'])
                print('SOURCE_REGION_1=%s' % pb_ascii_safe(source_record['region_1']))
                print('SOURCE_REGION_2=%s' % pb_ascii_safe(source_record['region_2']))
                print('SOURCE_TIE_STEP_SCOPE=%s' % pb_ascii_safe(source_record['step_scope']))
                print('TIE_SOURCE_MAPPING=PASS')
            else:
                unmatched_repository.append(repository_record['key'])
                print('TIE_SOURCE_MAPPING=FAIL')
            print('TIE_SOURCE_MAPPING_RECORD_END')
            repository_index += 1
        source_only = []
        source_index = 0
        while source_index < len(source_ties):
            if source_index not in matched_source_indices:
                source_only.append(source_ties[source_index])
            source_index += 1
        print('REPOSITORY_TIE_COUNT=%d' % len(repository_records))
        print('SOURCE_TIE_COUNT=%d' % len(source_ties))
        print('UNMATCHED_REPOSITORY_TIE_COUNT=%d' % len(unmatched_repository))
        print('SOURCE_ONLY_TIE_COUNT=%d' % len(source_only))
        source_only_index = 0
        while source_only_index < len(source_only):
            source_record = source_only[source_only_index]
            print('SOURCE_ONLY_TIE_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('SOURCE_ONLY_TIE_NAME=%s' % pb_ascii_safe(source_record['name']))
            print('SOURCE_ONLY_TIE_LINE_NUMBER=%d' % source_record['line_number'])
            print('SOURCE_ONLY_TIE_REGION_1=%s' % pb_ascii_safe(source_record['region_1']))
            print('SOURCE_ONLY_TIE_REGION_2=%s' % pb_ascii_safe(source_record['region_2']))
            print('SOURCE_ONLY_TIE_TIED_NSET=%s' % pb_ascii_safe(source_record['parameters'].get('TIED NSET', 'NONE')))
            print('SOURCE_ONLY_TIE_KEYWORD_LINE=%s' % pb_ascii_safe(source_record['keyword_line']))
            print('SOURCE_ONLY_TIE_RECORD_END')
            source_only_index += 1
        model_close = len(unmatched_repository) == 0
        if model_label == 'T360_ANALYSIS':
            actual_signature = []
            source_only_index = 0
            while source_only_index < len(source_only):
                source_record = source_only[source_only_index]
                actual_signature.append((source_record['name'], source_record['region_1'], source_record['region_2'], source_record['parameters'].get('TIED NSET', 'NONE')))
                source_only_index += 1
            actual_signature.sort()
            expected_signature = list(pb_EXPECTED_T360_SOURCE_ONLY_TIES)
            expected_signature.sort()
            t360_exact = tuple(actual_signature) == tuple(expected_signature)
            print('T360_ANALYSIS_SOURCE_ONLY_TIE_EXACT_SIGNATURE_MATCH=%s' % pb_yes_no(t360_exact))
            if not t360_exact:
                all_t360_source_only_exact = False
                model_close = False
        else:
            no_source_only = len(source_only) == 0
            print('NON_T360_ANALYSIS_SOURCE_ONLY_TIE_COUNT_ZERO=%s' % pb_yes_no(no_source_only))
            if not no_source_only:
                model_close = False
        print('MODEL_TIE_SOURCE_CLOSURE=%s' % pb_yes_no(model_close))
        print('MODEL_TIE_SOURCE_CLOSURE_END')
        if not model_close:
            all_models_close = False
        results[model_label] = {'repository_records': repository_records, 'source_only': tuple(source_only), 'required_contract': model_close}
        target_index += 1
    required_contract = all_models_close and all_t360_source_only_exact
    print('ALL_MODEL_TIE_SOURCE_MAPPINGS_CLOSE=%s' % pb_yes_no(all_models_close))
    print('T360_ANALYSIS_TWO_SOURCE_ONLY_TIES_EXACTLY_IDENTIFIED=%s' % pb_yes_no(all_t360_source_only_exact))
    print('PART_B_MAIN_TIE_SOURCE_CLOSURE_CONTRACT=%s' % pb_yes_no(required_contract))
    print('PART_B_MAIN_TIE_SOURCE_CLOSURE_END')
    return {'records': results, 'required_contract': required_contract}

def pb_main_repository_interaction_records(model_name):
    repository = mdb.models[model_name].interactions
    keys = pb_sorted_keys(repository)
    records = []
    index = 0
    while index < len(keys):
        key = keys[index]
        object_value = repository[key]
        runtime_type = pb_type_name(object_value)
        pb_set_context('PART_B_MAIN_READ_INTERACTION', 'name;master;slave;sliding;suppressed;type_specific_verified_members', runtime_type, model_name, 'interactions', str(key), 'MODEL_REPOSITORY', -1)
        record = {'key': str(key), 'name': str(object_value.name), 'runtime_type': runtime_type, 'master': pb_main_region_first_item(object_value.master, 'MASTER', model_name, str(key)), 'slave': pb_main_region_first_item(object_value.slave, 'SLAVE', model_name, str(key)), 'sliding': str(object_value.sliding), 'suppressed': str(object_value.suppressed)}
        if runtime_type == 'SurfaceToSurfaceStd':
            record['type_signature'] = (str(object_value.enforcement), str(object_value.thickness), str(object_value.tied), str(object_value.adjustMethod), str(object_value.adjustTolerance), str(object_value.initialClearance))
        elif runtime_type == 'SurfaceToSurfaceExp':
            record['type_signature'] = (str(object_value.mechanicalConstraint), str(object_value.weightingFactorType), str(object_value.weightingFactor), str(object_value.initialClearance))
        else:
            raise pb_AuditContractError('UNSUPPORTED_INTERACTION_RUNTIME_TYPE_IN_PART_B_MAIN')
        records.append(record)
        index += 1
    return tuple(records)

def pb_main_audit_contact_pair_source_closure(source_records):
    print('PART_B_MAIN_CONTACT_PAIR_SOURCE_CLOSURE_BEGIN')
    results = {}
    all_models_close = True
    target_index = 0
    while target_index < len(pb_MODEL_TARGETS):
        target = pb_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        repository_records = pb_main_repository_interaction_records(model_name)
        source_pairs = list(source_records[model_label]['contact_pairs'])
        property_keys = set(mdb.models[model_name].interactionProperties.keys())
        matched_source_indices = set()
        unmatched_repository = []
        mapping_by_repository_key = {}
        repository_index = 0
        print('MODEL_CONTACT_PAIR_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        while repository_index < len(repository_records):
            repository_record = repository_records[repository_index]
            region_candidates = []
            named_candidates = []
            source_index = 0
            while source_index < len(source_pairs):
                source_record = source_pairs[source_index]
                if pb_main_contact_pair_region_match(repository_record, source_record):
                    region_candidates.append(source_index)
                    if pb_main_name_compatible(repository_record['name'], source_record['name']):
                        named_candidates.append(source_index)
                source_index += 1
            candidates = named_candidates if len(named_candidates) == 1 else region_candidates
            print('CONTACT_PAIR_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('REPOSITORY_INTERACTION_KEY=%s' % pb_ascii_safe(repository_record['key']))
            print('REPOSITORY_INTERACTION_TYPE=%s' % repository_record['runtime_type'])
            print('REPOSITORY_MASTER=%s' % pb_ascii_safe(repository_record['master']))
            print('REPOSITORY_SLAVE=%s' % pb_ascii_safe(repository_record['slave']))
            print('SOURCE_CONTACT_PAIR_REGION_ORDER=%s' % pb_main_contact_pair_source_order(repository_record['runtime_type']))
            print('SOURCE_IDENTIFIER_COMPARISON=ASCII_CASE_INSENSITIVE')
            print('REGION_MATCH_CANDIDATE_COUNT=%d' % len(region_candidates))
            print('NAME_AND_REGION_MATCH_CANDIDATE_COUNT=%d' % len(named_candidates))
            if len(candidates) == 1:
                source_index = candidates[0]
                source_record = source_pairs[source_index]
                property_resolves = source_record['property_name'] in property_keys
                matched_source_indices.add(source_index)
                mapping_by_repository_key[repository_record['key']] = source_record
                print('SOURCE_CONTACT_PAIR_NAME=%s' % pb_ascii_safe(source_record['name']))
                print('SOURCE_CONTACT_PAIR_LINE_NUMBER=%d' % source_record['line_number'])
                print('SOURCE_REGION_1=%s' % pb_ascii_safe(source_record['region_1']))
                print('SOURCE_REGION_2=%s' % pb_ascii_safe(source_record['region_2']))
                print('SOURCE_CONTACT_PROPERTY_NAME=%s' % pb_ascii_safe(source_record['property_name']))
                print('SOURCE_CONTACT_PROPERTY_RESOLVES=%s' % pb_yes_no(property_resolves))
                print('SOURCE_CONTACT_PAIR_STEP_SCOPE=%s' % pb_ascii_safe(source_record['step_scope']))
                print('SOURCE_CONTACT_PAIR_KEYWORD_LINE=%s' % pb_ascii_safe(source_record['keyword_line']))
                print('CONTACT_PAIR_SOURCE_MAPPING=%s' % pb_yes_no(property_resolves))
                if not property_resolves:
                    unmatched_repository.append(repository_record['key'])
            else:
                unmatched_repository.append(repository_record['key'])
                print('CONTACT_PAIR_SOURCE_MAPPING=FAIL')
            print('CONTACT_PAIR_SOURCE_MAPPING_RECORD_END')
            repository_index += 1
        unmatched_source = []
        source_index = 0
        while source_index < len(source_pairs):
            if source_index not in matched_source_indices:
                unmatched_source.append(source_pairs[source_index])
            source_index += 1
        model_close = len(unmatched_repository) == 0 and len(unmatched_source) == 0 and (len(repository_records) == len(source_pairs))
        print('REPOSITORY_INTERACTION_COUNT=%d' % len(repository_records))
        print('SOURCE_CONTACT_PAIR_COUNT=%d' % len(source_pairs))
        print('UNMATCHED_REPOSITORY_INTERACTION_COUNT=%d' % len(unmatched_repository))
        print('UNMATCHED_SOURCE_CONTACT_PAIR_COUNT=%d' % len(unmatched_source))
        print('MODEL_CONTACT_PAIR_SOURCE_CLOSURE=%s' % pb_yes_no(model_close))
        print('MODEL_CONTACT_PAIR_SOURCE_CLOSURE_END')
        if not model_close:
            all_models_close = False
        results[model_label] = {'repository_records': repository_records, 'source_mapping': mapping_by_repository_key, 'required_contract': model_close}
        target_index += 1
    print('ALL_MODEL_CONTACT_PAIR_SOURCE_MAPPINGS_CLOSE=%s' % pb_yes_no(all_models_close))
    print('PART_B_MAIN_CONTACT_PAIR_SOURCE_CLOSURE_CONTRACT=%s' % pb_yes_no(all_models_close))
    print('PART_B_MAIN_CONTACT_PAIR_SOURCE_CLOSURE_END')
    return {'records': results, 'required_contract': all_models_close}

def pb_main_audit_contact_property_source_closure(source_records):
    print('PART_B_MAIN_CONTACT_PROPERTY_SOURCE_CLOSURE_BEGIN')
    results = {}
    all_models_close = True
    target_index = 0
    while target_index < len(pb_MODEL_TARGETS):
        target = pb_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        repository = mdb.models[model_name].interactionProperties
        repository_keys = pb_sorted_keys(repository)
        source_properties = source_records[model_label]['properties']
        source_keys = sorted(source_properties.keys())
        model_close = tuple(repository_keys) == tuple(source_keys)
        signatures = []
        index = 0
        print('MODEL_CONTACT_PROPERTY_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('REPOSITORY_PROPERTY_KEYS=%s' % ';'.join([str(value) for value in repository_keys]))
        print('SOURCE_PROPERTY_KEYS=%s' % ';'.join([str(value) for value in source_keys]))
        print('PROPERTY_KEY_SET_EXACT_MATCH=%s' % pb_yes_no(model_close))
        while index < len(repository_keys):
            property_key = repository_keys[index]
            property_object = repository[property_key]
            runtime_type = pb_type_name(property_object)
            if runtime_type != 'ContactProperty':
                raise pb_AuditContractError('UNSUPPORTED_CONTACT_PROPERTY_TYPE_IN_PART_B_MAIN')
            pb_set_context('PART_B_MAIN_READ_CONTACT_PROPERTY', 'normalBehavior.pressureOverclosure;allowSeparation;constraintEnforcementMethod;contactStiffness;maxStiffness;table', runtime_type, model_name, 'interactionProperties', str(property_key), 'MODEL_REPOSITORY', -1)
            normal = property_object.normalBehavior
            source_property = source_properties.get(str(property_key))
            source_present = source_property is not None
            friction_count = len(source_property['friction_records']) if source_present else 0
            normal_count = len(source_property['normal_records']) if source_present else 0
            friction_data = 'NONE'
            friction_source_class = 'UNRESOLVED'
            tangential_source_resolved = False
            source_pressure = 'NONE'
            if source_present:
                if friction_count == 0:
                    friction_source_class = 'FRICTIONLESS_DEFAULT'
                    tangential_source_resolved = True
                elif friction_count == 1:
                    friction_source_class = 'FRICTION_DEFINED'
                    friction_record = source_property['friction_records'][0]
                    if friction_record['data_lines']:
                        friction_data = friction_record['data_lines'][0]
                        tangential_source_resolved = True
                else:
                    friction_source_class = 'MULTIPLE_FRICTION_BLOCKS_INVALID'
            if source_present and normal_count == 1:
                normal_record = source_property['normal_records'][0]
                source_pressure = normal_record['parameters'].get('PRESSURE-OVERCLOSURE', 'NONE')
            direct_pressure = str(normal.pressureOverclosure)
            pressure_match = source_pressure.upper() == direct_pressure.upper()
            record_close = source_present and normal_count == 1 and tangential_source_resolved and pressure_match
            print('CONTACT_PROPERTY_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('PROPERTY_KEY=%s' % pb_ascii_safe(property_key))
            print('PROPERTY_RUNTIME_TYPE=%s' % pb_type_qualified_name(property_object))
            print('NORMAL_BEHAVIOR_RUNTIME_TYPE=%s' % pb_type_qualified_name(normal))
            print('SOURCE_PROPERTY_PRESENT=%s' % pb_yes_no(source_present))
            print('SOURCE_FRICTION_RECORD_COUNT=%d' % friction_count)
            print('SOURCE_SURFACE_BEHAVIOR_RECORD_COUNT=%d' % normal_count)
            print('SOURCE_FRICTION_FIRST_DATA_LINE=%s' % pb_ascii_safe(friction_data))
            print('SOURCE_PRESSURE_OVERCLOSURE=%s' % pb_ascii_safe(source_pressure))
            print('DIRECT_PRESSURE_OVERCLOSURE=%s' % pb_ascii_safe(direct_pressure))
            print('PRESSURE_OVERCLOSURE_SOURCE_DIRECT_MATCH=%s' % pb_yes_no(pressure_match))
            print('DIRECT_ALLOW_SEPARATION=%s' % str(normal.allowSeparation))
            print('DIRECT_CONSTRAINT_ENFORCEMENT_METHOD=%s' % str(normal.constraintEnforcementMethod))
            print('DIRECT_CONTACT_STIFFNESS=%s' % str(normal.contactStiffness))
            print('DIRECT_MAX_STIFFNESS=%s' % str(normal.maxStiffness))
            print('DIRECT_NORMAL_TABLE=%s' % pb_ascii_safe(normal.table))
            print('TANGENTIAL_SOURCE_CLASS=%s' % friction_source_class)
            print('FRICTIONLESS_DEFAULT_WITH_ZERO_FRICTION_BLOCK_ACCEPTED=%s' % pb_yes_no(friction_count == 0 and tangential_source_resolved))
            print('TANGENTIAL_BEHAVIOR_SOURCE_MAPPING_RESOLVED=%s' % pb_yes_no(tangential_source_resolved))
            print('CONTACT_PROPERTY_SOURCE_MAPPING=%s' % pb_yes_no(record_close))
            print('CONTACT_PROPERTY_SOURCE_MAPPING_RECORD_END')
            signatures.append((str(property_key), friction_source_class, friction_data, source_pressure, direct_pressure))
            if not record_close:
                model_close = False
            index += 1
        print('MODEL_CONTACT_PROPERTY_SOURCE_CLOSURE=%s' % pb_yes_no(model_close))
        print('MODEL_CONTACT_PROPERTY_SOURCE_CLOSURE_END')
        if not model_close:
            all_models_close = False
        results[model_label] = {'signatures': tuple(signatures), 'required_contract': model_close}
        target_index += 1
    print('CONTACTPROPERTY_TANGENTIAL_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('CONTACTPROPERTY_TANGENTIAL_SOURCE_MAPPING_ROUTE=SURFACE_INTERACTION_TO_OPTIONAL_FRICTION_BLOCK')
    print('ALL_MODEL_CONTACT_PROPERTY_SOURCE_MAPPINGS_CLOSE=%s' % pb_yes_no(all_models_close))
    print('PART_B_MAIN_CONTACT_PROPERTY_SOURCE_CLOSURE_CONTRACT=%s' % pb_yes_no(all_models_close))
    print('PART_B_MAIN_CONTACT_PROPERTY_SOURCE_CLOSURE_END')
    return {'records': results, 'required_contract': all_models_close}

def pb_main_expected_interaction_state_type(interaction_runtime_type):
    if interaction_runtime_type == 'SurfaceToSurfaceStd':
        return 'SurfaceToSurfaceStdState'
    if interaction_runtime_type == 'SurfaceToSurfaceExp':
        return 'SurfaceToSurfaceExpState'
    raise pb_AuditContractError('UNSUPPORTED_INTERACTION_TYPE_FOR_STATE_MAPPING')

def pb_main_audit_interaction_state_source_closure(interaction_mapping_result):
    print('PART_B_MAIN_INTERACTION_STATE_SOURCE_CLOSURE_BEGIN')
    all_models_close = True
    results = {}
    target_index = 0
    while target_index < len(pb_MODEL_TARGETS):
        target = pb_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[model_name]
        interaction_records = interaction_mapping_result['records'][model_label]['repository_records']
        source_mapping = interaction_mapping_result['records'][model_label]['source_mapping']
        expected_keys = tuple(sorted([record['key'] for record in interaction_records]))
        step_keys = pb_sorted_keys(model.steps)
        model_close = True
        step_signatures = []
        step_index = 0
        print('MODEL_INTERACTION_STATE_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        while step_index < len(step_keys):
            step_key = step_keys[step_index]
            repository = model.steps[step_key].interactionStates
            state_keys = tuple([str(value) for value in pb_sorted_keys(repository)])
            key_match = state_keys == expected_keys
            state_types_match = True
            source_mappings_present = True
            record_index = 0
            while record_index < len(interaction_records):
                interaction_record = interaction_records[record_index]
                interaction_key = interaction_record['key']
                expected_type = pb_main_expected_interaction_state_type(interaction_record['runtime_type'])
                state_present = interaction_key in repository
                source_record = source_mapping.get(interaction_key)
                source_mapping_present = source_record is not None
                source_step_scope = source_record['step_scope'] if source_mapping_present else 'NONE'
                actual_type = 'NONE'
                type_match = False
                pb_set_context('PART_B_MAIN_INTERACTION_STATE_SOURCE_CLOSURE', 'interactionState.key;runtimeType;sourceContactPairStepScope', expected_type, model_name, 'steps[%s].interactionStates' % str(step_key), interaction_key, 'MODEL_REPOSITORY_PLUS_SOURCE_MAPPING', record_index)
                if state_present:
                    state_object = repository[interaction_key]
                    actual_type = pb_type_name(state_object)
                    type_match = actual_type == expected_type
                print('INTERACTION_STATE_SOURCE_MAPPING_RECORD_BEGIN')
                print('MODEL_LABEL=%s' % model_label)
                print('STEP_NAME=%s' % pb_ascii_safe(step_key))
                print('INTERACTION_KEY=%s' % pb_ascii_safe(interaction_key))
                print('INTERACTION_RUNTIME_TYPE=%s' % interaction_record['runtime_type'])
                print('STATE_KEY_PRESENT=%s' % pb_yes_no(state_present))
                print('STATE_RUNTIME_TYPE=%s' % actual_type)
                print('EXPECTED_STATE_RUNTIME_TYPE=%s' % expected_type)
                print('STATE_RUNTIME_TYPE_MATCH=%s' % pb_yes_no(type_match))
                print('SOURCE_CONTACT_PAIR_MAPPING_PRESENT=%s' % pb_yes_no(source_mapping_present))
                print('SOURCE_CONTACT_PAIR_STEP_SCOPE=%s' % pb_ascii_safe(source_step_scope))
                print('INTERACTION_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
                print('INTERACTION_STATE_SOURCE_MAPPING_RECORD_END')
                if not type_match:
                    state_types_match = False
                if not source_mapping_present:
                    source_mappings_present = False
                record_index += 1
            step_close = key_match and state_types_match and source_mappings_present
            print('STEP_INTERACTION_STATE_KEY_SET_EXACT_MATCH=%s' % pb_yes_no(key_match))
            print('STEP_INTERACTION_STATE_TYPE_MAPPING_MATCH=%s' % pb_yes_no(state_types_match))
            print('STEP_SOURCE_CONTACT_PAIR_MAPPINGS_PRESENT=%s' % pb_yes_no(source_mappings_present))
            print('STEP_INTERACTION_STATE_SOURCE_CLOSURE=%s' % pb_yes_no(step_close))
            if not step_close:
                model_close = False
            step_signatures.append((str(step_key), state_keys))
            step_index += 1
        print('MODEL_INTERACTION_STATE_SOURCE_CLOSURE=%s' % pb_yes_no(model_close))
        print('MODEL_INTERACTION_STATE_SOURCE_CLOSURE_END')
        if not model_close:
            all_models_close = False
        results[model_label] = {'step_signatures': tuple(step_signatures), 'required_contract': model_close}
        target_index += 1
    print('INTERACTION_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INTERACTION_STATE_PROPAGATION_CONTRACT_SCOPE=SOURCE_CREATION_STEP_PLUS_STEP_KEY_AND_RUNTIME_TYPE')
    print('ALL_MODEL_INTERACTION_STATE_SOURCE_CLOSURES_PASS=%s' % pb_yes_no(all_models_close))
    print('PART_B_MAIN_INTERACTION_STATE_SOURCE_CLOSURE_CONTRACT=%s' % pb_yes_no(all_models_close))
    print('PART_B_MAIN_INTERACTION_STATE_SOURCE_CLOSURE_END')
    return {'records': results, 'required_contract': all_models_close}

def pb_main_step_interaction_state_signature(model):
    result = []
    step_keys = pb_sorted_keys(model.steps)
    step_index = 0
    while step_index < len(step_keys):
        step_key = step_keys[step_index]
        repository = model.steps[step_key].interactionStates
        result.append((str(step_key), pb_repository_signature(repository)))
        step_index += 1
    return tuple(result)

def pb_capture_part_b_main_snapshot():
    snapshot = pb_capture_snapshot()
    state_records = []
    target_index = 0
    while target_index < len(pb_MODEL_TARGETS):
        model_label = pb_MODEL_TARGETS[target_index][0]
        model_name = pb_MODEL_TARGETS[target_index][1]
        state_records.append((model_label, pb_main_step_interaction_state_signature(mdb.models[model_name])))
        target_index += 1
    snapshot['interaction_state_records'] = tuple(state_records)
    return snapshot

def pb_compare_part_b_main_snapshots(before_snapshot, after_snapshot):
    base_pass = pb_compare_snapshots(before_snapshot, after_snapshot)
    state_pass = before_snapshot['interaction_state_records'] == after_snapshot['interaction_state_records']
    print('AUDITED_INTERACTION_STATE_REPOSITORIES_UNCHANGED=%s' % pb_yes_no(state_pass))
    required_pass = base_pass and state_pass
    print('PART_B_MAIN_READ_ONLY_INVARIANTS=%s' % ('PASS' if required_pass else 'FAIL'))
    return required_pass

def pb_main_audit_cross_model_findings(tie_result, interaction_result, property_result, state_result):
    print('PART_B_MAIN_CROSS_MODEL_FINDINGS_BEGIN')
    native_property_match = property_result['records']['T120_NATIVE']['signatures'] == property_result['records']['T360_NATIVE']['signatures']
    analysis_property_match = property_result['records']['T120_ANALYSIS']['signatures'] == property_result['records']['T360_ANALYSIS']['signatures']
    native_state_match = state_result['records']['T120_NATIVE']['step_signatures'] == state_result['records']['T360_NATIVE']['step_signatures']
    analysis_state_match = state_result['records']['T120_ANALYSIS']['step_signatures'] == state_result['records']['T360_ANALYSIS']['step_signatures']
    print('T120_T360_NATIVE_SOURCE_CONTACT_PROPERTY_SIGNATURE_EXACT_MATCH=%s' % pb_yes_no(native_property_match))
    print('T120_T360_ANALYSIS_SOURCE_CONTACT_PROPERTY_SIGNATURE_EXACT_MATCH=%s' % pb_yes_no(analysis_property_match))
    print('T120_T360_NATIVE_INTERACTION_STATE_KEY_SIGNATURE_EXACT_MATCH=%s' % pb_yes_no(native_state_match))
    print('T120_T360_ANALYSIS_INTERACTION_STATE_KEY_SIGNATURE_EXACT_MATCH=%s' % pb_yes_no(analysis_state_match))
    print('T360_ANALYSIS_SOURCE_ONLY_TIE_COUNT=%d' % len(tie_result['records']['T360_ANALYSIS']['source_only']))
    print('CROSS_MODEL_DIFFERENCES_ARE_FINDINGS_NOT_AUTOMATIC_FAILURE=YES')
    print('PART_B_MAIN_CROSS_MODEL_FINDINGS_END')
    return {'required_contract': True}

def pb_evaluate_part_b_main_contracts(inventory_contract, tie_result, interaction_result, property_result, state_result, comparison_result):
    required_contract = inventory_contract and tie_result['required_contract'] and interaction_result['required_contract'] and property_result['required_contract'] and state_result['required_contract'] and comparison_result['required_contract']
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_MAIN_CONTRACT_SUMMARY_BEGIN')
    print('PART_B_INVENTORY_LOCK_CONTRACT=%s' % pb_yes_no(inventory_contract))
    print('PART_B_MAIN_TIE_SOURCE_CLOSURE_CONTRACT=%s' % pb_yes_no(tie_result['required_contract']))
    print('PART_B_MAIN_CONTACT_PAIR_SOURCE_CLOSURE_CONTRACT=%s' % pb_yes_no(interaction_result['required_contract']))
    print('PART_B_MAIN_CONTACT_PROPERTY_SOURCE_CLOSURE_CONTRACT=%s' % pb_yes_no(property_result['required_contract']))
    print('PART_B_MAIN_INTERACTION_STATE_SOURCE_CLOSURE_CONTRACT=%s' % pb_yes_no(state_result['required_contract']))
    print('T360_ANALYSIS_SOURCE_ONLY_TIES_RESOLVED=%s' % pb_yes_no(tie_result['required_contract']))
    print('CONTACTPROPERTY_TANGENTIAL_SOURCE_MAPPING_RESOLVED=%s' % pb_yes_no(property_result['required_contract']))
    print('INTERACTION_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INTERACTION_STATE_VALUE_MEMBER_CONTRACT=NOT_REQUIRED_FOR_SOURCE_FAITHFUL_KEY_TYPE_CLOSURE')
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_MAIN_REQUIRED_CONTRACTS_PASS=%s' % pb_yes_no(required_contract))
    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_GENERATION_AUTHORIZED=%s' % pb_yes_no(required_contract))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    if required_contract:
        print('NEXT_STEP=GENERATE_MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_AUDIT')
    else:
        print('NEXT_STEP=STOP_AND_REVIEW_PART_B_MAIN_FAILED_CONTRACT')
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_MAIN_CONTRACT_SUMMARY_END')
    return required_contract


# ==============================================
# Embedded Load/Output Revision 2 implementation
# ==============================================

import hashlib
import os
import re
import traceback
lo_SCRIPT_NAME = 'UCFT_MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_AUDIT_REV2.py'
lo_SCRIPT_REVISION = 2
lo_SCRIPT_BUILD_MARKER = 'UCFT_M6_LOAD_OUTPUT_SOURCE_CLOSURE_R2_CANONICAL_NATIVE_APPLICABILITY_BOUNDARY_STATE_FIX'
lo_EXPECTED_CAE_PATH = 'C:\\03SCI\\abaqus-UCFT test\\GS_boundary.cae'
lo_EXPECTED_WORKING_DIRECTORY = 'C:\\03SCI\\abaqus-UCFT test'
lo_T120_NATIVE_CANONICAL_INPUT_PATH = 'C:\\03SCI\\abaqus-UCFT test\\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp'
lo_T120_NATIVE_CANONICAL_INPUT_SHA256 = '38a6c82fce9fce7d85134bafe9595bb4164527eddba452990fd7207de850c173'
lo_T360_NATIVE_CANONICAL_INPUT_PATH = 'C:\\03SCI\\abaqus-UCFT test\\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp'
lo_T360_NATIVE_CANONICAL_INPUT_SHA256 = 'bf5c21d85c52ee5c67d926ea9b144f7263c34191b03aa8daf064258e8014f8d1'
lo_T360_ANALYSIS_CANONICAL_INPUT_PATH = 'C:\\03SCI\\abaqus-UCFT test\\Job_UCFT_T360_GS_EXPLICIT.inp'
lo_T360_ANALYSIS_CANONICAL_INPUT_SHA256 = '3468bc298654d681b94485ed0e9367e95a72825d98aaa3c3292cbdc8d78ce7d4'
lo_CANONICAL_SOURCE_FILES = {'T120_NATIVE': {'path': lo_T120_NATIVE_CANONICAL_INPUT_PATH, 'sha256': lo_T120_NATIVE_CANONICAL_INPUT_SHA256, 'route': 'CANONICAL_NATIVE_EXTERNAL_INPUT'}, 'T360_NATIVE': {'path': lo_T360_NATIVE_CANONICAL_INPUT_PATH, 'sha256': lo_T360_NATIVE_CANONICAL_INPUT_SHA256, 'route': 'CANONICAL_NATIVE_EXTERNAL_INPUT'}, 'T360_ANALYSIS': {'path': lo_T360_ANALYSIS_CANONICAL_INPUT_PATH, 'sha256': lo_T360_ANALYSIS_CANONICAL_INPUT_SHA256, 'route': 'CANONICAL_ANALYSIS_EXTERNAL_INPUT'}}
lo_EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES = {'T120_NATIVE': {'edited': '1', 'last_synch_count': 1785628349.41, 'last_synch_tolerance': 0.1, 'sieblock_count': 703, 'sequence_sha256': 'ccf75506e581a5cd08d6dabfd5e0c3032aae0dbb0db8902b80f23fd18a7e6375', 'cload_count': 1, 'dload_count': 0, 'dsload_count': 0}, 'T360_NATIVE': {'edited': '1', 'last_synch_count': 1785633564.41, 'last_synch_tolerance': 0.1, 'sieblock_count': 703, 'sequence_sha256': '2a16132ead2c7715676ce4ed1bf03866f8369e9dcee06cd40450ff9f5b1c119b', 'cload_count': 1, 'dload_count': 0, 'dsload_count': 0}}
lo_MODEL_TARGETS = (('T120_NATIVE', 'Buckle-Test-T120-0707', 'CANONICAL_NATIVE_EXTERNAL_INPUT', 703), ('T360_NATIVE', 'Buckle-Test-T120-360-0707', 'CANONICAL_NATIVE_EXTERNAL_INPUT', 703), ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT', 'KEYWORDBLOCK', 762), ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT', 'CANONICAL_ANALYSIS_EXTERNAL_INPUT', 0))
lo_EXPECTED_NATIVE_LOAD_REGIONS = {'Load-1': ('', '0', '0', '0'), 'Load-2': ('RP2', 'Assembly', '1', '1', '0'), 'Load-3': ('_PickedSurf1739', 'Assembly', '1', '9', '1')}
lo_EXPECTED_NATIVE_LOAD_RUNTIME_TYPES = {'Load-1': 'Gravity', 'Load-2': 'ConcentratedForce', 'Load-3': 'Pressure'}
lo_EXPECTED_NATIVE_LOAD_STATE_RUNTIME_TYPES = {'Load-1': 'GravityState', 'Load-2': 'ConcentratedForceState', 'Load-3': 'PressureState'}
lo_EXPECTED_NATIVE_LOAD_KEYS = ('Load-1', 'Load-2', 'Load-3')
lo_EXPECTED_NATIVE_CFORCE_VALUES = {'cf1': 0.0, 'cf2': 0.0, 'cf3': 1.0, 'cf1State': 'UNSET', 'cf2State': 'UNSET', 'cf3State': 'SET', 'amplitude': '', 'amplitudeState': 'UNSET'}
lo_EXPECTED_NATIVE_INACTIVE_TOKEN = 'VALUEERROR_NOT_PRESENT_DISABLED_OR_NOT_ACTIVE_IN_SPECIFIED_STEP'
lo_NUMERIC_TOLERANCE = 1e-12
lo_EXPECTED_MODEL_INVENTORY = {'T120_NATIVE': {'amplitudes': {'SmoothStepAmplitude': 1}, 'boundaryConditions': {'DisplacementBC': 6}, 'loads': {'ConcentratedForce': 1, 'Gravity': 1, 'Pressure': 1}, 'steps': {'BuckleStep': 1, 'InitialStep': 1}, 'fieldOutputRequests': {'FieldOutputRequest': 1}, 'historyOutputRequests': {'HistoryOutputRequest': 3}}, 'T360_NATIVE': {'amplitudes': {'SmoothStepAmplitude': 1}, 'boundaryConditions': {'DisplacementBC': 6}, 'loads': {'ConcentratedForce': 1, 'Gravity': 1, 'Pressure': 1}, 'steps': {'BuckleStep': 1, 'InitialStep': 1}, 'fieldOutputRequests': {'FieldOutputRequest': 1}, 'historyOutputRequests': {'HistoryOutputRequest': 3}}, 'T120_ANALYSIS': {'amplitudes': {'SmoothStepAmplitude': 1}, 'boundaryConditions': {'DisplacementBC': 10}, 'loads': {}, 'steps': {'ExplicitDynamicsStep': 1, 'InitialStep': 1}, 'fieldOutputRequests': {'FieldOutputRequest': 1}, 'historyOutputRequests': {'HistoryOutputRequest': 3}}, 'T360_ANALYSIS': {'amplitudes': {'SmoothStepAmplitude': 1}, 'boundaryConditions': {'DisplacementBC': 84}, 'loads': {}, 'steps': {'ExplicitDynamicsStep': 1, 'InitialStep': 1}, 'fieldOutputRequests': {'FieldOutputRequest': 3}, 'historyOutputRequests': {'HistoryOutputRequest': 3}}}
lo_MODEL_REPOSITORY_NAMES = ('amplitudes', 'boundaryConditions', 'loads', 'steps', 'fieldOutputRequests', 'historyOutputRequests')
lo_SOURCE_CAPTURE_KEYWORDS = ('AMPLITUDE', 'BOUNDARY', 'BUCKLE', 'BULK VISCOSITY', 'CLOAD', 'CONTACT OUTPUT', 'DLOAD', 'DSLOAD', 'DYNAMIC', 'ELEMENT FILE', 'ELEMENT OUTPUT', 'ELEMENT PRINT', 'EL FILE', 'EL PRINT', 'ENERGY OUTPUT', 'FIELD OUTPUT', 'FIXED MASS SCALING', 'HISTORY OUTPUT', 'MODAL OUTPUT', 'NODE FILE', 'NODE OUTPUT', 'NODE PRINT', 'OUTPUT', 'RESTART', 'STEP', 'VARIABLE MASS SCALING')
lo_LOAD_KEYWORDS = ('CLOAD', 'DLOAD', 'DSLOAD')
lo_OUTPUT_KEYWORDS = ('OUTPUT', 'FIELD OUTPUT', 'HISTORY OUTPUT', 'NODE OUTPUT', 'ELEMENT OUTPUT', 'CONTACT OUTPUT', 'ENERGY OUTPUT', 'MODAL OUTPUT', 'NODE PRINT', 'ELEMENT PRINT', 'EL PRINT', 'NODE FILE', 'ELEMENT FILE', 'EL FILE', 'RESTART')
lo_ALLOWED_BC_STATE_STATUS = ('CREATED', 'DEACTIVATED', 'INSTANCE_NOT_APPLICABLE', 'MODIFIED', 'MODIFIED_FROM_BASE_STATE', 'NO_CHANGE', 'NOT_YET_ACTIVE', 'PROPAGATED', 'PROPAGATED_FROM_BASE_STATE')
lo_ALLOWED_LOAD_STATE_STATUS = ('CREATED', 'DEACTIVATED', 'MODIFIED', 'MODIFIED_FROM_BASE_STATE', 'NO_CHANGE', 'PROPAGATED', 'PROPAGATED_FROM_BASE_STATE')
lo_CURRENT_STAGE = 'NOT_STARTED'
lo_CURRENT_MEMBER = 'NONE'
lo_CURRENT_OBJECT_TYPE = 'NONE'
lo_CURRENT_MODEL = 'NONE'
lo_CURRENT_STEP = 'NONE'
lo_CURRENT_REPOSITORY = 'NONE'
lo_CURRENT_OBJECT_KEY = 'NONE'
lo_CURRENT_SOURCE_ROUTE = 'NONE'
lo_CURRENT_SOURCE_INDEX = -1

class lo_AuditContractError(Exception):
    pass
try:
    lo_TEXT_TYPE = unicode
    lo_BINARY_TYPE = str
except NameError:
    lo_TEXT_TYPE = str
    lo_BINARY_TYPE = bytes

def lo_set_context(stage, member, object_type, model_name, step_name, repository_name, object_key, source_route, source_index):
    global lo_CURRENT_STAGE
    global lo_CURRENT_MEMBER
    global lo_CURRENT_OBJECT_TYPE
    global lo_CURRENT_MODEL
    global lo_CURRENT_STEP
    global lo_CURRENT_REPOSITORY
    global lo_CURRENT_OBJECT_KEY
    global lo_CURRENT_SOURCE_ROUTE
    global lo_CURRENT_SOURCE_INDEX
    lo_CURRENT_STAGE = stage
    lo_CURRENT_MEMBER = member
    lo_CURRENT_OBJECT_TYPE = object_type
    lo_CURRENT_MODEL = model_name
    lo_CURRENT_STEP = step_name
    lo_CURRENT_REPOSITORY = repository_name
    lo_CURRENT_OBJECT_KEY = object_key
    lo_CURRENT_SOURCE_ROUTE = source_route
    lo_CURRENT_SOURCE_INDEX = source_index

def lo_yes_no(value):
    if value:
        return 'YES'
    return 'NO'

def lo_type_name(value):
    return type(value).__name__

def lo_type_qualified_name(value):
    return '%s.%s' % (type(value).__module__, type(value).__name__)

def lo_text_value(value):
    if isinstance(value, lo_TEXT_TYPE):
        return value
    if isinstance(value, lo_BINARY_TYPE):
        try:
            return value.decode('utf-8')
        except UnicodeDecodeError:
            return value.decode('latin-1')
    return lo_TEXT_TYPE(value)

def lo_ascii_safe_text(value):
    escaped = lo_text_value(value).encode('unicode_escape')
    if isinstance(escaped, lo_TEXT_TYPE):
        return escaped
    return escaped.decode('ascii')

def lo_decode_localized_exception_bytes(raw_value):
    if isinstance(raw_value, lo_TEXT_TYPE):
        return raw_value
    if not isinstance(raw_value, lo_BINARY_TYPE):
        raw_value = lo_BINARY_TYPE(raw_value)
    try:
        return raw_value.decode('utf-8')
    except UnicodeDecodeError:
        pass
    try:
        return raw_value.decode('gb18030')
    except UnicodeDecodeError:
        pass
    return raw_value.decode('latin-1')

def lo_exception_ascii_safe_text(error):
    if isinstance(error, lo_TEXT_TYPE):
        decoded = error
    elif isinstance(error, lo_BINARY_TYPE):
        decoded = lo_decode_localized_exception_bytes(error)
    else:
        try:
            raw_value = error.__str__()
        except Exception:
            raw_value = repr(error)
        decoded = lo_decode_localized_exception_bytes(raw_value)
    escaped = decoded.encode('unicode_escape')
    if isinstance(escaped, lo_TEXT_TYPE):
        return escaped
    return escaped.decode('ascii')

def lo_normalize_path(value):
    return os.path.normcase(os.path.normpath(str(value)))

def lo_sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort(key=str)
    return tuple(keys)

def lo_sequence_text(values):
    if not values:
        return 'NONE'
    result = []
    index = 0
    while index < len(values):
        result.append(str(values[index]))
        index += 1
    return ';'.join(result)

def lo_count_text(counts):
    if not counts:
        return 'NONE'
    keys = list(counts.keys())
    keys.sort()
    values = []
    index = 0
    while index < len(keys):
        key = keys[index]
        values.append('%s=%d' % (key, counts[key]))
        index += 1
    return ';'.join(values)

def lo_type_count_map(repository):
    counts = {}
    keys = lo_sorted_keys(repository)
    index = 0
    while index < len(keys):
        runtime_type = lo_type_name(repository[keys[index]])
        counts[runtime_type] = counts.get(runtime_type, 0) + 1
        index += 1
    return counts

def lo_repository_signature(repository):
    keys = lo_sorted_keys(repository)
    records = []
    index = 0
    while index < len(keys):
        key = keys[index]
        records.append((str(key), lo_type_qualified_name(repository[key])))
        index += 1
    return tuple(records)

def lo_value_bytes(value):
    if isinstance(value, lo_BINARY_TYPE):
        return value
    if isinstance(value, lo_TEXT_TYPE):
        return value.encode('utf-8')
    return lo_TEXT_TYPE(value).encode('utf-8')

def lo_sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()

def lo_file_signature(file_path):
    stream = open(file_path, 'rb')
    try:
        data = stream.read()
    finally:
        stream.close()
    return (os.path.getsize(file_path), os.path.getmtime(file_path), lo_sha256_bytes(data))

def lo_keyword_block_signature(keyword_block):
    blocks = keyword_block.sieBlocks
    hashes = []
    index = 0
    while index < len(blocks):
        hashes.append(lo_sha256_bytes(lo_value_bytes(blocks[index])))
        index += 1
    return (str(keyword_block.edited), str(keyword_block.lastSynchCount), len(blocks), tuple(hashes))

def lo_keyword_name_from_block_line(line):
    value = line.strip()
    if not value.startswith('*'):
        return ''
    if value.startswith('**'):
        return ''
    value = value[1:]
    comma_index = value.find(',')
    if comma_index >= 0:
        value = value[:comma_index]
    return value.strip().upper()

def lo_keyword_block_exact_snapshot(model):
    blocks = model.keywordBlock.sieBlocks
    digest = hashlib.sha256()
    keyword_counts = {}
    index = 0
    while index < len(blocks):
        block_bytes = lo_value_bytes(blocks[index])
        digest.update(str(len(block_bytes)).encode('ascii'))
        digest.update(b':')
        digest.update(block_bytes)
        digest.update(b'\n')
        try:
            block_text = block_bytes.decode('utf-8')
        except UnicodeDecodeError:
            block_text = block_bytes.decode('latin-1')
        lines = block_text.splitlines()
        line_index = 0
        while line_index < len(lines):
            keyword = lo_keyword_name_from_block_line(lines[line_index])
            if keyword:
                keyword_counts[keyword] = keyword_counts.get(keyword, 0) + 1
            line_index += 1
        index += 1
    return {'edited': str(model.keywordBlock.edited), 'last_synch_count': float(model.keywordBlock.lastSynchCount), 'sieblock_count': len(blocks), 'sequence_sha256': digest.hexdigest(), 'cload_count': keyword_counts.get('CLOAD', 0), 'dload_count': keyword_counts.get('DLOAD', 0), 'dsload_count': keyword_counts.get('DSLOAD', 0)}

def lo_canonical_source_file_signatures():
    labels = list(lo_CANONICAL_SOURCE_FILES.keys())
    labels.sort()
    records = []
    index = 0
    while index < len(labels):
        label = labels[index]
        spec = lo_CANONICAL_SOURCE_FILES[label]
        records.append((label, lo_normalize_path(spec['path']), lo_file_signature(spec['path'])))
        index += 1
    return tuple(records)

def lo_model_repository(model, repository_name):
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
    raise lo_AuditContractError('UNSUPPORTED_MODEL_REPOSITORY')

def lo_step_state_repository_signature(step_object):
    return (lo_repository_signature(step_object.boundaryConditionStates), lo_repository_signature(step_object.loadStates), lo_repository_signature(step_object.interactionStates))

def lo_boundary_condition_snapshot(repository):
    keys = lo_sorted_keys(repository)
    records = []
    index = 0
    while index < len(keys):
        key = keys[index]
        value = repository[key]
        records.append((str(key), lo_type_qualified_name(value), str(value.name), str(value.distributionType), str(value.fixed), str(value.fieldName), str(value.category), str(value.region), str(value.localCsys)))
        index += 1
    return tuple(records)

def lo_amplitude_snapshot(repository):
    keys = lo_sorted_keys(repository)
    records = []
    index = 0
    while index < len(keys):
        key = keys[index]
        value = repository[key]
        records.append((str(key), lo_type_qualified_name(value), str(value.name), str(value.timeSpan), str(value.data)))
        index += 1
    return tuple(records)

def lo_step_snapshot(repository):
    keys = lo_sorted_keys(repository)
    records = []
    index = 0
    while index < len(keys):
        key = keys[index]
        value = repository[key]
        records.append((str(key), lo_type_qualified_name(value), str(value.name), str(value.procedureType), str(value.suppressed), str(value.explicit), str(value.perturbation), str(value.nonmechanical), lo_step_state_repository_signature(value)))
        index += 1
    return tuple(records)

def lo_capture_snapshot():
    model_names = list(mdb.models.keys())
    model_names.sort()
    job_names = list(mdb.jobs.keys())
    job_names.sort()
    model_records = []
    target_index = 0
    while target_index < len(lo_MODEL_TARGETS):
        model_label = lo_MODEL_TARGETS[target_index][0]
        model_name = lo_MODEL_TARGETS[target_index][1]
        model = mdb.models[model_name]
        assembly = model.rootAssembly
        model_records.append((model_label, model_name, lo_amplitude_snapshot(model.amplitudes), lo_boundary_condition_snapshot(model.boundaryConditions), lo_repository_signature(model.loads), lo_step_snapshot(model.steps), lo_repository_signature(model.fieldOutputRequests), lo_repository_signature(model.historyOutputRequests), lo_repository_signature(assembly.sets), lo_repository_signature(assembly.allSets), lo_repository_signature(assembly.allInternalSets), lo_keyword_block_signature(model.keywordBlock)))
        target_index += 1
    return {'model_names': tuple(model_names), 'job_names': tuple(job_names), 'job_repository': lo_repository_signature(mdb.jobs), 'mdb_path': str(mdb.pathName), 'working_directory': str(os.getcwd()), 'model_records': tuple(model_records), 'canonical_source_files': lo_canonical_source_file_signatures()}

def lo_compare_snapshots(before_snapshot, after_snapshot):
    checks = (('MODEL_NAMES_UNCHANGED', before_snapshot['model_names'] == after_snapshot['model_names']), ('JOB_NAMES_UNCHANGED', before_snapshot['job_names'] == after_snapshot['job_names']), ('JOB_REPOSITORY_UNCHANGED', before_snapshot['job_repository'] == after_snapshot['job_repository']), ('MDB_PATH_NAME_UNCHANGED', before_snapshot['mdb_path'] == after_snapshot['mdb_path']), ('WORKING_DIRECTORY_UNCHANGED', before_snapshot['working_directory'] == after_snapshot['working_directory']), ('AUDITED_MODEL_ASSEMBLY_AND_STATE_REPOSITORIES_UNCHANGED', before_snapshot['model_records'] == after_snapshot['model_records']), ('ALL_CANONICAL_SOURCE_FILES_UNCHANGED', before_snapshot['canonical_source_files'] == after_snapshot['canonical_source_files']))
    all_pass = True
    index = 0
    while index < len(checks):
        name = checks[index][0]
        value = checks[index][1]
        print('%s=%s' % (name, lo_yes_no(value)))
        if not value:
            all_pass = False
        index += 1
    print('READ_ONLY_INVARIANTS=%s' % ('PASS' if all_pass else 'FAIL'))
    return all_pass

def lo_identifier_normalized(value):
    return str(value).strip().upper()

def lo_assembly_prefix_normalized(value):
    normalized = lo_identifier_normalized(value)
    if normalized.startswith('ASSEMBLY_'):
        return normalized[len('ASSEMBLY_'):]
    return normalized

def lo_name_variants(value):
    normalized = lo_identifier_normalized(value)
    variants = [normalized]
    if normalized.endswith('-1'):
        variants.append(normalized[:-2])
    else:
        variants.append(normalized + '-1')
    return tuple(variants)

def lo_name_compatible(repository_name, source_name):
    repository_variants = lo_name_variants(repository_name)
    source_variants = lo_name_variants(source_name)
    repository_index = 0
    while repository_index < len(repository_variants):
        source_index = 0
        while source_index < len(source_variants):
            if repository_variants[repository_index] == source_variants[source_index]:
                return True
            source_index += 1
        repository_index += 1
    return False

def lo_keyword_name_from_line(line):
    value = line.strip()
    if not value.startswith('*'):
        return ''
    if value.startswith('**'):
        return ''
    value = value[1:]
    comma_index = value.find(',')
    if comma_index >= 0:
        value = value[:comma_index]
    return value.strip().upper()

def lo_keyword_parameters(keyword_line):
    parts = keyword_line.split(',')
    parameters = {}
    flags = []
    index = 1
    while index < len(parts):
        item = parts[index].strip()
        if item:
            pair = item.split('=', 1)
            if len(pair) == 2:
                parameters[pair[0].strip().upper()] = pair[1].strip()
            else:
                flags.append(item.upper())
        index += 1
    return (parameters, tuple(flags))

def lo_source_data_lines(lines, keyword_index):
    result = []
    index = keyword_index + 1
    while index < len(lines):
        value = lines[index].strip()
        if value.startswith('*'):
            break
        if value and (not value.startswith('**')):
            result.append(value)
        index += 1
    return tuple(result)

def lo_preceding_comments(lines, keyword_index):
    start = keyword_index
    while start > 0 and lines[start - 1].lstrip().startswith('**'):
        start -= 1
    return tuple(lines[start:keyword_index])

def lo_source_object_name_from_comments(comments):
    index = len(comments) - 1
    while index >= 0:
        value = comments[index].strip()
        upper = value.upper()
        name_marker = 'NAME:'
        type_marker = 'TYPE:'
        name_index = upper.find(name_marker)
        if name_index >= 0:
            start = name_index + len(name_marker)
            type_index = upper.find(type_marker, start)
            if type_index >= 0:
                return value[start:type_index].strip()
            return value[start:].strip()
        index -= 1
    return 'NONE'

def lo_read_source_text(model_label, model_name, source_route):
    if source_route != 'KEYWORDBLOCK':
        if model_label not in lo_CANONICAL_SOURCE_FILES:
            raise lo_AuditContractError('CANONICAL_SOURCE_SPEC_MISSING')
        spec = lo_CANONICAL_SOURCE_FILES[model_label]
        if spec['route'] != source_route:
            raise lo_AuditContractError('CANONICAL_SOURCE_ROUTE_MISMATCH')
        lo_set_context('READ_CANONICAL_EXTERNAL_SOURCE', 'binary_content', 'InputFile', model_name, 'NONE', 'NONE', model_label, source_route, -1)
        stream = open(spec['path'], 'rb')
        try:
            data = stream.read()
        finally:
            stream.close()
        try:
            source_text = data.decode('utf-8')
        except UnicodeDecodeError:
            source_text = data.decode('latin-1')
        return (source_text, source_route)
    blocks = mdb.models[model_name].keywordBlock.sieBlocks
    text_blocks = []
    index = 0
    while index < len(blocks):
        block = blocks[index]
        if isinstance(block, lo_TEXT_TYPE):
            text_blocks.append(block)
        elif isinstance(block, lo_BINARY_TYPE):
            try:
                text_blocks.append(block.decode('utf-8'))
            except UnicodeDecodeError:
                text_blocks.append(block.decode('latin-1'))
        else:
            text_blocks.append(lo_TEXT_TYPE(block))
        index += 1
    return ('\n'.join(text_blocks), 'KEYWORDBLOCK')

def lo_parse_source_model(model_label, model_name, source_route):
    lo_set_context('PARSE_LOAD_OUTPUT_SOURCE_MODEL', 'keyword;parameters;flags;data;comments;step_scope', 'SourceText', model_name, 'NONE', 'NONE', 'NONE', source_route, -1)
    text, actual_route = lo_read_source_text(model_label, model_name, source_route)
    lines = text.splitlines()
    current_step = 'Initial'
    records = []
    counts = {}
    index = 0
    while index < len(lines):
        line = lines[index]
        keyword = lo_keyword_name_from_line(line)
        if keyword:
            counts[keyword] = counts.get(keyword, 0) + 1
            parameters, flags = lo_keyword_parameters(line)
            data_lines = lo_source_data_lines(lines, index)
            comments = lo_preceding_comments(lines, index)
            if keyword == 'STEP':
                current_step = parameters.get('NAME', 'UNNAMED_STEP')
            if keyword in lo_SOURCE_CAPTURE_KEYWORDS:
                records.append({'keyword': keyword, 'line_number': index + 1, 'keyword_line': line.strip(), 'parameters': parameters, 'flags': flags, 'data_lines': data_lines, 'comments': comments, 'object_name': lo_source_object_name_from_comments(comments), 'step_scope': current_step})
            if keyword == 'END STEP':
                current_step = 'MODEL_DATA'
        index += 1
    print('LOAD_OUTPUT_SOURCE_MODEL_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SOURCE_ROUTE=%s' % actual_route)
    print('SOURCE_CAPTURED_RECORD_COUNT=%d' % len(records))
    print('SOURCE_AMPLITUDE_COUNT=%d' % counts.get('AMPLITUDE', 0))
    print('SOURCE_BOUNDARY_COUNT=%d' % counts.get('BOUNDARY', 0))
    print('SOURCE_LOAD_KEYWORD_COUNT=%d' % sum([counts.get(keyword, 0) for keyword in lo_LOAD_KEYWORDS]))
    print('SOURCE_OUTPUT_KEYWORD_COUNT=%d' % sum([counts.get(keyword, 0) for keyword in lo_OUTPUT_KEYWORDS]))
    print('SOURCE_STEP_COUNT=%d' % counts.get('STEP', 0))
    print('SOURCE_BUCKLE_COUNT=%d' % counts.get('BUCKLE', 0))
    print('SOURCE_DYNAMIC_COUNT=%d' % counts.get('DYNAMIC', 0))
    print('SOURCE_FIXED_MASS_SCALING_COUNT=%d' % counts.get('FIXED MASS SCALING', 0))
    print('LOAD_OUTPUT_SOURCE_MODEL_END')
    return {'route': actual_route, 'records': tuple(records), 'counts': counts}

def lo_parse_all_sources():
    print('LOAD_OUTPUT_SOURCE_PARSE_BEGIN')
    results = {}
    target_index = 0
    while target_index < len(lo_MODEL_TARGETS):
        target = lo_MODEL_TARGETS[target_index]
        results[target[0]] = lo_parse_source_model(target[0], target[1], target[2])
        target_index += 1
    print('LOAD_OUTPUT_SOURCE_PARSE_END')
    return results

def lo_validate_native_keywordblock_recovery(model_label, model_name):
    expected = lo_EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES[model_label]
    actual = lo_keyword_block_exact_snapshot(mdb.models[model_name])
    edited_match = actual['edited'] == expected['edited']
    last_synch_match = abs(actual['last_synch_count'] - expected['last_synch_count']) <= expected['last_synch_tolerance']
    count_match = actual['sieblock_count'] == expected['sieblock_count']
    sequence_match = actual['sequence_sha256'] == expected['sequence_sha256']
    cload_match = actual['cload_count'] == expected['cload_count']
    dload_match = actual['dload_count'] == expected['dload_count']
    dsload_match = actual['dsload_count'] == expected['dsload_count']
    print('NATIVE_KEYWORDBLOCK_RECOVERY_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('EDITED=%s|EXPECTED=%s|MATCH=%s' % (actual['edited'], expected['edited'], lo_yes_no(edited_match)))
    print('LAST_SYNCH_COUNT=%.12g|EXPECTED=%.12g|TOLERANCE=%.12g|MATCH=%s' % (actual['last_synch_count'], expected['last_synch_count'], expected['last_synch_tolerance'], lo_yes_no(last_synch_match)))
    print('SIEBLOCK_COUNT=%d|EXPECTED=%d|MATCH=%s' % (actual['sieblock_count'], expected['sieblock_count'], lo_yes_no(count_match)))
    print('SEQUENCE_SHA256=%s|EXPECTED=%s|MATCH=%s' % (actual['sequence_sha256'], expected['sequence_sha256'], lo_yes_no(sequence_match)))
    print('CLOAD_DLOAD_DSLOAD=%d;%d;%d|EXPECTED=%d;%d;%d|MATCH=%s' % (actual['cload_count'], actual['dload_count'], actual['dsload_count'], expected['cload_count'], expected['dload_count'], expected['dsload_count'], lo_yes_no(cload_match and dload_match and dsload_match)))
    recovery_pass = edited_match and last_synch_match and count_match and sequence_match and cload_match and dload_match and dsload_match
    print('MODEL_KEYWORDBLOCK_RECOVERED=%s' % lo_yes_no(recovery_pass))
    print('NATIVE_KEYWORDBLOCK_RECOVERY_RECORD_END')
    return recovery_pass

def lo_validate_exact_targets():
    lo_set_context('VALIDATE_EXACT_TARGETS', 'path;working_directory;models;canonical_source_hashes;native_keywordblock_recovery', 'Mdb', 'NONE', 'NONE', 'NONE', 'NONE', 'NONE', -1)
    print('EXACT_TARGET_VALIDATION_BEGIN')
    path_match = lo_normalize_path(lo_EXPECTED_CAE_PATH) == lo_normalize_path(mdb.pathName)
    cwd_match = lo_normalize_path(lo_EXPECTED_WORKING_DIRECTORY) == lo_normalize_path(os.getcwd())
    print('EXACT_CAE_PATH_MATCH=%s' % lo_yes_no(path_match))
    print('EXACT_WORKING_DIRECTORY_MATCH=%s' % lo_yes_no(cwd_match))
    if not path_match:
        raise lo_AuditContractError('EXACT_CAE_PATH_MISMATCH')
    if not cwd_match:
        raise lo_AuditContractError('EXACT_WORKING_DIRECTORY_MISMATCH')
    model_names = set(mdb.models.keys())
    target_index = 0
    while target_index < len(lo_MODEL_TARGETS):
        model_label = lo_MODEL_TARGETS[target_index][0]
        model_name = lo_MODEL_TARGETS[target_index][1]
        present = model_name in model_names
        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (model_label, model_name, lo_yes_no(present)))
        if not present:
            raise lo_AuditContractError('REQUIRED_MODEL_MISSING')
        target_index += 1
    source_labels = list(lo_CANONICAL_SOURCE_FILES.keys())
    source_labels.sort()
    source_index = 0
    while source_index < len(source_labels):
        model_label = source_labels[source_index]
        spec = lo_CANONICAL_SOURCE_FILES[model_label]
        present = os.path.isfile(spec['path'])
        print('CANONICAL_SOURCE_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('SOURCE_ROUTE=%s' % spec['route'])
        print('SOURCE_PATH=%s' % spec['path'])
        print('SOURCE_FILE_PRESENT=%s' % lo_yes_no(present))
        if not present:
            raise lo_AuditContractError('CANONICAL_SOURCE_FILE_MISSING')
        actual_hash = lo_file_signature(spec['path'])[2]
        hash_match = actual_hash == spec['sha256']
        print('SOURCE_SHA256=%s' % actual_hash)
        print('EXPECTED_SHA256=%s' % spec['sha256'])
        print('SOURCE_SHA256_MATCH=%s' % lo_yes_no(hash_match))
        print('CANONICAL_SOURCE_RECORD_END')
        if not hash_match:
            raise lo_AuditContractError('CANONICAL_SOURCE_FILE_HASH_MISMATCH')
        source_index += 1
    t120_recovered = lo_validate_native_keywordblock_recovery('T120_NATIVE', 'Buckle-Test-T120-0707')
    t360_recovered = lo_validate_native_keywordblock_recovery('T360_NATIVE', 'Buckle-Test-T120-360-0707')
    recovered = t120_recovered and t360_recovered
    print('CAE_REOPEN_WITHOUT_SAVE_RECOVERY_CONTRACT=%s' % ('PASS' if recovered else 'FAIL'))
    print('CAE_REOPEN_WITHOUT_SAVE_REQUIRED=%s' % lo_yes_no(not recovered))
    if not recovered:
        raise lo_AuditContractError('CAE_SESSION_NOT_AT_RECOVERED_NATIVE_BASELINE')
    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')

def lo_validate_inventory_lock():
    lo_set_context('VALIDATE_LOAD_OUTPUT_INVENTORY_LOCK', 'repository_type_counts;source_route', 'Repository', 'NONE', 'NONE', 'NONE', 'NONE', 'NONE', -1)
    print('LOAD_OUTPUT_INVENTORY_LOCK_BEGIN')
    all_match = True
    target_index = 0
    while target_index < len(lo_MODEL_TARGETS):
        target = lo_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        expected_route = target[2]
        expected_blocks = target[3]
        model = mdb.models[model_name]
        expected_inventory = lo_EXPECTED_MODEL_INVENTORY[model_label]
        repository_index = 0
        model_match = True
        print('MODEL_LOAD_OUTPUT_INVENTORY_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        while repository_index < len(lo_MODEL_REPOSITORY_NAMES):
            repository_name = lo_MODEL_REPOSITORY_NAMES[repository_index]
            repository = lo_model_repository(model, repository_name)
            actual_counts = lo_type_count_map(repository)
            expected_counts = expected_inventory[repository_name]
            counts_match = actual_counts == expected_counts
            print('REPOSITORY_NAME=%s' % repository_name)
            print('EXPECTED_RUNTIME_TYPE_COUNTS=%s' % lo_count_text(expected_counts))
            print('ACTUAL_RUNTIME_TYPE_COUNTS=%s' % lo_count_text(actual_counts))
            print('RUNTIME_TYPE_COUNTS_MATCH=%s' % lo_yes_no(counts_match))
            if not counts_match:
                model_match = False
            repository_index += 1
        actual_blocks = len(model.keywordBlock.sieBlocks)
        block_match = actual_blocks == expected_blocks
        print('EXPECTED_SOURCE_ROUTE=%s' % expected_route)
        print('EXPECTED_SIEBLOCK_COUNT=%d' % expected_blocks)
        print('ACTUAL_SIEBLOCK_COUNT=%d' % actual_blocks)
        print('SOURCE_ROUTE_BLOCK_COUNT_MATCH=%s' % lo_yes_no(block_match))
        print('MODEL_LOAD_OUTPUT_INVENTORY_CONTRACT=%s' % lo_yes_no(model_match and block_match))
        print('MODEL_LOAD_OUTPUT_INVENTORY_END')
        if not (model_match and block_match):
            all_match = False
        target_index += 1
    print('LOAD_OUTPUT_INVENTORY_LOCK_CONTRACT=%s' % lo_yes_no(all_match))
    print('LOAD_OUTPUT_INVENTORY_LOCK_END')
    return all_match

def lo_flatten_numeric_sequence(value, result):
    if isinstance(value, (tuple, list)):
        index = 0
        while index < len(value):
            lo_flatten_numeric_sequence(value[index], result)
            index += 1
        return
    result.append(float(value))

def lo_source_numeric_values(data_lines):
    result = []
    line_index = 0
    while line_index < len(data_lines):
        values = data_lines[line_index].split(',')
        value_index = 0
        while value_index < len(values):
            item = values[value_index].strip()
            if item:
                try:
                    result.append(float(item))
                except ValueError:
                    pass
            value_index += 1
        line_index += 1
    return tuple(result)

def lo_numeric_sequences_match(left_values, right_values, tolerance):
    if len(left_values) != len(right_values):
        return False
    index = 0
    while index < len(left_values):
        if abs(left_values[index] - right_values[index]) > tolerance:
            return False
        index += 1
    return True

def lo_source_records_by_keyword(source_result, keyword):
    records = []
    index = 0
    while index < len(source_result['records']):
        record = source_result['records'][index]
        if record['keyword'] == keyword:
            records.append(record)
        index += 1
    return tuple(records)

def lo_audit_amplitude_source_closure(source_results):
    print('AMPLITUDE_SOURCE_CLOSURE_BEGIN')
    all_models_close = True
    results = {}
    target_index = 0
    while target_index < len(lo_MODEL_TARGETS):
        target = lo_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[model_name]
        repository = model.amplitudes
        repository_keys = lo_sorted_keys(repository)
        source_records = lo_source_records_by_keyword(source_results[model_label], 'AMPLITUDE')
        model_close = True
        mappings = []
        repository_index = 0
        print('MODEL_AMPLITUDE_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('REPOSITORY_AMPLITUDE_COUNT=%d' % len(repository_keys))
        print('SOURCE_AMPLITUDE_COUNT=%d' % len(source_records))
        while repository_index < len(repository_keys):
            repository_key = repository_keys[repository_index]
            amplitude = repository[repository_key]
            candidates = []
            source_index = 0
            lo_set_context('AUDIT_AMPLITUDE_SOURCE_MAPPING', 'name;timeSpan;data', lo_type_name(amplitude), model_name, 'MODEL_DATA', 'amplitudes', str(repository_key), source_results[model_label]['route'], repository_index)
            while source_index < len(source_records):
                source_record = source_records[source_index]
                source_name = source_record['parameters'].get('NAME', 'NONE')
                if lo_name_compatible(repository_key, source_name):
                    candidates.append(source_record)
                source_index += 1
            print('AMPLITUDE_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('REPOSITORY_AMPLITUDE_KEY=%s' % repository_key)
            print('REPOSITORY_AMPLITUDE_TYPE=%s' % lo_type_name(amplitude))
            print('REPOSITORY_AMPLITUDE_NAME=%s' % str(amplitude.name))
            print('REPOSITORY_AMPLITUDE_TIME_SPAN=%s' % str(amplitude.timeSpan))
            print('SOURCE_NAME_CANDIDATE_COUNT=%d' % len(candidates))
            record_close = False
            source_record = None
            if len(candidates) == 1:
                source_record = candidates[0]
                direct_values = []
                lo_flatten_numeric_sequence(amplitude.data, direct_values)
                source_values = lo_source_numeric_values(source_record['data_lines'])
                data_match = lo_numeric_sequences_match(tuple(direct_values), source_values, 1e-12)
                definition = source_record['parameters'].get('DEFINITION', 'NONE')
                definition_match = lo_identifier_normalized(definition).replace(' ', '') == 'SMOOTHSTEP'
                record_close = data_match and definition_match
                print('SOURCE_AMPLITUDE_NAME=%s' % source_record['parameters'].get('NAME', 'NONE'))
                print('SOURCE_AMPLITUDE_LINE_NUMBER=%d' % source_record['line_number'])
                print('SOURCE_AMPLITUDE_DEFINITION=%s' % definition)
                print('SOURCE_AMPLITUDE_DATA=%s' % lo_sequence_text(source_values))
                print('DIRECT_AMPLITUDE_DATA=%s' % lo_sequence_text(tuple(direct_values)))
                print('AMPLITUDE_DATA_SOURCE_DIRECT_MATCH=%s' % lo_yes_no(data_match))
                print('SMOOTH_STEP_DEFINITION_MATCH=%s' % lo_yes_no(definition_match))
            else:
                print('SOURCE_AMPLITUDE_NAME=NONE')
                print('AMPLITUDE_DATA_SOURCE_DIRECT_MATCH=NO')
                print('SMOOTH_STEP_DEFINITION_MATCH=NO')
            print('AMPLITUDE_SOURCE_MAPPING=%s' % lo_yes_no(record_close))
            print('AMPLITUDE_SOURCE_MAPPING_RECORD_END')
            if not record_close:
                model_close = False
            mappings.append((str(repository_key), source_record['parameters'].get('NAME', 'NONE') if source_record is not None else 'NONE'))
            repository_index += 1
        no_source_only = len(source_records) == len(repository_keys)
        print('NO_SOURCE_ONLY_AMPLITUDE_RECORDS=%s' % lo_yes_no(no_source_only))
        print('MODEL_AMPLITUDE_SOURCE_CLOSURE=%s' % lo_yes_no(model_close and no_source_only))
        print('MODEL_AMPLITUDE_SOURCE_CLOSURE_END')
        if not (model_close and no_source_only):
            all_models_close = False
        results[model_label] = {'mapping': tuple(mappings), 'required_contract': model_close and no_source_only}
        target_index += 1
    print('ALL_MODEL_AMPLITUDE_SOURCE_CLOSURES_PASS=%s' % lo_yes_no(all_models_close))
    print('AMPLITUDE_SOURCE_CLOSURE_CONTRACT=%s' % lo_yes_no(all_models_close))
    print('AMPLITUDE_SOURCE_CLOSURE_END')
    return {'records': results, 'required_contract': all_models_close}

def lo_source_step_records(source_result):
    records = []
    index = 0
    while index < len(source_result['records']):
        record = source_result['records'][index]
        if record['keyword'] == 'STEP':
            records.append(record)
        index += 1
    return tuple(records)

def lo_source_procedure_records(source_result, step_name):
    records = []
    index = 0
    while index < len(source_result['records']):
        record = source_result['records'][index]
        if record['step_scope'] == step_name and record['keyword'] in ('BUCKLE', 'DYNAMIC'):
            records.append(record)
        index += 1
    return tuple(records)

def lo_audit_step_source_closure(source_results):
    print('STEP_SOURCE_CLOSURE_BEGIN')
    all_models_close = True
    results = {}
    target_index = 0
    while target_index < len(lo_MODEL_TARGETS):
        target = lo_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[model_name]
        step_keys = lo_sorted_keys(model.steps)
        analysis_keys = []
        key_index = 0
        while key_index < len(step_keys):
            if str(step_keys[key_index]) != 'Initial':
                analysis_keys.append(step_keys[key_index])
            key_index += 1
        source_steps = lo_source_step_records(source_results[model_label])
        model_close = len(analysis_keys) == 1
        mappings = []
        print('MODEL_STEP_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('REPOSITORY_ANALYSIS_STEP_COUNT=%d' % len(analysis_keys))
        print('SOURCE_STEP_COUNT=%d' % len(source_steps))
        if len(analysis_keys) == 1:
            step_key = analysis_keys[0]
            step_object = model.steps[step_key]
            step_candidates = []
            source_index = 0
            while source_index < len(source_steps):
                source_name = source_steps[source_index]['parameters'].get('NAME', 'NONE')
                if lo_name_compatible(step_key, source_name):
                    step_candidates.append(source_steps[source_index])
                source_index += 1
            procedure_records = lo_source_procedure_records(source_results[model_label], str(step_key))
            expected_procedure = 'BUCKLE' if lo_type_name(step_object) == 'BuckleStep' else 'DYNAMIC'
            procedure_match = len(procedure_records) == 1 and procedure_records[0]['keyword'] == expected_procedure
            explicit_flag_match = True
            if expected_procedure == 'DYNAMIC':
                explicit_flag_match = 'EXPLICIT' in procedure_records[0]['flags'] if len(procedure_records) == 1 else False
            step_name_match = len(step_candidates) == 1
            record_close = step_name_match and procedure_match and explicit_flag_match
            lo_set_context('AUDIT_STEP_SOURCE_MAPPING', 'name;procedureType;type_specific_verified_members', lo_type_name(step_object), model_name, str(step_key), 'steps', str(step_key), source_results[model_label]['route'], 0)
            print('STEP_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('REPOSITORY_STEP_KEY=%s' % step_key)
            print('REPOSITORY_STEP_TYPE=%s' % lo_type_name(step_object))
            print('REPOSITORY_STEP_PROCEDURE_TYPE=%s' % str(step_object.procedureType))
            print('SOURCE_STEP_NAME_CANDIDATE_COUNT=%d' % len(step_candidates))
            print('SOURCE_PROCEDURE_RECORD_COUNT=%d' % len(procedure_records))
            print('EXPECTED_SOURCE_PROCEDURE=%s' % expected_procedure)
            if len(step_candidates) == 1:
                print('SOURCE_STEP_LINE_NUMBER=%d' % step_candidates[0]['line_number'])
                print('SOURCE_STEP_HEADER=%s' % step_candidates[0]['keyword_line'])
            else:
                print('SOURCE_STEP_LINE_NUMBER=-1')
                print('SOURCE_STEP_HEADER=NONE')
            if len(procedure_records) == 1:
                procedure_record = procedure_records[0]
                print('SOURCE_PROCEDURE_LINE_NUMBER=%d' % procedure_record['line_number'])
                print('SOURCE_PROCEDURE_HEADER=%s' % procedure_record['keyword_line'])
                print('SOURCE_PROCEDURE_DATA=%s' % lo_sequence_text(procedure_record['data_lines']))
            else:
                print('SOURCE_PROCEDURE_LINE_NUMBER=-1')
                print('SOURCE_PROCEDURE_HEADER=NONE')
                print('SOURCE_PROCEDURE_DATA=NONE')
            if lo_type_name(step_object) == 'BuckleStep':
                print('DIRECT_NUM_EIGEN=%s' % str(step_object.numEigen))
                print('DIRECT_EIGENSOLVER=%s' % str(step_object.eigensolver))
                print('DIRECT_VECTORS=%s' % str(step_object.vectors))
                print('DIRECT_MAX_ITERATIONS=%s' % str(step_object.maxIterations))
                print('DIRECT_MATRIX_STORAGE=%s' % str(step_object.matrixStorage))
                print('DIRECT_PREVIOUS=%s' % str(step_object.previous))
            elif lo_type_name(step_object) == 'ExplicitDynamicsStep':
                print('DIRECT_TIME_PERIOD=%s' % str(step_object.timePeriod))
                print('DIRECT_NLGEOM=%s' % str(step_object.nlgeom))
                print('DIRECT_ADIABATIC=%s' % str(step_object.adiabatic))
                print('DIRECT_TIME_INCREMENTATION_METHOD=%s' % str(step_object.timeIncrementationMethod))
                print('DIRECT_SCALE_FACTOR=%s' % str(step_object.scaleFactor))
                print('DIRECT_LINEAR_BULK_VISCOSITY=%s' % str(step_object.linearBulkViscosity))
                print('DIRECT_QUAD_BULK_VISCOSITY=%s' % str(step_object.quadBulkViscosity))
                print('DIRECT_IMPROVED_DT_METHOD=%s' % str(step_object.improvedDtMethod))
            print('MASS_SCALING_INTERNAL_MEMBER_ACCESS_ATTEMPTED=NO')
            print('STEP_SOURCE_MAPPING=%s' % lo_yes_no(record_close))
            print('STEP_SOURCE_MAPPING_RECORD_END')
            if not record_close:
                model_close = False
            mappings.append((str(step_key), expected_procedure))
        else:
            print('STEP_SOURCE_MAPPING_RECORD_BEGIN')
            print('REPOSITORY_STEP_KEY=NONE')
            print('STEP_SOURCE_MAPPING=NO')
            print('STEP_SOURCE_MAPPING_RECORD_END')
        source_step_count_match = len(source_steps) == len(analysis_keys)
        print('SOURCE_STEP_COUNT_MATCHES_REPOSITORY_ANALYSIS_STEP_COUNT=%s' % lo_yes_no(source_step_count_match))
        print('MODEL_STEP_SOURCE_CLOSURE=%s' % lo_yes_no(model_close and source_step_count_match))
        print('MODEL_STEP_SOURCE_CLOSURE_END')
        if not (model_close and source_step_count_match):
            all_models_close = False
        results[model_label] = {'mapping': tuple(mappings), 'required_contract': model_close and source_step_count_match}
        target_index += 1
    print('ALL_MODEL_STEP_SOURCE_CLOSURES_PASS=%s' % lo_yes_no(all_models_close))
    print('STEP_SOURCE_CLOSURE_CONTRACT=%s' % lo_yes_no(all_models_close))
    print('STEP_SOURCE_CLOSURE_END')
    return {'records': results, 'required_contract': all_models_close}

def lo_parse_boundary_records(source_result):
    records = []
    source_records = lo_source_records_by_keyword(source_result, 'BOUNDARY')
    source_index = 0
    while source_index < len(source_records):
        source_record = source_records[source_index]
        parameters = source_record['parameters']
        data_index = 0
        while data_index < len(source_record['data_lines']):
            data_line = source_record['data_lines'][data_index]
            values = data_line.split(',')
            region = values[0].strip() if values else 'NONE'
            first_dof = values[1].strip() if len(values) > 1 else 'NONE'
            last_dof = values[2].strip() if len(values) > 2 else first_dof
            magnitude = values[3].strip() if len(values) > 3 else 'DEFAULT_ZERO'
            records.append({'line_number': source_record['line_number'], 'keyword_line': source_record['keyword_line'], 'data_line': data_line, 'step_scope': source_record['step_scope'], 'region': region, 'first_dof': first_dof, 'last_dof': last_dof, 'magnitude': magnitude, 'amplitude': parameters.get('AMPLITUDE', 'NONE'), 'operation': parameters.get('OP', 'NONE'), 'load_case': parameters.get('LOAD CASE', parameters.get('LOADCASE', 'NONE'))})
            data_index += 1
        source_index += 1
    return tuple(records)

def lo_boundary_region_name(boundary_condition):
    region = boundary_condition.region
    if not isinstance(region, tuple) or len(region) < 1:
        raise lo_AuditContractError('DISPLACEMENT_BC_REGION_TUPLE_CONTRACT_FAILED')
    return str(region[0])

def lo_assembly_set_names(assembly):
    result = {}
    repository_names = ('sets', 'allSets', 'allInternalSets')
    repository_index = 0
    while repository_index < len(repository_names):
        repository_name = repository_names[repository_index]
        if repository_name == 'sets':
            repository = assembly.sets
        elif repository_name == 'allSets':
            repository = assembly.allSets
        else:
            repository = assembly.allInternalSets
        keys = lo_sorted_keys(repository)
        key_index = 0
        while key_index < len(keys):
            normalized = lo_assembly_prefix_normalized(keys[key_index])
            result[normalized] = repository_name
            key_index += 1
        repository_index += 1
    return result

def lo_audit_boundary_source_closure(source_results):
    print('BOUNDARY_SOURCE_CLOSURE_BEGIN')
    all_models_close = True
    results = {}
    target_index = 0
    while target_index < len(lo_MODEL_TARGETS):
        target = lo_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[model_name]
        repository = model.boundaryConditions
        repository_keys = lo_sorted_keys(repository)
        source_records = lo_parse_boundary_records(source_results[model_label])
        source_regions = {}
        source_index = 0
        while source_index < len(source_records):
            normalized = lo_assembly_prefix_normalized(source_records[source_index]['region'])
            source_regions[normalized] = source_regions.get(normalized, 0) + 1
            source_index += 1
        set_names = lo_assembly_set_names(model.rootAssembly)
        all_source_regions_resolve = True
        source_index = 0
        print('MODEL_BOUNDARY_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('REPOSITORY_BC_COUNT=%d' % len(repository_keys))
        print('SOURCE_BOUNDARY_DATA_RECORD_COUNT=%d' % len(source_records))
        while source_index < len(source_records):
            source_record = source_records[source_index]
            normalized = lo_assembly_prefix_normalized(source_record['region'])
            resolves = normalized in set_names
            print('SOURCE_BOUNDARY_RECORD=%s|LINE=%d|STEP=%s|REGION=%s|DOF=%s:%s|VALUE=%s|AMPLITUDE=%s|OP=%s|LOAD_CASE=%s|REGION_RESOLVES=%s' % (model_label, source_record['line_number'], source_record['step_scope'], source_record['region'], source_record['first_dof'], source_record['last_dof'], source_record['magnitude'], source_record['amplitude'], source_record['operation'], source_record['load_case'], lo_yes_no(resolves)))
            if not resolves:
                all_source_regions_resolve = False
            source_index += 1
        repository_regions_close = True
        repository_index = 0
        region_signature = []
        while repository_index < len(repository_keys):
            repository_key = repository_keys[repository_index]
            boundary_condition = repository[repository_key]
            region_name = lo_boundary_region_name(boundary_condition)
            normalized = lo_assembly_prefix_normalized(region_name)
            candidate_count = source_regions.get(normalized, 0)
            region_close = candidate_count >= 1
            lo_set_context('AUDIT_BOUNDARY_SOURCE_REGION_CLOSURE', 'name;distributionType;fixed;fieldName;category;region;localCsys', lo_type_name(boundary_condition), model_name, 'ALL_STEPS', 'boundaryConditions', str(repository_key), source_results[model_label]['route'], repository_index)
            print('BOUNDARY_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('REPOSITORY_BC_KEY=%s' % repository_key)
            print('REPOSITORY_BC_TYPE=%s' % lo_type_name(boundary_condition))
            print('REPOSITORY_BC_REGION=%s' % region_name)
            print('SOURCE_REGION_RECORD_CANDIDATE_COUNT=%d' % candidate_count)
            print('BOUNDARY_REGION_SOURCE_CLOSURE=%s' % lo_yes_no(region_close))
            print('BOUNDARY_DOF_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
            print('BOUNDARY_SOURCE_MAPPING_RECORD_END')
            if not region_close:
                repository_regions_close = False
            region_signature.append(normalized)
            repository_index += 1
        source_present = len(source_records) > 0
        model_close = source_present and all_source_regions_resolve
        print('SOURCE_BOUNDARY_RECORDS_PRESENT=%s' % lo_yes_no(source_present))
        print('ALL_SOURCE_BOUNDARY_REGIONS_RESOLVE=%s' % lo_yes_no(all_source_regions_resolve))
        print('ALL_REPOSITORY_BC_DIRECT_REGIONS_HAVE_SOURCE_RECORD_FINDING=%s' % lo_yes_no(repository_regions_close))
        print('REPOSITORY_BC_DIRECT_REGION_MAPPING_IS_HARD_CONTRACT=NO')
        print('BOUNDARY_STATE_KEYS_AND_STATUS_HARD_CONTRACT=AUDITED_IN_STATE_STATUS_SECTION')
        print('BOUNDARY_OBJECT_TO_SOURCE_BLOCK_ONE_TO_ONE_MAPPING_REQUIRED=NO')
        print('BOUNDARY_WRITER_CONSOLIDATION_ACCEPTED=YES')
        print('MODEL_BOUNDARY_SOURCE_CLOSURE=%s' % lo_yes_no(model_close))
        print('MODEL_BOUNDARY_SOURCE_CLOSURE_END')
        if not model_close:
            all_models_close = False
        results[model_label] = {'repository_region_signature': tuple(sorted(region_signature)), 'source_record_count': len(source_records), 'required_contract': model_close}
        target_index += 1
    print('ALL_MODEL_BOUNDARY_SOURCE_CLOSURES_PASS=%s' % lo_yes_no(all_models_close))
    print('BOUNDARY_SOURCE_CLOSURE_CONTRACT=%s' % lo_yes_no(all_models_close))
    print('BOUNDARY_SOURCE_CLOSURE_END')
    return {'records': results, 'required_contract': all_models_close}

def lo_parse_load_records(source_result):
    records = []
    index = 0
    while index < len(source_result['records']):
        source_record = source_result['records'][index]
        if source_record['keyword'] in lo_LOAD_KEYWORDS:
            records.append(source_record)
        index += 1
    return tuple(records)

def lo_load_region_signature(load_object):
    region = load_object.region
    if not isinstance(region, tuple):
        return ('NON_TUPLE', lo_type_qualified_name(region))
    values = []
    index = 0
    while index < len(region):
        values.append(lo_ascii_safe_text(region[index]))
        index += 1
    return tuple(values)

def lo_numeric_close(left, right):
    return abs(float(left) - float(right)) <= lo_NUMERIC_TOLERANCE

def lo_comma_tokens(data_line):
    values = data_line.split(',')
    tokens = []
    index = 0
    while index < len(values):
        tokens.append(values[index].strip())
        index += 1
    return tuple(tokens)

def lo_cforce_source_semantic_match(source_record):
    if source_record['keyword'] != 'CLOAD':
        return False
    if source_record['step_scope'] != 'Step-1':
        return False
    if len(source_record['data_lines']) != 1:
        return False
    tokens = lo_comma_tokens(source_record['data_lines'][0])
    if len(tokens) != 3:
        return False
    if lo_identifier_normalized(tokens[0]) != 'RP2':
        return False
    try:
        direction = float(tokens[1])
        magnitude = float(tokens[2])
    except ValueError:
        return False
    return lo_numeric_close(direction, 3.0) and lo_numeric_close(magnitude, 1.0)

def lo_inactive_native_load_result(state_label, first_member, error):
    message = lo_exception_ascii_safe_text(error)
    print('NATIVE_LOAD_STATE_VALUEERROR_BEGIN')
    print('STATE_LABEL=%s' % state_label)
    print('FIRST_FAILED_MEMBER=%s' % first_member)
    print('ERROR_TYPE=%s' % lo_type_name(error))
    print('ERROR_MESSAGE_ASCII_SAFE=%s' % message)
    print('RUNTIME_INTERPRETATION=LOAD_NOT_PRESENT_DISABLED_OR_NOT_ACTIVE_IN_SPECIFIED_STEP')
    print('NATIVE_LOAD_STATE_VALUEERROR_END')
    return {'access': lo_EXPECTED_NATIVE_INACTIVE_TOKEN, 'effective_nonzero': False, 'first_failed_member': first_member}

def lo_audit_native_gravity_applicability(state_object, model_name):
    lo_set_context('READ_NATIVE_GRAVITYSTATE_APPLICABILITY', 'comp1', 'GravityState', model_name, 'Step-1', 'loadStates', 'Load-1', 'MODEL_REPOSITORY', 0)
    try:
        direct_value = state_object.comp1
    except ValueError as error:
        return lo_inactive_native_load_result('GravityState', 'comp1', error)
    print('UNEXPECTED_READABLE_GRAVITY_COMP1=%s' % lo_ascii_safe_text(direct_value))
    return {'access': 'READABLE_UNEXPECTED', 'effective_nonzero': False, 'first_failed_member': 'NONE'}

def lo_audit_native_pressure_applicability(state_object, model_name):
    lo_set_context('READ_NATIVE_PRESSURESTATE_APPLICABILITY', 'magnitude', 'PressureState', model_name, 'Step-1', 'loadStates', 'Load-3', 'MODEL_REPOSITORY', 2)
    try:
        direct_value = state_object.magnitude
    except ValueError as error:
        return lo_inactive_native_load_result('PressureState', 'magnitude', error)
    print('UNEXPECTED_READABLE_PRESSURE_MAGNITUDE=%s' % lo_ascii_safe_text(direct_value))
    return {'access': 'READABLE_UNEXPECTED', 'effective_nonzero': False, 'first_failed_member': 'NONE'}

def lo_audit_native_cforce_applicability(state_object, model_name):
    values = {}
    member_names = ('cf1', 'cf2', 'cf3', 'cf1State', 'cf2State', 'cf3State', 'amplitude', 'amplitudeState')
    index = 0
    while index < len(member_names):
        member_name = member_names[index]
        lo_set_context('READ_NATIVE_CONCENTRATEDFORCESTATE_VALUES', member_name, 'ConcentratedForceState', model_name, 'Step-1', 'loadStates', 'Load-2', 'MODEL_REPOSITORY', index)
        if member_name == 'cf1':
            value = state_object.cf1
        elif member_name == 'cf2':
            value = state_object.cf2
        elif member_name == 'cf3':
            value = state_object.cf3
        elif member_name == 'cf1State':
            value = str(state_object.cf1State)
        elif member_name == 'cf2State':
            value = str(state_object.cf2State)
        elif member_name == 'cf3State':
            value = str(state_object.cf3State)
        elif member_name == 'amplitude':
            value = str(state_object.amplitude)
        else:
            value = str(state_object.amplitudeState)
        values[member_name] = value
        expected = lo_EXPECTED_NATIVE_CFORCE_VALUES[member_name]
        if isinstance(expected, float):
            match = lo_numeric_close(value, expected)
        else:
            match = value == expected
        print('NATIVE_CFORCE_STATE_MEMBER=%s|ACTUAL=%s|EXPECTED=%s|MATCH=%s' % (member_name, lo_ascii_safe_text(value), lo_ascii_safe_text(expected), lo_yes_no(match)))
        index += 1
    all_values_match = True
    index = 0
    while index < len(member_names):
        member_name = member_names[index]
        expected = lo_EXPECTED_NATIVE_CFORCE_VALUES[member_name]
        actual = values[member_name]
        if isinstance(expected, float):
            match = lo_numeric_close(actual, expected)
        else:
            match = actual == expected
        if not match:
            all_values_match = False
        index += 1
    effective_nonzero = all_values_match and lo_numeric_close(values['cf3'], 1.0) and (values['cf3State'] == 'SET')
    return {'access': 'READABLE', 'effective_nonzero': effective_nonzero, 'all_values_match': all_values_match, 'values': values}

def lo_audit_native_load_applicability(model_label, model_name):
    model = mdb.models[model_name]
    step_object = model.steps['Step-1']
    load_keys = tuple([str(value) for value in lo_sorted_keys(model.loads)])
    state_keys = tuple([str(value) for value in lo_sorted_keys(step_object.loadStates)])
    step_type_match = lo_type_name(step_object) == 'BuckleStep'
    loadcase_count = len(step_object.loadCases)
    keys_match = load_keys == lo_EXPECTED_NATIVE_LOAD_KEYS and state_keys == lo_EXPECTED_NATIVE_LOAD_KEYS
    print('NATIVE_LOAD_APPLICABILITY_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('STEP_RUNTIME_TYPE=%s|EXPECTED=BuckleStep|MATCH=%s' % (lo_type_name(step_object), lo_yes_no(step_type_match)))
    print('LOADCASE_COUNT=%d|EXPECTED=0|MATCH=%s' % (loadcase_count, lo_yes_no(loadcase_count == 0)))
    print('LOAD_KEYS=%s' % lo_sequence_text(load_keys))
    print('STATE_KEYS=%s' % lo_sequence_text(state_keys))
    print('LOAD_AND_STATE_KEYS_MATCH=%s' % lo_yes_no(keys_match))
    if not step_type_match or loadcase_count != 0 or (not keys_match):
        raise lo_AuditContractError('NATIVE_LOAD_APPLICABILITY_BASE_CONTRACT_FAILED')
    results = {}
    index = 0
    while index < len(lo_EXPECTED_NATIVE_LOAD_KEYS):
        load_key = lo_EXPECTED_NATIVE_LOAD_KEYS[index]
        load_object = model.loads[load_key]
        state_object = step_object.loadStates[load_key]
        load_type = lo_type_name(load_object)
        state_type = lo_type_name(state_object)
        status = str(state_object.status)
        region = lo_load_region_signature(load_object)
        load_type_match = load_type == lo_EXPECTED_NATIVE_LOAD_RUNTIME_TYPES[load_key]
        state_type_match = state_type == lo_EXPECTED_NATIVE_LOAD_STATE_RUNTIME_TYPES[load_key]
        status_match = status == 'CREATED'
        region_match = region == lo_EXPECTED_NATIVE_LOAD_REGIONS[load_key]
        print('NATIVE_LOAD_APPLICABILITY_RECORD_BEGIN')
        print('LOAD_KEY=%s' % load_key)
        print('LOAD_RUNTIME_TYPE=%s|EXPECTED=%s|MATCH=%s' % (load_type, lo_EXPECTED_NATIVE_LOAD_RUNTIME_TYPES[load_key], lo_yes_no(load_type_match)))
        print('STATE_RUNTIME_TYPE=%s|EXPECTED=%s|MATCH=%s' % (state_type, lo_EXPECTED_NATIVE_LOAD_STATE_RUNTIME_TYPES[load_key], lo_yes_no(state_type_match)))
        print('STATE_STATUS=%s|EXPECTED=CREATED|MATCH=%s' % (status, lo_yes_no(status_match)))
        print('REGION_SIGNATURE=%s' % lo_sequence_text(region))
        print('REGION_MATCH=%s' % lo_yes_no(region_match))
        if not load_type_match or not state_type_match or (not status_match) or (not region_match):
            raise lo_AuditContractError('NATIVE_LOAD_OBJECT_OR_STATE_CONTRACT_FAILED')
        if load_key == 'Load-1':
            result = lo_audit_native_gravity_applicability(state_object, model_name)
        elif load_key == 'Load-2':
            result = lo_audit_native_cforce_applicability(state_object, model_name)
        else:
            result = lo_audit_native_pressure_applicability(state_object, model_name)
        results[load_key] = result
        print('LOAD_ACCESS_CLASSIFICATION=%s' % result['access'])
        print('LOAD_EFFECTIVE_NONZERO=%s' % lo_yes_no(result['effective_nonzero']))
        print('NATIVE_LOAD_APPLICABILITY_RECORD_END')
        index += 1
    pattern_pass = results['Load-1']['access'] == lo_EXPECTED_NATIVE_INACTIVE_TOKEN and results['Load-2']['access'] == 'READABLE' and results['Load-2']['effective_nonzero'] and results['Load-2']['all_values_match'] and (results['Load-3']['access'] == lo_EXPECTED_NATIVE_INACTIVE_TOKEN)
    print('NATIVE_LOAD_APPLICABILITY_PATTERN=%s' % ('PASS' if pattern_pass else 'FAIL'))
    print('NATIVE_LOAD_APPLICABILITY_END')
    if not pattern_pass:
        raise lo_AuditContractError('NATIVE_LOAD_APPLICABILITY_PATTERN_FAILED')
    return results

def lo_audit_load_source_closure(source_results):
    print('LOAD_SOURCE_CLOSURE_BEGIN')
    all_models_close = True
    results = {}
    target_index = 0
    while target_index < len(lo_MODEL_TARGETS):
        target = lo_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[model_name]
        repository_keys = lo_sorted_keys(model.loads)
        source_records = lo_parse_load_records(source_results[model_label])
        model_close = True
        mappings = []
        print('MODEL_LOAD_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('REPOSITORY_LOAD_COUNT=%d' % len(repository_keys))
        print('SOURCE_LOAD_RECORD_COUNT=%d' % len(source_records))
        if model_label in ('T120_NATIVE', 'T360_NATIVE'):
            applicability = lo_audit_native_load_applicability(model_label, model_name)
            load2_candidates = []
            source_index = 0
            while source_index < len(source_records):
                source_record = source_records[source_index]
                if source_record['keyword'] == 'CLOAD' and lo_name_compatible('Load-2', source_record['object_name']):
                    load2_candidates.append(source_record)
                source_index += 1
            unique_load2 = len(load2_candidates) == 1
            load2_semantic = lo_cforce_source_semantic_match(load2_candidates[0]) if unique_load2 else False
            no_other_source_loads = len(source_records) == 1
            inactive_loads_have_no_source = applicability['Load-1']['access'] == lo_EXPECTED_NATIVE_INACTIVE_TOKEN and applicability['Load-3']['access'] == lo_EXPECTED_NATIVE_INACTIVE_TOKEN and no_other_source_loads
            model_close = unique_load2 and load2_semantic and no_other_source_loads and inactive_loads_have_no_source
            print('NATIVE_EFFECTIVE_LOAD_SET=Load-2')
            print('NATIVE_INACTIVE_REPOSITORY_LOAD_SET=Load-1;Load-3')
            print('LOAD_2_SOURCE_CANDIDATE_COUNT=%d' % len(load2_candidates))
            print('LOAD_2_SOURCE_UNIQUE=%s' % lo_yes_no(unique_load2))
            print('LOAD_2_SOURCE_SEMANTIC_MATCH=%s' % lo_yes_no(load2_semantic))
            print('SOURCE_LOAD_RECORD_SET_IS_CLOAD_ONLY=%s' % lo_yes_no(no_other_source_loads))
            print('INACTIVE_REPOSITORY_LOADS_REQUIRE_SOURCE_KEYWORDS=NO')
            print('INACTIVE_REPOSITORY_LOADS_HAVE_NO_SOURCE_KEYWORDS=%s' % lo_yes_no(inactive_loads_have_no_source))
            print('LOAD_SOURCE_HARD_CONTRACT=STEP1_EFFECTIVE_LOAD_SET_TO_SOURCE_KEYWORD_SET')
            mappings.append(('Load-1', 'INACTIVE_NO_SOURCE'))
            mappings.append(('Load-2', 'CLOAD_RP2_DOF3_MAGNITUDE1'))
            mappings.append(('Load-3', 'INACTIVE_NO_SOURCE'))
        else:
            zero_repository = len(repository_keys) == 0
            zero_source = len(source_records) == 0
            model_close = zero_repository and zero_source
            print('ANALYSIS_ZERO_REPOSITORY_LOADS=%s' % lo_yes_no(zero_repository))
            print('ANALYSIS_ZERO_SOURCE_LOAD_KEYWORDS=%s' % lo_yes_no(zero_source))
            print('ZERO_REPOSITORY_ZERO_SOURCE_LOAD_CLOSE=%s' % lo_yes_no(model_close))
        print('MODEL_LOAD_SOURCE_CLOSURE=%s' % lo_yes_no(model_close))
        print('MODEL_LOAD_SOURCE_CLOSURE_END')
        if not model_close:
            all_models_close = False
        results[model_label] = {'mapping': tuple(mappings), 'required_contract': model_close}
        target_index += 1
    print('ALL_MODEL_LOAD_SOURCE_CLOSURES_PASS=%s' % lo_yes_no(all_models_close))
    print('LOAD_SOURCE_CLOSURE_CONTRACT=%s' % lo_yes_no(all_models_close))
    print('LOAD_SOURCE_CLOSURE_END')
    return {'records': results, 'required_contract': all_models_close}

def lo_output_family_records(source_result):
    records = []
    index = 0
    while index < len(source_result['records']):
        record = source_result['records'][index]
        if record['keyword'] in lo_OUTPUT_KEYWORDS:
            records.append(record)
        index += 1
    return tuple(records)

def lo_output_variable_tokens(data_lines):
    tokens = []
    line_index = 0
    while line_index < len(data_lines):
        values = data_lines[line_index].split(',')
        value_index = 0
        while value_index < len(values):
            value = values[value_index].strip()
            if value:
                tokens.append(lo_identifier_normalized(value))
            value_index += 1
        line_index += 1
    return tuple(tokens)

def lo_output_record_class(record):
    keyword = record['keyword']
    flags = record['flags']
    if keyword == 'OUTPUT':
        if 'FIELD' in flags:
            return 'FIELD_GROUP'
        if 'HISTORY' in flags:
            return 'HISTORY_GROUP'
        return 'OUTPUT_GROUP_OTHER'
    if keyword in ('NODE FILE', 'ELEMENT FILE', 'EL FILE'):
        return 'LEGACY_FIELD_CHILD'
    if keyword in ('NODE OUTPUT', 'ELEMENT OUTPUT', 'CONTACT OUTPUT', 'MODAL OUTPUT'):
        return 'OUTPUT_CHILD'
    if keyword == 'ENERGY OUTPUT':
        return 'HISTORY_CHILD'
    if keyword in ('NODE PRINT', 'ELEMENT PRINT', 'EL PRINT'):
        return 'PRINT_CHILD'
    if keyword == 'RESTART':
        return 'RESTART'
    return 'OTHER'

def lo_audit_output_source_architecture(source_results):
    print('OUTPUT_SOURCE_ARCHITECTURE_CLOSURE_BEGIN')
    all_models_close = True
    results = {}
    target_index = 0
    while target_index < len(lo_MODEL_TARGETS):
        target = lo_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[model_name]
        field_repository = model.fieldOutputRequests
        history_repository = model.historyOutputRequests
        source_records = lo_output_family_records(source_results[model_label])
        class_counts = {}
        source_signature = []
        field_path_present = False
        output_child_present = False
        history_path_present = False
        source_index = 0
        print('MODEL_OUTPUT_SOURCE_ARCHITECTURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('REPOSITORY_FIELD_OUTPUT_COUNT=%d' % len(field_repository))
        print('REPOSITORY_HISTORY_OUTPUT_COUNT=%d' % len(history_repository))
        print('SOURCE_OUTPUT_FAMILY_RECORD_COUNT=%d' % len(source_records))
        while source_index < len(source_records):
            source_record = source_records[source_index]
            record_class = lo_output_record_class(source_record)
            variables = lo_output_variable_tokens(source_record['data_lines'])
            class_counts[record_class] = class_counts.get(record_class, 0) + 1
            if record_class in ('FIELD_GROUP', 'LEGACY_FIELD_CHILD', 'OUTPUT_CHILD'):
                field_path_present = True
            if record_class in ('OUTPUT_CHILD', 'LEGACY_FIELD_CHILD', 'HISTORY_CHILD'):
                output_child_present = True
            if record_class in ('HISTORY_GROUP', 'HISTORY_CHILD'):
                history_path_present = True
            print('SOURCE_OUTPUT_RECORD=%s|LINE=%d|STEP=%s|KEYWORD=%s|CLASS=%s|PARAMETERS=%s|FLAGS=%s|VARIABLES=%s' % (model_label, source_record['line_number'], source_record['step_scope'], source_record['keyword'], record_class, str(source_record['parameters']), lo_sequence_text(source_record['flags']), lo_sequence_text(variables)))
            source_signature.append((source_record['step_scope'], source_record['keyword'], record_class, tuple(sorted(variables)), tuple(sorted(source_record['parameters'].items())), tuple(sorted(source_record['flags']))))
            source_index += 1
        source_present = len(source_records) > 0
        model_close = source_present and field_path_present and output_child_present
        print('SOURCE_OUTPUT_CLASS_COUNTS=%s' % lo_count_text(class_counts))
        print('SOURCE_OUTPUT_RECORDS_PRESENT=%s' % lo_yes_no(source_present))
        print('SOURCE_FIELD_OUTPUT_PATH_PRESENT=%s' % lo_yes_no(field_path_present))
        print('SOURCE_OUTPUT_CHILD_RECORD_PRESENT=%s' % lo_yes_no(output_child_present))
        print('SOURCE_HISTORY_OUTPUT_PATH_PRESENT=%s' % lo_yes_no(history_path_present))
        print('OUTPUT_REQUEST_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
        print('OUTPUT_REQUEST_TO_SOURCE_ONE_TO_ONE_MAPPING_REQUIRED=NO')
        print('OUTPUT_WRITER_CONSOLIDATION_ACCEPTED=YES')
        print('HISTORY_SOURCE_GROUP_ABSENCE_IS_RECORDED_FINDING_NOT_AUTOMATIC_FAILURE=YES')
        print('MODEL_OUTPUT_SOURCE_ARCHITECTURE_CLOSURE=%s' % lo_yes_no(model_close))
        print('MODEL_OUTPUT_SOURCE_ARCHITECTURE_END')
        if not model_close:
            all_models_close = False
        results[model_label] = {'source_signature': tuple(source_signature), 'field_path_present': field_path_present, 'history_path_present': history_path_present, 'required_contract': model_close}
        target_index += 1
    print('ALL_MODEL_OUTPUT_SOURCE_ARCHITECTURES_CAPTURED=%s' % lo_yes_no(all_models_close))
    print('OUTPUT_SOURCE_ARCHITECTURE_CLOSURE_CONTRACT=%s' % lo_yes_no(all_models_close))
    print('OUTPUT_SOURCE_ARCHITECTURE_CLOSURE_END')
    return {'records': results, 'required_contract': all_models_close}

def lo_audit_state_status_applicability():
    print('LOAD_OUTPUT_STATE_STATUS_CLOSURE_BEGIN')
    all_models_close = True
    results = {}
    target_index = 0
    while target_index < len(lo_MODEL_TARGETS):
        target = lo_MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[model_name]
        step_keys = lo_sorted_keys(model.steps)
        model_close = True
        step_signatures = []
        step_index = 0
        print('MODEL_LOAD_OUTPUT_STATE_STATUS_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        while step_index < len(step_keys):
            step_key = step_keys[step_index]
            step_object = model.steps[step_key]
            bc_state_repository = step_object.boundaryConditionStates
            load_state_repository = step_object.loadStates
            bc_state_keys = tuple([str(value) for value in lo_sorted_keys(bc_state_repository)])
            load_state_keys = tuple([str(value) for value in lo_sorted_keys(load_state_repository)])
            expected_bc_keys = tuple([str(value) for value in lo_sorted_keys(model.boundaryConditions)])
            expected_load_keys = tuple([str(value) for value in lo_sorted_keys(model.loads)])
            bc_key_match = bc_state_keys == expected_bc_keys
            load_key_match = load_state_keys == expected_load_keys
            bc_status_documented = True
            load_status_documented = True
            bc_index = 0
            print('STEP_LOAD_OUTPUT_STATE_STATUS_BEGIN')
            print('STEP_NAME=%s' % step_key)
            print('STEP_RUNTIME_TYPE=%s' % lo_type_name(step_object))
            print('BC_STATE_KEY_SET_EXACT_MATCH=%s' % lo_yes_no(bc_key_match))
            print('LOAD_STATE_KEY_SET_EXACT_MATCH=%s' % lo_yes_no(load_key_match))
            while bc_index < len(bc_state_keys):
                state_key = bc_state_keys[bc_index]
                state_object = bc_state_repository[state_key]
                lo_set_context('READ_BOUNDARY_CONDITION_STATE_STATUS', 'status', lo_type_name(state_object), model_name, str(step_key), 'boundaryConditionStates', state_key, 'MODEL_REPOSITORY', bc_index)
                status_text = str(state_object.status)
                documented = status_text in lo_ALLOWED_BC_STATE_STATUS
                print('BC_STATE_STATUS_RECORD=%s|%s|%s|TYPE=%s|STATUS=%s|DOCUMENTED=%s' % (model_label, step_key, state_key, lo_type_name(state_object), status_text, lo_yes_no(documented)))
                if not documented:
                    bc_status_documented = False
                bc_index += 1
            load_index = 0
            while load_index < len(load_state_keys):
                state_key = load_state_keys[load_index]
                state_object = load_state_repository[state_key]
                if str(step_key) == 'Initial':
                    print('LOAD_STATE_STATUS_RECORD=%s|%s|%s|TYPE=%s|STATUS=DEFERRED_INITIAL_KEYERROR_CONTRACT|DOCUMENTED=YES' % (model_label, step_key, state_key, lo_type_name(state_object)))
                else:
                    lo_set_context('READ_ANALYSIS_STEP_LOAD_STATE_STATUS', 'status', lo_type_name(state_object), model_name, str(step_key), 'loadStates', state_key, 'MODEL_REPOSITORY', load_index)
                    status_text = str(state_object.status)
                    documented = status_text in lo_ALLOWED_LOAD_STATE_STATUS
                    print('LOAD_STATE_STATUS_RECORD=%s|%s|%s|TYPE=%s|STATUS=%s|DOCUMENTED=%s' % (model_label, step_key, state_key, lo_type_name(state_object), status_text, lo_yes_no(documented)))
                    if not documented:
                        load_status_documented = False
                load_index += 1
            step_close = bc_key_match and load_key_match and bc_status_documented and load_status_documented
            print('BOUNDARY_CONDITION_STATE_STATUS_VALUES_DOCUMENTED=%s' % lo_yes_no(bc_status_documented))
            print('LOAD_STATE_STATUS_VALUES_DOCUMENTED=%s' % lo_yes_no(load_status_documented))
            print('INITIAL_STEP_LOAD_STATE_STATUS_ACCESS_ATTEMPTED=NO')
            print('STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
            print('STEP_LOAD_OUTPUT_STATE_STATUS_CLOSURE=%s' % lo_yes_no(step_close))
            print('STEP_LOAD_OUTPUT_STATE_STATUS_END')
            if not step_close:
                model_close = False
            step_signatures.append((str(step_key), bc_state_keys, load_state_keys))
            step_index += 1
        print('MODEL_LOAD_OUTPUT_STATE_STATUS_CLOSURE=%s' % lo_yes_no(model_close))
        print('MODEL_LOAD_OUTPUT_STATE_STATUS_END')
        if not model_close:
            all_models_close = False
        results[model_label] = {'step_signatures': tuple(step_signatures), 'required_contract': model_close}
        target_index += 1
    print('LOAD_OUTPUT_STATE_STATUS_APPLICABILITY_CONTRACT=%s' % lo_yes_no(all_models_close))
    print('LOAD_OUTPUT_STATE_STATUS_CLOSURE_END')
    return {'records': results, 'required_contract': all_models_close}

def lo_audit_cross_model_findings(amplitude_result, boundary_result, load_result, output_result, state_result):
    print('LOAD_OUTPUT_CROSS_MODEL_FINDINGS_BEGIN')
    native_amplitude_match = amplitude_result['records']['T120_NATIVE']['mapping'] == amplitude_result['records']['T360_NATIVE']['mapping']
    analysis_amplitude_match = amplitude_result['records']['T120_ANALYSIS']['mapping'] == amplitude_result['records']['T360_ANALYSIS']['mapping']
    native_boundary_region_match = boundary_result['records']['T120_NATIVE']['repository_region_signature'] == boundary_result['records']['T360_NATIVE']['repository_region_signature']
    native_load_mapping_match = load_result['records']['T120_NATIVE']['mapping'] == load_result['records']['T360_NATIVE']['mapping']
    native_output_signature_match = output_result['records']['T120_NATIVE']['source_signature'] == output_result['records']['T360_NATIVE']['source_signature']
    analysis_output_signature_match = output_result['records']['T120_ANALYSIS']['source_signature'] == output_result['records']['T360_ANALYSIS']['source_signature']
    native_state_signature_match = state_result['records']['T120_NATIVE']['step_signatures'] == state_result['records']['T360_NATIVE']['step_signatures']
    analysis_state_signature_match = state_result['records']['T120_ANALYSIS']['step_signatures'] == state_result['records']['T360_ANALYSIS']['step_signatures']
    print('T120_T360_NATIVE_AMPLITUDE_MAPPING_MATCH=%s' % lo_yes_no(native_amplitude_match))
    print('T120_T360_ANALYSIS_AMPLITUDE_MAPPING_MATCH=%s' % lo_yes_no(analysis_amplitude_match))
    print('T120_T360_NATIVE_BC_REGION_SIGNATURE_MATCH=%s' % lo_yes_no(native_boundary_region_match))
    print('T120_T360_NATIVE_LOAD_MAPPING_MATCH=%s' % lo_yes_no(native_load_mapping_match))
    print('T120_T360_NATIVE_OUTPUT_SOURCE_SIGNATURE_MATCH=%s' % lo_yes_no(native_output_signature_match))
    print('T120_T360_ANALYSIS_OUTPUT_SOURCE_SIGNATURE_MATCH=%s' % lo_yes_no(analysis_output_signature_match))
    print('T120_T360_NATIVE_LOAD_OUTPUT_STATE_SIGNATURE_MATCH=%s' % lo_yes_no(native_state_signature_match))
    print('T120_T360_ANALYSIS_LOAD_OUTPUT_STATE_SIGNATURE_MATCH=%s' % lo_yes_no(analysis_state_signature_match))
    print('CROSS_MODEL_DIFFERENCES_ARE_FINDINGS_NOT_AUTOMATIC_FAILURE=YES')
    print('LOAD_OUTPUT_CROSS_MODEL_FINDINGS_END')
    return {'completed': True}

def lo_evaluate_required_contracts(inventory_contract, amplitude_result, step_result, boundary_result, load_result, output_result, state_result, cross_model_result):
    required_contract = inventory_contract and amplitude_result['required_contract'] and step_result['required_contract'] and boundary_result['required_contract'] and load_result['required_contract'] and output_result['required_contract'] and state_result['required_contract'] and cross_model_result['completed']
    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_CONTRACT_SUMMARY_BEGIN')
    print('LOAD_OUTPUT_INVENTORY_LOCK_CONTRACT=%s' % lo_yes_no(inventory_contract))
    print('AMPLITUDE_SOURCE_CLOSURE_CONTRACT=%s' % lo_yes_no(amplitude_result['required_contract']))
    print('STEP_SOURCE_CLOSURE_CONTRACT=%s' % lo_yes_no(step_result['required_contract']))
    print('BOUNDARY_SOURCE_CLOSURE_CONTRACT=%s' % lo_yes_no(boundary_result['required_contract']))
    print('LOAD_SOURCE_CLOSURE_CONTRACT=%s' % lo_yes_no(load_result['required_contract']))
    print('OUTPUT_SOURCE_ARCHITECTURE_CLOSURE_CONTRACT=%s' % lo_yes_no(output_result['required_contract']))
    print('LOAD_OUTPUT_STATE_STATUS_APPLICABILITY_CONTRACT=%s' % lo_yes_no(state_result['required_contract']))
    print('CROSS_MODEL_FINDINGS_COMPLETED=%s' % lo_yes_no(cross_model_result['completed']))
    print('BOUNDARY_DOF_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('NATIVE_LOAD_TYPE_SPECIFIC_DIRECT_MEMBER_ACCESS_ATTEMPTED=YES')
    print('ANALYSIS_LOAD_NUMERIC_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('OUTPUT_REQUEST_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('NATIVE_LOAD_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=YES')
    print('NONLOAD_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INITIAL_STEP_LOAD_STATE_STATUS_ACCESS_ATTEMPTED=NO')
    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_REQUIRED_CONTRACTS_PASS=%s' % lo_yes_no(required_contract))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=%s' % lo_yes_no(required_contract))
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    if required_contract:
        print('NEXT_STEP=GENERATE_MODULE_6_MAIN_SCRIPT')
    else:
        print('NEXT_STEP=STOP_AND_REVIEW_LOAD_OUTPUT_SOURCE_CLOSURE_FAILED_CONTRACT')
    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_CONTRACT_SUMMARY_END')
    return required_contract


module_6_main()

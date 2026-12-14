# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_NATIVE_CANONICAL_INPUT_'
    'CONTROLLED_EXPORT.py')
SCRIPT_REVISION = 1
SCRIPT_BUILD_MARKER = (
    'UCFT_M6_NATIVE_CANONICAL_EXPORT_R1_'
    'TWO_FILE_WRITEINPUT_NO_SUBMIT_NO_SAVE')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')

TEMPORARY_JOB_RUNTIME_TYPE = 'ModelJob'

TARGETS = (
    {
        'model_label':
            'T120_NATIVE',
        'model_name':
            'Buckle-Test-T120-0707',
        'job_name':
            'UCFT_T120_NATIVE_CANONICAL_EXPORT',
        'output_path':
            r'C:\03SCI\abaqus-UCFT test'
            r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp',
        'expected_sieblock_count':
            703,
        'expected_keyword_counts': {
            'AMPLITUDE': 1,
            'BUCKLE': 1,
            'CONTACT PAIR': 20,
            'COUPLING': 2,
            'EMBEDDED ELEMENT': 1,
            'FRICTION': 1,
            'SHELL TO SOLID COUPLING': 2,
            'SURFACE BEHAVIOR': 2,
            'SURFACE INTERACTION': 2,
            'TIE': 36,
        },
    },
    {
        'model_label':
            'T360_NATIVE',
        'model_name':
            'Buckle-Test-T120-360-0707',
        'job_name':
            'UCFT_T360_NATIVE_CANONICAL_EXPORT',
        'output_path':
            r'C:\03SCI\abaqus-UCFT test'
            r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp',
        'expected_sieblock_count':
            703,
        'expected_keyword_counts': {
            'AMPLITUDE': 1,
            'BUCKLE': 1,
            'CONTACT PAIR': 16,
            'COUPLING': 2,
            'EMBEDDED ELEMENT': 1,
            'FRICTION': 1,
            'SHELL TO SOLID COUPLING': 2,
            'SURFACE BEHAVIOR': 2,
            'SURFACE INTERACTION': 2,
            'TIE': 40,
        },
    },
)

EXPECTED_LOAD_RUNTIME_TYPES = {
    'Load-1': 'Gravity',
    'Load-2': 'ConcentratedForce',
    'Load-3': 'Pressure',
}

EXPECTED_LOAD_SOURCE_KEYWORDS = {
    'Load-1': ('DLOAD',),
    'Load-2': ('CLOAD',),
    'Load-3': ('DLOAD', 'DSLOAD'),
}

MAX_INPUT_FILE_SIZE_BYTES = 536870912

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MODEL_LABEL = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_JOB_NAME = 'NONE'
CURRENT_SOURCE_PATH = 'NONE'
CURRENT_SOURCE_INDEX = -1

TEMPORARY_JOB_CREATION_ATTEMPTED = False
TEMPORARY_JOB_REMOVAL_ATTEMPTED = False
WRITE_INPUT_ATTEMPTED = False
JOB_SUBMIT_ATTEMPTED = False
DATACHECK_ATTEMPTED = False
KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED = False
MDB_SAVE_ATTEMPTED = False
MODEL_MODIFICATION_ATTEMPTED = False
NONJOB_REPOSITORY_MODIFICATION_ATTEMPTED = False

CREATED_TEMPORARY_JOB_NAMES = []
REMOVED_TEMPORARY_JOB_NAMES = []
EXPORT_RESULTS = []


class AuditContractError(Exception):
    pass


try:
    TEXT_TYPE = unicode
    BINARY_TYPE = str
except NameError:
    TEXT_TYPE = str
    BINARY_TYPE = bytes


def set_context(
        stage,
        model_label,
        model_name,
        job_name,
        source_path,
        source_index):

    global CURRENT_STAGE
    global CURRENT_MODEL_LABEL
    global CURRENT_MODEL_NAME
    global CURRENT_JOB_NAME
    global CURRENT_SOURCE_PATH
    global CURRENT_SOURCE_INDEX

    CURRENT_STAGE = stage
    CURRENT_MODEL_LABEL = model_label
    CURRENT_MODEL_NAME = model_name
    CURRENT_JOB_NAME = job_name
    CURRENT_SOURCE_PATH = source_path
    CURRENT_SOURCE_INDEX = source_index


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


def read_binary_file(path_name):
    handle = open(
        path_name,
        'rb')

    try:
        return handle.read()
    finally:
        handle.close()


def repository_type_signature(repository):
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


def keyword_block_signature(keyword_block):
    blocks = keyword_block.sieBlocks
    hashes = []
    index = 0

    while index < len(blocks):
        hashes.append(
            sha256_bytes(
                value_bytes(
                    blocks[index])))
        index += 1

    return (
        text_value(
            keyword_block.edited),
        text_value(
            keyword_block.lastSynchCount),
        len(blocks),
        tuple(hashes),
    )


def step_state_repository_signature(step_object):
    return (
        repository_type_signature(
            step_object.boundaryConditionStates),
        repository_type_signature(
            step_object.loadStates),
        repository_type_signature(
            step_object.interactionStates),
    )


def target_model_signature(model):
    step_keys = sorted_keys(
        model.steps)
    step_records = []
    index = 0

    while index < len(step_keys):
        step_key = step_keys[index]
        step_object = model.steps[
            step_key]
        step_records.append(
            (
                text_value(step_key),
                type_qualified_name(
                    step_object),
                step_state_repository_signature(
                    step_object),
            ))
        index += 1

    return (
        repository_type_signature(
            model.parts),
        repository_type_signature(
            model.materials),
        repository_type_signature(
            model.sections),
        repository_type_signature(
            model.amplitudes),
        repository_type_signature(
            model.steps),
        repository_type_signature(
            model.boundaryConditions),
        repository_type_signature(
            model.loads),
        repository_type_signature(
            model.constraints),
        repository_type_signature(
            model.interactions),
        repository_type_signature(
            model.interactionProperties),
        repository_type_signature(
            model.fieldOutputRequests),
        repository_type_signature(
            model.historyOutputRequests),
        repository_type_signature(
            model.rootAssembly.instances),
        repository_type_signature(
            model.rootAssembly.modelInstances),
        repository_type_signature(
            model.rootAssembly.sets),
        repository_type_signature(
            model.rootAssembly.surfaces),
        tuple(step_records),
        keyword_block_signature(
            model.keywordBlock),
    )


def all_target_model_signatures():
    records = []
    index = 0

    while index < len(TARGETS):
        target = TARGETS[index]
        model_name = target[
            'model_name']
        records.append(
            (
                target[
                    'model_label'],
                model_name,
                target_model_signature(
                    mdb.models[
                        model_name]),
            ))
        index += 1

    return tuple(records)


def model_repository_signature():
    return repository_type_signature(
        mdb.models)


def job_repository_signature():
    return repository_type_signature(
        mdb.jobs)


def input_file_paths_in_directory(
        directory_path):

    values = []

    if not os.path.isdir(
            directory_path):
        return tuple(values)

    names = os.listdir(
        directory_path)
    names.sort(
        key=text_value)
    index = 0

    while index < len(names):
        name = names[index]
        full_path = os.path.join(
            directory_path,
            name)

        if (
                os.path.isfile(
                    full_path) and
                text_value(
                    name).lower().endswith(
                        '.inp')):

            values.append(
                os.path.normpath(
                    full_path))

        index += 1

    values.sort(
        key=normalize_path)

    return tuple(values)


def input_file_signature(path_name):
    exists = os.path.isfile(
        path_name)

    if not exists:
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


def input_directory_signature(
        directory_path):

    paths = input_file_paths_in_directory(
        directory_path)
    records = []
    index = 0

    while index < len(paths):
        records.append(
            input_file_signature(
                paths[index]))
        index += 1

    return tuple(records)


def capture_pre_export_snapshot():
    return {
        'mdb_path':
            text_value(
                mdb.pathName),
        'working_directory':
            text_value(
                os.getcwd()),
        'model_repository':
            model_repository_signature(),
        'job_repository':
            job_repository_signature(),
        'target_models':
            all_target_model_signatures(),
        'input_directory':
            input_directory_signature(
                EXPECTED_WORKING_DIRECTORY),
    }


def original_input_signature_map(
        snapshot):

    records = snapshot[
        'input_directory']
    mapping = {}
    index = 0

    while index < len(records):
        record = records[index]
        mapping[
            record[0]] = record
        index += 1

    return mapping


def compare_core_snapshot(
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
            'ORIGINAL_JOB_REPOSITORY_RESTORED',
            before_snapshot[
                'job_repository'] ==
            after_snapshot[
                'job_repository'],
        ),
        (
            'TARGET_MODEL_REPOSITORIES_AND_'
            'KEYWORDBLOCKS_UNCHANGED',
            before_snapshot[
                'target_models'] ==
            after_snapshot[
                'target_models'],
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


def evaluate_input_file_mutation_contract(
        before_snapshot,
        after_snapshot):

    before_map = original_input_signature_map(
        before_snapshot)
    after_map = original_input_signature_map(
        after_snapshot)
    target_paths = {}
    target_index = 0

    while target_index < len(TARGETS):
        normalized = normalize_path(
            TARGETS[
                target_index][
                    'output_path'])
        target_paths[
            normalized] = TARGETS[
                target_index][
                    'output_path']
        target_index += 1

    original_unchanged = True
    before_keys = list(
        before_map.keys())
    before_keys.sort()
    index = 0

    while index < len(before_keys):
        key = before_keys[index]

        if (
                key not in after_map or
                before_map[key] !=
                after_map[key]):

            original_unchanged = False

        index += 1

    before_key_set = set(
        before_map.keys())
    after_key_set = set(
        after_map.keys())
    added_keys = list(
        after_key_set -
        before_key_set)
    removed_keys = list(
        before_key_set -
        after_key_set)
    added_keys.sort()
    removed_keys.sort()

    only_authorized_additions = True
    index = 0

    while index < len(added_keys):
        if added_keys[index] not in target_paths:
            only_authorized_additions = False

        index += 1

    no_removed_inputs = (
        len(removed_keys) == 0)

    print('ORIGINAL_INPUT_FILES_UNCHANGED=%s' % (
        yes_no(
            original_unchanged)))
    print('REMOVED_INPUT_FILE_COUNT=%d' % (
        len(removed_keys)))
    print('NO_INPUT_FILES_REMOVED=%s' % (
        yes_no(
            no_removed_inputs)))
    print('ADDED_INPUT_FILE_COUNT=%d' % (
        len(added_keys)))

    index = 0

    while index < len(added_keys):
        print('ADDED_INPUT_FILE=%d|PATH=%s|'
              'AUTHORIZED=%s' % (
                  index,
                  ascii_safe_text(
                      after_map[
                          added_keys[index]][0]),
                  yes_no(
                      added_keys[index] in
                      target_paths),
              ))
        index += 1

    print('ONLY_AUTHORIZED_INPUT_FILES_ADDED=%s' % (
        yes_no(
            only_authorized_additions)))

    return (
        original_unchanged and
        no_removed_inputs and
        only_authorized_additions)


def validate_exact_environment():
    set_context(
        'VALIDATE_EXACT_ENVIRONMENT',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('EXACT_ENVIRONMENT_VALIDATION_BEGIN')

    cae_match = (
        normalize_path(
            mdb.pathName) ==
        normalize_path(
            EXPECTED_CAE_PATH))
    working_directory_match = (
        normalize_path(
            os.getcwd()) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY))

    print('EXACT_CAE_PATH_MATCH=%s' % (
        yes_no(
            cae_match)))
    print('EXACT_WORKING_DIRECTORY_MATCH=%s' % (
        yes_no(
            working_directory_match)))

    if not cae_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    if not working_directory_match:
        raise AuditContractError(
            'EXACT_WORKING_DIRECTORY_MISMATCH')

    if not os.path.isdir(
            EXPECTED_WORKING_DIRECTORY):

        raise AuditContractError(
            'EXPECTED_WORKING_DIRECTORY_MISSING')

    print('EXACT_ENVIRONMENT_VALIDATION=PASS')
    print('EXACT_ENVIRONMENT_VALIDATION_END')


def validate_target_models_and_jobs():
    set_context(
        'VALIDATE_TARGET_MODELS_AND_JOB_NAMES',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('TARGET_MODEL_AND_JOB_PREFLIGHT_BEGIN')

    model_keys = set(
        mdb.models.keys())
    job_keys = set(
        mdb.jobs.keys())
    index = 0

    while index < len(TARGETS):
        target = TARGETS[index]
        model_name = target[
            'model_name']
        job_name = target[
            'job_name']
        output_path = target[
            'output_path']
        model_present = (
            model_name in
            model_keys)
        job_name_available = (
            job_name not in
            job_keys)
        output_absent = (
            not os.path.exists(
                output_path))

        print('TARGET_PREFLIGHT_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % (
            target[
                'model_label']))
        print('MODEL_NAME=%s' % (
            model_name))
        print('MODEL_PRESENT=%s' % (
            yes_no(
                model_present)))
        print('TEMPORARY_JOB_NAME=%s' % (
            job_name))
        print('TEMPORARY_JOB_NAME_AVAILABLE=%s' % (
            yes_no(
                job_name_available)))
        print('OUTPUT_PATH=%s' % (
            output_path))
        print('OUTPUT_PATH_ABSENT=%s' % (
            yes_no(
                output_absent)))
        print('TARGET_PREFLIGHT_RECORD_END')

        if not model_present:
            raise AuditContractError(
                'TARGET_MODEL_MISSING')

        if not job_name_available:
            raise AuditContractError(
                'TEMPORARY_JOB_NAME_ALREADY_PRESENT')

        if not output_absent:
            raise AuditContractError(
                'EXPORT_TARGET_ALREADY_EXISTS')

        index += 1

    print('TARGET_MODEL_AND_JOB_PREFLIGHT=PASS')
    print('TARGET_MODEL_AND_JOB_PREFLIGHT_END')


def validate_native_repository_contracts():
    set_context(
        'VALIDATE_NATIVE_REPOSITORY_CONTRACTS',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('NATIVE_REPOSITORY_CONTRACT_BEGIN')
    index = 0

    while index < len(TARGETS):
        target = TARGETS[index]
        model_label = target[
            'model_label']
        model_name = target[
            'model_name']
        model = mdb.models[
            model_name]
        actual_sieblock_count = len(
            model.keywordBlock.sieBlocks)
        sieblock_match = (
            actual_sieblock_count ==
            target[
                'expected_sieblock_count'])

        print('NATIVE_MODEL_REPOSITORY_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print('EXPECTED_SIEBLOCK_COUNT=%d' % (
            target[
                'expected_sieblock_count']))
        print('ACTUAL_SIEBLOCK_COUNT=%d' % (
            actual_sieblock_count))
        print('SIEBLOCK_COUNT_MATCH=%s' % (
            yes_no(
                sieblock_match)))

        if not sieblock_match:
            raise AuditContractError(
                'NATIVE_SIEBLOCK_COUNT_MISMATCH')

        load_keys = set(
            model.loads.keys())
        expected_load_names = list(
            EXPECTED_LOAD_RUNTIME_TYPES.keys())
        expected_load_names.sort()
        load_index = 0

        while load_index < len(
                expected_load_names):

            load_name = expected_load_names[
                load_index]
            present = (
                load_name in
                load_keys)

            print('NATIVE_LOAD_REPOSITORY_RECORD_BEGIN')
            print('LOAD_NAME=%s' % (
                load_name))
            print('LOAD_PRESENT=%s' % (
                yes_no(
                    present)))

            if not present:
                raise AuditContractError(
                    'REQUIRED_NATIVE_LOAD_MISSING')

            load_object = model.loads[
                load_name]
            actual_runtime_type = type_name(
                load_object)
            expected_runtime_type = (
                EXPECTED_LOAD_RUNTIME_TYPES[
                    load_name])
            runtime_type_match = (
                actual_runtime_type ==
                expected_runtime_type)

            print('EXPECTED_RUNTIME_TYPE=%s' % (
                expected_runtime_type))
            print('ACTUAL_RUNTIME_TYPE=%s' % (
                actual_runtime_type))
            print('RUNTIME_TYPE_MATCH=%s' % (
                yes_no(
                    runtime_type_match)))
            print('NATIVE_LOAD_REPOSITORY_RECORD_END')

            if not runtime_type_match:
                raise AuditContractError(
                    'NATIVE_LOAD_RUNTIME_TYPE_MISMATCH')

            load_index += 1

        print('NATIVE_MODEL_REPOSITORY_RECORD_END')
        index += 1

    print('NATIVE_REPOSITORY_CONTRACT=PASS')
    print('NATIVE_REPOSITORY_CONTRACT_END')


def keyword_name_from_line(line):
    value = line.strip()

    if not value.startswith(
            b'*' if isinstance(
                value,
                bytes) else '*'):

        return ''

    if value.startswith(
            b'**' if isinstance(
                value,
                bytes) else '**'):

        return ''

    if isinstance(value, bytes):
        star = b'*'
        comma = b','
    else:
        star = '*'
        comma = ','

    value = value[
        len(star):]
    comma_index = value.find(
        comma)

    if comma_index >= 0:
        value = value[
            :comma_index]

    if isinstance(value, bytes):
        try:
            return value.strip().decode(
                'ascii').upper()
        except UnicodeDecodeError:
            return ''
    else:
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


def decode_ascii_fragment(value):
    if isinstance(value, bytes):
        try:
            return value.decode(
                'ascii')
        except UnicodeDecodeError:
            return ascii_safe_text(
                value)

    return text_value(value)


def parse_name_type_comment(line):
    stripped = line.strip()

    if isinstance(stripped, bytes):
        comment_prefix = b'**'
        name_prefix = b'NAME:'
        type_marker = b' TYPE:'
    else:
        comment_prefix = '**'
        name_prefix = 'NAME:'
        type_marker = ' TYPE:'

    if not stripped.startswith(
            comment_prefix):
        return None

    content = stripped[
        len(comment_prefix):].strip()
    upper_content = content.upper()

    if not upper_content.startswith(
            name_prefix):
        return None

    marker_index = upper_content.find(
        type_marker)

    if marker_index < 0:
        return None

    name_value = content[
        len(name_prefix):marker_index].strip()
    type_value = content[
        marker_index +
        len(type_marker):].strip()

    return {
        'name':
            decode_ascii_fragment(
                name_value),
        'type_ascii_safe':
            ascii_safe_text(
                type_value),
    }


def next_keyword_record(
        lines,
        start_index):

    index = start_index

    while index < len(lines):
        keyword = keyword_name_from_line(
            lines[index])

        if keyword:
            data_lines = []
            data_index = index + 1

            while data_index < len(lines):
                next_keyword = (
                    keyword_name_from_line(
                        lines[data_index]))

                if next_keyword:
                    break

                stripped = lines[
                    data_index].strip()

                if stripped:
                    if isinstance(stripped, bytes):
                        if not stripped.startswith(
                                b'**'):

                            data_lines.append(
                                stripped)
                    else:
                        if not stripped.startswith(
                                '**'):

                            data_lines.append(
                                stripped)

                data_index += 1

            return {
                'line_number':
                    index + 1,
                'keyword':
                    keyword,
                'data_lines':
                    tuple(data_lines),
            }

        index += 1

    return None


def parse_named_source_records(lines):
    mapping = {}
    all_records = []
    index = 0

    while index < len(lines):
        comment = parse_name_type_comment(
            lines[index])

        if comment is not None:
            record = {
                'name':
                    comment[
                        'name'],
                'type_ascii_safe':
                    comment[
                        'type_ascii_safe'],
                'comment_line_number':
                    index + 1,
                'keyword_record':
                    next_keyword_record(
                        lines,
                        index + 1),
            }
            all_records.append(
                record)

            name = record[
                'name']

            if name not in mapping:
                mapping[
                    name] = []

            mapping[
                name].append(
                    record)

        index += 1

    return mapping, tuple(
        all_records)


def ascii_upper_data_lines(
        keyword_record):

    values = []

    if keyword_record is None:
        return tuple(values)

    index = 0

    while index < len(
            keyword_record[
                'data_lines']):

        value = keyword_record[
            'data_lines'][index]

        if isinstance(value, bytes):
            values.append(
                value.upper())
        else:
            values.append(
                value.upper().encode(
                    'ascii',
                    'backslashreplace'))

        index += 1

    return tuple(values)


def comma_tokens(value):
    if isinstance(value, bytes):
        raw_tokens = value.split(
            b',')
    else:
        raw_tokens = value.split(
            ',')

    values = []
    index = 0

    while index < len(raw_tokens):
        token = raw_tokens[
            index].strip()

        if isinstance(token, bytes):
            try:
                values.append(
                    token.decode(
                        'ascii'))
            except UnicodeDecodeError:
                values.append(
                    ascii_safe_text(
                        token).upper())
        else:
            values.append(
                token)

        index += 1

    return tuple(values)


def gravity_data_semantic_match(
        keyword_record):

    if keyword_record is None:
        return False

    if keyword_record[
            'keyword'] != 'DLOAD':
        return False

    lines = ascii_upper_data_lines(
        keyword_record)
    index = 0

    while index < len(lines):
        tokens = comma_tokens(
            lines[index])
        token_index = 0

        while token_index < len(tokens):
            if tokens[
                    token_index].upper() == 'GRAV':
                return True

            token_index += 1

        index += 1

    return False


def pressure_data_semantic_match(
        keyword_record):

    if keyword_record is None:
        return False

    if keyword_record[
            'keyword'] not in (
                'DLOAD',
                'DSLOAD'):

        return False

    lines = ascii_upper_data_lines(
        keyword_record)
    index = 0

    while index < len(lines):
        tokens = comma_tokens(
            lines[index])
        token_index = 0

        while token_index < len(tokens):
            token = tokens[
                token_index].upper()

            if (
                    token == 'P' or
                    token.startswith('P1') or
                    token.startswith('P2') or
                    token.startswith('P3') or
                    token.startswith('P4') or
                    token.startswith('P5') or
                    token.startswith('P6') or
                    token.startswith('PNU')):

                return True

            token_index += 1

        index += 1

    return False


def load_source_record_contract(
        load_name,
        record):

    keyword_record = record[
        'keyword_record']
    keyword_present = (
        keyword_record is not None)

    if keyword_present:
        source_keyword = (
            keyword_record[
                'keyword'])
        keyword_match = (
            source_keyword in
            EXPECTED_LOAD_SOURCE_KEYWORDS[
                load_name])
    else:
        source_keyword = 'NONE'
        keyword_match = False

    data_semantic_match = True

    if load_name == 'Load-1':
        data_semantic_match = (
            gravity_data_semantic_match(
                keyword_record))
    elif load_name == 'Load-3':
        data_semantic_match = (
            pressure_data_semantic_match(
                keyword_record))

    hard_contract = (
        keyword_present and
        keyword_match and
        data_semantic_match)

    return {
        'source_type_ascii_safe':
            record[
                'type_ascii_safe'],
        'source_keyword':
            source_keyword,
        'keyword_present':
            keyword_present,
        'keyword_match':
            keyword_match,
        'data_semantic_match':
            data_semantic_match,
        'hard_contract':
            hard_contract,
    }


def evaluate_named_load_source_contract(
        named_records):

    expected_names = list(
        EXPECTED_LOAD_RUNTIME_TYPES.keys())
    expected_names.sort()
    results = []
    all_pass = True
    index = 0

    while index < len(expected_names):
        load_name = expected_names[
            index]
        candidates = named_records.get(
            load_name,
            [])
        unique = (
            len(candidates) == 1)

        if unique:
            details = (
                load_source_record_contract(
                    load_name,
                    candidates[0]))
        else:
            details = {
                'source_type_ascii_safe':
                    'NONE',
                'source_keyword':
                    'NONE',
                'keyword_present':
                    False,
                'keyword_match':
                    False,
                'data_semantic_match':
                    False,
                'hard_contract':
                    False,
            }

        contract = (
            unique and
            details[
                'hard_contract'])

        if not contract:
            all_pass = False

        results.append(
            {
                'load_name':
                    load_name,
                'candidate_count':
                    len(candidates),
                'unique':
                    unique,
                'details':
                    details,
                'contract':
                    contract,
            })
        index += 1

    return all_pass, tuple(
        results)


def parse_header_value(
        lines,
        prefix,
        terminating_prefixes):

    prefix_upper = prefix.upper()
    terminating_upper = []
    terminating_index = 0

    while terminating_index < len(
            terminating_prefixes):

        terminating_upper.append(
            terminating_prefixes[
                terminating_index].upper())
        terminating_index += 1

    max_lines = min(
        100,
        len(lines))
    index = 0

    while index < max_lines:
        line = lines[index].strip()

        if isinstance(line, bytes):
            try:
                text = line.decode(
                    'ascii')
            except UnicodeDecodeError:
                text = ascii_safe_text(
                    line)
        else:
            text = line

        upper_text = text.upper()
        marker_index = upper_text.find(
            prefix_upper)

        if marker_index >= 0:
            value_start = (
                marker_index +
                len(prefix))
            value_end = len(text)
            terminating_index = 0

            while terminating_index < len(
                    terminating_upper):

                terminator_position = (
                    upper_text.find(
                        terminating_upper[
                            terminating_index],
                        value_start))

                if (
                        terminator_position >= 0 and
                        terminator_position <
                        value_end):

                    value_end = (
                        terminator_position)

                terminating_index += 1

            value = text[
                value_start:value_end].strip()

            if value:
                return value

        index += 1

    return 'NONE'


def evaluate_keyword_fingerprint(
        expected_counts,
        actual_counts):

    keys = list(
        expected_counts.keys())
    keys.sort()
    all_match = True
    records = []
    index = 0

    while index < len(keys):
        keyword = keys[index]
        expected_count = expected_counts[
            keyword]
        actual_count = actual_counts.get(
            keyword,
            0)
        match = (
            expected_count ==
            actual_count)

        records.append(
            (
                keyword,
                expected_count,
                actual_count,
                match,
            ))

        if not match:
            all_match = False

        index += 1

    return all_match, tuple(
        records)


def validate_exported_input(
        target,
        target_index):

    output_path = target[
        'output_path']

    set_context(
        'VALIDATE_EXPORTED_INPUT',
        target[
            'model_label'],
        target[
            'model_name'],
        target[
            'job_name'],
        output_path,
        target_index)

    print('EXPORTED_INPUT_VALIDATION_BEGIN')
    print('MODEL_LABEL=%s' % (
        target[
            'model_label']))
    print('MODEL_NAME=%s' % (
        target[
            'model_name']))
    print('JOB_NAME=%s' % (
        target[
            'job_name']))
    print('OUTPUT_PATH=%s' % (
        output_path))

    present = os.path.isfile(
        output_path)
    print('OUTPUT_FILE_PRESENT=%s' % (
        yes_no(
            present)))

    if not present:
        raise AuditContractError(
            'EXPECTED_EXPORT_FILE_NOT_CREATED')

    size = os.path.getsize(
        output_path)
    size_within_limit = (
        size > 0 and
        size <=
        MAX_INPUT_FILE_SIZE_BYTES)

    print('OUTPUT_FILE_SIZE_BYTES=%d' % (
        size))
    print('OUTPUT_FILE_SIZE_WITHIN_LIMIT=%s' % (
        yes_no(
            size_within_limit)))

    if not size_within_limit:
        raise AuditContractError(
            'EXPORTED_INPUT_FILE_SIZE_INVALID')

    data = read_binary_file(
        output_path)
    source_hash = sha256_bytes(
        data)
    lines = data.splitlines()
    keyword_counts = parse_keyword_counts(
        lines)
    named_records, all_name_records = (
        parse_named_source_records(
            lines))
    fingerprint_pass, fingerprint_records = (
        evaluate_keyword_fingerprint(
            target[
                'expected_keyword_counts'],
            keyword_counts))
    load_pass, load_results = (
        evaluate_named_load_source_contract(
            named_records))

    header_job_name = parse_header_value(
        lines,
        'Job name:',
        ('Model name:',))
    header_model_name = parse_header_value(
        lines,
        'Model name:',
        ('Generated by:',))
    header_job_match = (
        header_job_name ==
        target[
            'job_name'])
    header_model_match = (
        header_model_name ==
        target[
            'model_name'])

    print('OUTPUT_FILE_SHA256=%s' % (
        source_hash))
    print('OUTPUT_FILE_LINE_COUNT=%d' % (
        len(lines)))
    print('HEADER_JOB_NAME=%s' % (
        ascii_safe_text(
            header_job_name)))
    print('HEADER_JOB_NAME_MATCH=%s' % (
        yes_no(
            header_job_match)))
    print('HEADER_MODEL_NAME=%s' % (
        ascii_safe_text(
            header_model_name)))
    print('HEADER_MODEL_NAME_MATCH=%s' % (
        yes_no(
            header_model_match)))
    print('NAMED_OBJECT_COMMENT_RECORD_COUNT=%d' % (
        len(all_name_records)))

    record_index = 0

    while record_index < len(
            fingerprint_records):

        record = fingerprint_records[
            record_index]
        print('KEYWORD_FINGERPRINT_RECORD=%s|'
              'EXPECTED=%d|ACTUAL=%d|MATCH=%s' % (
                  record[0],
                  record[1],
                  record[2],
                  yes_no(
                      record[3]),
              ))
        record_index += 1

    print('STRUCTURAL_KEYWORD_FINGERPRINT=%s' % (
        'PASS'
        if fingerprint_pass
        else
        'FAIL'))

    load_index = 0

    while load_index < len(
            load_results):

        result = load_results[
            load_index]
        details = result[
            'details']

        print('NATIVE_LOAD_SOURCE_RECORD_BEGIN')
        print('LOAD_NAME=%s' % (
            result[
                'load_name']))
        print('CANDIDATE_COUNT=%d' % (
            result[
                'candidate_count']))
        print('UNIQUE=%s' % (
            yes_no(
                result[
                    'unique'])))
        print('SOURCE_TYPE_TEXT_ASCII_SAFE=%s' % (
            details[
                'source_type_ascii_safe']))
        print('SOURCE_KEYWORD=%s' % (
            details[
                'source_keyword']))
        print('SOURCE_KEYWORD_PRESENT=%s' % (
            yes_no(
                details[
                    'keyword_present'])))
        print('SOURCE_KEYWORD_MATCH=%s' % (
            yes_no(
                details[
                    'keyword_match'])))
        print('SOURCE_DATA_SEMANTIC_MATCH=%s' % (
            yes_no(
                details[
                    'data_semantic_match'])))
        print('LOAD_SOURCE_HARD_CONTRACT=%s' % (
            yes_no(
                result[
                    'contract'])))
        print('NATIVE_LOAD_SOURCE_RECORD_END')
        load_index += 1

    print('NATIVE_NAMED_LOAD_SOURCE_CLOSURE=%s' % (
        'PASS'
        if load_pass
        else
        'FAIL'))

    full_contract = (
        present and
        size_within_limit and
        header_job_match and
        header_model_match and
        fingerprint_pass and
        load_pass)

    print('EXPORTED_INPUT_FULL_CONTRACT=%s' % (
        yes_no(
            full_contract)))
    print('EXPORTED_INPUT_VALIDATION_END')

    result = {
        'model_label':
            target[
                'model_label'],
        'model_name':
            target[
                'model_name'],
        'job_name':
            target[
                'job_name'],
        'path':
            output_path,
        'size':
            size,
        'line_count':
            len(lines),
        'sha256':
            source_hash,
        'header_job_match':
            header_job_match,
        'header_model_match':
            header_model_match,
        'fingerprint_pass':
            fingerprint_pass,
        'load_pass':
            load_pass,
        'full_contract':
            full_contract,
    }

    if not full_contract:
        raise AuditContractError(
            'EXPORTED_INPUT_REQUIRED_CONTRACT_NOT_CLOSED')

    return result


def create_temporary_job(
        target,
        target_index):

    global TEMPORARY_JOB_CREATION_ATTEMPTED

    set_context(
        'CREATE_TEMPORARY_MODELJOB',
        target[
            'model_label'],
        target[
            'model_name'],
        target[
            'job_name'],
        target[
            'output_path'],
        target_index)

    if target[
            'job_name'] in mdb.jobs.keys():

        raise AuditContractError(
            'TEMPORARY_JOB_NAME_NOT_AVAILABLE_AT_CREATE')

    if os.path.exists(
            target[
                'output_path']):

        raise AuditContractError(
            'EXPORT_TARGET_APPEARED_BEFORE_CREATE')

    TEMPORARY_JOB_CREATION_ATTEMPTED = True

    print('TEMPORARY_MODELJOB_CREATION_BEGIN')
    print('MODEL_LABEL=%s' % (
        target[
            'model_label']))
    print('MODEL_NAME=%s' % (
        target[
            'model_name']))
    print('JOB_NAME=%s' % (
        target[
            'job_name']))

    job_object = mdb.Job(
        name=target[
            'job_name'],
        model=target[
            'model_name'],
        description=(
            'Controlled canonical input export; '
            'writeInput only; no submit; no save.'),
        type=ANALYSIS)

    CREATED_TEMPORARY_JOB_NAMES.append(
        target[
            'job_name'])

    runtime_type = type_name(
        job_object)
    runtime_type_match = (
        runtime_type ==
        TEMPORARY_JOB_RUNTIME_TYPE)
    model_member_match = (
        text_value(
            job_object.model) ==
        target[
            'model_name'])
    name_member_match = (
        text_value(
            job_object.name) ==
        target[
            'job_name'])

    print('TEMPORARY_JOB_RUNTIME_TYPE=%s' % (
        runtime_type))
    print('TEMPORARY_JOB_RUNTIME_TYPE_MATCH=%s' % (
        yes_no(
            runtime_type_match)))
    print('TEMPORARY_JOB_NAME_MEMBER_MATCH=%s' % (
        yes_no(
            name_member_match)))
    print('TEMPORARY_JOB_MODEL_MEMBER_MATCH=%s' % (
        yes_no(
            model_member_match)))
    print('TEMPORARY_MODELJOB_CREATION_END')

    if not runtime_type_match:
        raise AuditContractError(
            'TEMPORARY_JOB_RUNTIME_TYPE_MISMATCH')

    if not name_member_match:
        raise AuditContractError(
            'TEMPORARY_JOB_NAME_MEMBER_MISMATCH')

    if not model_member_match:
        raise AuditContractError(
            'TEMPORARY_JOB_MODEL_MEMBER_MISMATCH')

    return job_object


def write_input_only(
        job_object,
        target,
        target_index):

    global WRITE_INPUT_ATTEMPTED

    set_context(
        'WRITE_NATIVE_CANONICAL_INPUT',
        target[
            'model_label'],
        target[
            'model_name'],
        target[
            'job_name'],
        target[
            'output_path'],
        target_index)

    if os.path.exists(
            target[
                'output_path']):

        raise AuditContractError(
            'EXPORT_TARGET_APPEARED_BEFORE_WRITEINPUT')

    WRITE_INPUT_ATTEMPTED = True

    print('WRITE_INPUT_BEGIN')
    print('JOB_NAME=%s' % (
        target[
            'job_name']))
    print('CONSISTENCY_CHECKING=ON')
    print('JOB_SUBMIT_ATTEMPTED=NO')
    print('DATACHECK_ATTEMPTED=NO')

    job_object.writeInput(
        consistencyChecking=ON)

    print('WRITE_INPUT_CALL_RETURNED=YES')
    print('WRITE_INPUT_END')


def remove_temporary_job(
        target,
        target_index):

    global TEMPORARY_JOB_REMOVAL_ATTEMPTED

    set_context(
        'REMOVE_TEMPORARY_MODELJOB',
        target[
            'model_label'],
        target[
            'model_name'],
        target[
            'job_name'],
        target[
            'output_path'],
        target_index)

    job_name = target[
        'job_name']

    if job_name not in CREATED_TEMPORARY_JOB_NAMES:
        raise AuditContractError(
            'TEMPORARY_JOB_NOT_CREATED_BY_THIS_SCRIPT')

    if job_name not in mdb.jobs.keys():
        raise AuditContractError(
            'TEMPORARY_JOB_MISSING_BEFORE_AUTHORIZED_REMOVAL')

    TEMPORARY_JOB_REMOVAL_ATTEMPTED = True

    print('TEMPORARY_MODELJOB_REMOVAL_BEGIN')
    print('JOB_NAME=%s' % (
        job_name))
    print('REMOVAL_SCOPE=THIS_SCRIPT_CREATED_JOB_ONLY')

    del mdb.jobs[
        job_name]

    REMOVED_TEMPORARY_JOB_NAMES.append(
        job_name)

    removed = (
        job_name not in
        mdb.jobs.keys())

    print('TEMPORARY_JOB_REMOVED=%s' % (
        yes_no(
            removed)))
    print('TEMPORARY_MODELJOB_REMOVAL_END')

    if not removed:
        raise AuditContractError(
            'TEMPORARY_JOB_REMOVAL_FAILED')


def cleanup_created_temporary_jobs():
    global TEMPORARY_JOB_REMOVAL_ATTEMPTED

    print('TEMPORARY_JOB_FAILURE_CLEANUP_BEGIN')
    cleanup_pass = True
    reverse_names = list(
        CREATED_TEMPORARY_JOB_NAMES)
    reverse_names.reverse()
    index = 0

    while index < len(reverse_names):
        job_name = reverse_names[index]

        if (
                job_name not in
                REMOVED_TEMPORARY_JOB_NAMES and
                job_name in
                mdb.jobs.keys()):

            TEMPORARY_JOB_REMOVAL_ATTEMPTED = True
            print('FAILURE_CLEANUP_JOB_BEGIN')
            print('JOB_NAME=%s' % (
                job_name))
            print('REMOVAL_SCOPE=THIS_SCRIPT_CREATED_JOB_ONLY')

            try:
                del mdb.jobs[
                    job_name]
            except Exception:
                cleanup_pass = False
                print('FAILURE_CLEANUP_JOB_REMOVED=NO')
                print('FAILURE_CLEANUP_TRACEBACK_BEGIN')
                traceback.print_exc()
                print('FAILURE_CLEANUP_TRACEBACK_END')
            else:
                removed = (
                    job_name not in
                    mdb.jobs.keys())
                print('FAILURE_CLEANUP_JOB_REMOVED=%s' % (
                    yes_no(
                        removed)))

                if removed:
                    REMOVED_TEMPORARY_JOB_NAMES.append(
                        job_name)
                else:
                    cleanup_pass = False

            print('FAILURE_CLEANUP_JOB_END')

        index += 1

    print('TEMPORARY_JOB_FAILURE_CLEANUP=%s' % (
        'PASS'
        if cleanup_pass
        else
        'FAIL'))
    print('TEMPORARY_JOB_FAILURE_CLEANUP_END')

    return cleanup_pass


def export_one_target(
        target,
        target_index):

    job_object = None
    result = None
    primary_error = None

    try:
        job_object = create_temporary_job(
            target,
            target_index)
        write_input_only(
            job_object,
            target,
            target_index)
        result = validate_exported_input(
            target,
            target_index)

    except Exception as error:
        primary_error = error
        print('PRIMARY_EXPORT_FAILURE_TRACEBACK_BEGIN')
        traceback.print_exc()
        print('PRIMARY_EXPORT_FAILURE_TRACEBACK_END')

    cleanup_error = None

    if (
            target[
                'job_name'] in
            CREATED_TEMPORARY_JOB_NAMES and
            target[
                'job_name'] not in
            REMOVED_TEMPORARY_JOB_NAMES):

        try:
            remove_temporary_job(
                target,
                target_index)
        except Exception as error:
            cleanup_error = error

    if cleanup_error is not None:
        raise cleanup_error

    if primary_error is not None:
        raise primary_error

    return result


def print_export_summary():
    print('NATIVE_CANONICAL_EXPORT_SUMMARY_BEGIN')
    print('TARGET_COUNT=%d' % (
        len(TARGETS)))
    print('SUCCESSFUL_EXPORT_COUNT=%d' % (
        len(EXPORT_RESULTS)))
    print('CREATED_TEMPORARY_JOB_COUNT=%d' % (
        len(CREATED_TEMPORARY_JOB_NAMES)))
    print('REMOVED_TEMPORARY_JOB_COUNT=%d' % (
        len(REMOVED_TEMPORARY_JOB_NAMES)))

    all_full = (
        len(EXPORT_RESULTS) ==
        len(TARGETS))
    index = 0

    while index < len(EXPORT_RESULTS):
        result = EXPORT_RESULTS[
            index]

        print('CANONICAL_NATIVE_SOURCE=%s|'
              'PATH=%s|SHA256=%s|'
              'STRUCTURAL_FINGERPRINT=%s|'
              'LOAD_SOURCE_CLOSURE=%s|'
              'FULL_CONTRACT=%s' % (
                  result[
                      'model_label'],
                  result[
                      'path'],
                  result[
                      'sha256'],
                  yes_no(
                      result[
                          'fingerprint_pass']),
                  yes_no(
                      result[
                          'load_pass']),
                  yes_no(
                      result[
                          'full_contract']),
              ))

        if not result[
                'full_contract']:
            all_full = False

        index += 1

    print('ALL_NATIVE_CANONICAL_EXPORTS_FULL_CONTRACT=%s' % (
        yes_no(
            all_full)))

    if all_full:
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=YES')
        print('NEXT_STEP=GENERATE_LOAD_OUTPUT_SOURCE_'
              'CLOSURE_REVISION_2_WITH_NATIVE_'
              'CANONICAL_EXTERNAL_INPUTS')
    else:
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('NEXT_STEP=STOP_AND_REVIEW_NATIVE_'
              'CANONICAL_EXPORT_CONTRACT')

    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('NATIVE_CANONICAL_EXPORT_SUMMARY_END')

    return all_full


def print_header():
    print('MODULE_6_NATIVE_CANONICAL_INPUT_'
          'CONTROLLED_EXPORT_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('AUTHORIZATION_SOURCE='
          'USER_EXPLICIT_PATH_A_CONTROLLED_WRITEINPUT')
    print('INPUT_FILE_WRITE_AUTHORIZED=YES')
    print('TEMPORARY_MODELJOB_CREATION_AUTHORIZED=YES')
    print('TEMPORARY_MODELJOB_REMOVAL_AFTER_EXPORT_'
          'AUTHORIZED=YES')
    print('EXACT_CAE_PATH=%s' % (
        EXPECTED_CAE_PATH))
    print('EXACT_WORKING_DIRECTORY=%s' % (
        EXPECTED_WORKING_DIRECTORY))
    print('AUTHORIZED_OUTPUT_FILE_1=%s' % (
        TARGETS[0][
            'output_path']))
    print('AUTHORIZED_OUTPUT_FILE_2=%s' % (
        TARGETS[1][
            'output_path']))
    print('AUTHORIZED_MODEL_1=%s' % (
        TARGETS[0][
            'model_name']))
    print('AUTHORIZED_MODEL_2=%s' % (
        TARGETS[1][
            'model_name']))
    print('CONSISTENCY_CHECKING=ON')
    print('JOB_SUBMIT_AUTHORIZED=NO')
    print('DATACHECK_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('MDB_SAVE_AUTHORIZED=NO')
    print('MODEL_MODIFICATION_AUTHORIZED=NO')
    print('EXISTING_JOB_MODIFICATION_AUTHORIZED=NO')
    print('EXISTING_FILE_OVERWRITE_AUTHORIZED=NO')
    print('WORKING_DIRECTORY_CHANGE_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_action_flags():
    print('CONTROLLED_ACTION_FLAGS_BEGIN')
    print('TEMPORARY_JOB_CREATION_ATTEMPTED=%s' % (
        yes_no(
            TEMPORARY_JOB_CREATION_ATTEMPTED)))
    print('TEMPORARY_JOB_REMOVAL_ATTEMPTED=%s' % (
        yes_no(
            TEMPORARY_JOB_REMOVAL_ATTEMPTED)))
    print('WRITE_INPUT_ATTEMPTED=%s' % (
        yes_no(
            WRITE_INPUT_ATTEMPTED)))
    print('JOB_SUBMIT_ATTEMPTED=%s' % (
        yes_no(
            JOB_SUBMIT_ATTEMPTED)))
    print('DATACHECK_ATTEMPTED=%s' % (
        yes_no(
            DATACHECK_ATTEMPTED)))
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=%s' % (
        yes_no(
            KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED)))
    print('MDB_SAVE_ATTEMPTED=%s' % (
        yes_no(
            MDB_SAVE_ATTEMPTED)))
    print('MODEL_MODIFICATION_ATTEMPTED=%s' % (
        yes_no(
            MODEL_MODIFICATION_ATTEMPTED)))
    print('NONJOB_REPOSITORY_MODIFICATION_ATTEMPTED=%s' % (
        yes_no(
            NONJOB_REPOSITORY_MODIFICATION_ATTEMPTED)))
    print('CONTROLLED_ACTION_FLAGS_END')


def print_failure_context():
    print('MODULE_6_NATIVE_CANONICAL_INPUT_'
          'CONTROLLED_EXPORT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MODEL_LABEL=%s' % (
        CURRENT_MODEL_LABEL))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
    print('FAILED_JOB_NAME=%s' % (
        CURRENT_JOB_NAME))
    print('FAILED_SOURCE_PATH=%s' % (
        CURRENT_SOURCE_PATH))
    print('FAILED_SOURCE_INDEX=%d' % (
        CURRENT_SOURCE_INDEX))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    before_snapshot = None
    operation_error = None

    print_header()

    try:
        validate_exact_environment()
        validate_target_models_and_jobs()
        validate_native_repository_contracts()
        before_snapshot = (
            capture_pre_export_snapshot())

        index = 0

        while index < len(TARGETS):
            result = export_one_target(
                TARGETS[index],
                index)
            EXPORT_RESULTS.append(
                result)
            index += 1

    except Exception as error:
        operation_error = error
        print_failure_context()

    cleanup_pass = cleanup_created_temporary_jobs()

    if before_snapshot is None:
        print('FINAL_SNAPSHOT_EVALUATED=NO')
        no_authorized_mutation_started = (
            not TEMPORARY_JOB_CREATION_ATTEMPTED and
            not WRITE_INPUT_ATTEMPTED and
            len(CREATED_TEMPORARY_JOB_NAMES) == 0)
        core_invariants_pass = (
            no_authorized_mutation_started)
        input_mutation_pass = (
            no_authorized_mutation_started)
        print('NO_AUTHORIZED_MUTATION_STARTED=%s' % (
            yes_no(
                no_authorized_mutation_started)))
    else:
        after_snapshot = (
            capture_pre_export_snapshot())
        print('FINAL_SNAPSHOT_EVALUATED=YES')
        core_invariants_pass = (
            compare_core_snapshot(
                before_snapshot,
                after_snapshot))
        input_mutation_pass = (
            evaluate_input_file_mutation_contract(
                before_snapshot,
                after_snapshot))

    print_action_flags()

    prohibited_actions_pass = (
        not JOB_SUBMIT_ATTEMPTED and
        not DATACHECK_ATTEMPTED and
        not KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED and
        not MDB_SAVE_ATTEMPTED and
        not MODEL_MODIFICATION_ATTEMPTED and
        not NONJOB_REPOSITORY_MODIFICATION_ATTEMPTED)

    print('PROHIBITED_ACTIONS_NOT_ATTEMPTED=%s' % (
        yes_no(
            prohibited_actions_pass)))
    print('TEMPORARY_JOB_CLEANUP=%s' % (
        'PASS'
        if cleanup_pass
        else
        'FAIL'))
    print('CORE_MDB_INVARIANTS=%s' % (
        'PASS'
        if core_invariants_pass
        else
        'FAIL'))
    print('AUTHORIZED_INPUT_FILE_MUTATION_CONTRACT=%s' % (
        'PASS'
        if input_mutation_pass
        else
        'FAIL'))

    safety_pass = (
        cleanup_pass and
        core_invariants_pass and
        input_mutation_pass and
        prohibited_actions_pass)

    print('CONTROLLED_EXPORT_SAFETY_CONTRACT=%s' % (
        'PASS'
        if safety_pass
        else
        'FAIL'))

    if operation_error is not None:
        print('NATIVE_CANONICAL_EXPORT_OPERATION=FAILED')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if safety_pass:
            print('SCRIPT_END=NORMAL_AFTER_CONTROLLED_'
                  'EXPORT_FAILURE')
        else:
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')

        return

    all_full = print_export_summary()

    if (
            safety_pass and
            all_full):

        print('NATIVE_CANONICAL_EXPORT_OPERATION=PASS')
        print('NATIVE_CANONICAL_INPUT_CONTROLLED_EXPORT_'
              'COMPLETED_SUCCESSFULLY')
        print('SCRIPT_END=NORMAL')
    elif safety_pass:
        print('NATIVE_CANONICAL_EXPORT_OPERATION=FAILED')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('SCRIPT_END=NORMAL_AFTER_CONTROLLED_'
              'EXPORT_CONTRACT_FAILURE')
    else:
        print('NATIVE_CANONICAL_EXPORT_OPERATION='
              'SAFETY_VIOLATION')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')


main()

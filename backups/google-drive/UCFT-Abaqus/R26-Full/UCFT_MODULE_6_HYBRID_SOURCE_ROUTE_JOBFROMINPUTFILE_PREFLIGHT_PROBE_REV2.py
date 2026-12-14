# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


try:
    TEXT_TYPE = unicode
    BINARY_TYPE = str
except NameError:
    TEXT_TYPE = str
    BINARY_TYPE = bytes


SCRIPT_NAME = (
    'UCFT_MODULE_6_HYBRID_SOURCE_ROUTE_JOBFROMINPUTFILE_'
    'PREFLIGHT_PROBE_REV2.py')
SCRIPT_REVISION = 2

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

MODEL_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707',
     6, 3, 1, 3, 703, 'KEYWORDBLOCK'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707',
     6, 3, 1, 3, 703, 'KEYWORDBLOCK'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT',
     10, 0, 1, 3, 762, 'KEYWORDBLOCK'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT',
     84, 0, 3, 3, 0, 'JOBFROMINPUTFILE'),
)

CANONICAL_JOB_KEY = 'Job_UCFT_T360_GS_EXPLICIT'
ALTERNATE_JOB_KEY = 'Job_UCFT_T360_GS_EXPLICIT_T120BASE'

EXPECTED_CANONICAL_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\Job_UCFT_T360_GS_EXPLICIT.inp')
EXPECTED_ALTERNATE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\Job_UCFT_T360_GS_EXPLICIT_T120BASE.inp')

EXPECTED_CANONICAL_SHA256 = (
    '3468bc298654d681b94485ed0e9367e95a72825d98aaa3c3292cbdc8d78ce7d4')
EXPECTED_ALTERNATE_SHA256 = (
    'f31727efb80e745c6b1fd0d6328916c3605e5706621cd27c46bdaa5eb08e1732')

EXPECTED_HEADER_JOB = 'Job_UCFT_T360_GS_EXPLICIT'
EXPECTED_HEADER_MODEL = 'UCFT_T360_GS_EXPLICIT'

MODEL_REPOSITORY_NAMES = (
    'boundaryConditions',
    'loads',
    'steps',
    'fieldOutputRequests',
    'historyOutputRequests',
)

LOAD_KEYWORDS = (
    'CLOAD',
    'DLOAD',
    'DSLOAD',
)

OUTPUT_KEYWORDS = (
    'OUTPUT',
    'FIELD OUTPUT',
    'HISTORY OUTPUT',
    'NODE OUTPUT',
    'ELEMENT OUTPUT',
    'NODE PRINT',
    'ELEMENT PRINT',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MEMBER = 'NONE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL = 'NONE'
CURRENT_JOB = 'NONE'
CURRENT_FILE = 'NONE'


class AuditContractError(Exception):
    pass


def set_context(
        stage,
        member,
        object_type,
        model_name,
        job_name,
        file_path):

    global CURRENT_STAGE
    global CURRENT_MEMBER
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL
    global CURRENT_JOB
    global CURRENT_FILE

    CURRENT_STAGE = stage
    CURRENT_MEMBER = member
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL = model_name
    CURRENT_JOB = job_name
    CURRENT_FILE = file_path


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


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            str(value)))


def sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort(
        key=str)
    return tuple(keys)


def repository_signature(repository):
    keys = sorted_keys(repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        records.append(
            (
                str(key),
                type_qualified_name(
                    repository[key]),
            ))
        index += 1

    return tuple(records)


def model_repository(
        model,
        repository_name):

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
        'UNSUPPORTED_MODEL_REPOSITORY')


def sha256_bytes(data):
    return hashlib.sha256(
        data).hexdigest()


def read_binary_file(file_path):
    set_context(
        'READ_EXTERNAL_INPUT_FILE',
        'binary_content',
        'File',
        'NONE',
        'NONE',
        file_path)

    stream = open(
        file_path,
        'rb')

    try:
        data = stream.read()
    finally:
        stream.close()

    return data


def decode_bytes(data):
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        return data.decode('latin-1')


def value_bytes_for_hash(value):
    if isinstance(value, BINARY_TYPE):
        return value

    if isinstance(value, TEXT_TYPE):
        return value.encode('utf-8')

    return TEXT_TYPE(value).encode(
        'utf-8')


def keyword_block_signature(
        keyword_block,
        model_name):

    blocks = keyword_block.sieBlocks
    hashes = []
    index = 0

    while index < len(blocks):
        set_context(
            'HASH_KEYWORDBLOCK_SIEBLOCK',
            'sieBlocks',
            type_name(keyword_block),
            model_name,
            'NONE',
            'BLOCK_INDEX_%d' % index)

        hashes.append(
            sha256_bytes(
                value_bytes_for_hash(
                    blocks[index])))
        index += 1

    return (
        str(keyword_block.edited),
        str(keyword_block.lastSynchCount),
        len(blocks),
        tuple(hashes),
    )


def capture_basic_snapshot():
    model_names = list(mdb.models.keys())
    model_names.sort()

    job_names = list(mdb.jobs.keys())
    job_names.sort()

    model_records = []
    target_index = 0

    while target_index < len(MODEL_TARGETS):
        model_label = MODEL_TARGETS[target_index][0]
        model_name = MODEL_TARGETS[target_index][1]
        model = mdb.models[model_name]
        repository_records = []
        repository_index = 0

        while repository_index < len(
                MODEL_REPOSITORY_NAMES):

            repository_name = (
                MODEL_REPOSITORY_NAMES[
                    repository_index])
            repository_records.append(
                (
                    repository_name,
                    repository_signature(
                        model_repository(
                            model,
                            repository_name)),
                ))
            repository_index += 1

        model_records.append(
            (
                model_label,
                model_name,
                tuple(repository_records),
                keyword_block_signature(
                    model.keywordBlock,
                    model_name),
            ))
        target_index += 1

    return {
        'model_names': tuple(model_names),
        'job_names': tuple(job_names),
        'job_repository': repository_signature(
            mdb.jobs),
        'mdb_path': str(mdb.pathName),
        'working_directory': str(os.getcwd()),
        'model_records': tuple(model_records),
    }


def compare_basic_snapshots(
        before_snapshot,
        after_snapshot):

    model_names_match = (
        before_snapshot['model_names'] ==
        after_snapshot['model_names'])
    job_names_match = (
        before_snapshot['job_names'] ==
        after_snapshot['job_names'])
    job_repository_match = (
        before_snapshot['job_repository'] ==
        after_snapshot['job_repository'])
    mdb_path_match = (
        before_snapshot['mdb_path'] ==
        after_snapshot['mdb_path'])
    working_directory_match = (
        before_snapshot['working_directory'] ==
        after_snapshot['working_directory'])
    model_records_match = (
        before_snapshot['model_records'] ==
        after_snapshot['model_records'])

    print('MODEL_NAMES_UNCHANGED=%s' % yes_no(
        model_names_match))
    print('JOB_NAMES_UNCHANGED=%s' % yes_no(
        job_names_match))
    print('JOB_REPOSITORY_UNCHANGED=%s' % yes_no(
        job_repository_match))
    print('MDB_PATH_NAME_UNCHANGED=%s' % yes_no(
        mdb_path_match))
    print('WORKING_DIRECTORY_UNCHANGED=%s' % yes_no(
        working_directory_match))
    print('AUDITED_MODEL_REPOSITORIES_AND_'
          'KEYWORDBLOCKS_UNCHANGED=%s' % yes_no(
              model_records_match))

    passed = (
        model_names_match and
        job_names_match and
        job_repository_match and
        mdb_path_match and
        working_directory_match and
        model_records_match)

    print('READ_ONLY_BASIC_INVARIANTS=%s' % (
        'PASS' if passed else 'FAIL'))

    return passed


def validate_exact_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'NONE',
        'Mdb',
        'NONE',
        'NONE',
        'NONE')

    print('EXACT_TARGET_VALIDATION_BEGIN')

    path_match = (
        normalize_path(EXPECTED_CAE_PATH) ==
        normalize_path(mdb.pathName))

    print('EXPECTED_CAE_PATH=%s' % EXPECTED_CAE_PATH)
    print('ACTUAL_CAE_PATH=%s' % str(mdb.pathName))
    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))

    if not path_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    model_names = set(mdb.models.keys())
    target_index = 0

    while target_index < len(MODEL_TARGETS):
        model_label = MODEL_TARGETS[target_index][0]
        model_name = MODEL_TARGETS[target_index][1]
        present = model_name in model_names

        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(present),
        ))

        if not present:
            raise AuditContractError(
                'REQUIRED_MODEL_MISSING')

        target_index += 1

    job_names = set(mdb.jobs.keys())
    canonical_present = (
        CANONICAL_JOB_KEY in job_names)
    alternate_present = (
        ALTERNATE_JOB_KEY in job_names)

    print('CANONICAL_JOB_PRESENT=%s' % yes_no(
        canonical_present))
    print('ALTERNATE_JOB_PRESENT=%s' % yes_no(
        alternate_present))

    if not canonical_present:
        raise AuditContractError(
            'CANONICAL_JOB_MISSING')

    if not alternate_present:
        raise AuditContractError(
            'ALTERNATE_JOB_MISSING')

    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')


def validate_inventory_lock():
    set_context(
        'VALIDATE_INVENTORY_LOCK',
        'NONE',
        'Repository',
        'NONE',
        'NONE',
        'NONE')

    print('INVENTORY_LOCK_VALIDATION_BEGIN')

    all_match = True
    target_index = 0

    while target_index < len(MODEL_TARGETS):
        target = MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[model_name]
        expected_counts = {
            'boundaryConditions': target[2],
            'loads': target[3],
            'steps': 2,
            'fieldOutputRequests': target[4],
            'historyOutputRequests': target[5],
        }
        names = list(expected_counts.keys())
        names.sort()
        index = 0

        print('MODEL_INVENTORY_LOCK_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while index < len(names):
            name = names[index]
            expected = expected_counts[name]
            actual = len(
                model_repository(
                    model,
                    name))
            match = expected == actual

            print('MODEL_REPOSITORY_COUNT=%s|'
                  'EXPECTED=%d|ACTUAL=%d|MATCH=%s' % (
                      name,
                      expected,
                      actual,
                      yes_no(match),
                  ))

            if not match:
                all_match = False

            index += 1

        print('MODEL_INVENTORY_LOCK_END')
        target_index += 1

    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        all_match))
    print('INVENTORY_LOCK_VALIDATION_END')

    return all_match


def first_nonempty_line(text):
    lines = str(text).splitlines()
    index = 0

    while index < len(lines):
        value = lines[index].strip()

        if value:
            return value

        index += 1

    return ''


def keyword_name_from_block(block):
    first_line = first_nonempty_line(block)

    if not first_line.startswith('*'):
        return 'COMMENT_OR_DATA'

    value = first_line[1:]
    comma_index = value.find(',')

    if comma_index >= 0:
        value = value[:comma_index]

    return value.strip().upper()


def increment_count(counts, name):
    counts[name] = counts.get(name, 0) + 1


def has_any_keyword(counts, names):
    index = 0

    while index < len(names):
        if counts.get(names[index], 0) > 0:
            return True

        index += 1

    return False


def audit_keyword_routes():
    set_context(
        'AUDIT_KEYWORDBLOCK_SOURCE_ROUTES',
        'edited;lastSynchCount;sieBlocks',
        'KeywordBlock',
        'NONE',
        'NONE',
        'NONE')

    print('KEYWORDBLOCK_SOURCE_ROUTE_AUDIT_BEGIN')

    all_match = True
    target_index = 0

    while target_index < len(MODEL_TARGETS):
        target = MODEL_TARGETS[target_index]
        model_label = target[0]
        model_name = target[1]
        expected_blocks = target[6]
        expected_route = target[7]
        model = mdb.models[model_name]
        keyword_block = model.keywordBlock

        set_context(
            'READ_KEYWORDBLOCK_DIRECT_MEMBERS',
            'edited;lastSynchCount;sieBlocks',
            type_name(keyword_block),
            model_name,
            'NONE',
            'NONE')

        edited = keyword_block.edited
        last_synch_count = keyword_block.lastSynchCount
        blocks = keyword_block.sieBlocks
        counts = {}
        index = 0

        while index < len(blocks):
            increment_count(
                counts,
                keyword_name_from_block(
                    blocks[index]))
            index += 1

        available = len(blocks) > 0
        amplitude_present = (
            counts.get('AMPLITUDE', 0) > 0)
        boundary_present = (
            counts.get('BOUNDARY', 0) > 0)
        load_required = target[3] > 0
        load_present = has_any_keyword(
            counts,
            LOAD_KEYWORDS)
        output_present = has_any_keyword(
            counts,
            OUTPUT_KEYWORDS)
        families_present = (
            amplitude_present and
            boundary_present and
            output_present and
            (
                not load_required or
                load_present
            )
        )

        if expected_route == 'KEYWORDBLOCK':
            route_match = (
                available and
                len(blocks) == expected_blocks and
                families_present)
        else:
            route_match = (
                not available and
                len(blocks) == expected_blocks)

        print('MODEL_SOURCE_ROUTE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('EXPECTED_SOURCE_ROUTE=%s' % (
            expected_route))
        print('KEYWORDBLOCK_EDITED=%s' % str(
            edited))
        print('KEYWORDBLOCK_LAST_SYNCH_COUNT=%s' % str(
            last_synch_count))
        print('EXPECTED_SIEBLOCK_COUNT=%d' % (
            expected_blocks))
        print('ACTUAL_SIEBLOCK_COUNT=%d' % (
            len(blocks)))
        print('KEYWORD_SOURCE_AVAILABLE=%s' % yes_no(
            available))
        print('REQUIRED_SOURCE_KEYWORD_FAMILIES_PRESENT=%s' % yes_no(
            families_present))
        print('SOURCE_ROUTE_MATCH=%s' % yes_no(
            route_match))
        print('KEYWORD_SOURCE_FRESHNESS_PROVEN=NO')
        print('MODEL_SOURCE_ROUTE_END')

        if not route_match:
            all_match = False

        target_index += 1

    print('KEYWORDBLOCK_SOURCE_ROUTE_CONTRACT=%s' % yes_no(
        all_match))
    print('KEYWORDBLOCK_SOURCE_ROUTE_AUDIT_END')

    return all_match


def append_inp_extension(value):
    text = str(value)

    if text.lower().endswith('.inp'):
        return text

    return text + '.inp'


def resolve_input_file(raw_value):
    value = append_inp_extension(raw_value)
    candidates = []

    if os.path.isabs(value):
        candidates.append(value)
    else:
        candidates.append(
            os.path.join(
                os.getcwd(),
                value))
        candidates.append(
            os.path.join(
                os.path.dirname(
                    str(mdb.pathName)),
                value))

    unique = {}
    index = 0

    while index < len(candidates):
        candidate = candidates[index]

        if os.path.isfile(candidate):
            unique[
                normalize_path(candidate)] = candidate

        index += 1

    keys = list(unique.keys())
    keys.sort()
    result = []
    index = 0

    while index < len(keys):
        result.append(unique[keys[index]])
        index += 1

    return tuple(result)


def parse_header(text):
    lines = text.splitlines()
    limit = min(len(lines), 100)
    job_name = ''
    model_name = ''
    generated_by = ''
    index = 0

    while index < limit:
        line = lines[index].strip()

        if line.startswith('** Job name:'):
            payload = line[
                len('** Job name:'):].strip()
            marker = ' Model name:'
            marker_index = payload.find(marker)

            if marker_index >= 0:
                job_name = payload[
                    :marker_index].strip()
                model_name = payload[
                    marker_index +
                    len(marker):].strip()
            else:
                job_name = payload

        if line.startswith('** Generated by:'):
            generated_by = line[
                len('** Generated by:'):].strip()

        index += 1

    return (
        job_name,
        model_name,
        generated_by,
    )


def keyword_counts_from_text(text):
    lines = text.splitlines()
    counts = {}
    index = 0

    while index < len(lines):
        line = lines[index].strip()

        if (
            line.startswith('*') and
            not line.startswith('**')
        ):
            value = line[1:]
            comma_index = value.find(',')

            if comma_index >= 0:
                value = value[:comma_index]

            increment_count(
                counts,
                value.strip().upper())

        index += 1

    return counts


def count_value(counts, name):
    return counts.get(name, 0)


def audit_input_job(
        job_key,
        expected_path,
        expected_hash,
        role):

    job_object = mdb.jobs[job_key]
    runtime_type = type_name(job_object)

    if runtime_type != 'JobFromInputFile':
        raise AuditContractError(
            'EXPECTED_JOBFROMINPUTFILE')

    set_context(
        'READ_JOBFROMINPUTFILE_DIRECT_MEMBERS',
        'name;inputFileName;scratch;status;analysis;type',
        runtime_type,
        EXPECTED_HEADER_MODEL,
        job_key,
        'NONE')

    name = str(job_object.name)
    input_file_name = str(
        job_object.inputFileName)
    scratch = str(job_object.scratch)
    status = str(job_object.status)
    analysis = str(job_object.analysis)
    job_type = str(job_object.type)

    candidates = resolve_input_file(
        input_file_name)
    resolved = len(candidates) == 1
    resolved_path = (
        candidates[0] if resolved else 'NONE')
    expected_path_match = (
        resolved and
        normalize_path(resolved_path) ==
        normalize_path(expected_path))

    file_hash = 'NONE'
    header_job = ''
    header_model = ''
    generated_by = ''
    counts = {}
    families_complete = False
    before_signature = None

    if resolved:
        before_signature = (
            os.path.getsize(resolved_path),
            os.path.getmtime(resolved_path),
        )
        data = read_binary_file(resolved_path)
        file_hash = sha256_bytes(data)
        text = decode_bytes(data)
        header_job, header_model, generated_by = (
            parse_header(text))
        counts = keyword_counts_from_text(text)
        families_complete = (
            count_value(counts, 'AMPLITUDE') > 0 and
            count_value(counts, 'BOUNDARY') > 0 and
            has_any_keyword(counts, OUTPUT_KEYWORDS)
        )

    hash_match = file_hash == expected_hash
    header_job_match = (
        header_job == EXPECTED_HEADER_JOB)
    header_model_match = (
        header_model == EXPECTED_HEADER_MODEL)
    completed = status == 'COMPLETED'

    contract = (
        name == job_key and
        resolved and
        expected_path_match and
        hash_match and
        header_job_match and
        header_model_match and
        families_complete)

    print('JOBFROMINPUTFILE_SOURCE_RECORD_BEGIN')
    print('SOURCE_ROLE=%s' % role)
    print('JOB_KEY=%s' % job_key)
    print('JOB_RUNTIME_TYPE=%s' % (
        type_qualified_name(job_object)))
    print('JOB_NAME=%s' % name)
    print('JOB_TYPE=%s' % job_type)
    print('JOB_ANALYSIS=%s' % analysis)
    print('JOB_STATUS=%s' % status)
    print('JOB_STATUS_COMPLETED=%s' % yes_no(
        completed))
    print('JOB_SCRATCH=%s' % scratch)
    print('JOB_INPUT_FILE_NAME_RAW=%s' % (
        input_file_name))
    print('INPUT_FILE_CANDIDATE_COUNT=%d' % (
        len(candidates)))

    index = 0

    while index < len(candidates):
        print('INPUT_FILE_CANDIDATE=%s' % (
            candidates[index]))
        index += 1

    print('INPUT_FILE_RESOLVED=%s' % yes_no(
        resolved))
    print('INPUT_FILE_RESOLVED_PATH=%s' % (
        resolved_path))
    print('EXPECTED_INPUT_FILE_PATH=%s' % (
        expected_path))
    print('EXPECTED_PATH_MATCH=%s' % yes_no(
        expected_path_match))
    print('INPUT_FILE_SHA256=%s' % file_hash)
    print('EXPECTED_INPUT_FILE_SHA256=%s' % (
        expected_hash))
    print('INPUT_FILE_SHA256_MATCH=%s' % yes_no(
        hash_match))
    print('HEADER_JOB_NAME=%s' % header_job)
    print('HEADER_JOB_NAME_MATCH=%s' % yes_no(
        header_job_match))
    print('HEADER_MODEL_NAME=%s' % header_model)
    print('HEADER_MODEL_NAME_MATCH=%s' % yes_no(
        header_model_match))
    print('GENERATED_BY=%s' % generated_by)
    print('BOUNDARY_KEYWORD_COUNT=%d' % (
        count_value(counts, 'BOUNDARY')))
    print('OUTPUT_KEYWORD_COUNT=%d' % (
        count_value(counts, 'OUTPUT')))
    print('NODE_OUTPUT_KEYWORD_COUNT=%d' % (
        count_value(counts, 'NODE OUTPUT')))
    print('ELEMENT_OUTPUT_KEYWORD_COUNT=%d' % (
        count_value(counts, 'ELEMENT OUTPUT')))
    print('CONTACT_PAIR_KEYWORD_COUNT=%d' % (
        count_value(counts, 'CONTACT PAIR')))
    print('TIE_KEYWORD_COUNT=%d' % (
        count_value(counts, 'TIE')))
    print('FIXED_MASS_SCALING_KEYWORD_COUNT=%d' % (
        count_value(counts, 'FIXED MASS SCALING')))
    print('SOURCE_KEYWORD_FAMILIES_COMPLETE=%s' % yes_no(
        families_complete))
    print('JOBFROMINPUTFILE_DIRECT_SOURCE_CONTRACT=%s' % yes_no(
        contract))
    print('JOB_ACTION_ATTEMPTED=NO')
    print('INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('JOBFROMINPUTFILE_SOURCE_RECORD_END')

    return {
        'job_key': job_key,
        'resolved': resolved,
        'path': resolved_path,
        'hash': file_hash,
        'contract': contract,
        'before_signature': before_signature,
    }


def audit_job_sources():
    set_context(
        'AUDIT_JOBFROMINPUTFILE_SOURCES',
        'inputFileName',
        'JobFromInputFile',
        EXPECTED_HEADER_MODEL,
        'NONE',
        'NONE')

    print('JOBFROMINPUTFILE_SOURCE_AUDIT_BEGIN')

    canonical = audit_input_job(
        CANONICAL_JOB_KEY,
        EXPECTED_CANONICAL_PATH,
        EXPECTED_CANONICAL_SHA256,
        'CANONICAL_T360_ANALYSIS_SOURCE')
    alternate = audit_input_job(
        ALTERNATE_JOB_KEY,
        EXPECTED_ALTERNATE_PATH,
        EXPECTED_ALTERNATE_SHA256,
        'ALTERNATE_T120BASE_SOURCE')

    paths_distinct = (
        canonical['resolved'] and
        alternate['resolved'] and
        normalize_path(canonical['path']) !=
        normalize_path(alternate['path']))
    hashes_distinct = (
        canonical['hash'] !=
        alternate['hash'])
    contract = (
        canonical['contract'] and
        alternate['contract'] and
        paths_distinct and
        hashes_distinct)

    print('CANONICAL_AND_ALTERNATE_PATHS_DISTINCT=%s' % yes_no(
        paths_distinct))
    print('CANONICAL_AND_ALTERNATE_HASHES_DISTINCT=%s' % yes_no(
        hashes_distinct))
    print('CANONICAL_SOURCE_SELECTED_BY_EXACT_JOB_KEY=YES')
    print('ALTERNATE_T120BASE_CLASSIFIED_SEPARATELY=YES')
    print('JOBFROMINPUTFILE_SOURCE_ROUTE_CONTRACT=%s' % yes_no(
        contract))
    print('JOBFROMINPUTFILE_SOURCE_AUDIT_END')

    return {
        'canonical': canonical,
        'alternate': alternate,
        'contract': contract,
    }


def verify_input_files_unchanged(
        source_result):

    print('EXTERNAL_INPUT_FILE_INVARIANT_AUDIT_BEGIN')

    all_unchanged = True
    names = (
        'canonical',
        'alternate',
    )
    index = 0

    while index < len(names):
        name = names[index]
        record = source_result[name]
        path = record['path']
        before = record['before_signature']
        after = (
            os.path.getsize(path),
            os.path.getmtime(path),
        )
        unchanged = before == after

        print('INPUT_FILE_ROLE=%s' % name.upper())
        print('INPUT_FILE_PATH=%s' % path)
        print('INPUT_FILE_SIZE_AND_MTIME_UNCHANGED=%s' % yes_no(
            unchanged))

        if not unchanged:
            all_unchanged = False

        index += 1

    print('AUDITED_EXTERNAL_INPUT_FILES_UNCHANGED=%s' % yes_no(
        all_unchanged))
    print('EXTERNAL_INPUT_FILE_INVARIANT_AUDIT_END')

    return all_unchanged


def evaluate_contracts(
        inventory_contract,
        keyword_contract,
        source_result):

    hybrid_contract = (
        inventory_contract and
        keyword_contract and
        source_result['contract'])

    print('MODULE_6_HYBRID_SOURCE_ROUTE_'
          'CONTRACT_SUMMARY_BEGIN')
    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        inventory_contract))
    print('KEYWORDBLOCK_SOURCE_ROUTE_CONTRACT=%s' % yes_no(
        keyword_contract))
    print('JOBFROMINPUTFILE_SOURCE_ROUTE_CONTRACT=%s' % yes_no(
        source_result['contract']))
    print('T120_NATIVE_SOURCE_ROUTE=KEYWORDBLOCK')
    print('T360_NATIVE_SOURCE_ROUTE=KEYWORDBLOCK')
    print('T120_ANALYSIS_SOURCE_ROUTE=KEYWORDBLOCK')
    print('T360_ANALYSIS_SOURCE_ROUTE='
          'CANONICAL_JOBFROMINPUTFILE')
    print('T360_ANALYSIS_CANONICAL_JOB_KEY=%s' % (
        CANONICAL_JOB_KEY))
    print('T360_ANALYSIS_ALTERNATE_JOB_KEY=%s' % (
        ALTERNATE_JOB_KEY))
    print('ALTERNATE_T120BASE_IS_CANONICAL_SOURCE=NO')
    print('HYBRID_SOURCE_ROUTE_CONTRACT=%s' % yes_no(
        hybrid_contract))
    print('EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
          'EXTRACTION_GENERATION_AUTHORIZED=%s' % yes_no(
              hybrid_contract))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              hybrid_contract))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('NEXT_STEP='
          'GENERATE_EXACT_T360_ANALYSIS_EXTERNAL_'
          'SOURCE_EXTRACTION_AUDIT')
    print('MODULE_6_HYBRID_SOURCE_ROUTE_'
          'CONTRACT_SUMMARY_END')

    return hybrid_contract


def print_header():
    print('MODULE_6_HYBRID_SOURCE_ROUTE_JOBFROMINPUTFILE_'
          'PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
          'LOAD_OUTPUT_CONTRACT')
    print('PREFLIGHT_PART=PART_A_HYBRID_SOURCE_ROUTE')
    print('PREVIOUS_PREFLIGHT_STATE='
          'HYBRID_SOURCE_ROUTE_REVISION_1_'
          'FAILED_BEFORE_AUDIT_AT_KEYWORDBLOCK_HASH_ENCODING')
    print('REVISION_2_CORRECTION='
          'PYTHON2_BINARY_SAFE_KEYWORDBLOCK_HASHING_'
          'AND_INITIAL_SNAPSHOT_FAILURE_GUARD')
    print('PROBE_SCOPE='
          'THREE_KEYWORDBLOCK_ROUTES_AND_'
          'T360_JOBFROMINPUTFILE_CANONICAL_SOURCE_SELECTION')
    print('JOBFROMINPUTFILE_DIRECT_MEMBER=inputFileName')
    print('CANONICAL_SELECTION_RULE='
          'EXACT_JOB_KEY_PLUS_INPUTFILENAME_PATH_HASH_HEADER')
    print('SOURCE_FRESHNESS_PROVEN=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('READ_ONLY_AUDIT=YES')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_failure_context():
    print('MODULE_6_HYBRID_SOURCE_ROUTE_JOBFROMINPUTFILE_'
          'PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print('FAILED_MEMBER_NAME=%s' % CURRENT_MEMBER)
    print('FAILED_OBJECT_TYPE=%s' % CURRENT_OBJECT_TYPE)
    print('FAILED_MODEL_NAME=%s' % CURRENT_MODEL)
    print('FAILED_JOB_NAME=%s' % CURRENT_JOB)
    print('FAILED_FILE_PATH=%s' % CURRENT_FILE)
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = None

    try:
        before_snapshot = (
            capture_basic_snapshot())

        validate_exact_targets()
        inventory_contract = validate_inventory_lock()
        keyword_contract = audit_keyword_routes()
        source_result = audit_job_sources()
        hybrid_contract = evaluate_contracts(
            inventory_contract,
            keyword_contract,
            source_result)
        files_unchanged = verify_input_files_unchanged(
            source_result)
        after_snapshot = capture_basic_snapshot()
        basic_read_only = compare_basic_snapshots(
            before_snapshot,
            after_snapshot)
        read_only_pass = (
            files_unchanged and
            basic_read_only)

        print('READ_ONLY_INVARIANTS_FINAL=%s' % (
            'PASS' if read_only_pass else 'FAIL'))

        if not read_only_pass:
            print('MODULE_6_HYBRID_SOURCE_ROUTE_'
                  'FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            return

        if not hybrid_contract:
            raise AuditContractError(
                'HYBRID_SOURCE_ROUTE_CONTRACT_FAILED')

        print('MODULE_6_HYBRID_SOURCE_ROUTE_JOBFROMINPUTFILE_'
              'PREFLIGHT_COMPLETED_SUCCESSFULLY')
        print('HYBRID_SOURCE_ROUTE_CONTRACT=YES')
        print('EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
              'EXTRACTION_GENERATION_AUTHORIZED=YES')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
        print('INPUT_FILE_WRITE_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('MODULE_6_HYBRID_SOURCE_ROUTE_JOBFROMINPUTFILE_'
              'PREFLIGHT_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure_context()

        read_only_evaluated = False
        read_only_pass = False

        if before_snapshot is not None:
            after_failure_snapshot = (
                capture_basic_snapshot())
            read_only_pass = compare_basic_snapshots(
                before_snapshot,
                after_failure_snapshot)
            read_only_evaluated = True

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE_EVALUATED=%s' % (
            yes_no(read_only_evaluated)))

        if read_only_evaluated:
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
                'PASS' if read_only_pass else 'FAIL'))
        else:
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE='
                  'NOT_EVALUATED_BEFORE_INITIAL_SNAPSHOT')

        print('MODULE_6_HYBRID_SOURCE_ROUTE_FINAL_STATUS=FAILED')
        print('EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
              'EXTRACTION_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
        print('INPUT_FILE_WRITE_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if (
            read_only_evaluated and
            not read_only_pass
        ):
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
        else:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')


main()

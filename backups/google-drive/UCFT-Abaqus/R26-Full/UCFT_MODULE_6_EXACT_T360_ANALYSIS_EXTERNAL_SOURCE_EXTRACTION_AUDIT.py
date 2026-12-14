# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import re
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
    'EXTRACTION_AUDIT.py')
SCRIPT_REVISION = 1

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

T360_ANALYSIS_MODEL_NAME = (
    'UCFT_T360_GS_EXPLICIT')
CANONICAL_JOB_KEY = (
    'Job_UCFT_T360_GS_EXPLICIT')
ALTERNATE_JOB_KEY = (
    'Job_UCFT_T360_GS_EXPLICIT_T120BASE')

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

EXPECTED_HEADER_JOB = (
    'Job_UCFT_T360_GS_EXPLICIT')
EXPECTED_HEADER_MODEL = (
    'UCFT_T360_GS_EXPLICIT')

EXPECTED_T360_MODEL_COUNTS = {
    'boundaryConditions': 84,
    'loads': 0,
    'steps': 2,
    'fieldOutputRequests': 3,
    'historyOutputRequests': 3,
    'constraints': 43,
    'interactions': 16,
    'interactionProperties': 2,
    'amplitudes': 1,
}

EXPECTED_CANONICAL_KEYWORD_COUNTS = {
    'AMPLITUDE': 1,
    'BOUNDARY': 4,
    'BULK VISCOSITY': 1,
    'DYNAMIC': 1,
    'ELEMENT OUTPUT': 1,
    'END STEP': 1,
    'ENERGY OUTPUT': 1,
    'FIXED MASS SCALING': 1,
    'IMPERFECTION': 1,
    'NODE OUTPUT': 3,
    'OUTPUT': 2,
    'STEP': 1,
}

EXPECTED_CANONICAL_ARCHITECTURE_COUNTS = {
    'CONTACT OUTPUT': 1,
    'CONTACT PAIR': 16,
    'TIE': 42,
}

EXPECTED_ALTERNATE_DIFFERENTIAL_COUNTS = {
    'BOUNDARY': 3,
    'ELEMENT OUTPUT': 28,
    'NODE OUTPUT': 5,
    'OUTPUT': 3,
}

EXTRACT_KEYWORDS = (
    'AMPLITUDE',
    'BOUNDARY',
    'BULK VISCOSITY',
    'CLOAD',
    'DLOAD',
    'DSLOAD',
    'DYNAMIC',
    'ELEMENT OUTPUT',
    'ENERGY OUTPUT',
    'FIXED MASS SCALING',
    'HISTORY OUTPUT',
    'IMPERFECTION',
    'NODE OUTPUT',
    'NODE PRINT',
    'ELEMENT PRINT',
    'OUTPUT',
    'PRINT',
    'RESTART',
    'STEP',
    'END STEP',
)

MODEL_REPOSITORY_NAMES = (
    'amplitudes',
    'boundaryConditions',
    'constraints',
    'fieldOutputRequests',
    'historyOutputRequests',
    'interactionProperties',
    'interactions',
    'loads',
    'steps',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MEMBER = 'NONE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL = 'NONE'
CURRENT_JOB = 'NONE'
CURRENT_FILE = 'NONE'
CURRENT_LINE_NUMBER = -1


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
        member,
        object_type,
        model_name,
        job_name,
        file_path,
        line_number):

    global CURRENT_STAGE
    global CURRENT_MEMBER
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL
    global CURRENT_JOB
    global CURRENT_FILE
    global CURRENT_LINE_NUMBER

    CURRENT_STAGE = stage
    CURRENT_MEMBER = member
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL = model_name
    CURRENT_JOB = job_name
    CURRENT_FILE = file_path
    CURRENT_LINE_NUMBER = line_number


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

    if repository_name == 'amplitudes':
        return model.amplitudes

    if repository_name == 'boundaryConditions':
        return model.boundaryConditions

    if repository_name == 'constraints':
        return model.constraints

    if repository_name == 'fieldOutputRequests':
        return model.fieldOutputRequests

    if repository_name == 'historyOutputRequests':
        return model.historyOutputRequests

    if repository_name == 'interactionProperties':
        return model.interactionProperties

    if repository_name == 'interactions':
        return model.interactions

    if repository_name == 'loads':
        return model.loads

    if repository_name == 'steps':
        return model.steps

    raise AuditContractError(
        'UNSUPPORTED_MODEL_REPOSITORY')


def value_bytes(value):
    if isinstance(value, BINARY_TYPE):
        return value

    if isinstance(value, TEXT_TYPE):
        return value.encode('utf-8')

    return TEXT_TYPE(value).encode(
        'utf-8')


def ascii_safe_text(value):
    if isinstance(value, TEXT_TYPE):
        return value.encode(
            'ascii',
            'backslashreplace')

    if isinstance(value, BINARY_TYPE):
        try:
            unicode_value = value.decode(
                'utf-8')
        except UnicodeDecodeError:
            unicode_value = value.decode(
                'latin-1')

        return unicode_value.encode(
            'ascii',
            'backslashreplace')

    return TEXT_TYPE(value).encode(
        'ascii',
        'backslashreplace')


def sha256_bytes(data):
    return hashlib.sha256(
        data).hexdigest()


def read_binary_file(file_path):
    set_context(
        'READ_EXTERNAL_INPUT_FILE',
        'binary_content',
        'InputFile',
        T360_ANALYSIS_MODEL_NAME,
        'NONE',
        file_path,
        -1)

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


def file_signature(file_path):
    data = read_binary_file(
        file_path)

    return (
        os.path.getsize(file_path),
        os.path.getmtime(file_path),
        sha256_bytes(data),
    )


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
        str(keyword_block.edited),
        str(keyword_block.lastSynchCount),
        len(blocks),
        tuple(hashes),
    )


def capture_snapshot():
    model_names = list(
        mdb.models.keys())
    model_names.sort()

    job_names = list(
        mdb.jobs.keys())
    job_names.sort()

    model = mdb.models[
        T360_ANALYSIS_MODEL_NAME]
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

    return {
        'model_names':
            tuple(model_names),
        'job_names':
            tuple(job_names),
        'job_repository':
            repository_signature(
                mdb.jobs),
        'mdb_path':
            str(mdb.pathName),
        'working_directory':
            str(os.getcwd()),
        'model_repositories':
            tuple(repository_records),
        'keyword_block':
            keyword_block_signature(
                model.keywordBlock),
        'canonical_file':
            file_signature(
                EXPECTED_CANONICAL_PATH),
        'alternate_file':
            file_signature(
                EXPECTED_ALTERNATE_PATH),
    }


def compare_snapshots(
        before_snapshot,
        after_snapshot):

    checks = (
        (
            'MODEL_NAMES_UNCHANGED',
            before_snapshot['model_names'] ==
            after_snapshot['model_names'],
        ),
        (
            'JOB_NAMES_UNCHANGED',
            before_snapshot['job_names'] ==
            after_snapshot['job_names'],
        ),
        (
            'JOB_REPOSITORY_UNCHANGED',
            before_snapshot['job_repository'] ==
            after_snapshot['job_repository'],
        ),
        (
            'MDB_PATH_NAME_UNCHANGED',
            before_snapshot['mdb_path'] ==
            after_snapshot['mdb_path'],
        ),
        (
            'WORKING_DIRECTORY_UNCHANGED',
            before_snapshot['working_directory'] ==
            after_snapshot['working_directory'],
        ),
        (
            'T360_MODEL_REPOSITORIES_UNCHANGED',
            before_snapshot['model_repositories'] ==
            after_snapshot['model_repositories'],
        ),
        (
            'T360_KEYWORDBLOCK_UNCHANGED',
            before_snapshot['keyword_block'] ==
            after_snapshot['keyword_block'],
        ),
        (
            'CANONICAL_INPUT_FILE_UNCHANGED',
            before_snapshot['canonical_file'] ==
            after_snapshot['canonical_file'],
        ),
        (
            'ALTERNATE_INPUT_FILE_UNCHANGED',
            before_snapshot['alternate_file'] ==
            after_snapshot['alternate_file'],
        ),
    )

    all_pass = True
    index = 0

    while index < len(checks):
        name = checks[index][0]
        value = checks[index][1]
        print('%s=%s' % (
            name,
            yes_no(value),
        ))

        if not value:
            all_pass = False

        index += 1

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if all_pass else
        'FAIL'))

    return all_pass


def validate_exact_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'NONE',
        'Mdb',
        T360_ANALYSIS_MODEL_NAME,
        'NONE',
        'NONE',
        -1)

    print('EXACT_TARGET_VALIDATION_BEGIN')

    path_match = (
        normalize_path(
            EXPECTED_CAE_PATH) ==
        normalize_path(
            mdb.pathName))
    model_present = (
        T360_ANALYSIS_MODEL_NAME in
        mdb.models.keys())
    canonical_job_present = (
        CANONICAL_JOB_KEY in
        mdb.jobs.keys())
    alternate_job_present = (
        ALTERNATE_JOB_KEY in
        mdb.jobs.keys())
    canonical_file_present = (
        os.path.isfile(
            EXPECTED_CANONICAL_PATH))
    alternate_file_present = (
        os.path.isfile(
            EXPECTED_ALTERNATE_PATH))

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))
    print('T360_ANALYSIS_MODEL_PRESENT=%s' % yes_no(
        model_present))
    print('CANONICAL_JOB_PRESENT=%s' % yes_no(
        canonical_job_present))
    print('ALTERNATE_JOB_PRESENT=%s' % yes_no(
        alternate_job_present))
    print('CANONICAL_INPUT_FILE_PRESENT=%s' % yes_no(
        canonical_file_present))
    print('ALTERNATE_INPUT_FILE_PRESENT=%s' % yes_no(
        alternate_file_present))

    if not path_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    if not model_present:
        raise AuditContractError(
            'T360_ANALYSIS_MODEL_MISSING')

    if not canonical_job_present:
        raise AuditContractError(
            'CANONICAL_JOB_MISSING')

    if not alternate_job_present:
        raise AuditContractError(
            'ALTERNATE_JOB_MISSING')

    if not canonical_file_present:
        raise AuditContractError(
            'CANONICAL_INPUT_FILE_MISSING')

    if not alternate_file_present:
        raise AuditContractError(
            'ALTERNATE_INPUT_FILE_MISSING')

    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')


def validate_t360_inventory_lock():
    set_context(
        'VALIDATE_T360_INVENTORY_LOCK',
        'NONE',
        'Repository',
        T360_ANALYSIS_MODEL_NAME,
        'NONE',
        'NONE',
        -1)

    print('T360_INVENTORY_LOCK_BEGIN')

    model = mdb.models[
        T360_ANALYSIS_MODEL_NAME]
    names = list(
        EXPECTED_T360_MODEL_COUNTS.keys())
    names.sort()
    all_match = True
    index = 0

    while index < len(names):
        name = names[index]
        expected = (
            EXPECTED_T360_MODEL_COUNTS[
                name])
        actual = len(
            model_repository(
                model,
                name))
        match = (
            expected == actual)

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

    keyword_block = model.keywordBlock
    keyword_route_match = (
        len(keyword_block.sieBlocks) == 0 and
        str(keyword_block.lastSynchCount) ==
        '0.0')

    print('T360_KEYWORDBLOCK_SIEBLOCK_COUNT=%d' % (
        len(keyword_block.sieBlocks)))
    print('T360_KEYWORDBLOCK_LAST_SYNCH_COUNT=%s' % (
        str(
            keyword_block.lastSynchCount)))
    print('T360_EXTERNAL_SOURCE_ROUTE_PRECONDITION=%s' % yes_no(
        keyword_route_match))

    contract = (
        all_match and
        keyword_route_match)

    print('T360_INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        contract))
    print('T360_INVENTORY_LOCK_END')

    return contract


def parse_header(text):
    lines = text.splitlines()
    limit = min(
        len(lines),
        100)
    job_name = ''
    model_name = ''
    generated_by = ''
    index = 0

    while index < limit:
        line = lines[index].strip()

        if line.startswith(
                '** Job name:'):

            payload = line[
                len('** Job name:'):].strip()
            marker = ' Model name:'
            marker_index = payload.find(
                marker)

            if marker_index >= 0:
                job_name = payload[
                    :marker_index].strip()
                model_name = payload[
                    marker_index +
                    len(marker):].strip()
            else:
                job_name = payload

        if line.startswith(
                '** Generated by:'):

            generated_by = line[
                len('** Generated by:'):].strip()

        index += 1

    return (
        job_name,
        model_name,
        generated_by,
    )


def keyword_name_from_line(line):
    value = line.strip()

    if not value.startswith('*'):
        return ''

    if value.startswith('**'):
        return ''

    value = value[1:]
    comma_index = value.find(',')

    if comma_index >= 0:
        value = value[
            :comma_index]

    return value.strip().upper()


def keyword_parameter_text(line):
    value = line.strip()
    comma_index = value.find(',')

    if comma_index < 0:
        return 'NONE'

    return value[
        comma_index + 1:].strip()


def increment_count(
        counts,
        name):

    counts[name] = (
        counts.get(name, 0) + 1)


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


def parse_keyword_blocks(text):
    lines = text.splitlines()
    keyword_line_indexes = []
    line_index = 0

    while line_index < len(lines):
        if keyword_name_from_line(
                lines[line_index]):

            keyword_line_indexes.append(
                line_index)

        line_index += 1

    records = []
    keyword_index = 0
    current_step = 'MODEL_DATA'

    while keyword_index < len(
            keyword_line_indexes):

        start_index = (
            keyword_line_indexes[
                keyword_index])

        if (
            keyword_index + 1 <
            len(keyword_line_indexes)
        ):
            end_index = (
                keyword_line_indexes[
                    keyword_index + 1])
        else:
            end_index = len(lines)

        keyword_line = lines[start_index]
        keyword_name = keyword_name_from_line(
            keyword_line)

        comment_start = start_index

        while (
            comment_start > 0 and
            lines[
                comment_start - 1].
            lstrip().startswith('**')
        ):
            comment_start -= 1

        comments = lines[
            comment_start:start_index]
        block_lines = lines[
            start_index:end_index]
        step_for_record = current_step

        if keyword_name == 'STEP':
            parameter_text = (
                keyword_parameter_text(
                    keyword_line))
            name_match = re.search(
                r'(?i)(?:^|,)\s*name\s*=\s*([^,]+)',
                ',' + parameter_text)

            if name_match:
                current_step = (
                    name_match.group(1).strip())
            else:
                current_step = 'UNNAMED_STEP'

            step_for_record = current_step

        record = {
            'index':
                keyword_index,
            'keyword':
                keyword_name,
            'parameter_text':
                keyword_parameter_text(
                    keyword_line),
            'start_line':
                start_index + 1,
            'end_line':
                end_index,
            'step_context':
                step_for_record,
            'comments':
                '\n'.join(comments),
            'text':
                '\n'.join(block_lines),
        }
        record['sha256'] = (
            sha256_bytes(
                value_bytes(
                    record['text'])))

        records.append(record)

        if keyword_name == 'END STEP':
            current_step = 'MODEL_DATA'

        keyword_index += 1

    return tuple(records)


def keyword_count_map(records):
    counts = {}
    index = 0

    while index < len(records):
        increment_count(
            counts,
            records[index][
                'keyword'])
        index += 1

    return counts


def expected_count_contract(
        actual_counts,
        expected_counts,
        label):

    names = list(
        expected_counts.keys())
    names.sort()
    all_match = True
    index = 0

    print('%s_BEGIN' % label)

    while index < len(names):
        name = names[index]
        expected = expected_counts[
            name]
        actual = actual_counts.get(
            name,
            0)
        match = (
            expected == actual)

        print('KEYWORD_COUNT=%s|'
              'EXPECTED=%d|ACTUAL=%d|MATCH=%s' % (
                  name,
                  expected,
                  actual,
                  yes_no(match),
              ))

        if not match:
            all_match = False

        index += 1

    print('%s_CONTRACT=%s' % (
        label,
        yes_no(all_match),
    ))
    print('%s_END' % label)

    return all_match


def audit_job_direct_source(
        job_key,
        expected_path,
        expected_hash,
        role):

    job_object = mdb.jobs[
        job_key]
    runtime_type = type_name(
        job_object)

    if runtime_type != (
            'JobFromInputFile'):

        raise AuditContractError(
            'EXPECTED_JOBFROMINPUTFILE')

    set_context(
        'READ_JOBFROMINPUTFILE_DIRECT_SOURCE',
        'inputFileName',
        runtime_type,
        T360_ANALYSIS_MODEL_NAME,
        job_key,
        expected_path,
        -1)

    raw_input_name = str(
        job_object.inputFileName)
    path_match = (
        normalize_path(
            raw_input_name) ==
        normalize_path(
            expected_path))
    data = read_binary_file(
        expected_path)
    file_hash = sha256_bytes(
        data)
    hash_match = (
        file_hash ==
        expected_hash)
    text = decode_bytes(
        data)
    header_job, header_model, generated_by = (
        parse_header(
            text))
    header_job_match = (
        header_job ==
        EXPECTED_HEADER_JOB)
    header_model_match = (
        header_model ==
        EXPECTED_HEADER_MODEL)
    contract = (
        path_match and
        hash_match and
        header_job_match and
        header_model_match)

    print('JOB_DIRECT_SOURCE_RECORD_BEGIN')
    print('SOURCE_ROLE=%s' % role)
    print('JOB_KEY=%s' % job_key)
    print('JOB_RUNTIME_TYPE=%s' % (
        type_qualified_name(
            job_object)))
    print('JOB_INPUT_FILE_NAME_RAW=%s' % (
        raw_input_name))
    print('EXPECTED_INPUT_FILE_PATH=%s' % (
        expected_path))
    print('EXACT_INPUT_FILE_PATH_MATCH=%s' % yes_no(
        path_match))
    print('INPUT_FILE_SHA256=%s' % (
        file_hash))
    print('EXPECTED_INPUT_FILE_SHA256=%s' % (
        expected_hash))
    print('INPUT_FILE_SHA256_MATCH=%s' % yes_no(
        hash_match))
    print('HEADER_JOB_NAME=%s' % (
        header_job))
    print('HEADER_JOB_NAME_MATCH=%s' % yes_no(
        header_job_match))
    print('HEADER_MODEL_NAME=%s' % (
        header_model))
    print('HEADER_MODEL_NAME_MATCH=%s' % yes_no(
        header_model_match))
    print('GENERATED_BY=%s' % (
        generated_by))
    print('JOB_STATUS=%s' % (
        str(
            job_object.status)))
    print('JOB_ACTION_ATTEMPTED=NO')
    print('INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('JOB_DIRECT_SOURCE_CONTRACT=%s' % yes_no(
        contract))
    print('JOB_DIRECT_SOURCE_RECORD_END')

    return {
        'data':
            data,
        'text':
            text,
        'hash':
            file_hash,
        'contract':
            contract,
    }


def print_extracted_blocks(
        records,
        source_role):

    print('EXACT_SOURCE_BLOCK_EXTRACTION_BEGIN')
    print('SOURCE_ROLE=%s' % source_role)
    extracted_count = 0
    index = 0

    while index < len(records):
        record = records[index]

        if (
            record['keyword'] in
            EXTRACT_KEYWORDS
        ):

            extracted_count += 1
            set_context(
                'OUTPUT_EXACT_SOURCE_BLOCK',
                record['keyword'],
                'InputKeywordBlock',
                T360_ANALYSIS_MODEL_NAME,
                CANONICAL_JOB_KEY,
                EXPECTED_CANONICAL_PATH,
                record['start_line'])

            print('EXACT_SOURCE_BLOCK_BEGIN')
            print('SOURCE_ROLE=%s' % (
                source_role))
            print('KEYWORD_SEQUENCE_INDEX=%d' % (
                record['index']))
            print('KEYWORD_NAME=%s' % (
                record['keyword']))
            print('KEYWORD_PARAMETER_TEXT=%s' % (
                ascii_safe_text(
                    record[
                        'parameter_text'])))
            print('STEP_CONTEXT=%s' % (
                ascii_safe_text(
                    record[
                        'step_context'])))
            print('START_LINE=%d' % (
                record['start_line']))
            print('END_LINE=%d' % (
                record['end_line']))
            print('BLOCK_SHA256=%s' % (
                record['sha256']))
            print('BLOCK_TEXT_ENCODING='
                  'ASCII_BACKSLASH_ESCAPE')

            if record['comments']:
                print('PRECEDING_COMMENT_TEXT_BEGIN')
                print(
                    ascii_safe_text(
                        record[
                            'comments']))
                print('PRECEDING_COMMENT_TEXT_END')
            else:
                print('PRECEDING_COMMENT_TEXT=NONE')

            print('BLOCK_TEXT_BEGIN')
            print(
                ascii_safe_text(
                    record['text']))
            print('BLOCK_TEXT_END')
            print('EXACT_SOURCE_BLOCK_END')

        index += 1

    print('EXTRACTED_SOURCE_BLOCK_COUNT=%d' % (
        extracted_count))
    print('EXACT_SOURCE_BLOCK_EXTRACTION_COMPLETE=YES')
    print('EXACT_SOURCE_BLOCK_EXTRACTION_END')

    return extracted_count


def targeted_signature_sequence(
        records):

    values = []
    index = 0

    while index < len(records):
        record = records[index]

        if (
            record['keyword'] in
            EXTRACT_KEYWORDS
        ):

            values.append(
                (
                    record['keyword'],
                    record[
                        'parameter_text'],
                    record[
                        'step_context'],
                    record['sha256'],
                ))

        index += 1

    return tuple(values)


def audit_canonical_and_alternate_sources():
    set_context(
        'AUDIT_CANONICAL_AND_ALTERNATE_SOURCES',
        'NONE',
        'InputFile',
        T360_ANALYSIS_MODEL_NAME,
        'NONE',
        'NONE',
        -1)

    print('CANONICAL_AND_ALTERNATE_SOURCE_AUDIT_BEGIN')

    canonical = audit_job_direct_source(
        CANONICAL_JOB_KEY,
        EXPECTED_CANONICAL_PATH,
        EXPECTED_CANONICAL_SHA256,
        'CANONICAL_T360_ANALYSIS_SOURCE')
    alternate = audit_job_direct_source(
        ALTERNATE_JOB_KEY,
        EXPECTED_ALTERNATE_PATH,
        EXPECTED_ALTERNATE_SHA256,
        'ALTERNATE_T120BASE_SOURCE')

    canonical_records = (
        parse_keyword_blocks(
            canonical['text']))
    alternate_records = (
        parse_keyword_blocks(
            alternate['text']))
    canonical_counts = (
        keyword_count_map(
            canonical_records))
    alternate_counts = (
        keyword_count_map(
            alternate_records))

    print('CANONICAL_ALL_KEYWORD_COUNTS=%s' % (
        count_text(
            canonical_counts)))
    print('ALTERNATE_ALL_KEYWORD_COUNTS=%s' % (
        count_text(
            alternate_counts)))

    canonical_required_counts = (
        expected_count_contract(
            canonical_counts,
            EXPECTED_CANONICAL_KEYWORD_COUNTS,
            'CANONICAL_REQUIRED_SOURCE_KEYWORD_COUNT'))
    canonical_architecture_counts = (
        expected_count_contract(
            canonical_counts,
            EXPECTED_CANONICAL_ARCHITECTURE_COUNTS,
            'CANONICAL_ARCHITECTURE_KEYWORD_COUNT'))
    alternate_differential_counts = (
        expected_count_contract(
            alternate_counts,
            EXPECTED_ALTERNATE_DIFFERENTIAL_COUNTS,
            'ALTERNATE_DIFFERENTIAL_KEYWORD_COUNT'))

    canonical_sequence = (
        targeted_signature_sequence(
            canonical_records))
    alternate_sequence = (
        targeted_signature_sequence(
            alternate_records))
    target_sequence_match = (
        canonical_sequence ==
        alternate_sequence)
    hashes_distinct = (
        canonical['hash'] !=
        alternate['hash'])

    print('CANONICAL_ALTERNATE_FILE_HASHES_DISTINCT=%s' % yes_no(
        hashes_distinct))
    print('CANONICAL_ALTERNATE_EXTRACTED_BLOCK_'
          'SEQUENCE_EXACT_MATCH=%s' % yes_no(
              target_sequence_match))
    print('ALTERNATE_T120BASE_IS_CANONICAL_SOURCE=NO')

    extracted_count = print_extracted_blocks(
        canonical_records,
        'CANONICAL_T360_ANALYSIS_SOURCE')

    extraction_complete = (
        extracted_count > 0)
    contract = (
        canonical['contract'] and
        alternate['contract'] and
        canonical_required_counts and
        canonical_architecture_counts and
        alternate_differential_counts and
        hashes_distinct and
        not target_sequence_match and
        extraction_complete)

    print('EXACT_CANONICAL_SOURCE_EXTRACTION_CONTRACT=%s' % yes_no(
        contract))
    print('CANONICAL_AND_ALTERNATE_SOURCE_AUDIT_END')

    return {
        'contract':
            contract,
        'canonical_counts':
            canonical_counts,
        'alternate_counts':
            alternate_counts,
        'extracted_count':
            extracted_count,
    }


def evaluate_contracts(
        inventory_contract,
        source_result):

    required_contract = (
        inventory_contract and
        source_result['contract'])

    print('MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
          'CONTRACT_SUMMARY_BEGIN')
    print('T360_INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        inventory_contract))
    print('EXACT_CANONICAL_SOURCE_EXTRACTION_CONTRACT=%s' % yes_no(
        source_result['contract']))
    print('CANONICAL_SOURCE_ROUTE='
          'JOBFROMINPUTFILE_INPUTFILENAME')
    print('CANONICAL_JOB_KEY=%s' % (
        CANONICAL_JOB_KEY))
    print('CANONICAL_INPUT_FILE_PATH=%s' % (
        EXPECTED_CANONICAL_PATH))
    print('CANONICAL_INPUT_FILE_SHA256=%s' % (
        EXPECTED_CANONICAL_SHA256))
    print('ALTERNATE_T120BASE_CLASSIFICATION='
          'NONCANONICAL_ALTERNATE_SOURCE')
    print('EXTRACTED_SOURCE_BLOCK_COUNT=%d' % (
        source_result[
            'extracted_count']))
    print('MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
          'REQUIRED_CONTRACTS_PASS=%s' % yes_no(
              required_contract))
    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contract))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contract))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('NEXT_STEP='
          'GENERATE_MODULE_6_CONSTRAINT_INTERACTION_'
          'PART_B_PREFLIGHT_AFTER_SOURCE_EXTRACTION_PASS')
    print('MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
          'CONTRACT_SUMMARY_END')

    return required_contract


def print_header():
    print('MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
          'EXTRACTION_AUDIT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
          'LOAD_OUTPUT_CONTRACT')
    print('AUDIT_PART='
          'PART_A_EXACT_T360_EXTERNAL_SOURCE_EXTRACTION')
    print('PREVIOUS_PREFLIGHT_STATE='
          'HYBRID_SOURCE_ROUTE_JOBFROMINPUTFILE_REVISION_2_PASS')
    print('SOURCE_ROLE='
          'CANONICAL_T360_ANALYSIS_JOBFROMINPUTFILE')
    print('CANONICAL_SELECTION_EVIDENCE='
          'EXACT_JOB_KEY_INPUTFILENAME_PATH_SHA256_HEADER')
    print('EXTRACTION_SCOPE='
          'AMPLITUDE_BOUNDARY_DYNAMIC_BULK_VISCOSITY_'
          'FIXED_MASS_SCALING_IMPERFECTION_AND_OUTPUT_BLOCKS')
    print('BLOCK_TEXT_OUTPUT=YES')
    print('BLOCK_TEXT_ENCODING=ASCII_BACKSLASH_ESCAPE')
    print('ALTERNATE_DIFFERENTIAL_AUDIT=YES')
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
    print('MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
          'EXTRACTION_AUDIT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MEMBER_NAME=%s' % (
        CURRENT_MEMBER))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL))
    print('FAILED_JOB_NAME=%s' % (
        CURRENT_JOB))
    print('FAILED_FILE_PATH=%s' % (
        CURRENT_FILE))
    print('FAILED_LINE_NUMBER=%d' % (
        CURRENT_LINE_NUMBER))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = None

    try:
        validate_exact_targets()
        before_snapshot = capture_snapshot()
        inventory_contract = (
            validate_t360_inventory_lock())
        source_result = (
            audit_canonical_and_alternate_sources())
        required_contract = (
            evaluate_contracts(
                inventory_contract,
                source_result))
        after_snapshot = capture_snapshot()
        read_only_pass = (
            compare_snapshots(
                before_snapshot,
                after_snapshot))

        print('READ_ONLY_INVARIANTS_FINAL=%s' % (
            'PASS' if read_only_pass else
            'FAIL'))

        if not read_only_pass:
            print('MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
                  'FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            return

        if not required_contract:
            raise AuditContractError(
                'EXACT_T360_EXTERNAL_SOURCE_'
                'REQUIRED_CONTRACT_FAILED')

        print('MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
              'EXTRACTION_AUDIT_COMPLETED_SUCCESSFULLY')
        print('MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
              'REQUIRED_CONTRACTS_PASS=YES')
        print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
              'GENERATION_AUTHORIZED=YES')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'GENERATION_AUTHORIZED=YES')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
        print('INPUT_FILE_WRITE_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
              'EXTRACTION_AUDIT_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure_context()

        read_only_evaluated = False
        read_only_pass = False

        if before_snapshot is not None:
            after_failure_snapshot = (
                capture_snapshot())
            read_only_pass = (
                compare_snapshots(
                    before_snapshot,
                    after_failure_snapshot))
            read_only_evaluated = True

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE_EVALUATED=%s' % yes_no(
            read_only_evaluated))

        if read_only_evaluated:
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
                'PASS' if read_only_pass else
                'FAIL'))
        else:
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE='
                  'NOT_EVALUATED_BEFORE_INITIAL_SNAPSHOT')

        print('MODULE_6_EXACT_T360_ANALYSIS_EXTERNAL_SOURCE_'
              'FINAL_STATUS=FAILED')
        print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
              'GENERATION_AUTHORIZED=NO')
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

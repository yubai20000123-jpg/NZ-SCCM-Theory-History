# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_NATIVE_EXISTING_INPUT_'
    'SOURCE_AUDIT_REV2.py')
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_M6_NATIVE_EXISTING_INP_R2_'
    'MODELJOB_RUNTIME_READ_ONLY_FINGERPRINT')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

TARGETS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        703,
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        703,
    ),
)

EXPECTED_KEYWORD_COUNTS = {
    'T120_NATIVE': {
        'AMPLITUDE': 1,
        'BUCKLE': 1,
        'CONTACT PAIR': 20,
        'COUPLING': 2,
        'EMBEDDED ELEMENT': 1,
        'FRICTION': 1,
        'SHELL TO SOLID COUPLING': 2,
        'SMOOTH STEP AMPLITUDE': 0,
        'SURFACE BEHAVIOR': 2,
        'SURFACE INTERACTION': 2,
        'TIE': 36,
    },
    'T360_NATIVE': {
        'AMPLITUDE': 1,
        'BUCKLE': 1,
        'CONTACT PAIR': 16,
        'COUPLING': 2,
        'EMBEDDED ELEMENT': 1,
        'FRICTION': 1,
        'SHELL TO SOLID COUPLING': 2,
        'SMOOTH STEP AMPLITUDE': 0,
        'SURFACE BEHAVIOR': 2,
        'SURFACE INTERACTION': 2,
        'TIE': 40,
    },
}

EXPECTED_LOAD_TYPES = {
    'Load-1': 'Gravity',
    'Load-2': 'Concentrated force',
    'Load-3': 'Pressure',
}

EXPECTED_LOAD_KEYWORDS = {
    'Load-1': ('DLOAD',),
    'Load-2': ('CLOAD',),
    'Load-3': ('DLOAD', 'DSLOAD'),
}

DIRECT_MODEL_JOB_RUNTIME_TYPES = (
    'ModelJob',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MODEL = 'NONE'
CURRENT_REPOSITORY = 'NONE'
CURRENT_OBJECT_KEY = 'NONE'
CURRENT_SOURCE_PATH = 'NONE'
CURRENT_SOURCE_INDEX = -1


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
        model_name,
        repository_name,
        object_key,
        source_path,
        source_index):

    global CURRENT_STAGE
    global CURRENT_MODEL
    global CURRENT_REPOSITORY
    global CURRENT_OBJECT_KEY
    global CURRENT_SOURCE_PATH
    global CURRENT_SOURCE_INDEX

    CURRENT_STAGE = stage
    CURRENT_MODEL = model_name
    CURRENT_REPOSITORY = repository_name
    CURRENT_OBJECT_KEY = object_key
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


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            str(value)))


def sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort(
        key=str)
    return tuple(keys)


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
    set_context(
        'READ_EXISTING_INPUT_FILE',
        CURRENT_MODEL,
        'FILESYSTEM',
        os.path.basename(
            path_name),
        path_name,
        -1)

    handle = open(
        path_name,
        'rb')

    try:
        return handle.read()
    finally:
        handle.close()


def decode_source(data):
    try:
        return data.decode(
            'utf-8')
    except UnicodeDecodeError:
        return data.decode(
            'latin-1')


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


def load_state_signature(step_object):
    repository = step_object.loadStates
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


def target_model_signature(model):
    step_keys = sorted_keys(
        model.steps)
    step_records = []
    step_index = 0

    while step_index < len(step_keys):
        step_key = step_keys[
            step_index]
        step_object = model.steps[
            step_key]
        step_records.append(
            (
                str(step_key),
                type_qualified_name(
                    step_object),
                load_state_signature(
                    step_object),
            ))
        step_index += 1

    return (
        repository_signature(
            model.loads),
        tuple(step_records),
        keyword_block_signature(
            model.keywordBlock),
    )


def job_repository_signature():
    keys = sorted_keys(
        mdb.jobs)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        job_object = mdb.jobs[
            key]
        records.append(
            (
                str(key),
                type_qualified_name(
                    job_object),
            ))
        index += 1

    return tuple(records)


def capture_snapshot(
        candidate_paths):

    model_names = list(
        mdb.models.keys())
    model_names.sort()

    job_names = list(
        mdb.jobs.keys())
    job_names.sort()

    target_records = []
    target_index = 0

    while target_index < len(TARGETS):
        model_label = TARGETS[
            target_index][0]
        model_name = TARGETS[
            target_index][1]
        target_records.append(
            (
                model_label,
                model_name,
                target_model_signature(
                    mdb.models[
                        model_name]),
            ))
        target_index += 1

    file_records = []
    path_index = 0

    while path_index < len(
            candidate_paths):

        path_name = candidate_paths[
            path_index]
        exists = os.path.isfile(
            path_name)

        if exists:
            data = read_binary_file(
                path_name)
            file_records.append(
                (
                    normalize_path(
                        path_name),
                    True,
                    len(data),
                    sha256_bytes(
                        data),
                ))
        else:
            file_records.append(
                (
                    normalize_path(
                        path_name),
                    False,
                    0,
                    'NONE',
                ))

        path_index += 1

    return {
        'model_names':
            tuple(model_names),
        'job_names':
            tuple(job_names),
        'job_repository':
            job_repository_signature(),
        'mdb_path':
            str(mdb.pathName),
        'working_directory':
            str(os.getcwd()),
        'target_records':
            tuple(target_records),
        'file_records':
            tuple(file_records),
    }


def compare_snapshots(
        before_snapshot,
        after_snapshot):

    checks = (
        (
            'MODEL_NAMES_UNCHANGED',
            before_snapshot[
                'model_names'] ==
            after_snapshot[
                'model_names'],
        ),
        (
            'JOB_NAMES_UNCHANGED',
            before_snapshot[
                'job_names'] ==
            after_snapshot[
                'job_names'],
        ),
        (
            'JOB_REPOSITORY_UNCHANGED',
            before_snapshot[
                'job_repository'] ==
            after_snapshot[
                'job_repository'],
        ),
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
            'NATIVE_LOAD_STEP_KEYWORDBLOCK_'
            'REPOSITORIES_UNCHANGED',
            before_snapshot[
                'target_records'] ==
            after_snapshot[
                'target_records'],
        ),
        (
            'EXISTING_INPUT_FILES_UNCHANGED',
            before_snapshot[
                'file_records'] ==
            after_snapshot[
                'file_records'],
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

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS'
        if all_pass
        else
        'FAIL'))

    return all_pass


def validate_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('EXACT_TARGET_VALIDATION_BEGIN')

    path_match = (
        normalize_path(
            EXPECTED_CAE_PATH) ==
        normalize_path(
            mdb.pathName))

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))

    if not path_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    target_index = 0

    while target_index < len(TARGETS):
        model_label = TARGETS[
            target_index][0]
        model_name = TARGETS[
            target_index][1]
        expected_blocks = TARGETS[
            target_index][2]
        present = (
            model_name in
            mdb.models.keys())

        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(present),
        ))

        if not present:
            raise AuditContractError(
                'REQUIRED_MODEL_MISSING')

        actual_blocks = len(
            mdb.models[
                model_name].
            keywordBlock.sieBlocks)
        block_match = (
            actual_blocks ==
            expected_blocks)

        print('MODEL_TARGET=%s|'
              'EXPECTED_SIEBLOCK_COUNT=%d|'
              'ACTUAL_SIEBLOCK_COUNT=%d|'
              'MATCH=%s' % (
                  model_label,
                  expected_blocks,
                  actual_blocks,
                  yes_no(
                      block_match),
              ))

        if not block_match:
            raise AuditContractError(
                'SIEBLOCK_COUNT_MISMATCH')

        target_index += 1

    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')


def unique_paths(values):
    mapping = {}
    index = 0

    while index < len(values):
        path_name = os.path.normpath(
            values[index])
        mapping[
            normalize_path(
                path_name)] = path_name
        index += 1

    keys = list(mapping.keys())
    keys.sort()
    result = []
    index = 0

    while index < len(keys):
        result.append(
            mapping[
                keys[index]])
        index += 1

    return tuple(result)


def candidate_paths_for_job(
        job_name,
        scratch_path):

    values = []
    cae_directory = os.path.dirname(
        str(mdb.pathName))
    current_directory = os.getcwd()

    values.append(
        os.path.join(
            cae_directory,
            str(job_name) + '.inp'))
    values.append(
        os.path.join(
            current_directory,
            str(job_name) + '.inp'))

    scratch_text = str(
        scratch_path)

    if (
            scratch_text and
            scratch_text != 'None'):

        values.append(
            os.path.join(
                scratch_text,
                str(job_name) + '.inp'))

    return unique_paths(
        values)


def enumerate_model_bound_jobs():
    print('MODEL_BOUND_JOB_ENUMERATION_BEGIN')

    target_jobs = {}
    target_index = 0

    while target_index < len(TARGETS):
        target_jobs[
            TARGETS[
                target_index][0]] = []
        target_index += 1

    job_keys = sorted_keys(
        mdb.jobs)
    job_index = 0

    while job_index < len(job_keys):
        job_key = job_keys[
            job_index]
        job_object = mdb.jobs[
            job_key]
        runtime_type = type_name(
            job_object)
        direct_contract = (
            runtime_type in
            DIRECT_MODEL_JOB_RUNTIME_TYPES)

        print('JOB_ENUMERATION_RECORD_BEGIN')
        print('JOB_KEY=%s' % (
            job_key))
        print('JOB_RUNTIME_TYPE=%s' % (
            type_qualified_name(
                job_object)))
        print('DIRECT_MODEL_MEMBER_CONTRACT=%s' % yes_no(
            direct_contract))

        if direct_contract:
            set_context(
                'READ_JOB_MODEL_AND_SCRATCH',
                'NONE',
                'jobs',
                str(job_key),
                'NONE',
                job_index)

            model_name = str(
                job_object.model)
            scratch_path = str(
                job_object.scratch)
            print('JOB_MODEL_NAME=%s' % (
                model_name))
            print('JOB_SCRATCH=%s' % (
                scratch_path))

            target_index = 0

            while target_index < len(TARGETS):
                model_label = TARGETS[
                    target_index][0]
                target_model_name = TARGETS[
                    target_index][1]

                if model_name == target_model_name:
                    candidate_paths = (
                        candidate_paths_for_job(
                            str(job_key),
                            scratch_path))
                    target_jobs[
                        model_label].append(
                            {
                                'job_key':
                                    str(job_key),
                                'runtime_type':
                                    runtime_type,
                                'model_name':
                                    model_name,
                                'scratch':
                                    scratch_path,
                                'candidate_paths':
                                    candidate_paths,
                            })
                    print('MATCHED_TARGET_MODEL_LABEL=%s' % (
                        model_label))

                target_index += 1
        else:
            print('JOB_MODEL_NAME=NOT_READ')
            print('JOB_SCRATCH=NOT_READ')
            print('MATCHED_TARGET_MODEL_LABEL=NONE')

        print('JOB_ENUMERATION_RECORD_END')
        job_index += 1

    all_have_jobs = True
    target_index = 0

    while target_index < len(TARGETS):
        model_label = TARGETS[
            target_index][0]
        records = target_jobs[
            model_label]

        print('TARGET_JOB_SUMMARY=%s|'
              'MODEL_BOUND_JOB_COUNT=%d' % (
                  model_label,
                  len(records),
              ))

        if len(records) < 1:
            all_have_jobs = False

        target_index += 1

    print('ALL_NATIVE_TARGETS_HAVE_MODEL_BOUND_JOBS=%s' % yes_no(
        all_have_jobs))
    print('MODEL_BOUND_JOB_ENUMERATION_END')

    return target_jobs


def all_candidate_paths(
        target_jobs):

    values = []
    target_index = 0

    while target_index < len(TARGETS):
        model_label = TARGETS[
            target_index][0]
        records = target_jobs[
            model_label]
        record_index = 0

        while record_index < len(records):
            paths = records[
                record_index][
                    'candidate_paths']
            path_index = 0

            while path_index < len(paths):
                values.append(
                    paths[
                        path_index])
                path_index += 1

            record_index += 1

        target_index += 1

    return unique_paths(
        values)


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


def count_text(counts):
    if not counts:
        return 'NONE'

    keys = list(counts.keys())
    keys.sort()
    result = []
    index = 0

    while index < len(keys):
        result.append(
            '%s=%d' % (
                keys[index],
                counts[
                    keys[index]],
            ))
        index += 1

    return ';'.join(result)


def normalize_space(value):
    return ' '.join(
        str(value).strip().split())


def parse_load_comment(line):
    stripped = line.strip()

    if not stripped.startswith('**'):
        return None

    content = stripped[2:].strip()

    if not content.upper().startswith(
            'NAME:'):
        return None

    type_marker = content.upper().find(
        ' TYPE:')

    if type_marker < 0:
        return None

    name_text = content[
        len('Name:'):type_marker].strip()
    type_text = content[
        type_marker +
        len(' Type:'):].strip()

    return {
        'name':
            name_text,
        'type':
            normalize_space(
                type_text),
    }


def next_keyword_record(
        lines,
        start_index):

    index = start_index

    while index < len(lines):
        stripped = lines[
            index].strip()

        if (
                stripped.startswith('*') and
                not stripped.startswith('**')):

            keyword = keyword_name_from_line(
                stripped)
            data_lines = []
            data_index = index + 1

            while data_index < len(lines):
                data_stripped = lines[
                    data_index].strip()

                if data_stripped.startswith('*'):
                    break

                if data_stripped:
                    data_lines.append(
                        data_stripped)

                data_index += 1

            return {
                'line_number':
                    index + 1,
                'keyword':
                    keyword,
                'header':
                    stripped,
                'data_lines':
                    tuple(data_lines),
            }

        index += 1

    return None


def parse_named_load_records(lines):
    records = {}
    comments = []
    index = 0

    while index < len(lines):
        comment = parse_load_comment(
            lines[index])

        if comment is not None:
            keyword_record = (
                next_keyword_record(
                    lines,
                    index + 1))
            record = {
                'name':
                    comment[
                        'name'],
                'type':
                    comment[
                        'type'],
                'comment_line_number':
                    index + 1,
                'keyword_record':
                    keyword_record,
            }
            comments.append(
                record)

            name_key = comment[
                'name']

            if name_key not in records:
                records[
                    name_key] = []

            records[
                name_key].append(
                    record)

        index += 1

    return records, tuple(comments)


def upper_data_lines(record):
    values = []
    index = 0

    while index < len(
            record[
                'data_lines']):

        values.append(
            record[
                'data_lines'][
                    index].upper())
        index += 1

    return tuple(values)


def gravity_data_match(
        keyword_record):

    if keyword_record is None:
        return False

    if keyword_record[
            'keyword'] != 'DLOAD':
        return False

    values = upper_data_lines(
        keyword_record)
    index = 0

    while index < len(values):
        tokens = [
            item.strip()
            for item in
            values[index].split(',')]

        token_index = 0

        while token_index < len(tokens):
            if tokens[
                    token_index] == 'GRAV':
                return True

            token_index += 1

        index += 1

    return False


def pressure_data_match(
        keyword_record):

    if keyword_record is None:
        return False

    keyword = keyword_record[
        'keyword']

    if keyword not in (
            'DLOAD',
            'DSLOAD'):
        return False

    values = upper_data_lines(
        keyword_record)
    index = 0

    while index < len(values):
        tokens = [
            item.strip()
            for item in
            values[index].split(',')]

        token_index = 0

        while token_index < len(tokens):
            token = tokens[
                token_index]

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


def load_record_contract(
        load_name,
        record):

    expected_type = (
        EXPECTED_LOAD_TYPES[
            load_name])
    expected_keywords = (
        EXPECTED_LOAD_KEYWORDS[
            load_name])
    type_match = (
        record[
            'type'].lower() ==
        expected_type.lower())
    keyword_record = record[
        'keyword_record']
    keyword_present = (
        keyword_record is not None)

    if keyword_present:
        keyword_match = (
            keyword_record[
                'keyword'] in
            expected_keywords)
    else:
        keyword_match = False

    data_match = True

    if load_name == 'Load-1':
        data_match = gravity_data_match(
            keyword_record)
    elif load_name == 'Load-3':
        data_match = pressure_data_match(
            keyword_record)

    return (
        type_match and
        keyword_present and
        keyword_match and
        data_match)


def exact_keyword_count_contract(
        model_label,
        counts):

    expected = EXPECTED_KEYWORD_COUNTS[
        model_label]
    keys = list(
        expected.keys())
    keys.sort()
    all_match = True
    index = 0

    while index < len(keys):
        keyword = keys[
            index]
        expected_count = expected[
            keyword]
        actual_count = counts.get(
            keyword,
            0)
        match = (
            actual_count ==
            expected_count)

        print('FINGERPRINT_KEYWORD_COUNT=%s|'
              'EXPECTED=%d|ACTUAL=%d|MATCH=%s' % (
                  keyword,
                  expected_count,
                  actual_count,
                  yes_no(match),
              ))

        if not match:
            all_match = False

        index += 1

    return all_match


def audit_candidate_file(
        model_label,
        model_name,
        job_key,
        path_name):

    print('EXISTING_INPUT_CANDIDATE_BEGIN')
    print('MODEL_LABEL=%s' % (
        model_label))
    print('MODEL_NAME=%s' % (
        model_name))
    print('JOB_KEY=%s' % (
        job_key))
    print('INPUT_PATH=%s' % (
        path_name))

    exists = os.path.isfile(
        path_name)
    print('INPUT_FILE_PRESENT=%s' % yes_no(
        exists))

    result = {
        'path':
            path_name,
        'present':
            exists,
        'hash':
            'NONE',
        'size':
            0,
        'fingerprint_pass':
            False,
        'load_contract_pass':
            False,
        'overall_pass':
            False,
    }

    if not exists:
        print('EXISTING_INPUT_CANDIDATE_END')
        return result

    set_context(
        'READ_EXISTING_INPUT_CANDIDATE',
        model_name,
        'FILESYSTEM',
        job_key,
        path_name,
        -1)

    data = read_binary_file(
        path_name)
    source_text = decode_source(
        data)
    lines = source_text.splitlines()
    source_hash = sha256_bytes(
        data)
    counts = parse_keyword_counts(
        lines)
    named_loads, all_comments = (
        parse_named_load_records(
            lines))

    result[
        'hash'] = source_hash
    result[
        'size'] = len(data)

    print('INPUT_FILE_SIZE_BYTES=%d' % (
        len(data)))
    print('INPUT_FILE_SHA256=%s' % (
        source_hash))
    print('INPUT_LINE_COUNT=%d' % (
        len(lines)))
    print('ALL_KEYWORD_COUNTS=%s' % (
        count_text(
            counts)))

    fingerprint_pass = (
        exact_keyword_count_contract(
            model_label,
            counts))

    print('NAMED_LOAD_COMMENT_RECORD_COUNT=%d' % (
        len(all_comments)))

    comment_index = 0

    while comment_index < len(
            all_comments):

        comment_record = all_comments[
            comment_index]
        keyword_record = comment_record[
            'keyword_record']

        print('NAMED_LOAD_COMMENT_RECORD_BEGIN')
        print('LOAD_NAME=%s' % (
            comment_record[
                'name']))
        print('LOAD_TYPE_TEXT=%s' % (
            comment_record[
                'type']))
        print('COMMENT_LINE_NUMBER=%d' % (
            comment_record[
                'comment_line_number']))

        if keyword_record is None:
            print('NEXT_KEYWORD=NONE')
            print('NEXT_KEYWORD_LINE_NUMBER=-1')
            print('NEXT_KEYWORD_HEADER=NONE')
            print('NEXT_KEYWORD_DATA_LINES=NONE')
        else:
            print('NEXT_KEYWORD=%s' % (
                keyword_record[
                    'keyword']))
            print('NEXT_KEYWORD_LINE_NUMBER=%d' % (
                keyword_record[
                    'line_number']))
            print('NEXT_KEYWORD_HEADER=%s' % (
                keyword_record[
                    'header']))
            print('NEXT_KEYWORD_DATA_LINES=%s' % (
                ' || '.join(
                    keyword_record[
                        'data_lines'])
                if keyword_record[
                    'data_lines']
                else
                'NONE'))

        print('NAMED_LOAD_COMMENT_RECORD_END')
        comment_index += 1

    load_contract_pass = True
    load_names = list(
        EXPECTED_LOAD_TYPES.keys())
    load_names.sort()
    load_index = 0

    while load_index < len(load_names):
        load_name = load_names[
            load_index]
        candidates = named_loads.get(
            load_name,
            [])
        unique_count = len(
            candidates)
        unique_match = (
            unique_count == 1)

        if unique_match:
            record_pass = (
                load_record_contract(
                    load_name,
                    candidates[0]))
        else:
            record_pass = False

        print('EXPECTED_LOAD_SOURCE_RECORD=%s|'
              'CANDIDATE_COUNT=%d|'
              'UNIQUE=%s|'
              'CONTRACT=%s' % (
                  load_name,
                  unique_count,
                  yes_no(
                      unique_match),
                  yes_no(
                      record_pass),
              ))

        if not record_pass:
            load_contract_pass = False

        load_index += 1

    overall_pass = (
        fingerprint_pass and
        load_contract_pass)

    result[
        'fingerprint_pass'] = (
            fingerprint_pass)
    result[
        'load_contract_pass'] = (
            load_contract_pass)
    result[
        'overall_pass'] = (
            overall_pass)

    print('EXISTING_INPUT_FINGERPRINT_CONTRACT=%s' % yes_no(
        fingerprint_pass))
    print('EXISTING_INPUT_NAMED_LOAD_CONTRACT=%s' % yes_no(
        load_contract_pass))
    print('EXISTING_INPUT_CANDIDATE_CONTRACT=%s' % yes_no(
        overall_pass))
    print('EXISTING_INPUT_CANDIDATE_END')

    return result


def audit_all_candidates(
        target_jobs):

    print('EXISTING_INPUT_SOURCE_AUDIT_BEGIN')

    target_results = {}
    all_targets_unique = True
    target_index = 0

    while target_index < len(TARGETS):
        model_label = TARGETS[
            target_index][0]
        model_name = TARGETS[
            target_index][1]
        jobs = target_jobs[
            model_label]
        results = []
        job_index = 0

        while job_index < len(jobs):
            job_record = jobs[
                job_index]
            paths = job_record[
                'candidate_paths']
            path_index = 0

            while path_index < len(paths):
                results.append(
                    audit_candidate_file(
                        model_label,
                        model_name,
                        job_record[
                            'job_key'],
                        paths[
                            path_index]))
                path_index += 1

            job_index += 1

        passing = []
        result_index = 0

        while result_index < len(results):
            if results[
                    result_index][
                        'overall_pass']:

                passing.append(
                    results[
                        result_index])

            result_index += 1

        distinct_hashes = {}
        pass_index = 0

        while pass_index < len(passing):
            source_hash = passing[
                pass_index][
                    'hash']

            if source_hash not in distinct_hashes:
                distinct_hashes[
                    source_hash] = []

            distinct_hashes[
                source_hash].append(
                    passing[
                        pass_index][
                            'path'])
            pass_index += 1

        hashes = list(
            distinct_hashes.keys())
        hashes.sort()
        unique_hash_contract = (
            len(hashes) == 1)
        selected_path = 'NONE'
        selected_hash = 'NONE'

        if unique_hash_contract:
            selected_hash = hashes[0]
            selected_paths = (
                distinct_hashes[
                    selected_hash])
            selected_paths.sort(
                key=normalize_path)
            selected_path = (
                selected_paths[0])

        print('TARGET_EXISTING_INPUT_SUMMARY_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_BOUND_JOB_COUNT=%d' % (
            len(jobs)))
        print('CANDIDATE_PATH_COUNT=%d' % (
            len(results)))
        print('PRESENT_CANDIDATE_COUNT=%d' % (
            len(
                [record for record in results
                 if record[
                     'present']])))
        print('PASSING_CANDIDATE_COUNT=%d' % (
            len(passing)))
        print('PASSING_DISTINCT_SHA256_COUNT=%d' % (
            len(hashes)))
        print('UNIQUE_PASSING_INPUT_HASH_CONTRACT=%s' % yes_no(
            unique_hash_contract))
        print('SELECTED_CANONICAL_EXISTING_INPUT_PATH=%s' % (
            selected_path))
        print('SELECTED_CANONICAL_EXISTING_INPUT_SHA256=%s' % (
            selected_hash))
        print('TARGET_EXISTING_INPUT_SUMMARY_END')

        target_results[
            model_label] = {
                'model_name':
                    model_name,
                'all_results':
                    tuple(results),
                'passing':
                    tuple(passing),
                'distinct_hashes':
                    tuple(hashes),
                'unique_hash_contract':
                    unique_hash_contract,
                'selected_path':
                    selected_path,
                'selected_hash':
                    selected_hash,
            }

        if not unique_hash_contract:
            all_targets_unique = False

        target_index += 1

    print('ALL_NATIVE_TARGETS_HAVE_UNIQUE_'
          'PASSING_EXISTING_INPUT=%s' % yes_no(
              all_targets_unique))
    print('EXISTING_INPUT_SOURCE_AUDIT_END')

    return target_results, all_targets_unique


def evaluate_contracts(
        target_jobs,
        target_results,
        all_targets_unique):

    all_have_jobs = True
    target_index = 0

    while target_index < len(TARGETS):
        model_label = TARGETS[
            target_index][0]

        if len(
                target_jobs[
                    model_label]) < 1:

            all_have_jobs = False

        target_index += 1

    required_pass = (
        all_have_jobs and
        all_targets_unique)

    print('NATIVE_EXISTING_INPUT_SOURCE_'
          'CONTRACT_SUMMARY_BEGIN')
    print('ALL_NATIVE_TARGETS_HAVE_MODEL_BOUND_JOBS=%s' % yes_no(
        all_have_jobs))
    print('ALL_NATIVE_TARGETS_HAVE_UNIQUE_'
          'PASSING_EXISTING_INPUT=%s' % yes_no(
              all_targets_unique))
    print('NATIVE_EXISTING_INPUT_SOURCE_'
          'REQUIRED_CONTRACTS_PASS=%s' % yes_no(
              required_pass))

    target_index = 0

    while target_index < len(TARGETS):
        model_label = TARGETS[
            target_index][0]
        result = target_results[
            model_label]

        print('CANONICAL_NATIVE_SOURCE=%s|PATH=%s|'
              'SHA256=%s' % (
                  model_label,
                  result[
                      'selected_path'],
                  result[
                      'selected_hash'],
              ))
        target_index += 1

    if required_pass:
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=YES')
        print('NEXT_STEP=GENERATE_LOAD_OUTPUT_SOURCE_'
              'CLOSURE_REVISION_2_WITH_NATIVE_'
              'EXTERNAL_INPUT_ROUTES')
    else:
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('NEXT_STEP=STOP_AND_REVIEW_NATIVE_'
              'EXISTING_INPUT_SOURCE_GAP')

    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('NATIVE_EXISTING_INPUT_SOURCE_'
          'CONTRACT_SUMMARY_END')

    return required_pass


def print_header():
    print('MODULE_6_NATIVE_EXISTING_INPUT_SOURCE_AUDIT_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('PREVIOUS_AUDIT_STATE='
          'NATIVE_EXISTING_INPUT_SOURCE_REVISION_1_'
          'SAFE_FAIL_MODELJOB_RUNTIME_TYPE_EXCLUDED')
    print('REVISION_2_CORRECTION_1='
          'MODELJOB_RUNTIME_TYPE_ACCEPTED_FOR_'
          'DIRECT_MODEL_AND_SCRATCH_MEMBER_READS')
    print('REVISION_2_CORRECTION_2='
          'JOBFROMINPUTFILE_REMAINS_EXCLUDED_FROM_'
          'MODEL_MEMBER_ACCESS')
    print('REVISION_2_CORRECTION_3='
          'FAILURE_CONTEXT_UPDATED_BEFORE_'
          'REQUIRED_CONTRACT_RAISE')
    print('PROVEN_KEYWORDBLOCK_STATE='
          'LOAD_REPOSITORY_HAS_GRAVITY_CLOAD_PRESSURE_'
          'BUT_UNSYNCED_SIEBLOCKS_HAVE_CLOAD_ONLY')
    print('AUDIT_SCOPE='
          'MODEL_BOUND_JOB_ENUMERATION;'
          'EXISTING_INP_PATH_DISCOVERY;'
          'READ_ONLY_SHA256;'
          'MODEL_FINGERPRINT;'
          'NAMED_LOAD_SOURCE_CLOSURE')
    print('MODEL_JOB_DIRECT_MEMBER_ROUTE='
          'ModelJob.model;Job.scratch')
    print('MODEL_JOB_RUNTIME_TYPE_ALLOWLIST=ModelJob')
    print('JOBFROMINPUTFILE_MODEL_MEMBER_ACCESS_'
          'ATTEMPTED=NO')
    print('JOB_WRITE_INPUT_ATTEMPTED=NO')
    print('INPUT_FILE_READ_ATTEMPTED=YES')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('LOAD_NUMERIC_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('LOAD_MODIFICATION_ATTEMPTED=NO')
    print('STEP_MODIFICATION_ATTEMPTED=NO')
    print('INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_SUBMIT_ATTEMPTED=NO')
    print('READ_ONLY_AUDIT=YES')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_failure_context():
    print('MODULE_6_NATIVE_EXISTING_INPUT_SOURCE_AUDIT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL))
    print('FAILED_REPOSITORY_NAME=%s' % (
        CURRENT_REPOSITORY))
    print('FAILED_OBJECT_KEY=%s' % (
        CURRENT_OBJECT_KEY))
    print('FAILED_SOURCE_PATH=%s' % (
        CURRENT_SOURCE_PATH))
    print('FAILED_SOURCE_INDEX=%d' % (
        CURRENT_SOURCE_INDEX))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    before_snapshot = None
    candidate_paths = ()

    print_header()

    try:
        validate_targets()
        target_jobs = (
            enumerate_model_bound_jobs())
        candidate_paths = (
            all_candidate_paths(
                target_jobs))
        before_snapshot = (
            capture_snapshot(
                candidate_paths))
        target_results, all_targets_unique = (
            audit_all_candidates(
                target_jobs))
        required_pass = (
            evaluate_contracts(
                target_jobs,
                target_results,
                all_targets_unique))
        after_snapshot = (
            capture_snapshot(
                candidate_paths))
        read_only_pass = (
            compare_snapshots(
                before_snapshot,
                after_snapshot))

        if not read_only_pass:
            print('MODULE_6_NATIVE_EXISTING_INPUT_'
                  'SOURCE_FINAL_STATUS='
                  'SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not required_pass:
            set_context(
                'EVALUATE_NATIVE_EXISTING_INPUT_'
                'SOURCE_REQUIRED_CONTRACTS',
                'NONE',
                'jobs;filesystem',
                'REQUIRED_CONTRACTS',
                'NONE',
                -1)
            raise AuditContractError(
                'NATIVE_EXISTING_INPUT_SOURCE_'
                'REQUIRED_CONTRACTS_NOT_CLOSED')

        print('READ_ONLY_INVARIANTS_FINAL=PASS')
        print('MODULE_6_NATIVE_EXISTING_INPUT_'
              'SOURCE_AUDIT_COMPLETED_SUCCESSFULLY')
        print('NATIVE_EXISTING_INPUT_SOURCE_'
              'REQUIRED_CONTRACTS_PASS=YES')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=YES')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_'
              'AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('MODULE_6_NATIVE_EXISTING_INPUT_SOURCE_AUDIT_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure_context()

        if before_snapshot is None:
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE_'
                  'EVALUATED=NO')
            read_only_pass = False
        else:
            after_snapshot = (
                capture_snapshot(
                    candidate_paths))
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE_'
                  'EVALUATED=YES')
            read_only_pass = (
                compare_snapshots(
                    before_snapshot,
                    after_snapshot))

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS'
            if read_only_pass
            else
            'FAIL'))
        print('MODULE_6_NATIVE_EXISTING_INPUT_'
              'SOURCE_FINAL_STATUS=FAILED')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_'
              'AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
        print('INPUT_FILE_WRITE_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')


main()

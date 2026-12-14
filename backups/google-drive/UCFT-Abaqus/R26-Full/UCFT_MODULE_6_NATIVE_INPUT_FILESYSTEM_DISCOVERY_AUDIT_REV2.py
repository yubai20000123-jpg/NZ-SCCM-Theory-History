# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_NATIVE_INPUT_'
    'FILESYSTEM_DISCOVERY_AUDIT_REV2.py')
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_M6_NATIVE_INP_FS_DISCOVERY_R2_'
    'UNICODE_SAFE_LOCALIZED_COMMENT')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

MAX_DISCOVERY_DEPTH = 2
MAX_INPUT_FILE_SIZE_BYTES = 536870912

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

MODEL_JOB_RUNTIME_TYPES = (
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
    keys = list(repository.keys())
    keys.sort(
        key=str)
    return tuple(keys)


def unique_paths(values):
    mapping = {}
    index = 0

    while index < len(values):
        value = text_value(
            values[index])

        if value:
            path_name = os.path.normpath(
                value)
            mapping[
                normalize_path(
                    path_name)] = path_name

        index += 1

    keys = list(
        mapping.keys())
    keys.sort()
    result = []
    index = 0

    while index < len(keys):
        result.append(
            mapping[
                keys[index]])
        index += 1

    return tuple(result)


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


def decode_source(data):
    try:
        return data.decode(
            'utf-8')
    except UnicodeDecodeError:
        return data.decode(
            'latin-1')


def repository_signature(repository):
    keys = sorted_keys(
        repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        records.append(
            (
                str(key),
                type_qualified_name(
                    repository[
                        key]),
            ))
        index += 1

    return tuple(records)


def load_state_signature(step_object):
    repository = step_object.loadStates
    keys = sorted_keys(
        repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        records.append(
            (
                str(key),
                type_qualified_name(
                    repository[
                        key]),
            ))
        index += 1

    return tuple(records)


def keyword_block_signature(keyword_block):
    blocks = keyword_block.sieBlocks
    block_hashes = []
    index = 0

    while index < len(blocks):
        block_hashes.append(
            sha256_bytes(
                value_bytes(
                    blocks[
                        index])))
        index += 1

    return (
        str(keyword_block.edited),
        str(keyword_block.lastSynchCount),
        len(blocks),
        tuple(block_hashes),
    )


def target_model_signature(model):
    step_keys = sorted_keys(
        model.steps)
    step_records = []
    index = 0

    while index < len(step_keys):
        step_key = step_keys[
            index]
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
        index += 1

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
        records.append(
            (
                str(key),
                type_qualified_name(
                    mdb.jobs[
                        key]),
            ))
        index += 1

    return tuple(records)


def file_signature(path_name):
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


def capture_snapshot(candidate_paths):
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

        file_records.append(
            file_signature(
                candidate_paths[
                    path_index]))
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
            'DISCOVERED_INPUT_FILES_UNCHANGED',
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


def discovery_roots():
    set_context(
        'DISCOVER_INPUT_SEARCH_ROOTS',
        'NONE',
        'jobs;filesystem',
        'ROOTS',
        'NONE',
        -1)

    values = []
    cae_directory = os.path.dirname(
        str(mdb.pathName))
    values.append(
        cae_directory)
    values.append(
        os.getcwd())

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
            MODEL_JOB_RUNTIME_TYPES)

        print('DISCOVERY_JOB_ROOT_RECORD_BEGIN')
        print('JOB_KEY=%s' % (
            job_key))
        print('JOB_RUNTIME_TYPE=%s' % (
            type_qualified_name(
                job_object)))
        print('SCRATCH_MEMBER_READ_CONTRACT=%s' % yes_no(
            direct_contract))

        if direct_contract:
            scratch_path = str(
                job_object.scratch)
            print('JOB_SCRATCH=%s' % (
                scratch_path))

            if (
                    scratch_path and
                    scratch_path != 'None'):

                values.append(
                    scratch_path)
        else:
            print('JOB_SCRATCH=NOT_READ')

        print('DISCOVERY_JOB_ROOT_RECORD_END')
        job_index += 1

    roots = unique_paths(
        values)

    print('DISCOVERY_ROOT_SUMMARY_BEGIN')
    print('DISCOVERY_ROOT_COUNT=%d' % (
        len(roots)))

    root_index = 0

    while root_index < len(roots):
        path_name = roots[
            root_index]
        print('DISCOVERY_ROOT=%d|PATH=%s|'
              'DIRECTORY_PRESENT=%s' % (
                  root_index,
                  path_name,
                  yes_no(
                      os.path.isdir(
                          path_name)),
              ))
        root_index += 1

    print('DISCOVERY_ROOT_SUMMARY_END')

    return roots


def relative_depth(
        root_path,
        current_path):

    root_value = os.path.abspath(
        root_path)
    current_value = os.path.abspath(
        current_path)

    if normalize_path(
            root_value) == normalize_path(
                current_value):

        return 0

    relative = os.path.relpath(
        current_value,
        root_value)

    if relative == '.':
        return 0

    parts = [
        item
        for item in
        relative.split(
            os.sep)
        if item and item != '.'
    ]

    return len(parts)


def discover_input_files(roots):
    set_context(
        'DISCOVER_EXISTING_INPUT_FILES',
        'NONE',
        'FILESYSTEM',
        '*.inp',
        'NONE',
        -1)

    candidates = []
    root_index = 0

    print('INPUT_FILESYSTEM_DISCOVERY_BEGIN')
    print('MAX_DISCOVERY_DEPTH=%d' % (
        MAX_DISCOVERY_DEPTH))

    while root_index < len(roots):
        root_path = roots[
            root_index]
        print('INPUT_DISCOVERY_ROOT_BEGIN')
        print('ROOT_INDEX=%d' % (
            root_index))
        print('ROOT_PATH=%s' % (
            root_path))

        if not os.path.isdir(
                root_path):

            print('ROOT_DIRECTORY_PRESENT=NO')
            print('ROOT_DISCOVERED_INP_COUNT=0')
            print('INPUT_DISCOVERY_ROOT_END')
            root_index += 1
            continue

        print('ROOT_DIRECTORY_PRESENT=YES')
        root_candidates = []

        for current_path, directory_names, file_names in os.walk(
                root_path):

            depth = relative_depth(
                root_path,
                current_path)

            if depth >= MAX_DISCOVERY_DEPTH:
                directory_names[:] = []

            directory_names.sort()
            file_names.sort()

            file_index = 0

            while file_index < len(file_names):
                file_name = file_names[
                    file_index]

                if file_name.lower().endswith(
                        '.inp'):

                    full_path = os.path.join(
                        current_path,
                        file_name)
                    root_candidates.append(
                        full_path)

                file_index += 1

        root_candidates = list(
            unique_paths(
                root_candidates))
        root_candidates.sort(
            key=normalize_path)

        print('ROOT_DISCOVERED_INP_COUNT=%d' % (
            len(root_candidates)))

        candidate_index = 0

        while candidate_index < len(
                root_candidates):

            print('ROOT_DISCOVERED_INP=%d|PATH=%s' % (
                candidate_index,
                root_candidates[
                    candidate_index],
            ))
            candidates.append(
                root_candidates[
                    candidate_index])
            candidate_index += 1

        print('INPUT_DISCOVERY_ROOT_END')
        root_index += 1

    candidates = list(
        unique_paths(
            candidates))
    candidates.sort(
        key=normalize_path)

    print('DISCOVERED_UNIQUE_INP_COUNT=%d' % (
        len(candidates)))
    print('INPUT_FILESYSTEM_DISCOVERY_END')

    return tuple(candidates)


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


def normalize_space(value):
    return TEXT_TYPE(' ').join(
        text_value(
            value).strip().split())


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
    all_comments = []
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
            all_comments.append(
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

    return records, tuple(
        all_comments)


def upper_data_lines(keyword_record):
    values = []
    index = 0

    while index < len(
            keyword_record[
                'data_lines']):

        values.append(
            keyword_record[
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

    if keyword_record[
            'keyword'] not in (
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


def load_record_contract_details(
        load_name,
        record):

    expected_type = EXPECTED_LOAD_TYPES[
        load_name]
    expected_keywords = (
        EXPECTED_LOAD_KEYWORDS[
            load_name])
    source_type = normalize_space(
        record[
            'type'])
    type_present = bool(
        source_type)
    type_english_match = (
        source_type.lower() ==
        expected_type.lower())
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
            expected_keywords)
    else:
        source_keyword = 'NONE'
        keyword_match = False

    data_match = True

    if load_name == 'Load-1':
        data_match = gravity_data_match(
            keyword_record)
    elif load_name == 'Load-3':
        data_match = pressure_data_match(
            keyword_record)

    hard_contract = (
        type_present and
        keyword_present and
        keyword_match and
        data_match)

    return {
        'source_type_ascii_safe':
            ascii_safe_text(
                source_type),
        'type_present':
            type_present,
        'type_english_match':
            type_english_match,
        'source_keyword':
            source_keyword,
        'keyword_present':
            keyword_present,
        'keyword_match':
            keyword_match,
        'data_match':
            data_match,
        'hard_contract':
            hard_contract,
    }


def keyword_fingerprint_contract(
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

        if not match:
            all_match = False

        index += 1

    return all_match


def named_load_contract(
        named_loads):

    load_names = list(
        EXPECTED_LOAD_TYPES.keys())
    load_names.sort()
    all_pass = True
    results = []
    index = 0

    while index < len(load_names):
        load_name = load_names[
            index]
        candidates = named_loads.get(
            load_name,
            [])
        unique_count = len(
            candidates)
        unique_match = (
            unique_count == 1)

        if unique_match:
            details = (
                load_record_contract_details(
                    load_name,
                    candidates[0]))
            record_pass = details[
                'hard_contract']
        else:
            details = {
                'source_type_ascii_safe':
                    'NONE',
                'type_present':
                    False,
                'type_english_match':
                    False,
                'source_keyword':
                    'NONE',
                'keyword_present':
                    False,
                'keyword_match':
                    False,
                'data_match':
                    False,
                'hard_contract':
                    False,
            }
            record_pass = False

        results.append(
            {
                'load_name':
                    load_name,
                'candidate_count':
                    unique_count,
                'unique':
                    unique_match,
                'details':
                    details,
                'contract':
                    record_pass,
            })

        if not record_pass:
            all_pass = False

        index += 1

    return all_pass, tuple(
        results)


def audit_candidate(
        path_name,
        candidate_index):

    set_context(
        'AUDIT_DISCOVERED_INPUT_FILE',
        'NONE',
        'FILESYSTEM',
        os.path.basename(
            path_name),
        path_name,
        candidate_index)

    print('DISCOVERED_INPUT_AUDIT_BEGIN')
    print('CANDIDATE_INDEX=%d' % (
        candidate_index))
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
        'size':
            0,
        'hash':
            'NONE',
        'target_results':
            {},
    }

    if not exists:
        print('DISCOVERED_INPUT_AUDIT_END')
        return result

    file_size = os.path.getsize(
        path_name)
    print('INPUT_FILE_SIZE_BYTES=%d' % (
        file_size))

    if file_size > MAX_INPUT_FILE_SIZE_BYTES:
        print('INPUT_FILE_SIZE_WITHIN_LIMIT=NO')
        print('INPUT_FILE_READ=NO')
        print('DISCOVERED_INPUT_AUDIT_END')
        return result

    print('INPUT_FILE_SIZE_WITHIN_LIMIT=YES')
    data = read_binary_file(
        path_name)
    source_hash = sha256_bytes(
        data)
    source_text = decode_source(
        data)
    lines = source_text.splitlines()
    counts = parse_keyword_counts(
        lines)
    named_loads, all_comments = (
        parse_named_load_records(
            lines))
    load_pass, load_results = (
        named_load_contract(
            named_loads))

    result[
        'size'] = len(data)
    result[
        'hash'] = source_hash

    print('INPUT_FILE_READ=YES')
    print('INPUT_FILE_SHA256=%s' % (
        source_hash))
    print('INPUT_LINE_COUNT=%d' % (
        len(lines)))
    print('NAMED_LOAD_COMMENT_RECORD_COUNT=%d' % (
        len(all_comments)))

    load_index = 0

    while load_index < len(
            load_results):

        record = load_results[
            load_index]
        details = record[
            'details']
        print('EXPECTED_LOAD_SOURCE_RECORD_BEGIN')
        print('LOAD_NAME=%s' % (
            record[
                'load_name']))
        print('CANDIDATE_COUNT=%d' % (
            record[
                'candidate_count']))
        print('UNIQUE=%s' % yes_no(
            record[
                'unique']))
        print('SOURCE_TYPE_TEXT_ASCII_SAFE=%s' % (
            details[
                'source_type_ascii_safe']))
        print('SOURCE_TYPE_TEXT_PRESENT=%s' % yes_no(
            details[
                'type_present']))
        print('SOURCE_TYPE_ENGLISH_MATCH=%s' % yes_no(
            details[
                'type_english_match']))
        print('SOURCE_TYPE_ENGLISH_MATCH_REQUIRED=NO')
        print('SOURCE_KEYWORD=%s' % (
            details[
                'source_keyword']))
        print('SOURCE_KEYWORD_PRESENT=%s' % yes_no(
            details[
                'keyword_present']))
        print('SOURCE_KEYWORD_MATCH=%s' % yes_no(
            details[
                'keyword_match']))
        print('SOURCE_DATA_SEMANTIC_MATCH=%s' % yes_no(
            details[
                'data_match']))
        print('LOAD_SOURCE_HARD_CONTRACT=%s' % yes_no(
            record[
                'contract']))
        print('EXPECTED_LOAD_SOURCE_RECORD_END')
        load_index += 1

    target_index = 0

    while target_index < len(TARGETS):
        model_label = TARGETS[
            target_index][0]
        fingerprint_pass = (
            keyword_fingerprint_contract(
                model_label,
                counts))
        full_pass = (
            fingerprint_pass and
            load_pass)

        result[
            'target_results'][
                model_label] = {
                    'fingerprint_pass':
                        fingerprint_pass,
                    'load_pass':
                        load_pass,
                    'full_pass':
                        full_pass,
                }

        print('TARGET_CANDIDATE_RESULT=%s|'
              'STRUCTURAL_FINGERPRINT=%s|'
              'NAMED_LOAD_CLOSURE=%s|'
              'FULL_CONTRACT=%s' % (
                  model_label,
                  yes_no(
                      fingerprint_pass),
                  yes_no(
                      load_pass),
                  yes_no(
                      full_pass),
              ))
        target_index += 1

    print('DISCOVERED_INPUT_AUDIT_END')

    return result


def audit_discovered_inputs(
        candidate_paths):

    results = []
    index = 0

    print('DISCOVERED_INPUT_BATCH_AUDIT_BEGIN')

    while index < len(
            candidate_paths):

        results.append(
            audit_candidate(
                candidate_paths[
                    index],
                index))
        index += 1

    print('DISCOVERED_INPUT_BATCH_AUDIT_END')

    return tuple(results)


def evaluate_target_results(
        audit_results):

    target_summary = {}
    all_targets_unique = True
    target_index = 0

    print('NATIVE_INPUT_FILESYSTEM_CONTRACT_BEGIN')

    while target_index < len(TARGETS):
        model_label = TARGETS[
            target_index][0]
        structural_matches = []
        full_matches = []
        result_index = 0

        while result_index < len(
                audit_results):

            result = audit_results[
                result_index]
            target_result = (
                result[
                    'target_results'].get(
                        model_label))

            if target_result is not None:
                if target_result[
                        'fingerprint_pass']:

                    structural_matches.append(
                        result)

                if target_result[
                        'full_pass']:

                    full_matches.append(
                        result)

            result_index += 1

        structural_hashes = {}
        match_index = 0

        while match_index < len(
                structural_matches):

            source_hash = (
                structural_matches[
                    match_index][
                        'hash'])

            if source_hash not in structural_hashes:
                structural_hashes[
                    source_hash] = []

            structural_hashes[
                source_hash].append(
                    structural_matches[
                        match_index][
                            'path'])
            match_index += 1

        full_hashes = {}
        match_index = 0

        while match_index < len(
                full_matches):

            source_hash = (
                full_matches[
                    match_index][
                        'hash'])

            if source_hash not in full_hashes:
                full_hashes[
                    source_hash] = []

            full_hashes[
                source_hash].append(
                    full_matches[
                        match_index][
                            'path'])
            match_index += 1

        full_hash_keys = list(
            full_hashes.keys())
        full_hash_keys.sort()
        unique_full_contract = (
            len(full_hash_keys) == 1)
        selected_path = 'NONE'
        selected_hash = 'NONE'

        if unique_full_contract:
            selected_hash = (
                full_hash_keys[0])
            selected_paths = full_hashes[
                selected_hash]
            selected_paths.sort(
                key=normalize_path)
            selected_path = (
                selected_paths[0])

        print('TARGET_FILESYSTEM_SOURCE_SUMMARY_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('STRUCTURAL_MATCH_FILE_COUNT=%d' % (
            len(structural_matches)))
        print('STRUCTURAL_MATCH_DISTINCT_SHA256_COUNT=%d' % (
            len(structural_hashes)))
        print('FULL_MATCH_FILE_COUNT=%d' % (
            len(full_matches)))
        print('FULL_MATCH_DISTINCT_SHA256_COUNT=%d' % (
            len(full_hash_keys)))
        print('UNIQUE_FULL_MATCH_CONTRACT=%s' % yes_no(
            unique_full_contract))
        print('SELECTED_CANONICAL_EXISTING_INPUT_PATH=%s' % (
            selected_path))
        print('SELECTED_CANONICAL_EXISTING_INPUT_SHA256=%s' % (
            selected_hash))
        print('TARGET_FILESYSTEM_SOURCE_SUMMARY_END')

        target_summary[
            model_label] = {
                'structural_match_count':
                    len(structural_matches),
                'full_match_count':
                    len(full_matches),
                'full_hash_count':
                    len(full_hash_keys),
                'unique_full_contract':
                    unique_full_contract,
                'selected_path':
                    selected_path,
                'selected_hash':
                    selected_hash,
            }

        if not unique_full_contract:
            all_targets_unique = False

        target_index += 1

    print('ALL_NATIVE_TARGETS_HAVE_UNIQUE_'
          'FULL_EXISTING_INPUT=%s' % yes_no(
              all_targets_unique))

    target_index = 0

    while target_index < len(TARGETS):
        model_label = TARGETS[
            target_index][0]
        summary = target_summary[
            model_label]
        print('CANONICAL_NATIVE_SOURCE=%s|PATH=%s|'
              'SHA256=%s' % (
                  model_label,
                  summary[
                      'selected_path'],
                  summary[
                      'selected_hash'],
              ))
        target_index += 1

    if all_targets_unique:
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=YES')
        print('NEXT_STEP=GENERATE_LOAD_OUTPUT_SOURCE_'
              'CLOSURE_REVISION_2_WITH_NATIVE_'
              'EXTERNAL_INPUT_ROUTES')
    else:
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('NEXT_STEP=STOP_AND_CLASSIFY_NATIVE_'
              'INPUT_SOURCE_AVAILABILITY')

    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('NATIVE_INPUT_FILESYSTEM_CONTRACT_END')

    return target_summary, all_targets_unique


def print_header():
    print('MODULE_6_NATIVE_INPUT_FILESYSTEM_'
          'DISCOVERY_AUDIT_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('PREVIOUS_AUDIT_STATE='
          'NATIVE_INPUT_FILESYSTEM_DISCOVERY_REVISION_1_'
          'SAFE_FAIL_PYTHON2_UNICODE_ASCII_CONVERSION')
    print('REVISION_2_CORRECTION_1='
          'UNICODE_SAFE_SOURCE_COMMENT_NORMALIZATION')
    print('REVISION_2_CORRECTION_2='
          'LOCALIZED_TYPE_TEXT_REPORTED_AS_ASCII_SAFE_'
          'DIAGNOSTIC')
    print('REVISION_2_CORRECTION_3='
          'TYPE_ENGLISH_MATCH_NOT_REQUIRED_WHEN_NAME_'
          'KEYWORD_AND_DATA_SEMANTICS_CLOSE')
    print('PROVEN_JOB_ARCHITECTURE='
          'NO_MDB_JOB_IS_BOUND_TO_T120_NATIVE_OR_'
          'T360_NATIVE')
    print('AUDIT_SCOPE='
          'BOUNDED_DIRECTORY_DISCOVERY;'
          'EXISTING_INP_SHA256;'
          'NATIVE_STRUCTURAL_FINGERPRINT;'
          'NAMED_LOAD_SOURCE_CLOSURE')
    print('DISCOVERY_ROOT_ROUTE='
          'CAE_DIRECTORY;CURRENT_WORKING_DIRECTORY;'
          'MODELJOB_SCRATCH_DIRECTORIES')
    print('LOCALIZED_LOAD_TYPE_COMMENT_ROUTE='
          'NONEMPTY_TYPE_TEXT_FINDING_PLUS_'
          'KEYWORD_DATA_HARD_CONTRACT')
    print('SOURCE_TYPE_ENGLISH_MATCH_REQUIRED=NO')
    print('MAX_DISCOVERY_DEPTH=%d' % (
        MAX_DISCOVERY_DEPTH))
    print('MAX_INPUT_FILE_SIZE_BYTES=%d' % (
        MAX_INPUT_FILE_SIZE_BYTES))
    print('JOB_WRITE_INPUT_ATTEMPTED=NO')
    print('INPUT_FILE_READ_ATTEMPTED=YES')
    print('INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('LOAD_NUMERIC_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('LOAD_MODIFICATION_ATTEMPTED=NO')
    print('STEP_MODIFICATION_ATTEMPTED=NO')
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
    print('MODULE_6_NATIVE_INPUT_FILESYSTEM_'
          'DISCOVERY_AUDIT_FAILED')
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
        roots = discovery_roots()
        candidate_paths = (
            discover_input_files(
                roots))
        before_snapshot = (
            capture_snapshot(
                candidate_paths))
        audit_results = (
            audit_discovered_inputs(
                candidate_paths))
        target_summary, required_pass = (
            evaluate_target_results(
                audit_results))
        after_snapshot = (
            capture_snapshot(
                candidate_paths))
        read_only_pass = (
            compare_snapshots(
                before_snapshot,
                after_snapshot))

        if not read_only_pass:
            print('MODULE_6_NATIVE_INPUT_FILESYSTEM_'
                  'DISCOVERY_FINAL_STATUS='
                  'SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not required_pass:
            set_context(
                'EVALUATE_NATIVE_INPUT_FILESYSTEM_'
                'REQUIRED_CONTRACTS',
                'NONE',
                'filesystem',
                'REQUIRED_CONTRACTS',
                'NONE',
                -1)
            raise AuditContractError(
                'NATIVE_INPUT_FILESYSTEM_REQUIRED_'
                'CONTRACTS_NOT_CLOSED')

        print('READ_ONLY_INVARIANTS_FINAL=PASS')
        print('MODULE_6_NATIVE_INPUT_FILESYSTEM_'
              'DISCOVERY_AUDIT_COMPLETED_SUCCESSFULLY')
        print('NATIVE_INPUT_FILESYSTEM_REQUIRED_'
              'CONTRACTS_PASS=YES')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=YES')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_'
              'AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('MODULE_6_NATIVE_INPUT_FILESYSTEM_'
              'DISCOVERY_AUDIT_END')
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
        print('MODULE_6_NATIVE_INPUT_FILESYSTEM_'
              'DISCOVERY_FINAL_STATUS=FAILED')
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

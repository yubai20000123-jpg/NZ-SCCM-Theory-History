# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
    'PREFLIGHT_PROBE.py')
SCRIPT_REVISION = 1

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

MODEL_TARGETS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        6,
        3,
        1,
        3,
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        6,
        3,
        1,
        3,
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        10,
        0,
        1,
        3,
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        84,
        0,
        3,
        3,
    ),
)

MODEL_REPOSITORY_NAMES = (
    'boundaryConditions',
    'loads',
    'steps',
    'fieldOutputRequests',
    'historyOutputRequests',
)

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
CURRENT_JOB_NAME = 'NONE'
CURRENT_FILE_PATH = 'NONE'


class AuditContractError(Exception):
    pass


def set_context(
        stage,
        member_name,
        object_type,
        model_name,
        job_name,
        file_path):

    global CURRENT_STAGE
    global CURRENT_MEMBER_NAME
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_JOB_NAME
    global CURRENT_FILE_PATH

    CURRENT_STAGE = stage
    CURRENT_MEMBER_NAME = member_name
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_JOB_NAME = job_name
    CURRENT_FILE_PATH = file_path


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


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            str(value)))






def sha256_bytes(value):
    return hashlib.sha256(
        value).hexdigest()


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


def decode_input_bytes(data):
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        return data.decode(
            'latin-1')


def file_signature(file_path):
    data = read_binary_file(
        file_path)

    return (
        os.path.getsize(
            file_path),
        os.path.getmtime(
            file_path),
        sha256_bytes(
            data),
    )


def capture_model_repository_snapshot(
        model):

    records = []
    index = 0

    while index < len(
            MODEL_REPOSITORY_NAMES):

        repository_name = (
            MODEL_REPOSITORY_NAMES[
                index])
        records.append(
            (
                repository_name,
                repository_signature(
                    model_repository(
                        model,
                        repository_name)),
            ))
        index += 1

    return tuple(records)


def capture_job_repository_snapshot():
    return repository_signature(
        mdb.jobs)


def capture_snapshot(
        external_input_paths):

    model_names = list(
        mdb.models.keys())
    model_names.sort()

    job_names = list(
        mdb.jobs.keys())
    job_names.sort()

    model_records = []
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        model_records.append(
            (
                model_label,
                model_name,
                capture_model_repository_snapshot(
                    mdb.models[
                        model_name]),
            ))
        target_index += 1

    file_records = []
    file_index = 0

    while file_index < len(
            external_input_paths):

        file_path = (
            external_input_paths[
                file_index])
        file_records.append(
            (
                normalize_path(
                    file_path),
                file_signature(
                    file_path),
            ))
        file_index += 1

    return {
        'model_names':
            tuple(model_names),
        'job_names':
            tuple(job_names),
        'job_repository':
            capture_job_repository_snapshot(),
        'mdb_path':
            str(mdb.pathName),
        'working_directory':
            str(os.getcwd()),
        'model_records':
            tuple(model_records),
        'external_input_files':
            tuple(file_records),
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
    job_repository_match = (
        before_snapshot[
            'job_repository'] ==
        after_snapshot[
            'job_repository'])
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
    external_files_match = (
        before_snapshot[
            'external_input_files'] ==
        after_snapshot[
            'external_input_files'])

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
    print('AUDITED_MODEL_REPOSITORIES_UNCHANGED=%s' % yes_no(
        model_records_match))
    print('AUDITED_EXTERNAL_INPUT_FILES_UNCHANGED=%s' % yes_no(
        external_files_match))

    read_only_pass = (
        model_names_match and
        job_names_match and
        job_repository_match and
        mdb_path_match and
        working_directory_match and
        model_records_match and
        external_files_match)

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if read_only_pass else
        'FAIL'))

    return read_only_pass


def validate_exact_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'NONE',
        'Mdb',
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
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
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

        target_index += 1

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

    all_counts_match = True
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        expected_counts = {
            'boundaryConditions':
                target[2],
            'loads':
                target[3],
            'steps':
                2,
            'fieldOutputRequests':
                target[4],
            'historyOutputRequests':
                target[5],
        }
        model = mdb.models[
            model_name]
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


def target_model_name_set():
    result = set()
    index = 0

    while index < len(
            MODEL_TARGETS):

        result.add(
            MODEL_TARGETS[
                index][1])
        index += 1

    return result


def audit_job_inventory():
    set_context(
        'AUDIT_JOB_INVENTORY',
        'NONE',
        'Job',
        'NONE',
        'NONE',
        'NONE')

    print('JOB_INVENTORY_AUDIT_BEGIN')

    target_names = (
        target_model_name_set())
    job_keys = sorted_repository_keys(
        mdb.jobs)
    records = []
    scratch_paths = []
    model_job_member_contract = True
    job_index = 0

    while job_index < len(
            job_keys):

        job_key = job_keys[
            job_index]
        job_object = mdb.jobs[
            job_key]
        runtime_type = type_name(
            job_object)

        set_context(
            'READ_JOB_COMMON_MEMBERS',
            'name;scratch;status;analysis;type',
            runtime_type,
            'NONE',
            key_text(job_key),
            'NONE')

        job_name = str(
            job_object.name)
        scratch = str(
            job_object.scratch)
        status = str(
            job_object.status)
        analysis = str(
            job_object.analysis)
        job_type = str(
            job_object.type)

        model_value_type = (
            'NOT_APPLICABLE')
        model_value_text = (
            'NOT_APPLICABLE')
        target_model_match = False

        if runtime_type == 'ModelJob':
            set_context(
                'READ_MODELJOB_MODEL_MEMBER',
                'model',
                runtime_type,
                'NONE',
                job_name,
                'NONE')

            model_value = (
                job_object.model)
            model_value_type = (
                type_qualified_name(
                    model_value))
            model_value_text = str(
                model_value)
            target_model_match = (
                model_value_text in
                target_names)

        print('JOB_RECORD_BEGIN')
        print('JOB_KEY=%s' % (
            key_text(job_key)))
        print('JOB_RUNTIME_TYPE=%s' % (
            type_qualified_name(
                job_object)))
        print('JOB_NAME=%s' % job_name)
        print('JOB_TYPE=%s' % job_type)
        print('JOB_ANALYSIS=%s' % analysis)
        print('JOB_STATUS=%s' % status)
        print('JOB_SCRATCH=%s' % scratch)
        print('JOB_MODEL_VALUE_TYPE=%s' % (
            model_value_type))
        print('JOB_MODEL_VALUE_TEXT=%s' % (
            model_value_text))
        print('TARGET_MODEL_MATCH=%s' % yes_no(
            target_model_match))
        print('JOB_ACTION_ATTEMPTED=NO')
        print('JOB_RECORD_END')

        if scratch:
            scratch_paths.append(
                scratch)

        records.append(
            {
                'job_key':
                    key_text(job_key),
                'job_name':
                    job_name,
                'runtime_type':
                    runtime_type,
                'scratch':
                    scratch,
                'model_text':
                    model_value_text,
                'target_model_match':
                    target_model_match,
            })

        job_index += 1

    print('JOB_COUNT=%d' % (
        len(job_keys)))
    print('MODELJOB_DIRECT_MEMBER_CONTRACT=%s' % yes_no(
        model_job_member_contract))
    print('JOB_INVENTORY_AUDIT_END')

    return {
        'records':
            tuple(records),
        'scratch_paths':
            tuple(scratch_paths),
        'required_contract':
            model_job_member_contract,
    }


def unique_existing_scan_roots(
        scratch_paths):

    candidates = [
        os.path.dirname(
            str(mdb.pathName)),
        str(os.getcwd()),
    ]

    index = 0

    while index < len(
            scratch_paths):

        if scratch_paths[index]:
            candidates.append(
                scratch_paths[index])
        index += 1

    seen = set()
    roots = []
    candidate_index = 0

    while candidate_index < len(
            candidates):

        candidate = candidates[
            candidate_index]
        normalized = normalize_path(
            candidate)

        if normalized not in seen:
            seen.add(
                normalized)

            if os.path.isdir(
                    candidate):

                roots.append(
                    candidate)

        candidate_index += 1

    roots.sort()

    return tuple(roots)


def discover_input_files(
        scan_roots):

    set_context(
        'DISCOVER_EXTERNAL_INPUT_FILES',
        'os.walk',
        'FileSystem',
        'NONE',
        'NONE',
        'NONE')

    discovered = {}
    root_index = 0

    print('EXTERNAL_INPUT_FILE_DISCOVERY_BEGIN')

    while root_index < len(
            scan_roots):

        root = scan_roots[
            root_index]
        print('SCAN_ROOT=%s' % root)

        for directory_path, directory_names, file_names in os.walk(
                root):

            directory_names.sort()
            file_names.sort()
            file_index = 0

            while file_index < len(
                    file_names):

                file_name = file_names[
                    file_index]

                if file_name.lower().endswith(
                        '.inp'):

                    file_path = os.path.join(
                        directory_path,
                        file_name)
                    discovered[
                        normalize_path(
                            file_path)] = (
                                file_path)

                file_index += 1

        root_index += 1

    normalized_paths = list(
        discovered.keys())
    normalized_paths.sort()
    paths = []
    index = 0

    while index < len(
            normalized_paths):

        paths.append(
            discovered[
                normalized_paths[
                    index]])
        index += 1

    print('DISCOVERED_INP_FILE_COUNT=%d' % (
        len(paths)))
    print('EXTERNAL_INPUT_FILE_DISCOVERY_END')

    return tuple(paths)


def keyword_name_from_line(line):
    stripped = line.strip()

    if not stripped.startswith('*'):
        return ''

    if stripped.startswith('**'):
        return ''

    keyword_text = stripped[1:]
    comma_index = keyword_text.find(',')

    if comma_index >= 0:
        keyword_text = keyword_text[
            :comma_index]

    return keyword_text.strip().upper()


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


def parse_generated_header(
        text):

    lines = text.splitlines()
    limit = min(
        len(lines),
        100)
    job_name = ''
    model_name = ''
    generated_by = ''
    index = 0

    while index < limit:
        stripped = lines[
            index].strip()

        if stripped.startswith(
                '** Job name:'):

            payload = stripped[
                len('** Job name:'):].strip()
            marker = (
                ' Model name:')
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

        if stripped.startswith(
                '** Generated by:'):

            generated_by = stripped[
                len('** Generated by:'):].strip()

        index += 1

    return (
        job_name,
        model_name,
        generated_by,
    )


def candidate_models_from_job_basename(
        file_path,
        job_records):

    base_name = os.path.splitext(
        os.path.basename(
            file_path))[0]
    result = []
    index = 0

    while index < len(
            job_records):

        record = job_records[
            index]

        if (
            record[
                'target_model_match'] and
            record[
                'job_name'].lower() ==
            base_name.lower()
        ):
            result.append(
                record[
                    'model_text'])

        index += 1

    result.sort()
    return tuple(result)


def model_label_from_name(
        model_name):

    index = 0

    while index < len(
            MODEL_TARGETS):

        if (
            MODEL_TARGETS[
                index][1] ==
            model_name
        ):
            return MODEL_TARGETS[
                index][0]

        index += 1

    return 'NONE'


def target_load_required(
        model_name):

    index = 0

    while index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            index]

        if target[1] == model_name:
            return target[3] > 0

        index += 1

    raise AuditContractError(
        'TARGET_MODEL_NOT_FOUND')


def audit_external_input_files(
        input_paths,
        job_result):

    set_context(
        'AUDIT_EXTERNAL_INPUT_FILES',
        'NONE',
        'InputFile',
        'NONE',
        'NONE',
        'NONE')

    print('EXTERNAL_INPUT_SOURCE_AUDIT_BEGIN')

    target_names = (
        target_model_name_set())
    records = []
    file_index = 0

    while file_index < len(
            input_paths):

        file_path = input_paths[
            file_index]
        set_context(
            'READ_AND_PARSE_EXTERNAL_INPUT_FILE',
            'content',
            'InputFile',
            'NONE',
            'NONE',
            file_path)

        data = read_binary_file(
            file_path)
        text = decode_input_bytes(
            data)
        lines = text.splitlines()
        header_job_name, header_model_name, generated_by = (
            parse_generated_header(
                text))
        keyword_counts = {}
        line_index = 0

        while line_index < len(
                lines):

            keyword_name = (
                keyword_name_from_line(
                    lines[
                        line_index]))

            if keyword_name:
                increment_count(
                    keyword_counts,
                    keyword_name)

            line_index += 1

        amplitude_present = (
            keyword_counts.get(
                'AMPLITUDE', 0) > 0)
        boundary_present = (
            keyword_counts.get(
                'BOUNDARY', 0) > 0)
        load_present = has_any_keyword(
            keyword_counts,
            LOAD_KEYWORD_NAMES)
        output_present = has_any_keyword(
            keyword_counts,
            OUTPUT_KEYWORD_NAMES)

        basename_models = (
            candidate_models_from_job_basename(
                file_path,
                job_result[
                    'records']))

        candidate_models = set(
            basename_models)
        header_target_match = (
            header_model_name in
            target_names)

        if header_target_match:
            candidate_models.add(
                header_model_name)

        candidate_model_list = list(
            candidate_models)
        candidate_model_list.sort()

        association_unambiguous = (
            len(candidate_model_list) == 1)
        associated_model_name = (
            candidate_model_list[0]
            if association_unambiguous
            else 'NONE')
        associated_model_label = (
            model_label_from_name(
                associated_model_name)
            if association_unambiguous
            else 'NONE')

        source_family_complete = False

        if association_unambiguous:
            load_required = (
                target_load_required(
                    associated_model_name))
            source_family_complete = (
                amplitude_present and
                boundary_present and
                output_present and
                (
                    not load_required or
                    load_present
                )
            )
        else:
            load_required = False

        file_hash = sha256_bytes(
            data)
        file_size = len(
            data)
        file_mtime = os.path.getmtime(
            file_path)

        print('EXTERNAL_INPUT_FILE_RECORD_BEGIN')
        print('FILE_PATH=%s' % file_path)
        print('FILE_BASENAME=%s' % (
            os.path.basename(
                file_path)))
        print('FILE_SIZE_BYTES=%d' % (
            file_size))
        print('FILE_MTIME=%s' % (
            str(file_mtime)))
        print('FILE_SHA256=%s' % (
            file_hash))
        print('FILE_LINE_COUNT=%d' % (
            len(lines)))
        print('HEADER_JOB_NAME=%s' % (
            header_job_name))
        print('HEADER_MODEL_NAME=%s' % (
            header_model_name))
        print('HEADER_MODEL_IS_TARGET=%s' % yes_no(
            header_target_match))
        print('GENERATED_BY=%s' % (
            generated_by))
        print('JOB_BASENAME_TARGET_MODELS=%s' % (
            ';'.join(
                basename_models)
            if basename_models
            else 'NONE'))
        print('CANDIDATE_TARGET_MODELS=%s' % (
            ';'.join(
                candidate_model_list)
            if candidate_model_list
            else 'NONE'))
        print('TARGET_ASSOCIATION_UNAMBIGUOUS=%s' % yes_no(
            association_unambiguous))
        print('ASSOCIATED_MODEL_LABEL=%s' % (
            associated_model_label))
        print('ASSOCIATED_MODEL_NAME=%s' % (
            associated_model_name))
        print('AMPLITUDE_KEYWORD_PRESENT=%s' % yes_no(
            amplitude_present))
        print('BOUNDARY_KEYWORD_PRESENT=%s' % yes_no(
            boundary_present))
        print('LOAD_KEYWORD_REQUIRED=%s' % yes_no(
            load_required))
        print('LOAD_KEYWORD_PRESENT=%s' % yes_no(
            load_present))
        print('OUTPUT_KEYWORD_PRESENT=%s' % yes_no(
            output_present))
        print('SOURCE_KEYWORD_FAMILY_COMPLETE=%s' % yes_no(
            source_family_complete))
        print('ALL_KEYWORD_COUNTS=%s' % (
            count_text(
                keyword_counts)))
        print('EXTERNAL_INPUT_FILE_READ_ONLY=YES')
        print('EXTERNAL_INPUT_FILE_RECORD_END')

        records.append(
            {
                'path':
                    file_path,
                'hash':
                    file_hash,
                'header_job_name':
                    header_job_name,
                'header_model_name':
                    header_model_name,
                'candidate_models':
                    tuple(
                        candidate_model_list),
                'association_unambiguous':
                    association_unambiguous,
                'associated_model_name':
                    associated_model_name,
                'associated_model_label':
                    associated_model_label,
                'source_family_complete':
                    source_family_complete,
                'keyword_counts':
                    keyword_counts,
            })

        file_index += 1

    print('EXTERNAL_INPUT_SOURCE_AUDIT_COMPLETE=YES')
    print('EXTERNAL_INPUT_SOURCE_AUDIT_END')

    return {
        'records':
            tuple(records),
        'required_contract':
            True,
    }


def audit_target_source_resolution(
        file_result):

    set_context(
        'AUDIT_TARGET_SOURCE_RESOLUTION',
        'NONE',
        'Resolution',
        'NONE',
        'NONE',
        'NONE')

    print('TARGET_SOURCE_RESOLUTION_AUDIT_BEGIN')

    all_targets_resolved = True
    all_targets_unambiguous = True
    all_sources_family_complete = True
    target_records = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        candidate_records = []
        record_index = 0

        while record_index < len(
                file_result[
                    'records']):

            record = file_result[
                'records'][
                    record_index]

            if (
                record[
                    'association_unambiguous'] and
                record[
                    'associated_model_name'] ==
                model_name
            ):
                candidate_records.append(
                    record)

            record_index += 1

        unique_hashes = {}
        candidate_index = 0

        while candidate_index < len(
                candidate_records):

            record = candidate_records[
                candidate_index]
            unique_hashes[
                record['hash']] = (
                    unique_hashes.get(
                        record['hash'],
                        0) + 1)
            candidate_index += 1

        unique_content_count = len(
            unique_hashes)
        resolved = (
            len(candidate_records) > 0)
        unambiguous = (
            unique_content_count == 1)
        family_complete = False

        if resolved and unambiguous:
            family_complete = True
            candidate_index = 0

            while candidate_index < len(
                    candidate_records):

                if not candidate_records[
                        candidate_index][
                            'source_family_complete']:

                    family_complete = False

                candidate_index += 1

        print('TARGET_SOURCE_RESOLUTION_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('CANDIDATE_FILE_COUNT=%d' % (
            len(candidate_records)))
        print('UNIQUE_CONTENT_HASH_COUNT=%d' % (
            unique_content_count))
        print('EXTERNAL_INPUT_SOURCE_RESOLVED=%s' % yes_no(
            resolved))
        print('EXTERNAL_INPUT_SOURCE_UNAMBIGUOUS=%s' % yes_no(
            unambiguous))
        print('SOURCE_KEYWORD_FAMILY_COMPLETE=%s' % yes_no(
            family_complete))

        candidate_index = 0

        while candidate_index < len(
                candidate_records):

            record = candidate_records[
                candidate_index]
            print('CANDIDATE_FILE=%s|SHA256=%s' % (
                record['path'],
                record['hash'],
            ))
            candidate_index += 1

        print('TARGET_SOURCE_RESOLUTION_END')

        if not resolved:
            all_targets_resolved = False

        if not unambiguous:
            all_targets_unambiguous = False

        if not family_complete:
            all_sources_family_complete = False

        target_records[
            model_label] = {
                'resolved':
                    resolved,
                'unambiguous':
                    unambiguous,
                'family_complete':
                    family_complete,
                'candidate_count':
                    len(candidate_records),
                'unique_content_count':
                    unique_content_count,
            }

        target_index += 1

    required_contract = (
        all_targets_resolved and
        all_targets_unambiguous and
        all_sources_family_complete)

    print('ALL_TARGET_EXTERNAL_INPUT_SOURCES_RESOLVED=%s' % yes_no(
        all_targets_resolved))
    print('ALL_TARGET_EXTERNAL_INPUT_SOURCES_UNAMBIGUOUS=%s' % yes_no(
        all_targets_unambiguous))
    print('ALL_TARGET_SOURCE_KEYWORD_FAMILIES_COMPLETE=%s' % yes_no(
        all_sources_family_complete))
    print('EXTERNAL_INPUT_SOURCE_RESOLUTION_CONTRACT=%s' % yes_no(
        required_contract))
    print('TARGET_SOURCE_RESOLUTION_AUDIT_END')

    return {
        'records':
            target_records,
        'required_contract':
            required_contract,
        'all_resolved':
            all_targets_resolved,
        'all_unambiguous':
            all_targets_unambiguous,
        'all_family_complete':
            all_sources_family_complete,
    }


def evaluate_contracts(
        inventory_result,
        job_result,
        file_result,
        resolution_result):

    runtime_contracts_pass = (
        inventory_result[
            'required_contract'] and
        job_result[
            'required_contract'] and
        file_result[
            'required_contract'])

    exact_external_source_extraction_authorized = (
        runtime_contracts_pass and
        resolution_result[
            'required_contract'])

    manual_external_source_supply_required = (
        runtime_contracts_pass and
        not resolution_result[
            'required_contract'])

    print('MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
          'CONTRACT_SUMMARY_BEGIN')
    print('INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        inventory_result[
            'required_contract']))
    print('MODELJOB_DIRECT_MEMBER_CONTRACT=%s' % yes_no(
        job_result[
            'required_contract']))
    print('EXTERNAL_INPUT_SOURCE_AUDIT_CONTRACT=%s' % yes_no(
        file_result[
            'required_contract']))
    print('EXTERNAL_INPUT_SOURCE_RESOLUTION_CONTRACT=%s' % yes_no(
        resolution_result[
            'required_contract']))
    print('ALL_TARGET_EXTERNAL_INPUT_SOURCES_RESOLVED=%s' % yes_no(
        resolution_result[
            'all_resolved']))
    print('ALL_TARGET_EXTERNAL_INPUT_SOURCES_UNAMBIGUOUS=%s' % yes_no(
        resolution_result[
            'all_unambiguous']))
    print('ALL_TARGET_SOURCE_KEYWORD_FAMILIES_COMPLETE=%s' % yes_no(
        resolution_result[
            'all_family_complete']))
    print('EXTERNAL_INPUT_SOURCE_FRESHNESS_PROVEN=NO')
    print('MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
          'RUNTIME_CONTRACTS_PASS=%s' % yes_no(
              runtime_contracts_pass))
    print('EXACT_EXTERNAL_INPUT_SOURCE_EXTRACTION_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              exact_external_source_extraction_authorized))
    print('MANUAL_EXTERNAL_INPUT_SOURCE_SUPPLY_REQUIRED=%s' % yes_no(
        manual_external_source_supply_required))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              runtime_contracts_pass))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')

    if exact_external_source_extraction_authorized:
        print('NEXT_STEP='
              'GENERATE_EXACT_EXTERNAL_INPUT_SOURCE_'
              'EXTRACTION_AUDIT')
    else:
        print('NEXT_STEP='
              'SUPPLY_OR_LOCATE_MISSING_OR_AMBIGUOUS_'
              'TARGET_EXTERNAL_INPUT_SOURCE')

    print('MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
          'CONTRACT_SUMMARY_END')

    return {
        'runtime_contracts_pass':
            runtime_contracts_pass,
        'exact_extraction_authorized':
            exact_external_source_extraction_authorized,
        'manual_supply_required':
            manual_external_source_supply_required,
    }


def print_header():
    print('MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
          'PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
          'LOAD_OUTPUT_CONTRACT')
    print('PREFLIGHT_PART='
          'PART_A_EXTERNAL_INPUT_SOURCE_INVENTORY')
    print('PREVIOUS_PREFLIGHT_STATE='
          'STATE_SOURCE_EVIDENCE_REVISION_1_PASS_'
          'T360_ANALYSIS_KEYWORDBLOCK_EMPTY')
    print('PROBE_SCOPE='
          'JOB_INVENTORY_SCAN_ROOTS_EXISTING_INP_'
          'FILES_HEADER_KEYWORDS_HASH_AND_TARGET_MAPPING')
    print('MODELJOB_DIRECT_MEMBERS='
          'name;model;scratch;status;analysis;type')
    print('JOB_COMMON_MEMBER_SOURCE='
          'OFFICIAL_JOB_AND_MODELJOB_CONTRACT')
    print('SCAN_ROOT_SOURCES='
          'MDB_DIRECTORY;CURRENT_WORKING_DIRECTORY;'
          'NONEMPTY_JOB_SCRATCH_DIRECTORIES')
    print('RECURSIVE_INP_DISCOVERY=YES')
    print('EXTERNAL_INPUT_FILE_READ_ATTEMPTED=YES')
    print('EXTERNAL_INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('SOURCE_FILE_SHA256_AUDIT=YES')
    print('SOURCE_FILE_HEADER_MAPPING='
          'JOB_NAME_MODEL_NAME_AND_JOB_BASENAME')
    print('SOURCE_KEYWORD_FAMILIES='
          'AMPLITUDE;BOUNDARY;CLOAD;DLOAD;DSLOAD;'
          'OUTPUT;FIELD_OUTPUT;HISTORY_OUTPUT;'
          'NODE_OUTPUT;ELEMENT_OUTPUT')
    print('EXTERNAL_INPUT_SOURCE_FRESHNESS_PROVEN=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('READ_ONLY_AUDIT=YES')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_success_footer(
        decision_result,
        read_only_pass):

    print('MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
          'PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
          'RUNTIME_CONTRACTS_PASS=%s' % yes_no(
              decision_result[
                  'runtime_contracts_pass']))
    print('EXACT_EXTERNAL_INPUT_SOURCE_EXTRACTION_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              decision_result[
                  'exact_extraction_authorized']))
    print('MANUAL_EXTERNAL_INPUT_SOURCE_SUPPLY_REQUIRED=%s' % yes_no(
        decision_result[
            'manual_supply_required']))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else
        'FAIL'))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
          'PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
          'PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MEMBER_NAME=%s' % (
        CURRENT_MEMBER_NAME))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
    print('FAILED_JOB_NAME=%s' % (
        CURRENT_JOB_NAME))
    print('FAILED_FILE_PATH=%s' % (
        CURRENT_FILE_PATH))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    safety_snapshot = (
        capture_snapshot(
            tuple()))

    try:
        validate_exact_targets()

        inventory_result = (
            validate_inventory_lock())
        job_result = (
            audit_job_inventory())
        scan_roots = (
            unique_existing_scan_roots(
                job_result[
                    'scratch_paths']))
        input_paths = (
            discover_input_files(
                scan_roots))
        before_snapshot = (
            capture_snapshot(
                input_paths))
        file_result = (
            audit_external_input_files(
                input_paths,
                job_result))
        resolution_result = (
            audit_target_source_resolution(
                file_result))
        decision_result = (
            evaluate_contracts(
                inventory_result,
                job_result,
                file_result,
                resolution_result))
        after_snapshot = (
            capture_snapshot(
                input_paths))
        read_only_pass = (
            compare_snapshots(
                before_snapshot,
                after_snapshot))

        if not read_only_pass:
            print('MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
                  'FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not decision_result[
                'runtime_contracts_pass']:

            raise AuditContractError(
                'MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
                'RUNTIME_CONTRACT_FAILED')

        print_success_footer(
            decision_result,
            read_only_pass)

    except Exception:
        print_failure_context()

        after_failure_safety_snapshot = (
            capture_snapshot(
                tuple()))
        read_only_pass = (
            compare_snapshots(
                safety_snapshot,
                after_failure_safety_snapshot))

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS' if read_only_pass else
            'FAIL'))
        print('MODULE_6_EXTERNAL_INPUT_SOURCE_INVENTORY_'
              'FINAL_STATUS=FAILED')
        print('EXACT_EXTERNAL_INPUT_SOURCE_EXTRACTION_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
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

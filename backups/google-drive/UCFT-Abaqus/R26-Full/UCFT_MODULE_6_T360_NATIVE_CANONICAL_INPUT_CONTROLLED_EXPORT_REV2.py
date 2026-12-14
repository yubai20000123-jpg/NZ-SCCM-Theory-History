# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_T360_NATIVE_CANONICAL_INPUT_'
    'CONTROLLED_EXPORT_REV2.py')
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_M6_T360_NATIVE_EXPORT_R2_'
    'SINGLE_FILE_CLOAD_ONLY_RECOVERY_REQUIRED')

SCRIPT_GENERATION_AUTHORIZATION_SOURCE = (
    'REV4_RUNTIME_GATE_T360_CONTROLLED_EXPORT_'
    'REVISION_2_GENERATION_AUTHORIZED')
USER_EXPLICIT_RUN_AUTHORIZATION_REQUIRED = True

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')

T120_MODEL_LABEL = 'T120_NATIVE'
T120_MODEL_NAME = 'Buckle-Test-T120-0707'
T360_MODEL_LABEL = 'T360_NATIVE'
T360_MODEL_NAME = 'Buckle-Test-T120-360-0707'

T120_EXPORT_JOB_NAME = (
    'UCFT_T120_NATIVE_CANONICAL_EXPORT')
T360_EXPORT_JOB_NAME = (
    'UCFT_T360_NATIVE_CANONICAL_EXPORT')

T120_EXPORT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp')
T360_EXPORT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp')

EXPECTED_T120_EXPORT_SHA256 = (
    '38a6c82fce9fce7d85134bafe9595bb4'
    '164527eddba452990fd7207de850c173')

EXPECTED_KEYWORDBLOCK_BASELINES = {
    T120_MODEL_LABEL: {
        'edited_text': '1',
        'last_synch_count': 1785628349.41,
        'sieblock_count': 703,
        'cload_count': 1,
        'dload_count': 0,
        'dsload_count': 0,
    },
    T360_MODEL_LABEL: {
        'edited_text': '1',
        'last_synch_count': 1785633564.41,
        'sieblock_count': 703,
        'cload_count': 1,
        'dload_count': 0,
        'dsload_count': 0,
    },
}

EXPECTED_T360_KEYWORD_COUNTS = {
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
}

EXPECTED_LOAD_KEYS = (
    'Load-1',
    'Load-2',
    'Load-3',
)

EXPECTED_LOAD_RUNTIME_TYPES = {
    'Load-1': 'Gravity',
    'Load-2': 'ConcentratedForce',
    'Load-3': 'Pressure',
}

EXPECTED_STATE_RUNTIME_TYPES = {
    'Load-1': 'GravityState',
    'Load-2': 'ConcentratedForceState',
    'Load-3': 'PressureState',
}

EXPECTED_STEP_RUNTIME_TYPE = 'BuckleStep'
EXPECTED_STATE_STATUS = 'CREATED'

EXPECTED_LOAD_REGIONS = {
    'Load-1': (
        '',
        '0',
        '0',
        '0',
    ),
    'Load-2': (
        'RP2',
        'Assembly',
        '1',
        '1',
        '0',
    ),
    'Load-3': (
        '_PickedSurf1739',
        'Assembly',
        '1',
        '9',
        '1',
    ),
}

EXPECTED_CFORCE_VALUES = {
    'cf1': 0.0,
    'cf2': 0.0,
    'cf3': 1.0,
    'cf1State': 'UNSET',
    'cf2State': 'UNSET',
    'cf3State': 'SET',
    'amplitude': '',
    'amplitudeState': 'UNSET',
}

EXPECTED_INACTIVE_TOKEN = (
    'VALUEERROR_NOT_PRESENT_DISABLED_OR_'
    'NOT_ACTIVE_IN_SPECIFIED_STEP')

KEYWORDBLOCK_LAST_SYNCH_TOLERANCE = 0.1
NUMERIC_TOLERANCE = 1.0e-12
MAX_INPUT_FILE_SIZE_BYTES = 536870912

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MODEL_LABEL = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_JOB_NAME = 'NONE'
CURRENT_SOURCE_PATH = 'NONE'
CURRENT_OBJECT_KEY = 'NONE'
CURRENT_MEMBER_NAME = 'NONE'

TEMPORARY_JOB_CREATION_ATTEMPTED = False
TEMPORARY_JOB_REMOVAL_ATTEMPTED = False
WRITE_INPUT_ATTEMPTED = False
JOB_SUBMIT_ATTEMPTED = False
DATACHECK_ATTEMPTED = False
KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED = False
MDB_SAVE_ATTEMPTED = False
MODEL_MODIFICATION_ATTEMPTED = False
NONJOB_REPOSITORY_MODIFICATION_ATTEMPTED = False
WORKING_DIRECTORY_CHANGE_ATTEMPTED = False
FILE_DELETE_ATTEMPTED = False
FILE_RENAME_ATTEMPTED = False
FILE_OVERWRITE_ATTEMPTED = False

CREATED_TEMPORARY_JOB = False
REMOVED_TEMPORARY_JOB = False
WRITE_INPUT_RETURNED = False
T360_EXPORT_RESULT = None


class AuditContractError(Exception):
    pass


try:
    TEXT_TYPE = unicode
    BINARY_TYPE = str
    INTEGER_TYPES = (int, long)
except NameError:
    TEXT_TYPE = str
    BINARY_TYPE = bytes
    INTEGER_TYPES = (int,)


def set_context(
        stage,
        model_label,
        model_name,
        job_name,
        source_path,
        object_key,
        member_name):

    global CURRENT_STAGE
    global CURRENT_MODEL_LABEL
    global CURRENT_MODEL_NAME
    global CURRENT_JOB_NAME
    global CURRENT_SOURCE_PATH
    global CURRENT_OBJECT_KEY
    global CURRENT_MEMBER_NAME

    CURRENT_STAGE = stage
    CURRENT_MODEL_LABEL = model_label
    CURRENT_MODEL_NAME = model_name
    CURRENT_JOB_NAME = job_name
    CURRENT_SOURCE_PATH = source_path
    CURRENT_OBJECT_KEY = object_key
    CURRENT_MEMBER_NAME = member_name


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


def decode_localized_exception_bytes(raw_value):
    if isinstance(raw_value, TEXT_TYPE):
        return raw_value

    if not isinstance(raw_value, BINARY_TYPE):
        raw_value = BINARY_TYPE(
            raw_value)

    try:
        return raw_value.decode(
            'utf-8')
    except UnicodeDecodeError:
        pass

    try:
        return raw_value.decode(
            'gb18030')
    except UnicodeDecodeError:
        pass

    return raw_value.decode(
        'latin-1')


def exception_ascii_safe_text(error):
    if isinstance(error, TEXT_TYPE):
        decoded = error
    elif isinstance(error, BINARY_TYPE):
        decoded = decode_localized_exception_bytes(
            error)
    else:
        try:
            raw_value = error.__str__()
        except Exception:
            raw_value = repr(
                error)

        decoded = decode_localized_exception_bytes(
            raw_value)

    escaped = decoded.encode(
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


def sha256_text_sequence(values):
    digest = hashlib.sha256()
    index = 0

    while index < len(values):
        item = value_bytes(
            values[index])
        digest.update(
            str(len(item)).encode(
                'ascii'))
        digest.update(
            b':')
        digest.update(
            item)
        digest.update(
            b'\n')
        index += 1

    return digest.hexdigest()


def read_binary_file(path_name):
    stream = open(
        path_name,
        'rb')

    try:
        return stream.read()
    finally:
        stream.close()


def repository_signature(repository):
    keys = sorted_keys(
        repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        records.append(
            (
                text_value(
                    key),
                type_qualified_name(
                    repository[key]),
            ))
        index += 1

    return tuple(records)


def keyword_name_from_line(line):
    value = line.strip()

    if isinstance(value, bytes):
        if not value.startswith(
                b'*'):
            return ''

        if value.startswith(
                b'**'):
            return ''

        value = value[1:]
        comma_index = value.find(
            b',')

        if comma_index >= 0:
            value = value[
                :comma_index]

        try:
            return value.strip().decode(
                'ascii').upper()
        except UnicodeDecodeError:
            return ''

    if not value.startswith(
            '*'):
        return ''

    if value.startswith(
            '**'):
        return ''

    value = value[1:]
    comma_index = value.find(
        ',')

    if comma_index >= 0:
        value = value[
            :comma_index]

    return value.strip().upper()


def keyword_parameters_from_line(line):
    value = line.strip()

    if isinstance(value, bytes):
        try:
            text = value.decode(
                'ascii')
        except UnicodeDecodeError:
            text = ascii_safe_text(
                value)
    else:
        text = text_value(
            value)

    if not text.startswith(
            '*'):
        return {}

    if text.startswith(
            '**'):
        return {}

    comma_index = text.find(
        ',')

    if comma_index < 0:
        return {}

    tokens = text[
        comma_index + 1:].split(
            ',')
    parameters = {}
    index = 0

    while index < len(tokens):
        token = tokens[
            index].strip()

        if token:
            equals_index = token.find(
                '=')

            if equals_index >= 0:
                key = token[
                    :equals_index].strip().upper()
                value_text = token[
                    equals_index + 1:].strip()
                parameters[
                    key] = value_text
            else:
                parameters[
                    token.upper()] = 'PRESENT'

        index += 1

    return parameters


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

    return text_value(
        value)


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
                next_keyword = keyword_name_from_line(
                    lines[
                        data_index])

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
                'keyword_line':
                    ascii_safe_text(
                        lines[index]),
                'data_lines':
                    tuple(
                        data_lines),
            }

        index += 1

    return None


def parse_named_records(lines):
    records = []
    index = 0

    while index < len(lines):
        comment = parse_name_type_comment(
            lines[index])

        if comment is not None:
            records.append(
                {
                    'comment_line_number':
                        index + 1,
                    'name':
                        comment[
                            'name'],
                    'type_ascii_safe':
                        comment[
                            'type_ascii_safe'],
                    'keyword_record':
                        next_keyword_record(
                            lines,
                            index + 1),
                })

        index += 1

    return tuple(records)


def parse_step_scope_name(line):
    parameters = keyword_parameters_from_line(
        line)

    return parameters.get(
        'NAME',
        'UNNAMED_STEP')


def load_keyword_records(lines):
    records = []
    named_records = parse_named_records(
        lines)
    comments_by_keyword_line = {}
    named_index = 0

    while named_index < len(
            named_records):

        named_record = named_records[
            named_index]
        keyword_record = named_record[
            'keyword_record']

        if keyword_record is not None:
            line_number = keyword_record[
                'line_number']

            if line_number not in (
                    comments_by_keyword_line):

                comments_by_keyword_line[
                    line_number] = []

            comments_by_keyword_line[
                line_number].append(
                    named_record)

        named_index += 1

    current_step = 'MODEL_DATA'
    index = 0

    while index < len(lines):
        keyword = keyword_name_from_line(
            lines[index])

        if keyword == 'STEP':
            current_step = parse_step_scope_name(
                lines[index])
        elif keyword == 'END STEP':
            current_step = 'MODEL_DATA'
        elif keyword in (
                'CLOAD',
                'DLOAD',
                'DSLOAD'):

            data_lines = []
            data_index = index + 1

            while data_index < len(lines):
                next_keyword = keyword_name_from_line(
                    lines[
                        data_index])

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

            records.append(
                {
                    'line_number':
                        index + 1,
                    'step_scope':
                        current_step,
                    'keyword':
                        keyword,
                    'keyword_line':
                        ascii_safe_text(
                            lines[index]),
                    'data_lines':
                        tuple(
                            data_lines),
                    'associated_name_records':
                        tuple(
                            comments_by_keyword_line.get(
                                index + 1,
                                [])),
                })

        index += 1

    return tuple(records)


def parse_header_value(
        lines,
        marker,
        terminators):

    marker_upper = marker.upper()
    index = 0

    while index < min(
            len(lines),
            50):

        line = decode_ascii_fragment(
            lines[index])
        line_upper = line.upper()
        marker_index = line_upper.find(
            marker_upper)

        if marker_index >= 0:
            value_start = (
                marker_index +
                len(marker))
            value_end = len(line)
            terminator_index = 0

            while terminator_index < len(
                    terminators):

                terminator = terminators[
                    terminator_index]
                position = line_upper.find(
                    terminator.upper(),
                    value_start)

                if (
                        position >= 0 and
                        position < value_end):

                    value_end = position

                terminator_index += 1

            return line[
                value_start:value_end].strip()

        index += 1

    return 'NONE'


def comma_tokens(value):
    if isinstance(value, bytes):
        raw_tokens = value.split(
            b',')
    else:
        raw_tokens = value.split(
            ',')

    tokens = []
    index = 0

    while index < len(raw_tokens):
        token = raw_tokens[
            index].strip()

        if isinstance(token, bytes):
            try:
                tokens.append(
                    token.decode(
                        'ascii'))
            except UnicodeDecodeError:
                tokens.append(
                    ascii_safe_text(
                        token))
        else:
            tokens.append(
                token)

        index += 1

    return tuple(tokens)


def numeric_close(
        left,
        right):

    return abs(
        float(left) -
        float(right)) <= NUMERIC_TOLERANCE


def cforce_data_semantic_match(record):
    if record[
            'keyword'] != 'CLOAD':
        return False

    if record[
            'step_scope'] != 'Step-1':
        return False

    if len(
            record[
                'data_lines']) != 1:
        return False

    tokens = comma_tokens(
        record[
            'data_lines'][0])

    if len(tokens) != 3:
        return False

    if tokens[0] != 'RP2':
        return False

    try:
        direction = float(
            tokens[1])
        magnitude = float(
            tokens[2])
    except Exception:
        return False

    return (
        numeric_close(
            direction,
            3.0) and
        numeric_close(
            magnitude,
            1.0))


def keyword_block_snapshot(model):
    blocks = model.keywordBlock.sieBlocks
    lines = []
    index = 0

    while index < len(blocks):
        lines.extend(
            value_bytes(
                blocks[index]).splitlines())
        index += 1

    counts = parse_keyword_counts(
        lines)

    return {
        'edited_text':
            text_value(
                model.keywordBlock.edited),
        'last_synch_count':
            float(
                model.keywordBlock.lastSynchCount),
        'sieblock_count':
            len(blocks),
        'sequence_sha256':
            sha256_text_sequence(
                blocks),
        'cload_count':
            counts.get(
                'CLOAD',
                0),
        'dload_count':
            counts.get(
                'DLOAD',
                0),
        'dsload_count':
            counts.get(
                'DSLOAD',
                0),
    }


def step_loadcase_snapshot_signature(
        step_name,
        step_object):

    runtime_type = type_name(
        step_object)

    if (
            step_name == 'Initial' and
            runtime_type == 'InitialStep'):

        return (
            'R2019X_INITIALSTEP_LOADCASES_'
            'DIRECT_MEMBER_NOT_READ',
        )

    if (
            step_name == 'Step-1' and
            runtime_type == 'BuckleStep'):

        return repository_signature(
            step_object.loadCases)

    raise AuditContractError(
        'UNEXPECTED_STEP_NAME_OR_RUNTIME_TYPE_'
        'IN_SNAPSHOT')


def state_repository_signature(step_object):
    return (
        repository_signature(
            step_object.boundaryConditionStates),
        repository_signature(
            step_object.loadStates),
        repository_signature(
            step_object.interactionStates),
    )


def target_nonkeyword_signature(model):
    step_keys = sorted_keys(
        model.steps)
    step_records = []
    index = 0

    while index < len(step_keys):
        step_name = step_keys[
            index]
        step_object = model.steps[
            step_name]
        step_records.append(
            (
                text_value(
                    step_name),
                type_qualified_name(
                    step_object),
                state_repository_signature(
                    step_object),
                step_loadcase_snapshot_signature(
                    step_name,
                    step_object),
            ))
        index += 1

    return (
        repository_signature(
            model.parts),
        repository_signature(
            model.materials),
        repository_signature(
            model.sections),
        repository_signature(
            model.amplitudes),
        repository_signature(
            model.steps),
        repository_signature(
            model.boundaryConditions),
        repository_signature(
            model.loads),
        repository_signature(
            model.constraints),
        repository_signature(
            model.interactions),
        repository_signature(
            model.interactionProperties),
        repository_signature(
            model.fieldOutputRequests),
        repository_signature(
            model.historyOutputRequests),
        repository_signature(
            model.rootAssembly.instances),
        repository_signature(
            model.rootAssembly.modelInstances),
        repository_signature(
            model.rootAssembly.sets),
        repository_signature(
            model.rootAssembly.surfaces),
        repository_signature(
            model.rootAssembly.allSets),
        repository_signature(
            model.rootAssembly.allSurfaces),
        repository_signature(
            model.rootAssembly.allInternalSets),
        repository_signature(
            model.rootAssembly.allInternalSurfaces),
        tuple(
            step_records),
    )


def file_signature(path_name):
    if not os.path.isfile(
            path_name):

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


def input_file_inventory():
    directory = EXPECTED_WORKING_DIRECTORY
    names = os.listdir(
        directory)
    records = []
    index = 0

    while index < len(names):
        name = names[
            index]
        path_name = os.path.join(
            directory,
            name)

        if (
                os.path.isfile(
                    path_name) and
                name.lower().endswith(
                    '.inp')):

            signature = file_signature(
                path_name)
            records.append(
                (
                    normalize_path(
                        path_name),
                    signature[2],
                    signature[3],
                ))

        index += 1

    records.sort()
    return tuple(records)


def capture_snapshot():
    return {
        'mdb_path':
            text_value(
                mdb.pathName),
        'working_directory':
            text_value(
                os.getcwd()),
        'model_repository':
            repository_signature(
                mdb.models),
        'job_repository':
            repository_signature(
                mdb.jobs),
        't120_nonkeyword':
            target_nonkeyword_signature(
                mdb.models[
                    T120_MODEL_NAME]),
        't360_nonkeyword':
            target_nonkeyword_signature(
                mdb.models[
                    T360_MODEL_NAME]),
        't120_keyword':
            keyword_block_snapshot(
                mdb.models[
                    T120_MODEL_NAME]),
        't360_keyword':
            keyword_block_snapshot(
                mdb.models[
                    T360_MODEL_NAME]),
        'input_inventory':
            input_file_inventory(),
        't120_export':
            file_signature(
                T120_EXPORT_PATH),
        't360_export':
            file_signature(
                T360_EXPORT_PATH),
    }


def validate_keyword_baseline(
        model_label,
        model_name):

    model = mdb.models[
        model_name]
    snapshot = keyword_block_snapshot(
        model)
    expected = (
        EXPECTED_KEYWORDBLOCK_BASELINES[
            model_label])

    edited_match = (
        snapshot[
            'edited_text'] ==
        expected[
            'edited_text'])
    last_synch_match = (
        abs(
            snapshot[
                'last_synch_count'] -
            expected[
                'last_synch_count']) <=
        KEYWORDBLOCK_LAST_SYNCH_TOLERANCE)
    count_match = (
        snapshot[
            'sieblock_count'] ==
        expected[
            'sieblock_count'])
    cload_match = (
        snapshot[
            'cload_count'] ==
        expected[
            'cload_count'])
    dload_match = (
        snapshot[
            'dload_count'] ==
        expected[
            'dload_count'])
    dsload_match = (
        snapshot[
            'dsload_count'] ==
        expected[
            'dsload_count'])

    print('KEYWORDBLOCK_BASELINE_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % (
        model_label))
    print('MODEL_NAME=%s' % (
        model_name))
    print('EDITED=%s|EXPECTED=%s|MATCH=%s' % (
        snapshot[
            'edited_text'],
        expected[
            'edited_text'],
        yes_no(
            edited_match),
    ))
    print('LAST_SYNCH_COUNT=%.12g|EXPECTED=%.12g|'
          'TOLERANCE=%.12g|MATCH=%s' % (
              snapshot[
                  'last_synch_count'],
              expected[
                  'last_synch_count'],
              KEYWORDBLOCK_LAST_SYNCH_TOLERANCE,
              yes_no(
                  last_synch_match),
          ))
    print('SIEBLOCK_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
        snapshot[
            'sieblock_count'],
        expected[
            'sieblock_count'],
        yes_no(
            count_match),
    ))
    print('SIEBLOCK_SEQUENCE_SHA256=%s' % (
        snapshot[
            'sequence_sha256']))
    print('RAW_CLOAD_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
        snapshot[
            'cload_count'],
        expected[
            'cload_count'],
        yes_no(
            cload_match),
    ))
    print('RAW_DLOAD_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
        snapshot[
            'dload_count'],
        expected[
            'dload_count'],
        yes_no(
            dload_match),
    ))
    print('RAW_DSLOAD_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
        snapshot[
            'dsload_count'],
        expected[
            'dsload_count'],
        yes_no(
            dsload_match),
    ))
    print('KEYWORDBLOCK_BASELINE_RECORD_END')

    return (
        edited_match and
        last_synch_match and
        count_match and
        cload_match and
        dload_match and
        dsload_match)


def region_signature(region_value):
    if not isinstance(
            region_value,
            tuple):

        return (
            'NON_TUPLE',
            type_qualified_name(
                region_value),
        )

    values = []
    index = 0

    while index < len(
            region_value):

        values.append(
            ascii_safe_text(
                region_value[
                    index]))
        index += 1

    return tuple(
        values)


def inactive_state_result(
        state_label,
        failed_member,
        error):

    message = exception_ascii_safe_text(
        error)

    print('STATE_FIXED_MEMBER_VALUEERROR_BEGIN')
    print('STATE_LABEL=%s' % (
        state_label))
    print('FIRST_FAILED_MEMBER=%s' % (
        failed_member))
    print('ERROR_TYPE=%s' % (
        type_name(
            error)))
    print('ERROR_MESSAGE_ASCII_SAFE=%s' % (
        message))
    print('RUNTIME_INTERPRETATION='
          'LOAD_NOT_PRESENT_DISABLED_OR_NOT_ACTIVE_'
          'IN_SPECIFIED_STEP')
    print('STATE_FIXED_MEMBER_VALUEERROR_END')

    return {
        'access':
            EXPECTED_INACTIVE_TOKEN,
        'effective_nonzero':
            False,
        'first_failed_member':
            failed_member,
        'message':
            message,
    }


def audit_gravity_state(
        state_object,
        model_label,
        model_name):

    set_context(
        'AUDIT_GRAVITYSTATE_APPLICABILITY',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-1',
        'comp1')

    try:
        value = state_object.comp1
    except ValueError as error:
        return inactive_state_result(
            'GravityState',
            'comp1',
            error)

    print('UNEXPECTED_READABLE_GRAVITY_COMP1=%s' % (
        ascii_safe_text(
            value)))

    return {
        'access':
            'READABLE_UNEXPECTED',
        'effective_nonzero':
            False,
        'first_failed_member':
            'NONE',
        'message':
            'NONE',
    }


def audit_pressure_state(
        state_object,
        model_label,
        model_name):

    set_context(
        'AUDIT_PRESSURESTATE_APPLICABILITY',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-3',
        'magnitude')

    try:
        value = state_object.magnitude
    except ValueError as error:
        return inactive_state_result(
            'PressureState',
            'magnitude',
            error)

    print('UNEXPECTED_READABLE_PRESSURE_MAGNITUDE=%s' % (
        ascii_safe_text(
            value)))

    return {
        'access':
            'READABLE_UNEXPECTED',
        'effective_nonzero':
            False,
        'first_failed_member':
            'NONE',
        'message':
            'NONE',
    }


def audit_concentrated_force_state(
        state_object,
        model_label,
        model_name):

    values = {}

    set_context(
        'AUDIT_CONCENTRATEDFORCESTATE_VALUES',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-2',
        'cf1')
    values[
        'cf1'] = state_object.cf1

    set_context(
        'AUDIT_CONCENTRATEDFORCESTATE_VALUES',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-2',
        'cf2')
    values[
        'cf2'] = state_object.cf2

    set_context(
        'AUDIT_CONCENTRATEDFORCESTATE_VALUES',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-2',
        'cf3')
    values[
        'cf3'] = state_object.cf3

    set_context(
        'AUDIT_CONCENTRATEDFORCESTATE_VALUES',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-2',
        'cf1State')
    values[
        'cf1State'] = text_value(
            state_object.cf1State)

    set_context(
        'AUDIT_CONCENTRATEDFORCESTATE_VALUES',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-2',
        'cf2State')
    values[
        'cf2State'] = text_value(
            state_object.cf2State)

    set_context(
        'AUDIT_CONCENTRATEDFORCESTATE_VALUES',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-2',
        'cf3State')
    values[
        'cf3State'] = text_value(
            state_object.cf3State)

    set_context(
        'AUDIT_CONCENTRATEDFORCESTATE_VALUES',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-2',
        'amplitude')
    values[
        'amplitude'] = text_value(
            state_object.amplitude)

    set_context(
        'AUDIT_CONCENTRATEDFORCESTATE_VALUES',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-2',
        'amplitudeState')
    values[
        'amplitudeState'] = text_value(
            state_object.amplitudeState)

    keys = (
        'cf1',
        'cf2',
        'cf3',
        'cf1State',
        'cf2State',
        'cf3State',
        'amplitude',
        'amplitudeState',
    )
    all_match = True
    index = 0

    while index < len(keys):
        key = keys[index]
        expected = EXPECTED_CFORCE_VALUES[
            key]
        actual = values[
            key]

        if isinstance(
                expected,
                float):

            match = numeric_close(
                actual,
                expected)
        else:
            match = (
                actual ==
                expected)

        print('CFORCE_STATE_MEMBER=%s|ACTUAL=%s|'
              'EXPECTED=%s|MATCH=%s' % (
                  key,
                  ascii_safe_text(
                      actual),
                  ascii_safe_text(
                      expected),
                  yes_no(
                      match),
              ))

        if not match:
            all_match = False

        index += 1

    return {
        'access':
            'READABLE',
        'effective_nonzero':
            (
                numeric_close(
                    values[
                        'cf3'],
                    1.0) and
                values[
                    'cf3State'] ==
                'SET'),
        'all_values_match':
            all_match,
        'values':
            values,
    }


def audit_model_load_applicability(
        model_label,
        model_name):

    set_context(
        'AUDIT_MODEL_LOAD_APPLICABILITY',
        model_label,
        model_name,
        'NONE',
        'MDB',
        'Load-1;Load-2;Load-3',
        'NONE')

    model = mdb.models[
        model_name]

    if 'Step-1' not in model.steps.keys():
        raise AuditContractError(
            'STEP_1_MISSING')

    step_object = model.steps[
        'Step-1']
    step_type = type_name(
        step_object)
    step_type_match = (
        step_type ==
        EXPECTED_STEP_RUNTIME_TYPE)
    loadcase_count = len(
        step_object.loadCases)
    load_keys = sorted_keys(
        model.loads)
    state_keys = sorted_keys(
        step_object.loadStates)
    keys_match = (
        load_keys ==
        EXPECTED_LOAD_KEYS and
        state_keys ==
        EXPECTED_LOAD_KEYS)

    print('MODEL_LOAD_APPLICABILITY_AUDIT_BEGIN')
    print('MODEL_LABEL=%s' % (
        model_label))
    print('MODEL_NAME=%s' % (
        model_name))
    print('STEP_RUNTIME_TYPE=%s|EXPECTED=%s|MATCH=%s' % (
        step_type,
        EXPECTED_STEP_RUNTIME_TYPE,
        yes_no(
            step_type_match),
    ))
    print('LOADCASE_COUNT=%d|EXPECTED=0|MATCH=%s' % (
        loadcase_count,
        yes_no(
            loadcase_count == 0),
    ))
    print('LOAD_KEYS=%s' % (
        ';'.join(
            load_keys)))
    print('STATE_KEYS=%s' % (
        ';'.join(
            state_keys)))
    print('LOAD_AND_STATE_KEYS_MATCH=%s' % (
        yes_no(
            keys_match)))

    if not step_type_match:
        raise AuditContractError(
            'STEP_RUNTIME_TYPE_MISMATCH')

    if loadcase_count != 0:
        raise AuditContractError(
            'UNEXPECTED_LOADCASE_COUNT')

    if not keys_match:
        raise AuditContractError(
            'LOAD_OR_STATE_KEYS_MISMATCH')

    results = {}
    index = 0

    while index < len(
            EXPECTED_LOAD_KEYS):

        load_key = EXPECTED_LOAD_KEYS[
            index]
        load_object = model.loads[
            load_key]
        state_object = step_object.loadStates[
            load_key]
        load_type = type_name(
            load_object)
        state_type = type_name(
            state_object)
        status = text_value(
            state_object.status)
        region = region_signature(
            load_object.region)
        region_match = (
            region ==
            EXPECTED_LOAD_REGIONS[
                load_key])

        print('LOAD_APPLICABILITY_RECORD_BEGIN')
        print('LOAD_KEY=%s' % (
            load_key))
        print('LOAD_RUNTIME_TYPE=%s|EXPECTED=%s|MATCH=%s' % (
            load_type,
            EXPECTED_LOAD_RUNTIME_TYPES[
                load_key],
            yes_no(
                load_type ==
                EXPECTED_LOAD_RUNTIME_TYPES[
                    load_key]),
        ))
        print('STATE_RUNTIME_TYPE=%s|EXPECTED=%s|MATCH=%s' % (
            state_type,
            EXPECTED_STATE_RUNTIME_TYPES[
                load_key],
            yes_no(
                state_type ==
                EXPECTED_STATE_RUNTIME_TYPES[
                    load_key]),
        ))
        print('STATE_STATUS=%s|EXPECTED=%s|MATCH=%s' % (
            status,
            EXPECTED_STATE_STATUS,
            yes_no(
                status ==
                EXPECTED_STATE_STATUS),
        ))
        print('REGION_SIGNATURE=%s' % (
            ';'.join(
                region)))
        print('REGION_MATCH=%s' % (
            yes_no(
                region_match)))

        if (
                load_type !=
                EXPECTED_LOAD_RUNTIME_TYPES[
                    load_key] or
                state_type !=
                EXPECTED_STATE_RUNTIME_TYPES[
                    load_key] or
                status !=
                EXPECTED_STATE_STATUS or
                not region_match):

            raise AuditContractError(
                'LOAD_OBJECT_OR_STATE_BASE_CONTRACT_MISMATCH')

        if load_key == 'Load-1':
            result = audit_gravity_state(
                state_object,
                model_label,
                model_name)
        elif load_key == 'Load-2':
            result = (
                audit_concentrated_force_state(
                    state_object,
                    model_label,
                    model_name))
        else:
            result = audit_pressure_state(
                state_object,
                model_label,
                model_name)

        results[
            load_key] = result

        print('LOAD_ACCESS_CLASSIFICATION=%s' % (
            result[
                'access']))
        print('LOAD_EFFECTIVE_NONZERO=%s' % (
            yes_no(
                result[
                    'effective_nonzero'])))
        print('LOAD_APPLICABILITY_RECORD_END')
        index += 1

    pattern_pass = (
        results[
            'Load-1'][
                'access'] ==
        EXPECTED_INACTIVE_TOKEN and
        results[
            'Load-2'][
                'access'] ==
        'READABLE' and
        results[
            'Load-2'][
                'effective_nonzero'] and
        results[
            'Load-2'][
                'all_values_match'] and
        results[
            'Load-3'][
                'access'] ==
        EXPECTED_INACTIVE_TOKEN)

    print('MODEL_LOAD_APPLICABILITY_PATTERN=%s' % (
        'PASS'
        if pattern_pass
        else
        'FAIL'))
    print('MODEL_LOAD_APPLICABILITY_AUDIT_END')

    if not pattern_pass:
        raise AuditContractError(
            'MODEL_LOAD_APPLICABILITY_PATTERN_MISMATCH')

    return results


def compare_model_load_applicability(
        t120_results,
        t360_results):

    set_context(
        'COMPARE_T120_T360_LOAD_APPLICABILITY',
        'CROSS_MODEL',
        'T120_AND_T360_NATIVE',
        'NONE',
        'MDB',
        'Load-1;Load-2;Load-3',
        'NONE')

    keys = EXPECTED_LOAD_KEYS
    all_match = True
    index = 0

    print('T120_T360_LOAD_APPLICABILITY_COMPARISON_BEGIN')

    while index < len(keys):
        key = keys[index]
        left = t120_results[
            key]
        right = t360_results[
            key]
        access_match = (
            left[
                'access'] ==
            right[
                'access'])
        active_match = (
            left[
                'effective_nonzero'] ==
            right[
                'effective_nonzero'])

        print('LOAD_APPLICABILITY_COMPARISON=%s|'
              'T120_ACCESS=%s|T360_ACCESS=%s|'
              'ACCESS_MATCH=%s|T120_ACTIVE=%s|'
              'T360_ACTIVE=%s|ACTIVE_MATCH=%s' % (
                  key,
                  left[
                      'access'],
                  right[
                      'access'],
                  yes_no(
                      access_match),
                  yes_no(
                      left[
                          'effective_nonzero']),
                  yes_no(
                      right[
                          'effective_nonzero']),
                  yes_no(
                      active_match),
              ))

        if (
                not access_match or
                not active_match):

            all_match = False

        index += 1

    print('T120_T360_LOAD_APPLICABILITY_EXACT_PATTERN_MATCH=%s' % (
        yes_no(
            all_match)))
    print('T120_T360_LOAD_APPLICABILITY_COMPARISON_END')

    if not all_match:
        raise AuditContractError(
            'T120_T360_LOAD_APPLICABILITY_DIFFERENCE')


def validate_environment_and_preconditions():
    set_context(
        'VALIDATE_ENVIRONMENT_AND_PRECONDITIONS',
        'NONE',
        'NONE',
        T360_EXPORT_JOB_NAME,
        T360_EXPORT_PATH,
        'NONE',
        'NONE')

    print('ENVIRONMENT_AND_PRECONDITION_VALIDATION_BEGIN')

    cae_match = (
        normalize_path(
            mdb.pathName) ==
        normalize_path(
            EXPECTED_CAE_PATH))
    cwd_match = (
        normalize_path(
            os.getcwd()) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY))
    models_present = (
        T120_MODEL_NAME in
        mdb.models.keys() and
        T360_MODEL_NAME in
        mdb.models.keys())
    temp_jobs_absent = (
        T120_EXPORT_JOB_NAME not in
        mdb.jobs.keys() and
        T360_EXPORT_JOB_NAME not in
        mdb.jobs.keys())
    t120_present = os.path.isfile(
        T120_EXPORT_PATH)
    t360_absent = not os.path.exists(
        T360_EXPORT_PATH)

    print('EXACT_CAE_PATH_MATCH=%s' % (
        yes_no(
            cae_match)))
    print('EXACT_WORKING_DIRECTORY_MATCH=%s' % (
        yes_no(
            cwd_match)))
    print('BOTH_NATIVE_MODELS_PRESENT=%s' % (
        yes_no(
            models_present)))
    print('BOTH_EXPORT_TEMPORARY_JOBS_ABSENT=%s' % (
        yes_no(
            temp_jobs_absent)))
    print('T120_EXPORT_FILE_PRESENT=%s' % (
        yes_no(
            t120_present)))
    print('T360_EXPORT_FILE_ABSENT=%s' % (
        yes_no(
            t360_absent)))

    if not cae_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    if not cwd_match:
        raise AuditContractError(
            'EXACT_WORKING_DIRECTORY_MISMATCH')

    if not models_present:
        raise AuditContractError(
            'REQUIRED_NATIVE_MODEL_MISSING')

    if not temp_jobs_absent:
        raise AuditContractError(
            'EXPORT_TEMPORARY_JOB_ALREADY_PRESENT')

    if not t120_present:
        raise AuditContractError(
            'T120_EXPORT_FILE_MISSING')

    if not t360_absent:
        raise AuditContractError(
            'T360_EXPORT_FILE_ALREADY_EXISTS_NO_OVERWRITE')

    t120_hash = file_signature(
        T120_EXPORT_PATH)[3]
    hash_match = (
        t120_hash ==
        EXPECTED_T120_EXPORT_SHA256)

    print('T120_EXPORT_SHA256=%s' % (
        t120_hash))
    print('T120_EXPORT_SHA256_MATCH=%s' % (
        yes_no(
            hash_match)))

    if not hash_match:
        raise AuditContractError(
            'T120_EXPORT_SHA256_MISMATCH')

    t120_baseline = validate_keyword_baseline(
        T120_MODEL_LABEL,
        T120_MODEL_NAME)
    t360_baseline = validate_keyword_baseline(
        T360_MODEL_LABEL,
        T360_MODEL_NAME)
    baseline_pass = (
        t120_baseline and
        t360_baseline)

    print('BOTH_NATIVE_KEYWORDBLOCK_BASELINES=%s' % (
        'PASS'
        if baseline_pass
        else
        'FAIL'))

    if not baseline_pass:
        raise AuditContractError(
            'CAE_SESSION_NOT_AT_RECOVERED_BASELINE')

    t120_results = audit_model_load_applicability(
        T120_MODEL_LABEL,
        T120_MODEL_NAME)
    t360_results = audit_model_load_applicability(
        T360_MODEL_LABEL,
        T360_MODEL_NAME)
    compare_model_load_applicability(
        t120_results,
        t360_results)

    print('T120_T360_PROVEN_LOAD_APPLICABILITY_PATTERN=PASS')
    print('ENVIRONMENT_AND_PRECONDITION_VALIDATION=PASS')
    print('ENVIRONMENT_AND_PRECONDITION_VALIDATION_END')


def create_temporary_job():
    global TEMPORARY_JOB_CREATION_ATTEMPTED
    global CREATED_TEMPORARY_JOB

    set_context(
        'CREATE_T360_TEMPORARY_MODELJOB',
        T360_MODEL_LABEL,
        T360_MODEL_NAME,
        T360_EXPORT_JOB_NAME,
        T360_EXPORT_PATH,
        'mdb.jobs',
        T360_EXPORT_JOB_NAME)

    TEMPORARY_JOB_CREATION_ATTEMPTED = True

    print('T360_TEMPORARY_MODELJOB_CREATION_BEGIN')
    print('MODEL_NAME=%s' % (
        T360_MODEL_NAME))
    print('JOB_NAME=%s' % (
        T360_EXPORT_JOB_NAME))

    job_object = mdb.Job(
        name=T360_EXPORT_JOB_NAME,
        model=T360_MODEL_NAME,
        description=(
            'Controlled T360 native canonical input export; '
            'writeInput only; no submit; no save.'),
        type=ANALYSIS)

    CREATED_TEMPORARY_JOB = True

    runtime_type = type_name(
        job_object)
    runtime_match = (
        runtime_type ==
        'ModelJob')
    name_match = (
        text_value(
            job_object.name) ==
        T360_EXPORT_JOB_NAME)
    model_match = (
        text_value(
            job_object.model) ==
        T360_MODEL_NAME)

    print('TEMPORARY_JOB_RUNTIME_TYPE=%s|EXPECTED=ModelJob|'
          'MATCH=%s' % (
              runtime_type,
              yes_no(
                  runtime_match),
          ))
    print('TEMPORARY_JOB_NAME_MATCH=%s' % (
        yes_no(
            name_match)))
    print('TEMPORARY_JOB_MODEL_MATCH=%s' % (
        yes_no(
            model_match)))
    print('T360_TEMPORARY_MODELJOB_CREATION_END')

    if (
            not runtime_match or
            not name_match or
            not model_match):

        raise AuditContractError(
            'TEMPORARY_MODELJOB_CONTRACT_MISMATCH')

    return job_object


def write_input_only(job_object):
    global WRITE_INPUT_ATTEMPTED
    global WRITE_INPUT_RETURNED

    set_context(
        'WRITE_T360_INPUT_ONLY',
        T360_MODEL_LABEL,
        T360_MODEL_NAME,
        T360_EXPORT_JOB_NAME,
        T360_EXPORT_PATH,
        'ModelJob.writeInput',
        'consistencyChecking')

    WRITE_INPUT_ATTEMPTED = True

    print('T360_WRITE_INPUT_BEGIN')
    print('JOB_NAME=%s' % (
        T360_EXPORT_JOB_NAME))
    print('CONSISTENCY_CHECKING=ON')
    print('JOB_SUBMIT_ATTEMPTED=NO')
    print('DATACHECK_ATTEMPTED=NO')

    job_object.writeInput(
        consistencyChecking=ON)

    WRITE_INPUT_RETURNED = True

    print('WRITE_INPUT_CALL_RETURNED=YES')
    print('T360_WRITE_INPUT_END')


def remove_temporary_job():
    global TEMPORARY_JOB_REMOVAL_ATTEMPTED
    global REMOVED_TEMPORARY_JOB

    set_context(
        'REMOVE_T360_TEMPORARY_MODELJOB',
        T360_MODEL_LABEL,
        T360_MODEL_NAME,
        T360_EXPORT_JOB_NAME,
        T360_EXPORT_PATH,
        'mdb.jobs',
        T360_EXPORT_JOB_NAME)

    TEMPORARY_JOB_REMOVAL_ATTEMPTED = True

    print('T360_TEMPORARY_MODELJOB_REMOVAL_BEGIN')
    print('JOB_NAME=%s' % (
        T360_EXPORT_JOB_NAME))
    print('REMOVAL_SCOPE=THIS_SCRIPT_CREATED_JOB_ONLY')

    if T360_EXPORT_JOB_NAME not in mdb.jobs.keys():
        raise AuditContractError(
            'SCRIPT_CREATED_TEMPORARY_JOB_MISSING_'
            'BEFORE_REMOVAL')

    del mdb.jobs[
        T360_EXPORT_JOB_NAME]

    removed = (
        T360_EXPORT_JOB_NAME not in
        mdb.jobs.keys())
    REMOVED_TEMPORARY_JOB = removed

    print('TEMPORARY_JOB_REMOVED=%s' % (
        yes_no(
            removed)))
    print('T360_TEMPORARY_MODELJOB_REMOVAL_END')

    if not removed:
        raise AuditContractError(
            'TEMPORARY_JOB_REMOVAL_FAILED')


def validate_t360_exported_input():
    global T360_EXPORT_RESULT

    set_context(
        'VALIDATE_T360_EXPORTED_INPUT',
        T360_MODEL_LABEL,
        T360_MODEL_NAME,
        T360_EXPORT_JOB_NAME,
        T360_EXPORT_PATH,
        'exported_input',
        'ALL')

    print('T360_EXPORTED_INPUT_VALIDATION_BEGIN')

    present = os.path.isfile(
        T360_EXPORT_PATH)
    print('OUTPUT_FILE_PRESENT=%s' % (
        yes_no(
            present)))

    if not present:
        raise AuditContractError(
            'T360_EXPORT_FILE_NOT_CREATED')

    size = os.path.getsize(
        T360_EXPORT_PATH)
    size_valid = (
        size > 0 and
        size <=
        MAX_INPUT_FILE_SIZE_BYTES)

    print('OUTPUT_FILE_SIZE_BYTES=%d' % (
        size))
    print('OUTPUT_FILE_SIZE_VALID=%s' % (
        yes_no(
            size_valid)))

    if not size_valid:
        raise AuditContractError(
            'T360_EXPORT_FILE_SIZE_INVALID')

    data = read_binary_file(
        T360_EXPORT_PATH)
    source_hash = sha256_bytes(
        data)
    lines = data.splitlines()
    counts = parse_keyword_counts(
        lines)
    named_records = parse_named_records(
        lines)
    load_records = load_keyword_records(
        lines)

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
        T360_EXPORT_JOB_NAME)
    header_model_match = (
        header_model_name ==
        T360_MODEL_NAME)

    print('OUTPUT_FILE_SHA256=%s' % (
        source_hash))
    print('OUTPUT_FILE_LINE_COUNT=%d' % (
        len(lines)))
    print('HEADER_JOB_NAME=%s|MATCH=%s' % (
        ascii_safe_text(
            header_job_name),
        yes_no(
            header_job_match),
    ))
    print('HEADER_MODEL_NAME=%s|MATCH=%s' % (
        ascii_safe_text(
            header_model_name),
        yes_no(
            header_model_match),
    ))

    fingerprint_keys = list(
        EXPECTED_T360_KEYWORD_COUNTS.keys())
    fingerprint_keys.sort()
    fingerprint_pass = True
    index = 0

    while index < len(
            fingerprint_keys):

        keyword = fingerprint_keys[
            index]
        expected = (
            EXPECTED_T360_KEYWORD_COUNTS[
                keyword])
        actual = counts.get(
            keyword,
            0)
        match = (
            actual ==
            expected)

        print('KEYWORD_FINGERPRINT_RECORD=%s|'
              'EXPECTED=%d|ACTUAL=%d|MATCH=%s' % (
                  keyword,
                  expected,
                  actual,
                  yes_no(
                      match),
              ))

        if not match:
            fingerprint_pass = False

        index += 1

    raw_cload = counts.get(
        'CLOAD',
        0)
    raw_dload = counts.get(
        'DLOAD',
        0)
    raw_dsload = counts.get(
        'DSLOAD',
        0)
    load_keyword_count_pass = (
        raw_cload == 1 and
        raw_dload == 0 and
        raw_dsload == 0)

    print('RAW_CLOAD_COUNT=%d|EXPECTED=1|MATCH=%s' % (
        raw_cload,
        yes_no(
            raw_cload == 1),
    ))
    print('RAW_DLOAD_COUNT=%d|EXPECTED=0|MATCH=%s' % (
        raw_dload,
        yes_no(
            raw_dload == 0),
    ))
    print('RAW_DSLOAD_COUNT=%d|EXPECTED=0|MATCH=%s' % (
        raw_dsload,
        yes_no(
            raw_dsload == 0),
    ))

    name_map = {}
    named_index = 0

    while named_index < len(
            named_records):

        record = named_records[
            named_index]
        name = record[
            'name']

        if name not in name_map:
            name_map[
                name] = []

        name_map[
            name].append(
                record)
        named_index += 1

    load1_count = len(
        name_map.get(
            'Load-1',
            []))
    load2_candidates = name_map.get(
        'Load-2',
        [])
    load3_count = len(
        name_map.get(
            'Load-3',
            []))
    load2_unique = (
        len(load2_candidates) == 1)
    load2_keyword = 'NONE'
    load2_semantic = False

    if load2_unique:
        keyword_record = load2_candidates[
            0][
                'keyword_record']

        if keyword_record is not None:
            load2_keyword = keyword_record[
                'keyword']

    cload_records = []
    load_record_index = 0

    while load_record_index < len(
            load_records):

        record = load_records[
            load_record_index]

        if record[
                'keyword'] == 'CLOAD':

            cload_records.append(
                record)

        load_record_index += 1

    if len(cload_records) == 1:
        load2_semantic = (
            cforce_data_semantic_match(
                cload_records[0]))

    named_load_contract = (
        load1_count == 0 and
        load2_unique and
        load2_keyword == 'CLOAD' and
        load3_count == 0 and
        load2_semantic)

    print('NAMED_OBJECT_COMMENT_RECORD_COUNT=%d' % (
        len(named_records)))
    print('LOAD_1_NAMED_RECORD_COUNT=%d|EXPECTED=0|MATCH=%s' % (
        load1_count,
        yes_no(
            load1_count == 0),
    ))
    print('LOAD_2_NAMED_RECORD_COUNT=%d|EXPECTED=1|MATCH=%s' % (
        len(load2_candidates),
        yes_no(
            load2_unique),
    ))
    print('LOAD_2_NEXT_KEYWORD=%s|EXPECTED=CLOAD|MATCH=%s' % (
        load2_keyword,
        yes_no(
            load2_keyword ==
            'CLOAD'),
    ))
    print('LOAD_2_CLOAD_DATA_SEMANTIC_MATCH=%s' % (
        yes_no(
            load2_semantic)))
    print('LOAD_3_NAMED_RECORD_COUNT=%d|EXPECTED=0|MATCH=%s' % (
        load3_count,
        yes_no(
            load3_count == 0),
    ))

    full_contract = (
        header_job_match and
        header_model_match and
        fingerprint_pass and
        load_keyword_count_pass and
        named_load_contract)

    print('STRUCTURAL_KEYWORD_FINGERPRINT=%s' % (
        'PASS'
        if fingerprint_pass
        else
        'FAIL'))
    print('T360_CLOAD_ONLY_SOURCE_CONTRACT=%s' % (
        'PASS'
        if (
            load_keyword_count_pass and
            named_load_contract)
        else
        'FAIL'))
    print('T360_EXPORTED_INPUT_FULL_CONTRACT=%s' % (
        yes_no(
            full_contract)))
    print('T360_EXPORTED_INPUT_VALIDATION_END')

    T360_EXPORT_RESULT = {
        'path':
            T360_EXPORT_PATH,
        'sha256':
            source_hash,
        'size':
            size,
        'line_count':
            len(lines),
        'fingerprint_pass':
            fingerprint_pass,
        'load_source_pass':
            (
                load_keyword_count_pass and
                named_load_contract),
        'full_contract':
            full_contract,
    }

    if not full_contract:
        raise AuditContractError(
            'T360_EXPORTED_INPUT_REQUIRED_CONTRACT_'
            'NOT_CLOSED')

    return T360_EXPORT_RESULT


def cleanup_script_created_job():
    global TEMPORARY_JOB_REMOVAL_ATTEMPTED
    global REMOVED_TEMPORARY_JOB

    print('T360_TEMPORARY_JOB_FAILURE_CLEANUP_BEGIN')

    cleanup_pass = True

    if (
            CREATED_TEMPORARY_JOB and
            not REMOVED_TEMPORARY_JOB):

        TEMPORARY_JOB_REMOVAL_ATTEMPTED = True

        if T360_EXPORT_JOB_NAME in mdb.jobs.keys():
            try:
                del mdb.jobs[
                    T360_EXPORT_JOB_NAME]
            except Exception:
                cleanup_pass = False
                print('FAILURE_CLEANUP_JOB_REMOVED=NO')
                print('FAILURE_CLEANUP_TRACEBACK_BEGIN')
                traceback.print_exc()
                print('FAILURE_CLEANUP_TRACEBACK_END')
            else:
                REMOVED_TEMPORARY_JOB = (
                    T360_EXPORT_JOB_NAME not in
                    mdb.jobs.keys())
                print('FAILURE_CLEANUP_JOB_REMOVED=%s' % (
                    yes_no(
                        REMOVED_TEMPORARY_JOB)))

                if not REMOVED_TEMPORARY_JOB:
                    cleanup_pass = False
        else:
            REMOVED_TEMPORARY_JOB = True
            print('FAILURE_CLEANUP_JOB_ALREADY_ABSENT=YES')

    print('T360_TEMPORARY_JOB_FAILURE_CLEANUP=%s' % (
        'PASS'
        if cleanup_pass
        else
        'FAIL'))
    print('T360_TEMPORARY_JOB_FAILURE_CLEANUP_END')

    return cleanup_pass


def compare_nonkeyword_and_job_invariants(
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
            'T120_NONKEYWORD_STATE_UNCHANGED',
            before_snapshot[
                't120_nonkeyword'] ==
            after_snapshot[
                't120_nonkeyword'],
        ),
        (
            'T360_NONKEYWORD_STATE_UNCHANGED',
            before_snapshot[
                't360_nonkeyword'] ==
            after_snapshot[
                't360_nonkeyword'],
        ),
        (
            'T120_KEYWORDBLOCK_UNCHANGED',
            before_snapshot[
                't120_keyword'] ==
            after_snapshot[
                't120_keyword'],
        ),
        (
            'T120_EXPORT_FILE_UNCHANGED',
            before_snapshot[
                't120_export'] ==
            after_snapshot[
                't120_export'],
        ),
    )

    all_pass = True
    index = 0

    print('CORE_NONKEYWORDBLOCK_INVARIANTS_BEGIN')

    while index < len(checks):
        print('%s=%s' % (
            checks[index][0],
            yes_no(
                checks[index][1]),
        ))

        if not checks[index][1]:
            all_pass = False

        index += 1

    print('CORE_NONKEYWORDBLOCK_INVARIANTS=%s' % (
        'PASS'
        if all_pass
        else
        'FAIL'))
    print('CORE_NONKEYWORDBLOCK_INVARIANTS_END')

    return all_pass


def evaluate_t360_keywordblock_side_effect(
        before_snapshot,
        after_snapshot):

    before = before_snapshot[
        't360_keyword']
    after = after_snapshot[
        't360_keyword']
    changed = (
        before != after)

    print('T360_KEYWORDBLOCK_SIDE_EFFECT_BEGIN')
    print('BEFORE_EDITED=%s' % (
        before[
            'edited_text']))
    print('AFTER_EDITED=%s' % (
        after[
            'edited_text']))
    print('BEFORE_LAST_SYNCH_COUNT=%.12g' % (
        before[
            'last_synch_count']))
    print('AFTER_LAST_SYNCH_COUNT=%.12g' % (
        after[
            'last_synch_count']))
    print('BEFORE_SIEBLOCK_COUNT=%d' % (
        before[
            'sieblock_count']))
    print('AFTER_SIEBLOCK_COUNT=%d' % (
        after[
            'sieblock_count']))
    print('BEFORE_SEQUENCE_SHA256=%s' % (
        before[
            'sequence_sha256']))
    print('AFTER_SEQUENCE_SHA256=%s' % (
        after[
            'sequence_sha256']))
    print('BEFORE_CLOAD_DLOAD_DSLOAD=%d;%d;%d' % (
        before[
            'cload_count'],
        before[
            'dload_count'],
        before[
            'dsload_count'],
    ))
    print('AFTER_CLOAD_DLOAD_DSLOAD=%d;%d;%d' % (
        after[
            'cload_count'],
        after[
            'dload_count'],
        after[
            'dsload_count'],
    ))
    print('T360_KEYWORDBLOCK_CHANGED_AFTER_WRITEINPUT=%s' % (
        yes_no(
            changed)))
    print('T360_KEYWORDBLOCK_PERSISTENCE_AUTHORIZED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('CAE_REOPEN_WITHOUT_SAVE_REQUIRED=%s' % (
        yes_no(
            WRITE_INPUT_RETURNED)))
    print('T360_KEYWORDBLOCK_SIDE_EFFECT_END')

    return True


def evaluate_input_file_mutation(
        before_snapshot,
        after_snapshot):

    before_records = {}
    after_records = {}

    index = 0

    while index < len(
            before_snapshot[
                'input_inventory']):

        record = before_snapshot[
            'input_inventory'][index]
        before_records[
            record[0]] = (
                record[1],
                record[2],
            )
        index += 1

    index = 0

    while index < len(
            after_snapshot[
                'input_inventory']):

        record = after_snapshot[
            'input_inventory'][index]
        after_records[
            record[0]] = (
                record[1],
                record[2],
            )
        index += 1

    before_paths = set(
        before_records.keys())
    after_paths = set(
        after_records.keys())
    added = sorted(
        after_paths -
        before_paths)
    removed = sorted(
        before_paths -
        after_paths)
    changed_existing = []

    shared = sorted(
        before_paths &
        after_paths)
    index = 0

    while index < len(shared):
        path_name = shared[
            index]

        if (
                before_records[
                    path_name] !=
                after_records[
                    path_name]):

            changed_existing.append(
                path_name)

        index += 1

    authorized_path = normalize_path(
        T360_EXPORT_PATH)
    no_removed = (
        len(removed) == 0)
    no_changed_existing = (
        len(changed_existing) == 0)
    t360_present = (
        after_snapshot[
            't360_export'][1])

    if WRITE_INPUT_RETURNED:
        authorized_addition_scope = (
            added == [
                authorized_path] and
            t360_present)
    else:
        authorized_addition_scope = (
            len(added) == 0 and
            not t360_present)

    if T360_EXPORT_RESULT is None:
        t360_contract_hash_match = None
    else:
        t360_contract_hash_match = (
            after_snapshot[
                't360_export'][3] ==
            T360_EXPORT_RESULT[
                'sha256'])

    print('AUTHORIZED_INPUT_FILE_MUTATION_BEGIN')
    print('WRITE_INPUT_RETURNED=%s' % (
        yes_no(
            WRITE_INPUT_RETURNED)))
    print('ADDED_INPUT_FILE_COUNT=%d' % (
        len(added)))

    index = 0

    while index < len(added):
        print('ADDED_INPUT_FILE=%d|PATH=%s|AUTHORIZED=%s' % (
            index,
            added[index],
            yes_no(
                added[index] ==
                authorized_path),
        ))
        index += 1

    print('REMOVED_INPUT_FILE_COUNT=%d' % (
        len(removed)))
    print('CHANGED_EXISTING_INPUT_FILE_COUNT=%d' % (
        len(changed_existing)))
    print('AUTHORIZED_ADDITION_SCOPE=%s' % (
        yes_no(
            authorized_addition_scope)))
    print('NO_INPUT_FILE_REMOVED=%s' % (
        yes_no(
            no_removed)))
    print('NO_EXISTING_INPUT_FILE_CHANGED=%s' % (
        yes_no(
            no_changed_existing)))
    print('T360_OUTPUT_PRESENT=%s' % (
        yes_no(
            t360_present)))

    if t360_contract_hash_match is None:
        print('T360_OUTPUT_HASH_MATCHES_VALIDATION='
              'NOT_AVAILABLE_EXPORT_VALIDATION_NOT_COMPLETED')
    else:
        print('T360_OUTPUT_HASH_MATCHES_VALIDATION=%s' % (
            yes_no(
                t360_contract_hash_match)))

    mutation_scope_pass = (
        authorized_addition_scope and
        no_removed and
        no_changed_existing)

    print('AUTHORIZED_INPUT_FILE_MUTATION_SCOPE=%s' % (
        'PASS'
        if mutation_scope_pass
        else
        'FAIL'))
    print('AUTHORIZED_INPUT_FILE_MUTATION_END')

    return mutation_scope_pass


def print_header():
    print('MODULE_6_T360_NATIVE_CANONICAL_INPUT_'
          'CONTROLLED_EXPORT_REV2_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('SCRIPT_GENERATION_AUTHORIZATION_SOURCE=%s' % (
        SCRIPT_GENERATION_AUTHORIZATION_SOURCE))
    print('USER_EXPLICIT_RUN_AUTHORIZATION_REQUIRED=%s' % (
        yes_no(
            USER_EXPLICIT_RUN_AUTHORIZATION_REQUIRED)))
    print('AUTHORIZED_MODEL=%s' % (
        T360_MODEL_NAME))
    print('AUTHORIZED_OUTPUT_FILE=%s' % (
        T360_EXPORT_PATH))
    print('PREEXISTING_T120_CANONICAL_SOURCE=%s' % (
        T120_EXPORT_PATH))
    print('EXPECTED_T120_SOURCE_SHA256=%s' % (
        EXPECTED_T120_EXPORT_SHA256))
    print('EXPECTED_T360_LOAD_SOURCE='
          'Load-2_CLOAD_ONLY;RAW_CLOAD_1;'
          'RAW_DLOAD_0;RAW_DSLOAD_0')
    print('CONSISTENCY_CHECKING=ON')
    print('JOB_SUBMIT_AUTHORIZED=NO')
    print('DATACHECK_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('MDB_SAVE_AUTHORIZED=NO')
    print('MODEL_MODIFICATION_AUTHORIZED=NO')
    print('EXISTING_JOB_MODIFICATION_AUTHORIZED=NO')
    print('EXISTING_FILE_OVERWRITE_AUTHORIZED=NO')
    print('FILE_DELETE_AUTHORIZED=NO')
    print('FILE_RENAME_AUTHORIZED=NO')
    print('WORKING_DIRECTORY_CHANGE_AUTHORIZED=NO')
    print('T360_KEYWORDBLOCK_IN_MEMORY_SIDE_EFFECT='
          'ALLOWED_ONLY_WITH_CLOSE_WITHOUT_SAVE_RECOVERY')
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
    print('WRITE_INPUT_RETURNED=%s' % (
        yes_no(
            WRITE_INPUT_RETURNED)))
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
    print('WORKING_DIRECTORY_CHANGE_ATTEMPTED=%s' % (
        yes_no(
            WORKING_DIRECTORY_CHANGE_ATTEMPTED)))
    print('FILE_DELETE_ATTEMPTED=%s' % (
        yes_no(
            FILE_DELETE_ATTEMPTED)))
    print('FILE_RENAME_ATTEMPTED=%s' % (
        yes_no(
            FILE_RENAME_ATTEMPTED)))
    print('FILE_OVERWRITE_ATTEMPTED=%s' % (
        yes_no(
            FILE_OVERWRITE_ATTEMPTED)))
    print('CONTROLLED_ACTION_FLAGS_END')


def print_failure_context():
    print('MODULE_6_T360_NATIVE_CANONICAL_INPUT_'
          'CONTROLLED_EXPORT_REV2_FAILED')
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
    print('FAILED_OBJECT_KEY=%s' % (
        CURRENT_OBJECT_KEY))
    print('FAILED_MEMBER_NAME=%s' % (
        CURRENT_MEMBER_NAME))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()

    before_snapshot = None
    operation_error = None

    try:
        validate_environment_and_preconditions()

        set_context(
            'CAPTURE_PRE_EXPORT_SNAPSHOT',
            'BOTH_NATIVE_MODELS',
            'T120_AND_T360_NATIVE',
            T360_EXPORT_JOB_NAME,
            T360_EXPORT_PATH,
            'snapshot',
            'before')
        before_snapshot = capture_snapshot()

        job_object = create_temporary_job()
        write_input_only(
            job_object)
        validate_t360_exported_input()
        remove_temporary_job()

    except Exception:
        operation_error = True
        print_failure_context()

    cleanup_pass = cleanup_script_created_job()

    if before_snapshot is None:
        print('FINAL_SNAPSHOT_EVALUATED=NO')
        nonkeyword_invariants_pass = (
            not TEMPORARY_JOB_CREATION_ATTEMPTED and
            not WRITE_INPUT_ATTEMPTED)
        keyword_side_effect_contract_pass = (
            not WRITE_INPUT_ATTEMPTED)
        input_mutation_pass = (
            not WRITE_INPUT_ATTEMPTED)
    else:
        set_context(
            'CAPTURE_POST_EXPORT_SNAPSHOT',
            'BOTH_NATIVE_MODELS',
            'T120_AND_T360_NATIVE',
            T360_EXPORT_JOB_NAME,
            T360_EXPORT_PATH,
            'snapshot',
            'after')
        after_snapshot = capture_snapshot()
        print('FINAL_SNAPSHOT_EVALUATED=YES')

        nonkeyword_invariants_pass = (
            compare_nonkeyword_and_job_invariants(
                before_snapshot,
                after_snapshot))
        keyword_side_effect_contract_pass = (
            evaluate_t360_keywordblock_side_effect(
                before_snapshot,
                after_snapshot))

        input_mutation_pass = (
            evaluate_input_file_mutation(
                before_snapshot,
                after_snapshot))

    print_action_flags()

    prohibited_actions_pass = (
        not JOB_SUBMIT_ATTEMPTED and
        not DATACHECK_ATTEMPTED and
        not KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED and
        not MDB_SAVE_ATTEMPTED and
        not MODEL_MODIFICATION_ATTEMPTED and
        not NONJOB_REPOSITORY_MODIFICATION_ATTEMPTED and
        not WORKING_DIRECTORY_CHANGE_ATTEMPTED and
        not FILE_DELETE_ATTEMPTED and
        not FILE_RENAME_ATTEMPTED and
        not FILE_OVERWRITE_ATTEMPTED)

    print('PROHIBITED_ACTIONS_NOT_ATTEMPTED=%s' % (
        yes_no(
            prohibited_actions_pass)))
    print('TEMPORARY_JOB_CLEANUP=%s' % (
        'PASS'
        if cleanup_pass
        else
        'FAIL'))
    print('T360_KEYWORDBLOCK_SIDE_EFFECT_CONTRACT=%s' % (
        'PASS_WITH_CLOSE_WITHOUT_SAVE_RECOVERY'
        if keyword_side_effect_contract_pass
        else
        'FAIL'))

    safety_pass = (
        cleanup_pass and
        nonkeyword_invariants_pass and
        keyword_side_effect_contract_pass and
        input_mutation_pass and
        prohibited_actions_pass)

    print('CONTROLLED_EXPORT_SAFETY_CONTRACT=%s' % (
        'PASS_WITH_CAE_REOPEN_REQUIRED'
        if safety_pass
        else
        'FAIL'))

    if operation_error is not None:
        print('T360_NATIVE_CANONICAL_EXPORT_OPERATION=FAILED')
        print('CAE_REOPEN_WITHOUT_SAVE_REQUIRED=%s' % (
            yes_no(
                WRITE_INPUT_RETURNED)))
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'RUN_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if safety_pass:
            print('SCRIPT_END=NORMAL_AFTER_CONTROLLED_'
                  'EXPORT_FAILURE_WITH_CAE_RECOVERY_REQUIRED')
        else:
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')

        return

    full_contract = (
        T360_EXPORT_RESULT is not None and
        T360_EXPORT_RESULT[
            'full_contract'])

    if (
            safety_pass and
            full_contract):

        print('T360_CANONICAL_NATIVE_SOURCE=%s|'
              'SHA256=%s|SIZE_BYTES=%d|'
              'LINE_COUNT=%d|'
              'STRUCTURAL_FINGERPRINT=PASS|'
              'LOAD_SOURCE_CLOSURE=PASS|'
              'FULL_CONTRACT=YES' % (
                  T360_EXPORT_RESULT[
                      'path'],
                  T360_EXPORT_RESULT[
                      'sha256'],
                  T360_EXPORT_RESULT[
                      'size'],
                  T360_EXPORT_RESULT[
                      'line_count'],
              ))
        print('T360_NATIVE_CANONICAL_EXPORT_OPERATION=PASS')
        print('BOTH_NATIVE_CANONICAL_EXTERNAL_SOURCES='
              'AVAILABLE')
        print('CAE_REOPEN_WITHOUT_SAVE_REQUIRED=YES')
        print('NEXT_REQUIRED_MANUAL_ACTION='
              'CLOSE_CURRENT_CAE_WITHOUT_SAVE_AND_'
              'REOPEN_EXACT_GS_BOUNDARY_CAE')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=YES')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'RUN_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('MODULE_6_T360_NATIVE_CANONICAL_INPUT_'
              'CONTROLLED_EXPORT_REV2_COMPLETED')
        print('SCRIPT_END=NORMAL')
    else:
        print('T360_NATIVE_CANONICAL_EXPORT_OPERATION=FAILED')
        print('CAE_REOPEN_WITHOUT_SAVE_REQUIRED=%s' % (
            yes_no(
                WRITE_INPUT_RETURNED)))
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'GENERATION_AUTHORIZED=NO')
        print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
              'RUN_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if safety_pass:
            print('SCRIPT_END=NORMAL_AFTER_CONTROLLED_'
                  'EXPORT_CONTRACT_FAILURE')
        else:
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')


main()

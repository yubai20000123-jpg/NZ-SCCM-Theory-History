# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import re
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_LOAD_OUTPUT_SOURCE_'
    'CLOSURE_AUDIT_REV2.py')
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_M6_LOAD_OUTPUT_SOURCE_CLOSURE_R2_'
    'CANONICAL_NATIVE_APPLICABILITY_BOUNDARY_STATE_FIX')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')

T120_NATIVE_CANONICAL_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp')
T120_NATIVE_CANONICAL_INPUT_SHA256 = (
    '38a6c82fce9fce7d85134bafe9595bb4'
    '164527eddba452990fd7207de850c173')

T360_NATIVE_CANONICAL_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp')
T360_NATIVE_CANONICAL_INPUT_SHA256 = (
    'bf5c21d85c52ee5c67d926ea9b144f7'
    '263c34191b03aa8daf064258e8014f8d1')

T360_ANALYSIS_CANONICAL_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\Job_UCFT_T360_GS_EXPLICIT.inp')
T360_ANALYSIS_CANONICAL_INPUT_SHA256 = (
    '3468bc298654d681b94485ed0e9367e95'
    'a72825d98aaa3c3292cbdc8d78ce7d4')

CANONICAL_SOURCE_FILES = {
    'T120_NATIVE': {
        'path':
            T120_NATIVE_CANONICAL_INPUT_PATH,
        'sha256':
            T120_NATIVE_CANONICAL_INPUT_SHA256,
        'route':
            'CANONICAL_NATIVE_EXTERNAL_INPUT',
    },
    'T360_NATIVE': {
        'path':
            T360_NATIVE_CANONICAL_INPUT_PATH,
        'sha256':
            T360_NATIVE_CANONICAL_INPUT_SHA256,
        'route':
            'CANONICAL_NATIVE_EXTERNAL_INPUT',
    },
    'T360_ANALYSIS': {
        'path':
            T360_ANALYSIS_CANONICAL_INPUT_PATH,
        'sha256':
            T360_ANALYSIS_CANONICAL_INPUT_SHA256,
        'route':
            'CANONICAL_ANALYSIS_EXTERNAL_INPUT',
    },
}

EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES = {
    'T120_NATIVE': {
        'edited':
            '1',
        'last_synch_count':
            1785628349.41,
        'last_synch_tolerance':
            0.1,
        'sieblock_count':
            703,
        'sequence_sha256':
            'ccf75506e581a5cd08d6dabfd5e0c303'
            '2aae0dbb0db8902b80f23fd18a7e6375',
        'cload_count':
            1,
        'dload_count':
            0,
        'dsload_count':
            0,
    },
    'T360_NATIVE': {
        'edited':
            '1',
        'last_synch_count':
            1785633564.41,
        'last_synch_tolerance':
            0.1,
        'sieblock_count':
            703,
        'sequence_sha256':
            '2a16132ead2c7715676ce4ed1bf03866f'
            '8369e9dcee06cd40450ff9f5b1c119b',
        'cload_count':
            1,
        'dload_count':
            0,
        'dsload_count':
            0,
    },
}

MODEL_TARGETS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'CANONICAL_NATIVE_EXTERNAL_INPUT',
        703,
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        'CANONICAL_NATIVE_EXTERNAL_INPUT',
        703,
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        'KEYWORDBLOCK',
        762,
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        'CANONICAL_ANALYSIS_EXTERNAL_INPUT',
        0,
    ),
)

EXPECTED_NATIVE_LOAD_REGIONS = {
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

EXPECTED_NATIVE_LOAD_RUNTIME_TYPES = {
    'Load-1': 'Gravity',
    'Load-2': 'ConcentratedForce',
    'Load-3': 'Pressure',
}

EXPECTED_NATIVE_LOAD_STATE_RUNTIME_TYPES = {
    'Load-1': 'GravityState',
    'Load-2': 'ConcentratedForceState',
    'Load-3': 'PressureState',
}

EXPECTED_NATIVE_LOAD_KEYS = (
    'Load-1',
    'Load-2',
    'Load-3',
)

EXPECTED_NATIVE_CFORCE_VALUES = {
    'cf1': 0.0,
    'cf2': 0.0,
    'cf3': 1.0,
    'cf1State': 'UNSET',
    'cf2State': 'UNSET',
    'cf3State': 'SET',
    'amplitude': '',
    'amplitudeState': 'UNSET',
}

EXPECTED_NATIVE_INACTIVE_TOKEN = (
    'VALUEERROR_NOT_PRESENT_DISABLED_OR_'
    'NOT_ACTIVE_IN_SPECIFIED_STEP')

NUMERIC_TOLERANCE = 1.0e-12

EXPECTED_MODEL_INVENTORY = {
    'T120_NATIVE': {
        'amplitudes': {
            'SmoothStepAmplitude': 1,
        },
        'boundaryConditions': {
            'DisplacementBC': 6,
        },
        'loads': {
            'ConcentratedForce': 1,
            'Gravity': 1,
            'Pressure': 1,
        },
        'steps': {
            'BuckleStep': 1,
            'InitialStep': 1,
        },
        'fieldOutputRequests': {
            'FieldOutputRequest': 1,
        },
        'historyOutputRequests': {
            'HistoryOutputRequest': 3,
        },
    },
    'T360_NATIVE': {
        'amplitudes': {
            'SmoothStepAmplitude': 1,
        },
        'boundaryConditions': {
            'DisplacementBC': 6,
        },
        'loads': {
            'ConcentratedForce': 1,
            'Gravity': 1,
            'Pressure': 1,
        },
        'steps': {
            'BuckleStep': 1,
            'InitialStep': 1,
        },
        'fieldOutputRequests': {
            'FieldOutputRequest': 1,
        },
        'historyOutputRequests': {
            'HistoryOutputRequest': 3,
        },
    },
    'T120_ANALYSIS': {
        'amplitudes': {
            'SmoothStepAmplitude': 1,
        },
        'boundaryConditions': {
            'DisplacementBC': 10,
        },
        'loads': {},
        'steps': {
            'ExplicitDynamicsStep': 1,
            'InitialStep': 1,
        },
        'fieldOutputRequests': {
            'FieldOutputRequest': 1,
        },
        'historyOutputRequests': {
            'HistoryOutputRequest': 3,
        },
    },
    'T360_ANALYSIS': {
        'amplitudes': {
            'SmoothStepAmplitude': 1,
        },
        'boundaryConditions': {
            'DisplacementBC': 84,
        },
        'loads': {},
        'steps': {
            'ExplicitDynamicsStep': 1,
            'InitialStep': 1,
        },
        'fieldOutputRequests': {
            'FieldOutputRequest': 3,
        },
        'historyOutputRequests': {
            'HistoryOutputRequest': 3,
        },
    },
}

MODEL_REPOSITORY_NAMES = (
    'amplitudes',
    'boundaryConditions',
    'loads',
    'steps',
    'fieldOutputRequests',
    'historyOutputRequests',
)

SOURCE_CAPTURE_KEYWORDS = (
    'AMPLITUDE',
    'BOUNDARY',
    'BUCKLE',
    'BULK VISCOSITY',
    'CLOAD',
    'CONTACT OUTPUT',
    'DLOAD',
    'DSLOAD',
    'DYNAMIC',
    'ELEMENT FILE',
    'ELEMENT OUTPUT',
    'ELEMENT PRINT',
    'EL FILE',
    'EL PRINT',
    'ENERGY OUTPUT',
    'FIELD OUTPUT',
    'FIXED MASS SCALING',
    'HISTORY OUTPUT',
    'MODAL OUTPUT',
    'NODE FILE',
    'NODE OUTPUT',
    'NODE PRINT',
    'OUTPUT',
    'RESTART',
    'STEP',
    'VARIABLE MASS SCALING',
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
    'CONTACT OUTPUT',
    'ENERGY OUTPUT',
    'MODAL OUTPUT',
    'NODE PRINT',
    'ELEMENT PRINT',
    'EL PRINT',
    'NODE FILE',
    'ELEMENT FILE',
    'EL FILE',
    'RESTART',
)

ALLOWED_BC_STATE_STATUS = (
    'CREATED',
    'DEACTIVATED',
    'INSTANCE_NOT_APPLICABLE',
    'MODIFIED',
    'MODIFIED_FROM_BASE_STATE',
    'NO_CHANGE',
    'NOT_YET_ACTIVE',
    'PROPAGATED',
    'PROPAGATED_FROM_BASE_STATE',
)

ALLOWED_LOAD_STATE_STATUS = (
    'CREATED',
    'DEACTIVATED',
    'MODIFIED',
    'MODIFIED_FROM_BASE_STATE',
    'NO_CHANGE',
    'PROPAGATED',
    'PROPAGATED_FROM_BASE_STATE',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MEMBER = 'NONE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL = 'NONE'
CURRENT_STEP = 'NONE'
CURRENT_REPOSITORY = 'NONE'
CURRENT_OBJECT_KEY = 'NONE'
CURRENT_SOURCE_ROUTE = 'NONE'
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
        member,
        object_type,
        model_name,
        step_name,
        repository_name,
        object_key,
        source_route,
        source_index):

    global CURRENT_STAGE
    global CURRENT_MEMBER
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL
    global CURRENT_STEP
    global CURRENT_REPOSITORY
    global CURRENT_OBJECT_KEY
    global CURRENT_SOURCE_ROUTE
    global CURRENT_SOURCE_INDEX

    CURRENT_STAGE = stage
    CURRENT_MEMBER = member
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL = model_name
    CURRENT_STEP = step_name
    CURRENT_REPOSITORY = repository_name
    CURRENT_OBJECT_KEY = object_key
    CURRENT_SOURCE_ROUTE = source_route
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
            str(value)))


def sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort(
        key=str)
    return tuple(keys)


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


def count_text(counts):
    if not counts:
        return 'NONE'

    keys = list(counts.keys())
    keys.sort()
    values = []
    index = 0

    while index < len(keys):
        key = keys[index]
        values.append(
            '%s=%d' % (
                key,
                counts[key],
            ))
        index += 1

    return ';'.join(values)


def type_count_map(repository):
    counts = {}
    keys = sorted_keys(repository)
    index = 0

    while index < len(keys):
        runtime_type = type_name(
            repository[keys[index]])
        counts[runtime_type] = (
            counts.get(
                runtime_type,
                0) + 1)
        index += 1

    return counts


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


def file_signature(file_path):
    stream = open(
        file_path,
        'rb')

    try:
        data = stream.read()
    finally:
        stream.close()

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


def keyword_name_from_block_line(line):
    value = line.strip()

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


def keyword_block_exact_snapshot(model):
    blocks = model.keywordBlock.sieBlocks
    digest = hashlib.sha256()
    keyword_counts = {}
    index = 0

    while index < len(blocks):
        block_bytes = value_bytes(
            blocks[index])
        digest.update(
            str(len(block_bytes)).encode(
                'ascii'))
        digest.update(
            b':')
        digest.update(
            block_bytes)
        digest.update(
            b'\n')

        try:
            block_text = block_bytes.decode(
                'utf-8')
        except UnicodeDecodeError:
            block_text = block_bytes.decode(
                'latin-1')

        lines = block_text.splitlines()
        line_index = 0

        while line_index < len(lines):
            keyword = keyword_name_from_block_line(
                lines[line_index])

            if keyword:
                keyword_counts[
                    keyword] = (
                        keyword_counts.get(
                            keyword,
                            0) + 1)

            line_index += 1

        index += 1

    return {
        'edited':
            str(
                model.keywordBlock.edited),
        'last_synch_count':
            float(
                model.keywordBlock.lastSynchCount),
        'sieblock_count':
            len(blocks),
        'sequence_sha256':
            digest.hexdigest(),
        'cload_count':
            keyword_counts.get(
                'CLOAD',
                0),
        'dload_count':
            keyword_counts.get(
                'DLOAD',
                0),
        'dsload_count':
            keyword_counts.get(
                'DSLOAD',
                0),
    }


def canonical_source_file_signatures():
    labels = list(
        CANONICAL_SOURCE_FILES.keys())
    labels.sort()
    records = []
    index = 0

    while index < len(labels):
        label = labels[index]
        spec = CANONICAL_SOURCE_FILES[
            label]
        records.append(
            (
                label,
                normalize_path(
                    spec[
                        'path']),
                file_signature(
                    spec[
                        'path']),
            ))
        index += 1

    return tuple(records)


def model_repository(
        model,
        repository_name):

    if repository_name == 'amplitudes':
        return model.amplitudes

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


def step_state_repository_signature(
        step_object):

    return (
        repository_signature(
            step_object.boundaryConditionStates),
        repository_signature(
            step_object.loadStates),
        repository_signature(
            step_object.interactionStates),
    )


def boundary_condition_snapshot(
        repository):

    keys = sorted_keys(repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        value = repository[key]
        records.append(
            (
                str(key),
                type_qualified_name(value),
                str(value.name),
                str(value.distributionType),
                str(value.fixed),
                str(value.fieldName),
                str(value.category),
                str(value.region),
                str(value.localCsys),
            ))
        index += 1

    return tuple(records)


def amplitude_snapshot(
        repository):

    keys = sorted_keys(repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        value = repository[key]
        records.append(
            (
                str(key),
                type_qualified_name(value),
                str(value.name),
                str(value.timeSpan),
                str(value.data),
            ))
        index += 1

    return tuple(records)


def step_snapshot(
        repository):

    keys = sorted_keys(repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        value = repository[key]
        records.append(
            (
                str(key),
                type_qualified_name(value),
                str(value.name),
                str(value.procedureType),
                str(value.suppressed),
                str(value.explicit),
                str(value.perturbation),
                str(value.nonmechanical),
                step_state_repository_signature(
                    value),
            ))
        index += 1

    return tuple(records)


def capture_snapshot():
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
        model = mdb.models[
            model_name]
        assembly = model.rootAssembly

        model_records.append(
            (
                model_label,
                model_name,
                amplitude_snapshot(
                    model.amplitudes),
                boundary_condition_snapshot(
                    model.boundaryConditions),
                repository_signature(
                    model.loads),
                step_snapshot(
                    model.steps),
                repository_signature(
                    model.fieldOutputRequests),
                repository_signature(
                    model.historyOutputRequests),
                repository_signature(
                    assembly.sets),
                repository_signature(
                    assembly.allSets),
                repository_signature(
                    assembly.allInternalSets),
                keyword_block_signature(
                    model.keywordBlock),
            ))

        target_index += 1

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
        'model_records':
            tuple(model_records),
        'canonical_source_files':
            canonical_source_file_signatures(),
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
            'AUDITED_MODEL_ASSEMBLY_AND_STATE_'
            'REPOSITORIES_UNCHANGED',
            before_snapshot[
                'model_records'] ==
            after_snapshot[
                'model_records'],
        ),
        (
            'ALL_CANONICAL_SOURCE_FILES_UNCHANGED',
            before_snapshot[
                'canonical_source_files'] ==
            after_snapshot[
                'canonical_source_files'],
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


def identifier_normalized(
        value):

    return str(
        value).strip().upper()


def assembly_prefix_normalized(
        value):

    normalized = identifier_normalized(
        value)

    if normalized.startswith(
            'ASSEMBLY_'):
        return normalized[
            len('ASSEMBLY_'):]

    return normalized


def name_variants(
        value):

    normalized = identifier_normalized(
        value)
    variants = [
        normalized,
    ]

    if normalized.endswith('-1'):
        variants.append(
            normalized[:-2])
    else:
        variants.append(
            normalized + '-1')

    return tuple(variants)


def name_compatible(
        repository_name,
        source_name):

    repository_variants = (
        name_variants(
            repository_name))
    source_variants = (
        name_variants(
            source_name))
    repository_index = 0

    while repository_index < len(
            repository_variants):

        source_index = 0

        while source_index < len(
                source_variants):

            if (
                repository_variants[
                    repository_index] ==
                source_variants[
                    source_index]
            ):
                return True

            source_index += 1

        repository_index += 1

    return False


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


def keyword_parameters(keyword_line):
    parts = keyword_line.split(',')
    parameters = {}
    flags = []
    index = 1

    while index < len(parts):
        item = parts[index].strip()

        if item:
            pair = item.split(
                '=',
                1)

            if len(pair) == 2:
                parameters[
                    pair[0].strip().upper()] = (
                        pair[1].strip())
            else:
                flags.append(
                    item.upper())

        index += 1

    return (
        parameters,
        tuple(flags),
    )


def source_data_lines(
        lines,
        keyword_index):

    result = []
    index = keyword_index + 1

    while index < len(lines):
        value = lines[index].strip()

        if value.startswith('*'):
            break

        if (
                value and
                not value.startswith('**')
        ):
            result.append(value)

        index += 1

    return tuple(result)


def preceding_comments(
        lines,
        keyword_index):

    start = keyword_index

    while (
        start > 0 and
        lines[start - 1].
        lstrip().startswith('**')
    ):
        start -= 1

    return tuple(
        lines[start:keyword_index])


def source_object_name_from_comments(
        comments):

    index = len(comments) - 1

    while index >= 0:
        value = comments[index].strip()
        upper = value.upper()
        name_marker = 'NAME:'
        type_marker = 'TYPE:'
        name_index = upper.find(
            name_marker)

        if name_index >= 0:
            start = (
                name_index +
                len(name_marker))
            type_index = upper.find(
                type_marker,
                start)

            if type_index >= 0:
                return value[
                    start:type_index].strip()

            return value[start:].strip()

        index -= 1

    return 'NONE'


def read_source_text(
        model_label,
        model_name,
        source_route):

    if source_route != 'KEYWORDBLOCK':
        if model_label not in CANONICAL_SOURCE_FILES:
            raise AuditContractError(
                'CANONICAL_SOURCE_SPEC_MISSING')

        spec = CANONICAL_SOURCE_FILES[
            model_label]

        if spec[
                'route'] != source_route:
            raise AuditContractError(
                'CANONICAL_SOURCE_ROUTE_MISMATCH')

        set_context(
            'READ_CANONICAL_EXTERNAL_SOURCE',
            'binary_content',
            'InputFile',
            model_name,
            'NONE',
            'NONE',
            model_label,
            source_route,
            -1)

        stream = open(
            spec[
                'path'],
            'rb')

        try:
            data = stream.read()
        finally:
            stream.close()

        try:
            source_text = data.decode(
                'utf-8')
        except UnicodeDecodeError:
            source_text = data.decode(
                'latin-1')

        return (
            source_text,
            source_route)

    blocks = (
        mdb.models[
            model_name].
        keywordBlock.sieBlocks)
    text_blocks = []
    index = 0

    while index < len(blocks):
        block = blocks[index]

        if isinstance(
                block,
                TEXT_TYPE):
            text_blocks.append(
                block)
        elif isinstance(
                block,
                BINARY_TYPE):
            try:
                text_blocks.append(
                    block.decode(
                        'utf-8'))
            except UnicodeDecodeError:
                text_blocks.append(
                    block.decode(
                        'latin-1'))
        else:
            text_blocks.append(
                TEXT_TYPE(
                    block))

        index += 1

    return (
        '\n'.join(
            text_blocks),
        'KEYWORDBLOCK')


def parse_source_model(
        model_label,
        model_name,
        source_route):

    set_context(
        'PARSE_LOAD_OUTPUT_SOURCE_MODEL',
        'keyword;parameters;flags;data;comments;step_scope',
        'SourceText',
        model_name,
        'NONE',
        'NONE',
        'NONE',
        source_route,
        -1)

    text, actual_route = (
        read_source_text(
            model_label,
            model_name,
            source_route))
    lines = text.splitlines()
    current_step = 'Initial'
    records = []
    counts = {}
    index = 0

    while index < len(lines):
        line = lines[index]
        keyword = keyword_name_from_line(
            line)

        if keyword:
            counts[keyword] = (
                counts.get(
                    keyword,
                    0) + 1)
            parameters, flags = (
                keyword_parameters(
                    line))
            data_lines = (
                source_data_lines(
                    lines,
                    index))
            comments = (
                preceding_comments(
                    lines,
                    index))

            if keyword == 'STEP':
                current_step = (
                    parameters.get(
                        'NAME',
                        'UNNAMED_STEP'))

            if keyword in (
                    SOURCE_CAPTURE_KEYWORDS):

                records.append(
                    {
                        'keyword':
                            keyword,
                        'line_number':
                            index + 1,
                        'keyword_line':
                            line.strip(),
                        'parameters':
                            parameters,
                        'flags':
                            flags,
                        'data_lines':
                            data_lines,
                        'comments':
                            comments,
                        'object_name':
                            source_object_name_from_comments(
                                comments),
                        'step_scope':
                            current_step,
                    })

            if keyword == 'END STEP':
                current_step = 'MODEL_DATA'

        index += 1

    print('LOAD_OUTPUT_SOURCE_MODEL_BEGIN')
    print('MODEL_LABEL=%s' % (
        model_label))
    print('MODEL_NAME=%s' % (
        model_name))
    print('SOURCE_ROUTE=%s' % (
        actual_route))
    print('SOURCE_CAPTURED_RECORD_COUNT=%d' % (
        len(records)))
    print('SOURCE_AMPLITUDE_COUNT=%d' % (
        counts.get(
            'AMPLITUDE',
            0)))
    print('SOURCE_BOUNDARY_COUNT=%d' % (
        counts.get(
            'BOUNDARY',
            0)))
    print('SOURCE_LOAD_KEYWORD_COUNT=%d' % (
        sum(
            [counts.get(
                keyword,
                0)
             for keyword in
             LOAD_KEYWORDS])))
    print('SOURCE_OUTPUT_KEYWORD_COUNT=%d' % (
        sum(
            [counts.get(
                keyword,
                0)
             for keyword in
             OUTPUT_KEYWORDS])))
    print('SOURCE_STEP_COUNT=%d' % (
        counts.get(
            'STEP',
            0)))
    print('SOURCE_BUCKLE_COUNT=%d' % (
        counts.get(
            'BUCKLE',
            0)))
    print('SOURCE_DYNAMIC_COUNT=%d' % (
        counts.get(
            'DYNAMIC',
            0)))
    print('SOURCE_FIXED_MASS_SCALING_COUNT=%d' % (
        counts.get(
            'FIXED MASS SCALING',
            0)))
    print('LOAD_OUTPUT_SOURCE_MODEL_END')

    return {
        'route':
            actual_route,
        'records':
            tuple(records),
        'counts':
            counts,
    }


def parse_all_sources():
    print('LOAD_OUTPUT_SOURCE_PARSE_BEGIN')

    results = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        results[target[0]] = (
            parse_source_model(
                target[0],
                target[1],
                target[2]))
        target_index += 1

    print('LOAD_OUTPUT_SOURCE_PARSE_END')

    return results


def validate_native_keywordblock_recovery(
        model_label,
        model_name):

    expected = (
        EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES[
            model_label])
    actual = keyword_block_exact_snapshot(
        mdb.models[
            model_name])

    edited_match = (
        actual[
            'edited'] ==
        expected[
            'edited'])
    last_synch_match = (
        abs(
            actual[
                'last_synch_count'] -
            expected[
                'last_synch_count']) <=
        expected[
            'last_synch_tolerance'])
    count_match = (
        actual[
            'sieblock_count'] ==
        expected[
            'sieblock_count'])
    sequence_match = (
        actual[
            'sequence_sha256'] ==
        expected[
            'sequence_sha256'])
    cload_match = (
        actual[
            'cload_count'] ==
        expected[
            'cload_count'])
    dload_match = (
        actual[
            'dload_count'] ==
        expected[
            'dload_count'])
    dsload_match = (
        actual[
            'dsload_count'] ==
        expected[
            'dsload_count'])

    print('NATIVE_KEYWORDBLOCK_RECOVERY_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % (
        model_label))
    print('MODEL_NAME=%s' % (
        model_name))
    print('EDITED=%s|EXPECTED=%s|MATCH=%s' % (
        actual[
            'edited'],
        expected[
            'edited'],
        yes_no(
            edited_match),
    ))
    print('LAST_SYNCH_COUNT=%.12g|EXPECTED=%.12g|'
          'TOLERANCE=%.12g|MATCH=%s' % (
              actual[
                  'last_synch_count'],
              expected[
                  'last_synch_count'],
              expected[
                  'last_synch_tolerance'],
              yes_no(
                  last_synch_match),
          ))
    print('SIEBLOCK_COUNT=%d|EXPECTED=%d|MATCH=%s' % (
        actual[
            'sieblock_count'],
        expected[
            'sieblock_count'],
        yes_no(
            count_match),
    ))
    print('SEQUENCE_SHA256=%s|EXPECTED=%s|MATCH=%s' % (
        actual[
            'sequence_sha256'],
        expected[
            'sequence_sha256'],
        yes_no(
            sequence_match),
    ))
    print('CLOAD_DLOAD_DSLOAD=%d;%d;%d|'
          'EXPECTED=%d;%d;%d|MATCH=%s' % (
              actual[
                  'cload_count'],
              actual[
                  'dload_count'],
              actual[
                  'dsload_count'],
              expected[
                  'cload_count'],
              expected[
                  'dload_count'],
              expected[
                  'dsload_count'],
              yes_no(
                  cload_match and
                  dload_match and
                  dsload_match),
          ))

    recovery_pass = (
        edited_match and
        last_synch_match and
        count_match and
        sequence_match and
        cload_match and
        dload_match and
        dsload_match)

    print('MODEL_KEYWORDBLOCK_RECOVERED=%s' % yes_no(
        recovery_pass))
    print('NATIVE_KEYWORDBLOCK_RECOVERY_RECORD_END')

    return recovery_pass


def validate_exact_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'path;working_directory;models;canonical_source_hashes;'
        'native_keywordblock_recovery',
        'Mdb',
        'NONE',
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
    cwd_match = (
        normalize_path(
            EXPECTED_WORKING_DIRECTORY) ==
        normalize_path(
            os.getcwd()))

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))
    print('EXACT_WORKING_DIRECTORY_MATCH=%s' % yes_no(
        cwd_match))

    if not path_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    if not cwd_match:
        raise AuditContractError(
            'EXACT_WORKING_DIRECTORY_MISMATCH')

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
            yes_no(
                present),
        ))

        if not present:
            raise AuditContractError(
                'REQUIRED_MODEL_MISSING')

        target_index += 1

    source_labels = list(
        CANONICAL_SOURCE_FILES.keys())
    source_labels.sort()
    source_index = 0

    while source_index < len(
            source_labels):

        model_label = source_labels[
            source_index]
        spec = CANONICAL_SOURCE_FILES[
            model_label]
        present = os.path.isfile(
            spec[
                'path'])

        print('CANONICAL_SOURCE_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('SOURCE_ROUTE=%s' % (
            spec[
                'route']))
        print('SOURCE_PATH=%s' % (
            spec[
                'path']))
        print('SOURCE_FILE_PRESENT=%s' % yes_no(
            present))

        if not present:
            raise AuditContractError(
                'CANONICAL_SOURCE_FILE_MISSING')

        actual_hash = file_signature(
            spec[
                'path'])[2]
        hash_match = (
            actual_hash ==
            spec[
                'sha256'])

        print('SOURCE_SHA256=%s' % (
            actual_hash))
        print('EXPECTED_SHA256=%s' % (
            spec[
                'sha256']))
        print('SOURCE_SHA256_MATCH=%s' % yes_no(
            hash_match))
        print('CANONICAL_SOURCE_RECORD_END')

        if not hash_match:
            raise AuditContractError(
                'CANONICAL_SOURCE_FILE_HASH_MISMATCH')

        source_index += 1

    t120_recovered = (
        validate_native_keywordblock_recovery(
            'T120_NATIVE',
            'Buckle-Test-T120-0707'))
    t360_recovered = (
        validate_native_keywordblock_recovery(
            'T360_NATIVE',
            'Buckle-Test-T120-360-0707'))
    recovered = (
        t120_recovered and
        t360_recovered)

    print('CAE_REOPEN_WITHOUT_SAVE_RECOVERY_CONTRACT=%s' % (
        'PASS'
        if recovered
        else
        'FAIL'))
    print('CAE_REOPEN_WITHOUT_SAVE_REQUIRED=%s' % yes_no(
        not recovered))

    if not recovered:
        raise AuditContractError(
            'CAE_SESSION_NOT_AT_RECOVERED_NATIVE_BASELINE')

    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')


def validate_inventory_lock():
    set_context(
        'VALIDATE_LOAD_OUTPUT_INVENTORY_LOCK',
        'repository_type_counts;source_route',
        'Repository',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('LOAD_OUTPUT_INVENTORY_LOCK_BEGIN')

    all_match = True
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        expected_route = target[2]
        expected_blocks = target[3]
        model = mdb.models[
            model_name]
        expected_inventory = (
            EXPECTED_MODEL_INVENTORY[
                model_label])
        repository_index = 0
        model_match = True

        print('MODEL_LOAD_OUTPUT_INVENTORY_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))

        while repository_index < len(
                MODEL_REPOSITORY_NAMES):

            repository_name = (
                MODEL_REPOSITORY_NAMES[
                    repository_index])
            repository = (
                model_repository(
                    model,
                    repository_name))
            actual_counts = (
                type_count_map(
                    repository))
            expected_counts = (
                expected_inventory[
                    repository_name])
            counts_match = (
                actual_counts ==
                expected_counts)

            print('REPOSITORY_NAME=%s' % (
                repository_name))
            print('EXPECTED_RUNTIME_TYPE_COUNTS=%s' % (
                count_text(
                    expected_counts)))
            print('ACTUAL_RUNTIME_TYPE_COUNTS=%s' % (
                count_text(
                    actual_counts)))
            print('RUNTIME_TYPE_COUNTS_MATCH=%s' % yes_no(
                counts_match))

            if not counts_match:
                model_match = False

            repository_index += 1

        actual_blocks = len(
            model.keywordBlock.sieBlocks)
        block_match = (
            actual_blocks ==
            expected_blocks)

        print('EXPECTED_SOURCE_ROUTE=%s' % (
            expected_route))
        print('EXPECTED_SIEBLOCK_COUNT=%d' % (
            expected_blocks))
        print('ACTUAL_SIEBLOCK_COUNT=%d' % (
            actual_blocks))
        print('SOURCE_ROUTE_BLOCK_COUNT_MATCH=%s' % yes_no(
            block_match))
        print('MODEL_LOAD_OUTPUT_INVENTORY_CONTRACT=%s' % yes_no(
            model_match and
            block_match))
        print('MODEL_LOAD_OUTPUT_INVENTORY_END')

        if not (
            model_match and
            block_match
        ):
            all_match = False

        target_index += 1

    print('LOAD_OUTPUT_INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        all_match))
    print('LOAD_OUTPUT_INVENTORY_LOCK_END')

    return all_match


def flatten_numeric_sequence(
        value,
        result):

    if isinstance(
            value,
            (tuple, list)):

        index = 0

        while index < len(value):
            flatten_numeric_sequence(
                value[index],
                result)
            index += 1

        return

    result.append(
        float(value))


def source_numeric_values(
        data_lines):

    result = []
    line_index = 0

    while line_index < len(
            data_lines):

        values = (
            data_lines[
                line_index].
            split(','))
        value_index = 0

        while value_index < len(values):
            item = values[
                value_index].strip()

            if item:
                try:
                    result.append(
                        float(item))
                except ValueError:
                    pass

            value_index += 1

        line_index += 1

    return tuple(result)


def numeric_sequences_match(
        left_values,
        right_values,
        tolerance):

    if len(left_values) != len(
            right_values):
        return False

    index = 0

    while index < len(
            left_values):

        if abs(
            left_values[index] -
            right_values[index]
        ) > tolerance:
            return False

        index += 1

    return True


def source_records_by_keyword(
        source_result,
        keyword):

    records = []
    index = 0

    while index < len(
            source_result[
                'records']):

        record = (
            source_result[
                'records'][index])

        if record['keyword'] == keyword:
            records.append(
                record)

        index += 1

    return tuple(records)


def audit_amplitude_source_closure(
        source_results):

    print('AMPLITUDE_SOURCE_CLOSURE_BEGIN')

    all_models_close = True
    results = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[
            model_name]
        repository = model.amplitudes
        repository_keys = sorted_keys(
            repository)
        source_records = (
            source_records_by_keyword(
                source_results[
                    model_label],
                'AMPLITUDE'))
        model_close = True
        mappings = []
        repository_index = 0

        print('MODEL_AMPLITUDE_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print('REPOSITORY_AMPLITUDE_COUNT=%d' % (
            len(repository_keys)))
        print('SOURCE_AMPLITUDE_COUNT=%d' % (
            len(source_records)))

        while repository_index < len(
                repository_keys):

            repository_key = (
                repository_keys[
                    repository_index])
            amplitude = repository[
                repository_key]
            candidates = []
            source_index = 0

            set_context(
                'AUDIT_AMPLITUDE_SOURCE_MAPPING',
                'name;timeSpan;data',
                type_name(
                    amplitude),
                model_name,
                'MODEL_DATA',
                'amplitudes',
                str(repository_key),
                source_results[
                    model_label][
                        'route'],
                repository_index)

            while source_index < len(
                    source_records):

                source_record = (
                    source_records[
                        source_index])
                source_name = (
                    source_record[
                        'parameters'].get(
                            'NAME',
                            'NONE'))

                if name_compatible(
                        repository_key,
                        source_name):

                    candidates.append(
                        source_record)

                source_index += 1

            print('AMPLITUDE_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % (
                model_label))
            print('REPOSITORY_AMPLITUDE_KEY=%s' % (
                repository_key))
            print('REPOSITORY_AMPLITUDE_TYPE=%s' % (
                type_name(
                    amplitude)))
            print('REPOSITORY_AMPLITUDE_NAME=%s' % (
                str(amplitude.name)))
            print('REPOSITORY_AMPLITUDE_TIME_SPAN=%s' % (
                str(amplitude.timeSpan)))
            print('SOURCE_NAME_CANDIDATE_COUNT=%d' % (
                len(candidates)))

            record_close = False
            source_record = None

            if len(candidates) == 1:
                source_record = candidates[0]
                direct_values = []

                flatten_numeric_sequence(
                    amplitude.data,
                    direct_values)
                source_values = (
                    source_numeric_values(
                        source_record[
                            'data_lines']))
                data_match = (
                    numeric_sequences_match(
                        tuple(direct_values),
                        source_values,
                        1.0e-12))
                definition = (
                    source_record[
                        'parameters'].get(
                            'DEFINITION',
                            'NONE'))
                definition_match = (
                    identifier_normalized(
                        definition).
                    replace(' ', '') ==
                    'SMOOTHSTEP')

                record_close = (
                    data_match and
                    definition_match)

                print('SOURCE_AMPLITUDE_NAME=%s' % (
                    source_record[
                        'parameters'].get(
                            'NAME',
                            'NONE')))
                print('SOURCE_AMPLITUDE_LINE_NUMBER=%d' % (
                    source_record[
                        'line_number']))
                print('SOURCE_AMPLITUDE_DEFINITION=%s' % (
                    definition))
                print('SOURCE_AMPLITUDE_DATA=%s' % (
                    sequence_text(
                        source_values)))
                print('DIRECT_AMPLITUDE_DATA=%s' % (
                    sequence_text(
                        tuple(direct_values))))
                print('AMPLITUDE_DATA_SOURCE_DIRECT_MATCH=%s' % yes_no(
                    data_match))
                print('SMOOTH_STEP_DEFINITION_MATCH=%s' % yes_no(
                    definition_match))
            else:
                print('SOURCE_AMPLITUDE_NAME=NONE')
                print('AMPLITUDE_DATA_SOURCE_DIRECT_MATCH=NO')
                print('SMOOTH_STEP_DEFINITION_MATCH=NO')

            print('AMPLITUDE_SOURCE_MAPPING=%s' % yes_no(
                record_close))
            print('AMPLITUDE_SOURCE_MAPPING_RECORD_END')

            if not record_close:
                model_close = False

            mappings.append(
                (
                    str(repository_key),
                    source_record[
                        'parameters'].get(
                            'NAME',
                            'NONE')
                    if source_record is not None
                    else
                    'NONE',
                ))
            repository_index += 1

        no_source_only = (
            len(source_records) ==
            len(repository_keys))

        print('NO_SOURCE_ONLY_AMPLITUDE_RECORDS=%s' % yes_no(
            no_source_only))
        print('MODEL_AMPLITUDE_SOURCE_CLOSURE=%s' % yes_no(
            model_close and
            no_source_only))
        print('MODEL_AMPLITUDE_SOURCE_CLOSURE_END')

        if not (
            model_close and
            no_source_only
        ):
            all_models_close = False

        results[
            model_label] = {
                'mapping':
                    tuple(mappings),
                'required_contract':
                    model_close and
                    no_source_only,
            }
        target_index += 1

    print('ALL_MODEL_AMPLITUDE_SOURCE_CLOSURES_PASS=%s' % yes_no(
        all_models_close))
    print('AMPLITUDE_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        all_models_close))
    print('AMPLITUDE_SOURCE_CLOSURE_END')

    return {
        'records':
            results,
        'required_contract':
            all_models_close,
    }


def source_step_records(
        source_result):

    records = []
    index = 0

    while index < len(
            source_result[
                'records']):

        record = (
            source_result[
                'records'][index])

        if record['keyword'] == 'STEP':
            records.append(
                record)

        index += 1

    return tuple(records)


def source_procedure_records(
        source_result,
        step_name):

    records = []
    index = 0

    while index < len(
            source_result[
                'records']):

        record = (
            source_result[
                'records'][index])

        if (
            record['step_scope'] ==
            step_name and
            record['keyword'] in (
                'BUCKLE',
                'DYNAMIC')
        ):
            records.append(
                record)

        index += 1

    return tuple(records)


def audit_step_source_closure(
        source_results):

    print('STEP_SOURCE_CLOSURE_BEGIN')

    all_models_close = True
    results = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[
            model_name]
        step_keys = sorted_keys(
            model.steps)
        analysis_keys = []
        key_index = 0

        while key_index < len(
                step_keys):

            if str(
                step_keys[
                    key_index]) != 'Initial':

                analysis_keys.append(
                    step_keys[
                        key_index])

            key_index += 1

        source_steps = (
            source_step_records(
                source_results[
                    model_label]))
        model_close = (
            len(analysis_keys) == 1)
        mappings = []

        print('MODEL_STEP_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print('REPOSITORY_ANALYSIS_STEP_COUNT=%d' % (
            len(analysis_keys)))
        print('SOURCE_STEP_COUNT=%d' % (
            len(source_steps)))

        if len(analysis_keys) == 1:
            step_key = analysis_keys[0]
            step_object = model.steps[
                step_key]
            step_candidates = []
            source_index = 0

            while source_index < len(
                    source_steps):

                source_name = (
                    source_steps[
                        source_index][
                            'parameters'].get(
                                'NAME',
                                'NONE'))

                if name_compatible(
                        step_key,
                        source_name):

                    step_candidates.append(
                        source_steps[
                            source_index])

                source_index += 1

            procedure_records = (
                source_procedure_records(
                    source_results[
                        model_label],
                    str(step_key)))
            expected_procedure = (
                'BUCKLE'
                if type_name(
                    step_object) ==
                'BuckleStep'
                else
                'DYNAMIC')
            procedure_match = (
                len(procedure_records) == 1 and
                procedure_records[0][
                    'keyword'] ==
                expected_procedure)
            explicit_flag_match = True

            if expected_procedure == (
                    'DYNAMIC'):

                explicit_flag_match = (
                    'EXPLICIT' in
                    procedure_records[0][
                        'flags']
                    if len(
                        procedure_records) == 1
                    else
                    False)

            step_name_match = (
                len(step_candidates) == 1)
            record_close = (
                step_name_match and
                procedure_match and
                explicit_flag_match)

            set_context(
                'AUDIT_STEP_SOURCE_MAPPING',
                'name;procedureType;type_specific_verified_members',
                type_name(
                    step_object),
                model_name,
                str(step_key),
                'steps',
                str(step_key),
                source_results[
                    model_label][
                        'route'],
                0)

            print('STEP_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % (
                model_label))
            print('REPOSITORY_STEP_KEY=%s' % (
                step_key))
            print('REPOSITORY_STEP_TYPE=%s' % (
                type_name(
                    step_object)))
            print('REPOSITORY_STEP_PROCEDURE_TYPE=%s' % (
                str(step_object.procedureType)))
            print('SOURCE_STEP_NAME_CANDIDATE_COUNT=%d' % (
                len(step_candidates)))
            print('SOURCE_PROCEDURE_RECORD_COUNT=%d' % (
                len(procedure_records)))
            print('EXPECTED_SOURCE_PROCEDURE=%s' % (
                expected_procedure))

            if len(step_candidates) == 1:
                print('SOURCE_STEP_LINE_NUMBER=%d' % (
                    step_candidates[0][
                        'line_number']))
                print('SOURCE_STEP_HEADER=%s' % (
                    step_candidates[0][
                        'keyword_line']))
            else:
                print('SOURCE_STEP_LINE_NUMBER=-1')
                print('SOURCE_STEP_HEADER=NONE')

            if len(procedure_records) == 1:
                procedure_record = (
                    procedure_records[0])
                print('SOURCE_PROCEDURE_LINE_NUMBER=%d' % (
                    procedure_record[
                        'line_number']))
                print('SOURCE_PROCEDURE_HEADER=%s' % (
                    procedure_record[
                        'keyword_line']))
                print('SOURCE_PROCEDURE_DATA=%s' % (
                    sequence_text(
                        procedure_record[
                            'data_lines'])))
            else:
                print('SOURCE_PROCEDURE_LINE_NUMBER=-1')
                print('SOURCE_PROCEDURE_HEADER=NONE')
                print('SOURCE_PROCEDURE_DATA=NONE')

            if type_name(
                    step_object) == (
                    'BuckleStep'):

                print('DIRECT_NUM_EIGEN=%s' % (
                    str(step_object.numEigen)))
                print('DIRECT_EIGENSOLVER=%s' % (
                    str(step_object.eigensolver)))
                print('DIRECT_VECTORS=%s' % (
                    str(step_object.vectors)))
                print('DIRECT_MAX_ITERATIONS=%s' % (
                    str(step_object.maxIterations)))
                print('DIRECT_MATRIX_STORAGE=%s' % (
                    str(step_object.matrixStorage)))
                print('DIRECT_PREVIOUS=%s' % (
                    str(step_object.previous)))
            elif type_name(
                    step_object) == (
                    'ExplicitDynamicsStep'):

                print('DIRECT_TIME_PERIOD=%s' % (
                    str(step_object.timePeriod)))
                print('DIRECT_NLGEOM=%s' % (
                    str(step_object.nlgeom)))
                print('DIRECT_ADIABATIC=%s' % (
                    str(step_object.adiabatic)))
                print('DIRECT_TIME_INCREMENTATION_METHOD=%s' % (
                    str(step_object.timeIncrementationMethod)))
                print('DIRECT_SCALE_FACTOR=%s' % (
                    str(step_object.scaleFactor)))
                print('DIRECT_LINEAR_BULK_VISCOSITY=%s' % (
                    str(step_object.linearBulkViscosity)))
                print('DIRECT_QUAD_BULK_VISCOSITY=%s' % (
                    str(step_object.quadBulkViscosity)))
                print('DIRECT_IMPROVED_DT_METHOD=%s' % (
                    str(step_object.improvedDtMethod)))

            print('MASS_SCALING_INTERNAL_MEMBER_ACCESS_ATTEMPTED=NO')
            print('STEP_SOURCE_MAPPING=%s' % yes_no(
                record_close))
            print('STEP_SOURCE_MAPPING_RECORD_END')

            if not record_close:
                model_close = False

            mappings.append(
                (
                    str(step_key),
                    expected_procedure,
                ))
        else:
            print('STEP_SOURCE_MAPPING_RECORD_BEGIN')
            print('REPOSITORY_STEP_KEY=NONE')
            print('STEP_SOURCE_MAPPING=NO')
            print('STEP_SOURCE_MAPPING_RECORD_END')

        source_step_count_match = (
            len(source_steps) ==
            len(analysis_keys))

        print('SOURCE_STEP_COUNT_MATCHES_REPOSITORY_'
              'ANALYSIS_STEP_COUNT=%s' % yes_no(
                  source_step_count_match))
        print('MODEL_STEP_SOURCE_CLOSURE=%s' % yes_no(
            model_close and
            source_step_count_match))
        print('MODEL_STEP_SOURCE_CLOSURE_END')

        if not (
            model_close and
            source_step_count_match
        ):
            all_models_close = False

        results[
            model_label] = {
                'mapping':
                    tuple(mappings),
                'required_contract':
                    model_close and
                    source_step_count_match,
            }
        target_index += 1

    print('ALL_MODEL_STEP_SOURCE_CLOSURES_PASS=%s' % yes_no(
        all_models_close))
    print('STEP_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        all_models_close))
    print('STEP_SOURCE_CLOSURE_END')

    return {
        'records':
            results,
        'required_contract':
            all_models_close,
    }


def parse_boundary_records(
        source_result):

    records = []
    source_records = (
        source_records_by_keyword(
            source_result,
            'BOUNDARY'))
    source_index = 0

    while source_index < len(
            source_records):

        source_record = (
            source_records[
                source_index])
        parameters = (
            source_record[
                'parameters'])
        data_index = 0

        while data_index < len(
                source_record[
                    'data_lines']):

            data_line = (
                source_record[
                    'data_lines'][
                        data_index])
            values = data_line.split(',')
            region = (
                values[0].strip()
                if values
                else
                'NONE')
            first_dof = (
                values[1].strip()
                if len(values) > 1
                else
                'NONE')
            last_dof = (
                values[2].strip()
                if len(values) > 2
                else
                first_dof)
            magnitude = (
                values[3].strip()
                if len(values) > 3
                else
                'DEFAULT_ZERO')

            records.append(
                {
                    'line_number':
                        source_record[
                            'line_number'],
                    'keyword_line':
                        source_record[
                            'keyword_line'],
                    'data_line':
                        data_line,
                    'step_scope':
                        source_record[
                            'step_scope'],
                    'region':
                        region,
                    'first_dof':
                        first_dof,
                    'last_dof':
                        last_dof,
                    'magnitude':
                        magnitude,
                    'amplitude':
                        parameters.get(
                            'AMPLITUDE',
                            'NONE'),
                    'operation':
                        parameters.get(
                            'OP',
                            'NONE'),
                    'load_case':
                        parameters.get(
                            'LOAD CASE',
                            parameters.get(
                                'LOADCASE',
                                'NONE')),
                })

            data_index += 1

        source_index += 1

    return tuple(records)


def boundary_region_name(
        boundary_condition):

    region = boundary_condition.region

    if (
        not isinstance(
            region,
            tuple) or
        len(region) < 1
    ):
        raise AuditContractError(
            'DISPLACEMENT_BC_REGION_TUPLE_CONTRACT_FAILED')

    return str(region[0])


def assembly_set_names(
        assembly):

    result = {}
    repository_names = (
        'sets',
        'allSets',
        'allInternalSets',
    )
    repository_index = 0

    while repository_index < len(
            repository_names):

        repository_name = (
            repository_names[
                repository_index])

        if repository_name == 'sets':
            repository = assembly.sets
        elif repository_name == 'allSets':
            repository = assembly.allSets
        else:
            repository = (
                assembly.allInternalSets)

        keys = sorted_keys(
            repository)
        key_index = 0

        while key_index < len(keys):
            normalized = (
                assembly_prefix_normalized(
                    keys[key_index]))
            result[normalized] = (
                repository_name)
            key_index += 1

        repository_index += 1

    return result


def audit_boundary_source_closure(
        source_results):

    print('BOUNDARY_SOURCE_CLOSURE_BEGIN')

    all_models_close = True
    results = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[
            model_name]
        repository = (
            model.boundaryConditions)
        repository_keys = sorted_keys(
            repository)
        source_records = (
            parse_boundary_records(
                source_results[
                    model_label]))
        source_regions = {}
        source_index = 0

        while source_index < len(
                source_records):

            normalized = (
                assembly_prefix_normalized(
                    source_records[
                        source_index][
                            'region']))
            source_regions[
                normalized] = (
                    source_regions.get(
                        normalized,
                        0) + 1)
            source_index += 1

        set_names = assembly_set_names(
            model.rootAssembly)
        all_source_regions_resolve = True
        source_index = 0

        print('MODEL_BOUNDARY_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print('REPOSITORY_BC_COUNT=%d' % (
            len(repository_keys)))
        print('SOURCE_BOUNDARY_DATA_RECORD_COUNT=%d' % (
            len(source_records)))

        while source_index < len(
                source_records):

            source_record = (
                source_records[
                    source_index])
            normalized = (
                assembly_prefix_normalized(
                    source_record[
                        'region']))
            resolves = (
                normalized in
                set_names)

            print('SOURCE_BOUNDARY_RECORD='
                  '%s|LINE=%d|STEP=%s|REGION=%s|'
                  'DOF=%s:%s|VALUE=%s|AMPLITUDE=%s|'
                  'OP=%s|LOAD_CASE=%s|REGION_RESOLVES=%s' % (
                      model_label,
                      source_record[
                          'line_number'],
                      source_record[
                          'step_scope'],
                      source_record[
                          'region'],
                      source_record[
                          'first_dof'],
                      source_record[
                          'last_dof'],
                      source_record[
                          'magnitude'],
                      source_record[
                          'amplitude'],
                      source_record[
                          'operation'],
                      source_record[
                          'load_case'],
                      yes_no(
                          resolves),
                  ))

            if not resolves:
                all_source_regions_resolve = False

            source_index += 1

        repository_regions_close = True
        repository_index = 0
        region_signature = []

        while repository_index < len(
                repository_keys):

            repository_key = (
                repository_keys[
                    repository_index])
            boundary_condition = (
                repository[
                    repository_key])
            region_name = (
                boundary_region_name(
                    boundary_condition))
            normalized = (
                assembly_prefix_normalized(
                    region_name))
            candidate_count = (
                source_regions.get(
                    normalized,
                    0))
            region_close = (
                candidate_count >= 1)

            set_context(
                'AUDIT_BOUNDARY_SOURCE_REGION_CLOSURE',
                'name;distributionType;fixed;fieldName;'
                'category;region;localCsys',
                type_name(
                    boundary_condition),
                model_name,
                'ALL_STEPS',
                'boundaryConditions',
                str(repository_key),
                source_results[
                    model_label][
                        'route'],
                repository_index)

            print('BOUNDARY_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % (
                model_label))
            print('REPOSITORY_BC_KEY=%s' % (
                repository_key))
            print('REPOSITORY_BC_TYPE=%s' % (
                type_name(
                    boundary_condition)))
            print('REPOSITORY_BC_REGION=%s' % (
                region_name))
            print('SOURCE_REGION_RECORD_CANDIDATE_COUNT=%d' % (
                candidate_count))
            print('BOUNDARY_REGION_SOURCE_CLOSURE=%s' % yes_no(
                region_close))
            print('BOUNDARY_DOF_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
            print('BOUNDARY_SOURCE_MAPPING_RECORD_END')

            if not region_close:
                repository_regions_close = False

            region_signature.append(
                normalized)
            repository_index += 1

        source_present = (
            len(source_records) > 0)
        model_close = (
            source_present and
            all_source_regions_resolve)

        print('SOURCE_BOUNDARY_RECORDS_PRESENT=%s' % yes_no(
            source_present))
        print('ALL_SOURCE_BOUNDARY_REGIONS_RESOLVE=%s' % yes_no(
            all_source_regions_resolve))
        print('ALL_REPOSITORY_BC_DIRECT_REGIONS_HAVE_'
              'SOURCE_RECORD_FINDING=%s' % yes_no(
                  repository_regions_close))
        print('REPOSITORY_BC_DIRECT_REGION_MAPPING_'
              'IS_HARD_CONTRACT=NO')
        print('BOUNDARY_STATE_KEYS_AND_STATUS_HARD_CONTRACT='
              'AUDITED_IN_STATE_STATUS_SECTION')
        print('BOUNDARY_OBJECT_TO_SOURCE_BLOCK_ONE_TO_ONE_'
              'MAPPING_REQUIRED=NO')
        print('BOUNDARY_WRITER_CONSOLIDATION_ACCEPTED=YES')
        print('MODEL_BOUNDARY_SOURCE_CLOSURE=%s' % yes_no(
            model_close))
        print('MODEL_BOUNDARY_SOURCE_CLOSURE_END')

        if not model_close:
            all_models_close = False

        results[
            model_label] = {
                'repository_region_signature':
                    tuple(sorted(
                        region_signature)),
                'source_record_count':
                    len(source_records),
                'required_contract':
                    model_close,
            }
        target_index += 1

    print('ALL_MODEL_BOUNDARY_SOURCE_CLOSURES_PASS=%s' % yes_no(
        all_models_close))
    print('BOUNDARY_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        all_models_close))
    print('BOUNDARY_SOURCE_CLOSURE_END')

    return {
        'records':
            results,
        'required_contract':
            all_models_close,
    }


def parse_load_records(
        source_result):

    records = []
    index = 0

    while index < len(
            source_result[
                'records']):

        source_record = (
            source_result[
                'records'][index])

        if source_record[
                'keyword'] in (
                LOAD_KEYWORDS):

            records.append(
                source_record)

        index += 1

    return tuple(records)


def load_region_signature(load_object):
    region = load_object.region

    if not isinstance(
            region,
            tuple):
        return (
            'NON_TUPLE',
            type_qualified_name(
                region),
        )

    values = []
    index = 0

    while index < len(region):
        values.append(
            ascii_safe_text(
                region[index]))
        index += 1

    return tuple(values)


def numeric_close(
        left,
        right):

    return abs(
        float(left) -
        float(right)) <= (
            NUMERIC_TOLERANCE)


def comma_tokens(data_line):
    values = data_line.split(',')
    tokens = []
    index = 0

    while index < len(values):
        tokens.append(
            values[index].strip())
        index += 1

    return tuple(tokens)


def cforce_source_semantic_match(
        source_record):

    if source_record[
            'keyword'] != 'CLOAD':
        return False

    if source_record[
            'step_scope'] != 'Step-1':
        return False

    if len(
            source_record[
                'data_lines']) != 1:
        return False

    tokens = comma_tokens(
        source_record[
            'data_lines'][0])

    if len(tokens) != 3:
        return False

    if identifier_normalized(
            tokens[0]) != 'RP2':
        return False

    try:
        direction = float(
            tokens[1])
        magnitude = float(
            tokens[2])
    except ValueError:
        return False

    return (
        numeric_close(
            direction,
            3.0) and
        numeric_close(
            magnitude,
            1.0))


def inactive_native_load_result(
        state_label,
        first_member,
        error):

    message = exception_ascii_safe_text(
        error)

    print('NATIVE_LOAD_STATE_VALUEERROR_BEGIN')
    print('STATE_LABEL=%s' % (
        state_label))
    print('FIRST_FAILED_MEMBER=%s' % (
        first_member))
    print('ERROR_TYPE=%s' % (
        type_name(
            error)))
    print('ERROR_MESSAGE_ASCII_SAFE=%s' % (
        message))
    print('RUNTIME_INTERPRETATION='
          'LOAD_NOT_PRESENT_DISABLED_OR_NOT_ACTIVE_'
          'IN_SPECIFIED_STEP')
    print('NATIVE_LOAD_STATE_VALUEERROR_END')

    return {
        'access':
            EXPECTED_NATIVE_INACTIVE_TOKEN,
        'effective_nonzero':
            False,
        'first_failed_member':
            first_member,
    }


def audit_native_gravity_applicability(
        state_object,
        model_name):

    set_context(
        'READ_NATIVE_GRAVITYSTATE_APPLICABILITY',
        'comp1',
        'GravityState',
        model_name,
        'Step-1',
        'loadStates',
        'Load-1',
        'MODEL_REPOSITORY',
        0)

    try:
        direct_value = state_object.comp1
    except ValueError as error:
        return inactive_native_load_result(
            'GravityState',
            'comp1',
            error)

    print('UNEXPECTED_READABLE_GRAVITY_COMP1=%s' % (
        ascii_safe_text(
            direct_value)))

    return {
        'access':
            'READABLE_UNEXPECTED',
        'effective_nonzero':
            False,
        'first_failed_member':
            'NONE',
    }


def audit_native_pressure_applicability(
        state_object,
        model_name):

    set_context(
        'READ_NATIVE_PRESSURESTATE_APPLICABILITY',
        'magnitude',
        'PressureState',
        model_name,
        'Step-1',
        'loadStates',
        'Load-3',
        'MODEL_REPOSITORY',
        2)

    try:
        direct_value = state_object.magnitude
    except ValueError as error:
        return inactive_native_load_result(
            'PressureState',
            'magnitude',
            error)

    print('UNEXPECTED_READABLE_PRESSURE_MAGNITUDE=%s' % (
        ascii_safe_text(
            direct_value)))

    return {
        'access':
            'READABLE_UNEXPECTED',
        'effective_nonzero':
            False,
        'first_failed_member':
            'NONE',
    }


def audit_native_cforce_applicability(
        state_object,
        model_name):

    values = {}

    member_names = (
        'cf1',
        'cf2',
        'cf3',
        'cf1State',
        'cf2State',
        'cf3State',
        'amplitude',
        'amplitudeState',
    )
    index = 0

    while index < len(member_names):
        member_name = member_names[index]

        set_context(
            'READ_NATIVE_CONCENTRATEDFORCESTATE_VALUES',
            member_name,
            'ConcentratedForceState',
            model_name,
            'Step-1',
            'loadStates',
            'Load-2',
            'MODEL_REPOSITORY',
            index)

        if member_name == 'cf1':
            value = state_object.cf1
        elif member_name == 'cf2':
            value = state_object.cf2
        elif member_name == 'cf3':
            value = state_object.cf3
        elif member_name == 'cf1State':
            value = str(
                state_object.cf1State)
        elif member_name == 'cf2State':
            value = str(
                state_object.cf2State)
        elif member_name == 'cf3State':
            value = str(
                state_object.cf3State)
        elif member_name == 'amplitude':
            value = str(
                state_object.amplitude)
        else:
            value = str(
                state_object.amplitudeState)

        values[
            member_name] = value
        expected = (
            EXPECTED_NATIVE_CFORCE_VALUES[
                member_name])

        if isinstance(
                expected,
                float):

            match = numeric_close(
                value,
                expected)
        else:
            match = (
                value ==
                expected)

        print('NATIVE_CFORCE_STATE_MEMBER=%s|'
              'ACTUAL=%s|EXPECTED=%s|MATCH=%s' % (
                  member_name,
                  ascii_safe_text(
                      value),
                  ascii_safe_text(
                      expected),
                  yes_no(
                      match),
              ))

        index += 1

    all_values_match = True
    index = 0

    while index < len(member_names):
        member_name = member_names[index]
        expected = (
            EXPECTED_NATIVE_CFORCE_VALUES[
                member_name])
        actual = values[
            member_name]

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

        if not match:
            all_values_match = False

        index += 1

    effective_nonzero = (
        all_values_match and
        numeric_close(
            values[
                'cf3'],
            1.0) and
        values[
            'cf3State'] ==
        'SET')

    return {
        'access':
            'READABLE',
        'effective_nonzero':
            effective_nonzero,
        'all_values_match':
            all_values_match,
        'values':
            values,
    }


def audit_native_load_applicability(
        model_label,
        model_name):

    model = mdb.models[
        model_name]
    step_object = model.steps[
        'Step-1']
    load_keys = tuple(
        [str(value)
         for value in
         sorted_keys(
             model.loads)])
    state_keys = tuple(
        [str(value)
         for value in
         sorted_keys(
             step_object.loadStates)])
    step_type_match = (
        type_name(
            step_object) ==
        'BuckleStep')
    loadcase_count = len(
        step_object.loadCases)
    keys_match = (
        load_keys ==
        EXPECTED_NATIVE_LOAD_KEYS and
        state_keys ==
        EXPECTED_NATIVE_LOAD_KEYS)

    print('NATIVE_LOAD_APPLICABILITY_BEGIN')
    print('MODEL_LABEL=%s' % (
        model_label))
    print('MODEL_NAME=%s' % (
        model_name))
    print('STEP_RUNTIME_TYPE=%s|EXPECTED=BuckleStep|'
          'MATCH=%s' % (
              type_name(
                  step_object),
              yes_no(
                  step_type_match),
          ))
    print('LOADCASE_COUNT=%d|EXPECTED=0|MATCH=%s' % (
        loadcase_count,
        yes_no(
            loadcase_count == 0),
    ))
    print('LOAD_KEYS=%s' % (
        sequence_text(
            load_keys)))
    print('STATE_KEYS=%s' % (
        sequence_text(
            state_keys)))
    print('LOAD_AND_STATE_KEYS_MATCH=%s' % yes_no(
        keys_match))

    if (
            not step_type_match or
            loadcase_count != 0 or
            not keys_match):

        raise AuditContractError(
            'NATIVE_LOAD_APPLICABILITY_BASE_CONTRACT_FAILED')

    results = {}
    index = 0

    while index < len(
            EXPECTED_NATIVE_LOAD_KEYS):

        load_key = (
            EXPECTED_NATIVE_LOAD_KEYS[
                index])
        load_object = model.loads[
            load_key]
        state_object = (
            step_object.loadStates[
                load_key])
        load_type = type_name(
            load_object)
        state_type = type_name(
            state_object)
        status = str(
            state_object.status)
        region = load_region_signature(
            load_object)
        load_type_match = (
            load_type ==
            EXPECTED_NATIVE_LOAD_RUNTIME_TYPES[
                load_key])
        state_type_match = (
            state_type ==
            EXPECTED_NATIVE_LOAD_STATE_RUNTIME_TYPES[
                load_key])
        status_match = (
            status ==
            'CREATED')
        region_match = (
            region ==
            EXPECTED_NATIVE_LOAD_REGIONS[
                load_key])

        print('NATIVE_LOAD_APPLICABILITY_RECORD_BEGIN')
        print('LOAD_KEY=%s' % (
            load_key))
        print('LOAD_RUNTIME_TYPE=%s|EXPECTED=%s|MATCH=%s' % (
            load_type,
            EXPECTED_NATIVE_LOAD_RUNTIME_TYPES[
                load_key],
            yes_no(
                load_type_match),
        ))
        print('STATE_RUNTIME_TYPE=%s|EXPECTED=%s|MATCH=%s' % (
            state_type,
            EXPECTED_NATIVE_LOAD_STATE_RUNTIME_TYPES[
                load_key],
            yes_no(
                state_type_match),
        ))
        print('STATE_STATUS=%s|EXPECTED=CREATED|MATCH=%s' % (
            status,
            yes_no(
                status_match),
        ))
        print('REGION_SIGNATURE=%s' % (
            sequence_text(
                region)))
        print('REGION_MATCH=%s' % yes_no(
            region_match))

        if (
                not load_type_match or
                not state_type_match or
                not status_match or
                not region_match):

            raise AuditContractError(
                'NATIVE_LOAD_OBJECT_OR_STATE_CONTRACT_FAILED')

        if load_key == 'Load-1':
            result = (
                audit_native_gravity_applicability(
                    state_object,
                    model_name))
        elif load_key == 'Load-2':
            result = (
                audit_native_cforce_applicability(
                    state_object,
                    model_name))
        else:
            result = (
                audit_native_pressure_applicability(
                    state_object,
                    model_name))

        results[
            load_key] = result

        print('LOAD_ACCESS_CLASSIFICATION=%s' % (
            result[
                'access']))
        print('LOAD_EFFECTIVE_NONZERO=%s' % yes_no(
            result[
                'effective_nonzero']))
        print('NATIVE_LOAD_APPLICABILITY_RECORD_END')

        index += 1

    pattern_pass = (
        results[
            'Load-1'][
                'access'] ==
        EXPECTED_NATIVE_INACTIVE_TOKEN and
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
        EXPECTED_NATIVE_INACTIVE_TOKEN)

    print('NATIVE_LOAD_APPLICABILITY_PATTERN=%s' % (
        'PASS'
        if pattern_pass
        else
        'FAIL'))
    print('NATIVE_LOAD_APPLICABILITY_END')

    if not pattern_pass:
        raise AuditContractError(
            'NATIVE_LOAD_APPLICABILITY_PATTERN_FAILED')

    return results


def audit_load_source_closure(
        source_results):

    print('LOAD_SOURCE_CLOSURE_BEGIN')

    all_models_close = True
    results = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[
            model_name]
        repository_keys = sorted_keys(
            model.loads)
        source_records = (
            parse_load_records(
                source_results[
                    model_label]))
        model_close = True
        mappings = []

        print('MODEL_LOAD_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print('REPOSITORY_LOAD_COUNT=%d' % (
            len(repository_keys)))
        print('SOURCE_LOAD_RECORD_COUNT=%d' % (
            len(source_records)))

        if model_label in (
                'T120_NATIVE',
                'T360_NATIVE'):

            applicability = (
                audit_native_load_applicability(
                    model_label,
                    model_name))
            load2_candidates = []
            source_index = 0

            while source_index < len(
                    source_records):

                source_record = (
                    source_records[
                        source_index])

                if (
                        source_record[
                            'keyword'] ==
                        'CLOAD' and
                        name_compatible(
                            'Load-2',
                            source_record[
                                'object_name'])):

                    load2_candidates.append(
                        source_record)

                source_index += 1

            unique_load2 = (
                len(load2_candidates) == 1)
            load2_semantic = (
                cforce_source_semantic_match(
                    load2_candidates[0])
                if unique_load2
                else
                False)
            no_other_source_loads = (
                len(source_records) == 1)
            inactive_loads_have_no_source = (
                applicability[
                    'Load-1'][
                        'access'] ==
                EXPECTED_NATIVE_INACTIVE_TOKEN and
                applicability[
                    'Load-3'][
                        'access'] ==
                EXPECTED_NATIVE_INACTIVE_TOKEN and
                no_other_source_loads)

            model_close = (
                unique_load2 and
                load2_semantic and
                no_other_source_loads and
                inactive_loads_have_no_source)

            print('NATIVE_EFFECTIVE_LOAD_SET=Load-2')
            print('NATIVE_INACTIVE_REPOSITORY_LOAD_SET='
                  'Load-1;Load-3')
            print('LOAD_2_SOURCE_CANDIDATE_COUNT=%d' % (
                len(load2_candidates)))
            print('LOAD_2_SOURCE_UNIQUE=%s' % yes_no(
                unique_load2))
            print('LOAD_2_SOURCE_SEMANTIC_MATCH=%s' % yes_no(
                load2_semantic))
            print('SOURCE_LOAD_RECORD_SET_IS_CLOAD_ONLY=%s' % yes_no(
                no_other_source_loads))
            print('INACTIVE_REPOSITORY_LOADS_REQUIRE_SOURCE_'
                  'KEYWORDS=NO')
            print('INACTIVE_REPOSITORY_LOADS_HAVE_NO_SOURCE_'
                  'KEYWORDS=%s' % yes_no(
                      inactive_loads_have_no_source))
            print('LOAD_SOURCE_HARD_CONTRACT='
                  'STEP1_EFFECTIVE_LOAD_SET_TO_SOURCE_KEYWORD_SET')

            mappings.append(
                (
                    'Load-1',
                    'INACTIVE_NO_SOURCE',
                ))
            mappings.append(
                (
                    'Load-2',
                    'CLOAD_RP2_DOF3_MAGNITUDE1',
                ))
            mappings.append(
                (
                    'Load-3',
                    'INACTIVE_NO_SOURCE',
                ))

        else:
            zero_repository = (
                len(repository_keys) == 0)
            zero_source = (
                len(source_records) == 0)
            model_close = (
                zero_repository and
                zero_source)

            print('ANALYSIS_ZERO_REPOSITORY_LOADS=%s' % yes_no(
                zero_repository))
            print('ANALYSIS_ZERO_SOURCE_LOAD_KEYWORDS=%s' % yes_no(
                zero_source))
            print('ZERO_REPOSITORY_ZERO_SOURCE_LOAD_CLOSE=%s' % yes_no(
                model_close))

        print('MODEL_LOAD_SOURCE_CLOSURE=%s' % yes_no(
            model_close))
        print('MODEL_LOAD_SOURCE_CLOSURE_END')

        if not model_close:
            all_models_close = False

        results[
            model_label] = {
                'mapping':
                    tuple(
                        mappings),
                'required_contract':
                    model_close,
            }

        target_index += 1

    print('ALL_MODEL_LOAD_SOURCE_CLOSURES_PASS=%s' % yes_no(
        all_models_close))
    print('LOAD_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        all_models_close))
    print('LOAD_SOURCE_CLOSURE_END')

    return {
        'records':
            results,
        'required_contract':
            all_models_close,
    }


def output_family_records(
        source_result):

    records = []
    index = 0

    while index < len(
            source_result[
                'records']):

        record = (
            source_result[
                'records'][index])

        if record['keyword'] in (
                OUTPUT_KEYWORDS):

            records.append(
                record)

        index += 1

    return tuple(records)


def output_variable_tokens(
        data_lines):

    tokens = []
    line_index = 0

    while line_index < len(
            data_lines):

        values = (
            data_lines[
                line_index].
            split(','))
        value_index = 0

        while value_index < len(values):
            value = (
                values[
                    value_index].
                strip())

            if value:
                tokens.append(
                    identifier_normalized(
                        value))

            value_index += 1

        line_index += 1

    return tuple(tokens)


def output_record_class(
        record):

    keyword = record['keyword']
    flags = record['flags']

    if keyword == 'OUTPUT':
        if 'FIELD' in flags:
            return 'FIELD_GROUP'

        if 'HISTORY' in flags:
            return 'HISTORY_GROUP'

        return 'OUTPUT_GROUP_OTHER'

    if keyword in (
            'NODE FILE',
            'ELEMENT FILE',
            'EL FILE'):
        return 'LEGACY_FIELD_CHILD'

    if keyword in (
            'NODE OUTPUT',
            'ELEMENT OUTPUT',
            'CONTACT OUTPUT',
            'MODAL OUTPUT'):
        return 'OUTPUT_CHILD'

    if keyword == 'ENERGY OUTPUT':
        return 'HISTORY_CHILD'

    if keyword in (
            'NODE PRINT',
            'ELEMENT PRINT',
            'EL PRINT'):
        return 'PRINT_CHILD'

    if keyword == 'RESTART':
        return 'RESTART'

    return 'OTHER'


def audit_output_source_architecture(
        source_results):

    print('OUTPUT_SOURCE_ARCHITECTURE_CLOSURE_BEGIN')

    all_models_close = True
    results = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[
            model_name]
        field_repository = (
            model.fieldOutputRequests)
        history_repository = (
            model.historyOutputRequests)
        source_records = (
            output_family_records(
                source_results[
                    model_label]))
        class_counts = {}
        source_signature = []
        field_path_present = False
        output_child_present = False
        history_path_present = False
        source_index = 0

        print('MODEL_OUTPUT_SOURCE_ARCHITECTURE_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print('REPOSITORY_FIELD_OUTPUT_COUNT=%d' % (
            len(field_repository)))
        print('REPOSITORY_HISTORY_OUTPUT_COUNT=%d' % (
            len(history_repository)))
        print('SOURCE_OUTPUT_FAMILY_RECORD_COUNT=%d' % (
            len(source_records)))

        while source_index < len(
                source_records):

            source_record = (
                source_records[
                    source_index])
            record_class = (
                output_record_class(
                    source_record))
            variables = (
                output_variable_tokens(
                    source_record[
                        'data_lines']))
            class_counts[
                record_class] = (
                    class_counts.get(
                        record_class,
                        0) + 1)

            if record_class in (
                    'FIELD_GROUP',
                    'LEGACY_FIELD_CHILD',
                    'OUTPUT_CHILD'):
                field_path_present = True

            if record_class in (
                    'OUTPUT_CHILD',
                    'LEGACY_FIELD_CHILD',
                    'HISTORY_CHILD'):
                output_child_present = True

            if record_class in (
                    'HISTORY_GROUP',
                    'HISTORY_CHILD'):
                history_path_present = True

            print('SOURCE_OUTPUT_RECORD='
                  '%s|LINE=%d|STEP=%s|KEYWORD=%s|'
                  'CLASS=%s|PARAMETERS=%s|FLAGS=%s|'
                  'VARIABLES=%s' % (
                      model_label,
                      source_record[
                          'line_number'],
                      source_record[
                          'step_scope'],
                      source_record[
                          'keyword'],
                      record_class,
                      str(source_record[
                          'parameters']),
                      sequence_text(
                          source_record[
                              'flags']),
                      sequence_text(
                          variables),
                  ))

            source_signature.append(
                (
                    source_record[
                        'step_scope'],
                    source_record[
                        'keyword'],
                    record_class,
                    tuple(sorted(
                        variables)),
                    tuple(sorted(
                        source_record[
                            'parameters'].items())),
                    tuple(sorted(
                        source_record[
                            'flags'])),
                ))
            source_index += 1

        source_present = (
            len(source_records) > 0)
        model_close = (
            source_present and
            field_path_present and
            output_child_present)

        print('SOURCE_OUTPUT_CLASS_COUNTS=%s' % (
            count_text(
                class_counts)))
        print('SOURCE_OUTPUT_RECORDS_PRESENT=%s' % yes_no(
            source_present))
        print('SOURCE_FIELD_OUTPUT_PATH_PRESENT=%s' % yes_no(
            field_path_present))
        print('SOURCE_OUTPUT_CHILD_RECORD_PRESENT=%s' % yes_no(
            output_child_present))
        print('SOURCE_HISTORY_OUTPUT_PATH_PRESENT=%s' % yes_no(
            history_path_present))
        print('OUTPUT_REQUEST_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
        print('OUTPUT_REQUEST_TO_SOURCE_ONE_TO_ONE_'
              'MAPPING_REQUIRED=NO')
        print('OUTPUT_WRITER_CONSOLIDATION_ACCEPTED=YES')
        print('HISTORY_SOURCE_GROUP_ABSENCE_IS_RECORDED_'
              'FINDING_NOT_AUTOMATIC_FAILURE=YES')
        print('MODEL_OUTPUT_SOURCE_ARCHITECTURE_CLOSURE=%s' % yes_no(
            model_close))
        print('MODEL_OUTPUT_SOURCE_ARCHITECTURE_END')

        if not model_close:
            all_models_close = False

        results[
            model_label] = {
                'source_signature':
                    tuple(source_signature),
                'field_path_present':
                    field_path_present,
                'history_path_present':
                    history_path_present,
                'required_contract':
                    model_close,
            }
        target_index += 1

    print('ALL_MODEL_OUTPUT_SOURCE_ARCHITECTURES_CAPTURED=%s' % yes_no(
        all_models_close))
    print('OUTPUT_SOURCE_ARCHITECTURE_CLOSURE_CONTRACT=%s' % yes_no(
        all_models_close))
    print('OUTPUT_SOURCE_ARCHITECTURE_CLOSURE_END')

    return {
        'records':
            results,
        'required_contract':
            all_models_close,
    }


def audit_state_status_applicability():
    print('LOAD_OUTPUT_STATE_STATUS_CLOSURE_BEGIN')

    all_models_close = True
    results = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[
            model_name]
        step_keys = sorted_keys(
            model.steps)
        model_close = True
        step_signatures = []
        step_index = 0

        print('MODEL_LOAD_OUTPUT_STATE_STATUS_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))

        while step_index < len(
                step_keys):

            step_key = step_keys[
                step_index]
            step_object = model.steps[
                step_key]
            bc_state_repository = (
                step_object.
                boundaryConditionStates)
            load_state_repository = (
                step_object.loadStates)
            bc_state_keys = tuple(
                [str(value)
                 for value in
                 sorted_keys(
                     bc_state_repository)])
            load_state_keys = tuple(
                [str(value)
                 for value in
                 sorted_keys(
                     load_state_repository)])
            expected_bc_keys = tuple(
                [str(value)
                 for value in
                 sorted_keys(
                     model.boundaryConditions)])
            expected_load_keys = tuple(
                [str(value)
                 for value in
                 sorted_keys(
                     model.loads)])
            bc_key_match = (
                bc_state_keys ==
                expected_bc_keys)
            load_key_match = (
                load_state_keys ==
                expected_load_keys)
            bc_status_documented = True
            load_status_documented = True
            bc_index = 0

            print('STEP_LOAD_OUTPUT_STATE_STATUS_BEGIN')
            print('STEP_NAME=%s' % (
                step_key))
            print('STEP_RUNTIME_TYPE=%s' % (
                type_name(
                    step_object)))
            print('BC_STATE_KEY_SET_EXACT_MATCH=%s' % yes_no(
                bc_key_match))
            print('LOAD_STATE_KEY_SET_EXACT_MATCH=%s' % yes_no(
                load_key_match))

            while bc_index < len(
                    bc_state_keys):

                state_key = (
                    bc_state_keys[
                        bc_index])
                state_object = (
                    bc_state_repository[
                        state_key])

                set_context(
                    'READ_BOUNDARY_CONDITION_STATE_STATUS',
                    'status',
                    type_name(
                        state_object),
                    model_name,
                    str(step_key),
                    'boundaryConditionStates',
                    state_key,
                    'MODEL_REPOSITORY',
                    bc_index)

                status_text = str(
                    state_object.status)
                documented = (
                    status_text in
                    ALLOWED_BC_STATE_STATUS)

                print('BC_STATE_STATUS_RECORD='
                      '%s|%s|%s|TYPE=%s|STATUS=%s|'
                      'DOCUMENTED=%s' % (
                          model_label,
                          step_key,
                          state_key,
                          type_name(
                              state_object),
                          status_text,
                          yes_no(
                              documented),
                      ))

                if not documented:
                    bc_status_documented = False

                bc_index += 1

            load_index = 0

            while load_index < len(
                    load_state_keys):

                state_key = (
                    load_state_keys[
                        load_index])
                state_object = (
                    load_state_repository[
                        state_key])

                if str(step_key) == 'Initial':
                    print('LOAD_STATE_STATUS_RECORD='
                          '%s|%s|%s|TYPE=%s|STATUS='
                          'DEFERRED_INITIAL_KEYERROR_CONTRACT|'
                          'DOCUMENTED=YES' % (
                              model_label,
                              step_key,
                              state_key,
                              type_name(
                                  state_object),
                          ))
                else:
                    set_context(
                        'READ_ANALYSIS_STEP_LOAD_STATE_STATUS',
                        'status',
                        type_name(
                            state_object),
                        model_name,
                        str(step_key),
                        'loadStates',
                        state_key,
                        'MODEL_REPOSITORY',
                        load_index)

                    status_text = str(
                        state_object.status)
                    documented = (
                        status_text in
                        ALLOWED_LOAD_STATE_STATUS)

                    print('LOAD_STATE_STATUS_RECORD='
                          '%s|%s|%s|TYPE=%s|STATUS=%s|'
                          'DOCUMENTED=%s' % (
                              model_label,
                              step_key,
                              state_key,
                              type_name(
                                  state_object),
                              status_text,
                              yes_no(
                                  documented),
                          ))

                    if not documented:
                        load_status_documented = False

                load_index += 1

            step_close = (
                bc_key_match and
                load_key_match and
                bc_status_documented and
                load_status_documented)

            print('BOUNDARY_CONDITION_STATE_STATUS_VALUES_'
                  'DOCUMENTED=%s' % yes_no(
                      bc_status_documented))
            print('LOAD_STATE_STATUS_VALUES_DOCUMENTED=%s' % yes_no(
                load_status_documented))
            print('INITIAL_STEP_LOAD_STATE_STATUS_ACCESS_ATTEMPTED=NO')
            print('STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
            print('STEP_LOAD_OUTPUT_STATE_STATUS_CLOSURE=%s' % yes_no(
                step_close))
            print('STEP_LOAD_OUTPUT_STATE_STATUS_END')

            if not step_close:
                model_close = False

            step_signatures.append(
                (
                    str(step_key),
                    bc_state_keys,
                    load_state_keys,
                ))
            step_index += 1

        print('MODEL_LOAD_OUTPUT_STATE_STATUS_CLOSURE=%s' % yes_no(
            model_close))
        print('MODEL_LOAD_OUTPUT_STATE_STATUS_END')

        if not model_close:
            all_models_close = False

        results[
            model_label] = {
                'step_signatures':
                    tuple(step_signatures),
                'required_contract':
                    model_close,
            }
        target_index += 1

    print('LOAD_OUTPUT_STATE_STATUS_APPLICABILITY_CONTRACT=%s' % yes_no(
        all_models_close))
    print('LOAD_OUTPUT_STATE_STATUS_CLOSURE_END')

    return {
        'records':
            results,
        'required_contract':
            all_models_close,
    }


def audit_cross_model_findings(
        amplitude_result,
        boundary_result,
        load_result,
        output_result,
        state_result):

    print('LOAD_OUTPUT_CROSS_MODEL_FINDINGS_BEGIN')

    native_amplitude_match = (
        amplitude_result[
            'records'][
                'T120_NATIVE'][
                    'mapping'] ==
        amplitude_result[
            'records'][
                'T360_NATIVE'][
                    'mapping'])
    analysis_amplitude_match = (
        amplitude_result[
            'records'][
                'T120_ANALYSIS'][
                    'mapping'] ==
        amplitude_result[
            'records'][
                'T360_ANALYSIS'][
                    'mapping'])
    native_boundary_region_match = (
        boundary_result[
            'records'][
                'T120_NATIVE'][
                    'repository_region_signature'] ==
        boundary_result[
            'records'][
                'T360_NATIVE'][
                    'repository_region_signature'])
    native_load_mapping_match = (
        load_result[
            'records'][
                'T120_NATIVE'][
                    'mapping'] ==
        load_result[
            'records'][
                'T360_NATIVE'][
                    'mapping'])
    native_output_signature_match = (
        output_result[
            'records'][
                'T120_NATIVE'][
                    'source_signature'] ==
        output_result[
            'records'][
                'T360_NATIVE'][
                    'source_signature'])
    analysis_output_signature_match = (
        output_result[
            'records'][
                'T120_ANALYSIS'][
                    'source_signature'] ==
        output_result[
            'records'][
                'T360_ANALYSIS'][
                    'source_signature'])
    native_state_signature_match = (
        state_result[
            'records'][
                'T120_NATIVE'][
                    'step_signatures'] ==
        state_result[
            'records'][
                'T360_NATIVE'][
                    'step_signatures'])
    analysis_state_signature_match = (
        state_result[
            'records'][
                'T120_ANALYSIS'][
                    'step_signatures'] ==
        state_result[
            'records'][
                'T360_ANALYSIS'][
                    'step_signatures'])

    print('T120_T360_NATIVE_AMPLITUDE_MAPPING_MATCH=%s' % yes_no(
        native_amplitude_match))
    print('T120_T360_ANALYSIS_AMPLITUDE_MAPPING_MATCH=%s' % yes_no(
        analysis_amplitude_match))
    print('T120_T360_NATIVE_BC_REGION_SIGNATURE_MATCH=%s' % yes_no(
        native_boundary_region_match))
    print('T120_T360_NATIVE_LOAD_MAPPING_MATCH=%s' % yes_no(
        native_load_mapping_match))
    print('T120_T360_NATIVE_OUTPUT_SOURCE_SIGNATURE_MATCH=%s' % yes_no(
        native_output_signature_match))
    print('T120_T360_ANALYSIS_OUTPUT_SOURCE_SIGNATURE_MATCH=%s' % yes_no(
        analysis_output_signature_match))
    print('T120_T360_NATIVE_LOAD_OUTPUT_STATE_SIGNATURE_MATCH=%s' % yes_no(
        native_state_signature_match))
    print('T120_T360_ANALYSIS_LOAD_OUTPUT_STATE_SIGNATURE_MATCH=%s' % yes_no(
        analysis_state_signature_match))
    print('CROSS_MODEL_DIFFERENCES_ARE_FINDINGS_NOT_'
          'AUTOMATIC_FAILURE=YES')
    print('LOAD_OUTPUT_CROSS_MODEL_FINDINGS_END')

    return {
        'completed':
            True,
    }


def evaluate_required_contracts(
        inventory_contract,
        amplitude_result,
        step_result,
        boundary_result,
        load_result,
        output_result,
        state_result,
        cross_model_result):

    required_contract = (
        inventory_contract and
        amplitude_result[
            'required_contract'] and
        step_result[
            'required_contract'] and
        boundary_result[
            'required_contract'] and
        load_result[
            'required_contract'] and
        output_result[
            'required_contract'] and
        state_result[
            'required_contract'] and
        cross_model_result[
            'completed'])

    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
          'CONTRACT_SUMMARY_BEGIN')
    print('LOAD_OUTPUT_INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        inventory_contract))
    print('AMPLITUDE_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        amplitude_result[
            'required_contract']))
    print('STEP_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        step_result[
            'required_contract']))
    print('BOUNDARY_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        boundary_result[
            'required_contract']))
    print('LOAD_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        load_result[
            'required_contract']))
    print('OUTPUT_SOURCE_ARCHITECTURE_CLOSURE_CONTRACT=%s' % yes_no(
        output_result[
            'required_contract']))
    print('LOAD_OUTPUT_STATE_STATUS_APPLICABILITY_CONTRACT=%s' % yes_no(
        state_result[
            'required_contract']))
    print('CROSS_MODEL_FINDINGS_COMPLETED=%s' % yes_no(
        cross_model_result[
            'completed']))
    print('BOUNDARY_DOF_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('NATIVE_LOAD_TYPE_SPECIFIC_DIRECT_MEMBER_ACCESS_'
          'ATTEMPTED=YES')
    print('ANALYSIS_LOAD_NUMERIC_DIRECT_MEMBER_ACCESS_'
          'ATTEMPTED=NO')
    print('OUTPUT_REQUEST_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('NATIVE_LOAD_STATE_VALUE_MEMBER_ACCESS_'
          'ATTEMPTED=YES')
    print('NONLOAD_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INITIAL_STEP_LOAD_STATE_STATUS_ACCESS_ATTEMPTED=NO')
    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
          'REQUIRED_CONTRACTS_PASS=%s' % yes_no(
              required_contract))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=%s' % yes_no(
        required_contract))
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
    print('INPUT_FILE_WRITE_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')

    if required_contract:
        print('NEXT_STEP=GENERATE_MODULE_6_MAIN_SCRIPT')
    else:
        print('NEXT_STEP=STOP_AND_REVIEW_LOAD_OUTPUT_'
              'SOURCE_CLOSURE_FAILED_CONTRACT')

    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
          'CONTRACT_SUMMARY_END')

    return required_contract


def print_header():
    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_AUDIT_REV2_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('SCRIPT_BUILD_MARKER=%s' % (
        SCRIPT_BUILD_MARKER))
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_LOAD_OUTPUT_CONTRACT')
    print('AUDIT_PART=LOAD_OUTPUT_SOURCE_CLOSURE')
    print('PREVIOUS_AUDIT_STATE='
          'PART_B_MAIN_REVISION_2_PASS')
    print('PART_B_MAIN_REQUIRED_CONTRACTS_PASS=YES')
    print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
          'GENERATION_AUTHORIZED=YES')
    print('USER_EXPLICIT_RUN_AUTHORIZATION_REQUIRED=YES')
    print('LOAD_OUTPUT_SOURCE_CLOSURE_REVISION_2_'
          'RUN_AUTHORIZED=NO')
    print('SOURCE_ROUTES='
          'T120_NATIVE_CANONICAL_EXTERNAL_INPUT;'
          'T360_NATIVE_CANONICAL_EXTERNAL_INPUT;'
          'T120_ANALYSIS_KEYWORDBLOCK;'
          'T360_ANALYSIS_CANONICAL_EXTERNAL_INPUT')
    print('BOUNDARY_OBJECT_TO_SOURCE_BLOCK_ONE_TO_ONE_'
          'MAPPING_REQUIRED=NO')
    print('OUTPUT_REQUEST_TO_SOURCE_ONE_TO_ONE_'
          'MAPPING_REQUIRED=NO')
    print('BOUNDARY_WRITER_CONSOLIDATION_ACCEPTED=YES')
    print('OUTPUT_WRITER_CONSOLIDATION_ACCEPTED=YES')
    print('READ_ONLY_AUDIT=YES')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('FIXED_MEMBER_VALUEERROR_APPLICABILITY_'
          'CLASSIFICATION_USED=YES')
    print('FIXED_MEMBER_VALUEERROR_SCOPE='
          'NATIVE_GRAVITYSTATE_COMP1;'
          'NATIVE_PRESSURESTATE_MAGNITUDE')
    print('LOCALIZED_VALUEERROR_TEXT_DECODING_'
          'ORDER=UTF8_GB18030_LATIN1')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('BOUNDARY_CONDITION_MODIFICATION_ATTEMPTED=NO')
    print('LOAD_MODIFICATION_ATTEMPTED=NO')
    print('OUTPUT_REQUEST_MODIFICATION_ATTEMPTED=NO')
    print('STEP_MODIFICATION_ATTEMPTED=NO')
    print('INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_failure_context():
    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
          'AUDIT_REV2_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MEMBER_NAME=%s' % (
        CURRENT_MEMBER))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL))
    print('FAILED_STEP_NAME=%s' % (
        CURRENT_STEP))
    print('FAILED_REPOSITORY_NAME=%s' % (
        CURRENT_REPOSITORY))
    print('FAILED_OBJECT_KEY=%s' % (
        CURRENT_OBJECT_KEY))
    print('FAILED_SOURCE_ROUTE=%s' % (
        CURRENT_SOURCE_ROUTE))
    print('FAILED_SOURCE_INDEX=%d' % (
        CURRENT_SOURCE_INDEX))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    before_snapshot = None

    print_header()

    try:
        validate_exact_targets()
        before_snapshot = capture_snapshot()

        inventory_contract = (
            validate_inventory_lock())
        source_results = (
            parse_all_sources())
        amplitude_result = (
            audit_amplitude_source_closure(
                source_results))
        step_result = (
            audit_step_source_closure(
                source_results))
        boundary_result = (
            audit_boundary_source_closure(
                source_results))
        load_result = (
            audit_load_source_closure(
                source_results))
        output_result = (
            audit_output_source_architecture(
                source_results))
        state_result = (
            audit_state_status_applicability())
        cross_model_result = (
            audit_cross_model_findings(
                amplitude_result,
                boundary_result,
                load_result,
                output_result,
                state_result))

        required_contract = (
            evaluate_required_contracts(
                inventory_contract,
                amplitude_result,
                step_result,
                boundary_result,
                load_result,
                output_result,
                state_result,
                cross_model_result))

        after_snapshot = capture_snapshot()
        read_only_pass = (
            compare_snapshots(
                before_snapshot,
                after_snapshot))

        print('LOAD_OUTPUT_SOURCE_CLOSURE_READ_ONLY_'
              'INVARIANTS=%s' % (
                  'PASS'
                  if read_only_pass
                  else
                  'FAIL'))

        if not read_only_pass:
            print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
                  'FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            return

        if not required_contract:
            set_context(
                'LOAD_OUTPUT_SOURCE_CLOSURE_REQUIRED_'
                'CONTRACT_EVALUATION',
                'inventory;amplitude;step;boundary;load;'
                'output;state;crossModel',
                'AuditContract',
                'ALL_TARGET_MODELS',
                'ALL_STEPS',
                'MULTIPLE',
                'COMBINED_REQUIRED_CONTRACT',
                'MIXED_SOURCE_AUDIT',
                -1)
            raise AuditContractError(
                'LOAD_OUTPUT_SOURCE_CLOSURE_REQUIRED_'
                'CONTRACT_FAILED')

        print('READ_ONLY_INVARIANTS_FINAL=PASS')
        print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
              'AUDIT_REV2_COMPLETED_SUCCESSFULLY')
        print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
              'REQUIRED_CONTRACTS_PASS=YES')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=YES')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
        print('INPUT_FILE_WRITE_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
              'AUDIT_REV2_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure_context()

        if before_snapshot is None:
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE_'
                  'EVALUATED=NO')
            read_only_pass = False
        else:
            after_failure_snapshot = (
                capture_snapshot())
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE_'
                  'EVALUATED=YES')
            read_only_pass = (
                compare_snapshots(
                    before_snapshot,
                    after_failure_snapshot))

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS'
            if read_only_pass
            else
            'FAIL'))
        print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
              'FINAL_STATUS=FAILED')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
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

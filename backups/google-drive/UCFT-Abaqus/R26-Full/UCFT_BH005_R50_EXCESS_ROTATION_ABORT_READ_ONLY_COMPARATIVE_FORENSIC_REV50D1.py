# -*- coding: ascii -*-
from __future__ import print_function

from odbAccess import openOdb
import ast
import csv
import hashlib
import math
import os
import traceback


SCRIPT_NAME = (
    'UCFT_BH005_R50_EXCESS_ROTATION_ABORT_READ_ONLY_COMPARATIVE_'
    'FORENSIC_REV50D1.py'
)
SCRIPT_REVISION = 501
SCRIPT_BUILD_MARKER = (
    'UCFT_REV50_PERSISTENT_EXCESS_ROTATION_'
    'R48D2_COMPARATIVE_ODB_STA_DAT_MSG_READ_ONLY_FORENSIC'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'
JOB_NAME = 'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_R50'

ODB_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.odb',
)
STA_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.sta',
)
DAT_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.dat',
)
MSG_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.msg',
)

ERROR_SET_REQUEST = 'ERRNODEEXCESSROTATION-STEP1'

LOAD_GS_SET = 'SET_GS_LOAD_MIDLINE_R49R1'
FIX_GS_SET = 'SET_GS_FIX_MIDLINE_R49R1'
LOAD_RP_SET = 'RP_LOAD_GS_R49R1'
FIX_RP_SET = 'RP_FIX_GS_R49R1'
CORE_LOAD_SET = 'SET_CORE_LOAD_END_R50'
CORE_FIX_SET = 'SET_CORE_FIX_END_R50'

REPORT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R50D1_EXCESS_ROTATION_COMPARATIVE_REPORT.txt',
)
NODE_CSV_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R50D1_EXCESS_ROTATION_NODE_INVENTORY.csv',
)
TEXT_EXTRACT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R50D1_SOLVER_TEXT_EXTRACT.txt',
)
EVIDENCE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R50D1.evidence.sha256.txt',
)

READ_ONLY_AUDIT = True
MODEL_ACCESS_AUTHORIZED = False
JOB_ACTION_AUTHORIZED = False
MDB_SAVE_AUTHORIZED = False
DIRECT_INPUT_EDIT = False
KEYWORD_EDIT_PERFORMED = False

R48_REFERENCE_ABORT_TIME = 0.0001868325343821198
R48_REFERENCE_ERROR_NODE_COUNT = 28
R48_REFERENCE_LOAD_GS_INTERSECTION = 7
R48_REFERENCE_UR1_MAX_ABS = 2.25298309326172
R48_REFERENCE_UR2_MAX_ABS = 0.125065118074417
R48_REFERENCE_UR3_MAX_ABS = 0.0239000134170055

ABORT_TIME_RATIO_LOWER_SAME_MODE = 0.50
ABORT_TIME_RATIO_UPPER_SAME_MODE = 2.00
UR1_DOMINANCE_RATIO_MINIMUM = 5.0

COORDINATE_ROUND_DIGITS = 9
MAX_CONNECTED_ELEMENT_SCAN = 1000000
MAX_TEXT_TAIL_LINES = 250
TEXT_MATCH_TOKENS = (
    'excess',
    'rotation',
    'error',
    'warning',
    'errnode',
    'abort',
    'step time',
    'total time',
    'increment',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'


class ControlledAuditError(Exception):
    pass


def as_text(value):
    try:
        unicode_type = unicode
    except NameError:
        unicode_type = str

    try:
        if isinstance(
                value,
                unicode_type):
            return value.encode(
                'utf-8'
            )

        return str(
            value
        )
    except Exception:
        try:
            return repr(
                value
            )
        except Exception:
            return '<UNPRINTABLE>'


def to_utf8_bytes(value):
    try:
        unicode_type = unicode
    except NameError:
        unicode_type = str

    if isinstance(
            value,
            unicode_type):
        return value.encode(
            'utf-8'
        )

    if isinstance(
            value,
            str):
        return value

    try:
        return unicode_type(
            value
        ).encode(
            'utf-8'
        )
    except Exception:
        return repr(
            value
        )


def write_utf8(
        handle,
        value):

    handle.write(
        to_utf8_bytes(
            value
        )
    )


def fail(message):
    raise ControlledAuditError(
        message
    )


def require(condition, message):
    if not condition:
        fail(
            message
        )


def set_context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT
    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def repo_keys(repository):
    values = list(
        repository.keys()
    )
    values.sort()
    return tuple(
        values
    )


def norm_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(
                path
            )
        )
    )


def read_text(path):
    handle = open(
        path,
        'r',
    )
    try:
        return handle.read()
    finally:
        handle.close()


def read_text_tolerant(path):
    handle = open(
        path,
        'rb',
    )
    try:
        raw = handle.read()
    finally:
        handle.close()

    for encoding in (
            'utf-8',
            'mbcs',
            'latin-1'):
        try:
            return raw.decode(
                encoding
            )
        except Exception:
            pass

    return raw.decode(
        'latin-1',
        'replace',
    )


def sha256_file(path):
    digest = hashlib.sha256()
    handle = open(
        path,
        'rb',
    )
    try:
        while True:
            block = handle.read(
                1024 * 1024
            )
            if not block:
                break
            digest.update(
                block
            )
    finally:
        handle.close()

    return digest.hexdigest()


def file_identity(path):
    if not os.path.isfile(
            path):
        return {
            'present': False,
            'size': -1,
            'mtime': -1.0,
            'sha256': 'ABSENT',
        }

    return {
        'present': True,
        'size': os.path.getsize(
            path
        ),
        'mtime': os.path.getmtime(
            path
        ),
        'sha256': sha256_file(
            path
        ),
    }


def source_guard():
    set_context(
        'SOURCE_GUARD',
        SCRIPT_NAME,
    )

    script_file = os.path.join(
        WORK_DIR,
        SCRIPT_NAME,
    )

    require(
        os.path.isfile(
            script_file
        ),
        'SCRIPT_NOT_FOUND:%s' %
        script_file,
    )

    tree = ast.parse(
        read_text(
            script_file
        ),
        filename=script_file,
    )

    forbidden_calls = (
        'Job',
        'JobFromInputFile',
        'submit',
        'waitForCompletion',
        'save',
        'saveAs',
        'writeInput',
        'Model',
        'ReferencePoint',
        'Set',
        'Surface',
        'Coupling',
        'Tie',
        'DisplacementBC',
        'VelocityBC',
    )
    forbidden_attribute = (
        'keyword' +
        'Block'
    )

    bad_calls = []
    bad_attributes = []

    for node in ast.walk(
            tree):
        if isinstance(
                node,
                ast.Call):
            name = None

            if isinstance(
                    node.func,
                    ast.Name):
                name = node.func.id
            elif isinstance(
                    node.func,
                    ast.Attribute):
                name = node.func.attr

            if name in forbidden_calls:
                bad_calls.append(
                    (
                        int(
                            getattr(
                                node,
                                'lineno',
                                -1,
                            )
                        ),
                        name,
                    )
                )

        if (
                isinstance(
                    node,
                    ast.Attribute
                ) and
                node.attr ==
                forbidden_attribute):
            bad_attributes.append(
                int(
                    getattr(
                        node,
                        'lineno',
                        -1,
                    )
                )
            )

    require(
        len(
            bad_calls
        ) == 0,
        'MUTATING_OR_JOB_CALLS_PRESENT:%s' %
        as_text(
            bad_calls
        ),
    )
    require(
        len(
            bad_attributes
        ) == 0,
        'KEYWORD_ACCESS_PRESENT:%s' %
        as_text(
            bad_attributes
        ),
    )

    print(
        'SOURCE_GUARD='
        'AST:PASS|MODEL_ACCESS:0|JOB_ACTION_CALLS:0|'
        'MUTATING_CALLS:0|KEYWORD_ACCESS:0|PASS:YES'
    )


def coordinate_key(
        label,
        coordinates):

    require(
        len(
            coordinates
        ) >= 3,
        (
            'NODE_COORDINATES_LENGTH_BELOW_3:'
            'LABEL=%s|COORDINATES=%s' % (
                as_text(
                    label
                ),
                as_text(
                    coordinates
                ),
            )
        ),
    )

    return (
        int(
            label
        ),
        round(
            float(
                coordinates[
                    0
                ]
            ),
            COORDINATE_ROUND_DIGITS,
        ),
        round(
            float(
                coordinates[
                    1
                ]
            ),
            COORDINATE_ROUND_DIGITS,
        ),
        round(
            float(
                coordinates[
                    2
                ]
            ),
            COORDINATE_ROUND_DIGITS,
        ),
    )


def iter_nodes_recursive(
        value):

    if value is None:
        return

    if (
            hasattr(
                value,
                'label'
            ) and
            hasattr(
                value,
                'coordinates'
            )):
        yield value
        return

    try:
        count = len(
            value
        )
    except Exception:
        return

    for index in range(
            count):
        item = value[
            index
        ]

        if (
                hasattr(
                    item,
                    'label'
                ) and
                hasattr(
                    item,
                    'coordinates'
                )):
            yield item
        else:
            for node in iter_nodes_recursive(
                    item):
                yield node


def build_instance_node_index(
        root_assembly):

    set_context(
        'BUILD_INSTANCE_NODE_INDEX',
        ODB_PATH,
    )

    index = {}
    instance_counts = {}

    for instance_name in repo_keys(
            root_assembly.instances):
        instance = root_assembly.instances[
            instance_name
        ]
        nodes = instance.nodes
        instance_counts[
            instance_name
        ] = len(
            nodes
        )

        for node_index in range(
                len(
                    nodes
                )):
            node = nodes[
                node_index
            ]
            key = coordinate_key(
                node.label,
                node.coordinates,
            )

            if key not in index:
                index[
                    key
                ] = []

            index[
                key
            ].append(
                instance_name
            )

    print(
        'INSTANCE_NODE_INDEX='
        'INSTANCES:%d|TOTAL_KEYS:%d|PASS:YES' % (
            len(
                instance_counts
            ),
            len(
                index
            ),
        )
    )

    return index, instance_counts


def resolve_node_identity(
        node,
        instance_index):

    direct_instance = getattr(
        node,
        'instanceName',
        None,
    )

    if direct_instance:
        return (
            as_text(
                direct_instance
            ),
            False,
            (
                as_text(
                    direct_instance
                ),
            ),
        )

    key = coordinate_key(
        node.label,
        node.coordinates,
    )
    candidates = tuple(
        instance_index.get(
            key,
            []
        )
    )

    if len(
            candidates
    ) == 1:
        return (
            candidates[
                0
            ],
            False,
            candidates,
        )

    if len(
            candidates
    ) == 0:
        return (
            'UNRESOLVED',
            True,
            candidates,
        )

    return (
        'AMBIGUOUS',
        True,
        candidates,
    )


def node_identity_tuple(
        node,
        instance_index):

    instance_name, ambiguous, candidates = resolve_node_identity(
        node,
        instance_index,
    )

    return (
        instance_name,
        int(
            node.label
        ),
        round(
            float(
                node.coordinates[
                    0
                ]
            ),
            COORDINATE_ROUND_DIGITS,
        ),
        round(
            float(
                node.coordinates[
                    1
                ]
            ),
            COORDINATE_ROUND_DIGITS,
        ),
        round(
            float(
                node.coordinates[
                    2
                ]
            ),
            COORDINATE_ROUND_DIGITS,
        ),
        ambiguous,
        candidates,
    )


def resolve_repository_key(
        repository,
        requested,
        label,
        required):

    keys = repo_keys(
        repository
    )

    if requested in keys:
        return requested

    requested_upper = requested.upper()
    matches = []

    for key in keys:
        if key.upper() == requested_upper:
            matches.append(
                key
            )

    if len(
            matches
    ) == 1:
        return matches[
            0
        ]

    if required:
        fail(
            'REPOSITORY_KEY_RESOLUTION_FAILED:'
            'LABEL=%s|REQUESTED=%s|MATCHES=%s|KEYS=%s' % (
                label,
                requested,
                as_text(
                    matches
                ),
                as_text(
                    keys
                ),
            )
        )

    return None


def collect_set_identities(
        node_set,
        instance_index):

    identities = set()

    for node in iter_nodes_recursive(
            node_set.nodes):
        identity = node_identity_tuple(
            node,
            instance_index,
        )
        identities.add(
            identity[
                0
            :
                5
            ]
        )

    return identities


def field_vector_stats(
        field,
        region):

    subset = field.getSubset(
        region=region
    )
    values = subset.values

    require(
        len(
            values
        ) >
        0,
        (
            'FIELD_SUBSET_EMPTY:'
            'FIELD=%s|REGION=%s' % (
                field.name,
                region.name,
            )
        ),
    )

    component_count = 0
    component_sums = []
    component_mins = []
    component_maxs = []
    magnitude_sum = 0.0
    magnitude_max = 0.0

    for value_index in range(
            len(
                values
            )):
        data = values[
            value_index
        ].data

        if component_count == 0:
            component_count = len(
                data
            )
            component_sums = [
                0.0
                for unused in range(
                    component_count
                )
            ]
            component_mins = [
                None
                for unused in range(
                    component_count
                )
            ]
            component_maxs = [
                None
                for unused in range(
                    component_count
                )
            ]

        require(
            len(
                data
            ) ==
            component_count,
            (
                'FIELD_COMPONENT_COUNT_CHANGED:'
                'FIELD=%s|EXPECTED=%d|ACTUAL=%d' % (
                    field.name,
                    component_count,
                    len(
                        data
                    ),
                )
            ),
        )

        magnitude_squared = 0.0

        for component_index in range(
                component_count):
            scalar = float(
                data[
                    component_index
                ]
            )
            component_sums[
                component_index
            ] += scalar
            magnitude_squared += (
                scalar *
                scalar
            )

            if (
                    component_mins[
                        component_index
                    ] is None or
                    scalar <
                    component_mins[
                        component_index
                    ]):
                component_mins[
                    component_index
                ] = scalar

            if (
                    component_maxs[
                        component_index
                    ] is None or
                    scalar >
                    component_maxs[
                        component_index
                    ]):
                component_maxs[
                    component_index
                ] = scalar

        magnitude = math.sqrt(
            magnitude_squared
        )
        magnitude_sum += magnitude

        if magnitude > magnitude_max:
            magnitude_max = magnitude

    component_means = []

    for component_index in range(
            component_count):
        component_means.append(
            component_sums[
                component_index
            ] /
            float(
                len(
                    values
                )
            )
        )

    return {
        'count': len(
            values
        ),
        'component_count': component_count,
        'means': tuple(
            component_means
        ),
        'mins': tuple(
            component_mins
        ),
        'maxs': tuple(
            component_maxs
        ),
        'magnitude_mean': (
            magnitude_sum /
            float(
                len(
                    values
                )
            )
        ),
        'magnitude_max': magnitude_max,
    }


def history_last(
        region,
        variable_name):

    if variable_name not in repo_keys(
            region.historyOutputs):
        return None

    data = region.historyOutputs[
        variable_name
    ].data

    if len(
            data
    ) == 0:
        return None

    return (
        float(
            data[
                -1
            ][
                0
            ]
        ),
        float(
            data[
                -1
            ][
                1
            ]
        ),
    )


def audit_histories(
        step):

    results = []

    for region_key in repo_keys(
            step.historyRegions):
        region = step.historyRegions[
            region_key
        ]
        variables = repo_keys(
            region.historyOutputs
        )

        if (
                'U3' not in variables and
                'RF3' not in variables and
                'ALLKE' not in variables and
                'ALLIE' not in variables):
            continue

        results.append(
            {
                'region': region_key,
                'u3': history_last(
                    region,
                    'U3',
                ),
                'rf3': history_last(
                    region,
                    'RF3',
                ),
                'allke': history_last(
                    region,
                    'ALLKE',
                ),
                'allie': history_last(
                    region,
                    'ALLIE',
                ),
            }
        )

    return results


def connected_element_inventory(
        root_assembly,
        error_records):

    set_context(
        'CONNECTED_ELEMENT_INVENTORY',
        ERROR_SET_REQUEST,
    )

    labels_by_instance = {}

    for record in error_records:
        instance_name = record[
            'instance'
        ]

        if instance_name in (
                'UNRESOLVED',
                'AMBIGUOUS'):
            continue

        if instance_name not in labels_by_instance:
            labels_by_instance[
                instance_name
            ] = set()

        labels_by_instance[
            instance_name
        ].add(
            record[
                'label'
            ]
        )

    inventory = {}
    total_scanned = 0

    for instance_name in sorted(
            labels_by_instance.keys()):
        require(
            instance_name in repo_keys(
                root_assembly.instances
            ),
            (
                'ERROR_NODE_INSTANCE_NOT_FOUND:%s' %
                instance_name
            ),
        )

        instance = root_assembly.instances[
            instance_name
        ]
        target_labels = labels_by_instance[
            instance_name
        ]
        type_counts = {}
        connected_count = 0

        for element_index in range(
                len(
                    instance.elements
                )):
            total_scanned += 1

            require(
                total_scanned <=
                MAX_CONNECTED_ELEMENT_SCAN,
                (
                    'CONNECTED_ELEMENT_SCAN_LIMIT_EXCEEDED:%d' %
                    total_scanned
                ),
            )

            element = instance.elements[
                element_index
            ]
            is_connected = False

            for node_label in element.connectivity:
                if int(
                        node_label) in target_labels:
                    is_connected = True
                    break

            if not is_connected:
                continue

            connected_count += 1
            element_type = as_text(
                element.type
            )

            if element_type not in type_counts:
                type_counts[
                    element_type
                ] = 0

            type_counts[
                element_type
            ] += 1

        inventory[
            instance_name
        ] = {
            'connected_element_count': connected_count,
            'type_counts': type_counts,
        }

    print(
        'CONNECTED_ELEMENT_INVENTORY='
        'INSTANCES:%d|SCANNED:%d|PASS:YES' % (
            len(
                inventory
            ),
            total_scanned,
        )
    )

    return inventory


def extract_solver_text():
    set_context(
        'EXTRACT_SOLVER_TEXT',
        JOB_NAME,
    )

    require(
        not os.path.exists(
            TEXT_EXTRACT_PATH
        ),
        'TEXT_EXTRACT_ALREADY_EXISTS:%s' %
        TEXT_EXTRACT_PATH,
    )

    source_paths = (
        STA_PATH,
        DAT_PATH,
        MSG_PATH,
    )
    summary = []

    # Abaqus R2019x uses Python 2. Solver files can contain localized
    # Windows text. Open the destination in binary mode and encode every
    # Unicode fragment explicitly as UTF-8.
    handle = open(
        TEXT_EXTRACT_PATH,
        'wb',
    )

    try:
        for path in source_paths:
            identity = file_identity(
                path
            )
            summary.append(
                (
                    path,
                    identity,
                )
            )

            write_utf8(
                handle,
                '==================================================\n',
            )
            write_utf8(
                handle,
                'FILE=%s\n' %
                path,
            )
            write_utf8(
                handle,
                'PRESENT=%s\n' % (
                    'YES'
                    if identity[
                        'present'
                    ]
                    else 'NO'
                ),
            )

            if not identity[
                    'present']:
                continue

            source_text = read_text_tolerant(
                path
            )
            lines = source_text.splitlines()
            matched = []

            for line_number in range(
                    len(
                        lines)):
                line = lines[
                    line_number
                ]
                lower = line.lower()
                match = False

                for token in TEXT_MATCH_TOKENS:
                    if token in lower:
                        match = True
                        break

                if match:
                    matched.append(
                        (
                            line_number + 1,
                            line,
                        )
                    )

            write_utf8(
                handle,
                'LINE_COUNT=%d\n' %
                len(
                    lines
                ),
            )
            write_utf8(
                handle,
                'MATCHED_LINE_COUNT=%d\n' %
                len(
                    matched
                ),
            )
            write_utf8(
                handle,
                '\nMATCHED_LINES\n',
            )

            for line_number, line in matched:
                write_utf8(
                    handle,
                    '%d:' %
                    line_number,
                )
                write_utf8(
                    handle,
                    line,
                )
                write_utf8(
                    handle,
                    '\n',
                )

            write_utf8(
                handle,
                '\nTAIL_LINES\n',
            )

            start_line = max(
                0,
                len(
                    lines
                ) -
                MAX_TEXT_TAIL_LINES,
            )

            for line_number in range(
                    start_line,
                    len(
                        lines
                    )):
                write_utf8(
                    handle,
                    '%d:' % (
                        line_number + 1
                    ),
                )
                write_utf8(
                    handle,
                    lines[
                        line_number
                    ],
                )
                write_utf8(
                    handle,
                    '\n',
                )

            write_utf8(
                handle,
                '\n',
            )

    finally:
        handle.close()

    require(
        os.path.isfile(
            TEXT_EXTRACT_PATH
        ),
        'TEXT_EXTRACT_NOT_CREATED:%s' %
        TEXT_EXTRACT_PATH,
    )
    require(
        os.path.getsize(
            TEXT_EXTRACT_PATH
        ) >
        0,
        'TEXT_EXTRACT_SIZE_ZERO:%s' %
        TEXT_EXTRACT_PATH,
    )

    print(
        'SOLVER_TEXT_EXTRACT='
        'PATH:%s|FILES:%d|'
        'DESTINATION_MODE:BINARY|ENCODING:UTF8|'
        'UNICODE_DYNAMIC_LINES:YES|PASS:YES' % (
            TEXT_EXTRACT_PATH,
            len(
                source_paths
            ),
        )
    )

    return summary



def classify_localization(
        error_records,
        set_intersections):

    instance_counts = {}

    for record in error_records:
        instance_name = record[
            'instance'
        ]

        if instance_name not in instance_counts:
            instance_counts[
                instance_name
            ] = 0

        instance_counts[
            instance_name
        ] += 1

    known_instances = set(
        instance_counts.keys()
    )

    if (
            len(
                known_instances
            ) == 1 and
            'GS_LOAD-1' in known_instances):
        return 'GS_LOAD_LOCALIZED'

    if (
            len(
                known_instances
            ) == 1 and
            'GS_FIX-1' in known_instances):
        return 'GS_FIX_LOCALIZED'

    if (
            len(
                known_instances
            ) == 1 and
            'C-S-SHELL-1' in known_instances):
        return 'STEEL_SHELL_LOCALIZED'

    if (
            len(
                known_instances
            ) == 1 and
            'C-C-1' in known_instances):
        return 'UHPC_CORE_LOCALIZED'

    if (
            set_intersections.get(
                LOAD_GS_SET,
                0,
            ) >
            0 or
            set_intersections.get(
                FIX_GS_SET,
                0,
            ) >
            0):
        return 'GS_MIDLINE_INVOLVED_MIXED'

    return 'MIXED_OR_UNRESOLVED'



def summarize_error_records(
        error_records):

    by_instance = {}

    for record in error_records:
        instance_name = record[
            'instance'
        ]

        if instance_name not in by_instance:
            by_instance[
                instance_name
            ] = {
                'count': 0,
                'x_min': None,
                'x_max': None,
                'y_min': None,
                'y_max': None,
                'z_min': None,
                'z_max': None,
            }

        summary = by_instance[
            instance_name
        ]
        summary[
            'count'
        ] += 1

        for coordinate_name in (
                'x',
                'y',
                'z'):
            value = float(
                record[
                    coordinate_name
                ]
            )
            minimum_name = coordinate_name + '_min'
            maximum_name = coordinate_name + '_max'

            if (
                    summary[
                        minimum_name
                    ] is None or
                    value <
                    summary[
                        minimum_name
                    ]):
                summary[
                    minimum_name
                ] = value

            if (
                    summary[
                        maximum_name
                    ] is None or
                    value >
                    summary[
                        maximum_name
                    ]):
                summary[
                    maximum_name
                ] = value

    return by_instance


def max_abs_component(
        field_stats,
        component_index):

    if field_stats is None:
        return None

    if (
            field_stats[
                'component_count'
            ] <=
            component_index):
        return None

    return max(
        abs(
            float(
                field_stats[
                    'mins'
                ][
                    component_index
                ]
            )
        ),
        abs(
            float(
                field_stats[
                    'maxs'
                ][
                    component_index
                ]
            )
        ),
    )


def compare_with_r48_reference(
        error_records,
        final_time,
        field_stats,
        set_intersections):

    error_count = len(
        error_records
    )
    load_gs_intersection = set_intersections.get(
        LOAD_GS_SET,
        -1,
    )

    ur_stats = field_stats.get(
        'UR',
        None,
    )
    ur1_max_abs = max_abs_component(
        ur_stats,
        0,
    )
    ur2_max_abs = max_abs_component(
        ur_stats,
        1,
    )
    ur3_max_abs = max_abs_component(
        ur_stats,
        2,
    )

    time_ratio = (
        float(
            final_time
        ) /
        R48_REFERENCE_ABORT_TIME
    )

    same_early_time_band = (
        time_ratio >=
        ABORT_TIME_RATIO_LOWER_SAME_MODE and
        time_ratio <=
        ABORT_TIME_RATIO_UPPER_SAME_MODE
    )
    same_error_count = (
        error_count ==
        R48_REFERENCE_ERROR_NODE_COUNT
    )
    same_load_gs_intersection = (
        load_gs_intersection ==
        R48_REFERENCE_LOAD_GS_INTERSECTION
    )

    ur1_dominance_ratio = None
    ur1_dominant = False

    if (
            ur1_max_abs is not None and
            ur2_max_abs is not None and
            ur3_max_abs is not None):
        competitor = max(
            ur2_max_abs,
            ur3_max_abs,
            1.0e-30,
        )
        ur1_dominance_ratio = (
            ur1_max_abs /
            competitor
        )
        ur1_dominant = (
            ur1_dominance_ratio >=
            UR1_DOMINANCE_RATIO_MINIMUM
        )

    if (
            same_early_time_band and
            same_error_count and
            same_load_gs_intersection and
            ur1_dominant):
        comparison_class = (
            'PERSISTENT_SAME_EARLY_END_REGION_ROTATION_SIGNATURE'
        )
    elif (
            same_early_time_band and
            ur1_dominant):
        comparison_class = (
            'PERSISTENT_EARLY_UR1_DOMINANT_SIGNATURE_WITH_NODE_SHIFT'
        )
    elif ur1_dominant:
        comparison_class = (
            'UR1_DOMINANT_SIGNATURE_WITH_CHANGED_ABORT_TIME'
        )
    else:
        comparison_class = (
            'SIGNATURE_CHANGED_OR_INSUFFICIENT_UR_FIELD_EVIDENCE'
        )

    result = {
        'reference_abort_time': R48_REFERENCE_ABORT_TIME,
        'current_abort_time': final_time,
        'abort_time_ratio_r50_over_r48': time_ratio,
        'same_early_time_band': same_early_time_band,
        'reference_error_node_count': (
            R48_REFERENCE_ERROR_NODE_COUNT
        ),
        'current_error_node_count': error_count,
        'same_error_node_count': same_error_count,
        'reference_load_gs_intersection': (
            R48_REFERENCE_LOAD_GS_INTERSECTION
        ),
        'current_load_gs_intersection': (
            load_gs_intersection
        ),
        'same_load_gs_intersection': (
            same_load_gs_intersection
        ),
        'current_ur1_max_abs': ur1_max_abs,
        'current_ur2_max_abs': ur2_max_abs,
        'current_ur3_max_abs': ur3_max_abs,
        'ur1_dominance_ratio': ur1_dominance_ratio,
        'ur1_dominant': ur1_dominant,
        'comparison_class': comparison_class,
        'ur1_release_as_sole_root_cause_excluded': True,
        'smoothstep_compression_as_sole_root_cause_excluded': True,
        'root_cause_fully_proven': False,
    }

    print(
        'R50_VS_R48_COMPARISON='
        'R48_TIME:%0.16g|R50_TIME:%0.16g|TIME_RATIO:%0.16g|'
        'SAME_EARLY_TIME_BAND:%s|'
        'R48_ERROR_NODES:%d|R50_ERROR_NODES:%d|'
        'SAME_ERROR_COUNT:%s|'
        'R48_LOAD_GS_INTERSECTION:%d|'
        'R50_LOAD_GS_INTERSECTION:%d|'
        'SAME_LOAD_GS_INTERSECTION:%s|'
        'R50_UR1_MAX_ABS:%s|R50_UR2_MAX_ABS:%s|'
        'R50_UR3_MAX_ABS:%s|UR1_DOMINANCE_RATIO:%s|'
        'UR1_DOMINANT:%s|CLASS:%s|'
        'UR1_RELEASE_SOLE_CAUSE:EXCLUDED|'
        'SMOOTHSTEP_COMPRESSION_SOLE_CAUSE:EXCLUDED|'
        'ROOT_CAUSE_FULLY_PROVEN:NO' % (
            R48_REFERENCE_ABORT_TIME,
            final_time,
            time_ratio,
            (
                'YES'
                if same_early_time_band
                else 'NO'
            ),
            R48_REFERENCE_ERROR_NODE_COUNT,
            error_count,
            (
                'YES'
                if same_error_count
                else 'NO'
            ),
            R48_REFERENCE_LOAD_GS_INTERSECTION,
            load_gs_intersection,
            (
                'YES'
                if same_load_gs_intersection
                else 'NO'
            ),
            as_text(
                ur1_max_abs
            ),
            as_text(
                ur2_max_abs
            ),
            as_text(
                ur3_max_abs
            ),
            as_text(
                ur1_dominance_ratio
            ),
            (
                'YES'
                if ur1_dominant
                else 'NO'
            ),
            comparison_class,
        )
    )

    return result


def run_odb_audit():
    set_context(
        'ODB_READ_ONLY_AUDIT',
        ODB_PATH,
    )

    require(
        os.path.isfile(
            ODB_PATH
        ),
        'ABORTED_ODB_NOT_FOUND:%s' %
        ODB_PATH,
    )

    odb = openOdb(
        path=ODB_PATH,
        readOnly=True,
    )

    try:
        root = odb.rootAssembly
        instance_index, instance_counts = build_instance_node_index(
            root
        )

        error_key = resolve_repository_key(
            root.nodeSets,
            ERROR_SET_REQUEST,
            'ERROR_NODE_SET',
            True,
        )
        error_set = root.nodeSets[
            error_key
        ]

        error_records = []

        for node in iter_nodes_recursive(
                error_set.nodes):
            identity = node_identity_tuple(
                node,
                instance_index,
            )

            error_records.append(
                {
                    'instance': identity[
                        0
                    ],
                    'label': identity[
                        1
                    ],
                    'x': identity[
                        2
                    ],
                    'y': identity[
                        3
                    ],
                    'z': identity[
                        4
                    ],
                    'identity_ambiguous': identity[
                        5
                    ],
                    'candidate_instances': as_text(
                        identity[
                            6
                        ]
                    ),
                }
            )

        require(
            len(
                error_records
            ) >
            0,
            'ERROR_NODE_SET_EMPTY:%s' %
            error_key,
        )

        error_identity_set = set()

        for record in error_records:
            error_identity_set.add(
                (
                    record[
                        'instance'
                    ],
                    record[
                        'label'
                    ],
                    record[
                        'x'
                    ],
                    record[
                        'y'
                    ],
                    record[
                        'z'
                    ],
                )
            )

        set_names = (
            LOAD_GS_SET,
            FIX_GS_SET,
            LOAD_RP_SET,
            FIX_RP_SET,
            CORE_LOAD_SET,
            CORE_FIX_SET,
        )
        set_intersections = {}

        for requested_name in set_names:
            key = resolve_repository_key(
                root.nodeSets,
                requested_name,
                requested_name,
                False,
            )

            if key is None:
                set_intersections[
                    requested_name
                ] = -1
                continue

            identities = collect_set_identities(
                root.nodeSets[
                    key
                ],
                instance_index,
            )
            set_intersections[
                requested_name
            ] = len(
                error_identity_set.intersection(
                    identities
                )
            )

        all_containing_sets = []

        for set_key in repo_keys(
                root.nodeSets):
            identities = collect_set_identities(
                root.nodeSets[
                    set_key
                ],
                instance_index,
            )
            intersection_count = len(
                error_identity_set.intersection(
                    identities
                )
            )

            if intersection_count > 0:
                all_containing_sets.append(
                    (
                        set_key,
                        intersection_count,
                    )
                )

        steps = repo_keys(
            odb.steps
        )
        require(
            len(
                steps
            ) >
            0,
            'ODB_STEP_COUNT_ZERO',
        )
        step = odb.steps[
            steps[
                -1
            ]
        ]
        frame_count = len(
            step.frames
        )
        require(
            frame_count >
            0,
            'ODB_FRAME_COUNT_ZERO',
        )
        final_frame = step.frames[
            -1
        ]
        final_time = float(
            final_frame.frameValue
        )
        field_names = repo_keys(
            final_frame.fieldOutputs
        )

        field_stats = {}

        for field_name in (
                'U',
                'UR',
                'RF'):
            if field_name in field_names:
                field_stats[
                    field_name
                ] = field_vector_stats(
                    final_frame.fieldOutputs[
                        field_name
                    ],
                    error_set,
                )

        histories = audit_histories(
            step
        )
        connected_inventory = connected_element_inventory(
            root,
            error_records,
        )
        localization = classify_localization(
            error_records,
            set_intersections,
        )
        error_distribution = summarize_error_records(
            error_records
        )
        r48_comparison = compare_with_r48_reference(
            error_records,
            final_time,
            field_stats,
            set_intersections,
        )

        return {
            'odb': odb,
            'error_key': error_key,
            'error_records': error_records,
            'instance_counts': instance_counts,
            'set_intersections': set_intersections,
            'all_containing_sets': all_containing_sets,
            'step_names': steps,
            'frame_count': frame_count,
            'final_time': final_time,
            'field_names': field_names,
            'field_stats': field_stats,
            'histories': histories,
            'connected_inventory': connected_inventory,
            'localization': localization,
            'error_distribution': error_distribution,
            'r48_comparison': r48_comparison,
        }

    except Exception:
        odb.close()
        raise


def write_outputs(
        odb_result,
        text_summary,
        identities_before):

    set_context(
        'WRITE_AUDIT_OUTPUTS',
        REPORT_PATH,
    )

    require(
        not os.path.exists(
            REPORT_PATH
        ),
        'REPORT_ALREADY_EXISTS:%s' %
        REPORT_PATH,
    )
    require(
        not os.path.exists(
            NODE_CSV_PATH
        ),
        'NODE_CSV_ALREADY_EXISTS:%s' %
        NODE_CSV_PATH,
    )
    require(
        not os.path.exists(
            EVIDENCE_PATH
        ),
        'EVIDENCE_ALREADY_EXISTS:%s' %
        EVIDENCE_PATH,
    )

    csv_handle = open(
        NODE_CSV_PATH,
        'wb',
    )

    try:
        writer = csv.DictWriter(
            csv_handle,
            fieldnames=(
                'instance',
                'label',
                'x',
                'y',
                'z',
                'identity_ambiguous',
                'candidate_instances',
            ),
        )
        writer.writeheader()

        for record in odb_result[
                'error_records']:
            writer.writerow(
                record
            )
    finally:
        csv_handle.close()

    report = open(
        REPORT_PATH,
        'w',
    )

    try:
        report.write(
            'UCFT_BH005_R50D1_EXCESS_ROTATION_COMPARATIVE_REPORT\n'
        )
        report.write(
            'JOB_NAME=%s\n' %
            JOB_NAME
        )
        report.write(
            'ODB_PATH=%s\n' %
            ODB_PATH
        )
        report.write(
            'ERROR_NODE_SET=%s\n' %
            odb_result[
                'error_key'
            ]
        )
        report.write(
            'ERROR_NODE_COUNT=%d\n' %
            len(
                odb_result[
                    'error_records'
                ]
            )
        )
        report.write(
            'LOCALIZATION=%s\n' %
            odb_result[
                'localization'
            ]
        )
        report.write(
            'STEP_NAMES=%s\n' %
            as_text(
                odb_result[
                    'step_names'
                ]
            )
        )
        report.write(
            'FRAME_COUNT=%d\n' %
            odb_result[
                'frame_count'
            ]
        )
        report.write(
            'FINAL_FRAME_TIME=%0.16g\n' %
            odb_result[
                'final_time'
            ]
        )
        report.write(
            'FINAL_FIELD_NAMES=%s\n' %
            as_text(
                odb_result[
                    'field_names'
                ]
            )
        )
        report.write(
            'FIELD_STATS=%s\n' %
            as_text(
                odb_result[
                    'field_stats'
                ]
            )
        )
        report.write(
            'SET_INTERSECTIONS=%s\n' %
            as_text(
                odb_result[
                    'set_intersections'
                ]
            )
        )
        report.write(
            'ALL_CONTAINING_NODE_SETS=%s\n' %
            as_text(
                odb_result[
                    'all_containing_sets'
                ]
            )
        )
        report.write(
            'CONNECTED_ELEMENT_INVENTORY=%s\n' %
            as_text(
                odb_result[
                    'connected_inventory'
                ]
            )
        )
        report.write(
            'HISTORY_LAST_VALUES=%s\n' %
            as_text(
                odb_result[
                    'histories'
                ]
            )
        )
        report.write(
            'INSTANCE_NODE_COUNTS=%s\n' %
            as_text(
                odb_result[
                    'instance_counts'
                ]
            )
        )
        report.write(
            'TEXT_FILE_SUMMARY=%s\n' %
            as_text(
                text_summary
            )
        )
        report.write(
            'ERROR_NODE_DISTRIBUTION=%s\n' %
            as_text(
                odb_result[
                    'error_distribution'
                ]
            )
        )
        report.write(
            'R50_VS_R48_COMPARISON=%s\n' %
            as_text(
                odb_result[
                    'r48_comparison'
                ]
            )
        )
        report.write(
            'UR1_RELEASE_AS_SOLE_ROOT_CAUSE=EXCLUDED\n'
        )
        report.write(
            'SMOOTHSTEP_COMPRESSION_AS_SOLE_ROOT_CAUSE=EXCLUDED\n'
        )
        report.write(
            'ROOT_CAUSE_PROVEN=NO\n'
        )
        report.write(
            'MODEL_REPAIR_AUTHORIZED=NO\n'
        )
        report.write(
            'NEXT_DECISION=COMPARE_R50_WITH_R48_SIGNATURE_'
            'THEN_AUDIT_GS_STEEL_TIE_AND_END_REGION_KINEMATICS\n'
        )
    finally:
        report.close()

    odb_result[
        'odb'
    ].close()

    identities_after = {}

    for path in identities_before:
        identities_after[
            path
        ] = file_identity(
            path
        )

    for path in identities_before:
        before = identities_before[
            path
        ]
        after = identities_after[
            path
        ]

        require(
            before ==
            after,
            (
                'SOURCE_FILE_IDENTITY_CHANGED:'
                'PATH=%s|BEFORE=%s|AFTER=%s' % (
                    path,
                    as_text(
                        before
                    ),
                    as_text(
                        after
                    ),
                )
            ),
        )

    evidence = open(
        EVIDENCE_PATH,
        'w',
    )

    try:
        evidence.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )

        for path in identities_after:
            identity = identities_after[
                path
            ]
            evidence.write(
                'SOURCE=%s|PRESENT=%s|SIZE=%d|MTIME=%s|SHA256=%s\n' % (
                    path,
                    (
                        'YES'
                        if identity[
                            'present'
                        ]
                        else 'NO'
                    ),
                    identity[
                        'size'
                    ],
                    as_text(
                        identity[
                            'mtime'
                        ]
                    ),
                    identity[
                        'sha256'
                    ],
                )
            )

        for output_path in (
                REPORT_PATH,
                NODE_CSV_PATH,
                TEXT_EXTRACT_PATH):
            evidence.write(
                'OUTPUT=%s|SIZE=%d|SHA256=%s\n' % (
                    output_path,
                    os.path.getsize(
                        output_path
                    ),
                    sha256_file(
                        output_path
                    ),
                )
            )
    finally:
        evidence.close()

    print(
        'FORENSIC_OUTPUT_WRITE='
        'REPORT:%s|NODE_CSV:%s|TEXT_EXTRACT:%s|'
        'EVIDENCE:%s|PASS:YES' % (
            REPORT_PATH,
            NODE_CSV_PATH,
            TEXT_EXTRACT_PATH,
            EVIDENCE_PATH,
        )
    )


def header():
    print(
        'UCFT_BH005_R50_EXCESS_ROTATION_ABORT_READ_ONLY_COMPARATIVE_'
        'FORENSIC_REV50D1_BEGIN'
    )
    print(
        'SCRIPT_NAME=%s' %
        SCRIPT_NAME
    )
    print(
        'SCRIPT_REVISION=%d' %
        SCRIPT_REVISION
    )
    print(
        'SCRIPT_BUILD_MARKER=%s' %
        SCRIPT_BUILD_MARKER
    )
    print(
        'JOB_NAME=%s' %
        JOB_NAME
    )
    print(
        'ODB_PATH=%s' %
        ODB_PATH
    )
    print(
        'READ_ONLY_AUDIT=YES'
    )
    print(
        'MODEL_ACCESS_AUTHORIZED=NO'
    )
    print(
        'JOB_ACTION_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )
    print(
        'DIRECT_INP_EDIT=NO'
    )
    print(
        'KEYWORD_EDIT_PERFORMED=NO'
    )
    print(
        'ROOT_CAUSE_PREDECLARED=NO'
    )
    print(
        'R48_REFERENCE_ABORT_TIME=%0.16g' %
        R48_REFERENCE_ABORT_TIME
    )
    print(
        'R48_REFERENCE_ERROR_NODE_COUNT=%d' %
        R48_REFERENCE_ERROR_NODE_COUNT
    )
    print(
        'R48_REFERENCE_LOAD_GS_INTERSECTION=%d' %
        R48_REFERENCE_LOAD_GS_INTERSECTION
    )
    print(
        'R49R1_ALL6_COUPLING_DATACHECK=PASS'
    )
    print(
        'R50_ORIGINAL_5S_SMOOTHSTEP_TRUNCATION=ABORTED'
    )
    print(
        'UR1_RELEASE_AS_SOLE_ROOT_CAUSE=EXCLUDED'
    )
    print(
        'SMOOTHSTEP_COMPRESSION_AS_SOLE_ROOT_CAUSE=EXCLUDED'
    )
    print(
        'SOLVER_TEXT_INPUT_DECODING=UTF8_MBSC_LATIN1_FALLBACK'
    )
    print(
        'SOLVER_TEXT_OUTPUT_ENCODING=UTF8'
    )
    print(
        'SOLVER_TEXT_OUTPUT_MODE=BINARY'
    )


def main():
    header()
    passed = False

    try:
        source_guard()

        set_context(
            'PREFLIGHT',
            JOB_NAME,
        )

        require(
            os.path.isdir(
                WORK_DIR
            ),
            'WORK_DIR_NOT_FOUND:%s' %
            WORK_DIR,
        )
        require(
            os.path.isfile(
                ODB_PATH
            ),
            'ABORTED_ODB_NOT_FOUND:%s' %
            ODB_PATH,
        )

        for output_path in (
                REPORT_PATH,
                NODE_CSV_PATH,
                TEXT_EXTRACT_PATH,
                EVIDENCE_PATH):
            require(
                not os.path.exists(
                    output_path
                ),
                'OUTPUT_ALREADY_EXISTS:%s' %
                output_path,
            )

        os.chdir(
            WORK_DIR
        )

        source_paths = (
            ODB_PATH,
            STA_PATH,
            DAT_PATH,
            MSG_PATH,
        )
        identities_before = {}

        for path in source_paths:
            identities_before[
                path
            ] = file_identity(
                path
            )

        print(
            'PREFLIGHT='
            'ODB_PRESENT:YES|STA_PRESENT:%s|DAT_PRESENT:%s|'
            'MSG_PRESENT:%s|OUTPUTS_ABSENT:YES|PASS:YES' % (
                (
                    'YES'
                    if identities_before[
                        STA_PATH
                    ][
                        'present'
                    ]
                    else 'NO'
                ),
                (
                    'YES'
                    if identities_before[
                        DAT_PATH
                    ][
                        'present'
                    ]
                    else 'NO'
                ),
                (
                    'YES'
                    if identities_before[
                        MSG_PATH
                    ][
                        'present'
                    ]
                    else 'NO'
                ),
            )
        )

        text_summary = extract_solver_text()
        odb_result = run_odb_audit()

        print(
            'ERROR_NODE_SET_AUDIT='
            'SET:%s|COUNT:%d|LOCALIZATION:%s|'
            'FRAME_COUNT:%d|FINAL_TIME:%0.16g|PASS:YES' % (
                odb_result[
                    'error_key'
                ],
                len(
                    odb_result[
                        'error_records'
                    ]
                ),
                odb_result[
                    'localization'
                ],
                odb_result[
                    'frame_count'
                ],
                odb_result[
                    'final_time'
                ],
            )
        )
        print(
            'ERROR_NODE_SET_INTERSECTIONS=%s' %
            as_text(
                odb_result[
                    'set_intersections'
                ]
            )
        )
        print(
            'ERROR_NODE_CONNECTED_ELEMENTS=%s' %
            as_text(
                odb_result[
                    'connected_inventory'
                ]
            )
        )
        print(
            'ABORTED_FINAL_FIELD_STATS=%s' %
            as_text(
                odb_result[
                    'field_stats'
                ]
            )
        )
        print(
            'ABORTED_HISTORY_LAST_VALUES=%s' %
            as_text(
                odb_result[
                    'histories'
                ]
            )
        )
        print(
            'ERROR_NODE_DISTRIBUTION=%s' %
            as_text(
                odb_result[
                    'error_distribution'
                ]
            )
        )
        print(
            'R50_VS_R48_COMPARISON_SUMMARY=%s' %
            as_text(
                odb_result[
                    'r48_comparison'
                ]
            )
        )

        write_outputs(
            odb_result,
            text_summary,
            identities_before,
        )

        passed = True

    except Exception as exception:
        print(
            'FAILED_STAGE=%s' %
            CURRENT_STAGE
        )
        print(
            'FAILED_OBJECT=%s' %
            CURRENT_OBJECT
        )
        print(
            'EXCEPTION_TYPE=%s' %
            type(
                exception
            ).__name__
        )
        print(
            'EXCEPTION_MESSAGE=%s' %
            as_text(
                exception
            )
        )
        traceback.print_exc()

    if passed:
        print(
            'UCFT_BH005_R50D1_COMPARATIVE_FORENSIC=PASS'
        )
        print(
            'REPORT_PATH=%s' %
            REPORT_PATH
        )
        print(
            'NODE_CSV_PATH=%s' %
            NODE_CSV_PATH
        )
        print(
            'TEXT_EXTRACT_PATH=%s' %
            TEXT_EXTRACT_PATH
        )
        print(
            'EVIDENCE_PATH=%s' %
            EVIDENCE_PATH
        )
        print(
            'NEXT_STEP=COMPARE_R50_WITH_R48_SIGNATURE_'
            'THEN_AUDIT_GS_STEEL_TIE_AND_END_REGION_KINEMATICS'
        )
    else:
        print(
            'UCFT_BH005_R50D1_COMPARATIVE_FORENSIC=FAILED_SAFE'
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_AUDIT_STAGE'
        )

    print(
        'ROOT_CAUSE_PROVEN=NO'
    )
    print(
        'UR1_RELEASE_AS_SOLE_ROOT_CAUSE=EXCLUDED'
    )
    print(
        'SMOOTHSTEP_COMPRESSION_AS_SOLE_ROOT_CAUSE=EXCLUDED'
    )
    print(
        'MODEL_MODIFIED=NO'
    )
    print(
        'JOB_ACTION_PERFORMED=NO'
    )
    print(
        'MDB_SAVED=NO'
    )
    print(
        'DIRECT_INP_EDIT=NO'
    )
    print(
        'KEYWORD_EDIT_PERFORMED=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

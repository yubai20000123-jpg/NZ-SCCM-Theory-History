# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from odbAccess import openOdb

import hashlib
import math
import os
import re
import traceback


SCRIPT_NAME = (
    'UCFT_T120_PBL_REPAIR_ASSEMBLY_QUALIFIED_REGION_'
    'RESOLVER_COMBINED_DIAGNOSTIC_REV27.py'
)
SCRIPT_REVISION = 27
SCRIPT_BUILD_MARKER = (
    'UCFT_T120_R27_ASSEMBLY_QUALIFIED_REGION_TO_ODB_'
    'INSTANCE_LOCAL_REGION_RESOLVER'
)

TARGET_MODEL_NAME = (
    'UCFT_T120_PARAMETRIC_PIN_END_FIXED_PBL_REPAIR_V3'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

CANONICAL_INPUT_BASENAME = (
    'UCFT_T120_PARAMETRIC_PIN_END_FIXED_'
    'PBL_REPAIR_V3_CANONICAL_R21'
)
CANONICAL_INPUT_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    CANONICAL_INPUT_BASENAME + '.inp',
)
EXPECTED_CANONICAL_INPUT_SIZE = 1960498
EXPECTED_CANONICAL_INPUT_SHA256 = (
    '0a67f88890febaa41b71dda26cf129e6b8dcf8d4822310c7fa90919403aec9ff'
)

DATA_CHECK_JOB_NAME = (
    'UCFT_T120_PIN_END_FIXED_PBL_REPAIR_'
    'V3_CANONICAL_R21_DC_R23'
)
DATA_CHECK_MANIFEST_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '.evidence.sha256.txt',
)

EXPECTED_MANIFEST_RESULT = 'PASS'
EXPECTED_JOB_STATUS = 'CHECK_COMPLETED'
EXPECTED_ERROR_OCCURRENCE_COUNT = 0
EXPECTED_WARNING_OCCURRENCE_COUNT = 19
EXPECTED_WARNING_FIRST_LINE_UNIQUE_COUNT = 10
EXPECTED_PBL_OLD_FAILURE_SIGNATURE_COUNT = 0
EXPECTED_EVIDENCE_FILE_COUNT = 13

WARN_KINEMATIC_NODE_SET_NAME = (
    'WarnNodeCnsIntersectKinC'
)

PBL_EMBEDDED_INSTANCE_NAME = (
    'C-S-SHELL-1'
)
PBL_EMBEDDED_ELEMENT_SET_NAME = (
    'UCFT_PBL_EMBEDDED_INTERIOR_ELEMENTS'
)

TARGET_GS_UHPC_TIE_NAMES = (
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
)

KNOWN_CONTACT_NAMES = (
    'CONTACT_PIN_HOLE_01',
    'CONTACT_PIN_HOLE_02',
    'CONTACT_PIN_HOLE_03',
    'CONTACT_PIN_HOLE_04',
    'CONTACT_PIN_HOLE_05',
    'CONTACT_PIN_HOLE_06',
    'CONTACT_PIN_HOLE_07',
    'CONTACT_PIN_HOLE_08',
    'CONTACT_PIN_HOLE_09',
    'CONTACT_PIN_HOLE_10',
    'CONTACT_PIN_HOLE_11',
    'CONTACT_PIN_HOLE_12',
    'CONTACT_SHELL_UHPC_X_NEG',
    'CONTACT_SHELL_UHPC_X_POS',
    'CONTACT_SHELL_UHPC_Y_NEG',
    'CONTACT_SHELL_UHPC_Y_POS',
)

TEXT_DIAGNOSTIC_EXTENSIONS = (
    '.com',
    '.dat',
    '.log',
    '.msg',
    '.prt',
    '.sta',
)

SEARCH_CONTEXT_TERMS = (
    'WARNNODECNSINTERSECTKINC',
    'UNRESOLVED INITIAL',
    'OVERCLOSURE',
    'PENETRATION',
    'INITIAL CONTACT',
    'NODES OF ONE OR MORE EMBEDDED ELEMENTS',
    'ONE OR MORE SLAVE NODES FOR TIE DEFINITION',
    'FOLLOWING SLAVE NODES INVOLVED IN *TIE',
)

MAX_CONTEXT_BEFORE = 8
MAX_CONTEXT_AFTER = 24
NODE_COORD_TOL = 1.0e-7
MAX_NODE_DETAIL_PER_INSTANCE = 40

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'


def text(value):
    try:
        return str(value)
    except Exception:
        try:
            return repr(value)
        except Exception:
            return '<UNPRINTABLE>'


def fail(message):
    raise RuntimeError(message)


def require(condition, message):
    if not condition:
        fail(message)


def set_context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT

    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(value)
        )
    )


def normalize_space(value):
    return ' '.join(
        text(value).strip().split()
    )


def normalize_name(value):
    return normalize_space(
        value
    ).upper()


def native_sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort(
        key=lambda item: text(item).upper()
    )
    return keys


def get_mdb_path():
    for member_name in (
            'pathName',
            'name'):
        try:
            value = getattr(
                mdb,
                member_name,
            )
        except Exception:
            continue

        if value:
            return text(value)

    return ''


def sha256_file(path):
    digest = hashlib.sha256()
    handle = open(
        path,
        'rb',
    )

    try:
        while True:
            chunk = handle.read(
                1048576
            )

            if not chunk:
                break

            digest.update(
                chunk
            )
    finally:
        handle.close()

    return digest.hexdigest()


def read_text_lines(path):
    handle = open(
        path,
        'r',
    )

    try:
        return tuple(
            line.rstrip(
                '\r\n'
            )
            for line in handle.readlines()
        )
    finally:
        handle.close()


def split_csv(line):
    return tuple(
        piece.strip()
        for piece in line.split(',')
    )


def normalized_keyword(line):
    stripped = line.strip()

    if not stripped.startswith('*'):
        return None

    if stripped.startswith('**'):
        return None

    keyword = stripped[
        1:
    ].split(
        ',',
        1,
    )[0]

    return normalize_name(
        keyword
    )


def parse_keyword_parameters(line):
    pieces = split_csv(
        line.strip()[1:]
    )
    params = {}
    flags = []

    for piece in pieces[1:]:
        if not piece:
            continue

        if '=' in piece:
            key, value = piece.split(
                '=',
                1,
            )
            params[
                normalize_name(key)
            ] = value.strip()
        else:
            flags.append(
                normalize_name(piece)
            )

    return (
        params,
        tuple(flags),
    )


def parse_keyword_blocks(lines):
    blocks = []
    current = None

    for line_number, line in enumerate(
            lines,
            1):
        keyword = normalized_keyword(
            line
        )

        if keyword is not None:
            if current is not None:
                blocks.append(
                    current
                )

            params, flags = (
                parse_keyword_parameters(
                    line
                )
            )
            current = {
                'keyword': keyword,
                'params': params,
                'flags': flags,
                'line_number': line_number,
                'header': line,
                'data': [],
            }
            continue

        if current is None:
            continue

        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        current['data'].append(
            (
                line_number,
                line,
            )
        )

    if current is not None:
        blocks.append(
            current
        )

    return tuple(blocks)


def first_nonempty_data_line(block):
    for line_number, line in block[
            'data']:
        if line.strip():
            return (
                line_number,
                line,
            )

    return (
        None,
        '',
    )


def parse_manifest(path):
    scalar = {}
    evidence = []

    for line_number, line in enumerate(
            read_text_lines(path),
            1):
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith(
                'EVIDENCE_SHA256='):
            payload = stripped[
                len('EVIDENCE_SHA256='):
            ]

            require(
                '  ' in payload,
                (
                    'MANIFEST_EVIDENCE_LINE_MISSING_SEPARATOR:'
                    'LINE=%d' %
                    line_number
                ),
            )

            sha_value, evidence_path = (
                payload.split(
                    '  ',
                    1,
                )
            )
            evidence.append(
                (
                    sha_value.strip(),
                    evidence_path.strip(),
                )
            )
            continue

        require(
            '=' in stripped,
            (
                'MANIFEST_LINE_MISSING_EQUALS:'
                'LINE=%d' %
                line_number
            ),
        )

        key, value = stripped.split(
            '=',
            1,
        )
        scalar[
            normalize_name(key)
        ] = value.strip()

    return {
        'scalar': scalar,
        'evidence': tuple(evidence),
    }


def exact_manifest_scalar(
        scalar,
        key,
        expected):

    normalized_key = normalize_name(
        key
    )

    require(
        normalized_key in scalar,
        (
            'MANIFEST_SCALAR_MISSING:%s' %
            normalized_key
        ),
    )
    require(
        normalize_name(
            scalar[
                normalized_key
            ]
        ) ==
        normalize_name(
            expected
        ),
        (
            'MANIFEST_SCALAR_MISMATCH:%s:'
            'EXPECTED=%s:ACTUAL=%s' % (
                normalized_key,
                expected,
                scalar[
                    normalized_key
                ],
            )
        ),
    )


def integer_manifest_scalar(
        scalar,
        key):

    normalized_key = normalize_name(
        key
    )

    require(
        normalized_key in scalar,
        (
            'MANIFEST_SCALAR_MISSING:%s' %
            normalized_key
        ),
    )

    try:
        return int(
            scalar[
                normalized_key
            ]
        )
    except Exception:
        fail(
            'MANIFEST_SCALAR_NOT_INTEGER:%s=%s' % (
                normalized_key,
                scalar[
                    normalized_key
                ],
            )
        )


def audit_preflight():
    set_context(
        'PREFLIGHT',
        TARGET_MODEL_NAME,
    )

    require(
        normalize_path(
            get_mdb_path()
        ) ==
        normalize_path(
            EXPECTED_CAE_PATH
        ),
        (
            'CAE_PATH_MISMATCH:ACTUAL=%s:EXPECTED=%s' % (
                get_mdb_path(),
                EXPECTED_CAE_PATH,
            )
        ),
    )
    require(
        normalize_path(
            os.getcwd()
        ) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY
        ),
        (
            'CWD_MISMATCH:ACTUAL=%s:EXPECTED=%s' % (
                os.getcwd(),
                EXPECTED_WORKING_DIRECTORY,
            )
        ),
    )
    require(
        TARGET_MODEL_NAME in
        native_sorted_keys(
            mdb.models
        ),
        (
            'TARGET_MODEL_NOT_PRESENT:%s' %
            TARGET_MODEL_NAME
        ),
    )
    require(
        os.path.isfile(
            CANONICAL_INPUT_PATH
        ),
        (
            'CANONICAL_INPUT_NOT_PRESENT:%s' %
            CANONICAL_INPUT_PATH
        ),
    )
    require(
        os.path.getsize(
            CANONICAL_INPUT_PATH
        ) ==
        EXPECTED_CANONICAL_INPUT_SIZE,
        'CANONICAL_INPUT_SIZE_MISMATCH',
    )
    require(
        sha256_file(
            CANONICAL_INPUT_PATH
        ) ==
        EXPECTED_CANONICAL_INPUT_SHA256,
        'CANONICAL_INPUT_SHA256_MISMATCH',
    )
    require(
        os.path.isfile(
            DATA_CHECK_MANIFEST_PATH
        ),
        (
            'DATA_CHECK_MANIFEST_NOT_PRESENT:%s' %
            DATA_CHECK_MANIFEST_PATH
        ),
    )

    parsed = parse_manifest(
        DATA_CHECK_MANIFEST_PATH
    )
    scalar = parsed[
        'scalar'
    ]
    evidence = parsed[
        'evidence'
    ]

    exact_manifest_scalar(
        scalar,
        'RESULT',
        EXPECTED_MANIFEST_RESULT,
    )
    exact_manifest_scalar(
        scalar,
        'JOB_STATUS',
        EXPECTED_JOB_STATUS,
    )
    exact_manifest_scalar(
        scalar,
        'CANONICAL_INPUT_SHA256',
        EXPECTED_CANONICAL_INPUT_SHA256,
    )
    require(
        integer_manifest_scalar(
            scalar,
            'CANONICAL_INPUT_SIZE',
        ) ==
        EXPECTED_CANONICAL_INPUT_SIZE,
        'MANIFEST_CANONICAL_SIZE_MISMATCH',
    )
    require(
        integer_manifest_scalar(
            scalar,
            'DIAGNOSTIC_ERROR_OCCURRENCE_COUNT',
        ) ==
        EXPECTED_ERROR_OCCURRENCE_COUNT,
        'MANIFEST_ERROR_COUNT_MISMATCH',
    )
    require(
        integer_manifest_scalar(
            scalar,
            'DIAGNOSTIC_WARNING_OCCURRENCE_COUNT',
        ) ==
        EXPECTED_WARNING_OCCURRENCE_COUNT,
        'MANIFEST_WARNING_COUNT_MISMATCH',
    )
    require(
        integer_manifest_scalar(
            scalar,
            'PBL_OLD_FAILURE_SIGNATURE_COUNT',
        ) ==
        EXPECTED_PBL_OLD_FAILURE_SIGNATURE_COUNT,
        'MANIFEST_PBL_OLD_FAILURE_COUNT_MISMATCH',
    )
    require(
        integer_manifest_scalar(
            scalar,
            'EVIDENCE_FILE_COUNT',
        ) ==
        EXPECTED_EVIDENCE_FILE_COUNT,
        'MANIFEST_EVIDENCE_COUNT_MISMATCH',
    )
    require(
        len(evidence) ==
        EXPECTED_EVIDENCE_FILE_COUNT,
        'MANIFEST_EVIDENCE_LINE_COUNT_MISMATCH',
    )

    odb_paths = []
    text_paths = []

    for expected_sha, evidence_path in evidence:
        require(
            os.path.isfile(
                evidence_path
            ),
            (
                'EVIDENCE_FILE_NOT_PRESENT:%s' %
                evidence_path
            ),
        )
        actual_sha = sha256_file(
            evidence_path
        )
        require(
            actual_sha == expected_sha,
            (
                'EVIDENCE_SHA256_MISMATCH:PATH=%s' %
                evidence_path
            ),
        )

        extension = os.path.splitext(
            evidence_path
        )[1].lower()

        if extension == '.odb':
            odb_paths.append(
                evidence_path
            )

        if extension in TEXT_DIAGNOSTIC_EXTENSIONS:
            text_paths.append(
                evidence_path
            )

    require(
        len(odb_paths) == 1,
        (
            'DATA_CHECK_ODB_COUNT_MISMATCH:'
            'EXPECTED=1:ACTUAL=%d|PATHS=%s' % (
                len(odb_paths),
                text(
                    odb_paths
                ),
            )
        ),
    )
    require(
        len(text_paths) > 0,
        'NO_TEXT_DIAGNOSTIC_EVIDENCE',
    )

    print(
        'PREFLIGHT='
        'EXACT_CAE_PATH:YES|EXACT_CWD:YES|'
        'TARGET_MODEL_PRESENT:YES|'
        'CANONICAL_IDENTITY:PASS|'
        'REV23_RESULT:PASS|JOB_STATUS:CHECK_COMPLETED|'
        'ERROR_OCCURRENCES:0|WARNING_OCCURRENCES:19|'
        'PBL_OLD_FAILURE_SIGNATURE_COUNT:0|'
        'EVIDENCE_FILES:13|'
        'DATA_CHECK_ODB_COUNT:1|'
        'ALL_EVIDENCE_SHA256_MATCH:YES|PASS:YES'
    )

    return {
        'model': mdb.models[
            TARGET_MODEL_NAME
        ],
        'odb_path': odb_paths[0],
        'text_paths': tuple(
            sorted(
                text_paths,
                key=lambda item: item.upper(),
            )
        ),
        'canonical_blocks': parse_keyword_blocks(
            read_text_lines(
                CANONICAL_INPUT_PATH
            )
        ),
    }


def repository_items(repository):
    result = []

    for key in native_sorted_keys(
            repository):
        result.append(
            (
                key,
                repository[key],
            )
        )

    return tuple(result)


def object_instance_name(obj):
    for attribute in (
            'instanceName',
            'instance_name'):
        try:
            value = getattr(
                obj,
                attribute,
            )
        except Exception:
            continue

        if value:
            return text(value)

    try:
        value = obj.instance.name

        if value:
            return text(value)
    except Exception:
        pass

    return ''


def object_label(obj):
    try:
        return int(
            obj.label
        )
    except Exception:
        return None


def object_coordinates(obj):
    try:
        coordinates = obj.coordinates

        return (
            float(coordinates[0]),
            float(coordinates[1]),
            float(coordinates[2]),
        )
    except Exception:
        return None


def is_node_object(obj):
    return (
        object_label(obj) is not None and
        object_coordinates(obj) is not None
    )


def is_element_object(obj):
    try:
        connectivity = obj.connectivity
        label = obj.label

        return (
            connectivity is not None and
            label is not None
        )
    except Exception:
        return False


def flatten_objects(value, predicate):
    result = []

    def recurse(item):
        if item is None:
            return

        if predicate(
                item):
            result.append(
                item
            )
            return

        if isinstance(
                item,
                (str, bytes)):
            return

        try:
            iterator = iter(
                item
            )
        except Exception:
            return

        for child in iterator:
            recurse(
                child
            )

    recurse(
        value
    )

    return tuple(
        result
    )


def build_odb_node_index(odb):
    by_key = {}
    by_label = {}

    for instance_name, instance in repository_items(
            odb.rootAssembly.instances):
        normalized_instance = normalize_name(
            instance_name
        )

        for node in instance.nodes:
            label = int(
                node.label
            )
            coordinates = (
                float(
                    node.coordinates[0]
                ),
                float(
                    node.coordinates[1]
                ),
                float(
                    node.coordinates[2]
                ),
            )
            key = (
                normalized_instance,
                label,
            )
            by_key[
                key
            ] = {
                'instance': instance_name,
                'label': label,
                'coordinates': coordinates,
                'node': node,
            }
            by_label.setdefault(
                label,
                []
            ).append(
                by_key[
                    key
                ]
            )

    return {
        'by_key': by_key,
        'by_label': by_label,
    }


def coordinates_equal(
        first,
        second):

    return (
        abs(
            first[0] -
            second[0]
        ) <= NODE_COORD_TOL and
        abs(
            first[1] -
            second[1]
        ) <= NODE_COORD_TOL and
        abs(
            first[2] -
            second[2]
        ) <= NODE_COORD_TOL
    )


def resolve_node_record(
        node,
        node_index,
        instance_hint=None):

    label = object_label(
        node
    )
    coordinates = object_coordinates(
        node
    )

    if label is None or coordinates is None:
        return None

    instance_name = object_instance_name(
        node
    )

    if not instance_name:
        instance_name = (
            instance_hint
            if instance_hint is not None
            else ''
        )

    if instance_name:
        key = (
            normalize_name(
                instance_name
            ),
            label,
        )

        if key in node_index[
                'by_key']:
            return node_index[
                'by_key'
            ][
                key
            ]

    candidates = node_index[
        'by_label'
    ].get(
        label,
        []
    )

    exact = []

    for candidate in candidates:
        if coordinates_equal(
                candidate[
                    'coordinates'
                ],
                coordinates):
            exact.append(
                candidate
            )

    if len(exact) == 1:
        return exact[0]

    if len(candidates) == 1:
        return candidates[0]

    return {
        'instance': (
            instance_name
            if instance_name
            else 'UNRESOLVED'
        ),
        'label': label,
        'coordinates': coordinates,
        'node': node,
    }


def node_record_key(record):
    return (
        normalize_name(
            record[
                'instance'
            ]
        ),
        int(
            record[
                'label'
            ]
        ),
    )


def node_records_from_region(
        region,
        node_index,
        instance_hint=None):

    records = {}
    node_value = None

    try:
        node_value = region.nodes
    except Exception:
        node_value = None

    for node in flatten_objects(
            node_value,
            is_node_object):
        record = resolve_node_record(
            node,
            node_index,
            instance_hint=instance_hint,
        )

        if record is None:
            continue

        records[
            node_record_key(
                record
            )
        ] = record

    if len(records) > 0:
        return records

    element_value = None

    try:
        element_value = region.elements
    except Exception:
        element_value = None

    for element in flatten_objects(
            element_value,
            is_element_object):
        element_instance = object_instance_name(
            element
        )

        if not element_instance:
            element_instance = instance_hint

        for node_label in element.connectivity:
            try:
                label = int(
                    node_label
                )
            except Exception:
                continue

            if element_instance:
                key = (
                    normalize_name(
                        element_instance
                    ),
                    label,
                )

                if key in node_index[
                        'by_key']:
                    records[
                        key
                    ] = node_index[
                        'by_key'
                    ][
                        key
                    ]
                    continue

            candidates = node_index[
                'by_label'
            ].get(
                label,
                []
            )

            if len(candidates) == 1:
                record = candidates[0]
                records[
                    node_record_key(
                        record
                    )
                ] = record

    return records


def all_odb_node_sets(odb):
    records = []

    for set_name, node_set in repository_items(
            odb.rootAssembly.nodeSets):
        records.append(
            {
                'scope': 'ROOT_ASSEMBLY',
                'instance_hint': None,
                'name': set_name,
                'object': node_set,
            }
        )

    for instance_name, instance in repository_items(
            odb.rootAssembly.instances):
        for set_name, node_set in repository_items(
                instance.nodeSets):
            records.append(
                {
                    'scope': (
                        'INSTANCE:%s' %
                        instance_name
                    ),
                    'instance_hint': instance_name,
                    'name': set_name,
                    'object': node_set,
                }
            )

    return tuple(
        records
    )


def all_odb_element_sets(odb):
    records = []

    for set_name, element_set in repository_items(
            odb.rootAssembly.elementSets):
        records.append(
            {
                'scope': 'ROOT_ASSEMBLY',
                'instance_hint': None,
                'name': set_name,
                'object': element_set,
            }
        )

    for instance_name, instance in repository_items(
            odb.rootAssembly.instances):
        for set_name, element_set in repository_items(
                instance.elementSets):
            records.append(
                {
                    'scope': (
                        'INSTANCE:%s' %
                        instance_name
                    ),
                    'instance_hint': instance_name,
                    'name': set_name,
                    'object': element_set,
                }
            )

    return tuple(
        records
    )


def all_odb_surfaces(odb):
    records = []

    for surface_name, surface in repository_items(
            odb.rootAssembly.surfaces):
        records.append(
            {
                'scope': 'ROOT_ASSEMBLY',
                'instance_hint': None,
                'name': surface_name,
                'object': surface,
            }
        )

    for instance_name, instance in repository_items(
            odb.rootAssembly.instances):
        for surface_name, surface in repository_items(
                instance.surfaces):
            records.append(
                {
                    'scope': (
                        'INSTANCE:%s' %
                        instance_name
                    ),
                    'instance_hint': instance_name,
                    'name': surface_name,
                    'object': surface,
                }
            )

    return tuple(
        records
    )


def name_matches(
        actual,
        expected):

    actual_normalized = normalize_name(
        actual
    )
    expected_normalized = normalize_name(
        expected
    )

    if actual_normalized == expected_normalized:
        return True

    separators = (
        '.',
        '_',
        ':',
        '/',
        '\\',
    )

    for separator in separators:
        if actual_normalized.endswith(
                separator +
                expected_normalized):
            return True

    return False


def record_instance_names(records):
    names = {}

    for record in records:
        instance_hint = record.get(
            'instance_hint',
            None,
        )

        if not instance_hint:
            scope = normalize_name(
                record.get(
                    'scope',
                    '',
                )
            )

            if scope.startswith(
                    'INSTANCE:'):
                instance_hint = record[
                    'scope'
                ].split(
                    ':',
                    1,
                )[1]

        if not instance_hint:
            continue

        names[
            normalize_name(
                instance_hint
            )
        ] = text(
            instance_hint
        )

    ordered = list(
        names.values()
    )
    ordered.sort(
        key=lambda item: (
            -len(
                normalize_name(
                    item
                )
            ),
            normalize_name(
                item
            ),
        )
    )

    return tuple(
        ordered
    )


def decode_assembly_qualified_region_name(
        expected_name,
        instance_names):

    expected = normalize_name(
        expected_name
    )
    candidates = []

    if expected.startswith(
            'ASSEMBLY_'):
        candidates.append(
            expected[
                len('ASSEMBLY_'):
            ]
        )

    candidates.append(
        expected
    )

    for candidate in candidates:
        for instance_name in instance_names:
            normalized_instance = normalize_name(
                instance_name
            )

            for separator in (
                    '_',
                    '.',
                    ':'):
                prefix = (
                    normalized_instance +
                    separator
                )

                if not candidate.startswith(
                        prefix):
                    continue

                local_name = candidate[
                    len(prefix):
                ]

                if not local_name:
                    continue

                return {
                    'qualified': True,
                    'instance_name': instance_name,
                    'local_name': local_name,
                    'source': expected,
                    'separator': separator,
                }

    if '.' in expected:
        first, second = expected.split(
            '.',
            1,
        )

        for instance_name in instance_names:
            if (
                    normalize_name(
                        instance_name
                    ) ==
                    normalize_name(
                        first
                    )):
                return {
                    'qualified': True,
                    'instance_name': instance_name,
                    'local_name': second,
                    'source': expected,
                    'separator': '.',
                }

    return {
        'qualified': False,
        'instance_name': '',
        'local_name': expected,
        'source': expected,
        'separator': '',
    }


def record_scope_instance_name(record):
    instance_hint = record.get(
        'instance_hint',
        None,
    )

    if instance_hint:
        return text(
            instance_hint
        )

    scope = text(
        record.get(
            'scope',
            '',
        )
    )

    if normalize_name(
            scope).startswith(
                'INSTANCE:'):
        return scope.split(
            ':',
            1,
        )[1]

    return ''


def find_named_region_records(
        records,
        expected_name):

    instance_names = record_instance_names(
        records
    )
    decoded = (
        decode_assembly_qualified_region_name(
            expected_name,
            instance_names,
        )
    )

    direct_exact = []
    qualified_exact = []
    local_tail = []

    for record in records:
        actual_name = normalize_name(
            record[
                'name'
            ]
        )
        record_instance = normalize_name(
            record_scope_instance_name(
                record
            )
        )

        if (
                actual_name ==
                normalize_name(
                    expected_name
                )):
            direct_exact.append(
                record
            )
            continue

        if decoded[
                'qualified']:
            if (
                    record_instance ==
                    normalize_name(
                        decoded[
                            'instance_name'
                        ]
                    ) and
                    actual_name ==
                    normalize_name(
                        decoded[
                            'local_name'
                        ]
                    )):
                qualified_exact.append(
                    record
                )
                continue

            if (
                    record_instance ==
                    normalize_name(
                        decoded[
                            'instance_name'
                        ]
                    ) and
                    name_matches(
                        actual_name,
                        decoded[
                            'local_name'
                        ]
                    )):
                local_tail.append(
                    record
                )
                continue

        if name_matches(
                actual_name,
                expected_name):
            local_tail.append(
                record
            )

    if len(direct_exact) > 0:
        result = tuple(
            direct_exact
        )
        mode = 'DIRECT_EXACT'
    elif len(qualified_exact) > 0:
        result = tuple(
            qualified_exact
        )
        mode = (
            'ASSEMBLY_QUALIFIED_TO_'
            'INSTANCE_LOCAL_EXACT'
        )
    else:
        result = tuple(
            local_tail
        )
        mode = 'TAIL_FALLBACK'

    print(
        'REGION_NAME_RESOLUTION='
        'EXPECTED:%s|QUALIFIED:%s|'
        'DECODED_INSTANCE:%s|DECODED_LOCAL:%s|'
        'MODE:%s|MATCHES:%d' % (
            expected_name,
            (
                'YES'
                if decoded[
                    'qualified'
                ]
                else 'NO'
            ),
            (
                decoded[
                    'instance_name'
                ]
                if decoded[
                    'qualified'
                ]
                else 'NONE'
            ),
            decoded[
                'local_name'
            ],
            mode,
            len(
                result
            ),
        )
    )

    return result

def parse_ties(blocks):
    ties = []

    for block in blocks:
        if block[
                'keyword'] != 'TIE':
            continue

        name = block[
            'params'
        ].get(
            'NAME',
            '',
        )
        line_number, data_line = (
            first_nonempty_data_line(
                block
            )
        )
        pieces = split_csv(
            data_line
        )

        require(
            len(pieces) >= 2,
            (
                'TIE_DATA_LINE_INSUFFICIENT:'
                'NAME=%s|LINE=%s|DATA=%s' % (
                    name,
                    text(
                        line_number
                    ),
                    data_line,
                )
            ),
        )

        ties.append(
            {
                'name': name,
                'secondary_surface': pieces[0],
                'main_surface': pieces[1],
                'line_number': block[
                    'line_number'
                ],
                'params': block[
                    'params'
                ],
            }
        )

    return tuple(
        ties
    )


def parse_contact_pairs(blocks):
    contacts = []

    for block in blocks:
        if block[
                'keyword'] != 'CONTACT PAIR':
            continue

        line_number, data_line = (
            first_nonempty_data_line(
                block
            )
        )
        pieces = split_csv(
            data_line
        )

        contact_name = block[
            'params'
        ].get(
            'CPSET',
            (
                'CONTACT_PAIR_LINE_%d' %
                block[
                    'line_number'
                ]
            ),
        )

        contacts.append(
            {
                'name': contact_name,
                'secondary_surface': (
                    pieces[0]
                    if len(pieces) >= 1
                    else ''
                ),
                'main_surface': (
                    pieces[1]
                    if len(pieces) >= 2
                    else ''
                ),
                'mechanical_constraint': block[
                    'params'
                ].get(
                    'MECHANICAL CONSTRAINT',
                    '',
                ),
                'interaction': block[
                    'params'
                ].get(
                    'INTERACTION',
                    '',
                ),
                'line_number': block[
                    'line_number'
                ],
            }
        )

    return tuple(
        contacts
    )


def parse_couplings(blocks):
    couplings = []

    for index, block in enumerate(
            blocks):
        if block[
                'keyword'] != 'COUPLING':
            continue

        kinematic = False

        if (
                index + 1 <
                len(blocks) and
                blocks[
                    index + 1
                ][
                    'keyword'
                ] ==
                'KINEMATIC'):
            kinematic = True

        couplings.append(
            {
                'name': (
                    'COUPLING_LINE_%d' %
                    block[
                        'line_number'
                    ]
                ),
                'ref_node': block[
                    'params'
                ].get(
                    'REF NODE',
                    '',
                ),
                'surface': block[
                    'params'
                ].get(
                    'SURFACE',
                    '',
                ),
                'kinematic': kinematic,
                'line_number': block[
                    'line_number'
                ],
            }
        )

    return tuple(
        couplings
    )


def region_nodes_by_name(
        surface_records,
        expected_name,
        node_index):

    matches = find_named_region_records(
        surface_records,
        expected_name,
    )
    combined = {}

    for record in matches:
        nodes = node_records_from_region(
            record[
                'object'
            ],
            node_index,
            instance_hint=record[
                'instance_hint'
            ],
        )
        combined.update(
            nodes
        )

    return (
        matches,
        combined,
    )


def node_group_signature(records):
    payload = []

    for key in sorted(
            records.keys()):
        record = records[
            key
        ]
        payload.append(
            '%s:%d:%.12g:%.12g:%.12g' % (
                normalize_name(
                    record[
                        'instance'
                    ]
                ),
                record[
                    'label'
                ],
                record[
                    'coordinates'
                ][0],
                record[
                    'coordinates'
                ][1],
                record[
                    'coordinates'
                ][2],
            )
        )

    digest = hashlib.sha256()
    digest.update(
        '\n'.join(
            payload
        ).encode(
            'ascii'
        )
    )

    return digest.hexdigest()


def print_node_group(
        prefix,
        records):

    by_instance = {}

    for key, record in records.items():
        instance_name = record[
            'instance'
        ]
        by_instance.setdefault(
            instance_name,
            []
        ).append(
            record
        )

    print(
        '%s_GROUP='
        'UNIQUE_NODES:%d|INSTANCES:%d|'
        'SIGNATURE_SHA256:%s' % (
            prefix,
            len(
                records
            ),
            len(
                by_instance
            ),
            node_group_signature(
                records
            ),
        )
    )

    for instance_name in sorted(
            by_instance.keys(),
            key=lambda item: item.upper()):
        node_list = by_instance[
            instance_name
        ]
        node_list.sort(
            key=lambda item: item[
                'label'
            ]
        )

        xs = [
            item[
                'coordinates'
            ][0]
            for item in node_list
        ]
        ys = [
            item[
                'coordinates'
            ][1]
            for item in node_list
        ]
        zs = [
            item[
                'coordinates'
            ][2]
            for item in node_list
        ]
        labels = [
            item[
                'label'
            ]
            for item in node_list
        ]

        print(
            '%s_INSTANCE='
            'INSTANCE:%s|COUNT:%d|'
            'LABEL_MIN:%d|LABEL_MAX:%d|'
            'BBOX_LOW:(%.9g,%.9g,%.9g)|'
            'BBOX_HIGH:(%.9g,%.9g,%.9g)|'
            'DETAIL_LIMIT:%d|DETAIL_OMITTED:%d' % (
                prefix,
                instance_name,
                len(node_list),
                min(labels),
                max(labels),
                min(xs),
                min(ys),
                min(zs),
                max(xs),
                max(ys),
                max(zs),
                MAX_NODE_DETAIL_PER_INSTANCE,
                max(
                    0,
                    len(node_list) -
                    MAX_NODE_DETAIL_PER_INSTANCE,
                ),
            )
        )

        for item in node_list[
                :MAX_NODE_DETAIL_PER_INSTANCE]:
            print(
                '%s_NODE_SAMPLE='
                'INSTANCE:%s|LABEL:%d|'
                'COORD:(%.12g,%.12g,%.12g)' % (
                    prefix,
                    instance_name,
                    item[
                        'label'
                    ],
                    item[
                        'coordinates'
                    ][0],
                    item[
                        'coordinates'
                    ][1],
                    item[
                        'coordinates'
                    ][2],
                )
            )

def find_warning_kinematic_set(
        node_set_records,
        node_index):

    matches = find_named_region_records(
        node_set_records,
        WARN_KINEMATIC_NODE_SET_NAME,
    )

    require(
        len(matches) > 0,
        (
            'WARN_KINEMATIC_NODE_SET_NOT_FOUND:%s' %
            WARN_KINEMATIC_NODE_SET_NAME
        ),
    )

    combined = {}

    for record in matches:
        combined.update(
            node_records_from_region(
                record[
                    'object'
                ],
                node_index,
                instance_hint=record[
                    'instance_hint'
                ],
            )
        )

    require(
        len(combined) > 0,
        'WARN_KINEMATIC_NODE_SET_EMPTY',
    )

    print(
        'WARN_KINEMATIC_NODE_SET_AUDIT='
        'REQUESTED:%s|MATCH_RECORDS:%d|'
        'UNIQUE_NODES:%d|PASS:YES' % (
            WARN_KINEMATIC_NODE_SET_NAME,
            len(matches),
            len(combined),
        )
    )

    for record in matches:
        print(
            'WARN_KINEMATIC_NODE_SET_MATCH='
            'SCOPE:%s|NAME:%s' % (
                record[
                    'scope'
                ],
                record[
                    'name'
                ],
            )
        )

    print_node_group(
        'WARN_KINEMATIC',
        combined,
    )

    return combined


def audit_warn_nodes_against_contacts_and_constraints(
        warn_nodes,
        contacts,
        couplings,
        ties,
        surface_records,
        node_index):

    set_context(
        'AUDIT_WARN_KINEMATIC_NODE_MEMBERSHIP',
        WARN_KINEMATIC_NODE_SET_NAME,
    )

    warn_keys = set(
        warn_nodes.keys()
    )
    contact_memberships = {}
    coupling_memberships = {}
    tie_memberships = {}

    for contact in contacts:
        for role in (
                'secondary_surface',
                'main_surface'):
            surface_name = contact[
                role
            ]

            if not surface_name:
                continue

            matches, nodes = region_nodes_by_name(
                surface_records,
                surface_name,
                node_index,
            )
            intersection = (
                warn_keys.intersection(
                    set(
                        nodes.keys()
                    )
                )
            )

            if len(intersection) > 0:
                membership_name = (
                    '%s:%s' % (
                        contact[
                            'name'
                        ],
                        role,
                    )
                )
                contact_memberships[
                    membership_name
                ] = intersection

                print(
                    'WARN_KINEMATIC_CONTACT_MEMBERSHIP='
                    'CONTACT:%s|ROLE:%s|'
                    'SURFACE:%s|SURFACE_MATCHES:%d|'
                    'INTERSECTION_NODES:%d|'
                    'MECHANICAL_CONSTRAINT:%s|'
                    'INTERACTION:%s' % (
                        contact[
                            'name'
                        ],
                        role,
                        surface_name,
                        len(matches),
                        len(intersection),
                        contact[
                            'mechanical_constraint'
                        ],
                        contact[
                            'interaction'
                        ],
                    )
                )

    for coupling in couplings:
        if not coupling[
                'kinematic']:
            continue

        surface_name = coupling[
            'surface'
        ]

        if not surface_name:
            continue

        matches, nodes = region_nodes_by_name(
            surface_records,
            surface_name,
            node_index,
        )
        intersection = (
            warn_keys.intersection(
                set(
                    nodes.keys()
                )
            )
        )

        if len(intersection) > 0:
            coupling_memberships[
                coupling[
                    'name'
                ]
            ] = intersection

            print(
                'WARN_KINEMATIC_COUPLING_MEMBERSHIP='
                'COUPLING:%s|SURFACE:%s|'
                'SURFACE_MATCHES:%d|'
                'INTERSECTION_NODES:%d|REF_NODE:%s' % (
                    coupling[
                        'name'
                    ],
                    surface_name,
                    len(matches),
                    len(intersection),
                    coupling[
                        'ref_node'
                    ],
                )
            )

    for tie in ties:
        for role in (
                'secondary_surface',
                'main_surface'):
            surface_name = tie[
                role
            ]
            matches, nodes = region_nodes_by_name(
                surface_records,
                surface_name,
                node_index,
            )
            intersection = (
                warn_keys.intersection(
                    set(
                        nodes.keys()
                    )
                )
            )

            if len(intersection) > 0:
                membership_name = (
                    '%s:%s' % (
                        tie[
                            'name'
                        ],
                        role,
                    )
                )
                tie_memberships[
                    membership_name
                ] = intersection

                print(
                    'WARN_KINEMATIC_TIE_MEMBERSHIP='
                    'TIE:%s|ROLE:%s|SURFACE:%s|'
                    'SURFACE_MATCHES:%d|'
                    'INTERSECTION_NODES:%d' % (
                        tie[
                            'name'
                        ],
                        role,
                        surface_name,
                        len(matches),
                        len(intersection),
                    )
                )

    for key in sorted(
            warn_keys):
        contact_names = []
        coupling_names = []
        tie_names = []

        for name, membership in contact_memberships.items():
            if key in membership:
                contact_names.append(
                    name
                )

        for name, membership in coupling_memberships.items():
            if key in membership:
                coupling_names.append(
                    name
                )

        for name, membership in tie_memberships.items():
            if key in membership:
                tie_names.append(
                    name
                )

        record = warn_nodes[
            key
        ]

        print(
            'WARN_KINEMATIC_NODE_MEMBERSHIP='
            'INSTANCE:%s|LABEL:%d|'
            'CONTACTS:%s|COUPLINGS:%s|TIES:%s' % (
                record[
                    'instance'
                ],
                record[
                    'label'
                ],
                (
                    ';'.join(
                        sorted(
                            contact_names
                        )
                    )
                    if contact_names
                    else 'NONE'
                ),
                (
                    ';'.join(
                        sorted(
                            coupling_names
                        )
                    )
                    if coupling_names
                    else 'NONE'
                ),
                (
                    ';'.join(
                        sorted(
                            tie_names
                        )
                    )
                    if tie_names
                    else 'NONE'
                ),
            )
        )

    exact_conflict_mapped = (
        len(contact_memberships) > 0 and
        len(coupling_memberships) > 0
    )

    print(
        'WARN_KINEMATIC_CONFLICT_MAPPING_RESULT='
        'WARN_NODES:%d|'
        'CONTACT_MEMBERSHIP_GROUPS:%d|'
        'KINEMATIC_COUPLING_MEMBERSHIP_GROUPS:%d|'
        'TIE_MEMBERSHIP_GROUPS:%d|'
        'CONTACT_AND_COUPLING_CONFLICT_MAPPED:%s' % (
            len(warn_nodes),
            len(contact_memberships),
            len(coupling_memberships),
            len(tie_memberships),
            (
                'YES'
                if exact_conflict_mapped
                else 'NO'
            ),
        )
    )

    return {
        'contact_memberships': contact_memberships,
        'coupling_memberships': coupling_memberships,
        'tie_memberships': tie_memberships,
        'exact_conflict_mapped': exact_conflict_mapped,
    }


def find_element_set_nodes(
        element_set_records,
        expected_name,
        node_index):

    matches = find_named_region_records(
        element_set_records,
        expected_name,
    )
    combined = {}

    for record in matches:
        combined.update(
            node_records_from_region(
                record[
                    'object'
                ],
                node_index,
                instance_hint=record[
                    'instance_hint'
                ],
            )
        )

    return (
        matches,
        combined,
    )


def audit_embedded_tie_intersections(
        ties,
        surface_records,
        element_set_records,
        node_index):

    set_context(
        'AUDIT_EMBEDDED_TIE_INTERSECTIONS',
        PBL_EMBEDDED_ELEMENT_SET_NAME,
    )

    matches, embedded_nodes = (
        find_element_set_nodes(
            element_set_records,
            PBL_EMBEDDED_ELEMENT_SET_NAME,
            node_index,
        )
    )

    require(
        len(matches) > 0,
        (
            'PBL_EMBEDDED_ELEMENT_SET_NOT_FOUND:%s' %
            PBL_EMBEDDED_ELEMENT_SET_NAME
        ),
    )
    require(
        len(embedded_nodes) > 0,
        'PBL_EMBEDDED_ELEMENT_SET_NODE_RESOLUTION_EMPTY',
    )

    print(
        'PBL_EMBEDDED_NODE_REGION_AUDIT='
        'ELEMENT_SET:%s|MATCH_RECORDS:%d|'
        'UNIQUE_NODES:%d|PASS:YES' % (
            PBL_EMBEDDED_ELEMENT_SET_NAME,
            len(matches),
            len(embedded_nodes),
        )
    )

    embedded_keys = set(
        embedded_nodes.keys()
    )
    affected_ties = []

    for tie in ties:
        secondary_matches, secondary_nodes = (
            region_nodes_by_name(
                surface_records,
                tie[
                    'secondary_surface'
                ],
                node_index,
            )
        )
        main_matches, main_nodes = (
            region_nodes_by_name(
                surface_records,
                tie[
                    'main_surface'
                ],
                node_index,
            )
        )

        secondary_intersection = (
            embedded_keys.intersection(
                set(
                    secondary_nodes.keys()
                )
            )
        )
        main_intersection = (
            embedded_keys.intersection(
                set(
                    main_nodes.keys()
                )
            )
        )

        if (
                len(
                    secondary_intersection
                ) == 0 and
                len(
                    main_intersection
                ) == 0):
            continue

        affected_ties.append(
            tie[
                'name'
            ]
        )

        print(
            'PBL_EMBEDDED_TIE_INTERSECTION='
            'TIE:%s|'
            'SECONDARY_SURFACE:%s|SECONDARY_MATCHES:%d|'
            'SECONDARY_INTERSECTION_NODES:%d|'
            'MAIN_SURFACE:%s|MAIN_MATCHES:%d|'
            'MAIN_INTERSECTION_NODES:%d' % (
                tie[
                    'name'
                ],
                tie[
                    'secondary_surface'
                ],
                len(
                    secondary_matches
                ),
                len(
                    secondary_intersection
                ),
                tie[
                    'main_surface'
                ],
                len(
                    main_matches
                ),
                len(
                    main_intersection
                ),
            )
        )

        intersection_records = {}

        for key in secondary_intersection:
            intersection_records[
                key
            ] = embedded_nodes[
                key
            ]

        for key in main_intersection:
            intersection_records[
                key
            ] = embedded_nodes[
                key
            ]

        print_node_group(
            (
                'PBL_EMBEDDED_TIE_%s' %
                normalize_name(
                    tie[
                        'name'
                    ]
                ).replace(
                    ' ',
                    '_'
                )
            ),
            intersection_records,
        )

    print(
        'PBL_EMBEDDED_TIE_INTERSECTION_RESULT='
        'AFFECTED_TIE_COUNT:%d|'
        'AFFECTED_TIES:%s|'
        'AUTO_REMOVAL_WARNING_SOURCE_MAPPED:%s' % (
            len(affected_ties),
            (
                ';'.join(
                    sorted(
                        affected_ties
                    )
                )
                if affected_ties
                else 'NONE'
            ),
            (
                'YES'
                if affected_ties
                else 'NO'
            ),
        )
    )

    return {
        'embedded_node_count': len(
            embedded_nodes
        ),
        'affected_ties': tuple(
            sorted(
                affected_ties
            )
        ),
        'mapped': len(
            affected_ties
        ) > 0,
    }


def vector_subtract(
        first,
        second):

    return (
        first[0] - second[0],
        first[1] - second[1],
        first[2] - second[2],
    )


def vector_cross(
        first,
        second):

    return (
        (
            first[1] *
            second[2]
        ) -
        (
            first[2] *
            second[1]
        ),
        (
            first[2] *
            second[0]
        ) -
        (
            first[0] *
            second[2]
        ),
        (
            first[0] *
            second[1]
        ) -
        (
            first[1] *
            second[0]
        ),
    )


def vector_dot(
        first,
        second):

    return (
        first[0] * second[0] +
        first[1] * second[1] +
        first[2] * second[2]
    )


def vector_norm(vector):
    return math.sqrt(
        vector_dot(
            vector,
            vector
        )
    )


def normalized_vector(vector):
    magnitude = vector_norm(
        vector
    )

    require(
        magnitude > 0.0,
        'ZERO_VECTOR_CANNOT_BE_NORMALIZED',
    )

    return (
        vector[0] / magnitude,
        vector[1] / magnitude,
        vector[2] / magnitude,
    )


def fit_surface_plane_and_bbox(nodes):
    records = list(
        nodes.values()
    )

    require(
        len(records) >= 3,
        'SURFACE_HAS_FEWER_THAN_THREE_NODES',
    )

    coordinates = [
        record[
            'coordinates'
        ]
        for record in records
    ]
    origin = coordinates[0]
    first_vector = None
    second_vector = None

    for coordinate in coordinates[1:]:
        candidate = vector_subtract(
            coordinate,
            origin,
        )

        if (
                vector_norm(
                    candidate
                ) >
                NODE_COORD_TOL):
            first_vector = candidate
            break

    require(
        first_vector is not None,
        'SURFACE_PLANE_FIRST_VECTOR_NOT_FOUND',
    )

    for coordinate in coordinates[1:]:
        candidate = vector_subtract(
            coordinate,
            origin,
        )
        cross_value = vector_cross(
            first_vector,
            candidate,
        )

        if (
                vector_norm(
                    cross_value
                ) >
                NODE_COORD_TOL):
            second_vector = candidate
            break

    require(
        second_vector is not None,
        'SURFACE_PLANE_SECOND_VECTOR_NOT_FOUND',
    )

    normal = normalized_vector(
        vector_cross(
            first_vector,
            second_vector,
        )
    )
    axis_u = normalized_vector(
        first_vector
    )
    axis_v = normalized_vector(
        vector_cross(
            normal,
            axis_u,
        )
    )

    projected_u = []
    projected_v = []
    normal_offsets = []

    for coordinate in coordinates:
        relative = vector_subtract(
            coordinate,
            origin,
        )
        projected_u.append(
            vector_dot(
                relative,
                axis_u,
            )
        )
        projected_v.append(
            vector_dot(
                relative,
                axis_v,
            )
        )
        normal_offsets.append(
            vector_dot(
                relative,
                normal,
            )
        )

    return {
        'origin': origin,
        'normal': normal,
        'axis_u': axis_u,
        'axis_v': axis_v,
        'u_min': min(
            projected_u
        ),
        'u_max': max(
            projected_u
        ),
        'v_min': min(
            projected_v
        ),
        'v_max': max(
            projected_v
        ),
        'master_planarity_max_abs': max(
            abs(value)
            for value in normal_offsets
        ),
    }


def point_plane_bbox_metrics(
        coordinate,
        plane):

    relative = vector_subtract(
        coordinate,
        plane[
            'origin'
        ],
    )
    u_value = vector_dot(
        relative,
        plane[
            'axis_u'
        ],
    )
    v_value = vector_dot(
        relative,
        plane[
            'axis_v'
        ],
    )
    normal_value = vector_dot(
        relative,
        plane[
            'normal'
        ],
    )

    outside_u = 0.0
    outside_v = 0.0

    if u_value < plane[
            'u_min']:
        outside_u = (
            plane[
                'u_min'
            ] -
            u_value
        )
    elif u_value > plane[
            'u_max']:
        outside_u = (
            u_value -
            plane[
                'u_max'
            ]
        )

    if v_value < plane[
            'v_min']:
        outside_v = (
            plane[
                'v_min'
            ] -
            v_value
        )
    elif v_value > plane[
            'v_max']:
        outside_v = (
            v_value -
            plane[
                'v_max'
            ]
        )

    bbox_outside_distance = math.sqrt(
        outside_u * outside_u +
        outside_v * outside_v
    )

    return {
        'u': u_value,
        'v': v_value,
        'signed_normal': normal_value,
        'abs_normal': abs(
            normal_value
        ),
        'bbox_outside_distance': (
            bbox_outside_distance
        ),
        'inside_master_bbox': (
            bbox_outside_distance <=
            NODE_COORD_TOL
        ),
    }


def percentile(
        values,
        fraction):

    require(
        len(values) > 0,
        'PERCENTILE_EMPTY_VALUES',
    )

    sorted_values = list(
        values
    )
    sorted_values.sort()

    if len(sorted_values) == 1:
        return sorted_values[0]

    index = (
        fraction *
        (
            len(sorted_values) -
            1
        )
    )
    lower = int(
        math.floor(
            index
        )
    )
    upper = int(
        math.ceil(
            index
        )
    )

    if lower == upper:
        return sorted_values[
            lower
        ]

    weight = index - lower

    return (
        sorted_values[
            lower
        ] *
        (
            1.0 -
            weight
        ) +
        sorted_values[
            upper
        ] *
        weight
    )


def diagnostic_node_set_candidates(
        node_set_records,
        node_index):

    candidates = []

    tokens = (
        'WARN',
        'TIE',
        'SLAVE',
        'SECONDARY',
        'UNTIED',
        'NOTTIED',
        'TIED',
        'CNS',
        'INTERSECT',
        'OVER',
        'PENET',
        'CONTACT',
    )

    for record in node_set_records:
        normalized = normalize_name(
            record[
                'name'
            ]
        )

        if not any(
                token in normalized
                for token in tokens):
            continue

        nodes = node_records_from_region(
            record[
                'object'
            ],
            node_index,
            instance_hint=record[
                'instance_hint'
            ],
        )

        candidates.append(
            {
                'scope': record[
                    'scope'
                ],
                'name': record[
                    'name'
                ],
                'nodes': nodes,
            }
        )

    return tuple(
        candidates
    )


def scalar_data_value(data):
    try:
        return float(
            data
        )
    except Exception:
        pass

    try:
        if len(data) == 1:
            return float(
                data[0]
            )
    except Exception:
        pass

    return None


def tiedstatus_inventory(odb):
    inventory = []

    for step_name, step in repository_items(
            odb.steps):
        for frame_index, frame in enumerate(
                step.frames):
            for field_name, field in repository_items(
                    frame.fieldOutputs):
                if normalize_name(
                        field_name
                ) != 'TIEDSTATUS':
                    continue

                values = {}

                for value in field.values:
                    node_label = getattr(
                        value,
                        'nodeLabel',
                        None,
                    )

                    if node_label is None:
                        continue

                    instance_name = ''

                    try:
                        instance_name = (
                            value.instance.name
                        )
                    except Exception:
                        instance_name = (
                            object_instance_name(
                                value
                            )
                        )

                    if not instance_name:
                        continue

                    scalar = scalar_data_value(
                        value.data
                    )

                    if scalar is None:
                        continue

                    key = (
                        normalize_name(
                            instance_name
                        ),
                        int(
                            node_label
                        ),
                    )
                    values[
                        key
                    ] = scalar

                inventory.append(
                    {
                        'step': step_name,
                        'frame_index': frame_index,
                        'field_name': field_name,
                        'values': values,
                    }
                )

    return tuple(
        inventory
    )


def audit_four_gs_uhpc_ties(
        ties,
        surface_records,
        node_set_candidates,
        node_index,
        tiedstatus_records):

    set_context(
        'AUDIT_FOUR_GS_UHPC_TIES',
        'FOUR_TARGET_TIES',
    )

    ties_by_name = {}

    for tie in ties:
        ties_by_name[
            normalize_name(
                tie[
                    'name'
                ]
            )
        ] = tie

    exact_status_available_for_all = True
    tie_results = []

    for target_name in TARGET_GS_UHPC_TIE_NAMES:
        normalized_target = normalize_name(
            target_name
        )

        require(
            normalized_target in ties_by_name,
            (
                'TARGET_GS_UHPC_TIE_NOT_FOUND:%s' %
                target_name
            ),
        )

        tie = ties_by_name[
            normalized_target
        ]

        main_matches, main_nodes = (
            region_nodes_by_name(
                surface_records,
                tie[
                    'main_surface'
                ],
                node_index,
            )
        )
        secondary_matches, secondary_nodes = (
            region_nodes_by_name(
                surface_records,
                tie[
                    'secondary_surface'
                ],
                node_index,
            )
        )

        require(
            len(main_nodes) > 0,
            (
                'GS_UHPC_TIE_MAIN_SURFACE_NODE_RESOLUTION_EMPTY:%s' %
                target_name
            ),
        )
        require(
            len(secondary_nodes) > 0,
            (
                'GS_UHPC_TIE_SECONDARY_SURFACE_NODE_RESOLUTION_EMPTY:%s' %
                target_name
            ),
        )

        plane = fit_surface_plane_and_bbox(
            main_nodes
        )
        metrics = {}

        for key, record in secondary_nodes.items():
            metrics[
                key
            ] = point_plane_bbox_metrics(
                record[
                    'coordinates'
                ],
                plane,
            )

        normal_distances = [
            item[
                'abs_normal'
            ]
            for item in metrics.values()
        ]
        bbox_distances = [
            item[
                'bbox_outside_distance'
            ]
            for item in metrics.values()
        ]
        outside_bbox_keys = [
            key
            for key, item in metrics.items()
            if not item[
                'inside_master_bbox'
            ]
        ]

        candidate_intersections = []

        for candidate in node_set_candidates:
            intersection = (
                set(
                    secondary_nodes.keys()
                ).intersection(
                    set(
                        candidate[
                            'nodes'
                        ].keys()
                    )
                )
            )

            if len(intersection) == 0:
                continue

            candidate_intersections.append(
                (
                    candidate[
                        'scope'
                    ],
                    candidate[
                        'name'
                    ],
                    len(
                        intersection
                    ),
                )
            )

            print(
                'GS_UHPC_TIE_DIAGNOSTIC_SET_INTERSECTION='
                'TIE:%s|SET_SCOPE:%s|SET_NAME:%s|'
                'INTERSECTION_NODES:%d' % (
                    target_name,
                    candidate[
                        'scope'
                    ],
                    candidate[
                        'name'
                    ],
                    len(
                        intersection
                    ),
                )
            )

        tiedstatus_summary = None

        if len(tiedstatus_records) > 0:
            for field_record in tiedstatus_records:
                values = field_record[
                    'values'
                ]
                status_values = []

                for key in secondary_nodes.keys():
                    if key in values:
                        status_values.append(
                            values[
                                key
                            ]
                        )

                if len(status_values) == 0:
                    continue

                tied_count = 0
                not_tied_count = 0
                not_secondary_count = 0
                other_count = 0

                for value in status_values:
                    rounded = int(
                        round(
                            value
                        )
                    )

                    if abs(
                            value -
                            1.0) <= 1.0e-8:
                        tied_count += 1
                    elif abs(
                            value -
                            2.0) <= 1.0e-8:
                        not_tied_count += 1
                    elif abs(
                            value -
                            0.0) <= 1.0e-8:
                        not_secondary_count += 1
                    else:
                        other_count += 1

                tiedstatus_summary = {
                    'step': field_record[
                        'step'
                    ],
                    'frame_index': field_record[
                        'frame_index'
                    ],
                    'value_count': len(
                        status_values
                    ),
                    'tied': tied_count,
                    'not_tied': not_tied_count,
                    'not_secondary': (
                        not_secondary_count
                    ),
                    'other': other_count,
                }
                break

        if tiedstatus_summary is None:
            exact_status_available_for_all = False

        print(
            'GS_UHPC_TIE_TARGET_AUDIT='
            'TIE:%s|'
            'SECONDARY_SURFACE:%s|SECONDARY_MATCHES:%d|'
            'SECONDARY_TOTAL_NODES:%d|'
            'MAIN_SURFACE:%s|MAIN_MATCHES:%d|'
            'MAIN_TOTAL_NODES:%d|'
            'MASTER_PLANARITY_MAX_ABS:%.12g|'
            'SECONDARY_NORMAL_GAP_MAX:%.12g|'
            'SECONDARY_NORMAL_GAP_P95:%.12g|'
            'SECONDARY_OUTSIDE_MASTER_BBOX_NODES:%d|'
            'SECONDARY_OUTSIDE_MASTER_BBOX_MAX:%.12g|'
            'DIAGNOSTIC_SET_INTERSECTIONS:%d|'
            'TIEDSTATUS_AVAILABLE:%s' % (
                target_name,
                tie[
                    'secondary_surface'
                ],
                len(
                    secondary_matches
                ),
                len(
                    secondary_nodes
                ),
                tie[
                    'main_surface'
                ],
                len(
                    main_matches
                ),
                len(
                    main_nodes
                ),
                plane[
                    'master_planarity_max_abs'
                ],
                max(
                    normal_distances
                ),
                percentile(
                    normal_distances,
                    0.95,
                ),
                len(
                    outside_bbox_keys
                ),
                max(
                    bbox_distances
                ),
                len(
                    candidate_intersections
                ),
                (
                    'YES'
                    if tiedstatus_summary is not None
                    else 'NO'
                ),
            )
        )

        if tiedstatus_summary is not None:
            print(
                'GS_UHPC_TIE_TIEDSTATUS='
                'TIE:%s|STEP:%s|FRAME_INDEX:%d|'
                'VALUES:%d|TIED:%d|NOT_TIED:%d|'
                'NOT_SECONDARY:%d|OTHER:%d' % (
                    target_name,
                    tiedstatus_summary[
                        'step'
                    ],
                    tiedstatus_summary[
                        'frame_index'
                    ],
                    tiedstatus_summary[
                        'value_count'
                    ],
                    tiedstatus_summary[
                        'tied'
                    ],
                    tiedstatus_summary[
                        'not_tied'
                    ],
                    tiedstatus_summary[
                        'not_secondary'
                    ],
                    tiedstatus_summary[
                        'other'
                    ],
                )
            )

        outside_records = {}

        for key in outside_bbox_keys:
            outside_records[
                key
            ] = secondary_nodes[
                key
            ]

        if len(outside_records) > 0:
            print_node_group(
                (
                    'GS_UHPC_TIE_OUTSIDE_BBOX_%s' %
                    normalize_name(
                        target_name
                    ).replace(
                        ' ',
                        '_'
                    )
                ),
                outside_records,
            )

        tie_results.append(
            {
                'name': target_name,
                'secondary_count': len(
                    secondary_nodes
                ),
                'main_count': len(
                    main_nodes
                ),
                'tiedstatus': tiedstatus_summary,
                'diagnostic_intersections': (
                    tuple(
                        candidate_intersections
                    )
                ),
                'outside_bbox_count': len(
                    outside_bbox_keys
                ),
                'normal_gap_max': max(
                    normal_distances
                ),
                'bbox_outside_max': max(
                    bbox_distances
                ),
            }
        )

    print(
        'FOUR_GS_UHPC_TIE_AUDIT_RESULT='
        'TARGET_TIES:4|'
        'EXACT_TIEDSTATUS_AVAILABLE_FOR_ALL:%s|'
        'GEOMETRIC_PROJECTION_DIAGNOSTIC_AVAILABLE:YES|'
        'DIAGNOSTIC_NODE_SET_INTERSECTION_AVAILABLE:YES' % (
            'YES'
            if exact_status_available_for_all
            else 'NO'
        )
    )

    return {
        'ties': tuple(
            tie_results
        ),
        'exact_tiedstatus_available_for_all': (
            exact_status_available_for_all
        ),
    }


def diagnostic_context_blocks(
        text_paths):

    contexts = []
    recorded = {}

    for path in text_paths:
        lines = read_text_lines(
            path
        )

        for line_index, line in enumerate(
                lines):
            upper = line.upper()
            matched_terms = [
                term
                for term in SEARCH_CONTEXT_TERMS
                if term in upper
            ]

            if len(matched_terms) == 0:
                continue

            start = max(
                0,
                line_index -
                MAX_CONTEXT_BEFORE,
            )
            end = min(
                len(lines),
                line_index +
                MAX_CONTEXT_AFTER +
                1,
            )
            key = (
                normalize_path(
                    path
                ),
                start,
                end,
            )

            if key in recorded:
                continue

            recorded[
                key
            ] = True
            contexts.append(
                {
                    'path': path,
                    'start': start,
                    'end': end,
                    'anchor_line': (
                        line_index + 1
                    ),
                    'matched_terms': tuple(
                        matched_terms
                    ),
                    'lines': tuple(
                        lines[
                            start:
                            end
                        ]
                    ),
                }
            )

    contexts.sort(
        key=lambda item: (
            item[
                'path'
            ].upper(),
            item[
                'start'
            ],
        )
    )

    return tuple(
        contexts
    )


def print_diagnostic_contexts(
        contexts):

    for index, context in enumerate(
            contexts,
            1):
        print(
            'DIAGNOSTIC_CONTEXT_BEGIN='
            'INDEX:%02d|FILE:%s|'
            'ANCHOR_LINE:%d|START_LINE:%d|END_LINE:%d|'
            'MATCHED_TERMS:%s' % (
                index,
                context[
                    'path'
                ],
                context[
                    'anchor_line'
                ],
                context[
                    'start'
                ] + 1,
                context[
                    'end'
                ],
                ';'.join(
                    context[
                        'matched_terms'
                    ]
                ),
            )
        )

        for offset, line in enumerate(
                context[
                    'lines'
                ]):
            print(
                'DIAGNOSTIC_CONTEXT_LINE='
                'CONTEXT:%02d|LINE:%d|TEXT:%s' % (
                    index,
                    context[
                        'start'
                    ] +
                    offset +
                    1,
                    line,
                )
            )

        print(
            'DIAGNOSTIC_CONTEXT_END=INDEX:%02d' %
            index
        )


def candidate_overclosure_sets(
        node_set_candidates):

    result = []

    for candidate in node_set_candidates:
        normalized = normalize_name(
            candidate[
                'name'
            ]
        )

        if (
                'OVER' in normalized or
                'PENET' in normalized or
                'CONTACT' in normalized or
                'INITIAL' in normalized):
            result.append(
                candidate
            )

    return tuple(
        result
    )


def copen_inventory(
        odb,
        contacts,
        surface_records,
        node_index):

    records = []
    copen_fields_found = 0

    for step_name, step in repository_items(
            odb.steps):
        for frame_index, frame in enumerate(
                step.frames):
            for field_name, field in repository_items(
                    frame.fieldOutputs):
                if normalize_name(
                        field_name
                ) != 'COPEN':
                    continue

                copen_fields_found += 1
                values = {}

                for value in field.values:
                    node_label = getattr(
                        value,
                        'nodeLabel',
                        None,
                    )

                    if node_label is None:
                        continue

                    instance_name = ''

                    try:
                        instance_name = (
                            value.instance.name
                        )
                    except Exception:
                        instance_name = (
                            object_instance_name(
                                value
                            )
                        )

                    if not instance_name:
                        continue

                    scalar = scalar_data_value(
                        value.data
                    )

                    if scalar is None:
                        continue

                    key = (
                        normalize_name(
                            instance_name
                        ),
                        int(
                            node_label
                        ),
                    )
                    values[
                        key
                    ] = scalar

                for contact in contacts:
                    secondary_name = contact[
                        'secondary_surface'
                    ]

                    if not secondary_name:
                        continue

                    matches, secondary_nodes = (
                        region_nodes_by_name(
                            surface_records,
                            secondary_name,
                            node_index,
                        )
                    )
                    contact_values = []

                    for key in secondary_nodes.keys():
                        if key in values:
                            contact_values.append(
                                (
                                    key,
                                    values[
                                        key
                                    ],
                                )
                            )

                    if len(contact_values) == 0:
                        continue

                    negative_values = [
                        item
                        for item in contact_values
                        if item[1] < 0.0
                    ]

                    minimum = min(
                        item[1]
                        for item in contact_values
                    )
                    maximum = max(
                        item[1]
                        for item in contact_values
                    )

                    record = {
                        'step': step_name,
                        'frame_index': frame_index,
                        'contact': contact[
                            'name'
                        ],
                        'secondary_surface': (
                            secondary_name
                        ),
                        'surface_matches': len(
                            matches
                        ),
                        'values': len(
                            contact_values
                        ),
                        'negative_count': len(
                            negative_values
                        ),
                        'minimum': minimum,
                        'maximum': maximum,
                    }
                    records.append(
                        record
                    )

                    print(
                        'COPEN_CONTACT_PAIR_AUDIT='
                        'STEP:%s|FRAME_INDEX:%d|CONTACT:%s|'
                        'SECONDARY_SURFACE:%s|'
                        'SURFACE_MATCHES:%d|VALUES:%d|'
                        'NEGATIVE_OVERCLOSURE_NODES:%d|'
                        'COPEN_MIN:%.12g|COPEN_MAX:%.12g' % (
                            step_name,
                            frame_index,
                            contact[
                                'name'
                            ],
                            secondary_name,
                            len(
                                matches
                            ),
                            len(
                                contact_values
                            ),
                            len(
                                negative_values
                            ),
                            minimum,
                            maximum,
                        )
                    )

    print(
        'COPEN_FIELD_INVENTORY='
        'COPEN_FIELDS_FOUND:%d|'
        'CONTACT_PAIR_RECORDS:%d|'
        'EXACT_OVERCLOSURE_FROM_COPEN_AVAILABLE:%s' % (
            copen_fields_found,
            len(records),
            (
                'YES'
                if copen_fields_found > 0
                else 'NO'
            ),
        )
    )

    return {
        'field_count': copen_fields_found,
        'records': tuple(
            records
        ),
        'available': (
            copen_fields_found > 0
        ),
    }


def audit_initial_overclosure(
        odb,
        contacts,
        surface_records,
        node_set_candidates,
        node_index,
        text_paths):

    set_context(
        'AUDIT_INITIAL_OVERCLOSURE',
        'CONTACT_PAIRS',
    )

    contexts = diagnostic_context_blocks(
        text_paths
    )
    print_diagnostic_contexts(
        contexts
    )

    overclosure_sets = (
        candidate_overclosure_sets(
            node_set_candidates
        )
    )

    print(
        'OVERCLOSURE_DIAGNOSTIC_NODE_SET_COUNT=%d' %
        len(overclosure_sets)
    )

    for candidate in overclosure_sets:
        print(
            'OVERCLOSURE_DIAGNOSTIC_NODE_SET='
            'SCOPE:%s|NAME:%s|NODES:%d' % (
                candidate[
                    'scope'
                ],
                candidate[
                    'name'
                ],
                len(
                    candidate[
                        'nodes'
                    ]
                ),
            )
        )

    copen_result = copen_inventory(
        odb,
        contacts,
        surface_records,
        node_index,
    )

    contact_pair_mentions = {}

    for context in contexts:
        joined = normalize_name(
            ' '.join(
                context[
                    'lines'
                ]
            )
        )

        for contact in contacts:
            contact_name = normalize_name(
                contact[
                    'name'
                ]
            )

            if (
                    contact_name and
                    contact_name in joined):
                contact_pair_mentions[
                    contact[
                        'name'
                    ]
                ] = (
                    contact_pair_mentions.get(
                        contact[
                            'name'
                        ],
                        0,
                    ) + 1
                )

    for contact_name in sorted(
            contact_pair_mentions.keys()):
        print(
            'OVERCLOSURE_CONTEXT_CONTACT_PAIR_MENTION='
            'CONTACT:%s|CONTEXT_COUNT:%d' % (
                contact_name,
                contact_pair_mentions[
                    contact_name
                ],
            )
        )

    exact_pair_identified = False
    exact_max_overclosure_available = False

    if copen_result[
            'available']:
        negative_records = [
            record
            for record in copen_result[
                'records'
            ]
            if record[
                'negative_count'
            ] > 0
        ]
        exact_pair_identified = (
            len(
                negative_records
            ) > 0
        )
        exact_max_overclosure_available = (
            len(
                negative_records
            ) > 0
        )
    elif len(
            contact_pair_mentions) == 1:
        exact_pair_identified = True

    print(
        'INITIAL_OVERCLOSURE_DIAGNOSTIC_RESULT='
        'TEXT_CONTEXT_BLOCKS:%d|'
        'DIAGNOSTIC_NODE_SETS:%d|'
        'CONTACT_PAIR_CONTEXT_MENTIONS:%d|'
        'COPEN_AVAILABLE:%s|'
        'EXACT_CONTACT_PAIR_IDENTIFIED:%s|'
        'EXACT_MAX_OVERCLOSURE_AVAILABLE:%s' % (
            len(contexts),
            len(overclosure_sets),
            len(
                contact_pair_mentions
            ),
            (
                'YES'
                if copen_result[
                    'available'
                ]
                else 'NO'
            ),
            (
                'YES'
                if exact_pair_identified
                else 'NO'
            ),
            (
                'YES'
                if exact_max_overclosure_available
                else 'NO'
            ),
        )
    )

    return {
        'contexts': contexts,
        'diagnostic_sets': overclosure_sets,
        'copen': copen_result,
        'contact_pair_mentions': (
            contact_pair_mentions
        ),
        'exact_pair_identified': (
            exact_pair_identified
        ),
        'exact_max_available': (
            exact_max_overclosure_available
        ),
    }


def print_odb_repository_inventory(
        odb,
        node_set_records,
        element_set_records,
        surface_records):

    print(
        'ODB_REPOSITORY_INVENTORY='
        'INSTANCES:%d|ROOT_NODESETS:%d|'
        'ROOT_ELEMENTSETS:%d|ROOT_SURFACES:%d|'
        'ALL_NODESET_RECORDS:%d|'
        'ALL_ELEMENTSET_RECORDS:%d|'
        'ALL_SURFACE_RECORDS:%d|STEPS:%d' % (
            len(
                odb.rootAssembly.instances
            ),
            len(
                odb.rootAssembly.nodeSets
            ),
            len(
                odb.rootAssembly.elementSets
            ),
            len(
                odb.rootAssembly.surfaces
            ),
            len(
                node_set_records
            ),
            len(
                element_set_records
            ),
            len(
                surface_records
            ),
            len(
                odb.steps
            ),
        )
    )

    for record in node_set_records:
        normalized = normalize_name(
            record[
                'name'
            ]
        )

        if (
                'WARN' in normalized or
                'TIE' in normalized or
                'OVER' in normalized or
                'PENET' in normalized or
                'CONTACT' in normalized):
            print(
                'ODB_DIAGNOSTIC_NODESET_INVENTORY='
                'SCOPE:%s|NAME:%s' % (
                    record[
                        'scope'
                    ],
                    record[
                        'name'
                    ],
                )
            )

    for step_name, step in repository_items(
            odb.steps):
        print(
            'ODB_STEP_INVENTORY='
            'STEP:%s|FRAMES:%d' % (
                step_name,
                len(
                    step.frames
                ),
            )
        )

        for frame_index, frame in enumerate(
                step.frames):
            field_names = native_sorted_keys(
                frame.fieldOutputs
            )

            print(
                'ODB_FRAME_FIELD_INVENTORY='
                'STEP:%s|FRAME_INDEX:%d|'
                'FIELD_COUNT:%d|FIELDS:%s' % (
                    step_name,
                    frame_index,
                    len(
                        field_names
                    ),
                    ';'.join(
                        field_names
                    ),
                )
            )


def print_header():
    print(
        'UCFT_T120_PBL_REPAIR_ASSEMBLY_QUALIFIED_REGION_'
        'COMBINED_READ_ONLY_DIAGNOSTIC_BEGIN'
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
        'TARGET_MODEL_NAME=%s' %
        TARGET_MODEL_NAME
    )
    print(
        'CANONICAL_INPUT_PATH=%s' %
        CANONICAL_INPUT_PATH
    )
    print(
        'DATA_CHECK_JOB_NAME=%s' %
        DATA_CHECK_JOB_NAME
    )
    print(
        'DIAGNOSTIC_SCOPE='
        'WARNNODECNSINTERSECTKINC;'
        'FOUR_GS_UHPC_TIES;'
        'EMBEDDED_TIE_INTERSECTION;'
        'INITIAL_OVERCLOSURE'
    )
    print(
        'MODEL_CREATE_OR_MODIFY_AUTHORIZED=NO'
    )
    print(
        'JOB_CREATE_OR_SUBMIT_AUTHORIZED=NO'
    )
    print(
        'WRITEINPUT_AUTHORIZED=NO'
    )
    print(
        'DATA_CHECK_AUTHORIZED=NO'
    )
    print(
        'FORMAL_SOLVE_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )
    print(
        'FILESYSTEM_WRITE_OR_DELETE_AUTHORIZED=NO'
    )
    print(
        'AUDIT_MODE=READ_ONLY'
    )
    print(
        'NO_FURTHER_WARNING_RECLASSIFICATION_LOOP=YES'
    )
    print(
        'REV26_FAILURE_CLASS=ASSEMBLY_QUALIFIED_REGION_NAME_'
        'NOT_MAPPED_TO_ODB_INSTANCE_LOCAL_REGION'
    )
    print(
        'REV27_REGION_POLICY=DECODE_LONGEST_ODB_INSTANCE_PREFIX_'
        'THEN_MATCH_INSTANCE_SCOPE_AND_LOCAL_REGION_EXACTLY'
    )
    print(
        'REV27_NODE_OUTPUT_POLICY=INSTANCE_SUMMARY_SIGNATURE_'
        'AND_BOUNDED_SAMPLES'
    )


def main():
    print_header()

    odb = None
    pass_status = False
    result_warn = None
    result_ties = None
    result_embedded = None
    result_overclosure = None

    try:
        context = audit_preflight()
        model = context[
            'model'
        ]
        blocks = context[
            'canonical_blocks'
        ]
        ties = parse_ties(
            blocks
        )
        contacts = parse_contact_pairs(
            blocks
        )
        couplings = parse_couplings(
            blocks
        )

        print(
            'CANONICAL_CONSTRAINT_INVENTORY='
            'TIES:%d|CONTACT_PAIRS:%d|'
            'COUPLINGS:%d|KINEMATIC_COUPLINGS:%d' % (
                len(ties),
                len(contacts),
                len(couplings),
                len(
                    [
                        item
                        for item in couplings
                        if item[
                            'kinematic'
                        ]
                    ]
                ),
            )
        )

        require(
            len(contacts) == 16,
            (
                'CONTACT_PAIR_COUNT_MISMATCH:'
                'EXPECTED=16:ACTUAL=%d' %
                len(contacts)
            ),
        )
        require(
            len(couplings) == 26,
            (
                'COUPLING_COUNT_MISMATCH:'
                'EXPECTED=26:ACTUAL=%d' %
                len(couplings)
            ),
        )
        require(
            len(ties) == 42,
            (
                'TIE_COUNT_MISMATCH:'
                'EXPECTED=42:ACTUAL=%d' %
                len(ties)
            ),
        )

        set_context(
            'OPEN_DATA_CHECK_ODB',
            context[
                'odb_path'
            ],
        )
        odb = openOdb(
            path=context[
                'odb_path'
            ],
            readOnly=True,
        )

        node_index = build_odb_node_index(
            odb
        )
        node_set_records = all_odb_node_sets(
            odb
        )
        element_set_records = (
            all_odb_element_sets(
                odb
            )
        )
        surface_records = all_odb_surfaces(
            odb
        )

        print_odb_repository_inventory(
            odb,
            node_set_records,
            element_set_records,
            surface_records,
        )

        node_set_candidates = (
            diagnostic_node_set_candidates(
                node_set_records,
                node_index,
            )
        )
        tiedstatus_records = tiedstatus_inventory(
            odb
        )

        print(
            'TIEDSTATUS_FIELD_RECORD_COUNT=%d' %
            len(
                tiedstatus_records
            )
        )

        warn_nodes = find_warning_kinematic_set(
            node_set_records,
            node_index,
        )
        result_warn = (
            audit_warn_nodes_against_contacts_and_constraints(
                warn_nodes,
                contacts,
                couplings,
                ties,
                surface_records,
                node_index,
            )
        )
        result_ties = audit_four_gs_uhpc_ties(
            ties,
            surface_records,
            node_set_candidates,
            node_index,
            tiedstatus_records,
        )
        result_embedded = (
            audit_embedded_tie_intersections(
                ties,
                surface_records,
                element_set_records,
                node_index,
            )
        )
        result_overclosure = (
            audit_initial_overclosure(
                odb,
                contacts,
                surface_records,
                node_set_candidates,
                node_index,
                context[
                    'text_paths'
                ],
            )
        )

        pass_status = True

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
            type(exception).__name__
        )
        print(
            'EXCEPTION_MESSAGE=%s' %
            text(exception)
        )
        traceback.print_exc()

    finally:
        if odb is not None:
            try:
                odb.close()
                print(
                    'DATA_CHECK_ODB_CLOSED=YES'
                )
            except Exception as exception:
                print(
                    'DATA_CHECK_ODB_CLOSE_ERROR='
                    'EXCEPTION_TYPE:%s|MESSAGE:%s' % (
                        type(
                            exception
                        ).__name__,
                        text(
                            exception
                        ),
                    )
                )

    if pass_status:
        exact_warn = (
            result_warn is not None and
            result_warn[
                'exact_conflict_mapped'
            ]
        )
        exact_ties = (
            result_ties is not None and
            result_ties[
                'exact_tiedstatus_available_for_all'
            ]
        )
        exact_embedded = (
            result_embedded is not None and
            result_embedded[
                'mapped'
            ]
        )
        exact_overclosure_pair = (
            result_overclosure is not None and
            result_overclosure[
                'exact_pair_identified'
            ]
        )
        exact_overclosure_max = (
            result_overclosure is not None and
            result_overclosure[
                'exact_max_available'
            ]
        )

        all_four_exact = (
            exact_warn and
            exact_ties and
            exact_embedded and
            exact_overclosure_pair and
            exact_overclosure_max
        )

        print(
            'FOUR_ITEM_DIAGNOSTIC_COMPLETION='
            'KINEMATIC_CONTACT_CONFLICT_EXACT:%s|'
            'FOUR_GS_UHPC_TIE_STATUS_EXACT:%s|'
            'EMBEDDED_TIE_OVERLAP_EXACT:%s|'
            'INITIAL_OVERCLOSURE_PAIR_EXACT:%s|'
            'INITIAL_OVERCLOSURE_MAX_EXACT:%s|'
            'ALL_FOUR_ITEMS_EXACT:%s' % (
                (
                    'YES'
                    if exact_warn
                    else 'NO'
                ),
                (
                    'YES'
                    if exact_ties
                    else 'NO'
                ),
                (
                    'YES'
                    if exact_embedded
                    else 'NO'
                ),
                (
                    'YES'
                    if exact_overclosure_pair
                    else 'NO'
                ),
                (
                    'YES'
                    if exact_overclosure_max
                    else 'NO'
                ),
                (
                    'YES'
                    if all_four_exact
                    else 'NO'
                ),
            )
        )
        print(
            'ASSEMBLY_QUALIFIED_REGION_COMBINED_DIAGNOSTIC_REV27=PASS'
        )
        print(
            'MODEL_CHANGED=NO'
        )
        print(
            'DATA_CHECK_REPEATED=NO'
        )
        print(
            'FORMAL_SOLVE_PERFORMED=NO'
        )
        print(
            'REPAIR_SCRIPT_GENERATION_AUTHORIZED_FROM_THIS_LOG=%s' %
            (
                'YES'
                if all_four_exact
                else 'CONDITIONAL_USE_EXACT_ITEMS_AND_'
                'DO_NOT_GUESS_UNAVAILABLE_VALUES'
            )
        )
        print(
            'NEXT_STEP=GENERATE_ONE_COMBINED_REPAIR_VERSION_'
            'FROM_REV27_OBJECT_LEVEL_RESULTS_THEN_RUN_'
            'ONE_DATA_CHECK_ONLY'
        )
        print(
            'SCRIPT_END=NORMAL'
        )
        return

    print(
        'ASSEMBLY_QUALIFIED_REGION_COMBINED_DIAGNOSTIC_REV27=FAILED_SAFE'
    )
    print(
        'MODEL_CHANGED=NO'
    )
    print(
        'DATA_CHECK_REPEATED=NO'
    )
    print(
        'FORMAL_SOLVE_PERFORMED=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

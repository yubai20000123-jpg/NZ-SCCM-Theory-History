# -*- coding: ascii -*-
from abaqus import mdb

import hashlib
import os
import re
import traceback


SCRIPT_NAME = (
    'UCFT_T120_PBL_REPAIR_REV23_DATA_CHECK_WARNING_'
    'GRANULARITY_READ_ONLY_AUDIT_REV25.py'
)
SCRIPT_REVISION = 25
SCRIPT_BUILD_MARKER = (
    'UCFT_T120_R25_WARNING_FIRST_LINE_10_'
    'FULL_BLOCK_14_GRANULARITY_READ_ONLY'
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
EXPECTED_ERROR_UNIQUE_COUNT = 0
EXPECTED_WARNING_OCCURRENCE_COUNT = 19
EXPECTED_WARNING_FIRST_LINE_UNIQUE_COUNT = 10
EXPECTED_WARNING_FULL_BLOCK_UNIQUE_COUNT = 14
EXPECTED_PBL_OLD_FAILURE_SIGNATURE_COUNT = 0
EXPECTED_EVIDENCE_FILE_COUNT = 13

TEXT_DIAGNOSTIC_EXTENSIONS = (
    '.com',
    '.dat',
    '.log',
    '.msg',
    '.prt',
    '.sta',
)

MAX_WARNING_BLOCK_LINES = 30

CATEGORY_ORDER = (
    'EMBEDDED_TIE_INTERSECTION',
    'KINEMATIC_CONSTRAINT_INTERSECTION',
    'TIE_SLAVE_NODE_STATUS',
    'CONTACT_INITIALIZATION',
    'SHELL_OUTPUT_REQUEST',
    'CONTACT_OUTPUT_REQUEST',
    'DISPLACEMENT_BOUNDARY',
    'SUMMARY_ONLY',
    'OTHER',
)

HIGH_PRIORITY_CATEGORIES = (
    'EMBEDDED_TIE_INTERSECTION',
    'KINEMATIC_CONSTRAINT_INTERSECTION',
    'TIE_SLAVE_NODE_STATUS',
    'CONTACT_INITIALIZATION',
)

OUTPUT_ONLY_CATEGORIES = (
    'SHELL_OUTPUT_REQUEST',
    'CONTACT_OUTPUT_REQUEST',
)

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


def parse_manifest(path):
    set_context(
        'PARSE_EVIDENCE_MANIFEST',
        path,
    )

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

            if '  ' not in payload:
                fail(
                    'MANIFEST_EVIDENCE_LINE_MISSING_DOUBLE_SPACE:'
                    'LINE=%d|TEXT=%s' % (
                        line_number,
                        stripped,
                    )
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

        if '=' not in stripped:
            fail(
                'MANIFEST_SCALAR_LINE_MISSING_EQUALS:'
                'LINE=%d|TEXT=%s' % (
                    line_number,
                    stripped,
                )
            )

        key, value = stripped.split(
            '=',
            1,
        )
        scalar[
            key.strip().upper()
        ] = value.strip()

    return {
        'scalar': scalar,
        'evidence': tuple(evidence),
    }


def integer_scalar(
        scalar,
        key):

    upper_key = key.upper()

    require(
        upper_key in scalar,
        (
            'MANIFEST_SCALAR_MISSING:%s' %
            upper_key
        ),
    )

    try:
        return int(
            scalar[
                upper_key
            ]
        )
    except Exception:
        fail(
            'MANIFEST_SCALAR_NOT_INTEGER:%s=%s' % (
                upper_key,
                scalar[
                    upper_key
                ],
            )
        )


def exact_scalar(
        scalar,
        key,
        expected_value):

    upper_key = key.upper()

    require(
        upper_key in scalar,
        (
            'MANIFEST_SCALAR_MISSING:%s' %
            upper_key
        ),
    )
    require(
        normalize_name(
            scalar[
                upper_key
            ]
        ) ==
        normalize_name(
            expected_value
        ),
        (
            'MANIFEST_SCALAR_MISMATCH:%s:'
            'EXPECTED=%s:ACTUAL=%s' % (
                upper_key,
                expected_value,
                scalar[
                    upper_key
                ],
            )
        ),
    )


def audit_environment_and_canonical():
    set_context(
        'AUDIT_ENVIRONMENT_AND_CANONICAL',
        CANONICAL_INPUT_PATH,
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
        (
            'CANONICAL_INPUT_SIZE_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_CANONICAL_INPUT_SIZE,
                os.path.getsize(
                    CANONICAL_INPUT_PATH
                ),
            )
        ),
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

    print(
        'ENVIRONMENT_AND_CANONICAL_AUDIT='
        'EXACT_CAE_PATH:YES|EXACT_CWD:YES|'
        'CANONICAL_INPUT_PRESENT:YES|'
        'CANONICAL_SIZE:1960498|'
        'CANONICAL_SHA256:%s|'
        'REV23_MANIFEST_PRESENT:YES|PASS:YES' %
        EXPECTED_CANONICAL_INPUT_SHA256
    )


def audit_manifest_and_evidence():
    set_context(
        'AUDIT_MANIFEST_AND_EVIDENCE',
        DATA_CHECK_MANIFEST_PATH,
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

    exact_scalar(
        scalar,
        'RESULT',
        EXPECTED_MANIFEST_RESULT,
    )
    exact_scalar(
        scalar,
        'JOB_STATUS',
        EXPECTED_JOB_STATUS,
    )
    exact_scalar(
        scalar,
        'CANONICAL_INPUT_PATH',
        CANONICAL_INPUT_PATH,
    )
    exact_scalar(
        scalar,
        'CANONICAL_INPUT_SHA256',
        EXPECTED_CANONICAL_INPUT_SHA256,
    )

    require(
        integer_scalar(
            scalar,
            'CANONICAL_INPUT_SIZE',
        ) ==
        EXPECTED_CANONICAL_INPUT_SIZE,
        'MANIFEST_CANONICAL_INPUT_SIZE_MISMATCH',
    )
    require(
        integer_scalar(
            scalar,
            'DIAGNOSTIC_ERROR_OCCURRENCE_COUNT',
        ) ==
        EXPECTED_ERROR_OCCURRENCE_COUNT,
        'MANIFEST_ERROR_OCCURRENCE_COUNT_MISMATCH',
    )
    require(
        integer_scalar(
            scalar,
            'DIAGNOSTIC_ERROR_UNIQUE_COUNT',
        ) ==
        EXPECTED_ERROR_UNIQUE_COUNT,
        'MANIFEST_ERROR_UNIQUE_COUNT_MISMATCH',
    )
    require(
        integer_scalar(
            scalar,
            'DIAGNOSTIC_WARNING_OCCURRENCE_COUNT',
        ) ==
        EXPECTED_WARNING_OCCURRENCE_COUNT,
        'MANIFEST_WARNING_OCCURRENCE_COUNT_MISMATCH',
    )
    require(
        integer_scalar(
            scalar,
            'DIAGNOSTIC_WARNING_UNIQUE_COUNT',
        ) ==
        EXPECTED_WARNING_UNIQUE_COUNT,
        'MANIFEST_WARNING_UNIQUE_COUNT_MISMATCH',
    )
    require(
        integer_scalar(
            scalar,
            'PBL_OLD_FAILURE_SIGNATURE_COUNT',
        ) ==
        EXPECTED_PBL_OLD_FAILURE_SIGNATURE_COUNT,
        'MANIFEST_PBL_OLD_FAILURE_COUNT_MISMATCH',
    )
    require(
        integer_scalar(
            scalar,
            'EVIDENCE_FILE_COUNT',
        ) ==
        EXPECTED_EVIDENCE_FILE_COUNT,
        'MANIFEST_EVIDENCE_FILE_COUNT_SCALAR_MISMATCH',
    )
    require(
        len(evidence) ==
        EXPECTED_EVIDENCE_FILE_COUNT,
        (
            'MANIFEST_EVIDENCE_HASH_LINE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_EVIDENCE_FILE_COUNT,
                len(evidence),
            )
        ),
    )

    normalized_paths = {}
    text_diagnostic_paths = []

    for expected_sha, evidence_path in evidence:
        normalized = normalize_path(
            evidence_path
        )

        require(
            normalized not in
            normalized_paths,
            (
                'DUPLICATE_EVIDENCE_PATH_IN_MANIFEST:%s' %
                evidence_path
            ),
        )
        normalized_paths[
            normalized
        ] = True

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
            actual_sha ==
            expected_sha,
            (
                'EVIDENCE_SHA256_MISMATCH:PATH=%s:'
                'EXPECTED=%s:ACTUAL=%s' % (
                    evidence_path,
                    expected_sha,
                    actual_sha,
                )
            ),
        )

        if (
                os.path.splitext(
                    evidence_path
                )[1].lower()
                in
                TEXT_DIAGNOSTIC_EXTENSIONS):
            text_diagnostic_paths.append(
                evidence_path
            )

    require(
        len(text_diagnostic_paths) > 0,
        'NO_TEXT_DIAGNOSTIC_FILES_IN_MANIFEST',
    )

    print(
        'REV23_MANIFEST_AND_EVIDENCE_AUDIT='
        'RESULT:PASS|JOB_STATUS:CHECK_COMPLETED|'
        'ERROR_OCCURRENCES:0|ERROR_UNIQUE:0|'
        'WARNING_OCCURRENCES:19|WARNING_UNIQUE:10|'
        'PBL_OLD_FAILURE_SIGNATURE_COUNT:0|'
        'EVIDENCE_FILES:13|'
        'ALL_EVIDENCE_SHA256_MATCH:YES|'
        'TEXT_DIAGNOSTIC_FILES:%d|PASS:YES' %
        len(text_diagnostic_paths)
    )

    return tuple(
        sorted(
            text_diagnostic_paths,
            key=lambda item: item.upper(),
        )
    )


def is_warning_start(line):
    upper = line.upper()

    return (
        '***WARNING' in upper or
        'ABAQUS WARNING' in upper
    )


def is_diagnostic_start(line):
    upper = line.upper()

    return (
        '***WARNING' in upper or
        '***ERROR' in upper or
        '***FATAL' in upper or
        'ABAQUS WARNING' in upper or
        'ABAQUS ERROR' in upper
    )


def extract_warning_blocks(path):
    lines = read_text_lines(
        path
    )
    blocks = []
    index = 0

    while index < len(lines):
        line = lines[index]

        if not is_warning_start(
                line):
            index += 1
            continue

        block_lines = [
            line
        ]
        cursor = index + 1
        blank_seen = False

        while (
                cursor < len(lines) and
                len(block_lines) <
                MAX_WARNING_BLOCK_LINES):
            candidate = lines[
                cursor
            ]

            if is_diagnostic_start(
                    candidate):
                break

            if not candidate.strip():
                if blank_seen:
                    break

                blank_seen = True
                block_lines.append(
                    candidate
                )
                cursor += 1
                continue

            if blank_seen:
                break

            block_lines.append(
                candidate
            )
            cursor += 1

        blocks.append(
            {
                'path': path,
                'start_line': index + 1,
                'lines': tuple(block_lines),
            }
        )
        index = max(
            cursor,
            index + 1,
        )

    return tuple(
        blocks
    )


def normalized_block_text(block):
    return normalize_name(
        ' '.join(
            block[
                'lines'
            ]
        )
    )


def classify_warning(block_text):
    upper = normalize_name(
        block_text
    )

    if (
            'EMBEDDED ELEMENT' in upper and
            'TIE' in upper):
        return 'EMBEDDED_TIE_INTERSECTION'

    if (
            'WARNNODECNSINTERSECTKINC' in upper or
            (
                'KINEMATIC' in upper and
                'CONSTRAINT' in upper
            )):
        return 'KINEMATIC_CONSTRAINT_INTERSECTION'

    if (
            (
                'SLAVE NODES' in upper and
                'TIE' in upper
            ) or
            'TIE DEFINITION' in upper):
        return 'TIE_SLAVE_NODE_STATUS'

    if (
            'CONTACT PAIRS THAT ARE NOT TIED' in upper or
            'UNRESOLVED INITIAL' in upper):
        return 'CONTACT_INITIALIZATION'

    if (
            'OUTPUT REQUEST LE' in upper or
            'OUTPUT REQUEST S ' in (
                upper + ' '
            )):
        return 'SHELL_OUTPUT_REQUEST'

    if 'CDISP' in upper:
        return 'CONTACT_OUTPUT_REQUEST'

    if (
            '*BOUNDARY,TYPE=DISPLACEMENT' in upper or
            '*BOUNDARY, TYPE=DISPLACEMENT' in upper):
        return 'DISPLACEMENT_BOUNDARY'

    if (
            'THERE ARE 9 WARNING MESSAGES' in upper or
            'WARNING MESSAGES IN THE DATA' in upper):
        return 'SUMMARY_ONLY'

    return 'OTHER'


def warning_identity(block):
    return normalized_block_text(
        block
    )


def warning_first_line_identity(block):
    require(
        len(block['lines']) > 0,
        'WARNING_BLOCK_HAS_NO_LINES',
    )

    return normalize_name(
        block['lines'][0]
    )


def collect_warning_inventory(paths):
    set_context(
        'COLLECT_WARNING_INVENTORY',
        DATA_CHECK_JOB_NAME,
    )

    occurrence_blocks = []

    for path in paths:
        occurrence_blocks.extend(
            extract_warning_blocks(
                path
            )
        )

    full_unique = {}
    first_line_unique = {}

    for block in occurrence_blocks:
        full_identity = warning_identity(
            block
        )
        first_identity = (
            warning_first_line_identity(
                block
            )
        )

        if full_identity not in full_unique:
            full_unique[full_identity] = {
                'count': 0,
                'category': classify_warning(
                    full_identity
                ),
                'first_line_identity': (
                    first_identity
                ),
                'first_block': block,
                'all_blocks': [],
            }

        full_unique[full_identity][
            'count'
        ] += 1
        full_unique[full_identity][
            'all_blocks'
        ].append(
            block
        )

        if first_identity not in first_line_unique:
            first_line_unique[
                first_identity
            ] = {
                'count': 0,
                'full_block_identities': {},
                'first_block': block,
            }

        first_line_unique[
            first_identity
        ][
            'count'
        ] += 1
        first_line_unique[
            first_identity
        ][
            'full_block_identities'
        ][
            full_identity
        ] = True

    full_identities = list(
        full_unique.keys()
    )
    full_identities.sort()

    first_identities = list(
        first_line_unique.keys()
    )
    first_identities.sort()

    full_unique_records = tuple(
        (
            identity,
            full_unique[identity],
        )
        for identity in full_identities
    )
    first_line_records = tuple(
        (
            identity,
            first_line_unique[identity],
        )
        for identity in first_identities
    )

    require(
        len(occurrence_blocks) ==
        EXPECTED_WARNING_OCCURRENCE_COUNT,
        (
            'WARNING_BLOCK_OCCURRENCE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_WARNING_OCCURRENCE_COUNT,
                len(occurrence_blocks),
            )
        ),
    )
    require(
        len(first_line_records) ==
        EXPECTED_WARNING_FIRST_LINE_UNIQUE_COUNT,
        (
            'WARNING_FIRST_LINE_UNIQUE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_WARNING_FIRST_LINE_UNIQUE_COUNT,
                len(first_line_records),
            )
        ),
    )
    require(
        len(full_unique_records) ==
        EXPECTED_WARNING_FULL_BLOCK_UNIQUE_COUNT,
        (
            'WARNING_FULL_BLOCK_UNIQUE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_WARNING_FULL_BLOCK_UNIQUE_COUNT,
                len(full_unique_records),
            )
        ),
    )

    print(
        'WARNING_GRANULARITY_RECONCILIATION='
        'OCCURRENCES:%d|'
        'UNIQUE_FIRST_LINES:%d|'
        'UNIQUE_FULL_BLOCKS:%d|'
        'FIRST_LINE_TO_FULL_BLOCK_EXPANSION:%d|'
        'PASS:YES' % (
            len(occurrence_blocks),
            len(first_line_records),
            len(full_unique_records),
            (
                len(full_unique_records) -
                len(first_line_records)
            ),
        )
    )

    for index, item in enumerate(
            first_line_records,
            1):
        first_identity = item[0]
        record = item[1]
        full_count = len(
            record[
                'full_block_identities'
            ]
        )

        print(
            'WARNING_FIRST_LINE_SIGNATURE='
            'INDEX:%02d|OCCURRENCES:%d|'
            'DISTINCT_FULL_BLOCKS:%d|TEXT:%s' % (
                index,
                record[
                    'count'
                ],
                full_count,
                first_identity,
            )
        )

    return (
        tuple(occurrence_blocks),
        first_line_records,
        full_unique_records,
    )

def print_full_warning_blocks(
        unique_records):

    category_counts = {}

    for index, item in enumerate(
            unique_records,
            1):
        identity = item[0]
        record = item[1]
        category = record[
            'category'
        ]
        first_block = record[
            'first_block'
        ]

        category_counts[
            category
        ] = (
            category_counts.get(
                category,
                0,
            ) + 1
        )

        print(
            'WARNING_BLOCK_BEGIN='
            'INDEX:%02d|CATEGORY:%s|OCCURRENCES:%d|'
            'FIRST_FILE:%s|FIRST_LINE:%d|LINE_COUNT:%d' % (
                index,
                category,
                record[
                    'count'
                ],
                first_block[
                    'path'
                ],
                first_block[
                    'start_line'
                ],
                len(
                    first_block[
                        'lines'
                    ]
                ),
            )
        )

        for line_index, line in enumerate(
                first_block[
                    'lines'
                ],
                1):
            print(
                'WARNING_BLOCK_LINE='
                'BLOCK:%02d|LINE:%02d|TEXT:%s' % (
                    index,
                    line_index,
                    line,
                )
            )

        source_occurrences = []

        for block in record[
                'all_blocks']:
            source_occurrences.append(
                '%s:%d' % (
                    block[
                        'path'
                    ],
                    block[
                        'start_line'
                    ],
                )
            )

        print(
            'WARNING_BLOCK_OCCURRENCE_LOCATIONS='
            'BLOCK:%02d|LOCATIONS:%s' % (
                index,
                ';'.join(
                    source_occurrences
                ),
            )
        )
        print(
            'WARNING_BLOCK_END=INDEX:%02d' %
            index
        )

    return category_counts


def print_category_summary(
        category_counts):

    high_priority_unique_count = 0
    output_only_unique_count = 0

    for category in CATEGORY_ORDER:
        count = category_counts.get(
            category,
            0,
        )

        if category in HIGH_PRIORITY_CATEGORIES:
            high_priority_unique_count += (
                count
            )

        if category in OUTPUT_ONLY_CATEGORIES:
            output_only_unique_count += (
                count
            )

        print(
            'WARNING_CATEGORY_SUMMARY='
            'CATEGORY:%s|UNIQUE_BLOCKS:%d' % (
                category,
                count,
            )
        )

    print(
        'WARNING_PRIORITY_SUMMARY='
        'HIGH_PRIORITY_UNIQUE_BLOCKS:%d|'
        'OUTPUT_ONLY_UNIQUE_BLOCKS:%d|'
        'TOTAL_UNIQUE_BLOCKS:%d' % (
            high_priority_unique_count,
            output_only_unique_count,
            sum(
                category_counts.values()
            ),
        )
    )

    return (
        high_priority_unique_count,
        output_only_unique_count,
    )


def extract_warning_reference_tokens(
        unique_records):

    tokens = {}

    patterns = (
        re.compile(
            r'\b(WARN[A-Z0-9_.-]+)\b',
            re.I,
        ),
        re.compile(
            r'\bNODE\s+SET\s+([A-Z0-9_.-]+)',
            re.I,
        ),
        re.compile(
            r'\bTIE\s+DEFINITION\s+([A-Z0-9_.-]+)',
            re.I,
        ),
    )

    for identity, record in unique_records:
        raw_text = ' '.join(
            record[
                'first_block'
            ][
                'lines'
            ]
        )

        for pattern in patterns:
            for match in pattern.findall(
                    raw_text):
                token = match.strip(
                    '.,;:()[]{}'
                )

                if not token:
                    continue

                tokens[
                    normalize_name(
                        token
                    )
                ] = token

    keys = list(
        tokens.keys()
    )
    keys.sort()

    return tuple(
        tokens[key]
        for key in keys
    )


def canonical_nset_member_counts():
    lines = read_text_lines(
        CANONICAL_INPUT_PATH
    )
    counts = {}
    index = 0

    while index < len(lines):
        stripped = lines[index].strip()

        if not stripped.upper().startswith(
                '*NSET'):
            index += 1
            continue

        params = {}

        for piece in stripped[
                1:
        ].split(',')[1:]:
            piece = piece.strip()

            if '=' in piece:
                key, value = piece.split(
                    '=',
                    1,
                )
                params[
                    normalize_name(key)
                ] = value.strip()

        nset_name = normalize_name(
            params.get(
                'NSET',
                '',
            )
        )

        if not nset_name:
            index += 1
            continue

        generate = (
            'GENERATE' in
            normalize_name(
                stripped
            )
        )
        values = []
        cursor = index + 1

        while cursor < len(lines):
            candidate = lines[
                cursor
            ].strip()

            if candidate.startswith('*'):
                break

            if candidate and not candidate.startswith(
                    '**'):
                for piece in candidate.split(','):
                    piece = piece.strip()

                    if not piece:
                        continue

                    try:
                        values.append(
                            int(piece)
                        )
                    except Exception:
                        pass

            cursor += 1

        if generate:
            count = 0

            for start in range(
                    0,
                    len(values),
                    3):
                if start + 2 >= len(values):
                    continue

                first = values[start]
                last = values[start + 1]
                increment = values[start + 2]

                if (
                        increment > 0 and
                        last >= first):
                    count += (
                        (
                            last -
                            first
                        ) // increment
                    ) + 1
        else:
            count = len(
                values
            )

        counts[
            nset_name
        ] = (
            counts.get(
                nset_name,
                0,
            ) + count
        )
        index = cursor

    return counts


def print_reference_token_inventory(
        unique_records):

    tokens = extract_warning_reference_tokens(
        unique_records
    )
    nset_counts = canonical_nset_member_counts()

    print(
        'WARNING_REFERENCE_TOKEN_COUNT=%d' %
        len(tokens)
    )

    for index, token in enumerate(
            tokens,
            1):
        normalized = normalize_name(
            token
        )

        print(
            'WARNING_REFERENCE_TOKEN='
            'INDEX:%02d|TOKEN:%s|'
            'CANONICAL_NSET_PRESENT:%s|'
            'CANONICAL_NSET_MEMBER_COUNT:%s' % (
                index,
                token,
                (
                    'YES'
                    if normalized in
                    nset_counts
                    else 'NO'
                ),
                (
                    text(
                        nset_counts[
                            normalized
                        ]
                    )
                    if normalized in
                    nset_counts
                    else 'UNAVAILABLE'
                ),
            )
        )

    return tokens


def print_header():
    print(
        'UCFT_T120_PBL_REPAIR_REV23_DATA_CHECK_WARNING_'
        'GRANULARITY_READ_ONLY_AUDIT_BEGIN'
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
        'CANONICAL_INPUT_PATH=%s' %
        CANONICAL_INPUT_PATH
    )
    print(
        'DATA_CHECK_JOB_NAME=%s' %
        DATA_CHECK_JOB_NAME
    )
    print(
        'DATA_CHECK_MANIFEST_PATH=%s' %
        DATA_CHECK_MANIFEST_PATH
    )
    print(
        'EXPECTED_WARNING_OCCURRENCES=19'
    )
    print(
        'EXPECTED_WARNING_FIRST_LINE_UNIQUE=10'
    )
    print(
        'EXPECTED_WARNING_FULL_BLOCK_UNIQUE=14'
    )
    print(
        'REV24_FAILURE_CLASS=FIRST_LINE_UNIQUE_COUNT_'
        'APPLIED_TO_FULL_WARNING_BLOCKS'
    )
    print(
        'REV25_GRANULARITY_POLICY='
        'TRACK_OCCURRENCES_FIRST_LINES_AND_FULL_BLOCKS_SEPARATELY'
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


def main():
    print_header()

    pass_status = False
    high_priority_count = -1
    output_only_count = -1

    try:
        audit_environment_and_canonical()
        diagnostic_paths = (
            audit_manifest_and_evidence()
        )
        (
            occurrence_blocks,
            first_line_records,
            unique_records,
        ) = collect_warning_inventory(
            diagnostic_paths
        )
        category_counts = (
            print_full_warning_blocks(
                unique_records
            )
        )
        (
            high_priority_count,
            output_only_count,
        ) = print_category_summary(
            category_counts
        )
        tokens = (
            print_reference_token_inventory(
                unique_records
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

    if pass_status:
        print(
            'REV23_DATA_CHECK_WARNING_GRANULARITY_AUDIT_REV25=PASS'
        )
        print(
            'REV23_DATA_CHECK_EXECUTION_RESULT_RETAINED=PASS'
        )
        print(
            'PBL_OLD_ERRNODEEMBEDDEDNODE_SIGNATURE_CLOSED=YES'
        )
        print(
            'WARNING_OCCURRENCE_COUNT_RECONCILED=19'
        )
        print(
            'WARNING_FIRST_LINE_UNIQUE_COUNT_RECONCILED=10'
        )
        print(
            'WARNING_FULL_BLOCK_UNIQUE_COUNT_RECONCILED=14'
        )
        print(
            'WARNING_FULL_BLOCK_EXPANSION_OVER_FIRST_LINES=4'
        )
        print(
            'HIGH_PRIORITY_WARNING_UNIQUE_BLOCK_COUNT=%d' %
            high_priority_count
        )
        print(
            'OUTPUT_ONLY_WARNING_UNIQUE_BLOCK_COUNT=%d' %
            output_only_count
        )
        print(
            'WARNING_ACCEPTABILITY_DECISION=DEFERRED_'
            'UNTIL_FULL_BLOCK_REVIEW'
        )
        print(
            'FORMAL_SOLVE_PREFLIGHT_AUTHORIZED_NOW=NO'
        )
        print(
            'FORMAL_SOLVE_AUTHORIZED_NOW=NO'
        )
        print(
            'NEXT_STEP=REVIEW_REV25_FULL_WARNING_BLOCKS_'
            'THEN_GENERATE_TARGETED_CONSTRAINT_INTERSECTION_'
            'READ_ONLY_PROBE_REV26'
        )
        print(
            'SCRIPT_END=NORMAL'
        )
        return

    print(
        'REV23_DATA_CHECK_WARNING_GRANULARITY_AUDIT_REV25=FAILED_SAFE'
    )
    print(
        'FORMAL_SOLVE_PREFLIGHT_AUTHORIZED_NOW=NO'
    )
    print(
        'FORMAL_SOLVE_AUTHORIZED_NOW=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

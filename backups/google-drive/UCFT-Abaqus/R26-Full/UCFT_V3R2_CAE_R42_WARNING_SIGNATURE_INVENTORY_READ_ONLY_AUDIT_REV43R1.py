# -*- coding: ascii -*-
from __future__ import print_function

import ast
import hashlib
import os
import re
import traceback


SCRIPT_NAME = (
    'UCFT_V3R2_CAE_R42_WARNING_SIGNATURE_INVENTORY_'
    'READ_ONLY_AUDIT_REV43R1.py'
)
SCRIPT_REVISION = 431
SCRIPT_BUILD_MARKER = (
    'UCFT_R42_99_WARNING_NORMALIZED_SIGNATURE_'
    'CLUSTER_INVENTORY_READ_ONLY_NO_MODEL_NO_JOB'
)

WORKING_DIRECTORY = r'C:\03SCI\abaqus-UCFT test'
TARGET_CAE_PATH = os.path.join(
    WORKING_DIRECTORY,
    'GS_boundary_CAE_NATIVE_R42.cae',
)
DATA_CHECK_JOB_NAME = 'UCFT_V3R2_CAE_R42_DC'
DAT_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '.dat',
)
MSG_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '.msg',
)

EXPECTED_TARGET_CAE_SIZE = 90177536
EXPECTED_DAT_ERROR_COUNT = 0
EXPECTED_DAT_WARNING_COUNT = 99

SIGNATURE_INVENTORY_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME +
    '_REV43R1_warning_signature_inventory.txt',
)
RAW_WARNING_EXTRACT_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME +
    '_REV43R1_raw_warning_blocks.txt',
)
CRITICAL_CANDIDATE_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME +
    '_REV43R1_critical_candidate_extract.txt',
)
SUMMARY_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME +
    '_REV43R1_summary.txt',
)
EVIDENCE_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME +
    '_REV43R1.evidence.sha256.txt',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'


class AuditError(Exception):
    pass


def text(value):
    try:
        return str(value)
    except Exception:
        try:
            return repr(value)
        except Exception:
            return '<UNPRINTABLE>'


def fail(message):
    raise AuditError(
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


def read_text(path):
    handle = open(
        path,
        'r',
    )

    try:
        return handle.read()
    finally:
        handle.close()


def read_lines(path):
    handle = open(
        path,
        'r',
    )

    try:
        return handle.readlines()
    finally:
        handle.close()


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


def source_guard():
    set_context(
        'SOURCE_GUARD',
        SCRIPT_NAME,
    )

    source_path = os.path.join(
        WORKING_DIRECTORY,
        SCRIPT_NAME,
    )

    require(
        os.path.isfile(
            source_path
        ),
        (
            'SCRIPT_NOT_FOUND:%s' %
            source_path
        ),
    )

    tree = ast.parse(
        read_text(
            source_path
        ),
        filename=source_path,
    )

    forbidden_calls = set(
        (
            'submit',
            'waitForCompletion',
            'save',
            'saveAs',
            'writeInput',
            'JobFromInputFile',
        )
    )
    forbidden_attribute = (
        'keyword' +
        'Block'
    )

    found_calls = []
    found_attributes = []

    for node in ast.walk(
            tree):
        if isinstance(
                node,
                ast.Call):
            call_name = None

            if isinstance(
                    node.func,
                    ast.Name):
                call_name = node.func.id
            elif isinstance(
                    node.func,
                    ast.Attribute):
                call_name = node.func.attr

            if call_name in forbidden_calls:
                found_calls.append(
                    (
                        int(
                            getattr(
                                node,
                                'lineno',
                                -1,
                            )
                        ),
                        call_name,
                    )
                )

        if (
                isinstance(
                    node,
                    ast.Attribute
                ) and
                node.attr ==
                forbidden_attribute):
            found_attributes.append(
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
            found_calls
        ) ==
        0,
        (
            'FORBIDDEN_CALLS:%s' %
            text(
                found_calls
            )
        ),
    )
    require(
        len(
            found_attributes
        ) ==
        0,
        (
            'FORBIDDEN_KEYWORD_ACCESS:%s' %
            text(
                found_attributes
            )
        ),
    )

    print(
        'SOURCE_GUARD='
        'AST:PASS|MODEL_ACCESS:0|'
        'JOB_ACTION_CALLS:0|MUTATING_CALLS:0|'
        'KEYWORD_ACCESS:0|PASS:YES'
    )


def preflight():
    set_context(
        'PREFLIGHT',
        DAT_PATH,
    )

    require(
        os.path.isfile(
            TARGET_CAE_PATH
        ),
        (
            'TARGET_CAE_NOT_FOUND:%s' %
            TARGET_CAE_PATH
        ),
    )
    require(
        os.path.getsize(
            TARGET_CAE_PATH
        ) ==
        EXPECTED_TARGET_CAE_SIZE,
        (
            'TARGET_CAE_SIZE_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_TARGET_CAE_SIZE,
                os.path.getsize(
                    TARGET_CAE_PATH
                ),
            )
        ),
    )
    require(
        os.path.isfile(
            DAT_PATH
        ),
        (
            'DAT_NOT_FOUND:%s' %
            DAT_PATH
        ),
    )

    for output_path in (
            SIGNATURE_INVENTORY_PATH,
            RAW_WARNING_EXTRACT_PATH,
            CRITICAL_CANDIDATE_PATH,
            SUMMARY_PATH,
            EVIDENCE_PATH):
        require(
            not os.path.exists(
                output_path
            ),
            (
                'OUTPUT_ALREADY_EXISTS:%s' %
                output_path
            ),
        )

    dat_upper = read_text(
        DAT_PATH
    ).upper()
    error_count = dat_upper.count(
        '***ERROR'
    )
    warning_count = dat_upper.count(
        '***WARNING'
    )

    require(
        error_count ==
        EXPECTED_DAT_ERROR_COUNT,
        (
            'DAT_ERROR_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_DAT_ERROR_COUNT,
                error_count,
            )
        ),
    )
    require(
        warning_count ==
        EXPECTED_DAT_WARNING_COUNT,
        (
            'DAT_WARNING_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_DAT_WARNING_COUNT,
                warning_count,
            )
        ),
    )

    identity = {
        'sha256': sha256_file(
            TARGET_CAE_PATH
        ),
        'mtime': os.path.getmtime(
            TARGET_CAE_PATH
        ),
    }

    os.chdir(
        WORKING_DIRECTORY
    )

    print(
        'PREFLIGHT='
        'TARGET_CAE_SIZE:%d|'
        'DAT_ERRORS:%d|DAT_WARNINGS:%d|'
        'MSG_PRESENT:%s|PASS:YES' % (
            os.path.getsize(
                TARGET_CAE_PATH
            ),
            error_count,
            warning_count,
            (
                'YES'
                if os.path.isfile(
                    MSG_PATH
                )
                else 'NO'
            ),
        )
    )

    return identity


def extract_warning_blocks(lines, source_name):
    blocks = []
    index = 0

    while index < len(
            lines):
        if '***WARNING' not in lines[
                index
            ].upper():
            index += 1
            continue

        start = index
        end = min(
            len(
                lines
            ),
            index +
            20,
        )
        scan = index + 1

        while scan < end:
            upper = lines[
                scan
            ].upper()

            if (
                    '***WARNING' in upper or
                    '***ERROR' in upper):
                end = scan
                break

            scan += 1

        raw_lines = []

        for line_index in range(
                start,
                end):
            raw_lines.append(
                (
                    line_index + 1,
                    lines[
                        line_index
                    ].rstrip(
                        '\r\n'
                    ),
                )
            )

        blocks.append(
            {
                'source': source_name,
                'start_line': start + 1,
                'lines': tuple(
                    raw_lines
                ),
                'raw_text': '\n'.join(
                    line
                    for unused_number, line
                    in raw_lines
                ),
            }
        )

        index = end

    return blocks


def meaningful_lines(raw_text):
    result = []

    for raw_line in raw_text.splitlines():
        line = raw_line.strip()

        if not line:
            continue

        if line.startswith(
                '***WARNING'):
            line = line.replace(
                '***WARNING:',
                '',
                1,
            ).strip()

            if not line:
                continue

        if line.startswith(
                '***NOTE'):
            continue

        result.append(
            line
        )

        if len(
                result) >= 8:
            break

    return tuple(
        result
    )


def normalize_line(value):
    result = value.upper()

    result = re.sub(
        r'[-+]?\d+\.\d+(?:[Ee][-+]?\d+)?',
        '<REAL>',
        result,
    )
    result = re.sub(
        r'[-+]?\d+(?:[Ee][-+]?\d+)',
        '<REAL>',
        result,
    )
    result = re.sub(
        r'\b\d+\b',
        '<INT>',
        result,
    )
    result = re.sub(
        r'NODE\s+<INT>',
        'NODE <ID>',
        result,
    )
    result = re.sub(
        r'ELEMENT\s+<INT>',
        'ELEMENT <ID>',
        result,
    )
    result = re.sub(
        r'\s+',
        ' ',
        result,
    ).strip()

    return result


def signature_for_block(block):
    lines = meaningful_lines(
        block[
            'raw_text'
        ]
    )

    normalized = []

    for line in lines:
        normalized.append(
            normalize_line(
                line
            )
        )

        if len(
                normalized) >= 5:
            break

    if not normalized:
        return '<EMPTY_WARNING_SIGNATURE>'

    return ' || '.join(
        normalized
    )


def severity_for_text(raw_text):
    upper = raw_text.upper()

    critical_tokens = (
        'OVERCONSTRAINT',
        'OVER-CONSTRAINT',
        'CONSTRAINT HAS BEEN REMOVED',
        'CONSTRAINT IS IGNORED',
        'NOT ENFORCED',
        'REDUNDANT CONSTRAINT',
        'UNRESOLVED INITIAL CONTACT OVERCLOSURE',
        'PENETRATIONS REMAINING',
        'NEGATIVE VOLUME',
        'EXCESSIVE DISTORTION',
        'ZERO OR NEGATIVE VOLUME',
        'MASS SCALING',
        'ADDED MASS',
        'HAS NO SECTION',
        'HAS NO MATERIAL',
        'MISSING SECTION',
        'MISSING MATERIAL',
        'SURFACES WITH SHELL OFFSETS CANNOT BE USED',
        'DOMAIN DECOMPOSITION FAILED',
    )

    for token in critical_tokens:
        if token in upper:
            return (
                'CRITICAL_CANDIDATE',
                token,
            )

    return (
        'NONCRITICAL_BY_TOKEN_SCAN',
        '',
    )


def inventory():
    set_context(
        'WARNING_SIGNATURE_INVENTORY',
        DAT_PATH,
    )

    blocks = extract_warning_blocks(
        read_lines(
            DAT_PATH
        ),
        'DAT',
    )

    if os.path.isfile(
            MSG_PATH):
        blocks.extend(
            extract_warning_blocks(
                read_lines(
                    MSG_PATH
                ),
                'MSG',
            )
        )

    require(
        len(
            [
                block
                for block in blocks
                if block[
                    'source'
                ] ==
                'DAT'
            ]
        ) ==
        EXPECTED_DAT_WARNING_COUNT,
        (
            'EXTRACTED_DAT_BLOCK_COUNT_MISMATCH:%d' %
            len(
                [
                    block
                    for block in blocks
                    if block[
                        'source'
                    ] ==
                    'DAT'
                ]
            )
        ),
    )

    clusters = {}
    critical_blocks = []

    for block_index, block in enumerate(
            blocks,
            1):
        signature = signature_for_block(
            block
        )
        severity, critical_token = (
            severity_for_text(
                block[
                    'raw_text'
                ]
            )
        )

        block[
            'index'
        ] = block_index
        block[
            'signature'
        ] = signature
        block[
            'severity'
        ] = severity
        block[
            'critical_token'
        ] = critical_token

        if signature not in clusters:
            clusters[
                signature
            ] = {
                'count': 0,
                'examples': [],
                'sources': {},
                'critical_count': 0,
            }

        cluster = clusters[
            signature
        ]
        cluster[
            'count'
        ] += 1

        if block[
                'source'
        ] not in cluster[
                'sources'
        ]:
            cluster[
                'sources'
            ][
                block[
                    'source'
                ]
            ] = 0

        cluster[
            'sources'
        ][
            block[
                'source'
            ]
        ] += 1

        if len(
                cluster[
                    'examples'
                ]
        ) < 3:
            cluster[
                'examples'
            ].append(
                block
            )

        if severity == 'CRITICAL_CANDIDATE':
            cluster[
                'critical_count'
            ] += 1
            critical_blocks.append(
                block
            )

    ordered_signatures = list(
        clusters.keys()
    )
    ordered_signatures.sort(
        key=lambda item: (
            -clusters[
                item
            ][
                'count'
            ],
            item,
        )
    )

    handle = open(
        RAW_WARNING_EXTRACT_PATH,
        'w',
    )

    try:
        handle.write(
            'TOTAL_WARNING_BLOCKS=%d\n\n' %
            len(
                blocks
            )
        )

        for block in blocks:
            handle.write(
                'BEGIN_WARNING_%d\n' %
                block[
                    'index'
                ]
            )
            handle.write(
                'SOURCE=%s\n' %
                block[
                    'source'
                ]
            )
            handle.write(
                'START_LINE=%d\n' %
                block[
                    'start_line'
                ]
            )
            handle.write(
                'SEVERITY=%s\n' %
                block[
                    'severity'
                ]
            )
            handle.write(
                'CRITICAL_TOKEN=%s\n' %
                block[
                    'critical_token'
                ]
            )
            handle.write(
                'SIGNATURE=%s\n' %
                block[
                    'signature'
                ]
            )

            for line_number, line in block[
                    'lines']:
                handle.write(
                    '%06d: %s\n' % (
                        line_number,
                        line,
                    )
                )

            handle.write(
                'END_WARNING_%d\n\n' %
                block[
                    'index'
                ]
            )
    finally:
        handle.close()

    handle = open(
        SIGNATURE_INVENTORY_PATH,
        'w',
    )

    try:
        handle.write(
            'TOTAL_WARNING_BLOCKS=%d\n' %
            len(
                blocks
            )
        )
        handle.write(
            'UNIQUE_NORMALIZED_SIGNATURES=%d\n' %
            len(
                ordered_signatures
            )
        )
        handle.write(
            'CRITICAL_CANDIDATE_BLOCKS=%d\n\n' %
            len(
                critical_blocks
            )
        )

        for signature_index, signature in enumerate(
                ordered_signatures,
                1):
            cluster = clusters[
                signature
            ]

            handle.write(
                'BEGIN_SIGNATURE_%d\n' %
                signature_index
            )
            handle.write(
                'COUNT=%d\n' %
                cluster[
                    'count'
                ]
            )
            handle.write(
                'SOURCE_COUNTS=%s\n' %
                text(
                    cluster[
                        'sources'
                    ]
                )
            )
            handle.write(
                'CRITICAL_CANDIDATE_COUNT=%d\n' %
                cluster[
                    'critical_count'
                ]
            )
            handle.write(
                'NORMALIZED_SIGNATURE=%s\n' %
                signature
            )

            for example_index, example in enumerate(
                    cluster[
                        'examples'
                    ],
                    1):
                handle.write(
                    'BEGIN_EXAMPLE_%d\n' %
                    example_index
                )
                handle.write(
                    'WARNING_INDEX=%d\n' %
                    example[
                        'index'
                    ]
                )
                handle.write(
                    'SOURCE=%s\n' %
                    example[
                        'source'
                    ]
                )
                handle.write(
                    'START_LINE=%d\n' %
                    example[
                        'start_line'
                    ]
                )

                for line_number, line in example[
                        'lines']:
                    handle.write(
                        '%06d: %s\n' % (
                            line_number,
                            line,
                        )
                    )

                handle.write(
                    'END_EXAMPLE_%d\n' %
                    example_index
                )

            handle.write(
                'END_SIGNATURE_%d\n\n' %
                signature_index
            )
    finally:
        handle.close()

    handle = open(
        CRITICAL_CANDIDATE_PATH,
        'w',
    )

    try:
        handle.write(
            'CRITICAL_CANDIDATE_BLOCK_COUNT=%d\n\n' %
            len(
                critical_blocks
            )
        )

        for block in critical_blocks:
            handle.write(
                'BEGIN_CRITICAL_WARNING_%d\n' %
                block[
                    'index'
                ]
            )
            handle.write(
                'SOURCE=%s\n' %
                block[
                    'source'
                ]
            )
            handle.write(
                'START_LINE=%d\n' %
                block[
                    'start_line'
                ]
            )
            handle.write(
                'CRITICAL_TOKEN=%s\n' %
                block[
                    'critical_token'
                ]
            )
            handle.write(
                'SIGNATURE=%s\n' %
                block[
                    'signature'
                ]
            )

            for line_number, line in block[
                    'lines']:
                handle.write(
                    '%06d: %s\n' % (
                        line_number,
                        line,
                    )
                )

            handle.write(
                'END_CRITICAL_WARNING_%d\n\n' %
                block[
                    'index'
                ]
            )
    finally:
        handle.close()

    print(
        'WARNING_SIGNATURE_INVENTORY='
        'TOTAL_BLOCKS:%d|UNIQUE_SIGNATURES:%d|'
        'CRITICAL_CANDIDATES:%d|PASS:YES' % (
            len(
                blocks
            ),
            len(
                ordered_signatures
            ),
            len(
                critical_blocks
            ),
        )
    )

    for signature_index, signature in enumerate(
            ordered_signatures,
            1):
        cluster = clusters[
            signature
        ]

        print(
            'WARNING_SIGNATURE='
            'RANK:%d|COUNT:%d|CRITICAL:%d|TEXT:%s' % (
                signature_index,
                cluster[
                    'count'
                ],
                cluster[
                    'critical_count'
                ],
                signature,
            )
        )

    return {
        'total_blocks': len(
            blocks
        ),
        'unique_signatures': len(
            ordered_signatures
        ),
        'critical_candidates': len(
            critical_blocks
        ),
    }


def finalize(identity_before, result):
    set_context(
        'FINAL_READ_ONLY_IDENTITY',
        TARGET_CAE_PATH,
    )

    identity_after = {
        'sha256': sha256_file(
            TARGET_CAE_PATH
        ),
        'mtime': os.path.getmtime(
            TARGET_CAE_PATH
        ),
    }

    require(
        identity_after[
            'sha256'
        ] ==
        identity_before[
            'sha256'
        ],
        'TARGET_CAE_SHA256_CHANGED',
    )
    require(
        identity_after[
            'mtime'
        ] ==
        identity_before[
            'mtime'
        ],
        'TARGET_CAE_MTIME_CHANGED',
    )

    handle = open(
        SUMMARY_PATH,
        'w',
    )

    try:
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'TARGET_CAE=%s\n' %
            TARGET_CAE_PATH
        )
        handle.write(
            'DAT_WARNING_COUNT=%d\n' %
            EXPECTED_DAT_WARNING_COUNT
        )
        handle.write(
            'TOTAL_WARNING_BLOCKS=%d\n' %
            result[
                'total_blocks'
            ]
        )
        handle.write(
            'UNIQUE_NORMALIZED_SIGNATURES=%d\n' %
            result[
                'unique_signatures'
            ]
        )
        handle.write(
            'CRITICAL_CANDIDATE_BLOCKS=%d\n' %
            result[
                'critical_candidates'
            ]
        )
        handle.write(
            'CAE_SHA256_BEFORE=%s\n' %
            identity_before[
                'sha256'
            ]
        )
        handle.write(
            'CAE_SHA256_AFTER=%s\n' %
            identity_after[
                'sha256'
            ]
        )
        handle.write(
            'CAE_MODIFIED=NO\n'
        )
        handle.write(
            'MODEL_ACCESSED=NO\n'
        )
        handle.write(
            'JOB_ACTION_PERFORMED=NO\n'
        )
        handle.write(
            'NEXT_STEP=REVIEW_UNIQUE_WARNING_SIGNATURES_'
            'BEFORE_ANY_SOLVE\n'
        )
    finally:
        handle.close()

    outputs = (
        SIGNATURE_INVENTORY_PATH,
        RAW_WARNING_EXTRACT_PATH,
        CRITICAL_CANDIDATE_PATH,
        SUMMARY_PATH,
    )

    handle = open(
        EVIDENCE_PATH,
        'w',
    )

    try:
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'TARGET_CAE_SHA256=%s\n' %
            identity_after[
                'sha256'
            ]
        )

        for output_path in outputs:
            handle.write(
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
        handle.close()

    print(
        'READ_ONLY_IDENTITY='
        'CAE_SHA256:UNCHANGED|CAE_MTIME:UNCHANGED|PASS:YES'
    )


def header():
    print(
        'UCFT_V3R2_CAE_R42_WARNING_SIGNATURE_INVENTORY_'
        'READ_ONLY_AUDIT_REV43R1_BEGIN'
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
        'TARGET_CAE=%s' %
        TARGET_CAE_PATH
    )
    print(
        'DAT_PATH=%s' %
        DAT_PATH
    )
    print(
        'MSG_PATH=%s' %
        MSG_PATH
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


def main():
    header()
    passed = False
    result = None

    try:
        source_guard()
        identity_before = preflight()
        result = inventory()
        finalize(
            identity_before,
            result,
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
            text(
                exception
            )
        )
        traceback.print_exc()

    if passed:
        print(
            'UCFT_V3R2_CAE_R42_WARNING_SIGNATURE_AUDIT_REV43R1=PASS'
        )
        print(
            'SIGNATURE_INVENTORY_PATH=%s' %
            SIGNATURE_INVENTORY_PATH
        )
        print(
            'RAW_WARNING_EXTRACT_PATH=%s' %
            RAW_WARNING_EXTRACT_PATH
        )
        print(
            'CRITICAL_CANDIDATE_PATH=%s' %
            CRITICAL_CANDIDATE_PATH
        )
        print(
            'SUMMARY_PATH=%s' %
            SUMMARY_PATH
        )
        print(
            'EVIDENCE_PATH=%s' %
            EVIDENCE_PATH
        )
        print(
            'NEXT_STEP=REVIEW_WARNING_SIGNATURE_LINES_'
            'BEFORE_ANY_SOLVE'
        )
    else:
        print(
            'UCFT_V3R2_CAE_R42_WARNING_SIGNATURE_AUDIT_REV43R1='
            'FAILED_SAFE'
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_READ_STAGE'
        )

    print(
        'CAE_MODIFIED=NO'
    )
    print(
        'MODEL_ACCESSED=NO'
    )
    print(
        'JOB_ACTION_PERFORMED=NO'
    )
    print(
        'MDB_SAVED=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

# -*- coding: ascii -*-
from __future__ import print_function

from odbAccess import openOdb
import csv
import hashlib
import math
import os
import time
import traceback


SCRIPT_NAME = (
    'UCFT_V3R2_R39_LOAD_PATH_AND_RP_REACTION_'
    'READ_ONLY_AUDIT_REV41B.py'
)
SCRIPT_REVISION = 412
SCRIPT_BUILD_MARKER = (
    'UCFT_R39_RF_MAGNITUDE_ANOMALY_'
    'CANONICAL_BC_COUPLING_HISTORY_FIELD_RP_'
    'SUPPORT_REACTION_AND_INSTANCE_LOAD_PATH_READ_ONLY'
)

WORKING_DIRECTORY = r'C:\03SCI\abaqus-UCFT test'
JOB_NAME = 'UCFT_V3R2_R39_SERIAL'

ODB_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.odb',
)
CANONICAL_INPUT_PATH = os.path.join(
    WORKING_DIRECTORY,
    'UCFT_V3R2_R36R4_EXPORT.inp',
)
SOURCE_MANIFEST_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.evidence.sha256.txt',
)

EXPECTED_ODB_SIZE = 2652518228
EXPECTED_CANONICAL_SIZE = 1764825
EXPECTED_CANONICAL_LINES = 37167
EXPECTED_CANONICAL_SHA256 = (
    '53d235270f3551fb92af035289fce5655'
    '5c1be84f90fd40bbb26d69dfbbdf230'
)
EXPECTED_STEP_NAME = 'Step-1'
EXPECTED_FRAME_COUNT = 201
EXPECTED_FINAL_TIME = 5.0
EXPECTED_PRESCRIBED_U3 = 15.0
HISTORY_PEAK_TIME = 1.269999980926514

LOAD_RP_SET = 'RP_LOAD_GS'
FIX_RP_SET = 'RP_FIX_GS'
PIN_RP_PREFIX = 'RP_PIN_'

TARGET_INSTANCES = (
    'C-C-1',
    'C-S-SHELL-1',
    'GS_LOAD-1',
    'GS_FIX-1',
)

CANONICAL_BLOCK_TOKENS = (
    'RP_LOAD_GS',
    'RP_FIX_GS',
    'AMP_LOAD_U3',
    'AMP-1',
    'COUP_RP_LOAD_TO_GS_MIDLINE',
    'COUP_RP_FIX_TO_GS_MIDLINE',
)

TIME_TOLERANCE = 1.0e-08
ZERO = 1.0e-30

RUN_TIME = time.time()
RUN_STAMP = time.strftime(
    '%Y%m%d_%H%M%S',
    time.localtime(
        RUN_TIME
    ),
)
RUN_MICROSECONDS = int(
    (
        RUN_TIME -
        int(
            RUN_TIME
        )
    ) *
    1000000.0
)
RUN_TOKEN = '%s_%06d_PID%d' % (
    RUN_STAMP,
    RUN_MICROSECONDS,
    os.getpid(),
)
RUN_DIRECTORY = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME +
    '_REV41B_RUN_' +
    RUN_TOKEN,
)

CANONICAL_BLOCKS_TXT = os.path.join(
    RUN_DIRECTORY,
    'canonical_boundary_amplitude_coupling_blocks.txt',
)
HISTORY_RP_CSV = os.path.join(
    RUN_DIRECTORY,
    'history_rp_u3_rf3.csv',
)
FIELD_RP_CSV = os.path.join(
    RUN_DIRECTORY,
    'selected_frame_all_rp_u3_rf3_cf3.csv',
)
INSTANCE_PATH_CSV = os.path.join(
    RUN_DIRECTORY,
    'selected_frame_instance_u3_stress_extrema.csv',
)
SUMMARY_TXT = os.path.join(
    RUN_DIRECTORY,
    'summary.txt',
)
EVIDENCE_MANIFEST = os.path.join(
    RUN_DIRECTORY,
    'audit.evidence.sha256.txt',
)
INCOMPLETE_MARKER = os.path.join(
    RUN_DIRECTORY,
    'RUN_INCOMPLETE.txt',
)
COMPLETE_MARKER = os.path.join(
    RUN_DIRECTORY,
    'RUN_COMPLETE.txt',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'
ODB_OBJECT = None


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


def sorted_keys(repository):
    keys = list(
        repository.keys()
    )
    keys.sort()

    return tuple(
        keys
    )


def csv_open(path):
    return open(
        path,
        'wb',
    )


def manifest_values(path):
    values = {}

    for raw_line in read_text(
            path).splitlines():
        line = raw_line.strip()

        if (
                not line or
                '=' not in line):
            continue

        key, value = line.split(
            '=',
            1,
        )
        key = key.strip().upper()

        if key not in values:
            values[
                key
            ] = value.strip()

    return values


def require_manifest(
        values,
        key,
        expected,
        case_insensitive=False):

    key_upper = key.upper()

    require(
        key_upper in values,
        (
            'MANIFEST_KEY_MISSING:%s' %
            key_upper
        ),
    )

    actual = values[
        key_upper
    ]
    expected_text = text(
        expected
    )

    if case_insensitive:
        passed = (
            actual.lower() ==
            expected_text.lower()
        )
    else:
        passed = (
            actual ==
            expected_text
        )

    require(
        passed,
        (
            'MANIFEST_VALUE_MISMATCH:'
            'KEY=%s|EXPECTED=%s|ACTUAL=%s' % (
                key_upper,
                expected_text,
                actual,
            )
        ),
    )


def create_run_directory():
    set_context(
        'CREATE_RUN_DIRECTORY',
        RUN_DIRECTORY,
    )

    require(
        not os.path.exists(
            RUN_DIRECTORY
        ),
        (
            'RUN_DIRECTORY_ALREADY_EXISTS:%s' %
            RUN_DIRECTORY
        ),
    )

    os.makedirs(
        RUN_DIRECTORY
    )

    handle = open(
        INCOMPLETE_MARKER,
        'w',
    )

    try:
        handle.write(
            'STATUS=INCOMPLETE\n'
        )
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'RUN_TOKEN=%s\n' %
            RUN_TOKEN
        )
        handle.write(
            'RUN_DIRECTORY=%s\n' %
            RUN_DIRECTORY
        )
    finally:
        handle.close()

    print(
        'RUN_DIRECTORY_CREATE='
        'PATH:%s|INCOMPLETE_MARKER:YES|PASS:YES' %
        RUN_DIRECTORY
    )


def preflight():
    set_context(
        'PREFLIGHT',
        ODB_PATH,
    )

    require(
        os.path.isfile(
            ODB_PATH
        ),
        (
            'ODB_NOT_FOUND:%s' %
            ODB_PATH
        ),
    )
    require(
        os.path.getsize(
            ODB_PATH
        ) ==
        EXPECTED_ODB_SIZE,
        (
            'ODB_SIZE_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_ODB_SIZE,
                os.path.getsize(
                    ODB_PATH
                ),
            )
        ),
    )
    require(
        os.path.isfile(
            CANONICAL_INPUT_PATH
        ),
        (
            'CANONICAL_INPUT_NOT_FOUND:%s' %
            CANONICAL_INPUT_PATH
        ),
    )
    require(
        os.path.getsize(
            CANONICAL_INPUT_PATH
        ) ==
        EXPECTED_CANONICAL_SIZE,
        (
            'CANONICAL_SIZE_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_CANONICAL_SIZE,
                os.path.getsize(
                    CANONICAL_INPUT_PATH
                ),
            )
        ),
    )

    canonical_lines = read_lines(
        CANONICAL_INPUT_PATH
    )
    require(
        len(
            canonical_lines
        ) ==
        EXPECTED_CANONICAL_LINES,
        (
            'CANONICAL_LINE_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_CANONICAL_LINES,
                len(
                    canonical_lines
                ),
            )
        ),
    )

    actual_sha = sha256_file(
        CANONICAL_INPUT_PATH
    )
    require(
        actual_sha.lower() ==
        EXPECTED_CANONICAL_SHA256.lower(),
        (
            'CANONICAL_SHA256_MISMATCH:'
            'EXPECTED=%s|ACTUAL=%s' % (
                EXPECTED_CANONICAL_SHA256,
                actual_sha,
            )
        ),
    )

    require(
        os.path.isfile(
            SOURCE_MANIFEST_PATH
        ),
        (
            'SOURCE_MANIFEST_NOT_FOUND:%s' %
            SOURCE_MANIFEST_PATH
        ),
    )

    values = manifest_values(
        SOURCE_MANIFEST_PATH
    )
    require_manifest(
        values,
        'RESULT',
        'COMPLETED',
        True,
    )
    require_manifest(
        values,
        'JOB_STATUS',
        'COMPLETED',
        True,
    )
    require_manifest(
        values,
        'ERROR_COUNT',
        0,
        False,
    )
    require_manifest(
        values,
        'CANONICAL_SHA256',
        EXPECTED_CANONICAL_SHA256,
        True,
    )

    create_run_directory()

    print(
        'REV41B_PREFLIGHT='
        'ODB_SIZE:%d|CANONICAL_SIZE:%d|'
        'CANONICAL_LINES:%d|CANONICAL_SHA256:MATCH|'
        'SOURCE_MANIFEST:PASS|PASS:YES' % (
            EXPECTED_ODB_SIZE,
            EXPECTED_CANONICAL_SIZE,
            EXPECTED_CANONICAL_LINES,
        )
    )


def keyword_blocks(lines):
    blocks = []
    current = []

    for line_number, raw_line in enumerate(
            lines,
            1):
        stripped = raw_line.rstrip(
            '\r\n'
        )

        if stripped.startswith(
                '*') and current:
            blocks.append(
                current
            )
            current = []

        current.append(
            (
                line_number,
                stripped,
            )
        )

    if current:
        blocks.append(
            current
        )

    return tuple(
        blocks
    )


def write_canonical_blocks():
    set_context(
        'CANONICAL_KEYWORD_BLOCK_AUDIT',
        CANONICAL_INPUT_PATH,
    )

    lines = read_lines(
        CANONICAL_INPUT_PATH
    )
    blocks = keyword_blocks(
        lines
    )
    matched = []

    for block in blocks:
        block_text = '\n'.join(
            line
            for unused_number, line in block
        ).upper()

        if any(
                token.upper() in block_text
                for token in
                CANONICAL_BLOCK_TOKENS):
            matched.append(
                block
            )

    require(
        len(
            matched
        ) > 0,
        'NO_CANONICAL_TARGET_BLOCKS_MATCHED',
    )

    handle = open(
        CANONICAL_BLOCKS_TXT,
        'w',
    )

    try:
        handle.write(
            'CANONICAL_INPUT=%s\n' %
            CANONICAL_INPUT_PATH
        )
        handle.write(
            'CANONICAL_SHA256=%s\n' %
            EXPECTED_CANONICAL_SHA256
        )
        handle.write(
            'MATCHED_BLOCK_COUNT=%d\n\n' %
            len(
                matched
            )
        )

        for index, block in enumerate(
                matched,
                1):
            handle.write(
                'BEGIN_BLOCK_%d\n' %
                index
            )

            for line_number, line in block:
                handle.write(
                    '%06d: %s\n' % (
                        line_number,
                        line,
                    )
                )

            handle.write(
                'END_BLOCK_%d\n\n' %
                index
            )
    finally:
        handle.close()

    print(
        'CANONICAL_KEYWORD_BLOCK_AUDIT='
        'MATCHED_BLOCKS:%d|PATH:%s|PASS:YES' % (
            len(
                matched
            ),
            CANONICAL_BLOCKS_TXT,
        )
    )


def open_odb():
    global ODB_OBJECT

    set_context(
        'OPEN_ODB_READ_ONLY',
        ODB_PATH,
    )

    print(
        'ODB_OPEN_BEGIN=PATH:%s' %
        ODB_PATH
    )

    ODB_OBJECT = openOdb(
        path=ODB_PATH,
        readOnly=True,
    )

    require(
        EXPECTED_STEP_NAME in
        sorted_keys(
            ODB_OBJECT.steps
        ),
        (
            'STEP_NOT_FOUND:%s' %
            EXPECTED_STEP_NAME
        ),
    )

    step = ODB_OBJECT.steps[
        EXPECTED_STEP_NAME
    ]

    require(
        len(
            step.frames
        ) ==
        EXPECTED_FRAME_COUNT,
        (
            'FRAME_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_FRAME_COUNT,
                len(
                    step.frames
                ),
            )
        ),
    )
    require(
        abs(
            float(
                step.frames[
                    -1
                ].frameValue
            ) -
            EXPECTED_FINAL_TIME
        ) <=
        TIME_TOLERANCE,
        (
            'FINAL_TIME_MISMATCH:ACTUAL=%0.16g' %
            float(
                step.frames[
                    -1
                ].frameValue
            )
        ),
    )

    print(
        'ODB_OPEN_COMPLETE='
        'STEP:%s|FRAMES:%d|FINAL_TIME:%0.16g|PASS:YES' % (
            EXPECTED_STEP_NAME,
            len(
                step.frames
            ),
            float(
                step.frames[
                    -1
                ].frameValue
            ),
        )
    )

    return step


def history_data(
        region,
        variable_name):

    require(
        variable_name in
        sorted_keys(
            region.historyOutputs
        ),
        (
            'HISTORY_OUTPUT_NOT_FOUND:'
            'REGION=%s|VARIABLE=%s' % (
                region.name,
                variable_name,
            )
        ),
    )

    return region.historyOutputs[
        variable_name
    ].data


def identify_load_fix_history(step):
    set_context(
        'IDENTIFY_LOAD_FIX_HISTORY',
        EXPECTED_STEP_NAME,
    )

    candidates = []

    for key in sorted_keys(
            step.historyRegions):
        region = step.historyRegions[
            key
        ]
        names = set(
            region.historyOutputs.keys()
        )

        if (
                'U3' not in names or
                'RF3' not in names):
            continue

        u3 = history_data(
            region,
            'U3',
        )
        rf3 = history_data(
            region,
            'RF3',
        )

        require(
            len(
                u3
            ) ==
            len(
                rf3
            ),
            (
                'HISTORY_LENGTH_MISMATCH:'
                'REGION=%s|U3=%d|RF3=%d' % (
                    key,
                    len(
                        u3
                    ),
                    len(
                        rf3
                    ),
                )
            ),
        )

        max_abs_u3 = max(
            abs(
                float(
                    pair[
                        1
                    ]
                )
            )
            for pair in u3
        )

        candidates.append(
            {
                'key': key,
                'region': region,
                'u3': u3,
                'rf3': rf3,
                'max_abs_u3': max_abs_u3,
            }
        )

    require(
        len(
            candidates
        ) >= 2,
        (
            'HISTORY_RP_CANDIDATE_COUNT_LESS_THAN_2:%d' %
            len(
                candidates
            )
        ),
    )

    candidates.sort(
        key=lambda item: (
            item[
                'max_abs_u3'
            ],
            item[
                'key'
            ],
        )
    )

    fix = candidates[
        0
    ]
    load = candidates[
        -1
    ]

    print(
        'HISTORY_RP_CLASSIFICATION='
        'LOAD:%s|LOAD_MAX_ABS_U3:%0.16g|'
        'FIX:%s|FIX_MAX_ABS_U3:%0.16g|PASS:YES' % (
            load[
                'key'
            ],
            load[
                'max_abs_u3'
            ],
            fix[
                'key'
            ],
            fix[
                'max_abs_u3'
            ],
        )
    )

    return load, fix


def write_history_rp(
        load,
        fix):

    set_context(
        'WRITE_HISTORY_RP',
        HISTORY_RP_CSV,
    )

    count = len(
        load[
            'u3'
        ]
    )

    require(
        len(
            load[
                'rf3'
            ]
        ) ==
        count,
        'LOAD_HISTORY_LENGTH_MISMATCH',
    )
    require(
        len(
            fix[
                'u3'
            ]
        ) ==
        count,
        'FIX_U3_HISTORY_LENGTH_MISMATCH',
    )
    require(
        len(
            fix[
                'rf3'
            ]
        ) ==
        count,
        'FIX_RF3_HISTORY_LENGTH_MISMATCH',
    )

    handle = csv_open(
        HISTORY_RP_CSV
    )
    peak = None

    try:
        writer = csv.writer(
            handle
        )
        writer.writerow(
            (
                'index',
                'time_s',
                'load_U3',
                'load_RF3',
                'fix_U3',
                'fix_RF3',
                'load_plus_fix_RF3',
                'load_fix_balance_ratio',
            )
        )

        for index in range(
                count):
            time_value = float(
                load[
                    'u3'
                ][
                    index
                ][
                    0
                ]
            )

            for data in (
                    load[
                        'rf3'
                    ],
                    fix[
                        'u3'
                    ],
                    fix[
                        'rf3'
                    ]):
                require(
                    abs(
                        float(
                            data[
                                index
                            ][
                                0
                            ]
                        ) -
                        time_value
                    ) <=
                    TIME_TOLERANCE,
                    (
                        'HISTORY_TIME_GRID_MISMATCH:INDEX=%d' %
                        index
                    ),
                )

            load_u3 = float(
                load[
                    'u3'
                ][
                    index
                ][
                    1
                ]
            )
            load_rf3 = float(
                load[
                    'rf3'
                ][
                    index
                ][
                    1
                ]
            )
            fix_u3 = float(
                fix[
                    'u3'
                ][
                    index
                ][
                    1
                ]
            )
            fix_rf3 = float(
                fix[
                    'rf3'
                ][
                    index
                ][
                    1
                ]
            )
            residual = load_rf3 + fix_rf3
            ratio = abs(
                residual
            ) / max(
                abs(
                    load_rf3
                ),
                abs(
                    fix_rf3
                ),
                ZERO,
            )

            row = {
                'index': index,
                'time': time_value,
                'load_u3': load_u3,
                'load_rf3': load_rf3,
                'fix_u3': fix_u3,
                'fix_rf3': fix_rf3,
                'residual': residual,
                'ratio': ratio,
            }

            if (
                    peak is None or
                    abs(
                        load_rf3
                    ) >
                    abs(
                        peak[
                            'load_rf3'
                        ]
                    )):
                peak = row

            writer.writerow(
                (
                    index,
                    '%0.16g' %
                    time_value,
                    '%0.16g' %
                    load_u3,
                    '%0.16g' %
                    load_rf3,
                    '%0.16g' %
                    fix_u3,
                    '%0.16g' %
                    fix_rf3,
                    '%0.16g' %
                    residual,
                    '%0.16g' %
                    ratio,
                )
            )
    finally:
        handle.close()

    final = {
        'time': float(
            load[
                'u3'
            ][
                -1
            ][
                0
            ]
        ),
        'load_u3': float(
            load[
                'u3'
            ][
                -1
            ][
                1
            ]
        ),
        'load_rf3': float(
            load[
                'rf3'
            ][
                -1
            ][
                1
            ]
        ),
        'fix_u3': float(
            fix[
                'u3'
            ][
                -1
            ][
                1
            ]
        ),
        'fix_rf3': float(
            fix[
                'rf3'
            ][
                -1
            ][
                1
            ]
        ),
    }

    print(
        'HISTORY_RP_WRITE='
        'POINTS:%d|CSV:%s|PASS:YES' % (
            count,
            HISTORY_RP_CSV,
        )
    )
    print(
        'HISTORY_LOAD_FINAL='
        'TIME:%0.16g|U3:%0.16g|'
        'EXPECTED_U3:%0.16g|DIFFERENCE:%0.16g|'
        'RF3:%0.16g' % (
            final[
                'time'
            ],
            final[
                'load_u3'
            ],
            EXPECTED_PRESCRIBED_U3,
            final[
                'load_u3'
            ] -
            EXPECTED_PRESCRIBED_U3,
            final[
                'load_rf3'
            ],
        )
    )
    print(
        'HISTORY_LOAD_PEAK='
        'TIME:%0.16g|U3:%0.16g|RF3:%0.16g|'
        'ABS_RF3:%0.16g|LOAD_FIX_BALANCE_RATIO:%0.16g' % (
            peak[
                'time'
            ],
            peak[
                'load_u3'
            ],
            peak[
                'load_rf3'
            ],
            abs(
                peak[
                    'load_rf3'
                ]
            ),
            peak[
                'ratio'
            ],
        )
    )

    return {
        'count': count,
        'peak': peak,
        'final': final,
    }


def nearest_frame(
        step,
        target_time):

    index, frame = min(
        enumerate(
            step.frames
        ),
        key=lambda pair: abs(
            float(
                pair[
                    1
                ].frameValue
            ) -
            target_time
        ),
    )

    return (
        index,
        frame,
    )


def component_sum(
        field,
        region,
        component_index):

    subset = field.getSubset(
        region=region
    )
    values = subset.values
    total = 0.0
    minimum = None
    maximum = None
    labels = []

    for value in values:
        data = value.data

        require(
            len(
                data
            ) >
            component_index,
            (
                'VECTOR_COMPONENT_NOT_AVAILABLE:'
                'FIELD=%s|COMPONENT_INDEX=%d|DATA=%s' % (
                    field.name,
                    component_index,
                    text(
                        data
                    ),
                )
            ),
        )

        scalar = float(
            data[
                component_index
            ]
        )
        total += scalar

        if (
                minimum is None or
                scalar <
                minimum):
            minimum = scalar

        if (
                maximum is None or
                scalar >
                maximum):
            maximum = scalar

        node_label = (
            value.nodeLabel
            if hasattr(
                value,
                'nodeLabel'
            )
            else -1
        )
        labels.append(
            node_label
        )

    return {
        'count': len(
            values
        ),
        'sum': total,
        'min': (
            minimum
            if minimum is not None
            else 0.0
        ),
        'max': (
            maximum
            if maximum is not None
            else 0.0
        ),
        'labels': tuple(
            labels
        ),
    }


def rp_set_names(odb):
    names = sorted_keys(
        odb.rootAssembly.nodeSets
    )

    selected = tuple(
        name
        for name in names
        if (
            name ==
            LOAD_RP_SET or
            name ==
            FIX_RP_SET or
            name.startswith(
                PIN_RP_PREFIX
            )
        )
    )

    require(
        LOAD_RP_SET in selected,
        'LOAD_RP_SET_NOT_IN_ODB',
    )
    require(
        FIX_RP_SET in selected,
        'FIX_RP_SET_NOT_IN_ODB',
    )
    require(
        len(
            [
                name
                for name in selected
                if name.startswith(
                    PIN_RP_PREFIX
                )
            ]
        ) ==
        24,
        (
            'PIN_RP_SET_COUNT_NOT_24:ACTUAL=%d' %
            len(
                [
                    name
                    for name in selected
                    if name.startswith(
                        PIN_RP_PREFIX
                    )
                ]
            )
        ),
    )

    print(
        'ODB_RP_SET_INVENTORY='
        'LOAD:1|FIX:1|PIN:24|TOTAL:%d|PASS:YES' %
        len(
            selected
        )
    )

    return selected


def field_or_none(
        frame,
        field_name):

    if field_name not in sorted_keys(
            frame.fieldOutputs):
        return None

    return frame.fieldOutputs[
        field_name
    ]


def write_field_rp(
        odb,
        step,
        peak_time):

    set_context(
        'WRITE_SELECTED_FRAME_RP_FIELDS',
        FIELD_RP_CSV,
    )

    peak_index, peak_frame = nearest_frame(
        step,
        peak_time,
    )
    final_index = len(
        step.frames
    ) - 1
    final_frame = step.frames[
        -1
    ]

    selected_frames = (
        (
            'PEAK_NEAREST',
            peak_index,
            peak_frame,
        ),
        (
            'FINAL',
            final_index,
            final_frame,
        ),
    )

    set_names = rp_set_names(
        odb
    )
    rows = []
    totals = {}

    for frame_label, frame_index, frame in selected_frames:
        u_field = field_or_none(
            frame,
            'U',
        )
        rf_field = field_or_none(
            frame,
            'RF',
        )
        cf_field = field_or_none(
            frame,
            'CF',
        )

        require(
            u_field is not None,
            (
                'U_FIELD_NOT_AVAILABLE:FRAME=%s' %
                frame_label
            ),
        )
        require(
            rf_field is not None,
            (
                'RF_FIELD_NOT_AVAILABLE:FRAME=%s' %
                frame_label
            ),
        )

        frame_totals = {
            'load_rf3': 0.0,
            'fix_rf3': 0.0,
            'pin_rf3': 0.0,
            'all_rf3': 0.0,
            'load_cf3': 0.0,
            'fix_cf3': 0.0,
            'pin_cf3': 0.0,
            'all_cf3': 0.0,
        }

        for set_name in set_names:
            region = odb.rootAssembly.nodeSets[
                set_name
            ]
            u3 = component_sum(
                u_field,
                region,
                2,
            )
            rf3 = component_sum(
                rf_field,
                region,
                2,
            )
            cf3 = (
                component_sum(
                    cf_field,
                    region,
                    2,
                )
                if cf_field is not None
                else {
                    'count': 0,
                    'sum': 0.0,
                    'min': 0.0,
                    'max': 0.0,
                    'labels': tuple(),
                }
            )

            if set_name == LOAD_RP_SET:
                group = 'LOAD'
                frame_totals[
                    'load_rf3'
                ] += rf3[
                    'sum'
                ]
                frame_totals[
                    'load_cf3'
                ] += cf3[
                    'sum'
                ]
            elif set_name == FIX_RP_SET:
                group = 'FIX'
                frame_totals[
                    'fix_rf3'
                ] += rf3[
                    'sum'
                ]
                frame_totals[
                    'fix_cf3'
                ] += cf3[
                    'sum'
                ]
            else:
                group = 'PIN'
                frame_totals[
                    'pin_rf3'
                ] += rf3[
                    'sum'
                ]
                frame_totals[
                    'pin_cf3'
                ] += cf3[
                    'sum'
                ]

            frame_totals[
                'all_rf3'
            ] += rf3[
                'sum'
            ]
            frame_totals[
                'all_cf3'
            ] += cf3[
                'sum'
            ]

            rows.append(
                {
                    'frame_label': frame_label,
                    'frame_index': frame_index,
                    'time': float(
                        frame.frameValue
                    ),
                    'set_name': set_name,
                    'group': group,
                    'node_count': u3[
                        'count'
                    ],
                    'node_labels': text(
                        u3[
                            'labels'
                        ]
                    ),
                    'u3_sum': u3[
                        'sum'
                    ],
                    'u3_min': u3[
                        'min'
                    ],
                    'u3_max': u3[
                        'max'
                    ],
                    'rf3_sum': rf3[
                        'sum'
                    ],
                    'cf3_sum': cf3[
                        'sum'
                    ],
                }
            )

        totals[
            frame_label
        ] = frame_totals

    handle = csv_open(
        FIELD_RP_CSV
    )

    try:
        writer = csv.writer(
            handle
        )
        writer.writerow(
            (
                'frame_label',
                'frame_index',
                'time_s',
                'rp_set',
                'group',
                'node_count',
                'node_labels',
                'U3_sum',
                'U3_min',
                'U3_max',
                'RF3_sum',
                'CF3_sum',
            )
        )

        for row in rows:
            writer.writerow(
                (
                    row[
                        'frame_label'
                    ],
                    row[
                        'frame_index'
                    ],
                    '%0.16g' %
                    row[
                        'time'
                    ],
                    row[
                        'set_name'
                    ],
                    row[
                        'group'
                    ],
                    row[
                        'node_count'
                    ],
                    row[
                        'node_labels'
                    ],
                    '%0.16g' %
                    row[
                        'u3_sum'
                    ],
                    '%0.16g' %
                    row[
                        'u3_min'
                    ],
                    '%0.16g' %
                    row[
                        'u3_max'
                    ],
                    '%0.16g' %
                    row[
                        'rf3_sum'
                    ],
                    '%0.16g' %
                    row[
                        'cf3_sum'
                    ],
                )
            )
    finally:
        handle.close()

    for frame_label in (
            'PEAK_NEAREST',
            'FINAL'):
        values = totals[
            frame_label
        ]
        support_rf3 = (
            values[
                'fix_rf3'
            ] +
            values[
                'pin_rf3'
            ]
        )
        equilibrium = (
            values[
                'load_rf3'
            ] +
            support_rf3
        )
        ratio = abs(
            equilibrium
        ) / max(
            abs(
                values[
                    'load_rf3'
                ]
            ),
            abs(
                support_rf3
            ),
            ZERO,
        )

        print(
            'FIELD_RP_REACTION_DECOMPOSITION='
            'FRAME:%s|LOAD_RF3:%0.16g|FIX_RF3:%0.16g|'
            'PIN_RF3_SUM:%0.16g|SUPPORT_RF3_SUM:%0.16g|'
            'ALL_RP_RF3_SUM:%0.16g|EQUILIBRIUM_RATIO:%0.16g|'
            'LOAD_CF3:%0.16g|FIX_CF3:%0.16g|'
            'PIN_CF3_SUM:%0.16g' % (
                frame_label,
                values[
                    'load_rf3'
                ],
                values[
                    'fix_rf3'
                ],
                values[
                    'pin_rf3'
                ],
                support_rf3,
                values[
                    'all_rf3'
                ],
                ratio,
                values[
                    'load_cf3'
                ],
                values[
                    'fix_cf3'
                ],
                values[
                    'pin_cf3'
                ],
            )
        )

    print(
        'SELECTED_FRAME_RP_FIELD_WRITE='
        'PEAK_FRAME_INDEX:%d|PEAK_FRAME_TIME:%0.16g|'
        'FINAL_FRAME_INDEX:%d|FINAL_FRAME_TIME:%0.16g|'
        'CSV:%s|PASS:YES' % (
            peak_index,
            float(
                peak_frame.frameValue
            ),
            final_index,
            float(
                final_frame.frameValue
            ),
            FIELD_RP_CSV,
        )
    )

    return {
        'rows': rows,
        'totals': totals,
        'peak_frame_index': peak_index,
        'peak_frame_time': float(
            peak_frame.frameValue
        ),
        'final_frame_index': final_index,
        'final_frame_time': float(
            final_frame.frameValue
        ),
    }


def vector_component_extrema(
        field,
        instance,
        component_index):

    subset = field.getSubset(
        region=instance
    )
    minimum = None
    maximum = None
    count = 0

    for value in subset.values:
        data = value.data

        if len(
                data) <= component_index:
            continue

        scalar = float(
            data[
                component_index
            ]
        )
        count += 1

        if (
                minimum is None or
                scalar <
                minimum):
            minimum = scalar

        if (
                maximum is None or
                scalar >
                maximum):
            maximum = scalar

    return {
        'count': count,
        'min': (
            minimum
            if minimum is not None
            else 0.0
        ),
        'max': (
            maximum
            if maximum is not None
            else 0.0
        ),
    }


def scalar_mises(value):
    try:
        return float(
            value.mises
        )
    except Exception:
        data = tuple(
            float(
                item
            )
            for item in value.data
        )

        if len(
                data) < 6:
            return None

        s11, s22, s33, s12, s13, s23 = data[
            :6
        ]

        return math.sqrt(
            0.5 * (
                (
                    s11 -
                    s22
                ) ** 2 +
                (
                    s22 -
                    s33
                ) ** 2 +
                (
                    s33 -
                    s11
                ) ** 2
            ) +
            3.0 * (
                s12 ** 2 +
                s13 ** 2 +
                s23 ** 2
            )
        )


def stress_extrema(
        field,
        instance,
        is_uhpc):

    subset = field.getSubset(
        region=instance
    )
    mises_max = None
    s33_min = None
    s33_max = None
    count = 0

    for value in subset.values:
        data = value.data
        count += 1

        mises = scalar_mises(
            value
        )

        if (
                mises is not None and
                (
                    mises_max is None or
                    mises >
                    mises_max
                )):
            mises_max = mises

        if (
                is_uhpc and
                len(
                    data) >= 3):
            s33 = float(
                data[
                    2
                ]
            )

            if (
                    s33_min is None or
                    s33 <
                    s33_min):
                s33_min = s33

            if (
                    s33_max is None or
                    s33 >
                    s33_max):
                s33_max = s33

    return {
        'count': count,
        'mises_max': (
            mises_max
            if mises_max is not None
            else 0.0
        ),
        's33_min': (
            s33_min
            if s33_min is not None
            else 0.0
        ),
        's33_max': (
            s33_max
            if s33_max is not None
            else 0.0
        ),
    }


def write_instance_path(
        odb,
        step,
        peak_time):

    set_context(
        'WRITE_INSTANCE_LOAD_PATH',
        INSTANCE_PATH_CSV,
    )

    peak_index, peak_frame = nearest_frame(
        step,
        peak_time,
    )
    selected_frames = (
        (
            'PEAK_NEAREST',
            peak_index,
            peak_frame,
        ),
        (
            'FINAL',
            len(
                step.frames
            ) -
            1,
            step.frames[
                -1
            ],
        ),
    )

    instance_names = sorted_keys(
        odb.rootAssembly.instances
    )

    for name in TARGET_INSTANCES:
        require(
            name in instance_names,
            (
                'TARGET_INSTANCE_NOT_FOUND:%s' %
                name
            ),
        )

    rows = []

    for frame_label, frame_index, frame in selected_frames:
        u_field = field_or_none(
            frame,
            'U',
        )
        s_field = field_or_none(
            frame,
            'S',
        )

        require(
            u_field is not None,
            (
                'U_FIELD_NOT_AVAILABLE:FRAME=%s' %
                frame_label
            ),
        )
        require(
            s_field is not None,
            (
                'S_FIELD_NOT_AVAILABLE:FRAME=%s' %
                frame_label
            ),
        )

        for instance_name in TARGET_INSTANCES:
            instance = odb.rootAssembly.instances[
                instance_name
            ]
            u3 = vector_component_extrema(
                u_field,
                instance,
                2,
            )
            stress = stress_extrema(
                s_field,
                instance,
                instance_name ==
                'C-C-1',
            )

            rows.append(
                {
                    'frame_label': frame_label,
                    'frame_index': frame_index,
                    'time': float(
                        frame.frameValue
                    ),
                    'instance': instance_name,
                    'u_count': u3[
                        'count'
                    ],
                    'u3_min': u3[
                        'min'
                    ],
                    'u3_max': u3[
                        'max'
                    ],
                    'u3_range': (
                        u3[
                            'max'
                        ] -
                        u3[
                            'min'
                        ]
                    ),
                    'stress_count': stress[
                        'count'
                    ],
                    'mises_max': stress[
                        'mises_max'
                    ],
                    's33_min': stress[
                        's33_min'
                    ],
                    's33_max': stress[
                        's33_max'
                    ],
                }
            )

    handle = csv_open(
        INSTANCE_PATH_CSV
    )

    try:
        writer = csv.writer(
            handle
        )
        writer.writerow(
            (
                'frame_label',
                'frame_index',
                'time_s',
                'instance',
                'U_value_count',
                'U3_min',
                'U3_max',
                'U3_range',
                'S_value_count',
                'Mises_max',
                'S33_min_UHPC_only',
                'S33_max_UHPC_only',
            )
        )

        for row in rows:
            writer.writerow(
                (
                    row[
                        'frame_label'
                    ],
                    row[
                        'frame_index'
                    ],
                    '%0.16g' %
                    row[
                        'time'
                    ],
                    row[
                        'instance'
                    ],
                    row[
                        'u_count'
                    ],
                    '%0.16g' %
                    row[
                        'u3_min'
                    ],
                    '%0.16g' %
                    row[
                        'u3_max'
                    ],
                    '%0.16g' %
                    row[
                        'u3_range'
                    ],
                    row[
                        'stress_count'
                    ],
                    '%0.16g' %
                    row[
                        'mises_max'
                    ],
                    '%0.16g' %
                    row[
                        's33_min'
                    ],
                    '%0.16g' %
                    row[
                        's33_max'
                    ],
                )
            )
    finally:
        handle.close()

    for row in rows:
        print(
            'INSTANCE_LOAD_PATH='
            'FRAME:%s|INSTANCE:%s|U3_MIN:%0.16g|'
            'U3_MAX:%0.16g|U3_RANGE:%0.16g|'
            'MISES_MAX:%0.16g|UHPC_S33_MIN:%0.16g|'
            'UHPC_S33_MAX:%0.16g' % (
                row[
                    'frame_label'
                ],
                row[
                    'instance'
                ],
                row[
                    'u3_min'
                ],
                row[
                    'u3_max'
                ],
                row[
                    'u3_range'
                ],
                row[
                    'mises_max'
                ],
                row[
                    's33_min'
                ],
                row[
                    's33_max'
                ],
            )
        )

    print(
        'INSTANCE_LOAD_PATH_WRITE='
        'ROWS:%d|CSV:%s|PASS:YES' % (
            len(
                rows
            ),
            INSTANCE_PATH_CSV,
        )
    )

    return {
        'rows': rows,
    }


def find_instance_row(
        rows,
        frame_label,
        instance_name):

    for row in rows:
        if (
                row[
                    'frame_label'
                ] ==
                frame_label and
                row[
                    'instance'
                ] ==
                instance_name):
            return row

    return None


def write_summary(
        history_result,
        field_rp_result,
        instance_result):

    set_context(
        'WRITE_SUMMARY',
        SUMMARY_TXT,
    )

    final_rp = field_rp_result[
        'totals'
    ][
        'FINAL'
    ]
    peak_rp = field_rp_result[
        'totals'
    ][
        'PEAK_NEAREST'
    ]
    core_peak = find_instance_row(
        instance_result[
            'rows'
        ],
        'PEAK_NEAREST',
        'C-C-1',
    )
    core_final = find_instance_row(
        instance_result[
            'rows'
        ],
        'FINAL',
        'C-C-1',
    )
    shell_peak = find_instance_row(
        instance_result[
            'rows'
        ],
        'PEAK_NEAREST',
        'C-S-SHELL-1',
    )
    shell_final = find_instance_row(
        instance_result[
            'rows'
        ],
        'FINAL',
        'C-S-SHELL-1',
    )

    handle = open(
        SUMMARY_TXT,
        'w',
    )

    try:
        handle.write(
            'UCFT_V3R2_R39_REV41B_LOAD_PATH_AUDIT\n'
        )
        handle.write(
            'SOURCE_JOB=%s\n' %
            JOB_NAME
        )
        handle.write(
            'SOURCE_ODB=%s\n' %
            ODB_PATH
        )
        handle.write(
            'CANONICAL_INPUT=%s\n' %
            CANONICAL_INPUT_PATH
        )
        handle.write(
            'CANONICAL_SHA256=%s\n' %
            EXPECTED_CANONICAL_SHA256
        )
        handle.write(
            'EXPECTED_PRESCRIBED_U3=%0.16g\n' %
            EXPECTED_PRESCRIBED_U3
        )
        handle.write(
            'HISTORY_FINAL_LOAD_U3=%0.16g\n' %
            history_result[
                'final'
            ][
                'load_u3'
            ]
        )
        handle.write(
            'HISTORY_FINAL_U3_DIFFERENCE_FROM_EXPECTED=%0.16g\n' % (
                history_result[
                    'final'
                ][
                    'load_u3'
                ] -
                EXPECTED_PRESCRIBED_U3
            )
        )
        handle.write(
            'HISTORY_PEAK_TIME=%0.16g\n' %
            history_result[
                'peak'
            ][
                'time'
            ]
        )
        handle.write(
            'HISTORY_PEAK_LOAD_U3=%0.16g\n' %
            history_result[
                'peak'
            ][
                'load_u3'
            ]
        )
        handle.write(
            'HISTORY_PEAK_LOAD_RF3=%0.16g\n' %
            history_result[
                'peak'
            ][
                'load_rf3'
            ]
        )
        handle.write(
            'HISTORY_PEAK_ABS_LOAD_RF3=%0.16g\n' %
            abs(
                history_result[
                    'peak'
                ][
                    'load_rf3'
                ]
            )
        )
        handle.write(
            'FIELD_PEAK_NEAREST_TIME=%0.16g\n' %
            field_rp_result[
                'peak_frame_time'
            ]
        )
        handle.write(
            'FIELD_PEAK_LOAD_RF3=%0.16g\n' %
            peak_rp[
                'load_rf3'
            ]
        )
        handle.write(
            'FIELD_PEAK_FIX_RF3=%0.16g\n' %
            peak_rp[
                'fix_rf3'
            ]
        )
        handle.write(
            'FIELD_PEAK_PIN_RF3_SUM=%0.16g\n' %
            peak_rp[
                'pin_rf3'
            ]
        )
        handle.write(
            'FIELD_PEAK_ALL_RP_RF3_SUM=%0.16g\n' %
            peak_rp[
                'all_rf3'
            ]
        )
        handle.write(
            'FIELD_FINAL_LOAD_RF3=%0.16g\n' %
            final_rp[
                'load_rf3'
            ]
        )
        handle.write(
            'FIELD_FINAL_FIX_RF3=%0.16g\n' %
            final_rp[
                'fix_rf3'
            ]
        )
        handle.write(
            'FIELD_FINAL_PIN_RF3_SUM=%0.16g\n' %
            final_rp[
                'pin_rf3'
            ]
        )
        handle.write(
            'FIELD_FINAL_ALL_RP_RF3_SUM=%0.16g\n' %
            final_rp[
                'all_rf3'
            ]
        )

        for label, row in (
                (
                    'CORE_PEAK',
                    core_peak,
                ),
                (
                    'CORE_FINAL',
                    core_final,
                ),
                (
                    'SHELL_PEAK',
                    shell_peak,
                ),
                (
                    'SHELL_FINAL',
                    shell_final,
                )):
            require(
                row is not None,
                (
                    'SUMMARY_INSTANCE_ROW_MISSING:%s' %
                    label
                ),
            )
            handle.write(
                '%s_U3_MIN=%0.16g\n' % (
                    label,
                    row[
                        'u3_min'
                    ],
                )
            )
            handle.write(
                '%s_U3_MAX=%0.16g\n' % (
                    label,
                    row[
                        'u3_max'
                    ],
                )
            )
            handle.write(
                '%s_U3_RANGE=%0.16g\n' % (
                    label,
                    row[
                        'u3_range'
                    ],
                )
            )
            handle.write(
                '%s_MISES_MAX=%0.16g\n' % (
                    label,
                    row[
                        'mises_max'
                    ],
                )
            )
            handle.write(
                '%s_UHPC_S33_MIN=%0.16g\n' % (
                    label,
                    row[
                        's33_min'
                    ],
                )
            )
            handle.write(
                '%s_UHPC_S33_MAX=%0.16g\n' % (
                    label,
                    row[
                        's33_max'
                    ],
                )
            )

        handle.write(
            'MODEL_MODIFIED=NO\n'
        )
        handle.write(
            'ODB_MODIFIED=NO\n'
        )
        handle.write(
            'JOB_ACTION_PERFORMED=NO\n'
        )
    finally:
        handle.close()

    print(
        'SUMMARY_WRITE='
        'PATH:%s|PASS:YES' %
        SUMMARY_TXT
    )


def write_evidence_manifest():
    set_context(
        'WRITE_EVIDENCE_MANIFEST',
        EVIDENCE_MANIFEST,
    )

    outputs = (
        CANONICAL_BLOCKS_TXT,
        HISTORY_RP_CSV,
        FIELD_RP_CSV,
        INSTANCE_PATH_CSV,
        SUMMARY_TXT,
    )

    handle = open(
        EVIDENCE_MANIFEST,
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
            'RUN_TOKEN=%s\n' %
            RUN_TOKEN
        )
        handle.write(
            'RUN_DIRECTORY=%s\n' %
            RUN_DIRECTORY
        )
        handle.write(
            'SOURCE_JOB=%s\n' %
            JOB_NAME
        )
        handle.write(
            'SOURCE_ODB_SIZE=%d\n' %
            EXPECTED_ODB_SIZE
        )
        handle.write(
            'SOURCE_CANONICAL_SHA256=%s\n' %
            EXPECTED_CANONICAL_SHA256
        )
        handle.write(
            'ODB_READ_ONLY=YES\n'
        )
        handle.write(
            'CANONICAL_READ_ONLY=YES\n'
        )
        handle.write(
            'MODEL_MODIFIED=NO\n'
        )
        handle.write(
            'JOB_ACTION_PERFORMED=NO\n'
        )

        for path in outputs:
            handle.write(
                'OUTPUT_FILE=%s|SIZE=%d|SHA256=%s\n' % (
                    path,
                    os.path.getsize(
                        path
                    ),
                    sha256_file(
                        path
                    ),
                )
            )
    finally:
        handle.close()

    print(
        'EVIDENCE_MANIFEST_WRITE='
        'PATH:%s|PASS:YES' %
        EVIDENCE_MANIFEST
    )


def finalize_run():
    set_context(
        'FINALIZE_RUN',
        RUN_DIRECTORY,
    )

    require(
        os.path.isfile(
            SUMMARY_TXT
        ),
        'SUMMARY_NOT_FOUND_BEFORE_FINALIZE',
    )
    require(
        os.path.isfile(
            EVIDENCE_MANIFEST
        ),
        'EVIDENCE_MANIFEST_NOT_FOUND_BEFORE_FINALIZE',
    )

    handle = open(
        COMPLETE_MARKER,
        'w',
    )

    try:
        handle.write(
            'STATUS=COMPLETE\n'
        )
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'RUN_DIRECTORY=%s\n' %
            RUN_DIRECTORY
        )
        handle.write(
            'SUMMARY=%s\n' %
            SUMMARY_TXT
        )
        handle.write(
            'EVIDENCE_MANIFEST=%s\n' %
            EVIDENCE_MANIFEST
        )
    finally:
        handle.close()

    if os.path.isfile(
            INCOMPLETE_MARKER):
        os.remove(
            INCOMPLETE_MARKER
        )

    print(
        'RUN_FINALIZE='
        'COMPLETE_MARKER:%s|PASS:YES' %
        COMPLETE_MARKER
    )


def print_header():
    print(
        'UCFT_V3R2_R39_LOAD_PATH_AND_RP_REACTION_'
        'READ_ONLY_AUDIT_REV41B_BEGIN'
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
        'SOURCE_JOB=%s' %
        JOB_NAME
    )
    print(
        'ODB_PATH=%s' %
        ODB_PATH
    )
    print(
        'CANONICAL_INPUT_PATH=%s' %
        CANONICAL_INPUT_PATH
    )
    print(
        'RUN_DIRECTORY=%s' %
        RUN_DIRECTORY
    )
    print(
        'ODB_READ_ONLY=YES'
    )
    print(
        'CANONICAL_READ_ONLY=YES'
    )
    print(
        'MODEL_ACCESS_AUTHORIZED=NO'
    )
    print(
        'MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'JOB_ACTION_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )


def main():
    global ODB_OBJECT

    print_header()
    passed = False

    try:
        preflight()
        write_canonical_blocks()
        step = open_odb()
        load, fix = identify_load_fix_history(
            step
        )
        history_result = write_history_rp(
            load,
            fix,
        )
        field_rp_result = write_field_rp(
            ODB_OBJECT,
            step,
            history_result[
                'peak'
            ][
                'time'
            ],
        )
        instance_result = write_instance_path(
            ODB_OBJECT,
            step,
            history_result[
                'peak'
            ][
                'time'
            ],
        )
        write_summary(
            history_result,
            field_rp_result,
            instance_result,
        )

        ODB_OBJECT.close()
        ODB_OBJECT = None

        write_evidence_manifest()
        finalize_run()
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

    finally:
        if ODB_OBJECT is not None:
            try:
                ODB_OBJECT.close()
            except Exception:
                pass
            ODB_OBJECT = None

    if passed:
        print(
            'UCFT_V3R2_R39_LOAD_PATH_AUDIT_REV41B=PASS'
        )
        print(
            'RUN_DIRECTORY=%s' %
            RUN_DIRECTORY
        )
        print(
            'CANONICAL_BLOCKS_TXT=%s' %
            CANONICAL_BLOCKS_TXT
        )
        print(
            'HISTORY_RP_CSV=%s' %
            HISTORY_RP_CSV
        )
        print(
            'FIELD_RP_CSV=%s' %
            FIELD_RP_CSV
        )
        print(
            'INSTANCE_PATH_CSV=%s' %
            INSTANCE_PATH_CSV
        )
        print(
            'SUMMARY_TXT=%s' %
            SUMMARY_TXT
        )
        print(
            'COMPLETE_MARKER=%s' %
            COMPLETE_MARKER
        )
        print(
            'NEXT_STEP=CLASSIFY_AS_OUTPUT_MAPPING_ERROR_'
            'LOAD_PATH_DISCONNECTION_OR_SUPPORT_REACTION_TRANSFER'
        )
    else:
        print(
            'UCFT_V3R2_R39_LOAD_PATH_AUDIT_REV41B=FAILED_SAFE'
        )
        print(
            'FAILED_RUN_DIRECTORY=%s' %
            RUN_DIRECTORY
        )
        print(
            'INCOMPLETE_MARKER=%s' %
            INCOMPLETE_MARKER
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_FAILED_READ_STAGE'
        )

    print(
        'ODB_MODIFIED=NO'
    )
    print(
        'CANONICAL_MODIFIED=NO'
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
        'SCRIPT_END=NORMAL'
    )


main()

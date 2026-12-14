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
    'UCFT_V3R2_R39_FAST_HISTORY_ONLY_'
    'POSTPROCESS_REV41A.py'
)
SCRIPT_REVISION = 411
SCRIPT_BUILD_MARKER = (
    'UCFT_R39_HISTORY_ONLY_LINEAR_TIME_STREAMED_'
    'NO_FIELD_SCAN_UNIQUE_TRANSACTION_DIRECTORY'
)

WORKING_DIRECTORY = r'C:\03SCI\abaqus-UCFT test'
JOB_NAME = 'UCFT_V3R2_R39_SERIAL'

ODB_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.odb',
)
STA_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.sta',
)
MANIFEST_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.evidence.sha256.txt',
)

EXPECTED_ODB_SIZE = 2652518228
EXPECTED_CANONICAL_SHA256 = (
    '53d235270f3551fb92af035289fce5655'
    '5c1be84f90fd40bbb26d69dfbbdf230'
)
EXPECTED_STEP_NAME = 'Step-1'
EXPECTED_FINAL_FRAME_COUNT = 201
EXPECTED_FINAL_TIME = 5.0

LOAD_DISPLACEMENT_MINIMUM = 5.0
FIX_DISPLACEMENT_MAXIMUM = 1.0e-04
TIME_TOLERANCE = 1.0e-08
ZERO = 1.0e-30
MAX_ENERGY_CSV_ROWS = 5001
PROGRESS_REPORT_PARTS = 20

ENERGY_CANDIDATES = (
    'ALLAE',
    'ALLCD',
    'ALLDMD',
    'ALLFD',
    'ALLIE',
    'ALLKE',
    'ALLPD',
    'ALLSE',
    'ALLVD',
    'ALLWK',
    'ETOTAL',
)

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
    '_REV41A_RUN_' +
    RUN_TOKEN,
)

LOAD_CSV = os.path.join(
    RUN_DIRECTORY,
    'load_displacement.csv',
)
ENERGY_CSV = os.path.join(
    RUN_DIRECTORY,
    'energy_history_sampled.csv',
)
SUMMARY_TXT = os.path.join(
    RUN_DIRECTORY,
    'summary.txt',
)
MANIFEST_TXT = os.path.join(
    RUN_DIRECTORY,
    'postprocess.evidence.sha256.txt',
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


class PostprocessError(Exception):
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
    raise PostprocessError(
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


def csv_open(path):
    return open(
        path,
        'wb',
    )


def sorted_keys(repository):
    keys = list(
        repository.keys()
    )
    keys.sort()

    return tuple(
        keys
    )


def manifest_values(path):
    result = {}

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

        if key not in result:
            result[
                key
            ] = value.strip()

    return result


def require_manifest(
        values,
        key,
        expected,
        case_insensitive=False):

    normalized_key = key.upper()

    require(
        normalized_key in values,
        (
            'MANIFEST_KEY_MISSING:%s' %
            normalized_key
        ),
    )

    actual = values[
        normalized_key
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
                normalized_key,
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
            STA_PATH
        ),
        (
            'STA_NOT_FOUND:%s' %
            STA_PATH
        ),
    )
    require(
        os.path.isfile(
            MANIFEST_PATH
        ),
        (
            'SOURCE_MANIFEST_NOT_FOUND:%s' %
            MANIFEST_PATH
        ),
    )

    sta_upper = ' '.join(
        read_text(
            STA_PATH
        ).upper().split()
    )
    require(
        (
            'COMPLETED SUCCESSFULLY' in
            sta_upper or
            'THE ANALYSIS HAS COMPLETED' in
            sta_upper
        ),
        'STA_DOES_NOT_CONFIRM_COMPLETION',
    )

    values = manifest_values(
        MANIFEST_PATH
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
        'CANONICAL_SHA256',
        EXPECTED_CANONICAL_SHA256,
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
        'ODB_PRESENT',
        'YES',
        True,
    )
    require_manifest(
        values,
        'ODB_SIZE',
        EXPECTED_ODB_SIZE,
        False,
    )

    create_run_directory()

    print(
        'REV41A_PREFLIGHT='
        'ODB_SIZE:%d|STA_COMPLETED:YES|'
        'SOURCE_MANIFEST:PASS|'
        'CANONICAL_SHA256:MATCH|PASS:YES' %
        EXPECTED_ODB_SIZE
    )


def open_completed_odb():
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
        EXPECTED_FINAL_FRAME_COUNT,
        (
            'FRAME_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_FINAL_FRAME_COUNT,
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


def raw_history_data(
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


def max_abs_value(data):
    maximum = 0.0

    for pair in data:
        value = abs(
            float(
                pair[
                    1
                ]
            )
        )

        if value > maximum:
            maximum = value

    return maximum


def identify_rp_regions(step):
    set_context(
        'IDENTIFY_RP_REGIONS',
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

        u3_data = raw_history_data(
            region,
            'U3',
        )
        rf3_data = raw_history_data(
            region,
            'RF3',
        )

        require(
            len(
                u3_data
            ) ==
            len(
                rf3_data
            ),
            (
                'RP_HISTORY_LENGTH_MISMATCH:'
                'REGION=%s|U3=%d|RF3=%d' % (
                    key,
                    len(
                        u3_data
                    ),
                    len(
                        rf3_data
                    ),
                )
            ),
        )

        candidates.append(
            {
                'key': key,
                'region': region,
                'u3': u3_data,
                'rf3': rf3_data,
                'max_abs_u3': max_abs_value(
                    u3_data
                ),
                'max_abs_rf3': max_abs_value(
                    rf3_data
                ),
            }
        )

    require(
        len(
            candidates
        ) >= 2,
        (
            'RP_CANDIDATE_COUNT_LESS_THAN_2:%d' %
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

    require(
        load[
            'max_abs_u3'
        ] >=
        LOAD_DISPLACEMENT_MINIMUM,
        (
            'LOAD_RP_DISPLACEMENT_TOO_SMALL:%0.16g' %
            load[
                'max_abs_u3'
            ]
        ),
    )
    require(
        fix[
            'max_abs_u3'
        ] <=
        FIX_DISPLACEMENT_MAXIMUM,
        (
            'FIX_RP_DISPLACEMENT_TOO_LARGE:%0.16g' %
            fix[
                'max_abs_u3'
            ]
        ),
    )

    print(
        'RP_REGION_CLASSIFICATION='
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


def require_aligned_times(
        data_a,
        data_b,
        label_a,
        label_b,
        index):

    time_a = float(
        data_a[
            index
        ][
            0
        ]
    )
    time_b = float(
        data_b[
            index
        ][
            0
        ]
    )

    require(
        abs(
            time_a -
            time_b
        ) <=
        TIME_TOLERANCE,
        (
            'HISTORY_TIME_GRID_MISMATCH:'
            'A=%s|B=%s|INDEX=%d|'
            'TIME_A=%0.16g|TIME_B=%0.16g' % (
                label_a,
                label_b,
                index,
                time_a,
                time_b,
            )
        ),
    )


def extract_load_history(
        load,
        fix):

    set_context(
        'EXTRACT_LOAD_HISTORY',
        LOAD_CSV,
    )

    series = (
        (
            'load_U3',
            load[
                'u3'
            ],
        ),
        (
            'load_RF3',
            load[
                'rf3'
            ],
        ),
        (
            'fix_U3',
            fix[
                'u3'
            ],
        ),
        (
            'fix_RF3',
            fix[
                'rf3'
            ],
        ),
    )

    count = len(
        series[
            0
        ][
            1
        ]
    )

    for label, data in series:
        require(
            len(
                data
            ) ==
            count,
            (
                'LOAD_HISTORY_LENGTH_MISMATCH:'
                'VARIABLE=%s|EXPECTED=%d|ACTUAL=%d' % (
                    label,
                    count,
                    len(
                        data
                    ),
                )
            ),
        )

    print(
        'LOAD_HISTORY_SCAN_BEGIN='
        'POINTS:%d|ALGORITHM:LINEAR_INDEX_ALIGNED' %
        count
    )

    handle = csv_open(
        LOAD_CSV
    )
    peak_load = None
    peak_fix = None
    peak_balanced = None

    try:
        writer = csv.writer(
            handle
        )
        writer.writerow(
            (
                'time_s',
                'load_U3_mm',
                'load_RF3_N',
                'fix_U3_mm',
                'fix_RF3_N',
                'load_force_abs_N',
                'fix_force_abs_N',
                'balanced_force_abs_N',
                'equilibrium_residual_N',
                'equilibrium_residual_ratio',
            )
        )

        for index in range(
                count):
            reference = series[
                0
            ][
                1
            ]

            for label, data in series[
                    1:]:
                require_aligned_times(
                    reference,
                    data,
                    series[
                        0
                    ][
                        0
                    ],
                    label,
                    index,
                )

            time_value = float(
                reference[
                    index
                ][
                    0
                ]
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

            load_abs = abs(
                load_rf3
            )
            fix_abs = abs(
                fix_rf3
            )
            balanced = 0.5 * (
                load_abs +
                fix_abs
            )
            residual = abs(
                load_rf3 +
                fix_rf3
            )
            ratio = residual / max(
                load_abs,
                fix_abs,
                ZERO,
            )

            row = {
                'index': index,
                'time': time_value,
                'load_u3': load_u3,
                'load_rf3': load_rf3,
                'fix_u3': fix_u3,
                'fix_rf3': fix_rf3,
                'load_abs': load_abs,
                'fix_abs': fix_abs,
                'balanced': balanced,
                'residual': residual,
                'ratio': ratio,
            }

            if (
                    peak_load is None or
                    load_abs >
                    peak_load[
                        'load_abs'
                    ]):
                peak_load = row

            if (
                    peak_fix is None or
                    fix_abs >
                    peak_fix[
                        'fix_abs'
                    ]):
                peak_fix = row

            if (
                    peak_balanced is None or
                    balanced >
                    peak_balanced[
                        'balanced'
                    ]):
                peak_balanced = row

            writer.writerow(
                (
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
                    load_abs,
                    '%0.16g' %
                    fix_abs,
                    '%0.16g' %
                    balanced,
                    '%0.16g' %
                    residual,
                    '%0.16g' %
                    ratio,
                )
            )
    finally:
        handle.close()

    print(
        'LOAD_HISTORY_SCAN_COMPLETE='
        'POINTS:%d|CSV:%s|PASS:YES' % (
            count,
            LOAD_CSV,
        )
    )
    print(
        'LOAD_PEAK='
        'TIME:%0.16g|U3:%0.16g|'
        'ABS_FORCE_N:%0.16g|ABS_FORCE_MN:%0.16g' % (
            peak_load[
                'time'
            ],
            peak_load[
                'load_u3'
            ],
            peak_load[
                'load_abs'
            ],
            peak_load[
                'load_abs'
            ] /
            1.0e06,
        )
    )
    print(
        'BALANCED_PEAK='
        'TIME:%0.16g|U3:%0.16g|'
        'ABS_FORCE_N:%0.16g|ABS_FORCE_MN:%0.16g|'
        'EQUILIBRIUM_RATIO:%0.16g' % (
            peak_balanced[
                'time'
            ],
            peak_balanced[
                'load_u3'
            ],
            peak_balanced[
                'balanced'
            ],
            peak_balanced[
                'balanced'
            ] /
            1.0e06,
            peak_balanced[
                'ratio'
            ],
        )
    )

    return {
        'count': count,
        'peak_load': peak_load,
        'peak_fix': peak_fix,
        'peak_balanced': peak_balanced,
    }


def identify_energy_region(step):
    set_context(
        'IDENTIFY_ENERGY_REGION',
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
        available = tuple(
            name
            for name in
            ENERGY_CANDIDATES
            if name in names
        )

        if (
                'ALLKE' in names or
                'ALLIE' in names or
                'ETOTAL' in names):
            candidates.append(
                (
                    key,
                    region,
                    available,
                )
            )

    require(
        len(
            candidates
        ) >= 1,
        'GLOBAL_ENERGY_REGION_NOT_FOUND',
    )

    candidates.sort(
        key=lambda item: (
            -len(
                item[
                    2
                ]
            ),
            item[
                0
            ],
        )
    )
    selected = candidates[
        0
    ]

    print(
        'ENERGY_REGION='
        'KEY:%s|VARIABLES:%s|PASS:YES' % (
            selected[
                0
            ],
            text(
                selected[
                    2
                ]
            ),
        )
    )

    return selected


def sample_stride(point_count):
    if point_count <= MAX_ENERGY_CSV_ROWS:
        return 1

    return int(
        math.ceil(
            float(
                point_count -
                1
            ) /
            float(
                MAX_ENERGY_CSV_ROWS -
                1
            )
        )
    )


def extract_energy_history(
        energy_info,
        peak_time):

    set_context(
        'EXTRACT_ENERGY_HISTORY_LINEAR',
        ENERGY_CSV,
    )

    region_key, region, available = energy_info

    require(
        len(
            available
        ) > 0,
        'ENERGY_VARIABLES_EMPTY',
    )

    raw = {}

    for variable_name in available:
        print(
            'ENERGY_VARIABLE_OPEN_BEGIN='
            'VARIABLE:%s' %
            variable_name
        )
        raw[
            variable_name
        ] = raw_history_data(
            region,
            variable_name,
        )
        print(
            'ENERGY_VARIABLE_OPEN_COMPLETE='
            'VARIABLE:%s|POINTS:%d' % (
                variable_name,
                len(
                    raw[
                        variable_name
                    ]
                ),
            )
        )

    reference_name = (
        'ALLIE'
        if 'ALLIE' in raw
        else available[
            0
        ]
    )
    reference = raw[
        reference_name
    ]
    count = len(
        reference
    )

    require(
        count > 0,
        'ENERGY_HISTORY_EMPTY',
    )

    for variable_name in available:
        require(
            len(
                raw[
                    variable_name
                ]
            ) ==
            count,
            (
                'ENERGY_HISTORY_LENGTH_MISMATCH:'
                'REFERENCE=%s:%d|VARIABLE=%s:%d' % (
                    reference_name,
                    count,
                    variable_name,
                    len(
                        raw[
                            variable_name
                        ]
                    ),
                )
            ),
        )

    stride = sample_stride(
        count
    )
    progress_stride = max(
        1,
        count //
        PROGRESS_REPORT_PARTS,
    )

    print(
        'ENERGY_LINEAR_SCAN_BEGIN='
        'REGION:%s|POINTS:%d|VARIABLE_COUNT:%d|'
        'COMPLEXITY:O_VARIABLES_TIMES_POINTS|'
        'CSV_MAX_ROWS:%d|SAMPLE_STRIDE:%d' % (
            region_key,
            count,
            len(
                available
            ),
            MAX_ENERGY_CSV_ROWS,
            stride,
        )
    )

    handle = csv_open(
        ENERGY_CSV
    )

    peak_row = None
    max_ratio_row = None
    final_row = None
    written_rows = 0

    try:
        writer = csv.writer(
            handle
        )
        writer.writerow(
            (
                'source_index',
                'time_s',
            ) + tuple(
                available
            ) + (
                'abs_ALLKE_over_abs_ALLIE',
            )
        )

        for index in range(
                count):
            time_value = float(
                reference[
                    index
                ][
                    0
                ]
            )
            values = {}

            for variable_name in available:
                data = raw[
                    variable_name
                ]
                require_aligned_times(
                    reference,
                    data,
                    reference_name,
                    variable_name,
                    index,
                )
                values[
                    variable_name
                ] = float(
                    data[
                        index
                    ][
                        1
                    ]
                )

            allke = values.get(
                'ALLKE',
                0.0,
            )
            allie = values.get(
                'ALLIE',
                0.0,
            )
            ratio = abs(
                allke
            ) / max(
                abs(
                    allie
                ),
                ZERO,
            )

            row = {
                'index': index,
                'time': time_value,
                'values': values,
                'ratio': ratio,
            }

            if (
                    peak_row is None or
                    abs(
                        time_value -
                        peak_time
                    ) <
                    abs(
                        peak_row[
                            'time'
                        ] -
                        peak_time
                    )):
                peak_row = row

            if (
                    time_value >=
                    EXPECTED_FINAL_TIME *
                    0.01 and
                    abs(
                        allie
                    ) >
                    ZERO and
                    (
                        max_ratio_row is None or
                        ratio >
                        max_ratio_row[
                            'ratio'
                        ]
                    )):
                max_ratio_row = row

            final_row = row

            should_write = (
                index == 0 or
                index ==
                count -
                1 or
                index %
                stride ==
                0
            )

            if should_write:
                writer.writerow(
                    (
                        index,
                        '%0.16g' %
                        time_value,
                    ) + tuple(
                        '%0.16g' %
                        values[
                            variable_name
                        ]
                        for variable_name in
                        available
                    ) + (
                        '%0.16g' %
                        ratio,
                    )
                )
                written_rows += 1

            if (
                    index == 0 or
                    index ==
                    count -
                    1 or
                    index %
                    progress_stride ==
                    0):
                percent = (
                    100.0 *
                    float(
                        index +
                        1
                    ) /
                    float(
                        count
                    )
                )
                print(
                    'ENERGY_LINEAR_SCAN_PROGRESS='
                    'INDEX:%d|POINTS:%d|PERCENT:%0.2f' % (
                        index +
                        1,
                        count,
                        percent,
                    )
                )
    finally:
        handle.close()

    require(
        peak_row is not None,
        'ENERGY_PEAK_NEAREST_ROW_NOT_FOUND',
    )
    require(
        final_row is not None,
        'ENERGY_FINAL_ROW_NOT_FOUND',
    )

    print(
        'ENERGY_LINEAR_SCAN_COMPLETE='
        'SOURCE_POINTS:%d|CSV_ROWS:%d|CSV:%s|PASS:YES' % (
            count,
            written_rows,
            ENERGY_CSV,
        )
    )
    print(
        'ENERGY_AT_LOAD_PEAK='
        'TIME:%0.16g|ALLKE:%0.16g|ALLIE:%0.16g|'
        'ABS_KE_OVER_ABS_IE:%0.16g' % (
            peak_row[
                'time'
            ],
            peak_row[
                'values'
            ].get(
                'ALLKE',
                0.0,
            ),
            peak_row[
                'values'
            ].get(
                'ALLIE',
                0.0,
            ),
            peak_row[
                'ratio'
            ],
        )
    )
    print(
        'ENERGY_FINAL='
        'TIME:%0.16g|ALLKE:%0.16g|ALLIE:%0.16g|'
        'ABS_KE_OVER_ABS_IE:%0.16g|ETOTAL:%0.16g' % (
            final_row[
                'time'
            ],
            final_row[
                'values'
            ].get(
                'ALLKE',
                0.0,
            ),
            final_row[
                'values'
            ].get(
                'ALLIE',
                0.0,
            ),
            final_row[
                'ratio'
            ],
            final_row[
                'values'
            ].get(
                'ETOTAL',
                0.0,
            ),
        )
    )

    if max_ratio_row is not None:
        print(
            'ENERGY_MAX_RATIO_AFTER_1_PERCENT_TIME='
            'TIME:%0.16g|RATIO:%0.16g' % (
                max_ratio_row[
                    'time'
                ],
                max_ratio_row[
                    'ratio'
                ],
            )
        )

    return {
        'region_key': region_key,
        'available': available,
        'source_points': count,
        'written_rows': written_rows,
        'peak_row': peak_row,
        'final_row': final_row,
        'max_ratio_row': max_ratio_row,
    }


def write_summary(
        load,
        fix,
        load_result,
        energy_result):

    set_context(
        'WRITE_SUMMARY',
        SUMMARY_TXT,
    )

    handle = open(
        SUMMARY_TXT,
        'w',
    )

    try:
        handle.write(
            'UCFT_V3R2_R39_REV41A_HISTORY_SUMMARY\n'
        )
        handle.write(
            'SOURCE_JOB=%s\n' %
            JOB_NAME
        )
        handle.write(
            'ODB_PATH=%s\n' %
            ODB_PATH
        )
        handle.write(
            'ODB_SIZE=%d\n' %
            EXPECTED_ODB_SIZE
        )
        handle.write(
            'STEP=%s\n' %
            EXPECTED_STEP_NAME
        )
        handle.write(
            'FIELD_FRAME_COUNT=%d\n' %
            EXPECTED_FINAL_FRAME_COUNT
        )
        handle.write(
            'FINAL_TIME=%0.16g\n' %
            EXPECTED_FINAL_TIME
        )
        handle.write(
            'LOAD_HISTORY_REGION=%s\n' %
            load[
                'key'
            ]
        )
        handle.write(
            'FIX_HISTORY_REGION=%s\n' %
            fix[
                'key'
            ]
        )
        handle.write(
            'LOAD_HISTORY_POINTS=%d\n' %
            load_result[
                'count'
            ]
        )
        handle.write(
            'LOAD_PEAK_FORCE_N=%0.16g\n' %
            load_result[
                'peak_load'
            ][
                'load_abs'
            ]
        )
        handle.write(
            'LOAD_PEAK_FORCE_MN=%0.16g\n' % (
                load_result[
                    'peak_load'
                ][
                    'load_abs'
                ] /
                1.0e06
            )
        )
        handle.write(
            'LOAD_PEAK_TIME=%0.16g\n' %
            load_result[
                'peak_load'
            ][
                'time'
            ]
        )
        handle.write(
            'LOAD_PEAK_U3=%0.16g\n' %
            load_result[
                'peak_load'
            ][
                'load_u3'
            ]
        )
        handle.write(
            'BALANCED_PEAK_FORCE_N=%0.16g\n' %
            load_result[
                'peak_balanced'
            ][
                'balanced'
            ]
        )
        handle.write(
            'BALANCED_PEAK_FORCE_MN=%0.16g\n' % (
                load_result[
                    'peak_balanced'
                ][
                    'balanced'
                ] /
                1.0e06
            )
        )
        handle.write(
            'BALANCED_PEAK_TIME=%0.16g\n' %
            load_result[
                'peak_balanced'
            ][
                'time'
            ]
        )
        handle.write(
            'BALANCED_PEAK_U3=%0.16g\n' %
            load_result[
                'peak_balanced'
            ][
                'load_u3'
            ]
        )
        handle.write(
            'BALANCED_PEAK_EQUILIBRIUM_RATIO=%0.16g\n' %
            load_result[
                'peak_balanced'
            ][
                'ratio'
            ]
        )
        handle.write(
            'ENERGY_REGION=%s\n' %
            energy_result[
                'region_key'
            ]
        )
        handle.write(
            'ENERGY_VARIABLES=%s\n' %
            text(
                energy_result[
                    'available'
                ]
            )
        )
        handle.write(
            'ENERGY_SOURCE_POINTS=%d\n' %
            energy_result[
                'source_points'
            ]
        )
        handle.write(
            'ENERGY_CSV_ROWS=%d\n' %
            energy_result[
                'written_rows'
            ]
        )
        handle.write(
            'KE_IE_RATIO_AT_LOAD_PEAK=%0.16g\n' %
            energy_result[
                'peak_row'
            ][
                'ratio'
            ]
        )
        handle.write(
            'KE_IE_RATIO_FINAL=%0.16g\n' %
            energy_result[
                'final_row'
            ][
                'ratio'
            ]
        )
        handle.write(
            'ETOTAL_FINAL=%0.16g\n' %
            energy_result[
                'final_row'
            ][
                'values'
            ].get(
                'ETOTAL',
                0.0,
            )
        )
        handle.write(
            'FIELD_OUTPUT_SCANNED=NO\n'
        )
        handle.write(
            'ODB_MODIFIED=NO\n'
        )
        handle.write(
            'MODEL_MODIFIED=NO\n'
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
        MANIFEST_TXT,
    )

    outputs = (
        LOAD_CSV,
        ENERGY_CSV,
        SUMMARY_TXT,
    )

    handle = open(
        MANIFEST_TXT,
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
            'ALGORITHM_COMPLEXITY=O_VARIABLES_TIMES_POINTS\n'
        )
        handle.write(
            'FIELD_OUTPUT_SCANNED=NO\n'
        )
        handle.write(
            'ODB_READ_ONLY=YES\n'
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
        MANIFEST_TXT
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
            MANIFEST_TXT
        ),
        'MANIFEST_NOT_FOUND_BEFORE_FINALIZE',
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
            'MANIFEST=%s\n' %
            MANIFEST_TXT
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
        'UCFT_V3R2_R39_FAST_HISTORY_ONLY_'
        'POSTPROCESS_REV41A_BEGIN'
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
        'RUN_DIRECTORY=%s' %
        RUN_DIRECTORY
    )
    print(
        'ODB_READ_ONLY=YES'
    )
    print(
        'FIELD_OUTPUT_SCAN_AUTHORIZED=NO'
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
        step = open_completed_odb()
        load, fix = identify_rp_regions(
            step
        )
        load_result = extract_load_history(
            load,
            fix,
        )
        energy_info = identify_energy_region(
            step
        )
        energy_result = extract_energy_history(
            energy_info,
            load_result[
                'peak_balanced'
            ][
                'time'
            ],
        )
        write_summary(
            load,
            fix,
            load_result,
            energy_result,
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
            'UCFT_V3R2_R39_HISTORY_POSTPROCESS_REV41A=PASS'
        )
        print(
            'RUN_DIRECTORY=%s' %
            RUN_DIRECTORY
        )
        print(
            'LOAD_CSV=%s' %
            LOAD_CSV
        )
        print(
            'ENERGY_CSV=%s' %
            ENERGY_CSV
        )
        print(
            'SUMMARY_TXT=%s' %
            SUMMARY_TXT
        )
        print(
            'MANIFEST_TXT=%s' %
            MANIFEST_TXT
        )
        print(
            'COMPLETE_MARKER=%s' %
            COMPLETE_MARKER
        )
        print(
            'NEXT_STEP=REVIEW_HISTORY_RESULTS_BEFORE_'
            'ANY_TARGETED_FIELD_OUTPUT_EXTRACTION'
        )
    else:
        print(
            'UCFT_V3R2_R39_HISTORY_POSTPROCESS_REV41A=FAILED_SAFE'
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
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_FAILED_STAGE'
        )

    print(
        'FIELD_OUTPUT_SCANNED=NO'
    )
    print(
        'ODB_MODIFIED=NO'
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

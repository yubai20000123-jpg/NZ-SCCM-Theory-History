# -*- coding: ascii -*-
from __future__ import print_function

from odbAccess import openOdb
import csv
import hashlib
import math
import os
import traceback


SCRIPT_NAME = (
    'UCFT_V3R2_R39_ODB_READ_ONLY_INTEGRATED_'
    'POSTPROCESS_REV40R1.py'
)
SCRIPT_REVISION = 401
SCRIPT_BUILD_MARKER = (
    'UCFT_R39_MANIFEST_KEY_VALUE_CASE_NORMALIZED_'
    'ODB_HISTORY_FIELD_READ_ONLY_POSTPROCESS_REV40R1'
)

WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)
JOB_NAME = (
    'UCFT_V3R2_R39_SERIAL'
)

ODB_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.odb',
)
STA_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.sta',
)
DAT_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.dat',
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
EXPECTED_TIME_PERIOD = 5.0
EXPECTED_FIELD_FRAME_INTERVALS = 200
EXPECTED_FINAL_FRAME_COUNT = 201

LOAD_DISPLACEMENT_CSV = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME +
    '_REV40R1_load_displacement.csv',
)
ENERGY_CSV = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME +
    '_REV40R1_energy_history.csv',
)
FIELD_EXTREMA_CSV = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME +
    '_REV40R1_selected_frame_field_extrema.csv',
)
HISTORY_INVENTORY_TXT = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME +
    '_REV40R1_history_inventory.txt',
)
SUMMARY_TXT = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME +
    '_REV40R1_summary.txt',
)
EVIDENCE_MANIFEST = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME +
    '_REV40R1_postprocess.evidence.sha256.txt',
)

OUTPUT_PATHS = (
    LOAD_DISPLACEMENT_CSV,
    ENERGY_CSV,
    FIELD_EXTREMA_CSV,
    HISTORY_INVENTORY_TXT,
    SUMMARY_TXT,
    EVIDENCE_MANIFEST,
)

ENERGY_VARIABLE_CANDIDATES = (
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

CONTACT_FIELD_PREFIXES = (
    'COPEN',
    'CPRESS',
    'CSHEAR',
    'CSLIP',
    'CSTRESS',
    'CDISP',
    'CSTATUS',
    'STATUS',
)
TIE_FIELD_PREFIXES = (
    'TIEDSTATUS',
    'TIEADJUST',
)

UHPC_INSTANCE_EXPECTED = 'C-C-1'
STEEL_SHELL_INSTANCE_EXPECTED = 'C-S-SHELL-1'

LOAD_FINAL_DISPLACEMENT_MINIMUM = 5.0
FIX_MAX_DISPLACEMENT_LIMIT = 1.0e-04
TIME_MATCH_TOLERANCE = 1.0e-08
ZERO_FORCE = 1.0e-20
ENERGY_RATIO_TIME_FRACTION_MINIMUM = 0.01

ODB_READ_ONLY = True
MODEL_ACCESS_AUTHORIZED = False
MODEL_MODIFICATION_AUTHORIZED = False
JOB_ACTION_AUTHORIZED = False
DATA_CHECK_AUTHORIZED = False
FORMAL_SOLVE_AUTHORIZED = False
ODB_WRITE_AUTHORIZED = False
SMALL_REPORT_FILE_WRITE_AUTHORIZED = True
MDB_SAVE_AUTHORIZED = False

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


def read_text(path):
    handle = open(
        path,
        'r',
    )

    try:
        return handle.read()
    finally:
        handle.close()


def normalized_upper(value):
    return ' '.join(
        value.upper().split()
    )


def manifest_key_values(path):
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
        value = value.strip()

        if key not in values:
            values[
                key
            ] = value

    return values


def require_manifest_value(
        values,
        key,
        expected,
        case_insensitive=False):

    normalized_key = key.upper()

    require(
        normalized_key in values,
        (
            'R39_MANIFEST_KEY_MISSING:%s' %
            normalized_key
        ),
    )

    actual = values[
        normalized_key
    ]

    if case_insensitive:
        passed = (
            actual.strip().lower() ==
            text(
                expected
            ).strip().lower()
        )
    else:
        passed = (
            actual.strip() ==
            text(
                expected
            ).strip()
        )

    require(
        passed,
        (
            'R39_MANIFEST_VALUE_MISMATCH:'
            'KEY=%s|EXPECTED=%s|ACTUAL=%s|'
            'CASE_INSENSITIVE=%s' % (
                normalized_key,
                text(
                    expected
                ),
                actual,
                (
                    'YES'
                    if case_insensitive
                    else 'NO'
                ),
            )
        ),
    )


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


def remove_output_if_exists(path):
    require(
        not os.path.exists(
            path
        ),
        (
            'OUTPUT_PATH_ALREADY_EXISTS:%s' %
            path
        ),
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
            'R39_ODB_NOT_PRESENT:%s' %
            ODB_PATH
        ),
    )
    require(
        os.path.getsize(
            ODB_PATH
        ) ==
        EXPECTED_ODB_SIZE,
        (
            'R39_ODB_SIZE_MISMATCH:'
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
            'R39_STA_NOT_PRESENT:%s' %
            STA_PATH
        ),
    )
    require(
        os.path.isfile(
            MANIFEST_PATH
        ),
        (
            'R39_EVIDENCE_MANIFEST_NOT_PRESENT:%s' %
            MANIFEST_PATH
        ),
    )

    sta_upper = normalized_upper(
        read_text(
            STA_PATH
        )
    )
    manifest_values = manifest_key_values(
        MANIFEST_PATH
    )

    require(
        (
            'COMPLETED SUCCESSFULLY' in
            sta_upper or
            'THE ANALYSIS HAS COMPLETED' in
            sta_upper
        ),
        'R39_STA_DOES_NOT_CONFIRM_SUCCESSFUL_COMPLETION',
    )

    require_manifest_value(
        manifest_values,
        'RESULT',
        'COMPLETED',
        case_insensitive=True,
    )
    require_manifest_value(
        manifest_values,
        'JOB_STATUS',
        'COMPLETED',
        case_insensitive=True,
    )
    require_manifest_value(
        manifest_values,
        'CANONICAL_SHA256',
        EXPECTED_CANONICAL_SHA256,
        case_insensitive=True,
    )
    require_manifest_value(
        manifest_values,
        'ERROR_COUNT',
        0,
        case_insensitive=False,
    )
    require_manifest_value(
        manifest_values,
        'ODB_PRESENT',
        'YES',
        case_insensitive=True,
    )
    require_manifest_value(
        manifest_values,
        'ODB_SIZE',
        EXPECTED_ODB_SIZE,
        case_insensitive=False,
    )

    print(
        'R39_MANIFEST_IDENTITY_GATE='
        'PARSER:LINE_WISE_KEY_VALUE|'
        'RESULT:COMPLETED|JOB_STATUS:COMPLETED|'
        'CANONICAL_SHA256:CASE_NORMALIZED_MATCH|'
        'ERROR_COUNT:0|ODB_PRESENT:YES|'
        'ODB_SIZE:%d|PASS:YES' %
        EXPECTED_ODB_SIZE
    )

    for path in OUTPUT_PATHS:
        remove_output_if_exists(
            path
        )

    print(
        'REV40_PREFLIGHT='
        'ODB_PRESENT:YES|ODB_SIZE:%d|'
        'STA_COMPLETED:YES|MANIFEST_COMPLETED:YES|'
        'ERROR_COUNT:0|CANONICAL_SHA256:MATCH|'
        'OUTPUT_NAMESPACE:CLEAR|PASS:YES' %
        EXPECTED_ODB_SIZE
    )


def open_completed_odb():
    global ODB_OBJECT

    set_context(
        'OPEN_COMPLETED_ODB_READ_ONLY',
        ODB_PATH,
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
            'EXPECTED_STEP_NOT_PRESENT:%s|ACTUAL=%s' % (
                EXPECTED_STEP_NAME,
                text(
                    sorted_keys(
                        ODB_OBJECT.steps
                    )
                ),
            )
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
            'FIELD_FRAME_COUNT_NOT_201:ACTUAL=%d' %
            len(
                step.frames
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
            EXPECTED_TIME_PERIOD
        ) <=
        1.0e-08,
        (
            'FINAL_FRAME_TIME_NOT_5:ACTUAL=%0.16g' %
            float(
                step.frames[
                    -1
                ].frameValue
            )
        ),
    )

    print(
        'ODB_OPEN_GATE='
        'READ_ONLY:YES|STEP:%s|FRAMES:%d|'
        'FINAL_TIME:%0.16g|PASS:YES' % (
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


def history_output_data(
        region,
        variable_name):

    require(
        variable_name in
        sorted_keys(
            region.historyOutputs
        ),
        (
            'HISTORY_VARIABLE_NOT_PRESENT:'
            'REGION=%s|VARIABLE=%s' % (
                region.name,
                variable_name,
            )
        ),
    )

    return tuple(
        (
            float(
                pair[0]
            ),
            float(
                pair[1]
            ),
        )
        for pair in
        region.historyOutputs[
            variable_name
        ].data
    )


def max_abs_history_value(data):
    if not data:
        return 0.0

    return max(
        abs(
            value
        )
        for unused_time, value in data
    )


def identify_rp_history_regions(step):
    set_context(
        'IDENTIFY_RP_HISTORY_REGIONS',
        EXPECTED_STEP_NAME,
    )

    candidates = []

    for key in sorted_keys(
            step.historyRegions):
        region = step.historyRegions[
            key
        ]
        output_names = set(
            region.historyOutputs.keys()
        )

        if (
                'U3' in output_names and
                'RF3' in output_names):
            u3_data = history_output_data(
                region,
                'U3',
            )
            rf3_data = history_output_data(
                region,
                'RF3',
            )
            candidates.append(
                {
                    'key': key,
                    'region': region,
                    'u3': u3_data,
                    'rf3': rf3_data,
                    'max_abs_u3': (
                        max_abs_history_value(
                            u3_data
                        )
                    ),
                    'final_u3': (
                        u3_data[
                            -1
                        ][1]
                        if u3_data
                        else 0.0
                    ),
                    'max_abs_rf3': (
                        max_abs_history_value(
                            rf3_data
                        )
                    ),
                }
            )

    require(
        len(
            candidates
        ) >= 2,
        (
            'RP_HISTORY_CANDIDATE_COUNT_LESS_THAN_2:%d' %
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

    fix_candidate = candidates[
        0
    ]
    load_candidate = candidates[
        -1
    ]

    require(
        load_candidate[
            'max_abs_u3'
        ] >=
        LOAD_FINAL_DISPLACEMENT_MINIMUM,
        (
            'LOAD_RP_DISPLACEMENT_TOO_SMALL:'
            'REGION=%s|MAX_ABS_U3=%0.16g' % (
                load_candidate[
                    'key'
                ],
                load_candidate[
                    'max_abs_u3'
                ],
            )
        ),
    )
    require(
        fix_candidate[
            'max_abs_u3'
        ] <=
        FIX_MAX_DISPLACEMENT_LIMIT,
        (
            'FIX_RP_DISPLACEMENT_TOO_LARGE:'
            'REGION=%s|MAX_ABS_U3=%0.16g' % (
                fix_candidate[
                    'key'
                ],
                fix_candidate[
                    'max_abs_u3'
                ],
            )
        ),
    )
    require(
        load_candidate[
            'key'
        ] !=
        fix_candidate[
            'key'
        ],
        'LOAD_AND_FIX_HISTORY_REGION_IDENTICAL',
    )

    for index, candidate in enumerate(
            candidates,
            1):
        print(
            'RP_HISTORY_CANDIDATE='
            'INDEX:%d|KEY:%s|MAX_ABS_U3:%0.16g|'
            'FINAL_U3:%0.16g|MAX_ABS_RF3:%0.16g' % (
                index,
                candidate[
                    'key'
                ],
                candidate[
                    'max_abs_u3'
                ],
                candidate[
                    'final_u3'
                ],
                candidate[
                    'max_abs_rf3'
                ],
            )
        )

    print(
        'RP_HISTORY_CLASSIFICATION='
        'LOAD_REGION:%s|LOAD_MAX_ABS_U3:%0.16g|'
        'FIX_REGION:%s|FIX_MAX_ABS_U3:%0.16g|'
        'PASS:YES' % (
            load_candidate[
                'key'
            ],
            load_candidate[
                'max_abs_u3'
            ],
            fix_candidate[
                'key'
            ],
            fix_candidate[
                'max_abs_u3'
            ],
        )
    )

    return (
        load_candidate,
        fix_candidate,
    )


def nearest_value(
        data,
        target_time):

    require(
        len(
            data
        ) > 0,
        'NEAREST_VALUE_DATA_EMPTY',
    )

    best = min(
        data,
        key=lambda pair: abs(
            pair[0] -
            target_time
        ),
    )

    require(
        abs(
            best[0] -
            target_time
        ) <=
        TIME_MATCH_TOLERANCE,
        (
            'HISTORY_TIME_NOT_ALIGNED:'
            'TARGET=%0.16g|NEAREST=%0.16g|'
            'DIFF=%0.16g' % (
                target_time,
                best[0],
                abs(
                    best[0] -
                    target_time
                ),
            )
        ),
    )

    return best[1]


def write_load_displacement(
        load_candidate,
        fix_candidate):

    set_context(
        'WRITE_LOAD_DISPLACEMENT',
        LOAD_DISPLACEMENT_CSV,
    )

    load_u3 = load_candidate[
        'u3'
    ]
    load_rf3 = load_candidate[
        'rf3'
    ]
    fix_u3 = fix_candidate[
        'u3'
    ]
    fix_rf3 = fix_candidate[
        'rf3'
    ]

    rows = []

    for time_value, load_rf_value in load_rf3:
        load_u_value = nearest_value(
            load_u3,
            time_value,
        )
        fix_u_value = nearest_value(
            fix_u3,
            time_value,
        )
        fix_rf_value = nearest_value(
            fix_rf3,
            time_value,
        )

        load_force_magnitude = abs(
            load_rf_value
        )
        fix_force_magnitude = abs(
            fix_rf_value
        )
        balanced_force = 0.5 * (
            load_force_magnitude +
            fix_force_magnitude
        )
        equilibrium_residual = abs(
            load_rf_value +
            fix_rf_value
        )
        equilibrium_ratio = (
            equilibrium_residual /
            max(
                load_force_magnitude,
                fix_force_magnitude,
                ZERO_FORCE,
            )
        )

        rows.append(
            {
                'time': time_value,
                'load_u3': load_u_value,
                'load_rf3': load_rf_value,
                'fix_u3': fix_u_value,
                'fix_rf3': fix_rf_value,
                'load_force_magnitude': (
                    load_force_magnitude
                ),
                'fix_force_magnitude': (
                    fix_force_magnitude
                ),
                'balanced_force_magnitude': (
                    balanced_force
                ),
                'equilibrium_residual': (
                    equilibrium_residual
                ),
                'equilibrium_ratio': (
                    equilibrium_ratio
                ),
            }
        )

    require(
        len(
            rows
        ) > 0,
        'LOAD_DISPLACEMENT_ROWS_EMPTY',
    )

    handle = csv_open(
        LOAD_DISPLACEMENT_CSV
    )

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

        for row in rows:
            writer.writerow(
                (
                    '%0.16g' %
                    row[
                        'time'
                    ],
                    '%0.16g' %
                    row[
                        'load_u3'
                    ],
                    '%0.16g' %
                    row[
                        'load_rf3'
                    ],
                    '%0.16g' %
                    row[
                        'fix_u3'
                    ],
                    '%0.16g' %
                    row[
                        'fix_rf3'
                    ],
                    '%0.16g' %
                    row[
                        'load_force_magnitude'
                    ],
                    '%0.16g' %
                    row[
                        'fix_force_magnitude'
                    ],
                    '%0.16g' %
                    row[
                        'balanced_force_magnitude'
                    ],
                    '%0.16g' %
                    row[
                        'equilibrium_residual'
                    ],
                    '%0.16g' %
                    row[
                        'equilibrium_ratio'
                    ],
                )
            )
    finally:
        handle.close()

    peak_load = max(
        rows,
        key=lambda row: row[
            'load_force_magnitude'
        ],
    )
    peak_fix = max(
        rows,
        key=lambda row: row[
            'fix_force_magnitude'
        ],
    )
    peak_balanced = max(
        rows,
        key=lambda row: row[
            'balanced_force_magnitude'
        ],
    )

    print(
        'LOAD_DISPLACEMENT_EXTRACTION='
        'ROWS:%d|CSV:%s|PASS:YES' % (
            len(
                rows
            ),
            LOAD_DISPLACEMENT_CSV,
        )
    )
    print(
        'LOAD_PEAK='
        'TIME:%0.16g|U3:%0.16g|RF3:%0.16g|'
        'ABS_FORCE_N:%0.16g|ABS_FORCE_MN:%0.16g' % (
            peak_load[
                'time'
            ],
            peak_load[
                'load_u3'
            ],
            peak_load[
                'load_rf3'
            ],
            peak_load[
                'load_force_magnitude'
            ],
            peak_load[
                'load_force_magnitude'
            ] /
            1.0e06,
        )
    )
    print(
        'FIX_PEAK='
        'TIME:%0.16g|U3:%0.16g|RF3:%0.16g|'
        'ABS_FORCE_N:%0.16g|ABS_FORCE_MN:%0.16g' % (
            peak_fix[
                'time'
            ],
            peak_fix[
                'fix_u3'
            ],
            peak_fix[
                'fix_rf3'
            ],
            peak_fix[
                'fix_force_magnitude'
            ],
            peak_fix[
                'fix_force_magnitude'
            ] /
            1.0e06,
        )
    )
    print(
        'BALANCED_PEAK='
        'TIME:%0.16g|LOAD_U3:%0.16g|'
        'BALANCED_FORCE_N:%0.16g|'
        'BALANCED_FORCE_MN:%0.16g|'
        'EQUILIBRIUM_RATIO:%0.16g' % (
            peak_balanced[
                'time'
            ],
            peak_balanced[
                'load_u3'
            ],
            peak_balanced[
                'balanced_force_magnitude'
            ],
            peak_balanced[
                'balanced_force_magnitude'
            ] /
            1.0e06,
            peak_balanced[
                'equilibrium_ratio'
            ],
        )
    )

    return {
        'rows': rows,
        'peak_load': peak_load,
        'peak_fix': peak_fix,
        'peak_balanced': peak_balanced,
    }


def identify_global_energy_region(step):
    set_context(
        'IDENTIFY_GLOBAL_ENERGY_REGION',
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
            ENERGY_VARIABLE_CANDIDATES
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
        'GLOBAL_ENERGY_HISTORY_REGION_NOT_FOUND',
    )

    candidates.sort(
        key=lambda item: (
            -len(
                item[2]
            ),
            item[0],
        )
    )

    selected = candidates[
        0
    ]

    print(
        'GLOBAL_ENERGY_REGION='
        'KEY:%s|AVAILABLE:%s|PASS:YES' % (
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


def write_energy_history(
        energy_region_info,
        peak_time):

    set_context(
        'WRITE_ENERGY_HISTORY',
        ENERGY_CSV,
    )

    region = energy_region_info[
        1
    ]
    available = energy_region_info[
        2
    ]

    require(
        len(
            available
        ) > 0,
        'ENERGY_VARIABLES_EMPTY',
    )

    data_map = {}

    for variable_name in available:
        data_map[
            variable_name
        ] = history_output_data(
            region,
            variable_name,
        )

    reference_name = (
        'ALLIE'
        if 'ALLIE' in data_map
        else available[
            0
        ]
    )
    reference = data_map[
        reference_name
    ]

    rows = []

    for time_value, unused_value in reference:
        row = {
            'time': time_value,
        }

        for variable_name in available:
            row[
                variable_name
            ] = nearest_value(
                data_map[
                    variable_name
                ],
                time_value,
            )

        allke = row.get(
            'ALLKE',
            0.0,
        )
        allie = row.get(
            'ALLIE',
            0.0,
        )
        row[
            'ke_ie_ratio'
        ] = (
            abs(
                allke
            ) /
            max(
                abs(
                    allie
                ),
                ZERO_FORCE,
            )
        )
        rows.append(
            row
        )

    handle = csv_open(
        ENERGY_CSV
    )

    try:
        writer = csv.writer(
            handle
        )
        header = (
            'time_s',
        ) + tuple(
            available
        ) + (
            'abs_ALLKE_over_abs_ALLIE',
        )
        writer.writerow(
            header
        )

        for row in rows:
            writer.writerow(
                (
                    '%0.16g' %
                    row[
                        'time'
                    ],
                ) + tuple(
                    '%0.16g' %
                    row[
                        variable_name
                    ]
                    for variable_name in
                    available
                ) + (
                    '%0.16g' %
                    row[
                        'ke_ie_ratio'
                    ],
                )
            )
    finally:
        handle.close()

    eligible = [
        row
        for row in rows
        if (
            row[
                'time'
            ] >=
            EXPECTED_TIME_PERIOD *
            ENERGY_RATIO_TIME_FRACTION_MINIMUM and
            abs(
                row.get(
                    'ALLIE',
                    0.0,
                )
            ) >
            ZERO_FORCE
        )
    ]

    max_ratio_row = (
        max(
            eligible,
            key=lambda row: row[
                'ke_ie_ratio'
            ],
        )
        if eligible
        else None
    )
    final_row = rows[
        -1
    ]
    peak_row = min(
        rows,
        key=lambda row: abs(
            row[
                'time'
            ] -
            peak_time
        ),
    )

    print(
        'ENERGY_EXTRACTION='
        'REGION:%s|ROWS:%d|VARIABLES:%s|CSV:%s|PASS:YES' % (
            energy_region_info[
                0
            ],
            len(
                rows
            ),
            text(
                available
            ),
            ENERGY_CSV,
        )
    )
    print(
        'ENERGY_RATIO_AT_LOAD_PEAK='
        'TIME:%0.16g|ALLKE:%0.16g|ALLIE:%0.16g|'
        'ABS_KE_OVER_ABS_IE:%0.16g' % (
            peak_row[
                'time'
            ],
            peak_row.get(
                'ALLKE',
                0.0,
            ),
            peak_row.get(
                'ALLIE',
                0.0,
            ),
            peak_row[
                'ke_ie_ratio'
            ],
        )
    )
    print(
        'ENERGY_RATIO_FINAL='
        'TIME:%0.16g|ALLKE:%0.16g|ALLIE:%0.16g|'
        'ABS_KE_OVER_ABS_IE:%0.16g|ETOTAL:%0.16g' % (
            final_row[
                'time'
            ],
            final_row.get(
                'ALLKE',
                0.0,
            ),
            final_row.get(
                'ALLIE',
                0.0,
            ),
            final_row[
                'ke_ie_ratio'
            ],
            final_row.get(
                'ETOTAL',
                0.0,
            ),
        )
    )

    if max_ratio_row is not None:
        print(
            'ENERGY_RATIO_MAX_AFTER_1_PERCENT_TIME='
            'TIME:%0.16g|RATIO:%0.16g' % (
                max_ratio_row[
                    'time'
                ],
                max_ratio_row[
                    'ke_ie_ratio'
                ],
            )
        )

    return {
        'rows': rows,
        'available': available,
        'peak_row': peak_row,
        'final_row': final_row,
        'max_ratio_row': max_ratio_row,
    }


def nearest_frame(
        step,
        target_time):

    return min(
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


def scalar_from_field_value(
        value,
        mode):

    if mode == 'SCALAR':
        data = value.data

        if isinstance(
                data,
                (
                    tuple,
                    list,
                )):
            require(
                len(
                    data
                ) == 1,
                (
                    'SCALAR_FIELD_VALUE_HAS_MULTIPLE_COMPONENTS:%s' %
                    text(
                        data
                    )
                ),
            )
            return float(
                data[
                    0
                ]
            )

        return float(
            data
        )

    if mode == 'MISES':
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
                    data) >= 6:
                s11, s22, s33, s12, s13, s23 = (
                    data[
                        :6
                    ]
                )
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

            fail(
                (
                    'MISES_NOT_AVAILABLE_AND_COMPONENT_COUNT_'
                    'LESS_THAN_6:%s' %
                    text(
                        data
                    )
                )
            )

    fail(
        'UNKNOWN_FIELD_SCALAR_MODE:%s' %
        mode
    )


def field_value_location(value):
    instance_name = 'UNAVAILABLE'

    try:
        instance_name = value.instance.name
    except Exception:
        pass

    element_label = (
        value.elementLabel
        if hasattr(
            value,
            'elementLabel'
        )
        else -1
    )
    node_label = (
        value.nodeLabel
        if hasattr(
            value,
            'nodeLabel'
        )
        else -1
    )
    integration_point = (
        value.integrationPoint
        if hasattr(
            value,
            'integrationPoint'
        )
        else -1
    )
    section_point = 'UNAVAILABLE'

    try:
        section_point = (
            value.sectionPoint.description
        )
    except Exception:
        pass

    return {
        'instance': instance_name,
        'element_label': element_label,
        'node_label': node_label,
        'integration_point': (
            integration_point
        ),
        'section_point': (
            section_point
        ),
    }


def extrema_for_subset(
        field,
        instance,
        mode):

    subset = field.getSubset(
        region=instance
    )
    values = subset.values

    if len(
            values
        ) == 0:
        return None

    best_value = None
    best_scalar = None

    for value in values:
        scalar = scalar_from_field_value(
            value,
            mode,
        )

        if (
                best_scalar is None or
                scalar >
                best_scalar):
            best_scalar = scalar
            best_value = value

    location = field_value_location(
        best_value
    )

    result = {
        'value': best_scalar,
    }
    result.update(
        location
    )

    return result


def classify_instances(odb):
    instance_names = sorted_keys(
        odb.rootAssembly.instances
    )

    require(
        UHPC_INSTANCE_EXPECTED in
        instance_names,
        (
            'UHPC_INSTANCE_NOT_PRESENT:%s|ACTUAL=%s' % (
                UHPC_INSTANCE_EXPECTED,
                text(
                    instance_names
                ),
            )
        ),
    )
    require(
        STEEL_SHELL_INSTANCE_EXPECTED in
        instance_names,
        (
            'STEEL_SHELL_INSTANCE_NOT_PRESENT:%s|ACTUAL=%s' % (
                STEEL_SHELL_INSTANCE_EXPECTED,
                text(
                    instance_names
                ),
            )
        ),
    )

    steel_names = tuple(
        name
        for name in instance_names
        if name !=
        UHPC_INSTANCE_EXPECTED
    )

    print(
        'ODB_INSTANCE_CLASSIFICATION='
        'UHPC:%s|STEEL_OR_NON_UHPC_COUNT:%d|'
        'ALL_INSTANCES:%s|PASS:YES' % (
            UHPC_INSTANCE_EXPECTED,
            len(
                steel_names
            ),
            text(
                instance_names
            ),
        )
    )

    return (
        instance_names,
        steel_names,
    )


def write_selected_frame_extrema(
        odb,
        step,
        peak_time):

    set_context(
        'WRITE_SELECTED_FRAME_EXTREMA',
        FIELD_EXTREMA_CSV,
    )

    unused_instance_names, steel_names = (
        classify_instances(
            odb
        )
    )

    peak_index, peak_frame = nearest_frame(
        step,
        peak_time,
    )
    selected = (
        (
            'INITIAL',
            0,
            step.frames[
                0
            ],
        ),
        (
            'LOAD_PEAK_NEAREST',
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

    tasks = (
        (
            'DAMAGEC',
            'SCALAR',
            (
                UHPC_INSTANCE_EXPECTED,
            ),
        ),
        (
            'DAMAGET',
            'SCALAR',
            (
                UHPC_INSTANCE_EXPECTED,
            ),
        ),
        (
            'DAMAGESHR',
            'SCALAR',
            (
                UHPC_INSTANCE_EXPECTED,
            ),
        ),
        (
            'PEEQ',
            'SCALAR',
            steel_names,
        ),
        (
            'S_MISES',
            'MISES',
            steel_names,
        ),
    )

    rows = []
    field_inventory_by_frame = {}

    for frame_label, frame_index, frame in selected:
        field_names = sorted_keys(
            frame.fieldOutputs
        )
        field_inventory_by_frame[
            frame_label
        ] = field_names

        for task_name, mode, target_instances in tasks:
            field_name = (
                'S'
                if task_name ==
                'S_MISES'
                else task_name
            )

            if field_name not in field_names:
                rows.append(
                    {
                        'frame_label': frame_label,
                        'frame_index': frame_index,
                        'frame_time': float(
                            frame.frameValue
                        ),
                        'quantity': task_name,
                        'status': (
                            'FIELD_NOT_AVAILABLE'
                        ),
                        'value': '',
                        'instance': '',
                        'element_label': '',
                        'node_label': '',
                        'integration_point': '',
                        'section_point': '',
                    }
                )
                continue

            field = frame.fieldOutputs[
                field_name
            ]

            for instance_name in target_instances:
                instance = (
                    odb.rootAssembly.instances[
                        instance_name
                    ]
                )

                result = extrema_for_subset(
                    field,
                    instance,
                    mode,
                )

                if result is None:
                    continue

                rows.append(
                    {
                        'frame_label': frame_label,
                        'frame_index': frame_index,
                        'frame_time': float(
                            frame.frameValue
                        ),
                        'quantity': task_name,
                        'status': 'AVAILABLE',
                        'value': result[
                            'value'
                        ],
                        'instance': result[
                            'instance'
                        ],
                        'element_label': result[
                            'element_label'
                        ],
                        'node_label': result[
                            'node_label'
                        ],
                        'integration_point': result[
                            'integration_point'
                        ],
                        'section_point': result[
                            'section_point'
                        ],
                    }
                )

    handle = csv_open(
        FIELD_EXTREMA_CSV
    )

    try:
        writer = csv.writer(
            handle
        )
        writer.writerow(
            (
                'frame_label',
                'frame_index',
                'frame_time_s',
                'quantity',
                'status',
                'maximum_value',
                'instance',
                'element_label',
                'node_label',
                'integration_point',
                'section_point',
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
                        'frame_time'
                    ],
                    row[
                        'quantity'
                    ],
                    row[
                        'status'
                    ],
                    (
                        '%0.16g' %
                        row[
                            'value'
                        ]
                        if row[
                            'value'
                        ] != ''
                        else ''
                    ),
                    row[
                        'instance'
                    ],
                    row[
                        'element_label'
                    ],
                    row[
                        'node_label'
                    ],
                    row[
                        'integration_point'
                    ],
                    row[
                        'section_point'
                    ],
                )
            )
    finally:
        handle.close()

    print(
        'SELECTED_FRAME_FIELD_EXTRACTION='
        'INITIAL_INDEX:0|PEAK_NEAREST_INDEX:%d|'
        'PEAK_NEAREST_TIME:%0.16g|FINAL_INDEX:%d|'
        'FINAL_TIME:%0.16g|ROWS:%d|CSV:%s|PASS:YES' % (
            peak_index,
            float(
                peak_frame.frameValue
            ),
            len(
                step.frames
            ) -
            1,
            float(
                step.frames[
                    -1
                ].frameValue
            ),
            len(
                rows
            ),
            FIELD_EXTREMA_CSV,
        )
    )

    return {
        'rows': rows,
        'field_inventory_by_frame': (
            field_inventory_by_frame
        ),
        'peak_frame_index': peak_index,
        'peak_frame_time': float(
            peak_frame.frameValue
        ),
    }


def availability_from_field_inventory(
        field_inventory_by_frame,
        prefixes):

    names = set()

    for frame_names in (
            field_inventory_by_frame.values()):
        names.update(
            frame_names
        )

    matched = tuple(
        sorted(
            name
            for name in names
            if any(
                name.upper().startswith(
                    prefix
                )
                for prefix in prefixes
            )
        )
    )

    return matched


def dat_matching_lines():
    if not os.path.isfile(
            DAT_PATH):
        return tuple()

    matches = []

    for line_number, line in enumerate(
            read_text(
                DAT_PATH
            ).splitlines(),
            1):
        upper = line.upper()

        if any(
                token in upper
                for token in (
                    'WERE TIED',
                    'WAS TIED',
                    'NOT TIED',
                    '*TIE',
                    'INITIAL OVERCLOSURE',
                    'MAXIMUM OVERCLOSURE',
                )):
            matches.append(
                (
                    line_number,
                    line.strip(),
                )
            )

    return tuple(
        matches
    )


def write_history_inventory(
        step,
        field_result):

    set_context(
        'WRITE_HISTORY_INVENTORY',
        HISTORY_INVENTORY_TXT,
    )

    contact_fields = availability_from_field_inventory(
        field_result[
            'field_inventory_by_frame'
        ],
        CONTACT_FIELD_PREFIXES,
    )
    tie_fields = availability_from_field_inventory(
        field_result[
            'field_inventory_by_frame'
        ],
        TIE_FIELD_PREFIXES,
    )
    dat_matches = dat_matching_lines()

    handle = open(
        HISTORY_INVENTORY_TXT,
        'w',
    )

    try:
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'STEP=%s\n' %
            EXPECTED_STEP_NAME
        )
        handle.write(
            'HISTORY_REGION_COUNT=%d\n' %
            len(
                step.historyRegions
            )
        )

        for region_key in sorted_keys(
                step.historyRegions):
            region = step.historyRegions[
                region_key
            ]
            handle.write(
                'HISTORY_REGION=%s\n' %
                region_key
            )
            handle.write(
                'HISTORY_OUTPUTS=%s\n' %
                text(
                    sorted_keys(
                        region.historyOutputs
                    )
                )
            )

        for frame_label in sorted(
                field_result[
                    'field_inventory_by_frame'
                ].keys()):
            handle.write(
                'FIELD_INVENTORY_%s=%s\n' % (
                    frame_label,
                    text(
                        field_result[
                            'field_inventory_by_frame'
                        ][
                            frame_label
                        ]
                    ),
                )
            )

        handle.write(
            'CONTACT_FIELDS_MATCHED=%s\n' %
            text(
                contact_fields
            )
        )
        handle.write(
            'TIE_FIELDS_MATCHED=%s\n' %
            text(
                tie_fields
            )
        )
        handle.write(
            'FORMAL_DAT_MATCH_COUNT=%d\n' %
            len(
                dat_matches
            )
        )

        for line_number, line in dat_matches:
            handle.write(
                'FORMAL_DAT_MATCH='
                'LINE:%d|TEXT:%s\n' % (
                    line_number,
                    line,
                )
            )
    finally:
        handle.close()

    contact_status = (
        'AVAILABLE'
        if contact_fields
        else 'NOT_AVAILABLE_BY_R39_FIELD_OUTPUT_CONTRACT'
    )
    tie_status = (
        'AVAILABLE'
        if tie_fields
        else 'NOT_AVAILABLE_BY_R39_FIELD_OUTPUT_CONTRACT'
    )

    print(
        'CONTACT_RUNTIME_OUTPUT_AVAILABILITY='
        'STATUS:%s|MATCHED_FIELDS:%s' % (
            contact_status,
            text(
                contact_fields
            ),
        )
    )
    print(
        'TIE_RUNTIME_OUTPUT_AVAILABILITY='
        'STATUS:%s|MATCHED_FIELDS:%s|'
        'FORMAL_DAT_MATCH_LINES:%d' % (
            tie_status,
            text(
                tie_fields
            ),
            len(
                dat_matches
            ),
        )
    )
    print(
        'HISTORY_AND_FIELD_INVENTORY_WRITE='
        'PATH:%s|PASS:YES' %
        HISTORY_INVENTORY_TXT
    )

    return {
        'contact_fields': contact_fields,
        'tie_fields': tie_fields,
        'dat_matches': dat_matches,
        'contact_status': contact_status,
        'tie_status': tie_status,
    }


def maximum_available_row(
        rows,
        frame_label,
        quantity,
        instance_filter=None):

    candidates = [
        row
        for row in rows
        if (
            row[
                'frame_label'
            ] ==
            frame_label and
            row[
                'quantity'
            ] ==
            quantity and
            row[
                'status'
            ] ==
            'AVAILABLE' and
            (
                instance_filter is None or
                row[
                    'instance'
                ] ==
                instance_filter
            )
        )
    ]

    if not candidates:
        return None

    return max(
        candidates,
        key=lambda row: row[
            'value'
        ],
    )


def write_summary(
        load_result,
        energy_result,
        field_result,
        availability_result):

    set_context(
        'WRITE_SUMMARY',
        SUMMARY_TXT,
    )

    peak = load_result[
        'peak_balanced'
    ]
    peak_frame_damagec = maximum_available_row(
        field_result[
            'rows'
        ],
        'LOAD_PEAK_NEAREST',
        'DAMAGEC',
        UHPC_INSTANCE_EXPECTED,
    )
    final_damagec = maximum_available_row(
        field_result[
            'rows'
        ],
        'FINAL',
        'DAMAGEC',
        UHPC_INSTANCE_EXPECTED,
    )
    final_damaget = maximum_available_row(
        field_result[
            'rows'
        ],
        'FINAL',
        'DAMAGET',
        UHPC_INSTANCE_EXPECTED,
    )
    final_peeq = maximum_available_row(
        field_result[
            'rows'
        ],
        'FINAL',
        'PEEQ',
    )
    final_mises = maximum_available_row(
        field_result[
            'rows'
        ],
        'FINAL',
        'S_MISES',
    )

    handle = open(
        SUMMARY_TXT,
        'w',
    )

    try:
        handle.write(
            'UCFT_V3R2_R39_POSTPROCESS_REV40R1_SUMMARY\n'
        )
        handle.write(
            'FORMAL_JOB_STATUS=COMPLETED\n'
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
            EXPECTED_TIME_PERIOD
        )
        handle.write(
            'LOAD_REGION=%s\n' %
            load_result[
                'load_region_key'
            ]
        )
        handle.write(
            'FIX_REGION=%s\n' %
            load_result[
                'fix_region_key'
            ]
        )
        handle.write(
            'LOAD_PEAK_ABS_FORCE_N=%0.16g\n' %
            load_result[
                'peak_load'
            ][
                'load_force_magnitude'
            ]
        )
        handle.write(
            'LOAD_PEAK_ABS_FORCE_MN=%0.16g\n' % (
                load_result[
                    'peak_load'
                ][
                    'load_force_magnitude'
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
            'BALANCED_PEAK_ABS_FORCE_N=%0.16g\n' %
            peak[
                'balanced_force_magnitude'
            ]
        )
        handle.write(
            'BALANCED_PEAK_ABS_FORCE_MN=%0.16g\n' % (
                peak[
                    'balanced_force_magnitude'
                ] /
                1.0e06
            )
        )
        handle.write(
            'BALANCED_PEAK_TIME=%0.16g\n' %
            peak[
                'time'
            ]
        )
        handle.write(
            'BALANCED_PEAK_LOAD_U3=%0.16g\n' %
            peak[
                'load_u3'
            ]
        )
        handle.write(
            'BALANCED_PEAK_EQUILIBRIUM_RATIO=%0.16g\n' %
            peak[
                'equilibrium_ratio'
            ]
        )
        handle.write(
            'KE_IE_RATIO_AT_PEAK=%0.16g\n' %
            energy_result[
                'peak_row'
            ][
                'ke_ie_ratio'
            ]
        )
        handle.write(
            'KE_IE_RATIO_FINAL=%0.16g\n' %
            energy_result[
                'final_row'
            ][
                'ke_ie_ratio'
            ]
        )
        handle.write(
            'ETOTAL_FINAL=%0.16g\n' %
            energy_result[
                'final_row'
            ].get(
                'ETOTAL',
                0.0,
            )
        )

        def write_optional(
                key,
                row):
            if row is None:
                handle.write(
                    '%s=NOT_AVAILABLE\n' %
                    key
                )
            else:
                handle.write(
                    '%s=%0.16g|INSTANCE=%s|'
                    'ELEMENT=%s|IP=%s|SECTION_POINT=%s\n' % (
                        key,
                        row[
                            'value'
                        ],
                        row[
                            'instance'
                        ],
                        row[
                            'element_label'
                        ],
                        row[
                            'integration_point'
                        ],
                        row[
                            'section_point'
                        ],
                    )
                )

        write_optional(
            'UHPC_DAMAGEC_MAX_AT_LOAD_PEAK_FRAME',
            peak_frame_damagec,
        )
        write_optional(
            'UHPC_DAMAGEC_MAX_FINAL',
            final_damagec,
        )
        write_optional(
            'UHPC_DAMAGET_MAX_FINAL',
            final_damaget,
        )
        write_optional(
            'STEEL_PEEQ_MAX_FINAL',
            final_peeq,
        )
        write_optional(
            'STEEL_MISES_MAX_FINAL_MPA',
            final_mises,
        )

        handle.write(
            'CONTACT_RUNTIME_OUTPUT_STATUS=%s\n' %
            availability_result[
                'contact_status'
            ]
        )
        handle.write(
            'CONTACT_RUNTIME_OUTPUT_FIELDS=%s\n' %
            text(
                availability_result[
                    'contact_fields'
                ]
            )
        )
        handle.write(
            'TIE_RUNTIME_OUTPUT_STATUS=%s\n' %
            availability_result[
                'tie_status'
            ]
        )
        handle.write(
            'TIE_RUNTIME_OUTPUT_FIELDS=%s\n' %
            text(
                availability_result[
                    'tie_fields'
                ]
            )
        )
        handle.write(
            'FORMAL_DAT_TIE_CONTACT_MATCH_LINES=%d\n' %
            len(
                availability_result[
                    'dat_matches'
                ]
            )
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
        'REV40_SUMMARY_WRITE='
        'PATH:%s|PASS:YES' %
        SUMMARY_TXT
    )


def write_evidence_manifest():
    set_context(
        'WRITE_EVIDENCE_MANIFEST',
        EVIDENCE_MANIFEST,
    )

    generated = (
        LOAD_DISPLACEMENT_CSV,
        ENERGY_CSV,
        FIELD_EXTREMA_CSV,
        HISTORY_INVENTORY_TXT,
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
            'SOURCE_JOB=%s\n' %
            JOB_NAME
        )
        handle.write(
            'SOURCE_ODB=%s\n' %
            ODB_PATH
        )
        handle.write(
            'SOURCE_ODB_SIZE=%d\n' %
            EXPECTED_ODB_SIZE
        )
        handle.write(
            'SOURCE_ODB_SHA256=NOT_COMPUTED_LARGE_FILE_POLICY\n'
        )
        handle.write(
            'SOURCE_CANONICAL_SHA256=%s\n' %
            EXPECTED_CANONICAL_SHA256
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

        for path in generated:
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
        'REV40_EVIDENCE_MANIFEST_WRITE='
        'PATH:%s|PASS:YES' %
        EVIDENCE_MANIFEST
    )


def print_header():
    print(
        'UCFT_V3R2_R39_ODB_READ_ONLY_INTEGRATED_'
        'POSTPROCESS_REV40R1_BEGIN'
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
        'SOURCE_JOB_NAME=%s' %
        JOB_NAME
    )
    print(
        'ODB_PATH=%s' %
        ODB_PATH
    )
    print(
        'ODB_READ_ONLY=YES'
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
        'DATA_CHECK_AUTHORIZED=NO'
    )
    print(
        'FORMAL_SOLVE_AUTHORIZED=NO'
    )
    print(
        'ODB_WRITE_AUTHORIZED=NO'
    )
    print(
        'SMALL_REPORT_FILE_WRITE_AUTHORIZED=YES'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )


def main():
    global ODB_OBJECT

    print_header()
    script_pass = False

    try:
        preflight()
        step = open_completed_odb()
        load_candidate, fix_candidate = (
            identify_rp_history_regions(
                step
            )
        )
        load_result = write_load_displacement(
            load_candidate,
            fix_candidate,
        )
        load_result[
            'load_region_key'
        ] = load_candidate[
            'key'
        ]
        load_result[
            'fix_region_key'
        ] = fix_candidate[
            'key'
        ]

        energy_region = (
            identify_global_energy_region(
                step
            )
        )
        energy_result = write_energy_history(
            energy_region,
            load_result[
                'peak_balanced'
            ][
                'time'
            ],
        )
        field_result = (
            write_selected_frame_extrema(
                ODB_OBJECT,
                step,
                load_result[
                    'peak_balanced'
                ][
                    'time'
                ],
            )
        )
        availability_result = (
            write_history_inventory(
                step,
                field_result,
            )
        )
        write_summary(
            load_result,
            energy_result,
            field_result,
            availability_result,
        )

        ODB_OBJECT.close()
        ODB_OBJECT = None

        write_evidence_manifest()
        script_pass = True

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

    if script_pass:
        print(
            'UCFT_V3R2_R39_ODB_POSTPROCESS_REV40R1=PASS'
        )
        print(
            'LOAD_DISPLACEMENT_CSV=%s' %
            LOAD_DISPLACEMENT_CSV
        )
        print(
            'ENERGY_CSV=%s' %
            ENERGY_CSV
        )
        print(
            'FIELD_EXTREMA_CSV=%s' %
            FIELD_EXTREMA_CSV
        )
        print(
            'HISTORY_INVENTORY_TXT=%s' %
            HISTORY_INVENTORY_TXT
        )
        print(
            'SUMMARY_TXT=%s' %
            SUMMARY_TXT
        )
        print(
            'EVIDENCE_MANIFEST=%s' %
            EVIDENCE_MANIFEST
        )
        print(
            'NEXT_STEP=REVIEW_REV40_NUMERICAL_RESULTS_AND_'
            'DECIDE_SOURCE_EQUIVALENCE_AND_MECHANISM_PASS'
        )
    else:
        print(
            'UCFT_V3R2_R39_ODB_POSTPROCESS_REV40R1=FAILED_SAFE'
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_FAILED_READ_OR_'
            'OUTPUT_CLASSIFICATION_STAGE'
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

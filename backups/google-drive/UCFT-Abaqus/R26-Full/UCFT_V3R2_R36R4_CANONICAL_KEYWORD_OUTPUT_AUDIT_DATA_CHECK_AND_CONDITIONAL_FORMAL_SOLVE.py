# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
import hashlib
import math
import os
import traceback


SCRIPT_NAME = (
    'UCFT_V3R2_R36R4_CANONICAL_KEYWORD_OUTPUT_AUDIT_'
    'DATA_CHECK_AND_CONDITIONAL_FORMAL_SOLVE.py'
)
SCRIPT_REVISION = 364
SCRIPT_BUILD_MARKER = (
    'UCFT_V3R2_CANONICAL_OUTPUT_KEYWORD_AUTHORITY_'
    'SHORT_JOB_NAMES_R36R4_DATACHECK_FORMAL_CONTINUATION'
)

TARGET_MODEL_NAME = (
    'UCFT_PARAMETRIC_FULL_MECHANISM_DEMO_V3R2'
)
SOURCE_NATIVE_MODEL_NAME = (
    'Buckle-Test-T120-0707'
)
SOURCE_ANALYSIS_MODEL_NAME = (
    'UCFT_T120_GS_EXPLICIT'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)
SCRATCH_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test\new temp'
)

SOURCE_STEEL_MATERIAL_NAME = 'Q355'
SOURCE_UHPC_MATERIAL_NAME = 'UC141'
TARGET_STEEL_MATERIAL_NAME = 'Q355'
TARGET_UHPC_MATERIAL_NAME = (
    'UHPC_PARAMETER_TEST'
)

TEMP_STEEL_MATERIAL_NAME = (
    'UCFT_R36R1_Q355_SOURCE_TEMP'
)
TEMP_UHPC_MATERIAL_NAME = (
    'UCFT_R36R1_UC141_SOURCE_TEMP'
)

EXPECTED_PART_NAMES = (
    'GS_SHELL_PART_V23',
    'Part-25',
    'Part-27',
    'c-c',
    'c-s-shell',
)
EXPECTED_PART_COUNT = 5
EXPECTED_INSTANCE_COUNT = 28
EXPECTED_INTERACTION_COUNT = 16
EXPECTED_PROPERTY_COUNT = 2
EXPECTED_CONSTRAINT_COUNT = 69
EXPECTED_REFERENCE_POINT_COUNT = 26
EXPECTED_ASSEMBLY_SET_COUNT = 26
EXPECTED_BC_COUNT = 27
EXPECTED_STEP_COUNT = 2
EXPECTED_LOAD_COUNT = 0

EXPECTED_Q355_PLASTIC_ROWS = 4
EXPECTED_UC141_COMPRESSION_HARDENING_ROWS = 30
EXPECTED_UC141_TENSION_STIFFENING_ROWS = 23
EXPECTED_UC141_COMPRESSION_DAMAGE_ROWS = 30
EXPECTED_UC141_TENSION_DAMAGE_ROWS = 23

EXPECTED_Q355_DENSITY = 7.85e-09
EXPECTED_UC141_DENSITY = 2.5e-09
EXPECTED_Q355_ELASTIC = (
    206000.0,
    0.3,
)
EXPECTED_UC141_ELASTIC = (
    43400.0,
    0.3,
)
EXPECTED_CDP_TABLE = (
    36.0,
    0.1,
    1.16,
    0.6667,
    1.0e-05,
)

SOURCE_SERIALIZATION_REL_TOL = 1.0e-05
SOURCE_SERIALIZATION_ABS_TOL = 1.0e-08
TARGET_COPY_REL_TOL = 1.0e-12
TARGET_COPY_ABS_TOL = 1.0e-14

FIELD_OUTPUT_VARIABLES = (
    'CF',
    'RF',
    'U',
    'DAMAGEC',
    'DAMAGESHR',
    'DAMAGET',
    'E',
    'LE',
    'NFORC',
    'PE',
    'PEEQ',
    'PEMAG',
    'S',
    'SF',
)
FIELD_OUTPUT_INTERVALS = 200
HISTORY_OUTPUT_TIME_INTERVAL = 0.01

PHYSICAL_CANONICAL_JOB_NAME = (
    'UCFT_V3R2_R36R4_EXPORT'
)
PHYSICAL_CANONICAL_BASENAME = (
    PHYSICAL_CANONICAL_JOB_NAME
)
PHYSICAL_CANONICAL_INPUT_PATH = os.path.join(
    WORKING_DIRECTORY,
    PHYSICAL_CANONICAL_JOB_NAME + '.inp',
)
PHYSICAL_CANONICAL_SIDECAR_PATH = os.path.join(
    WORKING_DIRECTORY,
    PHYSICAL_CANONICAL_JOB_NAME + '.sha256.txt',
)

DATA_CHECK_JOB_NAME = (
    'UCFT_V3R2_R36R4_DC'
)
DATA_CHECK_MANIFEST_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME +
    '.evidence.sha256.txt',
)

FORMAL_JOB_NAME = (
    'UCFT_V3R2_R36R4_FORMAL'
)
FORMAL_MANIFEST_PATH = os.path.join(
    WORKING_DIRECTORY,
    FORMAL_JOB_NAME +
    '.evidence.sha256.txt',
)

ABAQUS_JOB_NAME_SAFE_MAX_LENGTH = 40

FORMAL_NUM_CPUS = 30
FORMAL_NUM_DOMAINS = 30

DIAGNOSTIC_EXTENSIONS = (
    '.com',
    '.dat',
    '.log',
    '.msg',
    '.prt',
    '.sta',
)

JOB_FILE_EXTENSIONS = (
    '.023',
    '.abq',
    '.cid',
    '.com',
    '.dat',
    '.inp',
    '.ipm',
    '.lck',
    '.log',
    '.mdl',
    '.msg',
    '.odb',
    '.pac',
    '.par',
    '.pes',
    '.pmg',
    '.prt',
    '.res',
    '.sim',
    '.sta',
    '.stt',
)

ERROR_MARKERS = (
    '***ERROR',
    'ABAQUS ERROR',
    'EXITED WITH AN ERROR',
    'EXITED WITH ERRORS',
    'ERRORS ENCOUNTERED',
    'ABORTED DUE TO ERRORS',
    'PACKAGER ABORTED',
    'INPUT FILE PROCESSOR ABORTED',
    'TERMINATED DUE TO ERRORS',
    'ANALYSIS HAS BEEN TERMINATED',
    'A FATAL ERROR',
    '***FATAL',
)

OLD_EMBEDDED_FAILURE_MARKERS = (
    'ERRNODEEMBEDDEDNODE',
    (
        'NODES ON AN EMBEDDED ELEMENT '
        'DO NOT LIE IN ANY HOST ELEMENT'
    ),
)

BLOCKING_CONSTRAINT_MARKERS = (
    'WARNNODECNSINTERSECTKINC',
    (
        'NODES OF ONE OR MORE EMBEDDED ELEMENTS '
        'ARE PARTICIPATING IN TIE CONSTRAINT'
    ),
    (
        'ONE OR MORE SLAVE NODES ASSOCIATED WITH '
        'THE SURFACE PAIR WILL NOT BE TIED'
    ),
    (
        'ONE OR MORE SECONDARY NODES ASSOCIATED WITH '
        'THE SURFACE PAIR WILL NOT BE TIED'
    ),
)

MODEL_MODIFICATION_AUTHORIZED = (
    'MATERIAL_AND_OUTPUT_ONLY'
)
CANONICAL_WRITEINPUT_AUTHORIZED = True
DATA_CHECK_AUTHORIZED = True
FORMAL_SOLVE_AUTHORIZED = (
    'ONLY_IF_R36_DATA_CHECK_GATE_PASS'
)
MDB_SAVE_AUTHORIZED = False

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'

PRE_MODEL_COUNTS = None
POST_MODEL_COUNTS = None
PRE_PART_NAMES = None
PRE_INSTANCE_NAMES = None
PRE_INTERACTION_NAMES = None
PRE_CONSTRAINT_NAMES = None
PRE_BC_NAMES = None
PRE_STEP_NAMES = None

STEEL_SECTION_NAMES = tuple()
UHPC_SECTION_NAMES = tuple()

PHYSICAL_INPUT_SIZE = -1
PHYSICAL_INPUT_LINES = -1
PHYSICAL_INPUT_SHA256 = 'UNAVAILABLE'

DATA_CHECK_STATUS = 'UNAVAILABLE'
DATA_CHECK_ERROR_COUNT = -1
DATA_CHECK_OLD_EMBEDDED_COUNT = -1
DATA_CHECK_BLOCKING_CONSTRAINT_COUNT = -1
DATA_CHECK_PASS = False

FORMAL_JOB_STATUS = 'NOT_CREATED'
FORMAL_JOB_CREATED = False
FORMAL_JOB_SUBMITTED = False
FORMAL_WAIT_RETURNED = False
FORMAL_COMPLETED = False


class IntegratedPhysicalBuildError(Exception):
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
    raise IntegratedPhysicalBuildError(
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


def normalized_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(
                path
            )
        )
    )


def sorted_keys(repository):
    keys = list(
        repository.keys()
    )
    keys.sort()

    return tuple(
        keys
    )


def validate_repository_object_name(
        name,
        label):

    require(
        isinstance(
            name,
            str
        ),
        (
            'REPOSITORY_OBJECT_NAME_NOT_STRING:'
            'LABEL=%s|TYPE=%s' % (
                label,
                type(
                    name
                ).__name__,
            )
        ),
    )
    require(
        len(
            name
        ) > 0 and
        len(
            name
        ) <= 80,
        (
            'REPOSITORY_OBJECT_NAME_LENGTH_INVALID:'
            'LABEL=%s|NAME=%s|LENGTH=%d' % (
                label,
                name,
                len(
                    name
                ),
            )
        ),
    )
    require(
        name[0].isalpha(),
        (
            'REPOSITORY_OBJECT_NAME_MUST_START_'
            'WITH_LETTER:LABEL=%s|NAME=%s' % (
                label,
                name,
            )
        ),
    )

    allowed = (
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        'abcdefghijklmnopqrstuvwxyz'
        '0123456789_-'
    )
    invalid = [
        character
        for character in name
        if character not in allowed
    ]

    require(
        len(
            invalid
        ) == 0,
        (
            'REPOSITORY_OBJECT_NAME_CONTAINS_'
            'INVALID_CHARACTER:LABEL=%s|NAME=%s|'
            'INVALID=%s' % (
                label,
                name,
                text(
                    invalid
                ),
            )
        ),
    )

    print(
        'REPOSITORY_OBJECT_NAME_GATE='
        'LABEL:%s|NAME:%s|STARTS_WITH_LETTER:YES|'
        'LENGTH:%d|CHARACTERS:PASS|PASS:YES' % (
            label,
            name,
            len(
                name
            ),
        )
    )


def validate_abaqus_job_name(
        name,
        label):

    validate_repository_object_name(
        name,
        label,
    )
    require(
        len(
            name
        ) <=
        ABAQUS_JOB_NAME_SAFE_MAX_LENGTH,
        (
            'ABAQUS_JOB_NAME_TOO_LONG:'
            'LABEL=%s|NAME=%s|LENGTH=%d|SAFE_MAX=%d' % (
                label,
                name,
                len(
                    name
                ),
                ABAQUS_JOB_NAME_SAFE_MAX_LENGTH,
            )
        ),
    )

    print(
        'ABAQUS_JOB_NAME_GATE='
        'LABEL:%s|NAME:%s|LENGTH:%d|SAFE_MAX:%d|'
        'PASS:YES' % (
            label,
            name,
            len(
                name
            ),
            ABAQUS_JOB_NAME_SAFE_MAX_LENGTH,
        )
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


def line_count(path):
    count = 0
    handle = open(
        path,
        'rb',
    )

    try:
        for unused_line in handle:
            count += 1
    finally:
        handle.close()

    return count


def read_text_lines(path):
    handle = open(
        path,
        'r',
    )

    try:
        return tuple(
            handle.readlines()
        )
    finally:
        handle.close()


def close_value(
        first,
        second,
        rel_tol,
        abs_tol):

    first = float(
        first
    )
    second = float(
        second
    )

    difference = abs(
        first -
        second
    )
    scale = max(
        abs(
            first
        ),
        abs(
            second
        ),
        1.0,
    )

    return difference <= max(
        abs_tol,
        rel_tol *
        scale,
    )


def table_tuple(option_object):
    require(
        hasattr(
            option_object,
            'table'
        ),
        (
            'OPTION_TABLE_NOT_AVAILABLE:TYPE=%s' %
            type(
                option_object
            ).__name__
        ),
    )

    return tuple(
        tuple(
            float(value)
            for value in row
        )
        for row in option_object.table
    )


def material_option(
        material,
        option_name):

    if hasattr(
            material,
            option_name):
        return getattr(
            material,
            option_name
        )

    if hasattr(
            material,
            'concreteDamagedPlasticity'):
        cdp = (
            material.
            concreteDamagedPlasticity
        )

        if hasattr(
                cdp,
                option_name):
            return getattr(
                cdp,
                option_name
            )

    fail(
        (
            'MATERIAL_OPTION_NOT_AVAILABLE:'
            'MATERIAL=%s|OPTION=%s' % (
                material.name,
                option_name,
            )
        )
    )


def optional_material_option(
        material,
        option_name):

    try:
        return material_option(
            material,
            option_name,
        )
    except Exception:
        return None


def compare_tables(
        label,
        first_table,
        second_table,
        rel_tol,
        abs_tol):

    require(
        len(
            first_table
        ) ==
        len(
            second_table
        ),
        (
            'TABLE_ROW_COUNT_MISMATCH:%s:'
            'FIRST=%d|SECOND=%d' % (
                label,
                len(
                    first_table
                ),
                len(
                    second_table
                ),
            )
        ),
    )

    max_abs = 0.0
    max_rel = 0.0

    for row_index in range(
            len(
                first_table
            )):
        first_row = first_table[
            row_index
        ]
        second_row = second_table[
            row_index
        ]

        require(
            len(
                first_row
            ) ==
            len(
                second_row
            ),
            (
                'TABLE_COLUMN_COUNT_MISMATCH:%s:'
                'ROW=%d|FIRST=%d|SECOND=%d' % (
                    label,
                    row_index,
                    len(
                        first_row
                    ),
                    len(
                        second_row
                    ),
                )
            ),
        )

        for column_index in range(
                len(
                    first_row
                )):
            first_value = float(
                first_row[
                    column_index
                ]
            )
            second_value = float(
                second_row[
                    column_index
                ]
            )
            absolute = abs(
                first_value -
                second_value
            )
            denominator = max(
                abs(
                    first_value
                ),
                abs(
                    second_value
                ),
                1.0e-30,
            )
            relative = (
                absolute /
                denominator
            )

            max_abs = max(
                max_abs,
                absolute,
            )
            max_rel = max(
                max_rel,
                relative,
            )

            require(
                close_value(
                    first_value,
                    second_value,
                    rel_tol,
                    abs_tol,
                ),
                (
                    'TABLE_VALUE_MISMATCH:%s:'
                    'ROW=%d|COLUMN=%d|'
                    'FIRST=%0.16g|SECOND=%0.16g|'
                    'ABS=%0.16g|REL=%0.16g' % (
                        label,
                        row_index,
                        column_index,
                        first_value,
                        second_value,
                        absolute,
                        relative,
                    )
                ),
            )

    print(
        'TABLE_COMPARE='
        'LABEL:%s|ROWS:%d|MAX_ABS:%0.16g|'
        'MAX_REL:%0.16g|REL_TOL:%g|'
        'ABS_TOL:%g|PASS:YES' % (
            label,
            len(
                first_table
            ),
            max_abs,
            max_rel,
            rel_tol,
            abs_tol,
        )
    )


def material_signature(
        material,
        material_kind):

    signature = {
        'density': table_tuple(
            material_option(
                material,
                'density',
            )
        ),
        'elastic': table_tuple(
            material_option(
                material,
                'elastic',
            )
        ),
    }

    if material_kind == 'STEEL':
        signature[
            'plastic'
        ] = table_tuple(
            material_option(
                material,
                'plastic',
            )
        )
    elif material_kind == 'UHPC':
        signature[
            'cdp'
        ] = table_tuple(
            material_option(
                material,
                'concreteDamagedPlasticity',
            )
        )
        signature[
            'compression_hardening'
        ] = table_tuple(
            material_option(
                material,
                'concreteCompressionHardening',
            )
        )
        signature[
            'tension_stiffening'
        ] = table_tuple(
            material_option(
                material,
                'concreteTensionStiffening',
            )
        )
        signature[
            'compression_damage'
        ] = table_tuple(
            material_option(
                material,
                'concreteCompressionDamage',
            )
        )
        signature[
            'tension_damage'
        ] = table_tuple(
            material_option(
                material,
                'concreteTensionDamage',
            )
        )
    else:
        fail(
            'UNKNOWN_MATERIAL_KIND:%s' %
            material_kind
        )

    return signature


def validate_source_material_shape(
        material,
        material_kind,
        signature):

    require(
        len(
            signature[
                'density'
            ]
        ) == 1,
        (
            'SOURCE_DENSITY_ROW_COUNT_NOT_1:%s' %
            material.name
        ),
    )
    require(
        len(
            signature[
                'elastic'
            ]
        ) == 1,
        (
            'SOURCE_ELASTIC_ROW_COUNT_NOT_1:%s' %
            material.name
        ),
    )

    if material_kind == 'STEEL':
        require(
            len(
                signature[
                    'plastic'
                ]
            ) ==
            EXPECTED_Q355_PLASTIC_ROWS,
            (
                'SOURCE_Q355_PLASTIC_ROW_COUNT_'
                'MISMATCH:ACTUAL=%d' %
                len(
                    signature[
                        'plastic'
                    ]
                )
            ),
        )
        require(
            close_value(
                signature[
                    'density'
                ][0][0],
                EXPECTED_Q355_DENSITY,
                0.0,
                1.0e-18,
            ),
            'SOURCE_Q355_DENSITY_MISMATCH',
        )
        compare_tables(
            'Q355_EXPECTED_ELASTIC',
            signature[
                'elastic'
            ],
            (
                EXPECTED_Q355_ELASTIC,
            ),
            0.0,
            1.0e-12,
        )
    else:
        require(
            len(
                signature[
                    'compression_hardening'
                ]
            ) ==
            EXPECTED_UC141_COMPRESSION_HARDENING_ROWS,
            (
                'SOURCE_UC141_COMPRESSION_HARDENING_'
                'ROW_COUNT_MISMATCH:ACTUAL=%d' %
                len(
                    signature[
                        'compression_hardening'
                    ]
                )
            ),
        )
        require(
            len(
                signature[
                    'tension_stiffening'
                ]
            ) ==
            EXPECTED_UC141_TENSION_STIFFENING_ROWS,
            (
                'SOURCE_UC141_TENSION_STIFFENING_'
                'ROW_COUNT_MISMATCH:ACTUAL=%d' %
                len(
                    signature[
                        'tension_stiffening'
                    ]
                )
            ),
        )
        require(
            len(
                signature[
                    'compression_damage'
                ]
            ) ==
            EXPECTED_UC141_COMPRESSION_DAMAGE_ROWS,
            (
                'SOURCE_UC141_COMPRESSION_DAMAGE_'
                'ROW_COUNT_MISMATCH:ACTUAL=%d' %
                len(
                    signature[
                        'compression_damage'
                    ]
                )
            ),
        )
        require(
            len(
                signature[
                    'tension_damage'
                ]
            ) ==
            EXPECTED_UC141_TENSION_DAMAGE_ROWS,
            (
                'SOURCE_UC141_TENSION_DAMAGE_'
                'ROW_COUNT_MISMATCH:ACTUAL=%d' %
                len(
                    signature[
                        'tension_damage'
                    ]
                )
            ),
        )
        require(
            close_value(
                signature[
                    'density'
                ][0][0],
                EXPECTED_UC141_DENSITY,
                0.0,
                1.0e-18,
            ),
            'SOURCE_UC141_DENSITY_MISMATCH',
        )
        compare_tables(
            'UC141_EXPECTED_ELASTIC',
            signature[
                'elastic'
            ],
            (
                EXPECTED_UC141_ELASTIC,
            ),
            0.0,
            1.0e-12,
        )
        compare_tables(
            'UC141_EXPECTED_CDP',
            signature[
                'cdp'
            ],
            (
                EXPECTED_CDP_TABLE,
            ),
            0.0,
            1.0e-12,
        )


def audit_source_materials():
    set_context(
        'AUDIT_SOURCE_MATERIALS',
        'T120_NATIVE_AND_ANALYSIS',
    )

    require(
        SOURCE_NATIVE_MODEL_NAME in
        sorted_keys(
            mdb.models
        ),
        (
            'SOURCE_NATIVE_MODEL_NOT_PRESENT:%s' %
            SOURCE_NATIVE_MODEL_NAME
        ),
    )
    require(
        SOURCE_ANALYSIS_MODEL_NAME in
        sorted_keys(
            mdb.models
        ),
        (
            'SOURCE_ANALYSIS_MODEL_NOT_PRESENT:%s' %
            SOURCE_ANALYSIS_MODEL_NAME
        ),
    )

    native = mdb.models[
        SOURCE_NATIVE_MODEL_NAME
    ]
    analysis = mdb.models[
        SOURCE_ANALYSIS_MODEL_NAME
    ]

    for model in (
            native,
            analysis):
        for material_name in (
                SOURCE_STEEL_MATERIAL_NAME,
                SOURCE_UHPC_MATERIAL_NAME):
            require(
                material_name in
                sorted_keys(
                    model.materials
                ),
                (
                    'SOURCE_MATERIAL_NOT_PRESENT:'
                    'MODEL=%s|MATERIAL=%s' % (
                        model.name,
                        material_name,
                    )
                ),
            )

    native_steel = material_signature(
        native.materials[
            SOURCE_STEEL_MATERIAL_NAME
        ],
        'STEEL',
    )
    analysis_steel = material_signature(
        analysis.materials[
            SOURCE_STEEL_MATERIAL_NAME
        ],
        'STEEL',
    )
    native_uhpc = material_signature(
        native.materials[
            SOURCE_UHPC_MATERIAL_NAME
        ],
        'UHPC',
    )
    analysis_uhpc = material_signature(
        analysis.materials[
            SOURCE_UHPC_MATERIAL_NAME
        ],
        'UHPC',
    )

    validate_source_material_shape(
        native.materials[
            SOURCE_STEEL_MATERIAL_NAME
        ],
        'STEEL',
        native_steel,
    )
    validate_source_material_shape(
        analysis.materials[
            SOURCE_STEEL_MATERIAL_NAME
        ],
        'STEEL',
        analysis_steel,
    )
    validate_source_material_shape(
        native.materials[
            SOURCE_UHPC_MATERIAL_NAME
        ],
        'UHPC',
        native_uhpc,
    )
    validate_source_material_shape(
        analysis.materials[
            SOURCE_UHPC_MATERIAL_NAME
        ],
        'UHPC',
        analysis_uhpc,
    )

    for key in (
            'density',
            'elastic',
            'plastic'):
        compare_tables(
            'NATIVE_ANALYSIS_Q355_%s' %
            key.upper(),
            native_steel[
                key
            ],
            analysis_steel[
                key
            ],
            SOURCE_SERIALIZATION_REL_TOL,
            SOURCE_SERIALIZATION_ABS_TOL,
        )

    for key in (
            'density',
            'elastic',
            'cdp',
            'compression_hardening',
            'tension_stiffening',
            'compression_damage',
            'tension_damage'):
        compare_tables(
            'NATIVE_ANALYSIS_UC141_%s' %
            key.upper(),
            native_uhpc[
                key
            ],
            analysis_uhpc[
                key
            ],
            SOURCE_SERIALIZATION_REL_TOL,
            SOURCE_SERIALIZATION_ABS_TOL,
        )

    print(
        'SOURCE_MATERIAL_DUAL_CHANNEL_AUDIT='
        'Q355:DENSITY_ELASTIC_PLASTIC4|'
        'UC141:DENSITY_ELASTIC_CDP_30_23_30_23|'
        'NATIVE_ANALYSIS_SERIALIZATION_TOLERANCE_MATCH:YES|'
        'COPY_AUTHORITY:T120_NATIVE|PASS:YES'
    )

    return {
        'native_steel': native_steel,
        'native_uhpc': native_uhpc,
    }


def model_counts(model):
    return {
        'parts': len(
            model.parts
        ),
        'instances': len(
            model.rootAssembly.instances
        ),
        'interactions': len(
            model.interactions
        ),
        'properties': len(
            model.interactionProperties
        ),
        'constraints': len(
            model.constraints
        ),
        'reference_points': len(
            model.rootAssembly.referencePoints
        ),
        'assembly_sets': len(
            model.rootAssembly.sets
        ),
        'bcs': len(
            model.boundaryConditions
        ),
        'steps': len(
            model.steps
        ),
        'loads': len(
            model.loads
        ),
    }


def audit_target_architecture_before():
    global PRE_MODEL_COUNTS
    global PRE_PART_NAMES
    global PRE_INSTANCE_NAMES
    global PRE_INTERACTION_NAMES
    global PRE_CONSTRAINT_NAMES
    global PRE_BC_NAMES
    global PRE_STEP_NAMES

    set_context(
        'AUDIT_TARGET_ARCHITECTURE_BEFORE',
        TARGET_MODEL_NAME,
    )

    require(
        TARGET_MODEL_NAME in
        sorted_keys(
            mdb.models
        ),
        (
            'TARGET_MODEL_NOT_PRESENT:%s' %
            TARGET_MODEL_NAME
        ),
    )

    model = mdb.models[
        TARGET_MODEL_NAME
    ]

    actual_part_names = set(
        model.parts.keys()
    )
    expected_part_names = set(
        EXPECTED_PART_NAMES
    )

    require(
        actual_part_names ==
        expected_part_names,
        (
            'TARGET_PART_NAMES_NOT_EXACT:'
            'EXPECTED=%s|ACTUAL=%s' % (
                text(
                    sorted(
                        expected_part_names
                    )
                ),
                text(
                    sorted(
                        actual_part_names
                    )
                ),
            )
        ),
    )

    PRE_MODEL_COUNTS = model_counts(
        model
    )

    expected_counts = {
        'parts': EXPECTED_PART_COUNT,
        'instances': EXPECTED_INSTANCE_COUNT,
        'interactions': EXPECTED_INTERACTION_COUNT,
        'properties': EXPECTED_PROPERTY_COUNT,
        'constraints': EXPECTED_CONSTRAINT_COUNT,
        'reference_points': (
            EXPECTED_REFERENCE_POINT_COUNT
        ),
        'assembly_sets': (
            EXPECTED_ASSEMBLY_SET_COUNT
        ),
        'bcs': EXPECTED_BC_COUNT,
        'steps': EXPECTED_STEP_COUNT,
        'loads': EXPECTED_LOAD_COUNT,
    }

    require(
        PRE_MODEL_COUNTS ==
        expected_counts,
        (
            'TARGET_ARCHITECTURE_COUNT_MISMATCH:'
            'EXPECTED=%s|ACTUAL=%s' % (
                text(
                    expected_counts
                ),
                text(
                    PRE_MODEL_COUNTS
                ),
            )
        ),
    )

    PRE_PART_NAMES = sorted_keys(
        model.parts
    )
    PRE_INSTANCE_NAMES = sorted_keys(
        model.rootAssembly.instances
    )
    PRE_INTERACTION_NAMES = sorted_keys(
        model.interactions
    )
    PRE_CONSTRAINT_NAMES = sorted_keys(
        model.constraints
    )
    PRE_BC_NAMES = sorted_keys(
        model.boundaryConditions
    )
    PRE_STEP_NAMES = sorted_keys(
        model.steps
    )

    print(
        'TARGET_ARCHITECTURE_BEFORE='
        'PARTS:5|INSTANCES:28|INTERACTIONS:16|'
        'PROPERTIES:2|CONSTRAINTS:69|RPS:26|'
        'ASSEMBLY_SETS:26|BCS:27|STEPS:2|'
        'LOADS:0|PASS:YES'
    )


def audit_target_material_prestate():
    set_context(
        'AUDIT_TARGET_MATERIAL_PRESTATE',
        TARGET_MODEL_NAME,
    )

    target = mdb.models[
        TARGET_MODEL_NAME
    ]

    for material_name in (
            TARGET_STEEL_MATERIAL_NAME,
            TARGET_UHPC_MATERIAL_NAME):
        require(
            material_name in
            sorted_keys(
                target.materials
            ),
            (
                'TARGET_PRESTATE_MATERIAL_NOT_PRESENT:%s' %
                material_name
            ),
        )

    for temp_name, label in (
            (
                TEMP_STEEL_MATERIAL_NAME,
                'TEMP_STEEL',
            ),
            (
                TEMP_UHPC_MATERIAL_NAME,
                'TEMP_UHPC',
            )):
        validate_repository_object_name(
            temp_name,
            label,
        )
        require(
            temp_name not in
            sorted_keys(
                target.materials
            ),
            (
                'TARGET_PRESTATE_TEMP_MATERIAL_'
                'ALREADY_PRESENT:%s' %
                temp_name
            ),
        )

    steel = target.materials[
        TARGET_STEEL_MATERIAL_NAME
    ]
    uhpc = target.materials[
        TARGET_UHPC_MATERIAL_NAME
    ]

    require(
        optional_material_option(
            steel,
            'plastic',
        ) is None,
        (
            'TARGET_PRESTATE_Q355_ALREADY_HAS_PLASTIC:'
            'R36_FAILURE_STATE_NOT_EXPECTED'
        ),
    )
    require(
        optional_material_option(
            uhpc,
            'concreteDamagedPlasticity',
        ) is None,
        (
            'TARGET_PRESTATE_UHPC_ALREADY_HAS_CDP:'
            'R36_FAILURE_STATE_NOT_EXPECTED'
        ),
    )

    require(
        optional_material_option(
            steel,
            'density',
        ) is not None and
        optional_material_option(
            steel,
            'elastic',
        ) is not None,
        'TARGET_PRESTATE_Q355_DENSITY_OR_ELASTIC_MISSING',
    )
    require(
        optional_material_option(
            uhpc,
            'density',
        ) is not None and
        optional_material_option(
            uhpc,
            'elastic',
        ) is not None,
        'TARGET_PRESTATE_UHPC_DENSITY_OR_ELASTIC_MISSING',
    )

    print(
        'TARGET_MATERIAL_PRESTATE='
        'Q355:DENSITY_ELASTIC_PLACEHOLDER|'
        'Q355_PLASTIC:ABSENT|'
        'UHPC_PARAMETER_TEST:DENSITY_ELASTIC_PLACEHOLDER|'
        'UHPC_CDP:ABSENT|'
        'TEMP_NAMES:VALID_AND_ABSENT|PASS:YES'
    )


def material_section_references(
        model,
        material_name):

    names = []

    for section_name in model.sections.keys():
        section = model.sections[
            section_name
        ]

        if (
                hasattr(
                    section,
                    'material'
                ) and
                section.material ==
                material_name):
            names.append(
                section_name
            )

    names.sort()

    return tuple(
        names
    )


def set_section_material(
        model,
        section_names,
        material_name):

    for section_name in section_names:
        section = model.sections[
            section_name
        ]
        section.setValues(
            material=material_name
        )

        require(
            section.material ==
            material_name,
            (
                'SECTION_MATERIAL_REMAP_FAILED:'
                'SECTION=%s|EXPECTED=%s|ACTUAL=%s' % (
                    section_name,
                    material_name,
                    section.material,
                )
            ),
        )


def replace_material_same_name(
        target_model,
        source_material,
        target_name,
        temp_name,
        section_names):

    require(
        target_name in
        sorted_keys(
            target_model.materials
        ),
        (
            'TARGET_MATERIAL_NOT_PRESENT:%s' %
            target_name
        ),
    )
    require(
        temp_name not in
        sorted_keys(
            target_model.materials
        ),
        (
            'TEMP_MATERIAL_NAME_ALREADY_PRESENT:%s' %
            temp_name
        ),
    )
    require(
        len(
            section_names
        ) > 0,
        (
            'NO_SECTIONS_REFERENCE_TARGET_MATERIAL:%s' %
            target_name
        ),
    )

    target_model.Material(
        name=temp_name,
        objectToCopy=source_material,
    )
    set_section_material(
        target_model,
        section_names,
        temp_name,
    )

    del target_model.materials[
        target_name
    ]

    target_model.Material(
        name=target_name,
        objectToCopy=source_material,
    )
    set_section_material(
        target_model,
        section_names,
        target_name,
    )

    del target_model.materials[
        temp_name
    ]

    require(
        target_name in
        sorted_keys(
            target_model.materials
        ),
        (
            'REPLACED_TARGET_MATERIAL_NOT_PRESENT:%s' %
            target_name
        ),
    )
    require(
        temp_name not in
        sorted_keys(
            target_model.materials
        ),
        (
            'TEMP_MATERIAL_NOT_REMOVED:%s' %
            temp_name
        ),
    )


def apply_source_equivalent_materials(
        source_signatures):

    global STEEL_SECTION_NAMES
    global UHPC_SECTION_NAMES

    set_context(
        'APPLY_SOURCE_EQUIVALENT_MATERIALS',
        TARGET_MODEL_NAME,
    )

    target = mdb.models[
        TARGET_MODEL_NAME
    ]
    native = mdb.models[
        SOURCE_NATIVE_MODEL_NAME
    ]

    STEEL_SECTION_NAMES = (
        material_section_references(
            target,
            TARGET_STEEL_MATERIAL_NAME,
        )
    )
    UHPC_SECTION_NAMES = (
        material_section_references(
            target,
            TARGET_UHPC_MATERIAL_NAME,
        )
    )

    require(
        len(
            STEEL_SECTION_NAMES
        ) >= 2,
        (
            'STEEL_SECTION_REFERENCE_COUNT_TOO_SMALL:%d' %
            len(
                STEEL_SECTION_NAMES
            )
        ),
    )
    require(
        len(
            UHPC_SECTION_NAMES
        ) == 1,
        (
            'UHPC_SECTION_REFERENCE_COUNT_NOT_1:%d' %
            len(
                UHPC_SECTION_NAMES
            )
        ),
    )

    validate_repository_object_name(
        TEMP_STEEL_MATERIAL_NAME,
        'TEMP_STEEL',
    )
    validate_repository_object_name(
        TEMP_UHPC_MATERIAL_NAME,
        'TEMP_UHPC',
    )

    destructive_phase_started = False

    try:
        # Phase A: create and fully verify both source copies before
        # changing any Section reference or deleting any target material.
        target.Material(
            name=TEMP_STEEL_MATERIAL_NAME,
            objectToCopy=native.materials[
                SOURCE_STEEL_MATERIAL_NAME
            ],
        )
        target.Material(
            name=TEMP_UHPC_MATERIAL_NAME,
            objectToCopy=native.materials[
                SOURCE_UHPC_MATERIAL_NAME
            ],
        )

        temp_steel = material_signature(
            target.materials[
                TEMP_STEEL_MATERIAL_NAME
            ],
            'STEEL',
        )
        temp_uhpc = material_signature(
            target.materials[
                TEMP_UHPC_MATERIAL_NAME
            ],
            'UHPC',
        )

        for key in (
                'density',
                'elastic',
                'plastic'):
            compare_tables(
                'TEMP_NATIVE_Q355_%s' %
                key.upper(),
                temp_steel[
                    key
                ],
                source_signatures[
                    'native_steel'
                ][
                    key
                ],
                TARGET_COPY_REL_TOL,
                TARGET_COPY_ABS_TOL,
            )

        for key in (
                'density',
                'elastic',
                'cdp',
                'compression_hardening',
                'tension_stiffening',
                'compression_damage',
                'tension_damage'):
            compare_tables(
                'TEMP_NATIVE_UC141_%s' %
                key.upper(),
                temp_uhpc[
                    key
                ],
                source_signatures[
                    'native_uhpc'
                ][
                    key
                ],
                TARGET_COPY_REL_TOL,
                TARGET_COPY_ABS_TOL,
            )

        print(
            'SOURCE_MATERIAL_DUAL_PRECOPY_GATE='
            'TEMP_Q355:%s|TEMP_UC141:%s|'
            'Q355_ALL_TABLES_MATCH:YES|'
            'UC141_ALL_TABLES_MATCH:YES|'
            'SECTIONS_CHANGED:NO|'
            'ORIGINAL_MATERIALS_DELETED:NO|PASS:YES' % (
                TEMP_STEEL_MATERIAL_NAME,
                TEMP_UHPC_MATERIAL_NAME,
            )
        )

        # Phase B: destructive replacement begins only after both
        # temporary source copies have passed the complete table audit.
        destructive_phase_started = True

        set_section_material(
            target,
            STEEL_SECTION_NAMES,
            TEMP_STEEL_MATERIAL_NAME,
        )
        set_section_material(
            target,
            UHPC_SECTION_NAMES,
            TEMP_UHPC_MATERIAL_NAME,
        )

        del target.materials[
            TARGET_STEEL_MATERIAL_NAME
        ]
        del target.materials[
            TARGET_UHPC_MATERIAL_NAME
        ]

        target.Material(
            name=TARGET_STEEL_MATERIAL_NAME,
            objectToCopy=native.materials[
                SOURCE_STEEL_MATERIAL_NAME
            ],
        )
        target.Material(
            name=TARGET_UHPC_MATERIAL_NAME,
            objectToCopy=native.materials[
                SOURCE_UHPC_MATERIAL_NAME
            ],
        )

        set_section_material(
            target,
            STEEL_SECTION_NAMES,
            TARGET_STEEL_MATERIAL_NAME,
        )
        set_section_material(
            target,
            UHPC_SECTION_NAMES,
            TARGET_UHPC_MATERIAL_NAME,
        )

        del target.materials[
            TEMP_STEEL_MATERIAL_NAME
        ]
        del target.materials[
            TEMP_UHPC_MATERIAL_NAME
        ]

    except Exception as replacement_exception:
        print(
            'MATERIAL_REPLACEMENT_EXCEPTION='
            'TYPE:%s|MESSAGE:%s|'
            'DESTRUCTIVE_PHASE_STARTED:%s' % (
                type(
                    replacement_exception
                ).__name__,
                text(
                    replacement_exception
                ),
                (
                    'YES'
                    if destructive_phase_started
                    else 'NO'
                ),
            )
        )
        print(
            'MATERIAL_REPLACEMENT_ROLLBACK_BEGIN'
        )

        rollback_errors = []

        try:
            if (
                    TARGET_STEEL_MATERIAL_NAME not in
                    sorted_keys(
                        target.materials
                    )):
                target.Material(
                    name=TARGET_STEEL_MATERIAL_NAME,
                    objectToCopy=native.materials[
                        SOURCE_STEEL_MATERIAL_NAME
                    ],
                )

            set_section_material(
                target,
                STEEL_SECTION_NAMES,
                TARGET_STEEL_MATERIAL_NAME,
            )
        except Exception as rollback_exception:
            rollback_errors.append(
                (
                    'STEEL',
                    type(
                        rollback_exception
                    ).__name__,
                    text(
                        rollback_exception
                    ),
                )
            )

        try:
            if (
                    TARGET_UHPC_MATERIAL_NAME not in
                    sorted_keys(
                        target.materials
                    )):
                target.Material(
                    name=TARGET_UHPC_MATERIAL_NAME,
                    objectToCopy=native.materials[
                        SOURCE_UHPC_MATERIAL_NAME
                    ],
                )

            set_section_material(
                target,
                UHPC_SECTION_NAMES,
                TARGET_UHPC_MATERIAL_NAME,
            )
        except Exception as rollback_exception:
            rollback_errors.append(
                (
                    'UHPC',
                    type(
                        rollback_exception
                    ).__name__,
                    text(
                        rollback_exception
                    ),
                )
            )

        for temp_name in (
                TEMP_STEEL_MATERIAL_NAME,
                TEMP_UHPC_MATERIAL_NAME):
            try:
                if temp_name in sorted_keys(
                        target.materials):
                    del target.materials[
                        temp_name
                    ]
            except Exception as rollback_exception:
                rollback_errors.append(
                    (
                        temp_name,
                        type(
                            rollback_exception
                        ).__name__,
                        text(
                            rollback_exception
                        ),
                    )
                )

        print(
            'MATERIAL_REPLACEMENT_ROLLBACK_RESULT='
            'ERROR_COUNT:%d|DETAIL:%s' % (
                len(
                    rollback_errors
                ),
                text(
                    rollback_errors
                ),
            )
        )

        raise replacement_exception

    target_steel = material_signature(
        target.materials[
            TARGET_STEEL_MATERIAL_NAME
        ],
        'STEEL',
    )
    target_uhpc = material_signature(
        target.materials[
            TARGET_UHPC_MATERIAL_NAME
        ],
        'UHPC',
    )

    for key in (
            'density',
            'elastic',
            'plastic'):
        compare_tables(
            'TARGET_NATIVE_Q355_%s' %
            key.upper(),
            target_steel[
                key
            ],
            source_signatures[
                'native_steel'
            ][
                key
            ],
            TARGET_COPY_REL_TOL,
            TARGET_COPY_ABS_TOL,
        )

    for key in (
            'density',
            'elastic',
            'cdp',
            'compression_hardening',
            'tension_stiffening',
            'compression_damage',
            'tension_damage'):
        compare_tables(
            'TARGET_NATIVE_UC141_%s' %
            key.upper(),
            target_uhpc[
                key
            ],
            source_signatures[
                'native_uhpc'
            ][
                key
            ],
            TARGET_COPY_REL_TOL,
            TARGET_COPY_ABS_TOL,
        )

    require(
        material_section_references(
            target,
            TARGET_STEEL_MATERIAL_NAME,
        ) ==
        STEEL_SECTION_NAMES,
        'STEEL_SECTION_REFERENCE_SET_CHANGED',
    )
    require(
        material_section_references(
            target,
            TARGET_UHPC_MATERIAL_NAME,
        ) ==
        UHPC_SECTION_NAMES,
        'UHPC_SECTION_REFERENCE_SET_CHANGED',
    )
    require(
        TEMP_STEEL_MATERIAL_NAME not in
        sorted_keys(
            target.materials
        ) and
        TEMP_UHPC_MATERIAL_NAME not in
        sorted_keys(
            target.materials
        ),
        'TEMP_MATERIALS_NOT_REMOVED_AFTER_SUCCESS',
    )

    print(
        'SOURCE_EQUIVALENT_MATERIAL_APPLY='
        'METHOD:DUAL_PRECOPY_TRANSACTION|'
        'Q355_REPLACED_IN_PLACE:YES|'
        'Q355_SECTIONS:%d|'
        'UHPC_PARAMETER_TEST_REPLACED_BY_UC141_COPY:YES|'
        'UHPC_SECTIONS:1|'
        'TEMP_MATERIALS_REMOVED:YES|'
        'TARGET_NATIVE_TABLE_MATCH:YES|PASS:YES' % (
            len(
                STEEL_SECTION_NAMES
            ),
        )
    )

def audit_existing_source_equivalent_material_state(
        source_signatures):

    global STEEL_SECTION_NAMES
    global UHPC_SECTION_NAMES

    set_context(
        'AUDIT_EXISTING_SOURCE_EQUIVALENT_MATERIAL_STATE',
        TARGET_MODEL_NAME,
    )

    target = mdb.models[
        TARGET_MODEL_NAME
    ]

    require(
        TARGET_STEEL_MATERIAL_NAME in
        sorted_keys(
            target.materials
        ),
        'R36R2_TARGET_Q355_NOT_PRESENT',
    )
    require(
        TARGET_UHPC_MATERIAL_NAME in
        sorted_keys(
            target.materials
        ),
        'R36R2_TARGET_UHPC_NOT_PRESENT',
    )
    require(
        TEMP_STEEL_MATERIAL_NAME not in
        sorted_keys(
            target.materials
        ) and
        TEMP_UHPC_MATERIAL_NAME not in
        sorted_keys(
            target.materials
        ),
        'R36R2_TEMP_MATERIAL_REMAINS_PRESENT',
    )

    target_steel = material_signature(
        target.materials[
            TARGET_STEEL_MATERIAL_NAME
        ],
        'STEEL',
    )
    target_uhpc = material_signature(
        target.materials[
            TARGET_UHPC_MATERIAL_NAME
        ],
        'UHPC',
    )

    for key in (
            'density',
            'elastic',
            'plastic'):
        compare_tables(
            'R36R2_TARGET_NATIVE_Q355_%s' %
            key.upper(),
            target_steel[
                key
            ],
            source_signatures[
                'native_steel'
            ][
                key
            ],
            TARGET_COPY_REL_TOL,
            TARGET_COPY_ABS_TOL,
        )

    for key in (
            'density',
            'elastic',
            'cdp',
            'compression_hardening',
            'tension_stiffening',
            'compression_damage',
            'tension_damage'):
        compare_tables(
            'R36R2_TARGET_NATIVE_UC141_%s' %
            key.upper(),
            target_uhpc[
                key
            ],
            source_signatures[
                'native_uhpc'
            ][
                key
            ],
            TARGET_COPY_REL_TOL,
            TARGET_COPY_ABS_TOL,
        )

    STEEL_SECTION_NAMES = (
        material_section_references(
            target,
            TARGET_STEEL_MATERIAL_NAME,
        )
    )
    UHPC_SECTION_NAMES = (
        material_section_references(
            target,
            TARGET_UHPC_MATERIAL_NAME,
        )
    )

    require(
        len(
            STEEL_SECTION_NAMES
        ) == 3,
        (
            'R36R2_Q355_SECTION_COUNT_NOT_3:ACTUAL=%d' %
            len(
                STEEL_SECTION_NAMES
            )
        ),
    )
    require(
        len(
            UHPC_SECTION_NAMES
        ) == 1,
        (
            'R36R2_UHPC_SECTION_COUNT_NOT_1:ACTUAL=%d' %
            len(
                UHPC_SECTION_NAMES
            )
        ),
    )

    print(
        'R36R2_EXISTING_MATERIAL_STATE='
        'Q355_NATIVE_EXACT:YES|Q355_PLASTIC_ROWS:4|'
        'Q355_SECTIONS:3|'
        'UHPC_PARAMETER_TEST_NATIVE_UC141_EXACT:YES|'
        'UC141_CDP_ROWS:30_23_30_23|'
        'UHPC_SECTIONS:1|TEMP_MATERIALS:ABSENT|'
        'MODEL_MODIFIED:NO|PASS:YES'
    )


def audit_existing_output_repository_names():
    set_context(
        'AUDIT_EXISTING_OUTPUT_REPOSITORY_NAMES',
        TARGET_MODEL_NAME,
    )

    target = mdb.models[
        TARGET_MODEL_NAME
    ]

    require(
        sorted_keys(
            target.fieldOutputRequests
        ) == (
            'F-Output-1',
        ),
        (
            'R36R4_FIELD_OUTPUT_NAMES_NOT_EXACT:%s' %
            text(
                sorted_keys(
                    target.fieldOutputRequests
                )
            )
        ),
    )
    require(
        sorted_keys(
            target.historyOutputRequests
        ) == (
            'H-Output-1',
            'H-Output-2',
            'H-Output-3',
        ),
        (
            'R36R4_HISTORY_OUTPUT_NAMES_NOT_EXACT:%s' %
            text(
                sorted_keys(
                    target.historyOutputRequests
                )
            )
        ),
    )
    require(
        'RP_FIX_GS' in
        sorted_keys(
            target.rootAssembly.sets
        ) and
        'RP_LOAD_GS' in
        sorted_keys(
            target.rootAssembly.sets
        ),
        'R36R4_REQUIRED_GS_RP_SETS_NOT_PRESENT',
    )

    print(
        'R36R4_OUTPUT_REPOSITORY_NAME_GATE='
        'FIELD_REQUESTS:F-Output-1|FIELD_COUNT:1|'
        'HISTORY_REQUESTS:H-Output-1_H-Output-2_H-Output-3|'
        'HISTORY_COUNT:3|'
        'RP_FIX_GS_SET:PRESENT|RP_LOAD_GS_SET:PRESENT|'
        'VARIABLE_FREQUENCY_REGION_AUTHORITY:'
        'CANONICAL_INPUT_KEYWORDS_AFTER_WRITEINPUT|'
        'MODEL_MODIFIED:NO|PASS:YES'
    )


def normalize_keyword_name(value):
    return ' '.join(
        value.strip().upper().split()
    )


def parse_keyword_header(line):
    require(
        line.startswith(
            '*'
        ),
        (
            'KEYWORD_HEADER_DOES_NOT_START_WITH_STAR:%s' %
            line
        ),
    )

    pieces = [
        piece.strip()
        for piece in line[
            1:
        ].strip().split(
            ','
        )
    ]

    require(
        len(
            pieces
        ) >= 1 and
        len(
            pieces[0]
        ) > 0,
        (
            'EMPTY_KEYWORD_HEADER:%s' %
            line
        ),
    )

    keyword = normalize_keyword_name(
        pieces[0]
    )
    parameters = {}
    flags = []

    for piece in pieces[
            1:]:
        if not piece:
            continue

        if '=' in piece:
            key, value = piece.split(
                '=',
                1,
            )
            parameters[
                normalize_keyword_name(
                    key
                )
            ] = value.strip()
        else:
            flags.append(
                normalize_keyword_name(
                    piece
                )
            )

    return (
        keyword,
        parameters,
        tuple(
            flags
        ),
    )


def input_keyword_blocks(path):
    lines = read_text_lines(
        path
    )
    blocks = []
    current = None

    for line_number, raw_line in enumerate(
            lines,
            1):
        stripped = raw_line.strip()

        if not stripped:
            continue

        if stripped.startswith(
                '**'):
            continue

        if stripped.startswith(
                '*'):
            if current is not None:
                blocks.append(
                    current
                )

            (
                keyword,
                parameters,
                flags,
            ) = parse_keyword_header(
                stripped
            )
            current = {
                'line_number': line_number,
                'header': stripped,
                'keyword': keyword,
                'parameters': parameters,
                'flags': flags,
                'data_lines': [],
            }
        elif current is not None:
            current[
                'data_lines'
            ].append(
                stripped
            )

    if current is not None:
        blocks.append(
            current
        )

    return tuple(
        blocks
    )


def block_data_tokens(block):
    tokens = []

    for line in block[
            'data_lines']:
        for comma_piece in line.split(
                ','):
            for token in comma_piece.split():
                normalized = (
                    token.strip().upper()
                )

                if normalized:
                    tokens.append(
                        normalized
                    )

    return tuple(
        tokens
    )


def output_mode(block):
    if block[
            'keyword'] != 'OUTPUT':
        return 'NOT_OUTPUT'

    flags = set(
        block[
            'flags'
        ]
    )
    parameters = block[
        'parameters'
    ]

    if 'FIELD' in flags:
        return 'FIELD'

    if 'HISTORY' in flags:
        return 'HISTORY'

    output_type = normalize_keyword_name(
        parameters.get(
            'TYPE',
            '',
        )
    )

    if output_type in (
            'FIELD',
            'HISTORY'):
        return output_type

    return 'UNCLASSIFIED'


def numeric_parameter(
        parameters,
        key):

    normalized_key = normalize_keyword_name(
        key
    )

    require(
        normalized_key in
        parameters,
        (
            'OUTPUT_PARAMETER_NOT_PRESENT:%s' %
            normalized_key
        ),
    )

    try:
        return float(
            parameters[
                normalized_key
            ]
        )
    except Exception:
        fail(
            (
                'OUTPUT_PARAMETER_NOT_NUMERIC:'
                'KEY=%s|VALUE=%s' % (
                    normalized_key,
                    parameters[
                        normalized_key
                    ],
                )
            )
        )


def canonical_output_records(
        blocks):

    records = []
    current_output = None

    child_keywords = (
        'NODE OUTPUT',
        'ELEMENT OUTPUT',
        'ENERGY OUTPUT',
        'CONTACT OUTPUT',
        'MODAL OUTPUT',
        'INCREMENTATION OUTPUT',
    )

    for block in blocks:
        if block[
                'keyword'] == 'OUTPUT':
            current_output = block
            continue

        if block[
                'keyword'] == 'END STEP':
            current_output = None
            continue

        if (
                current_output is not None and
                block[
                    'keyword'
                ] in child_keywords):
            records.append(
                {
                    'output': current_output,
                    'child': block,
                    'mode': output_mode(
                        current_output
                    ),
                    'variables': (
                        block_data_tokens(
                            block
                        )
                    ),
                }
            )

    return tuple(
        records
    )


def record_set_name(record):
    parameters = record[
        'child'
    ][
        'parameters'
    ]

    for key in (
            'NSET',
            'ELSET',
            'SURFACE',
            'TRACER SET'):
        if key in parameters:
            return parameters[
                key
            ].strip().upper()

    return ''


def output_has_preselect(
        output_block):

    parameters = output_block[
        'parameters'
    ]
    flags = set(
        output_block[
            'flags'
        ]
    )

    if (
            normalize_keyword_name(
                parameters.get(
                    'VARIABLE',
                    '',
                )
            ) ==
            'PRESELECT'):
        return True

    if 'PRESELECT' in flags:
        return True

    return False


def print_output_record(
        index,
        record):

    print(
        'CANONICAL_OUTPUT_RECORD='
        'INDEX:%02d|MODE:%s|'
        'OUTPUT_LINE:%d|OUTPUT_HEADER:%s|'
        'CHILD_LINE:%d|CHILD_HEADER:%s|'
        'SET:%s|VARIABLES:%s' % (
            index,
            record[
                'mode'
            ],
            record[
                'output'
            ][
                'line_number'
            ],
            record[
                'output'
            ][
                'header'
            ],
            record[
                'child'
            ][
                'line_number'
            ],
            record[
                'child'
            ][
                'header'
            ],
            record_set_name(
                record
            ),
            text(
                record[
                    'variables'
                ]
            ),
        )
    )


def audit_physical_canonical_output_keywords():
    set_context(
        'AUDIT_PHYSICAL_CANONICAL_OUTPUT_KEYWORDS',
        PHYSICAL_CANONICAL_INPUT_PATH,
    )

    require(
        os.path.isfile(
            PHYSICAL_CANONICAL_INPUT_PATH
        ),
        'R36R4_CANONICAL_INPUT_NOT_PRESENT_FOR_OUTPUT_AUDIT',
    )

    blocks = input_keyword_blocks(
        PHYSICAL_CANONICAL_INPUT_PATH
    )
    records = canonical_output_records(
        blocks
    )

    require(
        len(
            records
        ) > 0,
        'R36R4_NO_OUTPUT_CHILD_RECORDS_PARSED',
    )

    for index, record in enumerate(
            records,
            1):
        print_output_record(
            index,
            record,
        )

    output_headers = [
        block
        for block in blocks
        if block[
            'keyword'
        ] == 'OUTPUT'
    ]

    field_headers = [
        block
        for block in output_headers
        if output_mode(
            block
        ) == 'FIELD'
    ]
    history_headers = [
        block
        for block in output_headers
        if output_mode(
            block
        ) == 'HISTORY'
    ]

    require(
        len(
            field_headers
        ) >= 1,
        'R36R4_FIELD_OUTPUT_HEADER_NOT_PRESENT',
    )
    require(
        len(
            history_headers
        ) >= 1,
        'R36R4_HISTORY_OUTPUT_HEADER_NOT_PRESENT',
    )

    field_200_headers = []

    for header in field_headers:
        parameters = header[
            'parameters'
        ]

        if (
                'NUMBER INTERVAL' in
                parameters and
                close_value(
                    numeric_parameter(
                        parameters,
                        'NUMBER INTERVAL',
                    ),
                    FIELD_OUTPUT_INTERVALS,
                    0.0,
                    1.0e-12,
                )):
            field_200_headers.append(
                header
            )

    require(
        len(
            field_200_headers
        ) == 1,
        (
            'R36R4_FIELD_200_HEADER_COUNT_NOT_1:ACTUAL=%d' %
            len(
                field_200_headers
            )
        ),
    )

    field_header = field_200_headers[
        0
    ]
    field_records = [
        record
        for record in records
        if record[
            'output'
        ] is field_header
    ]

    field_variables = set()

    for record in field_records:
        if record[
                'child'
            ][
                'keyword'
            ] in (
                'NODE OUTPUT',
                'ELEMENT OUTPUT'):
            field_variables.update(
                record[
                    'variables'
                ]
            )

    expected_field_variables = set(
        FIELD_OUTPUT_VARIABLES
    )

    missing_field_variables = (
        expected_field_variables -
        field_variables
    )
    unexpected_field_variables = (
        field_variables -
        expected_field_variables
    )

    require(
        len(
            missing_field_variables
        ) == 0,
        (
            'R36R4_FIELD_VARIABLES_MISSING:%s' %
            text(
                sorted(
                    missing_field_variables
                )
            )
        ),
    )
    require(
        len(
            unexpected_field_variables
        ) == 0,
        (
            'R36R4_FIELD_VARIABLES_UNEXPECTED:%s' %
            text(
                sorted(
                    unexpected_field_variables
                )
            )
        ),
    )

    default_preselect_headers = [
        header
        for header in history_headers
        if output_has_preselect(
            header
        )
    ]

    require(
        len(
            default_preselect_headers
        ) >= 1,
        'R36R4_DEFAULT_HISTORY_PRESELECT_HEADER_NOT_PRESENT',
    )

    history_dt_headers = []

    for header in history_headers:
        parameters = header[
            'parameters'
        ]

        if (
                'TIME INTERVAL' in
                parameters and
                close_value(
                    numeric_parameter(
                        parameters,
                        'TIME INTERVAL',
                    ),
                    HISTORY_OUTPUT_TIME_INTERVAL,
                    0.0,
                    1.0e-12,
                )):
            history_dt_headers.append(
                header
            )

    require(
        len(
            history_dt_headers
        ) >= 1,
        'R36R4_HISTORY_DT_0P01_HEADER_NOT_PRESENT',
    )

    fix_records = []
    load_records = []

    for record in records:
        if (
                record[
                    'mode'
                ] != 'HISTORY' or
                record[
                    'output'
                ] not in
                history_dt_headers or
                record[
                    'child'
                ][
                    'keyword'
                ] != 'NODE OUTPUT'):
            continue

        set_name = record_set_name(
            record
        )

        if 'RP_FIX_GS' in set_name:
            fix_records.append(
                record
            )

        if 'RP_LOAD_GS' in set_name:
            load_records.append(
                record
            )

    require(
        len(
            fix_records
        ) == 1,
        (
            'R36R4_FIX_HISTORY_RECORD_COUNT_NOT_1:ACTUAL=%d' %
            len(
                fix_records
            )
        ),
    )
    require(
        len(
            load_records
        ) == 1,
        (
            'R36R4_LOAD_HISTORY_RECORD_COUNT_NOT_1:ACTUAL=%d' %
            len(
                load_records
            )
        ),
    )

    expected_history_variables = set(
        (
            'RF3',
            'U3',
        )
    )

    for label, record in (
            (
                'FIX',
                fix_records[0],
            ),
            (
                'LOAD',
                load_records[0],
            )):
        actual = set(
            record[
                'variables'
            ]
        )
        require(
            actual ==
            expected_history_variables,
            (
                'R36R4_%s_HISTORY_VARIABLES_NOT_EXACT:'
                'EXPECTED=%s|ACTUAL=%s' % (
                    label,
                    text(
                        sorted(
                            expected_history_variables
                        )
                    ),
                    text(
                        sorted(
                            actual
                        )
                    ),
                )
            ),
        )

    print(
        'R36R4_CANONICAL_OUTPUT_KEYWORD_AUDIT='
        'AUTHORITY:WRITTEN_INP|'
        'FIELD_HEADERS:%d|FIELD_200_HEADERS:1|'
        'FIELD_VARIABLES_EXACT:%d|'
        'DEFAULT_HISTORY_PRESELECT:PRESENT|'
        'HISTORY_DT_0P01_HEADERS:%d|'
        'RP_FIX_GS_RF3_U3:EXACT|'
        'RP_LOAD_GS_RF3_U3:EXACT|'
        'PASS:YES' % (
            len(
                field_headers
            ),
            len(
                expected_field_variables
            ),
            len(
                history_dt_headers
            ),
        )
    )


def clear_output_requests(model):
    for name in list(
            model.fieldOutputRequests.keys()):
        del model.fieldOutputRequests[
            name
        ]

    for name in list(
            model.historyOutputRequests.keys()):
        del model.historyOutputRequests[
            name
        ]


def restore_source_output_requests():
    set_context(
        'RESTORE_SOURCE_OUTPUT_REQUESTS',
        TARGET_MODEL_NAME,
    )

    target = mdb.models[
        TARGET_MODEL_NAME
    ]
    assembly = target.rootAssembly

    require(
        'RP_FIX_GS' in
        sorted_keys(
            assembly.sets
        ),
        'TARGET_RP_FIX_GS_SET_NOT_PRESENT',
    )
    require(
        'RP_LOAD_GS' in
        sorted_keys(
            assembly.sets
        ),
        'TARGET_RP_LOAD_GS_SET_NOT_PRESENT',
    )
    require(
        'Step-1' in
        sorted_keys(
            target.steps
        ),
        'TARGET_STEP_1_NOT_PRESENT',
    )

    clear_output_requests(
        target
    )

    target.FieldOutputRequest(
        name='F-Output-1',
        createStepName='Step-1',
        variables=(
            FIELD_OUTPUT_VARIABLES
        ),
        numIntervals=(
            FIELD_OUTPUT_INTERVALS
        ),
    )

    target.HistoryOutputRequest(
        name='H-Output-1',
        createStepName='Step-1',
        variables=PRESELECT,
        region=MODEL,
        frequency=1,
    )

    target.HistoryOutputRequest(
        name='H-Output-2',
        createStepName='Step-1',
        variables=(
            'RF3',
            'U3',
        ),
        region=assembly.sets[
            'RP_FIX_GS'
        ],
        timeInterval=(
            HISTORY_OUTPUT_TIME_INTERVAL
        ),
    )

    target.HistoryOutputRequest(
        name='H-Output-3',
        createStepName='Step-1',
        variables=(
            'RF3',
            'U3',
        ),
        region=assembly.sets[
            'RP_LOAD_GS'
        ],
        timeInterval=(
            HISTORY_OUTPUT_TIME_INTERVAL
        ),
    )

    require(
        sorted_keys(
            target.fieldOutputRequests
        ) == (
            'F-Output-1',
        ),
        (
            'TARGET_FIELD_OUTPUT_NAMES_NOT_EXACT:%s' %
            text(
                sorted_keys(
                    target.fieldOutputRequests
                )
            )
        ),
    )
    require(
        sorted_keys(
            target.historyOutputRequests
        ) == (
            'H-Output-1',
            'H-Output-2',
            'H-Output-3',
        ),
        (
            'TARGET_HISTORY_OUTPUT_NAMES_NOT_EXACT:%s' %
            text(
                sorted_keys(
                    target.historyOutputRequests
                )
            )
        ),
    )

    print(
        'SOURCE_OUTPUT_RESTORE='
        'FIELD:F-Output-1|'
        'FIELD_INTERVALS:200|'
        'FIELD_VARIABLES:CF_RF_U_DAMAGEC_DAMAGESHR_'
        'DAMAGET_E_LE_NFORC_PE_PEEQ_PEMAG_S_SF|'
        'HISTORY_DEFAULT_MODEL:H-Output-1|'
        'HISTORY_FIX:H-Output-2_RF3_U3_DT_0P01|'
        'HISTORY_LOAD:H-Output-3_RF3_U3_DT_0P01|'
        'FIELD_COUNT:1|HISTORY_COUNT:3|PASS:YES'
    )


def audit_architecture_after_material_output():
    global POST_MODEL_COUNTS

    set_context(
        'AUDIT_ARCHITECTURE_AFTER_MATERIAL_OUTPUT',
        TARGET_MODEL_NAME,
    )

    target = mdb.models[
        TARGET_MODEL_NAME
    ]
    POST_MODEL_COUNTS = model_counts(
        target
    )

    require(
        POST_MODEL_COUNTS ==
        PRE_MODEL_COUNTS,
        (
            'MODEL_ARCHITECTURE_COUNTS_CHANGED:'
            'BEFORE=%s|AFTER=%s' % (
                text(
                    PRE_MODEL_COUNTS
                ),
                text(
                    POST_MODEL_COUNTS
                ),
            )
        ),
    )
    require(
        sorted_keys(
            target.parts
        ) ==
        PRE_PART_NAMES,
        'PART_REPOSITORY_CHANGED',
    )
    require(
        sorted_keys(
            target.rootAssembly.instances
        ) ==
        PRE_INSTANCE_NAMES,
        'INSTANCE_REPOSITORY_CHANGED',
    )
    require(
        sorted_keys(
            target.interactions
        ) ==
        PRE_INTERACTION_NAMES,
        'INTERACTION_REPOSITORY_CHANGED',
    )
    require(
        sorted_keys(
            target.constraints
        ) ==
        PRE_CONSTRAINT_NAMES,
        'CONSTRAINT_REPOSITORY_CHANGED',
    )
    require(
        sorted_keys(
            target.boundaryConditions
        ) ==
        PRE_BC_NAMES,
        'BOUNDARY_CONDITION_REPOSITORY_CHANGED',
    )
    require(
        sorted_keys(
            target.steps
        ) ==
        PRE_STEP_NAMES,
        'STEP_REPOSITORY_CHANGED',
    )

    print(
        'ARCHITECTURE_INVARIANT_AFTER_MATERIAL_OUTPUT='
        'PARTS:5|INSTANCES:28|INTERACTIONS:16|'
        'PROPERTIES:2|CONSTRAINTS:69|RPS:26|'
        'ASSEMBLY_SETS:26|BCS:27|STEPS:2|'
        'LOADS:0|UNCHANGED:YES|PASS:YES'
    )


def output_namespace_paths():
    paths = [
        PHYSICAL_CANONICAL_INPUT_PATH,
        PHYSICAL_CANONICAL_SIDECAR_PATH,
        DATA_CHECK_MANIFEST_PATH,
        FORMAL_MANIFEST_PATH,
    ]

    for basename in (
            DATA_CHECK_JOB_NAME,
            FORMAL_JOB_NAME):
        for extension in (
                JOB_FILE_EXTENSIONS):
            paths.append(
                os.path.join(
                    WORKING_DIRECTORY,
                    basename +
                    extension,
                )
            )
            paths.append(
                os.path.join(
                    SCRATCH_DIRECTORY,
                    basename +
                    extension,
                )
            )

    return tuple(
        paths
    )


def preflight():
    set_context(
        'PREFLIGHT',
        TARGET_MODEL_NAME,
    )

    require(
        normalized_path(
            mdb.pathName
        ) ==
        normalized_path(
            EXPECTED_CAE_PATH
        ),
        (
            'CAE_PATH_MISMATCH:ACTUAL=%s|EXPECTED=%s' % (
                mdb.pathName,
                EXPECTED_CAE_PATH,
            )
        ),
    )
    require(
        normalized_path(
            os.getcwd()
        ) ==
        normalized_path(
            WORKING_DIRECTORY
        ),
        (
            'CWD_MISMATCH:ACTUAL=%s|EXPECTED=%s' % (
                os.getcwd(),
                WORKING_DIRECTORY,
            )
        ),
    )
    require(
        os.path.isdir(
            SCRATCH_DIRECTORY
        ),
        (
            'SCRATCH_DIRECTORY_NOT_PRESENT:%s' %
            SCRATCH_DIRECTORY
        ),
    )

    for job_name, label in (
            (
                PHYSICAL_CANONICAL_JOB_NAME,
                'EXPORT_JOB',
            ),
            (
                DATA_CHECK_JOB_NAME,
                'DATA_CHECK_JOB',
            ),
            (
                FORMAL_JOB_NAME,
                'FORMAL_JOB',
            )):
        validate_abaqus_job_name(
            job_name,
            label,
        )
        require(
            job_name not in
            sorted_keys(
                mdb.jobs
            ),
            (
                'JOB_NAME_ALREADY_PRESENT:%s' %
                job_name
            ),
        )

    existing_paths = [
        path
        for path in output_namespace_paths()
        if os.path.exists(
            path
        )
    ]

    require(
        len(
            existing_paths
        ) == 0,
        (
            'R36_OUTPUT_NAMESPACE_NOT_CLEAR:%s' %
            text(
                existing_paths
            )
        ),
    )

    print(
        'R36_PREFLIGHT='
        'CAE_PATH:PASS|CWD:PASS|SCRATCH:PASS|'
        'JOB_NAMESPACE_CLEAR:YES|'
        'FILE_NAMESPACE_CLEAR:YES|PASS:YES'
    )


def write_physical_canonical():
    global PHYSICAL_INPUT_SIZE
    global PHYSICAL_INPUT_LINES
    global PHYSICAL_INPUT_SHA256

    set_context(
        'WRITE_PHYSICAL_CANONICAL',
        PHYSICAL_CANONICAL_JOB_NAME,
    )

    mdb.Job(
        name=PHYSICAL_CANONICAL_JOB_NAME,
        model=TARGET_MODEL_NAME,
        description=(
            'R36R2 source-equivalent physical canonical'
        ),
    )

    mdb.jobs[
        PHYSICAL_CANONICAL_JOB_NAME
    ].writeInput(
        consistencyChecking=OFF
    )

    require(
        os.path.isfile(
            PHYSICAL_CANONICAL_INPUT_PATH
        ),
        (
            'PHYSICAL_CANONICAL_INPUT_NOT_CREATED:%s' %
            PHYSICAL_CANONICAL_INPUT_PATH
        ),
    )

    PHYSICAL_INPUT_SIZE = os.path.getsize(
        PHYSICAL_CANONICAL_INPUT_PATH
    )
    PHYSICAL_INPUT_LINES = line_count(
        PHYSICAL_CANONICAL_INPUT_PATH
    )
    PHYSICAL_INPUT_SHA256 = sha256_file(
        PHYSICAL_CANONICAL_INPUT_PATH
    )

    require(
        PHYSICAL_INPUT_SIZE > 0,
        'PHYSICAL_INPUT_SIZE_NOT_POSITIVE',
    )
    require(
        PHYSICAL_INPUT_LINES > 0,
        'PHYSICAL_INPUT_LINE_COUNT_NOT_POSITIVE',
    )

    handle = open(
        PHYSICAL_CANONICAL_SIDECAR_PATH,
        'w',
    )

    try:
        handle.write(
            '%s  %s\n' % (
                PHYSICAL_INPUT_SHA256,
                os.path.basename(
                    PHYSICAL_CANONICAL_INPUT_PATH
                ),
            )
        )
        handle.write(
            'SIZE=%d\n' %
            PHYSICAL_INPUT_SIZE
        )
        handle.write(
            'LINES=%d\n' %
            PHYSICAL_INPUT_LINES
        )
        handle.write(
            'SOURCE_MODEL=%s\n' %
            TARGET_MODEL_NAME
        )
        handle.write(
            'Q355_SOURCE=%s/%s\n' % (
                SOURCE_NATIVE_MODEL_NAME,
                SOURCE_STEEL_MATERIAL_NAME,
            )
        )
        handle.write(
            'UHPC_SOURCE=%s/%s\n' % (
                SOURCE_NATIVE_MODEL_NAME,
                SOURCE_UHPC_MATERIAL_NAME,
            )
        )
    finally:
        handle.close()

    print(
        'PHYSICAL_CANONICAL_WRITE='
        'PATH:%s|SIZE:%d|LINES:%d|SHA256:%s|'
        'PASS:YES' % (
            PHYSICAL_CANONICAL_INPUT_PATH,
            PHYSICAL_INPUT_SIZE,
            PHYSICAL_INPUT_LINES,
            PHYSICAL_INPUT_SHA256,
        )
    )


def diagnostic_paths(job_name):
    paths = []

    for extension in (
            DIAGNOSTIC_EXTENSIONS):
        for directory in (
                WORKING_DIRECTORY,
                SCRATCH_DIRECTORY):
            path = os.path.join(
                directory,
                job_name +
                extension,
            )

            if os.path.isfile(
                    path):
                paths.append(
                    path
                )

    unique = {}
    result = []

    for path in paths:
        key = normalized_path(
            path
        )

        if key not in unique:
            unique[
                key
            ] = True
            result.append(
                path
            )

    result.sort(
        key=lambda item: item.upper()
    )

    return tuple(
        result
    )


def diagnostic_marker_count(
        paths,
        markers):

    count = 0
    unique_lines = {}

    for path in paths:
        for line_number, line in enumerate(
                read_text_lines(
                    path
                ),
                1):
            upper = line.upper()

            if not any(
                    marker in upper
                    for marker in markers):
                continue

            count += 1
            normalized = line.strip()

            if normalized not in unique_lines:
                unique_lines[
                    normalized
                ] = (
                    path,
                    line_number,
                )

    for index, line in enumerate(
            sorted(
                unique_lines.keys(),
                key=lambda item: item.upper(),
            ),
            1):
        path, line_number = (
            unique_lines[
                line
            ]
        )
        print(
            'DIAGNOSTIC_MATCH='
            'INDEX:%d|OCCURRENCE_CLASS:%s|'
            'FILE:%s|LINE:%d|TEXT:%s' % (
                index,
                (
                    markers[0]
                    if len(
                        markers
                    ) > 0
                    else 'UNKNOWN'
                ),
                path,
                line_number,
                line,
            )
        )

    return count


def create_and_run_data_check():
    global DATA_CHECK_STATUS
    global DATA_CHECK_ERROR_COUNT
    global DATA_CHECK_OLD_EMBEDDED_COUNT
    global DATA_CHECK_BLOCKING_CONSTRAINT_COUNT
    global DATA_CHECK_PASS

    set_context(
        'CREATE_R36_DATA_CHECK_JOB',
        DATA_CHECK_JOB_NAME,
    )

    mdb.JobFromInputFile(
        name=DATA_CHECK_JOB_NAME,
        inputFileName=(
            PHYSICAL_CANONICAL_INPUT_PATH
        ),
        type=ANALYSIS,
        scratch=SCRATCH_DIRECTORY,
    )

    job = mdb.jobs[
        DATA_CHECK_JOB_NAME
    ]

    set_context(
        'SUBMIT_R36_DATA_CHECK',
        DATA_CHECK_JOB_NAME,
    )

    job.submit(
        consistencyChecking=OFF,
        datacheckJob=True,
    )
    job.waitForCompletion()

    DATA_CHECK_STATUS = text(
        job.status
    ).upper()

    require(
        sha256_file(
            PHYSICAL_CANONICAL_INPUT_PATH
        ) ==
        PHYSICAL_INPUT_SHA256,
        'PHYSICAL_CANONICAL_CHANGED_DURING_DATA_CHECK',
    )

    paths = diagnostic_paths(
        DATA_CHECK_JOB_NAME
    )
    require(
        len(
            paths
        ) > 0,
        'R36_DATA_CHECK_DIAGNOSTIC_FILES_NOT_FOUND',
    )

    DATA_CHECK_ERROR_COUNT = (
        diagnostic_marker_count(
            paths,
            ERROR_MARKERS,
        )
    )
    DATA_CHECK_OLD_EMBEDDED_COUNT = (
        diagnostic_marker_count(
            paths,
            OLD_EMBEDDED_FAILURE_MARKERS,
        )
    )
    DATA_CHECK_BLOCKING_CONSTRAINT_COUNT = (
        diagnostic_marker_count(
            paths,
            BLOCKING_CONSTRAINT_MARKERS,
        )
    )

    completed = (
        'CHECK_COMPLETED' in
        DATA_CHECK_STATUS or
        'COMPLETED' in
        DATA_CHECK_STATUS
    )
    aborted = (
        'ABORTED' in
        DATA_CHECK_STATUS
    )
    terminated = (
        'TERMINATED' in
        DATA_CHECK_STATUS
    )

    DATA_CHECK_PASS = (
        completed and
        not aborted and
        not terminated and
        DATA_CHECK_ERROR_COUNT == 0 and
        DATA_CHECK_OLD_EMBEDDED_COUNT == 0 and
        DATA_CHECK_BLOCKING_CONSTRAINT_COUNT == 0
    )

    handle = open(
        DATA_CHECK_MANIFEST_PATH,
        'w',
    )

    try:
        handle.write(
            'RESULT=%s\n' % (
                'PASS'
                if DATA_CHECK_PASS
                else 'FAIL'
            )
        )
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'TARGET_MODEL=%s\n' %
            TARGET_MODEL_NAME
        )
        handle.write(
            'CANONICAL_INPUT=%s\n' %
            PHYSICAL_CANONICAL_INPUT_PATH
        )
        handle.write(
            'CANONICAL_SIZE=%d\n' %
            PHYSICAL_INPUT_SIZE
        )
        handle.write(
            'CANONICAL_LINES=%d\n' %
            PHYSICAL_INPUT_LINES
        )
        handle.write(
            'CANONICAL_SHA256=%s\n' %
            PHYSICAL_INPUT_SHA256
        )
        handle.write(
            'JOB_NAME=%s\n' %
            DATA_CHECK_JOB_NAME
        )
        handle.write(
            'JOB_STATUS=%s\n' %
            DATA_CHECK_STATUS
        )
        handle.write(
            'ERROR_COUNT=%d\n' %
            DATA_CHECK_ERROR_COUNT
        )
        handle.write(
            'OLD_EMBEDDED_COUNT=%d\n' %
            DATA_CHECK_OLD_EMBEDDED_COUNT
        )
        handle.write(
            'BLOCKING_CONSTRAINT_COUNT=%d\n' %
            DATA_CHECK_BLOCKING_CONSTRAINT_COUNT
        )

        for path in paths:
            handle.write(
                'EVIDENCE_SHA256=%s  %s\n' % (
                    sha256_file(
                        path
                    ),
                    path,
                )
            )
    finally:
        handle.close()

    print(
        'R36_DATA_CHECK_RESULT='
        'STATUS:%s|ERRORS:%d|'
        'OLD_EMBEDDED:%d|'
        'BLOCKING_CONSTRAINTS:%d|'
        'CANONICAL_UNCHANGED:YES|'
        'GATE:%s' % (
            DATA_CHECK_STATUS,
            DATA_CHECK_ERROR_COUNT,
            DATA_CHECK_OLD_EMBEDDED_COUNT,
            DATA_CHECK_BLOCKING_CONSTRAINT_COUNT,
            (
                'PASS'
                if DATA_CHECK_PASS
                else 'FAIL'
            ),
        )
    )


def create_and_run_formal_job():
    global FORMAL_JOB_STATUS
    global FORMAL_JOB_CREATED
    global FORMAL_JOB_SUBMITTED
    global FORMAL_WAIT_RETURNED
    global FORMAL_COMPLETED

    set_context(
        'FORMAL_SOLVE_GATE',
        FORMAL_JOB_NAME,
    )

    require(
        DATA_CHECK_PASS,
        (
            'FORMAL_SOLVE_GATE_NOT_AUTHORIZED:'
            'R36_DATA_CHECK_NOT_PASS'
        ),
    )
    require(
        sha256_file(
            PHYSICAL_CANONICAL_INPUT_PATH
        ) ==
        PHYSICAL_INPUT_SHA256,
        'PHYSICAL_CANONICAL_CHANGED_BEFORE_FORMAL_RUN',
    )

    set_context(
        'CREATE_FORMAL_JOB',
        FORMAL_JOB_NAME,
    )

    mdb.JobFromInputFile(
        name=FORMAL_JOB_NAME,
        inputFileName=(
            PHYSICAL_CANONICAL_INPUT_PATH
        ),
        type=ANALYSIS,
        scratch=SCRATCH_DIRECTORY,
        numCpus=FORMAL_NUM_CPUS,
        numDomains=FORMAL_NUM_DOMAINS,
        parallelizationMethodExplicit=DOMAIN,
        activateLoadBalancing=OFF,
    )
    FORMAL_JOB_CREATED = True

    job = mdb.jobs[
        FORMAL_JOB_NAME
    ]

    set_context(
        'SUBMIT_FORMAL_JOB',
        FORMAL_JOB_NAME,
    )

    job.submit(
        consistencyChecking=OFF
    )
    FORMAL_JOB_SUBMITTED = True

    print(
        'FORMAL_JOB_SUBMIT='
        'JOB:%s|NUM_CPUS:%d|NUM_DOMAINS:%d|'
        'PARALLELIZATION:DOMAIN|'
        'LOAD_BALANCING:OFF|PASS:YES' % (
            FORMAL_JOB_NAME,
            FORMAL_NUM_CPUS,
            FORMAL_NUM_DOMAINS,
        )
    )

    set_context(
        'WAIT_FOR_FORMAL_JOB',
        FORMAL_JOB_NAME,
    )

    job.waitForCompletion()
    FORMAL_WAIT_RETURNED = True
    FORMAL_JOB_STATUS = text(
        job.status
    ).upper()
    FORMAL_COMPLETED = (
        'COMPLETED' in
        FORMAL_JOB_STATUS and
        'ABORTED' not in
        FORMAL_JOB_STATUS and
        'TERMINATED' not in
        FORMAL_JOB_STATUS
    )

    paths = diagnostic_paths(
        FORMAL_JOB_NAME
    )
    error_count = diagnostic_marker_count(
        paths,
        ERROR_MARKERS,
    )

    if error_count > 0:
        FORMAL_COMPLETED = False

    handle = open(
        FORMAL_MANIFEST_PATH,
        'w',
    )

    try:
        handle.write(
            'RESULT=%s\n' % (
                'COMPLETED'
                if FORMAL_COMPLETED
                else 'FAILED'
            )
        )
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'CANONICAL_INPUT=%s\n' %
            PHYSICAL_CANONICAL_INPUT_PATH
        )
        handle.write(
            'CANONICAL_SHA256=%s\n' %
            PHYSICAL_INPUT_SHA256
        )
        handle.write(
            'JOB_NAME=%s\n' %
            FORMAL_JOB_NAME
        )
        handle.write(
            'JOB_STATUS=%s\n' %
            FORMAL_JOB_STATUS
        )
        handle.write(
            'NUM_CPUS=%d\n' %
            FORMAL_NUM_CPUS
        )
        handle.write(
            'NUM_DOMAINS=%d\n' %
            FORMAL_NUM_DOMAINS
        )
        handle.write(
            'ERROR_COUNT=%d\n' %
            error_count
        )

        for path in paths:
            handle.write(
                'EVIDENCE_SHA256=%s  %s\n' % (
                    sha256_file(
                        path
                    ),
                    path,
                )
            )
    finally:
        handle.close()

    print(
        'FORMAL_JOB_RESULT='
        'STATUS:%s|ERRORS:%d|COMPLETED:%s' % (
            FORMAL_JOB_STATUS,
            error_count,
            (
                'YES'
                if FORMAL_COMPLETED
                else 'NO'
            ),
        )
    )


def print_header():
    print(
        'UCFT_V3R2_R36R4_CANONICAL_KEYWORD_'
        'OUTPUT_AUDIT_CONTINUATION_BEGIN'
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
        'MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'Q355_STATE_AUTHORITY='
        'EXISTING_TARGET_AFTER_R36R1_WITH_SOURCE_REAUDIT'
    )
    print(
        'UC141_STATE_AUTHORITY='
        'EXISTING_TARGET_AFTER_R36R1_WITH_SOURCE_REAUDIT'
    )
    print(
        'MATERIAL_OR_OUTPUT_REWRITE_AUTHORIZED=NO'
    )
    print(
        'ARCHITECTURE_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'CANONICAL_WRITEINPUT_AUTHORIZED=YES_ONCE'
    )
    print(
        'DATA_CHECK_AUTHORIZED=YES_ONCE'
    )
    print(
        'FORMAL_SOLVE_AUTHORIZED='
        'CONDITIONAL_ON_R36_DATA_CHECK_PASS'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )


def main():
    print_header()
    script_pass = False

    try:
        preflight()
        audit_target_architecture_before()
        source_signatures = (
            audit_source_materials()
        )
        audit_existing_source_equivalent_material_state(
            source_signatures
        )
        audit_existing_output_repository_names()
        audit_architecture_after_material_output()
        write_physical_canonical()
        audit_physical_canonical_output_keywords()
        create_and_run_data_check()

        if DATA_CHECK_PASS:
            create_and_run_formal_job()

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

    if not script_pass:
        print(
            'UCFT_V3R2_SOURCE_EQUIVALENT_'
            'R36R4_CANONICAL_KEYWORD_OUTPUT_CONTINUATION=FAILED_SAFE'
        )
        print(
            'FORMAL_JOB_CREATED=%s' % (
                'YES'
                if FORMAL_JOB_CREATED
                else 'NO'
            )
        )
        print(
            'FORMAL_JOB_SUBMITTED=%s' % (
                'YES'
                if FORMAL_JOB_SUBMITTED
                else 'NO'
            )
        )
        print(
            'MDB_SAVED=NO'
        )
        print(
            'SCRIPT_END=NORMAL'
        )
        return

    if not DATA_CHECK_PASS:
        final_result = (
            'DATA_CHECK_FAILED_FORMAL_NOT_SUBMITTED'
        )
    elif FORMAL_COMPLETED:
        final_result = (
            'DATA_CHECK_PASS_FORMAL_COMPLETED'
        )
    else:
        final_result = (
            'DATA_CHECK_PASS_FORMAL_FAILED'
        )

    print(
        'UCFT_V3R2_SOURCE_EQUIVALENT_'
        'R36R4_CANONICAL_KEYWORD_OUTPUT_CONTINUATION=%s' %
        final_result
    )
    print(
        'PHYSICAL_CANONICAL_INPUT_PATH=%s' %
        PHYSICAL_CANONICAL_INPUT_PATH
    )
    print(
        'PHYSICAL_CANONICAL_SIZE=%d' %
        PHYSICAL_INPUT_SIZE
    )
    print(
        'PHYSICAL_CANONICAL_LINES=%d' %
        PHYSICAL_INPUT_LINES
    )
    print(
        'PHYSICAL_CANONICAL_SHA256=%s' %
        PHYSICAL_INPUT_SHA256
    )
    print(
        'R36_DATA_CHECK_STATUS=%s' %
        DATA_CHECK_STATUS
    )
    print(
        'R36_DATA_CHECK_PASS=%s' % (
            'YES'
            if DATA_CHECK_PASS
            else 'NO'
        )
    )
    print(
        'FORMAL_JOB_STATUS=%s' %
        FORMAL_JOB_STATUS
    )
    print(
        'FORMAL_JOB_COMPLETED=%s' % (
            'YES'
            if FORMAL_COMPLETED
            else 'NO'
        )
    )
    print(
        'TARGET_MODEL_MATERIALS_REUSED_FROM_R36R1=YES'
    )
    print(
        'TARGET_MODEL_OUTPUT_AUDITED_VIA_CANONICAL_KEYWORDS=YES'
    )
    print(
        'ARCHITECTURE_COUNTS_UNCHANGED=YES'
    )
    print(
        'MDB_SAVED=NO'
    )
    print(
        'NEXT_STEP=REVIEW_FORMAL_JOB_RESULT_AND_'
        'POSTPROCESS_LOAD_DISPLACEMENT_ENERGY_'
        'CONTACT_AND_DAMAGE'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

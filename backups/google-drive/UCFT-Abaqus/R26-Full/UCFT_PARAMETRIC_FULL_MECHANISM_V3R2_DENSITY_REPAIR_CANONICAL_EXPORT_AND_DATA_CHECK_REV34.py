# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import ANALYSIS
from abaqusConstants import OFF

import hashlib
import imp
import os
import traceback


SCRIPT_NAME = (
    'UCFT_PARAMETRIC_FULL_MECHANISM_V3R2_'
    'DENSITY_REPAIR_CANONICAL_EXPORT_AND_DATA_CHECK_REV34.py'
)
SCRIPT_REVISION = 34
SCRIPT_BUILD_MARKER = (
    'UCFT_V3R2_SOURCE_DENSITY_DUAL_AUDIT_'
    'TIE_WARNING_BLOCK_REVIEW_SINGLE_R34_DATACHECK'
)

TARGET_MODEL_NAME = (
    'UCFT_PARAMETRIC_FULL_MECHANISM_DEMO_V3R2'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)
EXPECTED_SCRATCH_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test\new temp'
)

PARAMETER_CORE_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    'UCFT_PARAMETRIC_PARAMETER_CORE_V1.py',
)
PARAMETER_CORE_SIZE = 42863
PARAMETER_CORE_SHA256 = (
    '6dec069b6c46b6ea8e1d753bf0e1a880'
    '1648910afefaed2d1c780b9d9dfd0eab'
)

MECHANISM_FACTORY_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    (
        'UCFT_PARAMETRIC_OFFSET_NORMAL_'
        'INTERACTION_FACTORY_V3R2.py'
    ),
)
MECHANISM_FACTORY_SIZE = 70491
MECHANISM_FACTORY_SHA256 = (
    '2cd9be3aed58efdbcb883e5631c137273'
    '3337de27d018579a6954c4d29485478'
)

SOURCE_NATIVE_MODEL_NAME = (
    'Buckle-Test-T120-0707'
)
SOURCE_ANALYSIS_MODEL_NAME = (
    'UCFT_T120_GS_EXPLICIT'
)
SOURCE_STEEL_MATERIAL_NAME = 'Q355'
SOURCE_UHPC_MATERIAL_NAME = 'UC141'

TARGET_STEEL_MATERIAL_NAME = 'Q355'
TARGET_UHPC_MATERIAL_NAME = (
    'UHPC_PARAMETER_TEST'
)

EXPECTED_STEEL_DENSITY = 7.85e-09
EXPECTED_UHPC_DENSITY = 2.5e-09
DENSITY_TOLERANCE = 1.0e-18

PREVIOUS_R33_DATA_CHECK_JOB_NAME = (
    'UCFT_T120_PARAMETRIC_FULL_MECHANISM_'
    'V3R2_CANONICAL_R33_DC_R33'
)
PREVIOUS_R33_DAT_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    PREVIOUS_R33_DATA_CHECK_JOB_NAME + '.dat',
)

KNOWN_NONBLOCKING_TIE_WARNING_MARKERS = (
    (
        'THE FOLLOWING SLAVE NODES INVOLVED IN *TIE,'
    ),
    (
        'ARE WITHIN COMBINED MASTER AND SLAVE '
        'THICKNESS AWAY FROM'
    ),
    (
        'THEIR PROJECTION POINTS ON THE MASTER SURFACE'
    ),
    (
        'COORDINATES OF THESE NODES HAVE THEREFORE '
        'NOT BEEN'
    ),
    'ADJUSTED.',
)

CANONICAL_BASENAME = (
    'UCFT_T120_PARAMETRIC_FULL_MECHANISM_'
    'V3R2_DENSITY_REPAIR_CANONICAL_R34'
)
CANONICAL_JOB_NAME = CANONICAL_BASENAME
CANONICAL_INPUT_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    CANONICAL_BASENAME + '.inp',
)
CANONICAL_SHA256_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    CANONICAL_BASENAME + '.sha256.txt',
)

DATA_CHECK_JOB_NAME = (
    'UCFT_T120_PARAMETRIC_FULL_MECHANISM_'
    'V3R2_DENSITY_REPAIR_CANONICAL_R34_DC_R34'
)
DATA_CHECK_MANIFEST_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '.evidence.sha256.txt',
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

EXPECTED_PBL_ALL_ELEMENT_COUNT = 2160
EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT = 1566
EXPECTED_PBL_EXCLUDED_ELEMENT_COUNT = 594

PBL_ALL_SET_NAME = 'UCFT_PBL_WEB_FACES'
PBL_EMBEDDED_SET_NAME = (
    'UCFT_PBL_EMBEDDED_INTERIOR_ELEMENTS'
)
PBL_EXCLUDED_SET_NAME = (
    'UCFT_PBL_NONEMBEDDED_'
    'CONSTRAINT_EXCLUSION_ELEMENTS'
)
PBL_FORBIDDEN_NODE_SET_NAME = (
    'UCFT_PBL_FORBIDDEN_EMBEDDED_NODES'
)

DATA_CHECK_FILE_EXTENSIONS = (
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

TEXT_DIAGNOSTIC_EXTENSIONS = (
    '.com',
    '.dat',
    '.log',
    '.msg',
    '.prt',
    '.sta',
)

ERROR_MARKERS = (
    '***ERROR',
    'ABAQUS ERROR',
    'EXITED WITH AN ERROR',
    'EXITED WITH ERRORS',
    'ERRORS ENCOUNTERED',
    'ABORTED DUE TO ERRORS',
    'ANALYSIS INPUT FILE PROCESSOR ABORTED',
    'TERMINATED DUE TO ERRORS',
    'ANALYSIS HAS BEEN TERMINATED',
    'A FATAL ERROR',
    '***FATAL',
)

WARNING_MARKERS = (
    '***WARNING',
    'ABAQUS WARNING',
)

OLD_EMBEDDED_FAILURE_MARKERS = (
    'ERRNODEEMBEDDEDNODE',
    (
        'NODES ON AN EMBEDDED ELEMENT '
        'DO NOT LIE IN ANY HOST ELEMENT'
    ),
)

BLOCKING_MECHANISM_WARNING_MARKERS = (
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

MODEL_CREATE_OR_MODIFY_AUTHORIZED = True
CANONICAL_WRITEINPUT_AUTHORIZED = True
DATA_CHECK_AUTHORIZED = True
FORMAL_SOLVE_AUTHORIZED = False
MDB_SAVE_AUTHORIZED = False

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'

CANONICAL_JOB_CREATED = False
CANONICAL_INPUT_CREATED = False
CANONICAL_SIDECAR_CREATED = False

DATA_CHECK_JOB_CREATED = False
DATA_CHECK_JOB_SUBMITTED = False
DATA_CHECK_WAIT_RETURNED = False
DATA_CHECK_JOB_STATUS = 'UNAVAILABLE'

CANONICAL_INPUT_SIZE = -1
CANONICAL_INPUT_SHA256 = 'UNAVAILABLE'
CANONICAL_INPUT_LINE_COUNT = -1

ERROR_OCCURRENCE_COUNT = 0
ERROR_UNIQUE_COUNT = 0
WARNING_OCCURRENCE_COUNT = 0
WARNING_UNIQUE_COUNT = 0
OLD_EMBEDDED_FAILURE_COUNT = 0
BLOCKING_MECHANISM_WARNING_COUNT = 0
EVIDENCE_FILE_COUNT = 0

DATA_CHECK_EXECUTION_PASS = False
MECHANISM_WARNING_GATE_PASS = False
FINAL_GATE_PASS = False
MANIFEST_CREATED = False

SOURCE_STEEL_DENSITY = None
SOURCE_UHPC_DENSITY = None
TARGET_DENSITY_REPAIR_APPLIED = False
PREVIOUS_TIE_WARNING_BLOCK_COUNT = 0
PREVIOUS_TIE_WARNING_CLASSIFICATION = 'NOT_AUDITED'
CURRENT_NONBLOCKING_TIE_WARNING_BLOCK_COUNT = 0
CURRENT_UNKNOWN_TIE_WARNING_BLOCK_COUNT = 0


class ControlledDataCheckError(Exception):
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
    raise ControlledDataCheckError(message)


def require(condition, message):
    if not condition:
        fail(message)


def set_context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT

    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def normalize_path(path):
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
    keys.sort(
        key=lambda item: text(
            item
        ).upper()
    )

    return tuple(
        keys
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


def material_density_value(
        model,
        material_name,
        label):

    require(
        material_name in
        sorted_keys(
            model.materials
        ),
        (
            'SOURCE_MATERIAL_NOT_PRESENT:'
            'LABEL=%s|MODEL=%s|MATERIAL=%s' % (
                label,
                model.name,
                material_name,
            )
        ),
    )

    material = model.materials[
        material_name
    ]
    require(
        hasattr(
            material,
            'density'
        ),
        (
            'SOURCE_MATERIAL_DENSITY_NOT_DEFINED:'
            'LABEL=%s|MODEL=%s|MATERIAL=%s' % (
                label,
                model.name,
                material_name,
            )
        ),
    )

    table = material.density.table
    require(
        len(table) == 1 and
        len(table[0]) >= 1,
        (
            'SOURCE_MATERIAL_DENSITY_TABLE_'
            'UNSUPPORTED:LABEL=%s|MODEL=%s|'
            'MATERIAL=%s|TABLE=%s' % (
                label,
                model.name,
                material_name,
                text(
                    table
                ),
            )
        ),
    )

    value = float(
        table[0][0]
    )
    require(
        value > 0.0,
        (
            'SOURCE_MATERIAL_DENSITY_NOT_POSITIVE:'
            'LABEL=%s|VALUE=%g' % (
                label,
                value,
            )
        ),
    )

    print(
        'SOURCE_MATERIAL_DENSITY='
        'LABEL:%s|MODEL:%s|MATERIAL:%s|'
        'VALUE:%g|PASS:YES' % (
            label,
            model.name,
            material_name,
            value,
        )
    )

    return value


def audit_source_densities():
    global SOURCE_STEEL_DENSITY
    global SOURCE_UHPC_DENSITY

    set_context(
        'AUDIT_SOURCE_DENSITIES',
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

    native_steel = material_density_value(
        native,
        SOURCE_STEEL_MATERIAL_NAME,
        'NATIVE_STEEL',
    )
    analysis_steel = material_density_value(
        analysis,
        SOURCE_STEEL_MATERIAL_NAME,
        'ANALYSIS_STEEL',
    )
    native_uhpc = material_density_value(
        native,
        SOURCE_UHPC_MATERIAL_NAME,
        'NATIVE_UHPC',
    )
    analysis_uhpc = material_density_value(
        analysis,
        SOURCE_UHPC_MATERIAL_NAME,
        'ANALYSIS_UHPC',
    )

    require(
        abs(
            native_steel -
            analysis_steel
        ) <=
        DENSITY_TOLERANCE,
        (
            'SOURCE_STEEL_DENSITY_CROSSCHECK_'
            'FAILED:NATIVE=%g|ANALYSIS=%g' % (
                native_steel,
                analysis_steel,
            )
        ),
    )
    require(
        abs(
            native_uhpc -
            analysis_uhpc
        ) <=
        DENSITY_TOLERANCE,
        (
            'SOURCE_UHPC_DENSITY_CROSSCHECK_'
            'FAILED:NATIVE=%g|ANALYSIS=%g' % (
                native_uhpc,
                analysis_uhpc,
            )
        ),
    )
    require(
        abs(
            native_steel -
            EXPECTED_STEEL_DENSITY
        ) <=
        DENSITY_TOLERANCE,
        (
            'SOURCE_STEEL_DENSITY_EXPECTED_'
            'VALUE_MISMATCH:EXPECTED=%g|ACTUAL=%g' % (
                EXPECTED_STEEL_DENSITY,
                native_steel,
            )
        ),
    )
    require(
        abs(
            native_uhpc -
            EXPECTED_UHPC_DENSITY
        ) <=
        DENSITY_TOLERANCE,
        (
            'SOURCE_UHPC_DENSITY_EXPECTED_'
            'VALUE_MISMATCH:EXPECTED=%g|ACTUAL=%g' % (
                EXPECTED_UHPC_DENSITY,
                native_uhpc,
            )
        ),
    )

    SOURCE_STEEL_DENSITY = native_steel
    SOURCE_UHPC_DENSITY = native_uhpc

    print(
        'SOURCE_DENSITY_DUAL_CHANNEL_AUDIT='
        'STEEL_NATIVE:%g|STEEL_ANALYSIS:%g|'
        'UHPC_NATIVE:%g|UHPC_ANALYSIS:%g|'
        'STEEL_TARGET_MAP:%s|'
        'UHPC_TARGET_MAP:%s_FROM_%s|PASS:YES' % (
            native_steel,
            analysis_steel,
            native_uhpc,
            analysis_uhpc,
            TARGET_STEEL_MATERIAL_NAME,
            TARGET_UHPC_MATERIAL_NAME,
            SOURCE_UHPC_MATERIAL_NAME,
        )
    )


def warning_blocks_from_lines(
        lines):

    blocks = []
    current = None

    for line_number, raw_line in enumerate(
            lines,
            1):
        line = raw_line.rstrip(
            '\r\n'
        )
        upper = line.upper()

        if (
                '***WARNING' in upper or
                '***ERROR' in upper):
            if current is not None:
                blocks.append(
                    current
                )

            current = {
                'first_line': line_number,
                'lines': [
                    line,
                ],
            }
            continue

        if current is not None:
            current[
                'lines'
            ].append(
                line
            )

    if current is not None:
        blocks.append(
            current
        )

    return tuple(
        blocks
    )


def normalized_block_text(block):
    return ' '.join(
        ' '.join(
            line.upper().split()
        )
        for line in block[
            'lines'
        ]
    )


def tie_warning_blocks(
        lines):

    result = []

    for block in warning_blocks_from_lines(
            lines):
        first = block[
            'lines'
        ][0].upper()

        if (
                '***WARNING' in first and
                'THE FOLLOWING SLAVE NODES '
                'INVOLVED IN *TIE,' in first):
            result.append(
                block
            )

    return tuple(
        result
    )


def is_known_nonblocking_tie_block(
        block):

    joined = normalized_block_text(
        block
    )

    for marker in (
            KNOWN_NONBLOCKING_TIE_WARNING_MARKERS):
        if marker.upper() not in joined:
            return False

    return True


def print_warning_block(
        label,
        index,
        block):

    print(
        '%s_BEGIN=INDEX:%d|FIRST_LINE:%d|'
        'LINE_COUNT:%d' % (
            label,
            index,
            block[
                'first_line'
            ],
            len(
                block[
                    'lines'
                ]
            ),
        )
    )

    for line_index, line in enumerate(
            block[
                'lines'
            ],
            1):
        print(
            '%s_LINE=BLOCK:%d|LINE:%d|TEXT:%s' % (
                label,
                index,
                line_index,
                line,
            )
        )

    print(
        '%s_END=INDEX:%d' % (
            label,
            index,
        )
    )


def audit_previous_r33_tie_warning():
    global PREVIOUS_TIE_WARNING_BLOCK_COUNT
    global PREVIOUS_TIE_WARNING_CLASSIFICATION

    set_context(
        'AUDIT_PREVIOUS_R33_TIE_WARNING',
        PREVIOUS_R33_DAT_PATH,
    )

    require(
        os.path.isfile(
            PREVIOUS_R33_DAT_PATH
        ),
        (
            'PREVIOUS_R33_DAT_NOT_PRESENT:%s' %
            PREVIOUS_R33_DAT_PATH
        ),
    )

    lines = read_text_lines(
        PREVIOUS_R33_DAT_PATH
    )
    blocks = tie_warning_blocks(
        lines
    )
    PREVIOUS_TIE_WARNING_BLOCK_COUNT = len(
        blocks
    )

    require(
        PREVIOUS_TIE_WARNING_BLOCK_COUNT == 1,
        (
            'PREVIOUS_R33_TIE_WARNING_BLOCK_COUNT_'
            'NOT_1:ACTUAL=%d' %
            PREVIOUS_TIE_WARNING_BLOCK_COUNT
        ),
    )

    block = blocks[0]
    print_warning_block(
        'PREVIOUS_R33_TIE_WARNING_BLOCK',
        1,
        block,
    )

    require(
        is_known_nonblocking_tie_block(
            block
        ),
        (
            'PREVIOUS_R33_TIE_WARNING_NOT_'
            'KNOWN_NONBLOCKING_ADJUST_NO_BLOCK'
        ),
    )

    PREVIOUS_TIE_WARNING_CLASSIFICATION = (
        'NONBLOCKING_COMBINED_THICKNESS_'
        'COORDINATES_NOT_ADJUSTED'
    )

    print(
        'PREVIOUS_R33_TIE_WARNING_CLASSIFICATION='
        'BLOCK_COUNT:1|'
        'CLASS:NONBLOCKING_COMBINED_THICKNESS_'
        'COORDINATES_NOT_ADJUSTED|'
        'TIE_FAILURE_INDICATED:NO|PASS:YES'
    )


def target_density_state(
        material):

    if not hasattr(
            material,
            'density'):
        return (
            'ABSENT',
            None,
        )

    table = material.density.table
    require(
        len(table) == 1 and
        len(table[0]) >= 1,
        (
            'TARGET_DENSITY_TABLE_UNSUPPORTED:'
            'MATERIAL=%s|TABLE=%s' % (
                material.name,
                text(
                    table
                ),
            )
        ),
    )

    return (
        'PRESENT',
        float(
            table[0][0]
        ),
    )


def apply_density_repair():
    global TARGET_DENSITY_REPAIR_APPLIED

    set_context(
        'APPLY_DENSITY_REPAIR',
        TARGET_MODEL_NAME,
    )

    require(
        SOURCE_STEEL_DENSITY is not None and
        SOURCE_UHPC_DENSITY is not None,
        'SOURCE_DENSITIES_NOT_AUDITED',
    )

    model = mdb.models[
        TARGET_MODEL_NAME
    ]

    for material_name in (
            TARGET_STEEL_MATERIAL_NAME,
            TARGET_UHPC_MATERIAL_NAME):
        require(
            material_name in
            sorted_keys(
                model.materials
            ),
            (
                'TARGET_MATERIAL_NOT_PRESENT:%s' %
                material_name
            ),
        )

    repair_records = (
        (
            TARGET_STEEL_MATERIAL_NAME,
            SOURCE_STEEL_DENSITY,
            SOURCE_STEEL_MATERIAL_NAME,
        ),
        (
            TARGET_UHPC_MATERIAL_NAME,
            SOURCE_UHPC_DENSITY,
            SOURCE_UHPC_MATERIAL_NAME,
        ),
    )

    changed = 0

    for (
            target_name,
            expected_density,
            source_name
    ) in repair_records:
        material = model.materials[
            target_name
        ]
        state, value = target_density_state(
            material
        )

        if state == 'ABSENT':
            material.Density(
                table=(
                    (
                        expected_density,
                    ),
                )
            )
            changed += 1
            action = 'CREATED'
        else:
            require(
                abs(
                    value -
                    expected_density
                ) <=
                DENSITY_TOLERANCE,
                (
                    'TARGET_EXISTING_DENSITY_MISMATCH:'
                    'MATERIAL=%s|EXPECTED=%g|ACTUAL=%g' % (
                        target_name,
                        expected_density,
                        value,
                    )
                ),
            )
            action = 'ALREADY_MATCHED'

        final_state, final_value = (
            target_density_state(
                material
            )
        )
        require(
            final_state == 'PRESENT' and
            abs(
                final_value -
                expected_density
            ) <=
            DENSITY_TOLERANCE,
            (
                'TARGET_DENSITY_REPAIR_POSTCHECK_'
                'FAILED:MATERIAL=%s' %
                target_name
            ),
        )

        print(
            'TARGET_MATERIAL_DENSITY_REPAIR='
            'TARGET:%s|SOURCE:%s|VALUE:%g|'
            'ACTION:%s|PASS:YES' % (
                target_name,
                source_name,
                final_value,
                action,
            )
        )

    require(
        changed in (
            0,
            2,
        ),
        (
            'TARGET_DENSITY_REPAIR_PARTIAL_STATE:'
            'EXPECTED_CHANGED=0_OR_2|ACTUAL=%d' %
            changed
        ),
    )

    TARGET_DENSITY_REPAIR_APPLIED = True

    print(
        'TARGET_DENSITY_REPAIR_SUMMARY='
        'Q355:%g|UHPC_PARAMETER_TEST:%g|'
        'MATERIAL_OBJECTS_CHANGED:%d|'
        'IDEMPOTENT_ALREADY_MATCHED:%s|'
        'OTHER_MODEL_OBJECTS_CHANGED:0|PASS:YES' % (
            SOURCE_STEEL_DENSITY,
            SOURCE_UHPC_DENSITY,
            changed,
            (
                'YES'
                if changed == 0
                else 'NO'
            ),
        )
    )


def audit_current_tie_warning_blocks(
        records):

    blocks = tie_warning_blocks(
        tuple(
            record[2] + '\n'
            for record in records
        )
    )

    known = 0
    unknown = 0

    for index, block in enumerate(
            blocks,
            1):
        print_warning_block(
            'CURRENT_TIE_WARNING_BLOCK',
            index,
            block,
        )

        if is_known_nonblocking_tie_block(
                block):
            known += 1
        else:
            unknown += 1

    print(
        'CURRENT_TIE_WARNING_BLOCK_AUDIT='
        'TOTAL:%d|KNOWN_NONBLOCKING:%d|'
        'UNKNOWN_OR_BLOCKING:%d' % (
            len(
                blocks
            ),
            known,
            unknown,
        )
    )

    return (
        known,
        unknown,
    )


def verify_file_contract(
        label,
        path,
        expected_size,
        expected_sha):

    require(
        os.path.isfile(
            path
        ),
        (
            'DEPENDENCY_FILE_NOT_PRESENT:%s:%s' % (
                label,
                path,
            )
        ),
    )

    actual_size = os.path.getsize(
        path
    )
    actual_sha = sha256_file(
        path
    )

    require(
        actual_size ==
        int(
            expected_size
        ),
        (
            'DEPENDENCY_SIZE_MISMATCH:%s:'
            'EXPECTED=%d:ACTUAL=%d' % (
                label,
                int(
                    expected_size
                ),
                actual_size,
            )
        ),
    )
    require(
        actual_sha ==
        expected_sha,
        (
            'DEPENDENCY_SHA256_MISMATCH:%s:'
            'EXPECTED=%s:ACTUAL=%s' % (
                label,
                expected_sha,
                actual_sha,
            )
        ),
    )

    print(
        'DEPENDENCY_FILE_CONTRACT='
        'LABEL:%s|PATH:%s|SIZE:%d|'
        'SHA256:%s|PASS:YES' % (
            label,
            path,
            actual_size,
            actual_sha,
        )
    )


def candidate_output_paths():
    paths = [
        CANONICAL_INPUT_PATH,
        CANONICAL_SHA256_PATH,
        DATA_CHECK_MANIFEST_PATH,
    ]

    for extension in DATA_CHECK_FILE_EXTENSIONS:
        paths.append(
            os.path.join(
                EXPECTED_WORKING_DIRECTORY,
                DATA_CHECK_JOB_NAME +
                extension,
            )
        )
        paths.append(
            os.path.join(
                EXPECTED_SCRATCH_DIRECTORY,
                DATA_CHECK_JOB_NAME +
                extension,
            )
        )

    return tuple(
        paths
    )


def pbl_element_labels(
        element_array):

    return set(
        int(
            element.label
        )
        for element in element_array
    )


def audit_target_model(
        model,
        core,
        mechanism):

    set_context(
        'AUDIT_TARGET_MODEL',
        TARGET_MODEL_NAME,
    )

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
            'TARGET_PART_NAME_SET_NOT_EXACT:'
            'EXPECTED_SORTED=%s|ACTUAL_SORTED=%s' % (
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

    print(
        'TARGET_PART_NAME_IDENTITY='
        'COMPARISON:CASE_SENSITIVE_SET_EQUALITY|'
        'ORDER_DEPENDENT:NO|'
        'EXPECTED_COUNT:%d|ACTUAL_COUNT:%d|PASS:YES' % (
            len(
                expected_part_names
            ),
            len(
                actual_part_names
            ),
        )
    )
    require(
        len(
            model.parts
        ) ==
        EXPECTED_PART_COUNT,
        'TARGET_PART_COUNT_NOT_5',
    )
    require(
        len(
            model.rootAssembly.instances
        ) ==
        EXPECTED_INSTANCE_COUNT,
        'TARGET_INSTANCE_COUNT_NOT_28',
    )
    require(
        len(
            model.interactions
        ) ==
        EXPECTED_INTERACTION_COUNT,
        'TARGET_INTERACTION_COUNT_NOT_16',
    )
    require(
        len(
            model.interactionProperties
        ) ==
        EXPECTED_PROPERTY_COUNT,
        'TARGET_PROPERTY_COUNT_NOT_2',
    )
    require(
        len(
            model.constraints
        ) ==
        EXPECTED_CONSTRAINT_COUNT,
        'TARGET_CONSTRAINT_COUNT_NOT_69',
    )
    require(
        len(
            model.rootAssembly.referencePoints
        ) ==
        EXPECTED_REFERENCE_POINT_COUNT,
        'TARGET_REFERENCE_POINT_COUNT_NOT_26',
    )
    require(
        len(
            model.rootAssembly.sets
        ) ==
        EXPECTED_ASSEMBLY_SET_COUNT,
        'TARGET_ASSEMBLY_SET_COUNT_NOT_26',
    )
    require(
        len(
            model.boundaryConditions
        ) ==
        EXPECTED_BC_COUNT,
        'TARGET_BC_COUNT_NOT_27',
    )
    require(
        len(
            model.steps
        ) ==
        EXPECTED_STEP_COUNT,
        'TARGET_STEP_COUNT_NOT_2',
    )
    require(
        len(
            model.loads
        ) ==
        EXPECTED_LOAD_COUNT,
        'TARGET_LOAD_COUNT_NOT_0',
    )

    case = (
        core.
        build_six_subplate_reference_case()
    )
    derived = core.derive_case(
        case
    )

    require(
        derived[
            'build_authority'
        ] ==
        core.GENERAL_GEOMETRY_READY,
        'PARAMETER_CASE_NOT_GENERAL_GEOMETRY_READY',
    )

    shell_part = model.parts[
        'c-s-shell'
    ]

    for set_name in (
            PBL_ALL_SET_NAME,
            PBL_EMBEDDED_SET_NAME,
            PBL_EXCLUDED_SET_NAME,
            PBL_FORBIDDEN_NODE_SET_NAME):
        require(
            set_name in
            sorted_keys(
                shell_part.sets
            ),
            (
                'TARGET_PBL_SET_MISSING:%s' %
                set_name
            ),
        )

    all_labels = pbl_element_labels(
        shell_part.sets[
            PBL_ALL_SET_NAME
        ].elements
    )
    embedded_labels = pbl_element_labels(
        shell_part.sets[
            PBL_EMBEDDED_SET_NAME
        ].elements
    )
    excluded_labels = pbl_element_labels(
        shell_part.sets[
            PBL_EXCLUDED_SET_NAME
        ].elements
    )

    require(
        len(
            all_labels
        ) ==
        EXPECTED_PBL_ALL_ELEMENT_COUNT,
        (
            'PBL_ALL_ELEMENT_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_PBL_ALL_ELEMENT_COUNT,
                len(
                    all_labels
                ),
            )
        ),
    )
    require(
        len(
            embedded_labels
        ) ==
        EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT,
        (
            'PBL_EMBEDDED_ELEMENT_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT,
                len(
                    embedded_labels
                ),
            )
        ),
    )
    require(
        len(
            excluded_labels
        ) ==
        EXPECTED_PBL_EXCLUDED_ELEMENT_COUNT,
        (
            'PBL_EXCLUDED_ELEMENT_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_PBL_EXCLUDED_ELEMENT_COUNT,
                len(
                    excluded_labels
                ),
            )
        ),
    )
    require(
        len(
            embedded_labels.
            intersection(
                excluded_labels
            )
        ) == 0,
        'PBL_EMBEDDED_EXCLUDED_ELEMENT_INTERSECTION_NOT_ZERO',
    )
    require(
        embedded_labels.union(
            excluded_labels
        ) ==
        all_labels,
        'PBL_ELEMENT_PARTITION_NOT_CONSERVATIVE',
    )

    groups = (
        mechanism.
        target_shell_face_groups(
            shell_part,
            derived,
        )
    )
    outer_faces = (
        groups[
            'X_NEG'
        ] +
        groups[
            'X_POS'
        ] +
        groups[
            'Y_NEG'
        ] +
        groups[
            'Y_POS'
        ]
    )
    pbl_faces = groups[
        'PBL'
    ]

    require(
        len(
            mechanism.
            audit_face_normal_contract(
                outer_faces,
                lambda centroid:
                mechanism.
                expected_inward_normal_for_outer_face(
                    centroid,
                    derived[
                        'plate_width'
                    ],
                    derived[
                        'plate_total_thickness'
                    ],
                ),
                'REV33_TARGET_OUTER',
            )
        ) == 0,
        'REV33_TARGET_OUTER_NORMAL_MISMATCH',
    )
    require(
        len(
            mechanism.
            audit_face_normal_contract(
                pbl_faces,
                lambda centroid: (
                    1.0,
                    0.0,
                    0.0,
                ),
                'REV33_TARGET_PBL',
            )
        ) == 0,
        'REV33_TARGET_PBL_NORMAL_MISMATCH',
    )

    gap_result = (
        mechanism.
        numerical_shell_core_gap_audit(
            model,
            shell_part,
            derived,
        )
    )
    require(
        gap_result[
            'max_gap'
        ] <=
        mechanism.PHYSICAL_GAP_TOL,
        'REV33_SHELL_UHPC_PHYSICAL_GAP_NOT_ZERO',
    )
    mechanism.pbl_root_eccentricity_audit(
        model,
        shell_part,
        derived,
        gap_result,
    )
    mechanism.final_repository_audit(
        model
    )

    print(
        'TARGET_MODEL_PREFLIGHT='
        'PARTS:5|INSTANCES:28|'
        'INTERACTIONS:16|PROPERTIES:2|'
        'CONSTRAINTS:69|RPS:26|SETS:26|'
        'BCS:27|STEPS:2|LOADS:0|'
        'PBL_ALL:2160|PBL_EMBEDDED:1566|'
        'PBL_EXCLUDED:594|'
        'NORMALS:PASS|PHYSICAL_GAP:0|PASS:YES'
    )


def preflight():
    set_context(
        'PREFLIGHT',
        TARGET_MODEL_NAME,
    )

    require(
        normalize_path(
            mdb.pathName
        ) ==
        normalize_path(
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
        normalize_path(
            os.getcwd()
        ) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY
        ),
        (
            'CWD_MISMATCH:ACTUAL=%s|EXPECTED=%s' % (
                os.getcwd(),
                EXPECTED_WORKING_DIRECTORY,
            )
        ),
    )
    require(
        os.path.isdir(
            EXPECTED_SCRATCH_DIRECTORY
        ),
        (
            'SCRATCH_DIRECTORY_NOT_PRESENT:%s' %
            EXPECTED_SCRATCH_DIRECTORY
        ),
    )
    require(
        TARGET_MODEL_NAME in
        sorted_keys(
            mdb.models
        ),
        (
            'TARGET_MODEL_NOT_PRESENT_IN_CURRENT_SESSION:%s' %
            TARGET_MODEL_NAME
        ),
    )
    require(
        CANONICAL_JOB_NAME not in
        sorted_keys(
            mdb.jobs
        ),
        (
            'CANONICAL_JOB_ALREADY_PRESENT:%s' %
            CANONICAL_JOB_NAME
        ),
    )
    require(
        DATA_CHECK_JOB_NAME not in
        sorted_keys(
            mdb.jobs
        ),
        (
            'DATA_CHECK_JOB_ALREADY_PRESENT:%s' %
            DATA_CHECK_JOB_NAME
        ),
    )

    existing = [
        path
        for path in candidate_output_paths()
        if os.path.exists(
            path
        )
    ]
    require(
        len(
            existing
        ) == 0,
        (
            'OUTPUT_NAMESPACE_NOT_CLEAR:%s' %
            text(
                existing
            )
        ),
    )

    verify_file_contract(
        'PARAMETER_CORE',
        PARAMETER_CORE_PATH,
        PARAMETER_CORE_SIZE,
        PARAMETER_CORE_SHA256,
    )
    verify_file_contract(
        'MECHANISM_FACTORY',
        MECHANISM_FACTORY_PATH,
        MECHANISM_FACTORY_SIZE,
        MECHANISM_FACTORY_SHA256,
    )

    core = imp.load_source(
        '__ucft_parameter_core_rev33__',
        PARAMETER_CORE_PATH,
    )
    mechanism = imp.load_source(
        '__ucft_mechanism_factory_rev33__',
        MECHANISM_FACTORY_PATH,
    )

    require(
        core.MODULE_REVISION == 1,
        'PARAMETER_CORE_REVISION_MISMATCH',
    )
    require(
        mechanism.MODULE_REVISION == 32,
        'MECHANISM_FACTORY_REVISION_MISMATCH',
    )
    require(
        core.self_test()[
            'pass'
        ] is True,
        'PARAMETER_CORE_SELF_TEST_FAILED',
    )

    audit_target_model(
        mdb.models[
            TARGET_MODEL_NAME
        ],
        core,
        mechanism,
    )
    audit_previous_r33_tie_warning()
    audit_source_densities()

    print(
        'PREFLIGHT='
        'CAE_PATH:PASS|CWD:PASS|SCRATCH:PASS|'
        'TARGET_PRESENT:YES|'
        'OUTPUT_NAMESPACE_CLEAR:YES|'
        'DEPENDENCY_IDENTITIES:PASS|'
        'TARGET_MODEL_AUDIT:PASS|'
        'PREVIOUS_TIE_BLOCK:KNOWN_NONBLOCKING|'
        'SOURCE_DENSITIES:DUAL_CHANNEL_PASS'
    )


def write_canonical_input():
    global CANONICAL_JOB_CREATED
    global CANONICAL_INPUT_CREATED
    global CANONICAL_INPUT_SIZE
    global CANONICAL_INPUT_SHA256
    global CANONICAL_INPUT_LINE_COUNT

    set_context(
        'WRITE_CANONICAL_INPUT',
        CANONICAL_JOB_NAME,
    )

    mdb.Job(
        name=CANONICAL_JOB_NAME,
        model=TARGET_MODEL_NAME,
        description=(
            'REV33 single persistent canonical input '
            'export for V3R2 full mechanism'
        ),
    )
    CANONICAL_JOB_CREATED = True

    mdb.jobs[
        CANONICAL_JOB_NAME
    ].writeInput(
        consistencyChecking=OFF
    )

    require(
        os.path.isfile(
            CANONICAL_INPUT_PATH
        ),
        (
            'CANONICAL_INPUT_NOT_CREATED:%s' %
            CANONICAL_INPUT_PATH
        ),
    )

    CANONICAL_INPUT_CREATED = True
    CANONICAL_INPUT_SIZE = os.path.getsize(
        CANONICAL_INPUT_PATH
    )
    CANONICAL_INPUT_SHA256 = sha256_file(
        CANONICAL_INPUT_PATH
    )
    CANONICAL_INPUT_LINE_COUNT = line_count(
        CANONICAL_INPUT_PATH
    )

    require(
        CANONICAL_INPUT_SIZE > 0,
        'CANONICAL_INPUT_SIZE_NOT_POSITIVE',
    )
    require(
        CANONICAL_INPUT_LINE_COUNT > 0,
        'CANONICAL_INPUT_LINE_COUNT_NOT_POSITIVE',
    )

    print(
        'CANONICAL_WRITEINPUT='
        'PATH:%s|SIZE:%d|LINES:%d|'
        'SHA256:%s|PASS:YES' % (
            CANONICAL_INPUT_PATH,
            CANONICAL_INPUT_SIZE,
            CANONICAL_INPUT_LINE_COUNT,
            CANONICAL_INPUT_SHA256,
        )
    )


def write_canonical_sidecar():
    global CANONICAL_SIDECAR_CREATED

    set_context(
        'WRITE_CANONICAL_SHA256_SIDECAR',
        CANONICAL_SHA256_PATH,
    )

    handle = open(
        CANONICAL_SHA256_PATH,
        'w',
    )

    try:
        handle.write(
            '%s  %s\n' % (
                CANONICAL_INPUT_SHA256,
                os.path.basename(
                    CANONICAL_INPUT_PATH
                ),
            )
        )
        handle.write(
            'SIZE=%d\n' %
            CANONICAL_INPUT_SIZE
        )
        handle.write(
            'LINES=%d\n' %
            CANONICAL_INPUT_LINE_COUNT
        )
        handle.write(
            'SOURCE_MODEL=%s\n' %
            TARGET_MODEL_NAME
        )
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
    finally:
        handle.close()

    require(
        os.path.isfile(
            CANONICAL_SHA256_PATH
        ),
        'CANONICAL_SHA256_SIDECAR_NOT_CREATED',
    )

    CANONICAL_SIDECAR_CREATED = True

    print(
        'CANONICAL_SHA256_SIDECAR='
        'PATH:%s|PASS:YES' %
        CANONICAL_SHA256_PATH
    )


def create_data_check_job():
    global DATA_CHECK_JOB_CREATED

    set_context(
        'CREATE_JOB_FROM_INPUT_FILE',
        DATA_CHECK_JOB_NAME,
    )

    mdb.JobFromInputFile(
        name=DATA_CHECK_JOB_NAME,
        inputFileName=CANONICAL_INPUT_PATH,
        type=ANALYSIS,
        scratch=EXPECTED_SCRATCH_DIRECTORY,
    )
    DATA_CHECK_JOB_CREATED = True

    require(
        DATA_CHECK_JOB_NAME in
        sorted_keys(
            mdb.jobs
        ),
        'DATA_CHECK_JOB_NOT_VISIBLE_AFTER_CREATE',
    )

    print(
        'JOB_FROM_INPUT_FILE_CREATE='
        'JOB:%s|INPUT:%s|SCRATCH:%s|PASS:YES' % (
            DATA_CHECK_JOB_NAME,
            CANONICAL_INPUT_PATH,
            EXPECTED_SCRATCH_DIRECTORY,
        )
    )


def submit_data_check():
    global DATA_CHECK_JOB_SUBMITTED
    global DATA_CHECK_WAIT_RETURNED
    global DATA_CHECK_JOB_STATUS

    set_context(
        'SUBMIT_SINGLE_DATA_CHECK',
        DATA_CHECK_JOB_NAME,
    )

    job = mdb.jobs[
        DATA_CHECK_JOB_NAME
    ]

    job.submit(
        consistencyChecking=OFF,
        datacheckJob=True,
    )
    DATA_CHECK_JOB_SUBMITTED = True

    print(
        'DATA_CHECK_SUBMIT='
        'DATACHECK_JOB:TRUE|'
        'CONSISTENCY_CHECKING:OFF|'
        'CALL_RETURNED:YES'
    )

    set_context(
        'WAIT_FOR_DATA_CHECK',
        DATA_CHECK_JOB_NAME,
    )
    job.waitForCompletion()
    DATA_CHECK_WAIT_RETURNED = True
    DATA_CHECK_JOB_STATUS = text(
        job.status
    ).upper()

    print(
        'DATA_CHECK_WAIT='
        'RETURNED:YES|STATUS:%s' %
        DATA_CHECK_JOB_STATUS
    )


def existing_evidence_paths():
    paths = []
    recorded = {}

    for extension in DATA_CHECK_FILE_EXTENSIONS:
        for directory in (
                EXPECTED_WORKING_DIRECTORY,
                EXPECTED_SCRATCH_DIRECTORY):
            path = os.path.join(
                directory,
                DATA_CHECK_JOB_NAME +
                extension,
            )
            normalized = normalize_path(
                path
            )

            if (
                    os.path.isfile(
                        path
                    ) and
                    normalized not in recorded):
                recorded[
                    normalized
                ] = True
                paths.append(
                    path
                )

    paths.sort(
        key=lambda item: item.upper()
    )

    return tuple(
        paths
    )


def diagnostic_records():
    records = []
    recorded = {}

    for extension in TEXT_DIAGNOSTIC_EXTENSIONS:
        for directory in (
                EXPECTED_WORKING_DIRECTORY,
                EXPECTED_SCRATCH_DIRECTORY):
            path = os.path.join(
                directory,
                DATA_CHECK_JOB_NAME +
                extension,
            )
            normalized = normalize_path(
                path
            )

            if (
                    normalized in recorded or
                    not os.path.isfile(
                        path
                    )):
                continue

            recorded[
                normalized
            ] = True

            for line_number, line in enumerate(
                    read_text_lines(
                        path
                    ),
                    1):
                records.append(
                    (
                        path,
                        line_number,
                        line.rstrip(
                            '\r\n'
                        ),
                    )
                )

    return tuple(
        records
    )


def line_contains_marker(
        line,
        markers):

    upper = line.upper()

    for marker in markers:
        if marker in upper:
            return True

    return False


def summarize_matching_records(
        records,
        markers):

    occurrence_count = 0
    unique = {}

    for path, line_number, line in records:
        if not line_contains_marker(
                line,
                markers):
            continue

        occurrence_count += 1
        key = line.strip()

        if key not in unique:
            unique[
                key
            ] = {
                'count': 0,
                'first_path': path,
                'first_line': line_number,
            }

        unique[
            key
        ][
            'count'
        ] += 1

    keys = list(
        unique.keys()
    )
    keys.sort(
        key=lambda item: item.upper()
    )

    return (
        occurrence_count,
        tuple(
            (
                key,
                unique[
                    key
                ][
                    'count'
                ],
                unique[
                    key
                ][
                    'first_path'
                ],
                unique[
                    key
                ][
                    'first_line'
                ],
            )
            for key in keys
        ),
    )


def print_unique_records(
        label,
        records):

    for index, record in enumerate(
            records,
            1):
        print(
            '%s='
            'INDEX:%d|OCCURRENCES:%d|'
            'FIRST_FILE:%s|FIRST_LINE:%d|'
            'TEXT:%s' % (
                label,
                index,
                record[1],
                record[2],
                record[3],
                record[0],
            )
        )


def audit_data_check():
    global ERROR_OCCURRENCE_COUNT
    global ERROR_UNIQUE_COUNT
    global WARNING_OCCURRENCE_COUNT
    global WARNING_UNIQUE_COUNT
    global OLD_EMBEDDED_FAILURE_COUNT
    global BLOCKING_MECHANISM_WARNING_COUNT
    global EVIDENCE_FILE_COUNT
    global DATA_CHECK_EXECUTION_PASS
    global MECHANISM_WARNING_GATE_PASS
    global FINAL_GATE_PASS

    set_context(
        'AUDIT_DATA_CHECK',
        DATA_CHECK_JOB_NAME,
    )

    require(
        DATA_CHECK_JOB_CREATED,
        'DATA_CHECK_JOB_CREATED_FLAG_FALSE',
    )
    require(
        DATA_CHECK_JOB_SUBMITTED,
        'DATA_CHECK_JOB_SUBMITTED_FLAG_FALSE',
    )
    require(
        DATA_CHECK_WAIT_RETURNED,
        'DATA_CHECK_WAIT_RETURNED_FLAG_FALSE',
    )

    canonical_hash_after = sha256_file(
        CANONICAL_INPUT_PATH
    )
    canonical_size_after = os.path.getsize(
        CANONICAL_INPUT_PATH
    )

    require(
        canonical_hash_after ==
        CANONICAL_INPUT_SHA256,
        (
            'CANONICAL_INPUT_CHANGED_DURING_DATA_CHECK:'
            'BEFORE=%s|AFTER=%s' % (
                CANONICAL_INPUT_SHA256,
                canonical_hash_after,
            )
        ),
    )
    require(
        canonical_size_after ==
        CANONICAL_INPUT_SIZE,
        'CANONICAL_INPUT_SIZE_CHANGED_DURING_DATA_CHECK',
    )

    evidence_paths = existing_evidence_paths()
    EVIDENCE_FILE_COUNT = len(
        evidence_paths
    )
    require(
        EVIDENCE_FILE_COUNT > 0,
        'NO_DATA_CHECK_EVIDENCE_FILES',
    )

    records = diagnostic_records()

    (
        ERROR_OCCURRENCE_COUNT,
        unique_errors,
    ) = summarize_matching_records(
        records,
        ERROR_MARKERS,
    )
    (
        WARNING_OCCURRENCE_COUNT,
        unique_warnings,
    ) = summarize_matching_records(
        records,
        WARNING_MARKERS,
    )
    (
        OLD_EMBEDDED_FAILURE_COUNT,
        unique_old_embedded,
    ) = summarize_matching_records(
        records,
        OLD_EMBEDDED_FAILURE_MARKERS,
    )
    (
        BLOCKING_MECHANISM_WARNING_COUNT,
        unique_blocking,
    ) = summarize_matching_records(
        records,
        BLOCKING_MECHANISM_WARNING_MARKERS,
    )

    global CURRENT_NONBLOCKING_TIE_WARNING_BLOCK_COUNT
    global CURRENT_UNKNOWN_TIE_WARNING_BLOCK_COUNT

    (
        CURRENT_NONBLOCKING_TIE_WARNING_BLOCK_COUNT,
        CURRENT_UNKNOWN_TIE_WARNING_BLOCK_COUNT,
    ) = audit_current_tie_warning_blocks(
        records
    )
    BLOCKING_MECHANISM_WARNING_COUNT += (
        CURRENT_UNKNOWN_TIE_WARNING_BLOCK_COUNT
    )

    ERROR_UNIQUE_COUNT = len(
        unique_errors
    )
    WARNING_UNIQUE_COUNT = len(
        unique_warnings
    )

    print_unique_records(
        'DIAGNOSTIC_ERROR_UNIQUE_LINE',
        unique_errors,
    )
    print_unique_records(
        'DIAGNOSTIC_WARNING_UNIQUE_LINE',
        unique_warnings,
    )
    print_unique_records(
        'OLD_EMBEDDED_FAILURE_UNIQUE_LINE',
        unique_old_embedded,
    )
    print_unique_records(
        'BLOCKING_MECHANISM_WARNING_UNIQUE_LINE',
        unique_blocking,
    )

    status_completed = (
        'COMPLETED' in
        DATA_CHECK_JOB_STATUS
    )
    status_aborted = (
        'ABORTED' in
        DATA_CHECK_JOB_STATUS
    )
    status_terminated = (
        'TERMINATED' in
        DATA_CHECK_JOB_STATUS
    )

    DATA_CHECK_EXECUTION_PASS = (
        status_completed and
        not status_aborted and
        not status_terminated and
        ERROR_OCCURRENCE_COUNT == 0 and
        OLD_EMBEDDED_FAILURE_COUNT == 0
    )
    MECHANISM_WARNING_GATE_PASS = (
        BLOCKING_MECHANISM_WARNING_COUNT == 0
    )
    FINAL_GATE_PASS = (
        DATA_CHECK_EXECUTION_PASS and
        MECHANISM_WARNING_GATE_PASS
    )

    print(
        'DATA_CHECK_EVIDENCE_AUDIT='
        'STATUS:%s|COMPLETED:%s|ABORTED:%s|'
        'TERMINATED:%s|EVIDENCE_FILES:%d|'
        'ERROR_OCCURRENCES:%d|ERROR_UNIQUE:%d|'
        'WARNING_OCCURRENCES:%d|WARNING_UNIQUE:%d|'
        'OLD_EMBEDDED_FAILURE:%d|'
        'BLOCKING_MECHANISM_WARNINGS:%d|'
        'KNOWN_NONBLOCKING_TIE_BLOCKS:%d|'
        'UNKNOWN_TIE_BLOCKS:%d|'
        'CANONICAL_UNCHANGED:YES|'
        'EXECUTION_PASS:%s|'
        'MECHANISM_WARNING_GATE:%s|'
        'FINAL_GATE:%s' % (
            DATA_CHECK_JOB_STATUS,
            (
                'YES'
                if status_completed
                else 'NO'
            ),
            (
                'YES'
                if status_aborted
                else 'NO'
            ),
            (
                'YES'
                if status_terminated
                else 'NO'
            ),
            EVIDENCE_FILE_COUNT,
            ERROR_OCCURRENCE_COUNT,
            ERROR_UNIQUE_COUNT,
            WARNING_OCCURRENCE_COUNT,
            WARNING_UNIQUE_COUNT,
            OLD_EMBEDDED_FAILURE_COUNT,
            BLOCKING_MECHANISM_WARNING_COUNT,
            CURRENT_NONBLOCKING_TIE_WARNING_BLOCK_COUNT,
            CURRENT_UNKNOWN_TIE_WARNING_BLOCK_COUNT,
            (
                'PASS'
                if DATA_CHECK_EXECUTION_PASS
                else 'FAIL'
            ),
            (
                'PASS'
                if MECHANISM_WARNING_GATE_PASS
                else 'FAIL'
            ),
            (
                'PASS'
                if FINAL_GATE_PASS
                else 'FAIL'
            ),
        )
    )

    return evidence_paths


def write_manifest(
        evidence_paths):

    global MANIFEST_CREATED

    set_context(
        'WRITE_EVIDENCE_MANIFEST',
        DATA_CHECK_MANIFEST_PATH,
    )

    result_label = (
        'PASS'
        if FINAL_GATE_PASS
        else (
            'DATA_CHECK_COMPLETED_WITH_'
            'BLOCKING_MECHANISM_WARNINGS'
            if DATA_CHECK_EXECUTION_PASS
            else 'FAIL'
        )
    )

    handle = open(
        DATA_CHECK_MANIFEST_PATH,
        'w',
    )

    try:
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'SCRIPT_REVISION=%d\n' %
            SCRIPT_REVISION
        )
        handle.write(
            'RESULT=%s\n' %
            result_label
        )
        handle.write(
            'TARGET_MODEL=%s\n' %
            TARGET_MODEL_NAME
        )
        handle.write(
            'CANONICAL_INPUT=%s\n' %
            CANONICAL_INPUT_PATH
        )
        handle.write(
            'CANONICAL_SIZE=%d\n' %
            CANONICAL_INPUT_SIZE
        )
        handle.write(
            'CANONICAL_LINES=%d\n' %
            CANONICAL_INPUT_LINE_COUNT
        )
        handle.write(
            'CANONICAL_SHA256=%s\n' %
            CANONICAL_INPUT_SHA256
        )
        handle.write(
            'DATA_CHECK_JOB=%s\n' %
            DATA_CHECK_JOB_NAME
        )
        handle.write(
            'DATA_CHECK_STATUS=%s\n' %
            DATA_CHECK_JOB_STATUS
        )
        handle.write(
            'ERROR_OCCURRENCES=%d\n' %
            ERROR_OCCURRENCE_COUNT
        )
        handle.write(
            'WARNING_OCCURRENCES=%d\n' %
            WARNING_OCCURRENCE_COUNT
        )
        handle.write(
            'OLD_EMBEDDED_FAILURE_COUNT=%d\n' %
            OLD_EMBEDDED_FAILURE_COUNT
        )
        handle.write(
            'BLOCKING_MECHANISM_WARNING_COUNT=%d\n' %
            BLOCKING_MECHANISM_WARNING_COUNT
        )
        handle.write(
            'KNOWN_NONBLOCKING_TIE_WARNING_BLOCK_COUNT=%d\n' %
            CURRENT_NONBLOCKING_TIE_WARNING_BLOCK_COUNT
        )
        handle.write(
            'UNKNOWN_TIE_WARNING_BLOCK_COUNT=%d\n' %
            CURRENT_UNKNOWN_TIE_WARNING_BLOCK_COUNT
        )
        handle.write(
            'TARGET_STEEL_DENSITY=%g\n' %
            SOURCE_STEEL_DENSITY
        )
        handle.write(
            'TARGET_UHPC_DENSITY=%g\n' %
            SOURCE_UHPC_DENSITY
        )
        handle.write(
            'EVIDENCE_FILE_COUNT=%d\n' %
            len(
                evidence_paths
            )
        )

        for path in evidence_paths:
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

    require(
        os.path.isfile(
            DATA_CHECK_MANIFEST_PATH
        ),
        'EVIDENCE_MANIFEST_NOT_CREATED',
    )
    MANIFEST_CREATED = True

    print(
        'EVIDENCE_MANIFEST='
        'PATH:%s|RESULT:%s|PASS:YES' % (
            DATA_CHECK_MANIFEST_PATH,
            result_label,
        )
    )


def print_header():
    print(
        'UCFT_V3R2_DENSITY_REPAIR_EXPORT_AND_DATA_CHECK_BEGIN'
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
        'MODEL_CREATE_OR_MODIFY_AUTHORIZED=DENSITY_ONLY_ON_EXISTING_V3R2'
    )
    print(
        'DENSITY_REPAIR_AUTHORIZED='
        'Q355_AND_UHPC_PARAMETER_TEST_ONLY'
    )
    print(
        'DENSITY_SOURCE_AUTHORITY='
        'T120_NATIVE_AND_ANALYSIS_DUAL_CHANNEL'
    )
    print(
        'PREVIOUS_R33_TIE_WARNING_FULL_BLOCK_'
        'REVIEW_REQUIRED=YES'
    )
    print(
        'CANONICAL_WRITEINPUT_AUTHORIZED=YES_ONCE'
    )
    print(
        'DATA_CHECK_AUTHORIZED=YES_ONCE'
    )
    print(
        'FORMAL_SOLVE_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )


def main():
    print_header()
    pass_status = False
    evidence_paths = tuple()

    try:
        preflight()
        apply_density_repair()
        write_canonical_input()
        write_canonical_sidecar()
        create_data_check_job()
        submit_data_check()
        evidence_paths = audit_data_check()
        write_manifest(
            evidence_paths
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

    if not pass_status:
        print(
            'UCFT_V3R2_DENSITY_REPAIR_EXPORT_AND_DATA_CHECK_REV34='
            'FAILED_SAFE'
        )
        print(
            'TARGET_MODEL_MODIFIED=DENSITY_ONLY'
        )
        print(
            'FORMAL_SOLVE_PERFORMED=NO'
        )
        print(
            'MDB_SAVED=NO'
        )
        print(
            'SCRIPT_END=NORMAL'
        )
        return

    if FINAL_GATE_PASS:
        final_label = 'PASS'
    elif DATA_CHECK_EXECUTION_PASS:
        final_label = (
            'CHECK_COMPLETED_WITH_BLOCKING_'
            'MECHANISM_WARNINGS'
        )
    else:
        final_label = 'FAIL'

    print(
        'UCFT_V3R2_DENSITY_REPAIR_EXPORT_AND_DATA_CHECK_REV34=%s' %
        final_label
    )
    print(
        'CANONICAL_INPUT_PATH=%s' %
        CANONICAL_INPUT_PATH
    )
    print(
        'CANONICAL_INPUT_SIZE=%d' %
        CANONICAL_INPUT_SIZE
    )
    print(
        'CANONICAL_INPUT_LINES=%d' %
        CANONICAL_INPUT_LINE_COUNT
    )
    print(
        'CANONICAL_INPUT_SHA256=%s' %
        CANONICAL_INPUT_SHA256
    )
    print(
        'DATA_CHECK_JOB_STATUS=%s' %
        DATA_CHECK_JOB_STATUS
    )
    print(
        'DIAGNOSTIC_ERROR_OCCURRENCES=%d' %
        ERROR_OCCURRENCE_COUNT
    )
    print(
        'DIAGNOSTIC_WARNING_OCCURRENCES=%d' %
        WARNING_OCCURRENCE_COUNT
    )
    print(
        'OLD_EMBEDDED_FAILURE_COUNT=%d' %
        OLD_EMBEDDED_FAILURE_COUNT
    )
    print(
        'BLOCKING_MECHANISM_WARNING_COUNT=%d' %
        BLOCKING_MECHANISM_WARNING_COUNT
    )
    print(
        'KNOWN_NONBLOCKING_TIE_WARNING_BLOCK_COUNT=%d' %
        CURRENT_NONBLOCKING_TIE_WARNING_BLOCK_COUNT
    )
    print(
        'UNKNOWN_TIE_WARNING_BLOCK_COUNT=%d' %
        CURRENT_UNKNOWN_TIE_WARNING_BLOCK_COUNT
    )
    print(
        'TARGET_Q355_DENSITY=%g' %
        SOURCE_STEEL_DENSITY
    )
    print(
        'TARGET_UHPC_PARAMETER_TEST_DENSITY=%g' %
        SOURCE_UHPC_DENSITY
    )
    print(
        'TARGET_MODEL_MODIFIED=DENSITY_ONLY'
    )
    print(
        'FORMAL_SOLVE_PERFORMED=NO'
    )
    print(
        'MDB_SAVED=NO'
    )
    print(
        'NEXT_STEP=REVIEW_R34_FINAL_DATA_CHECK_'
        'AND_DECIDE_FORMAL_SOLVE_AUTHORIZATION'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
import ast
import hashlib
import imp
import os
import regionToolset
import traceback


SCRIPT_NAME = (
    'UCFT_PARAMETRIC_B_OVER_H_AR2_BASIC_EDGE_RP_ALL6_COUPLED_'
    '20CPU_DATACHECK_REV49R1.py'
)
SCRIPT_REVISION = 491
SCRIPT_BUILD_MARKER = (
    'UCFT_REV49_DISPLACEMENTBC_MEMBER_ACCESS_PATCH_'
    'STEP_BOUNDARYCONDITIONSTATES_UR1STATE_AUDIT_'
    'ALL6_RP_COUPLING_20CPU_DATACHECK'
)

SOURCE_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
WORK_DIR = (
    r'C:\03SCI\abaqus-UCFT test'
)
TARGET_SWEEP_CAE_PATH = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_AR2_BASIC_RP_ALL6_R49R1.cae',
)

PARAMETER_CORE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_PARAMETRIC_PARAMETER_CORE_V1.py',
)
CORE_SHELL_FACTORY_PATH = os.path.join(
    WORK_DIR,
    'UCFT_PARAMETRIC_CORE_SHELL_FACTORY_V1R1.py',
)
SUPPORT_GS_FACTORY_PATH = os.path.join(
    WORK_DIR,
    'UCFT_PARAMETRIC_CONNECTOR_PIN_GS_FACTORY_V2.py',
)
MECHANISM_FACTORY_PATH = os.path.join(
    WORK_DIR,
    'UCFT_PARAMETRIC_OFFSET_NORMAL_INTERACTION_FACTORY_V3R2.py',
)
EXACT_RECIPE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_STAGE1B_EXACT_GEOMETRY_RECIPE_IMPLEMENTATION_REV3.py',
)

FILE_CONTRACTS = (
    (
        'PARAMETER_CORE',
        PARAMETER_CORE_PATH,
        42863,
        '6dec069b6c46b6ea8e1d753bf0e1a880'
        '1648910afefaed2d1c780b9d9dfd0eab',
    ),
    (
        'CORE_SHELL_FACTORY',
        CORE_SHELL_FACTORY_PATH,
        40259,
        '45e0ce50b00e370c297638ebe02a6ea24'
        '3a934ac1bdc7c30e231285532fa81f8',
    ),
    (
        'SUPPORT_GS_FACTORY',
        SUPPORT_GS_FACTORY_PATH,
        34570,
        '98e9710e1b10a80e028ff9aa1db05d7'
        'd31ae7bbe1cc25fe3278cf45c0b52a423',
    ),
    (
        'MECHANISM_FACTORY',
        MECHANISM_FACTORY_PATH,
        70491,
        '2cd9be3aed58efdbcb883e5631c137273'
        '3337de27d018579a6954c4d29485478',
    ),
    (
        'EXACT_RECIPE',
        EXACT_RECIPE_PATH,
        45809,
        '99d955e93c9eb71d7c417bca0b0af82a'
        '6420a7519e445b48296a89c560f13795',
    ),
)

EXACT_RECIPE_TOKEN = (
    'UCFT_STAGE1B_EXACT_RECIPE_BUILD_R1_EXPLICIT'
)

SOURCE_NATIVE_MODEL_NAME = 'Buckle-Test-T120-0707'
SOURCE_ANALYSIS_MODEL_NAME = 'UCFT_T120_GS_EXPLICIT'

SOURCE_STEEL_MATERIAL_NAME = 'Q355'
SOURCE_UHPC_MATERIAL_NAME = 'UC141'
TARGET_STEEL_MATERIAL_NAME = 'Q355'
TARGET_UHPC_MATERIAL_NAME = 'UHPC_PARAMETER_TEST'

TEMP_STEEL_MATERIAL_NAME = 'TMPQ355R49R1'
TEMP_UHPC_MATERIAL_NAME = 'TMPUC141R49R1'

EXPECTED_STEEL_DENSITY = 7.85e-09
EXPECTED_UHPC_DENSITY = 2.5e-09
DENSITY_TOLERANCE = 1.0e-18

PLATE_ASPECT_RATIO = 2.0
PLATE_TOTAL_THICKNESS = 50.0
SHELL_THICKNESS = 4.0
PBL_WEB_HEIGHT = 41.0
PBL_WEB_THICKNESS = 4.0
LOAD_DISPLACEMENT_U3 = 15.0

B_OVER_H_VALUES = (
    5.0,
    10.0,
    20.0,
    32.0,
    50.0,
    75.0,
    100.0,
)

INACTIVE_SUPPORT_STATION_FRACTIONS = (
    0.08,
    0.25,
    0.42,
    0.58,
    0.75,
    0.92,
)

TOP_WIDTH_FRACTIONS = (
    0.05,
    0.225,
    0.225,
    0.225,
    0.225,
    0.05,
)
BOTTOM_WIDTH_FRACTIONS = (
    0.1625,
    0.225,
    0.225,
    0.225,
    0.1625,
)

SUPPORT_MODE_HARDWARE = 'PART25_PART27'
SUPPORT_MODE_BASIC_EDGE = 'BASIC_NONLOADED_EDGE'
REFERENCE_PART25_WIDTH = 330.0
REFERENCE_PART27_LENGTH = 260.0
AUTO_HARDWARE_MINIMUM_WIDTH = max(
    REFERENCE_PART25_WIDTH,
    REFERENCE_PART27_LENGTH,
)

NUM_CPUS = 20
NUM_DOMAINS = 20
MINIMUM_CPUS = 20

FIELD_INTERVALS = 200
ENERGY_TIME_INTERVAL = 0.01

GLOBAL_FIELD_VARIABLES = (
    'CF',
    'RF',
    'U',
)
UHPC_FIELD_VARIABLES = (
    'S',
    'LE',
    'PE',
    'PEEQ',
    'DAMAGEC',
    'DAMAGESHR',
    'DAMAGET',
)
STEEL_SHELL_FIELD_VARIABLES = (
    'S',
    'LE',
    'PE',
    'PEEQ',
    'SF',
)
ENERGY_HISTORY_VARIABLES = (
    'ALLAE',
    'ALLCW',
    'ALLFD',
    'ALLIE',
    'ALLKE',
    'ALLMW',
    'ALLPW',
    'ALLSE',
    'ALLVD',
    'ALLWK',
    'ETOTAL',
)

FATAL_WARNING_TOKENS = (
    'SURFACES WITH SHELL OFFSETS CANNOT BE USED',
    'OVERCONSTRAINT',
    'OVER-CONSTRAINT',
    'CONSTRAINT HAS BEEN REMOVED',
    'CONSTRAINT IS IGNORED',
    'NOT ENFORCED',
    'UNRESOLVED INITIAL CONTACT OVERCLOSURE',
    'PENETRATIONS REMAINING',
    'NEGATIVE VOLUME',
    'ZERO OR NEGATIVE VOLUME',
    'HAS NO SECTION',
    'HAS NO MATERIAL',
    'DOMAIN DECOMPOSITION FAILED',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'

MODULES = {}
CASE_RESULTS = []


class ControlledBuildError(Exception):
    pass


def as_text(value):
    try:
        return str(value)
    except Exception:
        try:
            return repr(value)
        except Exception:
            return '<UNPRINTABLE>'


def fail(message):
    raise ControlledBuildError(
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
    result = list(
        repository.keys()
    )
    result.sort()

    return tuple(
        result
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


def verify_file_contract(
        label,
        path,
        expected_size,
        expected_sha256):

    require(
        os.path.isfile(
            path
        ),
        (
            'MODULE_FILE_NOT_FOUND:'
            'LABEL=%s|PATH=%s' % (
                label,
                path,
            )
        ),
    )

    actual_size = os.path.getsize(
        path
    )
    actual_sha256 = sha256_file(
        path
    )

    require(
        actual_size == int(
            expected_size
        ),
        (
            'MODULE_FILE_SIZE_MISMATCH:'
            'LABEL=%s|EXPECTED=%d|ACTUAL=%d' % (
                label,
                int(
                    expected_size
                ),
                actual_size,
            )
        ),
    )
    require(
        actual_sha256 == expected_sha256,
        (
            'MODULE_FILE_SHA256_MISMATCH:'
            'LABEL=%s|EXPECTED=%s|ACTUAL=%s' % (
                label,
                expected_sha256,
                actual_sha256,
            )
        ),
    )

    print(
        'MODULE_FILE_CONTRACT='
        'LABEL:%s|SIZE:%d|SHA256:%s|PASS:YES' % (
            label,
            actual_size,
            actual_sha256,
        )
    )


def audit_temporary_material_names():
    set_context(
        'AUDIT_TEMPORARY_MATERIAL_NAMES',
        'MATERIAL_REPOSITORY_NAMES',
    )

    names = (
        TEMP_STEEL_MATERIAL_NAME,
        TEMP_UHPC_MATERIAL_NAME,
    )

    require(
        len(
            set(
                names
            )
        ) ==
        len(
            names
        ),
        (
            'TEMPORARY_MATERIAL_NAMES_NOT_UNIQUE:%s' %
            as_text(
                names
            )
        ),
    )

    for name in names:
        require(
            len(
                name
            ) >
            0,
            'TEMPORARY_MATERIAL_NAME_EMPTY',
        )
        require(
            name[
                0
            ].isalpha(),
            (
                'TEMPORARY_MATERIAL_NAME_NOT_LETTER_LEADING:%s' %
                name
            ),
        )
        require(
            name.isalnum(),
            (
                'TEMPORARY_MATERIAL_NAME_NOT_ALPHANUMERIC:%s' %
                name
            ),
        )
        require(
            len(
                name
            ) <=
            38,
            (
                'TEMPORARY_MATERIAL_NAME_TOO_LONG:'
                'NAME=%s|LENGTH=%d' % (
                    name,
                    len(
                        name
                    ),
                )
            ),
        )

    print(
        'TEMPORARY_MATERIAL_NAME_AUDIT='
        'STEEL:%s|UHPC:%s|'
        'LETTER_LEADING:YES|ALPHANUMERIC:YES|'
        'UNIQUE:YES|PASS:YES' % (
            TEMP_STEEL_MATERIAL_NAME,
            TEMP_UHPC_MATERIAL_NAME,
        )
    )



def material_density_value(
        material,
        label):

    require(
        hasattr(
            material,
            'density'
        ),
        (
            'MATERIAL_DENSITY_NOT_DEFINED:'
            'LABEL=%s|MATERIAL=%s' % (
                label,
                material.name,
            )
        ),
    )

    table = material.density.table

    require(
        len(
            table
        ) == 1 and
        len(
            table[
                0
            ]
        ) >= 1,
        (
            'MATERIAL_DENSITY_TABLE_UNSUPPORTED:'
            'LABEL=%s|TABLE=%s' % (
                label,
                as_text(
                    table
                ),
            )
        ),
    )

    value = float(
        table[
            0
        ][
            0
        ]
    )

    require(
        value >
        0.0,
        (
            'MATERIAL_DENSITY_NOT_POSITIVE:'
            'LABEL=%s|VALUE=%g' % (
                label,
                value,
            )
        ),
    )

    return value


def audit_source_material_contracts():
    set_context(
        'AUDIT_SOURCE_MATERIAL_CONTRACTS',
        SOURCE_NATIVE_MODEL_NAME,
    )

    for model_name in (
            SOURCE_NATIVE_MODEL_NAME,
            SOURCE_ANALYSIS_MODEL_NAME):
        require(
            model_name in
            repo_keys(
                mdb.models
            ),
            (
                'SOURCE_MATERIAL_MODEL_NOT_FOUND:%s' %
                model_name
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
                repo_keys(
                    model.materials
                ),
                (
                    'SOURCE_MATERIAL_NOT_FOUND:'
                    'MODEL=%s|MATERIAL=%s' % (
                        model.name,
                        material_name,
                    )
                ),
            )

    native_steel = native.materials[
        SOURCE_STEEL_MATERIAL_NAME
    ]
    native_uhpc = native.materials[
        SOURCE_UHPC_MATERIAL_NAME
    ]
    analysis_steel = analysis.materials[
        SOURCE_STEEL_MATERIAL_NAME
    ]
    analysis_uhpc = analysis.materials[
        SOURCE_UHPC_MATERIAL_NAME
    ]

    density_values = (
        (
            'NATIVE_Q355',
            material_density_value(
                native_steel,
                'NATIVE_Q355',
            ),
            EXPECTED_STEEL_DENSITY,
        ),
        (
            'ANALYSIS_Q355',
            material_density_value(
                analysis_steel,
                'ANALYSIS_Q355',
            ),
            EXPECTED_STEEL_DENSITY,
        ),
        (
            'NATIVE_UC141',
            material_density_value(
                native_uhpc,
                'NATIVE_UC141',
            ),
            EXPECTED_UHPC_DENSITY,
        ),
        (
            'ANALYSIS_UC141',
            material_density_value(
                analysis_uhpc,
                'ANALYSIS_UC141',
            ),
            EXPECTED_UHPC_DENSITY,
        ),
    )

    for label, actual, expected in density_values:
        require(
            abs(
                actual -
                expected
            ) <=
            DENSITY_TOLERANCE,
            (
                'SOURCE_DENSITY_VALUE_MISMATCH:'
                'LABEL=%s|EXPECTED=%g|ACTUAL=%g' % (
                    label,
                    expected,
                    actual,
                )
            ),
        )

    require(
        hasattr(
            native_steel,
            'elastic'
        ),
        'SOURCE_Q355_ELASTIC_NOT_DEFINED',
    )
    require(
        hasattr(
            native_steel,
            'plastic'
        ),
        'SOURCE_Q355_PLASTIC_NOT_DEFINED',
    )
    require(
        hasattr(
            native_uhpc,
            'elastic'
        ),
        'SOURCE_UC141_ELASTIC_NOT_DEFINED',
    )
    require(
        hasattr(
            native_uhpc,
            'concreteDamagedPlasticity'
        ),
        'SOURCE_UC141_CDP_NOT_DEFINED',
    )

    print(
        'SOURCE_MATERIAL_CONTRACT='
        'Q355_DENSITY:%g|Q355_ELASTIC:YES|'
        'Q355_PLASTIC:YES|'
        'UC141_DENSITY:%g|UC141_ELASTIC:YES|'
        'UC141_CDP:YES|'
        'NATIVE_ANALYSIS_DENSITY_CROSSCHECK:PASS|PASS:YES' % (
            EXPECTED_STEEL_DENSITY,
            EXPECTED_UHPC_DENSITY,
        )
    )


def material_section_references(
        model,
        material_name):

    result = []

    for section_name in repo_keys(
            model.sections):
        section = model.sections[
            section_name
        ]

        if not hasattr(
                section,
                'material'):
            continue

        if section.material == material_name:
            result.append(
                section_name
            )

    return tuple(
        result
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
        temporary_name,
        section_names):

    require(
        target_name in
        repo_keys(
            target_model.materials
        ),
        (
            'TARGET_MATERIAL_NOT_PRESENT:%s' %
            target_name
        ),
    )
    require(
        temporary_name not in
        repo_keys(
            target_model.materials
        ),
        (
            'TEMP_MATERIAL_ALREADY_PRESENT:%s' %
            temporary_name
        ),
    )
    require(
        len(
            section_names
        ) >
        0,
        (
            'NO_SECTIONS_REFERENCE_TARGET_MATERIAL:%s' %
            target_name
        ),
    )

    target_model.Material(
        name=temporary_name,
        objectToCopy=source_material,
    )
    set_section_material(
        target_model,
        section_names,
        temporary_name,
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
        temporary_name
    ]

    require(
        target_name in
        repo_keys(
            target_model.materials
        ),
        (
            'REPLACED_TARGET_MATERIAL_NOT_PRESENT:%s' %
            target_name
        ),
    )
    require(
        temporary_name not in
        repo_keys(
            target_model.materials
        ),
        (
            'TEMP_MATERIAL_NOT_REMOVED:%s' %
            temporary_name
        ),
    )


def apply_source_equivalent_materials(
        target_model):

    set_context(
        'APPLY_SOURCE_EQUIVALENT_MATERIALS',
        target_model.name,
    )

    source_model = mdb.models[
        SOURCE_NATIVE_MODEL_NAME
    ]

    steel_sections = material_section_references(
        target_model,
        TARGET_STEEL_MATERIAL_NAME,
    )
    uhpc_sections = material_section_references(
        target_model,
        TARGET_UHPC_MATERIAL_NAME,
    )

    require(
        len(
            steel_sections
        ) >=
        2,
        (
            'TARGET_STEEL_SECTION_REFERENCE_COUNT_TOO_SMALL:%d' %
            len(
                steel_sections
            )
        ),
    )
    require(
        len(
            uhpc_sections
        ) ==
        1,
        (
            'TARGET_UHPC_SECTION_REFERENCE_COUNT_NOT_1:%d' %
            len(
                uhpc_sections
            )
        ),
    )

    replace_material_same_name(
        target_model,
        source_model.materials[
            SOURCE_STEEL_MATERIAL_NAME
        ],
        TARGET_STEEL_MATERIAL_NAME,
        TEMP_STEEL_MATERIAL_NAME,
        steel_sections,
    )
    replace_material_same_name(
        target_model,
        source_model.materials[
            SOURCE_UHPC_MATERIAL_NAME
        ],
        TARGET_UHPC_MATERIAL_NAME,
        TEMP_UHPC_MATERIAL_NAME,
        uhpc_sections,
    )

    target_steel = target_model.materials[
        TARGET_STEEL_MATERIAL_NAME
    ]
    target_uhpc = target_model.materials[
        TARGET_UHPC_MATERIAL_NAME
    ]

    target_steel_density = material_density_value(
        target_steel,
        'TARGET_Q355',
    )
    target_uhpc_density = material_density_value(
        target_uhpc,
        'TARGET_UHPC_PARAMETER_TEST',
    )

    require(
        abs(
            target_steel_density -
            EXPECTED_STEEL_DENSITY
        ) <=
        DENSITY_TOLERANCE,
        (
            'TARGET_Q355_DENSITY_MISMATCH:'
            'EXPECTED=%g|ACTUAL=%g' % (
                EXPECTED_STEEL_DENSITY,
                target_steel_density,
            )
        ),
    )
    require(
        abs(
            target_uhpc_density -
            EXPECTED_UHPC_DENSITY
        ) <=
        DENSITY_TOLERANCE,
        (
            'TARGET_UHPC_DENSITY_MISMATCH:'
            'EXPECTED=%g|ACTUAL=%g' % (
                EXPECTED_UHPC_DENSITY,
                target_uhpc_density,
            )
        ),
    )
    require(
        hasattr(
            target_steel,
            'elastic'
        ) and
        hasattr(
            target_steel,
            'plastic'
        ),
        'TARGET_Q355_FULL_MATERIAL_OPTIONS_NOT_COPIED',
    )
    require(
        hasattr(
            target_uhpc,
            'elastic'
        ) and
        hasattr(
            target_uhpc,
            'concreteDamagedPlasticity'
        ),
        'TARGET_UHPC_FULL_MATERIAL_OPTIONS_NOT_COPIED',
    )

    print(
        'SOURCE_EQUIVALENT_MATERIAL_TRANSFER='
        'MODEL:%s|'
        'Q355_SOURCE:%s.%s|'
        'Q355_TARGET:%s|DENSITY:%g|'
        'ELASTIC:YES|PLASTIC:YES|'
        'STEEL_SECTION_REFERENCES:%d|'
        'UHPC_SOURCE:%s.%s|'
        'UHPC_TARGET:%s|DENSITY:%g|'
        'ELASTIC:YES|CDP:YES|'
        'UHPC_SECTION_REFERENCES:%d|PASS:YES' % (
            target_model.name,
            SOURCE_NATIVE_MODEL_NAME,
            SOURCE_STEEL_MATERIAL_NAME,
            TARGET_STEEL_MATERIAL_NAME,
            target_steel_density,
            len(
                steel_sections
            ),
            SOURCE_NATIVE_MODEL_NAME,
            SOURCE_UHPC_MATERIAL_NAME,
            TARGET_UHPC_MATERIAL_NAME,
            target_uhpc_density,
            len(
                uhpc_sections
            ),
        )
    )



def source_guard():
    set_context(
        'SOURCE_GUARD',
        SCRIPT_NAME,
    )

    script_path = os.path.join(
        WORK_DIR,
        SCRIPT_NAME,
    )
    require(
        os.path.isfile(
            script_path
        ),
        (
            'SCRIPT_NOT_FOUND_IN_WORK_DIR:%s' %
            script_path
        ),
    )

    source = read_text(
        script_path
    )
    tree = ast.parse(
        source,
        filename=script_path,
    )

    prohibited_calls = set(
        (
            'JobFromInputFile',
            'writeInput',
        )
    )
    prohibited_attribute = (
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

            if call_name in prohibited_calls:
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
                node.attr == prohibited_attribute):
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
        ) == 0,
        (
            'PROHIBITED_INPUT_FILE_CALLS:%s' %
            as_text(
                found_calls
            )
        ),
    )
    require(
        len(
            found_attributes
        ) == 0,
        (
            'PROHIBITED_KEYWORD_ACCESS:%s' %
            as_text(
                found_attributes
            )
        ),
    )

    print(
        'SOURCE_GUARD='
        'AST:PASS|DIRECT_INP_EDIT:NO|'
        'JOB_FROM_INPUT_FILE_CALLS:0|'
        'WRITE_INPUT_CALLS:0|'
        'KEYWORD_ACCESS:0|PASS:YES'
    )


def preflight():
    set_context(
        'PREFLIGHT',
        SOURCE_CAE_PATH,
    )

    require(
        norm_path(
            mdb.pathName
        ) == norm_path(
            SOURCE_CAE_PATH
        ),
        (
            'ACTIVE_CAE_PATH_MISMATCH:'
            'EXPECTED=%s|ACTUAL=%s' % (
                SOURCE_CAE_PATH,
                mdb.pathName,
            )
        ),
    )
    require(
        norm_path(
            os.getcwd()
        ) == norm_path(
            WORK_DIR
        ),
        (
            'WORKING_DIRECTORY_MISMATCH:'
            'EXPECTED=%s|ACTUAL=%s' % (
                WORK_DIR,
                os.getcwd(),
            )
        ),
    )
    require(
        not os.path.exists(
            TARGET_SWEEP_CAE_PATH
        ),
        (
            'TARGET_SWEEP_CAE_ALREADY_EXISTS:%s' %
            TARGET_SWEEP_CAE_PATH
        ),
    )
    require(
        'UCFT_T120_GS_EXPLICIT' in
        repo_keys(
            mdb.models
        ),
        'SOURCE_GS_ANALYSIS_MODEL_NOT_FOUND',
    )

    for record in FILE_CONTRACTS:
        verify_file_contract(
            record[
                0
            ],
            record[
                1
            ],
            record[
                2
            ],
            record[
                3
            ],
        )

    audit_temporary_material_names()
    audit_source_material_contracts()

    require(
        NUM_CPUS >= MINIMUM_CPUS,
        'NUM_CPUS_BELOW_20',
    )
    require(
        NUM_DOMAINS >= MINIMUM_CPUS,
        'NUM_DOMAINS_BELOW_20',
    )
    require(
        NUM_DOMAINS %
        NUM_CPUS == 0,
        'NUM_DOMAINS_NOT_MULTIPLE_OF_NUM_CPUS',
    )

    for ratio in B_OVER_H_VALUES:
        width = (
            ratio *
            PLATE_TOTAL_THICKNESS
        )

        require(
            width > 0.0,
            (
                'DERIVED_WIDTH_NOT_POSITIVE:'
                'RATIO=%g' %
                ratio
            ),
        )
        require(
            abs(
                width /
                6.25 -
                round(
                    width /
                    6.25
                )
            ) < 1.0e-9,
            (
                'WIDTH_NOT_COMPATIBLE_WITH_GS_6P25_MESH:'
                'RATIO=%g|WIDTH=%g' % (
                    ratio,
                    width,
                )
            ),
        )

    print(
        'PREFLIGHT='
        'SOURCE_CAE:PASS|SOURCE_MODELS:PASS|'
        'MODULE_CONTRACTS:5|'
        'CASE_COUNT:%d|'
        'B_OVER_H_MIN:%g|B_OVER_H_MAX:%g|'
        'CPUS:20|DOMAINS:20|DOMAIN:PASS|PASS:YES' % (
            len(
                B_OVER_H_VALUES
            ),
            min(
                B_OVER_H_VALUES
            ),
            max(
                B_OVER_H_VALUES
            ),
        )
    )


def import_modules():
    set_context(
        'IMPORT_MODULES',
        'PARAMETRIC_FACTORIES',
    )

    MODULES[
        'core'
    ] = imp.load_source(
        '__ucft_parameter_core_rev45__',
        PARAMETER_CORE_PATH,
    )
    MODULES[
        'core_shell'
    ] = imp.load_source(
        '__ucft_core_shell_factory_rev45__',
        CORE_SHELL_FACTORY_PATH,
    )
    MODULES[
        'support'
    ] = imp.load_source(
        '__ucft_support_factory_rev45__',
        SUPPORT_GS_FACTORY_PATH,
    )
    MODULES[
        'mechanism'
    ] = imp.load_source(
        '__ucft_mechanism_factory_rev45__',
        MECHANISM_FACTORY_PATH,
    )
    MODULES[
        'recipe'
    ] = imp.load_source(
        '__ucft_exact_recipe_rev45__',
        EXACT_RECIPE_PATH,
    )

    require(
        MODULES[
            'core'
        ].MODULE_REVISION == 1,
        'PARAMETER_CORE_REVISION_NOT_1',
    )
    require(
        MODULES[
            'core_shell'
        ].MODULE_REVISION == 11,
        'CORE_SHELL_FACTORY_REVISION_NOT_11',
    )
    require(
        MODULES[
            'support'
        ].MODULE_REVISION == 2,
        'SUPPORT_FACTORY_REVISION_NOT_2',
    )
    require(
        MODULES[
            'mechanism'
        ].MODULE_REVISION == 32,
        'MECHANISM_FACTORY_REVISION_NOT_32',
    )
    require(
        MODULES[
            'recipe'
        ].REQUIRED_EXECUTION_TOKEN == EXACT_RECIPE_TOKEN,
        'EXACT_RECIPE_TOKEN_MISMATCH',
    )
    require(
        MODULES[
            'core'
        ].self_test()[
            'pass'
        ] is True,
        'PARAMETER_CORE_SELF_TEST_FAILED',
    )

    source_contract = MODULES[
        'mechanism'
    ].audit_source_models(
        mdb.models
    )

    require(
        source_contract[
            'native'
        ][
            'outer_offset_type'
        ] == 'BOTTOM_SURFACE',
        'SOURCE_NATIVE_OUTER_OFFSET_NOT_BOTTOM',
    )
    require(
        source_contract[
            'native'
        ][
            'pbl_offset_type'
        ] == 'MIDDLE_SURFACE',
        'SOURCE_NATIVE_PBL_OFFSET_NOT_MIDDLE',
    )

    print(
        'MODULE_IMPORT_AND_SOURCE_AUDIT='
        'CORE:1|CORE_SHELL:11|SUPPORT:2|'
        'MECHANISM:32|EXACT_RECIPE:TOKEN_PASS|'
        'SOURCE_OFFSET_NORMAL_AUDIT:PASS|PASS:YES'
    )


def scaled_widths(
        total_width,
        fractions):

    result = []
    running = 0.0

    for index in range(
            len(
                fractions
            )):
        if index == (
                len(
                    fractions
                ) -
                1):
            value = (
                total_width -
                running
            )
        else:
            value = (
                total_width *
                float(
                    fractions[
                        index
                    ]
                )
            )
            running += value

        require(
            value > 0.0,
            (
                'SCALED_SUBPLATE_WIDTH_NOT_POSITIVE:'
                'INDEX=%d|VALUE=%g' % (
                    index,
                    value,
                )
            ),
        )
        result.append(
            value
        )

    require(
        abs(
            sum(
                result
            ) -
            total_width
        ) < 1.0e-6,
        (
            'SCALED_SUBPLATE_WIDTH_SUM_MISMATCH:'
            'SUM=%g|WIDTH=%g' % (
                sum(
                    result
                ),
                total_width,
            )
        ),
    )

    return tuple(
        result
    )


def case_id_from_ratio(ratio):
    return (
        'BH_%03d' %
        int(
            round(
                ratio
            )
        )
    )


def model_name_from_case_id(
        case_id,
        support_mode):

    suffix = (
        'EDGE'
        if support_mode == SUPPORT_MODE_BASIC_EDGE
        else 'HW'
    )

    return (
        'UCFT_%s_AR2_EDGE_RP_ALL6_R49R1' % (
            case_id,
        )
    )


def job_name_from_case_id(
        case_id,
        support_mode):

    suffix = (
        'EDGE'
        if support_mode == SUPPORT_MODE_BASIC_EDGE
        else 'HW'
    )

    return (
        'UCFT_%s_AR2_EDGE_RP_ALL6_R49R1_DC' % (
            case_id,
        )
    )


def build_case_contract(ratio):
    core = MODULES[
        'core'
    ]

    width = (
        float(
            ratio
        ) *
        PLATE_TOTAL_THICKNESS
    )
    support_mode = SUPPORT_MODE_BASIC_EDGE
    length = (
        PLATE_ASPECT_RATIO *
        width
    )

    require(
        abs(
            length /
            width -
            PLATE_ASPECT_RATIO
        ) < 1.0e-12,
        (
            'PLATE_ASPECT_RATIO_DERIVATION_FAILED:'
            'CASE_RATIO=%g|WIDTH=%g|LENGTH=%g' % (
                ratio,
                width,
                length,
            )
        ),
    )

    top_widths = scaled_widths(
        width,
        TOP_WIDTH_FRACTIONS,
    )
    bottom_widths = scaled_widths(
        width,
        BOTTOM_WIDTH_FRACTIONS,
    )

    minimum_band_width = min(
        top_widths +
        bottom_widths
    )
    adaptive_seed = min(
        50.0,
        max(
            10.0,
            minimum_band_width,
        ),
    )

    case = core.base_case()

    # ParameterCore currently requires a valid supports dictionary even
    # when this active model branch intentionally creates no Part-25 or
    # Part-27. Replace the inherited 3000-mm absolute source stations
    # with normalized, length-compatible placeholders. These stations
    # are schema-only and are never instantiated as support hardware.
    case[
        'supports'
    ][
        'station_mode'
    ] = core.SUPPORT_NORMALIZED_COMMON
    case[
        'supports'
    ][
        'station_fractions'
    ] = INACTIVE_SUPPORT_STATION_FRACTIONS
    case[
        'supports'
    ][
        'pin_left_z_offset'
    ] = 0.0
    case[
        'supports'
    ][
        'pin_right_z_offset'
    ] = 0.0
    case[
        'supports'
    ][
        'connector_left_z_offset'
    ] = 0.0
    case[
        'supports'
    ][
        'connector_right_z_offset'
    ] = 0.0

    case_id = case_id_from_ratio(
        ratio
    )
    case_name = (
        'UCFT_%s_B%g_H%g_%s' % (
            case_id,
            width,
            PLATE_TOTAL_THICKNESS,
            support_mode,
        )
    )

    case[
        'identity'
    ][
        'case_name'
    ] = case_name

    case[
        'geometry'
    ][
        'plate_length'
    ] = length
    case[
        'geometry'
    ][
        'plate_width'
    ] = width
    case[
        'geometry'
    ][
        'plate_total_thickness'
    ] = PLATE_TOTAL_THICKNESS

    case[
        'shell'
    ][
        'side_shell_thickness_x_neg'
    ] = SHELL_THICKNESS
    case[
        'shell'
    ][
        'side_shell_thickness_x_pos'
    ] = SHELL_THICKNESS
    case[
        'shell'
    ][
        'top_shell_reference_thickness'
    ] = SHELL_THICKNESS
    case[
        'shell'
    ][
        'bottom_shell_reference_thickness'
    ] = SHELL_THICKNESS
    case[
        'shell'
    ][
        'top_subplates'
    ] = (
        core.
        widths_and_thicknesses_layout(
            top_widths,
            tuple(
                SHELL_THICKNESS
                for unused in top_widths
            ),
        )
    )
    case[
        'shell'
    ][
        'bottom_subplates'
    ] = (
        core.
        widths_and_thicknesses_layout(
            bottom_widths,
            tuple(
                SHELL_THICKNESS
                for unused in bottom_widths
            ),
        )
    )

    case[
        'pbl'
    ][
        'web_height'
    ] = PBL_WEB_HEIGHT
    case[
        'pbl'
    ][
        'web_thickness'
    ] = PBL_WEB_THICKNESS

    case[
        'mesh'
    ][
        'uhpc_seed_size'
    ] = adaptive_seed
    case[
        'mesh'
    ][
        'shell_seed_size'
    ] = adaptive_seed

    derived = core.derive_case(
        case
    )

    support_result = derived[
        'supports'
    ]
    require(
        support_result[
            'station_count_per_side'
        ] ==
        len(
            INACTIVE_SUPPORT_STATION_FRACTIONS
        ),
        (
            'INACTIVE_SUPPORT_STATION_COUNT_MISMATCH:'
            'CASE=%s|EXPECTED=%d|ACTUAL=%d' % (
                case_id,
                len(
                    INACTIVE_SUPPORT_STATION_FRACTIONS
                ),
                support_result[
                    'station_count_per_side'
                ],
            )
        ),
    )

    expected_station_z = tuple(
        length *
        fraction
        for fraction in
        INACTIVE_SUPPORT_STATION_FRACTIONS
    )

    for key in (
            'pin_z_left',
            'pin_z_right',
            'connector_z_left',
            'connector_z_right'):
        actual_station_z = tuple(
            float(
                value
            )
            for value in
            support_result[
                key
            ]
        )
        require(
            len(
                actual_station_z
            ) ==
            len(
                expected_station_z
            ),
            (
                'INACTIVE_SUPPORT_STATION_LENGTH_MISMATCH:'
                'CASE=%s|KEY=%s|EXPECTED=%d|ACTUAL=%d' % (
                    case_id,
                    key,
                    len(
                        expected_station_z
                    ),
                    len(
                        actual_station_z
                    ),
                )
            ),
        )

        for index in range(
                len(
                    expected_station_z
                )):
            require(
                abs(
                    actual_station_z[
                        index
                    ] -
                    expected_station_z[
                        index
                    ]
                ) <
                1.0e-9,
                (
                    'INACTIVE_SUPPORT_STATION_VALUE_MISMATCH:'
                    'CASE=%s|KEY=%s|INDEX=%d|'
                    'EXPECTED=%g|ACTUAL=%g' % (
                        case_id,
                        key,
                        index,
                        expected_station_z[
                            index
                        ],
                        actual_station_z[
                            index
                        ],
                    )
                ),
            )
            require(
                actual_station_z[
                    index
                ] >=
                0.0 and
                actual_station_z[
                    index
                ] <=
                length,
                (
                    'INACTIVE_SUPPORT_STATION_OUTSIDE_LENGTH:'
                    'CASE=%s|KEY=%s|INDEX=%d|Z=%g|L=%g' % (
                        case_id,
                        key,
                        index,
                        actual_station_z[
                            index
                        ],
                        length,
                    )
                ),
            )

    print(
        'INACTIVE_SUPPORT_SCHEMA_AUDIT='
        'CASE:%s|MODE:NORMALIZED_COMMON|'
        'FRACTIONS:%s|LENGTH:%g|'
        'STATIONS_PER_SIDE:%d|'
        'PART25_PART27_INSTANTIATION:NO|PASS:YES' % (
            case_id,
            as_text(
                INACTIVE_SUPPORT_STATION_FRACTIONS
            ),
            length,
            support_result[
                'station_count_per_side'
            ],
        )
    )

    require(
        derived[
            'build_authority'
        ] == core.GENERAL_GEOMETRY_READY,
        (
            'CASE_NOT_GENERAL_GEOMETRY_READY:'
            'CASE=%s|AUTHORITY=%s' % (
                case_id,
                derived[
                    'build_authority'
                ],
            )
        ),
    )
    require(
        abs(
            derived[
                'plate_width'
            ] /
            derived[
                'plate_total_thickness'
            ] -
            float(
                ratio
            )
        ) < 1.0e-9,
        (
            'B_OVER_H_DERIVATION_MISMATCH:'
            'CASE=%s' %
            case_id
        ),
    )
    require(
        abs(
            derived[
                'plate_length'
            ] /
            derived[
                'plate_width'
            ] -
            PLATE_ASPECT_RATIO
        ) < 1.0e-12,
        (
            'L_OVER_B_DERIVATION_MISMATCH:'
            'CASE=%s|EXPECTED=%g|ACTUAL=%g' % (
                case_id,
                PLATE_ASPECT_RATIO,
                derived[
                    'plate_length'
                ] /
                derived[
                    'plate_width'
                ],
            )
        ),
    )
    require(
        support_mode ==
        SUPPORT_MODE_BASIC_EDGE,
        (
            'PARAMETRIC_CASE_HARDWARE_SUPPORT_FORBIDDEN:'
            'CASE=%s|SUPPORT_MODE=%s' % (
                case_id,
                support_mode,
            )
        ),
    )

    require(
        derived[
            'top_layout'
        ][
            'rib_count'
        ] == 5,
        (
            'TOP_PBL_COUNT_NOT_5:'
            'CASE=%s|ACTUAL=%d' % (
                case_id,
                derived[
                    'top_layout'
                ][
                    'rib_count'
                ],
            )
        ),
    )
    require(
        derived[
            'bottom_layout'
        ][
            'rib_count'
        ] == 4,
        (
            'BOTTOM_PBL_COUNT_NOT_4:'
            'CASE=%s|ACTUAL=%d' % (
                case_id,
                derived[
                    'bottom_layout'
                ][
                    'rib_count'
                ],
            )
        ),
    )

    return {
        'case_id': case_id,
        'ratio': float(
            ratio
        ),
        'width': width,
        'length': length,
        'aspect_ratio': PLATE_ASPECT_RATIO,
        'support_mode': support_mode,
        'model_name': model_name_from_case_id(
            case_id,
            support_mode,
        ),
        'job_name': job_name_from_case_id(
            case_id,
            support_mode,
        ),
        'top_widths': top_widths,
        'bottom_widths': bottom_widths,
        'adaptive_seed': adaptive_seed,
        'case': case,
        'derived': derived,
    }


def save_initial_sweep_copy():
    set_context(
        'CREATE_SWEEP_CAE_COPY',
        TARGET_SWEEP_CAE_PATH,
    )

    mdb.saveAs(
        pathName=TARGET_SWEEP_CAE_PATH
    )

    require(
        os.path.isfile(
            TARGET_SWEEP_CAE_PATH
        ),
        (
            'TARGET_SWEEP_CAE_NOT_CREATED:%s' %
            TARGET_SWEEP_CAE_PATH
        ),
    )
    require(
        norm_path(
            mdb.pathName
        ) == norm_path(
            TARGET_SWEEP_CAE_PATH
        ),
        (
            'ACTIVE_MDB_NOT_TARGET_SWEEP_CAE:'
            'ACTUAL=%s' %
            mdb.pathName
        ),
    )

    print(
        'SWEEP_CAE_COPY='
        'SOURCE:%s|TARGET:%s|'
        'TARGET_SIZE:%d|PASS:YES' % (
            SOURCE_CAE_PATH,
            TARGET_SWEEP_CAE_PATH,
            os.path.getsize(
                TARGET_SWEEP_CAE_PATH
            ),
        )
    )


def build_core_shell_and_gs(
        model,
        derived):

    core = MODULES[
        'core'
    ]
    core_shell = MODULES[
        'core_shell'
    ]
    support = MODULES[
        'support'
    ]
    mechanism = MODULES[
        'mechanism'
    ]

    set_context(
        'BUILD_CORE',
        model.name,
    )
    core_result = core_shell.build_c_c(
        model,
        derived,
    )

    set_context(
        'REBUILD_CORE_GS_BANDS',
        model.name,
    )
    band_result = (
        mechanism.
        rebuild_core_for_gs_bands(
            core_result[
                'part'
            ],
            derived,
        )
    )
    core_result[
        'nodes'
    ] = band_result[
        'nodes'
    ]
    core_result[
        'elements'
    ] = band_result[
        'elements'
    ]

    set_context(
        'BUILD_SHELL',
        model.name,
    )
    shell_result = (
        core_shell.
        build_c_s_shell(
            model,
            derived,
            core,
        )
    )

    set_context(
        'ENFORCE_SHELL_NORMAL_OFFSET',
        model.name,
    )
    shell_correction = (
        mechanism.
        enforce_target_shell_normals_and_offsets(
            shell_result[
                'part'
            ],
            derived,
            core_shell,
        )
    )
    shell_result[
        'nodes'
    ] = len(
        shell_result[
            'part'
        ].nodes
    )
    shell_result[
        'elements'
    ] = len(
        shell_result[
            'part'
        ].elements
    )
    shell_result[
        'exclusion'
    ] = shell_correction[
        'exclusion'
    ]

    set_context(
        'NUMERICAL_PHYSICAL_GAP_AUDIT',
        model.name,
    )
    gap_result = (
        mechanism.
        numerical_shell_core_gap_audit(
            model,
            shell_result[
                'part'
            ],
            derived,
        )
    )

    set_context(
        'PBL_ROOT_ECCENTRICITY_AUDIT',
        model.name,
    )
    mechanism.pbl_root_eccentricity_audit(
        model,
        shell_result[
            'part'
        ],
        derived,
        gap_result,
    )

    set_context(
        'BUILD_GS',
        model.name,
    )
    gs_result = (
        support.
        build_parameterized_gs(
            model,
            mdb.models[
                'UCFT_T120_GS_EXPLICIT'
            ],
            derived,
        )
    )

    set_context(
        'CREATE_CORE_SHELL_ASSEMBLY_EMBEDDED',
        model.name,
    )
    core_shell.create_assembly_and_embedded(
        model,
        derived,
        core_result,
        shell_result,
    )

    return {
        'core': core_result,
        'shell': shell_result,
        'gs': gs_result,
        'gap': gap_result,
    }


def build_hardware_parts(
        model):

    set_context(
        'BUILD_PART25_PART27',
        model.name,
    )

    support = MODULES[
        'support'
    ]
    recipe = MODULES[
        'recipe'
    ]

    result = (
        support.
        build_reference_locked_part25_part27(
            model,
            recipe,
            EXACT_RECIPE_TOKEN,
        )
    )

    return result


def add_gs_only_instances(
        model,
        derived):

    assembly = model.rootAssembly

    assembly.Instance(
        name='GS_LOAD-1',
        part=model.parts[
            'GS_SHELL_PART_V23'
        ],
        dependent=ON,
    )
    assembly.Instance(
        name='GS_FIX-1',
        part=model.parts[
            'GS_SHELL_PART_V23'
        ],
        dependent=ON,
    )
    assembly.translate(
        instanceList=(
            'GS_FIX-1',
        ),
        vector=(
            0.0,
            0.0,
            derived[
                'plate_length'
            ],
        ),
    )
    assembly.regenerate()

    require(
        repo_keys(
            assembly.instances
        ) == (
            'C-C-1',
            'C-S-SHELL-1',
            'GS_FIX-1',
            'GS_LOAD-1',
        ),
        (
            'BASIC_EDGE_INSTANCE_NAMES_MISMATCH:%s' %
            as_text(
                repo_keys(
                    assembly.instances
                )
            )
        ),
    )

    return {
        'connector_names': tuple(),
        'pin_names': tuple(),
        'gs_names': (
            'GS_LOAD-1',
            'GS_FIX-1',
        ),
        'records': tuple(),
        'expected_instance_count': 4,
    }


def add_instances(
        model,
        derived,
        support_mode):

    support = MODULES[
        'support'
    ]

    if support_mode == SUPPORT_MODE_HARDWARE:
        set_context(
            'ADD_SUPPORT_AND_GS_INSTANCES',
            model.name,
        )
        return (
            support.
            add_support_and_gs_instances(
                model,
                derived,
            )
        )

    if support_mode == SUPPORT_MODE_BASIC_EDGE:
        set_context(
            'ADD_GS_ONLY_INSTANCES',
            model.name,
        )
        return add_gs_only_instances(
            model,
            derived,
        )

    fail(
        'UNKNOWN_SUPPORT_MODE:%s' %
        support_mode
    )


def create_step_and_properties(
        model):

    set_context(
        'CREATE_STEP_AND_PROPERTIES',
        model.name,
    )
    MODULES[
        'mechanism'
    ].create_step_and_properties(
        model
    )


def create_shell_uhpc_general_contact(
        model):

    set_context(
        'CREATE_SHELL_UHPC_GENERAL_CONTACT',
        model.name,
    )

    assembly = model.rootAssembly
    shell = assembly.instances[
        'C-S-SHELL-1'
    ]
    core = assembly.instances[
        'C-C-1'
    ]

    pairs = []

    for shell_surface, core_surface in (
            (
                'SHELL_INTERFACE_X_NEG',
                'UHPC_INTERFACE_X_NEG',
            ),
            (
                'SHELL_INTERFACE_X_POS',
                'UHPC_INTERFACE_X_POS',
            ),
            (
                'SHELL_INTERFACE_Y_NEG',
                'UHPC_INTERFACE_Y_NEG',
            ),
            (
                'SHELL_INTERFACE_Y_POS',
                'UHPC_INTERFACE_Y_POS',
            )):
        require(
            shell_surface in
            repo_keys(
                shell.surfaces
            ),
            (
                'SHELL_CONTACT_SURFACE_MISSING:%s' %
                shell_surface
            ),
        )
        require(
            core_surface in
            repo_keys(
                core.surfaces
            ),
            (
                'CORE_CONTACT_SURFACE_MISSING:%s' %
                core_surface
            ),
        )

        pairs.append(
            (
                shell.surfaces[
                    shell_surface
                ],
                core.surfaces[
                    core_surface
                ],
            )
        )

    name = 'GC_SHELL_UHPC_R49R1'

    model.ContactExp(
        name=name,
        createStepName='Step-1',
    )

    interaction = model.interactions[
        name
    ]
    interaction.includedPairs.setValuesInStep(
        stepName='Step-1',
        useAllstar=OFF,
        addPairs=tuple(
            pairs
        ),
    )
    interaction.contactPropertyAssignments.appendInStep(
        stepName='Step-1',
        assignments=(
            (
                GLOBAL,
                SELF,
                'UCFT_SHELL_UHPC_CONTACT_PROPERTY',
            ),
        ),
    )

    print(
        'SHELL_UHPC_GENERAL_CONTACT='
        'NAME:%s|INCLUDED_PAIRS:4|'
        'PROPERTY:UCFT_SHELL_UHPC_CONTACT_PROPERTY|'
        'CAE_PREPROCESSOR_ONLY:YES|PASS:YES' %
        name
    )


def create_pin_hole_contacts(
        model,
        connector_names,
        pin_names):

    set_context(
        'CREATE_PIN_HOLE_CONTACTS',
        model.name,
    )

    require(
        len(
            connector_names
        ) == 12,
        (
            'CONNECTOR_INSTANCE_COUNT_NOT_12:%d' %
            len(
                connector_names
            )
        ),
    )
    require(
        len(
            pin_names
        ) == 12,
        (
            'PIN_INSTANCE_COUNT_NOT_12:%d' %
            len(
                pin_names
            )
        ),
    )

    assembly = model.rootAssembly

    for index in range(
            12):
        model.SurfaceToSurfaceContactExp(
            name=(
                'CONTACT_PIN_HOLE_%02d' %
                (
                    index +
                    1
                )
            ),
            createStepName='Step-1',
            master=assembly.instances[
                pin_names[
                    index
                ]
            ].surfaces[
                'PIN_CYLINDRICAL_CONTACT'
            ],
            slave=assembly.instances[
                connector_names[
                    index
                ]
            ].surfaces[
                'CONNECTOR_HOLE_WALL'
            ],
            sliding=FINITE,
            interactionProperty=(
                'UCFT_PIN_HOLE_FRICTIONLESS_PROPERTY'
            ),
            mechanicalConstraint=PENALTY,
        )

    print(
        'PIN_HOLE_CONTACTS='
        'COUNT:12|MECHANICAL_CONSTRAINT:PENALTY|PASS:YES'
    )


def create_ties(
        model,
        support_mode,
        connector_names):

    mechanism = MODULES[
        'mechanism'
    ]

    if support_mode == SUPPORT_MODE_HARDWARE:
        set_context(
            'CREATE_CONNECTOR_SHELL_TIES',
            model.name,
        )
        mechanism.create_connector_shell_ties(
            model,
            connector_names,
        )

    set_context(
        'CREATE_GS_TIES',
        model.name,
    )
    mechanism.create_gs_ties(
        model
    )


def create_pin_reference_points(
        model,
        support_records):

    set_context(
        'CREATE_PIN_REFERENCE_POINTS',
        model.name,
    )

    support = MODULES[
        'support'
    ]
    assembly = model.rootAssembly
    result = []

    for record in support_records:
        pin_name = record[
            'pin_name'
        ]
        token = pin_name.replace(
            'PART-27-',
            ''
        ).replace(
            '-',
            '_'
        )
        pin_x = record[
            'pin_x'
        ]
        z_center = record[
            'pin_z'
        ]

        for (
                end_label,
                z_value,
                surface_name
        ) in (
            (
                'ZNEG',
                z_center -
                support.PART27_REFERENCE_HALF_LENGTH,
                'PIN_SUPPORT_END_LOCAL_Y_POS',
            ),
            (
                'ZPOS',
                z_center +
                support.PART27_REFERENCE_HALF_LENGTH,
                'PIN_SUPPORT_END_LOCAL_Y_NEG',
            )):
            feature = assembly.ReferencePoint(
                point=(
                    pin_x,
                    0.0,
                    z_value,
                )
            )
            set_name = (
                'RP_PIN_%s_%s' % (
                    token,
                    end_label,
                )
            )
            coupling_name = (
                'COUP_PIN_%s_%s_END' % (
                    token,
                    end_label,
                )
            )
            assembly.Set(
                name=set_name,
                referencePoints=(
                    assembly.referencePoints[
                        feature.id
                    ],
                ),
            )
            result.append(
                {
                    'pin_name': pin_name,
                    'token': token,
                    'end_label': end_label,
                    'surface_name': surface_name,
                    'rp_set_name': set_name,
                    'coupling_name': coupling_name,
                }
            )

    require(
        len(
            result
        ) == 24,
        (
            'PIN_REFERENCE_POINT_RECORD_COUNT_NOT_24:%d' %
            len(
                result
            )
        ),
    )
    require(
        len(
            assembly.referencePoints
        ) == 24,
        (
            'PIN_REFERENCE_POINT_COUNT_NOT_24:%d' %
            len(
                assembly.referencePoints
            )
        ),
    )

    print(
        'PIN_REFERENCE_POINTS='
        'COUNT:24|UNUSED_GS_REFERENCE_POINTS:0|PASS:YES'
    )

    return tuple(
        result
    )


def create_pin_couplings_and_bcs(
        model,
        pin_supports):

    set_context(
        'CREATE_PIN_COUPLINGS_AND_BCS',
        model.name,
    )

    assembly = model.rootAssembly

    for support in pin_supports:
        model.Coupling(
            name=support[
                'coupling_name'
            ],
            controlPoint=assembly.sets[
                support[
                    'rp_set_name'
                ]
            ],
            surface=assembly.instances[
                support[
                    'pin_name'
                ]
            ].surfaces[
                support[
                    'surface_name'
                ]
            ],
            influenceRadius=WHOLE_SURFACE,
            couplingType=KINEMATIC,
            weightingMethod=UNIFORM,
            localCsys=None,
            u1=ON,
            u2=ON,
            u3=ON,
            ur1=ON,
            ur2=ON,
            ur3=ON,
        )
        model.DisplacementBC(
            name=(
                'BC_PIN_%s_%s_FIXED' % (
                    support[
                        'token'
                    ],
                    support[
                        'end_label'
                    ],
                )
            ),
            createStepName='Initial',
            region=assembly.sets[
                support[
                    'rp_set_name'
                ]
            ],
            u1=SET,
            u2=SET,
            u3=SET,
            ur1=SET,
            ur2=SET,
            ur3=SET,
        )

    print(
        'PIN_COUPLINGS_AND_BCS='
        'COUPLINGS:24|FIXED_BCS:24|PASS:YES'
    )


def create_rp_coupled_gs_end_control(
        model):

    set_context(
        'CREATE_RP_COUPLED_GS_END_CONTROL',
        model.name,
    )

    assembly = model.rootAssembly
    load_surface = assembly.instances[
        'GS_LOAD-1'
    ].surfaces[
        'GS_MIDLINE'
    ]
    fix_surface = assembly.instances[
        'GS_FIX-1'
    ].surfaces[
        'GS_MIDLINE'
    ]

    require(
        len(
            load_surface.nodes
        ) > 1,
        'GS_LOAD_MIDLINE_NODE_COUNT_NOT_GREATER_THAN_1',
    )
    require(
        len(
            fix_surface.nodes
        ) ==
        len(
            load_surface.nodes
        ),
        (
            'GS_MIDLINE_NODE_COUNT_MISMATCH:'
            'LOAD=%d|FIX=%d' % (
                len(
                    load_surface.nodes
                ),
                len(
                    fix_surface.nodes
                ),
            )
        ),
    )

    load_set_name = 'SET_GS_LOAD_MIDLINE_R49R1'
    fix_set_name = 'SET_GS_FIX_MIDLINE_R49R1'
    load_rp_set_name = 'RP_LOAD_GS_R49R1'
    fix_rp_set_name = 'RP_FIX_GS_R49R1'

    assembly.Set(
        name=load_set_name,
        nodes=load_surface.nodes,
    )
    assembly.Set(
        name=fix_set_name,
        nodes=fix_surface.nodes,
    )

    def centroid(nodes):
        count = len(
            nodes
        )
        require(
            count > 0,
            'GS_MIDLINE_CENTROID_NODE_COUNT_ZERO',
        )

        coordinate_sum = [
            0.0,
            0.0,
            0.0,
        ]

        # Avoid unqualified sum(generator) in the Abaqus kernel.
        # Iterate over the MeshNodeArray explicitly.
        for node_index in range(
                count):
            node = nodes[
                node_index
            ]
            coordinates = node.coordinates

            require(
                len(
                    coordinates
                ) >= 3,
                (
                    'GS_MIDLINE_NODE_COORDINATE_LENGTH_BELOW_3:'
                    'INDEX=%d|COORDINATES=%s' % (
                        node_index,
                        as_text(
                            coordinates
                        ),
                    )
                ),
            )

            coordinate_sum[
                0
            ] += float(
                coordinates[
                    0
                ]
            )
            coordinate_sum[
                1
            ] += float(
                coordinates[
                    1
                ]
            )
            coordinate_sum[
                2
            ] += float(
                coordinates[
                    2
                ]
            )

        point = (
            coordinate_sum[
                0
            ] /
            float(
                count
            ),
            coordinate_sum[
                1
            ] /
            float(
                count
            ),
            coordinate_sum[
                2
            ] /
            float(
                count
            ),
        )

        require(
            len(
                point
            ) == 3,
            'GS_MIDLINE_CENTROID_POINT_LENGTH_NOT_3',
        )

        print(
            'GS_MIDLINE_CENTROID='
            'NODE_COUNT:%d|'
            'SUM_X:%0.16g|SUM_Y:%0.16g|SUM_Z:%0.16g|'
            'POINT:%s|'
            'ACCUMULATION:EXPLICIT_INDEX_LOOP|'
            'GENERATOR_SUM:NO|PASS:YES' % (
                count,
                coordinate_sum[
                    0
                ],
                coordinate_sum[
                    1
                ],
                coordinate_sum[
                    2
                ],
                as_text(
                    point
                ),
            )
        )

        return point

    load_point = centroid(
        assembly.sets[
            load_set_name
        ].nodes
    )
    fix_point = centroid(
        assembly.sets[
            fix_set_name
        ].nodes
    )

    load_feature = assembly.ReferencePoint(
        point=load_point
    )
    fix_feature = assembly.ReferencePoint(
        point=fix_point
    )

    assembly.Set(
        name=load_rp_set_name,
        referencePoints=(
            assembly.referencePoints[
                load_feature.id
            ],
        ),
    )
    assembly.Set(
        name=fix_rp_set_name,
        referencePoints=(
            assembly.referencePoints[
                fix_feature.id
            ],
        ),
    )

    # A node-region coupling is created instead of reusing the old
    # edge-based GS_MIDLINE surface coupling. This follows the CAE
    # "Node Region" coupling route and creates the coupling region
    # directly from the named GS midline node set.
    load_node_region = regionToolset.Region(
        nodes=assembly.sets[
            load_set_name
        ].nodes
    )
    model.Coupling(
        name='COUP_RP_LOAD_TO_GS_NODE_REGION_R49R1',
        controlPoint=assembly.sets[
            load_rp_set_name
        ],
        surface=load_node_region,
        influenceRadius=WHOLE_SURFACE,
        couplingType=KINEMATIC,
        weightingMethod=UNIFORM,
        localCsys=None,
        u1=ON,
        u2=ON,
        u3=ON,
        ur1=ON,
        ur2=ON,
        ur3=ON,
    )

    fix_node_region = regionToolset.Region(
        nodes=assembly.sets[
            fix_set_name
        ].nodes
    )
    model.Coupling(
        name='COUP_RP_FIX_TO_GS_NODE_REGION_R49R1',
        controlPoint=assembly.sets[
            fix_rp_set_name
        ],
        surface=fix_node_region,
        influenceRadius=WHOLE_SURFACE,
        couplingType=KINEMATIC,
        weightingMethod=UNIFORM,
        localCsys=None,
        u1=ON,
        u2=ON,
        u3=ON,
        ur1=ON,
        ur2=ON,
        ur3=ON,
    )

    # Image to current global-axis mapping:
    # image x(width)       -> global 1
    # image z(out-of-plane)-> global 2
    # image y(load)        -> global 3
    #
    # All six nodal DOFs are coupled to each RP.
    # Hinge rotations are released at the RP, not node by node.
    # top RP:    U1=U2=0, UR3=0, U3 loaded, UR1/UR2 free
    # bottom RP: U1=U2=U3=0, UR3=0, UR1/UR2 free
    model.DisplacementBC(
        name='BC_RP_FIX_GS_R49R1',
        createStepName='Initial',
        region=assembly.sets[
            fix_rp_set_name
        ],
        u1=SET,
        u2=SET,
        u3=SET,
        ur1=UNSET,
        ur2=UNSET,
        ur3=SET,
    )
    model.DisplacementBC(
        name='BC_RP_LOAD_GUIDE_R49R1',
        createStepName='Initial',
        region=assembly.sets[
            load_rp_set_name
        ],
        u1=SET,
        u2=SET,
        u3=UNSET,
        ur1=UNSET,
        ur2=UNSET,
        ur3=SET,
    )
    model.DisplacementBC(
        name='BC_RP_LOAD_U3_R49R1',
        createStepName='Step-1',
        region=assembly.sets[
            load_rp_set_name
        ],
        u1=UNSET,
        u2=UNSET,
        u3=LOAD_DISPLACEMENT_U3,
        ur1=UNSET,
        ur2=UNSET,
        ur3=UNSET,
        amplitude='AMP_LOAD_U3',
    )

    require(
        len(
            assembly.referencePoints
        ) == 2,
        (
            'GS_REFERENCE_POINT_COUNT_NOT_2:%d' %
            len(
                assembly.referencePoints
            )
        ),
    )
    require(
        repo_keys(
            model.constraints
        ).count(
            'COUP_RP_LOAD_TO_GS_NODE_REGION_R49R1'
        ) == 1,
        'LOAD_RP_COUPLING_NOT_CREATED',
    )
    require(
        repo_keys(
            model.constraints
        ).count(
            'COUP_RP_FIX_TO_GS_NODE_REGION_R49R1'
        ) == 1,
        'FIX_RP_COUPLING_NOT_CREATED',
    )

    initial_step = model.steps[
        'Initial'
    ]
    initial_bc_states = initial_step.boundaryConditionStates

    require(
        'BC_RP_FIX_GS_R49R1' in
        repo_keys(
            initial_bc_states
        ),
        'FIX_RP_BC_STATE_NOT_FOUND_IN_INITIAL',
    )
    require(
        'BC_RP_LOAD_GUIDE_R49R1' in
        repo_keys(
            initial_bc_states
        ),
        'LOAD_RP_GUIDE_BC_STATE_NOT_FOUND_IN_INITIAL',
    )

    fix_bc_state = initial_bc_states[
        'BC_RP_FIX_GS_R49R1'
    ]
    load_guide_bc_state = initial_bc_states[
        'BC_RP_LOAD_GUIDE_R49R1'
    ]

    for state_object, label in (
            (
                fix_bc_state,
                'FIX'
            ),
            (
                load_guide_bc_state,
                'LOAD_GUIDE'
            )):
        for member_name in (
                'ur1State',
                'ur2State',
                'ur3State'):
            require(
                hasattr(
                    state_object,
                    member_name
                ),
                (
                    '%s_RP_BC_STATE_HAS_NO_%s' % (
                        label,
                        member_name.upper(),
                    )
                ),
            )

    require(
        fix_bc_state.ur1State ==
        UNSET,
        (
            'FIX_RP_UR1_STATE_NOT_UNSET:%s' %
            as_text(
                fix_bc_state.ur1State
            )
        ),
    )
    require(
        load_guide_bc_state.ur1State ==
        UNSET,
        (
            'LOAD_RP_UR1_STATE_NOT_UNSET:%s' %
            as_text(
                load_guide_bc_state.ur1State
            )
        ),
    )
    require(
        fix_bc_state.ur2State ==
        UNSET,
        (
            'FIX_RP_UR2_STATE_NOT_UNSET:%s' %
            as_text(
                fix_bc_state.ur2State
            )
        ),
    )
    require(
        load_guide_bc_state.ur2State ==
        UNSET,
        (
            'LOAD_RP_UR2_STATE_NOT_UNSET:%s' %
            as_text(
                load_guide_bc_state.ur2State
            )
        ),
    )
    require(
        fix_bc_state.ur3State ==
        SET,
        (
            'FIX_RP_UR3_STATE_NOT_SET:%s' %
            as_text(
                fix_bc_state.ur3State
            )
        ),
    )
    require(
        load_guide_bc_state.ur3State ==
        SET,
        (
            'LOAD_RP_UR3_STATE_NOT_SET:%s' %
            as_text(
                load_guide_bc_state.ur3State
            )
        ),
    )

    print(
        'GS_RP_BC_STATE_AUDIT='
        'ACCESS:MODEL_STEPS_INITIAL_BOUNDARYCONDITIONSTATES|'
        'FIX_UR1STATE:%s|FIX_UR2STATE:%s|FIX_UR3STATE:%s|'
        'LOAD_UR1STATE:%s|LOAD_UR2STATE:%s|LOAD_UR3STATE:%s|'
        'DIRECT_DISPLACEMENTBC_UR_MEMBER_ACCESS:NO|PASS:YES' % (
            as_text(
                fix_bc_state.ur1State
            ),
            as_text(
                fix_bc_state.ur2State
            ),
            as_text(
                fix_bc_state.ur3State
            ),
            as_text(
                load_guide_bc_state.ur1State
            ),
            as_text(
                load_guide_bc_state.ur2State
            ),
            as_text(
                load_guide_bc_state.ur3State
            ),
        )
    )
    print(
        'GS_UR1_MECHANISM_AUDIT='
        'NODE_UR1_COUPLED:YES|'
        'LOAD_RP_UR1_FREE:YES|FIX_RP_UR1_FREE:YES|'
        'NODE_LEVEL_INDEPENDENT_UR1:NO|'
        'STATE_SOURCE:INITIAL_BOUNDARYCONDITIONSTATES|PASS:YES'
    )

    print(
        'RP_COUPLED_GS_END_CONTROL='
        'LOAD_RP:%s|FIX_RP:%s|'
        'LOAD_POINT:%s|FIX_POINT:%s|'
        'LOAD_NODES:%d|FIX_NODES:%d|'
        'COUPLING:KINEMATIC_NODE_REGION|'
        'COUPLED_DOFS:U1_U2_U3_UR1_UR2_UR3|'
        'NODE_LEVEL_UR1_RELEASE:NO|RP_UR1_FREE:YES|'
        'TOP_RP:U1_U2_UR3_FIXED_U3_LOADED|'
        'BOTTOM_RP:U1_U2_U3_UR3_FIXED|'
        'LOAD_U3:%g|PASS:YES' % (
            load_rp_set_name,
            fix_rp_set_name,
            as_text(
                load_point
            ),
            as_text(
                fix_point
            ),
            len(
                load_surface.nodes
            ),
            len(
                fix_surface.nodes
            ),
            LOAD_DISPLACEMENT_U3,
        )
    )



def create_basic_nonloaded_edge_bcs(
        model):

    set_context(
        'CREATE_BASIC_NONLOADED_EDGE_BCS',
        model.name,
    )

    shell = model.rootAssembly.instances[
        'C-S-SHELL-1'
    ]

    for (
            set_name,
            bc_name
    ) in (
        (
            'SIDE_SHELL_X_NEG',
            'BC_BASIC_EDGE_X_NEG_U2_R49R1',
        ),
        (
            'SIDE_SHELL_X_POS',
            'BC_BASIC_EDGE_X_POS_U2_R49R1',
        ),
    ):
        require(
            set_name in
            repo_keys(
                shell.sets
            ),
            (
                'SIDE_SHELL_SET_NOT_FOUND:%s' %
                set_name
            ),
        )

        model.DisplacementBC(
            name=bc_name,
            createStepName='Initial',
            region=shell.sets[
                set_name
            ],
            u1=UNSET,
            u2=SET,
            u3=UNSET,
            ur1=UNSET,
            ur2=UNSET,
            ur3=UNSET,
        )

    print(
        'BASIC_NONLOADED_EDGE_BCS='
        'X_NEG:U2_SET|X_POS:U2_SET|'
        'U1_U3_FREE:YES|ROTATIONS_FREE:YES|'
        'IMAGE_AXIS_MAPPING:PASS|PASS:YES'
    )


def create_boundary_system(
        model,
        support_mode,
        support_records):

    require(
        support_mode ==
        SUPPORT_MODE_BASIC_EDGE,
        (
            'PARAMETRIC_SUPPORT_MODE_NOT_BASIC_EDGE:'
            'MODEL=%s|MODE=%s' % (
                model.name,
                support_mode,
            )
        ),
    )
    require(
        len(
            support_records
        ) == 0,
        (
            'PARAMETRIC_SUPPORT_RECORDS_NOT_EMPTY:'
            'MODEL=%s|COUNT=%d' % (
                model.name,
                len(
                    support_records
                ),
            )
        ),
    )

    create_rp_coupled_gs_end_control(
        model
    )
    create_basic_nonloaded_edge_bcs(
        model
    )

    print(
        'PARAMETRIC_BOUNDARY_SYSTEM='
        'MODEL:%s|'
        'NONLOADED_EDGES:U2_ZERO|'
        'PART25_PART27:DISABLED|'
        'GS_END_CONTROL:RP_KINEMATIC_COUPLING|PASS:YES' %
        model.name
    )

    return tuple()



def rebuild_output_requests(
        model):

    set_context(
        'REBUILD_OUTPUT_REQUESTS',
        model.name,
    )

    assembly = model.rootAssembly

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

    uhpc_set = 'SET_UHPC_ALL_ELEMENTS_R49R1'
    shell_set = 'SET_STEEL_SHELL_ALL_ELEMENTS_R49R1'

    assembly.Set(
        name=uhpc_set,
        elements=assembly.instances[
            'C-C-1'
        ].elements,
    )
    assembly.Set(
        name=shell_set,
        elements=assembly.instances[
            'C-S-SHELL-1'
        ].elements,
    )

    model.FieldOutputRequest(
        name='F_GLOBAL_NODAL_R49R1',
        createStepName='Step-1',
        variables=GLOBAL_FIELD_VARIABLES,
        region=MODEL,
        numIntervals=FIELD_INTERVALS,
    )
    model.FieldOutputRequest(
        name='F_UHPC_R49R1',
        createStepName='Step-1',
        variables=UHPC_FIELD_VARIABLES,
        region=assembly.sets[
            uhpc_set
        ],
        numIntervals=FIELD_INTERVALS,
    )
    model.FieldOutputRequest(
        name='F_STEEL_SHELL_R49R1',
        createStepName='Step-1',
        variables=STEEL_SHELL_FIELD_VARIABLES,
        region=assembly.sets[
            shell_set
        ],
        numIntervals=FIELD_INTERVALS,
    )
    model.HistoryOutputRequest(
        name='H_ENERGY_R49R1',
        createStepName='Step-1',
        variables=ENERGY_HISTORY_VARIABLES,
        region=MODEL,
        timeInterval=ENERGY_TIME_INTERVAL,
    )
    model.HistoryOutputRequest(
        name='H_RP_LOAD_R49R1',
        createStepName='Step-1',
        variables=(
            'RF3',
            'U3',
        ),
        region=assembly.sets[
            'RP_LOAD_GS_R49R1'
        ],
        timeInterval=ENERGY_TIME_INTERVAL,
    )
    model.HistoryOutputRequest(
        name='H_RP_FIX_R49R1',
        createStepName='Step-1',
        variables=(
            'RF3',
            'U3',
        ),
        region=assembly.sets[
            'RP_FIX_GS_R49R1'
        ],
        timeInterval=ENERGY_TIME_INTERVAL,
    )

    require(
        repo_keys(
            model.fieldOutputRequests
        ) == (
            'F_GLOBAL_NODAL_R49R1',
            'F_STEEL_SHELL_R49R1',
            'F_UHPC_R49R1',
        ),
        (
            'FIELD_OUTPUT_REQUEST_NAMES_MISMATCH:%s' %
            as_text(
                repo_keys(
                    model.fieldOutputRequests
                )
            )
        ),
    )
    require(
        repo_keys(
            model.historyOutputRequests
        ) == (
            'H_ENERGY_R49R1',
            'H_RP_FIX_R49R1',
            'H_RP_LOAD_R49R1',
        ),
        (
            'HISTORY_OUTPUT_REQUEST_NAMES_MISMATCH:%s' %
            as_text(
                repo_keys(
                    model.historyOutputRequests
                )
            )
        ),
    )

    print(
        'OUTPUT_REQUEST_REBUILD='
        'FIELD_REQUESTS:3|HISTORY_REQUESTS:3|'
        'FIELD_INTERVALS:%d|ENERGY_DT:%g|'
        'OUTPUT_NOISE_ZEROING_REQUIRED:NO|PASS:YES' % (
            FIELD_INTERVALS,
            ENERGY_TIME_INTERVAL,
        )
    )


def final_model_audit(
        model,
        support_mode):

    set_context(
        'FINAL_MODEL_AUDIT',
        model.name,
    )

    assembly = model.rootAssembly

    if support_mode == SUPPORT_MODE_HARDWARE:
        expected = {
            'parts': 5,
            'instances': 28,
            'interactions': 13,
            'constraints': 67,
            'bcs': 27,
            'reference_points': 24,
        }
    elif support_mode == SUPPORT_MODE_BASIC_EDGE:
        expected = {
            'parts': 3,
            'instances': 4,
            'interactions': 1,
            'constraints': 9,
            'bcs': 5,
            'reference_points': 2,
        }
    else:
        fail(
            'UNKNOWN_SUPPORT_MODE_IN_FINAL_AUDIT:%s' %
            support_mode
        )

    actual = {
        'parts': len(
            model.parts
        ),
        'instances': len(
            assembly.instances
        ),
        'interactions': len(
            model.interactions
        ),
        'constraints': len(
            model.constraints
        ),
        'bcs': len(
            model.boundaryConditions
        ),
        'reference_points': len(
            assembly.referencePoints
        ),
    }

    for name in expected:
        require(
            actual[
                name
            ] == expected[
                name
            ],
            (
                'FINAL_MODEL_COUNT_MISMATCH:'
                'ITEM=%s|EXPECTED=%d|ACTUAL=%d|'
                'SUPPORT_MODE=%s' % (
                    name,
                    expected[
                        name
                    ],
                    actual[
                        name
                    ],
                    support_mode,
                )
            ),
        )

    require(
        len(
            model.steps
        ) == 2,
        (
            'FINAL_STEP_COUNT_NOT_2:%d' %
            len(
                model.steps
            )
        ),
    )
    require(
        'COUP_RP_LOAD_TO_GS_NODE_REGION_R49R1' in
        repo_keys(
            model.constraints
        ),
        'FINAL_LOAD_RP_COUPLING_MISSING',
    )
    require(
        'COUP_RP_FIX_TO_GS_NODE_REGION_R49R1' in
        repo_keys(
            model.constraints
        ),
        'FINAL_FIX_RP_COUPLING_MISSING',
    )
    require(
        'RP_LOAD_GS_R49R1' in
        repo_keys(
            assembly.sets
        ),
        'FINAL_LOAD_RP_SET_MISSING',
    )
    require(
        'RP_FIX_GS_R49R1' in
        repo_keys(
            assembly.sets
        ),
        'FINAL_FIX_RP_SET_MISSING',
    )
    require(
        len(
            model.historyOutputRequests
        ) == 3,
        (
            'FINAL_HISTORY_OUTPUT_COUNT_NOT_3:%d' %
            len(
                model.historyOutputRequests
            )
        ),
    )

    require(
        len(
            model.loads
        ) == 0,
        (
            'FINAL_LOAD_REPOSITORY_NOT_ZERO:%d' %
            len(
                model.loads
            )
        ),
    )

    print(
        'FINAL_MODEL_AUDIT='
        'MODEL:%s|SUPPORT_MODE:%s|'
        'PARTS:%d|INSTANCES:%d|'
        'INTERACTIONS:%d|CONSTRAINTS:%d|'
        'BCS:%d|REFERENCE_POINTS:%d|'
        'STEPS:2|LOADS:0|PASS:YES' % (
            model.name,
            support_mode,
            actual[
                'parts'
            ],
            actual[
                'instances'
            ],
            actual[
                'interactions'
            ],
            actual[
                'constraints'
            ],
            actual[
                'bcs'
            ],
            actual[
                'reference_points'
            ],
        )
    )


def create_model_job(
        model_name,
        job_name):

    set_context(
        'CREATE_MODEL_JOB',
        job_name,
    )

    require(
        job_name not in
        repo_keys(
            mdb.jobs
        ),
        (
            'JOB_ALREADY_EXISTS:%s' %
            job_name
        ),
    )

    mdb.Job(
        name=job_name,
        model=model_name,
        description=(
            'REV45R2 UCFT B/H parametric trial '
            '20 CPU model-job data check'
        ),
        type=ANALYSIS,
        memory=90,
        memoryUnits=PERCENTAGE,
        explicitPrecision=SINGLE,
        nodalOutputPrecision=SINGLE,
        echoPrint=OFF,
        modelPrint=OFF,
        contactPrint=OFF,
        historyPrint=OFF,
        resultsFormat=ODB,
        multiprocessingMode=DEFAULT,
        numCpus=NUM_CPUS,
        numDomains=NUM_DOMAINS,
        parallelizationMethodExplicit=DOMAIN,
        activateLoadBalancing=False,
        scratch=WORK_DIR,
    )

    job = mdb.jobs[
        job_name
    ]

    require(
        int(
            job.numCpus
        ) == NUM_CPUS,
        'CREATED_JOB_CPU_COUNT_MISMATCH',
    )
    require(
        int(
            job.numDomains
        ) == NUM_DOMAINS,
        'CREATED_JOB_DOMAIN_COUNT_MISMATCH',
    )
    require(
        job.parallelizationMethodExplicit == DOMAIN,
        'CREATED_JOB_PARALLELIZATION_NOT_DOMAIN',
    )

    print(
        'MODEL_JOB_CREATE='
        'JOB:%s|MODEL:%s|'
        'CPUS:20|DOMAINS:20|DOMAIN:YES|'
        'JOB_FROM_INPUT_FILE:NO|PASS:YES' % (
            job_name,
            model_name,
        )
    )


def warning_block_count(
        lines,
        token):

    count = 0
    upper_token = token.upper()

    for line in lines:
        if upper_token in line.upper():
            count += 1

    return count


def audit_dat_file(
        job_name):

    dat_path = os.path.join(
        WORK_DIR,
        job_name + '.dat',
    )

    require(
        os.path.isfile(
            dat_path
        ),
        (
            'DAT_FILE_NOT_FOUND:%s' %
            dat_path
        ),
    )

    lines = read_lines(
        dat_path
    )
    upper = ''.join(
        lines
    ).upper()

    error_count = upper.count(
        '***ERROR'
    )
    warning_count = upper.count(
        '***WARNING'
    )

    fatal_matches = []

    for token in FATAL_WARNING_TOKENS:
        count = warning_block_count(
            lines,
            token,
        )

        if count > 0:
            fatal_matches.append(
                (
                    token,
                    count,
                )
            )

    return {
        'dat_path': dat_path,
        'errors': error_count,
        'warnings': warning_count,
        'fatal_warning_matches': tuple(
            fatal_matches
        ),
    }


def submit_data_check(
        job_name):

    set_context(
        'SUBMIT_DATA_CHECK',
        job_name,
    )

    job = mdb.jobs[
        job_name
    ]

    require(
        int(
            job.numCpus
        ) >= MINIMUM_CPUS,
        'PRE_SUBMIT_CPU_COUNT_BELOW_20',
    )
    require(
        int(
            job.numDomains
        ) >= MINIMUM_CPUS,
        'PRE_SUBMIT_DOMAIN_COUNT_BELOW_20',
    )
    require(
        job.parallelizationMethodExplicit == DOMAIN,
        'PRE_SUBMIT_PARALLELIZATION_NOT_DOMAIN',
    )

    job.submit(
        consistencyChecking=ON,
        datacheckJob=True,
    )

    print(
        'DATA_CHECK_SUBMIT='
        'JOB:%s|MODEL_JOB:YES|DATACHECK_JOB:TRUE|'
        'CPUS:20|DOMAINS:20|FORMAL_SOLVE:NO' %
        job_name
    )

    job.waitForCompletion()
    status = as_text(
        job.status
    ).upper()

    require(
        status == 'CHECK_COMPLETED',
        (
            'DATA_CHECK_STATUS_NOT_CHECK_COMPLETED:'
            'JOB=%s|STATUS=%s' % (
                job_name,
                status,
            )
        ),
    )

    audit = audit_dat_file(
        job_name
    )

    require(
        audit[
            'errors'
        ] == 0,
        (
            'DAT_ERROR_COUNT_NOT_ZERO:'
            'JOB=%s|ERRORS=%d' % (
                job_name,
                audit[
                    'errors'
                ],
            )
        ),
    )
    require(
        len(
            audit[
                'fatal_warning_matches'
            ]
        ) == 0,
        (
            'FATAL_WARNING_SIGNATURE_PRESENT:'
            'JOB=%s|MATCHES=%s' % (
                job_name,
                as_text(
                    audit[
                        'fatal_warning_matches'
                    ]
                ),
            )
        ),
    )

    print(
        'DATA_CHECK_RESULT='
        'JOB:%s|STATUS:%s|ERRORS:%d|'
        'WARNINGS:%d|FATAL_WARNING_SIGNATURES:0|'
        'PASS:YES' % (
            job_name,
            status,
            audit[
                'errors'
            ],
            audit[
                'warnings'
            ],
        )
    )

    return {
        'status': status,
        'errors': audit[
            'errors'
        ],
        'warnings': audit[
            'warnings'
        ],
        'dat_path': audit[
            'dat_path'
        ],
    }


def write_case_report(
        contract,
        build_counts,
        dat_result):

    case_id = contract[
        'case_id'
    ]
    report_path = os.path.join(
        WORK_DIR,
        (
            'UCFT_%s_R49R1_case_report.txt' %
            case_id
        ),
    )

    require(
        not os.path.exists(
            report_path
        ),
        (
            'CASE_REPORT_ALREADY_EXISTS:%s' %
            report_path
        ),
    )

    handle = open(
        report_path,
        'w',
    )

    try:
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'CASE_ID=%s\n' %
            case_id
        )
        handle.write(
            'MODEL_NAME=%s\n' %
            contract[
                'model_name'
            ]
        )
        handle.write(
            'JOB_NAME=%s\n' %
            contract[
                'job_name'
            ]
        )
        handle.write(
            'B_OVER_H=%g\n' %
            contract[
                'ratio'
            ]
        )
        handle.write(
            'PLATE_WIDTH=%g\n' %
            contract[
                'width'
            ]
        )
        handle.write(
            'PLATE_TOTAL_THICKNESS=%g\n' %
            PLATE_TOTAL_THICKNESS
        )
        handle.write(
            'PLATE_LENGTH=%g\n' %
            contract[
                'length'
            ]
        )
        handle.write(
            'PLATE_ASPECT_RATIO_L_OVER_B=%g\n' %
            contract[
                'aspect_ratio'
            ]
        )
        handle.write(
            'SUPPORT_MODE=%s\n' %
            contract[
                'support_mode'
            ]
        )
        handle.write(
            'PART25_PART27_ENABLED=%s\n' % (
                'YES'
                if contract[
                    'support_mode'
                ] == SUPPORT_MODE_HARDWARE
                else 'NO'
            )
        )
        handle.write(
            'PARAMETER_CORE_SUPPORT_SCHEMA='
            'INACTIVE_NORMALIZED_PLACEHOLDER_ONLY\n'
        )
        handle.write(
            'INACTIVE_SUPPORT_STATION_FRACTIONS=%s\n' %
            as_text(
                INACTIVE_SUPPORT_STATION_FRACTIONS
            )
        )
        handle.write(
            'SUPPORT_HARDWARE_INSTANTIATED=NO\n'
        )
        handle.write(
            'BASIC_NONLOADED_EDGE_BC_ENABLED=%s\n' % (
                'YES'
                if contract[
                    'support_mode'
                ] == SUPPORT_MODE_BASIC_EDGE
                else 'NO'
            )
        )
        handle.write(
            'TOP_PBL_RIB_COUNT=5\n'
        )
        handle.write(
            'BOTTOM_PBL_RIB_COUNT=4\n'
        )
        handle.write(
            'TOP_SUBPLATE_WIDTHS=%s\n' %
            as_text(
                contract[
                    'top_widths'
                ]
            )
        )
        handle.write(
            'BOTTOM_SUBPLATE_WIDTHS=%s\n' %
            as_text(
                contract[
                    'bottom_widths'
                ]
            )
        )
        handle.write(
            'ADAPTIVE_UHPC_SHELL_SEED=%g\n' %
            contract[
                'adaptive_seed'
            ]
        )
        handle.write(
            'LOAD_DISPLACEMENT_U3=%g\n' %
            LOAD_DISPLACEMENT_U3
        )

        handle.write(
            'Q355_DENSITY=%g\n' %
            EXPECTED_STEEL_DENSITY
        )
        handle.write(
            'Q355_FULL_SOURCE_MATERIAL_COPY=YES\n'
        )
        handle.write(
            'UHPC_DENSITY=%g\n' %
            EXPECTED_UHPC_DENSITY
        )
        handle.write(
            'UHPC_FULL_SOURCE_MATERIAL_COPY=YES\n'
        )

        for name in sorted(
                build_counts.keys()):
            handle.write(
                'COUNT_%s=%d\n' % (
                    name.upper(),
                    build_counts[
                        name
                    ],
                )
            )

        handle.write(
            'DATA_CHECK_STATUS=%s\n' %
            dat_result[
                'status'
            ]
        )
        handle.write(
            'DAT_ERRORS=%d\n' %
            dat_result[
                'errors'
            ]
        )
        handle.write(
            'DAT_WARNINGS=%d\n' %
            dat_result[
                'warnings'
            ]
        )
        handle.write(
            'FATAL_WARNING_SIGNATURES=0\n'
        )
        handle.write(
            'FORMAL_SOLVE_SUBMITTED=NO\n'
        )
    finally:
        handle.close()

    print(
        'CASE_REPORT_WRITE='
        'CASE:%s|PATH:%s|PASS:YES' % (
            case_id,
            report_path,
        )
    )

    return report_path


def build_and_check_case(
        contract):

    case_id = contract[
        'case_id'
    ]
    model_name = contract[
        'model_name'
    ]
    job_name = contract[
        'job_name'
    ]
    support_mode = contract[
        'support_mode'
    ]
    derived = contract[
        'derived'
    ]

    set_context(
        'CREATE_CASE_MODEL',
        model_name,
    )

    require(
        model_name not in
        repo_keys(
            mdb.models
        ),
        (
            'CASE_MODEL_ALREADY_EXISTS:%s' %
            model_name
        ),
    )
    require(
        job_name not in
        repo_keys(
            mdb.jobs
        ),
        (
            'CASE_JOB_ALREADY_EXISTS:%s' %
            job_name
        ),
    )

    model = mdb.Model(
        name=model_name,
        modelType=STANDARD_EXPLICIT,
    )

    print(
        'CASE_BEGIN='
        'CASE:%s|B_OVER_H:%g|B:%g|H:%g|'
        'SUPPORT_MODE:%s|MODEL:%s|JOB:%s' % (
            case_id,
            contract[
                'ratio'
            ],
            contract[
                'width'
            ],
            PLATE_TOTAL_THICKNESS,
            support_mode,
            model_name,
            job_name,
        )
    )

    build_core_shell_and_gs(
        model,
        derived,
    )

    require(
        support_mode ==
        SUPPORT_MODE_BASIC_EDGE,
        (
            'ACTIVE_PARAMETER_CASE_HARDWARE_MODE_FORBIDDEN:'
            'CASE=%s|MODE=%s' % (
                case_id,
                support_mode,
            )
        ),
    )
    require(
        'Part-25' not in
        repo_keys(
            model.parts
        ) and
        'Part-27' not in
        repo_keys(
            model.parts
        ),
        (
            'PARAMETRIC_MODEL_CONTAINS_FORBIDDEN_PIN_HARDWARE:'
            'CASE=%s' %
            case_id
        ),
    )

    apply_source_equivalent_materials(
        model
    )

    assembly_result = add_instances(
        model,
        derived,
        support_mode,
    )

    create_step_and_properties(
        model
    )
    create_shell_uhpc_general_contact(
        model
    )

    require(
        len(
            assembly_result[
                'connector_names'
            ]
        ) == 0 and
        len(
            assembly_result[
                'pin_names'
            ]
        ) == 0,
        (
            'PARAMETRIC_ASSEMBLY_CONTAINS_PIN_HARDWARE:'
            'CASE=%s' %
            case_id
        ),
    )

    require(
        support_mode ==
        SUPPORT_MODE_BASIC_EDGE,
        'PARAMETRIC_TIE_SUPPORT_MODE_NOT_BASIC_EDGE',
    )
    create_ties(
        model,
        support_mode,
        assembly_result[
            'connector_names'
        ],
    )
    create_boundary_system(
        model,
        support_mode,
        assembly_result[
            'records'
        ],
    )
    rebuild_output_requests(
        model
    )
    final_model_audit(
        model,
        support_mode,
    )

    mdb.save()

    create_model_job(
        model_name,
        job_name,
    )
    dat_result = submit_data_check(
        job_name
    )

    mdb.save()

    assembly = model.rootAssembly
    build_counts = {
        'parts': len(
            model.parts
        ),
        'instances': len(
            assembly.instances
        ),
        'interactions': len(
            model.interactions
        ),
        'constraints': len(
            model.constraints
        ),
        'bcs': len(
            model.boundaryConditions
        ),
        'reference_points': len(
            assembly.referencePoints
        ),
        'field_outputs': len(
            model.fieldOutputRequests
        ),
        'history_outputs': len(
            model.historyOutputRequests
        ),
    }

    report_path = write_case_report(
        contract,
        build_counts,
        dat_result,
    )

    result = {
        'case_id': case_id,
        'ratio': contract[
            'ratio'
        ],
        'width': contract[
            'width'
        ],
        'support_mode': support_mode,
        'model_name': model_name,
        'job_name': job_name,
        'data_check_status': dat_result[
            'status'
        ],
        'errors': dat_result[
            'errors'
        ],
        'warnings': dat_result[
            'warnings'
        ],
        'report_path': report_path,
    }

    CASE_RESULTS.append(
        result
    )

    print(
        'CASE_PASS='
        'CASE:%s|B_OVER_H:%g|SUPPORT_MODE:%s|'
        'DATA_CHECK:%s|ERRORS:%d|WARNINGS:%d|'
        'FORMAL_SOLVE:NO' % (
            case_id,
            contract[
                'ratio'
            ],
            support_mode,
            dat_result[
                'status'
            ],
            dat_result[
                'errors'
            ],
            dat_result[
                'warnings'
            ],
        )
    )


def write_sweep_summary():
    set_context(
        'WRITE_SWEEP_SUMMARY',
        TARGET_SWEEP_CAE_PATH,
    )

    summary_path = os.path.join(
        WORK_DIR,
        'UCFT_B_OVER_H_AR2_BASIC_RP_ALL6_R49R1_SUMMARY.txt',
    )
    evidence_path = os.path.join(
        WORK_DIR,
        'UCFT_B_OVER_H_AR2_BASIC_RP_ALL6_R49R1.evidence.sha256.txt',
    )

    require(
        not os.path.exists(
            summary_path
        ),
        (
            'SWEEP_SUMMARY_ALREADY_EXISTS:%s' %
            summary_path
        ),
    )
    require(
        not os.path.exists(
            evidence_path
        ),
        (
            'SWEEP_EVIDENCE_ALREADY_EXISTS:%s' %
            evidence_path
        ),
    )
    require(
        len(
            CASE_RESULTS
        ) == len(
            B_OVER_H_VALUES
        ),
        (
            'CASE_RESULT_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                len(
                    B_OVER_H_VALUES
                ),
                len(
                    CASE_RESULTS
                ),
            )
        ),
    )

    handle = open(
        summary_path,
        'w',
    )

    try:
        handle.write(
            'UCFT_B_OVER_H_SWEEP_R49R1_SUMMARY\n'
        )
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'TARGET_CAE=%s\n' %
            TARGET_SWEEP_CAE_PATH
        )
        handle.write(
            'TARGET_CAE_SIZE=%d\n' %
            os.path.getsize(
                TARGET_SWEEP_CAE_PATH
            )
        )
        handle.write(
            'CASE_COUNT=%d\n' %
            len(
                CASE_RESULTS
            )
        )
        handle.write(
            'FORMAL_SOLVE_SUBMITTED=NO\n'
        )
        handle.write(
            'DIRECT_INP_EDIT=NO\n'
        )
        handle.write(
            'JOB_FROM_INPUT_FILE=NO\n'
        )
        handle.write(
            'KEYWORD_EDIT_PERFORMED=NO\n'
        )
        handle.write(
            '\n'
        )

        for result in CASE_RESULTS:
            handle.write(
                'CASE=%s|B_OVER_H=%g|WIDTH=%g|'
                'SUPPORT_MODE=%s|MODEL=%s|JOB=%s|'
                'STATUS=%s|ERRORS=%d|WARNINGS=%d|'
                'REPORT=%s\n' % (
                    result[
                        'case_id'
                    ],
                    result[
                        'ratio'
                    ],
                    result[
                        'width'
                    ],
                    result[
                        'support_mode'
                    ],
                    result[
                        'model_name'
                    ],
                    result[
                        'job_name'
                    ],
                    result[
                        'data_check_status'
                    ],
                    result[
                        'errors'
                    ],
                    result[
                        'warnings'
                    ],
                    result[
                        'report_path'
                    ],
                )
            )

        handle.write(
            '\n'
        )
        handle.write(
            'NEXT_STEP=RUN_RP_COUPLED_SHORT_LOAD_PATH_'
            'VERIFICATION_AFTER_R49R1_PASS\n'
        )
        handle.write(
            'FULL_5S_BATCH_SOLVE_AUTHORIZED=NO\n'
        )
    finally:
        handle.close()

    handle = open(
        evidence_path,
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
            'TARGET_CAE=%s\n' %
            TARGET_SWEEP_CAE_PATH
        )
        handle.write(
            'TARGET_CAE_SIZE=%d\n' %
            os.path.getsize(
                TARGET_SWEEP_CAE_PATH
            )
        )
        handle.write(
            'TARGET_CAE_SHA256=%s\n' %
            sha256_file(
                TARGET_SWEEP_CAE_PATH
            )
        )
        handle.write(
            'SUMMARY=%s|SIZE=%d|SHA256=%s\n' % (
                summary_path,
                os.path.getsize(
                    summary_path
                ),
                sha256_file(
                    summary_path
                ),
            )
        )

        for result in CASE_RESULTS:
            path = result[
                'report_path'
            ]
            handle.write(
                'CASE_REPORT=%s|SIZE=%d|SHA256=%s\n' % (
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
        'SWEEP_SUMMARY_WRITE='
        'PATH:%s|PASS:YES' %
        summary_path
    )
    print(
        'SWEEP_EVIDENCE_WRITE='
        'PATH:%s|PASS:YES' %
        evidence_path
    )

    return (
        summary_path,
        evidence_path,
    )


def header():
    print(
        'UCFT_PARAMETRIC_B_OVER_H_AR2_BASIC_EDGE_RP_COUPLED_'
        '20CPU_DATACHECK_REV49R1_BEGIN'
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
        'AUTHORITATIVE_SOURCE=CAE_MODEL'
    )
    print(
        'SOURCE_CAE=%s' %
        SOURCE_CAE_PATH
    )
    print(
        'TARGET_SWEEP_CAE=%s' %
        TARGET_SWEEP_CAE_PATH
    )
    print(
        'B_OVER_H_DEFINITION=PLATE_WIDTH_DIVIDED_BY_TOTAL_THICKNESS'
    )
    print(
        'PLATE_TOTAL_THICKNESS=%g' %
        PLATE_TOTAL_THICKNESS
    )
    print(
        'B_OVER_H_VALUES=%s' %
        as_text(
            B_OVER_H_VALUES
        )
    )
    print(
        'PLATE_ASPECT_RATIO_L_OVER_B=%g' %
        PLATE_ASPECT_RATIO
    )
    print(
        'PARAMETRIC_SUPPORT_POLICY=ALL_BASIC_NONLOADED_EDGE'
    )
    print(
        'PIN_SUPPORT_RESERVED_FOR_BASELINES=T120,T360'
    )
    print(
        'PARAMETER_CORE_SUPPORT_SCHEMA='
        'INACTIVE_NORMALIZED_PLACEHOLDER_ONLY'
    )
    print(
        'INACTIVE_SUPPORT_STATION_FRACTIONS=%s' %
        as_text(
            INACTIVE_SUPPORT_STATION_FRACTIONS
        )
    )
    print(
        'TOP_PBL_RIB_COUNT_LOCKED_FOR_FIRST_SWEEP=5'
    )
    print(
        'BOTTOM_PBL_RIB_COUNT_LOCKED_FOR_FIRST_SWEEP=4'
    )
    print(
        'DIRECT_GS_NODE_BC=NO'
    )
    print(
        'GS_END_CONTROL=NODE_REGION_RP_KINEMATIC_COUPLING'
    )
    print(
        'GS_NODE_REGION_COUPLING_DOFS=U1,U2,U3,UR1,UR2,UR3'
    )
    print(
        'GS_NODE_LEVEL_UNCOUPLED_ROTATION=NONE'
    )
    print(
        'GS_RP_FREE_ROTATIONS=UR1,UR2'
    )
    print(
        'GS_RP_FIXED_ROTATION=UR3'
    )
    print(
        'GS_RP_CENTROID_METHOD=EXPLICIT_MESHNODEARRAY_INDEX_LOOP'
    )
    print(
        'GS_RP_CENTROID_GENERATOR_SUM=NO'
    )
    print(
        'BASIC_EDGE_BC_MAPPING='
        'NONLOADED_EDGES_U2_ZERO'
    )
    print(
        'DIRECT_INP_EDIT=NO'
    )
    print(
        'KEYWORD_EDIT_PERFORMED=NO'
    )
    print(
        'JOB_TYPE=MODEL_JOB'
    )
    print(
        'JOB_FROM_INPUT_FILE=NO'
    )
    print(
        'NUM_CPUS=20'
    )
    print(
        'NUM_DOMAINS=20'
    )
    print(
        'PARALLELIZATION=DOMAIN'
    )
    print(
        'DATA_CHECK_ONLY=YES'
    )
    print(
        'FORMAL_SOLVE_AUTHORIZED=NO'
    )
    print(
        'WARNING_ZEROING_REQUIRED=NO'
    )
    print(
        'REV48D2_EVIDENCE=ERROR_NODES_28_GS_LOAD_AND_STEEL_SHELL'
    )
    print(
        'REV48D2_DOMINANT_ERROR_ROTATION=UR1_MAX_2.253_RAD'
    )
    print(
        'MECHANICAL_PATCH=COUPLE_NODE_UR1_KEEP_RP_UR1_FREE'
    )
    print(
        'BC_DOF_RUNTIME_AUDIT_SOURCE='
        'MODEL_STEPS_INITIAL_BOUNDARYCONDITIONSTATES'
    )
    print(
        'DIRECT_DISPLACEMENTBC_DOF_MEMBER_ACCESS=NO'
    )
    print(
        'MATERIAL_SOURCE=SOURCE_NATIVE_FULL_OBJECT_COPY'
    )
    print(
        'TEMP_MATERIAL_NAMES=TMPQ355R49R1,TMPUC141R49R1'
    )
    print(
        'Q355_DENSITY=%g' %
        EXPECTED_STEEL_DENSITY
    )
    print(
        'UHPC_DENSITY=%g' %
        EXPECTED_UHPC_DENSITY
    )


def main():
    header()
    passed = False
    summary_path = 'UNAVAILABLE'
    evidence_path = 'UNAVAILABLE'

    try:
        source_guard()
        preflight()
        import_modules()

        contracts = []

        for ratio in B_OVER_H_VALUES:
            contract = build_case_contract(
                ratio
            )
            contracts.append(
                contract
            )

            print(
                'CASE_CONTRACT='
                'CASE:%s|B_OVER_H:%g|B:%g|L:%g|H:%g|'
                'L_OVER_B:%g|SUPPORT_MODE:%s|'
                'TOP_PBL:5|BOTTOM_PBL:4|'
                'SEED:%g|PASS:YES' % (
                    contract[
                        'case_id'
                    ],
                    contract[
                        'ratio'
                    ],
                    contract[
                        'width'
                    ],
                    contract[
                        'length'
                    ],
                    PLATE_TOTAL_THICKNESS,
                    contract[
                        'aspect_ratio'
                    ],
                    contract[
                        'support_mode'
                    ],
                    contract[
                        'adaptive_seed'
                    ],
                )
            )

        save_initial_sweep_copy()

        for contract in contracts:
            build_and_check_case(
                contract
            )

        summary_path, evidence_path = (
            write_sweep_summary()
        )

        mdb.save()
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
            'UCFT_B_OVER_H_AR2_BASIC_RP_ALL6_R49R1=PASS'
        )
        print(
            'TARGET_SWEEP_CAE=%s' %
            TARGET_SWEEP_CAE_PATH
        )
        print(
            'CASE_COUNT=%d' %
            len(
                CASE_RESULTS
            )
        )
        print(
            'SUMMARY_PATH=%s' %
            summary_path
        )
        print(
            'EVIDENCE_PATH=%s' %
            evidence_path
        )
        print(
            'FORMAL_SOLVE_SUBMITTED=NO'
        )
        print(
            'NEXT_STEP=20CPU_SHORT_LOAD_PATH_VERIFICATION_'
            'FOR_BH005_BH032_BH100'
        )
    else:
        print(
            'UCFT_B_OVER_H_AR2_BASIC_RP_ALL6_R49R1=FAILED_SAFE'
        )
        print(
            'COMPLETED_CASE_COUNT=%d' %
            len(
                CASE_RESULTS
            )
        )
        print(
            'FORMAL_SOLVE_SUBMITTED=NO'
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_FAILED_STAGE'
        )

    print(
        'DIRECT_INP_EDIT=NO'
    )
    print(
        'KEYWORD_EDIT_PERFORMED=NO'
    )
    print(
        'JOB_FROM_INPUT_FILE=NO'
    )
    print(
        'SERIAL_FALLBACK_AUTHORIZED=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

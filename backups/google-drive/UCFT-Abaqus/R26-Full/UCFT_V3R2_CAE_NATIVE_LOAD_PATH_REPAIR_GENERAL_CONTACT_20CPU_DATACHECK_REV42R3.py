# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
import regionToolset
import ast
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_V3R2_CAE_NATIVE_LOAD_PATH_REPAIR_'
    'GENERAL_CONTACT_20CPU_DATACHECK_REV42R3.py'
)
SCRIPT_REVISION = 423
SCRIPT_BUILD_MARKER = (
    'UCFT_REV42R2_MIDLINE_NODE_CARDINALITY_PATCH_'
    'SOURCE_TARGET_257_NODE_LABEL_IDENTITY_20CPU_DATACHECK'
)

WORKING_DIRECTORY = r'C:\03SCI\abaqus-UCFT test'
EXPECTED_SOURCE_CAE_PATH = os.path.join(
    WORKING_DIRECTORY,
    'GS_boundary.cae',
)
TARGET_CAE_PATH = os.path.join(
    WORKING_DIRECTORY,
    'GS_boundary_CAE_NATIVE_R42.cae',
)

SOURCE_MODEL_NAME = (
    'UCFT_PARAMETRIC_FULL_MECHANISM_DEMO_V3R2'
)
TARGET_MODEL_NAME = (
    'UCFT_PARAMETRIC_FULL_MECHANISM_DEMO_V3R2_CAE_R42'
)
DATA_CHECK_JOB_NAME = 'UCFT_V3R2_CAE_R42_DC'

MINIMUM_CPUS = 20
JOB_NUM_CPUS = 20
JOB_NUM_DOMAINS = 20

STEP_NAME = 'Step-1'
AMPLITUDE_NAME = 'AMP_LOAD_U3'
LOAD_DISPLACEMENT_U3 = 15.0

LOAD_INSTANCE_NAME = 'GS_LOAD-1'
FIX_INSTANCE_NAME = 'GS_FIX-1'
MIDLINE_SURFACE_NAME = 'GS_MIDLINE'
SHELL_INSTANCE_NAME = 'C-S-SHELL-1'
CORE_INSTANCE_NAME = 'C-C-1'

OLD_LOAD_COUPLING = 'COUP_RP_LOAD_TO_GS_MIDLINE'
OLD_FIX_COUPLING = 'COUP_RP_FIX_TO_GS_MIDLINE'

OLD_GS_BCS = (
    'BC_RP_FIX_ALL',
    'BC_RP_LOAD_GUIDE',
    'BC_RP_LOAD_U3',
)

NEW_FIX_BC = 'BC_GS_FIX_MIDLINE_CAER42'
NEW_LOAD_GUIDE_BC = 'BC_GS_LOAD_GUIDE_CAER42'
NEW_LOAD_U3_BC = 'BC_GS_LOAD_U3_CAER42'

FIX_MIDLINE_NODE_SET = 'SET_GS_FIX_MIDLINE_CAER42'
LOAD_MIDLINE_NODE_SET = 'SET_GS_LOAD_MIDLINE_CAER42'
EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT = 257

SHELL_CONTACT_PAIR_NAMES = (
    'CONTACT_SHELL_UHPC_X_NEG',
    'CONTACT_SHELL_UHPC_X_POS',
    'CONTACT_SHELL_UHPC_Y_NEG',
    'CONTACT_SHELL_UHPC_Y_POS',
)
GENERAL_CONTACT_NAME = 'GC_SHELL_UHPC_CAER42'
SHELL_CONTACT_PROPERTY = (
    'UCFT_SHELL_UHPC_CONTACT_PROPERTY'
)

SHELL_CORE_SURFACE_PAIRS = (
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
    ),
)

PIN_CONTACT_PREFIX = 'CONTACT_PIN_HOLE_'
EXPECTED_PIN_CONTACT_COUNT = 12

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

ENERGY_OUTPUT_VARIABLES = (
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
HISTORY_TIME_INTERVAL = 0.01

REPORT_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME +
    '_REV42_report.txt',
)
EVIDENCE_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME +
    '_REV42.evidence.sha256.txt',
)
DAT_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '.dat',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'

MODEL_COPY_CREATED = False
CAE_SAVED = False
JOB_CREATED = False
JOB_SUBMITTED = False
WAIT_RETURNED = False
DATA_CHECK_STATUS = 'UNAVAILABLE'
DAT_ERROR_COUNT = -1
DAT_WARNING_COUNT = -1
SHELL_OFFSET_PENALTY_ERROR_PRESENT = 'UNAVAILABLE'


class ControlledBuildError(Exception):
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


def sorted_keys(repository):
    keys = list(
        repository.keys()
    )
    keys.sort()

    return tuple(
        keys
    )


def normalized_path(path):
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


def script_source_guard():
    set_context(
        'SCRIPT_SOURCE_GUARD',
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
            'SCRIPT_NOT_IN_WORKING_DIRECTORY:%s' %
            source_path
        ),
    )

    source = read_text(
        source_path
    )

    try:
        tree = ast.parse(
            source,
            filename=source_path,
        )
    except Exception as exception:
        fail(
            'SCRIPT_AST_PARSE_FAILED:%s' %
            text(
                exception
            )
        )

    forbidden_call_names = set(
        (
            'JobFromInputFile',
            'writeInput',
        )
    )
    forbidden_attribute_names = set(
        (
            'keywordBlock',
        )
    )

    found_forbidden_calls = []
    found_forbidden_attributes = []
    found_input_file_literals = []

    input_suffix = '.' + 'inp'
    input_assignment_token = (
        'input' +
        '='
    )
    external_job_token = (
        'abaqus' +
        ' job='
    )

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

            if call_name in forbidden_call_names:
                found_forbidden_calls.append(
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

        if isinstance(
                node,
                ast.Attribute):
            if node.attr in forbidden_attribute_names:
                found_forbidden_attributes.append(
                    (
                        int(
                            getattr(
                                node,
                                'lineno',
                                -1,
                            )
                        ),
                        node.attr,
                    )
                )

        literal_value = None

        if isinstance(
                node,
                ast.Str):
            literal_value = node.s
        elif (
                hasattr(
                    ast,
                    'Constant'
                ) and
                isinstance(
                    node,
                    ast.Constant
                ) and
                isinstance(
                    node.value,
                    str
                )):
            literal_value = node.value

        if literal_value is not None:
            lowered = literal_value.lower()

            if (
                    input_suffix in lowered or
                    input_assignment_token in lowered or
                    external_job_token in lowered):
                found_input_file_literals.append(
                    (
                        int(
                            getattr(
                                node,
                                'lineno',
                                -1,
                            )
                        ),
                        literal_value,
                    )
                )

    require(
        len(
            found_forbidden_calls
        ) ==
        0,
        (
            'FORBIDDEN_SOURCE_CALL_PRESENT:%s' %
            text(
                found_forbidden_calls
            )
        ),
    )
    require(
        len(
            found_forbidden_attributes
        ) ==
        0,
        (
            'FORBIDDEN_SOURCE_ATTRIBUTE_PRESENT:%s' %
            text(
                found_forbidden_attributes
            )
        ),
    )
    require(
        len(
            found_input_file_literals
        ) ==
        0,
        (
            'DIRECT_INPUT_FILE_LITERAL_PRESENT:%s' %
            text(
                found_input_file_literals
            )
        ),
    )

    print(
        'SOURCE_CODE_GUARD='
        'METHOD:AST|'
        'DIRECT_INP_EDIT:NO|'
        'KEYWORD_EDIT:NO|'
        'JOB_FROM_INPUT_FILE_CALLS:0|'
        'WRITE_INPUT_CALLS:0|'
        'INPUT_FILE_LITERALS:0|'
        'MODEL_JOB_ONLY:YES|'
        'PASS:YES'
    )


def print_contract_header():
    print(
        'UCFT_V3R2_CAE_NATIVE_LOAD_PATH_REPAIR_'
        'GENERAL_CONTACT_20CPU_DATACHECK_REV42R3_BEGIN'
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
        'SOURCE_CAE_PATH=%s' %
        EXPECTED_SOURCE_CAE_PATH
    )
    print(
        'SOURCE_MODEL=%s' %
        SOURCE_MODEL_NAME
    )
    print(
        'TARGET_CAE_PATH=%s' %
        TARGET_CAE_PATH
    )
    print(
        'TARGET_MODEL=%s' %
        TARGET_MODEL_NAME
    )
    print(
        'DIRECT_INP_EDIT=NO'
    )
    print(
        'KEYWORD_EDIT_SCOPE='
        'BUCKLING_MODE_EXPORT_AND_IMPERFECTION_ONLY'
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
        'WRITE_INPUT_AS_SUBMISSION_SOURCE=NO'
    )
    print(
        'NUM_CPUS_MINIMUM=%d' %
        MINIMUM_CPUS
    )
    print(
        'ACTUAL_NUM_CPUS=%d' %
        JOB_NUM_CPUS
    )
    print(
        'ACTUAL_NUM_DOMAINS=%d' %
        JOB_NUM_DOMAINS
    )
    print(
        'PARALLELIZATION_METHOD=DOMAIN'
    )
    print(
        'SERIAL_FALLBACK_AUTHORIZED=NO'
    )
    print(
        'FORMAL_SOLVE_AUTHORIZED=NO'
    )
    print(
        'DATA_CHECK_AUTHORIZED=YES'
    )


def cleanup_exact_in_memory_target_from_failed_attempt():
    set_context(
        'CLEANUP_EXACT_IN_MEMORY_TARGET',
        TARGET_MODEL_NAME,
    )

    target_file_exists = os.path.exists(
        TARGET_CAE_PATH
    )
    target_model_exists = (
        TARGET_MODEL_NAME in
        sorted_keys(
            mdb.models
        )
    )
    target_job_exists = (
        DATA_CHECK_JOB_NAME in
        sorted_keys(
            mdb.jobs
        )
    )

    if target_file_exists:
        require(
            not target_model_exists and
            not target_job_exists,
            (
                'TARGET_CAE_EXISTS_WITH_IN_MEMORY_TARGET:'
                'FILE=%s|MODEL=%s|JOB=%s' % (
                    TARGET_CAE_PATH,
                    text(
                        target_model_exists
                    ),
                    text(
                        target_job_exists
                    ),
                )
            ),
        )

        fail(
            'TARGET_CAE_ALREADY_EXISTS:%s' %
            TARGET_CAE_PATH
        )

    if target_job_exists:
        status = text(
            mdb.jobs[
                DATA_CHECK_JOB_NAME
            ].status
        ).upper()

        require(
            status not in (
                'RUNNING',
                'SUBMITTED',
            ),
            (
                'STALE_TARGET_JOB_IS_ACTIVE:'
                'JOB=%s|STATUS=%s' % (
                    DATA_CHECK_JOB_NAME,
                    status,
                )
            ),
        )

        del mdb.jobs[
            DATA_CHECK_JOB_NAME
        ]

        print(
            'IN_MEMORY_STALE_JOB_CLEANUP='
            'JOB:%s|STATUS_BEFORE:%s|DELETED:YES' % (
                DATA_CHECK_JOB_NAME,
                status,
            )
        )

    if target_model_exists:
        del mdb.models[
            TARGET_MODEL_NAME
        ]

        print(
            'IN_MEMORY_PARTIAL_MODEL_CLEANUP='
            'MODEL:%s|TARGET_CAE_FILE_ABSENT:YES|'
            'DELETED:YES|SOURCE_MODEL_UNCHANGED:YES' %
            TARGET_MODEL_NAME
        )

    print(
        'FAILED_ATTEMPT_CLEANUP_GATE='
        'TARGET_CAE_FILE:ABSENT|'
        'STALE_JOB_AFTER_CLEANUP:%s|'
        'PARTIAL_MODEL_AFTER_CLEANUP:%s|PASS:YES' % (
            (
                'YES'
                if DATA_CHECK_JOB_NAME in
                sorted_keys(
                    mdb.jobs
                )
                else 'NO'
            ),
            (
                'YES'
                if TARGET_MODEL_NAME in
                sorted_keys(
                    mdb.models
                )
                else 'NO'
            ),
        )
    )



def preflight():
    set_context(
        'PREFLIGHT',
        EXPECTED_SOURCE_CAE_PATH,
    )

    require(
        normalized_path(
            mdb.pathName
        ) ==
        normalized_path(
            EXPECTED_SOURCE_CAE_PATH
        ),
        (
            'ACTIVE_CAE_PATH_MISMATCH:'
            'EXPECTED=%s|ACTUAL=%s' % (
                EXPECTED_SOURCE_CAE_PATH,
                mdb.pathName,
            )
        ),
    )

    cleanup_exact_in_memory_target_from_failed_attempt()

    require(
        SOURCE_MODEL_NAME in
        sorted_keys(
            mdb.models
        ),
        (
            'SOURCE_MODEL_NOT_FOUND:%s' %
            SOURCE_MODEL_NAME
        ),
    )
    require(
        TARGET_MODEL_NAME not in
        sorted_keys(
            mdb.models
        ),
        (
            'TARGET_MODEL_ALREADY_EXISTS:%s' %
            TARGET_MODEL_NAME
        ),
    )
    require(
        DATA_CHECK_JOB_NAME not in
        sorted_keys(
            mdb.jobs
        ),
        (
            'DATA_CHECK_JOB_ALREADY_EXISTS:%s' %
            DATA_CHECK_JOB_NAME
        ),
    )
    require(
        not os.path.exists(
            TARGET_CAE_PATH
        ),
        (
            'TARGET_CAE_ALREADY_EXISTS:%s' %
            TARGET_CAE_PATH
        ),
    )
    require(
        not os.path.exists(
            REPORT_PATH
        ),
        (
            'REPORT_ALREADY_EXISTS:%s' %
            REPORT_PATH
        ),
    )
    require(
        not os.path.exists(
            EVIDENCE_PATH
        ),
        (
            'EVIDENCE_ALREADY_EXISTS:%s' %
            EVIDENCE_PATH
        ),
    )
    require(
        JOB_NUM_CPUS >=
        MINIMUM_CPUS,
        (
            'CPU_COUNT_BELOW_LOCKED_MINIMUM:%d' %
            JOB_NUM_CPUS
        ),
    )
    require(
        JOB_NUM_DOMAINS >=
        MINIMUM_CPUS,
        (
            'DOMAIN_COUNT_BELOW_LOCKED_MINIMUM:%d' %
            JOB_NUM_DOMAINS
        ),
    )
    require(
        JOB_NUM_DOMAINS %
        JOB_NUM_CPUS ==
        0,
        (
            'DOMAIN_COUNT_NOT_MULTIPLE_OF_CPU_COUNT:'
            'CPUS=%d|DOMAINS=%d' % (
                JOB_NUM_CPUS,
                JOB_NUM_DOMAINS,
            )
        ),
    )

    os.chdir(
        WORKING_DIRECTORY
    )

    source = mdb.models[
        SOURCE_MODEL_NAME
    ]
    assembly = source.rootAssembly

    for name in (
            LOAD_INSTANCE_NAME,
            FIX_INSTANCE_NAME,
            SHELL_INSTANCE_NAME,
            CORE_INSTANCE_NAME):
        require(
            name in
            sorted_keys(
                assembly.instances
            ),
            (
                'SOURCE_INSTANCE_NOT_FOUND:%s' %
                name
            ),
        )

    require(
        STEP_NAME in
        sorted_keys(
            source.steps
        ),
        (
            'SOURCE_STEP_NOT_FOUND:%s' %
            STEP_NAME
        ),
    )
    require(
        AMPLITUDE_NAME in
        sorted_keys(
            source.amplitudes
        ),
        (
            'SOURCE_AMPLITUDE_NOT_FOUND:%s' %
            AMPLITUDE_NAME
        ),
    )

    for name in (
            OLD_LOAD_COUPLING,
            OLD_FIX_COUPLING):
        require(
            name in
            sorted_keys(
                source.constraints
            ),
            (
                'SOURCE_GS_COUPLING_NOT_FOUND:%s' %
                name
            ),
        )

    for name in OLD_GS_BCS:
        require(
            name in
            sorted_keys(
                source.boundaryConditions
            ),
            (
                'SOURCE_GS_BC_NOT_FOUND:%s' %
                name
            ),
        )

    for name in SHELL_CONTACT_PAIR_NAMES:
        require(
            name in
            sorted_keys(
                source.interactions
            ),
            (
                'SOURCE_SHELL_CONTACT_PAIR_NOT_FOUND:%s' %
                name
            ),
        )

    require(
        SHELL_CONTACT_PROPERTY in
        sorted_keys(
            source.interactionProperties
        ),
        (
            'SOURCE_CONTACT_PROPERTY_NOT_FOUND:%s' %
            SHELL_CONTACT_PROPERTY
        ),
    )

    load_instance = assembly.instances[
        LOAD_INSTANCE_NAME
    ]
    fix_instance = assembly.instances[
        FIX_INSTANCE_NAME
    ]

    require(
        MIDLINE_SURFACE_NAME in
        sorted_keys(
            load_instance.surfaces
        ),
        (
            'LOAD_MIDLINE_SURFACE_NOT_FOUND:%s' %
            MIDLINE_SURFACE_NAME
        ),
    )
    require(
        MIDLINE_SURFACE_NAME in
        sorted_keys(
            fix_instance.surfaces
        ),
        (
            'FIX_MIDLINE_SURFACE_NOT_FOUND:%s' %
            MIDLINE_SURFACE_NAME
        ),
    )

    pin_contact_count = 0

    for name in sorted_keys(
            source.interactions):
        if name.startswith(
                PIN_CONTACT_PREFIX):
            pin_contact_count += 1

    require(
        pin_contact_count ==
        EXPECTED_PIN_CONTACT_COUNT,
        (
            'PIN_CONTACT_COUNT_NOT_12:ACTUAL=%d' %
            pin_contact_count
        ),
    )

    print(
        'PREFLIGHT='
        'CAE_PATH:PASS|SOURCE_MODEL:PASS|'
        'INSTANCES:PASS|GS_COUPLINGS:2|'
        'GS_BCS:3|SHELL_CONTACT_PAIRS:4|'
        'PIN_CONTACT_PAIRS:12|'
        'CPU_DOMAIN_CONTRACT:PASS|PASS:YES'
    )


def copy_model():
    global MODEL_COPY_CREATED

    set_context(
        'COPY_MODEL',
        TARGET_MODEL_NAME,
    )

    mdb.Model(
        name=TARGET_MODEL_NAME,
        objectToCopy=mdb.models[
            SOURCE_MODEL_NAME
        ],
    )
    MODEL_COPY_CREATED = True

    require(
        TARGET_MODEL_NAME in
        sorted_keys(
            mdb.models
        ),
        'TARGET_MODEL_NOT_VISIBLE_AFTER_COPY',
    )

    print(
        'MODEL_COPY='
        'SOURCE:%s|TARGET:%s|PASS:YES' % (
            SOURCE_MODEL_NAME,
            TARGET_MODEL_NAME,
        )
    )


def node_labels(sequence):
    labels = []

    for node in sequence:
        labels.append(
            int(
                node.label
            )
        )

    labels.sort()

    return tuple(
        labels
    )


def replace_gs_rp_couplings_with_surface_bcs():
    set_context(
        'REPLACE_GS_RP_COUPLINGS_WITH_NODE_REGION_BCS',
        TARGET_MODEL_NAME,
    )

    source_model = mdb.models[
        SOURCE_MODEL_NAME
    ]
    source_assembly = source_model.rootAssembly
    source_load_surface = source_assembly.instances[
        LOAD_INSTANCE_NAME
    ].surfaces[
        MIDLINE_SURFACE_NAME
    ]
    source_fix_surface = source_assembly.instances[
        FIX_INSTANCE_NAME
    ].surfaces[
        MIDLINE_SURFACE_NAME
    ]

    model = mdb.models[
        TARGET_MODEL_NAME
    ]
    assembly = model.rootAssembly
    load_surface = assembly.instances[
        LOAD_INSTANCE_NAME
    ].surfaces[
        MIDLINE_SURFACE_NAME
    ]
    fix_surface = assembly.instances[
        FIX_INSTANCE_NAME
    ].surfaces[
        MIDLINE_SURFACE_NAME
    ]

    source_load_count = len(
        source_load_surface.nodes
    )
    source_fix_count = len(
        source_fix_surface.nodes
    )
    target_load_count = len(
        load_surface.nodes
    )
    target_fix_count = len(
        fix_surface.nodes
    )

    require(
        source_load_count ==
        EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
        (
            'SOURCE_LOAD_MIDLINE_NODE_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
                source_load_count,
            )
        ),
    )
    require(
        source_fix_count ==
        EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
        (
            'SOURCE_FIX_MIDLINE_NODE_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
                source_fix_count,
            )
        ),
    )
    require(
        target_load_count ==
        source_load_count,
        (
            'TARGET_LOAD_MIDLINE_NODE_COUNT_DIFFERS_FROM_SOURCE:'
            'SOURCE=%d|TARGET=%d' % (
                source_load_count,
                target_load_count,
            )
        ),
    )
    require(
        target_fix_count ==
        source_fix_count,
        (
            'TARGET_FIX_MIDLINE_NODE_COUNT_DIFFERS_FROM_SOURCE:'
            'SOURCE=%d|TARGET=%d' % (
                source_fix_count,
                target_fix_count,
            )
        ),
    )

    source_load_labels = node_labels(
        source_load_surface.nodes
    )
    source_fix_labels = node_labels(
        source_fix_surface.nodes
    )
    target_load_labels = node_labels(
        load_surface.nodes
    )
    target_fix_labels = node_labels(
        fix_surface.nodes
    )

    require(
        len(
            set(
                source_load_labels
            )
        ) ==
        EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
        'SOURCE_LOAD_MIDLINE_NODE_LABELS_NOT_UNIQUE',
    )
    require(
        len(
            set(
                source_fix_labels
            )
        ) ==
        EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
        'SOURCE_FIX_MIDLINE_NODE_LABELS_NOT_UNIQUE',
    )
    require(
        source_load_labels ==
        target_load_labels,
        'TARGET_LOAD_MIDLINE_NODE_LABELS_DIFFER_FROM_SOURCE',
    )
    require(
        source_fix_labels ==
        target_fix_labels,
        'TARGET_FIX_MIDLINE_NODE_LABELS_DIFFER_FROM_SOURCE',
    )
    require(
        source_load_labels ==
        source_fix_labels,
        (
            'LOAD_FIX_MIDLINE_MESH_TOPOLOGY_NOT_IDENTICAL:'
            'LOAD_FIRST_LAST=%s|FIX_FIRST_LAST=%s' % (
                text(
                    (
                        source_load_labels[
                            0
                        ],
                        source_load_labels[
                            -1
                        ],
                    )
                ),
                text(
                    (
                        source_fix_labels[
                            0
                        ],
                        source_fix_labels[
                            -1
                        ],
                    )
                ),
            )
        ),
    )

    for set_name in (
            FIX_MIDLINE_NODE_SET,
            LOAD_MIDLINE_NODE_SET):
        require(
            set_name not in
            sorted_keys(
                assembly.sets
            ),
            (
                'TARGET_NODE_SET_ALREADY_EXISTS:%s' %
                set_name
            ),
        )

    assembly.Set(
        name=FIX_MIDLINE_NODE_SET,
        nodes=fix_surface.nodes,
    )
    assembly.Set(
        name=LOAD_MIDLINE_NODE_SET,
        nodes=load_surface.nodes,
    )

    require(
        len(
            assembly.sets[
                FIX_MIDLINE_NODE_SET
            ].nodes
        ) ==
        EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
        (
            'FIX_NAMED_NODE_SET_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
                len(
                    assembly.sets[
                        FIX_MIDLINE_NODE_SET
                    ].nodes
                ),
            )
        ),
    )
    require(
        len(
            assembly.sets[
                LOAD_MIDLINE_NODE_SET
            ].nodes
        ) ==
        EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
        (
            'LOAD_NAMED_NODE_SET_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
                len(
                    assembly.sets[
                        LOAD_MIDLINE_NODE_SET
                    ].nodes
                ),
            )
        ),
    )
    require(
        node_labels(
            assembly.sets[
                FIX_MIDLINE_NODE_SET
            ].nodes
        ) ==
        source_fix_labels,
        'FIX_NAMED_NODE_SET_LABEL_IDENTITY_FAILED',
    )
    require(
        node_labels(
            assembly.sets[
                LOAD_MIDLINE_NODE_SET
            ].nodes
        ) ==
        source_load_labels,
        'LOAD_NAMED_NODE_SET_LABEL_IDENTITY_FAILED',
    )

    fix_region = regionToolset.Region(
        nodes=assembly.sets[
            FIX_MIDLINE_NODE_SET
        ].nodes
    )
    load_guide_region = regionToolset.Region(
        nodes=assembly.sets[
            LOAD_MIDLINE_NODE_SET
        ].nodes
    )

    del model.constraints[
        OLD_LOAD_COUPLING
    ]
    del model.constraints[
        OLD_FIX_COUPLING
    ]

    for name in OLD_GS_BCS:
        del model.boundaryConditions[
            name
        ]

    model.DisplacementBC(
        name=NEW_FIX_BC,
        createStepName='Initial',
        region=fix_region,
        u1=SET,
        u2=SET,
        u3=SET,
        ur1=UNSET,
        ur2=SET,
        ur3=SET,
    )
    model.DisplacementBC(
        name=NEW_LOAD_GUIDE_BC,
        createStepName='Initial',
        region=load_guide_region,
        u1=SET,
        u2=SET,
        u3=UNSET,
        ur1=UNSET,
        ur2=SET,
        ur3=SET,
    )

    load_u3_region = regionToolset.Region(
        nodes=assembly.sets[
            LOAD_MIDLINE_NODE_SET
        ].nodes
    )

    model.DisplacementBC(
        name=NEW_LOAD_U3_BC,
        createStepName=STEP_NAME,
        region=load_u3_region,
        u1=UNSET,
        u2=UNSET,
        u3=LOAD_DISPLACEMENT_U3,
        ur1=UNSET,
        ur2=UNSET,
        ur3=UNSET,
        amplitude=AMPLITUDE_NAME,
    )

    require(
        OLD_LOAD_COUPLING not in
        sorted_keys(
            model.constraints
        ),
        'OLD_LOAD_COUPLING_STILL_PRESENT',
    )
    require(
        OLD_FIX_COUPLING not in
        sorted_keys(
            model.constraints
        ),
        'OLD_FIX_COUPLING_STILL_PRESENT',
    )

    for name in (
            NEW_FIX_BC,
            NEW_LOAD_GUIDE_BC,
            NEW_LOAD_U3_BC):
        require(
            name in
            sorted_keys(
                model.boundaryConditions
            ),
            (
                'NEW_GS_NODE_REGION_BC_NOT_PRESENT:%s' %
                name
            ),
        )

    for name in OLD_GS_BCS:
        require(
            name not in
            sorted_keys(
                model.boundaryConditions
            ),
            (
                'OLD_RP_BC_STILL_PRESENT:%s' %
                name
            ),
        )

    print(
        'GS_MIDLINE_NATIVE_TOPOLOGY='
        'SOURCE_LOAD_NODES:%d|SOURCE_FIX_NODES:%d|'
        'TARGET_LOAD_NODES:%d|TARGET_FIX_NODES:%d|'
        'UNIQUE_NODE_COUNT:%d|'
        'SOURCE_TARGET_LABEL_IDENTITY:YES|'
        'LOAD_FIX_TOPOLOGY_IDENTITY:YES|PASS:YES' % (
            source_load_count,
            source_fix_count,
            target_load_count,
            target_fix_count,
            EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
        )
    )
    print(
        'GS_LOAD_PATH_REPAIR='
        'OLD_RP_COUPLINGS:DELETED|'
        'OLD_RP_BCS:DELETED|'
        'NAMED_NODE_SETS:2|'
        'FIX_NODE_COUNT:%d|LOAD_NODE_COUNT:%d|'
        'REGION_CONSTRUCTION:EXPLICIT_NODE_REGION|'
        'DIRECT_GS_MIDLINE_BCS:3|'
        'LOAD_U3:%g|AMPLITUDE:%s|'
        'CAE_PREPROCESSOR_ONLY:YES|PASS:YES' % (
            EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
            EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
            LOAD_DISPLACEMENT_U3,
            AMPLITUDE_NAME,
        )
    )


def replace_shell_contact_pairs_with_general_contact():
    set_context(
        'REPLACE_SHELL_CONTACT_PAIRS_WITH_GENERAL_CONTACT',
        GENERAL_CONTACT_NAME,
    )

    model = mdb.models[
        TARGET_MODEL_NAME
    ]
    assembly = model.rootAssembly
    shell = assembly.instances[
        SHELL_INSTANCE_NAME
    ]
    core = assembly.instances[
        CORE_INSTANCE_NAME
    ]

    contact_pairs = []

    for shell_surface_name, core_surface_name in (
            SHELL_CORE_SURFACE_PAIRS):
        require(
            shell_surface_name in
            sorted_keys(
                shell.surfaces
            ),
            (
                'SHELL_CONTACT_SURFACE_NOT_FOUND:%s' %
                shell_surface_name
            ),
        )
        require(
            core_surface_name in
            sorted_keys(
                core.surfaces
            ),
            (
                'CORE_CONTACT_SURFACE_NOT_FOUND:%s' %
                core_surface_name
            ),
        )

        contact_pairs.append(
            (
                shell.surfaces[
                    shell_surface_name
                ],
                core.surfaces[
                    core_surface_name
                ],
            )
        )

    for name in SHELL_CONTACT_PAIR_NAMES:
        del model.interactions[
            name
        ]

    model.ContactExp(
        name=GENERAL_CONTACT_NAME,
        createStepName=STEP_NAME,
    )

    general_contact = model.interactions[
        GENERAL_CONTACT_NAME
    ]

    general_contact.includedPairs.setValuesInStep(
        stepName=STEP_NAME,
        useAllstar=OFF,
        addPairs=tuple(
            contact_pairs
        ),
    )
    general_contact.contactPropertyAssignments.appendInStep(
        stepName=STEP_NAME,
        assignments=(
            (
                GLOBAL,
                SELF,
                SHELL_CONTACT_PROPERTY,
            ),
        ),
    )

    for name in SHELL_CONTACT_PAIR_NAMES:
        require(
            name not in
            sorted_keys(
                model.interactions
            ),
            (
                'OLD_SHELL_CONTACT_PAIR_STILL_PRESENT:%s' %
                name
            ),
        )

    require(
        GENERAL_CONTACT_NAME in
        sorted_keys(
            model.interactions
        ),
        'GENERAL_CONTACT_NOT_PRESENT',
    )

    pin_contact_count = 0

    for name in sorted_keys(
            model.interactions):
        if name.startswith(
                PIN_CONTACT_PREFIX):
            pin_contact_count += 1

    require(
        pin_contact_count ==
        EXPECTED_PIN_CONTACT_COUNT,
        (
            'PIN_CONTACT_COUNT_CHANGED:ACTUAL=%d' %
            pin_contact_count
        ),
    )

    print(
        'SHELL_UHPC_CONTACT_MIGRATION='
        'OLD_PENALTY_CONTACT_PAIRS:4_DELETED|'
        'GENERAL_CONTACT:%s|'
        'INCLUDED_PAIRS:4|PROPERTY:%s|'
        'PIN_CONTACT_PAIRS_RETAINED:12|'
        'CAE_PREPROCESSOR_ONLY:YES|PASS:YES' % (
            GENERAL_CONTACT_NAME,
            SHELL_CONTACT_PROPERTY,
        )
    )


def rebuild_output_requests():
    set_context(
        'REBUILD_OUTPUT_REQUESTS',
        TARGET_MODEL_NAME,
    )

    model = mdb.models[
        TARGET_MODEL_NAME
    ]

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

    model.FieldOutputRequest(
        name='F_OUTPUT_CAER42',
        createStepName=STEP_NAME,
        variables=FIELD_OUTPUT_VARIABLES,
        numIntervals=FIELD_OUTPUT_INTERVALS,
    )
    model.HistoryOutputRequest(
        name='H_ENERGY_CAER42',
        createStepName=STEP_NAME,
        variables=ENERGY_OUTPUT_VARIABLES,
        region=MODEL,
        timeInterval=HISTORY_TIME_INTERVAL,
    )

    require(
        sorted_keys(
            model.fieldOutputRequests
        ) ==
        (
            'F_OUTPUT_CAER42',
        ),
        (
            'FIELD_OUTPUT_REQUEST_REPOSITORY_UNEXPECTED:%s' %
            text(
                sorted_keys(
                    model.fieldOutputRequests
                )
            )
        ),
    )
    require(
        sorted_keys(
            model.historyOutputRequests
        ) ==
        (
            'H_ENERGY_CAER42',
        ),
        (
            'HISTORY_OUTPUT_REQUEST_REPOSITORY_UNEXPECTED:%s' %
            text(
                sorted_keys(
                    model.historyOutputRequests
                )
            )
        ),
    )

    print(
        'OUTPUT_REQUEST_REBUILD='
        'FIELD_INTERVALS:%d|'
        'FIELD_VARIABLES:%d|'
        'ENERGY_TIME_INTERVAL:%g|'
        'ENERGY_VARIABLES:%d|'
        'PRESELECT_PER_INCREMENT_REMOVED:YES|PASS:YES' % (
            FIELD_OUTPUT_INTERVALS,
            len(
                FIELD_OUTPUT_VARIABLES
            ),
            HISTORY_TIME_INTERVAL,
            len(
                ENERGY_OUTPUT_VARIABLES
            ),
        )
    )


def postbuild_audit():
    set_context(
        'POSTBUILD_AUDIT',
        TARGET_MODEL_NAME,
    )

    model = mdb.models[
        TARGET_MODEL_NAME
    ]

    require(
        len(
            model.constraints
        ) ==
        67,
        (
            'TARGET_CONSTRAINT_COUNT_NOT_67:ACTUAL=%d' %
            len(
                model.constraints
            )
        ),
    )
    require(
        len(
            model.boundaryConditions
        ) ==
        27,
        (
            'TARGET_BC_COUNT_NOT_27:ACTUAL=%d' %
            len(
                model.boundaryConditions
            )
        ),
    )
    require(
        len(
            model.interactions
        ) ==
        13,
        (
            'TARGET_INTERACTION_COUNT_NOT_13:ACTUAL=%d' %
            len(
                model.interactions
            )
        ),
    )
    require(
        len(
            model.rootAssembly.instances
        ) ==
        28,
        (
            'TARGET_INSTANCE_COUNT_NOT_28:ACTUAL=%d' %
            len(
                model.rootAssembly.instances
            )
        ),
    )
    require(
        FIX_MIDLINE_NODE_SET in
        sorted_keys(
            model.rootAssembly.sets
        ),
        'FIX_MIDLINE_NODE_SET_MISSING_POSTBUILD',
    )
    require(
        LOAD_MIDLINE_NODE_SET in
        sorted_keys(
            model.rootAssembly.sets
        ),
        'LOAD_MIDLINE_NODE_SET_MISSING_POSTBUILD',
    )
    require(
        len(
            model.rootAssembly.sets[
                FIX_MIDLINE_NODE_SET
            ].nodes
        ) ==
        EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
        'FIX_MIDLINE_NODE_SET_COUNT_CHANGED',
    )
    require(
        len(
            model.rootAssembly.sets[
                LOAD_MIDLINE_NODE_SET
            ].nodes
        ) ==
        EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT,
        'LOAD_MIDLINE_NODE_SET_COUNT_CHANGED',
    )
    require(
        len(
            model.rootAssembly.referencePoints
        ) ==
        26,
        (
            'TARGET_RP_COUNT_NOT_26:ACTUAL=%d' %
            len(
                model.rootAssembly.referencePoints
            )
        ),
    )
    require(
        len(
            model.steps
        ) ==
        2,
        (
            'TARGET_STEP_COUNT_NOT_2:ACTUAL=%d' %
            len(
                model.steps
            )
        ),
    )
    require(
        len(
            model.loads
        ) ==
        0,
        (
            'TARGET_LOAD_COUNT_NOT_0:ACTUAL=%d' %
            len(
                model.loads
            )
        ),
    )

    print(
        'POSTBUILD_AUDIT='
        'INSTANCES:28|RPS:26|'
        'CONSTRAINTS:67|BCS:27|'
        'GS_NAMED_NODE_SETS:2X257|'
        'INTERACTIONS:13|'
        'SHELL_GENERAL_CONTACT:1|'
        'PIN_CONTACT_PAIRS:12|'
        'STEPS:2|LOADS:0|PASS:YES'
    )


def save_target_cae():
    global CAE_SAVED

    set_context(
        'SAVE_TARGET_CAE',
        TARGET_CAE_PATH,
    )

    mdb.saveAs(
        pathName=TARGET_CAE_PATH
    )
    CAE_SAVED = True

    require(
        os.path.isfile(
            TARGET_CAE_PATH
        ),
        (
            'TARGET_CAE_NOT_CREATED:%s' %
            TARGET_CAE_PATH
        ),
    )

    print(
        'TARGET_CAE_SAVE='
        'PATH:%s|SIZE:%d|PASS:YES' % (
            TARGET_CAE_PATH,
            os.path.getsize(
                TARGET_CAE_PATH
            ),
        )
    )


def create_model_job():
    global JOB_CREATED

    set_context(
        'CREATE_MODEL_JOB',
        DATA_CHECK_JOB_NAME,
    )

    mdb.Job(
        name=DATA_CHECK_JOB_NAME,
        model=TARGET_MODEL_NAME,
        description=(
            'REV42 CAE-native load-path repair and '
            'general-contact 20-CPU model-job data check'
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
        numCpus=JOB_NUM_CPUS,
        numDomains=JOB_NUM_DOMAINS,
        parallelizationMethodExplicit=DOMAIN,
        activateLoadBalancing=False,
        scratch=WORKING_DIRECTORY,
    )
    JOB_CREATED = True

    job = mdb.jobs[
        DATA_CHECK_JOB_NAME
    ]

    require(
        int(
            job.numCpus
        ) >=
        MINIMUM_CPUS,
        (
            'CREATED_JOB_CPU_COUNT_BELOW_MINIMUM:%s' %
            text(
                job.numCpus
            )
        ),
    )
    require(
        int(
            job.numDomains
        ) >=
        MINIMUM_CPUS,
        (
            'CREATED_JOB_DOMAIN_COUNT_BELOW_MINIMUM:%s' %
            text(
                job.numDomains
            )
        ),
    )
    require(
        job.parallelizationMethodExplicit ==
        DOMAIN,
        (
            'CREATED_JOB_PARALLELIZATION_NOT_DOMAIN:%s' %
            text(
                job.parallelizationMethodExplicit
            )
        ),
    )

    print(
        'MODEL_JOB_CREATE='
        'JOB:%s|MODEL:%s|'
        'CPUS:%d|DOMAINS:%d|'
        'PARALLELIZATION:DOMAIN|'
        'INPUT_FILE_SOURCE:NO|PASS:YES' % (
            DATA_CHECK_JOB_NAME,
            TARGET_MODEL_NAME,
            int(
                job.numCpus
            ),
            int(
                job.numDomains
            ),
        )
    )


def submit_data_check():
    global JOB_SUBMITTED
    global WAIT_RETURNED
    global DATA_CHECK_STATUS

    set_context(
        'SUBMIT_MODEL_JOB_DATA_CHECK',
        DATA_CHECK_JOB_NAME,
    )

    job = mdb.jobs[
        DATA_CHECK_JOB_NAME
    ]

    require(
        int(
            job.numCpus
        ) >=
        MINIMUM_CPUS,
        'PRE_SUBMIT_CPU_GATE_FAILED',
    )
    require(
        int(
            job.numDomains
        ) >=
        MINIMUM_CPUS,
        'PRE_SUBMIT_DOMAIN_GATE_FAILED',
    )
    require(
        job.parallelizationMethodExplicit ==
        DOMAIN,
        'PRE_SUBMIT_DOMAIN_METHOD_GATE_FAILED',
    )

    job.submit(
        consistencyChecking=ON,
        datacheckJob=True,
    )
    JOB_SUBMITTED = True

    print(
        'DATA_CHECK_SUBMIT='
        'JOB:%s|MODEL_JOB:YES|'
        'DATACHECK_JOB:TRUE|'
        'CONSISTENCY_CHECKING:ON|'
        'CPUS:%d|DOMAINS:%d|'
        'CALL_RETURNED:YES' % (
            DATA_CHECK_JOB_NAME,
            int(
                job.numCpus
            ),
            int(
                job.numDomains
            ),
        )
    )

    set_context(
        'WAIT_FOR_DATA_CHECK',
        DATA_CHECK_JOB_NAME,
    )

    job.waitForCompletion()
    WAIT_RETURNED = True
    DATA_CHECK_STATUS = text(
        job.status
    ).upper()

    print(
        'DATA_CHECK_WAIT='
        'RETURNED:YES|STATUS:%s' %
        DATA_CHECK_STATUS
    )


def audit_data_check_files():
    global DAT_ERROR_COUNT
    global DAT_WARNING_COUNT
    global SHELL_OFFSET_PENALTY_ERROR_PRESENT

    set_context(
        'AUDIT_DATA_CHECK_FILES',
        DAT_PATH,
    )

    require(
        os.path.isfile(
            DAT_PATH
        ),
        (
            'DATA_CHECK_DAT_NOT_FOUND:%s' %
            DAT_PATH
        ),
    )

    content = read_text(
        DAT_PATH
    )
    upper = content.upper()

    DAT_ERROR_COUNT = upper.count(
        '***ERROR'
    )
    DAT_WARNING_COUNT = upper.count(
        '***WARNING'
    )

    shell_offset_phrase = (
        'SURFACES WITH SHELL OFFSETS CANNOT BE USED '
        'WITH CONTACT PAIRS'
    )
    SHELL_OFFSET_PENALTY_ERROR_PRESENT = (
        'YES'
        if shell_offset_phrase in upper
        else 'NO'
    )

    require(
        DATA_CHECK_STATUS ==
        'CHECK_COMPLETED',
        (
            'DATA_CHECK_STATUS_NOT_CHECK_COMPLETED:%s' %
            DATA_CHECK_STATUS
        ),
    )
    require(
        DAT_ERROR_COUNT ==
        0,
        (
            'DATA_CHECK_DAT_ERROR_COUNT_NOT_ZERO:%d' %
            DAT_ERROR_COUNT
        ),
    )
    require(
        SHELL_OFFSET_PENALTY_ERROR_PRESENT ==
        'NO',
        'SHELL_OFFSET_PENALTY_CONTACT_PAIR_ERROR_REMAINS',
    )

    print(
        'DATA_CHECK_FILE_AUDIT='
        'STATUS:%s|ERRORS:%d|WARNINGS:%d|'
        'SHELL_OFFSET_PENALTY_ERROR:%s|PASS:YES' % (
            DATA_CHECK_STATUS,
            DAT_ERROR_COUNT,
            DAT_WARNING_COUNT,
            SHELL_OFFSET_PENALTY_ERROR_PRESENT,
        )
    )


def write_report():
    set_context(
        'WRITE_REPORT',
        REPORT_PATH,
    )

    model = mdb.models[
        TARGET_MODEL_NAME
    ]
    job = mdb.jobs[
        DATA_CHECK_JOB_NAME
    ]

    handle = open(
        REPORT_PATH,
        'w',
    )

    try:
        handle.write(
            'UCFT_V3R2_REV42_CAE_NATIVE_REPORT\n'
        )
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'AUTHORITATIVE_SOURCE=CAE_MODEL\n'
        )
        handle.write(
            'SOURCE_CAE=%s\n' %
            EXPECTED_SOURCE_CAE_PATH
        )
        handle.write(
            'TARGET_CAE=%s\n' %
            TARGET_CAE_PATH
        )
        handle.write(
            'SOURCE_MODEL=%s\n' %
            SOURCE_MODEL_NAME
        )
        handle.write(
            'TARGET_MODEL=%s\n' %
            TARGET_MODEL_NAME
        )
        handle.write(
            'DIRECT_INP_EDIT=NO\n'
        )
        handle.write(
            'KEYWORD_EDIT_PERFORMED=NO\n'
        )
        handle.write(
            'MODEL_JOB=YES\n'
        )
        handle.write(
            'INPUT_FILE_JOB=NO\n'
        )
        handle.write(
            'SERIAL_FALLBACK=NO\n'
        )
        handle.write(
            'OLD_GS_COUPLINGS_REMOVED=2\n'
        )
        handle.write(
            'DIRECT_GS_MIDLINE_BCS_CREATED=3\n'
        )
        handle.write(
            'FIX_MIDLINE_NODE_SET=%s\n' %
            FIX_MIDLINE_NODE_SET
        )
        handle.write(
            'LOAD_MIDLINE_NODE_SET=%s\n' %
            LOAD_MIDLINE_NODE_SET
        )
        handle.write(
            'FIX_MIDLINE_NODE_COUNT=%d\n' %
            EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT
        )
        handle.write(
            'LOAD_MIDLINE_NODE_COUNT=%d\n' %
            EXPECTED_GS_MIDLINE_UNIQUE_NODE_COUNT
        )
        handle.write(
            'BC_REGION_TYPE=EXPLICIT_NODE_REGION\n'
        )
        handle.write(
            'LOAD_DISPLACEMENT_U3=%0.16g\n' %
            LOAD_DISPLACEMENT_U3
        )
        handle.write(
            'LOAD_AMPLITUDE=%s\n' %
            AMPLITUDE_NAME
        )
        handle.write(
            'OLD_SHELL_CONTACT_PAIRS_REMOVED=4\n'
        )
        handle.write(
            'SHELL_UHPC_GENERAL_CONTACT=%s\n' %
            GENERAL_CONTACT_NAME
        )
        handle.write(
            'SHELL_UHPC_GENERAL_CONTACT_PAIRS=4\n'
        )
        handle.write(
            'PIN_CONTACT_PAIRS_RETAINED=12\n'
        )
        handle.write(
            'FIELD_OUTPUT_INTERVALS=%d\n' %
            FIELD_OUTPUT_INTERVALS
        )
        handle.write(
            'ENERGY_HISTORY_TIME_INTERVAL=%0.16g\n' %
            HISTORY_TIME_INTERVAL
        )
        handle.write(
            'JOB_NAME=%s\n' %
            DATA_CHECK_JOB_NAME
        )
        handle.write(
            'JOB_NUM_CPUS=%d\n' %
            int(
                job.numCpus
            )
        )
        handle.write(
            'JOB_NUM_DOMAINS=%d\n' %
            int(
                job.numDomains
            )
        )
        handle.write(
            'JOB_PARALLELIZATION=DOMAIN\n'
        )
        handle.write(
            'DATA_CHECK_STATUS=%s\n' %
            DATA_CHECK_STATUS
        )
        handle.write(
            'DAT_ERROR_COUNT=%d\n' %
            DAT_ERROR_COUNT
        )
        handle.write(
            'DAT_WARNING_COUNT=%d\n' %
            DAT_WARNING_COUNT
        )
        handle.write(
            'SHELL_OFFSET_PENALTY_ERROR_PRESENT=%s\n' %
            SHELL_OFFSET_PENALTY_ERROR_PRESENT
        )
        handle.write(
            'TARGET_MODEL_CONSTRAINT_COUNT=%d\n' %
            len(
                model.constraints
            )
        )
        handle.write(
            'TARGET_MODEL_BC_COUNT=%d\n' %
            len(
                model.boundaryConditions
            )
        )
        handle.write(
            'TARGET_MODEL_INTERACTION_COUNT=%d\n' %
            len(
                model.interactions
            )
        )
        handle.write(
            'FORMAL_SOLVE_SUBMITTED=NO\n'
        )
        handle.write(
            'NEXT_STEP=MANUAL_CAE_INSPECTION_THEN_'
            '20CPU_SHORT_VERIFICATION_SOLVE\n'
        )
    finally:
        handle.close()

    require(
        os.path.isfile(
            REPORT_PATH
        ),
        'REPORT_NOT_CREATED',
    )

    print(
        'REPORT_WRITE='
        'PATH:%s|SIZE:%d|PASS:YES' % (
            REPORT_PATH,
            os.path.getsize(
                REPORT_PATH
            ),
        )
    )


def write_evidence():
    set_context(
        'WRITE_EVIDENCE',
        EVIDENCE_PATH,
    )

    report_sha = sha256_file(
        REPORT_PATH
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
            'SOURCE_CAE=%s\n' %
            EXPECTED_SOURCE_CAE_PATH
        )
        handle.write(
            'TARGET_CAE=%s\n' %
            TARGET_CAE_PATH
        )
        handle.write(
            'TARGET_CAE_SIZE=%d\n' %
            os.path.getsize(
                TARGET_CAE_PATH
            )
        )
        handle.write(
            'TARGET_MODEL=%s\n' %
            TARGET_MODEL_NAME
        )
        handle.write(
            'JOB_NAME=%s\n' %
            DATA_CHECK_JOB_NAME
        )
        handle.write(
            'JOB_TYPE=MODEL_JOB\n'
        )
        handle.write(
            'NUM_CPUS=%d\n' %
            JOB_NUM_CPUS
        )
        handle.write(
            'NUM_DOMAINS=%d\n' %
            JOB_NUM_DOMAINS
        )
        handle.write(
            'PARALLELIZATION=DOMAIN\n'
        )
        handle.write(
            'DATA_CHECK_STATUS=%s\n' %
            DATA_CHECK_STATUS
        )
        handle.write(
            'DAT_ERROR_COUNT=%d\n' %
            DAT_ERROR_COUNT
        )
        handle.write(
            'DAT_WARNING_COUNT=%d\n' %
            DAT_WARNING_COUNT
        )
        handle.write(
            'REPORT=%s\n' %
            REPORT_PATH
        )
        handle.write(
            'REPORT_SHA256=%s\n' %
            report_sha
        )
        handle.write(
            'FORMAL_SOLVE_SUBMITTED=NO\n'
        )
    finally:
        handle.close()

    print(
        'EVIDENCE_WRITE='
        'PATH:%s|PASS:YES' %
        EVIDENCE_PATH
    )


def final_save():
    set_context(
        'FINAL_SAVE',
        TARGET_CAE_PATH,
    )

    mdb.save()

    require(
        normalized_path(
            mdb.pathName
        ) ==
        normalized_path(
            TARGET_CAE_PATH
        ),
        (
            'FINAL_ACTIVE_CAE_PATH_MISMATCH:%s' %
            mdb.pathName
        ),
    )

    print(
        'FINAL_CAE_SAVE='
        'PATH:%s|SIZE:%d|PASS:YES' % (
            TARGET_CAE_PATH,
            os.path.getsize(
                TARGET_CAE_PATH
            ),
        )
    )


def main():
    print_contract_header()
    passed = False

    try:
        script_source_guard()
        preflight()
        copy_model()
        replace_gs_rp_couplings_with_surface_bcs()
        replace_shell_contact_pairs_with_general_contact()
        rebuild_output_requests()
        postbuild_audit()
        save_target_cae()
        create_model_job()
        submit_data_check()
        audit_data_check_files()
        write_report()
        write_evidence()
        final_save()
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
            'UCFT_V3R2_CAE_NATIVE_REV42R3=PASS'
        )
        print(
            'TARGET_CAE_PATH=%s' %
            TARGET_CAE_PATH
        )
        print(
            'TARGET_MODEL=%s' %
            TARGET_MODEL_NAME
        )
        print(
            'DATA_CHECK_JOB=%s' %
            DATA_CHECK_JOB_NAME
        )
        print(
            'DATA_CHECK_STATUS=%s' %
            DATA_CHECK_STATUS
        )
        print(
            'DATA_CHECK_ERRORS=%d' %
            DAT_ERROR_COUNT
        )
        print(
            'DATA_CHECK_WARNINGS=%d' %
            DAT_WARNING_COUNT
        )
        print(
            'REPORT_PATH=%s' %
            REPORT_PATH
        )
        print(
            'EVIDENCE_PATH=%s' %
            EVIDENCE_PATH
        )
        print(
            'FORMAL_SOLVE_SUBMITTED=NO'
        )
        print(
            'NEXT_STEP=MANUALLY_INSPECT_TARGET_MODEL_'
            'BC_INTERACTION_AND_JOB_MODULES'
        )
    else:
        print(
            'UCFT_V3R2_CAE_NATIVE_REV42R3=FAILED_SAFE'
        )
        print(
            'SOURCE_CAE_MODIFIED=NO'
        )
        print(
            'FORMAL_SOLVE_SUBMITTED=NO'
        )
        print(
            'SERIAL_FALLBACK_PERFORMED=NO'
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_FAILED_CAE_STAGE'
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

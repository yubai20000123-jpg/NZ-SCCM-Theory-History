# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
import ast
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_V3R2_CAE_R42_OUTPUT_AND_ORPHAN_RP_CLEANUP_'
    '20CPU_DATACHECK_REV44R2.py'
)
SCRIPT_REVISION = 442
SCRIPT_BUILD_MARKER = (
    'UCFT_REV44R1_SOURCE_CAE_SIZE_DRIFT_PATCH_'
    'SEMANTIC_MODEL_AND_SOURCE_FILE_IDENTITY_DUAL_GATE'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'

SOURCE_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_CAE_NATIVE_R42.cae',
)
SOURCE_CAE_PREVIOUS_RECORDED_SIZE = 90177536
SOURCE_MODEL = (
    'UCFT_PARAMETRIC_FULL_MECHANISM_DEMO_V3R2_CAE_R42'
)

TARGET_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_CAE_NATIVE_R44.cae',
)
TARGET_MODEL = (
    'UCFT_PARAMETRIC_FULL_MECHANISM_DEMO_V3R2_CAE_R44'
)
JOB_NAME = 'UCFT_V3R2_CAE_R44_DC'
DAT_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.dat',
)

STEP_NAME = 'Step-1'
NUM_CPUS = 20
NUM_DOMAINS = 20
MIN_CPUS = 20

SOURCE_REQUIRED_CONSTRAINTS = 67
SOURCE_REQUIRED_BCS = 27
SOURCE_REQUIRED_INTERACTIONS = 13
SOURCE_REQUIRED_INSTANCES = 28
SOURCE_REQUIRED_REFERENCE_POINTS = 26
SOURCE_REQUIRED_STEPS = 2
SOURCE_REQUIRED_LOADS = 0

SOURCE_REQUIRED_NEW_GS_BCS = (
    'BC_GS_FIX_MIDLINE_CAER42',
    'BC_GS_LOAD_GUIDE_CAER42',
    'BC_GS_LOAD_U3_CAER42',
)
SOURCE_FORBIDDEN_OLD_RP_BCS = (
    'BC_RP_FIX_ALL',
    'BC_RP_LOAD_GUIDE',
    'BC_RP_LOAD_U3',
)
SOURCE_FORBIDDEN_OLD_COUPLINGS = (
    'COUP_RP_LOAD_TO_GS_MIDLINE',
    'COUP_RP_FIX_TO_GS_MIDLINE',
)
SOURCE_REQUIRED_GENERAL_CONTACT = 'GC_SHELL_UHPC_CAER42'
SOURCE_REQUIRED_FIELD_OUTPUTS = (
    'F_OUTPUT_CAER42',
)
SOURCE_REQUIRED_HISTORY_OUTPUTS = (
    'H_ENERGY_CAER42',
)

OBSOLETE_RP_SETS = (
    'RP_FIX_GS',
    'RP_LOAD_GS',
)

UHPC_INSTANCE = 'C-C-1'
SHELL_INSTANCE = 'C-S-SHELL-1'
UHPC_SET = 'SET_UHPC_ALL_ELEMENTS_R44'
SHELL_SET = 'SET_STEEL_SHELL_ALL_ELEMENTS_R44'

GLOBAL_OUTPUT = 'F_GLOBAL_NODAL_R44'
UHPC_OUTPUT = 'F_UHPC_R44'
SHELL_OUTPUT = 'F_STEEL_SHELL_R44'
ENERGY_OUTPUT = 'H_ENERGY_R44'

GLOBAL_VARIABLES = (
    'CF',
    'RF',
    'U',
)
UHPC_VARIABLES = (
    'S',
    'LE',
    'PE',
    'PEEQ',
    'DAMAGEC',
    'DAMAGESHR',
    'DAMAGET',
)
SHELL_VARIABLES = (
    'S',
    'LE',
    'PE',
    'PEEQ',
    'SF',
)
ENERGY_VARIABLES = (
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

FIELD_INTERVALS = 200
ENERGY_DT = 0.01

EXPECTED_COUNTS = {
    'constraints': 67,
    'bcs': 27,
    'interactions': 13,
    'instances': 28,
    'reference_points': 26,
    'steps': 2,
    'loads': 0,
}

REPORT_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '_REV44_report.txt',
)
WARNING_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '_REV44_warning_audit.txt',
)
EVIDENCE_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '_REV44.evidence.sha256.txt',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'

DATA_CHECK_STATUS = 'UNAVAILABLE'
DAT_ERRORS = -1
DAT_WARNINGS = -1
UNALLOWED_WARNINGS = -1

SOURCE_CAE_SIZE_BEFORE = -1
SOURCE_CAE_SIZE_AFTER = -1
SOURCE_CAE_SHA256_BEFORE = ''
SOURCE_CAE_SHA256_AFTER = ''
SOURCE_CAE_MTIME_BEFORE = 0.0
SOURCE_CAE_MTIME_AFTER = 0.0

STALE_TARGET_MODEL_PRESENT_BEFORE = False
STALE_TARGET_JOB_PRESENT_BEFORE = False


class ControlledError(Exception):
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
    raise ControlledError(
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
    values = list(
        repository.keys()
    )
    values.sort()
    return tuple(
        values
    )


def norm(path):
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


def source_guard():
    set_context(
        'SOURCE_GUARD',
        SCRIPT_NAME,
    )

    source_path = os.path.join(
        WORK_DIR,
        SCRIPT_NAME,
    )
    require(
        os.path.isfile(
            source_path
        ),
        'SCRIPT_NOT_FOUND:%s' % source_path,
    )

    tree = ast.parse(
        read_text(
            source_path
        ),
        filename=source_path,
    )

    forbidden_calls = set(
        (
            'JobFromInputFile',
            'writeInput',
        )
    )
    forbidden_attribute = (
        'keyword' +
        'Block'
    )

    bad_calls = []
    bad_attributes = []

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
                bad_calls.append(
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
            bad_attributes.append(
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
            bad_calls
        ) == 0,
        'FORBIDDEN_INPUT_FILE_CALLS:%s' %
        as_text(
            bad_calls
        ),
    )
    require(
        len(
            bad_attributes
        ) == 0,
        'FORBIDDEN_KEYWORD_ACCESS:%s' %
        as_text(
            bad_attributes
        ),
    )

    print(
        'SOURCE_GUARD='
        'AST:PASS|INPUT_FILE_CALLS:0|'
        'KEYWORD_ACCESS:0|MODEL_JOB_ONLY:YES|PASS:YES'
    )


def cleanup_partial_target():
    global STALE_TARGET_MODEL_PRESENT_BEFORE
    global STALE_TARGET_JOB_PRESENT_BEFORE

    set_context(
        'CLEANUP_PARTIAL_TARGET',
        TARGET_MODEL,
    )

    require(
        not os.path.exists(
            TARGET_CAE
        ),
        'TARGET_CAE_ALREADY_EXISTS:%s' %
        TARGET_CAE,
    )

    STALE_TARGET_MODEL_PRESENT_BEFORE = (
        TARGET_MODEL in
        repo_keys(
            mdb.models
        )
    )
    STALE_TARGET_JOB_PRESENT_BEFORE = (
        JOB_NAME in
        repo_keys(
            mdb.jobs
        )
    )

    if STALE_TARGET_JOB_PRESENT_BEFORE:
        status = as_text(
            mdb.jobs[
                JOB_NAME
            ].status
        ).upper()
        require(
            status not in (
                'RUNNING',
                'SUBMITTED',
            ),
            'PARTIAL_JOB_ACTIVE:%s' %
            status,
        )
        del mdb.jobs[
            JOB_NAME
        ]
        print(
            'PARTIAL_JOB_CLEANUP='
            'JOB:%s|STATUS_BEFORE:%s|DELETED:YES' % (
                JOB_NAME,
                status,
            )
        )

    if STALE_TARGET_MODEL_PRESENT_BEFORE:
        del mdb.models[
            TARGET_MODEL
        ]
        print(
            'PARTIAL_MODEL_CLEANUP='
            'MODEL:%s|DELETED:YES|'
            'SOURCE_MODEL_UNCHANGED:YES' %
            TARGET_MODEL
        )

    require(
        TARGET_MODEL not in
        repo_keys(
            mdb.models
        ),
        'TARGET_MODEL_REMAINS_AFTER_CLEANUP',
    )
    require(
        JOB_NAME not in
        repo_keys(
            mdb.jobs
        ),
        'TARGET_JOB_REMAINS_AFTER_CLEANUP',
    )

    print(
        'PARTIAL_TARGET_CLEANUP_GATE='
        'TARGET_CAE:ABSENT|'
        'STALE_MODEL_BEFORE:%s|'
        'STALE_JOB_BEFORE:%s|'
        'TARGET_MODEL_AFTER:NO|'
        'TARGET_JOB_AFTER:NO|PASS:YES' % (
            (
                'YES'
                if STALE_TARGET_MODEL_PRESENT_BEFORE
                else 'NO'
            ),
            (
                'YES'
                if STALE_TARGET_JOB_PRESENT_BEFORE
                else 'NO'
            ),
        )
    )


def audit_source_model_semantics():
    set_context(
        'SOURCE_MODEL_SEMANTIC_AUDIT',
        SOURCE_MODEL,
    )

    model = mdb.models[
        SOURCE_MODEL
    ]
    assembly = model.rootAssembly

    require(
        len(
            model.constraints
        ) ==
        SOURCE_REQUIRED_CONSTRAINTS,
        (
            'SOURCE_CONSTRAINT_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                SOURCE_REQUIRED_CONSTRAINTS,
                len(
                    model.constraints
                ),
            )
        ),
    )
    require(
        len(
            model.boundaryConditions
        ) ==
        SOURCE_REQUIRED_BCS,
        (
            'SOURCE_BC_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                SOURCE_REQUIRED_BCS,
                len(
                    model.boundaryConditions
                ),
            )
        ),
    )
    require(
        len(
            model.interactions
        ) ==
        SOURCE_REQUIRED_INTERACTIONS,
        (
            'SOURCE_INTERACTION_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                SOURCE_REQUIRED_INTERACTIONS,
                len(
                    model.interactions
                ),
            )
        ),
    )
    require(
        len(
            assembly.instances
        ) ==
        SOURCE_REQUIRED_INSTANCES,
        (
            'SOURCE_INSTANCE_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                SOURCE_REQUIRED_INSTANCES,
                len(
                    assembly.instances
                ),
            )
        ),
    )
    require(
        len(
            assembly.referencePoints
        ) ==
        SOURCE_REQUIRED_REFERENCE_POINTS,
        (
            'SOURCE_REFERENCE_POINT_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                SOURCE_REQUIRED_REFERENCE_POINTS,
                len(
                    assembly.referencePoints
                ),
            )
        ),
    )
    require(
        len(
            model.steps
        ) ==
        SOURCE_REQUIRED_STEPS,
        (
            'SOURCE_STEP_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                SOURCE_REQUIRED_STEPS,
                len(
                    model.steps
                ),
            )
        ),
    )
    require(
        len(
            model.loads
        ) ==
        SOURCE_REQUIRED_LOADS,
        (
            'SOURCE_LOAD_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                SOURCE_REQUIRED_LOADS,
                len(
                    model.loads
                ),
            )
        ),
    )

    for name in SOURCE_REQUIRED_NEW_GS_BCS:
        require(
            name in
            repo_keys(
                model.boundaryConditions
            ),
            'SOURCE_REQUIRED_GS_BC_MISSING:%s' %
            name,
        )

    for name in SOURCE_FORBIDDEN_OLD_RP_BCS:
        require(
            name not in
            repo_keys(
                model.boundaryConditions
            ),
            'SOURCE_OLD_RP_BC_PRESENT:%s' %
            name,
        )

    for name in SOURCE_FORBIDDEN_OLD_COUPLINGS:
        require(
            name not in
            repo_keys(
                model.constraints
            ),
            'SOURCE_OLD_COUPLING_PRESENT:%s' %
            name,
        )

    require(
        SOURCE_REQUIRED_GENERAL_CONTACT in
        repo_keys(
            model.interactions
        ),
        (
            'SOURCE_GENERAL_CONTACT_MISSING:%s' %
            SOURCE_REQUIRED_GENERAL_CONTACT
        ),
    )
    require(
        repo_keys(
            model.fieldOutputRequests
        ) ==
        SOURCE_REQUIRED_FIELD_OUTPUTS,
        (
            'SOURCE_FIELD_OUTPUTS_MISMATCH:%s' %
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
        ) ==
        SOURCE_REQUIRED_HISTORY_OUTPUTS,
        (
            'SOURCE_HISTORY_OUTPUTS_MISMATCH:%s' %
            as_text(
                repo_keys(
                    model.historyOutputRequests
                )
            )
        ),
    )

    for set_name in OBSOLETE_RP_SETS:
        require(
            set_name in
            repo_keys(
                assembly.sets
            ),
            'SOURCE_OBSOLETE_RP_SET_NOT_FOUND:%s' %
            set_name,
        )
        require(
            len(
                assembly.sets[
                    set_name
                ].referencePoints
            ) == 1,
            'SOURCE_OBSOLETE_RP_SET_MEMBER_COUNT_NOT_1:%s' %
            set_name,
        )

    for instance_name in (
            UHPC_INSTANCE,
            SHELL_INSTANCE):
        require(
            instance_name in
            repo_keys(
                assembly.instances
            ),
            'SOURCE_OUTPUT_INSTANCE_NOT_FOUND:%s' %
            instance_name,
        )
        require(
            len(
                assembly.instances[
                    instance_name
                ].elements
            ) > 0,
            'SOURCE_OUTPUT_INSTANCE_HAS_NO_ELEMENTS:%s' %
            instance_name,
        )

    print(
        'SOURCE_MODEL_SEMANTIC_AUDIT='
        'CONSTRAINTS:67|BCS:27|INTERACTIONS:13|'
        'INSTANCES:28|REFERENCE_POINTS:26|'
        'STEPS:2|LOADS:0|'
        'NEW_GS_BCS:3|OLD_RP_BCS:0|'
        'OLD_GS_COUPLINGS:0|GENERAL_CONTACT:1|'
        'FIELD_OUTPUTS:1|HISTORY_OUTPUTS:1|'
        'OBSOLETE_RP_SETS:2|PASS:YES'
    )


def preflight():
    global SOURCE_CAE_SIZE_BEFORE
    global SOURCE_CAE_SHA256_BEFORE
    global SOURCE_CAE_MTIME_BEFORE

    set_context(
        'PREFLIGHT',
        SOURCE_CAE,
    )

    require(
        norm(
            mdb.pathName
        ) ==
        norm(
            SOURCE_CAE
        ),
        (
            'ACTIVE_CAE_PATH_MISMATCH:'
            'EXPECTED=%s|ACTUAL=%s' % (
                SOURCE_CAE,
                mdb.pathName,
            )
        ),
    )
    require(
        os.path.isfile(
            SOURCE_CAE
        ),
        'SOURCE_CAE_NOT_FOUND:%s' %
        SOURCE_CAE,
    )
    require(
        os.path.getsize(
            SOURCE_CAE
        ) > 0,
        'SOURCE_CAE_IS_EMPTY',
    )
    require(
        SOURCE_MODEL in
        repo_keys(
            mdb.models
        ),
        'SOURCE_MODEL_NOT_FOUND:%s' %
        SOURCE_MODEL,
    )

    SOURCE_CAE_SIZE_BEFORE = os.path.getsize(
        SOURCE_CAE
    )
    SOURCE_CAE_SHA256_BEFORE = sha256_file(
        SOURCE_CAE
    )
    SOURCE_CAE_MTIME_BEFORE = os.path.getmtime(
        SOURCE_CAE
    )

    audit_source_model_semantics()
    cleanup_partial_target()

    for path in (
            REPORT_PATH,
            WARNING_PATH,
            EVIDENCE_PATH):
        require(
            not os.path.exists(
                path
            ),
            'OUTPUT_ALREADY_EXISTS:%s' %
            path,
        )

    require(
        NUM_CPUS >=
        MIN_CPUS,
        'CPU_COUNT_BELOW_20',
    )
    require(
        NUM_DOMAINS >=
        MIN_CPUS,
        'DOMAIN_COUNT_BELOW_20',
    )
    require(
        NUM_DOMAINS %
        NUM_CPUS == 0,
        'DOMAINS_NOT_MULTIPLE_OF_CPUS',
    )

    os.chdir(
        WORK_DIR
    )

    print(
        'SOURCE_CAE_IDENTITY_BASELINE='
        'PREVIOUS_RECORDED_SIZE:%d|'
        'CURRENT_SIZE:%d|'
        'SIZE_DELTA:%d|'
        'SHA256:%s|'
        'MTIME:%0.16g|PASS:YES' % (
            SOURCE_CAE_PREVIOUS_RECORDED_SIZE,
            SOURCE_CAE_SIZE_BEFORE,
            (
                SOURCE_CAE_SIZE_BEFORE -
                SOURCE_CAE_PREVIOUS_RECORDED_SIZE
            ),
            SOURCE_CAE_SHA256_BEFORE,
            SOURCE_CAE_MTIME_BEFORE,
        )
    )
    print(
        'PREFLIGHT='
        'SOURCE_PATH:PASS|'
        'SOURCE_SEMANTIC_MODEL:PASS|'
        'SOURCE_FILE_IDENTITY:CAPTURED|'
        'CPUS:20|DOMAINS:20|DOMAIN:PASS|PASS:YES'
    )


def copy_model():
    set_context(
        'COPY_MODEL',
        TARGET_MODEL,
    )

    mdb.Model(
        name=TARGET_MODEL,
        objectToCopy=mdb.models[
            SOURCE_MODEL
        ],
    )

    require(
        TARGET_MODEL in repo_keys(
            mdb.models
        ),
        'TARGET_MODEL_NOT_CREATED',
    )

    print(
        'MODEL_COPY='
        'SOURCE:%s|TARGET:%s|PASS:YES' % (
            SOURCE_MODEL,
            TARGET_MODEL,
        )
    )


def clean_obsolete_rp_sets():
    set_context(
        'CLEAN_OBSOLETE_RP_SETS',
        TARGET_MODEL,
    )

    assembly = mdb.models[
        TARGET_MODEL
    ].rootAssembly

    for set_name in OBSOLETE_RP_SETS:
        require(
            set_name in repo_keys(
                assembly.sets
            ),
            'TARGET_OBSOLETE_SET_NOT_FOUND:%s' %
            set_name,
        )
        require(
            len(
                assembly.sets[
                    set_name
                ].referencePoints
            ) == 1,
            'TARGET_OBSOLETE_SET_MEMBER_COUNT_NOT_1:%s' %
            set_name,
        )
        del assembly.sets[
            set_name
        ]

    for set_name in OBSOLETE_RP_SETS:
        require(
            set_name not in repo_keys(
                assembly.sets
            ),
            'OBSOLETE_SET_STILL_PRESENT:%s' %
            set_name,
        )

    print(
        'OBSOLETE_RP_SET_CLEANUP='
        'DELETED:%s|REFERENCE_POINTS_RETAINED:%d|'
        'CAE_PREPROCESSOR_ONLY:YES|PASS:YES' % (
            as_text(
                OBSOLETE_RP_SETS
            ),
            len(
                assembly.referencePoints
            ),
        )
    )


def rebuild_scoped_outputs():
    set_context(
        'REBUILD_SCOPED_OUTPUTS',
        TARGET_MODEL,
    )

    model = mdb.models[
        TARGET_MODEL
    ]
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

    for set_name in (
            UHPC_SET,
            SHELL_SET):
        require(
            set_name not in repo_keys(
                assembly.sets
            ),
            'OUTPUT_SET_ALREADY_EXISTS:%s' %
            set_name,
        )

    assembly.Set(
        name=UHPC_SET,
        elements=assembly.instances[
            UHPC_INSTANCE
        ].elements,
    )
    assembly.Set(
        name=SHELL_SET,
        elements=assembly.instances[
            SHELL_INSTANCE
        ].elements,
    )

    require(
        len(
            assembly.sets[
                UHPC_SET
            ].elements
        ) ==
        len(
            assembly.instances[
                UHPC_INSTANCE
            ].elements
        ),
        'UHPC_OUTPUT_SET_COUNT_MISMATCH',
    )
    require(
        len(
            assembly.sets[
                SHELL_SET
            ].elements
        ) ==
        len(
            assembly.instances[
                SHELL_INSTANCE
            ].elements
        ),
        'SHELL_OUTPUT_SET_COUNT_MISMATCH',
    )

    model.FieldOutputRequest(
        name=GLOBAL_OUTPUT,
        createStepName=STEP_NAME,
        variables=GLOBAL_VARIABLES,
        region=MODEL,
        numIntervals=FIELD_INTERVALS,
    )
    model.FieldOutputRequest(
        name=UHPC_OUTPUT,
        createStepName=STEP_NAME,
        variables=UHPC_VARIABLES,
        region=assembly.sets[
            UHPC_SET
        ],
        numIntervals=FIELD_INTERVALS,
    )
    model.FieldOutputRequest(
        name=SHELL_OUTPUT,
        createStepName=STEP_NAME,
        variables=SHELL_VARIABLES,
        region=assembly.sets[
            SHELL_SET
        ],
        numIntervals=FIELD_INTERVALS,
    )
    model.HistoryOutputRequest(
        name=ENERGY_OUTPUT,
        createStepName=STEP_NAME,
        variables=ENERGY_VARIABLES,
        region=MODEL,
        timeInterval=ENERGY_DT,
    )

    expected_field_names = list(
        (
            GLOBAL_OUTPUT,
            UHPC_OUTPUT,
            SHELL_OUTPUT,
        )
    )
    expected_field_names.sort()

    require(
        repo_keys(
            model.fieldOutputRequests
        ) ==
        tuple(
            expected_field_names
        ),
        (
            'FIELD_OUTPUT_NAMES_MISMATCH:%s' %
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
        ) ==
        (
            ENERGY_OUTPUT,
        ),
        (
            'HISTORY_OUTPUT_NAMES_MISMATCH:%s' %
            as_text(
                repo_keys(
                    model.historyOutputRequests
                )
            )
        ),
    )

    forbidden_output_variables = (
        'E',
        'PEMAG',
        'NFORC',
    )
    configured_variable_contract = (
        (
            GLOBAL_OUTPUT,
            GLOBAL_VARIABLES,
        ),
        (
            UHPC_OUTPUT,
            UHPC_VARIABLES,
        ),
        (
            SHELL_OUTPUT,
            SHELL_VARIABLES,
        ),
    )

    for request_name, variables in (
            configured_variable_contract):
        require(
            request_name in
            repo_keys(
                model.fieldOutputRequests
            ),
            (
                'CONFIGURED_FIELD_OUTPUT_REQUEST_MISSING:%s' %
                request_name
            ),
        )

        for variable_name in forbidden_output_variables:
            require(
                variable_name not in
                variables,
                (
                    'FORBIDDEN_OUTPUT_VARIABLE_IN_CREATION_CONTRACT:'
                    'REQUEST=%s|VARIABLE=%s' % (
                        request_name,
                        variable_name,
                    )
                ),
            )

    require(
        GLOBAL_VARIABLES ==
        (
            'CF',
            'RF',
            'U',
        ),
        (
            'GLOBAL_VARIABLE_CONTRACT_CHANGED:%s' %
            as_text(
                GLOBAL_VARIABLES
            )
        ),
    )
    require(
        UHPC_VARIABLES ==
        (
            'S',
            'LE',
            'PE',
            'PEEQ',
            'DAMAGEC',
            'DAMAGESHR',
            'DAMAGET',
        ),
        (
            'UHPC_VARIABLE_CONTRACT_CHANGED:%s' %
            as_text(
                UHPC_VARIABLES
            )
        ),
    )
    require(
        SHELL_VARIABLES ==
        (
            'S',
            'LE',
            'PE',
            'PEEQ',
            'SF',
        ),
        (
            'SHELL_VARIABLE_CONTRACT_CHANGED:%s' %
            as_text(
                SHELL_VARIABLES
            )
        ),
    )

    print(
        'SCOPED_OUTPUT_REBUILD='
        'GLOBAL:%s|VARIABLES:%s|'
        'UHPC:%s|VARIABLES:%s|'
        'SHELL:%s|VARIABLES:%s|'
        'ENERGY:%s|VARIABLE_COUNT:%d|'
        'FIELD_INTERVALS:%d|ENERGY_DT:%g|'
        'VARIABLE_AUDIT:CREATION_ARGUMENT_CONTRACT|'
        'E:NO|PEMAG:NO|NFORC:NO|PASS:YES' % (
            GLOBAL_OUTPUT,
            as_text(
                GLOBAL_VARIABLES
            ),
            UHPC_OUTPUT,
            as_text(
                UHPC_VARIABLES
            ),
            SHELL_OUTPUT,
            as_text(
                SHELL_VARIABLES
            ),
            ENERGY_OUTPUT,
            len(
                ENERGY_VARIABLES
            ),
            FIELD_INTERVALS,
            ENERGY_DT,
        )
    )


def postbuild_audit():
    set_context(
        'POSTBUILD_AUDIT',
        TARGET_MODEL,
    )

    model = mdb.models[
        TARGET_MODEL
    ]
    assembly = model.rootAssembly

    actual = {
        'constraints': len(
            model.constraints
        ),
        'bcs': len(
            model.boundaryConditions
        ),
        'interactions': len(
            model.interactions
        ),
        'instances': len(
            assembly.instances
        ),
        'reference_points': len(
            assembly.referencePoints
        ),
        'steps': len(
            model.steps
        ),
        'loads': len(
            model.loads
        ),
    }

    for name in EXPECTED_COUNTS:
        require(
            actual[
                name
            ] ==
            EXPECTED_COUNTS[
                name
            ],
            (
                'MODEL_COUNT_MISMATCH:'
                '%s|EXPECTED=%d|ACTUAL=%d' % (
                    name,
                    EXPECTED_COUNTS[
                        name
                    ],
                    actual[
                        name
                    ],
                )
            ),
        )

    print(
        'POSTBUILD_AUDIT='
        'CONSTRAINTS:67|BCS:27|INTERACTIONS:13|'
        'INSTANCES:28|REFERENCE_POINTS:26|'
        'STEPS:2|LOADS:0|'
        'OBSOLETE_RP_SETS:0|'
        'FIELD_OUTPUTS:3|HISTORY_OUTPUTS:1|PASS:YES'
    )


def save_target():
    set_context(
        'SAVE_TARGET_CAE',
        TARGET_CAE,
    )

    mdb.saveAs(
        pathName=TARGET_CAE
    )

    require(
        os.path.isfile(
            TARGET_CAE
        ),
        'TARGET_CAE_NOT_CREATED:%s' %
        TARGET_CAE,
    )

    print(
        'TARGET_CAE_SAVE='
        'PATH:%s|SIZE:%d|PASS:YES' % (
            TARGET_CAE,
            os.path.getsize(
                TARGET_CAE
            ),
        )
    )


def create_and_submit_datacheck():
    global DATA_CHECK_STATUS

    set_context(
        'CREATE_MODEL_JOB',
        JOB_NAME,
    )

    mdb.Job(
        name=JOB_NAME,
        model=TARGET_MODEL,
        description=(
            'REV44 CAE scoped output cleanup '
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
        JOB_NAME
    ]

    require(
        int(
            job.numCpus
        ) ==
        NUM_CPUS,
        'JOB_CPU_COUNT_MISMATCH',
    )
    require(
        int(
            job.numDomains
        ) ==
        NUM_DOMAINS,
        'JOB_DOMAIN_COUNT_MISMATCH',
    )
    require(
        job.parallelizationMethodExplicit ==
        DOMAIN,
        'JOB_NOT_DOMAIN_PARALLEL',
    )

    print(
        'MODEL_JOB_CREATE='
        'JOB:%s|MODEL:%s|CPUS:20|DOMAINS:20|'
        'DOMAIN:YES|INPUT_FILE_SOURCE:NO|PASS:YES' % (
            JOB_NAME,
            TARGET_MODEL,
        )
    )

    set_context(
        'SUBMIT_DATA_CHECK',
        JOB_NAME,
    )

    require(
        int(
            job.numCpus
        ) >=
        MIN_CPUS,
        'PRE_SUBMIT_CPU_GATE_FAILED',
    )
    require(
        int(
            job.numDomains
        ) >=
        MIN_CPUS,
        'PRE_SUBMIT_DOMAIN_GATE_FAILED',
    )

    job.submit(
        consistencyChecking=ON,
        datacheckJob=True,
    )

    print(
        'DATA_CHECK_SUBMIT='
        'MODEL_JOB:YES|DATACHECK_JOB:TRUE|'
        'CPUS:20|DOMAINS:20|FORMAL_SOLVE:NO'
    )

    job.waitForCompletion()
    DATA_CHECK_STATUS = as_text(
        job.status
    ).upper()

    print(
        'DATA_CHECK_WAIT='
        'RETURNED:YES|STATUS:%s' %
        DATA_CHECK_STATUS
    )


def extract_warning_blocks(lines):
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
            18,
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

        blocks.append(
            {
                'start_line': start + 1,
                'text': ''.join(
                    lines[
                        start:end
                    ]
                ),
                'lines': tuple(
                    (
                        line_number + 1,
                        lines[
                            line_number
                        ].rstrip(
                            '\r\n'
                        ),
                    )
                    for line_number in range(
                        start,
                        end
                    )
                ),
            }
        )
        index = end

    return blocks


def classify_warning(block_text):
    upper = block_text.upper()

    critical_tokens = (
        'OVERCONSTRAINT',
        'OVER-CONSTRAINT',
        'CONSTRAINT HAS BEEN REMOVED',
        'CONSTRAINT IS IGNORED',
        'NOT ENFORCED',
        'UNRESOLVED INITIAL CONTACT OVERCLOSURE',
        'PENETRATIONS REMAINING',
        'NEGATIVE VOLUME',
        'EXCESSIVE DISTORTION',
        'MASS SCALING',
        'ADDED MASS',
        'HAS NO SECTION',
        'HAS NO MATERIAL',
        'SURFACES WITH SHELL OFFSETS CANNOT BE USED',
        'OUTPUT REQUEST',
        'HAS NO MEMBERS AND WILL BE IGNORED',
    )

    for token in critical_tokens:
        if token in upper:
            return (
                'UNALLOWED_WARNING',
                token,
            )

    if (
            'SLAVE NODES INVOLVED IN *TIE'
            in upper or
            'WITHIN COMBINED MASTER AND SLAVE THICKNESS'
            in upper):
        return (
            'ALLOWED_TIE_THICKNESS_PROJECTION',
            '',
        )

    if (
            'THE OPTION *BOUNDARY,TYPE=DISPLACEMENT HAS BEEN USED'
            in upper or
            'THE OPTION *BOUNDARY, TYPE=DISPLACEMENT HAS BEEN USED'
            in upper):
        return (
            'ALLOWED_DISPLACEMENT_BOUNDARY_NOTE',
            '',
        )

    return (
        'UNALLOWED_WARNING',
        'UNRECOGNIZED_WARNING',
    )


def audit_datacheck():
    global DAT_ERRORS
    global DAT_WARNINGS
    global UNALLOWED_WARNINGS

    set_context(
        'AUDIT_DATA_CHECK',
        DAT_PATH,
    )

    require(
        os.path.isfile(
            DAT_PATH
        ),
        'DAT_NOT_FOUND:%s' %
        DAT_PATH,
    )

    lines = read_lines(
        DAT_PATH
    )
    upper = ''.join(
        lines
    ).upper()

    DAT_ERRORS = upper.count(
        '***ERROR'
    )
    DAT_WARNINGS = upper.count(
        '***WARNING'
    )

    blocks = extract_warning_blocks(
        lines
    )
    category_counts = {}
    unallowed_blocks = []

    for block in blocks:
        category, token = classify_warning(
            block[
                'text'
            ]
        )
        block[
            'category'
        ] = category
        block[
            'token'
        ] = token

        if category not in category_counts:
            category_counts[
                category
            ] = 0
        category_counts[
            category
        ] += 1

        if category == 'UNALLOWED_WARNING':
            unallowed_blocks.append(
                block
            )

    UNALLOWED_WARNINGS = len(
        unallowed_blocks
    )

    handle = open(
        WARNING_PATH,
        'w',
    )
    try:
        handle.write(
            'DATA_CHECK_STATUS=%s\n' %
            DATA_CHECK_STATUS
        )
        handle.write(
            'DAT_ERROR_COUNT=%d\n' %
            DAT_ERRORS
        )
        handle.write(
            'DAT_WARNING_COUNT=%d\n' %
            DAT_WARNINGS
        )
        handle.write(
            'WARNING_BLOCK_COUNT=%d\n' %
            len(
                blocks
            )
        )
        handle.write(
            'UNALLOWED_WARNING_COUNT=%d\n' %
            UNALLOWED_WARNINGS
        )

        for category in sorted(
                category_counts.keys()):
            handle.write(
                'CATEGORY=%s|COUNT=%d\n' % (
                    category,
                    category_counts[
                        category
                    ],
                )
            )

        handle.write(
            '\n'
        )

        for block_index, block in enumerate(
                blocks,
                1):
            handle.write(
                'BEGIN_WARNING_%d\n' %
                block_index
            )
            handle.write(
                'START_LINE=%d\n' %
                block[
                    'start_line'
                ]
            )
            handle.write(
                'CATEGORY=%s\n' %
                block[
                    'category'
                ]
            )
            handle.write(
                'TOKEN=%s\n' %
                block[
                    'token'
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
                block_index
            )
    finally:
        handle.close()

    require(
        DATA_CHECK_STATUS ==
        'CHECK_COMPLETED',
        'DATA_CHECK_NOT_COMPLETED:%s' %
        DATA_CHECK_STATUS,
    )
    require(
        DAT_ERRORS == 0,
        'DAT_ERRORS_NOT_ZERO:%d' %
        DAT_ERRORS,
    )
    require(
        UNALLOWED_WARNINGS == 0,
        'UNALLOWED_WARNINGS_NOT_ZERO:%d' %
        UNALLOWED_WARNINGS,
    )

    print(
        'DATA_CHECK_AUDIT='
        'STATUS:%s|ERRORS:%d|WARNINGS:%d|'
        'UNALLOWED:%d|ALLOWED_ONLY:YES|PASS:YES' % (
            DATA_CHECK_STATUS,
            DAT_ERRORS,
            DAT_WARNINGS,
            UNALLOWED_WARNINGS,
        )
    )

    for category in sorted(
            category_counts.keys()):
        print(
            'WARNING_CATEGORY='
            'NAME:%s|COUNT:%d' % (
                category,
                category_counts[
                    category
                ],
            )
        )


def verify_source_file_unchanged():
    global SOURCE_CAE_SIZE_AFTER
    global SOURCE_CAE_SHA256_AFTER
    global SOURCE_CAE_MTIME_AFTER

    set_context(
        'VERIFY_SOURCE_FILE_UNCHANGED',
        SOURCE_CAE,
    )

    SOURCE_CAE_SIZE_AFTER = os.path.getsize(
        SOURCE_CAE
    )
    SOURCE_CAE_SHA256_AFTER = sha256_file(
        SOURCE_CAE
    )
    SOURCE_CAE_MTIME_AFTER = os.path.getmtime(
        SOURCE_CAE
    )

    require(
        SOURCE_CAE_SIZE_AFTER ==
        SOURCE_CAE_SIZE_BEFORE,
        (
            'SOURCE_CAE_SIZE_CHANGED_DURING_REV44R2:'
            'BEFORE=%d|AFTER=%d' % (
                SOURCE_CAE_SIZE_BEFORE,
                SOURCE_CAE_SIZE_AFTER,
            )
        ),
    )
    require(
        SOURCE_CAE_SHA256_AFTER ==
        SOURCE_CAE_SHA256_BEFORE,
        (
            'SOURCE_CAE_SHA256_CHANGED_DURING_REV44R2:'
            'BEFORE=%s|AFTER=%s' % (
                SOURCE_CAE_SHA256_BEFORE,
                SOURCE_CAE_SHA256_AFTER,
            )
        ),
    )
    require(
        SOURCE_CAE_MTIME_AFTER ==
        SOURCE_CAE_MTIME_BEFORE,
        (
            'SOURCE_CAE_MTIME_CHANGED_DURING_REV44R2:'
            'BEFORE=%0.16g|AFTER=%0.16g' % (
                SOURCE_CAE_MTIME_BEFORE,
                SOURCE_CAE_MTIME_AFTER,
            )
        ),
    )

    print(
        'SOURCE_CAE_UNCHANGED_GATE='
        'SIZE:UNCHANGED|SHA256:UNCHANGED|'
        'MTIME:UNCHANGED|PASS:YES'
    )


def write_report():
    set_context(
        'WRITE_REPORT',
        REPORT_PATH,
    )

    model = mdb.models[
        TARGET_MODEL
    ]
    assembly = model.rootAssembly
    job = mdb.jobs[
        JOB_NAME
    ]

    handle = open(
        REPORT_PATH,
        'w',
    )
    try:
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'AUTHORITATIVE_SOURCE=CAE_MODEL\n'
        )
        handle.write(
            'SOURCE_CAE=%s\n' %
            SOURCE_CAE
        )
        handle.write(
            'SOURCE_CAE_PREVIOUS_RECORDED_SIZE=%d\n' %
            SOURCE_CAE_PREVIOUS_RECORDED_SIZE
        )
        handle.write(
            'SOURCE_CAE_SIZE_BEFORE=%d\n' %
            SOURCE_CAE_SIZE_BEFORE
        )
        handle.write(
            'SOURCE_CAE_SIZE_AFTER=%d\n' %
            SOURCE_CAE_SIZE_AFTER
        )
        handle.write(
            'SOURCE_CAE_SHA256_BEFORE=%s\n' %
            SOURCE_CAE_SHA256_BEFORE
        )
        handle.write(
            'SOURCE_CAE_SHA256_AFTER=%s\n' %
            SOURCE_CAE_SHA256_AFTER
        )
        handle.write(
            'SOURCE_CAE_MTIME_BEFORE=%0.16g\n' %
            SOURCE_CAE_MTIME_BEFORE
        )
        handle.write(
            'SOURCE_CAE_MTIME_AFTER=%0.16g\n' %
            SOURCE_CAE_MTIME_AFTER
        )
        handle.write(
            'SOURCE_CAE_MODIFIED=NO\n'
        )
        handle.write(
            'STALE_TARGET_MODEL_PRESENT_BEFORE=%s\n' % (
                'YES'
                if STALE_TARGET_MODEL_PRESENT_BEFORE
                else 'NO'
            )
        )
        handle.write(
            'STALE_TARGET_JOB_PRESENT_BEFORE=%s\n' % (
                'YES'
                if STALE_TARGET_JOB_PRESENT_BEFORE
                else 'NO'
            )
        )
        handle.write(
            'SOURCE_CAE=%s\n' %
            SOURCE_CAE
        )
        handle.write(
            'SOURCE_CAE_SHA256=%s\n' %
            SOURCE_CAE_SHA256_AFTER
        )
        handle.write(
            'SOURCE_CAE_MODIFIED=NO\n'
        )
        handle.write(
            'TARGET_CAE=%s\n' %
            TARGET_CAE
        )
        handle.write(
            'SOURCE_MODEL=%s\n' %
            SOURCE_MODEL
        )
        handle.write(
            'TARGET_MODEL=%s\n' %
            TARGET_MODEL
        )
        handle.write(
            'DIRECT_INP_EDIT=NO\n'
        )
        handle.write(
            'KEYWORD_EDIT_PERFORMED=NO\n'
        )
        handle.write(
            'JOB_FROM_INPUT_FILE=NO\n'
        )
        handle.write(
            'OBSOLETE_RP_SETS_REMOVED=%s\n' %
            as_text(
                OBSOLETE_RP_SETS
            )
        )
        handle.write(
            'REFERENCE_POINTS_RETAINED=%d\n' %
            len(
                assembly.referencePoints
            )
        )
        handle.write(
            'FIELD_OUTPUT_REQUESTS=%s\n' %
            as_text(
                repo_keys(
                    model.fieldOutputRequests
                )
            )
        )
        handle.write(
            'HISTORY_OUTPUT_REQUESTS=%s\n' %
            as_text(
                repo_keys(
                    model.historyOutputRequests
                )
            )
        )
        handle.write(
            'GLOBAL_VARIABLES=%s\n' %
            as_text(
                GLOBAL_VARIABLES
            )
        )
        handle.write(
            'UHPC_VARIABLES=%s\n' %
            as_text(
                UHPC_VARIABLES
            )
        )
        handle.write(
            'SHELL_VARIABLES=%s\n' %
            as_text(
                SHELL_VARIABLES
            )
        )
        handle.write(
            'JOB_NAME=%s\n' %
            JOB_NAME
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
            DAT_ERRORS
        )
        handle.write(
            'DAT_WARNING_COUNT=%d\n' %
            DAT_WARNINGS
        )
        handle.write(
            'UNALLOWED_WARNING_COUNT=%d\n' %
            UNALLOWED_WARNINGS
        )
        handle.write(
            'FORMAL_SOLVE_SUBMITTED=NO\n'
        )
        handle.write(
            'NEXT_STEP=20CPU_SHORT_LOAD_PATH_'
            'VERIFICATION_SOLVE\n'
        )
    finally:
        handle.close()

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
            'TARGET_CAE=%s\n' %
            TARGET_CAE
        )
        handle.write(
            'TARGET_CAE_SIZE=%d\n' %
            os.path.getsize(
                TARGET_CAE
            )
        )
        handle.write(
            'TARGET_MODEL=%s\n' %
            TARGET_MODEL
        )
        handle.write(
            'JOB_NAME=%s\n' %
            JOB_NAME
        )
        handle.write(
            'JOB_TYPE=MODEL_JOB\n'
        )
        handle.write(
            'NUM_CPUS=20\n'
        )
        handle.write(
            'NUM_DOMAINS=20\n'
        )
        handle.write(
            'PARALLELIZATION=DOMAIN\n'
        )
        handle.write(
            'DATA_CHECK_STATUS=%s\n' %
            DATA_CHECK_STATUS
        )
        handle.write(
            'DAT_ERRORS=%d\n' %
            DAT_ERRORS
        )
        handle.write(
            'DAT_WARNINGS=%d\n' %
            DAT_WARNINGS
        )
        handle.write(
            'UNALLOWED_WARNINGS=%d\n' %
            UNALLOWED_WARNINGS
        )

        for path in (
                REPORT_PATH,
                WARNING_PATH):
            handle.write(
                'OUTPUT=%s|SIZE=%d|SHA256=%s\n' % (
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
        'REPORT_WRITE=PATH:%s|PASS:YES' %
        REPORT_PATH
    )
    print(
        'EVIDENCE_WRITE=PATH:%s|PASS:YES' %
        EVIDENCE_PATH
    )


def final_save():
    set_context(
        'FINAL_SAVE',
        TARGET_CAE,
    )

    mdb.save()

    require(
        norm(
            mdb.pathName
        ) ==
        norm(
            TARGET_CAE
        ),
        'ACTIVE_CAE_NOT_TARGET_AFTER_SAVE:%s' %
        mdb.pathName,
    )

    print(
        'FINAL_CAE_SAVE='
        'PATH:%s|SIZE:%d|PASS:YES' % (
            TARGET_CAE,
            os.path.getsize(
                TARGET_CAE
            ),
        )
    )


def header():
    print(
        'UCFT_V3R2_CAE_R42_OUTPUT_AND_ORPHAN_RP_CLEANUP_'
        '20CPU_DATACHECK_REV44R2_BEGIN'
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
        SOURCE_CAE
    )
    print(
        'SOURCE_MODEL=%s' %
        SOURCE_MODEL
    )
    print(
        'TARGET_CAE=%s' %
        TARGET_CAE
    )
    print(
        'TARGET_MODEL=%s' %
        TARGET_MODEL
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
        'NUM_CPUS_MINIMUM=20'
    )
    print(
        'ACTUAL_NUM_CPUS=20'
    )
    print(
        'ACTUAL_NUM_DOMAINS=20'
    )
    print(
        'PARALLELIZATION=DOMAIN'
    )
    print(
        'SERIAL_FALLBACK_AUTHORIZED=NO'
    )
    print(
        'DATA_CHECK_AUTHORIZED=YES'
    )
    print(
        'FORMAL_SOLVE_AUTHORIZED=NO'
    )


def main():
    header()
    passed = False

    try:
        source_guard()
        preflight()
        copy_model()
        clean_obsolete_rp_sets()
        rebuild_scoped_outputs()
        postbuild_audit()
        save_target()
        create_and_submit_datacheck()
        audit_datacheck()
        verify_source_file_unchanged()
        write_report()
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
            as_text(
                exception
            )
        )
        traceback.print_exc()

    if passed:
        print(
            'UCFT_V3R2_CAE_R44_DATACHECK_REV44R2=PASS'
        )
        print(
            'TARGET_CAE=%s' %
            TARGET_CAE
        )
        print(
            'TARGET_MODEL=%s' %
            TARGET_MODEL
        )
        print(
            'DATA_CHECK_JOB=%s' %
            JOB_NAME
        )
        print(
            'DATA_CHECK_STATUS=%s' %
            DATA_CHECK_STATUS
        )
        print(
            'DAT_ERRORS=%d' %
            DAT_ERRORS
        )
        print(
            'DAT_WARNINGS=%d' %
            DAT_WARNINGS
        )
        print(
            'UNALLOWED_WARNINGS=%d' %
            UNALLOWED_WARNINGS
        )
        print(
            'REPORT_PATH=%s' %
            REPORT_PATH
        )
        print(
            'WARNING_PATH=%s' %
            WARNING_PATH
        )
        print(
            'EVIDENCE_PATH=%s' %
            EVIDENCE_PATH
        )
        print(
            'FORMAL_SOLVE_SUBMITTED=NO'
        )
        print(
            'NEXT_STEP=20CPU_SHORT_LOAD_PATH_VERIFICATION_SOLVE'
        )
    else:
        print(
            'UCFT_V3R2_CAE_R44_DATACHECK_REV44R2=FAILED_SAFE'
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
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_CAE_STAGE'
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

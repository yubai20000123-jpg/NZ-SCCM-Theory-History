# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
from odbAccess import openOdb
import ast
import csv
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_B_OVER_H_SELECTED_SHORT_LOAD_PATH_VERIFICATION_'
    '20CPU_REV46.py'
)
SCRIPT_REVISION = 46
SCRIPT_BUILD_MARKER = (
    'UCFT_R45R2_BH005_BH032_BH100_'
    'SHORT_SOLVE_DIRECT_GS_LOAD_PATH_'
    'CORE_TRANSFER_REACTION_ENERGY_AUDIT'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'

SOURCE_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_SWEEP_R45R2.cae',
)
TARGET_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_SHORTVERIFY_R46.cae',
)

STEP_NAME = 'Step-1'
AMPLITUDE_NAME = 'AMP_LOAD_U3'
LOAD_BC_NAME = 'BC_GS_LOAD_U3_R45R2'

LOAD_NODE_SET = 'SET_GS_LOAD_MIDLINE_R45R2'
FIX_NODE_SET = 'SET_GS_FIX_MIDLINE_R45R2'
CORE_LOAD_SET = 'SET_CORE_LOAD_END_SV_R46'
CORE_FIX_SET = 'SET_CORE_FIX_END_SV_R46'

CORE_INSTANCE = 'C-C-1'
SHELL_INSTANCE = 'C-S-SHELL-1'

SHORT_TIME = 0.1
SHORT_DISPLACEMENT_U3 = 0.3
ORIGINAL_TIME = 5.0
ORIGINAL_DISPLACEMENT_U3 = 15.0
TARGET_RATE = SHORT_DISPLACEMENT_U3 / SHORT_TIME

NUM_CPUS = 20
NUM_DOMAINS = 20
MINIMUM_CPUS = 20

CORE_END_TOLERANCE = 1.0e-6
DISPLACEMENT_TOLERANCE = 3.0e-5
FIX_DISPLACEMENT_TOLERANCE = 1.0e-5
MINIMUM_CORE_TRANSFER_RATIO = 0.50
MINIMUM_REACTION_ABS = 1000.0
MAXIMUM_FINAL_BALANCE_RATIO = 0.25
MAXIMUM_FINAL_KE_IE_RATIO = 0.10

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

CASE_CONTRACTS = (
    {
        'case_id': 'BH_005',
        'ratio': 5.0,
        'width': 250.0,
        'support_mode': 'BASIC_NONLOADED_EDGE',
        'source_model': 'UCFT_BH_005_EDGE_R45R2',
        'target_model': 'UCFT_BH_005_EDGE_SV_R46',
        'job_name': 'UCFT_BH_005_EDGE_SV_R46',
        'expected_parts': 3,
        'expected_instances': 4,
        'expected_interactions': 1,
        'expected_constraints': 7,
        'expected_bcs': 5,
        'expected_rps': 0,
        'expected_gs_nodes': 41,
    },
    {
        'case_id': 'BH_032',
        'ratio': 32.0,
        'width': 1600.0,
        'support_mode': 'PART25_PART27',
        'source_model': 'UCFT_BH_032_HW_R45R2',
        'target_model': 'UCFT_BH_032_HW_SV_R46',
        'job_name': 'UCFT_BH_032_HW_SV_R46',
        'expected_parts': 5,
        'expected_instances': 28,
        'expected_interactions': 13,
        'expected_constraints': 67,
        'expected_bcs': 27,
        'expected_rps': 24,
        'expected_gs_nodes': 257,
    },
    {
        'case_id': 'BH_100',
        'ratio': 100.0,
        'width': 5000.0,
        'support_mode': 'PART25_PART27',
        'source_model': 'UCFT_BH_100_HW_R45R2',
        'target_model': 'UCFT_BH_100_HW_SV_R46',
        'job_name': 'UCFT_BH_100_HW_SV_R46',
        'expected_parts': 5,
        'expected_instances': 28,
        'expected_interactions': 13,
        'expected_constraints': 67,
        'expected_bcs': 27,
        'expected_rps': 24,
        'expected_gs_nodes': 801,
    },
)

SUMMARY_CSV = os.path.join(
    WORK_DIR,
    'UCFT_B_OVER_H_SHORTVERIFY_R46_SUMMARY.csv',
)
SUMMARY_TXT = os.path.join(
    WORK_DIR,
    'UCFT_B_OVER_H_SHORTVERIFY_R46_SUMMARY.txt',
)
EVIDENCE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_B_OVER_H_SHORTVERIFY_R46.evidence.sha256.txt',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'
CASE_RESULTS = []


class ControlledVerificationError(Exception):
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
    raise ControlledVerificationError(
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

    script_file = os.path.join(
        WORK_DIR,
        SCRIPT_NAME,
    )
    require(
        os.path.isfile(
            script_file
        ),
        'SCRIPT_NOT_FOUND:%s' %
        script_file,
    )

    tree = ast.parse(
        read_text(
            script_file
        ),
        filename=script_file,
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
            name = None

            if isinstance(
                    node.func,
                    ast.Name):
                name = node.func.id
            elif isinstance(
                    node.func,
                    ast.Attribute):
                name = node.func.attr

            if name in forbidden_calls:
                bad_calls.append(
                    (
                        int(
                            getattr(
                                node,
                                'lineno',
                                -1,
                            )
                        ),
                        name,
                    )
                )

        if (
                isinstance(
                    node,
                    ast.Attribute
                ) and
                node.attr == forbidden_attribute):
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
        'AST:PASS|DIRECT_INP_EDIT:NO|'
        'JOB_FROM_INPUT_FILE_CALLS:0|'
        'WRITE_INPUT_CALLS:0|'
        'KEYWORD_ACCESS:0|PASS:YES'
    )


def source_model_audit(
        model,
        contract):

    assembly = model.rootAssembly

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
        'rps': len(
            assembly.referencePoints
        ),
    }

    expected_mapping = (
        (
            'parts',
            'expected_parts',
        ),
        (
            'instances',
            'expected_instances',
        ),
        (
            'interactions',
            'expected_interactions',
        ),
        (
            'constraints',
            'expected_constraints',
        ),
        (
            'bcs',
            'expected_bcs',
        ),
        (
            'rps',
            'expected_rps',
        ),
    )

    for actual_key, expected_key in expected_mapping:
        require(
            actual[
                actual_key
            ] == contract[
                expected_key
            ],
            (
                'SOURCE_MODEL_COUNT_MISMATCH:'
                'CASE=%s|ITEM=%s|EXPECTED=%d|ACTUAL=%d' % (
                    contract[
                        'case_id'
                    ],
                    actual_key,
                    contract[
                        expected_key
                    ],
                    actual[
                        actual_key
                    ],
                )
            ),
        )

    require(
        len(
            model.steps
        ) == 2,
        'SOURCE_STEP_COUNT_NOT_2:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            model.loads
        ) == 0,
        'SOURCE_LOAD_REPOSITORY_NOT_ZERO:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        STEP_NAME in
        repo_keys(
            model.steps
        ),
        'SOURCE_STEP_NOT_FOUND:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        AMPLITUDE_NAME in
        repo_keys(
            model.amplitudes
        ),
        'SOURCE_AMPLITUDE_NOT_FOUND:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        LOAD_BC_NAME in
        repo_keys(
            model.boundaryConditions
        ),
        'SOURCE_LOAD_BC_NOT_FOUND:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        LOAD_NODE_SET in
        repo_keys(
            assembly.sets
        ),
        'SOURCE_LOAD_NODE_SET_NOT_FOUND:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        FIX_NODE_SET in
        repo_keys(
            assembly.sets
        ),
        'SOURCE_FIX_NODE_SET_NOT_FOUND:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            assembly.sets[
                LOAD_NODE_SET
            ].nodes
        ) == contract[
            'expected_gs_nodes'
        ],
        (
            'SOURCE_LOAD_NODE_COUNT_MISMATCH:'
            'CASE=%s|EXPECTED=%d|ACTUAL=%d' % (
                contract[
                    'case_id'
                ],
                contract[
                    'expected_gs_nodes'
                ],
                len(
                    assembly.sets[
                        LOAD_NODE_SET
                    ].nodes
                ),
            )
        ),
    )
    require(
        len(
            assembly.sets[
                FIX_NODE_SET
            ].nodes
        ) == contract[
            'expected_gs_nodes'
        ],
        (
            'SOURCE_FIX_NODE_COUNT_MISMATCH:'
            'CASE=%s|EXPECTED=%d|ACTUAL=%d' % (
                contract[
                    'case_id'
                ],
                contract[
                    'expected_gs_nodes'
                ],
                len(
                    assembly.sets[
                        FIX_NODE_SET
                    ].nodes
                ),
            )
        ),
    )
    require(
        CORE_INSTANCE in
        repo_keys(
            assembly.instances
        ),
        'SOURCE_CORE_INSTANCE_NOT_FOUND:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        SHELL_INSTANCE in
        repo_keys(
            assembly.instances
        ),
        'SOURCE_SHELL_INSTANCE_NOT_FOUND:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            model.fieldOutputRequests
        ) == 3,
        'SOURCE_FIELD_OUTPUT_COUNT_NOT_3:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            model.historyOutputRequests
        ) == 1,
        'SOURCE_HISTORY_OUTPUT_COUNT_NOT_1:%s' %
        contract[
            'case_id'
        ],
    )

    print(
        'SOURCE_MODEL_AUDIT='
        'CASE:%s|MODEL:%s|'
        'PARTS:%d|INSTANCES:%d|INTERACTIONS:%d|'
        'CONSTRAINTS:%d|BCS:%d|RPS:%d|'
        'GS_NODE_SETS:2X%d|'
        'FIELD_OUTPUTS:3|HISTORY_OUTPUTS:1|PASS:YES' % (
            contract[
                'case_id'
            ],
            contract[
                'source_model'
            ],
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
                'rps'
            ],
            contract[
                'expected_gs_nodes'
            ],
        )
    )


def preflight():
    set_context(
        'PREFLIGHT',
        SOURCE_CAE,
    )

    require(
        norm_path(
            mdb.pathName
        ) == norm_path(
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
        not os.path.exists(
            TARGET_CAE
        ),
        'TARGET_CAE_ALREADY_EXISTS:%s' %
        TARGET_CAE,
    )

    for path in (
            SUMMARY_CSV,
            SUMMARY_TXT,
            EVIDENCE_PATH):
        require(
            not os.path.exists(
                path
            ),
            'OUTPUT_ALREADY_EXISTS:%s' %
            path,
        )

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
        'NUM_DOMAINS_NOT_MULTIPLE_OF_CPUS',
    )
    require(
        abs(
            TARGET_RATE -
            ORIGINAL_DISPLACEMENT_U3 /
            ORIGINAL_TIME
        ) < 1.0e-12,
        'SHORT_LOADING_RATE_NOT_EQUAL_TO_ORIGINAL_RATE',
    )

    for contract in CASE_CONTRACTS:
        require(
            contract[
                'source_model'
            ] in
            repo_keys(
                mdb.models
            ),
            'SOURCE_MODEL_NOT_FOUND:%s' %
            contract[
                'source_model'
            ],
        )
        require(
            contract[
                'target_model'
            ] not in repo_keys(
                mdb.models
            ),
            'TARGET_MODEL_ALREADY_EXISTS:%s' %
            contract[
                'target_model'
            ],
        )
        require(
            contract[
                'job_name'
            ] not in repo_keys(
                mdb.jobs
            ),
            'TARGET_JOB_ALREADY_EXISTS:%s' %
            contract[
                'job_name'
            ],
        )

        for extension in (
                '.odb',
                '.lck',
                '.sta',
                '.dat',
                '.msg',
                '.com',
                '.prt',
                '.sim'):
            path = os.path.join(
                WORK_DIR,
                contract[
                    'job_name'
                ] +
                extension,
            )
            require(
                not os.path.exists(
                    path
                ),
                'TARGET_JOB_FILE_ALREADY_EXISTS:%s' %
                path,
            )

        source_model_audit(
            mdb.models[
                contract[
                    'source_model'
                ]
            ],
            contract,
        )

    os.chdir(
        WORK_DIR
    )

    print(
        'PREFLIGHT='
        'SOURCE_CAE:PASS|SELECTED_CASES:3|'
        'BH005:PASS|BH032:PASS|BH100:PASS|'
        'SHORT_TIME:%g|SHORT_U3:%g|'
        'RATE:%g|ORIGINAL_RATE_MATCH:YES|'
        'CPUS:20|DOMAINS:20|DOMAIN:PASS|PASS:YES' % (
            SHORT_TIME,
            SHORT_DISPLACEMENT_U3,
            TARGET_RATE,
        )
    )


def save_target_copy():
    set_context(
        'SAVE_TARGET_CAE_COPY',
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
    require(
        norm_path(
            mdb.pathName
        ) == norm_path(
            TARGET_CAE
        ),
        'ACTIVE_MDB_NOT_TARGET_CAE:%s' %
        mdb.pathName,
    )

    print(
        'TARGET_CAE_COPY='
        'SOURCE:%s|TARGET:%s|SIZE:%d|PASS:YES' % (
            SOURCE_CAE,
            TARGET_CAE,
            os.path.getsize(
                TARGET_CAE
            ),
        )
    )


def create_core_end_sets(
        model,
        case_id):

    set_context(
        'CREATE_CORE_END_SETS',
        case_id,
    )

    assembly = model.rootAssembly
    core = assembly.instances[
        CORE_INSTANCE
    ]
    nodes = core.nodes

    require(
        len(
            nodes
        ) > 0,
        'CORE_INSTANCE_HAS_NO_NODES:%s' %
        case_id,
    )

    z_values = tuple(
        float(
            node.coordinates[
                2
            ]
        )
        for node in nodes
    )
    minimum_z = min(
        z_values
    )
    maximum_z = max(
        z_values
    )

    load_nodes = nodes.getByBoundingBox(
        zMin=minimum_z -
        CORE_END_TOLERANCE,
        zMax=minimum_z +
        CORE_END_TOLERANCE,
    )
    fix_nodes = nodes.getByBoundingBox(
        zMin=maximum_z -
        CORE_END_TOLERANCE,
        zMax=maximum_z +
        CORE_END_TOLERANCE,
    )

    require(
        len(
            load_nodes
        ) > 0,
        'CORE_LOAD_END_NODE_SET_EMPTY:%s' %
        case_id,
    )
    require(
        len(
            fix_nodes
        ) > 0,
        'CORE_FIX_END_NODE_SET_EMPTY:%s' %
        case_id,
    )
    require(
        CORE_LOAD_SET not in repo_keys(
            assembly.sets
        ),
        'CORE_LOAD_SET_ALREADY_EXISTS:%s' %
        case_id,
    )
    require(
        CORE_FIX_SET not in repo_keys(
            assembly.sets
        ),
        'CORE_FIX_SET_ALREADY_EXISTS:%s' %
        case_id,
    )

    assembly.Set(
        name=CORE_LOAD_SET,
        nodes=load_nodes,
    )
    assembly.Set(
        name=CORE_FIX_SET,
        nodes=fix_nodes,
    )

    print(
        'CORE_END_SET_CREATE='
        'CASE:%s|LOAD_Z:%0.16g|FIX_Z:%0.16g|'
        'LOAD_NODES:%d|FIX_NODES:%d|PASS:YES' % (
            case_id,
            minimum_z,
            maximum_z,
            len(
                load_nodes
            ),
            len(
                fix_nodes
            ),
        )
    )


def configure_short_model(
        contract):

    set_context(
        'CONFIGURE_SHORT_MODEL',
        contract[
            'target_model'
        ],
    )

    source_model = mdb.models[
        contract[
            'source_model'
        ]
    ]

    mdb.Model(
        name=contract[
            'target_model'
        ],
        objectToCopy=source_model,
    )

    model = mdb.models[
        contract[
            'target_model'
        ]
    ]

    create_core_end_sets(
        model,
        contract[
            'case_id'
        ],
    )

    model.steps[
        STEP_NAME
    ].setValues(
        timePeriod=SHORT_TIME,
        improvedDtMethod=ON,
    )

    model.amplitudes[
        AMPLITUDE_NAME
    ].setValues(
        data=(
            (
                0.0,
                0.0,
            ),
            (
                SHORT_TIME,
                1.0,
            ),
        ),
    )

    model.boundaryConditions[
        LOAD_BC_NAME
    ].setValuesInStep(
        stepName=STEP_NAME,
        u3=SHORT_DISPLACEMENT_U3,
        amplitude=AMPLITUDE_NAME,
    )

    for name in list(
            model.historyOutputRequests.keys()):
        del model.historyOutputRequests[
            name
        ]

    model.HistoryOutputRequest(
        name='H_ENERGY_SV_R46',
        createStepName=STEP_NAME,
        variables=ENERGY_VARIABLES,
        region=MODEL,
        timeInterval=0.002,
    )

    require(
        len(
            model.historyOutputRequests
        ) == 1,
        'SHORT_HISTORY_OUTPUT_COUNT_NOT_1:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        'H_ENERGY_SV_R46' in
        repo_keys(
            model.historyOutputRequests
        ),
        'SHORT_ENERGY_OUTPUT_NOT_FOUND:%s' %
        contract[
            'case_id'
        ],
    )

    assembly = model.rootAssembly

    require(
        len(
            assembly.sets[
                LOAD_NODE_SET
            ].nodes
        ) == contract[
            'expected_gs_nodes'
        ],
        'TARGET_LOAD_NODE_COUNT_CHANGED:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            assembly.sets[
                FIX_NODE_SET
            ].nodes
        ) == contract[
            'expected_gs_nodes'
        ],
        'TARGET_FIX_NODE_COUNT_CHANGED:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        CORE_LOAD_SET in
        repo_keys(
            assembly.sets
        ),
        'TARGET_CORE_LOAD_SET_MISSING:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        CORE_FIX_SET in
        repo_keys(
            assembly.sets
        ),
        'TARGET_CORE_FIX_SET_MISSING:%s' %
        contract[
            'case_id'
        ],
    )

    print(
        'SHORT_MODEL_CONFIG='
        'CASE:%s|SOURCE:%s|TARGET:%s|'
        'STEP_TIME:%g|LOAD_U3:%g|RATE:%g|'
        'AMPLITUDE:SMOOTH_STEP_RETIMED|'
        'FIELD_OUTPUTS:3|ENERGY_DT:0.002|'
        'MODEL_COPY:YES|PASS:YES' % (
            contract[
                'case_id'
            ],
            contract[
                'source_model'
            ],
            contract[
                'target_model'
            ],
            SHORT_TIME,
            SHORT_DISPLACEMENT_U3,
            TARGET_RATE,
        )
    )


def create_short_job(
        contract):

    set_context(
        'CREATE_SHORT_JOB',
        contract[
            'job_name'
        ],
    )

    mdb.Job(
        name=contract[
            'job_name'
        ],
        model=contract[
            'target_model'
        ],
        description=(
            'REV46 selected B/H short load-path verification '
            '20 CPU CAE model job'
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
        contract[
            'job_name'
        ]
    ]

    require(
        int(
            job.numCpus
        ) == NUM_CPUS,
        'SHORT_JOB_CPU_COUNT_MISMATCH:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        int(
            job.numDomains
        ) == NUM_DOMAINS,
        'SHORT_JOB_DOMAIN_COUNT_MISMATCH:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        job.parallelizationMethodExplicit == DOMAIN,
        'SHORT_JOB_PARALLELIZATION_NOT_DOMAIN:%s' %
        contract[
            'case_id'
        ],
    )

    print(
        'SHORT_MODEL_JOB_CREATE='
        'CASE:%s|JOB:%s|MODEL:%s|'
        'CPUS:20|DOMAINS:20|DOMAIN:YES|'
        'JOB_FROM_INPUT_FILE:NO|PASS:YES' % (
            contract[
                'case_id'
            ],
            contract[
                'job_name'
            ],
            contract[
                'target_model'
            ],
        )
    )


def resolve_key(
        repository,
        requested,
        label):

    keys = repo_keys(
        repository
    )

    if requested in keys:
        return requested

    requested_upper = requested.upper()
    matches = tuple(
        key
        for key in keys
        if key.upper() == requested_upper
    )

    require(
        len(
            matches
        ) == 1,
        (
            'ODB_KEY_RESOLUTION_FAILED:'
            'LABEL=%s|REQUESTED=%s|MATCHES=%s' % (
                label,
                requested,
                as_text(
                    matches
                ),
            )
        ),
    )

    return matches[
        0
    ]


def vector_component_stats(
        field,
        region,
        component_index):

    subset = field.getSubset(
        region=region
    )
    values = subset.values

    require(
        len(
            values
        ) > 0,
        (
            'FIELD_SUBSET_EMPTY:'
            'FIELD=%s|COMPONENT=%d' % (
                field.name,
                component_index,
            )
        ),
    )

    total = 0.0
    minimum = None
    maximum = None

    for value in values:
        data = value.data

        require(
            len(
                data
            ) > component_index,
            (
                'FIELD_COMPONENT_NOT_AVAILABLE:'
                'FIELD=%s|DATA=%s' % (
                    field.name,
                    as_text(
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
                scalar < minimum):
            minimum = scalar

        if (
                maximum is None or
                scalar > maximum):
            maximum = scalar

    return {
        'count': len(
            values
        ),
        'sum': total,
        'mean': total /
        float(
            len(
                values
            )
        ),
        'min': minimum,
        'max': maximum,
    }


def whole_field_component_sum(
        field,
        component_index):

    total = 0.0
    count = 0

    for value in field.values:
        data = value.data

        if len(
                data
        ) <= component_index:
            continue

        total += float(
            data[
                component_index
            ]
        )
        count += 1

    require(
        count > 0,
        'WHOLE_FIELD_COMPONENT_COUNT_ZERO:%s' %
        field.name,
    )

    return total


def history_final_value(
        step,
        variable_name):

    candidates = []

    for region_key in repo_keys(
            step.historyRegions):
        region = step.historyRegions[
            region_key
        ]

        if variable_name not in repo_keys(
                    region.historyOutputs
                ):
            continue

        data = region.historyOutputs[
            variable_name
        ].data

        if len(
                data
        ) == 0:
            continue

        candidates.append(
            (
                len(
                    data
                ),
                region_key,
                float(
                    data[
                        -1
                    ][
                        0
                    ]
                ),
                float(
                    data[
                        -1
                    ][
                        1
                    ]
                ),
            )
        )

    require(
        len(
            candidates
        ) > 0,
        'HISTORY_VARIABLE_NOT_FOUND:%s' %
        variable_name,
    )

    candidates.sort()
    selected = candidates[
        -1
    ]

    return {
        'region': selected[
            1
        ],
        'time': selected[
            2
        ],
        'value': selected[
            3
        ],
        'count': selected[
            0
        ],
    }


def pin_support_rf3_sum(
        odb,
        rf_field):

    total = 0.0
    set_count = 0
    node_count = 0

    for set_name in repo_keys(
            odb.rootAssembly.nodeSets):
        if not set_name.upper().startswith(
                'RP_PIN_'):
            continue

        stats = vector_component_stats(
            rf_field,
            odb.rootAssembly.nodeSets[
                set_name
            ],
            2,
        )
        total += stats[
            'sum'
        ]
        set_count += 1
        node_count += stats[
            'count'
        ]

    return {
        'sum': total,
        'set_count': set_count,
        'node_count': node_count,
    }


def write_case_report(
        contract,
        result):

    report_path = os.path.join(
        WORK_DIR,
        contract[
            'job_name'
        ] +
        '_report.txt',
    )

    require(
        not os.path.exists(
            report_path
        ),
        'CASE_REPORT_ALREADY_EXISTS:%s' %
        report_path,
    )

    handle = open(
        report_path,
        'w',
    )

    try:
        for key in (
                'case_id',
                'ratio',
                'width',
                'support_mode',
                'source_model',
                'target_model',
                'job_name'):
            handle.write(
                '%s=%s\n' % (
                    key.upper(),
                    as_text(
                        contract[
                            key
                        ]
                    ),
                )
            )

        for key in sorted(
                result.keys()):
            handle.write(
                '%s=%s\n' % (
                    key.upper(),
                    as_text(
                        result[
                            key
                        ]
                    ),
                )
            )
    finally:
        handle.close()

    print(
        'SHORT_CASE_REPORT='
        'CASE:%s|PATH:%s|PASS:YES' % (
            contract[
                'case_id'
            ],
            report_path,
        )
    )

    return report_path


def postprocess_short_odb(
        contract):

    set_context(
        'POSTPROCESS_SHORT_ODB',
        contract[
            'job_name'
        ],
    )

    odb_path = os.path.join(
        WORK_DIR,
        contract[
            'job_name'
        ] +
        '.odb',
    )

    require(
        os.path.isfile(
            odb_path
        ),
        'SHORT_ODB_NOT_FOUND:%s' %
        odb_path,
    )

    odb = openOdb(
        path=odb_path,
        readOnly=True,
    )

    try:
        step_key = resolve_key(
            odb.steps,
            STEP_NAME,
            'STEP',
        )
        step = odb.steps[
            step_key
        ]

        require(
            len(
                step.frames
            ) > 1,
            'SHORT_ODB_FRAME_COUNT_NOT_GREATER_THAN_1:%s' %
            contract[
                'case_id'
            ],
        )

        frame = step.frames[
            -1
        ]
        final_time = float(
            frame.frameValue
        )

        require(
            'U' in
            repo_keys(
                frame.fieldOutputs
            ),
            'U_FIELD_NOT_FOUND:%s' %
            contract[
                'case_id'
            ],
        )
        require(
            'RF' in
            repo_keys(
                frame.fieldOutputs
            ),
            'RF_FIELD_NOT_FOUND:%s' %
            contract[
                'case_id'
            ],
        )

        u_field = frame.fieldOutputs[
            'U'
        ]
        rf_field = frame.fieldOutputs[
            'RF'
        ]

        load_set_key = resolve_key(
            odb.rootAssembly.nodeSets,
            LOAD_NODE_SET,
            'LOAD_NODE_SET',
        )
        fix_set_key = resolve_key(
            odb.rootAssembly.nodeSets,
            FIX_NODE_SET,
            'FIX_NODE_SET',
        )
        core_load_key = resolve_key(
            odb.rootAssembly.nodeSets,
            CORE_LOAD_SET,
            'CORE_LOAD_SET',
        )
        core_fix_key = resolve_key(
            odb.rootAssembly.nodeSets,
            CORE_FIX_SET,
            'CORE_FIX_SET',
        )

        load_u3 = vector_component_stats(
            u_field,
            odb.rootAssembly.nodeSets[
                load_set_key
            ],
            2,
        )
        fix_u3 = vector_component_stats(
            u_field,
            odb.rootAssembly.nodeSets[
                fix_set_key
            ],
            2,
        )
        core_load_u3 = vector_component_stats(
            u_field,
            odb.rootAssembly.nodeSets[
                core_load_key
            ],
            2,
        )
        core_fix_u3 = vector_component_stats(
            u_field,
            odb.rootAssembly.nodeSets[
                core_fix_key
            ],
            2,
        )
        load_rf3 = vector_component_stats(
            rf_field,
            odb.rootAssembly.nodeSets[
                load_set_key
            ],
            2,
        )
        fix_rf3 = vector_component_stats(
            rf_field,
            odb.rootAssembly.nodeSets[
                fix_set_key
            ],
            2,
        )

        support_rf3 = pin_support_rf3_sum(
            odb,
            rf_field,
        )
        total_rf3 = whole_field_component_sum(
            rf_field,
            2,
        )

        allke = history_final_value(
            step,
            'ALLKE',
        )
        allie = history_final_value(
            step,
            'ALLIE',
        )

        core_shortening = (
            core_load_u3[
                'mean'
            ] -
            core_fix_u3[
                'mean'
            ]
        )
        core_transfer_ratio = (
            core_shortening /
            SHORT_DISPLACEMENT_U3
        )

        load_target_error = abs(
            load_u3[
                'mean'
            ] -
            SHORT_DISPLACEMENT_U3
        )
        fix_zero_error = abs(
            fix_u3[
                'mean'
            ]
        )

        reaction_scale = max(
            abs(
                load_rf3[
                    'sum'
                ]
            ),
            abs(
                fix_rf3[
                    'sum'
                ]
            ),
            1.0,
        )
        final_balance_ratio = (
            abs(
                total_rf3
            ) /
            reaction_scale
        )
        final_ke_ie_ratio = (
            abs(
                allke[
                    'value'
                ]
            ) /
            max(
                abs(
                    allie[
                        'value'
                    ]
                ),
                1.0e-12,
            )
        )

        time_pass = (
            abs(
                final_time -
                SHORT_TIME
            ) <= 1.0e-6
        )
        load_target_pass = (
            load_target_error <= DISPLACEMENT_TOLERANCE
        )
        fix_zero_pass = (
            fix_zero_error <= FIX_DISPLACEMENT_TOLERANCE
        )
        core_transfer_pass = (
            core_transfer_ratio >= MINIMUM_CORE_TRANSFER_RATIO
        )
        load_reaction_pass = (
            abs(
                load_rf3[
                    'sum'
                ]
            ) >= MINIMUM_REACTION_ABS
        )
        fix_reaction_pass = (
            abs(
                fix_rf3[
                    'sum'
                ]
            ) >= MINIMUM_REACTION_ABS
        )
        balance_pass = (
            final_balance_ratio <= MAXIMUM_FINAL_BALANCE_RATIO
        )
        energy_pass = (
            final_ke_ie_ratio <= MAXIMUM_FINAL_KE_IE_RATIO
        )

        load_path_pass = (
            time_pass and
            load_target_pass and
            fix_zero_pass and
            core_transfer_pass and
            load_reaction_pass and
            fix_reaction_pass
        )
        quasistatic_quality_pass = (
            balance_pass and
            energy_pass
        )
        case_pass = (
            load_path_pass and
            quasistatic_quality_pass
        )

        result = {
            'odb_path': odb_path,
            'odb_size': os.path.getsize(
                odb_path
            ),
            'frame_count': len(
                step.frames
            ),
            'final_time': final_time,
            'load_u3_count': load_u3[
                'count'
            ],
            'load_u3_mean': load_u3[
                'mean'
            ],
            'load_u3_min': load_u3[
                'min'
            ],
            'load_u3_max': load_u3[
                'max'
            ],
            'fix_u3_mean': fix_u3[
                'mean'
            ],
            'core_load_u3_mean': core_load_u3[
                'mean'
            ],
            'core_fix_u3_mean': core_fix_u3[
                'mean'
            ],
            'core_shortening': core_shortening,
            'core_transfer_ratio': core_transfer_ratio,
            'load_rf3_sum': load_rf3[
                'sum'
            ],
            'fix_rf3_sum': fix_rf3[
                'sum'
            ],
            'pin_support_rf3_sum': support_rf3[
                'sum'
            ],
            'pin_support_set_count': support_rf3[
                'set_count'
            ],
            'total_rf3_sum': total_rf3,
            'final_balance_ratio': final_balance_ratio,
            'final_allke': allke[
                'value'
            ],
            'final_allie': allie[
                'value'
            ],
            'final_ke_ie_ratio': final_ke_ie_ratio,
            'time_pass': time_pass,
            'load_target_pass': load_target_pass,
            'fix_zero_pass': fix_zero_pass,
            'core_transfer_pass': core_transfer_pass,
            'load_reaction_pass': load_reaction_pass,
            'fix_reaction_pass': fix_reaction_pass,
            'balance_pass': balance_pass,
            'energy_pass': energy_pass,
            'load_path_pass': load_path_pass,
            'quasistatic_quality_pass': quasistatic_quality_pass,
            'case_pass': case_pass,
        }

        print(
            'SHORT_LOAD_PATH_RESULT='
            'CASE:%s|FINAL_TIME:%0.16g|'
            'LOAD_U3:%0.16g|FIX_U3:%0.16g|'
            'CORE_LOAD_U3:%0.16g|CORE_FIX_U3:%0.16g|'
            'CORE_TRANSFER_RATIO:%0.16g|'
            'LOAD_RF3:%0.16g|FIX_RF3:%0.16g|'
            'PIN_RF3:%0.16g|TOTAL_RF3:%0.16g|'
            'BALANCE_RATIO:%0.16g|'
            'ALLKE:%0.16g|ALLIE:%0.16g|'
            'KE_IE:%0.16g|'
            'LOAD_PATH_PASS:%s|QUALITY_PASS:%s|'
            'CASE_PASS:%s' % (
                contract[
                    'case_id'
                ],
                final_time,
                load_u3[
                    'mean'
                ],
                fix_u3[
                    'mean'
                ],
                core_load_u3[
                    'mean'
                ],
                core_fix_u3[
                    'mean'
                ],
                core_transfer_ratio,
                load_rf3[
                    'sum'
                ],
                fix_rf3[
                    'sum'
                ],
                support_rf3[
                    'sum'
                ],
                total_rf3,
                final_balance_ratio,
                allke[
                    'value'
                ],
                allie[
                    'value'
                ],
                final_ke_ie_ratio,
                (
                    'YES'
                    if load_path_pass
                    else 'NO'
                ),
                (
                    'YES'
                    if quasistatic_quality_pass
                    else 'NO'
                ),
                (
                    'YES'
                    if case_pass
                    else 'NO'
                ),
            )
        )

        return result

    finally:
        odb.close()


def run_short_case(
        contract):

    set_context(
        'RUN_SHORT_CASE',
        contract[
            'job_name'
        ],
    )

    job = mdb.jobs[
        contract[
            'job_name'
        ]
    ]

    require(
        int(
            job.numCpus
        ) >= MINIMUM_CPUS,
        'PRE_SUBMIT_CPU_GATE_FAILED:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        int(
            job.numDomains
        ) >= MINIMUM_CPUS,
        'PRE_SUBMIT_DOMAIN_GATE_FAILED:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        job.parallelizationMethodExplicit == DOMAIN,
        'PRE_SUBMIT_DOMAIN_METHOD_FAILED:%s' %
        contract[
            'case_id'
        ],
    )

    job.submit(
        consistencyChecking=ON
    )

    print(
        'SHORT_SOLVE_SUBMIT='
        'CASE:%s|JOB:%s|MODEL_JOB:YES|'
        'CPUS:20|DOMAINS:20|DOMAIN:YES|'
        'TIME:%g|U3:%g|FORMAL_5S:NO' % (
            contract[
                'case_id'
            ],
            contract[
                'job_name'
            ],
            SHORT_TIME,
            SHORT_DISPLACEMENT_U3,
        )
    )

    job.waitForCompletion()
    status = as_text(
        job.status
    ).upper()

    require(
        status == 'COMPLETED',
        (
            'SHORT_SOLVE_STATUS_NOT_COMPLETED:'
            'CASE=%s|STATUS=%s' % (
                contract[
                    'case_id'
                ],
                status,
            )
        ),
    )

    result = postprocess_short_odb(
        contract
    )
    result[
        'job_status'
    ] = status
    result[
        'case_id'
    ] = contract[
        'case_id'
    ]
    result[
        'ratio'
    ] = contract[
        'ratio'
    ]
    result[
        'width'
    ] = contract[
        'width'
    ]
    result[
        'support_mode'
    ] = contract[
        'support_mode'
    ]
    result[
        'source_model'
    ] = contract[
        'source_model'
    ]
    result[
        'target_model'
    ] = contract[
        'target_model'
    ]
    result[
        'job_name'
    ] = contract[
        'job_name'
    ]

    report_path = write_case_report(
        contract,
        result,
    )
    result[
        'report_path'
    ] = report_path

    CASE_RESULTS.append(
        result
    )

    print(
        'SHORT_CASE_COMPLETE='
        'CASE:%s|STATUS:COMPLETED|'
        'LOAD_PATH_PASS:%s|QUALITY_PASS:%s|'
        'CASE_PASS:%s|PASS:YES' % (
            contract[
                'case_id'
            ],
            (
                'YES'
                if result[
                    'load_path_pass'
                ]
                else 'NO'
            ),
            (
                'YES'
                if result[
                    'quasistatic_quality_pass'
                ]
                else 'NO'
            ),
            (
                'YES'
                if result[
                    'case_pass'
                ]
                else 'NO'
            ),
        )
    )


def write_summary():
    set_context(
        'WRITE_SUMMARY',
        SUMMARY_TXT,
    )

    require(
        len(
            CASE_RESULTS
        ) == len(
            CASE_CONTRACTS
        ),
        (
            'CASE_RESULT_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                len(
                    CASE_CONTRACTS
                ),
                len(
                    CASE_RESULTS
                ),
            )
        ),
    )

    field_names = (
        'case_id',
        'ratio',
        'width',
        'support_mode',
        'job_status',
        'final_time',
        'load_u3_mean',
        'fix_u3_mean',
        'core_load_u3_mean',
        'core_fix_u3_mean',
        'core_transfer_ratio',
        'load_rf3_sum',
        'fix_rf3_sum',
        'pin_support_rf3_sum',
        'total_rf3_sum',
        'final_balance_ratio',
        'final_allke',
        'final_allie',
        'final_ke_ie_ratio',
        'load_path_pass',
        'quasistatic_quality_pass',
        'case_pass',
        'odb_path',
        'report_path',
    )

    handle = open(
        SUMMARY_CSV,
        'wb',
    )

    try:
        writer = csv.DictWriter(
            handle,
            fieldnames=field_names,
            extrasaction='ignore',
        )
        writer.writeheader()

        for result in CASE_RESULTS:
            writer.writerow(
                result
            )
    finally:
        handle.close()

    all_load_path_pass = all(
        result[
            'load_path_pass'
        ]
        for result in CASE_RESULTS
    )
    all_quality_pass = all(
        result[
            'quasistatic_quality_pass'
        ]
        for result in CASE_RESULTS
    )
    all_case_pass = all(
        result[
            'case_pass'
        ]
        for result in CASE_RESULTS
    )

    handle = open(
        SUMMARY_TXT,
        'w',
    )

    try:
        handle.write(
            'UCFT_B_OVER_H_SHORTVERIFY_R46_SUMMARY\n'
        )
        handle.write(
            'TARGET_CAE=%s\n' %
            TARGET_CAE
        )
        handle.write(
            'CASE_COUNT=%d\n' %
            len(
                CASE_RESULTS
            )
        )
        handle.write(
            'SHORT_TIME=%g\n' %
            SHORT_TIME
        )
        handle.write(
            'SHORT_DISPLACEMENT_U3=%g\n' %
            SHORT_DISPLACEMENT_U3
        )
        handle.write(
            'LOADING_RATE=%g\n' %
            TARGET_RATE
        )
        handle.write(
            'ALL_LOAD_PATH_PASS=%s\n' % (
                'YES'
                if all_load_path_pass
                else 'NO'
            )
        )
        handle.write(
            'ALL_QUASISTATIC_QUALITY_PASS=%s\n' % (
                'YES'
                if all_quality_pass
                else 'NO'
            )
        )
        handle.write(
            'ALL_CASE_PASS=%s\n' % (
                'YES'
                if all_case_pass
                else 'NO'
            )
        )
        handle.write(
            'FORMAL_5S_SOLVE_SUBMITTED=NO\n'
        )
        handle.write(
            '\n'
        )

        for result in CASE_RESULTS:
            handle.write(
                'CASE=%s|B_OVER_H=%g|WIDTH=%g|'
                'SUPPORT_MODE=%s|'
                'LOAD_U3=%0.16g|FIX_U3=%0.16g|'
                'CORE_TRANSFER_RATIO=%0.16g|'
                'LOAD_RF3=%0.16g|FIX_RF3=%0.16g|'
                'BALANCE_RATIO=%0.16g|'
                'KE_IE=%0.16g|'
                'LOAD_PATH_PASS=%s|QUALITY_PASS=%s|'
                'CASE_PASS=%s\n' % (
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
                        'load_u3_mean'
                    ],
                    result[
                        'fix_u3_mean'
                    ],
                    result[
                        'core_transfer_ratio'
                    ],
                    result[
                        'load_rf3_sum'
                    ],
                    result[
                        'fix_rf3_sum'
                    ],
                    result[
                        'final_balance_ratio'
                    ],
                    result[
                        'final_ke_ie_ratio'
                    ],
                    (
                        'YES'
                        if result[
                            'load_path_pass'
                        ]
                        else 'NO'
                    ),
                    (
                        'YES'
                        if result[
                            'quasistatic_quality_pass'
                        ]
                        else 'NO'
                    ),
                    (
                        'YES'
                        if result[
                            'case_pass'
                        ]
                        else 'NO'
                    ),
                )
            )

        handle.write(
            '\n'
        )

        if all_case_pass:
            handle.write(
                'NEXT_STEP=REVIEW_REACTION_SCALING_AND_'
                'AUTHORIZE_SELECTED_OR_FULL_5S_SOLVES\n'
            )
        elif all_load_path_pass:
            handle.write(
                'NEXT_STEP=LOAD_PATH_CONFIRMED_BUT_'
                'ADJUST_SHORT_TIME_FOR_QUASISTATIC_QUALITY\n'
            )
        else:
            handle.write(
                'NEXT_STEP=REPAIR_ONLY_FAILED_LOAD_PATH_CASES\n'
            )
    finally:
        handle.close()

    handle = open(
        EVIDENCE_PATH,
        'w',
    )

    try:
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
            'TARGET_CAE_SHA256=%s\n' %
            sha256_file(
                TARGET_CAE
            )
        )
        handle.write(
            'SUMMARY_CSV=%s|SIZE=%d|SHA256=%s\n' % (
                SUMMARY_CSV,
                os.path.getsize(
                    SUMMARY_CSV
                ),
                sha256_file(
                    SUMMARY_CSV
                ),
            )
        )
        handle.write(
            'SUMMARY_TXT=%s|SIZE=%d|SHA256=%s\n' % (
                SUMMARY_TXT,
                os.path.getsize(
                    SUMMARY_TXT
                ),
                sha256_file(
                    SUMMARY_TXT
                ),
            )
        )

        for result in CASE_RESULTS:
            for path in (
                    result[
                        'odb_path'
                    ],
                    result[
                        'report_path'
                    ]):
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
        'SHORT_VERIFY_SUMMARY='
        'CASES:3|ALL_LOAD_PATH_PASS:%s|'
        'ALL_QUALITY_PASS:%s|ALL_CASE_PASS:%s|'
        'FORMAL_5S_SOLVE:NO|PASS:YES' % (
            (
                'YES'
                if all_load_path_pass
                else 'NO'
            ),
            (
                'YES'
                if all_quality_pass
                else 'NO'
            ),
            (
                'YES'
                if all_case_pass
                else 'NO'
            ),
        )
    )
    print(
        'SUMMARY_CSV=%s' %
        SUMMARY_CSV
    )
    print(
        'SUMMARY_TXT=%s' %
        SUMMARY_TXT
    )
    print(
        'EVIDENCE_PATH=%s' %
        EVIDENCE_PATH
    )

    return {
        'all_load_path_pass': all_load_path_pass,
        'all_quality_pass': all_quality_pass,
        'all_case_pass': all_case_pass,
    }


def header():
    print(
        'UCFT_B_OVER_H_SELECTED_SHORT_LOAD_PATH_'
        'VERIFICATION_20CPU_REV46_BEGIN'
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
        'TARGET_CAE=%s' %
        TARGET_CAE
    )
    print(
        'SELECTED_CASES=BH_005,BH_032,BH_100'
    )
    print(
        'SHORT_TIME=%g' %
        SHORT_TIME
    )
    print(
        'SHORT_DISPLACEMENT_U3=%g' %
        SHORT_DISPLACEMENT_U3
    )
    print(
        'ORIGINAL_LOADING_RATE=%g' % (
            ORIGINAL_DISPLACEMENT_U3 /
            ORIGINAL_TIME
        )
    )
    print(
        'SHORT_LOADING_RATE=%g' %
        TARGET_RATE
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
        'SHORT_SOLVE_AUTHORIZED=YES'
    )
    print(
        'FORMAL_5S_SOLVE_AUTHORIZED=NO'
    )
    print(
        'SERIAL_FALLBACK_AUTHORIZED=NO'
    )
    print(
        'WARNING_ZEROING_REQUIRED=NO'
    )


def main():
    header()
    passed = False
    summary = None

    try:
        source_guard()
        preflight()
        save_target_copy()

        for contract in CASE_CONTRACTS:
            configure_short_model(
                contract
            )
            create_short_job(
                contract
            )

        mdb.save()

        for contract in CASE_CONTRACTS:
            run_short_case(
                contract
            )
            mdb.save()

        summary = write_summary()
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
            'UCFT_B_OVER_H_SHORTVERIFY_R46=PASS'
        )
        print(
            'TARGET_CAE=%s' %
            TARGET_CAE
        )
        print(
            'COMPLETED_CASE_COUNT=%d' %
            len(
                CASE_RESULTS
            )
        )
        print(
            'ALL_LOAD_PATH_PASS=%s' % (
                'YES'
                if summary[
                    'all_load_path_pass'
                ]
                else 'NO'
            )
        )
        print(
            'ALL_QUASISTATIC_QUALITY_PASS=%s' % (
                'YES'
                if summary[
                    'all_quality_pass'
                ]
                else 'NO'
            )
        )
        print(
            'ALL_CASE_PASS=%s' % (
                'YES'
                if summary[
                    'all_case_pass'
                ]
                else 'NO'
            )
        )

        if summary[
                'all_case_pass']:
            print(
                'NEXT_STEP=REVIEW_REACTION_SCALING_AND_'
                'AUTHORIZE_SELECTED_OR_FULL_5S_SOLVES'
            )
        elif summary[
                'all_load_path_pass']:
            print(
                'NEXT_STEP=LOAD_PATH_CONFIRMED_BUT_'
                'ADJUST_SHORT_TIME_FOR_QUASISTATIC_QUALITY'
            )
        else:
            print(
                'NEXT_STEP=REPAIR_ONLY_FAILED_LOAD_PATH_CASES'
            )
    else:
        print(
            'UCFT_B_OVER_H_SHORTVERIFY_R46=FAILED_SAFE'
        )
        print(
            'COMPLETED_CASE_COUNT=%d' %
            len(
                CASE_RESULTS
            )
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_FAILED_STAGE'
        )

    print(
        'FORMAL_5S_SOLVE_SUBMITTED=NO'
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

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
    'UCFT_BH005_BH032_BH100_RP_ALL6_ORIGINAL_SMOOTHSTEP_'
    'TRUNCATED_20CPU_REV50.py'
)
SCRIPT_REVISION = 50
SCRIPT_BUILD_MARKER = (
    'UCFT_REV49R1_ALL6_RP_COUPLED_SELECTED_CASES_'
    'ORIGINAL_5S_SMOOTHSTEP_TRUNCATED_AT_0P1S_'
    '20CPU_LOAD_PATH_VERIFICATION'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'

SOURCE_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_AR2_BASIC_RP_ALL6_R49R1.cae',
)
TARGET_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_AR2_BASIC_RP_ALL6_TRUNCVERIFY_R50.cae',
)

STEP_NAME = 'Step-1'
AMPLITUDE_NAME = 'AMP_LOAD_U3'
LOAD_BC_NAME = 'BC_RP_LOAD_U3_R49R1'

LOAD_GS_SET = 'SET_GS_LOAD_MIDLINE_R49R1'
FIX_GS_SET = 'SET_GS_FIX_MIDLINE_R49R1'
LOAD_RP_SET = 'RP_LOAD_GS_R49R1'
FIX_RP_SET = 'RP_FIX_GS_R49R1'

CORE_INSTANCE = 'C-C-1'
CORE_LOAD_SET = 'SET_CORE_LOAD_END_R50'
CORE_FIX_SET = 'SET_CORE_FIX_END_R50'

SHORT_TIME = 0.1
ORIGINAL_TIME = 5.0
ORIGINAL_DISPLACEMENT_U3 = 15.0

# The original Smooth Step amplitude is preserved:
# data=((0, 0), (5, 1)). The analysis step is only truncated at
# 0.1 s. Therefore the expected displacement is the original
# fifth-order Smooth Step value at t=0.1 s, not 0.3 mm.
SMOOTHSTEP_FRACTION = (
    SHORT_TIME /
    ORIGINAL_TIME
)
EXPECTED_AMPLITUDE_AT_SHORT_TIME = (
    SMOOTHSTEP_FRACTION ** 3 *
    (
        10.0 -
        15.0 *
        SMOOTHSTEP_FRACTION +
        6.0 *
        SMOOTHSTEP_FRACTION ** 2
    )
)
EXPECTED_SHORT_DISPLACEMENT_U3 = (
    ORIGINAL_DISPLACEMENT_U3 *
    EXPECTED_AMPLITUDE_AT_SHORT_TIME
)
ORIGINAL_AVERAGE_LOADING_RATE = (
    ORIGINAL_DISPLACEMENT_U3 /
    ORIGINAL_TIME
)

NUM_CPUS = 20
NUM_DOMAINS = 20
MINIMUM_CPUS = 20

FIELD_INTERVALS = 20
HISTORY_TIME_INTERVAL = 0.002

CORE_END_TOLERANCE = 1.0e-6
FINAL_TIME_TOLERANCE = 1.0e-6
RP_DISPLACEMENT_TOLERANCE = 5.0e-6
GS_RP_FOLLOW_TOLERANCE = 5.0e-6
FIX_DISPLACEMENT_TOLERANCE = 1.0e-6
MINIMUM_CORE_TRANSFER_RATIO = 0.50
MINIMUM_REACTION_ABS = 1000.0
MAXIMUM_FINAL_REACTION_BALANCE_RATIO = 0.25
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
        'length': 500.0,
        'source_model': 'UCFT_BH_005_AR2_EDGE_RP_ALL6_R49R1',
        'target_model': 'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_R50',
        'job_name': 'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_R50',
        'expected_gs_nodes': 41,
    },
    {
        'case_id': 'BH_032',
        'ratio': 32.0,
        'width': 1600.0,
        'length': 3200.0,
        'source_model': 'UCFT_BH_032_AR2_EDGE_RP_ALL6_R49R1',
        'target_model': 'UCFT_BH_032_AR2_EDGE_RP_ALL6_TRUNC_R50',
        'job_name': 'UCFT_BH_032_AR2_EDGE_RP_ALL6_TRUNC_R50',
        'expected_gs_nodes': 257,
    },
    {
        'case_id': 'BH_100',
        'ratio': 100.0,
        'width': 5000.0,
        'length': 10000.0,
        'source_model': 'UCFT_BH_100_AR2_EDGE_RP_ALL6_R49R1',
        'target_model': 'UCFT_BH_100_AR2_EDGE_RP_ALL6_TRUNC_R50',
        'job_name': 'UCFT_BH_100_AR2_EDGE_RP_ALL6_TRUNC_R50',
        'expected_gs_nodes': 801,
    },
)

SUMMARY_CSV = os.path.join(
    WORK_DIR,
    'UCFT_RP_ALL6_TRUNC_SMOOTHSTEP_R50_SUMMARY.csv',
)
SUMMARY_TXT = os.path.join(
    WORK_DIR,
    'UCFT_RP_ALL6_TRUNC_SMOOTHSTEP_R50_SUMMARY.txt',
)
EVIDENCE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_RP_ALL6_TRUNC_SMOOTHSTEP_R50.evidence.sha256.txt',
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


def maximum_values(values):
    require(
        len(
            values
        ) >
        0,
        'MAXIMUM_VALUES_INPUT_EMPTY',
    )

    result = float(
        values[
            0
        ]
    )

    for index in range(
            1,
            len(
                values
            )):
        candidate = float(
            values[
                index
            ]
        )

        if candidate > result:
            result = candidate

    return result


def amplitude_data_tuple(data):
    result = []

    for index in range(
            len(
                data
            )):
        pair = data[
            index
        ]

        require(
            len(
                pair
            ) ==
            2,
            (
                'AMPLITUDE_DATA_PAIR_LENGTH_NOT_2:'
                'INDEX=%d|PAIR=%s' % (
                    index,
                    as_text(
                        pair
                    ),
                )
            ),
        )

        result.append(
            (
                float(
                    pair[
                        0
                    ]
                ),
                float(
                    pair[
                        1
                    ]
                ),
            )
        )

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

    forbidden_calls = (
        'JobFromInputFile',
        'writeInput',
    )
    forbidden_attribute = (
        'keyword' +
        'Block'
    )

    bad_calls = []
    bad_attributes = []
    generator_sum_calls = []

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
                    name == 'sum' and
                    len(
                        node.args
                    ) >= 1 and
                    isinstance(
                        node.args[
                            0
                        ],
                        ast.GeneratorExp
                    )):
                generator_sum_calls.append(
                    int(
                        getattr(
                            node,
                            'lineno',
                            -1,
                        )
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
    require(
        len(
            generator_sum_calls
        ) == 0,
        'GENERATOR_SUM_CALLS_PRESENT:%s' %
        as_text(
            generator_sum_calls
        ),
    )

    print(
        'SOURCE_GUARD='
        'AST:PASS|DIRECT_INP_EDIT:NO|'
        'JOB_FROM_INPUT_FILE_CALLS:0|'
        'WRITE_INPUT_CALLS:0|'
        'KEYWORD_ACCESS:0|'
        'GENERATOR_SUM_CALLS:0|PASS:YES'
    )


def audit_source_model(
        model,
        contract):

    assembly = model.rootAssembly

    expected_counts = {
        'parts': 3,
        'instances': 4,
        'interactions': 1,
        'constraints': 9,
        'bcs': 5,
        'reference_points': 2,
        'steps': 2,
        'loads': 0,
        'field_outputs': 3,
        'history_outputs': 3,
    }

    actual_counts = {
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
        'steps': len(
            model.steps
        ),
        'loads': len(
            model.loads
        ),
        'field_outputs': len(
            model.fieldOutputRequests
        ),
        'history_outputs': len(
            model.historyOutputRequests
        ),
    }

    for key in sorted(
            expected_counts.keys()):
        require(
            actual_counts[
                key
            ] ==
            expected_counts[
                key
            ],
            (
                'SOURCE_MODEL_COUNT_MISMATCH:'
                'CASE=%s|ITEM=%s|EXPECTED=%d|ACTUAL=%d' % (
                    contract[
                        'case_id'
                    ],
                    key,
                    expected_counts[
                        key
                    ],
                    actual_counts[
                        key
                    ],
                )
            ),
        )

    required_sets = (
        LOAD_GS_SET,
        FIX_GS_SET,
        LOAD_RP_SET,
        FIX_RP_SET,
    )

    for set_name in required_sets:
        require(
            set_name in
            repo_keys(
                assembly.sets
            ),
            (
                'SOURCE_ASSEMBLY_SET_NOT_FOUND:'
                'CASE=%s|SET=%s' % (
                    contract[
                        'case_id'
                    ],
                    set_name,
                )
            ),
        )

    require(
        len(
            assembly.sets[
                LOAD_GS_SET
            ].nodes
        ) ==
        contract[
            'expected_gs_nodes'
        ],
        (
            'SOURCE_LOAD_GS_NODE_COUNT_MISMATCH:'
            'CASE=%s|EXPECTED=%d|ACTUAL=%d' % (
                contract[
                    'case_id'
                ],
                contract[
                    'expected_gs_nodes'
                ],
                len(
                    assembly.sets[
                        LOAD_GS_SET
                    ].nodes
                ),
            )
        ),
    )
    require(
        len(
            assembly.sets[
                FIX_GS_SET
            ].nodes
        ) ==
        contract[
            'expected_gs_nodes'
        ],
        (
            'SOURCE_FIX_GS_NODE_COUNT_MISMATCH:'
            'CASE=%s|EXPECTED=%d|ACTUAL=%d' % (
                contract[
                    'case_id'
                ],
                contract[
                    'expected_gs_nodes'
                ],
                len(
                    assembly.sets[
                        FIX_GS_SET
                    ].nodes
                ),
            )
        ),
    )
    require(
        len(
            assembly.sets[
                LOAD_RP_SET
            ].referencePoints
        ) == 1,
        'SOURCE_LOAD_RP_SET_COUNT_NOT_1:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            assembly.sets[
                FIX_RP_SET
            ].referencePoints
        ) == 1,
        'SOURCE_FIX_RP_SET_COUNT_NOT_1:%s' %
        contract[
            'case_id'
        ],
    )

    for name in (
            STEP_NAME,
            AMPLITUDE_NAME):
        repository = (
            model.steps
            if name == STEP_NAME
            else model.amplitudes
        )
        require(
            name in
            repo_keys(
                repository
            ),
            (
                'SOURCE_REQUIRED_OBJECT_NOT_FOUND:'
                'CASE=%s|NAME=%s' % (
                    contract[
                        'case_id'
                    ],
                    name,
                )
            ),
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
        CORE_INSTANCE in
        repo_keys(
            assembly.instances
        ),
        'SOURCE_CORE_INSTANCE_NOT_FOUND:%s' %
        contract[
            'case_id'
        ],
    )

    print(
        'SOURCE_MODEL_AUDIT='
        'CASE:%s|MODEL:%s|'
        'PARTS:3|INSTANCES:4|INTERACTIONS:1|'
        'CONSTRAINTS:9|BCS:5|RPS:2|'
        'GS_NODE_SETS:2X%d|'
        'RP_SETS:2X1|'
        'FIELD_OUTPUTS:3|HISTORY_OUTPUTS:3|PASS:YES' % (
            contract[
                'case_id'
            ],
            contract[
                'source_model'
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
        ) ==
        norm_path(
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

    for output_path in (
            SUMMARY_CSV,
            SUMMARY_TXT,
            EVIDENCE_PATH):
        require(
            not os.path.exists(
                output_path
            ),
            'OUTPUT_ALREADY_EXISTS:%s' %
            output_path,
        )

    require(
        NUM_CPUS >=
        MINIMUM_CPUS,
        'NUM_CPUS_BELOW_20',
    )
    require(
        NUM_DOMAINS >=
        MINIMUM_CPUS,
        'NUM_DOMAINS_BELOW_20',
    )
    require(
        NUM_DOMAINS %
        NUM_CPUS == 0,
        'NUM_DOMAINS_NOT_MULTIPLE_OF_CPUS',
    )
    require(
        SHORT_TIME >
        0.0 and
        SHORT_TIME <
        ORIGINAL_TIME,
        (
            'SHORT_TIME_NOT_INSIDE_ORIGINAL_STEP:'
            'SHORT=%g|ORIGINAL=%g' % (
                SHORT_TIME,
                ORIGINAL_TIME,
            )
        ),
    )
    require(
        SMOOTHSTEP_FRACTION >
        0.0 and
        SMOOTHSTEP_FRACTION <
        1.0,
        (
            'SMOOTHSTEP_FRACTION_OUTSIDE_0_1:%g' %
            SMOOTHSTEP_FRACTION
        ),
    )
    require(
        abs(
            EXPECTED_AMPLITUDE_AT_SHORT_TIME -
            7.76192e-05
        ) <
        1.0e-12,
        (
            'EXPECTED_AMPLITUDE_ANALYTIC_MISMATCH:%0.16g' %
            EXPECTED_AMPLITUDE_AT_SHORT_TIME
        ),
    )
    require(
        abs(
            EXPECTED_SHORT_DISPLACEMENT_U3 -
            0.001164288
        ) <
        1.0e-12,
        (
            'EXPECTED_SHORT_U3_ANALYTIC_MISMATCH:%0.16g' %
            EXPECTED_SHORT_DISPLACEMENT_U3
        ),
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
            ] not in
            repo_keys(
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
            ] not in
            repo_keys(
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
            candidate = os.path.join(
                WORK_DIR,
                contract[
                    'job_name'
                ] +
                extension,
            )
            require(
                not os.path.exists(
                    candidate
                ),
                'TARGET_JOB_FILE_ALREADY_EXISTS:%s' %
                candidate,
            )

        audit_source_model(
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
        'SHORT_TIME:%g|ORIGINAL_U3:%g|'
        'EXPECTED_SHORT_AMPLITUDE:%0.16g|'
        'EXPECTED_SHORT_U3:%0.16g|'
        'AMPLITUDE_TIME_SCALE:PRESERVED_5S|'
        'CPUS:20|DOMAINS:20|DOMAIN:PASS|PASS:YES' % (
            SHORT_TIME,
            ORIGINAL_DISPLACEMENT_U3,
            EXPECTED_AMPLITUDE_AT_SHORT_TIME,
            EXPECTED_SHORT_DISPLACEMENT_U3,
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
        ) ==
        norm_path(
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
        contract):

    set_context(
        'CREATE_CORE_END_SETS',
        contract[
            'case_id'
        ],
    )

    assembly = model.rootAssembly
    nodes = assembly.instances[
        CORE_INSTANCE
    ].nodes

    require(
        len(
            nodes
        ) >
        0,
        'CORE_INSTANCE_NODE_COUNT_ZERO:%s' %
        contract[
            'case_id'
        ],
    )

    minimum_z = None
    maximum_z = None

    for node_index in range(
            len(
                nodes
            )):
        z_value = float(
            nodes[
                node_index
            ].coordinates[
                2
            ]
        )

        if (
                minimum_z is None or
                z_value <
                minimum_z):
            minimum_z = z_value

        if (
                maximum_z is None or
                z_value >
                maximum_z):
            maximum_z = z_value

    require(
        abs(
            minimum_z
        ) <=
        CORE_END_TOLERANCE,
        (
            'CORE_MINIMUM_Z_NOT_ZERO:'
            'CASE=%s|Z=%0.16g' % (
                contract[
                    'case_id'
                ],
                minimum_z,
            )
        ),
    )
    require(
        abs(
            maximum_z -
            contract[
                'length'
            ]
        ) <=
        CORE_END_TOLERANCE,
        (
            'CORE_MAXIMUM_Z_LENGTH_MISMATCH:'
            'CASE=%s|EXPECTED=%g|ACTUAL=%0.16g' % (
                contract[
                    'case_id'
                ],
                contract[
                    'length'
                ],
                maximum_z,
            )
        ),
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
        ) >
        0,
        'CORE_LOAD_END_SET_EMPTY:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            fix_nodes
        ) >
        0,
        'CORE_FIX_END_SET_EMPTY:%s' %
        contract[
            'case_id'
        ],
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
            contract[
                'case_id'
            ],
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


def rebuild_short_outputs(
        model):

    set_context(
        'REBUILD_SHORT_OUTPUTS',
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

    model.FieldOutputRequest(
        name='F_GLOBAL_U_RF_SV_R50',
        createStepName=STEP_NAME,
        variables=(
            'U',
            'RF',
        ),
        region=MODEL,
        numIntervals=FIELD_INTERVALS,
    )
    model.HistoryOutputRequest(
        name='H_ENERGY_SV_R50',
        createStepName=STEP_NAME,
        variables=ENERGY_VARIABLES,
        region=MODEL,
        timeInterval=HISTORY_TIME_INTERVAL,
    )
    model.HistoryOutputRequest(
        name='H_RP_LOAD_SV_R50',
        createStepName=STEP_NAME,
        variables=(
            'RF3',
            'U3',
        ),
        region=assembly.sets[
            LOAD_RP_SET
        ],
        timeInterval=HISTORY_TIME_INTERVAL,
    )
    model.HistoryOutputRequest(
        name='H_RP_FIX_SV_R50',
        createStepName=STEP_NAME,
        variables=(
            'RF3',
            'U3',
        ),
        region=assembly.sets[
            FIX_RP_SET
        ],
        timeInterval=HISTORY_TIME_INTERVAL,
    )

    require(
        repo_keys(
            model.fieldOutputRequests
        ) == (
            'F_GLOBAL_U_RF_SV_R50',
        ),
        (
            'SHORT_FIELD_OUTPUT_NAMES_MISMATCH:%s' %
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
            'H_ENERGY_SV_R50',
            'H_RP_FIX_SV_R50',
            'H_RP_LOAD_SV_R50',
        ),
        (
            'SHORT_HISTORY_OUTPUT_NAMES_MISMATCH:%s' %
            as_text(
                repo_keys(
                    model.historyOutputRequests
                )
            )
        ),
    )

    print(
        'SHORT_OUTPUT_REBUILD='
        'FIELD:U_RF|FIELD_INTERVALS:%d|'
        'ENERGY_VARIABLES:%d|'
        'RP_HISTORY:LOAD_AND_FIX_RF3_U3|'
        'HISTORY_DT:%g|PASS:YES' % (
            FIELD_INTERVALS,
            len(
                ENERGY_VARIABLES
            ),
            HISTORY_TIME_INTERVAL,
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
        contract,
    )

    amplitude = model.amplitudes[
        AMPLITUDE_NAME
    ]
    amplitude_data_before = amplitude_data_tuple(
        amplitude.data
    )

    require(
        amplitude_data_before == (
            (
                0.0,
                0.0,
            ),
            (
                ORIGINAL_TIME,
                1.0,
            ),
        ),
        (
            'SOURCE_SMOOTHSTEP_DATA_MISMATCH:'
            'CASE=%s|DATA=%s' % (
                contract[
                    'case_id'
                ],
                as_text(
                    amplitude_data_before
                ),
            )
        ),
    )
    require(
        amplitude.timeSpan ==
        STEP,
        (
            'SOURCE_AMPLITUDE_TIMESPAN_NOT_STEP:'
            'CASE=%s|ACTUAL=%s' % (
                contract[
                    'case_id'
                ],
                as_text(
                    amplitude.timeSpan
                ),
            )
        ),
    )

    # Truncate only the analysis step. Do not rescale or replace the
    # original 5 s Smooth Step amplitude, and do not change the 15 mm
    # prescribed-displacement magnitude.
    model.steps[
        STEP_NAME
    ].setValues(
        timePeriod=SHORT_TIME,
    )

    amplitude_data_after = amplitude_data_tuple(
        model.amplitudes[
            AMPLITUDE_NAME
        ].data
    )

    require(
        amplitude_data_after ==
        amplitude_data_before,
        (
            'SMOOTHSTEP_DATA_CHANGED_DURING_TRUNCATION:'
            'CASE=%s|BEFORE=%s|AFTER=%s' % (
                contract[
                    'case_id'
                ],
                as_text(
                    amplitude_data_before
                ),
                as_text(
                    amplitude_data_after
                ),
            )
        ),
    )

    load_bc_state = model.steps[
        STEP_NAME
    ].boundaryConditionStates[
        LOAD_BC_NAME
    ]
    load_u3_state_text = as_text(
        load_bc_state.u3State
    ).upper()

    require(
        load_u3_state_text in (
            'SET',
            'MODIFIED',
            'PROPAGATED',
        ),
        (
            'LOAD_BC_U3_STATE_NOT_ACTIVE:'
            'CASE=%s|STATE=%s' % (
                contract[
                    'case_id'
                ],
                load_u3_state_text,
            )
        ),
    )

    print(
        'ORIGINAL_SMOOTHSTEP_TRUNCATION_AUDIT='
        'CASE:%s|DATA:%s|TIMESPAN:STEP|'
        'STEP_TIME_ORIGINAL:%g|STEP_TIME_TRUNCATED:%g|'
        'BC_U3_MAGNITUDE_RETAINED:%g|'
        'EXPECTED_AMPLITUDE_AT_END:%0.16g|'
        'EXPECTED_U3_AT_END:%0.16g|'
        'AMPLITUDE_RESCALED:NO|BC_MAGNITUDE_CHANGED:NO|PASS:YES' % (
            contract[
                'case_id'
            ],
            as_text(
                amplitude_data_after
            ),
            ORIGINAL_TIME,
            SHORT_TIME,
            ORIGINAL_DISPLACEMENT_U3,
            EXPECTED_AMPLITUDE_AT_SHORT_TIME,
            EXPECTED_SHORT_DISPLACEMENT_U3,
        )
    )

    rebuild_short_outputs(
        model
    )

    assembly = model.rootAssembly

    require(
        len(
            assembly.sets[
                LOAD_GS_SET
            ].nodes
        ) ==
        contract[
            'expected_gs_nodes'
        ],
        'TARGET_LOAD_GS_NODE_COUNT_CHANGED:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            assembly.sets[
                FIX_GS_SET
            ].nodes
        ) ==
        contract[
            'expected_gs_nodes'
        ],
        'TARGET_FIX_GS_NODE_COUNT_CHANGED:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            assembly.referencePoints
        ) == 2,
        'TARGET_REFERENCE_POINT_COUNT_NOT_2:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            model.constraints
        ) == 9,
        'TARGET_CONSTRAINT_COUNT_NOT_9:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        len(
            model.boundaryConditions
        ) == 5,
        'TARGET_BC_COUNT_NOT_5:%s' %
        contract[
            'case_id'
        ],
    )

    print(
        'SHORT_MODEL_CONFIG='
        'CASE:%s|SOURCE:%s|TARGET:%s|'
        'L_OVER_B:2|B_OVER_H:%g|'
        'STEP_TIME:%g|BC_U3_MAGNITUDE:%g|'
        'EXPECTED_FINAL_U3:%0.16g|'
        'SMOOTHSTEP_ORIGINAL_5S:PRESERVED|'
        'RP_COUPLING_ALL6:RETAINED|'
        'BASIC_EDGE_BCS:RETAINED|'
        'PART25_PART27:ABSENT|PASS:YES' % (
            contract[
                'case_id'
            ],
            contract[
                'source_model'
            ],
            contract[
                'target_model'
            ],
            contract[
                'ratio'
            ],
            SHORT_TIME,
            ORIGINAL_DISPLACEMENT_U3,
            EXPECTED_SHORT_DISPLACEMENT_U3,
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
            'REV50 RP-coupled selected B/H short load-path '
            'verification'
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
        ) ==
        NUM_CPUS,
        'SHORT_JOB_CPU_COUNT_MISMATCH:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        int(
            job.numDomains
        ) ==
        NUM_DOMAINS,
        'SHORT_JOB_DOMAIN_COUNT_MISMATCH:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        job.parallelizationMethodExplicit ==
        DOMAIN,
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
    matches = []

    for key in keys:
        if key.upper() == requested_upper:
            matches.append(
                key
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
        ) >
        0,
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

    for value_index in range(
            len(
                values
            )):
        data = values[
            value_index
        ].data

        require(
            len(
                data
            ) >
            component_index,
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
                scalar <
                minimum):
            minimum = scalar

        if (
                maximum is None or
                scalar >
                maximum):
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


def raw_history_data(
        region,
        variable_name):

    require(
        variable_name in
        repo_keys(
            region.historyOutputs
        ),
        (
            'HISTORY_VARIABLE_NOT_FOUND:'
            'REGION=%s|VARIABLE=%s' % (
                region.name,
                variable_name,
            )
        ),
    )

    data = region.historyOutputs[
        variable_name
    ].data

    require(
        len(
            data
        ) >
        0,
        (
            'HISTORY_DATA_EMPTY:'
            'REGION=%s|VARIABLE=%s' % (
                region.name,
                variable_name,
            )
        ),
    )

    return data


def history_max_abs(data):
    maximum = 0.0

    for index in range(
            len(
                data
            )):
        value = abs(
            float(
                data[
                    index
                ][
                    1
                ]
            )
        )

        if value > maximum:
            maximum = value

    return maximum


def identify_rp_history_regions(
        step):

    candidates = []

    for key in repo_keys(
            step.historyRegions):
        region = step.historyRegions[
            key
        ]
        names = repo_keys(
            region.historyOutputs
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
                'max_abs_u3': history_max_abs(
                    u3_data
                ),
            }
        )

    require(
        len(
            candidates
        ) == 2,
        (
            'RP_HISTORY_REGION_COUNT_NOT_2:%d|REGIONS=%s' % (
                len(
                    candidates
                ),
                as_text(
                    [
                        item[
                            'key'
                        ]
                        for item in candidates
                    ]
                ),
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
        1
    ]

    print(
        'RP_HISTORY_CLASSIFICATION='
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


def find_energy_region(
        step):

    matches = []

    for key in repo_keys(
            step.historyRegions):
        region = step.historyRegions[
            key
        ]
        names = repo_keys(
            region.historyOutputs
        )

        if (
                'ALLKE' in names and
                'ALLIE' in names):
            matches.append(
                (
                    key,
                    region,
                )
            )

    require(
        len(
            matches
        ) == 1,
        (
            'ENERGY_HISTORY_REGION_COUNT_NOT_1:%d|MATCHES=%s' % (
                len(
                    matches
                ),
                as_text(
                    [
                        item[
                            0
                        ]
                        for item in matches
                    ]
                ),
            )
        ),
    )

    return matches[
        0
    ][
        1
    ]


def final_history_pair(
        data,
        label):

    require(
        len(
            data
        ) >
        0,
        'FINAL_HISTORY_DATA_EMPTY:%s' %
        label,
    )

    return (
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
            ) >= 2,
            'SHORT_ODB_FRAME_COUNT_BELOW_2:%s' %
            contract[
                'case_id'
            ],
        )

        frame = step.frames[
            -1
        ]
        final_frame_time = float(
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

        u_field = frame.fieldOutputs[
            'U'
        ]

        load_gs_key = resolve_key(
            odb.rootAssembly.nodeSets,
            LOAD_GS_SET,
            'LOAD_GS_SET',
        )
        fix_gs_key = resolve_key(
            odb.rootAssembly.nodeSets,
            FIX_GS_SET,
            'FIX_GS_SET',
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

        load_gs_u3 = vector_component_stats(
            u_field,
            odb.rootAssembly.nodeSets[
                load_gs_key
            ],
            2,
        )
        fix_gs_u3 = vector_component_stats(
            u_field,
            odb.rootAssembly.nodeSets[
                fix_gs_key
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

        load_history, fix_history = identify_rp_history_regions(
            step
        )

        load_u3_time, load_rp_u3 = final_history_pair(
            load_history[
                'u3'
            ],
            'LOAD_RP_U3',
        )
        load_rf3_time, load_rp_rf3 = final_history_pair(
            load_history[
                'rf3'
            ],
            'LOAD_RP_RF3',
        )
        fix_u3_time, fix_rp_u3 = final_history_pair(
            fix_history[
                'u3'
            ],
            'FIX_RP_U3',
        )
        fix_rf3_time, fix_rp_rf3 = final_history_pair(
            fix_history[
                'rf3'
            ],
            'FIX_RP_RF3',
        )

        energy_region = find_energy_region(
            step
        )
        allke_time, allke = final_history_pair(
            raw_history_data(
                energy_region,
                'ALLKE',
            ),
            'ALLKE',
        )
        allie_time, allie = final_history_pair(
            raw_history_data(
                energy_region,
                'ALLIE',
            ),
            'ALLIE',
        )

        final_history_time = maximum_values(
            (
                load_u3_time,
                load_rf3_time,
                fix_u3_time,
                fix_rf3_time,
                allke_time,
                allie_time,
            )
        )

        rp_shortening = (
            load_rp_u3 -
            fix_rp_u3
        )
        core_shortening = (
            core_load_u3[
                'mean'
            ] -
            core_fix_u3[
                'mean'
            ]
        )

        require(
            abs(
                rp_shortening
            ) >
            1.0e-12,
            'RP_SHORTENING_NEAR_ZERO:%s' %
            contract[
                'case_id'
            ],
        )

        core_transfer_ratio = (
            core_shortening /
            rp_shortening
        )
        gs_load_follow_error = abs(
            load_gs_u3[
                'mean'
            ] -
            load_rp_u3
        )
        gs_fix_follow_error = abs(
            fix_gs_u3[
                'mean'
            ] -
            fix_rp_u3
        )
        reaction_balance_ratio = (
            abs(
                load_rp_rf3 +
                fix_rp_rf3
            ) /
            maximum_values(
                (
                    abs(
                        load_rp_rf3
                    ),
                    abs(
                        fix_rp_rf3
                    ),
                    1.0,
                )
            )
        )
        final_ke_ie_ratio = (
            abs(
                allke
            ) /
            maximum_values(
                (
                    abs(
                        allie
                    ),
                    1.0e-12,
                )
            )
        )

        time_pass = (
            abs(
                final_frame_time -
                SHORT_TIME
            ) <=
            FINAL_TIME_TOLERANCE and
            abs(
                final_history_time -
                SHORT_TIME
            ) <=
            HISTORY_TIME_INTERVAL +
            FINAL_TIME_TOLERANCE
        )
        load_rp_u3_pass = (
            abs(
                load_rp_u3 -
                EXPECTED_SHORT_DISPLACEMENT_U3
            ) <=
            RP_DISPLACEMENT_TOLERANCE
        )
        fix_rp_u3_pass = (
            abs(
                fix_rp_u3
            ) <=
            FIX_DISPLACEMENT_TOLERANCE
        )
        gs_load_follow_pass = (
            gs_load_follow_error <=
            GS_RP_FOLLOW_TOLERANCE
        )
        gs_fix_follow_pass = (
            gs_fix_follow_error <=
            GS_RP_FOLLOW_TOLERANCE
        )
        core_transfer_pass = (
            core_transfer_ratio >=
            MINIMUM_CORE_TRANSFER_RATIO
        )
        load_reaction_pass = (
            abs(
                load_rp_rf3
            ) >=
            MINIMUM_REACTION_ABS
        )
        fix_reaction_pass = (
            abs(
                fix_rp_rf3
            ) >=
            MINIMUM_REACTION_ABS
        )
        balance_pass = (
            reaction_balance_ratio <=
            MAXIMUM_FINAL_REACTION_BALANCE_RATIO
        )
        energy_pass = (
            final_ke_ie_ratio <=
            MAXIMUM_FINAL_KE_IE_RATIO
        )

        rp_gs_path_pass = (
            time_pass and
            load_rp_u3_pass and
            fix_rp_u3_pass and
            gs_load_follow_pass and
            gs_fix_follow_pass
        )
        core_path_pass = (
            core_transfer_pass
        )
        reaction_path_pass = (
            load_reaction_pass and
            fix_reaction_pass
        )
        load_path_pass = (
            rp_gs_path_pass and
            core_path_pass and
            reaction_path_pass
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
            'case_id': contract[
                'case_id'
            ],
            'ratio': contract[
                'ratio'
            ],
            'width': contract[
                'width'
            ],
            'length': contract[
                'length'
            ],
            'source_model': contract[
                'source_model'
            ],
            'target_model': contract[
                'target_model'
            ],
            'job_name': contract[
                'job_name'
            ],
            'odb_path': odb_path,
            'odb_size': os.path.getsize(
                odb_path
            ),
            'frame_count': len(
                step.frames
            ),
            'final_frame_time': final_frame_time,
            'final_history_time': final_history_time,
            'expected_amplitude_at_short_time': (
                EXPECTED_AMPLITUDE_AT_SHORT_TIME
            ),
            'expected_short_displacement_u3': (
                EXPECTED_SHORT_DISPLACEMENT_U3
            ),
            'load_rp_history_region': load_history[
                'key'
            ],
            'fix_rp_history_region': fix_history[
                'key'
            ],
            'load_rp_u3': load_rp_u3,
            'fix_rp_u3': fix_rp_u3,
            'load_gs_u3_mean': load_gs_u3[
                'mean'
            ],
            'load_gs_u3_min': load_gs_u3[
                'min'
            ],
            'load_gs_u3_max': load_gs_u3[
                'max'
            ],
            'fix_gs_u3_mean': fix_gs_u3[
                'mean'
            ],
            'gs_load_follow_error': gs_load_follow_error,
            'gs_fix_follow_error': gs_fix_follow_error,
            'core_load_u3_mean': core_load_u3[
                'mean'
            ],
            'core_fix_u3_mean': core_fix_u3[
                'mean'
            ],
            'core_shortening': core_shortening,
            'core_transfer_ratio': core_transfer_ratio,
            'load_rp_rf3': load_rp_rf3,
            'fix_rp_rf3': fix_rp_rf3,
            'reaction_balance_ratio': reaction_balance_ratio,
            'final_allke': allke,
            'final_allie': allie,
            'final_ke_ie_ratio': final_ke_ie_ratio,
            'time_pass': time_pass,
            'load_rp_u3_pass': load_rp_u3_pass,
            'fix_rp_u3_pass': fix_rp_u3_pass,
            'gs_load_follow_pass': gs_load_follow_pass,
            'gs_fix_follow_pass': gs_fix_follow_pass,
            'core_transfer_pass': core_transfer_pass,
            'load_reaction_pass': load_reaction_pass,
            'fix_reaction_pass': fix_reaction_pass,
            'balance_pass': balance_pass,
            'energy_pass': energy_pass,
            'rp_gs_path_pass': rp_gs_path_pass,
            'core_path_pass': core_path_pass,
            'reaction_path_pass': reaction_path_pass,
            'load_path_pass': load_path_pass,
            'quasistatic_quality_pass': quasistatic_quality_pass,
            'case_pass': case_pass,
        }

        print(
            'SHORT_LOAD_PATH_RESULT='
            'CASE:%s|'
            'FINAL_FRAME_TIME:%0.16g|FINAL_HISTORY_TIME:%0.16g|'
            'LOAD_RP_U3:%0.16g|FIX_RP_U3:%0.16g|'
            'LOAD_GS_U3:%0.16g|FIX_GS_U3:%0.16g|'
            'GS_LOAD_FOLLOW_ERROR:%0.16g|'
            'GS_FIX_FOLLOW_ERROR:%0.16g|'
            'CORE_LOAD_U3:%0.16g|CORE_FIX_U3:%0.16g|'
            'CORE_TRANSFER_RATIO:%0.16g|'
            'LOAD_RP_RF3:%0.16g|FIX_RP_RF3:%0.16g|'
            'REACTION_BALANCE_RATIO:%0.16g|'
            'ALLKE:%0.16g|ALLIE:%0.16g|'
            'KE_IE:%0.16g|'
            'RP_GS_PATH_PASS:%s|CORE_PATH_PASS:%s|'
            'REACTION_PATH_PASS:%s|'
            'LOAD_PATH_PASS:%s|QUALITY_PASS:%s|'
            'CASE_PASS:%s' % (
                contract[
                    'case_id'
                ],
                final_frame_time,
                final_history_time,
                load_rp_u3,
                fix_rp_u3,
                load_gs_u3[
                    'mean'
                ],
                fix_gs_u3[
                    'mean'
                ],
                gs_load_follow_error,
                gs_fix_follow_error,
                core_load_u3[
                    'mean'
                ],
                core_fix_u3[
                    'mean'
                ],
                core_transfer_ratio,
                load_rp_rf3,
                fix_rp_rf3,
                reaction_balance_ratio,
                allke,
                allie,
                final_ke_ie_ratio,
                (
                    'YES'
                    if rp_gs_path_pass
                    else 'NO'
                ),
                (
                    'YES'
                    if core_path_pass
                    else 'NO'
                ),
                (
                    'YES'
                    if reaction_path_pass
                    else 'NO'
                ),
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
        ) >=
        MINIMUM_CPUS,
        'PRE_SUBMIT_CPU_GATE_FAILED:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        int(
            job.numDomains
        ) >=
        MINIMUM_CPUS,
        'PRE_SUBMIT_DOMAIN_GATE_FAILED:%s' %
        contract[
            'case_id'
        ],
    )
    require(
        job.parallelizationMethodExplicit ==
        DOMAIN,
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
        'TIME:%g|BC_U3_MAGNITUDE:%g|'
        'EXPECTED_FINAL_U3:%0.16g|'
        'SMOOTHSTEP_TIME_SCALE:PRESERVED_5S|FORMAL_5S:NO' % (
            contract[
                'case_id'
            ],
            contract[
                'job_name'
            ],
            SHORT_TIME,
            ORIGINAL_DISPLACEMENT_U3,
            EXPECTED_SHORT_DISPLACEMENT_U3,
        )
    )

    job.waitForCompletion()
    status = as_text(
        job.status
    ).upper()

    require(
        status ==
        'COMPLETED',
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
        ) ==
        len(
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
        'length',
        'job_status',
        'final_frame_time',
        'final_history_time',
        'expected_amplitude_at_short_time',
        'expected_short_displacement_u3',
        'load_rp_u3',
        'fix_rp_u3',
        'load_gs_u3_mean',
        'fix_gs_u3_mean',
        'gs_load_follow_error',
        'gs_fix_follow_error',
        'core_load_u3_mean',
        'core_fix_u3_mean',
        'core_transfer_ratio',
        'load_rp_rf3',
        'fix_rp_rf3',
        'reaction_balance_ratio',
        'final_allke',
        'final_allie',
        'final_ke_ie_ratio',
        'rp_gs_path_pass',
        'core_path_pass',
        'reaction_path_pass',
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

    all_rp_gs_pass = True
    all_core_pass = True
    all_reaction_pass = True
    all_load_path_pass = True
    all_quality_pass = True
    all_case_pass = True

    for result in CASE_RESULTS:
        if not result[
                'rp_gs_path_pass']:
            all_rp_gs_pass = False
        if not result[
                'core_path_pass']:
            all_core_pass = False
        if not result[
                'reaction_path_pass']:
            all_reaction_pass = False
        if not result[
                'load_path_pass']:
            all_load_path_pass = False
        if not result[
                'quasistatic_quality_pass']:
            all_quality_pass = False
        if not result[
                'case_pass']:
            all_case_pass = False

    handle = open(
        SUMMARY_TXT,
        'w',
    )
    try:
        handle.write(
            'UCFT_RP_ALL6_TRUNC_SMOOTHSTEP_R50_SUMMARY\n'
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
            'ORIGINAL_BC_DISPLACEMENT_U3=%g\n' %
            ORIGINAL_DISPLACEMENT_U3
        )
        handle.write(
            'ORIGINAL_SMOOTHSTEP_TIME=%g\n' %
            ORIGINAL_TIME
        )
        handle.write(
            'EXPECTED_AMPLITUDE_AT_SHORT_TIME=%0.16g\n' %
            EXPECTED_AMPLITUDE_AT_SHORT_TIME
        )
        handle.write(
            'EXPECTED_SHORT_DISPLACEMENT_U3=%0.16g\n' %
            EXPECTED_SHORT_DISPLACEMENT_U3
        )
        handle.write(
            'SMOOTHSTEP_RESCALED=NO\n'
        )
        handle.write(
            'ALL_RP_GS_PATH_PASS=%s\n' % (
                'YES'
                if all_rp_gs_pass
                else 'NO'
            )
        )
        handle.write(
            'ALL_CORE_PATH_PASS=%s\n' % (
                'YES'
                if all_core_pass
                else 'NO'
            )
        )
        handle.write(
            'ALL_REACTION_PATH_PASS=%s\n' % (
                'YES'
                if all_reaction_pass
                else 'NO'
            )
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
                'CASE=%s|B_OVER_H=%g|B=%g|L=%g|'
                'LOAD_RP_U3=%0.16g|FIX_RP_U3=%0.16g|'
                'LOAD_GS_U3=%0.16g|FIX_GS_U3=%0.16g|'
                'CORE_TRANSFER_RATIO=%0.16g|'
                'LOAD_RP_RF3=%0.16g|FIX_RP_RF3=%0.16g|'
                'BALANCE_RATIO=%0.16g|KE_IE=%0.16g|'
                'RP_GS_PASS=%s|CORE_PASS=%s|'
                'REACTION_PASS=%s|LOAD_PATH_PASS=%s|'
                'QUALITY_PASS=%s|CASE_PASS=%s\n' % (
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
                        'length'
                    ],
                    result[
                        'load_rp_u3'
                    ],
                    result[
                        'fix_rp_u3'
                    ],
                    result[
                        'load_gs_u3_mean'
                    ],
                    result[
                        'fix_gs_u3_mean'
                    ],
                    result[
                        'core_transfer_ratio'
                    ],
                    result[
                        'load_rp_rf3'
                    ],
                    result[
                        'fix_rp_rf3'
                    ],
                    result[
                        'reaction_balance_ratio'
                    ],
                    result[
                        'final_ke_ie_ratio'
                    ],
                    (
                        'YES'
                        if result[
                            'rp_gs_path_pass'
                        ]
                        else 'NO'
                    ),
                    (
                        'YES'
                        if result[
                            'core_path_pass'
                        ]
                        else 'NO'
                    ),
                    (
                        'YES'
                        if result[
                            'reaction_path_pass'
                        ]
                        else 'NO'
                    ),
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
                'NEXT_STEP=AUTHORIZE_CONTROLLED_FULL_5S_'
                'SOLVE_SCOPE_AFTER_REACTION_SCALING_REVIEW\n'
            )
        elif all_load_path_pass:
            handle.write(
                'NEXT_STEP=LOAD_PATH_CONFIRMED_ADJUST_'
                'STEP_DURATION_FOR_QUASISTATIC_QUALITY\n'
            )
        else:
            handle.write(
                'NEXT_STEP=REPAIR_ONLY_FAILED_RP_GS_CORE_'
                'OR_REACTION_PATH_STAGE\n'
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
            for output_path in (
                    result[
                        'odb_path'
                    ],
                    result[
                        'report_path'
                    ]):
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
        'SHORT_VERIFY_SUMMARY='
        'CASES:3|ALL_RP_GS_PASS:%s|'
        'ALL_CORE_PASS:%s|ALL_REACTION_PASS:%s|'
        'ALL_LOAD_PATH_PASS:%s|ALL_QUALITY_PASS:%s|'
        'ALL_CASE_PASS:%s|FORMAL_5S_SOLVE:NO|PASS:YES' % (
            (
                'YES'
                if all_rp_gs_pass
                else 'NO'
            ),
            (
                'YES'
                if all_core_pass
                else 'NO'
            ),
            (
                'YES'
                if all_reaction_pass
                else 'NO'
            ),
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
        'all_rp_gs_pass': all_rp_gs_pass,
        'all_core_pass': all_core_pass,
        'all_reaction_pass': all_reaction_pass,
        'all_load_path_pass': all_load_path_pass,
        'all_quality_pass': all_quality_pass,
        'all_case_pass': all_case_pass,
    }


def header():
    print(
        'UCFT_BH005_BH032_BH100_RP_ALL6_ORIGINAL_SMOOTHSTEP_'
        'TRUNCATED_20CPU_REV50_BEGIN'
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
        'SOURCE_MODEL_POLICY=REV49R1_AR2_BASIC_EDGE_RP_ALL6'
    )
    print(
        'SHORT_TIME=%g' %
        SHORT_TIME
    )
    print(
        'ORIGINAL_BC_DISPLACEMENT_U3=%g' %
        ORIGINAL_DISPLACEMENT_U3
    )
    print(
        'ORIGINAL_SMOOTHSTEP_TIME=%g' %
        ORIGINAL_TIME
    )
    print(
        'EXPECTED_AMPLITUDE_AT_SHORT_TIME=%0.16g' %
        EXPECTED_AMPLITUDE_AT_SHORT_TIME
    )
    print(
        'EXPECTED_SHORT_DISPLACEMENT_U3=%0.16g' %
        EXPECTED_SHORT_DISPLACEMENT_U3
    )
    print(
        'SMOOTHSTEP_RESCALED=NO'
    )
    print(
        'STEP_TIME_TRUNCATED_ONLY=YES'
    )
    print(
        'PRIMARY_LOAD_MEASURE=RP_HISTORY_RF3_U3'
    )
    print(
        'SECONDARY_TRANSFER_MEASURE=GS_AND_UHPC_FINAL_FIELD_U3'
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
            'UCFT_RP_ALL6_TRUNC_SMOOTHSTEP_R50=PASS'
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
            'ALL_RP_GS_PATH_PASS=%s' % (
                'YES'
                if summary[
                    'all_rp_gs_pass'
                ]
                else 'NO'
            )
        )
        print(
            'ALL_CORE_PATH_PASS=%s' % (
                'YES'
                if summary[
                    'all_core_pass'
                ]
                else 'NO'
            )
        )
        print(
            'ALL_REACTION_PATH_PASS=%s' % (
                'YES'
                if summary[
                    'all_reaction_pass'
                ]
                else 'NO'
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
                'NEXT_STEP=AUTHORIZE_CONTROLLED_FULL_5S_'
                'SOLVE_SCOPE_AFTER_REACTION_SCALING_REVIEW'
            )
        elif summary[
                'all_load_path_pass']:
            print(
                'NEXT_STEP=LOAD_PATH_CONFIRMED_ADJUST_'
                'STEP_DURATION_FOR_QUASISTATIC_QUALITY'
            )
        else:
            print(
                'NEXT_STEP=REPAIR_ONLY_FAILED_RP_GS_CORE_'
                'OR_REACTION_PATH_STAGE'
            )
    else:
        print(
            'UCFT_RP_ALL6_TRUNC_SMOOTHSTEP_R50=FAILED_SAFE'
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

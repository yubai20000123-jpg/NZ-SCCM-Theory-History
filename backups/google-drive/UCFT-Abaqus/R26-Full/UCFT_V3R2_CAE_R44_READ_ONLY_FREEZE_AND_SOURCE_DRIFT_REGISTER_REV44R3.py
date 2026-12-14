# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
import ast
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_V3R2_CAE_R44_READ_ONLY_FREEZE_AND_'
    'SOURCE_DRIFT_REGISTER_REV44R3.py'
)
SCRIPT_REVISION = 443
SCRIPT_BUILD_MARKER = (
    'UCFT_R44_TARGET_SEMANTIC_DATACHECK_FREEZE_'
    'R42_SOURCE_FILE_IDENTITY_DRIFT_REGISTER_READ_ONLY'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'

SOURCE_R42_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_CAE_NATIVE_R42.cae',
)
TARGET_R44_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_CAE_NATIVE_R44.cae',
)
TARGET_R44_MODEL = (
    'UCFT_PARAMETRIC_FULL_MECHANISM_DEMO_V3R2_CAE_R44'
)
R44_JOB = 'UCFT_V3R2_CAE_R44_DC'
R44_DAT = os.path.join(
    WORK_DIR,
    R44_JOB + '.dat',
)

R42_IDENTITY_BEFORE_REV44R2_SIZE = 91226112
R42_IDENTITY_BEFORE_REV44R2_SHA256 = (
    '12b2d5600b4bde0212287c47254d846a'
    '4f7ec2388dd5e0a40dcc975a96f57233'
)
R42_IDENTITY_BEFORE_REV44R2_MTIME = (
    1785242691.114405
)

EXPECTED_COUNTS = {
    'constraints': 67,
    'bcs': 27,
    'interactions': 13,
    'instances': 28,
    'reference_points': 26,
    'steps': 2,
    'loads': 0,
}
EXPECTED_FIELD_OUTPUTS = (
    'F_GLOBAL_NODAL_R44',
    'F_STEEL_SHELL_R44',
    'F_UHPC_R44',
)
EXPECTED_HISTORY_OUTPUTS = (
    'H_ENERGY_R44',
)
EXPECTED_OUTPUT_SETS = (
    'SET_STEEL_SHELL_ALL_ELEMENTS_R44',
    'SET_UHPC_ALL_ELEMENTS_R44',
)
FORBIDDEN_OBSOLETE_RP_SETS = (
    'RP_FIX_GS',
    'RP_LOAD_GS',
)
EXPECTED_GS_NODE_SETS = (
    'SET_GS_FIX_MIDLINE_CAER42',
    'SET_GS_LOAD_MIDLINE_CAER42',
)
EXPECTED_GS_NODE_COUNT = 257

EXPECTED_JOB_CPUS = 20
EXPECTED_JOB_DOMAINS = 20
EXPECTED_DAT_ERRORS = 0
EXPECTED_DAT_WARNINGS = 2

FREEZE_MANIFEST = os.path.join(
    WORK_DIR,
    'UCFT_V3R2_CAE_R44_REV44R3_FREEZE_MANIFEST.txt',
)
MODEL_AUDIT = os.path.join(
    WORK_DIR,
    'UCFT_V3R2_CAE_R44_REV44R3_MODEL_AUDIT.txt',
)
WARNING_AUDIT = os.path.join(
    WORK_DIR,
    'UCFT_V3R2_CAE_R44_REV44R3_WARNING_AUDIT.txt',
)
EVIDENCE = os.path.join(
    WORK_DIR,
    'UCFT_V3R2_CAE_R44_REV44R3.evidence.sha256.txt',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'


class AuditError(Exception):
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

    script_path = os.path.join(
        WORK_DIR,
        SCRIPT_NAME,
    )
    require(
        os.path.isfile(
            script_path
        ),
        'SCRIPT_NOT_FOUND:%s' %
        script_path,
    )

    tree = ast.parse(
        read_text(
            script_path
        ),
        filename=script_path,
    )

    forbidden_calls = set(
        (
            'submit',
            'waitForCompletion',
            'save',
            'saveAs',
            'writeInput',
            'JobFromInputFile',
            'Model',
            'FieldOutputRequest',
            'HistoryOutputRequest',
            'DisplacementBC',
            'ContactExp',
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
        'FORBIDDEN_MUTATING_OR_JOB_CALLS:%s' %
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
        'AST:PASS|MODEL_MUTATION_CALLS:0|'
        'JOB_ACTION_CALLS:0|MDB_SAVE_CALLS:0|'
        'KEYWORD_ACCESS:0|PASS:YES'
    )


def preflight():
    set_context(
        'PREFLIGHT',
        TARGET_R44_CAE,
    )

    require(
        norm(
            mdb.pathName
        ) ==
        norm(
            TARGET_R44_CAE
        ),
        (
            'ACTIVE_CAE_PATH_MISMATCH:'
            'EXPECTED=%s|ACTUAL=%s' % (
                TARGET_R44_CAE,
                mdb.pathName,
            )
        ),
    )

    for path in (
            SOURCE_R42_CAE,
            TARGET_R44_CAE,
            R44_DAT):
        require(
            os.path.isfile(
                path
            ),
            'REQUIRED_FILE_NOT_FOUND:%s' %
            path,
        )

    require(
        TARGET_R44_MODEL in
        repo_keys(
            mdb.models
        ),
        'TARGET_R44_MODEL_NOT_FOUND:%s' %
        TARGET_R44_MODEL,
    )
    require(
        R44_JOB in
        repo_keys(
            mdb.jobs
        ),
        'R44_JOB_NOT_FOUND:%s' %
        R44_JOB,
    )

    for path in (
            FREEZE_MANIFEST,
            MODEL_AUDIT,
            WARNING_AUDIT,
            EVIDENCE):
        require(
            not os.path.exists(
                path
            ),
            'OUTPUT_ALREADY_EXISTS:%s' %
            path,
        )

    identity = {
        'r42_size': os.path.getsize(
            SOURCE_R42_CAE
        ),
        'r42_sha256': sha256_file(
            SOURCE_R42_CAE
        ),
        'r42_mtime': os.path.getmtime(
            SOURCE_R42_CAE
        ),
        'r44_size': os.path.getsize(
            TARGET_R44_CAE
        ),
        'r44_sha256': sha256_file(
            TARGET_R44_CAE
        ),
        'r44_mtime': os.path.getmtime(
            TARGET_R44_CAE
        ),
    }

    os.chdir(
        WORK_DIR
    )

    print(
        'PREFLIGHT='
        'ACTIVE_R44_CAE:PASS|'
        'R44_MODEL:PASS|R44_JOB:PASS|'
        'R44_DAT:PASS|'
        'R42_AND_R44_FILE_IDENTITIES:CAPTURED|PASS:YES'
    )

    return identity


def audit_target_model():
    set_context(
        'AUDIT_TARGET_R44_MODEL',
        TARGET_R44_MODEL,
    )

    model = mdb.models[
        TARGET_R44_MODEL
    ]
    assembly = model.rootAssembly
    job = mdb.jobs[
        R44_JOB
    ]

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
                'R44_MODEL_COUNT_MISMATCH:'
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

    require(
        repo_keys(
            model.fieldOutputRequests
        ) ==
        EXPECTED_FIELD_OUTPUTS,
        (
            'R44_FIELD_OUTPUT_NAMES_MISMATCH:%s' %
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
        EXPECTED_HISTORY_OUTPUTS,
        (
            'R44_HISTORY_OUTPUT_NAMES_MISMATCH:%s' %
            as_text(
                repo_keys(
                    model.historyOutputRequests
                )
            )
        ),
    )

    for set_name in EXPECTED_OUTPUT_SETS:
        require(
            set_name in
            repo_keys(
                assembly.sets
            ),
            'R44_OUTPUT_SET_MISSING:%s' %
            set_name,
        )
        require(
            len(
                assembly.sets[
                    set_name
                ].elements
            ) > 0,
            'R44_OUTPUT_SET_EMPTY:%s' %
            set_name,
        )

    for set_name in FORBIDDEN_OBSOLETE_RP_SETS:
        require(
            set_name not in
            repo_keys(
                assembly.sets
            ),
            'R44_OBSOLETE_RP_SET_PRESENT:%s' %
            set_name,
        )

    for set_name in EXPECTED_GS_NODE_SETS:
        require(
            set_name in
            repo_keys(
                assembly.sets
            ),
            'R44_GS_NODE_SET_MISSING:%s' %
            set_name,
        )
        require(
            len(
                assembly.sets[
                    set_name
                ].nodes
            ) ==
            EXPECTED_GS_NODE_COUNT,
            (
                'R44_GS_NODE_SET_COUNT_MISMATCH:'
                'SET=%s|EXPECTED=%d|ACTUAL=%d' % (
                    set_name,
                    EXPECTED_GS_NODE_COUNT,
                    len(
                        assembly.sets[
                            set_name
                        ].nodes
                    ),
                )
            ),
        )

    require(
        int(
            job.numCpus
        ) ==
        EXPECTED_JOB_CPUS,
        (
            'R44_JOB_CPU_COUNT_MISMATCH:%s' %
            as_text(
                job.numCpus
            )
        ),
    )
    require(
        int(
            job.numDomains
        ) ==
        EXPECTED_JOB_DOMAINS,
        (
            'R44_JOB_DOMAIN_COUNT_MISMATCH:%s' %
            as_text(
                job.numDomains
            )
        ),
    )
    require(
        job.parallelizationMethodExplicit ==
        DOMAIN,
        (
            'R44_JOB_PARALLELIZATION_NOT_DOMAIN:%s' %
            as_text(
                job.parallelizationMethodExplicit
            )
        ),
    )
    require(
        as_text(
            job.status
        ).upper() ==
        'CHECK_COMPLETED',
        (
            'R44_JOB_STATUS_NOT_CHECK_COMPLETED:%s' %
            as_text(
                job.status
            )
        ),
    )

    handle = open(
        MODEL_AUDIT,
        'w',
    )
    try:
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'TARGET_CAE=%s\n' %
            TARGET_R44_CAE
        )
        handle.write(
            'TARGET_MODEL=%s\n' %
            TARGET_R44_MODEL
        )

        for name in sorted(
                actual.keys()):
            handle.write(
                'MODEL_COUNT_%s=%d\n' % (
                    name.upper(),
                    actual[
                        name
                    ],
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
            'OBSOLETE_RP_SETS_PRESENT=NO\n'
        )

        for set_name in EXPECTED_OUTPUT_SETS:
            handle.write(
                'OUTPUT_SET=%s|ELEMENT_COUNT=%d\n' % (
                    set_name,
                    len(
                        assembly.sets[
                            set_name
                        ].elements
                    ),
                )
            )

        for set_name in EXPECTED_GS_NODE_SETS:
            handle.write(
                'GS_NODE_SET=%s|NODE_COUNT=%d\n' % (
                    set_name,
                    len(
                        assembly.sets[
                            set_name
                        ].nodes
                    ),
                )
            )

        handle.write(
            'JOB_NAME=%s\n' %
            R44_JOB
        )
        handle.write(
            'JOB_STATUS=%s\n' %
            as_text(
                job.status
            )
        )
        handle.write(
            'JOB_CPUS=%d\n' %
            int(
                job.numCpus
            )
        )
        handle.write(
            'JOB_DOMAINS=%d\n' %
            int(
                job.numDomains
            )
        )
        handle.write(
            'JOB_PARALLELIZATION=DOMAIN\n'
        )
    finally:
        handle.close()

    print(
        'R44_MODEL_AUDIT='
        'CONSTRAINTS:67|BCS:27|INTERACTIONS:13|'
        'INSTANCES:28|REFERENCE_POINTS:26|'
        'STEPS:2|LOADS:0|'
        'FIELD_OUTPUTS:3|HISTORY_OUTPUTS:1|'
        'OBSOLETE_RP_SETS:0|GS_NODE_SETS:2X257|'
        'JOB_STATUS:CHECK_COMPLETED|'
        'CPUS:20|DOMAINS:20|DOMAIN:YES|PASS:YES'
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


def classify_warning(value):
    upper = value.upper()

    if (
            'SLAVE NODES INVOLVED IN *TIE'
            in upper or
            'WITHIN COMBINED MASTER AND SLAVE THICKNESS'
            in upper):
        return 'ALLOWED_TIE_THICKNESS_PROJECTION'

    if (
            'THE OPTION *BOUNDARY,TYPE=DISPLACEMENT HAS BEEN USED'
            in upper or
            'THE OPTION *BOUNDARY, TYPE=DISPLACEMENT HAS BEEN USED'
            in upper):
        return 'ALLOWED_DISPLACEMENT_BOUNDARY_NOTE'

    return 'UNALLOWED_WARNING'


def audit_dat():
    set_context(
        'AUDIT_R44_DAT',
        R44_DAT,
    )

    lines = read_lines(
        R44_DAT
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
    blocks = extract_warning_blocks(
        lines
    )

    require(
        error_count ==
        EXPECTED_DAT_ERRORS,
        (
            'R44_DAT_ERROR_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_DAT_ERRORS,
                error_count,
            )
        ),
    )
    require(
        warning_count ==
        EXPECTED_DAT_WARNINGS,
        (
            'R44_DAT_WARNING_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_DAT_WARNINGS,
                warning_count,
            )
        ),
    )
    require(
        len(
            blocks
        ) ==
        EXPECTED_DAT_WARNINGS,
        (
            'R44_WARNING_BLOCK_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_DAT_WARNINGS,
                len(
                    blocks
                ),
            )
        ),
    )

    category_counts = {}
    unallowed = 0

    for block in blocks:
        category = classify_warning(
            block[
                'text'
            ]
        )
        block[
            'category'
        ] = category

        if category not in category_counts:
            category_counts[
                category
            ] = 0

        category_counts[
            category
        ] += 1

        if category == 'UNALLOWED_WARNING':
            unallowed += 1

    require(
        unallowed == 0,
        'R44_UNALLOWED_WARNING_COUNT:%d' %
        unallowed,
    )
    require(
        category_counts.get(
            'ALLOWED_TIE_THICKNESS_PROJECTION',
            0,
        ) == 1,
        (
            'R44_TIE_WARNING_COUNT_NOT_1:%d' %
            category_counts.get(
                'ALLOWED_TIE_THICKNESS_PROJECTION',
                0,
            )
        ),
    )
    require(
        category_counts.get(
            'ALLOWED_DISPLACEMENT_BOUNDARY_NOTE',
            0,
        ) == 1,
        (
            'R44_BOUNDARY_NOTE_COUNT_NOT_1:%d' %
            category_counts.get(
                'ALLOWED_DISPLACEMENT_BOUNDARY_NOTE',
                0,
            )
        ),
    )

    handle = open(
        WARNING_AUDIT,
        'w',
    )
    try:
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'DAT=%s\n' %
            R44_DAT
        )
        handle.write(
            'ERROR_COUNT=%d\n' %
            error_count
        )
        handle.write(
            'WARNING_COUNT=%d\n' %
            warning_count
        )
        handle.write(
            'UNALLOWED_WARNING_COUNT=%d\n' %
            unallowed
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
                'CATEGORY=%s\n' %
                block[
                    'category'
                ]
            )
            handle.write(
                'START_LINE=%d\n' %
                block[
                    'start_line'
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

    print(
        'R44_DAT_AUDIT='
        'ERRORS:0|WARNINGS:2|'
        'TIE_THICKNESS_PROJECTION:1|'
        'DISPLACEMENT_BOUNDARY_NOTE:1|'
        'UNALLOWED:0|PASS:YES'
    )


def verify_target_unchanged(identity_before):
    set_context(
        'VERIFY_R44_TARGET_UNCHANGED',
        TARGET_R44_CAE,
    )

    identity_after = {
        'r42_size': os.path.getsize(
            SOURCE_R42_CAE
        ),
        'r42_sha256': sha256_file(
            SOURCE_R42_CAE
        ),
        'r42_mtime': os.path.getmtime(
            SOURCE_R42_CAE
        ),
        'r44_size': os.path.getsize(
            TARGET_R44_CAE
        ),
        'r44_sha256': sha256_file(
            TARGET_R44_CAE
        ),
        'r44_mtime': os.path.getmtime(
            TARGET_R44_CAE
        ),
    }

    require(
        identity_after[
            'r44_size'
        ] ==
        identity_before[
            'r44_size'
        ],
        'R44_TARGET_SIZE_CHANGED_DURING_READ_ONLY_AUDIT',
    )
    require(
        identity_after[
            'r44_sha256'
        ] ==
        identity_before[
            'r44_sha256'
        ],
        'R44_TARGET_SHA256_CHANGED_DURING_READ_ONLY_AUDIT',
    )
    require(
        identity_after[
            'r44_mtime'
        ] ==
        identity_before[
            'r44_mtime'
        ],
        'R44_TARGET_MTIME_CHANGED_DURING_READ_ONLY_AUDIT',
    )

    print(
        'R44_READ_ONLY_IDENTITY='
        'SIZE:UNCHANGED|SHA256:UNCHANGED|'
        'MTIME:UNCHANGED|PASS:YES'
    )

    return identity_after


def write_freeze(identity_before, identity_after):
    set_context(
        'WRITE_R44_FREEZE_MANIFEST',
        FREEZE_MANIFEST,
    )

    r42_size_drift = (
        identity_before[
            'r42_size'
        ] -
        R42_IDENTITY_BEFORE_REV44R2_SIZE
    )
    r42_hash_drifted = (
        identity_before[
            'r42_sha256'
        ] !=
        R42_IDENTITY_BEFORE_REV44R2_SHA256
    )
    r42_mtime_drifted = (
        identity_before[
            'r42_mtime'
        ] !=
        R42_IDENTITY_BEFORE_REV44R2_MTIME
    )

    handle = open(
        FREEZE_MANIFEST,
        'w',
    )
    try:
        handle.write(
            'UCFT_V3R2_CAE_R44_FREEZE_MANIFEST_REV44R3\n'
        )
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'AUTHORITATIVE_BRANCH_CANDIDATE=R44\n'
        )
        handle.write(
            'R44_TARGET_CAE=%s\n' %
            TARGET_R44_CAE
        )
        handle.write(
            'R44_TARGET_MODEL=%s\n' %
            TARGET_R44_MODEL
        )
        handle.write(
            'R44_TARGET_SIZE=%d\n' %
            identity_after[
                'r44_size'
            ]
        )
        handle.write(
            'R44_TARGET_SHA256=%s\n' %
            identity_after[
                'r44_sha256'
            ]
        )
        handle.write(
            'R44_TARGET_MTIME=%0.16g\n' %
            identity_after[
                'r44_mtime'
            ]
        )
        handle.write(
            'R44_MODEL_SEMANTIC_AUDIT=PASS\n'
        )
        handle.write(
            'R44_DATACHECK_STATUS=CHECK_COMPLETED\n'
        )
        handle.write(
            'R44_DAT_ERRORS=0\n'
        )
        handle.write(
            'R44_DAT_WARNINGS=2\n'
        )
        handle.write(
            'R44_UNALLOWED_WARNINGS=0\n'
        )
        handle.write(
            'R44_MODEL_MODIFIED_BY_REV44R3=NO\n'
        )
        handle.write(
            'R44_JOB_ACTION_BY_REV44R3=NO\n'
        )
        handle.write(
            '\n'
        )
        handle.write(
            'R42_SOURCE_CAE=%s\n' %
            SOURCE_R42_CAE
        )
        handle.write(
            'R42_PRE_REV44R2_SIZE=%d\n' %
            R42_IDENTITY_BEFORE_REV44R2_SIZE
        )
        handle.write(
            'R42_PRE_REV44R2_SHA256=%s\n' %
            R42_IDENTITY_BEFORE_REV44R2_SHA256
        )
        handle.write(
            'R42_PRE_REV44R2_MTIME=%0.16g\n' %
            R42_IDENTITY_BEFORE_REV44R2_MTIME
        )
        handle.write(
            'R42_CURRENT_SIZE=%d\n' %
            identity_before[
                'r42_size'
            ]
        )
        handle.write(
            'R42_CURRENT_SHA256=%s\n' %
            identity_before[
                'r42_sha256'
            ]
        )
        handle.write(
            'R42_CURRENT_MTIME=%0.16g\n' %
            identity_before[
                'r42_mtime'
            ]
        )
        handle.write(
            'R42_SIZE_DRIFT=%d\n' %
            r42_size_drift
        )
        handle.write(
            'R42_HASH_DRIFTED=%s\n' % (
                'YES'
                if r42_hash_drifted
                else 'NO'
            )
        )
        handle.write(
            'R42_MTIME_DRIFTED=%s\n' % (
                'YES'
                if r42_mtime_drifted
                else 'NO'
            )
        )
        handle.write(
            'R42_FILE_IDENTITY_STATUS='
            'DRIFTED_DURING_OR_AFTER_REV44R2\n'
        )
        handle.write(
            'R42_SEMANTIC_CHANGE_PROVEN=NO\n'
        )
        handle.write(
            'R42_REMAINS_HISTORICAL_SOURCE_ONLY=YES\n'
        )
        handle.write(
            '\n'
        )
        handle.write(
            'NEXT_STEP=CREATE_20CPU_SHORT_LOAD_PATH_'
            'VERIFICATION_BRANCH_FROM_FROZEN_R44\n'
        )
        handle.write(
            'FORMAL_5S_SOLVE_AUTHORIZED=NO\n'
        )
    finally:
        handle.close()

    outputs = (
        MODEL_AUDIT,
        WARNING_AUDIT,
        FREEZE_MANIFEST,
    )

    handle = open(
        EVIDENCE,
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
            'R44_TARGET_CAE=%s\n' %
            TARGET_R44_CAE
        )
        handle.write(
            'R44_TARGET_SHA256=%s\n' %
            identity_after[
                'r44_sha256'
            ]
        )
        handle.write(
            'R42_SOURCE_CAE=%s\n' %
            SOURCE_R42_CAE
        )
        handle.write(
            'R42_CURRENT_SHA256=%s\n' %
            identity_after[
                'r42_sha256'
            ]
        )
        handle.write(
            'R42_FILE_IDENTITY_STATUS=DRIFTED\n'
        )

        for path in outputs:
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
        'R44_FREEZE_MANIFEST='
        'R44_SEMANTIC:PASS|'
        'R44_DATACHECK:PASS|'
        'R44_SHA256:%s|'
        'R42_FILE_IDENTITY:DRIFTED|'
        'R42_SEMANTIC_CHANGE_PROVEN:NO|PASS:YES' %
        identity_after[
            'r44_sha256'
        ]
    )


def header():
    print(
        'UCFT_V3R2_CAE_R44_READ_ONLY_FREEZE_AND_'
        'SOURCE_DRIFT_REGISTER_REV44R3_BEGIN'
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
        'ACTIVE_AUTHORITY_CANDIDATE=R44_CAE_MODEL'
    )
    print(
        'TARGET_R44_CAE=%s' %
        TARGET_R44_CAE
    )
    print(
        'TARGET_R44_MODEL=%s' %
        TARGET_R44_MODEL
    )
    print(
        'SOURCE_R42_CAE=%s' %
        SOURCE_R42_CAE
    )
    print(
        'READ_ONLY_AUDIT=YES'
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
    print(
        'DIRECT_INP_EDIT=NO'
    )
    print(
        'KEYWORD_EDIT_PERFORMED=NO'
    )


def main():
    header()
    passed = False

    try:
        source_guard()
        identity_before = preflight()
        audit_target_model()
        audit_dat()
        identity_after = verify_target_unchanged(
            identity_before
        )
        write_freeze(
            identity_before,
            identity_after,
        )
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
            'UCFT_V3R2_CAE_R44_FREEZE_REV44R3=PASS'
        )
        print(
            'FREEZE_MANIFEST=%s' %
            FREEZE_MANIFEST
        )
        print(
            'MODEL_AUDIT=%s' %
            MODEL_AUDIT
        )
        print(
            'WARNING_AUDIT=%s' %
            WARNING_AUDIT
        )
        print(
            'EVIDENCE=%s' %
            EVIDENCE
        )
        print(
            'NEXT_STEP=20CPU_SHORT_LOAD_PATH_VERIFICATION_BRANCH'
        )
    else:
        print(
            'UCFT_V3R2_CAE_R44_FREEZE_REV44R3=FAILED_SAFE'
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_READ_STAGE'
        )

    print(
        'R44_CAE_MODIFIED=NO'
    )
    print(
        'R44_MODEL_MODIFIED=NO'
    )
    print(
        'JOB_ACTION_PERFORMED=NO'
    )
    print(
        'MDB_SAVED=NO'
    )
    print(
        'FORMAL_SOLVE_SUBMITTED=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

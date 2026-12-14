# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
import ast
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_V3R2_CAE_R42_READ_ONLY_MODEL_AND_'
    'WARNING_AUDIT_REV43.py'
)
SCRIPT_REVISION = 43
SCRIPT_BUILD_MARKER = (
    'UCFT_CAE_R42_READ_ONLY_MODEL_OBJECT_'
    'AND_99_WARNING_CLASSIFICATION'
)

WORKING_DIRECTORY = r'C:\03SCI\abaqus-UCFT test'
TARGET_CAE_PATH = os.path.join(
    WORKING_DIRECTORY,
    'GS_boundary_CAE_NATIVE_R42.cae',
)
TARGET_MODEL_NAME = (
    'UCFT_PARAMETRIC_FULL_MECHANISM_DEMO_V3R2_CAE_R42'
)
DATA_CHECK_JOB_NAME = 'UCFT_V3R2_CAE_R42_DC'

DAT_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '.dat',
)
MSG_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '.msg',
)

EXPECTED_TARGET_CAE_SIZE = 90177536
EXPECTED_CPUS = 20
EXPECTED_DOMAINS = 20
EXPECTED_DAT_ERRORS = 0
EXPECTED_DAT_WARNINGS = 99

OLD_COUPLINGS = (
    'COUP_RP_LOAD_TO_GS_MIDLINE',
    'COUP_RP_FIX_TO_GS_MIDLINE',
)
OLD_RP_BCS = (
    'BC_RP_FIX_ALL',
    'BC_RP_LOAD_GUIDE',
    'BC_RP_LOAD_U3',
)
NEW_GS_BCS = (
    'BC_GS_FIX_MIDLINE_CAER42',
    'BC_GS_LOAD_GUIDE_CAER42',
    'BC_GS_LOAD_U3_CAER42',
)
GS_NODE_SETS = (
    'SET_GS_FIX_MIDLINE_CAER42',
    'SET_GS_LOAD_MIDLINE_CAER42',
)
EXPECTED_GS_SET_NODE_COUNT = 257

OLD_SHELL_CONTACTS = (
    'CONTACT_SHELL_UHPC_X_NEG',
    'CONTACT_SHELL_UHPC_X_POS',
    'CONTACT_SHELL_UHPC_Y_NEG',
    'CONTACT_SHELL_UHPC_Y_POS',
)
GENERAL_CONTACT_NAME = 'GC_SHELL_UHPC_CAER42'
PIN_CONTACT_PREFIX = 'CONTACT_PIN_HOLE_'
EXPECTED_PIN_CONTACTS = 12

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
    'F_OUTPUT_CAER42',
)
EXPECTED_HISTORY_OUTPUTS = (
    'H_ENERGY_CAER42',
)

MODEL_AUDIT_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '_REV43_model_audit.txt',
)
WARNING_AUDIT_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '_REV43_warning_extract.txt',
)
SUMMARY_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '_REV43_summary.txt',
)
EVIDENCE_PATH = os.path.join(
    WORKING_DIRECTORY,
    DATA_CHECK_JOB_NAME + '_REV43.evidence.sha256.txt',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'


class AuditError(Exception):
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
    raise AuditError(
        message
    )


def require(condition, message):
    if not condition:
        fail(
            message
        )


def context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT

    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def keys(repository):
    result = list(
        repository.keys()
    )
    result.sort()

    return tuple(
        result
    )


def normalized(path):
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


def file_sha256(path):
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


def safe_get(value, attribute_name):
    try:
        return getattr(
            value,
            attribute_name
        )
    except Exception:
        return '<NOT_EXPOSED>'


def source_guard():
    context(
        'SOURCE_GUARD',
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
            'SCRIPT_NOT_FOUND:%s' %
            source_path
        ),
    )

    tree = ast.parse(
        read_text(
            source_path
        ),
        filename=source_path,
    )

    forbidden_calls = set(
        (
            'submit',
            'waitForCompletion',
            'save',
            'saveAs',
            'writeInput',
            'JobFromInputFile',
        )
    )
    forbidden_attribute = (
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

            if call_name in forbidden_calls:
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
                node.attr ==
                forbidden_attribute):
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
        ) ==
        0,
        (
            'FORBIDDEN_CALLS:%s' %
            text(
                found_calls
            )
        ),
    )
    require(
        len(
            found_attributes
        ) ==
        0,
        (
            'FORBIDDEN_KEYWORD_ACCESS:%s' %
            text(
                found_attributes
            )
        ),
    )

    print(
        'SOURCE_GUARD='
        'AST:PASS|MUTATING_CALLS:0|'
        'JOB_ACTION_CALLS:0|KEYWORD_ACCESS:0|PASS:YES'
    )


def preflight():
    context(
        'PREFLIGHT',
        TARGET_CAE_PATH,
    )

    require(
        normalized(
            mdb.pathName
        ) ==
        normalized(
            TARGET_CAE_PATH
        ),
        (
            'ACTIVE_CAE_PATH_MISMATCH:'
            'EXPECTED=%s|ACTUAL=%s' % (
                TARGET_CAE_PATH,
                mdb.pathName,
            )
        ),
    )
    require(
        os.path.isfile(
            TARGET_CAE_PATH
        ),
        (
            'TARGET_CAE_NOT_FOUND:%s' %
            TARGET_CAE_PATH
        ),
    )
    require(
        os.path.getsize(
            TARGET_CAE_PATH
        ) ==
        EXPECTED_TARGET_CAE_SIZE,
        (
            'TARGET_CAE_SIZE_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_TARGET_CAE_SIZE,
                os.path.getsize(
                    TARGET_CAE_PATH
                ),
            )
        ),
    )
    require(
        TARGET_MODEL_NAME in
        keys(
            mdb.models
        ),
        (
            'TARGET_MODEL_NOT_FOUND:%s' %
            TARGET_MODEL_NAME
        ),
    )
    require(
        DATA_CHECK_JOB_NAME in
        keys(
            mdb.jobs
        ),
        (
            'MODEL_JOB_NOT_FOUND:%s' %
            DATA_CHECK_JOB_NAME
        ),
    )
    require(
        os.path.isfile(
            DAT_PATH
        ),
        (
            'DAT_NOT_FOUND:%s' %
            DAT_PATH
        ),
    )

    for output_path in (
            MODEL_AUDIT_PATH,
            WARNING_AUDIT_PATH,
            SUMMARY_PATH,
            EVIDENCE_PATH):
        require(
            not os.path.exists(
                output_path
            ),
            (
                'OUTPUT_ALREADY_EXISTS:%s' %
                output_path
            ),
        )

    os.chdir(
        WORKING_DIRECTORY
    )

    return {
        'sha256': file_sha256(
            TARGET_CAE_PATH
        ),
        'mtime': os.path.getmtime(
            TARGET_CAE_PATH
        ),
    }


def model_audit():
    context(
        'MODEL_AUDIT',
        TARGET_MODEL_NAME,
    )

    model = mdb.models[
        TARGET_MODEL_NAME
    ]
    assembly = model.rootAssembly
    job = mdb.jobs[
        DATA_CHECK_JOB_NAME
    ]

    require(
        len(
            model.constraints
        ) ==
        EXPECTED_COUNTS[
            'constraints'
        ],
        (
            'CONSTRAINT_COUNT:%d' %
            len(
                model.constraints
            )
        ),
    )

    for name in OLD_COUPLINGS:
        require(
            name not in
            keys(
                model.constraints
            ),
            (
                'OLD_COUPLING_PRESENT:%s' %
                name
            ),
        )

    require(
        len(
            model.boundaryConditions
        ) ==
        EXPECTED_COUNTS[
            'bcs'
        ],
        (
            'BC_COUNT:%d' %
            len(
                model.boundaryConditions
            )
        ),
    )

    for name in OLD_RP_BCS:
        require(
            name not in
            keys(
                model.boundaryConditions
            ),
            (
                'OLD_RP_BC_PRESENT:%s' %
                name
            ),
        )

    for name in NEW_GS_BCS:
        require(
            name in
            keys(
                model.boundaryConditions
            ),
            (
                'NEW_GS_BC_MISSING:%s' %
                name
            ),
        )

    for name in GS_NODE_SETS:
        require(
            name in
            keys(
                assembly.sets
            ),
            (
                'GS_NODE_SET_MISSING:%s' %
                name
            ),
        )
        require(
            len(
                assembly.sets[
                    name
                ].nodes
            ) ==
            EXPECTED_GS_SET_NODE_COUNT,
            (
                'GS_NODE_SET_COUNT:'
                'SET=%s|ACTUAL=%d' % (
                    name,
                    len(
                        assembly.sets[
                            name
                        ].nodes
                    ),
                )
            ),
        )

    require(
        len(
            model.interactions
        ) ==
        EXPECTED_COUNTS[
            'interactions'
        ],
        (
            'INTERACTION_COUNT:%d' %
            len(
                model.interactions
            )
        ),
    )

    for name in OLD_SHELL_CONTACTS:
        require(
            name not in
            keys(
                model.interactions
            ),
            (
                'OLD_SHELL_CONTACT_PRESENT:%s' %
                name
            ),
        )

    require(
        GENERAL_CONTACT_NAME in
        keys(
            model.interactions
        ),
        'GENERAL_CONTACT_MISSING',
    )

    pin_count = 0

    for name in keys(
            model.interactions):
        if name.startswith(
                PIN_CONTACT_PREFIX):
            pin_count += 1

    require(
        pin_count ==
        EXPECTED_PIN_CONTACTS,
        (
            'PIN_CONTACT_COUNT:%d' %
            pin_count
        ),
    )

    require(
        keys(
            model.fieldOutputRequests
        ) ==
        EXPECTED_FIELD_OUTPUTS,
        (
            'FIELD_OUTPUTS:%s' %
            text(
                keys(
                    model.fieldOutputRequests
                )
            )
        ),
    )
    require(
        keys(
            model.historyOutputRequests
        ) ==
        EXPECTED_HISTORY_OUTPUTS,
        (
            'HISTORY_OUTPUTS:%s' %
            text(
                keys(
                    model.historyOutputRequests
                )
            )
        ),
    )

    require(
        len(
            assembly.instances
        ) ==
        EXPECTED_COUNTS[
            'instances'
        ],
        (
            'INSTANCE_COUNT:%d' %
            len(
                assembly.instances
            )
        ),
    )
    require(
        len(
            assembly.referencePoints
        ) ==
        EXPECTED_COUNTS[
            'reference_points'
        ],
        (
            'RP_COUNT:%d' %
            len(
                assembly.referencePoints
            )
        ),
    )
    require(
        len(
            model.steps
        ) ==
        EXPECTED_COUNTS[
            'steps'
        ],
        (
            'STEP_COUNT:%d' %
            len(
                model.steps
            )
        ),
    )
    require(
        len(
            model.loads
        ) ==
        EXPECTED_COUNTS[
            'loads'
        ],
        (
            'LOAD_COUNT:%d' %
            len(
                model.loads
            )
        ),
    )

    require(
        int(
            job.numCpus
        ) ==
        EXPECTED_CPUS,
        (
            'JOB_CPUS:%s' %
            text(
                job.numCpus
            )
        ),
    )
    require(
        int(
            job.numDomains
        ) ==
        EXPECTED_DOMAINS,
        (
            'JOB_DOMAINS:%s' %
            text(
                job.numDomains
            )
        ),
    )
    require(
        job.parallelizationMethodExplicit ==
        DOMAIN,
        (
            'JOB_PARALLELIZATION:%s' %
            text(
                job.parallelizationMethodExplicit
            )
        ),
    )

    handle = open(
        MODEL_AUDIT_PATH,
        'w',
    )

    try:
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'TARGET_CAE=%s\n' %
            TARGET_CAE_PATH
        )
        handle.write(
            'TARGET_MODEL=%s\n' %
            TARGET_MODEL_NAME
        )
        handle.write(
            'CONSTRAINT_COUNT=%d\n' %
            len(
                model.constraints
            )
        )
        handle.write(
            'OLD_COUPLINGS_PRESENT=NO\n'
        )
        handle.write(
            'BC_COUNT=%d\n' %
            len(
                model.boundaryConditions
            )
        )
        handle.write(
            'OLD_RP_BCS_PRESENT=NO\n'
        )
        handle.write(
            'NEW_GS_BCS_PRESENT=YES\n'
        )

        for name in GS_NODE_SETS:
            handle.write(
                'GS_NODE_SET=%s|NODE_COUNT=%d\n' % (
                    name,
                    len(
                        assembly.sets[
                            name
                        ].nodes
                    ),
                )
            )

        for name in NEW_GS_BCS:
            bc = model.boundaryConditions[
                name
            ]
            region = safe_get(
                bc,
                'region'
            )
            handle.write(
                'BC=%s|TYPE=%s|REGION_NAME=%s|'
                'REGION_SETNAME=%s|REGION_REPR=%s\n' % (
                    name,
                    bc.__class__.__name__,
                    text(
                        safe_get(
                            region,
                            'name'
                        )
                    ),
                    text(
                        safe_get(
                            region,
                            'setName'
                        )
                    ),
                    text(
                        region
                    ),
                )
            )

        interaction = model.interactions[
            GENERAL_CONTACT_NAME
        ]
        handle.write(
            'INTERACTION_COUNT=%d\n' %
            len(
                model.interactions
            )
        )
        handle.write(
            'GENERAL_CONTACT_NAME=%s\n' %
            GENERAL_CONTACT_NAME
        )
        handle.write(
            'GENERAL_CONTACT_TYPE=%s\n' %
            interaction.__class__.__name__
        )
        handle.write(
            'GENERAL_CONTACT_INCLUDED_PAIRS=%s\n' %
            text(
                safe_get(
                    interaction,
                    'includedPairs'
                )
            )
        )
        handle.write(
            'GENERAL_CONTACT_PROPERTY_ASSIGNMENTS=%s\n' %
            text(
                safe_get(
                    interaction,
                    'contactPropertyAssignments'
                )
            )
        )
        handle.write(
            'PIN_CONTACT_COUNT=%d\n' %
            pin_count
        )
        handle.write(
            'FIELD_OUTPUTS=%s\n' %
            text(
                keys(
                    model.fieldOutputRequests
                )
            )
        )
        handle.write(
            'HISTORY_OUTPUTS=%s\n' %
            text(
                keys(
                    model.historyOutputRequests
                )
            )
        )
        handle.write(
            'JOB_NAME=%s\n' %
            DATA_CHECK_JOB_NAME
        )
        handle.write(
            'JOB_STATUS=%s\n' %
            text(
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
            'JOB_PARALLELIZATION=%s\n' %
            text(
                job.parallelizationMethodExplicit
            )
        )
    finally:
        handle.close()

    print(
        'MODEL_AUDIT='
        'CONSTRAINTS:67|BCS:27|GS_NODE_SETS:2X257|'
        'INTERACTIONS:13|GENERAL_CONTACT:1|'
        'PIN_CONTACTS:12|OUTPUT_REQUESTS:2|'
        'JOB_CPUS:20|JOB_DOMAINS:20|'
        'PARALLELIZATION:DOMAIN|PASS:YES'
    )


def extract_warning_blocks(lines, source_name):
    result = []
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
            14,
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

        block_lines = []

        for line_index in range(
                start,
                end):
            block_lines.append(
                (
                    line_index +
                    1,
                    lines[
                        line_index
                    ].rstrip(
                        '\r\n'
                    ),
                )
            )

        result.append(
            {
                'source': source_name,
                'start_line': start + 1,
                'lines': tuple(
                    block_lines
                ),
                'text': '\n'.join(
                    line
                    for unused_number, line
                    in block_lines
                ),
            }
        )

        index = end

    return result


def classify_warning(value):
    upper = value.upper()

    critical = (
        (
            'CONSTRAINT_CONFLICT',
            (
                'OVERCONSTRAINT',
                'OVER-CONSTRAINT',
                'CONSTRAINT HAS BEEN REMOVED',
                'CONSTRAINT IS IGNORED',
                'NOT ENFORCED',
                'REDUNDANT CONSTRAINT',
            ),
        ),
        (
            'UNRESOLVED_CONTACT',
            (
                'UNRESOLVED INITIAL CONTACT OVERCLOSURE',
                'PENETRATIONS REMAINING',
            ),
        ),
        (
            'ELEMENT_MESH_FAILURE',
            (
                'NEGATIVE VOLUME',
                'EXCESSIVE DISTORTION',
                'ZERO OR NEGATIVE',
                'BADLY SHAPED',
            ),
        ),
        (
            'MASS_SCALING',
            (
                'MASS SCALING',
                'ADDED MASS',
            ),
        ),
        (
            'SECTION_MATERIAL',
            (
                'HAS NO SECTION',
                'HAS NO MATERIAL',
                'MISSING MATERIAL',
                'MISSING SECTION',
            ),
        ),
        (
            'PARALLEL_DOMAIN',
            (
                'SURFACES WITH SHELL OFFSETS CANNOT BE USED',
                'MULTIPLE DOMAINS',
                'DOMAIN DECOMPOSITION FAILED',
            ),
        ),
    )

    expected = (
        (
            'TIE_THICKNESS_PROJECTION',
            (
                'SLAVE NODES INVOLVED IN *TIE',
                'WITHIN COMBINED MASTER AND SLAVE THICKNESS',
            ),
        ),
        (
            'STRAIN_FREE_CONTACT_ADJUSTMENT',
            (
                'STRAIN-FREE ADJUSTMENT',
                'STRAIN FREE ADJUSTMENT',
            ),
        ),
        (
            'DISPLACEMENT_JUMP_NOTE',
            (
                'JUMPS IN DISPLACEMENTS ACROSS STEPS ARE IGNORED',
            ),
        ),
        (
            'CONTACT_INITIALIZATION',
            (
                'INITIAL CONTACT',
                'INITIAL OVERCLOSURE',
            ),
        ),
    )

    for category, tokens in critical:
        for token in tokens:
            if token in upper:
                return (
                    category,
                    'CRITICAL_REVIEW',
                )

    for category, tokens in expected:
        for token in tokens:
            if token in upper:
                return (
                    category,
                    'EXPECTED_OR_INFORMATIONAL',
                )

    return (
        'UNCLASSIFIED',
        'MANUAL_REVIEW',
    )


def warning_audit():
    context(
        'WARNING_AUDIT',
        DAT_PATH,
    )

    dat_lines = read_lines(
        DAT_PATH
    )
    msg_lines = (
        read_lines(
            MSG_PATH
        )
        if os.path.isfile(
            MSG_PATH
        )
        else []
    )

    dat_upper = ''.join(
        dat_lines
    ).upper()
    dat_errors = dat_upper.count(
        '***ERROR'
    )
    dat_warnings = dat_upper.count(
        '***WARNING'
    )

    require(
        dat_errors ==
        EXPECTED_DAT_ERRORS,
        (
            'DAT_ERROR_COUNT:%d' %
            dat_errors
        ),
    )
    require(
        dat_warnings ==
        EXPECTED_DAT_WARNINGS,
        (
            'DAT_WARNING_COUNT:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_DAT_WARNINGS,
                dat_warnings,
            )
        ),
    )

    blocks = extract_warning_blocks(
        dat_lines,
        'DAT',
    )
    blocks.extend(
        extract_warning_blocks(
            msg_lines,
            'MSG',
        )
    )

    category_counts = {}
    critical_count = 0
    unclassified_count = 0

    for block in blocks:
        category, severity = classify_warning(
            block[
                'text'
            ]
        )
        block[
            'category'
        ] = category
        block[
            'severity'
        ] = severity

        if category not in category_counts:
            category_counts[
                category
            ] = 0

        category_counts[
            category
        ] += 1

        if severity == 'CRITICAL_REVIEW':
            critical_count += 1

        if category == 'UNCLASSIFIED':
            unclassified_count += 1

    handle = open(
        WARNING_AUDIT_PATH,
        'w',
    )

    try:
        handle.write(
            'DAT_ERROR_COUNT=%d\n' %
            dat_errors
        )
        handle.write(
            'DAT_WARNING_COUNT=%d\n' %
            dat_warnings
        )
        handle.write(
            'EXTRACTED_WARNING_BLOCK_COUNT=%d\n' %
            len(
                blocks
            )
        )
        handle.write(
            'CRITICAL_WARNING_COUNT=%d\n' %
            critical_count
        )
        handle.write(
            'UNCLASSIFIED_WARNING_COUNT=%d\n' %
            unclassified_count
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
                'SOURCE=%s\n' %
                block[
                    'source'
                ]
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
                'SEVERITY=%s\n' %
                block[
                    'severity'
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

    if critical_count > 0:
        decision = (
            'CRITICAL_WARNING_REVIEW_REQUIRED'
        )
    elif unclassified_count > 0:
        decision = (
            'UNCLASSIFIED_WARNING_REVIEW_REQUIRED'
        )
    else:
        decision = (
            'READY_FOR_20CPU_SHORT_VERIFICATION_SOLVE'
        )

    print(
        'WARNING_AUDIT='
        'DAT_ERRORS:%d|DAT_WARNINGS:%d|'
        'BLOCKS:%d|CRITICAL:%d|UNCLASSIFIED:%d|'
        'DECISION:%s|PASS:YES' % (
            dat_errors,
            dat_warnings,
            len(
                blocks
            ),
            critical_count,
            unclassified_count,
            decision,
        )
    )

    return {
        'dat_errors': dat_errors,
        'dat_warnings': dat_warnings,
        'blocks': len(
            blocks
        ),
        'critical': critical_count,
        'unclassified': unclassified_count,
        'decision': decision,
    }


def finalize(identity_before, warning_result):
    context(
        'FINAL_READ_ONLY_CHECK',
        TARGET_CAE_PATH,
    )

    identity_after = {
        'sha256': file_sha256(
            TARGET_CAE_PATH
        ),
        'mtime': os.path.getmtime(
            TARGET_CAE_PATH
        ),
    }

    require(
        identity_after[
            'sha256'
        ] ==
        identity_before[
            'sha256'
        ],
        'TARGET_CAE_SHA256_CHANGED',
    )
    require(
        identity_after[
            'mtime'
        ] ==
        identity_before[
            'mtime'
        ],
        'TARGET_CAE_MTIME_CHANGED',
    )

    handle = open(
        SUMMARY_PATH,
        'w',
    )

    try:
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'TARGET_CAE=%s\n' %
            TARGET_CAE_PATH
        )
        handle.write(
            'TARGET_MODEL=%s\n' %
            TARGET_MODEL_NAME
        )
        handle.write(
            'MODEL_AUDIT=PASS\n'
        )
        handle.write(
            'DAT_ERROR_COUNT=%d\n' %
            warning_result[
                'dat_errors'
            ]
        )
        handle.write(
            'DAT_WARNING_COUNT=%d\n' %
            warning_result[
                'dat_warnings'
            ]
        )
        handle.write(
            'CRITICAL_WARNING_COUNT=%d\n' %
            warning_result[
                'critical'
            ]
        )
        handle.write(
            'UNCLASSIFIED_WARNING_COUNT=%d\n' %
            warning_result[
                'unclassified'
            ]
        )
        handle.write(
            'NEXT_DECISION=%s\n' %
            warning_result[
                'decision'
            ]
        )
        handle.write(
            'CAE_SHA256_BEFORE=%s\n' %
            identity_before[
                'sha256'
            ]
        )
        handle.write(
            'CAE_SHA256_AFTER=%s\n' %
            identity_after[
                'sha256'
            ]
        )
        handle.write(
            'CAE_MODIFIED=NO\n'
        )
        handle.write(
            'MODEL_MODIFIED=NO\n'
        )
        handle.write(
            'JOB_ACTION_PERFORMED=NO\n'
        )
    finally:
        handle.close()

    outputs = (
        MODEL_AUDIT_PATH,
        WARNING_AUDIT_PATH,
        SUMMARY_PATH,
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
            'TARGET_CAE_SHA256=%s\n' %
            identity_after[
                'sha256'
            ]
        )

        for output_path in outputs:
            handle.write(
                'OUTPUT=%s|SIZE=%d|SHA256=%s\n' % (
                    output_path,
                    os.path.getsize(
                        output_path
                    ),
                    file_sha256(
                        output_path
                    ),
                )
            )
    finally:
        handle.close()

    print(
        'READ_ONLY_IDENTITY='
        'CAE_SHA256:UNCHANGED|CAE_MTIME:UNCHANGED|PASS:YES'
    )
    print(
        'NEXT_DECISION=%s' %
        warning_result[
            'decision'
        ]
    )


def header():
    print(
        'UCFT_V3R2_CAE_R42_READ_ONLY_MODEL_AND_'
        'WARNING_AUDIT_REV43_BEGIN'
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
        'TARGET_CAE=%s' %
        TARGET_CAE_PATH
    )
    print(
        'TARGET_MODEL=%s' %
        TARGET_MODEL_NAME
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
    warning_result = None

    try:
        source_guard()
        identity_before = preflight()
        model_audit()
        warning_result = warning_audit()
        finalize(
            identity_before,
            warning_result,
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
            text(
                exception
            )
        )
        traceback.print_exc()

    if passed:
        print(
            'UCFT_V3R2_CAE_R42_READ_ONLY_AUDIT_REV43=PASS'
        )
        print(
            'MODEL_AUDIT_PATH=%s' %
            MODEL_AUDIT_PATH
        )
        print(
            'WARNING_AUDIT_PATH=%s' %
            WARNING_AUDIT_PATH
        )
        print(
            'SUMMARY_PATH=%s' %
            SUMMARY_PATH
        )
        print(
            'EVIDENCE_PATH=%s' %
            EVIDENCE_PATH
        )
        print(
            'NEXT_DECISION=%s' %
            warning_result[
                'decision'
            ]
        )
    else:
        print(
            'UCFT_V3R2_CAE_R42_READ_ONLY_AUDIT_REV43=FAILED_SAFE'
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_READ_STAGE'
        )

    print(
        'CAE_MODIFIED=NO'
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

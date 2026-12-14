# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
from odbAccess import openOdb

import ast
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_R57_REBUILD_GS_COUPLINGS_WITH_PERSISTENT_NAMED_SETS_'
    'DATACHECK_SHORTSOLVE_20CPU_REV58.py'
)
SCRIPT_REVISION = 58
SCRIPT_BUILD_MARKER = (
    'UCFT_SOURCE_NATIVE_COUPLING_METHOD_'
    'DIRECT_ASSEMBLY_NAMED_SET_ARGUMENT_'
    'NO_REGIONTOOLSET_TEMPORARY_PICKEDSET_'
    'BH005_DATACHECK_AND_0P1S_EXPLICIT_VERIFICATION'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'
ACTIVE_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_AR2_BASIC_RP_'
    'ALL6_TRUNCVERIFY_R50.cae',
)

SOURCE_MODEL = (
    'UCFT_BH_005_AR2_EDGE_RP_SOURCE5DOF_'
    'SOURCE_TIES_TRUNC_R57'
)
TARGET_MODEL = (
    'UCFT_BH005_R58_SOURCE_NAMEDSET_COUPLING'
)

OLD_LOAD_COUPLING = (
    'COUP_RP_LOAD_TO_GS_NODE_REGION_R49R1'
)
OLD_FIX_COUPLING = (
    'COUP_RP_FIX_TO_GS_NODE_REGION_R49R1'
)

NEW_LOAD_COUPLING = (
    'COUP_RP_LOAD_TO_GS_MIDLINE_R58'
)
NEW_FIX_COUPLING = (
    'COUP_RP_FIX_TO_GS_MIDLINE_R58'
)

LOAD_RP_SET = 'RP_LOAD_GS_R49R1'
FIX_RP_SET = 'RP_FIX_GS_R49R1'
LOAD_MIDLINE_SET = 'SET_GS_LOAD_MIDLINE_R49R1'
FIX_MIDLINE_SET = 'SET_GS_FIX_MIDLINE_R49R1'

CORE_LOAD_SET = 'SET_CORE_LOAD_END_R50'
CORE_FIX_SET = 'SET_CORE_FIX_END_R50'

GS_UHPC_TIES = (
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
)

FORBIDDEN_EXTRA_GS_STEEL_TIES = (
    'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
    'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
    'TIE_LOAD_STEEL_END_TO_GS_PERIMETER_R51R1',
    'TIE_FIX_STEEL_END_TO_GS_PERIMETER_R51R1',
)

STEP_NAME = 'Step-1'
EXPECTED_STEP_TIME = 0.1
EXPECTED_LOAD_RP_U3 = 0.001164288

NUM_CPUS = 20
NUM_DOMAINS = 20

DATA_CHECK_JOB = 'UCFT_BH005_R58_NAMEDSET_DC'
SHORT_JOB = 'UCFT_BH005_R58_NAMEDSET_SV'

SUMMARY_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R58_NAMEDSET_COUPLING_SUMMARY.txt',
)
DATA_CHECK_REPORT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R58_NAMEDSET_DATACHECK_REPORT.txt',
)
SHORT_REPORT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R58_NAMEDSET_SHORTSOLVE_REPORT.txt',
)
INPUT_COUPLING_REPORT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R58_INPUT_COUPLING_AUDIT.txt',
)
EVIDENCE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R58.evidence.sha256.txt',
)

FINAL_TIME_TOL = 1.0e-7
RP_TARGET_TOL = 5.0e-6
MIDLINE_FOLLOW_TOL = 5.0e-6
CORE_TRANSFER_MIN = 0.50
REACTION_MIN = 1.0e-6

EXPECTED_CONSTRAINT_COUNT = 7
EXPECTED_PART_COUNT = 3
EXPECTED_INSTANCE_COUNT = 4
EXPECTED_BC_COUNT = 5
EXPECTED_RP_COUNT = 2
EXPECTED_MIDLINE_NODE_COUNT = 41

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT = 'NONE'


class ControlledError(Exception):
    pass


def set_context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT
    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def require(condition, message):
    if not condition:
        raise ControlledError(message)


def repo_keys(repository):
    values = list(repository.keys())
    values.sort()
    return tuple(values)


def norm_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(path)
        )
    )


def as_text(value):
    try:
        unicode_type = unicode
    except NameError:
        unicode_type = str

    try:
        if isinstance(value, unicode_type):
            return value.encode('utf-8')
        return str(value)
    except Exception:
        return repr(value)


def to_utf8(value):
    try:
        unicode_type = unicode
    except NameError:
        unicode_type = str

    if isinstance(value, unicode_type):
        return value.encode('utf-8')

    if isinstance(value, str):
        return value

    return unicode_type(value).encode('utf-8')


def write_text(path, text):
    set_context('WRITE_OUTPUT', path)

    require(
        not os.path.exists(path),
        'OUTPUT_ALREADY_EXISTS:%s' % path,
    )

    handle = open(path, 'wb')

    try:
        handle.write(to_utf8(text))
    finally:
        handle.close()


def read_text(path):
    handle = open(path, 'rb')

    try:
        raw = handle.read()
    finally:
        handle.close()

    for encoding in ('utf-8', 'mbcs', 'latin-1'):
        try:
            return raw.decode(encoding)
        except Exception:
            pass

    return raw.decode('latin-1', 'replace')


def sha256_file(path):
    digest = hashlib.sha256()
    handle = open(path, 'rb')

    try:
        while True:
            block = handle.read(1024 * 1024)

            if not block:
                break

            digest.update(block)
    finally:
        handle.close()

    return digest.hexdigest()


def file_identity(path):
    if not os.path.isfile(path):
        return {
            'present': False,
            'size': -1,
            'sha256': 'MISSING',
        }

    return {
        'present': True,
        'size': os.path.getsize(path),
        'sha256': sha256_file(path),
    }


def source_guard():
    set_context('SOURCE_GUARD', SCRIPT_NAME)

    path = os.path.join(
        WORK_DIR,
        SCRIPT_NAME,
    )

    require(
        os.path.isfile(path),
        'SCRIPT_NOT_FOUND_IN_WORK_DIR:%s' % path,
    )

    handle = open(path, 'rb')

    try:
        source_bytes = handle.read()
    finally:
        handle.close()

    tree = ast.parse(
        source_bytes,
        filename=path,
    )

    forbidden = (
        'openMdb',
        'saveAs',
        'JobFromInputFile',
        'writeInput',
        'ModelFromInputFile',
        'synchVersions',
        'Surface',
        'Set',
        'Tie',
        'EmbeddedRegion',
        'StaticStep',
        'ExplicitDynamicsStep',
        'regionToolset',
    )

    counts = {
        'Model': 0,
        'Coupling': 0,
        'Job': 0,
        'submit': 0,
        'openOdb': 0,
        'save': 0,
    }
    bad = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = None

            if isinstance(node.func, ast.Name):
                name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                name = node.func.attr

            if name in forbidden:
                bad.append(
                    (node.lineno, name)
                )

            if name in counts:
                counts[name] += 1

    require(
        not bad,
        'FORBIDDEN_CALLS:%s' % as_text(bad),
    )
    require(
        counts['Model'] == 1,
        'MODEL_COPY_CALL_COUNT_NOT_ONE',
    )
    require(
        counts['Coupling'] == 1,
        'COUPLING_CALLSITE_COUNT_NOT_ONE',
    )
    require(
        counts['Job'] == 1,
        'JOB_CALLSITE_COUNT_NOT_ONE',
    )
    require(
        counts['submit'] == 2,
        'SUBMIT_CALLSITE_COUNT_NOT_TWO',
    )
    require(
        counts['openOdb'] == 1,
        'OPENODB_CALL_COUNT_NOT_ONE',
    )
    require(
        counts['save'] == 1,
        'MDB_SAVE_CALL_COUNT_NOT_ONE',
    )

    require(
        b'regionToolset.Region' not in source_bytes,
        'TEMPORARY_REGION_ROUTE_PRESENT',
    )
    require(
        b'surface=assembly.sets[' in source_bytes,
        'DIRECT_NAMED_SET_SURFACE_ROUTE_MISSING',
    )

    print(
        'SOURCE_GUARD='
        'MODEL_COPY:1|COUPLING_CALLSITE:1|'
        'DIRECT_NAMED_SET_SURFACE:YES|'
        'REGIONTOOLSET_REGION:NO|'
        'TIE_CREATE:NO|SET_CREATE:NO|SURFACE_CREATE:NO|'
        'JOB_CALLSITE:1|SUBMIT_CALLSITES:2|'
        'JOB_FROM_INPUT_FILE:NO|WRITE_INPUT:NO|'
        'KEYWORDBLOCK:NO|PASS:YES'
    )


def audit_source_model():
    set_context(
        'AUDIT_SOURCE_MODEL',
        SOURCE_MODEL,
    )

    model = mdb.models[SOURCE_MODEL]
    assembly = model.rootAssembly
    constraint_names = repo_keys(
        model.constraints
    )
    set_names = repo_keys(assembly.sets)

    require(
        len(model.parts) == EXPECTED_PART_COUNT,
        'SOURCE_PART_COUNT_MISMATCH',
    )
    require(
        len(assembly.instances)
        == EXPECTED_INSTANCE_COUNT,
        'SOURCE_INSTANCE_COUNT_MISMATCH',
    )
    require(
        len(model.constraints)
        == EXPECTED_CONSTRAINT_COUNT,
        'SOURCE_CONSTRAINT_COUNT_MISMATCH',
    )
    require(
        len(model.boundaryConditions)
        == EXPECTED_BC_COUNT,
        'SOURCE_BC_COUNT_MISMATCH',
    )
    require(
        len(assembly.referencePoints)
        == EXPECTED_RP_COUNT,
        'SOURCE_RP_COUNT_MISMATCH',
    )

    for name in (
            OLD_LOAD_COUPLING,
            OLD_FIX_COUPLING):
        require(
            name in constraint_names,
            'OLD_COUPLING_MISSING:%s' % name,
        )

    for name in GS_UHPC_TIES:
        require(
            name in constraint_names,
            'GS_UHPC_TIE_MISSING:%s' % name,
        )

    for name in FORBIDDEN_EXTRA_GS_STEEL_TIES:
        require(
            name not in constraint_names,
            'FORBIDDEN_EXTRA_GS_TIE_PRESENT:%s' % name,
        )

    for name in (
            LOAD_RP_SET,
            FIX_RP_SET,
            LOAD_MIDLINE_SET,
            FIX_MIDLINE_SET,
            CORE_LOAD_SET,
            CORE_FIX_SET):
        require(
            name in set_names,
            'REQUIRED_SET_MISSING:%s' % name,
        )

    require(
        len(assembly.sets[LOAD_RP_SET].referencePoints)
        == 1,
        'LOAD_RP_SET_NOT_ONE_REFERENCE_POINT',
    )
    require(
        len(assembly.sets[FIX_RP_SET].referencePoints)
        == 1,
        'FIX_RP_SET_NOT_ONE_REFERENCE_POINT',
    )
    require(
        len(assembly.sets[LOAD_MIDLINE_SET].nodes)
        == EXPECTED_MIDLINE_NODE_COUNT,
        'LOAD_MIDLINE_NODE_COUNT_NOT_41',
    )
    require(
        len(assembly.sets[FIX_MIDLINE_SET].nodes)
        == EXPECTED_MIDLINE_NODE_COUNT,
        'FIX_MIDLINE_NODE_COUNT_NOT_41',
    )

    load_old = model.constraints[
        OLD_LOAD_COUPLING
    ]
    fix_old = model.constraints[
        OLD_FIX_COUPLING
    ]

    for coupling, label in (
            (load_old, 'LOAD'),
            (fix_old, 'FIX')):
        require(
            coupling.couplingType == KINEMATIC,
            '%s_OLD_COUPLING_NOT_KINEMATIC'
            % label,
        )
        require(
            coupling.u1 == ON,
            '%s_OLD_U1_NOT_ON' % label,
        )
        require(
            coupling.u2 == ON,
            '%s_OLD_U2_NOT_ON' % label,
        )
        require(
            coupling.u3 == ON,
            '%s_OLD_U3_NOT_ON' % label,
        )
        require(
            coupling.ur1 == OFF,
            '%s_OLD_UR1_NOT_OFF' % label,
        )
        require(
            coupling.ur2 == ON,
            '%s_OLD_UR2_NOT_ON' % label,
        )
        require(
            coupling.ur3 == ON,
            '%s_OLD_UR3_NOT_ON' % label,
        )

    require(
        abs(
            float(
                model.steps[STEP_NAME].timePeriod
            )
            - EXPECTED_STEP_TIME
        ) <= FINAL_TIME_TOL,
        'SOURCE_STEP_TIME_NOT_0P1',
    )

    print(
        'SOURCE_MODEL_AUDIT='
        'CONSTRAINTS:7|GS_UHPC_TIES:4|'
        'EXTRA_GS_STEEL_TIES:0|'
        'OLD_TEMP_REGION_COUPLINGS:2|'
        'LOAD_MIDLINE_NODES:41|FIX_MIDLINE_NODES:41|'
        'RP_SETS:2|STEP_TIME:0.1|PASS:YES'
    )


def create_named_set_coupling(
        model,
        name,
        rp_set_name,
        midline_set_name):

    assembly = model.rootAssembly

    model.Coupling(
        name=name,
        controlPoint=assembly.sets[
            rp_set_name
        ],
        surface=assembly.sets[
            midline_set_name
        ],
        influenceRadius=WHOLE_SURFACE,
        couplingType=KINEMATIC,
        weightingMethod=UNIFORM,
        adjust=OFF,
        localCsys=None,
        u1=ON,
        u2=ON,
        u3=ON,
        ur1=OFF,
        ur2=ON,
        ur3=ON,
    )


def build_target_model():
    set_context(
        'BUILD_TARGET_MODEL',
        TARGET_MODEL,
    )

    require(
        TARGET_MODEL not in repo_keys(mdb.models),
        'TARGET_MODEL_ALREADY_EXISTS',
    )

    mdb.Model(
        name=TARGET_MODEL,
        objectToCopy=mdb.models[SOURCE_MODEL],
    )

    model = mdb.models[TARGET_MODEL]

    del model.constraints[
        OLD_LOAD_COUPLING
    ]
    del model.constraints[
        OLD_FIX_COUPLING
    ]

    create_named_set_coupling(
        model,
        NEW_LOAD_COUPLING,
        LOAD_RP_SET,
        LOAD_MIDLINE_SET,
    )
    create_named_set_coupling(
        model,
        NEW_FIX_COUPLING,
        FIX_RP_SET,
        FIX_MIDLINE_SET,
    )

    constraint_names = repo_keys(
        model.constraints
    )

    require(
        len(constraint_names)
        == EXPECTED_CONSTRAINT_COUNT,
        'TARGET_CONSTRAINT_COUNT_NOT_7',
    )
    require(
        OLD_LOAD_COUPLING not in constraint_names,
        'OLD_LOAD_COUPLING_REMAINS',
    )
    require(
        OLD_FIX_COUPLING not in constraint_names,
        'OLD_FIX_COUPLING_REMAINS',
    )
    require(
        NEW_LOAD_COUPLING in constraint_names,
        'NEW_LOAD_COUPLING_MISSING',
    )
    require(
        NEW_FIX_COUPLING in constraint_names,
        'NEW_FIX_COUPLING_MISSING',
    )

    for name in GS_UHPC_TIES:
        require(
            name in constraint_names,
            'GS_UHPC_TIE_LOST:%s' % name,
        )

    for name in FORBIDDEN_EXTRA_GS_STEEL_TIES:
        require(
            name not in constraint_names,
            'FORBIDDEN_EXTRA_GS_TIE_CREATED:%s'
            % name,
        )

    for name in (
            NEW_LOAD_COUPLING,
            NEW_FIX_COUPLING):
        coupling = model.constraints[name]

        require(
            coupling.couplingType == KINEMATIC,
            'NEW_COUPLING_NOT_KINEMATIC:%s' % name,
        )
        require(
            coupling.u1 == ON,
            'NEW_U1_NOT_ON:%s' % name,
        )
        require(
            coupling.u2 == ON,
            'NEW_U2_NOT_ON:%s' % name,
        )
        require(
            coupling.u3 == ON,
            'NEW_U3_NOT_ON:%s' % name,
        )
        require(
            coupling.ur1 == OFF,
            'NEW_UR1_NOT_OFF:%s' % name,
        )
        require(
            coupling.ur2 == ON,
            'NEW_UR2_NOT_ON:%s' % name,
        )
        require(
            coupling.ur3 == ON,
            'NEW_UR3_NOT_ON:%s' % name,
        )

    load_surface_text = as_text(
        model.constraints[
            NEW_LOAD_COUPLING
        ].surface
    )
    fix_surface_text = as_text(
        model.constraints[
            NEW_FIX_COUPLING
        ].surface
    )

    require(
        LOAD_MIDLINE_SET.upper()
        in load_surface_text.upper(),
        (
            'LOAD_COUPLING_RUNTIME_SURFACE_NOT_NAMED_SET:'
            '%s' % load_surface_text
        ),
    )
    require(
        FIX_MIDLINE_SET.upper()
        in fix_surface_text.upper(),
        (
            'FIX_COUPLING_RUNTIME_SURFACE_NOT_NAMED_SET:'
            '%s' % fix_surface_text
        ),
    )
    require(
        'PICKEDSET'
        not in load_surface_text.upper(),
        'LOAD_COUPLING_STILL_PICKEDSET',
    )
    require(
        'PICKEDSET'
        not in fix_surface_text.upper(),
        'FIX_COUPLING_STILL_PICKEDSET',
    )

    print(
        'COUPLING_REBUILD='
        'OLD_TEMP_REGION_COUPLINGS:DELETED_2|'
        'NEW_DIRECT_NAMED_SET_COUPLINGS:CREATED_2|'
        'LOAD_SURFACE:%s|FIX_SURFACE:%s|'
        'DOFS:U1_U2_U3_UR2_UR3_ON_UR1_OFF|'
        'OTHER_CONSTRAINTS_CHANGED:NO|PASS:YES'
        % (
            load_surface_text,
            fix_surface_text,
        )
    )


def create_job(job_name, description):
    set_context('CREATE_JOB', job_name)

    require(
        job_name not in repo_keys(mdb.jobs),
        'JOB_ALREADY_EXISTS:%s' % job_name,
    )

    mdb.Job(
        name=job_name,
        model=TARGET_MODEL,
        description=description,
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

    job = mdb.jobs[job_name]

    require(
        int(job.numCpus) == NUM_CPUS,
        'JOB_CPUS_NOT_20',
    )
    require(
        int(job.numDomains) == NUM_DOMAINS,
        'JOB_DOMAINS_NOT_20',
    )
    require(
        job.parallelizationMethodExplicit
        == DOMAIN,
        'JOB_PARALLELIZATION_NOT_DOMAIN',
    )

    print(
        'MODEL_JOB_CREATE='
        'JOB:%s|MODEL:%s|CPUS:20|DOMAINS:20|'
        'DOMAIN:YES|JOB_FROM_INPUT_FILE:NO|PASS:YES'
        % (
            job_name,
            TARGET_MODEL,
        )
    )


def audit_data_check_files():
    set_context(
        'AUDIT_DATA_CHECK_FILES',
        DATA_CHECK_JOB,
    )

    paths = (
        os.path.join(
            WORK_DIR,
            DATA_CHECK_JOB + '.dat',
        ),
        os.path.join(
            WORK_DIR,
            DATA_CHECK_JOB + '.msg',
        ),
        os.path.join(
            WORK_DIR,
            DATA_CHECK_JOB + '.sta',
        ),
        os.path.join(
            WORK_DIR,
            DATA_CHECK_JOB + '.log',
        ),
    )

    require(
        os.path.isfile(paths[0]),
        'DATA_CHECK_DAT_MISSING',
    )

    all_text = []
    source_files = []

    for path in paths:
        if not os.path.isfile(path):
            source_files.append(
                (path, 'ABSENT', 0)
            )
            continue

        text = read_text(path)
        all_text.append(text)
        source_files.append(
            (
                path,
                'PRESENT',
                len(text.splitlines()),
            )
        )

    upper = '\n'.join(all_text).upper()
    error_count = upper.count('***ERROR')
    warning_count = upper.count('***WARNING')

    require(
        error_count == 0,
        'DATA_CHECK_ERROR_COUNT_NOT_ZERO:%d'
        % error_count,
    )
    require(
        'NO NODES HAVE BEEN TIED'
        not in upper,
        'NO_NODES_HAVE_BEEN_TIED_WARNING',
    )

    result = {
        'errors': error_count,
        'warnings': warning_count,
        'files': tuple(source_files),
    }

    write_text(
        DATA_CHECK_REPORT_PATH,
        (
            'UCFT_BH005_R58_NAMEDSET_DATACHECK_REPORT\n'
            'RESULT=%s\n'
        ) % as_text(result),
    )

    print(
        'DATA_CHECK_FILE_AUDIT='
        'ERRORS:%d|WARNINGS:%d|'
        'NO_NODES_TIED:NO|REPORT:%s|PASS:YES'
        % (
            error_count,
            warning_count,
            DATA_CHECK_REPORT_PATH,
        )
    )

    return result


def submit_data_check():
    set_context(
        'SUBMIT_DATA_CHECK',
        DATA_CHECK_JOB,
    )

    job = mdb.jobs[
        DATA_CHECK_JOB
    ]

    job.submit(
        consistencyChecking=ON,
        datacheckJob=True,
    )
    job.waitForCompletion()

    status = as_text(job.status).upper()

    require(
        status == 'CHECK_COMPLETED',
        'DATA_CHECK_STATUS_NOT_CHECK_COMPLETED:%s'
        % status,
    )

    result = audit_data_check_files()
    result['status'] = status

    print(
        'DATA_CHECK_RESULT='
        'STATUS:%s|ERRORS:%d|WARNINGS:%d|PASS:YES'
        % (
            status,
            result['errors'],
            result['warnings'],
        )
    )

    return result


def parse_coupling_input():
    set_context(
        'PARSE_COUPLING_INPUT',
        SHORT_JOB,
    )

    path = os.path.join(
        WORK_DIR,
        DATA_CHECK_JOB + '.inp',
    )

    require(
        os.path.isfile(path),
        'SHORT_INPUT_FILE_MISSING',
    )

    lines = read_text(path).splitlines()
    records = []

    for index in range(len(lines)):
        stripped = lines[index].strip()
        upper = stripped.upper()

        if not upper.startswith('*COUPLING'):
            continue

        if (
                NEW_LOAD_COUPLING.upper()
                not in upper
                and NEW_FIX_COUPLING.upper()
                not in upper):
            continue

        kinematic_lines = []
        cursor = index + 1

        while cursor < len(lines):
            candidate = lines[cursor].strip()
            candidate_upper = candidate.upper()

            if (
                    candidate_upper.startswith('*COUPLING')
                    or (
                        candidate.startswith('*')
                        and not candidate_upper.startswith(
                            '*KINEMATIC'
                        )
                        and kinematic_lines
                    )):
                break

            if (
                    candidate_upper.startswith('*KINEMATIC')
                    or (
                        candidate
                        and not candidate.startswith('*')
                    )):
                kinematic_lines.append(candidate)

            cursor += 1

        records.append({
            'line_number': index + 1,
            'keyword_line': stripped,
            'kinematic_lines': tuple(
                kinematic_lines
            ),
        })

    require(
        len(records) == 2,
        'INPUT_NEW_COUPLING_COUNT_NOT_2:%d'
        % len(records),
    )

    joined = as_text(records).upper()

    require(
        LOAD_MIDLINE_SET.upper()
        in joined,
        'INPUT_LOAD_NAMED_SET_SURFACE_MISSING',
    )
    require(
        FIX_MIDLINE_SET.upper()
        in joined,
        'INPUT_FIX_NAMED_SET_SURFACE_MISSING',
    )
    require(
        'PICKEDSET' not in joined,
        'INPUT_COUPLING_STILL_USES_PICKEDSET',
    )

    write_text(
        INPUT_COUPLING_REPORT_PATH,
        (
            'UCFT_BH005_R58_INPUT_COUPLING_AUDIT\n'
            'INPUT_PATH=%s\n'
            'RECORDS=%s\n'
            'DIRECT_NAMED_SET_SURFACES=YES\n'
            'PICKEDSET_PRESENT=NO\n'
        ) % (
            path,
            as_text(records),
        ),
    )

    print(
        'INPUT_COUPLING_AUDIT='
        'COUPLINGS:2|DIRECT_NAMED_SET_SURFACES:YES|'
        'PICKEDSET:NO|REPORT:%s|PASS:YES'
        % INPUT_COUPLING_REPORT_PATH
    )

    return records


def resolve_node_set(root, requested):
    keys = repo_keys(root.nodeSets)

    if requested in keys:
        return root.nodeSets[requested]

    upper = requested.upper()
    matches = []

    for key in keys:
        if key.upper() == upper:
            matches.append(key)

    require(
        len(matches) == 1,
        (
            'ODB_NODE_SET_RESOLUTION_FAILED:'
            'REQUESTED=%s|MATCHES=%s'
            % (
                requested,
                as_text(matches),
            )
        ),
    )

    return root.nodeSets[
        matches[0]
    ]


def mean_component(field, region, index):
    values = field.getSubset(
        region=region
    ).values

    require(
        len(values) > 0,
        'FIELD_SUBSET_EMPTY',
    )

    total = 0.0

    for value in values:
        total += float(
            value.data[index]
        )

    return total / float(
        len(values)
    )


def min_max_component(
        field,
        region,
        index):

    values = field.getSubset(
        region=region
    ).values

    require(
        len(values) > 0,
        'FIELD_SUBSET_EMPTY',
    )

    data = []

    for value in values:
        data.append(
            float(value.data[index])
        )

    return (
        min(data),
        max(data),
        max(
            abs(item)
            for item in data
        ),
        len(data),
    )


def sum_component(field, region, index):
    values = field.getSubset(
        region=region
    ).values

    total = 0.0

    for value in values:
        total += float(
            value.data[index]
        )

    return total


def excess_rotation_sets(root):
    found = []

    for key in repo_keys(root.nodeSets):
        if (
                'ERRNODEEXCESSROTATION'
                in key.upper()):
            found.append(
                ('ASSEMBLY', key)
            )

    for instance_name in repo_keys(
            root.instances):
        instance = root.instances[
            instance_name
        ]

        for key in repo_keys(
                instance.nodeSets):
            if (
                    'ERRNODEEXCESSROTATION'
                    in key.upper()):
                found.append(
                    (instance_name, key)
                )

    return tuple(found)


def audit_short_odb(status):
    set_context(
        'AUDIT_SHORT_ODB',
        SHORT_JOB,
    )

    path = os.path.join(
        WORK_DIR,
        SHORT_JOB + '.odb',
    )

    require(
        os.path.isfile(path),
        'SHORT_ODB_MISSING',
    )

    odb = openOdb(
        path=path,
        readOnly=True,
    )

    try:
        root = odb.rootAssembly
        step_names = repo_keys(
            odb.steps
        )

        require(
            len(step_names) > 0,
            'ODB_HAS_NO_STEPS',
        )

        step = odb.steps[
            step_names[-1]
        ]

        require(
            len(step.frames) > 0,
            'ODB_HAS_NO_FRAMES',
        )

        frame = step.frames[-1]
        final_time = float(
            frame.frameValue
        )
        error_sets = excess_rotation_sets(
            root
        )

        result = {
            'status': status,
            'final_time': final_time,
            'excess_rotation_sets':
                error_sets,
            'completed_to_0p1': False,
            'load_path_pass': False,
            'case_pass': False,
        }

        completed = (
            status == 'COMPLETED'
            and abs(
                final_time
                - EXPECTED_STEP_TIME
            ) <= FINAL_TIME_TOL
            and len(error_sets) == 0
        )

        result['completed_to_0p1'] = (
            completed
        )

        if completed:
            field_names = repo_keys(
                frame.fieldOutputs
            )

            require(
                'U' in field_names,
                'U_FIELD_MISSING',
            )
            require(
                'RF' in field_names,
                'RF_FIELD_MISSING',
            )

            u = frame.fieldOutputs['U']
            rf = frame.fieldOutputs['RF']

            load_rp = resolve_node_set(
                root,
                LOAD_RP_SET,
            )
            fix_rp = resolve_node_set(
                root,
                FIX_RP_SET,
            )
            load_midline = resolve_node_set(
                root,
                LOAD_MIDLINE_SET,
            )
            fix_midline = resolve_node_set(
                root,
                FIX_MIDLINE_SET,
            )
            core_load = resolve_node_set(
                root,
                CORE_LOAD_SET,
            )
            core_fix = resolve_node_set(
                root,
                CORE_FIX_SET,
            )

            load_rp_u3 = mean_component(
                u,
                load_rp,
                2,
            )
            fix_rp_u3 = mean_component(
                u,
                fix_rp,
                2,
            )
            load_mid_u3 = mean_component(
                u,
                load_midline,
                2,
            )
            fix_mid_u3 = mean_component(
                u,
                fix_midline,
                2,
            )
            core_load_u3 = mean_component(
                u,
                core_load,
                2,
            )
            core_fix_u3 = mean_component(
                u,
                core_fix,
                2,
            )

            load_mid_range = min_max_component(
                u,
                load_midline,
                2,
            )
            fix_mid_range = min_max_component(
                u,
                fix_midline,
                2,
            )

            load_rf3 = sum_component(
                rf,
                load_rp,
                2,
            )
            fix_rf3 = sum_component(
                rf,
                fix_rp,
                2,
            )

            denominator = (
                load_rp_u3
                - fix_rp_u3
            )

            require(
                abs(denominator) > 1.0e-12,
                'RP_DISPLACEMENT_DENOMINATOR_ZERO',
            )

            core_ratio = abs(
                (
                    core_load_u3
                    - core_fix_u3
                )
                / denominator
            )

            checks = {
                'load_rp_target': (
                    abs(
                        load_rp_u3
                        - EXPECTED_LOAD_RP_U3
                    ) <= RP_TARGET_TOL
                ),
                'fix_rp_zero': (
                    abs(fix_rp_u3)
                    <= MIDLINE_FOLLOW_TOL
                ),
                'load_midline_follows_rp': (
                    abs(
                        load_mid_u3
                        - load_rp_u3
                    ) <= MIDLINE_FOLLOW_TOL
                ),
                'fix_midline_follows_rp': (
                    abs(
                        fix_mid_u3
                        - fix_rp_u3
                    ) <= MIDLINE_FOLLOW_TOL
                ),
                'all_load_midline_nodes_move': (
                    load_mid_range[2]
                    > 1.0e-12
                ),
                'core_transfer': (
                    core_ratio
                    >= CORE_TRANSFER_MIN
                ),
                'reaction_developed': (
                    max(
                        abs(load_rf3),
                        abs(fix_rf3),
                    ) >= REACTION_MIN
                ),
            }

            load_path_pass = all(
                checks.values()
            )

            result.update({
                'load_rp_u3': load_rp_u3,
                'fix_rp_u3': fix_rp_u3,
                'load_mid_u3': load_mid_u3,
                'fix_mid_u3': fix_mid_u3,
                'load_mid_range':
                    load_mid_range,
                'fix_mid_range':
                    fix_mid_range,
                'core_load_u3':
                    core_load_u3,
                'core_fix_u3':
                    core_fix_u3,
                'core_transfer_ratio':
                    core_ratio,
                'load_rp_rf3':
                    load_rf3,
                'fix_rp_rf3':
                    fix_rf3,
                'checks': checks,
                'load_path_pass':
                    load_path_pass,
                'case_pass':
                    load_path_pass,
            })

        write_text(
            SHORT_REPORT_PATH,
            (
                'UCFT_BH005_R58_NAMEDSET_SHORTSOLVE_REPORT\n'
                'RESULT=%s\n'
            ) % as_text(result),
        )

        print(
            'SHORT_ODB_AUDIT='
            'STATUS:%s|FINAL_TIME:%0.16g|'
            'EXCESS_ROTATION_SETS:%s|'
            'COMPLETED_TO_0P1:%s|'
            'LOAD_RP_U3:%s|LOAD_MID_U3:%s|'
            'CORE_TRANSFER_RATIO:%s|'
            'LOAD_PATH_PASS:%s|CASE_PASS:%s|'
            'REPORT:%s'
            % (
                status,
                final_time,
                as_text(error_sets),
                (
                    'YES'
                    if completed
                    else 'NO'
                ),
                as_text(
                    result.get(
                        'load_rp_u3',
                        None,
                    )
                ),
                as_text(
                    result.get(
                        'load_mid_u3',
                        None,
                    )
                ),
                as_text(
                    result.get(
                        'core_transfer_ratio',
                        None,
                    )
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
                        'case_pass'
                    ]
                    else 'NO'
                ),
                SHORT_REPORT_PATH,
            )
        )

        return result

    finally:
        odb.close()


def submit_short_solve():
    set_context(
        'SUBMIT_SHORT_SOLVE',
        SHORT_JOB,
    )

    job = mdb.jobs[SHORT_JOB]

    job.submit(
        consistencyChecking=ON,
    )
    job.waitForCompletion()

    status = as_text(
        job.status
    ).upper()

    return audit_short_odb(
        status
    )


def write_summary(
        data_check,
        coupling_input,
        short_result):

    set_context(
        'WRITE_SUMMARY',
        SUMMARY_PATH,
    )

    lines = []
    lines.append(
        'UCFT_BH005_R58_NAMEDSET_COUPLING_SUMMARY'
    )
    lines.append(
        'ACTIVE_CAE=%s' % ACTIVE_CAE
    )
    lines.append(
        'SOURCE_MODEL=%s' % SOURCE_MODEL
    )
    lines.append(
        'TARGET_MODEL=%s' % TARGET_MODEL
    )
    lines.append(
        'PROVEN_CURRENT_DEVIATION='
        'TEMPORARY_REGIONTOOLSET_REGION_CREATED_'
        'INTERNAL_PICKEDSET_COUPLING'
    )
    lines.append(
        'SOURCE_METHOD='
        'COUPLING_SURFACE_EQUALS_PERSISTENT_'
        'ASSEMBLY_NAMED_MIDLINE_SET'
    )
    lines.append(
        'R58_CHANGE='
        'DELETE_2_TEMP_REGION_COUPLINGS_AND_'
        'CREATE_2_DIRECT_NAMED_SET_COUPLINGS'
    )
    lines.append(
        'GS_UHPC_TIES_CHANGED=NO'
    )
    lines.append(
        'GS_STEEL_TIES_PRESENT=NO'
    )
    lines.append(
        'GS_SECTION_CHANGED=NO'
    )
    lines.append(
        'MATERIAL_CHANGED=NO'
    )
    lines.append(
        'MESH_CHANGED=NO'
    )
    lines.append(
        'BC_CHANGED=NO'
    )
    lines.append(
        'STEP_CHANGED=NO'
    )
    lines.append(
        'DATA_CHECK=%s'
        % as_text(data_check)
    )
    lines.append(
        'INPUT_COUPLING=%s'
        % as_text(coupling_input)
    )
    lines.append(
        'SHORT_RESULT=%s'
        % as_text(short_result)
    )
    lines.append(
        'EXPLICIT_ROLE=MECHANISM_VERIFICATION_ONLY'
    )

    if short_result['case_pass']:
        lines.append(
            'NEXT_STEP=PROPAGATE_SOURCE_NAMEDSET_'
            'COUPLING_METHOD_TO_BH032_AND_BH100'
        )
    else:
        lines.append(
            'NEXT_STEP=READ_ONLY_FORENSIC_OF_R58_'
            'WITHOUT_NEW_GS_CONSTRAINTS'
        )

    write_text(
        SUMMARY_PATH,
        '\n'.join(lines) + '\n',
    )

    evidence_lines = [
        'SCRIPT_NAME=%s' % SCRIPT_NAME
    ]

    for label, path in (
            ('ACTIVE_CAE', ACTIVE_CAE),
            ('SUMMARY', SUMMARY_PATH),
            (
                'DATA_CHECK_REPORT',
                DATA_CHECK_REPORT_PATH,
            ),
            (
                'INPUT_COUPLING_REPORT',
                INPUT_COUPLING_REPORT_PATH,
            ),
            (
                'SHORT_REPORT',
                SHORT_REPORT_PATH,
            ),
            (
                'SHORT_ODB',
                os.path.join(
                    WORK_DIR,
                    SHORT_JOB + '.odb',
                ),
            )):
        identity = file_identity(path)

        evidence_lines.append(
            '%s=PATH:%s|PRESENT:%s|SIZE:%d|SHA256:%s'
            % (
                label,
                path,
                (
                    'YES'
                    if identity['present']
                    else 'NO'
                ),
                identity['size'],
                identity['sha256'],
            )
        )

    write_text(
        EVIDENCE_PATH,
        '\n'.join(evidence_lines) + '\n',
    )

    print(
        'SUMMARY_WRITE='
        'SUMMARY:%s|EVIDENCE:%s|PASS:YES'
        % (
            SUMMARY_PATH,
            EVIDENCE_PATH,
        )
    )


def main():
    print(
        'UCFT_R57_REBUILD_GS_COUPLINGS_WITH_'
        'PERSISTENT_NAMED_SETS_DATACHECK_'
        'SHORTSOLVE_20CPU_REV58_BEGIN'
    )
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print(
        'SCRIPT_BUILD_MARKER=%s'
        % SCRIPT_BUILD_MARKER
    )
    print('AUTHORITATIVE_SOURCE=CAE_MODEL')
    print('ACTIVE_CAE=%s' % ACTIVE_CAE)
    print('SOURCE_MODEL=%s' % SOURCE_MODEL)
    print('TARGET_MODEL=%s' % TARGET_MODEL)
    print(
        'SOURCE_COUPLING_METHOD='
        'SURFACE_EQUALS_ASSEMBLY_NAMED_SET'
    )
    print(
        'CURRENT_FAILED_METHOD='
        'SURFACE_EQUALS_TEMPORARY_REGIONTOOLSET_REGION'
    )
    print(
        'R58_PATCH_SCOPE='
        'DELETE_TWO_OLD_COUPLINGS_AND_'
        'CREATE_TWO_DIRECT_NAMED_SET_COUPLINGS_ONLY'
    )
    print('NEW_CAE_FILE=NO')
    print('TIE_CREATE_OR_MODIFY=NO')
    print('SECTION_MODIFY=NO')
    print('MATERIAL_MODIFY=NO')
    print('MESH_MODIFY=NO')
    print('BC_MODIFY=NO')
    print('STEP_MODIFY=NO')
    print('DIRECT_INP_EDIT=NO')
    print('KEYWORD_EDIT=NO')
    print('JOB_FROM_INPUT_FILE=NO')
    print('NUM_CPUS=20')
    print('NUM_DOMAINS=20')
    print('PARALLELIZATION=DOMAIN')

    passed = False
    short_result = None

    try:
        source_guard()

        set_context(
            'PREFLIGHT',
            ACTIVE_CAE,
        )

        require(
            os.path.isfile(ACTIVE_CAE),
            'ACTIVE_CAE_NOT_FOUND',
        )
        require(
            norm_path(mdb.pathName)
            == norm_path(ACTIVE_CAE),
            (
                'OPEN_MDB_PATH_MISMATCH:'
                'EXPECTED=%s|ACTUAL=%s'
                % (
                    ACTIVE_CAE,
                    mdb.pathName,
                )
            ),
        )
        require(
            SOURCE_MODEL in repo_keys(
                mdb.models
            ),
            'SOURCE_MODEL_NOT_FOUND',
        )
        require(
            TARGET_MODEL not in repo_keys(
                mdb.models
            ),
            'TARGET_MODEL_ALREADY_EXISTS',
        )

        for job_name in (
                DATA_CHECK_JOB,
                SHORT_JOB):
            require(
                job_name not in repo_keys(
                    mdb.jobs
                ),
                'JOB_ALREADY_EXISTS:%s'
                % job_name,
            )

        for path in (
                SUMMARY_PATH,
                DATA_CHECK_REPORT_PATH,
                SHORT_REPORT_PATH,
                INPUT_COUPLING_REPORT_PATH,
                EVIDENCE_PATH):
            require(
                not os.path.exists(path),
                'OUTPUT_ALREADY_EXISTS:%s'
                % path,
            )

        for job_name in (
                DATA_CHECK_JOB,
                SHORT_JOB):
            for extension in (
                    '.odb',
                    '.inp',
                    '.dat',
                    '.msg',
                    '.sta',
                    '.log',
                    '.prt',
                    '.com',
                    '.sim',
                    '.pac'):
                path = os.path.join(
                    WORK_DIR,
                    job_name + extension,
                )

                require(
                    not os.path.exists(path),
                    'JOB_OUTPUT_ALREADY_EXISTS:%s'
                    % path,
                )

        print(
            'PREFLIGHT='
            'CAE:PASS|SOURCE_MODEL:PASS|'
            'TARGET_MODEL_ABSENT:YES|'
            'JOBS_ABSENT:YES|OUTPUTS_ABSENT:YES|'
            'PASS:YES'
        )

        os.chdir(WORK_DIR)

        audit_source_model()
        build_target_model()

        mdb.save()

        print(
            'ACTIVE_CAE_SAVE='
            'CAE:%s|TARGET_MODEL:%s|PASS:YES'
            % (
                ACTIVE_CAE,
                TARGET_MODEL,
            )
        )

        create_job(
            DATA_CHECK_JOB,
            (
                'REV58 persistent named-set '
                'GS coupling Data Check'
            ),
        )
        data_check = submit_data_check()

        create_job(
            SHORT_JOB,
            (
                'REV58 persistent named-set '
                'GS coupling 0.1 s verification'
            ),
        )

        coupling_input = parse_coupling_input()
        short_result = submit_short_solve()

        write_summary(
            data_check,
            coupling_input,
            short_result,
        )

        passed = short_result[
            'case_pass'
        ]

    except Exception as exc:
        print(
            'FAILED_STAGE=%s'
            % CURRENT_STAGE
        )
        print(
            'FAILED_OBJECT=%s'
            % CURRENT_OBJECT
        )
        print(
            'EXCEPTION_TYPE=%s'
            % type(exc).__name__
        )
        print(
            'EXCEPTION_MESSAGE=%s'
            % as_text(exc)
        )
        traceback.print_exc()

    if passed:
        print(
            'UCFT_BH005_REV58_NAMEDSET_'
            'COUPLING_VERIFICATION=PASS'
        )
        print(
            'RP_TO_GS_LOAD_TRANSFER='
            'RESTORED_FOR_BH005'
        )
        print(
            'EXCESS_ROTATION='
            'ABSENT'
        )
        print(
            'NEXT_STEP=PROPAGATE_EXACT_R58_'
            'COUPLING_METHOD_TO_BH032_AND_BH100'
        )
    else:
        print(
            'UCFT_BH005_REV58_NAMEDSET_'
            'COUPLING_VERIFICATION=FAILED_SAFE'
        )

        if short_result is not None:
            print(
                'SHORT_RESULT=%s'
                % as_text(short_result)
            )

        print(
            'NEXT_STEP=READ_ONLY_FORENSIC_OF_R58_'
            'WITHOUT_NEW_GS_CONSTRAINTS'
        )

    print('NEW_CAE_FILE_CREATED=NO')
    print('FORMAL_EXPLICIT_5S_SOLVE_SUBMITTED=NO')
    print('STATIC_BRANCH_STARTED=NO')
    print('DIRECT_INP_EDIT=NO')
    print('KEYWORD_EDIT=NO')
    print('JOB_FROM_INPUT_FILE=NO')
    print('SERIAL_FALLBACK_AUTHORIZED=NO')
    print('SCRIPT_END=NORMAL')


if __name__ == '__main__':
    main()

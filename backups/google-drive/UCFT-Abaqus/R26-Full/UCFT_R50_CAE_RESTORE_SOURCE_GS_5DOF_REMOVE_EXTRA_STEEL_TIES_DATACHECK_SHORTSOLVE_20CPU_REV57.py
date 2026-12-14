# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
from odbAccess import openOdb
import ast
import hashlib
import math
import os
import traceback


SCRIPT_NAME = (
    'UCFT_R50_CAE_RESTORE_SOURCE_GS_5DOF_REMOVE_EXTRA_STEEL_TIES_'
    'DATACHECK_SHORTSOLVE_20CPU_REV57.py'
)
SCRIPT_REVISION = 57
SCRIPT_BUILD_MARKER = (
    'UCFT_REV56_PROVEN_SOURCE_DEVIATIONS_ONLY_'
    'RESTORE_UR1_RELEASE_REMOVE_TWO_EXTRA_GS_STEEL_TIES_'
    'BH005_DATACHECK_AND_0P1S_EXPLICIT_VERIFICATION'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'
ACTIVE_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_AR2_BASIC_RP_'
    'ALL6_TRUNCVERIFY_R50.cae',
)

SOURCE_MODEL = (
    'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_R50'
)
TARGET_MODEL = (
    'UCFT_BH_005_AR2_EDGE_RP_SOURCE5DOF_'
    'SOURCE_TIES_TRUNC_R57'
)

DATA_CHECK_JOB = (
    'UCFT_BH_005_AR2_EDGE_RP_SOURCE5DOF_'
    'SOURCE_TIES_R57_DC'
)
SHORT_JOB = (
    'UCFT_BH_005_AR2_EDGE_RP_SOURCE5DOF_'
    'SOURCE_TIES_R57_SV'
)

LOAD_COUPLING = (
    'COUP_RP_LOAD_TO_GS_NODE_REGION_R49R1'
)
FIX_COUPLING = (
    'COUP_RP_FIX_TO_GS_NODE_REGION_R49R1'
)

EXTRA_LOAD_STEEL_TIE = (
    'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET'
)
EXTRA_FIX_STEEL_TIE = (
    'TIE_FIX_GS_TO_STEEL_END_TIEDNSET'
)

SOURCE_GS_UHPC_TIES = (
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
)

LOAD_RP_SET = 'RP_LOAD_GS_R49R1'
FIX_RP_SET = 'RP_FIX_GS_R49R1'
LOAD_MIDLINE_SET = 'SET_GS_LOAD_MIDLINE_R49R1'
FIX_MIDLINE_SET = 'SET_GS_FIX_MIDLINE_R49R1'
CORE_LOAD_SET = 'SET_CORE_LOAD_END_R50'
CORE_FIX_SET = 'SET_CORE_FIX_END_R50'

STEP_NAME = 'Step-1'
EXPECTED_STEP_TIME = 0.1
EXPECTED_LOAD_RP_U3 = 0.001164288

NUM_CPUS = 20
NUM_DOMAINS = 20

FINAL_TIME_TOL = 1.0e-8
LOAD_RP_U3_TOL = 5.0e-6
FIX_RP_U3_TOL = 1.0e-6
MIDLINE_U3_TOL = 5.0e-6
CORE_TRANSFER_MIN = 0.50
REACTION_MIN = 1.0

EXPECTED_SOURCE_CONSTRAINT_COUNT = 9
EXPECTED_TARGET_CONSTRAINT_COUNT = 7
EXPECTED_PART_COUNT = 3
EXPECTED_INSTANCE_COUNT = 4
EXPECTED_BC_COUNT = 5
EXPECTED_RP_COUNT = 2

SUMMARY_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R57_SOURCE_GS_RESTORE_SUMMARY.txt',
)
SHORT_REPORT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R57_SHORT_SOLVE_REPORT.txt',
)
DATA_CHECK_REPORT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R57_DATACHECK_REPORT.txt',
)
EVIDENCE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R57.evidence.sha256.txt',
)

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


def read_text(path):
    handle = open(path, 'r')
    try:
        return handle.read()
    finally:
        handle.close()


def read_text_tolerant(path):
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


def write_utf8_replace(path, text):
    if os.path.exists(path):
        os.remove(path)

    handle = open(path, 'wb')
    try:
        handle.write(to_utf8(text))
    finally:
        handle.close()


def source_guard():
    set_context('SOURCE_GUARD', SCRIPT_NAME)

    path = os.path.join(WORK_DIR, SCRIPT_NAME)
    require(
        os.path.isfile(path),
        'SCRIPT_NOT_FOUND_IN_WORK_DIR:%s' % path,
    )

    tree = ast.parse(
        read_text(path),
        filename=path,
    )

    forbidden = (
        'JobFromInputFile',
        'writeInput',
        'openMdb',
        'saveAs',
        'StaticStep',
        'ExplicitDynamicsStep',
        'Tie',
        'Coupling',
        'Surface',
        'Set',
        'DisplacementBC',
        'VelocityBC',
        'generateMesh',
        'regenerate',
    )

    counts = {
        'Model': 0,
        'setValues': 0,
        'Job': 0,
        'submit': 0,
        'openOdb': 0,
        'save': 0,
    }
    bad = []
    keyword_access = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = None

            if isinstance(node.func, ast.Name):
                name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                name = node.func.attr

            if name in forbidden:
                bad.append((node.lineno, name))

            if name in counts:
                counts[name] += 1

        if (
            isinstance(node, ast.Attribute)
            and node.attr == ('keyword' + 'Block')
        ):
            keyword_access.append(node.lineno)

    require(
        not bad,
        'FORBIDDEN_CALLS:%s' % as_text(bad),
    )
    require(
        not keyword_access,
        'KEYWORD_ACCESS:%s' % as_text(keyword_access),
    )
    require(counts['Model'] == 1, 'MODEL_COPY_CALL_COUNT_NOT_ONE')
    require(
        counts['setValues'] == 2,
        'COUPLING_SETVALUE_CALL_COUNT_NOT_TWO',
    )
    require(counts['Job'] == 1, 'JOB_CALLSITE_COUNT_NOT_ONE')
    require(counts['submit'] == 2, 'SUBMIT_CALLSITE_COUNT_NOT_TWO')
    require(counts['openOdb'] == 1, 'OPENODB_CALL_COUNT_NOT_ONE')
    require(counts['save'] == 1, 'SAVE_CALL_COUNT_NOT_ONE')

    print(
        'SOURCE_GUARD='
        'MODEL_COPY:1|COUPLING_SETVALUE:2|'
        'EXTRA_TIE_DELETE:2_EXPECTED|MODEL_JOB_CALLSITE:1|'
        'SUBMIT_CALLSITES:2|OPENODB:1|SAVE:1|'
        'JOB_FROM_INPUT_FILE:0|WRITE_INPUT:0|'
        'KEYWORD_ACCESS:0|PASS:YES'
    )


def audit_source_model():
    set_context('AUDIT_SOURCE_MODEL', SOURCE_MODEL)

    model = mdb.models[SOURCE_MODEL]
    assembly = model.rootAssembly
    constraints = repo_keys(model.constraints)

    require(
        len(model.parts) == EXPECTED_PART_COUNT,
        'SOURCE_PART_COUNT_MISMATCH',
    )
    require(
        len(assembly.instances) == EXPECTED_INSTANCE_COUNT,
        'SOURCE_INSTANCE_COUNT_MISMATCH',
    )
    require(
        len(model.constraints) ==
        EXPECTED_SOURCE_CONSTRAINT_COUNT,
        'SOURCE_CONSTRAINT_COUNT_MISMATCH',
    )
    require(
        len(model.boundaryConditions) == EXPECTED_BC_COUNT,
        'SOURCE_BC_COUNT_MISMATCH',
    )
    require(
        len(assembly.referencePoints) == EXPECTED_RP_COUNT,
        'SOURCE_RP_COUNT_MISMATCH',
    )

    require(LOAD_COUPLING in constraints, 'LOAD_COUPLING_MISSING')
    require(FIX_COUPLING in constraints, 'FIX_COUPLING_MISSING')
    require(
        EXTRA_LOAD_STEEL_TIE in constraints,
        'EXTRA_LOAD_STEEL_TIE_MISSING',
    )
    require(
        EXTRA_FIX_STEEL_TIE in constraints,
        'EXTRA_FIX_STEEL_TIE_MISSING',
    )

    for name in SOURCE_GS_UHPC_TIES:
        require(
            name in constraints,
            'SOURCE_GS_UHPC_TIE_MISSING:%s' % name,
        )

    load = model.constraints[LOAD_COUPLING]
    fix = model.constraints[FIX_COUPLING]

    require(load.ur1 == ON, 'SOURCE_LOAD_UR1_NOT_ON')
    require(fix.ur1 == ON, 'SOURCE_FIX_UR1_NOT_ON')

    step = model.steps[STEP_NAME]
    require(
        abs(float(step.timePeriod) - EXPECTED_STEP_TIME)
        <= FINAL_TIME_TOL,
        'SOURCE_STEP_TIME_NOT_0P1',
    )

    print(
        'SOURCE_MODEL_AUDIT='
        'CONSTRAINTS:9|CURRENT_COUPLING:ALL6|'
        'EXTRA_GS_STEEL_TIES:2|GS_UHPC_TIES:4|'
        'STEP_TIME:0.1|PASS:YES'
    )


def build_source_restored_model():
    set_context('BUILD_SOURCE_RESTORED_MODEL', TARGET_MODEL)

    require(
        TARGET_MODEL not in repo_keys(mdb.models),
        'TARGET_MODEL_ALREADY_EXISTS',
    )

    mdb.Model(
        name=TARGET_MODEL,
        objectToCopy=mdb.models[SOURCE_MODEL],
    )

    model = mdb.models[TARGET_MODEL]

    model.constraints[LOAD_COUPLING].setValues(
        ur1=OFF,
    )
    model.constraints[FIX_COUPLING].setValues(
        ur1=OFF,
    )

    del model.constraints[EXTRA_LOAD_STEEL_TIE]
    del model.constraints[EXTRA_FIX_STEEL_TIE]

    constraints = repo_keys(model.constraints)

    require(
        len(constraints) == EXPECTED_TARGET_CONSTRAINT_COUNT,
        (
            'TARGET_CONSTRAINT_COUNT_MISMATCH:'
            'EXPECTED=7|ACTUAL=%d'
            % len(constraints)
        ),
    )
    require(
        EXTRA_LOAD_STEEL_TIE not in constraints,
        'EXTRA_LOAD_STEEL_TIE_REMAINS',
    )
    require(
        EXTRA_FIX_STEEL_TIE not in constraints,
        'EXTRA_FIX_STEEL_TIE_REMAINS',
    )

    for name in SOURCE_GS_UHPC_TIES:
        require(
            name in constraints,
            'GS_UHPC_TIE_REMOVED:%s' % name,
        )

    require(
        model.constraints[LOAD_COUPLING].ur1 == OFF,
        'TARGET_LOAD_UR1_NOT_RELEASED',
    )
    require(
        model.constraints[FIX_COUPLING].ur1 == OFF,
        'TARGET_FIX_UR1_NOT_RELEASED',
    )

    for coupling_name in (
            LOAD_COUPLING,
            FIX_COUPLING):
        coupling = model.constraints[coupling_name]

        require(coupling.u1 == ON, 'U1_NOT_ON:%s' % coupling_name)
        require(coupling.u2 == ON, 'U2_NOT_ON:%s' % coupling_name)
        require(coupling.u3 == ON, 'U3_NOT_ON:%s' % coupling_name)
        require(coupling.ur1 == OFF, 'UR1_NOT_OFF:%s' % coupling_name)
        require(coupling.ur2 == ON, 'UR2_NOT_ON:%s' % coupling_name)
        require(coupling.ur3 == ON, 'UR3_NOT_ON:%s' % coupling_name)

    print(
        'PROVEN_SOURCE_RESTORE='
        'LOAD_COUPLING_UR1:ON_TO_OFF|'
        'FIX_COUPLING_UR1:ON_TO_OFF|'
        'EXTRA_LOAD_GS_STEEL_TIE:REMOVED|'
        'EXTRA_FIX_GS_STEEL_TIE:REMOVED|'
        'GS_UHPC_TIES_RETAINED:4|'
        'OTHER_MODEL_OBJECTS_CHANGED:NO|PASS:YES'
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

    require(int(job.numCpus) == NUM_CPUS, 'JOB_CPUS_NOT_20')
    require(
        int(job.numDomains) == NUM_DOMAINS,
        'JOB_DOMAINS_NOT_20',
    )
    require(
        job.parallelizationMethodExplicit == DOMAIN,
        'JOB_PARALLELIZATION_NOT_DOMAIN',
    )

    print(
        'MODEL_JOB_CREATE='
        'JOB:%s|MODEL:%s|CPUS:20|DOMAINS:20|'
        'DOMAIN:YES|JOB_FROM_INPUT_FILE:NO|PASS:YES'
        % (job_name, TARGET_MODEL)
    )


def audit_data_check_files():
    set_context('AUDIT_DATA_CHECK_FILES', DATA_CHECK_JOB)

    paths = (
        os.path.join(WORK_DIR, DATA_CHECK_JOB + '.dat'),
        os.path.join(WORK_DIR, DATA_CHECK_JOB + '.msg'),
        os.path.join(WORK_DIR, DATA_CHECK_JOB + '.sta'),
        os.path.join(WORK_DIR, DATA_CHECK_JOB + '.log'),
    )

    require(
        os.path.isfile(paths[0]),
        'DATA_CHECK_DAT_MISSING',
    )

    all_text = []
    summaries = []

    for path in paths:
        if not os.path.isfile(path):
            summaries.append((path, 'ABSENT', 0))
            continue

        text = read_text_tolerant(path)
        all_text.append(text)
        summaries.append(
            (path, 'PRESENT', len(text.splitlines()))
        )

    upper = '\n'.join(all_text).upper()
    errors = upper.count('***ERROR')
    warnings = upper.count('***WARNING')

    require(
        errors == 0,
        'DATA_CHECK_ERRORS_NOT_ZERO:%d' % errors,
    )
    require(
        'NO NODES HAVE BEEN TIED' not in upper,
        'DATA_CHECK_NO_NODES_TIED_SIGNATURE',
    )

    result = {
        'errors': errors,
        'warnings': warnings,
        'source_summaries': tuple(summaries),
        'dat_path': paths[0],
    }

    write_utf8_replace(
        DATA_CHECK_REPORT_PATH,
        (
            'UCFT_BH005_R57_DATACHECK_REPORT\n'
            'RESULT=%s\n'
        ) % as_text(result),
    )

    print(
        'DATA_CHECK_FILE_AUDIT='
        'ERRORS:%d|WARNINGS:%d|'
        'NO_NODES_TIED:NO|REPORT:%s|PASS:YES'
        % (
            errors,
            warnings,
            DATA_CHECK_REPORT_PATH,
        )
    )

    return result


def submit_data_check():
    set_context('SUBMIT_DATA_CHECK', DATA_CHECK_JOB)

    job = mdb.jobs[DATA_CHECK_JOB]

    job.submit(
        consistencyChecking=ON,
        datacheckJob=True,
    )
    job.waitForCompletion()

    status = as_text(job.status).upper()

    require(
        status == 'CHECK_COMPLETED',
        'DATA_CHECK_STATUS_NOT_CHECK_COMPLETED:%s' % status,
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


def resolve_odb_set(repository, requested):
    keys = repo_keys(repository)

    if requested in keys:
        return repository[requested]

    upper = requested.upper()
    matches = []

    for key in keys:
        if key.upper() == upper:
            matches.append(key)

    require(
        len(matches) == 1,
        (
            'ODB_SET_RESOLUTION_FAILED:'
            'REQUESTED=%s|MATCHES=%s'
            % (requested, as_text(matches))
        ),
    )

    return repository[matches[0]]


def component_mean(field, region, index):
    values = field.getSubset(region=region).values

    require(len(values) > 0, 'FIELD_SUBSET_EMPTY')

    total = 0.0

    for value in values:
        data = value.data
        require(len(data) > index, 'FIELD_COMPONENT_MISSING')
        total += float(data[index])

    return total / float(len(values))


def component_sum(field, region, index):
    values = field.getSubset(region=region).values

    require(len(values) > 0, 'FIELD_SUBSET_EMPTY')

    total = 0.0

    for value in values:
        data = value.data
        require(len(data) > index, 'FIELD_COMPONENT_MISSING')
        total += float(data[index])

    return total


def excess_rotation_sets(root):
    found = []

    for key in repo_keys(root.nodeSets):
        if 'ERRNODEEXCESSROTATION' in key.upper():
            found.append(('ASSEMBLY', key))

    for instance_name in repo_keys(root.instances):
        instance = root.instances[instance_name]

        for key in repo_keys(instance.nodeSets):
            if 'ERRNODEEXCESSROTATION' in key.upper():
                found.append((instance_name, key))

    return tuple(found)


def audit_short_odb(status):
    set_context('AUDIT_SHORT_ODB', SHORT_JOB)

    path = os.path.join(WORK_DIR, SHORT_JOB + '.odb')

    require(
        os.path.isfile(path),
        'SHORT_ODB_MISSING:%s' % path,
    )

    odb = openOdb(path=path, readOnly=True)

    try:
        root = odb.rootAssembly
        step_names = repo_keys(odb.steps)

        require(len(step_names) > 0, 'ODB_HAS_NO_STEPS')

        step = odb.steps[step_names[-1]]
        require(len(step.frames) > 0, 'ODB_HAS_NO_FRAMES')

        frame = step.frames[-1]
        final_time = float(frame.frameValue)
        error_sets = excess_rotation_sets(root)

        result = {
            'status': status,
            'final_time': final_time,
            'excess_rotation_sets': error_sets,
            'completed_to_0p1': False,
            'load_path_pass': False,
            'case_pass': False,
        }

        completed = (
            status == 'COMPLETED'
            and abs(final_time - EXPECTED_STEP_TIME)
            <= FINAL_TIME_TOL
            and len(error_sets) == 0
        )
        result['completed_to_0p1'] = completed

        if completed:
            fields = repo_keys(frame.fieldOutputs)
            require('U' in fields, 'U_FIELD_MISSING')
            require('RF' in fields, 'RF_FIELD_MISSING')

            u = frame.fieldOutputs['U']
            rf = frame.fieldOutputs['RF']

            load_rp = resolve_odb_set(root.nodeSets, LOAD_RP_SET)
            fix_rp = resolve_odb_set(root.nodeSets, FIX_RP_SET)
            load_mid = resolve_odb_set(
                root.nodeSets,
                LOAD_MIDLINE_SET,
            )
            fix_mid = resolve_odb_set(
                root.nodeSets,
                FIX_MIDLINE_SET,
            )
            core_load = resolve_odb_set(
                root.nodeSets,
                CORE_LOAD_SET,
            )
            core_fix = resolve_odb_set(
                root.nodeSets,
                CORE_FIX_SET,
            )

            load_rp_u3 = component_mean(u, load_rp, 2)
            fix_rp_u3 = component_mean(u, fix_rp, 2)
            load_mid_u3 = component_mean(u, load_mid, 2)
            fix_mid_u3 = component_mean(u, fix_mid, 2)
            core_load_u3 = component_mean(u, core_load, 2)
            core_fix_u3 = component_mean(u, core_fix, 2)
            load_rf3 = component_sum(rf, load_rp, 2)
            fix_rf3 = component_sum(rf, fix_rp, 2)

            denominator = load_rp_u3 - fix_rp_u3

            require(
                abs(denominator) > 1.0e-12,
                'RP_DISPLACEMENT_DENOMINATOR_ZERO',
            )

            core_ratio = abs(
                (core_load_u3 - core_fix_u3)
                / denominator
            )

            checks = {
                'load_rp_target': (
                    abs(load_rp_u3 - EXPECTED_LOAD_RP_U3)
                    <= LOAD_RP_U3_TOL
                ),
                'fix_rp_zero': (
                    abs(fix_rp_u3) <= FIX_RP_U3_TOL
                ),
                'load_midline_follows_rp': (
                    abs(load_mid_u3 - load_rp_u3)
                    <= MIDLINE_U3_TOL
                ),
                'fix_midline_follows_rp': (
                    abs(fix_mid_u3 - fix_rp_u3)
                    <= MIDLINE_U3_TOL
                ),
                'core_transfer': (
                    core_ratio >= CORE_TRANSFER_MIN
                ),
                'reaction_developed': (
                    max(abs(load_rf3), abs(fix_rf3))
                    >= REACTION_MIN
                ),
            }

            load_path_pass = all(checks.values())

            result.update({
                'load_rp_u3': load_rp_u3,
                'fix_rp_u3': fix_rp_u3,
                'load_mid_u3': load_mid_u3,
                'fix_mid_u3': fix_mid_u3,
                'core_load_u3': core_load_u3,
                'core_fix_u3': core_fix_u3,
                'core_transfer_ratio': core_ratio,
                'load_rp_rf3': load_rf3,
                'fix_rp_rf3': fix_rf3,
                'checks': checks,
                'load_path_pass': load_path_pass,
                'case_pass': load_path_pass,
            })

        write_utf8_replace(
            SHORT_REPORT_PATH,
            (
                'UCFT_BH005_R57_SHORT_SOLVE_REPORT\n'
                'RESULT=%s\n'
            ) % as_text(result),
        )

        print(
            'SHORT_ODB_AUDIT='
            'STATUS:%s|FINAL_TIME:%0.16g|'
            'EXCESS_ROTATION_SETS:%s|'
            'COMPLETED_TO_0P1:%s|LOAD_PATH_PASS:%s|'
            'CASE_PASS:%s|REPORT:%s'
            % (
                status,
                final_time,
                as_text(error_sets),
                'YES' if completed else 'NO',
                (
                    'YES'
                    if result['load_path_pass']
                    else 'NO'
                ),
                (
                    'YES'
                    if result['case_pass']
                    else 'NO'
                ),
                SHORT_REPORT_PATH,
            )
        )

        return result

    finally:
        odb.close()


def submit_short_solve():
    set_context('SUBMIT_SHORT_SOLVE', SHORT_JOB)

    job = mdb.jobs[SHORT_JOB]

    job.submit(
        consistencyChecking=ON,
    )
    job.waitForCompletion()

    status = as_text(job.status).upper()

    return audit_short_odb(status)


def write_summary(data_check, short_result):
    set_context('WRITE_SUMMARY', SUMMARY_PATH)

    summary = []
    summary.append('UCFT_BH005_R57_SOURCE_GS_RESTORE_SUMMARY')
    summary.append('ACTIVE_CAE=%s' % ACTIVE_CAE)
    summary.append('SOURCE_MODEL=%s' % SOURCE_MODEL)
    summary.append('TARGET_MODEL=%s' % TARGET_MODEL)
    summary.append(
        'PROVEN_DEVIATION_1='
        'CURRENT_UR1_ON_SOURCE_UR1_OFF'
    )
    summary.append(
        'PROVEN_DEVIATION_2='
        'CURRENT_EXTRA_GS_STEEL_TIES_2_SOURCE_0'
    )
    summary.append(
        'SECTION_CHANGED=NO'
    )
    summary.append(
        'SECTION_REASON='
        'CURRENT_MATCHES_SUCCESS_SOURCE_T120_'
        'WHILE_T120_T360_FULL_SECTION_DIFFERENCE_REMAINS'
    )
    summary.append('ORIENTATION_CHANGED=NO')
    summary.append('MATERIAL_CHANGED=NO')
    summary.append('MESH_CHANGED=NO')
    summary.append('STEP_CHANGED=NO')
    summary.append('GS_UHPC_TIES_RETAINED=4')
    summary.append('DATA_CHECK=%s' % as_text(data_check))
    summary.append('SHORT_RESULT=%s' % as_text(short_result))
    summary.append(
        'EXPLICIT_ROLE=MECHANISM_VERIFICATION_ONLY'
    )
    summary.append(
        'STATIC_ROUTE_AFTER_CURRENT_MECHANISM_RESOLUTION='
        'FULL_15MM_STATIC_GENERAL_WITH_0P3MM_STARTUP_GATE'
    )

    if short_result['case_pass']:
        summary.append(
            'NEXT_STEP=PROPAGATE_SOURCE_GS_ARCHITECTURE_'
            'TO_REPRESENTATIVE_CASES'
        )
    else:
        summary.append(
            'NEXT_STEP=FORENSIC_LOCALIZE_REMAINING_FAILURE_'
            'WITHOUT_NEW_GS_INVENTION'
        )

    write_utf8_replace(
        SUMMARY_PATH,
        '\n'.join(summary) + '\n',
    )

    evidence = []
    evidence.append('SCRIPT_NAME=%s' % SCRIPT_NAME)

    for label, path in (
            ('ACTIVE_CAE', ACTIVE_CAE),
            ('SUMMARY', SUMMARY_PATH),
            ('DATA_CHECK_REPORT', DATA_CHECK_REPORT_PATH),
            ('SHORT_REPORT', SHORT_REPORT_PATH),
            (
                'SHORT_ODB',
                os.path.join(WORK_DIR, SHORT_JOB + '.odb'),
            )):

        identity = file_identity(path)
        evidence.append(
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

    write_utf8_replace(
        EVIDENCE_PATH,
        '\n'.join(evidence) + '\n',
    )

    print(
        'SUMMARY_WRITE='
        'SUMMARY:%s|EVIDENCE:%s|PASS:YES'
        % (SUMMARY_PATH, EVIDENCE_PATH)
    )


def main():
    print(
        'UCFT_R50_CAE_RESTORE_SOURCE_GS_5DOF_'
        'REMOVE_EXTRA_STEEL_TIES_DATACHECK_'
        'SHORTSOLVE_20CPU_REV57_BEGIN'
    )
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('SCRIPT_BUILD_MARKER=%s' % SCRIPT_BUILD_MARKER)
    print('AUTHORITATIVE_SOURCE=CAE_MODEL')
    print('ACTIVE_CAE=%s' % ACTIVE_CAE)
    print('NEW_CAE_FILE=NO')
    print('SOURCE_MODEL=%s' % SOURCE_MODEL)
    print('TARGET_MODEL=%s' % TARGET_MODEL)
    print(
        'REV56_PROVEN_DEVIATION_1='
        'SOURCE_UR1_OFF|CURRENT_UR1_ON'
    )
    print(
        'REV56_PROVEN_DEVIATION_2='
        'SOURCE_GS_STEEL_TIES_0|CURRENT_GS_STEEL_TIES_2'
    )
    print(
        'REV56_CONFIRMED_MATCHES='
        'GENERAL_STIFFNESS_TYPE|T120_SECTION_VALUES|'
        'LOCAL_ORIENTATION'
    )
    print('SECTION_MODIFICATION=NO')
    print('TIE_INVENTION=NO')
    print('COUPLING_INVENTION=NO')
    print('DATA_CHECK=YES')
    print('SHORT_0P1S_EXPLICIT_VERIFICATION=YES')
    print('FORMAL_EXPLICIT_5S_SOLVE=NO')
    print('STATIC_BRANCH_START_NOW=NO')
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
        set_context('PREFLIGHT', ACTIVE_CAE)

        require(
            os.path.isfile(ACTIVE_CAE),
            'ACTIVE_CAE_NOT_FOUND',
        )
        require(
            norm_path(mdb.pathName) ==
            norm_path(ACTIVE_CAE),
            (
                'OPEN_MDB_PATH_MISMATCH:'
                'EXPECTED=%s|ACTUAL=%s'
                % (ACTIVE_CAE, mdb.pathName)
            ),
        )
        require(
            SOURCE_MODEL in repo_keys(mdb.models),
            'SOURCE_MODEL_NOT_FOUND',
        )
        require(
            TARGET_MODEL not in repo_keys(mdb.models),
            'TARGET_MODEL_ALREADY_EXISTS',
        )

        for job_name in (
                DATA_CHECK_JOB,
                SHORT_JOB):
            require(
                job_name not in repo_keys(mdb.jobs),
                'JOB_ALREADY_EXISTS:%s' % job_name,
            )

        for path in (
                SUMMARY_PATH,
                SHORT_REPORT_PATH,
                DATA_CHECK_REPORT_PATH,
                EVIDENCE_PATH):
            require(
                not os.path.exists(path),
                'OUTPUT_ALREADY_EXISTS:%s' % path,
            )

        for job_name in (
                DATA_CHECK_JOB,
                SHORT_JOB):
            for extension in (
                    '.odb',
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
                    'JOB_OUTPUT_ALREADY_EXISTS:%s' % path,
                )

        print(
            'PREFLIGHT='
            'ACTIVE_R50_CAE:PASS|SOURCE_MODEL:PASS|'
            'TARGETS_ABSENT:YES|OUTPUTS_ABSENT:YES|'
            'CPUS:20|DOMAINS:20|DOMAIN:PASS|PASS:YES'
        )

        os.chdir(WORK_DIR)

        audit_source_model()
        build_source_restored_model()

        mdb.save()

        print(
            'ACTIVE_CAE_SAVE='
            'CAE:%s|TARGET_MODEL:%s|PASS:YES'
            % (ACTIVE_CAE, TARGET_MODEL)
        )

        create_job(
            DATA_CHECK_JOB,
            (
                'REV57 source-faithful GS: five-DOF '
                'coupling and four GS-UHPC ties, Data Check'
            ),
        )
        data_check = submit_data_check()

        create_job(
            SHORT_JOB,
            (
                'REV57 source-faithful GS: five-DOF '
                'coupling and four GS-UHPC ties, 0.1 s check'
            ),
        )
        short_result = submit_short_solve()

        write_summary(
            data_check,
            short_result,
        )

        passed = short_result['case_pass']

    except Exception as exc:
        print('FAILED_STAGE=%s' % CURRENT_STAGE)
        print('FAILED_OBJECT=%s' % CURRENT_OBJECT)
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
            'UCFT_BH005_REV57_SOURCE_GS_VERIFICATION=PASS'
        )
        print(
            'CURRENT_GS_END_MECHANISM_ISSUE='
            'RESOLVED_FOR_BH005_WITH_SOURCE_ARCHITECTURE'
        )
        print(
            'NEXT_STEP=PROPAGATE_TO_BH032_BH100_'
            'WITHOUT_ADDITIONAL_GS_CHANGES'
        )
    else:
        print(
            'UCFT_BH005_REV57_SOURCE_GS_VERIFICATION='
            'FAILED_SAFE'
        )

        if short_result is not None:
            print(
                'SHORT_RESULT=%s'
                % as_text(short_result)
            )

        print(
            'NEXT_STEP=READ_ONLY_FORENSIC_OF_REV57_'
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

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
    'UCFT_R50_CAE_CONTINUE_R51R1_DATACHECK_AUDIT_AND_'
    'BH005_SHORTSOLVE_20CPU_REV51R2.py'
)
SCRIPT_REVISION = 512
SCRIPT_BUILD_MARKER = (
    'UCFT_REV51R1_DATACHECK_COMPLETED_AUDIT_FORMAT_PATCH_'
    'CONTINUE_EXISTING_R51R1_MODEL_'
    'BH005_0P1S_EXPLICIT_LOAD_PATH_VERIFICATION'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'
ACTIVE_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_AR2_BASIC_RP_ALL6_TRUNCVERIFY_R50.cae',
)

TARGET_MODEL = (
    'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_'
    'GS_PERIMETER_SECONDARY_R51R1'
)
DATA_CHECK_JOB = (
    'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_'
    'GS_PERIMETER_SECONDARY_R51R1_DC'
)
SHORT_JOB = (
    'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_'
    'GS_PERIMETER_SECONDARY_R51R2_SV'
)

GS_LOAD_INSTANCE = 'GS_LOAD-1'
GS_FIX_INSTANCE = 'GS_FIX-1'
SHELL_INSTANCE = 'C-S-SHELL-1'
CORE_INSTANCE = 'C-C-1'

OLD_LOAD_TIE = 'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET'
OLD_FIX_TIE = 'TIE_FIX_GS_TO_STEEL_END_TIEDNSET'
NEW_LOAD_TIE = 'TIE_LOAD_STEEL_END_TO_GS_PERIMETER_R51R1'
NEW_FIX_TIE = 'TIE_FIX_STEEL_END_TO_GS_PERIMETER_R51R1'

LOAD_COUPLING = 'COUP_RP_LOAD_TO_GS_NODE_REGION_R49R1'
FIX_COUPLING = 'COUP_RP_FIX_TO_GS_NODE_REGION_R49R1'

UHPC_TIES = (
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
)

LOAD_MIDLINE_SET = 'SET_GS_LOAD_MIDLINE_R49R1'
FIX_MIDLINE_SET = 'SET_GS_FIX_MIDLINE_R49R1'
LOAD_RP_SET = 'RP_LOAD_GS_R49R1'
FIX_RP_SET = 'RP_FIX_GS_R49R1'
LOAD_PERIMETER_SET = 'SET_GS_LOAD_OUTER_PERIMETER_R51R1'
FIX_PERIMETER_SET = 'SET_GS_FIX_OUTER_PERIMETER_R51R1'
CORE_LOAD_SET = 'SET_CORE_LOAD_END_R50'
CORE_FIX_SET = 'SET_CORE_FIX_END_R50'

R50_ERROR_COORDINATES = (
    (-100.0, -25.0, 0.0),
    (-93.75, -25.0, 0.0),
    (-75.0, -25.0, 0.0),
    (-68.75, -25.0, 0.0),
    (68.75, -25.0, 0.0),
    (75.0, -25.0, 0.0),
    (93.75, -25.0, 0.0),
    (100.0, -25.0, 0.0),
)

STEP_NAME = 'Step-1'
EXPECTED_STEP_TIME = 0.1
EXPECTED_LOAD_RP_U3 = 0.001164288

NUM_CPUS = 20
NUM_DOMAINS = 20

FINAL_TIME_TOLERANCE = 1.0e-8
RP_U3_TOLERANCE = 5.0e-6
FIX_U3_TOLERANCE = 1.0e-6
MIDLINE_U3_TOLERANCE = 5.0e-6
PERIMETER_U3_TOLERANCE = 5.0e-4
CORE_TRANSFER_MINIMUM = 0.50
REACTION_MINIMUM = 1.0
NODE_COORDINATE_TOLERANCE = 1.0e-7

EXPECTED_PART_COUNT = 3
EXPECTED_INSTANCE_COUNT = 4
EXPECTED_CONSTRAINT_COUNT = 9
EXPECTED_BC_COUNT = 5
EXPECTED_RP_COUNT = 2

DATA_CHECK_EXTRACT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R51R2_EXISTING_DATACHECK_AUDIT.txt',
)
SHORT_REPORT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R51R2_SHORT_SOLVE_REPORT.txt',
)
SUMMARY_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R51R2_SUMMARY.txt',
)
EVIDENCE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R51R2.evidence.sha256.txt',
)

FATAL_TEXT_TOKENS = (
    'THE ANALYSIS MAY BE INVALID',
    'ZERO PIVOT',
    'NUMERICAL SINGULARITY',
    'OVERCONSTRAINT',
    'OVER CONSTRAINT',
    'NO NODES HAVE BEEN TIED',
    'EXCESSIVE ROTATION',
    'ERROR IN THE DEFINITION',
    'ANALYSIS HAS BEEN TERMINATED',
    'EXITED WITH ERRORS',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'


class ControlledContinuationError(Exception):
    pass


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
        try:
            return repr(value)
        except Exception:
            return '<UNPRINTABLE>'


def to_utf8(value):
    try:
        unicode_type = unicode
    except NameError:
        unicode_type = str

    if isinstance(value, unicode_type):
        return value.encode('utf-8')
    if isinstance(value, str):
        return value

    try:
        return unicode_type(value).encode('utf-8')
    except Exception:
        return repr(value)


def fail(message):
    raise ControlledContinuationError(message)


def require(condition, message):
    if not condition:
        fail(message)


def set_context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT
    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def repo_keys(repository):
    keys = list(repository.keys())
    keys.sort()
    return tuple(keys)


def norm_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(path)
        )
    )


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
            'mtime': -1.0,
            'sha256': 'ABSENT',
        }

    return {
        'present': True,
        'size': os.path.getsize(path),
        'mtime': os.path.getmtime(path),
        'sha256': sha256_file(path),
    }


def source_guard():
    set_context('SOURCE_GUARD', SCRIPT_NAME)

    script_file = os.path.join(WORK_DIR, SCRIPT_NAME)

    require(
        os.path.isfile(script_file),
        'SCRIPT_NOT_FOUND:%s' % script_file,
    )

    tree = ast.parse(
        read_text(script_file),
        filename=script_file,
    )

    forbidden_calls = (
        'JobFromInputFile',
        'writeInput',
        'openMdb',
        'Model',
        'Tie',
        'Coupling',
        'Surface',
        'Set',
        'DisplacementBC',
        'VelocityBC',
        'StaticStep',
        'DynamicExplicitStep',
        'setValues',
        'setValuesInStep',
        'delete',
        'regenerate',
        'seedPart',
        'generateMesh',
    )
    forbidden_attribute = 'keyword' + 'Block'

    bad_calls = []
    bad_attributes = []
    counts = {
        'Job': 0,
        'submit': 0,
        'openOdb': 0,
        'save': 0,
    }

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = None

            if isinstance(node.func, ast.Name):
                name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                name = node.func.attr

            if name in forbidden_calls:
                bad_calls.append((node.lineno, name))

            if name in counts:
                counts[name] += 1

        if (
            isinstance(node, ast.Attribute)
            and node.attr == forbidden_attribute
        ):
            bad_attributes.append(node.lineno)

    require(
        not bad_calls,
        'FORBIDDEN_CALLS_PRESENT:%s' % as_text(bad_calls),
    )
    require(
        not bad_attributes,
        'KEYWORD_ACCESS_PRESENT:%s' % as_text(bad_attributes),
    )
    require(counts['Job'] == 1, 'JOB_CALL_COUNT_NOT_ONE')
    require(counts['submit'] == 1, 'SUBMIT_CALL_COUNT_NOT_ONE')
    require(counts['openOdb'] == 1, 'OPENODB_CALL_COUNT_NOT_ONE')
    require(counts['save'] == 1, 'MDB_SAVE_CALL_COUNT_NOT_ONE')

    print(
        'SOURCE_GUARD='
        'AST:PASS|EXISTING_MODEL_ONLY:YES|MODEL_MUTATION_CALLS:0|'
        'MODEL_JOB_CALLS:1|SUBMIT_CALLS:1|OPENODB_CALLS:1|'
        'MDB_SAVE_CALLS:1|JOB_FROM_INPUT_FILE:0|WRITE_INPUT:0|'
        'KEYWORD_ACCESS:0|PASS:YES'
    )


def coordinate_matches(first, second):
    return (
        abs(float(first[0]) - float(second[0]))
        <= NODE_COORDINATE_TOLERANCE
        and abs(float(first[1]) - float(second[1]))
        <= NODE_COORDINATE_TOLERANCE
        and abs(float(first[2]) - float(second[2]))
        <= NODE_COORDINATE_TOLERANCE
    )


def audit_existing_model():
    set_context('AUDIT_EXISTING_MODEL', TARGET_MODEL)

    model = mdb.models[TARGET_MODEL]
    assembly = model.rootAssembly

    require(
        len(model.parts) == EXPECTED_PART_COUNT,
        'PART_COUNT_MISMATCH',
    )
    require(
        len(assembly.instances) == EXPECTED_INSTANCE_COUNT,
        'INSTANCE_COUNT_MISMATCH',
    )
    require(
        len(model.constraints) == EXPECTED_CONSTRAINT_COUNT,
        'CONSTRAINT_COUNT_MISMATCH',
    )
    require(
        len(model.boundaryConditions) == EXPECTED_BC_COUNT,
        'BC_COUNT_MISMATCH',
    )
    require(
        len(assembly.referencePoints) == EXPECTED_RP_COUNT,
        'RP_COUNT_MISMATCH',
    )

    constraint_names = repo_keys(model.constraints)

    require(
        OLD_LOAD_TIE not in constraint_names,
        'OLD_LOAD_TIE_STILL_PRESENT',
    )
    require(
        OLD_FIX_TIE not in constraint_names,
        'OLD_FIX_TIE_STILL_PRESENT',
    )
    require(
        NEW_LOAD_TIE in constraint_names,
        'NEW_LOAD_TIE_NOT_FOUND',
    )
    require(
        NEW_FIX_TIE in constraint_names,
        'NEW_FIX_TIE_NOT_FOUND',
    )
    require(
        LOAD_COUPLING in constraint_names,
        'LOAD_COUPLING_NOT_FOUND',
    )
    require(
        FIX_COUPLING in constraint_names,
        'FIX_COUPLING_NOT_FOUND',
    )

    for tie_name in UHPC_TIES:
        require(
            tie_name in constraint_names,
            'UHPC_TIE_NOT_FOUND:%s' % tie_name,
        )

    for instance_name in (
            GS_LOAD_INSTANCE,
            GS_FIX_INSTANCE,
            SHELL_INSTANCE,
            CORE_INSTANCE):
        require(
            instance_name in repo_keys(assembly.instances),
            'INSTANCE_NOT_FOUND:%s' % instance_name,
        )

    for set_name in (
            LOAD_MIDLINE_SET,
            FIX_MIDLINE_SET,
            LOAD_RP_SET,
            FIX_RP_SET,
            LOAD_PERIMETER_SET,
            FIX_PERIMETER_SET,
            CORE_LOAD_SET,
            CORE_FIX_SET):
        require(
            set_name in repo_keys(assembly.sets),
            'ASSEMBLY_SET_NOT_FOUND:%s' % set_name,
        )

    load_perimeter_nodes = assembly.sets[
        LOAD_PERIMETER_SET
    ].nodes
    fix_perimeter_nodes = assembly.sets[
        FIX_PERIMETER_SET
    ].nodes

    require(
        len(load_perimeter_nodes) > 8,
        'LOAD_PERIMETER_NODE_COUNT_TOO_SMALL',
    )
    require(
        len(load_perimeter_nodes) == len(fix_perimeter_nodes),
        'LOAD_FIX_PERIMETER_NODE_COUNT_MISMATCH',
    )

    coordinate_matches_count = 0

    for target_coordinate in R50_ERROR_COORDINATES:
        matches = 0

        for index in range(len(load_perimeter_nodes)):
            node = load_perimeter_nodes[index]

            if coordinate_matches(
                    node.coordinates,
                    target_coordinate):
                matches += 1

        require(
            matches == 1,
            (
                'R50_ERROR_COORDINATE_NOT_UNIQUELY_IN_'
                'LOAD_PERIMETER:COORDINATE=%s|MATCHES=%d'
            ) % (
                as_text(target_coordinate),
                matches,
            ),
        )
        coordinate_matches_count += matches

    require(
        STEP_NAME in repo_keys(model.steps),
        'STEP_NOT_FOUND:%s' % STEP_NAME,
    )

    step = model.steps[STEP_NAME]
    require(
        abs(float(step.timePeriod) - EXPECTED_STEP_TIME)
        <= FINAL_TIME_TOLERANCE,
        (
            'STEP_TIME_NOT_0P1:EXPECTED=%g|ACTUAL=%g'
            % (EXPECTED_STEP_TIME, float(step.timePeriod))
        ),
    )

    initial_states = model.steps['Initial'].boundaryConditionStates
    fix_state = initial_states['BC_RP_FIX_GS_R49R1']
    load_state = initial_states['BC_RP_LOAD_GUIDE_R49R1']

    require(fix_state.ur1State == UNSET, 'FIX_RP_UR1_NOT_FREE')
    require(fix_state.ur2State == UNSET, 'FIX_RP_UR2_NOT_FREE')
    require(fix_state.ur3State == SET, 'FIX_RP_UR3_NOT_FIXED')
    require(load_state.ur1State == UNSET, 'LOAD_RP_UR1_NOT_FREE')
    require(load_state.ur2State == UNSET, 'LOAD_RP_UR2_NOT_FREE')
    require(load_state.ur3State == SET, 'LOAD_RP_UR3_NOT_FIXED')

    result = {
        'parts': len(model.parts),
        'instances': len(assembly.instances),
        'constraints': len(model.constraints),
        'boundary_conditions': len(model.boundaryConditions),
        'reference_points': len(assembly.referencePoints),
        'load_perimeter_nodes': len(load_perimeter_nodes),
        'fix_perimeter_nodes': len(fix_perimeter_nodes),
        'r50_error_coordinates_in_load_perimeter': (
            coordinate_matches_count
        ),
        'step_time': float(step.timePeriod),
    }

    print(
        'EXISTING_R51R1_MODEL_AUDIT='
        'PARTS:%d|INSTANCES:%d|CONSTRAINTS:%d|BCS:%d|RPS:%d|'
        'OLD_STEEL_TIES_PRESENT:NO|NEW_PERIMETER_TIES_PRESENT:YES|'
        'UHPC_TIES_RETAINED:4|RP_COUPLINGS_RETAINED:2|'
        'LOAD_PERIMETER_NODES:%d|FIX_PERIMETER_NODES:%d|'
        'R50_ERROR_COORDINATES_INCLUDED:%d_OF_8|'
        'STEP_TIME:%g|RP_UR1_UR2_FREE:YES|RP_UR3_FIXED:YES|PASS:YES'
        % (
            result['parts'],
            result['instances'],
            result['constraints'],
            result['boundary_conditions'],
            result['reference_points'],
            result['load_perimeter_nodes'],
            result['fix_perimeter_nodes'],
            coordinate_matches_count,
            result['step_time'],
        )
    )

    return result


def audit_existing_data_check():
    set_context('AUDIT_EXISTING_DATA_CHECK', DATA_CHECK_JOB)

    paths = (
        os.path.join(WORK_DIR, DATA_CHECK_JOB + '.dat'),
        os.path.join(WORK_DIR, DATA_CHECK_JOB + '.msg'),
        os.path.join(WORK_DIR, DATA_CHECK_JOB + '.sta'),
        os.path.join(WORK_DIR, DATA_CHECK_JOB + '.log'),
        os.path.join(WORK_DIR, DATA_CHECK_JOB + '.prt'),
    )

    require(
        os.path.isfile(paths[0]),
        'DATA_CHECK_DAT_NOT_FOUND:%s' % paths[0],
    )

    all_lines = []
    tie_lines = []
    source_summaries = []

    for path in paths:
        if not os.path.isfile(path):
            source_summaries.append((path, 'ABSENT', 0))
            continue

        lines = read_text_tolerant(path).splitlines()
        source_summaries.append((path, 'PRESENT', len(lines)))
        all_lines.extend(lines)

        for index in range(len(lines)):
            line = lines[index]
            upper = line.upper()

            if (
                NEW_LOAD_TIE.upper() in upper
                or NEW_FIX_TIE.upper() in upper
                or 'NOT TIED' in upper
                or 'HAVE BEEN TIED' in upper
                or 'DATA CHECK' in upper
                or 'CHECK COMPLETED' in upper
            ):
                tie_lines.append((path, index + 1, line))

    upper_all = '\n'.join(all_lines).upper()
    error_count = upper_all.count('***ERROR')
    warning_count = upper_all.count('***WARNING')
    fatal_matches = []

    for token in FATAL_TEXT_TOKENS:
        count = upper_all.count(token)

        if count > 0:
            fatal_matches.append((token, count))

    require(
        error_count == 0,
        'DATA_CHECK_ERROR_COUNT_NOT_ZERO:%d' % error_count,
    )
    require(
        not fatal_matches,
        (
            'DATA_CHECK_FATAL_SIGNATURES_PRESENT:%s'
            % as_text(fatal_matches)
        ),
    )

    handle = open(DATA_CHECK_EXTRACT_PATH, 'wb')

    try:
        handle.write(
            to_utf8(
                'UCFT_BH005_R51R2_EXISTING_DATACHECK_AUDIT\n'
            )
        )
        handle.write(
            to_utf8(
                'DATA_CHECK_JOB=%s\n' % DATA_CHECK_JOB
            )
        )
        handle.write(
            to_utf8(
                'SOURCE_SUMMARIES=%s\n'
                % as_text(source_summaries)
            )
        )
        handle.write(
            to_utf8('ERROR_COUNT=%d\n' % error_count)
        )
        handle.write(
            to_utf8('WARNING_COUNT=%d\n' % warning_count)
        )
        handle.write(
            to_utf8(
                'FATAL_MATCHES=%s\n'
                % as_text(fatal_matches)
            )
        )
        handle.write(to_utf8('RELEVANT_LINES\n'))

        for path, line_number, line in tie_lines:
            handle.write(
                to_utf8('%s:%d:' % (path, line_number))
            )
            handle.write(to_utf8(line))
            handle.write(to_utf8('\n'))
    finally:
        handle.close()

    result = {
        'errors': error_count,
        'warnings': warning_count,
        'fatal_matches': tuple(fatal_matches),
        'relevant_line_count': len(tie_lines),
        'source_summaries': tuple(source_summaries),
        'dat_path': paths[0],
    }

    print(
        'EXISTING_DATA_CHECK_AUDIT='
        'JOB:%s|ERRORS:%d|WARNINGS:%d|'
        'FATAL_WARNING_SIGNATURES:0|RELEVANT_LINES:%d|'
        'FORMAT_ARGUMENT_COUNT_CORRECTED:YES|EXTRACT:%s|PASS:YES'
        % (
            DATA_CHECK_JOB,
            error_count,
            warning_count,
            len(tie_lines),
            DATA_CHECK_EXTRACT_PATH,
        )
    )

    return result


def create_short_job():
    set_context('CREATE_SHORT_JOB', SHORT_JOB)

    require(
        SHORT_JOB not in repo_keys(mdb.jobs),
        'SHORT_JOB_ALREADY_EXISTS:%s' % SHORT_JOB,
    )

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
            SHORT_JOB + extension,
        )

        require(
            not os.path.exists(path),
            'SHORT_JOB_OUTPUT_ALREADY_EXISTS:%s' % path,
        )

    mdb.Job(
        name=SHORT_JOB,
        model=TARGET_MODEL,
        description=(
            'REV51R2 continue existing R51R1 model: '
            'BH005 0.1 s Explicit load-path verification'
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

    job = mdb.jobs[SHORT_JOB]

    require(int(job.numCpus) == NUM_CPUS, 'SHORT_JOB_CPUS_NOT_20')
    require(
        int(job.numDomains) == NUM_DOMAINS,
        'SHORT_JOB_DOMAINS_NOT_20',
    )
    require(
        job.parallelizationMethodExplicit == DOMAIN,
        'SHORT_JOB_PARALLELIZATION_NOT_DOMAIN',
    )

    mdb.save()

    print(
        'SHORT_MODEL_JOB_CREATE='
        'JOB:%s|MODEL:%s|CPUS:20|DOMAINS:20|DOMAIN:YES|'
        'MODEL_MUTATION:NO|ACTIVE_CAE_SAVED:YES|'
        'JOB_FROM_INPUT_FILE:NO|PASS:YES'
        % (SHORT_JOB, TARGET_MODEL)
    )


def resolve_odb_set(repository, requested):
    keys = repo_keys(repository)

    if requested in keys:
        return repository[requested]

    requested_upper = requested.upper()
    matches = []

    for key in keys:
        if key.upper() == requested_upper:
            matches.append(key)

    require(
        len(matches) == 1,
        (
            'ODB_SET_RESOLUTION_FAILED:REQUESTED=%s|MATCHES=%s'
            % (requested, as_text(matches))
        ),
    )

    return repository[matches[0]]


def vector_component_mean(field, region, component_index):
    values = field.getSubset(region=region).values

    require(
        len(values) > 0,
        'FIELD_SUBSET_EMPTY',
    )

    total = 0.0

    for index in range(len(values)):
        data = values[index].data

        require(
            len(data) > component_index,
            'FIELD_COMPONENT_MISSING',
        )

        total += float(data[component_index])

    return total / float(len(values))


def vector_component_sum(field, region, component_index):
    values = field.getSubset(region=region).values

    require(
        len(values) > 0,
        'FIELD_SUBSET_EMPTY',
    )

    total = 0.0

    for index in range(len(values)):
        data = values[index].data

        require(
            len(data) > component_index,
            'FIELD_COMPONENT_MISSING',
        )

        total += float(data[component_index])

    return total


def field_statistics(field, region):
    values = field.getSubset(region=region).values

    if len(values) == 0:
        return {
            'count': 0,
            'component_count': 0,
            'mins': (),
            'maxs': (),
            'means': (),
            'magnitude_max': None,
        }

    first = values[0].data
    component_count = len(first)
    minimum = [float(first[index]) for index in range(component_count)]
    maximum = list(minimum)
    totals = list(minimum)
    magnitude_max = 0.0

    for value_index in range(len(values)):
        data = values[value_index].data

        if value_index > 0:
            for component_index in range(component_count):
                component = float(data[component_index])
                minimum[component_index] = min(
                    minimum[component_index],
                    component,
                )
                maximum[component_index] = max(
                    maximum[component_index],
                    component,
                )
                totals[component_index] += component

        magnitude = 0.0

        for component_index in range(component_count):
            component = float(data[component_index])
            magnitude += component * component

        magnitude = math.sqrt(magnitude)
        magnitude_max = max(magnitude_max, magnitude)

    means = tuple(
        total / float(len(values))
        for total in totals
    )

    return {
        'count': len(values),
        'component_count': component_count,
        'mins': tuple(minimum),
        'maxs': tuple(maximum),
        'means': means,
        'magnitude_max': magnitude_max,
    }


def locate_excess_rotation_sets(root):
    matches = []

    for key in repo_keys(root.nodeSets):
        if 'ERRNODEEXCESSROTATION' in key.upper():
            matches.append(('ASSEMBLY', key))

    for instance_name in repo_keys(root.instances):
        instance = root.instances[instance_name]

        for key in repo_keys(instance.nodeSets):
            if 'ERRNODEEXCESSROTATION' in key.upper():
                matches.append((instance_name, key))

    return tuple(matches)


def audit_short_odb(job_status):
    set_context('AUDIT_SHORT_ODB', SHORT_JOB)

    odb_path = os.path.join(
        WORK_DIR,
        SHORT_JOB + '.odb',
    )

    require(
        os.path.isfile(odb_path),
        'SHORT_ODB_NOT_FOUND:%s' % odb_path,
    )

    odb = openOdb(
        path=odb_path,
        readOnly=True,
    )

    try:
        root = odb.rootAssembly
        step_names = repo_keys(odb.steps)

        require(
            len(step_names) > 0,
            'SHORT_ODB_STEP_COUNT_ZERO',
        )

        step = odb.steps[step_names[-1]]

        require(
            len(step.frames) > 0,
            'SHORT_ODB_FRAME_COUNT_ZERO',
        )

        frame = step.frames[-1]
        final_time = float(frame.frameValue)
        error_sets = locate_excess_rotation_sets(root)

        field_names = repo_keys(frame.fieldOutputs)
        field_stats = {}

        if error_sets:
            error_region = None
            owner, set_name = error_sets[0]

            if owner == 'ASSEMBLY':
                error_region = root.nodeSets[set_name]
            else:
                error_region = root.instances[
                    owner
                ].nodeSets[
                    set_name
                ]

            for field_name in ('U', 'UR', 'RF'):
                if field_name in field_names:
                    field_stats[field_name] = field_statistics(
                        frame.fieldOutputs[field_name],
                        error_region,
                    )

        completed = (
            job_status == 'COMPLETED'
            and abs(final_time - EXPECTED_STEP_TIME)
            <= FINAL_TIME_TOLERANCE
            and len(error_sets) == 0
        )

        result = {
            'job_status': job_status,
            'final_time': final_time,
            'error_sets': error_sets,
            'error_field_stats': field_stats,
            'completed_to_0p1': completed,
            'load_path_pass': False,
            'case_pass': False,
        }

        if completed:
            require(
                'U' in field_names,
                'U_FIELD_NOT_FOUND',
            )
            require(
                'RF' in field_names,
                'RF_FIELD_NOT_FOUND',
            )

            u_field = frame.fieldOutputs['U']
            rf_field = frame.fieldOutputs['RF']

            load_rp = resolve_odb_set(
                root.nodeSets,
                LOAD_RP_SET,
            )
            fix_rp = resolve_odb_set(
                root.nodeSets,
                FIX_RP_SET,
            )
            load_midline = resolve_odb_set(
                root.nodeSets,
                LOAD_MIDLINE_SET,
            )
            fix_midline = resolve_odb_set(
                root.nodeSets,
                FIX_MIDLINE_SET,
            )
            load_perimeter = resolve_odb_set(
                root.nodeSets,
                LOAD_PERIMETER_SET,
            )
            fix_perimeter = resolve_odb_set(
                root.nodeSets,
                FIX_PERIMETER_SET,
            )
            core_load = resolve_odb_set(
                root.nodeSets,
                CORE_LOAD_SET,
            )
            core_fix = resolve_odb_set(
                root.nodeSets,
                CORE_FIX_SET,
            )

            load_rp_u3 = vector_component_mean(
                u_field,
                load_rp,
                2,
            )
            fix_rp_u3 = vector_component_mean(
                u_field,
                fix_rp,
                2,
            )
            load_midline_u3 = vector_component_mean(
                u_field,
                load_midline,
                2,
            )
            fix_midline_u3 = vector_component_mean(
                u_field,
                fix_midline,
                2,
            )
            load_perimeter_u3 = vector_component_mean(
                u_field,
                load_perimeter,
                2,
            )
            fix_perimeter_u3 = vector_component_mean(
                u_field,
                fix_perimeter,
                2,
            )
            core_load_u3 = vector_component_mean(
                u_field,
                core_load,
                2,
            )
            core_fix_u3 = vector_component_mean(
                u_field,
                core_fix,
                2,
            )
            load_rp_rf3 = vector_component_sum(
                rf_field,
                load_rp,
                2,
            )
            fix_rp_rf3 = vector_component_sum(
                rf_field,
                fix_rp,
                2,
            )

            denominator = load_rp_u3 - fix_rp_u3

            require(
                abs(denominator) > 1.0e-12,
                'RP_DISPLACEMENT_DENOMINATOR_ZERO',
            )

            core_transfer_ratio = abs(
                (core_load_u3 - core_fix_u3)
                / denominator
            )

            displacement_checks = {
                'load_rp_target': (
                    abs(
                        load_rp_u3
                        - EXPECTED_LOAD_RP_U3
                    )
                    <= RP_U3_TOLERANCE
                ),
                'fix_rp_zero': (
                    abs(fix_rp_u3)
                    <= FIX_U3_TOLERANCE
                ),
                'load_midline_follows_rp': (
                    abs(load_midline_u3 - load_rp_u3)
                    <= MIDLINE_U3_TOLERANCE
                ),
                'fix_midline_follows_rp': (
                    abs(fix_midline_u3 - fix_rp_u3)
                    <= MIDLINE_U3_TOLERANCE
                ),
                'load_perimeter_follows_end': (
                    abs(load_perimeter_u3 - load_rp_u3)
                    <= PERIMETER_U3_TOLERANCE
                ),
                'fix_perimeter_follows_end': (
                    abs(fix_perimeter_u3 - fix_rp_u3)
                    <= PERIMETER_U3_TOLERANCE
                ),
                'core_transfer': (
                    core_transfer_ratio
                    >= CORE_TRANSFER_MINIMUM
                ),
                'reaction_developed': (
                    max(
                        abs(load_rp_rf3),
                        abs(fix_rp_rf3),
                    )
                    >= REACTION_MINIMUM
                ),
            }

            load_path_pass = all(
                displacement_checks.values()
            )

            result.update(
                {
                    'load_rp_u3': load_rp_u3,
                    'fix_rp_u3': fix_rp_u3,
                    'load_midline_u3': load_midline_u3,
                    'fix_midline_u3': fix_midline_u3,
                    'load_perimeter_u3': load_perimeter_u3,
                    'fix_perimeter_u3': fix_perimeter_u3,
                    'core_load_u3': core_load_u3,
                    'core_fix_u3': core_fix_u3,
                    'core_transfer_ratio': core_transfer_ratio,
                    'load_rp_rf3': load_rp_rf3,
                    'fix_rp_rf3': fix_rp_rf3,
                    'checks': displacement_checks,
                    'load_path_pass': load_path_pass,
                    'case_pass': load_path_pass,
                }
            )

        report = open(SHORT_REPORT_PATH, 'w')

        try:
            report.write(
                'UCFT_BH005_R51R2_SHORT_SOLVE_REPORT\n'
            )
            report.write(
                'RESULT=%s\n' % as_text(result)
            )
            report.write(
                'EXCESS_ROTATION_ERROR_SETS=%s\n'
                % as_text(error_sets)
            )
            report.write(
                'COMPLETED_TO_0P1=%s\n'
                % (
                    'YES'
                    if result['completed_to_0p1']
                    else 'NO'
                )
            )
            report.write(
                'LOAD_PATH_PASS=%s\n'
                % (
                    'YES'
                    if result['load_path_pass']
                    else 'NO'
                )
            )
            report.write(
                'CASE_PASS=%s\n'
                % (
                    'YES'
                    if result['case_pass']
                    else 'NO'
                )
            )
        finally:
            report.close()

        print(
            'SHORT_ODB_AUDIT='
            'STATUS:%s|FINAL_TIME:%0.16g|'
            'EXCESS_ROTATION_SETS:%s|COMPLETED_TO_0P1:%s|'
            'LOAD_PATH_PASS:%s|CASE_PASS:%s|REPORT:%s'
            % (
                job_status,
                final_time,
                as_text(error_sets),
                (
                    'YES'
                    if result['completed_to_0p1']
                    else 'NO'
                ),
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


def submit_and_audit_short_solve():
    set_context('SUBMIT_SHORT_SOLVE', SHORT_JOB)

    job = mdb.jobs[SHORT_JOB]

    job.submit(
        consistencyChecking=ON,
    )

    print(
        'SHORT_SOLVE_SUBMIT='
        'JOB:%s|MODEL:%s|MODEL_JOB:YES|CPUS:20|DOMAINS:20|'
        'DOMAIN:YES|STEP_TIME:0.1|'
        'EXPLICIT_DIAGNOSTIC_ONLY:YES|FORMAL_5S_SOLVE:NO'
        % (SHORT_JOB, TARGET_MODEL)
    )

    job.waitForCompletion()
    status = as_text(job.status).upper()

    odb_path = os.path.join(
        WORK_DIR,
        SHORT_JOB + '.odb',
    )

    require(
        os.path.isfile(odb_path),
        (
            'SHORT_SOLVE_ODB_NOT_CREATED:'
            'STATUS=%s|PATH=%s'
            % (status, odb_path)
        ),
    )

    return audit_short_odb(status)


def write_outputs(
        model_result,
        data_check_result,
        short_result):

    set_context('WRITE_OUTPUTS', SUMMARY_PATH)

    active_cae_identity = file_identity(ACTIVE_CAE)

    summary = open(SUMMARY_PATH, 'w')

    try:
        summary.write('UCFT_BH005_R51R2_SUMMARY\n')
        summary.write('ACTIVE_CAE=%s\n' % ACTIVE_CAE)
        summary.write('TARGET_MODEL=%s\n' % TARGET_MODEL)
        summary.write(
            'MODEL_RESULT=%s\n'
            % as_text(model_result)
        )
        summary.write(
            'DATA_CHECK_RESULT=%s\n'
            % as_text(data_check_result)
        )
        summary.write(
            'SHORT_RESULT=%s\n'
            % as_text(short_result)
        )
        summary.write(
            'EXPLICIT_ROLE=CURRENT_MECHANISM_DIAGNOSTIC_ONLY\n'
        )
        summary.write(
            'STATIC_0P3MM_ROLE=INITIAL_STARTUP_GATE_ONLY\n'
        )
        summary.write(
            'FORMAL_STATIC_TARGET=CONTINUOUS_15MM_PATH\n'
        )
        summary.write(
            'STATIC_HISTORICAL_MIDRUN_FAILURE_MUST_BE_'
            'REPRODUCED_CLASSIFIED_AND_RESOLVED=YES\n'
        )

        if short_result['case_pass']:
            summary.write(
                'NEXT_STEP=PROPAGATE_CONFIRMED_TIE_REPAIR_TO_'
                'REPRESENTATIVE_AND_ALL_PARAMETER_MODELS\n'
            )
        else:
            summary.write(
                'NEXT_STEP=LOCALIZE_ONLY_THE_REMAINING_SHORT_'
                'SOLVE_FAILURE_WITHOUT_STARTING_STATIC_BRANCH\n'
            )
    finally:
        summary.close()

    evidence = open(EVIDENCE_PATH, 'w')

    try:
        for path in (
                ACTIVE_CAE,
                DATA_CHECK_EXTRACT_PATH,
                SHORT_REPORT_PATH,
                SUMMARY_PATH,
                data_check_result['dat_path'],
                os.path.join(WORK_DIR, SHORT_JOB + '.odb'),
                os.path.join(WORK_DIR, SHORT_JOB + '.dat'),
                os.path.join(WORK_DIR, SHORT_JOB + '.msg'),
                os.path.join(WORK_DIR, SHORT_JOB + '.sta')):
            identity = file_identity(path)

            evidence.write(
                'FILE=%s|PRESENT=%s|SIZE=%d|MTIME=%s|SHA256=%s\n'
                % (
                    path,
                    (
                        'YES'
                        if identity['present']
                        else 'NO'
                    ),
                    identity['size'],
                    as_text(identity['mtime']),
                    identity['sha256'],
                )
            )

        evidence.write(
            'ACTIVE_CAE_IDENTITY=%s\n'
            % as_text(active_cae_identity)
        )
    finally:
        evidence.close()

    print(
        'OUTPUT_WRITE='
        'SUMMARY:%s|EVIDENCE:%s|'
        'STATIC_ROUTE_LOCKED:YES|PASS:YES'
        % (SUMMARY_PATH, EVIDENCE_PATH)
    )


def header():
    print(
        'UCFT_R50_CAE_CONTINUE_R51R1_DATACHECK_AUDIT_AND_'
        'BH005_SHORTSOLVE_20CPU_REV51R2_BEGIN'
    )
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('SCRIPT_BUILD_MARKER=%s' % SCRIPT_BUILD_MARKER)
    print('ACTIVE_CAE=%s' % ACTIVE_CAE)
    print('TARGET_MODEL=%s' % TARGET_MODEL)
    print('EXISTING_DATACHECK_JOB=%s' % DATA_CHECK_JOB)
    print('NEW_SHORT_JOB=%s' % SHORT_JOB)
    print('MODEL_REBUILD=NO')
    print('MODEL_MODIFICATION=NO')
    print('NEW_CAE_FILE=NO')
    print('EXISTING_R51R1_TIE_REPAIR_RETAINED=YES')
    print('DATACHECK_RESUBMIT=NO')
    print('DATACHECK_EXISTING_FILES_REAUDIT=YES')
    print('SHORT_SOLVE_SUBMIT=YES')
    print('SHORT_SOLVE_STEP_TIME=0.1')
    print('SHORT_SOLVE_SOLVER=DYNAMIC_EXPLICIT')
    print('EXPLICIT_ROLE=MECHANISM_DIAGNOSTIC_ONLY')
    print('FORMAL_EXPLICIT_5S_SOLVE=NO')
    print('STATIC_BRANCH_START_NOW=NO')
    print('STATIC_0P3MM_ROLE=INITIAL_STARTUP_GATE_ONLY')
    print('FORMAL_STATIC_TARGET=CONTINUOUS_15MM_PATH')
    print(
        'STATIC_HISTORICAL_MIDRUN_FAILURE_MUST_BE_'
        'REPRODUCED_CLASSIFIED_AND_RESOLVED=YES'
    )
    print('DIRECT_INP_EDIT=NO')
    print('KEYWORD_EDIT_PERFORMED=NO')
    print('JOB_TYPE=MODEL_JOB')
    print('JOB_FROM_INPUT_FILE=NO')
    print('NUM_CPUS=20')
    print('NUM_DOMAINS=20')
    print('PARALLELIZATION=DOMAIN')
    print('SERIAL_FALLBACK_AUTHORIZED=NO')


def main():
    header()
    passed = False
    short_result = None

    try:
        source_guard()
        set_context('PREFLIGHT', ACTIVE_CAE)

        require(
            os.path.isdir(WORK_DIR),
            'WORK_DIR_NOT_FOUND:%s' % WORK_DIR,
        )
        require(
            os.path.isfile(ACTIVE_CAE),
            'ACTIVE_CAE_NOT_FOUND:%s' % ACTIVE_CAE,
        )
        require(
            norm_path(mdb.pathName) == norm_path(ACTIVE_CAE),
            (
                'OPEN_MDB_PATH_MISMATCH:EXPECTED=%s|ACTUAL=%s'
                % (ACTIVE_CAE, mdb.pathName)
            ),
        )
        require(
            TARGET_MODEL in repo_keys(mdb.models),
            'TARGET_MODEL_NOT_FOUND:%s' % TARGET_MODEL,
        )
        require(
            SHORT_JOB not in repo_keys(mdb.jobs),
            'SHORT_JOB_ALREADY_IN_REPOSITORY:%s' % SHORT_JOB,
        )

        for path in (
                DATA_CHECK_EXTRACT_PATH,
                SHORT_REPORT_PATH,
                SUMMARY_PATH,
                EVIDENCE_PATH):
            require(
                not os.path.exists(path),
                'OUTPUT_ALREADY_EXISTS:%s' % path,
            )

        print(
            'PREFLIGHT='
            'ACTIVE_R50_CAE:PASS|EXISTING_R51R1_MODEL:PASS|'
            'SHORT_JOB_ABSENT:YES|NEW_OUTPUTS_ABSENT:YES|'
            'CPUS:20|DOMAINS:20|DOMAIN:PASS|PASS:YES'
        )

        model_result = audit_existing_model()
        data_check_result = audit_existing_data_check()
        create_short_job()
        short_result = submit_and_audit_short_solve()

        write_outputs(
            model_result,
            data_check_result,
            short_result,
        )

        passed = short_result['case_pass']

    except Exception as exception:
        print('FAILED_STAGE=%s' % CURRENT_STAGE)
        print('FAILED_OBJECT=%s' % CURRENT_OBJECT)
        print(
            'EXCEPTION_TYPE=%s'
            % type(exception).__name__
        )
        print(
            'EXCEPTION_MESSAGE=%s'
            % as_text(exception)
        )
        traceback.print_exc()

    if passed:
        print(
            'UCFT_BH005_R51R2_SHORT_EXPLICIT_VERIFICATION=PASS'
        )
        print(
            'CURRENT_GS_END_MECHANISM_ISSUE=RESOLVED_FOR_BH005'
        )
        print(
            'NEXT_STEP=PROPAGATE_REPAIR_THEN_CREATE_CLEAN_'
            'CANONICAL_DIRECTORY_THEN_START_FULL_STATIC_ROUTE'
        )
    else:
        print(
            'UCFT_BH005_R51R2_SHORT_EXPLICIT_VERIFICATION='
            'FAILED_SAFE'
        )

        if short_result is not None:
            print(
                'SHORT_RESULT=%s'
                % as_text(short_result)
            )

        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_REMAINING_'
            'CURRENT_MECHANISM_FAILURE'
        )

    print('MODEL_MODIFIED=NO')
    print('NEW_CAE_FILE_CREATED=NO')
    print('DATACHECK_RESUBMITTED=NO')
    print('FORMAL_EXPLICIT_5S_SOLVE_SUBMITTED=NO')
    print('STATIC_BRANCH_STARTED=NO')
    print('DIRECT_INP_EDIT=NO')
    print('KEYWORD_EDIT_PERFORMED=NO')
    print('JOB_FROM_INPUT_FILE=NO')
    print('SERIAL_FALLBACK_AUTHORIZED=NO')
    print('SCRIPT_END=NORMAL')


main()

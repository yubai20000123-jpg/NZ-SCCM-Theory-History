# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
import ast
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_BH005_GS_STEEL_END_PERIMETER_SECONDARY_TIE_'
    '20CPU_DATACHECK_REV51.py'
)
SCRIPT_REVISION = 51
SCRIPT_BUILD_MARKER = (
    'UCFT_R50D2_GS_OUTER_FREE_EDGE_'
    'STEEL_END_MAIN_GS_PERIMETER_SECONDARY_'
    'BH005_20CPU_DATACHECK'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'
SOURCE_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_AR2_BASIC_RP_ALL6_R49R1.cae',
)
TARGET_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_BH005_GS_PERIMETER_SECONDARY_TIE_R51.cae',
)

SOURCE_MODEL = 'UCFT_BH_005_AR2_EDGE_RP_ALL6_R49R1'
TARGET_MODEL = (
    'UCFT_BH_005_AR2_EDGE_RP_ALL6_'
    'GS_PERIMETER_SECONDARY_R51'
)
JOB_NAME = (
    'UCFT_BH_005_AR2_EDGE_RP_ALL6_'
    'GS_PERIMETER_SECONDARY_R51_DC'
)

GS_PART = 'GS_SHELL_PART_V23'
GS_LOAD_INSTANCE = 'GS_LOAD-1'
GS_FIX_INSTANCE = 'GS_FIX-1'
SHELL_INSTANCE = 'C-S-SHELL-1'

OLD_LOAD_TIE = 'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET'
OLD_FIX_TIE = 'TIE_FIX_GS_TO_STEEL_END_TIEDNSET'
NEW_LOAD_TIE = 'TIE_LOAD_STEEL_END_TO_GS_PERIMETER_R51'
NEW_FIX_TIE = 'TIE_FIX_STEEL_END_TO_GS_PERIMETER_R51'

PERIMETER_SURFACE = 'GS_OUTER_PERIMETER_EDGE_R51'
PERIMETER_PART_SET = 'GS_OUTER_PERIMETER_NODES_R51'
LOAD_PERIMETER_SET = 'SET_GS_LOAD_OUTER_PERIMETER_R51'
FIX_PERIMETER_SET = 'SET_GS_FIX_OUTER_PERIMETER_R51'

LOAD_MIDLINE_SET = 'SET_GS_LOAD_MIDLINE_R49R1'
FIX_MIDLINE_SET = 'SET_GS_FIX_MIDLINE_R49R1'
LOAD_RP_SET = 'RP_LOAD_GS_R49R1'
FIX_RP_SET = 'RP_FIX_GS_R49R1'
LOAD_COUPLING = 'COUP_RP_LOAD_TO_GS_NODE_REGION_R49R1'
FIX_COUPLING = 'COUP_RP_FIX_TO_GS_NODE_REGION_R49R1'

UHPC_TIES = (
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
)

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

NUM_CPUS = 20
NUM_DOMAINS = 20
GEOMETRY_TOL = 1.0e-8
NODE_TOL = 1.0e-7
EXPECTED_PERIMETER_EDGE_COUNT = 10
EXPECTED_PARTS = 3
EXPECTED_INSTANCES = 4
EXPECTED_CONSTRAINTS = 9
EXPECTED_BCS = 5
EXPECTED_RPS = 2

SUMMARY_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_GS_PERIMETER_SECONDARY_TIE_R51_SUMMARY.txt',
)
EVIDENCE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_GS_PERIMETER_SECONDARY_TIE_R51.evidence.sha256.txt',
)
SOLVER_EXTRACT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_GS_PERIMETER_SECONDARY_TIE_R51_SOLVER_EXTRACT.txt',
)

FATAL_TOKENS = (
    'THE ANALYSIS MAY BE INVALID',
    'ZERO PIVOT',
    'NUMERICAL SINGULARITY',
    'OVERCONSTRAINT',
    'OVER CONSTRAINT',
    'NO NODES HAVE BEEN TIED',
    'EXCESSIVE ROTATION',
    'ERROR IN THE DEFINITION',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'


class ControlledBuildError(Exception):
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
    return unicode_type(value).encode('utf-8')


def fail(message):
    raise ControlledBuildError(message)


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


def close(first, second, tolerance):
    return abs(float(first) - float(second)) <= tolerance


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
    )
    forbidden_attribute = 'keyword' + 'Block'

    bad_calls = []
    bad_attributes = []
    counts = {
        'Job': 0,
        'submit': 0,
        'Tie': 0,
        'Surface': 0,
        'Model': 0,
        'saveAs': 0,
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

    require(not bad_calls, 'FORBIDDEN_CALLS:%s' % as_text(bad_calls))
    require(
        not bad_attributes,
        'KEYWORD_ACCESS:%s' % as_text(bad_attributes),
    )
    require(counts['Job'] == 1, 'JOB_CALL_COUNT_NOT_ONE')
    require(counts['submit'] == 1, 'SUBMIT_CALL_COUNT_NOT_ONE')
    require(counts['Tie'] == 2, 'TIE_CALL_COUNT_NOT_TWO')
    require(counts['Surface'] == 1, 'SURFACE_CALL_COUNT_NOT_ONE')
    require(counts['Model'] == 1, 'MODEL_CALL_COUNT_NOT_ONE')
    require(counts['saveAs'] == 1, 'SAVEAS_CALL_COUNT_NOT_ONE')

    print(
        'SOURCE_GUARD='
        'AST:PASS|MODEL_COPY:1|SURFACE_CREATE:1|'
        'NEW_TIES:2|MODEL_JOB:1|SUBMIT:1|'
        'JOB_FROM_INPUT_FILE:0|WRITE_INPUT:0|'
        'KEYWORD_ACCESS:0|PASS:YES'
    )


def edge_point(edge):
    require(len(edge.pointOn) > 0, 'EDGE_POINTON_EMPTY')
    point = edge.pointOn[0]
    require(len(point) >= 3, 'EDGE_POINT_LENGTH_BELOW_3')
    return (
        float(point[0]),
        float(point[1]),
        float(point[2]),
    )


def edge_array_from_edges(part, edges, label):
    arguments = tuple((edge_point(edge),) for edge in edges)
    require(arguments, 'EDGE_ARRAY_EMPTY:%s' % label)

    result = part.edges.findAt(*arguments)
    require(
        len(result) == len(edges),
        (
            'EDGE_ARRAY_COUNT_MISMATCH:LABEL=%s|'
            'EXPECTED=%d|ACTUAL=%d'
        ) % (label, len(edges), len(result)),
    )
    return result


def node_coordinate(node):
    coordinates = node.coordinates
    return (
        float(coordinates[0]),
        float(coordinates[1]),
        float(coordinates[2]),
    )


def coordinate_matches(first, second):
    return (
        close(first[0], second[0], NODE_TOL)
        and close(first[1], second[1], NODE_TOL)
        and close(first[2], second[2], NODE_TOL)
    )


def node_bounds(nodes):
    require(len(nodes) > 0, 'NODE_ARRAY_EMPTY')

    first = node_coordinate(nodes[0])
    minimum = [first[0], first[1], first[2]]
    maximum = [first[0], first[1], first[2]]

    for index in range(len(nodes)):
        point = node_coordinate(nodes[index])
        for axis in range(3):
            minimum[axis] = min(minimum[axis], point[axis])
            maximum[axis] = max(maximum[axis], point[axis])

    return tuple(minimum), tuple(maximum)


def create_perimeter_region(model):
    set_context('CREATE_PERIMETER_REGION', GS_PART)

    part = model.parts[GS_PART]
    require(
        PERIMETER_SURFACE not in repo_keys(part.surfaces),
        'PERIMETER_SURFACE_ALREADY_EXISTS',
    )
    require(
        PERIMETER_PART_SET not in repo_keys(part.sets),
        'PERIMETER_SET_ALREADY_EXISTS',
    )

    minimum, maximum = node_bounds(part.nodes)
    x_min, y_min, z_min = minimum
    x_max, y_max, z_max = maximum

    require(
        close(z_min, 0.0, GEOMETRY_TOL)
        and close(z_max, 0.0, GEOMETRY_TOL),
        'GS_PART_NOT_IN_Z_ZERO_PLANE',
    )

    perimeter_edges = []
    for edge in part.edges:
        point = edge_point(edge)
        if (
            close(point[0], x_min, GEOMETRY_TOL)
            or close(point[0], x_max, GEOMETRY_TOL)
            or close(point[1], y_min, GEOMETRY_TOL)
            or close(point[1], y_max, GEOMETRY_TOL)
        ):
            perimeter_edges.append(edge)

    require(
        len(perimeter_edges) == EXPECTED_PERIMETER_EDGE_COUNT,
        (
            'PERIMETER_EDGE_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d'
        ) % (
            EXPECTED_PERIMETER_EDGE_COUNT,
            len(perimeter_edges),
        ),
    )

    part.Surface(
        name=PERIMETER_SURFACE,
        side1Edges=edge_array_from_edges(
            part,
            tuple(perimeter_edges),
            PERIMETER_SURFACE,
        ),
    )

    labels = []
    for index in range(len(part.nodes)):
        node = part.nodes[index]
        point = node_coordinate(node)

        if (
            close(point[0], x_min, NODE_TOL)
            or close(point[0], x_max, NODE_TOL)
            or close(point[1], y_min, NODE_TOL)
            or close(point[1], y_max, NODE_TOL)
        ):
            labels.append(int(node.label))

    labels = tuple(sorted(set(labels)))
    require(len(labels) > 8, 'PERIMETER_NODE_COUNT_TOO_SMALL')

    node_array = part.nodes.sequenceFromLabels(labels=labels)
    require(
        len(node_array) == len(labels),
        'PERIMETER_NODE_SEQUENCE_COUNT_MISMATCH',
    )

    part.Set(
        name=PERIMETER_PART_SET,
        nodes=node_array,
    )

    error_matches = []
    for target in R50_ERROR_COORDINATES:
        matches = []

        for index in range(len(node_array)):
            node = node_array[index]
            if coordinate_matches(node_coordinate(node), target):
                matches.append(int(node.label))

        require(
            len(matches) == 1,
            (
                'R50_ERROR_COORDINATE_MATCH_NOT_ONE:'
                'COORDINATE=%s|MATCHES=%s'
            ) % (
                as_text(target),
                as_text(matches),
            ),
        )
        error_matches.append((target, matches[0]))

    print(
        'GS_PERIMETER_REGION_CREATE='
        'X_MIN:%g|X_MAX:%g|Y_MIN:%g|Y_MAX:%g|'
        'GEOMETRY_EDGES:%d|NODES:%d|'
        'R50_ERROR_COORDINATES_INCLUDED:8_OF_8|PASS:YES'
        % (
            x_min,
            x_max,
            y_min,
            y_max,
            len(perimeter_edges),
            len(labels),
        )
    )

    return {
        'x_min': x_min,
        'x_max': x_max,
        'y_min': y_min,
        'y_max': y_max,
        'edge_count': len(perimeter_edges),
        'node_count': len(labels),
        'error_matches': tuple(error_matches),
    }


def create_assembly_sets(model):
    set_context('CREATE_ASSEMBLY_SETS', TARGET_MODEL)

    assembly = model.rootAssembly
    assembly.regenerate()

    gs_load = assembly.instances[GS_LOAD_INSTANCE]
    gs_fix = assembly.instances[GS_FIX_INSTANCE]

    require(
        PERIMETER_PART_SET in repo_keys(gs_load.sets),
        'LOAD_INSTANCE_PERIMETER_SET_MISSING',
    )
    require(
        PERIMETER_PART_SET in repo_keys(gs_fix.sets),
        'FIX_INSTANCE_PERIMETER_SET_MISSING',
    )

    assembly.Set(
        name=LOAD_PERIMETER_SET,
        nodes=gs_load.sets[PERIMETER_PART_SET].nodes,
    )
    assembly.Set(
        name=FIX_PERIMETER_SET,
        nodes=gs_fix.sets[PERIMETER_PART_SET].nodes,
    )

    load_count = len(assembly.sets[LOAD_PERIMETER_SET].nodes)
    fix_count = len(assembly.sets[FIX_PERIMETER_SET].nodes)

    require(
        load_count == fix_count,
        'LOAD_FIX_PERIMETER_COUNT_MISMATCH',
    )

    print(
        'ASSEMBLY_PERIMETER_SETS='
        'LOAD:%s|LOAD_NODES:%d|FIX:%s|FIX_NODES:%d|PASS:YES'
        % (
            LOAD_PERIMETER_SET,
            load_count,
            FIX_PERIMETER_SET,
            fix_count,
        )
    )
    return load_count


def replace_steel_ties(model):
    set_context('REPLACE_STEEL_TIES', TARGET_MODEL)

    before = repo_keys(model.constraints)

    require(OLD_LOAD_TIE in before, 'OLD_LOAD_TIE_MISSING')
    require(OLD_FIX_TIE in before, 'OLD_FIX_TIE_MISSING')
    require(LOAD_COUPLING in before, 'LOAD_COUPLING_MISSING')
    require(FIX_COUPLING in before, 'FIX_COUPLING_MISSING')

    for name in UHPC_TIES:
        require(name in before, 'UHPC_TIE_MISSING:%s' % name)

    del model.constraints[OLD_LOAD_TIE]
    del model.constraints[OLD_FIX_TIE]

    assembly = model.rootAssembly
    shell = assembly.instances[SHELL_INSTANCE]
    gs_load = assembly.instances[GS_LOAD_INSTANCE]
    gs_fix = assembly.instances[GS_FIX_INSTANCE]

    require(
        PERIMETER_SURFACE in repo_keys(gs_load.surfaces),
        'LOAD_PERIMETER_SURFACE_MISSING',
    )
    require(
        PERIMETER_SURFACE in repo_keys(gs_fix.surfaces),
        'FIX_PERIMETER_SURFACE_MISSING',
    )

    model.Tie(
        name=NEW_LOAD_TIE,
        master=shell.surfaces['SHELL_END_LOAD'],
        slave=gs_load.surfaces[PERIMETER_SURFACE],
        positionToleranceMethod=COMPUTED,
        adjust=OFF,
        tieRotations=ON,
        thickness=OFF,
    )
    model.Tie(
        name=NEW_FIX_TIE,
        master=shell.surfaces['SHELL_END_FIX'],
        slave=gs_fix.surfaces[PERIMETER_SURFACE],
        positionToleranceMethod=COMPUTED,
        adjust=OFF,
        tieRotations=ON,
        thickness=OFF,
    )

    after = repo_keys(model.constraints)

    require(OLD_LOAD_TIE not in after, 'OLD_LOAD_TIE_REMAINS')
    require(OLD_FIX_TIE not in after, 'OLD_FIX_TIE_REMAINS')
    require(NEW_LOAD_TIE in after, 'NEW_LOAD_TIE_MISSING')
    require(NEW_FIX_TIE in after, 'NEW_FIX_TIE_MISSING')
    require(
        len(after) == EXPECTED_CONSTRAINTS,
        (
            'CONSTRAINT_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d'
        ) % (
            EXPECTED_CONSTRAINTS,
            len(after),
        ),
    )

    for name in UHPC_TIES:
        require(name in after, 'UHPC_TIE_REMOVED:%s' % name)

    require(LOAD_COUPLING in after, 'LOAD_COUPLING_REMOVED')
    require(FIX_COUPLING in after, 'FIX_COUPLING_REMOVED')

    print(
        'STEEL_END_TIE_REPAIR='
        'OLD:GS_COMPLETE_FACE_MAIN_STEEL_END_SECONDARY:REMOVED|'
        'NEW:STEEL_END_MAIN_GS_PERIMETER_SECONDARY:CREATED|'
        'ENDS:2|UHPC_TIES_RETAINED:4|'
        'RP_COUPLINGS_RETAINED:2|PASS:YES'
    )


def audit_model(model, perimeter_count):
    set_context('AUDIT_MODEL', TARGET_MODEL)

    assembly = model.rootAssembly

    require(len(model.parts) == EXPECTED_PARTS, 'PART_COUNT_MISMATCH')
    require(
        len(assembly.instances) == EXPECTED_INSTANCES,
        'INSTANCE_COUNT_MISMATCH',
    )
    require(
        len(model.constraints) == EXPECTED_CONSTRAINTS,
        'CONSTRAINT_COUNT_MISMATCH',
    )
    require(
        len(model.boundaryConditions) == EXPECTED_BCS,
        'BC_COUNT_MISMATCH',
    )
    require(
        len(assembly.referencePoints) == EXPECTED_RPS,
        'RP_COUNT_MISMATCH',
    )

    for name in (
        LOAD_MIDLINE_SET,
        FIX_MIDLINE_SET,
        LOAD_RP_SET,
        FIX_RP_SET,
        LOAD_PERIMETER_SET,
        FIX_PERIMETER_SET,
    ):
        require(
            name in repo_keys(assembly.sets),
            'ASSEMBLY_SET_MISSING:%s' % name,
        )

    require(
        len(assembly.sets[LOAD_PERIMETER_SET].nodes)
        == perimeter_count,
        'LOAD_PERIMETER_COUNT_CHANGED',
    )
    require(
        len(assembly.sets[FIX_PERIMETER_SET].nodes)
        == perimeter_count,
        'FIX_PERIMETER_COUNT_CHANGED',
    )

    initial_states = model.steps['Initial'].boundaryConditionStates
    fix_state = initial_states['BC_RP_FIX_GS_R49R1']
    load_state = initial_states['BC_RP_LOAD_GUIDE_R49R1']

    require(fix_state.ur1State == UNSET, 'FIX_UR1_NOT_FREE')
    require(fix_state.ur2State == UNSET, 'FIX_UR2_NOT_FREE')
    require(fix_state.ur3State == SET, 'FIX_UR3_NOT_SET')
    require(load_state.ur1State == UNSET, 'LOAD_UR1_NOT_FREE')
    require(load_state.ur2State == UNSET, 'LOAD_UR2_NOT_FREE')
    require(load_state.ur3State == SET, 'LOAD_UR3_NOT_SET')

    print(
        'FINAL_MODEL_AUDIT='
        'PARTS:%d|INSTANCES:%d|CONSTRAINTS:%d|BCS:%d|RPS:%d|'
        'LOAD_PERIMETER_NODES:%d|FIX_PERIMETER_NODES:%d|'
        'RP_MIDLINE_COUPLING_RETAINED:YES|'
        'RP_UR1_UR2_FREE:YES|RP_UR3_FIXED:YES|'
        'FORMAL_SOLVE:NO|PASS:YES'
        % (
            len(model.parts),
            len(assembly.instances),
            len(model.constraints),
            len(model.boundaryConditions),
            len(assembly.referencePoints),
            len(assembly.sets[LOAD_PERIMETER_SET].nodes),
            len(assembly.sets[FIX_PERIMETER_SET].nodes),
        )
    )


def create_job():
    set_context('CREATE_JOB', JOB_NAME)

    mdb.Job(
        name=JOB_NAME,
        model=TARGET_MODEL,
        description=(
            'REV51 BH005 GS perimeter secondary '
            'steel-end tie data check'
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

    job = mdb.jobs[JOB_NAME]
    require(int(job.numCpus) == NUM_CPUS, 'JOB_CPUS_NOT_20')
    require(int(job.numDomains) == NUM_DOMAINS, 'JOB_DOMAINS_NOT_20')
    require(
        job.parallelizationMethodExplicit == DOMAIN,
        'JOB_PARALLELIZATION_NOT_DOMAIN',
    )

    print(
        'MODEL_JOB_CREATE='
        'JOB:%s|MODEL:%s|CPUS:20|DOMAINS:20|'
        'DOMAIN:YES|JOB_FROM_INPUT_FILE:NO|PASS:YES'
        % (JOB_NAME, TARGET_MODEL)
    )


def audit_solver_files():
    set_context('AUDIT_SOLVER_FILES', JOB_NAME)

    paths = (
        os.path.join(WORK_DIR, JOB_NAME + '.dat'),
        os.path.join(WORK_DIR, JOB_NAME + '.msg'),
        os.path.join(WORK_DIR, JOB_NAME + '.sta'),
    )

    require(os.path.isfile(paths[0]), 'DAT_FILE_MISSING')

    all_lines = []
    tie_lines = []

    for path in paths:
        if not os.path.isfile(path):
            continue

        lines = read_text_tolerant(path).splitlines()
        all_lines.extend(lines)

        for index in range(len(lines)):
            line = lines[index]
            upper = line.upper()

            if (
                'TIE_LOAD_STEEL_END_TO_GS_PERIMETER_R51' in upper
                or 'TIE_FIX_STEEL_END_TO_GS_PERIMETER_R51' in upper
                or 'NOT TIED' in upper
                or 'HAVE BEEN TIED' in upper
            ):
                tie_lines.append((path, index + 1, line))

    upper_all = '\n'.join(all_lines).upper()
    errors = upper_all.count('***ERROR')
    warnings = upper_all.count('***WARNING')
    fatal_matches = []

    for token in FATAL_TOKENS:
        count = upper_all.count(token)
        if count > 0:
            fatal_matches.append((token, count))

    require(errors == 0, 'SOLVER_ERRORS_NOT_ZERO:%d' % errors)
    require(
        not fatal_matches,
        'FATAL_WARNING_SIGNATURES:%s' % as_text(fatal_matches),
    )

    handle = open(SOLVER_EXTRACT_PATH, 'wb')
    try:
        handle.write(to_utf8('JOB_NAME=%s\n' % JOB_NAME))
        handle.write(to_utf8('ERRORS=%d\n' % errors))
        handle.write(to_utf8('WARNINGS=%d\n' % warnings))
        handle.write(
            to_utf8(
                'FATAL_MATCHES=%s\n' % as_text(fatal_matches)
            )
        )
        handle.write(to_utf8('TIE_RELATED_LINES\n'))

        for path, line_number, line in tie_lines:
            handle.write(
                to_utf8('%s:%d:' % (path, line_number))
            )
            handle.write(to_utf8(line))
            handle.write(to_utf8('\n'))
    finally:
        handle.close()

    print(
        'SOLVER_FILE_AUDIT='
        'ERRORS:%d|WARNINGS:%d|FATAL_WARNING_SIGNATURES:0|'
        'TIE_RELATED_LINES:%d|EXTRACT:%s|PASS:YES'
        % (
            errors,
            warnings,
            len(tie_lines),
            SOLVER_EXTRACT_PATH,
        )
    )

    return {
        'errors': errors,
        'warnings': warnings,
        'tie_line_count': len(tie_lines),
        'dat_path': paths[0],
    }


def submit_data_check():
    set_context('SUBMIT_DATA_CHECK', JOB_NAME)

    job = mdb.jobs[JOB_NAME]

    job.submit(
        consistencyChecking=ON,
        datacheckJob=True,
    )

    print(
        'DATA_CHECK_SUBMIT='
        'JOB:%s|MODEL_JOB:YES|DATACHECK_JOB:TRUE|'
        'CPUS:20|DOMAINS:20|DOMAIN:YES|FORMAL_SOLVE:NO'
        % JOB_NAME
    )

    job.waitForCompletion()
    status = as_text(job.status).upper()

    require(
        status == 'CHECK_COMPLETED',
        'DATA_CHECK_STATUS_NOT_COMPLETED:%s' % status,
    )

    result = audit_solver_files()

    print(
        'DATA_CHECK_RESULT='
        'JOB:%s|STATUS:%s|ERRORS:%d|WARNINGS:%d|'
        'FATAL_WARNING_SIGNATURES:0|PASS:YES'
        % (
            JOB_NAME,
            status,
            result['errors'],
            result['warnings'],
        )
    )

    result['status'] = status
    return result


def write_outputs(perimeter_result, data_check, source_before):
    set_context('WRITE_OUTPUTS', SUMMARY_PATH)

    source_after = file_identity(SOURCE_CAE)
    require(
        source_before == source_after,
        (
            'SOURCE_CAE_CHANGED:BEFORE=%s|AFTER=%s'
            % (as_text(source_before), as_text(source_after))
        ),
    )

    summary = open(SUMMARY_PATH, 'w')
    try:
        summary.write(
            'UCFT_BH005_GS_PERIMETER_SECONDARY_TIE_R51_SUMMARY\n'
        )
        summary.write('SOURCE_CAE=%s\n' % SOURCE_CAE)
        summary.write('TARGET_CAE=%s\n' % TARGET_CAE)
        summary.write('SOURCE_MODEL=%s\n' % SOURCE_MODEL)
        summary.write('TARGET_MODEL=%s\n' % TARGET_MODEL)
        summary.write('JOB_NAME=%s\n' % JOB_NAME)
        summary.write(
            'PERIMETER_RESULT=%s\n' % as_text(perimeter_result)
        )
        summary.write(
            'DATA_CHECK_RESULT=%s\n' % as_text(data_check)
        )
        summary.write(
            'OLD_TIE_ORIENTATION=GS_MAIN_STEEL_SECONDARY\n'
        )
        summary.write(
            'NEW_TIE_ORIENTATION=STEEL_MAIN_GS_PERIMETER_SECONDARY\n'
        )
        summary.write('GS_UHPC_TIES_RETAINED=4\n')
        summary.write('RP_MIDLINE_COUPLINGS_RETAINED=2\n')
        summary.write('FORMAL_SOLVE_SUBMITTED=NO\n')
        summary.write(
            'NEXT_STEP=R52_BH005_ORIGINAL_5S_SMOOTHSTEP_'
            'TRUNCATED_0P1S_VERIFICATION\n'
        )
    finally:
        summary.close()

    evidence = open(EVIDENCE_PATH, 'w')
    try:
        for path in (
            SOURCE_CAE,
            TARGET_CAE,
            SUMMARY_PATH,
            SOLVER_EXTRACT_PATH,
            data_check['dat_path'],
        ):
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
    finally:
        evidence.close()

    print(
        'OUTPUT_WRITE='
        'SUMMARY:%s|EVIDENCE:%s|SOURCE_CAE_UNCHANGED:YES|PASS:YES'
        % (SUMMARY_PATH, EVIDENCE_PATH)
    )


def header():
    print(
        'UCFT_BH005_GS_STEEL_END_PERIMETER_SECONDARY_TIE_'
        '20CPU_DATACHECK_REV51_BEGIN'
    )
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('SCRIPT_BUILD_MARKER=%s' % SCRIPT_BUILD_MARKER)
    print('AUTHORITATIVE_SOURCE=CAE_MODEL')
    print('SOURCE_CAE=%s' % SOURCE_CAE)
    print('TARGET_CAE=%s' % TARGET_CAE)
    print('SOURCE_MODEL=%s' % SOURCE_MODEL)
    print('TARGET_MODEL=%s' % TARGET_MODEL)
    print(
        'R50D2_PROVEN_REGION='
        'GS_LOAD_OUTER_FREE_EDGE|ERROR_NODES:8|'
        'Y_MINUS25|Z_ZERO|X_MINUS100_TO100'
    )
    print(
        'OLD_STEEL_TIE='
        'GS_COMPLETE_FACE_MAIN|STEEL_END_SECONDARY'
    )
    print(
        'NEW_STEEL_TIE='
        'STEEL_END_MAIN|GS_OUTER_PERIMETER_SECONDARY'
    )
    print('GS_UHPC_TIES_CHANGED=NO')
    print('RP_MIDLINE_COUPLINGS_CHANGED=NO')
    print('RP_BOUNDARY_CONDITIONS_CHANGED=NO')
    print('DIRECT_INP_EDIT=NO')
    print('KEYWORD_EDIT_PERFORMED=NO')
    print('JOB_TYPE=MODEL_JOB')
    print('JOB_FROM_INPUT_FILE=NO')
    print('NUM_CPUS=20')
    print('NUM_DOMAINS=20')
    print('PARALLELIZATION=DOMAIN')
    print('DATA_CHECK_ONLY=YES')
    print('FORMAL_SOLVE_AUTHORIZED=NO')
    print('ROOT_CAUSE_FULLY_PROVEN=NO')
    print(
        'REPAIR_HYPOTHESIS='
        'GS_PERIMETER_SECONDARY_TO_STEEL_END'
    )


def main():
    header()
    passed = False

    try:
        source_guard()
        set_context('PREFLIGHT', SOURCE_CAE)

        require(
            os.path.isdir(WORK_DIR),
            'WORK_DIR_NOT_FOUND:%s' % WORK_DIR,
        )
        require(
            os.path.isfile(SOURCE_CAE),
            'SOURCE_CAE_NOT_FOUND:%s' % SOURCE_CAE,
        )
        require(
            norm_path(mdb.pathName) == norm_path(SOURCE_CAE),
            (
                'OPEN_MDB_PATH_MISMATCH:EXPECTED=%s|ACTUAL=%s'
                % (SOURCE_CAE, mdb.pathName)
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
        require(
            JOB_NAME not in repo_keys(mdb.jobs),
            'JOB_ALREADY_EXISTS',
        )
        require(
            not os.path.exists(TARGET_CAE),
            'TARGET_CAE_ALREADY_EXISTS',
        )

        for path in (
            SUMMARY_PATH,
            EVIDENCE_PATH,
            SOLVER_EXTRACT_PATH,
        ):
            require(
                not os.path.exists(path),
                'OUTPUT_ALREADY_EXISTS:%s' % path,
            )

        source_before = file_identity(SOURCE_CAE)
        os.chdir(WORK_DIR)

        print(
            'PREFLIGHT='
            'SOURCE_CAE:PASS|OPEN_MDB:PASS|SOURCE_MODEL:PASS|'
            'TARGETS_ABSENT:YES|CPUS:20|DOMAINS:20|'
            'DOMAIN:PASS|PASS:YES'
        )

        set_context('SAVE_TARGET_COPY', TARGET_CAE)
        mdb.saveAs(pathName=TARGET_CAE)

        require(
            os.path.isfile(TARGET_CAE),
            'TARGET_CAE_NOT_CREATED',
        )
        require(
            norm_path(mdb.pathName) == norm_path(TARGET_CAE),
            'ACTIVE_MDB_NOT_TARGET',
        )

        print(
            'TARGET_CAE_COPY='
            'SOURCE:%s|TARGET:%s|SIZE:%d|PASS:YES'
            % (
                SOURCE_CAE,
                TARGET_CAE,
                os.path.getsize(TARGET_CAE),
            )
        )

        set_context('COPY_MODEL', TARGET_MODEL)
        mdb.Model(
            name=TARGET_MODEL,
            objectToCopy=mdb.models[SOURCE_MODEL],
        )

        model = mdb.models[TARGET_MODEL]
        for part_name in (GS_PART, 'c-c', 'c-s-shell'):
            require(
                part_name in repo_keys(model.parts),
                'PART_MISSING:%s' % part_name,
            )

        perimeter_result = create_perimeter_region(model)
        perimeter_count = create_assembly_sets(model)
        replace_steel_ties(model)
        audit_model(model, perimeter_count)

        mdb.save()
        print(
            'TARGET_MODEL_SAVE=CAE:%s|MODEL:%s|PASS:YES'
            % (TARGET_CAE, TARGET_MODEL)
        )

        create_job()
        data_check = submit_data_check()

        mdb.save()
        write_outputs(
            perimeter_result,
            data_check,
            source_before,
        )

        passed = True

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
            'UCFT_BH005_GS_PERIMETER_SECONDARY_TIE_R51=PASS'
        )
        print('TARGET_CAE=%s' % TARGET_CAE)
        print('TARGET_MODEL=%s' % TARGET_MODEL)
        print('JOB_NAME=%s' % JOB_NAME)
        print('SUMMARY_PATH=%s' % SUMMARY_PATH)
        print('EVIDENCE_PATH=%s' % EVIDENCE_PATH)
        print('FORMAL_SOLVE_SUBMITTED=NO')
        print(
            'NEXT_STEP=R52_BH005_0P1S_ORIGINAL_5S_'
            'SMOOTHSTEP_SHORT_VERIFICATION'
        )
    else:
        print(
            'UCFT_BH005_GS_PERIMETER_SECONDARY_TIE_R51='
            'FAILED_SAFE'
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_FAILED_STAGE'
        )

    print('DIRECT_INP_EDIT=NO')
    print('KEYWORD_EDIT_PERFORMED=NO')
    print('JOB_FROM_INPUT_FILE=NO')
    print('SERIAL_FALLBACK_AUTHORIZED=NO')
    print('SCRIPT_END=NORMAL')


main()

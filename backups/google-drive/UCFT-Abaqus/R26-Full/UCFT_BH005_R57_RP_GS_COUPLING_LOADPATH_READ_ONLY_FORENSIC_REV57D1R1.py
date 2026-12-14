# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from odbAccess import openOdb
import ast
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_BH005_R57_RP_GS_COUPLING_LOADPATH_'
    'READ_ONLY_FORENSIC_REV57D1R1.py'
)
SCRIPT_REVISION = 5711
SCRIPT_BUILD_MARKER = (
    'UCFT_REV57D1_PYTHON27_AST_ENCODING_PATCH_'
    'RP_MOVES_GS_CORE_ZERO_'
    'ACTUAL_COUPLING_REFNODE_SURFACE_AND_ODB_SET_AUDIT'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'

CAE_PATH = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_AR2_BASIC_RP_'
    'ALL6_TRUNCVERIFY_R50.cae',
)
MODEL_NAME = (
    'UCFT_BH_005_AR2_EDGE_RP_SOURCE5DOF_'
    'SOURCE_TIES_TRUNC_R57'
)
JOB_NAME = (
    'UCFT_BH_005_AR2_EDGE_RP_SOURCE5DOF_'
    'SOURCE_TIES_R57_SV'
)

ODB_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.odb',
)
INP_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.inp',
)
DAT_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.dat',
)
MSG_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.msg',
)
STA_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.sta',
)

LOAD_COUPLING = (
    'COUP_RP_LOAD_TO_GS_NODE_REGION_R49R1'
)
FIX_COUPLING = (
    'COUP_RP_FIX_TO_GS_NODE_REGION_R49R1'
)

LOAD_RP_SET = 'RP_LOAD_GS_R49R1'
FIX_RP_SET = 'RP_FIX_GS_R49R1'
LOAD_MIDLINE_SET = 'SET_GS_LOAD_MIDLINE_R49R1'
FIX_MIDLINE_SET = 'SET_GS_FIX_MIDLINE_R49R1'
CORE_LOAD_SET = 'SET_CORE_LOAD_END_R50'
CORE_FIX_SET = 'SET_CORE_FIX_END_R50'

GS_LOAD_INSTANCE = 'GS_LOAD-1'
GS_FIX_INSTANCE = 'GS_FIX-1'

REPORT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R57D1_RP_GS_COUPLING_'
    'LOADPATH_FORENSIC_REPORT.txt',
)
MOVED_NODE_CSV_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R57D1_GS_LOAD_MOVED_NODES.csv',
)
SOLVER_EXTRACT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R57D1_SOLVER_INPUT_WARNING_EXTRACT.txt',
)
EVIDENCE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R57D1.evidence.sha256.txt',
)

DISPLACEMENT_ZERO_TOL = 1.0e-12
FOLLOW_TOL = 5.0e-6

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT = 'NONE'


class ForensicError(Exception):
    pass


def set_context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT
    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def require(condition, message):
    if not condition:
        raise ForensicError(message)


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


def read_binary_text(path):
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


def write_utf8_replace(path, text):
    if os.path.exists(path):
        os.remove(path)

    handle = open(path, 'wb')
    try:
        handle.write(to_utf8(text))
    finally:
        handle.close()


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

    script_path = os.path.join(
        WORK_DIR,
        SCRIPT_NAME,
    )

    require(
        os.path.isfile(script_path),
        'SCRIPT_NOT_FOUND_IN_WORK_DIR',
    )

    handle = open(script_path, 'rb')
    try:
        raw_source = handle.read()
    finally:
        handle.close()

    # Abaqus 2019 uses Python 2.7. Passing a Unicode object that still
    # contains an encoding declaration to ast.parse raises:
    # SyntaxError: encoding declaration in Unicode string.
    # Parse the original byte string instead.
    tree = ast.parse(
        raw_source,
        filename=script_path,
    )

    forbidden = (
        'openMdb',
        'save',
        'saveAs',
        'Job',
        'JobFromInputFile',
        'submit',
        'waitForCompletion',
        'writeInput',
        'setValues',
        'Model',
        'Tie',
        'Coupling',
        'Surface',
        'Set',
        'DisplacementBC',
        'generateMesh',
        'regenerate',
        'synchVersions',
    )

    bad = []
    open_odb_count = 0

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue

        name = None

        if isinstance(node.func, ast.Name):
            name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            name = node.func.attr

        if name in forbidden:
            bad.append((node.lineno, name))

        if name == 'openOdb':
            open_odb_count += 1

    require(
        not bad,
        'FORBIDDEN_MUTATING_CALLS:%s' % as_text(bad),
    )
    require(
        open_odb_count == 1,
        'OPENODB_CALL_COUNT_NOT_ONE',
    )

    print(
        'SOURCE_GUARD='
        'MODEL_MUTATION_CALLS:0|JOB_ACTION_CALLS:0|'
        'MDB_SAVE_CALLS:0|INPUT_EDIT_CALLS:0|'
        'OPENODB_CALLS:1|PASS:YES'
    )


def safe_region_counts(region):
    node_count = 0
    rp_count = 0
    element_count = 0

    try:
        node_count = len(region.nodes)
    except Exception:
        node_count = -1

    try:
        rp_count = len(region.referencePoints)
    except Exception:
        rp_count = -1

    try:
        element_count = len(region.elements)
    except Exception:
        element_count = -1

    return {
        'nodes': node_count,
        'reference_points': rp_count,
        'elements': element_count,
    }


def audit_cae_model():
    set_context('AUDIT_CAE_MODEL', MODEL_NAME)

    model = mdb.models[MODEL_NAME]
    assembly = model.rootAssembly
    constraints = repo_keys(model.constraints)

    require(
        LOAD_COUPLING in constraints,
        'LOAD_COUPLING_NOT_FOUND',
    )
    require(
        FIX_COUPLING in constraints,
        'FIX_COUPLING_NOT_FOUND',
    )

    coupling_records = []

    for name in (
            LOAD_COUPLING,
            FIX_COUPLING):
        coupling = model.constraints[name]

        record = {
            'name': name,
            'runtime_type': type(coupling).__name__,
            'coupling_type': as_text(coupling.couplingType),
            'u1': as_text(coupling.u1),
            'u2': as_text(coupling.u2),
            'u3': as_text(coupling.u3),
            'ur1': as_text(coupling.ur1),
            'ur2': as_text(coupling.ur2),
            'ur3': as_text(coupling.ur3),
            'control_point_text':
                as_text(coupling.controlPoint),
            'surface_text':
                as_text(coupling.surface),
            'control_point_counts':
                safe_region_counts(
                    coupling.controlPoint
                ),
            'surface_counts':
                safe_region_counts(
                    coupling.surface
                ),
        }

        coupling_records.append(record)

    set_records = {}

    for name in (
            LOAD_RP_SET,
            FIX_RP_SET,
            LOAD_MIDLINE_SET,
            FIX_MIDLINE_SET,
            CORE_LOAD_SET,
            CORE_FIX_SET):
        require(
            name in repo_keys(assembly.sets),
            'ASSEMBLY_SET_NOT_FOUND:%s' % name,
        )

        set_records[name] = safe_region_counts(
            assembly.sets[name]
        )

    bc_records = []

    for name in repo_keys(model.boundaryConditions):
        bc = model.boundaryConditions[name]
        record = {
            'name': name,
            'runtime_type': type(bc).__name__,
            'region_text': as_text(bc.region),
            'region_counts': safe_region_counts(
                bc.region
            ),
        }
        bc_records.append(record)

    result = {
        'couplings': tuple(coupling_records),
        'sets': set_records,
        'boundary_conditions': tuple(bc_records),
    }

    print(
        'CAE_MODEL_AUDIT='
        'COUPLINGS:2|SETS:6|BCS:%d|'
        'LOAD_COUPLING_U3:%s|LOAD_COUPLING_UR1:%s|'
        'PASS:YES'
        % (
            len(bc_records),
            coupling_records[0]['u3'],
            coupling_records[0]['ur1'],
        )
    )

    return result


def parse_keyword_parameters(line):
    values = {}

    if ',' not in line:
        return values

    for token in line.split(',')[1:]:
        token = token.strip()

        if '=' not in token:
            continue

        key, value = token.split('=', 1)
        values[key.strip().upper()] = value.strip()

    return values


def parse_input_file():
    set_context('PARSE_INPUT_FILE', INP_PATH)

    require(
        os.path.isfile(INP_PATH),
        'R57_INPUT_FILE_NOT_FOUND',
    )

    text = read_binary_text(INP_PATH)
    lines = text.splitlines()

    coupling_records = []
    boundary_records = []
    surface_records = []
    relevant_lines = []

    index = 0

    while index < len(lines):
        stripped = lines[index].strip()
        upper = stripped.upper()

        if (
                'GS' in upper or
                'RP_LOAD' in upper or
                'RP_FIX' in upper or
                'WARNING' in upper):
            relevant_lines.append(
                (index + 1, stripped)
            )

        if (
                upper.startswith('*COUPLING')
                and not upper.startswith('**')):
            params = parse_keyword_parameters(
                stripped
            )
            record = {
                'line_number': index + 1,
                'keyword_line': stripped,
                'constraint_name': params.get(
                    'CONSTRAINT NAME',
                    params.get('NAME', ''),
                ),
                'ref_node': params.get(
                    'REF NODE',
                    '',
                ),
                'surface': params.get(
                    'SURFACE',
                    '',
                ),
                'kinematic_lines': [],
            }

            cursor = index + 1

            while cursor < len(lines):
                candidate = lines[cursor].strip()
                candidate_upper = candidate.upper()

                if candidate_upper.startswith('*COUPLING'):
                    break

                if (
                        candidate_upper.startswith('*KINEMATIC')
                        or (
                            candidate and
                            not candidate.startswith('*')
                            and record['kinematic_lines']
                        )):
                    record['kinematic_lines'].append(
                        candidate
                    )

                if (
                        candidate.startswith('*')
                        and
                        not candidate_upper.startswith('*KINEMATIC')
                        and
                        record['kinematic_lines']):
                    break

                cursor += 1

            if (
                    'GS' in record['constraint_name'].upper()
                    or 'GS' in record['surface'].upper()
                    or 'GS' in record['ref_node'].upper()):
                coupling_records.append(record)

        if (
                upper.startswith('*BOUNDARY')
                and not upper.startswith('**')):
            params = parse_keyword_parameters(
                stripped
            )
            cursor = index + 1
            data_lines = []

            while cursor < len(lines):
                candidate = lines[cursor].strip()

                if candidate.startswith('*'):
                    break

                if candidate and not candidate.startswith('**'):
                    data_lines.append(candidate)

                cursor += 1

            boundary_records.append({
                'line_number': index + 1,
                'keyword_line': stripped,
                'parameters': params,
                'data_lines': tuple(data_lines),
            })

        if (
                upper.startswith('*SURFACE')
                and not upper.startswith('**')):
            params = parse_keyword_parameters(
                stripped
            )
            name = params.get('NAME', '')

            if 'GS' in name.upper():
                cursor = index + 1
                data_lines = []

                while cursor < len(lines):
                    candidate = lines[cursor].strip()

                    if candidate.startswith('*'):
                        break

                    if candidate and not candidate.startswith('**'):
                        data_lines.append(candidate)

                    cursor += 1

                surface_records.append({
                    'line_number': index + 1,
                    'name': name,
                    'keyword_line': stripped,
                    'data_lines': tuple(data_lines),
                })

        index += 1

    result = {
        'couplings': tuple(coupling_records),
        'boundaries': tuple(boundary_records),
        'surfaces': tuple(surface_records),
        'relevant_lines': tuple(relevant_lines),
        'line_count': len(lines),
    }

    print(
        'INPUT_FILE_AUDIT='
        'LINES:%d|GS_COUPLINGS:%d|'
        'BOUNDARY_BLOCKS:%d|GS_SURFACES:%d|PASS:YES'
        % (
            result['line_count'],
            len(result['couplings']),
            len(result['boundaries']),
            len(result['surfaces']),
        )
    )

    return result


def extract_solver_text(input_result):
    set_context(
        'EXTRACT_SOLVER_TEXT',
        SOLVER_EXTRACT_PATH,
    )

    lines = []
    lines.append('UCFT_BH005_R57D1_SOLVER_EXTRACT')
    lines.append('INPUT_COUPLINGS=%s' % as_text(
        input_result['couplings']
    ))
    lines.append('INPUT_BOUNDARIES=%s' % as_text(
        input_result['boundaries']
    ))
    lines.append('INPUT_GS_SURFACES=%s' % as_text(
        input_result['surfaces']
    ))
    lines.append('INPUT_RELEVANT_LINES_BEGIN')

    for line_number, line in input_result['relevant_lines']:
        lines.append(
            '%d:%s' % (line_number, line)
        )

    lines.append('INPUT_RELEVANT_LINES_END')

    for path in (
            DAT_PATH,
            MSG_PATH,
            STA_PATH):
        lines.append('SOLVER_FILE=%s' % path)

        if not os.path.isfile(path):
            lines.append('STATUS=ABSENT')
            continue

        file_lines = read_binary_text(path).splitlines()

        for index, line in enumerate(file_lines):
            upper = line.upper()

            if (
                    'WARNING' in upper
                    or 'COUPLING' in upper
                    or 'CONSTRAINT' in upper
                    or 'BOUNDARY' in upper
                    or 'ZERO' in upper):
                lines.append(
                    '%s:%d:%s'
                    % (
                        os.path.basename(path),
                        index + 1,
                        line,
                    )
                )

    write_utf8_replace(
        SOLVER_EXTRACT_PATH,
        '\n'.join(lines) + '\n',
    )


def resolve_case_insensitive(repository, requested):
    keys = repo_keys(repository)

    if requested in keys:
        return requested

    upper = requested.upper()
    matches = []

    for key in keys:
        if key.upper() == upper:
            matches.append(key)

    require(
        len(matches) == 1,
        (
            'CASE_INSENSITIVE_RESOLUTION_FAILED:'
            'REQUESTED=%s|MATCHES=%s'
            % (requested, as_text(matches))
        ),
    )

    return matches[0]


def vector_stats(field, region):
    values = field.getSubset(region=region).values

    if len(values) == 0:
        return {
            'count': 0,
            'u3_mean': None,
            'u3_min': None,
            'u3_max': None,
            'u3_abs_max': None,
            'rf3_sum': None,
        }

    data_values = []

    for value in values:
        data_values.append(float(value.data[2]))

    return {
        'count': len(data_values),
        'u3_mean': (
            sum(data_values) / float(len(data_values))
        ),
        'u3_min': min(data_values),
        'u3_max': max(data_values),
        'u3_abs_max': max(
            abs(value) for value in data_values
        ),
    }


def rf3_sum(field, region):
    values = field.getSubset(region=region).values
    total = 0.0

    for value in values:
        total += float(value.data[2])

    return total


def node_rows(field, instance):
    values = field.getSubset(region=instance).values
    coordinate_map = {}

    for node in instance.nodes:
        coordinate_map[int(node.label)] = tuple(
            float(value)
            for value in node.coordinates
        )

    rows = []

    for value in values:
        data = value.data
        label = int(value.nodeLabel)
        coordinates = coordinate_map.get(
            label,
            (None, None, None),
        )

        rows.append({
            'label': label,
            'x': coordinates[0],
            'y': coordinates[1],
            'z': coordinates[2],
            'u1': float(data[0]),
            'u2': float(data[1]),
            'u3': float(data[2]),
        })

    rows.sort(
        key=lambda row: abs(row['u3']),
        reverse=True,
    )
    return rows


def audit_odb(input_result):
    set_context('AUDIT_ODB', ODB_PATH)

    require(
        os.path.isfile(ODB_PATH),
        'R57_ODB_NOT_FOUND',
    )

    odb = openOdb(
        path=ODB_PATH,
        readOnly=True,
    )

    try:
        root = odb.rootAssembly
        step_names = repo_keys(odb.steps)

        require(step_names, 'ODB_HAS_NO_STEPS')

        step = odb.steps[step_names[-1]]
        require(step.frames, 'ODB_HAS_NO_FRAMES')

        frame = step.frames[-1]
        fields = repo_keys(frame.fieldOutputs)

        require('U' in fields, 'U_FIELD_NOT_FOUND')
        require('RF' in fields, 'RF_FIELD_NOT_FOUND')

        u = frame.fieldOutputs['U']
        rf = frame.fieldOutputs['RF']

        set_results = {}

        for requested in (
                LOAD_RP_SET,
                FIX_RP_SET,
                LOAD_MIDLINE_SET,
                FIX_MIDLINE_SET,
                CORE_LOAD_SET,
                CORE_FIX_SET):
            actual = resolve_case_insensitive(
                root.nodeSets,
                requested,
            )
            region = root.nodeSets[actual]
            stats = vector_stats(u, region)
            stats['rf3_sum'] = rf3_sum(rf, region)
            stats['actual_name'] = actual
            set_results[requested] = stats

        require(
            GS_LOAD_INSTANCE in repo_keys(root.instances),
            'GS_LOAD_INSTANCE_NOT_FOUND',
        )
        require(
            GS_FIX_INSTANCE in repo_keys(root.instances),
            'GS_FIX_INSTANCE_NOT_FOUND',
        )

        load_instance = root.instances[GS_LOAD_INSTANCE]
        fix_instance = root.instances[GS_FIX_INSTANCE]

        load_rows = node_rows(u, load_instance)
        fix_rows = node_rows(u, fix_instance)

        load_moved = [
            row for row in load_rows
            if abs(row['u3']) > DISPLACEMENT_ZERO_TOL
        ]
        fix_moved = [
            row for row in fix_rows
            if abs(row['u3']) > DISPLACEMENT_ZERO_TOL
        ]

        surface_results = {}

        for record in input_result['couplings']:
            surface_name = record['surface']

            if not surface_name:
                continue

            try:
                actual = resolve_case_insensitive(
                    root.surfaces,
                    surface_name,
                )
                region = root.surfaces[actual]
                stats = vector_stats(u, region)
                stats['actual_name'] = actual
                surface_results[
                    record['constraint_name']
                ] = stats
            except Exception as exc:
                surface_results[
                    record['constraint_name']
                ] = {
                    'resolution_error': as_text(exc),
                    'requested_surface': surface_name,
                }

        load_rp_u3 = set_results[
            LOAD_RP_SET
        ]['u3_mean']
        load_mid_u3 = set_results[
            LOAD_MIDLINE_SET
        ]['u3_mean']

        load_surface_stats = surface_results.get(
            LOAD_COUPLING,
            {},
        )
        load_surface_u3 = load_surface_stats.get(
            'u3_mean',
            None,
        )

        if (
                len(load_moved) == 0 and
                abs(load_rp_u3) > FOLLOW_TOL):
            classification = (
                'RP_MOVES_BUT_NO_GS_LOAD_NODE_MOVES_'
                'ACTIVE_COUPLING_TRANSFER_MISSING'
            )
        elif (
                load_surface_u3 is not None
                and abs(load_surface_u3 - load_rp_u3)
                <= FOLLOW_TOL
                and abs(load_mid_u3 - load_rp_u3)
                > FOLLOW_TOL):
            classification = (
                'COUPLING_SURFACE_FOLLOWS_RP_'
                'POSTPROCESS_MIDLINE_SET_MISMATCH'
            )
        elif (
                len(load_moved) > 0
                and abs(load_mid_u3 - load_rp_u3)
                > FOLLOW_TOL):
            classification = (
                'SOME_GS_NODES_MOVE_BUT_NAMED_MIDLINE_DOES_NOT_'
                'COUPLING_REGION_OR_SET_MISMATCH'
            )
        else:
            classification = (
                'UNRESOLVED_REQUIRES_INPUT_COUPLING_'
                'REFNODE_SURFACE_REVIEW'
            )

        result = {
            'final_time': float(frame.frameValue),
            'set_results': set_results,
            'surface_results': surface_results,
            'gs_load_node_count': len(load_rows),
            'gs_load_moved_count': len(load_moved),
            'gs_fix_node_count': len(fix_rows),
            'gs_fix_moved_count': len(fix_moved),
            'top_20_load_moved_nodes': tuple(load_moved[:20]),
            'classification': classification,
        }

        csv_lines = [
            'label,x,y,z,u1,u2,u3'
        ]

        for row in load_rows:
            csv_lines.append(
                '%d,%s,%s,%s,%.16g,%.16g,%.16g'
                % (
                    row['label'],
                    as_text(row['x']),
                    as_text(row['y']),
                    as_text(row['z']),
                    row['u1'],
                    row['u2'],
                    row['u3'],
                )
            )

        write_utf8_replace(
            MOVED_NODE_CSV_PATH,
            '\n'.join(csv_lines) + '\n',
        )

        print(
            'ODB_LOADPATH_AUDIT='
            'FINAL_TIME:%0.16g|LOAD_RP_U3:%s|'
            'LOAD_MIDLINE_U3:%s|GS_LOAD_MOVED:%d_OF_%d|'
            'LOAD_COUPLING_SURFACE_U3:%s|CLASS:%s|PASS:YES'
            % (
                result['final_time'],
                as_text(load_rp_u3),
                as_text(load_mid_u3),
                len(load_moved),
                len(load_rows),
                as_text(load_surface_u3),
                classification,
            )
        )

        return result

    finally:
        odb.close()


def write_report(
        cae_result,
        input_result,
        odb_result):

    set_context('WRITE_REPORT', REPORT_PATH)

    lines = []
    lines.append(
        'UCFT_BH005_R57D1_RP_GS_COUPLING_'
        'LOADPATH_FORENSIC_REPORT'
    )
    lines.append('CAE_PATH=%s' % CAE_PATH)
    lines.append('MODEL_NAME=%s' % MODEL_NAME)
    lines.append('JOB_NAME=%s' % JOB_NAME)
    lines.append(
        'REV57_CONFIRMED='
        'SOLVE_COMPLETED_TO_0P1:YES|'
        'EXCESS_ROTATION:NONE|'
        'LOAD_RP_MOVED:YES|'
        'GS_MIDLINE_AND_CORE_ZERO:YES|'
        'REACTION_NEAR_ZERO:YES'
    )
    lines.append(
        'CAE_COUPLING_RESULT=%s'
        % as_text(cae_result)
    )
    lines.append(
        'INPUT_COUPLING_RESULT=%s'
        % as_text(input_result['couplings'])
    )
    lines.append(
        'INPUT_BOUNDARY_RESULT=%s'
        % as_text(input_result['boundaries'])
    )
    lines.append(
        'ODB_RESULT=%s'
        % as_text(odb_result)
    )
    lines.append(
        'FORENSIC_CLASSIFICATION=%s'
        % odb_result['classification']
    )
    lines.append('MODEL_MODIFIED=NO')
    lines.append('JOB_ACTION_PERFORMED=NO')
    lines.append('MDB_SAVED=NO')
    lines.append('INPUT_FILE_EDITED=NO')
    lines.append(
        'NEXT_STEP=PATCH_ONLY_THE_EXACTLY_IDENTIFIED_'
        'COUPLING_REGION_OR_POSTPROCESS_SET_MISMATCH'
    )

    write_utf8_replace(
        REPORT_PATH,
        '\n'.join(lines) + '\n',
    )

    evidence_lines = [
        'SCRIPT_NAME=%s' % SCRIPT_NAME
    ]

    for label, path in (
            ('CAE', CAE_PATH),
            ('ODB', ODB_PATH),
            ('INP', INP_PATH),
            ('DAT', DAT_PATH),
            ('REPORT', REPORT_PATH),
            ('MOVED_NODE_CSV', MOVED_NODE_CSV_PATH),
            ('SOLVER_EXTRACT', SOLVER_EXTRACT_PATH)):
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

    write_utf8_replace(
        EVIDENCE_PATH,
        '\n'.join(evidence_lines) + '\n',
    )

    print(
        'FORENSIC_OUTPUT='
        'REPORT:%s|MOVED_NODE_CSV:%s|'
        'SOLVER_EXTRACT:%s|EVIDENCE:%s|PASS:YES'
        % (
            REPORT_PATH,
            MOVED_NODE_CSV_PATH,
            SOLVER_EXTRACT_PATH,
            EVIDENCE_PATH,
        )
    )


def main():
    print(
        'UCFT_BH005_R57_RP_GS_COUPLING_LOADPATH_'
        'READ_ONLY_FORENSIC_REV57D1R1_BEGIN'
    )
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('SCRIPT_BUILD_MARKER=%s' % SCRIPT_BUILD_MARKER)
    print('CAE_PATH=%s' % CAE_PATH)
    print('MODEL_NAME=%s' % MODEL_NAME)
    print('JOB_NAME=%s' % JOB_NAME)
    print('READ_ONLY_AUDIT=YES')
    print('MODEL_MODIFICATION_AUTHORIZED=NO')
    print('JOB_ACTION_AUTHORIZED=NO')
    print('MDB_SAVE_AUTHORIZED=NO')
    print('INPUT_EDIT_AUTHORIZED=NO')
    print('NEW_GS_CONSTRAINT_AUTHORIZED=NO')
    print('ROOT_CAUSE_PREDECLARED=NO')

    try:
        source_guard()
        set_context('PREFLIGHT', CAE_PATH)

        require(
            os.path.isfile(CAE_PATH),
            'CAE_NOT_FOUND',
        )
        require(
            norm_path(mdb.pathName) ==
            norm_path(CAE_PATH),
            (
                'OPEN_MDB_PATH_MISMATCH:'
                'EXPECTED=%s|ACTUAL=%s'
                % (CAE_PATH, mdb.pathName)
            ),
        )
        require(
            MODEL_NAME in repo_keys(mdb.models),
            'MODEL_NOT_FOUND',
        )
        require(
            os.path.isfile(ODB_PATH),
            'ODB_NOT_FOUND',
        )
        require(
            os.path.isfile(INP_PATH),
            'INP_NOT_FOUND',
        )

        for path in (
                REPORT_PATH,
                MOVED_NODE_CSV_PATH,
                SOLVER_EXTRACT_PATH,
                EVIDENCE_PATH):
            require(
                not os.path.exists(path),
                'OUTPUT_ALREADY_EXISTS:%s' % path,
            )

        print(
            'PREFLIGHT='
            'CAE:PASS|MODEL:PASS|ODB:PASS|INP:PASS|'
            'OUTPUTS_ABSENT:YES|PASS:YES'
        )

        cae_result = audit_cae_model()
        input_result = parse_input_file()
        extract_solver_text(input_result)
        odb_result = audit_odb(input_result)
        write_report(
            cae_result,
            input_result,
            odb_result,
        )

        print(
            'UCFT_BH005_R57D1R1_RP_GS_COUPLING_'
            'LOADPATH_FORENSIC=PASS'
        )
        print(
            'FORENSIC_CLASSIFICATION=%s'
            % odb_result['classification']
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_EXACTLY_IDENTIFIED_'
            'COUPLING_REGION_OR_POSTPROCESS_SET_MISMATCH'
        )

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
        print(
            'UCFT_BH005_R57D1R1_RP_GS_COUPLING_'
            'LOADPATH_FORENSIC=FAILED_SAFE'
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_'
            'READ_ONLY_AUDIT_STAGE'
        )

    print('MODEL_MODIFIED=NO')
    print('JOB_ACTION_PERFORMED=NO')
    print('MDB_SAVED=NO')
    print('INPUT_FILE_EDITED=NO')
    print('SCRIPT_END=NORMAL')


if __name__ == '__main__':
    main()

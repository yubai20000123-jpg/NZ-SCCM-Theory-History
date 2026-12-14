# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
import ast
import hashlib
import os
import sys
import traceback


SCRIPT_NAME = (
    'UCFT_GS_THESIS_SOURCE_CURRENT_'
    'READ_ONLY_AUDIT_REV56.py'
)
SCRIPT_REVISION = 56
SCRIPT_BUILD_MARKER = (
    'UCFT_GS_ZHOU_THESIS_SUCCESS_SOURCE_'
    'CURRENT_R50_FIVE_ITEM_READ_ONLY_AUDIT'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'

SOURCE_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary.cae',
)
CURRENT_CAE = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_AR2_BASIC_RP_'
    'ALL6_TRUNCVERIFY_R50.cae',
)

SOURCE_MODELS = (
    (
        'SOURCE_T120_SUCCESS',
        'UCFT_T120_GS_EXPLICIT',
    ),
    (
        'SOURCE_T360_SUCCESS',
        'UCFT_T360_GS_EXPLICIT',
    ),
)

CURRENT_MODELS = (
    (
        'CURRENT_R50_BASE',
        'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_R50',
    ),
    (
        'CURRENT_R51R1_DIAGNOSTIC',
        'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_'
        'GS_PERIMETER_SECONDARY_R51R1',
    ),
)

GS_PART_NAME = 'GS_SHELL_PART_V23'

SOURCE_REPORT_NAME = (
    'UCFT_GS_REV56_SOURCE_READ_ONLY_REPORT.txt'
)
SOURCE_SIGNATURE_NAME = (
    'UCFT_GS_REV56_SOURCE_SIGNATURE.txt'
)
SOURCE_EVIDENCE_NAME = (
    'UCFT_GS_REV56_SOURCE.evidence.sha256.txt'
)

CURRENT_REPORT_NAME = (
    'UCFT_GS_REV56_CURRENT_READ_ONLY_REPORT.txt'
)
CURRENT_SIGNATURE_NAME = (
    'UCFT_GS_REV56_CURRENT_SIGNATURE.txt'
)
CURRENT_EVIDENCE_NAME = (
    'UCFT_GS_REV56_CURRENT.evidence.sha256.txt'
)

COMPARISON_REPORT_NAME = (
    'UCFT_GS_REV56_SOURCE_CURRENT_FIVE_ITEM_'
    'COMPARISON.txt'
)
COMPARISON_EVIDENCE_NAME = (
    'UCFT_GS_REV56_COMPARISON.evidence.sha256.txt'
)

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT = 'NONE'


class AuditError(Exception):
    pass


def set_context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT
    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def require(condition, message):
    if not condition:
        raise AuditError(message)


def norm_path(path):
    return os.path.normcase(
        os.path.normpath(path)
    )


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def sorted_keys(repository):
    values = list(repository.keys())
    values.sort()
    return tuple(values)


def type_name(value):
    return type(value).__name__


def scalar_text(value):
    if value is None:
        return 'None'
    return str(value)


def numeric_sequence(value):
    output = []
    for item in value:
        output.append(float(item))
    return tuple(output)


def numeric_table(value):
    output = []
    for row in value:
        output.append(numeric_sequence(row))
    return tuple(output)


def object_sequence_text(values):
    output = []
    for value in values:
        output.append(scalar_text(value))
    return tuple(output)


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
    return (
        os.path.isfile(path),
        os.path.getsize(path) if os.path.isfile(path) else -1,
        sha256_file(path) if os.path.isfile(path) else 'MISSING',
    )


def source_guard():
    set_context('SOURCE_GUARD', SCRIPT_NAME)

    script_path = os.path.join(
        WORK_DIR,
        SCRIPT_NAME,
    )
    require(
        os.path.isfile(script_path),
        'SCRIPT_NOT_IN_REQUIRED_WORK_DIR',
    )

    handle = open(script_path, 'rb')
    try:
        raw = handle.read()
    finally:
        handle.close()

    if sys.version_info[0] < 3:
        text = raw
    else:
        text = raw.decode('ascii')

    tree = ast.parse(text, filename=script_path)

    forbidden_call_names = set((
        'openMdb',
        'Mdb',
        'save',
        'saveAs',
        'Job',
        'JobFromInputFile',
        'submit',
        'waitForCompletion',
        'writeInput',
        'synchVersions',
        'setValues',
        'Tie',
        'Coupling',
        'Surface',
        'Set',
        'Model',
        'ModelFromInputFile',
        'ReferencePoint',
        'DisplacementBC',
        'StaticStep',
        'ExplicitDynamicsStep',
        'generateMesh',
        'regenerate',
        'suppress',
        'resume',
        'deleteFeatures',
    ))

    forbidden_reflection_names = set((
        'getattr',
        'hasattr',
        'dir',
        'setattr',
        'delattr',
    ))

    forbidden_calls = []
    reflection_calls = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue

        call_name = None

        if isinstance(node.func, ast.Name):
            call_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            call_name = node.func.attr

        if call_name in forbidden_call_names:
            forbidden_calls.append(call_name)

        if call_name in forbidden_reflection_names:
            reflection_calls.append(call_name)

    require(
        len(forbidden_calls) == 0,
        'FORBIDDEN_MUTATING_CALLS:%s' %
        ';'.join(forbidden_calls),
    )
    require(
        len(reflection_calls) == 0,
        'FORBIDDEN_REFLECTION_CALLS:%s' %
        ';'.join(reflection_calls),
    )

    return {
        'script_path': script_path,
        'script_size': os.path.getsize(script_path),
        'script_sha256': sha256_file(script_path),
        'forbidden_calls': tuple(forbidden_calls),
        'reflection_calls': tuple(reflection_calls),
    }


def write_utf8_new(path, text):
    require(
        not os.path.exists(path),
        'OUTPUT_ALREADY_EXISTS:%s' % path,
    )

    if not isinstance(text, bytes):
        data = text.encode('utf-8')
    else:
        data = text

    handle = open(path, 'wb')
    try:
        handle.write(data)
    finally:
        handle.close()


def write_evidence(path, records):
    lines = []
    lines.append('SCRIPT_NAME=%s' % SCRIPT_NAME)
    lines.append('SCRIPT_REVISION=%d' % SCRIPT_REVISION)

    for label, file_path in records:
        identity = file_identity(file_path)
        lines.append(
            '%s=PATH:%s|PRESENT:%s|SIZE:%d|SHA256:%s' % (
                label,
                file_path,
                yes_no(identity[0]),
                identity[1],
                identity[2],
            )
        )

    write_utf8_new(
        path,
        '\n'.join(lines) + '\n',
    )


def bbox_from_nodes(part):
    require(
        len(part.nodes) > 0,
        'GS_PART_HAS_NO_NODES',
    )

    low = [
        float(part.nodes[0].coordinates[0]),
        float(part.nodes[0].coordinates[1]),
        float(part.nodes[0].coordinates[2]),
    ]
    high = list(low)

    index = 1
    while index < len(part.nodes):
        coordinates = part.nodes[index].coordinates
        axis = 0
        while axis < 3:
            value = float(coordinates[axis])
            if value < low[axis]:
                low[axis] = value
            if value > high[axis]:
                high[axis] = value
            axis += 1
        index += 1

    return (tuple(low), tuple(high))


def read_general_stiffness(section):
    set_context(
        'READ_GENERAL_STIFFNESS',
        scalar_text(section.name),
    )

    require(
        type_name(section) == 'GeneralStiffnessSection',
        'GS_SECTION_NOT_GENERAL_STIFFNESS',
    )

    record = {
        'name': scalar_text(section.name),
        'runtime_type': type_name(section),
        'stiffness_matrix':
            numeric_sequence(section.stiffnessMatrix),
        'reference_temperature':
            (
                None
                if section.referenceTemperature is None
                else float(section.referenceTemperature)
            ),
        'apply_thermal_stress':
            scalar_text(section.applyThermalStress),
        'temperature_dependency':
            scalar_text(section.temperatureDependency),
        'dependencies':
            int(section.dependencies),
        'poisson_definition':
            scalar_text(section.poissonDefinition),
        'poisson':
            float(section.poisson),
        'use_density':
            scalar_text(section.useDensity),
        'density':
            float(section.density),
        'thermal_stresses':
            numeric_sequence(section.thermalStresses),
        'scaling_data':
            numeric_table(section.scalingData),
    }

    require(
        len(record['stiffness_matrix']) == 21,
        'GENERAL_STIFFNESS_MATRIX_COUNT_NOT_21',
    )

    return record


def read_orientation_records(part):
    set_context(
        'READ_GS_ORIENTATION',
        part.name,
    )

    records = []
    index = 0

    while index < len(part.materialOrientations):
        orientation = part.materialOrientations[index]

        record = {
            'index': index,
            'runtime_type': type_name(orientation),
            'local_csys': scalar_text(
                orientation.localCsys
            ),
            'axis': scalar_text(
                orientation.axis
            ),
            'angle': float(
                orientation.angle
            ),
            'stack_direction': scalar_text(
                orientation.stackDirection
            ),
            'field_name': scalar_text(
                orientation.fieldName
            ),
            'orientation_type': scalar_text(
                orientation.orientationType
            ),
            'additional_rotation_type': scalar_text(
                orientation.additionalRotationType
            ),
            'additional_rotation_field': scalar_text(
                orientation.additionalRotationField
            ),
            'normal_axis_direction': scalar_text(
                orientation.normalAxisDirection
            ),
            'normal_axis_definition': scalar_text(
                orientation.normalAxisDefinition
            ),
            'normal_axis_datum': scalar_text(
                orientation.normalAxisDatum
            ),
            'flip_normal_direction': scalar_text(
                orientation.flipNormalDirection
            ),
            'normal_axis_vector': object_sequence_text(
                orientation.normalAxisVector
            ),
            'primary_axis_direction': scalar_text(
                orientation.primaryAxisDirection
            ),
            'primary_axis_definition': scalar_text(
                orientation.primaryAxisDefinition
            ),
            'primary_axis_datum': scalar_text(
                orientation.primaryAxisDatum
            ),
            'flip_primary_direction': scalar_text(
                orientation.flipPrimaryDirection
            ),
            'primary_axis_vector': object_sequence_text(
                orientation.primaryAxisVector
            ),
        }

        records.append(record)
        index += 1

    return tuple(records)


def read_coupling_records(model):
    set_context(
        'READ_GS_COUPLINGS',
        model.name,
    )

    records = []

    for name in sorted_keys(model.constraints):
        constraint = model.constraints[name]

        if type_name(constraint) != 'Coupling':
            continue

        if 'GS' not in name.upper():
            continue

        record = {
            'name': name,
            'runtime_type': type_name(constraint),
            'coupling_type': scalar_text(
                constraint.couplingType
            ),
            'influence_radius': scalar_text(
                constraint.influenceRadius
            ),
            'weighting_method': scalar_text(
                constraint.weightingMethod
            ),
            'local_csys': scalar_text(
                constraint.localCsys
            ),
            'u1': scalar_text(constraint.u1),
            'u2': scalar_text(constraint.u2),
            'u3': scalar_text(constraint.u3),
            'ur1': scalar_text(constraint.ur1),
            'ur2': scalar_text(constraint.ur2),
            'ur3': scalar_text(constraint.ur3),
            'surface': scalar_text(
                constraint.surface
            ),
            'control_point': scalar_text(
                constraint.controlPoint
            ),
        }

        record['five_dof_ur1_released'] = (
            record['u1'] == 'ON' and
            record['u2'] == 'ON' and
            record['u3'] == 'ON' and
            record['ur1'] == 'OFF' and
            record['ur2'] == 'ON' and
            record['ur3'] == 'ON'
        )

        records.append(record)

    return tuple(records)


def keyword_text(model):
    blocks = model.keywordBlock.sieBlocks
    output = []
    index = 0

    while index < len(blocks):
        output.append(str(blocks[index]))
        index += 1

    return '\n'.join(output)


def keyword_parameters(line):
    output = {}

    if ',' not in line:
        return output

    tokens = line.split(',')[1:]

    for token in tokens:
        token = token.strip()

        if '=' in token:
            key, value = token.split('=', 1)
            output[key.strip().lower()] = value.strip()

    return output


def read_keyword_gs_records(model):
    set_context(
        'READ_KEYWORD_GS_RECORDS',
        model.name,
    )

    text = keyword_text(model)
    lines = text.splitlines()
    tie_records = []
    coupling_records = []

    index = 0

    while index < len(lines):
        stripped = lines[index].strip()

        if (
                stripped.upper().startswith('*TIE') and
                not stripped.startswith('**')):

            params = keyword_parameters(stripped)
            name = params.get('name', '')
            data_line = ''
            cursor = index + 1

            while cursor < len(lines):
                candidate = lines[cursor].strip()

                if candidate.startswith('**') or candidate == '':
                    cursor += 1
                    continue

                if candidate.startswith('*'):
                    break

                data_line = candidate
                break

            if 'GS' in name.upper() or 'GS' in data_line.upper():
                fields = []
                for value in data_line.split(','):
                    cleaned = value.strip()
                    if cleaned:
                        fields.append(cleaned)

                secondary = (
                    fields[0] if len(fields) >= 1 else ''
                )
                main = (
                    fields[1] if len(fields) >= 2 else ''
                )

                tie_records.append({
                    'name': name,
                    'secondary': secondary,
                    'main': main,
                    'keyword_line': stripped,
                    'data_line': data_line,
                })

        if (
                stripped.upper().startswith('*COUPLING') and
                not stripped.startswith('**')):

            params = keyword_parameters(stripped)
            name = params.get(
                'constraint name',
                params.get('name', ''),
            )
            surface = params.get('surface', '')
            ref_node = params.get('ref node', '')

            if (
                    'GS' in name.upper() or
                    'GS' in surface.upper() or
                    'GS' in ref_node.upper()):

                coupling_records.append({
                    'name': name,
                    'surface': surface,
                    'ref_node': ref_node,
                    'keyword_line': stripped,
                })

        index += 1

    tie_records.sort(
        key=lambda item: (
            item['name'],
            item['secondary'],
            item['main'],
        )
    )
    coupling_records.sort(
        key=lambda item: (
            item['name'],
            item['surface'],
            item['ref_node'],
        )
    )

    return {
        'keyword_block_count':
            len(model.keywordBlock.sieBlocks),
        'keyword_text_length':
            len(text),
        'tie_records':
            tuple(tie_records),
        'coupling_records':
            tuple(coupling_records),
    }


def classify_tie_architecture(
        repository_tie_names,
        keyword_record):

    names = []
    for name in repository_tie_names:
        names.append(name.upper())

    gs_uhpc = 0
    gs_steel_full_face = 0
    perimeter = 0
    other_gs = 0

    for name in names:
        if (
                'GS_' in name and
                'UHPC' in name):
            gs_uhpc += 1
        elif (
                'GS_TO_STEEL_END' in name or
                (
                    'STEEL' in name and
                    'GS' in name and
                    'END' in name
                )):
            gs_steel_full_face += 1
        elif 'PERIMETER' in name:
            perimeter += 1
        else:
            other_gs += 1

    keyword_full_face = 0
    keyword_perimeter = 0

    for record in keyword_record['tie_records']:
        joined = (
            record['name'] + '|' +
            record['secondary'] + '|' +
            record['main']
        ).upper()

        if (
                'GS_COMPLETE_FACE' in joined and
                'SHELL_END_' in joined):
            keyword_full_face += 1

        if 'PERIMETER' in joined:
            keyword_perimeter += 1

    return {
        'gs_uhpc_tie_count': gs_uhpc,
        'gs_steel_full_face_tie_count':
            gs_steel_full_face,
        'gs_perimeter_tie_count': perimeter,
        'other_gs_tie_count': other_gs,
        'keyword_full_face_tie_count':
            keyword_full_face,
        'keyword_perimeter_tie_count':
            keyword_perimeter,
        'semantic_signature': (
            gs_uhpc,
            gs_steel_full_face,
            perimeter,
            keyword_full_face,
            keyword_perimeter,
        ),
    }


def audit_model(model_label, model_name):
    set_context('AUDIT_MODEL', model_name)

    require(
        model_name in sorted_keys(mdb.models),
        'MODEL_NOT_FOUND:%s' % model_name,
    )

    model = mdb.models[model_name]

    require(
        GS_PART_NAME in sorted_keys(model.parts),
        'GS_PART_NOT_FOUND:%s' % model_name,
    )

    part = model.parts[GS_PART_NAME]

    require(
        len(part.sectionAssignments) > 0,
        'GS_SECTION_ASSIGNMENT_EMPTY:%s' % model_name,
    )

    assigned_section_names = []

    assignment_index = 0
    while assignment_index < len(
            part.sectionAssignments):

        assignment = part.sectionAssignments[
            assignment_index]
        section_name = str(
            assignment.sectionName)

        if section_name not in assigned_section_names:
            assigned_section_names.append(
                section_name
            )

        assignment_index += 1

    general_sections = []

    for section_name in assigned_section_names:
        require(
            section_name in sorted_keys(
                model.sections
            ),
            'ASSIGNED_SECTION_NOT_IN_REPOSITORY:%s' %
            section_name,
        )

        section = model.sections[section_name]

        if type_name(section) == (
                'GeneralStiffnessSection'):
            general_sections.append(
                section_name
            )

    require(
        len(general_sections) == 1,
        (
            'GS_GENERAL_STIFFNESS_SECTION_COUNT_NOT_1:'
            'MODEL=%s|COUNT=%d|SECTIONS=%s' % (
                model_name,
                len(general_sections),
                ';'.join(general_sections),
            )
        ),
    )

    section_name = general_sections[0]
    section_record = read_general_stiffness(
        model.sections[section_name]
    )

    orientation_records = (
        read_orientation_records(part)
    )
    coupling_records = (
        read_coupling_records(model)
    )

    repository_tie_names = []

    for constraint_name in sorted_keys(
            model.constraints):

        constraint = model.constraints[
            constraint_name]

        if (
                type_name(constraint) == 'Tie' and
                'GS' in constraint_name.upper()):
            repository_tie_names.append(
                constraint_name
            )

    keyword_record = (
        read_keyword_gs_records(model)
    )

    tie_architecture = classify_tie_architecture(
        tuple(repository_tie_names),
        keyword_record,
    )

    coupling_five_dof_count = 0

    for record in coupling_records:
        if record['five_dof_ur1_released']:
            coupling_five_dof_count += 1

    result = {
        'model_label': model_label,
        'model_name': model_name,
        'gs_part_name': GS_PART_NAME,
        'gs_nodes': len(part.nodes),
        'gs_elements': len(part.elements),
        'gs_node_bbox': bbox_from_nodes(part),
        'assigned_section_names':
            tuple(assigned_section_names),
        'general_stiffness_section':
            section_record,
        'orientation_records':
            orientation_records,
        'coupling_records':
            coupling_records,
        'coupling_count':
            len(coupling_records),
        'coupling_five_dof_count':
            coupling_five_dof_count,
        'all_gs_couplings_five_dof_ur1_released':
            (
                len(coupling_records) == 2 and
                coupling_five_dof_count == 2
            ),
        'repository_gs_tie_names':
            tuple(repository_tie_names),
        'keyword_record':
            keyword_record,
        'tie_architecture':
            tie_architecture,
    }

    return result


def model_report_lines(record):
    section = record[
        'general_stiffness_section'
    ]
    tie_architecture = record[
        'tie_architecture'
    ]

    lines = []
    lines.append('MODEL_AUDIT_BEGIN')
    lines.append(
        'MODEL_LABEL=%s' %
        record['model_label']
    )
    lines.append(
        'MODEL_NAME=%s' %
        record['model_name']
    )
    lines.append(
        'GS_PART_NAME=%s' %
        record['gs_part_name']
    )
    lines.append(
        'GS_MESH=NODES:%d|ELEMENTS:%d' % (
            record['gs_nodes'],
            record['gs_elements'],
        )
    )
    lines.append(
        'GS_NODE_BBOX=%s' %
        repr(record['gs_node_bbox'])
    )

    lines.append(
        'ITEM_1_SECTION_TYPE='
        'SECTION:%s|TYPE:%s|'
        'GENERAL_STIFFNESS_SHELL:%s' % (
            section['name'],
            section['runtime_type'],
            yes_no(
                section['runtime_type'] ==
                'GeneralStiffnessSection'
            ),
        )
    )

    lines.append(
        'ITEM_2_STIFFNESS_MATRIX='
        'COUNT:%d|VALUES:%s|'
        'FULL_21_TERM_RECORD:%s' % (
            len(section['stiffness_matrix']),
            repr(section['stiffness_matrix']),
            yes_no(
                len(section[
                    'stiffness_matrix']) == 21
            ),
        )
    )
    lines.append(
        'ITEM_2_OTHER_GENERAL_SECTION_MEMBERS=%s' %
        repr({
            'reference_temperature':
                section['reference_temperature'],
            'apply_thermal_stress':
                section['apply_thermal_stress'],
            'temperature_dependency':
                section['temperature_dependency'],
            'dependencies':
                section['dependencies'],
            'poisson_definition':
                section['poisson_definition'],
            'poisson':
                section['poisson'],
            'use_density':
                section['use_density'],
            'density':
                section['density'],
            'thermal_stresses':
                section['thermal_stresses'],
            'scaling_data':
                section['scaling_data'],
        })
    )

    lines.append(
        'ITEM_3_MATERIAL_ORIENTATION_COUNT=%d' %
        len(record['orientation_records'])
    )
    lines.append(
        'ITEM_3_MATERIAL_ORIENTATIONS=%s' %
        repr(record['orientation_records'])
    )

    lines.append(
        'ITEM_4_GS_COUPLING_COUNT=%d' %
        record['coupling_count']
    )
    lines.append(
        'ITEM_4_GS_COUPLING_RECORDS=%s' %
        repr(record['coupling_records'])
    )
    lines.append(
        'ITEM_4_ALL_TWO_COUPLINGS_FIVE_DOF_'
        'UR1_RELEASED=%s' %
        yes_no(
            record[
                'all_gs_couplings_five_dof_ur1_released'
            ]
        )
    )

    lines.append(
        'ITEM_5_REPOSITORY_GS_TIE_NAMES=%s' %
        repr(record['repository_gs_tie_names'])
    )
    lines.append(
        'ITEM_5_KEYWORD_GS_TIE_RECORDS=%s' %
        repr(
            record['keyword_record'][
                'tie_records'
            ]
        )
    )
    lines.append(
        'ITEM_5_KEYWORD_GS_COUPLING_RECORDS=%s' %
        repr(
            record['keyword_record'][
                'coupling_records'
            ]
        )
    )
    lines.append(
        'ITEM_5_TIE_ARCHITECTURE=%s' %
        repr(tie_architecture)
    )
    lines.append(
        'KEYWORDBLOCK_READ_ONLY='
        'BLOCKS:%d|TEXT_LENGTH:%d|'
        'SYNCH_VERSIONS_CALLED:NO' % (
            record['keyword_record'][
                'keyword_block_count'
            ],
            record['keyword_record'][
                'keyword_text_length'
            ],
        )
    )
    lines.append('MODEL_AUDIT_END')

    return lines


def signature_record(record):
    section = record[
        'general_stiffness_section'
    ]

    orientation_signature = []

    for item in record['orientation_records']:
        copied = dict(item)
        copied.pop('index')
        orientation_signature.append(copied)

    coupling_signature = []

    for item in record['coupling_records']:
        coupling_signature.append({
            'coupling_type':
                item['coupling_type'],
            'u1': item['u1'],
            'u2': item['u2'],
            'u3': item['u3'],
            'ur1': item['ur1'],
            'ur2': item['ur2'],
            'ur3': item['ur3'],
            'five_dof_ur1_released':
                item['five_dof_ur1_released'],
        })

    coupling_signature.sort(
        key=lambda item: (
            item['u1'],
            item['u2'],
            item['u3'],
            item['ur1'],
            item['ur2'],
            item['ur3'],
        )
    )

    return {
        'model_label': record['model_label'],
        'model_name': record['model_name'],
        'section_type': section['runtime_type'],
        'stiffness_matrix':
            section['stiffness_matrix'],
        'section_full_signature': (
            section['runtime_type'],
            section['stiffness_matrix'],
            section['reference_temperature'],
            section['apply_thermal_stress'],
            section['temperature_dependency'],
            section['dependencies'],
            section['poisson_definition'],
            section['poisson'],
            section['use_density'],
            section['density'],
            section['thermal_stresses'],
            section['scaling_data'],
        ),
        'orientation_signature':
            tuple(orientation_signature),
        'coupling_signature':
            tuple(coupling_signature),
        'all_two_couplings_five_dof':
            record[
                'all_gs_couplings_five_dof_ur1_released'
            ],
        'tie_semantic_signature':
            record['tie_architecture'][
                'semantic_signature'
            ],
        'tie_repository_names':
            record['repository_gs_tie_names'],
        'tie_keyword_records':
            record['keyword_record'][
                'tie_records'
            ],
    }


def write_signature(path, records):
    lines = []
    lines.append(
        'UCFT_GS_REV56_SIGNATURE_BEGIN'
    )

    for record in records:
        signature = signature_record(record)
        lines.append(
            'AUDIT_RECORD=%s' %
            repr(signature)
        )

    lines.append(
        'UCFT_GS_REV56_SIGNATURE_END'
    )
    write_utf8_new(
        path,
        '\n'.join(lines) + '\n',
    )


def read_signature(path):
    set_context('READ_SIGNATURE', path)

    records = {}

    handle = open(path, 'rb')
    try:
        raw = handle.read()
    finally:
        handle.close()

    if sys.version_info[0] < 3:
        text = raw
    else:
        text = raw.decode('utf-8')

    for line in text.splitlines():
        if not line.startswith('AUDIT_RECORD='):
            continue

        value = line.split('=', 1)[1]
        record = ast.literal_eval(value)
        records[record['model_label']] = record

    require(
        len(records) > 0,
        'SIGNATURE_HAS_NO_RECORDS:%s' % path,
    )

    return records


def compare_signatures(
        source_records,
        current_records):

    require(
        'SOURCE_T120_SUCCESS' in source_records,
        'SOURCE_T120_SIGNATURE_MISSING',
    )
    require(
        'SOURCE_T360_SUCCESS' in source_records,
        'SOURCE_T360_SIGNATURE_MISSING',
    )

    source_t120 = source_records[
        'SOURCE_T120_SUCCESS'
    ]
    source_t360 = source_records[
        'SOURCE_T360_SUCCESS'
    ]

    lines = []
    lines.append(
        'UCFT_GS_REV56_SOURCE_CURRENT_COMPARISON_BEGIN'
    )
    lines.append(
        'THESIS_METHOD_ANCHORS='
        'GENERAL_STIFFNESS_SHELL:YES|'
        'RP_TO_GS_MIDLINE:YES|'
        'COUPLED_DOFS:U1_U2_U3_UR2_UR3|'
        'UR1_RELEASED:YES|'
        'END_INTERFACE_TIED_TO_GS_LOWER_SURFACE:YES'
    )
    lines.append(
        'SOURCE_T120_T360_BASELINE_COMPARISON='
        'SECTION_TYPE_MATCH:%s|'
        'FULL_SECTION_SIGNATURE_MATCH:%s|'
        'ORIENTATION_MATCH:%s|'
        'COUPLING_MATCH:%s|'
        'TIE_SEMANTIC_MATCH:%s' % (
            yes_no(
                source_t120['section_type'] ==
                source_t360['section_type']
            ),
            yes_no(
                source_t120[
                    'section_full_signature'] ==
                source_t360[
                    'section_full_signature']
            ),
            yes_no(
                source_t120[
                    'orientation_signature'] ==
                source_t360[
                    'orientation_signature']
            ),
            yes_no(
                source_t120[
                    'coupling_signature'] ==
                source_t360[
                    'coupling_signature']
            ),
            yes_no(
                source_t120[
                    'tie_semantic_signature'] ==
                source_t360[
                    'tie_semantic_signature']
            ),
        )
    )

    for label in sorted(current_records.keys()):
        current = current_records[label]

        item_1 = (
            current['section_type'] ==
            source_t120['section_type'] ==
            'GeneralStiffnessSection'
        )
        item_2 = (
            current['section_full_signature'] ==
            source_t120['section_full_signature']
        )
        item_3 = (
            current['orientation_signature'] ==
            source_t120['orientation_signature']
        )
        item_4 = (
            current['coupling_signature'] ==
            source_t120['coupling_signature'] and
            current['all_two_couplings_five_dof']
        )
        item_5 = (
            current['tie_semantic_signature'] ==
            source_t120['tie_semantic_signature']
        )

        lines.append(
            'FIVE_ITEM_COMPARISON='
            'CURRENT_LABEL:%s|CURRENT_MODEL:%s|'
            'ITEM1_GENERAL_STIFFNESS_TYPE:%s|'
            'ITEM2_FULL_SECTION_VALUES:%s|'
            'ITEM3_LOCAL_ORIENTATION:%s|'
            'ITEM4_RP_MIDLINE_FIVE_DOF:%s|'
            'ITEM5_TIE_ARCHITECTURE:%s|'
            'ALL_FIVE_MATCH_SUCCESS_SOURCE:%s' % (
                label,
                current['model_name'],
                yes_no(item_1),
                yes_no(item_2),
                yes_no(item_3),
                yes_no(item_4),
                yes_no(item_5),
                yes_no(
                    item_1 and
                    item_2 and
                    item_3 and
                    item_4 and
                    item_5
                ),
            )
        )

        lines.append(
            'FIVE_ITEM_DIFFERENCE_DETAIL='
            'CURRENT_LABEL:%s|'
            'SOURCE_TIE_SIGNATURE:%s|'
            'CURRENT_TIE_SIGNATURE:%s|'
            'SOURCE_COUPLING_SIGNATURE:%s|'
            'CURRENT_COUPLING_SIGNATURE:%s' % (
                label,
                repr(source_t120[
                    'tie_semantic_signature']),
                repr(current[
                    'tie_semantic_signature']),
                repr(source_t120[
                    'coupling_signature']),
                repr(current[
                    'coupling_signature']),
            )
        )

    lines.append(
        'MODEL_MODIFICATION_PERFORMED=NO'
    )
    lines.append(
        'ROOT_CAUSE_DECLARED=NO'
    )
    lines.append(
        'NEXT_STEP=MODIFY_ONLY_AN_EXACTLY_PROVEN_'
        'SOURCE_DEVIATION_OR_STOP_IF_NONE'
    )
    lines.append(
        'UCFT_GS_REV56_SOURCE_CURRENT_COMPARISON_END'
    )

    return lines


def determine_mode():
    actual = norm_path(mdb.pathName)

    if actual == norm_path(SOURCE_CAE):
        return (
            'SOURCE',
            SOURCE_MODELS,
            SOURCE_REPORT_NAME,
            SOURCE_SIGNATURE_NAME,
            SOURCE_EVIDENCE_NAME,
        )

    if actual == norm_path(CURRENT_CAE):
        return (
            'CURRENT',
            CURRENT_MODELS,
            CURRENT_REPORT_NAME,
            CURRENT_SIGNATURE_NAME,
            CURRENT_EVIDENCE_NAME,
        )

    raise AuditError(
        'UNAUTHORIZED_CAE_PATH:%s' %
        mdb.pathName
    )


def main():
    print(
        'UCFT_GS_THESIS_SOURCE_CURRENT_'
        'READ_ONLY_AUDIT_REV56_BEGIN'
    )
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print(
        'SCRIPT_BUILD_MARKER=%s' %
        SCRIPT_BUILD_MARKER
    )
    print('READ_ONLY_AUDIT=YES')
    print('MODEL_MODIFICATION_AUTHORIZED=NO')
    print('JOB_ACTION_AUTHORIZED=NO')
    print('MDB_SAVE_AUTHORIZED=NO')
    print('DIRECT_INP_EDIT=NO')
    print('KEYWORDBLOCK_SYNCH_AUTHORIZED=NO')
    print('ROOT_CAUSE_PREDECLARED=NO')

    guard = source_guard()

    print(
        'SOURCE_GUARD='
        'SIZE:%d|SHA256:%s|'
        'MUTATING_CALLS:0|REFLECTION_CALLS:0|'
        'PASS:YES' % (
            guard['script_size'],
            guard['script_sha256'],
        )
    )

    mode, targets, report_name, signature_name, evidence_name = (
        determine_mode()
    )

    report_path = os.path.join(
        WORK_DIR,
        report_name,
    )
    signature_path = os.path.join(
        WORK_DIR,
        signature_name,
    )
    evidence_path = os.path.join(
        WORK_DIR,
        evidence_name,
    )

    require(
        not os.path.exists(report_path),
        'REPORT_ALREADY_EXISTS',
    )
    require(
        not os.path.exists(signature_path),
        'SIGNATURE_ALREADY_EXISTS',
    )
    require(
        not os.path.exists(evidence_path),
        'EVIDENCE_ALREADY_EXISTS',
    )

    cae_before = file_identity(mdb.pathName)
    model_names_before = sorted_keys(mdb.models)
    job_names_before = sorted_keys(mdb.jobs)

    for label, model_name in targets:
        require(
            model_name in model_names_before,
            'TARGET_MODEL_NOT_FOUND:%s|%s' % (
                label,
                model_name,
            ),
        )

    print(
        'PREFLIGHT='
        'MODE:%s|CAE:%s|TARGET_COUNT:%d|'
        'OUTPUTS_ABSENT:YES|PASS:YES' % (
            mode,
            mdb.pathName,
            len(targets),
        )
    )

    records = []

    for label, model_name in targets:
        record = audit_model(
            label,
            model_name,
        )
        records.append(record)

        print(
            'MODEL_AUDIT='
            'LABEL:%s|MODEL:%s|'
            'SECTION_TYPE:%s|'
            'STIFFNESS_COUNT:%d|'
            'ORIENTATION_COUNT:%d|'
            'COUPLING_COUNT:%d|'
            'FIVE_DOF_COUNT:%d|'
            'TIE_SIGNATURE:%s|PASS:YES' % (
                label,
                model_name,
                record[
                    'general_stiffness_section'
                ]['runtime_type'],
                len(
                    record[
                        'general_stiffness_section'
                    ]['stiffness_matrix']
                ),
                len(record[
                    'orientation_records']),
                record['coupling_count'],
                record[
                    'coupling_five_dof_count'],
                repr(
                    record[
                        'tie_architecture'
                    ]['semantic_signature']
                ),
            )
        )

    report_lines = []
    report_lines.append(
        'UCFT_GS_REV56_%s_REPORT_BEGIN' %
        mode
    )
    report_lines.append(
        'CAE_PATH=%s' % mdb.pathName
    )
    report_lines.append(
        'THESIS_EVIDENCE_BOUNDARY='
        'GENERAL_STIFFNESS_SHELL;'
        'RP_TO_GS_MIDLINE;'
        'U1_U2_U3_UR2_UR3_COUPLED;'
        'UR1_RELEASED;'
        'GS_LOWER_SURFACE_TIED_TO_END_INTERFACE'
    )
    report_lines.append(
        'SUCCESS_SOURCE_AND_THESIS_ARE_REPORTED_'
        'SEPARATELY=YES'
    )
    report_lines.append(
        'NO_SILENT_RECONCILIATION=YES'
    )

    for record in records:
        report_lines.extend(
            model_report_lines(record)
        )

    report_lines.append(
        'MODEL_MODIFIED=NO'
    )
    report_lines.append(
        'JOB_ACTION_PERFORMED=NO'
    )
    report_lines.append(
        'MDB_SAVED=NO'
    )
    report_lines.append(
        'KEYWORDBLOCK_SYNCH_PERFORMED=NO'
    )
    report_lines.append(
        'UCFT_GS_REV56_%s_REPORT_END' %
        mode
    )

    write_utf8_new(
        report_path,
        '\n'.join(report_lines) + '\n',
    )
    write_signature(
        signature_path,
        records,
    )

    cae_after = file_identity(mdb.pathName)
    model_names_after = sorted_keys(mdb.models)
    job_names_after = sorted_keys(mdb.jobs)

    require(
        cae_before == cae_after,
        'CAE_FILE_IDENTITY_CHANGED',
    )
    require(
        model_names_before ==
        model_names_after,
        'MODEL_REPOSITORY_CHANGED',
    )
    require(
        job_names_before ==
        job_names_after,
        'JOB_REPOSITORY_CHANGED',
    )

    write_evidence(
        evidence_path,
        (
            ('OPEN_CAE', mdb.pathName),
            ('SCRIPT', guard['script_path']),
            ('REPORT', report_path),
            ('SIGNATURE', signature_path),
        ),
    )

    print(
        'AUDIT_OUTPUT='
        'MODE:%s|REPORT:%s|SIGNATURE:%s|'
        'EVIDENCE:%s|PASS:YES' % (
            mode,
            report_path,
            signature_path,
            evidence_path,
        )
    )

    source_signature_path = os.path.join(
        WORK_DIR,
        SOURCE_SIGNATURE_NAME,
    )
    current_signature_path = os.path.join(
        WORK_DIR,
        CURRENT_SIGNATURE_NAME,
    )

    if (
            os.path.isfile(source_signature_path) and
            os.path.isfile(current_signature_path)):

        comparison_path = os.path.join(
            WORK_DIR,
            COMPARISON_REPORT_NAME,
        )
        comparison_evidence_path = os.path.join(
            WORK_DIR,
            COMPARISON_EVIDENCE_NAME,
        )

        require(
            not os.path.exists(comparison_path),
            'COMPARISON_REPORT_ALREADY_EXISTS',
        )
        require(
            not os.path.exists(
                comparison_evidence_path),
            'COMPARISON_EVIDENCE_ALREADY_EXISTS',
        )

        source_records = read_signature(
            source_signature_path
        )
        current_records = read_signature(
            current_signature_path
        )
        comparison_lines = compare_signatures(
            source_records,
            current_records,
        )

        write_utf8_new(
            comparison_path,
            '\n'.join(comparison_lines) + '\n',
        )
        write_evidence(
            comparison_evidence_path,
            (
                (
                    'SOURCE_SIGNATURE',
                    source_signature_path,
                ),
                (
                    'CURRENT_SIGNATURE',
                    current_signature_path,
                ),
                (
                    'COMPARISON_REPORT',
                    comparison_path,
                ),
            ),
        )

        print(
            'AUTOMATIC_FIVE_ITEM_COMPARISON='
            'REPORT:%s|EVIDENCE:%s|PASS:YES' % (
                comparison_path,
                comparison_evidence_path,
            )
        )
    else:
        print(
            'AUTOMATIC_FIVE_ITEM_COMPARISON='
            'STATUS:WAITING_FOR_OTHER_CAE_AUDIT|'
            'SOURCE_SIGNATURE_PRESENT:%s|'
            'CURRENT_SIGNATURE_PRESENT:%s' % (
                yes_no(os.path.isfile(
                    source_signature_path)),
                yes_no(os.path.isfile(
                    current_signature_path)),
            )
        )

    print(
        'READ_ONLY_INVARIANTS='
        'CAE_IDENTITY:PASS|MODELS:UNCHANGED|'
        'JOBS:UNCHANGED|PASS:YES'
    )
    print(
        'UCFT_GS_THESIS_SOURCE_CURRENT_'
        'READ_ONLY_AUDIT_REV56=PASS'
    )
    print(
        'NEXT_STEP=RUN_THE_SAME_SCRIPT_IN_THE_'
        'OTHER_EXACT_CAE_OR_REVIEW_COMPARISON'
    )
    print('SCRIPT_END=NORMAL')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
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
            type(exc).__name__
        )
        print(
            'EXCEPTION_MESSAGE=%s' %
            scalar_text(exc)
        )
        traceback.print_exc()
        print(
            'UCFT_GS_THESIS_SOURCE_CURRENT_'
            'READ_ONLY_AUDIT_REV56=FAILED_SAFE'
        )
        print('MODEL_MODIFIED=NO')
        print('JOB_ACTION_PERFORMED=NO')
        print('MDB_SAVED=NO')
        print('KEYWORDBLOCK_SYNCH_PERFORMED=NO')
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_'
            'READ_ONLY_AUDIT_STAGE'
        )
        print('SCRIPT_END=NORMAL')

# -*- coding: ascii -*-
from abaqus import mdb
import os
import traceback


SCRIPT_NAME = 'UCFT_MODULE_4_SHELL_SECTION_MEMBER_PREFLIGHT_PROBE.py'
SCRIPT_REVISION = 1
EXPECTED_CAE_PATH = r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'

MODEL_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT'),
)

HOMOGENEOUS_SHELL_SECTION_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707', 'Q355-4mm'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707', 'Q355-4mm'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT',
     'Section-5-_PICKEDSET61'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT',
     'Section-6-_I2'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT',
     'Section-7-_I3'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT',
     'Section-5-_PICKEDSET61'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT',
     'Section-6-_I2'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT',
     'Section-7-_I3'),
)

SHELL_PART_ASSIGNMENT_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707', 'c-s-shell'),
    ('T120_NATIVE_COPY', 'Buckle-Test-T120-0707',
     'c-s-shell-Copy'),
    ('T120_NATIVE_COPY2', 'Buckle-Test-T120-0707',
     'c-s-shell-Copy2'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707',
     'c-s-shell'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT',
     'C-S-SHELL'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT',
     'C-S-SHELL'),
)

EXPECTED_HOMOGENEOUS_SHELL_SECTION_COUNT = 8
THICKNESS_COMPARISON_TOLERANCE = 1.0e-12

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_SECTION_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_ASSIGNMENT_INDEX = -1


class AuditContractError(Exception):
    pass


def set_context(stage, object_type, model_name, section_name,
                part_name, assignment_index):
    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_SECTION_NAME
    global CURRENT_PART_NAME
    global CURRENT_ASSIGNMENT_INDEX

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_SECTION_NAME = section_name
    CURRENT_PART_NAME = part_name
    CURRENT_ASSIGNMENT_INDEX = assignment_index


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def scalar_text(value):
    if value is None:
        return 'None'
    return str(value)


def sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort()
    return tuple(keys)


def type_name(value):
    return type(value).__name__


def type_qualified_name(value):
    value_type = type(value)
    return '%s.%s' % (
        value_type.__module__, value_type.__name__)


def tuple_text(values):
    if not values:
        return 'NONE'
    return ';'.join([scalar_text(value) for value in values])


def float_equal(left, right, tolerance):
    return abs(float(left) - float(right)) <= tolerance


def normalized_offset_from_type(offset_type, offset_value):
    offset_type_text = str(offset_type)
    if offset_type_text == 'TOP_SURFACE':
        return 0.5
    if offset_type_text == 'BOTTOM_SURFACE':
        return -0.5
    if offset_type_text == 'MIDDLE_SURFACE':
        return 0.0
    if offset_type_text == 'SINGLE_VALUE':
        return float(offset_value)
    return None


def capture_snapshot():
    snapshot = {
        'model_names': sorted_keys(mdb.models),
        'job_names': sorted_keys(mdb.jobs),
        'mdb_path_name': str(mdb.pathName),
        'working_directory': os.getcwd(),
        'models': {},
    }

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        model_record = {
            'section_names': sorted_keys(model.sections),
            'material_names': sorted_keys(model.materials),
            'part_names': sorted_keys(model.parts),
            'sections': {},
            'parts': {},
        }

        for section_name in model_record['section_names']:
            section_object = model.sections[section_name]
            model_record['sections'][section_name] = (
                type_qualified_name(section_object),
                str(section_object.name),
            )

        for part_name in model_record['part_names']:
            part = model.parts[part_name]
            assignment_records = []
            assignment_index = 0
            while assignment_index < len(part.sectionAssignments):
                assignment = part.sectionAssignments[assignment_index]
                assignment_records.append((
                    str(assignment.sectionName),
                    str(assignment.suppressed),
                    float(assignment.offset),
                    str(assignment.offsetType),
                    str(assignment.offsetField),
                    str(assignment.thicknessAssignment),
                    str(assignment.region),
                ))
                assignment_index += 1

            model_record['parts'][part_name] = (
                len(part.cells),
                len(part.faces),
                len(part.edges),
                len(part.vertices),
                len(part.nodes),
                len(part.elements),
                tuple(assignment_records),
            )

        snapshot['models'][model_label] = model_record

    return snapshot


def compare_snapshots(before_snapshot, after_snapshot):
    checks = (
        ('MODEL_NAMES_UNCHANGED',
         before_snapshot['model_names'] ==
         after_snapshot['model_names']),
        ('JOB_NAMES_UNCHANGED',
         before_snapshot['job_names'] ==
         after_snapshot['job_names']),
        ('MDB_PATH_NAME_UNCHANGED',
         before_snapshot['mdb_path_name'] ==
         after_snapshot['mdb_path_name']),
        ('WORKING_DIRECTORY_UNCHANGED',
         before_snapshot['working_directory'] ==
         after_snapshot['working_directory']),
        ('MODEL_SECTION_AND_PART_STATE_UNCHANGED',
         before_snapshot['models'] ==
         after_snapshot['models']),
    )

    all_pass = True
    for check_name, check_value in checks:
        print('%s=%s' % (
            check_name, yes_no(check_value)))
        if not check_value:
            all_pass = False

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if all_pass else 'FAIL'))
    return all_pass


def validate_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS', 'MDB',
        'NONE', 'NONE', 'NONE', -1)

    print('EXACT_TARGET_VALIDATION_BEGIN')
    print('EXPECTED_CAE_PATH=%s' % EXPECTED_CAE_PATH)
    print('ACTUAL_CAE_PATH=%s' % str(mdb.pathName))

    path_match = (
        os.path.normcase(os.path.normpath(str(mdb.pathName))) ==
        os.path.normcase(os.path.normpath(EXPECTED_CAE_PATH)))
    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(path_match))

    all_pass = path_match

    for model_label, model_name in MODEL_TARGETS:
        present = model_name in mdb.models.keys()
        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label, model_name, yes_no(present)))
        if not present:
            all_pass = False

    for model_label, model_name, section_name in (
            HOMOGENEOUS_SHELL_SECTION_TARGETS):
        present = False
        type_match = False
        if model_name in mdb.models.keys():
            model = mdb.models[model_name]
            present = section_name in model.sections.keys()
            if present:
                type_match = (
                    type_name(model.sections[section_name]) ==
                    'HomogeneousShellSection')

        print(
            'HOMOGENEOUS_SHELL_SECTION_TARGET='
            '%s|%s|%s|PRESENT=%s|TYPE_MATCH=%s' %
            (
                model_label,
                model_name,
                section_name,
                yes_no(present),
                yes_no(type_match),
            ))

        if not present or not type_match:
            all_pass = False

    for model_label, model_name, part_name in (
            SHELL_PART_ASSIGNMENT_TARGETS):
        present = False
        if model_name in mdb.models.keys():
            present = (
                part_name in
                mdb.models[model_name].parts.keys())

        print('SHELL_PART_ASSIGNMENT_TARGET='
              '%s|%s|%s|PRESENT=%s' %
              (
                  model_label,
                  model_name,
                  part_name,
                  yes_no(present),
              ))

        if not present:
            all_pass = False

    print('EXACT_TARGET_VALIDATION=%s' % (
        'PASS' if all_pass else 'FAIL'))
    print('EXACT_TARGET_VALIDATION_END')

    if not all_pass:
        raise AuditContractError(
            'EXACT_TARGET_VALIDATION_FAILED')


def read_homogeneous_shell_section(model_label, model_name,
                                   section_name):
    set_context(
        'READ_HOMOGENEOUS_SHELL_SECTION_MEMBERS',
        'HomogeneousShellSection',
        model_name, section_name, 'NONE', -1)

    model = mdb.models[model_name]
    section_object = model.sections[section_name]

    record = {
        'model_label': model_label,
        'model_name': model_name,
        'section_name': section_name,
        'runtime_type': type_qualified_name(section_object),
        'name': section_object.name,
        'material': section_object.material,
        'thickness': section_object.thickness,
        'numIntPts': section_object.numIntPts,
        'thicknessType': section_object.thicknessType,
        'preIntegrate': section_object.preIntegrate,
        'poissonDefinition': section_object.poissonDefinition,
        'poisson': section_object.poisson,
        'integrationRule': section_object.integrationRule,
        'temperature': section_object.temperature,
        'idealization': section_object.idealization,
        'nTemp': section_object.nTemp,
        'thicknessModulus': section_object.thicknessModulus,
        'useDensity': section_object.useDensity,
        'density': section_object.density,
        'thicknessField': section_object.thicknessField,
        'nodalThicknessField':
            section_object.nodalThicknessField,
    }

    record['material_resolved'] = (
        record['material'] in model.materials.keys())
    record['name_matches_repository_key'] = (
        str(record['name']) == str(section_name))

    signature = (
        str(record['material']),
        float(record['thickness']),
        int(record['numIntPts']),
        str(record['thicknessType']),
        str(record['preIntegrate']),
        str(record['poissonDefinition']),
        float(record['poisson']),
        str(record['integrationRule']),
        str(record['temperature']),
        str(record['idealization']),
        str(record['nTemp']),
        str(record['thicknessModulus']),
        str(record['useDensity']),
        float(record['density']),
        str(record['thicknessField']),
        str(record['nodalThicknessField']),
    )
    record['signature'] = signature

    print('HOMOGENEOUS_SHELL_SECTION_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SECTION_REPOSITORY_KEY=%s' % section_name)
    print('SECTION_RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('SECTION_NAME_MEMBER=%s' % (
        scalar_text(record['name'])))
    print('SECTION_NAME_MATCHES_REPOSITORY_KEY=%s' % yes_no(
        record['name_matches_repository_key']))
    print('MATERIAL=%s' % scalar_text(record['material']))
    print('MATERIAL_RESOLVED_IN_MODEL=%s' % yes_no(
        record['material_resolved']))
    print('THICKNESS=%.12g' % float(record['thickness']))
    print('NUM_INT_PTS=%d' % int(record['numIntPts']))
    print('THICKNESS_TYPE=%s' % scalar_text(
        record['thicknessType']))
    print('PRE_INTEGRATE=%s' % scalar_text(
        record['preIntegrate']))
    print('POISSON_DEFINITION=%s' % scalar_text(
        record['poissonDefinition']))
    print('POISSON=%.12g' % float(record['poisson']))
    print('INTEGRATION_RULE=%s' % scalar_text(
        record['integrationRule']))
    print('TEMPERATURE=%s' % scalar_text(
        record['temperature']))
    print('IDEALIZATION=%s' % scalar_text(
        record['idealization']))
    print('N_TEMP=%s' % scalar_text(record['nTemp']))
    print('THICKNESS_MODULUS=%s' % scalar_text(
        record['thicknessModulus']))
    print('USE_DENSITY=%s' % scalar_text(
        record['useDensity']))
    print('SECTION_DENSITY=%.12g' % float(
        record['density']))
    print('THICKNESS_FIELD=%s' % scalar_text(
        record['thicknessField']))
    print('NODAL_THICKNESS_FIELD=%s' % scalar_text(
        record['nodalThicknessField']))
    print('REBAR_LAYERS_MEMBER_AUDITED=NO')
    print('TRANSVERSE_SHEAR_MEMBER_AUDITED=NO')
    print('HOMOGENEOUS_SHELL_SECTION_RECORD_END')

    return record


def audit_homogeneous_shell_sections():
    print('HOMOGENEOUS_SHELL_SECTION_MEMBER_AUDIT_BEGIN')

    records = {}
    all_name_members_valid = True
    all_materials_resolved = True

    for model_label, model_name, section_name in (
            HOMOGENEOUS_SHELL_SECTION_TARGETS):
        record = read_homogeneous_shell_section(
            model_label, model_name, section_name)
        key = (model_label, section_name)
        records[key] = record

        if not record['name_matches_repository_key']:
            all_name_members_valid = False
        if not record['material_resolved']:
            all_materials_resolved = False

    actual_count = len(records)

    print('HOMOGENEOUS_SHELL_SECTION_TARGET_COUNT=%d' % (
        actual_count))
    print('EXPECTED_HOMOGENEOUS_SHELL_SECTION_TARGET_COUNT=%d' % (
        EXPECTED_HOMOGENEOUS_SHELL_SECTION_COUNT))
    print('HOMOGENEOUS_SHELL_SECTION_TARGET_COUNT_MATCH=%s' % yes_no(
        actual_count ==
        EXPECTED_HOMOGENEOUS_SHELL_SECTION_COUNT))
    print('HOMOGENEOUS_SHELL_SECTION_NAME_MEMBER_CONTRACT=%s' % yes_no(
        all_name_members_valid))
    print('HOMOGENEOUS_SHELL_SECTION_MATERIAL_RESOLUTION=%s' % yes_no(
        all_materials_resolved))

    native_t120 = records[('T120_NATIVE', 'Q355-4mm')]
    native_t360 = records[('T360_NATIVE', 'Q355-4mm')]

    native_signature_match = (
        native_t120['signature'] ==
        native_t360['signature'])
    native_thickness_match = float_equal(
        native_t120['thickness'],
        native_t360['thickness'],
        THICKNESS_COMPARISON_TOLERANCE)
    native_thickness_is_4 = (
        float_equal(
            native_t120['thickness'], 4.0,
            THICKNESS_COMPARISON_TOLERANCE) and
        float_equal(
            native_t360['thickness'], 4.0,
            THICKNESS_COMPARISON_TOLERANCE))

    print('NATIVE_Q355_4MM_FULL_MEMBER_SIGNATURE_MATCH=%s' % yes_no(
        native_signature_match))
    print('NATIVE_Q355_4MM_THICKNESS_MATCH=%s' % yes_no(
        native_thickness_match))
    print('NATIVE_Q355_4MM_THICKNESS_IS_4_MM=%s' % yes_no(
        native_thickness_is_4))

    analysis_pair_names = (
        'Section-5-_PICKEDSET61',
        'Section-6-_I2',
        'Section-7-_I3',
    )

    all_analysis_pairs_match = True
    all_analysis_thickness_match_native = True

    for section_name in analysis_pair_names:
        t120_record = records[('T120_ANALYSIS', section_name)]
        t360_record = records[('T360_ANALYSIS', section_name)]

        pair_match = (
            t120_record['signature'] ==
            t360_record['signature'])
        if not pair_match:
            all_analysis_pairs_match = False

        t120_thickness_match_native = float_equal(
            t120_record['thickness'],
            native_t120['thickness'],
            THICKNESS_COMPARISON_TOLERANCE)
        t360_thickness_match_native = float_equal(
            t360_record['thickness'],
            native_t360['thickness'],
            THICKNESS_COMPARISON_TOLERANCE)

        if (not t120_thickness_match_native or
                not t360_thickness_match_native):
            all_analysis_thickness_match_native = False

        print('ANALYSIS_SECTION_PAIR=%s|'
              'T120_T360_FULL_MEMBER_SIGNATURE_MATCH=%s|'
              'T120_THICKNESS_MATCH_NATIVE=%s|'
              'T360_THICKNESS_MATCH_NATIVE=%s' %
              (
                  section_name,
                  yes_no(pair_match),
                  yes_no(t120_thickness_match_native),
                  yes_no(t360_thickness_match_native),
              ))

    print('ALL_ANALYSIS_HOMOGENEOUS_SHELL_SECTION_PAIRS_MATCH=%s' % yes_no(
        all_analysis_pairs_match))
    print('ALL_ANALYSIS_SHELL_THICKNESSES_MATCH_NATIVE=%s' % yes_no(
        all_analysis_thickness_match_native))

    print('HOMOGENEOUS_SHELL_SECTION_MEMBER_AUDIT_END')

    required_contract = (
        actual_count ==
        EXPECTED_HOMOGENEOUS_SHELL_SECTION_COUNT and
        all_name_members_valid and
        all_materials_resolved and
        native_signature_match and
        native_thickness_match and
        all_analysis_pairs_match and
        all_analysis_thickness_match_native)

    return {
        'records': records,
        'required_contract': required_contract,
        'native_thickness_is_4': native_thickness_is_4,
    }


def resolve_assignment_set(part, region):
    if not isinstance(region, tuple):
        return None
    if len(region) != 5:
        return None
    if tuple([type_name(item) for item in region]) != (
            'str', 'str', 'int', 'int', 'int'):
        return None

    set_name = region[0]

    if set_name in part.allSets.keys():
        return {
            'set_name': set_name,
            'repository': 'PART_ALLSETS',
            'set_object': part.allSets[set_name],
        }

    if set_name in part.allInternalSets.keys():
        return {
            'set_name': set_name,
            'repository': 'PART_ALLINTERNALSETS',
            'set_object': part.allInternalSets[set_name],
        }

    return None


def audit_shell_assignment_reference_surfaces(section_records):
    print('SHELL_ASSIGNMENT_REFERENCE_SURFACE_AUDIT_BEGIN')

    all_regions_resolved = True
    all_sections_resolved = True
    all_thicknesses_positive = True
    records = {}

    for model_label, model_name, part_name in (
            SHELL_PART_ASSIGNMENT_TARGETS):
        model = mdb.models[model_name]
        part = model.parts[part_name]

        assignment_index = 0
        while assignment_index < len(part.sectionAssignments):
            set_context(
                'READ_SHELL_ASSIGNMENT_REFERENCE_SURFACE',
                'SectionAssignment',
                model_name, 'NONE', part_name,
                assignment_index)

            assignment = part.sectionAssignments[
                assignment_index]
            section_name = assignment.sectionName
            section_resolved = (
                section_name in model.sections.keys())
            if not section_resolved:
                all_sections_resolved = False
                thickness = None
            else:
                section_object = model.sections[section_name]
                if type_name(section_object) != (
                        'HomogeneousShellSection'):
                    raise AuditContractError(
                        'TARGET_SHELL_PART_ASSIGNED_NON_'
                        'HOMOGENEOUS_SHELL_SECTION')
                thickness = float(section_object.thickness)
                if thickness <= 0.0:
                    all_thicknesses_positive = False

            region_record = resolve_assignment_set(
                part, assignment.region)
            if region_record is None:
                all_regions_resolved = False

            normalized_offset = normalized_offset_from_type(
                assignment.offsetType, assignment.offset)
            physical_shift = None
            if (normalized_offset is not None and
                    thickness is not None):
                physical_shift = (
                    normalized_offset * thickness)

            set_name = 'NOT_RESOLVED'
            set_repository = 'NOT_RESOLVED'
            face_count = -1
            element_count = -1
            node_count = -1

            if region_record is not None:
                set_name = region_record['set_name']
                set_repository = region_record['repository']
                set_object = region_record['set_object']
                face_count = len(set_object.faces)
                element_count = len(set_object.elements)
                node_count = len(set_object.nodes)

            record_key = (
                model_label, part_name, assignment_index)
            records[record_key] = {
                'model_label': model_label,
                'model_name': model_name,
                'part_name': part_name,
                'assignment_index': assignment_index,
                'section_name': section_name,
                'section_resolved': section_resolved,
                'thickness': thickness,
                'offset': float(assignment.offset),
                'offset_type': str(assignment.offsetType),
                'normalized_offset': normalized_offset,
                'physical_shift': physical_shift,
                'set_name': set_name,
                'set_repository': set_repository,
                'face_count': face_count,
                'element_count': element_count,
                'node_count': node_count,
            }

            print('SHELL_ASSIGNMENT_REFERENCE_SURFACE_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('MODEL_NAME=%s' % model_name)
            print('PART_NAME=%s' % part_name)
            print('SECTION_ASSIGNMENT_INDEX=%d' % (
                assignment_index))
            print('SECTION_NAME=%s' % section_name)
            print('SECTION_RESOLVED=%s' % yes_no(
                section_resolved))
            print('SECTION_THICKNESS_MM=%s' % (
                'NOT_AVAILABLE'
                if thickness is None
                else '%.12g' % thickness))
            print('REGION_SET_NAME=%s' % set_name)
            print('REGION_SET_REPOSITORY=%s' % (
                set_repository))
            print('REGION_FACE_COUNT=%d' % face_count)
            print('REGION_NODE_COUNT=%d' % node_count)
            print('REGION_ELEMENT_COUNT=%d' % element_count)
            print('OFFSET_TYPE=%s' % str(
                assignment.offsetType))
            print('OFFSET_MEMBER_VALUE=%.12g' % float(
                assignment.offset))
            print('EQUIVALENT_NORMALIZED_OFFSET=%s' % (
                'NOT_AVAILABLE'
                if normalized_offset is None
                else '%.12g' % normalized_offset))
            print('REFERENCE_SURFACE_SHIFT_FROM_MIDSURFACE_MM=%s' % (
                'NOT_AVAILABLE'
                if physical_shift is None
                else '%.12g' % physical_shift))
            print('SHIFT_SIGN_CONVENTION='
                  'POSITIVE_ALONG_SHELL_NORMAL')
            print('SHELL_ASSIGNMENT_REFERENCE_SURFACE_RECORD_END')

            assignment_index += 1

    copy_bottom_record = records[
        ('T120_NATIVE_COPY', 'c-s-shell-Copy', 0)]
    copy2_top_record = records[
        ('T120_NATIVE_COPY2', 'c-s-shell-Copy2', 0)]

    same_region_name = (
        copy_bottom_record['set_name'] ==
        copy2_top_record['set_name'])
    same_region_face_count = (
        copy_bottom_record['face_count'] ==
        copy2_top_record['face_count'])
    same_section_name = (
        copy_bottom_record['section_name'] ==
        copy2_top_record['section_name'])
    same_thickness = float_equal(
        copy_bottom_record['thickness'],
        copy2_top_record['thickness'],
        THICKNESS_COMPARISON_TOLERANCE)

    top_minus_bottom_separation = (
        copy2_top_record['physical_shift'] -
        copy_bottom_record['physical_shift'])

    print('COPY_VS_COPY2_PICKEDSET139_COMPARISON_BEGIN')
    print('REGION_SET_NAME_MATCH=%s' % yes_no(
        same_region_name))
    print('REGION_FACE_COUNT_MATCH=%s' % yes_no(
        same_region_face_count))
    print('SECTION_NAME_MATCH=%s' % yes_no(
        same_section_name))
    print('SECTION_THICKNESS_MATCH=%s' % yes_no(
        same_thickness))
    print('COPY_OFFSET_TYPE=%s' % (
        copy_bottom_record['offset_type']))
    print('COPY2_OFFSET_TYPE=%s' % (
        copy2_top_record['offset_type']))
    print('COPY_REFERENCE_SURFACE_SHIFT_MM=%.12g' % (
        copy_bottom_record['physical_shift']))
    print('COPY2_REFERENCE_SURFACE_SHIFT_MM=%.12g' % (
        copy2_top_record['physical_shift']))
    print('TOP_MINUS_BOTTOM_REFERENCE_SURFACE_'
          'SEPARATION_MM=%.12g' % (
              top_minus_bottom_separation))
    print('SEPARATION_EQUALS_SECTION_THICKNESS=%s' % yes_no(
        float_equal(
            top_minus_bottom_separation,
            copy2_top_record['thickness'],
            THICKNESS_COMPARISON_TOLERANCE)))
    print('GEOMETRY_CAUSAL_RELATION_CONFIRMED=NO')
    print('COPY_VS_COPY2_PICKEDSET139_COMPARISON_END')

    required_contract = (
        all_regions_resolved and
        all_sections_resolved and
        all_thicknesses_positive and
        same_region_name and
        same_region_face_count and
        same_section_name and
        same_thickness and
        float_equal(
            top_minus_bottom_separation,
            copy2_top_record['thickness'],
            THICKNESS_COMPARISON_TOLERANCE))

    print('SHELL_ASSIGNMENT_REGION_RESOLUTION_CONTRACT=%s' % yes_no(
        all_regions_resolved))
    print('SHELL_ASSIGNMENT_SECTION_RESOLUTION_CONTRACT=%s' % yes_no(
        all_sections_resolved))
    print('SHELL_SECTION_POSITIVE_THICKNESS_CONTRACT=%s' % yes_no(
        all_thicknesses_positive))
    print('SHELL_ASSIGNMENT_REFERENCE_SURFACE_CONTRACT=%s' % yes_no(
        required_contract))
    print('SHELL_ASSIGNMENT_REFERENCE_SURFACE_AUDIT_END')

    return {
        'required_contract': required_contract,
        'records': records,
        'top_minus_bottom_separation':
            top_minus_bottom_separation,
    }


def evaluate_contracts(section_result, assignment_result):
    set_context(
        'EVALUATE_MODULE_4_SHELL_SECTION_MEMBER_CONTRACTS',
        'AuditContract',
        'NONE', 'NONE', 'NONE', -1)

    section_contract = section_result[
        'required_contract']
    assignment_contract = assignment_result[
        'required_contract']

    all_required = (
        section_contract and assignment_contract)

    print('MODULE_4_SHELL_SECTION_MEMBER_CONTRACT_SUMMARY_BEGIN')
    print('HOMOGENEOUS_SHELL_SECTION_MEMBER_CONTRACT=%s' % yes_no(
        section_contract))
    print('SHELL_ASSIGNMENT_REFERENCE_SURFACE_CONTRACT=%s' % yes_no(
        assignment_contract))
    print('NATIVE_Q355_4MM_THICKNESS_IS_4_MM=%s' % yes_no(
        section_result['native_thickness_is_4']))
    print('COPY_COPY2_TOP_MINUS_BOTTOM_SEPARATION_MM=%.12g' % (
        assignment_result['top_minus_bottom_separation']))
    print('COPY2_4MM_GEOMETRY_TO_SECTION_OFFSET_'
          'CAUSAL_RELATION=NOT_YET_CONFIRMED')
    print('MATERIAL_ORIENTATION_ASSIGNMENTS_AUDITED=NO')
    print('EXPLICIT_ELEMENT_NORMAL_ASSIGNMENTS_AUDITED=NO')
    print('NODAL_NORMAL_DEFINITIONS_AUDITED=NO')
    print('GENERAL_STIFFNESS_SECTION_MEMBER_AUDITED=NO')
    print('HOMOGENEOUS_SOLID_SECTION_MEMBER_AUDITED=NO')
    print('BEAM_SECTION_MEMBER_AUDITED=NO')
    print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
    print('NEXT_STEP='
          'GENERATE_MODULE_4_OFFSET_GEOMETRY_AND_'
          'ORIENTATION_PREFLIGHT_PROBE')
    print('MODULE_4_SHELL_SECTION_MEMBER_CONTRACT_SUMMARY_END')

    return all_required


def print_header():
    print('MODULE_4_SHELL_SECTION_MEMBER_PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_SCOPE='
          'HOMOGENEOUS_SHELL_SECTION_MEMBERS_AND_'
          'REFERENCE_SURFACE_OFFSETS')
    print('PREVIOUS_PREFLIGHT_STATE='
          'MODULE_4_RUNTIME_PREFLIGHT_REV3_PASS')
    print('READ_ONLY_AUDIT=YES')
    print('TARGET_SECTION_TYPE=HomogeneousShellSection')
    print('TYPE_MEMBER_ACCESS_METHOD='
          'EXPLICIT_DIRECT_MEMBERS_ONLY')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_ASSIGNMENT_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('MODULE_4_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_4_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')


def print_success_footer(required_contracts_pass,
                         read_only_pass):
    print('MODULE_4_SHELL_SECTION_MEMBER_'
          'PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('REQUIRED_SHELL_SECTION_MEMBER_CONTRACTS_PASS=%s' % yes_no(
        required_contracts_pass))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_4_SHELL_SECTION_MEMBER_PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_4_SHELL_SECTION_MEMBER_PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print('FAILED_OBJECT_TYPE=%s' % CURRENT_OBJECT_TYPE)
    print('FAILED_MODEL_NAME=%s' % CURRENT_MODEL_NAME)
    print('FAILED_SECTION_NAME=%s' % CURRENT_SECTION_NAME)
    print('FAILED_PART_NAME=%s' % CURRENT_PART_NAME)
    print('FAILED_ASSIGNMENT_INDEX=%d' % (
        CURRENT_ASSIGNMENT_INDEX))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = capture_snapshot()

    try:
        validate_targets()

        section_result = audit_homogeneous_shell_sections()
        assignment_result = (
            audit_shell_assignment_reference_surfaces(
                section_result['records']))

        required_contracts_pass = evaluate_contracts(
            section_result, assignment_result)

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot, after_snapshot)

        if not read_only_pass:
            print('MODULE_4_SHELL_SECTION_MEMBER_'
                  'PREFLIGHT_FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            return

        if not required_contracts_pass:
            raise AuditContractError(
                'REQUIRED_SHELL_SECTION_MEMBER_'
                'CONTRACT_FAILED')

        print_success_footer(
            required_contracts_pass,
            read_only_pass)

    except Exception:
        print_failure_context()

        after_failure_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot, after_failure_snapshot)

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS' if read_only_pass else 'FAIL'))
        print('MODULE_4_SHELL_SECTION_MEMBER_'
              'PREFLIGHT_FINAL_STATUS=FAILED')
        print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')


main()

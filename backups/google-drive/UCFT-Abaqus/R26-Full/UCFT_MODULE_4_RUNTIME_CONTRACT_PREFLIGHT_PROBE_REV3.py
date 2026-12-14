# -*- coding: ascii -*-
from abaqus import mdb
from abaqusConstants import (
    SIZE,
    DEFAULT_SIZE,
    DEVIATION_FACTOR,
    MIN_SIZE_FACTOR,
    EDGE_SEEDING_METHOD,
    NUMBER,
    AVERAGE_SIZE,
    CONSTRAINT,
)
import math
import os
import traceback


SCRIPT_NAME = 'UCFT_MODULE_4_RUNTIME_CONTRACT_PREFLIGHT_PROBE_REV3.py'
SCRIPT_REVISION = 3
EXPECTED_CAE_PATH = r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'

MODEL_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT'),
)

SHELL_PART_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707',
     'c-s-shell', 'c-s-shell-1', 'NATIVE_GEOMETRY_AND_MESH'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707',
     'c-s-shell', 'c-s-shell-1', 'NATIVE_GEOMETRY_AND_MESH'),
    ('T120_NATIVE_COPY', 'Buckle-Test-T120-0707',
     'c-s-shell-Copy', 'c-s-shell-Copy-1',
     'NATIVE_GEOMETRY_UNMESHED'),
    ('T120_NATIVE_COPY2', 'Buckle-Test-T120-0707',
     'c-s-shell-Copy2', '', 'NATIVE_GEOMETRY_NO_ASSEMBLY_REFERENCE'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT',
     'C-S-SHELL', 'C-S-SHELL-1', 'ORPHAN_MESH'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT',
     'C-S-SHELL', 'C-S-SHELL-1', 'ORPHAN_MESH'),
)

NATIVE_SEED_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707', 'c-s-shell-1'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707', 'c-s-shell-1'),
)

SEED_QUERY_EXCLUDED_TARGETS = (
    ('T120_NATIVE_COPY', 'Buckle-Test-T120-0707',
     'c-s-shell-Copy-1',
     'ZERO_GEOMETRY_SUPPRESSED_INSTANCE'),
)

NORMAL_TOLERANCE = 1.0e-8

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_ASSIGNMENT_INDEX = -1
CURRENT_SECTION_NAME = 'NONE'
CURRENT_FACE_INDEX = -1
CURRENT_EDGE_INDEX = -1
CURRENT_ELEMENT_INDEX = -1
CURRENT_ELEMENT_LABEL = -1
CURRENT_INSTANCE_NAME = 'NONE'


class AuditContractError(Exception):
    pass


def set_context(stage, object_type, model_name, part_name,
                assignment_index, section_name,
                face_index, edge_index,
                element_index, element_label,
                instance_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_PART_NAME
    global CURRENT_ASSIGNMENT_INDEX
    global CURRENT_SECTION_NAME
    global CURRENT_FACE_INDEX
    global CURRENT_EDGE_INDEX
    global CURRENT_ELEMENT_INDEX
    global CURRENT_ELEMENT_LABEL
    global CURRENT_INSTANCE_NAME

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_PART_NAME = part_name
    CURRENT_ASSIGNMENT_INDEX = assignment_index
    CURRENT_SECTION_NAME = section_name
    CURRENT_FACE_INDEX = face_index
    CURRENT_EDGE_INDEX = edge_index
    CURRENT_ELEMENT_INDEX = element_index
    CURRENT_ELEMENT_LABEL = element_label
    CURRENT_INSTANCE_NAME = instance_name


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def scalar_text(value):
    if value is None:
        return 'None'
    return str(value)


def type_descriptor(value):
    value_type = type(value)
    return {
        'module': value_type.__module__,
        'name': value_type.__name__,
        'qualified': '%s.%s' % (
            value_type.__module__, value_type.__name__),
    }


def format_type_descriptor(descriptor):
    return (
        'MODULE=%s|NAME=%s|QUALIFIED=%s' %
        (
            descriptor['module'],
            descriptor['name'],
            descriptor['qualified'],
        ))


def format_sequence(values):
    if not values:
        return 'NONE'
    return ';'.join([str(value) for value in values])


def sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort()
    return tuple(keys)


def structure_signature(value, depth):
    descriptor = type_descriptor(value)
    if isinstance(value, tuple):
        if depth >= 2:
            return '%s[%d]' % (
                descriptor['qualified'], len(value))
        child_signatures = []
        for item in value:
            child_signatures.append(
                structure_signature(item, depth + 1))
        return '%s[%d](%s)' % (
            descriptor['qualified'],
            len(value),
            ','.join(child_signatures))
    return descriptor['qualified']


def vector3_or_none(value):
    if not isinstance(value, tuple):
        return None
    if len(value) != 3:
        return None
    result = []
    for item in value:
        if not isinstance(item, (int, float)):
            return None
        result.append(float(item))
    return tuple(result)


def coordinate_vector3_or_none(value):
    direct = vector3_or_none(value)
    if direct is not None:
        return direct
    if not isinstance(value, tuple):
        return None
    if len(value) < 1:
        return None
    return vector3_or_none(value[0])


def vector_subtract(left, right):
    return (
        left[0] - right[0],
        left[1] - right[1],
        left[2] - right[2],
    )


def vector_cross(left, right):
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def vector_dot(left, right):
    return (
        left[0] * right[0] +
        left[1] * right[1] +
        left[2] * right[2]
    )


def vector_norm(value):
    return math.sqrt(vector_dot(value, value))


def normalize_vector_or_none(value):
    length = vector_norm(value)
    if length <= 1.0e-20:
        return None
    return (
        value[0] / length,
        value[1] / length,
        value[2] / length,
    )


def format_vector(value):
    if value is None:
        return 'NOT_AVAILABLE'
    return '(%.12g,%.12g,%.12g)' % (
        value[0], value[1], value[2])


def signed_principal_class(normal_value, tolerance):
    if normal_value is None:
        return 'INVALID'
    abs_values = (
        abs(normal_value[0]),
        abs(normal_value[1]),
        abs(normal_value[2]),
    )
    maximum = max(abs_values)
    if maximum <= tolerance:
        return 'DEGENERATE'
    axis_index = abs_values.index(maximum)
    other_values = []
    index = 0
    while index < 3:
        if index != axis_index:
            other_values.append(abs_values[index])
        index += 1
    if max(other_values) > tolerance:
        return 'GENERAL'
    axis_names = ('X', 'Y', 'Z')
    sign_text = '+' if normal_value[axis_index] >= 0.0 else '-'
    return '%s%s' % (sign_text, axis_names[axis_index])


def repository_feature_state(repository):
    names = sorted_keys(repository)
    records = []
    for name in names:
        feature = repository[name]
        records.append((
            name,
            int(feature.id),
            True if feature.isSuppressed() else False,
        ))
    return tuple(records)


def part_snapshot(part):
    return (
        sorted_keys(part.features),
        tuple(sorted([int(value) for value in part.datums.keys()])),
        sorted_keys(part.sets),
        sorted_keys(part.surfaces),
        len(part.sectionAssignments),
        len(part.cells),
        len(part.faces),
        len(part.edges),
        len(part.vertices),
        len(part.nodes),
        len(part.elements),
    )


def capture_safety_snapshot():
    snapshot = {
        'model_names': sorted_keys(mdb.models),
        'job_names': sorted_keys(mdb.jobs),
        'mdb_path_name': str(mdb.pathName),
        'working_directory': os.getcwd(),
        'models': {},
    }

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        assembly = model.rootAssembly
        model_record = {
            'part_names': sorted_keys(model.parts),
            'instance_names': sorted_keys(assembly.instances),
            'assembly_features': repository_feature_state(
                assembly.features),
            'section_names': sorted_keys(model.sections),
            'material_names': sorted_keys(model.materials),
            'parts': {},
        }
        for part_name in model_record['part_names']:
            model_record['parts'][part_name] = part_snapshot(
                model.parts[part_name])
        snapshot['models'][model_label] = model_record

    return snapshot


def compare_safety_snapshots(before_snapshot, after_snapshot):
    checks = []

    checks.append((
        'MODEL_NAMES_UNCHANGED',
        before_snapshot['model_names'] ==
        after_snapshot['model_names']))
    checks.append((
        'JOB_NAMES_UNCHANGED',
        before_snapshot['job_names'] ==
        after_snapshot['job_names']))
    checks.append((
        'MDB_PATH_NAME_UNCHANGED',
        before_snapshot['mdb_path_name'] ==
        after_snapshot['mdb_path_name']))
    checks.append((
        'WORKING_DIRECTORY_UNCHANGED',
        before_snapshot['working_directory'] ==
        after_snapshot['working_directory']))

    part_names_unchanged = True
    instance_names_unchanged = True
    assembly_features_unchanged = True
    section_names_unchanged = True
    material_names_unchanged = True
    part_state_unchanged = True

    for model_label, model_name in MODEL_TARGETS:
        before_model = before_snapshot['models'][model_label]
        after_model = after_snapshot['models'][model_label]

        if before_model['part_names'] != after_model['part_names']:
            part_names_unchanged = False
        if before_model['instance_names'] != after_model['instance_names']:
            instance_names_unchanged = False
        if (before_model['assembly_features'] !=
                after_model['assembly_features']):
            assembly_features_unchanged = False
        if before_model['section_names'] != after_model['section_names']:
            section_names_unchanged = False
        if before_model['material_names'] != after_model['material_names']:
            material_names_unchanged = False
        if before_model['parts'] != after_model['parts']:
            part_state_unchanged = False

    checks.append(('PART_NAMES_UNCHANGED', part_names_unchanged))
    checks.append(('INSTANCE_NAMES_UNCHANGED', instance_names_unchanged))
    checks.append((
        'ASSEMBLY_FEATURE_STATE_UNCHANGED',
        assembly_features_unchanged))
    checks.append(('SECTION_NAMES_UNCHANGED', section_names_unchanged))
    checks.append(('MATERIAL_NAMES_UNCHANGED', material_names_unchanged))
    checks.append(('PART_REPOSITORY_STATE_UNCHANGED', part_state_unchanged))

    all_pass = True
    for name, value in checks:
        print('%s=%s' % (name, yes_no(value)))
        if not value:
            all_pass = False

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if all_pass else 'FAIL'))
    return all_pass


def validate_exact_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS', 'MDB',
        'NONE', 'NONE', -1, 'NONE',
        -1, -1, -1, -1, 'NONE')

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
        print(
            'MODEL_TARGET=%s|%s|PRESENT=%s' %
            (model_label, model_name, yes_no(present)))
        if not present:
            all_pass = False

    for model_label, model_name, part_name, instance_name, role in (
            SHELL_PART_TARGETS):
        part_present = False
        instance_present = True
        if model_name in mdb.models.keys():
            model = mdb.models[model_name]
            part_present = part_name in model.parts.keys()
            if instance_name:
                instance_present = (
                    instance_name in
                    model.rootAssembly.instances.keys())
        print(
            'SHELL_PART_TARGET=%s|%s|%s|ROLE=%s|PRESENT=%s' %
            (
                model_label,
                model_name,
                part_name,
                role,
                yes_no(part_present),
            ))
        if instance_name:
            print(
                'SHELL_INSTANCE_TARGET=%s|%s|%s|PRESENT=%s' %
                (
                    model_label,
                    model_name,
                    instance_name,
                    yes_no(instance_present),
                ))
        if not part_present or not instance_present:
            all_pass = False

    print('EXACT_TARGET_VALIDATION=%s' % (
        'PASS' if all_pass else 'FAIL'))
    print('EXACT_TARGET_VALIDATION_END')

    if not all_pass:
        raise AuditContractError(
            'EXACT_TARGET_VALIDATION_FAILED')


def set_entity_counts(set_object):
    return {
        'cells': len(set_object.cells),
        'faces': len(set_object.faces),
        'edges': len(set_object.edges),
        'vertices': len(set_object.vertices),
        'nodes': len(set_object.nodes),
        'elements': len(set_object.elements),
    }


def format_entity_counts(counts):
    return (
        'cells=%d;faces=%d;edges=%d;vertices=%d;nodes=%d;elements=%d' %
        (
            counts['cells'],
            counts['faces'],
            counts['edges'],
            counts['vertices'],
            counts['nodes'],
            counts['elements'],
        ))


def audit_model_section_repository(model_label, model_name, model):
    set_context(
        'READ_MODEL_SECTION_REPOSITORY', 'SectionRepository',
        model_name, 'NONE', -1, 'NONE',
        -1, -1, -1, -1, 'NONE')

    print('MODEL_SECTION_REPOSITORY_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)

    section_names = sorted_keys(model.sections)
    print('SECTION_REPOSITORY_COUNT=%d' % len(section_names))
    print('SECTION_REPOSITORY_NAMES=%s' % (
        format_sequence(section_names)))

    valid_count = 0
    type_counts = {}

    for section_name in section_names:
        set_context(
            'READ_SECTION_BASE_MEMBERS', 'Section',
            model_name, 'NONE', -1, section_name,
            -1, -1, -1, -1, 'NONE')

        section_object = model.sections[section_name]
        descriptor = type_descriptor(section_object)
        section_object_name = section_object.name
        name_match = str(section_object_name) == str(section_name)

        print('SECTION_RECORD_BEGIN')
        print('SECTION_REPOSITORY_KEY=%s' % section_name)
        print('SECTION_RUNTIME_TYPE=%s' % (
            format_type_descriptor(descriptor)))
        print('SECTION_NAME_MEMBER=%s' % scalar_text(
            section_object_name))
        print('SECTION_NAME_MATCHES_REPOSITORY_KEY=%s' % yes_no(
            name_match))
        print('SECTION_TYPE_SPECIFIC_MEMBERS_AUDITED=NO')
        print('SECTION_RECORD_END')

        if name_match:
            valid_count += 1

        qualified = descriptor['qualified']
        type_counts[qualified] = type_counts.get(qualified, 0) + 1

    rendered_types = []
    for qualified in sorted(type_counts.keys()):
        rendered_types.append(
            '%s=%d' % (qualified, type_counts[qualified]))

    print('SECTION_BASE_MEMBER_VALID_COUNT=%d' % valid_count)
    print('SECTION_RUNTIME_TYPE_COUNTS=%s' % (
        format_sequence(rendered_types)))
    print('SECTION_TYPE_SPECIFIC_MEMBER_CONTRACT_READY=NO')
    print('MODEL_SECTION_REPOSITORY_END')

    return {
        'section_names': section_names,
        'valid_count': valid_count,
        'type_counts': type_counts,
        'all_base_valid': valid_count == len(section_names),
    }


def region_tuple_contract(region):
    descriptor = type_descriptor(region)
    is_tuple = isinstance(region, tuple)
    tuple_length = len(region) if is_tuple else -1
    signature = structure_signature(region, 0)

    contract_valid = False
    set_name = None
    owner_name = None
    flags = None

    if is_tuple and tuple_length == 5:
        type_names = tuple([
            type(item).__name__ for item in region
        ])
        if type_names == ('str', 'str', 'int', 'int', 'int'):
            contract_valid = True
            set_name = region[0]
            owner_name = region[1]
            flags = (int(region[2]), int(region[3]), int(region[4]))

    return {
        'descriptor': descriptor,
        'is_tuple': is_tuple,
        'tuple_length': tuple_length,
        'signature': signature,
        'contract_valid': contract_valid,
        'set_name': set_name,
        'owner_name': owner_name,
        'flags': flags,
    }


def audit_part_section_assignments(model_label, model_name,
                                   model, part_name, part):
    print('PART_SECTION_ASSIGNMENTS_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)

    assignments = part.sectionAssignments
    print('SECTION_ASSIGNMENT_COUNT=%d' % len(assignments))

    all_members_valid = True
    all_regions_valid = True
    all_sections_exist = True
    all_sets_resolved = True

    assignment_index = 0
    while assignment_index < len(assignments):
        assignment = assignments[assignment_index]

        set_context(
            'READ_SECTION_ASSIGNMENT_MEMBERS',
            'SectionAssignment',
            model_name, part_name, assignment_index, 'NONE',
            -1, -1, -1, -1, 'NONE')

        section_name = assignment.sectionName
        suppressed = assignment.suppressed
        offset = assignment.offset
        offset_type = assignment.offsetType
        offset_field = assignment.offsetField
        thickness_assignment = assignment.thicknessAssignment
        region = assignment.region

        set_context(
            'READ_SECTION_ASSIGNMENT_REGION_TUPLE',
            'SectionAssignment.region',
            model_name, part_name, assignment_index,
            str(section_name),
            -1, -1, -1, -1, 'NONE')

        region_record = region_tuple_contract(region)

        section_exists = section_name in model.sections.keys()
        section_type = 'NOT_AVAILABLE'
        if section_exists:
            section_type = type_descriptor(
                model.sections[section_name])['qualified']

        set_resolved = False
        set_resolution_repository = 'NOT_RESOLVED'
        set_is_internal = False
        set_counts = None

        if region_record['contract_valid']:
            set_name = region_record['set_name']
            set_is_internal = set_name in part.allInternalSets.keys()
            if set_name in part.allSets.keys():
                set_resolved = True
                set_resolution_repository = 'PART_ALLSETS'
                set_counts = set_entity_counts(
                    part.allSets[set_name])
            elif set_is_internal:
                set_resolved = True
                set_resolution_repository = 'PART_ALLINTERNALSETS'
                set_counts = set_entity_counts(
                    part.allInternalSets[set_name])

        print('SECTION_ASSIGNMENT_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('PART_NAME=%s' % part_name)
        print('SECTION_ASSIGNMENT_INDEX=%d' % assignment_index)
        print('SECTION_NAME=%s' % scalar_text(section_name))
        print('SECTION_EXISTS_IN_MODEL_REPOSITORY=%s' % yes_no(
            section_exists))
        print('ASSIGNED_SECTION_RUNTIME_TYPE=%s' % section_type)
        print('SUPPRESSED=%s' % scalar_text(suppressed))
        print('OFFSET=%.12g' % float(offset))
        print('OFFSET_RUNTIME_TYPE=%s' % (
            format_type_descriptor(type_descriptor(offset))))
        print('OFFSET_TYPE=%s' % scalar_text(offset_type))
        print('OFFSET_TYPE_RUNTIME_TYPE=%s' % (
            format_type_descriptor(type_descriptor(offset_type))))
        print('OFFSET_FIELD=%s' % scalar_text(offset_field))
        print('OFFSET_FIELD_RUNTIME_TYPE=%s' % (
            format_type_descriptor(type_descriptor(offset_field))))
        print('THICKNESS_ASSIGNMENT=%s' % scalar_text(
            thickness_assignment))
        print('THICKNESS_ASSIGNMENT_RUNTIME_TYPE=%s' % (
            format_type_descriptor(
                type_descriptor(thickness_assignment))))
        print('REGION_RUNTIME_TYPE=%s' % (
            format_type_descriptor(region_record['descriptor'])))
        print('REGION_STRUCTURE_SIGNATURE=%s' % (
            region_record['signature']))
        print('REGION_RS001_VALUE_CONTRACT=%s' % yes_no(
            region_record['contract_valid']))

        if region_record['contract_valid']:
            print('REGION_SET_NAME=%s' % scalar_text(
                region_record['set_name']))
            print('REGION_OWNER_NAME=%s' % scalar_text(
                region_record['owner_name']))
            print('REGION_FLAGS=%d;%d;%d' % (
                region_record['flags'][0],
                region_record['flags'][1],
                region_record['flags'][2]))
            print('REGION_SET_RESOLVED=%s' % yes_no(
                set_resolved))
            print('REGION_SET_RESOLUTION_REPOSITORY=%s' % (
                set_resolution_repository))
            print('REGION_SET_PRESENT_IN_PART_ALLSETS=%s' % yes_no(
                region_record['set_name'] in part.allSets.keys()))
            print('REGION_SET_IS_INTERNAL=%s' % yes_no(
                set_is_internal))
            if set_counts is None:
                print('REGION_SET_ENTITY_COUNTS=NOT_AVAILABLE')
            else:
                print('REGION_SET_ENTITY_COUNTS=%s' % (
                    format_entity_counts(set_counts)))
        else:
            print('REGION_SET_NAME=NOT_AVAILABLE')
            print('REGION_OWNER_NAME=NOT_AVAILABLE')
            print('REGION_FLAGS=NOT_AVAILABLE')
            print('REGION_SET_RESOLVED=NO')
            print('REGION_SET_RESOLUTION_REPOSITORY=NOT_RESOLVED')
            print('REGION_SET_PRESENT_IN_PART_ALLSETS=NO')
            print('REGION_SET_IS_INTERNAL=NOT_AVAILABLE')
            print('REGION_SET_ENTITY_COUNTS=NOT_AVAILABLE')

        print('SECTION_ASSIGNMENT_RECORD_END')

        if not section_exists:
            all_sections_exist = False
        if not region_record['contract_valid']:
            all_regions_valid = False
        if region_record['contract_valid'] and not set_resolved:
            all_sets_resolved = False

        assignment_index += 1

    print('PART_SECTION_ASSIGNMENT_MEMBER_CONTRACT=%s' % yes_no(
        all_members_valid))
    print('PART_SECTION_ASSIGNMENT_REGION_RS001_CONTRACT=%s' % yes_no(
        all_regions_valid))
    print('PART_ASSIGNED_SECTION_REPOSITORY_RESOLUTION=%s' % yes_no(
        all_sections_exist))
    print('PART_SECTION_REGION_SET_RESOLUTION=%s' % yes_no(
        all_sets_resolved))
    print('PART_SECTION_ASSIGNMENTS_END')

    return {
        'assignment_count': len(assignments),
        'all_members_valid': all_members_valid,
        'all_regions_valid': all_regions_valid,
        'all_sections_exist': all_sections_exist,
        'all_sets_resolved': all_sets_resolved,
    }


def audit_all_section_assignments():
    print('SECTION_ASSIGNMENT_RUNTIME_CONTRACT_AUDIT_BEGIN')

    total_assignment_count = 0
    model_section_results = {}
    all_repository_base_members_valid = True
    all_members_valid = True
    all_regions_valid = True
    all_sections_exist = True
    all_sets_resolved = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        repository_result = audit_model_section_repository(
            model_label, model_name, model)
        model_section_results[model_label] = repository_result
        if not repository_result['all_base_valid']:
            all_repository_base_members_valid = False

        part_names = sorted_keys(model.parts)
        for part_name in part_names:
            part = model.parts[part_name]
            if len(part.sectionAssignments) == 0:
                continue
            result = audit_part_section_assignments(
                model_label, model_name, model, part_name, part)
            total_assignment_count += result['assignment_count']
            if not result['all_members_valid']:
                all_members_valid = False
            if not result['all_regions_valid']:
                all_regions_valid = False
            if not result['all_sections_exist']:
                all_sections_exist = False
            if not result['all_sets_resolved']:
                all_sets_resolved = False

    print('GLOBAL_SECTION_ASSIGNMENT_COUNT=%d' % total_assignment_count)
    print('EXPECTED_GLOBAL_SECTION_ASSIGNMENT_COUNT=52')
    print('GLOBAL_SECTION_ASSIGNMENT_COUNT_MATCH=%s' % yes_no(
        total_assignment_count == 52))
    print('SECTION_REPOSITORY_BASE_MEMBER_CONTRACT=%s' % yes_no(
        all_repository_base_members_valid))
    print('SECTION_ASSIGNMENT_DIRECT_MEMBER_CONTRACT=%s' % yes_no(
        all_members_valid))
    print('SECTION_ASSIGNMENT_REGION_RS001_VALUE_CONTRACT=%s' % yes_no(
        all_regions_valid))
    print('ASSIGNED_SECTION_REPOSITORY_RESOLUTION=%s' % yes_no(
        all_sections_exist))
    print('SECTION_REGION_SET_RESOLUTION=%s' % yes_no(
        all_sets_resolved))
    print('SECTION_TYPE_SPECIFIC_MEMBER_CONTRACT_READY=NO')
    print('SECTION_ASSIGNMENT_RUNTIME_CONTRACT_AUDIT_END')

    return {
        'total_assignment_count': total_assignment_count,
        'count_match': total_assignment_count == 52,
        'repository_base_valid':
            all_repository_base_members_valid,
        'members_valid': all_members_valid,
        'regions_valid': all_regions_valid,
        'sections_exist': all_sections_exist,
        'sets_resolved': all_sets_resolved,
        'model_section_results': model_section_results,
    }


def compute_element_normal(element, part):
    raw_connectivity = element.connectivity
    nodes = element.getNodes()

    connectivity_valid = isinstance(raw_connectivity, tuple)
    if connectivity_valid:
        for value in raw_connectivity:
            if type(value).__name__ != 'int':
                connectivity_valid = False
                break

    nodes_valid = (len(nodes) == len(raw_connectivity))

    index_mapping_valid = connectivity_valid and nodes_valid
    coordinates = []

    if index_mapping_valid:
        position = 0
        while position < len(raw_connectivity):
            node_index = raw_connectivity[position]
            if node_index < 0 or node_index >= len(part.nodes):
                index_mapping_valid = False
                break
            indexed_node = part.nodes[node_index]
            returned_node = nodes[position]
            if int(indexed_node.label) != int(returned_node.label):
                index_mapping_valid = False
                break
            coordinate = vector3_or_none(returned_node.coordinates)
            if coordinate is None:
                index_mapping_valid = False
                break
            coordinates.append(coordinate)
            position += 1

    normal_value = None
    centroid = None
    degenerate = False

    if index_mapping_valid and len(coordinates) >= 3:
        vector_12 = vector_subtract(
            coordinates[1], coordinates[0])
        vector_13 = vector_subtract(
            coordinates[2], coordinates[0])
        normal_value = normalize_vector_or_none(
            vector_cross(vector_12, vector_13))
        if normal_value is None:
            degenerate = True

        sums = [0.0, 0.0, 0.0]
        for coordinate in coordinates:
            sums[0] += coordinate[0]
            sums[1] += coordinate[1]
            sums[2] += coordinate[2]
        count = float(len(coordinates))
        centroid = (
            sums[0] / count,
            sums[1] / count,
            sums[2] / count,
        )

    return {
        'connectivity': raw_connectivity,
        'connectivity_structure':
            structure_signature(raw_connectivity, 0),
        'nodes': nodes,
        'nodes_structure': structure_signature(nodes, 0),
        'connectivity_valid': connectivity_valid,
        'nodes_valid': nodes_valid,
        'index_mapping_valid': index_mapping_valid,
        'normal': normal_value,
        'centroid': centroid,
        'degenerate': degenerate,
    }


def audit_mesh_element_runtime_contract(model_label, model_name,
                                        part_name, part, role):
    print('MESH_ELEMENT_RUNTIME_CONTRACT_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('PART_ROLE=%s' % role)
    print('NODE_COUNT=%d' % len(part.nodes))
    print('ELEMENT_COUNT=%d' % len(part.elements))

    type_counts = {}
    normal_class_counts = {}
    invalid_connectivity_count = 0
    invalid_node_tuple_count = 0
    invalid_index_mapping_count = 0
    degenerate_normal_count = 0
    computed_normal_count = 0

    element_index = 0
    while element_index < len(part.elements):
        element = part.elements[element_index]

        set_context(
            'READ_MESH_ELEMENT_RUNTIME_MEMBERS',
            'MeshElement',
            model_name, part_name, -1, 'NONE',
            -1, -1, element_index,
            int(element.label), 'NONE')

        element_type = str(element.type)
        type_counts[element_type] = (
            type_counts.get(element_type, 0) + 1)

        record = compute_element_normal(element, part)

        if not record['connectivity_valid']:
            invalid_connectivity_count += 1
        if not record['nodes_valid']:
            invalid_node_tuple_count += 1
        if not record['index_mapping_valid']:
            invalid_index_mapping_count += 1
        if record['degenerate']:
            degenerate_normal_count += 1
        if record['normal'] is not None:
            computed_normal_count += 1
            normal_class = signed_principal_class(
                record['normal'], NORMAL_TOLERANCE)
            normal_class_counts[normal_class] = (
                normal_class_counts.get(normal_class, 0) + 1)

        element_index += 1

    rendered_types = []
    for element_type in sorted(type_counts.keys()):
        rendered_types.append(
            '%s=%d' % (element_type, type_counts[element_type]))

    rendered_normal_classes = []
    for normal_class in sorted(normal_class_counts.keys()):
        rendered_normal_classes.append(
            '%s=%d' % (
                normal_class,
                normal_class_counts[normal_class]))

    print('ELEMENT_TYPE_COUNTS=%s' % (
        format_sequence(rendered_types)))
    print('INVALID_CONNECTIVITY_STRUCTURE_COUNT=%d' % (
        invalid_connectivity_count))
    print('INVALID_GETNODES_STRUCTURE_COUNT=%d' % (
        invalid_node_tuple_count))
    print('CONNECTIVITY_TO_PART_NODE_INDEX_MISMATCH_COUNT=%d' % (
        invalid_index_mapping_count))
    print('DEGENERATE_ELEMENT_NORMAL_COUNT=%d' % (
        degenerate_normal_count))
    print('COMPUTED_ELEMENT_NORMAL_COUNT=%d' % (
        computed_normal_count))
    print('SIGNED_ELEMENT_NORMAL_CLASS_COUNTS=%s' % (
        format_sequence(rendered_normal_classes)))

    sample_indices = []
    if len(part.elements) > 0:
        sample_indices = sorted(set([
            0,
            len(part.elements) // 2,
            len(part.elements) - 1,
        ]))

    for sample_index in sample_indices:
        element = part.elements[sample_index]
        set_context(
            'PRINT_MESH_ELEMENT_RUNTIME_SAMPLE',
            'MeshElement',
            model_name, part_name, -1, 'NONE',
            -1, -1, sample_index,
            int(element.label), 'NONE')
        record = compute_element_normal(element, part)

        node_labels = []
        for node in record['nodes']:
            node_labels.append(int(node.label))

        print('MESH_ELEMENT_SAMPLE_BEGIN')
        print('ELEMENT_INDEX=%d' % sample_index)
        print('ELEMENT_LABEL=%d' % int(element.label))
        print('ELEMENT_TYPE=%s' % str(element.type))
        print('CONNECTIVITY_STRUCTURE=%s' % (
            record['connectivity_structure']))
        print('CONNECTIVITY_VALUES=%s' % (
            format_sequence(record['connectivity'])))
        print('GETNODES_STRUCTURE=%s' % (
            record['nodes_structure']))
        print('GETNODES_LABELS=%s' % (
            format_sequence(node_labels)))
        print('CONNECTIVITY_TO_PART_NODE_INDEX_MAPPING=%s' % yes_no(
            record['index_mapping_valid']))
        print('COMPUTED_NORMAL=%s' % (
            format_vector(record['normal'])))
        print('COMPUTED_NORMAL_CLASS=%s' % signed_principal_class(
            record['normal'], NORMAL_TOLERANCE))
        print('ELEMENT_CENTROID=%s' % (
            format_vector(record['centroid'])))
        print('MESH_ELEMENT_SAMPLE_END')

    runtime_contract = (
        invalid_connectivity_count == 0 and
        invalid_node_tuple_count == 0 and
        invalid_index_mapping_count == 0 and
        degenerate_normal_count == 0 and
        computed_normal_count == len(part.elements))

    print('MESH_ELEMENT_RUNTIME_CONTRACT=%s' % yes_no(
        runtime_contract))
    print('MESH_ELEMENT_RUNTIME_CONTRACT_END')

    return {
        'runtime_contract': runtime_contract,
        'type_counts': type_counts,
        'normal_class_counts': normal_class_counts,
        'computed_normal_count': computed_normal_count,
    }


def audit_geometry_face_normal_contract(model_label, model_name,
                                        part_name, part, role):
    print('GEOMETRY_FACE_NORMAL_RUNTIME_CONTRACT_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('PART_ROLE=%s' % role)
    print('FACE_COUNT=%d' % len(part.faces))
    print('ELEMENT_COUNT=%d' % len(part.elements))

    flipped_count = 0
    unflipped_count = 0
    invalid_normal_count = 0
    positive_dot_count = 0
    negative_dot_count = 0
    zero_dot_count = 0
    association_count = 0
    unique_element_labels = set()
    duplicate_association_count = 0
    face_with_no_elements_count = 0
    face_with_elements_count = 0
    flip_dot_matrix = {}

    face_index = 0
    while face_index < len(part.faces):
        face = part.faces[face_index]

        set_context(
            'READ_GEOMETRY_FACE_NORMAL_AND_ELEMENTS',
            'Face',
            model_name, part_name, -1, 'NONE',
            face_index, -1, -1, -1, 'NONE')

        flipped = True if face.isNormalFlipped() else False
        if flipped:
            flipped_count += 1
        else:
            unflipped_count += 1

        centroid = coordinate_vector3_or_none(face.getCentroid())
        normal_value = vector3_or_none(
            face.getNormal(point=centroid))
        if normal_value is not None:
            normal_value = normalize_vector_or_none(normal_value)
        if normal_value is None:
            invalid_normal_count += 1

        if len(part.elements) == 0:
            face_elements = ()
            face_with_no_elements_count += 1
        else:
            face_elements = face.getElements()
            if face_elements is None:
                raise AuditContractError(
                    'FACE_GETELEMENTS_RETURNED_NONE_FOR_MESHED_PART')
            if len(face_elements) == 0:
                face_with_no_elements_count += 1
            else:
                face_with_elements_count += 1

        for element in face_elements:
            association_count += 1
            label = int(element.label)
            if label in unique_element_labels:
                duplicate_association_count += 1
            else:
                unique_element_labels.add(label)

            element_record = compute_element_normal(
                element, part)
            element_normal = element_record['normal']
            dot_value = None
            dot_class = 'INVALID'
            if normal_value is not None and element_normal is not None:
                dot_value = vector_dot(
                    normal_value, element_normal)
                if dot_value > NORMAL_TOLERANCE:
                    positive_dot_count += 1
                    dot_class = 'POSITIVE'
                elif dot_value < -NORMAL_TOLERANCE:
                    negative_dot_count += 1
                    dot_class = 'NEGATIVE'
                else:
                    zero_dot_count += 1
                    dot_class = 'ZERO'

            matrix_key = '%s_%s' % (
                'FLIPPED' if flipped else 'UNFLIPPED',
                dot_class)
            flip_dot_matrix[matrix_key] = (
                flip_dot_matrix.get(matrix_key, 0) + 1)

        face_index += 1

    rendered_matrix = []
    for matrix_key in sorted(flip_dot_matrix.keys()):
        rendered_matrix.append(
            '%s=%d' % (
                matrix_key,
                flip_dot_matrix[matrix_key]))

    print('FACE_NORMAL_FLIPPED_COUNT=%d' % flipped_count)
    print('FACE_NORMAL_UNFLIPPED_COUNT=%d' % unflipped_count)
    print('INVALID_FACE_NORMAL_COUNT=%d' % invalid_normal_count)
    print('FACE_WITH_ASSOCIATED_ELEMENTS_COUNT=%d' % (
        face_with_elements_count))
    print('FACE_WITH_NO_ASSOCIATED_ELEMENTS_COUNT=%d' % (
        face_with_no_elements_count))
    print('FACE_ELEMENT_ASSOCIATION_COUNT=%d' % association_count)
    print('UNIQUE_ASSOCIATED_ELEMENT_LABEL_COUNT=%d' % (
        len(unique_element_labels)))
    print('DUPLICATE_FACE_ELEMENT_ASSOCIATION_COUNT=%d' % (
        duplicate_association_count))
    print('FACE_NORMAL_ELEMENT_NORMAL_POSITIVE_DOT_COUNT=%d' % (
        positive_dot_count))
    print('FACE_NORMAL_ELEMENT_NORMAL_NEGATIVE_DOT_COUNT=%d' % (
        negative_dot_count))
    print('FACE_NORMAL_ELEMENT_NORMAL_ZERO_DOT_COUNT=%d' % (
        zero_dot_count))
    print('FACE_FLIP_STATE_VS_ELEMENT_DOT_MATRIX=%s' % (
        format_sequence(rendered_matrix)))

    if len(part.elements) == 0:
        association_contract = association_count == 0
    else:
        association_contract = (
            len(unique_element_labels) == len(part.elements) and
            duplicate_association_count == 0 and
            zero_dot_count == 0 and
            invalid_normal_count == 0)

    print('FACE_ELEMENT_ASSOCIATION_CONSERVATION=%s' % yes_no(
        association_contract))
    print('GEOMETRY_FACE_NORMAL_RUNTIME_CONTRACT=%s' % yes_no(
        invalid_normal_count == 0))
    print('GEOMETRY_FACE_NORMAL_RUNTIME_CONTRACT_END')

    return {
        'normal_runtime_contract': invalid_normal_count == 0,
        'association_contract': association_contract,
        'flipped_count': flipped_count,
        'unflipped_count': unflipped_count,
        'positive_dot_count': positive_dot_count,
        'negative_dot_count': negative_dot_count,
        'zero_dot_count': zero_dot_count,
    }


def audit_shell_part_runtime_contracts():
    print('SHELL_PART_RUNTIME_CONTRACT_AUDIT_BEGIN')

    all_mesh_contracts = True
    all_geometry_normal_contracts = True
    all_association_contracts = True
    results = {}

    for model_label, model_name, part_name, instance_name, role in (
            SHELL_PART_TARGETS):
        model = mdb.models[model_name]
        part = model.parts[part_name]

        mesh_result = audit_mesh_element_runtime_contract(
            model_label, model_name, part_name, part, role)

        geometry_result = None
        if len(part.faces) > 0:
            geometry_result = audit_geometry_face_normal_contract(
                model_label, model_name, part_name, part, role)
            if not geometry_result['normal_runtime_contract']:
                all_geometry_normal_contracts = False
            if not geometry_result['association_contract']:
                all_association_contracts = False

        if not mesh_result['runtime_contract']:
            if len(part.elements) > 0:
                all_mesh_contracts = False

        results[model_label] = {
            'mesh': mesh_result,
            'geometry': geometry_result,
        }

    print('ALL_SHELL_MESH_ELEMENT_RUNTIME_CONTRACTS=%s' % yes_no(
        all_mesh_contracts))
    print('ALL_NATIVE_FACE_NORMAL_RUNTIME_CONTRACTS=%s' % yes_no(
        all_geometry_normal_contracts))
    print('ALL_NATIVE_FACE_ELEMENT_ASSOCIATION_CONTRACTS=%s' % yes_no(
        all_association_contracts))
    print('SHELL_PART_RUNTIME_CONTRACT_AUDIT_END')

    return {
        'all_mesh_contracts': all_mesh_contracts,
        'all_geometry_normal_contracts':
            all_geometry_normal_contracts,
        'all_association_contracts':
            all_association_contracts,
        'results': results,
    }


def instance_entity_counts(instance):
    return {
        'cells': len(instance.cells),
        'faces': len(instance.faces),
        'edges': len(instance.edges),
        'vertices': len(instance.vertices),
        'nodes': len(instance.nodes),
        'elements': len(instance.elements),
    }


def audit_native_seed_query_contracts():
    print('NATIVE_SEED_QUERY_CONTRACT_AUDIT_BEGIN')
    print('SEED_QUERY_APPLICABILITY_METHOD='
          'INSTANCE_ENTITY_COUNTS_BEFORE_QUERY')

    all_part_seed_queries_valid = True
    all_edge_seed_queries_valid = True
    all_applicability_classifications_valid = True

    for model_label, model_name, instance_name, exclusion_reason in (
            SEED_QUERY_EXCLUDED_TARGETS):
        model = mdb.models[model_name]
        assembly = model.rootAssembly
        instance = assembly.instances[instance_name]

        set_context(
            'CLASSIFY_NATIVE_INSTANCE_SEED_QUERY_APPLICABILITY',
            'PartInstance',
            model_name, instance.partName, -1, 'NONE',
            -1, -1, -1, -1, instance_name)

        counts = instance_entity_counts(instance)
        zero_geometry = (
            counts['cells'] == 0 and
            counts['faces'] == 0 and
            counts['edges'] == 0 and
            counts['vertices'] == 0 and
            counts['nodes'] == 0 and
            counts['elements'] == 0)

        print('SEED_QUERY_EXCLUSION_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('INSTANCE_NAME=%s' % instance_name)
        print('PART_NAME=%s' % instance.partName)
        print('INSTANCE_ENTITY_COUNTS=%s' % (
            format_entity_counts(counts)))
        print('EXCLUSION_REASON=%s' % exclusion_reason)
        print('ZERO_GEOMETRY_INSTANCE=%s' % yes_no(
            zero_geometry))
        print('PART_SEED_QUERY_ATTEMPTED=NO')
        print('EDGE_SEED_QUERY_ATTEMPTED=NO')
        print('SEED_QUERY_APPLICABILITY='
              'NOT_APPLICABLE_ZERO_GEOMETRY_INSTANCE')
        print('SEED_QUERY_EXCLUSION_RECORD_END')

        if not zero_geometry:
            all_applicability_classifications_valid = False

    for model_label, model_name, instance_name in (
            NATIVE_SEED_TARGETS):
        model = mdb.models[model_name]
        assembly = model.rootAssembly
        instance = assembly.instances[instance_name]

        set_context(
            'CLASSIFY_NATIVE_INSTANCE_SEED_QUERY_APPLICABILITY',
            'PartInstance',
            model_name, instance.partName, -1, 'NONE',
            -1, -1, -1, -1, instance_name)

        counts = instance_entity_counts(instance)
        geometry_query_applicable = (
            counts['faces'] > 0 and
            counts['edges'] > 0 and
            counts['vertices'] > 0)

        print('SEED_QUERY_APPLICABILITY_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('INSTANCE_NAME=%s' % instance_name)
        print('PART_NAME=%s' % instance.partName)
        print('INSTANCE_ENTITY_COUNTS=%s' % (
            format_entity_counts(counts)))
        print('GEOMETRY_SEED_QUERY_APPLICABLE=%s' % yes_no(
            geometry_query_applicable))
        print('SEED_QUERY_APPLICABILITY_RECORD_END')

        if not geometry_query_applicable:
            all_applicability_classifications_valid = False
            all_part_seed_queries_valid = False
            all_edge_seed_queries_valid = False
            continue

        set_context(
            'READ_NATIVE_INSTANCE_PART_SEEDS',
            'PartInstance',
            model_name, instance.partName, -1, 'NONE',
            -1, -1, -1, -1, instance_name)

        size_value = assembly.getPartSeeds(
            region=instance, attribute=SIZE)
        default_size_value = assembly.getPartSeeds(
            region=instance, attribute=DEFAULT_SIZE)
        deviation_value = assembly.getPartSeeds(
            region=instance, attribute=DEVIATION_FACTOR)
        minimum_value = assembly.getPartSeeds(
            region=instance, attribute=MIN_SIZE_FACTOR)

        print('PART_SEED_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('INSTANCE_NAME=%s' % instance_name)
        print('PART_NAME=%s' % instance.partName)
        print('PART_SEED_SIZE=%.12g' % float(size_value))
        print('PART_SEED_DEFAULT_SIZE=%.12g' % float(
            default_size_value))
        print('PART_SEED_DEVIATION_FACTOR=%.12g' % float(
            deviation_value))
        print('PART_SEED_MIN_SIZE_FACTOR=%.12g' % float(
            minimum_value))
        print('PART_SEED_RETURN_TYPES=%s;%s;%s;%s' % (
            type_descriptor(size_value)['qualified'],
            type_descriptor(default_size_value)['qualified'],
            type_descriptor(deviation_value)['qualified'],
            type_descriptor(minimum_value)['qualified']))
        print('PART_SEED_RECORD_END')

        sample_indices = []
        if len(instance.edges) > 0:
            sample_indices = sorted(set([
                0,
                len(instance.edges) // 2,
                len(instance.edges) - 1,
            ]))

        for edge_index in sample_indices:
            edge = instance.edges[edge_index]
            set_context(
                'READ_NATIVE_INSTANCE_EDGE_SEEDS',
                'Edge',
                model_name, instance.partName, -1, 'NONE',
                -1, edge_index, -1, -1, instance_name)

            method_value = assembly.getEdgeSeeds(
                edge=edge, attribute=EDGE_SEEDING_METHOD)
            number_value = assembly.getEdgeSeeds(
                edge=edge, attribute=NUMBER)
            average_size_value = assembly.getEdgeSeeds(
                edge=edge, attribute=AVERAGE_SIZE)
            constraint_value = assembly.getEdgeSeeds(
                edge=edge, attribute=CONSTRAINT)
            edge_deviation_value = assembly.getEdgeSeeds(
                edge=edge, attribute=DEVIATION_FACTOR)
            edge_minimum_value = assembly.getEdgeSeeds(
                edge=edge, attribute=MIN_SIZE_FACTOR)

            print('EDGE_SEED_SAMPLE_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('MODEL_NAME=%s' % model_name)
            print('INSTANCE_NAME=%s' % instance_name)
            print('EDGE_INDEX=%d' % edge_index)
            print('EDGE_SEEDING_METHOD=%s' % scalar_text(
                method_value))
            print('EDGE_SEED_NUMBER=%s' % scalar_text(
                number_value))
            print('EDGE_SEED_AVERAGE_SIZE=%s' % scalar_text(
                average_size_value))
            print('EDGE_SEED_CONSTRAINT=%s' % scalar_text(
                constraint_value))
            print('EDGE_SEED_DEVIATION_FACTOR=%s' % scalar_text(
                edge_deviation_value))
            print('EDGE_SEED_MIN_SIZE_FACTOR=%s' % scalar_text(
                edge_minimum_value))
            print('EDGE_SEED_SAMPLE_END')

    print('NATIVE_SEED_QUERY_APPLICABILITY_CONTRACT=%s' % yes_no(
        all_applicability_classifications_valid))
    print('NATIVE_PART_SEED_QUERY_RUNTIME_CONTRACT=%s' % yes_no(
        all_part_seed_queries_valid))
    print('NATIVE_EDGE_SEED_QUERY_RUNTIME_CONTRACT=%s' % yes_no(
        all_edge_seed_queries_valid))
    print('ZERO_GEOMETRY_INSTANCE_SEED_QUERY_ATTEMPTED=NO')
    print('ORPHAN_MESH_PART_SEED_QUERY_ATTEMPTED=NO')
    print('NATIVE_SEED_QUERY_CONTRACT_AUDIT_END')

    return {
        'all_applicability_classifications_valid':
            all_applicability_classifications_valid,
        'all_part_seed_queries_valid':
            all_part_seed_queries_valid,
        'all_edge_seed_queries_valid':
            all_edge_seed_queries_valid,
    }


def evaluate_contracts(section_result, shell_result, seed_result):
    set_context(
        'EVALUATE_MODULE_4_PREFLIGHT_CONTRACTS',
        'AuditContract',
        'NONE', 'NONE', -1, 'NONE',
        -1, -1, -1, -1, 'NONE')

    section_assignment_contract = (
        section_result['count_match'] and
        section_result['repository_base_valid'] and
        section_result['members_valid'] and
        section_result['regions_valid'] and
        section_result['sections_exist'] and
        section_result['sets_resolved'])

    mesh_runtime_contract = (
        shell_result['all_mesh_contracts'])
    geometry_normal_contract = (
        shell_result['all_geometry_normal_contracts'])
    face_element_association_contract = (
        shell_result['all_association_contracts'])
    seed_query_contract = (
        seed_result['all_applicability_classifications_valid'] and
        seed_result['all_part_seed_queries_valid'] and
        seed_result['all_edge_seed_queries_valid'])

    print('MODULE_4_PREFLIGHT_CONTRACT_SUMMARY_BEGIN')
    print('SECTION_ASSIGNMENT_RUNTIME_CONTRACT=%s' % yes_no(
        section_assignment_contract))
    print('SECTION_REGION_SET_RESOLUTION_CONTRACT=%s' % yes_no(
        section_result['sets_resolved']))
    print('SECTION_REGION_INTERNAL_SET_RESOLUTION_SUPPORTED=YES')
    print('SECTION_REPOSITORY_BASE_MEMBER_CONTRACT=%s' % yes_no(
        section_result['repository_base_valid']))
    print('SECTION_TYPE_SPECIFIC_MEMBER_CONTRACT_READY=NO')
    print('MESH_ELEMENT_CONNECTIVITY_RUNTIME_CONTRACT=%s' % yes_no(
        mesh_runtime_contract))
    print('NATIVE_FACE_NORMAL_RUNTIME_CONTRACT=%s' % yes_no(
        geometry_normal_contract))
    print('NATIVE_FACE_ELEMENT_ASSOCIATION_CONTRACT=%s' % yes_no(
        face_element_association_contract))
    print('NATIVE_SEED_QUERY_APPLICABILITY_CONTRACT=%s' % yes_no(
        seed_result['all_applicability_classifications_valid']))
    print('NATIVE_SEED_QUERY_RUNTIME_CONTRACT=%s' % yes_no(
        seed_query_contract))
    print('EXPLICIT_ELEMENT_NORMAL_ASSIGNMENT_API_AUDITED=NO')
    print('NODAL_NORMAL_DEFINITION_API_AUDITED=NO')
    print('SECTION_TYPE_SPECIFIC_PROPERTIES_AUDITED=NO')
    print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
    print('NEXT_STEP='
          'GENERATE_MODULE_4_SECTION_TYPE_MEMBER_PREFLIGHT_PROBE')
    print('MODULE_4_PREFLIGHT_CONTRACT_SUMMARY_END')

    required_probe_contracts_pass = (
        section_assignment_contract and
        mesh_runtime_contract and
        geometry_normal_contract and
        face_element_association_contract and
        seed_query_contract)

    return required_probe_contracts_pass


def print_header():
    print('MODULE_4_PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_SCOPE='
          'SHELL_SECTION_NORMAL_OFFSET_AND_MESH_RUNTIME_CONTRACTS')
    print('PREVIOUS_MODULE_STATE='
          'MODULE_1_MODULE_2_MODULE_3_PASS')
    print('READ_ONLY_AUDIT=YES')
    print('SECTION_ASSIGNMENT_REGION_EXPECTED_SIGNATURE='
          '__builtin__.tuple[5](str,str,int,int,int)')
    print('SECTION_TYPE_SPECIFIC_MEMBER_PROBE_INCLUDED=NO')
    print('FACE_IS_NORMAL_FLIPPED_API_USED=YES')
    print('REVISION_1_UNMESHED_FACE_GETELEMENTS_NONE_CONTRACT=OBSERVED')
    print('UNMESHED_GEOMETRY_FACE_ELEMENT_QUERY_ATTEMPTED=NO')
    print('REVISION_1_INTERNAL_SET_RESOLUTION_LIMIT=OBSERVED')
    print('REVISION_2_ZERO_GEOMETRY_INSTANCE_SEED_QUERY_EXCEPTION=OBSERVED')
    print('SEED_QUERY_APPLICABILITY_GATE=INSTANCE_ENTITY_COUNTS')
    print('ZERO_GEOMETRY_INSTANCE_SEED_QUERY_ATTEMPTED=NO')
    print('REGION_SET_RESOLUTION_REPOSITORIES=PART_ALLSETS_OR_PART_ALLINTERNALSETS')
    print('ELEMENT_NORMAL_METHOD='
          'RIGHT_HAND_RULE_FROM_GETNODES_ORDER')
    print('MESH_CONNECTIVITY_INDEX_SEMANTICS='
          'PART_NODE_INTERNAL_INDICES')
    print('NATIVE_SEED_QUERY_API_USED=YES')
    print('ORPHAN_MESH_SEED_QUERY_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('FEATURE_MODIFICATION_ATTEMPTED=NO')
    print('INSTANCE_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODULE_4_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_4_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')


def print_success_footer(required_probe_contracts_pass,
                         read_only_pass):
    print('MODULE_4_PREFLIGHT_PROBE_COMPLETED_SUCCESSFULLY')
    print('REQUIRED_PREFLIGHT_RUNTIME_CONTRACTS_PASS=%s' % yes_no(
        required_probe_contracts_pass))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('SECTION_TYPE_SPECIFIC_MEMBER_CONTRACT_READY=NO')
    print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_4_PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_4_PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print('FAILED_OBJECT_TYPE=%s' % CURRENT_OBJECT_TYPE)
    print('FAILED_MODEL_NAME=%s' % CURRENT_MODEL_NAME)
    print('FAILED_PART_NAME=%s' % CURRENT_PART_NAME)
    print('FAILED_ASSIGNMENT_INDEX=%d' % (
        CURRENT_ASSIGNMENT_INDEX))
    print('FAILED_SECTION_NAME=%s' % CURRENT_SECTION_NAME)
    print('FAILED_FACE_INDEX=%d' % CURRENT_FACE_INDEX)
    print('FAILED_EDGE_INDEX=%d' % CURRENT_EDGE_INDEX)
    print('FAILED_ELEMENT_INDEX=%d' % CURRENT_ELEMENT_INDEX)
    print('FAILED_ELEMENT_LABEL=%d' % CURRENT_ELEMENT_LABEL)
    print('FAILED_INSTANCE_NAME=%s' % CURRENT_INSTANCE_NAME)
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()

    before_snapshot = capture_safety_snapshot()

    try:
        validate_exact_targets()

        section_result = audit_all_section_assignments()
        shell_result = audit_shell_part_runtime_contracts()
        seed_result = audit_native_seed_query_contracts()

        required_probe_contracts_pass = evaluate_contracts(
            section_result, shell_result, seed_result)

        after_snapshot = capture_safety_snapshot()
        read_only_pass = compare_safety_snapshots(
            before_snapshot, after_snapshot)

        if not read_only_pass:
            print('MODULE_4_PREFLIGHT_FINAL_STATUS='
                  'SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            return

        if not required_probe_contracts_pass:
            raise AuditContractError(
                'MODULE_4_REQUIRED_PREFLIGHT_CONTRACT_FAILED')

        print_success_footer(
            required_probe_contracts_pass,
            read_only_pass)

    except Exception:
        print_failure_context()

        after_failure_snapshot = capture_safety_snapshot()
        read_only_pass = compare_safety_snapshots(
            before_snapshot, after_failure_snapshot)

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS' if read_only_pass else 'FAIL'))
        print('MODULE_4_PREFLIGHT_FINAL_STATUS=FAILED')
        print('CONTRACTS_ALLOW_MODULE_4_MAIN_SCRIPT=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')


main()

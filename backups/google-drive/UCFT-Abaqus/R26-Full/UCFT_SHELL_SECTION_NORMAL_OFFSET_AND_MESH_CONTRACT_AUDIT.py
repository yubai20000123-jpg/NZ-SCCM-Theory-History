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


SCRIPT_NAME = (
    'UCFT_SHELL_SECTION_NORMAL_OFFSET_AND_'
    'MESH_CONTRACT_AUDIT.py')
SCRIPT_REVISION = 1

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

MODEL_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT'),
)

SHELL_SECTION_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707', 'Q355-4mm'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707', 'Q355-4mm'),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        'Section-5-_PICKEDSET61',
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        'Section-6-_I2',
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        'Section-7-_I3',
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        'Section-5-_PICKEDSET61',
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        'Section-6-_I2',
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        'Section-7-_I3',
    ),
)

SHELL_ASSIGNMENT_TARGETS = (
    (
        'T120_NATIVE_REF',
        'Buckle-Test-T120-0707',
        'c-s-shell',
        2,
    ),
    (
        'T120_NATIVE_COPY',
        'Buckle-Test-T120-0707',
        'c-s-shell-Copy',
        2,
    ),
    (
        'T120_NATIVE_COPY2',
        'Buckle-Test-T120-0707',
        'c-s-shell-Copy2',
        2,
    ),
    (
        'T360_NATIVE_REF',
        'Buckle-Test-T120-360-0707',
        'c-s-shell',
        2,
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        'C-S-SHELL',
        3,
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        'C-S-SHELL',
        3,
    ),
)

GEOMETRY_COMPARISONS = (
    (
        'REFERENCE_VS_COPY2',
        'Buckle-Test-T120-0707',
        'c-s-shell',
        'c-s-shell-Copy2',
    ),
    (
        'COPY_VS_COPY2',
        'Buckle-Test-T120-0707',
        'c-s-shell-Copy',
        'c-s-shell-Copy2',
    ),
)

GEOMETRY_REGION_NAMES = (
    '_PickedSet139',
    '_PickedSet61',
)

TOLERANCE_PROFILES = (
    (
        'STRICT',
        {
            'coordinate_mm': 1.0e-8,
            'normal': 1.0e-10,
            'projection_mm': 1.0e-8,
            'tangential_mm': 1.0e-8,
        },
    ),
    (
        'BASE',
        {
            'coordinate_mm': 1.0e-6,
            'normal': 1.0e-8,
            'projection_mm': 1.0e-6,
            'tangential_mm': 1.0e-6,
        },
    ),
    (
        'RELAXED',
        {
            'coordinate_mm': 1.0e-4,
            'normal': 1.0e-6,
            'projection_mm': 1.0e-4,
            'tangential_mm': 1.0e-4,
        },
    ),
)

MESH_TARGETS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'c-s-shell',
        'NATIVE_GEOMETRY_AND_MESH',
        10168,
        10004,
        (
            ('+X', 6344),
            ('-X', 244),
            ('+Y', 1708),
            ('-Y', 1708),
        ),
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        'c-s-shell',
        'NATIVE_GEOMETRY_AND_MESH',
        6200,
        6100,
        (
            ('+X', 2440),
            ('-X', 244),
            ('+Y', 1708),
            ('-Y', 1708),
        ),
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        'C-S-SHELL',
        'ORPHAN_MESH',
        10168,
        10004,
        (
            ('+X', 6344),
            ('-X', 244),
            ('+Y', 1708),
            ('-Y', 1708),
        ),
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        'C-S-SHELL',
        'ORPHAN_MESH',
        6200,
        6100,
        (
            ('+X', 2440),
            ('-X', 244),
            ('+Y', 1708),
            ('-Y', 1708),
        ),
    ),
)

NATIVE_SEED_TARGETS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'c-s-shell-1',
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        'c-s-shell-1',
    ),
)

ORIENTATION_TARGETS = (
    (
        'T120_NATIVE_REF',
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'c-s-shell',
        0,
        'MESHED_NATIVE',
    ),
    (
        'T120_NATIVE_COPY',
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'c-s-shell-Copy',
        0,
        'UNMESHED_GEOMETRY',
    ),
    (
        'T120_NATIVE_COPY2',
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'c-s-shell-Copy2',
        0,
        'UNMESHED_GEOMETRY',
    ),
    (
        'T360_NATIVE_REF',
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        'c-s-shell',
        0,
        'MESHED_NATIVE',
    ),
    (
        'T360_NATIVE_COPY',
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        'c-s-shell-Copy',
        0,
        'UNMESHED_GEOMETRY',
    ),
    (
        'T120_ANALYSIS',
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        'C-S-SHELL',
        0,
        'ORPHAN_MESH',
    ),
    (
        'T360_ANALYSIS',
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        'C-S-SHELL',
        0,
        'ORPHAN_MESH',
    ),
)

ORIENTATION_REGION_EXPECTED_ELEMENT_COUNT = 1281
ORIENTATION_OPPOSITE_EXPECTED_ELEMENT_COUNT = 1159

FLOAT_TOLERANCE = 1.0e-12
NORMAL_TOLERANCE = 1.0e-8
ORTHONORMAL_TOLERANCE = 1.0e-8

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_SECTION_NAME = 'NONE'
CURRENT_REGION_NAME = 'NONE'
CURRENT_TARGET_LABEL = 'NONE'
CURRENT_ASSIGNMENT_INDEX = -1
CURRENT_FACE_INDEX = -1
CURRENT_EDGE_INDEX = -1
CURRENT_ELEMENT_INDEX = -1
CURRENT_ELEMENT_LABEL = -1
CURRENT_ORIENTATION_INDEX = -1
CURRENT_KEYWORD_BLOCK_INDEX = -1


class AuditContractError(Exception):
    pass


def set_context(
        stage,
        object_type,
        model_name,
        part_name,
        section_name,
        region_name,
        target_label,
        assignment_index,
        face_index,
        edge_index,
        element_index,
        element_label,
        orientation_index,
        keyword_block_index):

    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_PART_NAME
    global CURRENT_SECTION_NAME
    global CURRENT_REGION_NAME
    global CURRENT_TARGET_LABEL
    global CURRENT_ASSIGNMENT_INDEX
    global CURRENT_FACE_INDEX
    global CURRENT_EDGE_INDEX
    global CURRENT_ELEMENT_INDEX
    global CURRENT_ELEMENT_LABEL
    global CURRENT_ORIENTATION_INDEX
    global CURRENT_KEYWORD_BLOCK_INDEX

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_PART_NAME = part_name
    CURRENT_SECTION_NAME = section_name
    CURRENT_REGION_NAME = region_name
    CURRENT_TARGET_LABEL = target_label
    CURRENT_ASSIGNMENT_INDEX = assignment_index
    CURRENT_FACE_INDEX = face_index
    CURRENT_EDGE_INDEX = edge_index
    CURRENT_ELEMENT_INDEX = element_index
    CURRENT_ELEMENT_LABEL = element_label
    CURRENT_ORIENTATION_INDEX = orientation_index
    CURRENT_KEYWORD_BLOCK_INDEX = keyword_block_index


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
        value_type.__module__,
        value_type.__name__)


def sequence_text(values):
    if not values:
        return 'NONE'
    return ';'.join([
        scalar_text(value) for value in values])


def format_float(value):
    if value is None:
        return 'NOT_AVAILABLE'
    return '%.12g' % float(value)


def format_vector(value):
    if value is None:
        return 'NOT_AVAILABLE'
    return '(%.12g,%.12g,%.12g)' % (
        value[0],
        value[1],
        value[2])


def float_equal(left, right, tolerance):
    return (
        abs(float(left) - float(right)) <=
        tolerance)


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


def integer_tuple_or_none(value):
    if not isinstance(value, tuple):
        return None

    result = []

    for item in value:
        if type_name(item) != 'int':
            return None
        result.append(int(item))

    return tuple(result)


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


def vector_scale(value, factor):
    return (
        value[0] * factor,
        value[1] * factor,
        value[2] * factor,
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


def vector_close(left, right, tolerance):
    return (
        abs(left[0] - right[0]) <= tolerance and
        abs(left[1] - right[1]) <= tolerance and
        abs(left[2] - right[2]) <= tolerance)


def signed_principal_class(normal_value, tolerance):
    if normal_value is None:
        return 'INVALID'

    absolute_values = (
        abs(normal_value[0]),
        abs(normal_value[1]),
        abs(normal_value[2]),
    )

    maximum = max(absolute_values)

    if maximum <= tolerance:
        return 'DEGENERATE'

    axis_index = absolute_values.index(maximum)
    other_values = []

    index = 0

    while index < 3:
        if index != axis_index:
            other_values.append(
                absolute_values[index])
        index += 1

    if max(other_values) > tolerance:
        return 'GENERAL'

    sign_text = '+'

    if normal_value[axis_index] < 0.0:
        sign_text = '-'

    return '%s%s' % (
        sign_text,
        ('X', 'Y', 'Z')[axis_index])


def principal_axis_class(normal_value, tolerance):
    signed_class = signed_principal_class(
        normal_value,
        tolerance)

    if signed_class in (
            '+X', '-X', '+Y', '-Y', '+Z', '-Z'):
        return signed_class[1:]

    return signed_class


def normalized_offset(offset_type, offset_value):
    offset_text = str(offset_type)

    if offset_text == 'TOP_SURFACE':
        return 0.5

    if offset_text == 'BOTTOM_SURFACE':
        return -0.5

    if offset_text == 'MIDDLE_SURFACE':
        return 0.0

    if offset_text == 'SINGLE_VALUE':
        return float(offset_value)

    return None


def region_tuple_contract(region):
    valid = False
    set_name = None
    owner_name = None
    flags = None

    if isinstance(region, tuple) and len(region) == 5:
        item_types = tuple([
            type_name(item) for item in region
        ])

        if item_types == (
                'str', 'str', 'int', 'int', 'int'):
            valid = True
            set_name = region[0]
            owner_name = region[1]
            flags = (
                int(region[2]),
                int(region[3]),
                int(region[4]),
            )

    return {
        'valid': valid,
        'set_name': set_name,
        'owner_name': owner_name,
        'flags': flags,
    }


def resolve_region_set(part, region):
    tuple_record = region_tuple_contract(region)
    repository = 'NOT_RESOLVED'
    set_object = None

    if tuple_record['valid']:
        set_name = tuple_record['set_name']

        if set_name in part.allSets.keys():
            repository = 'PART_ALLSETS'
            set_object = part.allSets[set_name]

        elif set_name in part.allInternalSets.keys():
            repository = 'PART_ALLINTERNALSETS'
            set_object = part.allInternalSets[set_name]

    return {
        'tuple_record': tuple_record,
        'repository': repository,
        'set_object': set_object,
        'resolved': set_object is not None,
    }


def entity_counts(set_object):
    if set_object is None:
        return {
            'cells': -1,
            'faces': -1,
            'edges': -1,
            'vertices': -1,
            'nodes': -1,
            'elements': -1,
        }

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
        'cells=%d;faces=%d;edges=%d;'
        'vertices=%d;nodes=%d;elements=%d' %
        (
            counts['cells'],
            counts['faces'],
            counts['edges'],
            counts['vertices'],
            counts['nodes'],
            counts['elements'],
        ))


def part_state_snapshot(part):
    assignment_records = []

    assignment_index = 0

    while assignment_index < len(
            part.sectionAssignments):
        assignment = part.sectionAssignments[
            assignment_index]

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

    orientation_records = []

    orientation_index = 0

    while orientation_index < len(
            part.materialOrientations):
        orientation_object = (
            part.materialOrientations[
                orientation_index])

        orientation_records.append((
            str(orientation_object.region),
            str(orientation_object.localCsys),
            str(orientation_object.axis),
            str(orientation_object.angle),
            str(orientation_object.orientationType),
            str(orientation_object.additionalRotationType),
            str(orientation_object.normalAxisVector),
            str(orientation_object.primaryAxisVector),
        ))

        orientation_index += 1

    return (
        len(part.cells),
        len(part.faces),
        len(part.edges),
        len(part.vertices),
        len(part.nodes),
        len(part.elements),
        sorted_keys(part.features),
        sorted_keys(part.sets),
        sorted_keys(part.surfaces),
        sorted_keys(part.allInternalSets),
        tuple(assignment_records),
        tuple(orientation_records),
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
        keyword_block = model.keywordBlock
        model_record = {
            'part_names': sorted_keys(model.parts),
            'section_names': sorted_keys(model.sections),
            'material_names': sorted_keys(model.materials),
            'assembly_instance_names':
                sorted_keys(model.rootAssembly.instances),
            'keyword_edited':
                str(keyword_block.edited),
            'keyword_last_synch_count':
                float(keyword_block.lastSynchCount),
            'keyword_sie_blocks':
                tuple(keyword_block.sieBlocks),
            'parts': {},
        }

        for part_name in model_record['part_names']:
            model_record['parts'][part_name] = (
                part_state_snapshot(
                    model.parts[part_name]))

        snapshot['models'][model_label] = model_record

    return snapshot


def compare_safety_snapshots(
        before_snapshot,
        after_snapshot):

    checks = (
        (
            'MODEL_NAMES_UNCHANGED',
            before_snapshot['model_names'] ==
            after_snapshot['model_names'],
        ),
        (
            'JOB_NAMES_UNCHANGED',
            before_snapshot['job_names'] ==
            after_snapshot['job_names'],
        ),
        (
            'MDB_PATH_NAME_UNCHANGED',
            before_snapshot['mdb_path_name'] ==
            after_snapshot['mdb_path_name'],
        ),
        (
            'WORKING_DIRECTORY_UNCHANGED',
            before_snapshot['working_directory'] ==
            after_snapshot['working_directory'],
        ),
        (
            'MODEL_SECTION_PART_ORIENTATION_'
            'KEYWORDBLOCK_STATE_UNCHANGED',
            before_snapshot['models'] ==
            after_snapshot['models'],
        ),
    )

    all_pass = True

    for check_name, check_value in checks:
        print('%s=%s' % (
            check_name,
            yes_no(check_value)))

        if not check_value:
            all_pass = False

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if all_pass else 'FAIL'))

    return all_pass


def validate_exact_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'MDB',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1,
        -1,
        -1,
        -1,
        -1,
        -1,
        -1)

    print('EXACT_TARGET_VALIDATION_BEGIN')
    print('EXPECTED_CAE_PATH=%s' % EXPECTED_CAE_PATH)
    print('ACTUAL_CAE_PATH=%s' % str(mdb.pathName))

    path_match = (
        os.path.normcase(
            os.path.normpath(str(mdb.pathName))) ==
        os.path.normcase(
            os.path.normpath(EXPECTED_CAE_PATH)))

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))

    all_pass = path_match

    for model_label, model_name in MODEL_TARGETS:
        present = model_name in mdb.models.keys()

        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(present)))

        if not present:
            all_pass = False

    for (
            target_label,
            model_name,
            part_name,
            expected_assignment_count) in (
                SHELL_ASSIGNMENT_TARGETS):

        part_present = False
        count_match = False

        if model_name in mdb.models.keys():
            model = mdb.models[model_name]
            part_present = part_name in model.parts.keys()

            if part_present:
                count_match = (
                    len(
                        model.parts[
                            part_name].sectionAssignments) ==
                    expected_assignment_count)

        print('SHELL_ASSIGNMENT_TARGET='
              '%s|%s|%s|EXPECTED_COUNT=%d|'
              'PART_PRESENT=%s|COUNT_MATCH=%s' %
              (
                  target_label,
                  model_name,
                  part_name,
                  expected_assignment_count,
                  yes_no(part_present),
                  yes_no(count_match),
              ))

        if not part_present or not count_match:
            all_pass = False

    for (
            model_label,
            model_name,
            section_name) in SHELL_SECTION_TARGETS:

        section_present = False
        section_type_match = False

        if model_name in mdb.models.keys():
            model = mdb.models[model_name]
            section_present = (
                section_name in model.sections.keys())

            if section_present:
                section_type_match = (
                    type_name(
                        model.sections[section_name]) ==
                    'HomogeneousShellSection')

        print('SHELL_SECTION_TARGET='
              '%s|%s|%s|PRESENT=%s|TYPE_MATCH=%s' %
              (
                  model_label,
                  model_name,
                  section_name,
                  yes_no(section_present),
                  yes_no(section_type_match),
              ))

        if not section_present or not section_type_match:
            all_pass = False

    for (
            target_label,
            model_name,
            part_name,
            role,
            expected_node_count,
            expected_element_count,
            expected_normal_counts) in MESH_TARGETS:

        part_present = False

        if model_name in mdb.models.keys():
            part_present = (
                part_name in
                mdb.models[model_name].parts.keys())

        print('MESH_TARGET='
              '%s|%s|%s|ROLE=%s|PRESENT=%s' %
              (
                  target_label,
                  model_name,
                  part_name,
                  role,
                  yes_no(part_present),
              ))

        if not part_present:
            all_pass = False

    for (
            target_label,
            model_name,
            instance_name) in NATIVE_SEED_TARGETS:

        instance_present = False
        instance_has_geometry = False

        if model_name in mdb.models.keys():
            model = mdb.models[model_name]
            instance_present = (
                instance_name in
                model.rootAssembly.instances.keys())

            if instance_present:
                instance = model.rootAssembly.instances[
                    instance_name]
                instance_has_geometry = (
                    len(instance.faces) > 0 and
                    len(instance.edges) > 0 and
                    len(instance.vertices) > 0)

        print('NATIVE_SEED_INSTANCE_TARGET='
              '%s|%s|%s|PRESENT=%s|'
              'HAS_GEOMETRY=%s' %
              (
                  target_label,
                  model_name,
                  instance_name,
                  yes_no(instance_present),
                  yes_no(instance_has_geometry),
              ))

        if not instance_present or not instance_has_geometry:
            all_pass = False

    for (
            target_label,
            model_label,
            model_name,
            part_name,
            orientation_index,
            target_role) in ORIENTATION_TARGETS:

        orientation_present = False

        if model_name in mdb.models.keys():
            model = mdb.models[model_name]

            if part_name in model.parts.keys():
                part = model.parts[part_name]
                orientation_present = (
                    orientation_index >= 0 and
                    orientation_index <
                    len(part.materialOrientations))

        print('ORIENTATION_TARGET='
              '%s|%s|%s|%s|INDEX=%d|ROLE=%s|'
              'PRESENT=%s' %
              (
                  target_label,
                  model_label,
                  model_name,
                  part_name,
                  orientation_index,
                  target_role,
                  yes_no(orientation_present),
              ))

        if not orientation_present:
            all_pass = False

    print('EXACT_TARGET_VALIDATION=%s' % (
        'PASS' if all_pass else 'FAIL'))
    print('EXACT_TARGET_VALIDATION_END')

    if not all_pass:
        raise AuditContractError(
            'EXACT_TARGET_VALIDATION_FAILED')


def read_shell_section_record(
        model_label,
        model_name,
        section_name):

    set_context(
        'READ_SHELL_SECTION_MEMBERS',
        'HomogeneousShellSection',
        model_name,
        'NONE',
        section_name,
        'NONE',
        model_label,
        -1,
        -1,
        -1,
        -1,
        -1,
        -1,
        -1)

    model = mdb.models[model_name]
    section_object = model.sections[section_name]

    record = {
        'model_label': model_label,
        'model_name': model_name,
        'section_name': section_name,
        'runtime_type':
            type_qualified_name(section_object),
        'name': section_object.name,
        'material': section_object.material,
        'thickness':
            float(section_object.thickness),
        'numIntPts':
            int(section_object.numIntPts),
        'thicknessType':
            str(section_object.thicknessType),
        'preIntegrate':
            str(section_object.preIntegrate),
        'poissonDefinition':
            str(section_object.poissonDefinition),
        'poisson':
            float(section_object.poisson),
        'integrationRule':
            str(section_object.integrationRule),
        'temperature':
            str(section_object.temperature),
        'idealization':
            str(section_object.idealization),
        'nTemp':
            str(section_object.nTemp),
        'thicknessModulus':
            str(section_object.thicknessModulus),
        'useDensity':
            str(section_object.useDensity),
        'density':
            float(section_object.density),
        'thicknessField':
            str(section_object.thicknessField),
        'nodalThicknessField':
            str(section_object.nodalThicknessField),
    }

    record['material_resolved'] = (
        record['material'] in model.materials.keys())

    record['signature'] = (
        str(record['material']),
        record['thickness'],
        record['numIntPts'],
        record['thicknessType'],
        record['preIntegrate'],
        record['poissonDefinition'],
        record['poisson'],
        record['integrationRule'],
        record['temperature'],
        record['idealization'],
        record['nTemp'],
        record['thicknessModulus'],
        record['useDensity'],
        record['density'],
        record['thicknessField'],
        record['nodalThicknessField'],
    )

    print('SHELL_SECTION_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SECTION_NAME=%s' % section_name)
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('MATERIAL=%s' % (
        record['material']))
    print('MATERIAL_RESOLVED=%s' % yes_no(
        record['material_resolved']))
    print('THICKNESS_MM=%s' % format_float(
        record['thickness']))
    print('NUM_INT_PTS=%d' % (
        record['numIntPts']))
    print('THICKNESS_TYPE=%s' % (
        record['thicknessType']))
    print('PRE_INTEGRATE=%s' % (
        record['preIntegrate']))
    print('POISSON_DEFINITION=%s' % (
        record['poissonDefinition']))
    print('POISSON=%s' % format_float(
        record['poisson']))
    print('INTEGRATION_RULE=%s' % (
        record['integrationRule']))
    print('TEMPERATURE=%s' % (
        record['temperature']))
    print('IDEALIZATION=%s' % (
        record['idealization']))
    print('N_TEMP=%s' % (
        record['nTemp']))
    print('THICKNESS_MODULUS=%s' % (
        record['thicknessModulus']))
    print('USE_DENSITY=%s' % (
        record['useDensity']))
    print('DENSITY=%s' % format_float(
        record['density']))
    print('THICKNESS_FIELD=%s' % (
        record['thicknessField']))
    print('NODAL_THICKNESS_FIELD=%s' % (
        record['nodalThicknessField']))
    print('SHELL_SECTION_RECORD_END')

    return record


def audit_shell_section_contract():
    print('SHELL_SECTION_MEMBER_CONTRACT_AUDIT_BEGIN')

    records = {}
    all_materials_resolved = True

    for (
            model_label,
            model_name,
            section_name) in SHELL_SECTION_TARGETS:

        record = read_shell_section_record(
            model_label,
            model_name,
            section_name)

        records[(model_label, section_name)] = record

        if not record['material_resolved']:
            all_materials_resolved = False

    native_t120 = records[
        ('T120_NATIVE', 'Q355-4mm')]
    native_t360 = records[
        ('T360_NATIVE', 'Q355-4mm')]

    native_signature_match = (
        native_t120['signature'] ==
        native_t360['signature'])

    thickness_is_4 = (
        float_equal(
            native_t120['thickness'],
            4.0,
            FLOAT_TOLERANCE) and
        float_equal(
            native_t360['thickness'],
            4.0,
            FLOAT_TOLERANCE))

    analysis_section_names = (
        'Section-5-_PICKEDSET61',
        'Section-6-_I2',
        'Section-7-_I3',
    )

    analysis_pairs_match = True
    analysis_thicknesses_match_native = True

    for section_name in analysis_section_names:
        t120_record = records[
            ('T120_ANALYSIS', section_name)]
        t360_record = records[
            ('T360_ANALYSIS', section_name)]

        pair_match = (
            t120_record['signature'] ==
            t360_record['signature'])

        t120_thickness_match = float_equal(
            t120_record['thickness'],
            native_t120['thickness'],
            FLOAT_TOLERANCE)

        t360_thickness_match = float_equal(
            t360_record['thickness'],
            native_t360['thickness'],
            FLOAT_TOLERANCE)

        if not pair_match:
            analysis_pairs_match = False

        if (
                not t120_thickness_match or
                not t360_thickness_match):
            analysis_thicknesses_match_native = False

        print('ANALYSIS_SECTION_PAIR='
              '%s|SIGNATURE_MATCH=%s|'
              'T120_THICKNESS_MATCH_NATIVE=%s|'
              'T360_THICKNESS_MATCH_NATIVE=%s' %
              (
                  section_name,
                  yes_no(pair_match),
                  yes_no(t120_thickness_match),
                  yes_no(t360_thickness_match),
              ))

    required_contract = (
        len(records) == 8 and
        all_materials_resolved and
        native_signature_match and
        thickness_is_4 and
        analysis_pairs_match and
        analysis_thicknesses_match_native)

    print('SHELL_SECTION_TARGET_COUNT=%d' % (
        len(records)))
    print('SHELL_SECTION_TARGET_COUNT_MATCH=%s' % yes_no(
        len(records) == 8))
    print('SHELL_SECTION_MATERIAL_RESOLUTION=%s' % yes_no(
        all_materials_resolved))
    print('NATIVE_T120_T360_SECTION_SIGNATURE_MATCH=%s' % yes_no(
        native_signature_match))
    print('NATIVE_SECTION_THICKNESS_IS_4_MM=%s' % yes_no(
        thickness_is_4))
    print('ANALYSIS_T120_T360_SECTION_PAIRS_MATCH=%s' % yes_no(
        analysis_pairs_match))
    print('ANALYSIS_THICKNESSES_MATCH_NATIVE=%s' % yes_no(
        analysis_thicknesses_match_native))
    print('SHELL_SECTION_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('SHELL_SECTION_MEMBER_CONTRACT_AUDIT_END')

    return {
        'records': records,
        'required_contract': required_contract,
    }


def audit_shell_assignment_contract(
        section_result):

    print('SHELL_ASSIGNMENT_CONTRACT_AUDIT_BEGIN')

    records = {}
    all_regions_resolved = True
    all_sections_resolved = True
    all_assignments_unsuppressed = True
    total_assignment_count = 0

    for (
            target_label,
            model_name,
            part_name,
            expected_assignment_count) in (
                SHELL_ASSIGNMENT_TARGETS):

        model = mdb.models[model_name]
        part = model.parts[part_name]

        assignment_index = 0

        while assignment_index < len(
                part.sectionAssignments):

            assignment = part.sectionAssignments[
                assignment_index]

            set_context(
                'READ_SHELL_ASSIGNMENT',
                'SectionAssignment',
                model_name,
                part_name,
                str(assignment.sectionName),
                'NONE',
                target_label,
                assignment_index,
                -1,
                -1,
                -1,
                -1,
                -1,
                -1)

            region_record = resolve_region_set(
                part,
                assignment.region)

            if not region_record['resolved']:
                all_regions_resolved = False

            section_resolved = (
                assignment.sectionName in
                model.sections.keys())

            if not section_resolved:
                all_sections_resolved = False

            if bool(assignment.suppressed):
                all_assignments_unsuppressed = False

            thickness = None
            normalized_value = None
            reference_shift = None

            if section_resolved:
                section_object = model.sections[
                    assignment.sectionName]

                if type_name(section_object) == (
                        'HomogeneousShellSection'):
                    thickness = float(
                        section_object.thickness)
                    normalized_value = normalized_offset(
                        assignment.offsetType,
                        assignment.offset)

                    if normalized_value is not None:
                        reference_shift = (
                            normalized_value *
                            thickness)

            counts = entity_counts(
                region_record['set_object'])

            tuple_record = region_record[
                'tuple_record']

            key = (
                target_label,
                assignment_index)

            records[key] = {
                'target_label': target_label,
                'model_name': model_name,
                'part_name': part_name,
                'assignment_index':
                    assignment_index,
                'section_name':
                    str(assignment.sectionName),
                'suppressed':
                    bool(assignment.suppressed),
                'region_set_name':
                    tuple_record['set_name'],
                'region_owner_name':
                    tuple_record['owner_name'],
                'region_repository':
                    region_record['repository'],
                'counts': counts,
                'offset':
                    float(assignment.offset),
                'offset_type':
                    str(assignment.offsetType),
                'offset_field':
                    str(assignment.offsetField),
                'thickness_assignment':
                    str(assignment.thicknessAssignment),
                'thickness': thickness,
                'normalized_offset':
                    normalized_value,
                'reference_shift':
                    reference_shift,
            }

            print('SHELL_ASSIGNMENT_RECORD_BEGIN')
            print('TARGET_LABEL=%s' % target_label)
            print('MODEL_NAME=%s' % model_name)
            print('PART_NAME=%s' % part_name)
            print('ASSIGNMENT_INDEX=%d' % (
                assignment_index))
            print('SECTION_NAME=%s' % (
                assignment.sectionName))
            print('SECTION_RESOLVED=%s' % yes_no(
                section_resolved))
            print('SUPPRESSED=%s' % scalar_text(
                assignment.suppressed))
            print('REGION_SET_NAME=%s' % scalar_text(
                tuple_record['set_name']))
            print('REGION_OWNER_NAME=%s' % scalar_text(
                tuple_record['owner_name']))
            print('REGION_REPOSITORY=%s' % (
                region_record['repository']))
            print('REGION_RESOLVED=%s' % yes_no(
                region_record['resolved']))
            print('REGION_ENTITY_COUNTS=%s' % (
                format_entity_counts(counts)))
            print('OFFSET=%s' % format_float(
                assignment.offset))
            print('OFFSET_TYPE=%s' % (
                assignment.offsetType))
            print('OFFSET_FIELD=%s' % (
                assignment.offsetField))
            print('THICKNESS_ASSIGNMENT=%s' % (
                assignment.thicknessAssignment))
            print('SECTION_THICKNESS_MM=%s' % (
                format_float(thickness)))
            print('NORMALIZED_REFERENCE_OFFSET=%s' % (
                format_float(normalized_value)))
            print('REFERENCE_SHIFT_FROM_MIDSURFACE_MM=%s' % (
                format_float(reference_shift)))
            print('SHELL_ASSIGNMENT_RECORD_END')

            assignment_index += 1
            total_assignment_count += 1

    t120_ref_bottom = records[
        ('T120_NATIVE_REF', 0)]
    t120_ref_middle = records[
        ('T120_NATIVE_REF', 1)]
    t360_ref_bottom = records[
        ('T360_NATIVE_REF', 0)]
    t360_ref_middle = records[
        ('T360_NATIVE_REF', 1)]
    copy_bottom = records[
        ('T120_NATIVE_COPY', 0)]
    copy2_top = records[
        ('T120_NATIVE_COPY2', 0)]
    copy_middle = records[
        ('T120_NATIVE_COPY', 1)]
    copy2_middle = records[
        ('T120_NATIVE_COPY2', 1)]

    t120_t360_bottom_region_match = (
        t120_ref_bottom['region_set_name'] ==
        t360_ref_bottom['region_set_name'] and
        t120_ref_bottom['counts']['faces'] ==
        t360_ref_bottom['counts']['faces'] and
        t120_ref_bottom['counts']['elements'] ==
        t360_ref_bottom['counts']['elements'] and
        t120_ref_bottom['offset_type'] ==
        t360_ref_bottom['offset_type'])

    t120_t360_middle_face_difference = (
        t120_ref_middle['counts']['faces'] -
        t360_ref_middle['counts']['faces'])

    t120_t360_middle_element_difference = (
        t120_ref_middle['counts']['elements'] -
        t360_ref_middle['counts']['elements'])

    middle_difference_contract = (
        t120_t360_middle_face_difference == 208 and
        t120_t360_middle_element_difference == 3904)

    copy_copy2_same_region = (
        copy_bottom['region_set_name'] ==
        copy2_top['region_set_name'] and
        copy_bottom['counts']['faces'] ==
        copy2_top['counts']['faces'])

    copy_copy2_same_thickness = float_equal(
        copy_bottom['thickness'],
        copy2_top['thickness'],
        FLOAT_TOLERANCE)

    top_bottom_separation = (
        copy2_top['reference_shift'] -
        copy_bottom['reference_shift'])

    top_bottom_contract = (
        copy_copy2_same_region and
        copy_copy2_same_thickness and
        copy_bottom['offset_type'] ==
        'BOTTOM_SURFACE' and
        copy2_top['offset_type'] ==
        'TOP_SURFACE' and
        float_equal(
            top_bottom_separation,
            copy2_top['thickness'],
            FLOAT_TOLERANCE))

    middle_surface_copy_contract = (
        copy_middle['offset_type'] ==
        'MIDDLE_SURFACE' and
        copy2_middle['offset_type'] ==
        'MIDDLE_SURFACE' and
        float_equal(
            copy_middle['reference_shift'],
            0.0,
            FLOAT_TOLERANCE) and
        float_equal(
            copy2_middle['reference_shift'],
            0.0,
            FLOAT_TOLERANCE))

    required_contract = (
        total_assignment_count == 14 and
        all_regions_resolved and
        all_sections_resolved and
        all_assignments_unsuppressed and
        t120_t360_bottom_region_match and
        middle_difference_contract and
        top_bottom_contract and
        middle_surface_copy_contract)

    print('GLOBAL_TARGET_SHELL_ASSIGNMENT_COUNT=%d' % (
        total_assignment_count))
    print('EXPECTED_GLOBAL_TARGET_SHELL_ASSIGNMENT_COUNT=14')
    print('SHELL_ASSIGNMENT_REGION_RESOLUTION=%s' % yes_no(
        all_regions_resolved))
    print('SHELL_ASSIGNMENT_SECTION_RESOLUTION=%s' % yes_no(
        all_sections_resolved))
    print('ALL_TARGET_SHELL_ASSIGNMENTS_UNSUPPRESSED=%s' % yes_no(
        all_assignments_unsuppressed))
    print('T120_T360_BOTTOM_SURFACE_REGION_MATCH=%s' % yes_no(
        t120_t360_bottom_region_match))
    print('T120_T360_MIDDLE_REGION_FACE_DIFFERENCE=%d' % (
        t120_t360_middle_face_difference))
    print('T120_T360_MIDDLE_REGION_ELEMENT_DIFFERENCE=%d' % (
        t120_t360_middle_element_difference))
    print('T120_T360_MIDDLE_REGION_DIFFERENCE_CONTRACT=%s' % yes_no(
        middle_difference_contract))
    print('COPY_COPY2_PICKEDSET139_REGION_MATCH=%s' % yes_no(
        copy_copy2_same_region))
    print('COPY_COPY2_SECTION_THICKNESS_MATCH=%s' % yes_no(
        copy_copy2_same_thickness))
    print('COPY_COPY2_TOP_MINUS_BOTTOM_SEPARATION_MM=%s' % (
        format_float(top_bottom_separation)))
    print('COPY_COPY2_TOP_BOTTOM_REFERENCE_SURFACE_CONTRACT=%s' % yes_no(
        top_bottom_contract))
    print('COPY_COPY2_MIDDLE_SURFACE_REGION_CONTRACT=%s' % yes_no(
        middle_surface_copy_contract))
    print('SHELL_ASSIGNMENT_CONTRACT=%s' % yes_no(
        required_contract))
    print('SHELL_ASSIGNMENT_CONTRACT_AUDIT_END')

    return {
        'records': records,
        'required_contract': required_contract,
        'top_bottom_separation':
            top_bottom_separation,
    }


def face_geometry_record(face):
    centroid = coordinate_vector3_or_none(
        face.getCentroid())

    if centroid is None:
        return None

    normal_value = vector3_or_none(
        face.getNormal(point=centroid))

    if normal_value is None:
        return None

    normal_value = normalize_vector_or_none(
        normal_value)

    if normal_value is None:
        return None

    vertex_ids = integer_tuple_or_none(
        face.getVertices())
    edge_ids = integer_tuple_or_none(
        face.getEdges())

    if vertex_ids is None or edge_ids is None:
        return None

    adjacent_indices = []

    for adjacent_face in face.getAdjacentFaces():
        adjacent_indices.append(
            int(adjacent_face.index))

    return {
        'index': int(face.index),
        'centroid': centroid,
        'normal': normal_value,
        'principal_class':
            principal_axis_class(
                normal_value,
                NORMAL_TOLERANCE),
        'vertex_ids': vertex_ids,
        'edge_ids': edge_ids,
        'adjacent_indices':
            tuple(sorted(adjacent_indices)),
        'area':
            float(
                face.getSize(
                    printResults=False)),
    }


def cluster_coordinate_levels(values, tolerance):
    levels = []

    for value in sorted(values):
        float_value = float(value)

        if not levels:
            levels.append(float_value)

        elif abs(
                float_value -
                levels[-1]) > tolerance:
            levels.append(float_value)

    return tuple(levels)


def coordinate_level_rank(
        value,
        levels,
        tolerance):

    matched_rank = None
    index = 0

    while index < len(levels):
        if abs(
                float(value) -
                levels[index]) <= tolerance:

            if matched_rank is not None:
                return None

            matched_rank = index

        index += 1

    return matched_rank


def coordinate_rank_context(part, tolerance):
    values_by_axis = [[], [], []]
    vertex_points = {}

    for vertex in part.vertices:
        point = coordinate_vector3_or_none(
            vertex.pointOn)

        if point is None:
            return None

        vertex_index = int(vertex.index)
        vertex_points[vertex_index] = point

        axis = 0

        while axis < 3:
            values_by_axis[axis].append(
                point[axis])
            axis += 1

    levels = []
    axis = 0

    while axis < 3:
        levels.append(
            cluster_coordinate_levels(
                values_by_axis[axis],
                tolerance))
        axis += 1

    levels = tuple(levels)
    vertex_ranks = {}

    for vertex_index in sorted(
            vertex_points.keys()):

        point = vertex_points[vertex_index]
        rank_triplet = []
        axis = 0

        while axis < 3:
            rank_value = coordinate_level_rank(
                point[axis],
                levels[axis],
                tolerance)

            if rank_value is None:
                return None

            rank_triplet.append(rank_value)
            axis += 1

        vertex_ranks[vertex_index] = tuple(
            rank_triplet)

    return {
        'levels': levels,
        'vertex_ranks': vertex_ranks,
    }


def rank_topology_signature(
        face_record,
        rank_context):

    if face_record is None:
        return None

    principal_class = face_record[
        'principal_class']

    if principal_class not in (
            'X', 'Y', 'Z'):
        return None

    rank_triplets = []

    for vertex_id in face_record[
            'vertex_ids']:

        if vertex_id not in (
                rank_context['vertex_ranks']):
            return None

        rank_triplets.append(
            rank_context['vertex_ranks'][
                vertex_id])

    return (
        'PLANAR_RANK_TOPOLOGY',
        principal_class,
        tuple(sorted(rank_triplets)),
        len(face_record['edge_ids']),
        len(face_record['vertex_ids']),
        len(face_record['adjacent_indices']),
    )


def build_region_face_map(
        part,
        region_name,
        rank_context):

    if region_name in part.allSets.keys():
        set_object = part.allSets[region_name]
        repository = 'PART_ALLSETS'

    elif region_name in part.allInternalSets.keys():
        set_object = part.allInternalSets[
            region_name]
        repository = 'PART_ALLINTERNALSETS'

    else:
        return None

    signature_map = {}
    records_by_index = {}
    unsupported_indices = []

    for face in set_object.faces:
        record = face_geometry_record(face)

        if record is None:
            unsupported_indices.append(
                int(face.index))
            continue

        signature = rank_topology_signature(
            record,
            rank_context)

        if signature is None:
            unsupported_indices.append(
                int(face.index))
            continue

        signature_map.setdefault(
            signature, []).append(
                record['index'])

        records_by_index[
            record['index']] = record

    for signature in signature_map:
        signature_map[signature] = tuple(
            sorted(signature_map[signature]))

    return {
        'repository': repository,
        'face_count': len(set_object.faces),
        'signature_map': signature_map,
        'records_by_index': records_by_index,
        'unsupported_indices':
            tuple(sorted(unsupported_indices)),
    }


def compare_face_maps(left_record, right_record):
    left_map = left_record['signature_map']
    right_map = right_record['signature_map']

    signatures = sorted(
        set(left_map.keys()) |
        set(right_map.keys()))

    unique_pairs = []
    left_only = []
    right_only = []
    ambiguous = []

    for signature in signatures:
        left_indices = left_map.get(
            signature, ())
        right_indices = right_map.get(
            signature, ())

        if (
                len(left_indices) == 1 and
                len(right_indices) == 1):

            unique_pairs.append((
                left_indices[0],
                right_indices[0],
            ))

        elif (
                len(left_indices) > 0 and
                len(right_indices) == 0):

            left_only.extend(left_indices)

        elif (
                len(right_indices) > 0 and
                len(left_indices) == 0):

            right_only.extend(right_indices)

        else:
            ambiguous.append((
                signature,
                left_indices,
                right_indices,
            ))

    return {
        'unique_pairs':
            tuple(sorted(unique_pairs)),
        'left_only':
            tuple(sorted(left_only)),
        'right_only':
            tuple(sorted(right_only)),
        'ambiguous':
            tuple(ambiguous),
    }


def assignment_reference_shift(
        model,
        part,
        region_name):

    matches = []

    assignment_index = 0

    while assignment_index < len(
            part.sectionAssignments):

        assignment = part.sectionAssignments[
            assignment_index]

        tuple_record = region_tuple_contract(
            assignment.region)

        if (
                tuple_record['valid'] and
                tuple_record['set_name'] ==
                region_name):

            matches.append((
                assignment_index,
                assignment,
            ))

        assignment_index += 1

    if len(matches) != 1:
        return None

    assignment = matches[0][1]
    section_name = assignment.sectionName

    if section_name not in model.sections.keys():
        return None

    section_object = model.sections[
        section_name]

    if type_name(section_object) != (
            'HomogeneousShellSection'):
        return None

    thickness = float(section_object.thickness)
    normalized_value = normalized_offset(
        assignment.offsetType,
        assignment.offset)

    if normalized_value is None:
        return None

    return {
        'section_name':
            str(section_name),
        'thickness': thickness,
        'offset_type':
            str(assignment.offsetType),
        'offset_value':
            float(assignment.offset),
        'normalized_offset':
            normalized_value,
        'reference_shift':
            normalized_value * thickness,
    }


def minimum_value(values):
    if not values:
        return None
    return min(values)


def maximum_value(values):
    if not values:
        return None
    return max(values)


def mean_value(values):
    if not values:
        return None
    return (
        sum(values) /
        float(len(values)))


def audit_geometry_profile(
        comparison_label,
        model_name,
        left_part_name,
        right_part_name,
        region_name,
        profile_name,
        profile):

    set_context(
        'AUDIT_OFFSET_GEOMETRY_PROFILE',
        'FacePair',
        model_name,
        'MULTIPLE',
        'NONE',
        region_name,
        comparison_label,
        -1,
        -1,
        -1,
        -1,
        -1,
        -1,
        -1)

    model = mdb.models[model_name]
    left_part = model.parts[left_part_name]
    right_part = model.parts[right_part_name]

    left_context = coordinate_rank_context(
        left_part,
        profile['coordinate_mm'])
    right_context = coordinate_rank_context(
        right_part,
        profile['coordinate_mm'])

    if left_context is None or right_context is None:
        raise AuditContractError(
            'COORDINATE_RANK_CONTEXT_FAILED')

    left_region = build_region_face_map(
        left_part,
        region_name,
        left_context)
    right_region = build_region_face_map(
        right_part,
        region_name,
        right_context)

    if left_region is None or right_region is None:
        raise AuditContractError(
            'GEOMETRY_REGION_RESOLUTION_FAILED')

    pairing = compare_face_maps(
        left_region,
        right_region)

    left_offset = assignment_reference_shift(
        model,
        left_part,
        region_name)
    right_offset = assignment_reference_shift(
        model,
        right_part,
        region_name)

    if left_offset is None or right_offset is None:
        raise AuditContractError(
            'ASSIGNMENT_REFERENCE_SHIFT_RESOLUTION_FAILED')

    expected_projection = (
        right_offset['reference_shift'] -
        left_offset['reference_shift'])

    normal_dot_values = []
    projection_values = []
    tangential_values = []
    normal_alignment_fail_count = 0
    projection_match_count = 0
    zero_tangential_count = 0

    for left_index, right_index in (
            pairing['unique_pairs']):

        left_face = left_region[
            'records_by_index'][left_index]
        right_face = right_region[
            'records_by_index'][right_index]

        normal_dot = vector_dot(
            left_face['normal'],
            right_face['normal'])

        normal_dot_values.append(normal_dot)

        if normal_dot < (
                1.0 - profile['normal']):
            normal_alignment_fail_count += 1

        delta = vector_subtract(
            right_face['centroid'],
            left_face['centroid'])

        projection = vector_dot(
            delta,
            left_face['normal'])

        tangential_vector = vector_subtract(
            delta,
            vector_scale(
                left_face['normal'],
                projection))

        tangential = vector_norm(
            tangential_vector)

        projection_values.append(projection)
        tangential_values.append(tangential)

        if abs(
                projection -
                expected_projection) <= (
                    profile['projection_mm']):
            projection_match_count += 1

        if tangential <= (
                profile['tangential_mm']):
            zero_tangential_count += 1

    pair_count = len(pairing['unique_pairs'])

    bijection = (
        pair_count ==
        left_region['face_count'] ==
        right_region['face_count'] and
        len(pairing['left_only']) == 0 and
        len(pairing['right_only']) == 0 and
        len(pairing['ambiguous']) == 0 and
        len(left_region['unsupported_indices']) == 0 and
        len(right_region['unsupported_indices']) == 0)

    measurement_complete = (
        bijection and
        len(projection_values) ==
        pair_count and
        len(tangential_values) ==
        pair_count)

    normal_component_match = (
        measurement_complete and
        normal_alignment_fail_count == 0 and
        projection_match_count ==
        pair_count)

    pure_normal_translation = (
        normal_component_match and
        zero_tangential_count ==
        pair_count)

    print('OFFSET_GEOMETRY_PROFILE_RECORD_BEGIN')
    print('COMPARISON_LABEL=%s' % (
        comparison_label))
    print('MODEL_NAME=%s' % model_name)
    print('LEFT_PART_NAME=%s' % left_part_name)
    print('RIGHT_PART_NAME=%s' % right_part_name)
    print('REGION_NAME=%s' % region_name)
    print('TOLERANCE_PROFILE=%s' % profile_name)
    print('LEFT_FACE_COUNT=%d' % (
        left_region['face_count']))
    print('RIGHT_FACE_COUNT=%d' % (
        right_region['face_count']))
    print('UNIQUE_FACE_PAIR_COUNT=%d' % (
        pair_count))
    print('LEFT_ONLY_FACE_COUNT=%d' % (
        len(pairing['left_only'])))
    print('RIGHT_ONLY_FACE_COUNT=%d' % (
        len(pairing['right_only'])))
    print('AMBIGUOUS_SIGNATURE_COUNT=%d' % (
        len(pairing['ambiguous'])))
    print('LEFT_UNSUPPORTED_FACE_COUNT=%d' % (
        len(left_region['unsupported_indices'])))
    print('RIGHT_UNSUPPORTED_FACE_COUNT=%d' % (
        len(right_region['unsupported_indices'])))
    print('FACE_SIGNATURE_BIJECTION=%s' % yes_no(
        bijection))
    print('LEFT_OFFSET_TYPE=%s' % (
        left_offset['offset_type']))
    print('RIGHT_OFFSET_TYPE=%s' % (
        right_offset['offset_type']))
    print('EXPECTED_NORMAL_PROJECTION_MM=%s' % (
        format_float(expected_projection)))
    print('NORMAL_DOT_MIN=%s' % format_float(
        minimum_value(normal_dot_values)))
    print('NORMAL_DOT_MAX=%s' % format_float(
        maximum_value(normal_dot_values)))
    print('NORMAL_ALIGNMENT_FAIL_COUNT=%d' % (
        normal_alignment_fail_count))
    print('NORMAL_PROJECTION_MIN_MM=%s' % (
        format_float(
            minimum_value(projection_values))))
    print('NORMAL_PROJECTION_MAX_MM=%s' % (
        format_float(
            maximum_value(projection_values))))
    print('NORMAL_PROJECTION_MEAN_MM=%s' % (
        format_float(
            mean_value(projection_values))))
    print('TANGENTIAL_RESIDUAL_MIN_MM=%s' % (
        format_float(
            minimum_value(tangential_values))))
    print('TANGENTIAL_RESIDUAL_MAX_MM=%s' % (
        format_float(
            maximum_value(tangential_values))))
    print('TANGENTIAL_RESIDUAL_MEAN_MM=%s' % (
        format_float(
            mean_value(tangential_values))))
    print('EXPECTED_PROJECTION_MATCH_COUNT=%d' % (
        projection_match_count))
    print('ZERO_TANGENTIAL_MATCH_COUNT=%d' % (
        zero_tangential_count))
    print('MEASUREMENT_COMPLETE=%s' % yes_no(
        measurement_complete))
    print('NORMAL_COMPONENT_MATCHES_REFERENCE_SHIFT=%s' % yes_no(
        normal_component_match))
    print('PURE_NORMAL_TRANSLATION_FOR_ALL_PAIRS=%s' % yes_no(
        pure_normal_translation))
    print('OFFSET_GEOMETRY_PROFILE_RECORD_END')

    return {
        'profile_name': profile_name,
        'bijection': bijection,
        'measurement_complete':
            measurement_complete,
        'normal_component_match':
            normal_component_match,
        'pure_normal_translation':
            pure_normal_translation,
        'pair_count': pair_count,
        'projection_min':
            minimum_value(projection_values),
        'projection_max':
            maximum_value(projection_values),
        'tangential_min':
            minimum_value(tangential_values),
        'tangential_max':
            maximum_value(tangential_values),
        'zero_tangential_count':
            zero_tangential_count,
    }


def geometry_profile_stable(profile_results):
    fields = (
        'bijection',
        'measurement_complete',
        'normal_component_match',
        'pure_normal_translation',
        'pair_count',
        'zero_tangential_count',
    )

    strict_result = profile_results['STRICT']
    base_result = profile_results['BASE']
    relaxed_result = profile_results['RELAXED']

    for field_name in fields:
        if not (
                strict_result[field_name] ==
                base_result[field_name] ==
                relaxed_result[field_name]):
            return False

    return True


def audit_offset_geometry_contract():
    print('OFFSET_GEOMETRY_CONTRACT_AUDIT_BEGIN')

    result_matrix = {}
    all_measurements_complete = True
    all_profiles_stable = True

    for (
            comparison_label,
            model_name,
            left_part_name,
            right_part_name) in (
                GEOMETRY_COMPARISONS):

        for region_name in GEOMETRY_REGION_NAMES:
            profile_results = {}

            for (
                    profile_name,
                    profile) in TOLERANCE_PROFILES:

                result = audit_geometry_profile(
                    comparison_label,
                    model_name,
                    left_part_name,
                    right_part_name,
                    region_name,
                    profile_name,
                    profile)

                profile_results[profile_name] = result

            stable = geometry_profile_stable(
                profile_results)

            base_result = profile_results['BASE']

            if not stable:
                all_profiles_stable = False

            if not base_result[
                    'measurement_complete']:
                all_measurements_complete = False

            result_matrix[(
                comparison_label,
                region_name)] = {
                    'stable': stable,
                    'base': base_result,
                }

            print('OFFSET_GEOMETRY_SUMMARY='
                  '%s|%s|TOLERANCE_STABLE=%s|'
                  'BIJECTION=%s|MEASUREMENT_COMPLETE=%s|'
                  'NORMAL_COMPONENT_MATCH=%s|'
                  'PURE_NORMAL_TRANSLATION=%s|'
                  'PAIR_COUNT=%d|ZERO_TANGENTIAL_COUNT=%d' %
                  (
                      comparison_label,
                      region_name,
                      yes_no(stable),
                      yes_no(base_result['bijection']),
                      yes_no(
                          base_result[
                              'measurement_complete']),
                      yes_no(
                          base_result[
                              'normal_component_match']),
                      yes_no(
                          base_result[
                              'pure_normal_translation']),
                      base_result['pair_count'],
                      base_result[
                          'zero_tangential_count'],
                  ))

    ref_p139 = result_matrix[
        ('REFERENCE_VS_COPY2', '_PickedSet139')]['base']
    ref_p61 = result_matrix[
        ('REFERENCE_VS_COPY2', '_PickedSet61')]['base']

    required_contract = (
        all_measurements_complete and
        all_profiles_stable and
        ref_p139['pair_count'] == 377 and
        ref_p139['normal_component_match'] and
        not ref_p139['pure_normal_translation'] and
        ref_p139['zero_tangential_count'] == 325 and
        ref_p61['pair_count'] == 325 and
        ref_p61['normal_component_match'] and
        not ref_p61['pure_normal_translation'] and
        ref_p61['zero_tangential_count'] == 0)

    print('ALL_OFFSET_GEOMETRY_MEASUREMENTS_COMPLETE=%s' % yes_no(
        all_measurements_complete))
    print('ALL_OFFSET_GEOMETRY_PROFILES_STABLE=%s' % yes_no(
        all_profiles_stable))
    print('COPY2_PICKEDSET139_NORMAL_COMPONENT_ASSOCIATION=STRONG')
    print('COPY2_GLOBAL_PURE_NORMAL_OFFSET_TRANSFORMATION=NO')
    print('COPY2_COMPLETE_GEOMETRY_CAUSAL_RELATION=NOT_CONFIRMED')
    print('OFFSET_GEOMETRY_CONTRACT=%s' % yes_no(
        required_contract))
    print('OFFSET_GEOMETRY_CONTRACT_AUDIT_END')

    return {
        'required_contract': required_contract,
        'result_matrix': result_matrix,
    }


def compute_element_normal(part, element):
    connectivity = element.connectivity
    nodes = element.getNodes()

    if not isinstance(connectivity, tuple):
        return None

    if not isinstance(nodes, tuple):
        return None

    if len(connectivity) != len(nodes):
        return None

    coordinates = []
    position = 0

    while position < len(connectivity):
        node_index = connectivity[position]

        if type_name(node_index) != 'int':
            return None

        if node_index < 0 or node_index >= len(part.nodes):
            return None

        indexed_node = part.nodes[node_index]
        returned_node = nodes[position]

        if int(indexed_node.label) != int(returned_node.label):
            return None

        coordinate = vector3_or_none(
            returned_node.coordinates)

        if coordinate is None:
            return None

        coordinates.append(coordinate)
        position += 1

    if len(coordinates) < 3:
        return None

    edge_12 = vector_subtract(
        coordinates[1],
        coordinates[0])
    edge_13 = vector_subtract(
        coordinates[2],
        coordinates[0])

    return normalize_vector_or_none(
        vector_cross(edge_12, edge_13))


def element_connectivity_mapping_valid(part, element):
    connectivity = element.connectivity
    nodes = element.getNodes()

    if not isinstance(connectivity, tuple):
        return False

    if not isinstance(nodes, tuple):
        return False

    if len(connectivity) != len(nodes):
        return False

    position = 0

    while position < len(connectivity):
        node_index = connectivity[position]

        if type_name(node_index) != 'int':
            return False

        if node_index < 0 or node_index >= len(part.nodes):
            return False

        indexed_node = part.nodes[node_index]
        returned_node = nodes[position]

        if int(indexed_node.label) != int(returned_node.label):
            return False

        position += 1

    return True


def face_normal(face):
    centroid = coordinate_vector3_or_none(
        face.getCentroid())

    if centroid is None:
        return None

    normal_value = vector3_or_none(
        face.getNormal(point=centroid))

    if normal_value is None:
        return None

    return normalize_vector_or_none(
        normal_value)


def expected_normal_count_dict(
        expected_normal_counts):

    result = {}

    for class_name, count_value in (
            expected_normal_counts):
        result[class_name] = count_value

    return result


def audit_single_mesh_target(
        target_label,
        model_name,
        part_name,
        role,
        expected_node_count,
        expected_element_count,
        expected_normal_counts):

    set_context(
        'AUDIT_MESH_TARGET',
        'Part',
        model_name,
        part_name,
        'NONE',
        'NONE',
        target_label,
        -1,
        -1,
        -1,
        -1,
        -1,
        -1,
        -1)

    model = mdb.models[model_name]
    part = model.parts[part_name]

    type_counts = {}
    normal_counts = {}
    invalid_normal_count = 0
    connectivity_mismatch_count = 0

    element_index = 0

    while element_index < len(part.elements):
        element = part.elements[element_index]

        set_context(
            'READ_ELEMENT_CONNECTIVITY_AND_NORMAL',
            'MeshElement',
            model_name,
            part_name,
            'NONE',
            'NONE',
            target_label,
            -1,
            -1,
            -1,
            element_index,
            int(element.label),
            -1,
            -1)

        element_type = str(element.type)
        type_counts[element_type] = (
            type_counts.get(
                element_type, 0) + 1)

        mapping_valid = element_connectivity_mapping_valid(
            part,
            element)

        if not mapping_valid:
            connectivity_mismatch_count += 1

        normal_value = compute_element_normal(
            part,
            element)

        if normal_value is None:
            invalid_normal_count += 1

        else:
            class_name = signed_principal_class(
                normal_value,
                NORMAL_TOLERANCE)

            normal_counts[class_name] = (
                normal_counts.get(
                    class_name, 0) + 1)

        element_index += 1

    face_flipped_count = 0
    face_unflipped_count = 0
    invalid_face_normal_count = 0
    face_element_positive_dot_count = 0
    face_element_negative_dot_count = 0
    face_element_zero_dot_count = 0
    unique_associated_element_labels = set()
    duplicate_association_count = 0

    if len(part.faces) > 0:
        for face in part.faces:
            set_context(
                'READ_FACE_NORMAL_AND_MESH_ASSOCIATION',
                'Face',
                model_name,
                part_name,
                'NONE',
                'NONE',
                target_label,
                -1,
                int(face.index),
                -1,
                -1,
                -1,
                -1,
                -1)

            if face.isNormalFlipped():
                face_flipped_count += 1
            else:
                face_unflipped_count += 1

            geometric_normal = face_normal(face)

            if geometric_normal is None:
                invalid_face_normal_count += 1
                continue

            face_elements = face.getElements()

            if face_elements is None:
                raise AuditContractError(
                    'MESHED_FACE_GETELEMENTS_RETURNED_NONE')

            for element in face_elements:
                label = int(element.label)

                if label in unique_associated_element_labels:
                    duplicate_association_count += 1
                else:
                    unique_associated_element_labels.add(label)

                element_normal = compute_element_normal(
                    part,
                    element)

                if element_normal is None:
                    continue

                dot_value = vector_dot(
                    geometric_normal,
                    element_normal)

                if dot_value > NORMAL_TOLERANCE:
                    face_element_positive_dot_count += 1

                elif dot_value < -NORMAL_TOLERANCE:
                    face_element_negative_dot_count += 1

                else:
                    face_element_zero_dot_count += 1

    rendered_type_counts = []

    for element_type in sorted(
            type_counts.keys()):

        rendered_type_counts.append(
            '%s=%d' % (
                element_type,
                type_counts[element_type]))

    rendered_normal_counts = []

    for class_name in sorted(
            normal_counts.keys()):

        rendered_normal_counts.append(
            '%s=%d' % (
                class_name,
                normal_counts[class_name]))

    expected_dict = expected_normal_count_dict(
        expected_normal_counts)

    count_contract = (
        len(part.nodes) ==
        expected_node_count and
        len(part.elements) ==
        expected_element_count)

    element_type_contract = (
        type_counts == {
            'S4R': expected_element_count,
        })

    normal_count_contract = (
        normal_counts == expected_dict)

    native_face_contract = True

    if role == 'NATIVE_GEOMETRY_AND_MESH':
        native_face_contract = (
            face_flipped_count == 0 and
            invalid_face_normal_count == 0 and
            len(unique_associated_element_labels) ==
            expected_element_count and
            duplicate_association_count == 0 and
            face_element_positive_dot_count ==
            expected_element_count and
            face_element_negative_dot_count == 0 and
            face_element_zero_dot_count == 0)

    required_contract = (
        count_contract and
        element_type_contract and
        invalid_normal_count == 0 and
        connectivity_mismatch_count == 0 and
        normal_count_contract and
        native_face_contract)

    print('MESH_TARGET_RECORD_BEGIN')
    print('TARGET_LABEL=%s' % target_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('ROLE=%s' % role)
    print('NODE_COUNT=%d' % len(part.nodes))
    print('EXPECTED_NODE_COUNT=%d' % (
        expected_node_count))
    print('ELEMENT_COUNT=%d' % len(part.elements))
    print('EXPECTED_ELEMENT_COUNT=%d' % (
        expected_element_count))
    print('ELEMENT_TYPE_COUNTS=%s' % (
        sequence_text(rendered_type_counts)))
    print('ELEMENT_NORMAL_CLASS_COUNTS=%s' % (
        sequence_text(rendered_normal_counts)))
    print('INVALID_ELEMENT_NORMAL_COUNT=%d' % (
        invalid_normal_count))
    print('CONNECTIVITY_INDEX_MAPPING_MISMATCH_COUNT=%d' % (
        connectivity_mismatch_count))
    print('FACE_NORMAL_FLIPPED_COUNT=%d' % (
        face_flipped_count))
    print('FACE_NORMAL_UNFLIPPED_COUNT=%d' % (
        face_unflipped_count))
    print('INVALID_FACE_NORMAL_COUNT=%d' % (
        invalid_face_normal_count))
    print('UNIQUE_FACE_ASSOCIATED_ELEMENT_COUNT=%d' % (
        len(unique_associated_element_labels)))
    print('DUPLICATE_FACE_ELEMENT_ASSOCIATION_COUNT=%d' % (
        duplicate_association_count))
    print('FACE_DOT_ELEMENT_POSITIVE_COUNT=%d' % (
        face_element_positive_dot_count))
    print('FACE_DOT_ELEMENT_NEGATIVE_COUNT=%d' % (
        face_element_negative_dot_count))
    print('FACE_DOT_ELEMENT_ZERO_COUNT=%d' % (
        face_element_zero_dot_count))
    print('MESH_COUNT_CONTRACT=%s' % yes_no(
        count_contract))
    print('MESH_ELEMENT_TYPE_CONTRACT=%s' % yes_no(
        element_type_contract))
    print('MESH_NORMAL_COUNT_CONTRACT=%s' % yes_no(
        normal_count_contract))
    print('NATIVE_FACE_ELEMENT_NORMAL_CONTRACT=%s' % yes_no(
        native_face_contract))
    print('MESH_TARGET_CONTRACT=%s' % yes_no(
        required_contract))
    print('MESH_TARGET_RECORD_END')

    return {
        'target_label': target_label,
        'node_count': len(part.nodes),
        'element_count': len(part.elements),
        'normal_counts': normal_counts,
        'required_contract': required_contract,
    }


def audit_mesh_contract():
    print('MESH_CONTRACT_AUDIT_BEGIN')

    records = {}
    all_targets_pass = True

    for target in MESH_TARGETS:
        record = audit_single_mesh_target(
            target[0],
            target[1],
            target[2],
            target[3],
            target[4],
            target[5],
            target[6])

        records[target[0]] = record

        if not record['required_contract']:
            all_targets_pass = False

    t120_native_analysis_match = (
        records['T120_NATIVE']['node_count'] ==
        records['T120_ANALYSIS']['node_count'] and
        records['T120_NATIVE']['element_count'] ==
        records['T120_ANALYSIS']['element_count'] and
        records['T120_NATIVE']['normal_counts'] ==
        records['T120_ANALYSIS']['normal_counts'])

    t360_native_analysis_match = (
        records['T360_NATIVE']['node_count'] ==
        records['T360_ANALYSIS']['node_count'] and
        records['T360_NATIVE']['element_count'] ==
        records['T360_ANALYSIS']['element_count'] and
        records['T360_NATIVE']['normal_counts'] ==
        records['T360_ANALYSIS']['normal_counts'])

    t120_t360_element_difference = (
        records['T120_NATIVE']['element_count'] -
        records['T360_NATIVE']['element_count'])

    t120_t360_positive_x_difference = (
        records['T120_NATIVE']['normal_counts']['+X'] -
        records['T360_NATIVE']['normal_counts']['+X'])

    removed_element_contract = (
        t120_t360_element_difference == 3904 and
        t120_t360_positive_x_difference == 3904)

    required_contract = (
        all_targets_pass and
        t120_native_analysis_match and
        t360_native_analysis_match and
        removed_element_contract)

    print('ALL_MESH_TARGET_CONTRACTS=%s' % yes_no(
        all_targets_pass))
    print('T120_NATIVE_ANALYSIS_MESH_MATCH=%s' % yes_no(
        t120_native_analysis_match))
    print('T360_NATIVE_ANALYSIS_MESH_MATCH=%s' % yes_no(
        t360_native_analysis_match))
    print('T120_T360_ELEMENT_COUNT_DIFFERENCE=%d' % (
        t120_t360_element_difference))
    print('T120_T360_POSITIVE_X_NORMAL_COUNT_DIFFERENCE=%d' % (
        t120_t360_positive_x_difference))
    print('REMOVED_ELEMENT_NORMAL_CLASS_CONTRACT=%s' % yes_no(
        removed_element_contract))
    print('MESH_CONTRACT=%s' % yes_no(
        required_contract))
    print('MESH_CONTRACT_AUDIT_END')

    return {
        'records': records,
        'required_contract': required_contract,
    }


def seed_signature(
        method_value,
        number_value,
        average_size_value,
        constraint_value,
        deviation_value,
        minimum_value):

    return (
        str(method_value),
        str(number_value),
        str(average_size_value),
        str(constraint_value),
        str(deviation_value),
        str(minimum_value),
    )


def audit_native_seed_target(
        target_label,
        model_name,
        instance_name):

    set_context(
        'AUDIT_NATIVE_SEED_TARGET',
        'PartInstance',
        model_name,
        'NONE',
        'NONE',
        'NONE',
        target_label,
        -1,
        -1,
        -1,
        -1,
        -1,
        -1,
        -1)

    model = mdb.models[model_name]
    assembly = model.rootAssembly
    instance = assembly.instances[
        instance_name]

    size_value = assembly.getPartSeeds(
        region=instance,
        attribute=SIZE)
    default_size_value = assembly.getPartSeeds(
        region=instance,
        attribute=DEFAULT_SIZE)
    deviation_value = assembly.getPartSeeds(
        region=instance,
        attribute=DEVIATION_FACTOR)
    minimum_value_result = assembly.getPartSeeds(
        region=instance,
        attribute=MIN_SIZE_FACTOR)

    global_seed_contract = (
        float_equal(
            size_value,
            50.0,
            FLOAT_TOLERANCE) and
        float_equal(
            default_size_value,
            30.0,
            FLOAT_TOLERANCE) and
        float_equal(
            deviation_value,
            0.1,
            FLOAT_TOLERANCE) and
        float_equal(
            minimum_value_result,
            0.1,
            FLOAT_TOLERANCE))

    signature_counts = {}
    edge_query_count = 0

    edge_index = 0

    while edge_index < len(instance.edges):
        edge = instance.edges[edge_index]

        set_context(
            'READ_NATIVE_EDGE_SEED',
            'Edge',
            model_name,
            instance.partName,
            'NONE',
            'NONE',
            target_label,
            -1,
            -1,
            edge_index,
            -1,
            -1,
            -1,
            -1)

        method_value = assembly.getEdgeSeeds(
            edge=edge,
            attribute=EDGE_SEEDING_METHOD)
        number_value = assembly.getEdgeSeeds(
            edge=edge,
            attribute=NUMBER)
        average_size_value = assembly.getEdgeSeeds(
            edge=edge,
            attribute=AVERAGE_SIZE)
        constraint_value = assembly.getEdgeSeeds(
            edge=edge,
            attribute=CONSTRAINT)
        edge_deviation_value = assembly.getEdgeSeeds(
            edge=edge,
            attribute=DEVIATION_FACTOR)
        edge_minimum_value = assembly.getEdgeSeeds(
            edge=edge,
            attribute=MIN_SIZE_FACTOR)

        signature = seed_signature(
            method_value,
            number_value,
            average_size_value,
            constraint_value,
            edge_deviation_value,
            edge_minimum_value)

        signature_counts[signature] = (
            signature_counts.get(
                signature, 0) + 1)

        edge_query_count += 1
        edge_index += 1

    rendered_signatures = []

    for signature in sorted(
            signature_counts.keys()):

        rendered_signatures.append(
            'METHOD=%s|NUMBER=%s|AVERAGE_SIZE=%s|'
            'CONSTRAINT=%s|DEVIATION=%s|MINIMUM=%s|'
            'EDGE_COUNT=%d' %
            (
                signature[0],
                signature[1],
                signature[2],
                signature[3],
                signature[4],
                signature[5],
                signature_counts[signature],
            ))

    edge_query_contract = (
        edge_query_count ==
        len(instance.edges))

    required_contract = (
        global_seed_contract and
        edge_query_contract)

    print('NATIVE_SEED_TARGET_RECORD_BEGIN')
    print('TARGET_LABEL=%s' % target_label)
    print('MODEL_NAME=%s' % model_name)
    print('INSTANCE_NAME=%s' % instance_name)
    print('PART_NAME=%s' % instance.partName)
    print('INSTANCE_EDGE_COUNT=%d' % (
        len(instance.edges)))
    print('PART_SEED_SIZE=%s' % format_float(
        size_value))
    print('PART_SEED_DEFAULT_SIZE=%s' % format_float(
        default_size_value))
    print('PART_SEED_DEVIATION_FACTOR=%s' % format_float(
        deviation_value))
    print('PART_SEED_MIN_SIZE_FACTOR=%s' % format_float(
        minimum_value_result))
    print('GLOBAL_PART_SEED_CONTRACT=%s' % yes_no(
        global_seed_contract))
    print('EDGE_SEED_QUERY_COUNT=%d' % (
        edge_query_count))
    print('EDGE_SEED_QUERY_CONTRACT=%s' % yes_no(
        edge_query_contract))
    print('EDGE_SEED_SIGNATURE_COUNT=%d' % (
        len(signature_counts)))

    for rendered_signature in rendered_signatures:
        print('EDGE_SEED_SIGNATURE=%s' % (
            rendered_signature))

    print('NATIVE_SEED_TARGET_CONTRACT=%s' % yes_no(
        required_contract))
    print('NATIVE_SEED_TARGET_RECORD_END')

    return {
        'target_label': target_label,
        'global_seed_signature': (
            float(size_value),
            float(default_size_value),
            float(deviation_value),
            float(minimum_value_result),
        ),
        'edge_count': len(instance.edges),
        'edge_query_count': edge_query_count,
        'edge_signature_counts':
            signature_counts,
        'required_contract': required_contract,
    }


def audit_seed_contract():
    print('SEED_CONTRACT_AUDIT_BEGIN')

    records = {}
    all_targets_pass = True

    for (
            target_label,
            model_name,
            instance_name) in NATIVE_SEED_TARGETS:

        record = audit_native_seed_target(
            target_label,
            model_name,
            instance_name)

        records[target_label] = record

        if not record['required_contract']:
            all_targets_pass = False

    global_seed_match = (
        records['T120_NATIVE'][
            'global_seed_signature'] ==
        records['T360_NATIVE'][
            'global_seed_signature'])

    required_contract = (
        all_targets_pass and
        global_seed_match)

    print('ALL_NATIVE_SEED_TARGET_CONTRACTS=%s' % yes_no(
        all_targets_pass))
    print('T120_T360_GLOBAL_PART_SEED_MATCH=%s' % yes_no(
        global_seed_match))
    print('ORPHAN_MESH_SEED_QUERY_ATTEMPTED=NO')
    print('ZERO_GEOMETRY_INSTANCE_SEED_QUERY_ATTEMPTED=NO')
    print('MESH_CONTROL_PUBLIC_API_AUDITED=NO')
    print('SEED_CONTRACT=%s' % yes_no(
        required_contract))
    print('SEED_CONTRACT_AUDIT_END')

    return {
        'records': records,
        'required_contract': required_contract,
    }


def datum_axis_direction(axis_object):
    direction = vector3_or_none(
        axis_object.direction)

    if direction is None:
        return None

    return normalize_vector_or_none(direction)


def read_datum_csys_basis(
        part,
        datum_key):

    if datum_key not in part.datums.keys():
        return None

    datum_object = part.datums[datum_key]

    if type_name(datum_object) != 'DatumCsys':
        return None

    axis1 = datum_axis_direction(
        datum_object.axis1)
    axis2 = datum_axis_direction(
        datum_object.axis2)
    axis3 = datum_axis_direction(
        datum_object.axis3)

    if axis1 is None or axis2 is None or axis3 is None:
        return None

    dot12 = vector_dot(axis1, axis2)
    dot13 = vector_dot(axis1, axis3)
    dot23 = vector_dot(axis2, axis3)

    cross12 = normalize_vector_or_none(
        vector_cross(axis1, axis2))

    right_handed = False

    if cross12 is not None:
        right_handed = vector_close(
            cross12,
            axis3,
            ORTHONORMAL_TOLERANCE)

    orthonormal = (
        abs(dot12) <= ORTHONORMAL_TOLERANCE and
        abs(dot13) <= ORTHONORMAL_TOLERANCE and
        abs(dot23) <= ORTHONORMAL_TOLERANCE and
        abs(vector_norm(axis1) - 1.0) <=
        ORTHONORMAL_TOLERANCE and
        abs(vector_norm(axis2) - 1.0) <=
        ORTHONORMAL_TOLERANCE and
        abs(vector_norm(axis3) - 1.0) <=
        ORTHONORMAL_TOLERANCE)

    return {
        'datum_key': datum_key,
        'axis1': axis1,
        'axis2': axis2,
        'axis3': axis3,
        'orthonormal': orthonormal,
        'right_handed': right_handed,
    }


def selected_orientation_axis(
        part,
        orientation_object):

    orientation_type = str(
        orientation_object.orientationType)
    axis_text = str(
        orientation_object.axis)

    global_axes = {
        'AXIS_1': (1.0, 0.0, 0.0),
        'AXIS_2': (0.0, 1.0, 0.0),
        'AXIS_3': (0.0, 0.0, 1.0),
    }

    if axis_text not in global_axes:
        return None

    if orientation_type == 'GLOBAL':
        return {
            'source': 'GLOBAL_COORDINATE_SYSTEM',
            'selected_axis':
                global_axes[axis_text],
            'datum_record': None,
        }

    if orientation_type == 'SYSTEM':
        local_csys = orientation_object.localCsys

        if type_name(local_csys) != 'int':
            return None

        datum_record = read_datum_csys_basis(
            part,
            int(local_csys))

        if datum_record is None:
            return None

        selected_axis = None

        if axis_text == 'AXIS_1':
            selected_axis = datum_record['axis1']

        elif axis_text == 'AXIS_2':
            selected_axis = datum_record['axis2']

        elif axis_text == 'AXIS_3':
            selected_axis = datum_record['axis3']

        return {
            'source': 'PART_DATUM_CSYS',
            'selected_axis': selected_axis,
            'datum_record': datum_record,
        }

    return None


def element_label_set(elements):
    labels = []

    for element in elements:
        labels.append(int(element.label))

    return set(labels)


def orientation_section_overlap(
        part,
        orientation_set):

    orientation_labels = element_label_set(
        orientation_set.elements)

    records = []
    union_labels = set()

    assignment_index = 0

    while assignment_index < len(
            part.sectionAssignments):

        assignment = part.sectionAssignments[
            assignment_index]

        region_record = resolve_region_set(
            part,
            assignment.region)

        if not region_record['resolved']:
            raise AuditContractError(
                'ORIENTATION_SECTION_REGION_RESOLUTION_FAILED')

        section_labels = element_label_set(
            region_record[
                'set_object'].elements)

        overlap_labels = (
            orientation_labels &
            section_labels)

        union_labels.update(
            overlap_labels)

        records.append({
            'assignment_index': assignment_index,
            'section_name':
                str(assignment.sectionName),
            'region_set_name':
                region_record[
                    'tuple_record']['set_name'],
            'region_element_count':
                len(section_labels),
            'overlap_element_count':
                len(overlap_labels),
        })

        assignment_index += 1

    return {
        'orientation_element_count':
            len(orientation_labels),
        'records': tuple(records),
        'union_overlap_count':
            len(union_labels),
        'conservation':
            len(union_labels) ==
            len(orientation_labels),
    }


def audit_orientation_target(
        target_label,
        model_label,
        model_name,
        part_name,
        orientation_index,
        target_role):

    set_context(
        'AUDIT_ORIENTATION_TARGET',
        'MaterialOrientation',
        model_name,
        part_name,
        'NONE',
        'NONE',
        target_label,
        -1,
        -1,
        -1,
        -1,
        -1,
        orientation_index,
        -1)

    model = mdb.models[model_name]
    part = model.parts[part_name]
    orientation_object = (
        part.materialOrientations[
            orientation_index])

    region_record = resolve_region_set(
        part,
        orientation_object.region)

    if not region_record['resolved']:
        raise AuditContractError(
            'ORIENTATION_REGION_RESOLUTION_FAILED')

    orientation_set = region_record[
        'set_object']
    counts = entity_counts(
        orientation_set)

    axis_record = selected_orientation_axis(
        part,
        orientation_object)

    if axis_record is None:
        raise AuditContractError(
            'ORIENTATION_SELECTED_AXIS_RESOLUTION_FAILED')

    selected_axis = axis_record[
        'selected_axis']

    positive_count = 0
    negative_count = 0
    zero_count = 0
    invalid_count = 0
    relation_entity = 'NONE'

    if counts['elements'] > 0:
        relation_entity = 'ELEMENT_NORMAL'

        for element in orientation_set.elements:
            normal_value = compute_element_normal(
                part,
                element)

            if normal_value is None:
                invalid_count += 1
                continue

            dot_value = vector_dot(
                selected_axis,
                normal_value)

            if dot_value > NORMAL_TOLERANCE:
                positive_count += 1

            elif dot_value < -NORMAL_TOLERANCE:
                negative_count += 1

            else:
                zero_count += 1

    elif counts['faces'] > 0:
        relation_entity = 'GEOMETRY_FACE_NORMAL'

        for face in orientation_set.faces:
            normal_value = face_normal(face)

            if normal_value is None:
                invalid_count += 1
                continue

            dot_value = vector_dot(
                selected_axis,
                normal_value)

            if dot_value > NORMAL_TOLERANCE:
                positive_count += 1

            elif dot_value < -NORMAL_TOLERANCE:
                negative_count += 1

            else:
                zero_count += 1

    else:
        raise AuditContractError(
            'ORIENTATION_REGION_HAS_NO_AUDITABLE_ENTITY')

    overlap_result = None

    if counts['elements'] > 0:
        overlap_result = orientation_section_overlap(
            part,
            orientation_set)

    datum_contract = True
    datum_record = axis_record[
        'datum_record']

    if datum_record is not None:
        datum_contract = (
            datum_record['orthonormal'] and
            datum_record['right_handed'])

    count_contract = True

    if counts['elements'] > 0:
        count_contract = (
            counts['elements'] ==
            ORIENTATION_REGION_EXPECTED_ELEMENT_COUNT and
            positive_count == 122 and
            negative_count ==
            ORIENTATION_OPPOSITE_EXPECTED_ELEMENT_COUNT and
            zero_count == 0)

    elif counts['faces'] > 0:
        count_contract = (
            counts['faces'] == 130 and
            positive_count == 13 and
            negative_count == 117 and
            zero_count == 0)

    overlap_contract = True

    if overlap_result is not None:
        overlap_contract = (
            overlap_result['conservation'])

    required_contract = (
        str(orientation_object.axis) ==
        'AXIS_2' and
        vector_close(
            selected_axis,
            (0.0, 1.0, 0.0),
            ORTHONORMAL_TOLERANCE) and
        invalid_count == 0 and
        count_contract and
        datum_contract and
        overlap_contract)

    print('ORIENTATION_TARGET_RECORD_BEGIN')
    print('TARGET_LABEL=%s' % target_label)
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('TARGET_ROLE=%s' % target_role)
    print('ORIENTATION_INDEX=%d' % (
        orientation_index))
    print('ORIENTATION_TYPE=%s' % (
        orientation_object.orientationType))
    print('LOCAL_CSYS=%s' % (
        orientation_object.localCsys))
    print('AXIS=%s' % (
        orientation_object.axis))
    print('ANGLE=%s' % (
        orientation_object.angle))
    print('ADDITIONAL_ROTATION_TYPE=%s' % (
        orientation_object.additionalRotationType))
    print('REGION_SET_NAME=%s' % (
        region_record[
            'tuple_record']['set_name']))
    print('REGION_SET_REPOSITORY=%s' % (
        region_record['repository']))
    print('REGION_ENTITY_COUNTS=%s' % (
        format_entity_counts(counts)))
    print('SELECTED_AXIS_SOURCE=%s' % (
        axis_record['source']))
    print('SELECTED_AXIS_VECTOR=%s' % (
        format_vector(selected_axis)))
    print('RELATION_ENTITY=%s' % (
        relation_entity))
    print('SELECTED_AXIS_DOT_NORMAL_POSITIVE_COUNT=%d' % (
        positive_count))
    print('SELECTED_AXIS_DOT_NORMAL_NEGATIVE_COUNT=%d' % (
        negative_count))
    print('SELECTED_AXIS_DOT_NORMAL_ZERO_COUNT=%d' % (
        zero_count))
    print('INVALID_NORMAL_COUNT=%d' % (
        invalid_count))

    if datum_record is None:
        print('DATUM_CSYS_CONTRACT=NOT_APPLICABLE_GLOBAL')
    else:
        print('DATUM_CSYS_KEY=%d' % (
            datum_record['datum_key']))
        print('DATUM_AXIS1=%s' % (
            format_vector(
                datum_record['axis1'])))
        print('DATUM_AXIS2=%s' % (
            format_vector(
                datum_record['axis2'])))
        print('DATUM_AXIS3=%s' % (
            format_vector(
                datum_record['axis3'])))
        print('DATUM_CSYS_ORTHONORMAL=%s' % yes_no(
            datum_record['orthonormal']))
        print('DATUM_CSYS_RIGHT_HANDED=%s' % yes_no(
            datum_record['right_handed']))

    if overlap_result is None:
        print('ORIENTATION_SECTION_OVERLAP='
              'NOT_APPLICABLE_UNMESHED')
    else:
        for overlap_record in overlap_result[
                'records']:

            print('ORIENTATION_SECTION_OVERLAP='
                  'ASSIGNMENT_INDEX=%d|SECTION=%s|'
                  'REGION=%s|REGION_ELEMENT_COUNT=%d|'
                  'OVERLAP_ELEMENT_COUNT=%d' %
                  (
                      overlap_record[
                          'assignment_index'],
                      overlap_record[
                          'section_name'],
                      overlap_record[
                          'region_set_name'],
                      overlap_record[
                          'region_element_count'],
                      overlap_record[
                          'overlap_element_count'],
                  ))

        print('ORIENTATION_SECTION_OVERLAP_UNION_COUNT=%d' % (
            overlap_result[
                'union_overlap_count']))
        print('ORIENTATION_SECTION_OVERLAP_CONSERVATION=%s' % yes_no(
            overlap_result[
                'conservation']))

    print('ORIENTATION_TARGET_CONTRACT=%s' % yes_no(
        required_contract))
    print('ORIENTATION_TARGET_RECORD_END')

    return {
        'target_label': target_label,
        'relation_entity': relation_entity,
        'positive_count': positive_count,
        'negative_count': negative_count,
        'zero_count': zero_count,
        'selected_axis': selected_axis,
        'required_contract': required_contract,
        'overlap_result': overlap_result,
    }


def audit_orientation_contract():
    print('ORIENTATION_CONTRACT_AUDIT_BEGIN')

    records = {}
    all_targets_pass = True

    for target in ORIENTATION_TARGETS:
        record = audit_orientation_target(
            target[0],
            target[1],
            target[2],
            target[3],
            target[4],
            target[5])

        records[target[0]] = record

        if not record['required_contract']:
            all_targets_pass = False

    meshed_targets = (
        'T120_NATIVE_REF',
        'T360_NATIVE_REF',
        'T120_ANALYSIS',
        'T360_ANALYSIS',
    )

    all_meshed_negative_counts = []

    for target_label in meshed_targets:
        all_meshed_negative_counts.append(
            records[target_label][
                'negative_count'])

    all_meshed_warning_count_match = True

    for count_value in all_meshed_negative_counts:
        if count_value != (
                ORIENTATION_OPPOSITE_EXPECTED_ELEMENT_COUNT):
            all_meshed_warning_count_match = False

    native_analysis_t120_match = (
        records['T120_NATIVE_REF']['positive_count'] ==
        records['T120_ANALYSIS']['positive_count'] and
        records['T120_NATIVE_REF']['negative_count'] ==
        records['T120_ANALYSIS']['negative_count'] and
        records['T120_NATIVE_REF']['zero_count'] ==
        records['T120_ANALYSIS']['zero_count'])

    native_analysis_t360_match = (
        records['T360_NATIVE_REF']['positive_count'] ==
        records['T360_ANALYSIS']['positive_count'] and
        records['T360_NATIVE_REF']['negative_count'] ==
        records['T360_ANALYSIS']['negative_count'] and
        records['T360_NATIVE_REF']['zero_count'] ==
        records['T360_ANALYSIS']['zero_count'])

    required_contract = (
        all_targets_pass and
        all_meshed_warning_count_match and
        native_analysis_t120_match and
        native_analysis_t360_match)

    print('ALL_ORIENTATION_TARGET_CONTRACTS=%s' % yes_no(
        all_targets_pass))
    print('ALL_MESHED_NEGATIVE_COUNTS=%s' % (
        sequence_text(
            all_meshed_negative_counts)))
    print('ALL_MESHED_WARNING_COUNT_MATCH=%s' % yes_no(
        all_meshed_warning_count_match))
    print('T120_NATIVE_ANALYSIS_ORIENTATION_MATCH=%s' % yes_no(
        native_analysis_t120_match))
    print('T360_NATIVE_ANALYSIS_ORIENTATION_MATCH=%s' % yes_no(
        native_analysis_t360_match))
    print('HISTORICAL_WARNING_CAUSAL_IDENTITY_CONFIRMED=NO')
    print('HISTORICAL_WARNING_CURRENT_MODEL_MECHANISM_ASSOCIATION=STRONG')
    print('NORMAL_FLIP_AUTHORIZED=NO')
    print('ORIENTATION_DELETION_AUTHORIZED=NO')
    print('ORIENTATION_CONTRACT=%s' % yes_no(
        required_contract))
    print('ORIENTATION_CONTRACT_AUDIT_END')

    return {
        'records': records,
        'required_contract': required_contract,
    }


def keyword_header(block_text):
    header_seen = False

    for line in block_text.splitlines():
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        if stripped.startswith('*'):
            return stripped.upper()

        if not header_seen:
            return ''

    return ''


def keyword_data_lines(block_text):
    result = []
    header_seen = False

    for line in block_text.splitlines():
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        if not header_seen:
            if stripped.startswith('*'):
                header_seen = True
            continue

        if stripped.startswith('*'):
            break

        result.append(stripped)

    return tuple(result)


def parse_float_or_none(value):
    stripped = value.strip()

    if not stripped:
        return None

    try:
        return float(stripped)

    except ValueError:
        return None


def node_line_has_normal_components(data_line):
    fields = data_line.split(',')

    if len(fields) < 7:
        return False

    normal_1 = parse_float_or_none(fields[4])
    normal_2 = parse_float_or_none(fields[5])
    normal_3 = parse_float_or_none(fields[6])

    return (
        normal_1 is not None and
        normal_2 is not None and
        normal_3 is not None)


def normal_keyword_is_element_type(header):
    compact = ''.join(header.split())

    return (
        compact.startswith('*NORMAL') and
        (
            'TYPE=ELEMENT' in compact or
            'TYPE=BEAM' in compact))


def audit_keyword_evidence_boundary():
    print('KEYWORD_EVIDENCE_BOUNDARY_AUDIT_BEGIN')

    records = {}
    runtime_contract = True
    initialized_model_count = 0
    uninitialized_model_count = 0
    total_normal_keyword_count = 0
    total_element_normal_keyword_count = 0
    total_node_normal_line_count = 0

    for model_label, model_name in MODEL_TARGETS:
        set_context(
            'READ_EXISTING_KEYWORDBLOCK',
            'KeywordBlock',
            model_name,
            'NONE',
            'NONE',
            'NONE',
            model_label,
            -1,
            -1,
            -1,
            -1,
            -1,
            -1,
            -1)

        model = mdb.models[model_name]
        keyword_block = model.keywordBlock
        sie_blocks = keyword_block.sieBlocks

        container_valid = (
            isinstance(sie_blocks, tuple) or
            isinstance(sie_blocks, list))

        if not container_valid:
            runtime_contract = False

        initialized = (
            container_valid and
            len(sie_blocks) > 0)

        if initialized:
            initialized_model_count += 1
        else:
            uninitialized_model_count += 1

        normal_keyword_count = 0
        element_normal_keyword_count = 0
        node_normal_line_count = 0
        node_keyword_count = 0
        element_keyword_count = 0

        if container_valid:
            block_index = 0

            while block_index < len(sie_blocks):
                set_context(
                    'READ_KEYWORDBLOCK_ENTRY',
                    'KeywordBlock.sieBlocks',
                    model_name,
                    'NONE',
                    'NONE',
                    'NONE',
                    model_label,
                    -1,
                    -1,
                    -1,
                    -1,
                    -1,
                    -1,
                    block_index)

                block_text = sie_blocks[block_index]

                if type_name(block_text) != 'str':
                    runtime_contract = False
                    block_index += 1
                    continue

                header = keyword_header(
                    block_text)
                data_lines = keyword_data_lines(
                    block_text)

                if header.startswith('*NORMAL'):
                    normal_keyword_count += 1

                    if normal_keyword_is_element_type(
                            header):
                        element_normal_keyword_count += 1

                elif header.startswith('*NODE'):
                    node_keyword_count += 1

                    for data_line in data_lines:
                        if node_line_has_normal_components(
                                data_line):
                            node_normal_line_count += 1

                elif header.startswith('*ELEMENT'):
                    element_keyword_count += 1

                block_index += 1

        total_normal_keyword_count += (
            normal_keyword_count)
        total_element_normal_keyword_count += (
            element_normal_keyword_count)
        total_node_normal_line_count += (
            node_normal_line_count)

        records[model_label] = {
            'initialized': initialized,
            'sie_block_count':
                len(sie_blocks)
                if container_valid else -1,
            'normal_keyword_count':
                normal_keyword_count,
            'element_normal_keyword_count':
                element_normal_keyword_count,
            'node_normal_line_count':
                node_normal_line_count,
        }

        print('KEYWORD_EVIDENCE_MODEL_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('SIEBLOCKS_RUNTIME_TYPE=%s' % (
            type_qualified_name(sie_blocks)))
        print('SIEBLOCKS_CONTAINER_CONTRACT=%s' % yes_no(
            container_valid))
        print('KEYWORDBLOCK_EDITED=%s' % (
            keyword_block.edited))
        print('KEYWORDBLOCK_LAST_SYNCH_COUNT=%s' % (
            format_float(
                keyword_block.lastSynchCount)))
        print('SIEBLOCK_COUNT=%d' % (
            len(sie_blocks)
            if container_valid else -1))
        print('KEYWORDBLOCK_INITIALIZED=%s' % yes_no(
            initialized))
        print('NORMAL_KEYWORD_COUNT=%d' % (
            normal_keyword_count))
        print('ELEMENT_NORMAL_KEYWORD_COUNT=%d' % (
            element_normal_keyword_count))
        print('NODE_LINE_WITH_NORMAL_COMPONENTS_COUNT=%d' % (
            node_normal_line_count))
        print('NODE_KEYWORD_COUNT=%d' % (
            node_keyword_count))
        print('ELEMENT_KEYWORD_COUNT=%d' % (
            element_keyword_count))

        if initialized:
            print('KEYWORD_NORMAL_DEFINITION_AUDIT='
                  'COMPLETE_FOR_EXISTING_SIEBLOCKS')
            print('NORMAL_DEFINITION_ABSENCE_INFERENCE_ALLOWED=YES')
        else:
            print('KEYWORD_NORMAL_DEFINITION_AUDIT='
                  'UNAVAILABLE_UNINITIALIZED_SIEBLOCKS')
            print('NORMAL_DEFINITION_ABSENCE_INFERENCE_ALLOWED=NO')

        print('KEYWORD_EVIDENCE_MODEL_RECORD_END')

    initialized_models_have_no_direct_normal_definitions = True

    for model_label in records:
        record = records[model_label]

        if record['initialized']:
            if (
                    record['normal_keyword_count'] != 0 or
                    record['node_normal_line_count'] != 0):
                initialized_models_have_no_direct_normal_definitions = False

    complete_across_all_models = (
        uninitialized_model_count == 0)

    required_contract = (
        runtime_contract and
        initialized_models_have_no_direct_normal_definitions)

    print('KEYWORDBLOCK_RUNTIME_CONTRACT=%s' % yes_no(
        runtime_contract))
    print('INITIALIZED_MODEL_COUNT=%d' % (
        initialized_model_count))
    print('UNINITIALIZED_MODEL_COUNT=%d' % (
        uninitialized_model_count))
    print('INITIALIZED_MODELS_HAVE_NO_DIRECT_NORMAL_DEFINITIONS=%s' % yes_no(
        initialized_models_have_no_direct_normal_definitions))
    print('GLOBAL_NORMAL_KEYWORD_COUNT=%d' % (
        total_normal_keyword_count))
    print('GLOBAL_ELEMENT_NORMAL_KEYWORD_COUNT=%d' % (
        total_element_normal_keyword_count))
    print('GLOBAL_NODE_NORMAL_LINE_COUNT=%d' % (
        total_node_normal_line_count))
    print('KEYWORD_NORMAL_EVIDENCE_COMPLETE_ACROSS_ALL_MODELS=%s' % yes_no(
        complete_across_all_models))
    print('T360_ANALYSIS_DIRECT_NORMAL_DEFINITION_ABSENCE_CONFIRMED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('KEYWORD_EVIDENCE_BOUNDARY_CONTRACT=%s' % yes_no(
        required_contract))
    print('KEYWORD_EVIDENCE_BOUNDARY_AUDIT_END')

    return {
        'records': records,
        'required_contract': required_contract,
        'complete_across_all_models':
            complete_across_all_models,
        'uninitialized_model_count':
            uninitialized_model_count,
    }


def audit_public_api_boundary():
    print('PUBLIC_API_EVIDENCE_BOUNDARY_BEGIN')

    print('PART_PUBLIC_EXPLICIT_ELEMENT_NORMAL_REPOSITORY_EXPOSED=NO')
    print('PART_PUBLIC_NODAL_NORMAL_REPOSITORY_EXPOSED=NO')
    print('MESHELEMENT_PUBLIC_NORMAL_MEMBER_EXPOSED=NO')
    print('MESHNODE_PUBLIC_NORMAL_MEMBER_EXPOSED=NO')
    print('ELEMENT_NORMAL_FINAL_STATE_REPRESENTATION='
          'GEOMETRY_FACE_NORMAL_OR_ELEMENT_CONNECTIVITY')
    print('NODAL_NORMAL_DIRECT_MDB_MEMBER_AUDIT='
          'NOT_APPLICABLE_NO_DOCUMENTED_MEMBER')
    print('KEYWORDBLOCK_DIRECT_NORMAL_DEFINITION_FALLBACK=YES')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ALLOWED=NO_READ_ONLY_POLICY')
    print('MESH_CONTROL_PUBLIC_API_RUNTIME_CONTRACT_AUDITED=NO')
    print('PUBLIC_API_EVIDENCE_BOUNDARY_CONTRACT=YES')
    print('PUBLIC_API_EVIDENCE_BOUNDARY_END')

    return True


def evaluate_module_4_contracts(
        exact_targets_pass,
        section_result,
        assignment_result,
        geometry_result,
        mesh_result,
        seed_result,
        orientation_result,
        keyword_result,
        api_boundary_result):

    set_context(
        'EVALUATE_MODULE_4_REQUIRED_CONTRACTS',
        'AuditContract',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1,
        -1,
        -1,
        -1,
        -1,
        -1,
        -1)

    required_contracts_pass = (
        exact_targets_pass and
        section_result['required_contract'] and
        assignment_result['required_contract'] and
        geometry_result['required_contract'] and
        mesh_result['required_contract'] and
        seed_result['required_contract'] and
        orientation_result['required_contract'] and
        keyword_result['required_contract'] and
        api_boundary_result)

    all_primary_questions_fully_resolved = False

    print('MODULE_4_REQUIRED_CONTRACT_SUMMARY_BEGIN')
    print('EXACT_TARGETS_PASS=%s' % yes_no(
        exact_targets_pass))
    print('SHELL_SECTION_MEMBER_CONTRACT=%s' % yes_no(
        section_result['required_contract']))
    print('SHELL_ASSIGNMENT_CONTRACT=%s' % yes_no(
        assignment_result['required_contract']))
    print('OFFSET_GEOMETRY_CONTRACT=%s' % yes_no(
        geometry_result['required_contract']))
    print('MESH_CONTRACT=%s' % yes_no(
        mesh_result['required_contract']))
    print('SEED_CONTRACT=%s' % yes_no(
        seed_result['required_contract']))
    print('ORIENTATION_CONTRACT=%s' % yes_no(
        orientation_result['required_contract']))
    print('KEYWORD_EVIDENCE_BOUNDARY_CONTRACT=%s' % yes_no(
        keyword_result['required_contract']))
    print('PUBLIC_API_EVIDENCE_BOUNDARY_CONTRACT=%s' % yes_no(
        api_boundary_result))
    print('MODULE_4_REQUIRED_CONTRACTS_PASS=%s' % yes_no(
        required_contracts_pass))
    print('ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=%s' % yes_no(
        all_primary_questions_fully_resolved))
    print('OPEN_EVIDENCE_BOUNDARY_1='
          'T360_ANALYSIS_KEYWORDBLOCK_UNINITIALIZED')
    print('OPEN_EVIDENCE_BOUNDARY_2='
          'T360_ANALYSIS_DIRECT_NODAL_NORMAL_ABSENCE_NOT_CONFIRMED')
    print('OPEN_EVIDENCE_BOUNDARY_3='
          'COPY2_COMPLETE_GEOMETRY_CAUSAL_RELATION_NOT_CONFIRMED')
    print('OPEN_EVIDENCE_BOUNDARY_4='
          'HISTORICAL_WARNING_CAUSAL_IDENTITY_NOT_CONFIRMED')
    print('OPEN_EVIDENCE_BOUNDARY_5='
          'MESH_CONTROL_RUNTIME_CONTRACT_NOT_AUDITED')
    print('NORMAL_FLIP_AUTHORIZED=NO')
    print('ORIENTATION_DELETION_AUTHORIZED=NO')
    print('COPY2_DELETION_AUTHORIZED=NO')
    print('MODULE_4_REQUIRED_CONTRACT_SUMMARY_END')

    return {
        'required_contracts_pass':
            required_contracts_pass,
        'all_primary_questions_fully_resolved':
            all_primary_questions_fully_resolved,
    }


def print_header():
    print('MODULE_4_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'SHELL_SECTION_NORMAL_OFFSET_AND_MESH_CONTRACT')
    print('MODULE_SCOPE='
          'SHELL_SECTION_ASSIGNMENT_OFFSET_GEOMETRY_'
          'MESH_SEED_NORMAL_ORIENTATION_AND_'
          'KEYWORD_EVIDENCE_BOUNDARY')
    print('PREVIOUS_MODULE_STATE='
          'MODULE_1_MODULE_2_MODULE_3_PASS')
    print('PREFLIGHT_RUNTIME_STATE='
          'ALL_MODULE_4_PREFLIGHT_REQUIRED_CONTRACTS_PASS')
    print('READ_ONLY_AUDIT=YES')
    print('FORMAL_GEOMETRY_TOLERANCE_PROFILE=BASE')
    print('GEOMETRY_TOLERANCE_STABILITY_PROFILES='
          'STRICT_BASE_RELAXED')
    print('SECTION_REGION_CONTRACT='
          'RS001_TUPLE_5')
    print('ELEMENT_NORMAL_METHOD='
          'RIGHT_HAND_RULE_FROM_GETNODES_ORDER')
    print('KEYWORDBLOCK_SIEBLOCKS_ACCEPTED_TYPES='
          'TUPLE_OR_LIST')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('PUBLIC_API_EVIDENCE_BOUNDARY_ENFORCED=YES')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('FEATURE_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_ASSIGNMENT_MODIFICATION_ATTEMPTED=NO')
    print('MATERIAL_ORIENTATION_MODIFICATION_ATTEMPTED=NO')
    print('ELEMENT_NORMAL_MODIFICATION_ATTEMPTED=NO')
    print('NODAL_NORMAL_MODIFICATION_ATTEMPTED=NO')
    print('MESH_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_success_footer(
        decision_result,
        read_only_pass):

    print('MODULE_4_FINAL_DECISION=PASS')
    print('MODULE_4_REQUIRED_CONTRACTS_PASS=%s' % yes_no(
        decision_result[
            'required_contracts_pass']))
    print('ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=%s' % yes_no(
        decision_result[
            'all_primary_questions_fully_resolved']))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('MODULE_4_COMPLETED_SUCCESSFULLY')
    print('MODULE_4_RERUN_REQUIRED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('NEXT_MODULE=NOT_FIXED_IN_CURRENT_CONTRACT')
    print('NEXT_ACTION='
          'LOCK_MODULE_4_RESULT_AND_DEFINE_NEXT_MODULE')
    print('MODULE_4_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_4_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
    print('FAILED_PART_NAME=%s' % (
        CURRENT_PART_NAME))
    print('FAILED_SECTION_NAME=%s' % (
        CURRENT_SECTION_NAME))
    print('FAILED_REGION_NAME=%s' % (
        CURRENT_REGION_NAME))
    print('FAILED_TARGET_LABEL=%s' % (
        CURRENT_TARGET_LABEL))
    print('FAILED_ASSIGNMENT_INDEX=%d' % (
        CURRENT_ASSIGNMENT_INDEX))
    print('FAILED_FACE_INDEX=%d' % (
        CURRENT_FACE_INDEX))
    print('FAILED_EDGE_INDEX=%d' % (
        CURRENT_EDGE_INDEX))
    print('FAILED_ELEMENT_INDEX=%d' % (
        CURRENT_ELEMENT_INDEX))
    print('FAILED_ELEMENT_LABEL=%d' % (
        CURRENT_ELEMENT_LABEL))
    print('FAILED_ORIENTATION_INDEX=%d' % (
        CURRENT_ORIENTATION_INDEX))
    print('FAILED_KEYWORD_BLOCK_INDEX=%d' % (
        CURRENT_KEYWORD_BLOCK_INDEX))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = capture_safety_snapshot()

    try:
        validate_exact_targets()
        exact_targets_pass = True

        api_boundary_result = (
            audit_public_api_boundary())
        section_result = (
            audit_shell_section_contract())
        assignment_result = (
            audit_shell_assignment_contract(
                section_result))
        geometry_result = (
            audit_offset_geometry_contract())
        mesh_result = (
            audit_mesh_contract())
        seed_result = (
            audit_seed_contract())
        orientation_result = (
            audit_orientation_contract())
        keyword_result = (
            audit_keyword_evidence_boundary())

        decision_result = evaluate_module_4_contracts(
            exact_targets_pass,
            section_result,
            assignment_result,
            geometry_result,
            mesh_result,
            seed_result,
            orientation_result,
            keyword_result,
            api_boundary_result)

        after_snapshot = capture_safety_snapshot()
        read_only_pass = compare_safety_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_4_FINAL_STATUS='
                  'SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not decision_result[
                'required_contracts_pass']:

            raise AuditContractError(
                'MODULE_4_REQUIRED_CONTRACT_FAILED')

        print_success_footer(
            decision_result,
            read_only_pass)

    except Exception:
        print_failure_context()

        after_failure_snapshot = (
            capture_safety_snapshot())

        read_only_pass = compare_safety_snapshots(
            before_snapshot,
            after_failure_snapshot)

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS' if read_only_pass else 'FAIL'))
        print('MODULE_4_FINAL_STATUS=FAILED')
        print('MODULE_4_RERUN_REQUIRED='
              'YES_AFTER_SCRIPT_OR_RUNTIME_CONTRACT_FIX')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('NEXT_MODULE=NOT_AUTHORIZED')

        if read_only_pass:
            print('SCRIPT_END='
                  'NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')


main()

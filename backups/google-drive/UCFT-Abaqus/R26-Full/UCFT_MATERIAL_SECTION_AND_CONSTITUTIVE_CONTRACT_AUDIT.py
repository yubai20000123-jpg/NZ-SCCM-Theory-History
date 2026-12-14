# -*- coding: ascii -*-
from abaqus import mdb
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MATERIAL_SECTION_AND_CONSTITUTIVE_'
    'CONTRACT_AUDIT.py')
SCRIPT_REVISION = 1

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

MODEL_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT'),
)

COMMON_MATERIAL_NAMES = (
    'GT',
    'Q355',
    'Q355-200',
    'Q355-355',
    'UC141',
)

STEEL_PLASTIC_MATERIAL_NAMES = (
    'Q355',
    'Q355-200',
    'Q355-355',
)

CONCRETE_MATERIAL_NAME = 'UC141'
REPOSITORY_ONLY_MATERIAL_NAME = 'UC141-Copy'

EXPECTED_MATERIAL_NAMES = {
    'T120_NATIVE': (
        'GT',
        'Q355',
        'Q355-200',
        'Q355-355',
        'UC141',
        'UC141-Copy',
    ),
    'T360_NATIVE': (
        'GT',
        'Q355',
        'Q355-200',
        'Q355-355',
        'UC141',
    ),
    'T120_ANALYSIS': (
        'GT',
        'Q355',
        'Q355-200',
        'Q355-355',
        'UC141',
    ),
    'T360_ANALYSIS': (
        'GT',
        'Q355',
        'Q355-200',
        'Q355-355',
        'UC141',
    ),
}

EXPECTED_SECTION_NAMES = {
    'T120_NATIVE': (
        'GT',
        'Q355',
        'Q355-200',
        'Q355-355',
        'Q355-4mm',
        'UC141',
        'gj',
    ),
    'T360_NATIVE': (
        'GT',
        'Q355',
        'Q355-200',
        'Q355-355',
        'Q355-4mm',
        'UC141',
        'gj',
    ),
    'T120_ANALYSIS': (
        'Section-1-_PICKEDSET4',
        'Section-2-_PICKEDSET31',
        'Section-3-_PICKEDSET18',
        'Section-4-_PICKEDSET5',
        'Section-5-_PICKEDSET61',
        'Section-6-_I2',
        'Section-7-_I3',
    ),
    'T360_ANALYSIS': (
        'Section-1-_PICKEDSET4',
        'Section-2-_PICKEDSET31',
        'Section-3-_PICKEDSET18',
        'Section-4-_PICKEDSET5',
        'Section-5-_PICKEDSET61',
        'Section-6-_I2',
        'Section-7-_I3',
    ),
}

EXPECTED_SECTION_RUNTIME_TYPES = {
    'T120_NATIVE': (
        ('GT', 'HomogeneousSolidSection'),
        ('Q355', 'HomogeneousSolidSection'),
        ('Q355-200', 'HomogeneousSolidSection'),
        ('Q355-355', 'HomogeneousSolidSection'),
        ('Q355-4mm', 'HomogeneousShellSection'),
        ('UC141', 'HomogeneousSolidSection'),
        ('gj', 'BeamSection'),
    ),
    'T360_NATIVE': (
        ('GT', 'HomogeneousSolidSection'),
        ('Q355', 'HomogeneousSolidSection'),
        ('Q355-200', 'HomogeneousSolidSection'),
        ('Q355-355', 'HomogeneousSolidSection'),
        ('Q355-4mm', 'HomogeneousShellSection'),
        ('UC141', 'HomogeneousSolidSection'),
        ('gj', 'BeamSection'),
    ),
    'T120_ANALYSIS': (
        ('Section-1-_PICKEDSET4', 'GeneralStiffnessSection'),
        ('Section-2-_PICKEDSET31', 'HomogeneousSolidSection'),
        ('Section-3-_PICKEDSET18', 'HomogeneousSolidSection'),
        ('Section-4-_PICKEDSET5', 'HomogeneousSolidSection'),
        ('Section-5-_PICKEDSET61', 'HomogeneousShellSection'),
        ('Section-6-_I2', 'HomogeneousShellSection'),
        ('Section-7-_I3', 'HomogeneousShellSection'),
    ),
    'T360_ANALYSIS': (
        ('Section-1-_PICKEDSET4', 'GeneralStiffnessSection'),
        ('Section-2-_PICKEDSET31', 'HomogeneousSolidSection'),
        ('Section-3-_PICKEDSET18', 'HomogeneousSolidSection'),
        ('Section-4-_PICKEDSET5', 'HomogeneousSolidSection'),
        ('Section-5-_PICKEDSET61', 'HomogeneousShellSection'),
        ('Section-6-_I2', 'HomogeneousShellSection'),
        ('Section-7-_I3', 'HomogeneousShellSection'),
    ),
}

EXPECTED_MODEL_SECTION_ASSIGNMENT_COUNTS = {
    'T120_NATIVE': 20,
    'T360_NATIVE': 18,
    'T120_ANALYSIS': 7,
    'T360_ANALYSIS': 7,
}

EXPECTED_GLOBAL_SECTION_ASSIGNMENT_COUNT = 52

NATIVE_ANALYSIS_SECTION_MAPPING = (
    (
        'NATIVE_GT_SOLID',
        'GT',
        (),
        'NATIVE_UNASSIGNED_REPOSITORY_SECTION',
    ),
    (
        'NATIVE_Q355_SOLID',
        'Q355',
        (
            'Section-2-_PICKEDSET31',
            'Section-3-_PICKEDSET18',
        ),
        'TYPE_AND_MATERIAL_MAPPING',
    ),
    (
        'NATIVE_Q355_200_SOLID',
        'Q355-200',
        (),
        'NATIVE_UNASSIGNED_REPOSITORY_SECTION',
    ),
    (
        'NATIVE_Q355_355_SOLID',
        'Q355-355',
        (),
        'NATIVE_UNASSIGNED_REPOSITORY_SECTION',
    ),
    (
        'NATIVE_Q355_4MM_SHELL',
        'Q355-4mm',
        (
            'Section-5-_PICKEDSET61',
            'Section-6-_I2',
            'Section-7-_I3',
        ),
        'TYPE_MATERIAL_AND_SHELL_MEMBER_MAPPING',
    ),
    (
        'NATIVE_UC141_SOLID',
        'UC141',
        (
            'Section-4-_PICKEDSET5',
        ),
        'TYPE_AND_MATERIAL_MAPPING',
    ),
    (
        'NATIVE_GJ_BEAM',
        'gj',
        (),
        'NATIVE_UNASSIGNED_REPOSITORY_SECTION',
    ),
    (
        'ANALYSIS_GENERAL_STIFFNESS',
        'NONE',
        (
            'Section-1-_PICKEDSET4',
        ),
        'ANALYSIS_ONLY_GENERAL_STIFFNESS_SECTION',
    ),
)

SERIALIZATION_RELATIVE_TOLERANCE = 5.0e-6
SERIALIZATION_ABSOLUTE_TOLERANCE = 1.0e-12

SERIALIZATION_RELATIVE_TOLERANCE = 5.0e-6
SERIALIZATION_ABSOLUTE_TOLERANCE = 1.0e-12

EXPECTED_SECTION_TYPES_NATIVE = (
    'BeamSection',
    'HomogeneousShellSection',
    'HomogeneousSolidSection',
)

EXPECTED_SECTION_TYPES_ANALYSIS = (
    'GeneralStiffnessSection',
    'HomogeneousShellSection',
    'HomogeneousSolidSection',
)

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_MATERIAL_NAME = 'NONE'
CURRENT_BEHAVIOR_NAME = 'NONE'
CURRENT_SECTION_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_TABLE_ROW_INDEX = -1


class AuditContractError(Exception):
    pass


def set_context(
        stage,
        object_type,
        model_name,
        material_name,
        behavior_name,
        section_name,
        part_name,
        table_row_index):

    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_MATERIAL_NAME
    global CURRENT_BEHAVIOR_NAME
    global CURRENT_SECTION_NAME
    global CURRENT_PART_NAME
    global CURRENT_TABLE_ROW_INDEX

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_MATERIAL_NAME = material_name
    CURRENT_BEHAVIOR_NAME = behavior_name
    CURRENT_SECTION_NAME = section_name
    CURRENT_PART_NAME = part_name
    CURRENT_TABLE_ROW_INDEX = table_row_index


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
        return 'None'
    return '%.16g' % float(value)


def format_numeric_row(row):
    values = []

    for value in row:
        values.append(
            format_float(value))

    return ','.join(values)


def numeric_close(
        left_value,
        right_value):

    if left_value is None and right_value is None:
        return True

    if left_value is None or right_value is None:
        return False

    left_float = float(left_value)
    right_float = float(right_value)
    difference = abs(
        left_float - right_float)
    scale = max(
        abs(left_float),
        abs(right_float))
    allowed = max(
        SERIALIZATION_ABSOLUTE_TOLERANCE,
        SERIALIZATION_RELATIVE_TOLERANCE *
        scale)

    return difference <= allowed


def numeric_sequence_close(
        left_value,
        right_value):

    if left_value is None and right_value is None:
        return True

    if left_value is None or right_value is None:
        return False

    if len(left_value) != len(right_value):
        return False

    index = 0

    while index < len(left_value):
        if not numeric_close(
                left_value[index],
                right_value[index]):
            return False

        index += 1

    return True


def numeric_table_close(
        left_value,
        right_value):

    if left_value is None and right_value is None:
        return True

    if left_value is None or right_value is None:
        return False

    if len(left_value) != len(right_value):
        return False

    row_index = 0

    while row_index < len(left_value):
        if not numeric_sequence_close(
                left_value[row_index],
                right_value[row_index]):
            return False

        row_index += 1

    return True


def numeric_sequence_diff_metrics(
        left_value,
        right_value):

    if left_value is None and right_value is None:
        return (0.0, 0.0)

    if left_value is None or right_value is None:
        return (float('inf'), float('inf'))

    if len(left_value) != len(right_value):
        return (float('inf'), float('inf'))

    max_absolute = 0.0
    max_relative = 0.0
    index = 0

    while index < len(left_value):
        left_float = float(left_value[index])
        right_float = float(right_value[index])
        absolute = abs(
            left_float - right_float)
        scale = max(
            abs(left_float),
            abs(right_float))

        if scale == 0.0:
            relative = 0.0
        else:
            relative = absolute / scale

        if absolute > max_absolute:
            max_absolute = absolute

        if relative > max_relative:
            max_relative = relative

        index += 1

    return (max_absolute, max_relative)


def numeric_table_diff_metrics(
        left_value,
        right_value):

    if left_value is None and right_value is None:
        return (0.0, 0.0)

    if left_value is None or right_value is None:
        return (float('inf'), float('inf'))

    if len(left_value) != len(right_value):
        return (float('inf'), float('inf'))

    max_absolute = 0.0
    max_relative = 0.0
    row_index = 0

    while row_index < len(left_value):
        row_metrics = numeric_sequence_diff_metrics(
            left_value[row_index],
            right_value[row_index])

        if row_metrics[0] > max_absolute:
            max_absolute = row_metrics[0]

        if row_metrics[1] > max_relative:
            max_relative = row_metrics[1]

        row_index += 1

    return (max_absolute, max_relative)


def metric_text(value):
    if value == float('inf'):
        return 'INF'
    return format_float(value)


def behavior_records_equivalent(
        left_record,
        right_record):

    left_keys = set(left_record.keys())
    right_keys = set(right_record.keys())

    if left_keys != right_keys:
        return False

    ignored_keys = set((
        'signature',
        'table',
        'tensionRecovery',
        'compressionRecovery',
    ))

    for key in sorted(left_keys):
        if key in ignored_keys:
            continue

        if left_record[key] != right_record[key]:
            return False

    if not numeric_table_close(
            left_record['table'],
            right_record['table']):
        return False

    if 'tensionRecovery' in left_record:
        if not numeric_close(
                left_record['tensionRecovery'],
                right_record['tensionRecovery']):
            return False

    if 'compressionRecovery' in left_record:
        if not numeric_close(
                left_record['compressionRecovery'],
                right_record['compressionRecovery']):
            return False

    return True


def material_records_equivalent(
        left_record,
        right_record):

    if left_record['behavior_names'] != (
            right_record['behavior_names']):
        return False

    for behavior_name in (
            left_record['behavior_names']):

        if not behavior_records_equivalent(
                left_record['behaviors'][
                    behavior_name],
                right_record['behaviors'][
                    behavior_name]):
            return False

    return True


def print_material_pair_comparison(
        material_name,
        pair_label,
        left_record,
        right_record):

    exact_match = (
        left_record['signature'] ==
        right_record['signature'])
    tolerance_match = (
        material_records_equivalent(
            left_record,
            right_record))

    print('MATERIAL_PAIR_COMPARISON_BEGIN')
    print('MATERIAL_NAME=%s' % material_name)
    print('PAIR_LABEL=%s' % pair_label)
    print('EXACT_SIGNATURE_MATCH=%s' % yes_no(
        exact_match))
    print('SERIALIZATION_TOLERANCE_MATCH=%s' % yes_no(
        tolerance_match))

    if left_record['behavior_names'] == (
            right_record['behavior_names']):

        for behavior_name in (
                left_record['behavior_names']):

            left_behavior = (
                left_record['behaviors'][
                    behavior_name])
            right_behavior = (
                right_record['behaviors'][
                    behavior_name])
            table_exact = (
                left_behavior['table'] ==
                right_behavior['table'])
            table_tolerance = (
                numeric_table_close(
                    left_behavior['table'],
                    right_behavior['table']))
            metrics = (
                numeric_table_diff_metrics(
                    left_behavior['table'],
                    right_behavior['table']))

            print('MATERIAL_BEHAVIOR_TABLE_COMPARISON='
                  '%s|EXACT=%s|TOLERANCE=%s|'
                  'MAX_ABS_DIFF=%s|MAX_REL_DIFF=%s' %
                  (
                      behavior_name,
                      yes_no(table_exact),
                      yes_no(table_tolerance),
                      metric_text(metrics[0]),
                      metric_text(metrics[1]),
                  ))

    print('MATERIAL_PAIR_COMPARISON_END')

    return {
        'exact_match': exact_match,
        'tolerance_match': tolerance_match,
    }


def section_records_equivalent(
        left_record,
        right_record):

    left_type = left_record['signature'][0]
    right_type = right_record['signature'][0]

    if left_type != right_type:
        return False

    if left_type == 'HomogeneousSolidSection':
        return (
            left_record['material'] ==
            right_record['material'] and
            numeric_close(
                left_record['thickness'],
                right_record['thickness']))

    if left_type == 'HomogeneousShellSection':
        exact_keys = (
            'material',
            'numIntPts',
            'thicknessType',
            'preIntegrate',
            'poissonDefinition',
            'integrationRule',
            'temperature',
            'idealization',
            'nTemp',
            'thicknessModulus',
            'useDensity',
            'thicknessField',
            'nodalThicknessField',
        )

        for key in exact_keys:
            if left_record[key] != right_record[key]:
                return False

        numeric_keys = (
            'thickness',
            'poisson',
            'density',
        )

        for key in numeric_keys:
            if not numeric_close(
                    left_record[key],
                    right_record[key]):
                return False

        return True

    if left_type == 'BeamSection':
        exact_keys = (
            'integration',
            'profile',
            'temperatureVar',
            'material',
            'profile_resolved',
            'material_resolved',
        )

        for key in exact_keys:
            if left_record[key] != right_record[key]:
                return False

        if not numeric_close(
                left_record['poissonRatio'],
                right_record['poissonRatio']):
            return False

        if not numeric_table_close(
                left_record['table'],
                right_record['table']):
            return False

        if not numeric_table_close(
                left_record['outputPts'],
                right_record['outputPts']):
            return False

        if not numeric_sequence_close(
                left_record['centroid'],
                right_record['centroid']):
            return False

        if not numeric_sequence_close(
                left_record['shearCenter'],
                right_record['shearCenter']):
            return False

        return True

    if left_type == 'GeneralStiffnessSection':
        exact_keys = (
            'applyThermalStress',
            'temperatureDependency',
            'dependencies',
            'poissonDefinition',
            'useDensity',
        )

        for key in exact_keys:
            if left_record[key] != right_record[key]:
                return False

        if not numeric_sequence_close(
                left_record['stiffnessMatrix'],
                right_record['stiffnessMatrix']):
            return False

        if not numeric_close(
                left_record['referenceTemperature'],
                right_record['referenceTemperature']):
            return False

        if not numeric_close(
                left_record['poisson'],
                right_record['poisson']):
            return False

        if not numeric_close(
                left_record['density'],
                right_record['density']):
            return False

        if not numeric_sequence_close(
                left_record['thermalStresses'],
                right_record['thermalStresses']):
            return False

        if not numeric_table_close(
                left_record['scalingData'],
                right_record['scalingData']):
            return False

        return True

    return False


def print_section_pair_comparison(
        section_name,
        pair_label,
        left_record,
        right_record):

    exact_match = (
        left_record['signature'] ==
        right_record['signature'])
    tolerance_match = (
        section_records_equivalent(
            left_record,
            right_record))

    print('SECTION_PAIR_COMPARISON_BEGIN')
    print('SECTION_NAME=%s' % section_name)
    print('PAIR_LABEL=%s' % pair_label)
    print('SECTION_TYPE=%s' % (
        left_record['signature'][0]))
    print('EXACT_SIGNATURE_MATCH=%s' % yes_no(
        exact_match))
    print('SERIALIZATION_TOLERANCE_MATCH=%s' % yes_no(
        tolerance_match))

    if (
            left_record['signature'][0] ==
            'GeneralStiffnessSection' and
            right_record['signature'][0] ==
            'GeneralStiffnessSection'):

        stiffness_metrics = (
            numeric_sequence_diff_metrics(
                left_record['stiffnessMatrix'],
                right_record['stiffnessMatrix']))

        print('GENERAL_STIFFNESS_MATRIX_DIFF='
              'MAX_ABS_DIFF=%s|MAX_REL_DIFF=%s' %
              (
                  metric_text(
                      stiffness_metrics[0]),
                  metric_text(
                      stiffness_metrics[1]),
              ))

    print('SECTION_PAIR_COMPARISON_END')

    return {
        'exact_match': exact_match,
        'tolerance_match': tolerance_match,
    }


def normalize_numeric_sequence(value):
    if not isinstance(value, (tuple, list)):
        return None

    result = []

    for item in value:
        if not isinstance(item, (int, float)):
            return None
        result.append(float(item))

    return tuple(result)


def normalize_numeric_table(
        model_name,
        material_name,
        behavior_name,
        table_value):

    if not isinstance(table_value, (tuple, list)):
        return None

    rows = []
    expected_column_count = None
    row_index = 0

    while row_index < len(table_value):
        set_context(
            'NORMALIZE_MATERIAL_BEHAVIOR_TABLE',
            'TableRow',
            model_name,
            material_name,
            behavior_name,
            'NONE',
            'NONE',
            row_index)

        row_value = table_value[row_index]
        normalized_row = normalize_numeric_sequence(
            row_value)

        if normalized_row is None:
            return None

        if expected_column_count is None:
            expected_column_count = len(
                normalized_row)
        elif len(normalized_row) != (
                expected_column_count):
            return None

        rows.append(normalized_row)
        row_index += 1

    return tuple(rows)


def table_column_count(table_value):
    if not table_value:
        return 0
    return len(table_value[0])


def print_table(
        model_label,
        model_name,
        material_name,
        behavior_name,
        table_value):

    print('MATERIAL_TABLE_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('BEHAVIOR_NAME=%s' % behavior_name)
    print('TABLE_ROW_COUNT=%d' % len(table_value))
    print('TABLE_COLUMN_COUNT=%d' % (
        table_column_count(table_value)))

    row_index = 0

    while row_index < len(table_value):
        print('TABLE_ROW=%d|%s' % (
            row_index,
            format_numeric_row(
                table_value[row_index])))
        row_index += 1

    print('MATERIAL_TABLE_END')


def part_assignment_snapshot(part):
    records = []
    assignment_index = 0

    while assignment_index < len(
            part.sectionAssignments):

        assignment = part.sectionAssignments[
            assignment_index]

        records.append((
            str(assignment.sectionName),
            str(assignment.suppressed),
            float(assignment.offset),
            str(assignment.offsetType),
            str(assignment.offsetField),
            str(assignment.thicknessAssignment),
            str(assignment.region),
        ))

        assignment_index += 1

    return tuple(records)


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
        material_records = []
        section_records = []
        part_records = []

        for material_name in sorted_keys(
                model.materials):
            material_object = model.materials[
                material_name]

            material_records.append((
                material_name,
                type_qualified_name(
                    material_object),
                str(material_object.name),
                str(material_object.description),
                str(
                    material_object.materialIdentifier),
            ))

        for section_name in sorted_keys(
                model.sections):
            section_object = model.sections[
                section_name]

            section_records.append((
                section_name,
                type_qualified_name(
                    section_object),
                str(section_object.name),
            ))

        for part_name in sorted_keys(
                model.parts):
            part = model.parts[part_name]

            part_records.append((
                part_name,
                len(part.sectionAssignments),
                part_assignment_snapshot(part),
            ))

        keyword_block = model.keywordBlock

        snapshot['models'][model_label] = (
            model_name,
            tuple(material_records),
            tuple(section_records),
            tuple(part_records),
            sorted_keys(model.profiles),
            str(keyword_block.edited),
            float(keyword_block.lastSynchCount),
            tuple(keyword_block.sieBlocks),
        )

    return snapshot


def compare_snapshots(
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
            'MATERIAL_SECTION_PROFILE_ASSIGNMENT_'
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
        -1)

    print('EXACT_TARGET_VALIDATION_BEGIN')
    print('EXPECTED_CAE_PATH=%s' % (
        EXPECTED_CAE_PATH))
    print('ACTUAL_CAE_PATH=%s' % (
        str(mdb.pathName)))

    path_match = (
        os.path.normcase(
            os.path.normpath(str(mdb.pathName))) ==
        os.path.normcase(
            os.path.normpath(
                EXPECTED_CAE_PATH)))

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))

    all_pass = path_match

    for model_label, model_name in MODEL_TARGETS:
        model_present = (
            model_name in mdb.models.keys())

        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(model_present)))

        if not model_present:
            all_pass = False
            continue

        model = mdb.models[model_name]

        for material_name in COMMON_MATERIAL_NAMES:
            material_present = (
                material_name in
                model.materials.keys())

            print('COMMON_MATERIAL_TARGET='
                  '%s|%s|PRESENT=%s' %
                  (
                      model_label,
                      material_name,
                      yes_no(material_present),
                  ))

            if not material_present:
                all_pass = False

        section_types = set()

        for section_name in model.sections.keys():
            section_types.add(
                type_name(
                    model.sections[
                        section_name]))

        if model_label in (
                'T120_NATIVE',
                'T360_NATIVE'):
            expected_types = set(
                EXPECTED_SECTION_TYPES_NATIVE)
        else:
            expected_types = set(
                EXPECTED_SECTION_TYPES_ANALYSIS)

        section_type_match = (
            section_types ==
            expected_types)

        print('SECTION_TYPE_SET=%s|%s' % (
            model_label,
            sequence_text(
                tuple(sorted(
                    section_types)))))
        print('SECTION_TYPE_SET_MATCH=%s|%s' % (
            model_label,
            yes_no(section_type_match)))

        if not section_type_match:
            all_pass = False

    t120_native = mdb.models[
        'Buckle-Test-T120-0707']

    repository_only_present = (
        REPOSITORY_ONLY_MATERIAL_NAME in
        t120_native.materials.keys())

    print('REPOSITORY_ONLY_MATERIAL_TARGET='
          'T120_NATIVE|%s|PRESENT=%s' %
          (
              REPOSITORY_ONLY_MATERIAL_NAME,
              yes_no(repository_only_present),
          ))

    if not repository_only_present:
        all_pass = False

    print('EXACT_TARGET_VALIDATION=%s' % (
        'PASS' if all_pass else 'FAIL'))
    print('EXACT_TARGET_VALIDATION_END')

    if not all_pass:
        raise AuditContractError(
            'EXACT_TARGET_VALIDATION_FAILED')


def read_density_behavior(
        model_label,
        model_name,
        material_name,
        material_object):

    set_context(
        'READ_DENSITY_MEMBERS',
        'Density',
        model_name,
        material_name,
        'density',
        'NONE',
        'NONE',
        -1)

    behavior = material_object.density
    table_value = normalize_numeric_table(
        model_name,
        material_name,
        'density',
        behavior.table)

    if table_value is None:
        raise AuditContractError(
            'DENSITY_TABLE_CONTRACT_FAILED')

    record = {
        'runtime_type':
            type_qualified_name(behavior),
        'table': table_value,
        'temperatureDependency':
            str(behavior.temperatureDependency),
        'dependencies':
            int(behavior.dependencies),
    }

    print('MATERIAL_BEHAVIOR_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('BEHAVIOR_NAME=density')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('TEMPERATURE_DEPENDENCY=%s' % (
        record['temperatureDependency']))
    print('DEPENDENCIES=%d' % (
        record['dependencies']))
    print('MATERIAL_BEHAVIOR_RECORD_END')

    print_table(
        model_label,
        model_name,
        material_name,
        'density',
        table_value)

    record['signature'] = (
        record['runtime_type'],
        record['temperatureDependency'],
        record['dependencies'],
        record['table'],
    )

    return record


def read_elastic_behavior(
        model_label,
        model_name,
        material_name,
        material_object):

    set_context(
        'READ_ELASTIC_MEMBERS',
        'Elastic',
        model_name,
        material_name,
        'elastic',
        'NONE',
        'NONE',
        -1)

    behavior = material_object.elastic
    table_value = normalize_numeric_table(
        model_name,
        material_name,
        'elastic',
        behavior.table)

    if table_value is None:
        raise AuditContractError(
            'ELASTIC_TABLE_CONTRACT_FAILED')

    record = {
        'runtime_type':
            type_qualified_name(behavior),
        'table': table_value,
        'type': str(behavior.type),
        'noCompression':
            str(behavior.noCompression),
        'noTension':
            str(behavior.noTension),
        'temperatureDependency':
            str(behavior.temperatureDependency),
        'dependencies':
            int(behavior.dependencies),
        'moduli':
            str(behavior.moduli),
    }

    print('MATERIAL_BEHAVIOR_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('BEHAVIOR_NAME=elastic')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('ELASTIC_TYPE=%s' % (
        record['type']))
    print('NO_COMPRESSION=%s' % (
        record['noCompression']))
    print('NO_TENSION=%s' % (
        record['noTension']))
    print('TEMPERATURE_DEPENDENCY=%s' % (
        record['temperatureDependency']))
    print('DEPENDENCIES=%d' % (
        record['dependencies']))
    print('MODULI=%s' % (
        record['moduli']))
    print('MATERIAL_BEHAVIOR_RECORD_END')

    print_table(
        model_label,
        model_name,
        material_name,
        'elastic',
        table_value)

    record['signature'] = (
        record['runtime_type'],
        record['type'],
        record['noCompression'],
        record['noTension'],
        record['temperatureDependency'],
        record['dependencies'],
        record['moduli'],
        record['table'],
    )

    return record


def read_plastic_behavior(
        model_label,
        model_name,
        material_name,
        material_object):

    set_context(
        'READ_PLASTIC_MEMBERS',
        'Plastic',
        model_name,
        material_name,
        'plastic',
        'NONE',
        'NONE',
        -1)

    behavior = material_object.plastic
    table_value = normalize_numeric_table(
        model_name,
        material_name,
        'plastic',
        behavior.table)

    if table_value is None:
        raise AuditContractError(
            'PLASTIC_TABLE_CONTRACT_FAILED')

    record = {
        'runtime_type':
            type_qualified_name(behavior),
        'table': table_value,
        'hardening':
            str(behavior.hardening),
        'rate':
            str(behavior.rate),
        'dataType':
            str(behavior.dataType),
        'strainRangeDependency':
            str(
                behavior.strainRangeDependency),
        'numBackstresses':
            int(behavior.numBackstresses),
        'temperatureDependency':
            str(behavior.temperatureDependency),
        'dependencies':
            int(behavior.dependencies),
    }

    print('MATERIAL_BEHAVIOR_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('BEHAVIOR_NAME=plastic')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('HARDENING=%s' % (
        record['hardening']))
    print('RATE_DEPENDENCY=%s' % (
        record['rate']))
    print('DATA_TYPE=%s' % (
        record['dataType']))
    print('STRAIN_RANGE_DEPENDENCY=%s' % (
        record['strainRangeDependency']))
    print('NUM_BACKSTRESSES=%d' % (
        record['numBackstresses']))
    print('TEMPERATURE_DEPENDENCY=%s' % (
        record['temperatureDependency']))
    print('DEPENDENCIES=%d' % (
        record['dependencies']))
    print('MATERIAL_BEHAVIOR_RECORD_END')

    print_table(
        model_label,
        model_name,
        material_name,
        'plastic',
        table_value)

    record['signature'] = (
        record['runtime_type'],
        record['hardening'],
        record['rate'],
        record['dataType'],
        record['strainRangeDependency'],
        record['numBackstresses'],
        record['temperatureDependency'],
        record['dependencies'],
        record['table'],
    )

    return record


def read_cdp_behavior(
        model_label,
        model_name,
        material_name,
        material_object):

    set_context(
        'READ_CDP_MEMBERS',
        'ConcreteDamagedPlasticity',
        model_name,
        material_name,
        'concreteDamagedPlasticity',
        'NONE',
        'NONE',
        -1)

    behavior = (
        material_object.concreteDamagedPlasticity)
    table_value = normalize_numeric_table(
        model_name,
        material_name,
        'concreteDamagedPlasticity',
        behavior.table)

    if table_value is None:
        raise AuditContractError(
            'CDP_TABLE_CONTRACT_FAILED')

    record = {
        'runtime_type':
            type_qualified_name(behavior),
        'table': table_value,
        'temperatureDependency':
            str(behavior.temperatureDependency),
        'dependencies':
            int(behavior.dependencies),
    }

    print('MATERIAL_BEHAVIOR_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('BEHAVIOR_NAME=concreteDamagedPlasticity')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('TEMPERATURE_DEPENDENCY=%s' % (
        record['temperatureDependency']))
    print('DEPENDENCIES=%d' % (
        record['dependencies']))
    print('MATERIAL_BEHAVIOR_RECORD_END')

    print_table(
        model_label,
        model_name,
        material_name,
        'concreteDamagedPlasticity',
        table_value)

    record['signature'] = (
        record['runtime_type'],
        record['temperatureDependency'],
        record['dependencies'],
        record['table'],
    )

    return behavior, record


def read_cdp_compression_hardening(
        model_label,
        model_name,
        material_name,
        cdp_object):

    set_context(
        'READ_CDP_COMPRESSION_HARDENING_MEMBERS',
        'ConcreteCompressionHardening',
        model_name,
        material_name,
        'concreteCompressionHardening',
        'NONE',
        'NONE',
        -1)

    behavior = (
        cdp_object.concreteCompressionHardening)
    table_value = normalize_numeric_table(
        model_name,
        material_name,
        'concreteCompressionHardening',
        behavior.table)

    if table_value is None:
        raise AuditContractError(
            'CDP_COMPRESSION_HARDENING_TABLE_'
            'CONTRACT_FAILED')

    record = {
        'runtime_type':
            type_qualified_name(behavior),
        'table': table_value,
        'rate': str(behavior.rate),
        'temperatureDependency':
            str(behavior.temperatureDependency),
        'dependencies':
            int(behavior.dependencies),
    }

    print('MATERIAL_BEHAVIOR_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('BEHAVIOR_NAME=concreteCompressionHardening')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('RATE_DEPENDENCY=%s' % (
        record['rate']))
    print('TEMPERATURE_DEPENDENCY=%s' % (
        record['temperatureDependency']))
    print('DEPENDENCIES=%d' % (
        record['dependencies']))
    print('MATERIAL_BEHAVIOR_RECORD_END')

    print_table(
        model_label,
        model_name,
        material_name,
        'concreteCompressionHardening',
        table_value)

    record['signature'] = (
        record['runtime_type'],
        record['rate'],
        record['temperatureDependency'],
        record['dependencies'],
        record['table'],
    )

    return record


def read_cdp_tension_stiffening(
        model_label,
        model_name,
        material_name,
        cdp_object):

    set_context(
        'READ_CDP_TENSION_STIFFENING_MEMBERS',
        'ConcreteTensionStiffening',
        model_name,
        material_name,
        'concreteTensionStiffening',
        'NONE',
        'NONE',
        -1)

    behavior = (
        cdp_object.concreteTensionStiffening)
    table_value = normalize_numeric_table(
        model_name,
        material_name,
        'concreteTensionStiffening',
        behavior.table)

    if table_value is None:
        raise AuditContractError(
            'CDP_TENSION_STIFFENING_TABLE_'
            'CONTRACT_FAILED')

    record = {
        'runtime_type':
            type_qualified_name(behavior),
        'table': table_value,
        'rate': str(behavior.rate),
        'type': str(behavior.type),
        'temperatureDependency':
            str(behavior.temperatureDependency),
        'dependencies':
            int(behavior.dependencies),
    }

    print('MATERIAL_BEHAVIOR_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('BEHAVIOR_NAME=concreteTensionStiffening')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('RATE_DEPENDENCY=%s' % (
        record['rate']))
    print('TENSION_STIFFENING_TYPE=%s' % (
        record['type']))
    print('TEMPERATURE_DEPENDENCY=%s' % (
        record['temperatureDependency']))
    print('DEPENDENCIES=%d' % (
        record['dependencies']))
    print('MATERIAL_BEHAVIOR_RECORD_END')

    print_table(
        model_label,
        model_name,
        material_name,
        'concreteTensionStiffening',
        table_value)

    record['signature'] = (
        record['runtime_type'],
        record['rate'],
        record['type'],
        record['temperatureDependency'],
        record['dependencies'],
        record['table'],
    )

    return record


def read_cdp_compression_damage(
        model_label,
        model_name,
        material_name,
        cdp_object):

    set_context(
        'READ_CDP_COMPRESSION_DAMAGE_MEMBERS',
        'ConcreteCompressionDamage',
        model_name,
        material_name,
        'concreteCompressionDamage',
        'NONE',
        'NONE',
        -1)

    behavior = (
        cdp_object.concreteCompressionDamage)
    table_value = normalize_numeric_table(
        model_name,
        material_name,
        'concreteCompressionDamage',
        behavior.table)

    if table_value is None:
        raise AuditContractError(
            'CDP_COMPRESSION_DAMAGE_TABLE_'
            'CONTRACT_FAILED')

    record = {
        'runtime_type':
            type_qualified_name(behavior),
        'table': table_value,
        'tensionRecovery':
            float(behavior.tensionRecovery),
        'temperatureDependency':
            str(behavior.temperatureDependency),
        'dependencies':
            int(behavior.dependencies),
    }

    print('MATERIAL_BEHAVIOR_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('BEHAVIOR_NAME=concreteCompressionDamage')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('TENSION_RECOVERY=%s' % format_float(
        record['tensionRecovery']))
    print('TEMPERATURE_DEPENDENCY=%s' % (
        record['temperatureDependency']))
    print('DEPENDENCIES=%d' % (
        record['dependencies']))
    print('MATERIAL_BEHAVIOR_RECORD_END')

    print_table(
        model_label,
        model_name,
        material_name,
        'concreteCompressionDamage',
        table_value)

    record['signature'] = (
        record['runtime_type'],
        record['tensionRecovery'],
        record['temperatureDependency'],
        record['dependencies'],
        record['table'],
    )

    return record


def read_cdp_tension_damage(
        model_label,
        model_name,
        material_name,
        cdp_object):

    set_context(
        'READ_CDP_TENSION_DAMAGE_MEMBERS',
        'ConcreteTensionDamage',
        model_name,
        material_name,
        'concreteTensionDamage',
        'NONE',
        'NONE',
        -1)

    behavior = (
        cdp_object.concreteTensionDamage)
    table_value = normalize_numeric_table(
        model_name,
        material_name,
        'concreteTensionDamage',
        behavior.table)

    if table_value is None:
        raise AuditContractError(
            'CDP_TENSION_DAMAGE_TABLE_'
            'CONTRACT_FAILED')

    record = {
        'runtime_type':
            type_qualified_name(behavior),
        'table': table_value,
        'compressionRecovery':
            float(behavior.compressionRecovery),
        'type': str(behavior.type),
        'temperatureDependency':
            str(behavior.temperatureDependency),
        'dependencies':
            int(behavior.dependencies),
    }

    print('MATERIAL_BEHAVIOR_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('BEHAVIOR_NAME=concreteTensionDamage')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('COMPRESSION_RECOVERY=%s' % format_float(
        record['compressionRecovery']))
    print('TENSION_DAMAGE_TYPE=%s' % (
        record['type']))
    print('TEMPERATURE_DEPENDENCY=%s' % (
        record['temperatureDependency']))
    print('DEPENDENCIES=%d' % (
        record['dependencies']))
    print('MATERIAL_BEHAVIOR_RECORD_END')

    print_table(
        model_label,
        model_name,
        material_name,
        'concreteTensionDamage',
        table_value)

    record['signature'] = (
        record['runtime_type'],
        record['compressionRecovery'],
        record['type'],
        record['temperatureDependency'],
        record['dependencies'],
        record['table'],
    )

    return record


def read_material_contract(
        model_label,
        model_name,
        material_name):

    set_context(
        'READ_MATERIAL_TYPE_SPECIFIC_CONTRACT',
        'Material',
        model_name,
        material_name,
        'NONE',
        'NONE',
        'NONE',
        -1)

    model = mdb.models[model_name]
    material_object = model.materials[
        material_name]
    behaviors = {}

    print('MATERIAL_TYPE_SPECIFIC_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('MATERIAL_RUNTIME_TYPE=%s' % (
        type_qualified_name(
            material_object)))
    print('MATERIAL_DESCRIPTION=%s' % (
        material_object.description))
    print('MATERIAL_IDENTIFIER=%s' % (
        material_object.materialIdentifier))

    behaviors['density'] = (
        read_density_behavior(
            model_label,
            model_name,
            material_name,
            material_object))

    behaviors['elastic'] = (
        read_elastic_behavior(
            model_label,
            model_name,
            material_name,
            material_object))

    if material_name in (
            STEEL_PLASTIC_MATERIAL_NAMES):
        behaviors['plastic'] = (
            read_plastic_behavior(
                model_label,
                model_name,
                material_name,
                material_object))

    if material_name == (
            CONCRETE_MATERIAL_NAME):
        cdp_object, cdp_record = (
            read_cdp_behavior(
                model_label,
                model_name,
                material_name,
                material_object))

        behaviors[
            'concreteDamagedPlasticity'] = (
                cdp_record)
        behaviors[
            'concreteCompressionHardening'] = (
                read_cdp_compression_hardening(
                    model_label,
                    model_name,
                    material_name,
                    cdp_object))
        behaviors[
            'concreteTensionStiffening'] = (
                read_cdp_tension_stiffening(
                    model_label,
                    model_name,
                    material_name,
                    cdp_object))
        behaviors[
            'concreteCompressionDamage'] = (
                read_cdp_compression_damage(
                    model_label,
                    model_name,
                    material_name,
                    cdp_object))
        behaviors[
            'concreteTensionDamage'] = (
                read_cdp_tension_damage(
                    model_label,
                    model_name,
                    material_name,
                    cdp_object))

    behavior_names = tuple(sorted(
        behaviors.keys()))

    print('EXPECTED_DIRECT_BEHAVIOR_NAMES=%s' % (
        sequence_text(behavior_names)))
    print('MATERIAL_TYPE_SPECIFIC_RECORD_END')

    signature = []

    for behavior_name in behavior_names:
        signature.append((
            behavior_name,
            behaviors[
                behavior_name]['signature'],
        ))

    return {
        'material_name': material_name,
        'behaviors': behaviors,
        'behavior_names': behavior_names,
        'signature': tuple(signature),
    }


def audit_material_contracts():
    print('MATERIAL_TYPE_SPECIFIC_CONTRACT_AUDIT_BEGIN')
    print('SERIALIZATION_RELATIVE_TOLERANCE=%s' % (
        format_float(
            SERIALIZATION_RELATIVE_TOLERANCE)))
    print('SERIALIZATION_ABSOLUTE_TOLERANCE=%s' % (
        format_float(
            SERIALIZATION_ABSOLUTE_TOLERANCE)))

    records = {}

    for model_label, model_name in MODEL_TARGETS:
        records[model_label] = {}

        for material_name in COMMON_MATERIAL_NAMES:
            record = read_material_contract(
                model_label,
                model_name,
                material_name)

            records[model_label][
                material_name] = record

    expected_behavior_schema = {
        'GT': (
            'density',
            'elastic',
        ),
        'Q355': (
            'density',
            'elastic',
            'plastic',
        ),
        'Q355-200': (
            'density',
            'elastic',
            'plastic',
        ),
        'Q355-355': (
            'density',
            'elastic',
            'plastic',
        ),
        'UC141': (
            'concreteCompressionDamage',
            'concreteCompressionHardening',
            'concreteDamagedPlasticity',
            'concreteTensionDamage',
            'concreteTensionStiffening',
            'density',
            'elastic',
        ),
    }

    behavior_schema_contract = True

    for model_label in sorted(records.keys()):
        for material_name in COMMON_MATERIAL_NAMES:
            expected_names = tuple(sorted(
                expected_behavior_schema[
                    material_name]))
            actual_names = records[
                model_label][
                    material_name][
                        'behavior_names']

            match = (
                actual_names ==
                expected_names)

            print('MATERIAL_BEHAVIOR_SCHEMA='
                  '%s|%s|MATCH=%s|ACTUAL=%s' %
                  (
                      model_label,
                      material_name,
                      yes_no(match),
                      sequence_text(
                          actual_names),
                  ))

            if not match:
                behavior_schema_contract = False

    native_exact_match = True
    analysis_exact_match = True
    native_analysis_tolerance_match = True
    native_analysis_exact_match = True

    for material_name in COMMON_MATERIAL_NAMES:
        native_result = (
            print_material_pair_comparison(
                material_name,
                'T120_NATIVE_VS_T360_NATIVE',
                records['T120_NATIVE'][
                    material_name],
                records['T360_NATIVE'][
                    material_name]))

        analysis_result = (
            print_material_pair_comparison(
                material_name,
                'T120_ANALYSIS_VS_T360_ANALYSIS',
                records['T120_ANALYSIS'][
                    material_name],
                records['T360_ANALYSIS'][
                    material_name]))

        t120_cross_result = (
            print_material_pair_comparison(
                material_name,
                'T120_NATIVE_VS_T120_ANALYSIS',
                records['T120_NATIVE'][
                    material_name],
                records['T120_ANALYSIS'][
                    material_name]))

        t360_cross_result = (
            print_material_pair_comparison(
                material_name,
                'T360_NATIVE_VS_T360_ANALYSIS',
                records['T360_NATIVE'][
                    material_name],
                records['T360_ANALYSIS'][
                    material_name]))

        if not native_result['exact_match']:
            native_exact_match = False

        if not analysis_result['exact_match']:
            analysis_exact_match = False

        if (
                not t120_cross_result[
                    'tolerance_match'] or
                not t360_cross_result[
                    'tolerance_match']):
            native_analysis_tolerance_match = False

        if (
                not t120_cross_result[
                    'exact_match'] or
                not t360_cross_result[
                    'exact_match']):
            native_analysis_exact_match = False

    required_contract = (
        behavior_schema_contract and
        native_exact_match and
        analysis_exact_match and
        native_analysis_tolerance_match)

    print('NATIVE_T120_T360_MATERIAL_EXACT_MATCH=%s' % yes_no(
        native_exact_match))
    print('ANALYSIS_T120_T360_MATERIAL_EXACT_MATCH=%s' % yes_no(
        analysis_exact_match))
    print('NATIVE_ANALYSIS_MATERIAL_EXACT_MATCH=%s' % yes_no(
        native_analysis_exact_match))
    print('NATIVE_ANALYSIS_MATERIAL_SERIALIZATION_'
          'TOLERANCE_MATCH=%s' % yes_no(
              native_analysis_tolerance_match))
    print('MATERIAL_BEHAVIOR_SCHEMA_CONTRACT=%s' % yes_no(
        behavior_schema_contract))
    print('MATERIAL_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('MATERIAL_TYPE_SPECIFIC_CONTRACT_AUDIT_END')

    return {
        'records': records,
        'behavior_schema_contract':
            behavior_schema_contract,
        'native_exact_match':
            native_exact_match,
        'analysis_exact_match':
            analysis_exact_match,
        'native_analysis_exact_match':
            native_analysis_exact_match,
        'native_analysis_tolerance_match':
            native_analysis_tolerance_match,
        'required_contract':
            required_contract,
    }



def read_homogeneous_solid_section(
        model_label,
        model_name,
        section_name,
        section_object):

    set_context(
        'READ_HOMOGENEOUS_SOLID_SECTION_MEMBERS',
        'HomogeneousSolidSection',
        model_name,
        'NONE',
        'NONE',
        section_name,
        'NONE',
        -1)

    record = {
        'runtime_type':
            type_qualified_name(section_object),
        'name': str(section_object.name),
        'material':
            str(section_object.material),
        'thickness':
            section_object.thickness,
    }

    if record['thickness'] is not None:
        record['thickness'] = float(
            record['thickness'])

    print('SECTION_TYPE_SPECIFIC_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SECTION_NAME=%s' % section_name)
    print('SECTION_TYPE=HomogeneousSolidSection')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('MATERIAL=%s' % (
        record['material']))
    print('THICKNESS=%s' % format_float(
        record['thickness']))
    print('SECTION_TYPE_SPECIFIC_RECORD_END')

    record['signature'] = (
        'HomogeneousSolidSection',
        record['material'],
        record['thickness'],
    )

    return record


def read_homogeneous_shell_section(
        model_label,
        model_name,
        section_name,
        section_object):

    set_context(
        'READ_HOMOGENEOUS_SHELL_SECTION_MEMBERS',
        'HomogeneousShellSection',
        model_name,
        'NONE',
        'NONE',
        section_name,
        'NONE',
        -1)

    record = {
        'runtime_type':
            type_qualified_name(section_object),
        'name': str(section_object.name),
        'material':
            str(section_object.material),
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

    print('SECTION_TYPE_SPECIFIC_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SECTION_NAME=%s' % section_name)
    print('SECTION_TYPE=HomogeneousShellSection')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('MATERIAL=%s' % (
        record['material']))
    print('THICKNESS=%s' % format_float(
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
    print('SECTION_TYPE_SPECIFIC_RECORD_END')

    record['signature'] = (
        'HomogeneousShellSection',
        record['material'],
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

    return record


def read_beam_section(
        model_label,
        model_name,
        section_name,
        section_object,
        model):

    set_context(
        'READ_BEAM_SECTION_MEMBERS',
        'BeamSection',
        model_name,
        'NONE',
        'NONE',
        section_name,
        'NONE',
        -1)

    table_value = normalize_numeric_table(
        model_name,
        'NONE',
        'BeamSection:%s' % section_name,
        section_object.table)

    if table_value is None:
        raise AuditContractError(
            'BEAM_SECTION_TABLE_CONTRACT_FAILED')

    output_pts = normalize_numeric_table(
        model_name,
        'NONE',
        'BeamSectionOutputPts:%s' % section_name,
        section_object.outputPts)

    if output_pts is None:
        raise AuditContractError(
            'BEAM_SECTION_OUTPUT_PTS_CONTRACT_FAILED')

    centroid = normalize_numeric_sequence(
        section_object.centroid)
    shear_center = normalize_numeric_sequence(
        section_object.shearCenter)

    if centroid is None or shear_center is None:
        raise AuditContractError(
            'BEAM_SECTION_POINT_CONTRACT_FAILED')

    record = {
        'runtime_type':
            type_qualified_name(section_object),
        'name': str(section_object.name),
        'integration':
            str(section_object.integration),
        'profile':
            str(section_object.profile),
        'poissonRatio':
            float(section_object.poissonRatio),
        'temperatureVar':
            str(section_object.temperatureVar),
        'material':
            str(section_object.material),
        'table': table_value,
        'outputPts': output_pts,
        'centroid': centroid,
        'shearCenter': shear_center,
    }

    record['profile_resolved'] = (
        record['profile'] in
        model.profiles.keys())
    record['material_resolved'] = (
        record['material'] == '' or
        record['material'] in
        model.materials.keys())

    print('SECTION_TYPE_SPECIFIC_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SECTION_NAME=%s' % section_name)
    print('SECTION_TYPE=BeamSection')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('INTEGRATION=%s' % (
        record['integration']))
    print('PROFILE=%s' % (
        record['profile']))
    print('PROFILE_RESOLVED=%s' % yes_no(
        record['profile_resolved']))
    print('POISSON_RATIO=%s' % format_float(
        record['poissonRatio']))
    print('TEMPERATURE_VAR=%s' % (
        record['temperatureVar']))
    print('MATERIAL=%s' % (
        record['material']))
    print('MATERIAL_RESOLVED=%s' % yes_no(
        record['material_resolved']))
    print('TABLE_ROW_COUNT=%d' % (
        len(record['table'])))
    print('OUTPUT_PTS_ROW_COUNT=%d' % (
        len(record['outputPts'])))
    print('CENTROID=%s' % format_numeric_row(
        record['centroid']))
    print('SHEAR_CENTER=%s' % format_numeric_row(
        record['shearCenter']))
    print('SECTION_TYPE_SPECIFIC_RECORD_END')

    record['signature'] = (
        'BeamSection',
        record['integration'],
        record['profile'],
        record['poissonRatio'],
        record['temperatureVar'],
        record['material'],
        record['table'],
        record['outputPts'],
        record['centroid'],
        record['shearCenter'],
    )

    return record


def read_general_stiffness_section(
        model_label,
        model_name,
        section_name,
        section_object):

    set_context(
        'READ_GENERAL_STIFFNESS_SECTION_MEMBERS',
        'GeneralStiffnessSection',
        model_name,
        'NONE',
        'NONE',
        section_name,
        'NONE',
        -1)

    stiffness_matrix = normalize_numeric_sequence(
        section_object.stiffnessMatrix)
    thermal_stresses = normalize_numeric_sequence(
        section_object.thermalStresses)
    scaling_data = normalize_numeric_table(
        model_name,
        'NONE',
        'GeneralStiffnessScalingData:%s' %
        section_name,
        section_object.scalingData)

    if stiffness_matrix is None:
        raise AuditContractError(
            'GENERAL_STIFFNESS_MATRIX_CONTRACT_FAILED')

    if thermal_stresses is None:
        raise AuditContractError(
            'GENERAL_THERMAL_STRESSES_CONTRACT_FAILED')

    if scaling_data is None:
        raise AuditContractError(
            'GENERAL_SCALING_DATA_CONTRACT_FAILED')

    reference_temperature = (
        section_object.referenceTemperature)

    if reference_temperature is not None:
        reference_temperature = float(
            reference_temperature)

    record = {
        'runtime_type':
            type_qualified_name(section_object),
        'name': str(section_object.name),
        'stiffnessMatrix':
            stiffness_matrix,
        'referenceTemperature':
            reference_temperature,
        'applyThermalStress':
            str(section_object.applyThermalStress),
        'temperatureDependency':
            str(section_object.temperatureDependency),
        'dependencies':
            int(section_object.dependencies),
        'poissonDefinition':
            str(section_object.poissonDefinition),
        'poisson':
            float(section_object.poisson),
        'useDensity':
            str(section_object.useDensity),
        'density':
            float(section_object.density),
        'thermalStresses':
            thermal_stresses,
        'scalingData':
            scaling_data,
    }

    print('SECTION_TYPE_SPECIFIC_RECORD_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SECTION_NAME=%s' % section_name)
    print('SECTION_TYPE=GeneralStiffnessSection')
    print('RUNTIME_TYPE=%s' % (
        record['runtime_type']))
    print('STIFFNESS_MATRIX_COUNT=%d' % (
        len(record['stiffnessMatrix'])))
    print('STIFFNESS_MATRIX=%s' % (
        format_numeric_row(
            record['stiffnessMatrix'])))
    print('REFERENCE_TEMPERATURE=%s' % (
        format_float(
            record['referenceTemperature'])))
    print('APPLY_THERMAL_STRESS=%s' % (
        record['applyThermalStress']))
    print('TEMPERATURE_DEPENDENCY=%s' % (
        record['temperatureDependency']))
    print('DEPENDENCIES=%d' % (
        record['dependencies']))
    print('POISSON_DEFINITION=%s' % (
        record['poissonDefinition']))
    print('POISSON=%s' % format_float(
        record['poisson']))
    print('USE_DENSITY=%s' % (
        record['useDensity']))
    print('DENSITY=%s' % format_float(
        record['density']))
    print('THERMAL_STRESSES_COUNT=%d' % (
        len(record['thermalStresses'])))
    print('THERMAL_STRESSES=%s' % (
        format_numeric_row(
            record['thermalStresses'])))
    print('SCALING_DATA_ROW_COUNT=%d' % (
        len(record['scalingData'])))
    print('SCALING_DATA_COLUMN_COUNT=%d' % (
        table_column_count(
            record['scalingData'])))
    print('SECTION_TYPE_SPECIFIC_RECORD_END')

    record['signature'] = (
        'GeneralStiffnessSection',
        record['stiffnessMatrix'],
        record['referenceTemperature'],
        record['applyThermalStress'],
        record['temperatureDependency'],
        record['dependencies'],
        record['poissonDefinition'],
        record['poisson'],
        record['useDensity'],
        record['density'],
        record['thermalStresses'],
        record['scalingData'],
    )

    return record


def section_assignment_reference_counts(model):
    counts = {}

    for part_name in sorted_keys(
            model.parts):
        part = model.parts[part_name]
        assignment_index = 0

        while assignment_index < len(
                part.sectionAssignments):

            assignment = part.sectionAssignments[
                assignment_index]
            section_name = str(
                assignment.sectionName)

            counts[section_name] = (
                counts.get(
                    section_name, 0) + 1)

            assignment_index += 1

    return counts


def read_section_contract(
        model_label,
        model_name,
        section_name):

    model = mdb.models[model_name]
    section_object = model.sections[
        section_name]
    section_type = type_name(
        section_object)

    if section_type == (
            'HomogeneousSolidSection'):
        return read_homogeneous_solid_section(
            model_label,
            model_name,
            section_name,
            section_object)

    if section_type == (
            'HomogeneousShellSection'):
        return read_homogeneous_shell_section(
            model_label,
            model_name,
            section_name,
            section_object)

    if section_type == 'BeamSection':
        return read_beam_section(
            model_label,
            model_name,
            section_name,
            section_object,
            model)

    if section_type == (
            'GeneralStiffnessSection'):
        return read_general_stiffness_section(
            model_label,
            model_name,
            section_name,
            section_object)

    raise AuditContractError(
        'UNSUPPORTED_SECTION_RUNTIME_TYPE')


def audit_section_contracts():
    print('SECTION_TYPE_SPECIFIC_CONTRACT_AUDIT_BEGIN')

    records = {}
    material_reference_counts = {}

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        model_records = {}
        assignment_counts = (
            section_assignment_reference_counts(
                model))

        for section_name in sorted_keys(
                model.sections):
            record = read_section_contract(
                model_label,
                model_name,
                section_name)

            record['assignment_reference_count'] = (
                assignment_counts.get(
                    section_name, 0))
            model_records[section_name] = record

            if 'material' in record:
                material_name = record['material']

                if material_name:
                    material_reference_counts[
                        (model_label, material_name)] = (
                            material_reference_counts.get(
                                (
                                    model_label,
                                    material_name,
                                ),
                                0) + 1)

            print('SECTION_ASSIGNMENT_REFERENCE_COUNT='
                  '%s|%s|%d' %
                  (
                      model_label,
                      section_name,
                      record[
                          'assignment_reference_count'],
                  ))

        records[model_label] = model_records

    native_section_names_match = (
        tuple(sorted(
            records['T120_NATIVE'].keys())) ==
        tuple(sorted(
            records['T360_NATIVE'].keys())))

    analysis_section_names_match = (
        tuple(sorted(
            records['T120_ANALYSIS'].keys())) ==
        tuple(sorted(
            records['T360_ANALYSIS'].keys())))

    native_section_exact_match = (
        native_section_names_match)
    analysis_section_exact_match = (
        analysis_section_names_match)
    analysis_section_tolerance_match = (
        analysis_section_names_match)

    if native_section_names_match:
        for section_name in sorted(
                records['T120_NATIVE'].keys()):

            result = print_section_pair_comparison(
                section_name,
                'T120_NATIVE_VS_T360_NATIVE',
                records['T120_NATIVE'][
                    section_name],
                records['T360_NATIVE'][
                    section_name])

            if not result['exact_match']:
                native_section_exact_match = False

    if analysis_section_names_match:
        for section_name in sorted(
                records['T120_ANALYSIS'].keys()):

            result = print_section_pair_comparison(
                section_name,
                'T120_ANALYSIS_VS_T360_ANALYSIS',
                records['T120_ANALYSIS'][
                    section_name],
                records['T360_ANALYSIS'][
                    section_name])

            if not result['exact_match']:
                analysis_section_exact_match = False

            if not result['tolerance_match']:
                analysis_section_tolerance_match = False

    all_section_materials_resolved = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]

        for section_name in records[model_label]:
            record = records[
                model_label][section_name]

            if 'material' in record:
                material_name = record['material']

                if (
                        material_name and
                        material_name not in
                        model.materials.keys()):
                    all_section_materials_resolved = False

    repository_only_reference_count = (
        material_reference_counts.get(
            (
                'T120_NATIVE',
                REPOSITORY_ONLY_MATERIAL_NAME,
            ),
            0))

    repository_only_unreferenced = (
        repository_only_reference_count == 0)

    print('MATERIAL_REFERENCE_COUNTS_BEGIN')

    for key in sorted(
            material_reference_counts.keys()):
        print('MATERIAL_REFERENCE_COUNT='
              '%s|%s|%d' %
              (
                  key[0],
                  key[1],
                  material_reference_counts[key],
              ))

    print('MATERIAL_REFERENCE_COUNTS_END')
    print('UC141_COPY_SECTION_REFERENCE_COUNT=%d' % (
        repository_only_reference_count))
    print('UC141_COPY_UNREFERENCED_BY_ALL_SECTIONS=%s' % yes_no(
        repository_only_unreferenced))
    print('UC141_COPY_CLASSIFICATION='
          'UNREFERENCED_REPOSITORY_MATERIAL'
          if repository_only_unreferenced
          else 'SECTION_REFERENCED_MATERIAL')

    required_contract = (
        native_section_names_match and
        analysis_section_names_match and
        native_section_exact_match and
        analysis_section_tolerance_match and
        all_section_materials_resolved and
        repository_only_unreferenced)

    print('NATIVE_SECTION_NAMES_MATCH=%s' % yes_no(
        native_section_names_match))
    print('ANALYSIS_SECTION_NAMES_MATCH=%s' % yes_no(
        analysis_section_names_match))
    print('NATIVE_SECTION_EXACT_MATCH=%s' % yes_no(
        native_section_exact_match))
    print('ANALYSIS_SECTION_EXACT_MATCH=%s' % yes_no(
        analysis_section_exact_match))
    print('ANALYSIS_SECTION_SERIALIZATION_'
          'TOLERANCE_MATCH=%s' % yes_no(
              analysis_section_tolerance_match))
    print('ALL_SECTION_MATERIAL_LINKS_RESOLVED=%s' % yes_no(
        all_section_materials_resolved))
    print('SECTION_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('SECTION_TYPE_SPECIFIC_CONTRACT_AUDIT_END')

    return {
        'records': records,
        'material_reference_counts':
            material_reference_counts,
        'repository_only_unreferenced':
            repository_only_unreferenced,
        'native_section_exact_match':
            native_section_exact_match,
        'analysis_section_exact_match':
            analysis_section_exact_match,
        'analysis_section_tolerance_match':
            analysis_section_tolerance_match,
        'required_contract':
            required_contract,
    }




def expected_section_type_map(model_label):
    result = {}

    for section_name, section_type in (
            EXPECTED_SECTION_RUNTIME_TYPES[
                model_label]):
        result[section_name] = section_type

    return result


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
        'cells=%d;faces=%d;edges=%d;vertices=%d;'
        'nodes=%d;elements=%d' %
        (
            counts['cells'],
            counts['faces'],
            counts['edges'],
            counts['vertices'],
            counts['nodes'],
            counts['elements'],
        ))


def region_tuple_contract(region):
    is_tuple = isinstance(region, tuple)
    tuple_length = len(region) if is_tuple else -1
    type_names = ()

    if is_tuple:
        type_names = tuple([
            type(item).__name__
            for item in region
        ])

    contract_valid = (
        is_tuple and
        tuple_length == 5 and
        type_names == (
            'str',
            'str',
            'int',
            'int',
            'int',
        ))

    if contract_valid:
        return {
            'contract_valid': True,
            'set_name': region[0],
            'owner_name': region[1],
            'flags': (
                int(region[2]),
                int(region[3]),
                int(region[4]),
            ),
            'type_names': type_names,
            'tuple_length': tuple_length,
        }

    return {
        'contract_valid': False,
        'set_name': None,
        'owner_name': None,
        'flags': None,
        'type_names': type_names,
        'tuple_length': tuple_length,
    }


def audit_repository_inventory():
    set_context(
        'AUDIT_REPOSITORY_INVENTORY',
        'Repository',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('REPOSITORY_INVENTORY_AUDIT_BEGIN')

    all_material_names_match = True
    all_material_types_match = True
    all_material_name_members_match = True
    all_section_names_match = True
    all_section_types_match = True
    all_section_name_members_match = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        material_names = sorted_keys(
            model.materials)
        section_names = sorted_keys(
            model.sections)
        expected_material_names = tuple(sorted(
            EXPECTED_MATERIAL_NAMES[
                model_label]))
        expected_section_names = tuple(sorted(
            EXPECTED_SECTION_NAMES[
                model_label]))
        expected_type_map = (
            expected_section_type_map(
                model_label))

        material_names_match = (
            material_names ==
            expected_material_names)
        section_names_match = (
            section_names ==
            expected_section_names)

        print('MODEL_REPOSITORY_INVENTORY_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('MATERIAL_COUNT=%d' % (
            len(material_names)))
        print('MATERIAL_NAMES=%s' % (
            sequence_text(material_names)))
        print('EXPECTED_MATERIAL_NAMES=%s' % (
            sequence_text(
                expected_material_names)))
        print('MATERIAL_NAMES_MATCH=%s' % yes_no(
            material_names_match))
        print('SECTION_COUNT=%d' % (
            len(section_names)))
        print('SECTION_NAMES=%s' % (
            sequence_text(section_names)))
        print('EXPECTED_SECTION_NAMES=%s' % (
            sequence_text(
                expected_section_names)))
        print('SECTION_NAMES_MATCH=%s' % yes_no(
            section_names_match))

        if not material_names_match:
            all_material_names_match = False

        if not section_names_match:
            all_section_names_match = False

        for material_name in material_names:
            material_object = model.materials[
                material_name]
            runtime_type = type_name(
                material_object)
            runtime_type_match = (
                runtime_type == 'Material')
            name_member_match = (
                str(material_object.name) ==
                material_name)

            print('MATERIAL_REPOSITORY_RECORD='
                  '%s|%s|TYPE=%s|TYPE_MATCH=%s|'
                  'NAME_MEMBER_MATCH=%s' %
                  (
                      model_label,
                      material_name,
                      runtime_type,
                      yes_no(runtime_type_match),
                      yes_no(name_member_match),
                  ))

            if not runtime_type_match:
                all_material_types_match = False

            if not name_member_match:
                all_material_name_members_match = False

        for section_name in section_names:
            section_object = model.sections[
                section_name]
            runtime_type = type_name(
                section_object)
            expected_type = expected_type_map.get(
                section_name, 'NOT_EXPECTED')
            runtime_type_match = (
                runtime_type ==
                expected_type)
            name_member_match = (
                str(section_object.name) ==
                section_name)

            print('SECTION_REPOSITORY_RECORD='
                  '%s|%s|TYPE=%s|EXPECTED_TYPE=%s|'
                  'TYPE_MATCH=%s|NAME_MEMBER_MATCH=%s' %
                  (
                      model_label,
                      section_name,
                      runtime_type,
                      expected_type,
                      yes_no(runtime_type_match),
                      yes_no(name_member_match),
                  ))

            if not runtime_type_match:
                all_section_types_match = False

            if not name_member_match:
                all_section_name_members_match = False

        print('MODEL_REPOSITORY_INVENTORY_END')

    required_contract = (
        all_material_names_match and
        all_material_types_match and
        all_material_name_members_match and
        all_section_names_match and
        all_section_types_match and
        all_section_name_members_match)

    print('ALL_MATERIAL_REPOSITORY_NAMES_MATCH=%s' % yes_no(
        all_material_names_match))
    print('ALL_MATERIAL_RUNTIME_TYPES_MATCH=%s' % yes_no(
        all_material_types_match))
    print('ALL_MATERIAL_NAME_MEMBERS_MATCH=%s' % yes_no(
        all_material_name_members_match))
    print('ALL_SECTION_REPOSITORY_NAMES_MATCH=%s' % yes_no(
        all_section_names_match))
    print('ALL_SECTION_RUNTIME_TYPES_MATCH=%s' % yes_no(
        all_section_types_match))
    print('ALL_SECTION_NAME_MEMBERS_MATCH=%s' % yes_no(
        all_section_name_members_match))
    print('REPOSITORY_INVENTORY_CONTRACT=%s' % yes_no(
        required_contract))
    print('REPOSITORY_INVENTORY_AUDIT_END')

    return {
        'required_contract': required_contract,
    }


def audit_section_assignment_closure():
    set_context(
        'AUDIT_SECTION_ASSIGNMENT_CLOSURE',
        'SectionAssignment',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('SECTION_ASSIGNMENT_CLOSURE_AUDIT_BEGIN')

    global_assignment_count = 0
    model_counts_match = True
    all_sections_resolved = True
    all_regions_valid = True
    all_sets_resolved = True
    all_direct_members_read = True

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        model_assignment_count = 0

        print('MODEL_SECTION_ASSIGNMENT_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        for part_name in sorted_keys(
                model.parts):
            part = model.parts[part_name]
            assignments = part.sectionAssignments

            if len(assignments) == 0:
                continue

            print('PART_SECTION_ASSIGNMENT_CLOSURE_BEGIN')
            print('PART_NAME=%s' % part_name)
            print('PART_SECTION_ASSIGNMENT_COUNT=%d' % (
                len(assignments)))

            assignment_index = 0

            while assignment_index < len(
                    assignments):
                assignment = assignments[
                    assignment_index]

                set_context(
                    'READ_SECTION_ASSIGNMENT_CLOSURE',
                    'SectionAssignment',
                    model_name,
                    'NONE',
                    'NONE',
                    str(assignment.sectionName),
                    part_name,
                    assignment_index)

                section_name = str(
                    assignment.sectionName)
                suppressed = str(
                    assignment.suppressed)
                offset = float(
                    assignment.offset)
                offset_type = str(
                    assignment.offsetType)
                offset_field = str(
                    assignment.offsetField)
                thickness_assignment = str(
                    assignment.thicknessAssignment)
                region = assignment.region
                region_record = (
                    region_tuple_contract(region))
                section_resolved = (
                    section_name in
                    model.sections.keys())

                set_resolved = False
                set_repository = (
                    'NOT_RESOLVED')
                counts = None

                if region_record[
                        'contract_valid']:
                    set_name = region_record[
                        'set_name']

                    if set_name in (
                            part.allSets.keys()):
                        set_resolved = True
                        set_repository = (
                            'PART_ALLSETS')
                        counts = set_entity_counts(
                            part.allSets[
                                set_name])
                    elif set_name in (
                            part.allInternalSets.keys()):
                        set_resolved = True
                        set_repository = (
                            'PART_ALLINTERNALSETS')
                        counts = set_entity_counts(
                            part.allInternalSets[
                                set_name])

                print('SECTION_ASSIGNMENT_CLOSURE_RECORD_BEGIN')
                print('MODEL_LABEL=%s' % model_label)
                print('MODEL_NAME=%s' % model_name)
                print('PART_NAME=%s' % part_name)
                print('SECTION_ASSIGNMENT_INDEX=%d' % (
                    assignment_index))
                print('SECTION_NAME=%s' % (
                    section_name))
                print('SECTION_REPOSITORY_RESOLVED=%s' % yes_no(
                    section_resolved))
                print('SUPPRESSED=%s' % suppressed)
                print('OFFSET=%s' % format_float(
                    offset))
                print('OFFSET_TYPE=%s' % offset_type)
                print('OFFSET_FIELD=%s' % offset_field)
                print('THICKNESS_ASSIGNMENT=%s' % (
                    thickness_assignment))
                print('REGION_RUNTIME_TYPE=%s' % (
                    type_qualified_name(region)))
                print('REGION_TUPLE_LENGTH=%d' % (
                    region_record[
                        'tuple_length']))
                print('REGION_ITEM_TYPES=%s' % (
                    sequence_text(
                        region_record[
                            'type_names'])))
                print('REGION_RS001_CONTRACT=%s' % yes_no(
                    region_record[
                        'contract_valid']))

                if region_record[
                        'contract_valid']:
                    print('REGION_SET_NAME=%s' % (
                        region_record[
                            'set_name']))
                    print('REGION_OWNER_NAME=%s' % (
                        region_record[
                            'owner_name']))
                    print('REGION_FLAGS=%d;%d;%d' % (
                        region_record['flags'][0],
                        region_record['flags'][1],
                        region_record['flags'][2]))
                else:
                    print('REGION_SET_NAME=NOT_AVAILABLE')
                    print('REGION_OWNER_NAME=NOT_AVAILABLE')
                    print('REGION_FLAGS=NOT_AVAILABLE')

                print('REGION_SET_RESOLVED=%s' % yes_no(
                    set_resolved))
                print('REGION_SET_REPOSITORY=%s' % (
                    set_repository))

                if counts is None:
                    print('REGION_SET_ENTITY_COUNTS=NOT_AVAILABLE')
                else:
                    print('REGION_SET_ENTITY_COUNTS=%s' % (
                        format_entity_counts(
                            counts)))

                print('SECTION_ASSIGNMENT_CLOSURE_RECORD_END')

                if not section_resolved:
                    all_sections_resolved = False

                if not region_record[
                        'contract_valid']:
                    all_regions_valid = False

                if (
                        region_record[
                            'contract_valid'] and
                        not set_resolved):
                    all_sets_resolved = False

                assignment_index += 1
                model_assignment_count += 1
                global_assignment_count += 1

            print('PART_SECTION_ASSIGNMENT_CLOSURE_END')

        expected_model_count = (
            EXPECTED_MODEL_SECTION_ASSIGNMENT_COUNTS[
                model_label])
        count_match = (
            model_assignment_count ==
            expected_model_count)

        print('MODEL_SECTION_ASSIGNMENT_COUNT=%d' % (
            model_assignment_count))
        print('EXPECTED_MODEL_SECTION_ASSIGNMENT_COUNT=%d' % (
            expected_model_count))
        print('MODEL_SECTION_ASSIGNMENT_COUNT_MATCH=%s' % yes_no(
            count_match))
        print('MODEL_SECTION_ASSIGNMENT_CLOSURE_END')

        if not count_match:
            model_counts_match = False

    global_count_match = (
        global_assignment_count ==
        EXPECTED_GLOBAL_SECTION_ASSIGNMENT_COUNT)

    required_contract = (
        model_counts_match and
        global_count_match and
        all_sections_resolved and
        all_regions_valid and
        all_sets_resolved and
        all_direct_members_read)

    print('GLOBAL_SECTION_ASSIGNMENT_COUNT=%d' % (
        global_assignment_count))
    print('EXPECTED_GLOBAL_SECTION_ASSIGNMENT_COUNT=%d' % (
        EXPECTED_GLOBAL_SECTION_ASSIGNMENT_COUNT))
    print('GLOBAL_SECTION_ASSIGNMENT_COUNT_MATCH=%s' % yes_no(
        global_count_match))
    print('MODEL_SECTION_ASSIGNMENT_COUNTS_MATCH=%s' % yes_no(
        model_counts_match))
    print('ALL_SECTION_ASSIGNMENT_DIRECT_MEMBERS_READ=%s' % yes_no(
        all_direct_members_read))
    print('ALL_ASSIGNED_SECTIONS_RESOLVED=%s' % yes_no(
        all_sections_resolved))
    print('ALL_SECTION_ASSIGNMENT_REGIONS_RS001=%s' % yes_no(
        all_regions_valid))
    print('ALL_SECTION_ASSIGNMENT_REGION_SETS_RESOLVED=%s' % yes_no(
        all_sets_resolved))
    print('SECTION_ASSIGNMENT_CLOSURE_CONTRACT=%s' % yes_no(
        required_contract))
    print('SECTION_ASSIGNMENT_CLOSURE_AUDIT_END')

    return {
        'required_contract': required_contract,
        'global_assignment_count':
            global_assignment_count,
    }


def duplicate_row_count(table_value):
    count = 0
    row_index = 0

    while row_index < len(table_value):
        earlier_index = 0

        while earlier_index < row_index:
            if table_value[row_index] == (
                    table_value[
                        earlier_index]):
                count += 1
                break

            earlier_index += 1

        row_index += 1

    return count


def table_uniform_width(table_value):
    if not table_value:
        return True

    expected_width = len(table_value[0])
    row_index = 0

    while row_index < len(table_value):
        if len(table_value[row_index]) != (
                expected_width):
            return False

        row_index += 1

    return True


def audit_table_integrity(
        material_result,
        section_result):

    set_context(
        'AUDIT_TABLE_INTEGRITY',
        'NumericTable',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('TABLE_INTEGRITY_AUDIT_BEGIN')

    all_material_tables_uniform = True
    all_section_tables_uniform = True
    all_expected_sequence_lengths = True
    total_material_table_count = 0
    total_section_table_count = 0
    total_duplicate_row_count = 0

    material_records = material_result[
        'records']

    for model_label in sorted(
            material_records.keys()):
        for material_name in sorted(
                material_records[
                    model_label].keys()):

            material_record = (
                material_records[
                    model_label][
                        material_name])

            for behavior_name in (
                    material_record[
                        'behavior_names']):

                table_value = (
                    material_record[
                        'behaviors'][
                            behavior_name][
                                'table'])
                uniform = table_uniform_width(
                    table_value)
                duplicates = duplicate_row_count(
                    table_value)
                total_material_table_count += 1
                total_duplicate_row_count += (
                    duplicates)

                print('MATERIAL_TABLE_INTEGRITY='
                      '%s|%s|%s|ROWS=%d|COLS=%d|'
                      'UNIFORM_WIDTH=%s|DUPLICATE_ROWS=%d' %
                      (
                          model_label,
                          material_name,
                          behavior_name,
                          len(table_value),
                          table_column_count(
                              table_value),
                          yes_no(uniform),
                          duplicates,
                      ))

                if not uniform:
                    all_material_tables_uniform = False

    section_records = section_result[
        'records']

    for model_label in sorted(
            section_records.keys()):
        for section_name in sorted(
                section_records[
                    model_label].keys()):

            record = section_records[
                model_label][
                    section_name]
            section_type = record[
                'signature'][0]

            if section_type == 'BeamSection':
                table_value = record['table']
                output_pts = record[
                    'outputPts']
                table_uniform = table_uniform_width(
                    table_value)
                output_uniform = table_uniform_width(
                    output_pts)
                total_section_table_count += 2

                print('SECTION_TABLE_INTEGRITY='
                      '%s|%s|BEAM_TABLE|ROWS=%d|COLS=%d|'
                      'UNIFORM_WIDTH=%s|DUPLICATE_ROWS=%d' %
                      (
                          model_label,
                          section_name,
                          len(table_value),
                          table_column_count(
                              table_value),
                          yes_no(table_uniform),
                          duplicate_row_count(
                              table_value),
                      ))
                print('SECTION_TABLE_INTEGRITY='
                      '%s|%s|BEAM_OUTPUT_PTS|ROWS=%d|COLS=%d|'
                      'UNIFORM_WIDTH=%s|DUPLICATE_ROWS=%d' %
                      (
                          model_label,
                          section_name,
                          len(output_pts),
                          table_column_count(
                              output_pts),
                          yes_no(output_uniform),
                          duplicate_row_count(
                              output_pts),
                      ))

                if (
                        not table_uniform or
                        not output_uniform):
                    all_section_tables_uniform = False

                if (
                        len(record['centroid']) != 2 or
                        len(record['shearCenter']) != 2):
                    all_expected_sequence_lengths = False

            elif section_type == (
                    'GeneralStiffnessSection'):

                scaling_data = record[
                    'scalingData']
                scaling_uniform = (
                    table_uniform_width(
                        scaling_data))
                total_section_table_count += 1

                print('SECTION_TABLE_INTEGRITY='
                      '%s|%s|SCALING_DATA|ROWS=%d|COLS=%d|'
                      'UNIFORM_WIDTH=%s|DUPLICATE_ROWS=%d' %
                      (
                          model_label,
                          section_name,
                          len(scaling_data),
                          table_column_count(
                              scaling_data),
                          yes_no(scaling_uniform),
                          duplicate_row_count(
                              scaling_data),
                      ))
                print('SECTION_SEQUENCE_INTEGRITY='
                      '%s|%s|STIFFNESS_MATRIX_COUNT=%d|'
                      'EXPECTED_COUNT=21|MATCH=%s' %
                      (
                          model_label,
                          section_name,
                          len(record[
                              'stiffnessMatrix']),
                          yes_no(
                              len(record[
                                  'stiffnessMatrix']) ==
                              21),
                      ))

                if not scaling_uniform:
                    all_section_tables_uniform = False

                if len(record[
                        'stiffnessMatrix']) != 21:
                    all_expected_sequence_lengths = False

    required_contract = (
        all_material_tables_uniform and
        all_section_tables_uniform and
        all_expected_sequence_lengths)

    print('MATERIAL_NUMERIC_TABLE_COUNT=%d' % (
        total_material_table_count))
    print('SECTION_NUMERIC_TABLE_COUNT=%d' % (
        total_section_table_count))
    print('TOTAL_RECORDED_DUPLICATE_ROW_COUNT=%d' % (
        total_duplicate_row_count))
    print('DUPLICATE_ROWS_ARE_RECORDED_NOT_AUTOMATIC_FAILURE=YES')
    print('TABLE_ROW_ORDER_PRESERVED_IN_ORDERED_SIGNATURES=YES')
    print('ALL_MATERIAL_TABLE_WIDTHS_UNIFORM=%s' % yes_no(
        all_material_tables_uniform))
    print('ALL_SECTION_TABLE_WIDTHS_UNIFORM=%s' % yes_no(
        all_section_tables_uniform))
    print('ALL_EXPECTED_SEQUENCE_LENGTHS_MATCH=%s' % yes_no(
        all_expected_sequence_lengths))
    print('TABLE_INTEGRITY_CONTRACT=%s' % yes_no(
        required_contract))
    print('TABLE_INTEGRITY_AUDIT_END')

    return {
        'required_contract': required_contract,
    }


def audit_native_analysis_mapping(
        section_result):

    set_context(
        'AUDIT_NATIVE_ANALYSIS_SECTION_MAPPING',
        'SectionMapping',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('NATIVE_ANALYSIS_SECTION_MAPPING_AUDIT_BEGIN')
    print('MAPPING_SCOPE='
          'REPOSITORY_TYPE_MATERIAL_AND_SECTION_MEMBER_RELATION')
    print('PHYSICAL_REGION_IDENTITY_INFERRED=NO')

    records = section_result['records']
    all_mapping_records_valid = True
    covered_analysis_sections = set()
    classified_native_sections = set()

    for (
            mapping_label,
            native_section_name,
            analysis_section_names,
            classification) in (
                NATIVE_ANALYSIS_SECTION_MAPPING):

        print('NATIVE_ANALYSIS_SECTION_MAPPING_RECORD_BEGIN')
        print('MAPPING_LABEL=%s' % mapping_label)
        print('NATIVE_SECTION_NAME=%s' % (
            native_section_name))
        print('ANALYSIS_SECTION_NAMES=%s' % (
            sequence_text(
                analysis_section_names)))
        print('CLASSIFICATION=%s' % (
            classification))

        record_valid = True

        if native_section_name != 'NONE':
            classified_native_sections.add(
                native_section_name)

            for native_label in (
                    'T120_NATIVE',
                    'T360_NATIVE'):
                if native_section_name not in (
                        records[
                            native_label].keys()):
                    record_valid = False

        for analysis_section_name in (
                analysis_section_names):
            covered_analysis_sections.add(
                analysis_section_name)

            for analysis_label in (
                    'T120_ANALYSIS',
                    'T360_ANALYSIS'):
                if analysis_section_name not in (
                        records[
                            analysis_label].keys()):
                    record_valid = False

        if (
                native_section_name != 'NONE' and
                analysis_section_names):

            native_record = records[
                'T120_NATIVE'][
                    native_section_name]

            for analysis_section_name in (
                    analysis_section_names):
                analysis_record = records[
                    'T120_ANALYSIS'][
                        analysis_section_name]

                if not section_records_equivalent(
                        native_record,
                        analysis_record):
                    record_valid = False

        if (
                classification ==
                'NATIVE_UNASSIGNED_REPOSITORY_SECTION' and
                native_section_name != 'NONE'):

            native_reference_count = (
                records['T120_NATIVE'][
                    native_section_name][
                        'assignment_reference_count'])

            if native_reference_count != 0:
                record_valid = False

            print('NATIVE_SECTION_ASSIGNMENT_REFERENCE_COUNT=%d' % (
                native_reference_count))

        if (
                classification ==
                'ANALYSIS_ONLY_GENERAL_STIFFNESS_SECTION'):

            for analysis_section_name in (
                    analysis_section_names):
                if records['T120_ANALYSIS'][
                        analysis_section_name][
                            'signature'][0] != (
                                'GeneralStiffnessSection'):
                    record_valid = False

        print('MAPPING_RECORD_VALID=%s' % yes_no(
            record_valid))
        print('NATIVE_ANALYSIS_SECTION_MAPPING_RECORD_END')

        if not record_valid:
            all_mapping_records_valid = False

    expected_analysis_sections = set(
        EXPECTED_SECTION_NAMES[
            'T120_ANALYSIS'])
    expected_native_sections = set(
        EXPECTED_SECTION_NAMES[
            'T120_NATIVE'])

    analysis_coverage_complete = (
        covered_analysis_sections ==
        expected_analysis_sections)
    native_classification_complete = (
        classified_native_sections ==
        expected_native_sections)

    required_contract = (
        all_mapping_records_valid and
        analysis_coverage_complete and
        native_classification_complete)

    print('COVERED_ANALYSIS_SECTION_NAMES=%s' % (
        sequence_text(
            tuple(sorted(
                covered_analysis_sections)))))
    print('EXPECTED_ANALYSIS_SECTION_NAMES=%s' % (
        sequence_text(
            tuple(sorted(
                expected_analysis_sections)))))
    print('ANALYSIS_SECTION_MAPPING_COVERAGE_COMPLETE=%s' % yes_no(
        analysis_coverage_complete))
    print('CLASSIFIED_NATIVE_SECTION_NAMES=%s' % (
        sequence_text(
            tuple(sorted(
                classified_native_sections)))))
    print('EXPECTED_NATIVE_SECTION_NAMES=%s' % (
        sequence_text(
            tuple(sorted(
                expected_native_sections)))))
    print('NATIVE_SECTION_CLASSIFICATION_COMPLETE=%s' % yes_no(
        native_classification_complete))
    print('NATIVE_ANALYSIS_SECTION_MAPPING_CONTRACT=%s' % yes_no(
        required_contract))
    print('NATIVE_ANALYSIS_SECTION_MAPPING_AUDIT_END')

    return {
        'required_contract': required_contract,
    }



def evaluate_module_5_contracts(
        repository_result,
        material_result,
        section_result,
        assignment_result,
        table_result,
        mapping_result):

    set_context(
        'EVALUATE_MODULE_5_CONTRACTS',
        'AuditContract',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    required_contracts_pass = (
        repository_result[
            'required_contract'] and
        material_result[
            'required_contract'] and
        section_result[
            'required_contract'] and
        assignment_result[
            'required_contract'] and
        table_result[
            'required_contract'] and
        mapping_result[
            'required_contract'])

    all_primary_questions_resolved = (
        required_contracts_pass and
        section_result[
            'repository_only_unreferenced'])

    print('MODULE_5_CONTRACT_SUMMARY_BEGIN')
    print('REPOSITORY_INVENTORY_CONTRACT=%s' % yes_no(
        repository_result[
            'required_contract']))
    print('MATERIAL_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        material_result[
            'required_contract']))
    print('SECTION_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        section_result[
            'required_contract']))
    print('SECTION_ASSIGNMENT_CLOSURE_CONTRACT=%s' % yes_no(
        assignment_result[
            'required_contract']))
    print('TABLE_INTEGRITY_CONTRACT=%s' % yes_no(
        table_result[
            'required_contract']))
    print('NATIVE_ANALYSIS_SECTION_MAPPING_CONTRACT=%s' % yes_no(
        mapping_result[
            'required_contract']))
    print('NATIVE_ANALYSIS_MATERIAL_EXACT_MATCH=%s' % yes_no(
        material_result[
            'native_analysis_exact_match']))
    print('NATIVE_ANALYSIS_MATERIAL_SERIALIZATION_'
          'TOLERANCE_MATCH=%s' % yes_no(
              material_result[
                  'native_analysis_tolerance_match']))
    print('ANALYSIS_SECTION_EXACT_MATCH=%s' % yes_no(
        section_result[
            'analysis_section_exact_match']))
    print('ANALYSIS_SECTION_SERIALIZATION_'
          'TOLERANCE_MATCH=%s' % yes_no(
              section_result[
                  'analysis_section_tolerance_match']))
    print('UC141_COPY_UNREFERENCED_BY_ALL_SECTIONS=%s' % yes_no(
        section_result[
            'repository_only_unreferenced']))
    print('MODULE_5_REQUIRED_CONTRACTS_PASS=%s' % yes_no(
        required_contracts_pass))
    print('ALL_MODULE_5_PRIMARY_QUESTIONS_RESOLVED=%s' % yes_no(
        all_primary_questions_resolved))
    print('EVIDENCE_BOUNDARY_1='
          'MATERIAL_UNITS_NOT_INFERRED_FROM_NUMERIC_VALUES')
    print('EVIDENCE_BOUNDARY_2='
          'MATERIAL_PHYSICAL_CORRECTNESS_NOT_ADJUDICATED')
    print('EVIDENCE_BOUNDARY_3='
          'UC141_COPY_CLEANUP_NOT_AUTHORIZED')
    print('EVIDENCE_BOUNDARY_4='
          'NATIVE_ANALYSIS_NUMERIC_DIFFERENCES_CLASSIFIED_'
          'ONLY_WITHIN_FIXED_SERIALIZATION_TOLERANCE')
    print('EVIDENCE_BOUNDARY_5='
          'PHYSICAL_REGION_IDENTITY_NOT_INFERRED_FROM_'
          'SECTION_MAPPING')
    print('EVIDENCE_BOUNDARY_6='
          'T360_ANALYSIS_KEYWORDBLOCK_UNINITIALIZED_'
          'BUT_DIRECT_MDB_MEMBERS_AUDITED')
    print('MODULE_5_CONTRACT_SUMMARY_END')

    return {
        'required_contracts_pass':
            required_contracts_pass,
        'all_primary_questions_resolved':
            all_primary_questions_resolved,
    }



def print_header():
    print('MODULE_5_MATERIAL_SECTION_AND_'
          'CONSTITUTIVE_CONTRACT_AUDIT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT')
    print('PREVIOUS_MODULE_STATE='
          'MODULE_1_MODULE_2_MODULE_3_MODULE_4_PASS')
    print('PREFLIGHT_STATE='
          'MODULE_5_INVENTORY_REV2_AND_TYPE_SPECIFIC_REV2_PASS')
    print('READ_ONLY_AUDIT=YES')
    print('AUDIT_SCOPE='
          'REPOSITORIES_MATERIAL_BEHAVIORS_SECTION_MEMBERS_'
          'SECTION_ASSIGNMENTS_TABLES_AND_NATIVE_ANALYSIS_MAPPING')
    print('REGION_CONTRACT=RS001_TUPLE_5')
    print('SERIALIZATION_RELATIVE_TOLERANCE=%s' % (
        format_float(
            SERIALIZATION_RELATIVE_TOLERANCE)))
    print('SERIALIZATION_ABSOLUTE_TOLERANCE=%s' % (
        format_float(
            SERIALIZATION_ABSOLUTE_TOLERANCE)))
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('MATERIAL_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_ASSIGNMENT_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')



def print_success_footer(
        decision_result,
        read_only_pass):

    print('MODULE_5_FINAL_DECISION=PASS')
    print('MODULE_5_REQUIRED_CONTRACTS_PASS=%s' % yes_no(
        decision_result[
            'required_contracts_pass']))
    print('ALL_MODULE_5_PRIMARY_QUESTIONS_RESOLVED=%s' % yes_no(
        decision_result[
            'all_primary_questions_resolved']))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('MODULE_5_COMPLETED_SUCCESSFULLY')
    print('MODULE_5_RERUN_REQUIRED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('NEXT_MODULE=NOT_FIXED_IN_CURRENT_CONTRACT')
    print('NEXT_ACTION='
          'LOCK_MODULE_5_RESULT_AND_DEFINE_NEXT_MODULE')
    print('MODULE_5_MATERIAL_SECTION_AND_'
          'CONSTITUTIVE_CONTRACT_AUDIT_END')
    print('SCRIPT_END=NORMAL')



def print_failure_context():
    print('MODULE_5_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
    print('FAILED_MATERIAL_NAME=%s' % (
        CURRENT_MATERIAL_NAME))
    print('FAILED_BEHAVIOR_NAME=%s' % (
        CURRENT_BEHAVIOR_NAME))
    print('FAILED_SECTION_NAME=%s' % (
        CURRENT_SECTION_NAME))
    print('FAILED_PART_NAME=%s' % (
        CURRENT_PART_NAME))
    print('FAILED_TABLE_ROW_INDEX=%d' % (
        CURRENT_TABLE_ROW_INDEX))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = capture_snapshot()

    try:
        validate_exact_targets()

        repository_result = (
            audit_repository_inventory())
        material_result = (
            audit_material_contracts())
        section_result = (
            audit_section_contracts())
        assignment_result = (
            audit_section_assignment_closure())
        table_result = (
            audit_table_integrity(
                material_result,
                section_result))
        mapping_result = (
            audit_native_analysis_mapping(
                section_result))

        decision_result = (
            evaluate_module_5_contracts(
                repository_result,
                material_result,
                section_result,
                assignment_result,
                table_result,
                mapping_result))

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_5_FINAL_STATUS='
                  'SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not decision_result[
                'required_contracts_pass']:

            raise AuditContractError(
                'MODULE_5_REQUIRED_CONTRACT_FAILED')

        if not decision_result[
                'all_primary_questions_resolved']:

            raise AuditContractError(
                'MODULE_5_PRIMARY_QUESTIONS_UNRESOLVED')

        print_success_footer(
            decision_result,
            read_only_pass)

    except Exception:
        print_failure_context()

        after_failure_snapshot = (
            capture_snapshot())

        read_only_pass = compare_snapshots(
            before_snapshot,
            after_failure_snapshot)

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS' if read_only_pass else 'FAIL'))
        print('MODULE_5_FINAL_STATUS=FAILED')
        print('MODULE_5_RERUN_REQUIRED='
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

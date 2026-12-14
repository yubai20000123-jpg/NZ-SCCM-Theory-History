# -*- coding: ascii -*-
from abaqus import mdb
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_5_TYPE_SPECIFIC_MEMBER_'
    'PREFLIGHT_PROBE_REV2.py')
SCRIPT_REVISION = 2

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



def evaluate_contracts(
        material_result,
        section_result):

    set_context(
        'EVALUATE_MODULE_5_TYPE_SPECIFIC_CONTRACTS',
        'AuditContract',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    required_contracts_pass = (
        material_result['required_contract'] and
        section_result['required_contract'])

    main_script_generation_authorized = (
        required_contracts_pass)

    print('MODULE_5_TYPE_SPECIFIC_CONTRACT_SUMMARY_BEGIN')
    print('MATERIAL_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        material_result['required_contract']))
    print('SECTION_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        section_result['required_contract']))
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
    print('MODULE_5_TYPE_SPECIFIC_REQUIRED_'
          'CONTRACTS_PASS=%s' % yes_no(
              required_contracts_pass))
    print('MODULE_5_MAIN_SCRIPT_GENERATION_AUTHORIZED=%s' % yes_no(
        main_script_generation_authorized))
    print('MODULE_5_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('OPEN_EVIDENCE_BOUNDARY_1='
          'UC141_COPY_BEHAVIOR_MEMBERS_NOT_AUDITED')
    print('OPEN_EVIDENCE_BOUNDARY_2='
          'UC141_COPY_CLEANUP_DECISION_NOT_AUTHORIZED')
    print('OPEN_EVIDENCE_BOUNDARY_3='
          'T360_ANALYSIS_KEYWORDBLOCK_UNINITIALIZED')
    print('OPEN_EVIDENCE_BOUNDARY_4='
          'NATIVE_ANALYSIS_NUMERIC_EXACT_MATCH_NOT_REQUIRED_'
          'WHEN_WITHIN_RECORDED_SERIALIZATION_TOLERANCE')
    print('OPEN_EVIDENCE_BOUNDARY_5='
          'ANALYSIS_GENERAL_STIFFNESS_EXACT_MATCH_NOT_REQUIRED_'
          'WHEN_WITHIN_RECORDED_SERIALIZATION_TOLERANCE')
    print('NEXT_STEP='
          'GENERATE_MODULE_5_MAIN_SCRIPT_AFTER_'
          'TYPE_SPECIFIC_PREFLIGHT_REV2_PASS')
    print('MODULE_5_TYPE_SPECIFIC_CONTRACT_SUMMARY_END')

    return {
        'required_contracts_pass':
            required_contracts_pass,
        'main_script_generation_authorized':
            main_script_generation_authorized,
    }


def print_header():
    print('MODULE_5_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT')
    print('PROBE_SCOPE='
          'DIRECT_MATERIAL_BEHAVIOR_MEMBERS_'
          'DIRECT_SECTION_MEMBERS_TABLE_SHAPES_'
          'AND_SECTION_MATERIAL_LINKS')
    print('PREVIOUS_INVENTORY_STATE='
          'MODULE_5_INVENTORY_PREFLIGHT_REV2_PASS')
    print('READ_ONLY_AUDIT=YES')
    print('REVISION_1_EXACT_CROSS_REPRESENTATION_GATE=SUPERSEDED')
    print('REVISION_2_COMPARISON_POLICY='
          'EXACT_WITHIN_MODEL_FAMILY_AND_TOLERANCE_ACROSS_'
          'SERIALIZED_REPRESENTATIONS')
    print('SERIALIZATION_RELATIVE_TOLERANCE=%s' % (
        format_float(
            SERIALIZATION_RELATIVE_TOLERANCE)))
    print('SERIALIZATION_ABSOLUTE_TOLERANCE=%s' % (
        format_float(
            SERIALIZATION_ABSOLUTE_TOLERANCE)))
    print('MATERIAL_BEHAVIOR_SCHEMA='
          'DENSITY_ELASTIC_PLASTIC_CDP_AND_CDP_SUBOPTIONS')
    print('SECTION_RUNTIME_TYPES='
          'BEAM_HOMOGENEOUS_SHELL_HOMOGENEOUS_SOLID_'
          'GENERAL_STIFFNESS')
    print('UC141_COPY_POLICY='
          'AUDIT_SECTION_LINK_BEFORE_BEHAVIOR_ACCESS')
    print('UC141_COPY_DIRECT_BEHAVIOR_ACCESS_ATTEMPTED=NO')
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
    print('MODULE_5_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_5_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_success_footer(
        decision_result,
        read_only_pass):

    print('MODULE_5_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('MODULE_5_TYPE_SPECIFIC_REQUIRED_'
          'CONTRACTS_PASS=%s' % yes_no(
              decision_result[
                  'required_contracts_pass']))
    print('MODULE_5_MAIN_SCRIPT_GENERATION_AUTHORIZED=%s' % yes_no(
        decision_result[
            'main_script_generation_authorized']))
    print('MODULE_5_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_5_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_5_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_FAILED')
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

        material_result = (
            audit_material_contracts())
        section_result = (
            audit_section_contracts())

        decision_result = evaluate_contracts(
            material_result,
            section_result)

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_5_TYPE_SPECIFIC_PREFLIGHT_'
                  'FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not decision_result[
                'required_contracts_pass']:

            raise AuditContractError(
                'MODULE_5_TYPE_SPECIFIC_REQUIRED_'
                'CONTRACT_FAILED')

        if not decision_result[
                'main_script_generation_authorized']:

            raise AuditContractError(
                'MODULE_5_MAIN_SCRIPT_GENERATION_'
                'NOT_AUTHORIZED')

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
        print('MODULE_5_TYPE_SPECIFIC_PREFLIGHT_'
              'FINAL_STATUS=FAILED')
        print('MODULE_5_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('MODULE_5_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print('SCRIPT_END='
                  'NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')


main()

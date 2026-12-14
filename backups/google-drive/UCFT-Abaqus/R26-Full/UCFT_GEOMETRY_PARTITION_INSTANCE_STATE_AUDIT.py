# -*- coding: ascii -*-
from __future__ import print_function

import os
import traceback

from abaqus import mdb


EXPECTED_CAE_PATH = r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
BBOX_ABSOLUTE_TOLERANCE_MM = 1.0e-7
EXPECTED_T120_FACE_COUNT = 702
EXPECTED_T360_FACE_COUNT = 494
EXPECTED_FACE_COUNT_DIFFERENCE = 208
EXPECTED_ZERO_ENTITY_INSTANCE_COUNT = 58

MODEL_SPECS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT'),
)

FOCUS_PART_SPECS = (
    ('T120_NATIVE', 'c-s-shell'),
    ('T120_NATIVE', 'c-s-shell-Copy'),
    ('T120_NATIVE', 'c-s-shell-Copy2'),
    ('T360_NATIVE', 'c-s-shell'),
    ('T360_NATIVE', 'c-s-shell-Copy'),
    ('T120_ANALYSIS', 'C-S-SHELL'),
    ('T360_ANALYSIS', 'C-S-SHELL'),
)

NATIVE_MODEL_LABELS = (
    'T120_NATIVE',
    'T360_NATIVE',
)

CURRENT_STAGE = 'INITIALIZATION'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_INSTANCE_NAME = 'NONE'
CURRENT_FEATURE_NAME = 'NONE'
CURRENT_FEATURE_ID = -1
CURRENT_FACE_INDEX = -1


class AuditContractError(Exception):
    pass


class RuntimeContractGateError(Exception):
    pass


class SafetyViolationError(Exception):
    pass


def set_context(stage, object_type, model_name, part_name,
                instance_name, feature_name, feature_id, face_index):
    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_PART_NAME
    global CURRENT_INSTANCE_NAME
    global CURRENT_FEATURE_NAME
    global CURRENT_FEATURE_ID
    global CURRENT_FACE_INDEX

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_PART_NAME = part_name
    CURRENT_INSTANCE_NAME = instance_name
    CURRENT_FEATURE_NAME = feature_name
    CURRENT_FEATURE_ID = feature_id
    CURRENT_FACE_INDEX = face_index


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def bool_text(value):
    if value:
        return 'TRUE'
    return 'FALSE'


def format_values(values):
    if not values:
        return 'NONE'
    return ';'.join([str(value) for value in values])


def format_key_value_pairs(pairs):
    if not pairs:
        return 'NONE'
    fields = []
    for key, value in pairs:
        fields.append('%s=%s' % (str(key), str(value)))
    return ';'.join(fields)


def canonical_path(path_name):
    return os.path.normcase(
        os.path.normpath(os.path.abspath(path_name)))


def type_descriptor(value):
    value_type = type(value)
    module_name = value_type.__module__
    type_name = value_type.__name__
    if module_name:
        qualified_name = module_name + '.' + type_name
    else:
        qualified_name = type_name
    return {
        'module': module_name,
        'name': type_name,
        'qualified': qualified_name,
    }


def model_name_by_label(model_label):
    for candidate_label, model_name in MODEL_SPECS:
        if candidate_label == model_label:
            return model_name
    raise KeyError(model_label)


def focus_part_names_by_label(model_label):
    names = []
    for candidate_label, part_name in FOCUS_PART_SPECS:
        if candidate_label == model_label:
            names.append(part_name)
    return tuple(sorted(names))


def capture_safety_snapshot():
    snapshot = {
        'model_names': tuple(sorted(mdb.models.keys())),
        'job_names': tuple(sorted(mdb.jobs.keys())),
        'mdb_path_name': mdb.pathName,
        'working_directory': os.getcwd(),
        'models': {},
    }

    for model_label, model_name in MODEL_SPECS:
        if model_name in mdb.models:
            model = mdb.models[model_name]
            assembly = model.rootAssembly
            model_snapshot = {
                'part_names': tuple(sorted(model.parts.keys())),
                'instance_names': tuple(sorted(assembly.instances.keys())),
                'assembly_feature_names':
                    tuple(sorted(assembly.features.keys())),
                'assembly_feature_ids':
                    tuple(sorted(assembly.featuresById.keys())),
                'focus_parts': {},
            }
            for part_name in focus_part_names_by_label(model_label):
                if part_name in model.parts:
                    part = model.parts[part_name]
                    model_snapshot['focus_parts'][part_name] = {
                        'feature_names':
                            tuple(sorted(part.features.keys())),
                        'feature_ids':
                            tuple(sorted(part.featuresById.keys())),
                    }
            snapshot['models'][model_label] = model_snapshot

    return snapshot


def print_safety_snapshot(prefix, snapshot):
    print('%s_MODEL_NAMES=%s' %
          (prefix, format_values(snapshot['model_names'])))
    print('%s_JOB_NAMES=%s' %
          (prefix, format_values(snapshot['job_names'])))
    print('%s_MDB_PATH_NAME=%s' %
          (prefix, snapshot['mdb_path_name']))
    print('%s_WORKING_DIRECTORY=%s' %
          (prefix, snapshot['working_directory']))

    for model_label in sorted(snapshot['models'].keys()):
        model_snapshot = snapshot['models'][model_label]
        print('%s_%s_PART_NAMES=%s' % (
            prefix,
            model_label,
            format_values(model_snapshot['part_names'])))
        print('%s_%s_INSTANCE_NAMES=%s' % (
            prefix,
            model_label,
            format_values(model_snapshot['instance_names'])))
        print('%s_%s_ASSEMBLY_FEATURE_NAMES=%s' % (
            prefix,
            model_label,
            format_values(
                model_snapshot['assembly_feature_names'])))
        print('%s_%s_ASSEMBLY_FEATURE_IDS=%s' % (
            prefix,
            model_label,
            format_values(
                model_snapshot['assembly_feature_ids'])))

        for part_name in sorted(
                model_snapshot['focus_parts'].keys()):
            part_snapshot = model_snapshot['focus_parts'][part_name]
            print('%s_%s_%s_PART_FEATURE_NAMES=%s' % (
                prefix,
                model_label,
                part_name,
                format_values(part_snapshot['feature_names'])))
            print('%s_%s_%s_PART_FEATURE_IDS=%s' % (
                prefix,
                model_label,
                part_name,
                format_values(part_snapshot['feature_ids'])))


def compare_safety_snapshots(before_snapshot, after_snapshot):
    differences = []

    global_keys = (
        'model_names',
        'job_names',
        'mdb_path_name',
        'working_directory',
    )
    for key in global_keys:
        if before_snapshot[key] != after_snapshot[key]:
            differences.append(
                ('GLOBAL', key,
                 before_snapshot[key], after_snapshot[key]))

    all_model_labels = sorted(set(before_snapshot['models'].keys()) |
                              set(after_snapshot['models'].keys()))
    for model_label in all_model_labels:
        if model_label not in before_snapshot['models']:
            differences.append(
                (model_label, 'model_snapshot',
                 'MISSING_BEFORE', 'PRESENT_AFTER'))
            continue
        if model_label not in after_snapshot['models']:
            differences.append(
                (model_label, 'model_snapshot',
                 'PRESENT_BEFORE', 'MISSING_AFTER'))
            continue

        before_model = before_snapshot['models'][model_label]
        after_model = after_snapshot['models'][model_label]
        model_keys = (
            'part_names',
            'instance_names',
            'assembly_feature_names',
            'assembly_feature_ids',
        )
        for key in model_keys:
            if before_model[key] != after_model[key]:
                differences.append(
                    (model_label, key,
                     before_model[key], after_model[key]))

        all_focus_parts = sorted(
            set(before_model['focus_parts'].keys()) |
            set(after_model['focus_parts'].keys()))
        for part_name in all_focus_parts:
            scope = model_label + '/' + part_name
            if part_name not in before_model['focus_parts']:
                differences.append(
                    (scope, 'focus_part_snapshot',
                     'MISSING_BEFORE', 'PRESENT_AFTER'))
                continue
            if part_name not in after_model['focus_parts']:
                differences.append(
                    (scope, 'focus_part_snapshot',
                     'PRESENT_BEFORE', 'MISSING_AFTER'))
                continue

            before_part = before_model['focus_parts'][part_name]
            after_part = after_model['focus_parts'][part_name]
            for key in ('feature_names', 'feature_ids'):
                if before_part[key] != after_part[key]:
                    differences.append(
                        (scope, key,
                         before_part[key], after_part[key]))

    return tuple(differences)


def print_safety_differences(differences):
    for scope, key, before_value, after_value in differences:
        print('SAFETY_DIFFERENCE_SCOPE=%s' % scope)
        print('SAFETY_DIFFERENCE_KEY=%s' % key)
        print('SAFETY_BEFORE=%s' % str(before_value))
        print('SAFETY_AFTER=%s' % str(after_value))


def print_read_only_flags():
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('FEATURE_MODIFICATION_ATTEMPTED=NO')
    print('INSTANCE_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')


def verify_expected_cae(snapshot):
    actual_path = snapshot['mdb_path_name']
    print('EXPECTED_CAE_PATH=%s' % EXPECTED_CAE_PATH)
    print('ACTUAL_CAE_PATH=%s' % actual_path)

    if not actual_path:
        print('MODULE_2_NOT_EXECUTED_CAE_PATH_EMPTY')
        return False, 'NOT_EXECUTED_CAE_PATH_EMPTY'

    expected_canonical = canonical_path(EXPECTED_CAE_PATH)
    actual_canonical = canonical_path(actual_path)
    print('EXPECTED_CAE_CANONICAL=%s' % expected_canonical)
    print('ACTUAL_CAE_CANONICAL=%s' % actual_canonical)
    print('ACTUAL_CAE_FILE_EXISTS=%s' %
          yes_no(os.path.isfile(actual_path)))

    if expected_canonical != actual_canonical:
        print('MODULE_2_NOT_EXECUTED_CAE_PATH_MISMATCH')
        return False, 'NOT_EXECUTED_CAE_PATH_MISMATCH'
    if not os.path.isfile(actual_path):
        print('MODULE_2_NOT_EXECUTED_CAE_FILE_NOT_FOUND')
        return False, 'NOT_EXECUTED_CAE_FILE_NOT_FOUND'
    return True, 'CAE_PATH_OK'


def verify_exact_targets():
    missing_models = []
    missing_parts = []

    for model_label, model_name in MODEL_SPECS:
        if model_name not in mdb.models:
            missing_models.append((model_label, model_name))

    if missing_models:
        for model_label, model_name in missing_models:
            print('MISSING_MODEL_LABEL=%s' % model_label)
            print('MISSING_MODEL_NAME=%s' % model_name)
        print('AVAILABLE_MODEL_NAMES=%s' %
              format_values(tuple(sorted(mdb.models.keys()))))
        print('MODULE_2_NOT_EXECUTED_MODEL_MISSING')
        return False, 'NOT_EXECUTED_MODEL_MISSING'

    for model_label, part_name in FOCUS_PART_SPECS:
        model_name = model_name_by_label(model_label)
        model = mdb.models[model_name]
        if part_name not in model.parts:
            missing_parts.append(
                (model_label, model_name, part_name))

    if missing_parts:
        for model_label, model_name, part_name in missing_parts:
            print('MISSING_FOCUS_PART_MODEL_LABEL=%s' % model_label)
            print('MISSING_FOCUS_PART_MODEL_NAME=%s' % model_name)
            print('MISSING_FOCUS_PART_NAME=%s' % part_name)
            print('AVAILABLE_PART_NAMES=%s' % format_values(
                tuple(sorted(mdb.models[model_name].parts.keys()))))
        print('MODULE_2_NOT_EXECUTED_FOCUS_PART_MISSING')
        return False, 'NOT_EXECUTED_FOCUS_PART_MISSING'

    return True, 'EXACT_TARGETS_OK'


def feature_records(part):
    records = []
    for repository_key in sorted(part.features.keys()):
        feature = part.features[repository_key]
        records.append({
            'repository_key': repository_key,
            'name': feature.name,
            'id': feature.id,
            'suppressed': bool(feature.isSuppressed()),
        })
    records.sort(key=lambda record: record['id'])
    return tuple(records)


def validate_feature_repository_contract(part, model_name, part_name):
    set_context(
        'VALIDATE_FEATURE_REPOSITORY_CONTRACT',
        'Part.features',
        model_name,
        part_name,
        'NONE',
        'NONE',
        -1,
        -1)

    records = feature_records(part)
    repository_keys = tuple(sorted(part.features.keys()))
    by_id_keys = tuple(sorted(part.featuresById.keys()))
    feature_ids = tuple([record['id'] for record in records])

    key_equals_name = True
    id_unique = len(set(feature_ids)) == len(feature_ids)
    by_id_key_equals_id = True
    public_members_match = True

    for record in records:
        if record['repository_key'] != record['name']:
            key_equals_name = False
        feature_by_id = part.featuresById[record['id']]
        if feature_by_id.id != record['id']:
            by_id_key_equals_id = False
        if feature_by_id.name != record['name']:
            public_members_match = False
        if bool(feature_by_id.isSuppressed()) != record['suppressed']:
            public_members_match = False

    if tuple(sorted(feature_ids)) != by_id_keys:
        by_id_key_equals_id = False

    contract_pass = (
        len(repository_keys) == len(by_id_keys) and
        key_equals_name and
        id_unique and
        by_id_key_equals_id and
        public_members_match)

    return {
        'records': records,
        'repository_keys': repository_keys,
        'by_id_keys': by_id_keys,
        'key_equals_name': key_equals_name,
        'id_unique': id_unique,
        'by_id_key_equals_id': by_id_key_equals_id,
        'public_members_match': public_members_match,
        'contract_pass': contract_pass,
    }


def face_creator_distribution(part, model_name, part_name):
    set_context(
        'AUDIT_FACE_CREATOR_DISTRIBUTION',
        'Face.featureName',
        model_name,
        part_name,
        'NONE',
        'NONE',
        -1,
        -1)

    count_map = {}
    unclassified_count = 0
    empty_count = 0

    for face in part.faces:
        set_context(
            'AUDIT_FACE_CREATOR_DISTRIBUTION',
            'Face.featureName',
            model_name,
            part_name,
            'NONE',
            'NONE',
            -1,
            face.index)
        value = face.featureName
        descriptor = type_descriptor(value)
        if (descriptor['module'] == '__builtin__' and
                descriptor['name'] == 'str'):
            if value == '':
                empty_count += 1
            else:
                if value in count_map:
                    count_map[value] += 1
                else:
                    count_map[value] = 1
        else:
            unclassified_count += 1

    pairs = []
    for creator_name in sorted(count_map.keys()):
        pairs.append((creator_name, count_map[creator_name]))

    return {
        'counts': tuple(pairs),
        'total_mapped': sum([pair[1] for pair in pairs]),
        'empty_count': empty_count,
        'unclassified_count': unclassified_count,
        'conservation_pass': (
            sum([pair[1] for pair in pairs]) +
            empty_count + unclassified_count == len(part.faces)),
    }


def get_feature_faces_conservation(part, feature_data,
                                   model_name, part_name):
    set_context(
        'AUDIT_GET_FEATURE_FACES_CONSERVATION',
        'Part.getFeatureFaces',
        model_name,
        part_name,
        'NONE',
        'NONE',
        -1,
        -1)

    current_indices = set([face.index for face in part.faces])
    union_indices = set()
    assignment_count = {}
    none_features = []
    empty_features = []
    out_of_range = set()

    for record in feature_data['records']:
        set_context(
            'CALL_GET_FEATURE_FACES',
            'Part.getFeatureFaces',
            model_name,
            part_name,
            'NONE',
            record['name'],
            record['id'],
            -1)
        returned_faces = part.getFeatureFaces(record['name'])
        if returned_faces is None:
            none_features.append(record['name'])
            continue
        if len(returned_faces) == 0:
            empty_features.append(record['name'])
            continue
        for face in returned_faces:
            face_index = face.index
            if face_index not in current_indices:
                out_of_range.add(face_index)
            union_indices.add(face_index)
            if face_index in assignment_count:
                assignment_count[face_index] += 1
            else:
                assignment_count[face_index] = 1

    duplicate_indices = []
    duplicate_memberships = 0
    for face_index in sorted(assignment_count.keys()):
        if assignment_count[face_index] > 1:
            duplicate_indices.append(face_index)
            duplicate_memberships += assignment_count[face_index] - 1

    unmapped_indices = tuple(sorted(current_indices - union_indices))
    conservation_pass = (
        union_indices == current_indices and
        len(duplicate_indices) == 0 and
        len(out_of_range) == 0)

    return {
        'union_count': len(union_indices),
        'duplicate_index_count': len(duplicate_indices),
        'duplicate_membership_count': duplicate_memberships,
        'unmapped_count': len(unmapped_indices),
        'out_of_range_count': len(out_of_range),
        'none_features': tuple(sorted(none_features)),
        'empty_features': tuple(sorted(empty_features)),
        'conservation_pass': conservation_pass,
    }


def runtime_contract_gate():
    print('MODULE_2_RUNTIME_CONTRACT_GATE_BEGIN')
    print('PREFLIGHT_CONTRACT_SOURCE=R2019X_REVISION_2_RUNTIME_RESULT')

    for model_label, part_name in FOCUS_PART_SPECS:
        model_name = model_name_by_label(model_label)
        model = mdb.models[model_name]
        part = model.parts[part_name]
        feature_data = validate_feature_repository_contract(
            part, model_name, part_name)
        creator_data = face_creator_distribution(
            part, model_name, part_name)
        feature_faces_data = get_feature_faces_conservation(
            part, feature_data, model_name, part_name)

        print('RUNTIME_CONTRACT_PART_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('PART_NAME=%s' % part_name)
        print('PART_FEATURE_REPOSITORY_CONTRACT=%s' %
              ('PASS' if feature_data['contract_pass'] else 'FAIL'))
        print('FACE_FEATURE_NAME_EMPTY_COUNT=%d' %
              creator_data['empty_count'])
        print('FACE_FEATURE_NAME_UNCLASSIFIED_COUNT=%d' %
              creator_data['unclassified_count'])
        print('FACE_CREATOR_COUNT_CONSERVATION=%s' %
              ('PASS' if creator_data['conservation_pass'] else 'FAIL'))
        print('GET_FEATURE_FACES_CONSERVATION=%s' %
              ('PASS' if feature_faces_data['conservation_pass']
               else 'FAIL'))
        print('RUNTIME_CONTRACT_PART_END')

        if not feature_data['contract_pass']:
            print('MODULE_2_RUNTIME_CONTRACT_GATE=FAILED')
            print('FAILED_CONTRACT=PART_FEATURE_REPOSITORY')
            raise RuntimeContractGateError(
                'Part Feature repository contract failed.')
        if creator_data['empty_count'] != 0:
            print('MODULE_2_RUNTIME_CONTRACT_GATE=FAILED')
            print('FAILED_CONTRACT=FACE_FEATURE_NAME_EMPTY_VALUE')
            raise RuntimeContractGateError(
                'Face.featureName returned an empty string.')
        if creator_data['unclassified_count'] != 0:
            print('MODULE_2_RUNTIME_CONTRACT_GATE=FAILED')
            print('FAILED_CONTRACT=FACE_FEATURE_NAME_RUNTIME_TYPE')
            raise RuntimeContractGateError(
                'Face.featureName runtime type changed.')
        if not creator_data['conservation_pass']:
            print('MODULE_2_RUNTIME_CONTRACT_GATE=FAILED')
            print('FAILED_CONTRACT=FACE_CREATOR_COUNT_CONSERVATION')
            raise RuntimeContractGateError(
                'Face creator count conservation failed.')
        if not feature_faces_data['conservation_pass']:
            print('MODULE_2_RUNTIME_CONTRACT_GATE=FAILED')
            print('FAILED_CONTRACT=GET_FEATURE_FACES_CONSERVATION')
            raise RuntimeContractGateError(
                'getFeatureFaces conservation failed.')

    for model_label in NATIVE_MODEL_LABELS:
        model_name = model_name_by_label(model_label)
        model = mdb.models[model_name]
        assembly = model.rootAssembly
        missing_mappings = []
        public_mismatch = []
        for instance_name in sorted(assembly.instances.keys()):
            if instance_name not in assembly.features:
                missing_mappings.append(instance_name)
                continue
            feature = assembly.features[instance_name]
            if feature.name != instance_name:
                public_mismatch.append(instance_name)
            feature_by_id = assembly.featuresById[feature.id]
            if feature_by_id.name != feature.name:
                public_mismatch.append(instance_name)
            if bool(feature_by_id.isSuppressed()) != bool(
                    feature.isSuppressed()):
                public_mismatch.append(instance_name)

        print('RUNTIME_CONTRACT_INSTANCE_MAPPING_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('INSTANCE_COUNT=%d' % len(assembly.instances))
        print('EXACT_MAPPING_MISSING_COUNT=%d' % len(missing_mappings))
        print('PUBLIC_MEMBER_MISMATCH_COUNT=%d' %
              len(set(public_mismatch)))
        print('RUNTIME_CONTRACT_INSTANCE_MAPPING_END')

        if missing_mappings:
            print('MODULE_2_RUNTIME_CONTRACT_GATE=FAILED')
            print('FAILED_CONTRACT=ASSEMBLY_INSTANCE_FEATURE_EXACT_MAPPING')
            print('MISSING_INSTANCE_NAMES=%s' %
                  format_values(tuple(sorted(missing_mappings))))
            raise RuntimeContractGateError(
                'Assembly Instance to Feature mapping failed.')
        if public_mismatch:
            print('MODULE_2_RUNTIME_CONTRACT_GATE=FAILED')
            print('FAILED_CONTRACT=ASSEMBLY_FEATURE_PUBLIC_MEMBERS')
            print('MISMATCH_INSTANCE_NAMES=%s' %
                  format_values(tuple(sorted(set(public_mismatch)))))
            raise RuntimeContractGateError(
                'Assembly Feature public members changed.')

    print('MODULE_2_RUNTIME_CONTRACT_GATE=PASS')
    print('FEATURE_PARENT_CHILD_RELATION_AUDITED=NO')
    print('PATTERN_DERIVATION_AUDITED=NO')
    print('MODULE_2_RUNTIME_CONTRACT_GATE_END')


def geometry_counts(owner):
    return {
        'cells': len(owner.cells),
        'faces': len(owner.faces),
        'edges': len(owner.edges),
        'vertices': len(owner.vertices),
    }


def mesh_counts(owner):
    return {
        'nodes': len(owner.nodes),
        'elements': len(owner.elements),
    }


def validate_bbox_dictionary(bbox_dictionary, source_name):
    low = bbox_dictionary['low']
    high = bbox_dictionary['high']
    if len(low) != 3 or len(high) != 3:
        raise AuditContractError(
            'Bounding box from %s is not three-dimensional.' %
            source_name)
    return (
        (float(low[0]), float(low[1]), float(low[2])),
        (float(high[0]), float(high[1]), float(high[2])),
    )


def merge_bbox(current_bbox, new_bbox):
    if current_bbox is None:
        return new_bbox
    return (
        (
            min(current_bbox[0][0], new_bbox[0][0]),
            min(current_bbox[0][1], new_bbox[0][1]),
            min(current_bbox[0][2], new_bbox[0][2]),
        ),
        (
            max(current_bbox[1][0], new_bbox[1][0]),
            max(current_bbox[1][1], new_bbox[1][1]),
            max(current_bbox[1][2], new_bbox[1][2]),
        ),
    )


def geometry_bbox(owner, counts):
    bbox = None
    methods = []
    if counts['cells'] > 0:
        bbox = merge_bbox(
            bbox,
            validate_bbox_dictionary(
                owner.cells.getBoundingBox(),
                'CellArray.getBoundingBox'))
        methods.append('CELL_ARRAY')
    if counts['faces'] > 0:
        bbox = merge_bbox(
            bbox,
            validate_bbox_dictionary(
                owner.faces.getBoundingBox(),
                'FaceArray.getBoundingBox'))
        methods.append('FACE_ARRAY')
    if counts['edges'] > 0:
        bbox = merge_bbox(
            bbox,
            validate_bbox_dictionary(
                owner.edges.getBoundingBox(),
                'EdgeArray.getBoundingBox'))
        methods.append('EDGE_ARRAY')
    if counts['vertices'] > 0:
        bbox = merge_bbox(
            bbox,
            validate_bbox_dictionary(
                owner.vertices.getBoundingBox(),
                'VertexArray.getBoundingBox'))
        methods.append('VERTEX_ARRAY')
    return bbox, tuple(methods)


def mesh_bbox(nodes):
    if len(nodes) == 0:
        return None
    low = [None, None, None]
    high = [None, None, None]
    for node in nodes:
        coordinates = node.coordinates
        if len(coordinates) != 3:
            raise AuditContractError(
                'MeshNode coordinates are not three-dimensional.')
        for index in range(3):
            coordinate = float(coordinates[index])
            if low[index] is None or coordinate < low[index]:
                low[index] = coordinate
            if high[index] is None or coordinate > high[index]:
                high[index] = coordinate
    return (
        (low[0], low[1], low[2]),
        (high[0], high[1], high[2]),
    )


def element_type_counts(elements):
    count_map = {}
    for element in elements:
        element_type = str(element.type)
        if element_type in count_map:
            count_map[element_type] += 1
        else:
            count_map[element_type] = 1
    pairs = []
    for element_type in sorted(count_map.keys()):
        pairs.append((element_type, count_map[element_type]))
    return tuple(pairs)


def format_counts(counts, ordered_keys):
    fields = []
    for key in ordered_keys:
        fields.append('%s=%d' % (key, counts[key]))
    return ';'.join(fields)


def format_bbox(bbox):
    if bbox is None:
        return 'NOT_APPLICABLE'
    return ('LOW=(%.12g,%.12g,%.12g);HIGH=(%.12g,%.12g,%.12g)' %
            (bbox[0][0], bbox[0][1], bbox[0][2],
             bbox[1][0], bbox[1][1], bbox[1][2]))


def bbox_equal(left_bbox, right_bbox):
    if left_bbox is None and right_bbox is None:
        return True
    if left_bbox is None or right_bbox is None:
        return False
    for side_index in range(2):
        for coordinate_index in range(3):
            if abs(left_bbox[side_index][coordinate_index] -
                   right_bbox[side_index][coordinate_index]) > \
                    BBOX_ABSOLUTE_TOLERANCE_MM:
                return False
    return True


def feature_summary(part, model_name, part_name):
    feature_data = validate_feature_repository_contract(
        part, model_name, part_name)
    active_count = 0
    suppressed_count = 0
    names = []
    ids = []
    states = {}
    for record in feature_data['records']:
        names.append(record['name'])
        ids.append(record['id'])
        states[record['name']] = record['suppressed']
        if record['suppressed']:
            suppressed_count += 1
        else:
            active_count += 1
    if ids:
        id_range = (min(ids), max(ids))
    else:
        id_range = None
    return {
        'contract_pass': feature_data['contract_pass'],
        'records': feature_data['records'],
        'count': len(feature_data['records']),
        'active_count': active_count,
        'suppressed_count': suppressed_count,
        'names': tuple(sorted(names)),
        'ids': tuple(sorted(ids)),
        'id_range': id_range,
        'states': states,
    }


def audit_all_part_feature_summaries():
    results = {}
    print('ALL_PART_FEATURE_SUMMARY_BEGIN')
    for model_label, model_name in MODEL_SPECS:
        model = mdb.models[model_name]
        print('MODEL_PART_FEATURE_SUMMARY_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('PART_COUNT=%d' % len(model.parts))
        for part_name in sorted(model.parts.keys()):
            set_context(
                'AUDIT_ALL_PART_FEATURE_SUMMARIES',
                'Part.features',
                model_name,
                part_name,
                'NONE',
                'NONE',
                -1,
                -1)
            part = model.parts[part_name]
            summary = feature_summary(part, model_name, part_name)
            results[model_label + '/' + part_name] = summary
            print('PART_FEATURE_SUMMARY_BEGIN')
            print('PART_NAME=%s' % part_name)
            print('FEATURE_COUNT=%d' % summary['count'])
            print('ACTIVE_FEATURE_COUNT=%d' % summary['active_count'])
            print('SUPPRESSED_FEATURE_COUNT=%d' %
                  summary['suppressed_count'])
            if summary['id_range'] is None:
                print('FEATURE_ID_RANGE=NONE')
            else:
                print('FEATURE_ID_RANGE=MIN=%d;MAX=%d' %
                      summary['id_range'])
            print('FEATURE_NAMES=%s' %
                  format_values(summary['names']))
            print('FEATURE_IDS=%s' %
                  format_values(summary['ids']))
            print('FEATURE_RUNTIME_CONTRACT=%s' %
                  ('PASS' if summary['contract_pass'] else 'FAIL'))
            print('PART_FEATURE_SUMMARY_END')
            if not summary['contract_pass']:
                raise AuditContractError(
                    'Part Feature repository contract failed.')
        print('MODEL_PART_FEATURE_SUMMARY_END')
    print('ALL_PART_FEATURE_SUMMARY_END')
    return results


def topology_fingerprint(model_label, part_name, part,
                         feature_result):
    model_name = model_name_by_label(model_label)
    set_context(
        'AUDIT_TOPOLOGY_FINGERPRINT',
        'Part',
        model_name,
        part_name,
        'NONE',
        'NONE',
        -1,
        -1)

    geometry_count_data = geometry_counts(part)
    mesh_count_data = mesh_counts(part)
    geometry_bbox_data, bbox_methods = geometry_bbox(
        part, geometry_count_data)
    mesh_bbox_data = mesh_bbox(part.nodes)
    element_types = element_type_counts(part.elements)
    creator_data = face_creator_distribution(
        part, model_name, part_name)
    feature_faces_data = get_feature_faces_conservation(
        part,
        validate_feature_repository_contract(
            part, model_name, part_name),
        model_name,
        part_name)

    feature_name_set = set(feature_result['names'])
    creator_names = tuple([pair[0] for pair in creator_data['counts']])
    creators_not_in_repository = tuple(sorted(
        set(creator_names) - feature_name_set))
    features_with_no_current_faces = tuple(sorted(
        feature_name_set - set(creator_names)))

    fingerprint = {
        'model_label': model_label,
        'model_name': model_name,
        'part_name': part_name,
        'geometry_counts': geometry_count_data,
        'mesh_counts': mesh_count_data,
        'geometry_bbox': geometry_bbox_data,
        'geometry_bbox_methods': bbox_methods,
        'mesh_bbox': mesh_bbox_data,
        'element_type_counts': element_types,
        'feature_count': feature_result['count'],
        'active_feature_count': feature_result['active_count'],
        'suppressed_feature_count': feature_result['suppressed_count'],
        'feature_names': feature_result['names'],
        'feature_ids': feature_result['ids'],
        'feature_states': feature_result['states'],
        'face_creator_counts': creator_data['counts'],
        'face_creator_conservation':
            creator_data['conservation_pass'],
        'face_creator_empty_count': creator_data['empty_count'],
        'face_creator_unclassified_count':
            creator_data['unclassified_count'],
        'creators_not_in_repository': creators_not_in_repository,
        'features_with_no_current_faces':
            features_with_no_current_faces,
        'get_feature_faces': feature_faces_data,
    }

    print('TOPOLOGY_FINGERPRINT_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('GEOMETRY_ENTITY_COUNTS=%s' % format_counts(
        geometry_count_data,
        ('cells', 'faces', 'edges', 'vertices')))
    print('GEOMETRY_BBOX=%s' % format_bbox(geometry_bbox_data))
    print('GEOMETRY_BBOX_METHODS=%s' %
          format_values(bbox_methods))
    print('GEOMETRY_BBOX_UNIT=MM')
    print('GEOMETRY_BBOX_OUTPUT_PRECISION=12_SIGNIFICANT_DIGITS')
    print('BBOX_ABSOLUTE_TOLERANCE_MM=%.12g' %
          BBOX_ABSOLUTE_TOLERANCE_MM)
    print('MESH_ENTITY_COUNTS=%s' % format_counts(
        mesh_count_data, ('nodes', 'elements')))
    print('MESH_BBOX=%s' % format_bbox(mesh_bbox_data))
    print('ELEMENT_TYPE_COUNTS=%s' %
          format_key_value_pairs(element_types))
    print('FEATURE_COUNT=%d' % feature_result['count'])
    print('ACTIVE_FEATURE_COUNT=%d' %
          feature_result['active_count'])
    print('SUPPRESSED_FEATURE_COUNT=%d' %
          feature_result['suppressed_count'])
    print('UNIQUE_FACE_CREATOR_FEATURE_COUNT=%d' %
          len(creator_data['counts']))
    print('FACE_COUNT_BY_CREATOR_FEATURE=%s' %
          format_key_value_pairs(creator_data['counts']))
    print('FACE_CREATOR_FEATURES_NOT_IN_PART_FEATURE_REPOSITORY=%s' %
          format_values(creators_not_in_repository))
    print('PART_FEATURES_WITH_NO_CURRENT_FACES=%s' %
          format_values(features_with_no_current_faces))
    print('FACE_CREATOR_COUNT_CONSERVATION=%s' %
          ('PASS' if creator_data['conservation_pass'] else 'FAIL'))
    print('GET_FEATURE_FACES_NONE_RETURN_COUNT=%d' %
          len(feature_faces_data['none_features']))
    print('GET_FEATURE_FACES_NONE_RETURN_FEATURES=%s' %
          format_values(feature_faces_data['none_features']))
    print('GET_FEATURE_FACES_EMPTY_SEQUENCE_COUNT=%d' %
          len(feature_faces_data['empty_features']))
    print('FEATURE_FACE_INDEX_UNION_COUNT=%d' %
          feature_faces_data['union_count'])
    print('UNMAPPED_CURRENT_FACE_COUNT=%d' %
          feature_faces_data['unmapped_count'])
    print('FEATURE_FACE_UNION_CONSERVATION=%s' %
          ('PASS' if feature_faces_data['conservation_pass']
           else 'FAIL'))
    print('FEATURE_FACE_CREATOR_IDENTITY_CONFIRMED=NO')
    print('PARTITION_FEATURE_TYPE_CLASSIFICATION=NOT_AUDITED')
    print('TOPOLOGY_FINGERPRINT_END')

    if not creator_data['conservation_pass']:
        print('FACE_CREATOR_COUNT_CONSERVATION=FAIL')
        raise AuditContractError(
            'Face creator count conservation failed.')
    if not feature_faces_data['conservation_pass']:
        raise AuditContractError(
            'getFeatureFaces conservation failed.')

    return fingerprint


def print_focus_feature_records(model_label, part_name,
                                feature_result):
    model_name = model_name_by_label(model_label)
    print('FOCUS_PART_FEATURE_RECORDS_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('FEATURE_ORDER=FEATURE_ID_ORDER')
    print('FEATURE_CREATION_CHRONOLOGY_AUDITED=NO')
    for record in feature_result['records']:
        print('FEATURE_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('PART_NAME=%s' % part_name)
        print('FEATURE_REPOSITORY_KEY=%s' %
              record['repository_key'])
        print('FEATURE_NAME=%s' % record['name'])
        print('FEATURE_ID=%d' % record['id'])
        print('FEATURE_SUPPRESSED=%s' %
              yes_no(record['suppressed']))
        print('FEATURE_TYPE=NOT_AUDITED')
        print('FEATURE_TYPE_AUDITED=NO')
        print('FEATURE_PARENT_NAMES=NONE')
        print('FEATURE_CHILD_NAMES=NONE')
        print('FEATURE_PARENT_CHILD_RELATION_AUDITED=NO')
        print('FEATURE_RECORD_END')
    print('FOCUS_PART_FEATURE_RECORDS_END')


def audit_focus_parts(all_feature_results):
    fingerprints = {}
    print('FOCUS_PART_DETAILED_AUDIT_BEGIN')
    for model_label, part_name in FOCUS_PART_SPECS:
        model_name = model_name_by_label(model_label)
        model = mdb.models[model_name]
        part = model.parts[part_name]
        key = model_label + '/' + part_name
        feature_result = all_feature_results[key]
        print_focus_feature_records(
            model_label, part_name, feature_result)
        fingerprints[key] = topology_fingerprint(
            model_label, part_name, part, feature_result)
    print('FOCUS_PART_DETAILED_AUDIT_END')
    return fingerprints


def values_only_left(left_values, right_values):
    right_set = set(right_values)
    return tuple(sorted(
        [value for value in left_values if value not in right_set]))


def feature_state_differences(left_fingerprint, right_fingerprint):
    differences = []
    common_names = sorted(
        set(left_fingerprint['feature_names']) &
        set(right_fingerprint['feature_names']))
    for name in common_names:
        left_state = left_fingerprint['feature_states'][name]
        right_state = right_fingerprint['feature_states'][name]
        if left_state != right_state:
            differences.append(
                '%s:LEFT=%s,RIGHT=%s' %
                (name, yes_no(left_state), yes_no(right_state)))
    return tuple(differences)


def feature_id_by_name(fingerprint):
    result = {}
    names = fingerprint['feature_names']
    ids = fingerprint['feature_ids']
    for name in names:
        result[name] = None
    model = mdb.models[fingerprint['model_name']]
    part = model.parts[fingerprint['part_name']]
    for name in part.features.keys():
        result[name] = part.features[name].id
    return result


def feature_id_differences(left_fingerprint, right_fingerprint):
    differences = []
    left_map = feature_id_by_name(left_fingerprint)
    right_map = feature_id_by_name(right_fingerprint)
    common_names = sorted(set(left_map.keys()) & set(right_map.keys()))
    for name in common_names:
        if left_map[name] != right_map[name]:
            differences.append(
                '%s:T120=%d,T360=%d' %
                (name, left_map[name], right_map[name]))
    return tuple(differences)


def creator_count_map(fingerprint):
    result = {}
    for name, count in fingerprint['face_creator_counts']:
        result[name] = count
    return result


def audit_p1(fingerprints):
    left = fingerprints['T120_NATIVE/c-s-shell']
    right = fingerprints['T360_NATIVE/c-s-shell']

    print('P1_C_S_SHELL_TOPOLOGY_DIFFERENCE_BEGIN')
    print('LEFT_MODEL_LABEL=T120_NATIVE')
    print('RIGHT_MODEL_LABEL=T360_NATIVE')
    print('LEFT_PART_NAME=c-s-shell')
    print('RIGHT_PART_NAME=c-s-shell')
    print('T120_GEOMETRY_ENTITY_COUNTS=%s' % format_counts(
        left['geometry_counts'],
        ('cells', 'faces', 'edges', 'vertices')))
    print('T360_GEOMETRY_ENTITY_COUNTS=%s' % format_counts(
        right['geometry_counts'],
        ('cells', 'faces', 'edges', 'vertices')))
    print('T120_GEOMETRY_BBOX=%s' %
          format_bbox(left['geometry_bbox']))
    print('T360_GEOMETRY_BBOX=%s' %
          format_bbox(right['geometry_bbox']))
    print('T120_MESH_ENTITY_COUNTS=%s' % format_counts(
        left['mesh_counts'], ('nodes', 'elements')))
    print('T360_MESH_ENTITY_COUNTS=%s' % format_counts(
        right['mesh_counts'], ('nodes', 'elements')))
    print('T120_ELEMENT_TYPE_COUNTS=%s' %
          format_key_value_pairs(left['element_type_counts']))
    print('T360_ELEMENT_TYPE_COUNTS=%s' %
          format_key_value_pairs(right['element_type_counts']))

    t120_faces = left['geometry_counts']['faces']
    t360_faces = right['geometry_counts']['faces']
    actual_difference = t120_faces - t360_faces
    baseline_drift = not (
        t120_faces == EXPECTED_T120_FACE_COUNT and
        t360_faces == EXPECTED_T360_FACE_COUNT and
        actual_difference == EXPECTED_FACE_COUNT_DIFFERENCE)
    print('EXPECTED_T120_FACE_COUNT=%d' % EXPECTED_T120_FACE_COUNT)
    print('ACTUAL_T120_FACE_COUNT=%d' % t120_faces)
    print('EXPECTED_T360_FACE_COUNT=%d' % EXPECTED_T360_FACE_COUNT)
    print('ACTUAL_T360_FACE_COUNT=%d' % t360_faces)
    print('EXPECTED_FACE_COUNT_DIFFERENCE=%d' %
          EXPECTED_FACE_COUNT_DIFFERENCE)
    print('ACTUAL_FACE_COUNT_DIFFERENCE=%d' % actual_difference)
    print('BASELINE_DRIFT_DETECTED=%s' % yes_no(baseline_drift))
    if baseline_drift:
        raise AuditContractError(
            'P1 baseline topology counts changed.')

    names_only_left = values_only_left(
        left['feature_names'], right['feature_names'])
    names_only_right = values_only_left(
        right['feature_names'], left['feature_names'])
    common_names = tuple(sorted(
        set(left['feature_names']) & set(right['feature_names'])))
    ids_only_left = values_only_left(
        left['feature_ids'], right['feature_ids'])
    ids_only_right = values_only_left(
        right['feature_ids'], left['feature_ids'])
    state_differences = feature_state_differences(left, right)
    id_differences = feature_id_differences(left, right)
    suppressed_only_left = tuple(sorted([
        name for name in names_only_left
        if left['feature_states'][name]]))
    suppressed_only_right = tuple(sorted([
        name for name in names_only_right
        if right['feature_states'][name]]))

    print('FEATURE_NAMES_ONLY_IN_T120=%s' %
          format_values(names_only_left))
    print('FEATURE_NAMES_ONLY_IN_T360=%s' %
          format_values(names_only_right))
    print('COMMON_FEATURE_NAMES=%s' %
          format_values(common_names))
    print('FEATURE_IDS_ONLY_IN_T120=%s' %
          format_values(ids_only_left))
    print('FEATURE_IDS_ONLY_IN_T360=%s' %
          format_values(ids_only_right))
    print('COMMON_FEATURE_NAME_STATE_DIFFERENCES=%s' %
          format_values(state_differences))
    print('COMMON_FEATURE_NAME_ID_DIFFERENCES=%s' %
          format_values(id_differences))
    print('SUPPRESSED_FEATURES_ONLY_IN_T120=%s' %
          format_values(suppressed_only_left))
    print('SUPPRESSED_FEATURES_ONLY_IN_T360=%s' %
          format_values(suppressed_only_right))

    left_creators = creator_count_map(left)
    right_creators = creator_count_map(right)
    creators_only_left = values_only_left(
        tuple(left_creators.keys()), tuple(right_creators.keys()))
    creators_only_right = values_only_left(
        tuple(right_creators.keys()), tuple(left_creators.keys()))
    common_creators = tuple(sorted(
        set(left_creators.keys()) & set(right_creators.keys())))
    count_differences = []
    for creator_name in common_creators:
        count_differences.append(
            '%s:T120=%d,T360=%d,DELTA=%d' %
            (creator_name,
             left_creators[creator_name],
             right_creators[creator_name],
             left_creators[creator_name] -
             right_creators[creator_name]))

    print('FACE_CREATOR_FEATURES_ONLY_IN_T120=%s' %
          format_values(creators_only_left))
    print('FACE_CREATOR_FEATURES_ONLY_IN_T360=%s' %
          format_values(creators_only_right))
    print('COMMON_FACE_CREATOR_FEATURES=%s' %
          format_values(common_creators))
    print('FACE_COUNT_DIFFERENCE_BY_COMMON_CREATOR=%s' %
          format_values(tuple(count_differences)))
    print('TOTAL_FACE_COUNT_EXPLAINED_BY_CREATOR_GROUPS_T120=%d' %
          sum(left_creators.values()))
    print('TOTAL_FACE_COUNT_EXPLAINED_BY_CREATOR_GROUPS_T360=%d' %
          sum(right_creators.values()))
    print('UNMAPPED_FACE_COUNT_T120=%d' %
          (left['face_creator_empty_count'] +
           left['face_creator_unclassified_count']))
    print('UNMAPPED_FACE_COUNT_T360=%d' %
          (right['face_creator_empty_count'] +
           right['face_creator_unclassified_count']))
    print('FACE_CREATOR_COUNT_CONSERVATION_T120=%s' %
          ('PASS' if left['face_creator_conservation'] else 'FAIL'))
    print('FACE_CREATOR_COUNT_CONSERVATION_T360=%s' %
          ('PASS' if right['face_creator_conservation'] else 'FAIL'))

    repository_difference = bool(names_only_left or names_only_right)
    creator_distribution_difference = (
        left['face_creator_counts'] != right['face_creator_counts'])
    suppressed_difference = bool(
        suppressed_only_left or suppressed_only_right or
        state_differences)
    topology_difference = (
        left['geometry_counts'] != right['geometry_counts'])

    primary_differential_feature = 'NOT_UNIQUELY_IDENTIFIED'
    if names_only_right == ('Remove faces-1',) and not names_only_left:
        primary_differential_feature = 'Remove faces-1'

    print('P1_PRIMARY_DIFFERENTIAL_FEATURE=%s' %
          primary_differential_feature)
    print('P1_DIFFERENCE_LOCALIZED_TO_FEATURE_REPOSITORY=%s' %
          yes_no(repository_difference))
    print('P1_DIFFERENCE_LOCALIZED_TO_FACE_CREATOR_DISTRIBUTION=%s' %
          yes_no(creator_distribution_difference))
    print('P1_SUPPRESSED_FEATURE_DIFFERENCE_PRESENT=%s' %
          yes_no(suppressed_difference))
    print('P1_FINAL_TOPOLOGY_DIFFERENCE_CONFIRMED=%s' %
          yes_no(topology_difference))
    print('P1_PARTITION_FEATURE_TYPE_CONFIRMED=NO')
    print('P1_PARTITION_FEATURE_TYPE_NOT_AUDITED=YES')
    print('P1_PRIMARY_DIFFERENTIAL_FEATURE_ASSOCIATION='
          'OBSERVED_NOT_CAUSALLY_QUANTIFIED')
    print('P1_FACE_COUNT_DIFFERENCE_ACCOUNTED_FOR=NO')
    print('EXPECTED_DIFFERENCE=%d' %
          EXPECTED_FACE_COUNT_DIFFERENCE)
    print('ACCOUNTED_DIFFERENCE=NOT_AUTHORIZED')
    print('RESIDUAL_DIFFERENCE=%d' %
          EXPECTED_FACE_COUNT_DIFFERENCE)
    print('P1_CAUSAL_EXPLANATION_COMPLETE=NO')
    print('P1_CAUSAL_EXPLANATION_PARTIAL=YES')
    print('P1_CAUSAL_EXPLANATION_NOT_AVAILABLE_FROM_'
          'CONFIRMED_PUBLIC_API=NO')
    print('P1_CAUSAL_EXPLANATION=PARTIAL')
    print('P1_C_S_SHELL_TOPOLOGY_DIFFERENCE_END')

    return {
        'baseline_drift': baseline_drift,
        'topology_difference': topology_difference,
        'primary_differential_feature':
            primary_differential_feature,
        'causal_explanation': 'PARTIAL',
    }


def compare_part_fingerprints(label, left, right):
    feature_names_only_left = values_only_left(
        left['feature_names'], right['feature_names'])
    feature_names_only_right = values_only_left(
        right['feature_names'], left['feature_names'])
    common_feature_names = tuple(sorted(
        set(left['feature_names']) & set(right['feature_names'])))
    suppression_differences = feature_state_differences(left, right)

    geometry_count_differences = []
    for key in ('cells', 'faces', 'edges', 'vertices'):
        if left['geometry_counts'][key] != right['geometry_counts'][key]:
            geometry_count_differences.append(
                '%s:LEFT=%d,RIGHT=%d' %
                (key,
                 left['geometry_counts'][key],
                 right['geometry_counts'][key]))

    mesh_count_differences = []
    for key in ('nodes', 'elements'):
        if left['mesh_counts'][key] != right['mesh_counts'][key]:
            mesh_count_differences.append(
                '%s:LEFT=%d,RIGHT=%d' %
                (key,
                 left['mesh_counts'][key],
                 right['mesh_counts'][key]))

    geometry_bbox_match = bbox_equal(
        left['geometry_bbox'], right['geometry_bbox'])
    mesh_bbox_match = bbox_equal(
        left['mesh_bbox'], right['mesh_bbox'])
    creator_distribution_match = (
        left['face_creator_counts'] == right['face_creator_counts'])
    feature_repository_match = (
        not feature_names_only_left and
        not feature_names_only_right and
        not suppression_differences and
        left['feature_ids'] == right['feature_ids'])
    geometry_fingerprint_match = (
        not geometry_count_differences and
        geometry_bbox_match and
        creator_distribution_match)
    full_audited_fingerprint_match = (
        geometry_fingerprint_match and
        not mesh_count_differences and
        mesh_bbox_match and
        left['element_type_counts'] == right['element_type_counts'] and
        feature_repository_match)

    print('PART_FINGERPRINT_COMPARISON_BEGIN')
    print('COMPARISON_LABEL=%s' % label)
    print('LEFT_MODEL_LABEL=%s' % left['model_label'])
    print('LEFT_PART_NAME=%s' % left['part_name'])
    print('RIGHT_MODEL_LABEL=%s' % right['model_label'])
    print('RIGHT_PART_NAME=%s' % right['part_name'])
    print('FEATURE_NAMES_ONLY_IN_LEFT=%s' %
          format_values(feature_names_only_left))
    print('FEATURE_NAMES_ONLY_IN_RIGHT=%s' %
          format_values(feature_names_only_right))
    print('COMMON_FEATURE_NAMES=%s' %
          format_values(common_feature_names))
    print('FEATURE_SUPPRESSION_DIFFERENCES=%s' %
          format_values(suppression_differences))
    print('GEOMETRY_COUNT_DIFFERENCES=%s' %
          format_values(tuple(geometry_count_differences)))
    print('MESH_COUNT_DIFFERENCES=%s' %
          format_values(tuple(mesh_count_differences)))
    print('GEOMETRY_BBOX_DIFFERENCES=%s' %
          ('NONE' if geometry_bbox_match else 'PRESENT'))
    print('MESH_BBOX_DIFFERENCES=%s' %
          ('NONE' if mesh_bbox_match else 'PRESENT'))
    print('FACE_CREATOR_DISTRIBUTION_DIFFERENCES=%s' %
          ('NONE' if creator_distribution_match else 'PRESENT'))
    print('FEATURE_REPOSITORY_EQUIVALENT=%s' %
          yes_no(feature_repository_match))
    print('GEOMETRY_EQUIVALENT_UNDER_AUDITED_FINGERPRINT=%s' %
          yes_no(geometry_fingerprint_match))
    print('AUDITED_FINGERPRINT_MATCH=%s' %
          yes_no(full_audited_fingerprint_match))
    print('AUDITED_FINGERPRINT_DIFFERENCE=%s' %
          yes_no(not full_audited_fingerprint_match))
    print('BBOX_ABSOLUTE_TOLERANCE_MM=%.12g' %
          BBOX_ABSOLUTE_TOLERANCE_MM)
    print('PART_FINGERPRINT_COMPARISON_END')

    return {
        'feature_repository_match': feature_repository_match,
        'geometry_fingerprint_match': geometry_fingerprint_match,
        'full_audited_fingerprint_match':
            full_audited_fingerprint_match,
    }


def audit_p2(fingerprints):
    model_name = model_name_by_label('T120_NATIVE')
    model = mdb.models[model_name]
    assembly = model.rootAssembly
    copy2 = fingerprints['T120_NATIVE/c-s-shell-Copy2']
    shell = fingerprints['T120_NATIVE/c-s-shell']
    shell_copy = fingerprints['T120_NATIVE/c-s-shell-Copy']

    print('P2_C_S_SHELL_COPY2_ROLE_BEGIN')
    print('MODEL_LABEL=T120_NATIVE')
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=c-s-shell-Copy2')
    print('PART_EXISTS=YES')
    print('FEATURE_COUNT=%d' % copy2['feature_count'])
    print('ACTIVE_FEATURE_COUNT=%d' % copy2['active_feature_count'])
    print('SUPPRESSED_FEATURE_COUNT=%d' %
          copy2['suppressed_feature_count'])
    print('GEOMETRY_ENTITY_COUNTS=%s' % format_counts(
        copy2['geometry_counts'],
        ('cells', 'faces', 'edges', 'vertices')))
    print('MESH_ENTITY_COUNTS=%s' % format_counts(
        copy2['mesh_counts'], ('nodes', 'elements')))
    print('GEOMETRY_BBOX=%s' % format_bbox(copy2['geometry_bbox']))
    print('FACE_CREATOR_FEATURE_DISTRIBUTION=%s' %
          format_key_value_pairs(copy2['face_creator_counts']))

    reference_names = []
    reference_feature_records = []
    for instance_name in sorted(assembly.instances.keys()):
        instance = assembly.instances[instance_name]
        if instance.partName == 'c-s-shell-Copy2':
            reference_names.append(instance_name)
            if instance_name in assembly.features:
                feature = assembly.features[instance_name]
                reference_feature_records.append(
                    '%s:FEATURE=%s,ID=%d,SUPPRESSED=%s' %
                    (instance_name,
                     feature.name,
                     feature.id,
                     yes_no(feature.isSuppressed())))
            else:
                reference_feature_records.append(
                    '%s:EXACT_FEATURE_MAPPING=NO' % instance_name)

    print('ASSEMBLY_REFERENCE_COUNT=%d' % len(reference_names))
    print('ASSEMBLY_REFERENCE_INSTANCE_NAMES=%s' %
          format_values(tuple(reference_names)))
    print('ASSEMBLY_REFERENCE_FEATURE_RECORDS=%s' %
          format_values(tuple(reference_feature_records)))
    if reference_names:
        print('CURRENT_ASSEMBLY_REFERENCE=PRESENT')
    else:
        print('CURRENT_ASSEMBLY_REFERENCE=NONE')

    comparison_shell = compare_part_fingerprints(
        'COPY2_VS_C_S_SHELL', copy2, shell)
    comparison_copy = compare_part_fingerprints(
        'COPY2_VS_C_S_SHELL_COPY', copy2, shell_copy)

    feature_repository_match_both = (
        comparison_shell['feature_repository_match'] and
        comparison_copy['feature_repository_match'])
    geometry_match_both = (
        comparison_shell['geometry_fingerprint_match'] and
        comparison_copy['geometry_fingerprint_match'])

    print('CURRENTLY_REFERENCED_BY_ASSEMBLY=%s' %
          yes_no(bool(reference_names)))
    print('CURRENTLY_NOT_REFERENCED_BY_ASSEMBLY=%s' %
          yes_no(not reference_names))
    print('HAS_ACTIVE_FEATURES=%s' %
          yes_no(copy2['active_feature_count'] > 0))
    print('HAS_SUPPRESSED_FEATURES=%s' %
          yes_no(copy2['suppressed_feature_count'] > 0))
    print('GEOMETRY_EQUIVALENT_UNDER_AUDITED_FINGERPRINT=%s' %
          yes_no(geometry_match_both))
    print('GEOMETRY_DIFFERENT_UNDER_AUDITED_FINGERPRINT=%s' %
          yes_no(not geometry_match_both))
    print('FEATURE_REPOSITORY_EQUIVALENT=%s' %
          yes_no(feature_repository_match_both))
    print('FEATURE_REPOSITORY_DIFFERENT=%s' %
          yes_no(not feature_repository_match_both))
    print('COPY_SOURCE_CONFIRMED_BY_PUBLIC_API=NO')
    print('COPY_SOURCE_NOT_CONFIRMED=YES')
    print('HISTORICAL_ROLE_NOT_CONFIRMED=YES')
    print('P2_CURRENT_ROLE=PART_REPOSITORY_ONLY')
    print('P2_DELETION_AUTHORIZED=NO')
    print('P2_C_S_SHELL_COPY2_ROLE_END')

    return {
        'reference_count': len(reference_names),
        'historical_role': 'NOT_CONFIRMED',
        'current_role': 'PART_REPOSITORY_ONLY',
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


def is_zero_entity_instance(counts):
    return (
        counts['cells'] == 0 and
        counts['faces'] == 0 and
        counts['edges'] == 0 and
        counts['vertices'] == 0 and
        counts['nodes'] == 0 and
        counts['elements'] == 0)


def source_part_state(model, part_name):
    part = model.parts[part_name]
    geometry_count_data = geometry_counts(part)
    mesh_count_data = mesh_counts(part)
    geometry_present = (
        geometry_count_data['cells'] > 0 or
        geometry_count_data['faces'] > 0 or
        geometry_count_data['edges'] > 0 or
        geometry_count_data['vertices'] > 0)
    mesh_present = (
        mesh_count_data['nodes'] > 0 or
        mesh_count_data['elements'] > 0)
    return {
        'geometry_counts': geometry_count_data,
        'mesh_counts': mesh_count_data,
        'geometry_present': geometry_present,
        'mesh_present': mesh_present,
    }


def audit_p3_model(model_label):
    model_name = model_name_by_label(model_label)
    model = mdb.models[model_name]
    assembly = model.rootAssembly
    zero_records = []
    nonzero_count = 0
    classifications = {}
    resolved_count = 0
    partial_count = 0
    unresolved_count = 0
    source_geometry_present_count = 0
    source_geometry_absent_count = 0
    suppressed_zero_count = 0
    active_zero_count = 0
    no_mapping_zero_count = 0

    print('P3_NATIVE_MODEL_ZERO_ENTITY_AUDIT_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)

    for instance_name in sorted(assembly.instances.keys()):
        set_context(
            'AUDIT_ZERO_ENTITY_INSTANCE',
            'PartInstance',
            model_name,
            'NONE',
            instance_name,
            'NONE',
            -1,
            -1)
        instance = assembly.instances[instance_name]
        counts = instance_entity_counts(instance)
        zero_state = is_zero_entity_instance(counts)
        if not zero_state:
            nonzero_count += 1
            continue

        part_name = instance.partName
        source_state = source_part_state(model, part_name)
        if source_state['geometry_present']:
            source_geometry_present_count += 1
        else:
            source_geometry_absent_count += 1

        exact_mapping = instance_name in assembly.features
        feature_name = 'NOT_APPLICABLE'
        feature_id = -1
        feature_suppressed = None
        if exact_mapping:
            feature = assembly.features[instance_name]
            feature_name = feature.name
            feature_id = feature.id
            feature_suppressed = bool(feature.isSuppressed())
            if feature_suppressed:
                classification = 'SUPPRESSED_INSTANCE_FEATURE'
                resolved_count += 1
                suppressed_zero_count += 1
            else:
                classification = 'ACTIVE_FEATURE_WITH_ZERO_VISIBLE_ENTITIES'
                partial_count += 1
                active_zero_count += 1
        else:
            classification = 'NO_EXACT_ASSEMBLY_FEATURE_MAPPING'
            unresolved_count += 1
            no_mapping_zero_count += 1

        if classification in classifications:
            classifications[classification].append(instance_name)
        else:
            classifications[classification] = [instance_name]

        zero_records.append({
            'instance_name': instance_name,
            'part_name': part_name,
            'dependent': bool(instance.dependent),
            'excluded': bool(instance.excludedFromSimulation),
            'geometry_validity': bool(instance.geometryValidity),
            'source_state': source_state,
            'exact_mapping': exact_mapping,
            'feature_name': feature_name,
            'feature_id': feature_id,
            'feature_suppressed': feature_suppressed,
            'classification': classification,
            'contains_lin': '-lin-' in instance_name.lower(),
            'contains_rad': '-rad-' in instance_name.lower(),
        })

    zero_count = len(zero_records)
    baseline_drift = zero_count != EXPECTED_ZERO_ENTITY_INSTANCE_COUNT

    for record in zero_records:
        source_geometry_counts = record['source_state']['geometry_counts']
        source_mesh_counts = record['source_state']['mesh_counts']
        print('ZERO_ENTITY_INSTANCE_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('INSTANCE_NAME=%s' % record['instance_name'])
        print('PART_NAME=%s' % record['part_name'])
        print('DEPENDENT=%s' % bool_text(record['dependent']))
        print('EXCLUDED_FROM_SIMULATION=%s' %
              bool_text(record['excluded']))
        print('GEOMETRY_VALIDITY=%s' %
              bool_text(record['geometry_validity']))
        print('SOURCE_PART_CELLS=%d' %
              source_geometry_counts['cells'])
        print('SOURCE_PART_FACES=%d' %
              source_geometry_counts['faces'])
        print('SOURCE_PART_EDGES=%d' %
              source_geometry_counts['edges'])
        print('SOURCE_PART_VERTICES=%d' %
              source_geometry_counts['vertices'])
        print('SOURCE_PART_NODES=%d' %
              source_mesh_counts['nodes'])
        print('SOURCE_PART_ELEMENTS=%d' %
              source_mesh_counts['elements'])
        print('SOURCE_PART_GEOMETRY_PRESENT=%s' %
              yes_no(record['source_state']['geometry_present']))
        print('SOURCE_PART_MESH_PRESENT=%s' %
              yes_no(record['source_state']['mesh_present']))
        print('SOURCE_PART_HAS_GEOMETRY_INSTANCE_HAS_ZERO_ENTITIES=%s' %
              yes_no(record['source_state']['geometry_present']))
        print('EXACT_ASSEMBLY_FEATURE_MAPPING=%s' %
              yes_no(record['exact_mapping']))
        print('ASSEMBLY_FEATURE_NAME=%s' % record['feature_name'])
        if record['feature_id'] < 0:
            print('ASSEMBLY_FEATURE_ID=NOT_APPLICABLE')
        else:
            print('ASSEMBLY_FEATURE_ID=%d' % record['feature_id'])
        if record['feature_suppressed'] is None:
            print('ASSEMBLY_FEATURE_SUPPRESSED=NOT_APPLICABLE')
        else:
            print('ASSEMBLY_FEATURE_SUPPRESSED=%s' %
                  yes_no(record['feature_suppressed']))
        print('FEATURE_PARENT_NAMES=NONE')
        print('FEATURE_CHILD_NAMES=NONE')
        print('FEATURE_PARENT_CHILD_RELATION_AUDITED=NO')
        print('INSTANCE_NAME_CONTAINS_LIN=%s' %
              yes_no(record['contains_lin']))
        print('INSTANCE_NAME_CONTAINS_RAD=%s' %
              yes_no(record['contains_rad']))
        print('INSTANCE_NAME_PATTERN_OBSERVATION=RECORDED')
        print('PATTERN_TYPE_INFERRED_FROM_NAME=NO')
        print('PATTERN_DERIVATION_CONFIRMED=NO')
        print('INSTANCE_EFFECTIVE_STATE_CLASSIFICATION=%s' %
              record['classification'])
        print('ZERO_ENTITY_INSTANCE_RECORD_END')

    print('P3_NATIVE_MODEL_ZERO_ENTITY_SUMMARY_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('TOTAL_PART_INSTANCE_COUNT=%d' % len(assembly.instances))
    print('ZERO_ENTITY_INSTANCE_COUNT=%d' % zero_count)
    print('NONZERO_ENTITY_INSTANCE_COUNT=%d' % nonzero_count)
    print('EXPECTED_ZERO_ENTITY_INSTANCE_COUNT=%d' %
          EXPECTED_ZERO_ENTITY_INSTANCE_COUNT)
    print('ZERO_ENTITY_INSTANCE_BASELINE_DRIFT=%s' %
          yes_no(baseline_drift))
    print('SUPPRESSED_ZERO_ENTITY_INSTANCE_COUNT=%d' %
          suppressed_zero_count)
    print('ACTIVE_ZERO_ENTITY_INSTANCE_COUNT=%d' %
          active_zero_count)
    print('NO_MAPPING_ZERO_ENTITY_INSTANCE_COUNT=%d' %
          no_mapping_zero_count)
    print('PATTERN_DERIVED_ZERO_ENTITY_INSTANCE_COUNT=NOT_AUDITED')
    print('PATTERN_DERIVATION_AUDITED=NO')
    print('SOURCE_PART_GEOMETRY_PRESENT_ZERO_INSTANCE_COUNT=%d' %
          source_geometry_present_count)
    print('SOURCE_PART_GEOMETRY_ABSENT_ZERO_INSTANCE_COUNT=%d' %
          source_geometry_absent_count)
    for classification in sorted(classifications.keys()):
        print('ZERO_ENTITY_INSTANCES_BY_CLASSIFICATION=%s:%s' %
              (classification,
               format_values(tuple(sorted(
                   classifications[classification])))))
    if not classifications:
        print('ZERO_ENTITY_INSTANCES_BY_CLASSIFICATION=NONE')
    print('P3_ZERO_ENTITY_CAUSE_RESOLVED_COUNT=%d' % resolved_count)
    print('P3_ZERO_ENTITY_CAUSE_PARTIAL_COUNT=%d' % partial_count)
    print('P3_ZERO_ENTITY_CAUSE_UNRESOLVED_COUNT=%d' %
          unresolved_count)
    conservation_pass = (
        resolved_count + partial_count + unresolved_count == zero_count)
    print('ZERO_ENTITY_CLASSIFICATION_CONSERVATION=%s' %
          ('PASS' if conservation_pass else 'FAIL'))
    print('P3_NATIVE_MODEL_ZERO_ENTITY_SUMMARY_END')
    print('P3_NATIVE_MODEL_ZERO_ENTITY_AUDIT_END')

    if not conservation_pass:
        print('ZERO_ENTITY_CLASSIFICATION_CONSERVATION=FAIL')
        raise AuditContractError(
            'P3 classification conservation failed.')

    return {
        'zero_count': zero_count,
        'nonzero_count': nonzero_count,
        'resolved_count': resolved_count,
        'partial_count': partial_count,
        'unresolved_count': unresolved_count,
        'baseline_drift': baseline_drift,
    }


def audit_p3():
    print('P3_ZERO_ENTITY_INSTANCE_STATE_BEGIN')
    results = {}
    for model_label in NATIVE_MODEL_LABELS:
        results[model_label] = audit_p3_model(model_label)
    total_unresolved = sum([
        results[label]['unresolved_count']
        for label in NATIVE_MODEL_LABELS])
    total_resolved = sum([
        results[label]['resolved_count']
        for label in NATIVE_MODEL_LABELS])
    total_partial = sum([
        results[label]['partial_count']
        for label in NATIVE_MODEL_LABELS])
    print('P3_GLOBAL_RESOLVED_COUNT=%d' % total_resolved)
    print('P3_GLOBAL_PARTIAL_COUNT=%d' % total_partial)
    print('P3_GLOBAL_UNRESOLVED_COUNT=%d' % total_unresolved)
    print('P3_ZERO_ENTITY_CAUSE_FULLY_RESOLVED_IN_CURRENT_SCOPE=%s' %
          yes_no(total_partial == 0 and total_unresolved == 0))
    print('P3_UNRESOLVED_INSTANCE_COUNT=%d' % total_unresolved)
    print('P3_ZERO_ENTITY_INSTANCE_STATE_END')
    return results


def analysis_part_summary(model_label, fingerprints):
    key = model_label + '/C-S-SHELL'
    fingerprint = fingerprints[key]
    print('ANALYSIS_PART_SUMMARY_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % fingerprint['model_name'])
    print('PART_NAME=C-S-SHELL')
    print('ANALYSIS_PART_FEATURE_COUNT=%d' %
          fingerprint['feature_count'])
    print('ANALYSIS_PART_ACTIVE_FEATURE_COUNT=%d' %
          fingerprint['active_feature_count'])
    print('ANALYSIS_PART_SUPPRESSED_FEATURE_COUNT=%d' %
          fingerprint['suppressed_feature_count'])
    print('ANALYSIS_PART_FACE_CREATOR_DISTRIBUTION=%s' %
          format_key_value_pairs(
              fingerprint['face_creator_counts']))
    print('ANALYSIS_PART_GEOMETRY_COUNTS=%s' % format_counts(
        fingerprint['geometry_counts'],
        ('cells', 'faces', 'edges', 'vertices')))
    print('ANALYSIS_PART_MESH_COUNTS=%s' % format_counts(
        fingerprint['mesh_counts'], ('nodes', 'elements')))
    print('ANALYSIS_PART_ELEMENT_TYPE_COUNTS=%s' %
          format_key_value_pairs(
              fingerprint['element_type_counts']))
    print('ANALYSIS_PART_MESH_BBOX=%s' %
          format_bbox(fingerprint['mesh_bbox']))
    print('ANALYSIS_PART_SUMMARY_END')
    return fingerprint


def audit_analysis_propagation(fingerprints):
    print('ANALYSIS_MODEL_PROPAGATION_CHECK_BEGIN')
    t120_analysis = analysis_part_summary(
        'T120_ANALYSIS', fingerprints)
    t360_analysis = analysis_part_summary(
        'T360_ANALYSIS', fingerprints)
    t120_native = fingerprints['T120_NATIVE/c-s-shell']
    t360_native = fingerprints['T360_NATIVE/c-s-shell']

    t120_comparison = compare_part_fingerprints(
        'T120_NATIVE_VS_T120_ANALYSIS',
        t120_native, t120_analysis)
    t360_comparison = compare_part_fingerprints(
        'T360_NATIVE_VS_T360_ANALYSIS',
        t360_native, t360_analysis)

    t120_mesh_match = (
        t120_native['mesh_counts'] == t120_analysis['mesh_counts'] and
        t120_native['element_type_counts'] ==
        t120_analysis['element_type_counts'] and
        bbox_equal(t120_native['mesh_bbox'],
                   t120_analysis['mesh_bbox']))
    t360_mesh_match = (
        t360_native['mesh_counts'] == t360_analysis['mesh_counts'] and
        t360_native['element_type_counts'] ==
        t360_analysis['element_type_counts'] and
        bbox_equal(t360_native['mesh_bbox'],
                   t360_analysis['mesh_bbox']))

    print('T120_MESH_COUNT_TYPE_BBOX_FINGERPRINT_MATCH=%s' %
          yes_no(t120_mesh_match))
    print('T360_MESH_COUNT_TYPE_BBOX_FINGERPRINT_MATCH=%s' %
          yes_no(t360_mesh_match))
    print('NATIVE_TO_ANALYSIS_FEATURE_HISTORY_PROPAGATION_AUDITABLE=NO')
    print('DIRECT_COPY_CONFIRMED=NO')
    print('ANALYSIS_C_S_SHELL_ORPHAN_MESH_FEATURE_STRUCTURE_CONFIRMED=%s' %
          yes_no(
              t120_analysis['feature_names'] == ('ORI-1', 'Orphan mesh-1') and
              t360_analysis['feature_names'] == ('ORI-1', 'Orphan mesh-1')))
    print('ANALYSIS_MODEL_PROPAGATION_CHECK_END')

    return {
        't120_audited_fingerprint_match':
            t120_comparison['full_audited_fingerprint_match'],
        't360_audited_fingerprint_match':
            t360_comparison['full_audited_fingerprint_match'],
        't120_mesh_match': t120_mesh_match,
        't360_mesh_match': t360_mesh_match,
    }


def run_module_2(before_snapshot):
    print('MODULE_2_BEGIN')
    print('MODULE_2_SCRIPT_REVISION=1')
    print_safety_snapshot('BEFORE', before_snapshot)
    print('PICKLE_SELF_TEST_PASS=True')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('FEATURE_PARAMETER_AUDITED=NO')
    print('SKETCH_GEOMETRY_AUDITED=NO')
    print('FEATURE_PARENT_CHILD_RELATION_AUDITED=NO')
    print('PATTERN_DERIVATION_AUDITED=NO')

    path_ok, path_status = verify_expected_cae(before_snapshot)
    if not path_ok:
        return {
            'status': path_status,
            'completed': False,
        }

    set_context(
        'VERIFY_EXACT_TARGETS',
        'Mdb.models',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1,
        -1)
    targets_ok, target_status = verify_exact_targets()
    if not targets_ok:
        return {
            'status': target_status,
            'completed': False,
        }

    runtime_contract_gate()
    all_feature_results = audit_all_part_feature_summaries()
    fingerprints = audit_focus_parts(all_feature_results)
    p1_result = audit_p1(fingerprints)
    p2_result = audit_p2(fingerprints)
    p3_result = audit_p3()
    analysis_result = audit_analysis_propagation(fingerprints)

    return {
        'status': 'MODULE_2_COMPLETED',
        'completed': True,
        'p1': p1_result,
        'p2': p2_result,
        'p3': p3_result,
        'analysis': analysis_result,
    }


def finalize_normal(before_snapshot, result):
    set_context(
        'CAPTURE_AFTER_SNAPSHOT',
        'Mdb',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1,
        -1)
    after_snapshot = capture_safety_snapshot()
    print_safety_snapshot('AFTER', after_snapshot)
    differences = compare_safety_snapshots(
        before_snapshot, after_snapshot)

    if differences:
        print('SAFETY_VIOLATION')
        print_safety_differences(differences)
        raise SafetyViolationError(
            'Read-only repository invariant failed.')

    print('MODEL_NAMES_UNCHANGED=YES')
    print('JOB_NAMES_UNCHANGED=YES')
    print('MDB_PATH_NAME_UNCHANGED=YES')
    print('WORKING_DIRECTORY_UNCHANGED=YES')
    print('PART_NAMES_UNCHANGED=YES')
    print('INSTANCE_NAMES_UNCHANGED=YES')
    print('ASSEMBLY_FEATURE_NAMES_UNCHANGED=YES')
    print('ASSEMBLY_FEATURE_IDS_UNCHANGED=YES')
    print('PART_FEATURE_NAMES_UNCHANGED=YES')
    print('PART_FEATURE_IDS_UNCHANGED=YES')
    print('READ_ONLY_INVARIANTS=PASS')
    print_read_only_flags()

    if result['completed']:
        global_unresolved = sum([
            result['p3'][label]['unresolved_count']
            for label in NATIVE_MODEL_LABELS])
        print('MODULE_2_COMPLETED_SUCCESSFULLY')
        print('MODULE_SCOPE=GEOMETRY_FEATURE_PARTITION_INSTANCE_STATE_ONLY')
        print('P1_C_S_SHELL_TOPOLOGY_DIFFERENCE_AUDITED=YES')
        print('P2_C_S_SHELL_COPY2_CURRENT_ROLE_AUDITED=YES')
        print('P3_ZERO_ENTITY_INSTANCE_STATE_AUDITED=YES')
        print('P1_CAUSAL_EXPLANATION=%s' %
              result['p1']['causal_explanation'])
        print('P2_HISTORICAL_ROLE=%s' %
              result['p2']['historical_role'])
        print('P3_UNRESOLVED_INSTANCE_COUNT=%d' %
              global_unresolved)
        print('ALL_PRIMARY_QUESTIONS_FULLY_RESOLVED=NO')
        print('FEATURE_FULL_PARAMETER_AUDITED=NO')
        print('FEATURE_PARAMETER_AUDITED=NO')
        print('SKETCH_GEOMETRY_AUDITED=NO')
        print('PARTITION_GEOMETRIC_LOCATION_FULLY_RECONSTRUCTED=NO')
        print('MESH_SEEDS_AUDITED=NO')
        print('MESH_CONTROLS_AUDITED=NO')
        print('INSTANCE_SHOULD_BE_DELETED=NO')
        print('COPY2_SHOULD_BE_DELETED=NO')
        print('HISTORICAL_MODEL_CORRECTNESS_CONFIRMED=NO')
        print('SOURCE_FREEZE_PASS_CHANGED=NO')
        print('STAGE1_BUILD_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('NEXT_MODULE=PARAMETER_GEOMETRY_TOPOLOGY_CONTRACT')
    else:
        print('MODULE_2_FINAL_STATUS=%s' % result['status'])
        print('MODULE_SCOPE=GEOMETRY_FEATURE_PARTITION_INSTANCE_STATE_ONLY')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

    print('MODULE_2_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('FAILED_STAGE=%s' % CURRENT_STAGE)
    print('FAILED_OBJECT_TYPE=%s' % CURRENT_OBJECT_TYPE)
    print('FAILED_MODEL_NAME=%s' % CURRENT_MODEL_NAME)
    print('FAILED_PART_NAME=%s' % CURRENT_PART_NAME)
    print('FAILED_INSTANCE_NAME=%s' % CURRENT_INSTANCE_NAME)
    print('FAILED_FEATURE_NAME=%s' % CURRENT_FEATURE_NAME)
    print('FAILED_FEATURE_ID=%s' % str(CURRENT_FEATURE_ID))
    print('FAILED_FACE_INDEX=%s' % str(CURRENT_FACE_INDEX))


def verify_safety_after_failure(before_snapshot):
    if before_snapshot is None:
        print('READ_ONLY_INVARIANT_CHECK_AFTER_FAILURE=NOT_COMPLETED')
        return False

    set_context(
        'VERIFY_READ_ONLY_INVARIANTS_AFTER_FAILURE',
        'Mdb',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1,
        -1)
    after_snapshot = capture_safety_snapshot()
    print_safety_snapshot('AFTER_FAILURE', after_snapshot)
    differences = compare_safety_snapshots(
        before_snapshot, after_snapshot)

    if differences:
        print('SAFETY_VIOLATION')
        print_safety_differences(differences)
        raise SafetyViolationError(
            'Read-only repository invariant failed after failure.')

    print('READ_ONLY_INVARIANTS_AFTER_FAILURE=PASS')
    return True


def main():
    before_snapshot = None
    try:
        set_context(
            'CAPTURE_BEFORE_SNAPSHOT',
            'Mdb',
            'NONE',
            'NONE',
            'NONE',
            'NONE',
            -1,
            -1)
        before_snapshot = capture_safety_snapshot()
        result = run_module_2(before_snapshot)
        finalize_normal(before_snapshot, result)

    except SafetyViolationError:
        print('MODULE_2_FAILED')
        print_failure_context()
        print('ORIGINAL_TRACEBACK_BEGIN')
        print(traceback.format_exc().rstrip())
        print('ORIGINAL_TRACEBACK_END')
        print_read_only_flags()
        print('MODULE_2_FINAL_STATUS=SAFETY_VIOLATION')
        print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
        raise

    except RuntimeContractGateError:
        original_traceback = traceback.format_exc()
        print('MODULE_2_FAILED')
        print_failure_context()
        print('ORIGINAL_TRACEBACK_BEGIN')
        print(original_traceback.rstrip())
        print('ORIGINAL_TRACEBACK_END')
        print_read_only_flags()
        try:
            verify_safety_after_failure(before_snapshot)
        except SafetyViolationError:
            print('SAFETY_EXCEPTION_TRACEBACK_BEGIN')
            print(traceback.format_exc().rstrip())
            print('SAFETY_EXCEPTION_TRACEBACK_END')
            print('MODULE_2_FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            raise
        print('MODULE_2_FINAL_STATUS=RUNTIME_CONTRACT_GATE_FAILED')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('SCRIPT_END=ABORTED_RUNTIME_CONTRACT_GATE')

    except:
        original_traceback = traceback.format_exc()
        print('MODULE_2_FAILED')
        print_failure_context()
        print('ORIGINAL_TRACEBACK_BEGIN')
        print(original_traceback.rstrip())
        print('ORIGINAL_TRACEBACK_END')
        print_read_only_flags()
        try:
            verify_safety_after_failure(before_snapshot)
        except SafetyViolationError:
            print('SAFETY_EXCEPTION_TRACEBACK_BEGIN')
            print(traceback.format_exc().rstrip())
            print('SAFETY_EXCEPTION_TRACEBACK_END')
            print('MODULE_2_FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            raise
        except:
            print('READ_ONLY_INVARIANT_CHECK_AFTER_FAILURE=FAILED')
            print('INVARIANT_CHECK_TRACEBACK_BEGIN')
            print(traceback.format_exc().rstrip())
            print('INVARIANT_CHECK_TRACEBACK_END')
        print('MODULE_2_FINAL_STATUS=FAILED')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')


main()

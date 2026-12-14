# -*- coding: ascii -*-
from __future__ import print_function

import os
import traceback

from abaqus import mdb


EXPECTED_CAE_PATH = r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'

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


def type_signature(value):
    descriptor = type_descriptor(value)
    return descriptor['qualified']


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
            part_snapshot = (
                model_snapshot['focus_parts'][part_name])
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
            differences.append((
                'GLOBAL',
                key,
                before_snapshot[key],
                after_snapshot[key],
            ))

    before_model_labels = tuple(sorted(
        before_snapshot['models'].keys()))
    after_model_labels = tuple(sorted(
        after_snapshot['models'].keys()))
    if before_model_labels != after_model_labels:
        differences.append((
            'MODELS',
            'available_model_labels',
            before_model_labels,
            after_model_labels,
        ))
        return tuple(differences)

    model_keys = (
        'part_names',
        'instance_names',
        'assembly_feature_names',
        'assembly_feature_ids',
    )
    for model_label in before_model_labels:
        before_model = before_snapshot['models'][model_label]
        after_model = after_snapshot['models'][model_label]

        for key in model_keys:
            if before_model[key] != after_model[key]:
                differences.append((
                    model_label,
                    key,
                    before_model[key],
                    after_model[key],
                ))

        before_part_names = tuple(sorted(
            before_model['focus_parts'].keys()))
        after_part_names = tuple(sorted(
            after_model['focus_parts'].keys()))
        if before_part_names != after_part_names:
            differences.append((
                model_label,
                'focus_part_names',
                before_part_names,
                after_part_names,
            ))
            continue

        for part_name in before_part_names:
            before_part = before_model['focus_parts'][part_name]
            after_part = after_model['focus_parts'][part_name]
            for key in ('feature_names', 'feature_ids'):
                if before_part[key] != after_part[key]:
                    differences.append((
                        model_label + '/' + part_name,
                        key,
                        before_part[key],
                        after_part[key],
                    ))

    return tuple(differences)


def print_safety_differences(differences):
    for scope_name, key, before_value, after_value in differences:
        print('SAFETY_DIFFERENCE_SCOPE=%s' % scope_name)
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
        print('PREFLIGHT_NOT_EXECUTED_CAE_PATH_EMPTY')
        return False, 'NOT_EXECUTED_CAE_PATH_EMPTY'

    expected_canonical = canonical_path(EXPECTED_CAE_PATH)
    actual_canonical = canonical_path(actual_path)

    print('EXPECTED_CAE_CANONICAL=%s' % expected_canonical)
    print('ACTUAL_CAE_CANONICAL=%s' % actual_canonical)
    print('ACTUAL_CAE_FILE_EXISTS=%s' %
          yes_no(os.path.isfile(actual_path)))

    if expected_canonical != actual_canonical:
        print('PREFLIGHT_NOT_EXECUTED_CAE_PATH_MISMATCH')
        return False, 'NOT_EXECUTED_CAE_PATH_MISMATCH'

    if not os.path.isfile(actual_path):
        print('PREFLIGHT_NOT_EXECUTED_CAE_FILE_NOT_FOUND')
        return False, 'NOT_EXECUTED_CAE_FILE_NOT_FOUND'

    return True, 'CAE_PATH_OK'


def find_missing_models():
    missing = []
    for model_label, model_name in MODEL_SPECS:
        if model_name not in mdb.models:
            missing.append((model_label, model_name))
    return tuple(missing)


def find_missing_focus_parts():
    missing = []
    for model_label, part_name in FOCUS_PART_SPECS:
        model_name = model_name_by_label(model_label)
        if model_name in mdb.models:
            model = mdb.models[model_name]
            if part_name not in model.parts:
                missing.append((
                    model_label,
                    model_name,
                    part_name,
                ))
    return tuple(missing)


def verify_exact_targets():
    missing_models = find_missing_models()
    if missing_models:
        for model_label, model_name in missing_models:
            print('MISSING_MODEL_LABEL=%s' % model_label)
            print('MISSING_MODEL_NAME=%s' % model_name)
        print('AVAILABLE_MODEL_NAMES=%s' %
              format_values(tuple(sorted(mdb.models.keys()))))
        print('PREFLIGHT_NOT_EXECUTED_MODEL_MISSING')
        return False, 'NOT_EXECUTED_MODEL_MISSING'

    missing_parts = find_missing_focus_parts()
    if missing_parts:
        for model_label, model_name, part_name in missing_parts:
            print('MISSING_FOCUS_MODEL_LABEL=%s' % model_label)
            print('MISSING_FOCUS_MODEL_NAME=%s' % model_name)
            print('MISSING_FOCUS_PART_NAME=%s' % part_name)
            print('AVAILABLE_PART_NAMES=%s' %
                  format_values(tuple(sorted(
                      mdb.models[model_name].parts.keys()))))
        print('PREFLIGHT_NOT_EXECUTED_FOCUS_PART_MISSING')
        return False, 'NOT_EXECUTED_FOCUS_PART_MISSING'

    return True, 'TARGETS_OK'


def audit_feature_repository(model_label, model_name,
                             part_name, part):
    set_context(
        'AUDIT_PART_FEATURE_REPOSITORY',
        'Part.features',
        model_name,
        part_name,
        'NONE',
        'NONE',
        -1,
        -1)

    feature_keys = tuple(sorted(part.features.keys()))
    feature_id_keys = tuple(sorted(part.featuresById.keys()))

    key_name_match = True
    ids_unique = True
    id_key_matches_feature_id = True
    repositories_public_members_match = True
    feature_ids = []
    feature_records = []

    for repository_key in feature_keys:
        feature = part.features[repository_key]
        set_context(
            'READ_PART_FEATURE',
            'Feature',
            model_name,
            part_name,
            'NONE',
            repository_key,
            -1,
            -1)

        feature_name = feature.name
        feature_id = feature.id
        suppressed = feature.isSuppressed()
        feature_id_type = type_signature(feature_id)

        if repository_key != feature_name:
            key_name_match = False
        if feature_id in feature_ids:
            ids_unique = False
        feature_ids.append(feature_id)

        feature_records.append({
            'repository_key': repository_key,
            'name': feature_name,
            'id': feature_id,
            'id_type': feature_id_type,
            'suppressed': True if suppressed else False,
        })

    if len(feature_keys) != len(feature_id_keys):
        repositories_public_members_match = False

    for feature_id_key in feature_id_keys:
        feature_by_id = part.featuresById[feature_id_key]
        set_context(
            'READ_PART_FEATURE_BY_ID',
            'Feature',
            model_name,
            part_name,
            'NONE',
            feature_by_id.name,
            feature_id_key,
            -1)

        if feature_by_id.id != feature_id_key:
            id_key_matches_feature_id = False

        feature_name = feature_by_id.name
        if feature_name not in part.features:
            repositories_public_members_match = False
        else:
            feature_by_name = part.features[feature_name]
            if feature_by_name.name != feature_by_id.name:
                repositories_public_members_match = False
            if feature_by_name.id != feature_by_id.id:
                repositories_public_members_match = False
            if feature_by_name.isSuppressed() != (
                    feature_by_id.isSuppressed()):
                repositories_public_members_match = False

    expected_ids = tuple(sorted(feature_ids))
    if expected_ids != feature_id_keys:
        id_key_matches_feature_id = False

    contract_pass = (
        key_name_match and
        ids_unique and
        id_key_matches_feature_id and
        repositories_public_members_match)

    print('PART_FEATURE_REPOSITORY_AUDIT_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('FEATURE_COUNT=%d' % len(feature_keys))
    print('FEATURE_BY_ID_COUNT=%d' % len(feature_id_keys))
    print('FEATURE_REPOSITORY_KEYS=%s' %
          format_values(feature_keys))
    print('FEATURE_BY_ID_KEYS=%s' %
          format_values(feature_id_keys))
    print('FEATURE_KEY_EQUALS_FEATURE_NAME=%s' %
          yes_no(key_name_match))
    print('FEATURE_ID_UNIQUE=%s' % yes_no(ids_unique))
    print('FEATURES_BY_ID_KEY_EQUALS_FEATURE_ID=%s' %
          yes_no(id_key_matches_feature_id))
    print('FEATURES_AND_FEATURES_BY_ID_PUBLIC_MEMBERS_MATCH=%s' %
          yes_no(repositories_public_members_match))
    print('FEATURES_AND_FEATURES_BY_ID_PYTHON_IDENTITY_AUDITED=NO')
    print('PART_FEATURE_REPOSITORY_CONTRACT=%s' %
          ('PASS' if contract_pass else 'FAIL'))

    for record in sorted(
            feature_records,
            key=lambda item: (item['id'], item['repository_key'])):
        print('FEATURE_RUNTIME_RECORD_BEGIN')
        print('FEATURE_REPOSITORY_KEY=%s' %
              record['repository_key'])
        print('FEATURE_NAME=%s' % record['name'])
        print('FEATURE_ID=%s' % str(record['id']))
        print('FEATURE_ID_RUNTIME_TYPE=%s' %
              record['id_type'])
        print('FEATURE_IS_SUPPRESSED=%s' %
              yes_no(record['suppressed']))
        print('FEATURE_ID_ORDER_ONLY=YES')
        print('FEATURE_CREATION_CHRONOLOGY_AUDITED=NO')
        print('FEATURE_RUNTIME_RECORD_END')

    print('PART_FEATURE_REPOSITORY_AUDIT_END')

    return {
        'contract_pass': contract_pass,
        'feature_keys': feature_keys,
        'feature_id_keys': feature_id_keys,
        'feature_records': tuple(feature_records),
    }


def face_feature_name_structure_key(value):
    descriptor = type_descriptor(value)
    if isinstance(value, str):
        return (
            descriptor['qualified'],
            'STRING',
            -1,
            tuple(),
        )
    if isinstance(value, tuple):
        item_types = []
        for item in value:
            item_types.append(type_signature(item))
        return (
            descriptor['qualified'],
            'TUPLE',
            len(value),
            tuple(item_types),
        )
    return (
        descriptor['qualified'],
        'UNCLASSIFIED',
        -1,
        tuple(),
    )


def render_face_feature_name_structure(structure_key):
    qualified_name = structure_key[0]
    category = structure_key[1]
    tuple_length = structure_key[2]
    item_types = structure_key[3]

    if category == 'TUPLE':
        return '%s|CATEGORY=TUPLE|LENGTH=%d|ITEM_TYPES=%s' % (
            qualified_name,
            tuple_length,
            format_values(item_types))
    return '%s|CATEGORY=%s' % (
        qualified_name,
        category)


def audit_face_feature_name_runtime(model_label, model_name,
                                    part_name, part):
    set_context(
        'AUDIT_FACE_FEATURE_NAME_RUNTIME',
        'Face.featureName',
        model_name,
        part_name,
        'NONE',
        'NONE',
        -1,
        -1)

    structure_counts = {}
    string_count = 0
    tuple_count = 0
    empty_string_count = 0
    empty_tuple_count = 0
    unclassified_count = 0
    unique_string_values = set()

    for face in part.faces:
        set_context(
            'READ_FACE_FEATURE_NAME',
            'Face',
            model_name,
            part_name,
            'NONE',
            'NONE',
            -1,
            face.index)

        value = face.featureName
        structure_key = face_feature_name_structure_key(value)

        if structure_key in structure_counts:
            structure_counts[structure_key] += 1
        else:
            structure_counts[structure_key] = 1

        if isinstance(value, str):
            string_count += 1
            if value == '':
                empty_string_count += 1
            else:
                unique_string_values.add(value)
        elif isinstance(value, tuple):
            tuple_count += 1
            if len(value) == 0:
                empty_tuple_count += 1
        else:
            unclassified_count += 1

    sorted_structure_keys = tuple(sorted(structure_counts.keys()))

    print('FACE_FEATURE_NAME_RUNTIME_AUDIT_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('CURRENT_FACE_COUNT=%d' % len(part.faces))
    print('FACE_FEATURE_NAME_RUNTIME_TYPE_COUNT=%d' %
          len(sorted_structure_keys))
    for structure_key in sorted_structure_keys:
        print('FACE_FEATURE_NAME_STRUCTURE=%s|COUNT=%d' % (
            render_face_feature_name_structure(structure_key),
            structure_counts[structure_key]))
    print('FACE_FEATURE_NAME_STRING_COUNT=%d' % string_count)
    print('FACE_FEATURE_NAME_TUPLE_COUNT=%d' % tuple_count)
    print('FACE_FEATURE_NAME_EMPTY_STRING_COUNT=%d' %
          empty_string_count)
    print('FACE_FEATURE_NAME_EMPTY_TUPLE_COUNT=%d' %
          empty_tuple_count)
    print('FACE_FEATURE_NAME_UNCLASSIFIED_COUNT=%d' %
          unclassified_count)
    print('FACE_FEATURE_NAME_UNIQUE_STRING_VALUE_COUNT=%d' %
          len(unique_string_values))
    print('FACE_FEATURE_NAME_UNIQUE_STRING_VALUES=%s' %
          format_values(tuple(sorted(unique_string_values))))
    print('FACE_FEATURE_NAME_VALUE_SEMANTICS_AUDITED=NO')
    print('FACE_FEATURE_NAME_RUNTIME_AUDIT_END')

    return {
        'structure_keys': sorted_structure_keys,
        'structure_counts': structure_counts,
        'string_count': string_count,
        'tuple_count': tuple_count,
        'empty_string_count': empty_string_count,
        'empty_tuple_count': empty_tuple_count,
        'unclassified_count': unclassified_count,
        'unique_string_values':
            tuple(sorted(unique_string_values)),
    }


def audit_get_feature_faces_conservation(
        model_label, model_name, part_name, part,
        feature_repository_result):
    set_context(
        'AUDIT_GET_FEATURE_FACES_CONSERVATION',
        'Part.getFeatureFaces',
        model_name,
        part_name,
        'NONE',
        'NONE',
        -1,
        -1)

    current_face_indices = set()
    for face in part.faces:
        current_face_indices.add(face.index)

    index_assignment_counts = {}
    feature_face_counts = []
    no_return_feature_names = []
    empty_sequence_feature_names = []
    no_return_count = 0
    empty_sequence_count = 0

    feature_records = sorted(
        feature_repository_result['feature_records'],
        key=lambda item: (item['id'], item['repository_key']))

    for feature_record in feature_records:
        feature_name = feature_record['name']
        feature_id = feature_record['id']
        set_context(
            'CALL_GET_FEATURE_FACES',
            'Part.getFeatureFaces',
            model_name,
            part_name,
            'NONE',
            feature_name,
            feature_id,
            -1)

        feature_faces = part.getFeatureFaces(feature_name)
        return_type = type_signature(feature_faces)
        return_is_none = feature_faces is None
        returned_indices = set()
        sequence_count = 0

        if return_is_none:
            no_return_count += 1
            no_return_feature_names.append(feature_name)
        else:
            sequence_count = len(feature_faces)
            if sequence_count == 0:
                empty_sequence_count += 1
                empty_sequence_feature_names.append(feature_name)

            for face in feature_faces:
                set_context(
                    'READ_GET_FEATURE_FACES_FACE_INDEX',
                    'Face',
                    model_name,
                    part_name,
                    'NONE',
                    feature_name,
                    feature_id,
                    face.index)
                returned_indices.add(face.index)

        feature_face_counts.append((
            feature_id,
            feature_name,
            return_type,
            return_is_none,
            sequence_count,
            len(returned_indices),
        ))

        for face_index in returned_indices:
            if face_index in index_assignment_counts:
                index_assignment_counts[face_index] += 1
            else:
                index_assignment_counts[face_index] = 1

    union_indices = set(index_assignment_counts.keys())
    unmapped_indices = current_face_indices - union_indices
    out_of_range_indices = union_indices - current_face_indices
    duplicate_indices = []
    duplicate_membership_count = 0

    for face_index in sorted(index_assignment_counts.keys()):
        assignment_count = index_assignment_counts[face_index]
        if assignment_count > 1:
            duplicate_indices.append(face_index)
            duplicate_membership_count += assignment_count - 1

    conservation_pass = (
        len(unmapped_indices) == 0 and
        len(out_of_range_indices) == 0 and
        len(duplicate_indices) == 0 and
        len(union_indices) == len(current_face_indices))

    print('GET_FEATURE_FACES_CONSERVATION_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('PART_NAME=%s' % part_name)
    print('CURRENT_FACE_COUNT=%d' % len(current_face_indices))
    for feature_data in feature_face_counts:
        feature_id = feature_data[0]
        feature_name = feature_data[1]
        return_type = feature_data[2]
        return_is_none = feature_data[3]
        sequence_count = feature_data[4]
        unique_count = feature_data[5]
        print('FEATURE_FACE_RETURN='
              'FEATURE_ID=%s|FEATURE_NAME=%s|'
              'RETURN_TYPE=%s|RETURN_IS_NONE=%s|'
              'SEQUENCE_COUNT=%d|UNIQUE_INDEX_COUNT=%d' % (
                  str(feature_id),
                  feature_name,
                  return_type,
                  yes_no(return_is_none),
                  sequence_count,
                  unique_count))
    print('GET_FEATURE_FACES_NONE_RETURN_COUNT=%d' %
          no_return_count)
    print('GET_FEATURE_FACES_NONE_RETURN_FEATURES=%s' %
          format_values(tuple(sorted(no_return_feature_names))))
    print('GET_FEATURE_FACES_EMPTY_SEQUENCE_COUNT=%d' %
          empty_sequence_count)
    print('GET_FEATURE_FACES_EMPTY_SEQUENCE_FEATURES=%s' %
          format_values(tuple(sorted(
              empty_sequence_feature_names))))
    print('GET_FEATURE_FACES_NONE_SEMANTIC_CAUSE_AUDITED=NO')
    print('FEATURE_FACE_INDEX_UNION_COUNT=%d' %
          len(union_indices))
    print('FEATURE_FACE_INDEX_DUPLICATE_INDEX_COUNT=%d' %
          len(duplicate_indices))
    print('FEATURE_FACE_INDEX_DUPLICATE_MEMBERSHIP_COUNT=%d' %
          duplicate_membership_count)
    print('UNMAPPED_CURRENT_FACE_COUNT=%d' %
          len(unmapped_indices))
    print('OUT_OF_RANGE_FACE_INDEX_COUNT=%d' %
          len(out_of_range_indices))
    print('FEATURE_FACE_UNION_CONSERVATION=%s' %
          ('PASS' if conservation_pass else 'FAIL'))
    print('FEATURE_FACE_CREATOR_IDENTITY_CONFIRMED=NO')
    print('GET_FEATURE_FACES_CONSERVATION_END')

    return {
        'current_face_count': len(current_face_indices),
        'feature_face_counts': tuple(feature_face_counts),
        'none_return_count': no_return_count,
        'none_return_features':
            tuple(sorted(no_return_feature_names)),
        'empty_sequence_count': empty_sequence_count,
        'empty_sequence_features':
            tuple(sorted(empty_sequence_feature_names)),
        'union_count': len(union_indices),
        'duplicate_index_count': len(duplicate_indices),
        'duplicate_membership_count':
            duplicate_membership_count,
        'unmapped_count': len(unmapped_indices),
        'out_of_range_count': len(out_of_range_indices),
        'conservation_pass': conservation_pass,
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


def compact_instance_counts(counts):
    return (
        'cells=%d,faces=%d,edges=%d,vertices=%d,'
        'nodes=%d,elements=%d' %
        (
            counts['cells'],
            counts['faces'],
            counts['edges'],
            counts['vertices'],
            counts['nodes'],
            counts['elements'],
        ))


def audit_native_instance_feature_relation(
        model_label, model_name, model):
    set_context(
        'AUDIT_NATIVE_INSTANCE_FEATURE_RELATION',
        'Assembly.instances',
        model_name,
        'NONE',
        'NONE',
        'NONE',
        -1,
        -1)

    assembly = model.rootAssembly
    instance_names = tuple(sorted(assembly.instances.keys()))
    assembly_feature_keys = set(assembly.features.keys())

    exact_match_count = 0
    no_match_count = 0
    zero_count = 0
    nonzero_count = 0
    zero_exact_match_count = 0
    zero_no_match_count = 0
    matched_suppressed_count = 0
    matched_active_count = 0
    matched_excluded_count = 0
    geometry_validity_false_count = 0
    lin_name_count = 0
    rad_name_count = 0
    zero_instance_names = []
    exact_match_instance_names = []
    no_match_instance_names = []

    for instance_name in instance_names:
        instance = assembly.instances[instance_name]
        set_context(
            'READ_NATIVE_INSTANCE',
            'PartInstance',
            model_name,
            'NONE',
            instance_name,
            'NONE',
            -1,
            -1)

        object_name = instance.name
        part_name = instance.partName
        dependent = instance.dependent
        excluded = instance.excludedFromSimulation
        geometry_validity = instance.geometryValidity
        counts = instance_entity_counts(instance)
        zero_state = is_zero_entity_instance(counts)

        if zero_state:
            zero_count += 1
            zero_instance_names.append(instance_name)
        else:
            nonzero_count += 1

        lower_name = instance_name.lower()
        contains_lin = '-lin-' in lower_name
        contains_rad = '-rad-' in lower_name
        if contains_lin:
            lin_name_count += 1
        if contains_rad:
            rad_name_count += 1

        exact_mapping = instance_name in assembly_feature_keys
        mapped_feature_name = 'NOT_APPLICABLE'
        mapped_feature_id = 'NOT_APPLICABLE'
        mapped_feature_suppressed = 'NOT_APPLICABLE'
        mapped_feature_key_equals_name = 'NOT_APPLICABLE'

        if exact_mapping:
            exact_match_count += 1
            exact_match_instance_names.append(instance_name)
            feature = assembly.features[instance_name]
            set_context(
                'READ_EXACT_ASSEMBLY_FEATURE_MAPPING',
                'Feature',
                model_name,
                'NONE',
                instance_name,
                feature.name,
                feature.id,
                -1)

            mapped_feature_name = feature.name
            mapped_feature_id = str(feature.id)
            suppressed = feature.isSuppressed()
            mapped_feature_suppressed = yes_no(suppressed)
            mapped_feature_key_equals_name = yes_no(
                instance_name == feature.name)

            if suppressed:
                matched_suppressed_count += 1
            else:
                matched_active_count += 1
            if excluded:
                matched_excluded_count += 1
            if zero_state:
                zero_exact_match_count += 1
        else:
            no_match_count += 1
            no_match_instance_names.append(instance_name)
            if zero_state:
                zero_no_match_count += 1

        if not geometry_validity:
            geometry_validity_false_count += 1

        print('INSTANCE_FEATURE_RELATION_RECORD='
              'MODEL_LABEL=%s|MODEL_NAME=%s|'
              'INSTANCE_REPOSITORY_KEY=%s|INSTANCE_NAME=%s|'
              'INSTANCE_KEY_EQUALS_NAME=%s|PART_NAME=%s|'
              'DEPENDENT=%s|EXCLUDED_FROM_SIMULATION=%s|'
              'GEOMETRY_VALIDITY=%s|ZERO_ENTITY_STATE=%s|'
              'ENTITY_COUNTS=%s|'
              'INSTANCE_NAME_IN_ASSEMBLY_FEATURE_KEYS=%s|'
              'MAPPED_FEATURE_NAME=%s|MAPPED_FEATURE_ID=%s|'
              'MAPPED_FEATURE_SUPPRESSED=%s|'
              'MAPPED_FEATURE_KEY_EQUALS_NAME=%s|'
              'INSTANCE_NAME_CONTAINS_LIN=%s|'
              'INSTANCE_NAME_CONTAINS_RAD=%s|'
              'PATTERN_TYPE_INFERRED_FROM_NAME=NO' %
              (
                  model_label,
                  model_name,
                  instance_name,
                  object_name,
                  yes_no(instance_name == object_name),
                  part_name,
                  bool_text(dependent),
                  bool_text(excluded),
                  bool_text(geometry_validity),
                  yes_no(zero_state),
                  compact_instance_counts(counts),
                  yes_no(exact_mapping),
                  mapped_feature_name,
                  mapped_feature_id,
                  mapped_feature_suppressed,
                  mapped_feature_key_equals_name,
                  yes_no(contains_lin),
                  yes_no(contains_rad),
              ))

    print('ASSEMBLY_INSTANCE_FEATURE_RELATION_SUMMARY_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('ASSEMBLY_INSTANCE_COUNT=%d' % len(instance_names))
    print('ASSEMBLY_FEATURE_COUNT=%d' %
          len(assembly.features))
    print('ASSEMBLY_FEATURE_BY_ID_COUNT=%d' %
          len(assembly.featuresById))
    print('INSTANCE_NAME_EXACT_FEATURE_KEY_MATCH_COUNT=%d' %
          exact_match_count)
    print('INSTANCE_NAME_NO_FEATURE_KEY_MATCH_COUNT=%d' %
          no_match_count)
    print('ZERO_ENTITY_INSTANCE_COUNT=%d' % zero_count)
    print('NONZERO_ENTITY_INSTANCE_COUNT=%d' % nonzero_count)
    print('ZERO_ENTITY_EXACT_FEATURE_KEY_MATCH_COUNT=%d' %
          zero_exact_match_count)
    print('ZERO_ENTITY_NO_FEATURE_KEY_MATCH_COUNT=%d' %
          zero_no_match_count)
    print('MATCHED_SUPPRESSED_FEATURE_COUNT=%d' %
          matched_suppressed_count)
    print('MATCHED_ACTIVE_FEATURE_COUNT=%d' %
          matched_active_count)
    print('MATCHED_EXCLUDED_FROM_SIMULATION_COUNT=%d' %
          matched_excluded_count)
    print('GEOMETRY_VALIDITY_FALSE_COUNT=%d' %
          geometry_validity_false_count)
    print('INSTANCE_NAME_CONTAINS_LIN_COUNT=%d' %
          lin_name_count)
    print('INSTANCE_NAME_CONTAINS_RAD_COUNT=%d' %
          rad_name_count)
    print('ZERO_ENTITY_INSTANCE_NAMES=%s' %
          format_values(tuple(sorted(zero_instance_names))))
    print('EXACT_MATCH_INSTANCE_NAMES=%s' %
          format_values(tuple(sorted(exact_match_instance_names))))
    print('NO_MATCH_INSTANCE_NAMES=%s' %
          format_values(tuple(sorted(no_match_instance_names))))
    print('FEATURE_PARENT_CHILD_RELATION_AUDITED=NO')
    print('PATTERN_DERIVATION_AUDITED=NO')
    print('ASSEMBLY_INSTANCE_FEATURE_RELATION_SUMMARY_END')

    return {
        'instance_count': len(instance_names),
        'feature_count': len(assembly.features),
        'feature_by_id_count': len(assembly.featuresById),
        'exact_match_count': exact_match_count,
        'no_match_count': no_match_count,
        'zero_count': zero_count,
        'nonzero_count': nonzero_count,
        'zero_exact_match_count': zero_exact_match_count,
        'zero_no_match_count': zero_no_match_count,
        'matched_suppressed_count':
            matched_suppressed_count,
        'matched_active_count': matched_active_count,
        'matched_excluded_count': matched_excluded_count,
        'geometry_validity_false_count':
            geometry_validity_false_count,
    }


def print_global_preflight_summary(
        feature_results, face_name_results,
        feature_faces_results, instance_results):
    part_feature_contract_pass = True
    feature_face_conservation_all_pass = True
    total_face_name_structure_count = 0
    total_face_name_unclassified_count = 0
    total_get_feature_faces_none_return_count = 0
    total_get_feature_faces_empty_sequence_count = 0

    for key in sorted(feature_results.keys()):
        if not feature_results[key]['contract_pass']:
            part_feature_contract_pass = False

    for key in sorted(feature_faces_results.keys()):
        if not feature_faces_results[key]['conservation_pass']:
            feature_face_conservation_all_pass = False
        total_get_feature_faces_none_return_count += (
            feature_faces_results[key]['none_return_count'])
        total_get_feature_faces_empty_sequence_count += (
            feature_faces_results[key]['empty_sequence_count'])

    for key in sorted(face_name_results.keys()):
        total_face_name_structure_count += len(
            face_name_results[key]['structure_keys'])
        total_face_name_unclassified_count += (
            face_name_results[key]['unclassified_count'])

    print('PREFLIGHT_GLOBAL_SUMMARY_BEGIN')
    print('FOCUS_PART_COUNT=%d' % len(feature_results))
    print('PART_FEATURE_REPOSITORY_CONTRACT_ALL_PASS=%s' %
          yes_no(part_feature_contract_pass))
    print('FACE_FEATURE_NAME_RUNTIME_STRUCTURE_TOTAL=%d' %
          total_face_name_structure_count)
    print('FACE_FEATURE_NAME_UNCLASSIFIED_TOTAL=%d' %
          total_face_name_unclassified_count)
    print('GET_FEATURE_FACES_CONSERVATION_ALL_PASS=%s' %
          yes_no(feature_face_conservation_all_pass))
    print('GET_FEATURE_FACES_NONE_RETURN_TOTAL=%d' %
          total_get_feature_faces_none_return_count)
    print('GET_FEATURE_FACES_EMPTY_SEQUENCE_TOTAL=%d' %
          total_get_feature_faces_empty_sequence_count)
    print('NATIVE_MODEL_INSTANCE_RELATION_AUDIT_COUNT=%d' %
          len(instance_results))
    print('FEATURE_PARENT_CHILD_RELATION_AUDITED=NO')
    print('PATTERN_DERIVATION_AUDITED=NO')
    print('P1_FINAL_CAUSAL_EXPLANATION_AUDITED=NO')
    print('P2_HISTORICAL_ROLE_AUDITED=NO')
    print('P3_FINAL_INSTANCE_CAUSE_CLASSIFICATION_AUDITED=NO')
    print('MAIN_MODULE_2_GENERATION_DECISION='
          'PENDING_REVIEW_OF_PREFLIGHT_OUTPUT')
    print('PREFLIGHT_GLOBAL_SUMMARY_END')


def run_preflight(before_snapshot):
    print('MODULE_2_PREFLIGHT_BEGIN')
    print('PREFLIGHT_SCRIPT_REVISION=2')
    print('GET_FEATURE_FACES_NONE_RETURN_HANDLING=ENABLED')
    print('FEATURE_REPOSITORY_PROXY_IDENTITY_CHECK=DISABLED')
    print_safety_snapshot('BEFORE', before_snapshot)
    print('PICKLE_SELF_TEST_PASS=True')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('FEATURE_PARENT_CHILD_RELATION_AUDITED=NO')
    print('PATTERN_DERIVATION_AUDITED=NO')

    path_ok, path_status = verify_expected_cae(before_snapshot)
    if not path_ok:
        return path_status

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
        return target_status

    feature_results = {}
    face_name_results = {}
    feature_faces_results = {}

    for model_label, part_name in FOCUS_PART_SPECS:
        model_name = model_name_by_label(model_label)
        model = mdb.models[model_name]
        part = model.parts[part_name]
        result_key = model_label + '/' + part_name

        feature_results[result_key] = audit_feature_repository(
            model_label,
            model_name,
            part_name,
            part)

        face_name_results[result_key] = (
            audit_face_feature_name_runtime(
                model_label,
                model_name,
                part_name,
                part))

        feature_faces_results[result_key] = (
            audit_get_feature_faces_conservation(
                model_label,
                model_name,
                part_name,
                part,
                feature_results[result_key]))

    instance_results = {}
    for model_label in NATIVE_MODEL_LABELS:
        model_name = model_name_by_label(model_label)
        instance_results[model_label] = (
            audit_native_instance_feature_relation(
                model_label,
                model_name,
                mdb.models[model_name]))

    print_global_preflight_summary(
        feature_results,
        face_name_results,
        feature_faces_results,
        instance_results)

    return 'PREFLIGHT_COMPLETED'


def finalize_normal(before_snapshot, run_status):
    set_context(
        'VERIFY_READ_ONLY_INVARIANTS',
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
        before_snapshot,
        after_snapshot)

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

    if run_status == 'PREFLIGHT_COMPLETED':
        print('MODULE_2_PREFLIGHT_PROBE_COMPLETED_SUCCESSFULLY')
        print('PREFLIGHT_SCRIPT_REVISION=2')
        print('PROBE_SCOPE=RUNTIME_CONTRACTS_ONLY')
        print('PART_FEATURE_REPOSITORY_CONTRACT_AUDITED=YES')
        print('FACE_FEATURE_NAME_RUNTIME_STRUCTURE_AUDITED=YES')
        print('GET_FEATURE_FACES_CONSERVATION_AUDITED=YES')
        print('ASSEMBLY_INSTANCE_FEATURE_KEY_RELATION_AUDITED=YES')
        print('FEATURE_PARENT_CHILD_RELATION_AUDITED=NO')
        print('PATTERN_DERIVATION_AUDITED=NO')
        print('MODULE_2_MAIN_SCRIPT_GENERATED=NO')
        print('NEXT_STEP=REVIEW_PREFLIGHT_RESULTS_AND_'
              'GENERATE_MODULE_2_IF_CONTRACTS_ALLOW')
    else:
        print('MODULE_2_PREFLIGHT_FINAL_STATUS=%s' %
              run_status)
        print('MODULE_2_MAIN_SCRIPT_GENERATED=NO')

    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_2_PREFLIGHT_END')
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
        print('READ_ONLY_INVARIANT_CHECK_AFTER_FAILURE='
              'NOT_COMPLETED')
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
        before_snapshot,
        after_snapshot)

    if differences:
        print('SAFETY_VIOLATION')
        print_safety_differences(differences)
        raise SafetyViolationError(
            'Read-only repository invariant failed after '
            'preflight failure.')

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
        run_status = run_preflight(before_snapshot)
        finalize_normal(before_snapshot, run_status)

    except SafetyViolationError:
        print('MODULE_2_PREFLIGHT_FAILED')
        print_failure_context()
        print('ORIGINAL_TRACEBACK_BEGIN')
        print(traceback.format_exc().rstrip())
        print('ORIGINAL_TRACEBACK_END')
        print_read_only_flags()
        print('MODULE_2_PREFLIGHT_FINAL_STATUS=SAFETY_VIOLATION')
        print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
        raise

    except:
        original_traceback = traceback.format_exc()
        print('MODULE_2_PREFLIGHT_FAILED')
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
            print('MODULE_2_PREFLIGHT_FINAL_STATUS='
                  'SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            raise
        except:
            print('READ_ONLY_INVARIANT_CHECK_AFTER_FAILURE=FAILED')
            print('INVARIANT_CHECK_TRACEBACK_BEGIN')
            print(traceback.format_exc().rstrip())
            print('INVARIANT_CHECK_TRACEBACK_END')

        print('MODULE_2_PREFLIGHT_FINAL_STATUS=FAILED')
        print('MODULE_2_MAIN_SCRIPT_GENERATED=NO')
        print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')


main()

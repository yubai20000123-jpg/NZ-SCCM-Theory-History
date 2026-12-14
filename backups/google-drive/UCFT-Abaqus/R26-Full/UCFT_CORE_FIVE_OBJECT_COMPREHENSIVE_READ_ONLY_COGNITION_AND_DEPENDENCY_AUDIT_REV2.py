# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import (
    SIZE,
    DEFAULT_SIZE,
    DEVIATION_FACTOR,
    MIN_SIZE_FACTOR,
)
import hashlib
import math
import os
import traceback


SCRIPT_NAME = (
    'UCFT_CORE_FIVE_OBJECT_COMPREHENSIVE_READ_ONLY_'
    'COGNITION_AND_DEPENDENCY_AUDIT_REV2.py'
)
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_CORE_AUDIT_R2_NATIVE_ABAQUS_REPOSITORY_KEYS_'
    'FIVE_OBJECTS_FULL_DEPENDENCY_GRAPH_AND_'
    'DEPRECATED_DB_BOUNDARY_REFERENCE_ONLY'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

MODEL_TARGETS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        'NATIVE_BODY_AND_LEGACY_BOUNDARY_REFERENCE',
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        'NATIVE_BODY_AND_LEGACY_BOUNDARY_REFERENCE',
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        'GS_ANALYSIS_REFERENCE',
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        'GS_ANALYSIS_REFERENCE',
    ),
)

CORE_CANONICAL_KEYS = (
    'CORE_UHPC',
    'STEEL_SHELL_WITH_PBL',
    'PIN',
    'PIN_SHELL_CONNECTOR',
    'GS_UNIT',
)

MANDATORY_BODY_KEYS = (
    'CORE_UHPC',
    'STEEL_SHELL_WITH_PBL',
    'PIN',
    'PIN_SHELL_CONNECTOR',
)

DEPRECATED_PART_KEYS = (
    'LEGACY_DB',
    'LEGACY_DB_JIAO',
)

KNOWN_GS_PART_NAMES = (
    'GS_SHELL_PART_V23',
)

KNOWN_GS_INSTANCE_NAMES = (
    'GS_LOAD-1',
    'GS_FIX-1',
)

KNOWN_GS_RP_SET_NAMES = (
    'RP_LOAD_GS',
    'RP_FIX_GS',
)

KNOWN_LEGACY_RP_SET_NAMES = (
    'RP1',
    'RP2',
)

KNOWN_GS_CONSTRAINT_NAMES = (
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
    'COUP_RP_LOAD_TO_GS_MIDLINE',
    'COUP_RP_FIX_TO_GS_MIDLINE',
)

PRIOR_LOCKED_FINDINGS = (
    (
        'CORE_PARTS',
        'c-c;c-s-shell;Part-25;Part-27;GS',
    ),
    (
        'CORE_UHPC_PART',
        'c-c_OR_C-C',
    ),
    (
        'STEEL_SHELL_PART',
        'c-s-shell_OR_C-S-SHELL',
    ),
    (
        'STEEL_SHELL_PBL_RELATION',
        'PBL_STIFFENERS_INCLUDED_IN_STEEL_SHELL_PART',
    ),
    (
        'PBL_HOLE_CONTRACT',
        'NO_HOLES',
    ),
    (
        'PIN_PART',
        'Part-27_OR_PART-27|ROUND_BAR',
    ),
    (
        'PIN_SHELL_CONNECTOR_PART',
        'Part-25_OR_PART-25|FORK_WITH_HOLE',
    ),
    (
        'DEPRECATED_PARTS',
        'DB;DB-Jiao',
    ),
    (
        'DEPRECATED_PART_ROLE',
        'GS_POSITION_AND_LOADING_BOUNDARY_REFERENCE_ONLY',
    ),
    (
        'T120_NATIVE_CORE_INSTANCES',
        '30_ACTIVE_INSTANCES_IN_LEGACY_NATIVE_ASSEMBLY',
    ),
    (
        'T120_NATIVE_REFERENCE_POINTS',
        '2_REFERENCE_POINTS_AND_5_ALIAS_SETS_ALREADY_AUDITED',
    ),
    (
        'SOURCE_SURFACE_PRIOR_FINDING',
        '112_GEOMETRY_FACE_SURFACES_AND_2_GEOMETRY_EDGE_SURFACES',
    ),
    (
        'SOURCE_SET_PRIOR_FINDING',
        'C_AND_PBL_POSTMESH_ELEMENT_SETS;C-S-1_AND_C-S-2_PREMESH_EDGE_SETS',
    ),
    (
        'GS_REPLACEMENT_PRIOR_FINDING',
        'DB_AND_DB-JIAO_REMOVABLE_WHEN_GS_LOAD_AND_GS_FIX_ARE_PRESENT',
    ),
)

MAX_SEQUENCE_PREVIEW = 8
MAX_ERROR_PREVIEW = 80
COORDINATE_PRINT_DIGITS = 12

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MODEL_LABEL = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_OBJECT_KIND = 'NONE'
CURRENT_OBJECT_NAME = 'NONE'
CURRENT_MEMBER = 'NONE'

MEMBER_FAILURES = []
AUDIT_WARNINGS = []
AUDIT_FATALS = []


try:
    TEXT_TYPE = unicode
except NameError:
    TEXT_TYPE = str


class CoreAuditFatalError(Exception):
    pass


def set_context(
        stage,
        model_label,
        model_name,
        object_kind,
        object_name,
        member):

    global CURRENT_STAGE
    global CURRENT_MODEL_LABEL
    global CURRENT_MODEL_NAME
    global CURRENT_OBJECT_KIND
    global CURRENT_OBJECT_NAME
    global CURRENT_MEMBER

    CURRENT_STAGE = stage
    CURRENT_MODEL_LABEL = model_label
    CURRENT_MODEL_NAME = model_name
    CURRENT_OBJECT_KIND = object_kind
    CURRENT_OBJECT_NAME = object_name
    CURRENT_MEMBER = member


def text_value(value):
    if value is None:
        return 'NONE'

    try:
        return TEXT_TYPE(value)
    except Exception:
        return '<UNPRINTABLE>'


def ascii_safe(value):
    value = text_value(value)

    try:
        return value.encode(
            'ascii',
            'backslashreplace',
        )
    except Exception:
        return '<ASCII_SAFE_FAILED>'


def one_line(value):
    text = ascii_safe(value)

    try:
        text = text.replace('\r', '\\r')
        text = text.replace('\n', '\\n')
        text = text.replace('|', '/')
    except Exception:
        return '<ONE_LINE_FAILED>'

    return text


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def type_name(value):
    if value is None:
        return 'NONE'

    try:
        return type(value).__name__
    except Exception:
        return '<TYPE_FAILED>'


def sorted_keys(repository):
    native_keys = []

    try:
        for native_key in repository.keys():
            native_keys.append(native_key)
    except Exception as exc:
        record_member_failure(
            'REPOSITORY_KEYS',
            exc,
        )
        return tuple()

    native_keys.sort()
    return tuple(native_keys)


def normalize_name(value):
    text = text_value(value).upper()
    text = text.replace('_', '-')
    text = text.replace(' ', '')
    return text


def canonical_part_key(part_name):
    normalized = normalize_name(part_name)

    if normalized == 'C-C':
        return 'CORE_UHPC'

    if normalized == 'C-S-SHELL':
        return 'STEEL_SHELL_WITH_PBL'

    if normalized == 'PART-27':
        return 'PIN'

    if normalized == 'PART-25':
        return 'PIN_SHELL_CONNECTOR'

    if normalized == 'DB':
        return 'LEGACY_DB'

    if normalized == 'DB-JIAO':
        return 'LEGACY_DB_JIAO'

    if 'GS' in normalized:
        return 'GS_UNIT'

    return 'OTHER'


def canonical_instance_key(instance_name, part_name):
    part_key = canonical_part_key(part_name)

    if part_key != 'OTHER':
        return part_key

    normalized = normalize_name(instance_name)

    if 'GS-LOAD' in normalized:
        return 'GS_UNIT'

    if 'GS-FIX' in normalized:
        return 'GS_UNIT'

    return 'OTHER'


def rounded_number(value):
    try:
        return (
            ('%.' + str(COORDINATE_PRINT_DIGITS) + 'g') %
            float(value)
        )
    except Exception:
        return one_line(value)


def tuple_text(values):
    output = []

    try:
        for value in values:
            output.append(
                rounded_number(value)
            )
    except Exception:
        return one_line(values)

    return ','.join(output)


def mapping_text(value):
    if value is None:
        return 'NONE'

    if isinstance(value, dict):
        items = []

        keys = list(value.keys())
        keys.sort()

        for key in keys:
            item = value[key]

            if isinstance(
                    item,
                    (tuple, list)):
                item_text = tuple_text(item)
            else:
                item_text = one_line(item)

            items.append(
                '%s:%s' % (
                    one_line(key),
                    item_text,
                )
            )

        return ';'.join(items)

    return one_line(value)


def sha256_text(value):
    data = text_value(value)

    try:
        data = data.encode('utf-8')
    except Exception:
        data = str(data)

    return hashlib.sha256(data).hexdigest()


def record_member_failure(member, exc):
    record = {
        'stage': CURRENT_STAGE,
        'model_label': CURRENT_MODEL_LABEL,
        'model_name': CURRENT_MODEL_NAME,
        'object_kind': CURRENT_OBJECT_KIND,
        'object_name': CURRENT_OBJECT_NAME,
        'member': member,
        'exception_type': type_name(exc),
        'message': one_line(exc),
    }
    MEMBER_FAILURES.append(record)

    print(
        'MEMBER_PROBE_FAILURE='
        'STAGE:%s|MODEL_LABEL:%s|MODEL:%s|'
        'OBJECT_KIND:%s|OBJECT:%s|MEMBER:%s|'
        'EXCEPTION_TYPE:%s|MESSAGE:%s' % (
            record['stage'],
            record['model_label'],
            record['model_name'],
            record['object_kind'],
            record['object_name'],
            record['member'],
            record['exception_type'],
            record['message'],
        )
    )


def record_warning(code, detail):
    record = {
        'code': one_line(code),
        'detail': one_line(detail),
    }
    AUDIT_WARNINGS.append(record)

    print(
        'AUDIT_WARNING=CODE:%s|DETAIL:%s' % (
            record['code'],
            record['detail'],
        )
    )


def record_fatal(code, detail):
    record = {
        'code': one_line(code),
        'detail': one_line(detail),
    }
    AUDIT_FATALS.append(record)

    print(
        'AUDIT_FATAL=CODE:%s|DETAIL:%s' % (
            record['code'],
            record['detail'],
        )
    )


def safe_call(member, function, default_value):
    try:
        return (
            True,
            function(),
        )
    except Exception as exc:
        record_member_failure(
            member,
            exc,
        )
        return (
            False,
            default_value,
        )


def safe_len(member, function):
    success, value = safe_call(
        member,
        function,
        None,
    )

    if not success:
        return (
            False,
            -1,
        )

    try:
        return (
            True,
            len(value),
        )
    except Exception as exc:
        record_member_failure(
            member + '.len',
            exc,
        )
        return (
            False,
            -1,
        )


def repository_count(repository):
    try:
        return len(repository)
    except Exception:
        return -1


def model_repository_snapshot(model):
    return (
        repository_count(model.parts),
        repository_count(model.materials),
        repository_count(model.sections),
        repository_count(model.rootAssembly.instances),
        repository_count(model.rootAssembly.sets),
        repository_count(model.rootAssembly.surfaces),
        repository_count(model.constraints),
        repository_count(model.interactions),
        repository_count(model.interactionProperties),
        repository_count(model.boundaryConditions),
        repository_count(model.loads),
        repository_count(model.steps),
        repository_count(model.fieldOutputRequests),
        repository_count(model.historyOutputRequests),
        repository_count(model.predefinedFields),
        repository_count(model.amplitudes),
    )


def mdb_snapshot():
    model_names = sorted_keys(mdb.models)
    job_names = sorted_keys(mdb.jobs)
    model_records = []

    for model_name in model_names:
        model = mdb.models[model_name]
        model_records.append(
            (
                model_name,
                model_repository_snapshot(model),
            )
        )

    return {
        'pathName': text_value(mdb.pathName),
        'cwd': os.getcwd(),
        'model_names': model_names,
        'job_names': job_names,
        'model_records': tuple(model_records),
    }


def snapshot_equal(left, right):
    return (
        left['pathName'] == right['pathName'] and
        os.path.normcase(
            os.path.normpath(
                left['cwd']
            )
        ) ==
        os.path.normcase(
            os.path.normpath(
                right['cwd']
            )
        ) and
        left['model_names'] ==
        right['model_names'] and
        left['job_names'] ==
        right['job_names'] and
        left['model_records'] ==
        right['model_records']
    )


def native_key_sequence_text(values):
    output = []

    for value in values:
        output.append(
            one_line(value)
        )

    return ';'.join(output)


def sequence_preview(values):
    output = []
    count = 0

    try:
        for value in values:
            if count >= MAX_SEQUENCE_PREVIEW:
                break

            output.append(
                one_line(value)
            )
            count += 1
    except Exception as exc:
        record_member_failure(
            'SEQUENCE_PREVIEW',
            exc,
        )

    return ';'.join(output)


def repository_type_counts(repository):
    counts = {}

    for name in sorted_keys(repository):
        try:
            item = repository[name]
            item_type = type_name(item)

            if item_type not in counts:
                counts[item_type] = 0

            counts[item_type] += 1
        except Exception as exc:
            record_member_failure(
                'REPOSITORY_ITEM_TYPE:%s' %
                name,
                exc,
            )

    keys = list(counts.keys())
    keys.sort()
    output = []

    for key in keys:
        output.append(
            '%s:%d' % (
                key,
                counts[key],
            )
        )

    return ';'.join(output)


def bounding_box_record(function):
    success, bbox = safe_call(
        'getBoundingBox',
        function,
        None,
    )

    if not success:
        return {
            'success': False,
            'low': 'UNRESOLVED',
            'high': 'UNRESOLVED',
        }

    try:
        low = bbox['low']
        high = bbox['high']

        return {
            'success': True,
            'low': tuple_text(low),
            'high': tuple_text(high),
        }
    except Exception as exc:
        record_member_failure(
            'getBoundingBox.content',
            exc,
        )

        return {
            'success': False,
            'low': 'UNRESOLVED',
            'high': 'UNRESOLVED',
        }


def element_type_counts(elements):
    counts = {}

    try:
        for element in elements:
            element_type = text_value(
                element.type
            )

            if element_type not in counts:
                counts[element_type] = 0

            counts[element_type] += 1
    except Exception as exc:
        record_member_failure(
            'elements.type',
            exc,
        )

    keys = list(counts.keys())
    keys.sort()
    output = []

    for key in keys:
        output.append(
            '%s:%d' % (
                key,
                counts[key],
            )
        )

    return ';'.join(output)


def entity_instance_names(entities):
    names = []

    try:
        for entity in entities:
            try:
                instance_name = text_value(
                    entity.instanceName
                )
            except Exception:
                instance_name = 'PART_LEVEL_OR_UNAVAILABLE'

            if instance_name not in names:
                names.append(instance_name)
    except Exception as exc:
        record_member_failure(
            'entity_instance_names',
            exc,
        )

    names.sort()
    return tuple(names)


def entity_count_and_instances(
        member_name,
        function):

    success, entities = safe_call(
        member_name,
        function,
        tuple(),
    )

    if not success:
        return {
            'available': False,
            'count': -1,
            'instances': tuple(),
        }

    try:
        count = len(entities)
    except Exception as exc:
        record_member_failure(
            member_name + '.len',
            exc,
        )
        count = -1

    return {
        'available': True,
        'count': count,
        'instances': entity_instance_names(
            entities
        ),
    }


def region_member_inventory(region):
    inventory = {}

    inventory['vertices'] = (
        entity_count_and_instances(
            'region.vertices',
            lambda: region.vertices,
        )
    )
    inventory['edges'] = (
        entity_count_and_instances(
            'region.edges',
            lambda: region.edges,
        )
    )
    inventory['faces'] = (
        entity_count_and_instances(
            'region.faces',
            lambda: region.faces,
        )
    )
    inventory['cells'] = (
        entity_count_and_instances(
            'region.cells',
            lambda: region.cells,
        )
    )
    inventory['nodes'] = (
        entity_count_and_instances(
            'region.nodes',
            lambda: region.nodes,
        )
    )
    inventory['elements'] = (
        entity_count_and_instances(
            'region.elements',
            lambda: region.elements,
        )
    )

    return inventory


def inventory_instance_union(inventory):
    names = []

    keys = (
        'vertices',
        'edges',
        'faces',
        'cells',
        'nodes',
        'elements',
    )

    for key in keys:
        for name in inventory[key]['instances']:
            if name not in names:
                names.append(name)

    names.sort()
    return tuple(names)


def inventory_count_text(inventory):
    output = []
    keys = (
        'vertices',
        'edges',
        'faces',
        'cells',
        'nodes',
        'elements',
    )

    for key in keys:
        output.append(
            '%s:%d' % (
                key.upper(),
                inventory[key]['count'],
            )
        )

    return ';'.join(output)


def inventory_family(inventory):
    families = []
    keys = (
        'vertices',
        'edges',
        'faces',
        'cells',
        'nodes',
        'elements',
    )

    for key in keys:
        if inventory[key]['count'] > 0:
            families.append(
                key.upper()
            )

    if len(families) == 0:
        return 'EMPTY_OR_UNRESOLVED'

    return '+'.join(families)


def part_name_from_instance(instance):
    success, value = safe_call(
        'instance.partName',
        lambda: instance.partName,
        'UNRESOLVED',
    )

    if success:
        return text_value(value)

    return 'UNRESOLVED'


def instance_dependency_map(model):
    mapping = {}

    for instance_name in sorted_keys(
            model.rootAssembly.instances):
        instance = model.rootAssembly.instances[
            instance_name
        ]
        part_name = part_name_from_instance(
            instance
        )
        mapping[instance_name] = {
            'part_name': part_name,
            'canonical_key':
                canonical_instance_key(
                    instance_name,
                    part_name,
                ),
        }

    return mapping


def core_instance_names(instance_map):
    names = []

    keys = list(instance_map.keys())
    keys.sort()

    for name in keys:
        if instance_map[name][
                'canonical_key'] in (
                    CORE_CANONICAL_KEYS):
            names.append(name)

    return tuple(names)


def deprecated_instance_names(instance_map):
    names = []

    keys = list(instance_map.keys())
    keys.sort()

    for name in keys:
        if instance_map[name][
                'canonical_key'] in (
                    DEPRECATED_PART_KEYS):
            names.append(name)

    return tuple(names)


def region_core_relevance(
        region_inventory,
        instance_map):

    member_instances = inventory_instance_union(
        region_inventory
    )
    canonical_keys = []

    for instance_name in member_instances:
        if instance_name in instance_map:
            key = instance_map[
                instance_name
            ]['canonical_key']
        else:
            key = 'UNRESOLVED_INSTANCE'

        if key not in canonical_keys:
            canonical_keys.append(key)

    canonical_keys.sort()

    relevant = False

    for key in canonical_keys:
        if key in CORE_CANONICAL_KEYS:
            relevant = True

    return {
        'relevant': relevant,
        'member_instances': member_instances,
        'canonical_keys': tuple(
            canonical_keys
        ),
    }


def object_name_relevance(name):
    normalized = normalize_name(name)
    markers = (
        'C-C',
        'C-S-SHELL',
        'PART-25',
        'PART-27',
        'GS',
        'PIN',
        'PBL',
        'RP-LOAD',
        'RP-FIX',
    )

    for marker in markers:
        if marker in normalized:
            return True

    return False


def legacy_boundary_name_relevance(name):
    normalized = normalize_name(name)
    markers = (
        'DB',
        'JIAO',
        'RP1',
        'RP2',
        'PICKEDSET1910',
        'PICKEDSET1912',
        'PICKEDSURF1909',
        'PICKEDSURF1911',
    )

    for marker in markers:
        if marker in normalized:
            return True

    return False


def summarize_object_reference(
        member_name,
        function):

    success, value = safe_call(
        member_name,
        function,
        None,
    )

    if not success:
        return (
            'UNAVAILABLE',
            'UNRESOLVED',
        )

    if value is None:
        return (
            'NONE',
            'NONE',
        )

    value_type = type_name(value)

    if isinstance(value, TEXT_TYPE):
        return (
            value_type,
            one_line(value),
        )

    if isinstance(value, str):
        return (
            value_type,
            one_line(value),
        )

    try:
        inventory = region_member_inventory(
            value
        )
        summary = (
            'FAMILY:%s|COUNTS:%s|INSTANCES:%s' % (
                inventory_family(
                    inventory
                ),
                inventory_count_text(
                    inventory
                ),
                ';'.join(
                    inventory_instance_union(
                        inventory
                    )
                ),
            )
        )

        return (
            value_type,
            summary,
        )
    except Exception as exc:
        record_member_failure(
            member_name + '.regionSummary',
            exc,
        )

    return (
        value_type,
        one_line(value),
    )


def print_object_reference(
        model_label,
        model_name,
        repository_name,
        object_name,
        object_type,
        member_name,
        function):

    set_context(
        'OBJECT_REFERENCE',
        model_label,
        model_name,
        repository_name,
        object_name,
        member_name,
    )

    value_type, summary = (
        summarize_object_reference(
            member_name,
            function,
        )
    )

    print(
        'OBJECT_REFERENCE='
        'MODEL_LABEL:%s|MODEL:%s|REPOSITORY:%s|'
        'OBJECT:%s|TYPE:%s|MEMBER:%s|'
        'VALUE_TYPE:%s|SUMMARY:%s' % (
            model_label,
            model_name,
            repository_name,
            object_name,
            object_type,
            member_name,
            value_type,
            summary,
        )
    )


def table_summary(option_object):
    if option_object is None:
        return 'NONE'

    success, table = safe_call(
        'materialOption.table',
        lambda: option_object.table,
        tuple(),
    )

    if not success:
        return (
            'TYPE:%s|TABLE:UNAVAILABLE' %
            type_name(option_object)
        )

    try:
        count = len(table)
    except Exception:
        count = -1

    return (
        'TYPE:%s|TABLE_ROWS:%d|PREVIEW:%s' % (
            type_name(option_object),
            count,
            sequence_preview(table),
        )
    )


def audit_material(
        model_label,
        model_name,
        material_name,
        material):

    set_context(
        'AUDIT_MATERIAL',
        model_label,
        model_name,
        'MATERIAL',
        material_name,
        'BEGIN',
    )

    print(
        'MATERIAL_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s|NAME:%s|TYPE:%s' % (
            model_label,
            model_name,
            material_name,
            type_name(material),
        )
    )

    options = (
        (
            'elastic',
            lambda: material.elastic,
        ),
        (
            'plastic',
            lambda: material.plastic,
        ),
        (
            'density',
            lambda: material.density,
        ),
        (
            'concreteDamagedPlasticity',
            lambda: material.concreteDamagedPlasticity,
        ),
        (
            'concreteCompressionHardening',
            lambda: material.concreteCompressionHardening,
        ),
        (
            'concreteTensionStiffening',
            lambda: material.concreteTensionStiffening,
        ),
        (
            'concreteCompressionDamage',
            lambda: material.concreteCompressionDamage,
        ),
        (
            'concreteTensionDamage',
            lambda: material.concreteTensionDamage,
        ),
        (
            'generalStiffness',
            lambda: material.generalStiffness,
        ),
    )

    for option_name, function in options:
        set_context(
            'AUDIT_MATERIAL_OPTION',
            model_label,
            model_name,
            'MATERIAL',
            material_name,
            option_name,
        )

        success, option_object = safe_call(
            'material.' + option_name,
            function,
            None,
        )

        if success and option_object is not None:
            print(
                'MATERIAL_OPTION='
                'MODEL_LABEL:%s|MODEL:%s|MATERIAL:%s|'
                'OPTION:%s|SUMMARY:%s' % (
                    model_label,
                    model_name,
                    material_name,
                    option_name,
                    table_summary(
                        option_object
                    ),
                )
            )

    print(
        'MATERIAL_END='
        'MODEL_LABEL:%s|MODEL:%s|NAME:%s' % (
            model_label,
            model_name,
            material_name,
        )
    )


def section_material_reference(section):
    references = []

    candidates = (
        (
            'material',
            lambda: section.material,
        ),
        (
            'material1',
            lambda: section.material1,
        ),
        (
            'material2',
            lambda: section.material2,
        ),
    )

    for member_name, function in candidates:
        success, value = safe_call(
            'section.' + member_name,
            function,
            None,
        )

        if success:
            text = text_value(value)

            if (
                    text != 'NONE' and
                    text not in references):
                references.append(text)

    references.sort()
    return tuple(references)


def audit_section(
        model_label,
        model_name,
        section_name,
        section):

    set_context(
        'AUDIT_SECTION',
        model_label,
        model_name,
        'SECTION',
        section_name,
        'BEGIN',
    )

    material_names = (
        section_material_reference(
            section
        )
    )

    values = (
        (
            'thickness',
            lambda: section.thickness,
        ),
        (
            'integrationRule',
            lambda: section.integrationRule,
        ),
        (
            'numIntPts',
            lambda: section.numIntPts,
        ),
        (
            'poissonDefinition',
            lambda: section.poissonDefinition,
        ),
        (
            'temperature',
            lambda: section.temperature,
        ),
    )

    summaries = []

    for member_name, function in values:
        success, value = safe_call(
            'section.' + member_name,
            function,
            None,
        )

        if success:
            summaries.append(
                '%s:%s' % (
                    member_name,
                    one_line(value),
                )
            )

    print(
        'SECTION='
        'MODEL_LABEL:%s|MODEL:%s|NAME:%s|TYPE:%s|'
        'MATERIAL_REFERENCES:%s|MEMBERS:%s' % (
            model_label,
            model_name,
            section_name,
            type_name(section),
            ';'.join(material_names),
            ';'.join(summaries),
        )
    )


def region_shape_summary(region):
    if isinstance(region, tuple):
        item_types = []
        index = 0

        for item in region:
            item_types.append(
                '%d:%s' % (
                    index,
                    type_name(item),
                )
            )
            index += 1

        return (
            'TUPLE|LENGTH:%d|ITEM_TYPES:%s' % (
                len(region),
                ';'.join(item_types),
            )
        )

    inventory = region_member_inventory(
        region
    )

    return (
        'REGION|TYPE:%s|FAMILY:%s|COUNTS:%s|'
        'INSTANCES:%s' % (
            type_name(region),
            inventory_family(
                inventory
            ),
            inventory_count_text(
                inventory
            ),
            ';'.join(
                inventory_instance_union(
                    inventory
                )
            ),
        )
    )


def audit_section_assignments(
        model_label,
        model_name,
        part_name,
        part):

    success, assignments = safe_call(
        'part.sectionAssignments',
        lambda: part.sectionAssignments,
        tuple(),
    )

    if not success:
        return tuple()

    records = []
    index = 0

    try:
        for assignment in assignments:
            set_context(
                'AUDIT_SECTION_ASSIGNMENT',
                model_label,
                model_name,
                'PART',
                part_name,
                'sectionAssignment[%d]' %
                index,
            )

            success_name, section_name = safe_call(
                'sectionAssignment.sectionName',
                lambda: assignment.sectionName,
                'UNRESOLVED',
            )
            success_suppressed, suppressed = safe_call(
                'sectionAssignment.suppressed',
                lambda: assignment.suppressed,
                'UNRESOLVED',
            )
            success_region, region = safe_call(
                'sectionAssignment.region',
                lambda: assignment.region,
                None,
            )
            success_offset, offset = safe_call(
                'sectionAssignment.offset',
                lambda: assignment.offset,
                'UNRESOLVED',
            )
            success_offset_type, offset_type = safe_call(
                'sectionAssignment.offsetType',
                lambda: assignment.offsetType,
                'UNRESOLVED',
            )
            success_thickness, thickness_assignment = safe_call(
                'sectionAssignment.thicknessAssignment',
                lambda: assignment.thicknessAssignment,
                'UNRESOLVED',
            )

            if success_region:
                region_summary = region_shape_summary(
                    region
                )
            else:
                region_summary = 'UNRESOLVED'

            record = {
                'index': index,
                'section_name':
                    text_value(section_name),
                'suppressed':
                    text_value(suppressed),
                'region_summary':
                    region_summary,
                'offset':
                    text_value(offset),
                'offset_type':
                    text_value(offset_type),
                'thickness_assignment':
                    text_value(
                        thickness_assignment
                    ),
            }
            records.append(record)

            print(
                'SECTION_ASSIGNMENT='
                'MODEL_LABEL:%s|MODEL:%s|PART:%s|'
                'INDEX:%d|SECTION:%s|SUPPRESSED:%s|'
                'REGION:%s|OFFSET:%s|OFFSET_TYPE:%s|'
                'THICKNESS_ASSIGNMENT:%s' % (
                    model_label,
                    model_name,
                    part_name,
                    record['index'],
                    record['section_name'],
                    record['suppressed'],
                    record['region_summary'],
                    record['offset'],
                    record['offset_type'],
                    record[
                        'thickness_assignment'
                    ],
                )
            )

            index += 1
    except Exception as exc:
        record_member_failure(
            'part.sectionAssignments.iteration',
            exc,
        )

    return tuple(records)


def part_seed_summary(part):
    records = []

    attributes = (
        (
            'SIZE',
            SIZE,
        ),
        (
            'DEFAULT_SIZE',
            DEFAULT_SIZE,
        ),
        (
            'DEVIATION_FACTOR',
            DEVIATION_FACTOR,
        ),
        (
            'MIN_SIZE_FACTOR',
            MIN_SIZE_FACTOR,
        ),
    )

    for attribute_name, attribute_value in attributes:
        success, value = safe_call(
            (
                'part.getPartSeedAttribute.'
                + attribute_name
            ),
            lambda value=attribute_value:
                part.getPartSeedAttribute(
                    attribute=value
                ),
            'UNAVAILABLE',
        )

        records.append(
            '%s:%s:%s' % (
                attribute_name,
                yes_no(success),
                one_line(value),
            )
        )

    return ';'.join(records)


def audit_part_sets_and_surfaces(
        model_label,
        model_name,
        part_name,
        part):

    for repository_name, repository in (
            ('PART_SET', part.sets),
            ('PART_SURFACE', part.surfaces)):

        for object_name in sorted_keys(
                repository):
            set_context(
                'AUDIT_PART_REGION',
                model_label,
                model_name,
                repository_name,
                object_name,
                'MEMBER_INVENTORY',
            )

            region = repository[
                object_name
            ]
            inventory = (
                region_member_inventory(
                    region
                )
            )

            print(
                'PART_REGION='
                'MODEL_LABEL:%s|MODEL:%s|PART:%s|'
                'REPOSITORY:%s|NAME:%s|TYPE:%s|'
                'FAMILY:%s|COUNTS:%s' % (
                    model_label,
                    model_name,
                    part_name,
                    repository_name,
                    object_name,
                    type_name(region),
                    inventory_family(
                        inventory
                    ),
                    inventory_count_text(
                        inventory
                    ),
                )
            )


def audit_part(
        model_label,
        model_name,
        part_name,
        part,
        canonical_key):

    set_context(
        'AUDIT_PART',
        model_label,
        model_name,
        'PART',
        part_name,
        'BEGIN',
    )

    bbox = bounding_box_record(
        lambda: part.getBoundingBox()
    )

    counts = {}
    members = (
        (
            'cells',
            lambda: part.cells,
        ),
        (
            'faces',
            lambda: part.faces,
        ),
        (
            'edges',
            lambda: part.edges,
        ),
        (
            'vertices',
            lambda: part.vertices,
        ),
        (
            'nodes',
            lambda: part.nodes,
        ),
        (
            'elements',
            lambda: part.elements,
        ),
    )

    for member_name, function in members:
        success, count = safe_len(
            'part.' + member_name,
            function,
        )
        counts[member_name] = count

    success_dimensionality, dimensionality = safe_call(
        'part.dimensionality',
        lambda: part.dimensionality,
        'UNAVAILABLE',
    )
    success_part_type, part_type = safe_call(
        'part.type',
        lambda: part.type,
        'UNAVAILABLE',
    )
    success_elements, elements = safe_call(
        'part.elements',
        lambda: part.elements,
        tuple(),
    )

    if success_elements:
        element_types = element_type_counts(
            elements
        )
    else:
        element_types = 'UNRESOLVED'

    print(
        'CORE_PART='
        'MODEL_LABEL:%s|MODEL:%s|PART:%s|'
        'CANONICAL_KEY:%s|DIMENSIONALITY:%s|'
        'PART_TYPE:%s|CELLS:%d|FACES:%d|EDGES:%d|'
        'VERTICES:%d|NODES:%d|ELEMENTS:%d|'
        'ELEMENT_TYPES:%s|BBOX_LOW:%s|BBOX_HIGH:%s|'
        'PART_SEEDS:%s|PART_SET_COUNT:%d|'
        'PART_SURFACE_COUNT:%d|'
        'SECTION_ASSIGNMENT_COUNT:%d' % (
            model_label,
            model_name,
            part_name,
            canonical_key,
            one_line(dimensionality),
            one_line(part_type),
            counts['cells'],
            counts['faces'],
            counts['edges'],
            counts['vertices'],
            counts['nodes'],
            counts['elements'],
            element_types,
            bbox['low'],
            bbox['high'],
            part_seed_summary(part),
            repository_count(part.sets),
            repository_count(part.surfaces),
            len(
                audit_section_assignments(
                    model_label,
                    model_name,
                    part_name,
                    part,
                )
            ),
        )
    )

    audit_part_sets_and_surfaces(
        model_label,
        model_name,
        part_name,
        part,
    )


def audit_instance(
        model_label,
        model_name,
        instance_name,
        instance,
        instance_map):

    set_context(
        'AUDIT_INSTANCE',
        model_label,
        model_name,
        'INSTANCE',
        instance_name,
        'BEGIN',
    )

    part_name = instance_map[
        instance_name
    ]['part_name']
    canonical_key = instance_map[
        instance_name
    ]['canonical_key']

    success_dependent, dependent = safe_call(
        'instance.dependent',
        lambda: instance.dependent,
        'UNAVAILABLE',
    )
    success_translation, translation = safe_call(
        'instance.translation',
        lambda: instance.translation,
        'UNAVAILABLE',
    )
    success_rotation, rotation = safe_call(
        'instance.rotation',
        lambda: instance.rotation,
        'UNAVAILABLE',
    )
    bbox = bounding_box_record(
        lambda: instance.getBoundingBox()
    )

    counts = {}
    members = (
        (
            'cells',
            lambda: instance.cells,
        ),
        (
            'faces',
            lambda: instance.faces,
        ),
        (
            'edges',
            lambda: instance.edges,
        ),
        (
            'vertices',
            lambda: instance.vertices,
        ),
        (
            'nodes',
            lambda: instance.nodes,
        ),
        (
            'elements',
            lambda: instance.elements,
        ),
    )

    for member_name, function in members:
        success, count = safe_len(
            'instance.' + member_name,
            function,
        )
        counts[member_name] = count

    print(
        'CORE_INSTANCE='
        'MODEL_LABEL:%s|MODEL:%s|INSTANCE:%s|'
        'PART:%s|CANONICAL_KEY:%s|DEPENDENT:%s|'
        'TRANSLATION:%s|ROTATION:%s|'
        'CELLS:%d|FACES:%d|EDGES:%d|VERTICES:%d|'
        'NODES:%d|ELEMENTS:%d|'
        'BBOX_LOW:%s|BBOX_HIGH:%s' % (
            model_label,
            model_name,
            instance_name,
            part_name,
            canonical_key,
            one_line(dependent),
            one_line(translation),
            one_line(rotation),
            counts['cells'],
            counts['faces'],
            counts['edges'],
            counts['vertices'],
            counts['nodes'],
            counts['elements'],
            bbox['low'],
            bbox['high'],
        )
    )


def audit_assembly_regions(
        model_label,
        model_name,
        model,
        instance_map):

    repositories = (
        (
            'ASSEMBLY_SET',
            model.rootAssembly.sets,
        ),
        (
            'ASSEMBLY_SURFACE',
            model.rootAssembly.surfaces,
        ),
    )

    relevant_count = 0
    legacy_boundary_count = 0

    for repository_name, repository in repositories:
        for object_name in sorted_keys(
                repository):
            set_context(
                'AUDIT_ASSEMBLY_REGION',
                model_label,
                model_name,
                repository_name,
                object_name,
                'MEMBER_INVENTORY',
            )

            region = repository[
                object_name
            ]
            inventory = region_member_inventory(
                region
            )
            relevance = region_core_relevance(
                inventory,
                instance_map,
            )
            name_relevant = object_name_relevance(
                object_name
            )
            legacy_relevant = (
                legacy_boundary_name_relevance(
                    object_name
                )
            )

            if (
                    relevance['relevant'] or
                    name_relevant):
                relevant_count += 1

                print(
                    'CORE_ASSEMBLY_REGION='
                    'MODEL_LABEL:%s|MODEL:%s|'
                    'REPOSITORY:%s|NAME:%s|TYPE:%s|'
                    'FAMILY:%s|COUNTS:%s|INSTANCES:%s|'
                    'CANONICAL_KEYS:%s|'
                    'RELEVANCE_BY_MEMBER:%s|'
                    'RELEVANCE_BY_NAME:%s' % (
                        model_label,
                        model_name,
                        repository_name,
                        object_name,
                        type_name(region),
                        inventory_family(
                            inventory
                        ),
                        inventory_count_text(
                            inventory
                        ),
                        ';'.join(
                            relevance[
                                'member_instances'
                            ]
                        ),
                        ';'.join(
                            relevance[
                                'canonical_keys'
                            ]
                        ),
                        yes_no(
                            relevance['relevant']
                        ),
                        yes_no(name_relevant),
                    )
                )

            if legacy_relevant:
                legacy_boundary_count += 1

                print(
                    'LEGACY_BOUNDARY_REGION_REFERENCE='
                    'MODEL_LABEL:%s|MODEL:%s|'
                    'REPOSITORY:%s|NAME:%s|TYPE:%s|'
                    'FAMILY:%s|COUNTS:%s|INSTANCES:%s|'
                    'ROLE:GS_POSITION_AND_LOADING_BOUNDARY_'
                    'REFERENCE_ONLY' % (
                        model_label,
                        model_name,
                        repository_name,
                        object_name,
                        type_name(region),
                        inventory_family(
                            inventory
                        ),
                        inventory_count_text(
                            inventory
                        ),
                        ';'.join(
                            inventory_instance_union(
                                inventory
                            )
                        ),
                    )
                )

    print(
        'ASSEMBLY_REGION_AUDIT_SUMMARY='
        'MODEL_LABEL:%s|MODEL:%s|'
        'CORE_RELEVANT_REGION_COUNT:%d|'
        'LEGACY_BOUNDARY_REFERENCE_REGION_COUNT:%d' % (
            model_label,
            model_name,
            relevant_count,
            legacy_boundary_count,
        )
    )


def object_basic_members(
        model_label,
        model_name,
        repository_name,
        object_name,
        object_value):

    object_type = type_name(
        object_value
    )

    members = (
        (
            'createStepName',
            lambda: object_value.createStepName,
        ),
        (
            'suppressed',
            lambda: object_value.suppressed,
        ),
        (
            'amplitude',
            lambda: object_value.amplitude,
        ),
        (
            'distributionType',
            lambda: object_value.distributionType,
        ),
        (
            'localCsys',
            lambda: object_value.localCsys,
        ),
    )

    summaries = []

    for member_name, function in members:
        success, value = safe_call(
            (
                repository_name +
                '.' +
                object_name +
                '.' +
                member_name
            ),
            function,
            None,
        )

        if success:
            summaries.append(
                '%s:%s' % (
                    member_name,
                    one_line(value),
                )
            )

    print(
        'MODEL_OBJECT='
        'MODEL_LABEL:%s|MODEL:%s|REPOSITORY:%s|'
        'NAME:%s|TYPE:%s|BASIC_MEMBERS:%s' % (
            model_label,
            model_name,
            repository_name,
            object_name,
            object_type,
            ';'.join(summaries),
        )
    )

    return object_type


def audit_constraint_object(
        model_label,
        model_name,
        object_name,
        object_value):

    object_type = object_basic_members(
        model_label,
        model_name,
        'CONSTRAINT',
        object_name,
        object_value,
    )

    reference_members = (
        (
            'controlPoint',
            lambda: object_value.controlPoint,
        ),
        (
            'surface',
            lambda: object_value.surface,
        ),
        (
            'master',
            lambda: object_value.master,
        ),
        (
            'slave',
            lambda: object_value.slave,
        ),
        (
            'main',
            lambda: object_value.main,
        ),
        (
            'secondary',
            lambda: object_value.secondary,
        ),
        (
            'embeddedRegion',
            lambda: object_value.embeddedRegion,
        ),
        (
            'hostRegion',
            lambda: object_value.hostRegion,
        ),
        (
            'shellEdge',
            lambda: object_value.shellEdge,
        ),
        (
            'solidFace',
            lambda: object_value.solidFace,
        ),
    )

    for member_name, function in reference_members:
        print_object_reference(
            model_label,
            model_name,
            'CONSTRAINT',
            object_name,
            object_type,
            member_name,
            function,
        )

    scalar_members = (
        (
            'influenceRadius',
            lambda: object_value.influenceRadius,
        ),
        (
            'couplingType',
            lambda: object_value.couplingType,
        ),
        (
            'weightingMethod',
            lambda: object_value.weightingMethod,
        ),
        (
            'positionToleranceMethod',
            lambda: object_value.positionToleranceMethod,
        ),
        (
            'positionTolerance',
            lambda: object_value.positionTolerance,
        ),
        (
            'adjust',
            lambda: object_value.adjust,
        ),
        (
            'tieRotations',
            lambda: object_value.tieRotations,
        ),
        (
            'thickness',
            lambda: object_value.thickness,
        ),
        (
            'toleranceMethod',
            lambda: object_value.toleranceMethod,
        ),
        (
            'absoluteTolerance',
            lambda: object_value.absoluteTolerance,
        ),
        (
            'fractionalTolerance',
            lambda: object_value.fractionalTolerance,
        ),
        (
            'weightFactorTolerance',
            lambda: object_value.weightFactorTolerance,
        ),
        (
            'influenceDistanceMethod',
            lambda: object_value.influenceDistanceMethod,
        ),
        (
            'influenceDistance',
            lambda: object_value.influenceDistance,
        ),
        (
            'u1',
            lambda: object_value.u1,
        ),
        (
            'u2',
            lambda: object_value.u2,
        ),
        (
            'u3',
            lambda: object_value.u3,
        ),
        (
            'ur1',
            lambda: object_value.ur1,
        ),
        (
            'ur2',
            lambda: object_value.ur2,
        ),
        (
            'ur3',
            lambda: object_value.ur3,
        ),
    )

    scalar_output = []

    for member_name, function in scalar_members:
        success, value = safe_call(
            (
                'constraint.' +
                object_name +
                '.' +
                member_name
            ),
            function,
            None,
        )

        if success:
            scalar_output.append(
                '%s:%s' % (
                    member_name,
                    one_line(value),
                )
            )

    print(
        'CONSTRAINT_SCALAR_MEMBERS='
        'MODEL_LABEL:%s|MODEL:%s|NAME:%s|TYPE:%s|'
        'MEMBERS:%s' % (
            model_label,
            model_name,
            object_name,
            object_type,
            ';'.join(scalar_output),
        )
    )


def audit_interaction_object(
        model_label,
        model_name,
        object_name,
        object_value):

    object_type = object_basic_members(
        model_label,
        model_name,
        'INTERACTION',
        object_name,
        object_value,
    )

    reference_members = (
        (
            'master',
            lambda: object_value.master,
        ),
        (
            'slave',
            lambda: object_value.slave,
        ),
        (
            'main',
            lambda: object_value.main,
        ),
        (
            'secondary',
            lambda: object_value.secondary,
        ),
        (
            'clearanceRegion',
            lambda: object_value.clearanceRegion,
        ),
    )

    for member_name, function in reference_members:
        print_object_reference(
            model_label,
            model_name,
            'INTERACTION',
            object_name,
            object_type,
            member_name,
            function,
        )

    scalar_members = (
        (
            'interactionProperty',
            lambda: object_value.interactionProperty,
        ),
        (
            'sliding',
            lambda: object_value.sliding,
        ),
        (
            'enforcement',
            lambda: object_value.enforcement,
        ),
        (
            'supplementaryContact',
            lambda: object_value.supplementaryContact,
        ),
        (
            'thickness',
            lambda: object_value.thickness,
        ),
        (
            'adjustMethod',
            lambda: object_value.adjustMethod,
        ),
        (
            'initialClearance',
            lambda: object_value.initialClearance,
        ),
        (
            'datumAxis',
            lambda: object_value.datumAxis,
        ),
    )

    scalar_output = []

    for member_name, function in scalar_members:
        success, value = safe_call(
            (
                'interaction.' +
                object_name +
                '.' +
                member_name
            ),
            function,
            None,
        )

        if success:
            scalar_output.append(
                '%s:%s' % (
                    member_name,
                    one_line(value),
                )
            )

    print(
        'INTERACTION_SCALAR_MEMBERS='
        'MODEL_LABEL:%s|MODEL:%s|NAME:%s|TYPE:%s|'
        'MEMBERS:%s' % (
            model_label,
            model_name,
            object_name,
            object_type,
            ';'.join(scalar_output),
        )
    )


def audit_region_object(
        model_label,
        model_name,
        repository_name,
        object_name,
        object_value):

    object_type = object_basic_members(
        model_label,
        model_name,
        repository_name,
        object_name,
        object_value,
    )

    print_object_reference(
        model_label,
        model_name,
        repository_name,
        object_name,
        object_type,
        'region',
        lambda: object_value.region,
    )

    component_members = (
        (
            'u1',
            lambda: object_value.u1,
        ),
        (
            'u2',
            lambda: object_value.u2,
        ),
        (
            'u3',
            lambda: object_value.u3,
        ),
        (
            'ur1',
            lambda: object_value.ur1,
        ),
        (
            'ur2',
            lambda: object_value.ur2,
        ),
        (
            'ur3',
            lambda: object_value.ur3,
        ),
        (
            'cf1',
            lambda: object_value.cf1,
        ),
        (
            'cf2',
            lambda: object_value.cf2,
        ),
        (
            'cf3',
            lambda: object_value.cf3,
        ),
        (
            'm1',
            lambda: object_value.m1,
        ),
        (
            'm2',
            lambda: object_value.m2,
        ),
        (
            'm3',
            lambda: object_value.m3,
        ),
        (
            'comp1',
            lambda: object_value.comp1,
        ),
        (
            'comp2',
            lambda: object_value.comp2,
        ),
        (
            'comp3',
            lambda: object_value.comp3,
        ),
        (
            'magnitude',
            lambda: object_value.magnitude,
        ),
    )

    output = []

    for member_name, function in component_members:
        success, value = safe_call(
            (
                repository_name +
                '.' +
                object_name +
                '.' +
                member_name
            ),
            function,
            None,
        )

        if success:
            output.append(
                '%s:%s' % (
                    member_name,
                    one_line(value),
                )
            )

    print(
        'REGION_OBJECT_COMPONENTS='
        'MODEL_LABEL:%s|MODEL:%s|REPOSITORY:%s|'
        'NAME:%s|TYPE:%s|MEMBERS:%s' % (
            model_label,
            model_name,
            repository_name,
            object_name,
            object_type,
            ';'.join(output),
        )
    )


def audit_step(
        model_label,
        model_name,
        step_name,
        step):

    set_context(
        'AUDIT_STEP',
        model_label,
        model_name,
        'STEP',
        step_name,
        'BEGIN',
    )

    members = (
        (
            'previous',
            lambda: step.previous,
        ),
        (
            'nlgeom',
            lambda: step.nlgeom,
        ),
        (
            'timePeriod',
            lambda: step.timePeriod,
        ),
        (
            'initialInc',
            lambda: step.initialInc,
        ),
        (
            'minInc',
            lambda: step.minInc,
        ),
        (
            'maxInc',
            lambda: step.maxInc,
        ),
        (
            'maxNumInc',
            lambda: step.maxNumInc,
        ),
        (
            'description',
            lambda: step.description,
        ),
    )

    output = []

    for member_name, function in members:
        success, value = safe_call(
            'step.' + step_name + '.' +
            member_name,
            function,
            None,
        )

        if success:
            output.append(
                '%s:%s' % (
                    member_name,
                    one_line(value),
                )
            )

    print(
        'STEP='
        'MODEL_LABEL:%s|MODEL:%s|NAME:%s|TYPE:%s|'
        'MEMBERS:%s' % (
            model_label,
            model_name,
            step_name,
            type_name(step),
            ';'.join(output),
        )
    )


def audit_output_request(
        model_label,
        model_name,
        repository_name,
        request_name,
        request):

    object_type = object_basic_members(
        model_label,
        model_name,
        repository_name,
        request_name,
        request,
    )

    print_object_reference(
        model_label,
        model_name,
        repository_name,
        request_name,
        object_type,
        'region',
        lambda: request.region,
    )

    members = (
        (
            'variables',
            lambda: request.variables,
        ),
        (
            'frequency',
            lambda: request.frequency,
        ),
        (
            'numIntervals',
            lambda: request.numIntervals,
        ),
        (
            'timeInterval',
            lambda: request.timeInterval,
        ),
    )

    output = []

    for member_name, function in members:
        success, value = safe_call(
            (
                repository_name +
                '.' +
                request_name +
                '.' +
                member_name
            ),
            function,
            None,
        )

        if success:
            output.append(
                '%s:%s' % (
                    member_name,
                    one_line(value),
                )
            )

    print(
        'OUTPUT_REQUEST='
        'MODEL_LABEL:%s|MODEL:%s|REPOSITORY:%s|'
        'NAME:%s|TYPE:%s|MEMBERS:%s' % (
            model_label,
            model_name,
            repository_name,
            request_name,
            object_type,
            ';'.join(output),
        )
    )


def node_record_text(node):
    label = 'UNRESOLVED'
    instance_name = 'UNRESOLVED'
    coordinates = 'UNRESOLVED'

    try:
        label = int(node.label)
    except Exception as exc:
        record_member_failure(
            'node.label',
            exc,
        )

    try:
        instance_name = text_value(
            node.instanceName
        )
    except Exception:
        instance_name = 'ASSEMBLY_OR_PART_LEVEL'

    try:
        coordinates = tuple_text(
            node.coordinates
        )
    except Exception as exc:
        record_member_failure(
            'node.coordinates',
            exc,
        )

    return (
        'LABEL:%s|INSTANCE:%s|XYZ:%s' % (
            one_line(label),
            instance_name,
            coordinates,
        )
    )


def audit_rp_set_coordinate(
        model_label,
        model_name,
        assembly,
        set_name,
        role):

    if set_name not in sorted_keys(
            assembly.sets):
        print(
            'REFERENCE_POINT_SET='
            'MODEL_LABEL:%s|MODEL:%s|SET:%s|ROLE:%s|'
            'PRESENT:NO' % (
                model_label,
                model_name,
                set_name,
                role,
            )
        )
        return

    set_context(
        'AUDIT_REFERENCE_POINT_SET',
        model_label,
        model_name,
        'ASSEMBLY_SET',
        set_name,
        'nodes',
    )

    region = assembly.sets[set_name]
    success, nodes = safe_call(
        'rpSet.nodes',
        lambda: region.nodes,
        tuple(),
    )

    records = []

    if success:
        try:
            for node in nodes:
                records.append(
                    node_record_text(node)
                )
        except Exception as exc:
            record_member_failure(
                'rpSet.nodes.iteration',
                exc,
            )

    print(
        'REFERENCE_POINT_SET='
        'MODEL_LABEL:%s|MODEL:%s|SET:%s|ROLE:%s|'
        'PRESENT:YES|NODE_COUNT:%d|NODES:%s' % (
            model_label,
            model_name,
            set_name,
            role,
            len(records),
            ';'.join(records),
        )
    )


def known_gs_constraints_present(model):
    present = []
    constraint_names = sorted_keys(
        model.constraints
    )

    for name in KNOWN_GS_CONSTRAINT_NAMES:
        if name in constraint_names:
            present.append(name)

    return ';'.join(present)


def audit_gs_boundary(
        model_label,
        model_name,
        model,
        instance_map):

    assembly = model.rootAssembly

    gs_parts = []
    for part_name in sorted_keys(model.parts):
        if (
                canonical_part_key(
                    part_name
                ) == 'GS_UNIT'):
            gs_parts.append(part_name)

    gs_instances = []
    for instance_name in sorted_keys(
            assembly.instances):
        if (
                instance_map[
                    instance_name
                ]['canonical_key'] ==
                'GS_UNIT'):
            gs_instances.append(
                instance_name
            )

    print(
        'GS_BOUNDARY_INVENTORY='
        'MODEL_LABEL:%s|MODEL:%s|GS_PARTS:%s|'
        'GS_INSTANCES:%s|REFERENCE_POINT_COUNT:%d|'
        'KNOWN_GS_CONSTRAINTS_PRESENT:%s' % (
            model_label,
            model_name,
            ';'.join(gs_parts),
            ';'.join(gs_instances),
            repository_count(
                assembly.referencePoints
            ),
            known_gs_constraints_present(
                model
            ),
        )
    )

    audit_rp_set_coordinate(
        model_label,
        model_name,
        assembly,
        'RP_LOAD_GS',
        'GS_LOAD_REFERENCE_POINT',
    )
    audit_rp_set_coordinate(
        model_label,
        model_name,
        assembly,
        'RP_FIX_GS',
        'GS_FIX_REFERENCE_POINT',
    )


def audit_legacy_boundary_reference(
        model_label,
        model_name,
        model,
        instance_map):

    assembly = model.rootAssembly
    legacy_instances = deprecated_instance_names(
        instance_map
    )

    print(
        'LEGACY_BOUNDARY_REFERENCE_SUMMARY='
        'MODEL_LABEL:%s|MODEL:%s|'
        'DEPRECATED_INSTANCES:%s|'
        'ROLE:GS_POSITION_AND_LOADING_BOUNDARY_'
        'REFERENCE_ONLY|TOPOLOGY_REBUILD_REQUIRED:NO' % (
            model_label,
            model_name,
            ';'.join(
                legacy_instances
            ),
        )
    )

    for instance_name in legacy_instances:
        instance = assembly.instances[
            instance_name
        ]
        bbox = bounding_box_record(
            lambda instance=instance:
                instance.getBoundingBox()
        )

        print(
            'LEGACY_BOUNDARY_INSTANCE='
            'MODEL_LABEL:%s|MODEL:%s|INSTANCE:%s|'
            'PART:%s|BBOX_LOW:%s|BBOX_HIGH:%s|'
            'USE:LOCATE_LOADING_END_AND_GS_ONLY' % (
                model_label,
                model_name,
                instance_name,
                instance_map[
                    instance_name
                ]['part_name'],
                bbox['low'],
                bbox['high'],
            )
        )

    audit_rp_set_coordinate(
        model_label,
        model_name,
        assembly,
        'RP1',
        'LEGACY_LOAD_OR_FIX_REFERENCE',
    )
    audit_rp_set_coordinate(
        model_label,
        model_name,
        assembly,
        'RP2',
        'LEGACY_LOAD_OR_FIX_REFERENCE',
    )


def audit_model(
        model_label,
        model_name,
        role,
        model):

    set_context(
        'AUDIT_MODEL',
        model_label,
        model_name,
        'MODEL',
        model_name,
        'BEGIN',
    )

    print(
        'MODEL_AUDIT_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s|ROLE:%s' % (
            model_label,
            model_name,
            role,
        )
    )

    print(
        'MODEL_REPOSITORY_COUNTS='
        'MODEL_LABEL:%s|MODEL:%s|PARTS:%d|MATERIALS:%d|'
        'SECTIONS:%d|INSTANCES:%d|ASSEMBLY_SETS:%d|'
        'ASSEMBLY_SURFACES:%d|CONSTRAINTS:%d|'
        'INTERACTIONS:%d|INTERACTION_PROPERTIES:%d|'
        'BOUNDARY_CONDITIONS:%d|LOADS:%d|STEPS:%d|'
        'FIELD_OUTPUT_REQUESTS:%d|HISTORY_OUTPUT_REQUESTS:%d|'
        'PREDEFINED_FIELDS:%d|AMPLITUDES:%d' % (
            model_label,
            model_name,
            repository_count(
                model.parts
            ),
            repository_count(
                model.materials
            ),
            repository_count(
                model.sections
            ),
            repository_count(
                model.rootAssembly.instances
            ),
            repository_count(
                model.rootAssembly.sets
            ),
            repository_count(
                model.rootAssembly.surfaces
            ),
            repository_count(
                model.constraints
            ),
            repository_count(
                model.interactions
            ),
            repository_count(
                model.interactionProperties
            ),
            repository_count(
                model.boundaryConditions
            ),
            repository_count(
                model.loads
            ),
            repository_count(
                model.steps
            ),
            repository_count(
                model.fieldOutputRequests
            ),
            repository_count(
                model.historyOutputRequests
            ),
            repository_count(
                model.predefinedFields
            ),
            repository_count(
                model.amplitudes
            ),
        )
    )

    instance_map = instance_dependency_map(
        model
    )

    resolved_part_keys = {}
    for key in CORE_CANONICAL_KEYS:
        resolved_part_keys[key] = []

    for part_name in sorted_keys(model.parts):
        canonical_key = canonical_part_key(
            part_name
        )

        if canonical_key in CORE_CANONICAL_KEYS:
            resolved_part_keys[
                canonical_key
            ].append(part_name)

            audit_part(
                model_label,
                model_name,
                part_name,
                model.parts[part_name],
                canonical_key,
            )

    for key in CORE_CANONICAL_KEYS:
        print(
            'CORE_PART_RESOLUTION='
            'MODEL_LABEL:%s|MODEL:%s|CANONICAL_KEY:%s|'
            'PART_NAMES:%s|COUNT:%d' % (
                model_label,
                model_name,
                key,
                ';'.join(
                    resolved_part_keys[key]
                ),
                len(
                    resolved_part_keys[key]
                ),
            )
        )

    for instance_name in core_instance_names(
            instance_map):
        audit_instance(
            model_label,
            model_name,
            instance_name,
            model.rootAssembly.instances[
                instance_name
            ],
            instance_map,
        )

    print(
        'CORE_INSTANCE_DISTRIBUTION='
        'MODEL_LABEL:%s|MODEL:%s|DISTRIBUTION:%s' % (
            model_label,
            model_name,
            core_instance_distribution_text(
                instance_map
            ),
        )
    )

    for material_name in sorted_keys(
            model.materials):
        audit_material(
            model_label,
            model_name,
            material_name,
            model.materials[
                material_name
            ],
        )

    for section_name in sorted_keys(
            model.sections):
        audit_section(
            model_label,
            model_name,
            section_name,
            model.sections[
                section_name
            ],
        )

    audit_assembly_regions(
        model_label,
        model_name,
        model,
        instance_map,
    )

    for constraint_name in sorted_keys(
            model.constraints):
        audit_constraint_object(
            model_label,
            model_name,
            constraint_name,
            model.constraints[
                constraint_name
            ],
        )

    for interaction_name in sorted_keys(
            model.interactions):
        audit_interaction_object(
            model_label,
            model_name,
            interaction_name,
            model.interactions[
                interaction_name
            ],
        )

    for bc_name in sorted_keys(
            model.boundaryConditions):
        audit_region_object(
            model_label,
            model_name,
            'BOUNDARY_CONDITION',
            bc_name,
            model.boundaryConditions[
                bc_name
            ],
        )

    for load_name in sorted_keys(
            model.loads):
        audit_region_object(
            model_label,
            model_name,
            'LOAD',
            load_name,
            model.loads[
                load_name
            ],
        )

    for step_name in sorted_keys(
            model.steps):
        audit_step(
            model_label,
            model_name,
            step_name,
            model.steps[
                step_name
            ],
        )

    for request_name in sorted_keys(
            model.fieldOutputRequests):
        audit_output_request(
            model_label,
            model_name,
            'FIELD_OUTPUT_REQUEST',
            request_name,
            model.fieldOutputRequests[
                request_name
            ],
        )

    for request_name in sorted_keys(
            model.historyOutputRequests):
        audit_output_request(
            model_label,
            model_name,
            'HISTORY_OUTPUT_REQUEST',
            request_name,
            model.historyOutputRequests[
                request_name
            ],
        )

    if 'ANALYSIS' in model_label:
        audit_gs_boundary(
            model_label,
            model_name,
            model,
            instance_map,
        )
    else:
        audit_legacy_boundary_reference(
            model_label,
            model_name,
            model,
            instance_map,
        )

    print(
        'MODEL_AUDIT_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model_name,
        )
    )

    return {
        'model_label': model_label,
        'model_name': model_name,
        'role': role,
        'resolved_part_keys':
            resolved_part_keys,
        'instance_map': instance_map,
        'repository_snapshot':
            model_repository_snapshot(
                model
            ),
    }


def core_instance_distribution_text(
        instance_map):

    counts = {}

    keys = list(instance_map.keys())
    keys.sort()

    for instance_name in keys:
        canonical_key = instance_map[
            instance_name
        ]['canonical_key']

        if canonical_key not in counts:
            counts[canonical_key] = 0

        counts[canonical_key] += 1

    names = list(counts.keys())
    names.sort()
    output = []

    for name in names:
        output.append(
            '%s:%d' % (
                name,
                counts[name],
            )
        )

    return ';'.join(output)


def audit_cross_model_closure(records):
    print(
        'CROSS_MODEL_CORE_CLOSURE_BEGIN'
    )

    labels = {}
    for record in records:
        labels[record['model_label']] = record

    pairs = (
        (
            'T120_NATIVE',
            'T360_NATIVE',
        ),
        (
            'T120_ANALYSIS',
            'T360_ANALYSIS',
        ),
        (
            'T120_NATIVE',
            'T120_ANALYSIS',
        ),
        (
            'T360_NATIVE',
            'T360_ANALYSIS',
        ),
    )

    for left_label, right_label in pairs:
        if (
                left_label not in labels or
                right_label not in labels):
            print(
                'CROSS_MODEL_PAIR='
                'LEFT:%s|RIGHT:%s|PRESENT:NO' % (
                    left_label,
                    right_label,
                )
            )
            continue

        left = labels[left_label]
        right = labels[right_label]

        print(
            'CROSS_MODEL_PAIR='
            'LEFT:%s|RIGHT:%s|PRESENT:YES|'
            'LEFT_CORE_DISTRIBUTION:%s|'
            'RIGHT_CORE_DISTRIBUTION:%s' % (
                left_label,
                right_label,
                core_instance_distribution_text(
                    left['instance_map']
                ),
                core_instance_distribution_text(
                    right['instance_map']
                ),
            )
        )

        for canonical_key in CORE_CANONICAL_KEYS:
            left_names = left[
                'resolved_part_keys'
            ][canonical_key]
            right_names = right[
                'resolved_part_keys'
            ][canonical_key]

            print(
                'CROSS_MODEL_CORE_PART='
                'LEFT:%s|RIGHT:%s|CANONICAL_KEY:%s|'
                'LEFT_NAMES:%s|RIGHT_NAMES:%s|'
                'LEFT_COUNT:%d|RIGHT_COUNT:%d' % (
                    left_label,
                    right_label,
                    canonical_key,
                    ';'.join(left_names),
                    ';'.join(right_names),
                    len(left_names),
                    len(right_names),
                )
            )

    print(
        'CROSS_MODEL_CORE_CLOSURE_END'
    )


def essential_resolution_pass(records):
    passed = True

    for record in records:
        model_label = record[
            'model_label'
        ]

        for key in MANDATORY_BODY_KEYS:
            if len(
                    record[
                        'resolved_part_keys'
                    ][key]) != 1:
                passed = False
                record_warning(
                    'CORE_PART_RESOLUTION_NOT_EXACT',
                    (
                        '%s:%s:%d' % (
                            model_label,
                            key,
                            len(
                                record[
                                    'resolved_part_keys'
                                ][key]
                            ),
                        )
                    ),
                )

        if (
                'ANALYSIS' in model_label and
                len(
                    record[
                        'resolved_part_keys'
                    ]['GS_UNIT']) < 1):
            passed = False
            record_warning(
                'GS_PART_NOT_RESOLVED',
                model_label,
            )

    return passed


def print_prior_evidence_contract():
    print(
        'PRIOR_PROBE_EVIDENCE_REUSE_BEGIN'
    )

    for key, value in PRIOR_LOCKED_FINDINGS:
        print(
            'PRIOR_LOCKED_FINDING='
            'KEY:%s|VALUE:%s|ROLE:REUSED_NOT_REPROBED_AS_GATE' % (
                key,
                value,
            )
        )

    print(
        'LEGACY_NATIVE_REPLICATION_BRANCH=STOPPED'
    )
    print(
        'DB_AND_DB_JIAO_TOPOLOGY_REBUILD_REQUIRED=NO'
    )
    print(
        'DB_AND_DB_JIAO_AUDIT_SCOPE='
        'INSTANCE_BBOX_RP_AND_BOUNDARY_REFERENCE_NAMES_ONLY'
    )
    print(
        'PRIOR_PROBE_EVIDENCE_REUSE_END'
    )


def print_failure_summary():
    print(
        'MEMBER_PROBE_FAILURE_SUMMARY_BEGIN'
    )
    print(
        'MEMBER_PROBE_FAILURE_COUNT=%d' %
        len(MEMBER_FAILURES)
    )

    preview_count = min(
        len(MEMBER_FAILURES),
        MAX_ERROR_PREVIEW,
    )
    index = 0

    while index < preview_count:
        record = MEMBER_FAILURES[index]

        print(
            'MEMBER_PROBE_FAILURE_SUMMARY='
            'INDEX:%d|STAGE:%s|MODEL_LABEL:%s|MODEL:%s|'
            'OBJECT_KIND:%s|OBJECT:%s|MEMBER:%s|'
            'EXCEPTION_TYPE:%s|MESSAGE:%s' % (
                index,
                record['stage'],
                record['model_label'],
                record['model_name'],
                record['object_kind'],
                record['object_name'],
                record['member'],
                record['exception_type'],
                record['message'],
            )
        )

        index += 1

    print(
        'MEMBER_PROBE_FAILURE_PREVIEW_TRUNCATED=%s' %
        yes_no(
            len(MEMBER_FAILURES) >
            preview_count
        )
    )
    print(
        'MEMBER_PROBE_FAILURE_SUMMARY_END'
    )


def main():
    print(
        'UCFT_CORE_FIVE_OBJECT_COMPREHENSIVE_'
        'READ_ONLY_COGNITION_AND_DEPENDENCY_AUDIT_BEGIN'
    )
    print(
        'SCRIPT_NAME=%s' %
        SCRIPT_NAME
    )
    print(
        'SCRIPT_REVISION=%d' %
        SCRIPT_REVISION
    )
    print(
        'SCRIPT_BUILD_MARKER=%s' %
        SCRIPT_BUILD_MARKER
    )
    print(
        'AUDIT_SCOPE='
        'GS;c-c;c-s-shell;Part-25;Part-27'
    )
    print(
        'DEPRECATED_GEOMETRY_SCOPE='
        'DB;DB-Jiao|BOUNDARY_REFERENCE_ONLY'
    )
    print(
        'READ_ONLY_AUDIT=YES'
    )
    print(
        'REV1_FAILURE_CLASS='
        'ABAQUS_REPOSITORY_REJECTED_UNICODE_LOOKUP_KEY'
    )
    print(
        'REV2_REPOSITORY_KEY_POLICY='
        'PRESERVE_NATIVE_KEYS_FOR_ALL_LOOKUPS'
    )
    print(
        'REPOSITORY_KEYS_CONVERTED_TO_TEXT_BEFORE_LOOKUP=NO'
    )
    print(
        'TEXT_CONVERSION_SCOPE=OUTPUT_ONLY'
    )
    print(
        'MODEL_CREATION_AUTHORIZED=NO'
    )
    print(
        'MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'PART_CREATION_AUTHORIZED=NO'
    )
    print(
        'SET_SURFACE_CREATION_AUTHORIZED=NO'
    )
    print(
        'MATERIAL_SECTION_CREATION_AUTHORIZED=NO'
    )
    print(
        'MESH_ACTION_AUTHORIZED=NO'
    )
    print(
        'STEP_LOAD_INTERACTION_CONSTRAINT_CREATION_AUTHORIZED=NO'
    )
    print(
        'KEYWORDBLOCK_ACTION_AUTHORIZED=NO'
    )
    print(
        'JOB_ACTION_AUTHORIZED=NO'
    )
    print(
        'FILE_WRITE_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )
    print(
        'SINGLE_MEMBER_FAILURE_STOPS_SCRIPT=NO'
    )
    print(
        'ALL_MEMBER_FAILURES_CAPTURED_AND_SUMMARIZED=YES'
    )
    print(
        'FORMAL_PARAMETRIC_BUILD_AUTHORIZED_NOW=False'
    )

    before = mdb_snapshot()

    exact_path = (
        os.path.normcase(
            os.path.normpath(
                before['pathName']
            )
        ) ==
        os.path.normcase(
            os.path.normpath(
                EXPECTED_CAE_PATH
            )
        )
    )
    exact_cwd = (
        os.path.normcase(
            os.path.normpath(
                before['cwd']
            )
        ) ==
        os.path.normcase(
            os.path.normpath(
                EXPECTED_WORKING_DIRECTORY
            )
        )
    )

    print(
        'ENVIRONMENT='
        'MDB_PATH:%s|EXPECTED_MDB_PATH:%s|'
        'EXACT_PATH_MATCH:%s|CWD:%s|EXPECTED_CWD:%s|'
        'EXACT_CWD_MATCH:%s|MODEL_NAMES:%s|JOB_NAMES:%s' % (
            one_line(before['pathName']),
            EXPECTED_CAE_PATH,
            yes_no(exact_path),
            one_line(before['cwd']),
            EXPECTED_WORKING_DIRECTORY,
            yes_no(exact_cwd),
            native_key_sequence_text(
                before['model_names']
            ),
            native_key_sequence_text(
                before['job_names']
            ),
        )
    )

    if not exact_path:
        record_fatal(
            'EXACT_CAE_PATH_MISMATCH',
            before['pathName'],
        )

    if not exact_cwd:
        record_fatal(
            'EXACT_WORKING_DIRECTORY_MISMATCH',
            before['cwd'],
        )

    print_prior_evidence_contract()

    records = []

    for model_label, model_name, role in MODEL_TARGETS:
        present = (
            model_name in
            before['model_names']
        )

        print(
            'MODEL_TARGET='
            'LABEL:%s|NAME:%s|ROLE:%s|PRESENT:%s' % (
                model_label,
                model_name,
                role,
                yes_no(present),
            )
        )

        if not present:
            record_fatal(
                'REQUIRED_MODEL_MISSING',
                (
                    '%s:%s' % (
                        model_label,
                        model_name,
                    )
                ),
            )
            continue

        try:
            records.append(
                audit_model(
                    model_label,
                    model_name,
                    role,
                    mdb.models[
                        model_name
                    ],
                )
            )
        except Exception as exc:
            record_fatal(
                'UNEXPECTED_MODEL_AUDIT_EXCEPTION',
                (
                    '%s:%s:%s' % (
                        model_label,
                        type_name(exc),
                        one_line(exc),
                    )
                ),
            )
            print(
                'UNEXPECTED_MODEL_AUDIT_TRACEBACK_BEGIN'
            )
            print(
                traceback.format_exc()
            )
            print(
                'UNEXPECTED_MODEL_AUDIT_TRACEBACK_END'
            )

    audit_cross_model_closure(
        records
    )

    resolution_pass = (
        essential_resolution_pass(
            records
        )
    )

    after = mdb_snapshot()
    read_only_pass = snapshot_equal(
        before,
        after,
    )

    print_failure_summary()

    print(
        'AUDIT_WARNING_COUNT=%d' %
        len(AUDIT_WARNINGS)
    )
    print(
        'AUDIT_FATAL_COUNT=%d' %
        len(AUDIT_FATALS)
    )
    print(
        'CORE_OBJECT_RESOLUTION_PASS=%s' %
        yes_no(resolution_pass)
    )
    print(
        'SOURCE_READ_ONLY_INVARIANTS_FINAL=%s' %
        yes_no(read_only_pass)
    )
    print(
        'COMPREHENSIVE_AUDIT_COMPLETED=%s' %
        yes_no(
            len(records) > 0 and
            len(AUDIT_FATALS) == 0
        )
    )
    print(
        'MEMBER_PROBE_FAILURES_ARE_NONFATAL_DIAGNOSTICS=YES'
    )
    print(
        'DB_AND_DB_JIAO_EXCLUDED_FROM_PARAMETRIC_CORE=YES'
    )
    print(
        'DB_AND_DB_JIAO_TOPOLOGY_CLOSURE_GATE=DISABLED'
    )
    print(
        'CORE_DEPENDENCY_GRAPH_DATA_COLLECTION_COMPLETE=%s' %
        yes_no(
            len(records) == len(
                MODEL_TARGETS
            ) and
            len(AUDIT_FATALS) == 0
        )
    )

    next_authorized = (
        len(records) == len(
            MODEL_TARGETS
        ) and
        len(AUDIT_FATALS) == 0 and
        resolution_pass and
        read_only_pass
    )

    print(
        'T120_T360_CORE_PARAMETER_SCHEMA_GENERATION_AUTHORIZED=%s' %
        yes_no(next_authorized)
    )
    print(
        'SEMANTIC_REGION_CONTRACT_GENERATION_AUTHORIZED=%s' %
        yes_no(next_authorized)
    )
    print(
        'R2019X_COMPREHENSIVE_API_CAPABILITY_MATRIX_'
        'GENERATION_AUTHORIZED=%s' %
        yes_no(next_authorized)
    )
    print(
        'FORMAL_PARAMETRIC_MODEL_BUILD_AUTHORIZED=NO'
    )

    if next_authorized:
        print(
            'NEXT_STEP='
            'GENERATE_CORE_PARAMETER_SCHEMA_SEMANTIC_REGION_'
            'CONTRACT_AND_SINGLE_R2019X_API_CAPABILITY_MATRIX'
        )
        print(
            'UCFT_CORE_FIVE_OBJECT_COMPREHENSIVE_'
            'READ_ONLY_COGNITION_AND_DEPENDENCY_AUDIT=PASS'
        )
    else:
        print(
            'NEXT_STEP='
            'REVIEW_ONLY_FATAL_AND_CORE_RESOLUTION_ITEMS_'
            'WITHOUT_REAUDITING_DEPRECATED_DB_TOPOLOGY'
        )
        print(
            'UCFT_CORE_FIVE_OBJECT_COMPREHENSIVE_'
            'READ_ONLY_COGNITION_AND_DEPENDENCY_AUDIT=PARTIAL_OR_FAILED_SAFE'
        )

    print(
        'SCRIPT_END=NORMAL'
    )


if __name__ == '__main__':
    main()

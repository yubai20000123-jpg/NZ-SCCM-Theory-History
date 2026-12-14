# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
    'MAIN_AUDIT_REV2.py')
SCRIPT_REVISION = 2

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

CANONICAL_T360_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\Job_UCFT_T360_GS_EXPLICIT.inp')
CANONICAL_T360_INPUT_SHA256 = (
    '3468bc298654d681b94485ed0e9367e95a72825d98aaa3c3292cbdc8d78ce7d4')

MODEL_TARGETS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        {
            'Coupling': 2,
            'EmbeddedRegion': 1,
            'ShellSolidCoupling': 2,
            'Tie': 36,
        },
        {
            'SurfaceToSurfaceStd': 20,
        },
        {
            'ContactProperty': 2,
        },
        'KEYWORDBLOCK',
        703,
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        {
            'Coupling': 2,
            'EmbeddedRegion': 1,
            'ShellSolidCoupling': 2,
            'Tie': 40,
        },
        {
            'SurfaceToSurfaceStd': 16,
        },
        {
            'ContactProperty': 2,
        },
        'KEYWORDBLOCK',
        703,
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        {
            'Coupling': 2,
            'EmbeddedRegion': 1,
            'Tie': 40,
        },
        {
            'SurfaceToSurfaceExp': 16,
        },
        {
            'ContactProperty': 2,
        },
        'KEYWORDBLOCK',
        762,
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        {
            'Coupling': 2,
            'EmbeddedRegion': 1,
            'Tie': 40,
        },
        {
            'SurfaceToSurfaceExp': 16,
        },
        {
            'ContactProperty': 2,
        },
        'CANONICAL_EXTERNAL_INPUT',
        0,
    ),
)

SOURCE_RELATION_KEYWORDS = (
    'CONTACT PAIR',
    'COUPLING',
    'EMBEDDED ELEMENT',
    'FRICTION',
    'KINEMATIC',
    'SHELL TO SOLID COUPLING',
    'SURFACE BEHAVIOR',
    'SURFACE INTERACTION',
    'TIE',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MEMBER = 'NONE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL = 'NONE'
CURRENT_REPOSITORY = 'NONE'
CURRENT_OBJECT_KEY = 'NONE'
CURRENT_SOURCE_ROUTE = 'NONE'
CURRENT_SOURCE_INDEX = -1


class AuditContractError(Exception):
    pass


try:
    TEXT_TYPE = unicode
    BINARY_TYPE = str
except NameError:
    TEXT_TYPE = str
    BINARY_TYPE = bytes


def set_context(
        stage,
        member,
        object_type,
        model_name,
        repository_name,
        object_key,
        source_route,
        source_index):

    global CURRENT_STAGE
    global CURRENT_MEMBER
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL
    global CURRENT_REPOSITORY
    global CURRENT_OBJECT_KEY
    global CURRENT_SOURCE_ROUTE
    global CURRENT_SOURCE_INDEX

    CURRENT_STAGE = stage
    CURRENT_MEMBER = member
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL = model_name
    CURRENT_REPOSITORY = repository_name
    CURRENT_OBJECT_KEY = object_key
    CURRENT_SOURCE_ROUTE = source_route
    CURRENT_SOURCE_INDEX = source_index


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def type_name(value):
    return type(value).__name__


def type_qualified_name(value):
    return '%s.%s' % (
        type(value).__module__,
        type(value).__name__,
    )


def value_bytes(value):
    if isinstance(value, BINARY_TYPE):
        return value

    if isinstance(value, TEXT_TYPE):
        return value.encode('utf-8')

    return TEXT_TYPE(value).encode(
        'utf-8')


def ascii_safe(value):
    if isinstance(value, TEXT_TYPE):
        return value.encode(
            'ascii',
            'backslashreplace')

    if isinstance(value, BINARY_TYPE):
        try:
            text = value.decode('utf-8')
        except UnicodeDecodeError:
            text = value.decode('latin-1')

        return text.encode(
            'ascii',
            'backslashreplace')

    return TEXT_TYPE(value).encode(
        'ascii',
        'backslashreplace')


def sha256_bytes(data):
    return hashlib.sha256(
        data).hexdigest()


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            str(value)))


def sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort(
        key=str)
    return tuple(keys)


def type_count_map(repository):
    counts = {}
    keys = sorted_keys(repository)
    index = 0

    while index < len(keys):
        runtime_type = type_name(
            repository[keys[index]])
        counts[runtime_type] = (
            counts.get(
                runtime_type,
                0) + 1)
        index += 1

    return counts


def count_text(counts):
    if not counts:
        return 'NONE'

    names = list(counts.keys())
    names.sort()
    values = []
    index = 0

    while index < len(names):
        name = names[index]
        values.append(
            '%s=%d' % (
                name,
                counts[name],
            ))
        index += 1

    return ';'.join(values)


def repository_signature(repository):
    keys = sorted_keys(repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        records.append(
            (
                str(key),
                type_qualified_name(
                    repository[key]),
            ))
        index += 1

    return tuple(records)


def keyword_block_signature(keyword_block):
    blocks = keyword_block.sieBlocks
    hashes = []
    index = 0

    while index < len(blocks):
        hashes.append(
            sha256_bytes(
                value_bytes(
                    blocks[index])))
        index += 1

    return (
        str(keyword_block.edited),
        str(keyword_block.lastSynchCount),
        len(blocks),
        tuple(hashes),
    )


def file_signature(file_path):
    stream = open(
        file_path,
        'rb')

    try:
        data = stream.read()
    finally:
        stream.close()

    return (
        os.path.getsize(file_path),
        os.path.getmtime(file_path),
        sha256_bytes(data),
    )


def capture_snapshot():
    model_names = list(
        mdb.models.keys())
    model_names.sort()

    job_names = list(
        mdb.jobs.keys())
    job_names.sort()

    model_records = []
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        model = mdb.models[
            model_name]
        assembly = model.rootAssembly

        model_records.append(
            (
                model_label,
                model_name,
                repository_signature(
                    model.constraints),
                repository_signature(
                    model.interactions),
                repository_signature(
                    model.interactionProperties),
                repository_signature(
                    assembly.allSets),
                repository_signature(
                    assembly.allSurfaces),
                repository_signature(
                    assembly.allInternalSets),
                repository_signature(
                    assembly.allInternalSurfaces),
                keyword_block_signature(
                    model.keywordBlock),
            ))

        target_index += 1

    return {
        'model_names':
            tuple(model_names),
        'job_names':
            tuple(job_names),
        'job_repository':
            repository_signature(
                mdb.jobs),
        'mdb_path':
            str(mdb.pathName),
        'working_directory':
            str(os.getcwd()),
        'model_records':
            tuple(model_records),
        'canonical_input':
            file_signature(
                CANONICAL_T360_INPUT_PATH),
    }


def compare_snapshots(
        before_snapshot,
        after_snapshot):

    checks = (
        (
            'MODEL_NAMES_UNCHANGED',
            before_snapshot[
                'model_names'] ==
            after_snapshot[
                'model_names'],
        ),
        (
            'JOB_NAMES_UNCHANGED',
            before_snapshot[
                'job_names'] ==
            after_snapshot[
                'job_names'],
        ),
        (
            'JOB_REPOSITORY_UNCHANGED',
            before_snapshot[
                'job_repository'] ==
            after_snapshot[
                'job_repository'],
        ),
        (
            'MDB_PATH_NAME_UNCHANGED',
            before_snapshot[
                'mdb_path'] ==
            after_snapshot[
                'mdb_path'],
        ),
        (
            'WORKING_DIRECTORY_UNCHANGED',
            before_snapshot[
                'working_directory'] ==
            after_snapshot[
                'working_directory'],
        ),
        (
            'AUDITED_MODEL_AND_ASSEMBLY_'
            'REPOSITORIES_UNCHANGED',
            before_snapshot[
                'model_records'] ==
            after_snapshot[
                'model_records'],
        ),
        (
            'CANONICAL_T360_INPUT_FILE_UNCHANGED',
            before_snapshot[
                'canonical_input'] ==
            after_snapshot[
                'canonical_input'],
        ),
    )

    all_pass = True
    index = 0

    while index < len(checks):
        name = checks[index][0]
        value = checks[index][1]

        print('%s=%s' % (
            name,
            yes_no(value),
        ))

        if not value:
            all_pass = False

        index += 1

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if all_pass else
        'FAIL'))

    return all_pass


def validate_exact_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'NONE',
        'Mdb',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('EXACT_TARGET_VALIDATION_BEGIN')

    path_match = (
        normalize_path(
            EXPECTED_CAE_PATH) ==
        normalize_path(
            mdb.pathName))
    canonical_file_present = (
        os.path.isfile(
            CANONICAL_T360_INPUT_PATH))

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))
    print('CANONICAL_T360_INPUT_FILE_PRESENT=%s' % yes_no(
        canonical_file_present))

    if not path_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    if not canonical_file_present:
        raise AuditContractError(
            'CANONICAL_T360_INPUT_FILE_MISSING')

    model_names = set(
        mdb.models.keys())
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        present = (
            model_name in model_names)

        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(present),
        ))

        if not present:
            raise AuditContractError(
                'REQUIRED_MODEL_MISSING')

        target_index += 1

    canonical_hash = (
        file_signature(
            CANONICAL_T360_INPUT_PATH)[2])
    canonical_hash_match = (
        canonical_hash ==
        CANONICAL_T360_INPUT_SHA256)

    print('CANONICAL_T360_INPUT_SHA256=%s' % (
        canonical_hash))
    print('CANONICAL_T360_INPUT_SHA256_MATCH=%s' % yes_no(
        canonical_hash_match))

    if not canonical_hash_match:
        raise AuditContractError(
            'CANONICAL_T360_INPUT_HASH_MISMATCH')

    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')


def validate_inventory_lock():
    set_context(
        'VALIDATE_INVENTORY_LOCK',
        'NONE',
        'Repository',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('PART_B_INVENTORY_LOCK_BEGIN')

    all_match = True
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        expected_constraints = target[2]
        expected_interactions = target[3]
        expected_properties = target[4]
        expected_route = target[5]
        expected_blocks = target[6]
        model = mdb.models[
            model_name]

        actual_constraints = (
            type_count_map(
                model.constraints))
        actual_interactions = (
            type_count_map(
                model.interactions))
        actual_properties = (
            type_count_map(
                model.interactionProperties))
        block_count = len(
            model.keywordBlock.sieBlocks)

        constraints_match = (
            actual_constraints ==
            expected_constraints)
        interactions_match = (
            actual_interactions ==
            expected_interactions)
        properties_match = (
            actual_properties ==
            expected_properties)
        block_match = (
            block_count ==
            expected_blocks)

        print('MODEL_PART_B_INVENTORY_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print('EXPECTED_CONSTRAINT_TYPES=%s' % (
            count_text(
                expected_constraints)))
        print('ACTUAL_CONSTRAINT_TYPES=%s' % (
            count_text(
                actual_constraints)))
        print('CONSTRAINT_TYPES_MATCH=%s' % yes_no(
            constraints_match))
        print('EXPECTED_INTERACTION_TYPES=%s' % (
            count_text(
                expected_interactions)))
        print('ACTUAL_INTERACTION_TYPES=%s' % (
            count_text(
                actual_interactions)))
        print('INTERACTION_TYPES_MATCH=%s' % yes_no(
            interactions_match))
        print('EXPECTED_INTERACTION_PROPERTY_TYPES=%s' % (
            count_text(
                expected_properties)))
        print('ACTUAL_INTERACTION_PROPERTY_TYPES=%s' % (
            count_text(
                actual_properties)))
        print('INTERACTION_PROPERTY_TYPES_MATCH=%s' % yes_no(
            properties_match))
        print('EXPECTED_SOURCE_ROUTE=%s' % (
            expected_route))
        print('EXPECTED_SIEBLOCK_COUNT=%d' % (
            expected_blocks))
        print('ACTUAL_SIEBLOCK_COUNT=%d' % (
            block_count))
        print('SOURCE_ROUTE_BLOCK_COUNT_MATCH=%s' % yes_no(
            block_match))
        print('MODEL_PART_B_INVENTORY_END')

        if not (
            constraints_match and
            interactions_match and
            properties_match and
            block_match
        ):
            all_match = False

        target_index += 1

    print('PART_B_INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        all_match))
    print('PART_B_INVENTORY_LOCK_END')

    return all_match


def keyword_name_from_line(line):
    value = line.strip()

    if not value.startswith('*'):
        return ''

    if value.startswith('**'):
        return ''

    value = value[1:]
    comma_index = value.find(',')

    if comma_index >= 0:
        value = value[
            :comma_index]

    return value.strip().upper()


def read_source_text(
        model_label,
        model_name,
        source_route):

    if source_route == (
            'CANONICAL_EXTERNAL_INPUT'):

        set_context(
            'READ_CANONICAL_T360_SOURCE',
            'binary_content',
            'InputFile',
            model_name,
            'NONE',
            'NONE',
            source_route,
            -1)

        stream = open(
            CANONICAL_T360_INPUT_PATH,
            'rb')

        try:
            data = stream.read()
        finally:
            stream.close()

        try:
            text = data.decode('utf-8')
        except UnicodeDecodeError:
            text = data.decode(
                'latin-1')

        return (
            text,
            'CANONICAL_EXTERNAL_INPUT')
    else:
        blocks = (
            mdb.models[
                model_name].
            keywordBlock.sieBlocks)
        text_blocks = []
        index = 0

        while index < len(blocks):
            block = blocks[index]

            if isinstance(
                    block,
                    TEXT_TYPE):

                text_blocks.append(
                    block)
            elif isinstance(
                    block,
                    BINARY_TYPE):

                try:
                    text_blocks.append(
                        block.decode(
                            'utf-8'))
                except UnicodeDecodeError:
                    text_blocks.append(
                        block.decode(
                            'latin-1'))
            else:
                text_blocks.append(
                    TEXT_TYPE(
                        block))

            index += 1

        return (
            '\n'.join(
                text_blocks),
            'KEYWORDBLOCK')


def print_failure_context():
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'MAIN_AUDIT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MEMBER_NAME=%s' % (
        CURRENT_MEMBER))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL))
    print('FAILED_REPOSITORY_NAME=%s' % (
        CURRENT_REPOSITORY))
    print('FAILED_OBJECT_KEY=%s' % (
        CURRENT_OBJECT_KEY))
    print('FAILED_SOURCE_ROUTE=%s' % (
        CURRENT_SOURCE_ROUTE))
    print('FAILED_SOURCE_INDEX=%d' % (
        CURRENT_SOURCE_INDEX))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


EXPECTED_T360_SOURCE_ONLY_TIES = (
    (
        'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
        'STEEL_LOAD_END_ALL_NODE_SURF_TIED',
        'GS_LOAD_COMPLETE_FACE_SURF_TIED',
        'STEEL_LOAD_END_ALL_NODES_TIED',
    ),
    (
        'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
        'STEEL_FIX_END_ALL_NODE_SURF_TIED',
        'GS_FIX_COMPLETE_FACE_SURF_TIED',
        'STEEL_FIX_END_ALL_NODES_TIED',
    ),
)


def main_keyword_parameters(keyword_line):
    parts = keyword_line.split(',')
    parameters = {}
    flags = []
    index = 1

    while index < len(parts):
        item = parts[index].strip()

        if item:
            pair = item.split(
                '=',
                1)

            if len(pair) == 2:
                parameters[
                    pair[0].strip().upper()] = (
                        pair[1].strip())
            else:
                flags.append(
                    item.upper())

        index += 1

    return (
        parameters,
        tuple(flags),
    )


def main_source_data_lines(
        lines,
        keyword_index):

    result = []
    index = keyword_index + 1

    while index < len(lines):
        value = lines[index].strip()

        if value.startswith('*'):
            break

        if (
                value and
                not value.startswith('**')
        ):
            result.append(value)

        index += 1

    return tuple(result)


def main_preceding_comments(
        lines,
        keyword_index):

    start = keyword_index

    while (
        start > 0 and
        lines[start - 1].
        lstrip().startswith('**')
    ):
        start -= 1

    return tuple(
        lines[start:keyword_index])


def main_comment_interaction_name(
        comments):

    index = 0

    while index < len(comments):
        value = comments[index]
        marker = 'Interaction:'
        marker_index = value.find(marker)

        if marker_index >= 0:
            return value[
                marker_index +
                len(marker):].strip()

        index += 1

    return 'NONE'


def main_region_pair(
        data_lines):

    if not data_lines:
        return (
            'NONE',
            'NONE',
        )

    values = data_lines[0].split(',')

    if len(values) < 2:
        return (
            values[0].strip()
            if values else
            'NONE',
            'NONE',
        )

    return (
        values[0].strip(),
        values[1].strip(),
    )


def main_parse_source_model(
        model_label,
        model_name,
        source_route):

    set_context(
        'PART_B_MAIN_PARSE_SOURCE_MODEL',
        'keyword_parameters;data_lines;step_scope',
        'SourceText',
        model_name,
        'NONE',
        'NONE',
        source_route,
        -1)

    text, actual_route = (
        read_source_text(
            model_label,
            model_name,
            source_route))
    lines = text.splitlines()
    counts = {}
    ties = []
    contact_pairs = []
    properties = {}
    current_step = 'Initial'
    current_property = 'NONE'
    index = 0

    while index < len(lines):
        line = lines[index]
        keyword = keyword_name_from_line(
            line)

        if keyword:
            counts[keyword] = (
                counts.get(
                    keyword,
                    0) + 1)
            parameters, flags = (
                main_keyword_parameters(
                    line))
            data_lines = (
                main_source_data_lines(
                    lines,
                    index))
            comments = (
                main_preceding_comments(
                    lines,
                    index))

            if keyword == 'STEP':
                current_step = (
                    parameters.get(
                        'NAME',
                        'UNNAMED_STEP'))
                current_property = 'NONE'
            elif keyword == 'END STEP':
                current_property = 'NONE'
            elif keyword == 'SURFACE INTERACTION':
                property_name = (
                    parameters.get(
                        'NAME',
                        'NONE'))
                current_property = (
                    property_name)

                if property_name in properties:
                    raise AuditContractError(
                        'DUPLICATE_SOURCE_CONTACT_PROPERTY_NAME')

                properties[
                    property_name] = {
                        'name':
                            property_name,
                        'line_number':
                            index + 1,
                        'keyword_line':
                            line.strip(),
                        'friction_records':
                            [],
                        'normal_records':
                            [],
                    }
            elif keyword == 'FRICTION':
                if current_property == 'NONE':
                    raise AuditContractError(
                        'FRICTION_WITHOUT_SURFACE_INTERACTION_PARENT')

                properties[
                    current_property][
                        'friction_records'].append(
                            {
                                'line_number':
                                    index + 1,
                                'keyword_line':
                                    line.strip(),
                                'parameters':
                                    parameters,
                                'flags':
                                    flags,
                                'data_lines':
                                    data_lines,
                            })
            elif keyword == 'SURFACE BEHAVIOR':
                if current_property == 'NONE':
                    raise AuditContractError(
                        'SURFACE_BEHAVIOR_WITHOUT_SURFACE_'
                        'INTERACTION_PARENT')

                properties[
                    current_property][
                        'normal_records'].append(
                            {
                                'line_number':
                                    index + 1,
                                'keyword_line':
                                    line.strip(),
                                'parameters':
                                    parameters,
                                'flags':
                                    flags,
                                'data_lines':
                                    data_lines,
                            })
            elif keyword == 'TIE':
                region_1, region_2 = (
                    main_region_pair(
                        data_lines))

                ties.append(
                    {
                        'name':
                            parameters.get(
                                'NAME',
                                'NONE'),
                        'line_number':
                            index + 1,
                        'keyword_line':
                            line.strip(),
                        'parameters':
                            parameters,
                        'flags':
                            flags,
                        'data_lines':
                            data_lines,
                        'region_1':
                            region_1,
                        'region_2':
                            region_2,
                        'step_scope':
                            current_step,
                    })
                current_property = 'NONE'
            elif keyword == 'CONTACT PAIR':
                region_1, region_2 = (
                    main_region_pair(
                        data_lines))
                source_name = (
                    parameters.get(
                        'CPSET',
                        'NONE'))

                if source_name == 'NONE':
                    source_name = (
                        main_comment_interaction_name(
                            comments))

                contact_pairs.append(
                    {
                        'name':
                            source_name,
                        'line_number':
                            index + 1,
                        'keyword_line':
                            line.strip(),
                        'parameters':
                            parameters,
                        'flags':
                            flags,
                        'data_lines':
                            data_lines,
                        'region_1':
                            region_1,
                        'region_2':
                            region_2,
                        'property_name':
                            parameters.get(
                                'INTERACTION',
                                'NONE'),
                        'step_scope':
                            current_step,
                    })
                current_property = 'NONE'
            elif keyword in (
                    'COUPLING',
                    'EMBEDDED ELEMENT',
                    'SHELL TO SOLID COUPLING',
                    'BOUNDARY',
                    'CLOAD',
                    'DLOAD',
                    'DSLOAD',
                    'OUTPUT',
                    'FIELD OUTPUT',
                    'HISTORY OUTPUT',
            ):
                current_property = 'NONE'

        index += 1

    print('PART_B_MAIN_SOURCE_MODEL_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SOURCE_ROUTE=%s' % actual_route)
    print('SOURCE_TIE_COUNT=%d' % len(ties))
    print('SOURCE_CONTACT_PAIR_COUNT=%d' % (
        len(contact_pairs)))
    print('SOURCE_CONTACT_PROPERTY_COUNT=%d' % (
        len(properties)))
    print('SOURCE_FRICTION_COUNT=%d' % (
        counts.get(
            'FRICTION',
            0)))
    print('SOURCE_SURFACE_BEHAVIOR_COUNT=%d' % (
        counts.get(
            'SURFACE BEHAVIOR',
            0)))
    print('PART_B_MAIN_SOURCE_MODEL_END')

    return {
        'route':
            actual_route,
        'counts':
            counts,
        'ties':
            tuple(ties),
        'contact_pairs':
            tuple(contact_pairs),
        'properties':
            properties,
    }


def main_parse_all_sources():
    print('PART_B_MAIN_SOURCE_PARSE_BEGIN')

    records = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        records[
            target[0]] = (
                main_parse_source_model(
                    target[0],
                    target[1],
                    target[5]))
        target_index += 1

    print('PART_B_MAIN_SOURCE_PARSE_END')

    return records


def main_region_first_item(
        region_value,
        role_name,
        model_name,
        object_key):

    runtime_type = type_name(
        region_value)

    if (
            runtime_type != 'tuple' or
            len(region_value) != 5
    ):
        set_context(
            'PART_B_MAIN_READ_REGION',
            role_name,
            runtime_type,
            model_name,
            'NONE',
            object_key,
            'MODEL_REPOSITORY',
            -1)
        raise AuditContractError(
            'REGION_TUPLE_CONTRACT_FAILED')

    return str(
        region_value[0])


def main_identifier_normalized(
        value):

    return str(
        value).strip().upper()


def main_identifier_equal(
        left_value,
        right_value):

    return (
        main_identifier_normalized(
            left_value) ==
        main_identifier_normalized(
            right_value))


def main_name_variants(
        value):

    normalized = (
        main_identifier_normalized(
            value))
    variants = [
        normalized,
    ]

    if normalized.endswith(
            '-1'):
        variants.append(
            normalized[:-2])
    else:
        variants.append(
            normalized + '-1')

    return tuple(
        variants)


def main_name_compatible(
        repository_name,
        source_name):

    repository_variants = (
        main_name_variants(
            repository_name))
    source_variants = (
        main_name_variants(
            source_name))
    repository_index = 0

    while repository_index < len(
            repository_variants):

        source_index = 0

        while source_index < len(
                source_variants):

            if (
                repository_variants[
                    repository_index] ==
                source_variants[
                    source_index]
            ):
                return True

            source_index += 1

        repository_index += 1

    return False


def main_contact_pair_source_order(
        interaction_runtime_type):

    if interaction_runtime_type == (
            'SurfaceToSurfaceStd'):
        return 'SECONDARY_MAIN'

    if interaction_runtime_type == (
            'SurfaceToSurfaceExp'):
        return 'CURRENT_MODEL_FIRST_SECOND_MATCHES_MASTER_SLAVE'

    raise AuditContractError(
        'UNSUPPORTED_INTERACTION_RUNTIME_TYPE_'
        'FOR_CONTACT_PAIR_SOURCE_ORDER')


def main_contact_pair_region_match(
        repository_record,
        source_record):

    runtime_type = (
        repository_record[
            'runtime_type'])

    if runtime_type == (
            'SurfaceToSurfaceStd'):

        return (
            main_identifier_equal(
                source_record[
                    'region_1'],
                repository_record[
                    'slave']) and
            main_identifier_equal(
                source_record[
                    'region_2'],
                repository_record[
                    'master']))

    if runtime_type == (
            'SurfaceToSurfaceExp'):

        return (
            main_identifier_equal(
                source_record[
                    'region_1'],
                repository_record[
                    'master']) and
            main_identifier_equal(
                source_record[
                    'region_2'],
                repository_record[
                    'slave']))

    raise AuditContractError(
        'UNSUPPORTED_INTERACTION_RUNTIME_TYPE_'
        'FOR_CONTACT_PAIR_REGION_MATCH')


def main_repository_tie_records(
        model_name):

    repository = (
        mdb.models[
            model_name].
        constraints)
    keys = sorted_keys(
        repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        object_value = repository[key]

        if type_name(
                object_value) == 'Tie':

            set_context(
                'PART_B_MAIN_READ_TIE',
                'name;master;slave;suppressed;adjust;'
                'positionToleranceMethod;positionTolerance;'
                'tieRotations;constraintRatioMethod;'
                'constraintRatio;constraintEnforcement;thickness',
                'Tie',
                model_name,
                'constraints',
                str(key),
                'MODEL_REPOSITORY',
                -1)

            record = {
                'key':
                    str(key),
                'name':
                    str(
                        object_value.name),
                'master':
                    main_region_first_item(
                        object_value.master,
                        'MASTER',
                        model_name,
                        str(key)),
                'slave':
                    main_region_first_item(
                        object_value.slave,
                        'SLAVE',
                        model_name,
                        str(key)),
                'suppressed':
                    str(
                        object_value.suppressed),
                'adjust':
                    str(
                        object_value.adjust),
                'position_tolerance_method':
                    str(
                        object_value.positionToleranceMethod),
                'position_tolerance':
                    str(
                        object_value.positionTolerance),
                'tie_rotations':
                    str(
                        object_value.tieRotations),
                'constraint_ratio_method':
                    str(
                        object_value.constraintRatioMethod),
                'constraint_ratio':
                    str(
                        object_value.constraintRatio),
                'constraint_enforcement':
                    str(
                        object_value.constraintEnforcement),
                'thickness':
                    str(
                        object_value.thickness),
            }
            records.append(record)

        index += 1

    return tuple(records)


def main_audit_tie_source_closure(
        source_records):

    print('PART_B_MAIN_TIE_SOURCE_CLOSURE_BEGIN')

    all_models_close = True
    all_t360_source_only_exact = True
    results = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        repository_records = (
            main_repository_tie_records(
                model_name))
        source_ties = list(
            source_records[
                model_label][
                    'ties'])
        matched_source_indices = set()
        unmatched_repository = []
        repository_index = 0

        print('MODEL_TIE_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('SOURCE_IDENTIFIER_COMPARISON='
              'ASCII_CASE_INSENSITIVE')
        print('OBJECT_NAME_COMPATIBILITY='
              'EXACT_OR_SINGLE_TRAILING_DASH_ONE_WITH_'
              'UNIQUE_CANDIDATE')

        while repository_index < len(
                repository_records):

            repository_record = (
                repository_records[
                    repository_index])
            candidates = []
            source_index = 0

            while source_index < len(
                    source_ties):

                source_record = source_ties[
                    source_index]

                if (
                    main_name_compatible(
                        repository_record[
                            'name'],
                        source_record[
                            'name']) and
                    main_identifier_equal(
                        source_record[
                            'region_1'],
                        repository_record[
                            'slave']) and
                    main_identifier_equal(
                        source_record[
                            'region_2'],
                        repository_record[
                            'master'])
                ):
                    candidates.append(
                        source_index)

                source_index += 1

            print('TIE_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('REPOSITORY_TIE_KEY=%s' % (
                ascii_safe(
                    repository_record[
                        'key'])))
            print('REPOSITORY_MASTER=%s' % (
                ascii_safe(
                    repository_record[
                        'master'])))
            print('REPOSITORY_SLAVE=%s' % (
                ascii_safe(
                    repository_record[
                        'slave'])))
            print('MATCHED_SOURCE_TIE_COUNT=%d' % (
                len(candidates)))

            if len(candidates) == 1:
                source_index = candidates[0]
                source_record = source_ties[
                    source_index]
                matched_source_indices.add(
                    source_index)

                print('SOURCE_TIE_NAME=%s' % (
                    ascii_safe(
                        source_record[
                            'name'])))
                print('SOURCE_TIE_LINE_NUMBER=%d' % (
                    source_record[
                        'line_number']))
                print('SOURCE_REGION_1=%s' % (
                    ascii_safe(
                        source_record[
                            'region_1'])))
                print('SOURCE_REGION_2=%s' % (
                    ascii_safe(
                        source_record[
                            'region_2'])))
                print('SOURCE_TIE_STEP_SCOPE=%s' % (
                    ascii_safe(
                        source_record[
                            'step_scope'])))
                print('TIE_SOURCE_MAPPING=PASS')
            else:
                unmatched_repository.append(
                    repository_record[
                        'key'])
                print('TIE_SOURCE_MAPPING=FAIL')

            print('TIE_SOURCE_MAPPING_RECORD_END')
            repository_index += 1

        source_only = []
        source_index = 0

        while source_index < len(
                source_ties):

            if source_index not in (
                    matched_source_indices):

                source_only.append(
                    source_ties[
                        source_index])

            source_index += 1

        print('REPOSITORY_TIE_COUNT=%d' % (
            len(repository_records)))
        print('SOURCE_TIE_COUNT=%d' % (
            len(source_ties)))
        print('UNMATCHED_REPOSITORY_TIE_COUNT=%d' % (
            len(unmatched_repository)))
        print('SOURCE_ONLY_TIE_COUNT=%d' % (
            len(source_only)))

        source_only_index = 0

        while source_only_index < len(
                source_only):

            source_record = source_only[
                source_only_index]
            print('SOURCE_ONLY_TIE_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('SOURCE_ONLY_TIE_NAME=%s' % (
                ascii_safe(
                    source_record[
                        'name'])))
            print('SOURCE_ONLY_TIE_LINE_NUMBER=%d' % (
                source_record[
                    'line_number']))
            print('SOURCE_ONLY_TIE_REGION_1=%s' % (
                ascii_safe(
                    source_record[
                        'region_1'])))
            print('SOURCE_ONLY_TIE_REGION_2=%s' % (
                ascii_safe(
                    source_record[
                        'region_2'])))
            print('SOURCE_ONLY_TIE_TIED_NSET=%s' % (
                ascii_safe(
                    source_record[
                        'parameters'].get(
                            'TIED NSET',
                            'NONE'))))
            print('SOURCE_ONLY_TIE_KEYWORD_LINE=%s' % (
                ascii_safe(
                    source_record[
                        'keyword_line'])))
            print('SOURCE_ONLY_TIE_RECORD_END')
            source_only_index += 1

        model_close = (
            len(unmatched_repository) == 0)

        if model_label == (
                'T360_ANALYSIS'):

            actual_signature = []
            source_only_index = 0

            while source_only_index < len(
                    source_only):

                source_record = source_only[
                    source_only_index]
                actual_signature.append(
                    (
                        source_record[
                            'name'],
                        source_record[
                            'region_1'],
                        source_record[
                            'region_2'],
                        source_record[
                            'parameters'].get(
                                'TIED NSET',
                                'NONE'),
                    ))
                source_only_index += 1

            actual_signature.sort()
            expected_signature = list(
                EXPECTED_T360_SOURCE_ONLY_TIES)
            expected_signature.sort()
            t360_exact = (
                tuple(actual_signature) ==
                tuple(expected_signature))

            print('T360_ANALYSIS_SOURCE_ONLY_TIE_'
                  'EXACT_SIGNATURE_MATCH=%s' % yes_no(
                      t360_exact))

            if not t360_exact:
                all_t360_source_only_exact = False
                model_close = False
        else:
            no_source_only = (
                len(source_only) == 0)
            print('NON_T360_ANALYSIS_SOURCE_ONLY_TIE_'
                  'COUNT_ZERO=%s' % yes_no(
                      no_source_only))

            if not no_source_only:
                model_close = False

        print('MODEL_TIE_SOURCE_CLOSURE=%s' % yes_no(
            model_close))
        print('MODEL_TIE_SOURCE_CLOSURE_END')

        if not model_close:
            all_models_close = False

        results[
            model_label] = {
                'repository_records':
                    repository_records,
                'source_only':
                    tuple(source_only),
                'required_contract':
                    model_close,
            }
        target_index += 1

    required_contract = (
        all_models_close and
        all_t360_source_only_exact)

    print('ALL_MODEL_TIE_SOURCE_MAPPINGS_CLOSE=%s' % yes_no(
        all_models_close))
    print('T360_ANALYSIS_TWO_SOURCE_ONLY_TIES_'
          'EXACTLY_IDENTIFIED=%s' % yes_no(
              all_t360_source_only_exact))
    print('PART_B_MAIN_TIE_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        required_contract))
    print('PART_B_MAIN_TIE_SOURCE_CLOSURE_END')

    return {
        'records':
            results,
        'required_contract':
            required_contract,
    }


def main_repository_interaction_records(
        model_name):

    repository = (
        mdb.models[
            model_name].
        interactions)
    keys = sorted_keys(
        repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        object_value = repository[key]
        runtime_type = type_name(
            object_value)

        set_context(
            'PART_B_MAIN_READ_INTERACTION',
            'name;master;slave;sliding;suppressed;'
            'type_specific_verified_members',
            runtime_type,
            model_name,
            'interactions',
            str(key),
            'MODEL_REPOSITORY',
            -1)

        record = {
            'key':
                str(key),
            'name':
                str(
                    object_value.name),
            'runtime_type':
                runtime_type,
            'master':
                main_region_first_item(
                    object_value.master,
                    'MASTER',
                    model_name,
                    str(key)),
            'slave':
                main_region_first_item(
                    object_value.slave,
                    'SLAVE',
                    model_name,
                    str(key)),
            'sliding':
                str(
                    object_value.sliding),
            'suppressed':
                str(
                    object_value.suppressed),
        }

        if runtime_type == (
                'SurfaceToSurfaceStd'):

            record[
                'type_signature'] = (
                    str(
                        object_value.enforcement),
                    str(
                        object_value.thickness),
                    str(
                        object_value.tied),
                    str(
                        object_value.adjustMethod),
                    str(
                        object_value.adjustTolerance),
                    str(
                        object_value.initialClearance),
                )
        elif runtime_type == (
                'SurfaceToSurfaceExp'):

            record[
                'type_signature'] = (
                    str(
                        object_value.mechanicalConstraint),
                    str(
                        object_value.weightingFactorType),
                    str(
                        object_value.weightingFactor),
                    str(
                        object_value.initialClearance),
                )
        else:
            raise AuditContractError(
                'UNSUPPORTED_INTERACTION_RUNTIME_TYPE_'
                'IN_PART_B_MAIN')

        records.append(record)
        index += 1

    return tuple(records)


def main_audit_contact_pair_source_closure(
        source_records):

    print('PART_B_MAIN_CONTACT_PAIR_SOURCE_CLOSURE_BEGIN')

    results = {}
    all_models_close = True
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        repository_records = (
            main_repository_interaction_records(
                model_name))
        source_pairs = list(
            source_records[
                model_label][
                    'contact_pairs'])
        property_keys = set(
            mdb.models[
                model_name].
            interactionProperties.keys())
        matched_source_indices = set()
        unmatched_repository = []
        mapping_by_repository_key = {}
        repository_index = 0

        print('MODEL_CONTACT_PAIR_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while repository_index < len(
                repository_records):

            repository_record = (
                repository_records[
                    repository_index])
            region_candidates = []
            named_candidates = []
            source_index = 0

            while source_index < len(
                    source_pairs):

                source_record = source_pairs[
                    source_index]

                if main_contact_pair_region_match(
                        repository_record,
                        source_record):
                    region_candidates.append(
                        source_index)

                    if main_name_compatible(
                            repository_record[
                                'name'],
                            source_record[
                                'name']):
                        named_candidates.append(
                            source_index)

                source_index += 1

            candidates = (
                named_candidates
                if len(named_candidates) == 1
                else region_candidates)

            print('CONTACT_PAIR_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('REPOSITORY_INTERACTION_KEY=%s' % (
                ascii_safe(
                    repository_record[
                        'key'])))
            print('REPOSITORY_INTERACTION_TYPE=%s' % (
                repository_record[
                    'runtime_type']))
            print('REPOSITORY_MASTER=%s' % (
                ascii_safe(
                    repository_record[
                        'master'])))
            print('REPOSITORY_SLAVE=%s' % (
                ascii_safe(
                    repository_record[
                        'slave'])))
            print('SOURCE_CONTACT_PAIR_REGION_ORDER=%s' % (
                main_contact_pair_source_order(
                    repository_record[
                        'runtime_type'])))
            print('SOURCE_IDENTIFIER_COMPARISON='
                  'ASCII_CASE_INSENSITIVE')
            print('REGION_MATCH_CANDIDATE_COUNT=%d' % (
                len(region_candidates)))
            print('NAME_AND_REGION_MATCH_CANDIDATE_COUNT=%d' % (
                len(named_candidates)))

            if len(candidates) == 1:
                source_index = candidates[0]
                source_record = source_pairs[
                    source_index]
                property_resolves = (
                    source_record[
                        'property_name'] in
                    property_keys)
                matched_source_indices.add(
                    source_index)
                mapping_by_repository_key[
                    repository_record[
                        'key']] = (
                            source_record)

                print('SOURCE_CONTACT_PAIR_NAME=%s' % (
                    ascii_safe(
                        source_record[
                            'name'])))
                print('SOURCE_CONTACT_PAIR_LINE_NUMBER=%d' % (
                    source_record[
                        'line_number']))
                print('SOURCE_REGION_1=%s' % (
                    ascii_safe(
                        source_record[
                            'region_1'])))
                print('SOURCE_REGION_2=%s' % (
                    ascii_safe(
                        source_record[
                            'region_2'])))
                print('SOURCE_CONTACT_PROPERTY_NAME=%s' % (
                    ascii_safe(
                        source_record[
                            'property_name'])))
                print('SOURCE_CONTACT_PROPERTY_RESOLVES=%s' % yes_no(
                    property_resolves))
                print('SOURCE_CONTACT_PAIR_STEP_SCOPE=%s' % (
                    ascii_safe(
                        source_record[
                            'step_scope'])))
                print('SOURCE_CONTACT_PAIR_KEYWORD_LINE=%s' % (
                    ascii_safe(
                        source_record[
                            'keyword_line'])))
                print('CONTACT_PAIR_SOURCE_MAPPING=%s' % yes_no(
                    property_resolves))

                if not property_resolves:
                    unmatched_repository.append(
                        repository_record[
                            'key'])
            else:
                unmatched_repository.append(
                    repository_record[
                        'key'])
                print('CONTACT_PAIR_SOURCE_MAPPING=FAIL')

            print('CONTACT_PAIR_SOURCE_MAPPING_RECORD_END')
            repository_index += 1

        unmatched_source = []
        source_index = 0

        while source_index < len(
                source_pairs):

            if source_index not in (
                    matched_source_indices):

                unmatched_source.append(
                    source_pairs[
                        source_index])

            source_index += 1

        model_close = (
            len(unmatched_repository) == 0 and
            len(unmatched_source) == 0 and
            len(repository_records) ==
            len(source_pairs))

        print('REPOSITORY_INTERACTION_COUNT=%d' % (
            len(repository_records)))
        print('SOURCE_CONTACT_PAIR_COUNT=%d' % (
            len(source_pairs)))
        print('UNMATCHED_REPOSITORY_INTERACTION_COUNT=%d' % (
            len(unmatched_repository)))
        print('UNMATCHED_SOURCE_CONTACT_PAIR_COUNT=%d' % (
            len(unmatched_source)))
        print('MODEL_CONTACT_PAIR_SOURCE_CLOSURE=%s' % yes_no(
            model_close))
        print('MODEL_CONTACT_PAIR_SOURCE_CLOSURE_END')

        if not model_close:
            all_models_close = False

        results[
            model_label] = {
                'repository_records':
                    repository_records,
                'source_mapping':
                    mapping_by_repository_key,
                'required_contract':
                    model_close,
            }
        target_index += 1

    print('ALL_MODEL_CONTACT_PAIR_SOURCE_MAPPINGS_CLOSE=%s' % yes_no(
        all_models_close))
    print('PART_B_MAIN_CONTACT_PAIR_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        all_models_close))
    print('PART_B_MAIN_CONTACT_PAIR_SOURCE_CLOSURE_END')

    return {
        'records':
            results,
        'required_contract':
            all_models_close,
    }


def main_audit_contact_property_source_closure(
        source_records):

    print('PART_B_MAIN_CONTACT_PROPERTY_SOURCE_CLOSURE_BEGIN')

    results = {}
    all_models_close = True
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        repository = (
            mdb.models[
                model_name].
            interactionProperties)
        repository_keys = sorted_keys(
            repository)
        source_properties = (
            source_records[
                model_label][
                    'properties'])
        source_keys = sorted(
            source_properties.keys())
        model_close = (
            tuple(repository_keys) ==
            tuple(source_keys))
        signatures = []
        index = 0

        print('MODEL_CONTACT_PROPERTY_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('REPOSITORY_PROPERTY_KEYS=%s' % (
            ';'.join(
                [str(value)
                 for value in repository_keys])))
        print('SOURCE_PROPERTY_KEYS=%s' % (
            ';'.join(
                [str(value)
                 for value in source_keys])))
        print('PROPERTY_KEY_SET_EXACT_MATCH=%s' % yes_no(
            model_close))

        while index < len(
                repository_keys):

            property_key = repository_keys[
                index]
            property_object = repository[
                property_key]
            runtime_type = type_name(
                property_object)

            if runtime_type != (
                    'ContactProperty'):

                raise AuditContractError(
                    'UNSUPPORTED_CONTACT_PROPERTY_TYPE_'
                    'IN_PART_B_MAIN')

            set_context(
                'PART_B_MAIN_READ_CONTACT_PROPERTY',
                'normalBehavior.pressureOverclosure;'
                'allowSeparation;constraintEnforcementMethod;'
                'contactStiffness;maxStiffness;table',
                runtime_type,
                model_name,
                'interactionProperties',
                str(property_key),
                'MODEL_REPOSITORY',
                -1)

            normal = (
                property_object.normalBehavior)
            source_property = (
                source_properties.get(
                    str(property_key)))
            source_present = (
                source_property is not None)
            friction_count = (
                len(
                    source_property[
                        'friction_records'])
                if source_present else
                0)
            normal_count = (
                len(
                    source_property[
                        'normal_records'])
                if source_present else
                0)
            friction_data = 'NONE'
            friction_source_class = 'UNRESOLVED'
            tangential_source_resolved = False
            source_pressure = 'NONE'

            if source_present:
                if friction_count == 0:
                    friction_source_class = (
                        'FRICTIONLESS_DEFAULT')
                    tangential_source_resolved = True
                elif friction_count == 1:
                    friction_source_class = (
                        'FRICTION_DEFINED')
                    friction_record = (
                        source_property[
                            'friction_records'][0])

                    if friction_record[
                            'data_lines']:
                        friction_data = (
                            friction_record[
                                'data_lines'][0])
                        tangential_source_resolved = True
                else:
                    friction_source_class = (
                        'MULTIPLE_FRICTION_BLOCKS_INVALID')

            if (
                    source_present and
                    normal_count == 1
            ):
                normal_record = (
                    source_property[
                        'normal_records'][0])
                source_pressure = (
                    normal_record[
                        'parameters'].get(
                            'PRESSURE-OVERCLOSURE',
                            'NONE'))

            direct_pressure = str(
                normal.pressureOverclosure)
            pressure_match = (
                source_pressure.upper() ==
                direct_pressure.upper())
            record_close = (
                source_present and
                normal_count == 1 and
                tangential_source_resolved and
                pressure_match)

            print('CONTACT_PROPERTY_SOURCE_MAPPING_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('PROPERTY_KEY=%s' % (
                ascii_safe(
                    property_key)))
            print('PROPERTY_RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    property_object)))
            print('NORMAL_BEHAVIOR_RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    normal)))
            print('SOURCE_PROPERTY_PRESENT=%s' % yes_no(
                source_present))
            print('SOURCE_FRICTION_RECORD_COUNT=%d' % (
                friction_count))
            print('SOURCE_SURFACE_BEHAVIOR_RECORD_COUNT=%d' % (
                normal_count))
            print('SOURCE_FRICTION_FIRST_DATA_LINE=%s' % (
                ascii_safe(
                    friction_data)))
            print('SOURCE_PRESSURE_OVERCLOSURE=%s' % (
                ascii_safe(
                    source_pressure)))
            print('DIRECT_PRESSURE_OVERCLOSURE=%s' % (
                ascii_safe(
                    direct_pressure)))
            print('PRESSURE_OVERCLOSURE_SOURCE_DIRECT_MATCH=%s' % yes_no(
                pressure_match))
            print('DIRECT_ALLOW_SEPARATION=%s' % (
                str(
                    normal.allowSeparation)))
            print('DIRECT_CONSTRAINT_ENFORCEMENT_METHOD=%s' % (
                str(
                    normal.constraintEnforcementMethod)))
            print('DIRECT_CONTACT_STIFFNESS=%s' % (
                str(
                    normal.contactStiffness)))
            print('DIRECT_MAX_STIFFNESS=%s' % (
                str(
                    normal.maxStiffness)))
            print('DIRECT_NORMAL_TABLE=%s' % (
                ascii_safe(
                    normal.table)))
            print('TANGENTIAL_SOURCE_CLASS=%s' % (
                friction_source_class))
            print('FRICTIONLESS_DEFAULT_WITH_ZERO_FRICTION_'
                  'BLOCK_ACCEPTED=%s' % yes_no(
                      friction_count == 0 and
                      tangential_source_resolved))
            print('TANGENTIAL_BEHAVIOR_SOURCE_MAPPING_RESOLVED=%s' % yes_no(
                tangential_source_resolved))
            print('CONTACT_PROPERTY_SOURCE_MAPPING=%s' % yes_no(
                record_close))
            print('CONTACT_PROPERTY_SOURCE_MAPPING_RECORD_END')

            signatures.append(
                (
                    str(property_key),
                    friction_source_class,
                    friction_data,
                    source_pressure,
                    direct_pressure,
                ))

            if not record_close:
                model_close = False

            index += 1

        print('MODEL_CONTACT_PROPERTY_SOURCE_CLOSURE=%s' % yes_no(
            model_close))
        print('MODEL_CONTACT_PROPERTY_SOURCE_CLOSURE_END')

        if not model_close:
            all_models_close = False

        results[
            model_label] = {
                'signatures':
                    tuple(signatures),
                'required_contract':
                    model_close,
            }
        target_index += 1

    print('CONTACTPROPERTY_TANGENTIAL_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('CONTACTPROPERTY_TANGENTIAL_SOURCE_MAPPING_ROUTE='
          'SURFACE_INTERACTION_TO_OPTIONAL_FRICTION_BLOCK')
    print('ALL_MODEL_CONTACT_PROPERTY_SOURCE_MAPPINGS_CLOSE=%s' % yes_no(
        all_models_close))
    print('PART_B_MAIN_CONTACT_PROPERTY_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        all_models_close))
    print('PART_B_MAIN_CONTACT_PROPERTY_SOURCE_CLOSURE_END')

    return {
        'records':
            results,
        'required_contract':
            all_models_close,
    }


def main_expected_interaction_state_type(
        interaction_runtime_type):

    if interaction_runtime_type == (
            'SurfaceToSurfaceStd'):
        return 'SurfaceToSurfaceStdState'

    if interaction_runtime_type == (
            'SurfaceToSurfaceExp'):
        return 'SurfaceToSurfaceExpState'

    raise AuditContractError(
        'UNSUPPORTED_INTERACTION_TYPE_FOR_STATE_MAPPING')


def main_audit_interaction_state_source_closure(
        interaction_mapping_result):

    print('PART_B_MAIN_INTERACTION_STATE_SOURCE_CLOSURE_BEGIN')

    all_models_close = True
    results = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        model = mdb.models[
            model_name]
        interaction_records = (
            interaction_mapping_result[
                'records'][
                    model_label][
                        'repository_records'])
        source_mapping = (
            interaction_mapping_result[
                'records'][
                    model_label][
                        'source_mapping'])
        expected_keys = tuple(
            sorted(
                [record['key']
                 for record in interaction_records]))
        step_keys = sorted_keys(
            model.steps)
        model_close = True
        step_signatures = []
        step_index = 0

        print('MODEL_INTERACTION_STATE_SOURCE_CLOSURE_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while step_index < len(
                step_keys):

            step_key = step_keys[
                step_index]
            repository = (
                model.steps[
                    step_key].
                interactionStates)
            state_keys = tuple(
                [str(value)
                 for value in
                 sorted_keys(
                     repository)])
            key_match = (
                state_keys ==
                expected_keys)
            state_types_match = True
            source_mappings_present = True
            record_index = 0

            while record_index < len(
                    interaction_records):

                interaction_record = (
                    interaction_records[
                        record_index])
                interaction_key = (
                    interaction_record[
                        'key'])
                expected_type = (
                    main_expected_interaction_state_type(
                        interaction_record[
                            'runtime_type']))
                state_present = (
                    interaction_key in
                    repository)
                source_record = (
                    source_mapping.get(
                        interaction_key))
                source_mapping_present = (
                    source_record is not None)
                source_step_scope = (
                    source_record[
                        'step_scope']
                    if source_mapping_present
                    else
                    'NONE')
                actual_type = 'NONE'
                type_match = False

                set_context(
                    'PART_B_MAIN_INTERACTION_STATE_SOURCE_CLOSURE',
                    'interactionState.key;runtimeType;'
                    'sourceContactPairStepScope',
                    expected_type,
                    model_name,
                    'steps[%s].interactionStates' % (
                        str(step_key)),
                    interaction_key,
                    'MODEL_REPOSITORY_PLUS_SOURCE_MAPPING',
                    record_index)

                if state_present:
                    state_object = repository[
                        interaction_key]
                    actual_type = type_name(
                        state_object)
                    type_match = (
                        actual_type ==
                        expected_type)

                print('INTERACTION_STATE_SOURCE_MAPPING_RECORD_BEGIN')
                print('MODEL_LABEL=%s' % model_label)
                print('STEP_NAME=%s' % (
                    ascii_safe(
                        step_key)))
                print('INTERACTION_KEY=%s' % (
                    ascii_safe(
                        interaction_key)))
                print('INTERACTION_RUNTIME_TYPE=%s' % (
                    interaction_record[
                        'runtime_type']))
                print('STATE_KEY_PRESENT=%s' % yes_no(
                    state_present))
                print('STATE_RUNTIME_TYPE=%s' % (
                    actual_type))
                print('EXPECTED_STATE_RUNTIME_TYPE=%s' % (
                    expected_type))
                print('STATE_RUNTIME_TYPE_MATCH=%s' % yes_no(
                    type_match))
                print('SOURCE_CONTACT_PAIR_MAPPING_PRESENT=%s' % yes_no(
                    source_mapping_present))
                print('SOURCE_CONTACT_PAIR_STEP_SCOPE=%s' % (
                    ascii_safe(
                        source_step_scope)))
                print('INTERACTION_STATE_VALUE_MEMBER_'
                      'ACCESS_ATTEMPTED=NO')
                print('INTERACTION_STATE_SOURCE_MAPPING_RECORD_END')

                if not type_match:
                    state_types_match = False

                if not source_mapping_present:
                    source_mappings_present = False

                record_index += 1

            step_close = (
                key_match and
                state_types_match and
                source_mappings_present)

            print('STEP_INTERACTION_STATE_KEY_SET_EXACT_MATCH=%s' % yes_no(
                key_match))
            print('STEP_INTERACTION_STATE_TYPE_MAPPING_MATCH=%s' % yes_no(
                state_types_match))
            print('STEP_SOURCE_CONTACT_PAIR_MAPPINGS_PRESENT=%s' % yes_no(
                source_mappings_present))
            print('STEP_INTERACTION_STATE_SOURCE_CLOSURE=%s' % yes_no(
                step_close))

            if not step_close:
                model_close = False

            step_signatures.append(
                (
                    str(step_key),
                    state_keys,
                ))
            step_index += 1

        print('MODEL_INTERACTION_STATE_SOURCE_CLOSURE=%s' % yes_no(
            model_close))
        print('MODEL_INTERACTION_STATE_SOURCE_CLOSURE_END')

        if not model_close:
            all_models_close = False

        results[
            model_label] = {
                'step_signatures':
                    tuple(step_signatures),
                'required_contract':
                    model_close,
            }
        target_index += 1

    print('INTERACTION_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INTERACTION_STATE_PROPAGATION_CONTRACT_SCOPE='
          'SOURCE_CREATION_STEP_PLUS_STEP_KEY_AND_RUNTIME_TYPE')
    print('ALL_MODEL_INTERACTION_STATE_SOURCE_CLOSURES_PASS=%s' % yes_no(
        all_models_close))
    print('PART_B_MAIN_INTERACTION_STATE_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        all_models_close))
    print('PART_B_MAIN_INTERACTION_STATE_SOURCE_CLOSURE_END')

    return {
        'records':
            results,
        'required_contract':
            all_models_close,
    }


def main_step_interaction_state_signature(
        model):

    result = []
    step_keys = sorted_keys(
        model.steps)
    step_index = 0

    while step_index < len(
            step_keys):

        step_key = step_keys[
            step_index]
        repository = (
            model.steps[
                step_key].
            interactionStates)
        result.append(
            (
                str(step_key),
                repository_signature(
                    repository),
            ))
        step_index += 1

    return tuple(result)


def capture_part_b_main_snapshot():
    snapshot = capture_snapshot()
    state_records = []
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        state_records.append(
            (
                model_label,
                main_step_interaction_state_signature(
                    mdb.models[
                        model_name]),
            ))
        target_index += 1

    snapshot[
        'interaction_state_records'] = (
            tuple(state_records))

    return snapshot


def compare_part_b_main_snapshots(
        before_snapshot,
        after_snapshot):

    base_pass = compare_snapshots(
        before_snapshot,
        after_snapshot)
    state_pass = (
        before_snapshot[
            'interaction_state_records'] ==
        after_snapshot[
            'interaction_state_records'])

    print('AUDITED_INTERACTION_STATE_REPOSITORIES_UNCHANGED=%s' % yes_no(
        state_pass))

    required_pass = (
        base_pass and
        state_pass)

    print('PART_B_MAIN_READ_ONLY_INVARIANTS=%s' % (
        'PASS' if required_pass else
        'FAIL'))

    return required_pass


def main_audit_cross_model_findings(
        tie_result,
        interaction_result,
        property_result,
        state_result):

    print('PART_B_MAIN_CROSS_MODEL_FINDINGS_BEGIN')

    native_property_match = (
        property_result[
            'records'][
                'T120_NATIVE'][
                    'signatures'] ==
        property_result[
            'records'][
                'T360_NATIVE'][
                    'signatures'])
    analysis_property_match = (
        property_result[
            'records'][
                'T120_ANALYSIS'][
                    'signatures'] ==
        property_result[
            'records'][
                'T360_ANALYSIS'][
                    'signatures'])
    native_state_match = (
        state_result[
            'records'][
                'T120_NATIVE'][
                    'step_signatures'] ==
        state_result[
            'records'][
                'T360_NATIVE'][
                    'step_signatures'])
    analysis_state_match = (
        state_result[
            'records'][
                'T120_ANALYSIS'][
                    'step_signatures'] ==
        state_result[
            'records'][
                'T360_ANALYSIS'][
                    'step_signatures'])

    print('T120_T360_NATIVE_SOURCE_CONTACT_PROPERTY_'
          'SIGNATURE_EXACT_MATCH=%s' % yes_no(
              native_property_match))
    print('T120_T360_ANALYSIS_SOURCE_CONTACT_PROPERTY_'
          'SIGNATURE_EXACT_MATCH=%s' % yes_no(
              analysis_property_match))
    print('T120_T360_NATIVE_INTERACTION_STATE_KEY_'
          'SIGNATURE_EXACT_MATCH=%s' % yes_no(
              native_state_match))
    print('T120_T360_ANALYSIS_INTERACTION_STATE_KEY_'
          'SIGNATURE_EXACT_MATCH=%s' % yes_no(
              analysis_state_match))
    print('T360_ANALYSIS_SOURCE_ONLY_TIE_COUNT=%d' % (
        len(
            tie_result[
                'records'][
                    'T360_ANALYSIS'][
                        'source_only'])))
    print('CROSS_MODEL_DIFFERENCES_ARE_FINDINGS_'
          'NOT_AUTOMATIC_FAILURE=YES')
    print('PART_B_MAIN_CROSS_MODEL_FINDINGS_END')

    return {
        'required_contract':
            True,
    }


def evaluate_part_b_main_contracts(
        inventory_contract,
        tie_result,
        interaction_result,
        property_result,
        state_result,
        comparison_result):

    required_contract = (
        inventory_contract and
        tie_result[
            'required_contract'] and
        interaction_result[
            'required_contract'] and
        property_result[
            'required_contract'] and
        state_result[
            'required_contract'] and
        comparison_result[
            'required_contract'])

    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'MAIN_CONTRACT_SUMMARY_BEGIN')
    print('PART_B_INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        inventory_contract))
    print('PART_B_MAIN_TIE_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        tie_result[
            'required_contract']))
    print('PART_B_MAIN_CONTACT_PAIR_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        interaction_result[
            'required_contract']))
    print('PART_B_MAIN_CONTACT_PROPERTY_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        property_result[
            'required_contract']))
    print('PART_B_MAIN_INTERACTION_STATE_SOURCE_CLOSURE_CONTRACT=%s' % yes_no(
        state_result[
            'required_contract']))
    print('T360_ANALYSIS_SOURCE_ONLY_TIES_RESOLVED=%s' % yes_no(
        tie_result[
            'required_contract']))
    print('CONTACTPROPERTY_TANGENTIAL_SOURCE_MAPPING_RESOLVED=%s' % yes_no(
        property_result[
            'required_contract']))
    print('INTERACTION_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INTERACTION_STATE_VALUE_MEMBER_CONTRACT='
          'NOT_REQUIRED_FOR_SOURCE_FAITHFUL_KEY_TYPE_CLOSURE')
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'MAIN_REQUIRED_CONTRACTS_PASS=%s' % yes_no(
              required_contract))
    print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
          'GENERATION_AUTHORIZED=%s' % yes_no(
              required_contract))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')

    if required_contract:
        print('NEXT_STEP='
              'GENERATE_MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_AUDIT')
    else:
        print('NEXT_STEP='
              'STOP_AND_REVIEW_PART_B_MAIN_FAILED_CONTRACT')

    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'MAIN_CONTRACT_SUMMARY_END')

    return required_contract


def print_part_b_main_header():
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_MAIN_AUDIT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('SCRIPT_BUILD_MARKER='
          'UCFT_M6_PART_B_MAIN_R2_IDENTIFIER_ORDER_FRICTIONLESS_STATE_GUARD')
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
          'LOAD_OUTPUT_CONTRACT')
    print('AUDIT_PART='
          'PART_B_CONSTRAINT_INTERACTION_PROPERTY_MAIN')
    print('PREVIOUS_AUDIT_STATE='
          'PART_B_MAIN_REVISION_1_FAILED_AT_'
          'INTERACTION_STATE_SOURCE_MAPPING_KEYERROR')
    print('REVISION_2_CORRECTION_1='
          'CASE_INSENSITIVE_SOURCE_MDB_IDENTIFIER_COMPARISON')
    print('REVISION_2_CORRECTION_2='
          'UNIQUE_SINGLE_TRAILING_DASH_ONE_NAME_COMPATIBILITY')
    print('REVISION_2_CORRECTION_3='
          'STANDARD_SECONDARY_MAIN_CONTACT_PAIR_ORDER')
    print('REVISION_2_CORRECTION_4='
          'ZERO_FRICTION_BLOCK_ACCEPTED_AS_FRICTIONLESS_DEFAULT')
    print('REVISION_2_CORRECTION_5='
          'GUARDED_INTERACTION_STATE_AND_SOURCE_MAPPING_ACCESS')
    print('PREFLIGHT_REQUIRED_CONTRACTS_PASS=YES')
    print('PART_B_MAIN_AUDIT_GENERATION_AUTHORIZED=YES')
    print('PART_B_MAIN_AUDIT_RUN_AUTHORIZED=YES')
    print('AUDIT_SCOPE='
          'SOURCE_ONLY_TIE_CLOSURE;CONTACT_PAIR_TO_REPOSITORY_'
          'MAPPING;CONTACT_PROPERTY_SOURCE_MAPPING;'
          'INTERACTION_STATE_KEY_TYPE_SOURCE_SCOPE_CLOSURE')
    print('T360_ANALYSIS_EXPECTED_SOURCE_ONLY_TIE_COUNT=2')
    print('CONTACTPROPERTY_TANGENTIAL_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('CONTACTPROPERTY_TANGENTIAL_SOURCE_ROUTE='
          'SURFACE_INTERACTION_TO_OPTIONAL_FRICTION')
    print('FRICTIONLESS_DEFAULT_WITH_ZERO_FRICTION_BLOCK='
          'VALID_SOURCE_CONTRACT')
    print('STANDARD_CONTACT_PAIR_SOURCE_DATA_ORDER='
          'SECONDARY_MAIN')
    print('EXPLICIT_CONTACT_PAIR_SOURCE_DATA_ORDER='
          'CURRENT_MODEL_FIRST_SECOND_MATCHES_MASTER_SLAVE')
    print('SOURCE_IDENTIFIER_COMPARISON='
          'ASCII_CASE_INSENSITIVE')
    print('INTERACTION_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INTERACTION_STATE_CLOSURE_ROUTE='
          'SOURCE_CREATION_STEP_PLUS_STEP_KEY_AND_RUNTIME_TYPE')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('CONSTRAINT_MODIFICATION_ATTEMPTED=NO')
    print('INTERACTION_MODIFICATION_ATTEMPTED=NO')
    print('CONTACT_PROPERTY_MODIFICATION_ATTEMPTED=NO')
    print('INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('READ_ONLY_AUDIT=YES')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def part_b_main():
    print_part_b_main_header()
    before_snapshot = None

    try:
        validate_exact_targets()
        before_snapshot = (
            capture_part_b_main_snapshot())
        inventory_contract = (
            validate_inventory_lock())
        source_records = (
            main_parse_all_sources())
        tie_result = (
            main_audit_tie_source_closure(
                source_records))
        interaction_result = (
            main_audit_contact_pair_source_closure(
                source_records))
        property_result = (
            main_audit_contact_property_source_closure(
                source_records))
        state_result = (
            main_audit_interaction_state_source_closure(
                interaction_result))
        comparison_result = (
            main_audit_cross_model_findings(
                tie_result,
                interaction_result,
                property_result,
                state_result))
        required_contract = (
            evaluate_part_b_main_contracts(
                inventory_contract,
                tie_result,
                interaction_result,
                property_result,
                state_result,
                comparison_result))
        after_snapshot = (
            capture_part_b_main_snapshot())
        read_only_pass = (
            compare_part_b_main_snapshots(
                before_snapshot,
                after_snapshot))

        print('READ_ONLY_INVARIANTS_FINAL=%s' % (
            'PASS' if read_only_pass else
            'FAIL'))

        if not read_only_pass:
            print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
                  'MAIN_FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            return

        if not required_contract:
            set_context(
                'PART_B_MAIN_REQUIRED_CONTRACT_EVALUATION',
                'inventory;tie;contactPair;contactProperty;'
                'interactionState;crossModel',
                'AuditContract',
                'ALL_TARGET_MODELS',
                'NONE',
                'PART_B_MAIN_REQUIRED_CONTRACT',
                'COMBINED_MODEL_AND_SOURCE_AUDIT',
                -1)
            raise AuditContractError(
                'PART_B_MAIN_REQUIRED_CONTRACT_FAILED')

        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'MAIN_AUDIT_COMPLETED_SUCCESSFULLY')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'MAIN_REQUIRED_CONTRACTS_PASS=YES')
        print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
              'GENERATION_AUTHORIZED=YES')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
        print('INPUT_FILE_WRITE_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_MAIN_AUDIT_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure_context()

        read_only_evaluated = False
        read_only_pass = False

        if before_snapshot is not None:
            after_failure_snapshot = (
                capture_part_b_main_snapshot())
            read_only_pass = (
                compare_part_b_main_snapshots(
                    before_snapshot,
                    after_failure_snapshot))
            read_only_evaluated = True

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE_EVALUATED=%s' % yes_no(
            read_only_evaluated))

        if read_only_evaluated:
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
                'PASS' if read_only_pass else
                'FAIL'))
        else:
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE='
                  'NOT_EVALUATED_BEFORE_INITIAL_SNAPSHOT')

        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'MAIN_FINAL_STATUS=FAILED')
        print('MODULE_6_LOAD_OUTPUT_SOURCE_CLOSURE_'
              'GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
        print('INPUT_FILE_WRITE_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if (
                read_only_evaluated and
                not read_only_pass
        ):
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
        else:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')


part_b_main()

# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
import hashlib
import os
import sys
import traceback


SCRIPT_NAME = (
    'UCFT_STAGE1B_T120_REMAINING_ASSEMBLY_SET_'
    'AND_SURFACE_CANONICAL_BLUEPRINT_'
    'READ_ONLY_AUDIT_REV3.py'
)
SCRIPT_REVISION = 3
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1B_T120_REGION_BLUEPRINT_R3_'
    'MATERIALIZED_EXACT_KEY_SET_DIFFERENCE_AND_'
    'CARDINALITY_PARTITION_CLOSURE'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

SOURCE_MODEL_NAME = 'Buckle-Test-T120-0707'
TARGET_MODEL_NAME = 'UCFT_T120_NATIVE_REBUILD_STAGE1'

CANONICAL_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp'
)
CANONICAL_INPUT_SIZE = 2520741
CANONICAL_INPUT_SHA256 = (
    '38a6c82fce9fce7d85134bafe9595bb4'
    '164527eddba452990fd7207de850c173'
)

EXPECTED_TARGET_PART_COUNT = 6
EXPECTED_TARGET_INSTANCE_COUNT = 30
EXPECTED_TARGET_REFERENCE_POINT_COUNT = 2
EXPECTED_TARGET_RP_ALIAS_SET_COUNT = 5
EXPECTED_TARGET_ASSEMBLY_SURFACE_COUNT = 0

EXPECTED_SOURCE_REFERENCE_POINT_COUNT = 2
EXPECTED_SOURCE_ASSEMBLY_SET_COUNT = 6
EXPECTED_SOURCE_ASSEMBLY_SURFACE_COUNT = 114
EXPECTED_REMAINING_SOURCE_SET_COUNT = 4
EXPECTED_REMAINING_SOURCE_SET_NAMES = (
    'C',
    'C-S-1',
    'C-S-2',
    'PBL',
)
EXPECTED_SOURCE_RP_SET_NAMES = (
    'RP1',
    'RP2',
)
EXPECTED_CANONICAL_UNIQUE_SURFACE_COUNT = 116
EXPECTED_CANONICAL_ONLY_SURFACE_COUNT = 2
EXPECTED_SOURCE_ONLY_SURFACE_COUNT = 0

RP_ALIAS_SET_NAMES = (
    'RP1',
    'RP2',
    '_PickedSet1910',
    '_PickedSet1912',
    '_PickedSet2094',
)

CURRENT_STAGE = 'INITIALIZATION'
CURRENT_OBJECT_NAME = 'NONE'
CURRENT_DETAIL = 'NONE'


class RegionBlueprintAuditError(Exception):
    pass


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def set_context(
        stage,
        object_name,
        detail):

    global CURRENT_STAGE
    global CURRENT_OBJECT_NAME
    global CURRENT_DETAIL

    CURRENT_STAGE = stage
    CURRENT_OBJECT_NAME = object_name
    CURRENT_DETAIL = detail


def normalize_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(path)
        )
    )


def sorted_keys(repository):
    values = list(repository.keys())
    values.sort()
    return tuple(values)


def read_binary(path):
    handle = open(path, 'rb')

    try:
        return handle.read()
    finally:
        handle.close()


def file_signature(path):
    if not os.path.isfile(path):
        return {
            'exists': False,
            'size': -1,
            'sha256': 'NONE',
        }

    data = read_binary(path)

    return {
        'exists': True,
        'size': len(data),
        'sha256': hashlib.sha256(
            data
        ).hexdigest(),
    }


def exact_file_contract(
        path,
        expected_size,
        expected_sha256):

    signature = file_signature(path)
    result = (
        signature['exists'] and
        signature['size'] ==
        expected_size and
        signature['sha256'] ==
        expected_sha256
    )

    print(
        'FILE_CONTRACT='
        'PATH:%s|PRESENT:%s|SIZE:%d|EXPECTED_SIZE:%d|'
        'SIZE_MATCH:%s|SHA256:%s|EXPECTED_SHA256:%s|'
        'HASH_MATCH:%s|PASS:%s' % (
            path,
            yes_no(signature['exists']),
            signature['size'],
            expected_size,
            yes_no(
                signature['size'] ==
                expected_size
            ),
            signature['sha256'],
            expected_sha256,
            yes_no(
                signature['sha256'] ==
                expected_sha256
            ),
            yes_no(result),
        )
    )

    return result


def abaqus_repository_key(value):
    try:
        encoded = value.encode('ascii')
    except Exception:
        raise RegionBlueprintAuditError(
            'CANONICAL_NAME_NOT_ASCII'
        )

    if sys.version_info[0] < 3:
        return encoded

    return encoded.decode('ascii')


def keyword_name(line):
    stripped = line.strip()

    if not stripped.startswith('*'):
        return 'NONE'
    if stripped.startswith('**'):
        return 'COMMENT'

    return (
        stripped[1:]
        .split(',', 1)[0]
        .strip()
        .upper()
    )


def keyword_parameter(
        line,
        parameter_name):

    target_name = (
        parameter_name
        .strip()
        .upper()
    )
    fragments = line.split(',')
    index = 1

    while index < len(fragments):
        pieces = (
            fragments[index]
            .strip()
            .split('=', 1)
        )

        if (
                len(pieces) == 2 and
                pieces[0].strip().upper() ==
                target_name):
            return abaqus_repository_key(
                pieces[1].strip()
            )

        index += 1

    return 'NONE'


def keyword_has_flag(
        line,
        flag_name):

    target = flag_name.strip().upper()
    fragments = line.split(',')
    index = 1

    while index < len(fragments):
        current = (
            fragments[index]
            .strip()
            .upper()
        )

        if current == target:
            return True

        index += 1

    return False


def split_member_tokens(line):
    values = []

    for fragment in line.split(','):
        stripped = fragment.strip()

        if stripped:
            values.append(
                abaqus_repository_key(
                    stripped
                )
            )

    return tuple(values)


def append_set_block(
        set_blocks,
        set_name,
        keyword_type,
        instance_name,
        generate_flag,
        member_lines):

    if set_name not in set_blocks:
        set_blocks[set_name] = []

    set_blocks[set_name].append({
        'keyword_type': keyword_type,
        'instance_name': instance_name,
        'generate': generate_flag,
        'member_lines': tuple(member_lines),
    })


def append_surface_block(
        surface_blocks,
        surface_name,
        surface_type,
        member_lines):

    if surface_name in surface_blocks:
        raise RegionBlueprintAuditError(
            'DUPLICATE_CANONICAL_SURFACE_NAME:' +
            surface_name
        )

    surface_blocks[surface_name] = {
        'surface_type': surface_type,
        'member_lines': tuple(member_lines),
    }


def parse_canonical_region_blueprint(path):
    data = read_binary(path)

    try:
        text = data.decode('latin-1')
    except Exception:
        raise RegionBlueprintAuditError(
            'CANONICAL_INPUT_LATIN1_DECODE_FAILED'
        )

    lines = text.splitlines()

    part_depth = 0
    assembly_depth = 0
    instance_depth = 0

    current_block = 'NONE'
    current_name = 'NONE'
    current_keyword_type = 'NONE'
    current_instance_name = 'NONE'
    current_generate = False
    current_surface_type = 'ELEMENT'
    current_member_lines = []

    set_blocks = {}
    surface_blocks = {}

    set_block_count = 0
    surface_block_count = 0

    def finalize_current():
        if current_block == 'SET':
            append_set_block(
                set_blocks,
                current_name,
                current_keyword_type,
                current_instance_name,
                current_generate,
                current_member_lines,
            )
        elif current_block == 'SURFACE':
            append_surface_block(
                surface_blocks,
                current_name,
                current_surface_type,
                current_member_lines,
            )

    for raw_line in lines:
        stripped = raw_line.strip()

        if not stripped:
            continue
        if stripped.startswith('**'):
            continue

        if stripped.startswith('*'):
            finalize_current()

            current_block = 'NONE'
            current_name = 'NONE'
            current_keyword_type = 'NONE'
            current_instance_name = 'NONE'
            current_generate = False
            current_surface_type = 'ELEMENT'
            current_member_lines = []

            current_keyword = keyword_name(
                stripped
            )

            if current_keyword == 'PART':
                part_depth += 1
                continue

            if current_keyword == 'END PART':
                part_depth -= 1
                continue

            if current_keyword == 'ASSEMBLY':
                assembly_depth += 1
                continue

            if current_keyword == 'END ASSEMBLY':
                assembly_depth -= 1
                continue

            if current_keyword == 'INSTANCE':
                instance_depth += 1
                continue

            if current_keyword == 'END INSTANCE':
                instance_depth -= 1
                continue

            at_assembly_level = (
                assembly_depth > 0 and
                part_depth == 0 and
                instance_depth == 0
            )

            if (
                    current_keyword in (
                        'NSET',
                        'ELSET',
                    ) and
                    at_assembly_level):

                set_name = keyword_parameter(
                    stripped,
                    current_keyword,
                )

                if set_name == 'NONE':
                    raise RegionBlueprintAuditError(
                        'CANONICAL_ASSEMBLY_SET_NAME_MISSING'
                    )

                current_block = 'SET'
                current_name = set_name
                current_keyword_type = current_keyword
                current_instance_name = (
                    keyword_parameter(
                        stripped,
                        'INSTANCE',
                    )
                )
                current_generate = (
                    keyword_has_flag(
                        stripped,
                        'GENERATE',
                    )
                )
                set_block_count += 1
                continue

            if (
                    current_keyword == 'SURFACE' and
                    at_assembly_level):

                surface_name = keyword_parameter(
                    stripped,
                    'NAME',
                )

                if surface_name == 'NONE':
                    raise RegionBlueprintAuditError(
                        'CANONICAL_ASSEMBLY_SURFACE_NAME_MISSING'
                    )

                surface_type = keyword_parameter(
                    stripped,
                    'TYPE',
                )

                if surface_type == 'NONE':
                    surface_type = 'ELEMENT'

                current_block = 'SURFACE'
                current_name = surface_name
                current_surface_type = (
                    surface_type.upper()
                )
                surface_block_count += 1
                continue

            continue

        if current_block in (
                'SET',
                'SURFACE',
        ):
            current_member_lines.append(
                split_member_tokens(
                    stripped
                )
            )

    finalize_current()

    if (
            part_depth != 0 or
            assembly_depth != 0 or
            instance_depth != 0):
        raise RegionBlueprintAuditError(
            'CANONICAL_SCOPE_DEPTH_NOT_CLOSED'
        )

    return {
        'set_block_count': set_block_count,
        'surface_block_count':
            surface_block_count,
        'set_blocks': set_blocks,
        'surface_blocks': surface_blocks,
    }


def source_snapshot():
    model = mdb.models[
        SOURCE_MODEL_NAME
    ]
    assembly = model.rootAssembly

    feature_records = []

    for name in sorted_keys(
            assembly.features):
        feature_records.append(
            (
                name,
                bool(
                    assembly.features[
                        name
                    ].isSuppressed()
                ),
            )
        )

    return (
        str(mdb.pathName),
        os.getcwd(),
        sorted_keys(mdb.jobs),
        sorted_keys(model.parts),
        sorted_keys(assembly.instances),
        tuple(feature_records),
        sorted_keys(
            assembly.referencePoints
        ),
        sorted_keys(assembly.sets),
        sorted_keys(assembly.surfaces),
        sorted_keys(model.constraints),
        sorted_keys(model.interactions),
        sorted_keys(model.loads),
        sorted_keys(
            model.boundaryConditions
        ),
    )


def target_snapshot():
    model = mdb.models[
        TARGET_MODEL_NAME
    ]
    assembly = model.rootAssembly

    instance_records = []

    for name in sorted_keys(
            assembly.instances):
        instance = assembly.instances[name]

        instance_records.append(
            (
                name,
                str(instance.partName),
                bool(instance.dependent),
            )
        )

    return (
        sorted_keys(model.parts),
        tuple(instance_records),
        sorted_keys(
            assembly.referencePoints
        ),
        sorted_keys(assembly.sets),
        sorted_keys(assembly.surfaces),
        sorted_keys(model.materials),
        sorted_keys(model.sections),
        sorted_keys(model.constraints),
        sorted_keys(model.interactions),
        sorted_keys(model.loads),
        sorted_keys(
            model.boundaryConditions
        ),
        sorted_keys(model.steps),
    )


def compare_snapshots(
        before_value,
        after_value,
        label):

    match_value = (
        before_value ==
        after_value
    )

    print(
        '%s=%s' % (
            label,
            yes_no(match_value),
        )
    )

    return match_value


def validate_environment():
    set_context(
        'VALIDATE_ENVIRONMENT',
        'NONE',
        'EXACT_PATH_MODELS_AND_CANONICAL_INPUT',
    )

    cae_match = (
        normalize_path(
            str(mdb.pathName)
        ) ==
        normalize_path(
            EXPECTED_CAE_PATH
        )
    )
    working_directory_match = (
        normalize_path(
            os.getcwd()
        ) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY
        )
    )
    source_present = (
        SOURCE_MODEL_NAME in mdb.models
    )
    target_present = (
        TARGET_MODEL_NAME in mdb.models
    )

    print(
        'T120_REMAINING_REGION_BLUEPRINT_ENVIRONMENT_BEGIN'
    )
    print(
        'EXACT_CAE_PATH_MATCH=%s' %
        yes_no(cae_match)
    )
    print(
        'EXACT_WORKING_DIRECTORY_MATCH=%s' %
        yes_no(
            working_directory_match
        )
    )
    print(
        'SOURCE_MODEL_PRESENT=%s' %
        yes_no(source_present)
    )
    print(
        'TARGET_MODEL_PRESENT=%s' %
        yes_no(target_present)
    )

    canonical_pass = exact_file_contract(
        CANONICAL_INPUT_PATH,
        CANONICAL_INPUT_SIZE,
        CANONICAL_INPUT_SHA256,
    )

    contract = (
        cae_match and
        working_directory_match and
        source_present and
        target_present and
        canonical_pass
    )

    print(
        'T120_REMAINING_REGION_BLUEPRINT_ENVIRONMENT=%s' %
        (
            'PASS'
            if contract
            else
            'FAIL'
        )
    )
    print(
        'T120_REMAINING_REGION_BLUEPRINT_ENVIRONMENT_END'
    )

    if not contract:
        raise RegionBlueprintAuditError(
            'ENVIRONMENT_CONTRACT_FAILED'
        )


def validate_target_precondition(
        target_model):

    set_context(
        'VALIDATE_TARGET_PRECONDITION',
        'NONE',
        'SIX_PART_THIRTY_INSTANCE_TWO_RP_FIVE_SET_STAGE',
    )

    assembly = target_model.rootAssembly
    dependent_count = 0

    for name in assembly.instances.keys():
        if bool(
                assembly.instances[
                    name
                ].dependent):
            dependent_count += 1

    actual_set_names = sorted_keys(
        assembly.sets
    )
    expected_set_names = list(
        RP_ALIAS_SET_NAMES
    )
    expected_set_names.sort()
    expected_set_names = tuple(
        expected_set_names
    )

    conditions = (
        len(target_model.parts) ==
        EXPECTED_TARGET_PART_COUNT,
        len(assembly.instances) ==
        EXPECTED_TARGET_INSTANCE_COUNT,
        dependent_count ==
        EXPECTED_TARGET_INSTANCE_COUNT,
        len(assembly.referencePoints) ==
        EXPECTED_TARGET_REFERENCE_POINT_COUNT,
        len(actual_set_names) ==
        EXPECTED_TARGET_RP_ALIAS_SET_COUNT,
        actual_set_names ==
        expected_set_names,
        len(assembly.surfaces) ==
        EXPECTED_TARGET_ASSEMBLY_SURFACE_COUNT,
        len(target_model.materials) == 0,
        len(target_model.sections) == 0,
        len(target_model.constraints) == 0,
        len(target_model.interactions) == 0,
        len(target_model.loads) == 0,
        len(target_model.boundaryConditions) == 0,
        len(target_model.steps) == 1,
    )

    labels = (
        'TARGET_PART_COUNT_6',
        'TARGET_INSTANCE_COUNT_30',
        'TARGET_DEPENDENT_INSTANCE_COUNT_30',
        'TARGET_REFERENCE_POINT_COUNT_2',
        'TARGET_RP_ALIAS_SET_COUNT_5',
        'TARGET_RP_ALIAS_SET_NAMES_EXACT',
        'TARGET_ASSEMBLY_SURFACE_COUNT_ZERO',
        'TARGET_MATERIAL_COUNT_ZERO',
        'TARGET_SECTION_COUNT_ZERO',
        'TARGET_CONSTRAINT_COUNT_ZERO',
        'TARGET_INTERACTION_COUNT_ZERO',
        'TARGET_LOAD_COUNT_ZERO',
        'TARGET_BOUNDARY_CONDITION_COUNT_ZERO',
        'TARGET_INITIAL_STEP_ONLY',
    )

    print(
        'TARGET_REMAINING_REGION_BLUEPRINT_PRECONDITION_BEGIN'
    )

    all_pass = True
    index = 0

    while index < len(labels):
        print(
            '%s=%s' % (
                labels[index],
                yes_no(conditions[index]),
            )
        )

        if not conditions[index]:
            all_pass = False

        index += 1

    print(
        'TARGET_REMAINING_REGION_BLUEPRINT_PRECONDITION=%s' %
        (
            'PASS'
            if all_pass
            else
            'FAIL'
        )
    )
    print(
        'TARGET_REMAINING_REGION_BLUEPRINT_PRECONDITION_END'
    )

    if not all_pass:
        raise RegionBlueprintAuditError(
            'TARGET_PRECONDITION_FAILED'
        )


def remaining_source_set_names(
        source_assembly):

    source_set_names = list(
        source_assembly.sets.keys()
    )
    source_set_names.sort()

    remaining = []

    for name in source_set_names:
        if name not in RP_ALIAS_SET_NAMES:
            remaining.append(name)

    return tuple(remaining)


def combined_set_member_line_count(
        blocks):

    count = 0

    for block in blocks:
        count += len(
            block['member_lines']
        )

    return count


def canonical_surface_reference_record(
        member_tokens,
        active_instance_names,
        canonical_set_names):

    if len(member_tokens) <= 0:
        return {
            'valid': False,
            'reference_name': 'NONE',
            'side_token': 'NONE',
            'reference_class':
                'EMPTY_MEMBER_RECORD',
            'resolved': False,
        }

    reference_name = member_tokens[0]
    side_token = 'NONE'

    if len(member_tokens) >= 2:
        side_token = member_tokens[1]

    reference_class = 'UNQUALIFIED_REFERENCE'
    resolved = False

    if '.' in reference_name:
        instance_name = (
            reference_name
            .split('.', 1)[0]
        )
        reference_class = (
            'INSTANCE_QUALIFIED_REFERENCE'
        )
        resolved = (
            instance_name in
            active_instance_names
        )
    elif reference_name in canonical_set_names:
        reference_class = (
            'ASSEMBLY_SET_REFERENCE'
        )
        resolved = True
    else:
        reference_class = (
            'UNQUALIFIED_NONREPOSITORY_REFERENCE'
        )
        resolved = True

    return {
        'valid': True,
        'reference_name': reference_name,
        'side_token': side_token,
        'reference_class': reference_class,
        'resolved': resolved,
    }


def audit_region_blueprint(
        source_model,
        target_model,
        blueprint):

    set_context(
        'AUDIT_REMAINING_REGION_BLUEPRINT',
        'NONE',
        'SOURCE_REPOSITORY_KEYS_VS_CANONICAL_DEFINITIONS',
    )

    source_assembly = (
        source_model.rootAssembly
    )
    target_assembly = (
        target_model.rootAssembly
    )

    source_set_names = sorted_keys(
        source_assembly.sets
    )
    source_surface_names = sorted_keys(
        source_assembly.surfaces
    )
    target_instance_names = sorted_keys(
        target_assembly.instances
    )

    remaining_set_names = (
        remaining_source_set_names(
            source_assembly
        )
    )

    set_blocks = blueprint[
        'set_blocks'
    ]
    surface_blocks = blueprint[
        'surface_blocks'
    ]

    canonical_set_names = list(
        set_blocks.keys()
    )
    canonical_set_names.sort()
    canonical_set_names = tuple(
        canonical_set_names
    )

    canonical_surface_names = list(
        surface_blocks.keys()
    )
    canonical_surface_names.sort()
    canonical_surface_names = tuple(
        canonical_surface_names
    )

    print(
        'REMAINING_ASSEMBLY_REGION_BLUEPRINT_BEGIN'
    )
    print(
        'SOURCE_ASSEMBLY_SET_COUNT=%d' %
        len(source_set_names)
    )
    print(
        'SOURCE_ASSEMBLY_SET_NAMES=%s' %
        ';'.join(source_set_names)
    )
    print(
        'SOURCE_ASSEMBLY_SURFACE_COUNT=%d' %
        len(source_surface_names)
    )
    print(
        'CANONICAL_ASSEMBLY_SET_BLOCK_COUNT=%d' %
        blueprint[
            'set_block_count'
        ]
    )
    print(
        'CANONICAL_UNIQUE_ASSEMBLY_SET_NAME_COUNT=%d' %
        len(canonical_set_names)
    )
    print(
        'CANONICAL_ASSEMBLY_SURFACE_BLOCK_COUNT=%d' %
        blueprint[
            'surface_block_count'
        ]
    )
    print(
        'CANONICAL_UNIQUE_ASSEMBLY_SURFACE_NAME_COUNT=%d' %
        len(canonical_surface_names)
    )
    print(
        'REMAINING_SOURCE_SET_COUNT=%d' %
        len(remaining_set_names)
    )
    print(
        'REMAINING_SOURCE_SET_NAMES=%s' %
        (
            ';'.join(remaining_set_names)
            if len(remaining_set_names) > 0
            else 'NONE'
        )
    )

    actual_source_rp_set_names = []

    for name in source_set_names:
        if name in RP_ALIAS_SET_NAMES:
            actual_source_rp_set_names.append(
                name
            )

    actual_source_rp_set_names.sort()
    actual_source_rp_set_names = tuple(
        actual_source_rp_set_names
    )

    source_set_count_contract = (
        len(source_set_names) ==
        EXPECTED_SOURCE_ASSEMBLY_SET_COUNT
    )
    source_surface_count_contract = (
        len(source_surface_names) ==
        EXPECTED_SOURCE_ASSEMBLY_SURFACE_COUNT
    )
    remaining_set_count_contract = (
        len(remaining_set_names) ==
        EXPECTED_REMAINING_SOURCE_SET_COUNT
    )
    remaining_set_name_contract = (
        remaining_set_names ==
        EXPECTED_REMAINING_SOURCE_SET_NAMES
    )
    source_rp_set_name_contract = (
        actual_source_rp_set_names ==
        EXPECTED_SOURCE_RP_SET_NAMES
    )

    print(
        'SOURCE_SET_COUNT_CONTRACT=%s' %
        yes_no(
            source_set_count_contract
        )
    )
    print(
        'SOURCE_SURFACE_COUNT_CONTRACT=%s' %
        yes_no(
            source_surface_count_contract
        )
    )
    print(
        'REMAINING_SOURCE_SET_COUNT_CONTRACT=%s' %
        yes_no(
            remaining_set_count_contract
        )
    )
    print(
        'REMAINING_SOURCE_SET_NAME_CONTRACT=%s' %
        yes_no(
            remaining_set_name_contract
        )
    )
    print(
        'SOURCE_RP_SET_NAMES=%s' %
        ';'.join(
            actual_source_rp_set_names
        )
    )
    print(
        'SOURCE_RP_SET_NAME_CONTRACT=%s' %
        yes_no(
            source_rp_set_name_contract
        )
    )

    if (
            not source_set_count_contract or
            not source_surface_count_contract or
            not remaining_set_count_contract or
            not remaining_set_name_contract or
            not source_rp_set_name_contract):
        raise RegionBlueprintAuditError(
            'SOURCE_REGION_REPOSITORY_COUNT_OR_NAME_CONTRACT_FAILED'
        )

    missing_source_set_canonical_names = []

    for source_set_name in source_set_names:
        present = (
            source_set_name in
            set_blocks
        )

        print(
            'SOURCE_SET_CANONICAL_DEFINITION_PRESENT='
            'NAME:%s|PRESENT:%s' % (
                source_set_name,
                yes_no(present),
            )
        )

        if not present:
            missing_source_set_canonical_names.append(
                source_set_name
            )
            continue

        blocks = set_blocks[
            source_set_name
        ]

        print(
            'SOURCE_SET_BLUEPRINT='
            'NAME:%s|BLOCK_COUNT:%d|MEMBER_LINE_COUNT:%d' % (
                source_set_name,
                len(blocks),
                combined_set_member_line_count(
                    blocks
                ),
            )
        )

        block_index = 0

        while block_index < len(blocks):
            block = blocks[
                block_index
            ]

            print(
                'SOURCE_SET_BLOCK='
                'NAME:%s|INDEX:%d|KEYWORD:%s|INSTANCE:%s|'
                'GENERATE:%s|MEMBER_LINE_COUNT:%d' % (
                    source_set_name,
                    block_index,
                    block['keyword_type'],
                    block['instance_name'],
                    yes_no(
                        block['generate']
                    ),
                    len(
                        block['member_lines']
                    ),
                )
            )

            line_index = 0

            while line_index < len(
                    block['member_lines']):
                tokens = block[
                    'member_lines'
                ][line_index]

                print(
                    'SOURCE_SET_MEMBER_LINE='
                    'NAME:%s|BLOCK:%d|LINE:%d|TOKENS:%s' % (
                        source_set_name,
                        block_index,
                        line_index,
                        ';'.join(tokens),
                    )
                )

                line_index += 1

            block_index += 1

    source_surface_name_set = set(
        source_surface_names
    )
    canonical_surface_name_set = set(
        canonical_surface_names
    )

    source_only_surface_names = list(
        source_surface_name_set -
        canonical_surface_name_set
    )
    canonical_only_surface_names = list(
        canonical_surface_name_set -
        source_surface_name_set
    )
    common_surface_names = list(
        source_surface_name_set &
        canonical_surface_name_set
    )

    source_only_surface_names.sort()
    canonical_only_surface_names.sort()
    common_surface_names.sort()

    source_only_surface_names = tuple(
        source_only_surface_names
    )
    canonical_only_surface_names = tuple(
        canonical_only_surface_names
    )
    common_surface_names = tuple(
        common_surface_names
    )

    source_partition_cardinality_contract = (
        len(source_only_surface_names) +
        len(common_surface_names) ==
        len(source_surface_names)
    )
    canonical_partition_cardinality_contract = (
        len(canonical_only_surface_names) +
        len(common_surface_names) ==
        len(canonical_surface_names)
    )

    canonical_surface_count_contract = (
        len(canonical_surface_names) ==
        EXPECTED_CANONICAL_UNIQUE_SURFACE_COUNT
    )
    source_only_surface_count_contract = (
        len(source_only_surface_names) ==
        EXPECTED_SOURCE_ONLY_SURFACE_COUNT
    )
    canonical_only_surface_count_contract = (
        len(canonical_only_surface_names) ==
        EXPECTED_CANONICAL_ONLY_SURFACE_COUNT
    )
    common_surface_count_contract = (
        len(common_surface_names) ==
        EXPECTED_SOURCE_ASSEMBLY_SURFACE_COUNT
    )

    print(
        'SURFACE_NAME_DIFFERENCE_AUTHORITY='
        'MATERIALIZED_NATIVE_PYTHON_SET_OF_EXACT_REPOSITORY_KEYS'
    )
    print(
        'ABAQUS_REPOSITORY_DIRECT_CONTAINS_USED_FOR_'
        'SURFACE_DIFFERENCE=NO'
    )
    print(
        'SOURCE_SURFACE_PARTITION_CARDINALITY='
        'SOURCE_ONLY:%d|COMMON:%d|SOURCE_TOTAL:%d|PASS:%s' % (
            len(source_only_surface_names),
            len(common_surface_names),
            len(source_surface_names),
            yes_no(
                source_partition_cardinality_contract
            ),
        )
    )
    print(
        'CANONICAL_SURFACE_PARTITION_CARDINALITY='
        'CANONICAL_ONLY:%d|COMMON:%d|CANONICAL_TOTAL:%d|PASS:%s' % (
            len(canonical_only_surface_names),
            len(common_surface_names),
            len(canonical_surface_names),
            yes_no(
                canonical_partition_cardinality_contract
            ),
        )
    )
    print(
        'SOURCE_ONLY_SURFACE_COUNT=%d' %
        len(source_only_surface_names)
    )
    print(
        'SOURCE_ONLY_SURFACE_NAMES=%s' %
        (
            ';'.join(
                source_only_surface_names
            )
            if len(
                source_only_surface_names
            ) > 0
            else 'NONE'
        )
    )
    print(
        'CANONICAL_ONLY_SURFACE_COUNT=%d' %
        len(canonical_only_surface_names)
    )
    print(
        'CANONICAL_ONLY_SURFACE_NAMES=%s' %
        (
            ';'.join(
                canonical_only_surface_names
            )
            if len(
                canonical_only_surface_names
            ) > 0
            else 'NONE'
        )
    )
    print(
        'COMMON_SOURCE_CANONICAL_SURFACE_COUNT=%d' %
        len(common_surface_names)
    )
    print(
        'CANONICAL_SURFACE_COUNT_116=%s' %
        yes_no(
            canonical_surface_count_contract
        )
    )
    print(
        'SOURCE_ONLY_SURFACE_COUNT_0=%s' %
        yes_no(
            source_only_surface_count_contract
        )
    )
    print(
        'CANONICAL_ONLY_SURFACE_COUNT_2=%s' %
        yes_no(
            canonical_only_surface_count_contract
        )
    )
    print(
        'COMMON_SOURCE_CANONICAL_SURFACE_COUNT_114=%s' %
        yes_no(
            common_surface_count_contract
        )
    )

    unresolved_reference_count = 0
    total_source_surface_member_line_count = 0
    source_surface_type_counts = {}

    for surface_name in common_surface_names:
        record = surface_blocks[
            surface_name
        ]
        surface_type = record[
            'surface_type'
        ]

        if surface_type not in source_surface_type_counts:
            source_surface_type_counts[
                surface_type
            ] = 0

        source_surface_type_counts[
            surface_type
        ] += 1

        print(
            'SOURCE_SURFACE_CANONICAL_BLUEPRINT='
            'NAME:%s|TYPE:%s|MEMBER_LINE_COUNT:%d' % (
                surface_name,
                surface_type,
                len(
                    record[
                        'member_lines'
                    ]
                ),
            )
        )

        line_index = 0

        while line_index < len(
                record['member_lines']):
            member_tokens = record[
                'member_lines'
            ][line_index]
            reference_record = (
                canonical_surface_reference_record(
                    member_tokens,
                    target_instance_names,
                    canonical_set_names,
                )
            )

            total_source_surface_member_line_count += 1

            if not reference_record[
                    'resolved']:
                unresolved_reference_count += 1

            print(
                'SOURCE_SURFACE_CANONICAL_MEMBER='
                'SURFACE:%s|LINE:%d|REFERENCE:%s|SIDE:%s|'
                'CLASS:%s|RESOLVED:%s|TOKENS:%s' % (
                    surface_name,
                    line_index,
                    reference_record[
                        'reference_name'
                    ],
                    reference_record[
                        'side_token'
                    ],
                    reference_record[
                        'reference_class'
                    ],
                    yes_no(
                        reference_record[
                            'resolved'
                        ]
                    ),
                    ';'.join(
                        member_tokens
                    ),
                )
            )

            line_index += 1

    surface_types = list(
        source_surface_type_counts.keys()
    )
    surface_types.sort()

    for surface_type in surface_types:
        print(
            'SOURCE_SURFACE_TYPE_COUNT='
            'TYPE:%s|COUNT:%d' % (
                surface_type,
                source_surface_type_counts[
                    surface_type
                ],
            )
        )

    for surface_name in canonical_only_surface_names:
        record = surface_blocks[
            surface_name
        ]

        print(
            'CANONICAL_ONLY_SURFACE_BLUEPRINT='
            'NAME:%s|TYPE:%s|MEMBER_LINE_COUNT:%d' % (
                surface_name,
                record[
                    'surface_type'
                ],
                len(
                    record[
                        'member_lines'
                    ]
                ),
            )
        )

        line_index = 0

        while line_index < len(
                record['member_lines']):
            print(
                'CANONICAL_ONLY_SURFACE_MEMBER='
                'SURFACE:%s|LINE:%d|TOKENS:%s' % (
                    surface_name,
                    line_index,
                    ';'.join(
                        record[
                            'member_lines'
                        ][line_index]
                    ),
                )
            )
            line_index += 1

    print(
        'SOURCE_SURFACE_CANONICAL_TOTAL_MEMBER_LINE_COUNT=%d' %
        total_source_surface_member_line_count
    )
    print(
        'SOURCE_SURFACE_CANONICAL_UNRESOLVED_REFERENCE_COUNT=%d' %
        unresolved_reference_count
    )
    print(
        'MISSING_SOURCE_SET_CANONICAL_DEFINITION_COUNT=%d' %
        len(
            missing_source_set_canonical_names
        )
    )
    print(
        'MISSING_SOURCE_SET_CANONICAL_DEFINITION_NAMES=%s' %
        (
            ';'.join(
                missing_source_set_canonical_names
            )
            if len(
                missing_source_set_canonical_names
            ) > 0
            else 'NONE'
        )
    )

    blueprint_pass = (
        len(
            missing_source_set_canonical_names
        ) == 0 and
        canonical_surface_count_contract and
        source_only_surface_count_contract and
        canonical_only_surface_count_contract and
        common_surface_count_contract and
        source_partition_cardinality_contract and
        canonical_partition_cardinality_contract and
        unresolved_reference_count == 0
    )

    print(
        'SOURCE_REPOSITORY_REGION_CANONICAL_SUBSET_CLOSURE=%s' %
        (
            'PASS'
            if blueprint_pass
            else
            'FAIL'
        )
    )
    print(
        'CANONICAL_ONLY_SURFACES_BUILD_AUTHORIZED=NO'
    )
    print(
        'REMAINING_ASSEMBLY_REGION_CANONICAL_BLUEPRINT=%s' %
        (
            'PASS'
            if blueprint_pass
            else
            'FAIL'
        )
    )
    print(
        'REMAINING_ASSEMBLY_REGION_BLUEPRINT_END'
    )

    if not blueprint_pass:
        raise RegionBlueprintAuditError(
            'REMAINING_REGION_BLUEPRINT_FAILED'
        )


def print_header():
    print(
        'UCFT_STAGE1B_T120_REMAINING_ASSEMBLY_SET_'
        'AND_SURFACE_CANONICAL_BLUEPRINT_'
        'READ_ONLY_AUDIT_BEGIN'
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
        'SOURCE_MODEL_NAME=%s' %
        SOURCE_MODEL_NAME
    )
    print(
        'TARGET_MODEL_NAME=%s' %
        TARGET_MODEL_NAME
    )
    print(
        'READ_ONLY_AUDIT=YES'
    )
    print(
        'CANONICAL_INPUT_AUTHORITY='
        'LOCKED_SHA256_TEXT_BLUEPRINT'
    )
    print(
        'SOURCE_REPOSITORY_AUTHORITY='
        'ASSEMBLY_SET_AND_SURFACE_NAME_KEYS'
    )
    print(
        'SOURCE_SURFACE_RUNTIME_MEMBER_ACCESS_ATTEMPTED=NO'
    )
    print(
        'TARGET_REGION_CREATION_AUTHORIZED=NO'
    )
    print(
        'SOURCE_MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'TARGET_MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'FILE_WRITE_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )
    print(
        'JOB_ACTION_AUTHORIZED=NO'
    )
    print(
        'REV1_FAILURE_CLASS='
        'SOURCE_SET_AND_SURFACE_REPOSITORY_EQUALITY_ASSUMPTION'
    )
    print(
        'REV2_FAILURE_CLASS='
        'ABAQUS_REPOSITORY_DIRECT_CONTAINS_NOT_EXACT_KEY_SET_DIFFERENCE'
    )
    print(
        'REV3_CHANGE_SCOPE='
        'SURFACE_NAME_DIFFERENCE_IMPLEMENTATION_ONLY'
    )
    print(
        'SURFACE_EXACT_KEY_SET_MATERIALIZATION=ENABLED'
    )
    print(
        'SURFACE_PARTITION_CARDINALITY_GATE=ENABLED'
    )
    print(
        'EXPECTED_REMAINING_SOURCE_SET_COUNT=4'
    )
    print(
        'EXPECTED_REMAINING_SOURCE_SET_NAMES='
        'C;C-S-1;C-S-2;PBL'
    )
    print(
        'EXPECTED_SOURCE_RP_SET_NAMES=RP1;RP2'
    )
    print(
        'EXPECTED_CANONICAL_UNIQUE_SURFACE_COUNT=116'
    )
    print(
        'EXPECTED_CANONICAL_ONLY_SURFACE_COUNT=2'
    )
    print(
        'EXPECTED_SOURCE_ASSEMBLY_SURFACE_COUNT=114'
    )
    print(
        'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
    )


def print_failure():
    print(
        'UCFT_STAGE1B_T120_REMAINING_ASSEMBLY_SET_'
        'AND_SURFACE_CANONICAL_BLUEPRINT_'
        'READ_ONLY_AUDIT_FAILED'
    )
    print(
        'FAILED_STAGE=%s' %
        CURRENT_STAGE
    )
    print(
        'FAILED_OBJECT_NAME=%s' %
        CURRENT_OBJECT_NAME
    )
    print(
        'FAILED_DETAIL=%s' %
        CURRENT_DETAIL
    )
    print(
        'ORIGINAL_TRACEBACK_BEGIN'
    )
    traceback.print_exc()
    print(
        'ORIGINAL_TRACEBACK_END'
    )


def main():
    before_source_snapshot = None
    before_target_snapshot = None

    print_header()

    try:
        validate_environment()

        source_model = mdb.models[
            SOURCE_MODEL_NAME
        ]
        target_model = mdb.models[
            TARGET_MODEL_NAME
        ]

        before_source_snapshot = (
            source_snapshot()
        )
        before_target_snapshot = (
            target_snapshot()
        )

        validate_target_precondition(
            target_model
        )

        set_context(
            'PARSE_CANONICAL_REGION_BLUEPRINT',
            'NONE',
            'ASSEMBLY_NSET_ELSET_SURFACE_BLOCKS',
        )

        blueprint = (
            parse_canonical_region_blueprint(
                CANONICAL_INPUT_PATH
            )
        )

        audit_region_blueprint(
            source_model,
            target_model,
            blueprint,
        )

        source_unchanged = compare_snapshots(
            before_source_snapshot,
            source_snapshot(),
            'SOURCE_READ_ONLY_INVARIANTS',
        )
        target_unchanged = compare_snapshots(
            before_target_snapshot,
            target_snapshot(),
            'TARGET_READ_ONLY_INVARIANTS',
        )

        if (
                not source_unchanged or
                not target_unchanged):
            raise RegionBlueprintAuditError(
                'READ_ONLY_INVARIANTS_FAILED'
            )

        print(
            'UCFT_STAGE1B_T120_REMAINING_ASSEMBLY_SET_'
            'AND_SURFACE_CANONICAL_BLUEPRINT_'
            'READ_ONLY_AUDIT_COMPLETED_SUCCESSFULLY'
        )
        print(
            'SOURCE_READ_ONLY_INVARIANTS_FINAL=PASS'
        )
        print(
            'TARGET_READ_ONLY_INVARIANTS_FINAL=PASS'
        )
        print(
            'T120_REMAINING_ASSEMBLY_REGION_'
            'CANONICAL_BLUEPRINT_STAGE=PASS'
        )
        print(
            'T120_SOURCE_114_SURFACE_RUNTIME_MEMBER_'
            'CONTRACT_PROBE_AUTHORIZED=YES'
        )
        print(
            'T120_REMAINING_ASSEMBLY_REGION_BUILD_AUTHORIZED=NO'
        )
        print(
            'T120_MATERIAL_SECTION_MESH_BUILD_AUTHORIZED=NO'
        )
        print(
            'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
        )
        print(
            'NEXT_STEP=GENERATE_READ_ONLY_T120_SOURCE_114_'
            'SURFACE_RUNTIME_MEMBER_AND_SIDE_CONTRACT_PROBE'
        )
        print(
            'UCFT_STAGE1B_T120_REMAINING_ASSEMBLY_SET_'
            'AND_SURFACE_CANONICAL_BLUEPRINT_'
            'READ_ONLY_AUDIT_END'
        )
        print(
            'SCRIPT_END=NORMAL'
        )

    except Exception:
        print_failure()

        source_unchanged = False
        target_unchanged = False

        if before_source_snapshot is not None:
            try:
                source_unchanged = (
                    before_source_snapshot ==
                    source_snapshot()
                )
            except Exception:
                source_unchanged = False

        if before_target_snapshot is not None:
            try:
                target_unchanged = (
                    before_target_snapshot ==
                    target_snapshot()
                )
            except Exception:
                target_unchanged = False

        print(
            'SOURCE_READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' %
            (
                'PASS'
                if source_unchanged
                else
                'NOT_PROVEN'
            )
        )
        print(
            'TARGET_READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' %
            (
                'PASS'
                if target_unchanged
                else
                'NOT_PROVEN'
            )
        )
        print(
            'T120_REMAINING_ASSEMBLY_REGION_'
            'CANONICAL_BLUEPRINT_STAGE=FAILED_SAFE'
        )
        print(
            'T120_SOURCE_114_SURFACE_RUNTIME_MEMBER_'
            'CONTRACT_PROBE_AUTHORIZED=NO'
        )
        print(
            'T120_REMAINING_ASSEMBLY_REGION_BUILD_AUTHORIZED=NO'
        )
        print(
            'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
        )

        if (
                source_unchanged and
                target_unchanged):
            print(
                'SCRIPT_END=NORMAL_AFTER_READ_ONLY_FAILURE'
            )
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_WITH_'
                'PARTIAL_READ_ONLY_EVALUATION'
            )


main()

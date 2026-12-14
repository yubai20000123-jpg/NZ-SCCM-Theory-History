# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
import hashlib
import os
import sys
import traceback


SCRIPT_NAME = (
    'UCFT_STAGE1B_T120_REFERENCE_POINT_AND_'
    'CANONICAL_ALIAS_SET_CONTROLLED_BUILD_'
    'AND_POSTBUILD_AUDIT_REV2.py'
)
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1B_T120_RP_ALIAS_R2_'
    'SKIP_INSTANCE_QUALIFIED_NSETS_AND_LOCKED_'
    'TWO_REFERENCE_POINTS_FIVE_ALIAS_SETS'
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
EXPECTED_TARGET_REFERENCE_POINT_COUNT_BEFORE = 0
EXPECTED_TARGET_REFERENCE_POINT_COUNT_AFTER = 2
EXPECTED_TARGET_ASSEMBLY_SET_COUNT_BEFORE = 0
EXPECTED_TARGET_RP_ALIAS_SET_COUNT_AFTER = 5
EXPECTED_TARGET_ASSEMBLY_SURFACE_COUNT = 0

EXPECTED_SOURCE_REFERENCE_POINT_COUNT = 2
EXPECTED_SOURCE_ASSEMBLY_SET_COUNT = 6
EXPECTED_SOURCE_ASSEMBLY_SURFACE_COUNT = 114

CANONICAL_ASSEMBLY_NODE_BLOCK_COUNT = 2
CANONICAL_ASSEMBLY_NSET_BLOCK_COUNT = 5
CANONICAL_SKIPPED_INSTANCE_NSET_BLOCK_COUNT = 18
CANONICAL_ASSEMBLY_NODE_COUNT = 2
CANONICAL_ASSEMBLY_NSET_COUNT = 5

COORDINATE_TOLERANCE = 1.0e-10

REFERENCE_POINT_CONTRACTS = (
    {
        'feature_name': 'RP-1',
        'source_repository_key': 1907,
        'coupling_name': 'Constraint-RP1',
        'control_point_region_name': '_PickedSet1910',
        'node_label': 1,
        'coordinates': (
            0.0,
            1.77635684e-14,
            3105.0,
        ),
        'alias_set_names': (
            'RP1',
            '_PickedSet1910',
        ),
    },
    {
        'feature_name': 'RP-2',
        'source_repository_key': 1908,
        'coupling_name': 'Constraint-RP2',
        'control_point_region_name': '_PickedSet1912',
        'node_label': 2,
        'coordinates': (
            0.0,
            0.0,
            -105.0,
        ),
        'alias_set_names': (
            'RP2',
            '_PickedSet1912',
            '_PickedSet2094',
        ),
    },
)

EXPECTED_CANONICAL_NSET_TO_NODE = {
    'RP1': (
        1,
    ),
    '_PickedSet1910': (
        1,
    ),
    'RP2': (
        2,
    ),
    '_PickedSet1912': (
        2,
    ),
    '_PickedSet2094': (
        2,
    ),
}

CURRENT_STAGE = 'INITIALIZATION'
CURRENT_OBJECT_NAME = 'NONE'
CURRENT_DETAIL = 'NONE'


class ControlledReferencePointBuildError(Exception):
    pass


class ReferencePointPostbuildContractError(Exception):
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

    signature = file_signature(
        path
    )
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
            yes_no(
                signature['exists']
            ),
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
        encoded = value.encode(
            'ascii'
        )
    except Exception:
        raise ControlledReferencePointBuildError(
            'CANONICAL_NAME_NOT_ASCII'
        )

    if sys.version_info[0] < 3:
        return encoded

    return encoded.decode(
        'ascii'
    )


def coordinate3(value):
    return (
        float(value[0]),
        float(value[1]),
        float(value[2]),
    )


def coordinate_text(value):
    return '%.17g,%.17g,%.17g' % (
        value[0],
        value[1],
        value[2],
    )


def coordinate_matches(
        actual_value,
        expected_value):

    index = 0

    while index < 3:
        if (
                abs(
                    actual_value[index] -
                    expected_value[index]
                ) >
                COORDINATE_TOLERANCE):
            return False

        index += 1

    return True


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


def integer_tokens(line):
    result = []

    for fragment in line.split(','):
        stripped = fragment.strip()

        if not stripped:
            continue

        try:
            result.append(
                int(stripped)
            )
        except Exception:
            raise ControlledReferencePointBuildError(
                'NONINTEGER_CANONICAL_NSET_TOKEN'
            )

    return tuple(result)


def float_tokens(line):
    result = []

    for fragment in line.split(','):
        stripped = fragment.strip()

        if not stripped:
            continue

        try:
            result.append(
                float(stripped)
            )
        except Exception:
            raise ControlledReferencePointBuildError(
                'NONFLOAT_CANONICAL_NODE_TOKEN'
            )

    return tuple(result)


def parse_canonical_reference_point_blueprint(path):
    data = read_binary(path)

    try:
        text = data.decode(
            'latin-1'
        )
    except Exception:
        raise ControlledReferencePointBuildError(
            'CANONICAL_INPUT_LATIN1_DECODE_FAILED'
        )

    lines = text.splitlines()

    part_depth = 0
    assembly_depth = 0
    instance_depth = 0

    current_block = 'NONE'
    current_nset_name = 'NONE'
    current_nset_generate = False
    current_nset_has_instance = False
    current_node_nset_name = 'NONE'

    assembly_node_block_count = 0
    assembly_nset_block_count = 0
    skipped_instance_nset_block_count = 0

    nodes = {}
    nsets = {}

    for raw_line in lines:
        stripped = raw_line.strip()

        if not stripped:
            continue
        if stripped.startswith('**'):
            continue

        if stripped.startswith('*'):
            current_block = 'NONE'
            current_nset_name = 'NONE'
            current_nset_generate = False
            current_nset_has_instance = False
            current_node_nset_name = 'NONE'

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
                    current_keyword == 'NODE' and
                    at_assembly_level):
                assembly_node_block_count += 1
                current_block = 'NODE'
                current_node_nset_name = (
                    keyword_parameter(
                        stripped,
                        'NSET',
                    )
                )

                if (
                        current_node_nset_name != 'NONE' and
                        current_node_nset_name not in nsets):
                    nsets[
                        current_node_nset_name
                    ] = []

                continue

            if (
                    current_keyword == 'NSET' and
                    at_assembly_level):
                current_nset_name = (
                    keyword_parameter(
                        stripped,
                        'NSET',
                    )
                )
                instance_parameter = (
                    keyword_parameter(
                        stripped,
                        'INSTANCE',
                    )
                )
                current_nset_has_instance = (
                    instance_parameter != 'NONE'
                )
                current_nset_generate = (
                    'GENERATE' in
                    stripped.upper()
                )

                if current_nset_name == 'NONE':
                    raise ControlledReferencePointBuildError(
                        'CANONICAL_ASSEMBLY_NSET_NAME_MISSING'
                    )

                if current_nset_has_instance:
                    current_block = (
                        'SKIP_INSTANCE_NSET'
                    )
                    skipped_instance_nset_block_count += 1
                else:
                    current_block = 'NSET'
                    assembly_nset_block_count += 1

                    if current_nset_name not in nsets:
                        nsets[
                            current_nset_name
                        ] = []

                continue

            continue

        if current_block == 'NODE':
            values = float_tokens(
                stripped
            )

            if len(values) != 4:
                raise ControlledReferencePointBuildError(
                    'CANONICAL_ASSEMBLY_NODE_RECORD_LENGTH_INVALID'
                )

            label = int(values[0])
            coordinate = (
                values[1],
                values[2],
                values[3],
            )

            if label in nodes:
                raise ControlledReferencePointBuildError(
                    'DUPLICATE_CANONICAL_ASSEMBLY_NODE_LABEL'
                )

            nodes[label] = coordinate

            if current_node_nset_name != 'NONE':
                nsets[
                    current_node_nset_name
                ].append(label)

            continue

        if current_block == 'NSET':
            values = integer_tokens(
                stripped
            )

            if current_nset_generate:
                if len(values) != 3:
                    raise ControlledReferencePointBuildError(
                        'CANONICAL_ASSEMBLY_NSET_GENERATE_LENGTH_INVALID'
                    )

                start_label = values[0]
                end_label = values[1]
                increment = values[2]

                if increment <= 0:
                    raise ControlledReferencePointBuildError(
                        'CANONICAL_ASSEMBLY_NSET_GENERATE_INCREMENT_INVALID'
                    )

                label = start_label

                while label <= end_label:
                    nsets[
                        current_nset_name
                    ].append(label)
                    label += increment
            else:
                nsets[
                    current_nset_name
                ].extend(values)

            continue

        if current_block == 'SKIP_INSTANCE_NSET':
            continue

    if (
            part_depth != 0 or
            assembly_depth != 0 or
            instance_depth != 0):
        raise ControlledReferencePointBuildError(
            'CANONICAL_SCOPE_DEPTH_NOT_CLOSED'
        )

    normalized_nsets = {}

    for name in nsets:
        normalized_nsets[name] = tuple(
            nsets[name]
        )

    return {
        'assembly_node_block_count':
            assembly_node_block_count,
        'assembly_nset_block_count':
            assembly_nset_block_count,
        'skipped_instance_nset_block_count':
            skipped_instance_nset_block_count,
        'nodes':
            nodes,
        'nsets':
            normalized_nsets,
    }


def source_snapshot():
    source_model = mdb.models[
        SOURCE_MODEL_NAME
    ]
    assembly = source_model.rootAssembly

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
        sorted_keys(source_model.parts),
        sorted_keys(assembly.instances),
        tuple(feature_records),
        sorted_keys(
            assembly.referencePoints
        ),
        sorted_keys(assembly.sets),
        sorted_keys(assembly.surfaces),
        sorted_keys(source_model.constraints),
        sorted_keys(source_model.interactions),
        sorted_keys(source_model.loads),
        sorted_keys(
            source_model.boundaryConditions
        ),
    )


def compare_source_snapshots(
        before_snapshot,
        after_snapshot):

    labels = (
        'MDB_PATH_NAME_UNCHANGED',
        'WORKING_DIRECTORY_UNCHANGED',
        'JOB_NAMES_UNCHANGED',
        'SOURCE_PART_NAMES_UNCHANGED',
        'SOURCE_INSTANCE_NAMES_UNCHANGED',
        'SOURCE_ASSEMBLY_FEATURE_STATE_UNCHANGED',
        'SOURCE_REFERENCE_POINT_KEYS_UNCHANGED',
        'SOURCE_ASSEMBLY_SET_NAMES_UNCHANGED',
        'SOURCE_ASSEMBLY_SURFACE_NAMES_UNCHANGED',
        'SOURCE_CONSTRAINT_NAMES_UNCHANGED',
        'SOURCE_INTERACTION_NAMES_UNCHANGED',
        'SOURCE_LOAD_NAMES_UNCHANGED',
        'SOURCE_BOUNDARY_CONDITION_NAMES_UNCHANGED',
    )

    all_pass = True
    index = 0

    print(
        'SOURCE_READ_ONLY_INVARIANT_COMPARISON_BEGIN'
    )

    while index < len(labels):
        match_value = (
            before_snapshot[index] ==
            after_snapshot[index]
        )

        print(
            '%s=%s' % (
                labels[index],
                yes_no(match_value),
            )
        )

        if not match_value:
            all_pass = False

        index += 1

    print(
        'SOURCE_READ_ONLY_INVARIANTS=%s' %
        (
            'PASS'
            if all_pass
            else
            'FAIL'
        )
    )
    print(
        'SOURCE_READ_ONLY_INVARIANT_COMPARISON_END'
    )

    return all_pass


def target_instance_signature(
        target_model):

    assembly = target_model.rootAssembly
    records = []

    for name in sorted_keys(
            assembly.instances):

        instance = assembly.instances[
            name
        ]

        records.append(
            (
                name,
                str(instance.partName),
                bool(instance.dependent),
            )
        )

    return tuple(records)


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
        SOURCE_MODEL_NAME in
        mdb.models
    )
    target_present = (
        TARGET_MODEL_NAME in
        mdb.models
    )

    print(
        'T120_RP_ALIAS_ENVIRONMENT_BEGIN'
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
        'T120_RP_ALIAS_ENVIRONMENT=%s' %
        (
            'PASS'
            if contract
            else
            'FAIL'
        )
    )
    print(
        'T120_RP_ALIAS_ENVIRONMENT_END'
    )

    if not contract:
        raise ControlledReferencePointBuildError(
            'ENVIRONMENT_CONTRACT_FAILED'
        )


def validate_target_precondition(
        target_model):

    set_context(
        'VALIDATE_TARGET_PRECONDITION',
        'NONE',
        'SIX_PART_THIRTY_INSTANCE_STAGE_REQUIRED',
    )

    assembly = target_model.rootAssembly
    instance_signature = (
        target_instance_signature(
            target_model
        )
    )
    dependent_count = 0

    for record in instance_signature:
        if record[2]:
            dependent_count += 1

    conditions = (
        len(target_model.parts) ==
        EXPECTED_TARGET_PART_COUNT,
        len(assembly.instances) ==
        EXPECTED_TARGET_INSTANCE_COUNT,
        dependent_count ==
        EXPECTED_TARGET_INSTANCE_COUNT,
        len(assembly.referencePoints) ==
        EXPECTED_TARGET_REFERENCE_POINT_COUNT_BEFORE,
        len(assembly.sets) ==
        EXPECTED_TARGET_ASSEMBLY_SET_COUNT_BEFORE,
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
        'TARGET_REFERENCE_POINT_COUNT_ZERO',
        'TARGET_ASSEMBLY_SET_COUNT_ZERO',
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
        'TARGET_RP_ALIAS_PRECONDITION_BEGIN'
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
        'TARGET_RP_ALIAS_PRECONDITION=%s' %
        (
            'PASS'
            if all_pass
            else
            'FAIL'
        )
    )
    print(
        'TARGET_RP_ALIAS_PRECONDITION_END'
    )

    if not all_pass:
        raise ControlledReferencePointBuildError(
            'TARGET_RP_ALIAS_PRECONDITION_FAILED'
        )

    return instance_signature


def validate_source_contract(
        source_model,
        canonical_blueprint):

    set_context(
        'VALIDATE_SOURCE_AND_CANONICAL_RP_CONTRACT',
        'NONE',
        'LOCKED_COUPLING_REGION_AND_CANONICAL_NODE_NSET',
    )

    assembly = source_model.rootAssembly
    nodes = canonical_blueprint[
        'nodes'
    ]
    nsets = canonical_blueprint[
        'nsets'
    ]

    canonical_block_contract = (
        canonical_blueprint[
            'assembly_node_block_count'
        ] ==
        CANONICAL_ASSEMBLY_NODE_BLOCK_COUNT and
        canonical_blueprint[
            'assembly_nset_block_count'
        ] ==
        CANONICAL_ASSEMBLY_NSET_BLOCK_COUNT and
        canonical_blueprint[
            'skipped_instance_nset_block_count'
        ] ==
        CANONICAL_SKIPPED_INSTANCE_NSET_BLOCK_COUNT and
        len(nodes) ==
        CANONICAL_ASSEMBLY_NODE_COUNT and
        len(nsets) ==
        CANONICAL_ASSEMBLY_NSET_COUNT
    )

    source_repository_contract = (
        len(assembly.referencePoints) ==
        EXPECTED_SOURCE_REFERENCE_POINT_COUNT and
        len(assembly.sets) ==
        EXPECTED_SOURCE_ASSEMBLY_SET_COUNT and
        len(assembly.surfaces) ==
        EXPECTED_SOURCE_ASSEMBLY_SURFACE_COUNT
    )

    canonical_names = list(
        nsets.keys()
    )
    canonical_names.sort()
    expected_names = list(
        EXPECTED_CANONICAL_NSET_TO_NODE.keys()
    )
    expected_names.sort()

    canonical_nset_contract = (
        tuple(canonical_names) ==
        tuple(expected_names)
    )

    print(
        'SOURCE_CANONICAL_RP_CONTRACT_BEGIN'
    )
    print(
        'CANONICAL_ASSEMBLY_NODE_BLOCK_COUNT=%d' %
        canonical_blueprint[
            'assembly_node_block_count'
        ]
    )
    print(
        'CANONICAL_ASSEMBLY_NSET_BLOCK_COUNT=%d' %
        canonical_blueprint[
            'assembly_nset_block_count'
        ]
    )
    print(
        'CANONICAL_SKIPPED_INSTANCE_NSET_BLOCK_COUNT=%d' %
        canonical_blueprint[
            'skipped_instance_nset_block_count'
        ]
    )
    print(
        'EXPECTED_SKIPPED_INSTANCE_NSET_BLOCK_COUNT=%d' %
        CANONICAL_SKIPPED_INSTANCE_NSET_BLOCK_COUNT
    )
    print(
        'CANONICAL_ASSEMBLY_NODE_COUNT=%d' %
        len(nodes)
    )
    print(
        'CANONICAL_ASSEMBLY_NSET_COUNT=%d' %
        len(nsets)
    )
    print(
        'SOURCE_REFERENCE_POINT_COUNT=%d' %
        len(assembly.referencePoints)
    )
    print(
        'SOURCE_ASSEMBLY_SET_COUNT=%d' %
        len(assembly.sets)
    )
    print(
        'SOURCE_ASSEMBLY_SURFACE_COUNT=%d' %
        len(assembly.surfaces)
    )
    print(
        'CANONICAL_BLOCK_COUNT_CONTRACT=%s' %
        yes_no(
            canonical_block_contract
        )
    )
    print(
        'SOURCE_REPOSITORY_COUNT_CONTRACT=%s' %
        yes_no(
            source_repository_contract
        )
    )
    print(
        'CANONICAL_RP_ALIAS_NSET_NAME_CONTRACT=%s' %
        yes_no(
            canonical_nset_contract
        )
    )

    if not canonical_nset_contract:
        raise ControlledReferencePointBuildError(
            'CANONICAL_RP_ALIAS_NSET_NAME_CONTRACT_FAILED'
        )

    for set_name in expected_names:
        expected_labels = (
            EXPECTED_CANONICAL_NSET_TO_NODE[
                set_name
            ]
        )
        actual_labels = nsets[
            set_name
        ]
        match_value = (
            actual_labels ==
            expected_labels
        )

        print(
            'CANONICAL_RP_ALIAS_NSET='
            'NAME:%s|LABELS:%s|EXPECTED:%s|MATCH:%s' % (
                set_name,
                ';'.join([
                    str(value)
                    for value in actual_labels
                ]),
                ';'.join([
                    str(value)
                    for value in expected_labels
                ]),
                yes_no(match_value),
            )
        )

        if not match_value:
            raise ControlledReferencePointBuildError(
                'CANONICAL_RP_ALIAS_NSET_LABEL_CONTRACT_FAILED:' +
                set_name
            )

    for contract in REFERENCE_POINT_CONTRACTS:
        coupling_name = contract[
            'coupling_name'
        ]

        if coupling_name not in source_model.constraints:
            raise ControlledReferencePointBuildError(
                'SOURCE_COUPLING_MISSING:' +
                coupling_name
            )

        coupling = source_model.constraints[
            coupling_name
        ]
        control_point_region = (
            coupling.controlPoint
        )

        region_contract = (
            type(control_point_region) is tuple and
            len(control_point_region) == 5 and
            str(control_point_region[0]) ==
            contract[
                'control_point_region_name'
            ] and
            str(control_point_region[1]) ==
            'Assembly' and
            int(control_point_region[2]) == 1 and
            int(control_point_region[3]) == 1 and
            int(control_point_region[4]) == 1
        )

        node_label = contract[
            'node_label'
        ]
        node_present = (
            node_label in nodes
        )

        coordinate_contract = (
            node_present and
            coordinate_matches(
                coordinate3(
                    nodes[node_label]
                ),
                contract[
                    'coordinates'
                ],
            )
        )

        aliases_contract = True

        for alias_name in contract[
                'alias_set_names']:
            if (
                    nsets[alias_name] !=
                    (
                        node_label,
                    )):
                aliases_contract = False

        print(
            'SOURCE_RP_CONTRACT='
            'FEATURE:%s|SOURCE_KEY:%d|COUPLING:%s|'
            'CONTROL_POINT_REGION:%s|NODE:%d|XYZ:%s|'
            'ALIASES:%s|REGION_CONTRACT:%s|'
            'COORDINATE_CONTRACT:%s|ALIAS_CONTRACT:%s|'
            'PASS:%s' % (
                contract['feature_name'],
                contract[
                    'source_repository_key'
                ],
                coupling_name,
                contract[
                    'control_point_region_name'
                ],
                node_label,
                coordinate_text(
                    contract[
                        'coordinates'
                    ]
                ),
                ';'.join(
                    contract[
                        'alias_set_names'
                    ]
                ),
                yes_no(region_contract),
                yes_no(coordinate_contract),
                yes_no(aliases_contract),
                yes_no(
                    region_contract and
                    coordinate_contract and
                    aliases_contract
                ),
            )
        )

        if (
                not region_contract or
                not coordinate_contract or
                not aliases_contract):
            raise ControlledReferencePointBuildError(
                'SOURCE_RP_CONTRACT_FAILED:' +
                contract['feature_name']
            )

    overall_contract = (
        canonical_block_contract and
        source_repository_contract and
        canonical_nset_contract
    )

    print(
        'SOURCE_CANONICAL_RP_CONTRACT=%s' %
        (
            'PASS'
            if overall_contract
            else
            'FAIL'
        )
    )
    print(
        'SOURCE_CANONICAL_RP_CONTRACT_END'
    )

    if not overall_contract:
        raise ControlledReferencePointBuildError(
            'SOURCE_CANONICAL_RP_CONTRACT_FAILED'
        )


def create_reference_points_and_alias_sets(
        target_model,
        created_feature_names,
        created_set_names,
        created_records):

    assembly = target_model.rootAssembly

    for contract in REFERENCE_POINT_CONTRACTS:
        feature_name = contract[
            'feature_name'
        ]

        set_context(
            'CREATE_TARGET_REFERENCE_POINT',
            feature_name,
            'LOCKED_CANONICAL_COORDINATE',
        )

        feature = assembly.ReferencePoint(
            point=contract[
                'coordinates'
            ]
        )
        actual_feature_name = str(
            feature.name
        )
        feature_id = int(
            feature.id
        )

        if actual_feature_name != feature_name:
            raise ReferencePointPostbuildContractError(
                'TARGET_REFERENCE_POINT_FEATURE_NAME_MISMATCH:' +
                feature_name
            )

        if feature_id not in assembly.referencePoints:
            raise ReferencePointPostbuildContractError(
                'TARGET_REFERENCE_POINT_REPOSITORY_KEY_MISSING:' +
                feature_name
            )

        created_feature_names.append(
            feature_name
        )

        created_records[
            feature_name
        ] = {
            'feature_id': feature_id,
            'coordinates': contract[
                'coordinates'
            ],
            'node_label': contract[
                'node_label'
            ],
            'alias_set_names': contract[
                'alias_set_names'
            ],
        }

        print(
            'TARGET_REFERENCE_POINT_CREATED='
            'FEATURE:%s|TARGET_FEATURE_ID:%d|'
            'SOURCE_REPOSITORY_KEY:%d|NODE_LABEL:%d|'
            'XYZ:%s' % (
                feature_name,
                feature_id,
                contract[
                    'source_repository_key'
                ],
                contract[
                    'node_label'
                ],
                coordinate_text(
                    contract[
                        'coordinates'
                    ]
                ),
            )
        )

        reference_point_object = (
            assembly.referencePoints[
                feature_id
            ]
        )

        for alias_name in contract[
                'alias_set_names']:

            set_context(
                'CREATE_TARGET_RP_ALIAS_SET',
                alias_name,
                'SINGLE_REFERENCE_POINT_REGION',
            )

            assembly.Set(
                name=alias_name,
                referencePoints=(
                    reference_point_object,
                ),
            )
            created_set_names.append(
                alias_name
            )

            if alias_name not in assembly.sets:
                raise ReferencePointPostbuildContractError(
                    'TARGET_RP_ALIAS_SET_REPOSITORY_KEY_MISSING:' +
                    alias_name
                )

            print(
                'TARGET_RP_ALIAS_SET_CREATED='
                'NAME:%s|FEATURE:%s|'
                'TARGET_FEATURE_ID:%d|NODE_LABEL:%d' % (
                    alias_name,
                    feature_name,
                    feature_id,
                    contract[
                        'node_label'
                    ],
                )
            )


def audit_target_postbuild(
        target_model,
        before_instance_signature,
        created_records):

    set_context(
        'AUDIT_TARGET_RP_ALIAS_POSTBUILD',
        'NONE',
        'REFERENCE_POINT_FEATURE_AND_ALIAS_REPOSITORY_CLOSURE',
    )

    assembly = target_model.rootAssembly
    after_instance_signature = (
        target_instance_signature(
            target_model
        )
    )

    expected_feature_names = []
    expected_set_names = []

    for contract in REFERENCE_POINT_CONTRACTS:
        expected_feature_names.append(
            contract[
                'feature_name'
            ]
        )

        for alias_name in contract[
                'alias_set_names']:
            expected_set_names.append(
                alias_name
            )

    expected_feature_names.sort()
    expected_set_names.sort()

    actual_rp_feature_names = []

    for name in sorted_keys(
            assembly.features):
        if name in expected_feature_names:
            actual_rp_feature_names.append(
                name
            )

    actual_rp_feature_names.sort()

    actual_set_names = list(
        assembly.sets.keys()
    )
    actual_set_names.sort()

    rp_repository_keys = list(
        assembly.referencePoints.keys()
    )
    rp_repository_keys.sort()

    created_record_contract = True

    for feature_name in expected_feature_names:
        if feature_name not in created_records:
            created_record_contract = False
            continue

        feature_id = created_records[
            feature_name
        ]['feature_id']

        if feature_id not in assembly.referencePoints:
            created_record_contract = False

        if feature_name not in assembly.features:
            created_record_contract = False

        if (
                int(
                    assembly.features[
                        feature_name
                    ].id
                ) !=
                feature_id):
            created_record_contract = False

        if bool(
                assembly.features[
                    feature_name
                ].isSuppressed()
        ):
            created_record_contract = False

    conditions = (
        len(assembly.referencePoints) ==
        EXPECTED_TARGET_REFERENCE_POINT_COUNT_AFTER,
        tuple(actual_rp_feature_names) ==
        tuple(expected_feature_names),
        len(actual_set_names) ==
        EXPECTED_TARGET_RP_ALIAS_SET_COUNT_AFTER,
        tuple(actual_set_names) ==
        tuple(expected_set_names),
        len(assembly.surfaces) ==
        EXPECTED_TARGET_ASSEMBLY_SURFACE_COUNT,
        before_instance_signature ==
        after_instance_signature,
        created_record_contract,
        len(target_model.materials) == 0,
        len(target_model.sections) == 0,
        len(target_model.constraints) == 0,
        len(target_model.interactions) == 0,
        len(target_model.loads) == 0,
        len(target_model.boundaryConditions) == 0,
    )

    labels = (
        'TARGET_REFERENCE_POINT_COUNT_2',
        'TARGET_REFERENCE_POINT_FEATURE_NAMES_EXACT',
        'TARGET_RP_ALIAS_SET_COUNT_5',
        'TARGET_RP_ALIAS_SET_NAMES_EXACT',
        'TARGET_ASSEMBLY_SURFACE_COUNT_ZERO',
        'TARGET_THIRTY_INSTANCE_SIGNATURE_UNCHANGED',
        'TARGET_CREATED_RP_RECORDS_CLOSED',
        'TARGET_MATERIAL_COUNT_ZERO',
        'TARGET_SECTION_COUNT_ZERO',
        'TARGET_CONSTRAINT_COUNT_ZERO',
        'TARGET_INTERACTION_COUNT_ZERO',
        'TARGET_LOAD_COUNT_ZERO',
        'TARGET_BOUNDARY_CONDITION_COUNT_ZERO',
    )

    print(
        'TARGET_RP_ALIAS_POSTBUILD_AUDIT_BEGIN'
    )
    print(
        'TARGET_REFERENCE_POINT_REPOSITORY_KEYS=%s' %
        ';'.join([
            str(value)
            for value in rp_repository_keys
        ])
    )
    print(
        'TARGET_REFERENCE_POINT_FEATURE_NAMES=%s' %
        ';'.join(
            actual_rp_feature_names
        )
    )
    print(
        'TARGET_RP_ALIAS_SET_NAMES=%s' %
        ';'.join(
            actual_set_names
        )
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
        'TARGET_RP_ALIAS_POSTBUILD_AUDIT=%s' %
        (
            'PASS'
            if all_pass
            else
            'FAIL'
        )
    )
    print(
        'TARGET_RP_ALIAS_POSTBUILD_AUDIT_END'
    )

    if not all_pass:
        raise ReferencePointPostbuildContractError(
            'TARGET_RP_ALIAS_POSTBUILD_AUDIT_FAILED'
        )


def rollback_created_objects(
        target_model,
        created_feature_names,
        created_set_names,
        before_instance_signature):

    print(
        'TARGET_RP_ALIAS_ROLLBACK_BEGIN'
    )

    assembly = target_model.rootAssembly
    set_delete_pass = True

    index = len(created_set_names) - 1

    while index >= 0:
        set_name = created_set_names[
            index
        ]

        if set_name in assembly.sets:
            try:
                del assembly.sets[
                    set_name
                ]
            except Exception:
                set_delete_pass = False
                traceback.print_exc()

        index -= 1

    remaining_feature_names = []

    for feature_name in created_feature_names:
        if feature_name in assembly.features:
            remaining_feature_names.append(
                feature_name
            )

    feature_delete_pass = True

    if len(remaining_feature_names) > 0:
        try:
            assembly.deleteFeatures(
                featureNames=tuple(
                    remaining_feature_names
                )
            )
        except Exception:
            feature_delete_pass = False
            traceback.print_exc()

    after_instance_signature = (
        target_instance_signature(
            target_model
        )
    )

    rollback_pass = (
        set_delete_pass and
        feature_delete_pass and
        len(assembly.referencePoints) == 0 and
        len(assembly.sets) == 0 and
        len(assembly.surfaces) == 0 and
        before_instance_signature ==
        after_instance_signature
    )

    print(
        'ROLLBACK_RP_ALIAS_SET_DELETE=%s' %
        yes_no(set_delete_pass)
    )
    print(
        'ROLLBACK_REFERENCE_POINT_FEATURE_DELETE=%s' %
        yes_no(feature_delete_pass)
    )
    print(
        'TARGET_REFERENCE_POINT_COUNT_AFTER_ROLLBACK=%d' %
        len(assembly.referencePoints)
    )
    print(
        'TARGET_ASSEMBLY_SET_COUNT_AFTER_ROLLBACK=%d' %
        len(assembly.sets)
    )
    print(
        'TARGET_ASSEMBLY_SURFACE_COUNT_AFTER_ROLLBACK=%d' %
        len(assembly.surfaces)
    )
    print(
        'TARGET_THIRTY_INSTANCE_SIGNATURE_RETAINED=%s' %
        yes_no(
            before_instance_signature ==
            after_instance_signature
        )
    )
    print(
        'TARGET_RP_ALIAS_ROLLBACK=%s' %
        (
            'PASS'
            if rollback_pass
            else
            'FAIL'
        )
    )
    print(
        'TARGET_RP_ALIAS_ROLLBACK_END'
    )

    return rollback_pass


def print_header():
    print(
        'UCFT_STAGE1B_T120_REFERENCE_POINT_AND_'
        'CANONICAL_ALIAS_SET_CONTROLLED_BUILD_'
        'AND_POSTBUILD_AUDIT_BEGIN'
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
        'REFERENCE_POINT_COUNT_TO_CREATE=2'
    )
    print(
        'REV1_FAILURE_CLASS='
        'INSTANCE_QUALIFIED_NSET_NOT_SKIPPED'
    )
    print(
        'REV2_CHANGE_SCOPE='
        'CANONICAL_NSET_SCOPE_CLASSIFICATION_ONLY'
    )
    print(
        'CANONICAL_ASSEMBLY_NSET_BLOCK_COUNT_EXPECTED=5'
    )
    print(
        'CANONICAL_INSTANCE_QUALIFIED_NSET_BLOCK_COUNT_SKIPPED=18'
    )
    print(
        'CANONICAL_RP_ALIAS_SET_COUNT_TO_CREATE=5'
    )
    print(
        'REFERENCE_POINT_COORDINATE_SOURCE='
        'LOCKED_CANONICAL_INPUT_ASSEMBLY_NODE_NSET'
    )
    print(
        'SOURCE_COUPLING_BINDING_SOURCE='
        'COUPLING_CONTROLPOINT_REGION_TUPLE'
    )
    print(
        'REFERENCE_POINT_DIRECT_POINT_ATTRIBUTE_ACCESS=NO'
    )
    print(
        'SET_REFERENCEPOINTS_MEMBER_ACCESS=NO'
    )
    print(
        'TARGET_INSTANCE_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'TARGET_REFERENCE_POINT_CREATION_AUTHORIZED=YES'
    )
    print(
        'TARGET_RP_ALIAS_SET_CREATION_AUTHORIZED=YES'
    )
    print(
        'TARGET_NON_RP_ASSEMBLY_SET_CREATION_AUTHORIZED=NO'
    )
    print(
        'TARGET_ASSEMBLY_SURFACE_CREATION_AUTHORIZED=NO'
    )
    print(
        'SOURCE_NON_RP_ASSEMBLY_SET_COUNT_DEFERRED=1'
    )
    print(
        'SOURCE_ASSEMBLY_SURFACE_COUNT_DEFERRED=114'
    )
    print(
        'MATERIAL_SECTION_MESH_STEP_CONSTRAINT_INTERACTION_'
        'LOAD_JOB_SAVE_AUTHORIZED=NO'
    )
    print(
        'FAILURE_ROLLBACK_SCOPE='
        'CREATED_FIVE_SETS_AND_TWO_RP_FEATURES_ONLY'
    )
    print(
        'TARGET_MODEL_DELETION_AUTHORIZED=NO'
    )
    print(
        'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
    )


def print_failure():
    print(
        'UCFT_STAGE1B_T120_REFERENCE_POINT_AND_'
        'CANONICAL_ALIAS_SET_CONTROLLED_BUILD_'
        'AND_POSTBUILD_AUDIT_FAILED'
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
    before_instance_signature = None
    created_feature_names = []
    created_set_names = []
    created_records = {}
    target_model = None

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
        before_instance_signature = (
            validate_target_precondition(
                target_model
            )
        )

        set_context(
            'PARSE_CANONICAL_RP_BLUEPRINT',
            'NONE',
            'ASSEMBLY_NODE_AND_NSET_ONLY',
        )

        canonical_blueprint = (
            parse_canonical_reference_point_blueprint(
                CANONICAL_INPUT_PATH
            )
        )

        validate_source_contract(
            source_model,
            canonical_blueprint,
        )

        create_reference_points_and_alias_sets(
            target_model,
            created_feature_names,
            created_set_names,
            created_records,
        )

        audit_target_postbuild(
            target_model,
            before_instance_signature,
            created_records,
        )

        source_unchanged = (
            compare_source_snapshots(
                before_source_snapshot,
                source_snapshot(),
            )
        )

        if not source_unchanged:
            raise ReferencePointPostbuildContractError(
                'SOURCE_CHANGED_DURING_RP_ALIAS_BUILD'
            )

        print(
            'UCFT_STAGE1B_T120_REFERENCE_POINT_AND_'
            'CANONICAL_ALIAS_SET_CONTROLLED_BUILD_'
            'AND_POSTBUILD_AUDIT_COMPLETED_SUCCESSFULLY'
        )
        print(
            'TARGET_MODEL_RETAINED_IN_CURRENT_SESSION=YES'
        )
        print(
            'MDB_SAVE_ACTION_BY_THIS_SCRIPT=NO'
        )
        print(
            'TARGET_PART_COUNT=6'
        )
        print(
            'TARGET_ACTIVE_INSTANCE_COUNT=30'
        )
        print(
            'TARGET_REFERENCE_POINT_COUNT=2'
        )
        print(
            'TARGET_RP_ALIAS_SET_COUNT=5'
        )
        print(
            'TARGET_ASSEMBLY_SURFACE_COUNT=0'
        )
        print(
            'ALL_TWO_TARGET_REFERENCE_POINT_CREATION_CONTRACTS=PASS'
        )
        print(
            'ALL_FIVE_TARGET_RP_ALIAS_SET_NAME_AND_BINDING_'
            'CREATION_CONTRACTS=PASS'
        )
        print(
            'SOURCE_READ_ONLY_INVARIANTS_FINAL=PASS'
        )
        print(
            'T120_REFERENCE_POINT_AND_CANONICAL_ALIAS_STAGE=PASS'
        )
        print(
            'T120_REMAINING_ASSEMBLY_REGION_BLUEPRINT_'
            'AUDIT_AUTHORIZED=YES'
        )
        print(
            'T120_MATERIAL_SECTION_MESH_BUILD_AUTHORIZED=NO'
        )
        print(
            'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
        )
        print(
            'NEXT_STEP=GENERATE_READ_ONLY_T120_REMAINING_'
            'ASSEMBLY_SET_AND_SURFACE_MEMBER_BLUEPRINT_AUDIT'
        )
        print(
            'UCFT_STAGE1B_T120_REFERENCE_POINT_AND_'
            'CANONICAL_ALIAS_SET_CONTROLLED_BUILD_'
            'AND_POSTBUILD_AUDIT_END'
        )
        print(
            'SCRIPT_END=NORMAL'
        )

    except Exception:
        print_failure()

        rollback_pass = False

        if (
                target_model is not None and
                before_instance_signature is not None):
            rollback_pass = (
                rollback_created_objects(
                    target_model,
                    created_feature_names,
                    created_set_names,
                    before_instance_signature,
                )
            )

        source_unchanged = False

        if before_source_snapshot is not None:
            try:
                source_unchanged = (
                    compare_source_snapshots(
                        before_source_snapshot,
                        source_snapshot(),
                    )
                )
            except Exception:
                source_unchanged = False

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
            'TARGET_RP_ALIAS_ROLLBACK_AFTER_FAILURE=%s' %
            (
                'PASS'
                if rollback_pass
                else
                'FAIL'
            )
        )
        print(
            'TARGET_SIX_PART_THIRTY_INSTANCE_STAGE_'
            'RETAINED_AFTER_FAILURE=%s' %
            (
                'PASS'
                if rollback_pass
                else
                'NOT_PROVEN'
            )
        )
        print(
            'T120_REFERENCE_POINT_AND_CANONICAL_ALIAS_STAGE='
            'FAILED_SAFE'
        )
        print(
            'T120_REMAINING_ASSEMBLY_REGION_BLUEPRINT_'
            'AUDIT_AUTHORIZED=NO'
        )
        print(
            'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
        )

        if (
                source_unchanged and
                rollback_pass):
            print(
                'SCRIPT_END=NORMAL_AFTER_SAFE_RP_ALIAS_ROLLBACK'
            )
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_WITH_'
                'PARTIAL_SAFETY_EVALUATION'
            )


main()

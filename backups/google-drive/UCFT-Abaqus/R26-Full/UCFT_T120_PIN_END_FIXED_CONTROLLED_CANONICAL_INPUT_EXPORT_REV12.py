# -*- coding: ascii -*-
from abaqus import mdb
from abaqusConstants import OFF

import hashlib
import os
import sys
import traceback


SCRIPT_NAME = (
    'UCFT_T120_PIN_END_FIXED_CONTROLLED_'
    'CANONICAL_INPUT_EXPORT_REV12.py'
)
SCRIPT_REVISION = 12
SCRIPT_BUILD_MARKER = (
    'UCFT_T120_R12_PERSISTENT_CANONICAL_INPUT_'
    'CONTROLLED_EXPORT_AFTER_SOURCE_CLOSURE'
)

TARGET_MODEL_NAME = (
    'UCFT_T120_PARAMETRIC_PIN_END_FIXED_V1'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

CANONICAL_JOB_NAME = (
    'UCFT_T120_PARAMETRIC_PIN_END_FIXED_V1_CANONICAL_R12'
)
CANONICAL_INPUT_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    CANONICAL_JOB_NAME + '.inp',
)
CANONICAL_SHA256_PATH = os.path.join(
    EXPECTED_WORKING_DIRECTORY,
    CANONICAL_JOB_NAME + '.sha256.txt',
)

JOB_SIDE_FILE_EXTENSIONS = (
    '.com',
    '.dat',
    '.log',
    '.msg',
    '.odb',
    '.pac',
    '.par',
    '.pes',
    '.pmg',
    '.prt',
    '.res',
    '.sim',
    '.sta',
    '.stt',
)

EXPECTED_PART_COUNT = 5
EXPECTED_INSTANCE_COUNT = 28
EXPECTED_CONSTRAINT_COUNT = 69
EXPECTED_INTERACTION_COUNT = 16
EXPECTED_INTERACTION_PROPERTY_COUNT = 2
EXPECTED_REFERENCE_POINT_COUNT = 26
EXPECTED_ASSEMBLY_SET_COUNT = 26
EXPECTED_BOUNDARY_CONDITION_COUNT = 27
EXPECTED_STEP_COUNT = 2

SHELL_UHPC_PROPERTY = (
    'UCFT_SHELL_UHPC_CONTACT_PROPERTY'
)
PIN_HOLE_PROPERTY = (
    'UCFT_PIN_HOLE_FRICTIONLESS_PROPERTY'
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'

CANONICAL_JOB_CREATED = False
CANONICAL_INPUT_CREATED = False
INPUT_SHA256 = 'UNAVAILABLE'
INPUT_SIZE = -1


def text(value):
    try:
        return str(value)
    except Exception:
        try:
            return repr(value)
        except Exception:
            return '<UNPRINTABLE>'


def fail(message):
    raise RuntimeError(message)


def require(condition, message):
    if not condition:
        fail(message)


def set_context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT

    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def norm_space(value):
    return ' '.join(
        text(value).strip().split()
    )


def norm_name(value):
    value = norm_space(value)
    if (
            len(value) >= 2 and
            value[0] == '"' and
            value[-1] == '"'):
        value = value[1:-1]
    return value.upper()


def norm_key(value):
    value = norm_name(value)
    return value.replace(' ', '').replace('-', '')


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(value)
        )
    )


def native_sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort(
        key=lambda item: text(item).upper()
    )
    return keys


def get_mdb_path():
    candidates = (
        'pathName',
        'name',
    )

    for member_name in candidates:
        try:
            value = getattr(mdb, member_name)
        except Exception:
            continue

        if value:
            return text(value)

    return ''


def sha256_file(path):
    digest = hashlib.sha256()
    handle = open(path, 'rb')

    try:
        while True:
            chunk = handle.read(1048576)

            if not chunk:
                break

            digest.update(chunk)
    finally:
        handle.close()

    return digest.hexdigest()


def exact_job_side_paths():
    paths = []

    for extension in JOB_SIDE_FILE_EXTENSIONS:
        paths.append(
            os.path.join(
                EXPECTED_WORKING_DIRECTORY,
                CANONICAL_JOB_NAME + extension,
            )
        )

    return tuple(paths)


def repository_fingerprint(model):
    assembly = model.rootAssembly

    return (
        tuple(native_sorted_keys(model.parts)),
        tuple(native_sorted_keys(model.materials)),
        tuple(native_sorted_keys(model.sections)),
        tuple(native_sorted_keys(assembly.instances)),
        tuple(native_sorted_keys(assembly.sets)),
        tuple(native_sorted_keys(assembly.referencePoints)),
        tuple(native_sorted_keys(model.constraints)),
        tuple(native_sorted_keys(model.interactions)),
        tuple(native_sorted_keys(model.interactionProperties)),
        tuple(native_sorted_keys(model.boundaryConditions)),
        tuple(native_sorted_keys(model.steps)),
    )


def expected_support_records():
    records = []

    for side in ('L', 'R'):
        for number in range(1, 7):
            token = '%s_%02d' % (
                side,
                number,
            )
            pin_name = 'PART-27-%s-%02d' % (
                side,
                number,
            )

            records.append(
                {
                    'token': token,
                    'pin_name': pin_name,
                    'end_label': 'ZNEG',
                    'rp_set': (
                        'RP_PIN_%s_ZNEG' %
                        token
                    ),
                    'coupling': (
                        'COUP_PIN_%s_ZNEG_END' %
                        token
                    ),
                    'surface_local': (
                        'PIN_SUPPORT_END_LOCAL_Y_POS'
                    ),
                }
            )
            records.append(
                {
                    'token': token,
                    'pin_name': pin_name,
                    'end_label': 'ZPOS',
                    'rp_set': (
                        'RP_PIN_%s_ZPOS' %
                        token
                    ),
                    'coupling': (
                        'COUP_PIN_%s_ZPOS_END' %
                        token
                    ),
                    'surface_local': (
                        'PIN_SUPPORT_END_LOCAL_Y_NEG'
                    ),
                }
            )

    records.sort(
        key=lambda item: item['coupling']
    )
    return tuple(records)


EXPECTED_SUPPORTS = expected_support_records()


def expected_names(member_name):
    values = []

    for record in EXPECTED_SUPPORTS:
        values.append(
            record[member_name]
        )

    values.sort()
    return tuple(values)


EXPECTED_RP_SET_NAMES = expected_names(
    'rp_set'
)
EXPECTED_COUPLING_NAMES = expected_names(
    'coupling'
)


def preflight():
    set_context(
        'PREFLIGHT',
        TARGET_MODEL_NAME,
    )

    mdb_path = get_mdb_path()
    cwd = os.getcwd()

    require(
        normalize_path(mdb_path) ==
        normalize_path(EXPECTED_CAE_PATH),
        (
            'CAE_PATH_MISMATCH:ACTUAL=%s:EXPECTED=%s' % (
                mdb_path,
                EXPECTED_CAE_PATH,
            )
        ),
    )
    require(
        normalize_path(cwd) ==
        normalize_path(EXPECTED_WORKING_DIRECTORY),
        (
            'CWD_MISMATCH:ACTUAL=%s:EXPECTED=%s' % (
                cwd,
                EXPECTED_WORKING_DIRECTORY,
            )
        ),
    )
    require(
        TARGET_MODEL_NAME in native_sorted_keys(
            mdb.models
        ),
        (
            'TARGET_MODEL_NOT_PRESENT:%s' %
            TARGET_MODEL_NAME
        ),
    )
    require(
        CANONICAL_JOB_NAME not in native_sorted_keys(
            mdb.jobs
        ),
        (
            'CANONICAL_JOB_ALREADY_PRESENT:%s' %
            CANONICAL_JOB_NAME
        ),
    )

    require(
        not os.path.exists(
            CANONICAL_INPUT_PATH
        ),
        (
            'CANONICAL_INPUT_ALREADY_EXISTS:%s' %
            CANONICAL_INPUT_PATH
        ),
    )
    require(
        not os.path.exists(
            CANONICAL_SHA256_PATH
        ),
        (
            'CANONICAL_SHA256_ALREADY_EXISTS:%s' %
            CANONICAL_SHA256_PATH
        ),
    )

    for path in exact_job_side_paths():
        require(
            not os.path.exists(path),
            (
                'CANONICAL_JOB_SIDE_PATH_ALREADY_EXISTS:%s' %
                path
            ),
        )

    model = mdb.models[
        TARGET_MODEL_NAME
    ]
    assembly = model.rootAssembly

    require(
        len(model.parts) ==
        EXPECTED_PART_COUNT,
        'TARGET_PART_COUNT_MISMATCH',
    )
    require(
        len(assembly.instances) ==
        EXPECTED_INSTANCE_COUNT,
        'TARGET_INSTANCE_COUNT_MISMATCH',
    )
    require(
        len(model.constraints) ==
        EXPECTED_CONSTRAINT_COUNT,
        'TARGET_CONSTRAINT_COUNT_MISMATCH',
    )
    require(
        len(model.interactions) ==
        EXPECTED_INTERACTION_COUNT,
        'TARGET_INTERACTION_COUNT_MISMATCH',
    )
    require(
        len(model.interactionProperties) ==
        EXPECTED_INTERACTION_PROPERTY_COUNT,
        'TARGET_INTERACTION_PROPERTY_COUNT_MISMATCH',
    )
    require(
        len(assembly.referencePoints) ==
        EXPECTED_REFERENCE_POINT_COUNT,
        'TARGET_REFERENCE_POINT_COUNT_MISMATCH',
    )
    require(
        len(assembly.sets) ==
        EXPECTED_ASSEMBLY_SET_COUNT,
        'TARGET_ASSEMBLY_SET_COUNT_MISMATCH',
    )
    require(
        len(model.boundaryConditions) ==
        EXPECTED_BOUNDARY_CONDITION_COUNT,
        'TARGET_BOUNDARY_CONDITION_COUNT_MISMATCH',
    )
    require(
        len(model.steps) ==
        EXPECTED_STEP_COUNT,
        'TARGET_STEP_COUNT_MISMATCH',
    )

    assembly_set_names = native_sorted_keys(
        assembly.sets
    )
    constraint_names = native_sorted_keys(
        model.constraints
    )
    boundary_condition_names = native_sorted_keys(
        model.boundaryConditions
    )
    interaction_property_names = native_sorted_keys(
        model.interactionProperties
    )

    for rp_set_name in EXPECTED_RP_SET_NAMES:
        require(
            rp_set_name in assembly_set_names,
            (
                'EXPECTED_PIN_RP_SET_MISSING:%s' %
                rp_set_name
            ),
        )

    for coupling_name in EXPECTED_COUPLING_NAMES:
        require(
            coupling_name in constraint_names,
            (
                'EXPECTED_PIN_COUPLING_MISSING:%s' %
                coupling_name
            ),
        )

    expected_pin_bc_names = []

    for record in EXPECTED_SUPPORTS:
        expected_pin_bc_names.append(
            'BC_PIN_%s_%s_FIXED' % (
                record['token'],
                record['end_label'],
            )
        )

    expected_pin_bc_names.sort()

    actual_pin_bc_names = []

    for bc_name in boundary_condition_names:
        if bc_name.startswith('BC_PIN_'):
            actual_pin_bc_names.append(
                bc_name
            )

    actual_pin_bc_names.sort()

    require(
        tuple(actual_pin_bc_names) ==
        tuple(expected_pin_bc_names),
        'EXPECTED_PIN_FIXED_BC_NAMES_NOT_EXACT',
    )
    require(
        interaction_property_names == [
            PIN_HOLE_PROPERTY,
            SHELL_UHPC_PROPERTY,
        ],
        'INTERACTION_PROPERTY_NAMES_NOT_EXACT',
    )

    print(
        'PREFLIGHT=EXACT_CAE_PATH:YES|'
        'EXACT_CWD:YES|TARGET_PRESENT:YES|'
        'TARGET_REPOSITORY_COUNTS:PASS|'
        'CANONICAL_JOB_ABSENT:YES|'
        'CANONICAL_OUTPUT_ABSENT:YES|'
        'JOB_SIDE_FILES_ABSENT:YES'
    )

    return model


def create_and_write_canonical_input():
    global CANONICAL_JOB_CREATED
    global CANONICAL_INPUT_CREATED
    global INPUT_SHA256
    global INPUT_SIZE

    set_context(
        'WRITE_CANONICAL_INPUT',
        CANONICAL_JOB_NAME,
    )

    mdb.Job(
        name=CANONICAL_JOB_NAME,
        model=TARGET_MODEL_NAME,
        description=(
            'REV12 persistent canonical input export after '
            'REV11 source closure'
        ),
    )
    CANONICAL_JOB_CREATED = True

    mdb.jobs[
        CANONICAL_JOB_NAME
    ].writeInput(
        consistencyChecking=OFF
    )

    require(
        os.path.isfile(
            CANONICAL_INPUT_PATH
        ),
        (
            'CANONICAL_INPUT_NOT_CREATED:%s' %
            CANONICAL_INPUT_PATH
        ),
    )

    CANONICAL_INPUT_CREATED = True
    INPUT_SIZE = os.path.getsize(
        CANONICAL_INPUT_PATH
    )
    INPUT_SHA256 = sha256_file(
        CANONICAL_INPUT_PATH
    )

    require(
        INPUT_SIZE > 0,
        'CANONICAL_INPUT_SIZE_NOT_POSITIVE',
    )

    print(
        'CANONICAL_WRITEINPUT=PASS|'
        'PATH:%s|SIZE:%d|SHA256:%s' % (
            CANONICAL_INPUT_PATH,
            INPUT_SIZE,
            INPUT_SHA256,
        )
    )


def write_sha256_sidecar():
    set_context(
        'WRITE_CANONICAL_SHA256_SIDECAR',
        CANONICAL_SHA256_PATH,
    )

    handle = open(
        CANONICAL_SHA256_PATH,
        'w',
    )

    try:
        handle.write(
            '%s  %s\n' % (
                INPUT_SHA256,
                os.path.basename(
                    CANONICAL_INPUT_PATH
                ),
            )
        )
    finally:
        handle.close()

    require(
        os.path.isfile(
            CANONICAL_SHA256_PATH
        ),
        'CANONICAL_SHA256_SIDECAR_NOT_CREATED',
    )

    print(
        'CANONICAL_SHA256_SIDECAR=PASS|PATH:%s' %
        CANONICAL_SHA256_PATH
    )


def split_csv(value):
    pieces = []
    current = ''
    in_quotes = False

    for character in value:
        if character == '"':
            in_quotes = not in_quotes
            current += character
        elif character == ',' and not in_quotes:
            pieces.append(
                current.strip()
            )
            current = ''
        else:
            current += character

    pieces.append(
        current.strip()
    )
    return pieces


def parse_keyword_line(line):
    pieces = split_csv(
        line.strip()[1:]
    )
    keyword = norm_name(
        pieces[0]
    )
    params = {}
    flags = []

    for piece in pieces[1:]:
        if not piece:
            continue

        if '=' in piece:
            key, value = piece.split(
                '=',
                1,
            )
            params[
                norm_key(key)
            ] = value.strip()
        else:
            flags.append(
                norm_key(piece)
            )

    return (
        keyword,
        params,
        tuple(flags),
    )


def parse_input_blocks(path):
    handle = open(path, 'r')

    try:
        lines = handle.readlines()
    finally:
        handle.close()

    blocks = []
    current = None

    for index, raw_line in enumerate(lines):
        line_number = index + 1
        stripped = raw_line.strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        if stripped.startswith('*'):
            (
                keyword,
                params,
                flags,
            ) = parse_keyword_line(
                stripped
            )
            current = {
                'keyword': keyword,
                'params': params,
                'flags': flags,
                'data': [],
                'line_number': line_number,
                'raw': stripped,
            }
            blocks.append(current)
        else:
            require(
                current is not None,
                (
                    'DATA_BEFORE_FIRST_KEYWORD:LINE=%d' %
                    line_number
                ),
            )
            current['data'].append(
                (
                    line_number,
                    stripped,
                )
            )

    require(
        len(blocks) > 0,
        'NO_INPUT_KEYWORD_BLOCKS_PARSED',
    )

    return (
        tuple(lines),
        tuple(blocks),
    )


def blocks_by_keyword(blocks, keyword):
    output = []

    for index, block in enumerate(blocks):
        if block['keyword'] == keyword:
            output.append(
                (
                    index,
                    block,
                )
            )

    return tuple(output)


def param(block, key):
    return block['params'].get(
        norm_key(key),
        ''
    )


def name_matches_tail(actual_value, expected_value):
    actual = norm_name(actual_value)
    expected = norm_name(expected_value)

    if actual == expected:
        return True

    separators = (
        '.',
        ':',
        '/',
        '\\',
    )

    for separator in separators:
        if actual.endswith(
                separator + expected):
            return True

    return actual.endswith(
        expected
    )


def integer_value(value):
    try:
        return int(
            float(
                value.strip()
            )
        )
    except Exception:
        return None


def float_value(value):
    try:
        return float(
            value.strip()
        )
    except Exception:
        return None


def audit_interaction_properties(blocks):
    set_context(
        'AUDIT_INTERACTION_PROPERTIES',
        'SURFACE_INTERACTION',
    )

    property_blocks = blocks_by_keyword(
        blocks,
        'SURFACE INTERACTION',
    )
    require(
        len(property_blocks) == 2,
        (
            'SURFACE_INTERACTION_BLOCK_COUNT_'
            'MISMATCH:EXPECTED=2:ACTUAL=%d' %
            len(property_blocks)
        ),
    )

    property_index_by_name = {}

    for index, block in property_blocks:
        property_name = norm_name(
            param(
                block,
                'NAME',
            )
        )
        require(
            property_name not in property_index_by_name,
            (
                'DUPLICATE_SURFACE_INTERACTION_NAME:%s' %
                property_name
            ),
        )
        property_index_by_name[
            property_name
        ] = index

    require(
        set(property_index_by_name.keys()) ==
        set((
            SHELL_UHPC_PROPERTY,
            PIN_HOLE_PROPERTY,
        )),
        'SURFACE_INTERACTION_NAMES_NOT_EXACT',
    )

    ordered_property_indices = list(
        property_index_by_name.items()
    )
    ordered_property_indices.sort(
        key=lambda item: item[1]
    )

    property_children = {}

    for position, item in enumerate(
            ordered_property_indices):
        property_name = item[0]
        start_index = item[1] + 1

        if (
                position + 1 <
                len(ordered_property_indices)):
            next_property_index = (
                ordered_property_indices[
                    position + 1
                ][1]
            )
        else:
            next_property_index = len(
                blocks
            )

        children = []

        for child_index in range(
                start_index,
                next_property_index):
            child = blocks[
                child_index
            ]

            if child['keyword'] in (
                    'CONTACT PAIR',
                    'STEP',
                    'END STEP',
                    'BOUNDARY',
                    'COUPLING',
                    'NSET',
                    'ELSET',
                    'SURFACE',
                    'PART',
                    'END PART',
                    'ASSEMBLY',
                    'END ASSEMBLY'):
                break

            children.append(
                child
            )

        property_children[
            property_name
        ] = tuple(children)

    shell_children = property_children[
        SHELL_UHPC_PROPERTY
    ]
    pin_children = property_children[
        PIN_HOLE_PROPERTY
    ]

    shell_keywords = [
        child['keyword']
        for child in shell_children
    ]
    pin_keywords = [
        child['keyword']
        for child in pin_children
    ]

    require(
        'SURFACE BEHAVIOR' in shell_keywords,
        'SHELL_UHPC_HARD_NORMAL_BLOCK_MISSING',
    )
    require(
        'FRICTION' in shell_keywords,
        'SHELL_UHPC_FRICTION_BLOCK_MISSING',
    )
    require(
        'SURFACE BEHAVIOR' in pin_keywords,
        'PIN_HOLE_HARD_NORMAL_BLOCK_MISSING',
    )
    require(
        'FRICTION' not in pin_keywords,
        'PIN_HOLE_FRICTION_BLOCK_MUST_BE_ABSENT',
    )

    shell_friction_values = []

    for child in shell_children:
        if child['keyword'] != 'FRICTION':
            continue

        for line_number, data_line in child['data']:
            pieces = split_csv(
                data_line
            )

            if pieces:
                value = float_value(
                    pieces[0]
                )

                if value is not None:
                    shell_friction_values.append(
                        value
                    )

    require(
        len(shell_friction_values) >= 1,
        'SHELL_UHPC_FRICTION_VALUE_MISSING',
    )
    require(
        abs(shell_friction_values[0] - 0.4) <=
        1.0e-12,
        (
            'SHELL_UHPC_FRICTION_VALUE_MISMATCH:'
            'ACTUAL=%s' %
            text(shell_friction_values[0])
        ),
    )

    for property_name in (
            SHELL_UHPC_PROPERTY,
            PIN_HOLE_PROPERTY):
        children = property_children[
            property_name
        ]
        hard_found = False

        for child in children:
            if child['keyword'] != (
                    'SURFACE BEHAVIOR'):
                continue

            raw_upper = norm_name(
                child['raw']
            )

            if 'HARD' in raw_upper:
                hard_found = True

        require(
            hard_found,
            (
                'HARD_PRESSURE_OVERCLOSURE_NOT_'
                'EXPLICIT:%s' %
                property_name
            ),
        )

    print(
        'INTERACTION_PROPERTY_SOURCE_AUDIT='
        'PROPERTY_COUNT:2|'
        'SHELL_UHPC:HARD_PLUS_FRICTION_0.4|'
        'PIN_HOLE:HARD_PLUS_NO_FRICTION_BLOCK|'
        'PASS:YES'
    )


def audit_contact_pairs(blocks):
    set_context(
        'AUDIT_CONTACT_PAIRS',
        'CONTACT_PAIR',
    )

    contact_pair_blocks = blocks_by_keyword(
        blocks,
        'CONTACT PAIR',
    )
    require(
        len(contact_pair_blocks) == 16,
        (
            'CONTACT_PAIR_BLOCK_COUNT_MISMATCH:'
            'EXPECTED=16:ACTUAL=%d' %
            len(contact_pair_blocks)
        ),
    )

    property_counts = {
        SHELL_UHPC_PROPERTY: 0,
        PIN_HOLE_PROPERTY: 0,
    }

    for index, block in contact_pair_blocks:
        property_name = norm_name(
            param(
                block,
                'INTERACTION',
            )
        )
        require(
            property_name in property_counts,
            (
                'UNEXPECTED_CONTACT_PAIR_PROPERTY:%s:'
                'LINE=%d' % (
                    property_name,
                    block['line_number'],
                )
            ),
        )
        require(
            norm_key('SMALL SLIDING') not in
            block['flags'],
            (
                'CONTACT_PAIR_SMALL_SLIDING_NOT_ALLOWED:'
                'LINE=%d' %
                block['line_number']
            ),
        )
        require(
            norm_key(
                param(
                    block,
                    'MECHANICAL CONSTRAINT',
                )
            ) == norm_key('KINEMATIC'),
            (
                'CONTACT_PAIR_MECHANICAL_CONSTRAINT_'
                'NOT_KINEMATIC:LINE=%d:ACTUAL=%s' % (
                    block['line_number'],
                    param(
                        block,
                        'MECHANICAL CONSTRAINT',
                    ),
                )
            ),
        )
        require(
            len(block['data']) >= 1,
            (
                'CONTACT_PAIR_SURFACE_DATA_MISSING:'
                'LINE=%d' %
                block['line_number']
            ),
        )

        first_data_line = block['data'][0][1]
        surfaces = split_csv(
            first_data_line
        )
        surfaces = [
            item for item in surfaces
            if item
        ]
        require(
            len(surfaces) >= 2,
            (
                'CONTACT_PAIR_TWO_SURFACES_NOT_FOUND:'
                'LINE=%d:DATA=%s' % (
                    block['line_number'],
                    first_data_line,
                )
            ),
        )

        property_counts[
            property_name
        ] += 1

    require(
        property_counts[
            SHELL_UHPC_PROPERTY
        ] == 4,
        (
            'SHELL_UHPC_CONTACT_PAIR_LINK_COUNT_'
            'MISMATCH:EXPECTED=4:ACTUAL=%d' %
            property_counts[
                SHELL_UHPC_PROPERTY
            ]
        ),
    )
    require(
        property_counts[
            PIN_HOLE_PROPERTY
        ] == 12,
        (
            'PIN_HOLE_CONTACT_PAIR_LINK_COUNT_'
            'MISMATCH:EXPECTED=12:ACTUAL=%d' %
            property_counts[
                PIN_HOLE_PROPERTY
            ]
        ),
    )

    print(
        'CONTACT_PAIR_PROPERTY_LINK_SOURCE_AUDIT='
        'TOTAL:16|SHELL_UHPC_PROPERTY_LINKS:4|'
        'PIN_HOLE_FRICTIONLESS_PROPERTY_LINKS:12|'
        'FINITE_SLIDING:16|'
        'MECHANICAL_CONSTRAINT_KINEMATIC:16|PASS:YES'
    )


def kinematic_dofs(block):
    dofs = set()

    # Abaqus *KINEMATIC keyword contract:
    # a blank first data field constrains all degrees of freedom.
    # Abaqus/CAE writeInput may serialize this as an empty data
    # record. The generic parser removes blank physical lines, so
    # block['data'] becomes empty. In this specific keyword context,
    # an empty parsed data sequence therefore represents DOF 1-6.
    if len(block['data']) == 0:
        return set((
            1,
            2,
            3,
            4,
            5,
            6,
        ))

    for line_number, data_line in block['data']:
        pieces = split_csv(
            data_line
        )
        numeric = []

        for piece in pieces:
            value = integer_value(
                piece
            )

            if value is not None:
                numeric.append(
                    value
                )

        if len(numeric) == 0:
            dofs.update((
                1,
                2,
                3,
                4,
                5,
                6,
            ))
        elif len(numeric) == 1:
            dofs.add(
                numeric[0]
            )
        else:
            start_dof = numeric[0]
            end_dof = numeric[1]

            if end_dof < start_dof:
                start_dof, end_dof = (
                    end_dof,
                    start_dof,
                )

            for dof in range(
                    start_dof,
                    end_dof + 1):
                dofs.add(
                    dof
                )

    return dofs


def audit_pin_couplings(blocks):
    set_context(
        'AUDIT_PIN_COUPLINGS',
        'COUPLING_KINEMATIC',
    )

    coupling_blocks = blocks_by_keyword(
        blocks,
        'COUPLING',
    )

    pin_couplings = {}

    for index, block in coupling_blocks:
        constraint_name = norm_name(
            param(
                block,
                'CONSTRAINT NAME',
            )
        )

        if not constraint_name.startswith(
                'COUP_PIN_'):
            continue

        require(
            constraint_name not in pin_couplings,
            (
                'DUPLICATE_PIN_COUPLING_BLOCK:%s' %
                constraint_name
            ),
        )
        pin_couplings[
            constraint_name
        ] = (
            index,
            block,
        )

    require(
        tuple(sorted(pin_couplings.keys())) ==
        tuple(sorted(
            norm_name(name)
            for name in EXPECTED_COUPLING_NAMES
        )),
        'PIN_COUPLING_SOURCE_NAMES_NOT_EXACT',
    )

    for record in EXPECTED_SUPPORTS:
        coupling_name = norm_name(
            record['coupling']
        )
        index, block = pin_couplings[
            coupling_name
        ]

        ref_node = param(
            block,
            'REF NODE',
        )
        surface = param(
            block,
            'SURFACE',
        )

        require(
            name_matches_tail(
                ref_node,
                record['rp_set'],
            ),
            (
                'PIN_COUPLING_REF_NODE_MISMATCH:%s:'
                'ACTUAL=%s:EXPECTED_TAIL=%s' % (
                    coupling_name,
                    ref_node,
                    record['rp_set'],
                )
            ),
        )

        surface_upper = norm_name(
            surface
        )
        require(
            norm_name(
                record['pin_name']
            ) in surface_upper,
            (
                'PIN_COUPLING_SURFACE_INSTANCE_'
                'MISMATCH:%s:ACTUAL=%s' % (
                    coupling_name,
                    surface,
                )
            ),
        )
        require(
            norm_name(
                record['surface_local']
            ) in surface_upper,
            (
                'PIN_COUPLING_SURFACE_LOCAL_NAME_'
                'MISMATCH:%s:ACTUAL=%s' % (
                    coupling_name,
                    surface,
                )
            ),
        )
        require(
            index + 1 < len(blocks),
            (
                'PIN_COUPLING_MISSING_FOLLOWING_'
                'KINEMATIC:%s' %
                coupling_name
            ),
        )

        kinematic_block = blocks[
            index + 1
        ]
        require(
            kinematic_block['keyword'] ==
            'KINEMATIC',
            (
                'PIN_COUPLING_NEXT_BLOCK_NOT_'
                'KINEMATIC:%s:ACTUAL=%s' % (
                    coupling_name,
                    kinematic_block['keyword'],
                )
            ),
        )

        dofs = kinematic_dofs(
            kinematic_block
        )
        require(
            dofs == set((
                1,
                2,
                3,
                4,
                5,
                6,
            )),
            (
                'PIN_KINEMATIC_DOF_COVERAGE_'
                'MISMATCH:%s:ACTUAL=%s' % (
                    coupling_name,
                    text(sorted(dofs)),
                )
            ),
        )

    print(
        'PIN_END_FACE_COUPLING_SOURCE_AUDIT='
        'COUPLING_COUNT:24|REF_NODE_LINKS:24|'
        'INSTANCE_END_SURFACE_LINKS:24|'
        'KINEMATIC_DOF_1_TO_6:24|'
        'BLANK_FIRST_FIELD_DEFAULT_ALL_DOF:ACCEPTED|'
        'PASS:YES'
    )


def nset_node_count(block):
    values = []

    for line_number, data_line in block['data']:
        pieces = split_csv(
            data_line
        )

        for piece in pieces:
            value = integer_value(
                piece
            )

            if value is not None:
                values.append(
                    value
                )

    if norm_key('GENERATE') in block['flags']:
        require(
            len(values) >= 2,
            (
                'GENERATE_NSET_DATA_INSUFFICIENT:'
                'LINE=%d' %
                block['line_number']
            ),
        )
        start_value = values[0]
        end_value = values[1]

        if len(values) >= 3:
            increment = values[2]
        else:
            increment = 1

        require(
            increment > 0,
            'GENERATE_NSET_INCREMENT_NOT_POSITIVE',
        )
        require(
            end_value >= start_value,
            'GENERATE_NSET_END_BEFORE_START',
        )

        return (
            (
                end_value -
                start_value
            ) // increment
        ) + 1

    return len(values)


def audit_pin_rp_nsets(blocks):
    set_context(
        'AUDIT_PIN_RP_NSETS',
        'NSET',
    )

    nset_blocks = blocks_by_keyword(
        blocks,
        'NSET',
    )
    matched = {}

    for index, block in nset_blocks:
        nset_name = param(
            block,
            'NSET',
        )

        for expected_name in EXPECTED_RP_SET_NAMES:
            if not name_matches_tail(
                    nset_name,
                    expected_name):
                continue

            require(
                expected_name not in matched,
                (
                    'DUPLICATE_PIN_RP_NSET_SOURCE:%s' %
                    expected_name
                ),
            )
            matched[
                expected_name
            ] = block

    require(
        tuple(sorted(matched.keys())) ==
        tuple(sorted(EXPECTED_RP_SET_NAMES)),
        'PIN_RP_NSET_SOURCE_NAMES_NOT_EXACT',
    )

    for expected_name in EXPECTED_RP_SET_NAMES:
        count = nset_node_count(
            matched[
                expected_name
            ]
        )
        require(
            count == 1,
            (
                'PIN_RP_NSET_NODE_COUNT_'
                'MISMATCH:%s:EXPECTED=1:ACTUAL=%d' % (
                    expected_name,
                    count,
                )
            ),
        )

    print(
        'PIN_RP_NSET_SOURCE_AUDIT='
        'NSET_COUNT:24|ONE_REFERENCE_NODE_PER_SET:24|'
        'PASS:YES'
    )


def boundary_row_dofs(pieces):
    require(
        len(pieces) >= 2,
        'BOUNDARY_ROW_TOO_SHORT',
    )

    start_dof = integer_value(
        pieces[1]
    )
    require(
        start_dof is not None,
        'BOUNDARY_ROW_START_DOF_NOT_INTEGER',
    )

    if len(pieces) >= 3 and pieces[2]:
        end_dof = integer_value(
            pieces[2]
        )
    else:
        end_dof = start_dof

    require(
        end_dof is not None,
        'BOUNDARY_ROW_END_DOF_NOT_INTEGER',
    )

    if len(pieces) >= 4 and pieces[3]:
        magnitude = float_value(
            pieces[3]
        )
    else:
        magnitude = 0.0

    require(
        magnitude is not None,
        'BOUNDARY_ROW_MAGNITUDE_NOT_NUMERIC',
    )

    if end_dof < start_dof:
        start_dof, end_dof = (
            end_dof,
            start_dof,
        )

    return (
        set(range(
            start_dof,
            end_dof + 1,
        )),
        magnitude,
    )


def audit_pin_fixed_boundaries(blocks):
    set_context(
        'AUDIT_PIN_FIXED_BOUNDARIES',
        'BOUNDARY',
    )

    boundary_blocks = blocks_by_keyword(
        blocks,
        'BOUNDARY',
    )
    coverage = {}

    for expected_name in EXPECTED_RP_SET_NAMES:
        coverage[
            expected_name
        ] = set()

    for index, block in boundary_blocks:
        for line_number, data_line in block['data']:
            pieces = split_csv(
                data_line
            )

            if not pieces:
                continue

            region_name = pieces[0]

            matched_name = None

            for expected_name in EXPECTED_RP_SET_NAMES:
                if name_matches_tail(
                        region_name,
                        expected_name):
                    matched_name = expected_name
                    break

            if matched_name is None:
                continue

            dofs, magnitude = boundary_row_dofs(
                pieces
            )
            require(
                abs(magnitude) <= 1.0e-14,
                (
                    'PIN_RP_BOUNDARY_NONZERO_MAGNITUDE:'
                    '%s:LINE=%d:VALUE=%s' % (
                        matched_name,
                        line_number,
                        text(magnitude),
                    )
                ),
            )

            coverage[
                matched_name
            ].update(
                dofs
            )

    expected_dofs = set((
        1,
        2,
        3,
        4,
        5,
        6,
    ))

    for expected_name in EXPECTED_RP_SET_NAMES:
        require(
            coverage[
                expected_name
            ] == expected_dofs,
            (
                'PIN_RP_FIXED_DOF_SOURCE_'
                'MISMATCH:%s:ACTUAL=%s' % (
                    expected_name,
                    text(sorted(
                        coverage[
                            expected_name
                        ]
                    )),
                )
            ),
        )

    print(
        'PIN_RP_FIXED_BOUNDARY_SOURCE_AUDIT='
        'RP_SET_COUNT:24|ZERO_BOUNDARY_DOF_1_TO_6:24|'
        'PASS:YES'
    )


def audit_step_and_load_source(blocks):
    set_context(
        'AUDIT_STEP_AND_LOAD_SOURCE',
        'STEP',
    )

    require(
        len(blocks_by_keyword(
            blocks,
            'STEP',
        )) == 1,
        'STEP_BLOCK_COUNT_NOT_1',
    )
    require(
        len(blocks_by_keyword(
            blocks,
            'DYNAMIC',
        )) == 1,
        'DYNAMIC_BLOCK_COUNT_NOT_1',
    )
    require(
        len(blocks_by_keyword(
            blocks,
            'CLOAD',
        )) == 0,
        'UNEXPECTED_CLOAD_BLOCK_PRESENT',
    )
    require(
        len(blocks_by_keyword(
            blocks,
            'DLOAD',
        )) == 0,
        'UNEXPECTED_DLOAD_BLOCK_PRESENT',
    )
    require(
        len(blocks_by_keyword(
            blocks,
            'DSLOAD',
        )) == 0,
        'UNEXPECTED_DSLOAD_BLOCK_PRESENT',
    )

    print(
        'STEP_LOAD_SOURCE_AUDIT='
        'STEP_COUNT:1|DYNAMIC_EXPLICIT_BLOCK_COUNT:1|'
        'CLOAD:0|DLOAD:0|DSLOAD:0|PASS:YES'
    )


def audit_input_source():
    set_context(
        'PARSE_AND_AUDIT_INPUT',
        CANONICAL_INPUT_PATH,
    )

    lines, blocks = parse_input_blocks(
        CANONICAL_INPUT_PATH
    )

    keyword_counts = {}

    for block in blocks:
        keyword = block['keyword']
        keyword_counts[
            keyword
        ] = (
            keyword_counts.get(
                keyword,
                0,
            ) + 1
        )

    print(
        'INPUT_PARSE_SUMMARY=LINES:%d|BLOCKS:%d|'
        'SURFACE_INTERACTION:%d|CONTACT_PAIR:%d|'
        'COUPLING:%d|KINEMATIC:%d|NSET:%d|BOUNDARY:%d' % (
            len(lines),
            len(blocks),
            keyword_counts.get(
                'SURFACE INTERACTION',
                0,
            ),
            keyword_counts.get(
                'CONTACT PAIR',
                0,
            ),
            keyword_counts.get(
                'COUPLING',
                0,
            ),
            keyword_counts.get(
                'KINEMATIC',
                0,
            ),
            keyword_counts.get(
                'NSET',
                0,
            ),
            keyword_counts.get(
                'BOUNDARY',
                0,
            ),
        )
    )

    audit_interaction_properties(
        blocks
    )
    audit_contact_pairs(
        blocks
    )
    audit_pin_couplings(
        blocks
    )
    audit_pin_rp_nsets(
        blocks
    )
    audit_pin_fixed_boundaries(
        blocks
    )
    audit_step_and_load_source(
        blocks
    )


def cleanup(audit_pass):
    cleanup_errors = []

    set_context(
        'CLEANUP',
        CANONICAL_JOB_NAME,
    )

    if CANONICAL_JOB_NAME in native_sorted_keys(
            mdb.jobs):
        try:
            del mdb.jobs[
                CANONICAL_JOB_NAME
            ]
        except Exception as exception:
            cleanup_errors.append(
                (
                    'CANONICAL_JOB_DELETE',
                    type(exception).__name__,
                    text(exception),
                )
            )

    for path in exact_job_side_paths():
        if not os.path.exists(path):
            continue

        try:
            os.remove(path)
        except Exception as exception:
            cleanup_errors.append(
                (
                    'JOB_SIDE_FILE_DELETE:%s' %
                    path,
                    type(exception).__name__,
                    text(exception),
                )
            )

    if not audit_pass:
        for path in (
                CANONICAL_INPUT_PATH,
                CANONICAL_SHA256_PATH):
            if not os.path.exists(path):
                continue

            try:
                os.remove(path)
            except Exception as exception:
                cleanup_errors.append(
                    (
                        'FAILED_CANONICAL_OUTPUT_DELETE:%s' %
                        path,
                        type(exception).__name__,
                        text(exception),
                    )
                )

    canonical_job_absent = (
        CANONICAL_JOB_NAME not in
        native_sorted_keys(
            mdb.jobs
        )
    )
    job_side_files_absent = True

    for path in exact_job_side_paths():
        if os.path.exists(path):
            job_side_files_absent = False

    if audit_pass:
        canonical_input_state_ok = (
            os.path.isfile(
                CANONICAL_INPUT_PATH
            ) and
            os.path.isfile(
                CANONICAL_SHA256_PATH
            )
        )
    else:
        canonical_input_state_ok = (
            not os.path.exists(
                CANONICAL_INPUT_PATH
            ) and
            not os.path.exists(
                CANONICAL_SHA256_PATH
            )
        )

    if cleanup_errors:
        for item in cleanup_errors:
            print(
                'CLEANUP_ERROR=OBJECT:%s|'
                'EXCEPTION_TYPE:%s|MESSAGE:%s' % (
                    item[0],
                    item[1],
                    item[2],
                )
            )

    print(
        'CLEANUP_STATUS=CANONICAL_JOB_ABSENT:%s|'
        'JOB_SIDE_FILES_ABSENT:%s|'
        'CANONICAL_OUTPUT_STATE_OK:%s|ERROR_COUNT:%d' % (
            'YES' if canonical_job_absent else 'NO',
            'YES' if job_side_files_absent else 'NO',
            'YES' if canonical_input_state_ok else 'NO',
            len(cleanup_errors),
        )
    )

    return (
        len(cleanup_errors) == 0 and
        canonical_job_absent and
        job_side_files_absent and
        canonical_input_state_ok
    )

def print_header():
    print(
        'UCFT_T120_PIN_END_FIXED_CONTROLLED_'
        'CANONICAL_INPUT_EXPORT_BEGIN'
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
        'TARGET_MODEL_NAME=%s' %
        TARGET_MODEL_NAME
    )
    print(
        'WRITEINPUT_AUTHORIZED=YES'
    )
    print(
        'WRITEINPUT_SCOPE=ONE_NONOVERWRITING_CANONICAL_MODELJOB_FOR_TARGET_ONLY'
    )
    print(
        'CANONICAL_INPUT_RETENTION=YES_AFTER_FULL_SOURCE_AUDIT_PASS'
    )
    print(
        'CANONICAL_JOB_OBJECT_RETENTION=NO'
    )
    print(
        'JOB_SUBMIT_AUTHORIZED=NO'
    )
    print(
        'DATA_CHECK_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )
    print(
        'MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'KEYWORDBLOCK_EDIT_AUTHORIZED=NO'
    )
    print(
        'SOURCE_MODELS_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'AUDIT_SCOPE=SURFACE_INTERACTION;CONTACT_PAIR;'
        'COUPLING;KINEMATIC;PIN_RP_NSET;BOUNDARY;STEP_LOAD'
    )
    print(
        'REV11_SOURCE_CLOSURE_RESULT=PASS'
    )
    print(
        'REV12_EXPORT_POLICY=RETAIN_CANONICAL_INP_AND_SHA256_'
        'SIDECAR_ONLY_AFTER_REPEAT_SOURCE_AUDIT_PASS'
    )
    print(
        'REV12_MODEL_CHANGE=NO'
    )
    print(
        'FAILURE_POLICY=DELETE_FAILED_CANONICAL_OUTPUT_AND_JOB_SIDE_FILES'
    )


def main():
    print_header()

    model = None
    fingerprint_before = None
    audit_pass = False
    cleanup_pass = False

    try:
        model = preflight()
        fingerprint_before = repository_fingerprint(
            model
        )

        create_and_write_canonical_input()
        audit_input_source()

        fingerprint_after_audit = repository_fingerprint(
            model
        )
        require(
            fingerprint_after_audit ==
            fingerprint_before,
            'TARGET_MODEL_REPOSITORY_CHANGED_AFTER_WRITEINPUT',
        )

        write_sha256_sidecar()
        audit_pass = True

    except Exception as exception:
        print(
            'FAILED_STAGE=%s' %
            CURRENT_STAGE
        )
        print(
            'FAILED_OBJECT=%s' %
            CURRENT_OBJECT
        )
        print(
            'EXCEPTION_TYPE=%s' %
            type(exception).__name__
        )
        print(
            'EXCEPTION_MESSAGE=%s' %
            text(exception)
        )
        traceback.print_exc()

    finally:
        cleanup_pass = cleanup(
            audit_pass
        )

    if model is not None and fingerprint_before is not None:
        fingerprint_after_cleanup = repository_fingerprint(
            model
        )
        target_unchanged = (
            fingerprint_after_cleanup ==
            fingerprint_before
        )
    else:
        target_unchanged = False

    canonical_file_exists = os.path.isfile(
        CANONICAL_INPUT_PATH
    )
    sha256_sidecar_exists = os.path.isfile(
        CANONICAL_SHA256_PATH
    )

    if canonical_file_exists:
        retained_sha256 = sha256_file(
            CANONICAL_INPUT_PATH
        )
    else:
        retained_sha256 = 'UNAVAILABLE'

    print(
        'TARGET_MODEL_UNCHANGED=%s' %
        (
            'YES' if target_unchanged
            else 'NO'
        )
    )
    print(
        'CANONICAL_INPUT_PATH=%s' %
        CANONICAL_INPUT_PATH
    )
    print(
        'CANONICAL_INPUT_SHA256=%s' %
        INPUT_SHA256
    )
    print(
        'CANONICAL_INPUT_RETAINED_SHA256=%s' %
        retained_sha256
    )
    print(
        'CANONICAL_INPUT_SIZE=%d' %
        INPUT_SIZE
    )

    if (
            audit_pass and
            cleanup_pass and
            target_unchanged and
            canonical_file_exists and
            sha256_sidecar_exists and
            retained_sha256 == INPUT_SHA256):
        print(
            'REV9_CANONICAL_INPUT_EXPORT=PASS'
        )
        print(
            'CONTACT_PROPERTY_LINK_RUNTIME_SOURCE_VALIDATION=PASS'
        )
        print(
            'PIN_END_FACE_COUPLING_RUNTIME_SOURCE_VALIDATION=PASS'
        )
        print(
            'PIN_RP_FIXED_BOUNDARY_RUNTIME_SOURCE_VALIDATION=PASS'
        )
        print(
            'PERSISTENT_CANONICAL_INPUT_EXPORTED=YES'
        )
        print(
            'CANONICAL_SHA256_SIDECAR_CREATED=YES'
        )
        print(
            'CANONICAL_JOB_DELETED=YES'
        )
        print(
            'JOB_SIDE_FILES_DELETED=YES'
        )
        print(
            'DATA_CHECK_PERFORMED=NO'
        )
        print(
            'FORMAL_SOLVE_PERFORMED=NO'
        )
        print(
            'NEXT_STEP=REVIEW_REV12_LOG_THEN_RUN_'
            'CANONICAL_INPUT_DATA_CHECK_PREFLIGHT'
        )
        print(
            'SCRIPT_END=NORMAL'
        )
        return

    print(
        'REV9_CANONICAL_INPUT_EXPORT=FAILED_SAFE'
    )
    print(
        'FAILED_CANONICAL_INPUT_REMOVED=%s' %
        (
            'YES'
            if not canonical_file_exists
            else 'NO'
        )
    )
    print(
        'FAILED_SHA256_SIDECAR_REMOVED=%s' %
        (
            'YES'
            if not sha256_sidecar_exists
            else 'NO'
        )
    )
    print(
        'DATA_CHECK_PERFORMED=NO'
    )
    print(
        'FORMAL_SOLVE_PERFORMED=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )

main()

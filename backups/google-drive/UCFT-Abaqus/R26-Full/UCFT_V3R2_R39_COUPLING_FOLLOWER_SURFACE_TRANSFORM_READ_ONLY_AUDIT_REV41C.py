# -*- coding: ascii -*-
from __future__ import print_function

from odbAccess import openOdb
import hashlib
import os
import time
import traceback


SCRIPT_NAME = (
    'UCFT_V3R2_R39_COUPLING_FOLLOWER_SURFACE_'
    'TRANSFORM_READ_ONLY_AUDIT_REV41C.py'
)
SCRIPT_REVISION = 413
SCRIPT_BUILD_MARKER = (
    'UCFT_R39_AMPLITUDE_AND_BOUNDARY_CONFIRMED_'
    'COUPLING_FOLLOWER_KINEMATIC_DOF_'
    'GS_MIDLINE_SURFACE_MEMBERSHIP_TRANSFORM_'
    'COMPETING_CONSTRAINT_READ_ONLY'
)

WORKING_DIRECTORY = r'C:\03SCI\abaqus-UCFT test'
JOB_NAME = 'UCFT_V3R2_R39_SERIAL'

ODB_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.odb',
)
CANONICAL_INPUT_PATH = os.path.join(
    WORKING_DIRECTORY,
    'UCFT_V3R2_R36R4_EXPORT.inp',
)

EXPECTED_ODB_SIZE = 2652518228
EXPECTED_CANONICAL_SIZE = 1764825
EXPECTED_CANONICAL_LINES = 37167
EXPECTED_CANONICAL_SHA256 = (
    '53d235270f3551fb92af035289fce5655'
    '5c1be84f90fd40bbb26d69dfbbdf230'
)
EXPECTED_STEP_NAME = 'Step-1'
EXPECTED_FRAME_COUNT = 201
EXPECTED_FINAL_TIME = 5.0

LOAD_COUPLING_NAME = 'COUP_RP_LOAD_TO_GS_MIDLINE'
FIX_COUPLING_NAME = 'COUP_RP_FIX_TO_GS_MIDLINE'
LOAD_RP_SET = 'RP_LOAD_GS'
FIX_RP_SET = 'RP_FIX_GS'
LOAD_INSTANCE = 'GS_LOAD-1'
FIX_INSTANCE = 'GS_FIX-1'
MIDLINE_SURFACE = 'GS_MIDLINE'

TARGET_TOKENS = (
    LOAD_COUPLING_NAME,
    FIX_COUPLING_NAME,
    LOAD_RP_SET,
    FIX_RP_SET,
    'GS_LOAD-1.GS_MIDLINE',
    'GS_FIX-1.GS_MIDLINE',
    'AMP_LOAD_U3',
)

RUN_TIME = time.time()
RUN_STAMP = time.strftime(
    '%Y%m%d_%H%M%S',
    time.localtime(
        RUN_TIME
    ),
)
RUN_MICROSECONDS = int(
    (
        RUN_TIME -
        int(
            RUN_TIME
        )
    ) *
    1000000.0
)
RUN_TOKEN = '%s_%06d_PID%d' % (
    RUN_STAMP,
    RUN_MICROSECONDS,
    os.getpid(),
)
RUN_DIRECTORY = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME +
    '_REV41C_RUN_' +
    RUN_TOKEN,
)

FULL_NEIGHBORHOODS_TXT = os.path.join(
    RUN_DIRECTORY,
    'canonical_full_keyword_neighborhoods.txt',
)
COUPLING_CHAIN_TXT = os.path.join(
    RUN_DIRECTORY,
    'coupling_follower_chain.txt',
)
SURFACE_AUDIT_TXT = os.path.join(
    RUN_DIRECTORY,
    'odb_gs_midline_surface_membership.txt',
)
SUMMARY_TXT = os.path.join(
    RUN_DIRECTORY,
    'summary.txt',
)
EVIDENCE_MANIFEST = os.path.join(
    RUN_DIRECTORY,
    'audit.evidence.sha256.txt',
)
INCOMPLETE_MARKER = os.path.join(
    RUN_DIRECTORY,
    'RUN_INCOMPLETE.txt',
)
COMPLETE_MARKER = os.path.join(
    RUN_DIRECTORY,
    'RUN_COMPLETE.txt',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'
ODB_OBJECT = None


class AuditError(Exception):
    pass


def text(value):
    try:
        return str(value)
    except Exception:
        try:
            return repr(value)
        except Exception:
            return '<UNPRINTABLE>'


def fail(message):
    raise AuditError(
        message
    )


def require(condition, message):
    if not condition:
        fail(
            message
        )


def set_context(stage, object_name):
    global CURRENT_STAGE
    global CURRENT_OBJECT

    CURRENT_STAGE = stage
    CURRENT_OBJECT = object_name


def read_lines(path):
    handle = open(
        path,
        'r',
    )

    try:
        return handle.readlines()
    finally:
        handle.close()


def sha256_file(path):
    digest = hashlib.sha256()
    handle = open(
        path,
        'rb',
    )

    try:
        while True:
            block = handle.read(
                1024 * 1024
            )

            if not block:
                break

            digest.update(
                block
            )
    finally:
        handle.close()

    return digest.hexdigest()


def sorted_keys(repository):
    keys = list(
        repository.keys()
    )
    keys.sort()

    return tuple(
        keys
    )


def create_run_directory():
    set_context(
        'CREATE_RUN_DIRECTORY',
        RUN_DIRECTORY,
    )

    require(
        not os.path.exists(
            RUN_DIRECTORY
        ),
        (
            'RUN_DIRECTORY_ALREADY_EXISTS:%s' %
            RUN_DIRECTORY
        ),
    )

    os.makedirs(
        RUN_DIRECTORY
    )

    handle = open(
        INCOMPLETE_MARKER,
        'w',
    )

    try:
        handle.write(
            'STATUS=INCOMPLETE\n'
        )
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'RUN_TOKEN=%s\n' %
            RUN_TOKEN
        )
        handle.write(
            'RUN_DIRECTORY=%s\n' %
            RUN_DIRECTORY
        )
    finally:
        handle.close()

    print(
        'RUN_DIRECTORY_CREATE='
        'PATH:%s|INCOMPLETE_MARKER:YES|PASS:YES' %
        RUN_DIRECTORY
    )


def preflight():
    set_context(
        'PREFLIGHT',
        CANONICAL_INPUT_PATH,
    )

    require(
        os.path.isfile(
            CANONICAL_INPUT_PATH
        ),
        (
            'CANONICAL_NOT_FOUND:%s' %
            CANONICAL_INPUT_PATH
        ),
    )
    require(
        os.path.getsize(
            CANONICAL_INPUT_PATH
        ) ==
        EXPECTED_CANONICAL_SIZE,
        (
            'CANONICAL_SIZE_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_CANONICAL_SIZE,
                os.path.getsize(
                    CANONICAL_INPUT_PATH
                ),
            )
        ),
    )

    lines = read_lines(
        CANONICAL_INPUT_PATH
    )

    require(
        len(
            lines
        ) ==
        EXPECTED_CANONICAL_LINES,
        (
            'CANONICAL_LINE_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_CANONICAL_LINES,
                len(
                    lines
                ),
            )
        ),
    )

    actual_sha = sha256_file(
        CANONICAL_INPUT_PATH
    )

    require(
        actual_sha.lower() ==
        EXPECTED_CANONICAL_SHA256.lower(),
        (
            'CANONICAL_SHA256_MISMATCH:'
            'EXPECTED=%s|ACTUAL=%s' % (
                EXPECTED_CANONICAL_SHA256,
                actual_sha,
            )
        ),
    )

    require(
        os.path.isfile(
            ODB_PATH
        ),
        (
            'ODB_NOT_FOUND:%s' %
            ODB_PATH
        ),
    )
    require(
        os.path.getsize(
            ODB_PATH
        ) ==
        EXPECTED_ODB_SIZE,
        (
            'ODB_SIZE_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_ODB_SIZE,
                os.path.getsize(
                    ODB_PATH
                ),
            )
        ),
    )

    create_run_directory()

    print(
        'REV41C_PREFLIGHT='
        'CANONICAL_SIZE:%d|CANONICAL_LINES:%d|'
        'CANONICAL_SHA256:MATCH|ODB_SIZE:%d|PASS:YES' % (
            EXPECTED_CANONICAL_SIZE,
            EXPECTED_CANONICAL_LINES,
            EXPECTED_ODB_SIZE,
        )
    )

    return lines


def strip_line(raw_line):
    return raw_line.rstrip(
        '\r\n'
    )


def keyword_blocks(lines):
    blocks = []
    current = []

    for line_number, raw_line in enumerate(
            lines,
            1):
        line = strip_line(
            raw_line
        )

        if (
                line.startswith(
                    '*') and
                current):
            blocks.append(
                current
            )
            current = []

        current.append(
            (
                line_number,
                line,
            )
        )

    if current:
        blocks.append(
            current
        )

    return tuple(
        blocks
    )


def block_text(block):
    return '\n'.join(
        line
        for unused_number, line in block
    )


def block_header(block):
    if not block:
        return ''

    return block[
        0
    ][
        1
    ].strip()


def block_contains(block, token):
    return (
        token.upper() in
        block_text(
            block
        ).upper()
    )


def write_full_neighborhoods(lines):
    set_context(
        'WRITE_FULL_NEIGHBORHOODS',
        FULL_NEIGHBORHOODS_TXT,
    )

    match_indices = []

    for index, raw_line in enumerate(
            lines):
        upper = strip_line(
            raw_line
        ).upper()

        if any(
                token.upper() in upper
                for token in
                TARGET_TOKENS):
            match_indices.append(
                index
            )

    require(
        len(
            match_indices
        ) > 0,
        'NO_TARGET_TOKEN_LINES_FOUND',
    )

    intervals = []

    for index in match_indices:
        start = max(
            0,
            index -
            12,
        )
        end = min(
            len(
                lines
            ),
            index +
            18,
        )
        intervals.append(
            (
                start,
                end,
            )
        )

    intervals.sort()
    merged = []

    for start, end in intervals:
        if (
                not merged or
                start >
                merged[
                    -1
                ][
                    1
                ]):
            merged.append(
                [
                    start,
                    end,
                ]
            )
        else:
            merged[
                -1
            ][
                1
            ] = max(
                merged[
                    -1
                ][
                    1
                ],
                end,
            )

    handle = open(
        FULL_NEIGHBORHOODS_TXT,
        'w',
    )

    try:
        handle.write(
            'CANONICAL_INPUT=%s\n' %
            CANONICAL_INPUT_PATH
        )
        handle.write(
            'CANONICAL_SHA256=%s\n' %
            EXPECTED_CANONICAL_SHA256
        )
        handle.write(
            'MATCHED_LINE_COUNT=%d\n' %
            len(
                match_indices
            )
        )
        handle.write(
            'MERGED_INTERVAL_COUNT=%d\n\n' %
            len(
                merged
            )
        )

        for interval_index, (
                start,
                end
        ) in enumerate(
                merged,
                1):
            handle.write(
                'BEGIN_INTERVAL_%d '
                'LINES_%d_TO_%d\n' % (
                    interval_index,
                    start +
                    1,
                    end,
                )
            )

            for zero_index in range(
                    start,
                    end):
                handle.write(
                    '%06d: %s\n' % (
                        zero_index +
                        1,
                        strip_line(
                            lines[
                                zero_index
                            ]
                        ),
                    )
                )

            handle.write(
                'END_INTERVAL_%d\n\n' %
                interval_index
            )
    finally:
        handle.close()

    print(
        'FULL_KEYWORD_NEIGHBORHOODS='
        'MATCHED_LINES:%d|INTERVALS:%d|PATH:%s|PASS:YES' % (
            len(
                match_indices
            ),
            len(
                merged
            ),
            FULL_NEIGHBORHOODS_TXT,
        )
    )


def coupling_chain(
        blocks,
        coupling_name):

    coupling_index = None

    for index, block in enumerate(
            blocks):
        header = block_header(
            block
        ).upper()

        if (
                header.startswith(
                    '*COUPLING') and
                coupling_name.upper() in
                header):
            coupling_index = index
            break

    require(
        coupling_index is not None,
        (
            'COUPLING_BLOCK_NOT_FOUND:%s' %
            coupling_name
        ),
    )

    chain = [
        blocks[
            coupling_index
        ],
    ]

    index = coupling_index + 1

    while index < len(
            blocks):
        header = block_header(
            blocks[
                index
            ]
        ).upper()

        if (
                header.startswith(
                    '** CONSTRAINT:') or
                header.startswith(
                    '*COUPLING') or
                header.startswith(
                    '*TIE') or
                header.startswith(
                    '*EMBEDDED ELEMENT') or
                header.startswith(
                    '*CONTACT PAIR') or
                header.startswith(
                    '*BOUNDARY') or
                header.startswith(
                    '*STEP')):
            break

        chain.append(
            blocks[
                index
            ]
        )

        if (
                header.startswith(
                    '*KINEMATIC') or
                header.startswith(
                    '*DISTRIBUTING')):
            index += 1
            continue

        if len(
                chain) >= 5:
            break

        index += 1

    return tuple(
        chain
    )


def kinematic_dofs(chain):
    dofs = set()
    formulation = 'NOT_FOUND'

    for block in chain:
        header = block_header(
            block
        ).upper()

        if header.startswith(
                '*KINEMATIC'):
            formulation = 'KINEMATIC'

            for unused_number, line in block[
                    1:]:
                clean = line.split(
                    '**',
                    1,
                )[
                    0
                ].strip()

                if not clean:
                    continue

                values = []

                for token in clean.split(
                        ','):
                    token = token.strip()

                    if not token:
                        continue

                    try:
                        values.append(
                            int(
                                float(
                                    token
                                )
                            )
                        )
                    except Exception:
                        pass

                if len(
                        values) == 1:
                    dofs.add(
                        values[
                            0
                        ]
                    )
                elif len(
                        values) >= 2:
                    start = values[
                        0
                    ]
                    end = values[
                        1
                    ]

                    for dof in range(
                            min(
                                start,
                                end
                            ),
                            max(
                                start,
                                end
                            ) +
                            1):
                        dofs.add(
                            dof
                        )

        elif header.startswith(
                '*DISTRIBUTING'):
            formulation = 'DISTRIBUTING'

    return (
        formulation,
        tuple(
            sorted(
                dofs
            )
        ),
    )


def write_coupling_chains(lines):
    set_context(
        'WRITE_COUPLING_CHAINS',
        COUPLING_CHAIN_TXT,
    )

    blocks = keyword_blocks(
        lines
    )
    load_chain = coupling_chain(
        blocks,
        LOAD_COUPLING_NAME,
    )
    fix_chain = coupling_chain(
        blocks,
        FIX_COUPLING_NAME,
    )

    load_formulation, load_dofs = (
        kinematic_dofs(
            load_chain
        )
    )
    fix_formulation, fix_dofs = (
        kinematic_dofs(
            fix_chain
        )
    )

    handle = open(
        COUPLING_CHAIN_TXT,
        'w',
    )

    try:
        for label, chain in (
                (
                    'LOAD',
                    load_chain,
                ),
                (
                    'FIX',
                    fix_chain,
                )):
            handle.write(
                'BEGIN_%s_COUPLING_CHAIN\n' %
                label
            )

            for block in chain:
                for line_number, line in block:
                    handle.write(
                        '%06d: %s\n' % (
                            line_number,
                            line,
                        )
                    )

            handle.write(
                'END_%s_COUPLING_CHAIN\n\n' %
                label
            )

        handle.write(
            'LOAD_FORMULATION=%s\n' %
            load_formulation
        )
        handle.write(
            'LOAD_COUPLED_DOFS=%s\n' %
            text(
                load_dofs
            )
        )
        handle.write(
            'LOAD_U3_COUPLED=%s\n' % (
                'YES'
                if 3 in load_dofs
                else 'NO'
            )
        )
        handle.write(
            'FIX_FORMULATION=%s\n' %
            fix_formulation
        )
        handle.write(
            'FIX_COUPLED_DOFS=%s\n' %
            text(
                fix_dofs
            )
        )
        handle.write(
            'FIX_U3_COUPLED=%s\n' % (
                'YES'
                if 3 in fix_dofs
                else 'NO'
            )
        )

        handle.write(
            '\nTRANSFORM_AND_COMPETING_KEYWORDS\n'
        )

        for block in blocks:
            header = block_header(
                block
            ).upper()
            upper_text = block_text(
                block
            ).upper()

            matched = (
                header.startswith(
                    '*TRANSFORM') or
                header.startswith(
                    '*EQUATION') or
                header.startswith(
                    '*MPC') or
                (
                    header.startswith(
                        '*BOUNDARY') and
                    (
                        LOAD_RP_SET in upper_text or
                        FIX_RP_SET in upper_text
                    )
                ) or
                (
                    header.startswith(
                        '*NSET') and
                    (
                        LOAD_RP_SET in upper_text or
                        FIX_RP_SET in upper_text
                    )
                ) or
                header.startswith(
                    '*DYNAMIC') or
                header.startswith(
                    '*STEP') or
                (
                    header.startswith(
                        '*AMPLITUDE') and
                    'AMP_LOAD_U3' in upper_text
                )
            )

            if not matched:
                continue

            for line_number, line in block:
                handle.write(
                    '%06d: %s\n' % (
                        line_number,
                        line,
                    )
                )

            handle.write(
                '\n'
            )
    finally:
        handle.close()

    print(
        'COUPLING_FOLLOWER_CHAIN='
        'LOAD_FORMULATION:%s|LOAD_DOFS:%s|LOAD_U3:%s|'
        'FIX_FORMULATION:%s|FIX_DOFS:%s|FIX_U3:%s|'
        'PATH:%s|PASS:YES' % (
            load_formulation,
            text(
                load_dofs
            ),
            (
                'YES'
                if 3 in load_dofs
                else 'NO'
            ),
            fix_formulation,
            text(
                fix_dofs
            ),
            (
                'YES'
                if 3 in fix_dofs
                else 'NO'
            ),
            COUPLING_CHAIN_TXT,
        )
    )

    return {
        'load_formulation': load_formulation,
        'load_dofs': load_dofs,
        'fix_formulation': fix_formulation,
        'fix_dofs': fix_dofs,
    }


def open_completed_odb():
    global ODB_OBJECT

    set_context(
        'OPEN_ODB_READ_ONLY',
        ODB_PATH,
    )

    ODB_OBJECT = openOdb(
        path=ODB_PATH,
        readOnly=True,
    )

    require(
        EXPECTED_STEP_NAME in
        sorted_keys(
            ODB_OBJECT.steps
        ),
        (
            'STEP_NOT_FOUND:%s' %
            EXPECTED_STEP_NAME
        ),
    )

    step = ODB_OBJECT.steps[
        EXPECTED_STEP_NAME
    ]

    require(
        len(
            step.frames
        ) ==
        EXPECTED_FRAME_COUNT,
        (
            'FRAME_COUNT_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_FRAME_COUNT,
                len(
                    step.frames
                ),
            )
        ),
    )
    require(
        abs(
            float(
                step.frames[
                    -1
                ].frameValue
            ) -
            EXPECTED_FINAL_TIME
        ) <=
        1.0e-08,
        (
            'FINAL_TIME_MISMATCH:ACTUAL=%0.16g' %
            float(
                step.frames[
                    -1
                ].frameValue
            )
        ),
    )

    print(
        'ODB_OPEN='
        'STEP:%s|FRAMES:%d|FINAL_TIME:%0.16g|PASS:YES' % (
            EXPECTED_STEP_NAME,
            len(
                step.frames
            ),
            float(
                step.frames[
                    -1
                ].frameValue
            ),
        )
    )

    return step


def flatten_members(value):
    result = []

    if value is None:
        return result

    if hasattr(
            value,
            'label'):
        result.append(
            value
        )
        return result

    try:
        for item in value:
            result.extend(
                flatten_members(
                    item
                )
            )
    except Exception:
        pass

    return result


def repository_surface(
        odb,
        instance_name,
        surface_name):

    instance = odb.rootAssembly.instances[
        instance_name
    ]

    if hasattr(
            instance,
            'surfaces'):
        keys = sorted_keys(
            instance.surfaces
        )

        if surface_name in keys:
            return (
                'INSTANCE',
                surface_name,
                instance.surfaces[
                    surface_name
                ],
            )

    if hasattr(
            odb.rootAssembly,
            'surfaces'):
        keys = sorted_keys(
            odb.rootAssembly.surfaces
        )

        exact_candidates = (
            instance_name +
            '.' +
            surface_name,
            instance_name +
            '_' +
            surface_name,
            surface_name,
        )

        for candidate in exact_candidates:
            if candidate in keys:
                return (
                    'ASSEMBLY',
                    candidate,
                    odb.rootAssembly.surfaces[
                        candidate
                    ],
                )

        for key in keys:
            upper = key.upper()

            if (
                    instance_name.upper() in upper and
                    surface_name.upper() in upper):
                return (
                    'ASSEMBLY_FUZZY',
                    key,
                    odb.rootAssembly.surfaces[
                        key
                    ],
                )

    return (
        'NOT_FOUND',
        '',
        None,
    )


def labels_from_region_attribute(
        region,
        attribute_name):

    if (
            region is None or
            not hasattr(
                region,
                attribute_name
            )):
        return tuple()

    members = flatten_members(
        getattr(
            region,
            attribute_name
        )
    )
    labels = []

    for member in members:
        if hasattr(
                member,
                'label'):
            labels.append(
                int(
                    member.label
                )
            )

    return tuple(
        sorted(
            set(
                labels
            )
        )
    )


def field_u3_for_labels(
        frame,
        instance_name,
        node_labels):

    if (
            'U' not in
            sorted_keys(
                frame.fieldOutputs
            ) or
            not node_labels):
        return {
            'count': 0,
            'min': 0.0,
            'max': 0.0,
            'mean': 0.0,
        }

    label_set = set(
        node_labels
    )
    instance = ODB_OBJECT.rootAssembly.instances[
        instance_name
    ]
    subset = frame.fieldOutputs[
        'U'
    ].getSubset(
        region=instance
    )

    values = []

    for value in subset.values:
        if (
                hasattr(
                    value,
                    'nodeLabel') and
                int(
                    value.nodeLabel
                ) in label_set):
            data = value.data

            if len(
                    data) >= 3:
                values.append(
                    float(
                        data[
                            2
                        ]
                    )
                )

    if not values:
        return {
            'count': 0,
            'min': 0.0,
            'max': 0.0,
            'mean': 0.0,
        }

    return {
        'count': len(
            values
        ),
        'min': min(
            values
        ),
        'max': max(
            values
        ),
        'mean': sum(
            values
        ) /
        float(
            len(
                values
            )
        ),
    }


def audit_one_surface(
        odb,
        frame,
        instance_name,
        surface_name):

    source, repository_name, region = repository_surface(
        odb,
        instance_name,
        surface_name,
    )

    node_labels = labels_from_region_attribute(
        region,
        'nodes',
    )
    element_labels = labels_from_region_attribute(
        region,
        'elements',
    )
    u3 = field_u3_for_labels(
        frame,
        instance_name,
        node_labels,
    )

    return {
        'instance': instance_name,
        'surface': surface_name,
        'source': source,
        'repository_name': repository_name,
        'node_count': len(
            node_labels
        ),
        'node_labels': node_labels,
        'element_count': len(
            element_labels
        ),
        'element_labels': element_labels,
        'u3_count': u3[
            'count'
        ],
        'u3_min': u3[
            'min'
        ],
        'u3_max': u3[
            'max'
        ],
        'u3_mean': u3[
            'mean'
        ],
    }


def write_surface_audit(odb, step):
    set_context(
        'WRITE_SURFACE_AUDIT',
        SURFACE_AUDIT_TXT,
    )

    final_frame = step.frames[
        -1
    ]

    results = (
        audit_one_surface(
            odb,
            final_frame,
            LOAD_INSTANCE,
            MIDLINE_SURFACE,
        ),
        audit_one_surface(
            odb,
            final_frame,
            FIX_INSTANCE,
            MIDLINE_SURFACE,
        ),
    )

    handle = open(
        SURFACE_AUDIT_TXT,
        'w',
    )

    try:
        handle.write(
            'FINAL_FRAME_TIME=%0.16g\n\n' %
            float(
                final_frame.frameValue
            )
        )

        for result in results:
            handle.write(
                'INSTANCE=%s\n' %
                result[
                    'instance'
                ]
            )
            handle.write(
                'SURFACE=%s\n' %
                result[
                    'surface'
                ]
            )
            handle.write(
                'REPOSITORY_SOURCE=%s\n' %
                result[
                    'source'
                ]
            )
            handle.write(
                'REPOSITORY_NAME=%s\n' %
                result[
                    'repository_name'
                ]
            )
            handle.write(
                'NODE_COUNT=%d\n' %
                result[
                    'node_count'
                ]
            )
            handle.write(
                'NODE_LABELS=%s\n' %
                text(
                    result[
                        'node_labels'
                    ]
                )
            )
            handle.write(
                'ELEMENT_COUNT=%d\n' %
                result[
                    'element_count'
                ]
            )
            handle.write(
                'ELEMENT_LABELS=%s\n' %
                text(
                    result[
                        'element_labels'
                    ]
                )
            )
            handle.write(
                'FINAL_U3_VALUE_COUNT=%d\n' %
                result[
                    'u3_count'
                ]
            )
            handle.write(
                'FINAL_U3_MIN=%0.16g\n' %
                result[
                    'u3_min'
                ]
            )
            handle.write(
                'FINAL_U3_MAX=%0.16g\n' %
                result[
                    'u3_max'
                ]
            )
            handle.write(
                'FINAL_U3_MEAN=%0.16g\n\n' %
                result[
                    'u3_mean'
                ]
            )
    finally:
        handle.close()

    for result in results:
        print(
            'GS_MIDLINE_SURFACE_AUDIT='
            'INSTANCE:%s|SOURCE:%s|REPOSITORY_NAME:%s|'
            'NODE_COUNT:%d|ELEMENT_COUNT:%d|'
            'FINAL_U3_COUNT:%d|FINAL_U3_MIN:%0.16g|'
            'FINAL_U3_MAX:%0.16g|FINAL_U3_MEAN:%0.16g' % (
                result[
                    'instance'
                ],
                result[
                    'source'
                ],
                result[
                    'repository_name'
                ],
                result[
                    'node_count'
                ],
                result[
                    'element_count'
                ],
                result[
                    'u3_count'
                ],
                result[
                    'u3_min'
                ],
                result[
                    'u3_max'
                ],
                result[
                    'u3_mean'
                ],
            )
        )

    print(
        'GS_MIDLINE_SURFACE_AUDIT_WRITE='
        'PATH:%s|PASS:YES' %
        SURFACE_AUDIT_TXT
    )

    return results


def classification(
        coupling_result,
        surface_results):

    load_u3_in_dofs = (
        3 in coupling_result[
            'load_dofs'
        ]
    )
    load_surface = surface_results[
        0
    ]
    load_surface_nonempty = (
        load_surface[
            'node_count'
        ] > 0 or
        load_surface[
            'element_count'
        ] > 0
    )
    load_surface_moves = (
        load_surface[
            'u3_count'
        ] > 0 and
        max(
            abs(
                load_surface[
                    'u3_min'
                ]
            ),
            abs(
                load_surface[
                    'u3_max'
                ]
            ),
        ) >
        1.0
    )

    if not load_u3_in_dofs:
        return (
            'ROOT_CAUSE_CONFIRMED_LOAD_COUPLING_U3_NOT_INCLUDED'
        )

    if not load_surface_nonempty:
        return (
            'ROOT_CAUSE_CONFIRMED_GS_LOAD_MIDLINE_SURFACE_EMPTY_OR_UNRESOLVED'
        )

    if not load_surface_moves:
        return (
            'U3_COUPLING_AND_SURFACE_EXIST_BUT_SURFACE_NODES_DO_NOT_FOLLOW_RP_'
            'CHECK_TRANSFORM_OR_COMPETING_CONSTRAINT'
        )

    return (
        'GS_LOAD_MIDLINE_FOLLOWS_RP_'
        'RECHECK_INSTANCE_FIELD_SELECTION_AND_DOWNSTREAM_TIE'
    )


def write_summary(
        coupling_result,
        surface_results):

    set_context(
        'WRITE_SUMMARY',
        SUMMARY_TXT,
    )

    decision = classification(
        coupling_result,
        surface_results,
    )

    handle = open(
        SUMMARY_TXT,
        'w',
    )

    try:
        handle.write(
            'UCFT_V3R2_R39_REV41C_COUPLING_AUDIT\n'
        )
        handle.write(
            'CANONICAL_SHA256=%s\n' %
            EXPECTED_CANONICAL_SHA256
        )
        handle.write(
            'AMPLITUDE_0_TO_5_VALUE_0_TO_1='
            'CONFIRMED_BY_PRIOR_EXTRACT\n'
        )
        handle.write(
            'BOUNDARY_RP_LOAD_U3_15='
            'CONFIRMED_BY_PRIOR_EXTRACT\n'
        )
        handle.write(
            'LOAD_COUPLING_FORMULATION=%s\n' %
            coupling_result[
                'load_formulation'
            ]
        )
        handle.write(
            'LOAD_COUPLED_DOFS=%s\n' %
            text(
                coupling_result[
                    'load_dofs'
                ]
            )
        )
        handle.write(
            'LOAD_U3_COUPLED=%s\n' % (
                'YES'
                if 3 in coupling_result[
                    'load_dofs'
                ]
                else 'NO'
            )
        )
        handle.write(
            'FIX_COUPLING_FORMULATION=%s\n' %
            coupling_result[
                'fix_formulation'
            ]
        )
        handle.write(
            'FIX_COUPLED_DOFS=%s\n' %
            text(
                coupling_result[
                    'fix_dofs'
                ]
            )
        )
        handle.write(
            'FIX_U3_COUPLED=%s\n' % (
                'YES'
                if 3 in coupling_result[
                    'fix_dofs'
                ]
                else 'NO'
            )
        )

        for result in surface_results:
            prefix = (
                'LOAD'
                if result[
                    'instance'
                ] ==
                LOAD_INSTANCE
                else 'FIX'
            )
            handle.write(
                '%s_MIDLINE_REPOSITORY_SOURCE=%s\n' % (
                    prefix,
                    result[
                        'source'
                    ],
                )
            )
            handle.write(
                '%s_MIDLINE_NODE_COUNT=%d\n' % (
                    prefix,
                    result[
                        'node_count'
                    ],
                )
            )
            handle.write(
                '%s_MIDLINE_ELEMENT_COUNT=%d\n' % (
                    prefix,
                    result[
                        'element_count'
                    ],
                )
            )
            handle.write(
                '%s_MIDLINE_FINAL_U3_COUNT=%d\n' % (
                    prefix,
                    result[
                        'u3_count'
                    ],
                )
            )
            handle.write(
                '%s_MIDLINE_FINAL_U3_MIN=%0.16g\n' % (
                    prefix,
                    result[
                        'u3_min'
                    ],
                )
            )
            handle.write(
                '%s_MIDLINE_FINAL_U3_MAX=%0.16g\n' % (
                    prefix,
                    result[
                        'u3_max'
                    ],
                )
            )
            handle.write(
                '%s_MIDLINE_FINAL_U3_MEAN=%0.16g\n' % (
                    prefix,
                    result[
                        'u3_mean'
                    ],
                )
            )

        handle.write(
            'REV41C_CLASSIFICATION=%s\n' %
            decision
        )
        handle.write(
            'CANONICAL_MODIFIED=NO\n'
        )
        handle.write(
            'ODB_MODIFIED=NO\n'
        )
        handle.write(
            'MODEL_MODIFIED=NO\n'
        )
        handle.write(
            'JOB_ACTION_PERFORMED=NO\n'
        )
    finally:
        handle.close()

    print(
        'REV41C_CLASSIFICATION=%s' %
        decision
    )
    print(
        'SUMMARY_WRITE='
        'PATH:%s|PASS:YES' %
        SUMMARY_TXT
    )

    return decision


def write_evidence_manifest():
    set_context(
        'WRITE_EVIDENCE_MANIFEST',
        EVIDENCE_MANIFEST,
    )

    outputs = (
        FULL_NEIGHBORHOODS_TXT,
        COUPLING_CHAIN_TXT,
        SURFACE_AUDIT_TXT,
        SUMMARY_TXT,
    )

    handle = open(
        EVIDENCE_MANIFEST,
        'w',
    )

    try:
        handle.write(
            'RESULT=PASS\n'
        )
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'RUN_TOKEN=%s\n' %
            RUN_TOKEN
        )
        handle.write(
            'RUN_DIRECTORY=%s\n' %
            RUN_DIRECTORY
        )
        handle.write(
            'SOURCE_CANONICAL_SHA256=%s\n' %
            EXPECTED_CANONICAL_SHA256
        )
        handle.write(
            'SOURCE_ODB_SIZE=%d\n' %
            EXPECTED_ODB_SIZE
        )
        handle.write(
            'CANONICAL_READ_ONLY=YES\n'
        )
        handle.write(
            'ODB_READ_ONLY=YES\n'
        )
        handle.write(
            'MODEL_MODIFIED=NO\n'
        )
        handle.write(
            'JOB_ACTION_PERFORMED=NO\n'
        )

        for path in outputs:
            handle.write(
                'OUTPUT_FILE=%s|SIZE=%d|SHA256=%s\n' % (
                    path,
                    os.path.getsize(
                        path
                    ),
                    sha256_file(
                        path
                    ),
                )
            )
    finally:
        handle.close()

    print(
        'EVIDENCE_MANIFEST_WRITE='
        'PATH:%s|PASS:YES' %
        EVIDENCE_MANIFEST
    )


def finalize_run():
    set_context(
        'FINALIZE_RUN',
        RUN_DIRECTORY,
    )

    require(
        os.path.isfile(
            SUMMARY_TXT
        ),
        'SUMMARY_NOT_FOUND_BEFORE_FINALIZE',
    )
    require(
        os.path.isfile(
            EVIDENCE_MANIFEST
        ),
        'EVIDENCE_MANIFEST_NOT_FOUND_BEFORE_FINALIZE',
    )

    handle = open(
        COMPLETE_MARKER,
        'w',
    )

    try:
        handle.write(
            'STATUS=COMPLETE\n'
        )
        handle.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )
        handle.write(
            'RUN_DIRECTORY=%s\n' %
            RUN_DIRECTORY
        )
        handle.write(
            'SUMMARY=%s\n' %
            SUMMARY_TXT
        )
        handle.write(
            'EVIDENCE_MANIFEST=%s\n' %
            EVIDENCE_MANIFEST
        )
    finally:
        handle.close()

    if os.path.isfile(
            INCOMPLETE_MARKER):
        os.remove(
            INCOMPLETE_MARKER
        )

    print(
        'RUN_FINALIZE='
        'COMPLETE_MARKER:%s|PASS:YES' %
        COMPLETE_MARKER
    )


def print_header():
    print(
        'UCFT_V3R2_R39_COUPLING_FOLLOWER_SURFACE_'
        'TRANSFORM_READ_ONLY_AUDIT_REV41C_BEGIN'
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
        'CANONICAL_INPUT=%s' %
        CANONICAL_INPUT_PATH
    )
    print(
        'ODB_PATH=%s' %
        ODB_PATH
    )
    print(
        'RUN_DIRECTORY=%s' %
        RUN_DIRECTORY
    )
    print(
        'CANONICAL_READ_ONLY=YES'
    )
    print(
        'ODB_READ_ONLY=YES'
    )
    print(
        'MODEL_ACCESS_AUTHORIZED=NO'
    )
    print(
        'MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'JOB_ACTION_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )


def main():
    global ODB_OBJECT

    print_header()
    passed = False

    try:
        lines = preflight()
        write_full_neighborhoods(
            lines
        )
        coupling_result = write_coupling_chains(
            lines
        )
        step = open_completed_odb()
        surface_results = write_surface_audit(
            ODB_OBJECT,
            step,
        )
        write_summary(
            coupling_result,
            surface_results,
        )

        ODB_OBJECT.close()
        ODB_OBJECT = None

        write_evidence_manifest()
        finalize_run()
        passed = True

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
            type(
                exception
            ).__name__
        )
        print(
            'EXCEPTION_MESSAGE=%s' %
            text(
                exception
            )
        )
        traceback.print_exc()

    finally:
        if ODB_OBJECT is not None:
            try:
                ODB_OBJECT.close()
            except Exception:
                pass
            ODB_OBJECT = None

    if passed:
        print(
            'UCFT_V3R2_R39_COUPLING_AUDIT_REV41C=PASS'
        )
        print(
            'RUN_DIRECTORY=%s' %
            RUN_DIRECTORY
        )
        print(
            'FULL_NEIGHBORHOODS_TXT=%s' %
            FULL_NEIGHBORHOODS_TXT
        )
        print(
            'COUPLING_CHAIN_TXT=%s' %
            COUPLING_CHAIN_TXT
        )
        print(
            'SURFACE_AUDIT_TXT=%s' %
            SURFACE_AUDIT_TXT
        )
        print(
            'SUMMARY_TXT=%s' %
            SUMMARY_TXT
        )
        print(
            'COMPLETE_MARKER=%s' %
            COMPLETE_MARKER
        )
        print(
            'NEXT_STEP=DECIDE_EXACT_REPAIR_ONLY_AFTER_'
            'KINEMATIC_DOF_AND_SURFACE_MEMBERSHIP_CLASSIFICATION'
        )
    else:
        print(
            'UCFT_V3R2_R39_COUPLING_AUDIT_REV41C=FAILED_SAFE'
        )
        print(
            'FAILED_RUN_DIRECTORY=%s' %
            RUN_DIRECTORY
        )
        print(
            'INCOMPLETE_MARKER=%s' %
            INCOMPLETE_MARKER
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_FAILED_READ_STAGE'
        )

    print(
        'CANONICAL_MODIFIED=NO'
    )
    print(
        'ODB_MODIFIED=NO'
    )
    print(
        'MODEL_MODIFIED=NO'
    )
    print(
        'JOB_ACTION_PERFORMED=NO'
    )
    print(
        'MDB_SAVED=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

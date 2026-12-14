# -*- coding: ascii -*-
from __future__ import print_function

from odbAccess import openOdb
import hashlib
import math
import os
import time
import traceback


SCRIPT_NAME = (
    'UCFT_V3R2_R39_CONSTRAINT_OVERLAP_AND_VECTOR_MOTION_'
    'READ_ONLY_AUDIT_REV41D1.py'
)
SCRIPT_REVISION = 4141
SCRIPT_BUILD_MARKER = (
    'UCFT_R39_REV41D_GENERATOR_AGGREGATION_RUNTIME_PATCH_'
    'EXPLICIT_LOOP_VECTOR_STATISTICS_CONSTRAINT_AUDIT_READ_ONLY'
)

WORKING_DIRECTORY = r'C:\03SCI\abaqus-UCFT test'
JOB_NAME = 'UCFT_V3R2_R39_SERIAL'

ODB_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.odb',
)
CANONICAL_PATH = os.path.join(
    WORKING_DIRECTORY,
    'UCFT_V3R2_R36R4_EXPORT.inp',
)
DAT_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.dat',
)
MSG_PATH = os.path.join(
    WORKING_DIRECTORY,
    JOB_NAME + '.msg',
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

LOAD_RP_SET = 'RP_LOAD_GS'
FIX_RP_SET = 'RP_FIX_GS'
LOAD_INSTANCE = 'GS_LOAD-1'
FIX_INSTANCE = 'GS_FIX-1'
MIDLINE_SURFACE = 'GS_MIDLINE'

CONSTRAINT_WARNING_TOKENS = (
    'OVERCONSTRAINT',
    'OVER-CONSTRAINT',
    'KINEMATIC COUPLING',
    'COUPLING CONSTRAINT',
    'TIE CONSTRAINT',
    'MULTIPLE CONSTRAINT',
    'CONSTRAINT CONFLICT',
    'NOT ENFORCED',
    'IGNORED',
    'REMOVED FROM',
    'REDUNDANT CONSTRAINT',
    'DEPENDENT NODE',
    'SECONDARY NODE',
    'SLAVE NODE',
    'MPC',
)

CANONICAL_TARGET_HEADERS = (
    '*TRANSFORM',
    '*COUPLING',
    '*KINEMATIC',
    '*TIE',
    '*SURFACE',
    '*BOUNDARY',
    '*EQUATION',
    '*MPC',
    '*RIGID BODY',
    '*EMBEDDED ELEMENT',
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
    '_REV41D1_RUN_' +
    RUN_TOKEN,
)

VECTOR_TXT = os.path.join(
    RUN_DIRECTORY,
    'final_rp_and_gs_midline_full_displacement_vectors.txt',
)
CANONICAL_CONSTRAINT_TXT = os.path.join(
    RUN_DIRECTORY,
    'canonical_gs_constraint_and_transform_blocks.txt',
)
SURFACE_INTERSECTION_TXT = os.path.join(
    RUN_DIRECTORY,
    'gs_midline_surface_node_intersections.txt',
)
SOLVER_WARNING_TXT = os.path.join(
    RUN_DIRECTORY,
    'solver_constraint_warning_extract.txt',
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
        CANONICAL_PATH,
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
    require(
        os.path.isfile(
            CANONICAL_PATH
        ),
        (
            'CANONICAL_NOT_FOUND:%s' %
            CANONICAL_PATH
        ),
    )
    require(
        os.path.getsize(
            CANONICAL_PATH
        ) ==
        EXPECTED_CANONICAL_SIZE,
        (
            'CANONICAL_SIZE_MISMATCH:'
            'EXPECTED=%d|ACTUAL=%d' % (
                EXPECTED_CANONICAL_SIZE,
                os.path.getsize(
                    CANONICAL_PATH
                ),
            )
        ),
    )

    lines = read_lines(
        CANONICAL_PATH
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
    require(
        sha256_file(
            CANONICAL_PATH
        ).lower() ==
        EXPECTED_CANONICAL_SHA256.lower(),
        'CANONICAL_SHA256_MISMATCH',
    )

    create_run_directory()

    print(
        'REV41D_PREFLIGHT='
        'ODB_SIZE:%d|CANONICAL_SIZE:%d|'
        'CANONICAL_LINES:%d|CANONICAL_SHA256:MATCH|PASS:YES' % (
            EXPECTED_ODB_SIZE,
            EXPECTED_CANONICAL_SIZE,
            EXPECTED_CANONICAL_LINES,
        )
    )

    return lines


def keyword_blocks(lines):
    blocks = []
    current = []

    for line_number, raw_line in enumerate(
            lines,
            1):
        line = raw_line.rstrip(
            '\r\n'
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


def is_gs_relevant_block(block):
    upper = block_text(
        block
    ).upper()
    header = block_header(
        block
    ).upper()

    contains_gs = (
        'GS_LOAD' in upper or
        'GS_FIX' in upper or
        'RP_LOAD_GS' in upper or
        'RP_FIX_GS' in upper or
        'GS_MIDLINE' in upper
    )

    if contains_gs:
        return True

    if header.startswith(
            '*TRANSFORM'):
        return True

    if header.startswith(
            '*EQUATION'):
        return True

    if header.startswith(
            '*MPC'):
        return True

    return False


def write_canonical_constraint_blocks(lines):
    set_context(
        'WRITE_CANONICAL_CONSTRAINT_BLOCKS',
        CANONICAL_CONSTRAINT_TXT,
    )

    blocks = keyword_blocks(
        lines
    )
    selected = []

    for index, block in enumerate(
            blocks):
        header = block_header(
            block
        ).upper()

        if not any(
                header.startswith(
                    target
                )
                for target in
                CANONICAL_TARGET_HEADERS):
            continue

        if is_gs_relevant_block(
                block):
            selected.append(
                (
                    index,
                    block,
                )
            )
            continue

        if header.startswith(
                '*TIE'):
            follower = []

            if index + 1 < len(
                    blocks):
                follower.append(
                    blocks[
                        index +
                        1
                    ]
                )

            combined = upper_text = (
                block_text(
                    block
                ) +
                '\n' +
                '\n'.join(
                    block_text(
                        item
                    )
                    for item in follower
                )
            ).upper()

            if (
                    'GS_' in combined or
                    'GS-' in combined or
                    'GS.' in combined):
                selected.append(
                    (
                        index,
                        block,
                    )
                )

                for item in follower:
                    selected.append(
                        (
                            index + 1,
                            item,
                        )
                    )

    unique = []
    seen = set()

    for index, block in selected:
        key = (
            index,
            block_header(
                block
            ),
        )

        if key in seen:
            continue

        seen.add(
            key
        )
        unique.append(
            (
                index,
                block,
            )
        )

    handle = open(
        CANONICAL_CONSTRAINT_TXT,
        'w',
    )

    try:
        handle.write(
            'CANONICAL=%s\n' %
            CANONICAL_PATH
        )
        handle.write(
            'CANONICAL_SHA256=%s\n' %
            EXPECTED_CANONICAL_SHA256
        )
        handle.write(
            'SELECTED_BLOCK_COUNT=%d\n\n' %
            len(
                unique
            )
        )

        for output_index, (
                unused_index,
                block
        ) in enumerate(
                unique,
                1):
            handle.write(
                'BEGIN_BLOCK_%d\n' %
                output_index
            )

            for line_number, line in block:
                handle.write(
                    '%06d: %s\n' % (
                        line_number,
                        line,
                    )
                )

            handle.write(
                'END_BLOCK_%d\n\n' %
                output_index
            )
    finally:
        handle.close()

    print(
        'CANONICAL_CONSTRAINT_BLOCK_AUDIT='
        'BLOCKS:%d|PATH:%s|PASS:YES' % (
            len(
                unique
            ),
            CANONICAL_CONSTRAINT_TXT,
        )
    )

    return blocks


def open_odb():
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
            'FINAL_TIME_MISMATCH:%0.16g' %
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


def labels_from_attribute(
        region,
        attribute_name):

    if (
            region is None or
            not hasattr(
                region,
                attribute_name
            )):
        return tuple()

    labels = []

    for member in flatten_members(
            getattr(
                region,
                attribute_name
            )):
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


def get_instance_surface(
        odb,
        instance_name,
        surface_name):

    instance = odb.rootAssembly.instances[
        instance_name
    ]

    require(
        hasattr(
            instance,
            'surfaces'
        ),
        (
            'INSTANCE_SURFACE_REPOSITORY_NOT_AVAILABLE:%s' %
            instance_name
        ),
    )
    require(
        surface_name in
        sorted_keys(
            instance.surfaces
        ),
        (
            'INSTANCE_SURFACE_NOT_FOUND:'
            'INSTANCE=%s|SURFACE=%s|ACTUAL=%s' % (
                instance_name,
                surface_name,
                text(
                    sorted_keys(
                        instance.surfaces
                    )
                ),
            )
        ),
    )

    return instance.surfaces[
        surface_name
    ]


def vector_statistics(
        field,
        instance,
        node_labels=None):

    label_set = (
        set(
            node_labels
        )
        if node_labels is not None
        else None
    )
    subset = field.getSubset(
        region=instance
    )
    vectors = []

    for value in subset.values:
        if (
                label_set is not None and
                (
                    not hasattr(
                        value,
                        'nodeLabel'
                    ) or
                    int(
                        value.nodeLabel
                    ) not in label_set
                )):
            continue

        data = value.data

        if len(
                data) < 3:
            continue

        vectors.append(
            (
                float(
                    data[
                        0
                    ]
                ),
                float(
                    data[
                        1
                    ]
                ),
                float(
                    data[
                        2
                    ]
                ),
            )
        )

    require(
        len(
            vectors
        ) > 0,
        'VECTOR_STATISTICS_NO_VALUES',
    )

    totals = [
        0.0,
        0.0,
        0.0,
    ]
    minima = [
        None,
        None,
        None,
    ]
    maxima = [
        None,
        None,
        None,
    ]
    max_vector_magnitude = 0.0

    for vector in vectors:
        vector_magnitude = math.sqrt(
            vector[
                0
            ] ** 2 +
            vector[
                1
            ] ** 2 +
            vector[
                2
            ] ** 2
        )

        if vector_magnitude > max_vector_magnitude:
            max_vector_magnitude = vector_magnitude

        for component_index in range(
                3):
            scalar = vector[
                component_index
            ]
            totals[
                component_index
            ] += scalar

            if (
                    minima[
                        component_index
                    ] is None or
                    scalar <
                    minima[
                        component_index
                    ]):
                minima[
                    component_index
                ] = scalar

            if (
                    maxima[
                        component_index
                    ] is None or
                    scalar >
                    maxima[
                        component_index
                    ]):
                maxima[
                    component_index
                ] = scalar

    components = []
    vector_count = float(
        len(
            vectors
        )
    )

    for component_index in range(
            3):
        components.append(
            {
                'min': minima[
                    component_index
                ],
                'max': maxima[
                    component_index
                ],
                'mean': (
                    totals[
                        component_index
                    ] /
                    vector_count
                ),
            }
        )

    mean_vector = (
        components[
            0
        ][
            'mean'
        ],
        components[
            1
        ][
            'mean'
        ],
        components[
            2
        ][
            'mean'
        ],
    )
    mean_magnitude = math.sqrt(
        mean_vector[
            0
        ] ** 2 +
        mean_vector[
            1
        ] ** 2 +
        mean_vector[
            2
        ] ** 2
    )

    return {
        'count': len(
            vectors
        ),
        'components': tuple(
            components
        ),
        'mean_vector': mean_vector,
        'mean_magnitude': mean_magnitude,
        'max_vector_magnitude': max_vector_magnitude,
    }


def node_set_statistics(
        odb,
        frame,
        set_name):

    require(
        set_name in
        sorted_keys(
            odb.rootAssembly.nodeSets
        ),
        (
            'NODE_SET_NOT_FOUND:%s' %
            set_name
        ),
    )

    field = frame.fieldOutputs[
        'U'
    ]
    region = odb.rootAssembly.nodeSets[
        set_name
    ]
    values = field.getSubset(
        region=region
    ).values

    vector_count = 0
    totals = [
        0.0,
        0.0,
        0.0,
    ]

    for value in values:
        data = value.data

        if len(
                data) < 3:
            continue

        totals[
            0
        ] += float(
            data[
                0
            ]
        )
        totals[
            1
        ] += float(
            data[
                1
            ]
        )
        totals[
            2
        ] += float(
            data[
                2
            ]
        )
        vector_count += 1

    require(
        vector_count > 0,
        (
            'NODE_SET_HAS_NO_U_VALUES:%s' %
            set_name
        ),
    )

    denominator = float(
        vector_count
    )
    mean_vector = (
        totals[
            0
        ] /
        denominator,
        totals[
            1
        ] /
        denominator,
        totals[
            2
        ] /
        denominator,
    )
    magnitude = math.sqrt(
        mean_vector[
            0
        ] ** 2 +
        mean_vector[
            1
        ] ** 2 +
        mean_vector[
            2
        ] ** 2
    )

    return {
        'count': vector_count,
        'mean_vector': mean_vector,
        'magnitude': magnitude,
    }


def write_vector_motion_audit(
        odb,
        step):

    set_context(
        'WRITE_VECTOR_MOTION_AUDIT',
        VECTOR_TXT,
    )

    frame = step.frames[
        -1
    ]

    require(
        'U' in
        sorted_keys(
            frame.fieldOutputs
        ),
        'FINAL_FRAME_U_FIELD_NOT_AVAILABLE',
    )

    load_rp = node_set_statistics(
        odb,
        frame,
        LOAD_RP_SET,
    )
    fix_rp = node_set_statistics(
        odb,
        frame,
        FIX_RP_SET,
    )

    load_surface = get_instance_surface(
        odb,
        LOAD_INSTANCE,
        MIDLINE_SURFACE,
    )
    fix_surface = get_instance_surface(
        odb,
        FIX_INSTANCE,
        MIDLINE_SURFACE,
    )

    load_labels = labels_from_attribute(
        load_surface,
        'nodes',
    )
    fix_labels = labels_from_attribute(
        fix_surface,
        'nodes',
    )

    load_instance = odb.rootAssembly.instances[
        LOAD_INSTANCE
    ]
    fix_instance = odb.rootAssembly.instances[
        FIX_INSTANCE
    ]

    load_midline = vector_statistics(
        frame.fieldOutputs[
            'U'
        ],
        load_instance,
        load_labels,
    )
    fix_midline = vector_statistics(
        frame.fieldOutputs[
            'U'
        ],
        fix_instance,
        fix_labels,
    )

    handle = open(
        VECTOR_TXT,
        'w',
    )

    try:
        handle.write(
            'FINAL_TIME=%0.16g\n\n' %
            float(
                frame.frameValue
            )
        )

        for label, result in (
                (
                    'LOAD_RP',
                    load_rp,
                ),
                (
                    'FIX_RP',
                    fix_rp,
                )):
            handle.write(
                '%s_COUNT=%d\n' % (
                    label,
                    result[
                        'count'
                    ],
                )
            )
            handle.write(
                '%s_MEAN_VECTOR=%s\n' % (
                    label,
                    text(
                        result[
                            'mean_vector'
                        ]
                    ),
                )
            )
            handle.write(
                '%s_MAGNITUDE=%0.16g\n\n' % (
                    label,
                    result[
                        'magnitude'
                    ],
                )
            )

        for label, result, labels in (
                (
                    'LOAD_MIDLINE',
                    load_midline,
                    load_labels,
                ),
                (
                    'FIX_MIDLINE',
                    fix_midline,
                    fix_labels,
                )):
            handle.write(
                '%s_NODE_COUNT=%d\n' % (
                    label,
                    len(
                        labels
                    ),
                )
            )
            handle.write(
                '%s_MEAN_VECTOR=%s\n' % (
                    label,
                    text(
                        result[
                            'mean_vector'
                        ]
                    ),
                )
            )
            handle.write(
                '%s_MEAN_MAGNITUDE=%0.16g\n' % (
                    label,
                    result[
                        'mean_magnitude'
                    ],
                )
            )
            handle.write(
                '%s_MAX_VECTOR_MAGNITUDE=%0.16g\n' % (
                    label,
                    result[
                        'max_vector_magnitude'
                    ],
                )
            )

            for component_index, component in enumerate(
                    result[
                        'components'
                    ],
                    1):
                handle.write(
                    '%s_U%d_MIN=%0.16g\n' % (
                        label,
                        component_index,
                        component[
                            'min'
                        ],
                    )
                )
                handle.write(
                    '%s_U%d_MAX=%0.16g\n' % (
                        label,
                        component_index,
                        component[
                            'max'
                        ],
                    )
                )
                handle.write(
                    '%s_U%d_MEAN=%0.16g\n' % (
                        label,
                        component_index,
                        component[
                            'mean'
                        ],
                    )
                )

            handle.write(
                '\n'
            )
    finally:
        handle.close()

    print(
        'FINAL_VECTOR_MOTION='
        'LOAD_RP_VECTOR:%s|LOAD_RP_MAG:%0.16g|'
        'LOAD_MIDLINE_VECTOR:%s|LOAD_MIDLINE_MAG:%0.16g|'
        'FIX_RP_VECTOR:%s|FIX_MIDLINE_VECTOR:%s' % (
            text(
                load_rp[
                    'mean_vector'
                ]
            ),
            load_rp[
                'magnitude'
            ],
            text(
                load_midline[
                    'mean_vector'
                ]
            ),
            load_midline[
                'mean_magnitude'
            ],
            text(
                fix_rp[
                    'mean_vector'
                ]
            ),
            text(
                fix_midline[
                    'mean_vector'
                ]
            ),
        )
    )
    print(
        'FINAL_VECTOR_MOTION_WRITE='
        'PATH:%s|PASS:YES' %
        VECTOR_TXT
    )

    return {
        'load_rp': load_rp,
        'fix_rp': fix_rp,
        'load_midline': load_midline,
        'fix_midline': fix_midline,
        'load_midline_labels': load_labels,
        'fix_midline_labels': fix_labels,
    }


def all_assembly_surfaces(odb):
    repository = odb.rootAssembly.surfaces
    return tuple(
        (
            name,
            repository[
                name
            ],
        )
        for name in
        sorted_keys(
            repository
        )
    )


def instance_surface_entries(odb):
    entries = []

    for instance_name in (
            LOAD_INSTANCE,
            FIX_INSTANCE):
        instance = odb.rootAssembly.instances[
            instance_name
        ]

        if not hasattr(
                instance,
                'surfaces'):
            continue

        for surface_name in sorted_keys(
                instance.surfaces):
            entries.append(
                (
                    'INSTANCE',
                    instance_name,
                    surface_name,
                    instance.surfaces[
                        surface_name
                    ],
                )
            )

    return tuple(
        entries
    )


def relevant_surface_entries(odb):
    entries = []

    for name, region in all_assembly_surfaces(
            odb):
        upper = name.upper()

        if (
                'GS' in upper or
                'LOAD' in upper or
                'FIX' in upper):
            entries.append(
                (
                    'ASSEMBLY',
                    '',
                    name,
                    region,
                )
            )

    entries.extend(
        instance_surface_entries(
            odb
        )
    )

    return tuple(
        entries
    )


def write_surface_intersections(
        odb,
        vector_result):

    set_context(
        'WRITE_SURFACE_INTERSECTIONS',
        SURFACE_INTERSECTION_TXT,
    )

    load_midline = set(
        vector_result[
            'load_midline_labels'
        ]
    )
    fix_midline = set(
        vector_result[
            'fix_midline_labels'
        ]
    )

    rows = []

    for source, instance_name, surface_name, region in (
            relevant_surface_entries(
                odb)):
        node_labels = set(
            labels_from_attribute(
                region,
                'nodes',
            )
        )
        element_labels = set(
            labels_from_attribute(
                region,
                'elements',
            )
        )

        load_intersection = tuple(
            sorted(
                load_midline.intersection(
                    node_labels
                )
            )
        )
        fix_intersection = tuple(
            sorted(
                fix_midline.intersection(
                    node_labels
                )
            )
        )

        if (
                len(
                    load_intersection
                ) == 0 and
                len(
                    fix_intersection
                ) == 0 and
                source ==
                'ASSEMBLY'):
            continue

        rows.append(
            {
                'source': source,
                'instance': instance_name,
                'surface': surface_name,
                'node_count': len(
                    node_labels
                ),
                'element_count': len(
                    element_labels
                ),
                'load_intersection': (
                    load_intersection
                ),
                'fix_intersection': (
                    fix_intersection
                ),
            }
        )

    handle = open(
        SURFACE_INTERSECTION_TXT,
        'w',
    )

    try:
        handle.write(
            'LOAD_MIDLINE_NODE_COUNT=%d\n' %
            len(
                load_midline
            )
        )
        handle.write(
            'FIX_MIDLINE_NODE_COUNT=%d\n' %
            len(
                fix_midline
            )
        )
        handle.write(
            'RELEVANT_SURFACE_ROW_COUNT=%d\n\n' %
            len(
                rows
            )
        )

        for index, row in enumerate(
                rows,
                1):
            handle.write(
                'BEGIN_SURFACE_%d\n' %
                index
            )
            handle.write(
                'SOURCE=%s\n' %
                row[
                    'source'
                ]
            )
            handle.write(
                'INSTANCE=%s\n' %
                row[
                    'instance'
                ]
            )
            handle.write(
                'SURFACE=%s\n' %
                row[
                    'surface'
                ]
            )
            handle.write(
                'NODE_COUNT=%d\n' %
                row[
                    'node_count'
                ]
            )
            handle.write(
                'ELEMENT_COUNT=%d\n' %
                row[
                    'element_count'
                ]
            )
            handle.write(
                'LOAD_MIDLINE_INTERSECTION_COUNT=%d\n' %
                len(
                    row[
                        'load_intersection'
                    ]
                )
            )
            handle.write(
                'LOAD_MIDLINE_INTERSECTION_LABELS=%s\n' %
                text(
                    row[
                        'load_intersection'
                    ]
                )
            )
            handle.write(
                'FIX_MIDLINE_INTERSECTION_COUNT=%d\n' %
                len(
                    row[
                        'fix_intersection'
                    ]
                )
            )
            handle.write(
                'FIX_MIDLINE_INTERSECTION_LABELS=%s\n' %
                text(
                    row[
                        'fix_intersection'
                    ]
                )
            )
            handle.write(
                'END_SURFACE_%d\n\n' %
                index
            )
    finally:
        handle.close()

    max_load_overlap = 0
    max_fix_overlap = 0
    max_load_name = ''
    max_fix_name = ''

    for row in rows:
        load_count = len(
            row[
                'load_intersection'
            ]
        )
        fix_count = len(
            row[
                'fix_intersection'
            ]
        )

        if load_count > max_load_overlap:
            max_load_overlap = load_count
            max_load_name = (
                row[
                    'source'
                ] +
                ':' +
                row[
                    'instance'
                ] +
                ':' +
                row[
                    'surface'
                ]
            )

        if fix_count > max_fix_overlap:
            max_fix_overlap = fix_count
            max_fix_name = (
                row[
                    'source'
                ] +
                ':' +
                row[
                    'instance'
                ] +
                ':' +
                row[
                    'surface'
                ]
            )

    print(
        'GS_SURFACE_INTERSECTION_AUDIT='
        'ROWS:%d|MAX_LOAD_OVERLAP:%d|MAX_LOAD_SURFACE:%s|'
        'MAX_FIX_OVERLAP:%d|MAX_FIX_SURFACE:%s|PATH:%s|PASS:YES' % (
            len(
                rows
            ),
            max_load_overlap,
            max_load_name,
            max_fix_overlap,
            max_fix_name,
            SURFACE_INTERSECTION_TXT,
        )
    )

    return {
        'rows': rows,
        'max_load_overlap': max_load_overlap,
        'max_load_name': max_load_name,
        'max_fix_overlap': max_fix_overlap,
        'max_fix_name': max_fix_name,
    }


def scan_solver_file(
        path,
        label):

    matches = []

    if not os.path.isfile(
            path):
        return matches

    lines = read_lines(
        path
    )

    for index, raw_line in enumerate(
            lines):
        upper = raw_line.upper()

        if not any(
                token in upper
                for token in
                CONSTRAINT_WARNING_TOKENS):
            continue

        start = max(
            0,
            index -
            2,
        )
        end = min(
            len(
                lines
            ),
            index +
            4,
        )
        neighborhood = tuple(
            (
                line_number + 1,
                lines[
                    line_number
                ].rstrip(
                    '\r\n'
                ),
            )
            for line_number in range(
                start,
                end
            )
        )
        matches.append(
            {
                'source': label,
                'match_line': index + 1,
                'neighborhood': neighborhood,
            }
        )

    return matches


def write_solver_warning_extract():
    set_context(
        'WRITE_SOLVER_WARNING_EXTRACT',
        SOLVER_WARNING_TXT,
    )

    matches = []
    matches.extend(
        scan_solver_file(
            DAT_PATH,
            'DAT',
        )
    )
    matches.extend(
        scan_solver_file(
            MSG_PATH,
            'MSG',
        )
    )

    handle = open(
        SOLVER_WARNING_TXT,
        'w',
    )

    try:
        handle.write(
            'DAT_PRESENT=%s\n' % (
                'YES'
                if os.path.isfile(
                    DAT_PATH
                )
                else 'NO'
            )
        )
        handle.write(
            'MSG_PRESENT=%s\n' % (
                'YES'
                if os.path.isfile(
                    MSG_PATH
                )
                else 'NO'
            )
        )
        handle.write(
            'MATCH_COUNT=%d\n\n' %
            len(
                matches
            )
        )

        for index, match in enumerate(
                matches,
                1):
            handle.write(
                'BEGIN_MATCH_%d\n' %
                index
            )
            handle.write(
                'SOURCE=%s\n' %
                match[
                    'source'
                ]
            )
            handle.write(
                'MATCH_LINE=%d\n' %
                match[
                    'match_line'
                ]
            )

            for line_number, line in match[
                    'neighborhood']:
                handle.write(
                    '%06d: %s\n' % (
                        line_number,
                        line,
                    )
                )

            handle.write(
                'END_MATCH_%d\n\n' %
                index
            )
    finally:
        handle.close()

    print(
        'SOLVER_CONSTRAINT_WARNING_SCAN='
        'DAT_PRESENT:%s|MSG_PRESENT:%s|MATCHES:%d|'
        'PATH:%s|PASS:YES' % (
            (
                'YES'
                if os.path.isfile(
                    DAT_PATH
                )
                else 'NO'
            ),
            (
                'YES'
                if os.path.isfile(
                    MSG_PATH
                )
                else 'NO'
            ),
            len(
                matches
            ),
            SOLVER_WARNING_TXT,
        )
    )

    return matches


def classify(
        vector_result,
        intersection_result,
        solver_matches):

    rp_mag = vector_result[
        'load_rp'
    ][
        'magnitude'
    ]
    midline_mag = vector_result[
        'load_midline'
    ][
        'mean_magnitude'
    ]
    vector_ratio = (
        midline_mag /
        max(
            rp_mag,
            1.0e-30,
        )
    )

    if vector_ratio > 0.9:
        return (
            'LOAD_MIDLINE_FOLLOWS_RP_IN_FULL_VECTOR_'
            'PRIOR_U3_ONLY_DIAGNOSIS_WAS_DIRECTIONALLY_INCOMPLETE'
        )

    if (
            intersection_result[
                'max_load_overlap'
            ] > 0 and
            len(
                solver_matches
            ) > 0):
        return (
            'HIGH_CONFIDENCE_COMPETING_CONSTRAINT_OR_TIE_OVERLAP_'
            'SUPPRESSES_EFFECTIVE_LOAD_COUPLING'
        )

    if intersection_result[
            'max_load_overlap'
        ] > 0:
        return (
            'GEOMETRIC_CONSTRAINT_OVERLAP_CONFIRMED_'
            'SOLVER_WARNING_TEXT_REQUIRES_MANUAL_REVIEW'
        )

    if len(
            solver_matches
        ) > 0:
        return (
            'SOLVER_CONSTRAINT_WARNING_PRESENT_'
            'BUT_SURFACE_INTERSECTION_NOT_RESOLVED'
        )

    return (
        'COUPLING_NOT_EFFECTIVE_WITHOUT_RESOLVED_OVERLAP_'
        'REQUIRES_EXACT_TRANSFORM_AND_CONSTRAINT_GRAPH_REVIEW'
    )


def write_summary(
        vector_result,
        intersection_result,
        solver_matches):

    set_context(
        'WRITE_SUMMARY',
        SUMMARY_TXT,
    )

    decision = classify(
        vector_result,
        intersection_result,
        solver_matches,
    )

    rp_mag = vector_result[
        'load_rp'
    ][
        'magnitude'
    ]
    midline_mag = vector_result[
        'load_midline'
    ][
        'mean_magnitude'
    ]
    ratio = (
        midline_mag /
        max(
            rp_mag,
            1.0e-30,
        )
    )

    handle = open(
        SUMMARY_TXT,
        'w',
    )

    try:
        handle.write(
            'UCFT_V3R2_R39_REV41D1_CONSTRAINT_AUDIT\n'
        )
        handle.write(
            'SOURCE_JOB=%s\n' %
            JOB_NAME
        )
        handle.write(
            'CANONICAL_SHA256=%s\n' %
            EXPECTED_CANONICAL_SHA256
        )
        handle.write(
            'LOAD_RP_FINAL_VECTOR=%s\n' %
            text(
                vector_result[
                    'load_rp'
                ][
                    'mean_vector'
                ]
            )
        )
        handle.write(
            'LOAD_RP_FINAL_MAGNITUDE=%0.16g\n' %
            rp_mag
        )
        handle.write(
            'LOAD_MIDLINE_FINAL_MEAN_VECTOR=%s\n' %
            text(
                vector_result[
                    'load_midline'
                ][
                    'mean_vector'
                ]
            )
        )
        handle.write(
            'LOAD_MIDLINE_FINAL_MEAN_MAGNITUDE=%0.16g\n' %
            midline_mag
        )
        handle.write(
            'LOAD_MIDLINE_TO_RP_VECTOR_MAGNITUDE_RATIO=%0.16g\n' %
            ratio
        )
        handle.write(
            'MAX_LOAD_MIDLINE_SURFACE_OVERLAP=%d\n' %
            intersection_result[
                'max_load_overlap'
            ]
        )
        handle.write(
            'MAX_LOAD_MIDLINE_OVERLAP_SURFACE=%s\n' %
            intersection_result[
                'max_load_name'
            ]
        )
        handle.write(
            'MAX_FIX_MIDLINE_SURFACE_OVERLAP=%d\n' %
            intersection_result[
                'max_fix_overlap'
            ]
        )
        handle.write(
            'MAX_FIX_MIDLINE_OVERLAP_SURFACE=%s\n' %
            intersection_result[
                'max_fix_name'
            ]
        )
        handle.write(
            'SOLVER_CONSTRAINT_WARNING_MATCH_COUNT=%d\n' %
            len(
                solver_matches
            )
        )
        handle.write(
            'REV41D1_CLASSIFICATION=%s\n' %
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
        'REV41D1_CLASSIFICATION=%s' %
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
        VECTOR_TXT,
        CANONICAL_CONSTRAINT_TXT,
        SURFACE_INTERSECTION_TXT,
        SOLVER_WARNING_TXT,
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
            'SOURCE_JOB=%s\n' %
            JOB_NAME
        )
        handle.write(
            'SOURCE_ODB_SIZE=%d\n' %
            EXPECTED_ODB_SIZE
        )
        handle.write(
            'SOURCE_CANONICAL_SHA256=%s\n' %
            EXPECTED_CANONICAL_SHA256
        )
        handle.write(
            'ODB_READ_ONLY=YES\n'
        )
        handle.write(
            'CANONICAL_READ_ONLY=YES\n'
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
        'UCFT_V3R2_R39_CONSTRAINT_OVERLAP_AND_VECTOR_MOTION_'
        'READ_ONLY_AUDIT_REV41D1_BEGIN'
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
        'ODB_PATH=%s' %
        ODB_PATH
    )
    print(
        'CANONICAL_PATH=%s' %
        CANONICAL_PATH
    )
    print(
        'DAT_PATH=%s' %
        DAT_PATH
    )
    print(
        'MSG_PATH=%s' %
        MSG_PATH
    )
    print(
        'RUN_DIRECTORY=%s' %
        RUN_DIRECTORY
    )
    print(
        'ODB_READ_ONLY=YES'
    )
    print(
        'CANONICAL_READ_ONLY=YES'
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
        write_canonical_constraint_blocks(
            lines
        )
        step = open_odb()
        vector_result = write_vector_motion_audit(
            ODB_OBJECT,
            step,
        )
        intersection_result = (
            write_surface_intersections(
                ODB_OBJECT,
                vector_result,
            )
        )
        solver_matches = (
            write_solver_warning_extract()
        )
        write_summary(
            vector_result,
            intersection_result,
            solver_matches,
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
            'UCFT_V3R2_R39_CONSTRAINT_AUDIT_REV41D1=PASS'
        )
        print(
            'RUN_DIRECTORY=%s' %
            RUN_DIRECTORY
        )
        print(
            'VECTOR_TXT=%s' %
            VECTOR_TXT
        )
        print(
            'CANONICAL_CONSTRAINT_TXT=%s' %
            CANONICAL_CONSTRAINT_TXT
        )
        print(
            'SURFACE_INTERSECTION_TXT=%s' %
            SURFACE_INTERSECTION_TXT
        )
        print(
            'SOLVER_WARNING_TXT=%s' %
            SOLVER_WARNING_TXT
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
            'NEXT_STEP=DEFINE_EXACT_REPAIR_ONLY_AFTER_'
            'VECTOR_AND_CONSTRAINT_OVERLAP_CLASSIFICATION'
        )
    else:
        print(
            'UCFT_V3R2_R39_CONSTRAINT_AUDIT_REV41D1=FAILED_SAFE'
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
        'ODB_MODIFIED=NO'
    )
    print(
        'CANONICAL_MODIFIED=NO'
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

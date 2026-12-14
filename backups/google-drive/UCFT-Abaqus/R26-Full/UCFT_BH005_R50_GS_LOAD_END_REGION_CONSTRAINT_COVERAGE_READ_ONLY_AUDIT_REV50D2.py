# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from odbAccess import openOdb
import ast
import csv
import hashlib
import math
import os
import traceback


SCRIPT_NAME = (
    'UCFT_BH005_R50_GS_LOAD_END_REGION_CONSTRAINT_COVERAGE_'
    'READ_ONLY_AUDIT_REV50D2.py'
)
SCRIPT_REVISION = 502
SCRIPT_BUILD_MARKER = (
    'UCFT_R50D1_GS_LOAD_BOTTOM_CENTRAL_STRIP_'
    'TIE_COUPLING_BC_SURFACE_SET_FREE_EDGE_READ_ONLY_AUDIT'
)

WORK_DIR = r'C:\03SCI\abaqus-UCFT test'
CAE_PATH = os.path.join(
    WORK_DIR,
    'GS_boundary_B_OVER_H_AR2_BASIC_RP_ALL6_TRUNCVERIFY_R50.cae',
)
MODEL_NAME = 'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_R50'
JOB_NAME = 'UCFT_BH_005_AR2_EDGE_RP_ALL6_TRUNC_R50'
ODB_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.odb',
)
STA_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.sta',
)
DAT_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.dat',
)
MSG_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.msg',
)

ERROR_SET_REQUEST = 'ERRNODEEXCESSROTATION-STEP1'
GS_LOAD_INSTANCE = 'GS_LOAD-1'
GS_FIX_INSTANCE = 'GS_FIX-1'
STEEL_INSTANCE = 'C-S-SHELL-1'
CORE_INSTANCE = 'C-C-1'

LOAD_GS_SET = 'SET_GS_LOAD_MIDLINE_R49R1'
FIX_GS_SET = 'SET_GS_FIX_MIDLINE_R49R1'
LOAD_RP_SET = 'RP_LOAD_GS_R49R1'
FIX_RP_SET = 'RP_FIX_GS_R49R1'
CORE_LOAD_SET = 'SET_CORE_LOAD_END_R50'
CORE_FIX_SET = 'SET_CORE_FIX_END_R50'

LOAD_COUPLING_NAME = 'COUP_RP_LOAD_TO_GS_NODE_REGION_R49R1'
FIX_COUPLING_NAME = 'COUP_RP_FIX_TO_GS_NODE_REGION_R49R1'

REPORT_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R50D2_GS_LOAD_END_REGION_CONSTRAINT_'
    'COVERAGE_REPORT.txt',
)
NODE_CSV_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R50D2_GS_LOAD_END_REGION_NODE_COVERAGE.csv',
)
CONSTRAINT_CSV_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R50D2_CONSTRAINT_REGION_INTERSECTIONS.csv',
)
EVIDENCE_PATH = os.path.join(
    WORK_DIR,
    'UCFT_BH005_R50D2.evidence.sha256.txt',
)

READ_ONLY_AUDIT = True
MODEL_MODIFICATION_AUTHORIZED = False
JOB_ACTION_AUTHORIZED = False
MDB_SAVE_AUTHORIZED = False
DIRECT_INPUT_EDIT = False
KEYWORD_EDIT_PERFORMED = False

COORDINATE_ROUND_DIGITS = 9
MAX_REPOSITORY_REGION_SCAN = 1000000

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'


class ControlledAuditError(Exception):
    pass


def as_text(value):
    try:
        unicode_type = unicode
    except NameError:
        unicode_type = str

    try:
        if isinstance(
                value,
                unicode_type):
            return value.encode(
                'utf-8'
            )

        return str(
            value
        )
    except Exception:
        try:
            return repr(
                value
            )
        except Exception:
            return '<UNPRINTABLE>'


def fail(message):
    raise ControlledAuditError(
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


def repo_keys(repository):
    values = list(
        repository.keys()
    )
    values.sort()
    return tuple(
        values
    )


def norm_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(
                path
            )
        )
    )


def read_text(path):
    handle = open(
        path,
        'r',
    )
    try:
        return handle.read()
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


def file_identity(path):
    if not os.path.isfile(
            path):
        return {
            'present': False,
            'size': -1,
            'mtime': -1.0,
            'sha256': 'ABSENT',
        }

    return {
        'present': True,
        'size': os.path.getsize(
            path
        ),
        'mtime': os.path.getmtime(
            path
        ),
        'sha256': sha256_file(
            path
        ),
    }


def source_guard():
    set_context(
        'SOURCE_GUARD',
        SCRIPT_NAME,
    )

    script_file = os.path.join(
        WORK_DIR,
        SCRIPT_NAME,
    )

    require(
        os.path.isfile(
            script_file
        ),
        'SCRIPT_NOT_FOUND:%s' %
        script_file,
    )

    tree = ast.parse(
        read_text(
            script_file
        ),
        filename=script_file,
    )

    forbidden_calls = (
        'Job',
        'JobFromInputFile',
        'submit',
        'waitForCompletion',
        'save',
        'saveAs',
        'openMdb',
        'writeInput',
        'Model',
        'ReferencePoint',
        'Set',
        'Surface',
        'Coupling',
        'Tie',
        'DisplacementBC',
        'VelocityBC',
        'setValues',
        'setValuesInStep',
        'delete',
        'regenerate',
        'seedPart',
        'generateMesh',
    )
    forbidden_attribute = (
        'keyword' +
        'Block'
    )

    bad_calls = []
    bad_attributes = []

    for node in ast.walk(
            tree):
        if isinstance(
                node,
                ast.Call):
            name = None

            if isinstance(
                    node.func,
                    ast.Name):
                name = node.func.id
            elif isinstance(
                    node.func,
                    ast.Attribute):
                name = node.func.attr

            if name in forbidden_calls:
                bad_calls.append(
                    (
                        int(
                            getattr(
                                node,
                                'lineno',
                                -1,
                            )
                        ),
                        name,
                    )
                )

        if (
                isinstance(
                    node,
                    ast.Attribute
                ) and
                node.attr ==
                forbidden_attribute):
            bad_attributes.append(
                int(
                    getattr(
                        node,
                        'lineno',
                        -1,
                    )
                )
            )

    require(
        len(
            bad_calls
        ) == 0,
        'MUTATING_OR_JOB_CALLS_PRESENT:%s' %
        as_text(
            bad_calls
        ),
    )
    require(
        len(
            bad_attributes
        ) == 0,
        'KEYWORD_ACCESS_PRESENT:%s' %
        as_text(
            bad_attributes
        ),
    )

    print(
        'SOURCE_GUARD='
        'AST:PASS|MDB_READ_ONLY_ACCESS:YES|'
        'MODEL_MUTATION_CALLS:0|JOB_ACTION_CALLS:0|'
        'KEYWORD_ACCESS:0|PASS:YES'
    )


def coordinate_tuple(coordinates):
    require(
        len(
            coordinates
        ) >= 3,
        'COORDINATE_LENGTH_BELOW_3',
    )

    return (
        round(
            float(
                coordinates[
                    0
                ]
            ),
            COORDINATE_ROUND_DIGITS,
        ),
        round(
            float(
                coordinates[
                    1
                ]
            ),
            COORDINATE_ROUND_DIGITS,
        ),
        round(
            float(
                coordinates[
                    2
                ]
            ),
            COORDINATE_ROUND_DIGITS,
        ),
    )


def node_key(
        instance_name,
        label):

    return (
        as_text(
            instance_name
        ).upper(),
        int(
            label
        ),
    )


def iter_nested_objects(value):
    if value is None:
        return

    if (
            hasattr(
                value,
                'label'
            ) and
            (
                hasattr(
                    value,
                    'coordinates'
                ) or
                hasattr(
                    value,
                    'connectivity'
                )
            )):
        yield value
        return

    try:
        count = len(
            value
        )
    except Exception:
        return

    for index in range(
            count):
        item = value[
            index
        ]

        if (
                hasattr(
                    item,
                    'label'
                ) and
                (
                    hasattr(
                        item,
                        'coordinates'
                    ) or
                    hasattr(
                        item,
                        'connectivity'
                    )
                )):
            yield item
        else:
            for nested in iter_nested_objects(
                    item):
                yield nested


def build_cae_node_indexes(root_assembly):
    set_context(
        'BUILD_CAE_NODE_INDEXES',
        MODEL_NAME,
    )

    by_instance_label = {}
    by_label_coordinate = {}
    instance_node_counts = {}

    for instance_name in repo_keys(
            root_assembly.instances):
        instance = root_assembly.instances[
            instance_name
        ]
        instance_node_counts[
            instance_name
        ] = len(
            instance.nodes
        )

        for index in range(
                len(
                    instance.nodes
                )):
            node = instance.nodes[
                index
            ]
            key = node_key(
                instance_name,
                node.label,
            )
            by_instance_label[
                key
            ] = node

            coordinate_key = (
                int(
                    node.label
                ),
            ) + coordinate_tuple(
                node.coordinates
            )

            if coordinate_key not in by_label_coordinate:
                by_label_coordinate[
                    coordinate_key
                ] = []

            by_label_coordinate[
                coordinate_key
            ].append(
                key
            )

    print(
        'CAE_NODE_INDEX='
        'INSTANCES:%d|NODE_KEYS:%d|PASS:YES' % (
            len(
                instance_node_counts
            ),
            len(
                by_instance_label
            ),
        )
    )

    return (
        by_instance_label,
        by_label_coordinate,
        instance_node_counts,
    )


def resolve_object_instance_name(
        object_value,
        by_label_coordinate):

    direct = getattr(
        object_value,
        'instanceName',
        None,
    )

    if direct:
        return as_text(
            direct
        )

    if not hasattr(
            object_value,
            'coordinates'):
        return None

    coordinate_key = (
        int(
            object_value.label
        ),
    ) + coordinate_tuple(
        object_value.coordinates
    )
    candidates = by_label_coordinate.get(
        coordinate_key,
        []
    )

    if len(
            candidates
    ) == 1:
        return candidates[
            0
        ][
            0
        ]

    return None


def collect_region_node_keys(
        region,
        by_label_coordinate,
        root_assembly):

    keys = set()
    scanned = 0

    if region is None:
        return keys

    if hasattr(
            region,
            'nodes'):
        for node in iter_nested_objects(
                region.nodes):
            scanned += 1
            require(
                scanned <=
                MAX_REPOSITORY_REGION_SCAN,
                'REGION_NODE_SCAN_LIMIT_EXCEEDED',
            )

            instance_name = resolve_object_instance_name(
                node,
                by_label_coordinate,
            )

            if instance_name is not None:
                keys.add(
                    node_key(
                        instance_name,
                        node.label,
                    )
                )

    if hasattr(
            region,
            'elements'):
        for element in iter_nested_objects(
                region.elements):
            scanned += 1
            require(
                scanned <=
                MAX_REPOSITORY_REGION_SCAN,
                'REGION_ELEMENT_SCAN_LIMIT_EXCEEDED',
            )

            instance_name = getattr(
                element,
                'instanceName',
                None,
            )

            if instance_name is None:
                continue

            instance_name = as_text(
                instance_name
            )
            connectivity = element.connectivity

            for connectivity_index in range(
                    len(
                        connectivity)):
                keys.add(
                    node_key(
                        instance_name,
                        connectivity[
                            connectivity_index
                        ],
                    )
                )

    return keys


def collect_odb_error_nodes():
    set_context(
        'READ_ODB_ERROR_SET',
        ODB_PATH,
    )

    odb = openOdb(
        path=ODB_PATH,
        readOnly=True,
    )

    try:
        root = odb.rootAssembly
        set_keys = repo_keys(
            root.nodeSets
        )

        requested_upper = ERROR_SET_REQUEST.upper()
        matches = []

        for key in set_keys:
            if key.upper() == requested_upper:
                matches.append(
                    key
                )

        require(
            len(
                matches
            ) == 1,
            (
                'ERROR_SET_RESOLUTION_FAILED:'
                'REQUESTED=%s|MATCHES=%s' % (
                    ERROR_SET_REQUEST,
                    as_text(
                        matches
                    ),
                )
            ),
        )

        error_set = root.nodeSets[
            matches[
                0
            ]
        ]
        records = []

        for node in iter_nested_objects(
                error_set.nodes):
            instance_name = getattr(
                node,
                'instanceName',
                None,
            )

            if instance_name is None:
                # The R50 audit has already proven localization to
                # GS_LOAD-1. Use that only as a guarded fallback.
                instance_name = GS_LOAD_INSTANCE

            coordinates = coordinate_tuple(
                node.coordinates
            )
            records.append(
                {
                    'instance': as_text(
                        instance_name
                    ),
                    'label': int(
                        node.label
                    ),
                    'x': coordinates[
                        0
                    ],
                    'y': coordinates[
                        1
                    ],
                    'z': coordinates[
                        2
                    ],
                }
            )

        require(
            len(
                records
            ) == 8,
            (
                'R50_ERROR_NODE_COUNT_CHANGED:'
                'EXPECTED=8|ACTUAL=%d' %
                len(
                    records
                )
            ),
        )

        for record in records:
            require(
                record[
                    'instance'
                ].upper() ==
                GS_LOAD_INSTANCE,
                (
                    'R50_ERROR_NODE_INSTANCE_CHANGED:%s' %
                    as_text(
                        record
                    )
                ),
            )

        final_time = -1.0

        if len(
                odb.steps
            ) > 0:
            last_step_name = repo_keys(
                odb.steps
            )[
                -1
            ]
            step = odb.steps[
                last_step_name
            ]

            if len(
                    step.frames) > 0:
                final_time = float(
                    step.frames[
                        -1
                    ].frameValue
                )

        print(
            'ODB_ERROR_SET='
            'COUNT:%d|INSTANCE:%s|FINAL_TIME:%0.16g|PASS:YES' % (
                len(
                    records
                ),
                GS_LOAD_INSTANCE,
                final_time,
            )
        )

        return records, final_time

    finally:
        odb.close()


def repository_intersections(
        repository,
        repository_label,
        error_keys,
        by_label_coordinate,
        root_assembly):

    results = []

    for name in repo_keys(
            repository):
        region = repository[
            name
        ]
        region_keys = collect_region_node_keys(
            region,
            by_label_coordinate,
            root_assembly,
        )
        intersection = sorted(
            error_keys.intersection(
                region_keys
            )
        )

        if len(
                intersection
            ) > 0:
            results.append(
                {
                    'repository': repository_label,
                    'name': name,
                    'intersection_count': len(
                        intersection
                    ),
                    'error_keys': intersection,
                    'region_node_count': len(
                        region_keys
                    ),
                }
            )

    return results


def constraint_region_audit(
        model,
        error_keys,
        by_label_coordinate,
        root_assembly):

    results = []
    relevant_results = []
    region_attributes = (
        'surface',
        'controlPoint',
        'master',
        'slave',
        'main',
        'secondary',
    )

    for constraint_name in repo_keys(
            model.constraints):
        constraint = model.constraints[
            constraint_name
        ]
        constraint_type = (
            constraint.__class__.__name__
        )

        for attribute_name in region_attributes:
            if not hasattr(
                    constraint,
                    attribute_name):
                continue

            region = getattr(
                constraint,
                attribute_name
            )
            region_keys = collect_region_node_keys(
                region,
                by_label_coordinate,
                root_assembly,
            )
            intersection = sorted(
                error_keys.intersection(
                    region_keys
                )
            )

            row = {
                'constraint': constraint_name,
                'constraint_type': constraint_type,
                'region_role': attribute_name,
                'region_node_count': len(
                    region_keys
                ),
                'intersection_count': len(
                    intersection
                ),
                'error_keys': intersection,
            }
            results.append(
                row
            )

            if (
                    len(
                        intersection
                    ) > 0 or
                    constraint_name in (
                        LOAD_COUPLING_NAME,
                        FIX_COUPLING_NAME
                    ) or
                    constraint_type.upper() ==
                    'TIE'):
                relevant_results.append(
                    row
                )

    return results, relevant_results


def boundary_condition_region_audit(
        model,
        error_keys,
        by_label_coordinate,
        root_assembly):

    results = []

    for bc_name in repo_keys(
            model.boundaryConditions):
        bc = model.boundaryConditions[
            bc_name
        ]

        if not hasattr(
                bc,
                'region'):
            continue

        region_keys = collect_region_node_keys(
            bc.region,
            by_label_coordinate,
            root_assembly,
        )
        intersection = sorted(
            error_keys.intersection(
                region_keys
            )
        )

        results.append(
            {
                'boundary_condition': bc_name,
                'bc_type': bc.__class__.__name__,
                'region_node_count': len(
                    region_keys
                ),
                'intersection_count': len(
                    intersection
                ),
                'error_keys': intersection,
            }
        )

    return results


def element_edge_audit(
        instance,
        error_labels):

    edge_counts = {}
    connected_elements = {}
    element_types = {}

    for error_label in error_labels:
        connected_elements[
            error_label
        ] = []
        element_types[
            error_label
        ] = {}

    for element_index in range(
            len(
                instance.elements)):
        element = instance.elements[
            element_index
        ]
        connectivity = tuple(
            int(
                label
            )
            for label in element.connectivity
        )
        count = len(
            connectivity
        )

        if count < 2:
            continue

        element_type = as_text(
            element.type
        )

        for error_label in error_labels:
            if error_label in connectivity:
                connected_elements[
                    error_label
                ].append(
                    int(
                        element.label
                    )
                )

                if element_type not in element_types[
                        error_label]:
                    element_types[
                        error_label
                    ][
                        element_type
                    ] = 0

                element_types[
                    error_label
                ][
                    element_type
                ] += 1

        if count == 3:
            edge_indices = (
                (0, 1),
                (1, 2),
                (2, 0),
            )
        else:
            edge_indices = (
                (0, 1),
                (1, 2),
                (2, 3),
                (3, 0),
            )

        for first_index, second_index in edge_indices:
            first = connectivity[
                first_index
            ]
            second = connectivity[
                second_index
            ]

            if first <= second:
                edge = (
                    first,
                    second,
                )
            else:
                edge = (
                    second,
                    first,
                )

            if edge not in edge_counts:
                edge_counts[
                    edge
                ] = 0

            edge_counts[
                edge
            ] += 1

    free_edges_by_node = {}

    for error_label in error_labels:
        free_edges_by_node[
            error_label
        ] = []

    for edge, count in edge_counts.items():
        if count != 1:
            continue

        for error_label in error_labels:
            if error_label in edge:
                free_edges_by_node[
                    error_label
                ].append(
                    edge
                )

    return (
        connected_elements,
        element_types,
        free_edges_by_node,
    )


def nearest_distance_to_set(
        target_node,
        set_region):

    minimum = None

    for set_node in iter_nested_objects(
            set_region.nodes):
        dx = (
            float(
                target_node.coordinates[
                    0
                ]
            ) -
            float(
                set_node.coordinates[
                    0
                ]
            )
        )
        dy = (
            float(
                target_node.coordinates[
                    1
                ]
            ) -
            float(
                set_node.coordinates[
                    1
                ]
            )
        )
        dz = (
            float(
                target_node.coordinates[
                    2
                ]
            ) -
            float(
                set_node.coordinates[
                    2
                ]
            )
        )
        distance = math.sqrt(
            dx * dx +
            dy * dy +
            dz * dz
        )

        if (
                minimum is None or
                distance <
                minimum):
            minimum = distance

    return minimum


def classify_coverage(
        node_record,
        constraint_rows,
        bc_rows,
        set_rows,
        surface_rows,
        free_edges):

    key = node_key(
        node_record[
            'instance'
        ],
        node_record[
            'label'
        ],
    )

    tie_roles = []
    coupling_roles = []
    other_constraint_roles = []
    bc_names = []
    set_names = []
    surface_names = []

    for row in constraint_rows:
        if key not in row[
                'error_keys']:
            continue

        role_text = (
            row[
                'constraint'
            ] +
            ':' +
            row[
                'region_role'
            ]
        )
        type_upper = row[
            'constraint_type'
        ].upper()

        if type_upper == 'TIE':
            tie_roles.append(
                role_text
            )
        elif type_upper == 'COUPLING':
            coupling_roles.append(
                role_text
            )
        else:
            other_constraint_roles.append(
                role_text
            )

    for row in bc_rows:
        if key in row[
                'error_keys']:
            bc_names.append(
                row[
                    'boundary_condition'
                ]
            )

    for row in set_rows:
        if key in row[
                'error_keys']:
            set_names.append(
                row[
                    'name'
                ]
            )

    for row in surface_rows:
        if key in row[
                'error_keys']:
            surface_names.append(
                row[
                    'name'
                ]
            )

    free_edge_count = len(
        free_edges.get(
            node_record[
                'label'
            ],
            []
        )
    )

    if (
            len(
                tie_roles
            ) == 0 and
            len(
                coupling_roles
            ) == 0 and
            len(
                other_constraint_roles
            ) == 0 and
            len(
                bc_names
            ) == 0 and
            free_edge_count > 0):
        coverage_class = (
            'UNCONSTRAINED_FREE_EDGE_NODE'
        )
    elif (
            len(
                tie_roles
            ) == 0 and
            len(
                coupling_roles
            ) == 0 and
            free_edge_count > 0):
        coverage_class = (
            'FREE_EDGE_WITHOUT_TIE_OR_COUPLING'
        )
    elif (
            len(
                tie_roles
            ) > 0 and
            len(
                coupling_roles
            ) > 0):
        coverage_class = (
            'TIE_AND_COUPLING_OVERLAP'
        )
    elif len(
            tie_roles) > 0:
        coverage_class = (
            'TIE_COVERED'
        )
    elif len(
            coupling_roles) > 0:
        coverage_class = (
            'COUPLING_COVERED'
        )
    else:
        coverage_class = (
            'OTHER_OR_PARTIAL_COVERAGE'
        )

    return {
        'tie_roles': tuple(
            sorted(
                tie_roles
            )
        ),
        'coupling_roles': tuple(
            sorted(
                coupling_roles
            )
        ),
        'other_constraint_roles': tuple(
            sorted(
                other_constraint_roles
            )
        ),
        'bc_names': tuple(
            sorted(
                bc_names
            )
        ),
        'set_names': tuple(
            sorted(
                set_names
            )
        ),
        'surface_names': tuple(
            sorted(
                surface_names
            )
        ),
        'free_edge_count': free_edge_count,
        'coverage_class': coverage_class,
    }


def write_outputs(
        node_rows,
        constraint_rows,
        relevant_constraint_rows,
        bc_rows,
        set_rows,
        surface_rows,
        source_identities_before,
        final_time,
        overall_class):

    set_context(
        'WRITE_OUTPUTS',
        REPORT_PATH,
    )

    for path in (
            REPORT_PATH,
            NODE_CSV_PATH,
            CONSTRAINT_CSV_PATH,
            EVIDENCE_PATH):
        require(
            not os.path.exists(
                path
            ),
            'OUTPUT_ALREADY_EXISTS:%s' %
            path,
        )

    node_handle = open(
        NODE_CSV_PATH,
        'wb',
    )

    try:
        fieldnames = (
            'instance',
            'label',
            'x',
            'y',
            'z',
            'connected_element_count',
            'connected_element_labels',
            'connected_element_types',
            'free_edge_count',
            'free_edges',
            'nearest_load_midline_distance',
            'tie_roles',
            'coupling_roles',
            'other_constraint_roles',
            'bc_names',
            'set_names',
            'surface_names',
            'coverage_class',
        )
        writer = csv.DictWriter(
            node_handle,
            fieldnames=fieldnames,
        )
        writer.writeheader()

        for row in node_rows:
            writer.writerow(
                row
            )
    finally:
        node_handle.close()

    constraint_handle = open(
        CONSTRAINT_CSV_PATH,
        'wb',
    )

    try:
        fieldnames = (
            'constraint',
            'constraint_type',
            'region_role',
            'region_node_count',
            'intersection_count',
            'error_keys',
        )
        writer = csv.DictWriter(
            constraint_handle,
            fieldnames=fieldnames,
        )
        writer.writeheader()

        for row in relevant_constraint_rows:
            writer.writerow(
                row
            )
    finally:
        constraint_handle.close()

    report = open(
        REPORT_PATH,
        'w',
    )

    try:
        report.write(
            'UCFT_BH005_R50D2_GS_LOAD_END_REGION_CONSTRAINT_'
            'COVERAGE_REPORT\n'
        )
        report.write(
            'CAE_PATH=%s\n' %
            CAE_PATH
        )
        report.write(
            'MODEL_NAME=%s\n' %
            MODEL_NAME
        )
        report.write(
            'ODB_PATH=%s\n' %
            ODB_PATH
        )
        report.write(
            'FINAL_FRAME_TIME=%0.16g\n' %
            final_time
        )
        report.write(
            'ERROR_NODE_COUNT=%d\n' %
            len(
                node_rows
            )
        )
        report.write(
            'OVERALL_COVERAGE_CLASS=%s\n' %
            overall_class
        )
        report.write(
            'NODE_ROWS=%s\n' %
            as_text(
                node_rows
            )
        )
        report.write(
            'RELEVANT_CONSTRAINT_ROWS=%s\n' %
            as_text(
                relevant_constraint_rows
            )
        )
        report.write(
            'BOUNDARY_CONDITION_ROWS=%s\n' %
            as_text(
                bc_rows
            )
        )
        report.write(
            'CONTAINING_ASSEMBLY_SETS=%s\n' %
            as_text(
                set_rows
            )
        )
        report.write(
            'CONTAINING_ASSEMBLY_SURFACES=%s\n' %
            as_text(
                surface_rows
            )
        )
        report.write(
            'ROOT_CAUSE_FULLY_PROVEN=NO\n'
        )
        report.write(
            'NEXT_DECISION=PATCH_ONLY_IF_ERROR_NODES_ARE_'
            'PROVEN_UNCOVERED_OR_OVERLAPPED\n'
        )
    finally:
        report.close()

    source_identities_after = {}

    for path in source_identities_before:
        source_identities_after[
            path
        ] = file_identity(
            path
        )

    for path in source_identities_before:
        require(
            source_identities_before[
                path
            ] ==
            source_identities_after[
                path
            ],
            (
                'SOURCE_FILE_IDENTITY_CHANGED:'
                'PATH=%s|BEFORE=%s|AFTER=%s' % (
                    path,
                    as_text(
                        source_identities_before[
                            path
                        ]
                    ),
                    as_text(
                        source_identities_after[
                            path
                        ]
                    ),
                )
            ),
        )

    evidence = open(
        EVIDENCE_PATH,
        'w',
    )

    try:
        evidence.write(
            'SCRIPT_NAME=%s\n' %
            SCRIPT_NAME
        )

        for path in source_identities_after:
            identity = source_identities_after[
                path
            ]
            evidence.write(
                'SOURCE=%s|PRESENT=%s|SIZE=%d|MTIME=%s|SHA256=%s\n' % (
                    path,
                    (
                        'YES'
                        if identity[
                            'present'
                        ]
                        else 'NO'
                    ),
                    identity[
                        'size'
                    ],
                    as_text(
                        identity[
                            'mtime'
                        ]
                    ),
                    identity[
                        'sha256'
                    ],
                )
            )

        for path in (
                REPORT_PATH,
                NODE_CSV_PATH,
                CONSTRAINT_CSV_PATH):
            evidence.write(
                'OUTPUT=%s|SIZE=%d|SHA256=%s\n' % (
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
        evidence.close()

    print(
        'AUDIT_OUTPUT_WRITE='
        'REPORT:%s|NODE_CSV:%s|CONSTRAINT_CSV:%s|'
        'EVIDENCE:%s|PASS:YES' % (
            REPORT_PATH,
            NODE_CSV_PATH,
            CONSTRAINT_CSV_PATH,
            EVIDENCE_PATH,
        )
    )


def header():
    print(
        'UCFT_BH005_R50_GS_LOAD_END_REGION_CONSTRAINT_COVERAGE_'
        'READ_ONLY_AUDIT_REV50D2_BEGIN'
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
        'CAE_PATH=%s' %
        CAE_PATH
    )
    print(
        'MODEL_NAME=%s' %
        MODEL_NAME
    )
    print(
        'ODB_PATH=%s' %
        ODB_PATH
    )
    print(
        'READ_ONLY_AUDIT=YES'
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
    print(
        'DIRECT_INP_EDIT=NO'
    )
    print(
        'KEYWORD_EDIT_PERFORMED=NO'
    )
    print(
        'R50D1_ERROR_REGION='
        'GS_LOAD_ONLY|Y_MINUS_25|Z_ZERO|X_MINUS100_TO100'
    )
    print(
        'R50D1_LOAD_MIDLINE_INTERSECTION=0'
    )
    print(
        'R50D1_UR1_DOMINANCE_RATIO=289.436'
    )
    print(
        'ROOT_CAUSE_PREDECLARED=NO'
    )


def main():
    header()
    passed = False

    try:
        source_guard()

        set_context(
            'PREFLIGHT',
            MODEL_NAME,
        )

        require(
            os.path.isdir(
                WORK_DIR
            ),
            'WORK_DIR_NOT_FOUND:%s' %
            WORK_DIR,
        )
        require(
            os.path.isfile(
                CAE_PATH
            ),
            'CAE_FILE_NOT_FOUND:%s' %
            CAE_PATH,
        )
        require(
            os.path.isfile(
                ODB_PATH
            ),
            'ODB_FILE_NOT_FOUND:%s' %
            ODB_PATH,
        )

        current_mdb_path = getattr(
            mdb,
            'pathName',
            '',
        )
        require(
            norm_path(
                current_mdb_path
            ) ==
            norm_path(
                CAE_PATH
            ),
            (
                'OPEN_MDB_PATH_MISMATCH:'
                'EXPECTED=%s|ACTUAL=%s' % (
                    CAE_PATH,
                    current_mdb_path,
                )
            ),
        )
        require(
            MODEL_NAME in repo_keys(
                mdb.models
            ),
            'MODEL_NOT_FOUND:%s' %
            MODEL_NAME,
        )

        for output_path in (
                REPORT_PATH,
                NODE_CSV_PATH,
                CONSTRAINT_CSV_PATH,
                EVIDENCE_PATH):
            require(
                not os.path.exists(
                    output_path
                ),
                'OUTPUT_ALREADY_EXISTS:%s' %
                output_path,
            )

        source_paths = (
            CAE_PATH,
            ODB_PATH,
            STA_PATH,
            DAT_PATH,
            MSG_PATH,
        )
        identities_before = {}

        for path in source_paths:
            identities_before[
                path
            ] = file_identity(
                path
            )

        print(
            'PREFLIGHT='
            'MDB_PATH:PASS|MODEL:PASS|ODB:PASS|'
            'OUTPUTS_ABSENT:YES|PASS:YES'
        )

        error_records, final_time = collect_odb_error_nodes()

        model = mdb.models[
            MODEL_NAME
        ]
        root = model.rootAssembly

        require(
            GS_LOAD_INSTANCE in repo_keys(
                root.instances
            ),
            'GS_LOAD_INSTANCE_NOT_FOUND',
        )
        require(
            LOAD_GS_SET in repo_keys(
                root.sets
            ),
            'LOAD_GS_SET_NOT_FOUND',
        )
        require(
            LOAD_COUPLING_NAME in repo_keys(
                model.constraints
            ),
            'LOAD_COUPLING_NOT_FOUND',
        )

        (
            by_instance_label,
            by_label_coordinate,
            instance_node_counts,
        ) = build_cae_node_indexes(
            root
        )

        error_keys = set()

        for record in error_records:
            key = node_key(
                record[
                    'instance'
                ],
                record[
                    'label'
                ],
            )
            require(
                key in by_instance_label,
                (
                    'ODB_ERROR_NODE_NOT_FOUND_IN_CAE:'
                    'KEY=%s|RECORD=%s' % (
                        as_text(
                            key
                        ),
                        as_text(
                            record
                        ),
                    )
                ),
            )
            error_keys.add(
                key
            )

        require(
            len(
                error_keys
            ) == 8,
            'UNIQUE_ERROR_NODE_COUNT_NOT_8',
        )

        set_rows = repository_intersections(
            root.sets,
            'ASSEMBLY_SET',
            error_keys,
            by_label_coordinate,
            root,
        )
        surface_rows = repository_intersections(
            root.surfaces,
            'ASSEMBLY_SURFACE',
            error_keys,
            by_label_coordinate,
            root,
        )
        (
            constraint_rows,
            relevant_constraint_rows,
        ) = constraint_region_audit(
            model,
            error_keys,
            by_label_coordinate,
            root,
        )
        bc_rows = boundary_condition_region_audit(
            model,
            error_keys,
            by_label_coordinate,
            root,
        )

        gs_load_instance = root.instances[
            GS_LOAD_INSTANCE
        ]
        error_labels = tuple(
            sorted(
                record[
                    'label'
                ]
                for record in error_records
            )
        )
        (
            connected_elements,
            element_types,
            free_edges,
        ) = element_edge_audit(
            gs_load_instance,
            error_labels,
        )

        load_midline_set = root.sets[
            LOAD_GS_SET
        ]
        node_rows = []

        for record in error_records:
            cae_node = by_instance_label[
                node_key(
                    record[
                        'instance'
                    ],
                    record[
                        'label'
                    ],
                )
            ]
            coverage = classify_coverage(
                record,
                constraint_rows,
                bc_rows,
                set_rows,
                surface_rows,
                free_edges,
            )
            label = record[
                'label'
            ]

            row = {
                'instance': record[
                    'instance'
                ],
                'label': label,
                'x': record[
                    'x'
                ],
                'y': record[
                    'y'
                ],
                'z': record[
                    'z'
                ],
                'connected_element_count': len(
                    connected_elements[
                        label
                    ]
                ),
                'connected_element_labels': as_text(
                    connected_elements[
                        label
                    ]
                ),
                'connected_element_types': as_text(
                    element_types[
                        label
                    ]
                ),
                'free_edge_count': coverage[
                    'free_edge_count'
                ],
                'free_edges': as_text(
                    free_edges[
                        label
                    ]
                ),
                'nearest_load_midline_distance':
                    nearest_distance_to_set(
                        cae_node,
                        load_midline_set,
                    ),
                'tie_roles': as_text(
                    coverage[
                        'tie_roles'
                    ]
                ),
                'coupling_roles': as_text(
                    coverage[
                        'coupling_roles'
                    ]
                ),
                'other_constraint_roles': as_text(
                    coverage[
                        'other_constraint_roles'
                    ]
                ),
                'bc_names': as_text(
                    coverage[
                        'bc_names'
                    ]
                ),
                'set_names': as_text(
                    coverage[
                        'set_names'
                    ]
                ),
                'surface_names': as_text(
                    coverage[
                        'surface_names'
                    ]
                ),
                'coverage_class': coverage[
                    'coverage_class'
                ],
            }
            node_rows.append(
                row
            )

        coverage_classes = sorted(
            set(
                row[
                    'coverage_class'
                ]
                for row in node_rows
            )
        )
        all_free_edge = all(
            row[
                'free_edge_count'
            ] >
            0
            for row in node_rows
        )
        all_no_tie = all(
            row[
                'tie_roles'
            ] in (
                '()',
                '[]',
            )
            for row in node_rows
        )
        all_no_coupling = all(
            row[
                'coupling_roles'
            ] in (
                '()',
                '[]',
            )
            for row in node_rows
        )

        if (
                all_free_edge and
                all_no_tie and
                all_no_coupling):
            overall_class = (
                'PROVEN_UNCOVERED_FREE_EDGE_STRIP'
            )
        elif all_free_edge:
            overall_class = (
                'FREE_EDGE_STRIP_WITH_PARTIAL_OR_OVERLAPPING_CONSTRAINTS'
            )
        else:
            overall_class = (
                'NOT_A_UNIFORM_FREE_EDGE_STRIP'
            )

        print(
            'ERROR_NODE_GEOMETRY='
            'COUNT:8|INSTANCE:%s|X_MIN:%g|X_MAX:%g|'
            'Y_UNIQUE:%s|Z_UNIQUE:%s|PASS:YES' % (
                GS_LOAD_INSTANCE,
                min(
                    row[
                        'x'
                    ]
                    for row in node_rows
                ),
                max(
                    row[
                        'x'
                    ]
                    for row in node_rows
                ),
                as_text(
                    sorted(
                        set(
                            row[
                                'y'
                            ]
                            for row in node_rows
                        )
                    )
                ),
                as_text(
                    sorted(
                        set(
                            row[
                                'z'
                            ]
                            for row in node_rows
                        )
                    )
                ),
            )
        )
        print(
            'ERROR_NODE_CONSTRAINT_COVERAGE='
            'CLASSES:%s|ALL_FREE_EDGE:%s|ALL_NO_TIE:%s|'
            'ALL_NO_COUPLING:%s|OVERALL:%s' % (
                as_text(
                    coverage_classes
                ),
                (
                    'YES'
                    if all_free_edge
                    else 'NO'
                ),
                (
                    'YES'
                    if all_no_tie
                    else 'NO'
                ),
                (
                    'YES'
                    if all_no_coupling
                    else 'NO'
                ),
                overall_class,
            )
        )
        print(
            'RELEVANT_CONSTRAINT_REGION_INTERSECTIONS=%s' %
            as_text(
                relevant_constraint_rows
            )
        )
        print(
            'CONTAINING_ASSEMBLY_SETS=%s' %
            as_text(
                set_rows
            )
        )
        print(
            'CONTAINING_ASSEMBLY_SURFACES=%s' %
            as_text(
                surface_rows
            )
        )
        print(
            'ERROR_NODE_ROWS=%s' %
            as_text(
                node_rows
            )
        )

        write_outputs(
            node_rows,
            constraint_rows,
            relevant_constraint_rows,
            bc_rows,
            set_rows,
            surface_rows,
            identities_before,
            final_time,
            overall_class,
        )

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
            as_text(
                exception
            )
        )
        traceback.print_exc()

    if passed:
        print(
            'UCFT_BH005_R50D2_CONSTRAINT_COVERAGE_AUDIT=PASS'
        )
        print(
            'REPORT_PATH=%s' %
            REPORT_PATH
        )
        print(
            'NODE_CSV_PATH=%s' %
            NODE_CSV_PATH
        )
        print(
            'CONSTRAINT_CSV_PATH=%s' %
            CONSTRAINT_CSV_PATH
        )
        print(
            'EVIDENCE_PATH=%s' %
            EVIDENCE_PATH
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_PROVEN_TIE_COUPLING_'
            'COVERAGE_OR_FREE_EDGE_DEFECT'
        )
    else:
        print(
            'UCFT_BH005_R50D2_CONSTRAINT_COVERAGE_AUDIT='
            'FAILED_SAFE'
        )
        print(
            'NEXT_STEP=PATCH_ONLY_THE_REPORTED_AUDIT_STAGE'
        )

    print(
        'ROOT_CAUSE_FULLY_PROVEN=NO'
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
        'DIRECT_INP_EDIT=NO'
    )
    print(
        'KEYWORD_EDIT_PERFORMED=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

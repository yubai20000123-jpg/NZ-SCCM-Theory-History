# -*- coding: ascii -*-
from abaqus import mdb

import math
import os
import traceback


SCRIPT_NAME = (
    'UCFT_T120_PBL_EMBEDDED_NODE_GEOMETRY_'
    'READ_ONLY_AUDIT_REV15.py'
)
SCRIPT_REVISION = 15
SCRIPT_BUILD_MARKER = (
    'UCFT_T120_R15_PBL_EMBEDDED_'
    'ERRNODE1550_GEOMETRY_EXPLANATION_READ_ONLY'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

TARGET_MODEL_NAME = (
    'UCFT_T120_PARAMETRIC_PIN_END_FIXED_V1'
)
SOURCE_MODEL_NAME = (
    'Buckle-Test-T120-0707'
)

TARGET_SHELL_INSTANCE = (
    'C-S-SHELL-1'
)
TARGET_UHPC_INSTANCE = (
    'C-C-3'
)
TARGET_PBL_SET = (
    'UCFT_PBL_WEB_FACES'
)
TARGET_HOST_SET = (
    'C'
)

SOURCE_PBL_ASSEMBLY_SET = (
    'PBL'
)
SOURCE_HOST_ASSEMBLY_SET = (
    'C'
)

EXPECTED_DATA_CHECK_ERROR_NODE_COUNT = 1550
COORD_TOL = 1.0e-6
LEVEL_TOL = 1.0e-5

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_OBJECT = 'NONE'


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
    for member_name in (
            'pathName',
            'name'):
        try:
            value = getattr(
                mdb,
                member_name,
            )
        except Exception:
            continue

        if value:
            return text(value)

    return ''


def normalized_key_lookup(
        repository,
        requested_name):

    requested_upper = requested_name.upper()

    for key in repository.keys():
        if text(key).upper() == requested_upper:
            return key

    return None


def flatten_entities(value, entity_member):
    output = []
    stack = [value]
    visited_ids = set()

    while stack:
        current = stack.pop()

        current_id = id(current)

        if current_id in visited_ids:
            continue

        visited_ids.add(
            current_id
        )

        if hasattr(
                current,
                entity_member):
            output.append(
                current
            )
            continue

        try:
            items = list(
                current
            )
        except Exception:
            continue

        index = len(items) - 1

        while index >= 0:
            stack.append(
                items[index]
            )
            index -= 1

    return tuple(output)


def region_nodes(region):
    return flatten_entities(
        region.nodes,
        'coordinates',
    )


def region_elements(region):
    return flatten_entities(
        region.elements,
        'connectivity',
    )


def unique_nodes(nodes):
    by_key = {}

    for node in nodes:
        key = (
            text(
                getattr(
                    node,
                    'instanceName',
                    '',
                )
            ),
            int(node.label),
        )
        by_key[key] = node

    keys = list(
        by_key.keys()
    )
    keys.sort()

    return tuple(
        by_key[key]
        for key in keys
    )


def unique_elements(elements):
    by_key = {}

    for element in elements:
        key = (
            text(
                getattr(
                    element,
                    'instanceName',
                    '',
                )
            ),
            int(element.label),
        )
        by_key[key] = element

    keys = list(
        by_key.keys()
    )
    keys.sort()

    return tuple(
        by_key[key]
        for key in keys
    )


def coordinates(node):
    values = node.coordinates

    return (
        float(values[0]),
        float(values[1]),
        float(values[2]),
    )


def bbox_from_nodes(nodes):
    require(
        len(nodes) > 0,
        'BBOX_NODE_SEQUENCE_EMPTY',
    )

    first = coordinates(
        nodes[0]
    )

    low = [
        first[0],
        first[1],
        first[2],
    ]
    high = [
        first[0],
        first[1],
        first[2],
    ]

    for node in nodes[1:]:
        point = coordinates(
            node
        )

        axis = 0

        while axis < 3:
            if point[axis] < low[axis]:
                low[axis] = point[axis]

            if point[axis] > high[axis]:
                high[axis] = point[axis]

            axis += 1

    return (
        tuple(low),
        tuple(high),
    )


def bbox_text(bbox):
    return (
        'LOW:(%.9g,%.9g,%.9g)|'
        'HIGH:(%.9g,%.9g,%.9g)' % (
            bbox[0][0],
            bbox[0][1],
            bbox[0][2],
            bbox[1][0],
            bbox[1][1],
            bbox[1][2],
        )
    )


def outside_components(
        point,
        host_bbox,
        tolerance):

    components = []

    axis_names = (
        'X',
        'Y',
        'Z',
    )

    axis = 0

    while axis < 3:
        lower = host_bbox[0][axis]
        upper = host_bbox[1][axis]
        value = point[axis]

        if value < (
                lower - tolerance):
            components.append(
                (
                    axis_names[axis] + '_NEG',
                    lower - value,
                )
            )
        elif value > (
                upper + tolerance):
            components.append(
                (
                    axis_names[axis] + '_POS',
                    value - upper,
                )
            )

        axis += 1

    return tuple(
        components
    )


def classify_nodes_against_host(
        nodes,
        host_bbox):

    inside = []
    outside = []
    direction_counts = {}
    distance_values = {}

    for node in nodes:
        point = coordinates(
            node
        )
        components = outside_components(
            point,
            host_bbox,
            COORD_TOL,
        )

        if len(components) == 0:
            inside.append(
                node
            )
            continue

        outside.append(
            node
        )

        for direction, distance in components:
            direction_counts[
                direction
            ] = (
                direction_counts.get(
                    direction,
                    0,
                ) + 1
            )

            if direction not in distance_values:
                distance_values[
                    direction
                ] = []

            distance_values[
                direction
            ].append(
                distance
            )

    return {
        'inside': tuple(inside),
        'outside': tuple(outside),
        'direction_counts': direction_counts,
        'distance_values': distance_values,
    }


def cluster_scalar_values(
        nodes,
        axis,
        tolerance):

    values = []

    for node in nodes:
        values.append(
            coordinates(
                node
            )[axis]
        )

    values.sort()

    clusters = []

    for value in values:
        if len(clusters) == 0:
            clusters.append(
                [
                    value,
                    1,
                    value,
                    value,
                ]
            )
            continue

        last = clusters[-1]
        center = last[0]

        if abs(
                value - center
        ) <= tolerance:
            count = last[1] + 1
            last[0] = (
                (
                    last[0] *
                    last[1]
                ) + value
            ) / count
            last[1] = count

            if value < last[2]:
                last[2] = value

            if value > last[3]:
                last[3] = value
        else:
            clusters.append(
                [
                    value,
                    1,
                    value,
                    value,
                ]
            )

    return tuple(
        (
            item[0],
            item[1],
            item[2],
            item[3],
        )
        for item in clusters
    )


def print_level_clusters(
        label,
        clusters):

    print(
        '%s_LEVEL_COUNT=%d' % (
            label,
            len(clusters),
        )
    )

    for index, item in enumerate(
            clusters,
            1):
        print(
            '%s_LEVEL=INDEX:%d|CENTER:%.9g|'
            'COUNT:%d|MIN:%.9g|MAX:%.9g' % (
                label,
                index,
                item[0],
                item[1],
                item[2],
                item[3],
            )
        )


def instance_node_map(instance):
    label_map = {}
    index_map = {}

    for index, node in enumerate(
            instance.nodes):
        label_map[
            int(node.label)
        ] = node
        index_map[
            index
        ] = node

    return (
        label_map,
        index_map,
    )


def element_nodes(
        element,
        label_map,
        index_map):

    connectivity = tuple(
        int(value)
        for value in element.connectivity
    )

    by_label = []
    label_pass = True

    for value in connectivity:
        if value not in label_map:
            label_pass = False
            break

        by_label.append(
            label_map[value]
        )

    if label_pass:
        return tuple(
            by_label
        )

    by_index = []
    index_pass = True

    for value in connectivity:
        if value not in index_map:
            index_pass = False
            break

        by_index.append(
            index_map[value]
        )

    require(
        index_pass,
        (
            'ELEMENT_CONNECTIVITY_NOT_RESOLVED:'
            'ELEMENT=%s|CONNECTIVITY=%s' % (
                text(element.label),
                text(connectivity),
            )
        ),
    )

    return tuple(
        by_index
    )


def classify_element_outside_node_counts(
        elements,
        instance,
        host_bbox):

    label_map, index_map = (
        instance_node_map(
            instance
        )
    )

    counts = {}

    for element in elements:
        nodes = element_nodes(
            element,
            label_map,
            index_map,
        )
        outside_count = 0

        for node in nodes:
            point = coordinates(
                node
            )

            if len(
                    outside_components(
                        point,
                        host_bbox,
                        COORD_TOL,
                    )
            ) > 0:
                outside_count += 1

        counts[
            outside_count
        ] = (
            counts.get(
                outside_count,
                0,
            ) + 1
        )

    return counts


def print_count_map(
        label,
        values):

    keys = list(
        values.keys()
    )
    keys.sort()

    pieces = []

    for key in keys:
        pieces.append(
            '%s:%s' % (
                text(key),
                text(values[key]),
            )
        )

    print(
        '%s=%s' % (
            label,
            ';'.join(
                pieces
            ),
        )
    )


def audit_environment():
    set_context(
        'AUDIT_ENVIRONMENT',
        EXPECTED_WORKING_DIRECTORY,
    )

    require(
        normalize_path(
            get_mdb_path()
        ) == normalize_path(
            EXPECTED_CAE_PATH
        ),
        (
            'CAE_PATH_MISMATCH:ACTUAL=%s:EXPECTED=%s' % (
                get_mdb_path(),
                EXPECTED_CAE_PATH,
            )
        ),
    )
    require(
        normalize_path(
            os.getcwd()
        ) == normalize_path(
            EXPECTED_WORKING_DIRECTORY
        ),
        (
            'CWD_MISMATCH:ACTUAL=%s:EXPECTED=%s' % (
                os.getcwd(),
                EXPECTED_WORKING_DIRECTORY,
            )
        ),
    )

    require(
        TARGET_MODEL_NAME in
        native_sorted_keys(
            mdb.models
        ),
        (
            'TARGET_MODEL_NOT_PRESENT:%s' %
            TARGET_MODEL_NAME
        ),
    )
    require(
        SOURCE_MODEL_NAME in
        native_sorted_keys(
            mdb.models
        ),
        (
            'SOURCE_MODEL_NOT_PRESENT:%s' %
            SOURCE_MODEL_NAME
        ),
    )

    print(
        'ENVIRONMENT_AUDIT='
        'EXACT_CAE_PATH:YES|EXACT_CWD:YES|'
        'TARGET_PRESENT:YES|SOURCE_PRESENT:YES|PASS:YES'
    )


def target_regions():
    target = mdb.models[
        TARGET_MODEL_NAME
    ]
    assembly = target.rootAssembly

    shell_key = normalized_key_lookup(
        assembly.instances,
        TARGET_SHELL_INSTANCE,
    )
    uhpc_key = normalized_key_lookup(
        assembly.instances,
        TARGET_UHPC_INSTANCE,
    )

    require(
        shell_key is not None,
        'TARGET_SHELL_INSTANCE_NOT_FOUND',
    )
    require(
        uhpc_key is not None,
        'TARGET_UHPC_INSTANCE_NOT_FOUND',
    )

    shell = assembly.instances[
        shell_key
    ]
    uhpc = assembly.instances[
        uhpc_key
    ]

    pbl_key = normalized_key_lookup(
        shell.sets,
        TARGET_PBL_SET,
    )
    host_key = normalized_key_lookup(
        uhpc.sets,
        TARGET_HOST_SET,
    )

    require(
        pbl_key is not None,
        'TARGET_PBL_SET_NOT_FOUND',
    )
    require(
        host_key is not None,
        'TARGET_HOST_SET_NOT_FOUND',
    )

    return (
        shell,
        uhpc,
        shell.sets[pbl_key],
        uhpc.sets[host_key],
    )


def source_regions():
    source = mdb.models[
        SOURCE_MODEL_NAME
    ]
    assembly = source.rootAssembly

    pbl_key = normalized_key_lookup(
        assembly.sets,
        SOURCE_PBL_ASSEMBLY_SET,
    )
    host_key = normalized_key_lookup(
        assembly.sets,
        SOURCE_HOST_ASSEMBLY_SET,
    )

    require(
        pbl_key is not None,
        'SOURCE_PBL_ASSEMBLY_SET_NOT_FOUND',
    )
    require(
        host_key is not None,
        'SOURCE_HOST_ASSEMBLY_SET_NOT_FOUND',
    )

    return (
        assembly.sets[
            pbl_key
        ],
        assembly.sets[
            host_key
        ],
    )


def audit_target_geometry():
    set_context(
        'AUDIT_TARGET_PBL_HOST_GEOMETRY',
        TARGET_MODEL_NAME,
    )

    (
        shell,
        uhpc,
        pbl_region,
        host_region,
    ) = target_regions()

    pbl_nodes = unique_nodes(
        region_nodes(
            pbl_region
        )
    )
    pbl_elements = unique_elements(
        region_elements(
            pbl_region
        )
    )
    host_nodes = unique_nodes(
        region_nodes(
            host_region
        )
    )
    host_elements = unique_elements(
        region_elements(
            host_region
        )
    )

    require(
        len(pbl_nodes) > 0,
        'TARGET_PBL_NODE_COUNT_ZERO',
    )
    require(
        len(pbl_elements) > 0,
        'TARGET_PBL_ELEMENT_COUNT_ZERO',
    )
    require(
        len(host_nodes) > 0,
        'TARGET_HOST_NODE_COUNT_ZERO',
    )
    require(
        len(host_elements) > 0,
        'TARGET_HOST_ELEMENT_COUNT_ZERO',
    )

    pbl_bbox = bbox_from_nodes(
        pbl_nodes
    )
    host_bbox = bbox_from_nodes(
        host_nodes
    )
    classification = (
        classify_nodes_against_host(
            pbl_nodes,
            host_bbox,
        )
    )

    y_clusters = cluster_scalar_values(
        pbl_nodes,
        1,
        LEVEL_TOL,
    )
    x_clusters = cluster_scalar_values(
        pbl_nodes,
        0,
        LEVEL_TOL,
    )

    element_outside_counts = (
        classify_element_outside_node_counts(
            pbl_elements,
            shell,
            host_bbox,
        )
    )

    print(
        'TARGET_PBL_REGION='
        'ELEMENTS:%d|UNIQUE_NODES:%d|%s' % (
            len(pbl_elements),
            len(pbl_nodes),
            bbox_text(
                pbl_bbox
            ),
        )
    )
    print(
        'TARGET_HOST_REGION='
        'ELEMENTS:%d|UNIQUE_NODES:%d|%s' % (
            len(host_elements),
            len(host_nodes),
            bbox_text(
                host_bbox
            ),
        )
    )
    print(
        'TARGET_PBL_NODE_HOST_CLASSIFICATION='
        'INSIDE:%d|OUTSIDE:%d|'
        'EXPECTED_ERRNODE_COUNT:%d|MATCH:%s' % (
            len(
                classification[
                    'inside'
                ]
            ),
            len(
                classification[
                    'outside'
                ]
            ),
            EXPECTED_DATA_CHECK_ERROR_NODE_COUNT,
            (
                'YES'
                if len(
                    classification[
                        'outside'
                    ]
                ) ==
                EXPECTED_DATA_CHECK_ERROR_NODE_COUNT
                else 'NO'
            ),
        )
    )
    print_count_map(
        'TARGET_OUTSIDE_DIRECTION_COUNTS',
        classification[
            'direction_counts'
        ],
    )

    distance_summary = {}

    for direction in classification[
            'distance_values'].keys():
        values = classification[
            'distance_values'
        ][direction]

        distance_summary[
            direction
        ] = (
            'MIN:%.9g,MAX:%.9g' % (
                min(values),
                max(values),
            )
        )

    print_count_map(
        'TARGET_OUTSIDE_DISTANCE_SUMMARY',
        distance_summary,
    )
    print_count_map(
        'TARGET_ELEMENT_OUTSIDE_NODE_COUNT_DISTRIBUTION',
        element_outside_counts,
    )
    print_level_clusters(
        'TARGET_PBL_Y',
        y_clusters,
    )
    print(
        'TARGET_PBL_X_RIB_LEVEL_COUNT=%d' %
        len(x_clusters)
    )

    for index, item in enumerate(
            x_clusters,
            1):
        rib_nodes = []

        for node in pbl_nodes:
            if abs(
                    coordinates(node)[0] -
                    item[0]
            ) <= LEVEL_TOL:
                rib_nodes.append(
                    node
                )

        rib_classification = (
            classify_nodes_against_host(
                tuple(rib_nodes),
                host_bbox,
            )
        )

        print(
            'TARGET_PBL_RIB='
            'INDEX:%02d|X:%.9g|NODES:%d|'
            'INSIDE:%d|OUTSIDE:%d' % (
                index,
                item[0],
                len(rib_nodes),
                len(
                    rib_classification[
                        'inside'
                    ]
                ),
                len(
                    rib_classification[
                        'outside'
                    ]
                ),
            )
        )

    return {
        'pbl_nodes': pbl_nodes,
        'pbl_elements': pbl_elements,
        'host_nodes': host_nodes,
        'host_elements': host_elements,
        'pbl_bbox': pbl_bbox,
        'host_bbox': host_bbox,
        'classification': classification,
        'y_clusters': y_clusters,
        'x_clusters': x_clusters,
        'element_outside_counts': element_outside_counts,
    }


def audit_source_geometry():
    set_context(
        'AUDIT_SOURCE_PBL_HOST_GEOMETRY',
        SOURCE_MODEL_NAME,
    )

    (
        pbl_region,
        host_region,
    ) = source_regions()

    pbl_nodes = unique_nodes(
        region_nodes(
            pbl_region
        )
    )
    pbl_elements = unique_elements(
        region_elements(
            pbl_region
        )
    )
    host_nodes = unique_nodes(
        region_nodes(
            host_region
        )
    )
    host_elements = unique_elements(
        region_elements(
            host_region
        )
    )

    require(
        len(pbl_nodes) > 0,
        'SOURCE_PBL_NODE_COUNT_ZERO',
    )
    require(
        len(pbl_elements) > 0,
        'SOURCE_PBL_ELEMENT_COUNT_ZERO',
    )
    require(
        len(host_nodes) > 0,
        'SOURCE_HOST_NODE_COUNT_ZERO',
    )
    require(
        len(host_elements) > 0,
        'SOURCE_HOST_ELEMENT_COUNT_ZERO',
    )

    pbl_bbox = bbox_from_nodes(
        pbl_nodes
    )
    host_bbox = bbox_from_nodes(
        host_nodes
    )
    classification = (
        classify_nodes_against_host(
            pbl_nodes,
            host_bbox,
        )
    )
    y_clusters = cluster_scalar_values(
        pbl_nodes,
        1,
        LEVEL_TOL,
    )
    x_clusters = cluster_scalar_values(
        pbl_nodes,
        0,
        LEVEL_TOL,
    )

    print(
        'SOURCE_PBL_REGION='
        'ELEMENTS:%d|UNIQUE_NODES:%d|%s' % (
            len(pbl_elements),
            len(pbl_nodes),
            bbox_text(
                pbl_bbox
            ),
        )
    )
    print(
        'SOURCE_HOST_REGION='
        'ELEMENTS:%d|UNIQUE_NODES:%d|%s' % (
            len(host_elements),
            len(host_nodes),
            bbox_text(
                host_bbox
            ),
        )
    )
    print(
        'SOURCE_PBL_NODE_HOST_CLASSIFICATION='
        'INSIDE:%d|OUTSIDE:%d' % (
            len(
                classification[
                    'inside'
                ]
            ),
            len(
                classification[
                    'outside'
                ]
            ),
        )
    )
    print(
        'SOURCE_PBL_Y_RANGE='
        'MIN:%.9g|MAX:%.9g|LEVEL_COUNT:%d' % (
            pbl_bbox[0][1],
            pbl_bbox[1][1],
            len(y_clusters),
        )
    )
    print(
        'SOURCE_PBL_X_RIB_LEVEL_COUNT=%d' %
        len(x_clusters)
    )

    return {
        'pbl_nodes': pbl_nodes,
        'pbl_elements': pbl_elements,
        'host_nodes': host_nodes,
        'host_elements': host_elements,
        'pbl_bbox': pbl_bbox,
        'host_bbox': host_bbox,
        'classification': classification,
        'y_clusters': y_clusters,
        'x_clusters': x_clusters,
    }


def close(value, expected, tolerance):
    return abs(
        value - expected
    ) <= tolerance


def final_interpretation(
        target_result,
        source_result):

    set_context(
        'FINAL_INTERPRETATION',
        'PBL_EMBEDDED_FAILURE_MECHANISM',
    )

    target_outside_count = len(
        target_result[
            'classification'
        ][
            'outside'
        ]
    )
    target_inside_count = len(
        target_result[
            'classification'
        ][
            'inside'
        ]
    )
    target_total_count = len(
        target_result[
            'pbl_nodes'
        ]
    )

    y_levels = target_result[
        'y_clusters'
    ]

    expected_y_pattern = False

    if len(y_levels) == 4:
        centers = [
            item[0]
            for item in y_levels
        ]
        expected_y_pattern = (
            close(
                centers[0],
                -25.0,
                LEVEL_TOL,
            ) and
            close(
                centers[1],
                -16.0,
                LEVEL_TOL,
            ) and
            close(
                centers[2],
                16.0,
                LEVEL_TOL,
            ) and
            close(
                centers[3],
                25.0,
                LEVEL_TOL,
            )
        )

    element_distribution = target_result[
        'element_outside_counts'
    ]
    every_target_element_two_outside = (
        len(element_distribution) == 1 and
        2 in element_distribution and
        element_distribution[2] ==
        len(
            target_result[
                'pbl_elements'
            ]
        )
    )

    target_count_chain = (
        len(
            target_result[
                'x_clusters'
            ]
        ) == 25 and
        target_total_count == 3100 and
        target_inside_count == 1550 and
        target_outside_count == 1550 and
        expected_y_pattern and
        every_target_element_two_outside
    )

    source_inside_contract = (
        len(
            source_result[
                'classification'
            ][
                'outside'
            ]
        ) == 0 and
        source_result[
            'pbl_bbox'
        ][0][1] >= (
            source_result[
                'host_bbox'
            ][0][1] -
            COORD_TOL
        ) and
        source_result[
            'pbl_bbox'
        ][1][1] <= (
            source_result[
                'host_bbox'
            ][1][1] +
            COORD_TOL
        )
    )

    print(
        'ERRNODE1550_COUNT_CHAIN='
        'PBL_RIBS:%d|TARGET_PBL_NODES:%d|'
        'INSIDE:%d|OUTSIDE:%d|'
        'ALL_ELEMENTS_TWO_OUTSIDE_NODES:%s|'
        'Y_LEVEL_PATTERN_MINUS25_MINUS16_PLUS16_PLUS25:%s|'
        'PASS:%s' % (
            len(
                target_result[
                    'x_clusters'
                ]
            ),
            target_total_count,
            target_inside_count,
            target_outside_count,
            (
                'YES'
                if every_target_element_two_outside
                else 'NO'
            ),
            (
                'YES'
                if expected_y_pattern
                else 'NO'
            ),
            (
                'YES'
                if target_count_chain
                else 'NO'
            ),
        )
    )
    print(
        'SOURCE_EMBEDDED_REGION_GEOMETRY_CONTRACT='
        'PBL_NODES_INSIDE_HOST:%s|'
        'SOURCE_PBL_Y_MIN:%.9g|SOURCE_PBL_Y_MAX:%.9g|'
        'PASS:%s' % (
            (
                'YES'
                if source_inside_contract
                else 'NO'
            ),
            source_result[
                'pbl_bbox'
            ][0][1],
            source_result[
                'pbl_bbox'
            ][1][1],
            (
                'YES'
                if source_inside_contract
                else 'NO'
            ),
        )
    )

    require(
        target_count_chain,
        'TARGET_ERRNODE1550_GEOMETRY_CHAIN_NOT_CLOSED',
    )
    require(
        source_inside_contract,
        'SOURCE_PBL_EMBEDDED_REGION_NOT_FULLY_INSIDE_HOST',
    )

    print(
        'PBL_EMBEDDED_FAILURE_MECHANISM='
        'ONE_SKIN_SIDE_NODE_ROW_PER_RIB_LIES_4MM_'
        'OUTSIDE_UHPC_HOST'
    )
    print(
        'CURRENT_ELEMENT_BASED_EMBEDDED_REGION='
        'SELECTS_WHOLE_ONE_ELEMENT_HIGH_PBL_WEB'
    )
    print(
        'ABSOLUTE_TOLERANCE_INCREASE_TO_4MM_RECOMMENDED=NO'
    )
    print(
        'REASON_TOLERANCE_INCREASE_REJECTED='
        'WOULD_ACCEPT_STEEL_SKIN_JUNCTION_NODE_ROW_'
        'OUTSIDE_PHYSICAL_UHPC_VOLUME'
    )
    print(
        'MINIMUM_REPAIR_CANDIDATE='
        'EMBED_ONLY_INTERIOR_PBL_NODE_ROW_'
        'WITHIN_UHPC_HOST_BOUNDS'
    )
    print(
        'SOURCE_EQUIVALENT_REPAIR_CANDIDATE='
        'REFINE_PBL_WEB_ACROSS_HEIGHT_AND_EMBED_ONLY_'
        'INTERIOR_ELEMENT_ROWS'
    )
    print(
        'REPAIR_SELECTION_AUTHORIZED_NOW=NO'
    )
    print(
        'NEXT_STEP=REVIEW_REV15_LOG_THEN_GENERATE_'
        'SINGLE_PBL_EMBEDDED_REGION_REPAIR_PROBE_OR_REV16'
    )


def print_header():
    print(
        'UCFT_T120_PBL_EMBEDDED_NODE_GEOMETRY_'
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
        'TARGET_MODEL_NAME=%s' %
        TARGET_MODEL_NAME
    )
    print(
        'SOURCE_MODEL_NAME=%s' %
        SOURCE_MODEL_NAME
    )
    print(
        'EXPECTED_DATA_CHECK_ERROR_NODE_COUNT=%d' %
        EXPECTED_DATA_CHECK_ERROR_NODE_COUNT
    )
    print(
        'MODEL_CREATE_OR_MODIFY_AUTHORIZED=NO'
    )
    print(
        'CONSTRAINT_CREATE_EDIT_OR_DELETE_AUTHORIZED=NO'
    )
    print(
        'MESH_EDIT_AUTHORIZED=NO'
    )
    print(
        'JOB_CREATE_OR_SUBMIT_AUTHORIZED=NO'
    )
    print(
        'WRITEINPUT_AUTHORIZED=NO'
    )
    print(
        'DATA_CHECK_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )
    print(
        'FILESYSTEM_WRITE_AUTHORIZED=NO'
    )
    print(
        'AUDIT_MODE=READ_ONLY'
    )


def main():
    print_header()

    pass_status = False

    try:
        audit_environment()
        target_result = (
            audit_target_geometry()
        )
        source_result = (
            audit_source_geometry()
        )
        final_interpretation(
            target_result,
            source_result,
        )

        pass_status = True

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

    if pass_status:
        print(
            'PBL_EMBEDDED_NODE_GEOMETRY_AUDIT=PASS'
        )
        print(
            'TARGET_AND_SOURCE_MODELS_UNCHANGED=YES'
        )
        print(
            'DATA_CHECK_PERFORMED=NO'
        )
        print(
            'FORMAL_ANALYSIS_PERFORMED=NO'
        )
        print(
            'SCRIPT_END=NORMAL'
        )
        return

    print(
        'PBL_EMBEDDED_NODE_GEOMETRY_AUDIT=FAILED_SAFE'
    )
    print(
        'TARGET_AND_SOURCE_MODELS_UNCHANGED=YES'
    )
    print(
        'DATA_CHECK_PERFORMED=NO'
    )
    print(
        'FORMAL_ANALYSIS_PERFORMED=NO'
    )
    print(
        'SCRIPT_END=NORMAL'
    )


main()

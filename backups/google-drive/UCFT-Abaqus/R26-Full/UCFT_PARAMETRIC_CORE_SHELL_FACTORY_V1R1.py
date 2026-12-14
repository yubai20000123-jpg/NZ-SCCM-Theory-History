# -*- coding: ascii -*-
from __future__ import print_function

from abaqusConstants import *
import math
import mesh


MODULE_NAME = (
    'UCFT_PARAMETRIC_CORE_SHELL_FACTORY_V1R1.py'
)
MODULE_REVISION = 11
MODULE_BUILD_MARKER = (
    'UCFT_PARAMETER_DRIVEN_C_C_AND_C_S_SHELL_'
    'PBL_DIRECTION_UNIFIED_GEOMETRY_FACTORY_V1R1'
)

GEOMETRY_TOL = 1.0e-6
POSITION_TOL = 1.0e-7


class FactoryError(Exception):
    pass


def fail(message):
    raise FactoryError(message)


def require(condition, message):
    if not condition:
        fail(message)


def text(value):
    try:
        return str(value)
    except Exception:
        return '<UNPRINTABLE>'


def native_sorted_keys(repository):
    keys = list(
        repository.keys()
    )
    keys.sort()

    return tuple(
        keys
    )


def robust_centroid3(face):
    value = face.getCentroid()

    if len(value) == 3:
        return (
            float(value[0]),
            float(value[1]),
            float(value[2]),
        )

    if len(value) == 1:
        first = value[0]

        if len(first) == 3:
            return (
                float(first[0]),
                float(first[1]),
                float(first[2]),
            )

    fail(
        'FACE_CENTROID_STRUCTURE_UNSUPPORTED'
    )


def face_point_on(face):
    values = face.pointOn

    require(
        len(values) > 0,
        'FACE_POINTON_EMPTY',
    )
    value = values[0]

    return (
        float(value[0]),
        float(value[1]),
        float(value[2]),
    )


def edge_point_on(edge):
    values = edge.pointOn

    require(
        len(values) > 0,
        'EDGE_POINTON_EMPTY',
    )
    value = values[0]

    return (
        float(value[0]),
        float(value[1]),
        float(value[2]),
    )


def object_indices(objects):
    result = {}

    for item in objects:
        result[
            int(item.index)
        ] = True

    return result


def face_array_from_faces(
        part,
        faces,
        name):

    arguments = []
    source = []

    for face in faces:
        source.append(
            face
        )
        arguments.append(
            (
                face_point_on(
                    face
                ),
            )
        )

    require(
        len(arguments) > 0,
        'FACE_ARRAY_SOURCE_EMPTY:%s' %
        name,
    )

    result = part.faces.findAt(
        *tuple(arguments)
    )

    require(
        len(result) ==
        len(source),
        (
            'FACE_ARRAY_COUNT_MISMATCH:%s:'
            'SOURCE=%d:RESULT=%d' % (
                name,
                len(source),
                len(result),
            )
        ),
    )
    require(
        object_indices(
            source
        ) ==
        object_indices(
            result
        ),
        (
            'FACE_ARRAY_INDEX_MISMATCH:%s' %
            name
        ),
    )

    return result


def edge_array_from_edges(
        part,
        edges,
        name):

    arguments = []
    source = []

    for edge in edges:
        source.append(
            edge
        )
        arguments.append(
            (
                edge_point_on(
                    edge
                ),
            )
        )

    require(
        len(arguments) > 0,
        'EDGE_ARRAY_SOURCE_EMPTY:%s' %
        name,
    )

    result = part.edges.findAt(
        *tuple(arguments)
    )

    require(
        len(result) ==
        len(source),
        (
            'EDGE_ARRAY_COUNT_MISMATCH:%s:'
            'SOURCE=%d:RESULT=%d' % (
                name,
                len(source),
                len(result),
            )
        ),
    )
    require(
        object_indices(
            source
        ) ==
        object_indices(
            result
        ),
        (
            'EDGE_ARRAY_INDEX_MISMATCH:%s' %
            name
        ),
    )

    return result


def classify_faces(
        part,
        predicate,
        name):

    faces = []

    for face in part.faces:
        centroid = robust_centroid3(
            face
        )

        if predicate(
                centroid):
            faces.append(
                face
            )

    require(
        len(faces) > 0,
        'FACE_CLASSIFICATION_EMPTY:%s' %
        name,
    )

    return tuple(
        faces
    )


def create_face_set(
        part,
        name,
        faces):

    require(
        name not in
        native_sorted_keys(
            part.sets
        ),
        'SET_NAME_COLLISION:%s' %
        name,
    )
    array = face_array_from_faces(
        part,
        faces,
        name,
    )
    part.Set(
        name=name,
        faces=array,
    )

    return array


def create_surface(
        part,
        name,
        faces,
        side):

    require(
        name not in
        native_sorted_keys(
            part.surfaces
        ),
        'SURFACE_NAME_COLLISION:%s' %
        name,
    )
    array = face_array_from_faces(
        part,
        faces,
        name,
    )

    if side == 'SIDE1':
        part.Surface(
            name=name,
            side1Faces=array,
        )
    elif side == 'SIDE2':
        part.Surface(
            name=name,
            side2Faces=array,
        )
    else:
        fail(
            'UNKNOWN_SURFACE_SIDE:%s' %
            side
        )

    return array


def create_edge_surface(
        part,
        name,
        edges,
        side):

    require(
        name not in
        native_sorted_keys(
            part.surfaces
        ),
        'EDGE_SURFACE_NAME_COLLISION:%s' %
        name,
    )
    array = edge_array_from_edges(
        part,
        edges,
        name,
    )

    if side == 'SIDE1':
        part.Surface(
            name=name,
            side1Edges=array,
        )
    elif side == 'SIDE2':
        part.Surface(
            name=name,
            side2Edges=array,
        )
    else:
        fail(
            'UNKNOWN_EDGE_SURFACE_SIDE:%s' %
            side
        )

    return array


def vertex_bbox(vertices):
    bbox = vertices.getBoundingBox()

    return (
        tuple(
            bbox[
                'low'
            ]
        ),
        tuple(
            bbox[
                'high'
            ]
        ),
    )


def bbox_matches(
        actual,
        expected_low,
        expected_high,
        tolerance):

    for index in range(3):
        if abs(
                float(
                    actual[0][index]
                ) -
                float(
                    expected_low[index]
                )
        ) > tolerance:
            return False

        if abs(
                float(
                    actual[1][index]
                ) -
                float(
                    expected_high[index]
                )
        ) > tolerance:
            return False

    return True


def ensure_materials(model):
    if 'Q355' not in native_sorted_keys(
            model.materials):
        q355 = model.Material(
            name='Q355'
        )
        q355.Elastic(
            table=(
                (
                    206000.0,
                    0.3,
                ),
            )
        )

    if 'UHPC_PARAMETER_TEST' not in (
            native_sorted_keys(
                model.materials
            )):
        uhpc = model.Material(
            name='UHPC_PARAMETER_TEST'
        )
        uhpc.Elastic(
            table=(
                (
                    43400.0,
                    0.2,
                ),
            )
        )

    if 'UHPC_PARAMETER_SOLID' not in (
            native_sorted_keys(
                model.sections
            )):
        model.HomogeneousSolidSection(
            name='UHPC_PARAMETER_SOLID',
            material='UHPC_PARAMETER_TEST',
            thickness=None,
        )


def ensure_shell_section(
        model,
        name,
        thickness):

    if name in native_sorted_keys(
            model.sections):
        return

    model.HomogeneousShellSection(
        name=name,
        material='Q355',
        thickness=float(
            thickness
        ),
    )


def layout_boundaries_local(
        derived,
        layout):

    width = derived[
        'plate_width'
    ]
    origin = derived[
        'plate_x_min'
    ]

    positions = [
        float(position) -
        float(origin)
        for position in layout[
            'stiffener_positions'
        ]
    ]

    boundaries = [
        0.0
    ]
    boundaries.extend(
        positions
    )
    boundaries.append(
        width
    )

    return tuple(
        boundaries
    )


def validate_staggered_pbl(
        derived):

    top = derived[
        'top_layout'
    ][
        'stiffener_positions'
    ]
    bottom = derived[
        'bottom_layout'
    ][
        'stiffener_positions'
    ]

    require(
        top is not None and
        bottom is not None,
        'PBL_POSITIONS_NOT_RESOLVED',
    )

    overlaps = []

    for top_x in top:
        for bottom_x in bottom:
            if abs(
                    float(top_x) -
                    float(bottom_x)
            ) <= POSITION_TOL:
                overlaps.append(
                    float(top_x)
                )

    require(
        len(overlaps) == 0,
        (
            'TOP_BOTTOM_PBL_POSITIONS_COINCIDE:%s' %
            text(
                overlaps
            )
        ),
    )


def build_c_c(
        model,
        derived):

    ensure_materials(
        model
    )

    part_name = 'c-c'
    require(
        part_name not in
        native_sorted_keys(
            model.parts
        ),
        'PART_ALREADY_EXISTS:%s' %
        part_name,
    )

    sketch_name = (
        '__UCFT_PARAMETRIC_C_C_PROFILE__'
    )
    sketch = model.ConstrainedSketch(
        name=sketch_name,
        sheetSize=max(
            derived[
                'plate_width'
            ],
            derived[
                'plate_total_thickness'
            ],
        ) * 2.0,
    )
    sketch.rectangle(
        point1=(
            derived[
                'core_x_min'
            ],
            derived[
                'core_y_min'
            ],
        ),
        point2=(
            derived[
                'core_x_max'
            ],
            derived[
                'core_y_max'
            ],
        ),
    )

    part = model.Part(
        name=part_name,
        dimensionality=THREE_D,
        type=DEFORMABLE_BODY,
    )
    part.BaseSolidExtrude(
        sketch=sketch,
        depth=derived[
            'plate_length'
        ],
    )
    del model.sketches[
        sketch_name
    ]

    part.Set(
        name='C',
        cells=part.cells[:],
    )
    part.SectionAssignment(
        region=part.sets[
            'C'
        ],
        sectionName=(
            'UHPC_PARAMETER_SOLID'
        ),
        thicknessAssignment=(
            FROM_SECTION
        ),
    )

    x_neg = classify_faces(
        part,
        lambda c: abs(
            c[0] -
            derived[
                'core_x_min'
            ]
        ) <= GEOMETRY_TOL,
        'UHPC_X_NEG',
    )
    x_pos = classify_faces(
        part,
        lambda c: abs(
            c[0] -
            derived[
                'core_x_max'
            ]
        ) <= GEOMETRY_TOL,
        'UHPC_X_POS',
    )
    y_neg = classify_faces(
        part,
        lambda c: abs(
            c[1] -
            derived[
                'core_y_min'
            ]
        ) <= GEOMETRY_TOL,
        'UHPC_Y_NEG',
    )
    y_pos = classify_faces(
        part,
        lambda c: abs(
            c[1] -
            derived[
                'core_y_max'
            ]
        ) <= GEOMETRY_TOL,
        'UHPC_Y_POS',
    )
    load_end = classify_faces(
        part,
        lambda c: abs(
            c[2] -
            derived[
                'load_end_z'
            ]
        ) <= GEOMETRY_TOL,
        'UHPC_END_LOAD',
    )
    fix_end = classify_faces(
        part,
        lambda c: abs(
            c[2] -
            derived[
                'fix_end_z'
            ]
        ) <= GEOMETRY_TOL,
        'UHPC_END_FIX',
    )

    create_surface(
        part,
        'UHPC_INTERFACE_X_NEG',
        x_neg,
        'SIDE1',
    )
    create_surface(
        part,
        'UHPC_INTERFACE_X_POS',
        x_pos,
        'SIDE1',
    )
    create_surface(
        part,
        'UHPC_INTERFACE_Y_NEG',
        y_neg,
        'SIDE1',
    )
    create_surface(
        part,
        'UHPC_INTERFACE_Y_POS',
        y_pos,
        'SIDE1',
    )
    create_surface(
        part,
        'UHPC_END_LOAD_ALL',
        load_end,
        'SIDE1',
    )
    create_surface(
        part,
        'UHPC_END_FIX_ALL',
        fix_end,
        'SIDE1',
    )

    part.setMeshControls(
        regions=part.cells[:],
        technique=STRUCTURED,
        elemShape=HEX,
    )
    part.seedPart(
        size=derived[
            'mesh'
        ][
            'uhpc_seed_size'
        ],
        deviationFactor=0.1,
        minSizeFactor=0.1,
    )
    element_type = mesh.ElemType(
        elemCode=C3D8R,
        elemLibrary=EXPLICIT,
        kinematicSplit=AVERAGE_STRAIN,
        secondOrderAccuracy=OFF,
        hourglassControl=DEFAULT,
        distortionControl=DEFAULT,
    )
    part.setElementType(
        regions=(
            part.cells,
        ),
        elemTypes=(
            element_type,
        ),
    )
    part.generateMesh()

    require(
        len(part.nodes) > 0 and
        len(part.elements) > 0,
        'UHPC_MESH_EMPTY',
    )

    expected_bbox = (
        (
            derived[
                'core_x_min'
            ],
            derived[
                'core_y_min'
            ],
            0.0,
        ),
        (
            derived[
                'core_x_max'
            ],
            derived[
                'core_y_max'
            ],
            derived[
                'plate_length'
            ],
        ),
    )
    actual_bbox = vertex_bbox(
        part.vertices
    )
    require(
        bbox_matches(
            actual_bbox,
            expected_bbox[0],
            expected_bbox[1],
            GEOMETRY_TOL,
        ),
        'UHPC_BBOX_MISMATCH',
    )

    return {
        'part': part,
        'nodes': len(
            part.nodes
        ),
        'elements': len(
            part.elements
        ),
        'bbox': actual_bbox,
    }


def draw_segmented_horizontal(
        sketch,
        boundaries,
        y_value,
        reverse):

    if reverse:
        index = (
            len(boundaries) -
            1
        )

        while index > 0:
            sketch.Line(
                point1=(
                    boundaries[
                        index
                    ],
                    y_value,
                ),
                point2=(
                    boundaries[
                        index - 1
                    ],
                    y_value,
                ),
            )
            index -= 1
    else:
        index = 0

        while index < (
                len(boundaries) -
                1):
            sketch.Line(
                point1=(
                    boundaries[
                        index
                    ],
                    y_value,
                ),
                point2=(
                    boundaries[
                        index + 1
                    ],
                    y_value,
                ),
            )
            index += 1


def find_subplate_face(
        faces,
        x_low,
        x_high,
        y_value,
        name):

    selected = []

    for face in faces:
        centroid = robust_centroid3(
            face
        )

        if abs(
                centroid[1] -
                y_value
        ) > GEOMETRY_TOL:
            continue

        if (
                centroid[0] >
                x_low -
                GEOMETRY_TOL and
                centroid[0] <
                x_high +
                GEOMETRY_TOL):
            selected.append(
                face
            )

    require(
        len(selected) == 1,
        (
            'SUBPLATE_FACE_COUNT_MISMATCH:%s:'
            'EXPECTED=1:ACTUAL=%d|X=%g:%g|Y=%g' % (
                name,
                len(selected),
                x_low,
                x_high,
                y_value,
            )
        ),
    )

    return selected[0]


def edge_vertices(part, edge):
    indices = edge.getVertices()
    points = []

    for index in indices:
        point = part.vertices[
            index
        ].pointOn[0]
        points.append(
            (
                float(point[0]),
                float(point[1]),
                float(point[2]),
            )
        )

    return tuple(
        points
    )


def edge_on_z_plane(
        part,
        edge,
        z_value):

    points = edge_vertices(
        part,
        edge
    )

    if len(points) == 0:
        return False

    for point in points:
        if abs(
                point[2] -
                z_value
        ) > GEOMETRY_TOL:
            return False

    return True


def pbl_height_edges(
        part,
        derived):

    height = derived[
        'pbl_web_height'
    ]
    width = derived[
        'plate_width'
    ]
    result = []

    for edge in part.edges:
        points = edge_vertices(
            part,
            edge,
        )

        if len(points) != 2:
            continue

        dx = abs(
            points[1][0] -
            points[0][0]
        )
        dy = abs(
            points[1][1] -
            points[0][1]
        )
        dz = abs(
            points[1][2] -
            points[0][2]
        )
        x_mid = 0.5 * (
            points[0][0] +
            points[1][0]
        )

        if (
                dx <= GEOMETRY_TOL and
                dz <= GEOMETRY_TOL and
                abs(
                    dy -
                    height
                ) <= GEOMETRY_TOL and
                x_mid >
                GEOMETRY_TOL and
                x_mid <
                width -
                GEOMETRY_TOL):
            result.append(
                edge
            )

    require(
        len(result) > 0,
        'PBL_HEIGHT_EDGE_SELECTION_EMPTY',
    )

    return tuple(
        result
    )


def mesh_node_maps(part):
    label_map = {}
    index_map = {}

    for index, node in enumerate(
            part.nodes):
        label_map[
            int(node.label)
        ] = node
        index_map[
            int(index)
        ] = node

    return (
        label_map,
        index_map,
    )


def nodes_for_element(
        element,
        index_map):

    nodes = []

    for value in element.connectivity:
        index = int(
            value
        )
        require(
            index in index_map,
            (
                'ELEMENT_CONNECTIVITY_INDEX_OUT_OF_RANGE:'
                'ELEMENT=%d|INDEX=%d' % (
                    int(element.label),
                    index,
                )
            ),
        )
        nodes.append(
            index_map[
                index
            ]
        )

    return tuple(
        nodes
    )


def node_array_from_labels(
        part,
        labels,
        name):

    labels = tuple(
        sorted(
            set(
                labels
            )
        )
    )
    require(
        len(labels) > 0,
        'NODE_LABEL_SEQUENCE_EMPTY:%s' %
        name,
    )

    result = part.nodes.sequenceFromLabels(
        labels=labels
    )
    require(
        len(result) == len(labels),
        (
            'NODE_ARRAY_COUNT_MISMATCH:%s:'
            'EXPECTED=%d:ACTUAL=%d' % (
                name,
                len(labels),
                len(result),
            )
        ),
    )

    return result


def element_array_from_labels(
        part,
        labels,
        name):

    labels = tuple(
        sorted(
            set(
                labels
            )
        )
    )
    require(
        len(labels) > 0,
        'ELEMENT_LABEL_SEQUENCE_EMPTY:%s' %
        name,
    )

    result = part.elements.sequenceFromLabels(
        labels=labels
    )
    require(
        len(result) == len(labels),
        (
            'ELEMENT_ARRAY_COUNT_MISMATCH:%s:'
            'EXPECTED=%d:ACTUAL=%d' % (
                name,
                len(labels),
                len(result),
            )
        ),
    )

    return result


def create_pbl_constraint_exclusion_sets(
        part,
        derived):

    pbl_elements = part.sets[
        'UCFT_PBL_WEB_FACES'
    ].elements
    require(
        len(pbl_elements) > 0,
        'PBL_ELEMENT_REGION_EMPTY',
    )

    label_map, index_map = (
        mesh_node_maps(
            part
        )
    )

    root_nodes = {}
    end_nodes = {}
    pbl_node_labels = {}

    for element in pbl_elements:
        nodes = nodes_for_element(
            element,
            index_map,
        )

        for node in nodes:
            label = int(
                node.label
            )
            pbl_node_labels[
                label
            ] = True
            x_value = float(
                node.coordinates[0]
            )
            y_value = float(
                node.coordinates[1]
            )
            z_value = float(
                node.coordinates[2]
            )

            if (
                    abs(y_value) <=
                    GEOMETRY_TOL or
                    abs(
                        y_value -
                        derived[
                            'plate_total_thickness'
                        ]
                    ) <=
                    GEOMETRY_TOL):
                root_nodes[
                    label
                ] = True

            if (
                    abs(z_value) <=
                    GEOMETRY_TOL or
                    abs(
                        z_value -
                        derived[
                            'plate_length'
                        ]
                    ) <=
                    GEOMETRY_TOL):
                end_nodes[
                    label
                ] = True

    forbidden = {}
    forbidden.update(
        root_nodes
    )
    forbidden.update(
        end_nodes
    )

    embedded_labels = []
    excluded_labels = []
    embedded_nodes = {}

    for element in pbl_elements:
        nodes = nodes_for_element(
            element,
            index_map,
        )
        touches_forbidden = False

        for node in nodes:
            if int(
                    node.label
            ) in forbidden:
                touches_forbidden = True
                break

        if touches_forbidden:
            excluded_labels.append(
                int(element.label)
            )
        else:
            embedded_labels.append(
                int(element.label)
            )

            for node in nodes:
                embedded_nodes[
                    int(node.label)
                ] = True

    require(
        len(embedded_labels) > 0,
        'PBL_EMBEDDED_ELEMENT_SET_EMPTY',
    )
    require(
        len(excluded_labels) > 0,
        'PBL_EXCLUDED_ELEMENT_SET_EMPTY',
    )
    require(
        len(embedded_labels) +
        len(excluded_labels) ==
        len(pbl_elements),
        'PBL_ELEMENT_PARTITION_NOT_CONSERVATIVE',
    )
    require(
        len(
            set(
                embedded_nodes.keys()
            ).intersection(
                set(
                    forbidden.keys()
                )
            )
        ) == 0,
        'EMBEDDED_NODE_FORBIDDEN_NODE_INTERSECTION_NOT_ZERO',
    )

    part.Set(
        name='UCFT_PBL_ROOT_NODES',
        nodes=node_array_from_labels(
            part,
            root_nodes.keys(),
            'UCFT_PBL_ROOT_NODES',
        ),
    )
    part.Set(
        name='UCFT_PBL_GS_END_NODES',
        nodes=node_array_from_labels(
            part,
            end_nodes.keys(),
            'UCFT_PBL_GS_END_NODES',
        ),
    )
    part.Set(
        name='UCFT_PBL_FORBIDDEN_EMBEDDED_NODES',
        nodes=node_array_from_labels(
            part,
            forbidden.keys(),
            'UCFT_PBL_FORBIDDEN_EMBEDDED_NODES',
        ),
    )
    part.Set(
        name='UCFT_PBL_EMBEDDED_INTERIOR_ELEMENTS',
        elements=element_array_from_labels(
            part,
            embedded_labels,
            'UCFT_PBL_EMBEDDED_INTERIOR_ELEMENTS',
        ),
    )
    part.Set(
        name=(
            'UCFT_PBL_NONEMBEDDED_'
            'CONSTRAINT_EXCLUSION_ELEMENTS'
        ),
        elements=element_array_from_labels(
            part,
            excluded_labels,
            (
                'UCFT_PBL_NONEMBEDDED_'
                'CONSTRAINT_EXCLUSION_ELEMENTS'
            ),
        ),
    )

    return {
        'all_elements': len(
            pbl_elements
        ),
        'embedded_elements': len(
            embedded_labels
        ),
        'excluded_elements': len(
            excluded_labels
        ),
        'all_pbl_nodes': len(
            pbl_node_labels
        ),
        'root_nodes': len(
            root_nodes
        ),
        'gs_end_nodes': len(
            end_nodes
        ),
        'forbidden_nodes': len(
            forbidden
        ),
        'embedded_nodes': len(
            embedded_nodes
        ),
        'forbidden_intersection': 0,
    }


def build_c_s_shell(
        model,
        derived,
        parameter_core_module):

    ensure_materials(
        model
    )
    validate_staggered_pbl(
        derived
    )

    part_name = 'c-s-shell'
    require(
        part_name not in
        native_sorted_keys(
            model.parts
        ),
        'PART_ALREADY_EXISTS:%s' %
        part_name,
    )

    width = derived[
        'plate_width'
    ]
    height = derived[
        'plate_total_thickness'
    ]
    length = derived[
        'plate_length'
    ]
    pbl_height = derived[
        'pbl_web_height'
    ]

    top_boundaries = (
        layout_boundaries_local(
            derived,
            derived[
                'top_layout'
            ],
        )
    )
    bottom_boundaries = (
        layout_boundaries_local(
            derived,
            derived[
                'bottom_layout'
            ],
        )
    )
    top_positions = (
        top_boundaries[
            1:-1
        ]
    )
    bottom_positions = (
        bottom_boundaries[
            1:-1
        ]
    )

    sketch_name = (
        '__UCFT_PARAMETRIC_C_S_SHELL_PROFILE__'
    )
    sketch = model.ConstrainedSketch(
        name=sketch_name,
        sheetSize=max(
            width,
            height,
        ) * 2.0,
    )

    draw_segmented_horizontal(
        sketch,
        bottom_boundaries,
        0.0,
        False,
    )
    sketch.Line(
        point1=(
            width,
            0.0,
        ),
        point2=(
            width,
            height,
        ),
    )
    draw_segmented_horizontal(
        sketch,
        top_boundaries,
        height,
        True,
    )
    sketch.Line(
        point1=(
            0.0,
            height,
        ),
        point2=(
            0.0,
            0.0,
        ),
    )

    for x_value in bottom_positions:
        sketch.Line(
            point1=(
                x_value,
                0.0,
            ),
            point2=(
                x_value,
                pbl_height,
            ),
        )

    for x_value in top_positions:
        # Use the same +Y sketch direction as the bottom PBL webs.
        # With the shell extrusion direction +Z, this generates +X
        # geometry normals for both top and bottom PBL faces.
        sketch.Line(
            point1=(
                x_value,
                height -
                pbl_height,
            ),
            point2=(
                x_value,
                height,
            ),
        )

    part = model.Part(
        name=part_name,
        dimensionality=THREE_D,
        type=DEFORMABLE_BODY,
    )
    part.BaseShellExtrude(
        sketch=sketch,
        depth=length,
    )
    del model.sketches[
        sketch_name
    ]

    bottom_faces = classify_faces(
        part,
        lambda c: abs(
            c[1]
        ) <= GEOMETRY_TOL,
        'BOTTOM_OUTER_SHELL',
    )
    top_faces = classify_faces(
        part,
        lambda c: abs(
            c[1] -
            height
        ) <= GEOMETRY_TOL,
        'TOP_OUTER_SHELL',
    )
    left_faces = classify_faces(
        part,
        lambda c: abs(
            c[0]
        ) <= GEOMETRY_TOL,
        'LEFT_OUTER_SHELL',
    )
    right_faces = classify_faces(
        part,
        lambda c: abs(
            c[0] -
            width
        ) <= GEOMETRY_TOL,
        'RIGHT_OUTER_SHELL',
    )

    outer_indices = {}
    for face in (
            bottom_faces +
            top_faces +
            left_faces +
            right_faces):
        outer_indices[
            int(face.index)
        ] = True

    pbl_faces = []

    for face in part.faces:
        if int(
                face.index
        ) not in outer_indices:
            pbl_faces.append(
                face
            )

    require(
        len(pbl_faces) ==
        (
            len(top_positions) +
            len(bottom_positions)
        ),
        (
            'PBL_FACE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                (
                    len(top_positions) +
                    len(bottom_positions)
                ),
                len(pbl_faces),
            )
        ),
    )

    create_face_set(
        part,
        'UCFT_OUTER_SHELL_FACES',
        (
            bottom_faces +
            top_faces +
            left_faces +
            right_faces
        ),
    )
    create_face_set(
        part,
        'UCFT_PBL_WEB_FACES',
        tuple(
            pbl_faces
        ),
    )

    # Create all unique shell sections.
    section_thickness = {}

    top_layout = derived[
        'top_layout'
    ]
    bottom_layout = derived[
        'bottom_layout'
    ]

    for index, section_name in enumerate(
            top_layout[
                'section_names']):
        section_thickness[
            section_name
        ] = top_layout[
            'thicknesses'
        ][
            index
        ]

    for index, section_name in enumerate(
            bottom_layout[
                'section_names']):
        section_thickness[
            section_name
        ] = bottom_layout[
            'thicknesses'
        ][
            index
        ]

    left_section = (
        parameter_core_module.
        shell_section_name(
            'Q355',
            (
                derived[
                    'core_x_min'
                ] -
                derived[
                    'plate_x_min'
                ]
            ),
        )
    )
    right_section = (
        parameter_core_module.
        shell_section_name(
            'Q355',
            (
                derived[
                    'plate_x_max'
                ] -
                derived[
                    'core_x_max'
                ]
            ),
        )
    )
    pbl_section = (
        'Q355_PBL_T_%s_MM' %
        parameter_core_module.
        stable_float_token(
            derived[
                'pbl_web_thickness'
            ]
        )
    )
    section_thickness[
        left_section
    ] = (
        derived[
            'core_x_min'
        ] -
        derived[
            'plate_x_min'
        ]
    )
    section_thickness[
        right_section
    ] = (
        derived[
            'plate_x_max'
        ] -
        derived[
            'core_x_max'
        ]
    )
    section_thickness[
        pbl_section
    ] = derived[
        'pbl_web_thickness'
    ]

    for section_name in sorted(
            section_thickness.keys()):
        ensure_shell_section(
            model,
            section_name,
            section_thickness[
                section_name
            ],
        )

    # Assign each top subplate.
    for index in range(
            len(top_boundaries) - 1):
        set_name = (
            'TOP_SUBPLATE_%03d' %
            (
                index + 1
            )
        )
        face = find_subplate_face(
            top_faces,
            top_boundaries[
                index
            ],
            top_boundaries[
                index + 1
            ],
            height,
            set_name,
        )
        face_array = create_face_set(
            part,
            set_name,
            (
                face,
            ),
        )
        part.SectionAssignment(
            region=part.sets[
                set_name
            ],
            sectionName=top_layout[
                'section_names'
            ][
                index
            ],
            offset=0.0,
            offsetType=MIDDLE_SURFACE,
            thicknessAssignment=(
                FROM_SECTION
            ),
        )

    # Assign each bottom subplate.
    for index in range(
            len(bottom_boundaries) - 1):
        set_name = (
            'BOTTOM_SUBPLATE_%03d' %
            (
                index + 1
            )
        )
        face = find_subplate_face(
            bottom_faces,
            bottom_boundaries[
                index
            ],
            bottom_boundaries[
                index + 1
            ],
            0.0,
            set_name,
        )
        create_face_set(
            part,
            set_name,
            (
                face,
            ),
        )
        part.SectionAssignment(
            region=part.sets[
                set_name
            ],
            sectionName=bottom_layout[
                'section_names'
            ][
                index
            ],
            offset=0.0,
            offsetType=MIDDLE_SURFACE,
            thicknessAssignment=(
                FROM_SECTION
            ),
        )

    create_face_set(
        part,
        'SIDE_SHELL_X_NEG',
        left_faces,
    )
    part.SectionAssignment(
        region=part.sets[
            'SIDE_SHELL_X_NEG'
        ],
        sectionName=left_section,
        offset=0.0,
        offsetType=MIDDLE_SURFACE,
        thicknessAssignment=FROM_SECTION,
    )

    create_face_set(
        part,
        'SIDE_SHELL_X_POS',
        right_faces,
    )
    part.SectionAssignment(
        region=part.sets[
            'SIDE_SHELL_X_POS'
        ],
        sectionName=right_section,
        offset=0.0,
        offsetType=MIDDLE_SURFACE,
        thicknessAssignment=FROM_SECTION,
    )

    part.SectionAssignment(
        region=part.sets[
            'UCFT_PBL_WEB_FACES'
        ],
        sectionName=pbl_section,
        offset=0.0,
        offsetType=MIDDLE_SURFACE,
        thicknessAssignment=FROM_SECTION,
    )

    # Side1 follows the controlled counterclockwise outer profile;
    # side2 is the intended inward interface side.
    create_surface(
        part,
        'SHELL_INTERFACE_X_NEG',
        left_faces,
        'SIDE2',
    )
    create_surface(
        part,
        'SHELL_INTERFACE_X_POS',
        right_faces,
        'SIDE2',
    )
    create_surface(
        part,
        'SHELL_INTERFACE_Y_NEG',
        bottom_faces,
        'SIDE2',
    )
    create_surface(
        part,
        'SHELL_INTERFACE_Y_POS',
        top_faces,
        'SIDE2',
    )

    load_edges = []
    fix_edges = []

    for edge in part.edges:
        if edge_on_z_plane(
                part,
                edge,
                0.0):
            load_edges.append(
                edge
            )

        if edge_on_z_plane(
                part,
                edge,
                length):
            fix_edges.append(
                edge
            )

    create_edge_surface(
        part,
        'SHELL_END_LOAD',
        tuple(
            load_edges
        ),
        'SIDE1',
    )
    create_edge_surface(
        part,
        'SHELL_END_FIX',
        tuple(
            fix_edges
        ),
        'SIDE1',
    )

    part.setMeshControls(
        regions=part.faces[:],
        technique=STRUCTURED,
        elemShape=QUAD,
    )
    part.seedPart(
        size=derived[
            'mesh'
        ][
            'shell_seed_size'
        ],
        deviationFactor=0.1,
        minSizeFactor=0.1,
    )

    height_edges = pbl_height_edges(
        part,
        derived,
    )
    part.seedEdgeByNumber(
        edges=edge_array_from_edges(
            part,
            height_edges,
            'PBL_HEIGHT_SEED_EDGES',
        ),
        number=derived[
            'pbl_height_divisions'
        ],
        constraint=FIXED,
    )

    element_type = mesh.ElemType(
        elemCode=S4R,
        elemLibrary=EXPLICIT,
        secondOrderAccuracy=OFF,
        hourglassControl=DEFAULT,
    )
    part.setElementType(
        regions=(
            part.faces,
        ),
        elemTypes=(
            element_type,
        ),
    )
    part.generateMesh()

    require(
        len(part.nodes) > 0 and
        len(part.elements) > 0,
        'SHELL_MESH_EMPTY',
    )

    exclusion = (
        create_pbl_constraint_exclusion_sets(
            part,
            derived,
        )
    )

    expected_bbox = (
        (
            0.0,
            0.0,
            0.0,
        ),
        (
            width,
            height,
            length,
        ),
    )
    actual_bbox = vertex_bbox(
        part.vertices
    )
    require(
        bbox_matches(
            actual_bbox,
            expected_bbox[0],
            expected_bbox[1],
            GEOMETRY_TOL,
        ),
        'SHELL_BBOX_MISMATCH',
    )

    return {
        'part': part,
        'nodes': len(
            part.nodes
        ),
        'elements': len(
            part.elements
        ),
        'faces': len(
            part.faces
        ),
        'pbl_faces': len(
            pbl_faces
        ),
        'top_pbl_count': len(
            top_positions
        ),
        'bottom_pbl_count': len(
            bottom_positions
        ),
        'load_end_edges': len(
            load_edges
        ),
        'fix_end_edges': len(
            fix_edges
        ),
        'bbox': actual_bbox,
        'exclusion': exclusion,
        'section_count': len(
            section_thickness
        ),
    }


def create_assembly_and_embedded(
        model,
        derived,
        core_result,
        shell_result):

    assembly = model.rootAssembly
    assembly.DatumCsysByDefault(
        CARTESIAN
    )

    core_instance = assembly.Instance(
        name='C-C-1',
        part=core_result[
            'part'
        ],
        dependent=ON,
    )
    shell_instance = assembly.Instance(
        name='C-S-SHELL-1',
        part=shell_result[
            'part'
        ],
        dependent=ON,
    )
    assembly.translate(
        instanceList=(
            'C-S-SHELL-1',
        ),
        vector=(
            -derived[
                'plate_width'
            ] /
            2.0,
            -derived[
                'plate_total_thickness'
            ] /
            2.0,
            0.0,
        ),
    )
    assembly.regenerate()

    embedded_region = shell_instance.sets[
        'UCFT_PBL_EMBEDDED_INTERIOR_ELEMENTS'
    ]
    host_region = core_instance.sets[
        'C'
    ]

    require(
        len(
            embedded_region.elements
        ) > 0,
        'ASSEMBLY_EMBEDDED_REGION_EMPTY',
    )
    require(
        len(
            host_region.elements
        ) > 0,
        'ASSEMBLY_HOST_REGION_EMPTY',
    )

    model.EmbeddedRegion(
        name='EMBED_PBL_IN_UHPC',
        embeddedRegion=embedded_region,
        hostRegion=host_region,
        weightFactorTolerance=1.0e-6,
        absoluteTolerance=0.0,
        fractionalTolerance=0.05,
        toleranceMethod=BOTH,
    )

    return {
        'assembly': assembly,
        'core_instance': (
            core_instance
        ),
        'shell_instance': (
            shell_instance
        ),
        'embedded_elements': len(
            embedded_region.elements
        ),
        'host_elements': len(
            host_region.elements
        ),
    }

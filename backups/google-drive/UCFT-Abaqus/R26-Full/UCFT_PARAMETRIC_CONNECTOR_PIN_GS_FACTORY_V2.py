# -*- coding: ascii -*-
from __future__ import print_function

from abaqusConstants import *
import math
import mesh


MODULE_NAME = (
    'UCFT_PARAMETRIC_CONNECTOR_PIN_GS_FACTORY_V2.py'
)
MODULE_REVISION = 2
MODULE_BUILD_MARKER = (
    'UCFT_PARAMETER_DRIVEN_GS_AND_SUPPORT_ASSEMBLY_'
    'WITH_REFERENCE_LOCKED_PART25_PART27_GEOMETRY'
)

GEOMETRY_TOL = 1.0e-6
POSITION_TOL = 1.0e-7

PART25_REFERENCE_BBOX_LOW = (
    -175.0,
    -80.0,
    0.0,
)
PART25_REFERENCE_BBOX_HIGH = (
    155.0,
    80.0,
    20.0,
)
PART25_REFERENCE_HOLE_CENTER = (
    -120.0,
    0.0,
)
PART25_REFERENCE_HOLE_RADIUS = 25.0
PART25_REFERENCE_EXTRUSION_MID = 10.0
PART25_REFERENCE_SEED_SIZE = 10.0
PART25_REFERENCE_NODE_COUNT = 1671
PART25_REFERENCE_ELEMENT_COUNT = 960

PART27_REFERENCE_RADIUS = 25.0
PART27_REFERENCE_LENGTH = 260.0
PART27_REFERENCE_HALF_LENGTH = 130.0
PART27_REFERENCE_SEED_SIZE = 10.0
PART27_REFERENCE_NODE_COUNT = 1107
PART27_REFERENCE_ELEMENT_COUNT = 832
PART27_REFERENCE_BBOX_LOW = (
    -25.0,
    -130.0,
    -25.0,
)
PART27_REFERENCE_BBOX_HIGH = (
    25.0,
    130.0,
    25.0,
)

GS_REFERENCE_SECTION_SOURCE_MODEL = (
    'UCFT_T120_GS_EXPLICIT'
)
GS_REFERENCE_SECTION_SOURCE_NAME = (
    'Section-1-_PICKEDSET4'
)
GS_TARGET_SECTION_NAME = (
    'GS_GENERAL_STIFFNESS'
)
GS_INNER_HALF_BAND_RATIO_TO_TOTAL_DEPTH = (
    0.125
)
GS_TARGET_MESH_SIZE = 6.25


class SupportFactoryError(Exception):
    pass


def fail(message):
    raise SupportFactoryError(message)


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


def close(
        first,
        second,
        tolerance=GEOMETRY_TOL):

    return abs(
        float(first) -
        float(second)
    ) <= tolerance


def vertex_bbox(vertices):
    bbox = vertices.getBoundingBox()

    return (
        tuple(
            float(value)
            for value in bbox[
                'low'
            ]
        ),
        tuple(
            float(value)
            for value in bbox[
                'high'
            ]
        ),
    )


def bbox_matches(
        actual,
        expected_low,
        expected_high,
        tolerance=GEOMETRY_TOL):

    for index in range(3):
        if not close(
                actual[0][index],
                expected_low[index],
                tolerance):
            return False

        if not close(
                actual[1][index],
                expected_high[index],
                tolerance):
            return False

    return True


def face_array_from_points(
        part,
        points,
        expected_count,
        name):

    arguments = tuple(
        (
            (
                float(point[0]),
                float(point[1]),
                float(point[2]),
            ),
        )
        for point in points
    )
    result = part.faces.findAt(
        *arguments
    )

    require(
        len(result) ==
        int(expected_count),
        (
            'FACE_POINT_SELECTION_COUNT_MISMATCH:%s:'
            'EXPECTED=%d:ACTUAL=%d' % (
                name,
                int(expected_count),
                len(result),
            )
        ),
    )

    return result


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
    point = face.pointOn[0]

    return (
        float(point[0]),
        float(point[1]),
        float(point[2]),
    )


def edge_point_on(edge):
    point = edge.pointOn[0]

    return (
        float(point[0]),
        float(point[1]),
        float(point[2]),
    )


def face_array_from_faces(
        part,
        faces,
        name):

    arguments = tuple(
        (
            face_point_on(
                face
            ),
        )
        for face in faces
    )
    require(
        len(arguments) > 0,
        'FACE_ARRAY_SOURCE_EMPTY:%s' %
        name,
    )
    result = part.faces.findAt(
        *arguments
    )
    require(
        len(result) ==
        len(faces),
        (
            'FACE_ARRAY_COUNT_MISMATCH:%s:'
            'EXPECTED=%d:ACTUAL=%d' % (
                name,
                len(faces),
                len(result),
            )
        ),
    )

    return result


def edge_array_from_edges(
        part,
        edges,
        name):

    arguments = tuple(
        (
            edge_point_on(
                edge
            ),
        )
        for edge in edges
    )
    require(
        len(arguments) > 0,
        'EDGE_ARRAY_SOURCE_EMPTY:%s' %
        name,
    )
    result = part.edges.findAt(
        *arguments
    )
    require(
        len(result) ==
        len(edges),
        (
            'EDGE_ARRAY_COUNT_MISMATCH:%s:'
            'EXPECTED=%d:ACTUAL=%d' % (
                name,
                len(edges),
                len(result),
            )
        ),
    )

    return result


def create_face_surface(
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
        tuple(
            faces
        ),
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
            'UNKNOWN_FACE_SURFACE_SIDE:%s' %
            side
        )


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
        tuple(
            edges
        ),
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


def classify_faces_by_coordinate(
        part,
        axis,
        coordinate,
        name):

    faces = []

    for face in part.faces:
        centroid = robust_centroid3(
            face
        )

        if close(
                centroid[
                    axis
                ],
                coordinate):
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


def ensure_q355_solid_section(model):
    require(
        'Q355' in native_sorted_keys(
            model.materials
        ),
        'Q355_MATERIAL_NOT_PRESENT',
    )

    if 'Q355_PARAMETER_SOLID' not in (
            native_sorted_keys(
                model.sections
            )):
        model.HomogeneousSolidSection(
            name='Q355_PARAMETER_SOLID',
            material='Q355',
            thickness=None,
        )


def assign_all_cells(
        part,
        set_name,
        section_name):

    require(
        set_name not in
        native_sorted_keys(
            part.sets
        ),
        'SOLID_SET_NAME_COLLISION:%s' %
        set_name,
    )
    require(
        len(part.cells) > 0,
        'SOLID_PART_HAS_NO_CELLS:%s' %
        part.name,
    )

    part.Set(
        name=set_name,
        cells=part.cells[:],
    )
    part.SectionAssignment(
        region=part.sets[
            set_name
        ],
        sectionName=section_name,
        thicknessAssignment=FROM_SECTION,
    )


def mesh_solid_reference_part(
        part,
        seed_size,
        expected_nodes,
        expected_elements,
        part_name):

    part.setMeshControls(
        regions=part.cells[:],
        technique=STRUCTURED,
        elemShape=HEX,
    )
    part.seedPart(
        size=float(
            seed_size
        ),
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
        len(part.nodes) ==
        int(expected_nodes),
        (
            'REFERENCE_PART_NODE_COUNT_MISMATCH:%s:'
            'EXPECTED=%d:ACTUAL=%d' % (
                part_name,
                int(expected_nodes),
                len(part.nodes),
            )
        ),
    )
    require(
        len(part.elements) ==
        int(expected_elements),
        (
            'REFERENCE_PART_ELEMENT_COUNT_MISMATCH:%s:'
            'EXPECTED=%d:ACTUAL=%d' % (
                part_name,
                int(expected_elements),
                len(part.elements),
            )
        ),
    )


def validate_reference_support_geometry_contract():
    require(
        close(
            PART25_REFERENCE_HOLE_RADIUS,
            PART27_REFERENCE_RADIUS,
        ),
        (
            'REFERENCE_PIN_HOLE_RADIUS_MISMATCH:'
            'HOLE=%g|PIN=%g' % (
                PART25_REFERENCE_HOLE_RADIUS,
                PART27_REFERENCE_RADIUS,
            )
        ),
    )
    require(
        close(
            PART27_REFERENCE_LENGTH,
            2.0 *
            PART27_REFERENCE_HALF_LENGTH,
        ),
        'REFERENCE_PIN_LENGTH_HALF_LENGTH_MISMATCH',
    )


def build_reference_locked_part25_part27(
        model,
        exact_recipe_module,
        execution_token):

    validate_reference_support_geometry_contract()
    ensure_q355_solid_section(
        model
    )

    require(
        'Part-25' not in
        native_sorted_keys(
            model.parts
        ),
        'PART_ALREADY_EXISTS:Part-25',
    )
    require(
        'Part-27' not in
        native_sorted_keys(
            model.parts
        ),
        'PART_ALREADY_EXISTS:Part-27',
    )

    exact_recipe_module.build_part_25(
        model,
        'T120',
        False,
        execution_token,
    )
    exact_recipe_module.build_part_27(
        model,
        'T120',
        False,
        execution_token,
    )

    require(
        'Part-25' in
        native_sorted_keys(
            model.parts
        ),
        'REFERENCE_RECIPE_DID_NOT_CREATE_PART25',
    )
    require(
        'Part-27' in
        native_sorted_keys(
            model.parts
        ),
        'REFERENCE_RECIPE_DID_NOT_CREATE_PART27',
    )

    connector = model.parts[
        'Part-25'
    ]
    pin = model.parts[
        'Part-27'
    ]

    require(
        bbox_matches(
            vertex_bbox(
                connector.vertices
            ),
            PART25_REFERENCE_BBOX_LOW,
            PART25_REFERENCE_BBOX_HIGH,
        ),
        'PART25_REFERENCE_BBOX_MISMATCH',
    )
    require(
        bbox_matches(
            vertex_bbox(
                pin.vertices
            ),
            PART27_REFERENCE_BBOX_LOW,
            PART27_REFERENCE_BBOX_HIGH,
        ),
        'PART27_REFERENCE_BBOX_MISMATCH',
    )

    assign_all_cells(
        connector,
        'UCFT_ALL_PART25_CELLS',
        'Q355_PARAMETER_SOLID',
    )
    assign_all_cells(
        pin,
        'UCFT_ALL_PART27_CELLS',
        'Q355_PARAMETER_SOLID',
    )

    hole_points = []
    for angle in (
            45.0,
            135.0,
            225.0,
            315.0):
        radians = math.radians(
            angle
        )
        hole_points.append(
            (
                PART25_REFERENCE_HOLE_CENTER[0] +
                PART25_REFERENCE_HOLE_RADIUS *
                math.cos(
                    radians
                ),
                PART25_REFERENCE_HOLE_CENTER[1] +
                PART25_REFERENCE_HOLE_RADIUS *
                math.sin(
                    radians
                ),
                PART25_REFERENCE_EXTRUSION_MID,
            )
        )

    hole_faces = face_array_from_points(
        connector,
        tuple(
            hole_points
        ),
        4,
        'CONNECTOR_HOLE_WALL',
    )
    connector.Surface(
        name='CONNECTOR_HOLE_WALL',
        side1Faces=hole_faces,
    )

    back_faces = face_array_from_points(
        connector,
        (
            (
                -20.0,
                -12.5,
                10.0,
            ),
            (
                -20.0,
                12.5,
                10.0,
            ),
        ),
        2,
        'CONNECTOR_TIE_BACK',
    )
    lower_faces = face_array_from_points(
        connector,
        (
            (
                67.5,
                -25.0,
                10.0,
            ),
        ),
        1,
        'CONNECTOR_TIE_LOWER',
    )
    upper_faces = face_array_from_points(
        connector,
        (
            (
                67.5,
                25.0,
                10.0,
            ),
        ),
        1,
        'CONNECTOR_TIE_UPPER',
    )

    connector.Surface(
        name='CONNECTOR_TIE_BACK',
        side1Faces=back_faces,
    )
    connector.Surface(
        name='CONNECTOR_TIE_LOWER',
        side1Faces=lower_faces,
    )
    connector.Surface(
        name='CONNECTOR_TIE_UPPER',
        side1Faces=upper_faces,
    )

    cylinder_points = []
    for local_y in (
            -65.0,
            65.0):
        for angle in (
                45.0,
                135.0,
                225.0,
                315.0):
            radians = math.radians(
                angle
            )
            cylinder_points.append(
                (
                    PART27_REFERENCE_RADIUS *
                    math.cos(
                        radians
                    ),
                    local_y,
                    PART27_REFERENCE_RADIUS *
                    math.sin(
                        radians
                    ),
                )
            )

    cylinder_faces = face_array_from_points(
        pin,
        tuple(
            cylinder_points
        ),
        8,
        'PIN_CYLINDRICAL_CONTACT',
    )
    pin.Surface(
        name='PIN_CYLINDRICAL_CONTACT',
        side1Faces=cylinder_faces,
    )

    local_y_positive = (
        classify_faces_by_coordinate(
            pin,
            1,
            PART27_REFERENCE_HALF_LENGTH,
            'PIN_SUPPORT_END_LOCAL_Y_POS',
        )
    )
    local_y_negative = (
        classify_faces_by_coordinate(
            pin,
            1,
            -PART27_REFERENCE_HALF_LENGTH,
            'PIN_SUPPORT_END_LOCAL_Y_NEG',
        )
    )
    create_face_surface(
        pin,
        'PIN_SUPPORT_END_LOCAL_Y_POS',
        local_y_positive,
        'SIDE1',
    )
    create_face_surface(
        pin,
        'PIN_SUPPORT_END_LOCAL_Y_NEG',
        local_y_negative,
        'SIDE1',
    )

    mesh_solid_reference_part(
        connector,
        PART25_REFERENCE_SEED_SIZE,
        PART25_REFERENCE_NODE_COUNT,
        PART25_REFERENCE_ELEMENT_COUNT,
        'Part-25',
    )
    mesh_solid_reference_part(
        pin,
        PART27_REFERENCE_SEED_SIZE,
        PART27_REFERENCE_NODE_COUNT,
        PART27_REFERENCE_ELEMENT_COUNT,
        'Part-27',
    )

    return {
        'connector': connector,
        'pin': pin,
        'connector_nodes': len(
            connector.nodes
        ),
        'connector_elements': len(
            connector.elements
        ),
        'pin_nodes': len(
            pin.nodes
        ),
        'pin_elements': len(
            pin.elements
        ),
        'geometry_authority': (
            'REFERENCE_LOCKED_T120_EXACT_RECIPE'
        ),
    }


def derive_gs_mesh_contract(
        width,
        depth):

    width = float(
        width
    )
    depth = float(
        depth
    )
    require(
        width > 0.0 and
        depth > 0.0,
        'GS_DIMENSION_NOT_POSITIVE',
    )

    half_depth = (
        depth /
        2.0
    )
    inner_half_band = (
        depth *
        GS_INNER_HALF_BAND_RATIO_TO_TOTAL_DEPTH
    )
    require(
        inner_half_band >
        GEOMETRY_TOL and
        inner_half_band <
        half_depth -
        GEOMETRY_TOL,
        'GS_INNER_HALF_BAND_INVALID',
    )

    horizontal_exact = (
        width /
        GS_TARGET_MESH_SIZE
    )
    outer_exact = (
        (
            half_depth -
            inner_half_band
        ) /
        GS_TARGET_MESH_SIZE
    )
    inner_exact = (
        inner_half_band /
        GS_TARGET_MESH_SIZE
    )

    x_divisions = int(
        round(
            horizontal_exact
        )
    )
    outer_divisions = int(
        round(
            outer_exact
        )
    )
    inner_divisions = int(
        round(
            inner_exact
        )
    )

    require(
        x_divisions >= 1 and
        close(
            horizontal_exact,
            x_divisions,
            1.0e-8,
        ),
        (
            'GS_WIDTH_NOT_DIVISIBLE_BY_TARGET_MESH:'
            'WIDTH=%g|SIZE=%g|RAW=%g' % (
                width,
                GS_TARGET_MESH_SIZE,
                horizontal_exact,
            )
        ),
    )
    require(
        outer_divisions >= 1 and
        close(
            outer_exact,
            outer_divisions,
            1.0e-8,
        ),
        (
            'GS_OUTER_BAND_NOT_DIVISIBLE_BY_TARGET_MESH:'
            'DEPTH=%g|INNER_HALF=%g|SIZE=%g|RAW=%g' % (
                depth,
                inner_half_band,
                GS_TARGET_MESH_SIZE,
                outer_exact,
            )
        ),
    )
    require(
        inner_divisions >= 1 and
        close(
            inner_exact,
            inner_divisions,
            1.0e-8,
        ),
        (
            'GS_INNER_BAND_NOT_DIVISIBLE_BY_TARGET_MESH:'
            'INNER_HALF=%g|SIZE=%g|RAW=%g' % (
                inner_half_band,
                GS_TARGET_MESH_SIZE,
                inner_exact,
            )
        ),
    )

    total_y_divisions = (
        2 *
        outer_divisions +
        2 *
        inner_divisions
    )
    expected_elements = (
        x_divisions *
        total_y_divisions
    )
    expected_nodes = (
        (
            x_divisions +
            1
        ) *
        (
            total_y_divisions +
            1
        )
    )

    return {
        'half_width': (
            width /
            2.0
        ),
        'half_depth': half_depth,
        'inner_half_band': (
            inner_half_band
        ),
        'x_divisions': x_divisions,
        'outer_y_divisions': (
            outer_divisions
        ),
        'inner_y_divisions': (
            inner_divisions
        ),
        'total_y_divisions': (
            total_y_divisions
        ),
        'expected_elements': (
            expected_elements
        ),
        'expected_nodes': (
            expected_nodes
        ),
    }


def ensure_gs_section(
        target_model,
        source_model):

    require(
        GS_REFERENCE_SECTION_SOURCE_NAME in
        native_sorted_keys(
            source_model.sections
        ),
        (
            'GS_SOURCE_SECTION_NOT_PRESENT:%s' %
            GS_REFERENCE_SECTION_SOURCE_NAME
        ),
    )

    if GS_TARGET_SECTION_NAME not in (
            native_sorted_keys(
                target_model.sections
            )):
        target_model.Section(
            name=GS_TARGET_SECTION_NAME,
            objectToCopy=source_model.sections[
                GS_REFERENCE_SECTION_SOURCE_NAME
            ],
        )


def build_parameterized_gs(
        target_model,
        source_model,
        derived):

    ensure_gs_section(
        target_model,
        source_model,
    )

    require(
        'GS_SHELL_PART_V23' not in
        native_sorted_keys(
            target_model.parts
        ),
        'PART_ALREADY_EXISTS:GS_SHELL_PART_V23',
    )

    width = derived[
        'gs_width'
    ]
    depth = derived[
        'gs_depth'
    ]
    mesh_contract = (
        derive_gs_mesh_contract(
            width,
            depth,
        )
    )

    half_width = mesh_contract[
        'half_width'
    ]
    half_depth = mesh_contract[
        'half_depth'
    ]
    inner_half = mesh_contract[
        'inner_half_band'
    ]

    base_sketch_name = (
        '__UCFT_PARAMETERIZED_GS_BASE__'
    )
    sketch = target_model.ConstrainedSketch(
        name=base_sketch_name,
        sheetSize=max(
            width,
            depth,
        ) * 2.0,
    )
    sketch.rectangle(
        point1=(
            -half_width,
            -half_depth,
        ),
        point2=(
            half_width,
            half_depth,
        ),
    )

    part = target_model.Part(
        name='GS_SHELL_PART_V23',
        dimensionality=THREE_D,
        type=DEFORMABLE_BODY,
    )
    part.BaseShell(
        sketch=sketch
    )
    del target_model.sketches[
        base_sketch_name
    ]

    partition_sketch_name = (
        '__UCFT_PARAMETERIZED_GS_PARTITION__'
    )
    partition = target_model.ConstrainedSketch(
        name=partition_sketch_name,
        sheetSize=max(
            width,
            depth,
        ) * 2.0,
    )

    for y_value in (
            -inner_half,
            0.0,
            inner_half):
        partition.Line(
            point1=(
                -half_width,
                y_value,
            ),
            point2=(
                half_width,
                y_value,
            ),
        )

    part.PartitionFaceBySketch(
        faces=part.faces[:],
        sketch=partition,
    )
    del target_model.sketches[
        partition_sketch_name
    ]

    require(
        len(part.faces) == 4,
        (
            'GS_FACE_COUNT_MISMATCH:'
            'EXPECTED=4:ACTUAL=%d' %
            len(part.faces)
        ),
    )

    part.Set(
        name='GS_ALL_FACES',
        faces=part.faces[:],
    )
    part.SectionAssignment(
        region=part.sets[
            'GS_ALL_FACES'
        ],
        sectionName=(
            GS_TARGET_SECTION_NAME
        ),
        offset=0.0,
        offsetType=MIDDLE_SURFACE,
        thicknessAssignment=FROM_SECTION,
    )

    neg_faces = []
    pos_faces = []
    mid_edges = []

    for face in part.faces:
        centroid = robust_centroid3(
            face
        )

        if centroid[1] < (
                -inner_half +
                GEOMETRY_TOL):
            neg_faces.append(
                face
            )

        if centroid[1] > (
                inner_half -
                GEOMETRY_TOL):
            pos_faces.append(
                face
            )

    for edge in part.edges:
        point = edge.pointOn[0]

        if close(
                point[1],
                0.0):
            mid_edges.append(
                edge
            )

    require(
        len(neg_faces) == 1,
        'GS_NEGY_FACE_COUNT_NOT_ONE',
    )
    require(
        len(pos_faces) == 1,
        'GS_POSY_FACE_COUNT_NOT_ONE',
    )
    require(
        len(mid_edges) == 1,
        'GS_MIDLINE_EDGE_COUNT_NOT_ONE',
    )

    create_face_surface(
        part,
        'GS_TIE_NEGY',
        tuple(
            neg_faces
        ),
        'SIDE1',
    )
    create_face_surface(
        part,
        'GS_TIE_POSY',
        tuple(
            pos_faces
        ),
        'SIDE1',
    )
    create_face_surface(
        part,
        'GS_COMPLETE_FACE',
        tuple(
            part.faces
        ),
        'SIDE1',
    )
    create_edge_surface(
        part,
        'GS_MIDLINE',
        tuple(
            mid_edges
        ),
        'SIDE1',
    )

    horizontal_edges = []
    vertical_outer_edges = []
    vertical_inner_edges = []

    for edge in part.edges:
        size = float(
            edge.getSize()
        )

        if close(
                size,
                width):
            horizontal_edges.append(
                edge
            )
        elif close(
                size,
                (
                    half_depth -
                    inner_half
                )):
            vertical_outer_edges.append(
                edge
            )
        elif close(
                size,
                inner_half):
            vertical_inner_edges.append(
                edge
            )

    require(
        len(horizontal_edges) == 5,
        (
            'GS_HORIZONTAL_EDGE_COUNT_MISMATCH:'
            'EXPECTED=5:ACTUAL=%d' %
            len(horizontal_edges)
        ),
    )
    require(
        len(vertical_outer_edges) == 4,
        (
            'GS_OUTER_VERTICAL_EDGE_COUNT_MISMATCH:'
            'EXPECTED=4:ACTUAL=%d' %
            len(vertical_outer_edges)
        ),
    )
    require(
        len(vertical_inner_edges) == 4,
        (
            'GS_INNER_VERTICAL_EDGE_COUNT_MISMATCH:'
            'EXPECTED=4:ACTUAL=%d' %
            len(vertical_inner_edges)
        ),
    )

    part.setMeshControls(
        regions=part.faces[:],
        technique=STRUCTURED,
        elemShape=QUAD,
    )
    part.seedEdgeByNumber(
        edges=edge_array_from_edges(
            part,
            tuple(
                horizontal_edges
            ),
            'GS_HORIZONTAL_EDGES',
        ),
        number=mesh_contract[
            'x_divisions'
        ],
        constraint=FIXED,
    )
    part.seedEdgeByNumber(
        edges=edge_array_from_edges(
            part,
            tuple(
                vertical_outer_edges
            ),
            'GS_OUTER_VERTICAL_EDGES',
        ),
        number=mesh_contract[
            'outer_y_divisions'
        ],
        constraint=FIXED,
    )
    part.seedEdgeByNumber(
        edges=edge_array_from_edges(
            part,
            tuple(
                vertical_inner_edges
            ),
            'GS_INNER_VERTICAL_EDGES',
        ),
        number=mesh_contract[
            'inner_y_divisions'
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
        len(part.nodes) ==
        mesh_contract[
            'expected_nodes'
        ],
        (
            'GS_NODE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                mesh_contract[
                    'expected_nodes'
                ],
                len(part.nodes),
            )
        ),
    )
    require(
        len(part.elements) ==
        mesh_contract[
            'expected_elements'
        ],
        (
            'GS_ELEMENT_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                mesh_contract[
                    'expected_elements'
                ],
                len(part.elements),
            )
        ),
    )

    return {
        'part': part,
        'mesh_contract': mesh_contract,
        'nodes': len(
            part.nodes
        ),
        'elements': len(
            part.elements
        ),
        'bbox': vertex_bbox(
            part.vertices
        ),
    }


def instance_records_from_derived(
        derived):

    support = derived[
        'supports'
    ]
    count = support[
        'station_count_per_side'
    ]
    records = []

    for index in range(
            count):
        number = (
            index +
            1
        )
        records.append(
            {
                'connector_name': (
                    'PART-25-L-%02d' %
                    number
                ),
                'connector_x': support[
                    'connector_x_left'
                ],
                'connector_z': support[
                    'connector_z_left'
                ][
                    index
                ],
                'connector_rotate_right': (
                    False
                ),
                'pin_name': (
                    'PART-27-L-%02d' %
                    number
                ),
                'pin_x': support[
                    'pin_x_left'
                ],
                'pin_z': support[
                    'pin_z_left'
                ][
                    index
                ],
                'side': 'LEFT',
            }
        )
        records.append(
            {
                'connector_name': (
                    'PART-25-R-%02d' %
                    number
                ),
                'connector_x': support[
                    'connector_x_right'
                ],
                'connector_z': support[
                    'connector_z_right'
                ][
                    index
                ],
                'connector_rotate_right': (
                    True
                ),
                'pin_name': (
                    'PART-27-R-%02d' %
                    number
                ),
                'pin_x': support[
                    'pin_x_right'
                ],
                'pin_z': support[
                    'pin_z_right'
                ][
                    index
                ],
                'side': 'RIGHT',
            }
        )

    records.sort(
        key=lambda item: (
            item[
                'connector_name'
            ]
        )
    )

    return tuple(
        records
    )


def add_support_and_gs_instances(
        model,
        derived):

    assembly = model.rootAssembly
    records = instance_records_from_derived(
        derived
    )

    connector_names = []
    pin_names = []

    for record in records:
        connector_name = record[
            'connector_name'
        ]
        pin_name = record[
            'pin_name'
        ]

        assembly.Instance(
            name=connector_name,
            part=model.parts[
                'Part-25'
            ],
            dependent=ON,
        )
        assembly.translate(
            instanceList=(
                connector_name,
            ),
            vector=(
                record[
                    'connector_x'
                ],
                0.0,
                record[
                    'connector_z'
                ],
            ),
        )

        if record[
                'connector_rotate_right']:
            assembly.rotate(
                instanceList=(
                    connector_name,
                ),
                axisPoint=(
                    record[
                        'connector_x'
                    ],
                    0.0,
                    record[
                        'connector_z'
                    ],
                ),
                axisDirection=(
                    0.0,
                    1.0,
                    0.0,
                ),
                angle=180.0,
            )

        assembly.Instance(
            name=pin_name,
            part=model.parts[
                'Part-27'
            ],
            dependent=ON,
        )
        assembly.translate(
            instanceList=(
                pin_name,
            ),
            vector=(
                record[
                    'pin_x'
                ],
                0.0,
                record[
                    'pin_z'
                ],
            ),
        )
        assembly.rotate(
            instanceList=(
                pin_name,
            ),
            axisPoint=(
                record[
                    'pin_x'
                ],
                0.0,
                record[
                    'pin_z'
                ],
            ),
            axisDirection=(
                -1.0,
                0.0,
                0.0,
            ),
            angle=90.0,
        )

        connector_names.append(
            connector_name
        )
        pin_names.append(
            pin_name
        )

    assembly.Instance(
        name='GS_LOAD-1',
        part=model.parts[
            'GS_SHELL_PART_V23'
        ],
        dependent=ON,
    )
    assembly.Instance(
        name='GS_FIX-1',
        part=model.parts[
            'GS_SHELL_PART_V23'
        ],
        dependent=ON,
    )
    assembly.translate(
        instanceList=(
            'GS_FIX-1',
        ),
        vector=(
            0.0,
            0.0,
            derived[
                'plate_length'
            ],
        ),
    )
    assembly.regenerate()

    expected_connector_count = (
        2 *
        derived[
            'supports'
        ][
            'station_count_per_side'
        ]
    )
    expected_pin_count = (
        expected_connector_count
    )
    expected_instance_count = (
        2 +
        expected_connector_count +
        expected_pin_count +
        2
    )

    require(
        len(connector_names) ==
        expected_connector_count,
        'CONNECTOR_INSTANCE_COUNT_MISMATCH',
    )
    require(
        len(pin_names) ==
        expected_pin_count,
        'PIN_INSTANCE_COUNT_MISMATCH',
    )
    require(
        len(assembly.instances) ==
        expected_instance_count,
        (
            'FULL_GEOMETRY_INSTANCE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                expected_instance_count,
                len(
                    assembly.instances
                ),
            )
        ),
    )

    return {
        'connector_names': tuple(
            connector_names
        ),
        'pin_names': tuple(
            pin_names
        ),
        'gs_names': (
            'GS_LOAD-1',
            'GS_FIX-1',
        ),
        'expected_instance_count': (
            expected_instance_count
        ),
        'records': records,
    }

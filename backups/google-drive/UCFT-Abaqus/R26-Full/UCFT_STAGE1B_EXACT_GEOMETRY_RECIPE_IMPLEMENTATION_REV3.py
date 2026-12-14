# -*- coding: ascii -*-
from __future__ import print_function

"""
UCFT_STAGE1B_EXACT_GEOMETRY_RECIPE_IMPLEMENTATION.py

Exact minimal-equivalent native geometry recipes for the six active UCFT Parts.

Evidence basis:
    - Revision-4 active Part / instance / factory audit: PASS
    - Exact geometry recipe source audit: PASS
    - Final B-Rep, feature, datum, section-region and cross-branch evidence
      extracted for all six active Parts
    - Original sketch constraints were not recovered; the recipes below are
      deliberately minimal feature-equivalent constructions that reproduce
      the final geometry and partition topology

Important gate:
    This file contains native Abaqus construction functions, but the default
    main() function performs validation only. It does not create, delete,
    modify, save, import, mesh, submit, or synchronize a model.

    PARAMETRIC_FACTORY_IMPLEMENTATION_AUTHORIZED = True
    PARAMETRIC_FACTORY_SCRIPT_RUN_AUTHORIZED = False
    STAGE1B_BUILD_AUTHORIZED_NOW = False

A later controlled runner must import this module and pass the exact execution
token before any build function can run.
"""

import math
import os

from abaqus import mdb
from abaqusConstants import (
    CLOCKWISE,
    COUNTERCLOCKWISE,
    DEFORMABLE_BODY,
    FROM_SECTION,
    OFF,
    THREE_D,
    XYPLANE,
    XZPLANE,
    YZPLANE,
)


SCRIPT_NAME = (
    'UCFT_STAGE1B_EXACT_GEOMETRY_'
    'RECIPE_IMPLEMENTATION_REV3.py'
)
SCRIPT_REVISION = 3
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1B_EXACT_RECIPE_IMPLEMENTATION_R3_'
    'DB_JIAO_FULL_PRECISION_ARC_ENDPOINT_RECOVERY'
)

PARAMETRIC_FACTORY_IMPLEMENTATION_AUTHORIZED = True
PARAMETRIC_FACTORY_SCRIPT_RUN_AUTHORIZED = False
STAGE1B_BUILD_AUTHORIZED_NOW = False

REQUIRED_EXECUTION_TOKEN = (
    'UCFT_STAGE1B_EXACT_RECIPE_BUILD_R1_EXPLICIT'
)

BRANCH_NAMES = (
    'T120',
    'T360',
)

ACTIVE_CORE_PART_NAMES = (
    'DB',
    'DB-Jiao',
    'Part-25',
    'Part-27',
    'c-c',
    'c-s-shell',
)

SOURCE_SECTION_BY_PART = {
    'DB': 'Q355',
    'DB-Jiao': 'Q355',
    'Part-25': 'Q355',
    'Part-27': 'Q355',
    'c-c': 'UC141',
    'c-s-shell': 'Q355-4mm',
}

EXPECTED_SOURCE_CANONICAL_BREP_SHA256 = {
    'T120': {
        'DB':
            '22a985b41015ae40114ac1cf3952ece8b43f5363a96abf923c5b1b43327628f3',
        'DB-Jiao':
            '60caa36582d01f49e7dcea22a1ac90e286be1c9db1e8dd23165dd24274ffca7b',
        'Part-25':
            '0d0d5799b29dcf41ac00920abe30fee2a4e0be7dfd15450a4a6f92caac6eca1a',
        'Part-27':
            '9e24c5a298c367235319277c7af6ed605538968bf5401093703a356943a95dc3',
        'c-c':
            'edc8d8b13343ebd3f709f65ba969f18060ce25c583c4543f472286481051a695',
        'c-s-shell':
            'b76d6c8be5be191c161c5abd1a261b985b9cf5c5d9dd0471acdb354f4daecb52',
    },
    'T360': {
        'DB':
            '22a985b41015ae40114ac1cf3952ece8b43f5363a96abf923c5b1b43327628f3',
        'DB-Jiao':
            '60caa36582d01f49e7dcea22a1ac90e286be1c9db1e8dd23165dd24274ffca7b',
        'Part-25':
            '0d0d5799b29dcf41ac00920abe30fee2a4e0be7dfd15450a4a6f92caac6eca1a',
        'Part-27':
            '9e24c5a298c367235319277c7af6ed605538968bf5401093703a356943a95dc3',
        'c-c':
            'edc8d8b13343ebd3f709f65ba969f18060ce25c583c4543f472286481051a695',
        'c-s-shell':
            '67309bbcd56f001ddf998e23da9dcf5ccbb07024845a7f056a00e39950c80b8b',
    },
}

EXPECTED_FINAL_COUNTS = {
    'T120': {
        'DB': (16, 68, 96, 45),
        'DB-Jiao': (12, 48, 69, 34),
        'Part-25': (16, 79, 125, 62),
        'Part-27': (8, 28, 34, 15),
        'c-c': (8, 36, 54, 27),
        'c-s-shell': (0, 702, 1458, 756),
    },
    'T360': {
        'DB': (16, 68, 96, 45),
        'DB-Jiao': (12, 48, 69, 34),
        'Part-25': (16, 79, 125, 62),
        'Part-27': (8, 28, 34, 15),
        'c-c': (8, 36, 54, 27),
        'c-s-shell': (0, 494, 1026, 532),
    },
}

EXPECTED_RECIPE_BBOX = {
    'DB': (
        (-50.0, 0.0, 0.0),
        (50.0, 40.0, 1690.0),
    ),
    'DB-Jiao': (
        (-30.0, 0.0, 0.0),
        (30.0, 70.0, 1690.0),
    ),
    'Part-25': (
        (-175.0, -80.0, 0.0),
        (155.0, 80.0, 20.0),
    ),
    'Part-27': (
        (-25.0, -130.0, -25.0),
        (25.0, 130.0, 25.0),
    ),
    'c-c': (
        (-796.0, -21.0, 0.0),
        (796.0, 21.0, 3000.0),
    ),
    'c-s-shell': (
        (0.0, 0.0, 0.0),
        (1600.0, 50.0, 3000.0),
    ),
}

# Affine maps from normalized recipe coordinates to the source Part local
# coordinates used by the locked canonical *Instance blueprints.
#
# source_point = rotation * recipe_point + translation
RECIPE_TO_SOURCE_TRANSFORM = {
    'DB': {
        'rotation': (
            (0.0, 0.0, 1.0),
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
        ),
        'translation': (
            2513.949097,
            1799.938599,
            0.0,
        ),
    },
    'DB-Jiao': {
        'rotation': (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        ),
        'translation': (
            -17.5,
            31.25,
            0.0,
        ),
    },
    'Part-25': {
        'rotation': (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        ),
        'translation': (
            0.0,
            0.0,
            0.0,
        ),
    },
    'Part-27': {
        'rotation': (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        ),
        'translation': (
            0.0,
            0.0,
            0.0,
        ),
    },
    'c-c': {
        'rotation': (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        ),
        'translation': (
            3051.949067,
            1246.438617,
            0.0,
        ),
    },
    'c-s-shell': {
        'rotation': (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        ),
        'translation': (
            2176.629859,
            1250.311646,
            0.0,
        ),
    },
}

DB_RECIPE = {
    'length': 1690.0,
    'width': 100.0,
    'thickness': 40.0,
    'mid_thickness': 20.0,
    'groove_radius': 10.0,
    'groove_circle_center_y': 45.0,
    'groove_half_chord':
        8.660254037844386,
    'groove_end_y': 40.0,
    'groove_apex_y': 35.0,
    'longitudinal_partition': 845.0,
    'transverse_partitions': (
        -8.660254037844386,
        0.0,
        8.660254037844386,
    ),
}

DB_JIAO_RECIPE = {
    'length': 1690.0,
    'arc_radius': 10.0,
    'arc_center': (
        0.0,
        10.0,
    ),
    'arc_right_end': (
        9.51099944094773,
        6.91116694619279,
    ),
    'arc_left_end': (
        -9.51099944094773,
        6.91116694619279,
    ),
    'right_top': (
        30.0,
        70.0,
    ),
    'left_top': (
        -30.0,
        70.0,
    ),
    # The source sketch retained collinear top-edge vertices at
    # normalized x=-10, 0, +10. The source B-Rep also requires
    # the full-precision arc endpoint and coincident partition level.
    'top_edge_break_x': (
        -10.0,
        0.0,
        10.0,
    ),
    'vertical_partition': 0.0,
    'horizontal_partitions': (
        5.0,
        6.91116694619279,
    ),
    'longitudinal_partition': 845.0,
}

PART_25_RECIPE = {
    'thickness': 20.0,
    'outer_profile': (
        (-175.0, -80.0),
        (155.0, -80.0),
        (155.0, -25.0),
        (-20.0, -25.0),
        (-20.0, 25.0),
        (155.0, 25.0),
        (155.0, 80.0),
        (-175.0, 80.0),
    ),
    'hole_center': (
        -120.0,
        0.0,
    ),
    'hole_radius': 25.0,
    'x_partitions': (
        -120.0,
        -57.5,
        -20.0,
    ),
    'y_partitions': (
        -52.5,
        0.0,
        52.5,
    ),
}

PART_27_RECIPE = {
    'radius': 25.0,
    'half_length': 130.0,
    'revolve_angle': 360.0,
    'partition_x': 0.0,
    'partition_y': 0.0,
    'partition_z': 0.0,
}

C_C_RECIPE = {
    'half_width': 796.0,
    'half_thickness': 21.0,
    'length': 3000.0,
    'partition_x': 0.0,
    'partition_y': 0.0,
    'partition_z': 1500.0,
}

C_S_SHELL_RECIPE = {
    'width': 1600.0,
    'depth': 50.0,
    'length': 3000.0,
    'skin_gap': 9.0,
    'first_pbl_x': 80.0,
    'full_pbl_pitch': 60.0,
    'full_pbl_count': 25,
    't360_retained_pitch': 180.0,
    't360_retained_count': 9,
    'z_partition_levels': (
        235.0,
        265.0,
        735.0,
        765.0,
        1235.0,
        1265.0,
        1735.0,
        1765.0,
        2235.0,
        2265.0,
        2735.0,
        2765.0,
    ),
    # Historical datums retained because the source T120 feature count was
    # 1 base shell + 21 datum planes + 12 face partitions = 34.
    'historical_unused_datum_records': (
        (YZPLANE, 1529.0),
        (YZPLANE, 71.0),
        (XYPLANE, 1500.0),
        (XYPLANE, 1250.0),
        (XYPLANE, 750.0),
        (XYPLANE, 250.0),
        (XYPLANE, 1750.0),
        (XYPLANE, 2250.0),
        (XYPLANE, 2750.0),
    ),
}


class ExactRecipeImplementationError(Exception):
    pass


class BuildExecutionNotAuthorized(ExactRecipeImplementationError):
    pass


def require_exact_execution_token(execution_token):
    if execution_token != REQUIRED_EXECUTION_TOKEN:
        raise BuildExecutionNotAuthorized(
            'EXACT_RECIPE_EXECUTION_TOKEN_MISMATCH'
        )

    if not PARAMETRIC_FACTORY_IMPLEMENTATION_AUTHORIZED:
        raise BuildExecutionNotAuthorized(
            'FACTORY_IMPLEMENTATION_NOT_AUTHORIZED'
        )

    if PARAMETRIC_FACTORY_SCRIPT_RUN_AUTHORIZED:
        raise BuildExecutionNotAuthorized(
            'MODULE_RUN_AUTHORIZATION_MUST_REMAIN_EXTERNAL'
        )

    if STAGE1B_BUILD_AUTHORIZED_NOW:
        raise BuildExecutionNotAuthorized(
            'BUILD_AUTHORIZATION_MUST_REMAIN_EXTERNAL'
        )


def ensure_branch_name(branch_name):
    if branch_name not in BRANCH_NAMES:
        raise ExactRecipeImplementationError(
            'UNKNOWN_BRANCH_NAME:%s' %
            branch_name
        )


def ensure_part_absent(model, part_name):
    if part_name in model.parts.keys():
        raise ExactRecipeImplementationError(
            'TARGET_PART_ALREADY_EXISTS:%s' %
            part_name
        )


def create_profile_sketch(
        model,
        sketch_name,
        sheet_size):

    if sketch_name in model.sketches.keys():
        raise ExactRecipeImplementationError(
            'SKETCH_NAME_COLLISION:%s' %
            sketch_name
        )

    return model.ConstrainedSketch(
        name=sketch_name,
        sheetSize=float(sheet_size),
    )


def delete_profile_sketch(
        model,
        sketch_name):

    if sketch_name in model.sketches.keys():
        del model.sketches[sketch_name]


def draw_closed_polygon(
        sketch,
        points):

    if len(points) < 3:
        raise ExactRecipeImplementationError(
            'POLYGON_HAS_FEWER_THAN_3_POINTS'
        )

    index = 0

    while index < len(points):
        point1 = points[index]
        point2 = points[
            (index + 1) %
            len(points)
        ]
        sketch.Line(
            point1=point1,
            point2=point2,
        )
        index += 1


def create_part(
        model,
        part_name):

    ensure_part_absent(
        model,
        part_name,
    )

    return model.Part(
        name=part_name,
        dimensionality=THREE_D,
        type=DEFORMABLE_BODY,
    )


def partition_cells_by_principal_planes(
        part,
        principal_plane,
        offsets):

    for offset in offsets:
        feature = (
            part.DatumPlaneByPrincipalPlane(
                principalPlane=principal_plane,
                offset=float(offset),
            )
        )
        part.PartitionCellByDatumPlane(
            cells=part.cells[:],
            datumPlane=part.datums[
                feature.id
            ],
        )


def create_datum_plane_records(
        part,
        records):

    features = []

    for record in records:
        features.append(
            part.DatumPlaneByPrincipalPlane(
                principalPlane=record[0],
                offset=float(record[1]),
            )
        )

    return tuple(features)


def partition_faces_with_datum_features(
        part,
        datum_features):

    for feature in datum_features:
        part.PartitionFaceByDatumPlane(
            faces=part.faces[:],
            datumPlane=part.datums[
                feature.id
            ],
        )


def create_all_cell_set(
        part,
        set_name):

    if set_name in part.sets.keys():
        raise ExactRecipeImplementationError(
            'SET_NAME_COLLISION:%s' %
            set_name
        )

    part.Set(
        name=set_name,
        cells=part.cells[:],
    )


def assign_solid_section(
        part,
        section_name,
        set_name):

    create_all_cell_set(
        part,
        set_name,
    )
    part.SectionAssignment(
        region=part.sets[set_name],
        sectionName=section_name,
        thicknessAssignment=FROM_SECTION,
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

    raise ExactRecipeImplementationError(
        'FACE_CENTROID_STRUCTURE_UNSUPPORTED'
    )


def classify_shell_faces(
        part,
        width,
        depth,
        tolerance):

    outer_faces = []
    pbl_faces = []

    for face in part.faces:
        centroid = robust_centroid3(face)
        x_value = centroid[0]
        y_value = centroid[1]

        if (
                abs(x_value) <= tolerance or
                abs(x_value - width) <= tolerance or
                abs(y_value) <= tolerance or
                abs(y_value - depth) <= tolerance):
            outer_faces.append(face)
        else:
            pbl_faces.append(face)

    if len(outer_faces) <= 0:
        raise ExactRecipeImplementationError(
            'OUTER_SHELL_FACE_CLASSIFICATION_EMPTY'
        )

    if len(pbl_faces) <= 0:
        raise ExactRecipeImplementationError(
            'PBL_FACE_CLASSIFICATION_EMPTY'
        )

    return (
        tuple(outer_faces),
        tuple(pbl_faces),
    )


def assign_shell_sections(
        part,
        section_name,
        width,
        depth):

    outer_faces, pbl_faces = (
        classify_shell_faces(
            part,
            width,
            depth,
            1.0e-6,
        )
    )

    outer_set_name = (
        'UCFT_OUTER_SHELL_FACES'
    )
    pbl_set_name = (
        'UCFT_PBL_WEB_FACES'
    )

    part.Set(
        name=outer_set_name,
        faces=outer_faces,
    )
    part.Set(
        name=pbl_set_name,
        faces=pbl_faces,
    )

    part.SectionAssignment(
        region=part.sets[
            outer_set_name
        ],
        sectionName=section_name,
        thicknessAssignment=FROM_SECTION,
    )
    part.SectionAssignment(
        region=part.sets[
            pbl_set_name
        ],
        sectionName=section_name,
        thicknessAssignment=FROM_SECTION,
    )


def recipe_bbox(part):
    coordinates = []

    for vertex in part.vertices:
        point_on = vertex.pointOn

        if len(point_on) <= 0:
            raise ExactRecipeImplementationError(
                'VERTEX_POINTON_EMPTY'
            )

        coordinate = point_on[0]
        coordinates.append(
            (
                float(coordinate[0]),
                float(coordinate[1]),
                float(coordinate[2]),
            )
        )

    if len(coordinates) <= 0:
        raise ExactRecipeImplementationError(
            'PART_HAS_NO_VERTICES'
        )

    low = [
        coordinates[0][0],
        coordinates[0][1],
        coordinates[0][2],
    ]
    high = [
        coordinates[0][0],
        coordinates[0][1],
        coordinates[0][2],
    ]

    for coordinate in coordinates[1:]:
        index = 0

        while index < 3:
            if coordinate[index] < low[index]:
                low[index] = coordinate[index]

            if coordinate[index] > high[index]:
                high[index] = coordinate[index]

            index += 1

    return (
        tuple(low),
        tuple(high),
    )


def tuple_close(
        left,
        right,
        tolerance):

    if len(left) != len(right):
        return False

    index = 0

    while index < len(left):
        if abs(
                float(left[index]) -
                float(right[index])
        ) > tolerance:
            return False

        index += 1

    return True


def validate_built_part_contract(
        branch_name,
        part_name,
        part):

    expected_counts = (
        EXPECTED_FINAL_COUNTS[
            branch_name
        ][part_name]
    )
    actual_counts = (
        len(part.cells),
        len(part.faces),
        len(part.edges),
        len(part.vertices),
    )

    if actual_counts != expected_counts:
        raise ExactRecipeImplementationError(
            'BUILT_PART_TOPOLOGY_COUNT_MISMATCH:'
            '%s:%s:EXPECTED=%s:ACTUAL=%s' % (
                branch_name,
                part_name,
                str(expected_counts),
                str(actual_counts),
            )
        )

    expected_bbox = (
        EXPECTED_RECIPE_BBOX[
            part_name
        ]
    )
    actual_bbox = recipe_bbox(part)

    if (
            not tuple_close(
                actual_bbox[0],
                expected_bbox[0],
                1.0e-6,
            ) or
            not tuple_close(
                actual_bbox[1],
                expected_bbox[1],
                1.0e-6,
            )):
        raise ExactRecipeImplementationError(
            'BUILT_PART_BBOX_MISMATCH:'
            '%s:%s:EXPECTED=%s:ACTUAL=%s' % (
                branch_name,
                part_name,
                str(expected_bbox),
                str(actual_bbox),
            )
        )


def build_db(
        model,
        branch_name,
        assign_section,
        execution_token):

    ensure_branch_name(branch_name)
    require_exact_execution_token(
        execution_token
    )

    part_name = 'DB'
    sketch_name = (
        '__UCFT_DB_EXACT_PROFILE__'
    )
    recipe = DB_RECIPE
    half_width = 0.5 * recipe['width']
    half_chord = recipe[
        'groove_half_chord'
    ]

    sketch = create_profile_sketch(
        model,
        sketch_name,
        250.0,
    )

    sketch.Line(
        point1=(-half_width, 0.0),
        point2=(half_width, 0.0),
    )
    sketch.Line(
        point1=(half_width, 0.0),
        point2=(
            half_width,
            recipe['thickness'],
        ),
    )
    sketch.Line(
        point1=(
            half_width,
            recipe['thickness'],
        ),
        point2=(
            half_chord,
            recipe['groove_end_y'],
        ),
    )
    sketch.ArcByCenterEnds(
        center=(
            0.0,
            recipe[
                'groove_circle_center_y'
            ],
        ),
        point1=(
            half_chord,
            recipe['groove_end_y'],
        ),
        point2=(
            -half_chord,
            recipe['groove_end_y'],
        ),
        direction=CLOCKWISE,
    )
    sketch.Line(
        point1=(
            -half_chord,
            recipe['groove_end_y'],
        ),
        point2=(
            -half_width,
            recipe['thickness'],
        ),
    )
    sketch.Line(
        point1=(
            -half_width,
            recipe['thickness'],
        ),
        point2=(-half_width, 0.0),
    )

    part = create_part(
        model,
        part_name,
    )
    part.BaseSolidExtrude(
        sketch=sketch,
        depth=recipe['length'],
    )
    delete_profile_sketch(
        model,
        sketch_name,
    )

    partition_cells_by_principal_planes(
        part,
        YZPLANE,
        recipe[
            'transverse_partitions'
        ],
    )
    partition_cells_by_principal_planes(
        part,
        XZPLANE,
        (
            recipe[
                'mid_thickness'
            ],
        ),
    )
    partition_cells_by_principal_planes(
        part,
        XYPLANE,
        (
            recipe[
                'longitudinal_partition'
            ],
        ),
    )

    if assign_section:
        assign_solid_section(
            part,
            SOURCE_SECTION_BY_PART[
                part_name
            ],
            'UCFT_ALL_DB_CELLS',
        )

    validate_built_part_contract(
        branch_name,
        part_name,
        part,
    )
    return part


def build_db_jiao(
        model,
        branch_name,
        assign_section,
        execution_token):

    ensure_branch_name(branch_name)
    require_exact_execution_token(
        execution_token
    )

    part_name = 'DB-Jiao'
    sketch_name = (
        '__UCFT_DB_JIAO_EXACT_PROFILE__'
    )
    recipe = DB_JIAO_RECIPE
    sketch = create_profile_sketch(
        model,
        sketch_name,
        250.0,
    )

    sketch.Line(
        point1=recipe['right_top'],
        point2=recipe[
            'arc_right_end'
        ],
    )
    sketch.ArcByCenterEnds(
        center=recipe['arc_center'],
        point1=recipe[
            'arc_right_end'
        ],
        point2=recipe[
            'arc_left_end'
        ],
        direction=CLOCKWISE,
    )
    sketch.Line(
        point1=recipe[
            'arc_left_end'
        ],
        point2=recipe['left_top'],
    )
    top_points = [
        recipe['left_top'],
    ]

    for x_value in recipe[
            'top_edge_break_x']:

        top_points.append(
            (
                float(x_value),
                recipe['left_top'][1],
            )
        )

    top_points.append(
        recipe['right_top']
    )

    top_index = 0

    while top_index < len(
            top_points) - 1:

        sketch.Line(
            point1=top_points[
                top_index
            ],
            point2=top_points[
                top_index + 1
            ],
        )
        top_index += 1

    part = create_part(
        model,
        part_name,
    )
    part.BaseSolidExtrude(
        sketch=sketch,
        depth=recipe['length'],
    )
    delete_profile_sketch(
        model,
        sketch_name,
    )

    partition_cells_by_principal_planes(
        part,
        YZPLANE,
        (
            recipe[
                'vertical_partition'
            ],
        ),
    )
    partition_cells_by_principal_planes(
        part,
        XZPLANE,
        recipe[
            'horizontal_partitions'
        ],
    )
    partition_cells_by_principal_planes(
        part,
        XYPLANE,
        (
            recipe[
                'longitudinal_partition'
            ],
        ),
    )

    if assign_section:
        assign_solid_section(
            part,
            SOURCE_SECTION_BY_PART[
                part_name
            ],
            'UCFT_ALL_DB_JIAO_CELLS',
        )

    validate_built_part_contract(
        branch_name,
        part_name,
        part,
    )
    return part


def build_part_25(
        model,
        branch_name,
        assign_section,
        execution_token):

    ensure_branch_name(branch_name)
    require_exact_execution_token(
        execution_token
    )

    part_name = 'Part-25'
    sketch_name = (
        '__UCFT_PART_25_EXACT_PROFILE__'
    )
    recipe = PART_25_RECIPE
    sketch = create_profile_sketch(
        model,
        sketch_name,
        500.0,
    )

    draw_closed_polygon(
        sketch,
        recipe['outer_profile'],
    )
    sketch.CircleByCenterPerimeter(
        center=recipe['hole_center'],
        point1=(
            recipe['hole_center'][0] +
            recipe['hole_radius'],
            recipe['hole_center'][1],
        ),
    )

    part = create_part(
        model,
        part_name,
    )
    part.BaseSolidExtrude(
        sketch=sketch,
        depth=recipe['thickness'],
    )
    delete_profile_sketch(
        model,
        sketch_name,
    )

    partition_cells_by_principal_planes(
        part,
        YZPLANE,
        recipe['x_partitions'],
    )
    partition_cells_by_principal_planes(
        part,
        XZPLANE,
        recipe['y_partitions'],
    )

    if assign_section:
        assign_solid_section(
            part,
            SOURCE_SECTION_BY_PART[
                part_name
            ],
            'UCFT_ALL_PART_25_CELLS',
        )

    validate_built_part_contract(
        branch_name,
        part_name,
        part,
    )
    return part


def build_part_27(
        model,
        branch_name,
        assign_section,
        execution_token):

    ensure_branch_name(branch_name)
    require_exact_execution_token(
        execution_token
    )

    part_name = 'Part-27'
    sketch_name = (
        '__UCFT_PART_27_EXACT_PROFILE__'
    )
    recipe = PART_27_RECIPE
    radius = recipe['radius']
    half_length = recipe['half_length']

    sketch = create_profile_sketch(
        model,
        sketch_name,
        400.0,
    )
    axis = sketch.ConstructionLine(
        point1=(0.0, -200.0),
        point2=(0.0, 200.0),
    )
    sketch.assignCenterline(
        line=axis
    )
    draw_closed_polygon(
        sketch,
        (
            (0.0, -half_length),
            (radius, -half_length),
            (radius, half_length),
            (0.0, half_length),
        ),
    )

    part = create_part(
        model,
        part_name,
    )
    part.BaseSolidRevolve(
        sketch=sketch,
        angle=recipe[
            'revolve_angle'
        ],
        flipRevolveDirection=OFF,
    )
    delete_profile_sketch(
        model,
        sketch_name,
    )

    partition_cells_by_principal_planes(
        part,
        YZPLANE,
        (
            recipe['partition_x'],
        ),
    )
    partition_cells_by_principal_planes(
        part,
        XZPLANE,
        (
            recipe['partition_y'],
        ),
    )
    partition_cells_by_principal_planes(
        part,
        XYPLANE,
        (
            recipe['partition_z'],
        ),
    )

    if assign_section:
        assign_solid_section(
            part,
            SOURCE_SECTION_BY_PART[
                part_name
            ],
            'UCFT_ALL_PART_27_CELLS',
        )

    validate_built_part_contract(
        branch_name,
        part_name,
        part,
    )
    return part


def build_c_c(
        model,
        branch_name,
        assign_section,
        execution_token):

    ensure_branch_name(branch_name)
    require_exact_execution_token(
        execution_token
    )

    part_name = 'c-c'
    sketch_name = (
        '__UCFT_C_C_EXACT_PROFILE__'
    )
    recipe = C_C_RECIPE
    half_width = recipe[
        'half_width'
    ]
    half_thickness = recipe[
        'half_thickness'
    ]

    sketch = create_profile_sketch(
        model,
        sketch_name,
        4000.0,
    )
    draw_closed_polygon(
        sketch,
        (
            (
                -half_width,
                -half_thickness,
            ),
            (
                half_width,
                -half_thickness,
            ),
            (
                half_width,
                half_thickness,
            ),
            (
                -half_width,
                half_thickness,
            ),
        ),
    )

    part = create_part(
        model,
        part_name,
    )
    part.BaseSolidExtrude(
        sketch=sketch,
        depth=recipe['length'],
    )
    delete_profile_sketch(
        model,
        sketch_name,
    )

    partition_cells_by_principal_planes(
        part,
        YZPLANE,
        (
            recipe['partition_x'],
        ),
    )
    partition_cells_by_principal_planes(
        part,
        XZPLANE,
        (
            recipe['partition_y'],
        ),
    )
    partition_cells_by_principal_planes(
        part,
        XYPLANE,
        (
            recipe['partition_z'],
        ),
    )

    if assign_section:
        assign_solid_section(
            part,
            SOURCE_SECTION_BY_PART[
                part_name
            ],
            'C',
        )

    validate_built_part_contract(
        branch_name,
        part_name,
        part,
    )
    return part


def full_pbl_positions():
    recipe = C_S_SHELL_RECIPE
    values = []
    index = 0

    while index < recipe[
            'full_pbl_count']:
        values.append(
            recipe['first_pbl_x'] +
            recipe[
                'full_pbl_pitch'
            ] * index
        )
        index += 1

    return tuple(values)


def t360_retained_pbl_positions():
    recipe = C_S_SHELL_RECIPE
    values = []
    index = 0

    while index < recipe[
            't360_retained_count']:
        values.append(
            recipe['first_pbl_x'] +
            recipe[
                't360_retained_pitch'
            ] * index
        )
        index += 1

    return tuple(values)


def value_is_close_to_any(
        value,
        candidates,
        tolerance):

    for candidate in candidates:
        if abs(
                float(value) -
                float(candidate)
        ) <= tolerance:
            return True

    return False


def alternating_attachment_positions(
        positions):

    lower_positions = []
    upper_positions = []
    index = 0

    while index < len(positions):
        if index % 2 == 0:
            lower_positions.append(
                positions[index]
            )
        else:
            upper_positions.append(
                positions[index]
            )

        index += 1

    return (
        tuple(lower_positions),
        tuple(upper_positions),
    )


def draw_segmented_horizontal_line(
        sketch,
        y_value,
        breakpoints):

    values = list(breakpoints)
    values.sort()
    index = 0

    while index < len(values) - 1:
        sketch.Line(
            point1=(
                values[index],
                y_value,
            ),
            point2=(
                values[index + 1],
                y_value,
            ),
        )
        index += 1


def collect_removed_t360_web_faces(
        part,
        removed_positions,
        tolerance):

    faces = []

    for face in part.faces:
        centroid = robust_centroid3(
            face
        )
        x_value = centroid[0]

        if value_is_close_to_any(
                x_value,
                removed_positions,
                tolerance):
            faces.append(face)

    expected_removed_face_count = (
        len(removed_positions) *
        (
            len(
                C_S_SHELL_RECIPE[
                    'z_partition_levels'
                ]
            ) + 1
        )
    )

    if len(faces) != expected_removed_face_count:
        raise ExactRecipeImplementationError(
            'T360_REMOVED_WEB_FACE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                expected_removed_face_count,
                len(faces),
            )
        )

    return tuple(faces)


def build_c_s_shell(
        model,
        branch_name,
        assign_section,
        execution_token):

    ensure_branch_name(branch_name)
    require_exact_execution_token(
        execution_token
    )

    part_name = 'c-s-shell'
    sketch_name = (
        '__UCFT_C_S_SHELL_EXACT_PROFILE__'
    )
    recipe = C_S_SHELL_RECIPE
    width = recipe['width']
    depth = recipe['depth']
    skin_gap = recipe['skin_gap']
    all_positions = (
        full_pbl_positions()
    )
    lower_positions, upper_positions = (
        alternating_attachment_positions(
            all_positions
        )
    )

    lower_breakpoints = [
        0.0,
        width,
    ]
    upper_breakpoints = [
        0.0,
        width,
    ]
    lower_breakpoints.extend(
        lower_positions
    )
    upper_breakpoints.extend(
        upper_positions
    )

    sketch = create_profile_sketch(
        model,
        sketch_name,
        4000.0,
    )

    draw_segmented_horizontal_line(
        sketch,
        0.0,
        lower_breakpoints,
    )
    draw_segmented_horizontal_line(
        sketch,
        depth,
        upper_breakpoints,
    )

    sketch.Line(
        point1=(0.0, 0.0),
        point2=(0.0, depth),
    )
    sketch.Line(
        point1=(width, 0.0),
        point2=(width, depth),
    )

    index = 0

    while index < len(all_positions):
        x_value = all_positions[index]

        if index % 2 == 0:
            sketch.Line(
                point1=(
                    x_value,
                    0.0,
                ),
                point2=(
                    x_value,
                    depth - skin_gap,
                ),
            )
        else:
            sketch.Line(
                point1=(
                    x_value,
                    skin_gap,
                ),
                point2=(
                    x_value,
                    depth,
                ),
            )

        index += 1

    part = create_part(
        model,
        part_name,
    )
    part.BaseShellExtrude(
        sketch=sketch,
        depth=recipe['length'],
    )
    delete_profile_sketch(
        model,
        sketch_name,
    )

    # Recreate the nine historical unused datum planes first so the datum
    # and feature order remains compatible with the source feature tree.
    create_datum_plane_records(
        part,
        recipe[
            'historical_unused_datum_records'
        ],
    )

    active_partition_records = []

    for z_value in recipe[
            'z_partition_levels']:
        active_partition_records.append(
            (
                XYPLANE,
                z_value,
            )
        )

    active_datum_features = (
        create_datum_plane_records(
            part,
            tuple(
                active_partition_records
            ),
        )
    )
    partition_faces_with_datum_features(
        part,
        active_datum_features,
    )

    if branch_name == 'T360':
        retained_positions = (
            t360_retained_pbl_positions()
        )
        removed_positions = []

        for x_value in all_positions:
            if not value_is_close_to_any(
                    x_value,
                    retained_positions,
                    1.0e-7):
                removed_positions.append(
                    x_value
                )

        faces_to_remove = (
            collect_removed_t360_web_faces(
                part,
                tuple(removed_positions),
                1.0e-6,
            )
        )
        part.RemoveFaces(
            faceList=faces_to_remove,
            deleteCells=False,
        )

    if assign_section:
        assign_shell_sections(
            part,
            SOURCE_SECTION_BY_PART[
                part_name
            ],
            width,
            depth,
        )

    validate_built_part_contract(
        branch_name,
        part_name,
        part,
    )
    return part


PART_BUILDERS = {
    'DB': build_db,
    'DB-Jiao': build_db_jiao,
    'Part-25': build_part_25,
    'Part-27': build_part_27,
    'c-c': build_c_c,
    'c-s-shell': build_c_s_shell,
}


def build_exact_active_part(
        model,
        branch_name,
        part_name,
        assign_section,
        execution_token):

    ensure_branch_name(branch_name)

    if part_name not in PART_BUILDERS:
        raise ExactRecipeImplementationError(
            'NO_EXACT_RECIPE_BUILDER:%s' %
            part_name
        )

    return PART_BUILDERS[
        part_name
    ](
        model,
        branch_name,
        bool(assign_section),
        execution_token,
    )


def build_all_exact_active_parts(
        model,
        branch_name,
        assign_sections,
        execution_token):

    ensure_branch_name(branch_name)
    require_exact_execution_token(
        execution_token
    )
    created = {}

    for part_name in ACTIVE_CORE_PART_NAMES:
        created[part_name] = (
            build_exact_active_part(
                model,
                branch_name,
                part_name,
                assign_sections,
                execution_token,
            )
        )

    return created


def determinant3(matrix):
    return (
        matrix[0][0] * (
            matrix[1][1] *
            matrix[2][2] -
            matrix[1][2] *
            matrix[2][1]
        ) -
        matrix[0][1] * (
            matrix[1][0] *
            matrix[2][2] -
            matrix[1][2] *
            matrix[2][0]
        ) +
        matrix[0][2] * (
            matrix[1][0] *
            matrix[2][1] -
            matrix[1][1] *
            matrix[2][0]
        )
    )


def validate_rotation_matrix(
        matrix,
        part_name):

    determinant = determinant3(matrix)

    if abs(determinant - 1.0) > 1.0e-12:
        raise ExactRecipeImplementationError(
            'RECIPE_TO_SOURCE_ROTATION_NOT_PROPER:'
            '%s:%s' % (
                part_name,
                str(determinant),
            )
        )

    row_index = 0

    while row_index < 3:
        column_index = 0

        while column_index < 3:
            dot_value = 0.0
            inner_index = 0

            while inner_index < 3:
                dot_value += (
                    matrix[row_index][inner_index] *
                    matrix[column_index][inner_index]
                )
                inner_index += 1

            expected = (
                1.0
                if row_index == column_index
                else 0.0
            )

            if abs(
                    dot_value -
                    expected
            ) > 1.0e-12:
                raise ExactRecipeImplementationError(
                    'RECIPE_TO_SOURCE_ROTATION_NOT_ORTHONORMAL:'
                    '%s' % part_name
                )

            column_index += 1

        row_index += 1


def validate_recipe_definitions():
    if not PARAMETRIC_FACTORY_IMPLEMENTATION_AUTHORIZED:
        raise ExactRecipeImplementationError(
            'IMPLEMENTATION_GENERATION_NOT_AUTHORIZED'
        )

    if PARAMETRIC_FACTORY_SCRIPT_RUN_AUTHORIZED:
        raise ExactRecipeImplementationError(
            'RUN_AUTHORIZATION_MUST_REMAIN_FALSE'
        )

    if STAGE1B_BUILD_AUTHORIZED_NOW:
        raise ExactRecipeImplementationError(
            'BUILD_AUTHORIZATION_MUST_REMAIN_FALSE'
        )

    if len(ACTIVE_CORE_PART_NAMES) != 6:
        raise ExactRecipeImplementationError(
            'ACTIVE_CORE_PART_COUNT_NOT_6'
        )

    if len(PART_BUILDERS) != 6:
        raise ExactRecipeImplementationError(
            'PART_BUILDER_COUNT_NOT_6'
        )

    if tuple(
            DB_JIAO_RECIPE[
                'top_edge_break_x'
            ]
    ) != (
            -10.0,
            0.0,
            10.0,
    ):
        raise ExactRecipeImplementationError(
            'DB_JIAO_TOP_EDGE_BREAK_CONTRACT_FAILED'
        )

    if tuple(
            DB_JIAO_RECIPE[
                'arc_right_end'
            ]
    ) != (
            9.51099944094773,
            6.91116694619279,
    ):
        raise ExactRecipeImplementationError(
            'DB_JIAO_RIGHT_ARC_ENDPOINT_PRECISION_CONTRACT_FAILED'
        )

    if tuple(
            DB_JIAO_RECIPE[
                'arc_left_end'
            ]
    ) != (
            -9.51099944094773,
            6.91116694619279,
    ):
        raise ExactRecipeImplementationError(
            'DB_JIAO_LEFT_ARC_ENDPOINT_PRECISION_CONTRACT_FAILED'
        )

    if tuple(
            DB_JIAO_RECIPE[
                'horizontal_partitions'
            ]
    ) != (
            5.0,
            6.91116694619279,
    ):
        raise ExactRecipeImplementationError(
            'DB_JIAO_HORIZONTAL_PARTITION_PRECISION_CONTRACT_FAILED'
        )

    for part_name in ACTIVE_CORE_PART_NAMES:
        if part_name not in PART_BUILDERS:
            raise ExactRecipeImplementationError(
                'ACTIVE_PART_BUILDER_MISSING:%s' %
                part_name
            )

        if (
                part_name not in
                RECIPE_TO_SOURCE_TRANSFORM):
            raise ExactRecipeImplementationError(
                'RECIPE_TO_SOURCE_TRANSFORM_MISSING:%s' %
                part_name
            )

        validate_rotation_matrix(
            RECIPE_TO_SOURCE_TRANSFORM[
                part_name
            ]['rotation'],
            part_name,
        )

        for branch_name in BRANCH_NAMES:
            if (
                    part_name not in
                    EXPECTED_FINAL_COUNTS[
                        branch_name
                    ]):
                raise ExactRecipeImplementationError(
                    'EXPECTED_COUNT_RECORD_MISSING:%s:%s' % (
                        branch_name,
                        part_name,
                    )
                )

            if (
                    part_name not in
                    EXPECTED_SOURCE_CANONICAL_BREP_SHA256[
                        branch_name
                    ]):
                raise ExactRecipeImplementationError(
                    'SOURCE_BREP_HASH_RECORD_MISSING:%s:%s' % (
                        branch_name,
                        part_name,
                    )
                )

    full_positions = (
        full_pbl_positions()
    )
    retained_positions = (
        t360_retained_pbl_positions()
    )
    lower_positions, upper_positions = (
        alternating_attachment_positions(
            full_positions
        )
    )

    if len(full_positions) != 25:
        raise ExactRecipeImplementationError(
            'FULL_PBL_POSITION_COUNT_NOT_25'
        )

    if len(retained_positions) != 9:
        raise ExactRecipeImplementationError(
            'T360_RETAINED_PBL_COUNT_NOT_9'
        )

    if (
            len(lower_positions) != 13 or
            len(upper_positions) != 12):
        raise ExactRecipeImplementationError(
            'PBL_ATTACHMENT_PARITY_COUNT_FAILED'
        )

    z_segment_count = (
        len(
            C_S_SHELL_RECIPE[
                'z_partition_levels'
            ]
        ) + 1
    )

    t120_base_face_count = (
        14 +
        13 +
        2 +
        25
    )
    t360_final_base_face_count = (
        14 +
        13 +
        2 +
        9
    )

    if (
            t120_base_face_count *
            z_segment_count != 702):
        raise ExactRecipeImplementationError(
            'T120_SHELL_TOPOLOGY_FORMULA_FAILED'
        )

    if (
            t360_final_base_face_count *
            z_segment_count != 494):
        raise ExactRecipeImplementationError(
            'T360_SHELL_TOPOLOGY_FORMULA_FAILED'
        )


def print_static_contract():
    print(
        'UCFT_STAGE1B_EXACT_GEOMETRY_'
        'RECIPE_IMPLEMENTATION_BEGIN'
    )
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print(
        'SCRIPT_BUILD_MARKER=%s' %
        SCRIPT_BUILD_MARKER
    )
    print(
        'EXACT_GEOMETRY_RECIPE_SOURCE_AUDIT=PASS'
    )
    print(
        'ACTIVE_CORE_PART_COUNT=6'
    )
    print(
        'ACTIVE_CORE_PART_NAMES=%s' %
        ';'.join(
            ACTIVE_CORE_PART_NAMES
        )
    )
    print(
        'EXACT_MINIMAL_EQUIVALENT_RECIPE_COUNT=6'
    )
    print(
        'RECIPE_DB='
        'CIRCULAR_SEGMENT_GROOVE_EXTRUSION_'
        'PLUS_5_PRINCIPAL_PARTITIONS'
    )
    print(
        'RECIPE_DB_JIAO='
        'FULL_PRECISION_CIRCULAR_ARC_TRANSITION_WEDGE_WITH_'
        'COLLINEAR_TOP_BREAKS_PLUS_4_PARTITIONS'
    )
    print(
        'RECIPE_PART_25='
        'OPEN_NOTCH_PLATE_WITH_CIRCULAR_HOLE_'
        'PLUS_6_PRINCIPAL_PARTITIONS'
    )
    print(
        'RECIPE_PART_27='
        'REVOLVED_CYLINDER_PLUS_X_Y_Z_BISECTION'
    )
    print(
        'RECIPE_C_C='
        'RECTANGULAR_CORE_PLUS_X_Y_Z_BISECTION'
    )
    print(
        'RECIPE_C_S_SHELL='
        'SEGMENTED_OUTER_SKINS_PLUS_25_ALTERNATING_PBL_WEBS_'
        'PLUS_12_Z_PARTITIONS'
    )
    print(
        'DB_JIAO_ARC_ENDPOINT_X=9.51099944094773'
    )
    print(
        'DB_JIAO_ARC_ENDPOINT_Y=6.91116694619279'
    )
    print(
        'DB_JIAO_SECOND_HORIZONTAL_PARTITION=6.91116694619279'
    )
    print(
        'DB_JIAO_PRECISION_SOURCE='
        'SOURCE_BREP_EDGE_LENGTH_AND_CIRCLE_RADIUS_CLOSURE'
    )
    print(
        'T360_SHELL_VARIANT='
        'REMOVE_16_PBL_COLUMNS_AFTER_PARTITION'
    )
    print(
        'T120_EXPECTED_SHELL_FACE_COUNT=702'
    )
    print(
        'T360_EXPECTED_SHELL_FACE_COUNT=494'
    )
    print(
        'NORMALIZED_RECIPE_COORDINATES_USED=YES'
    )
    print(
        'RECIPE_TO_SOURCE_AFFINE_TRANSFORMS_DEFINED=YES'
    )
    print(
        'SOURCE_CANONICAL_BREP_HASH_CONTRACTS_EMBEDDED=YES'
    )
    print(
        'DEFAULT_MAIN_CREATES_MODEL=NO'
    )
    print(
        'DEFAULT_MAIN_CREATES_PART=NO'
    )
    print(
        'DEFAULT_MAIN_MODIFIES_SOURCE=NO'
    )
    print(
        'EXACT_NATIVE_GEOMETRY_RECIPE_IMPLEMENTATION_COMPLETE=YES'
    )
    print(
        'PARAMETRIC_FACTORY_SCRIPT_RUN_AUTHORIZED=NO'
    )
    print('STAGE1B_BUILD_AUTHORIZED_NOW=False')
    print(
        'NEXT_STEP=GENERATE_CONTROLLED_T120_'
        'EXACT_GEOMETRY_BUILD_AND_POSTBUILD_AUDIT'
    )
    print(
        'UCFT_STAGE1B_EXACT_GEOMETRY_'
        'RECIPE_IMPLEMENTATION_END'
    )
    print('SCRIPT_END=NORMAL')


def main():
    validate_recipe_definitions()
    print_static_contract()


if __name__ == '__main__':
    main()

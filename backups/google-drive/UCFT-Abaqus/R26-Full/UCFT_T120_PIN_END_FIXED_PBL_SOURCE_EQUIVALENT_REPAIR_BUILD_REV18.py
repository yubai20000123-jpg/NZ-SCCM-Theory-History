# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *
import hashlib
import imp
import math
import mesh
import os
import traceback


SCRIPT_NAME = (
    'UCFT_T120_PIN_END_FIXED_'
    'PBL_SOURCE_EQUIVALENT_REPAIR_BUILD_REV18.py'
)
SCRIPT_REVISION = 18
SCRIPT_BUILD_MARKER = (
    'UCFT_T120_R18_MDB_MESHELEMENT_CONNECTIVITY_'
    'INTERNAL_NODE_INDEX_REPAIR'
)

TARGET_MODEL_NAME = (
    'UCFT_T120_PARAMETRIC_PIN_END_FIXED_PBL_REPAIR_V3'
)

SOURCE_NATIVE_MODEL_NAME = (
    'Buckle-Test-T120-0707'
)
SOURCE_ANALYSIS_MODEL_NAME = (
    'UCFT_T120_GS_EXPLICIT'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

EXACT_RECIPE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1B_EXACT_GEOMETRY_'
    r'RECIPE_IMPLEMENTATION_REV3.py'
)
EXACT_RECIPE_SIZE = 45809
EXACT_RECIPE_SHA256 = (
    '99d955e93c9eb71d7c417bca0b0af82a'
    '6420a7519e445b48296a89c560f13795'
)
EXACT_RECIPE_EXECUTION_TOKEN = (
    'UCFT_STAGE1B_EXACT_RECIPE_BUILD_R1_EXPLICIT'
)

BRANCH_NAME = 'T120'

CORE_PART_NAMES = (
    'c-c',
    'c-s-shell',
    'Part-25',
    'Part-27',
    'GS_SHELL_PART_V23',
)

DEPRECATED_PART_NAMES = (
    'DB',
    'DB-Jiao',
)

EXPECTED_INSTANCE_COUNT = 28
EXPECTED_CONNECTOR_INSTANCE_COUNT = 12
EXPECTED_PIN_INSTANCE_COUNT = 12
EXPECTED_GS_INSTANCE_COUNT = 2

EXPECTED_CONSTRAINT_COUNT = 69
EXPECTED_INTERACTION_COUNT = 16
EXPECTED_INTERACTION_PROPERTY_COUNT = 2
EXPECTED_REFERENCE_POINT_COUNT = 26
EXPECTED_ASSEMBLY_SET_COUNT = 26
EXPECTED_BOUNDARY_CONDITION_COUNT = 27
EXPECTED_STEP_COUNT = 2

COORD_TOL = 1.0e-6
GEOMETRY_CLASSIFICATION_TOL = 1.0e-5

UHPC_SEED_SIZE = 50.0
SHELL_SEED_SIZE = 50.0
CONNECTOR_SEED_SIZE = 10.0
PIN_SEED_SIZE = 10.0

PBL_HEIGHT_EDGE_LENGTH = 41.0
PBL_HEIGHT_DIVISIONS = 4
PBL_LOCAL_HOST_Y_MIN = 4.0
PBL_LOCAL_HOST_Y_MAX = 46.0
EXPECTED_PBL_RIB_COUNT = 25
EXPECTED_PBL_LONGITUDINAL_FACE_SEGMENTS_PER_RIB = 13
EXPECTED_PBL_LONGITUDINAL_VERTEX_STATION_COUNT = 14
EXPECTED_PBL_HEIGHT_EDGE_COUNT = 350
EXPECTED_PBL_ALL_ELEMENT_COUNT = 6100
EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT = 4575
EXPECTED_PBL_EXCLUDED_SKIN_ROW_ELEMENT_COUNT = 1525
EXPECTED_PBL_EMBEDDED_UNIQUE_NODE_COUNT = 6200
EXPECTED_SHELL_ELEMENT_COUNT_AFTER_PBL_REPAIR = 9638
EXPECTED_SHELL_NODE_COUNT_AFTER_PBL_REPAIR = 9796

PIN_DIAMETER = 50.0
PIN_RADIUS = 25.0
PIN_LENGTH = 260.0
PIN_HALF_LENGTH = 130.0
CONNECTOR_HOLE_RADIUS = 25.0

GS_WIDTH = 1600.0
GS_DEPTH = 50.0
GS_HALF_WIDTH = 800.0
GS_HALF_DEPTH = 25.0
GS_INNER_HALF_BAND = 6.25
GS_X_DIVISIONS = 256
GS_OUTER_Y_DIVISIONS = 3
GS_INNER_Y_DIVISIONS = 1

STEP_TIME_PERIOD = 5.0
LOAD_DISPLACEMENT_U3 = 15.0
SHELL_UHPC_FRICTION_COEFFICIENT = 0.4

BUILD_STAGE = 'NOT_STARTED'
BUILD_OBJECT = 'NONE'
BUILD_DETAIL = 'NONE'
BUILD_SUCCESS = False
TARGET_CREATED = False
BUILD_RECORDS = []
CONTACT_PROPERTY_ASSIGNMENT_RECORDS = []
PIN_SUPPORT_BC_CONTRACT_RECORDS = []
PIN_SUPPORT_RUNTIME_CONTEXT = []


class MinimumBuildError(Exception):
    pass


def set_context(stage, object_name, detail):
    global BUILD_STAGE
    global BUILD_OBJECT
    global BUILD_DETAIL

    BUILD_STAGE = stage
    BUILD_OBJECT = object_name
    BUILD_DETAIL = detail


def text_value(value):
    try:
        return str(value)
    except Exception:
        return '<UNPRINTABLE>'


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def native_sorted_keys(repository):
    keys = []

    for key in repository.keys():
        keys.append(key)

    keys.sort()
    return tuple(keys)


def normalized_path(path):
    return os.path.normcase(
        os.path.normpath(path)
    )


def sha256_file(path):
    digest = hashlib.sha256()
    handle = open(path, 'rb')

    try:
        while True:
            block = handle.read(1024 * 1024)

            if not block:
                break

            digest.update(block)
    finally:
        handle.close()

    return digest.hexdigest()


def file_contract(
        path,
        expected_size,
        expected_sha256):

    present = os.path.isfile(path)

    if not present:
        return {
            'pass': False,
            'present': False,
            'size': -1,
            'sha256': 'MISSING',
        }

    size = os.path.getsize(path)
    digest = sha256_file(path)

    return {
        'pass': (
            size == expected_size and
            digest == expected_sha256
        ),
        'present': True,
        'size': size,
        'sha256': digest,
    }


def repository_counts(model):
    return (
        len(model.parts),
        len(model.materials),
        len(model.sections),
        len(model.rootAssembly.instances),
        len(model.rootAssembly.sets),
        len(model.rootAssembly.surfaces),
        len(model.rootAssembly.referencePoints),
        len(model.constraints),
        len(model.interactions),
        len(model.interactionProperties),
        len(model.boundaryConditions),
        len(model.loads),
        len(model.steps),
        len(model.fieldOutputRequests),
        len(model.historyOutputRequests),
        len(model.amplitudes),
    )


def protected_snapshot():
    model_names = native_sorted_keys(
        mdb.models
    )
    job_names = native_sorted_keys(
        mdb.jobs
    )
    records = []

    for model_name in model_names:
        if model_name == TARGET_MODEL_NAME:
            continue

        records.append(
            (
                model_name,
                repository_counts(
                    mdb.models[model_name]
                ),
            )
        )

    return {
        'path': text_value(mdb.pathName),
        'cwd': os.getcwd(),
        'models': model_names,
        'jobs': job_names,
        'records': tuple(records),
    }


def protected_snapshot_equal(
        before,
        after,
        allow_target):

    before_models = []

    for name in before['models']:
        if name != TARGET_MODEL_NAME:
            before_models.append(name)

    after_models = []

    for name in after['models']:
        if name != TARGET_MODEL_NAME:
            after_models.append(name)

    target_contract = True

    if allow_target:
        target_contract = (
            TARGET_MODEL_NAME in
            after['models']
        )
    else:
        target_contract = (
            TARGET_MODEL_NAME not in
            after['models']
        )

    return (
        before['path'] == after['path'] and
        normalized_path(
            before['cwd']
        ) == normalized_path(
            after['cwd']
        ) and
        tuple(before_models) ==
        tuple(after_models) and
        before['jobs'] == after['jobs'] and
        before['records'] ==
        after['records'] and
        target_contract
    )


def append_record(kind, name, detail):
    BUILD_RECORDS.append(
        (
            kind,
            name,
            detail,
        )
    )

    print(
        'BUILD_RECORD='
        'KIND:%s|NAME:%s|DETAIL:%s' % (
            kind,
            name,
            detail,
        )
    )


def require(condition, message):
    if not condition:
        raise MinimumBuildError(message)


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

    raise MinimumBuildError(
        'FACE_CENTROID_STRUCTURE_UNSUPPORTED'
    )


def vertex_bbox(vertices):
    bbox = vertices.getBoundingBox()

    return (
        tuple(bbox['low']),
        tuple(bbox['high']),
    )


def bbox_close(
        actual,
        expected_low,
        expected_high,
        tolerance):

    low = actual[0]
    high = actual[1]
    index = 0

    while index < 3:
        if abs(
                float(low[index]) -
                float(expected_low[index])
        ) > tolerance:
            return False

        if abs(
                float(high[index]) -
                float(expected_high[index])
        ) > tolerance:
            return False

        index += 1

    return True


def sequence_from_objects(objects):
    output = []

    for item in objects:
        output.append(item)

    return tuple(output)


def unique_objects(objects):
    output = []
    seen = {}

    for item in objects:
        key = int(item.index)

        if key not in seen:
            seen[key] = True
            output.append(item)

    return tuple(output)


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


def integer_index_set(objects):
    values = {}

    for item in objects:
        values[int(item.index)] = True

    return values


def face_array_from_faces(
        part,
        faces,
        name):

    arguments = []
    source_faces = []

    for face in faces:
        source_faces.append(face)
        arguments.append(
            (
                face_point_on(face),
            )
        )

    require(
        len(arguments) > 0,
        'FACE_ARRAY_SOURCE_EMPTY:%s' %
        name,
    )

    face_array = part.faces.findAt(
        *tuple(arguments)
    )

    require(
        len(face_array) ==
        len(source_faces),
        (
            'FACE_ARRAY_RECONSTRUCTION_COUNT_MISMATCH:'
            '%s:SOURCE=%d:ARRAY=%d' % (
                name,
                len(source_faces),
                len(face_array),
            )
        ),
    )

    require(
        integer_index_set(
            source_faces
        ) ==
        integer_index_set(
            face_array
        ),
        (
            'FACE_ARRAY_RECONSTRUCTION_INDEX_MISMATCH:%s' %
            name
        ),
    )

    return face_array


def edge_array_from_edges(
        part,
        edges,
        name):

    arguments = []
    source_edges = []

    for edge in edges:
        source_edges.append(edge)
        arguments.append(
            (
                edge_point_on(edge),
            )
        )

    require(
        len(arguments) > 0,
        'EDGE_ARRAY_SOURCE_EMPTY:%s' %
        name,
    )

    edge_array = part.edges.findAt(
        *tuple(arguments)
    )

    require(
        len(edge_array) ==
        len(source_edges),
        (
            'EDGE_ARRAY_RECONSTRUCTION_COUNT_MISMATCH:'
            '%s:SOURCE=%d:ARRAY=%d' % (
                name,
                len(source_edges),
                len(edge_array),
            )
        ),
    )

    require(
        integer_index_set(
            source_edges
        ) ==
        integer_index_set(
            edge_array
        ),
        (
            'EDGE_ARRAY_RECONSTRUCTION_INDEX_MISMATCH:%s' %
            name
        ),
    )

    return edge_array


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
        'PART_EDGE_SURFACE_NAME_COLLISION:%s' %
        name,
    )

    edge_array = edge_array_from_edges(
        part,
        edges,
        name,
    )

    if side == 'SIDE1':
        part.Surface(
            name=name,
            side1Edges=edge_array,
        )
    elif side == 'SIDE2':
        part.Surface(
            name=name,
            side2Edges=edge_array,
        )
    else:
        raise MinimumBuildError(
            'UNKNOWN_EDGE_SURFACE_SIDE:%s' %
            side
        )

    append_record(
        'PART_EDGE_SURFACE',
        name,
        'EDGE_COUNT:%d|SIDE:%s' % (
            len(edge_array),
            side,
        ),
    )


def edge_is_on_z_plane(
        part,
        edge,
        z_value):

    vertex_indices = edge.getVertices()

    if len(vertex_indices) <= 0:
        return False

    for vertex_index in vertex_indices:
        point = part.vertices[
            vertex_index
        ].pointOn[0]

        if abs(
                float(point[2]) -
                z_value
        ) > GEOMETRY_CLASSIFICATION_TOL:
            return False

    return True


def find_face_at_points(
        part,
        points,
        expected_count,
        name):

    found = []

    for point in points:
        face_array = part.faces.findAt(
            (tuple(point),)
        )

        require(
            len(face_array) == 1,
            (
                'FACE_FINDAT_NOT_UNIQUE:'
                '%s:POINT=%s:COUNT=%d' % (
                    name,
                    text_value(point),
                    len(face_array),
                )
            ),
        )
        found.append(face_array[0])

    found = unique_objects(found)

    require(
        len(found) == expected_count,
        (
            'FACE_SELECTION_COUNT_MISMATCH:'
            '%s:EXPECTED=%d:ACTUAL=%d' % (
                name,
                expected_count,
                len(found),
            )
        ),
    )

    return found


def classify_faces_by_coordinate(
        part,
        axis_index,
        coordinate_value,
        name,
        predicate):

    faces = []

    for face in part.faces:
        centroid = robust_centroid3(face)

        if abs(
                centroid[axis_index] -
                coordinate_value
        ) <= GEOMETRY_CLASSIFICATION_TOL:
            if predicate is None or predicate(
                    centroid):
                faces.append(face)

    require(
        len(faces) > 0,
        'FACE_CLASSIFICATION_EMPTY:%s' %
        name,
    )

    return tuple(faces)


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
        'PART_SURFACE_NAME_COLLISION:%s' %
        name,
    )

    face_array = face_array_from_faces(
        part,
        faces,
        name,
    )

    if side == 'SIDE1':
        part.Surface(
            name=name,
            side1Faces=face_array,
        )
    elif side == 'SIDE2':
        part.Surface(
            name=name,
            side2Faces=face_array,
        )
    else:
        raise MinimumBuildError(
            'UNKNOWN_SURFACE_SIDE:%s' %
            side
        )

    append_record(
        'PART_SURFACE',
        name,
        'FACE_COUNT:%d|SIDE:%s' % (
            len(face_array),
            side,
        ),
    )


def copy_required_materials_and_sections(
        target,
        source_native,
        source_analysis):

    set_context(
        'COPY_MATERIAL_SECTION',
        TARGET_MODEL_NAME,
        'Q355_UC141_Q355_4MM_GS_SECTION',
    )

    target.Material(
        name='Q355',
        objectToCopy=(
            source_native.materials[
                'Q355'
            ]
        ),
    )
    target.Material(
        name='UC141',
        objectToCopy=(
            source_native.materials[
                'UC141'
            ]
        ),
    )

    target.Section(
        name='Q355',
        objectToCopy=(
            source_native.sections[
                'Q355'
            ]
        ),
    )
    target.Section(
        name='UC141',
        objectToCopy=(
            source_native.sections[
                'UC141'
            ]
        ),
    )
    target.Section(
        name='Q355-4mm',
        objectToCopy=(
            source_native.sections[
                'Q355-4mm'
            ]
        ),
    )
    target.Section(
        name='GS_GENERAL_STIFFNESS',
        objectToCopy=(
            source_analysis.sections[
                'Section-1-_PICKEDSET4'
            ]
        ),
    )

    require(
        native_sorted_keys(
            target.materials
        ) == (
            'Q355',
            'UC141',
        ),
        'TARGET_MATERIAL_NAMES_NOT_EXACT',
    )

    expected_sections = (
        'GS_GENERAL_STIFFNESS',
        'Q355',
        'Q355-4mm',
        'UC141',
    )

    require(
        native_sorted_keys(
            target.sections
        ) == expected_sections,
        'TARGET_SECTION_NAMES_NOT_EXACT',
    )

    expected_section_types = (
        (
            'GS_GENERAL_STIFFNESS',
            'GeneralStiffnessSection',
        ),
        (
            'Q355',
            'HomogeneousSolidSection',
        ),
        (
            'Q355-4mm',
            'HomogeneousShellSection',
        ),
        (
            'UC141',
            'HomogeneousSolidSection',
        ),
    )

    for section_name, expected_type in (
            expected_section_types):
        actual_type = type(
            target.sections[
                section_name
            ]
        ).__name__

        require(
            actual_type == expected_type,
            (
                'TARGET_SECTION_RUNTIME_TYPE_MISMATCH:'
                '%s:EXPECTED=%s:ACTUAL=%s' % (
                    section_name,
                    expected_type,
                    actual_type,
                )
            ),
        )

    print(
        'SECTION_COPY_CONSTRUCTOR_CONTRACT='
        'METHOD:Model.Section|'
        'Q355:HomogeneousSolidSection|'
        'UC141:HomogeneousSolidSection|'
        'Q355-4mm:HomogeneousShellSection|'
        'GS_GENERAL_STIFFNESS:GeneralStiffnessSection|'
        'PASS:YES'
    )

    append_record(
        'MATERIAL_SECTION',
        'CORE',
        (
            'MATERIALS:Q355;UC141|'
            'SECTIONS:Q355;UC141;'
            'Q355-4mm;GS_GENERAL_STIFFNESS'
        ),
    )


def import_exact_recipe():
    set_context(
        'IMPORT_EXACT_RECIPE',
        EXACT_RECIPE_PATH,
        'FILE_CONTRACT_AND_MODULE_IMPORT',
    )

    contract = file_contract(
        EXACT_RECIPE_PATH,
        EXACT_RECIPE_SIZE,
        EXACT_RECIPE_SHA256,
    )

    print(
        'EXACT_RECIPE_FILE_CONTRACT='
        'PATH:%s|PRESENT:%s|SIZE:%d|'
        'EXPECTED_SIZE:%d|SHA256:%s|'
        'EXPECTED_SHA256:%s|PASS:%s' % (
            EXACT_RECIPE_PATH,
            yes_no(contract['present']),
            contract['size'],
            EXACT_RECIPE_SIZE,
            contract['sha256'],
            EXACT_RECIPE_SHA256,
            yes_no(contract['pass']),
        )
    )

    require(
        contract['pass'],
        'EXACT_RECIPE_FILE_CONTRACT_FAILED',
    )

    module = imp.load_source(
        '__ucft_exact_geometry_recipe_r3__',
        EXACT_RECIPE_PATH,
    )

    require(
        module.REQUIRED_EXECUTION_TOKEN ==
        EXACT_RECIPE_EXECUTION_TOKEN,
        'EXACT_RECIPE_EXECUTION_TOKEN_DRIFT',
    )

    return module


def build_four_core_parts(
        target,
        recipe_module):

    set_context(
        'BUILD_CORE_PARTS',
        TARGET_MODEL_NAME,
        'c-c;c-s-shell;Part-25;Part-27',
    )

    recipe_module.build_c_c(
        target,
        BRANCH_NAME,
        False,
        EXACT_RECIPE_EXECUTION_TOKEN,
    )
    recipe_module.build_c_s_shell(
        target,
        BRANCH_NAME,
        False,
        EXACT_RECIPE_EXECUTION_TOKEN,
    )
    recipe_module.build_part_25(
        target,
        BRANCH_NAME,
        False,
        EXACT_RECIPE_EXECUTION_TOKEN,
    )
    recipe_module.build_part_27(
        target,
        BRANCH_NAME,
        False,
        EXACT_RECIPE_EXECUTION_TOKEN,
    )

    expected = (
        'Part-25',
        'Part-27',
        'c-c',
        'c-s-shell',
    )

    require(
        native_sorted_keys(
            target.parts
        ) == expected,
        'FOUR_CORE_PART_NAMES_NOT_EXACT',
    )

    bbox_contracts = (
        (
            'c-c',
            (-796.0, -21.0, 0.0),
            (796.0, 21.0, 3000.0),
        ),
        (
            'c-s-shell',
            (0.0, 0.0, 0.0),
            (1600.0, 50.0, 3000.0),
        ),
        (
            'Part-25',
            (-175.0, -80.0, 0.0),
            (155.0, 80.0, 20.0),
        ),
        (
            'Part-27',
            (-25.0, -130.0, -25.0),
            (25.0, 130.0, 25.0),
        ),
    )

    for part_name, expected_low, expected_high in bbox_contracts:
        part = target.parts[part_name]
        bbox = vertex_bbox(part.vertices)

        require(
            bbox_close(
                bbox,
                expected_low,
                expected_high,
                COORD_TOL,
            ),
            'PART_BBOX_CONTRACT_FAILED:%s' %
            part_name,
        )

        append_record(
            'CORE_PART',
            part_name,
            (
                'CELLS:%d|FACES:%d|EDGES:%d|'
                'VERTICES:%d|BBOX_LOW:%s|'
                'BBOX_HIGH:%s' % (
                    len(part.cells),
                    len(part.faces),
                    len(part.edges),
                    len(part.vertices),
                    text_value(bbox[0]),
                    text_value(bbox[1]),
                )
            ),
        )


def build_gs_part(target):
    set_context(
        'BUILD_GS_PART',
        'GS_SHELL_PART_V23',
        'BASE_RECTANGLE_THEN_THREE_LINE_FACE_PARTITION',
    )

    base_sketch_name = (
        '__UCFT_GS_BASE_RECTANGLE__'
    )
    base_sketch = target.ConstrainedSketch(
        name=base_sketch_name,
        sheetSize=2000.0,
    )
    base_sketch.rectangle(
        point1=(
            -GS_HALF_WIDTH,
            -GS_HALF_DEPTH,
        ),
        point2=(
            GS_HALF_WIDTH,
            GS_HALF_DEPTH,
        ),
    )

    part = target.Part(
        name='GS_SHELL_PART_V23',
        dimensionality=THREE_D,
        type=DEFORMABLE_BODY,
    )
    part.BaseShell(
        sketch=base_sketch
    )

    del target.sketches[
        base_sketch_name
    ]

    require(
        len(part.faces) == 1,
        (
            'GS_BASE_FACE_COUNT_MISMATCH:'
            'EXPECTED=1:ACTUAL=%d' %
            len(part.faces)
        ),
    )

    partition_sketch_name = (
        '__UCFT_GS_FACE_PARTITION__'
    )
    partition_sketch = (
        target.ConstrainedSketch(
            name=partition_sketch_name,
            sheetSize=2000.0,
        )
    )

    partition_sketch.Line(
        point1=(
            -GS_HALF_WIDTH,
            -GS_INNER_HALF_BAND,
        ),
        point2=(
            GS_HALF_WIDTH,
            -GS_INNER_HALF_BAND,
        ),
    )
    partition_sketch.Line(
        point1=(
            -GS_HALF_WIDTH,
            0.0,
        ),
        point2=(
            GS_HALF_WIDTH,
            0.0,
        ),
    )
    partition_sketch.Line(
        point1=(
            -GS_HALF_WIDTH,
            GS_INNER_HALF_BAND,
        ),
        point2=(
            GS_HALF_WIDTH,
            GS_INNER_HALF_BAND,
        ),
    )

    part.PartitionFaceBySketch(
        faces=part.faces[:],
        sketch=partition_sketch,
    )

    del target.sketches[
        partition_sketch_name
    ]

    require(
        len(part.faces) == 4,
        (
            'GS_PARTITIONED_FACE_COUNT_MISMATCH:'
            'EXPECTED=4:ACTUAL=%d' %
            len(part.faces)
        ),
    )
    require(
        len(part.edges) == 13,
        (
            'GS_PARTITIONED_EDGE_COUNT_MISMATCH:'
            'EXPECTED=13:ACTUAL=%d' %
            len(part.edges)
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
            'GS_GENERAL_STIFFNESS'
        ),
        offset=0.0,
        offsetType=MIDDLE_SURFACE,
        thicknessAssignment=FROM_SECTION,
    )

    neg_faces = []
    pos_faces = []
    mid_edges = []

    for face in part.faces:
        centroid = robust_centroid3(face)

        if centroid[1] < (
                -GS_INNER_HALF_BAND +
                COORD_TOL):
            neg_faces.append(face)

        if centroid[1] > (
                GS_INNER_HALF_BAND -
                COORD_TOL):
            pos_faces.append(face)

    for edge in part.edges:
        point = edge.pointOn[0]

        if abs(
                float(point[1])
        ) <= COORD_TOL:
            mid_edges.append(edge)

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

    gs_neg_array = face_array_from_faces(
        part,
        tuple(neg_faces),
        'GS_TIE_NEGY',
    )
    gs_pos_array = face_array_from_faces(
        part,
        tuple(pos_faces),
        'GS_TIE_POSY',
    )
    gs_midline_array = edge_array_from_edges(
        part,
        tuple(mid_edges),
        'GS_MIDLINE',
    )

    part.Surface(
        name='GS_TIE_NEGY',
        side1Faces=gs_neg_array,
    )
    part.Surface(
        name='GS_TIE_POSY',
        side1Faces=gs_pos_array,
    )
    part.Surface(
        name='GS_MIDLINE',
        side1Edges=gs_midline_array,
    )
    part.Surface(
        name='GS_COMPLETE_FACE',
        side1Faces=part.faces[:],
    )

    part.setMeshControls(
        regions=part.faces[:],
        technique=STRUCTURED,
        elemShape=QUAD,
    )

    horizontal_edges = []
    vertical_outer_edges = []
    vertical_inner_edges = []

    for edge in part.edges:
        size = float(edge.getSize())

        if abs(
                size - GS_WIDTH
        ) <= COORD_TOL:
            horizontal_edges.append(edge)
        elif abs(
                size - (
                    GS_HALF_DEPTH -
                    GS_INNER_HALF_BAND
                )
        ) <= COORD_TOL:
            vertical_outer_edges.append(
                edge
            )
        elif abs(
                size - GS_INNER_HALF_BAND
        ) <= COORD_TOL:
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

    horizontal_edge_array = (
        edge_array_from_edges(
            part,
            tuple(horizontal_edges),
            'GS_HORIZONTAL_SEED_EDGES',
        )
    )
    vertical_outer_edge_array = (
        edge_array_from_edges(
            part,
            tuple(vertical_outer_edges),
            'GS_OUTER_VERTICAL_SEED_EDGES',
        )
    )
    vertical_inner_edge_array = (
        edge_array_from_edges(
            part,
            tuple(vertical_inner_edges),
            'GS_INNER_VERTICAL_SEED_EDGES',
        )
    )

    part.seedEdgeByNumber(
        edges=horizontal_edge_array,
        number=GS_X_DIVISIONS,
        constraint=FIXED,
    )
    part.seedEdgeByNumber(
        edges=vertical_outer_edge_array,
        number=GS_OUTER_Y_DIVISIONS,
        constraint=FIXED,
    )
    part.seedEdgeByNumber(
        edges=vertical_inner_edge_array,
        number=GS_INNER_Y_DIVISIONS,
        constraint=FIXED,
    )

    element_type = mesh.ElemType(
        elemCode=S4R,
        elemLibrary=EXPLICIT,
        secondOrderAccuracy=OFF,
        hourglassControl=DEFAULT,
    )
    part.setElementType(
        regions=(part.faces,),
        elemTypes=(element_type,),
    )
    part.generateMesh()

    require(
        len(part.nodes) == 2313,
        (
            'GS_NODE_COUNT_MISMATCH:'
            'EXPECTED=2313:ACTUAL=%d' %
            len(part.nodes)
        ),
    )
    require(
        len(part.elements) == 2048,
        (
            'GS_ELEMENT_COUNT_MISMATCH:'
            'EXPECTED=2048:ACTUAL=%d' %
            len(part.elements)
        ),
    )

    append_record(
        'GS_PART',
        'GS_SHELL_PART_V23',
        (
            'FACES:%d|EDGES:%d|NODES:%d|'
            'ELEMENTS:%d|ELEMENT_TYPE:%s|'
            'BUILD_METHOD:BASESHELL_THEN_PARTITION' % (
                len(part.faces),
                len(part.edges),
                len(part.nodes),
                len(part.elements),
                part.elements[0].type,
            )
        ),
    )

    return part


def assign_solid_section(
        part,
        set_name,
        section_name):

    require(
        set_name not in
        native_sorted_keys(
            part.sets
        ),
        'SOLID_SECTION_SET_NAME_COLLISION:%s' %
        set_name,
    )

    part.Set(
        name=set_name,
        cells=part.cells[:],
    )
    part.SectionAssignment(
        region=part.sets[set_name],
        sectionName=section_name,
        thicknessAssignment=FROM_SECTION,
    )

    append_record(
        'SECTION_ASSIGNMENT',
        part.name,
        (
            'SET:%s|SECTION:%s|CELLS:%d' % (
                set_name,
                section_name,
                len(part.cells),
            )
        ),
    )


def assign_core_solid_sections(target):
    assign_solid_section(
        target.parts['c-c'],
        'C',
        'UC141',
    )
    assign_solid_section(
        target.parts['Part-25'],
        'UCFT_ALL_PART_25_CELLS',
        'Q355',
    )
    assign_solid_section(
        target.parts['Part-27'],
        'UCFT_ALL_PART_27_CELLS',
        'Q355',
    )


def create_uhpc_semantic_surfaces(part):
    set_context(
        'CREATE_SEMANTIC_REGIONS',
        'c-c',
        'END_AND_SHELL_INTERFACES',
    )

    load_neg = classify_faces_by_coordinate(
        part,
        2,
        0.0,
        'UHPC_LOAD_NEGY',
        lambda c: c[1] < 0.0,
    )
    load_pos = classify_faces_by_coordinate(
        part,
        2,
        0.0,
        'UHPC_LOAD_POSY',
        lambda c: c[1] > 0.0,
    )
    fix_neg = classify_faces_by_coordinate(
        part,
        2,
        3000.0,
        'UHPC_FIX_NEGY',
        lambda c: c[1] < 0.0,
    )
    fix_pos = classify_faces_by_coordinate(
        part,
        2,
        3000.0,
        'UHPC_FIX_POSY',
        lambda c: c[1] > 0.0,
    )

    x_neg = classify_faces_by_coordinate(
        part,
        0,
        -796.0,
        'UHPC_X_NEG',
        None,
    )
    x_pos = classify_faces_by_coordinate(
        part,
        0,
        796.0,
        'UHPC_X_POS',
        None,
    )
    y_neg = classify_faces_by_coordinate(
        part,
        1,
        -21.0,
        'UHPC_Y_NEG',
        None,
    )
    y_pos = classify_faces_by_coordinate(
        part,
        1,
        21.0,
        'UHPC_Y_POS',
        None,
    )

    create_surface(
        part,
        'UHPC_END_LOAD_NEGY',
        load_neg,
        'SIDE1',
    )
    create_surface(
        part,
        'UHPC_END_LOAD_POSY',
        load_pos,
        'SIDE1',
    )
    create_surface(
        part,
        'UHPC_END_FIX_NEGY',
        fix_neg,
        'SIDE1',
    )
    create_surface(
        part,
        'UHPC_END_FIX_POSY',
        fix_pos,
        'SIDE1',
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


def create_shell_semantic_surfaces(part):
    set_context(
        'CREATE_SEMANTIC_REGIONS',
        'c-s-shell',
        'OUTER_INTERFACES_PBL_END_EDGES_AND_SECTION',
    )

    x_neg = classify_faces_by_coordinate(
        part,
        0,
        0.0,
        'SHELL_X_NEG',
        None,
    )
    x_pos = classify_faces_by_coordinate(
        part,
        0,
        1600.0,
        'SHELL_X_POS',
        None,
    )
    y_neg = classify_faces_by_coordinate(
        part,
        1,
        0.0,
        'SHELL_Y_NEG',
        None,
    )
    y_pos = classify_faces_by_coordinate(
        part,
        1,
        50.0,
        'SHELL_Y_POS',
        None,
    )

    create_surface(
        part,
        'SHELL_INTERFACE_X_NEG',
        x_neg,
        'SIDE1',
    )
    create_surface(
        part,
        'SHELL_INTERFACE_X_POS',
        x_pos,
        'SIDE1',
    )
    create_surface(
        part,
        'SHELL_INTERFACE_Y_NEG',
        y_neg,
        'SIDE1',
    )
    create_surface(
        part,
        'SHELL_INTERFACE_Y_POS',
        y_pos,
        'SIDE1',
    )

    part.Surface(
        name='SHELL_ALL_FACES',
        side1Faces=part.faces[:],
    )

    outer_faces = []
    pbl_faces = []

    for face in part.faces:
        centroid = robust_centroid3(face)

        if (
                abs(centroid[0]) <=
                GEOMETRY_CLASSIFICATION_TOL or
                abs(
                    centroid[0] - 1600.0
                ) <=
                GEOMETRY_CLASSIFICATION_TOL or
                abs(centroid[1]) <=
                GEOMETRY_CLASSIFICATION_TOL or
                abs(
                    centroid[1] - 50.0
                ) <=
                GEOMETRY_CLASSIFICATION_TOL):
            outer_faces.append(face)
        else:
            pbl_faces.append(face)

    require(
        len(outer_faces) > 0,
        'OUTER_SHELL_FACE_CLASSIFICATION_EMPTY',
    )
    require(
        len(pbl_faces) > 0,
        'PBL_FACE_CLASSIFICATION_EMPTY',
    )
    require(
        (
            len(outer_faces) +
            len(pbl_faces)
        ) == len(part.faces),
        'SHELL_FACE_CLASSIFICATION_NOT_CONSERVATIVE',
    )

    outer_array = face_array_from_faces(
        part,
        tuple(outer_faces),
        'UCFT_OUTER_SHELL_FACES',
    )
    pbl_array = face_array_from_faces(
        part,
        tuple(pbl_faces),
        'UCFT_PBL_WEB_FACES',
    )

    part.Set(
        name='UCFT_OUTER_SHELL_FACES',
        faces=outer_array,
    )
    part.Set(
        name='UCFT_PBL_WEB_FACES',
        faces=pbl_array,
    )
    part.SectionAssignment(
        region=part.sets[
            'UCFT_OUTER_SHELL_FACES'
        ],
        sectionName='Q355-4mm',
        thicknessAssignment=FROM_SECTION,
    )
    part.SectionAssignment(
        region=part.sets[
            'UCFT_PBL_WEB_FACES'
        ],
        sectionName='Q355-4mm',
        thicknessAssignment=FROM_SECTION,
    )

    load_edges = []
    fix_edges = []

    for edge in part.edges:
        if edge_is_on_z_plane(
                part,
                edge,
                0.0):
            load_edges.append(edge)

        if edge_is_on_z_plane(
                part,
                edge,
                3000.0):
            fix_edges.append(edge)

    create_edge_surface(
        part,
        'SHELL_END_LOAD',
        tuple(load_edges),
        'SIDE1',
    )
    create_edge_surface(
        part,
        'SHELL_END_FIX',
        tuple(fix_edges),
        'SIDE1',
    )

    append_record(
        'SHELL_SECTION_AND_PBL_REGION',
        'c-s-shell',
        (
            'OUTER_FACES:%d|PBL_FACES:%d|'
            'LOAD_END_EDGES:%d|FIX_END_EDGES:%d|'
            'SECTION_ASSIGNMENTS:2|HOLE_COUNT:0' % (
                len(outer_array),
                len(pbl_array),
                len(load_edges),
                len(fix_edges),
            )
        ),
    )


def create_connector_semantic_surfaces(part):
    set_context(
        'CREATE_SEMANTIC_REGIONS',
        'Part-25',
        'HOLE_AND_THREE_SHELL_TIE_GROUPS',
    )

    hole_points = []
    angles = (
        45.0,
        135.0,
        225.0,
        315.0,
    )

    for angle in angles:
        radians = math.radians(angle)
        hole_points.append(
            (
                -120.0 +
                CONNECTOR_HOLE_RADIUS *
                math.cos(radians),
                CONNECTOR_HOLE_RADIUS *
                math.sin(radians),
                10.0,
            )
        )

    hole_faces = find_face_at_points(
        part,
        hole_points,
        4,
        'CONNECTOR_HOLE_WALL',
    )

    back_faces = find_face_at_points(
        part,
        (
            (-20.0, -12.5, 10.0),
            (-20.0, 12.5, 10.0),
        ),
        2,
        'CONNECTOR_TIE_BACK',
    )
    lower_faces = find_face_at_points(
        part,
        (
            (67.5, -25.0, 10.0),
        ),
        1,
        'CONNECTOR_TIE_LOWER',
    )
    upper_faces = find_face_at_points(
        part,
        (
            (67.5, 25.0, 10.0),
        ),
        1,
        'CONNECTOR_TIE_UPPER',
    )

    create_surface(
        part,
        'CONNECTOR_HOLE_WALL',
        hole_faces,
        'SIDE1',
    )
    create_surface(
        part,
        'CONNECTOR_TIE_BACK',
        back_faces,
        'SIDE1',
    )
    create_surface(
        part,
        'CONNECTOR_TIE_LOWER',
        lower_faces,
        'SIDE1',
    )
    create_surface(
        part,
        'CONNECTOR_TIE_UPPER',
        upper_faces,
        'SIDE1',
    )


def create_pin_semantic_surfaces(part):
    set_context(
        'CREATE_SEMANTIC_REGIONS',
        'Part-27',
        'CYLINDRICAL_CONTACT_AND_TWO_EXTERNAL_SUPPORT_ENDS',
    )

    points = []
    y_values = (
        -65.0,
        65.0,
    )
    angles = (
        45.0,
        135.0,
        225.0,
        315.0,
    )

    for y_value in y_values:
        for angle in angles:
            radians = math.radians(angle)
            points.append(
                (
                    PIN_RADIUS *
                    math.cos(radians),
                    y_value,
                    PIN_RADIUS *
                    math.sin(radians),
                )
            )

    cylinder_faces = find_face_at_points(
        part,
        points,
        8,
        'PIN_CYLINDRICAL_CONTACT',
    )

    create_surface(
        part,
        'PIN_CYLINDRICAL_CONTACT',
        cylinder_faces,
        'SIDE1',
    )

    local_y_positive_faces = (
        classify_faces_by_coordinate(
            part,
            1,
            PIN_HALF_LENGTH,
            'PIN_SUPPORT_END_LOCAL_Y_POS',
            None,
        )
    )
    local_y_negative_faces = (
        classify_faces_by_coordinate(
            part,
            1,
            -PIN_HALF_LENGTH,
            'PIN_SUPPORT_END_LOCAL_Y_NEG',
            None,
        )
    )

    create_surface(
        part,
        'PIN_SUPPORT_END_LOCAL_Y_POS',
        local_y_positive_faces,
        'SIDE1',
    )
    create_surface(
        part,
        'PIN_SUPPORT_END_LOCAL_Y_NEG',
        local_y_negative_faces,
        'SIDE1',
    )

    append_record(
        'PIN_SUPPORT_REGION',
        'Part-27',
        (
            'LOCAL_AXIS:Y|ASSEMBLY_AXIS:Z|'
            'LOCAL_Y_POS_TO_GLOBAL_Z_NEG:YES|'
            'LOCAL_Y_NEG_TO_GLOBAL_Z_POS:YES|'
            'END_FACE_COUNTS:%d;%d' % (
                len(local_y_positive_faces),
                len(local_y_negative_faces),
            )
        ),
    )


def normalized_element_code(value):
    return text_value(
        value
    ).strip().upper()


def element_code_distribution(elements):
    counts = {}

    for element in elements:
        code = normalized_element_code(
            element.type
        )

        if code not in counts:
            counts[code] = 0

        counts[code] += 1

    names = list(
        counts.keys()
    )
    names.sort()
    output = []

    for name in names:
        output.append(
            '%s:%d' % (
                name,
                counts[name],
            )
        )

    return (
        counts,
        ';'.join(output),
    )


def require_single_element_code(
        part,
        part_name,
        expected_code):

    counts, distribution = (
        element_code_distribution(
            part.elements
        )
    )

    pass_value = (
        len(counts) == 1 and
        expected_code in counts and
        counts[expected_code] ==
        len(part.elements)
    )

    print(
        'ELEMENT_CODE_DISTRIBUTION='
        'PART:%s|EXPECTED:%s|ACTUAL:%s|'
        'ELEMENT_COUNT:%d|PASS:%s' % (
            part_name,
            expected_code,
            distribution,
            len(part.elements),
            yes_no(pass_value),
        )
    )

    require(
        pass_value,
        (
            'ELEMENT_CODE_DISTRIBUTION_MISMATCH:'
            '%s:EXPECTED=%s:ACTUAL=%s' % (
                part_name,
                expected_code,
                distribution,
            )
        ),
    )

    return distribution


def mesh_solid_part(
        part,
        seed_size,
        part_name):

    set_context(
        'MESH_PART',
        part_name,
        'C3D8R_STRUCTURED',
    )

    part.setMeshControls(
        regions=part.cells[:],
        technique=STRUCTURED,
        elemShape=HEX,
    )
    part.seedPart(
        size=seed_size,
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
        regions=(part.cells,),
        elemTypes=(element_type,),
    )
    part.generateMesh()

    require(
        len(part.nodes) > 0,
        'PART_NODE_COUNT_ZERO:%s' %
        part_name,
    )
    require(
        len(part.elements) > 0,
        'PART_ELEMENT_COUNT_ZERO:%s' %
        part_name,
    )

    element_distribution = (
        require_single_element_code(
            part,
            part_name,
            'C3D8R',
        )
    )

    append_record(
        'MESH',
        part_name,
        (
            'NODES:%d|ELEMENTS:%d|'
            'ELEMENT_CODE_DISTRIBUTION:%s|'
            'SEED_SIZE:%g' % (
                len(part.nodes),
                len(part.elements),
                element_distribution,
                seed_size,
            )
        ),
    )


def shell_edge_vertex_points(
        part,
        edge):

    vertex_indices = edge.getVertices()

    require(
        len(vertex_indices) == 2,
        (
            'SHELL_EDGE_VERTEX_COUNT_NOT_2:'
            'EDGE_INDEX=%d:COUNT=%d' % (
                int(edge.index),
                len(vertex_indices),
            )
        ),
    )

    points = []

    for vertex_index in vertex_indices:
        point = part.vertices[
            vertex_index
        ].pointOn[0]
        points.append(
            (
                float(point[0]),
                float(point[1]),
                float(point[2]),
            )
        )

    return tuple(points)


def cluster_scalar_values(
        values,
        tolerance):

    sorted_values = list(
        values
    )
    sorted_values.sort()

    clusters = []

    for value in sorted_values:
        if len(clusters) == 0:
            clusters.append(
                [
                    float(value),
                    1,
                    float(value),
                    float(value),
                ]
            )
            continue

        last = clusters[-1]

        if abs(
                float(value) -
                last[0]
        ) <= tolerance:
            new_count = last[1] + 1
            last[0] = (
                (
                    last[0] *
                    last[1]
                ) +
                float(value)
            ) / float(
                new_count
            )
            last[1] = new_count

            if float(value) < last[2]:
                last[2] = float(value)

            if float(value) > last[3]:
                last[3] = float(value)
        else:
            clusters.append(
                [
                    float(value),
                    1,
                    float(value),
                    float(value),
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


def find_pbl_height_edges(part):
    edge_records = []

    for edge in part.edges:
        points = shell_edge_vertex_points(
            part,
            edge,
        )
        first = points[0]
        second = points[1]

        dx = abs(
            second[0] -
            first[0]
        )
        dy = abs(
            second[1] -
            first[1]
        )
        dz = abs(
            second[2] -
            first[2]
        )

        if (
                dx <= GEOMETRY_CLASSIFICATION_TOL and
                dz <= GEOMETRY_CLASSIFICATION_TOL and
                abs(
                    dy -
                    PBL_HEIGHT_EDGE_LENGTH
                ) <=
                GEOMETRY_CLASSIFICATION_TOL and
                first[0] >
                GEOMETRY_CLASSIFICATION_TOL and
                first[0] <
                (
                    1600.0 -
                    GEOMETRY_CLASSIFICATION_TOL
                )):
            edge_records.append(
                (
                    edge,
                    0.5 * (
                        first[0] +
                        second[0]
                    ),
                    0.5 * (
                        first[2] +
                        second[2]
                    ),
                )
            )

    require(
        len(edge_records) ==
        EXPECTED_PBL_HEIGHT_EDGE_COUNT,
        (
            'PBL_HEIGHT_EDGE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_PBL_HEIGHT_EDGE_COUNT,
                len(edge_records),
            )
        ),
    )

    x_clusters = cluster_scalar_values(
        [
            record[1]
            for record in edge_records
        ],
        GEOMETRY_CLASSIFICATION_TOL,
    )
    z_clusters = cluster_scalar_values(
        [
            record[2]
            for record in edge_records
        ],
        GEOMETRY_CLASSIFICATION_TOL,
    )

    require(
        len(x_clusters) ==
        EXPECTED_PBL_RIB_COUNT,
        (
            'PBL_HEIGHT_EDGE_X_RIB_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_PBL_RIB_COUNT,
                len(x_clusters),
            )
        ),
    )
    require(
        len(z_clusters) ==
        EXPECTED_PBL_LONGITUDINAL_VERTEX_STATION_COUNT,
        (
            'PBL_HEIGHT_EDGE_Z_STATION_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_PBL_LONGITUDINAL_VERTEX_STATION_COUNT,
                len(z_clusters),
            )
        ),
    )

    for index, cluster in enumerate(
            x_clusters,
            1):
        require(
            cluster[1] ==
            EXPECTED_PBL_LONGITUDINAL_VERTEX_STATION_COUNT,
            (
                'PBL_HEIGHT_EDGE_COUNT_PER_RIB_MISMATCH:'
                'RIB_INDEX=%d|X=%.9g|EXPECTED=%d|ACTUAL=%d' % (
                    index,
                    cluster[0],
                    EXPECTED_PBL_LONGITUDINAL_VERTEX_STATION_COUNT,
                    cluster[1],
                )
            ),
        )

    for index, cluster in enumerate(
            z_clusters,
            1):
        require(
            cluster[1] ==
            EXPECTED_PBL_RIB_COUNT,
            (
                'PBL_HEIGHT_EDGE_COUNT_PER_Z_STATION_MISMATCH:'
                'STATION_INDEX=%d|Z=%.9g|EXPECTED=%d|ACTUAL=%d' % (
                    index,
                    cluster[0],
                    EXPECTED_PBL_RIB_COUNT,
                    cluster[1],
                )
            ),
        )

    require(
        (
            EXPECTED_PBL_RIB_COUNT *
            EXPECTED_PBL_LONGITUDINAL_VERTEX_STATION_COUNT
        ) ==
        EXPECTED_PBL_HEIGHT_EDGE_COUNT,
        'PBL_HEIGHT_EDGE_TOPOLOGY_FACTOR_NOT_CONSERVATIVE',
    )
    require(
        (
            EXPECTED_PBL_LONGITUDINAL_FACE_SEGMENTS_PER_RIB +
            1
        ) ==
        EXPECTED_PBL_LONGITUDINAL_VERTEX_STATION_COUNT,
        'PBL_FACE_SEGMENT_TO_VERTEX_STATION_RELATION_INVALID',
    )

    print(
        'PBL_HEIGHT_EDGE_TOPOLOGY_AUDIT='
        'PBL_RIBS:%d|'
        'LONGITUDINAL_FACE_SEGMENTS_PER_RIB:%d|'
        'LONGITUDINAL_VERTEX_STATIONS:%d|'
        'HEIGHT_EDGES_PER_RIB:%d|'
        'HEIGHT_EDGES_PER_Z_STATION:%d|'
        'TOTAL_HEIGHT_EDGES:%d|'
        'FACTORIZATION:%d_X_%d_EQUALS_%d|'
        'PASS:YES' % (
            len(x_clusters),
            EXPECTED_PBL_LONGITUDINAL_FACE_SEGMENTS_PER_RIB,
            len(z_clusters),
            EXPECTED_PBL_LONGITUDINAL_VERTEX_STATION_COUNT,
            EXPECTED_PBL_RIB_COUNT,
            len(edge_records),
            EXPECTED_PBL_RIB_COUNT,
            EXPECTED_PBL_LONGITUDINAL_VERTEX_STATION_COUNT,
            EXPECTED_PBL_HEIGHT_EDGE_COUNT,
        )
    )

    edges = [
        record[0]
        for record in edge_records
    ]

    return tuple(
        edges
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
            index
        ] = node

    return (
        label_map,
        index_map,
    )


def nodes_for_mesh_element(
        element,
        label_map,
        index_map):

    connectivity = tuple(
        int(value)
        for value in element.connectivity
    )

    # Abaqus MDB MeshElement.connectivity stores internal node
    # indices, not node labels. ODB element connectivity is the
    # object type that stores node labels. Therefore the MDB
    # connectivity must be resolved exclusively through the
    # zero-based part.nodes repository index map.
    nodes = []

    for value in connectivity:
        require(
            value in index_map,
            (
                'MDB_MESHELEMENT_INTERNAL_NODE_INDEX_'
                'NOT_RESOLVED:ELEMENT=%d|INDEX=%d|'
                'CONNECTIVITY=%s' % (
                    int(element.label),
                    value,
                    text_value(
                        connectivity
                    ),
                )
            ),
        )
        nodes.append(
            index_map[value]
        )

    require(
        len(nodes) ==
        len(connectivity),
        (
            'MDB_MESHELEMENT_NODE_RESOLUTION_COUNT_'
            'MISMATCH:ELEMENT=%d|CONNECTIVITY_COUNT=%d|'
            'NODE_COUNT=%d' % (
                int(element.label),
                len(connectivity),
                len(nodes),
            )
        ),
    )

    return tuple(
        nodes
    )


def unique_node_labels_from_elements(
        elements,
        label_map,
        index_map):

    labels = {}

    for element in elements:
        nodes = nodes_for_mesh_element(
            element,
            label_map,
            index_map,
        )

        for node in nodes:
            labels[
                int(node.label)
            ] = True

    values = list(
        labels.keys()
    )
    values.sort()

    return tuple(values)


def create_pbl_embedded_element_sets(part):
    set_context(
        'CREATE_PBL_EMBEDDED_ELEMENT_SETS',
        'c-s-shell',
        'INTERIOR_THREE_ROWS_AND_SKIN_SIDE_OUTER_ROW',
    )

    pbl_region = part.sets[
        'UCFT_PBL_WEB_FACES'
    ]

    require(
        len(pbl_region.elements) ==
        EXPECTED_PBL_ALL_ELEMENT_COUNT,
        (
            'PBL_ALL_ELEMENT_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_PBL_ALL_ELEMENT_COUNT,
                len(pbl_region.elements),
            )
        ),
    )

    label_map, index_map = (
        mesh_node_maps(
            part
        )
    )

    require(
        len(label_map) ==
        len(part.nodes),
        'MESH_NODE_LABEL_MAP_COUNT_MISMATCH',
    )
    require(
        len(index_map) ==
        len(part.nodes),
        'MESH_NODE_INDEX_MAP_COUNT_MISMATCH',
    )
    require(
        0 in index_map,
        'MESH_NODE_INTERNAL_INDEX_ZERO_MISSING',
    )
    require(
        (
            len(part.nodes) - 1
        ) in index_map,
        'MESH_NODE_LAST_INTERNAL_INDEX_MISSING',
    )

    connectivity_min = None
    connectivity_max = None
    connectivity_value_count = 0

    for audit_element in pbl_region.elements:
        for audit_value in audit_element.connectivity:
            audit_index = int(
                audit_value
            )
            connectivity_value_count += 1

            if (
                    connectivity_min is None or
                    audit_index <
                    connectivity_min):
                connectivity_min = audit_index

            if (
                    connectivity_max is None or
                    audit_index >
                    connectivity_max):
                connectivity_max = audit_index

            require(
                audit_index in index_map,
                (
                    'PBL_CONNECTIVITY_INTERNAL_NODE_INDEX_'
                    'OUT_OF_RANGE:ELEMENT=%d|INDEX=%d|'
                    'NODE_REPOSITORY_SIZE=%d' % (
                        int(audit_element.label),
                        audit_index,
                        len(part.nodes),
                    )
                ),
            )

    require(
        connectivity_value_count > 0,
        'PBL_CONNECTIVITY_VALUE_COUNT_ZERO',
    )

    print(
        'MDB_MESHELEMENT_CONNECTIVITY_INDEX_AUDIT='
        'CONTRACT:INTERNAL_NODE_INDICES|'
        'PART_NODE_REPOSITORY_SIZE:%d|'
        'CONNECTIVITY_MIN:%d|CONNECTIVITY_MAX:%d|'
        'ALL_PBL_CONNECTIVITY_INDICES_RESOLVED:YES|'
        'LABEL_FIRST_RESOLUTION_USED:NO|PASS:YES' % (
            len(part.nodes),
            connectivity_min,
            connectivity_max,
        )
    )

    embedded_labels = []
    excluded_labels = []

    for element in pbl_region.elements:
        nodes = nodes_for_mesh_element(
            element,
            label_map,
            index_map,
        )
        all_inside = True

        for node in nodes:
            y_value = float(
                node.coordinates[1]
            )

            if (
                    y_value <
                    (
                        PBL_LOCAL_HOST_Y_MIN -
                        GEOMETRY_CLASSIFICATION_TOL
                    ) or
                    y_value >
                    (
                        PBL_LOCAL_HOST_Y_MAX +
                        GEOMETRY_CLASSIFICATION_TOL
                    )):
                all_inside = False
                break

        if all_inside:
            embedded_labels.append(
                int(element.label)
            )
        else:
            excluded_labels.append(
                int(element.label)
            )

    embedded_labels.sort()
    excluded_labels.sort()

    require(
        len(embedded_labels) ==
        EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT,
        (
            'PBL_EMBEDDED_ELEMENT_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT,
                len(embedded_labels),
            )
        ),
    )
    require(
        len(excluded_labels) ==
        EXPECTED_PBL_EXCLUDED_SKIN_ROW_ELEMENT_COUNT,
        (
            'PBL_EXCLUDED_SKIN_ROW_ELEMENT_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_PBL_EXCLUDED_SKIN_ROW_ELEMENT_COUNT,
                len(excluded_labels),
            )
        ),
    )
    require(
        (
            len(embedded_labels) +
            len(excluded_labels)
        ) ==
        EXPECTED_PBL_ALL_ELEMENT_COUNT,
        'PBL_ELEMENT_PARTITION_NOT_CONSERVATIVE',
    )

    embedded_array = (
        part.elements.sequenceFromLabels(
            labels=tuple(
                embedded_labels
            )
        )
    )
    excluded_array = (
        part.elements.sequenceFromLabels(
            labels=tuple(
                excluded_labels
            )
        )
    )

    require(
        len(embedded_array) ==
        EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT,
        'PBL_EMBEDDED_ELEMENT_ARRAY_COUNT_MISMATCH',
    )
    require(
        len(excluded_array) ==
        EXPECTED_PBL_EXCLUDED_SKIN_ROW_ELEMENT_COUNT,
        'PBL_EXCLUDED_ELEMENT_ARRAY_COUNT_MISMATCH',
    )

    part.Set(
        name=(
            'UCFT_PBL_EMBEDDED_'
            'INTERIOR_ELEMENTS'
        ),
        elements=embedded_array,
    )
    part.Set(
        name=(
            'UCFT_PBL_NONEMBEDDED_'
            'SKIN_ROW_ELEMENTS'
        ),
        elements=excluded_array,
    )

    embedded_unique_nodes = (
        unique_node_labels_from_elements(
            embedded_array,
            label_map,
            index_map,
        )
    )
    excluded_unique_nodes = (
        unique_node_labels_from_elements(
            excluded_array,
            label_map,
            index_map,
        )
    )

    require(
        len(embedded_unique_nodes) ==
        EXPECTED_PBL_EMBEDDED_UNIQUE_NODE_COUNT,
        (
            'PBL_EMBEDDED_UNIQUE_NODE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_PBL_EMBEDDED_UNIQUE_NODE_COUNT,
                len(embedded_unique_nodes),
            )
        ),
    )

    append_record(
        'PBL_MESH_PARTITION',
        'c-s-shell',
        (
            'HEIGHT_DIVISIONS:%d|ALL_ELEMENTS:%d|'
            'EMBEDDED_INTERIOR_ELEMENTS:%d|'
            'NONEMBEDDED_SKIN_ROW_ELEMENTS:%d|'
            'EMBEDDED_UNIQUE_NODES:%d|'
            'LOCAL_HOST_Y_RANGE:%g:%g' % (
                PBL_HEIGHT_DIVISIONS,
                len(pbl_region.elements),
                len(embedded_array),
                len(excluded_array),
                len(embedded_unique_nodes),
                PBL_LOCAL_HOST_Y_MIN,
                PBL_LOCAL_HOST_Y_MAX,
            )
        ),
    )


def mesh_shell_part(part):
    set_context(
        'MESH_PART',
        'c-s-shell',
        'S4R_QUAD_PBL_HEIGHT_FOUR_DIVISIONS',
    )

    part.setMeshControls(
        regions=part.faces[:],
        elemShape=QUAD,
    )
    part.seedPart(
        size=SHELL_SEED_SIZE,
        deviationFactor=0.1,
        minSizeFactor=0.1,
    )

    pbl_height_edges = (
        find_pbl_height_edges(
            part
        )
    )
    pbl_height_edge_array = (
        edge_array_from_edges(
            part,
            pbl_height_edges,
            'PBL_HEIGHT_SEED_EDGES',
        )
    )

    part.seedEdgeByNumber(
        edges=pbl_height_edge_array,
        number=PBL_HEIGHT_DIVISIONS,
        constraint=FIXED,
    )

    element_type = mesh.ElemType(
        elemCode=S4R,
        elemLibrary=EXPLICIT,
        secondOrderAccuracy=OFF,
        hourglassControl=DEFAULT,
    )
    part.setElementType(
        regions=(part.faces,),
        elemTypes=(element_type,),
    )
    part.generateMesh()

    require(
        len(part.nodes) ==
        EXPECTED_SHELL_NODE_COUNT_AFTER_PBL_REPAIR,
        (
            'SHELL_NODE_COUNT_AFTER_PBL_REPAIR_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_SHELL_NODE_COUNT_AFTER_PBL_REPAIR,
                len(part.nodes),
            )
        ),
    )
    require(
        len(part.elements) ==
        EXPECTED_SHELL_ELEMENT_COUNT_AFTER_PBL_REPAIR,
        (
            'SHELL_ELEMENT_COUNT_AFTER_PBL_REPAIR_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_SHELL_ELEMENT_COUNT_AFTER_PBL_REPAIR,
                len(part.elements),
            )
        ),
    )

    element_distribution = (
        require_single_element_code(
            part,
            'c-s-shell',
            'S4R',
        )
    )

    create_pbl_embedded_element_sets(
        part
    )

    append_record(
        'MESH',
        'c-s-shell',
        (
            'NODES:%d|ELEMENTS:%d|'
            'ELEMENT_CODE_DISTRIBUTION:%s|'
            'GLOBAL_SEED_SIZE:%g|'
            'PBL_HEIGHT_EDGE_COUNT:%d|'
            'PBL_HEIGHT_TOPOLOGY:25_RIBS_X_14_Z_STATIONS|'
            'PBL_HEIGHT_DIVISIONS:%d' % (
                len(part.nodes),
                len(part.elements),
                element_distribution,
                SHELL_SEED_SIZE,
                len(pbl_height_edges),
                PBL_HEIGHT_DIVISIONS,
            )
        ),
    )

def create_core_meshes(target):
    assign_core_solid_sections(
        target
    )
    create_uhpc_semantic_surfaces(
        target.parts['c-c']
    )
    create_shell_semantic_surfaces(
        target.parts['c-s-shell']
    )
    create_connector_semantic_surfaces(
        target.parts['Part-25']
    )
    create_pin_semantic_surfaces(
        target.parts['Part-27']
    )

    mesh_solid_part(
        target.parts['c-c'],
        UHPC_SEED_SIZE,
        'c-c',
    )
    mesh_shell_part(
        target.parts['c-s-shell']
    )
    mesh_solid_part(
        target.parts['Part-25'],
        CONNECTOR_SEED_SIZE,
        'Part-25',
    )
    mesh_solid_part(
        target.parts['Part-27'],
        PIN_SEED_SIZE,
        'Part-27',
    )


CONNECTOR_RECORDS = (
    (
        'PART-25-L-01',
        -780.0,
        0.0,
        240.0,
        False,
    ),
    (
        'PART-25-R-01',
        780.0,
        0.0,
        260.0,
        True,
    ),
    (
        'PART-25-L-02',
        -780.0,
        0.0,
        740.0,
        False,
    ),
    (
        'PART-25-R-02',
        780.0,
        0.0,
        760.0,
        True,
    ),
    (
        'PART-25-L-03',
        -780.0,
        0.0,
        1240.0,
        False,
    ),
    (
        'PART-25-R-03',
        780.0,
        0.0,
        1260.0,
        True,
    ),
    (
        'PART-25-L-04',
        -780.0,
        0.0,
        1740.0,
        False,
    ),
    (
        'PART-25-R-04',
        780.0,
        0.0,
        1760.0,
        True,
    ),
    (
        'PART-25-L-05',
        -780.0,
        0.0,
        2240.0,
        False,
    ),
    (
        'PART-25-R-05',
        780.0,
        0.0,
        2260.0,
        True,
    ),
    (
        'PART-25-L-06',
        -780.0,
        0.0,
        2740.0,
        False,
    ),
    (
        'PART-25-R-06',
        780.0,
        0.0,
        2760.0,
        True,
    ),
)

PIN_RECORDS = (
    (
        'PART-27-L-01',
        -900.0,
        0.0,
        240.0,
    ),
    (
        'PART-27-R-01',
        900.0,
        0.0,
        250.0,
    ),
    (
        'PART-27-L-02',
        -900.0,
        0.0,
        740.0,
    ),
    (
        'PART-27-R-02',
        900.0,
        0.0,
        750.0,
    ),
    (
        'PART-27-L-03',
        -900.0,
        0.0,
        1240.0,
    ),
    (
        'PART-27-R-03',
        900.0,
        0.0,
        1250.0,
    ),
    (
        'PART-27-L-04',
        -900.0,
        0.0,
        1740.0,
    ),
    (
        'PART-27-R-04',
        900.0,
        0.0,
        1750.0,
    ),
    (
        'PART-27-L-05',
        -900.0,
        0.0,
        2240.0,
    ),
    (
        'PART-27-R-05',
        900.0,
        0.0,
        2250.0,
    ),
    (
        'PART-27-L-06',
        -900.0,
        0.0,
        2740.0,
    ),
    (
        'PART-27-R-06',
        900.0,
        0.0,
        2750.0,
    ),
)


def create_instances(target):
    set_context(
        'CREATE_ASSEMBLY',
        TARGET_MODEL_NAME,
        '28_CORE_INSTANCES',
    )

    assembly = target.rootAssembly
    assembly.DatumCsysByDefault(
        CARTESIAN
    )

    uhpc = assembly.Instance(
        name='C-C-3',
        part=target.parts['c-c'],
        dependent=ON,
    )
    shell = assembly.Instance(
        name='C-S-SHELL-1',
        part=target.parts[
            'c-s-shell'
        ],
        dependent=ON,
    )
    assembly.translate(
        instanceList=(
            'C-S-SHELL-1',
        ),
        vector=(
            -800.0,
            -25.0,
            0.0,
        ),
    )

    connector_names = []
    pin_names = []

    for record in CONNECTOR_RECORDS:
        name = record[0]
        x_value = record[1]
        y_value = record[2]
        z_value = record[3]
        rotate_right = record[4]

        assembly.Instance(
            name=name,
            part=target.parts[
                'Part-25'
            ],
            dependent=ON,
        )
        assembly.translate(
            instanceList=(name,),
            vector=(
                x_value,
                y_value,
                z_value,
            ),
        )

        if rotate_right:
            assembly.rotate(
                instanceList=(name,),
                axisPoint=(
                    x_value,
                    y_value,
                    z_value,
                ),
                axisDirection=(
                    0.0,
                    1.0,
                    0.0,
                ),
                angle=180.0,
            )

        connector_names.append(name)

    for record in PIN_RECORDS:
        name = record[0]
        x_value = record[1]
        y_value = record[2]
        z_value = record[3]

        assembly.Instance(
            name=name,
            part=target.parts[
                'Part-27'
            ],
            dependent=ON,
        )
        assembly.translate(
            instanceList=(name,),
            vector=(
                x_value,
                y_value,
                z_value,
            ),
        )
        assembly.rotate(
            instanceList=(name,),
            axisPoint=(
                x_value,
                y_value,
                z_value,
            ),
            axisDirection=(
                -1.0,
                0.0,
                0.0,
            ),
            angle=90.0,
        )

        pin_names.append(name)

    gs_load = assembly.Instance(
        name='GS_LOAD-1',
        part=target.parts[
            'GS_SHELL_PART_V23'
        ],
        dependent=ON,
    )
    gs_fix = assembly.Instance(
        name='GS_FIX-1',
        part=target.parts[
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
            3000.0,
        ),
    )
    assembly.regenerate()

    require(
        len(assembly.instances) ==
        EXPECTED_INSTANCE_COUNT,
        (
            'INSTANCE_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_INSTANCE_COUNT,
                len(assembly.instances),
            )
        ),
    )

    append_record(
        'ASSEMBLY',
        'CORE',
        (
            'INSTANCES:%d|UHPC:1|SHELL:1|'
            'CONNECTORS:%d|PINS:%d|GS:2' % (
                len(assembly.instances),
                len(connector_names),
                len(pin_names),
            )
        ),
    )

    return {
        'assembly': assembly,
        'uhpc': uhpc,
        'shell': shell,
        'connectors': tuple(
            connector_names
        ),
        'pins': tuple(pin_names),
        'gs_load': gs_load,
        'gs_fix': gs_fix,
    }


def pin_support_token(pin_name):
    pieces = pin_name.split('-')

    require(
        len(pieces) == 4,
        'PIN_INSTANCE_NAME_FORMAT_UNEXPECTED:%s' %
        pin_name,
    )
    require(
        pieces[0] == 'PART' and
        pieces[1] == '27',
        'PIN_INSTANCE_NAME_PREFIX_UNEXPECTED:%s' %
        pin_name,
    )

    return '%s_%s' % (
        pieces[2],
        pieces[3],
    )


def create_pin_support_reference_points_and_couplings(
        target,
        context):

    global PIN_SUPPORT_RUNTIME_CONTEXT

    set_context(
        'CREATE_PIN_EXTERNAL_SUPPORTS',
        TARGET_MODEL_NAME,
        'TWELVE_PINS_TWO_FIXED_END_FACE_RPS_PER_PIN',
    )

    assembly = context['assembly']
    support_records = []

    for record in PIN_RECORDS:
        pin_name = record[0]
        x_value = record[1]
        y_value = record[2]
        z_center = record[3]
        token = pin_support_token(
            pin_name
        )
        pin_instance = assembly.instances[
            pin_name
        ]

        end_contracts = (
            (
                'ZNEG',
                z_center - PIN_HALF_LENGTH,
                'PIN_SUPPORT_END_LOCAL_Y_POS',
            ),
            (
                'ZPOS',
                z_center + PIN_HALF_LENGTH,
                'PIN_SUPPORT_END_LOCAL_Y_NEG',
            ),
        )

        for (
                end_label,
                z_value,
                surface_name) in end_contracts:

            rp_feature = assembly.ReferencePoint(
                point=(
                    x_value,
                    y_value,
                    z_value,
                )
            )
            rp_object = assembly.referencePoints[
                rp_feature.id
            ]
            rp_set_name = (
                'RP_PIN_%s_%s' % (
                    token,
                    end_label,
                )
            )
            coupling_name = (
                'COUP_PIN_%s_%s_END' % (
                    token,
                    end_label,
                )
            )

            assembly.Set(
                name=rp_set_name,
                referencePoints=(
                    rp_object,
                ),
            )
            target.Coupling(
                name=coupling_name,
                controlPoint=assembly.sets[
                    rp_set_name
                ],
                surface=pin_instance.surfaces[
                    surface_name
                ],
                influenceRadius=WHOLE_SURFACE,
                couplingType=KINEMATIC,
                weightingMethod=UNIFORM,
                localCsys=None,
                u1=ON,
                u2=ON,
                u3=ON,
                ur1=ON,
                ur2=ON,
                ur3=ON,
            )

            support_records.append(
                {
                    'pin_name': pin_name,
                    'token': token,
                    'end_label': end_label,
                    'rp_set_name': rp_set_name,
                    'coupling_name': coupling_name,
                    'surface_name': surface_name,
                    'end_face_fixed_contract': True,
                    'coupling_all_dof': True,
                    'point': (
                        x_value,
                        y_value,
                        z_value,
                    ),
                }
            )

    require(
        len(support_records) == 24,
        'PIN_SUPPORT_RECORD_COUNT_NOT_24',
    )
    require(
        len(assembly.referencePoints) ==
        EXPECTED_REFERENCE_POINT_COUNT,
        (
            'REFERENCE_POINT_COUNT_AFTER_PIN_SUPPORTS_'
            'MISMATCH:EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_REFERENCE_POINT_COUNT,
                len(assembly.referencePoints),
            )
        ),
    )
    require(
        len(assembly.sets) ==
        EXPECTED_ASSEMBLY_SET_COUNT,
        (
            'ASSEMBLY_SET_COUNT_AFTER_PIN_SUPPORTS_'
            'MISMATCH:EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_ASSEMBLY_SET_COUNT,
                len(assembly.sets),
            )
        ),
    )

    context['pin_supports'] = tuple(
        support_records
    )
    PIN_SUPPORT_RUNTIME_CONTEXT = list(
        support_records
    )

    append_record(
        'PIN_EXTERNAL_SUPPORT',
        'TWELVE_PINS',
        (
            'PIN_COUNT:12|SUPPORT_RP_COUNT:24|'
            'COUPLING_COUNT:24|PIN_AXIS:GLOBAL_Z|'
            'ZNEG_END:FIXED_ALL_SIX_DOF|'
            'ZPOS_END:FIXED_ALL_SIX_DOF|'
            'END_FACE_REGION:WHOLE_SURFACE|'
            'END_COUPLING:KINEMATIC_ALL_DOF|'
            'RP_ROTATIONS:ALL_FIXED'
        ),
    )


def create_reference_points(
        assembly):

    load_feature = assembly.ReferencePoint(
        point=(
            0.0,
            0.0,
            -2.5,
        )
    )
    fix_feature = assembly.ReferencePoint(
        point=(
            0.0,
            0.0,
            3002.5,
        )
    )

    load_rp = assembly.referencePoints[
        load_feature.id
    ]
    fix_rp = assembly.referencePoints[
        fix_feature.id
    ]

    assembly.Set(
        name='RP_LOAD_GS',
        referencePoints=(
            load_rp,
        ),
    )
    assembly.Set(
        name='RP_FIX_GS',
        referencePoints=(
            fix_rp,
        ),
    )

    require(
        len(
            assembly.referencePoints
        ) == 2,
        'GS_REFERENCE_POINT_COUNT_MISMATCH',
    )

    append_record(
        'REFERENCE_POINT',
        'GS',
        (
            'LOAD:(0,0,-2.5)|'
            'FIX:(0,0,3002.5)'
        ),
    )


def create_contact_properties(target):
    shell_property = target.ContactProperty(
        'UCFT_SHELL_UHPC_CONTACT_PROPERTY'
    )
    shell_property.NormalBehavior(
        pressureOverclosure=HARD,
        allowSeparation=ON,
        constraintEnforcementMethod=DEFAULT,
    )
    shell_property.TangentialBehavior(
        formulation=PENALTY,
        directionality=ISOTROPIC,
        slipRateDependency=OFF,
        pressureDependency=OFF,
        temperatureDependency=OFF,
        dependencies=0,
        table=((
            SHELL_UHPC_FRICTION_COEFFICIENT,
        ),),
        shearStressLimit=None,
        maximumElasticSlip=FRACTION,
        fraction=0.005,
        elasticSlipStiffness=None,
    )

    pin_property = target.ContactProperty(
        'UCFT_PIN_HOLE_FRICTIONLESS_PROPERTY'
    )
    pin_property.NormalBehavior(
        pressureOverclosure=HARD,
        allowSeparation=ON,
        constraintEnforcementMethod=DEFAULT,
    )

    append_record(
        'INTERACTION_PROPERTY',
        'UCFT_SHELL_UHPC_CONTACT_PROPERTY',
        (
            'NORMAL:HARD|FRICTION:%g' %
            SHELL_UHPC_FRICTION_COEFFICIENT
        ),
    )
    append_record(
        'INTERACTION_PROPERTY',
        'UCFT_PIN_HOLE_FRICTIONLESS_PROPERTY',
        (
            'NORMAL:HARD|ALLOW_SEPARATION:ON|'
            'TANGENTIAL:DEFAULT_FRICTIONLESS|'
            'PURPOSE:ALLOW_PIN_AXIS_SLIDING_AND_HINGE_ROTATION'
        ),
    )



def create_shell_uhpc_contacts(
        target,
        context):

    global CONTACT_PROPERTY_ASSIGNMENT_RECORDS

    property_name = (
        'UCFT_SHELL_UHPC_CONTACT_PROPERTY'
    )

    mapping = (
        (
            'CONTACT_SHELL_UHPC_X_NEG',
            'SHELL_INTERFACE_X_NEG',
            'UHPC_INTERFACE_X_NEG',
        ),
        (
            'CONTACT_SHELL_UHPC_X_POS',
            'SHELL_INTERFACE_X_POS',
            'UHPC_INTERFACE_X_POS',
        ),
        (
            'CONTACT_SHELL_UHPC_Y_NEG',
            'SHELL_INTERFACE_Y_NEG',
            'UHPC_INTERFACE_Y_NEG',
        ),
        (
            'CONTACT_SHELL_UHPC_Y_POS',
            'SHELL_INTERFACE_Y_POS',
            'UHPC_INTERFACE_Y_POS',
        ),
    )

    shell = context['shell']
    uhpc = context['uhpc']

    for name, shell_surface_name, uhpc_surface_name in mapping:
        target.SurfaceToSurfaceContactExp(
            name=name,
            createStepName='Step-1',
            master=shell.surfaces[
                shell_surface_name
            ],
            slave=uhpc.surfaces[
                uhpc_surface_name
            ],
            sliding=FINITE,
            interactionProperty=property_name,
            mechanicalConstraint=KINEMATIC,
        )
        CONTACT_PROPERTY_ASSIGNMENT_RECORDS.append(
            (
                name,
                property_name,
            )
        )

    append_record(
        'INTERACTION',
        'SHELL_UHPC',
        'COUNT:4',
    )


def create_pin_hole_contacts(
        target,
        context):

    global CONTACT_PROPERTY_ASSIGNMENT_RECORDS

    property_name = (
        'UCFT_PIN_HOLE_FRICTIONLESS_PROPERTY'
    )

    index = 0

    while index < 12:
        pin_name = context[
            'pins'
        ][index]
        connector_name = context[
            'connectors'
        ][index]
        pin_instance = (
            context['assembly'].instances[
                pin_name
            ]
        )
        connector_instance = (
            context['assembly'].instances[
                connector_name
            ]
        )

        target.SurfaceToSurfaceContactExp(
            name=(
                'CONTACT_PIN_HOLE_%02d' %
                (index + 1)
            ),
            createStepName='Step-1',
            master=pin_instance.surfaces[
                'PIN_CYLINDRICAL_CONTACT'
            ],
            slave=connector_instance.surfaces[
                'CONNECTOR_HOLE_WALL'
            ],
            sliding=FINITE,
            interactionProperty=property_name,
            mechanicalConstraint=KINEMATIC,
        )
        CONTACT_PROPERTY_ASSIGNMENT_RECORDS.append(
            (
                'CONTACT_PIN_HOLE_%02d' %
                (index + 1),
                property_name,
            )
        )

        index += 1

    append_record(
        'INTERACTION',
        'PIN_HOLE',
        'COUNT:12',
    )


def create_connector_shell_ties(
        target,
        context):

    shell_master = context[
        'shell'
    ].surfaces[
        'SHELL_ALL_FACES'
    ]
    surface_names = (
        'CONNECTOR_TIE_BACK',
        'CONNECTOR_TIE_LOWER',
        'CONNECTOR_TIE_UPPER',
    )
    tie_count = 0

    connector_index = 0

    while connector_index < 12:
        connector_name = context[
            'connectors'
        ][connector_index]
        connector = context[
            'assembly'
        ].instances[
            connector_name
        ]

        group_index = 0

        while group_index < 3:
            surface_name = surface_names[
                group_index
            ]

            target.Tie(
                name=(
                    'TIE_CONNECTOR_SHELL_%02d_%d' % (
                        connector_index + 1,
                        group_index + 1,
                    )
                ),
                master=shell_master,
                slave=connector.surfaces[
                    surface_name
                ],
                positionToleranceMethod=COMPUTED,
                adjust=ON,
                tieRotations=ON,
                thickness=ON,
            )

            tie_count += 1
            group_index += 1

        connector_index += 1

    require(
        tie_count == 36,
        'CONNECTOR_SHELL_TIE_COUNT_NOT_36',
    )

    append_record(
        'CONSTRAINT',
        'CONNECTOR_SHELL_TIES',
        'COUNT:36',
    )


def create_embedded_region(
        target,
        context):

    pbl_region = context[
        'shell'
    ].sets[
        'UCFT_PBL_EMBEDDED_INTERIOR_ELEMENTS'
    ]
    excluded_region = context[
        'shell'
    ].sets[
        'UCFT_PBL_NONEMBEDDED_SKIN_ROW_ELEMENTS'
    ]
    host_region = context[
        'uhpc'
    ].sets['C']

    require(
        len(pbl_region.elements) ==
        EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT,
        (
            'PBL_EMBEDDED_INTERIOR_ELEMENT_COUNT_'
            'MISMATCH:EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT,
                len(pbl_region.elements),
            )
        ),
    )
    require(
        len(excluded_region.elements) ==
        EXPECTED_PBL_EXCLUDED_SKIN_ROW_ELEMENT_COUNT,
        (
            'PBL_NONEMBEDDED_SKIN_ROW_ELEMENT_COUNT_'
            'MISMATCH:EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_PBL_EXCLUDED_SKIN_ROW_ELEMENT_COUNT,
                len(excluded_region.elements),
            )
        ),
    )
    require(
        len(host_region.elements) > 0,
        'UHPC_HOST_ELEMENT_SET_EMPTY',
    )

    target.EmbeddedRegion(
        name='EMBED_PBL_IN_UHPC',
        embeddedRegion=pbl_region,
        hostRegion=host_region,
        weightFactorTolerance=1.0e-6,
        absoluteTolerance=0.0,
        fractionalTolerance=0.05,
        toleranceMethod=BOTH,
    )

    append_record(
        'CONSTRAINT',
        'EMBED_PBL_IN_UHPC',
        (
            'EMBEDDED_INTERIOR_PBL_ELEMENTS:%d|'
            'NONEMBEDDED_SKIN_ROW_ELEMENTS:%d|'
            'HOST_ELEMENTS:%d|'
            'SOURCE_EQUIVALENT_THREE_OF_FOUR_ROWS:YES' % (
                len(pbl_region.elements),
                len(excluded_region.elements),
                len(host_region.elements),
            )
        ),
    )

def create_gs_ties(
        target,
        context):

    ties = (
        (
            'TIE_LOAD_GS_NEGY_TO_UHPC_END',
            context[
                'gs_load'
            ].surfaces['GS_TIE_NEGY'],
            context[
                'uhpc'
            ].surfaces[
                'UHPC_END_LOAD_NEGY'
            ],
        ),
        (
            'TIE_LOAD_GS_POSY_TO_UHPC_END',
            context[
                'gs_load'
            ].surfaces['GS_TIE_POSY'],
            context[
                'uhpc'
            ].surfaces[
                'UHPC_END_LOAD_POSY'
            ],
        ),
        (
            'TIE_FIX_GS_NEGY_TO_UHPC_END',
            context[
                'gs_fix'
            ].surfaces['GS_TIE_NEGY'],
            context[
                'uhpc'
            ].surfaces[
                'UHPC_END_FIX_NEGY'
            ],
        ),
        (
            'TIE_FIX_GS_POSY_TO_UHPC_END',
            context[
                'gs_fix'
            ].surfaces['GS_TIE_POSY'],
            context[
                'uhpc'
            ].surfaces[
                'UHPC_END_FIX_POSY'
            ],
        ),
    )

    for name, master, slave in ties:
        target.Tie(
            name=name,
            master=master,
            slave=slave,
            positionToleranceMethod=COMPUTED,
            adjust=OFF,
            tieRotations=ON,
            thickness=ON,
        )

    append_record(
        'CONSTRAINT',
        'GS_UHPC_TIES',
        'COUNT:4',
    )


def create_gs_steel_end_ties(
        target,
        context):

    target.Tie(
        name='TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
        master=context[
            'gs_load'
        ].surfaces[
            'GS_COMPLETE_FACE'
        ],
        slave=context[
            'shell'
        ].surfaces[
            'SHELL_END_LOAD'
        ],
        positionToleranceMethod=COMPUTED,
        adjust=OFF,
        tieRotations=ON,
        thickness=OFF,
    )
    target.Tie(
        name='TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
        master=context[
            'gs_fix'
        ].surfaces[
            'GS_COMPLETE_FACE'
        ],
        slave=context[
            'shell'
        ].surfaces[
            'SHELL_END_FIX'
        ],
        positionToleranceMethod=COMPUTED,
        adjust=OFF,
        tieRotations=ON,
        thickness=OFF,
    )

    append_record(
        'CONSTRAINT',
        'GS_STEEL_END_TIES',
        (
            'COUNT:2|ADJUST:OFF|THICKNESS:OFF|'
            'SOURCE_ARCHITECTURE:NODE_TO_SURFACE_TIED_NSET'
        ),
    )


def create_gs_couplings(
        target,
        context):

    assembly = context['assembly']

    target.Coupling(
        name='COUP_RP_LOAD_TO_GS_MIDLINE',
        controlPoint=assembly.sets[
            'RP_LOAD_GS'
        ],
        surface=context[
            'gs_load'
        ].surfaces['GS_MIDLINE'],
        influenceRadius=WHOLE_SURFACE,
        couplingType=KINEMATIC,
        weightingMethod=UNIFORM,
        localCsys=None,
        u1=ON,
        u2=ON,
        u3=ON,
        ur1=OFF,
        ur2=ON,
        ur3=ON,
    )
    target.Coupling(
        name='COUP_RP_FIX_TO_GS_MIDLINE',
        controlPoint=assembly.sets[
            'RP_FIX_GS'
        ],
        surface=context[
            'gs_fix'
        ].surfaces['GS_MIDLINE'],
        influenceRadius=WHOLE_SURFACE,
        couplingType=KINEMATIC,
        weightingMethod=UNIFORM,
        localCsys=None,
        u1=ON,
        u2=ON,
        u3=ON,
        ur1=OFF,
        ur2=ON,
        ur3=ON,
    )

    append_record(
        'CONSTRAINT',
        'GS_COUPLINGS',
        'COUNT:2',
    )


def create_step_bcs_and_outputs(
        target,
        context):

    set_context(
        'CREATE_ANALYSIS',
        TARGET_MODEL_NAME,
        'STEP_BC_AMPLITUDE_OUTPUT',
    )

    target.ExplicitDynamicsStep(
        name='Step-1',
        previous='Initial',
        timePeriod=STEP_TIME_PERIOD,
        improvedDtMethod=ON,
    )

    target.SmoothStepAmplitude(
        name='AMP_LOAD_U3',
        timeSpan=STEP,
        data=(
            (0.0, 0.0),
            (
                STEP_TIME_PERIOD,
                1.0,
            ),
        ),
    )

    assembly = context['assembly']

    target.DisplacementBC(
        name='BC_RP_FIX_ALL',
        createStepName='Initial',
        region=assembly.sets[
            'RP_FIX_GS'
        ],
        u1=SET,
        u2=SET,
        u3=SET,
        ur1=SET,
        ur2=SET,
        ur3=SET,
    )
    target.DisplacementBC(
        name='BC_RP_LOAD_GUIDE',
        createStepName='Initial',
        region=assembly.sets[
            'RP_LOAD_GS'
        ],
        u1=SET,
        u2=SET,
        u3=UNSET,
        ur1=SET,
        ur2=SET,
        ur3=SET,
    )
    target.DisplacementBC(
        name='BC_RP_LOAD_U3',
        createStepName='Step-1',
        region=assembly.sets[
            'RP_LOAD_GS'
        ],
        u1=UNSET,
        u2=UNSET,
        u3=LOAD_DISPLACEMENT_U3,
        ur1=UNSET,
        ur2=UNSET,
        ur3=UNSET,
        amplitude='AMP_LOAD_U3',
    )

    global PIN_SUPPORT_BC_CONTRACT_RECORDS

    for support in context['pin_supports']:
        bc_name = (
            'BC_PIN_%s_%s_FIXED' % (
                support['token'],
                support['end_label'],
            )
        )
        target.DisplacementBC(
            name=bc_name,
            createStepName='Initial',
            region=assembly.sets[
                support['rp_set_name']
            ],
            u1=SET,
            u2=SET,
            u3=SET,
            ur1=SET,
            ur2=SET,
            ur3=SET,
        )
        PIN_SUPPORT_BC_CONTRACT_RECORDS.append(
            (
                bc_name,
                support['rp_set_name'],
                'U1_FIXED',
                'U2_FIXED',
                'U3_FIXED',
                'UR1_FIXED',
                'UR2_FIXED',
                'UR3_FIXED',
            )
        )

    if 'F-Output-1' in native_sorted_keys(
            target.fieldOutputRequests):
        del target.fieldOutputRequests[
            'F-Output-1'
        ]

    if 'H-Output-1' in native_sorted_keys(
            target.historyOutputRequests):
        del target.historyOutputRequests[
            'H-Output-1'
        ]

    target.FieldOutputRequest(
        name='F-OUTPUT-CORE',
        createStepName='Step-1',
        variables=(
            'S',
            'LE',
            'U',
            'V',
            'A',
            'RF',
            'CF',
            'CSTRESS',
            'CDISP',
            'STATUS',
            'ENER',
        ),
        numIntervals=100,
    )
    target.HistoryOutputRequest(
        name='H-OUTPUT-RP-LOAD',
        createStepName='Step-1',
        variables=(
            'U3',
            'RF3',
        ),
        region=assembly.sets[
            'RP_LOAD_GS'
        ],
        numIntervals=200,
    )
    target.HistoryOutputRequest(
        name='H-OUTPUT-RP-FIX',
        createStepName='Step-1',
        variables=(
            'U3',
            'RF3',
        ),
        region=assembly.sets[
            'RP_FIX_GS'
        ],
        numIntervals=200,
    )
    target.HistoryOutputRequest(
        name='H-OUTPUT-ENERGY',
        createStepName='Step-1',
        variables=(
            'ALLAE',
            'ALLCD',
            'ALLFD',
            'ALLIE',
            'ALLKE',
            'ALLSE',
            'ALLWK',
            'ETOTAL',
        ),
        numIntervals=200,
    )

    append_record(
        'ANALYSIS',
        'STEP_BC_OUTPUT',
        (
            'STEP:EXPLICIT_5S|'
            'LOAD_U3:15|PIN_SUPPORT_BC:24|BC_COUNT:%d|'
            'FIELD_OUTPUT:%d|HISTORY_OUTPUT:%d' % (
                len(
                    target.boundaryConditions
                ),
                len(
                    target.fieldOutputRequests
                ),
                len(
                    target.historyOutputRequests
                ),
            )
        ),
    )


def create_complete_mechanism(
        target,
        context):

    create_reference_points(
        context['assembly']
    )
    create_pin_support_reference_points_and_couplings(
        target,
        context,
    )
    create_step_bcs_and_outputs(
        target,
        context,
    )
    create_contact_properties(target)
    create_shell_uhpc_contacts(
        target,
        context,
    )
    create_pin_hole_contacts(
        target,
        context,
    )
    create_connector_shell_ties(
        target,
        context,
    )
    create_embedded_region(
        target,
        context,
    )
    create_gs_ties(
        target,
        context,
    )
    create_gs_steel_end_ties(
        target,
        context,
    )
    create_gs_couplings(
        target,
        context,
    )


def audit_instance_distribution(
        assembly):

    counts = {
        'UHPC': 0,
        'SHELL': 0,
        'CONNECTOR': 0,
        'PIN': 0,
        'GS': 0,
        'OTHER': 0,
    }

    for name in native_sorted_keys(
            assembly.instances):
        instance = assembly.instances[name]
        part_name = instance.partName

        if part_name == 'c-c':
            counts['UHPC'] += 1
        elif part_name == 'c-s-shell':
            counts['SHELL'] += 1
        elif part_name == 'Part-25':
            counts['CONNECTOR'] += 1
        elif part_name == 'Part-27':
            counts['PIN'] += 1
        elif part_name == (
                'GS_SHELL_PART_V23'):
            counts['GS'] += 1
        else:
            counts['OTHER'] += 1

    pass_value = (
        counts['UHPC'] == 1 and
        counts['SHELL'] == 1 and
        counts['CONNECTOR'] == 12 and
        counts['PIN'] == 12 and
        counts['GS'] == 2 and
        counts['OTHER'] == 0
    )

    print(
        'INSTANCE_DISTRIBUTION_AUDIT='
        'UHPC:%d|SHELL:%d|CONNECTOR:%d|'
        'PIN:%d|GS:%d|OTHER:%d|PASS:%s' % (
            counts['UHPC'],
            counts['SHELL'],
            counts['CONNECTOR'],
            counts['PIN'],
            counts['GS'],
            counts['OTHER'],
            yes_no(pass_value),
        )
    )

    require(
        pass_value,
        'INSTANCE_DISTRIBUTION_AUDIT_FAILED',
    )


def audit_target_model(target):
    set_context(
        'POSTBUILD_AUDIT',
        TARGET_MODEL_NAME,
        'FULL_MINIMUM_COMPLETE_CONTRACT',
    )

    part_names = native_sorted_keys(
        target.parts
    )
    instance_names = native_sorted_keys(
        target.rootAssembly.instances
    )

    require(
        part_names == (
            'GS_SHELL_PART_V23',
            'Part-25',
            'Part-27',
            'c-c',
            'c-s-shell',
        ),
        'TARGET_PART_NAMES_NOT_EXACT',
    )

    for deprecated_name in (
            DEPRECATED_PART_NAMES):
        require(
            deprecated_name not in
            part_names,
            (
                'DEPRECATED_PART_PRESENT:%s' %
                deprecated_name
            ),
        )

    require(
        len(instance_names) ==
        EXPECTED_INSTANCE_COUNT,
        'TARGET_INSTANCE_COUNT_NOT_28',
    )
    audit_instance_distribution(
        target.rootAssembly
    )

    require(
        len(target.constraints) ==
        EXPECTED_CONSTRAINT_COUNT,
        (
            'TARGET_CONSTRAINT_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_CONSTRAINT_COUNT,
                len(target.constraints),
            )
        ),
    )
    require(
        len(target.interactions) ==
        EXPECTED_INTERACTION_COUNT,
        (
            'TARGET_INTERACTION_COUNT_MISMATCH:'
            'EXPECTED=%d:ACTUAL=%d' % (
                EXPECTED_INTERACTION_COUNT,
                len(target.interactions),
            )
        ),
    )
    require(
        len(
            target.rootAssembly.referencePoints
        ) == EXPECTED_REFERENCE_POINT_COUNT,
        'TARGET_REFERENCE_POINT_COUNT_NOT_26',
    )
    require(
        len(
            target.rootAssembly.sets
        ) == EXPECTED_ASSEMBLY_SET_COUNT,
        'TARGET_ASSEMBLY_SET_COUNT_NOT_26',
    )
    require(
        len(
            target.interactionProperties
        ) == EXPECTED_INTERACTION_PROPERTY_COUNT,
        'TARGET_INTERACTION_PROPERTY_COUNT_NOT_2',
    )
    require(
        len(
            target.boundaryConditions
        ) == EXPECTED_BOUNDARY_CONDITION_COUNT,
        'TARGET_BOUNDARY_CONDITION_COUNT_NOT_27',
    )
    require(
        len(target.steps) ==
        EXPECTED_STEP_COUNT,
        'TARGET_STEP_COUNT_NOT_2',
    )
    require(
        len(target.loads) == 0,
        'TARGET_LOAD_REPOSITORY_NOT_ZERO',
    )

    required_constraint_names = (
        'COUP_RP_FIX_TO_GS_MIDLINE',
        'COUP_RP_LOAD_TO_GS_MIDLINE',
        'EMBED_PBL_IN_UHPC',
        'TIE_FIX_GS_NEGY_TO_UHPC_END',
        'TIE_FIX_GS_POSY_TO_UHPC_END',
        'TIE_LOAD_GS_NEGY_TO_UHPC_END',
        'TIE_LOAD_GS_POSY_TO_UHPC_END',
        'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
        'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
    )
    constraint_names = native_sorted_keys(
        target.constraints
    )

    for name in required_constraint_names:
        require(
            name in constraint_names,
            (
                'REQUIRED_CONSTRAINT_MISSING:%s' %
                name
            ),
        )

    required_property_names = (
        'UCFT_SHELL_UHPC_CONTACT_PROPERTY',
        'UCFT_PIN_HOLE_FRICTIONLESS_PROPERTY',
    )
    property_names = native_sorted_keys(
        target.interactionProperties
    )

    for name in required_property_names:
        require(
            name in property_names,
            (
                'REQUIRED_INTERACTION_PROPERTY_MISSING:%s' %
                name
            ),
        )

    boundary_condition_names = native_sorted_keys(
        target.boundaryConditions
    )
    target_support_records = tuple(
        target_support for target_support in
        PIN_SUPPORT_RUNTIME_CONTEXT
    )
    pin_support_coupling_count = 0
    pin_support_bc_count = 0
    pin_support_rp_set_count = 0

    for support_set_name in native_sorted_keys(
            target.rootAssembly.sets):
        if support_set_name.startswith('RP_PIN_'):
            pin_support_rp_set_count += 1

    require(
        pin_support_rp_set_count == 24,
        (
            'PIN_SUPPORT_RP_SET_COUNT_MISMATCH:'
            'EXPECTED=24:ACTUAL=%d' %
            pin_support_rp_set_count
        ),
    )

    for constraint_name in constraint_names:
        if constraint_name.startswith('COUP_PIN_'):
            pin_support_coupling_count += 1

    for bc_name in boundary_condition_names:
        if bc_name.startswith('BC_PIN_'):
            pin_support_bc_count += 1

    require(
        pin_support_coupling_count == 24,
        (
            'PIN_SUPPORT_COUPLING_COUNT_MISMATCH:'
            'EXPECTED=24:ACTUAL=%d' %
            pin_support_coupling_count
        ),
    )
    require(
        pin_support_bc_count == 24,
        (
            'PIN_SUPPORT_BC_COUNT_MISMATCH:'
            'EXPECTED=24:ACTUAL=%d' %
            pin_support_bc_count
        ),
    )

    require(
        len(PIN_SUPPORT_BC_CONTRACT_RECORDS) == 24,
        (
            'PIN_SUPPORT_BC_CONTRACT_RECORD_COUNT_'
            'MISMATCH:EXPECTED=24:ACTUAL=%d' %
            len(PIN_SUPPORT_BC_CONTRACT_RECORDS)
        ),
    )

    expected_fixed_bc_names = []
    expected_rp_set_names = []

    for support in target_support_records:
        require(
            support['end_face_fixed_contract'] is True,
            (
                'PIN_END_FACE_FIXED_CONTRACT_FLAG_FALSE:%s:%s' % (
                    support['pin_name'],
                    support['end_label'],
                )
            ),
        )
        require(
            support['coupling_all_dof'] is True,
            (
                'PIN_END_FACE_COUPLING_ALL_DOF_FLAG_FALSE:%s:%s' % (
                    support['pin_name'],
                    support['end_label'],
                )
            ),
        )
        expected_fixed_bc_names.append(
            'BC_PIN_%s_%s_FIXED' % (
                support['token'],
                support['end_label'],
            )
        )
        expected_rp_set_names.append(
            support['rp_set_name']
        )

    expected_fixed_bc_names.sort()
    expected_rp_set_names.sort()

    recorded_fixed_bc_names = []
    recorded_rp_set_names = []

    for record in PIN_SUPPORT_BC_CONTRACT_RECORDS:
        require(
            len(record) == 8,
            'PIN_SUPPORT_BC_CONTRACT_RECORD_LENGTH_NOT_8',
        )
        require(
            record[2:] == (
                'U1_FIXED',
                'U2_FIXED',
                'U3_FIXED',
                'UR1_FIXED',
                'UR2_FIXED',
                'UR3_FIXED',
            ),
            (
                'PIN_SUPPORT_BC_NOT_ALL_SIX_DOF_FIXED:%s' %
                record[0]
            ),
        )
        recorded_fixed_bc_names.append(
            record[0]
        )
        recorded_rp_set_names.append(
            record[1]
        )

    recorded_fixed_bc_names.sort()
    recorded_rp_set_names.sort()

    require(
        tuple(recorded_fixed_bc_names) ==
        tuple(expected_fixed_bc_names),
        'PIN_FIXED_BC_NAMES_NOT_EXACT',
    )
    require(
        tuple(recorded_rp_set_names) ==
        tuple(expected_rp_set_names),
        'PIN_FIXED_BC_RP_SET_NAMES_NOT_EXACT',
    )

    actual_pin_bc_names = []

    for bc_name in boundary_condition_names:
        if bc_name.startswith('BC_PIN_'):
            actual_pin_bc_names.append(
                bc_name
            )

    actual_pin_bc_names.sort()

    require(
        tuple(actual_pin_bc_names) ==
        tuple(expected_fixed_bc_names),
        'ACTUAL_PIN_FIXED_BC_NAMES_NOT_EXACT',
    )

    require(
        len(CONTACT_PROPERTY_ASSIGNMENT_RECORDS) == 16,
        (
            'CONTACT_PROPERTY_ASSIGNMENT_RECORD_COUNT_'
            'MISMATCH:EXPECTED=16:ACTUAL=%d' %
            len(CONTACT_PROPERTY_ASSIGNMENT_RECORDS)
        ),
    )

    assignment_by_interaction = {}

    for (
            recorded_interaction_name,
            recorded_property_name) in (
                CONTACT_PROPERTY_ASSIGNMENT_RECORDS):

        require(
            recorded_interaction_name not in
            assignment_by_interaction,
            (
                'DUPLICATE_CONTACT_PROPERTY_ASSIGNMENT_RECORD:%s' %
                recorded_interaction_name
            ),
        )
        assignment_by_interaction[
            recorded_interaction_name
        ] = recorded_property_name

    interaction_names = native_sorted_keys(
        target.interactions
    )
    require(
        native_sorted_keys(
            assignment_by_interaction
        ) == interaction_names,
        'CONTACT_PROPERTY_ASSIGNMENT_KEYS_NOT_EXACT',
    )

    pin_hole_interaction_count = 0
    shell_uhpc_interaction_count = 0

    for interaction_name in interaction_names:
        interaction = target.interactions[
            interaction_name
        ]

        require(
            type(interaction).__name__ ==
            'SurfaceToSurfaceExp',
            (
                'INTERACTION_RUNTIME_TYPE_NOT_'
                'SURFACETOSURFACEEXP:%s:%s' % (
                    interaction_name,
                    type(interaction).__name__,
                )
            ),
        )
        require(
            interaction.name ==
            interaction_name,
            (
                'INTERACTION_NAME_MEMBER_MISMATCH:%s' %
                interaction_name
            ),
        )
        require(
            interaction.suppressed is False,
            (
                'INTERACTION_SUPPRESSED:%s' %
                interaction_name
            ),
        )
        require(
            interaction.sliding == FINITE,
            (
                'INTERACTION_SLIDING_NOT_FINITE:%s' %
                interaction_name
            ),
        )
        require(
            interaction.mechanicalConstraint ==
            KINEMATIC,
            (
                'INTERACTION_MECHANICAL_CONSTRAINT_'
                'NOT_KINEMATIC:%s' %
                interaction_name
            ),
        )

        if interaction_name.startswith(
                'CONTACT_PIN_HOLE_'):
            pin_hole_interaction_count += 1
            require(
                assignment_by_interaction[
                    interaction_name
                ] ==
                'UCFT_PIN_HOLE_FRICTIONLESS_PROPERTY',
                (
                    'PIN_HOLE_CONSTRUCTOR_PROPERTY_'
                    'CONTRACT_MISMATCH:%s' %
                    interaction_name
                ),
            )
        elif interaction_name.startswith(
                'CONTACT_SHELL_UHPC_'):
            shell_uhpc_interaction_count += 1
            require(
                assignment_by_interaction[
                    interaction_name
                ] ==
                'UCFT_SHELL_UHPC_CONTACT_PROPERTY',
                (
                    'SHELL_UHPC_CONSTRUCTOR_PROPERTY_'
                    'CONTRACT_MISMATCH:%s' %
                    interaction_name
                ),
            )
        else:
            require(
                False,
                (
                    'UNEXPECTED_INTERACTION_NAME:%s' %
                    interaction_name
                ),
            )

    require(
        pin_hole_interaction_count == 12,
        (
            'PIN_HOLE_INTERACTION_COUNT_MISMATCH:'
            'EXPECTED=12:ACTUAL=%d' %
            pin_hole_interaction_count
        ),
    )
    require(
        shell_uhpc_interaction_count == 4,
        (
            'SHELL_UHPC_INTERACTION_COUNT_MISMATCH:'
            'EXPECTED=4:ACTUAL=%d' %
            shell_uhpc_interaction_count
        ),
    )

    step_interaction_states = (
        target.steps[
            'Step-1'
        ].interactionStates
    )
    require(
        native_sorted_keys(
            step_interaction_states
        ) == interaction_names,
        'STEP1_INTERACTION_STATE_KEYS_NOT_EXACT',
    )

    for interaction_name in interaction_names:
        state = step_interaction_states[
            interaction_name
        ]
        require(
            type(state).__name__ ==
            'SurfaceToSurfaceExpState',
            (
                'INTERACTION_STATE_RUNTIME_TYPE_MISMATCH:'
                '%s:%s' % (
                    interaction_name,
                    type(state).__name__,
                )
            ),
        )

    print(
        'INTERACTION_PROPERTY_DIRECT_MEMBER_AVAILABLE=NO'
    )
    print(
        'INTERACTION_PROPERTY_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO'
    )
    print(
        'CONTACT_PROPERTY_LINK_BUILD_CONTRACT_AUDIT='
        'CONSTRUCTOR_ARGUMENT_RECORDS:16|'
        'INTERACTION_OBJECTS:16|STEP1_STATES:16|PASS:YES'
    )
    print(
        'CONTACT_PROPERTY_LINK_RUNTIME_SOURCE_VALIDATION='
        'PENDING_CONTROLLED_WRITEINPUT'
    )

    print(
        'PIN_END_FACE_FIXED_KINEMATIC_CONTRACT_AUDIT='
        'PIN_COUNT:12|SUPPORT_RP_COUNT:24|'
        'SUPPORT_COUPLING_COUNT:24|SUPPORT_BC_COUNT:24|'
        'PIN_AXIS:GLOBAL_Z|END_FACE_REGION:WHOLE_SURFACE|'
        'END_COUPLING:KINEMATIC_ALL_DOF|'
        'ZNEG_RP:U1_U2_U3_UR1_UR2_UR3_FIXED|'
        'ZPOS_RP:U1_U2_U3_UR1_UR2_UR3_FIXED|'
        'PIN_HOLE_TANGENTIAL:FRICTIONLESS|'
        'PIN_HOLE_SLIDING:FINITE|PASS:YES'
    )

    require(
        len(
            target.parts[
                'GS_SHELL_PART_V23'
            ].nodes
        ) == 2313,
        'GS_POSTBUILD_NODE_COUNT_NOT_2313',
    )
    require(
        len(
            target.parts[
                'GS_SHELL_PART_V23'
            ].elements
        ) == 2048,
        'GS_POSTBUILD_ELEMENT_COUNT_NOT_2048',
    )

    repaired_shell_part = target.parts[
        'c-s-shell'
    ]
    repaired_shell_instance = (
        target.rootAssembly.instances[
            'C-S-SHELL-1'
        ]
    )

    require(
        len(repaired_shell_part.nodes) ==
        EXPECTED_SHELL_NODE_COUNT_AFTER_PBL_REPAIR,
        'POSTBUILD_REPAIRED_SHELL_NODE_COUNT_MISMATCH',
    )
    require(
        len(repaired_shell_part.elements) ==
        EXPECTED_SHELL_ELEMENT_COUNT_AFTER_PBL_REPAIR,
        'POSTBUILD_REPAIRED_SHELL_ELEMENT_COUNT_MISMATCH',
    )
    require(
        (
            'UCFT_PBL_EMBEDDED_INTERIOR_ELEMENTS'
            in native_sorted_keys(
                repaired_shell_part.sets
            )
        ),
        'POSTBUILD_PBL_EMBEDDED_INTERIOR_SET_MISSING',
    )
    require(
        (
            'UCFT_PBL_NONEMBEDDED_SKIN_ROW_ELEMENTS'
            in native_sorted_keys(
                repaired_shell_part.sets
            )
        ),
        'POSTBUILD_PBL_NONEMBEDDED_SKIN_ROW_SET_MISSING',
    )
    require(
        len(
            repaired_shell_part.sets[
                'UCFT_PBL_EMBEDDED_INTERIOR_ELEMENTS'
            ].elements
        ) ==
        EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT,
        'POSTBUILD_PBL_EMBEDDED_ELEMENT_COUNT_MISMATCH',
    )
    require(
        len(
            repaired_shell_part.sets[
                'UCFT_PBL_NONEMBEDDED_SKIN_ROW_ELEMENTS'
            ].elements
        ) ==
        EXPECTED_PBL_EXCLUDED_SKIN_ROW_ELEMENT_COUNT,
        'POSTBUILD_PBL_NONEMBEDDED_ELEMENT_COUNT_MISMATCH',
    )
    require(
        len(
            repaired_shell_instance.sets[
                'UCFT_PBL_EMBEDDED_INTERIOR_ELEMENTS'
            ].elements
        ) ==
        EXPECTED_PBL_EMBEDDED_ELEMENT_COUNT,
        'INSTANCE_PBL_EMBEDDED_ELEMENT_COUNT_MISMATCH',
    )
    require(
        len(
            repaired_shell_instance.sets[
                'UCFT_PBL_NONEMBEDDED_SKIN_ROW_ELEMENTS'
            ].elements
        ) ==
        EXPECTED_PBL_EXCLUDED_SKIN_ROW_ELEMENT_COUNT,
        'INSTANCE_PBL_NONEMBEDDED_ELEMENT_COUNT_MISMATCH',
    )

    print(
        'PBL_SOURCE_EQUIVALENT_REPAIR_AUDIT='
        'HEIGHT_EDGE_COUNT:350|'
        'HEIGHT_EDGE_TOPOLOGY:25_RIBS_X_14_Z_STATIONS|'
        'HEIGHT_DIVISIONS:4|'
        'PBL_ALL_ELEMENTS:6100|'
        'EMBEDDED_INTERIOR_ELEMENTS:4575|'
        'NONEMBEDDED_SKIN_ROW_ELEMENTS:1525|'
        'EMBEDDED_UNIQUE_NODES:6200|'
        'SOURCE_MODEL_EMBEDDED_ELEMENTS:4575|'
        'SOURCE_MODEL_EMBEDDED_NODES:6200|'
        'MDB_CONNECTIVITY_RESOLUTION:INTERNAL_NODE_INDEX|'
        'PASS:YES'
    )
    print(
        'PBL_EMBEDDED_EXTERIOR_TOLERANCE_INCREASED=NO'
    )
    print(
        'PBL_SKIN_JUNCTION_ROW_EMBEDDED=NO'
    )

    for part_name in (
            'c-c',
            'c-s-shell',
            'Part-25',
            'Part-27'):
        require(
            len(
                target.parts[
                    part_name
                ].nodes
            ) > 0,
            (
                'POSTBUILD_PART_NODE_COUNT_ZERO:%s' %
                part_name
            ),
        )
        require(
            len(
                target.parts[
                    part_name
                ].elements
            ) > 0,
            (
                'POSTBUILD_PART_ELEMENT_COUNT_ZERO:%s' %
                part_name
            ),
        )

    print(
        'TARGET_REPOSITORY_AUDIT='
        'PARTS:%d|INSTANCES:%d|MATERIALS:%d|'
        'SECTIONS:%d|SETS:%d|SURFACES:%d|'
        'REFERENCE_POINTS:%d|CONSTRAINTS:%d|'
        'INTERACTIONS:%d|INTERACTION_PROPERTIES:%d|'
        'BOUNDARY_CONDITIONS:%d|LOADS:%d|'
        'STEPS:%d|FIELD_OUTPUTS:%d|'
        'HISTORY_OUTPUTS:%d' % (
            len(target.parts),
            len(
                target.rootAssembly.instances
            ),
            len(target.materials),
            len(target.sections),
            len(
                target.rootAssembly.sets
            ),
            len(
                target.rootAssembly.surfaces
            ),
            len(
                target.rootAssembly.referencePoints
            ),
            len(target.constraints),
            len(target.interactions),
            len(
                target.interactionProperties
            ),
            len(
                target.boundaryConditions
            ),
            len(target.loads),
            len(target.steps),
            len(
                target.fieldOutputRequests
            ),
            len(
                target.historyOutputRequests
            ),
        )
    )
    print(
        'DB_AND_DB_JIAO_PRESENT=NO'
    )
    print(
        'CORE_PHYSICAL_OBJECT_COUNT=5'
    )
    print(
        'PIN_END_FIXED_PARAMETRIC_MECHANISM='
        'SHELL_UHPC_CONTACT:4|PIN_HOLE_CONTACT:12|'
        'PIN_SUPPORT_RP:24|PIN_SUPPORT_COUPLING:24|'
        'PIN_SUPPORT_BC:24|CONNECTOR_SHELL_TIE:36|'
        'PBL_EMBEDDED_INTERIOR_ROWS:1|PBL_NONEMBEDDED_SKIN_ROWS:1525_ELEMENTS|GS_UHPC_TIE:4|'
        'GS_STEEL_END_TIE:2|RP_GS_COUPLING:2'
    )
    print(
        'EXTERNAL_PIN_SUPPORT_TOPOLOGY_CLOSED=YES'
    )
    print(
        'PIN_DUAL_END_FACE_FIXED_CONTRACT_CLOSED=YES'
    )
    print(
        'PIN_HOLE_AXIAL_SLIDING_PRESERVED=YES'
    )
    print(
        'PHYSICAL_RESPONSE_VALIDATION_PERFORMED=NO'
    )
    print(
        'TARGET_POSTBUILD_AUDIT=PASS'
    )


def preflight():
    set_context(
        'PREFLIGHT',
        TARGET_MODEL_NAME,
        'ENVIRONMENT_SOURCE_TARGET_AND_API_GATE',
    )

    exact_path = (
        normalized_path(
            text_value(mdb.pathName)
        ) ==
        normalized_path(
            EXPECTED_CAE_PATH
        )
    )
    exact_cwd = (
        normalized_path(
            os.getcwd()
        ) ==
        normalized_path(
            EXPECTED_WORKING_DIRECTORY
        )
    )

    model_names = native_sorted_keys(
        mdb.models
    )

    source_native_present = (
        SOURCE_NATIVE_MODEL_NAME in
        model_names
    )
    source_analysis_present = (
        SOURCE_ANALYSIS_MODEL_NAME in
        model_names
    )
    target_absent = (
        TARGET_MODEL_NAME not in
        model_names
    )

    print(
        'PREFLIGHT='
        'EXACT_CAE_PATH:%s|EXACT_CWD:%s|'
        'SOURCE_NATIVE_PRESENT:%s|'
        'SOURCE_ANALYSIS_PRESENT:%s|'
        'TARGET_ABSENT:%s|'
        'API_MATRIX_PRIOR_RUNTIME_RESULT:PASS' % (
            yes_no(exact_path),
            yes_no(exact_cwd),
            yes_no(source_native_present),
            yes_no(source_analysis_present),
            yes_no(target_absent),
        )
    )

    require(
        exact_path,
        'EXACT_CAE_PATH_MISMATCH',
    )
    require(
        exact_cwd,
        'EXACT_WORKING_DIRECTORY_MISMATCH',
    )
    require(
        source_native_present,
        'SOURCE_NATIVE_MODEL_MISSING',
    )
    require(
        source_analysis_present,
        'SOURCE_ANALYSIS_MODEL_MISSING',
    )
    require(
        target_absent,
        'TARGET_MODEL_ALREADY_EXISTS',
    )


def main():
    global BUILD_SUCCESS
    global TARGET_CREATED

    print(
        'UCFT_T120_PIN_END_FIXED_PBL_REPAIR_'
        'CONTROLLED_BUILD_REV18_BEGIN'
    )
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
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
        'BUILD_SCOPE='
        'GS;c-c;c-s-shell;Part-25;Part-27'
    )
    print(
        'DB_AND_DB_JIAO_BUILD_AUTHORIZED=NO'
    )
    print(
        'SOURCE_MODELS_READ_ONLY=YES'
    )
    print(
        'REV2_FAILURE_CLASS='
        'CONCRETE_SECTION_CONSTRUCTOR_USED_AS_COPY_CONSTRUCTOR'
    )
    print(
        'REV3_SECTION_COPY_POLICY='
        'MODEL_SECTION_ABSTRACT_COPY_CONSTRUCTOR'
    )
    print(
        'REV3_FAILURE_CLASS='
        'RECIPE_ASSIGN_SHELL_SECTIONS_PASSED_PYTHON_FACE_TUPLE_TO_PART_SET'
    )
    print(
        'REV4_EXACT_RECIPE_POLICY=GEOMETRY_ONLY_ASSIGN_SECTION_FALSE'
    )
    print(
        'REV4_REGION_ARRAY_POLICY='
        'RECONSTRUCT_FACEARRAY_AND_EDGEARRAY_BY_STABLE_POINTON_FINDAT'
    )
    print(
        'REV4_DIRECT_PYTHON_TUPLE_TO_SET_OR_SURFACE=NO'
    )
    print(
        'GS_STEEL_END_CANONICAL_NODE_TO_SURFACE_TIE_MECHANISM_RESTORED=YES'
    )
    print(
        'DIRECT_STEEL_END_DISPLACEMENT_BC_REPLACED_BY_GS_STEEL_TIES=YES'
    )
    print(
        'REV4_FAILURE_CLASS='
        'BASESHELL_SKETCH_CONTAINED_OUTER_PROFILE_AND_INTERNAL_PARTITION_LINES'
    )
    print(
        'REV5_GS_BUILD_POLICY='
        'BASESHELL_SINGLE_CLOSED_RECTANGLE_THEN_PARTITION_FACE_BY_SKETCH'
    )
    print(
        'REV5_GS_PARTITION_LINE_COUNT=3'
    )
    print(
        'REV5_GS_SEED_EDGE_POLICY='
        'RECONSTRUCT_NATIVE_EDGEARRAY_BEFORE_SEEDEDGE_BYNUMBER'
    )
    print(
        'DIRECT_PYTHON_EDGE_TUPLE_TO_SEEDEDGE_BYNUMBER=NO'
    )
    print(
        'REV5_FAILURE_CLASS='
        'ABAQUS_ELEMENT_TYPE_SYMBOLIC_CONSTANT_COMPARED_TO_PYTHON_STRING'
    )
    print(
        'REV6_ELEMENT_TYPE_VALIDATION_POLICY='
        'NORMALIZED_TEXT_CODE_DISTRIBUTION'
    )
    print(
        'DIRECT_SYMBOLIC_CONSTANT_TO_STRING_EQUALITY_CHECK=NO'
    )
    print(
        'REV7_SOURCE_MODEL_PHYSICAL_CORRECTNESS_ASSUMED=NO'
    )
    print(
        'REV7_SOURCE_MODEL_ROLE=GEOMETRY_AND_HISTORICAL_EVIDENCE_ONLY'
    )
    print(
        'REV7_PIN_AXIS=GLOBAL_Z_LOADING_DIRECTION'
    )
    print(
        'REV7_PIN_SUPPORT_POLICY=TWO_HINGED_END_RPS_PER_PIN|STATUS:RETIRED'
    )
    print(
        'REV7_LOCATED_FLOATING_POLICY=ZNEG_LOCATED_ZPOS_FLOATING|STATUS:RETIRED'
    )
    print(
        'REV7_PIN_HOLE_TANGENTIAL_POLICY=FRICTIONLESS'
    )
    print(
        'REV7_DIRECT_PIN_ENCASTRE=NO'
    )
    print(
        'REV7_FAILURE_CLASS=R2019X_SURFACETOSURFACEEXP_'
        'INTERACTIONPROPERTY_DIRECT_MEMBER_UNAVAILABLE'
    )
    print(
        'REV8_INTERACTION_PROPERTY_AUDIT_POLICY=CONSTRUCTOR_'
        'ASSIGNMENT_RECORD_PLUS_RUNTIME_INTERACTION_AND_STATE'
    )
    print(
        'REV8_INTERACTION_PROPERTY_DIRECT_MEMBER_ACCESS=NO'
    )
    print(
        'REV8_EXACT_PROPERTY_SOURCE_LINK_DEFERRED_TO_'
        'CONTROLLED_WRITEINPUT=YES'
    )
    print(
        'REV8_PHYSICAL_CONTRACT_FAILURE='
        'END_FACE_COUPLED_BUT_UR1_UR2_FREE_'
        'EQUIVALENT_HINGED_PIN_ENDS'
    )
    print(
        'REV9_PIN_END_SUPPORT_POLICY='
        'TWENTY_FOUR_END_FACE_RPS_ALL_SIX_DOF_FIXED'
    )
    print(
        'REV9_PIN_END_FACE_REGION_POLICY='
        'WHOLE_END_FACE_KINEMATIC_COUPLING'
    )
    print(
        'REV9_PIN_HOLE_POLICY='
        'FRICTIONLESS_FINITE_SLIDING_PRESERVED'
    )
    print(
        'REV14_DATA_CHECK_FAILURE='
        '1550_EMBEDDED_NODES_OUTSIDE_UHPC_HOST'
    )
    print(
        'REV15_GEOMETRY_RESULT='
        '25_RIBS_X_62_SKIN_SIDE_NODES_EQUALS_1550'
    )
    print(
        'REV15_FINAL_GATE_FAILURE_CLASS='
        'UNNECESSARY_REQUIREMENT_EVERY_ELEMENT_TWO_OUTSIDE_NODES'
    )
    print(
        'REV16_PBL_REPAIR_POLICY='
        'FOUR_HEIGHT_ROWS_EMBED_INTERIOR_THREE_ROWS'
    )
    print(
        'REV16_FAILURE_CLASS='
        'PBL_HEIGHT_EDGE_TOPOLOGY_ASSUMED_25_RIBS_X_2_ENDS'
    )
    print(
        'REV17_PBL_HEIGHT_EDGE_TOPOLOGY='
        '25_RIBS_X_14_LONGITUDINAL_VERTEX_STATIONS_EQUALS_350'
    )
    print(
        'REV17_PBL_LONGITUDINAL_PARTITION='
        '13_FACE_SEGMENTS_PER_RIB_14_VERTEX_STATIONS'
    )
    print(
        'REV17_FAILURE_CLASS='
        'MDB_MESHELEMENT_CONNECTIVITY_INTERNAL_INDICES_'
        'MISINTERPRETED_AS_NODE_LABELS'
    )
    print(
        'REV17_FALSE_CLASSIFICATION_RESULT='
        'EXPECTED_4575_ACTUAL_3580_DUE_TO_NODE_MAPPING_SHIFT'
    )
    print(
        'REV18_MDB_MESHELEMENT_CONNECTIVITY_POLICY='
        'RESOLVE_EXCLUSIVELY_BY_ZERO_BASED_INTERNAL_NODE_INDEX'
    )
    print(
        'REV18_ODB_CONNECTIVITY_LABEL_SEMANTICS_USED=NO'
    )
    print(
        'REV16_SOURCE_EQUIVALENT_COUNTS='
        'EMBEDDED_ELEMENTS_4575_EMBEDDED_NODES_6200'
    )
    print(
        'REV9_LOCATED_FLOATING_POLICY=RETIRED'
    )
    print(
        'SOLID_REQUIRED_ELEMENT_CODE=C3D8R'
    )
    print(
        'SHELL_REQUIRED_ELEMENT_CODE=S4R'
    )
    print(
        'CONCRETE_SECTION_OBJECTTOCOPY_CALL_COUNT=0'
    )
    print(
        'SECTION_RUNTIME_TYPE_VALIDATION=REQUIRED'
    )
    print(
        'TARGET_MODEL_CREATE_AUTHORIZED=YES'
    )
    print(
        'TARGET_MODEL_SAVE_AUTHORIZED=NO'
    )
    print(
        'JOB_CREATE_OR_SUBMIT_AUTHORIZED=NO'
    )
    print(
        'KEYWORDBLOCK_EDIT_AUTHORIZED=NO'
    )
    print(
        'FAILURE_POLICY=DELETE_ENTIRE_NEW_TARGET_MODEL'
    )
    print(
        'SUCCESS_POLICY=KEEP_NEW_TARGET_MODEL_UNSAVED'
    )
    print(
        'PIN_END_FIXED_PBL_REPAIR_MODEL_NOT_FINAL_CALIBRATED_PRODUCTION_MODEL=YES'
    )

    before = protected_snapshot()

    try:
        preflight()
        recipe_module = import_exact_recipe()

        source_native = mdb.models[
            SOURCE_NATIVE_MODEL_NAME
        ]
        source_analysis = mdb.models[
            SOURCE_ANALYSIS_MODEL_NAME
        ]

        set_context(
            'CREATE_TARGET_MODEL',
            TARGET_MODEL_NAME,
            'EMPTY_MODEL',
        )
        target = mdb.Model(
            name=TARGET_MODEL_NAME
        )
        TARGET_CREATED = True

        copy_required_materials_and_sections(
            target,
            source_native,
            source_analysis,
        )
        build_four_core_parts(
            target,
            recipe_module,
        )
        build_gs_part(target)
        create_core_meshes(target)

        context = create_instances(
            target
        )
        create_complete_mechanism(
            target,
            context,
        )
        audit_target_model(target)

        after_success = (
            protected_snapshot()
        )
        protected_unchanged = (
            protected_snapshot_equal(
                before,
                after_success,
                True,
            )
        )

        require(
            protected_unchanged,
            'PROTECTED_MODELS_CHANGED_ON_SUCCESS',
        )

        BUILD_SUCCESS = True

        print(
            'PROTECTED_EXISTING_MODELS_UNCHANGED=YES'
        )
        print(
            'TARGET_MODEL_LEFT_IN_CURRENT_SESSION=YES'
        )
        print(
            'TARGET_MODEL_SAVED_TO_MDB=NO'
        )
        print(
            'PIN_END_FIXED_PBL_REPAIR_T120_MODEL_BUILD_REV18=PASS'
        )
        print(
            'FORMAL_BATCH_MODELING_AUTHORIZED=NO'
        )
        print(
            'NEXT_STEP='
            'REVIEW_REV18_BUILD_LOG_THEN_RUN_'
            'PBL_REPAIR_CONTROLLED_WRITEINPUT_SOURCE_AUDIT'
        )

    except Exception as exc:
        print(
            'UCFT_T120_PIN_END_FIXED_PBL_REPAIR_'
            'CONTROLLED_BUILD_REV18_FAILED'
        )
        print(
            'FAILED_STAGE=%s' %
            BUILD_STAGE
        )
        print(
            'FAILED_OBJECT=%s' %
            BUILD_OBJECT
        )
        print(
            'FAILED_DETAIL=%s' %
            BUILD_DETAIL
        )
        print(
            'EXCEPTION_TYPE=%s' %
            type(exc).__name__
        )
        print(
            'EXCEPTION_MESSAGE=%s' %
            text_value(exc)
        )
        print(
            'ORIGINAL_TRACEBACK_BEGIN'
        )
        traceback.print_exc()
        print(
            'ORIGINAL_TRACEBACK_END'
        )

    finally:
        if not BUILD_SUCCESS:
            if (
                    TARGET_CREATED and
                    TARGET_MODEL_NAME in
                    native_sorted_keys(
                        mdb.models
                    )):
                del mdb.models[
                    TARGET_MODEL_NAME
                ]

            after_failure = (
                protected_snapshot()
            )
            rollback_pass = (
                protected_snapshot_equal(
                    before,
                    after_failure,
                    False,
                )
            )

            print(
                'TARGET_MODEL_ROLLBACK_PASS=%s' %
                yes_no(rollback_pass)
            )
            print(
                'PROTECTED_EXISTING_MODELS_UNCHANGED_AFTER_FAILURE=%s' %
                yes_no(rollback_pass)
            )
            print(
                'PIN_END_FIXED_PBL_REPAIR_T120_MODEL_BUILD_REV18=FAILED_SAFE'
            )
            print(
                'FORMAL_BATCH_MODELING_AUTHORIZED=NO'
            )
            print(
                'NEXT_STEP='
                'REVIEW_SINGLE_FAILED_STAGE_ONLY_'
                'WITHOUT_REAUDITING_CORE_SOURCE_MODELS'
            )

        print(
            'BUILD_RECORD_COUNT=%d' %
            len(BUILD_RECORDS)
        )
        print('SCRIPT_END=NORMAL')


main()

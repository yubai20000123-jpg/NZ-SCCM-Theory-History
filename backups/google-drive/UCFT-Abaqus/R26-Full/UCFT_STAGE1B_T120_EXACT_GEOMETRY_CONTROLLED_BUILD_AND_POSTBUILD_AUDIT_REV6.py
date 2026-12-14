# -*- coding: ascii -*-
from __future__ import print_function

import hashlib
import imp
import math
import os
import traceback

from abaqus import mdb


SCRIPT_NAME = (
    'UCFT_STAGE1B_T120_EXACT_GEOMETRY_'
    'CONTROLLED_BUILD_AND_POSTBUILD_AUDIT_REV6.py'
)
SCRIPT_REVISION = 6
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1B_T120_EXACT_BUILD_R6_'
    'GEOMSEQUENCE_CELL_VOLUME_MULTISET_CLOSURE'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

SOURCE_MODEL_NAME = (
    'Buckle-Test-T120-0707'
)
TARGET_MODEL_NAME = (
    'UCFT_T120_NATIVE_REBUILD_STAGE1'
)

IMPLEMENTATION_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1B_EXACT_GEOMETRY_'
    r'RECIPE_IMPLEMENTATION_REV3.py'
)
IMPLEMENTATION_SIZE = 45809
IMPLEMENTATION_SHA256 = (
    '99d955e93c9eb71d7c417bca0b0af82a'
    '6420a7519e445b48296a89c560f13795'
)

IMPLEMENTATION_MODULE_NAME = (
    '_ucft_stage1b_exact_recipe_implementation_r3'
)

BUILD_ORDER = (
    'Part-27',
    'Part-25',
    'DB-Jiao',
    'DB',
    'c-c',
    'c-s-shell',
)

EXPECTED_SOURCE_CANONICAL_BREP_SHA256 = {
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
}

EXPECTED_COUNTS = {
    'DB': (16, 68, 96, 45),
    'DB-Jiao': (12, 48, 69, 34),
    'Part-25': (16, 79, 125, 62),
    'Part-27': (8, 28, 34, 15),
    'c-c': (8, 36, 54, 27),
    'c-s-shell': (0, 702, 1458, 756),
}

SOURCE_HASH_TOLERANCE = 1.0e-12
BBOX_TOLERANCE = 1.0e-6
TRANSFORM_DIAGNOSTIC_TOLERANCE = 1.0e-3
AXIS_TOLERANCE = 1.0e-8

BREP_COORDINATE_TOLERANCE = 1.0e-8
BREP_LENGTH_TOLERANCE = 1.0e-8
BREP_AREA_TOLERANCE = 1.0e-6
BREP_VOLUME_TOLERANCE = 1.0e-4
BREP_NORMAL_TOLERANCE = 1.0e-10

CELL_VOLUME_RELATIVE_ACCURACY = 1.0e-10
CELL_VOLUME_FORMAL_API = (
    'PART_GETVOLUME_WITH_EXPLICIT_RELATIVE_ACCURACY'
)
CELL_GETSIZE_ROLE = 'EXACT_HASH_DIAGNOSTIC_ONLY'
SINGLE_CELL_SEQUENCE_SOURCE = (
    'PART_CELLARRAY_SLICE_BY_CELL_INDEX'
)
SINGLE_CELL_SEQUENCE_EXPECTED_COUNT = 1

CURRENT_STAGE = 'INITIALIZATION'
CURRENT_PART_NAME = 'NONE'
CURRENT_DETAIL = 'NONE'


class ControlledBuildError(Exception):
    pass


class SourceContractError(ControlledBuildError):
    pass


class PostbuildContractError(ControlledBuildError):
    pass


def set_context(
        stage,
        part_name,
        detail):

    global CURRENT_STAGE
    global CURRENT_PART_NAME
    global CURRENT_DETAIL

    CURRENT_STAGE = stage
    CURRENT_PART_NAME = part_name
    CURRENT_DETAIL = detail


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def normalize_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(path)
        )
    )


def repository_keys(repository):
    values = list(repository.keys())
    values.sort()
    return tuple(values)


def format_float(value):
    return '%.17g' % float(value)


def format_vector(value):
    return '%s,%s,%s' % (
        format_float(value[0]),
        format_float(value[1]),
        format_float(value[2]),
    )


def sha256_file(path):
    digest = hashlib.sha256()
    stream = open(path, 'rb')

    try:
        while True:
            block = stream.read(1024 * 1024)

            if not block:
                break

            digest.update(block)
    finally:
        stream.close()

    return digest.hexdigest()


def validate_file_contract(
        path,
        expected_size,
        expected_sha256):

    if not os.path.isfile(path):
        raise ControlledBuildError(
            'IMPLEMENTATION_FILE_NOT_FOUND'
        )

    actual_size = os.path.getsize(path)
    actual_sha256 = sha256_file(path)

    print(
        'IMPLEMENTATION_FILE_CONTRACT='
        'PATH:%s|SIZE:%d|EXPECTED_SIZE:%d|SIZE_MATCH:%s|'
        'SHA256:%s|EXPECTED_SHA256:%s|HASH_MATCH:%s' % (
            path,
            actual_size,
            expected_size,
            yes_no(
                actual_size ==
                expected_size
            ),
            actual_sha256,
            expected_sha256,
            yes_no(
                actual_sha256.lower() ==
                expected_sha256.lower()
            ),
        )
    )

    if (
            actual_size != expected_size or
            actual_sha256.lower() !=
            expected_sha256.lower()):
        raise ControlledBuildError(
            'IMPLEMENTATION_FILE_CONTRACT_FAILED'
        )


def coordinate3(value):
    return (
        float(value[0]),
        float(value[1]),
        float(value[2]),
    )


def vertex_coordinate(vertex):
    value = vertex.pointOn

    if len(value) <= 0:
        raise ControlledBuildError(
            'VERTEX_POINTON_EMPTY'
        )

    return coordinate3(value[0])


def vector_subtract(left, right):
    return (
        left[0] - right[0],
        left[1] - right[1],
        left[2] - right[2],
    )


def vector_cross(left, right):
    return (
        left[1] * right[2] -
        left[2] * right[1],
        left[2] * right[0] -
        left[0] * right[2],
        left[0] * right[1] -
        left[1] * right[0],
    )


def vector_dot(left, right):
    return (
        left[0] * right[0] +
        left[1] * right[1] +
        left[2] * right[2]
    )


def vector_length(value):
    return math.sqrt(
        vector_dot(value, value)
    )


def normalize_vector(value):
    length = vector_length(value)

    if length <= 0.0:
        raise ControlledBuildError(
            'ZERO_LENGTH_VECTOR'
        )

    return (
        value[0] / length,
        value[1] / length,
        value[2] / length,
    )


def canonical_normal(value):
    unit = normalize_vector(value)
    flip = False

    for component in unit:
        if abs(component) > AXIS_TOLERANCE:
            if component < 0.0:
                flip = True
            break

    if flip:
        return (
            -unit[0],
            -unit[1],
            -unit[2],
        )

    return unit


def polygon_normal(coordinates):
    count = len(coordinates)

    if count < 3:
        raise ControlledBuildError(
            'FACE_HAS_FEWER_THAN_3_VERTICES'
        )

    origin = coordinates[0]
    first_index = 1

    while first_index < count:
        first = vector_subtract(
            coordinates[first_index],
            origin,
        )

        if vector_length(first) > AXIS_TOLERANCE:
            break

        first_index += 1

    if first_index >= count:
        raise ControlledBuildError(
            'FACE_VERTEX_COORDINATES_COLLAPSED'
        )

    second_index = first_index + 1

    while second_index < count:
        second = vector_subtract(
            coordinates[second_index],
            origin,
        )
        cross = vector_cross(
            first,
            second,
        )

        if vector_length(cross) > AXIS_TOLERANCE:
            return canonical_normal(cross)

        second_index += 1

    raise ControlledBuildError(
        'FACE_NORMAL_UNRESOLVED'
    )


def coordinate_bbox(coordinates):
    if len(coordinates) <= 0:
        raise ControlledBuildError(
            'EMPTY_COORDINATE_COLLECTION'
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


def transform_coordinate(
        coordinate,
        rotation,
        translation):

    return (
        rotation[0][0] * coordinate[0] +
        rotation[0][1] * coordinate[1] +
        rotation[0][2] * coordinate[2] +
        translation[0],
        rotation[1][0] * coordinate[0] +
        rotation[1][1] * coordinate[1] +
        rotation[1][2] * coordinate[2] +
        translation[1],
        rotation[2][0] * coordinate[0] +
        rotation[2][1] * coordinate[1] +
        rotation[2][2] * coordinate[2] +
        translation[2],
    )


def part_vertex_coordinates(
        part,
        rotation,
        translation):

    values = []

    for vertex in part.vertices:
        values.append(
            transform_coordinate(
                vertex_coordinate(vertex),
                rotation,
                translation,
            )
        )

    return tuple(values)


def part_bbox(
        part,
        rotation,
        translation):

    return coordinate_bbox(
        part_vertex_coordinates(
            part,
            rotation,
            translation,
        )
    )


def face_vertex_coordinates(
        part,
        face,
        rotation,
        translation):

    values = []

    for vertex_index in face.getVertices():
        values.append(
            transform_coordinate(
                vertex_coordinate(
                    part.vertices[
                        int(vertex_index)
                    ]
                ),
                rotation,
                translation,
            )
        )

    return tuple(values)


def edge_vertex_coordinates(
        part,
        edge,
        rotation,
        translation):

    values = []

    for vertex_index in edge.getVertices():
        values.append(
            transform_coordinate(
                vertex_coordinate(
                    part.vertices[
                        int(vertex_index)
                    ]
                ),
                rotation,
                translation,
            )
        )

    return tuple(values)


def cell_vertex_coordinates(
        part,
        cell,
        rotation,
        translation):

    values = []

    for vertex_index in cell.getVertices():
        values.append(
            transform_coordinate(
                vertex_coordinate(
                    part.vertices[
                        int(vertex_index)
                    ]
                ),
                rotation,
                translation,
            )
        )

    return tuple(values)


def canonical_brep_hash(
        part,
        rotation,
        translation):

    digest = hashlib.sha256()
    records = []

    for vertex in part.vertices:
        coordinate = transform_coordinate(
            vertex_coordinate(vertex),
            rotation,
            translation,
        )
        records.append(
            'V:%s' %
            format_vector(coordinate)
        )

    for edge in part.edges:
        coordinates = list(
            edge_vertex_coordinates(
                part,
                edge,
                rotation,
                translation,
            )
        )
        coordinate_values = []

        for coordinate in coordinates:
            coordinate_values.append(
                format_vector(coordinate)
            )

        coordinate_values.sort()
        records.append(
            'E:%s:%s' % (
                format_float(
                    edge.getSize()
                ),
                '/'.join(
                    coordinate_values
                ),
            )
        )

    for face in part.faces:
        coordinates = (
            face_vertex_coordinates(
                part,
                face,
                rotation,
                translation,
            )
        )
        normal = polygon_normal(
            coordinates
        )
        bbox = coordinate_bbox(
            coordinates
        )
        offset_values = []

        for coordinate in coordinates:
            offset_values.append(
                vector_dot(
                    normal,
                    coordinate,
                )
            )

        offset_min = min(offset_values)
        offset_max = max(offset_values)
        coordinate_values = []

        for coordinate in coordinates:
            coordinate_values.append(
                format_vector(coordinate)
            )

        coordinate_values.sort()
        records.append(
            'F:%s:%s:%s:%s:%s:%s' % (
                format_float(
                    face.getSize()
                ),
                format_vector(normal),
                format_float(
                    0.5 * (
                        offset_min +
                        offset_max
                    )
                ),
                format_vector(bbox[0]),
                format_vector(bbox[1]),
                '/'.join(
                    coordinate_values
                ),
            )
        )

    for cell in part.cells:
        coordinates = (
            cell_vertex_coordinates(
                part,
                cell,
                rotation,
                translation,
            )
        )
        bbox = coordinate_bbox(
            coordinates
        )
        coordinate_values = []

        for coordinate in coordinates:
            coordinate_values.append(
                format_vector(coordinate)
            )

        coordinate_values.sort()
        records.append(
            'C:%s:%s:%s:%s' % (
                format_float(
                    cell.getSize()
                ),
                format_vector(bbox[0]),
                format_vector(bbox[1]),
                '/'.join(
                    coordinate_values
                ),
            )
        )

    records.sort()

    for value in records:
        digest.update(
            (value + '\n').encode('ascii')
        )

    return digest.hexdigest()


def quantized_integer(
        value,
        tolerance):

    if tolerance <= 0.0:
        raise ControlledBuildError(
            'NONPOSITIVE_BREP_TOLERANCE'
        )

    return int(
        round(
            float(value) /
            float(tolerance)
        )
    )


def quantized_vector(
        value,
        tolerance):

    return (
        quantized_integer(
            value[0],
            tolerance,
        ),
        quantized_integer(
            value[1],
            tolerance,
        ),
        quantized_integer(
            value[2],
            tolerance,
        ),
    )


def stable_tuple_text(value):
    if isinstance(value, tuple):
        return '(' + ','.join([
            stable_tuple_text(item)
            for item in value
        ]) + ')'

    return str(value)


def formal_cell_volume(
        part,
        cell):

    cell_index = int(
        cell.index
    )
    single_cell_sequence = (
        part.cells[
            cell_index:
            cell_index + 1
        ]
    )

    if (
            len(single_cell_sequence) !=
            SINGLE_CELL_SEQUENCE_EXPECTED_COUNT):
        raise PostbuildContractError(
            'SINGLE_CELL_GEOMSEQUENCE_COUNT_MISMATCH'
        )

    if (
            int(
                single_cell_sequence[0].index
            ) !=
            cell_index):
        raise PostbuildContractError(
            'SINGLE_CELL_GEOMSEQUENCE_INDEX_MISMATCH'
        )

    return float(
        part.getVolume(
            cells=single_cell_sequence,
            relativeAccuracy=(
                CELL_VOLUME_RELATIVE_ACCURACY
            ),
        )
    )


def tolerant_brep_components(
        part,
        rotation,
        translation):

    vertices = []
    edges = []
    faces = []
    cells = []

    for vertex in part.vertices:
        coordinate = transform_coordinate(
            vertex_coordinate(vertex),
            rotation,
            translation,
        )
        vertices.append(
            quantized_vector(
                coordinate,
                BREP_COORDINATE_TOLERANCE,
            )
        )

    for edge in part.edges:
        coordinates = list(
            edge_vertex_coordinates(
                part,
                edge,
                rotation,
                translation,
            )
        )
        coordinate_values = []

        for coordinate in coordinates:
            coordinate_values.append(
                quantized_vector(
                    coordinate,
                    BREP_COORDINATE_TOLERANCE,
                )
            )

        coordinate_values.sort()
        edges.append(
            (
                quantized_integer(
                    edge.getSize(),
                    BREP_LENGTH_TOLERANCE,
                ),
                tuple(coordinate_values),
            )
        )

    for face in part.faces:
        coordinates = (
            face_vertex_coordinates(
                part,
                face,
                rotation,
                translation,
            )
        )
        normal = polygon_normal(
            coordinates
        )
        bbox = coordinate_bbox(
            coordinates
        )
        offset_values = []

        for coordinate in coordinates:
            offset_values.append(
                vector_dot(
                    normal,
                    coordinate,
                )
            )

        coordinate_values = []

        for coordinate in coordinates:
            coordinate_values.append(
                quantized_vector(
                    coordinate,
                    BREP_COORDINATE_TOLERANCE,
                )
            )

        coordinate_values.sort()
        faces.append(
            (
                quantized_integer(
                    face.getSize(),
                    BREP_AREA_TOLERANCE,
                ),
                quantized_vector(
                    normal,
                    BREP_NORMAL_TOLERANCE,
                ),
                quantized_integer(
                    0.5 * (
                        min(offset_values) +
                        max(offset_values)
                    ),
                    BREP_COORDINATE_TOLERANCE,
                ),
                quantized_vector(
                    bbox[0],
                    BREP_COORDINATE_TOLERANCE,
                ),
                quantized_vector(
                    bbox[1],
                    BREP_COORDINATE_TOLERANCE,
                ),
                tuple(coordinate_values),
            )
        )

    for cell in part.cells:
        coordinates = (
            cell_vertex_coordinates(
                part,
                cell,
                rotation,
                translation,
            )
        )
        bbox = coordinate_bbox(
            coordinates
        )
        coordinate_values = []

        for coordinate in coordinates:
            coordinate_values.append(
                quantized_vector(
                    coordinate,
                    BREP_COORDINATE_TOLERANCE,
                )
            )

        coordinate_values.sort()
        cells.append(
            (
                quantized_integer(
                    formal_cell_volume(
                        part,
                        cell,
                    ),
                    BREP_VOLUME_TOLERANCE,
                ),
                quantized_vector(
                    bbox[0],
                    BREP_COORDINATE_TOLERANCE,
                ),
                quantized_vector(
                    bbox[1],
                    BREP_COORDINATE_TOLERANCE,
                ),
                tuple(coordinate_values),
            )
        )

    vertices.sort()
    edges.sort()
    faces.sort()
    cells.sort()

    return {
        'vertices': tuple(vertices),
        'edges': tuple(edges),
        'faces': tuple(faces),
        'cells': tuple(cells),
    }


def tolerant_brep_digest(components):
    digest = hashlib.sha256()

    for component_name in (
            'vertices',
            'edges',
            'faces',
            'cells'):

        digest.update(
            (
                component_name.upper() +
                '\n'
            ).encode('ascii')
        )

        for record in components[
                component_name]:

            digest.update(
                (
                    stable_tuple_text(record) +
                    '\n'
                ).encode('ascii')
            )

    return digest.hexdigest()


def first_component_mismatch(
        source_values,
        target_values):

    common_count = min(
        len(source_values),
        len(target_values),
    )
    index = 0

    while index < common_count:
        if (
                source_values[index] !=
                target_values[index]):

            return (
                index,
                source_values[index],
                target_values[index],
            )

        index += 1

    if len(source_values) != len(target_values):
        source_value = (
            source_values[common_count]
            if common_count <
            len(source_values)
            else
            'SOURCE_EXHAUSTED'
        )
        target_value = (
            target_values[common_count]
            if common_count <
            len(target_values)
            else
            'TARGET_EXHAUSTED'
        )

        return (
            common_count,
            source_value,
            target_value,
        )

    return None


def print_tolerant_component_contract(
        component_name,
        source_values,
        target_values):

    match = (
        source_values ==
        target_values
    )
    mismatch = first_component_mismatch(
        source_values,
        target_values,
    )

    print(
        'TOLERANT_BREP_COMPONENT='
        'NAME:%s|SOURCE_COUNT:%d|TARGET_COUNT:%d|MATCH:%s' % (
            component_name,
            len(source_values),
            len(target_values),
            yes_no(match),
        )
    )

    if mismatch is not None:
        print(
            'TOLERANT_BREP_FIRST_MISMATCH='
            'NAME:%s|INDEX:%d|SOURCE:%s|TARGET:%s' % (
                component_name,
                mismatch[0],
                stable_tuple_text(
                    mismatch[1]
                ),
                stable_tuple_text(
                    mismatch[2]
                ),
            )
        )

    return match


def identity_rotation():
    return (
        (1.0, 0.0, 0.0),
        (0.0, 1.0, 0.0),
        (0.0, 0.0, 1.0),
    )


def zero_translation():
    return (
        0.0,
        0.0,
        0.0,
    )


def automatic_alignment_translation(
        source_part,
        target_part,
        target_rotation):

    source_bbox = part_bbox(
        source_part,
        identity_rotation(),
        zero_translation(),
    )
    rotated_target_bbox = part_bbox(
        target_part,
        target_rotation,
        zero_translation(),
    )

    translation = (
        source_bbox[0][0] -
        rotated_target_bbox[0][0],
        source_bbox[0][1] -
        rotated_target_bbox[0][1],
        source_bbox[0][2] -
        rotated_target_bbox[0][2],
    )

    aligned_target_bbox = part_bbox(
        target_part,
        target_rotation,
        translation,
    )

    if (
            not vector_close(
                source_bbox[0],
                aligned_target_bbox[0],
                BBOX_TOLERANCE,
            ) or
            not vector_close(
                source_bbox[1],
                aligned_target_bbox[1],
                BBOX_TOLERANCE,
            )):
        raise PostbuildContractError(
            'AUTO_ALIGNED_TARGET_BBOX_MISMATCH'
        )

    return (
        translation,
        source_bbox,
        aligned_target_bbox,
    )


def vector_close(
        left,
        right,
        tolerance):

    index = 0

    while index < 3:
        if abs(
                float(left[index]) -
                float(right[index])
        ) > tolerance:
            return False

        index += 1

    return True


def vector_error(left, right):
    delta = vector_subtract(
        left,
        right,
    )
    return vector_length(delta)


def part_counts(part):
    return (
        len(part.cells),
        len(part.faces),
        len(part.edges),
        len(part.vertices),
    )


def section_assignment_signature(part):
    values = []
    index = 0

    for assignment in part.sectionAssignments:
        values.append(
            (
                index,
                str(
                    assignment.sectionName
                ),
                bool(
                    assignment.suppressed
                ),
                tuple([
                    str(value)
                    for value in
                    assignment.region
                ]),
            )
        )
        index += 1

    return tuple(values)


def active_part_signature(part):
    return {
        'counts': part_counts(part),
        'feature_names':
            repository_keys(
                part.features
            ),
        'feature_ids':
            repository_keys(
                part.featuresById
            ),
        'datum_keys':
            repository_keys(
                part.datums
            ),
        'set_names':
            repository_keys(
                part.sets
            ),
        'surface_names':
            repository_keys(
                part.surfaces
            ),
        'section_assignments':
            section_assignment_signature(
                part
            ),
    }


def source_model_snapshot():
    model = mdb.models[
        SOURCE_MODEL_NAME
    ]
    assembly = model.rootAssembly
    snapshot = {
        'mdb_path_name':
            str(mdb.pathName),
        'working_directory':
            str(os.getcwd()),
        'job_names':
            repository_keys(mdb.jobs),
        'part_names':
            repository_keys(model.parts),
        'material_names':
            repository_keys(
                model.materials
            ),
        'section_names':
            repository_keys(
                model.sections
            ),
        'profile_names':
            repository_keys(
                model.profiles
            ),
        'step_names':
            repository_keys(
                model.steps
            ),
        'interaction_names':
            repository_keys(
                model.interactions
            ),
        'interaction_property_names':
            repository_keys(
                model.interactionProperties
            ),
        'constraint_names':
            repository_keys(
                model.constraints
            ),
        'load_names':
            repository_keys(
                model.loads
            ),
        'boundary_condition_names':
            repository_keys(
                model.boundaryConditions
            ),
        'field_output_names':
            repository_keys(
                model.fieldOutputRequests
            ),
        'history_output_names':
            repository_keys(
                model.historyOutputRequests
            ),
        'assembly_instance_names':
            repository_keys(
                assembly.instances
            ),
        'assembly_feature_names':
            repository_keys(
                assembly.features
            ),
        'assembly_set_names':
            repository_keys(
                assembly.sets
            ),
        'assembly_surface_names':
            repository_keys(
                assembly.surfaces
            ),
        'active_parts': {},
    }

    for part_name in BUILD_ORDER:
        snapshot['active_parts'][
            part_name
        ] = active_part_signature(
            model.parts[part_name]
        )

    return snapshot


def compare_source_snapshots(
        before,
        after):

    equal = before == after

    print(
        'SOURCE_READ_ONLY_INVARIANT_COMPARISON_BEGIN'
    )
    print(
        'MDB_PATH_NAME_UNCHANGED=%s' %
        yes_no(
            before['mdb_path_name'] ==
            after['mdb_path_name']
        )
    )
    print(
        'WORKING_DIRECTORY_UNCHANGED=%s' %
        yes_no(
            before['working_directory'] ==
            after['working_directory']
        )
    )
    print(
        'JOB_NAMES_UNCHANGED=%s' %
        yes_no(
            before['job_names'] ==
            after['job_names']
        )
    )
    print(
        'SOURCE_MODEL_REPOSITORIES_UNCHANGED=%s' %
        yes_no(
            before == after
        )
    )
    print(
        'SOURCE_READ_ONLY_INVARIANTS=%s' %
        (
            'PASS'
            if equal
            else
            'FAIL'
        )
    )
    print(
        'SOURCE_READ_ONLY_INVARIANT_COMPARISON_END'
    )

    return equal


def validate_environment():
    print(
        'T120_EXACT_BUILD_ENVIRONMENT_BEGIN'
    )

    cae_match = (
        normalize_path(mdb.pathName) ==
        normalize_path(EXPECTED_CAE_PATH)
    )
    cwd_match = (
        normalize_path(os.getcwd()) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY
        )
    )
    source_present = (
        SOURCE_MODEL_NAME in
        mdb.models.keys()
    )
    target_absent = (
        TARGET_MODEL_NAME not in
        mdb.models.keys()
    )

    print(
        'EXACT_CAE_PATH_MATCH=%s' %
        yes_no(cae_match)
    )
    print(
        'EXACT_WORKING_DIRECTORY_MATCH=%s' %
        yes_no(cwd_match)
    )
    print(
        'SOURCE_MODEL_PRESENT=%s' %
        yes_no(source_present)
    )
    print(
        'TARGET_MODEL_ABSENT=%s' %
        yes_no(target_absent)
    )

    validate_file_contract(
        IMPLEMENTATION_PATH,
        IMPLEMENTATION_SIZE,
        IMPLEMENTATION_SHA256,
    )

    if (
            not cae_match or
            not cwd_match or
            not source_present or
            not target_absent):
        raise ControlledBuildError(
            'T120_EXACT_BUILD_ENVIRONMENT_FAILED'
        )

    source_model = mdb.models[
        SOURCE_MODEL_NAME
    ]

    for part_name in BUILD_ORDER:
        if (
                part_name not in
                source_model.parts.keys()):
            raise ControlledBuildError(
                'SOURCE_ACTIVE_PART_MISSING:%s' %
                part_name
            )

    print(
        'T120_EXACT_BUILD_ENVIRONMENT=PASS'
    )
    print(
        'T120_EXACT_BUILD_ENVIRONMENT_END'
    )


def load_implementation_module():
    set_context(
        'LOAD_IMPLEMENTATION_MODULE',
        'NONE',
        IMPLEMENTATION_PATH,
    )

    module = imp.load_source(
        IMPLEMENTATION_MODULE_NAME,
        IMPLEMENTATION_PATH,
    )

    if (
            str(module.SCRIPT_NAME) !=
            'UCFT_STAGE1B_EXACT_GEOMETRY_'
            'RECIPE_IMPLEMENTATION_REV3.py'):
        raise ControlledBuildError(
            'IMPLEMENTATION_SCRIPT_NAME_MISMATCH'
        )

    if int(module.SCRIPT_REVISION) != 3:
        raise ControlledBuildError(
            'IMPLEMENTATION_REVISION_MISMATCH'
        )

    if not bool(
            module.
            PARAMETRIC_FACTORY_IMPLEMENTATION_AUTHORIZED):
        raise ControlledBuildError(
            'IMPLEMENTATION_AUTHORIZATION_MISSING'
        )

    if bool(
            module.
            PARAMETRIC_FACTORY_SCRIPT_RUN_AUTHORIZED):
        raise ControlledBuildError(
            'IMPLEMENTATION_DEFAULT_RUN_GATE_CHANGED'
        )

    if bool(
            module.STAGE1B_BUILD_AUTHORIZED_NOW):
        raise ControlledBuildError(
            'IMPLEMENTATION_DEFAULT_BUILD_GATE_CHANGED'
        )

    if tuple(
            module.ACTIVE_CORE_PART_NAMES
    ) != (
            'DB',
            'DB-Jiao',
            'Part-25',
            'Part-27',
            'c-c',
            'c-s-shell',
    ):
        raise ControlledBuildError(
            'IMPLEMENTATION_ACTIVE_PART_LIST_MISMATCH'
        )

    module.validate_recipe_definitions()

    print(
        'IMPLEMENTATION_MODULE_RUNTIME_CONTRACT=PASS'
    )
    return module


def validate_source_brep_contracts():
    print(
        'SOURCE_CANONICAL_BREP_PREFLIGHT_BEGIN'
    )
    source_model = mdb.models[
        SOURCE_MODEL_NAME
    ]
    source_hashes = {}

    for part_name in BUILD_ORDER:
        set_context(
            'SOURCE_CANONICAL_BREP_PREFLIGHT',
            part_name,
            'CURRENT_SOURCE_VS_LOCKED_HASH',
        )
        source_part = source_model.parts[
            part_name
        ]
        actual_hash = canonical_brep_hash(
            source_part,
            identity_rotation(),
            zero_translation(),
        )
        expected_hash = (
            EXPECTED_SOURCE_CANONICAL_BREP_SHA256[
                part_name
            ]
        )
        match = (
            actual_hash.lower() ==
            expected_hash.lower()
        )

        print(
            'SOURCE_BREP_CONTRACT=PART:%s|'
            'ACTUAL_SHA256:%s|EXPECTED_SHA256:%s|MATCH:%s' % (
                part_name,
                actual_hash,
                expected_hash,
                yes_no(match),
            )
        )

        if not match:
            raise SourceContractError(
                'SOURCE_CANONICAL_BREP_HASH_MISMATCH:%s' %
                part_name
            )

        if (
                part_counts(source_part) !=
                EXPECTED_COUNTS[part_name]):
            raise SourceContractError(
                'SOURCE_TOPOLOGY_COUNT_MISMATCH:%s' %
                part_name
            )

        source_hashes[part_name] = (
            actual_hash
        )

    print(
        'SOURCE_CANONICAL_BREP_PREFLIGHT=PASS'
    )
    print(
        'SOURCE_CANONICAL_BREP_PREFLIGHT_END'
    )
    return source_hashes


def audit_target_part(
        implementation,
        source_hashes,
        source_model,
        target_model,
        part_name):

    set_context(
        'POSTBUILD_BREP_AUDIT',
        part_name,
        'TARGET_TO_CURRENT_SOURCE_CLOSURE',
    )

    source_part = source_model.parts[
        part_name
    ]
    target_part = target_model.parts[
        part_name
    ]
    expected_counts = (
        EXPECTED_COUNTS[
            part_name
        ]
    )
    actual_counts = part_counts(
        target_part
    )
    count_match = (
        actual_counts ==
        expected_counts
    )

    transform_record = (
        implementation.
        RECIPE_TO_SOURCE_TRANSFORM[
            part_name
        ]
    )
    rotation = tuple([
        tuple(row)
        for row in
        transform_record['rotation']
    ])
    embedded_translation = tuple(
        transform_record[
            'translation'
        ]
    )
    (
        automatic_translation,
        source_bbox,
        target_bbox,
    ) = automatic_alignment_translation(
        source_part,
        target_part,
        rotation,
    )
    translation_error = vector_error(
        automatic_translation,
        embedded_translation,
    )

    source_exact_hash = source_hashes[
        part_name
    ]
    target_exact_hash = canonical_brep_hash(
        target_part,
        rotation,
        automatic_translation,
    )
    exact_hash_match_diagnostic = (
        target_exact_hash.lower() ==
        source_exact_hash.lower()
    )

    source_components = tolerant_brep_components(
        source_part,
        identity_rotation(),
        zero_translation(),
    )
    target_components = tolerant_brep_components(
        target_part,
        rotation,
        automatic_translation,
    )
    source_tolerant_hash = (
        tolerant_brep_digest(
            source_components
        )
    )
    target_tolerant_hash = (
        tolerant_brep_digest(
            target_components
        )
    )

    vertex_match = (
        print_tolerant_component_contract(
            'VERTICES',
            source_components[
                'vertices'
            ],
            target_components[
                'vertices'
            ],
        )
    )
    edge_match = (
        print_tolerant_component_contract(
            'EDGES',
            source_components[
                'edges'
            ],
            target_components[
                'edges'
            ],
        )
    )
    face_match = (
        print_tolerant_component_contract(
            'FACES',
            source_components[
                'faces'
            ],
            target_components[
                'faces'
            ],
        )
    )
    cell_match = (
        print_tolerant_component_contract(
            'CELLS',
            source_components[
                'cells'
            ],
            target_components[
                'cells'
            ],
        )
    )

    tolerant_brep_match = (
        vertex_match and
        edge_match and
        face_match and
        cell_match and
        source_tolerant_hash ==
        target_tolerant_hash
    )

    section_assignment_count = len(
        target_part.sectionAssignments
    )

    print(
        'POSTBUILD_PART_AUDIT_BEGIN'
    )
    print(
        'PART_NAME=%s' %
        part_name
    )
    print(
        'EXPECTED_COUNTS=%s|ACTUAL_COUNTS=%s|MATCH=%s' % (
            str(expected_counts),
            str(actual_counts),
            yes_no(count_match),
        )
    )
    print(
        'SOURCE_BBOX_LOW=%s' %
        format_vector(source_bbox[0])
    )
    print(
        'SOURCE_BBOX_HIGH=%s' %
        format_vector(source_bbox[1])
    )
    print(
        'AUTO_ALIGNED_TARGET_BBOX_LOW=%s' %
        format_vector(target_bbox[0])
    )
    print(
        'AUTO_ALIGNED_TARGET_BBOX_HIGH=%s' %
        format_vector(target_bbox[1])
    )
    print(
        'AUTO_ALIGNMENT_TRANSLATION=%s' %
        format_vector(
            automatic_translation
        )
    )
    print(
        'EMBEDDED_RECIPE_TO_SOURCE_TRANSLATION=%s' %
        format_vector(
            embedded_translation
        )
    )
    print(
        'EMBEDDED_TRANSLATION_DIAGNOSTIC_ERROR=%s|'
        'WITHIN_%s_MM=%s' % (
            format_float(
                translation_error
            ),
            format_float(
                TRANSFORM_DIAGNOSTIC_TOLERANCE
            ),
            yes_no(
                translation_error <=
                TRANSFORM_DIAGNOSTIC_TOLERANCE
            ),
        )
    )
    print(
        'SOURCE_EXACT_CANONICAL_BREP_SHA256=%s' %
        source_exact_hash
    )
    print(
        'TARGET_EXACT_CANONICAL_BREP_SHA256=%s' %
        target_exact_hash
    )
    print(
        'EXACT_HASH_MATCH_DIAGNOSTIC_ONLY=%s' %
        yes_no(
            exact_hash_match_diagnostic
        )
    )
    print(
        'SOURCE_TOLERANCE_NORMALIZED_BREP_SHA256=%s' %
        source_tolerant_hash
    )
    print(
        'TARGET_TOLERANCE_NORMALIZED_BREP_SHA256=%s' %
        target_tolerant_hash
    )
    print(
        'TOLERANCE_NORMALIZED_MULTISET_BREP_MATCH=%s' %
        yes_no(
            tolerant_brep_match
        )
    )
    print(
        'BREP_TOLERANCES='
        'COORD:%s|LENGTH:%s|AREA:%s|VOLUME:%s|NORMAL:%s' % (
            format_float(
                BREP_COORDINATE_TOLERANCE
            ),
            format_float(
                BREP_LENGTH_TOLERANCE
            ),
            format_float(
                BREP_AREA_TOLERANCE
            ),
            format_float(
                BREP_VOLUME_TOLERANCE
            ),
            format_float(
                BREP_NORMAL_TOLERANCE
            ),
        )
    )
    print(
        'TARGET_SECTION_ASSIGNMENT_COUNT=%d' %
        section_assignment_count
    )
    print(
        'GEOMETRY_STAGE_SECTION_ASSIGNMENTS_EXPECTED=0'
    )
    print(
        'POSTBUILD_BREP_AUTHORITY='
        'TOLERANCE_NORMALIZED_COMPONENT_MULTISET'
    )
    print(
        'POSTBUILD_CELL_VOLUME_AUTHORITY='
        'PART_GETVOLUME_WITH_EXPLICIT_RELATIVE_ACCURACY'
    )
    print(
        'POSTBUILD_CELL_SEQUENCE_AUTHORITY='
        'PART_CELLARRAY_SLICE_BY_CELL_INDEX'
    )
    print(
        'POSTBUILD_PART_CONTRACT=%s' %
        (
            'PASS'
            if (
                count_match and
                tolerant_brep_match and
                section_assignment_count == 0
            )
            else
            'FAIL'
        )
    )
    print(
        'POSTBUILD_PART_AUDIT_END'
    )

    if not count_match:
        raise PostbuildContractError(
            'TARGET_TOPOLOGY_COUNT_MISMATCH:%s' %
            part_name
        )

    if not tolerant_brep_match:
        raise PostbuildContractError(
            'TARGET_SOURCE_TOLERANT_MULTISET_BREP_MISMATCH:%s' %
            part_name
        )

    if section_assignment_count != 0:
        raise PostbuildContractError(
            'UNEXPECTED_TARGET_SECTION_ASSIGNMENT:%s' %
            part_name
        )


def print_header():
    print(
        'UCFT_STAGE1B_T120_EXACT_GEOMETRY_'
        'CONTROLLED_BUILD_AND_POSTBUILD_AUDIT_BEGIN'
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
        'BUILD_BRANCH=T120'
    )
    print(
        'BUILD_ORDER=%s' %
        ';'.join(BUILD_ORDER)
    )
    print(
        'TARGET_MODEL_CREATION_AUTHORIZED=YES'
    )
    print(
        'TARGET_PART_CREATION_AUTHORIZED=YES'
    )
    print(
        'SOURCE_MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'SECTION_ASSIGNMENT_IN_THIS_STAGE=NO'
    )
    print(
        'ASSEMBLY_INSTANCE_CREATION_IN_THIS_STAGE=NO'
    )
    print(
        'MESH_CREATION_IN_THIS_STAGE=NO'
    )
    print(
        'JOB_CREATION_IN_THIS_STAGE=NO'
    )
    print(
        'INPUT_WRITE_IN_THIS_STAGE=NO'
    )
    print(
        'MDB_SAVE_IN_THIS_STAGE=NO'
    )
    print(
        'KEYWORDBLOCK_SYNCH_IN_THIS_STAGE=NO'
    )
    print(
        'FAILURE_ROLLBACK_TARGET_MODEL=YES'
    )
    print(
        'SUCCESS_TARGET_MODEL_RETAINED_IN_SESSION=YES'
    )
    print(
        'SOURCE_BREP_AUTHORITY='
        'CURRENT_SOURCE_MATCHED_TO_LOCKED_SHA256'
    )
    print(
        'TARGET_BREP_COMPARISON='
        'AUTO_ALIGNED_TOLERANCE_NORMALIZED_COMPONENT_MULTISET'
    )
    print(
        'EXACT_STRING_HASH_ROLE=DIAGNOSTIC_ONLY'
    )
    print(
        'SIGNED_ZERO_AND_NATIVE_FLOAT_TAIL_NORMALIZATION=ENABLED'
    )
    print(
        'DB_JIAO_RECIPE_REVISION='
        'COLLINEAR_TOP_BREAKS_AND_FULL_PRECISION_ARC_ENDPOINT'
    )
    print(
        'DB_JIAO_EXPECTED_TOPOLOGY_DELTA='
        'CELLS:0|FACES:0|EDGES:+4|VERTICES:+4'
    )
    print(
        'DB_JIAO_ARC_ENDPOINT_X=9.51099944094773'
    )
    print(
        'DB_JIAO_ARC_ENDPOINT_Y=6.91116694619279'
    )
    print(
        'DB_JIAO_EXPECTED_NUMERIC_RECOVERY='
        'EDGE_FACE_CELL_MULTISET_WITHOUT_TOLERANCE_RELAXATION'
    )
    print(
        'BREP_COORDINATE_TOLERANCE=%s' %
        format_float(
            BREP_COORDINATE_TOLERANCE
        )
    )
    print(
        'BREP_LENGTH_TOLERANCE=%s' %
        format_float(
            BREP_LENGTH_TOLERANCE
        )
    )
    print(
        'BREP_AREA_TOLERANCE=%s' %
        format_float(
            BREP_AREA_TOLERANCE
        )
    )
    print(
        'BREP_VOLUME_TOLERANCE=%s' %
        format_float(
            BREP_VOLUME_TOLERANCE
        )
    )
    print(
        'BREP_NORMAL_TOLERANCE=%s' %
        format_float(
            BREP_NORMAL_TOLERANCE
        )
    )
    print(
        'CELL_VOLUME_FORMAL_API=%s' %
        CELL_VOLUME_FORMAL_API
    )
    print(
        'CELL_VOLUME_RELATIVE_ACCURACY=%s' %
        format_float(
            CELL_VOLUME_RELATIVE_ACCURACY
        )
    )
    print(
        'CELL_GETSIZE_ROLE=%s' %
        CELL_GETSIZE_ROLE
    )
    print(
        'SINGLE_CELL_SEQUENCE_SOURCE=%s' %
        SINGLE_CELL_SEQUENCE_SOURCE
    )
    print(
        'SINGLE_CELL_SEQUENCE_EXPECTED_COUNT=%d' %
        SINGLE_CELL_SEQUENCE_EXPECTED_COUNT
    )
    print(
        'REV5_FAILURE_CLASS='
        'PYTHON_TUPLE_NOT_ACCEPTED_AS_GEOMSEQUENCE'
    )
    print(
        'REV6_CHANGE_SCOPE='
        'SINGLE_CELL_CONTAINER_TYPE_ONLY'
    )
    print(
        'DB_REV4_BOUNDARY_BREP_STATUS='
        'VERTICES_EDGES_FACES_AND_CELL_TOPOLOGY_PASS'
    )
    print(
        'DB_REV5_CHANGE_SCOPE='
        'FORMAL_CELL_VOLUME_NUMERICAL_INTEGRATION_ONLY'
    )
    print(
        'DB_REV6_CHANGE_SCOPE='
        'CELLARRAY_SLICE_REQUIRED_BY_GETVOLUME'
    )
    print(
        'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
    )


def print_failure():
    print(
        'UCFT_STAGE1B_T120_EXACT_GEOMETRY_'
        'CONTROLLED_BUILD_AND_POSTBUILD_AUDIT_FAILED'
    )
    print(
        'FAILED_STAGE=%s' %
        CURRENT_STAGE
    )
    print(
        'FAILED_PART_NAME=%s' %
        CURRENT_PART_NAME
    )
    print(
        'FAILED_DETAIL=%s' %
        CURRENT_DETAIL
    )
    print(
        'ORIGINAL_TRACEBACK_BEGIN'
    )
    print(
        traceback.format_exc()
    )
    print(
        'ORIGINAL_TRACEBACK_END'
    )


def rollback_target_model():
    rollback_pass = True

    print(
        'TARGET_MODEL_ROLLBACK_BEGIN'
    )

    if TARGET_MODEL_NAME in mdb.models.keys():
        try:
            del mdb.models[
                TARGET_MODEL_NAME
            ]
        except Exception:
            rollback_pass = False
            print(
                'TARGET_MODEL_DELETE_TRACEBACK_BEGIN'
            )
            print(
                traceback.format_exc()
            )
            print(
                'TARGET_MODEL_DELETE_TRACEBACK_END'
            )

    target_absent = (
        TARGET_MODEL_NAME not in
        mdb.models.keys()
    )

    if not target_absent:
        rollback_pass = False

    print(
        'TARGET_MODEL_ABSENT_AFTER_ROLLBACK=%s' %
        yes_no(target_absent)
    )
    print(
        'TARGET_MODEL_ROLLBACK=%s' %
        (
            'PASS'
            if rollback_pass
            else
            'FAIL'
        )
    )
    print(
        'TARGET_MODEL_ROLLBACK_END'
    )

    return rollback_pass


def main():
    before_snapshot = None
    target_created = False
    print_header()

    try:
        validate_environment()
        before_snapshot = (
            source_model_snapshot()
        )
        implementation = (
            load_implementation_module()
        )
        source_hashes = (
            validate_source_brep_contracts()
        )

        set_context(
            'CREATE_TARGET_MODEL',
            'NONE',
            TARGET_MODEL_NAME,
        )
        target_model = mdb.Model(
            name=TARGET_MODEL_NAME
        )
        target_created = True
        source_model = mdb.models[
            SOURCE_MODEL_NAME
        ]

        print(
            'TARGET_MODEL_CREATED=YES'
        )

        for part_name in BUILD_ORDER:
            set_context(
                'BUILD_TARGET_PART',
                part_name,
                'CALL_EXACT_RECIPE_BUILDER',
            )
            print(
                'TARGET_PART_BUILD_BEGIN=%s' %
                part_name
            )
            implementation.build_exact_active_part(
                target_model,
                'T120',
                part_name,
                False,
                implementation.
                REQUIRED_EXECUTION_TOKEN,
            )
            print(
                'TARGET_PART_BUILD_API_RETURNED=%s' %
                part_name
            )
            audit_target_part(
                implementation,
                source_hashes,
                source_model,
                target_model,
                part_name,
            )
            print(
                'TARGET_PART_BUILD_AND_AUDIT_PASS=%s' %
                part_name
            )

        set_context(
            'FINAL_TARGET_MODEL_CONTRACT',
            'NONE',
            'SIX_PART_REPOSITORY',
        )
        target_part_names = repository_keys(
            target_model.parts
        )
        expected_target_part_names = list(
            BUILD_ORDER
        )
        expected_target_part_names.sort()
        expected_target_part_names = tuple(
            expected_target_part_names
        )

        if (
                target_part_names !=
                expected_target_part_names):
            raise PostbuildContractError(
                'TARGET_PART_REPOSITORY_MISMATCH'
            )

        if len(
                target_model.rootAssembly.instances
        ) != 0:
            raise PostbuildContractError(
                'TARGET_ASSEMBLY_NOT_EMPTY'
            )

        after_snapshot = (
            source_model_snapshot()
        )
        source_unchanged = (
            compare_source_snapshots(
                before_snapshot,
                after_snapshot,
            )
        )

        if not source_unchanged:
            raise PostbuildContractError(
                'SOURCE_MODEL_CHANGED_DURING_BUILD'
            )

        print(
            'UCFT_STAGE1B_T120_EXACT_GEOMETRY_'
            'CONTROLLED_BUILD_AND_POSTBUILD_AUDIT_'
            'COMPLETED_SUCCESSFULLY'
        )
        print(
            'TARGET_MODEL_CREATED=YES'
        )
        print(
            'TARGET_MODEL_RETAINED_IN_CURRENT_SESSION=YES'
        )
        print(
            'TARGET_MODEL_SAVED_TO_MDB=NO'
        )
        print(
            'TARGET_PART_COUNT=6'
        )
        print(
            'TARGET_PART_NAMES=%s' %
            ';'.join(
                target_part_names
            )
        )
        print(
            'ALL_6_TARGET_PART_TOPOLOGY_CONTRACTS=PASS'
        )
        print(
            'ALL_6_TARGET_SOURCE_TOLERANCE_NORMALIZED_BREP_CONTRACTS=PASS'
        )
        print(
            'TARGET_ASSEMBLY_INSTANCE_COUNT=0'
        )
        print(
            'TARGET_SECTION_ASSIGNMENT_COUNT_TOTAL=0'
        )
        print(
            'SOURCE_READ_ONLY_INVARIANTS_FINAL=PASS'
        )
        print(
            'T120_EXACT_GEOMETRY_STAGE=PASS'
        )
        print(
            'T120_ASSEMBLY_BUILD_AUTHORIZED=YES'
        )
        print(
            'T120_MATERIAL_SECTION_MESH_BUILD_AUTHORIZED=NO'
        )
        print(
            'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
        )
        print(
            'NEXT_STEP=GENERATE_CONTROLLED_T120_'
            'ACTIVE_INSTANCE_ASSEMBLY_FROM_CANONICAL_BLUEPRINT'
        )
        print(
            'UCFT_STAGE1B_T120_EXACT_GEOMETRY_'
            'CONTROLLED_BUILD_AND_POSTBUILD_AUDIT_END'
        )
        print(
            'SCRIPT_END=NORMAL'
        )

    except Exception:
        print_failure()
        rollback_pass = True

        if target_created:
            rollback_pass = (
                rollback_target_model()
            )

        source_unchanged = False

        if before_snapshot is not None:
            try:
                source_unchanged = (
                    compare_source_snapshots(
                        before_snapshot,
                        source_model_snapshot(),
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
            'TARGET_MODEL_ROLLBACK_AFTER_FAILURE=%s' %
            (
                'PASS'
                if rollback_pass
                else
                'FAIL'
            )
        )
        print(
            'T120_EXACT_GEOMETRY_STAGE=FAILED_SAFE'
        )
        print(
            'T120_ASSEMBLY_BUILD_AUTHORIZED=NO'
        )
        print(
            'STAGE1B_COMPLETE_MODEL_BUILD_AUTHORIZED_NOW=False'
        )

        if (
                source_unchanged and
                rollback_pass):
            print(
                'SCRIPT_END=NORMAL_AFTER_SAFE_ROLLBACK'
            )
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_'
                'WITH_PARTIAL_SAFETY_EVALUATION'
            )


main()

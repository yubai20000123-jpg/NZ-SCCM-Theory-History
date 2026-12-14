# -*- coding: ascii -*-
from __future__ import print_function

from abaqusConstants import *
import math
import mesh


MODULE_NAME = (
    'UCFT_PARAMETRIC_OFFSET_NORMAL_'
    'INTERACTION_FACTORY_V3R2.py'
)
MODULE_REVISION = 32
MODULE_BUILD_MARKER = (
    'UCFT_PBL_NORMAL_FIXED_IN_GEOMETRY_GENERATION_'
    'NO_POST_GEOMETRY_FLIP_MECHANISM_FACTORY_V3R2'
)

SOURCE_NATIVE_MODEL_NAME = (
    'Buckle-Test-T120-0707'
)
SOURCE_ANALYSIS_MODEL_NAME = (
    'UCFT_T120_GS_EXPLICIT'
)
SOURCE_SHELL_PART_CANONICAL_NAME = 'c-s-shell'
SOURCE_NATIVE_EXPECTED_PART_KEY = 'c-s-shell'
SOURCE_ANALYSIS_EXPECTED_PART_KEY = 'C-S-SHELL'
SOURCE_NATIVE_PBL_SET_NAME = 'PBL'
SOURCE_ANALYSIS_PBL_SECTION_TOKEN = 'PICKEDSET61'

EXPECTED_SOURCE_OUTER_OFFSET_TYPE = (
    'BOTTOM_SURFACE'
)
EXPECTED_SOURCE_PBL_OFFSET_TYPE = (
    'MIDDLE_SURFACE'
)
EXPECTED_SOURCE_OUTER_REFERENCE_SHIFT_MM = (
    -2.0
)
EXPECTED_SOURCE_PBL_REFERENCE_SHIFT_MM = (
    0.0
)

SHELL_UHPC_FRICTION_COEFFICIENT = 0.4
STEP_TIME_PERIOD = 5.0
LOAD_DISPLACEMENT_U3 = 15.0

GEOMETRY_TOL = 1.0e-6
NORMAL_TOL = 1.0e-8
PHYSICAL_GAP_TOL = 1.0e-8

PIN_HALF_LENGTH = 130.0
GS_RP_OFFSET_RATIO_TO_TOTAL_DEPTH = 0.05

OUTER_TARGET_SET_PREFIXES = (
    'TOP_SUBPLATE_',
    'BOTTOM_SUBPLATE_',
    'SIDE_SHELL_X_NEG',
    'SIDE_SHELL_X_POS',
)
TARGET_PBL_SET_NAME = (
    'UCFT_PBL_WEB_FACES'
)

PBL_EXCLUSION_SET_NAMES = (
    'UCFT_PBL_ROOT_NODES',
    'UCFT_PBL_GS_END_NODES',
    'UCFT_PBL_FORBIDDEN_EMBEDDED_NODES',
    'UCFT_PBL_EMBEDDED_INTERIOR_ELEMENTS',
    (
        'UCFT_PBL_NONEMBEDDED_'
        'CONSTRAINT_EXCLUSION_ELEMENTS'
    ),
)

SHELL_INTERFACE_SURFACE_NAMES = (
    'SHELL_INTERFACE_X_NEG',
    'SHELL_INTERFACE_X_POS',
    'SHELL_INTERFACE_Y_NEG',
    'SHELL_INTERFACE_Y_POS',
)

CORE_SURFACE_NAMES_TO_REBUILD = (
    'UHPC_INTERFACE_X_NEG',
    'UHPC_INTERFACE_X_POS',
    'UHPC_INTERFACE_Y_NEG',
    'UHPC_INTERFACE_Y_POS',
    'UHPC_END_LOAD_ALL',
    'UHPC_END_FIX_ALL',
    'UHPC_END_LOAD_NEGY',
    'UHPC_END_LOAD_CENTER',
    'UHPC_END_LOAD_POSY',
    'UHPC_END_FIX_NEGY',
    'UHPC_END_FIX_CENTER',
    'UHPC_END_FIX_POSY',
)


class MechanismFactoryError(Exception):
    pass


def fail(message):
    raise MechanismFactoryError(message)


def require(condition, message):
    if not condition:
        fail(message)


def text(value):
    try:
        return str(value)
    except Exception:
        return '<UNPRINTABLE>'


try:
    STRING_TYPES = (
        basestring,
    )
except Exception:
    STRING_TYPES = (
        str,
    )


def normalize(value):
    return text(value).strip().upper()


def sorted_keys(repository):
    keys = list(
        repository.keys()
    )
    keys.sort()

    return tuple(
        keys
    )


def resolve_repository_key_casefold(
        repository,
        requested_name,
        object_kind):

    requested = normalize(
        requested_name
    )
    matches = []

    for key in repository.keys():
        if normalize(
                key) == requested:
            matches.append(
                key
            )

    require(
        len(matches) == 1,
        (
            'CASEFOLD_REPOSITORY_KEY_RESOLUTION_'
            'NOT_UNIQUE:KIND=%s|REQUESTED=%s|'
            'MATCHES=%s|AVAILABLE=%s' % (
                object_kind,
                requested_name,
                text(
                    matches
                ),
                text(
                    sorted_keys(
                        repository
                    )
                ),
            )
        ),
    )

    actual = matches[0]
    print(
        'SOURCE_REPOSITORY_KEY_RESOLUTION='
        'KIND:%s|REQUESTED:%s|ACTUAL:%s|'
        'CASE_EXACT:%s|PASS:YES' % (
            object_kind,
            requested_name,
            actual,
            (
                'YES'
                if actual ==
                requested_name
                else 'NO'
            ),
        )
    )

    return actual


def close(
        first,
        second,
        tolerance=GEOMETRY_TOL):

    return abs(
        float(first) -
        float(second)
    ) <= float(
        tolerance
    )


def vector_dot(
        first,
        second):

    return (
        float(first[0]) *
        float(second[0]) +
        float(first[1]) *
        float(second[1]) +
        float(first[2]) *
        float(second[2])
    )


def vector_norm(vector):
    return math.sqrt(
        vector_dot(
            vector,
            vector,
        )
    )


def unit_vector(vector):
    magnitude = vector_norm(
        vector
    )
    require(
        magnitude >
        NORMAL_TOL,
        'ZERO_NORMAL_VECTOR',
    )

    return (
        float(vector[0]) /
        magnitude,
        float(vector[1]) /
        magnitude,
        float(vector[2]) /
        magnitude,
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


def face_normal(face):
    value = face.getNormal()

    require(
        len(value) == 3,
        'FACE_NORMAL_STRUCTURE_UNSUPPORTED',
    )

    return unit_vector(
        (
            float(value[0]),
            float(value[1]),
            float(value[2]),
        )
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


def classify_faces(
        part,
        predicate,
        name):

    result = []

    for face in part.faces:
        centroid = robust_centroid3(
            face
        )

        if predicate(
                centroid):
            result.append(
                face
            )

    require(
        len(result) > 0,
        'FACE_CLASSIFICATION_EMPTY:%s' %
        name,
    )

    return tuple(
        result
    )


def create_face_surface(
        part,
        name,
        faces,
        side):

    if name in sorted_keys(
            part.surfaces):
        del part.surfaces[
            name
        ]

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
            'UNKNOWN_SURFACE_SIDE:%s' %
            side
        )


def create_edge_surface(
        part,
        name,
        edges,
        side):

    if name in sorted_keys(
            part.surfaces):
        del part.surfaces[
            name
        ]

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


def assignment_region_set_name(
        part,
        assignment):

    region = assignment.region

    require(
        isinstance(
            region,
            tuple
        ),
        (
            'SECTION_ASSIGNMENT_REGION_NOT_TUPLE:'
            'TYPE=%s' %
            type(
                region
            ).__name__
        ),
    )

    candidates = []

    for value in region:
        if not isinstance(
                value,
                STRING_TYPES):
            continue

        if value in sorted_keys(
                part.sets):
            candidates.append(
                value
            )

    require(
        len(candidates) == 1,
        (
            'SECTION_ASSIGNMENT_REGION_SET_RESOLUTION_'
            'NOT_UNIQUE:REGION=%s|CANDIDATES=%s' % (
                text(
                    region
                ),
                text(
                    candidates
                ),
            )
        ),
    )

    return candidates[0]


def section_assignment_by_set_name(
        part):

    result = {}

    for index, assignment in enumerate(
            part.sectionAssignments):
        set_name = assignment_region_set_name(
            part,
            assignment,
        )

        require(
            set_name not in result,
            (
                'DUPLICATE_SECTION_ASSIGNMENT_SET:%s' %
                set_name
            ),
        )
        result[
            set_name
        ] = {
            'index': index,
            'assignment': assignment,
            'section_name': (
                assignment.sectionName
            ),
            'offset': float(
                assignment.offset
            ),
            'offset_type': text(
                assignment.offsetType
            ),
            'thickness_assignment': text(
                assignment.thicknessAssignment
            ),
            'suppressed': bool(
                assignment.suppressed
            ),
        }

    return result


def expected_inward_normal_for_outer_face(
        centroid,
        width,
        height):

    x_value = float(
        centroid[0]
    )
    y_value = float(
        centroid[1]
    )

    if close(
            x_value,
            0.0):
        return (
            1.0,
            0.0,
            0.0,
        )

    if close(
            x_value,
            width):
        return (
            -1.0,
            0.0,
            0.0,
        )

    if close(
            y_value,
            0.0):
        return (
            0.0,
            1.0,
            0.0,
        )

    if close(
            y_value,
            height):
        return (
            0.0,
            -1.0,
            0.0,
        )

    fail(
        'OUTER_FACE_NOT_ON_EXPECTED_BOUNDARY:'
        'CENTROID=%s' %
        text(
            centroid
        )
    )


def audit_face_normal_contract(
        faces,
        expected_function,
        name):

    mismatch = []
    counts = {
        '+X': 0,
        '-X': 0,
        '+Y': 0,
        '-Y': 0,
        '+Z': 0,
        '-Z': 0,
        'OTHER': 0,
    }

    for face in faces:
        normal = face_normal(
            face
        )
        centroid = robust_centroid3(
            face
        )
        expected = expected_function(
            centroid
        )
        dot_value = vector_dot(
            normal,
            expected,
        )

        if (
                dot_value <
                1.0 -
                NORMAL_TOL):
            mismatch.append(
                face
            )

        axis_index = max(
            range(3),
            key=lambda index: abs(
                normal[index]
            ),
        )
        axis_value = normal[
            axis_index
        ]

        if (
                abs(
                    abs(
                        axis_value
                    ) -
                    1.0
                ) >
                NORMAL_TOL):
            counts[
                'OTHER'
            ] += 1
        else:
            labels = (
                ('+X', '-X'),
                ('+Y', '-Y'),
                ('+Z', '-Z'),
            )
            counts[
                labels[
                    axis_index
                ][
                    0
                    if axis_value > 0.0
                    else 1
                ]
            ] += 1

    print(
        'FACE_NORMAL_CONTRACT='
        'NAME:%s|FACES:%d|MISMATCH:%d|'
        'PLUS_X:%d|MINUS_X:%d|'
        'PLUS_Y:%d|MINUS_Y:%d|'
        'PLUS_Z:%d|MINUS_Z:%d|OTHER:%d' % (
            name,
            len(
                faces
            ),
            len(
                mismatch
            ),
            counts[
                '+X'
            ],
            counts[
                '-X'
            ],
            counts[
                '+Y'
            ],
            counts[
                '-Y'
            ],
            counts[
                '+Z'
            ],
            counts[
                '-Z'
            ],
            counts[
                'OTHER'
            ],
        )
    )

    return tuple(
        mismatch
    )


def section_assignment_records(
        part):

    records = []

    for index, assignment in enumerate(
            part.sectionAssignments):
        records.append(
            {
                'index': index,
                'assignment': assignment,
                'section_name': (
                    assignment.sectionName
                ),
                'offset': float(
                    assignment.offset
                ),
                'offset_type': normalize(
                    assignment.offsetType
                ),
                'thickness_assignment': normalize(
                    assignment.thicknessAssignment
                ),
                'suppressed': bool(
                    assignment.suppressed
                ),
                'region_raw': (
                    assignment.region
                ),
            }
        )

    return tuple(
        records
    )


def assignment_offset_signature(
        records):

    counts = {}

    for record in records:
        key = record[
            'offset_type'
        ]
        counts[
            key
        ] = (
            counts.get(
                key,
                0,
            ) +
            1
        )

    return counts


def classify_native_source_faces(
        part):

    bbox = part.vertices.getBoundingBox()
    low = tuple(
        float(value)
        for value in bbox[
            'low'
        ]
    )
    high = tuple(
        float(value)
        for value in bbox[
            'high'
        ]
    )

    outer = []
    pbl = []

    for face in part.faces:
        centroid = robust_centroid3(
            face
        )

        is_outer = (
            close(
                centroid[0],
                low[0]
            ) or
            close(
                centroid[0],
                high[0]
            ) or
            close(
                centroid[1],
                low[1]
            ) or
            close(
                centroid[1],
                high[1]
            )
        )

        if is_outer:
            outer.append(
                face
            )
        else:
            pbl.append(
                face
            )

    require(
        len(outer) > 0,
        'SOURCE_NATIVE_OUTER_FACE_CLASSIFICATION_EMPTY',
    )
    require(
        len(pbl) > 0,
        'SOURCE_NATIVE_PBL_FACE_CLASSIFICATION_EMPTY',
    )
    require(
        len(outer) +
        len(pbl) ==
        len(
            part.faces
        ),
        'SOURCE_NATIVE_FACE_CLASSIFICATION_NOT_CONSERVATIVE',
    )

    return {
        'bbox_low': low,
        'bbox_high': high,
        'width': (
            high[0] -
            low[0]
        ),
        'height': (
            high[1] -
            low[1]
        ),
        'outer_faces': tuple(
            outer
        ),
        'pbl_faces': tuple(
            pbl
        ),
    }


def expected_inward_normal_native(
        centroid,
        bbox_low,
        bbox_high):

    if close(
            centroid[0],
            bbox_low[0]):
        return (
            1.0,
            0.0,
            0.0,
        )

    if close(
            centroid[0],
            bbox_high[0]):
        return (
            -1.0,
            0.0,
            0.0,
        )

    if close(
            centroid[1],
            bbox_low[1]):
        return (
            0.0,
            1.0,
            0.0,
        )

    if close(
            centroid[1],
            bbox_high[1]):
        return (
            0.0,
            -1.0,
            0.0,
        )

    fail(
        'SOURCE_NATIVE_OUTER_FACE_NOT_ON_BBOX:'
        'CENTROID=%s' %
        text(
            centroid
        )
    )


def audit_native_source_shell(
        model):

    part_key = (
        resolve_repository_key_casefold(
            model.parts,
            SOURCE_NATIVE_EXPECTED_PART_KEY,
            (
                'NATIVE_SHELL_PART:%s' %
                model.name
            ),
        )
    )
    part = model.parts[
        part_key
    ]

    require(
        len(part.faces) > 0 and
        len(part.vertices) > 0,
        (
            'SOURCE_NATIVE_SHELL_NOT_GEOMETRY_BACKED:'
            'PART=%s|FACES=%d|VERTICES=%d' % (
                part_key,
                len(
                    part.faces
                ),
                len(
                    part.vertices
                ),
            )
        ),
    )

    records = section_assignment_records(
        part
    )
    require(
        len(records) == 2,
        (
            'SOURCE_NATIVE_SECTION_ASSIGNMENT_COUNT_'
            'NOT_2:ACTUAL=%d' %
            len(
                records
            )
        ),
    )

    for record in records:
        require(
            not record[
                'suppressed'
            ],
            (
                'SOURCE_NATIVE_SECTION_ASSIGNMENT_'
                'SUPPRESSED:INDEX=%d' %
                record[
                    'index'
                ]
            ),
        )
        require(
            close(
                record[
                    'offset'
                ],
                0.0,
            ),
            (
                'SOURCE_NATIVE_SECTION_OFFSET_NOT_ZERO:'
                'INDEX=%d|VALUE=%g' % (
                    record[
                        'index'
                    ],
                    record[
                        'offset'
                    ],
                )
            ),
        )

    signature = assignment_offset_signature(
        records
    )
    require(
        signature.get(
            'BOTTOM_SURFACE',
            0,
        ) == 1 and
        signature.get(
            'MIDDLE_SURFACE',
            0,
        ) == 1 and
        len(signature) == 2,
        (
            'SOURCE_NATIVE_OFFSET_SIGNATURE_MISMATCH:'
            'ACTUAL=%s' %
            text(
                signature
            )
        ),
    )

    outer_record = [
        item
        for item in records
        if item[
            'offset_type'
        ] ==
        'BOTTOM_SURFACE'
    ][0]
    pbl_record = [
        item
        for item in records
        if item[
            'offset_type'
        ] ==
        'MIDDLE_SURFACE'
    ][0]

    classification = (
        classify_native_source_faces(
            part
        )
    )

    outer_mismatch = (
        audit_face_normal_contract(
            classification[
                'outer_faces'
            ],
            lambda centroid:
            expected_inward_normal_native(
                centroid,
                classification[
                    'bbox_low'
                ],
                classification[
                    'bbox_high'
                ],
            ),
            (
                '%s_NATIVE_OUTER' %
                model.name
            ),
        )
    )
    pbl_mismatch = (
        audit_face_normal_contract(
            classification[
                'pbl_faces'
            ],
            lambda centroid: (
                1.0,
                0.0,
                0.0,
            ),
            (
                '%s_NATIVE_PBL' %
                model.name
            ),
        )
    )

    require(
        len(outer_mismatch) == 0,
        (
            'SOURCE_NATIVE_OUTER_NORMAL_CONTRACT_'
            'FAILED:MISMATCH=%d' %
            len(
                outer_mismatch
            )
        ),
    )
    require(
        len(pbl_mismatch) == 0,
        (
            'SOURCE_NATIVE_PBL_NORMAL_CONTRACT_'
            'FAILED:MISMATCH=%d' %
            len(
                pbl_mismatch
            )
        ),
    )

    print(
        'SOURCE_NATIVE_SHELL_CONTRACT='
        'MODEL:%s|PART_KEY:%s|'
        'GEOMETRY_FACES:%d|OUTER_FACES:%d|'
        'PBL_FACES:%d|'
        'OUTER_SECTION:%s|'
        'OUTER_OFFSET_TYPE:BOTTOM_SURFACE|'
        'PBL_SECTION:%s|'
        'PBL_OFFSET_TYPE:MIDDLE_SURFACE|'
        'NORMAL_AUDIT:PASS' % (
            model.name,
            part_key,
            len(
                part.faces
            ),
            len(
                classification[
                    'outer_faces'
                ]
            ),
            len(
                classification[
                    'pbl_faces'
                ]
            ),
            outer_record[
                'section_name'
            ],
            pbl_record[
                'section_name'
            ],
        )
    )

    return {
        'model_name': model.name,
        'part_key': part_key,
        'outer_offset_type': (
            'BOTTOM_SURFACE'
        ),
        'pbl_offset_type': (
            'MIDDLE_SURFACE'
        ),
        'outer_section_name': (
            outer_record[
                'section_name'
            ]
        ),
        'pbl_section_name': (
            pbl_record[
                'section_name'
            ]
        ),
        'outer_face_count': len(
            classification[
                'outer_faces'
            ]
        ),
        'pbl_face_count': len(
            classification[
                'pbl_faces'
            ]
        ),
        'width': classification[
            'width'
        ],
        'height': classification[
            'height'
        ],
    }


def audit_analysis_source_shell(
        model):

    part_key = (
        resolve_repository_key_casefold(
            model.parts,
            SOURCE_ANALYSIS_EXPECTED_PART_KEY,
            (
                'ANALYSIS_SHELL_PART:%s' %
                model.name
            ),
        )
    )
    part = model.parts[
        part_key
    ]

    require(
        len(part.faces) == 0 and
        len(part.vertices) == 0,
        (
            'SOURCE_ANALYSIS_SHELL_EXPECTED_ORPHAN_MESH:'
            'PART=%s|FACES=%d|VERTICES=%d' % (
                part_key,
                len(
                    part.faces
                ),
                len(
                    part.vertices
                ),
            )
        ),
    )
    require(
        len(part.nodes) > 0 and
        len(part.elements) > 0,
        'SOURCE_ANALYSIS_ORPHAN_MESH_EMPTY',
    )

    records = section_assignment_records(
        part
    )
    require(
        len(records) == 3,
        (
            'SOURCE_ANALYSIS_SECTION_ASSIGNMENT_COUNT_'
            'NOT_3:ACTUAL=%d' %
            len(
                records
            )
        ),
    )

    for record in records:
        require(
            not record[
                'suppressed'
            ],
            (
                'SOURCE_ANALYSIS_SECTION_ASSIGNMENT_'
                'SUPPRESSED:INDEX=%d' %
                record[
                    'index'
                ]
            ),
        )
        require(
            close(
                record[
                    'offset'
                ],
                0.0,
            ),
            (
                'SOURCE_ANALYSIS_SECTION_OFFSET_NOT_ZERO:'
                'INDEX=%d|VALUE=%g' % (
                    record[
                        'index'
                    ],
                    record[
                        'offset'
                    ],
                )
            ),
        )

    signature = assignment_offset_signature(
        records
    )
    require(
        signature.get(
            'BOTTOM_SURFACE',
            0,
        ) == 2 and
        signature.get(
            'SINGLE_VALUE',
            0,
        ) == 1 and
        len(signature) == 2,
        (
            'SOURCE_ANALYSIS_OFFSET_SIGNATURE_MISMATCH:'
            'ACTUAL=%s' %
            text(
                signature
            )
        ),
    )

    pbl_candidates = [
        item
        for item in records
        if (
            SOURCE_ANALYSIS_PBL_SECTION_TOKEN in
            normalize(
                item[
                    'section_name'
                ]
            )
        )
    ]
    require(
        len(pbl_candidates) == 1,
        (
            'SOURCE_ANALYSIS_PBL_ASSIGNMENT_'
            'RESOLUTION_NOT_UNIQUE:CANDIDATES=%s' %
            text(
                pbl_candidates
            )
        ),
    )
    pbl_record = pbl_candidates[0]
    require(
        pbl_record[
            'offset_type'
        ] ==
        'SINGLE_VALUE',
        (
            'SOURCE_ANALYSIS_PBL_OFFSET_TYPE_'
            'NOT_SINGLE_VALUE:ACTUAL=%s' %
            pbl_record[
                'offset_type'
            ]
        ),
    )

    outer_records = [
        item
        for item in records
        if item is not pbl_record
    ]
    require(
        len(outer_records) == 2 and
        all(
            item[
                'offset_type'
            ] ==
            'BOTTOM_SURFACE'
            for item in outer_records
        ),
        (
            'SOURCE_ANALYSIS_OUTER_ASSIGNMENT_'
            'SIGNATURE_MISMATCH:%s' %
            text(
                outer_records
            )
        ),
    )

    print(
        'SOURCE_ANALYSIS_SHELL_CONTRACT='
        'MODEL:%s|PART_KEY:%s|'
        'ORPHAN_MESH:YES|NODES:%d|ELEMENTS:%d|'
        'OUTER_ASSIGNMENTS_BOTTOM_SURFACE:2|'
        'PBL_ASSIGNMENT_SINGLE_VALUE_ZERO:1|'
        'PBL_SECTION:%s|'
        'GEOMETRY_NORMAL_AUDIT:NOT_AVAILABLE|PASS:YES' % (
            model.name,
            part_key,
            len(
                part.nodes
            ),
            len(
                part.elements
            ),
            pbl_record[
                'section_name'
            ],
        )
    )

    return {
        'model_name': model.name,
        'part_key': part_key,
        'outer_offset_type': (
            'BOTTOM_SURFACE'
        ),
        'pbl_input_offset_type': (
            'SINGLE_VALUE'
        ),
        'pbl_input_offset_value': (
            pbl_record[
                'offset'
            ]
        ),
        'pbl_section_name': (
            pbl_record[
                'section_name'
            ]
        ),
        'node_count': len(
            part.nodes
        ),
        'element_count': len(
            part.elements
        ),
    }


def audit_source_models(
        mdb_models):

    require(
        SOURCE_NATIVE_MODEL_NAME in
        sorted_keys(
            mdb_models
        ),
        (
            'SOURCE_NATIVE_MODEL_NOT_PRESENT:%s' %
            SOURCE_NATIVE_MODEL_NAME
        ),
    )
    require(
        SOURCE_ANALYSIS_MODEL_NAME in
        sorted_keys(
            mdb_models
        ),
        (
            'SOURCE_ANALYSIS_MODEL_NOT_PRESENT:%s' %
            SOURCE_ANALYSIS_MODEL_NAME
        ),
    )

    native = audit_native_source_shell(
        mdb_models[
            SOURCE_NATIVE_MODEL_NAME
        ]
    )
    analysis = audit_analysis_source_shell(
        mdb_models[
            SOURCE_ANALYSIS_MODEL_NAME
        ]
    )

    require(
        native[
            'outer_offset_type'
        ] ==
        analysis[
            'outer_offset_type'
        ] ==
        'BOTTOM_SURFACE',
        'NATIVE_ANALYSIS_OUTER_OFFSET_NOT_CONSISTENT',
    )
    require(
        analysis[
            'pbl_input_offset_type'
        ] ==
        'SINGLE_VALUE' and
        close(
            analysis[
                'pbl_input_offset_value'
            ],
            0.0,
        ),
        'ANALYSIS_PBL_ZERO_MIDSURFACE_SIGNATURE_FAILED',
    )

    print(
        'SOURCE_MODEL_DUAL_CHANNEL_CROSSCHECK='
        'NATIVE_GEOMETRY_AUTHORITY:YES|'
        'ANALYSIS_INPUT_SIGNATURE_AUTHORITY:YES|'
        'OUTER_BOTTOM_SURFACE_CONSISTENT:YES|'
        'NATIVE_PBL_MIDDLE_SURFACE:YES|'
        'ANALYSIS_PBL_SINGLE_VALUE_ZERO_'
        'EQUIVALENT_MIDSURFACE:YES|PASS:YES'
    )

    return {
        'native': native,
        'analysis': analysis,
    }

def target_shell_face_groups(
        part,
        derived):

    width = derived[
        'plate_width'
    ]
    height = derived[
        'plate_total_thickness'
    ]

    groups = {
        'X_NEG': [],
        'X_POS': [],
        'Y_NEG': [],
        'Y_POS': [],
        'PBL': [],
    }

    for face in part.faces:
        centroid = robust_centroid3(
            face
        )

        if close(
                centroid[0],
                0.0):
            groups[
                'X_NEG'
            ].append(
                face
            )
        elif close(
                centroid[0],
                width):
            groups[
                'X_POS'
            ].append(
                face
            )
        elif close(
                centroid[1],
                0.0):
            groups[
                'Y_NEG'
            ].append(
                face
            )
        elif close(
                centroid[1],
                height):
            groups[
                'Y_POS'
            ].append(
                face
            )
        else:
            groups[
                'PBL'
            ].append(
                face
            )

    for key in groups:
        require(
            len(
                groups[
                    key
                ]
            ) > 0,
            (
                'TARGET_SHELL_FACE_GROUP_EMPTY:%s' %
                key
            ),
        )
        groups[
            key
        ] = tuple(
            groups[
                key
            ]
        )

    require(
        sum(
            len(
                value
            )
            for value in
            groups.values()
        ) ==
        len(
            part.faces
        ),
        'TARGET_SHELL_FACE_GROUP_NOT_CONSERVATIVE',
    )

    return groups


def delete_pbl_mesh_sets(
        part):

    for name in PBL_EXCLUSION_SET_NAMES:
        if name in sorted_keys(
                part.sets):
            del part.sets[
                name
            ]


def enforce_target_shell_normals_and_offsets(
        part,
        derived,
        core_shell_module):

    groups = target_shell_face_groups(
        part,
        derived,
    )
    width = derived[
        'plate_width'
    ]
    height = derived[
        'plate_total_thickness'
    ]

    outer_faces = (
        groups[
            'X_NEG'
        ] +
        groups[
            'X_POS'
        ] +
        groups[
            'Y_NEG'
        ] +
        groups[
            'Y_POS'
        ]
    )
    pbl_faces = groups[
        'PBL'
    ]

    outer_mismatch = (
        audit_face_normal_contract(
            outer_faces,
            lambda centroid:
            expected_inward_normal_for_outer_face(
                centroid,
                width,
                height,
            ),
            'TARGET_OUTER_BEFORE',
        )
    )
    pbl_mismatch = (
        audit_face_normal_contract(
            pbl_faces,
            lambda centroid: (
                1.0,
                0.0,
                0.0,
            ),
            'TARGET_PBL_BEFORE',
        )
    )

    require(
        len(outer_mismatch) == 0,
        (
            'TARGET_OUTER_NORMAL_NOT_CORRECT_AT_'
            'GEOMETRY_GENERATION:MISMATCH=%d' %
            len(
                outer_mismatch
            )
        ),
    )
    require(
        len(pbl_mismatch) == 0,
        (
            'TARGET_PBL_NORMAL_NOT_CORRECT_AT_'
            'GEOMETRY_GENERATION:MISMATCH=%d' %
            len(
                pbl_mismatch
            )
        ),
    )

    print(
        'TARGET_NORMAL_GENERATION_GATE='
        'OUTER_MISMATCH:0|PBL_MISMATCH:0|'
        'POST_GEOMETRY_FLIP_USED:NO|PASS:YES'
    )

    part.deleteMesh()
    delete_pbl_mesh_sets(
        part
    )

    groups = target_shell_face_groups(
        part,
        derived,
    )
    outer_faces = (
        groups[
            'X_NEG'
        ] +
        groups[
            'X_POS'
        ] +
        groups[
            'Y_NEG'
        ] +
        groups[
            'Y_POS'
        ]
    )
    pbl_faces = groups[
        'PBL'
    ]

    require(
        len(
            audit_face_normal_contract(
                outer_faces,
                lambda centroid:
                expected_inward_normal_for_outer_face(
                    centroid,
                    width,
                    height,
                ),
                'TARGET_OUTER_AFTER',
            )
        ) == 0,
        'TARGET_OUTER_NORMAL_CORRECTION_FAILED',
    )
    require(
        len(
            audit_face_normal_contract(
                pbl_faces,
                lambda centroid: (
                    1.0,
                    0.0,
                    0.0,
                ),
                'TARGET_PBL_AFTER',
            )
        ) == 0,
        'TARGET_PBL_NORMAL_CORRECTION_FAILED',
    )

    assignments = (
        section_assignment_by_set_name(
            part
        )
    )
    outer_assignment_count = 0
    pbl_assignment_count = 0

    for set_name, record in assignments.items():
        assignment = record[
            'assignment'
        ]

        if (
                set_name.startswith(
                    'TOP_SUBPLATE_'
                ) or
                set_name.startswith(
                    'BOTTOM_SUBPLATE_'
                ) or
                set_name in (
                    'SIDE_SHELL_X_NEG',
                    'SIDE_SHELL_X_POS',
                )):
            assignment.setValues(
                offset=0.0,
                offsetType=BOTTOM_SURFACE,
                thicknessAssignment=FROM_SECTION,
            )
            outer_assignment_count += 1
        elif set_name == TARGET_PBL_SET_NAME:
            assignment.setValues(
                offset=0.0,
                offsetType=MIDDLE_SURFACE,
                thicknessAssignment=FROM_SECTION,
            )
            pbl_assignment_count += 1

    require(
        outer_assignment_count ==
        (
            derived[
                'top_layout'
            ][
                'subplate_count'
            ] +
            derived[
                'bottom_layout'
            ][
                'subplate_count'
            ] +
            2
        ),
        (
            'TARGET_OUTER_ASSIGNMENT_COUNT_MISMATCH:'
            'ACTUAL=%d' %
            outer_assignment_count
        ),
    )
    require(
        pbl_assignment_count == 1,
        'TARGET_PBL_ASSIGNMENT_COUNT_NOT_ONE',
    )

    # Rebuild inward shell interface surfaces after normal correction.
    create_face_surface(
        part,
        'SHELL_INTERFACE_X_NEG',
        groups[
            'X_NEG'
        ],
        'SIDE1',
    )
    create_face_surface(
        part,
        'SHELL_INTERFACE_X_POS',
        groups[
            'X_POS'
        ],
        'SIDE1',
    )
    create_face_surface(
        part,
        'SHELL_INTERFACE_Y_NEG',
        groups[
            'Y_NEG'
        ],
        'SIDE1',
    )
    create_face_surface(
        part,
        'SHELL_INTERFACE_Y_POS',
        groups[
            'Y_POS'
        ],
        'SIDE1',
    )
    create_face_surface(
        part,
        'SHELL_ALL_FACES',
        tuple(
            part.faces
        ),
        'SIDE1',
    )

    part.generateMesh()

    require(
        len(part.nodes) > 0 and
        len(part.elements) > 0,
        'TARGET_SHELL_REMESH_EMPTY',
    )

    exclusion = (
        core_shell_module.
        create_pbl_constraint_exclusion_sets(
            part,
            derived,
        )
    )
    require(
        exclusion[
            'forbidden_intersection'
        ] == 0,
        'TARGET_SHELL_REBUILT_EMBEDDED_INTERSECTION_NOT_ZERO',
    )

    print(
        'TARGET_SHELL_CORRECTION='
        'OUTER_GENERATION_MISMATCH:%d|'
        'PBL_GENERATION_MISMATCH:%d|'
        'OUTER_ASSIGNMENTS_BOTTOM_SURFACE:%d|'
        'PBL_ASSIGNMENTS_MIDDLE_SURFACE:%d|'
        'REMESH_NODES:%d|REMESH_ELEMENTS:%d|'
        'EMBEDDED:%d|EXCLUDED:%d|PASS:YES' % (
            len(
                outer_mismatch
            ),
            len(
                pbl_mismatch
            ),
            outer_assignment_count,
            pbl_assignment_count,
            len(
                part.nodes
            ),
            len(
                part.elements
            ),
            exclusion[
                'embedded_elements'
            ],
            exclusion[
                'excluded_elements'
            ],
        )
    )

    return {
        'groups': groups,
        'exclusion': exclusion,
        'outer_generation_mismatch': len(
            outer_mismatch
        ),
        'pbl_generation_mismatch': len(
            pbl_mismatch
        ),
    }


def shell_section_thickness_by_set(
        model,
        part):

    assignments = (
        section_assignment_by_set_name(
            part
        )
    )
    result = {}

    for set_name, record in assignments.items():
        section_name = record[
            'section_name'
        ]
        require(
            section_name in
            sorted_keys(
                model.sections
            ),
            (
                'TARGET_SECTION_NOT_PRESENT:%s' %
                section_name
            ),
        )
        section = model.sections[
            section_name
        ]
        require(
            hasattr(
                section,
                'thickness'
            ),
            (
                'TARGET_SECTION_THICKNESS_NOT_AVAILABLE:%s' %
                section_name
            ),
        )
        result[
            set_name
        ] = float(
            section.thickness
        )

    return result


def numerical_shell_core_gap_audit(
        model,
        part,
        derived):

    thickness = (
        shell_section_thickness_by_set(
            model,
            part,
        )
    )

    expected = {
        'SIDE_SHELL_X_NEG': (
            derived[
                'core_x_min'
            ] -
            derived[
                'plate_x_min'
            ]
        ),
        'SIDE_SHELL_X_POS': (
            derived[
                'plate_x_max'
            ] -
            derived[
                'core_x_max'
            ]
        ),
    }

    side_neg_t = thickness[
        'SIDE_SHELL_X_NEG'
    ]
    side_pos_t = thickness[
        'SIDE_SHELL_X_POS'
    ]

    require(
        close(
            side_neg_t,
            expected[
                'SIDE_SHELL_X_NEG'
            ]
        ),
        'X_NEG_SHELL_THICKNESS_CORE_OFFSET_MISMATCH',
    )
    require(
        close(
            side_pos_t,
            expected[
                'SIDE_SHELL_X_POS'
            ]
        ),
        'X_POS_SHELL_THICKNESS_CORE_OFFSET_MISMATCH',
    )

    top_names = [
        name
        for name in thickness
        if name.startswith(
            'TOP_SUBPLATE_'
        )
    ]
    bottom_names = [
        name
        for name in thickness
        if name.startswith(
            'BOTTOM_SUBPLATE_'
        )
    ]
    top_names.sort()
    bottom_names.sort()

    require(
        len(top_names) ==
        derived[
            'top_layout'
        ][
            'subplate_count'
        ],
        'TOP_SUBPLATE_THICKNESS_AUDIT_COUNT_MISMATCH',
    )
    require(
        len(bottom_names) ==
        derived[
            'bottom_layout'
        ][
            'subplate_count'
        ],
        'BOTTOM_SUBPLATE_THICKNESS_AUDIT_COUNT_MISMATCH',
    )

    top_values = tuple(
        thickness[
            name
        ]
        for name in top_names
    )
    bottom_values = tuple(
        thickness[
            name
        ]
        for name in bottom_names
    )

    core_local_x_min = (
        derived[
            'core_x_min'
        ] -
        derived[
            'plate_x_min'
        ]
    )
    core_local_x_max = (
        derived[
            'core_x_max'
        ] -
        derived[
            'plate_x_min'
        ]
    )
    core_local_y_min = (
        derived[
            'core_y_min'
        ] +
        derived[
            'plate_total_thickness'
        ] /
        2.0
    )
    core_local_y_max = (
        derived[
            'core_y_max'
        ] +
        derived[
            'plate_total_thickness'
        ] /
        2.0
    )

    gap_x_neg = abs(
        side_neg_t -
        core_local_x_min
    )
    gap_x_pos = abs(
        (
            derived[
                'plate_width'
            ] -
            side_pos_t
        ) -
        core_local_x_max
    )

    top_gaps = tuple(
        abs(
            (
                derived[
                    'plate_total_thickness'
                ] -
                value
            ) -
            core_local_y_max
        )
        for value in top_values
    )
    bottom_gaps = tuple(
        abs(
            value -
            core_local_y_min
        )
        for value in bottom_values
    )

    all_gaps = (
        (
            gap_x_neg,
            gap_x_pos,
        ) +
        top_gaps +
        bottom_gaps
    )
    max_gap = max(
        all_gaps
    )

    require(
        max_gap <=
        PHYSICAL_GAP_TOL,
        (
            'SHELL_PHYSICAL_INNER_SURFACE_CORE_GAP_NOT_ZERO:'
            'MAX=%g|ALL=%s' % (
                max_gap,
                text(
                    all_gaps
                ),
            )
        ),
    )

    print(
        'SHELL_UHPC_PHYSICAL_GAP_AUDIT='
        'X_NEG:%g|X_POS:%g|'
        'TOP_MAX:%g|BOTTOM_MAX:%g|'
        'GLOBAL_MAX:%g|TOL:%g|PASS:YES' % (
            gap_x_neg,
            gap_x_pos,
            max(
                top_gaps
            ),
            max(
                bottom_gaps
            ),
            max_gap,
            PHYSICAL_GAP_TOL,
        )
    )

    return {
        'max_gap': max_gap,
        'top_thicknesses': top_values,
        'bottom_thicknesses': bottom_values,
        'side_neg_thickness': side_neg_t,
        'side_pos_thickness': side_pos_t,
    }


def pbl_root_eccentricity_audit(
        model,
        part,
        derived,
        gap_result):

    assignments = (
        section_assignment_by_set_name(
            part
        )
    )
    pbl = assignments[
        TARGET_PBL_SET_NAME
    ]
    require(
        normalize(
            pbl[
                'offset_type'
            ]
        ) ==
        'MIDDLE_SURFACE',
        'TARGET_PBL_OFFSET_NOT_MIDDLE_SURFACE',
    )

    pbl_section = model.sections[
        pbl[
            'section_name'
        ]
    ]
    pbl_thickness = float(
        pbl_section.thickness
    )
    half_pbl = (
        pbl_thickness /
        2.0
    )

    top_shell_reference = max(
        gap_result[
            'top_thicknesses'
        ]
    )
    bottom_shell_reference = max(
        gap_result[
            'bottom_thicknesses'
        ]
    )

    bottom_penetration = (
        derived[
            'pbl_web_height'
        ] -
        bottom_shell_reference
    )
    top_penetration = (
        derived[
            'pbl_web_height'
        ] -
        top_shell_reference
    )

    require(
        bottom_penetration > 0.0,
        'BOTTOM_PBL_CORE_PENETRATION_NOT_POSITIVE',
    )
    require(
        top_penetration > 0.0,
        'TOP_PBL_CORE_PENETRATION_NOT_POSITIVE',
    )

    bottom_tip_to_opposite_core = (
        derived[
            'core_thickness'
        ] -
        bottom_penetration
    )
    top_tip_to_opposite_core = (
        derived[
            'core_thickness'
        ] -
        top_penetration
    )

    require(
        bottom_tip_to_opposite_core >
        0.0,
        'BOTTOM_PBL_EXCEEDS_CORE_OPPOSITE_FACE',
    )
    require(
        top_tip_to_opposite_core >
        0.0,
        'TOP_PBL_EXCEEDS_CORE_OPPOSITE_FACE',
    )

    print(
        'PBL_ROOT_ECCENTRICITY_AUDIT='
        'OFFSET_TYPE:MIDDLE_SURFACE|'
        'REFERENCE_TO_MIDPLANE_SHIFT:0|'
        'PBL_THICKNESS:%g|PBL_HALF_THICKNESS:%g|'
        'BOTTOM_ROOT_SHELL_OVERLAP:%g|'
        'TOP_ROOT_SHELL_OVERLAP:%g|'
        'BOTTOM_EFFECTIVE_CORE_PENETRATION:%g|'
        'TOP_EFFECTIVE_CORE_PENETRATION:%g|'
        'BOTTOM_TIP_TO_OPPOSITE_CORE:%g|'
        'TOP_TIP_TO_OPPOSITE_CORE:%g|PASS:YES' % (
            pbl_thickness,
            half_pbl,
            bottom_shell_reference,
            top_shell_reference,
            bottom_penetration,
            top_penetration,
            bottom_tip_to_opposite_core,
            top_tip_to_opposite_core,
        )
    )

    return {
        'pbl_thickness': pbl_thickness,
        'half_pbl_thickness': half_pbl,
        'bottom_penetration': (
            bottom_penetration
        ),
        'top_penetration': (
            top_penetration
        ),
    }


def rebuild_core_for_gs_bands(
        part,
        derived):

    inner_half = (
        derived[
            'plate_total_thickness'
        ] *
        0.125
    )

    part.deleteMesh()

    for offset in (
            -inner_half,
            inner_half):
        feature = (
            part.DatumPlaneByPrincipalPlane(
                principalPlane=XZPLANE,
                offset=offset,
            )
        )
        part.PartitionCellByDatumPlane(
            datumPlane=part.datums[
                feature.id
            ],
            cells=part.cells[:],
        )

    require(
        len(part.cells) == 3,
        (
            'CORE_GS_BAND_PARTITION_CELL_COUNT_'
            'MISMATCH:EXPECTED=3:ACTUAL=%d' %
            len(part.cells)
        ),
    )

    x_neg = classify_faces(
        part,
        lambda c: close(
            c[0],
            derived[
                'core_x_min'
            ],
        ),
        'CORE_X_NEG',
    )
    x_pos = classify_faces(
        part,
        lambda c: close(
            c[0],
            derived[
                'core_x_max'
            ],
        ),
        'CORE_X_POS',
    )
    y_neg = classify_faces(
        part,
        lambda c: close(
            c[1],
            derived[
                'core_y_min'
            ],
        ),
        'CORE_Y_NEG',
    )
    y_pos = classify_faces(
        part,
        lambda c: close(
            c[1],
            derived[
                'core_y_max'
            ],
        ),
        'CORE_Y_POS',
    )

    load_neg = classify_faces(
        part,
        lambda c: (
            close(
                c[2],
                derived[
                    'load_end_z'
                ],
            ) and
            c[1] <
            -inner_half +
            GEOMETRY_TOL
        ),
        'CORE_LOAD_NEG',
    )
    load_center = classify_faces(
        part,
        lambda c: (
            close(
                c[2],
                derived[
                    'load_end_z'
                ],
            ) and
            c[1] >
            -inner_half -
            GEOMETRY_TOL and
            c[1] <
            inner_half +
            GEOMETRY_TOL
        ),
        'CORE_LOAD_CENTER',
    )
    load_pos = classify_faces(
        part,
        lambda c: (
            close(
                c[2],
                derived[
                    'load_end_z'
                ],
            ) and
            c[1] >
            inner_half -
            GEOMETRY_TOL
        ),
        'CORE_LOAD_POS',
    )

    fix_neg = classify_faces(
        part,
        lambda c: (
            close(
                c[2],
                derived[
                    'fix_end_z'
                ],
            ) and
            c[1] <
            -inner_half +
            GEOMETRY_TOL
        ),
        'CORE_FIX_NEG',
    )
    fix_center = classify_faces(
        part,
        lambda c: (
            close(
                c[2],
                derived[
                    'fix_end_z'
                ],
            ) and
            c[1] >
            -inner_half -
            GEOMETRY_TOL and
            c[1] <
            inner_half +
            GEOMETRY_TOL
        ),
        'CORE_FIX_CENTER',
    )
    fix_pos = classify_faces(
        part,
        lambda c: (
            close(
                c[2],
                derived[
                    'fix_end_z'
                ],
            ) and
            c[1] >
            inner_half -
            GEOMETRY_TOL
        ),
        'CORE_FIX_POS',
    )

    create_face_surface(
        part,
        'UHPC_INTERFACE_X_NEG',
        x_neg,
        'SIDE1',
    )
    create_face_surface(
        part,
        'UHPC_INTERFACE_X_POS',
        x_pos,
        'SIDE1',
    )
    create_face_surface(
        part,
        'UHPC_INTERFACE_Y_NEG',
        y_neg,
        'SIDE1',
    )
    create_face_surface(
        part,
        'UHPC_INTERFACE_Y_POS',
        y_pos,
        'SIDE1',
    )
    create_face_surface(
        part,
        'UHPC_END_LOAD_NEGY',
        load_neg,
        'SIDE1',
    )
    create_face_surface(
        part,
        'UHPC_END_LOAD_CENTER',
        load_center,
        'SIDE1',
    )
    create_face_surface(
        part,
        'UHPC_END_LOAD_POSY',
        load_pos,
        'SIDE1',
    )
    create_face_surface(
        part,
        'UHPC_END_FIX_NEGY',
        fix_neg,
        'SIDE1',
    )
    create_face_surface(
        part,
        'UHPC_END_FIX_CENTER',
        fix_center,
        'SIDE1',
    )
    create_face_surface(
        part,
        'UHPC_END_FIX_POSY',
        fix_pos,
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
        'CORE_GS_BAND_REMESH_EMPTY',
    )
    require(
        len(
            part.sets[
                'C'
            ].cells
        ) == 3,
        (
            'CORE_HOST_SET_DID_NOT_PROPAGATE_TO_3_CELLS:'
            'ACTUAL=%d' %
            len(
                part.sets[
                    'C'
                ].cells
            )
        ),
    )

    print(
        'CORE_GS_BAND_REBUILD='
        'INNER_HALF_BAND:%g|CELLS:%d|'
        'LOAD_NEG_FACES:%d|LOAD_CENTER_FACES:%d|'
        'LOAD_POS_FACES:%d|FIX_NEG_FACES:%d|'
        'FIX_CENTER_FACES:%d|FIX_POS_FACES:%d|'
        'NODES:%d|ELEMENTS:%d|PASS:YES' % (
            inner_half,
            len(
                part.cells
            ),
            len(
                load_neg
            ),
            len(
                load_center
            ),
            len(
                load_pos
            ),
            len(
                fix_neg
            ),
            len(
                fix_center
            ),
            len(
                fix_pos
            ),
            len(
                part.nodes
            ),
            len(
                part.elements
            ),
        )
    )

    return {
        'inner_half_band': inner_half,
        'nodes': len(
            part.nodes
        ),
        'elements': len(
            part.elements
        ),
    }


def create_reference_points_and_sets(
        model,
        derived,
        support_records):

    assembly = model.rootAssembly
    rp_offset = (
        derived[
            'plate_total_thickness'
        ] *
        GS_RP_OFFSET_RATIO_TO_TOTAL_DEPTH
    )

    load_feature = assembly.ReferencePoint(
        point=(
            0.0,
            0.0,
            -rp_offset,
        )
    )
    fix_feature = assembly.ReferencePoint(
        point=(
            0.0,
            0.0,
            derived[
                'plate_length'
            ] +
            rp_offset,
        )
    )
    assembly.Set(
        name='RP_LOAD_GS',
        referencePoints=(
            assembly.referencePoints[
                load_feature.id
            ],
        ),
    )
    assembly.Set(
        name='RP_FIX_GS',
        referencePoints=(
            assembly.referencePoints[
                fix_feature.id
            ],
        ),
    )

    pin_supports = []

    for record in support_records:
        pin_name = record[
            'pin_name'
        ]
        token = pin_name.replace(
            'PART-27-',
            ''
        ).replace(
            '-',
            '_'
        )
        pin_x = record[
            'pin_x'
        ]
        z_center = record[
            'pin_z'
        ]

        ends = (
            (
                'ZNEG',
                z_center -
                PIN_HALF_LENGTH,
                'PIN_SUPPORT_END_LOCAL_Y_POS',
            ),
            (
                'ZPOS',
                z_center +
                PIN_HALF_LENGTH,
                'PIN_SUPPORT_END_LOCAL_Y_NEG',
            ),
        )

        for (
                end_label,
                z_value,
                surface_name
        ) in ends:
            feature = assembly.ReferencePoint(
                point=(
                    pin_x,
                    0.0,
                    z_value,
                )
            )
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
                    assembly.referencePoints[
                        feature.id
                    ],
                ),
            )

            pin_supports.append(
                {
                    'pin_name': pin_name,
                    'token': token,
                    'end_label': end_label,
                    'surface_name': (
                        surface_name
                    ),
                    'rp_set_name': (
                        rp_set_name
                    ),
                    'coupling_name': (
                        coupling_name
                    ),
                }
            )

    require(
        len(pin_supports) == 24,
        'PIN_SUPPORT_RECORD_COUNT_NOT_24',
    )
    require(
        len(
            assembly.referencePoints
        ) == 26,
        (
            'REFERENCE_POINT_COUNT_NOT_26:ACTUAL=%d' %
            len(
                assembly.referencePoints
            )
        ),
    )
    require(
        len(
            assembly.sets
        ) == 26,
        (
            'ASSEMBLY_RP_SET_COUNT_NOT_26:ACTUAL=%d' %
            len(
                assembly.sets
            )
        ),
    )

    print(
        'REFERENCE_POINT_RESULT='
        'GS_RP:2|PIN_END_RP:24|TOTAL:26|'
        'RP_OFFSET:%g|PASS:YES' %
        rp_offset
    )

    return tuple(
        pin_supports
    )


def create_step_and_properties(
        model):

    model.ExplicitDynamicsStep(
        name='Step-1',
        previous='Initial',
        timePeriod=STEP_TIME_PERIOD,
        improvedDtMethod=ON,
    )
    model.SmoothStepAmplitude(
        name='AMP_LOAD_U3',
        timeSpan=STEP,
        data=(
            (
                0.0,
                0.0,
            ),
            (
                STEP_TIME_PERIOD,
                1.0,
            ),
        ),
    )

    shell_property = model.ContactProperty(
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
        table=(
            (
                SHELL_UHPC_FRICTION_COEFFICIENT,
            ),
        ),
        shearStressLimit=None,
        maximumElasticSlip=FRACTION,
        fraction=0.005,
        elasticSlipStiffness=None,
    )

    pin_property = model.ContactProperty(
        'UCFT_PIN_HOLE_FRICTIONLESS_PROPERTY'
    )
    pin_property.NormalBehavior(
        pressureOverclosure=HARD,
        allowSeparation=ON,
        constraintEnforcementMethod=DEFAULT,
    )

    print(
        'STEP_AND_PROPERTY_RESULT='
        'STEP:EXPLICIT_5S|AMPLITUDE:SMOOTH|'
        'SHELL_UHPC_FRICTION:%g|'
        'PIN_HOLE:FRICTIONLESS|PASS:YES' %
        SHELL_UHPC_FRICTION_COEFFICIENT
    )


def create_contacts(
        model,
        connector_names,
        pin_names):

    assembly = model.rootAssembly
    shell = assembly.instances[
        'C-S-SHELL-1'
    ]
    core = assembly.instances[
        'C-C-1'
    ]

    shell_mapping = (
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

    for (
            name,
            shell_surface,
            core_surface
    ) in shell_mapping:
        model.SurfaceToSurfaceContactExp(
            name=name,
            createStepName='Step-1',
            master=shell.surfaces[
                shell_surface
            ],
            slave=core.surfaces[
                core_surface
            ],
            sliding=FINITE,
            interactionProperty=(
                'UCFT_SHELL_UHPC_CONTACT_PROPERTY'
            ),
            mechanicalConstraint=PENALTY,
        )

    require(
        len(connector_names) == 12 and
        len(pin_names) == 12,
        'PIN_CONNECTOR_CONTACT_INSTANCE_COUNT_NOT_12',
    )

    index = 0

    while index < 12:
        model.SurfaceToSurfaceContactExp(
            name=(
                'CONTACT_PIN_HOLE_%02d' %
                (
                    index +
                    1
                )
            ),
            createStepName='Step-1',
            master=assembly.instances[
                pin_names[
                    index
                ]
            ].surfaces[
                'PIN_CYLINDRICAL_CONTACT'
            ],
            slave=assembly.instances[
                connector_names[
                    index
                ]
            ].surfaces[
                'CONNECTOR_HOLE_WALL'
            ],
            sliding=FINITE,
            interactionProperty=(
                'UCFT_PIN_HOLE_FRICTIONLESS_PROPERTY'
            ),
            mechanicalConstraint=PENALTY,
        )
        index += 1

    require(
        len(model.interactions) == 16,
        (
            'INTERACTION_COUNT_NOT_16:ACTUAL=%d' %
            len(
                model.interactions
            )
        ),
    )

    print(
        'CONTACT_RESULT='
        'SHELL_UHPC:4|PIN_HOLE:12|'
        'MECHANICAL_CONSTRAINT:PENALTY_ALL_16|'
        'TOTAL:16|PASS:YES'
    )


def create_connector_shell_ties(
        model,
        connector_names):

    assembly = model.rootAssembly
    shell_master = assembly.instances[
        'C-S-SHELL-1'
    ].surfaces[
        'SHELL_ALL_FACES'
    ]
    connector_surfaces = (
        'CONNECTOR_TIE_BACK',
        'CONNECTOR_TIE_LOWER',
        'CONNECTOR_TIE_UPPER',
    )

    tie_count = 0

    for connector_index, connector_name in enumerate(
            connector_names):
        connector = assembly.instances[
            connector_name
        ]

        for surface_index, surface_name in enumerate(
                connector_surfaces):
            model.Tie(
                name=(
                    'TIE_CONNECTOR_SHELL_%02d_%d' % (
                        connector_index +
                        1,
                        surface_index +
                        1,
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

    require(
        tie_count == 36,
        'CONNECTOR_SHELL_TIE_COUNT_NOT_36',
    )

    print(
        'CONNECTOR_SHELL_TIE_RESULT='
        'CONNECTORS:12|TIES_PER_CONNECTOR:3|'
        'TOTAL:36|PASS:YES'
    )


def create_gs_ties(
        model):

    assembly = model.rootAssembly
    core = assembly.instances[
        'C-C-1'
    ]
    shell = assembly.instances[
        'C-S-SHELL-1'
    ]
    gs_load = assembly.instances[
        'GS_LOAD-1'
    ]
    gs_fix = assembly.instances[
        'GS_FIX-1'
    ]

    tie_records = (
        (
            'TIE_LOAD_GS_NEGY_TO_UHPC_END',
            gs_load.surfaces[
                'GS_TIE_NEGY'
            ],
            core.surfaces[
                'UHPC_END_LOAD_NEGY'
            ],
        ),
        (
            'TIE_LOAD_GS_POSY_TO_UHPC_END',
            gs_load.surfaces[
                'GS_TIE_POSY'
            ],
            core.surfaces[
                'UHPC_END_LOAD_POSY'
            ],
        ),
        (
            'TIE_FIX_GS_NEGY_TO_UHPC_END',
            gs_fix.surfaces[
                'GS_TIE_NEGY'
            ],
            core.surfaces[
                'UHPC_END_FIX_NEGY'
            ],
        ),
        (
            'TIE_FIX_GS_POSY_TO_UHPC_END',
            gs_fix.surfaces[
                'GS_TIE_POSY'
            ],
            core.surfaces[
                'UHPC_END_FIX_POSY'
            ],
        ),
    )

    for (
            name,
            master,
            slave
    ) in tie_records:
        model.Tie(
            name=name,
            master=master,
            slave=slave,
            positionToleranceMethod=COMPUTED,
            adjust=OFF,
            tieRotations=ON,
            thickness=ON,
        )

    model.Tie(
        name='TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
        master=gs_load.surfaces[
            'GS_COMPLETE_FACE'
        ],
        slave=shell.surfaces[
            'SHELL_END_LOAD'
        ],
        positionToleranceMethod=COMPUTED,
        adjust=OFF,
        tieRotations=ON,
        thickness=OFF,
    )
    model.Tie(
        name='TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
        master=gs_fix.surfaces[
            'GS_COMPLETE_FACE'
        ],
        slave=shell.surfaces[
            'SHELL_END_FIX'
        ],
        positionToleranceMethod=COMPUTED,
        adjust=OFF,
        tieRotations=ON,
        thickness=OFF,
    )

    print(
        'GS_TIE_RESULT='
        'GS_UHPC_OUTER_BANDS:4|GS_STEEL_END:2|'
        'UHPC_CENTER_BAND_EXCLUDED_FROM_GS_TIE:YES|'
        'TOTAL:6|PASS:YES'
    )


def create_couplings_and_bcs(
        model,
        pin_supports):

    assembly = model.rootAssembly

    model.Coupling(
        name='COUP_RP_LOAD_TO_GS_MIDLINE',
        controlPoint=assembly.sets[
            'RP_LOAD_GS'
        ],
        surface=assembly.instances[
            'GS_LOAD-1'
        ].surfaces[
            'GS_MIDLINE'
        ],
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
    model.Coupling(
        name='COUP_RP_FIX_TO_GS_MIDLINE',
        controlPoint=assembly.sets[
            'RP_FIX_GS'
        ],
        surface=assembly.instances[
            'GS_FIX-1'
        ].surfaces[
            'GS_MIDLINE'
        ],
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

    for support in pin_supports:
        model.Coupling(
            name=support[
                'coupling_name'
            ],
            controlPoint=assembly.sets[
                support[
                    'rp_set_name'
                ]
            ],
            surface=assembly.instances[
                support[
                    'pin_name'
                ]
            ].surfaces[
                support[
                    'surface_name'
                ]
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

    model.DisplacementBC(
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
    model.DisplacementBC(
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
    model.DisplacementBC(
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

    for support in pin_supports:
        model.DisplacementBC(
            name=(
                'BC_PIN_%s_%s_FIXED' % (
                    support[
                        'token'
                    ],
                    support[
                        'end_label'
                    ],
                )
            ),
            createStepName='Initial',
            region=assembly.sets[
                support[
                    'rp_set_name'
                ]
            ],
            u1=SET,
            u2=SET,
            u3=SET,
            ur1=SET,
            ur2=SET,
            ur3=SET,
        )

    require(
        len(model.boundaryConditions) == 27,
        (
            'BOUNDARY_CONDITION_COUNT_NOT_27:ACTUAL=%d' %
            len(
                model.boundaryConditions
            )
        ),
    )

    pin_coupling_count = 0

    for name in sorted_keys(
            model.constraints):
        if name.startswith(
                'COUP_PIN_'):
            pin_coupling_count += 1

    require(
        pin_coupling_count == 24,
        (
            'PIN_COUPLING_COUNT_NOT_24:ACTUAL=%d' %
            pin_coupling_count
        ),
    )

    print(
        'COUPLING_BC_RESULT='
        'GS_COUPLINGS:2|PIN_COUPLINGS:24|'
        'PIN_FIXED_BC:24|GS_BC:3|'
        'TOTAL_BC:27|PASS:YES'
    )


def final_repository_audit(
        model):

    require(
        len(model.interactions) == 16,
        'FINAL_INTERACTION_COUNT_NOT_16',
    )
    require(
        len(model.interactionProperties) == 2,
        'FINAL_INTERACTION_PROPERTY_COUNT_NOT_2',
    )
    require(
        len(model.constraints) == 69,
        (
            'FINAL_CONSTRAINT_COUNT_NOT_69:ACTUAL=%d' %
            len(
                model.constraints
            )
        ),
    )
    require(
        len(model.boundaryConditions) == 27,
        'FINAL_BC_COUNT_NOT_27',
    )
    require(
        len(model.steps) == 2,
        'FINAL_STEP_COUNT_NOT_2',
    )
    require(
        len(model.loads) == 0,
        'FINAL_LOAD_REPOSITORY_NOT_ZERO',
    )
    require(
        len(
            model.rootAssembly.referencePoints
        ) == 26,
        'FINAL_REFERENCE_POINT_COUNT_NOT_26',
    )
    require(
        len(
            model.rootAssembly.sets
        ) == 26,
        'FINAL_ASSEMBLY_SET_COUNT_NOT_26',
    )

    print(
        'FINAL_REPOSITORY_AUDIT='
        'PARTS:%d|INSTANCES:%d|'
        'INTERACTIONS:16|PROPERTIES:2|'
        'CONSTRAINTS:69|RPS:26|ASSEMBLY_SETS:26|'
        'BCS:27|STEPS:2|LOADS:0|PASS:YES' % (
            len(
                model.parts
            ),
            len(
                model.rootAssembly.instances
            ),
        )
    )

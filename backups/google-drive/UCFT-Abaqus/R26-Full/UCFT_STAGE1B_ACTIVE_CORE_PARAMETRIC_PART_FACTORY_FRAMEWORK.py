# -*- coding: ascii -*-
from __future__ import print_function

"""
UCFT_STAGE1B_ACTIVE_CORE_PARAMETRIC_PART_FACTORY_FRAMEWORK.py

Controlled Stage-1B factory framework generated after Revision-4 PASS.

This file is a framework declaration and contract validator. It is NOT the
native-geometry build implementation and must not create, delete, save, import,
write, submit, or synchronize an Abaqus model.

Locked Revision-4 decision:
    PARAMETRIC_FACTORY_SCRIPT_GENERATION_AUTHORIZED=YES
    PARAMETRIC_FACTORY_SCRIPT_RUN_AUTHORIZED=NO
    STAGE1B_BUILD_AUTHORIZED_NOW=False

The framework deliberately refuses to approximate the six active Parts from
bounding boxes. Exact sketches, feature order, partition targets, region
membership, mesh controls, and branch-specific c-s-shell topology must be
implemented before native model creation is authorized.
"""

import hashlib
import os
import re
import sys


SCRIPT_NAME = (
    'UCFT_STAGE1B_ACTIVE_CORE_'
    'PARAMETRIC_PART_FACTORY_FRAMEWORK.py'
)
SCRIPT_REVISION = 1
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1B_FACTORY_FRAMEWORK_R1_'
    'REV4_PASS_LOCKED_ACTIVE_CORE_ONLY'
)

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

PARAMETRIC_FACTORY_SCRIPT_GENERATION_AUTHORIZED = True
PARAMETRIC_FACTORY_SCRIPT_RUN_AUTHORIZED = False
STAGE1B_BUILD_AUTHORIZED_NOW = False

ACTIVE_CORE_PART_NAMES = (
    'DB',
    'DB-Jiao',
    'Part-25',
    'Part-27',
    'c-c',
    'c-s-shell',
)

REVIEW_INACTIVE_OR_BRANCH_SPECIFIC_PART_NAMES = (
    'GZ',
    'Part-16',
    'Part-21',
    'Part-23',
    'Part-24',
    'Part-26',
    'Part-3',
    'Part-4',
    'Part-5',
    'c-s-shell-Copy',
    'c-s-shell-Copy2',
)

SAFE_DELETE_CANDIDATE_BOTH_BRANCHES_NAMES = (
    'GZ1',
    'GZ2',
    'PBL',
    'Part-22',
    'Part-28',
)

CROSS_BRANCH_TOPOLOGY_DRIFT_PART_NAMES = (
    'c-s-shell',
    'c-s-shell-Copy',
)

FACTORY_FAMILY_REGISTRY = {
    'SOLID_PARTITIONED_CORE_FACTORY': (
        'DB',
        'DB-Jiao',
        'Part-25',
        'Part-27',
        'c-c',
    ),
    'SHELL_PARTITIONED_OR_MULTIFACE_PLATE_FACTORY': (
        'c-s-shell',
    ),
}

BRANCH_SPECS = {'T120': {'source_model': 'Buckle-Test-T120-0707', 'canonical_input': 'C:\\03SCI\\abaqus-UCFT test\\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp', 'canonical_size': 2520741, 'canonical_sha256': '38a6c82fce9fce7d85134bafe9595bb4164527eddba452990fd7207de850c173', 'target_model': 'UCFT_T120_NATIVE_REBUILD_STAGE1', 'instance_contract_source': 'LOCKED_REV2_RUNTIME_LOG', 'source_instance_count': 88, 'active_instance_count': 30, 'suppressed_history_instance_count': 58, 'api_transform_diagnostic_non_equivalent_count': 12, 'max_api_diagnostic_node_error': 1.2792560056619498e-06, 'max_canonical_node_error': 9.299830644712417e-07}, 'T360': {'source_model': 'Buckle-Test-T120-360-0707', 'canonical_input': 'C:\\03SCI\\abaqus-UCFT test\\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp', 'canonical_size': 2114793, 'canonical_sha256': 'bf5c21d85c52ee5c67d926ea9b144f7263c34191b03aa8daf064258e8014f8d1', 'target_model': 'UCFT_T360_NATIVE_REBUILD_STAGE1', 'instance_contract_source': 'REV4_RUNTIME_LOG', 'source_instance_count': 88, 'active_instance_count': 30, 'suppressed_history_instance_count': 58, 'api_transform_diagnostic_non_equivalent_count': 12, 'max_api_diagnostic_node_error': 1.2792560056619498e-06, 'max_canonical_node_error': 9.299830644712417e-07}}

PART_SPECS = {'T120': {'DB': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SOLID_PARTITIONED_CORE_FACTORY', 'geometric_space': 'THREE_D_SOLID_GEOMETRY', 'analysis_representation': 'SOLID_ELEMENT_REPRESENTATION', 'cell_count': 16, 'face_count': 68, 'edge_count': 96, 'vertex_count': 45, 'node_count': 3105, 'element_count': 2176, 'part_set_count': 0, 'part_surface_count': 0, 'section_assignment_count': 1, 'feature_count': 16, 'suppressed_feature_count': 9, 'bbox_low': (2513.94921875, 1749.9385986328125, 0.0), 'bbox_high': (4203.94921875, 1849.9385986328125, 40.0), 'bbox_spans': (1690.0, 100.0, 40.0), 'element_type_counts': (('C3D8R', 2176),), 'section_assignments': ((0, 'Q355', False),), 'active_instance_names': ('DB-1', 'DB-2')}, 'DB-Jiao': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SOLID_PARTITIONED_CORE_FACTORY', 'geometric_space': 'THREE_D_SOLID_GEOMETRY', 'analysis_representation': 'SOLID_ELEMENT_REPRESENTATION', 'cell_count': 12, 'face_count': 48, 'edge_count': 69, 'vertex_count': 34, 'node_count': 1085, 'element_count': 748, 'part_set_count': 0, 'part_surface_count': 0, 'section_assignment_count': 1, 'feature_count': 6, 'suppressed_feature_count': 0, 'bbox_low': (-47.5, 31.25, 0.0), 'bbox_high': (12.5, 101.25, 1690.0), 'bbox_spans': (60.0, 70.0, 1690.0), 'element_type_counts': (('C3D8R', 748),), 'section_assignments': ((0, 'Q355', False),), 'active_instance_names': ('DB-Jiao-1', 'DB-Jiao-2')}, 'Part-25': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SOLID_PARTITIONED_CORE_FACTORY', 'geometric_space': 'THREE_D_SOLID_GEOMETRY', 'analysis_representation': 'SOLID_ELEMENT_REPRESENTATION', 'cell_count': 16, 'face_count': 79, 'edge_count': 125, 'vertex_count': 62, 'node_count': 828, 'element_count': 448, 'part_set_count': 0, 'part_surface_count': 0, 'section_assignment_count': 1, 'feature_count': 8, 'suppressed_feature_count': 0, 'bbox_low': (-175.0, -80.0, -5.730265979601856e-14), 'bbox_high': (155.0, 80.0, 20.0), 'bbox_spans': (330.0, 160.0, 20.000000000000057), 'element_type_counts': (('C3D8R', 448),), 'section_assignments': ((0, 'Q355', False),), 'active_instance_names': ('Part-25-1', 'Part-25-1-lin-2-1', 'Part-25-1-lin-2-1-1', 'Part-25-1-lin-3-1', 'Part-25-1-lin-3-1-1', 'Part-25-1-lin-3-1-lin-2-1', 'Part-25-2', 'Part-25-2-lin-2-1', 'Part-25-2-lin-2-1-1', 'Part-25-2-lin-3-1', 'Part-25-2-lin-3-1-1', 'Part-25-2-lin-3-1-lin-2-1')}, 'Part-27': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SOLID_PARTITIONED_CORE_FACTORY', 'geometric_space': 'THREE_D_SOLID_GEOMETRY', 'analysis_representation': 'SOLID_ELEMENT_REPRESENTATION', 'cell_count': 8, 'face_count': 28, 'edge_count': 34, 'vertex_count': 15, 'node_count': 513, 'element_count': 360, 'part_set_count': 0, 'part_surface_count': 0, 'section_assignment_count': 1, 'feature_count': 4, 'suppressed_feature_count': 0, 'bbox_low': (-25.0, -130.0, -25.0), 'bbox_high': (25.0, 130.0, 25.0), 'bbox_spans': (50.0, 260.0, 50.0), 'element_type_counts': (('C3D8R', 360),), 'section_assignments': ((0, 'Q355', False),), 'active_instance_names': ('Part-27-1', 'Part-27-1-lin-2-1', 'Part-27-1-lin-2-1-1', 'Part-27-1-lin-2-1-lin-2-1', 'Part-27-1-lin-2-1-lin-3-1', 'Part-27-1-lin-2-1-lin-4-1', 'Part-27-1-lin-2-1-lin-5-1', 'Part-27-1-lin-2-1-lin-5-1-lin-2-1', 'Part-27-1-lin-3-1', 'Part-27-1-lin-4-1', 'Part-27-1-lin-5-1', 'Part-27-1-lin-5-1-lin-2-1')}, 'c-c': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SOLID_PARTITIONED_CORE_FACTORY', 'geometric_space': 'THREE_D_SOLID_GEOMETRY', 'analysis_representation': 'SOLID_ELEMENT_REPRESENTATION', 'cell_count': 8, 'face_count': 36, 'edge_count': 54, 'vertex_count': 27, 'node_count': 10065, 'element_count': 7680, 'part_set_count': 1, 'part_surface_count': 0, 'section_assignment_count': 1, 'feature_count': 4, 'suppressed_feature_count': 0, 'bbox_low': (2255.948974609375, 1225.4385986328125, 0.0), 'bbox_high': (3847.948974609375, 1267.4385986328125, 3000.0), 'bbox_spans': (1592.0, 42.0, 3000.0), 'element_type_counts': (('C3D8R', 7680),), 'section_assignments': ((0, 'UC141', False),), 'active_instance_names': ('c-c-3',)}, 'c-s-shell': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SHELL_PARTITIONED_OR_MULTIFACE_PLATE_FACTORY', 'geometric_space': 'TWO_D_SURFACE_GEOMETRY', 'analysis_representation': 'SHELL_MEMBRANE_OR_RIGID_SURFACE_REPRESENTATION', 'cell_count': 0, 'face_count': 702, 'edge_count': 1458, 'vertex_count': 756, 'node_count': 10168, 'element_count': 10004, 'part_set_count': 1, 'part_surface_count': 0, 'section_assignment_count': 2, 'feature_count': 34, 'suppressed_feature_count': 0, 'bbox_low': (2176.6298828125, 1250.3116455078125, 0.0), 'bbox_high': (3776.6298828125, 1300.3116455078125, 3000.0), 'bbox_spans': (1600.0, 50.0, 3000.0), 'element_type_counts': (('S4R', 10004),), 'section_assignments': ((0, 'Q355-4mm', False), (1, 'Q355-4mm', False)), 'active_instance_names': ('c-s-shell-1',)}}, 'T360': {'DB': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SOLID_PARTITIONED_CORE_FACTORY', 'geometric_space': 'THREE_D_SOLID_GEOMETRY', 'analysis_representation': 'SOLID_ELEMENT_REPRESENTATION', 'cell_count': 16, 'face_count': 68, 'edge_count': 96, 'vertex_count': 45, 'node_count': 3105, 'element_count': 2176, 'part_set_count': 0, 'part_surface_count': 0, 'section_assignment_count': 1, 'feature_count': 16, 'suppressed_feature_count': 9, 'bbox_low': (2513.94921875, 1749.9385986328125, 0.0), 'bbox_high': (4203.94921875, 1849.9385986328125, 40.0), 'bbox_spans': (1690.0, 100.0, 40.0), 'element_type_counts': (('C3D8R', 2176),), 'section_assignments': ((0, 'Q355', False),), 'active_instance_names': ('DB-1', 'DB-2')}, 'DB-Jiao': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SOLID_PARTITIONED_CORE_FACTORY', 'geometric_space': 'THREE_D_SOLID_GEOMETRY', 'analysis_representation': 'SOLID_ELEMENT_REPRESENTATION', 'cell_count': 12, 'face_count': 48, 'edge_count': 69, 'vertex_count': 34, 'node_count': 1085, 'element_count': 748, 'part_set_count': 0, 'part_surface_count': 0, 'section_assignment_count': 1, 'feature_count': 6, 'suppressed_feature_count': 0, 'bbox_low': (-47.5, 31.25, 0.0), 'bbox_high': (12.5, 101.25, 1690.0), 'bbox_spans': (60.0, 70.0, 1690.0), 'element_type_counts': (('C3D8R', 748),), 'section_assignments': ((0, 'Q355', False),), 'active_instance_names': ('DB-Jiao-1', 'DB-Jiao-2')}, 'Part-25': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SOLID_PARTITIONED_CORE_FACTORY', 'geometric_space': 'THREE_D_SOLID_GEOMETRY', 'analysis_representation': 'SOLID_ELEMENT_REPRESENTATION', 'cell_count': 16, 'face_count': 79, 'edge_count': 125, 'vertex_count': 62, 'node_count': 828, 'element_count': 448, 'part_set_count': 0, 'part_surface_count': 0, 'section_assignment_count': 1, 'feature_count': 8, 'suppressed_feature_count': 0, 'bbox_low': (-175.0, -80.0, -5.730265979601856e-14), 'bbox_high': (155.0, 80.0, 20.0), 'bbox_spans': (330.0, 160.0, 20.000000000000057), 'element_type_counts': (('C3D8R', 448),), 'section_assignments': ((0, 'Q355', False),), 'active_instance_names': ('Part-25-1', 'Part-25-1-lin-2-1', 'Part-25-1-lin-2-1-1', 'Part-25-1-lin-3-1', 'Part-25-1-lin-3-1-1', 'Part-25-1-lin-3-1-lin-2-1', 'Part-25-2', 'Part-25-2-lin-2-1', 'Part-25-2-lin-2-1-1', 'Part-25-2-lin-3-1', 'Part-25-2-lin-3-1-1', 'Part-25-2-lin-3-1-lin-2-1')}, 'Part-27': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SOLID_PARTITIONED_CORE_FACTORY', 'geometric_space': 'THREE_D_SOLID_GEOMETRY', 'analysis_representation': 'SOLID_ELEMENT_REPRESENTATION', 'cell_count': 8, 'face_count': 28, 'edge_count': 34, 'vertex_count': 15, 'node_count': 513, 'element_count': 360, 'part_set_count': 0, 'part_surface_count': 0, 'section_assignment_count': 1, 'feature_count': 4, 'suppressed_feature_count': 0, 'bbox_low': (-25.0, -130.0, -25.0), 'bbox_high': (25.0, 130.0, 25.0), 'bbox_spans': (50.0, 260.0, 50.0), 'element_type_counts': (('C3D8R', 360),), 'section_assignments': ((0, 'Q355', False),), 'active_instance_names': ('Part-27-1', 'Part-27-1-lin-2-1', 'Part-27-1-lin-2-1-1', 'Part-27-1-lin-2-1-lin-2-1', 'Part-27-1-lin-2-1-lin-3-1', 'Part-27-1-lin-2-1-lin-4-1', 'Part-27-1-lin-2-1-lin-5-1', 'Part-27-1-lin-2-1-lin-5-1-lin-2-1', 'Part-27-1-lin-3-1', 'Part-27-1-lin-4-1', 'Part-27-1-lin-5-1', 'Part-27-1-lin-5-1-lin-2-1')}, 'c-c': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SOLID_PARTITIONED_CORE_FACTORY', 'geometric_space': 'THREE_D_SOLID_GEOMETRY', 'analysis_representation': 'SOLID_ELEMENT_REPRESENTATION', 'cell_count': 8, 'face_count': 36, 'edge_count': 54, 'vertex_count': 27, 'node_count': 10065, 'element_count': 7680, 'part_set_count': 1, 'part_surface_count': 0, 'section_assignment_count': 1, 'feature_count': 4, 'suppressed_feature_count': 0, 'bbox_low': (2255.948974609375, 1225.4385986328125, 0.0), 'bbox_high': (3847.948974609375, 1267.4385986328125, 3000.0), 'bbox_spans': (1592.0, 42.0, 3000.0), 'element_type_counts': (('C3D8R', 7680),), 'section_assignments': ((0, 'UC141', False),), 'active_instance_names': ('c-c-3',)}, 'c-s-shell': {'usage_class': 'RETAIN_REQUIRED_ACTIVE', 'factory_family': 'SHELL_PARTITIONED_OR_MULTIFACE_PLATE_FACTORY', 'geometric_space': 'TWO_D_SURFACE_GEOMETRY', 'analysis_representation': 'SHELL_MEMBRANE_OR_RIGID_SURFACE_REPRESENTATION', 'cell_count': 0, 'face_count': 494, 'edge_count': 1026, 'vertex_count': 532, 'node_count': 6200, 'element_count': 6100, 'part_set_count': 1, 'part_surface_count': 0, 'section_assignment_count': 2, 'feature_count': 35, 'suppressed_feature_count': 0, 'bbox_low': (2176.6298828125, 1250.3116455078125, 0.0), 'bbox_high': (3776.6298828125, 1300.3116455078125, 3000.0), 'bbox_spans': (1600.0, 50.0, 3000.0), 'element_type_counts': (('S4R', 6100),), 'section_assignments': ((0, 'Q355-4mm', False), (1, 'Q355-4mm', False)), 'active_instance_names': ('c-s-shell-1',)}}}

GEOMETRY_RECIPE_STATUS = {
    'DB': 'PENDING_EXACT_SKETCH_FEATURE_AND_PARTITION_RECIPE',
    'DB-Jiao': 'PENDING_EXACT_SKETCH_FEATURE_AND_PARTITION_RECIPE',
    'Part-25': 'PENDING_EXACT_SKETCH_FEATURE_AND_PARTITION_RECIPE',
    'Part-27': 'PENDING_EXACT_SKETCH_FEATURE_AND_PARTITION_RECIPE',
    'c-c': 'PENDING_EXACT_SKETCH_FEATURE_AND_PARTITION_RECIPE',
    'c-s-shell': (
        'PENDING_BRANCH_SPECIFIC_T120_T360_'
        'SHELL_FEATURE_AND_FACE_REMOVAL_RECIPE'
    ),
}

KNOWN_C_S_SHELL_BRANCH_VARIANTS = {
    'T120': {
        'face_count': 702,
        'edge_count': 1458,
        'vertex_count': 756,
        'node_count': 10168,
        'element_count': 10004,
        'feature_count': 34,
        'variant': 'T120_FULL_PARTITIONED_SHELL',
    },
    'T360': {
        'face_count': 494,
        'edge_count': 1026,
        'vertex_count': 532,
        'node_count': 6200,
        'element_count': 6100,
        'feature_count': 35,
        'variant': 'T360_REMOVE_FACES_1_VARIANT',
    },
}


class FactoryFrameworkError(Exception):
    pass


class ExactGeometryRecipeNotImplemented(FactoryFrameworkError):
    pass


def normalize_windows_path(path):
    return os.path.normcase(os.path.normpath(path))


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


def validate_file_contract(path, expected_size, expected_sha256):
    if not os.path.isfile(path):
        raise FactoryFrameworkError(
            'LOCKED_FILE_NOT_FOUND:%s' % path
        )

    actual_size = os.path.getsize(path)

    if actual_size != expected_size:
        raise FactoryFrameworkError(
            'LOCKED_FILE_SIZE_MISMATCH:%s' % path
        )

    actual_sha256 = sha256_file(path)

    if actual_sha256.lower() != expected_sha256.lower():
        raise FactoryFrameworkError(
            'LOCKED_FILE_SHA256_MISMATCH:%s' % path
        )


def parse_floating_row(line):
    values = []

    for token in line.split(','):
        token = token.strip()

        if token == '':
            continue

        values.append(float(token))

    return tuple(values)


def parse_active_instance_blueprint(path):
    """
    Read the locked canonical input only to recover active *Instance placement.

    The canonical input is not imported as an Abaqus model and is not used as
    a Part geometry source.
    """
    stream = open(path, 'r')
    records = []
    current = None

    try:
        for raw_line in stream:
            line = raw_line.strip()
            lower = line.lower()

            if lower.startswith('*instance'):
                match_name = re.search(
                    r'(?:^|,)\s*name\s*=\s*([^,]+)',
                    line,
                    re.I,
                )
                match_part = re.search(
                    r'(?:^|,)\s*part\s*=\s*([^,]+)',
                    line,
                    re.I,
                )

                if match_name is None or match_part is None:
                    raise FactoryFrameworkError(
                        'INSTANCE_HEADER_PARSE_FAILED'
                    )

                current = {
                    'name': match_name.group(1).strip(),
                    'part_name': match_part.group(1).strip(),
                    'position_rows': [],
                }
                continue

            if lower.startswith('*end instance'):
                if current is None:
                    raise FactoryFrameworkError(
                        'END_INSTANCE_WITHOUT_INSTANCE'
                    )

                rows = current['position_rows']
                translation = (0.0, 0.0, 0.0)
                rotation = (
                    (0.0, 0.0, 0.0),
                    (0.0, 0.0, 0.0),
                    0.0,
                )

                if len(rows) >= 1:
                    if len(rows[0]) != 3:
                        raise FactoryFrameworkError(
                            'INSTANCE_TRANSLATION_ROW_INVALID'
                        )
                    translation = rows[0]

                if len(rows) >= 2:
                    if len(rows[1]) != 7:
                        raise FactoryFrameworkError(
                            'INSTANCE_ROTATION_ROW_INVALID'
                        )
                    rotation = (
                        rows[1][0:3],
                        rows[1][3:6],
                        rows[1][6],
                    )

                if len(rows) > 2:
                    raise FactoryFrameworkError(
                        'INSTANCE_POSITION_ROW_COUNT_UNSUPPORTED'
                    )

                records.append(
                    {
                        'name': current['name'],
                        'part_name': current['part_name'],
                        'translation': translation,
                        'rotation_point': rotation[0],
                        'rotation_direction': rotation[1],
                        'rotation_angle': rotation[2],
                    }
                )
                current = None
                continue

            if current is not None:
                if line == '' or line.startswith('**'):
                    continue

                if line.startswith('*'):
                    raise FactoryFrameworkError(
                        'UNEXPECTED_KEYWORD_INSIDE_INSTANCE'
                    )

                current['position_rows'].append(
                    parse_floating_row(line)
                )
    finally:
        stream.close()

    if current is not None:
        raise FactoryFrameworkError(
            'UNTERMINATED_INSTANCE_BLOCK'
        )

    return tuple(records)


def validate_active_instance_blueprint(branch_name):
    branch_spec = BRANCH_SPECS[branch_name]
    records = parse_active_instance_blueprint(
        branch_spec['canonical_input']
    )

    if len(records) != branch_spec['active_instance_count']:
        raise FactoryFrameworkError(
            'ACTIVE_INSTANCE_COUNT_MISMATCH:%s' %
            branch_name
        )

    active_names = []
    active_part_names = []

    for record in records:
        active_names.append(record['name'])
        active_part_names.append(record['part_name'])

    if len(set(active_names)) != len(active_names):
        raise FactoryFrameworkError(
            'DUPLICATE_ACTIVE_INSTANCE_NAME:%s' %
            branch_name
        )

    for part_name in active_part_names:
        if part_name not in ACTIVE_CORE_PART_NAMES:
            raise FactoryFrameworkError(
                'UNAUTHORIZED_ACTIVE_PART:%s:%s' % (
                    branch_name,
                    part_name,
                )
            )

    return records


def validate_part_spec(branch_name, part_name):
    spec = PART_SPECS[branch_name][part_name]

    if spec['usage_class'] != 'RETAIN_REQUIRED_ACTIVE':
        raise FactoryFrameworkError(
            'ACTIVE_PART_USAGE_CLASS_INVALID:%s:%s' % (
                branch_name,
                part_name,
            )
        )

    if spec['cell_count'] > 0:
        expected_family = 'SOLID_PARTITIONED_CORE_FACTORY'
    else:
        expected_family = (
            'SHELL_PARTITIONED_OR_MULTIFACE_PLATE_FACTORY'
        )

    if spec['factory_family'] != expected_family:
        raise FactoryFrameworkError(
            'FACTORY_FAMILY_MISMATCH:%s:%s' % (
                branch_name,
                part_name,
            )
        )

    if spec['element_count'] <= 0:
        raise FactoryFrameworkError(
            'ACTIVE_PART_HAS_NO_ELEMENTS:%s:%s' % (
                branch_name,
                part_name,
            )
        )

    if len(spec['active_instance_names']) <= 0:
        raise FactoryFrameworkError(
            'ACTIVE_PART_HAS_NO_ACTIVE_INSTANCE:%s:%s' % (
                branch_name,
                part_name,
            )
        )


def validate_cross_branch_part_contract(part_name):
    t120 = PART_SPECS['T120'][part_name]
    t360 = PART_SPECS['T360'][part_name]

    if part_name != 'c-s-shell':
        comparable_keys = (
            'factory_family',
            'cell_count',
            'face_count',
            'edge_count',
            'vertex_count',
            'node_count',
            'element_count',
            'section_assignments',
        )

        for key in comparable_keys:
            if t120[key] != t360[key]:
                raise FactoryFrameworkError(
                    'UNEXPECTED_CROSS_BRANCH_PART_DRIFT:%s:%s' % (
                        part_name,
                        key,
                    )
                )
    else:
        if t120['face_count'] == t360['face_count']:
            raise FactoryFrameworkError(
                'EXPECTED_C_S_SHELL_TOPOLOGY_DRIFT_NOT_PRESENT'
            )


def validate_framework_contract():
    if not PARAMETRIC_FACTORY_SCRIPT_GENERATION_AUTHORIZED:
        raise FactoryFrameworkError(
            'FRAMEWORK_GENERATION_NOT_AUTHORIZED'
        )

    if PARAMETRIC_FACTORY_SCRIPT_RUN_AUTHORIZED:
        raise FactoryFrameworkError(
            'RUN_AUTHORIZATION_MUST_REMAIN_FALSE'
        )

    if STAGE1B_BUILD_AUTHORIZED_NOW:
        raise FactoryFrameworkError(
            'BUILD_AUTHORIZATION_MUST_REMAIN_FALSE'
        )

    for branch_name in ('T120', 'T360'):
        branch_spec = BRANCH_SPECS[branch_name]

        validate_file_contract(
            branch_spec['canonical_input'],
            branch_spec['canonical_size'],
            branch_spec['canonical_sha256'],
        )

        if branch_spec['source_instance_count'] != 88:
            raise FactoryFrameworkError(
                'SOURCE_INSTANCE_COUNT_NOT_88:%s' %
                branch_name
            )

        if branch_spec['active_instance_count'] != 30:
            raise FactoryFrameworkError(
                'ACTIVE_INSTANCE_COUNT_NOT_30:%s' %
                branch_name
            )

        if branch_spec[
                'suppressed_history_instance_count'] != 58:
            raise FactoryFrameworkError(
                'SUPPRESSED_HISTORY_COUNT_NOT_58:%s' %
                branch_name
            )

        validate_active_instance_blueprint(
            branch_name
        )

        for part_name in ACTIVE_CORE_PART_NAMES:
            validate_part_spec(
                branch_name,
                part_name,
            )

    for part_name in ACTIVE_CORE_PART_NAMES:
        validate_cross_branch_part_contract(
            part_name
        )

    if len(FACTORY_FAMILY_REGISTRY) != 2:
        raise FactoryFrameworkError(
            'FACTORY_FAMILY_COUNT_NOT_2'
        )

    if len(ACTIVE_CORE_PART_NAMES) != 6:
        raise FactoryFrameworkError(
            'ACTIVE_CORE_PART_COUNT_NOT_6'
        )

    if len(REVIEW_INACTIVE_OR_BRANCH_SPECIFIC_PART_NAMES) != 11:
        raise FactoryFrameworkError(
            'REVIEW_PART_COUNT_NOT_11'
        )

    if len(SAFE_DELETE_CANDIDATE_BOTH_BRANCHES_NAMES) != 5:
        raise FactoryFrameworkError(
            'SAFE_DELETE_COUNT_NOT_5'
        )


def require_exact_geometry_recipe(part_name):
    status = GEOMETRY_RECIPE_STATUS[part_name]

    if status.startswith('PENDING_'):
        raise ExactGeometryRecipeNotImplemented(
            'EXACT_GEOMETRY_RECIPE_NOT_IMPLEMENTED:%s:%s' % (
                part_name,
                status,
            )
        )


def build_solid_partitioned_core_factory(
        model,
        branch_name,
        part_name,
        parameter_record):
    """
    Factory interface only.

    Exact role-specific sketches and partition recipes must be implemented
    before this function may create an Abaqus Part.
    """
    require_exact_geometry_recipe(part_name)
    raise ExactGeometryRecipeNotImplemented(
        'SOLID_FACTORY_IMPLEMENTATION_NOT_AVAILABLE'
    )


def build_shell_partitioned_plate_factory(
        model,
        branch_name,
        part_name,
        parameter_record):
    """
    Factory interface only.

    The T120 702-face and T360 494-face variants must be implemented as
    separate topology recipes. A bounding-box shell is not acceptable.
    """
    require_exact_geometry_recipe(part_name)
    raise ExactGeometryRecipeNotImplemented(
        'SHELL_FACTORY_IMPLEMENTATION_NOT_AVAILABLE'
    )


def factory_for_part(part_name):
    for family_name in FACTORY_FAMILY_REGISTRY:
        if part_name in FACTORY_FAMILY_REGISTRY[family_name]:
            if family_name == 'SOLID_PARTITIONED_CORE_FACTORY':
                return build_solid_partitioned_core_factory

            if (
                    family_name ==
                    'SHELL_PARTITIONED_OR_MULTIFACE_PLATE_FACTORY'):
                return build_shell_partitioned_plate_factory

    raise FactoryFrameworkError(
        'NO_FACTORY_REGISTERED:%s' % part_name
    )


def print_framework_summary():
    print('UCFT_STAGE1B_ACTIVE_CORE_FACTORY_FRAMEWORK_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('SCRIPT_BUILD_MARKER=%s' % SCRIPT_BUILD_MARKER)
    print('REVISION_4_AUDIT_RESULT=PASS')
    print('PARAMETRIC_CORE_PART_COUNT=6')
    print(
        'PARAMETRIC_CORE_PART_NAMES=%s' %
        ';'.join(ACTIVE_CORE_PART_NAMES)
    )
    print('FACTORY_FAMILY_COUNT=2')
    print(
        'FACTORY_FAMILY=SOLID_PARTITIONED_CORE_FACTORY|'
        'PARTS=DB;DB-Jiao;Part-25;Part-27;c-c'
    )
    print(
        'FACTORY_FAMILY='
        'SHELL_PARTITIONED_OR_MULTIFACE_PLATE_FACTORY|'
        'PARTS=c-s-shell'
    )
    print(
        'REVIEW_INACTIVE_OR_BRANCH_SPECIFIC_PART_COUNT=11'
    )
    print(
        'SAFE_DELETE_CANDIDATE_BOTH_BRANCHES_COUNT=5'
    )
    print(
        'CROSS_BRANCH_TOPOLOGY_DRIFT_PART_COUNT=2'
    )
    print(
        'ACTIVE_INSTANCE_POSITION_SOURCE='
        'LOCKED_CANONICAL_INPUT_INSTANCE_BLUEPRINT'
    )
    print(
        'PART_GEOMETRY_SOURCE='
        'EXACT_PARAMETRIC_RECIPE_REQUIRED'
    )
    print(
        'BOUNDING_BOX_AS_GEOMETRY_SUBSTITUTE_ALLOWED=NO'
    )
    print(
        'SOURCE_PART_OBJECT_COPY_ALLOWED=NO'
    )
    print(
        'MODEL_FROM_INPUT_FILE_ALLOWED=NO'
    )
    print(
        'PARAMETRIC_FACTORY_FRAMEWORK_STATIC_CONTRACT=PASS'
    )
    print(
        'EXACT_NATIVE_GEOMETRY_RECIPE_IMPLEMENTATION_COMPLETE=NO'
    )
    print(
        'PARAMETRIC_FACTORY_SCRIPT_RUN_AUTHORIZED=NO'
    )
    print('STAGE1B_BUILD_AUTHORIZED_NOW=False')
    print(
        'NEXT_STEP=IMPLEMENT_EXACT_GEOMETRY_RECIPES_'
        'FOR_6_ACTIVE_CORE_PARTS'
    )
    print(
        'UCFT_STAGE1B_ACTIVE_CORE_FACTORY_FRAMEWORK_END'
    )
    print('SCRIPT_END=NORMAL')


def main():
    """
    Validation-only entry point.

    This main function performs no Abaqus model creation or modification.
    """
    validate_framework_contract()
    print_framework_summary()


if __name__ == '__main__':
    main()

# -*- coding: ascii -*-
from __future__ import print_function

import copy
import hashlib
import math


MODULE_NAME = 'UCFT_PARAMETRIC_PARAMETER_CORE_V1.py'
MODULE_REVISION = 1
MODULE_BUILD_MARKER = (
    'UCFT_UNIFIED_PARAMETER_CONTRACT_'
    'DEPENDENCY_DERIVATION_AND_VALIDATION_V1'
)

LENGTH_TOL = 1.0e-8
RATIO_TOL = 1.0e-8

LAYOUT_SOURCE_LOCKED = 'SOURCE_LOCKED'
LAYOUT_SUBPLATE_WIDTHS = 'SUBPLATE_WIDTHS'
LAYOUT_STIFFENER_POSITIONS = 'STIFFENER_POSITIONS'

THICKNESS_DIRECT = 'DIRECT_THICKNESS'
THICKNESS_TARGET_RATIO = 'TARGET_B_OVER_T'

SUPPORT_EXPLICIT_PER_SIDE = 'EXPLICIT_PER_SIDE'
SUPPORT_NORMALIZED_COMMON = 'NORMALIZED_COMMON'

REFERENCE_REPLAY_ONLY = 'REFERENCE_REPLAY_ONLY'
GENERAL_GEOMETRY_READY = 'GENERAL_GEOMETRY_READY'

EMBEDDED_EXCLUSION_POLICY = (
    'EXCLUDE_ANY_ELEMENT_TOUCHING_FORBIDDEN_NODE'
)


class ParameterContractError(Exception):
    pass


def fail(message):
    raise ParameterContractError(message)


def require(condition, message):
    if not condition:
        fail(message)


def text(value):
    try:
        return str(value)
    except Exception:
        return '<UNPRINTABLE>'


def is_number(value):
    return (
        isinstance(value, (int, float)) and
        not isinstance(value, bool)
    )


def positive_number(name, value):
    require(
        is_number(value),
        'PARAMETER_NOT_NUMERIC:%s=%s' % (
            name,
            text(value),
        ),
    )
    require(
        float(value) > 0.0,
        'PARAMETER_NOT_POSITIVE:%s=%s' % (
            name,
            text(value),
        ),
    )

    return float(value)


def nonnegative_number(name, value):
    require(
        is_number(value),
        'PARAMETER_NOT_NUMERIC:%s=%s' % (
            name,
            text(value),
        ),
    )
    require(
        float(value) >= 0.0,
        'PARAMETER_NEGATIVE:%s=%s' % (
            name,
            text(value),
        ),
    )

    return float(value)


def tuple_of_positive_numbers(name, values):
    require(
        values is not None,
        'PARAMETER_SEQUENCE_MISSING:%s' %
        name,
    )
    require(
        isinstance(values, (tuple, list)),
        'PARAMETER_NOT_SEQUENCE:%s' %
        name,
    )
    require(
        len(values) > 0,
        'PARAMETER_SEQUENCE_EMPTY:%s' %
        name,
    )

    result = []

    for index, value in enumerate(values):
        result.append(
            positive_number(
                '%s[%d]' % (
                    name,
                    index,
                ),
                value,
            )
        )

    return tuple(result)


def tuple_of_numbers(name, values):
    require(
        values is not None,
        'PARAMETER_SEQUENCE_MISSING:%s' %
        name,
    )
    require(
        isinstance(values, (tuple, list)),
        'PARAMETER_NOT_SEQUENCE:%s' %
        name,
    )

    result = []

    for index, value in enumerate(values):
        require(
            is_number(value),
            'PARAMETER_NOT_NUMERIC:%s[%d]=%s' % (
                name,
                index,
                text(value),
            ),
        )
        result.append(
            float(value)
        )

    return tuple(result)


def close(first, second, tolerance=LENGTH_TOL):
    return abs(
        float(first) -
        float(second)
    ) <= tolerance


def stable_float_token(value):
    token = (
        '%.6f' %
        float(value)
    ).rstrip('0').rstrip('.')

    if '.' not in token:
        token += '.0'

    return token.replace(
        '-',
        'M',
    ).replace(
        '.',
        'P',
    )


def shell_section_name(
        material_name,
        thickness):

    positive_number(
        'shell_section_thickness',
        thickness,
    )

    return (
        '%s_SHELL_T_%s_MM' % (
            material_name,
            stable_float_token(
                thickness
            ),
        )
    )


def unique_preserve_order(values):
    result = []
    seen = {}

    for value in values:
        key = text(value)

        if key in seen:
            continue

        seen[key] = True
        result.append(
            value
        )

    return tuple(result)


def derive_positions_from_widths(
        total_width,
        widths,
        origin_x):

    total_width = positive_number(
        'total_width',
        total_width,
    )
    origin_x = float(
        origin_x
    )
    widths = tuple_of_positive_numbers(
        'subplate_widths',
        widths,
    )

    sum_widths = sum(
        widths
    )

    require(
        close(
            sum_widths,
            total_width,
        ),
        (
            'SUBPLATE_WIDTH_SUM_MISMATCH:'
            'EXPECTED=%g:ACTUAL=%g' % (
                total_width,
                sum_widths,
            )
        ),
    )

    positions = []
    cursor = origin_x

    for width in widths[:-1]:
        cursor += width
        positions.append(
            cursor
        )

    return tuple(
        positions
    )


def derive_widths_from_positions(
        total_width,
        positions,
        origin_x):

    total_width = positive_number(
        'total_width',
        total_width,
    )
    origin_x = float(
        origin_x
    )
    positions = tuple_of_numbers(
        'stiffener_positions',
        positions,
    )
    right_x = (
        origin_x +
        total_width
    )

    previous = origin_x
    widths = []

    for index, position in enumerate(
            positions):
        require(
            position >
            previous +
            LENGTH_TOL,
            (
                'STIFFENER_POSITIONS_NOT_STRICTLY_INCREASING:'
                'INDEX=%d|PREVIOUS=%g|ACTUAL=%g' % (
                    index,
                    previous,
                    position,
                )
            ),
        )
        require(
            position <
            right_x -
            LENGTH_TOL,
            (
                'STIFFENER_POSITION_OUTSIDE_PLATE:'
                'INDEX=%d|POSITION=%g|RIGHT=%g' % (
                    index,
                    position,
                    right_x,
                )
            ),
        )
        widths.append(
            position -
            previous
        )
        previous = position

    widths.append(
        right_x -
        previous
    )

    return tuple(
        widths
    )


def resolve_thicknesses(
        widths,
        thickness_mode,
        direct_thicknesses,
        target_ratios):

    widths = tuple_of_positive_numbers(
        'subplate_widths',
        widths,
    )

    if thickness_mode == THICKNESS_DIRECT:
        thicknesses = (
            tuple_of_positive_numbers(
                'direct_thicknesses',
                direct_thicknesses,
            )
        )
        require(
            len(thicknesses) ==
            len(widths),
            (
                'SUBPLATE_THICKNESS_COUNT_MISMATCH:'
                'WIDTHS=%d:THICKNESSES=%d' % (
                    len(widths),
                    len(thicknesses),
                )
            ),
        )

        ratios = tuple(
            widths[index] /
            thicknesses[index]
            for index in range(
                len(widths)
            )
        )

        return {
            'thicknesses': thicknesses,
            'ratios': ratios,
            'source': THICKNESS_DIRECT,
        }

    if thickness_mode == THICKNESS_TARGET_RATIO:
        ratios = tuple_of_positive_numbers(
            'target_b_over_t_ratios',
            target_ratios,
        )
        require(
            len(ratios) ==
            len(widths),
            (
                'SUBPLATE_RATIO_COUNT_MISMATCH:'
                'WIDTHS=%d:RATIOS=%d' % (
                    len(widths),
                    len(ratios),
                )
            ),
        )

        thicknesses = tuple(
            widths[index] /
            ratios[index]
            for index in range(
                len(widths)
            )
        )

        return {
            'thicknesses': thicknesses,
            'ratios': ratios,
            'source': THICKNESS_TARGET_RATIO,
        }

    fail(
        'UNKNOWN_THICKNESS_MODE:%s' %
        thickness_mode
    )


def resolve_subplate_layout(
        plate_width,
        origin_x,
        layout_contract):

    require(
        isinstance(layout_contract, dict),
        'SUBPLATE_LAYOUT_CONTRACT_NOT_DICT',
    )

    mode = layout_contract.get(
        'layout_mode'
    )
    rib_count = layout_contract.get(
        'source_locked_rib_count'
    )

    if mode == LAYOUT_SOURCE_LOCKED:
        require(
            rib_count is not None,
            'SOURCE_LOCKED_RIB_COUNT_MISSING',
        )
        require(
            int(rib_count) >= 0,
            'SOURCE_LOCKED_RIB_COUNT_NEGATIVE',
        )

        uniform_thickness = positive_number(
            'source_locked_uniform_thickness',
            layout_contract.get(
                'source_locked_uniform_thickness'
            ),
        )

        return {
            'resolved': False,
            'layout_mode': mode,
            'subplate_widths': None,
            'stiffener_positions': None,
            'subplate_count': (
                int(rib_count) + 1
            ),
            'rib_count': int(
                rib_count
            ),
            'thicknesses': None,
            'ratios': None,
            'source_locked_uniform_thickness': (
                uniform_thickness
            ),
            'section_names': (
                shell_section_name(
                    layout_contract.get(
                        'material_name',
                        'Q355',
                    ),
                    uniform_thickness,
                ),
            ),
        }

    if mode == LAYOUT_SUBPLATE_WIDTHS:
        widths = tuple_of_positive_numbers(
            'subplate_widths',
            layout_contract.get(
                'subplate_widths'
            ),
        )
        positions = (
            derive_positions_from_widths(
                plate_width,
                widths,
                origin_x,
            )
        )
    elif mode == LAYOUT_STIFFENER_POSITIONS:
        positions = tuple_of_numbers(
            'stiffener_positions',
            layout_contract.get(
                'stiffener_positions'
            ),
        )
        widths = derive_widths_from_positions(
            plate_width,
            positions,
            origin_x,
        )
    else:
        fail(
            'UNKNOWN_SUBPLATE_LAYOUT_MODE:%s' %
            mode
        )

    thickness_result = resolve_thicknesses(
        widths,
        layout_contract.get(
            'thickness_mode'
        ),
        layout_contract.get(
            'direct_thicknesses'
        ),
        layout_contract.get(
            'target_b_over_t_ratios'
        ),
    )

    material_name = layout_contract.get(
        'material_name',
        'Q355',
    )
    section_names = tuple(
        shell_section_name(
            material_name,
            thickness,
        )
        for thickness in
        thickness_result[
            'thicknesses'
        ]
    )

    return {
        'resolved': True,
        'layout_mode': mode,
        'subplate_widths': widths,
        'stiffener_positions': positions,
        'subplate_count': len(
            widths
        ),
        'rib_count': len(
            positions
        ),
        'thicknesses': (
            thickness_result[
                'thicknesses'
            ]
        ),
        'ratios': (
            thickness_result[
                'ratios'
            ]
        ),
        'thickness_source': (
            thickness_result[
                'source'
            ]
        ),
        'section_names': (
            section_names
        ),
        'unique_section_names': (
            unique_preserve_order(
                section_names
            )
        ),
    }


def derive_supports(
        plate_length,
        plate_width,
        support_contract):

    require(
        isinstance(support_contract, dict),
        'SUPPORT_CONTRACT_NOT_DICT',
    )

    mode = support_contract.get(
        'station_mode'
    )
    plate_length = positive_number(
        'plate_length',
        plate_length,
    )
    plate_width = positive_number(
        'plate_width',
        plate_width,
    )

    if mode == SUPPORT_EXPLICIT_PER_SIDE:
        pin_z_left = tuple_of_numbers(
            'pin_z_left',
            support_contract.get(
                'pin_z_left'
            ),
        )
        pin_z_right = tuple_of_numbers(
            'pin_z_right',
            support_contract.get(
                'pin_z_right'
            ),
        )
        connector_z_left = tuple_of_numbers(
            'connector_z_left',
            support_contract.get(
                'connector_z_left'
            ),
        )
        connector_z_right = tuple_of_numbers(
            'connector_z_right',
            support_contract.get(
                'connector_z_right'
            ),
        )
    elif mode == SUPPORT_NORMALIZED_COMMON:
        fractions = tuple_of_positive_numbers(
            'station_fractions',
            support_contract.get(
                'station_fractions'
            ),
        )

        for index, fraction in enumerate(
                fractions):
            require(
                fraction <
                1.0 -
                LENGTH_TOL,
                (
                    'STATION_FRACTION_NOT_INSIDE_LENGTH:'
                    'INDEX=%d|VALUE=%g' % (
                        index,
                        fraction,
                    )
                ),
            )

        pin_left_offset = float(
            support_contract.get(
                'pin_left_z_offset',
                0.0,
            )
        )
        pin_right_offset = float(
            support_contract.get(
                'pin_right_z_offset',
                0.0,
            )
        )
        connector_left_offset = float(
            support_contract.get(
                'connector_left_z_offset',
                0.0,
            )
        )
        connector_right_offset = float(
            support_contract.get(
                'connector_right_z_offset',
                0.0,
            )
        )

        base_z = tuple(
            plate_length *
            fraction
            for fraction in fractions
        )
        pin_z_left = tuple(
            value +
            pin_left_offset
            for value in base_z
        )
        pin_z_right = tuple(
            value +
            pin_right_offset
            for value in base_z
        )
        connector_z_left = tuple(
            value +
            connector_left_offset
            for value in base_z
        )
        connector_z_right = tuple(
            value +
            connector_right_offset
            for value in base_z
        )
    else:
        fail(
            'UNKNOWN_SUPPORT_STATION_MODE:%s' %
            mode
        )

    count = len(
        pin_z_left
    )
    require(
        count > 0,
        'SUPPORT_STATION_COUNT_ZERO',
    )
    require(
        len(pin_z_right) == count and
        len(connector_z_left) == count and
        len(connector_z_right) == count,
        (
            'SUPPORT_STATION_SIDE_COUNT_MISMATCH:'
            'PIN_L=%d|PIN_R=%d|CONN_L=%d|CONN_R=%d' % (
                len(pin_z_left),
                len(pin_z_right),
                len(connector_z_left),
                len(connector_z_right),
            )
        ),
    )

    all_z = (
        pin_z_left +
        pin_z_right +
        connector_z_left +
        connector_z_right
    )

    for index, value in enumerate(
            all_z):
        require(
            value >= -
            LENGTH_TOL and
            value <=
            plate_length +
            LENGTH_TOL,
            (
                'SUPPORT_STATION_OUTSIDE_LENGTH:'
                'INDEX=%d|Z=%g|L=%g' % (
                    index,
                    value,
                    plate_length,
                )
            ),
        )

    pin_edge_offset = positive_number(
        'pin_x_offset_from_plate_edge',
        support_contract.get(
            'pin_x_offset_from_plate_edge'
        ),
    )
    connector_inset = nonnegative_number(
        'connector_x_inset_from_plate_edge',
        support_contract.get(
            'connector_x_inset_from_plate_edge'
        ),
    )

    half_width = (
        plate_width /
        2.0
    )

    return {
        'station_count_per_side': count,
        'pin_instance_count': (
            2 *
            count
        ),
        'connector_instance_count': (
            2 *
            count
        ),
        'pin_x_left': (
            -half_width -
            pin_edge_offset
        ),
        'pin_x_right': (
            half_width +
            pin_edge_offset
        ),
        'connector_x_left': (
            -half_width +
            connector_inset
        ),
        'connector_x_right': (
            half_width -
            connector_inset
        ),
        'pin_z_left': pin_z_left,
        'pin_z_right': pin_z_right,
        'connector_z_left': (
            connector_z_left
        ),
        'connector_z_right': (
            connector_z_right
        ),
    }


def derive_mesh_divisions(
        length,
        target_size,
        minimum_divisions,
        multiple_of):

    length = positive_number(
        'mesh_length',
        length,
    )
    target_size = positive_number(
        'mesh_target_size',
        target_size,
    )
    require(
        int(minimum_divisions) >= 1,
        'MESH_MINIMUM_DIVISIONS_INVALID',
    )
    require(
        int(multiple_of) >= 1,
        'MESH_MULTIPLE_INVALID',
    )

    raw = int(
        math.ceil(
            length /
            target_size
        )
    )
    divisions = max(
        int(minimum_divisions),
        raw,
    )
    remainder = (
        divisions %
        int(multiple_of)
    )

    if remainder != 0:
        divisions += (
            int(multiple_of) -
            remainder
        )

    return divisions


def partition_elements_by_forbidden_nodes(
        element_connectivity,
        forbidden_nodes):

    require(
        isinstance(
            element_connectivity,
            dict
        ),
        'ELEMENT_CONNECTIVITY_NOT_DICT',
    )

    forbidden = set(
        forbidden_nodes
    )
    embedded = []
    excluded = []
    embedded_nodes = set()
    excluded_reason = {}

    for element_label in sorted(
            element_connectivity.keys()):
        connectivity = tuple(
            element_connectivity[
                element_label
            ]
        )
        intersection = (
            set(connectivity).
            intersection(
                forbidden
            )
        )

        if len(intersection) > 0:
            excluded.append(
                element_label
            )
            excluded_reason[
                element_label
            ] = tuple(
                sorted(
                    intersection
                )
            )
        else:
            embedded.append(
                element_label
            )
            embedded_nodes.update(
                connectivity
            )

    require(
        len(
            embedded_nodes.intersection(
                forbidden
            )
        ) == 0,
        'EMBEDDED_NODE_FORBIDDEN_INTERSECTION_NOT_ZERO',
    )
    require(
        len(embedded) +
        len(excluded) ==
        len(
            element_connectivity
        ),
        'EMBEDDED_ELEMENT_PARTITION_NOT_CONSERVATIVE',
    )

    return {
        'policy': (
            EMBEDDED_EXCLUSION_POLICY
        ),
        'embedded_elements': tuple(
            embedded
        ),
        'excluded_elements': tuple(
            excluded
        ),
        'embedded_nodes': tuple(
            sorted(
                embedded_nodes
            )
        ),
        'forbidden_nodes': tuple(
            sorted(
                forbidden
            )
        ),
        'excluded_reason': (
            excluded_reason
        ),
    }


def derive_case(case):
    require(
        isinstance(case, dict),
        'CASE_NOT_DICT',
    )

    case_copy = copy.deepcopy(
        case
    )
    identity = case_copy.get(
        'identity',
        {}
    )
    geometry = case_copy.get(
        'geometry',
        {}
    )
    shell = case_copy.get(
        'shell',
        {}
    )
    pbl = case_copy.get(
        'pbl',
        {}
    )
    supports = case_copy.get(
        'supports',
        {}
    )
    mesh = case_copy.get(
        'mesh',
        {}
    )

    case_name = identity.get(
        'case_name'
    )
    require(
        case_name is not None and
        len(
            text(
                case_name
            ).strip()
        ) > 0,
        'CASE_NAME_MISSING',
    )
    require(
        identity.get(
            'unit_system'
        ) == 'MM_N_S',
        'UNIT_SYSTEM_MUST_BE_MM_N_S',
    )

    plate_length = positive_number(
        'plate_length',
        geometry.get(
            'plate_length'
        ),
    )
    plate_width = positive_number(
        'plate_width',
        geometry.get(
            'plate_width'
        ),
    )
    total_thickness = positive_number(
        'plate_total_thickness',
        geometry.get(
            'plate_total_thickness'
        ),
    )

    side_neg = positive_number(
        'side_shell_thickness_x_neg',
        shell.get(
            'side_shell_thickness_x_neg'
        ),
    )
    side_pos = positive_number(
        'side_shell_thickness_x_pos',
        shell.get(
            'side_shell_thickness_x_pos'
        ),
    )
    top_shell = positive_number(
        'top_shell_reference_thickness',
        shell.get(
            'top_shell_reference_thickness'
        ),
    )
    bottom_shell = positive_number(
        'bottom_shell_reference_thickness',
        shell.get(
            'bottom_shell_reference_thickness'
        ),
    )

    core_width = (
        plate_width -
        side_neg -
        side_pos
    )
    core_thickness = (
        total_thickness -
        top_shell -
        bottom_shell
    )

    require(
        core_width > 0.0,
        'DERIVED_CORE_WIDTH_NOT_POSITIVE',
    )
    require(
        core_thickness > 0.0,
        'DERIVED_CORE_THICKNESS_NOT_POSITIVE',
    )

    origin_x = (
        -plate_width /
        2.0
    )
    end_z_load = 0.0
    end_z_fix = plate_length

    top_layout = resolve_subplate_layout(
        plate_width,
        origin_x,
        shell.get(
            'top_subplates'
        ),
    )
    bottom_layout = (
        resolve_subplate_layout(
            plate_width,
            origin_x,
            shell.get(
                'bottom_subplates'
            ),
        )
    )

    pbl_height = positive_number(
        'pbl_web_height',
        pbl.get(
            'web_height'
        ),
    )
    pbl_thickness = positive_number(
        'pbl_web_thickness',
        pbl.get(
            'web_thickness'
        ),
    )
    require(
        pbl_height <=
        core_thickness +
        LENGTH_TOL,
        (
            'PBL_HEIGHT_EXCEEDS_CORE_THICKNESS:'
            'PBL=%g|CORE=%g' % (
                pbl_height,
                core_thickness,
            )
        ),
    )
    require(
        pbl.get(
            'embedded_exclusion_policy'
        ) ==
        EMBEDDED_EXCLUSION_POLICY,
        'PBL_EMBEDDED_EXCLUSION_POLICY_MISMATCH',
    )
    require(
        pbl.get(
            'exclude_root_connected_nodes'
        ) is True,
        'PBL_ROOT_NODE_EXCLUSION_MUST_BE_TRUE',
    )
    require(
        pbl.get(
            'exclude_gs_end_tie_nodes'
        ) is True,
        'PBL_GS_END_NODE_EXCLUSION_MUST_BE_TRUE',
    )
    require(
        pbl.get(
            'exclude_other_kinematic_nodes'
        ) is True,
        'PBL_OTHER_KINEMATIC_NODE_EXCLUSION_MUST_BE_TRUE',
    )

    support_result = derive_supports(
        plate_length,
        plate_width,
        supports,
    )

    uhpc_seed = positive_number(
        'uhpc_seed_size',
        mesh.get(
            'uhpc_seed_size'
        ),
    )
    shell_seed = positive_number(
        'shell_seed_size',
        mesh.get(
            'shell_seed_size'
        ),
    )
    connector_seed = positive_number(
        'connector_seed_size',
        mesh.get(
            'connector_seed_size'
        ),
    )
    pin_seed = positive_number(
        'pin_seed_size',
        mesh.get(
            'pin_seed_size'
        ),
    )

    pbl_height_divisions = (
        derive_mesh_divisions(
            pbl_height,
            mesh.get(
                'pbl_height_target_size'
            ),
            mesh.get(
                'pbl_height_minimum_divisions',
                1,
            ),
            mesh.get(
                'pbl_height_division_multiple',
                1,
            ),
        )
    )

    general_ready = (
        top_layout[
            'resolved'
        ] and
        bottom_layout[
            'resolved'
        ]
    )

    build_authority = (
        GENERAL_GEOMETRY_READY
        if general_ready
        else REFERENCE_REPLAY_ONLY
    )

    unique_shell_sections = []
    for layout in (
            top_layout,
            bottom_layout):
        for section_name in layout[
                'section_names']:
            unique_shell_sections.append(
                section_name
            )

    unique_shell_sections = (
        unique_preserve_order(
            unique_shell_sections
        )
    )

    derived = {
        'case_name': case_name,
        'unit_system': 'MM_N_S',
        'plate_length': plate_length,
        'plate_width': plate_width,
        'plate_total_thickness': (
            total_thickness
        ),
        'plate_x_min': origin_x,
        'plate_x_max': (
            origin_x +
            plate_width
        ),
        'load_end_z': end_z_load,
        'fix_end_z': end_z_fix,
        'core_width': core_width,
        'core_thickness': (
            core_thickness
        ),
        'core_x_min': (
            origin_x +
            side_neg
        ),
        'core_x_max': (
            origin_x +
            plate_width -
            side_pos
        ),
        'core_y_min': (
            -total_thickness /
            2.0 +
            bottom_shell
        ),
        'core_y_max': (
            total_thickness /
            2.0 -
            top_shell
        ),
        'gs_width': plate_width,
        'gs_depth': total_thickness,
        'top_layout': top_layout,
        'bottom_layout': bottom_layout,
        'pbl_web_height': pbl_height,
        'pbl_web_thickness': (
            pbl_thickness
        ),
        'pbl_height_divisions': (
            pbl_height_divisions
        ),
        'supports': support_result,
        'mesh': {
            'uhpc_seed_size': uhpc_seed,
            'shell_seed_size': shell_seed,
            'connector_seed_size': (
                connector_seed
            ),
            'pin_seed_size': pin_seed,
        },
        'unique_shell_sections': (
            unique_shell_sections
        ),
        'embedded_exclusion_policy': (
            EMBEDDED_EXCLUSION_POLICY
        ),
        'build_authority': (
            build_authority
        ),
        'general_geometry_ready': (
            general_ready
        ),
    }

    return derived


def case_signature(derived):
    payload = []

    def append_pair(name, value):
        payload.append(
            '%s=%s' % (
                name,
                text(value),
            )
        )

    append_pair(
        'case_name',
        derived[
            'case_name'
        ],
    )
    append_pair(
        'plate_length',
        derived[
            'plate_length'
        ],
    )
    append_pair(
        'plate_width',
        derived[
            'plate_width'
        ],
    )
    append_pair(
        'plate_total_thickness',
        derived[
            'plate_total_thickness'
        ],
    )
    append_pair(
        'core_width',
        derived[
            'core_width'
        ],
    )
    append_pair(
        'core_thickness',
        derived[
            'core_thickness'
        ],
    )
    append_pair(
        'top_layout',
        derived[
            'top_layout'
        ],
    )
    append_pair(
        'bottom_layout',
        derived[
            'bottom_layout'
        ],
    )
    append_pair(
        'supports',
        derived[
            'supports'
        ],
    )
    append_pair(
        'build_authority',
        derived[
            'build_authority'
        ],
    )

    digest = hashlib.sha256()
    digest.update(
        '\n'.join(
            payload
        ).encode(
            'ascii'
        )
    )

    return digest.hexdigest()


def source_locked_layout(
        rib_count,
        uniform_thickness,
        material_name='Q355'):

    return {
        'layout_mode': (
            LAYOUT_SOURCE_LOCKED
        ),
        'source_locked_rib_count': (
            int(rib_count)
        ),
        'source_locked_uniform_thickness': (
            float(
                uniform_thickness
            )
        ),
        'material_name': (
            material_name
        ),
        'thickness_mode': (
            THICKNESS_DIRECT
        ),
        'subplate_widths': None,
        'stiffener_positions': None,
        'direct_thicknesses': None,
        'target_b_over_t_ratios': None,
    }


def widths_and_ratios_layout(
        widths,
        ratios,
        material_name='Q355'):

    return {
        'layout_mode': (
            LAYOUT_SUBPLATE_WIDTHS
        ),
        'source_locked_rib_count': None,
        'source_locked_uniform_thickness': None,
        'material_name': material_name,
        'thickness_mode': (
            THICKNESS_TARGET_RATIO
        ),
        'subplate_widths': tuple(
            widths
        ),
        'stiffener_positions': None,
        'direct_thicknesses': None,
        'target_b_over_t_ratios': (
            tuple(
                ratios
            )
        ),
    }


def widths_and_thicknesses_layout(
        widths,
        thicknesses,
        material_name='Q355'):

    return {
        'layout_mode': (
            LAYOUT_SUBPLATE_WIDTHS
        ),
        'source_locked_rib_count': None,
        'source_locked_uniform_thickness': None,
        'material_name': material_name,
        'thickness_mode': (
            THICKNESS_DIRECT
        ),
        'subplate_widths': tuple(
            widths
        ),
        'stiffener_positions': None,
        'direct_thicknesses': tuple(
            thicknesses
        ),
        'target_b_over_t_ratios': None,
    }


def base_case():
    return {
        'identity': {
            'case_name': (
                'UNNAMED_UCFT_CASE'
            ),
            'unit_system': 'MM_N_S',
        },
        'geometry': {
            'plate_length': 3000.0,
            'plate_width': 1600.0,
            'plate_total_thickness': (
                50.0
            ),
        },
        'shell': {
            'side_shell_thickness_x_neg': (
                4.0
            ),
            'side_shell_thickness_x_pos': (
                4.0
            ),
            'top_shell_reference_thickness': (
                4.0
            ),
            'bottom_shell_reference_thickness': (
                4.0
            ),
            'top_subplates': None,
            'bottom_subplates': None,
        },
        'pbl': {
            'web_height': 41.0,
            'web_thickness': 4.0,
            'embedded_exclusion_policy': (
                EMBEDDED_EXCLUSION_POLICY
            ),
            'exclude_root_connected_nodes': (
                True
            ),
            'exclude_gs_end_tie_nodes': (
                True
            ),
            'exclude_other_kinematic_nodes': (
                True
            ),
        },
        'supports': {
            'station_mode': (
                SUPPORT_EXPLICIT_PER_SIDE
            ),
            'pin_z_left': (
                240.0,
                740.0,
                1240.0,
                1740.0,
                2240.0,
                2740.0,
            ),
            'pin_z_right': (
                250.0,
                750.0,
                1250.0,
                1750.0,
                2250.0,
                2750.0,
            ),
            'connector_z_left': (
                240.0,
                740.0,
                1240.0,
                1740.0,
                2240.0,
                2740.0,
            ),
            'connector_z_right': (
                260.0,
                760.0,
                1260.0,
                1760.0,
                2260.0,
                2760.0,
            ),
            'station_fractions': None,
            'pin_left_z_offset': 0.0,
            'pin_right_z_offset': 0.0,
            'connector_left_z_offset': (
                0.0
            ),
            'connector_right_z_offset': (
                0.0
            ),
            'pin_x_offset_from_plate_edge': (
                100.0
            ),
            'connector_x_inset_from_plate_edge': (
                20.0
            ),
        },
        'mesh': {
            'uhpc_seed_size': 50.0,
            'shell_seed_size': 50.0,
            'connector_seed_size': 10.0,
            'pin_seed_size': 10.0,
            'pbl_height_target_size': (
                10.25
            ),
            'pbl_height_minimum_divisions': (
                4
            ),
            'pbl_height_division_multiple': (
                1
            ),
        },
    }


def build_t120_reference_case():
    case = base_case()
    case[
        'identity'
    ][
        'case_name'
    ] = 'UCFT_T120_REFERENCE_REPLAY'

    case[
        'shell'
    ][
        'top_subplates'
    ] = source_locked_layout(
        25,
        4.0,
    )
    case[
        'shell'
    ][
        'bottom_subplates'
    ] = source_locked_layout(
        25,
        4.0,
    )

    return case


def build_six_subplate_reference_case():
    case = base_case()
    case[
        'identity'
    ][
        'case_name'
    ] = (
        'UCFT_1600_SIX_SUBPLATE_'
        'B_OVER_T_CONTROLLED'
    )

    widths = (
        80.0,
        360.0,
        360.0,
        360.0,
        360.0,
        80.0,
    )
    ratios = (
        20.0,
        90.0,
        90.0,
        90.0,
        90.0,
        20.0,
    )
    top_layout = widths_and_ratios_layout(
        widths,
        ratios,
    )
    bottom_layout = widths_and_ratios_layout(
        (
            260.0,
            360.0,
            360.0,
            360.0,
            260.0,
        ),
        (
            65.0,
            90.0,
            90.0,
            90.0,
            65.0,
        ),
    )
    case[
        'shell'
    ][
        'top_subplates'
    ] = copy.deepcopy(
        top_layout
    )
    case[
        'shell'
    ][
        'bottom_subplates'
    ] = copy.deepcopy(
        bottom_layout
    )

    return case


def build_width_1800_case():
    case = base_case()
    case[
        'identity'
    ][
        'case_name'
    ] = (
        'UCFT_1800_SIX_SUBPLATE_'
        'B_OVER_T_CONTROLLED'
    )
    case[
        'geometry'
    ][
        'plate_width'
    ] = 1800.0

    widths = (
        100.0,
        400.0,
        400.0,
        400.0,
        400.0,
        100.0,
    )
    ratios = (
        20.0,
        80.0,
        80.0,
        80.0,
        80.0,
        20.0,
    )
    top_layout = widths_and_ratios_layout(
        widths,
        ratios,
    )
    bottom_layout = widths_and_ratios_layout(
        (
            300.0,
            400.0,
            400.0,
            400.0,
            300.0,
        ),
        (
            60.0,
            80.0,
            80.0,
            80.0,
            60.0,
        ),
    )
    case[
        'shell'
    ][
        'top_subplates'
    ] = copy.deepcopy(
        top_layout
    )
    case[
        'shell'
    ][
        'bottom_subplates'
    ] = copy.deepcopy(
        bottom_layout
    )

    return case


def build_asymmetric_shell_case():
    case = base_case()
    case[
        'identity'
    ][
        'case_name'
    ] = (
        'UCFT_1600_ASYMMETRIC_'
        'TOP4_BOTTOM6'
    )

    widths = (
        80.0,
        360.0,
        360.0,
        360.0,
        360.0,
        80.0,
    )
    top_thicknesses = (
        4.0,
        4.0,
        4.0,
        4.0,
        4.0,
        4.0,
    )
    bottom_thicknesses = (
        6.0,
        6.0,
        6.0,
        6.0,
        6.0,
        6.0,
    )
    case[
        'shell'
    ][
        'top_subplates'
    ] = (
        widths_and_thicknesses_layout(
            widths,
            top_thicknesses,
        )
    )
    case[
        'shell'
    ][
        'bottom_subplates'
    ] = (
        widths_and_thicknesses_layout(
            (
                260.0,
                360.0,
                360.0,
                360.0,
                260.0,
            ),
            (
                6.0,
                6.0,
                6.0,
                6.0,
                6.0,
            ),
        )
    )
    case[
        'shell'
    ][
        'bottom_shell_reference_thickness'
    ] = 6.0
    case[
        'pbl'
    ][
        'web_height'
    ] = 39.0

    return case


def self_test():
    records = []

    reference = derive_case(
        build_t120_reference_case()
    )
    require(
        close(
            reference[
                'core_width'
            ],
            1592.0,
        ),
        'SELF_TEST_T120_CORE_WIDTH_FAILED',
    )
    require(
        close(
            reference[
                'core_thickness'
            ],
            42.0,
        ),
        'SELF_TEST_T120_CORE_THICKNESS_FAILED',
    )
    require(
        reference[
            'build_authority'
        ] ==
        REFERENCE_REPLAY_ONLY,
        'SELF_TEST_T120_AUTHORITY_FAILED',
    )
    require(
        reference[
            'supports'
        ][
            'pin_instance_count'
        ] == 12,
        'SELF_TEST_T120_PIN_COUNT_FAILED',
    )
    records.append(
        reference
    )

    six = derive_case(
        build_six_subplate_reference_case()
    )
    require(
        six[
            'build_authority'
        ] ==
        GENERAL_GEOMETRY_READY,
        'SELF_TEST_SIX_SUBPLATE_AUTHORITY_FAILED',
    )
    require(
        six[
            'top_layout'
        ][
            'stiffener_positions'
        ] == (
            -720.0,
            -360.0,
            0.0,
            360.0,
            720.0,
        ),
        'SELF_TEST_SIX_SUBPLATE_POSITIONS_FAILED',
    )

    for thickness in six[
            'top_layout'
        ][
            'thicknesses']:
        require(
            close(
                thickness,
                4.0,
            ),
            'SELF_TEST_SIX_SUBPLATE_THICKNESS_FAILED',
        )

    records.append(
        six
    )

    width_1800 = derive_case(
        build_width_1800_case()
    )
    require(
        close(
            width_1800[
                'core_width'
            ],
            1792.0,
        ),
        'SELF_TEST_1800_CORE_WIDTH_FAILED',
    )

    for thickness in width_1800[
            'top_layout'
        ][
            'thicknesses']:
        require(
            close(
                thickness,
                5.0,
            ),
            'SELF_TEST_1800_THICKNESS_FAILED',
        )

    require(
        close(
            width_1800[
                'supports'
            ][
                'pin_x_left'
            ],
            -1000.0,
        ),
        'SELF_TEST_1800_PIN_X_FAILED',
    )
    records.append(
        width_1800
    )

    asymmetric = derive_case(
        build_asymmetric_shell_case()
    )
    require(
        close(
            asymmetric[
                'core_thickness'
            ],
            40.0,
        ),
        'SELF_TEST_ASYMMETRIC_CORE_THICKNESS_FAILED',
    )
    require(
        asymmetric[
            'top_layout'
        ][
            'thicknesses'
        ][0] == 4.0,
        'SELF_TEST_ASYMMETRIC_TOP_FAILED',
    )
    require(
        asymmetric[
            'bottom_layout'
        ][
            'thicknesses'
        ][0] == 6.0,
        'SELF_TEST_ASYMMETRIC_BOTTOM_FAILED',
    )
    records.append(
        asymmetric
    )

    synthetic_connectivity = {
        1: (1, 2, 3, 4),
        2: (4, 5, 6, 7),
        3: (8, 9, 10, 11),
        4: (11, 12, 13, 14),
    }
    partition = (
        partition_elements_by_forbidden_nodes(
            synthetic_connectivity,
            (4, 11),
        )
    )
    require(
        partition[
            'embedded_elements'
        ] == tuple(),
        'SELF_TEST_EMBEDDED_PARTITION_FAILED',
    )
    require(
        partition[
            'excluded_elements'
        ] == (
            1,
            2,
            3,
            4,
        ),
        'SELF_TEST_EXCLUDED_PARTITION_FAILED',
    )

    return {
        'pass': True,
        'case_count': len(
            records
        ),
        'cases': tuple(
            records
        ),
        'embedded_policy_test': (
            partition
        ),
    }


if __name__ == '__main__':
    result = self_test()

    print(
        'UCFT_PARAMETER_CORE_SELF_TEST_BEGIN'
    )
    print(
        'MODULE_NAME=%s' %
        MODULE_NAME
    )
    print(
        'MODULE_REVISION=%d' %
        MODULE_REVISION
    )
    print(
        'CASE_COUNT=%d' %
        result[
            'case_count'
        ]
    )

    for derived in result[
            'cases']:
        print(
            'CASE_DERIVATION='
            'NAME:%s|B:%g|H:%g|L:%g|'
            'CORE_B:%g|CORE_H:%g|'
            'AUTHORITY:%s|SIGNATURE:%s' % (
                derived[
                    'case_name'
                ],
                derived[
                    'plate_width'
                ],
                derived[
                    'plate_total_thickness'
                ],
                derived[
                    'plate_length'
                ],
                derived[
                    'core_width'
                ],
                derived[
                    'core_thickness'
                ],
                derived[
                    'build_authority'
                ],
                case_signature(
                    derived
                ),
            )
        )

    print(
        'EMBEDDED_EXCLUSION_POLICY=%s' %
        EMBEDDED_EXCLUSION_POLICY
    )
    print(
        'UCFT_PARAMETER_CORE_SELF_TEST=PASS'
    )
    print(
        'SCRIPT_END=NORMAL'
    )

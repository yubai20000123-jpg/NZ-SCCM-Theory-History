# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
import os
import traceback


SCRIPT_NAME = (
    'UCFT_T120_PARAMETRIC_MINIMUM_V1_LOAD_BOUNDARY_'
    'AND_GS_TIE_FOCUSED_READ_ONLY_AUDIT_REV2.py'
)
SCRIPT_REVISION = 2
SCRIPT_BUILD_MARKER = (
    'UCFT_T120_R2_DOF_STATE_FLAGS_INTERNAL_SET_MEMBERSHIP_'
    'AND_GS_UHPC_TIE_DIRECTION_COMPARISON'
)

TARGET_MODEL_NAME = 'UCFT_T120_PARAMETRIC_MINIMUM_V1'
SOURCE_MODEL_NAME = 'UCFT_T120_GS_EXPLICIT'

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_CWD = (
    r'C:\03SCI\abaqus-UCFT test'
)

TARGET_BC_NAMES = (
    'BC_RP_FIX_ALL',
    'BC_RP_LOAD_GUIDE',
    'BC_RP_LOAD_U3',
)

SOURCE_RP_BC_NAMES = (
    'Disp-BC-7',
    'Disp-BC-8',
    'Disp-BC-9',
    'Disp-BC-10',
)

SOURCE_LEGACY_BC_NAMES = (
    'Disp-BC-1',
    'Disp-BC-2',
    'Disp-BC-3',
    'Disp-BC-4',
    'Disp-BC-5',
    'Disp-BC-6',
)

TARGET_GS_UHPC_TIES = (
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
)

SOURCE_GS_UHPC_TIES = (
    'TIE_LOAD_GS_NEGY_TO_UHPC_END-1',
    'TIE_LOAD_GS_POSY_TO_UHPC_END-1',
    'TIE_FIX_GS_NEGY_TO_UHPC_END-1',
    'TIE_FIX_GS_POSY_TO_UHPC_END-1',
)

TARGET_COUPLINGS = (
    'COUP_RP_LOAD_TO_GS_MIDLINE',
    'COUP_RP_FIX_TO_GS_MIDLINE',
)

SOURCE_COUPLINGS = (
    'COUP_RP_LOAD_TO_GS_MIDLINE',
    'COUP_RP_FIX_TO_GS_MIDLINE',
)

DOF_MEMBERS = (
    'u1',
    'u2',
    'u3',
    'ur1',
    'ur2',
    'ur3',
)

DOF_STATE_MEMBERS = (
    'u1State',
    'u2State',
    'u3State',
    'ur1State',
    'ur2State',
    'ur3State',
)

READ_FAILURES = []
REQUIRED_READ_FAILURES = []


try:
    TEXT_TYPE = unicode
except NameError:
    TEXT_TYPE = str


def text_value(value):
    try:
        if isinstance(value, TEXT_TYPE):
            return value.encode(
                'ascii',
                'backslashreplace'
            )
    except Exception:
        pass

    try:
        value_text = str(value)

        try:
            if isinstance(value_text, TEXT_TYPE):
                return value_text.encode(
                    'ascii',
                    'backslashreplace'
                )
        except Exception:
            pass

        return value_text
    except Exception:
        return '<UNPRINTABLE>'


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def normalized_path(path_value):
    return os.path.normcase(
        os.path.normpath(path_value)
    )


def native_sorted_keys(repository):
    keys = []

    for key in repository.keys():
        keys.append(key)

    keys.sort()
    return tuple(keys)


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
        len(model.predefinedFields),
    )


def protected_snapshot():
    model_names = native_sorted_keys(
        mdb.models
    )
    records = []

    for model_name in model_names:
        records.append(
            (
                model_name,
                repository_counts(
                    mdb.models[
                        model_name
                    ]
                ),
            )
        )

    return {
        'path': text_value(
            mdb.pathName
        ),
        'cwd': os.getcwd(),
        'models': model_names,
        'jobs': native_sorted_keys(
            mdb.jobs
        ),
        'records': tuple(records),
    }


def snapshots_equal(before, after):
    return (
        before['path'] ==
        after['path'] and
        normalized_path(
            before['cwd']
        ) ==
        normalized_path(
            after['cwd']
        ) and
        before['models'] ==
        after['models'] and
        before['jobs'] ==
        after['jobs'] and
        before['records'] ==
        after['records']
    )


def read_member(
        obj,
        member_name,
        context,
        required):

    try:
        return (
            True,
            getattr(
                obj,
                member_name
            ),
        )
    except Exception as exc:
        record = (
            context,
            member_name,
            type(exc).__name__,
            text_value(exc),
        )
        READ_FAILURES.append(record)

        if required:
            REQUIRED_READ_FAILURES.append(
                record
            )

        print(
            'FOCUSED_MEMBER_READ_FAILURE='
            'CONTEXT:%s|MEMBER:%s|'
            'EXCEPTION_TYPE:%s|MESSAGE:%s|'
            'REQUIRED:%s' % (
                context,
                member_name,
                type(exc).__name__,
                text_value(exc),
                yes_no(required),
            )
        )

        return (
            False,
            None,
        )


def region_tuple_text(region):
    if not isinstance(
            region,
            tuple):
        return (
            'TYPE:%s|VALUE:%s' % (
                type(region).__name__,
                text_value(region),
            )
        )

    values = []
    index = 0

    while index < len(region):
        values.append(
            '%d:%s:%s' % (
                index,
                type(
                    region[index]
                ).__name__,
                text_value(
                    region[index]
                ),
            )
        )
        index += 1

    return (
        'TYPE:tuple|LENGTH:%d|ITEMS:%s' % (
            len(region),
            ';'.join(values),
        )
    )


def state_record(
        model_label,
        model,
        step_name,
        bc_name,
        required):

    context = (
        '%s|%s|%s|%s' % (
            model_label,
            model.name,
            step_name,
            bc_name,
        )
    )

    if step_name not in native_sorted_keys(
            model.steps):
        print(
            'BC_STATE_RECORD='
            'MODEL_LABEL:%s|MODEL:%s|STEP:%s|'
            'BC:%s|STEP_PRESENT:NO' % (
                model_label,
                model.name,
                step_name,
                bc_name,
            )
        )
        if required:
            REQUIRED_READ_FAILURES.append(
                (
                    context,
                    'step',
                    'MISSING',
                    step_name,
                )
            )
        return None

    repository = model.steps[
        step_name
    ].boundaryConditionStates

    if bc_name not in native_sorted_keys(
            repository):
        print(
            'BC_STATE_RECORD='
            'MODEL_LABEL:%s|MODEL:%s|STEP:%s|'
            'BC:%s|STATE_PRESENT:NO' % (
                model_label,
                model.name,
                step_name,
                bc_name,
            )
        )
        if required:
            REQUIRED_READ_FAILURES.append(
                (
                    context,
                    'state',
                    'MISSING',
                    bc_name,
                )
            )
        return None

    state = repository[
        bc_name
    ]
    values = []

    for member_name in (
            ('status', 'amplitude') +
            DOF_MEMBERS +
            DOF_STATE_MEMBERS):
        ok, value = read_member(
            state,
            member_name,
            context,
            required,
        )

        if ok:
            values.append(
                '%s:%s' % (
                    member_name,
                    text_value(value),
                )
            )

    print(
        'BC_STATE_RECORD='
        'MODEL_LABEL:%s|MODEL:%s|STEP:%s|'
        'BC:%s|TYPE:%s|%s' % (
            model_label,
            model.name,
            step_name,
            bc_name,
            type(state).__name__,
            ';'.join(values),
        )
    )

    return state


def boundary_definition_record(
        model_label,
        model,
        bc_name,
        required):

    if bc_name not in native_sorted_keys(
            model.boundaryConditions):
        print(
            'BC_DEFINITION_RECORD='
            'MODEL_LABEL:%s|MODEL:%s|BC:%s|'
            'PRESENT:NO' % (
                model_label,
                model.name,
                bc_name,
            )
        )
        if required:
            REQUIRED_READ_FAILURES.append(
                (
                    model.name,
                    bc_name,
                    'MISSING',
                    'boundaryConditions',
                )
            )
        return

    bc = model.boundaryConditions[
        bc_name
    ]

    ok_region, region = read_member(
        bc,
        'region',
        (
            '%s|%s|%s' % (
                model_label,
                model.name,
                bc_name,
            )
        ),
        required,
    )
    ok_suppressed, suppressed = (
        read_member(
            bc,
            'suppressed',
            (
                '%s|%s|%s' % (
                    model_label,
                    model.name,
                    bc_name,
                )
            ),
            required,
        )
    )

    if ok_region:
        region_text = region_tuple_text(
            region
        )
    else:
        region_text = 'UNREADABLE'

    if ok_suppressed:
        suppressed_text = text_value(
            suppressed
        )
    else:
        suppressed_text = 'UNREADABLE'

    print(
        'BC_DEFINITION_RECORD='
        'MODEL_LABEL:%s|MODEL:%s|BC:%s|'
        'TYPE:%s|SUPPRESSED:%s|REGION:%s' % (
            model_label,
            model.name,
            bc_name,
            type(bc).__name__,
            suppressed_text,
            region_text,
        )
    )


def audit_bc_group(
        model_label,
        model,
        names,
        required):

    print(
        'BC_GROUP_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s|NAMES:%s' % (
            model_label,
            model.name,
            ';'.join(names),
        )
    )

    for bc_name in names:
        boundary_definition_record(
            model_label,
            model,
            bc_name,
            required,
        )
        state_record(
            model_label,
            model,
            'Initial',
            bc_name,
            required,
        )
        state_record(
            model_label,
            model,
            'Step-1',
            bc_name,
            required,
        )

    print(
        'BC_GROUP_END='
        'MODEL_LABEL:%s|MODEL:%s|NAMES:%s' % (
            model_label,
            model.name,
            ';'.join(names),
        )
    )


def object_count(
        obj,
        member_name,
        context):

    ok, value = read_member(
        obj,
        member_name,
        context,
        False,
    )

    if not ok:
        return -1

    try:
        return len(value)
    except Exception:
        return -1


def coordinate_bbox_from_nodes(
        node_sequence,
        context):

    if len(node_sequence) <= 0:
        return (
            'NONE',
            'NONE',
        )

    low = [
        None,
        None,
        None,
    ]
    high = [
        None,
        None,
        None,
    ]
    valid_count = 0

    for node in node_sequence:
        ok, coordinates = read_member(
            node,
            'coordinates',
            context,
            False,
        )

        if not ok:
            continue

        valid_count += 1
        axis = 0

        while axis < 3:
            value = float(
                coordinates[axis]
            )

            if (
                    low[axis] is None or
                    value < low[axis]):
                low[axis] = value

            if (
                    high[axis] is None or
                    value > high[axis]):
                high[axis] = value

            axis += 1

    if valid_count <= 0:
        return (
            'UNRESOLVED',
            'UNRESOLVED',
        )

    return (
        text_value(
            tuple(low)
        ),
        text_value(
            tuple(high)
        ),
    )


def audit_internal_set(
        model_label,
        model,
        set_name):

    assembly = model.rootAssembly
    repositories = (
        (
            'allInternalSets',
            assembly.allInternalSets,
        ),
        (
            'sets',
            assembly.sets,
        ),
        (
            'allSets',
            assembly.allSets,
        ),
    )
    matches = []

    for repository_name, repository in repositories:
        if set_name in native_sorted_keys(
                repository):
            matches.append(
                (
                    repository_name,
                    repository[
                        set_name
                    ],
                )
            )

    print(
        'INTERNAL_SET_RESOLUTION='
        'MODEL_LABEL:%s|MODEL:%s|SET:%s|'
        'MATCH_COUNT:%d|REPOSITORIES:%s' % (
            model_label,
            model.name,
            set_name,
            len(matches),
            ';'.join(
                tuple(
                    item[0]
                    for item in matches
                )
            ),
        )
    )

    if len(matches) <= 0:
        return

    repository_name, region = matches[0]
    context = (
        '%s|%s|%s|%s' % (
            model_label,
            model.name,
            repository_name,
            set_name,
        )
    )

    counts = []

    for member_name in (
            'vertices',
            'edges',
            'faces',
            'cells',
            'nodes',
            'elements',
            'referencePoints'):
        counts.append(
            '%s:%d' % (
                member_name.upper(),
                object_count(
                    region,
                    member_name,
                    context,
                ),
            )
        )

    ok_nodes, nodes = read_member(
        region,
        'nodes',
        context,
        False,
    )

    if ok_nodes:
        bbox_low, bbox_high = (
            coordinate_bbox_from_nodes(
                nodes,
                context,
            )
        )
    else:
        bbox_low = 'UNRESOLVED'
        bbox_high = 'UNRESOLVED'

    instance_names = []
    ok_instance_names, value = (
        read_member(
            region,
            'instanceNames',
            context,
            False,
        )
    )

    if ok_instance_names:
        for item in value:
            instance_names.append(
                text_value(item)
            )

    print(
        'INTERNAL_SET_MEMBERSHIP='
        'MODEL_LABEL:%s|MODEL:%s|SET:%s|'
        'REPOSITORY:%s|TYPE:%s|%s|'
        'INSTANCE_NAMES:%s|NODE_BBOX_LOW:%s|'
        'NODE_BBOX_HIGH:%s' % (
            model_label,
            model.name,
            set_name,
            repository_name,
            type(region).__name__,
            '|'.join(counts),
            ';'.join(
                instance_names
            ),
            bbox_low,
            bbox_high,
        )
    )


def tie_record(
        model_label,
        model,
        tie_name,
        required):

    if tie_name not in native_sorted_keys(
            model.constraints):
        print(
            'GS_UHPC_TIE_RECORD='
            'MODEL_LABEL:%s|MODEL:%s|TIE:%s|'
            'PRESENT:NO' % (
                model_label,
                model.name,
                tie_name,
            )
        )
        if required:
            REQUIRED_READ_FAILURES.append(
                (
                    model.name,
                    tie_name,
                    'MISSING',
                    'constraints',
                )
            )
        return None

    tie = model.constraints[
        tie_name
    ]
    context = (
        '%s|%s|%s' % (
            model_label,
            model.name,
            tie_name,
        )
    )
    values = []

    for member_name in (
            'suppressed',
            'master',
            'slave',
            'positionToleranceMethod',
            'positionTolerance',
            'adjust',
            'tieRotations',
            'thickness'):
        ok, value = read_member(
            tie,
            member_name,
            context,
            required,
        )

        if ok:
            values.append(
                '%s:%s' % (
                    member_name,
                    text_value(value),
                )
            )

    print(
        'GS_UHPC_TIE_RECORD='
        'MODEL_LABEL:%s|MODEL:%s|TIE:%s|'
        'TYPE:%s|%s' % (
            model_label,
            model.name,
            tie_name,
            type(tie).__name__,
            ';'.join(values),
        )
    )

    return tie


def audit_ties(
        model_label,
        model,
        names,
        required):

    print(
        'GS_UHPC_TIE_GROUP_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )

    for name in names:
        tie_record(
            model_label,
            model,
            name,
            required,
        )

    print(
        'GS_UHPC_TIE_GROUP_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )


def coupling_record(
        model_label,
        model,
        name,
        required):

    if name not in native_sorted_keys(
            model.constraints):
        print(
            'COUPLING_RECORD='
            'MODEL_LABEL:%s|MODEL:%s|NAME:%s|'
            'PRESENT:NO' % (
                model_label,
                model.name,
                name,
            )
        )
        if required:
            REQUIRED_READ_FAILURES.append(
                (
                    model.name,
                    name,
                    'MISSING',
                    'constraints',
                )
            )
        return

    coupling = model.constraints[
        name
    ]
    context = (
        '%s|%s|%s' % (
            model_label,
            model.name,
            name,
        )
    )
    values = []

    for member_name in (
            'suppressed',
            'controlPoint',
            'surface',
            'influenceRadius',
            'couplingType',
            'weightingMethod',
            'localCsys',
            'u1',
            'u2',
            'u3',
            'ur1',
            'ur2',
            'ur3'):
        ok, value = read_member(
            coupling,
            member_name,
            context,
            required,
        )

        if ok:
            values.append(
                '%s:%s' % (
                    member_name,
                    text_value(value),
                )
            )

    print(
        'COUPLING_RECORD='
        'MODEL_LABEL:%s|MODEL:%s|NAME:%s|'
        'TYPE:%s|%s' % (
            model_label,
            model.name,
            name,
            type(coupling).__name__,
            ';'.join(values),
        )
    )


def audit_couplings(
        model_label,
        model,
        names,
        required):

    for name in names:
        coupling_record(
            model_label,
            model,
            name,
            required,
        )


def output_state_record(
        model_label,
        model):

    step = model.steps[
        'Step-1'
    ]

    repositories = (
        (
            'fieldOutputRequestStates',
            step.fieldOutputRequestStates,
        ),
        (
            'historyOutputRequestStates',
            step.historyOutputRequestStates,
        ),
    )

    for repository_name, repository in repositories:
        for name in native_sorted_keys(
                repository):
            state = repository[
                name
            ]
            context = (
                '%s|%s|%s|%s' % (
                    model_label,
                    model.name,
                    repository_name,
                    name,
                )
            )
            values = []

            for member_name in (
                    'status',
                    'frequency',
                    'numIntervals',
                    'timeInterval',
                    'variables'):
                ok, value = read_member(
                    state,
                    member_name,
                    context,
                    False,
                )

                if ok:
                    values.append(
                        '%s:%s' % (
                            member_name,
                            text_value(value),
                        )
                    )

            print(
                'OUTPUT_STATE_RECORD='
                'MODEL_LABEL:%s|MODEL:%s|'
                'REPOSITORY:%s|NAME:%s|TYPE:%s|%s' % (
                    model_label,
                    model.name,
                    repository_name,
                    name,
                    type(state).__name__,
                    ';'.join(values),
                )
            )


def main():
    print(
        'UCFT_T120_PARAMETRIC_MINIMUM_V1_'
        'LOAD_BOUNDARY_AND_GS_TIE_FOCUSED_'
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
        'READ_ONLY_AUDIT=YES'
    )
    print(
        'MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'KEYWORDBLOCK_ACTION_AUTHORIZED=NO'
    )
    print(
        'JOB_ACTION_AUTHORIZED=NO'
    )
    print(
        'INPUT_FILE_WRITE_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )

    before = protected_snapshot()
    preflight_pass = False

    try:
        model_names = native_sorted_keys(
            mdb.models
        )
        exact_path = (
            normalized_path(
                text_value(
                    mdb.pathName
                )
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
                EXPECTED_CWD
            )
        )
        target_present = (
            TARGET_MODEL_NAME in
            model_names
        )
        source_present = (
            SOURCE_MODEL_NAME in
            model_names
        )

        preflight_pass = (
            exact_path and
            exact_cwd and
            target_present and
            source_present
        )

        print(
            'PREFLIGHT='
            'EXACT_CAE_PATH:%s|EXACT_CWD:%s|'
            'TARGET_PRESENT:%s|SOURCE_PRESENT:%s|'
            'PASS:%s' % (
                yes_no(exact_path),
                yes_no(exact_cwd),
                yes_no(target_present),
                yes_no(source_present),
                yes_no(preflight_pass),
            )
        )

        if preflight_pass:
            target = mdb.models[
                TARGET_MODEL_NAME
            ]
            source = mdb.models[
                SOURCE_MODEL_NAME
            ]

            print(
                'FOCUSED_RUNTIME_FINDING_FROM_REV1='
                'TARGET_MAIN_RP_LOAD_PATH_PRESENT:YES|'
                'TARGET_U3:+15|TARGET_AMPLITUDE:AMP_LOAD_U3|'
                'TARGET_TIME_PERIOD:5|'
                'TARGET_LOAD_REPOSITORY_COUNT:0'
            )
            print(
                'FOCUSED_RUNTIME_FINDING_FROM_REV1='
                'GS_UHPC_TIE_MASTER_SLAVE_DIRECTION_'
                'DIFFERS_FROM_SOURCE:YES'
            )

            audit_bc_group(
                'TARGET',
                target,
                TARGET_BC_NAMES,
                True,
            )
            audit_bc_group(
                'SOURCE_RP',
                source,
                SOURCE_RP_BC_NAMES,
                True,
            )
            audit_bc_group(
                'SOURCE_LEGACY_SET',
                source,
                SOURCE_LEGACY_BC_NAMES,
                False,
            )

            audit_internal_set(
                'SOURCE',
                source,
                '_PICKEDSET2613',
            )

            audit_ties(
                'TARGET',
                target,
                TARGET_GS_UHPC_TIES,
                True,
            )
            audit_ties(
                'SOURCE',
                source,
                SOURCE_GS_UHPC_TIES,
                True,
            )

            audit_couplings(
                'TARGET',
                target,
                TARGET_COUPLINGS,
                True,
            )
            audit_couplings(
                'SOURCE',
                source,
                SOURCE_COUPLINGS,
                True,
            )

            output_state_record(
                'TARGET',
                target,
            )
            output_state_record(
                'SOURCE',
                source,
            )

            print(
                'CONFIRMED_REV7_CORRECTION_CANDIDATE='
                'REVERSE_FOUR_TARGET_GS_UHPC_TIES_TO_'
                'UHPC_MASTER_GS_SLAVE'
            )
            print(
                'UNRESOLVED_REV7_CORRECTION_CANDIDATE='
                'DECIDE_SOURCE_INTERNAL_SET_'
                '_PICKEDSET2613_EQUIVALENT'
            )
            print(
                'UNRESOLVED_REV7_CORRECTION_CANDIDATE='
                'DECIDE_OUTPUT_REQUEST_ALIGNMENT'
            )
        else:
            print(
                'FOCUSED_AUDIT_EXECUTED=NO'
            )

    except Exception as exc:
        REQUIRED_READ_FAILURES.append(
            (
                'MAIN',
                'main',
                type(exc).__name__,
                text_value(exc),
            )
        )
        print(
            'UNEXPECTED_MAIN_EXCEPTION='
            'TYPE:%s|MESSAGE:%s' % (
                type(exc).__name__,
                text_value(exc),
            )
        )
        print(
            'ORIGINAL_TRACEBACK_BEGIN'
        )
        traceback.print_exc()
        print(
            'ORIGINAL_TRACEBACK_END'
        )

    finally:
        after = protected_snapshot()
        read_only_pass = snapshots_equal(
            before,
            after
        )
        capture_complete = (
            preflight_pass and
            read_only_pass and
            len(
                REQUIRED_READ_FAILURES
            ) == 0
        )

        print(
            'READ_ONLY_INVARIANTS='
            'PASS:%s|MODELS_UNCHANGED:%s|'
            'JOBS_UNCHANGED:%s|'
            'REPOSITORY_COUNTS_UNCHANGED:%s|'
            'MDB_PATH_UNCHANGED:%s|CWD_UNCHANGED:%s' % (
                yes_no(read_only_pass),
                yes_no(
                    before['models'] ==
                    after['models']
                ),
                yes_no(
                    before['jobs'] ==
                    after['jobs']
                ),
                yes_no(
                    before['records'] ==
                    after['records']
                ),
                yes_no(
                    before['path'] ==
                    after['path']
                ),
                yes_no(
                    normalized_path(
                        before['cwd']
                    ) ==
                    normalized_path(
                        after['cwd']
                    )
                ),
            )
        )
        print(
            'FOCUSED_MEMBER_READ_FAILURE_COUNT=%d' %
            len(READ_FAILURES)
        )
        print(
            'FOCUSED_REQUIRED_READ_FAILURE_COUNT=%d' %
            len(
                REQUIRED_READ_FAILURES
            )
        )
        print(
            'FOCUSED_STATE_AND_TIE_CAPTURE_COMPLETE=%s' %
            yes_no(
                capture_complete
            )
        )
        print(
            'MODEL_FAILURE_INFERRED_FROM_MEMBER_READ_FAILURES=NO'
        )
        print(
            'MODEL_MODIFICATION_AUTHORIZED_AFTER_THIS_AUDIT=NO'
        )
        print(
            'NEXT_STEP='
            'LOCK_REV7_SINGLE_CORRECTION_SCOPE_'
            'FROM_CONFIRMED_AND_RESOLVED_FINDINGS'
        )
        print(
            'SCRIPT_END=NORMAL'
        )


main()

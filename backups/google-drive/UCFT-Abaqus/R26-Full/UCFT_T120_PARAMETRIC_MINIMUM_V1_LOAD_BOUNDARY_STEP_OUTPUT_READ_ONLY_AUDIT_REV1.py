# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import mdb
import os
import traceback


SCRIPT_NAME = (
    'UCFT_T120_PARAMETRIC_MINIMUM_V1_LOAD_BOUNDARY_'
    'STEP_OUTPUT_READ_ONLY_AUDIT_REV1.py'
)
SCRIPT_REVISION = 1
SCRIPT_BUILD_MARKER = (
    'UCFT_T120_TARGET_ACTUAL_STEP_STATE_LOAD_BOUNDARY_'
    'AMPLITUDE_RP_COUPLING_OUTPUT_AND_SOURCE_COMPARISON_R1'
)

TARGET_MODEL_NAME = 'UCFT_T120_PARAMETRIC_MINIMUM_V1'
SOURCE_ANALYSIS_MODEL_NAME = 'UCFT_T120_GS_EXPLICIT'
SOURCE_NATIVE_MODEL_NAME = 'Buckle-Test-T120-0707'

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae'
)
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test'
)

FAILURES = []
CRITICAL_FAILURES = []
WARNINGS = []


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


def record_failure(
        stage,
        model_name,
        object_kind,
        object_name,
        member_name,
        exc,
        critical):

    record = (
        stage,
        model_name,
        object_kind,
        object_name,
        member_name,
        type(exc).__name__,
        text_value(exc),
    )
    FAILURES.append(record)

    if critical:
        CRITICAL_FAILURES.append(record)

    print(
        'MEMBER_READ_FAILURE='
        'STAGE:%s|MODEL:%s|OBJECT_KIND:%s|'
        'OBJECT:%s|MEMBER:%s|EXCEPTION_TYPE:%s|'
        'MESSAGE:%s|CRITICAL:%s' % (
            stage,
            model_name,
            object_kind,
            object_name,
            member_name,
            type(exc).__name__,
            text_value(exc),
            yes_no(critical),
        )
    )


def safe_member(
        obj,
        member_name,
        stage,
        model_name,
        object_kind,
        object_name,
        critical=False):

    try:
        return (
            True,
            getattr(
                obj,
                member_name
            ),
        )
    except Exception as exc:
        record_failure(
            stage,
            model_name,
            object_kind,
            object_name,
            member_name,
            exc,
            critical,
        )
        return (
            False,
            None,
        )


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
    job_names = native_sorted_keys(
        mdb.jobs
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
        'jobs': job_names,
        'records': tuple(records),
    }


def protected_snapshot_equal(
        before,
        after):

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


def sequence_summary(value):
    try:
        length = len(value)
    except Exception:
        return (
            'TYPE:%s|VALUE:%s' % (
                type(value).__name__,
                text_value(value),
            )
        )

    item_summaries = []
    index = 0

    while index < length:
        try:
            item = value[index]
            item_summaries.append(
                '%d:%s:%s' % (
                    index,
                    type(item).__name__,
                    text_value(item),
                )
            )
        except Exception as exc:
            item_summaries.append(
                '%d:READ_FAILED:%s' % (
                    index,
                    text_value(exc),
                )
            )

        index += 1

    return (
        'TYPE:%s|LENGTH:%d|ITEMS:%s' % (
            type(value).__name__,
            length,
            ';'.join(
                item_summaries
            ),
        )
    )


def region_summary(
        region,
        stage,
        model_name,
        object_kind,
        object_name):

    if isinstance(
            region,
            tuple):
        return sequence_summary(
            region
        )

    member_names = (
        'name',
        'vertices',
        'edges',
        'faces',
        'cells',
        'nodes',
        'elements',
        'referencePoints',
    )
    values = []

    for member_name in member_names:
        ok, value = safe_member(
            region,
            member_name,
            stage,
            model_name,
            object_kind,
            object_name,
            False,
        )

        if not ok:
            continue

        if member_name == 'name':
            values.append(
                'NAME:%s' %
                text_value(value)
            )
        else:
            try:
                count = len(value)
            except Exception:
                count = -1

            values.append(
                '%s:%d' % (
                    member_name.upper(),
                    count,
                )
            )

    if len(values) == 0:
        return (
            'TYPE:%s|VALUE:%s' % (
                type(region).__name__,
                text_value(region),
            )
        )

    return (
        'TYPE:%s|%s' % (
            type(region).__name__,
            '|'.join(values),
        )
    )


def print_members(
        prefix,
        obj,
        member_names,
        stage,
        model_name,
        object_kind,
        object_name,
        critical_members=()):

    values = []

    for member_name in member_names:
        ok, value = safe_member(
            obj,
            member_name,
            stage,
            model_name,
            object_kind,
            object_name,
            member_name in
            critical_members,
        )

        if ok:
            values.append(
                '%s:%s' % (
                    member_name,
                    text_value(value),
                )
            )

    print(
        '%s=%s' % (
            prefix,
            ';'.join(values),
        )
    )


def audit_environment():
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
            EXPECTED_WORKING_DIRECTORY
        )
    )

    target_present = (
        TARGET_MODEL_NAME in
        model_names
    )
    source_analysis_present = (
        SOURCE_ANALYSIS_MODEL_NAME in
        model_names
    )
    source_native_present = (
        SOURCE_NATIVE_MODEL_NAME in
        model_names
    )

    print(
        'ENVIRONMENT='
        'MDB_PATH:%s|EXPECTED_MDB_PATH:%s|'
        'EXACT_PATH_MATCH:%s|CWD:%s|'
        'EXPECTED_CWD:%s|EXACT_CWD_MATCH:%s|'
        'TARGET_PRESENT:%s|'
        'SOURCE_ANALYSIS_PRESENT:%s|'
        'SOURCE_NATIVE_PRESENT:%s|'
        'MODEL_NAMES:%s|JOB_NAMES:%s' % (
            text_value(
                mdb.pathName
            ),
            EXPECTED_CAE_PATH,
            yes_no(exact_path),
            os.getcwd(),
            EXPECTED_WORKING_DIRECTORY,
            yes_no(exact_cwd),
            yes_no(target_present),
            yes_no(
                source_analysis_present
            ),
            yes_no(
                source_native_present
            ),
            ';'.join(
                tuple(
                    text_value(name)
                    for name in
                    model_names
                )
            ),
            ';'.join(
                tuple(
                    text_value(name)
                    for name in
                    native_sorted_keys(
                        mdb.jobs
                    )
                )
            ),
        )
    )

    return (
        exact_path and
        exact_cwd and
        target_present
    )


def audit_repository_counts(
        model_label,
        model):

    print(
        'MODEL_REPOSITORY_COUNTS='
        'MODEL_LABEL:%s|MODEL:%s|'
        'PARTS:%d|MATERIALS:%d|SECTIONS:%d|'
        'INSTANCES:%d|ASSEMBLY_SETS:%d|'
        'ASSEMBLY_SURFACES:%d|REFERENCE_POINTS:%d|'
        'CONSTRAINTS:%d|INTERACTIONS:%d|'
        'INTERACTION_PROPERTIES:%d|'
        'BOUNDARY_CONDITIONS:%d|LOADS:%d|'
        'STEPS:%d|FIELD_OUTPUT_REQUESTS:%d|'
        'HISTORY_OUTPUT_REQUESTS:%d|'
        'AMPLITUDES:%d|PREDEFINED_FIELDS:%d' % (
            model_label,
            model.name,
            len(model.parts),
            len(model.materials),
            len(model.sections),
            len(
                model.rootAssembly.instances
            ),
            len(
                model.rootAssembly.sets
            ),
            len(
                model.rootAssembly.surfaces
            ),
            len(
                model.rootAssembly.referencePoints
            ),
            len(model.constraints),
            len(model.interactions),
            len(
                model.interactionProperties
            ),
            len(
                model.boundaryConditions
            ),
            len(model.loads),
            len(model.steps),
            len(
                model.fieldOutputRequests
            ),
            len(
                model.historyOutputRequests
            ),
            len(model.amplitudes),
            len(model.predefinedFields),
        )
    )


def audit_steps(
        model_label,
        model):

    print(
        'STEP_AUDIT_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )

    for step_name in native_sorted_keys(
            model.steps):
        step = model.steps[
            step_name
        ]

        print(
            'STEP_OBJECT='
            'MODEL_LABEL:%s|MODEL:%s|NAME:%s|TYPE:%s' % (
                model_label,
                model.name,
                step_name,
                type(step).__name__,
            )
        )
        print_members(
            'STEP_MEMBERS',
            step,
            (
                'previous',
                'nlgeom',
                'timePeriod',
                'improvedDtMethod',
                'scaleFactor',
                'massScaling',
                'description',
            ),
            'AUDIT_STEP',
            model.name,
            'STEP',
            step_name,
            (
                'previous',
            ),
        )

    print(
        'STEP_AUDIT_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )


def audit_amplitudes(
        model_label,
        model):

    print(
        'AMPLITUDE_AUDIT_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )

    for amplitude_name in (
            native_sorted_keys(
                model.amplitudes)):
        amplitude = model.amplitudes[
            amplitude_name
        ]

        print(
            'AMPLITUDE_OBJECT='
            'MODEL_LABEL:%s|MODEL:%s|NAME:%s|TYPE:%s' % (
                model_label,
                model.name,
                amplitude_name,
                type(amplitude).__name__,
            )
        )
        print_members(
            'AMPLITUDE_MEMBERS',
            amplitude,
            (
                'timeSpan',
                'data',
                'smooth',
                'definition',
                'value',
            ),
            'AUDIT_AMPLITUDE',
            model.name,
            'AMPLITUDE',
            amplitude_name,
            (),
        )

    print(
        'AMPLITUDE_AUDIT_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )


def audit_boundary_definitions(
        model_label,
        model):

    print(
        'BOUNDARY_DEFINITION_AUDIT_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )

    for bc_name in native_sorted_keys(
            model.boundaryConditions):
        bc = model.boundaryConditions[
            bc_name
        ]

        print(
            'BOUNDARY_DEFINITION='
            'MODEL_LABEL:%s|MODEL:%s|NAME:%s|TYPE:%s' % (
                model_label,
                model.name,
                bc_name,
                type(bc).__name__,
            )
        )
        print_members(
            'BOUNDARY_DEFINITION_MEMBERS',
            bc,
            (
                'suppressed',
                'distributionType',
                'localCsys',
                'fieldName',
                'buckleCase',
            ),
            'AUDIT_BOUNDARY_DEFINITION',
            model.name,
            'BOUNDARY_CONDITION',
            bc_name,
            (
                'suppressed',
            ),
        )

        ok, region = safe_member(
            bc,
            'region',
            'AUDIT_BOUNDARY_DEFINITION',
            model.name,
            'BOUNDARY_CONDITION',
            bc_name,
            True,
        )

        if ok:
            print(
                'BOUNDARY_REGION='
                'MODEL_LABEL:%s|MODEL:%s|NAME:%s|%s' % (
                    model_label,
                    model.name,
                    bc_name,
                    region_summary(
                        region,
                        'AUDIT_BOUNDARY_REGION',
                        model.name,
                        'BOUNDARY_CONDITION',
                        bc_name,
                    ),
                )
            )

    print(
        'BOUNDARY_DEFINITION_AUDIT_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )


def audit_step_state_repository(
        model_label,
        model,
        step_name,
        repository_member_name,
        object_kind,
        critical):

    step = model.steps[
        step_name
    ]

    ok, repository = safe_member(
        step,
        repository_member_name,
        'AUDIT_STEP_STATE_REPOSITORY',
        model.name,
        'STEP',
        step_name,
        critical,
    )

    if not ok:
        return

    keys = native_sorted_keys(
        repository
    )

    print(
        'STEP_STATE_REPOSITORY='
        'MODEL_LABEL:%s|MODEL:%s|STEP:%s|'
        'REPOSITORY:%s|COUNT:%d|NAMES:%s' % (
            model_label,
            model.name,
            step_name,
            repository_member_name,
            len(keys),
            ';'.join(
                tuple(
                    text_value(name)
                    for name in keys
                )
            ),
        )
    )

    for state_name in keys:
        state = repository[
            state_name
        ]

        print(
            'STEP_STATE_OBJECT='
            'MODEL_LABEL:%s|MODEL:%s|STEP:%s|'
            'REPOSITORY:%s|NAME:%s|TYPE:%s' % (
                model_label,
                model.name,
                step_name,
                repository_member_name,
                state_name,
                type(state).__name__,
            )
        )

        if object_kind == (
                'BOUNDARY_CONDITION_STATE'):
            members = (
                'status',
                'amplitude',
                'u1',
                'u2',
                'u3',
                'ur1',
                'ur2',
                'ur3',
                'v1',
                'v2',
                'v3',
                'vr1',
                'vr2',
                'vr3',
                'a1',
                'a2',
                'a3',
                'ar1',
                'ar2',
                'ar3',
                'fixed',
            )
        elif object_kind == (
                'LOAD_STATE'):
            members = (
                'status',
                'amplitude',
                'cf1',
                'cf2',
                'cf3',
                'm1',
                'm2',
                'm3',
                'magnitude',
                'comp1',
                'comp2',
                'comp3',
            )
        else:
            members = (
                'status',
                'frequency',
                'numIntervals',
                'timeInterval',
                'variables',
                'region',
            )

        print_members(
            'STEP_STATE_MEMBERS',
            state,
            members,
            'AUDIT_STEP_STATE',
            model.name,
            object_kind,
            state_name,
            (
                'status',
            ),
        )


def audit_step_states(
        model_label,
        model):

    print(
        'STEP_STATE_AUDIT_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )

    for step_name in native_sorted_keys(
            model.steps):
        audit_step_state_repository(
            model_label,
            model,
            step_name,
            'boundaryConditionStates',
            'BOUNDARY_CONDITION_STATE',
            True,
        )
        audit_step_state_repository(
            model_label,
            model,
            step_name,
            'loadStates',
            'LOAD_STATE',
            False,
        )

        for repository_name in (
                'fieldOutputRequestState',
                'fieldOutputRequestStates',
                'historyOutputRequestState',
                'historyOutputRequestStates'):
            audit_step_state_repository(
                model_label,
                model,
                step_name,
                repository_name,
                'OUTPUT_REQUEST_STATE',
                False,
            )

    print(
        'STEP_STATE_AUDIT_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )


def audit_load_definitions(
        model_label,
        model):

    print(
        'LOAD_DEFINITION_AUDIT_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s|COUNT:%d' % (
            model_label,
            model.name,
            len(model.loads),
        )
    )

    for load_name in native_sorted_keys(
            model.loads):
        load = model.loads[
            load_name
        ]

        print(
            'LOAD_DEFINITION='
            'MODEL_LABEL:%s|MODEL:%s|NAME:%s|TYPE:%s' % (
                model_label,
                model.name,
                load_name,
                type(load).__name__,
            )
        )
        print_members(
            'LOAD_DEFINITION_MEMBERS',
            load,
            (
                'suppressed',
                'distributionType',
                'localCsys',
                'field',
                'resultant',
            ),
            'AUDIT_LOAD_DEFINITION',
            model.name,
            'LOAD',
            load_name,
            (
                'suppressed',
            ),
        )

        ok, region = safe_member(
            load,
            'region',
            'AUDIT_LOAD_DEFINITION',
            model.name,
            'LOAD',
            load_name,
            False,
        )

        if ok:
            print(
                'LOAD_REGION='
                'MODEL_LABEL:%s|MODEL:%s|NAME:%s|%s' % (
                    model_label,
                    model.name,
                    load_name,
                    region_summary(
                        region,
                        'AUDIT_LOAD_REGION',
                        model.name,
                        'LOAD',
                        load_name,
                    ),
                )
            )

    print(
        'LOAD_DEFINITION_AUDIT_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )


def audit_reference_points(
        model_label,
        model):

    assembly = model.rootAssembly

    print(
        'REFERENCE_POINT_AUDIT_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s|'
        'REFERENCE_POINT_COUNT:%d' % (
            model_label,
            model.name,
            len(
                assembly.referencePoints
            ),
        )
    )

    for rp_id in native_sorted_keys(
            assembly.referencePoints):
        rp = assembly.referencePoints[
            rp_id
        ]

        print(
            'REFERENCE_POINT='
            'MODEL_LABEL:%s|MODEL:%s|ID:%s|TYPE:%s' % (
                model_label,
                model.name,
                text_value(rp_id),
                type(rp).__name__,
            )
        )
        print_members(
            'REFERENCE_POINT_MEMBERS',
            rp,
            (
                'point',
                'id',
                'instanceName',
            ),
            'AUDIT_REFERENCE_POINT',
            model.name,
            'REFERENCE_POINT',
            text_value(rp_id),
            (
                'point',
            ),
        )

    for set_name in native_sorted_keys(
            assembly.sets):
        if (
                'RP' not in
                text_value(
                    set_name
                ).upper()):
            continue

        region = assembly.sets[
            set_name
        ]

        print(
            'REFERENCE_POINT_SET='
            'MODEL_LABEL:%s|MODEL:%s|NAME:%s|%s' % (
                model_label,
                model.name,
                set_name,
                region_summary(
                    region,
                    'AUDIT_REFERENCE_POINT_SET',
                    model.name,
                    'ASSEMBLY_SET',
                    set_name,
                ),
            )
        )

        ok, reference_points = safe_member(
            region,
            'referencePoints',
            'AUDIT_REFERENCE_POINT_SET',
            model.name,
            'ASSEMBLY_SET',
            set_name,
            True,
        )

        if ok:
            index = 0

            while index < len(
                    reference_points):
                rp = reference_points[
                    index
                ]
                ok_point, point = safe_member(
                    rp,
                    'point',
                    'AUDIT_REFERENCE_POINT_SET',
                    model.name,
                    'REFERENCE_POINT',
                    set_name,
                    True,
                )

                if ok_point:
                    print(
                        'REFERENCE_POINT_SET_MEMBER='
                        'MODEL_LABEL:%s|MODEL:%s|'
                        'SET:%s|INDEX:%d|POINT:%s' % (
                            model_label,
                            model.name,
                            set_name,
                            index,
                            text_value(point),
                        )
                    )

                index += 1

    print(
        'REFERENCE_POINT_AUDIT_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )


def audit_selected_constraints(
        model_label,
        model):

    print(
        'CONSTRAINT_AUDIT_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s|COUNT:%d' % (
            model_label,
            model.name,
            len(model.constraints),
        )
    )

    for constraint_name in native_sorted_keys(
            model.constraints):
        upper_name = text_value(
            constraint_name
        ).upper()

        if not (
                'GS' in upper_name or
                'RP' in upper_name or
                'EMBED' in upper_name):
            continue

        constraint = model.constraints[
            constraint_name
        ]

        print(
            'CONSTRAINT_OBJECT='
            'MODEL_LABEL:%s|MODEL:%s|NAME:%s|TYPE:%s' % (
                model_label,
                model.name,
                constraint_name,
                type(constraint).__name__,
            )
        )
        print_members(
            'CONSTRAINT_MEMBERS',
            constraint,
            (
                'suppressed',
                'master',
                'slave',
                'main',
                'secondary',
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
                'ur3',
                'positionToleranceMethod',
                'positionTolerance',
                'adjust',
                'tieRotations',
                'thickness',
                'embeddedRegion',
                'hostRegion',
            ),
            'AUDIT_CONSTRAINT',
            model.name,
            'CONSTRAINT',
            constraint_name,
            (
                'suppressed',
            ),
        )

    print(
        'CONSTRAINT_AUDIT_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )


def audit_output_requests(
        model_label,
        model):

    print(
        'OUTPUT_REQUEST_AUDIT_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )

    repositories = (
        (
            'FIELD_OUTPUT_REQUEST',
            model.fieldOutputRequests,
        ),
        (
            'HISTORY_OUTPUT_REQUEST',
            model.historyOutputRequests,
        ),
    )

    for repository_label, repository in repositories:
        for request_name in native_sorted_keys(
                repository):
            request = repository[
                request_name
            ]

            print(
                'OUTPUT_REQUEST='
                'MODEL_LABEL:%s|MODEL:%s|'
                'REPOSITORY:%s|NAME:%s|TYPE:%s' % (
                    model_label,
                    model.name,
                    repository_label,
                    request_name,
                    type(request).__name__,
                )
            )
            print_members(
                'OUTPUT_REQUEST_MEMBERS',
                request,
                (
                    'suppressed',
                    'variables',
                    'frequency',
                    'numIntervals',
                    'timeInterval',
                    'region',
                    'position',
                    'sectionPoints',
                    'rebar',
                    'directions',
                ),
                'AUDIT_OUTPUT_REQUEST',
                model.name,
                repository_label,
                request_name,
                (
                    'suppressed',
                    'variables',
                ),
            )

    print(
        'OUTPUT_REQUEST_AUDIT_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )


def audit_target_contract(
        target):

    print(
        'TARGET_INTENDED_CONTRACT='
        'STEP:Step-1|TYPE:ExplicitDynamicsStep|'
        'TIME_PERIOD:5.0|AMPLITUDE:AMP_LOAD_U3|'
        'AMPLITUDE_DATA:(0,0);(5,1)|'
        'FIX_BC:BC_RP_FIX_ALL|'
        'GUIDE_BC:BC_RP_LOAD_GUIDE|'
        'DISPLACEMENT_BC:BC_RP_LOAD_U3|'
        'TARGET_U3:+15.0|'
        'LOAD_REPOSITORY_EXPECTED:0'
    )

    required_bc_names = (
        'BC_RP_FIX_ALL',
        'BC_RP_LOAD_GUIDE',
        'BC_RP_LOAD_U3',
    )
    required_amplitude_names = (
        'AMP_LOAD_U3',
    )
    required_constraint_names = (
        'COUP_RP_LOAD_TO_GS_MIDLINE',
        'COUP_RP_FIX_TO_GS_MIDLINE',
        'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
        'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
    )

    actual_bc_names = native_sorted_keys(
        target.boundaryConditions
    )
    actual_amplitude_names = (
        native_sorted_keys(
            target.amplitudes
        )
    )
    actual_constraint_names = (
        native_sorted_keys(
            target.constraints
        )
    )

    missing = []

    for name in required_bc_names:
        if name not in actual_bc_names:
            missing.append(
                'BC:%s' % name
            )

    for name in required_amplitude_names:
        if name not in actual_amplitude_names:
            missing.append(
                'AMPLITUDE:%s' % name
            )

    for name in required_constraint_names:
        if name not in actual_constraint_names:
            missing.append(
                'CONSTRAINT:%s' % name
            )

    repository_contract_pass = (
        len(target.boundaryConditions) == 3 and
        len(target.loads) == 0 and
        len(target.steps) == 2 and
        len(target.amplitudes) == 1 and
        len(missing) == 0
    )

    print(
        'TARGET_REPOSITORY_CONTRACT='
        'BC_COUNT:%d|LOAD_COUNT:%d|STEP_COUNT:%d|'
        'AMPLITUDE_COUNT:%d|MISSING:%s|PASS:%s' % (
            len(target.boundaryConditions),
            len(target.loads),
            len(target.steps),
            len(target.amplitudes),
            ';'.join(missing),
            yes_no(
                repository_contract_pass
            ),
        )
    )

    if not repository_contract_pass:
        WARNINGS.append(
            'TARGET_REPOSITORY_CONTRACT_FAILED'
        )

    print(
        'TARGET_LOAD_DIRECTION_GEOMETRIC_INTENT='
        'RP_LOAD_Z:-2.5|RP_FIX_Z:3002.5|'
        'FULL_U3:+15.0|'
        'INITIAL_RP_DISTANCE:3005.0|'
        'FINAL_RP_DISTANCE_IF_FIX_REMAINS:2990.0|'
        'DISTANCE_CHANGE:-15.0|'
        'NOMINAL_AXIAL_EFFECT:COMPRESSION'
    )

    print(
        'TARGET_SOURCE_KNOWN_DIFFERENCE='
        'SOURCE_T120_ANALYSIS_HAS_EXTRA_INITIAL_FULL_FIX_REGION:'
        '_PICKEDSET2613|'
        'TARGET_REV6_HAS_NO_EQUIVALENT_DIRECT_REGION_BC|'
        'PHYSICAL_NECESSITY_NOT_DECIDED_BY_REV6'
    )
    print(
        'TARGET_SOURCE_KNOWN_DIFFERENCE='
        'SOURCE_FIELD_OUTPUT_INTERVALS:200|'
        'TARGET_FIELD_OUTPUT_INTERVALS:100|'
        'SOURCE_HISTORY_TIME_INTERVAL:0.01|'
        'TARGET_HISTORY_NUM_INTERVALS:200'
    )


def audit_model(
        model_label,
        model):

    print(
        'MODEL_AUDIT_BEGIN='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )

    audit_repository_counts(
        model_label,
        model,
    )
    audit_steps(
        model_label,
        model,
    )
    audit_amplitudes(
        model_label,
        model,
    )
    audit_boundary_definitions(
        model_label,
        model,
    )
    audit_step_states(
        model_label,
        model,
    )
    audit_load_definitions(
        model_label,
        model,
    )
    audit_reference_points(
        model_label,
        model,
    )
    audit_selected_constraints(
        model_label,
        model,
    )
    audit_output_requests(
        model_label,
        model,
    )

    print(
        'MODEL_AUDIT_END='
        'MODEL_LABEL:%s|MODEL:%s' % (
            model_label,
            model.name,
        )
    )


def main():
    print(
        'UCFT_T120_PARAMETRIC_MINIMUM_V1_'
        'LOAD_BOUNDARY_STEP_OUTPUT_READ_ONLY_AUDIT_BEGIN'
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
        'MODEL_CREATION_AUTHORIZED=NO'
    )
    print(
        'MODEL_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'BOUNDARY_LOAD_STEP_OUTPUT_MODIFICATION_AUTHORIZED=NO'
    )
    print(
        'KEYWORDBLOCK_ACTION_AUTHORIZED=NO'
    )
    print(
        'JOB_ACTION_AUTHORIZED=NO'
    )
    print(
        'FILE_WRITE_AUTHORIZED=NO'
    )
    print(
        'MDB_SAVE_AUTHORIZED=NO'
    )
    print(
        'SINGLE_MEMBER_FAILURE_STOPS_SCRIPT=NO'
    )
    print(
        'TARGET_MODEL=%s' %
        TARGET_MODEL_NAME
    )
    print(
        'SOURCE_ANALYSIS_MODEL=%s' %
        SOURCE_ANALYSIS_MODEL_NAME
    )
    print(
        'SOURCE_NATIVE_MODEL=%s' %
        SOURCE_NATIVE_MODEL_NAME
    )

    before = protected_snapshot()
    preflight_pass = False

    try:
        preflight_pass = (
            audit_environment()
        )

        if not preflight_pass:
            print(
                'PREFLIGHT_PASS=NO'
            )
            print(
                'AUDIT_EXECUTION_SKIPPED=YES'
            )
        else:
            print(
                'PREFLIGHT_PASS=YES'
            )

            target = mdb.models[
                TARGET_MODEL_NAME
            ]
            audit_target_contract(
                target
            )
            audit_model(
                'TARGET',
                target,
            )

            if (
                    SOURCE_ANALYSIS_MODEL_NAME in
                    native_sorted_keys(
                        mdb.models
                    )):
                audit_model(
                    'SOURCE_ANALYSIS',
                    mdb.models[
                        SOURCE_ANALYSIS_MODEL_NAME
                    ],
                )
            else:
                WARNINGS.append(
                    'SOURCE_ANALYSIS_MODEL_MISSING'
                )
                print(
                    'SOURCE_ANALYSIS_COMPARISON_AVAILABLE=NO'
                )

            if (
                    SOURCE_NATIVE_MODEL_NAME in
                    native_sorted_keys(
                        mdb.models
                    )):
                audit_repository_counts(
                    'SOURCE_NATIVE',
                    mdb.models[
                        SOURCE_NATIVE_MODEL_NAME
                    ],
                )
            else:
                WARNINGS.append(
                    'SOURCE_NATIVE_MODEL_MISSING'
                )
                print(
                    'SOURCE_NATIVE_CONTEXT_AVAILABLE=NO'
                )

    except Exception as exc:
        CRITICAL_FAILURES.append(
            (
                'MAIN',
                TARGET_MODEL_NAME,
                'SCRIPT',
                SCRIPT_NAME,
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
        read_only_invariants = (
            protected_snapshot_equal(
                before,
                after
            )
        )

        print(
            'READ_ONLY_INVARIANTS='
            'PASS:%s|MODEL_NAMES_UNCHANGED:%s|'
            'JOB_NAMES_UNCHANGED:%s|'
            'REPOSITORY_COUNTS_UNCHANGED:%s|'
            'MDB_PATH_UNCHANGED:%s|'
            'CWD_UNCHANGED:%s' % (
                yes_no(
                    read_only_invariants
                ),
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

        audit_complete = (
            preflight_pass and
            read_only_invariants and
            len(
                CRITICAL_FAILURES
            ) == 0
        )

        print(
            'AUDIT_FAILURE_COUNT=%d' %
            len(FAILURES)
        )
        print(
            'AUDIT_CRITICAL_FAILURE_COUNT=%d' %
            len(
                CRITICAL_FAILURES
            )
        )
        print(
            'AUDIT_WARNING_COUNT=%d' %
            len(WARNINGS)
        )

        if len(WARNINGS) > 0:
            print(
                'AUDIT_WARNINGS=%s' %
                ';'.join(WARNINGS)
            )

        print(
            'LOAD_BOUNDARY_STEP_OUTPUT_STATE_CAPTURE_COMPLETE=%s' %
            yes_no(
                audit_complete
            )
        )
        print(
            'PHYSICAL_CORRECTNESS_DECIDED_BY_THIS_PROBE=NO'
        )
        print(
            'MODEL_MODIFICATION_AUTHORIZED_AFTER_THIS_PROBE=NO'
        )
        print(
            'NEXT_STEP='
            'REVIEW_TARGET_VS_SOURCE_STATE_DIFFERENCES_'
            'AND_LOCK_SINGLE_REV7_CORRECTION_SCOPE'
        )
        print(
            'SCRIPT_END=NORMAL'
        )


main()

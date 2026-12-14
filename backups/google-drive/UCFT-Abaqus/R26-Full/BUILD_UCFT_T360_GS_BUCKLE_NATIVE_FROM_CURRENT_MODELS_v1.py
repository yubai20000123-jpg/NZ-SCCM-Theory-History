# -*- coding: mbcs -*-
"""
BUILD_UCFT_T360_GS_BUCKLE_NATIVE_FROM_CURRENT_MODELS_v1.py

Native Abaqus/CAE reconstruction of the T360 GS linear-buckling model.

The script works only with Models already present in the currently opened
GS_boundary.cae. It does not import an input file and does not open another CAE.

Native evidence sources
-----------------------
Body / T360 mesh / body relations / Buckle step:
    Buckle-Test-T120-360-0707

GS end plate / GS member labels / source section:
    UCFT_T120_GS_RIKS

Created objects
---------------
Model:
    UCFT_T360_GS_BUCKLE

Model-based Job:
    Job_UCFT_T360_GS_BUCKLE

Construction strategy
---------------------
1. Copy the current T360 Buckle Model natively with objectToCopy.
2. Remove the obsolete DB / DB-Jiao / RP1 / RP2 end-bearing system.
3. Remove all zero-mesh historical Assembly Instances and their unused Parts.
4. Copy GS_SHELL_PART_V23 natively from the current GS Riks Model.
5. Create GS_LOAD-1 and GS_FIX-1 with the audited placement.
6. Rebuild GS tie bands and midline node Sets from source member labels.
7. Create the two GS Reference Points, four GS-UHPC Ties, and two Couplings.
8. Rebuild the three active Buckle boundary conditions and the unit CF3 load.
9. Modify output requests natively, then synchronize KeywordBlock exactly once.
10. Perform only the unavoidable final KeywordBlock edits:
      - remove NFORC from active output-variable lines;
      - guarantee one literal RP_LOAD_GS, DOF3, unit *Cload;
      - insert *Node File, U.
11. Create a model-based Job without submitting it.

Safety
------
- No openMdb.
- No save or saveAs.
- No Data Check.
- No analysis submission.
- No overwrite of an existing target Model or Job.
- On failure, rollback is limited to the target Model and target Job created
  during the current run.
- No Model edits occur after keywordBlock.synchVersions().
"""

from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *

import datetime
import hashlib
import math
import os
import re
import sys
import traceback


# =============================================================================
# 0. Locked configuration
# =============================================================================

ROOT_DIR = r'C:\03SCI\abaqus-UCFT test'
OUTPUT_DIR = os.path.join(ROOT_DIR, 'new temp')

BODY_SOURCE_MODEL = 'Buckle-Test-T120-360-0707'
GS_SOURCE_MODEL = 'UCFT_T120_GS_RIKS'

TARGET_MODEL_NAME = 'UCFT_T360_GS_BUCKLE'
TARGET_JOB_NAME = 'Job_UCFT_T360_GS_BUCKLE'

GS_PART_NAME = 'GS_SHELL_PART_V23'
GS_LOAD_INSTANCE = 'GS_LOAD-1'
GS_FIX_INSTANCE = 'GS_FIX-1'

RP_LOAD_SET = 'RP_LOAD_GS'
RP_FIX_SET = 'RP_FIX_GS'

STEP_NAME = 'Step-1'
UNIT_LOAD_NAME = 'LOAD_RP_LOAD_GS_UNIT_CF3'

N_CPUS = 1
MEMORY_PERCENT = 90

EXPECTED_PART_MESH = {
    'CORE_UHPC': {
        'candidate_names': ['c-c', 'C-C'],
        'nodes': 10065,
        'elements': 7680,
        'element_types': {'C3D8R': 7680},
    },
    'STEEL_SHELL_T360': {
        'candidate_names': ['c-s-shell', 'C-S-SHELL'],
        'nodes': 6200,
        'elements': 6100,
        'element_types': {'S4R': 6100},
    },
    'PART_25': {
        'candidate_names': ['Part-25', 'PART-25'],
        'nodes': 828,
        'elements': 448,
        'element_types': {'C3D8R': 448},
    },
    'PART_27': {
        'candidate_names': ['Part-27', 'PART-27'],
        'nodes': 513,
        'elements': 360,
        'element_types': {'C3D8R': 360},
    },
    'GS_END_PLATE': {
        'candidate_names': [GS_PART_NAME],
        'nodes': 2313,
        'elements': 2048,
        'element_types': {'S4R': 2048},
    },
}

EXPECTED_ACTIVE_INSTANCE_DISTRIBUTION = {
    'CORE_UHPC': 1,
    'STEEL_SHELL_T360': 1,
    'PART_25': 12,
    'PART_27': 12,
    'GS_END_PLATE': 2,
}

EXPECTED_GS_BBOX = {
    GS_LOAD_INSTANCE: {
        'xmin': -800.00001,
        'xmax': 800.00001,
        'ymin': -25.00002,
        'ymax': 25.00002,
        'zmin': -2.50001,
        'zmax': -2.49999,
    },
    GS_FIX_INSTANCE: {
        'xmin': -800.00001,
        'xmax': 800.00001,
        'ymin': -25.00002,
        'ymax': 25.00002,
        'zmin': 3002.49999,
        'zmax': 3002.50001,
    },
}

EXPECTED_RP_COORDINATES = {
    RP_LOAD_SET: (0.0, 0.0, -2.5),
    RP_FIX_SET: (0.0, 0.0, 3002.5),
}

GS_TIE_SURFACE_SOURCE = {
    'GS_LOAD_TIE_BAND_NEGY_SURF': GS_LOAD_INSTANCE,
    'GS_LOAD_TIE_BAND_POSY_SURF': GS_LOAD_INSTANCE,
    'GS_FIX_TIE_BAND_NEGY_SURF': GS_FIX_INSTANCE,
    'GS_FIX_TIE_BAND_POSY_SURF': GS_FIX_INSTANCE,
}

GS_MIDLINE_SOURCE = {
    'GS_LOAD_MIDLINE_NODE_SURF': GS_LOAD_INSTANCE,
    'GS_FIX_MIDLINE_NODE_SURF': GS_FIX_INSTANCE,
}

GS_TIE_DEFINITIONS = [
    (
        'TIE_LOAD_GS_NEGY_TO_UHPC_END',
        'CP-5-c-c-3',
        'GS_LOAD_TIE_BAND_NEGY_SURF',
    ),
    (
        'TIE_LOAD_GS_POSY_TO_UHPC_END',
        'CP-5-c-c-3',
        'GS_LOAD_TIE_BAND_POSY_SURF',
    ),
    (
        'TIE_FIX_GS_NEGY_TO_UHPC_END',
        'CP-6-c-c-3',
        'GS_FIX_TIE_BAND_NEGY_SURF',
    ),
    (
        'TIE_FIX_GS_POSY_TO_UHPC_END',
        'CP-6-c-c-3',
        'GS_FIX_TIE_BAND_POSY_SURF',
    ),
]

OLD_END_CONSTRAINTS = [
    'Constraint-DS-1',
    'Constraint-DS-2',
    'Constraint-RP1',
    'Constraint-RP2',
]

OLD_END_INSTANCE_NAMES = [
    'DB-1',
    'DB-2',
    'DB-Jiao-1',
    'DB-Jiao-2',
]

OLD_END_PART_NAMES = [
    'DB',
    'DB-Jiao',
]

OLD_END_ASSEMBLY_SURFACES = [
    'CP-5-DB-1',
    'CP-6-DB-2',
    'CP-43-DB-1',
    'CP-43-DB-Jiao-2',
    'CP-44-DB-2',
    'CP-44-DB-Jiao-1',
]

OLD_END_ASSEMBLY_SETS = [
    'RP1',
    'RP2',
]

OBSOLETE_INTERNAL_SETS = [
    '_PickedSet2094',
    '_PickedSet2489',
    '_PickedSet3014',
]

BODY_PART_CANONICAL_KEYS = [
    'CORE_UHPC',
    'STEEL_SHELL_T360',
    'PART_25',
    'PART_27',
]

EXPECTED_CONTACT_IDS = list(range(45, 57))

EXPECTED_COUNTS = {
    'parts': 5,
    'active_instances': 28,
    'zero_mesh_instances': 0,
    'constraints': 47,
    'interactions': 12,
    'interaction_properties': 2,
    'boundary_conditions': 3,
    'loads': 1,
    'non_initial_steps': 1,
}

FORBIDDEN_FINAL_MARKERS = [
    '*IMPERFECTION',
    '*DYNAMIC, EXPLICIT',
    '*STATIC, RIKS',
    '*STATIC',
    '*FIXED MASS SCALING',
    '*VARIABLE MASS SCALING',
    'TIEDSTATUS',
    'TIEADJUST',
    'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
    'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
]

GS_GENERAL_STIFFNESS_FALLBACK = (
    1.030000e6, 0.0, 1.030000e6, 0.0, 0.0, 3.961500e5, 0.0, 0.0,
    0.0, 2.145833, 0.0, 0.0, 0.0, 0.0, 2.145833e12, 0.0,
    0.0, 0.0, 0.0, 0.0, 1.650625,
)
GS_GENERAL_DENSITY_FALLBACK = 3.925000e-8

FORENSIC_STAGE_D_CLOSURE_ZIP_SHA256 = (
    'AC7070780C6DDB211B6989D7AA89F5649B54A269D1C9F3368F9BE9FCDAA64C24'
)


# =============================================================================
# 1. General compatibility helpers
# =============================================================================

try:
    string_types = (basestring,)
except NameError:
    string_types = (str,)


def now_stamp():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S')


def safe_str(value):
    try:
        return str(value)
    except Exception:
        try:
            return repr(value)
        except Exception:
            return '<unprintable>'


def safe_getattr(obj, name, default=None):
    try:
        return getattr(obj, name)
    except Exception:
        return default


def repo_keys(repository):
    try:
        return list(repository.keys())
    except Exception:
        return []


def safe_len(value):
    try:
        return len(value)
    except Exception:
        return 0


def ensure_dir(path):
    if not os.path.isdir(path):
        os.makedirs(path)


def progress(message):
    print(
        '[%s][NATIVE BUILD] %s'
        % (
            datetime.datetime.now().strftime('%H:%M:%S'),
            message,
        )
    )


def write_new_text(path, text):
    if os.path.exists(path):
        raise RuntimeError(
            'Refusing to overwrite existing audit file: %s' % path
        )

    with open(path, 'wb') as stream:
        if sys.version_info[0] < 3:
            stream.write(text)
        else:
            stream.write(text.encode('utf-8'))


def sha256_file(path):
    digest = hashlib.sha256()

    with open(path, 'rb') as stream:
        while True:
            chunk = stream.read(1024 * 1024)

            if not chunk:
                break

            digest.update(chunk)

    return digest.hexdigest().upper()


def append_unique(sequence, value):
    if value not in sequence:
        sequence.append(value)


def explicit_all(values):
    for value in values:
        if not value:
            return False

    return True


def explicit_total(values):
    result = 0

    for value in values:
        result += value

    return result


def canonical_part_key(name):
    compact = re.sub(
        r'[^A-Z0-9]+',
        '',
        safe_str(name).upper(),
    )

    mapping = {
        'CC': 'CORE_UHPC',
        'CSSHELL': 'STEEL_SHELL_T360',
        'PART25': 'PART_25',
        'PART27': 'PART_27',
        'GSSHELLPARTV23': 'GS_END_PLATE',
    }

    return mapping.get(compact, 'OTHER:' + safe_str(name))


def find_repository_name(repository, candidates):
    names = repo_keys(repository)

    for candidate in candidates:
        for name in names:
            if safe_str(name).upper() == safe_str(candidate).upper():
                return name

    return None


def coordinates(obj):
    value = safe_getattr(obj, 'coordinates', None)

    if value is not None:
        try:
            return (
                float(value[0]),
                float(value[1]),
                float(value[2]),
            )
        except Exception:
            pass

    value = safe_getattr(obj, 'point', None)

    if value is not None:
        try:
            return (
                float(value[0]),
                float(value[1]),
                float(value[2]),
            )
        except Exception:
            pass

    value = safe_getattr(obj, 'pointOn', None)

    if value is not None:
        try:
            if len(value) == 3:
                return (
                    float(value[0]),
                    float(value[1]),
                    float(value[2]),
                )
        except Exception:
            pass

        try:
            return (
                float(value[0][0]),
                float(value[0][1]),
                float(value[0][2]),
            )
        except Exception:
            pass

    return None


def object_bbox(obj):
    points = []

    for attr_name in ['nodes', 'vertices']:
        members = safe_getattr(obj, attr_name, None)

        if members is None:
            continue

        try:
            for member in members:
                point = coordinates(member)

                if point is not None:
                    points.append(point)
        except Exception:
            pass

        if points:
            break

    if not points:
        return None

    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    zs = [point[2] for point in points]

    return {
        'xmin': min(xs),
        'xmax': max(xs),
        'ymin': min(ys),
        'ymax': max(ys),
        'zmin': min(zs),
        'zmax': max(zs),
    }


def bbox_within(actual, limits):
    if actual is None:
        return False

    for key in limits:
        if key.endswith('min'):
            if actual[key] < limits[key]:
                return False
        elif key.endswith('max'):
            if actual[key] > limits[key]:
                return False

    return True


def element_type_counts(elements):
    counts = {}

    try:
        for element in elements:
            element_type = safe_str(
                safe_getattr(element, 'type', 'UNKNOWN')
            )
            counts[element_type] = counts.get(element_type, 0) + 1
    except Exception:
        pass

    return counts


def member_labels(members):
    result = []

    try:
        for member in members:
            label = safe_getattr(member, 'label', None)

            if label is not None:
                result.append(int(label))
    except Exception:
        pass

    result.sort()

    return result


def sequence_from_labels(member_array, labels):
    labels_tuple = tuple(labels)
    method = safe_getattr(member_array, 'sequenceFromLabels', None)

    if method is not None:
        try:
            return method(labels=labels_tuple)
        except Exception:
            pass

        try:
            return method(labels_tuple)
        except Exception:
            pass

    wanted = set(labels)
    selected = []

    for member in member_array:
        label = safe_getattr(member, 'label', None)

        if label in wanted:
            selected.append(member)

    return tuple(selected)


def relation_region_name(region):
    if region is None:
        return None

    value = safe_getattr(region, 'name', None)

    if value:
        return safe_str(value)

    text = safe_str(region)
    match = re.search(r"\('([^']+)'", text)

    if match:
        return match.group(1)

    return None


def extract_cp_id(name):
    match = re.search(r'CP-(\d+)', safe_str(name), re.I)

    if not match:
        return None

    try:
        return int(match.group(1))
    except Exception:
        return None


def model_counts(model):
    assembly = model.rootAssembly
    active_instances = 0
    zero_mesh_instances = 0

    for name in repo_keys(assembly.instances):
        instance = assembly.instances[name]

        if (
            safe_len(safe_getattr(instance, 'nodes', [])) > 0
            or safe_len(safe_getattr(instance, 'elements', [])) > 0
        ):
            active_instances += 1
        else:
            zero_mesh_instances += 1

    non_initial_steps = 0

    for name in repo_keys(model.steps):
        if safe_str(name).upper() != 'INITIAL':
            non_initial_steps += 1

    return {
        'parts': safe_len(repo_keys(model.parts)),
        'instances_repository': safe_len(repo_keys(assembly.instances)),
        'active_instances': active_instances,
        'zero_mesh_instances': zero_mesh_instances,
        'constraints': safe_len(repo_keys(model.constraints)),
        'interactions': safe_len(repo_keys(model.interactions)),
        'interaction_properties': safe_len(
            repo_keys(model.interactionProperties)
        ),
        'boundary_conditions': safe_len(
            repo_keys(model.boundaryConditions)
        ),
        'loads': safe_len(repo_keys(model.loads)),
        'materials': safe_len(repo_keys(model.materials)),
        'sections': safe_len(repo_keys(model.sections)),
        'assembly_sets': safe_len(repo_keys(assembly.sets)),
        'assembly_surfaces': safe_len(repo_keys(assembly.surfaces)),
        'non_initial_steps': non_initial_steps,
        'field_outputs': safe_len(repo_keys(model.fieldOutputRequests)),
        'history_outputs': safe_len(repo_keys(model.historyOutputRequests)),
    }


# =============================================================================
# 2. Transaction and source-model validation
# =============================================================================

def validate_current_cae_and_sources():
    errors = []
    data = {
        'current_cae_path': safe_str(safe_getattr(mdb, 'pathName', '')),
        'model_names': sorted(repo_keys(mdb.models)),
        'job_names': sorted(repo_keys(mdb.jobs)),
    }

    current_path = os.path.normcase(
        os.path.abspath(data['current_cae_path'])
    )
    expected_path = os.path.normcase(
        os.path.abspath(
            os.path.join(ROOT_DIR, 'GS_boundary.cae')
        )
    )

    if current_path != expected_path:
        errors.append(
            'Current CAE path is %s; expected %s.'
            % (
                data['current_cae_path'],
                os.path.join(ROOT_DIR, 'GS_boundary.cae'),
            )
        )

    for source_name in [BODY_SOURCE_MODEL, GS_SOURCE_MODEL]:
        if source_name not in repo_keys(mdb.models):
            errors.append(
                'Required current-CAE source Model is missing: %s'
                % source_name
            )

    if TARGET_MODEL_NAME in repo_keys(mdb.models):
        errors.append(
            'Target Model already exists; no overwrite is allowed: %s'
            % TARGET_MODEL_NAME
        )

    if TARGET_JOB_NAME in repo_keys(mdb.jobs):
        errors.append(
            'Target Job already exists; no overwrite is allowed: %s'
            % TARGET_JOB_NAME
        )

    if errors:
        return {
            'pass': False,
            'errors': errors,
            'data': data,
        }

    body_model = mdb.models[BODY_SOURCE_MODEL]
    gs_model = mdb.models[GS_SOURCE_MODEL]

    body_step_names = [
        name for name in repo_keys(body_model.steps)
        if safe_str(name).upper() != 'INITIAL'
    ]

    if body_step_names != [STEP_NAME]:
        errors.append(
            'Body source non-Initial steps=%s; expected [%s].'
            % (
                safe_str(body_step_names),
                STEP_NAME,
            )
        )
    else:
        body_step = body_model.steps[STEP_NAME]

        if safe_str(
            safe_getattr(body_step, 'procedureType', '')
        ).upper() != 'BUCKLE':
            errors.append(
                'Body source Step-1 is not BUCKLE.'
            )

        if int(safe_getattr(body_step, 'numEigen', -1)) != 10:
            errors.append(
                'Body source numEigen=%s; expected 10.'
                % safe_str(safe_getattr(body_step, 'numEigen', None))
            )

    gs_part_name = find_repository_name(
        gs_model.parts,
        [GS_PART_NAME],
    )

    if gs_part_name is None:
        errors.append(
            'GS source Part is missing: %s' % GS_PART_NAME
        )
    else:
        gs_part = gs_model.parts[gs_part_name]

        if safe_len(gs_part.nodes) != 2313:
            errors.append(
                'GS source Part node count=%d; expected 2313.'
                % safe_len(gs_part.nodes)
            )

        if safe_len(gs_part.elements) != 2048:
            errors.append(
                'GS source Part element count=%d; expected 2048.'
                % safe_len(gs_part.elements)
            )

    source_assembly = gs_model.rootAssembly

    for region_name in GS_TIE_SURFACE_SOURCE:
        if region_name not in repo_keys(source_assembly.surfaces):
            errors.append(
                'GS source assembly Surface missing: %s'
                % region_name
            )

    for region_name in GS_MIDLINE_SOURCE:
        if (
            region_name not in repo_keys(source_assembly.sets)
            and region_name not in repo_keys(source_assembly.surfaces)
        ):
            errors.append(
                'GS source midline node region missing: %s'
                % region_name
            )

    data['body_source_counts'] = model_counts(body_model)
    data['gs_source_counts'] = model_counts(gs_model)

    return {
        'pass': not errors,
        'errors': errors,
        'data': data,
    }


def rollback_current_run(created_model, created_job, actions):
    if created_job and TARGET_JOB_NAME in repo_keys(mdb.jobs):
        try:
            del mdb.jobs[TARGET_JOB_NAME]
            actions.append(
                'Deleted current-run Job %s.' % TARGET_JOB_NAME
            )
        except Exception as exc:
            actions.append(
                'Could not delete current-run Job %s: %s'
                % (
                    TARGET_JOB_NAME,
                    safe_str(exc),
                )
            )

    if created_model and TARGET_MODEL_NAME in repo_keys(mdb.models):
        try:
            del mdb.models[TARGET_MODEL_NAME]
            actions.append(
                'Deleted current-run Model %s.' % TARGET_MODEL_NAME
            )
        except Exception as exc:
            actions.append(
                'Could not delete current-run Model %s: %s'
                % (
                    TARGET_MODEL_NAME,
                    safe_str(exc),
                )
            )


# =============================================================================
# 3. Native body-copy cleanup
# =============================================================================

def delete_repository_items(repository, names, operation_log, label):
    for name in names:
        if name not in repo_keys(repository):
            continue

        del repository[name]
        operation_log.append(
            'Deleted %s: %s' % (label, name)
        )


def delete_old_end_interactions(model, operation_log):
    delete_names = []

    for name in repo_keys(model.interactions):
        cp_id = extract_cp_id(name)

        if cp_id in [5, 6, 43, 44]:
            delete_names.append(name)

    delete_repository_items(
        model.interactions,
        delete_names,
        operation_log,
        'old-end Interaction',
    )


def delete_all_loads(model, operation_log):
    delete_repository_items(
        model.loads,
        list(repo_keys(model.loads)),
        operation_log,
        'old Load',
    )


def retain_only_body_bc4(model, operation_log):
    delete_names = []

    for name in repo_keys(model.boundaryConditions):
        if safe_str(name).upper() != 'BC-4':
            delete_names.append(name)

    delete_repository_items(
        model.boundaryConditions,
        delete_names,
        operation_log,
        'obsolete BoundaryCondition',
    )

    if 'BC-4' not in repo_keys(model.boundaryConditions):
        raise RuntimeError(
            'Body source BC-4 was not retained.'
        )

    bc4 = model.boundaryConditions['BC-4']

    if safe_getattr(bc4, 'suppressed', False):
        try:
            bc4.resume()
            operation_log.append('Resumed retained BC-4.')
        except Exception:
            raise RuntimeError(
                'Retained BC-4 is suppressed and could not be resumed.'
            )


def delete_old_reference_point_features(
    assembly,
    operation_log,
):
    old_targets = [
        (0.0, 0.0, -105.0),
        (0.0, 0.0, 3105.0),
    ]
    reference_point_ids = []

    for key in repo_keys(assembly.referencePoints):
        reference_point = assembly.referencePoints[key]
        point = coordinates(reference_point)

        if point is None:
            continue

        for target in old_targets:
            distance = math.sqrt(
                (point[0] - target[0]) ** 2
                + (point[1] - target[1]) ** 2
                + (point[2] - target[2]) ** 2
            )

            if distance <= 1.0e-6:
                reference_point_ids.append(
                    safe_getattr(reference_point, 'id', key)
                )

    feature_names = []

    for feature_name in repo_keys(assembly.features):
        feature = assembly.features[feature_name]
        feature_id = safe_getattr(feature, 'id', None)

        if feature_id in reference_point_ids:
            feature_names.append(feature_name)

    for feature_name in feature_names:
        del assembly.features[feature_name]
        operation_log.append(
            'Deleted old ReferencePoint feature: %s'
            % feature_name
        )


def delete_instance_features(
    assembly,
    names,
    operation_log,
    label,
):
    for name in names:
        if name not in repo_keys(assembly.instances):
            continue

        if name not in repo_keys(assembly.features):
            raise RuntimeError(
                '%s Instance %s has no same-name Assembly feature.'
                % (
                    label,
                    name,
                )
            )

        del assembly.features[name]
        operation_log.append(
            'Deleted %s Instance feature: %s'
            % (
                label,
                name,
            )
        )


def remove_zero_mesh_instances(assembly, operation_log):
    zero_names = []

    for name in repo_keys(assembly.instances):
        instance = assembly.instances[name]

        if (
            safe_len(safe_getattr(instance, 'nodes', [])) == 0
            and safe_len(safe_getattr(instance, 'elements', [])) == 0
        ):
            zero_names.append(name)

    delete_instance_features(
        assembly,
        zero_names,
        operation_log,
        'zero-mesh historical',
    )

    return zero_names


def required_body_part_names(model):
    result = {}

    for canonical_key in BODY_PART_CANONICAL_KEYS:
        spec = EXPECTED_PART_MESH[canonical_key]
        actual_name = find_repository_name(
            model.parts,
            spec['candidate_names'],
        )

        if actual_name is None:
            raise RuntimeError(
                'Required body Part missing for %s; candidates=%s.'
                % (
                    canonical_key,
                    safe_str(spec['candidate_names']),
                )
            )

        result[canonical_key] = actual_name

    return result


def remove_unneeded_parts(
    model,
    keep_part_names,
    operation_log,
):
    delete_names = []

    for name in repo_keys(model.parts):
        if name not in keep_part_names:
            delete_names.append(name)

    for name in delete_names:
        del model.parts[name]
        operation_log.append(
            'Deleted unused historical Part: %s' % name
        )


def clean_native_body_model(model, operation_log):
    assembly = model.rootAssembly

    progress('Removing old DB/DB-Jiao end system...')

    delete_old_end_interactions(model, operation_log)

    delete_repository_items(
        model.constraints,
        OLD_END_CONSTRAINTS,
        operation_log,
        'old-end Constraint',
    )

    delete_all_loads(model, operation_log)
    retain_only_body_bc4(model, operation_log)

    delete_repository_items(
        assembly.surfaces,
        OLD_END_ASSEMBLY_SURFACES,
        operation_log,
        'old-end Assembly Surface',
    )

    delete_repository_items(
        assembly.sets,
        OLD_END_ASSEMBLY_SETS,
        operation_log,
        'old-end Assembly Set',
    )

    delete_repository_items(
        assembly.sets,
        OBSOLETE_INTERNAL_SETS,
        operation_log,
        'obsolete internal Assembly Set',
    )

    delete_old_reference_point_features(
        assembly,
        operation_log,
    )

    delete_instance_features(
        assembly,
        OLD_END_INSTANCE_NAMES,
        operation_log,
        'old-end',
    )

    assembly.regenerate()

    progress('Removing zero-mesh historical Instances...')
    zero_names = remove_zero_mesh_instances(
        assembly,
        operation_log,
    )

    assembly.regenerate()

    body_parts = required_body_part_names(model)
    keep_part_names = list(body_parts.values())

    remove_unneeded_parts(
        model,
        keep_part_names,
        operation_log,
    )

    assembly.regenerate()

    for name in repo_keys(model.amplitudes):
        del model.amplitudes[name]
        operation_log.append(
            'Deleted unused Amplitude: %s' % name
        )

    for name in repo_keys(model.historyOutputRequests):
        del model.historyOutputRequests[name]
        operation_log.append(
            'Deleted old HistoryOutputRequest: %s' % name
        )

    body_counts = model_counts(model)

    expected_body_counts = {
        'parts': 4,
        'active_instances': 26,
        'zero_mesh_instances': 0,
        'constraints': 41,
        'interactions': 12,
        'boundary_conditions': 1,
        'loads': 0,
    }

    errors = []

    for key in expected_body_counts:
        if body_counts.get(key) != expected_body_counts[key]:
            errors.append(
                'Clean body %s=%s; expected=%s.'
                % (
                    key,
                    safe_str(body_counts.get(key)),
                    safe_str(expected_body_counts[key]),
                )
            )

    remaining_contact_ids = []

    for name in repo_keys(model.interactions):
        cp_id = extract_cp_id(name)

        if cp_id is not None:
            remaining_contact_ids.append(cp_id)

    remaining_contact_ids.sort()

    if remaining_contact_ids != EXPECTED_CONTACT_IDS:
        errors.append(
            'Clean body Contact Pair IDs=%s; expected=%s.'
            % (
                safe_str(remaining_contact_ids),
                safe_str(EXPECTED_CONTACT_IDS),
            )
        )

    if errors:
        raise RuntimeError(
            'Native body cleanup audit failed:\n'
            + '\n'.join(errors)
        )

    return {
        'removed_zero_mesh_instances': zero_names,
        'body_part_names': body_parts,
        'counts': body_counts,
        'contact_pair_ids': remaining_contact_ids,
    }


# =============================================================================
# 4. GS section, Part, Instances, and member regions
# =============================================================================

def source_part_section_names(source_part):
    result = []

    try:
        for assignment in source_part.sectionAssignments:
            section_name = safe_str(
                safe_getattr(assignment, 'sectionName', '')
            )

            if section_name:
                append_unique(result, section_name)
    except Exception:
        pass

    return result


def create_general_stiffness_section(
    target_model,
    section_name,
    source_section,
    operation_log,
):
    if section_name in repo_keys(target_model.sections):
        return

    source_matrix = safe_getattr(
        source_section,
        'stiffnessMatrix',
        None,
    )

    if source_matrix is None:
        stiffness_matrix = GS_GENERAL_STIFFNESS_FALLBACK
    else:
        try:
            stiffness_matrix = tuple(source_matrix)
        except Exception:
            stiffness_matrix = GS_GENERAL_STIFFNESS_FALLBACK

    source_density = safe_getattr(
        source_section,
        'density',
        GS_GENERAL_DENSITY_FALLBACK,
    )

    try:
        density = float(source_density)
    except Exception:
        density = GS_GENERAL_DENSITY_FALLBACK

    attempts = [
        {
            'name': section_name,
            'referenceTemperature': None,
            'stiffnessMatrix': stiffness_matrix,
            'applyThermalStress': OFF,
            'poissonDefinition': DEFAULT,
            'useDensity': ON,
            'density': density,
        },
        {
            'name': section_name,
            'stiffnessMatrix': stiffness_matrix,
            'applyThermalStress': OFF,
            'poissonDefinition': DEFAULT,
            'useDensity': ON,
            'density': density,
        },
        {
            'name': section_name,
            'stiffnessMatrix': stiffness_matrix,
            'applyThermalStress': OFF,
            'poissonDefinition': DEFAULT,
        },
        {
            'name': section_name,
            'stiffnessMatrix': stiffness_matrix,
        },
    ]

    errors = []

    for kwargs in attempts:
        try:
            target_model.GeneralStiffnessSection(**kwargs)
            operation_log.append(
                'Created GeneralStiffnessSection %s with kwargs %s.'
                % (
                    section_name,
                    safe_str(sorted(kwargs.keys())),
                )
            )
            return
        except Exception as exc:
            errors.append(safe_str(exc))

    raise RuntimeError(
        'Could not recreate GS GeneralStiffnessSection %s. Attempts: %s'
        % (
            section_name,
            safe_str(errors),
        )
    )


def ensure_gs_sections(
    target_model,
    source_model,
    source_part,
    operation_log,
):
    section_names = source_part_section_names(source_part)

    if not section_names:
        raise RuntimeError(
            'GS source Part has no SectionAssignment.'
        )

    for section_name in section_names:
        if section_name in repo_keys(target_model.sections):
            continue

        if section_name not in repo_keys(source_model.sections):
            raise RuntimeError(
                'GS source SectionAssignment references missing Section: %s'
                % section_name
            )

        source_section = source_model.sections[section_name]
        object_type = source_section.__class__.__name__

        if object_type != 'GeneralStiffnessSection':
            raise RuntimeError(
                'Unsupported GS source Section type %s for %s.'
                % (
                    object_type,
                    section_name,
                )
            )

        create_general_stiffness_section(
            target_model,
            section_name,
            source_section,
            operation_log,
        )

    return section_names


def ensure_gs_part_assignment(
    target_part,
    section_names,
    operation_log,
):
    existing = source_part_section_names(target_part)

    if existing:
        return existing

    if len(section_names) != 1:
        raise RuntimeError(
            'GS Part lost SectionAssignment and source section count=%d.'
            % len(section_names)
        )

    set_name = find_repository_name(
        target_part.sets,
        ['_PICKEDSET4', '_PickedSet4'],
    )

    if set_name is None:
        target_part.Set(
            name='GS_ALL_ELEMENTS_SECTION_SET',
            elements=target_part.elements,
        )
        set_name = 'GS_ALL_ELEMENTS_SECTION_SET'

    target_part.SectionAssignment(
        region=target_part.sets[set_name],
        sectionName=section_names[0],
    )
    operation_log.append(
        'Rebuilt GS Part SectionAssignment on Set %s.'
        % set_name
    )

    return source_part_section_names(target_part)


def copy_gs_part(
    target_model,
    source_model,
    operation_log,
):
    source_part_name = find_repository_name(
        source_model.parts,
        [GS_PART_NAME],
    )

    if source_part_name is None:
        raise RuntimeError(
            'GS source Part is missing: %s' % GS_PART_NAME
        )

    source_part = source_model.parts[source_part_name]

    section_names = ensure_gs_sections(
        target_model,
        source_model,
        source_part,
        operation_log,
    )

    if GS_PART_NAME in repo_keys(target_model.parts):
        raise RuntimeError(
            'GS target Part already exists unexpectedly.'
        )

    target_model.Part(
        name=GS_PART_NAME,
        objectToCopy=source_part,
    )
    operation_log.append(
        'Copied GS Part natively from %s.%s.'
        % (
            GS_SOURCE_MODEL,
            source_part_name,
        )
    )

    target_part = target_model.parts[GS_PART_NAME]

    assignments = ensure_gs_part_assignment(
        target_part,
        section_names,
        operation_log,
    )

    if safe_len(target_part.nodes) != 2313:
        raise RuntimeError(
            'Copied GS Part node count=%d; expected=2313.'
            % safe_len(target_part.nodes)
        )

    if safe_len(target_part.elements) != 2048:
        raise RuntimeError(
            'Copied GS Part element count=%d; expected=2048.'
            % safe_len(target_part.elements)
        )

    return {
        'source_part_name': source_part_name,
        'section_names': section_names,
        'target_assignments': assignments,
    }


def create_gs_instances(model, operation_log):
    assembly = model.rootAssembly
    part = model.parts[GS_PART_NAME]

    assembly.Instance(
        name=GS_LOAD_INSTANCE,
        part=part,
        dependent=ON,
    )
    assembly.rotate(
        instanceList=(GS_LOAD_INSTANCE,),
        axisPoint=(0.0, 0.0, 0.0),
        axisDirection=(0.0, 0.0, 1.0),
        angle=90.0,
    )
    assembly.translate(
        instanceList=(GS_LOAD_INSTANCE,),
        vector=(0.0, 0.0, -2.5),
    )

    assembly.Instance(
        name=GS_FIX_INSTANCE,
        part=part,
        dependent=ON,
    )
    assembly.rotate(
        instanceList=(GS_FIX_INSTANCE,),
        axisPoint=(0.0, 0.0, 0.0),
        axisDirection=(0.0, 0.0, 1.0),
        angle=90.0,
    )
    assembly.translate(
        instanceList=(GS_FIX_INSTANCE,),
        vector=(0.0, 0.0, 3002.5),
    )

    assembly.regenerate()

    data = {}

    for instance_name in [GS_LOAD_INSTANCE, GS_FIX_INSTANCE]:
        instance = assembly.instances[instance_name]
        bbox = object_bbox(instance)

        data[instance_name] = {
            'nodes': safe_len(instance.nodes),
            'elements': safe_len(instance.elements),
            'bbox': bbox,
        }

        if safe_len(instance.nodes) != 2313:
            raise RuntimeError(
                '%s node count=%d; expected=2313.'
                % (
                    instance_name,
                    safe_len(instance.nodes),
                )
            )

        if safe_len(instance.elements) != 2048:
            raise RuntimeError(
                '%s element count=%d; expected=2048.'
                % (
                    instance_name,
                    safe_len(instance.elements),
                )
            )

        if not bbox_within(
            bbox,
            EXPECTED_GS_BBOX[instance_name],
        ):
            raise RuntimeError(
                '%s bbox=%s is outside expected limits=%s.'
                % (
                    instance_name,
                    safe_str(bbox),
                    safe_str(EXPECTED_GS_BBOX[instance_name]),
                )
            )

    operation_log.append(
        'Created and positioned GS_LOAD-1 and GS_FIX-1.'
    )

    return data


def source_node_region(source_assembly, name):
    if name in repo_keys(source_assembly.sets):
        return source_assembly.sets[name]

    if name in repo_keys(source_assembly.surfaces):
        return source_assembly.surfaces[name]

    raise RuntimeError(
        'Source node region missing: %s' % name
    )


def clone_gs_member_regions(
    target_model,
    source_model,
    operation_log,
):
    target_assembly = target_model.rootAssembly
    source_assembly = source_model.rootAssembly
    data = {
        'tie_surfaces': {},
        'midline_sets': {},
    }

    for region_name in sorted(GS_TIE_SURFACE_SOURCE.keys()):
        source_instance_name = GS_TIE_SURFACE_SOURCE[region_name]
        source_surface = source_assembly.surfaces[region_name]
        labels = member_labels(
            safe_getattr(source_surface, 'elements', [])
        )

        if len(labels) != 768:
            raise RuntimeError(
                '%s source element count=%d; expected=768.'
                % (
                    region_name,
                    len(labels),
                )
            )

        target_instance = target_assembly.instances[
            source_instance_name
        ]
        target_elements = sequence_from_labels(
            target_instance.elements,
            labels,
        )

        if safe_len(target_elements) != len(labels):
            raise RuntimeError(
                '%s target selected elements=%d; source labels=%d.'
                % (
                    region_name,
                    safe_len(target_elements),
                    len(labels),
                )
            )

        target_assembly.Surface(
            name=region_name,
            side1Elements=target_elements,
        )

        data['tie_surfaces'][region_name] = {
            'source_instance': source_instance_name,
            'element_labels': labels,
            'element_count': len(labels),
            'side': 'SIDE1',
        }

        operation_log.append(
            'Created GS tie Surface %s from %d source labels.'
            % (
                region_name,
                len(labels),
            )
        )

    for region_name in sorted(GS_MIDLINE_SOURCE.keys()):
        source_instance_name = GS_MIDLINE_SOURCE[region_name]
        source_region = source_node_region(
            source_assembly,
            region_name,
        )
        labels = member_labels(
            safe_getattr(source_region, 'nodes', [])
        )

        if len(labels) != 257:
            raise RuntimeError(
                '%s source node count=%d; expected=257.'
                % (
                    region_name,
                    len(labels),
                )
            )

        target_instance = target_assembly.instances[
            source_instance_name
        ]
        target_nodes = sequence_from_labels(
            target_instance.nodes,
            labels,
        )

        if safe_len(target_nodes) != len(labels):
            raise RuntimeError(
                '%s target selected nodes=%d; source labels=%d.'
                % (
                    region_name,
                    safe_len(target_nodes),
                    len(labels),
                )
            )

        target_assembly.Set(
            name=region_name,
            nodes=target_nodes,
        )

        data['midline_sets'][region_name] = {
            'source_instance': source_instance_name,
            'node_labels': labels,
            'node_count': len(labels),
        }

        operation_log.append(
            'Created GS midline node Set %s from %d source labels.'
            % (
                region_name,
                len(labels),
            )
        )

    return data


# =============================================================================
# 5. Reference Points, constraints, BCs, load, and outputs
# =============================================================================

def create_reference_point_and_set(
    assembly,
    set_name,
    point,
    operation_log,
):
    feature = assembly.ReferencePoint(point=point)
    reference_point = assembly.referencePoints[feature.id]

    assembly.Set(
        name=set_name,
        referencePoints=(reference_point,),
    )

    actual = coordinates(reference_point)

    if actual is None:
        raise RuntimeError(
            'Could not read ReferencePoint coordinates for %s.'
            % set_name
        )

    distance = math.sqrt(
        (actual[0] - point[0]) ** 2
        + (actual[1] - point[1]) ** 2
        + (actual[2] - point[2]) ** 2
    )

    if distance > 1.0e-8:
        raise RuntimeError(
            '%s coordinate=%s; expected=%s.'
            % (
                set_name,
                safe_str(actual),
                safe_str(point),
            )
        )

    operation_log.append(
        'Created ReferencePoint Set %s at %s.'
        % (
            set_name,
            safe_str(point),
        )
    )

    return {
        'feature_name': safe_str(
            safe_getattr(feature, 'name', '')
        ),
        'id': feature.id,
        'coordinates': actual,
    }


def find_surface_case_insensitive(surfaces, wanted):
    for name in repo_keys(surfaces):
        if safe_str(name).upper() == safe_str(wanted).upper():
            return name

    return None


def create_gs_constraints(model, operation_log):
    assembly = model.rootAssembly
    data = {
        'ties': [],
        'couplings': [],
    }

    for (
        constraint_name,
        master_surface_wanted,
        slave_surface_name,
    ) in GS_TIE_DEFINITIONS:
        master_surface_name = find_surface_case_insensitive(
            assembly.surfaces,
            master_surface_wanted,
        )

        if master_surface_name is None:
            raise RuntimeError(
                'Required UHPC end master Surface missing: %s'
                % master_surface_wanted
            )

        if slave_surface_name not in repo_keys(assembly.surfaces):
            raise RuntimeError(
                'Required GS slave Surface missing: %s'
                % slave_surface_name
            )

        model.Tie(
            name=constraint_name,
            master=assembly.surfaces[master_surface_name],
            slave=assembly.surfaces[slave_surface_name],
            positionToleranceMethod=COMPUTED,
            adjust=OFF,
            tieRotations=ON,
            thickness=ON,
        )

        data['ties'].append({
            'name': constraint_name,
            'master': master_surface_name,
            'slave': slave_surface_name,
        })

        operation_log.append(
            'Created GS-UHPC Tie %s.'
            % constraint_name
        )

    coupling_definitions = [
        (
            'COUP_RP_LOAD_TO_GS_MIDLINE',
            RP_LOAD_SET,
            'GS_LOAD_MIDLINE_NODE_SURF',
        ),
        (
            'COUP_RP_FIX_TO_GS_MIDLINE',
            RP_FIX_SET,
            'GS_FIX_MIDLINE_NODE_SURF',
        ),
    ]

    for (
        constraint_name,
        control_point_set,
        surface_set,
    ) in coupling_definitions:
        model.Coupling(
            name=constraint_name,
            controlPoint=assembly.sets[control_point_set],
            surface=assembly.sets[surface_set],
            influenceRadius=WHOLE_SURFACE,
            couplingType=KINEMATIC,
            localCsys=None,
            u1=ON,
            u2=ON,
            u3=ON,
            ur1=OFF,
            ur2=ON,
            ur3=ON,
        )

        data['couplings'].append({
            'name': constraint_name,
            'control_point': control_point_set,
            'surface': surface_set,
        })

        operation_log.append(
            'Created RP-GS Coupling %s.'
            % constraint_name
        )

    return data


def rebuild_boundary_conditions(model, operation_log):
    assembly = model.rootAssembly

    if 'BC-4' not in repo_keys(model.boundaryConditions):
        raise RuntimeError(
            'Retained body BC-4 is missing before GS BC creation.'
        )

    model.DisplacementBC(
        name='BC-1',
        createStepName='Initial',
        region=assembly.sets[RP_LOAD_SET],
        u1=SET,
        u2=SET,
        u3=UNSET,
        ur1=SET,
        ur2=SET,
        ur3=SET,
        amplitude=UNSET,
        distributionType=UNIFORM,
        fieldName='',
        localCsys=None,
    )

    model.DisplacementBC(
        name='BC-2',
        createStepName='Initial',
        region=assembly.sets[RP_FIX_SET],
        u1=SET,
        u2=SET,
        u3=SET,
        ur1=SET,
        ur2=SET,
        ur3=SET,
        amplitude=UNSET,
        distributionType=UNIFORM,
        fieldName='',
        localCsys=None,
    )

    operation_log.append(
        'Created BC-1 guide condition on RP_LOAD_GS.'
    )
    operation_log.append(
        'Created BC-2 fixed condition on RP_FIX_GS.'
    )

    return sorted(repo_keys(model.boundaryConditions))


def create_unit_reference_load(model, operation_log):
    assembly = model.rootAssembly

    model.ConcentratedForce(
        name=UNIT_LOAD_NAME,
        createStepName=STEP_NAME,
        region=assembly.sets[RP_LOAD_SET],
        cf3=1.0,
        distributionType=UNIFORM,
        field='',
        localCsys=None,
    )

    if UNIT_LOAD_NAME not in repo_keys(model.loads):
        raise RuntimeError(
            'ConcentratedForce call completed but native load key is absent.'
        )

    operation_log.append(
        'Created native DOF3 unit ConcentratedForce on RP_LOAD_GS.'
    )

    return {
        'name': UNIT_LOAD_NAME,
        'region': RP_LOAD_SET,
        'cf3': 1.0,
    }


def sanitize_output_requests(model, operation_log):
    for name in list(repo_keys(model.historyOutputRequests)):
        del model.historyOutputRequests[name]
        operation_log.append(
            'Deleted HistoryOutputRequest: %s' % name
        )

    field_names = repo_keys(model.fieldOutputRequests)

    if 'F-Output-1' in field_names:
        field_request = model.fieldOutputRequests['F-Output-1']

        variables = (
            'CF',
            'RF',
            'U',
            'DAMAGEC',
            'DAMAGESHR',
            'DAMAGET',
            'E',
            'LE',
            'PE',
            'PEEQ',
            'PEMAG',
            'S',
            'SF',
            'CDISP',
            'CFORCE',
            'CSTRESS',
        )

        try:
            field_request.setValues(variables=variables)
        except Exception:
            field_request.setValues(
                variables=('CF', 'RF', 'U', 'S', 'E', 'LE', 'PE', 'PEEQ')
            )

        operation_log.append(
            'Updated F-Output-1 without NFORC.'
        )
    else:
        model.FieldOutputRequest(
            name='F-Output-1',
            createStepName=STEP_NAME,
            variables=('CF', 'RF', 'U', 'S', 'E', 'LE', 'PE', 'PEEQ'),
        )
        operation_log.append(
            'Created F-Output-1 without NFORC.'
        )

    for name in list(repo_keys(model.fieldOutputRequests)):
        if name != 'F-Output-1':
            del model.fieldOutputRequests[name]
            operation_log.append(
                'Deleted extra FieldOutputRequest: %s' % name
            )

    return {
        'field': sorted(repo_keys(model.fieldOutputRequests)),
        'history': sorted(repo_keys(model.historyOutputRequests)),
    }


# =============================================================================
# 6. Pre-keyword final native-model audit
# =============================================================================

def audit_part_mesh(model):
    data = {}
    errors = []

    for canonical_key in EXPECTED_PART_MESH:
        spec = EXPECTED_PART_MESH[canonical_key]
        actual_name = find_repository_name(
            model.parts,
            spec['candidate_names'],
        )

        if actual_name is None:
            errors.append(
                'Part missing for %s; candidates=%s.'
                % (
                    canonical_key,
                    safe_str(spec['candidate_names']),
                )
            )
            continue

        part = model.parts[actual_name]
        actual = {
            'name': actual_name,
            'nodes': safe_len(part.nodes),
            'elements': safe_len(part.elements),
            'element_types': element_type_counts(part.elements),
            'section_assignments': source_part_section_names(part),
        }
        data[canonical_key] = actual

        if actual['nodes'] != spec['nodes']:
            errors.append(
                '%s nodes=%d; expected=%d.'
                % (
                    canonical_key,
                    actual['nodes'],
                    spec['nodes'],
                )
            )

        if actual['elements'] != spec['elements']:
            errors.append(
                '%s elements=%d; expected=%d.'
                % (
                    canonical_key,
                    actual['elements'],
                    spec['elements'],
                )
            )

        if actual['element_types'] != spec['element_types']:
            errors.append(
                '%s element types=%s; expected=%s.'
                % (
                    canonical_key,
                    safe_str(actual['element_types']),
                    safe_str(spec['element_types']),
                )
            )

    return {
        'pass': not errors,
        'errors': errors,
        'data': data,
    }


def audit_instance_distribution(model):
    assembly = model.rootAssembly
    distribution = {}
    data = {}
    errors = []

    for name in repo_keys(assembly.instances):
        instance = assembly.instances[name]
        nodes = safe_len(instance.nodes)
        elements = safe_len(instance.elements)
        part_name = safe_str(
            safe_getattr(instance, 'partName', '')
        )
        canonical_key = canonical_part_key(part_name)

        data[name] = {
            'part_name': part_name,
            'canonical_part': canonical_key,
            'nodes': nodes,
            'elements': elements,
            'bbox': object_bbox(instance),
        }

        if nodes == 0 and elements == 0:
            errors.append(
                'Zero-mesh Instance remains: %s.'
                % name
            )
            continue

        distribution[canonical_key] = (
            distribution.get(canonical_key, 0) + 1
        )

    if distribution != EXPECTED_ACTIVE_INSTANCE_DISTRIBUTION:
        errors.append(
            'Active Instance distribution=%s; expected=%s.'
            % (
                safe_str(distribution),
                safe_str(EXPECTED_ACTIVE_INSTANCE_DISTRIBUTION),
            )
        )

    return {
        'pass': not errors,
        'errors': errors,
        'distribution': distribution,
        'data': data,
    }


def audit_native_relations(model):
    errors = []
    data = {}
    counts = model_counts(model)

    for key in EXPECTED_COUNTS:
        if counts.get(key) != EXPECTED_COUNTS[key]:
            errors.append(
                'Final native %s=%s; expected=%s.'
                % (
                    key,
                    safe_str(counts.get(key)),
                    safe_str(EXPECTED_COUNTS[key]),
                )
            )

    required_constraints = [
        'TIE_LOAD_GS_NEGY_TO_UHPC_END',
        'TIE_LOAD_GS_POSY_TO_UHPC_END',
        'TIE_FIX_GS_NEGY_TO_UHPC_END',
        'TIE_FIX_GS_POSY_TO_UHPC_END',
        'COUP_RP_LOAD_TO_GS_MIDLINE',
        'COUP_RP_FIX_TO_GS_MIDLINE',
    ]

    for name in required_constraints:
        if name not in repo_keys(model.constraints):
            errors.append(
                'Required native Constraint missing: %s'
                % name
            )

    for name in OLD_END_CONSTRAINTS:
        if name in repo_keys(model.constraints):
            errors.append(
                'Obsolete old-end Constraint remains: %s'
                % name
            )

    interaction_ids = []

    for name in repo_keys(model.interactions):
        cp_id = extract_cp_id(name)

        if cp_id is not None:
            interaction_ids.append(cp_id)

    interaction_ids.sort()

    if interaction_ids != EXPECTED_CONTACT_IDS:
        errors.append(
            'Final native Interaction CP IDs=%s; expected=%s.'
            % (
                safe_str(interaction_ids),
                safe_str(EXPECTED_CONTACT_IDS),
            )
        )

    if sorted(repo_keys(model.boundaryConditions)) != [
        'BC-1',
        'BC-2',
        'BC-4',
    ]:
        errors.append(
            'Final BC names=%s; expected BC-1, BC-2, BC-4.'
            % safe_str(
                sorted(repo_keys(model.boundaryConditions))
            )
        )

    if sorted(repo_keys(model.loads)) != [UNIT_LOAD_NAME]:
        errors.append(
            'Final native Load names=%s; expected [%s].'
            % (
                safe_str(sorted(repo_keys(model.loads))),
                UNIT_LOAD_NAME,
            )
        )

    if STEP_NAME not in repo_keys(model.steps):
        errors.append(
            'Buckle Step missing: %s' % STEP_NAME
        )
    else:
        step = model.steps[STEP_NAME]
        procedure = safe_str(
            safe_getattr(step, 'procedureType', '')
        ).upper()
        num_eigen = safe_getattr(step, 'numEigen', None)

        if procedure != 'BUCKLE':
            errors.append(
                'Step procedure=%s; expected BUCKLE.'
                % procedure
            )

        if int(num_eigen) != 10:
            errors.append(
                'Step numEigen=%s; expected=10.'
                % safe_str(num_eigen)
            )

    assembly = model.rootAssembly
    rp_data = {}

    for set_name in [RP_LOAD_SET, RP_FIX_SET]:
        if set_name not in repo_keys(assembly.sets):
            errors.append(
                'ReferencePoint Set missing: %s' % set_name
            )
            continue

        region = assembly.sets[set_name]
        reference_points = safe_getattr(
            region,
            'referencePoints',
            [],
        )
        points = []

        try:
            for reference_point in reference_points:
                point = coordinates(reference_point)

                if point is not None:
                    points.append(point)
        except Exception:
            pass

        rp_data[set_name] = points

        if len(points) != 1:
            errors.append(
                '%s contains %d ReferencePoints; expected=1.'
                % (
                    set_name,
                    len(points),
                )
            )
            continue

        expected = EXPECTED_RP_COORDINATES[set_name]
        distance = math.sqrt(
            (points[0][0] - expected[0]) ** 2
            + (points[0][1] - expected[1]) ** 2
            + (points[0][2] - expected[2]) ** 2
        )

        if distance > 1.0e-8:
            errors.append(
                '%s coordinate=%s; expected=%s.'
                % (
                    set_name,
                    safe_str(points[0]),
                    safe_str(expected),
                )
            )

    data['counts'] = counts
    data['constraint_names'] = sorted(repo_keys(model.constraints))
    data['interaction_names'] = sorted(repo_keys(model.interactions))
    data['interaction_ids'] = interaction_ids
    data['boundary_condition_names'] = sorted(
        repo_keys(model.boundaryConditions)
    )
    data['load_names'] = sorted(repo_keys(model.loads))
    data['rp_coordinates'] = rp_data

    return {
        'pass': not errors,
        'errors': errors,
        'data': data,
    }


# =============================================================================
# 7. Single KeywordBlock synchronization and final input contract
# =============================================================================

def is_keyword(line):
    stripped = safe_str(line).lstrip()

    return (
        stripped.startswith('*')
        and not stripped.startswith('**')
    )


def keyword_head(line):
    stripped = safe_str(line).strip()

    if not is_keyword(stripped):
        return ''

    return stripped.split(',', 1)[0].strip().upper()


def split_keyword_blocks(lines):
    blocks = []
    current = []

    for line in lines:
        if is_keyword(line) and current:
            blocks.append(current)
            current = [line]
        else:
            current.append(line)

    if current:
        blocks.append(current)

    return blocks


def parse_sie_blocks(sie_blocks):
    lines = []

    for block_text in sie_blocks:
        text = safe_str(block_text)

        if text and not text.endswith('\n'):
            text += '\n'

        lines.extend(text.splitlines(True))

    return split_keyword_blocks(lines)


def active_data_lines(block):
    result = []

    for line in block[1:]:
        stripped = safe_str(line).strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        result.append(stripped)

    return result


def output_variable_tokens(line):
    result = []

    for token in re.split(
        r'[\s,]+',
        safe_str(line).strip(),
    ):
        token = token.strip().upper()

        if token:
            result.append(token)

    return result


def remove_nforc_from_keyword_block(keyword_block, audit):
    output_heads = [
        '*ELEMENT OUTPUT',
        '*EL FILE',
        '*ELEMENT FILE',
        '*EL PRINT',
        '*ELEMENT PRINT',
    ]

    blocks = list(keyword_block.sieBlocks)

    for index in range(len(blocks)):
        lines = safe_str(blocks[index]).splitlines(True)

        if not lines:
            continue

        if keyword_head(lines[0]) not in output_heads:
            continue

        changed = False
        new_lines = [lines[0]]
        active_count = 0

        for line in lines[1:]:
            stripped = line.strip()

            if not stripped or stripped.startswith('**'):
                new_lines.append(line)
                continue

            tokens = output_variable_tokens(line)

            if 'NFORC' not in tokens:
                new_lines.append(line)
                active_count += 1
                continue

            kept = [
                token for token in tokens
                if token != 'NFORC'
            ]
            changed = True

            audit['nforc_removed'].append({
                'block_index': index,
                'before': stripped,
                'after': kept,
            })

            if kept:
                new_lines.append(', '.join(kept) + '\n')
                active_count += 1

        if changed:
            if active_count > 0:
                replacement = ''.join(new_lines)
            else:
                replacement = (
                    '** Empty element-output block removed after '
                    'NFORC sanitation\n'
                )

            keyword_block.replace(
                index,
                replacement,
            )


def cload_records(parsed_blocks):
    result = []

    for block_index, block in enumerate(parsed_blocks):
        if not block:
            continue

        if keyword_head(block[0]) != '*CLOAD':
            continue

        for line in active_data_lines(block):
            tokens = [
                token.strip()
                for token in line.split(',')
            ]

            if len(tokens) < 3:
                continue

            try:
                dof = int(float(tokens[1]))
                magnitude = float(tokens[2])
            except Exception:
                continue

            result.append({
                'block_index': block_index,
                'region': tokens[0],
                'dof': dof,
                'magnitude': magnitude,
                'line': line,
            })

    return result


def remove_unit_dof3_cload_lines(keyword_block, audit):
    blocks = list(keyword_block.sieBlocks)

    for index in range(len(blocks)):
        lines = safe_str(blocks[index]).splitlines(True)

        if not lines:
            continue

        if keyword_head(lines[0]) != '*CLOAD':
            continue

        changed = False
        active_count = 0
        new_lines = [lines[0]]

        for line in lines[1:]:
            stripped = line.strip()

            if not stripped or stripped.startswith('**'):
                new_lines.append(line)
                continue

            tokens = [
                token.strip()
                for token in stripped.split(',')
            ]
            remove_line = False

            if len(tokens) >= 3:
                try:
                    dof = int(float(tokens[1]))
                    magnitude = float(tokens[2])

                    if (
                        dof == 3
                        and abs(abs(magnitude) - 1.0) <= 1.0e-9
                    ):
                        remove_line = True
                except Exception:
                    pass

            if remove_line:
                changed = True
                audit['unit_cload_removed'].append({
                    'block_index': index,
                    'line': stripped,
                })
            else:
                new_lines.append(line)
                active_count += 1

        if changed:
            if active_count > 0:
                replacement = ''.join(new_lines)
            else:
                replacement = (
                    '** Prior unit DOF3 *Cload removed before canonical '
                    'RP_LOAD_GS insertion\n'
                )

            keyword_block.replace(
                index,
                replacement,
            )


def find_step_insert_position(keyword_block):
    blocks = list(keyword_block.sieBlocks)
    first_output = None
    end_step = None

    for index in range(len(blocks)):
        text = safe_str(blocks[index])
        first_line = (
            text.lstrip().splitlines()[0]
            if text.strip()
            else ''
        )
        head = keyword_head(first_line)

        if head == '*OUTPUT' and first_output is None:
            first_output = index

        if head == '*END STEP':
            end_step = index
            break

    if first_output is not None:
        return max(0, first_output - 1)

    if end_step is not None:
        return max(0, end_step - 1)

    raise RuntimeError(
        'Could not find *Output or *End Step insertion position.'
    )


def ensure_canonical_cload(keyword_block, audit):
    parsed = parse_sie_blocks(
        list(keyword_block.sieBlocks)
    )
    records = cload_records(parsed)
    unit_records = []

    for record in records:
        if (
            record['dof'] == 3
            and abs(abs(record['magnitude']) - 1.0) <= 1.0e-9
        ):
            unit_records.append(record)

    exact = (
        len(unit_records) == 1
        and safe_str(unit_records[0]['region']).upper() == RP_LOAD_SET
    )

    if exact:
        audit['canonical_cload_action'] = (
            'PRESERVED_NATIVE_EXACT_CLOAD'
        )
        return

    remove_unit_dof3_cload_lines(
        keyword_block,
        audit,
    )

    insert_position = find_step_insert_position(
        keyword_block
    )
    keyword_block.insert(
        insert_position,
        (
            '** Canonical T360 GS linear-buckling unit reference load\n'
            '*Cload\n'
            'RP_LOAD_GS, 3, 1.\n'
        ),
    )
    audit['canonical_cload_action'] = (
        'INSERTED_LITERAL_RP_LOAD_GS_DOF3_UNIT_CLOAD'
    )


def has_node_file_u(parsed_blocks):
    for block in parsed_blocks:
        if not block:
            continue

        if keyword_head(block[0]) != '*NODE FILE':
            continue

        for line in active_data_lines(block):
            tokens = output_variable_tokens(line)

            if 'U' in tokens:
                return True

    return False


def ensure_node_file_u(keyword_block, audit):
    parsed = parse_sie_blocks(
        list(keyword_block.sieBlocks)
    )

    if has_node_file_u(parsed):
        audit['node_file_action'] = (
            'PRESERVED_EXISTING_NODE_FILE_U'
        )
        return

    insert_position = find_step_insert_position(
        keyword_block
    )
    keyword_block.insert(
        insert_position,
        (
            '** Required eigenmode nodal file output\n'
            '*Node File, GLOBAL=YES, LAST MODE=10\n'
            'U\n'
        ),
    )
    audit['node_file_action'] = (
        'INSERTED_NODE_FILE_U'
    )


def contact_pair_ids(parsed_blocks):
    ids = []

    for block in parsed_blocks:
        if not block:
            continue

        if keyword_head(block[0]) != '*CONTACT PAIR':
            continue

        for line in active_data_lines(block):
            for token in line.split(','):
                cp_id = extract_cp_id(token)

                if cp_id is not None:
                    append_unique(ids, cp_id)

    ids.sort()

    return ids


def buckle_mode_count(parsed_blocks):
    for block in parsed_blocks:
        if not block:
            continue

        if keyword_head(block[0]) != '*BUCKLE':
            continue

        for line in active_data_lines(block):
            token = line.split(',', 1)[0].strip()

            try:
                return int(float(token))
            except Exception:
                pass

    return None


def keyword_count(parsed_blocks, wanted_head):
    count = 0

    for block in parsed_blocks:
        if block and keyword_head(block[0]) == wanted_head:
            count += 1

    return count


def finalize_and_audit_keyword_block(model):
    keyword_block = model.keywordBlock
    audit = {
        'synch_versions_calls': 0,
        'nforc_removed': [],
        'unit_cload_removed': [],
        'canonical_cload_action': None,
        'node_file_action': None,
        'errors': [],
    }

    keyword_block.synchVersions()
    audit['synch_versions_calls'] = 1

    # No Model edits are allowed after this point.
    remove_nforc_from_keyword_block(
        keyword_block,
        audit,
    )
    ensure_canonical_cload(
        keyword_block,
        audit,
    )
    ensure_node_file_u(
        keyword_block,
        audit,
    )

    parsed = parse_sie_blocks(
        list(keyword_block.sieBlocks)
    )
    combined_text = '\n'.join([
        ''.join(block)
        for block in parsed
    ])
    upper_text = combined_text.upper()

    audit['contact_pair_ids'] = contact_pair_ids(
        parsed
    )
    audit['buckle_mode_count'] = buckle_mode_count(
        parsed
    )
    audit['cload_records'] = cload_records(
        parsed
    )
    audit['node_file_u_present'] = has_node_file_u(
        parsed
    )
    audit['keyword_counts'] = {
        'STEP': keyword_count(parsed, '*STEP'),
        'BUCKLE': keyword_count(parsed, '*BUCKLE'),
        'CONTACT_PAIR': keyword_count(
            parsed,
            '*CONTACT PAIR',
        ),
        'TIE': keyword_count(parsed, '*TIE'),
        'COUPLING': keyword_count(parsed, '*COUPLING'),
        'EMBEDDED_ELEMENT': keyword_count(
            parsed,
            '*EMBEDDED ELEMENT',
        ),
        'SHELL_TO_SOLID_COUPLING': keyword_count(
            parsed,
            '*SHELL TO SOLID COUPLING',
        ),
        'CLOAD': keyword_count(parsed, '*CLOAD'),
        'NODE_FILE': keyword_count(parsed, '*NODE FILE'),
    }

    if audit['synch_versions_calls'] != 1:
        audit['errors'].append(
            'synchVersions call count is not exactly one.'
        )

    if audit['contact_pair_ids'] != EXPECTED_CONTACT_IDS:
        audit['errors'].append(
            'Final Contact Pair IDs=%s; expected=%s.'
            % (
                safe_str(audit['contact_pair_ids']),
                safe_str(EXPECTED_CONTACT_IDS),
            )
        )

    if audit['buckle_mode_count'] != 10:
        audit['errors'].append(
            'Final Buckle mode count=%s; expected=10.'
            % safe_str(audit['buckle_mode_count'])
        )

    unit_records = []

    for record in audit['cload_records']:
        if (
            record['dof'] == 3
            and abs(abs(record['magnitude']) - 1.0) <= 1.0e-9
        ):
            unit_records.append(record)

    if len(unit_records) != 1:
        audit['errors'].append(
            'Final DOF3 unit *Cload count=%d; expected=1.'
            % len(unit_records)
        )
    elif safe_str(unit_records[0]['region']).upper() != RP_LOAD_SET:
        audit['errors'].append(
            'Final unit *Cload region=%s; expected=%s.'
            % (
                safe_str(unit_records[0]['region']),
                RP_LOAD_SET,
            )
        )

    if not audit['node_file_u_present']:
        audit['errors'].append(
            'Final *Node File, U is missing.'
        )

    for marker in FORBIDDEN_FINAL_MARKERS:
        if marker in upper_text:
            audit['errors'].append(
                'Forbidden final marker present: %s'
                % marker
            )

    if re.search(r'(^|[\s,])NFORC([\s,]|$)', upper_text):
        audit['errors'].append(
            'Active NFORC token remains in final KeywordBlock.'
        )

    if audit['keyword_counts']['STEP'] != 1:
        audit['errors'].append(
            'Final *Step count=%d; expected=1.'
            % audit['keyword_counts']['STEP']
        )

    if audit['keyword_counts']['BUCKLE'] != 1:
        audit['errors'].append(
            'Final *Buckle count=%d; expected=1.'
            % audit['keyword_counts']['BUCKLE']
        )

    if audit['keyword_counts']['TIE'] != 44:
        audit['errors'].append(
            'Final *Tie count=%d; expected=44.'
            % audit['keyword_counts']['TIE']
        )

    if audit['keyword_counts']['COUPLING'] != 2:
        audit['errors'].append(
            'Final *Coupling count=%d; expected=2.'
            % audit['keyword_counts']['COUPLING']
        )

    if audit['keyword_counts']['EMBEDDED_ELEMENT'] != 1:
        audit['errors'].append(
            'Final *Embedded Element count=%d; expected=1.'
            % audit['keyword_counts']['EMBEDDED_ELEMENT']
        )

    if audit['keyword_counts']['SHELL_TO_SOLID_COUPLING'] != 0:
        audit['errors'].append(
            'Obsolete *Shell to Solid Coupling remains.'
        )

    return {
        'pass': not audit['errors'],
        'errors': audit['errors'],
        'data': audit,
    }


# =============================================================================
# 8. Job and audit report
# =============================================================================

def create_model_based_job(operation_log):
    job = mdb.Job(
        name=TARGET_JOB_NAME,
        model=TARGET_MODEL_NAME,
        description=(
            'Native T360 GS 10-mode linear Buckle Model; '
            'no automatic submission.'
        ),
        type=ANALYSIS,
        memory=MEMORY_PERCENT,
        memoryUnits=PERCENTAGE,
        getMemoryFromAnalysis=True,
        numCpus=N_CPUS,
        numDomains=N_CPUS,
    )

    operation_log.append(
        'Created model-based Job %s.'
        % TARGET_JOB_NAME
    )

    return job


def mapping_lines(mapping, indent=''):
    lines = []

    if mapping is None:
        lines.append(indent + 'NONE')
        return lines

    if isinstance(mapping, dict):
        for key in sorted(mapping.keys()):
            value = mapping[key]

            if isinstance(value, dict):
                lines.append(
                    indent + safe_str(key) + ':'
                )
                lines.extend(
                    mapping_lines(
                        value,
                        indent + '  ',
                    )
                )
            elif isinstance(value, (list, tuple)):
                lines.append(
                    indent
                    + safe_str(key)
                    + ': '
                    + safe_str(value)
                )
            else:
                lines.append(
                    indent
                    + safe_str(key)
                    + ': '
                    + safe_str(value)
                )
    else:
        lines.append(indent + safe_str(mapping))

    return lines


def render_audit(
    status,
    current_cae,
    initial_models,
    initial_jobs,
    source_validation,
    operation_log,
    cleanup_data,
    gs_part_data,
    gs_instance_data,
    gs_region_data,
    rp_data,
    constraint_data,
    bc_data,
    load_data,
    output_data,
    part_audit,
    instance_audit,
    relation_audit,
    keyword_audit,
    final_models,
    final_jobs,
    rollback_actions,
    failure_text,
):
    lines = []
    separator = '=' * 118

    lines.append(separator)
    lines.append(
        'UCFT T360 GS BUCKLE NATIVE CAE RECONSTRUCTION AUDIT v1'
    )
    lines.append('Time: %s' % safe_str(datetime.datetime.now()))
    lines.append('Status: %s' % status)
    lines.append(separator)
    lines.append('')

    lines.append('SAFETY / PROVENANCE')
    lines.append('-' * 118)
    lines.append('Current CAE: %s' % current_cae)
    lines.append(
        'Forensic Stage-D closure ZIP SHA256: %s'
        % FORENSIC_STAGE_D_CLOSURE_ZIP_SHA256
    )
    lines.append('openMdb called: FALSE')
    lines.append('CAE save/saveAs called: FALSE')
    lines.append('Data Check submitted: FALSE')
    lines.append('Analysis submitted: FALSE')
    lines.append(
        'KeywordBlock synchVersions calls: %s'
        % safe_str(
            keyword_audit.get(
                'data',
                {},
            ).get(
                'synch_versions_calls'
            )
            if keyword_audit
            else None
        )
    )
    lines.append('')

    lines.append('SOURCE MODELS')
    lines.append('-' * 118)
    lines.extend(
        mapping_lines(
            source_validation,
            '  ',
        )
    )
    lines.append('')

    lines.append('TRANSACTION REPOSITORIES')
    lines.append('-' * 118)
    lines.append('Initial Models: %s' % safe_str(initial_models))
    lines.append('Final Models: %s' % safe_str(final_models))
    lines.append('Initial Jobs: %s' % safe_str(initial_jobs))
    lines.append('Final Jobs: %s' % safe_str(final_jobs))
    lines.append('')

    lines.append('OPERATION LOG')
    lines.append('-' * 118)

    if operation_log:
        for item in operation_log:
            lines.append('- ' + safe_str(item))
    else:
        lines.append('NONE')

    lines.append('')

    sections = [
        ('BODY CLEANUP', cleanup_data),
        ('GS PART COPY', gs_part_data),
        ('GS INSTANCE GEOMETRY', gs_instance_data),
        ('GS MEMBER REGIONS', gs_region_data),
        ('REFERENCE POINTS', rp_data),
        ('GS CONSTRAINTS', constraint_data),
        ('BOUNDARY CONDITIONS', bc_data),
        ('UNIT LOAD', load_data),
        ('OUTPUT REQUESTS', output_data),
        ('PART MESH AUDIT', part_audit),
        ('INSTANCE AUDIT', instance_audit),
        ('NATIVE RELATION AUDIT', relation_audit),
        ('FINAL KEYWORDBLOCK AUDIT', keyword_audit),
    ]

    for title, data in sections:
        lines.append(title)
        lines.append('-' * 118)
        lines.extend(mapping_lines(data, '  '))
        lines.append('')

    lines.append('ROLLBACK ACTIONS')
    lines.append('-' * 118)

    if rollback_actions:
        for item in rollback_actions:
            lines.append('- ' + safe_str(item))
    else:
        lines.append('NONE')

    lines.append('')

    lines.append('FAILURE')
    lines.append('-' * 118)
    lines.append(failure_text if failure_text else 'NONE')
    lines.append('')

    lines.append('FINAL DECISION')
    lines.append('-' * 118)

    if status == 'PASS':
        lines.append('NATIVE_MODEL_BUILD_PASS = TRUE')
        lines.append('MODEL_BUILD_AUTHORIZED = TRUE')
        lines.append('CAE_SAVED = FALSE')
        lines.append('ANALYSIS_SUBMITTED = FALSE')
        lines.append(
            'User must manually inspect and save the current CAE.'
        )
    else:
        lines.append('NATIVE_MODEL_BUILD_PASS = FALSE')
        lines.append('MODEL_BUILD_AUTHORIZED = FALSE')
        lines.append('CAE_SAVED = FALSE')
        lines.append('ANALYSIS_SUBMITTED = FALSE')

    lines.append(separator)

    return '\n'.join(lines) + '\n'


# =============================================================================
# 9. Main
# =============================================================================

def main():
    ensure_dir(OUTPUT_DIR)
    stamp = now_stamp()
    audit_path = os.path.join(
        OUTPUT_DIR,
        'UCFT_T360_GS_BUCKLE_NATIVE_BUILD_AUDIT_v1_%s.txt'
        % stamp,
    )

    current_cae = safe_str(
        safe_getattr(mdb, 'pathName', '')
    )
    initial_models = sorted(repo_keys(mdb.models))
    initial_jobs = sorted(repo_keys(mdb.jobs))

    created_model = False
    created_job = False
    rollback_actions = []
    operation_log = []

    source_validation = None
    cleanup_data = None
    gs_part_data = None
    gs_instance_data = None
    gs_region_data = None
    rp_data = None
    constraint_data = None
    bc_data = None
    load_data = None
    output_data = None
    part_audit = None
    instance_audit = None
    relation_audit = None
    keyword_audit = None
    failure_text = None
    status = 'FAIL'

    try:
        progress('Validating current CAE and source Models...')
        source_validation = validate_current_cae_and_sources()

        if not source_validation['pass']:
            raise RuntimeError(
                'Source validation failed:\n'
                + '\n'.join(source_validation['errors'])
            )

        progress(
            'Copying T360 Buckle Model natively: %s -> %s'
            % (
                BODY_SOURCE_MODEL,
                TARGET_MODEL_NAME,
            )
        )
        mdb.Model(
            name=TARGET_MODEL_NAME,
            objectToCopy=mdb.models[BODY_SOURCE_MODEL],
        )
        created_model = True
        operation_log.append(
            'Copied native body Model from %s.'
            % BODY_SOURCE_MODEL
        )

        target_model = mdb.models[TARGET_MODEL_NAME]
        gs_source_model = mdb.models[GS_SOURCE_MODEL]

        cleanup_data = clean_native_body_model(
            target_model,
            operation_log,
        )

        progress('Copying GS Part and source section natively...')
        gs_part_data = copy_gs_part(
            target_model,
            gs_source_model,
            operation_log,
        )

        progress('Creating GS Instances...')
        gs_instance_data = create_gs_instances(
            target_model,
            operation_log,
        )

        progress('Cloning GS tie-band and midline members...')
        gs_region_data = clone_gs_member_regions(
            target_model,
            gs_source_model,
            operation_log,
        )

        progress('Creating GS Reference Points...')
        rp_data = {}

        for set_name in [RP_LOAD_SET, RP_FIX_SET]:
            rp_data[set_name] = (
                create_reference_point_and_set(
                    target_model.rootAssembly,
                    set_name,
                    EXPECTED_RP_COORDINATES[set_name],
                    operation_log,
                )
            )

        progress('Creating four Ties and two Couplings...')
        constraint_data = create_gs_constraints(
            target_model,
            operation_log,
        )

        progress('Rebuilding Buckle boundary conditions...')
        bc_data = rebuild_boundary_conditions(
            target_model,
            operation_log,
        )

        progress('Creating native unit CF3 load...')
        load_data = create_unit_reference_load(
            target_model,
            operation_log,
        )

        progress('Sanitizing native output requests...')
        output_data = sanitize_output_requests(
            target_model,
            operation_log,
        )

        target_model.rootAssembly.regenerate()

        progress('Running final native Model audit...')
        part_audit = audit_part_mesh(target_model)
        instance_audit = audit_instance_distribution(
            target_model
        )
        relation_audit = audit_native_relations(
            target_model
        )

        native_errors = []
        native_errors.extend(part_audit['errors'])
        native_errors.extend(instance_audit['errors'])
        native_errors.extend(relation_audit['errors'])

        if native_errors:
            raise RuntimeError(
                'Final native Model audit failed:\n'
                + '\n'.join(native_errors)
            )

        progress(
            'Synchronizing KeywordBlock exactly once and applying '
            'final non-native output/input edits...'
        )
        keyword_audit = finalize_and_audit_keyword_block(
            target_model
        )

        if not keyword_audit['pass']:
            raise RuntimeError(
                'Final KeywordBlock audit failed:\n'
                + '\n'.join(keyword_audit['errors'])
            )

        # No Model edits after synchVersions.
        progress('Creating model-based Job...')
        create_model_based_job(operation_log)
        created_job = True

        final_models = sorted(repo_keys(mdb.models))
        final_jobs = sorted(repo_keys(mdb.jobs))

        expected_models = sorted(
            initial_models + [TARGET_MODEL_NAME]
        )
        expected_jobs = sorted(
            initial_jobs + [TARGET_JOB_NAME]
        )

        if final_models != expected_models:
            raise RuntimeError(
                'Unexpected Model repository mutation. '
                'Initial=%s Final=%s Expected=%s'
                % (
                    safe_str(initial_models),
                    safe_str(final_models),
                    safe_str(expected_models),
                )
            )

        if final_jobs != expected_jobs:
            raise RuntimeError(
                'Unexpected Job repository mutation. '
                'Initial=%s Final=%s Expected=%s'
                % (
                    safe_str(initial_jobs),
                    safe_str(final_jobs),
                    safe_str(expected_jobs),
                )
            )

        job = mdb.jobs[TARGET_JOB_NAME]
        job_model = safe_str(
            safe_getattr(job, 'model', '')
        )

        if job_model != TARGET_MODEL_NAME:
            raise RuntimeError(
                'Job model=%s; expected=%s.'
                % (
                    job_model,
                    TARGET_MODEL_NAME,
                )
            )

        status = 'PASS'

        report = render_audit(
            status,
            current_cae,
            initial_models,
            initial_jobs,
            source_validation,
            operation_log,
            cleanup_data,
            gs_part_data,
            gs_instance_data,
            gs_region_data,
            rp_data,
            constraint_data,
            bc_data,
            load_data,
            output_data,
            part_audit,
            instance_audit,
            relation_audit,
            keyword_audit,
            final_models,
            final_jobs,
            rollback_actions,
            failure_text,
        )
        write_new_text(audit_path, report)

        print('=' * 118)
        print('UCFT T360 GS BUCKLE NATIVE CAE MODEL BUILD: PASS')
        print('Model created: %s' % TARGET_MODEL_NAME)
        print('Model-based Job created: %s' % TARGET_JOB_NAME)
        print('Audit: %s' % audit_path)
        print('CAE_SAVED = FALSE')
        print('ANALYSIS_SUBMITTED = FALSE')
        print('Please inspect the Model Tree and save the CAE manually.')
        print('=' * 118)

    except Exception:
        failure_text = traceback.format_exc()

        rollback_current_run(
            created_model,
            created_job,
            rollback_actions,
        )

        final_models = sorted(repo_keys(mdb.models))
        final_jobs = sorted(repo_keys(mdb.jobs))

        report = render_audit(
            'FAIL',
            current_cae,
            initial_models,
            initial_jobs,
            source_validation,
            operation_log,
            cleanup_data,
            gs_part_data,
            gs_instance_data,
            gs_region_data,
            rp_data,
            constraint_data,
            bc_data,
            load_data,
            output_data,
            part_audit,
            instance_audit,
            relation_audit,
            keyword_audit,
            final_models,
            final_jobs,
            rollback_actions,
            failure_text,
        )

        try:
            write_new_text(audit_path, report)
        except Exception:
            pass

        print('=' * 118)
        print('UCFT T360 GS BUCKLE NATIVE CAE MODEL BUILD: FAIL')
        print(failure_text)
        print('Audit: %s' % audit_path)
        print(
            'Only the target Model/Job created by this run were eligible '
            'for rollback.'
        )
        print('No pre-existing Model or Job was deleted.')
        print('No CAE save/saveAs was called.')
        print('No Data Check or analysis was submitted.')
        print('=' * 118)


main()

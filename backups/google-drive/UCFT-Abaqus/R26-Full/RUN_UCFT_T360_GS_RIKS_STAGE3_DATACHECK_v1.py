# -*- coding: mbcs -*-
"""
RUN_UCFT_T360_GS_RIKS_STAGE3_DATACHECK_v1.py

Submit exactly one Abaqus/Standard Data Check for the completed native
T360 GS elastoplastic Static-Riks Model and its existing model-based Job.

Existing objects
----------------
Model:
    UCFT_T360_GS_RIKS

Job:
    Job_UCFT_T360_GS_RIKS

Imperfection source:
    C:\03SCI\abaqus-UCFT test\new temp\
    Job_UCFT_T360_GS_BUCKLE.fil

Submission contract
-------------------
    job.submit(consistencyChecking=OFF, datacheckJob=True)

The script never submits a full nonlinear analysis.

Safety
------
- No openMdb.
- No ModelFromInputFile.
- No JobFromInputFile.
- No Model/Job creation or edit.
- No KeywordBlock synchronization or edit.
- No save or saveAs.
- No full-analysis submission.
- No automatic deletion or overwrite of prior Riks result files.
"""

from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *

import datetime
import os
import re
import sys
import traceback


ROOT_DIR = r'C:\03SCI\abaqus-UCFT test'
WORK_DIR = os.path.join(ROOT_DIR, 'new temp')
EXPECTED_CAE = os.path.join(ROOT_DIR, 'GS_boundary.cae')

MODEL_NAME = 'UCFT_T360_GS_RIKS'
JOB_NAME = 'Job_UCFT_T360_GS_RIKS'
STEP_NAME = 'Step-1'

BUCKLE_JOB_NAME = 'Job_UCFT_T360_GS_BUCKLE'
BUCKLE_FIL_PATH = os.path.join(
    WORK_DIR,
    BUCKLE_JOB_NAME + '.fil',
)

EXISTING_INPUT_PATH = os.path.join(
    WORK_DIR,
    JOB_NAME + '.inp',
)

EXPECTED_COUNTS = {
    'parts': 5,
    'active_instances': 28,
    'zero_mesh_instances': 0,
    'constraints': 47,
    'interactions': 12,
    'interaction_properties': 2,
    'boundary_conditions': 3,
    'loads': 0,
    'non_initial_steps': 1,
}

EXPECTED_BC_NAMES = ['BC-1', 'BC-2', 'BC-4']
EXPECTED_CONTACT_IDS = list(range(45, 57))

EXPECTED_RIKS = {
    'procedureType': 'STATIC_RIKS',
    'nlgeom': 'ON',
    'initialArcInc': 0.01,
    'minArcInc': 1.0e-7,
    'maxArcInc': 0.05,
    'totalArcLength': 1.0,
    'maxLPF': 1.2,
    'maxNumInc': 1000,
    'maximumDisplacement': 15.0,
}

EXPECTED_NUM_CPUS = 20
EXPECTED_NUM_DOMAINS = 20

RESULT_EXTENSIONS = [
    '.dat',
    '.msg',
    '.sta',
    '.log',
    '.com',
    '.prt',
    '.sim',
    '.odb',
    '.res',
    '.fil',
    '.mdl',
    '.stt',
    '.023',
    '.ipm',
    '.lck',
]

TEXT_EXTENSIONS = [
    '.dat',
    '.msg',
    '.sta',
    '.log',
    '.com',
    '.prt',
]

STRONG_ERROR_PATTERNS = [
    r'\*\*\*ERROR',
    r'ABAQUS/STANDARD ANALYSIS EXITED WITH AN ERROR',
    r'ABAQUS ERROR',
    r'THE ANALYSIS HAS BEEN TERMINATED',
    r'ANALYSIS TERMINATED',
    r'SYSTEM ERROR',
    r'FATAL ERROR',
    r'INPUT FILE PROCESSOR EXITED WITH AN ERROR',
    r'ERROR IN JOB',
]

COMPLETION_PATTERNS = [
    r'DATA CHECK COMPLETED',
    r'CHECK COMPLETED',
    r'ANALYSIS INPUT FILE PROCESSOR COMPLETED',
    r'COMPLETED SUCCESSFULLY',
]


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


def now_stamp():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S')


def progress(message):
    print(
        '[%s][T360 GS RIKS DATACHECK] %s'
        % (
            datetime.datetime.now().strftime('%H:%M:%S'),
            message,
        )
    )


def write_new_text(path, text):
    if os.path.exists(path):
        raise RuntimeError(
            'Refusing to overwrite existing audit file: %s'
            % path
        )

    with open(path, 'wb') as stream:
        if sys.version_info[0] < 3:
            stream.write(text)
        else:
            stream.write(text.encode('utf-8'))


def read_text(path):
    with open(path, 'rb') as stream:
        raw = stream.read()

    for encoding in ['utf-8', 'mbcs', 'latin-1']:
        try:
            return raw.decode(encoding)
        except Exception:
            pass

    return safe_str(raw)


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
        'non_initial_steps': non_initial_steps,
    }


def approximately_equal(actual, expected, tolerance=1.0e-12):
    try:
        return abs(float(actual) - float(expected)) <= tolerance
    except Exception:
        return False


def validate_existing_input():
    errors = []
    data = {
        'path': EXISTING_INPUT_PATH,
        'exists': os.path.isfile(EXISTING_INPUT_PATH),
        'size': None,
        'checks': {},
    }

    if not data['exists']:
        errors.append(
            'Existing audited Riks input is missing: %s.'
            % EXISTING_INPUT_PATH
        )
        return {
            'pass': False,
            'errors': errors,
            'data': data,
        }

    data['size'] = os.path.getsize(EXISTING_INPUT_PATH)
    text = read_text(EXISTING_INPUT_PATH)
    upper = text.upper()

    checks = {
        'static_riks': '*STATIC, RIKS' in upper,
        'imperfection': (
            '*IMPERFECTION, FILE=JOB_UCFT_T360_GS_BUCKLE, STEP=1'
            in upper
        ),
        'mode1_scale4125': bool(
            re.search(
                r'(?m)^\s*1\s*,\s*4\.125(?:0*)?\s*$',
                text,
            )
        ),
        'reference_u3_15': bool(
            re.search(
                r'(?mi)^\s*RP_LOAD_GS\s*,\s*3\s*,\s*3\s*,\s*15(?:\.0*)?\s*$',
                text,
            )
        ),
        'no_buckle': '*BUCKLE' not in upper,
        'no_cload': '*CLOAD' not in upper,
        'no_node_file': '*NODE FILE' not in upper,
        'no_conflicts': '*CONFLICTS' not in upper,
    }
    data['checks'] = checks

    for name in checks:
        if not checks[name]:
            errors.append(
                'Existing input check failed: %s.'
                % name
            )

    return {
        'pass': not errors,
        'errors': errors,
        'data': data,
    }


def validate_pre_submission():
    errors = []
    data = {
        'current_cae': safe_str(
            safe_getattr(mdb, 'pathName', '')
        ),
        'model_names': sorted(repo_keys(mdb.models)),
        'job_names': sorted(repo_keys(mdb.jobs)),
        'buckling_fil': {
            'path': BUCKLE_FIL_PATH,
            'exists': os.path.isfile(BUCKLE_FIL_PATH),
            'size': (
                os.path.getsize(BUCKLE_FIL_PATH)
                if os.path.isfile(BUCKLE_FIL_PATH)
                else None
            ),
        },
    }

    current_norm = os.path.normcase(
        os.path.abspath(data['current_cae'])
    )
    expected_norm = os.path.normcase(
        os.path.abspath(EXPECTED_CAE)
    )

    if current_norm != expected_norm:
        errors.append(
            'Current CAE=%s; expected=%s.'
            % (
                data['current_cae'],
                EXPECTED_CAE,
            )
        )

    if MODEL_NAME not in repo_keys(mdb.models):
        errors.append(
            'Required Riks Model is missing: %s.'
            % MODEL_NAME
        )

    if JOB_NAME not in repo_keys(mdb.jobs):
        errors.append(
            'Required model-based Riks Job is missing: %s.'
            % JOB_NAME
        )

    if not os.path.isfile(BUCKLE_FIL_PATH):
        errors.append(
            'Imperfection source .fil is missing: %s.'
            % BUCKLE_FIL_PATH
        )
    elif os.path.getsize(BUCKLE_FIL_PATH) <= 0:
        errors.append(
            'Imperfection source .fil is empty: %s.'
            % BUCKLE_FIL_PATH
        )

    input_audit = validate_existing_input()
    data['existing_input_audit'] = input_audit

    if not input_audit['pass']:
        errors.extend(input_audit['errors'])

    if errors:
        return {
            'pass': False,
            'errors': errors,
            'data': data,
        }

    model = mdb.models[MODEL_NAME]
    job = mdb.jobs[JOB_NAME]
    counts = model_counts(model)
    data['model_counts'] = counts

    for key in EXPECTED_COUNTS:
        actual = counts.get(key)
        expected = EXPECTED_COUNTS[key]

        if actual != expected:
            errors.append(
                'Model %s=%s; expected=%s.'
                % (
                    key,
                    safe_str(actual),
                    safe_str(expected),
                )
            )

    bc_names = sorted(repo_keys(model.boundaryConditions))
    load_names = sorted(repo_keys(model.loads))

    data['boundary_condition_names'] = bc_names
    data['load_names'] = load_names

    if bc_names != EXPECTED_BC_NAMES:
        errors.append(
            'BC names=%s; expected=%s.'
            % (
                safe_str(bc_names),
                safe_str(EXPECTED_BC_NAMES),
            )
        )

    if load_names:
        errors.append(
            'Riks Model contains Loads; expected none: %s.'
            % safe_str(load_names)
        )

    interaction_ids = []

    for name in repo_keys(model.interactions):
        cp_id = extract_cp_id(name)

        if cp_id is not None:
            interaction_ids.append(cp_id)

    interaction_ids.sort()
    data['interaction_ids'] = interaction_ids

    if interaction_ids != EXPECTED_CONTACT_IDS:
        errors.append(
            'Contact Pair IDs=%s; expected=%s.'
            % (
                safe_str(interaction_ids),
                safe_str(EXPECTED_CONTACT_IDS),
            )
        )

    if STEP_NAME not in repo_keys(model.steps):
        errors.append(
            'Riks Step is missing: %s.'
            % STEP_NAME
        )
    else:
        step = model.steps[STEP_NAME]
        step_data = {
            'procedureType': safe_str(
                safe_getattr(step, 'procedureType', '')
            ).upper(),
            'nlgeom': safe_str(
                safe_getattr(step, 'nlgeom', '')
            ).upper(),
            'initialArcInc': safe_getattr(
                step,
                'initialArcInc',
                None,
            ),
            'minArcInc': safe_getattr(
                step,
                'minArcInc',
                None,
            ),
            'maxArcInc': safe_getattr(
                step,
                'maxArcInc',
                None,
            ),
            'totalArcLength': safe_getattr(
                step,
                'totalArcLength',
                None,
            ),
            'maxLPF': safe_getattr(
                step,
                'maxLPF',
                None,
            ),
            'maxNumInc': safe_getattr(
                step,
                'maxNumInc',
                None,
            ),
            'maximumDisplacement': safe_getattr(
                step,
                'maximumDisplacement',
                None,
            ),
            'matrixStorage': safe_str(
                safe_getattr(step, 'matrixStorage', '')
            ),
        }
        data['step'] = step_data

        if (
            step_data['procedureType']
            != EXPECTED_RIKS['procedureType']
        ):
            errors.append(
                'Step procedure=%s; expected STATIC_RIKS.'
                % step_data['procedureType']
            )

        if step_data['nlgeom'] != EXPECTED_RIKS['nlgeom']:
            errors.append(
                'Step NLGEOM=%s; expected ON.'
                % step_data['nlgeom']
            )

        for key in [
            'initialArcInc',
            'minArcInc',
            'maxArcInc',
            'totalArcLength',
            'maxLPF',
            'maximumDisplacement',
        ]:
            if not approximately_equal(
                step_data[key],
                EXPECTED_RIKS[key],
            ):
                errors.append(
                    'Step %s=%s; expected=%s.'
                    % (
                        key,
                        safe_str(step_data[key]),
                        safe_str(EXPECTED_RIKS[key]),
                    )
                )

        try:
            parsed_max_num_inc = int(
                step_data['maxNumInc']
            )
        except Exception:
            parsed_max_num_inc = -1

        if parsed_max_num_inc != EXPECTED_RIKS['maxNumInc']:
            errors.append(
                'Step maxNumInc=%s; expected=%d.'
                % (
                    safe_str(step_data['maxNumInc']),
                    EXPECTED_RIKS['maxNumInc'],
                )
            )

    job_data = {
        'model': safe_str(
            safe_getattr(job, 'model', '')
        ),
        'status': safe_str(
            safe_getattr(job, 'status', '')
        ),
        'numCpus': safe_getattr(
            job,
            'numCpus',
            None,
        ),
        'numDomains': safe_getattr(
            job,
            'numDomains',
            None,
        ),
        'scratch': safe_str(
            safe_getattr(job, 'scratch', '')
        ),
        'repr': safe_str(job),
    }
    data['job'] = job_data

    if job_data['model'] != MODEL_NAME:
        errors.append(
            'Job model=%s; expected=%s.'
            % (
                job_data['model'],
                MODEL_NAME,
            )
        )

    if job_data['numCpus'] != EXPECTED_NUM_CPUS:
        errors.append(
            'Job numCpus=%s; expected=%d.'
            % (
                safe_str(job_data['numCpus']),
                EXPECTED_NUM_CPUS,
            )
        )

    if job_data['numDomains'] != EXPECTED_NUM_DOMAINS:
        errors.append(
            'Job numDomains=%s; expected=%d.'
            % (
                safe_str(job_data['numDomains']),
                EXPECTED_NUM_DOMAINS,
            )
        )

    status_upper = job_data['status'].upper()

    for forbidden_status in [
        'SUBMITTED',
        'RUNNING',
        'CHECK_RUNNING',
    ]:
        if forbidden_status in status_upper:
            errors.append(
                'Riks Job is already active: %s.'
                % job_data['status']
            )

    return {
        'pass': not errors,
        'errors': errors,
        'data': data,
    }


def snapshot_result_files():
    result = {}

    for extension in RESULT_EXTENSIONS:
        path = os.path.join(
            WORK_DIR,
            JOB_NAME + extension,
        )

        if not os.path.exists(path):
            continue

        stat = os.stat(path)
        result[path] = {
            'size': stat.st_size,
            'mtime': stat.st_mtime,
        }

    return result


def conflicting_result_files(snapshot):
    conflicts = []

    for path in sorted(snapshot.keys()):
        extension = os.path.splitext(path)[1].lower()

        # The builder intentionally wrote the audited .inp. It is allowed.
        if extension == '.inp':
            continue

        conflicts.append(path)

    return conflicts


def warning_blocks(text, source_path):
    """
    Count each Abaqus ***WARNING block exactly once.
    """
    lines = text.splitlines()
    blocks = []
    current = None
    start_line = None

    for index, line in enumerate(lines, 1):
        stripped = line.strip()
        upper = stripped.upper()

        if '***WARNING' in upper:
            if current is not None:
                blocks.append({
                    'source': source_path,
                    'start_line': start_line,
                    'text': '\n'.join(current),
                })

            current = [stripped]
            start_line = index
            continue

        if current is None:
            continue

        if (
            '***ERROR' in upper
            or '***NOTE' in upper
            or '***WARNING' in upper
        ):
            blocks.append({
                'source': source_path,
                'start_line': start_line,
                'text': '\n'.join(current),
            })
            current = None
            start_line = None
            continue

        if stripped == '':
            blocks.append({
                'source': source_path,
                'start_line': start_line,
                'text': '\n'.join(current),
            })
            current = None
            start_line = None
            continue

        current.append(stripped)

    if current is not None:
        blocks.append({
            'source': source_path,
            'start_line': start_line,
            'text': '\n'.join(current),
        })

    return blocks


def classify_warning(text):
    upper = text.upper()

    if (
        'WILL NOT BE TIED TO THE MASTER' in upper
        or 'MISSING INTERSECTION' in upper
    ):
        return 'tie_missing_intersection'

    if (
        'USED MORE THAN ONCE AS A SLAVE NODE' in upper
        or 'USED MORE THAN ONCE AS A SECONDARY NODE' in upper
    ):
        return 'tie_repeated_secondary_node'

    if (
        'REVERTED BACK TO TYPE NODE-TO-SURFACE' in upper
    ):
        return 'tie_reverted_to_node_to_surface'

    if (
        'DEGREE OF FREEDOM' in upper
        and 'IS NOT ACTIVE ON NODE' in upper
    ):
        return 'inactive_dof'

    if (
        'OUTPUT REQUEST' in upper
        and 'IS NOT AVAILABLE' in upper
    ):
        return 'output_unavailable'

    if (
        'OUTPUT REQUEST' in upper
        and 'IS NOT VALID' in upper
    ):
        return 'output_invalid'

    if 'IMPERFECTION' in upper:
        return 'imperfection'

    if 'CONTACT' in upper:
        return 'contact'

    if 'ORIENTATION' in upper or 'ELEMENT NORMAL' in upper:
        return 'orientation'

    return 'other'


def collect_text_results():
    files = {}

    for extension in TEXT_EXTENSIONS:
        path = os.path.join(
            WORK_DIR,
            JOB_NAME + extension,
        )

        if not os.path.isfile(path):
            continue

        files[path] = read_text(path)

    return files


def analyze_text_results(files):
    strong_errors = []
    completion_markers = []
    warning_summary = {}
    warning_examples = {}
    warning_total = 0

    for path in sorted(files.keys()):
        text = files[path]
        lines = text.splitlines()

        for line_number, line in enumerate(lines, 1):
            upper = line.upper()
            benign_zero_errors = bool(
                re.search(r'\b0\s+ERRORS?\b', upper)
            )

            for pattern in STRONG_ERROR_PATTERNS:
                if (
                    re.search(pattern, upper)
                    and not benign_zero_errors
                ):
                    strong_errors.append({
                        'file': path,
                        'line_number': line_number,
                        'line': line.strip(),
                        'pattern': pattern,
                    })

            for pattern in COMPLETION_PATTERNS:
                if re.search(pattern, upper):
                    completion_markers.append({
                        'file': path,
                        'line_number': line_number,
                        'line': line.strip(),
                        'pattern': pattern,
                    })

        blocks = warning_blocks(text, path)
        warning_total += len(blocks)

        for block in blocks:
            category = classify_warning(block['text'])
            warning_summary[category] = (
                warning_summary.get(category, 0) + 1
            )

            if category not in warning_examples:
                warning_examples[category] = block

    return {
        'strong_errors': strong_errors,
        'completion_markers': completion_markers,
        'warning_block_count': warning_total,
        'warning_categories': warning_summary,
        'warning_examples': warning_examples,
    }


def job_messages(job):
    messages = []

    try:
        for index, message in enumerate(job.messages):
            messages.append({
                'index': index,
                'type': safe_str(
                    safe_getattr(message, 'type', '')
                ),
                'text': safe_str(
                    safe_getattr(message, 'data', message)
                ),
                'repr': safe_str(message),
            })
    except Exception as exc:
        messages.append({
            'index': None,
            'type': 'READ_ERROR',
            'text': safe_str(exc),
            'repr': None,
        })

    return messages


def mapping_lines(value, indent=''):
    lines = []

    if value is None:
        lines.append(indent + 'NONE')
        return lines

    if isinstance(value, dict):
        for key in sorted(value.keys()):
            item = value[key]

            if isinstance(item, dict):
                lines.append(
                    indent + safe_str(key) + ':'
                )
                lines.extend(
                    mapping_lines(
                        item,
                        indent + '  ',
                    )
                )
            else:
                lines.append(
                    indent
                    + safe_str(key)
                    + ': '
                    + safe_str(item)
                )
    else:
        lines.append(indent + safe_str(value))

    return lines


def render_report(
    status,
    preflight,
    files_before,
    files_after,
    submission,
    text_analysis,
    messages,
    failure_text,
):
    separator = '=' * 118
    lines = []

    lines.append(separator)
    lines.append(
        'UCFT T360 GS ELASTOPLASTIC STATIC-RIKS '
        'DATA CHECK AUDIT v1'
    )
    lines.append('Status: %s' % status)
    lines.append(
        'Time: %s'
        % safe_str(datetime.datetime.now())
    )
    lines.append(separator)
    lines.append('')

    lines.append('SCOPE')
    lines.append('-' * 118)
    lines.append(
        'One Abaqus/Standard Data Check for the existing '
        'elastoplastic Static-Riks Job.'
    )
    lines.append(
        'No full nonlinear analysis was submitted.'
    )
    lines.append('')

    lines.append('SAFETY')
    lines.append('-' * 118)
    lines.append('Model/Job edited: FALSE')
    lines.append('KeywordBlock synchronized/edited: FALSE')
    lines.append('CAE save/saveAs called: FALSE')
    lines.append('Full analysis submitted: FALSE')
    lines.append(
        'Data Check call: '
        'job.submit(consistencyChecking=OFF, datacheckJob=True)'
    )
    lines.append('')

    sections = [
        ('PRE-SUBMISSION VALIDATION', preflight),
        ('FILES BEFORE DATA CHECK', files_before),
        ('FILES AFTER DATA CHECK', files_after),
        ('SUBMISSION / STATUS', submission),
        ('JOB MESSAGES', messages),
        ('TEXT RESULT ANALYSIS', text_analysis),
    ]

    for title, value in sections:
        lines.append(title)
        lines.append('-' * 118)
        lines.extend(mapping_lines(value, '  '))
        lines.append('')

    lines.append('FAILURE')
    lines.append('-' * 118)
    lines.append(
        failure_text if failure_text else 'NONE'
    )
    lines.append('')

    lines.append('FINAL DECISION')
    lines.append('-' * 118)

    if status == 'PASS':
        lines.append('RIKS_DATACHECK_PASS = TRUE')
        lines.append('FULL_ANALYSIS_SUBMITTED = FALSE')
        lines.append('MODEL_AND_JOB_RETAINED = TRUE')
        lines.append(
            'FULL_ANALYSIS_AUTHORIZED = FALSE'
        )
        lines.append(
            'NEXT_ACTION = REVIEW_RIKS_DATACHECK_WARNINGS'
        )
    else:
        lines.append('RIKS_DATACHECK_PASS = FALSE')
        lines.append('FULL_ANALYSIS_SUBMITTED = FALSE')
        lines.append('MODEL_AND_JOB_RETAINED = TRUE')
        lines.append(
            'FULL_ANALYSIS_AUTHORIZED = FALSE'
        )
        lines.append(
            'NEXT_ACTION = DIAGNOSE_RIKS_DATACHECK_FAILURE'
        )

    lines.append('CAE_SAVED_BY_SCRIPT = FALSE')
    lines.append(separator)

    return '\n'.join(lines) + '\n'


def main():
    ensure_dir(WORK_DIR)

    stamp = now_stamp()
    audit_path = os.path.join(
        WORK_DIR,
        (
            'UCFT_T360_GS_RIKS_DATACHECK_AUDIT_v1_'
            + stamp
            + '.txt'
        ),
    )

    preflight = None
    files_before = None
    files_after = None
    submission = {}
    text_analysis = None
    messages = None
    failure_text = None
    original_cwd = os.getcwd()

    try:
        progress(
            'Validating completed Riks Model, Job, input, and imperfection source...'
        )
        preflight = validate_pre_submission()

        if not preflight['pass']:
            raise RuntimeError(
                'Pre-submission validation failed:\n'
                + '\n'.join(preflight['errors'])
            )

        files_before = snapshot_result_files()
        conflicts = conflicting_result_files(
            files_before
        )
        submission[
            'preexisting_conflicting_result_files'
        ] = conflicts

        if conflicts:
            raise RuntimeError(
                'Existing Riks result files would make the Data Check '
                'non-isolated:\n'
                + '\n'.join(conflicts)
            )

        job = mdb.jobs[JOB_NAME]
        submission['status_before'] = safe_str(
            safe_getattr(job, 'status', '')
        )
        submission['working_directory'] = WORK_DIR
        submission['submit_mode'] = 'DATACHECK_ONLY'
        submission['consistencyChecking'] = 'OFF'
        submission['datacheckJob'] = True
        submission['numCpus'] = safe_getattr(
            job,
            'numCpus',
            None,
        )
        submission['numDomains'] = safe_getattr(
            job,
            'numDomains',
            None,
        )

        os.chdir(WORK_DIR)

        progress(
            'Submitting Abaqus/Standard Riks Data Check only...'
        )
        job.submit(
            consistencyChecking=OFF,
            datacheckJob=True,
        )

        submission[
            'status_immediately_after_submit'
        ] = safe_str(
            safe_getattr(job, 'status', '')
        )

        progress('Waiting for Riks Data Check completion...')
        job.waitForCompletion()

        submission['status_after_wait'] = safe_str(
            safe_getattr(job, 'status', '')
        )
        messages = job_messages(job)

        os.chdir(original_cwd)

        files_after = snapshot_result_files()
        text_files = collect_text_results()
        text_analysis = analyze_text_results(
            text_files
        )

        submission['text_result_files'] = sorted(
            text_files.keys()
        )
        submission['strong_error_count'] = len(
            text_analysis['strong_errors']
        )
        submission['warning_block_count'] = (
            text_analysis['warning_block_count']
        )
        submission['completion_marker_count'] = len(
            text_analysis['completion_markers']
        )

        final_status = submission[
            'status_after_wait'
        ].upper()

        status_pass = (
            'CHECK_COMPLETED' in final_status
            or final_status == 'COMPLETED'
        )

        if not status_pass:
            raise RuntimeError(
                'Riks Data Check status=%s; expected '
                'CHECK_COMPLETED or COMPLETED.'
                % submission['status_after_wait']
            )

        if text_analysis['strong_errors']:
            raise RuntimeError(
                'Strong error markers were found in Riks '
                'Data Check result files.'
            )

        if not text_files:
            raise RuntimeError(
                'No Riks Data Check text result files were found.'
            )

        report = render_report(
            'PASS',
            preflight,
            files_before,
            files_after,
            submission,
            text_analysis,
            messages,
            failure_text,
        )
        write_new_text(audit_path, report)

        print('=' * 118)
        print(
            'UCFT T360 GS ELASTOPLASTIC STATIC-RIKS '
            'DATA CHECK: PASS'
        )
        print('RIKS_DATACHECK_PASS = TRUE')
        print('FULL_ANALYSIS_SUBMITTED = FALSE')
        print(
            'Final Job status: %s'
            % submission['status_after_wait']
        )
        print(
            'Actual warning blocks: %d'
            % submission['warning_block_count']
        )
        print('Audit: %s' % audit_path)
        print('CAE_SAVED_BY_SCRIPT = FALSE')
        print(
            'Review all Riks Data Check warnings before '
            'authorizing the full nonlinear analysis.'
        )
        print('=' * 118)

    except Exception:
        failure_text = traceback.format_exc()

        try:
            os.chdir(original_cwd)
        except Exception:
            pass

        if files_after is None:
            files_after = snapshot_result_files()

        if messages is None:
            if JOB_NAME in repo_keys(mdb.jobs):
                messages = job_messages(
                    mdb.jobs[JOB_NAME]
                )
            else:
                messages = []

        if text_analysis is None:
            try:
                text_analysis = analyze_text_results(
                    collect_text_results()
                )
            except Exception:
                text_analysis = {
                    'strong_errors': [],
                    'completion_markers': [],
                    'warning_block_count': 0,
                    'warning_categories': {},
                    'warning_examples': {},
                }

        if (
            JOB_NAME in repo_keys(mdb.jobs)
            and 'status_after_wait' not in submission
        ):
            submission['status_on_failure'] = safe_str(
                safe_getattr(
                    mdb.jobs[JOB_NAME],
                    'status',
                    '',
                )
            )

        report = render_report(
            'FAIL',
            preflight,
            files_before,
            files_after,
            submission,
            text_analysis,
            messages,
            failure_text,
        )

        try:
            write_new_text(audit_path, report)
        except Exception:
            pass

        print('=' * 118)
        print(
            'UCFT T360 GS ELASTOPLASTIC STATIC-RIKS '
            'DATA CHECK: FAIL'
        )
        print(failure_text)
        print('Audit: %s' % audit_path)
        print('FULL_ANALYSIS_SUBMITTED = FALSE')
        print('MODEL_AND_JOB_RETAINED = TRUE')
        print('CAE_SAVED_BY_SCRIPT = FALSE')
        print(
            'Do not submit the full Riks analysis. Send the '
            'console output and audit report for diagnosis.'
        )
        print('=' * 118)


main()

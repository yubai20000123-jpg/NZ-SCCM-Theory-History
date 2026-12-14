# -*- coding: mbcs -*-
"""
BUILD_UCFT_T360_GS_BUCKLE_NATIVE_STAGE4_FINALIZE_JOB_v1.py

Final native reconstruction stage for the existing Stage-3 Model.

Stage-4 actions
---------------
Before the one and only KeywordBlock synchronization:
1. Validate the complete native Model state.
2. Remove NFORC from native FieldOutputRequest variables when the R2019x
   object exposes a readable variables sequence.

Then:
3. Call keywordBlock.synchVersions() exactly once.
4. Perform only unavoidable keyword-level finalization:
      - remove active NFORC output tokens;
      - ensure exactly one literal unit *Cload:
            RP_LOAD_GS, 3, 1.
      - ensure *Node File, U for eigenmode transfer.
5. Audit the final input contract.
6. Create the model-based Job without submitting it.

Important boundary
------------------
No Model object is edited after keywordBlock.synchVersions(). KeywordBlock
replace/insert operations and Job creation are permitted after synchronization.

Safety
------
- No openMdb.
- No ModelFromInputFile.
- No save or saveAs.
- No Data Check.
- No analysis submission.
- No JobFromInputFile.
- Existing target Model is never deleted.
- On failure, a Job created by the current run is deleted. KeywordBlock edits
  are not automatically rolled back because R2019x provides no reliable
  transactional restore API for a synchronized KeywordBlock.
"""

from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *

import datetime
import hashlib
import os
import re
import sys
import traceback


ROOT_DIR = r'C:\03SCI\abaqus-UCFT test'
OUTPUT_DIR = os.path.join(ROOT_DIR, 'new temp')
EXPECTED_CAE = os.path.join(ROOT_DIR, 'GS_boundary.cae')

MODEL_NAME = 'UCFT_T360_GS_BUCKLE'
JOB_NAME = 'Job_UCFT_T360_GS_BUCKLE'
STEP_NAME = 'Step-1'

RP_LOAD_SET = 'RP_LOAD_GS'
RP_FIX_SET = 'RP_FIX_GS'
UNIT_LOAD_NAME = 'LOAD_RP_LOAD_GS_UNIT_CF3'

EXPECTED_CONTACT_IDS = list(range(45, 57))

EXPECTED_MODEL_COUNTS = {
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

EXPECTED_CONSTRAINT_TYPES = {
    'Tie': 44,
    'EmbeddedRegion': 1,
    'Coupling': 2,
}

EXPECTED_BC_NAMES = ['BC-1', 'BC-2', 'BC-4']
EXPECTED_LOAD_NAMES = [UNIT_LOAD_NAME]

REQUIRED_CONSTRAINT_NAMES = [
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
    'COUP_RP_LOAD_TO_GS_MIDLINE',
    'COUP_RP_FIX_TO_GS_MIDLINE',
]

OUTPUT_VARIABLE_KEYWORD_HEADS = [
    '*NODE FILE',
    '*EL FILE',
    '*ELEMENT FILE',
    '*NODE OUTPUT',
    '*ELEMENT OUTPUT',
    '*CONTACT OUTPUT',
    '*NODE PRINT',
    '*EL PRINT',
    '*ELEMENT PRINT',
    '*CONTACT FILE',
    '*CONTACT PRINT',
]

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
    '*SHELL TO SOLID COUPLING',
]

MEMORY_PERCENT = 90
NUM_CPUS = 1

FORENSIC_STAGE_D_CLOSURE_ZIP_SHA256 = (
    'AC7070780C6DDB211B6989D7AA89F5649B54A269D1C9F3368F9BE9FCDAA64C24'
)


try:
    string_types = (basestring,)
except NameError:
    string_types = (str,)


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
        '[%s][NATIVE STAGE 4] %s'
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


def sha256_text(text):
    digest = hashlib.sha256()

    if sys.version_info[0] < 3:
        digest.update(text)
    else:
        digest.update(text.encode('utf-8'))

    return digest.hexdigest().upper()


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
        'field_outputs': safe_len(
            repo_keys(model.fieldOutputRequests)
        ),
        'history_outputs': safe_len(
            repo_keys(model.historyOutputRequests)
        ),
        'assembly_sets': safe_len(repo_keys(assembly.sets)),
        'assembly_surfaces': safe_len(
            repo_keys(assembly.surfaces)
        ),
    }


def validate_stage3_model(model):
    errors = []
    data = {
        'counts': model_counts(model),
        'constraint_names': sorted(repo_keys(model.constraints)),
        'boundary_condition_names': sorted(
            repo_keys(model.boundaryConditions)
        ),
        'load_names': sorted(repo_keys(model.loads)),
        'field_output_names': sorted(
            repo_keys(model.fieldOutputRequests)
        ),
        'history_output_names': sorted(
            repo_keys(model.historyOutputRequests)
        ),
    }

    for key in EXPECTED_MODEL_COUNTS:
        actual = data['counts'].get(key)
        expected = EXPECTED_MODEL_COUNTS[key]

        if actual != expected:
            errors.append(
                'Stage-3 model %s=%s; expected=%s.'
                % (
                    key,
                    safe_str(actual),
                    safe_str(expected),
                )
            )

    if data['boundary_condition_names'] != EXPECTED_BC_NAMES:
        errors.append(
            'BoundaryCondition names=%s; expected=%s.'
            % (
                safe_str(data['boundary_condition_names']),
                safe_str(EXPECTED_BC_NAMES),
            )
        )

    if data['load_names'] != EXPECTED_LOAD_NAMES:
        errors.append(
            'Load names=%s; expected=%s.'
            % (
                safe_str(data['load_names']),
                safe_str(EXPECTED_LOAD_NAMES),
            )
        )

    for name in REQUIRED_CONSTRAINT_NAMES:
        if name not in repo_keys(model.constraints):
            errors.append(
                'Required final Constraint missing: %s.'
                % name
            )

    type_counts = {}

    for name in repo_keys(model.constraints):
        object_type = model.constraints[name].__class__.__name__
        type_counts[object_type] = type_counts.get(
            object_type,
            0,
        ) + 1

    data['constraint_type_counts'] = type_counts

    for object_type in EXPECTED_CONSTRAINT_TYPES:
        actual = type_counts.get(object_type, 0)
        expected = EXPECTED_CONSTRAINT_TYPES[object_type]

        if actual != expected:
            errors.append(
                'Constraint type %s=%d; expected=%d.'
                % (
                    object_type,
                    actual,
                    expected,
                )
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
            'Interaction CP IDs=%s; expected=%s.'
            % (
                safe_str(interaction_ids),
                safe_str(EXPECTED_CONTACT_IDS),
            )
        )

    if STEP_NAME not in repo_keys(model.steps):
        errors.append(
            'Required Buckle Step missing: %s.'
            % STEP_NAME
        )
    else:
        step = model.steps[STEP_NAME]
        procedure = safe_str(
            safe_getattr(step, 'procedureType', '')
        ).upper()
        num_eigen = safe_getattr(step, 'numEigen', None)

        data['step'] = {
            'procedureType': procedure,
            'numEigen': num_eigen,
        }

        if procedure != 'BUCKLE':
            errors.append(
                'Step procedure=%s; expected BUCKLE.'
                % procedure
            )

        try:
            parsed_num_eigen = int(num_eigen)
        except Exception:
            parsed_num_eigen = -1

        if parsed_num_eigen != 10:
            errors.append(
                'Step numEigen=%s; expected=10.'
                % safe_str(num_eigen)
            )

    assembly = model.rootAssembly

    for set_name in [RP_LOAD_SET, RP_FIX_SET]:
        if set_name not in repo_keys(assembly.sets):
            errors.append(
                'Required RP Set missing: %s.'
                % set_name
            )
            continue

        count = safe_len(
            safe_getattr(
                assembly.sets[set_name],
                'referencePoints',
                [],
            )
        )
        data.setdefault('rp_set_counts', {})[
            set_name
        ] = count

        if count != 1:
            errors.append(
                '%s ReferencePoint count=%d; expected=1.'
                % (
                    set_name,
                    count,
                )
            )

    load = model.loads[UNIT_LOAD_NAME]
    load_repr = safe_str(load)

    data['unit_load_repr'] = load_repr

    if RP_LOAD_SET not in load_repr:
        errors.append(
            'Native unit Load does not reference RP_LOAD_GS: %s.'
            % load_repr
        )

    return {
        'pass': not errors,
        'errors': errors,
        'data': data,
    }


def normalized_variables(value):
    if value is None:
        return []

    if isinstance(value, string_types):
        candidates = [value]
    else:
        try:
            candidates = list(value)
        except Exception:
            candidates = [value]

    result = []

    for candidate in candidates:
        token = safe_str(candidate).strip()

        if token:
            result.append(token)

    return result


def sanitize_native_output_requests(model):
    data = {
        'field_requests': {},
        'history_requests': {},
        'warnings': [],
        'errors': [],
    }

    for name in sorted(repo_keys(model.fieldOutputRequests)):
        request = model.fieldOutputRequests[name]
        before = normalized_variables(
            safe_getattr(request, 'variables', None)
        )
        after = [
            variable for variable in before
            if variable.upper() != 'NFORC'
        ]
        action = 'NO_CHANGE'

        if before and after != before:
            try:
                request.setValues(variables=tuple(after))
                action = 'REMOVED_NFORC'
            except Exception as exc:
                data['warnings'].append(
                    'Could not remove NFORC through CAE API from %s: %s. '
                    'KeywordBlock sanitation remains authoritative.'
                    % (
                        name,
                        safe_str(exc),
                    )
                )
                action = 'CAE_API_REMOVE_FAILED'

        if not before:
            data['warnings'].append(
                'FieldOutputRequest %s did not expose a readable '
                'variables sequence. KeywordBlock sanitation remains '
                'authoritative.'
                % name
            )

        data['field_requests'][name] = {
            'before': before,
            'after_requested': after,
            'action': action,
            'repr': safe_str(request),
        }

    for name in sorted(repo_keys(model.historyOutputRequests)):
        request = model.historyOutputRequests[name]
        data['history_requests'][name] = {
            'repr': safe_str(request),
        }

    return data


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


def keyword_text(keyword_block):
    return '\n'.join([
        safe_str(block)
        for block in list(keyword_block.sieBlocks)
    ])


def remove_nforc(keyword_block, audit):
    blocks = list(keyword_block.sieBlocks)

    for index in range(len(blocks)):
        lines = safe_str(blocks[index]).splitlines(True)

        if not lines:
            continue

        if keyword_head(lines[0]) not in OUTPUT_VARIABLE_KEYWORD_HEADS:
            continue

        changed = False
        active_count = 0
        new_lines = [lines[0]]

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
            audit['nforc_actions'].append({
                'block_index': index,
                'before': stripped,
                'after_tokens': kept,
            })

            if kept:
                new_lines.append(', '.join(kept) + '\n')
                active_count += 1

        if changed:
            if active_count:
                replacement = ''.join(new_lines)
            else:
                replacement = (
                    '** Empty output block removed after NFORC sanitation\n'
                )

            keyword_block.replace(index, replacement)


def parse_cload_records(parsed_blocks):
    records = []

    for block_index, block in enumerate(parsed_blocks):
        if not block or keyword_head(block[0]) != '*CLOAD':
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

            records.append({
                'block_index': block_index,
                'region': tokens[0],
                'dof': dof,
                'magnitude': magnitude,
                'line': line,
            })

    return records


def remove_unit_dof3_lines(keyword_block, audit):
    blocks = list(keyword_block.sieBlocks)

    for index in range(len(blocks)):
        lines = safe_str(blocks[index]).splitlines(True)

        if not lines or keyword_head(lines[0]) != '*CLOAD':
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
            if active_count:
                replacement = ''.join(new_lines)
            else:
                replacement = (
                    '** Prior unit DOF3 *Cload removed before '
                    'canonical insertion\n'
                )

            keyword_block.replace(index, replacement)


def find_first_output_insert_position(keyword_block):
    blocks = list(keyword_block.sieBlocks)
    end_step_index = None

    for index in range(len(blocks)):
        text = safe_str(blocks[index])
        first_line = (
            text.lstrip().splitlines()[0]
            if text.strip()
            else ''
        )
        head = keyword_head(first_line)

        if head == '*OUTPUT':
            return max(0, index - 1)

        if head == '*END STEP':
            end_step_index = index
            break

    if end_step_index is not None:
        return max(0, end_step_index - 1)

    raise RuntimeError(
        'Could not locate an insertion point before *End Step.'
    )


def find_end_step_insert_position(keyword_block):
    blocks = list(keyword_block.sieBlocks)

    for index in range(len(blocks)):
        text = safe_str(blocks[index])
        first_line = (
            text.lstrip().splitlines()[0]
            if text.strip()
            else ''
        )

        if keyword_head(first_line) == '*END STEP':
            return max(0, index - 1)

    raise RuntimeError(
        'Could not locate *End Step insertion position.'
    )


def ensure_canonical_unit_cload(keyword_block, audit):
    parsed = parse_sie_blocks(
        list(keyword_block.sieBlocks)
    )
    records = parse_cload_records(parsed)
    unit_records = [
        record for record in records
        if (
            record['dof'] == 3
            and abs(abs(record['magnitude']) - 1.0) <= 1.0e-9
        )
    ]

    exact = (
        len(unit_records) == 1
        and safe_str(unit_records[0]['region']).upper() == RP_LOAD_SET
        and abs(unit_records[0]['magnitude'] - 1.0) <= 1.0e-9
    )

    if exact:
        audit['canonical_cload_action'] = (
            'PRESERVED_NATIVE_EXACT_CLOAD'
        )
        return

    remove_unit_dof3_lines(keyword_block, audit)

    position = find_first_output_insert_position(
        keyword_block
    )
    keyword_block.insert(
        position,
        (
            '** Canonical T360 GS linear-buckling reference load\n'
            '*Cload\n'
            'RP_LOAD_GS, 3, 1.\n'
        ),
    )
    audit['canonical_cload_action'] = (
        'INSERTED_LITERAL_RP_LOAD_GS_DOF3_UNIT_CLOAD'
    )


def has_node_file_u(parsed_blocks):
    for block in parsed_blocks:
        if not block or keyword_head(block[0]) != '*NODE FILE':
            continue

        for line in active_data_lines(block):
            if 'U' in output_variable_tokens(line):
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

    position = find_end_step_insert_position(
        keyword_block
    )
    keyword_block.insert(
        position,
        (
            '** Required eigenmode nodal file output\n'
            '*Node File, GLOBAL=YES, LAST MODE=10\n'
            'U\n'
        ),
    )
    audit['node_file_action'] = (
        'INSERTED_NODE_FILE_U'
    )


def keyword_count(parsed_blocks, wanted_head):
    count = 0

    for block in parsed_blocks:
        if block and keyword_head(block[0]) == wanted_head:
            count += 1

    return count


def buckle_mode_count(parsed_blocks):
    for block in parsed_blocks:
        if not block or keyword_head(block[0]) != '*BUCKLE':
            continue

        for line in active_data_lines(block):
            token = line.split(',', 1)[0].strip()

            try:
                return int(float(token))
            except Exception:
                pass

    return None


def contact_pair_ids(parsed_blocks):
    ids = []

    for block in parsed_blocks:
        if not block or keyword_head(block[0]) != '*CONTACT PAIR':
            continue

        for line in active_data_lines(block):
            for token in line.split(','):
                cp_id = extract_cp_id(token)

                if cp_id is not None and cp_id not in ids:
                    ids.append(cp_id)

    ids.sort()

    return ids


def expand_boundary_dofs(parsed_blocks):
    records = []

    for block in parsed_blocks:
        if not block or keyword_head(block[0]) != '*BOUNDARY':
            continue

        for line in active_data_lines(block):
            tokens = [
                token.strip()
                for token in line.split(',')
            ]

            if len(tokens) < 2:
                continue

            region = tokens[0]

            try:
                first_dof = int(float(tokens[1]))
            except Exception:
                continue

            last_dof = first_dof

            if len(tokens) >= 3 and tokens[2]:
                try:
                    last_dof = int(float(tokens[2]))
                except Exception:
                    last_dof = first_dof

            value = None

            if len(tokens) >= 4 and tokens[3]:
                try:
                    value = float(tokens[3])
                except Exception:
                    value = tokens[3]

            records.append({
                'region': region,
                'first_dof': first_dof,
                'last_dof': last_dof,
                'dofs': list(range(first_dof, last_dof + 1)),
                'value': value,
                'line': line,
            })

    return records


def region_constrained_dofs(boundary_records, region_name):
    result = []

    for record in boundary_records:
        if safe_str(record['region']).upper() != safe_str(region_name).upper():
            continue

        for dof in record['dofs']:
            if dof not in result:
                result.append(dof)

    result.sort()

    return result


def final_keyword_audit(keyword_block, action_audit):
    parsed = parse_sie_blocks(
        list(keyword_block.sieBlocks)
    )
    combined_text = '\n'.join([
        ''.join(block)
        for block in parsed
    ])
    upper_text = combined_text.upper()

    errors = []
    data = {
        'pre_keyword_sha256': action_audit['pre_keyword_sha256'],
        'post_keyword_sha256': sha256_text(combined_text),
        'synch_versions_calls': action_audit['synch_versions_calls'],
        'nforc_actions': action_audit['nforc_actions'],
        'unit_cload_removed': action_audit['unit_cload_removed'],
        'canonical_cload_action': action_audit[
            'canonical_cload_action'
        ],
        'node_file_action': action_audit['node_file_action'],
        'keyword_counts': {},
    }

    data['keyword_counts'] = {
        'STEP': keyword_count(parsed, '*STEP'),
        'BUCKLE': keyword_count(parsed, '*BUCKLE'),
        'CONTACT_PAIR': keyword_count(parsed, '*CONTACT PAIR'),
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

    data['buckle_mode_count'] = buckle_mode_count(parsed)
    data['contact_pair_ids'] = contact_pair_ids(parsed)
    data['cload_records'] = parse_cload_records(parsed)
    data['node_file_u_present'] = has_node_file_u(parsed)

    boundary_records = expand_boundary_dofs(parsed)
    data['boundary_records'] = boundary_records
    data['rp_load_constrained_dofs'] = region_constrained_dofs(
        boundary_records,
        RP_LOAD_SET,
    )
    data['rp_fix_constrained_dofs'] = region_constrained_dofs(
        boundary_records,
        RP_FIX_SET,
    )

    if data['synch_versions_calls'] != 1:
        errors.append(
            'synchVersions call count=%d; expected=1.'
            % data['synch_versions_calls']
        )

    if data['keyword_counts']['STEP'] != 1:
        errors.append(
            '*Step count=%d; expected=1.'
            % data['keyword_counts']['STEP']
        )

    if data['keyword_counts']['BUCKLE'] != 1:
        errors.append(
            '*Buckle count=%d; expected=1.'
            % data['keyword_counts']['BUCKLE']
        )

    if data['buckle_mode_count'] != 10:
        errors.append(
            'Buckle mode count=%s; expected=10.'
            % safe_str(data['buckle_mode_count'])
        )

    if data['contact_pair_ids'] != EXPECTED_CONTACT_IDS:
        errors.append(
            'Contact Pair IDs=%s; expected=%s.'
            % (
                safe_str(data['contact_pair_ids']),
                safe_str(EXPECTED_CONTACT_IDS),
            )
        )

    if data['keyword_counts']['TIE'] != 44:
        errors.append(
            '*Tie count=%d; expected=44.'
            % data['keyword_counts']['TIE']
        )

    if data['keyword_counts']['COUPLING'] != 2:
        errors.append(
            '*Coupling count=%d; expected=2.'
            % data['keyword_counts']['COUPLING']
        )

    if data['keyword_counts']['EMBEDDED_ELEMENT'] != 1:
        errors.append(
            '*Embedded Element count=%d; expected=1.'
            % data['keyword_counts']['EMBEDDED_ELEMENT']
        )

    if data['keyword_counts']['SHELL_TO_SOLID_COUPLING'] != 0:
        errors.append(
            '*Shell to Solid Coupling remains in final input.'
        )

    unit_records = [
        record for record in data['cload_records']
        if (
            record['dof'] == 3
            and abs(abs(record['magnitude']) - 1.0) <= 1.0e-9
        )
    ]

    if len(unit_records) != 1:
        errors.append(
            'DOF3 unit *Cload count=%d; expected=1.'
            % len(unit_records)
        )
    else:
        record = unit_records[0]

        if safe_str(record['region']).upper() != RP_LOAD_SET:
            errors.append(
                'Unit *Cload region=%s; expected=RP_LOAD_GS.'
                % safe_str(record['region'])
            )

        if abs(record['magnitude'] - 1.0) > 1.0e-9:
            errors.append(
                'Unit *Cload magnitude=%s; expected=+1.0.'
                % safe_str(record['magnitude'])
            )

    if not data['node_file_u_present']:
        errors.append(
            '*Node File, U is missing.'
        )

    expected_load_dofs = [1, 2, 4, 5, 6]
    expected_fix_dofs = [1, 2, 3, 4, 5, 6]

    if data['rp_load_constrained_dofs'] != expected_load_dofs:
        errors.append(
            'RP_LOAD_GS constrained DOFs=%s; expected=%s.'
            % (
                safe_str(data['rp_load_constrained_dofs']),
                safe_str(expected_load_dofs),
            )
        )

    if data['rp_fix_constrained_dofs'] != expected_fix_dofs:
        errors.append(
            'RP_FIX_GS constrained DOFs=%s; expected=%s.'
            % (
                safe_str(data['rp_fix_constrained_dofs']),
                safe_str(expected_fix_dofs),
            )
        )

    for marker in FORBIDDEN_FINAL_MARKERS:
        if marker in upper_text:
            errors.append(
                'Forbidden final marker present: %s.'
                % marker
            )

    if re.search(r'(^|[\s,])NFORC([\s,]|$)', upper_text):
        errors.append(
            'Active NFORC token remains.'
        )

    return {
        'pass': not errors,
        'errors': errors,
        'data': data,
    }


def finalize_keyword_block(model):
    keyword_block = model.keywordBlock
    action_audit = {
        'synch_versions_calls': 0,
        'pre_keyword_sha256': None,
        'nforc_actions': [],
        'unit_cload_removed': [],
        'canonical_cload_action': None,
        'node_file_action': None,
    }

    keyword_block.synchVersions()
    action_audit['synch_versions_calls'] = 1

    # No Model edits below this line.
    action_audit['pre_keyword_sha256'] = sha256_text(
        keyword_text(keyword_block)
    )

    remove_nforc(keyword_block, action_audit)
    ensure_canonical_unit_cload(
        keyword_block,
        action_audit,
    )
    ensure_node_file_u(
        keyword_block,
        action_audit,
    )

    return final_keyword_audit(
        keyword_block,
        action_audit,
    )


def create_model_based_job():
    return mdb.Job(
        name=JOB_NAME,
        model=MODEL_NAME,
        description=(
            'Native UCFT T360 GS 10-mode linear eigenvalue '
            'buckling analysis; not submitted automatically.'
        ),
        type=ANALYSIS,
        memory=MEMORY_PERCENT,
        memoryUnits=PERCENTAGE,
        getMemoryFromAnalysis=True,
        numCpus=NUM_CPUS,
        numDomains=NUM_CPUS,
        scratch=OUTPUT_DIR,
    )


def inspect_job(job):
    return {
        'name': safe_str(safe_getattr(job, 'name', JOB_NAME)),
        'model': safe_str(safe_getattr(job, 'model', '')),
        'type': safe_str(safe_getattr(job, 'type', '')),
        'memory': safe_str(safe_getattr(job, 'memory', '')),
        'memoryUnits': safe_str(
            safe_getattr(job, 'memoryUnits', '')
        ),
        'numCpus': safe_str(safe_getattr(job, 'numCpus', '')),
        'numDomains': safe_str(
            safe_getattr(job, 'numDomains', '')
        ),
        'scratch': safe_str(safe_getattr(job, 'scratch', '')),
        'repr': safe_str(job),
    }


def mapping_lines(value, indent=''):
    lines = []

    if value is None:
        lines.append(indent + 'NONE')
        return lines

    if isinstance(value, dict):
        for key in sorted(value.keys()):
            item = value[key]

            if isinstance(item, dict):
                lines.append(indent + safe_str(key) + ':')
                lines.extend(
                    mapping_lines(item, indent + '  ')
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
    current_cae,
    initial_models,
    initial_jobs,
    preflight,
    output_sanitation,
    keyword_audit,
    job_data,
    rollback_actions,
    failure_text,
):
    separator = '=' * 118
    lines = []

    lines.append(separator)
    lines.append(
        'UCFT T360 GS BUCKLE NATIVE BUILD STAGE 4 '
        'FINALIZATION AND JOB AUDIT v1'
    )
    lines.append('Status: %s' % status)
    lines.append('Time: %s' % safe_str(datetime.datetime.now()))
    lines.append(separator)
    lines.append('')

    lines.append('SCOPE')
    lines.append('-' * 118)
    lines.append(
        'Final output sanitation, exactly one KeywordBlock '
        'synchronization, final input audit, and model-based Job creation.'
    )
    lines.append('')

    lines.append('PROVENANCE / SAFETY')
    lines.append('-' * 118)
    lines.append('Current CAE: %s' % current_cae)
    lines.append(
        'Forensic closure ZIP SHA256: %s'
        % FORENSIC_STAGE_D_CLOSURE_ZIP_SHA256
    )
    lines.append('openMdb called: FALSE')
    lines.append('ModelFromInputFile called: FALSE')
    lines.append('JobFromInputFile called: FALSE')
    lines.append('CAE save/saveAs called: FALSE')
    lines.append('Data Check submitted: FALSE')
    lines.append('Analysis submitted: FALSE')
    lines.append('')

    sections = [
        ('STAGE-3 PREFLIGHT', preflight),
        ('NATIVE OUTPUT SANITATION', output_sanitation),
        ('FINAL KEYWORDBLOCK AUDIT', keyword_audit),
        ('MODEL-BASED JOB', job_data),
    ]

    for title, data in sections:
        lines.append(title)
        lines.append('-' * 118)
        lines.extend(mapping_lines(data, '  '))
        lines.append('')

    lines.append('REPOSITORY GUARD')
    lines.append('-' * 118)
    lines.append('Initial Models: %s' % safe_str(initial_models))
    lines.append(
        'Final Models: %s'
        % safe_str(sorted(repo_keys(mdb.models)))
    )
    lines.append('Initial Jobs: %s' % safe_str(initial_jobs))
    lines.append(
        'Final Jobs: %s'
        % safe_str(sorted(repo_keys(mdb.jobs)))
    )
    lines.append('')

    lines.append('ROLLBACK ACTIONS')
    lines.append('-' * 118)

    if rollback_actions:
        for action in rollback_actions:
            lines.append('- ' + safe_str(action))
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
        lines.append('NATIVE_STAGE4_FINALIZATION_PASS = TRUE')
        lines.append('MODEL_BUILD_COMPLETE = TRUE')
        lines.append('MODEL_BASED_JOB_CREATED = TRUE')
        lines.append('CAE_SAVED = FALSE')
        lines.append('ANALYSIS_SUBMITTED = FALSE')
        lines.append(
            'Manual Model Tree and Keyword Editor inspection is required '
            'before saving the CAE or submitting the Job.'
        )
    else:
        lines.append('NATIVE_STAGE4_FINALIZATION_PASS = FALSE')
        lines.append('MODEL_BUILD_COMPLETE = FALSE')
        lines.append('ANALYSIS_SUBMITTED = FALSE')
        lines.append(
            'KeywordBlock edits are not automatically rolled back.'
        )

    lines.append(separator)

    return '\n'.join(lines) + '\n'


def main():
    ensure_dir(OUTPUT_DIR)
    stamp = now_stamp()
    audit_path = os.path.join(
        OUTPUT_DIR,
        'UCFT_T360_GS_BUCKLE_NATIVE_STAGE4_FINAL_AUDIT_v1_%s.txt'
        % stamp,
    )

    current_cae = safe_str(
        safe_getattr(mdb, 'pathName', '')
    )
    initial_models = sorted(repo_keys(mdb.models))
    initial_jobs = sorted(repo_keys(mdb.jobs))

    preflight = None
    output_sanitation = None
    keyword_audit = None
    job_data = None
    rollback_actions = []
    failure_text = None
    created_job = False

    try:
        current_path = os.path.normcase(
            os.path.abspath(current_cae)
        )
        expected_path = os.path.normcase(
            os.path.abspath(EXPECTED_CAE)
        )

        if current_path != expected_path:
            raise RuntimeError(
                'Current CAE=%s; expected=%s.'
                % (
                    current_cae,
                    EXPECTED_CAE,
                )
            )

        if MODEL_NAME not in repo_keys(mdb.models):
            raise RuntimeError(
                'Stage-3 target Model is missing: %s.'
                % MODEL_NAME
            )

        if JOB_NAME in repo_keys(mdb.jobs):
            raise RuntimeError(
                'Target Job already exists; no overwrite is allowed: %s.'
                % JOB_NAME
            )

        model = mdb.models[MODEL_NAME]

        progress('Validating complete Stage-3 native Model...')
        preflight = validate_stage3_model(model)

        if not preflight['pass']:
            raise RuntimeError(
                'Stage-3 preflight failed:\n'
                + '\n'.join(preflight['errors'])
            )

        progress('Sanitizing native Output Request objects...')
        output_sanitation = sanitize_native_output_requests(
            model
        )

        if output_sanitation['errors']:
            raise RuntimeError(
                'Native output sanitation failed:\n'
                + '\n'.join(output_sanitation['errors'])
            )

        progress(
            'Synchronizing KeywordBlock exactly once and applying '
            'final keyword contract...'
        )
        keyword_audit = finalize_keyword_block(model)

        if not keyword_audit['pass']:
            raise RuntimeError(
                'Final KeywordBlock audit failed:\n'
                + '\n'.join(keyword_audit['errors'])
            )

        # No Model edits after synchVersions.
        progress('Creating model-based Job...')
        job = create_model_based_job()
        created_job = True
        job_data = inspect_job(job)

        if safe_str(safe_getattr(job, 'model', '')) != MODEL_NAME:
            raise RuntimeError(
                'Created Job model=%s; expected=%s.'
                % (
                    safe_str(safe_getattr(job, 'model', '')),
                    MODEL_NAME,
                )
            )

        final_models = sorted(repo_keys(mdb.models))
        final_jobs = sorted(repo_keys(mdb.jobs))

        if final_models != initial_models:
            raise RuntimeError(
                'Model repository changed unexpectedly. '
                'Initial=%s Final=%s'
                % (
                    safe_str(initial_models),
                    safe_str(final_models),
                )
            )

        expected_jobs = sorted(
            initial_jobs + [JOB_NAME]
        )

        if final_jobs != expected_jobs:
            raise RuntimeError(
                'Job repository mutation mismatch. '
                'Initial=%s Final=%s Expected=%s'
                % (
                    safe_str(initial_jobs),
                    safe_str(final_jobs),
                    safe_str(expected_jobs),
                )
            )

        report = render_report(
            'PASS',
            current_cae,
            initial_models,
            initial_jobs,
            preflight,
            output_sanitation,
            keyword_audit,
            job_data,
            rollback_actions,
            failure_text,
        )
        write_new_text(audit_path, report)

        print('=' * 118)
        print(
            'UCFT T360 GS BUCKLE NATIVE BUILD '
            'STAGE 4 FINALIZATION: PASS'
        )
        print('MODEL_BUILD_COMPLETE = TRUE')
        print('Model: %s' % MODEL_NAME)
        print('Model-based Job: %s' % JOB_NAME)
        print('Audit: %s' % audit_path)
        print('CAE_SAVED = FALSE')
        print('ANALYSIS_SUBMITTED = FALSE')
        print(
            'Inspect the Keyword Editor and Model Tree, then save '
            'the CAE manually.'
        )
        print('=' * 118)

    except Exception:
        failure_text = traceback.format_exc()

        if created_job and JOB_NAME in repo_keys(mdb.jobs):
            try:
                del mdb.jobs[JOB_NAME]
                rollback_actions.append(
                    'Deleted current-run Job: %s' % JOB_NAME
                )
            except Exception as exc:
                rollback_actions.append(
                    'Could not delete current-run Job %s: %s'
                    % (
                        JOB_NAME,
                        safe_str(exc),
                    )
                )

        report = render_report(
            'FAIL',
            current_cae,
            initial_models,
            initial_jobs,
            preflight,
            output_sanitation,
            keyword_audit,
            job_data,
            rollback_actions,
            failure_text,
        )

        try:
            write_new_text(audit_path, report)
        except Exception:
            pass

        print('=' * 118)
        print(
            'UCFT T360 GS BUCKLE NATIVE BUILD '
            'STAGE 4 FINALIZATION: FAIL'
        )
        print(failure_text)
        print('Audit: %s' % audit_path)
        print(
            'A current-run Job was rolled back when possible. '
            'The target Model was not deleted.'
        )
        print(
            'KeywordBlock edits are not automatically rolled back.'
        )
        print('No CAE save/saveAs was called.')
        print('No Data Check or analysis was submitted.')
        print('=' * 118)


main()

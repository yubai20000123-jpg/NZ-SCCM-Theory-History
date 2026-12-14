# -*- coding: mbcs -*-
"""
BUILD_UCFT_T360_GS_BUCKLE_CAE_FROM_SUCCESS_v6.py

Abaqus/CAE R2019x, Python 2.7 compatible.

Purpose
-------
Import the verified 360 mm GS linear-buckling input into the CURRENTLY OPEN
Abaqus/CAE database as an editable CAE model, audit the imported model, ensure
that modal displacement file output is preserved, and create a model-based Job.

Final CAE objects:
    Model: UCFT_T360_GS_BUCKLE
    Job:   Job_UCFT_T360_GS_BUCKLE

This script does NOT:
    - open another CAE database;
    - save or save-as the current CAE;
    - submit Data Check or analysis;
    - modify the verified source input;
    - create Explicit, Static General, or Static Riks models;
    - overwrite or delete pre-existing user models/jobs.

The verified input is used only as the transport source for ModelFromInputFile.
The final Job is created with mdb.Job(..., model=...), not JobFromInputFile.
"""

from __future__ import print_function

from abaqus import mdb
from abaqusConstants import (
    ANALYSIS,
    DEFAULT,
    OFF,
    ODB,
    PERCENTAGE,
)

import os
import re
import sys
import hashlib
import datetime
import traceback
import math


# =============================================================================
# 0. Locked configuration
# =============================================================================

ROOT_DIR = r'C:\03SCI\abaqus-UCFT test'
EXPECTED_CAE_PATH = os.path.join(ROOT_DIR, 'GS_boundary.cae')
OUTPUT_DIR = os.path.join(ROOT_DIR, 'new temp')

SOURCE_BASENAME = (
    'Buckle-Test-T120-360-0707-'
    'GS-Buckle-CAE-v23-fix1.inp'
)

# Exact successful source verified during Stage A.
EXPECTED_SOURCE_SHA256 = (
    'A2F419C22F7E2DC921B57B9E89C6219C73C7733D1397B532FE29D1DA170B8CF7'
)
EXPECTED_SOURCE_SIZE_BYTES = 1975603

# Provenance anchors. These are recorded in the build audit; the build itself
# remains based on the exact successful Buckle input above.
FORENSIC_STAGE_D_CLOSURE_ZIP_SHA256 = (
    'AC7070780C6DDB211B6989D7AA89F5649B54A269D1C9F3368F9BE9FCDAA64C24'
)
HISTORICAL_SUCCESSFUL_FIL_SHA256 = (
    '90479468D47F86884C54708837D371854A2FA8802289D5F66DE7150776FEC300'
)

PREFERRED_SOURCE_PATHS = [
    os.path.join(
        ROOT_DIR,
        'temp',
        'GS_boundary_v23_geometry_20260710_141232',
        SOURCE_BASENAME,
    ),
    os.path.join(
        ROOT_DIR,
        SOURCE_BASENAME,
    ),
]

MODEL_NAME = 'UCFT_T360_GS_BUCKLE'
JOB_NAME = 'Job_UCFT_T360_GS_BUCKLE'

JOB_MEMORY_PERCENT = 90
JOB_NUM_CPUS = 1
JOB_NUM_DOMAINS = 1
EXPECTED_EIGENMODES = 10
EXPECTED_CONTACT_PAIR_IDS = list(range(45, 57))

EXPECTED_REPOSITORY_COUNTS = {
    'parts': 5,
    'instances': 28,
    'interaction_properties': 2,
    'interactions': 12,
}

# Constraint count is derived from the exact locked source. It is deliberately
# not hard-coded: Abaqus/CAE's input reader may expose all source constraint
# keywords, including Shell-to-Solid Couplings, whereas earlier comparison
# models used a different repository representation.
SOURCE_CONSTRAINT_KEYWORD_HEADS = [
    '*TIE',
    '*COUPLING',
    '*EMBEDDED ELEMENT',
    '*SHELL TO SOLID COUPLING',
]

EXPECTED_PART_MESH = {
    'C-C': {
        'nodes': 10065,
        'elements': 7680,
        'element_types': {'C3D8R': 7680},
    },
    'C-S-SHELL': {
        'nodes': 6200,
        'elements': 6100,
        'element_types': {'S4R': 6100},
    },
    'GS_SHELL_PART_V23': {
        'nodes': 2313,
        'elements': 2048,
        'element_types': {'S4R': 2048},
    },
    'PART-25': {
        'nodes': 828,
        'elements': 448,
        'element_types': {'C3D8R': 448},
    },
    'PART-27': {
        'nodes': 513,
        'elements': 360,
        'element_types': {'C3D8R': 360},
    },
}

EXPECTED_INSTANCE_PART_COUNTS = {
    'C-C': 1,
    'C-S-SHELL': 1,
    'GS_SHELL_PART_V23': 2,
    'PART-25': 12,
    'PART-27': 12,
}

EXPECTED_RP_COORDINATES = {
    'RP_LOAD_GS': (0.0, 0.0, -2.5),
    'RP_FIX_GS': (0.0, 0.0, 3002.5),
}
RP_COORDINATE_TOLERANCE = 1.0e-5

CANONICAL_UNIT_CLOAD_NAME = 'LOAD_RP_LOAD_GS_UNIT_CF3'

EXPECTED_PART_NAMES = [
    'C-C',
    'C-S-SHELL',
    'GS_SHELL_PART_V23',
    'PART-25',
    'PART-27',
]

REQUIRED_INSTANCE_NAMES = [
    'GS_LOAD-1',
    'GS_FIX-1',
]

REQUIRED_ASSEMBLY_SET_NAMES = [
    'RP_LOAD_GS',
    'RP_FIX_GS',
]

REQUIRED_CONSTRAINT_BASE_NAMES = [
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
    'COUP_RP_LOAD_TO_GS_MIDLINE',
    'COUP_RP_FIX_TO_GS_MIDLINE',
]

FORBIDDEN_CONSTRAINT_MARKERS = [
    'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
    'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
]

SOURCE_REQUIRED_MARKERS = [
    '*Part, name=GS_SHELL_PART_V23',
    '*Instance, name=GS_LOAD-1, part=GS_SHELL_PART_V23',
    '*Instance, name=GS_FIX-1, part=GS_SHELL_PART_V23',
    '*Nset, nset=RP_LOAD_GS',
    '*Nset, nset=RP_FIX_GS',
    'TIE_LOAD_GS_NEGY_TO_UHPC_END',
    'TIE_LOAD_GS_POSY_TO_UHPC_END',
    'TIE_FIX_GS_NEGY_TO_UHPC_END',
    'TIE_FIX_GS_POSY_TO_UHPC_END',
    'COUP_RP_LOAD_TO_GS_MIDLINE',
    'COUP_RP_FIX_TO_GS_MIDLINE',
]

SOURCE_FATAL_FORBIDDEN_MARKERS = [
    '*Imperfection',
    '*Dynamic, Explicit',
    '*Static, Riks',
    '*Fixed Mass Scaling',
    '*Variable Mass Scaling',
    '*Bulk Viscosity',
    'TIEDSTATUS',
    'TIEADJUST',
    'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
    'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
    '*Conflicts',
]

# NFORC is an output variable, not a geometry, material, constraint, load, or
# analysis-procedure definition. The exact successful source contains it in
# the default Field Output request. The final target contract excludes it, so
# v4 imports the verified source and removes only this output variable before
# the single final keywordBlock synchronization.
SANITIZABLE_OUTPUT_VARIABLES = [
    'NFORC',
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

NODE_FILE_INSERT_TEXT = (
    '** Added by BUILD_UCFT_T360_GS_BUCKLE_CAE_FROM_SUCCESS_v6\n'
    '*Node File\n'
    'U\n'
)


# =============================================================================
# 1. Compatibility and general helpers
# =============================================================================

try:
    integer_types = (int, long)
except NameError:
    integer_types = (int,)

try:
    string_types = (basestring,)
except NameError:
    string_types = (str,)


def is_py2():
    return sys.version_info[0] < 3


def now_iso():
    return datetime.datetime.now().isoformat()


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


def safe_repo_keys(repository):
    try:
        return list(repository.keys())
    except Exception:
        return []


def normalize_path(path):
    return os.path.normcase(os.path.abspath(path))


def same_path(left, right):
    try:
        return normalize_path(left) == normalize_path(right)
    except Exception:
        return False


def sha256_file(path):
    digest = hashlib.sha256()

    with open(path, 'rb') as stream:
        while True:
            chunk = stream.read(1024 * 1024)

            if not chunk:
                break

            digest.update(chunk)

    return digest.hexdigest().upper()


def read_binary(path):
    with open(path, 'rb') as stream:
        return stream.read()


def decode_latin1(data):
    if is_py2():
        return data

    return data.decode('latin-1', 'ignore')


def unique_audit_path():
    stamp = now_stamp()
    base = os.path.join(
        OUTPUT_DIR,
        'UCFT_T360_GS_BUCKLE_CAE_BUILD_AUDIT_v6_' + stamp,
    )

    candidate = base + '.txt'
    index = 2

    while os.path.exists(candidate):
        candidate = base + '_v%d.txt' % index
        index += 1

    return candidate


def write_new_text(path, text):
    if os.path.exists(path):
        raise RuntimeError(
            'Refusing to overwrite existing audit file:\n%s' % path
        )

    with open(path, 'wb') as stream:
        if is_py2():
            stream.write(text)
        else:
            stream.write(text.encode('utf-8'))


def list_ci_match(names, wanted):
    wanted_upper = wanted.upper()

    for name in names:
        if safe_str(name).upper() == wanted_upper:
            return name

    return None


def names_contain_base(names, wanted_base):
    wanted_upper = wanted_base.upper()

    for name in names:
        if wanted_upper in safe_str(name).upper():
            return True

    return False


def collect_attrs(obj, names):
    result = {}

    for name in names:
        value = safe_getattr(obj, name, None)

        if value is not None:
            result[name] = safe_str(value)

    return result


def to_float(value):
    try:
        return float(value)
    except Exception:
        return None


def is_close(value, target, tolerance=1.0e-9):
    parsed = to_float(value)

    if parsed is None:
        return False

    return abs(parsed - target) <= tolerance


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

    return None


def canonical_part_name(name):
    compact = re.sub(
        r'[^A-Z0-9]+',
        '',
        safe_str(name).upper(),
    )

    mapping = {
        'CC': 'C-C',
        'CSSHELL': 'C-S-SHELL',
        'GSSHELLPARTV23': 'GS_SHELL_PART_V23',
        'PART25': 'PART-25',
        'PART27': 'PART-27',
    }

    return mapping.get(compact, safe_str(name).upper())


def find_part_name_by_canonical(part_names, canonical_name):
    wanted = canonical_part_name(canonical_name)

    for name in part_names:
        if canonical_part_name(name) == wanted:
            return name

    return None


def reference_point_coordinates_from_set(region_set):
    """
    Return the coordinates carried by an RP assembly Set.

    Models imported through ModelFromInputFile commonly expose an assembly
    reference point through region_set.nodes rather than through
    region_set.referencePoints. Both representations are inspected.
    """
    result = []

    reference_points = safe_getattr(
        region_set,
        'referencePoints',
        None,
    )

    if reference_points is not None:
        try:
            for reference_point in reference_points:
                point = coordinates(reference_point)

                if point is not None and point not in result:
                    result.append(point)
        except Exception:
            pass

    nodes = safe_getattr(
        region_set,
        'nodes',
        None,
    )

    if nodes is not None:
        try:
            for node in nodes:
                point = coordinates(node)

                if point is not None and point not in result:
                    result.append(point)
        except Exception:
            pass

    return result


def coordinate_distance(left, right):
    dx = left[0] - right[0]
    dy = left[1] - right[1]
    dz = left[2] - right[2]

    return math.sqrt(dx * dx + dy * dy + dz * dz)


# =============================================================================
# 2. Exact verified-source resolution
# =============================================================================

def recursive_exact_source_matches():
    matches = []

    if not os.path.isdir(ROOT_DIR):
        return matches

    target = SOURCE_BASENAME.lower()

    for current_root, unused_dirs, filenames in os.walk(ROOT_DIR):
        for filename in filenames:
            if filename.lower() == target:
                matches.append(
                    os.path.abspath(
                        os.path.join(current_root, filename)
                    )
                )

    return sorted(
        list(set(matches)),
        key=lambda item: normalize_path(item),
    )


def resolve_verified_source():
    matches = recursive_exact_source_matches()

    if not matches:
        raise RuntimeError(
            'Verified source input was not found under ROOT_DIR:\n%s'
            % SOURCE_BASENAME
        )

    hashes = {}

    for path in matches:
        hashes[path] = sha256_file(path)

    unique_hashes = sorted(list(set(hashes.values())))

    if len(unique_hashes) > 1:
        message = [
            'Multiple non-identical files have the required basename.',
            'The script will not choose one automatically.',
        ]

        for path in matches:
            message.append(
                '  %s | SHA256=%s' % (path, hashes[path])
            )

        raise RuntimeError('\n'.join(message))

    selected = None

    for preferred in PREFERRED_SOURCE_PATHS:
        if os.path.isfile(preferred):
            selected = os.path.abspath(preferred)
            break

    if selected is None:
        selected = matches[0]

    return selected, matches, hashes


# =============================================================================
# 3. Abaqus input keyword parser
# =============================================================================

def is_keyword_line(line):
    stripped = line.lstrip()

    return (
        stripped.startswith('*')
        and not stripped.startswith('**')
    )


def keyword_head(line):
    stripped = line.strip()

    if not is_keyword_line(stripped):
        return ''

    return stripped.split(',', 1)[0].strip().upper()


def split_keyword_blocks(lines):
    blocks = []
    current = []

    for line in lines:
        if is_keyword_line(line) and current:
            blocks.append(current)
            current = [line]
        else:
            current.append(line)

    if current:
        blocks.append(current)

    return blocks


def active_block_data(block):
    result = []

    for line in block[1:]:
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        result.append(stripped)

    return result


def count_keyword(blocks, head):
    target = head.upper()
    count = 0

    for block in blocks:
        if block and keyword_head(block[0]) == target:
            count += 1

    return count


def get_buckle_mode_count(blocks):
    for block in blocks:
        if not block:
            continue

        if keyword_head(block[0]) != '*BUCKLE':
            continue

        for data_line in active_block_data(block):
            token = data_line.split(',', 1)[0].strip()

            try:
                return int(float(token))
            except Exception:
                pass

    return None


def keyword_parameter(header, parameter_name):
    wanted = parameter_name.strip().upper()

    for token in safe_str(header).split(',')[1:]:
        if '=' not in token:
            continue

        key, value = token.split('=', 1)

        if key.strip().upper() == wanted:
            return value.strip().strip('"\'')

    return None


def source_constraint_signature(blocks):
    counts = {}
    records = []

    for head in SOURCE_CONSTRAINT_KEYWORD_HEADS:
        counts[head] = 0

    for block in blocks:
        if not block:
            continue

        head = keyword_head(block[0])

        if head not in SOURCE_CONSTRAINT_KEYWORD_HEADS:
            continue

        header = safe_str(block[0]).strip()
        name = None

        if head == '*COUPLING':
            name = (
                keyword_parameter(header, 'CONSTRAINT NAME')
                or keyword_parameter(header, 'CONSTRAINTNAME')
                or keyword_parameter(header, 'NAME')
            )
        else:
            name = keyword_parameter(header, 'NAME')

        counts[head] = counts.get(head, 0) + 1
        records.append({
            'keyword_head': head,
            'name': name,
            'header': header,
        })

    total = 0

    for head in counts:
        total += counts[head]

    return {
        'counts': counts,
        'total': total,
        'records': records,
        'named_constraints': sorted([
            record['name']
            for record in records
            if record.get('name')
        ]),
    }


def get_contact_pair_signature(blocks):
    records = []
    all_ids = []

    for block in blocks:
        if not block:
            continue

        if keyword_head(block[0]) != '*CONTACT PAIR':
            continue

        text = ''.join(block)
        ids = []

        for value in re.findall(r'\bCP-(\d+)-', text, re.I):
            try:
                ids.append(int(value))
            except Exception:
                pass

        ids = sorted(list(set(ids)))
        all_ids.extend(ids)

        records.append({
            'header': block[0].strip(),
            'data': active_block_data(block),
            'ids': ids,
        })

    return records, sorted(list(set(all_ids)))


def has_node_file_u(blocks):
    for block in blocks:
        if not block:
            continue

        if keyword_head(block[0]) != '*NODE FILE':
            continue

        for line in active_block_data(block):
            variables = [
                item.strip().upper()
                for item in line.replace(',', ' ').split()
            ]

            if 'U' in variables:
                return True

    return False


def parse_cload_records(blocks):
    records = []

    for block in blocks:
        if not block:
            continue

        if keyword_head(block[0]) != '*CLOAD':
            continue

        for data_line in active_block_data(block):
            tokens = [
                token.strip()
                for token in data_line.split(',')
            ]

            if len(tokens) < 3:
                records.append({
                    'raw': data_line,
                    'region': None,
                    'dof': None,
                    'magnitude': None,
                    'parse_status': 'TOO_FEW_TOKENS',
                })
                continue

            region = tokens[0]

            try:
                dof = int(float(tokens[1]))
            except Exception:
                dof = None

            try:
                magnitude = float(tokens[2])
            except Exception:
                magnitude = None

            records.append({
                'raw': data_line,
                'region': region,
                'dof': dof,
                'magnitude': magnitude,
                'parse_status': (
                    'PARSED'
                    if dof is not None and magnitude is not None
                    else 'UNPARSED_NUMERIC_FIELD'
                ),
            })

    return records


def unit_dof3_cload_records(blocks):
    result = []

    for record in parse_cload_records(blocks):
        dof = record.get('dof')
        magnitude = record.get('magnitude')

        if dof != 3 or magnitude is None:
            continue

        if abs(abs(magnitude) - 1.0) <= 1.0e-9:
            result.append(record)

    return result


def output_variable_tokens(data_line):
    """
    Parse an Abaqus output-variable data line as exact variable tokens.

    Raw substring matching is intentionally not used. NFORC is recognized
    only as the exact active output variable token NFORC.
    """
    result = []

    for token in re.split(r'[\s,]+', safe_str(data_line).strip()):
        token = token.strip().upper()

        if token:
            result.append(token)

    return result


def output_variable_occurrences(blocks, variable_names):
    wanted = set([
        safe_str(name).strip().upper()
        for name in variable_names
    ])
    records = []

    for block_index, block in enumerate(blocks):
        if not block:
            continue

        head = keyword_head(block[0])

        if head not in OUTPUT_VARIABLE_KEYWORD_HEADS:
            continue

        for data_index, data_line in enumerate(active_block_data(block)):
            tokens = output_variable_tokens(data_line)
            matched = sorted(list(wanted & set(tokens)))

            if matched:
                records.append({
                    'block_index': block_index,
                    'data_index': data_index,
                    'keyword_head': head,
                    'header': safe_str(block[0]).strip(),
                    'raw_data_line': safe_str(data_line),
                    'tokens': tokens,
                    'matched_variables': matched,
                })

    return records


def normalized_request_variables(value):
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


def sanitize_output_request_repository(
    repository,
    repository_name,
    forbidden_variables,
):
    wanted = set([
        safe_str(name).strip().upper()
        for name in forbidden_variables
    ])
    actions = []
    errors = []

    for request_name in sorted(safe_repo_keys(repository)):
        request = repository[request_name]
        before = normalized_request_variables(
            safe_getattr(request, 'variables', None)
        )

        removed = [
            variable for variable in before
            if variable.upper() in wanted
        ]

        if not removed:
            continue

        after = [
            variable for variable in before
            if variable.upper() not in wanted
        ]

        action = {
            'repository': repository_name,
            'request_name': request_name,
            'before': before,
            'removed': removed,
            'after': after,
            'action': None,
        }

        try:
            if after:
                request.setValues(variables=tuple(after))
                action['action'] = 'SET_VALUES'
            else:
                del repository[request_name]
                action['action'] = 'DELETE_EMPTY_REQUEST'
        except Exception as exc:
            action['action'] = 'FAILED'
            action['error'] = safe_str(exc)
            errors.append(
                '%s request %s could not remove %s: %s'
                % (
                    repository_name,
                    request_name,
                    safe_str(removed),
                    safe_str(exc),
                )
            )

        actions.append(action)

    return {
        'actions': actions,
        'errors': errors,
    }


def sanitize_cae_output_requests(model):
    field_result = sanitize_output_request_repository(
        model.fieldOutputRequests,
        'fieldOutputRequests',
        SANITIZABLE_OUTPUT_VARIABLES,
    )
    history_result = sanitize_output_request_repository(
        model.historyOutputRequests,
        'historyOutputRequests',
        SANITIZABLE_OUTPUT_VARIABLES,
    )

    return {
        'field': field_result,
        'history': history_result,
        'errors': (
            list(field_result['errors'])
            + list(history_result['errors'])
        ),
    }


def validate_verified_source(source_path):
    data = read_binary(source_path)
    text = decode_latin1(data)
    lines = text.splitlines(True)
    blocks = split_keyword_blocks(lines)

    errors = []
    warnings = []

    actual_sha256 = sha256_file(source_path)

    if actual_sha256 != EXPECTED_SOURCE_SHA256:
        errors.append(
            'Verified source SHA-256=%s; expected=%s.'
            % (actual_sha256, EXPECTED_SOURCE_SHA256)
        )

    if len(data) != EXPECTED_SOURCE_SIZE_BYTES:
        errors.append(
            'Verified source size=%d bytes; expected=%d bytes.'
            % (len(data), EXPECTED_SOURCE_SIZE_BYTES)
        )

    keyword_counts = {
        '*STEP': count_keyword(blocks, '*STEP'),
        '*END STEP': count_keyword(blocks, '*END STEP'),
        '*BUCKLE': count_keyword(blocks, '*BUCKLE'),
        '*CONTACT PAIR': count_keyword(blocks, '*CONTACT PAIR'),
        '*NODE FILE': count_keyword(blocks, '*NODE FILE'),
        '*IMPERFECTION': count_keyword(blocks, '*IMPERFECTION'),
        '*DYNAMIC': count_keyword(blocks, '*DYNAMIC'),
        '*STATIC': count_keyword(blocks, '*STATIC'),
        '*CONFLICTS': count_keyword(blocks, '*CONFLICTS'),
    }

    if keyword_counts['*STEP'] != 1:
        errors.append(
            '*Step count=%d; expected 1.'
            % keyword_counts['*STEP']
        )

    if keyword_counts['*END STEP'] != 1:
        errors.append(
            '*End Step count=%d; expected 1.'
            % keyword_counts['*END STEP']
        )

    if keyword_counts['*BUCKLE'] != 1:
        errors.append(
            '*Buckle count=%d; expected 1.'
            % keyword_counts['*BUCKLE']
        )

    mode_count = get_buckle_mode_count(blocks)

    if mode_count != EXPECTED_EIGENMODES:
        errors.append(
            'Requested eigenmodes=%s; expected %d.'
            % (safe_str(mode_count), EXPECTED_EIGENMODES)
        )

    contact_records, contact_ids = get_contact_pair_signature(blocks)
    constraint_signature = source_constraint_signature(blocks)

    if constraint_signature['total'] <= 0:
        errors.append(
            'No source constraint keywords were found.'
        )

    if len(contact_records) != len(EXPECTED_CONTACT_PAIR_IDS):
        errors.append(
            'Contact Pair count=%d; expected %d.'
            % (
                len(contact_records),
                len(EXPECTED_CONTACT_PAIR_IDS),
            )
        )

    if contact_ids != EXPECTED_CONTACT_PAIR_IDS:
        errors.append(
            'Contact Pair IDs=%s; expected=%s.'
            % (
                safe_str(contact_ids),
                safe_str(EXPECTED_CONTACT_PAIR_IDS),
            )
        )

    if not has_node_file_u(blocks):
        errors.append(
            '*Node File with variable U was not found.'
        )

    cload_records = parse_cload_records(blocks)
    unit_cloads = unit_dof3_cload_records(blocks)

    if len(unit_cloads) == 0:
        errors.append(
            'No DOF3 concentrated load with absolute magnitude 1.0 '
            'was found in the verified source.'
        )

    elif len(unit_cloads) > 1:
        errors.append(
            'Multiple DOF3 unit concentrated loads were found in the '
            'verified source: %s'
            % safe_str(unit_cloads)
        )

    else:
        unit_region = safe_str(
            unit_cloads[0].get('region')
        )

        if 'RP_LOAD_GS' not in unit_region.upper():
            warnings.append(
                'The verified source applies its DOF3 unit Cload through '
                'region "%s", not by the literal text RP_LOAD_GS. '
                'The imported CAE model will verify the actual load object '
                'and its relation to the RP_LOAD_GS assembly set.'
                % unit_region
            )

    lower_text = text.lower()

    for marker in SOURCE_REQUIRED_MARKERS:
        if marker.lower() not in lower_text:
            errors.append(
                'Required source marker missing: %s' % marker
            )

    for marker in SOURCE_FATAL_FORBIDDEN_MARKERS:
        if marker.lower() in lower_text:
            errors.append(
                'Fatal forbidden source marker present: %s' % marker
            )

    sanitizable_output_occurrences = output_variable_occurrences(
        blocks,
        SANITIZABLE_OUTPUT_VARIABLES,
    )

    if sanitizable_output_occurrences:
        warnings.append(
            'Verified source contains sanitizable output variable(s) %s. '
            'They will be removed before the final model audit.'
            % safe_str(SANITIZABLE_OUTPUT_VARIABLES)
        )

    facts = {
        'path': source_path,
        'size_bytes': len(data),
        'sha256': actual_sha256,
        'expected_sha256': EXPECTED_SOURCE_SHA256,
        'expected_size_bytes': EXPECTED_SOURCE_SIZE_BYTES,
        'keyword_counts': keyword_counts,
        'eigenmode_count': mode_count,
        'contact_pair_count': len(contact_records),
        'contact_pair_ids': contact_ids,
        'constraint_signature': constraint_signature,
        'node_file_u_present': has_node_file_u(blocks),
        'cload_records': cload_records,
        'unit_dof3_cload_records': unit_cloads,
        'unit_reference_cload_present': len(unit_cloads) == 1,
        'sanitizable_output_variable_occurrences': (
            sanitizable_output_occurrences
        ),
    }

    return {
        'errors': errors,
        'warnings': warnings,
        'facts': facts,
        'text': text,
        'blocks': blocks,
    }


# =============================================================================
# 4. CAE object inspection helpers
# =============================================================================

def element_type_inventory(elements):
    result = {}

    try:
        for element in elements:
            element_type = safe_str(
                safe_getattr(element, 'type', 'UNKNOWN')
            )

            result[element_type] = (
                result.get(element_type, 0) + 1
            )
    except Exception:
        pass

    return result


def region_text(obj):
    values = []

    for name in [
        'region',
        'master',
        'slave',
        'main',
        'secondary',
        'surface',
        'controlPoint',
        'embeddedRegion',
        'hostRegion',
    ]:
        value = safe_getattr(obj, name, None)

        if value is not None:
            values.append('%s=%s' % (name, safe_str(value)))

    values.append('repr=%s' % safe_str(obj))

    return ' | '.join(values)


def extract_cp_ids_from_model_interactions(model):
    result = []

    for name in safe_repo_keys(model.interactions):
        interaction = model.interactions[name]
        text = (
            safe_str(name)
            + ' '
            + region_text(interaction)
        )

        for value in re.findall(r'\bCP-(\d+)-', text, re.I):
            try:
                result.append(int(value))
            except Exception:
                pass

    return sorted(list(set(result)))


def get_step_values(obj, step_name):
    method = safe_getattr(obj, 'getValuesInStep', None)

    if method is None:
        return None

    try:
        return method(stepName=step_name)
    except Exception:
        pass

    try:
        return method(step_name)
    except Exception:
        return None


def object_numeric_values(obj, names):
    result = {}

    for name in names:
        value = safe_getattr(obj, name, None)

        if value is None:
            continue

        parsed = to_float(value)

        if parsed is not None:
            result[name] = parsed

    return result


def raw_load_introspection(load_object, step_name):
    """
    Record the CAE representation without assuming that R2019x exposes cf3
    through the same attribute path for every perturbation-step load.
    """
    direct_attrs = {}
    direct_raw = {}

    for name in [
        'name', 'cf1', 'cf2', 'cf3', 'm1', 'm2', 'm3',
        'amplitude', 'distributionType', 'field', 'localCsys',
    ]:
        value = safe_getattr(load_object, name, None)

        if value is not None:
            direct_raw[name] = safe_str(value)

            parsed = to_float(value)

            if parsed is not None:
                direct_attrs[name] = parsed

    step_object = get_step_values(load_object, step_name)
    step_raw = {}
    step_numeric = {}

    if step_object is not None:
        for name in [
            'cf1', 'cf2', 'cf3', 'm1', 'm2', 'm3',
            'amplitude',
        ]:
            value = safe_getattr(step_object, name, None)

            if value is not None:
                step_raw[name] = safe_str(value)

                parsed = to_float(value)

                if parsed is not None:
                    step_numeric[name] = parsed

    return {
        'object_type': load_object.__class__.__name__,
        'repr': safe_str(load_object),
        'region_text': region_text(load_object),
        'direct_raw': direct_raw,
        'direct_numeric': direct_attrs,
        'step_object_type': (
            step_object.__class__.__name__
            if step_object is not None
            else None
        ),
        'step_repr': (
            safe_str(step_object)
            if step_object is not None
            else None
        ),
        'step_raw': step_raw,
        'step_numeric': step_numeric,
    }


def native_unit_cf3_loads(model, step_name):
    result = []

    for load_name in sorted(safe_repo_keys(model.loads)):
        load = model.loads[load_name]
        unit_cf3, values = detect_unit_cf3(load, step_name)

        if unit_cf3:
            result.append({
                'name': load_name,
                'load': load,
                'values': values,
                'regions': region_text(load),
            })

    return result


def ensure_native_unit_reference_load(model, source_audit):
    """
    Ensure one editable native CAE ConcentratedForce exists on RP_LOAD_GS.

    R2019x can create the load successfully but still fail to expose cf3
    through load.cf3/getValuesInStep for an imported perturbation model.
    Therefore:
    - native repository presence and creation provenance are hard checks;
    - numeric CAE introspection is diagnostic;
    - the final canonical *Cload line is the authoritative magnitude/DOF check.
    """
    errors = []
    warnings = []
    data = {
        'action': None,
        'source_record': None,
        'before_load_names': sorted(safe_repo_keys(model.loads)),
        'after_load_names': [],
        'canonical_load_repository_present': False,
        'canonical_load_introspection': None,
        'canonical_load_region_match': None,
        'canonical_load_region_match_details': None,
        'numeric_cf3_introspection_pass': False,
        'verification_basis': [],
    }

    step_names = [
        name for name in safe_repo_keys(model.steps)
        if safe_str(name).upper() != 'INITIAL'
    ]

    if len(step_names) != 1:
        errors.append(
            'Cannot establish native unit load because non-Initial '
            'step count=%d; expected 1.'
            % len(step_names)
        )
        return {
            'errors': errors,
            'warnings': warnings,
            'data': data,
        }

    step_name = step_names[0]

    source_records = []

    if source_audit is not None:
        source_records = source_audit.get(
            'facts',
            {},
        ).get(
            'unit_dof3_cload_records',
            [],
        )

    if len(source_records) != 1:
        errors.append(
            'Cannot reconstruct native unit load because locked-source '
            'DOF3 unit Cload count=%d; expected 1.'
            % len(source_records)
        )
        return {
            'errors': errors,
            'warnings': warnings,
            'data': data,
        }

    source_record = source_records[0]
    data['source_record'] = source_record
    magnitude = source_record.get('magnitude')

    if magnitude is None:
        errors.append(
            'Locked-source unit Cload magnitude is unavailable.'
        )
        return {
            'errors': errors,
            'warnings': warnings,
            'data': data,
        }

    rp_set_name = list_ci_match(
        safe_repo_keys(model.rootAssembly.sets),
        'RP_LOAD_GS',
    )

    if rp_set_name is None:
        errors.append(
            'RP_LOAD_GS assembly Set is unavailable for native load repair.'
        )
        return {
            'errors': errors,
            'warnings': warnings,
            'data': data,
        }

    load_names_before = sorted(safe_repo_keys(model.loads))

    if CANONICAL_UNIT_CLOAD_NAME in load_names_before:
        existing = model.loads[CANONICAL_UNIT_CLOAD_NAME]
        data['action'] = 'PRESERVED_EXISTING_CANONICAL_NATIVE_LOAD'
        data['verification_basis'].append(
            'CANONICAL_REPOSITORY_KEY_ALREADY_PRESENT'
        )
    else:
        try:
            model.ConcentratedForce(
                name=CANONICAL_UNIT_CLOAD_NAME,
                createStepName=step_name,
                region=model.rootAssembly.sets[rp_set_name],
                cf3=float(magnitude),
            )
            data['action'] = 'CREATED_NATIVE_LOAD_FROM_LOCKED_SOURCE'
            data['verification_basis'].append(
                'MODEL_CONCENTRATED_FORCE_CALL_COMPLETED'
            )
            data['verification_basis'].append(
                'REGION_ARGUMENT_WAS_ASSEMBLY_SET_RP_LOAD_GS'
            )
            data['verification_basis'].append(
                'CF3_ARGUMENT_WAS_LOCKED_SOURCE_MAGNITUDE'
            )
        except Exception as exc:
            errors.append(
                'Failed to create native unit load on RP_LOAD_GS: %s'
                % safe_str(exc)
            )
            return {
                'errors': errors,
                'warnings': warnings,
                'data': data,
            }

    after_names = sorted(safe_repo_keys(model.loads))
    data['after_load_names'] = after_names

    if CANONICAL_UNIT_CLOAD_NAME not in after_names:
        errors.append(
            'ConcentratedForce call returned without exception, but '
            'canonical load repository key is absent: %s'
            % CANONICAL_UNIT_CLOAD_NAME
        )
        return {
            'errors': errors,
            'warnings': warnings,
            'data': data,
        }

    data['canonical_load_repository_present'] = True
    data['verification_basis'].append(
        'CANONICAL_REPOSITORY_KEY_PRESENT_AFTER_CREATION'
    )

    canonical_load = model.loads[CANONICAL_UNIT_CLOAD_NAME]
    data['canonical_load_introspection'] = raw_load_introspection(
        canonical_load,
        step_name,
    )

    source_region_tokens = [
        source_record.get('region')
    ] if source_record.get('region') else []

    rp_match, rp_details = load_region_matches_rp_load_gs(
        canonical_load,
        model.rootAssembly.sets[rp_set_name],
        source_region_tokens,
    )
    data['canonical_load_region_match'] = rp_match
    data['canonical_load_region_match_details'] = rp_details

    if rp_match:
        data['verification_basis'].append(
            'CAE_REGION_INTROSPECTION_MATCHED_RP_LOAD_GS'
        )
    else:
        warnings.append(
            'R2019x did not independently expose enough region metadata '
            'to prove RP_LOAD_GS identity after creation. The creation call '
            'used model.rootAssembly.sets[RP_LOAD_GS] directly, and the '
            'final KeywordBlock audit must still show literal RP_LOAD_GS.'
        )

    numeric_pass, numeric_values = detect_unit_cf3(
        canonical_load,
        step_name,
    )
    data['numeric_cf3_introspection_pass'] = numeric_pass
    data['numeric_cf3_values'] = numeric_values

    if numeric_pass:
        data['verification_basis'].append(
            'CAE_NUMERIC_CF3_INTROSPECTION_EQUALS_UNIT'
        )
    else:
        warnings.append(
            'R2019x created the canonical native load but did not expose '
            'cf3=1 through the inspected CAE attributes. This is not treated '
            'as a construction failure; the final KeywordBlock canonical '
            '*Cload audit is authoritative for region, DOF, and magnitude.'
        )

    return {
        'errors': errors,
        'warnings': warnings,
        'data': data,
    }



def detect_unit_cf3(load_object, step_name):
    direct = object_numeric_values(
        load_object,
        ['cf1', 'cf2', 'cf3', 'm1', 'm2', 'm3'],
    )

    direct_cf3 = direct.get('cf3')

    if (
        direct_cf3 is not None
        and abs(abs(direct_cf3) - 1.0) <= 1.0e-9
    ):
        return True, direct

    values = get_step_values(load_object, step_name)

    if values is not None:
        step_values = object_numeric_values(
            values,
            ['cf1', 'cf2', 'cf3', 'm1', 'm2', 'm3'],
        )

        step_cf3 = step_values.get('cf3')

        if (
            step_cf3 is not None
            and abs(abs(step_cf3) - 1.0) <= 1.0e-9
        ):
            return True, step_values

        if step_values:
            return False, step_values

    return False, direct


def node_key(node):
    label = safe_getattr(node, 'label', None)

    if label is None:
        return None

    instance_name = safe_str(
        safe_getattr(node, 'instanceName', 'ASSEMBLY')
    ).upper()

    try:
        label_value = int(label)
    except Exception:
        label_value = safe_str(label)

    return (instance_name, label_value)


def region_node_keys(region):
    result = []

    nodes = safe_getattr(region, 'nodes', None)

    if nodes is None:
        return result

    try:
        for node in nodes:
            key = node_key(node)

            if key is not None:
                result.append(key)
    except Exception:
        pass

    return sorted(list(set(result)))


def load_region_matches_rp_load_gs(
    load_object,
    rp_set,
    source_region_tokens,
):
    details = {
        'region_text': region_text(load_object),
        'load_node_keys': [],
        'rp_load_gs_node_keys': [],
        'matched_by_name': False,
        'matched_by_source_region_token': False,
        'matched_by_node_identity': False,
    }

    upper_region_text = details['region_text'].upper()

    if 'RP_LOAD_GS' in upper_region_text:
        details['matched_by_name'] = True

    for token in source_region_tokens:
        token_text = safe_str(token).strip()

        if token_text and token_text.upper() in upper_region_text:
            details['matched_by_source_region_token'] = True
            break

    load_region = safe_getattr(load_object, 'region', None)
    load_keys = region_node_keys(load_region)
    rp_keys = region_node_keys(rp_set)

    details['load_node_keys'] = load_keys
    details['rp_load_gs_node_keys'] = rp_keys

    if load_keys and rp_keys and set(load_keys) == set(rp_keys):
        details['matched_by_node_identity'] = True

    matched = (
        details['matched_by_name']
        or details['matched_by_source_region_token']
        or details['matched_by_node_identity']
    )

    return matched, details


def detect_u3_15(bc_object, step_name):
    candidates = []

    direct = object_numeric_values(
        bc_object,
        ['u1', 'u2', 'u3', 'ur1', 'ur2', 'ur3'],
    )

    candidates.append(direct)

    values = get_step_values(bc_object, step_name)

    if values is not None:
        candidates.append(
            object_numeric_values(
                values,
                ['u1', 'u2', 'u3', 'ur1', 'ur2', 'ur3'],
            )
        )

    for item in candidates:
        u3_value = item.get('u3')

        if u3_value is not None and abs(abs(u3_value) - 15.0) <= 1.0e-8:
            return True, item

    combined = safe_str(bc_object)

    if re.search(r'\bu3\s*[:=]\s*[+-]?15(?:\.0*)?\b', combined, re.I):
        return True, {'repr': combined}

    return False, candidates


def scan_part(part_name, part):
    section_assignments = []

    try:
        for assignment in part.sectionAssignments:
            section_assignments.append({
                'sectionName': safe_str(
                    safe_getattr(assignment, 'sectionName', None)
                ),
                'region': safe_str(
                    safe_getattr(assignment, 'region', None)
                ),
            })
    except Exception:
        pass

    return {
        'name': part_name,
        'node_count': len(part.nodes),
        'element_count': len(part.elements),
        'element_types': element_type_inventory(part.elements),
        'set_names': sorted(safe_repo_keys(part.sets)),
        'surface_names': sorted(safe_repo_keys(part.surfaces)),
        'section_assignments': section_assignments,
    }


def scan_interaction_property(name, prop):
    return {
        'name': name,
        'normal_behavior': collect_attrs(
            safe_getattr(prop, 'normalBehavior', None),
            [
                'pressureOverclosure',
                'allowSeparation',
                'constraintEnforcementMethod',
                'contactStiffness',
                'stiffnessBehavior',
            ],
        ) if safe_getattr(prop, 'normalBehavior', None) is not None else {},
        'tangential_behavior': collect_attrs(
            safe_getattr(prop, 'tangentialBehavior', None),
            [
                'formulation',
                'directionality',
                'table',
                'fraction',
                'maximumElasticSlip',
                'elasticSlipStiffness',
            ],
        ) if safe_getattr(prop, 'tangentialBehavior', None) is not None else {},
        'repr': safe_str(prop),
    }


# =============================================================================
# 5. Imported model audit
# =============================================================================

def audit_imported_model(model, source_audit):
    errors = []
    warnings = []
    data = {}

    part_names = sorted(safe_repo_keys(model.parts))
    material_names = sorted(safe_repo_keys(model.materials))
    section_names = sorted(safe_repo_keys(model.sections))
    instance_names = sorted(
        safe_repo_keys(model.rootAssembly.instances)
    )
    assembly_set_names = sorted(
        safe_repo_keys(model.rootAssembly.sets)
    )
    assembly_surface_names = sorted(
        safe_repo_keys(model.rootAssembly.surfaces)
    )
    step_names = sorted(safe_repo_keys(model.steps))
    interaction_property_names = sorted(
        safe_repo_keys(model.interactionProperties)
    )
    interaction_names = sorted(
        safe_repo_keys(model.interactions)
    )
    constraint_names = sorted(
        safe_repo_keys(model.constraints)
    )
    bc_names = sorted(
        safe_repo_keys(model.boundaryConditions)
    )
    load_names = sorted(
        safe_repo_keys(model.loads)
    )
    field_output_names = sorted(
        safe_repo_keys(model.fieldOutputRequests)
    )
    history_output_names = sorted(
        safe_repo_keys(model.historyOutputRequests)
    )

    data['repository_counts'] = {
        'parts': len(part_names),
        'materials': len(material_names),
        'sections': len(section_names),
        'instances': len(instance_names),
        'assembly_sets': len(assembly_set_names),
        'assembly_surfaces': len(assembly_surface_names),
        'steps': len(step_names),
        'interaction_properties': len(interaction_property_names),
        'interactions': len(interaction_names),
        'constraints': len(constraint_names),
        'boundary_conditions': len(bc_names),
        'loads': len(load_names),
        'field_output_requests': len(field_output_names),
        'history_output_requests': len(history_output_names),
    }

    for repository_name in EXPECTED_REPOSITORY_COUNTS:
        actual_count = data['repository_counts'].get(
            repository_name
        )
        expected_count = EXPECTED_REPOSITORY_COUNTS[
            repository_name
        ]

        if actual_count != expected_count:
            errors.append(
                'Imported %s count=%s; expected=%s.'
                % (
                    repository_name,
                    safe_str(actual_count),
                    safe_str(expected_count),
                )
            )

    data['names'] = {
        'parts': part_names,
        'materials': material_names,
        'sections': section_names,
        'instances': instance_names,
        'assembly_sets': assembly_set_names,
        'assembly_surfaces': assembly_surface_names,
        'steps': step_names,
        'interaction_properties': interaction_property_names,
        'interactions': interaction_names,
        'constraints': constraint_names,
        'boundary_conditions': bc_names,
        'loads': load_names,
        'field_output_requests': field_output_names,
        'history_output_requests': history_output_names,
    }

    expected_upper = sorted(
        [item.upper() for item in EXPECTED_PART_NAMES]
    )
    actual_upper = sorted(
        [safe_str(item).upper() for item in part_names]
    )

    if actual_upper != expected_upper:
        errors.append(
            'Imported Part set=%s; expected=%s.'
            % (safe_str(part_names), safe_str(EXPECTED_PART_NAMES))
        )

    for required_instance in REQUIRED_INSTANCE_NAMES:
        if list_ci_match(instance_names, required_instance) is None:
            errors.append(
                'Required instance missing: %s' % required_instance
            )

    for required_set in REQUIRED_ASSEMBLY_SET_NAMES:
        if list_ci_match(assembly_set_names, required_set) is None:
            errors.append(
                'Required assembly set missing: %s' % required_set
            )

    rp_coordinate_audit = {}

    for required_set in REQUIRED_ASSEMBLY_SET_NAMES:
        actual_set_name = list_ci_match(
            assembly_set_names,
            required_set,
        )

        if actual_set_name is None:
            continue

        region_set = model.rootAssembly.sets[actual_set_name]
        points = reference_point_coordinates_from_set(
            region_set
        )
        expected_point = EXPECTED_RP_COORDINATES.get(
            required_set
        )

        rp_coordinate_audit[required_set] = {
            'actual_set_name': actual_set_name,
            'points': points,
            'expected_point': expected_point,
        }

        if expected_point is None:
            continue

        if len(points) != 1:
            errors.append(
                '%s contains %d reference-point coordinates; expected 1.'
                % (required_set, len(points))
            )
            continue

        distance = coordinate_distance(
            points[0],
            expected_point,
        )
        rp_coordinate_audit[required_set][
            'distance_to_expected'
        ] = distance

        if distance > RP_COORDINATE_TOLERANCE:
            errors.append(
                '%s coordinate=%s; expected=%s; distance=%g mm.'
                % (
                    required_set,
                    safe_str(points[0]),
                    safe_str(expected_point),
                    distance,
                )
            )

    data['reference_point_coordinates'] = rp_coordinate_audit

    non_initial_steps = [
        name for name in step_names
        if safe_str(name).upper() != 'INITIAL'
    ]

    if len(non_initial_steps) != 1:
        errors.append(
            'Non-Initial step count=%d; expected 1.'
            % len(non_initial_steps)
        )
        analysis_step_name = None
    else:
        analysis_step_name = non_initial_steps[0]

    step_data = {}

    for step_name in step_names:
        step = model.steps[step_name]

        step_data[step_name] = collect_attrs(
            step,
            [
                'procedureType',
                'explicit',
                'nlgeom',
                'numEigen',
                'vectors',
                'maxIterations',
                'eigensolver',
                'description',
            ],
        )

    data['steps'] = step_data

    if analysis_step_name is not None:
        analysis_step = model.steps[analysis_step_name]
        procedure = safe_str(
            safe_getattr(analysis_step, 'procedureType', '')
        ).upper()

        if procedure != 'BUCKLE':
            errors.append(
                'Analysis step procedureType=%s; expected BUCKLE.'
                % procedure
            )

        nlgeom = safe_getattr(
            analysis_step,
            'nlgeom',
            None,
        )

        if safe_str(nlgeom).upper() not in [
            'FALSE',
            'OFF',
            'NONE',
            '',
        ]:
            errors.append(
                'Imported BuckleStep nlgeom=%s; expected OFF.'
                % safe_str(nlgeom)
            )

        num_eigen = safe_getattr(
            analysis_step,
            'numEigen',
            None,
        )

        if num_eigen is None:
            errors.append(
                'The imported BuckleStep numEigen value is unreadable.'
            )
        else:
            try:
                parsed_num_eigen = int(num_eigen)
            except Exception:
                parsed_num_eigen = None

            if parsed_num_eigen != EXPECTED_EIGENMODES:
                errors.append(
                    'Imported BuckleStep numEigen=%s; expected %d.'
                    % (
                        safe_str(num_eigen),
                        EXPECTED_EIGENMODES,
                    )
                )

    interaction_data = {}

    for name in interaction_names:
        interaction = model.interactions[name]

        interaction_data[name] = {
            'object_type': interaction.__class__.__name__,
            'regions': region_text(interaction),
            'attributes': collect_attrs(
                interaction,
                [
                    'interactionProperty',
                    'property',
                    'createStepName',
                    'sliding',
                    'enforcement',
                    'thickness',
                    'suppressed',
                ],
            ),
        }

    data['interactions'] = interaction_data

    cp_ids = extract_cp_ids_from_model_interactions(model)
    data['interaction_cp_ids'] = cp_ids

    if len(interaction_names) != len(EXPECTED_CONTACT_PAIR_IDS):
        errors.append(
            'Imported interaction count=%d; expected %d.'
            % (
                len(interaction_names),
                len(EXPECTED_CONTACT_PAIR_IDS),
            )
        )

    if cp_ids:
        if cp_ids != EXPECTED_CONTACT_PAIR_IDS:
            errors.append(
                'Imported interaction CP IDs=%s; expected=%s.'
                % (
                    safe_str(cp_ids),
                    safe_str(EXPECTED_CONTACT_PAIR_IDS),
                )
            )
    else:
        warnings.append(
            'The imported CAE interaction objects do not expose CP IDs '
            'through their names/repr. Exact CP-45~CP-56 verification '
            'is deferred to the final KeywordBlock audit.'
        )

    constraint_data = {}

    for name in constraint_names:
        constraint = model.constraints[name]

        constraint_data[name] = {
            'object_type': constraint.__class__.__name__,
            'regions': region_text(constraint),
            'attributes': collect_attrs(
                constraint,
                [
                    'adjust',
                    'thickness',
                    'tieRotations',
                    'constraintEnforcement',
                    'couplingType',
                    'influenceRadius',
                    'u1',
                    'u2',
                    'u3',
                    'ur1',
                    'ur2',
                    'ur3',
                    'suppressed',
                ],
            ),
        }

    data['constraints'] = constraint_data

    constraint_type_counts = {}

    for name in constraint_data:
        object_type = constraint_data[name]['object_type']
        constraint_type_counts[object_type] = (
            constraint_type_counts.get(object_type, 0) + 1
        )

    data['constraint_type_counts'] = constraint_type_counts

    source_constraint_signature_data = None

    if source_audit is not None:
        source_constraint_signature_data = source_audit.get(
            'facts',
            {},
        ).get(
            'constraint_signature'
        )

    data['source_constraint_signature'] = (
        source_constraint_signature_data
    )

    if source_constraint_signature_data is None:
        errors.append(
            'Locked-source constraint signature is unavailable.'
        )
    else:
        expected_constraint_count = (
            source_constraint_signature_data.get('total')
        )
        data['expected_constraint_count_from_source'] = (
            expected_constraint_count
        )

        if len(constraint_names) != expected_constraint_count:
            errors.append(
                'Imported constraints count=%d; locked source defines %s '
                'constraint keyword objects.'
                % (
                    len(constraint_names),
                    safe_str(expected_constraint_count),
                )
            )

    for required_base in REQUIRED_CONSTRAINT_BASE_NAMES:
        if not names_contain_base(constraint_names, required_base):
            errors.append(
                'Required constraint missing: %s' % required_base
            )

    for marker in FORBIDDEN_CONSTRAINT_MARKERS:
        if names_contain_base(constraint_names, marker):
            errors.append(
                'Forbidden Explicit-style constraint imported: %s'
                % marker
            )

    load_data = {}
    detected_unit_cf3_names = []
    canonical_native_load_present = False
    canonical_native_load_region_match = False
    canonical_native_load_region_details = None

    rp_set_name = list_ci_match(
        assembly_set_names,
        'RP_LOAD_GS',
    )
    rp_set = None

    if rp_set_name is not None:
        rp_set = model.rootAssembly.sets[rp_set_name]

    source_region_tokens = []
    source_unit_records = []

    if source_audit is not None:
        source_unit_records = source_audit.get(
            'facts',
            {},
        ).get(
            'unit_dof3_cload_records',
            [],
        )

        for record in source_unit_records:
            region_token = record.get('region')

            if region_token:
                source_region_tokens.append(region_token)

    for name in load_names:
        load = model.loads[name]
        regions = region_text(load)
        values = {}
        unit_cf3 = False
        rp_match = False
        rp_match_details = {}

        if analysis_step_name is not None:
            unit_cf3, values = detect_unit_cf3(
                load,
                analysis_step_name,
            )

        if unit_cf3:
            detected_unit_cf3_names.append(name)

        if rp_set is not None:
            rp_match, rp_match_details = (
                load_region_matches_rp_load_gs(
                    load,
                    rp_set,
                    source_region_tokens,
                )
            )
        else:
            rp_match_details = {
                'error': 'RP_LOAD_GS assembly set unavailable.',
            }

        is_canonical = (
            safe_str(name).upper()
            == CANONICAL_UNIT_CLOAD_NAME.upper()
        )

        if is_canonical:
            canonical_native_load_present = True
            canonical_native_load_region_match = rp_match
            canonical_native_load_region_details = rp_match_details

        load_data[name] = {
            'object_type': load.__class__.__name__,
            'regions': regions,
            'numeric_values': values,
            'unit_cf3_detected_by_cae_api': unit_cf3,
            'is_canonical_native_unit_load': is_canonical,
            'rp_load_gs_equivalent': rp_match,
            'rp_match_details': rp_match_details,
            'raw_introspection': (
                raw_load_introspection(
                    load,
                    analysis_step_name,
                )
                if analysis_step_name is not None
                else None
            ),
            'repr': safe_str(load),
        }

    data['loads'] = load_data
    data['source_unit_cload_region_tokens'] = (
        source_region_tokens
    )
    data['source_unit_cload_records'] = source_unit_records
    data['detected_unit_cf3_names'] = detected_unit_cf3_names
    data['canonical_native_load_present'] = (
        canonical_native_load_present
    )
    data['canonical_native_load_region_match'] = (
        canonical_native_load_region_match
    )
    data['canonical_native_load_region_details'] = (
        canonical_native_load_region_details
    )

    if len(source_unit_records) != 1:
        errors.append(
            'Locked-source DOF3 unit Cload count=%d; expected 1.'
            % len(source_unit_records)
        )

    if not canonical_native_load_present:
        errors.append(
            'Canonical native CAE load is absent from model.loads: %s'
            % CANONICAL_UNIT_CLOAD_NAME
        )

    if len(detected_unit_cf3_names) > 1:
        errors.append(
            'CAE API detected multiple DOF3 unit loads: %s'
            % safe_str(detected_unit_cf3_names)
        )
    elif len(detected_unit_cf3_names) == 0:
        warnings.append(
            'CAE repository contains the canonical native load, but R2019x '
            'did not expose a numeric cf3 value through the inspected object '
            'attributes. Final KeywordBlock validation remains mandatory.'
        )

    if (
        canonical_native_load_present
        and not canonical_native_load_region_match
    ):
        warnings.append(
            'The canonical load was created with RP_LOAD_GS as its region, '
            'but CAE region introspection did not independently prove that '
            'identity. Final literal *Cload region validation remains '
            'mandatory.'
        )

    bc_data = {}

    for name in bc_names:
        bc = model.boundaryConditions[name]
        regions = region_text(bc)
        has_u3_15 = False
        values = None

        if analysis_step_name is not None:
            has_u3_15, values = detect_u3_15(
                bc,
                analysis_step_name,
            )

        if (
            'RP_LOAD_GS' in regions.upper()
            and has_u3_15
        ):
            errors.append(
                'A forbidden U3=15 mm boundary condition was detected '
                'on RP_LOAD_GS: %s' % name
            )

        bc_data[name] = {
            'object_type': bc.__class__.__name__,
            'regions': regions,
            'has_u3_15': has_u3_15,
            'values': safe_str(values),
            'repr': safe_str(bc),
        }

    data['boundary_conditions'] = bc_data

    part_data = {}

    for name in part_names:
        part_data[name] = scan_part(
            name,
            model.parts[name],
        )

    data['parts'] = part_data

    part_mesh_contract = {}

    for canonical_name in EXPECTED_PART_MESH:
        actual_name = find_part_name_by_canonical(
            part_names,
            canonical_name,
        )
        expected = EXPECTED_PART_MESH[canonical_name]

        part_mesh_contract[canonical_name] = {
            'actual_name': actual_name,
            'expected': expected,
        }

        if actual_name is None:
            errors.append(
                'Expected Part not found for mesh audit: %s'
                % canonical_name
            )
            continue

        actual = part_data[actual_name]
        part_mesh_contract[canonical_name][
            'actual'
        ] = actual

        if actual['node_count'] != expected['nodes']:
            errors.append(
                '%s node count=%d; expected=%d.'
                % (
                    canonical_name,
                    actual['node_count'],
                    expected['nodes'],
                )
            )

        if actual['element_count'] != expected['elements']:
            errors.append(
                '%s element count=%d; expected=%d.'
                % (
                    canonical_name,
                    actual['element_count'],
                    expected['elements'],
                )
            )

        if actual['element_types'] != expected['element_types']:
            errors.append(
                '%s element types=%s; expected=%s.'
                % (
                    canonical_name,
                    safe_str(actual['element_types']),
                    safe_str(expected['element_types']),
                )
            )

    data['part_mesh_contract'] = part_mesh_contract

    instance_data = {}

    for name in instance_names:
        instance = model.rootAssembly.instances[name]

        instance_data[name] = {
            'partName': safe_str(
                safe_getattr(instance, 'partName', None)
            ),
            'node_count': len(instance.nodes),
            'element_count': len(instance.elements),
            'element_types': element_type_inventory(
                instance.elements
            ),
            'dependent': safe_str(
                safe_getattr(instance, 'dependent', None)
            ),
        }

    data['instances'] = instance_data

    instance_part_counts = {}

    for instance_name in instance_names:
        item = instance_data[instance_name]
        canonical_name = canonical_part_name(
            item['partName']
        )

        instance_part_counts[canonical_name] = (
            instance_part_counts.get(canonical_name, 0) + 1
        )

        if (
            item['node_count'] <= 0
            or item['element_count'] <= 0
        ):
            errors.append(
                'Final target instance has zero mesh: %s '
                '(nodes=%d, elements=%d).'
                % (
                    instance_name,
                    item['node_count'],
                    item['element_count'],
                )
            )

    data['instance_part_counts'] = instance_part_counts

    if instance_part_counts != EXPECTED_INSTANCE_PART_COUNTS:
        errors.append(
            'Imported instance Part distribution=%s; expected=%s.'
            % (
                safe_str(instance_part_counts),
                safe_str(EXPECTED_INSTANCE_PART_COUNTS),
            )
        )

    property_data = {}

    for name in interaction_property_names:
        property_data[name] = scan_interaction_property(
            name,
            model.interactionProperties[name],
        )

    data['interaction_properties'] = property_data

    field_data = {}

    for name in field_output_names:
        request = model.fieldOutputRequests[name]

        field_data[name] = collect_attrs(
            request,
            [
                'createStepName',
                'variables',
                'frequency',
                'numIntervals',
                'region',
                'position',
            ],
        )

    history_data = {}

    for name in history_output_names:
        request = model.historyOutputRequests[name]

        history_data[name] = collect_attrs(
            request,
            [
                'createStepName',
                'variables',
                'frequency',
                'numIntervals',
                'region',
            ],
        )

    data['field_output_requests'] = field_data
    data['history_output_requests'] = history_data

    remaining_forbidden_output_variables = []
    wanted_output_variables = [
        item.upper()
        for item in SANITIZABLE_OUTPUT_VARIABLES
    ]

    for repository_name, request_data in [
        ('fieldOutputRequests', field_data),
        ('historyOutputRequests', history_data),
    ]:
        for request_name in request_data:
            variables = normalized_request_variables(
                request_data[request_name].get('variables')
            )

            for variable in variables:
                if variable.upper() in wanted_output_variables:
                    remaining_forbidden_output_variables.append({
                        'repository': repository_name,
                        'request_name': request_name,
                        'variable': variable,
                    })

    data['remaining_forbidden_output_variables'] = (
        remaining_forbidden_output_variables
    )

    if remaining_forbidden_output_variables:
        errors.append(
            'Sanitizable output variables remain in CAE requests: %s'
            % safe_str(remaining_forbidden_output_variables)
        )

    return {
        'errors': errors,
        'warnings': warnings,
        'data': data,
        'analysis_step_name': analysis_step_name,
    }


# =============================================================================
# 6. Final keyword audit and *Node File preservation
# =============================================================================

def keyword_blocks_have_node_file_u(blocks):
    for block in blocks:
        text = safe_str(block)
        first_line = text.lstrip().splitlines()[0] if text.strip() else ''

        if keyword_head(first_line) != '*NODE FILE':
            continue

        lines = text.splitlines(True)
        parsed_blocks = split_keyword_blocks(lines)

        if parsed_blocks and has_node_file_u(parsed_blocks):
            return True

    return False


def keyword_block_heads(blocks):
    result = []

    for block in blocks:
        text = safe_str(block)
        first_line = text.lstrip().splitlines()[0] if text.strip() else ''
        result.append(keyword_head(first_line))

    return result


def keyword_contact_signature(blocks):
    lines = []

    for block in blocks:
        text = safe_str(block)

        if text and not text.endswith('\n'):
            text += '\n'

        lines.extend(text.splitlines(True))

    parsed = split_keyword_blocks(lines)
    records, ids = get_contact_pair_signature(parsed)

    return len(records), ids


def remove_exact_output_variables_from_keyword_block(
    keyword_block,
    variable_names,
):
    wanted = set([
        safe_str(name).strip().upper()
        for name in variable_names
    ])
    actions = []
    errors = []

    blocks = list(keyword_block.sieBlocks)

    for block_index, block_text in enumerate(blocks):
        text_value = safe_str(block_text)
        lines = text_value.splitlines(True)

        if not lines:
            continue

        head = keyword_head(lines[0])

        if head not in OUTPUT_VARIABLE_KEYWORD_HEADS:
            continue

        changed = False
        new_lines = [lines[0]]
        remaining_active_data_count = 0

        for line in lines[1:]:
            stripped = line.strip()

            if not stripped or stripped.startswith('**'):
                new_lines.append(line)
                continue

            tokens = output_variable_tokens(line)
            removed = [
                token for token in tokens
                if token in wanted
            ]

            if not removed:
                new_lines.append(line)
                remaining_active_data_count += 1
                continue

            kept = [
                token for token in tokens
                if token not in wanted
            ]
            changed = True

            actions.append({
                'block_index': block_index,
                'keyword_head': head,
                'before_line': stripped,
                'removed': removed,
                'after_tokens': kept,
            })

            if kept:
                new_lines.append(', '.join(kept) + '\n')
                remaining_active_data_count += 1

        if not changed:
            continue

        try:
            if remaining_active_data_count > 0:
                replacement_text = ''.join(new_lines)
            else:
                replacement_text = (
                    '** Removed empty %s block after output-variable '
                    'sanitation by '
                    'BUILD_UCFT_T360_GS_BUCKLE_CAE_FROM_SUCCESS_v6\n'
                    % head
                )

            keyword_block.replace(
                block_index,
                replacement_text,
            )
        except Exception as exc:
            errors.append(
                'KeywordBlock block %d (%s) sanitation failed: %s'
                % (
                    block_index,
                    head,
                    safe_str(exc),
                )
            )

    return {
        'actions': actions,
        'errors': errors,
    }


def parse_sie_blocks(blocks):
    combined_lines = []

    for block in blocks:
        block_text = safe_str(block)

        if block_text and not block_text.endswith('\n'):
            block_text += '\n'

        combined_lines.extend(block_text.splitlines(True))

    return split_keyword_blocks(combined_lines)


def canonicalize_unit_cload_keyword(
    keyword_block,
    source_audit,
):
    errors = []
    actions = []
    source_records = []

    if source_audit is not None:
        source_records = source_audit.get(
            'facts',
            {},
        ).get(
            'unit_dof3_cload_records',
            [],
        )

    if len(source_records) != 1:
        errors.append(
            'Cannot canonicalize final *Cload because source unit-load '
            'record count=%d; expected 1.'
            % len(source_records)
        )
        return {
            'errors': errors,
            'actions': actions,
        }

    magnitude = source_records[0].get('magnitude')

    if magnitude is None:
        errors.append(
            'Cannot canonicalize final *Cload because source magnitude '
            'is unavailable.'
        )
        return {
            'errors': errors,
            'actions': actions,
        }

    blocks = list(keyword_block.sieBlocks)

    for block_index, block_text in enumerate(blocks):
        lines = safe_str(block_text).splitlines(True)

        if not lines:
            continue

        if keyword_head(lines[0]) != '*CLOAD':
            continue

        new_lines = [lines[0]]
        changed = False
        remaining_data = 0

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
                    value = float(tokens[2])

                    if (
                        dof == 3
                        and abs(abs(value) - 1.0) <= 1.0e-9
                    ):
                        remove_line = True
                except Exception:
                    pass

            if remove_line:
                changed = True
                actions.append({
                    'action': 'REMOVE_EXISTING_UNIT_CLOAD_RECORD',
                    'block_index': block_index,
                    'line': stripped,
                })
            else:
                new_lines.append(line)
                remaining_data += 1

        if not changed:
            continue

        try:
            if remaining_data > 0:
                replacement_text = ''.join(new_lines)
            else:
                replacement_text = (
                    '** Removed pre-existing unit *Cload block during '
                    'canonicalization by '
                    'BUILD_UCFT_T360_GS_BUCKLE_CAE_FROM_SUCCESS_v6\n'
                )

            keyword_block.replace(
                block_index,
                replacement_text,
            )
        except Exception as exc:
            errors.append(
                'Failed to replace *Cload block %d: %s'
                % (
                    block_index,
                    safe_str(exc),
                )
            )

    if errors:
        return {
            'errors': errors,
            'actions': actions,
        }

    blocks = list(keyword_block.sieBlocks)
    end_step_indices = []

    for index, block in enumerate(blocks):
        block_text = safe_str(block)
        first_line = (
            block_text.lstrip().splitlines()[0]
            if block_text.strip()
            else ''
        )

        if keyword_head(first_line) == '*END STEP':
            end_step_indices.append(index)

    if len(end_step_indices) != 1:
        errors.append(
            'Cannot insert canonical *Cload because *End Step count=%d.'
            % len(end_step_indices)
        )
        return {
            'errors': errors,
            'actions': actions,
        }

    canonical_text = (
        '** Canonical unit reference load rebuilt from locked source\n'
        '*Cload\n'
        'RP_LOAD_GS, 3, %.16g\n'
        % float(magnitude)
    )

    try:
        keyword_block.insert(
            max(0, end_step_indices[0] - 1),
            canonical_text,
        )
        actions.append({
            'action': 'INSERT_CANONICAL_UNIT_CLOAD',
            'region': 'RP_LOAD_GS',
            'dof': 3,
            'magnitude': float(magnitude),
        })
    except Exception as exc:
        errors.append(
            'Failed to insert canonical *Cload: %s'
            % safe_str(exc)
        )

    return {
        'errors': errors,
        'actions': actions,
    }


def ensure_and_audit_keyword_block(model, source_audit):
    errors = []
    warnings = []
    data = {
        'synch_versions_calls': 0,
        'node_file_inserted': False,
    }

    keyword_block = model.keywordBlock

    keyword_block.synchVersions()
    data['synch_versions_calls'] = 1

    keyword_sanitation = (
        remove_exact_output_variables_from_keyword_block(
            keyword_block,
            SANITIZABLE_OUTPUT_VARIABLES,
        )
    )
    data['output_variable_sanitation'] = keyword_sanitation

    if keyword_sanitation['errors']:
        errors.extend(keyword_sanitation['errors'])

    cload_canonicalization = canonicalize_unit_cload_keyword(
        keyword_block,
        source_audit,
    )
    data['unit_cload_canonicalization'] = (
        cload_canonicalization
    )

    if cload_canonicalization['errors']:
        errors.extend(cload_canonicalization['errors'])

    blocks = list(keyword_block.sieBlocks)

    if not keyword_blocks_have_node_file_u(blocks):
        end_step_indices = []

        for index, block in enumerate(blocks):
            text = safe_str(block)
            first_line = (
                text.lstrip().splitlines()[0]
                if text.strip()
                else ''
            )

            if keyword_head(first_line) == '*END STEP':
                end_step_indices.append(index)

        if len(end_step_indices) != 1:
            errors.append(
                'Cannot insert *Node File U because *End Step '
                'count in KeywordBlock is %d.'
                % len(end_step_indices)
            )
        else:
            insert_position = max(0, end_step_indices[0] - 1)

            keyword_block.insert(
                insert_position,
                NODE_FILE_INSERT_TEXT,
            )

            data['node_file_inserted'] = True
            blocks = list(keyword_block.sieBlocks)

    if not keyword_blocks_have_node_file_u(blocks):
        errors.append(
            'Final KeywordBlock does not contain *Node File with U.'
        )

    heads = keyword_block_heads(blocks)
    data['keyword_block_count'] = len(blocks)
    data['keyword_head_counts'] = {}

    for head in heads:
        if not head:
            continue

        data['keyword_head_counts'][head] = (
            data['keyword_head_counts'].get(head, 0) + 1
        )

    if data['keyword_head_counts'].get('*STEP', 0) != 1:
        errors.append(
            'Final KeywordBlock *Step count=%d; expected 1.'
            % data['keyword_head_counts'].get('*STEP', 0)
        )

    if data['keyword_head_counts'].get('*END STEP', 0) != 1:
        errors.append(
            'Final KeywordBlock *End Step count=%d; expected 1.'
            % data['keyword_head_counts'].get('*END STEP', 0)
        )

    if data['keyword_head_counts'].get('*BUCKLE', 0) != 1:
        errors.append(
            'Final KeywordBlock *Buckle count=%d; expected 1.'
            % data['keyword_head_counts'].get('*BUCKLE', 0)
        )

    parsed_blocks = parse_sie_blocks(blocks)
    final_mode_count = get_buckle_mode_count(parsed_blocks)
    final_unit_cloads = unit_dof3_cload_records(
        parsed_blocks
    )

    data['final_eigenmode_count'] = final_mode_count
    data['final_unit_dof3_cload_records'] = final_unit_cloads

    if final_mode_count != EXPECTED_EIGENMODES:
        errors.append(
            'Final KeywordBlock requested eigenmodes=%s; expected=%d.'
            % (
                safe_str(final_mode_count),
                EXPECTED_EIGENMODES,
            )
        )

    if len(final_unit_cloads) != 1:
        errors.append(
            'Final KeywordBlock DOF3 unit Cload count=%d; expected 1.'
            % len(final_unit_cloads)
        )
    else:
        final_region = safe_str(
            final_unit_cloads[0].get('region')
        )

        if final_region.upper() != 'RP_LOAD_GS':
            errors.append(
                'Final unit Cload region=%s; expected RP_LOAD_GS.'
                % final_region
            )

    final_constraint_signature = source_constraint_signature(
        parsed_blocks
    )
    data['final_constraint_signature'] = (
        final_constraint_signature
    )

    source_constraint_signature_data = source_audit.get(
        'facts',
        {},
    ).get(
        'constraint_signature'
    )

    if source_constraint_signature_data is None:
        errors.append(
            'Source constraint signature unavailable during final audit.'
        )
    elif (
        final_constraint_signature.get('counts')
        != source_constraint_signature_data.get('counts')
    ):
        errors.append(
            'Final constraint keyword counts=%s; source counts=%s.'
            % (
                safe_str(final_constraint_signature.get('counts')),
                safe_str(source_constraint_signature_data.get('counts')),
            )
        )

    contact_count, cp_ids = keyword_contact_signature(blocks)

    data['contact_pair_count'] = contact_count
    data['contact_pair_ids'] = cp_ids

    if contact_count != len(EXPECTED_CONTACT_PAIR_IDS):
        errors.append(
            'Final KeywordBlock Contact Pair count=%d; expected %d.'
            % (
                contact_count,
                len(EXPECTED_CONTACT_PAIR_IDS),
            )
        )

    if cp_ids != EXPECTED_CONTACT_PAIR_IDS:
        errors.append(
            'Final KeywordBlock CP IDs=%s; expected=%s.'
            % (
                safe_str(cp_ids),
                safe_str(EXPECTED_CONTACT_PAIR_IDS),
            )
        )

    combined_text = '\n'.join(
        [safe_str(block) for block in blocks]
    ).lower()

    for marker in SOURCE_FATAL_FORBIDDEN_MARKERS:
        if marker.lower() in combined_text:
            errors.append(
                'Fatal forbidden marker in final KeywordBlock: %s'
                % marker
            )

    remaining_output_occurrences = output_variable_occurrences(
        parsed_blocks,
        SANITIZABLE_OUTPUT_VARIABLES,
    )
    data['remaining_sanitizable_output_occurrences'] = (
        remaining_output_occurrences
    )

    if remaining_output_occurrences:
        errors.append(
            'Forbidden output variable remains in final KeywordBlock: %s'
            % safe_str(remaining_output_occurrences)
        )

    return {
        'errors': errors,
        'warnings': warnings,
        'data': data,
    }


# =============================================================================
# 7. Job creation and audit rendering
# =============================================================================

def create_model_based_job():
    return mdb.Job(
        name=JOB_NAME,
        model=MODEL_NAME,
        description=(
            'T360 GS linear eigenvalue buckling model imported from '
            'verified v23-fix1 input after A-D forensic closure; NFORC output sanitized; native RP_LOAD_GS unit load restored; final KeywordBlock is authoritative for unit-load magnitude; no automatic submission.'
        ),
        type=ANALYSIS,
        memory=JOB_MEMORY_PERCENT,
        memoryUnits=PERCENTAGE,
        getMemoryFromAnalysis=True,
        numCpus=JOB_NUM_CPUS,
        numDomains=JOB_NUM_DOMAINS,
        multiprocessingMode=DEFAULT,
        scratch=OUTPUT_DIR,
        resultsFormat=ODB,
        echoPrint=OFF,
        modelPrint=OFF,
        contactPrint=OFF,
        historyPrint=OFF,
    )


def scan_job(job):
    return collect_attrs(
        job,
        [
            'name',
            'model',
            'analysis',
            'type',
            'status',
            'description',
            'memory',
            'memoryUnits',
            'getMemoryFromAnalysis',
            'numCpus',
            'numDomains',
            'multiprocessingMode',
            'scratch',
            'resultsFormat',
        ],
    )


def append_mapping(lines, title, mapping):
    lines.append(title)
    lines.append('-' * 110)

    if not mapping:
        lines.append('NONE')
        lines.append('')
        return

    for key in sorted(mapping.keys()):
        lines.append('%s = %s' % (key, safe_str(mapping[key])))

    lines.append('')


def append_sequence(lines, title, values):
    lines.append(title)
    lines.append('-' * 110)

    if not values:
        lines.append('NONE')
    else:
        for value in values:
            lines.append(safe_str(value))

    lines.append('')


def render_audit(
    status,
    current_cae_path,
    source_path,
    all_source_matches,
    source_hashes,
    source_audit,
    model_audit,
    keyword_audit,
    job_audit,
    rollback_actions,
    top_error,
):
    lines = []

    lines.append('=' * 110)
    lines.append('UCFT T360 GS BUCKLE CAE MODEL BUILD AUDIT v6')
    lines.append('Time: %s' % now_iso())
    lines.append('=' * 110)
    lines.append('')

    lines.append('OPERATION BOUNDARY')
    lines.append('-' * 110)
    lines.append('Current CAE opened by script: False')
    lines.append('CAE save/saveAs called: False')
    lines.append('Analysis submitted: False')
    lines.append('Data Check submitted: False')
    lines.append('Explicit model generated: False')
    lines.append('Riks model generated: False')
    lines.append('Source input modified: False')
    lines.append('Final Job type: model-based mdb.Job')
    lines.append('')

    lines.append('CURRENT CAE')
    lines.append('-' * 110)
    lines.append('Expected: %s' % EXPECTED_CAE_PATH)
    lines.append('Actual:   %s' % current_cae_path)
    lines.append(
        'Path match: %s'
        % safe_str(same_path(current_cae_path, EXPECTED_CAE_PATH))
    )
    lines.append('')

    lines.append('VERIFIED SOURCE')
    lines.append('-' * 110)
    lines.append('Selected source: %s' % safe_str(source_path))

    if all_source_matches:
        lines.append('All exact-name copies:')

        for path in all_source_matches:
            lines.append(
                '  %s | SHA256=%s'
                % (path, source_hashes.get(path))
            )

    if source_audit is not None:
        for key in sorted(source_audit['facts'].keys()):
            lines.append(
                '%s = %s'
                % (
                    key,
                    safe_str(source_audit['facts'][key]),
                )
            )

        append_sequence(
            lines,
            'SOURCE PRECHECK ERRORS',
            source_audit['errors'],
        )

        append_sequence(
            lines,
            'SOURCE PRECHECK WARNINGS',
            source_audit['warnings'],
        )
    else:
        lines.append('Source audit unavailable.')
        lines.append('')

    lines.append('FORENSIC CLOSURE PROVENANCE')
    lines.append('-' * 110)
    lines.append('Stage A-D manual review: COMPLETE')
    lines.append('Forensic closure decision: PASS')
    lines.append(
        'Stage D closure ZIP SHA256: %s'
        % FORENSIC_STAGE_D_CLOSURE_ZIP_SHA256
    )
    lines.append(
        'Locked successful source SHA256: %s'
        % EXPECTED_SOURCE_SHA256
    )
    lines.append(
        'Historical successful FIL SHA256: %s'
        % HISTORICAL_SUCCESSFUL_FIL_SHA256
    )
    lines.append('')

    lines.append('TARGET OBJECTS')
    lines.append('-' * 110)
    lines.append('Model: %s' % MODEL_NAME)
    lines.append('Job:   %s' % JOB_NAME)
    lines.append('')

    if model_audit is not None:
        append_mapping(
            lines,
            'IMPORTED MODEL REPOSITORY COUNTS',
            model_audit['data']['repository_counts'],
        )

        append_mapping(
            lines,
            'IMPORTED MODEL NAME LISTS',
            model_audit['data']['names'],
        )

        append_mapping(
            lines,
            'PART AND MESH AUDIT',
            model_audit['data']['parts'],
        )

        append_mapping(
            lines,
            'INSTANCE AUDIT',
            model_audit['data']['instances'],
        )

        append_mapping(
            lines,
            'STEP AUDIT',
            model_audit['data']['steps'],
        )

        append_mapping(
            lines,
            'INTERACTION PROPERTY AUDIT',
            model_audit['data']['interaction_properties'],
        )

        append_mapping(
            lines,
            'INTERACTION AUDIT',
            model_audit['data']['interactions'],
        )

        lines.append(
            'Detected interaction CP IDs = %s'
            % safe_str(
                model_audit['data']['interaction_cp_ids']
            )
        )
        lines.append('')

        append_mapping(
            lines,
            'CONSTRAINT AUDIT',
            model_audit['data']['constraints'],
        )

        append_mapping(
            lines,
            'BOUNDARY CONDITION AUDIT',
            model_audit['data']['boundary_conditions'],
        )

        append_mapping(
            lines,
            'LOAD AUDIT',
            model_audit['data']['loads'],
        )

        append_mapping(
            lines,
            'FIELD OUTPUT REQUEST AUDIT',
            model_audit['data']['field_output_requests'],
        )

        append_mapping(
            lines,
            'HISTORY OUTPUT REQUEST AUDIT',
            model_audit['data']['history_output_requests'],
        )

        append_sequence(
            lines,
            'IMPORTED MODEL ERRORS',
            model_audit['errors'],
        )

        append_sequence(
            lines,
            'IMPORTED MODEL WARNINGS',
            model_audit['warnings'],
        )
    else:
        lines.append('Imported model audit unavailable.')
        lines.append('')

    if keyword_audit is not None:
        append_mapping(
            lines,
            'FINAL KEYWORD BLOCK AUDIT',
            keyword_audit['data'],
        )

        append_sequence(
            lines,
            'KEYWORD BLOCK ERRORS',
            keyword_audit['errors'],
        )

        append_sequence(
            lines,
            'KEYWORD BLOCK WARNINGS',
            keyword_audit['warnings'],
        )
    else:
        lines.append('Final KeywordBlock audit unavailable.')
        lines.append('')

    if job_audit is not None:
        append_mapping(
            lines,
            'MODEL-BASED JOB AUDIT',
            job_audit,
        )
    else:
        lines.append('Model-based Job was not created.')
        lines.append('')

    append_sequence(
        lines,
        'ROLLBACK ACTIONS',
        rollback_actions,
    )

    lines.append('FINAL DECISION')
    lines.append('-' * 110)
    lines.append('STATUS = %s' % status)
    lines.append('MODEL_PRESENT_ON_PASS = %s' % safe_str(status == 'PASS'))
    lines.append('JOB_PRESENT_ON_PASS = %s' % safe_str(status == 'PASS'))
    lines.append('CAE_SAVED = False')
    lines.append('JOB_SUBMITTED = False')

    if top_error:
        lines.append('TOP_ERROR = %s' % top_error)

    lines.append('=' * 110)

    return '\n'.join(lines) + '\n'


# =============================================================================
# 8. Transactional main
# =============================================================================

def main():
    audit_path = None
    source_path = None
    source_matches = []
    source_hashes = {}
    source_audit = None
    model_audit = None
    keyword_audit = None
    job_audit = None
    output_request_sanitation = None
    native_load_repair = None
    rollback_actions = []
    created_model = False
    created_job = False
    current_cae_path = safe_str(
        safe_getattr(mdb, 'pathName', '')
    )
    initial_model_keys = []
    initial_job_keys = []

    try:
        if not os.path.isdir(ROOT_DIR):
            raise RuntimeError(
                'ROOT_DIR does not exist:\n%s' % ROOT_DIR
            )

        if not os.path.isdir(OUTPUT_DIR):
            raise RuntimeError(
                'OUTPUT_DIR does not exist. '
                'The script will not create it:\n%s'
                % OUTPUT_DIR
            )

        audit_path = unique_audit_path()

        if not current_cae_path:
            raise RuntimeError(
                'The current Mdb has no saved path. '
                'Open the required GS_boundary.cae first.'
            )

        if not same_path(
            current_cae_path,
            EXPECTED_CAE_PATH,
        ):
            raise RuntimeError(
                'Wrong current CAE database.\n'
                'Expected: %s\n'
                'Actual:   %s'
                % (
                    EXPECTED_CAE_PATH,
                    current_cae_path,
                )
            )

        initial_model_keys = sorted(
            safe_repo_keys(mdb.models)
        )
        initial_job_keys = sorted(
            safe_repo_keys(mdb.jobs)
        )

        if MODEL_NAME in safe_repo_keys(mdb.models):
            raise RuntimeError(
                'Target model already exists. '
                'Nothing was deleted or overwritten:\n%s'
                % MODEL_NAME
            )

        if JOB_NAME in safe_repo_keys(mdb.jobs):
            raise RuntimeError(
                'Target job already exists. '
                'Nothing was deleted or overwritten:\n%s'
                % JOB_NAME
            )

        source_path, source_matches, source_hashes = (
            resolve_verified_source()
        )

        source_audit = validate_verified_source(
            source_path
        )

        if source_audit['errors']:
            raise RuntimeError(
                'Verified source precheck failed:\n'
                + '\n'.join(source_audit['errors'])
            )

        mdb.ModelFromInputFile(
            name=MODEL_NAME,
            inputFileName=source_path,
        )

        created_model = True

        if MODEL_NAME not in safe_repo_keys(mdb.models):
            raise RuntimeError(
                'ModelFromInputFile returned without creating '
                'the target model.'
            )

        model = mdb.models[MODEL_NAME]

        output_request_sanitation = (
            sanitize_cae_output_requests(model)
        )

        if output_request_sanitation['errors']:
            raise RuntimeError(
                'CAE output-request sanitation failed:\n'
                + '\n'.join(
                    output_request_sanitation['errors']
                )
            )

        native_load_repair = ensure_native_unit_reference_load(
            model,
            source_audit,
        )

        if native_load_repair['errors']:
            raise RuntimeError(
                'Native unit-load repair failed:\n'
                + '\n'.join(
                    native_load_repair['errors']
                )
            )

        model_audit = audit_imported_model(
            model,
            source_audit,
        )
        model_audit['data']['output_request_sanitation'] = (
            output_request_sanitation
        )
        model_audit['data']['native_unit_load_repair'] = (
            native_load_repair
        )
        model_audit['warnings'].extend(
            native_load_repair['warnings']
        )

        if model_audit['errors']:
            raise RuntimeError(
                'Imported CAE model audit failed:\n'
                + '\n'.join(model_audit['errors'])
            )

        keyword_audit = ensure_and_audit_keyword_block(
            model
        )

        if keyword_audit['errors']:
            raise RuntimeError(
                'Final KeywordBlock audit failed:\n'
                + '\n'.join(keyword_audit['errors'])
            )

        create_model_based_job()
        created_job = True

        if JOB_NAME not in safe_repo_keys(mdb.jobs):
            raise RuntimeError(
                'mdb.Job returned without creating the target Job.'
            )

        job = mdb.jobs[JOB_NAME]
        job_model = safe_str(
            safe_getattr(job, 'model', '')
        )

        if job_model != MODEL_NAME:
            raise RuntimeError(
                'Created Job references model=%s; expected=%s.'
                % (job_model, MODEL_NAME)
            )

        final_model_keys = sorted(
            safe_repo_keys(mdb.models)
        )
        final_job_keys = sorted(
            safe_repo_keys(mdb.jobs)
        )

        expected_final_models = sorted(
            initial_model_keys + [MODEL_NAME]
        )
        expected_final_jobs = sorted(
            initial_job_keys + [JOB_NAME]
        )

        if final_model_keys != expected_final_models:
            raise RuntimeError(
                'Unexpected Model repository mutation. '
                'Before=%s After=%s Expected=%s'
                % (
                    safe_str(initial_model_keys),
                    safe_str(final_model_keys),
                    safe_str(expected_final_models),
                )
            )

        if final_job_keys != expected_final_jobs:
            raise RuntimeError(
                'Unexpected Job repository mutation. '
                'Before=%s After=%s Expected=%s'
                % (
                    safe_str(initial_job_keys),
                    safe_str(final_job_keys),
                    safe_str(expected_final_jobs),
                )
            )

        job_audit = scan_job(job)
        job_audit['initial_model_keys'] = initial_model_keys
        job_audit['final_model_keys'] = final_model_keys
        job_audit['initial_job_keys'] = initial_job_keys
        job_audit['final_job_keys'] = final_job_keys

        report = render_audit(
            'PASS',
            current_cae_path,
            source_path,
            source_matches,
            source_hashes,
            source_audit,
            model_audit,
            keyword_audit,
            job_audit,
            rollback_actions,
            None,
        )

        write_new_text(audit_path, report)

        print('=' * 110)
        print('UCFT T360 GS BUCKLE CAE MODEL BUILD: PASS')
        print('')
        print('Model created:')
        print('  ' + MODEL_NAME)
        print('')
        print('Model-based Job created:')
        print('  ' + JOB_NAME)
        print('')
        print('Audit:')
        print('  ' + audit_path)
        print('')
        print('No CAE save/saveAs was called.')
        print('No Data Check or analysis was submitted.')
        print(
            'Before manual submission, set the Abaqus work directory '
            'to:'
        )
        print('  ' + OUTPUT_DIR)
        print('=' * 110)

    except Exception as error:
        top_error = safe_str(error)

        if created_job and JOB_NAME in safe_repo_keys(mdb.jobs):
            try:
                del mdb.jobs[JOB_NAME]
                rollback_actions.append(
                    'Deleted current-run Job: %s' % JOB_NAME
                )
            except Exception as rollback_error:
                rollback_actions.append(
                    'FAILED to delete current-run Job %s: %s'
                    % (
                        JOB_NAME,
                        safe_str(rollback_error),
                    )
                )

        if created_model and MODEL_NAME in safe_repo_keys(mdb.models):
            try:
                del mdb.models[MODEL_NAME]
                rollback_actions.append(
                    'Deleted current-run Model: %s' % MODEL_NAME
                )
            except Exception as rollback_error:
                rollback_actions.append(
                    'FAILED to delete current-run Model %s: %s'
                    % (
                        MODEL_NAME,
                        safe_str(rollback_error),
                    )
                )

        report = render_audit(
            'FAIL',
            current_cae_path,
            source_path,
            source_matches,
            source_hashes,
            source_audit,
            model_audit,
            keyword_audit,
            job_audit,
            rollback_actions,
            top_error,
        )

        if audit_path is not None:
            try:
                write_new_text(audit_path, report)
            except Exception:
                pass

        print('=' * 110)
        print('UCFT T360 GS BUCKLE CAE MODEL BUILD: FAIL')
        print(top_error)
        print('')
        print(traceback.format_exc())

        if audit_path is not None:
            print('Audit:')
            print('  ' + audit_path)

        print('')
        print(
            'Only objects created by this run were eligible for '
            'transaction rollback.'
        )
        print('No pre-existing model or Job was deleted.')
        print('No CAE save/saveAs was called.')
        print('No Data Check or analysis was submitted.')
        print('=' * 110)


main()

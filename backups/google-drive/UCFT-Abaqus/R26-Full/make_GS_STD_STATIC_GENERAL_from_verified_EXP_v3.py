# -*- coding: mbcs -*-
"""
make_GS_STATIC_GENERAL_from_verified_EXP_v3.py

Purpose
-------
Create and directly submit an Abaqus/Standard Static General analysis from the
verified final Explicit v3 input:

    Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp

This script follows the successful input-level workflow used by the verified
Explicit v3 generation script:
- The source model is an INP file, not a guessed CAE model tree object.
- The latest verified v3 work directory under BASE_DIR\temp is located.
- The original input is not modified.
- The initial imperfection FIL is copied.
- No subdirectory is created by this script.
- All generated files are written directly under:
      C:\03SCI\abaqus-UCFT test

What is changed
---------------
Only the analysis procedure and Explicit-only step objects are changed:

1. All original *CONTACT PAIR blocks are preserved verbatim, including their
   surface order and interaction names, but moved before the first *STEP because
   Abaqus/Standard requires contact-pair definitions as model data.

2. The Explicit procedure is replaced by:
      *Step, name=Step-1, nlgeom=YES, inc=100000
      *Static
      1.E-4, 1., 1.E-8, 5.E-3
      *Print, solve=YES

3. *FIXED MASS SCALING and *BULK VISCOSITY are removed.

4. The original step *BOUNDARY blocks are retained, including the prescribed
   RP_LOAD_GS U3=15 mm displacement.

5. Amp-1 is normalized to pseudo-time 0 -> 1:
      *Amplitude, name=Amp-1, definition=SMOOTH STEP
      0., 0., 1., 1.

6. Explicit-only output variables TIEDSTATUS and TIEADJUST are removed by
   rebuilding the output block for Standard.

What is NOT changed
-------------------
- No contact-pair main/secondary surface is swapped.
- No ADJUST parameter is added to contact pairs.
- No Tie, TIED NSET, Embedded, Coupling, material, section, mesh, or imperfection
  definition is edited except for insertion verification if needed.
- No CAE model object is modified.

Run
---
Run inside Abaqus/CAE R2019x:
    File -> Run Script

The script directly submits the full Static General job.
"""

from abaqus import mdb
from abaqusConstants import *
import os
import re
import shutil
import datetime
import traceback
import hashlib

try:
    import __builtin__ as _bi
except ImportError:
    import builtins as _bi


# ============================================================
# 0. User settings
# ============================================================

BASE_DIR = r'C:\03SCI\abaqus-UCFT test'
TEMP_DIR = os.path.join(BASE_DIR, 'temp')

SOURCE_JOB = (
    'Buckle-Test-T120-360-0707-'
    'GS-EXP-END-BEARING-TIEDNSET-FRIC-v3'
)

SOURCE_INP_NAME = SOURCE_JOB + '.inp'

NEW_JOB_PREFIX = (
    'Buckle-Test-T120-360-0707-'
    'GS-STD-STATIC-GENERAL-from-EXP-v3'
)

IMPERFECTION_FIL_NAME = (
    'Buckle-Test-T120-360-0707-'
    'GS-Buckle-CAE-v23-fix1.fil'
)

IMPERFECTION_FILE_BASE = (
    'Buckle-Test-T120-360-0707-'
    'GS-Buckle-CAE-v23-fix1'
)

IMPERFECTION_STEP = 1
IMPERFECTION_MODE = 1
IMPERFECTION_SCALE = 4.125

AMPLITUDE_NAME = 'Amp-1'

# Static General settings
STATIC_INITIAL_INCREMENT = 1.0e-4
STATIC_TOTAL_TIME = 1.0
STATIC_MINIMUM_INCREMENT = 1.0e-8
STATIC_MAXIMUM_INCREMENT = 5.0e-3
STATIC_MAX_INCREMENTS = 100000

# Submit full analysis directly.
AUTO_SUBMIT = True
WAIT_FOR_COMPLETION = False

# Standard solver resources
N_CPUS = 8
MEMORY_PERCENT = 90

# Output controls
FIELD_OUTPUT_FREQUENCY = 10
HISTORY_OUTPUT_FREQUENCY = 1

# Safety expectations inherited from the verified v3 input.
EXPECTED_MIN_CONTACT_PAIR_COUNT = 1
EXPECTED_EXACT_IMPERFECTION_COUNT = 1
EXPECTED_EXACT_STEP_COUNT = 1
EXPECTED_U3_TARGET = 15.0

# Required final-v3 identifiers. These are not modified; they are checked.
REQUIRED_IDENTIFIERS = [
    'STEEL_LOAD_END_ALL_NODES_TIED',
    'STEEL_FIX_END_ALL_NODES_TIED',
    'TIE_LOAD_GS_TO_STEEL_END_TIEDNSET',
    'TIE_FIX_GS_TO_STEEL_END_TIEDNSET',
    'tied nset=STEEL_LOAD_END_ALL_NODES_TIED',
    'tied nset=STEEL_FIX_END_ALL_NODES_TIED',
    'adjust=NO',
    'no thickness',
    'CLEAN_HARD_FRIC_MU04',
    'RP_LOAD_GS, 3, 3, 15.000000',
]

# Explicit-only objects that must disappear in Standard input.
FORBIDDEN_IN_STANDARD = [
    '*Dynamic, Explicit',
    '*Fixed Mass Scaling',
    '*Bulk Viscosity',
    'TIEDSTATUS',
    'TIEADJUST',
]

# ============================================================
# 1. General helpers
# ============================================================

def write_log(path, message):
    print(message)
    with open(path, 'a') as f:
        f.write(str(message) + '\n')


def read_lines(path):
    with open(path, 'r') as f:
        return f.readlines()


def write_lines_no_overwrite(path, lines):
    if os.path.exists(path):
        raise RuntimeError('Refusing to overwrite existing file:\n%s' % path)
    with open(path, 'w') as f:
        f.writelines(lines)


def normalized(line):
    return line.strip().lower().replace(' ', '')


def is_keyword(line):
    return line.lstrip().startswith('*')


def starts_keyword(line, keyword):
    return normalized(line).startswith(keyword.lower().replace(' ', ''))


def keyword_name(line):
    stripped = line.lstrip()
    if not stripped.startswith('*') or stripped.startswith('**'):
        return ''
    return stripped.split(',', 1)[0].strip().upper()


def count_keyword(lines, keyword):
    target = keyword.upper()
    count = 0
    for line in lines:
        if keyword_name(line) == target:
            count += 1
    return count


def count_text(lines, text):
    joined = ''.join(lines).lower()
    return joined.count(text.lower())


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().upper()


def find_latest_source_work_directory():
    if not os.path.isdir(TEMP_DIR):
        raise RuntimeError('TEMP_DIR does not exist:\n%s' % TEMP_DIR)

    candidates = []

    for directory_name in os.listdir(TEMP_DIR):
        current_dir = os.path.join(TEMP_DIR, directory_name)

        if not os.path.isdir(current_dir):
            continue

        inp_path = os.path.join(current_dir, SOURCE_INP_NAME)

        if os.path.isfile(inp_path):
            candidates.append(current_dir)

    if len(candidates) == 0:
        raise RuntimeError(
            'Cannot find verified final v3 input under:\n%s\n'
            'Required input name:\n%s'
            % (TEMP_DIR, SOURCE_INP_NAME)
        )

    candidates.sort(
        key=lambda p: os.path.getmtime(os.path.join(p, SOURCE_INP_NAME)),
        reverse=True
    )

    return candidates[0]


def find_file_under_base(file_name):
    for directory_path, directory_names, file_names in os.walk(BASE_DIR):
        for current_name in file_names:
            if current_name.lower() == file_name.lower():
                return os.path.join(directory_path, current_name)
    return None


def unique_root_file(prefix, extension):
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    name = prefix + '_' + stamp + extension
    path = os.path.join(BASE_DIR, name)

    counter = 2
    while os.path.exists(path):
        name = prefix + '_' + stamp + '_v%d' % counter + extension
        path = os.path.join(BASE_DIR, name)
        counter += 1

    return name[:-len(extension)], path


def collect_keyword_blocks(lines, keyword):
    blocks = []
    ranges = []
    i = 0

    while i < len(lines):
        if starts_keyword(lines[i], keyword):
            start = i
            block = [lines[i]]
            i += 1

            while i < len(lines) and not is_keyword(lines[i]):
                block.append(lines[i])
                i += 1

            blocks.append(block)
            ranges.append((start, i))
        else:
            i += 1

    return blocks, ranges


def remove_keyword_blocks(lines, keywords):
    output = []
    i = 0
    targets = [k.lower().replace(' ', '') for k in keywords]

    while i < len(lines):
        current = normalized(lines[i])
        matched = False

        for target in targets:
            if current.startswith(target):
                matched = True
                break

        if matched:
            i += 1
            while i < len(lines) and not is_keyword(lines[i]):
                i += 1
        else:
            output.append(lines[i])
            i += 1

    return output


def find_first_keyword_index(lines, keyword):
    for i, line in enumerate(lines):
        if starts_keyword(line, keyword):
            return i
    return None


def find_matching_end_step(lines, step_index):
    i = step_index + 1

    while i < len(lines):
        if starts_keyword(lines[i], '*End Step'):
            return i
        i += 1

    raise RuntimeError('*End Step was not found after *Step.')


def normalize_amp1(lines):
    output = []
    replaced = False
    i = 0
    amp_pattern = re.compile(
        r'^\s*\*Amplitude\b.*\bname\s*=\s*%s\b'
        % re.escape(AMPLITUDE_NAME),
        re.I
    )

    while i < len(lines):
        if amp_pattern.search(lines[i]):
            output.append(lines[i])
            output.append('0., 0., 1., 1.\n')
            replaced = True
            i += 1

            while i < len(lines) and not is_keyword(lines[i]):
                i += 1
        else:
            output.append(lines[i])
            i += 1

    if not replaced:
        raise RuntimeError(
            'Required amplitude was not found:\n%s'
            % AMPLITUDE_NAME
        )

    return output


def extract_step_boundary_blocks(lines, step_index, end_step_index):
    blocks = []
    i = step_index + 1

    while i < end_step_index:
        if starts_keyword(lines[i], '*Boundary'):
            block = [lines[i]]
            i += 1

            while i < end_step_index and not is_keyword(lines[i]):
                block.append(lines[i])
                i += 1

            blocks.append(block)
        else:
            i += 1

    if len(blocks) == 0:
        raise RuntimeError(
            'No *Boundary block was found in the original Explicit step.'
        )

    return blocks


def insert_blocks_before_index(lines, index, blocks):
    output = []
    output.extend(lines[:index])

    for block in blocks:
        output.extend(block)

    output.extend(lines[index:])

    return output


def ensure_imperfection(lines):
    imp_blocks, imp_ranges = collect_keyword_blocks(lines, '*Imperfection')

    if len(imp_blocks) > 1:
        raise RuntimeError('More than one *IMPERFECTION block exists.')

    if len(imp_blocks) == 1:
        text = ''.join(imp_blocks[0])
        lower = text.lower()

        if IMPERFECTION_FILE_BASE.lower() not in lower:
            raise RuntimeError(
                'Existing *IMPERFECTION does not reference expected FIL base.'
            )

        if ('step=%d' % IMPERFECTION_STEP).lower() not in lower.replace(' ', ''):
            raise RuntimeError(
                'Existing *IMPERFECTION does not use STEP=%d.'
                % IMPERFECTION_STEP
            )

        data_found = False
        for line in imp_blocks[0][1:]:
            s = line.strip()
            if not s or s.startswith('**'):
                continue

            values = [v.strip() for v in s.split(',') if v.strip()]
            if len(values) >= 2:
                mode = int(float(values[0]))
                scale = float(values[1])

                if (
                    mode == IMPERFECTION_MODE
                    and abs(scale - IMPERFECTION_SCALE) <= 1.0e-12
                ):
                    data_found = True

        if not data_found:
            raise RuntimeError(
                'Existing *IMPERFECTION data do not match mode=%d scale=%s.'
                % (IMPERFECTION_MODE, str(IMPERFECTION_SCALE))
            )

        return lines, 'retained'

    step_index = find_first_keyword_index(lines, '*Step')
    if step_index is None:
        raise RuntimeError('Cannot insert *IMPERFECTION because *STEP is missing.')

    block = [
        '*Imperfection, file=%s, step=%d\n'
        % (IMPERFECTION_FILE_BASE, IMPERFECTION_STEP),
        '%d, %.12g\n'
        % (IMPERFECTION_MODE, IMPERFECTION_SCALE),
    ]

    new_lines = lines[:step_index] + block + lines[step_index:]
    return new_lines, 'inserted'


def patch_preprint_model_yes(lines):
    output = []
    patched = False
    heading_seen = False
    inserted = False

    for line in lines:
        if starts_keyword(line, '*Heading'):
            heading_seen = True
            output.append(line)
            continue

        if starts_keyword(line, '*Preprint'):
            if not patched:
                output.append('*Preprint, echo=NO, model=YES, history=NO\n')
                patched = True
                inserted = True
            continue

        if heading_seen and not inserted and is_keyword(line):
            output.append('*Preprint, echo=NO, model=YES, history=NO\n')
            inserted = True

        output.append(line)

    if not inserted:
        output.insert(0, '*Preprint, echo=NO, model=YES, history=NO\n')

    return output


def build_static_step(boundary_blocks):
    block = []

    block.append(
        '*Step, name=Step-1, nlgeom=YES, inc=%d\n'
        % STATIC_MAX_INCREMENTS
    )

    block.append('*Static\n')

    block.append(
        '%.10g, %.10g, %.10g, %.10g\n'
        % (
            STATIC_INITIAL_INCREMENT,
            STATIC_TOTAL_TIME,
            STATIC_MINIMUM_INCREMENT,
            STATIC_MAXIMUM_INCREMENT,
        )
    )

    block.append('*Print, solve=YES\n')

    block.append('** Preserved displacement/constraint boundary blocks from verified Explicit v3\n')

    for b in boundary_blocks:
        block.extend(b)

    block.append('** Standard field output\n')
    block.append(
        '*Output, field, frequency=%d, variable=PRESELECT\n'
        % FIELD_OUTPUT_FREQUENCY
    )

    block.append('** Standard history output\n')
    block.append(
        '*Output, history, frequency=%d, variable=PRESELECT\n'
        % HISTORY_OUTPUT_FREQUENCY
    )

    block.append('** RP load/displacement histories if the named sets exist\n')

    # These requests are valid only when the nsets exist. The final v3 input is
    # expected to contain RP_LOAD_GS and RP_FIX_GS; audit will check existence.
    block.append(
        '*Output, history, frequency=%d\n'
        % HISTORY_OUTPUT_FREQUENCY
    )
    block.append('*Node Output, nset=RP_LOAD_GS\n')
    block.append('U3, RF3\n')
    block.append('*Node Output, nset=RP_FIX_GS\n')
    block.append('U3, RF3\n')

    block.append('*End Step\n')

    return block


def has_nset(lines, name):
    pattern = re.compile(
        r'^\s*\*Nset\b.*\bnset\s*=\s*%s(?:\s*,|\s*$)'
        % re.escape(name),
        re.I
    )

    for line in lines:
        if pattern.search(line):
            return True

    return False


def validate_static_input(lines):
    lower_text = ''.join(lines).lower()

    errors = []
    warnings = []

    if count_keyword(lines, '*Step') != EXPECTED_EXACT_STEP_COUNT:
        errors.append(
            'Number of *Step keywords = %d, expected %d.'
            % (count_keyword(lines, '*Step'), EXPECTED_EXACT_STEP_COUNT)
        )

    if count_keyword(lines, '*Static') != 1:
        errors.append(
            'Number of *Static keywords = %d, expected 1.'
            % count_keyword(lines, '*Static')
        )

    if count_keyword(lines, '*Imperfection') != EXPECTED_EXACT_IMPERFECTION_COUNT:
        errors.append(
            'Number of *Imperfection keywords = %d, expected %d.'
            % (
                count_keyword(lines, '*Imperfection'),
                EXPECTED_EXACT_IMPERFECTION_COUNT
            )
        )

    for text in FORBIDDEN_IN_STANDARD:
        if text.lower() in lower_text:
            errors.append(
                'Forbidden Explicit-only text remains: %s'
                % text
            )

    for text in REQUIRED_IDENTIFIERS:
        if text.lower() not in lower_text:
            errors.append(
                'Required final-v3 identifier missing: %s'
                % text
            )

    contact_count = count_keyword(lines, '*Contact Pair')

    if contact_count < EXPECTED_MIN_CONTACT_PAIR_COUNT:
        errors.append('No *Contact Pair keyword was preserved.')

    first_step = find_first_keyword_index(lines, '*Step')

    if first_step is None:
        errors.append('*Step is missing.')
    else:
        for i, line in enumerate(lines):
            if starts_keyword(line, '*Contact Pair') and i > first_step:
                errors.append(
                    '*Contact Pair appears after *Step at generated line %d.'
                    % (i + 1)
                )

    if not has_nset(lines, 'RP_LOAD_GS'):
        errors.append('Required node set RP_LOAD_GS is missing.')

    if not has_nset(lines, 'RP_FIX_GS'):
        errors.append('Required node set RP_FIX_GS is missing.')

    u3_pattern = re.compile(
        r'^\s*RP_LOAD_GS\s*,\s*3\s*,\s*3\s*,\s*([-+0-9.Ee]+)\s*$',
        re.I | re.M
    )
    matches = u3_pattern.findall(''.join(lines))

    if len(matches) != 1:
        errors.append(
            'Could not uniquely find RP_LOAD_GS, 3, 3, 15.0 boundary line. '
            'Found %d candidates.'
            % len(matches)
        )
    else:
        u3 = float(matches[0])
        if abs(u3 - EXPECTED_U3_TARGET) > 1.0e-9:
            errors.append(
                'RP_LOAD_GS U3 target = %.12g, expected %.12g.'
                % (u3, EXPECTED_U3_TARGET)
            )

    # Verify static data line.
    static_index = find_first_keyword_index(lines, '*Static')

    if static_index is not None:
        data_line = None
        j = static_index + 1

        while j < len(lines):
            s = lines[j].strip()

            if s.startswith('*'):
                break

            if s and not s.startswith('**'):
                data_line = s
                break

            j += 1

        if data_line is None:
            errors.append('*Static has no data line.')
        else:
            try:
                values = [
                    float(v.strip())
                    for v in data_line.split(',')
                    if v.strip()
                ]

                expected = [
                    STATIC_INITIAL_INCREMENT,
                    STATIC_TOTAL_TIME,
                    STATIC_MINIMUM_INCREMENT,
                    STATIC_MAXIMUM_INCREMENT,
                ]

                if len(values) < 4:
                    errors.append('*Static data line has fewer than four values.')
                else:
                    for a, e in zip(values[:4], expected):
                        if abs(a - e) > max(1.0e-14, abs(e) * 1.0e-10):
                            errors.append(
                                '*Static data mismatch: actual=%s expected=%s.'
                                % (str(values[:4]), str(expected))
                            )
                            break
            except Exception as exc:
                errors.append('Cannot parse *Static data line: %s' % str(exc))

    return errors, warnings


# ============================================================
# 2. Locate source and generate target names
# ============================================================

if not os.path.isdir(BASE_DIR):
    raise RuntimeError('BASE_DIR does not exist:\n%s' % BASE_DIR)

BASE_WORK_DIR = find_latest_source_work_directory()

SOURCE_INP_PATH = os.path.join(BASE_WORK_DIR, SOURCE_INP_NAME)

source_fil_in_work_dir = os.path.join(BASE_WORK_DIR, IMPERFECTION_FIL_NAME)

if os.path.isfile(source_fil_in_work_dir):
    SOURCE_FIL_PATH = source_fil_in_work_dir
else:
    found_fil = find_file_under_base(IMPERFECTION_FIL_NAME)

    if found_fil is None:
        raise RuntimeError(
            'Imperfection FIL was not found:\n%s'
            % IMPERFECTION_FIL_NAME
        )

    SOURCE_FIL_PATH = found_fil


NEW_JOB, NEW_INP_PATH = unique_root_file(NEW_JOB_PREFIX, '.inp')
NEW_FIL_PATH = os.path.join(BASE_DIR, IMPERFECTION_FIL_NAME)
LOG_PATH = os.path.join(BASE_DIR, NEW_JOB + '_generation_log.txt')
AUDIT_PATH = os.path.join(BASE_DIR, NEW_JOB + '_pre_submit_audit.txt')


write_log(LOG_PATH, '=' * 100)
write_log(LOG_PATH, 'Generating Static General model from verified Explicit v3 input.')
write_log(LOG_PATH, 'Base directory:\n%s' % BASE_DIR)
write_log(LOG_PATH, 'Source work directory:\n%s' % BASE_WORK_DIR)
write_log(LOG_PATH, 'Source INP:\n%s' % SOURCE_INP_PATH)
write_log(LOG_PATH, 'Source FIL:\n%s' % SOURCE_FIL_PATH)
write_log(LOG_PATH, 'New job:\n%s' % NEW_JOB)
write_log(LOG_PATH, 'New INP:\n%s' % NEW_INP_PATH)
write_log(LOG_PATH, '=' * 100)


# ============================================================
# 3. Copy imperfection FIL to root
# ============================================================

if os.path.isfile(NEW_FIL_PATH):
    if sha256_file(NEW_FIL_PATH) != sha256_file(SOURCE_FIL_PATH):
        raise RuntimeError(
            'A different imperfection FIL with the required name already '
            'exists in BASE_DIR:\n%s'
            % NEW_FIL_PATH
        )
    write_log(LOG_PATH, 'Imperfection FIL already exists in BASE_DIR with matching hash.')
else:
    shutil.copyfile(SOURCE_FIL_PATH, NEW_FIL_PATH)
    write_log(
        LOG_PATH,
        'Copied imperfection FIL to BASE_DIR:\n%s'
        % NEW_FIL_PATH
    )


# ============================================================
# 4. Read and transform final Explicit v3 input
# ============================================================

base_lines = read_lines(SOURCE_INP_PATH)

source_hash = sha256_file(SOURCE_INP_PATH)

base_contact_blocks, base_contact_ranges = collect_keyword_blocks(
    base_lines,
    '*Contact Pair'
)

if len(base_contact_blocks) < EXPECTED_MIN_CONTACT_PAIR_COUNT:
    raise RuntimeError('Source input contains no *Contact Pair definitions.')

# Remove Standard-invalid or Explicit-only blocks globally.
working_lines = remove_keyword_blocks(
    base_lines,
    [
        '*Contact Pair',
        '*Dynamic',
        '*Fixed Mass Scaling',
        '*Bulk Viscosity',
    ]
)

# Normalize Smooth Step amplitude to static pseudo-time.
working_lines = normalize_amp1(working_lines)

# Locate original step after removal of Explicit-specific procedures.
step_index = find_first_keyword_index(working_lines, '*Step')
if step_index is None:
    raise RuntimeError('Source input has no *Step keyword after cleanup.')

end_step_index = find_matching_end_step(working_lines, step_index)

# Extract step boundary definitions before rebuilding step.
boundary_blocks = extract_step_boundary_blocks(
    working_lines,
    step_index,
    end_step_index
)

# Model data before and after old step.
pre_step_lines = working_lines[:step_index]
post_step_lines = working_lines[end_step_index + 1:]

if len(post_step_lines) > 0:
    # Usually empty after a single step model. Keep comments only; hard-stop if
    # another keyword appears because this would mean the model is not single-step.
    for line in post_step_lines:
        if is_keyword(line) and not line.lstrip().startswith('**'):
            raise RuntimeError(
                'Unexpected keyword after old *End Step:\n%s'
                % line.strip()
            )

# Insert original Contact Pair blocks before *Imperfection if possible; otherwise
# before the rebuilt *Step. Do not edit these blocks.
imp_index = find_first_keyword_index(pre_step_lines, '*Imperfection')

if imp_index is None:
    pre_step_with_contacts = pre_step_lines + ['** Original Contact Pair blocks moved before Standard step\n']
    for block in base_contact_blocks:
        pre_step_with_contacts.extend(block)
else:
    contact_insert_block = ['** Original Contact Pair blocks moved before Standard step\n']
    for block in base_contact_blocks:
        contact_insert_block.extend(block)

    pre_step_with_contacts = insert_blocks_before_index(
        pre_step_lines,
        imp_index,
        [contact_insert_block]
    )

# Temporarily assemble model data and ensure imperfection exists/is correct.
tmp_lines = pre_step_with_contacts + ['*Step, name=TEMP\n', '*End Step\n']
tmp_lines, imp_action = ensure_imperfection(tmp_lines)

# Remove temporary step lines.
temp_step_index = find_first_keyword_index(tmp_lines, '*Step')
if temp_step_index is None:
    raise RuntimeError('Internal error: temporary step missing.')

model_data_lines = tmp_lines[:temp_step_index]

# Rebuild the Standard step.
static_step_lines = build_static_step(boundary_blocks)

new_lines = model_data_lines + static_step_lines

new_lines = patch_preprint_model_yes(new_lines)


# ============================================================
# 5. Validate generated Static input before writing/submitting
# ============================================================

errors, warnings = validate_static_input(new_lines)

audit = []
audit.append('Static General conversion pre-submit audit\n')
audit.append('=' * 100 + '\n')
audit.append('Source INP: %s\n' % SOURCE_INP_PATH)
audit.append('Source SHA-256: %s\n' % source_hash)
audit.append('New INP: %s\n' % NEW_INP_PATH)
audit.append('Imperfection FIL in root: %s\n' % NEW_FIL_PATH)
audit.append('Imperfection action: %s\n' % imp_action)
audit.append('\n')
audit.append('Procedure\n')
audit.append('-' * 100 + '\n')
audit.append('*Static data: %.10g, %.10g, %.10g, %.10g\n'
             % (
                 STATIC_INITIAL_INCREMENT,
                 STATIC_TOTAL_TIME,
                 STATIC_MINIMUM_INCREMENT,
                 STATIC_MAXIMUM_INCREMENT,
             ))
audit.append('Max increments: %d\n' % STATIC_MAX_INCREMENTS)
audit.append('Auto submit full Static General job: %s\n' % str(AUTO_SUBMIT))
audit.append('Wait for completion: %s\n' % str(WAIT_FOR_COMPLETION))
audit.append('\n')
audit.append('Keyword counts\n')
audit.append('-' * 100 + '\n')
audit.append('*Step: %d\n' % count_keyword(new_lines, '*Step'))
audit.append('*Static: %d\n' % count_keyword(new_lines, '*Static'))
audit.append('*Dynamic: %d\n' % count_keyword(new_lines, '*Dynamic'))
audit.append('*Fixed Mass Scaling: %d\n' % count_keyword(new_lines, '*Fixed Mass Scaling'))
audit.append('*Bulk Viscosity: %d\n' % count_keyword(new_lines, '*Bulk Viscosity'))
audit.append('*Imperfection: %d\n' % count_keyword(new_lines, '*Imperfection'))
audit.append('*Contact Pair: %d\n' % count_keyword(new_lines, '*Contact Pair'))
audit.append('*Boundary blocks retained from old step: %d\n' % len(boundary_blocks))
audit.append('\n')
audit.append('Required identifiers\n')
audit.append('-' * 100 + '\n')

joined_lower = ''.join(new_lines).lower()

for item in REQUIRED_IDENTIFIERS:
    if item.lower() in joined_lower:
        audit.append('FOUND: %s\n' % item)
    else:
        audit.append('NOT FOUND: %s\n' % item)

audit.append('\n')
audit.append('Validation errors\n')
audit.append('-' * 100 + '\n')

if len(errors) == 0:
    audit.append('NONE\n')
else:
    for e in errors:
        audit.append('ERROR: %s\n' % e)

audit.append('\n')
audit.append('Validation warnings\n')
audit.append('-' * 100 + '\n')

if len(warnings) == 0:
    audit.append('NONE\n')
else:
    for w in warnings:
        audit.append('WARNING: %s\n' % w)

audit.append('\n')
audit.append('Final decision\n')
audit.append('-' * 100 + '\n')

if len(errors) == 0:
    audit.append('AUDIT_PASS = TRUE\n')
else:
    audit.append('AUDIT_PASS = FALSE\n')

write_lines_no_overwrite(AUDIT_PATH, audit)

write_log(LOG_PATH, 'Pre-submit audit written:\n%s' % AUDIT_PATH)

if len(errors) > 0:
    raise RuntimeError(
        'Pre-submit audit failed. Job will not be submitted.\n%s'
        % AUDIT_PATH
    )


# ============================================================
# 6. Write input and directly submit full Standard job
# ============================================================

write_lines_no_overwrite(NEW_INP_PATH, new_lines)

write_log(LOG_PATH, 'Wrote Static General input:\n%s' % NEW_INP_PATH)

os.chdir(BASE_DIR)

if NEW_JOB in mdb.jobs.keys():
    del mdb.jobs[NEW_JOB]

mdb.JobFromInputFile(
    name=NEW_JOB,
    inputFileName=NEW_INP_PATH,
    type=ANALYSIS,
    memory=MEMORY_PERCENT,
    memoryUnits=PERCENTAGE,
    getMemoryFromAnalysis=False,
    userSubroutine='',
    scratch=BASE_DIR,
    resultsFormat=ODB,
    multiprocessingMode=DEFAULT,
    numCpus=N_CPUS,
    numDomains=N_CPUS,
    numGPUs=0
)

if AUTO_SUBMIT:
    mdb.jobs[NEW_JOB].submit(consistencyChecking=OFF)

    write_log(
        LOG_PATH,
        'Submitted full Static General job:\n%s'
        % NEW_JOB
    )

    if WAIT_FOR_COMPLETION:
        mdb.jobs[NEW_JOB].waitForCompletion()

        write_log(
            LOG_PATH,
            'Job completed with status:\n%s'
            % str(mdb.jobs[NEW_JOB].status)
        )
else:
    write_log(LOG_PATH, 'Job created but not submitted because AUTO_SUBMIT=False.')

print('=' * 100)
print('Static General generation completed.')
print('Job submitted:' if AUTO_SUBMIT else 'Job created:')
print(NEW_JOB)
print('All generated files are directly in:')
print(BASE_DIR)
print('Input:')
print(NEW_INP_PATH)
print('Audit:')
print(AUDIT_PATH)
print('Log:')
print(LOG_PATH)
print('No subdirectory was created.')
print('=' * 100)

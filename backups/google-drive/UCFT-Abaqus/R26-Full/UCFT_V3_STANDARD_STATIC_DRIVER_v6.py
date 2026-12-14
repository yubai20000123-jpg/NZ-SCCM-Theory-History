# -*- coding: utf-8 -*-
r"""
UCFT v3 -> Abaqus/Standard Static General (driver v6)
Single-file, non-destructive driver for Abaqus R2019x.

Recommended execution:
    Open "Abaqus Command" for R2019x, then run:
    C:\SIMULIA\Commands\abq2019.bat python "FULL_PATH\UCFT_V3_STANDARD_STATIC_DRIVER_v6.py"

It can also be executed by Abaqus/CAE: File -> Run Script.
The script itself calls the exact R2019x command configured below.

SAFETY GUARANTEES
-----------------
1. No existing file or directory is deleted.
2. No existing file is moved, renamed, overwritten, or edited in place.
3. Every execution creates new timestamped result and scratch directories.
4. The source Explicit v3 input and the imperfection FIL are hashed before and
   after execution.
5. Default mode is DATA CHECK ONLY. A probe or full solution must be selected
   explicitly in the CONFIGURATION section.
6. A full 15 mm solution is blocked unless disk and commit-memory gates pass.
"""

from __future__ import print_function

import ctypes
import datetime
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time
import traceback

try:
    import __builtin__ as _py_builtins
except ImportError:
    import builtins as _py_builtins


# =============================================================================
# CONFIGURATION: EDIT ONLY THIS SECTION
# =============================================================================

# Available modes:
#   "PREPARE_ONLY"
#   "DATACHECK_ONLY"          <- safest first run; current default
#   "DATACHECK_THEN_PROBE"    <- Data Check then U3=0.15 mm
#   "DATACHECK_PROBE_THEN_FULL" <- Data Check, probe, then full 15 mm
RUN_MODE = "DATACHECK_ONLY"

# Exact Abaqus R2019x launcher. Do not use the bare "abaqus" command because
# this computer's bare command points to Abaqus 2022.
ABAQUS_COMMAND = r"C:\SIMULIA\Commands\abq2019.bat"

# Accepted final Explicit v3 input.
SOURCE_EXPLICIT_INP = (
    r"C:\03SCI\abaqus-UCFT test\temp"
    r"\GS_EXP_END_BEARING_TIEDNSET_FRIC_V3_20260711_185717"
    r"\Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp"
)

# R2019x linear-buckling result file used by *IMPERFECTION.
IMPERFECTION_FIL = (
    r"C:\03SCI\abaqus-UCFT test\temp"
    r"\GS_EXP_END_BEARING_TIEDNSET_FRIC_V3_20260711_185717"
    r"\Buckle-Test-T120-360-0707-GS-Buckle-CAE-v23-fix1.fil"
)

# Exact accepted-file fingerprints. The script stops before creating a solver
# job if either file differs from the audited final v3 files.
EXPECTED_SOURCE_INP_SHA256 = (
    "D16E4B6020ED8AA028CAB09AA68ED8DF8F579502636FBFBA1CE6D156BE9DAE22"
)
EXPECTED_IMPERFECTION_FIL_SHA256 = (
    "90479468D47F86884C54708837D371854A2FA8802289D5F66DE7150776FEC300"
)

# Permanent generated inputs, Abaqus results, logs, and audit reports.
# Keep this path short and free of spaces for the R2019x command parser.
RESULT_ROOT = r"C:\03SCI\Abaqus_STD_V3\RESULTS"

# Sparse-matrix, temporary, and solver scratch files.
# This is separate from RESULT_ROOT, short, and free of spaces.
# Nothing is auto-deleted.
SCRATCH_ROOT = r"C:\03SCI\Abaqus_STD_V3\SCRATCH"

# Abaqus job resources.
CPUS = 8
MEMORY_PERCENT = 80

# Static General common controls.
STEP_TIME = 1.0
MAX_INCREMENTS = 100000

# Full analysis: 15 mm displacement control.
FULL_U3_MM = 15.0
FULL_INITIAL_INCREMENT = 1.0e-4
FULL_MINIMUM_INCREMENT = 1.0e-8
FULL_MAXIMUM_INCREMENT = 5.0e-3

# Probe analysis: 1% of the full displacement.
PROBE_U3_MM = 0.15
PROBE_INITIAL_INCREMENT = 1.0e-3
PROBE_MINIMUM_INCREMENT = 1.0e-8
PROBE_MAXIMUM_INCREMENT = 5.0e-2

# Initial geometric imperfection: must match the accepted v3 model.
EXPECTED_IMPERFECTION_FILE_BASE = (
    "Buckle-Test-T120-360-0707-GS-Buckle-CAE-v23-fix1"
)
EXPECTED_IMPERFECTION_STEP = 1
EXPECTED_IMPERFECTION_MODE = 1
EXPECTED_IMPERFECTION_SCALE = 4.125

# Displacement amplitude.
# The original Explicit Smooth Step is normalized from 0-5 s to 0-1 pseudo-time.
AMPLITUDE_NAME = "Amp-1"

# Contact initialization in Abaqus/Standard R2019x.
#
# For *CONTACT PAIR in R2019x, ADJUST must be a nonnegative numerical
# adjustment-zone depth or a node-set label. ADJUST=YES is not used here:
# R2019x interprets YES as a node-set name unless the newer
# ADJUST=YES/POSITION TOLERANCE syntax is available and used consistently.
#
# ADJUST=0.0 performs a strain-free adjustment only for secondary nodes that
# initially penetrate the main surface. This is the closest conservative
# transfer of Explicit's automatic removal of initial overclosures without
# closing positive initial gaps.
STANDARD_CONTACT_ADJUST_VALUE = 0.0

# Friction mu=0.4 introduces significant unsymmetric tangent terms.
# TRUE is selected for the first Standard solution for convergence fidelity.
# It increases RAM, scratch, and factorization time.
USE_UNSYMMETRIC_MATRIX = True

# Global automatic stabilization is OFF because CDP viscosity=1.0E-05 already
# supplies material regularization. Enable only after a separate decision.
USE_AUTOMATIC_STABILIZATION = False
STABILIZATION_DISSIPATED_ENERGY_FRACTION = 2.0e-4
STABILIZATION_ALLSDTOL = 0.05

# Output controls.
FIELD_OUTPUT_FREQUENCY = 10
HISTORY_OUTPUT_FREQUENCY = 1

# Restart output is useful for a long full run but consumes disk.
# It is used only in the FULL input, not Data Check or probe.
FULL_RESTART_FREQUENCY = 20
FULL_RESTART_OVERLAY = True

# Resource gates. The script reports resources and stops before unsafe stages.
DATACHECK_MIN_FREE_DISK_GIB = 10.0
PROBE_MIN_FREE_DISK_GIB = 25.0
PROBE_MIN_COMMIT_HEADROOM_GIB = 20.0
FULL_MIN_FREE_DISK_GIB = 100.0
FULL_MIN_COMMIT_HEADROOM_GIB = 30.0

# Deliberate emergency overrides. Keep FALSE for the first runs.
ALLOW_PROBE_BELOW_RESOURCE_GATE = False
ALLOW_FULL_BELOW_RESOURCE_GATE = False

# The source has known nonfatal model warnings (repeated Tie secondary nodes,
# intersecting contact-pair regions, contact normals, and missing main-surface
# intersections). The script never repairs these automatically. After review
# of a successful Data Check, set the following flag to True before allowing
# an automatic probe. It is False by default to prevent unattended escalation.
ALLOW_PROBE_WITH_KNOWN_MODEL_WARNINGS = False

# A full analysis is allowed only after the probe completed. If the probe
# completed with warnings, this separate explicit authorization is required.
ALLOW_FULL_AFTER_PROBE_WARNINGS = False

# Runtime interface:
# - No sys.exit() is used, so Abaqus/CAE will not be closed by this script.
# - The external Abaqus command window is hidden.
# - A fixed diagnostic log is written beside this .py file.
# - When started from an interactive Abaqus Command terminal, the script waits
#   for Enter before returning so the final message remains visible.
HIDE_EXTERNAL_COMMAND_WINDOW = True
PAUSE_INTERACTIVE_TERMINAL_AT_END = True
DIAGNOSTIC_LOG_NAME = "UCFT_V3_STANDARD_STATIC_DRIVER_LAST_RUN.log"

# =============================================================================
# END CONFIGURATION
# =============================================================================


EXPECTED_MODEL_COUNTS = {
    "PART": 5,
    "INSTANCE": 28,
    "MATERIAL": 5,
    "SURFACE": 118,
    "TIE": 42,
    "EMBEDDED ELEMENT": 1,
    "COUPLING": 2,
    "CONTACT PAIR": 16,
    "STEP": 1,
    "DYNAMIC": 1,
    "IMPERFECTION": 1,
}

EXPECTED_USER_NODES = 36985
EXPECTED_C3D8R_ELEMENTS = 17376
EXPECTED_S4R_ELEMENTS = 10196
EXPECTED_USER_ELEMENTS = 27572

REQUIRED_SOURCE_TOKENS = [
    b"RP_LOAD_GS",
    b"RP_FIX_GS",
    b"STEEL_LOAD_END_ALL_NODES_TIED",
    b"STEEL_FIX_END_ALL_NODES_TIED",
    b"TIE_LOAD_GS_TO_STEEL_END_TIEDNSET",
    b"TIE_FIX_GS_TO_STEEL_END_TIEDNSET",
    b"TIE_LOAD_GS_NEGY_TO_UHPC_END",
    b"TIE_LOAD_GS_POSY_TO_UHPC_END",
    b"TIE_FIX_GS_NEGY_TO_UHPC_END",
    b"TIE_FIX_GS_POSY_TO_UHPC_END",
    b"CLEAN_HARD_FRIC_MU04",
    b"*CONCRETE DAMAGED PLASTICITY",
    b"*CONCRETE COMPRESSION DAMAGE",
    b"*CONCRETE TENSION DAMAGE",
    b"*EMBEDDED ELEMENT",
]

KNOWN_WARNING_PATTERNS = [
    ("repeated Tie secondary nodes", b"SECONDARY NODE IN MORE THAN ONE TIE"),
    ("repeated Tie secondary nodes", b"USED MORE THAN ONCE AS A SECONDARY NODE"),
    ("intersecting contact pairs", b"INTERSECT"),
    ("surface normals over 30 degrees", b"30 DEGREES"),
    ("missing master/main intersection", b"MASTER INTERSECTION"),
    ("missing master/main intersection", b"MAIN SURFACE INTERSECTION"),
    ("adjusted contact nodes", b"NODEADJUST"),
    ("inactive degrees of freedom", b"IS NOT ACTIVE IN THE MODEL"),
    ("zero pivot", b"ZERO PIVOT"),
    ("numerical singularity", b"NUMERICAL SINGULARITY"),
    ("initial overclosure", b"INITIAL OVERCLOSURE"),
]


# -----------------------------------------------------------------------------
# Persistent runtime diagnostics
# -----------------------------------------------------------------------------

def script_directory():
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except Exception:
        return os.getcwd()


def diagnostic_log_path():
    return os.path.join(script_directory(), DIAGNOSTIC_LOG_NAME)


def append_diagnostic(message):
    """Best-effort UTF-8 diagnostic logging that never interrupts analysis."""
    try:
        stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = "[%s] %s\r\n" % (stamp, message)
        with open(diagnostic_log_path(), "ab") as handle:
            handle.write(line.encode("utf-8", "replace"))
    except Exception:
        pass


def write_diagnostic_traceback(prefix):
    try:
        append_diagnostic(prefix)
        trace = traceback.format_exc()
        append_diagnostic(trace)
    except Exception:
        pass


def pause_if_interactive():
    if not PAUSE_INTERACTIVE_TERMINAL_AT_END:
        return
    try:
        if sys.stdin is not None and sys.stdin.isatty():
            try:
                input_function = raw_input
            except NameError:
                input_function = input
            input_function("Press Enter to return...")
    except Exception:
        pass


# -----------------------------------------------------------------------------
# Basic file and time utilities
# -----------------------------------------------------------------------------

def now_stamp():
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")


def ascii_path(path):
    return os.path.abspath(os.path.expandvars(os.path.expanduser(path)))


def ensure_existing_file(path, label):
    path = ascii_path(path)
    if not os.path.isfile(path):
        raise RuntimeError("%s not found: %s" % (label, path))
    return path


def ensure_root(path):
    path = ascii_path(path)
    if not os.path.isdir(path):
        os.makedirs(path)
    return path


def validate_abaqus_generated_root(path, label):
    """
    R2019x on Windows can misparse scratch/work command-line values containing
    spaces even when quotes are present. Generated solver paths must therefore
    be short and contain no spaces or shell metacharacters.
    """
    absolute = ascii_path(path)
    forbidden = [' ', '&', '(', ')', '^', '%', '!', '"', "'"]
    bad = [char for char in forbidden if char in absolute]
    if bad:
        raise RuntimeError(
            "%s contains characters unsafe for the R2019x command parser: %s"
            % (label, repr(bad))
        )
    if len(absolute) > 120:
        raise RuntimeError(
            "%s is too long for conservative R2019x Windows use: %s"
            % (label, absolute)
        )
    return absolute


def create_unique_directory(parent, prefix):
    parent = validate_abaqus_generated_root(parent, "generated directory root")
    parent = ensure_root(parent)
    base = os.path.join(parent, prefix + "_" + now_stamp())
    path = base
    index = 2
    while os.path.exists(path):
        path = base + "_v" + str(index)
        index += 1
    os.makedirs(path)
    return path


def write_new(path, content):
    if os.path.exists(path):
        raise RuntimeError("Refusing to overwrite existing file: %s" % path)
    if not isinstance(content, bytes):
        content = content.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(content)


def copy_new(source, destination):
    if os.path.exists(destination):
        raise RuntimeError("Refusing to overwrite existing file: %s" % destination)
    shutil.copy2(source, destination)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest().upper()


# -----------------------------------------------------------------------------
# Abaqus input parsing helpers
# -----------------------------------------------------------------------------

def keyword_name(line):
    stripped = line.lstrip()
    if not stripped.startswith(b"*") or stripped.startswith(b"**"):
        return b""
    return stripped.split(b",", 1)[0].strip().upper()


def is_any_keyword(line):
    return line.lstrip().startswith(b"*")


def count_keyword(lines, target):
    target = target.upper()
    return _py_builtins.sum(1 for line in lines if keyword_name(line) == target)


def find_first_keyword(lines, target, start=0):
    target = target.upper()
    for index in range(start, len(lines)):
        if keyword_name(lines[index]) == target:
            return index
    return None


def collect_blocks(lines, target):
    target = target.upper()
    blocks = []
    ranges = []
    index = 0
    while index < len(lines):
        if keyword_name(lines[index]) == target:
            start = index
            index += 1
            while index < len(lines) and not is_any_keyword(lines[index]):
                index += 1
            blocks.append(lines[start:index])
            ranges.append((start + 1, index))
        else:
            index += 1
    return blocks, ranges


def remove_blocks(lines, targets):
    target_set = set(item.upper() for item in targets)
    output = []
    index = 0
    while index < len(lines):
        if keyword_name(lines[index]) in target_set:
            index += 1
            while index < len(lines) and not is_any_keyword(lines[index]):
                index += 1
        else:
            output.append(lines[index])
            index += 1
    return output


def block_hash(block):
    data = b"".join(block).replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(data).hexdigest().upper()


def contact_block_signature(block):
    """
    Compare Contact Pair physical content while ignoring only the
    Standard-only ADJUST parameter added by this script.
    """
    if not block or keyword_name(block[0]) != b"*CONTACT PAIR":
        raise RuntimeError("Invalid Contact Pair block.")
    keyword = block[0].strip().replace(b"\r", b"").replace(b"\n", b"")
    tokens = [item.strip().upper() for item in keyword.split(b",")]
    filtered = []
    for token in tokens:
        if token.startswith(b"ADJUST="):
            continue
        filtered.append(token)
    data = b"".join(block[1:]).replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return (tuple(filtered), hashlib.sha256(data).hexdigest().upper())


def parse_contact_adjust_value(keyword_line):
    """Return the numerical Contact Pair ADJUST value, or None if absent."""
    keyword = keyword_line.strip().replace(b"\r", b"").replace(b"\n", b"")
    match = re.search(br"(?:^|,)\s*ADJUST\s*=\s*([^,\s]+)", keyword, re.I)
    if not match:
        return None
    raw = match.group(1)
    try:
        return float(raw)
    except Exception:
        raise RuntimeError(
            "Contact Pair ADJUST must be numerical for this R2019x workflow; "
            "found %s." % raw.decode("latin-1")
        )


def make_standard_contact_block(block, newline):
    """
    Add the R2019x-compatible strain-free overclosure adjustment.

    The accepted Explicit source contains no ADJUST parameter. Refuse to merge
    an unexpected pre-existing Contact Pair adjustment because that could
    silently alter the intended contact initialization.
    """
    signature_before = contact_block_signature(block)
    keyword = block[0].strip().replace(b"\r", b"").replace(b"\n", b"")
    existing_adjust = parse_contact_adjust_value(keyword)
    if existing_adjust is not None:
        raise RuntimeError(
            "Unexpected pre-existing Contact Pair ADJUST parameter in the "
            "accepted Explicit source."
        )

    adjust_value = float(STANDARD_CONTACT_ADJUST_VALUE)
    if adjust_value < 0.0:
        raise RuntimeError("STANDARD_CONTACT_ADJUST_VALUE must be nonnegative.")

    new_keyword = keyword + (
        ", adjust=%.16g" % adjust_value
    ).encode("ascii")
    transformed = [new_keyword + newline] + list(block[1:])

    if contact_block_signature(transformed) != signature_before:
        raise RuntimeError("Contact Pair transformation changed physical content.")
    if parse_contact_adjust_value(transformed[0]) != adjust_value:
        raise RuntimeError("Contact Pair numerical ADJUST insertion failed.")
    return transformed


def parse_name_parameter(line):
    match = re.search(br"\bNAME\s*=\s*([^,\r\n]+)", line, re.I)
    if not match:
        return None
    return match.group(1).strip().decode("latin-1")


def count_data_records(lines, start_index):
    count = 0
    index = start_index + 1
    while index < len(lines) and not is_any_keyword(lines[index]):
        stripped = lines[index].strip()
        if stripped and not stripped.startswith(b"**"):
            count += 1
        index += 1
    return count, index


def parse_model_scale(lines):
    part_nodes = {}
    part_elements = {}
    current_part = None
    instance_parts = []
    assembly_direct_nodes = 0
    inside_assembly = False

    index = 0
    while index < len(lines):
        key = keyword_name(lines[index])

        if key == b"*PART":
            current_part = parse_name_parameter(lines[index])
            if not current_part:
                raise RuntimeError("A *Part without NAME was found.")
            part_nodes[current_part] = 0
            part_elements[current_part] = {}

        elif key == b"*END PART":
            current_part = None

        elif key == b"*ASSEMBLY":
            inside_assembly = True

        elif key == b"*END ASSEMBLY":
            inside_assembly = False

        elif key == b"*INSTANCE":
            name_match = re.search(br"\bPART\s*=\s*([^,\r\n]+)", lines[index], re.I)
            if not name_match:
                raise RuntimeError("An *Instance without PART was found.")
            instance_parts.append(name_match.group(1).strip().decode("latin-1"))

        elif key == b"*NODE":
            record_count, next_index = count_data_records(lines, index)
            if current_part is not None:
                part_nodes[current_part] += record_count
            elif inside_assembly:
                assembly_direct_nodes += record_count
            index = next_index - 1

        elif key == b"*ELEMENT":
            type_match = re.search(br"\bTYPE\s*=\s*([^,\r\n]+)", lines[index], re.I)
            if not type_match:
                raise RuntimeError("An *Element block without TYPE was found.")
            element_type = type_match.group(1).strip().decode("latin-1").upper()
            record_count, next_index = count_data_records(lines, index)
            if current_part is None:
                raise RuntimeError("Element block outside a Part is not expected.")
            part_elements[current_part][element_type] = (
                part_elements[current_part].get(element_type, 0) + record_count
            )
            index = next_index - 1

        index += 1

    instantiated_nodes = assembly_direct_nodes
    instantiated_elements = {}

    for part_name in instance_parts:
        if part_name not in part_nodes:
            raise RuntimeError("Instance references unknown Part: %s" % part_name)
        instantiated_nodes += part_nodes[part_name]
        for element_type, count in part_elements[part_name].items():
            instantiated_elements[element_type] = (
                instantiated_elements.get(element_type, 0) + count
            )

    return {
        "part_nodes": part_nodes,
        "part_elements": part_elements,
        "instance_parts": instance_parts,
        "assembly_direct_nodes": assembly_direct_nodes,
        "instantiated_nodes": instantiated_nodes,
        "instantiated_elements": instantiated_elements,
        "instantiated_total_elements": _py_builtins.sum(instantiated_elements.values()),
    }


def parse_imperfection(lines):
    index = find_first_keyword(lines, b"*IMPERFECTION")
    if index is None:
        raise RuntimeError("*IMPERFECTION was not found.")

    keyword = lines[index].strip()
    file_match = re.search(br"\bFILE\s*=\s*([^,\s]+)", keyword, re.I)
    step_match = re.search(br"\bSTEP\s*=\s*(\d+)", keyword, re.I)
    if not file_match or not step_match:
        raise RuntimeError("Cannot parse FILE and STEP from *IMPERFECTION.")

    data_lines = []
    cursor = index + 1
    while cursor < len(lines) and not is_any_keyword(lines[cursor]):
        if lines[cursor].strip() and not lines[cursor].lstrip().startswith(b"**"):
            data_lines.append(lines[cursor].strip())
        cursor += 1

    if len(data_lines) != 1:
        raise RuntimeError("Expected exactly one imperfection data line.")

    values = [item.strip() for item in data_lines[0].split(b",")]
    if len(values) < 2:
        raise RuntimeError("Cannot parse imperfection mode and scale.")

    return {
        "file_base": file_match.group(1).decode("latin-1"),
        "step": int(step_match.group(1)),
        "mode": int(float(values[0])),
        "scale": float(values[1]),
    }


def parse_friction_value(lines):
    for index, line in enumerate(lines):
        if keyword_name(line) == b"*FRICTION":
            cursor = index + 1
            while cursor < len(lines) and not is_any_keyword(lines[cursor]):
                stripped = lines[cursor].strip()
                if stripped and not stripped.startswith(b"**"):
                    return float(stripped.split(b",")[0])
                cursor += 1
    raise RuntimeError("*Friction value was not found.")


def parse_cdp_viscosity(lines):
    material_start = None
    for index, line in enumerate(lines):
        if keyword_name(line) == b"*MATERIAL":
            name = parse_name_parameter(line)
            if name and name.upper() == "UC141":
                material_start = index
                break
    if material_start is None:
        raise RuntimeError("Material UC141 was not found.")

    index = material_start + 1
    while index < len(lines):
        key = keyword_name(lines[index])
        if key == b"*MATERIAL":
            break
        if key == b"*CONCRETE DAMAGED PLASTICITY":
            cursor = index + 1
            while cursor < len(lines) and not is_any_keyword(lines[cursor]):
                stripped = lines[cursor].strip()
                if stripped and not stripped.startswith(b"**"):
                    values = [item.strip() for item in stripped.split(b",") if item.strip()]
                    if len(values) < 5:
                        raise RuntimeError("CDP data line has fewer than five values.")
                    return float(values[4])
                cursor += 1
        index += 1

    raise RuntimeError("*Concrete Damaged Plasticity data was not found in UC141.")


def validate_source_model(source_data):
    lines = source_data.splitlines(True)
    report = []

    for token in REQUIRED_SOURCE_TOKENS:
        if token.upper() not in source_data.upper():
            raise RuntimeError("Required model token missing: %s" % token.decode("latin-1"))

    for label, expected in EXPECTED_MODEL_COUNTS.items():
        actual = count_keyword(lines, ("*" + label).encode("ascii"))
        if actual != expected:
            raise RuntimeError(
                "Unexpected *%s count: expected %d, found %d."
                % (label, expected, actual)
            )
        report.append("*%s count = %d [PASS]" % (label, actual))

    scale = parse_model_scale(lines)
    c3d8r = scale["instantiated_elements"].get("C3D8R", 0)
    s4r = scale["instantiated_elements"].get("S4R", 0)

    if scale["instantiated_nodes"] != EXPECTED_USER_NODES:
        raise RuntimeError(
            "Unexpected instantiated user-node count: expected %d, found %d."
            % (EXPECTED_USER_NODES, scale["instantiated_nodes"])
        )
    if c3d8r != EXPECTED_C3D8R_ELEMENTS:
        raise RuntimeError(
            "Unexpected C3D8R count: expected %d, found %d."
            % (EXPECTED_C3D8R_ELEMENTS, c3d8r)
        )
    if s4r != EXPECTED_S4R_ELEMENTS:
        raise RuntimeError(
            "Unexpected S4R count: expected %d, found %d."
            % (EXPECTED_S4R_ELEMENTS, s4r)
        )
    if scale["instantiated_total_elements"] != EXPECTED_USER_ELEMENTS:
        raise RuntimeError(
            "Unexpected total element count: expected %d, found %d."
            % (EXPECTED_USER_ELEMENTS, scale["instantiated_total_elements"])
        )

    imperfection = parse_imperfection(lines)
    if imperfection["file_base"] != EXPECTED_IMPERFECTION_FILE_BASE:
        raise RuntimeError("Unexpected imperfection FILE base.")
    if imperfection["step"] != EXPECTED_IMPERFECTION_STEP:
        raise RuntimeError("Unexpected imperfection STEP.")
    if imperfection["mode"] != EXPECTED_IMPERFECTION_MODE:
        raise RuntimeError("Unexpected imperfection mode.")
    if abs(imperfection["scale"] - EXPECTED_IMPERFECTION_SCALE) > 1.0e-12:
        raise RuntimeError("Unexpected imperfection scale.")

    friction = parse_friction_value(lines)
    if abs(friction - 0.4) > 1.0e-12:
        raise RuntimeError("Unexpected friction coefficient: %.12g" % friction)

    cdp_viscosity = parse_cdp_viscosity(lines)
    if abs(cdp_viscosity - 1.0e-5) > 1.0e-12:
        raise RuntimeError("Unexpected CDP viscosity: %.12g" % cdp_viscosity)

    report.extend([
        "Instantiated user nodes = %d [PASS]" % scale["instantiated_nodes"],
        "C3D8R elements = %d [PASS]" % c3d8r,
        "S4R elements = %d [PASS]" % s4r,
        "Total user elements = %d [PASS]" % scale["instantiated_total_elements"],
        "Friction coefficient = %.6f [PASS]" % friction,
        "CDP viscosity = %.9g [PASS]" % cdp_viscosity,
        "Imperfection FILE = %s [PASS]" % imperfection["file_base"],
        "Imperfection STEP = %d [PASS]" % imperfection["step"],
        "Imperfection Mode = %d [PASS]" % imperfection["mode"],
        "Imperfection scale = %.6f [PASS]" % imperfection["scale"],
    ])

    return {
        "lines": lines,
        "scale": scale,
        "imperfection": imperfection,
        "friction": friction,
        "cdp_viscosity": cdp_viscosity,
        "report": report,
    }


# -----------------------------------------------------------------------------
# Surgical conversion from accepted Explicit v3 to Standard
# -----------------------------------------------------------------------------

def replace_amplitude(lines, newline):
    name_bytes = AMPLITUDE_NAME.encode("ascii")
    pattern = re.compile(
        br"^\*AMPLITUDE\s*,.*\bNAME\s*=\s*" + re.escape(name_bytes) + br"\b",
        re.I
    )

    output = []
    replaced = 0
    index = 0
    while index < len(lines):
        if pattern.match(lines[index].strip()):
            output.append(lines[index])
            output.append(b"0., 0., 1.000000, 1." + newline)
            replaced += 1
            index += 1
            while index < len(lines) and not is_any_keyword(lines[index]):
                index += 1
        else:
            output.append(lines[index])
            index += 1

    if replaced != 1:
        raise RuntimeError("Expected one amplitude %s, replaced %d." % (AMPLITUDE_NAME, replaced))
    return output


def insert_contact_pairs_as_model_data(lines, contact_blocks, newline):
    interaction_index = find_first_keyword(lines, b"*SURFACE INTERACTION")
    if interaction_index is None:
        raise RuntimeError("*Surface Interaction was not found.")

    boundary_after_interaction = find_first_keyword(
        lines, b"*BOUNDARY", start=interaction_index + 1
    )
    if boundary_after_interaction is None:
        raise RuntimeError("The RP initial *Boundary after interaction was not found.")

    insertion = [
        b"** ------------------------------------------------------------" + newline,
        b"** Abaqus/Standard model-data contact pairs: relocated before Step" + newline,
        b"** ------------------------------------------------------------" + newline,
    ]
    for block in contact_blocks:
        insertion.extend(make_standard_contact_block(block, newline))

    return (
        lines[:boundary_after_interaction]
        + insertion
        + lines[boundary_after_interaction:]
    )


def replace_step_and_procedure(lines, initial_inc, min_inc, max_inc, newline):
    step_index = find_first_keyword(lines, b"*STEP")
    if step_index is None:
        raise RuntimeError("*Step was not found.")
    if count_keyword(lines, b"*STEP") != 1:
        raise RuntimeError("Exactly one *Step is required.")

    step_header = b"*Step, name=Step-1, nlgeom=YES, inc=%d" % MAX_INCREMENTS
    if USE_UNSYMMETRIC_MATRIX:
        step_header += b", unsymm=YES"

    if USE_AUTOMATIC_STABILIZATION:
        static_keyword = (
            "*Static, stabilize=%.9g, allsdtol=%.9g"
            % (
                STABILIZATION_DISSIPATED_ENERGY_FRACTION,
                STABILIZATION_ALLSDTOL,
            )
        ).encode("ascii")
    else:
        static_keyword = b"*Static"

    static_data = (
        "%.10g, %.10g, %.10g, %.10g"
        % (initial_inc, STEP_TIME, min_inc, max_inc)
    ).encode("ascii")

    output = []
    for index, line in enumerate(lines):
        if index == step_index:
            output.append(step_header + newline)
            output.append(static_keyword + newline)
            output.append(static_data + newline)
            output.append(b"*Print, solve=YES" + newline)
        else:
            output.append(line)

    return output


def replace_loading_boundary(lines, target_u3, newline):
    pattern = re.compile(
        br"^\s*RP_LOAD_GS\s*,\s*3\s*,\s*3(?:\s*,.*)?$",
        re.I
    )
    output = []
    replacements = 0
    for line in lines:
        if pattern.match(line.strip()):
            output.append(
                ("RP_LOAD_GS, 3, 3, %.9f" % target_u3).encode("ascii") + newline
            )
            replacements += 1
        else:
            output.append(line)
    if replacements != 1:
        raise RuntimeError(
            "Expected one RP_LOAD_GS U3 prescribed displacement; found %d."
            % replacements
        )
    return output


def process_output_blocks(lines, newline, include_restart):
    """
    Replace the Explicit-oriented output suite with documented Standard
    preselected output plus explicit RP load-displacement histories.

    PRESELECT lets Abaqus omit variables that are unavailable for a particular
    element/section type, avoiding the known Shell General Section warnings.
    """
    first_output = find_first_keyword(lines, b"*OUTPUT")
    end_step = find_first_keyword(lines, b"*END STEP")
    if first_output is None or end_step is None or first_output >= end_step:
        raise RuntimeError("Expected output region before *End Step was not found.")

    # The accepted source has exactly three *OUTPUT requests at the end of the
    # single step. Refuse an unfamiliar layout rather than silently discarding
    # loads or controls that may have been inserted between output requests.
    source_output_count = count_keyword(lines[first_output:end_step], b"*OUTPUT")
    if source_output_count != 3:
        raise RuntimeError(
            "Expected exactly three source *Output requests; found %d."
            % source_output_count
        )

    replacement = [
        b"** Standard preselected field output" + newline,
        (
            "*Output, field, frequency=%d, variable=PRESELECT"
            % FIELD_OUTPUT_FREQUENCY
        ).encode("ascii") + newline,
        b"** Standard preselected whole-model history output" + newline,
        (
            "*Output, history, frequency=%d, variable=PRESELECT"
            % HISTORY_OUTPUT_FREQUENCY
        ).encode("ascii") + newline,
        b"** Explicit RP histories retained for load-displacement curves" + newline,
        (
            "*Output, history, frequency=%d"
            % HISTORY_OUTPUT_FREQUENCY
        ).encode("ascii") + newline,
        b"*Node Output, nset=RP_LOAD_GS" + newline,
        b"U3, RF3" + newline,
        b"*Node Output, nset=RP_FIX_GS" + newline,
        b"U3, RF3" + newline,
    ]

    if include_restart and FULL_RESTART_FREQUENCY > 0:
        restart = "*Restart, write, frequency=%d" % FULL_RESTART_FREQUENCY
        if FULL_RESTART_OVERLAY:
            restart += ", overlay"
        replacement.append(restart.encode("ascii") + newline)

    return lines[:first_output] + replacement + lines[end_step:]

def remove_misleading_explicit_comments(lines):
    output = []
    for line in lines:
        upper = line.upper()
        if b"REBUILT CONTACT PAIRS:" in upper:
            continue
        if b"TIE EFFECTIVENESS VERIFICATION OUTPUT" in upper:
            continue
        if b"TIEDSTATUS:" in upper:
            continue
        if b"CLEAN EXPLICIT STEP" in upper:
            output.append(b"** Standard Static General step" + (
                b"\r\n" if line.endswith(b"\r\n") else b"\n"
            ))
            continue
        output.append(line)
    return output


def generate_standard_input(
    source_path,
    output_path,
    target_u3,
    initial_inc,
    min_inc,
    max_inc,
    include_restart
):
    with open(source_path, "rb") as handle:
        source_data = handle.read()

    source_validation = validate_source_model(source_data)
    source_lines = source_validation["lines"]
    newline = b"\r\n" if b"\r\n" in source_data else b"\n"

    contact_blocks, source_contact_ranges = collect_blocks(
        source_lines, b"*CONTACT PAIR"
    )
    if len(contact_blocks) != 16:
        raise RuntimeError("Exactly 16 *Contact Pair blocks are required.")
    contact_signatures_before = [contact_block_signature(block) for block in contact_blocks]

    # Remove only the blocks that are invalid or Explicit-specific in Standard.
    lines = remove_blocks(
        source_lines,
        [
            b"*CONTACT PAIR",
            b"*DYNAMIC",
            b"*FIXED MASS SCALING",
            b"*BULK VISCOSITY",
        ],
    )

    lines = insert_contact_pairs_as_model_data(lines, contact_blocks, newline)
    lines = replace_amplitude(lines, newline)
    lines = replace_step_and_procedure(
        lines, initial_inc, min_inc, max_inc, newline
    )
    lines = replace_loading_boundary(lines, target_u3, newline)
    lines = process_output_blocks(lines, newline, include_restart)
    lines = remove_misleading_explicit_comments(lines)

    generated_data = b"".join(lines)
    write_new(output_path, generated_data)

    # Mandatory post-generation validation.
    with open(output_path, "rb") as handle:
        check_data = handle.read()
    check_lines = check_data.splitlines(True)

    generated_validation = validate_generated_model(
        source_validation,
        contact_signatures_before,
        check_data,
        check_lines,
        target_u3,
        initial_inc,
        min_inc,
        max_inc,
        include_restart,
    )

    generated_validation["source_contact_ranges"] = source_contact_ranges
    return generated_validation


def validate_generated_model(
    source_validation,
    contact_signatures_before,
    data,
    lines,
    target_u3,
    initial_inc,
    min_inc,
    max_inc,
    include_restart,
):
    upper = data.upper()

    forbidden = [
        b"*DYNAMIC, EXPLICIT",
        b"*FIXED MASS SCALING",
        b"*BULK VISCOSITY",
        b"TIEDSTATUS",
        b"TIEADJUST",
    ]
    for token in forbidden:
        if token in upper:
            raise RuntimeError(
                "Forbidden Explicit token remains: %s" % token.decode("ascii")
            )

    if count_keyword(lines, b"*STATIC") != 1:
        raise RuntimeError("Generated input must contain exactly one *Static.")
    if count_keyword(lines, b"*STEP") != 1:
        raise RuntimeError("Generated input must contain exactly one *Step.")

    contact_blocks_after, contact_ranges_after = collect_blocks(
        lines, b"*CONTACT PAIR"
    )
    signatures_after = [
        contact_block_signature(block) for block in contact_blocks_after
    ]
    if signatures_after != contact_signatures_before:
        raise RuntimeError(
            "Contact Pair surfaces, interaction names, or order changed."
        )

    contact_adjust_values = []
    for block in contact_blocks_after:
        value = parse_contact_adjust_value(block[0])
        if value is None:
            raise RuntimeError(
                "Generated Contact Pair is missing the numerical ADJUST value."
            )
        contact_adjust_values.append(value)

    expected_adjust_value = float(STANDARD_CONTACT_ADJUST_VALUE)
    for value in contact_adjust_values:
        if abs(value - expected_adjust_value) > 1.0e-15:
            raise RuntimeError(
                "Unexpected Contact Pair ADJUST value: expected %.16g, found %.16g."
                % (expected_adjust_value, value)
            )
    if len(contact_adjust_values) != 16:
        raise RuntimeError(
            "Unexpected numerical Contact Pair ADJUST count: expected 16, found %d."
            % len(contact_adjust_values)
        )

    step_index = find_first_keyword(lines, b"*STEP")
    before_step = _py_builtins.sum(
        1 for start, end in contact_ranges_after if (start - 1) < step_index
    )
    after_step = len(contact_ranges_after) - before_step
    if before_step != 16 or after_step != 0:
        raise RuntimeError(
            "Contact Pair placement failed: before Step=%d, after Step=%d."
            % (before_step, after_step)
        )

    interaction_index = find_first_keyword(lines, b"*SURFACE INTERACTION")
    first_contact_index = contact_ranges_after[0][0] - 1
    imperfection_index = find_first_keyword(lines, b"*IMPERFECTION")
    if not (
        interaction_index < first_contact_index < imperfection_index < step_index
    ):
        raise RuntimeError(
            "Model-data ordering must be Surface Interaction -> Contact Pair "
            "-> Imperfection -> Step."
        )

    # Model physics/counts other than procedure remain fixed.
    generated_scale = parse_model_scale(lines)
    if generated_scale["instantiated_nodes"] != EXPECTED_USER_NODES:
        raise RuntimeError("Generated user-node count changed.")
    if generated_scale["instantiated_elements"].get("C3D8R", 0) != EXPECTED_C3D8R_ELEMENTS:
        raise RuntimeError("Generated C3D8R count changed.")
    if generated_scale["instantiated_elements"].get("S4R", 0) != EXPECTED_S4R_ELEMENTS:
        raise RuntimeError("Generated S4R count changed.")

    for label in ("PART", "INSTANCE", "MATERIAL", "SURFACE", "TIE", "EMBEDDED ELEMENT", "COUPLING"):
        expected = EXPECTED_MODEL_COUNTS[label]
        actual = count_keyword(lines, ("*" + label).encode("ascii"))
        if actual != expected:
            raise RuntimeError(
                "Generated *%s count changed: expected %d, found %d."
                % (label, expected, actual)
            )

    generated_imperfection = parse_imperfection(lines)
    if generated_imperfection != source_validation["imperfection"]:
        raise RuntimeError("Imperfection definition changed.")

    generated_friction = parse_friction_value(lines)
    if abs(generated_friction - source_validation["friction"]) > 1.0e-12:
        raise RuntimeError("Friction coefficient changed.")

    generated_cdp_viscosity = parse_cdp_viscosity(lines)
    if abs(generated_cdp_viscosity - source_validation["cdp_viscosity"]) > 1.0e-12:
        raise RuntimeError("CDP viscosity changed.")

    load_pattern = re.compile(
        br"^\s*RP_LOAD_GS\s*,\s*3\s*,\s*3\s*,\s*([-+0-9.Ee]+)\s*$",
        re.I | re.M
    )
    load_matches = load_pattern.findall(data)
    if len(load_matches) != 1:
        raise RuntimeError("Generated input must contain one U3 loading value.")
    generated_u3 = float(load_matches[0])
    if abs(generated_u3 - target_u3) > 1.0e-9:
        raise RuntimeError("Generated U3 target is incorrect.")

    static_index = find_first_keyword(lines, b"*STATIC")
    static_values = []
    cursor = static_index + 1
    while cursor < len(lines) and not is_any_keyword(lines[cursor]):
        stripped = lines[cursor].strip()
        if stripped and not stripped.startswith(b"**"):
            static_values = [
                float(item.strip())
                for item in stripped.split(b",")
                if item.strip()
            ]
            break
        cursor += 1
    expected_static = [initial_inc, STEP_TIME, min_inc, max_inc]
    if len(static_values) < 4:
        raise RuntimeError("Generated *Static data line is incomplete.")
    for actual, expected in _py_builtins.zip(static_values[:4], expected_static):
        tolerance = _py_builtins.max(1.0e-14, abs(expected) * 1.0e-10)
        if abs(actual - expected) > tolerance:
            raise RuntimeError("Generated *Static increment data changed.")

    step_line = lines[step_index].upper()
    if b"NLGEOM=YES" not in step_line:
        raise RuntimeError("NLGEOM=YES is missing.")
    if USE_UNSYMMETRIC_MATRIX and b"UNSYMM=YES" not in step_line:
        raise RuntimeError("UNSYMM=YES is missing.")
    if (not USE_UNSYMMETRIC_MATRIX) and b"UNSYMM=YES" in step_line:
        raise RuntimeError("Unexpected UNSYMM=YES.")

    # Mandatory Standard output validation.
    required_output_tokens = [
        b"*OUTPUT, FIELD, FREQUENCY=%d, VARIABLE=PRESELECT"
        % FIELD_OUTPUT_FREQUENCY,
        b"*OUTPUT, HISTORY, FREQUENCY=%d, VARIABLE=PRESELECT"
        % HISTORY_OUTPUT_FREQUENCY,
        b"*OUTPUT, HISTORY, FREQUENCY=%d" % HISTORY_OUTPUT_FREQUENCY,
        b"*NODE OUTPUT, NSET=RP_LOAD_GS",
        b"*NODE OUTPUT, NSET=RP_FIX_GS",
        b"U3, RF3",
    ]
    for token in required_output_tokens:
        if token not in upper:
            raise RuntimeError(
                "Required Standard output token missing: %s"
                % token.decode("ascii")
            )
    if count_keyword(lines, b"*OUTPUT") != 3:
        raise RuntimeError("Generated input must contain exactly three *Output requests.")

    restart_count = count_keyword(lines, b"*RESTART")
    expected_restart = 1 if (include_restart and FULL_RESTART_FREQUENCY > 0) else 0
    if restart_count != expected_restart:
        raise RuntimeError(
            "Unexpected restart keyword count: expected %d, found %d."
            % (expected_restart, restart_count)
        )
    if expected_restart:
        restart_index = find_first_keyword(lines, b"*RESTART")
        restart_upper = lines[restart_index].upper()
        if b"WRITE" not in restart_upper or b"FREQUENCY=" not in restart_upper:
            raise RuntimeError("Generated restart request is incomplete.")
        if FULL_RESTART_OVERLAY and b"OVERLAY" not in restart_upper:
            raise RuntimeError("OVERLAY is missing from full-run restart request.")

    return {
        "contact_ranges_after": contact_ranges_after,
        "contact_signatures": signatures_after,
        "contact_adjust_values": contact_adjust_values,
        "contact_before_step": before_step,
        "contact_after_step": after_step,
        "imperfection": generated_imperfection,
        "friction": generated_friction,
        "cdp_viscosity": generated_cdp_viscosity,
        "u3": generated_u3,
        "static_values": static_values[:4],
        "source_report": source_validation["report"],
    }


# -----------------------------------------------------------------------------
# Windows resource inspection
# -----------------------------------------------------------------------------

class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


class PERFORMANCE_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("cb", ctypes.c_ulong),
        ("CommitTotal", ctypes.c_size_t),
        ("CommitLimit", ctypes.c_size_t),
        ("CommitPeak", ctypes.c_size_t),
        ("PhysicalTotal", ctypes.c_size_t),
        ("PhysicalAvailable", ctypes.c_size_t),
        ("SystemCache", ctypes.c_size_t),
        ("KernelTotal", ctypes.c_size_t),
        ("KernelPaged", ctypes.c_size_t),
        ("KernelNonpaged", ctypes.c_size_t),
        ("PageSize", ctypes.c_size_t),
        ("HandleCount", ctypes.c_ulong),
        ("ProcessCount", ctypes.c_ulong),
        ("ThreadCount", ctypes.c_ulong),
    ]


def to_gib(number):
    return float(number) / (1024.0 ** 3)


def get_resources(path):
    result = {
        "free_disk_gib": None,
        "total_disk_gib": None,
        "available_phys_gib": None,
        "total_phys_gib": None,
        "commit_total_gib": None,
        "commit_limit_gib": None,
        "commit_headroom_gib": None,
    }

    try:
        drive_root = os.path.splitdrive(ascii_path(path))[0] + "\\"
        free_available = ctypes.c_ulonglong()
        total_bytes = ctypes.c_ulonglong()
        total_free = ctypes.c_ulonglong()
        success = ctypes.windll.kernel32.GetDiskFreeSpaceExW(
            ctypes.c_wchar_p(drive_root),
            ctypes.byref(free_available),
            ctypes.byref(total_bytes),
            ctypes.byref(total_free),
        )
        if success:
            result["free_disk_gib"] = to_gib(free_available.value)
            result["total_disk_gib"] = to_gib(total_bytes.value)
    except Exception:
        pass

    try:
        memory = MEMORYSTATUSEX()
        memory.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)):
            result["available_phys_gib"] = to_gib(memory.ullAvailPhys)
            result["total_phys_gib"] = to_gib(memory.ullTotalPhys)
    except Exception:
        pass

    try:
        performance = PERFORMANCE_INFORMATION()
        performance.cb = ctypes.sizeof(PERFORMANCE_INFORMATION)
        if ctypes.windll.psapi.GetPerformanceInfo(
            ctypes.byref(performance), performance.cb
        ):
            page_size = float(performance.PageSize)
            commit_total = performance.CommitTotal * page_size
            commit_limit = performance.CommitLimit * page_size
            result["commit_total_gib"] = to_gib(commit_total)
            result["commit_limit_gib"] = to_gib(commit_limit)
            result["commit_headroom_gib"] = to_gib(
                _py_builtins.max(0.0, commit_limit - commit_total)
            )
    except Exception:
        pass

    return result


def fmt_resource(value):
    if value is None:
        return "UNRESOLVED"
    return "%.2f GiB" % value


def apply_resource_gate(stage, resources):
    disk = resources["free_disk_gib"]
    commit = resources["commit_headroom_gib"]
    failures = []

    if stage == "DATACHECK":
        if disk is not None and disk < DATACHECK_MIN_FREE_DISK_GIB:
            failures.append(
                "free disk %.2f < %.2f GiB"
                % (disk, DATACHECK_MIN_FREE_DISK_GIB)
            )

    elif stage == "PROBE":
        if disk is not None and disk < PROBE_MIN_FREE_DISK_GIB:
            failures.append(
                "free disk %.2f < %.2f GiB"
                % (disk, PROBE_MIN_FREE_DISK_GIB)
            )
        if commit is not None and commit < PROBE_MIN_COMMIT_HEADROOM_GIB:
            failures.append(
                "commit headroom %.2f < %.2f GiB"
                % (commit, PROBE_MIN_COMMIT_HEADROOM_GIB)
            )
        if failures and ALLOW_PROBE_BELOW_RESOURCE_GATE:
            failures = []

    elif stage == "FULL":
        if disk is not None and disk < FULL_MIN_FREE_DISK_GIB:
            failures.append(
                "free disk %.2f < %.2f GiB"
                % (disk, FULL_MIN_FREE_DISK_GIB)
            )
        if commit is not None and commit < FULL_MIN_COMMIT_HEADROOM_GIB:
            failures.append(
                "commit headroom %.2f < %.2f GiB"
                % (commit, FULL_MIN_COMMIT_HEADROOM_GIB)
            )
        if failures and ALLOW_FULL_BELOW_RESOURCE_GATE:
            failures = []

    if failures:
        raise RuntimeError(
            "%s blocked by resource gate: %s"
            % (stage, "; ".join(failures))
        )


# -----------------------------------------------------------------------------
# Job execution and diagnostics
# -----------------------------------------------------------------------------

def prepare_job_directory(
    run_root,
    scratch_run_root,
    folder_name,
    source_inp,
    imperfection_fil,
    target_u3,
    initial_inc,
    min_inc,
    max_inc,
    include_restart,
):
    work_dir = os.path.join(run_root, folder_name)
    scratch_dir = os.path.join(scratch_run_root, folder_name)

    if os.path.exists(work_dir) or os.path.exists(scratch_dir):
        raise RuntimeError("Unique directory collision: %s" % folder_name)

    os.makedirs(work_dir)
    os.makedirs(scratch_dir)

    if len(work_dir) > 200 or len(scratch_dir) > 200:
        raise RuntimeError(
            "Generated path is too long for a conservative R2019x Windows run."
        )

    input_path = os.path.join(work_dir, folder_name + ".inp")
    build = generate_standard_input(
        source_inp,
        input_path,
        target_u3,
        initial_inc,
        min_inc,
        max_inc,
        include_restart,
    )

    expected_fil_name = build["imperfection"]["file_base"] + ".fil"
    fil_copy = os.path.join(work_dir, expected_fil_name)
    copy_new(imperfection_fil, fil_copy)

    return {
        "work_dir": work_dir,
        "scratch_dir": scratch_dir,
        "input_path": input_path,
        "fil_copy": fil_copy,
        "build": build,
    }


def run_job(job, job_name, datacheck):
    validate_abaqus_generated_root(job["work_dir"], "Abaqus work directory")
    validate_abaqus_generated_root(job["scratch_dir"], "Abaqus scratch directory")
    input_name = os.path.basename(job["input_path"])
    command_items = [
        'call "%s"' % ABAQUS_COMMAND,
        "job=%s" % job_name,
        'input="%s"' % input_name,
    ]
    if datacheck:
        command_items.append("datacheck")
    command_items.extend([
        "cpus=%d" % CPUS,
        "memory=%d%%" % MEMORY_PERCENT,
        "scratch=%s" % job["scratch_dir"],
        "interactive",
    ])
    command = " ".join(command_items)

    command_file = os.path.join(job["work_dir"], "RUN_COMMAND.cmd")
    command_text = (
        "@echo off\r\n"
        'cd /d "%s"\r\n'
        "%s\r\n"
        "exit /b %%ERRORLEVEL%%\r\n"
    ) % (job["work_dir"], command)
    write_new(command_file, command_text)

    console_file = os.path.join(job["work_dir"], "console_output.txt")
    append_diagnostic("Launching Abaqus job: %s" % job_name)
    append_diagnostic("Working directory: %s" % job["work_dir"])
    append_diagnostic("Command: %s" % command)

    creation_flags = 0
    startup_info = None
    if os.name == "nt" and HIDE_EXTERNAL_COMMAND_WINDOW:
        # CREATE_NO_WINDOW prevents the short-lived black cmd window from
        # flashing when the script is launched through Abaqus/CAE.
        creation_flags = 0x08000000
        try:
            startup_info = subprocess.STARTUPINFO()
            startup_info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startup_info.wShowWindow = 0
        except Exception:
            startup_info = None

    start = time.time()
    with open(console_file, "wb") as console:
        return_code = subprocess.call(
            ["cmd.exe", "/d", "/c", command_file],
            cwd=job["work_dir"],
            stdout=console,
            stderr=subprocess.STDOUT,
            creationflags=creation_flags,
            startupinfo=startup_info,
        )
    elapsed = time.time() - start
    append_diagnostic(
        "Abaqus job returned: %s; wall time %.1f s"
        % (return_code, elapsed)
    )

    classification = classify_job(
        job["work_dir"], job_name, console_file, datacheck, return_code
    )
    classification.update({
        "command": command,
        "command_file": command_file,
        "console_file": console_file,
        "return_code": return_code,
        "elapsed_seconds": elapsed,
    })
    return classification


def read_if_exists(path):
    if not os.path.isfile(path):
        return b""
    with open(path, "rb") as handle:
        return handle.read()


def summarize_warning_blocks(diagnostic_bytes):
    """
    Count Abaqus warning headers and selected warning categories by warning
    block, not by raw substring occurrence. This avoids inflated counts when a
    phrase such as INTERSECT appears several times in one warning.
    """
    upper_lines = diagnostic_bytes.upper().splitlines()
    blocks = []
    current = None

    for line in upper_lines:
        stripped = line.strip()
        if b"***WARNING" in stripped:
            if current is not None:
                blocks.append(b" ".join(current))
            current = [stripped]
        elif current is not None:
            if b"***ERROR" in stripped or b"***NOTE" in stripped:
                blocks.append(b" ".join(current))
                current = None
            elif stripped == b"":
                blocks.append(b" ".join(current))
                current = None
            else:
                current.append(stripped)

    if current is not None:
        blocks.append(b" ".join(current))

    categories = {}
    aggregate_values = {}

    def increment(label):
        categories[label] = categories.get(label, 0) + 1

    def capture_first_integer(label, block):
        match = re.search(br"(\d+)\s+NODES?", block)
        if match:
            aggregate_values[label] = (
                aggregate_values.get(label, 0) + int(match.group(1))
            )

    for block in blocks:
        if (
            b"SLAVE SURFACES" in block
            and b"INTERSECT EACH OTHER" in block
        ):
            increment("intersecting contact-pair warnings")
        elif (
            b"HAS FACETS WITH NORMAL VECTORS DIFFERING BY MORE THAN 30 DEGREES"
            in block
        ):
            increment("surface-normal >30-degree warnings")
        elif (
            b"DEGREE OF FREEDOM" in block
            and b"IS NOT ACTIVE ON NODE" in block
        ):
            increment("inactive-DOF boundary warnings")
        elif b"WILL NOT BE TIED TO THE MASTER SURFACE" in block:
            increment("individual nodes not tied")
        elif (
            b"OVERCONSTRAINT CHECKS:" in block
            and b"IS USED MORE THAN ONCE AS A SLAVE NODE IN THE *TIE KEYWORD"
            in block
        ):
            increment("individual repeated-Tie slave-node warnings")
        elif (
            b"NODES ARE USED MORE THAN ONCE AS A SLAVE NODE IN *TIE KEYWORD"
            in block
            or b"NODES ARE USED MORE THAN ONCE AS A SECONDARY NODE" in block
        ):
            increment("repeated Tie slave-node aggregate warnings")
            capture_first_integer("repeated Tie slave nodes", block)
        elif b"PLEASE MAKE SURE THAT THE MESH DENSITY OF THE SLAVE SURFACE" in block:
            increment("Tie slave-mesh-density warnings")
        elif (
            b"ADJUSTMENT WAS SPECIFIED BUT NO NODE WAS ADJUSTED MORE THAN"
            in block
        ):
            increment("contact adjustment with negligible movement")
        elif b"NODES HAVE BEEN ADJUSTED" in block:
            increment("aggregate adjusted-node warnings")
            capture_first_integer("adjusted nodes", block)
        elif (
            b"NODES ARE EITHER MISSING INTERSECTION" in block
            or b"NODES ARE EITHER MISSING INTERSECTION WITH THEIR RESPECTIVE"
            in block
        ):
            increment("aggregate missing-master-intersection warnings")
            capture_first_integer("missing-master-intersection nodes", block)
        elif b"NODES MAY HAVE INCORRECT NORMAL DEFINITIONS" in block:
            increment("aggregate incorrect-normal warnings")
            capture_first_integer("nodes with possibly incorrect normals", block)
        else:
            increment("other warning blocks")

    return {
        "header_count": len(blocks),
        "categories": categories,
        "aggregate_values": aggregate_values,
    }


def classify_job(work_dir, job_name, console_file, datacheck, return_code):
    combined = read_if_exists(console_file)
    files = [console_file] if os.path.isfile(console_file) else []
    diagnostic_by_extension = {}

    for extension in [".dat", ".msg", ".sta", ".log", ".prt"]:
        path = os.path.join(work_dir, job_name + extension)
        if os.path.isfile(path):
            files.append(path)
            content = read_if_exists(path)
            diagnostic_by_extension[extension] = content
            combined += b"\n" + content

    upper = combined.upper()

    fatal_phrases = [
        b"THE PROGRAM HAS DISCOVERED",
        b"EXECUTION IS TERMINATED",
        b"ANALYSIS INPUT FILE PROCESSOR EXITED WITH AN ERROR",
        b"ABAQUS/ANALYSIS EXITED WITH ERRORS",
        b"TOO MANY ATTEMPTS MADE FOR THIS INCREMENT",
        b"TIME INCREMENT REQUIRED IS LESS THAN THE MINIMUM SPECIFIED",
        b"ABAQUS ERROR: COMMAND LINE OPTION",
        b"MAY NOT BE USED WITH",
        b"ABAQUS/DATACHECK EXITED WITH ERROR",
        b"ABAQUS/DATACHECK EXITED WITH ERROR(S)",
        b"NODE SET YES HAS NOT BEEN DEFINED",
        b"ABAQUS JOB " + job_name.upper().encode("ascii") + b" ABORTED",
    ]
    fatal_found = [
        phrase.decode("ascii", "replace")
        for phrase in fatal_phrases
        if phrase in upper
    ]

    success_marker = (
        b"THE ANALYSIS HAS COMPLETED SUCCESSFULLY" in upper
        or (
            b"ABAQUS JOB "
            + job_name.upper().encode("ascii")
            + b" COMPLETED"
            in upper
        )
        or (datacheck and b"COMPLETED" in upper)
    )

    # Prefer the .dat file as the single warning source to avoid counting the
    # same diagnostic again in .msg/.log files.
    warning_source = diagnostic_by_extension.get(
        ".dat",
        diagnostic_by_extension.get(".msg", combined)
    )
    warning_summary = summarize_warning_blocks(warning_source)
    warning_hits = warning_summary["categories"]
    warning_aggregate_values = warning_summary["aggregate_values"]

    error_count = upper.count(b"ERROR")
    fatal_count = upper.count(b"FATAL")
    warning_count = warning_summary["header_count"]

    if return_code != 0:
        status = "FAIL"
        marker = "NONZERO PROCESS RETURN CODE: %s" % return_code
        if marker not in fatal_found:
            fatal_found.append(marker)
    elif fatal_found:
        status = "FAIL"
    elif success_marker:
        if warning_count > 0 or warning_hits:
            status = "PASS_WITH_WARNINGS"
        else:
            status = "PASS"
    else:
        status = "UNRESOLVED"

    return {
        "status": status,
        "fatal_found": fatal_found,
        "warning_hits": warning_hits,
        "warning_aggregate_values": warning_aggregate_values,
        "error_word_count": error_count,
        "fatal_word_count": fatal_count,
        "warning_word_count": warning_count,
        "files": files,
    }


def write_build_audit(path, title, job):
    build = job["build"]
    lines = [
        title,
        "=" * 78,
        "Input: %s" % job["input_path"],
        "Input SHA-256: %s" % sha256_file(job["input_path"]),
        "Imperfection FIL copy: %s" % job["fil_copy"],
        "Imperfection FIL SHA-256: %s" % sha256_file(job["fil_copy"]),
        "",
        "Static General:",
        "  U3 target = %.9f mm" % build["u3"],
        "  Initial increment = %.10g" % build["static_values"][0],
        "  Step time = %.10g" % build["static_values"][1],
        "  Minimum increment = %.10g" % build["static_values"][2],
        "  Maximum increment = %.10g" % build["static_values"][3],
        "  NLGEOM = YES",
        "  UNSYMM = %s" % ("YES" if USE_UNSYMMETRIC_MATRIX else "solver default"),
        "  Automatic stabilization = %s"
        % ("YES" if USE_AUTOMATIC_STABILIZATION else "NO"),
        "",
        "Contact and model:",
        "  Contact Pairs before Step = %d" % build["contact_before_step"],
        "  Contact Pairs after Step = %d" % build["contact_after_step"],
        "  Contact Pair ADJUST value = %.16g"
        % float(STANDARD_CONTACT_ADJUST_VALUE),
        "  Contact Pairs with numerical ADJUST = %d"
        % len(build["contact_adjust_values"]),
        "  Friction coefficient = %.6f" % build["friction"],
        "  Field output = PRESELECT, frequency %d" % FIELD_OUTPUT_FREQUENCY,
        "  History output = PRESELECT + RP U3/RF3, frequency %d"
        % HISTORY_OUTPUT_FREQUENCY,
        "  CDP viscosity = %.9g" % build["cdp_viscosity"],
        "",
        "Imperfection:",
        "  FILE = %s" % build["imperfection"]["file_base"],
        "  STEP = %d" % build["imperfection"]["step"],
        "  Mode = %d" % build["imperfection"]["mode"],
        "  Scale = %.6f" % build["imperfection"]["scale"],
        "",
        "Source model validation:",
    ]
    lines.extend("  " + item for item in build["source_report"])
    lines.extend([
        "",
        "No source file was deleted, moved, renamed, overwritten, or modified.",
    ])
    write_new(path, "\r\n".join(lines) + "\r\n")


def write_execution_report(path, stage, result, resources):
    lines = [
        stage + " execution report",
        "=" * 78,
        "Status = %s" % result["status"],
        "Return code = %s" % result["return_code"],
        "Wall time = %.1f s" % result["elapsed_seconds"],
        "Command = %s" % result["command"],
        "Free disk before stage = %s" % fmt_resource(resources["free_disk_gib"]),
        "Available physical memory = %s"
        % fmt_resource(resources["available_phys_gib"]),
        "Commit headroom = %s"
        % fmt_resource(resources["commit_headroom_gib"]),
        "ERROR word count = %d" % result["error_word_count"],
        "FATAL word count = %d" % result["fatal_word_count"],
        "Abaqus warning-header count = %d" % result["warning_word_count"],
        "",
        "Fatal markers:",
    ]
    if result["fatal_found"]:
        lines.extend("  " + item for item in result["fatal_found"])
    else:
        lines.append("  none detected")

    lines.append("")
    lines.append("Known warning-pattern hits:")
    if result["warning_hits"]:
        for key in sorted(result["warning_hits"]):
            lines.append("  %s = %d" % (key, result["warning_hits"][key]))
    else:
        lines.append("  none detected")

    lines.append("")
    lines.append("Aggregate node counts parsed from Abaqus warnings:")
    if result["warning_aggregate_values"]:
        for key in sorted(result["warning_aggregate_values"]):
            lines.append(
                "  %s = %d"
                % (key, result["warning_aggregate_values"][key])
            )
    else:
        lines.append("  none detected")

    lines.append("")
    lines.append("Generated/read files:")
    lines.extend("  " + item for item in result["files"])

    write_new(path, "\r\n".join(lines) + "\r\n")


# -----------------------------------------------------------------------------
# Main workflow
# -----------------------------------------------------------------------------

def main():
    append_diagnostic("=" * 72)
    append_diagnostic("Script started")
    append_diagnostic("Python executable: %s" % sys.executable)
    append_diagnostic("Python version: %s" % sys.version.replace("\n", " "))
    append_diagnostic("RUN_MODE: %s" % RUN_MODE)
    append_diagnostic("RESULT_ROOT: %s" % RESULT_ROOT)
    append_diagnostic("SCRATCH_ROOT: %s" % SCRATCH_ROOT)

    valid_modes = [
        "PREPARE_ONLY",
        "DATACHECK_ONLY",
        "DATACHECK_THEN_PROBE",
        "DATACHECK_PROBE_THEN_FULL",
    ]
    if RUN_MODE not in valid_modes:
        raise RuntimeError("Invalid RUN_MODE: %s" % RUN_MODE)

    source_inp = ensure_existing_file(
        SOURCE_EXPLICIT_INP, "accepted Explicit v3 INP"
    )
    imperfection_fil = ensure_existing_file(
        IMPERFECTION_FIL, "imperfection FIL"
    )
    abaqus_command = ensure_existing_file(
        ABAQUS_COMMAND, "Abaqus R2019x launcher"
    )

    source_hash_before = sha256_file(source_inp)
    imperfection_hash_before = sha256_file(imperfection_fil)
    if source_hash_before != EXPECTED_SOURCE_INP_SHA256:
        raise RuntimeError(
            "Source INP hash mismatch; refusing to generate or submit a job."
        )
    if imperfection_hash_before != EXPECTED_IMPERFECTION_FIL_SHA256:
        raise RuntimeError(
            "Imperfection FIL hash mismatch; refusing to generate or submit a job."
        )

    run_root = create_unique_directory(RESULT_ROOT, "STD_V3")
    scratch_run_root = create_unique_directory(
        SCRATCH_ROOT, "STD_V3_SCRATCH"
    )
    reports_dir = os.path.join(run_root, "90_REPORTS")
    os.makedirs(reports_dir)

    resources_start = get_resources(run_root)

    datacheck_job = None
    probe_job = None
    full_job = None

    # Generate only the stages requested in this run. PREPARE_ONLY intentionally
    # generates all three candidates for offline inspection.
    if RUN_MODE in (
        "PREPARE_ONLY",
        "DATACHECK_ONLY",
        "DATACHECK_THEN_PROBE",
        "DATACHECK_PROBE_THEN_FULL",
    ):
        datacheck_job = prepare_job_directory(
            run_root,
            scratch_run_root,
            "01_DATACHECK",
            source_inp,
            imperfection_fil,
            FULL_U3_MM,
            FULL_INITIAL_INCREMENT,
            FULL_MINIMUM_INCREMENT,
            FULL_MAXIMUM_INCREMENT,
            False,
        )
        write_build_audit(
            os.path.join(reports_dir, "01_DATACHECK_INPUT_AUDIT.txt"),
            "Data Check input audit",
            datacheck_job,
        )

    if RUN_MODE in (
        "PREPARE_ONLY",
        "DATACHECK_THEN_PROBE",
        "DATACHECK_PROBE_THEN_FULL",
    ):
        probe_job = prepare_job_directory(
            run_root,
            scratch_run_root,
            "02_PROBE_U3_0p15mm",
            source_inp,
            imperfection_fil,
            PROBE_U3_MM,
            PROBE_INITIAL_INCREMENT,
            PROBE_MINIMUM_INCREMENT,
            PROBE_MAXIMUM_INCREMENT,
            False,
        )
        write_build_audit(
            os.path.join(reports_dir, "02_PROBE_INPUT_AUDIT.txt"),
            "Probe input audit",
            probe_job,
        )

    if RUN_MODE in ("PREPARE_ONLY", "DATACHECK_PROBE_THEN_FULL"):
        full_job = prepare_job_directory(
            run_root,
            scratch_run_root,
            "03_FULL_U3_15mm",
            source_inp,
            imperfection_fil,
            FULL_U3_MM,
            FULL_INITIAL_INCREMENT,
            FULL_MINIMUM_INCREMENT,
            FULL_MAXIMUM_INCREMENT,
            True,
        )
        write_build_audit(
            os.path.join(reports_dir, "03_FULL_INPUT_AUDIT.txt"),
            "Full input audit",
            full_job,
        )

    stage_status = []
    datacheck_result = None
    probe_result = None

    if RUN_MODE == "PREPARE_ONLY":
        stage_status.append(("PREPARE", "PASS"))

    else:
        dc_resources = get_resources(datacheck_job["work_dir"])
        apply_resource_gate("DATACHECK", dc_resources)
        dc_name = "STD_DC_" + now_stamp()
        datacheck_result = run_job(datacheck_job, dc_name, True)
        stage_status.append(("DATACHECK", datacheck_result["status"]))
        write_execution_report(
            os.path.join(reports_dir, "04_DATACHECK_EXECUTION.txt"),
            "Data Check",
            datacheck_result,
            dc_resources,
        )

    datacheck_completed = (
        datacheck_result is not None
        and datacheck_result["status"] in ("PASS", "PASS_WITH_WARNINGS")
    )
    datacheck_clean = (
        datacheck_result is not None
        and datacheck_result["status"] == "PASS"
    )

    if RUN_MODE in ("DATACHECK_THEN_PROBE", "DATACHECK_PROBE_THEN_FULL"):
        if not datacheck_completed:
            stage_status.append(("PROBE", "NOT_RUN_DATACHECK_NOT_PASS"))
        elif (
            not datacheck_clean
            and not ALLOW_PROBE_WITH_KNOWN_MODEL_WARNINGS
        ):
            stage_status.append(("PROBE", "NOT_RUN_REVIEW_DATACHECK_WARNINGS"))
        else:
            probe_resources = get_resources(probe_job["work_dir"])
            apply_resource_gate("PROBE", probe_resources)
            probe_name = "STD_PRB_" + now_stamp()
            probe_result = run_job(probe_job, probe_name, False)
            stage_status.append(("PROBE", probe_result["status"]))
            write_execution_report(
                os.path.join(reports_dir, "05_PROBE_EXECUTION.txt"),
                "Probe U3=0.15 mm",
                probe_result,
                probe_resources,
            )

    if RUN_MODE == "DATACHECK_PROBE_THEN_FULL":
        probe_completed = (
            probe_result is not None
            and probe_result["status"] in ("PASS", "PASS_WITH_WARNINGS")
        )
        probe_clean = (
            probe_result is not None and probe_result["status"] == "PASS"
        )
        if not probe_completed:
            stage_status.append(("FULL", "NOT_RUN_PROBE_NOT_PASS"))
        elif not probe_clean and not ALLOW_FULL_AFTER_PROBE_WARNINGS:
            stage_status.append(("FULL", "NOT_RUN_REVIEW_PROBE_WARNINGS"))
        else:
            full_resources = get_resources(full_job["work_dir"])
            apply_resource_gate("FULL", full_resources)
            full_name = "STD_FULL_" + now_stamp()
            full_result = run_job(full_job, full_name, False)
            stage_status.append(("FULL", full_result["status"]))
            write_execution_report(
                os.path.join(reports_dir, "06_FULL_EXECUTION.txt"),
                "Full U3=15 mm",
                full_result,
                full_resources,
            )

    source_hash_after = sha256_file(source_inp)
    imperfection_hash_after = sha256_file(imperfection_fil)
    resources_end = get_resources(run_root)

    summary = [
        "UCFT v3 Abaqus/Standard workflow summary",
        "=" * 78,
        "RUN_MODE = %s" % RUN_MODE,
        "Created run directory = %s" % run_root,
        "Created scratch directory = %s" % scratch_run_root,
        "Abaqus command = %s" % abaqus_command,
        "CPUs = %d" % CPUS,
        "Memory = %d%%" % MEMORY_PERCENT,
        "UNSYMM = %s" % ("YES" if USE_UNSYMMETRIC_MATRIX else "solver default"),
        "Automatic stabilization = %s"
        % ("YES" if USE_AUTOMATIC_STABILIZATION else "NO"),
        "Contact initialization = ADJUST=%.16g"
        % float(STANDARD_CONTACT_ADJUST_VALUE),
        "Exact source/FIL hash lock = PASS",
        "",
        "Resources at start:",
        "  free disk = %s" % fmt_resource(resources_start["free_disk_gib"]),
        "  total physical memory = %s"
        % fmt_resource(resources_start["total_phys_gib"]),
        "  available physical memory = %s"
        % fmt_resource(resources_start["available_phys_gib"]),
        "  commit limit = %s"
        % fmt_resource(resources_start["commit_limit_gib"]),
        "  commit headroom = %s"
        % fmt_resource(resources_start["commit_headroom_gib"]),
        "",
        "Stage status:",
    ]
    summary.extend("  %s = %s" % item for item in stage_status)
    summary.extend([
        "",
        "Integrity:",
        "  source INP unchanged = %s"
        % ("PASS" if source_hash_before == source_hash_after else "FAIL"),
        "  imperfection FIL unchanged = %s"
        % (
            "PASS"
            if imperfection_hash_before == imperfection_hash_after
            else "FAIL"
        ),
        "  source SHA-256 before = %s" % source_hash_before,
        "  source SHA-256 after  = %s" % source_hash_after,
        "  FIL SHA-256 before = %s" % imperfection_hash_before,
        "  FIL SHA-256 after  = %s" % imperfection_hash_after,
        "",
        "Resources at end:",
        "  free disk = %s" % fmt_resource(resources_end["free_disk_gib"]),
        "  commit headroom = %s"
        % fmt_resource(resources_end["commit_headroom_gib"]),
        "",
        "No existing source/result file was deleted, moved, renamed, "
        "overwritten, or modified.",
        "Scratch directories were not deleted.",
    ])

    summary_path = os.path.join(reports_dir, "RUN_SUMMARY.txt")
    write_new(summary_path, "\r\n".join(summary) + "\r\n")

    print("")
    print("=" * 78)
    print("UCFT ABAQUS/STANDARD SCRIPT FINISHED")
    print("RUN_MODE = %s" % RUN_MODE)
    for stage, status in stage_status:
        print("%s = %s" % (stage, status))
    print("RESULT DIRECTORY:")
    print(run_root)
    print("SCRATCH DIRECTORY:")
    print(scratch_run_root)
    print("SUMMARY:")
    print(summary_path)
    print("=" * 78)

    if source_hash_before != source_hash_after:
        return 20
    if imperfection_hash_before != imperfection_hash_after:
        return 21
    if _py_builtins.any(status == "FAIL" for stage, status in stage_status):
        return 2
    if _py_builtins.any(status == "UNRESOLVED" for stage, status in stage_status):
        return 3
    if _py_builtins.any(status.startswith("NOT_RUN") for stage, status in stage_status):
        return 4
    return 0


def run_entry_point():
    """
    Run without sys.exit and without re-raising into Abaqus/CAE.

    This prevents File -> Run Script from terminating the CAE kernel and
    guarantees that failures are preserved in the diagnostic log.
    """
    return_code = 0
    try:
        return_code = main()
        append_diagnostic("Script main() returned code %s" % return_code)
        print("")
        print("SCRIPT RETURN CODE: %s" % return_code)
        print("DIAGNOSTIC LOG:")
        print(diagnostic_log_path())
    except BaseException as error:
        return_code = 10
        print("")
        print("SCRIPT STOPPED: %s" % error)
        print("FULL TRACEBACK WAS WRITTEN TO:")
        print(diagnostic_log_path())
        print(
            "No existing source file was intentionally deleted, moved, renamed, "
            "overwritten, or modified."
        )
        write_diagnostic_traceback(
            "Unhandled exception: %s: %s"
            % (error.__class__.__name__, error)
        )
    finally:
        append_diagnostic("Script finished with code %s" % return_code)
        pause_if_interactive()
    return return_code


if __name__ == "__main__":
    SCRIPT_RETURN_CODE = run_entry_point()

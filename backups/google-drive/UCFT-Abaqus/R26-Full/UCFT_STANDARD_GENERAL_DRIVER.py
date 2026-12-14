# -*- coding: utf-8 -*-
r"""
UCFT Abaqus/Standard Static General driver
Compatible with Abaqus R2019x Python 2.7 and Python 3.

Run from Abaqus Command:
    C:\SIMULIA\Commands\abq2019.bat python UCFT_STANDARD_GENERAL_DRIVER.py

Safety:
- Never deletes, moves, renames, overwrites, or modifies any existing file.
- Every run uses a new timestamped result directory and scratch directory.
- The default workflow is Data Check -> small-displacement probe.
- A full 15 mm Static General run must be selected explicitly.
"""

from __future__ import print_function

import argparse
import ctypes
import datetime
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time

try:
    user_input = raw_input
except NameError:
    user_input = input


# =============================================================================
# USER CONFIGURATION
# =============================================================================

ABAQUS_COMMAND = r"C:\SIMULIA\Commands\abq2019.bat"

SOURCE_EXPLICIT_INP = (
    r"C:\03SCI\abaqus-UCFT test\temp"
    r"\GS_EXP_END_BEARING_TIEDNSET_FRIC_V3_20260711_185717"
    r"\Buckle-Test-T120-360-0707-GS-EXP-END-BEARING-TIEDNSET-FRIC-v3.inp"
)

IMPERFECTION_FIL = (
    r"C:\03SCI\abaqus-UCFT test\temp"
    r"\GS_EXP_END_BEARING_TIEDNSET_FRIC_V3_20260711_185717"
    r"\Buckle-Test-T120-360-0707-GS-Buckle-CAE-v23-fix1.fil"
)

# Permanent job/result folders. A unique timestamped subfolder is created.
RESULT_ROOT = r"C:\03SCI\abaqus-UCFT test\temp\UCFT_STANDARD_GENERAL_RUNS"

# Intermediate sparse-solver/scratch files. Nothing is deleted automatically.
SCRATCH_ROOT = r"C:\03SCI\abaqus-UCFT test\temp\UCFT_STANDARD_GENERAL_SCRATCH"

# Workflow choices:
# PREPARE_ONLY
# DATACHECK_ONLY
# DATACHECK_THEN_PROBE
# DATACHECK_THEN_FULL
DEFAULT_RUN_MODE = "DATACHECK_THEN_PROBE"

CPUS = 8
MEMORY = "80%"

# Normalized Static General step time.
STEP_TIME = 1.0
MAX_INCREMENTS = 100000

# Full 15 mm analysis controls.
FULL_TARGET_U3_MM = 15.0
FULL_INITIAL_INCREMENT = 1.0e-4
FULL_MINIMUM_INCREMENT = 1.0e-8
FULL_MAXIMUM_INCREMENT = 5.0e-3

# Probe = 1% of the complete displacement.
PROBE_TARGET_U3_MM = 0.15
PROBE_INITIAL_INCREMENT = 1.0e-3
PROBE_MINIMUM_INCREMENT = 1.0e-8
PROBE_MAXIMUM_INCREMENT = 5.0e-2

# Smooth-step amplitude is retained and normalized from 0 to 1.
AMPLITUDE_NAME = "Amp-1"

# Geometric imperfection is read from the source input and must remain:
# FILE=... STEP=1 / Mode 1 / scale 4.125.
EXPECTED_IMPERFECTION_STEP = 1
EXPECTED_IMPERFECTION_MODE = 1
EXPECTED_IMPERFECTION_SCALE = 4.125

# Automatic stabilization is OFF by default because the model already has
# CDP viscosity=1.0E-05. If enabled later, audit ALLSD/ALLSE carefully.
USE_AUTOMATIC_STABILIZATION = False
STABILIZATION_DISSIPATED_ENERGY_FRACTION = 2.0e-4
STABILIZATION_ALLSDTOL = 0.05

# Do not force an unsymmetric matrix in the first attempt.
# Set True only for a controlled comparison after a successful probe.
FORCE_UNSYMMETRIC_MATRIX = False

# Field data every N accepted increments; history at every accepted increment.
FIELD_OUTPUT_FREQUENCY = 10
HISTORY_OUTPUT_FREQUENCY = 1

# Optional restart output. Disabled to protect the currently tight C: space.
# Set to a positive integer (for example 20) only after freeing disk space.
RESTART_WRITE_FREQUENCY = 0

# Resource gates. Full run is blocked below these thresholds unless the explicit
# override is changed. No files are deleted to create space.
DATACHECK_MIN_FREE_DISK_GIB = 8.0
PROBE_MIN_FREE_DISK_GIB = 20.0
FULL_MIN_FREE_DISK_GIB = 100.0

PROBE_MIN_COMMIT_HEADROOM_GIB = 16.0
FULL_MIN_COMMIT_HEADROOM_GIB = 25.0

ALLOW_PROBE_WITH_LOW_RESOURCES = False
ALLOW_FULL_WITH_LOW_RESOURCES = False

# =============================================================================
# END USER CONFIGURATION
# =============================================================================


def timestamp():
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            h.update(block)
    return h.hexdigest().upper()


def make_unique_dir(parent, prefix):
    if not os.path.isdir(parent):
        os.makedirs(parent)
    base = os.path.join(parent, prefix + "_" + timestamp())
    path = base
    counter = 2
    while os.path.exists(path):
        path = base + "_v" + str(counter)
        counter += 1
    os.makedirs(path)
    return path


def write_new_file(path, data):
    if os.path.exists(path):
        raise RuntimeError("Refusing to overwrite existing file: %s" % path)
    mode = "wb"
    if not isinstance(data, bytes):
        data = data.encode("utf-8")
    with open(path, mode) as handle:
        handle.write(data)


def copy_new_file(source, destination):
    if os.path.exists(destination):
        raise RuntimeError("Refusing to overwrite existing file: %s" % destination)
    shutil.copy2(source, destination)


def normalize_keyword(line):
    stripped = line.lstrip()
    if not stripped.startswith(b"*") or stripped.startswith(b"**"):
        return b""
    return stripped.split(b",", 1)[0].strip().upper()


def is_keyword(line):
    return line.lstrip().startswith(b"*")


def extract_keyword_blocks(lines, target_keyword):
    target = target_keyword.upper()
    blocks = []
    ranges = []
    i = 0
    while i < len(lines):
        if normalize_keyword(lines[i]) == target:
            start = i
            i += 1
            while i < len(lines) and not is_keyword(lines[i]):
                i += 1
            blocks.append(lines[start:i])
            ranges.append((start + 1, i))
        else:
            i += 1
    return blocks, ranges


def remove_keyword_blocks(lines, target_keywords):
    targets = set([item.upper() for item in target_keywords])
    output = []
    i = 0
    while i < len(lines):
        if normalize_keyword(lines[i]) in targets:
            i += 1
            while i < len(lines) and not is_keyword(lines[i]):
                i += 1
        else:
            output.append(lines[i])
            i += 1
    return output


def first_keyword_index(lines, target_keyword):
    target = target_keyword.upper()
    for index, line in enumerate(lines):
        if normalize_keyword(line) == target:
            return index
    return None


def normalized_block_hash(block):
    raw = b"".join(block).replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(raw).hexdigest().upper()


def replace_amplitude(lines, amplitude_name, newline):
    pattern = re.compile(
        br"^\*Amplitude\s*,.*\bname\s*=\s*" +
        re.escape(amplitude_name.encode("ascii")) +
        br"\b",
        re.I
    )
    replaced = False
    output = []
    i = 0
    while i < len(lines):
        if pattern.match(lines[i].strip()):
            output.append(lines[i])
            output.append(b"0., 0., 1.000000, 1." + newline)
            i += 1
            while i < len(lines) and not is_keyword(lines[i]):
                i += 1
            replaced = True
        else:
            output.append(lines[i])
            i += 1
    if not replaced:
        raise RuntimeError("Amplitude %s was not found." % amplitude_name)
    return output


def replace_step_header_and_procedure(
    lines,
    initial_increment,
    minimum_increment,
    maximum_increment,
    newline
):
    output = []
    step_found = False
    procedure_inserted = False
    i = 0
    while i < len(lines):
        key = normalize_keyword(lines[i])

        if key == b"*STEP":
            if step_found:
                raise RuntimeError("More than one *Step was found; automatic conversion stopped.")
            step_found = True
            header = b"*Step, name=Step-1, nlgeom=YES, inc=%d" % MAX_INCREMENTS
            if FORCE_UNSYMMETRIC_MATRIX:
                header += b", unsymm=YES"
            output.append(header + newline)

            if USE_AUTOMATIC_STABILIZATION:
                static_line = (
                    b"*Static, stabilize=%.8g, allsdtol=%.8g"
                    % (
                        STABILIZATION_DISSIPATED_ENERGY_FRACTION,
                        STABILIZATION_ALLSDTOL,
                    )
                )
            else:
                static_line = b"*Static"

            output.append(static_line + newline)
            data_line = (
                "%.10g, %.10g, %.10g, %.10g"
                % (
                    initial_increment,
                    STEP_TIME,
                    minimum_increment,
                    maximum_increment,
                )
            ).encode("ascii")
            output.append(data_line + newline)
            output.append(b"*Print, solve=YES" + newline)
            procedure_inserted = True
            i += 1
            continue

        # Explicit-only procedure blocks were removed before this function.
        output.append(lines[i])
        i += 1

    if not step_found or not procedure_inserted:
        raise RuntimeError("Static procedure could not be inserted.")
    return output


def replace_loading_displacement(lines, target_u3_mm, newline):
    target_pattern = re.compile(
        br"^\s*RP_LOAD_GS\s*,\s*3\s*,\s*3(?:\s*,.*)?$",
        re.I
    )
    count = 0
    output = []
    for line in lines:
        if target_pattern.match(line.strip()):
            output.append(
                ("RP_LOAD_GS, 3, 3, %.9f" % target_u3_mm).encode("ascii") + newline
            )
            count += 1
        else:
            output.append(line)
    if count != 1:
        raise RuntimeError(
            "Expected one RP_LOAD_GS U3 loading line, found %d." % count
        )
    return output


def replace_output_controls(lines, newline):
    output = []
    i = 0
    removed_tie_verification = False

    while i < len(lines):
        line_upper = lines[i].upper()

        if b"TIE EFFECTIVENESS VERIFICATION OUTPUT" in line_upper:
            removed_tie_verification = True
            # Remove the complete Explicit-only verification section.  The
            # source section contains a separator before the comments, another
            # separator before *Output, and a final separator before *End Step.
            if output and output[-1].lstrip().startswith(b"** ==="):
                output.pop()
            i += 1
            seen_output_keyword = False
            while i < len(lines):
                if normalize_keyword(lines[i]) == b"*OUTPUT":
                    seen_output_keyword = True
                if (
                    seen_output_keyword
                    and lines[i].lstrip().startswith(b"** ===")
                ):
                    i += 1
                    break
                i += 1
            continue

        stripped_upper = lines[i].strip().upper()

        if b"REBUILT CONTACT PAIRS:" in stripped_upper:
            i += 1
            continue

        if stripped_upper.startswith(b"*OUTPUT, FIELD"):
            output.append(
                (
                    "*Output, field, frequency=%d" % FIELD_OUTPUT_FREQUENCY
                ).encode("ascii") + newline
            )
            i += 1
            continue

        if stripped_upper.startswith(b"*OUTPUT, HISTORY"):
            output.append(
                (
                    "*Output, history, frequency=%d" % HISTORY_OUTPUT_FREQUENCY
                ).encode("ascii") + newline
            )
            i += 1
            continue

        if re.match(br"^\s*U\s*,\s*V\s*,\s*A\s*,\s*RF\s*$", lines[i], re.I):
            output.append(b"U, RF" + newline)
            i += 1
            continue

        if re.match(br"^\s*S\s*,\s*LE\s*$", lines[i], re.I):
            output.append(b"S, E, PE, PEEQ" + newline)
            i += 1
            continue

        if b"ALLAE" in stripped_upper and b"ALLKE" in stripped_upper:
            energy = "ALLAE, ALLCD, ALLIE, ALLPD, ALLSE, ALLVD, ALLWK, ETOTAL"
            if USE_AUTOMATIC_STABILIZATION:
                energy = (
                    "ALLAE, ALLCD, ALLIE, ALLPD, ALLSE, ALLSD, "
                    "ALLVD, ALLWK, ETOTAL"
                )
            output.append(energy.encode("ascii") + newline)
            i += 1
            continue

        output.append(lines[i])
        i += 1

    # A second defensive pass removes explicit-only Tie status variables.
    cleaned = []
    for line in output:
        upper = line.upper()
        if b"TIEDSTATUS" in upper or b"TIEADJUST" in upper:
            continue
        cleaned.append(line)

    return cleaned, removed_tie_verification


def insert_restart_output(lines, newline):
    if RESTART_WRITE_FREQUENCY <= 0:
        return lines
    end_step = first_keyword_index(lines, b"*END STEP")
    if end_step is None:
        raise RuntimeError("*End Step was not found for restart insertion.")
    block = [
        (
            "*Restart, write, frequency=%d" % RESTART_WRITE_FREQUENCY
        ).encode("ascii") + newline
    ]
    return lines[:end_step] + block + lines[end_step:]


def parse_imperfection(lines):
    index = first_keyword_index(lines, b"*IMPERFECTION")
    if index is None:
        raise RuntimeError("*IMPERFECTION was not found.")
    keyword = lines[index].strip()
    match_file = re.search(br"\bFILE\s*=\s*([^,\s]+)", keyword, re.I)
    match_step = re.search(br"\bSTEP\s*=\s*(\d+)", keyword, re.I)
    if not match_file or not match_step:
        raise RuntimeError("Could not parse FILE/STEP from *IMPERFECTION.")
    data = []
    i = index + 1
    while i < len(lines) and not is_keyword(lines[i]):
        if lines[i].strip():
            data.append(lines[i].strip())
        i += 1
    if len(data) != 1:
        raise RuntimeError("Expected one imperfection data line.")
    parts = [item.strip() for item in data[0].split(b",")]
    if len(parts) < 2:
        raise RuntimeError("Could not parse imperfection mode/scale.")
    return {
        "file_base": match_file.group(1).decode("latin-1"),
        "step": int(match_step.group(1)),
        "mode": int(float(parts[0])),
        "scale": float(parts[1]),
        "keyword_index": index,
    }


def build_static_input(
    source_path,
    output_path,
    target_u3_mm,
    initial_increment,
    minimum_increment,
    maximum_increment
):
    with open(source_path, "rb") as handle:
        source_data = handle.read()

    newline = b"\r\n" if b"\r\n" in source_data else b"\n"
    lines = source_data.splitlines(True)

    contact_blocks, original_contact_ranges = extract_keyword_blocks(
        lines, b"*CONTACT PAIR"
    )
    if len(contact_blocks) != 16:
        raise RuntimeError(
            "Expected exactly 16 *Contact Pair blocks; found %d."
            % len(contact_blocks)
        )
    contact_hashes_before = [normalized_block_hash(block) for block in contact_blocks]

    # Remove Contact Pair and Explicit-only procedure blocks.
    lines = remove_keyword_blocks(
        lines,
        [
            b"*CONTACT PAIR",
            b"*DYNAMIC",
            b"*FIXED MASS SCALING",
            b"*BULK VISCOSITY",
        ],
    )

    # Contact pairs are model data in Standard. Insert them after the interaction
    # properties and initial boundaries, immediately before *IMPERFECTION.
    imperfection_index = first_keyword_index(lines, b"*IMPERFECTION")
    if imperfection_index is None:
        raise RuntimeError("*IMPERFECTION was not found after cleanup.")

    insertion = []
    insertion.append(
        b"** Standard model-data Contact Pairs relocated before the first Step"
        + newline
    )
    for block in contact_blocks:
        insertion.extend(block)
    lines = lines[:imperfection_index] + insertion + lines[imperfection_index:]

    lines = replace_amplitude(lines, AMPLITUDE_NAME, newline)
    lines = replace_step_header_and_procedure(
        lines,
        initial_increment,
        minimum_increment,
        maximum_increment,
        newline,
    )
    lines = replace_loading_displacement(lines, target_u3_mm, newline)
    lines, removed_tie_verification = replace_output_controls(lines, newline)
    lines = insert_restart_output(lines, newline)

    output_data = b"".join(lines)

    if os.path.exists(output_path):
        raise RuntimeError("Refusing to overwrite: %s" % output_path)
    with open(output_path, "wb") as handle:
        handle.write(output_data)

    # Validation.
    with open(output_path, "rb") as handle:
        check_lines = handle.read().splitlines(True)

    contact_blocks_after, contact_ranges_after = extract_keyword_blocks(
        check_lines, b"*CONTACT PAIR"
    )
    first_step = first_keyword_index(check_lines, b"*STEP")
    if first_step is None:
        raise RuntimeError("Generated input has no *Step.")

    before_count = sum(
        1 for start, _ in contact_ranges_after if (start - 1) < first_step
    )
    after_count = len(contact_ranges_after) - before_count
    contact_hashes_after = [
        normalized_block_hash(block) for block in contact_blocks_after
    ]

    if len(contact_blocks_after) != 16:
        raise RuntimeError("Generated input does not contain 16 Contact Pairs.")
    if before_count != 16 or after_count != 0:
        raise RuntimeError("Contact Pair relocation validation failed.")
    if contact_hashes_before != contact_hashes_after:
        raise RuntimeError("Contact Pair contents/order changed.")
    if b"*DYNAMIC, EXPLICIT" in output_data.upper():
        raise RuntimeError("Explicit procedure remains in generated input.")
    if b"*FIXED MASS SCALING" in output_data.upper():
        raise RuntimeError("Mass scaling remains in generated input.")
    if b"*BULK VISCOSITY" in output_data.upper():
        raise RuntimeError("Bulk viscosity remains in generated input.")
    if output_data.upper().count(b"*STATIC") != 1:
        raise RuntimeError("Generated input must contain exactly one *Static.")
    if b"TIEDSTATUS" in output_data.upper() or b"TIEADJUST" in output_data.upper():
        raise RuntimeError("Explicit Tie verification outputs remain.")

    imperfection = parse_imperfection(check_lines)
    if imperfection["step"] != EXPECTED_IMPERFECTION_STEP:
        raise RuntimeError("Unexpected imperfection STEP.")
    if imperfection["mode"] != EXPECTED_IMPERFECTION_MODE:
        raise RuntimeError("Unexpected imperfection mode.")
    if abs(imperfection["scale"] - EXPECTED_IMPERFECTION_SCALE) > 1.0e-9:
        raise RuntimeError("Unexpected imperfection scale.")

    return {
        "contact_ranges_before": original_contact_ranges,
        "contact_ranges_after": contact_ranges_after,
        "contact_hashes": contact_hashes_after,
        "contact_before_step": before_count,
        "contact_after_step": after_count,
        "imperfection": imperfection,
        "removed_tie_verification": removed_tie_verification,
    }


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


def bytes_to_gib(value):
    return float(value) / (1024.0 ** 3)


def get_windows_resources(path):
    resources = {
        "free_disk_gib": None,
        "total_disk_gib": None,
        "available_physical_gib": None,
        "total_physical_gib": None,
        "commit_headroom_gib": None,
        "commit_limit_gib": None,
        "commit_total_gib": None,
    }

    try:
        free_bytes = ctypes.c_ulonglong(0)
        total_bytes = ctypes.c_ulonglong(0)
        total_free_bytes = ctypes.c_ulonglong(0)
        root = os.path.splitdrive(os.path.abspath(path))[0] + "\\"
        ok = ctypes.windll.kernel32.GetDiskFreeSpaceExW(
            ctypes.c_wchar_p(root),
            ctypes.byref(free_bytes),
            ctypes.byref(total_bytes),
            ctypes.byref(total_free_bytes),
        )
        if ok:
            resources["free_disk_gib"] = bytes_to_gib(free_bytes.value)
            resources["total_disk_gib"] = bytes_to_gib(total_bytes.value)
    except Exception:
        pass

    try:
        memory = MEMORYSTATUSEX()
        memory.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)):
            resources["available_physical_gib"] = bytes_to_gib(
                memory.ullAvailPhys
            )
            resources["total_physical_gib"] = bytes_to_gib(memory.ullTotalPhys)
    except Exception:
        pass

    try:
        perf = PERFORMANCE_INFORMATION()
        perf.cb = ctypes.sizeof(PERFORMANCE_INFORMATION)
        if ctypes.windll.psapi.GetPerformanceInfo(
            ctypes.byref(perf), perf.cb
        ):
            page_size = float(perf.PageSize)
            commit_total = perf.CommitTotal * page_size
            commit_limit = perf.CommitLimit * page_size
            resources["commit_total_gib"] = bytes_to_gib(commit_total)
            resources["commit_limit_gib"] = bytes_to_gib(commit_limit)
            resources["commit_headroom_gib"] = bytes_to_gib(
                max(0.0, commit_limit - commit_total)
            )
    except Exception:
        pass

    return resources


def format_resource(value):
    return "UNRESOLVED" if value is None else "%.2f GiB" % value


def enforce_resource_gate(mode, resources):
    free_disk = resources.get("free_disk_gib")
    commit = resources.get("commit_headroom_gib")

    if mode == "DATACHECK":
        if free_disk is not None and free_disk < DATACHECK_MIN_FREE_DISK_GIB:
            raise RuntimeError(
                "Data Check blocked: free disk %.2f GiB < %.2f GiB."
                % (free_disk, DATACHECK_MIN_FREE_DISK_GIB)
            )

    elif mode == "PROBE":
        low = []
        if free_disk is not None and free_disk < PROBE_MIN_FREE_DISK_GIB:
            low.append(
                "free disk %.2f GiB < %.2f GiB"
                % (free_disk, PROBE_MIN_FREE_DISK_GIB)
            )
        if commit is not None and commit < PROBE_MIN_COMMIT_HEADROOM_GIB:
            low.append(
                "commit headroom %.2f GiB < %.2f GiB"
                % (commit, PROBE_MIN_COMMIT_HEADROOM_GIB)
            )
        if low and not ALLOW_PROBE_WITH_LOW_RESOURCES:
            raise RuntimeError(
                "Probe blocked by resource gate: " + "; ".join(low)
            )

    elif mode == "FULL":
        low = []
        if free_disk is not None and free_disk < FULL_MIN_FREE_DISK_GIB:
            low.append(
                "free disk %.2f GiB < %.2f GiB"
                % (free_disk, FULL_MIN_FREE_DISK_GIB)
            )
        if commit is not None and commit < FULL_MIN_COMMIT_HEADROOM_GIB:
            low.append(
                "commit headroom %.2f GiB < %.2f GiB"
                % (commit, FULL_MIN_COMMIT_HEADROOM_GIB)
            )
        if low and not ALLOW_FULL_WITH_LOW_RESOURCES:
            raise RuntimeError(
                "Full run blocked by resource gate: " + "; ".join(low)
            )


def run_abaqus_job(
    abaqus_command,
    job_name,
    input_path,
    work_dir,
    scratch_dir,
    datacheck=False
):
    if not os.path.isfile(abaqus_command):
        raise RuntimeError("Abaqus command was not found: %s" % abaqus_command)
    if not os.path.isfile(input_path):
        raise RuntimeError("Input file was not found: %s" % input_path)

    if not os.path.isdir(work_dir):
        os.makedirs(work_dir)
    if not os.path.isdir(scratch_dir):
        os.makedirs(scratch_dir)

    input_name = os.path.basename(input_path)
    command_parts = [
        'call "%s"' % abaqus_command,
        "job=%s" % job_name,
        'input="%s"' % input_name,
    ]
    if datacheck:
        command_parts.append("datacheck")
    command_parts.extend(
        [
            "cpus=%d" % CPUS,
            "memory=%s" % MEMORY,
            'scratch="%s"' % scratch_dir,
            "interactive",
        ]
    )
    command = " ".join(command_parts)

    command_path = os.path.join(work_dir, "RUN_COMMAND.cmd")
    command_text = (
        "@echo off\r\n"
        'cd /d "%s"\r\n'
        "%s\r\n"
        "exit /b %%ERRORLEVEL%%\r\n"
    ) % (work_dir, command)
    write_new_file(command_path, command_text)

    console_path = os.path.join(work_dir, "console_output.txt")
    start = time.time()
    with open(console_path, "wb") as console:
        return_code = subprocess.call(
            ["cmd.exe", "/d", "/c", command_path],
            cwd=work_dir,
            stdout=console,
            stderr=subprocess.STDOUT,
        )
    elapsed = time.time() - start

    return {
        "command": command,
        "command_file": command_path,
        "console": console_path,
        "return_code": return_code,
        "elapsed_seconds": elapsed,
    }


def read_file_if_exists(path):
    if not os.path.isfile(path):
        return b""
    with open(path, "rb") as handle:
        return handle.read()


def classify_job(work_dir, job_name, datacheck):
    extensions = [".dat", ".msg", ".sta", ".log"]
    combined = b""
    existing = []
    for extension in extensions:
        path = os.path.join(work_dir, job_name + extension)
        if os.path.isfile(path):
            existing.append(path)
            combined += b"\n" + read_file_if_exists(path)

    console = os.path.join(work_dir, "console_output.txt")
    if os.path.isfile(console):
        existing.append(console)
        combined += b"\n" + read_file_if_exists(console)

    upper = combined.upper()

    fatal_markers = [
        b"THE PROGRAM HAS DISCOVERED",
        b"EXECUTION IS TERMINATED",
        b"ANALYSIS INPUT FILE PROCESSOR EXITED WITH AN ERROR",
        b"ABAQUS/ANALYSIS EXITED WITH ERRORS",
        b"TOO MANY ATTEMPTS MADE FOR THIS INCREMENT",
        b"TIME INCREMENT REQUIRED IS LESS THAN THE MINIMUM SPECIFIED",
        b"ABAQUS JOB " + job_name.upper().encode("ascii") + b" ABORTED",
    ]
    found_fatal = [
        marker.decode("ascii", "replace")
        for marker in fatal_markers
        if marker in upper
    ]

    if found_fatal:
        status = "FAIL"
    elif b"THE ANALYSIS HAS COMPLETED SUCCESSFULLY" in upper:
        status = "PASS"
    elif (
        b"ABAQUS JOB " + job_name.upper().encode("ascii") + b" COMPLETED"
        in upper
    ):
        status = "PASS"
    elif datacheck and b"COMPLETED" in upper:
        status = "PASS"
    else:
        status = "UNRESOLVED"

    return {
        "status": status,
        "fatal_markers": found_fatal,
        "files": existing,
    }


def prepare_job_directory(
    parent_dir,
    scratch_parent,
    folder_name,
    source_inp,
    imperfection_fil,
    target_u3,
    initial_increment,
    minimum_increment,
    maximum_increment
):
    work_dir = os.path.join(parent_dir, folder_name)
    scratch_dir = os.path.join(scratch_parent, folder_name)
    if os.path.exists(work_dir) or os.path.exists(scratch_dir):
        raise RuntimeError("Unique job directory collision: %s" % folder_name)
    os.makedirs(work_dir)
    os.makedirs(scratch_dir)

    input_name = folder_name + ".inp"
    input_path = os.path.join(work_dir, input_name)

    build_info = build_static_input(
        source_inp,
        input_path,
        target_u3,
        initial_increment,
        minimum_increment,
        maximum_increment,
    )

    required_fil_name = build_info["imperfection"]["file_base"] + ".fil"
    fil_destination = os.path.join(work_dir, required_fil_name)
    copy_new_file(imperfection_fil, fil_destination)

    return {
        "work_dir": work_dir,
        "scratch_dir": scratch_dir,
        "input_path": input_path,
        "fil_path": fil_destination,
        "build_info": build_info,
    }


def resolve_file(path, label):
    path = os.path.abspath(os.path.expandvars(os.path.expanduser(path)))
    if os.path.isfile(path):
        return path
    print("")
    print("%s not found:" % label)
    print(path)
    replacement = user_input(
        "Paste the full path, or press Enter to stop: "
    ).strip().strip('"')
    if not replacement:
        raise RuntimeError("%s was not provided." % label)
    replacement = os.path.abspath(
        os.path.expandvars(os.path.expanduser(replacement))
    )
    if not os.path.isfile(replacement):
        raise RuntimeError("%s still not found: %s" % (label, replacement))
    return replacement


def choose_mode(default_mode):
    choices = {
        "1": "PREPARE_ONLY",
        "2": "DATACHECK_ONLY",
        "3": "DATACHECK_THEN_PROBE",
        "4": "DATACHECK_THEN_FULL",
    }
    print("")
    print("Select workflow:")
    print("  1 = prepare inputs only")
    print("  2 = Data Check only")
    print("  3 = Data Check then 0.15 mm probe [recommended/default]")
    print("  4 = Data Check then full 15 mm Static General")
    answer = user_input(
        "Choice [default 3]: "
    ).strip()
    if not answer:
        return default_mode
    if answer not in choices:
        raise RuntimeError("Invalid workflow choice.")
    return choices[answer]


def append_report(lines, title, value):
    lines.append("%s: %s" % (title, value))


def main():
    parser = argparse.ArgumentParser(
        description="Prepare and run the UCFT Abaqus/Standard Static General workflow."
    )
    parser.add_argument("--source", default=SOURCE_EXPLICIT_INP)
    parser.add_argument("--imperfection", default=IMPERFECTION_FIL)
    parser.add_argument("--abaqus", default=ABAQUS_COMMAND)
    parser.add_argument("--result-root", default=RESULT_ROOT)
    parser.add_argument("--scratch-root", default=SCRATCH_ROOT)
    parser.add_argument(
        "--mode",
        choices=[
            "PREPARE_ONLY",
            "DATACHECK_ONLY",
            "DATACHECK_THEN_PROBE",
            "DATACHECK_THEN_FULL",
        ],
        default=None,
    )
    parser.add_argument("--non-interactive", action="store_true")
    args = parser.parse_args()

    source_inp = resolve_file(args.source, "Source Explicit v3 INP")
    imperfection_fil = resolve_file(args.imperfection, "Imperfection FIL")
    abaqus_command = resolve_file(args.abaqus, "Abaqus R2019x command")

    if args.mode:
        run_mode = args.mode
    elif args.non_interactive:
        run_mode = DEFAULT_RUN_MODE
    else:
        run_mode = choose_mode(DEFAULT_RUN_MODE)

    run_root = make_unique_dir(args.result_root, "UCFT_STD")
    scratch_run_root = make_unique_dir(args.scratch_root, "UCFT_STD_SCRATCH")
    report_dir = os.path.join(run_root, "90_REPORTS")
    os.makedirs(report_dir)

    source_hash_before = sha256_file(source_inp)
    imperfection_hash_before = sha256_file(imperfection_fil)
    resources_start = get_windows_resources(run_root)

    manifest = []
    append_report(manifest, "Run mode", run_mode)
    append_report(manifest, "Created", datetime.datetime.now().isoformat())
    append_report(manifest, "Source input", source_inp)
    append_report(manifest, "Source input SHA-256", source_hash_before)
    append_report(manifest, "Imperfection FIL", imperfection_fil)
    append_report(
        manifest, "Imperfection FIL SHA-256", imperfection_hash_before
    )
    append_report(manifest, "Result root", run_root)
    append_report(manifest, "Scratch root", scratch_run_root)
    append_report(manifest, "Abaqus command", abaqus_command)
    append_report(manifest, "CPUs", CPUS)
    append_report(manifest, "Memory", MEMORY)
    append_report(
        manifest,
        "Free disk at start",
        format_resource(resources_start["free_disk_gib"]),
    )
    append_report(
        manifest,
        "Available physical memory at start",
        format_resource(resources_start["available_physical_gib"]),
    )
    append_report(
        manifest,
        "Commit headroom at start",
        format_resource(resources_start["commit_headroom_gib"]),
    )
    append_report(
        manifest,
        "Automatic stabilization",
        "ON" if USE_AUTOMATIC_STABILIZATION else "OFF",
    )
    append_report(
        manifest,
        "Force unsymmetric matrix",
        "YES" if FORCE_UNSYMMETRIC_MATRIX else "NO",
    )

    datacheck_job = prepare_job_directory(
        run_root,
        scratch_run_root,
        "01_DATACHECK_FULL_MODEL",
        source_inp,
        imperfection_fil,
        FULL_TARGET_U3_MM,
        FULL_INITIAL_INCREMENT,
        FULL_MINIMUM_INCREMENT,
        FULL_MAXIMUM_INCREMENT,
    )

    probe_job = prepare_job_directory(
        run_root,
        scratch_run_root,
        "02_PROBE_U3_0p15mm",
        source_inp,
        imperfection_fil,
        PROBE_TARGET_U3_MM,
        PROBE_INITIAL_INCREMENT,
        PROBE_MINIMUM_INCREMENT,
        PROBE_MAXIMUM_INCREMENT,
    )

    full_job = prepare_job_directory(
        run_root,
        scratch_run_root,
        "03_FULL_U3_15mm",
        source_inp,
        imperfection_fil,
        FULL_TARGET_U3_MM,
        FULL_INITIAL_INCREMENT,
        FULL_MINIMUM_INCREMENT,
        FULL_MAXIMUM_INCREMENT,
    )

    settings_report = []
    settings_report.append("UCFT Abaqus/Standard Static General settings")
    settings_report.append("=" * 72)
    settings_report.append("Step time: %.10g" % STEP_TIME)
    settings_report.append("Maximum increments: %d" % MAX_INCREMENTS)
    settings_report.append("")
    settings_report.append("Full analysis:")
    settings_report.append("  U3 target: %.9f mm" % FULL_TARGET_U3_MM)
    settings_report.append(
        "  Static data: %.10g, %.10g, %.10g, %.10g"
        % (
            FULL_INITIAL_INCREMENT,
            STEP_TIME,
            FULL_MINIMUM_INCREMENT,
            FULL_MAXIMUM_INCREMENT,
        )
    )
    settings_report.append("")
    settings_report.append("Probe:")
    settings_report.append("  U3 target: %.9f mm" % PROBE_TARGET_U3_MM)
    settings_report.append(
        "  Static data: %.10g, %.10g, %.10g, %.10g"
        % (
            PROBE_INITIAL_INCREMENT,
            STEP_TIME,
            PROBE_MINIMUM_INCREMENT,
            PROBE_MAXIMUM_INCREMENT,
        )
    )
    settings_report.append("")
    settings_report.append(
        "Imperfection: FILE=%s, STEP=%d, Mode=%d, Scale=%.9f"
        % (
            datacheck_job["build_info"]["imperfection"]["file_base"],
            datacheck_job["build_info"]["imperfection"]["step"],
            datacheck_job["build_info"]["imperfection"]["mode"],
            datacheck_job["build_info"]["imperfection"]["scale"],
        )
    )
    settings_report.append("Contact Pair count before Step: 16")
    settings_report.append("Contact Pair count after Step: 0")
    settings_report.append("Amplitude: SMOOTH STEP, normalized 0 to 1")
    settings_report.append(
        "Automatic stabilization: %s"
        % ("ON" if USE_AUTOMATIC_STABILIZATION else "OFF")
    )
    settings_report.append(
        "Unsymmetric matrix forced: %s"
        % ("YES" if FORCE_UNSYMMETRIC_MATRIX else "NO")
    )
    settings_report.append(
        "Restart output frequency: %d" % RESTART_WRITE_FREQUENCY
    )
    write_new_file(
        os.path.join(report_dir, "STATIC_GENERAL_SETTINGS.txt"),
        "\r\n".join(settings_report) + "\r\n",
    )

    statuses = []
    data_check_passed = False

    if run_mode == "PREPARE_ONLY":
        statuses.append(("PREPARE", "PASS"))

    else:
        enforce_resource_gate("DATACHECK", resources_start)
        dc_job_name = "UCFT_STD_DC_" + timestamp()
        dc_execution = run_abaqus_job(
            abaqus_command,
            dc_job_name,
            datacheck_job["input_path"],
            datacheck_job["work_dir"],
            datacheck_job["scratch_dir"],
            datacheck=True,
        )
        dc_class = classify_job(
            datacheck_job["work_dir"], dc_job_name, datacheck=True
        )
        statuses.append(("DATACHECK", dc_class["status"]))
        data_check_passed = dc_class["status"] == "PASS"

        append_report(
            manifest,
            "Data Check wall time",
            "%.1f s" % dc_execution["elapsed_seconds"],
        )
        append_report(manifest, "Data Check status", dc_class["status"])
        if dc_class["fatal_markers"]:
            append_report(
                manifest,
                "Data Check fatal markers",
                "; ".join(dc_class["fatal_markers"]),
            )

    if run_mode == "DATACHECK_THEN_PROBE" and data_check_passed:
        resources_probe = get_windows_resources(probe_job["work_dir"])
        enforce_resource_gate("PROBE", resources_probe)
        probe_job_name = "UCFT_STD_PROBE_" + timestamp()
        probe_execution = run_abaqus_job(
            abaqus_command,
            probe_job_name,
            probe_job["input_path"],
            probe_job["work_dir"],
            probe_job["scratch_dir"],
            datacheck=False,
        )
        probe_class = classify_job(
            probe_job["work_dir"], probe_job_name, datacheck=False
        )
        statuses.append(("PROBE", probe_class["status"]))
        append_report(
            manifest,
            "Probe wall time",
            "%.1f s" % probe_execution["elapsed_seconds"],
        )
        append_report(manifest, "Probe status", probe_class["status"])
        if probe_class["fatal_markers"]:
            append_report(
                manifest,
                "Probe fatal markers",
                "; ".join(probe_class["fatal_markers"]),
            )

    elif run_mode == "DATACHECK_THEN_FULL" and data_check_passed:
        resources_full = get_windows_resources(full_job["work_dir"])
        enforce_resource_gate("FULL", resources_full)
        full_job_name = "UCFT_STD_FULL_" + timestamp()
        full_execution = run_abaqus_job(
            abaqus_command,
            full_job_name,
            full_job["input_path"],
            full_job["work_dir"],
            full_job["scratch_dir"],
            datacheck=False,
        )
        full_class = classify_job(
            full_job["work_dir"], full_job_name, datacheck=False
        )
        statuses.append(("FULL", full_class["status"]))
        append_report(
            manifest,
            "Full analysis wall time",
            "%.1f s" % full_execution["elapsed_seconds"],
        )
        append_report(manifest, "Full analysis status", full_class["status"])
        if full_class["fatal_markers"]:
            append_report(
                manifest,
                "Full analysis fatal markers",
                "; ".join(full_class["fatal_markers"]),
            )

    elif (
        run_mode in ("DATACHECK_THEN_PROBE", "DATACHECK_THEN_FULL")
        and not data_check_passed
    ):
        statuses.append(("SOLVE_STAGE", "NOT_RUN_BECAUSE_DATACHECK_FAILED"))

    source_hash_after = sha256_file(source_inp)
    imperfection_hash_after = sha256_file(imperfection_fil)
    resources_end = get_windows_resources(run_root)

    append_report(
        manifest,
        "Source input unchanged",
        "PASS" if source_hash_before == source_hash_after else "FAIL",
    )
    append_report(
        manifest,
        "Imperfection FIL unchanged",
        "PASS"
        if imperfection_hash_before == imperfection_hash_after
        else "FAIL",
    )
    append_report(
        manifest,
        "Free disk at end",
        format_resource(resources_end["free_disk_gib"]),
    )
    append_report(
        manifest,
        "Commit headroom at end",
        format_resource(resources_end["commit_headroom_gib"]),
    )
    append_report(
        manifest,
        "Original files deleted/moved/renamed/overwritten",
        "NO",
    )
    append_report(manifest, "Scratch automatically deleted", "NO")
    manifest.append("")
    manifest.append("Stage statuses:")
    for stage, status in statuses:
        manifest.append("  %s = %s" % (stage, status))

    manifest_path = os.path.join(report_dir, "RUN_SUMMARY.txt")
    write_new_file(
        manifest_path,
        "\r\n".join(manifest) + "\r\n",
    )

    print("")
    print("=" * 78)
    print("UCFT STANDARD WORKFLOW FINISHED")
    print("Run mode: %s" % run_mode)
    print("Result directory:")
    print(run_root)
    print("Scratch directory:")
    print(scratch_run_root)
    print("Summary:")
    print(manifest_path)
    print("")
    for stage, status in statuses:
        print("%s = %s" % (stage, status))
    print("=" * 78)

    if source_hash_before != source_hash_after:
        return 20
    if imperfection_hash_before != imperfection_hash_after:
        return 21
    if any(status == "FAIL" for _, status in statuses):
        return 2
    if any(status == "UNRESOLVED" for _, status in statuses):
        return 3
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print("")
        print("ERROR: %s" % error)
        print(
            "No existing source file was intentionally deleted, moved, "
            "renamed, overwritten, or modified."
        )
        sys.exit(10)

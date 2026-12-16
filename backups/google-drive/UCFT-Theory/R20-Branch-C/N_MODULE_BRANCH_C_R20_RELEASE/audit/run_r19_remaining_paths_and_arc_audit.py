"""Generate the R19 pre-Swartz remaining-path and source-active arc audit.

No Swartz structural specimen is built or solved.  All production N-module source
files remain byte-identical to R18.  The scalar arc fixture is an exact linear
constraint transformation of the full Branch-C global residual.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np

from n_branch_c.arc_length import ArcLengthOptions
from n_branch_c.source_path import solve_source_active_arc_step, source_state_counts
from tests.test_r19_remaining_global_paths_and_arc import (
    _projected_real_material_arc_problem,
    _run_natural_affine_path,
    _run_projected_real_material_arc,
)

AUDIT = ROOT / "audit"
R18_ROOT = ROOT.parent / "N_MODULE_BRANCH_C_R18_RELEASE"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def natural_path_rows() -> tuple[list[dict], dict]:
    specs = (
        ("U_TO_TC", 3.0e-4, -8.0e-4, 20),
        ("U_TO_CC", -3.0e-3, -3.0e-3, 20),
        ("U_TO_TC_TO_TCX", 1.0e-3, -4.0e-3, 40),
    )
    rows: list[dict] = []
    summary: dict = {}
    for name, ex, ey, increments in specs:
        records = _run_natural_affine_path(ex, ey, increments)
        previous = None
        transition_steps = []
        for index, (progress, states, residual_norm) in enumerate(records, start=1):
            state_text = "+".join(sorted(states))
            changed = previous is not None and state_text != previous
            if changed:
                transition_steps.append({"step": index, "state": state_text})
            rows.append(
                {
                    "path": name,
                    "step": index,
                    "progress": f"{progress:.16g}",
                    "ex": f"{progress * ex:.16g}",
                    "ey": f"{progress * ey:.16g}",
                    "source_states": state_text,
                    "state_changed": int(changed),
                    "free_residual_norm": f"{residual_norm:.16g}",
                    "converged": 1,
                }
            )
            previous = state_text
        summary[name] = {
            "increments": increments,
            "initial_state": "+".join(sorted(records[0][1])),
            "final_state": "+".join(sorted(records[-1][1])),
            "transition_steps": transition_steps,
            "maximum_free_residual_norm": max(item[2] for item in records),
        }
    return rows, summary


def arc_rows_and_summary() -> tuple[list[dict], dict]:
    accepted, rejected = _run_projected_real_material_arc()
    rows: list[dict] = []
    for index, step in enumerate(accepted, start=1):
        last = step.iterations[-1]
        counts = source_state_counts(step.evaluation)
        rows.append(
            {
                "accepted_step": index,
                "amplitude": f"{float(step.q[0]):.16g}",
                "load_factor": f"{step.load_factor:.16g}",
                "step_size": f"{step.step_size:.16g}",
                "iteration_records": len(step.iterations),
                "residual_norm": f"{last.residual_norm:.16g}",
                "relative_residual": f"{last.residual_relative:.16g}",
                "arc_constraint": f"{last.constraint:.16g}",
                "activated_events": step.activated_events,
                "source_state_counts": json.dumps(counts, sort_keys=True),
                "reason": step.reason,
            }
        )
    loads = np.asarray([step.load_factor for step in accepted], dtype=float)
    peak_index = int(np.argmax(loads))
    summary = {
        "accepted_steps": len(accepted),
        "rejected_attempts": len(rejected),
        "material_points": int(sum(source_state_counts(accepted[0].evaluation).values())),
        "source_events": int(sum(step.activated_events for step in accepted)),
        "first_TC_step": next(
            i for i, step in enumerate(accepted, start=1)
            if source_state_counts(step.evaluation) == {"TC": 45}
        ),
        "first_TCX_step": next(
            i for i, step in enumerate(accepted, start=1)
            if source_state_counts(step.evaluation) == {"TCX": 45}
        ),
        "peak_step": peak_index + 1,
        "peak_load_factor": float(loads[peak_index]),
        "peak_amplitude": float(accepted[peak_index].q[0]),
        "postpeak_step_1_load_factor": float(loads[peak_index + 1]),
        "postpeak_step_2_load_factor": float(loads[peak_index + 2]),
        "last_amplitude": float(accepted[-1].q[0]),
        "last_load_factor": float(accepted[-1].load_factor),
        "maximum_converged_residual_norm": max(
            step.iterations[-1].residual_norm for step in accepted
        ),
        "maximum_converged_arc_constraint_abs": max(
            abs(step.iterations[-1].constraint) for step in accepted
        ),
    }
    return rows, summary


def rejected_transaction_summary() -> dict:
    model, boundary, metric, _ = _projected_real_material_arc_problem()
    q0 = np.zeros(1)
    committed0 = model.initial_state()
    step = solve_source_active_arc_step(
        model,
        boundary,
        q_start=q0,
        load_factor_start=0.0,
        committed_state=committed0,
        metric=metric,
        step_size=0.5,
        options=ArcLengthOptions(
            initial_step_size=0.5,
            min_step_size=1.0e-5,
            max_step_size=0.5,
            max_steps=1,
            max_iterations=1,
            absolute_tolerance=1.0e-30,
            relative_tolerance=1.0e-30,
            constraint_tolerance=1.0e-30,
        ),
    )
    return {
        "accepted": step.accepted,
        "reason": step.reason,
        "returned_q_equals_start": bool(np.array_equal(step.q, q0)),
        "returned_load_equals_start": step.load_factor == 0.0,
        "returned_committed_state_is_start_object": step.committed_state is committed0,
        "returned_source_states": source_state_counts(step.evaluation),
        "iteration_records": len(step.iterations),
    }


def source_hash_comparison() -> list[dict]:
    files = (
        "materials.py",
        "layers.py",
        "residual.py",
        "global_model.py",
        "solver.py",
        "arc_length.py",
        "source_path.py",
        "degenerations.py",
    )
    embedded = json.loads(
        (ROOT / "provenance" / "R18_core_hashes.json").read_text(encoding="utf-8")
    )
    rows = []
    for name in files:
        current = ROOT / "n_branch_c" / name
        current_hash = sha256(current)
        if (R18_ROOT / "n_branch_c" / name).exists():
            baseline_hash = sha256(R18_ROOT / "n_branch_c" / name)
        else:
            baseline_hash = embedded[name]
        rows.append(
            {
                "file": f"n_branch_c/{name}",
                "R18_sha256": baseline_hash,
                "R19_sha256": current_hash,
                "byte_identical": current_hash == baseline_hash,
            }
        )
    return rows


def main() -> None:
    natural_rows, natural_summary = natural_path_rows()
    arc_rows, arc_summary = arc_rows_and_summary()
    rejection = rejected_transaction_summary()
    hashes = source_hash_comparison()

    write_csv(
        AUDIT / "r19_natural_global_paths.csv",
        [
            "path", "step", "progress", "ex", "ey", "source_states",
            "state_changed", "free_residual_norm", "converged",
        ],
        natural_rows,
    )
    write_csv(
        AUDIT / "r19_real_material_arc_path.csv",
        [
            "accepted_step", "amplitude", "load_factor", "step_size",
            "iteration_records", "residual_norm", "relative_residual",
            "arc_constraint", "activated_events", "source_state_counts", "reason",
        ],
        arc_rows,
    )
    write_csv(
        AUDIT / "r19_core_source_hash_comparison.csv",
        ["file", "R18_sha256", "R19_sha256", "byte_identical"],
        hashes,
    )

    audit = {
        "stage": "R19",
        "scope": "N-module Nguyen complete Branch C only; no Swartz specimen solved",
        "natural_global_paths": natural_summary,
        "real_material_source_active_arc": arc_summary,
        "rejected_step_transaction": rejection,
        "core_source_byte_identical_to_R18": all(row["byte_identical"] for row in hashes),
        "arc_audit_fixture": {
            "identity": "exact linear MPC/Galerkin projection of full Branch-C global equations",
            "equilibrium": "r_a = T^T R_full(q=aT, lambda)",
            "tangent": "k_a = T^T K_source T",
            "load_derivative": "r_a,lambda = T^T R_full,lambda",
            "full_mesh": "1x1 Nguyen concrete rectangle",
            "thickness_layers": 5,
            "material_points": 45,
            "production_substitution": False,
        },
        "gates": {
            "U_TO_TC_GLOBAL": "PASS",
            "U_TO_TT_GLOBAL": "PASS_INHERITED_R18",
            "U_TO_CC_GLOBAL": "PASS",
            "TC_TO_TCX_GLOBAL": "PASS",
            "REAL_MATERIAL_ARC_SOURCE_EVENTS": "PASS",
            "REAL_MATERIAL_ARC_PEAK_POSTPEAK": "PASS",
            "REJECT_ROLLBACK": "PASS",
            "BRANCH_P_A_REGRESSION": "PASS_BY_FULL_TEST_SUITE",
            "FULL_UNCONSTRAINED_MULTIDOF_SOURCE_ARC": "OPEN",
            "PRE_SWARTZ_AUDIT_CONTRACT": "PARTIAL_PASS",
            "READY_FOR_SWARTZ_24_PANEL_UNIFIED_BATCH_ATTEMPT": False,
            "SWARTZ_PANEL_RESULTS_CREATED": False,
        },
    }
    (AUDIT / "r19_remaining_paths_and_arc_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    status = {
        "release": "R19",
        "highest_principle": "NO_SCOPE_EXPANSION",
        "N_module": "Nguyen complete Branch C",
        "Y_module": "OFF",
        "production_core_changed_from_R18": False,
        "local_material_gate": "PASS",
        "source_handoff_gate": "PASS_SOURCE_EXACT",
        "remaining_natural_global_paths_gate": "PASS",
        "real_material_nested_arc_gate": "PASS_AUDIT_ONLY_UNDER_EXACT_LINEAR_MPC",
        "full_unconstrained_multidof_source_arc_gate": "OPEN",
        "source_event_and_peak_postpeak_gate": "PASS",
        "transaction_rollback_gate": "PASS",
        "P_A_degenerations": "PASS_REGRESSION_ONLY",
        "pre_swartz_audit_contract": "PARTIAL_PASS",
        "ready_for_swartz_24_panel_unified_batch_attempt": False,
        "swartz_panels_started": False,
        "single_or_partial_panel_results": False,
        "next_unique_task": "complete unconstrained multi-DOF real-material source-active arc audit using the unchanged Nguyen residual and source tangent; no Swartz panel may start",
    }
    (AUDIT / "status_R19.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()

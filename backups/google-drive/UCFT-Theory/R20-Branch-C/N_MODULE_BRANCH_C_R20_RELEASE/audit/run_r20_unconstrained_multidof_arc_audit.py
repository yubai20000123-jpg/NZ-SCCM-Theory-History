from __future__ import annotations

import csv
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from test_r20_unconstrained_multidof_arc import _run_path
from n_branch_c.source_path import source_state_counts


def main() -> None:
    model, boundary, accepted, rejected = _run_path()
    free = boundary.free_dofs(model.ndof)
    reference_norm = float(np.linalg.norm(model.reference_load))
    rows = []
    for index, step in enumerate(accepted, 1):
        residual_norm = float(np.linalg.norm(step.evaluation.residual[free]))
        rows.append({
            "accepted_step": index,
            "load_factor": step.load_factor,
            "step_size": step.step_size,
            "iterations": len(step.iterations),
            "activated_events": step.activated_events,
            "source_states": json.dumps(source_state_counts(step.evaluation), sort_keys=True),
            "residual_norm": residual_norm,
            "normalized_residual": residual_norm / max(abs(step.load_factor) * reference_norm, 1.0),
            "arc_constraint": step.iterations[-1].constraint,
        })
    csv_path = ROOT / "audit" / "r20_unconstrained_multidof_arc_path.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    loads = np.asarray([step.load_factor for step in accepted])
    peak_index = int(np.argmax(loads))
    summary = {
        "release": "R20",
        "model_identity": "direct BranchCGlobalModel; no Galerkin projection; no linear MPC",
        "global_ndof": model.ndof,
        "free_dof_count": int(free.size),
        "concrete_material_points": 45,
        "accepted_steps": len(accepted),
        "rejected_attempts": len(rejected),
        "rejection_reasons": [step.reason for step in rejected],
        "source_state_first": source_state_counts(accepted[0].evaluation),
        "source_state_last": source_state_counts(accepted[-1].evaluation),
        "activated_event_batches": int(sum(step.activated_events for step in accepted)),
        "peak_step": peak_index + 1,
        "peak_load_factor": float(loads[peak_index]),
        "postpeak_load_factor_1": float(loads[peak_index + 1]),
        "postpeak_load_factor_2": float(loads[peak_index + 2]),
        "max_residual_norm": max(row["residual_norm"] for row in rows),
        "max_normalized_residual": max(row["normalized_residual"] for row in rows),
        "max_arc_constraint_abs": max(abs(row["arc_constraint"]) for row in rows),
        "production_interpretation": "AUDIT_ONLY_NOT_SWARTZ",
    }
    (ROOT / "audit" / "r20_unconstrained_multidof_arc_audit.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

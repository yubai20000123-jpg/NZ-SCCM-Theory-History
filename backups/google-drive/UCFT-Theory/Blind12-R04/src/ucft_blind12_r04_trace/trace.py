"""Lossless R04 observation layer for the frozen R03 numerical algorithm.

This module performs no equilibrium update and supplies no value back to the
solver.  It only serializes states that the frozen R03 implementation has
already computed.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


def _plain(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.floating, np.integer, np.bool_)):
        return value.item()
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


class Jsonl:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.file = path.open("w", encoding="utf-8", newline="\n")
        self.count = 0

    def write(self, record: dict[str, Any]) -> None:
        self.file.write(json.dumps(_plain(record), ensure_ascii=False, separators=(",", ":")) + "\n")
        self.count += 1

    def close(self) -> None:
        self.file.flush()
        self.file.close()


class TraceRecorder:
    """Recorder attached to one anonymous-ID/discretization run."""

    def __init__(self, run_dir: Path, case_id: str, level_label: str, dof_labels: list[str]):
        self.run_dir = run_dir
        self.case_id = case_id
        self.level_label = level_label
        self.dof_labels = list(dof_labels)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.matrix_dir = self.run_dir / "MATRIX_SNAPSHOTS"
        self.material_dir = self.run_dir / "MATERIAL_STATE_SNAPSHOTS"
        self.matrix_dir.mkdir(exist_ok=True)
        self.material_dir.mkdir(exist_ok=True)
        self.step_attempts = Jsonl(self.run_dir / "STEP_ATTEMPTS.jsonl")
        self.accepted = Jsonl(self.run_dir / "ACCEPTED_PATH_POINTS.jsonl")
        self.rejected = Jsonl(self.run_dir / "REJECTED_PATH_ATTEMPTS.jsonl")
        self.newton = Jsonl(self.run_dir / "NEWTON_ITERATIONS.jsonl")
        self.lines = Jsonl(self.run_dir / "LINE_SEARCH_TRIALS.jsonl")
        self.material = Jsonl(self.run_dir / "MATERIAL_STATE_TRACE.jsonl")
        self.local = Jsonl(self.run_dir / "LOCAL_SUBPLATE_TRACE.jsonl")
        self.branch = Jsonl(self.run_dir / "BRANCH_CONTINUITY_TRACE.jsonl")
        self.peak = Jsonl(self.run_dir / "PEAK_REFINEMENT_TRACE.jsonl")
        self._context: dict[str, Any] = {}
        self._matrix_index: list[dict[str, Any]] = []
        self._assembly_serial = 0
        self._newton_call = 0
        self._attempt_serial = 0
        self._last_snapshot: dict[str, Any] | None = None

    def context(self, **values: Any) -> None:
        self._context = {
            "case_id": self.case_id,
            "discretization_level": self.level_label,
            **{k: _plain(v) for k, v in values.items()},
        }

    def start_newton(self, kind: str, **values: Any) -> int:
        self._newton_call += 1
        base = {
            k: v for k, v in self._context.items()
            if k not in {"stage", "newton_kind", "newton_call", "newton_iteration", "line_search_trial"}
        }
        self._context = {
            **base,
            "stage": "newton",
            "newton_kind": kind,
            "newton_call": self._newton_call,
            **{k: _plain(v) for k, v in values.items()},
        }
        return self._newton_call

    def start_attempt(self, **values: Any) -> int:
        self._attempt_serial += 1
        rec = {
            "case_id": self.case_id,
            "discretization_level": self.level_label,
            "attempt_serial": self._attempt_serial,
            "event": "START",
            **values,
        }
        self.step_attempts.write(rec)
        return self._attempt_serial

    def finish_attempt(self, attempt_serial: int, accepted: bool, **values: Any) -> None:
        rec = {
            "case_id": self.case_id,
            "discretization_level": self.level_label,
            "attempt_serial": attempt_serial,
            "event": "FINISH",
            "accepted": accepted,
            **values,
        }
        self.step_attempts.write(rec)
        if not accepted:
            self.rejected.write(rec)

    def snapshot(self, model: Any, q: np.ndarray, lam: float, assembly: Any, row_scale: np.ndarray) -> dict[str, Any]:
        """Persist one actual Jacobian-bearing R03 assembly."""
        self._assembly_serial += 1
        serial = self._assembly_serial
        stem = f"assembly_{serial:06d}"
        matrix_name = f"MATRIX_SNAPSHOTS/{stem}.npz"
        material_name = f"MATERIAL_STATE_SNAPSHOTS/{stem}.npz"
        k = np.asarray(assembly.jacobian, dtype=float)
        rs = np.asarray(row_scale, dtype=float)
        raw_sv = np.linalg.svd(k, compute_uv=False)
        scaled_sv = np.linalg.svd(k / rs[:, None], compute_uv=False)
        np.savez_compressed(
            self.run_dir / matrix_name,
            **{
                "R": np.asarray(assembly.residual, dtype=float),
                "K": k,
                "R_lambda": np.asarray(assembly.r_lambda, dtype=float),
                "q": np.asarray(q, dtype=float),
                "lambda": np.asarray(float(lam)),
                "row_scale": rs,
                "singular_values": raw_sv,
                "scaled_singular_values": scaled_sv,
                "dof_labels": np.asarray(self.dof_labels, dtype="U"),
            },
        )
        payload = dict(assembly.diagnostics.get("_trace_material", {}))
        if payload:
            np.savez_compressed(self.run_dir / material_name, **payload)
        else:
            np.savez_compressed(self.run_dir / material_name, empty=np.asarray([], dtype=float))
        rec = {
            **self._context,
            "assembly_serial": serial,
            "matrix_file": matrix_name,
            "material_state_file": material_name,
            "lambda": float(lam),
            "q": np.asarray(q, dtype=float),
            "residual_norm_inf": float(np.max(np.abs(assembly.residual))),
            "scaled_residual_norm_inf": float(np.max(np.abs(assembly.residual / rs))),
            "rank_raw": int(np.linalg.matrix_rank(k)),
            "condition_raw": float(raw_sv[0] / raw_sv[-1]) if raw_sv.size and raw_sv[-1] > 0 else float("inf"),
            "minimum_singular_value_raw": float(raw_sv[-1]) if raw_sv.size else 0.0,
            "rank_scaled": int(np.sum(scaled_sv > 1e-12 * scaled_sv[0])) if scaled_sv.size else 0,
            "condition_scaled": float(scaled_sv[0] / scaled_sv[-1]) if scaled_sv.size and scaled_sv[-1] > 0 else float("inf"),
            "minimum_singular_value_scaled": float(scaled_sv[-1]) if scaled_sv.size else 0.0,
            "material_valid": bool(assembly.valid),
            "material_state_semantics": "stateless_total_response_no_commit_history",
        }
        self._matrix_index.append(rec)
        self.material.write(rec)
        local_states = assembly.diagnostics.get("_trace_local", [])
        self.local.write({
            **self._context,
            "assembly_serial": serial,
            "lambda": float(lam),
            "states": local_states,
        })
        self._last_snapshot = rec
        return rec

    def record_newton(
        self,
        iteration: int,
        q: np.ndarray,
        lam: float,
        residual: np.ndarray,
        row_scale: np.ndarray,
        correction: np.ndarray,
        correction_lambda: float | None,
        diagnostic: Any,
        converged: bool,
        entered_line_search: bool,
        snapshot: dict[str, Any],
        constraint_residual: float | None = None,
    ) -> None:
        self.newton.write({
            **self._context,
            "newton_iteration": iteration,
            "lambda": float(lam),
            "q": q,
            "residual": residual,
            "scaled_residual": residual / row_scale,
            "residual_scaled_inf": float(np.max(np.abs(residual / row_scale))),
            "constraint_residual": constraint_residual,
            "jacobian_file": snapshot["matrix_file"],
            "load_derivative_file": snapshot["matrix_file"],
            "jacobian_rank": int(diagnostic.rank),
            "jacobian_condition": float(diagnostic.condition),
            "minimum_singular_value": float(diagnostic.minimum_singular_value),
            "newton_correction_q": correction,
            "newton_correction_lambda": correction_lambda,
            "correction_norm_2": float(np.linalg.norm(correction)),
            "least_squares": bool(diagnostic.least_squares),
            "entered_line_search": entered_line_search,
            "material_state_committed": False,
            "material_state_commit_reason": "stateless_total_response",
            "converged": converged,
        })

    def record_line(
        self,
        iteration: int,
        line_trial: int,
        alpha: float,
        direction_q: np.ndarray,
        direction_lambda: float | None,
        q_trial: np.ndarray,
        lambda_trial: float,
        residual: np.ndarray | None,
        residual_scaled_inf: float,
        valid: bool,
        accepted: bool,
        reason: str,
        snapshot: dict[str, Any] | None,
        constraint_residual: float | None = None,
    ) -> None:
        self.lines.write({
            **self._context,
            "newton_iteration": iteration,
            "line_search_trial": line_trial,
            "newton_direction_q": direction_q,
            "newton_direction_lambda": direction_lambda,
            "alpha": alpha,
            "trial_q": q_trial,
            "trial_lambda": lambda_trial,
            "trial_residual": residual,
            "trial_residual_scaled_inf": residual_scaled_inf,
            "constraint_residual": constraint_residual,
            "material_state_valid": valid,
            "accepted": accepted,
            "reason": reason,
            "matrix_file": None if snapshot is None else snapshot["matrix_file"],
        })

    def record_accepted(self, record: dict[str, Any]) -> None:
        self.accepted.write(record)

    def record_branch(self, record: dict[str, Any]) -> None:
        self.branch.write(record)

    def record_peak(self, record: dict[str, Any]) -> None:
        self.peak.write({
            "case_id": self.case_id,
            "discretization_level": self.level_label,
            **record,
        })

    def close(self) -> dict[str, Any]:
        for stream in (
            self.step_attempts, self.accepted, self.rejected, self.newton,
            self.lines, self.material, self.local, self.branch, self.peak,
        ):
            stream.close()
        fields = [
            "assembly_serial", "matrix_file", "material_state_file", "stage",
            "newton_kind", "newton_call", "branch", "path_step", "attempt_serial",
            "newton_iteration", "line_search_trial", "lambda",
            "residual_norm_inf", "scaled_residual_norm_inf", "rank_raw",
            "condition_raw", "minimum_singular_value_raw", "rank_scaled",
            "condition_scaled", "minimum_singular_value_scaled", "material_valid",
        ]
        with (self.run_dir / "MATRIX_INDEX.csv").open("w", encoding="utf-8-sig", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            wr.writeheader()
            for rec in self._matrix_index:
                wr.writerow(rec)
        return {
            "matrix_snapshots": self._assembly_serial,
            "step_attempt_records": self.step_attempts.count,
            "accepted_path_records": self.accepted.count,
            "rejected_attempt_records": self.rejected.count,
            "newton_iteration_records": self.newton.count,
            "line_search_records": self.lines.count,
            "material_state_records": self.material.count,
            "local_subplate_records": self.local.count,
            "branch_continuity_records": self.branch.count,
            "peak_refinement_records": self.peak.count,
        }

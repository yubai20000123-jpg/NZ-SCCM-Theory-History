from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import re
import shutil
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import scipy

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parent
R03 = WORKSPACE / "UCFT_L0_BLIND12_GPT_DIRECT_R03"
sys.path.insert(0, str(ROOT / "src"))

from ucft_blind12_r04_trace.model import CaseModel, Discretization
from ucft_blind12_r04_trace.solver import PathPoint, solve_path
from ucft_blind12_r04_trace.trace import TraceRecorder, sha256_file


def dump(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def parse_disc(tag: str) -> Discretization:
    m = re.fullmatch(r"L(\d+)_G(\d+)_C(\d+)x(\d+)x(\d+)_S(\d+)x(\d+)", tag)
    if not m:
        raise ValueError(f"unrecognized discretization tag: {tag}")
    lev, glob, cx, cy, cz, sx, sy = map(int, m.groups())
    if cx != cy:
        raise ValueError("R03 requires equal UHPC x/y orders")
    return Discretization(lev, glob, cx, cz, sx, sy)


def dof_labels(model: CaseModel) -> list[str]:
    l = model.layout
    labels: list[str] = []
    labels.extend(f"q_u[p={p},q={q}]" for p, q in l.pairs)
    labels.extend(f"q_v[p={p},q={q}]" for p, q in l.pairs[1:])
    labels.extend(f"eta[m={m},n={n}]" for m, n in l.modes)
    labels.extend(
        f"A_plus[subplate={j},width={model.shells[j]['b']:.16g},m={model.shells[j]['m']}]"
        for j in range(l.ap.stop-l.ap.start)
    )
    offset = l.ap.stop-l.ap.start
    labels.extend(
        f"A_minus[subplate={j},width={model.shells[offset+j]['b']:.16g},m={model.shells[offset+j]['m']}]"
        for j in range(l.am.stop-l.am.start)
    )
    if len(labels) != l.n:
        raise RuntimeError("DOF label count mismatch")
    return labels


def write_static_manifests(
    run_dir: Path,
    case_id: str,
    level_label: str,
    case: dict[str, Any],
    common: dict[str, Any],
    model: CaseModel,
    labels: list[str],
    baseline: dict[str, Any],
) -> None:
    dump(run_dir / "INPUT_SNAPSHOT.json", {
        "case_id": case_id,
        "anonymous": True,
        "case": case,
        "common": common,
        "units": {"length": "mm", "stress": "MPa", "force": "N"},
        "source_sha256": sha256_file(ROOT / "ANONYMOUS_INPUTS.json"),
    })
    dump(run_dir / "THEORY_AND_NUMERICAL_SETTINGS.json", {
        "theory": {
            "kinematics": "initial-reference incremental von Karman",
            "UHPC": "implicit-Poisson spectral plane stress",
            "steel": "ideal elastoplastic total response",
            "local_rows": "continuous Galerkin residual",
            "PBL_independent_force_term": False,
            "PBL_explicit_spring_energy": False,
        },
        "solver": {
            "initial_load_step": 5e-5,
            "minimum_load_step": 1e-7,
            "maximum_load_step": 2e-4,
            "growth": 1.45,
            "reduction": 0.5,
            "newton_tolerance": 2e-8,
            "newton_max_iterations": 40,
            "svd_rcond": 1e-12,
            "line_search": [2.0**(-j) for j in range(18)],
            "maximum_lambda": 0.006,
            "maximum_steps": 180,
            "arc_q_scale_mm": 1.0,
            "arc_lambda_scale": 2e-4,
            "arc_radius_initial": 0.8,
            "arc_radius_minimum": 0.05,
            "arc_radius_maximum": 2.0,
            "energy_derivative_step": 1e-8,
            "energy_line_integration_order": 256,
        },
        "discretization": model.disc.__dict__,
        "r03_baseline_summary": baseline,
    })
    l = model.layout
    dump(run_dir / "DOF_LAYOUT.json", {
        "n": l.n,
        "groups": {
            "q_u": [l.u.start, l.u.stop],
            "q_v": [l.v.start, l.v.stop],
            "eta": [l.eta.start, l.eta.stop],
            "A_plus": [l.ap.start, l.ap.stop],
            "A_minus": [l.am.start, l.am.stop],
        },
        "inplane_pairs": l.pairs,
        "global_modes": l.modes,
        "residual_row_order": labels,
        "jacobian_columns": labels,
    })
    with (run_dir / "DOF_LABELS.csv").open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["zero_based_index", "label", "residual_row_label"])
        for i, label in enumerate(labels):
            wr.writerow([i, label, label])
    uhpc_count = int(model.cx.size * model.cz.size)
    shell_counts = [int(sh["x"].size) for sh in model.shells]
    dump(run_dir / "INTEGRATION_MANIFEST.json", {
        "UHPC": {
            "rule": "tensor-product Gauss-Legendre",
            "x_order": model.disc.uhpc_xy,
            "y_order": model.disc.uhpc_xy,
            "z_order": model.disc.uhpc_z,
            "points": uhpc_count,
        },
        "shell": {
            "rule": "each local halfwave segmented; tensor-product Gauss-Legendre",
            "x_per_halfwave": model.disc.shell_x_per_wave,
            "y_order": model.disc.shell_y,
            "subplate_points": shell_counts,
            "total_points": sum(shell_counts),
        },
        "total_material_points": uhpc_count + sum(shell_counts),
    })
    with (run_dir / "INTEGRATION_POINTS_SUMMARY.csv").open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["region", "side", "subplate", "points", "x_min", "x_max", "y_min", "y_max", "z"])
        wr.writerow(["UHPC", "", "", uhpc_count, float(model.cx.min()), float(model.cx.max()),
                     float(model.cy.min()), float(model.cy.max()), "through-thickness-rule"])
        for sh in model.shells:
            wr.writerow(["steel_shell", sh["side"], sh["local_index"], sh["x"].size,
                         float(sh["x"].min()), float(sh["x"].max()), float(sh["y"].min()),
                         float(sh["y"].max()), sh["z"]])
    dump(run_dir / "RUN_MANIFEST.json", {
        "case_id": case_id,
        "level": level_label,
        "discretization": model.disc.tag,
        "trace_directory": str(run_dir.relative_to(ROOT)),
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "frozen_source_sha256": {
            p.name: sha256_file(p) for p in sorted((ROOT / "SOURCE_SNAPSHOT_R04").iterdir()) if p.is_file()
        },
        "trace_source_sha256_at_start": {
            p.name: sha256_file(p)
            for p in sorted((ROOT / "src" / "ucft_blind12_r04_trace").iterdir())
            if p.is_file() and p.suffix == ".py"
        },
    })


def accepted_state(model: CaseModel, point: PathPoint, labels: list[str]) -> dict[str, Any]:
    a = model.assemble(point.q, point.lam, True)
    h = 1e-8
    ne = (model.energy(point.q, point.lam+h)-model.energy(point.q, point.lam-h))/(2*h)/model.ac
    mat = a.diagnostics["_trace_material"]
    ce = mat["uhpc_strain"]
    em = np.empty((ce.shape[0], 2, 2))
    em[:, 0, 0], em[:, 1, 1] = ce[:, 0], ce[:, 1]
    em[:, 0, 1] = em[:, 1, 0] = 0.5*ce[:, 2]
    principal = np.linalg.eigvalsh(em)
    shell_stress = mat["shell_stress"]
    local = a.diagnostics["_trace_local"]
    return {
        "case_id": model.case_id,
        "branch_id": point.branch,
        "path_step": point.step,
        "control": point.control,
        "lambda": point.lam,
        "q": point.q,
        "dof_labels": labels,
        "UHPC_force_N": a.force_parts[0],
        "upper_shell_force_N": a.force_parts[1],
        "lower_shell_force_N": a.force_parts[2],
        "total_force_N": a.force,
        "energy_reaction_N": ne,
        "force_energy_closure_error_N": abs(ne-a.force),
        "UHPC_principal_strain_min": float(principal.min()),
        "UHPC_principal_strain_max": float(principal.max()),
        "upper_shell_max_abs_stress_MPa": float(np.max(np.abs(
            shell_stress[mat["shell_side"] == 1]
        ))),
        "lower_shell_max_abs_stress_MPa": float(np.max(np.abs(
            shell_stress[mat["shell_side"] == -1]
        ))),
        "shell_yielded_point_fraction": float(np.mean(mat["shell_yielded"])),
        "local_subplates": local,
        "residual": a.residual,
        "residual_scaled_inf": point.residual_scaled_inf,
        "jacobian_minimum_singular_value": point.minimum_singular_value,
        "step_size": point.step_size,
        "newton_iterations": point.iterations,
        "line_search_count_at_step": None,
        "path_control_type": point.control,
        "path_location_label": "unclassified_until_peak_indexing",
        "material_state_committed": False,
        "material_state_commit_reason": "stateless_total_response",
    }


def center_global_deflection(model: CaseModel, q: np.ndarray) -> float:
    value = float(model.case["eta0"])
    for j, (m, n) in enumerate(model.layout.modes):
        value += float(q[model.layout.eta.start+j] * np.sin(m*np.pi/2) * np.sin(n*np.pi/2))
    return value


def branch_continuity(model: CaseModel, points: list[PathPoint], recorder: TraceRecorder) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    eta11_idx = model.layout.eta.start + model.layout.modes.index((1, 1))
    for j in range(1, len(points)):
        prev, cur = points[j-1], points[j]
        dq = cur.q-prev.q
        scaled = dq / 1.0
        pred = None if j < 2 else points[j-1].q + (points[j-1].q-points[j-2].q)
        d_pred = None if pred is None else float(np.linalg.norm(cur.q-pred))
        d_prev = float(np.linalg.norm(dq))
        e0, e1 = prev.q[model.layout.eta], cur.q[model.layout.eta]
        den = float(np.linalg.norm(e0)*np.linalg.norm(e1))
        corr = 1.0 if den == 0.0 and np.linalg.norm(e0-e1) == 0.0 else (
            None if den == 0.0 else float(e0@e1/den)
        )
        c0, c1 = center_global_deflection(model, prev.q), center_global_deflection(model, cur.q)
        tags: list[str] = []
        if abs(float(dq[eta11_idx])) > 1.0:
            tags.append("LARGE_STATE_JUMP")
        if c0*c1 < 0.0:
            tags.append("TOTAL_DEFLECTION_SIGN_CHANGE")
        if d_pred is not None and d_pred > 2.0*max(d_prev, 1e-12):
            tags.append("POSSIBLE_ROOT_SWITCH")
        if corr is not None and corr < 0.0:
            tags.append("POSSIBLE_BRANCH_SWITCH")
        if not tags:
            tags.append("CONTINUOUS")
        rec = {
            "branch_id": cur.branch,
            "from_path_step": prev.step,
            "to_path_step": cur.step,
            "delta_q_norm_2": d_prev,
            "delta_q_scaled_norm_2": float(np.linalg.norm(scaled)),
            "delta_eta_11_mm": float(dq[eta11_idx]),
            "total_global_center_deflection_previous_mm": c0,
            "total_global_center_deflection_current_mm": c1,
            "maximum_local_amplitude_change_mm": float(np.max(np.abs(dq[
                np.r_[np.arange(model.layout.ap.start, model.layout.ap.stop),
                      np.arange(model.layout.am.start, model.layout.am.stop)]
            ]))),
            "distance_current_to_predictor": d_pred,
            "distance_current_to_previous": d_prev,
            "total_global_deflection_crosses_zero": bool(c0*c1 < 0.0),
            "global_mode_correlation": corr,
            "diagnostic_tags": tags,
        }
        recorder.record_branch(rec)
        records.append(rec)
    return records


def reproduce_compare(
    model: CaseModel,
    result: Any,
    baseline: dict[str, Any],
    formal_peak: dict[str, Any] | None,
) -> dict[str, Any]:
    got = result.summary()
    rel_n = abs(got["Nu_N"]-baseline["Nu_N"])/max(abs(baseline["Nu_N"]), 1.0)
    rel_l = abs(got["lambda_u"]-baseline["lambda_u"])/max(abs(baseline["lambda_u"]), 1e-8)
    fields = {
        "Nu_relative": rel_n,
        "lambda_relative": rel_l,
        "peak_branch_equal": got["peak_branch"] == baseline["peak_branch"],
        "accepted_points_equal": got["accepted_points"] == baseline["accepted_points"],
        "rejected_steps_equal": got["rejected_steps"] == baseline["rejected_steps"],
        "newton_iterations_equal": got["newton_iterations"] == baseline["newton_iterations"],
        "line_search_trials_equal": got["line_search_trials"] == baseline["line_search_trials"],
        "line_search_rejections_equal": got["line_search_rejections"] == baseline["line_search_rejections"],
    }
    if formal_peak is not None:
        _, peak = result.peak()
        fields.update({
            "force_parts_max_abs_difference_N": float(np.max(np.abs(
                np.asarray([peak.force_c, peak.force_upper, peak.force_lower]) -
                np.asarray(formal_peak["force_parts_N"])
            ))),
            "peak_q_max_abs_difference": float(np.max(np.abs(
                peak.q-np.asarray(formal_peak["q"])
            ))),
            "formal_peak_full_state_comparable": True,
        })
    else:
        fields.update({
            "force_parts_max_abs_difference_N": None,
            "peak_q_max_abs_difference": None,
            "formal_peak_full_state_comparable": False,
            "not_comparable_reason": "R03 retained full force parts and q only for the accepted formal run",
        })
    core = (
        rel_n <= 1e-9 and rel_l <= 1e-9
        and all(fields[k] for k in (
            "peak_branch_equal", "accepted_points_equal", "rejected_steps_equal",
            "newton_iterations_equal", "line_search_trials_equal",
            "line_search_rejections_equal",
        ))
    )
    full = core and (
        formal_peak is None or (
            fields["force_parts_max_abs_difference_N"] <= 1e-8
            and fields["peak_q_max_abs_difference"] <= 1e-12
        )
    )
    return {
        "status": "PASS" if full else "REPRODUCTION_MISMATCH",
        "core_pass": core,
        "full_formal_state_pass": full if formal_peak is not None else None,
        "r03": baseline,
        "r04": got,
        "differences": fields,
    }


def label_path_locations(records: list[dict[str, Any]]) -> None:
    if not records:
        return
    forces = [r["total_force_N"] for r in records]
    im = int(np.argmax(forces))
    for j, r in enumerate(records):
        r["path_location_label"] = (
            "peak" if j == im else
            "peak_bracket" if abs(j-im) == 1 else
            "prepeak" if j < im else
            "postpeak"
        )


def sha_manifest(directory: Path) -> None:
    rows = []
    for p in sorted(directory.rglob("*")):
        if p.is_file() and p.name != "SHA256SUMS.txt":
            rows.append(f"{sha256_file(p)}  {p.relative_to(directory).as_posix()}")
    (directory / "SHA256SUMS.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")


def run_one(case_id: str, level: dict[str, Any], data: dict[str, Any]) -> dict[str, Any]:
    label, tag = level["label"], level["tag"]
    run_dir = ROOT / "results_full_trace" / case_id / label
    if run_dir.exists():
        shutil.rmtree(run_dir)
    disc = parse_disc(tag)
    model = CaseModel(case_id, data["cases"][case_id], data["common"], disc)
    model.trace_capture = True
    labels = dof_labels(model)
    write_static_manifests(
        run_dir, case_id, label, data["cases"][case_id], data["common"],
        model, labels, level,
    )
    recorder = TraceRecorder(run_dir, case_id, label, labels)
    model.trace = recorder
    started = time.time()
    result = solve_path(model)
    elapsed = time.time()-started
    accepted_records: list[dict[str, Any]] = []
    for branch_name, points in result.branches.items():
        for point in points:
            accepted_records.append(accepted_state(model, point, labels))
        branch_continuity(model, points, recorder)
    label_path_locations(accepted_records)
    for record in accepted_records:
        recorder.record_accepted(record)
    trace_counts = recorder.close()
    formal_peak_path = R03 / "results" / case_id / "peak_state.json"
    formal_peak = None
    if tag == json.loads(formal_peak_path.read_text(encoding="utf-8"))["discretization"]:
        formal_peak = json.loads(formal_peak_path.read_text(encoding="utf-8"))
    reproduction = reproduce_compare(model, result, level, formal_peak)
    full = {
        "summary": result.summary(),
        "metadata": result.metadata,
        "bifurcations": result.bifurcations,
        "failures": result.failures,
        "branches": {
            name: [p.jsonable(True) for p in points]
            for name, points in result.branches.items()
        },
        "elapsed_seconds_trace_run": elapsed,
        "trace_counts": trace_counts,
        "reproduction": reproduction,
    }
    dump(run_dir / "PATH_SUMMARY.json", full)
    dump(run_dir / "REPRODUCTION_CHECK.json", reproduction)
    sha_manifest(run_dir)
    return {
        "case_id": case_id,
        "label": label,
        "tag": tag,
        "elapsed_seconds": elapsed,
        "trace_counts": trace_counts,
        "reproduction_status": reproduction["status"],
        **result.summary(),
    }


def make_m0_alias(case_id: str, convergence: dict[str, Any]) -> None:
    accepted_tag = convergence["runs"][-1]["tag"]
    for run in convergence["runs"]:
        if run["tag"].startswith("L2_G2_") and run["tag"].split("_C", 1)[1] == accepted_tag.split("_C", 1)[1]:
            target = run["label"]
            break
    else:
        raise RuntimeError(f"cannot resolve M0 cache alias for {case_id}")
    alias_dir = ROOT / "results_full_trace" / case_id / "M0"
    alias_dir.mkdir(parents=True, exist_ok=True)
    dump(alias_dir / "RUN_ALIAS.json", {
        "case_id": case_id,
        "level": "M0",
        "canonical_level": target,
        "reason": "R03 run_formal.py reused the accepted-Q L2/G2 run from its in-memory cache; M0 was not a second numerical solve",
        "canonical_relative_path": f"../{target}",
    })
    sha_manifest(alias_dir)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", action="append")
    ap.add_argument("--level", action="append")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()
    data = json.loads((ROOT / "ANONYMOUS_INPUTS.json").read_text(encoding="utf-8"))
    summaries = []
    for case_id in data["formal_order"]:
        if args.case and case_id not in args.case:
            continue
        conv = json.loads((R03 / "results" / case_id / "convergence.json").read_text(encoding="utf-8"))
        for level in conv["runs"]:
            if args.level and level["label"] not in args.level:
                continue
            prior_path = ROOT / "results_full_trace" / case_id / level["label"] / "PATH_SUMMARY.json"
            if args.resume and prior_path.exists():
                prior = json.loads(prior_path.read_text(encoding="utf-8"))
                rec = {
                    "case_id": case_id,
                    "label": level["label"],
                    "tag": level["tag"],
                    "elapsed_seconds": prior["elapsed_seconds_trace_run"],
                    "trace_counts": prior["trace_counts"],
                    "reproduction_status": prior["reproduction"]["status"],
                    **prior["summary"],
                    "resumed_existing_complete_run": True,
                }
            else:
                rec = run_one(case_id, level, data)
            summaries.append(rec)
            print(json.dumps(rec, ensure_ascii=False), flush=True)
        if not args.level:
            make_m0_alias(case_id, conv)
    dump(ROOT / "R04_RUN_SUMMARY.json", summaries)
    print(json.dumps({
        "runs_completed": len(summaries),
        "reproduction_pass": sum(x["reproduction_status"] == "PASS" for x in summaries),
    }, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()

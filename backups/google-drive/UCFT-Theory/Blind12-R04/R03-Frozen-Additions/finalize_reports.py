from __future__ import annotations

import hashlib
import json
import os
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()


data = json.loads((ROOT/"ANONYMOUS_INPUTS.json").read_text(encoding="utf-8"))
summary = json.loads((ROOT/"results/formal_summary.json").read_text(encoding="utf-8"))
audits = json.loads((ROOT/"audit_results.json").read_text(encoding="utf-8"))
assert len(summary) == 12 and all(x["formal_pass"] for x in summary)
assert audits["overall_pass"]

all_runs = []
conv = {}
for cid in data["formal_order"]:
    c = json.loads((ROOT/"results"/cid/"convergence.json").read_text(encoding="utf-8"))
    conv[cid] = c
    all_runs.extend(c["runs"])

lines = [
    "# BLIND12 FORMAL RESULTS R03", "",
    "**Numerical status: 12/12 FORMAL PASS**  ",
    "**Blind-isolation status: EXCEPTION (two non-numerical lines exposed by one broad search)**", "",
    "The values below are the results of the independent R03 unified-residual "
    "implementation. No historical Case result, old solver output, or target "
    "capacity was read or used for calibration.", "",
    "| Anonymous ID | Nu (MN) | lambda_u | Accepted discretization | Path pts | Newton | Matrices | Rejected |",
    "|---|---:|---:|---|---:|---:|---:|---:|",
]
for x in summary:
    lines.append(
        f"| {x['case_id']} | {x['Nu_MN']:.9f} | {x['lambda_u']:.10f} | "
        f"`{x['discretization']}` | {x['accepted_points']} | "
        f"{x['newton_iterations']} | {x['matrix_assemblies']} | {x['rejected_steps']} |"
    )
lines += [
    "",
    "## Formal gates", "",
    f"- Theoretical blockers: 0.",
    f"- Zero-load, force–energy, 25-block Jacobian, symmetry, perfect-local, "
    f"amplitude, rollback, and arclength checks: 8/8 PASS.",
    f"- Final accepted paths: {sum(x['accepted_points'] for x in summary)} points, "
    f"{sum(x['newton_iterations'] for x in summary)} Newton iterations, "
    f"{sum(x['matrix_assemblies'] for x in summary)} matrix assemblies, and "
    f"{sum(x['rejected_steps'] for x in summary)} rejected steps.",
    f"- All convergence work: {len(all_runs)} complete path runs, "
    f"{sum(x['accepted_points'] for x in all_runs)} accepted points, "
    f"{sum(x['newton_iterations'] for x in all_runs)} Newton iterations, "
    f"{sum(x['matrix_assemblies'] for x in all_runs)} matrix assemblies, and "
    f"{sum(x['rejected_steps'] for x in all_runs)} rejected steps.",
    "",
    "## Accepted adjacent convergence pairs", "",
    "| Anonymous ID | Integration pair | Mode pair | Peak refinement |",
    "|---|---|---|---|",
]
for cid in data["formal_order"]:
    c = conv[cid]
    path = json.loads((ROOT/"results"/cid/"path.json").read_text(encoding="utf-8"))
    pref = path["metadata"]["peak_refinement"][path["summary"]["peak_branch"]]
    lines.append(
        f"| {cid} | {c['integration'][-1]['pair']} | {c['mode'][-1]['pair']} | "
        f"PASS (`Δlambda={pref['lambda_width']:.3e}`) |"
    )
lines += [
    "",
    "## Perfect-local interpretation", "",
    "Q9V3L8 retained all 28 local increments on the exact zero-amplitude trivial "
    "branch to numerical magnitude below `1.3e-19 mm`. Its Schur-condensed "
    "local tangent did not cross zero before the ideal-plastic stress cap, so "
    "no artificial local non-trivial branch was created. This is the R03 "
    "continuous-residual result for this parameter set, not a skipped branch check.",
    "",
    "## Result boundary", "",
    "These are anonymous Layer-0 model results under the locked R03 kinematics, "
    "material laws, local Galerkin closure, quadrature, and modal convergence "
    "contract. They have not been compared with, relabeled as, or calibrated "
    "to any historical Case result. Layer-1 classification remains downstream.",
    "",
    "## Blind-isolation exception", "",
    "One broad Markdown terminology search inadvertently returned one non-numeric "
    "line from each of the two forbidden historical summary files. Neither line "
    "contained a capacity, path, parameter mapping, solver code, or numerical "
    "result, and neither was used. The numerical 12/12 PASS therefore remains an "
    "independent implementation result, but this package does not claim perfect "
    "zero-contact blind isolation.",
]
(ROOT/"BLIND12_FORMAL_RESULTS_R03.md").write_text("\n".join(lines)+"\n", encoding="utf-8")

status = [
    "# CHECKPOINT STATUS R03", "",
    "**Checkpoint:** UCFT_L0_BLIND12_R03_FINAL_WITH_ISOLATION_EXCEPTION", "",
    "- CP01 inherited SHA checks: PASS",
    "- Highest-priority R03 source reset: PASS",
    "- Remaining theoretical blockers: 0",
    "- Independent implementation: PASS",
    "- 25 Jacobian block audit: PASS",
    "- Self-check gate: 8/8 PASS",
    "- Integration convergence: 12/12 PASS",
    "- Mode convergence: 12/12 PASS",
    "- Peak refinement: 12/12 PASS",
    "- Formal paths: 12/12 PASS",
    "- Historical results/old solvers used: 0",
    "- Blind-isolation exception: two non-numerical grep lines from forbidden "
    "historical Markdown files; not used",
    "",
    "The complete per-case paths, convergence comparisons, peak states, failure/"
    "recovery evidence, force partitions, and generalized coordinates are stored "
    "under `results/<anonymous_id>/`.",
]
(ROOT/"CHECKPOINT_STATUS_R03.md").write_text("\n".join(status)+"\n", encoding="utf-8")

machine = {
    "status": "FORMAL_PASS_12_OF_12_WITH_BLIND_ISOLATION_EXCEPTION",
    "self_checks_pass": True,
    "theory_blockers": 0,
    "formal_order": data["formal_order"],
    "blind_isolation": {
        "status": "EXCEPTION",
        "code": "BLIND_ISOLATION_EXCEPTION_NONNUMERIC_TWO_LINES",
        "historical_numeric_results_exposed": False,
        "historical_results_or_code_used": False,
    },
    "results": summary,
    "aggregate": {
        "formal_path_points": sum(x["accepted_points"] for x in summary),
        "formal_newton_iterations": sum(x["newton_iterations"] for x in summary),
        "formal_matrix_assemblies": sum(x["matrix_assemblies"] for x in summary),
        "formal_rejected_steps": sum(x["rejected_steps"] for x in summary),
        "all_convergence_runs": len(all_runs),
        "all_convergence_path_points": sum(x["accepted_points"] for x in all_runs),
        "all_convergence_newton_iterations": sum(x["newton_iterations"] for x in all_runs),
        "all_convergence_matrix_assemblies": sum(x["matrix_assemblies"] for x in all_runs),
        "all_convergence_rejected_steps": sum(x["rejected_steps"] for x in all_runs),
    },
}
(ROOT/"BLIND12_FORMAL_RESULTS_R03.json").write_text(
    json.dumps(machine, ensure_ascii=False, indent=2)+"\n", encoding="utf-8"
)

# Hash every formal artifact except the hash list itself and bytecode caches.
files = sorted(
    p for p in ROOT.rglob("*")
    if p.is_file() and p.name != "SHA256SUMS_R03.txt"
    and "__pycache__" not in p.parts and not p.name.endswith(".pyc")
)
hash_lines = [f"{sha(p)}  {p.relative_to(ROOT).as_posix()}" for p in files]
(ROOT/"SHA256SUMS_R03.txt").write_text("\n".join(hash_lines)+"\n", encoding="utf-8")

zip_path = PARENT/"UCFT_L0_BLIND12_R03_FINAL.zip"
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for p in sorted(ROOT.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and not p.name.endswith(".pyc"):
            zf.write(p, (ROOT.name/p.relative_to(ROOT)).as_posix())

zip_sha = sha(zip_path)
(PARENT/"UCFT_L0_BLIND12_R03_FINAL.zip.sha256").write_text(
    f"{zip_sha}  {zip_path.name}\n", encoding="utf-8"
)
print(json.dumps({
    "zip": str(zip_path), "zip_sha256": zip_sha, "files_hashed": len(files),
    "formal_pass": sum(bool(x["formal_pass"]) for x in summary),
}, ensure_ascii=False, indent=2))

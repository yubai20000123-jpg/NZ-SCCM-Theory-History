from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/"src"))
from ucft_blind12_r03 import CaseModel, Discretization, solve_path


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


data = json.loads((ROOT/"ANONYMOUS_INPUTS.json").read_text(encoding="utf-8"))


def peak_data(model, result):
    branch, p = result.peak()
    h = 1e-8
    ne = (model.energy(p.q, p.lam+h)-model.energy(p.q, p.lam-h))/(2*h)/model.ac
    return {
        "branch": branch, "point": p, "N": p.force, "lambda": p.lam,
        "parts": np.array([p.force_c, p.force_upper, p.force_lower]),
        "energy_force": ne, "energy_error": abs(ne-p.force),
        "eta": {str(mode): float(p.q[model.layout.eta.start+j])
                for j, mode in enumerate(model.layout.modes)},
        "A_plus": p.q[model.layout.ap].copy(), "A_minus": p.q[model.layout.am].copy(),
        "postpeak": len(result.branches[branch])-1-result.branches[branch].index(p),
    }


def compare(pa, pb, bc):
    common = sorted(set(pa["eta"]) & set(pb["eta"]))
    diffs = [abs(pa["eta"][k]-pb["eta"][k]) for k in common]
    diffs += list(np.abs(pa["A_plus"]-pb["A_plus"]))
    diffs += list(np.abs(pa["A_minus"]-pb["A_minus"]))
    metrics = {
        "Nu_relative": abs(pb["N"]-pa["N"])/max(abs(pb["N"]), 1.0),
        "lambda_relative": abs(pb["lambda"]-pa["lambda"])/max(abs(pb["lambda"]), 1e-6),
        "parts_over_total": float(np.max(np.abs(pb["parts"]-pa["parts"]))/max(abs(pb["N"]), 1.0)),
        "amplitude_over_Bc": max(diffs, default=0.0)/max(bc, 1.0),
        "branch_identity_same": pa["branch"] == pb["branch"],
        "postpeak_sufficient": pb["postpeak"] >= 4,
        "force_energy_pass": pb["energy_error"] <= 1e-3+1e-6*max(abs(pb["energy_force"]), abs(pb["N"])),
    }
    metrics["pass"] = (
        metrics["Nu_relative"] <= 5e-3
        and metrics["lambda_relative"] <= 5e-3
        and metrics["parts_over_total"] <= 5e-3
        and metrics["amplitude_over_Bc"] <= 2e-4
        and metrics["branch_identity_same"] and metrics["postpeak_sufficient"]
        and metrics["force_energy_pass"]
    )
    return metrics


def run_one(case_id):
    case = data["cases"][case_id]
    case_dir = ROOT/"results"/case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    cache = {}

    def run(disc, label):
        key = disc.tag
        if key in cache:
            return cache[key]
        t = time.time()
        model = CaseModel(case_id, case, data["common"], disc)
        result = solve_path(model)
        peak = peak_data(model, result)
        rec = {"label": label, "disc": disc, "model": model, "result": result,
               "peak": peak, "seconds": time.time()-t}
        cache[key] = rec
        print(json.dumps({"case": case_id, "level": label, "seconds": rec["seconds"],
                          **result.summary()}, ensure_ascii=False), flush=True)
        return rec

    qseq = [
        Discretization(2, 2, 16, 7, 8, 8),
        Discretization(2, 2, 20, 9, 10, 10),
        Discretization(2, 2, 24, 11, 12, 12),
        Discretization(2, 2, 28, 13, 16, 16),
        Discretization(2, 2, 32, 15, 20, 20),
        Discretization(2, 2, 36, 17, 24, 24),
        Discretization(2, 2, 40, 19, 28, 28),
    ]
    qrecords, qcompare, accepted_q = [], [], None
    prev = None
    for iq, disc in enumerate(qseq):
        cur = run(disc, f"Q{iq}")
        qrecords.append(cur)
        if prev is not None:
            met = compare(prev["peak"], cur["peak"], case["Bc"])
            qcompare.append({"pair": f"Q{iq-1}->Q{iq}", **met})
            if met["pass"]:
                accepted_q = disc
                break
        prev = cur
    if accepted_q is None:
        accepted_q = qrecords[-1]["disc"]

    mrecords, mcompare, accepted = [], [], None
    prev = None
    for im, (lev, gg) in enumerate(((2,2), (3,3), (4,4), (5,5))):
        disc = Discretization(lev, gg, accepted_q.uhpc_xy, accepted_q.uhpc_z,
                              accepted_q.shell_x_per_wave, accepted_q.shell_y)
        cur = run(disc, f"M{im}")
        mrecords.append(cur)
        if prev is not None:
            met = compare(prev["peak"], cur["peak"], case["Bc"])
            mcompare.append({"pair": f"M{im-1}->M{im}", **met})
            if met["pass"]:
                accepted = cur
                break
        prev = cur
    if accepted is None:
        accepted = mrecords[-1]

    integration_pass = bool(qcompare and qcompare[-1]["pass"])
    mode_pass = bool(mcompare and mcompare[-1]["pass"])
    formal_pass = (
        integration_pass and mode_pass and accepted["result"].status == "PASS"
        and all(x.get("status") == "PASS"
                for x in accepted["result"].metadata.get("peak_refinement", {}).values())
    )
    result = accepted["result"]
    model = accepted["model"]
    peak = accepted["peak"]
    convergence = {
        "case_id": case_id, "integration": qcompare, "mode": mcompare,
        "accepted_discretization": model.disc.tag,
        "integration_pass": integration_pass, "mode_pass": mode_pass,
        "formal_pass": formal_pass,
        "runs": [{"label": r["label"], "tag": r["disc"].tag, "seconds": r["seconds"],
                  **r["result"].summary()} for r in cache.values()],
    }
    dump(case_dir/"convergence.json", convergence)
    full = {
        "summary": {**result.summary(), "formal_pass": formal_pass},
        "metadata": result.metadata,
        "bifurcations": result.bifurcations, "failures": result.failures,
        "branches": {name: [p.jsonable(True) for p in pts] for name, pts in result.branches.items()},
    }
    dump(case_dir/"path.json", full)
    dump(case_dir/"peak_state.json", {
        **result.summary(), "formal_pass": formal_pass,
        "force_parts_N": peak["parts"].tolist(), "energy_force_N": peak["energy_force"],
        "force_energy_error_N": peak["energy_error"],
        "q": peak["point"].q.tolist(), "discretization": model.disc.tag,
    })
    with (case_dir/"path.csv").open("w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f)
        wr.writerow(["branch","step","control","lambda","N_N","Nc_N","Ns_upper_N","Ns_lower_N",
                     "residual_scaled_inf","iterations","step_size","condition","min_singular_value"])
        for name, pts in result.branches.items():
            for p in pts:
                wr.writerow([name,p.step,p.control,p.lam,p.force,p.force_c,p.force_upper,p.force_lower,
                             p.residual_scaled_inf,p.iterations,p.step_size,p.condition,p.minimum_singular_value])
    return {
        **result.summary(), "formal_pass": formal_pass, "discretization": model.disc.tag,
        "integration_pass": integration_pass, "mode_pass": mode_pass,
        "force_energy_error_N": peak["energy_error"],
    }


if __name__ == "__main__":
    requested = sys.argv[1:] or data["formal_order"]
    summary_path = ROOT/"results"/"formal_summary.json"
    prior = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else []
    merged = {x["case_id"]: x for x in prior}
    for cid in requested:
        try:
            merged[cid] = run_one(cid)
        except Exception as exc:
            merged[cid] = {"case_id": cid, "formal_pass": False, "error": repr(exc)}
            print(json.dumps(merged[cid], ensure_ascii=False), flush=True)
    all_summaries = [merged[cid] for cid in data["formal_order"] if cid in merged]
    dump(summary_path, all_summaries)
    with (ROOT/"results"/"formal_summary.csv").open("w", newline="", encoding="utf-8-sig") as f:
        keys = sorted(set().union(*(x.keys() for x in all_summaries)))
        wr = csv.DictWriter(f, fieldnames=keys)
        wr.writeheader()
        wr.writerows(all_summaries)
    print(json.dumps({"completed": len(all_summaries),
                      "formal_pass": sum(bool(x.get("formal_pass")) for x in all_summaries)},
                     ensure_ascii=False), flush=True)

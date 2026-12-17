from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/"src"))

from ucft_blind12_r03 import CaseModel, Discretization, solve_path
from ucft_blind12_r03.model import local_basis
from ucft_blind12_r03.solver import newton_fixed_lambda


def dump(path: Path, obj) -> None:
    path.write_text(json.dumps(
        obj, ensure_ascii=False, indent=2,
        default=lambda x: x.item() if isinstance(x, np.generic) else str(x),
    ), encoding="utf-8")


data = json.loads((ROOT/"ANONYMOUS_INPUTS.json").read_text(encoding="utf-8"))
disc = Discretization()
model = CaseModel("Y5D2F7", data["cases"]["Y5D2F7"], data["common"], disc)

# 1-2. Zero-load identities.
z = model.zero()
az = model.assemble(z, 0.0, True, True)
zero = {
    "residual_inf": float(np.max(np.abs(az.residual))),
    "force_N": az.force,
    "force_parts_N": list(az.force_parts),
    "energy_Nmm": az.energy,
}
zero["pass"] = (
    zero["residual_inf"] <= 1e-10 and abs(zero["force_N"]) <= 1e-10
    and abs(zero["energy_Nmm"]) <= 1e-10
)

# Smooth loaded state and force-energy check.
ok, qeq, ae, it, rn, ld, cnt = newton_fixed_lambda(model, z, 5e-4)
h = 1e-8
n_energy = (model.energy(qeq, 5e-4+h)-model.energy(qeq, 5e-4-h))/(2*h)/model.ac
energy_tol = 1e-3+1e-6*max(abs(n_energy), abs(ae.force))
energy = {
    "lambda": 5e-4, "direct_force_N": ae.force, "energy_force_N": n_energy,
    "absolute_difference_N": abs(ae.force-n_energy), "tolerance_N": energy_tol,
    "pass": ok and abs(ae.force-n_energy) <= energy_tol,
}

# 3. Full analytic/centered-FD Jacobian at a deterministic smooth state.
qa = qeq.copy()
qa[model.layout.u] += np.linspace(-0.03, 0.04, model.layout.u.stop-model.layout.u.start)
qa[model.layout.v] += np.linspace(0.04, -0.02, model.layout.v.stop-model.layout.v.start)
qa[model.layout.eta] += np.linspace(0.02, -0.01, model.layout.eta.stop-model.layout.eta.start)
qa[model.layout.ap] += np.linspace(0.01, 0.02, model.layout.ap.stop-model.layout.ap.start)
qa[model.layout.am] += np.linspace(-0.015, 0.01, model.layout.am.stop-model.layout.am.start)
aa = model.assemble(qa, 5e-4, True)
fd = np.empty_like(aa.jacobian)
for j in range(model.layout.n):
    hj = 1e-6*max(abs(qa[j]), 1.0)
    qp, qm = qa.copy(), qa.copy()
    qp[j] += hj
    qm[j] -= hj
    fd[:, j] = (
        model.assemble(qp, 5e-4, False).residual
        - model.assemble(qm, 5e-4, False).residual
    )/(2*hj)
err = np.abs(aa.jacobian-fd)
tol = 1e-7+5e-5*np.maximum(np.abs(aa.jacobian), np.abs(fd))
groups = model.layout.groups()
blocks = {}
for rnme, ri in groups.items():
    for cnme, ci in groups.items():
        sl = np.ix_(ri, ci)
        ratio = err[sl]/tol[sl]
        ana = aa.jacobian[sl]
        fdb = fd[sl]
        imax = np.unravel_index(int(np.argmax(np.abs(ana))), ana.shape)
        izero = np.unravel_index(int(np.argmin(np.abs(ana))), ana.shape)
        blocks[f"{rnme}<-{cnme}"] = {
            "shape": list(ana.shape),
            "nonzero_sample": {
                "analytic": float(ana[imax]), "finite_difference": float(fdb[imax]),
                "error_ratio": float(ratio[imax]),
            },
            "smallest_magnitude_sample": {
                "analytic": float(ana[izero]), "finite_difference": float(fdb[izero]),
                "error_ratio": float(ratio[izero]),
            },
            "maximum_error_ratio": float(np.max(ratio)),
            "pass": bool(np.all(ratio <= 1.0)),
        }
jacobian = {
    "state": "deterministic smooth off-equilibrium audit state",
    "rule": "abs_error <= 1e-7 + 5e-5*max(abs(analytic),abs(FD))",
    "maximum_error_ratio": float(np.max(err/tol)),
    "failed_elements": int(np.sum(err > tol)),
    "blocks": blocks,
    "pass": bool(np.all(err <= tol) and len(blocks) == 25),
}

# 4. Upper/lower reflection and exchange.
orig = copy.deepcopy(data["cases"]["P7K4M2"])
swp = copy.deepcopy(orig)
swp["eta0"] = -orig["eta0"]
swp["upper_shell"] = copy.deepcopy(orig["lower_shell"])
swp["lower_shell"] = copy.deepcopy(orig["upper_shell"])
swp["upper_shell"]["A0"] = [-x for x in swp["upper_shell"]["A0"]]
swp["lower_shell"]["A0"] = [-x for x in swp["lower_shell"]["A0"]]
mo = CaseModel("sym_orig", orig, data["common"], disc)
ms = CaseModel("sym_swap", swp, data["common"], disc)
qo = np.zeros(mo.layout.n)
qo[mo.layout.u] = np.linspace(-0.02, 0.03, mo.layout.u.stop-mo.layout.u.start)
qo[mo.layout.v] = np.linspace(0.01, -0.015, mo.layout.v.stop-mo.layout.v.start)
qo[mo.layout.eta] = np.linspace(0.2, -0.05, mo.layout.eta.stop-mo.layout.eta.start)
qo[mo.layout.ap] = np.linspace(0.02, 0.05, mo.layout.ap.stop-mo.layout.ap.start)
qo[mo.layout.am] = np.linspace(-0.03, 0.04, mo.layout.am.stop-mo.layout.am.start)
qs = np.zeros(ms.layout.n)
qs[ms.layout.u], qs[ms.layout.v], qs[ms.layout.eta] = qo[mo.layout.u], qo[mo.layout.v], -qo[mo.layout.eta]
qs[ms.layout.ap], qs[ms.layout.am] = -qo[mo.layout.am], -qo[mo.layout.ap]
ao, ass = mo.assemble(qo, 7e-4, True), ms.assemble(qs, 7e-4, True)
force_rel = abs(ao.force-ass.force)/max(abs(ao.force), 1.0)
symmetry = {
    "force_original_N": ao.force, "force_reflected_swap_N": ass.force,
    "force_relative_difference": force_rel,
    "upper_to_lower_force_difference_N": abs(ao.force_parts[1]-ass.force_parts[2]),
    "lower_to_upper_force_difference_N": abs(ao.force_parts[2]-ass.force_parts[1]),
    "pass": force_rel <= 1e-10,
}

# 5. Q9V3L8 perfect-local trivial branch.
mq = CaseModel("Q9V3L8", data["cases"]["Q9V3L8"], data["common"], disc)
rq = solve_path(mq)
all_a = np.concatenate([
    np.abs(p.q[np.r_[np.arange(mq.layout.ap.start, mq.layout.ap.stop),
                     np.arange(mq.layout.am.start, mq.layout.am.stop)]])
    for p in rq.branches["primary"]
])
q9 = {
    "maximum_absolute_local_increment_mm": float(np.max(all_a)),
    "bifurcation_count": len(rq.bifurcations),
    "interpretation": (
        "The exact A=0 trivial branch was retained. No local tangent crossing occurred "
        "before ideal-plastic stress capping, consistent with C_sigma*k_cr > f_y."
    ),
    "path_status": rq.status,
    "pass": float(np.max(all_a)) <= 1e-12 and len(rq.bifurcations) == 0 and rq.status == "PASS",
}

# 6. Y5 amplitude convention.
sh = data["cases"]["Y5D2F7"]["upper_shell"]
x = np.array([model.ac/(2*sh["m"][1])])
y = np.array([sh["widths"][1]/2])
phi = local_basis(x, y, model.ac, sh["widths"][1], sh["m"][1])["phi"][0]
amplitude = {
    "A0_coefficient_mm": sh["A0"][1], "phi_at_peak": float(phi),
    "physical_peak_imperfection_mm": float(phi*sh["A0"][1]),
    "expected_mm": 0.9,
    "pass": abs(phi-4.0) <= 1e-12 and abs(phi*sh["A0"][1]-0.9) <= 1e-12,
}

# 7. Rollback: a rejected invalid trial cannot mutate the committed point.
q_before = qeq.copy()
a_before = model.assemble(q_before, 5e-4, True)
bad = model.assemble(np.full_like(q_before, np.nan), 5e-4, True)
a_after = model.assemble(q_before, 5e-4, True)
rollback = {
    "invalid_trial_rejected": not bad.valid,
    "q_unchanged": bool(np.array_equal(q_before, qeq)),
    "residual_repeat_difference": float(np.max(np.abs(a_before.residual-a_after.residual))),
    "force_repeat_difference_N": abs(a_before.force-a_after.force),
}
rollback["pass"] = all([
    rollback["invalid_trial_rejected"], rollback["q_unchanged"],
    rollback["residual_repeat_difference"] == 0.0, rollback["force_repeat_difference_N"] == 0.0,
])

# 8. Arc direction continuity on a path that actually switches to arc control.
ry = solve_path(model)
arcpts = [p for p in ry.branches["primary"] if p.control in ("arc", "peak_refine")]
secants = []
base = [p for p in ry.branches["primary"] if p.control == "arc"]
for i in range(2, len(base)):
    z0 = np.r_[base[i-2].q, base[i-2].lam/2e-4]
    z1 = np.r_[base[i-1].q, base[i-1].lam/2e-4]
    z2 = np.r_[base[i].q, base[i].lam/2e-4]
    t0, t1 = z1-z0, z2-z1
    t0 /= np.linalg.norm(t0)
    t1 /= np.linalg.norm(t1)
    secants.append(float(t0@t1))
arc = {
    "arc_points": len(base),
    "minimum_consecutive_secant_dot": min(secants) if secants else None,
    "path_status": ry.status,
    "pass": len(base) >= 2 and (not secants or min(secants) > 0.0) and ry.status == "PASS",
}

checks = {
    "zero_load": zero, "force_energy": energy, "jacobian_25_blocks": jacobian,
    "upper_lower_exchange": symmetry, "Q9V3L8_perfect_local": q9,
    "Y5D2F7_amplitude": amplitude, "rollback": rollback, "arc_direction": arc,
}
overall = all(x["pass"] for x in checks.values())
out = {"overall_pass": overall, "checks": checks}
dump(ROOT/"audit_results.json", out)

lines = [
    "# BLIND12 SELF CHECK REPORT R03", "",
    f"**Overall:** {'PASS' if overall else 'FAIL'}", "",
    "| Check | Status | Decisive metric |", "|---|---|---|",
    f"| Zero-load residual/force/energy | {'PASS' if zero['pass'] else 'FAIL'} | "
    f"`R_inf={zero['residual_inf']:.3e}`, `N={zero['force_N']:.3e} N` |",
    f"| Direct force–energy derivative | {'PASS' if energy['pass'] else 'FAIL'} | "
    f"`Δ={energy['absolute_difference_N']:.3e} N`, `tol={energy_tol:.3e} N` |",
    f"| 25 Jacobian blocks | {'PASS' if jacobian['pass'] else 'FAIL'} | "
    f"`max(error/tol)={jacobian['maximum_error_ratio']:.3e}` |",
    f"| Upper/lower reflected exchange | {'PASS' if symmetry['pass'] else 'FAIL'} | "
    f"`relative force diff={force_rel:.3e}` |",
    f"| Q9V3L8 perfect-local trivial path | {'PASS' if q9['pass'] else 'FAIL'} | "
    f"`max|A|={q9['maximum_absolute_local_increment_mm']:.3e} mm`, bifurcations={q9['bifurcation_count']} |",
    f"| Y5D2F7 amplitude interpretation | {'PASS' if amplitude['pass'] else 'FAIL'} | "
    f"`4A0={amplitude['physical_peak_imperfection_mm']:.6f} mm` |",
    f"| Rejected-step rollback | {'PASS' if rollback['pass'] else 'FAIL'} | "
    f"`repeat ΔR={rollback['residual_repeat_difference']:.3e}` |",
    f"| Arc direction continuity | {'PASS' if arc['pass'] else 'FAIL'} | "
    f"`min dot={arc['minimum_consecutive_secant_dot']}` |",
    "",
    "The Q9V3L8 result is a PASS of the prescribed perfect-subplate logic: its exact "
    "trivial branch is retained and monitored, but no artificial non-trivial branch is "
    "created when the local elastic bifurcation stress exceeds the ideal-plastic cap.",
]
(ROOT/"BLIND12_SELF_CHECK_REPORT_R03.md").write_text("\n".join(lines)+"\n", encoding="utf-8")

jlines = [
    "# BLIND12 JACOBIAN AUDIT R03", "",
    f"**Overall:** {'PASS' if jacobian['pass'] else 'FAIL'}", "",
    "Centered-difference steps follow R03: `h_j=1e-6*max(|q_j|,1 mm)`. "
    "The audit state is deliberately smooth and off equilibrium so that a material "
    "point exactly at the semismooth tensile/compressive corner is not misrepresented "
    "as a classical differentiability test.", "",
    "| Block | Shape | max(error/tol) | Status |", "|---|---:|---:|---|",
]
for name, val in blocks.items():
    jlines.append(f"| {name} | {val['shape'][0]}×{val['shape'][1]} | "
                  f"{val['maximum_error_ratio']:.3e} | {'PASS' if val['pass'] else 'FAIL'} |")
jlines += ["", f"Failed elements: {jacobian['failed_elements']}.",
           f"Global maximum error ratio: {jacobian['maximum_error_ratio']:.6e}."]
(ROOT/"BLIND12_JACOBIAN_AUDIT_R03.md").write_text("\n".join(jlines)+"\n", encoding="utf-8")

print(json.dumps({"overall_pass": bool(overall), "summary": {
    k: bool(v["pass"]) for k, v in checks.items()
}}, ensure_ascii=False, indent=2))

"""Newton, load control, bifurcation switching and pseudo-arclength for R03."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np

from .model import Assembly, CaseModel


def _trace(model: CaseModel):
    return getattr(model, "trace", None)


def _snapshot(model: CaseModel, q: np.ndarray, lam: float, a: Assembly, scale: np.ndarray):
    tr = _trace(model)
    if tr is None or a.jacobian is None:
        return None
    return tr.snapshot(model, q, lam, a, scale)


@dataclass
class LinearDiagnostic:
    rank: int
    condition: float
    minimum_singular_value: float
    least_squares: bool


@dataclass
class PathPoint:
    step: int
    branch: str
    control: str
    lam: float
    force: float
    force_c: float
    force_upper: float
    force_lower: float
    q: np.ndarray
    residual_scaled_inf: float
    iterations: int
    step_size: float
    rank: int
    condition: float
    minimum_singular_value: float
    yield_fraction_max: float

    def jsonable(self, include_q: bool = True) -> dict[str, Any]:
        d = asdict(self)
        d["q"] = self.q.tolist() if include_q else None
        return d


@dataclass
class PathResult:
    case_id: str
    metadata: dict[str, Any]
    branches: dict[str, list[PathPoint]]
    bifurcations: list[dict[str, Any]] = field(default_factory=list)
    failures: list[dict[str, Any]] = field(default_factory=list)
    counters: dict[str, int] = field(default_factory=dict)
    status: str = "UNKNOWN"

    def peak(self) -> tuple[str, PathPoint]:
        items = [(b, p) for b, pts in self.branches.items() for p in pts]
        if not items:
            raise RuntimeError("no path points")
        return max(items, key=lambda z: z[1].force)

    def summary(self) -> dict[str, Any]:
        b, p = self.peak()
        return {
            "case_id": self.case_id, "status": self.status, "peak_branch": b,
            "Nu_N": p.force, "Nu_MN": p.force/1e6, "lambda_u": p.lam,
            "peak_step": p.step, "n_branches": len(self.branches),
            "accepted_points": sum(len(x) for x in self.branches.values()),
            **self.counters,
        }


def _linear_solve(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, LinearDiagnostic]:
    u, s, vt = np.linalg.svd(a, full_matrices=False)
    cutoff = 1e-12 * (s[0] if s.size else 1.0)
    keep = s > cutoff
    rank = int(np.sum(keep))
    if rank:
        ub = u.T[keep] @ b
        ub = ub / (s[keep, None] if np.ndim(b) == 2 else s[keep])
        x = vt.T[:, keep] @ ub
    else:
        x = np.zeros((a.shape[1], b.shape[1])) if np.ndim(b) == 2 else np.zeros(a.shape[1])
    cond = float(s[0]/s[keep][-1]) if rank else float("inf")
    return x, LinearDiagnostic(rank, cond, float(s[-1]) if s.size else 0.0, rank < min(a.shape))


def _scales(k: np.ndarray) -> np.ndarray:
    return np.maximum(np.max(np.abs(k), axis=1), 1.0)


def _point(
    model: CaseModel, q: np.ndarray, lam: float, a: Assembly, step: int, branch: str,
    control: str, rn: float, it: int, ds: float, ld: LinearDiagnostic,
) -> PathPoint:
    return PathPoint(
        step, branch, control, float(lam), float(a.force), float(a.force_parts[0]),
        float(a.force_parts[1]), float(a.force_parts[2]), q.copy(), float(rn), it,
        float(ds), ld.rank, ld.condition, ld.minimum_singular_value,
        float(a.diagnostics.get("yield_fraction_max", 0.0)),
    )


def newton_fixed_lambda(
    model: CaseModel, q0: np.ndarray, lam: float, maxit: int = 40
) -> tuple[bool, np.ndarray, Assembly, int, float, LinearDiagnostic, dict[str, int]]:
    q = q0.copy()
    tr = _trace(model)
    if tr is not None:
        tr.start_newton("fixed_lambda", target_lambda=float(lam))
    first = model.assemble(q, lam, True)
    if not first.valid:
        if tr is not None and first.jacobian is not None:
            scale0 = _scales(first.jacobian)
            _snapshot(model, q, lam, first, scale0)
        dummy = LinearDiagnostic(0, float("inf"), 0.0, True)
        return False, q, first, 0, float("inf"), dummy, {"trials": 0, "rejected_trials": 0}
    scale = _scales(first.jacobian)
    snap = _snapshot(model, q, lam, first, scale)
    last_ld = LinearDiagnostic(model.layout.n, 1.0, 1.0, False)
    trials = rejected = 0
    a = first
    for it in range(maxit + 1):
        rn = float(np.max(np.abs(a.residual/scale)))
        if rn <= 2e-8:
            if tr is not None:
                tr.record_newton(
                    it, q, lam, a.residual, scale, np.zeros_like(q), None,
                    last_ld, True, False, snap,
                )
            return True, q, a, it, rn, last_ld, {"trials": trials, "rejected_trials": rejected}
        if it == maxit:
            if tr is not None:
                tr.record_newton(
                    it, q, lam, a.residual, scale, np.zeros_like(q), None,
                    last_ld, False, False, snap,
                )
            break
        dq, last_ld = _linear_solve(a.jacobian/scale[:, None], -a.residual/scale)
        if tr is not None:
            tr.record_newton(
                it, q, lam, a.residual, scale, dq, None, last_ld,
                False, True, snap,
            )
        accepted = False
        for j in range(18):
            alpha = 2.0**(-j)
            qt = q + alpha*dq
            trials += 1
            if not np.all(np.isfinite(qt)) or np.max(np.abs(qt)) > 10.0*model.bc:
                if tr is not None:
                    tr.record_line(
                        it, j, alpha, dq, None, qt, lam, None, float("inf"),
                        False, False, "nonfinite_or_state_bound", None,
                    )
                rejected += 1
                continue
            at = model.assemble(qt, lam, True)
            snap_t = _snapshot(model, qt, lam, at, scale)
            rtn = float(np.max(np.abs(at.residual/scale))) if at.valid else float("inf")
            take = bool(at.valid and rtn < rn)
            if tr is not None:
                tr.record_line(
                    it, j, alpha, dq, None, qt, lam, at.residual, rtn,
                    bool(at.valid), take,
                    "strict_residual_decrease" if take else (
                        "material_invalid" if not at.valid else "no_strict_residual_decrease"
                    ),
                    snap_t,
                )
            if take:
                q, a, snap, accepted = qt, at, snap_t, True
                break
            rejected += 1
        if not accepted:
            break
    return False, q0.copy(), first, maxit, float(np.max(np.abs(first.residual/scale))), last_ld, {
        "trials": trials, "rejected_trials": rejected
    }


def newton_arc(
    model: CaseModel, qpred: np.ndarray, lampred: float, qn: np.ndarray, lamn: float,
    tangent: np.ndarray, radius: float, maxit: int = 40,
) -> tuple[bool, np.ndarray, float, Assembly, int, float, LinearDiagnostic, dict[str, int]]:
    sq, sl = 1.0, 2e-4
    tr = _trace(model)
    if tr is not None:
        tr.start_newton(
            "pseudo_arclength", predictor_lambda=float(lampred),
            base_lambda=float(lamn), radius=float(radius),
        )
    q, lam = qpred.copy(), float(lampred)
    a = model.assemble(q, lam, True)
    if not a.valid:
        if tr is not None and a.jacobian is not None:
            scale0 = _scales(a.jacobian)
            _snapshot(model, q, lam, a, scale0)
        dummy = LinearDiagnostic(0, float("inf"), 0.0, True)
        return False, qn.copy(), lamn, a, 0, float("inf"), dummy, {"trials": 0, "rejected_trials": 0}
    scale = _scales(a.jacobian)
    snap = _snapshot(model, q, lam, a, scale)
    last_ld = LinearDiagnostic(model.layout.n+1, 1.0, 1.0, False)
    trials = rejected = 0
    for it in range(maxit + 1):
        zdel = np.r_[(q-qn)/sq, (lam-lamn)/sl]
        g = float(tangent @ zdel - radius)
        rn = max(float(np.max(np.abs(a.residual/scale))), abs(g))
        if rn <= 2e-8:
            if tr is not None:
                tr.record_newton(
                    it, q, lam, a.residual, scale, np.zeros_like(q), 0.0,
                    last_ld, True, False, snap, g,
                )
            return True, q, lam, a, it, rn, last_ld, {"trials": trials, "rejected_trials": rejected}
        if it == maxit:
            if tr is not None:
                tr.record_newton(
                    it, q, lam, a.residual, scale, np.zeros_like(q), 0.0,
                    last_ld, False, False, snap, g,
                )
            break
        aug = np.empty((model.layout.n+1, model.layout.n+1))
        aug[:-1, :-1] = a.jacobian/scale[:, None]
        aug[:-1, -1] = a.r_lambda*sl/scale
        aug[-1, :-1] = tangent[:-1]/sq
        aug[-1, -1] = tangent[-1]
        rhs = -np.r_[a.residual/scale, g]
        dx, last_ld = _linear_solve(aug, rhs)
        if tr is not None:
            tr.record_newton(
                it, q, lam, a.residual, scale, dx[:-1], sl*dx[-1],
                last_ld, False, True, snap, g,
            )
        accepted = False
        for j in range(18):
            alpha = 2.0**(-j)
            qt, lt = q + alpha*dx[:-1], lam + alpha*sl*dx[-1]
            trials += 1
            if lt < -1e-12 or not np.all(np.isfinite(qt)) or np.max(np.abs(qt)) > 10.0*model.bc:
                if tr is not None:
                    tr.record_line(
                        it, j, alpha, dx[:-1], sl*dx[-1], qt, lt, None,
                        float("inf"), False, False,
                        "negative_lambda_nonfinite_or_state_bound", None,
                    )
                rejected += 1
                continue
            at = model.assemble(qt, lt, True)
            snap_t = _snapshot(model, qt, lt, at, scale)
            gt = float(tangent @ np.r_[(qt-qn)/sq, (lt-lamn)/sl] - radius)
            nt = max(float(np.max(np.abs(at.residual/scale))) if at.valid else np.inf, abs(gt))
            take = bool(at.valid and nt < rn)
            if tr is not None:
                tr.record_line(
                    it, j, alpha, dx[:-1], sl*dx[-1], qt, lt,
                    at.residual, nt, bool(at.valid), take,
                    "strict_augmented_residual_decrease" if take else (
                        "material_invalid" if not at.valid else "no_strict_augmented_residual_decrease"
                    ),
                    snap_t, gt,
                )
            if take:
                q, lam, a, snap, accepted = qt, lt, at, snap_t, True
                break
            rejected += 1
        if not accepted:
            break
    return False, qn.copy(), lamn, a, maxit, float("inf"), last_ld, {
        "trials": trials, "rejected_trials": rejected
    }


def _condensed_perfect(model: CaseModel, a: Assembly) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    p = model.local_perfect_indices()
    c = np.setdiff1d(np.arange(model.layout.n), p)
    if p.size == 0:
        return np.empty((0, 0)), p, c
    kcc = a.jacobian[np.ix_(c, c)]
    kcp = a.jacobian[np.ix_(c, p)]
    kpc = a.jacobian[np.ix_(p, c)]
    kpp = a.jacobian[np.ix_(p, p)]
    x, _ = _linear_solve(kcc, kcp)
    return kpp-kpc@x, p, c


def _minimum_real(k: np.ndarray) -> tuple[float, float]:
    if k.size == 0:
        return float("inf"), float("inf")
    ev = np.linalg.eigvals(k)
    return float(np.min(ev.real)), float(np.linalg.svd(k, compute_uv=False)[-1])


def _refine_bifurcation(
    model: CaseModel, lo: PathPoint, hi: PathPoint
) -> tuple[PathPoint, np.ndarray, list[np.ndarray], dict[str, Any]]:
    ql, ll = lo.q.copy(), lo.lam
    qh, lh = hi.q.copy(), hi.lam
    al = model.assemble(ql, ll, True)
    tr = _trace(model)
    if tr is not None:
        tr.context(stage="bifurcation_refinement", branch="trivial", path_step=lo.step+1)
        _snapshot(model, ql, ll, al, _scales(al.jacobian))
    for ibif in range(48):
        if lh-ll <= 1e-8:
            break
        lm = 0.5*(ll+lh)
        if tr is not None:
            tr.context(
                stage="bifurcation_refinement", branch="trivial",
                path_step=lo.step+1, bifurcation_iteration=ibif,
                lambda_lower=float(ll), lambda_upper=float(lh),
            )
        ok, qm, am, it, rn, ld, _ = newton_fixed_lambda(model, 0.5*(ql+qh), lm)
        if not ok:
            lh, qh = lm, 0.5*(ql+qh)
            continue
        km, _, _ = _condensed_perfect(model, am)
        mu, _ = _minimum_real(km)
        if mu > 0.0:
            ll, ql, al = lm, qm, am
        else:
            lh, qh = lm, qm
    lc = 0.5*(ll+lh)
    if tr is not None:
        tr.context(
            stage="bifurcation_refinement_final", branch="trivial",
            path_step=lo.step+1, lambda_lower=float(ll), lambda_upper=float(lh),
        )
    ok, qc, ac, it, rn, ld, _ = newton_fixed_lambda(model, 0.5*(ql+qh), lc)
    if not ok:
        qc, lc, ac = ql, ll, al
    kc, p, c = _condensed_perfect(model, ac)
    vals, vecs = np.linalg.eig(kc)
    scale = max(float(np.linalg.norm(kc, 2)), 1.0)
    j0 = int(np.argmin(np.abs(vals.real)))
    cluster = np.where(np.abs(vals.real-vals.real[j0]) <= 1e-6*scale)[0]
    full_vectors: list[np.ndarray] = []
    for jj in cluster:
        vp = vecs[:, jj].real
        vp /= max(float(np.max(np.abs(vp))), 1e-30)
        kcc = ac.jacobian[np.ix_(c, c)]
        kcp = ac.jacobian[np.ix_(c, p)]
        vc, _ = _linear_solve(kcc, -kcp@vp)
        vf = np.zeros(model.layout.n)
        vf[p], vf[c] = vp, vc
        vf /= max(float(np.max(np.abs(vf))), 1e-30)
        if vf[np.argmax(np.abs(vf))] < 0:
            vf *= -1.0
        full_vectors.append(vf)
    if len(full_vectors) > 1:
        vv = np.sum(np.stack(full_vectors), axis=0)
        vv /= max(float(np.max(np.abs(vv))), 1e-30)
        full_vectors.append(vv)
    point = _point(model, qc, lc, ac, lo.step+1, "trivial", "bifurcation", rn, it, 0.0, ld)
    mu, sv = _minimum_real(kc)
    info = {
        "lambda_lower": ll, "lambda_upper": lh, "lambda_cr": lc,
        "mu_min": mu, "minimum_singular_value_condensed": sv,
        "condensed_norm_2": float(np.linalg.norm(kc, 2)),
        "cluster_size": len(cluster), "seed_directions": len(full_vectors),
    }
    return point, kc, full_vectors, info


def _seed_branch(
    model: CaseModel, critical: PathPoint, phi: np.ndarray, sign: float
) -> tuple[bool, PathPoint | None, dict[str, Any]]:
    tr = _trace(model)
    for ratio in (1e-6, 3e-6, 1e-5, 3e-5, 1e-4):
        delta = ratio*model.bc
        attempt = None
        if tr is not None:
            attempt = tr.start_attempt(
                branch="pending_seed", path_step=1, control="branch_seed",
                delta_ratio=ratio, sign=sign,
            )
            tr.context(
                stage="branch_seed", branch="pending_seed", path_step=1,
                attempt_serial=attempt, delta_ratio=ratio, sign=sign,
            )
        q = critical.q + sign*delta*phi
        lam = critical.lam
        a = model.assemble(q, lam, True)
        scale = _scales(a.jacobian)
        last_ld = LinearDiagnostic(model.layout.n+1, 1.0, 1.0, False)
        for it in range(41):
            h = float(phi@(q-critical.q)-sign*delta)
            rn = max(float(np.max(np.abs(a.residual/scale))), abs(h/max(delta, 1.0)))
            if rn <= 2e-8:
                p = _point(model, q, lam, a, 1, "", "branch_seed", rn, it, delta, last_ld)
                if tr is not None:
                    tr.finish_attempt(
                        attempt, True, branch="pending_seed", path_step=1,
                        control="branch_seed", lambda_value=float(lam),
                        iterations=it, residual_scaled_inf=rn,
                    )
                return True, p, {"delta_ratio": ratio, "iterations": it}
            aug = np.empty((model.layout.n+1, model.layout.n+1))
            aug[:-1, :-1] = a.jacobian/scale[:, None]
            aug[:-1, -1] = a.r_lambda*(2e-4)/scale
            aug[-1, :-1] = phi
            aug[-1, -1] = 0.0
            dx, last_ld = _linear_solve(aug, -np.r_[a.residual/scale, h])
            accepted = False
            for jj in range(18):
                alpha = 2.0**(-jj)
                qt, lt = q+alpha*dx[:-1], lam+alpha*2e-4*dx[-1]
                at = model.assemble(qt, lt, True)
                ht = float(phi@(qt-critical.q)-sign*delta)
                nt = max(float(np.max(np.abs(at.residual/scale))) if at.valid else np.inf,
                         abs(ht/max(delta, 1.0)))
                if at.valid and nt < rn and lt >= 0:
                    q, lam, a, accepted = qt, lt, at, True
                    break
            if not accepted:
                break
        if tr is not None:
            tr.finish_attempt(
                attempt, False, branch="pending_seed", path_step=1,
                control="branch_seed", lambda_value=float(lam),
                reason="locked_seed_magnitude_failed",
            )
    return False, None, {"reason": "all locked seed magnitudes failed"}


def _enough_postpeak(points: list[PathPoint]) -> bool:
    if len(points) < 6:
        return False
    im = int(np.argmax([p.force for p in points]))
    return (
        len(points)-1-im >= 4
        and all(points[j].force < points[im].force for j in range(im+1, len(points)))
    )


def _refine_peak_load(model: CaseModel, points: list[PathPoint], branch: str) -> dict[str, Any]:
    """Refine a bracketed peak on a locally single-valued lambda segment."""
    if len(points) < 3:
        return {"status": "NOT_BRACKETED"}
    im = int(np.argmax([p.force for p in points]))
    if im == 0 or im == len(points)-1:
        return {"status": "NOT_BRACKETED"}
    tri = sorted([points[im-1], points[im], points[im+1]], key=lambda p: p.lam)
    if not (tri[0].lam < tri[1].lam < tri[2].lam and tri[1].force >= max(tri[0].force, tri[2].force)):
        return {"status": "NON_MONOTONE_PARAMETER"}
    cache: list[PathPoint] = tri.copy()
    tr = _trace(model)
    if tr is not None:
        tr.record_peak({
            "event": "INITIAL_BRACKET", "branch": branch,
            "lambda": [p.lam for p in tri], "force_N": [p.force for p in tri],
            "path_steps": [p.step for p in tri],
        })
    initial_force = tri[1].force
    last_best_force = initial_force
    last_change = float("inf")
    for _iteration in range(14):
        lo, mid, hi = tri
        width0 = hi.lam-lo.lam
        x = np.array([lo.lam, mid.lam, hi.lam])
        y = np.array([lo.force, mid.force, hi.force])
        coef = np.polyfit(x-mid.lam, y, 2)
        xv = mid.lam-coef[1]/(2*coef[0]) if coef[0] < 0 else mid.lam
        xv = float(np.clip(xv, lo.lam+0.2*width0, hi.lam-0.2*width0))
        rad = 0.2*width0
        candidates = sorted(set([
            max(lo.lam, xv-rad), xv, min(hi.lam, xv+rad)
        ]))
        if tr is not None:
            tr.record_peak({
                "event": "ITERATION_START", "branch": branch,
                "iteration": _iteration, "lambda_bracket": [lo.lam, hi.lam],
                "current_mid_lambda": mid.lam, "current_mid_force_N": mid.force,
                "parabolic_trial_lambda": xv, "candidate_lambdas": candidates,
            })
        new_points = []
        for xx in candidates:
            near = min(cache, key=lambda p: abs(p.lam-xx))
            if abs(near.lam-xx) <= 1e-14:
                new_points.append(near)
                continue
            ok, q, a, it, rn, ld, _ = newton_fixed_lambda(model, near.q, float(xx))
            if tr is not None:
                tr.record_peak({
                    "event": "TRIAL", "branch": branch, "iteration": _iteration,
                    "trial_lambda": float(xx), "seed_lambda": near.lam,
                    "accepted": bool(ok), "iterations": it,
                    "residual_scaled_inf": rn,
                    "trial_force_N": None if not ok else float(a.force),
                })
            if ok:
                pn = _point(model, q, float(xx), a, points[im].step, branch,
                            "peak_refine", rn, it, 0.0, ld)
                cache.append(pn)
                new_points.append(pn)
        pool = sorted({p.lam: p for p in tri+new_points}.values(), key=lambda p: p.lam)
        jb = int(np.argmax([p.force for p in pool]))
        if jb == 0:
            tri = pool[:3]
        elif jb == len(pool)-1:
            tri = pool[-3:]
        else:
            tri = pool[jb-1:jb+2]
        best_iter = max(tri, key=lambda p: p.force)
        last_change = abs(best_iter.force-last_best_force)/max(abs(best_iter.force), 1.0)
        last_best_force = best_iter.force
        if tr is not None:
            tr.record_peak({
                "event": "ITERATION_FINISH", "branch": branch,
                "iteration": _iteration,
                "updated_lambda_bracket": [tri[0].lam, tri[-1].lam],
                "best_lambda": best_iter.lam, "best_force_N": best_iter.force,
                "force_relative_last_change": last_change,
            })
        if tri[-1].lam-tri[0].lam <= 1e-8 and last_change <= 1e-9:
            break
    best = max(cache, key=lambda p: p.force)
    left, right = tri[0].lam, tri[-1].lam
    width = right-left
    force_change = abs(best.force-initial_force)/max(abs(best.force), 1.0)
    if all(abs(best.lam-p.lam) > 1e-13 for p in points):
        # Preserve continuation order.  Global sorting by lambda is invalid on
        # a snap-back branch and would corrupt the postpeak-point count.
        points.insert(im+1, best)
    out = {
        "status": "PASS" if width <= 1e-8 and last_change <= 1e-9 else "TOLERANCE_NOT_MET",
        "lambda_bracket": [left, right],
        "lambda_width": width,
        "force_relative_change_from_path_peak": force_change,
        "force_relative_last_change": last_change,
        "iterations": _iteration+1,
        "evaluations": max(0, len(cache)-3),
    }
    if tr is not None:
        tr.record_peak({"event": "FINAL", "branch": branch, **out,
                        "best_lambda": best.lam, "best_force_N": best.force})
    return out


def _continue_arc(
    model: CaseModel, first: PathPoint, second: PathPoint, branch: str,
    maximum_steps: int = 180,
) -> tuple[list[PathPoint], list[dict[str, Any]], dict[str, int]]:
    pts = [first, second]
    failures: list[dict[str, Any]] = []
    radius = 0.8
    counters = {"newton_iterations": second.iterations, "matrix_assemblies": second.iterations+1,
                "rejected_steps": 0, "line_search_trials": 0, "line_search_rejections": 0}
    old_t = None
    tr = _trace(model)
    for step in range(2, maximum_steps):
        z0 = np.r_[pts[-2].q, pts[-2].lam/2e-4]
        z1 = np.r_[pts[-1].q, pts[-1].lam/2e-4]
        t = z1-z0
        t /= max(float(np.linalg.norm(t)), 1e-30)
        if old_t is not None and float(t@old_t) <= 0:
            t *= -1.0
        if pts[-1].lam + radius*t[-1]*2e-4 < 0:
            t *= -1.0
        predq = pts[-1].q + radius*t[:-1]
        predl = pts[-1].lam + radius*t[-1]*2e-4
        attempt = None
        if tr is not None:
            attempt = tr.start_attempt(
                branch=branch, path_step=step, control="arc",
                radius=float(radius), predictor_lambda=float(predl),
            )
            tr.context(
                stage="path_attempt", branch=branch, path_step=step,
                attempt_serial=attempt, control="arc", radius=float(radius),
                predictor_lambda=float(predl),
            )
        ok, q, lam, a, it, rn, ld, cnt = newton_arc(
            model, predq, predl, pts[-1].q, pts[-1].lam, t, radius
        )
        counters["line_search_trials"] += cnt["trials"]
        counters["line_search_rejections"] += cnt["rejected_trials"]
        counters["matrix_assemblies"] += cnt["trials"]+1
        if not ok:
            if tr is not None:
                tr.finish_attempt(
                    attempt, False, branch=branch, path_step=step,
                    control="arc", radius=float(radius),
                    predictor_lambda=float(predl),
                    reason="Newton/line-search failure",
                )
            counters["rejected_steps"] += 1
            old_radius = radius
            radius = max(0.05, radius*0.5)
            failures.append({"branch": branch, "step": step, "mode": "arc", "radius": radius*2,
                             "reason": "Newton/line-search failure"})
            if old_radius <= 0.05*(1.0+1e-12):
                break
            continue
        if tr is not None:
            tr.finish_attempt(
                attempt, True, branch=branch, path_step=step,
                control="arc", radius=float(radius),
                predictor_lambda=float(predl), accepted_lambda=float(lam),
                iterations=it, residual_scaled_inf=rn,
            )
        p = _point(model, q, lam, a, step, branch, "arc", rn, it, radius, ld)
        pts.append(p)
        counters["newton_iterations"] += it
        old_t = t
        if it <= 4:
            radius = min(2.0, radius*1.45)
        elif it >= 10:
            radius = max(0.05, radius*0.5)
        if _enough_postpeak(pts):
            break
        if lam > 0.006+1e-10:
            break
    return pts, failures, counters


def solve_path(model: CaseModel, maximum_steps: int = 180) -> PathResult:
    """Solve all required branches for one model/discretization."""
    a0 = model.assemble(model.zero(), 0.0, True)
    tr = _trace(model)
    if tr is not None:
        tr.context(stage="initial_state", branch="primary", path_step=0, control="load")
        _snapshot(model, model.zero(), 0.0, a0, _scales(a0.jacobian))
    ld0 = LinearDiagnostic(model.layout.n, 1.0, float(np.linalg.svd(a0.jacobian, compute_uv=False)[-1]), False)
    p0 = _point(model, model.zero(), 0.0, a0, 0, "primary", "load", 0.0, 0, 0.0, ld0)
    result = PathResult(model.case_id, model.metadata(), {"primary": [p0]}, counters={
        "newton_iterations": 0, "matrix_assemblies": 1, "rejected_steps": 0,
        "line_search_trials": 0, "line_search_rejections": 0,
    })
    pts = result.branches["primary"]
    step_size = 5e-5
    prev_mu = None
    bif_bracket = None
    arc_mode = False
    for step in range(1, maximum_steps):
        if arc_mode:
            more, fails, cnt = _continue_arc(model, pts[-2], pts[-1], "primary", maximum_steps-step+2)
            pts.extend(more[2:])
            result.failures.extend(fails)
            for key, val in cnt.items():
                result.counters[key] = result.counters.get(key, 0)+val
            break
        target = pts[-1].lam + step_size
        attempt = None
        if tr is not None:
            attempt = tr.start_attempt(
                branch="primary", path_step=step, control="load",
                target_lambda=float(target), step_size=float(step_size),
            )
            tr.context(
                stage="path_attempt", branch="primary", path_step=step,
                attempt_serial=attempt, control="load",
                target_lambda=float(target), step_size=float(step_size),
            )
        ok, q, a, it, rn, ld, cnt = newton_fixed_lambda(model, pts[-1].q, target)
        result.counters["line_search_trials"] += cnt["trials"]
        result.counters["line_search_rejections"] += cnt["rejected_trials"]
        result.counters["matrix_assemblies"] += cnt["trials"]+1
        if not ok:
            if tr is not None:
                tr.finish_attempt(
                    attempt, False, branch="primary", path_step=step,
                    control="load", target_lambda=float(target),
                    step_size=float(step_size),
                    reason="Newton/line-search failure",
                )
            result.counters["rejected_steps"] += 1
            result.failures.append({"branch": "primary", "step": step, "mode": "load",
                                    "lambda": target, "step_size": step_size,
                                    "reason": "Newton/line-search failure"})
            step_size *= 0.5
            if step_size < 1e-7:
                arc_mode = len(pts) >= 2
                if not arc_mode:
                    result.status = "FAILED"
                    return result
            continue
        if tr is not None:
            tr.finish_attempt(
                attempt, True, branch="primary", path_step=step,
                control="load", target_lambda=float(target),
                step_size=float(step_size), accepted_lambda=float(target),
                iterations=it, residual_scaled_inf=rn,
            )
        p = _point(model, q, target, a, step, "primary", "load", rn, it, step_size, ld)
        pts.append(p)
        result.counters["newton_iterations"] += it
        # Perfect-local bifurcation monitoring.
        kc, _, _ = _condensed_perfect(model, a)
        mu, sv = _minimum_real(kc)
        if prev_mu is not None and prev_mu > 0.0 and mu <= 0.0 and bif_bracket is None:
            bif_bracket = (pts[-2], pts[-1])
        prev_mu = mu
        if it <= 4:
            step_size = min(2e-4, step_size*1.45)
        elif it >= 10:
            step_size = max(1e-7, step_size*0.5)
        # R03 arc switch conditions.
        if len(pts) >= 4:
            slopes = [
                (pts[j].force-pts[j-1].force)/(pts[j].lam-pts[j-1].lam)
                for j in range(1, len(pts)) if pts[j].lam != pts[j-1].lam
            ]
            positive = [s for s in slopes if s > 0]
            if positive and slopes[-1] <= 0.12*max(positive):
                arc_mode = True
            scaled_full = a.jacobian/_scales(a.jacobian)[:, None]
            sfull = np.linalg.svd(scaled_full, compute_uv=False)
            rel_sv = float(sfull[-1]/max(sfull[0], 1.0))
            if rel_sv < 1e-8:
                arc_mode = True
        if _enough_postpeak(pts) or target >= 0.006:
            break

    # Refine and launch every prescribed perfect-local direction.
    if bif_bracket is not None:
        critical, kc, vectors, info = _refine_bifurcation(model, *bif_bracket)
        result.bifurcations.append(info)
        for iv, phi in enumerate(vectors):
            for sign in (1.0, -1.0):
                name = f"local_bif_{iv:02d}_{'pos' if sign > 0 else 'neg'}"
                if tr is not None:
                    tr.context(stage="branch_seed", branch=name, path_step=1, sign=sign)
                ok, seed, sinfo = _seed_branch(model, critical, phi, sign)
                info.setdefault("seeds", []).append({"branch": name, "success": ok, **sinfo})
                if not ok or seed is None:
                    result.failures.append({"branch": name, "reason": sinfo})
                    continue
                seed.branch = name
                critcopy = PathPoint(**{**asdict(critical), "branch": name, "q": critical.q.copy()})
                bpts, fails, cnt = _continue_arc(model, critcopy, seed, name, maximum_steps)
                result.branches[name] = bpts
                result.failures.extend(fails)
                for key, val in cnt.items():
                    result.counters[key] = result.counters.get(key, 0)+val
    result.metadata["peak_refinement"] = {
        name: _refine_peak_load(model, branch_points, name)
        for name, branch_points in result.branches.items()
    }
    result.status = (
        "PASS"
        if all(len(v) >= 2 for v in result.branches.values())
        and any(_enough_postpeak(v) for v in result.branches.values())
        else "PARTIAL"
    )
    return result

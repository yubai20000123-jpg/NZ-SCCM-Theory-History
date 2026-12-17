"""Independent R03 full-residual UCFT layer-0 implementation.

Units are mm, MPa and N.  This module has no dependency on any UCFT solver
package and does not read historical results.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import eval_jacobi, eval_legendre


@dataclass(frozen=True)
class Discretization:
    level: int = 2
    global_order: int = 2
    uhpc_xy: int = 16
    uhpc_z: int = 7
    shell_x_per_wave: int = 8
    shell_y: int = 8

    @property
    def tag(self) -> str:
        return (
            f"L{self.level}_G{self.global_order}_"
            f"C{self.uhpc_xy}x{self.uhpc_xy}x{self.uhpc_z}_"
            f"S{self.shell_x_per_wave}x{self.shell_y}"
        )


@dataclass
class Layout:
    u: slice
    v: slice
    eta: slice
    ap: slice
    am: slice
    n: int
    pairs: list[tuple[int, int]]
    modes: list[tuple[int, int]]

    def groups(self) -> dict[str, np.ndarray]:
        return {
            "u": np.arange(self.u.start, self.u.stop),
            "v": np.arange(self.v.start, self.v.stop),
            "eta": np.arange(self.eta.start, self.eta.stop),
            "A+": np.arange(self.ap.start, self.ap.stop),
            "A-": np.arange(self.am.start, self.am.stop),
        }


@dataclass
class Assembly:
    residual: np.ndarray
    jacobian: np.ndarray | None
    r_lambda: np.ndarray | None
    force: float
    force_parts: tuple[float, float, float]
    energy: float | None
    valid: bool
    diagnostics: dict[str, Any]


def _map_rule(n: int, lo: float, hi: float) -> tuple[np.ndarray, np.ndarray]:
    x, w = leggauss(n)
    return (lo + (hi - lo) * (x + 1.0) / 2.0,
            w * (hi - lo) / 2.0)


def _poly_derivative(n: int, a: float, b: float, x: np.ndarray, order: int) -> np.ndarray:
    if order == 0:
        return eval_jacobi(n, a, b, x)
    if n < order:
        return np.zeros_like(x)
    coef = 1.0
    aa, bb, nn = a, b, n
    for _ in range(order):
        coef *= 0.5 * (nn + aa + bb + 1.0)
        nn -= 1
        aa += 1.0
        bb += 1.0
    return coef * eval_jacobi(nn, aa, bb, x)


def _legendre_derivative(n: int, x: np.ndarray, order: int) -> np.ndarray:
    return _poly_derivative(n, 0.0, 0.0, x, order)


@lru_cache(maxsize=None)
def index_pairs(level: int) -> tuple[tuple[int, int], ...]:
    return tuple((p, d - p) for d in range(level + 1) for p in range(d + 1))


@lru_cache(maxsize=None)
def global_modes(order: int) -> tuple[tuple[int, int], ...]:
    return tuple((m, n) for m in range(1, order + 1) for n in range(1, order + 1))


def _rms_norm_u(p: int, q: int) -> float:
    x, w = leggauss(max(32, p + q + 12))
    f = (1.0 - x * x) * eval_jacobi(p, 2.0, 2.0, x)
    g = eval_legendre(q, x)
    mean = 0.25 * np.sum(w * f * f) * np.sum(w * g * g)
    return float(mean ** -0.5)


def _rms_norm_v(p: int, q: int) -> float:
    # Mean over [-1,1]^2; Legendre orthogonality gives an exact value.
    return float(np.sqrt((2 * p + 1) * (2 * q + 1)))


def inplane_basis(
    pairs: list[tuple[int, int]], x: np.ndarray, y: np.ndarray, ac: float, bc: float
) -> dict[str, np.ndarray]:
    xi = 2.0 * x / ac - 1.0
    et = 2.0 * y / bc - 1.0
    nu = len(pairs)
    nv = nu - 1
    ux = np.empty((x.size, nu))
    uy = np.empty_like(ux)
    for j, (p, q) in enumerate(pairs):
        c = _rms_norm_u(p, q)
        jp = _poly_derivative(p, 2, 2, xi, 0)
        jpx = _poly_derivative(p, 2, 2, xi, 1)
        lp = _legendre_derivative(q, et, 0)
        lpy = _legendre_derivative(q, et, 1)
        dxi = -2.0 * xi * jp + (1.0 - xi * xi) * jpx
        ux[:, j] = c * dxi * (2.0 / ac) * lp
        uy[:, j] = c * (1.0 - xi * xi) * jp * lpy * (2.0 / bc)
    vx = np.empty((x.size, nv))
    vy = np.empty_like(vx)
    for j, (p, q) in enumerate(pairs[1:]):
        c = _rms_norm_v(p, q)
        vx[:, j] = c * _legendre_derivative(p, xi, 1) * (2.0 / ac) * eval_legendre(q, et)
        vy[:, j] = c * eval_legendre(p, xi) * _legendre_derivative(q, et, 1) * (2.0 / bc)
    return {"ux": ux, "uy": uy, "vx": vx, "vy": vy}


def mode_basis(
    modes: list[tuple[int, int]], x: np.ndarray, y: np.ndarray, ac: float, bc: float
) -> dict[str, np.ndarray]:
    npt, nm = x.size, len(modes)
    ans = {k: np.empty((npt, nm)) for k in ("w", "wx", "wy", "wxx", "wyy", "wxy")}
    for j, (m, n) in enumerate(modes):
        ax, ay = m * np.pi / ac, n * np.pi / bc
        sx, cx = np.sin(ax * x), np.cos(ax * x)
        sy, cy = np.sin(ay * y), np.cos(ay * y)
        ans["w"][:, j] = sx * sy
        ans["wx"][:, j] = ax * cx * sy
        ans["wy"][:, j] = ay * sx * cy
        ans["wxx"][:, j] = -ax * ax * sx * sy
        ans["wyy"][:, j] = -ay * ay * sx * sy
        ans["wxy"][:, j] = ax * ay * cx * cy
    return ans


def local_basis(x: np.ndarray, y_local: np.ndarray, ac: float, width: float, m: int) -> dict[str, np.ndarray]:
    ax, ay = 2.0 * m * np.pi / ac, 2.0 * np.pi / width
    cx, sx = np.cos(ax * x), np.sin(ax * x)
    cy = np.cos(ay * y_local)
    return {
        "phi": (1.0 - cx) * (1.0 - cy),
        "x": ax * sx * (1.0 - cy),
        "xx": ax * ax * cx * (1.0 - cy),
    }


def scalar_uhpc(strain: np.ndarray, c: dict[str, float]) -> tuple[np.ndarray, np.ndarray]:
    """Signed uniaxial UHPC response: tension positive, compression negative."""
    e = np.asarray(strain, dtype=float)
    s = np.empty_like(e)
    d = np.empty_like(e)
    comp = e < 0.0
    if np.any(comp):
        x = -e[comp] / c["eps_c0"]
        n = c["Ec"] / (c["fc"] / c["eps_c0"])
        pre = x <= 1.0
        g = np.empty_like(x)
        gp = np.empty_like(x)
        if np.any(pre):
            xp = x[pre]
            den = 1.0 + (n - 2.0) * xp
            num = n * xp - xp * xp
            g[pre] = num / den
            gp[pre] = ((n - 2.0 * xp) * den - num * (n - 2.0)) / den**2
        if np.any(~pre):
            xp = x[~pre]
            den = 2.0 * (xp - 1.0) ** 2 + xp
            g[~pre] = xp / den
            gp[~pre] = (den - xp * (4.0 * xp - 3.0)) / den**2
        s[comp] = -c["fc"] * g
        d[comp] = c["fc"] / c["eps_c0"] * gp
    if np.any(~comp):
        x = np.maximum(e[~comp] / c["eps_tp"], 0.0)
        m = c["tension_m"]
        fac = c["fct"] * np.exp(1.0 / m)
        xm = np.power(x, m, where=x > 0.0, out=np.zeros_like(x))
        ex = np.exp(-xm / m)
        s[~comp] = fac * x * ex
        d[~comp] = fac / c["eps_tp"] * ex * (1.0 - xm)
    return s, d


def uhpc_plane_stress(
    strain: np.ndarray, c: dict[str, float], need_tangent: bool = True
) -> tuple[np.ndarray, np.ndarray | None, bool]:
    """Spectral implicit-Poisson plane-stress law and consistent tangent.

    ``strain`` stores [eps_x, eps_y, gamma_xy] with engineering shear.
    """
    e = np.asarray(strain)
    mats = np.empty((e.shape[0], 2, 2))
    mats[:, 0, 0], mats[:, 1, 1] = e[:, 0], e[:, 1]
    mats[:, 0, 1] = mats[:, 1, 0] = 0.5 * e[:, 2]
    vals, vecs = np.linalg.eigh(mats)  # ascending
    alpha = c["nu_c"] / c["Ec"]
    sig = np.zeros_like(vals)
    ok = True
    for _ in range(50):
        f0, d0 = scalar_uhpc(vals[:, 0] + alpha * sig[:, 1], c)
        f1, d1 = scalar_uhpc(vals[:, 1] + alpha * sig[:, 0], c)
        r0, r1 = sig[:, 0] - f0, sig[:, 1] - f1
        det = 1.0 - alpha * alpha * d0 * d1
        bad = np.abs(det) < 1e-12
        if np.any(bad):
            det = np.where(bad, np.copysign(1e-12, det + 1e-30), det)
            ok = False
        ds0 = (-r0 - alpha * d0 * r1) / det
        ds1 = (-r1 - alpha * d1 * r0) / det
        sig[:, 0] += ds0
        sig[:, 1] += ds1
        if max(float(np.max(np.abs(ds0))), float(np.max(np.abs(ds1)))) < 2e-14:
            break
    else:
        ok = False
    # A finite converged constitutive residual is the decisive validity test;
    # the iteration-count flag alone can be pessimistic at a semismooth corner.
    f0c, _ = scalar_uhpc(vals[:, 0] + alpha * sig[:, 1], c)
    f1c, _ = scalar_uhpc(vals[:, 1] + alpha * sig[:, 0], c)
    cres = max(float(np.max(np.abs(sig[:, 0]-f0c))), float(np.max(np.abs(sig[:, 1]-f1c))))
    ok = bool(np.isfinite(cres) and cres <= 1e-8)
    # Recompute scalar tangents at the converged point.  At the rounded
    # compression/tension corner use the centered member of the semismooth
    # generalized derivative, but do not use that member inside the local
    # Newton iteration (doing so can make the one-sided constitutive solve
    # chatter at zero).
    eff0 = vals[:, 0] + alpha * sig[:, 1]
    eff1 = vals[:, 1] + alpha * sig[:, 0]
    _, d0 = scalar_uhpc(eff0, c)
    _, d1 = scalar_uhpc(eff1, c)
    center = 0.5*(c["Ec"] + c["fct"]*np.exp(1.0/c["tension_m"])/c["eps_tp"])
    d0 = np.where(np.abs(eff0) <= 2e-9, center, d0)
    d1 = np.where(np.abs(eff1) <= 2e-9, center, d1)
    det = 1.0 - alpha * alpha * d0 * d1
    det = np.where(np.abs(det) < 1e-12, np.copysign(1e-12, det + 1e-30), det)
    cp = np.empty((e.shape[0], 2, 2))
    cp[:, 0, 0] = d0 / det
    cp[:, 1, 1] = d1 / det
    cp[:, 0, 1] = cp[:, 1, 0] = alpha * d0 * d1 / det
    # Transform stress to global axes.
    sm = np.zeros_like(mats)
    sm[:, 0, 0], sm[:, 1, 1] = sig[:, 0], sig[:, 1]
    sg = vecs @ sm @ np.swapaxes(vecs, 1, 2)
    stress = np.column_stack((sg[:, 0, 0], sg[:, 1, 1], sg[:, 0, 1]))
    if not need_tangent:
        return stress, None, ok and bool(np.all(np.isfinite(stress)))
    tangent = np.empty((e.shape[0], 3, 3))
    bases = (
        np.array([[1.0, 0.0], [0.0, 0.0]]),
        np.array([[0.0, 0.0], [0.0, 1.0]]),
        np.array([[0.0, 0.5], [0.5, 0.0]]),
    )
    gap = vals[:, 1] - vals[:, 0]
    shear_mod = np.where(
        np.abs(gap) > 1e-11,
        (sig[:, 1] - sig[:, 0]) / np.where(np.abs(gap) > 1e-11, gap, 1.0),
        0.5 * (cp[:, 0, 0] + cp[:, 1, 1] - 2.0 * cp[:, 0, 1]),
    )
    vt = np.swapaxes(vecs, 1, 2)
    for j, base in enumerate(bases):
        ep = vt @ base @ vecs
        dsp = np.zeros_like(ep)
        dsp[:, 0, 0] = cp[:, 0, 0] * ep[:, 0, 0] + cp[:, 0, 1] * ep[:, 1, 1]
        dsp[:, 1, 1] = cp[:, 1, 0] * ep[:, 0, 0] + cp[:, 1, 1] * ep[:, 1, 1]
        dsp[:, 0, 1] = dsp[:, 1, 0] = shear_mod * ep[:, 0, 1]
        dsg = vecs @ dsp @ vt
        tangent[:, 0, j] = dsg[:, 0, 0]
        tangent[:, 1, j] = dsg[:, 1, 1]
        tangent[:, 2, j] = dsg[:, 0, 1]
    return stress, tangent, ok and bool(np.all(np.isfinite(tangent)))


def steel_response(strain: np.ndarray, es: float, fy: float) -> tuple[np.ndarray, np.ndarray]:
    trial = es * strain
    stress = np.clip(trial, -fy, fy)
    tangent = np.where(np.abs(trial) < fy, es, 0.0)
    # The exact yield point uses the loading-consistent semismooth derivative.
    on = np.isclose(np.abs(trial), fy, rtol=0.0, atol=1e-10)
    tangent = np.where(on, 0.5 * es, tangent)
    return stress, tangent


def steel_energy(strain: np.ndarray, es: float, fy: float) -> np.ndarray:
    ey = fy / es
    a = np.abs(strain)
    return np.where(a <= ey, 0.5 * es * a * a, fy * a - 0.5 * fy * ey)


def kp_coefficient(m: int, beta: float) -> float:
    # Homogeneous degree-zero expression; scale beta to one to avoid overflow.
    r = float(m) / float(beta)
    r2 = r * r
    num = (
        272*r**16 + 2856*r**14 + 11273*r**12 + 23146*r**10
        + 31506*r**8 + 23146*r**6 + 11273*r**4 + 2856*r2 + 272
    )
    den = r2 * (r2 + 1)**2 * (4*r2 + 1)**2 * (r2 + 4)**2
    return num / den


class CaseModel:
    def __init__(self, case_id: str, case: dict[str, Any], common: dict[str, Any], disc: Discretization):
        self.case_id, self.case, self.common, self.disc = case_id, case, common, disc
        self.ac, self.bc, self.tc = float(case["ac"]), float(case["Bc"]), float(case["tc"])
        pairs = list(index_pairs(disc.level))
        modes = list(global_modes(disc.global_order))
        nu, nv, ne = len(pairs), len(pairs) - 1, len(modes)
        np_, nm_ = len(case["upper_shell"]["widths"]), len(case["lower_shell"]["widths"])
        p = 0
        su = slice(p, p + nu); p += nu
        sv = slice(p, p + nv); p += nv
        se = slice(p, p + ne); p += ne
        sp = slice(p, p + np_); p += np_
        sm = slice(p, p + nm_); p += nm_
        self.layout = Layout(su, sv, se, sp, sm, p, pairs, modes)
        self.mat_c = {
            "fc": float(case["fc"]), "Ec": float(case["Ec"]), "eps_c0": float(case["eps_c0"]),
            "fct": float(case["fct"]), "eps_tp": float(common["UHPC"]["tension_peak_strain"]),
            "tension_m": float(common["UHPC"]["tension_shape_parameter"]),
            "nu_c": float(common["UHPC"]["nu_c"]),
        }
        self.es = float(common["steel"]["E_s"])
        self.nus = float(common["steel"]["nu_s"])
        self.fy = float(case["fy"])
        # R04 observation switch.  It changes no constitutive or equilibrium
        # value; it only retains arrays already evaluated by ``assemble``.
        self.trace_capture = False
        self._prepare_uhpc()
        self._prepare_shells()

    def _prepare_uhpc(self) -> None:
        x, wx = _map_rule(self.disc.uhpc_xy, 0.0, self.ac)
        y, wy = _map_rule(self.disc.uhpc_xy, 0.0, self.bc)
        xx, yy = np.meshgrid(x, y, indexing="ij")
        wxx, wyy = np.meshgrid(wx, wy, indexing="ij")
        self.cx, self.cy, self.cw = xx.ravel(), yy.ravel(), (wxx*wyy).ravel()
        self.cb = inplane_basis(self.layout.pairs, self.cx, self.cy, self.ac, self.bc)
        self.cg = mode_basis(self.layout.modes, self.cx, self.cy, self.ac, self.bc)
        self.cg0 = mode_basis([(1, 1)], self.cx, self.cy, self.ac, self.bc)
        self.cz, self.czw = _map_rule(self.disc.uhpc_z, -self.tc/2.0, self.tc/2.0)

    def _prepare_shells(self) -> None:
        self.shells: list[dict[str, Any]] = []
        for side_name, side_key, asl in (
            ("upper", "upper_shell", self.layout.ap),
            ("lower", "lower_shell", self.layout.am),
        ):
            sh = self.case[side_key]
            y0 = 0.0
            z = (self.tc / 2.0 + float(sh["ts"]) / 2.0) * (1.0 if side_name == "upper" else -1.0)
            for j, (b, m, a0) in enumerate(zip(sh["widths"], sh["m"], sh["A0"])):
                b, m, a0 = float(b), int(m), float(a0)
                xs, wxs = [], []
                # R03 requires segmentation of every local wave.
                for k in range(m):
                    xx, ww = _map_rule(self.disc.shell_x_per_wave, k*self.ac/m, (k+1)*self.ac/m)
                    xs.append(xx); wxs.append(ww)
                x = np.concatenate(xs); wx = np.concatenate(wxs)
                yl, wy = _map_rule(self.disc.shell_y, 0.0, b)
                xx, yy = np.meshgrid(x, yl, indexing="ij")
                ww, wwy = np.meshgrid(wx, wy, indexing="ij")
                xf, ylf, wf = xx.ravel(), yy.ravel(), (ww*wwy).ravel()
                yg = y0 + ylf
                ent = {
                    "side": side_name, "local_index": j, "global_index": asl.start + j,
                    "b": b, "m": m, "a0": a0, "ts": float(sh["ts"]), "z": z,
                    "x": xf, "y": yg, "w": wf,
                    "ib": inplane_basis(self.layout.pairs, xf, yg, self.ac, self.bc),
                    "gb": mode_basis(self.layout.modes, xf, yg, self.ac, self.bc),
                    "g0": mode_basis([(1, 1)], xf, yg, self.ac, self.bc),
                    "lb": local_basis(xf, ylf, self.ac, b, m),
                }
                beta = self.ac / b
                ent["kcr"] = 4.0*(3*m**4 + 2*m*m*beta*beta + 3*beta**4)/(3*m*m*beta*beta)
                ent["kp"] = kp_coefficient(m, beta)
                self.shells.append(ent)
                y0 += b

    def zero(self) -> np.ndarray:
        return np.zeros(self.layout.n)

    def _uhpc_kinematics(self, q: np.ndarray, lam: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        l, n, nz = self.layout, self.layout.n, self.cz.size
        ux = self.cb["ux"] @ q[l.u]
        uy = self.cb["uy"] @ q[l.u]
        vx = self.cb["vx"] @ q[l.v]
        vy = self.cb["vy"] @ q[l.v]
        dwx = self.cg["wx"] @ q[l.eta]
        dwy = self.cg["wy"] @ q[l.eta]
        dwxx = self.cg["wxx"] @ q[l.eta]
        dwyy = self.cg["wyy"] @ q[l.eta]
        dwxy = self.cg["wxy"] @ q[l.eta]
        w0x = self.case["eta0"] * self.cg0["wx"][:, 0]
        w0y = self.case["eta0"] * self.cg0["wy"][:, 0]
        nxy = self.cx.size
        strain = np.empty((nz, nxy, 3))
        bmat = np.zeros((nz, nxy, 3, n + 1))
        # The last generalized column is lambda.
        for iz, z in enumerate(self.cz):
            strain[iz, :, 0] = ux - lam + w0x*dwx + 0.5*dwx*dwx - z*dwxx
            strain[iz, :, 1] = vy + w0y*dwy + 0.5*dwy*dwy - z*dwyy
            strain[iz, :, 2] = (
                uy + vx + w0x*dwy + w0y*dwx + dwx*dwy - 2.0*z*dwxy
            )
            bmat[iz, :, 0, l.u] = self.cb["ux"]
            bmat[iz, :, 2, l.u] = self.cb["uy"]
            bmat[iz, :, 1, l.v] = self.cb["vy"]
            bmat[iz, :, 2, l.v] = self.cb["vx"]
            bmat[iz, :, 0, l.eta] = (
                (w0x+dwx)[:, None]*self.cg["wx"] - z*self.cg["wxx"]
            )
            bmat[iz, :, 1, l.eta] = (
                (w0y+dwy)[:, None]*self.cg["wy"] - z*self.cg["wyy"]
            )
            bmat[iz, :, 2, l.eta] = (
                w0x[:, None]*self.cg["wy"] + w0y[:, None]*self.cg["wx"]
                + dwx[:, None]*self.cg["wy"] + dwy[:, None]*self.cg["wx"]
                - 2.0*z*self.cg["wxy"]
            )
            bmat[iz, :, 0, n] = -1.0
        wt = self.czw[:, None] * self.cw[None, :]
        return strain.reshape(-1, 3), bmat.reshape(-1, 3, n+1), wt.ravel()

    def assemble(
        self, q: np.ndarray, lam: float, jacobian: bool = True, energy: bool = False
    ) -> Assembly:
        l, n = self.layout, self.layout.n
        if q.shape != (n,) or not np.all(np.isfinite(q)) or not np.isfinite(lam):
            return Assembly(np.full(n, np.nan), None, None, np.nan, (np.nan,)*3, None, False, {})
        r = np.zeros(n)
        k = np.zeros((n, n+1)) if jacobian else None
        force_c = 0.0
        force_p = 0.0
        force_m = 0.0
        en = 0.0
        valid = True
        # UHPC volume integration.
        ce, cb, cw = self._uhpc_kinematics(q, lam)
        cs, cd, ok = uhpc_plane_stress(ce, self.mat_c, jacobian)
        valid &= ok
        gidx = np.r_[np.arange(l.u.start, l.u.stop), np.arange(l.v.start, l.v.stop),
                     np.arange(l.eta.start, l.eta.stop)]
        bg = cb[:, :, gidx]
        r[gidx] += np.einsum("pki,pk,p->i", bg, cs, cw, optimize=True)
        if jacobian and cd is not None:
            k[np.ix_(gidx, np.arange(n+1))] += np.einsum(
                "pki,pkl,plj,p->ij", bg, cd, cb, cw, optimize=True
            )
            # Geometric second derivative exists only in eta-eta.
            ge = self.cg
            sx = (cs[:, 0]*cw).reshape(self.cz.size, -1).sum(axis=0)
            sy = (cs[:, 1]*cw).reshape(self.cz.size, -1).sum(axis=0)
            st = (cs[:, 2]*cw).reshape(self.cz.size, -1).sum(axis=0)
            khe = (
                ge["wx"].T @ (sx[:, None]*ge["wx"])
                + ge["wy"].T @ (sy[:, None]*ge["wy"])
                + ge["wx"].T @ (st[:, None]*ge["wy"])
                + ge["wy"].T @ (st[:, None]*ge["wx"])
            )
            k[l.eta, l.eta] += khe
        force_c = -float(np.sum(cs[:, 0]*cw)) / self.ac
        if energy:
            en += self._uhpc_energy_line(ce, cw)

        shell_cache: list[dict[str, Any]] = []
        trace_shell: list[dict[str, Any]] = []
        for sh in self.shells:
            ib, gb, lb = sh["ib"], sh["gb"], sh["lb"]
            ux = ib["ux"] @ q[l.u]
            dwx = gb["wx"] @ q[l.eta] + q[sh["global_index"]]*lb["x"]
            w0x = self.case["eta0"]*sh["g0"]["wx"][:, 0] + sh["a0"]*lb["x"]
            # Global composite curvature only. Local plate bending is carried by
            # the cloud/Galerkin row and must not be counted a second time.
            curv = gb["wxx"] @ q[l.eta]
            strain = ux - lam + w0x*dwx + 0.5*dwx*dwx - sh["z"]*curv
            ss, sd = steel_response(strain, self.es, self.fy)
            active = np.r_[np.arange(l.u.start, l.u.stop),
                           np.arange(l.eta.start, l.eta.stop),
                           np.array([sh["global_index"], n])]
            b = np.zeros((strain.size, active.size))
            nu = l.u.stop-l.u.start
            ne = l.eta.stop-l.eta.start
            b[:, :nu] = ib["ux"]
            b[:, nu:nu+ne] = (
                (w0x+dwx)[:, None]*gb["wx"] - sh["z"]*gb["wxx"]
            )
            b[:, nu+ne] = (w0x+dwx)*lb["x"]
            b[:, -1] = -1.0
            rows = np.r_[np.arange(l.u.start, l.u.stop), np.arange(l.eta.start, l.eta.stop)]
            row_local = np.r_[np.arange(nu), np.arange(nu, nu+ne)]
            wt = sh["w"]*sh["ts"]
            r[rows] += np.einsum("pi,p,p->i", b[:, row_local], ss, wt, optimize=True)
            if jacobian:
                k[np.ix_(rows, active)] += np.einsum(
                    "pi,p,pj,p->ij", b[:, row_local], sd, b, wt, optimize=True
                )
                # sigma * H for eta/A columns; only global eta rows enter R_g.
                dshape = np.column_stack((gb["wx"], lb["x"]))
                h = dshape.T @ ((ss*wt)[:, None]*dshape)
                k[l.eta, l.eta] += h[:ne, :ne]
                k[l.eta, sh["global_index"]] += h[:ne, ne]
            fs = -float(np.sum(ss*wt))/self.ac
            if sh["side"] == "upper":
                force_p += fs
            else:
                force_m += fs
            if energy:
                en += float(np.sum(steel_energy(strain, self.es, self.fy)*wt))
            area_w = sh["w"]
            avg_s = float(np.sum(ss*area_w)/(self.ac*sh["b"]))
            if jacobian:
                davg = np.zeros(n+1)
                davg[active] = np.einsum("p,pi,p->i", sd, b, area_w, optimize=True)/(self.ac*sh["b"])
            else:
                davg = None
            shell_cache.append({"sh": sh, "avg_s": avg_s, "davg": davg,
                                "yield_fraction": float(np.mean(np.abs(ss) >= self.fy*(1-1e-12)))})
            if self.trace_capture:
                trace_shell.append({
                    "strain": strain.copy(),
                    "stress": ss.copy(),
                    "tangent": sd.copy(),
                    "weight_volume": wt.copy(),
                    "weight_area": area_w.copy(),
                    "x": sh["x"].copy(),
                    "y": sh["y"].copy(),
                    "z": np.full(strain.size, sh["z"]),
                    "side": np.full(strain.size, 1 if sh["side"] == "upper" else -1, dtype=np.int8),
                    "local_index": np.full(strain.size, sh["local_index"], dtype=np.int32),
                    "global_index": np.full(strain.size, sh["global_index"], dtype=np.int32),
                    "yielded": (np.abs(ss) >= self.fy*(1-1e-12)).astype(np.int8),
                })

        # Replace local-amplitude rows with the unique R03 Galerkin residual.
        local_diag = []
        trace_local = []
        for sc in shell_cache:
            sh, avg_s = sc["sh"], sc["avg_s"]
            gi, a0, a = sh["global_index"], sh["a0"], q[sh["global_index"]]
            ssum = a + a0
            qq = 2.0*a0*a + a*a
            csig = np.pi**2*self.es*sh["ts"]**2/(12.0*(1.0-self.nus**2)*sh["b"]**2)
            hh = sh["kp"]*(1.0-self.nus**2)/sh["ts"]**2
            sigc = -avg_s
            r[gi] = csig*(sh["kcr"]*a + hh*qq*ssum) - sigc*ssum
            if jacobian:
                k[gi, :] = ssum*sc["davg"]  # -S d(sigc)=+S d(avg sigma)
                k[gi, gi] += csig*(sh["kcr"] + hh*(3.0*ssum**2-a0**2)) - sigc
                local_diag.append(float(k[gi, gi]))
            if self.trace_capture:
                trace_local.append({
                    "side": sh["side"],
                    "local_index": sh["local_index"],
                    "global_dof_index": gi,
                    "width_mm": sh["b"],
                    "halfwave_count": sh["m"],
                    "A0_mm": a0,
                    "A_increment_mm": a,
                    "A_total_mm": ssum,
                    "max_local_deflection_mm": float(np.max(np.abs(ssum*sh["lb"]["phi"]))),
                    "average_axial_stress_MPa_tension_positive": avg_s,
                    "average_compressive_stress_MPa": sigc,
                    "local_residual": float(r[gi]),
                    "local_tangent": None if not jacobian else float(k[gi, gi]),
                    "yield_fraction": sc["yield_fraction"],
                    "perfect_trivial_branch": bool(a0 == 0.0 and abs(a) <= 1e-12*self.bc),
                    "near_local_bifurcation": bool(
                        jacobian and abs(float(k[gi, gi])) <=
                        1e-6*max(abs(csig*sh["kcr"]), abs(sigc), 1.0)
                    ),
                })
        force = force_c + force_p + force_m
        diag = {
            "local_diagonal": local_diag,
            "yield_fraction_max": max((x["yield_fraction"] for x in shell_cache), default=0.0),
            "material_valid": valid,
        }
        if self.trace_capture:
            nxy = self.cx.size
            diag["_trace_material"] = {
                "uhpc_strain": ce.copy(),
                "uhpc_stress": cs.copy(),
                "uhpc_tangent": np.asarray(cd if cd is not None else np.empty((0, 3, 3))).copy(),
                "uhpc_weight_volume": cw.copy(),
                "uhpc_x": np.tile(self.cx, self.cz.size),
                "uhpc_y": np.tile(self.cy, self.cz.size),
                "uhpc_z": np.repeat(self.cz, nxy),
                "shell_strain": np.concatenate([x["strain"] for x in trace_shell]),
                "shell_stress": np.concatenate([x["stress"] for x in trace_shell]),
                "shell_tangent": np.concatenate([x["tangent"] for x in trace_shell]),
                "shell_weight_volume": np.concatenate([x["weight_volume"] for x in trace_shell]),
                "shell_weight_area": np.concatenate([x["weight_area"] for x in trace_shell]),
                "shell_x": np.concatenate([x["x"] for x in trace_shell]),
                "shell_y": np.concatenate([x["y"] for x in trace_shell]),
                "shell_z": np.concatenate([x["z"] for x in trace_shell]),
                "shell_side": np.concatenate([x["side"] for x in trace_shell]),
                "shell_local_index": np.concatenate([x["local_index"] for x in trace_shell]),
                "shell_global_index": np.concatenate([x["global_index"] for x in trace_shell]),
                "shell_yielded": np.concatenate([x["yielded"] for x in trace_shell]),
            }
            diag["_trace_local"] = trace_local
        return Assembly(
            r, None if k is None else k[:, :n], None if k is None else k[:, n],
            force, (force_c, force_p, force_m), en if energy else None,
            valid and bool(np.all(np.isfinite(r))) and (k is None or bool(np.all(np.isfinite(k)))),
            diag,
        )

    def _uhpc_energy_line(self, final_strain: np.ndarray, volume_w: np.ndarray) -> float:
        # Conservative line integral int_0^1 sigma(t e):e dt.
        # The line can cross the tensile peak, compressive peak, and a
        # semismooth origin.  A 256-point diagnostic rule keeps even the
        # all-perfect-local Q9V3L8 path below the locked force-closure tolerance
        # without changing the constitutive stress or tangent used by
        # equilibrium.
        tg, tw = _map_rule(256, 0.0, 1.0)
        total = 0.0
        for t, w in zip(tg, tw):
            s, _, ok = uhpc_plane_stress(t*final_strain, self.mat_c, False)
            if not ok:
                return float("nan")
            total += float(w*np.sum((s*final_strain).sum(axis=1)*volume_w))
        return total

    def energy(self, q: np.ndarray, lam: float) -> float:
        out = self.assemble(q, lam, jacobian=False, energy=True)
        return float(out.energy) if out.valid else float("nan")

    def local_perfect_indices(self) -> np.ndarray:
        return np.array([s["global_index"] for s in self.shells if s["a0"] == 0.0], dtype=int)

    def metadata(self) -> dict[str, Any]:
        l = self.layout
        return {
            "case_id": self.case_id, "discretization": self.disc.tag, "n_q": l.n,
            "n_u": l.u.stop-l.u.start, "n_v": l.v.stop-l.v.start,
            "n_eta": l.eta.stop-l.eta.start,
            "n_A_plus": l.ap.stop-l.ap.start, "n_A_minus": l.am.stop-l.am.start,
        }

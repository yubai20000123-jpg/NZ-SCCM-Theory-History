from __future__ import annotations

from dataclasses import replace
from dataclasses import dataclass
import numpy as np
from numpy.polynomial.legendre import leggauss
from numpy.typing import NDArray

from .global_model import (
    BranchCGlobalModel,
    GlobalCommittedState,
    StructuredRectangleMesh,
    U, V, W, WX, WY, WXY,
)
from .hermite16 import Hermite16Rectangle
from .layers import integrate_layers
from .q4 import rectangular_q4_derivatives
from .reinforcement import hermite_beam_operators

FloatArray = NDArray[np.float64]


def transverse_dofs(mesh: StructuredRectangleMesh) -> FloatArray:
    out: list[int] = []
    for n in range(mesh.node_count):
        out.extend((mesh.node_dof(n, W), mesh.node_dof(n, WX), mesh.node_dof(n, WY), mesh.node_dof(n, WXY)))
    return np.asarray(out, dtype=int)


def simply_supported_transverse_free_dofs(mesh: StructuredRectangleMesh) -> FloatArray:
    constrained_w = {
        mesh.node_dof(n, W)
        for edge in ("left", "right", "bottom", "top")
        for n in mesh.edge_nodes(edge)
    }
    return np.asarray([d for d in transverse_dofs(mesh) if d not in constrained_w], dtype=int)


def affine_membrane_q(mesh: StructuredRectangleMesh, ex: float, ey: float, gamma_xy: float = 0.0) -> FloatArray:
    """Nodal Q4 field for constant tensor strain [ex, ey, gamma_xy/2]."""
    q = np.zeros(mesh.ndof, dtype=float)
    for n in range(mesh.node_count):
        x, y = mesh.node_coordinates(n)
        q[mesh.node_dof(n, U)] = ex * x + 0.5 * gamma_xy * y
        q[mesh.node_dof(n, V)] = ey * y + 0.5 * gamma_xy * x
    return q


def _membrane_variation(dnx: FloatArray, dny: FloatArray) -> FloatArray:
    b = np.zeros((8, 2, 2), dtype=float)
    for a in range(4):
        iu = 2 * a
        iv = iu + 1
        b[iu, 0, 0] = dnx[a]
        b[iu, 0, 1] = b[iu, 1, 0] = 0.5 * dny[a]
        b[iv, 1, 1] = dny[a]
        b[iv, 0, 1] = b[iv, 1, 0] = 0.5 * dnx[a]
    return b


def _curvature_variations(op: dict[str, FloatArray]) -> FloatArray:
    bk = np.zeros((16, 2, 2), dtype=float)
    for a in range(16):
        bk[a, 0, 0] = -op["Hxx"][a]
        bk[a, 1, 1] = -op["Hyy"][a]
        bk[a, 0, 1] = bk[a, 1, 0] = -op["Hxy"][a]
    return bk


def _imperfection_variations(op: dict[str, FloatArray], q0: FloatArray) -> FloatArray:
    w0x = float(op["Hx"] @ q0)
    w0y = float(op["Hy"] @ q0)
    bg = np.zeros((16, 2, 2), dtype=float)
    for a in range(16):
        bg[a, 0, 0] = w0x * op["Hx"][a]
        bg[a, 1, 1] = w0y * op["Hy"][a]
        g12 = w0y * op["Hx"][a] + w0x * op["Hy"][a]
        bg[a, 0, 1] = bg[a, 1, 0] = g12
    return bg


def _geometric_stiffness(N: FloatArray, Hx: FloatArray, Hy: FloatArray) -> FloatArray:
    return (
        N[0, 0] * np.outer(Hx, Hx)
        + N[1, 1] * np.outer(Hy, Hy)
        + 2.0 * N[0, 1] * (np.outer(Hx, Hy) + np.outer(Hy, Hx))
    )


def _layers_with_states(model: BranchCGlobalModel, element_state, gp_index: int):
    states = element_state.gauss_layer_states[gp_index]
    return tuple(replace(layer, committed_state=state) for layer, state in zip(model.layers, states))


@dataclass(frozen=True)
class BranchATransverseSystem:
    tangent: FloatArray
    residual_at_zero_increment: FloatArray


def assemble_branch_p_transverse_tangent(
    model: BranchCGlobalModel,
    q_membrane: FloatArray,
    committed_state: GlobalCommittedState | None = None,
) -> FloatArray:
    """Independent Nguyen Branch-P transverse tangent assembled from Ch.4 terms.

    This function does not call the complete-Branch-C element tangent.  It evaluates
    the current membrane state, then independently assembles the Chapter-4 bending
    and initial-stress matrices.  It is valid for the degeneration q0=0, w=0.
    """
    if q_membrane.shape != (model.ndof,):
        raise ValueError("q_membrane size mismatch")
    if np.linalg.norm(model.q0_global) != 0.0:
        raise ValueError("Branch-P degeneration requires q0=0")
    state = committed_state or model.initial_state()
    K = np.zeros((model.ndof, model.ndof), dtype=float)
    gp, gw = leggauss(model.concrete_gauss_order)
    jac_area = model.mesh.hx * model.mesh.hy / 4.0
    plate = Hermite16Rectangle(model.mesh.hx, model.mesh.hy)

    for eidx, nodes in enumerate(model.mesh.concrete_connectivities()):
        dofs = model.mesh.concrete_dofs(nodes)
        qm = q_membrane[dofs[:8]]
        u = qm[0::2]
        v = qm[1::2]
        Kloc = np.zeros((16, 16), dtype=float)
        gidx = 0
        for i, xi in enumerate(gp):
            x = 0.5 * model.mesh.hx * (xi + 1.0)
            for j, eta in enumerate(gp):
                y = 0.5 * model.mesh.hy * (eta + 1.0)
                weight = gw[i] * gw[j] * jac_area
                _, dnx, dny = rectangular_q4_derivatives(model.mesh.hx, model.mesh.hy, xi, eta)
                ux = float(dnx @ u); uy = float(dny @ u)
                vx = float(dnx @ v); vy = float(dny @ v)
                eps0 = np.array([[ux, 0.5 * (uy + vx)], [0.5 * (uy + vx), vy]], dtype=float)
                section = integrate_layers(
                    eps0,
                    np.zeros((2, 2), dtype=float),
                    _layers_with_states(model, state.concrete_states[eidx], gidx),
                )
                op = plate.operators(x, y)
                bk = _curvature_variations(op)
                Kloc += weight * (
                    np.einsum("aij,ijkl,bkl->ab", bk, section.D, bk)
                    + _geometric_stiffness(section.N, op["Hx"], op["Hy"])
                )
                gidx += 1
        tdofs = dofs[8:]
        K[np.ix_(tdofs, tdofs)] += Kloc

    bars = model.reinforcement_elements
    if len(state.reinforcement_states) != len(bars):
        raise ValueError("reinforcement state count mismatch")
    for ridx, (nodes, bar) in enumerate(bars):
        dofs = model.mesh.reinforcement_dofs(nodes, bar.orientation)
        axial = q_membrane[dofs[:2]]
        Bm = np.array([-1.0 / bar.length, 1.0 / bar.length], dtype=float)
        strain = float(Bm @ axial)
        gp1, gw1 = leggauss(bar.gauss_order)
        Kloc = np.zeros((4, 4), dtype=float)
        for k, xi in enumerate(gp1):
            s = 0.5 * bar.length * (xi + 1.0)
            weight = gw1[k] * bar.length / 2.0 * bar.area
            _, B1, B2 = hermite_beam_operators(bar.length, s)
            response = bar.material.update(strain, state.reinforcement_states[ridx].gauss_states[k])
            Kloc += weight * (
                response.tangent * bar.z**2 * np.outer(B2, B2)
                + response.stress * np.outer(B1, B1)
            )
        tdofs = dofs[2:]
        K[np.ix_(tdofs, tdofs)] += Kloc
    return K


def assemble_branch_a_transverse_system(
    model: BranchCGlobalModel,
    q_membrane: FloatArray,
    committed_state: GlobalCommittedState | None = None,
) -> BranchATransverseSystem:
    """Independent small-imperfection Branch-A linearized transverse system.

    The membrane state is frozen.  The tangent retains the current bending and
    initial-stress matrices but omits the O(q0^2) membrane-stiffening terms of the
    complete Branch C.  The residual at zero load-induced transverse displacement is
    the source imperfection/eccentric-layer virtual work.
    """
    if q_membrane.shape != (model.ndof,):
        raise ValueError("q_membrane size mismatch")
    state = committed_state or model.initial_state()
    K = np.zeros((model.ndof, model.ndof), dtype=float)
    r = np.zeros(model.ndof, dtype=float)
    gp, gw = leggauss(model.concrete_gauss_order)
    jac_area = model.mesh.hx * model.mesh.hy / 4.0
    plate = Hermite16Rectangle(model.mesh.hx, model.mesh.hy)

    for eidx, nodes in enumerate(model.mesh.concrete_connectivities()):
        dofs = model.mesh.concrete_dofs(nodes)
        qm = q_membrane[dofs[:8]]
        q0 = model.mesh.q0_element(model.q0_global, nodes)
        u = qm[0::2]; v = qm[1::2]
        Kloc = np.zeros((16, 16), dtype=float)
        rloc = np.zeros(16, dtype=float)
        gidx = 0
        for i, xi in enumerate(gp):
            x = 0.5 * model.mesh.hx * (xi + 1.0)
            for j, eta in enumerate(gp):
                y = 0.5 * model.mesh.hy * (eta + 1.0)
                weight = gw[i] * gw[j] * jac_area
                _, dnx, dny = rectangular_q4_derivatives(model.mesh.hx, model.mesh.hy, xi, eta)
                ux = float(dnx @ u); uy = float(dny @ u)
                vx = float(dnx @ v); vy = float(dny @ v)
                eps0 = np.array([[ux, 0.5 * (uy + vx)], [0.5 * (uy + vx), vy]], dtype=float)
                section = integrate_layers(
                    eps0,
                    np.zeros((2, 2), dtype=float),
                    _layers_with_states(model, state.concrete_states[eidx], gidx),
                )
                op = plate.operators(x, y)
                bk = _curvature_variations(op)
                bg0 = _imperfection_variations(op, q0)
                rloc += weight * (
                    np.einsum("aij,ij->a", bg0, section.N)
                    + np.einsum("aij,ij->a", bk, section.M)
                )
                Kloc += weight * (
                    np.einsum("aij,ijkl,bkl->ab", bk, section.D, bk)
                    + _geometric_stiffness(section.N, op["Hx"], op["Hy"])
                )
                gidx += 1
        tdofs = dofs[8:]
        K[np.ix_(tdofs, tdofs)] += Kloc
        r[tdofs] += rloc

    bars = model.reinforcement_elements
    for ridx, (nodes, bar) in enumerate(bars):
        dofs = model.mesh.reinforcement_dofs(nodes, bar.orientation)
        axial = q_membrane[dofs[:2]]
        q0b = model.mesh.reinforcement_q0(model.q0_global, nodes, bar.orientation)
        Bm = np.array([-1.0 / bar.length, 1.0 / bar.length], dtype=float)
        strain = float(Bm @ axial)
        gp1, gw1 = leggauss(bar.gauss_order)
        Kloc = np.zeros((4, 4), dtype=float)
        rloc = np.zeros(4, dtype=float)
        for k, xi in enumerate(gp1):
            s = 0.5 * bar.length * (xi + 1.0)
            weight = gw1[k] * bar.length / 2.0 * bar.area
            _, B1, B2 = hermite_beam_operators(bar.length, s)
            slope0 = float(B1 @ q0b)
            response = bar.material.update(strain, state.reinforcement_states[ridx].gauss_states[k])
            rloc += weight * response.stress * (slope0 * B1 - bar.z * B2)
            Kloc += weight * (
                response.tangent * bar.z**2 * np.outer(B2, B2)
                + response.stress * np.outer(B1, B1)
            )
        tdofs = dofs[2:]
        K[np.ix_(tdofs, tdofs)] += Kloc
        r[tdofs] += rloc
    return BranchATransverseSystem(tangent=K, residual_at_zero_increment=r)


def smallest_positive_linear_buckling_factor(K0: FloatArray, K1: FloatArray, free: FloatArray) -> tuple[float, FloatArray]:
    """Solve det(K0 + lambda*(K1-K0))=0 on the supplied transverse DOFs."""
    A = K0[np.ix_(free, free)]
    G = (K1 - K0)[np.ix_(free, free)]
    eigvals, eigvecs = np.linalg.eig(np.linalg.solve(A, -G))
    candidates: list[tuple[float, int]] = []
    for i, mu in enumerate(eigvals):
        if abs(mu.imag) <= 1.0e-9 * max(1.0, abs(mu.real)) and mu.real > 0.0:
            candidates.append((1.0 / float(mu.real), i))
    if not candidates:
        raise RuntimeError("no positive Branch-P buckling factor found")
    lam, idx = min(candidates, key=lambda x: x[0])
    mode = np.real(eigvecs[:, idx])
    mode /= np.linalg.norm(mode)
    return lam, mode

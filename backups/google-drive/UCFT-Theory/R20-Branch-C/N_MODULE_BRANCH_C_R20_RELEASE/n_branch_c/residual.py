from __future__ import annotations

from dataclasses import dataclass, replace
from functools import cached_property
from typing import Any

import numpy as np
from numpy.polynomial.legendre import leggauss
from numpy.typing import NDArray

from .hermite16 import Hermite16Rectangle
from .kinematics import KinematicPoint, strain_tensor
from .layers import ConcreteLayer, SectionResponse, integrate_layers
from .q4 import rectangular_q4_derivatives

FloatArray = NDArray[np.float64]


def _contract2(a: FloatArray, b: FloatArray) -> float:
    return float(np.einsum("ij,ij->", a, b))


def _contract4(a: FloatArray, c: FloatArray, b: FloatArray) -> float:
    return float(np.einsum("ij,ijkl,kl->", a, c, b))


@dataclass(frozen=True)
class ElementLoad:
    """Nguyen Eq. (6.36) element load vector R0 split by field."""

    membrane: FloatArray
    transverse: FloatArray

    def __post_init__(self) -> None:
        if self.membrane.shape != (8,):
            raise ValueError("membrane load must have 8 entries")
        if self.transverse.shape != (16,):
            raise ValueError("transverse load must have 16 entries")

    @classmethod
    def zero(cls) -> "ElementLoad":
        return cls(np.zeros(8, dtype=float), np.zeros(16, dtype=float))

    @property
    def vector(self) -> FloatArray:
        return np.concatenate((self.membrane, self.transverse))


@dataclass(frozen=True)
class ElementCommittedState:
    """Committed layer states at every in-plane Gauss point.

    Ordering follows the deterministic tensor-product Gauss loop in
    :meth:`BranchCConcreteRectangle.evaluate`.
    """

    gauss_layer_states: tuple[tuple[Any, ...], ...]


@dataclass(frozen=True)
class ElementEvaluation:
    residual: FloatArray
    tangent: FloatArray
    residual_lambda: FloatArray
    internal_membrane: FloatArray
    internal_transverse: FloatArray
    trial_state: ElementCommittedState
    source_states: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class BranchCConcreteRectangle:
    """Nguyen complete-Branch-C layered concrete rectangle.

    The element retains the Chapter-4 Q4 in-plane interpolation and the four-node,
    16-DOF bicubic Hermite out-of-plane interpolation.  Its internal virtual work is
    the direct discrete form of Chapter-6 Eqs. (6.27)-(6.36); no Branch-A tangent
    equation is used.

    DOF ordering
    ------------
    ``q[:8]``  = [u1,v1,u2,v2,u3,v3,u4,v4]
    ``q[8:]``  = [w,wx,wy,wxy] at the four nodes in counter-clockwise order.
    """

    hx: float
    hy: float
    layers: tuple[ConcreteLayer, ...]
    q0: FloatArray
    gauss_order: int = 3

    def __post_init__(self) -> None:
        if self.hx <= 0.0 or self.hy <= 0.0:
            raise ValueError("element dimensions must be positive")
        if not self.layers:
            raise ValueError("at least one concrete layer is required")
        if self.q0.shape != (16,):
            raise ValueError("q0 must contain 16 Hermite imperfection DOFs")
        if self.gauss_order < 2:
            raise ValueError("Nguyen element integration requires at least 2x2 points")

    @cached_property
    def plate(self) -> Hermite16Rectangle:
        return Hermite16Rectangle(self.hx, self.hy)

    @property
    def ndof(self) -> int:
        return 24

    @property
    def gauss_point_count(self) -> int:
        return self.gauss_order * self.gauss_order

    def initial_state(self) -> ElementCommittedState:
        layer_states = tuple(layer.committed_state for layer in self.layers)
        return ElementCommittedState(
            gauss_layer_states=tuple(layer_states for _ in range(self.gauss_point_count))
        )

    def _layers_at(self, states: tuple[Any, ...]) -> tuple[ConcreteLayer, ...]:
        if len(states) != len(self.layers):
            raise ValueError("layer state count does not match layer definitions")
        return tuple(replace(layer, committed_state=state) for layer, state in zip(self.layers, states))

    @staticmethod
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

    @staticmethod
    def _out_of_plane_variations(
        hx: FloatArray,
        hy: FloatArray,
        hxx: FloatArray,
        hyy: FloatArray,
        hxy: FloatArray,
        total_wx: float,
        total_wy: float,
    ) -> tuple[FloatArray, FloatArray]:
        bg = np.zeros((16, 2, 2), dtype=float)
        bk = np.zeros_like(bg)
        for a in range(16):
            bg[a, 0, 0] = total_wx * hx[a]
            bg[a, 1, 1] = total_wy * hy[a]
            # Nguyen Eq. (6.5) uses tensor epsilon_12; the geometric terms do not
            # carry an additional one-half factor.
            g12 = total_wy * hx[a] + total_wx * hy[a]
            bg[a, 0, 1] = bg[a, 1, 0] = g12

            bk[a, 0, 0] = -hxx[a]
            bk[a, 1, 1] = -hyy[a]
            bk[a, 0, 1] = bk[a, 1, 0] = -hxy[a]
        return bg, bk

    @staticmethod
    def _geometric_stiffness(n: FloatArray, hx: FloatArray, hy: FloatArray) -> FloatArray:
        # Exact second variation of the nonlinear terms in Nguyen Eq. (6.3),
        # contracted with the current membrane resultant tensor.
        return (
            n[0, 0] * np.outer(hx, hx)
            + n[1, 1] * np.outer(hy, hy)
            + 2.0 * n[0, 1] * (np.outer(hx, hy) + np.outer(hy, hx))
        )

    def evaluate(
        self,
        q: FloatArray,
        *,
        load_factor: float = 0.0,
        load: ElementLoad | None = None,
        committed_state: ElementCommittedState | None = None,
    ) -> ElementEvaluation:
        if q.shape != (24,):
            raise ValueError("q must contain 24 element DOFs")
        load = load or ElementLoad.zero()
        committed = committed_state or self.initial_state()
        if len(committed.gauss_layer_states) != self.gauss_point_count:
            raise ValueError("committed Gauss-state count is inconsistent")

        qm = q[:8]
        qw = q[8:]
        u = qm[0::2]
        v = qm[1::2]
        plate = self.plate
        gp, gw = leggauss(self.gauss_order)
        jac_area = self.hx * self.hy / 4.0

        rm = np.zeros(8, dtype=float)
        rw = np.zeros(16, dtype=float)
        kmm = np.zeros((8, 8), dtype=float)
        kmw = np.zeros((8, 16), dtype=float)
        kwm = np.zeros((16, 8), dtype=float)
        kww = np.zeros((16, 16), dtype=float)
        trial_states: list[tuple[Any, ...]] = []
        source_states: list[tuple[str, ...]] = []

        gindex = 0
        for i, xi in enumerate(gp):
            x = 0.5 * self.hx * (xi + 1.0)
            for j, eta in enumerate(gp):
                y = 0.5 * self.hy * (eta + 1.0)
                weight = gw[i] * gw[j] * jac_area
                _, dnx, dny = rectangular_q4_derivatives(self.hx, self.hy, xi, eta)
                op = plate.operators(x, y)

                ux = float(dnx @ u)
                uy = float(dny @ u)
                vx = float(dnx @ v)
                vy = float(dny @ v)
                wx = float(op["Hx"] @ qw)
                wy = float(op["Hy"] @ qw)
                wxx = float(op["Hxx"] @ qw)
                wyy = float(op["Hyy"] @ qw)
                wxy = float(op["Hxy"] @ qw)
                w0x = float(op["Hx"] @ self.q0)
                w0y = float(op["Hy"] @ self.q0)

                kin = KinematicPoint(
                    ux=ux, uy=uy, vx=vx, vy=vy,
                    wx=wx, wy=wy, wxx=wxx, wyy=wyy, wxy=wxy,
                    w0x=w0x, w0y=w0y, z=0.0,
                )
                eps0 = strain_tensor(kin)
                kappa = np.array([[-wxx, -wxy], [-wxy, -wyy]], dtype=float)
                local_layers = self._layers_at(committed.gauss_layer_states[gindex])
                section: SectionResponse = integrate_layers(eps0, kappa, local_layers)
                trial_states.append(section.trial_states)
                source_states.append(section.source_states)

                bm = self._membrane_variation(dnx, dny)
                total_wx = wx + w0x
                total_wy = wy + w0y
                bg, bk = self._out_of_plane_variations(
                    op["Hx"], op["Hy"], op["Hxx"], op["Hyy"], op["Hxy"],
                    total_wx, total_wy,
                )

                rm += weight * np.einsum("aij,ij->a", bm, section.N)
                rw += weight * (
                    np.einsum("aij,ij->a", bg, section.N)
                    + np.einsum("aij,ij->a", bk, section.M)
                )

                kmm += weight * np.einsum("aij,ijkl,bkl->ab", bm, section.A, bm)
                kmw += weight * (
                    np.einsum("aij,ijkl,bkl->ab", bm, section.A, bg)
                    + np.einsum("aij,ijkl,bkl->ab", bm, section.B, bk)
                )
                kwm += weight * (
                    np.einsum("aij,ijkl,bkl->ab", bg, section.A, bm)
                    + np.einsum("aij,ijkl,bkl->ab", bk, section.B, bm)
                )
                kww += weight * (
                    np.einsum("aij,ijkl,bkl->ab", bg, section.A, bg)
                    + np.einsum("aij,ijkl,bkl->ab", bg, section.B, bk)
                    + np.einsum("aij,ijkl,bkl->ab", bk, section.B, bg)
                    + np.einsum("aij,ijkl,bkl->ab", bk, section.D, bk)
                    + self._geometric_stiffness(section.N, op["Hx"], op["Hy"])
                )
                gindex += 1

        internal = np.concatenate((rm, rw))
        residual = internal - load_factor * load.vector
        tangent = np.block([[kmm, kmw], [kwm, kww]])
        return ElementEvaluation(
            residual=residual,
            tangent=tangent,
            residual_lambda=-load.vector,
            internal_membrane=rm,
            internal_transverse=rw,
            trial_state=ElementCommittedState(tuple(trial_states)),
            source_states=tuple(source_states),
        )

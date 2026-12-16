from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.polynomial.legendre import leggauss
from numpy.typing import NDArray

from .materials import BilinearSteel, NguyenSteelState

FloatArray = NDArray[np.float64]
Orientation = Literal["x", "y"]


def _hermite_operators(length: float, s: float) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Cubic beam interpolation [H, dH/ds, d2H/ds2].

    The nodal order is ``[w1, slope1, w2, slope2]``, matching Nguyen
    Eqs. (4.21)-(4.28).  ``s`` is the physical coordinate on [0, length].
    """
    if length <= 0.0:
        raise ValueError("reinforcement length must be positive")
    if not (0.0 <= s <= length):
        raise ValueError("reinforcement evaluation point lies outside the element")
    r = s / length
    H = np.array([
        1.0 - 3.0 * r**2 + 2.0 * r**3,
        length * (r - 2.0 * r**2 + r**3),
        3.0 * r**2 - 2.0 * r**3,
        length * (-r**2 + r**3),
    ], dtype=float)
    B1 = np.array([
        (-6.0 * r + 6.0 * r**2) / length,
        1.0 - 4.0 * r + 3.0 * r**2,
        (6.0 * r - 6.0 * r**2) / length,
        -2.0 * r + 3.0 * r**2,
    ], dtype=float)
    B2 = np.array([
        (-6.0 + 12.0 * r) / length**2,
        (-4.0 + 6.0 * r) / length,
        (6.0 - 12.0 * r) / length**2,
        (-2.0 + 6.0 * r) / length,
    ], dtype=float)
    return H, B1, B2


@dataclass(frozen=True)
class ReinforcementCommittedState:
    gauss_states: tuple[NguyenSteelState, ...]


@dataclass(frozen=True)
class ReinforcementEvaluation:
    residual: FloatArray
    tangent: FloatArray
    trial_state: ReinforcementCommittedState
    strains: tuple[float, ...]
    stresses: tuple[float, ...]


@dataclass(frozen=True)
class BranchCReinforcementBeam:
    """Nguyen discrete two-node reinforcement contribution to complete Branch C.

    Source closure:
    - Chapter 4 Eqs. (4.21)-(4.28): two-node cubic beam interpolation;
    - Chapter 4 Eqs. (4.30)-(4.38): perfect-bond layer at distance ``z`` and
      the material/stability terms;
    - Chapter 6 Eq. (6.3): full axial strain relative to the initial imperfection.

    Local DOF order is ``[a1, a2, w1, slope1, w2, slope2]`` where ``a`` is
    ``u`` for x-bars and ``v`` for y-bars.  This is not a new beam theory: it is
    the Chapter-4 discrete bar tied to the Chapter-6 plate kinematics.
    """

    length: float
    area: float
    z: float
    orientation: Orientation
    material: BilinearSteel
    q0_beam: FloatArray
    gauss_order: int = 3

    def __post_init__(self) -> None:
        if self.length <= 0.0 or self.area <= 0.0:
            raise ValueError("reinforcement length and area must be positive")
        if self.orientation not in ("x", "y"):
            raise ValueError("orientation must be 'x' or 'y'")
        if self.q0_beam.shape != (4,):
            raise ValueError("q0_beam must be [w1,slope1,w2,slope2]")
        if self.gauss_order < 2:
            raise ValueError("reinforcement integration requires at least two Gauss points")

    @property
    def ndof(self) -> int:
        return 6

    @property
    def gauss_point_count(self) -> int:
        return self.gauss_order

    def initial_state(self) -> ReinforcementCommittedState:
        return ReinforcementCommittedState(
            tuple(NguyenSteelState() for _ in range(self.gauss_point_count))
        )

    def evaluate(
        self,
        q: FloatArray,
        *,
        committed_state: ReinforcementCommittedState | None = None,
    ) -> ReinforcementEvaluation:
        if q.shape != (6,):
            raise ValueError("reinforcement q must have 6 entries")
        committed = committed_state or self.initial_state()
        if len(committed.gauss_states) != self.gauss_point_count:
            raise ValueError("reinforcement Gauss-state count is inconsistent")

        axial = q[:2]
        wb = q[2:]
        Bm = np.array([-1.0 / self.length, 1.0 / self.length], dtype=float)
        gp, gw = leggauss(self.gauss_order)
        jac = self.length / 2.0

        residual = np.zeros(6, dtype=float)
        tangent = np.zeros((6, 6), dtype=float)
        trial_states: list[NguyenSteelState] = []
        strains: list[float] = []
        stresses: list[float] = []

        for k, xi in enumerate(gp):
            s = 0.5 * self.length * (xi + 1.0)
            weight = gw[k] * jac * self.area
            _, B1, B2 = _hermite_operators(self.length, s)
            slope = float(B1 @ wb)
            slope0 = float(B1 @ self.q0_beam)
            curvature = float(B2 @ wb)
            strain = float(Bm @ axial + slope0 * slope + 0.5 * slope * slope - self.z * curvature)
            response = self.material.update(strain, committed.gauss_states[k])

            Be = np.zeros(6, dtype=float)
            Be[:2] = Bm
            Be[2:] = (slope0 + slope) * B1 - self.z * B2
            G = np.zeros((6, 6), dtype=float)
            G[2:, 2:] = np.outer(B1, B1)

            residual += weight * response.stress * Be
            tangent += weight * (
                response.tangent * np.outer(Be, Be) + response.stress * G
            )
            trial_states.append(response.trial_state)
            strains.append(strain)
            stresses.append(response.stress)

        return ReinforcementEvaluation(
            residual=residual,
            tangent=tangent,
            trial_state=ReinforcementCommittedState(tuple(trial_states)),
            strains=tuple(strains),
            stresses=tuple(stresses),
        )


def hermite_beam_operators(length: float, s: float) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Public audit wrapper for Nguyen Eqs. (4.21)-(4.28)."""
    return _hermite_operators(length, s)

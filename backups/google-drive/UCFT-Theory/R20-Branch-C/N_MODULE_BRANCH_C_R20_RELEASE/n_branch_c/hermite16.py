from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
import numpy as np
from numpy.typing import NDArray


FloatArray = NDArray[np.float64]

POWERS = (
    (0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2), (3, 0), (2, 1),
    (1, 2), (0, 3), (3, 1), (2, 2), (1, 3), (3, 2), (2, 3), (3, 3),
)


def _poly(x: float, y: float) -> tuple[FloatArray, ...]:
    values = [[] for _ in range(6)]
    for i, j in POWERS:
        values[0].append(x**i * y**j)
        values[1].append(i * x ** (i - 1) * y**j if i else 0.0)
        values[2].append(j * x**i * y ** (j - 1) if j else 0.0)
        values[3].append(i * (i - 1) * x ** (i - 2) * y**j if i >= 2 else 0.0)
        values[4].append(j * (j - 1) * x**i * y ** (j - 2) if j >= 2 else 0.0)
        values[5].append(i * j * x ** (i - 1) * y ** (j - 1) if i and j else 0.0)
    return tuple(np.asarray(v, dtype=float) for v in values)


@dataclass(frozen=True)
class Hermite16Rectangle:
    """Nguyen four-node, 16-DOF rectangular out-of-plane element kernel.

    Nodal ordering is counter-clockwise from (0,0):
    [w, w_x, w_y, w_xy] at each of four nodes.
    """

    hx: float
    hy: float

    def __post_init__(self) -> None:
        if self.hx <= 0.0 or self.hy <= 0.0:
            raise ValueError("Element dimensions must be positive")

    @cached_property
    def connectivity_inverse(self) -> FloatArray:
        rows: list[FloatArray] = []
        for x, y in ((0.0, 0.0), (self.hx, 0.0), (self.hx, self.hy), (0.0, self.hy)):
            p, px, py, _, _, pxy = _poly(x, y)
            rows.extend((p, px, py, pxy))
        return np.linalg.inv(np.vstack(rows))

    def operators(self, x: float, y: float) -> dict[str, FloatArray]:
        if not (0.0 <= x <= self.hx and 0.0 <= y <= self.hy):
            raise ValueError("Evaluation point lies outside the rectangle")
        p, px, py, pxx, pyy, pxy = _poly(x, y)
        ci = self.connectivity_inverse
        return {
            "H": p @ ci,
            "Hx": px @ ci,
            "Hy": py @ ci,
            "Hxx": pxx @ ci,
            "Hyy": pyy @ ci,
            "Hxy": pxy @ ci,
        }

    def evaluate(self, q: FloatArray, x: float, y: float) -> dict[str, float]:
        if q.shape != (16,):
            raise ValueError("q must contain 16 nodal DOFs")
        op = self.operators(x, y)
        return {name: float(row @ q) for name, row in op.items()}

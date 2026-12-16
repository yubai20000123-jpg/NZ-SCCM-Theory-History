from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def q4_shape(xi: float, eta: float) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Return Q4 shape functions and natural-coordinate derivatives."""
    N = 0.25 * np.array([
        (1 - xi) * (1 - eta),
        (1 + xi) * (1 - eta),
        (1 + xi) * (1 + eta),
        (1 - xi) * (1 + eta),
    ])
    dN_dxi = 0.25 * np.array([-(1 - eta), 1 - eta, 1 + eta, -(1 + eta)])
    dN_deta = 0.25 * np.array([-(1 - xi), -(1 + xi), 1 + xi, 1 - xi])
    return N, dN_dxi, dN_deta


def rectangular_q4_derivatives(hx: float, hy: float, xi: float, eta: float) -> tuple[FloatArray, FloatArray, FloatArray]:
    if hx <= 0.0 or hy <= 0.0:
        raise ValueError("Element dimensions must be positive")
    N, dxi, deta = q4_shape(xi, eta)
    return N, dxi * (2.0 / hx), deta * (2.0 / hy)

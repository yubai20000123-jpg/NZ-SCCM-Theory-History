from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def directional_derivative(fun, x: FloatArray, p: FloatArray, h: float = 1e-7) -> FloatArray:
    return (fun(x + h * p) - fun(x - h * p)) / (2.0 * h)


def relative_error(a: FloatArray, b: FloatArray) -> float:
    return float(np.linalg.norm(a - b) / (1.0 + np.linalg.norm(a) + np.linalg.norm(b)))

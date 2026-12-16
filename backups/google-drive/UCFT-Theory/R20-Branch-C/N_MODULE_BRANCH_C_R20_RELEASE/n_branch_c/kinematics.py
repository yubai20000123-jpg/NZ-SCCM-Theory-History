from __future__ import annotations

from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray


FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class KinematicPoint:
    """Source-native point kinematics for Nguyen Eq. (6.3).

    The variables ``wx, wy, wxx, wyy, wxy`` are derivatives of the load-induced
    displacement w_m. ``w0x, w0y`` are derivatives of the stress-free initial
    imperfection w_0. Strains are stored as the symmetric tensor, not engineering
    Voigt shear, which removes factor-of-two ambiguity.
    """

    ux: float
    uy: float
    vx: float
    vy: float
    wx: float
    wy: float
    wxx: float
    wyy: float
    wxy: float
    w0x: float
    w0y: float
    z: float


def strain_tensor(k: KinematicPoint) -> FloatArray:
    """Return the 2x2 strain tensor exactly corresponding to Nguyen Eq. (6.3)."""

    e11 = k.ux - k.z * k.wxx + 0.5 * k.wx**2 + k.w0x * k.wx
    e22 = k.vy - k.z * k.wyy + 0.5 * k.wy**2 + k.w0y * k.wy
    e12 = (
        0.5 * (k.uy + k.vx)
        - k.z * k.wxy
        + k.wx * k.wy
        + k.w0x * k.wy
        + k.w0y * k.wx
    )
    return np.array([[e11, e12], [e12, e22]], dtype=float)


def strain_variation(
    k: KinematicPoint,
    *,
    dux: float = 0.0,
    duy: float = 0.0,
    dvx: float = 0.0,
    dvy: float = 0.0,
    dwx: float = 0.0,
    dwy: float = 0.0,
    dwxx: float = 0.0,
    dwyy: float = 0.0,
    dwxy: float = 0.0,
) -> FloatArray:
    """Exact first variation of Nguyen Eq. (6.3), consistent with Eq. (6.5)."""

    de11 = dux - k.z * dwxx + (k.wx + k.w0x) * dwx
    de22 = dvy - k.z * dwyy + (k.wy + k.w0y) * dwy
    de12 = (
        0.5 * (duy + dvx)
        - k.z * dwxy
        + (k.wy + k.w0y) * dwx
        + (k.wx + k.w0x) * dwy
    )
    return np.array([[de11, de12], [de12, de22]], dtype=float)


def engineering_voigt(eps: FloatArray) -> FloatArray:
    """Convert tensor strain to [eps_x, eps_y, gamma_xy]."""

    if eps.shape != (2, 2):
        raise ValueError("eps must be a 2x2 tensor")
    return np.array([eps[0, 0], eps[1, 1], 2.0 * eps[0, 1]], dtype=float)

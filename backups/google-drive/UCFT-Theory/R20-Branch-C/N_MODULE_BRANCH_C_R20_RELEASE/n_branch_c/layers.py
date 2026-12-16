from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import numpy as np
from numpy.typing import NDArray

from .materials import PlaneStressMaterial, MaterialResponse

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class ConcreteLayer:
    z_bottom: float
    z_top: float
    material: PlaneStressMaterial
    committed_state: Any = None

    @property
    def z_mid(self) -> float:
        return 0.5 * (self.z_bottom + self.z_top)

    @property
    def thickness(self) -> float:
        return self.z_top - self.z_bottom

    @property
    def first_moment(self) -> float:
        return 0.5 * (self.z_top**2 - self.z_bottom**2)

    @property
    def second_moment(self) -> float:
        return (self.z_top**3 - self.z_bottom**3) / 3.0


@dataclass(frozen=True)
class SectionResponse:
    N: FloatArray       # 2x2 membrane resultant tensor
    M: FloatArray       # 2x2 moment resultant tensor
    A: FloatArray       # 4th-order dN/deps0
    B: FloatArray       # 4th-order dN/dkappa = dM/deps0 for layer-constant tangent
    D: FloatArray       # 4th-order dM/dkappa
    trial_states: tuple[Any, ...]
    source_states: tuple[str, ...]


def integrate_layers(eps0: FloatArray, kappa: FloatArray, layers: tuple[ConcreteLayer, ...]) -> SectionResponse:
    """Nguyen Ch.6 layered section integration.

    Stress is evaluated at each layer midpoint, while the layer-constant source tangent
    is integrated with exact zeroth, first and second thickness moments.
    """
    if eps0.shape != (2, 2) or kappa.shape != (2, 2):
        raise ValueError("eps0 and kappa must be 2x2")
    N = np.zeros((2, 2), dtype=float)
    M = np.zeros((2, 2), dtype=float)
    A = np.zeros((2, 2, 2, 2), dtype=float)
    B = np.zeros_like(A)
    D = np.zeros_like(A)
    states: list[Any] = []
    labels: list[str] = []
    for layer in layers:
        if layer.thickness <= 0.0:
            raise ValueError("Layer thickness must be positive")
        z = layer.z_mid
        eps = eps0 + z * kappa
        r: MaterialResponse = layer.material.update(eps, layer.committed_state)
        dz = layer.thickness
        iz = layer.first_moment
        iz2 = layer.second_moment
        # Nguyen Ch.6 assumes stress varies linearly through each layer.  The
        # material routine is evaluated at the layer mid-surface, and its current
        # tangent supplies the within-layer linear stress gradient caused by kappa.
        # This restores exact membrane/bending resultants for a linear material even
        # with a single layer and is consistent with the A/B/D linearization below.
        sigma_gradient = np.einsum("ijkl,kl->ij", r.tangent, kappa)
        N += r.stress * dz
        M += r.stress * iz + sigma_gradient * (iz2 - z * iz)
        A += r.tangent * dz
        B += r.tangent * iz
        D += r.tangent * iz2
        states.append(r.trial_state)
        labels.append(r.source_state)
    return SectionResponse(N=N, M=M, A=A, B=B, D=D, trial_states=tuple(states), source_states=tuple(labels))

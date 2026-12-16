from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from typing import Iterable

import numpy as np
from numpy.typing import NDArray

from .layers import ConcreteLayer
from .residual import BranchCConcreteRectangle, ElementCommittedState
from .reinforcement import (
    BranchCReinforcementBeam,
    ReinforcementCommittedState,
)
from .materials import BilinearSteel

FloatArray = NDArray[np.float64]

# Global nodal DOF order.  It preserves the two Nguyen fields without changing
# either interpolation: Q4 uses U,V and Hermite16 uses W,WX,WY,WXY.
U, V, W, WX, WY, WXY = range(6)
DOFS_PER_NODE = 6


@dataclass(frozen=True)
class StructuredRectangleMesh:
    length_x: float
    length_y: float
    nx: int
    ny: int

    def __post_init__(self) -> None:
        if self.length_x <= 0.0 or self.length_y <= 0.0:
            raise ValueError("mesh dimensions must be positive")
        if self.nx < 1 or self.ny < 1:
            raise ValueError("mesh subdivisions must be positive")

    @property
    def node_count(self) -> int:
        return (self.nx + 1) * (self.ny + 1)

    @property
    def element_count(self) -> int:
        return self.nx * self.ny

    @property
    def hx(self) -> float:
        return self.length_x / self.nx

    @property
    def hy(self) -> float:
        return self.length_y / self.ny

    @property
    def ndof(self) -> int:
        return DOFS_PER_NODE * self.node_count

    def node_id(self, ix: int, iy: int) -> int:
        if not (0 <= ix <= self.nx and 0 <= iy <= self.ny):
            raise IndexError("node index outside mesh")
        return iy * (self.nx + 1) + ix

    def node_coordinates(self, node: int) -> tuple[float, float]:
        if not (0 <= node < self.node_count):
            raise IndexError("node outside mesh")
        iy, ix = divmod(node, self.nx + 1)
        return ix * self.hx, iy * self.hy

    def element_nodes(self, ex: int, ey: int) -> tuple[int, int, int, int]:
        if not (0 <= ex < self.nx and 0 <= ey < self.ny):
            raise IndexError("element outside mesh")
        n1 = self.node_id(ex, ey)
        n2 = self.node_id(ex + 1, ey)
        n3 = self.node_id(ex + 1, ey + 1)
        n4 = self.node_id(ex, ey + 1)
        return n1, n2, n3, n4

    def concrete_connectivities(self) -> tuple[tuple[int, int, int, int], ...]:
        return tuple(
            self.element_nodes(ex, ey)
            for ey in range(self.ny)
            for ex in range(self.nx)
        )

    def edge_nodes(self, edge: str) -> tuple[int, ...]:
        if edge == "left":
            return tuple(self.node_id(0, iy) for iy in range(self.ny + 1))
        if edge == "right":
            return tuple(self.node_id(self.nx, iy) for iy in range(self.ny + 1))
        if edge == "bottom":
            return tuple(self.node_id(ix, 0) for ix in range(self.nx + 1))
        if edge == "top":
            return tuple(self.node_id(ix, self.ny) for ix in range(self.nx + 1))
        raise ValueError("edge must be left/right/bottom/top")

    def node_dof(self, node: int, component: int) -> int:
        if not (0 <= node < self.node_count and 0 <= component < DOFS_PER_NODE):
            raise IndexError("invalid node/component")
        return DOFS_PER_NODE * node + component

    def concrete_dofs(self, nodes: tuple[int, int, int, int]) -> FloatArray:
        membrane: list[int] = []
        transverse: list[int] = []
        for n in nodes:
            membrane.extend((self.node_dof(n, U), self.node_dof(n, V)))
        for n in nodes:
            transverse.extend((
                self.node_dof(n, W), self.node_dof(n, WX),
                self.node_dof(n, WY), self.node_dof(n, WXY),
            ))
        return np.asarray(membrane + transverse, dtype=int)

    def q0_element(self, q0_global: FloatArray, nodes: tuple[int, int, int, int]) -> FloatArray:
        if q0_global.shape != (self.ndof,):
            raise ValueError("q0_global has inconsistent size")
        out: list[float] = []
        for n in nodes:
            out.extend((
                q0_global[self.node_dof(n, W)],
                q0_global[self.node_dof(n, WX)],
                q0_global[self.node_dof(n, WY)],
                q0_global[self.node_dof(n, WXY)],
            ))
        return np.asarray(out, dtype=float)

    def reinforcement_segments(self, orientation: str) -> tuple[tuple[int, int], ...]:
        if orientation == "x":
            return tuple(
                (self.node_id(ix, iy), self.node_id(ix + 1, iy))
                for iy in range(self.ny + 1)
                for ix in range(self.nx)
            )
        if orientation == "y":
            return tuple(
                (self.node_id(ix, iy), self.node_id(ix, iy + 1))
                for ix in range(self.nx + 1)
                for iy in range(self.ny)
            )
        raise ValueError("orientation must be x or y")

    def reinforcement_line_segments(self, orientation: str, line_index: int) -> tuple[tuple[int, int], ...]:
        """Segments on one source discrete reinforcement line.

        Nguyen Fig. 5.2 places equivalent beam elements on every concrete-element
        grid line.  The line index is ``iy`` for x-oriented bars and ``ix`` for
        y-oriented bars.  This method changes only the source input mapping; the
        Chapter-4 beam element remains unchanged.
        """
        if orientation == "x":
            if not (0 <= line_index <= self.ny):
                raise IndexError("x-bar line outside mesh")
            return tuple(
                (self.node_id(ix, line_index), self.node_id(ix + 1, line_index))
                for ix in range(self.nx)
            )
        if orientation == "y":
            if not (0 <= line_index <= self.nx):
                raise IndexError("y-bar line outside mesh")
            return tuple(
                (self.node_id(line_index, iy), self.node_id(line_index, iy + 1))
                for iy in range(self.ny)
            )
        raise ValueError("orientation must be x or y")

    def reinforcement_dofs(self, nodes: tuple[int, int], orientation: str) -> FloatArray:
        n1, n2 = nodes
        if orientation == "x":
            return np.asarray([
                self.node_dof(n1, U), self.node_dof(n2, U),
                self.node_dof(n1, W), self.node_dof(n1, WX),
                self.node_dof(n2, W), self.node_dof(n2, WX),
            ], dtype=int)
        if orientation == "y":
            return np.asarray([
                self.node_dof(n1, V), self.node_dof(n2, V),
                self.node_dof(n1, W), self.node_dof(n1, WY),
                self.node_dof(n2, W), self.node_dof(n2, WY),
            ], dtype=int)
        raise ValueError("orientation must be x or y")

    def reinforcement_q0(self, q0_global: FloatArray, nodes: tuple[int, int], orientation: str) -> FloatArray:
        n1, n2 = nodes
        slope = WX if orientation == "x" else WY
        return np.asarray([
            q0_global[self.node_dof(n1, W)], q0_global[self.node_dof(n1, slope)],
            q0_global[self.node_dof(n2, W)], q0_global[self.node_dof(n2, slope)],
        ], dtype=float)


@dataclass(frozen=True)
class ReinforcementDefinition:
    orientation: str
    area: float
    z: float
    material: BilinearSteel


@dataclass(frozen=True)
class ReinforcementLineDefinition:
    """One Nguyen Fig. 5.2 equivalent reinforcement grid line.

    ``area`` is the steel area represented by that complete line, obtained from
    the source reinforcement ratio and its tributary strip.  Boundary lines use
    one-half tributary width, exactly preserving the nominal steel ratio.
    """

    orientation: str
    line_index: int
    area: float
    z: float
    material: BilinearSteel


@dataclass(frozen=True)
class GlobalCommittedState:
    concrete_states: tuple[ElementCommittedState, ...]
    reinforcement_states: tuple[ReinforcementCommittedState, ...]


@dataclass(frozen=True)
class GlobalEvaluation:
    residual: FloatArray
    tangent: FloatArray
    residual_lambda: FloatArray
    trial_state: GlobalCommittedState
    concrete_source_states: tuple[tuple[tuple[str, ...], ...], ...]


@dataclass(frozen=True)
class BranchCGlobalModel:
    mesh: StructuredRectangleMesh
    layers: tuple[ConcreteLayer, ...]
    q0_global: FloatArray
    reference_load: FloatArray
    reinforcement: tuple[ReinforcementDefinition, ...] = ()
    reinforcement_lines: tuple[ReinforcementLineDefinition, ...] = ()
    concrete_gauss_order: int = 3
    reinforcement_gauss_order: int = 3

    def __post_init__(self) -> None:
        if self.q0_global.shape != (self.mesh.ndof,):
            raise ValueError("q0_global size mismatch")
        if self.reference_load.shape != (self.mesh.ndof,):
            raise ValueError("reference_load size mismatch")
        if not self.layers:
            raise ValueError("at least one concrete layer is required")

    @property
    def ndof(self) -> int:
        return self.mesh.ndof

    @cached_property
    def concrete_elements(self) -> tuple[tuple[tuple[int, int, int, int], BranchCConcreteRectangle], ...]:
        result = []
        for nodes in self.mesh.concrete_connectivities():
            result.append((nodes, BranchCConcreteRectangle(
                self.mesh.hx, self.mesh.hy, self.layers,
                self.mesh.q0_element(self.q0_global, nodes),
                gauss_order=self.concrete_gauss_order,
            )))
        return tuple(result)

    @cached_property
    def reinforcement_elements(self) -> tuple[tuple[tuple[int, int], BranchCReinforcementBeam], ...]:
        result = []
        for definition in self.reinforcement:
            length = self.mesh.hx if definition.orientation == "x" else self.mesh.hy
            for nodes in self.mesh.reinforcement_segments(definition.orientation):
                result.append((nodes, BranchCReinforcementBeam(
                    length=length,
                    area=definition.area,
                    z=definition.z,
                    orientation=definition.orientation,
                    material=definition.material,
                    q0_beam=self.mesh.reinforcement_q0(self.q0_global, nodes, definition.orientation),
                    gauss_order=self.reinforcement_gauss_order,
                )))
        for definition in self.reinforcement_lines:
            length = self.mesh.hx if definition.orientation == "x" else self.mesh.hy
            for nodes in self.mesh.reinforcement_line_segments(
                definition.orientation, definition.line_index
            ):
                result.append((nodes, BranchCReinforcementBeam(
                    length=length,
                    area=definition.area,
                    z=definition.z,
                    orientation=definition.orientation,
                    material=definition.material,
                    q0_beam=self.mesh.reinforcement_q0(
                        self.q0_global, nodes, definition.orientation
                    ),
                    gauss_order=self.reinforcement_gauss_order,
                )))
        return tuple(result)

    def initial_state(self) -> GlobalCommittedState:
        return GlobalCommittedState(
            concrete_states=tuple(e.initial_state() for _, e in self.concrete_elements),
            reinforcement_states=tuple(e.initial_state() for _, e in self.reinforcement_elements),
        )

    def evaluate(
        self,
        q: FloatArray,
        *,
        load_factor: float,
        committed_state: GlobalCommittedState | None = None,
    ) -> GlobalEvaluation:
        if q.shape != (self.ndof,):
            raise ValueError("global q size mismatch")
        state = committed_state or self.initial_state()
        concrete = self.concrete_elements
        bars = self.reinforcement_elements
        if len(state.concrete_states) != len(concrete):
            raise ValueError("concrete committed-state count mismatch")
        if len(state.reinforcement_states) != len(bars):
            raise ValueError("reinforcement committed-state count mismatch")

        r = np.zeros(self.ndof, dtype=float)
        K = np.zeros((self.ndof, self.ndof), dtype=float)
        trial_c: list[ElementCommittedState] = []
        trial_s: list[ReinforcementCommittedState] = []
        source: list[tuple[tuple[str, ...], ...]] = []

        for k, (nodes, element) in enumerate(concrete):
            dofs = self.mesh.concrete_dofs(nodes)
            ev = element.evaluate(q[dofs], committed_state=state.concrete_states[k])
            r[dofs] += ev.residual
            K[np.ix_(dofs, dofs)] += ev.tangent
            trial_c.append(ev.trial_state)
            source.append(ev.source_states)

        for k, (nodes, element) in enumerate(bars):
            dofs = self.mesh.reinforcement_dofs(nodes, element.orientation)
            ev = element.evaluate(q[dofs], committed_state=state.reinforcement_states[k])
            r[dofs] += ev.residual
            K[np.ix_(dofs, dofs)] += ev.tangent
            trial_s.append(ev.trial_state)

        r -= load_factor * self.reference_load
        return GlobalEvaluation(
            residual=r,
            tangent=K,
            residual_lambda=-self.reference_load.copy(),
            trial_state=GlobalCommittedState(tuple(trial_c), tuple(trial_s)),
            concrete_source_states=tuple(source),
        )


def nodal_imperfection_from_function(
    mesh: StructuredRectangleMesh,
    function,
) -> FloatArray:
    """Create global q0=[w,wx,wy,wxy] from an analytic callable.

    ``function(x,y)`` must return ``(w, wx, wy, wxy)``.  The in-plane q0 entries
    remain zero because Nguyen q0 is solely the initial out-of-plane geometry.
    """
    q0 = np.zeros(mesh.ndof, dtype=float)
    for n in range(mesh.node_count):
        x, y = mesh.node_coordinates(n)
        w, wx, wy, wxy = function(x, y)
        q0[mesh.node_dof(n, W)] = w
        q0[mesh.node_dof(n, WX)] = wx
        q0[mesh.node_dof(n, WY)] = wy
        q0[mesh.node_dof(n, WXY)] = wxy
    return q0

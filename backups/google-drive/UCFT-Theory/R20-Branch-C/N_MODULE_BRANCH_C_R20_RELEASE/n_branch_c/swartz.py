from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
from numpy.polynomial.legendre import leggauss
from numpy.typing import NDArray

from .global_model import (
    BranchCGlobalModel,
    ReinforcementLineDefinition,
    StructuredRectangleMesh,
    U, V, W,
    nodal_imperfection_from_function,
)
from .hermite16 import Hermite16Rectangle
from .kinematics import KinematicPoint, strain_tensor
from .layers import ConcreteLayer
from .materials import BilinearSteel, NguyenConcreteMonotonic, NguyenConcreteParameters
from .q4 import rectangular_q4_derivatives
from .solver import DirichletBoundary

FloatArray = NDArray[np.float64]
KIP_TO_KN = 4.4482216152605


@dataclass(frozen=True)
class SwartzPanel:
    case: int
    thickness_mm: float
    cylinder_strength_mpa: float
    analysis_strength_mpa: float
    reinforcement_offset_mm: float
    reinforcement_ratio_pct_each_direction_total_layers: float
    eps_c0: float
    E0_mpa: float
    reinforcement_layer_count: int
    experimental_buckling_kip: float
    experimental_failure_kip: float
    nguyen_fe_buckling_kn: float
    buckling_method: str

    @property
    def experimental_buckling_kn(self) -> float:
        return self.experimental_buckling_kip * KIP_TO_KN

    @property
    def experimental_failure_kn(self) -> float:
        return self.experimental_failure_kip * KIP_TO_KN

    @property
    def reinforcement_ratio(self) -> float:
        return self.reinforcement_ratio_pct_each_direction_total_layers / 100.0


# Nguyen Table 5.1 plus Swartz Table 2.  The strength used in the N-module is
# the source 0.85 cylinder value, not a fitted value.
SWARTZ_PANELS: tuple[SwartzPanel, ...] = (
    SwartzPanel(1,25.40,26.84,22.81,0.00,0.20,0.00210,21730,1,125.1,110.2,512,"Southwell"),
    SwartzPanel(2,25.40,26.20,22.27,0.00,0.20,0.00192,23194,1,100.4,113.9,430,"strain"),
    SwartzPanel(3,25.65,21.74,18.48,9.33,0.50,0.00193,19153,2,90.6,99.9,461,"strain"),
    SwartzPanel(4,25.40,23.63,20.09,9.20,0.50,0.00169,23772,2,125.7,120.1,552,"Southwell"),
    SwartzPanel(5,25.40,22.72,19.31,9.20,0.75,0.00180,21460,2,130.2,140.2,510,"deflection profile"),
    SwartzPanel(6,26.40,24.43,20.77,9.70,0.75,0.00230,18058,2,133.4,155.5,561,"deflection profile"),
    SwartzPanel(7,25.15,25.41,21.60,9.08,1.00,0.00189,22856,2,130.0,143.9,561,"strain"),
    SwartzPanel(8,24.64,22.05,18.74,8.82,1.00,0.00180,20830,2,100.8,102.3,452,"strain"),
    SwartzPanel(9,31.75,17.67,15.02,0.00,0.20,0.00194,15480,1,116.0,140.7,505,"strain"),
    SwartzPanel(10,31.75,18.28,15.54,0.00,0.20,0.00176,17656,1,140.0,156.5,549,"strain"),
    SwartzPanel(11,32.00,16.63,14.14,12.50,0.50,0.00175,16157,2,120.4,143.1,494,"strain"),
    SwartzPanel(12,31.50,17.91,15.22,12.25,0.50,0.00240,12689,2,120.2,143.8,510,"strain"),
    SwartzPanel(13,31.75,17.54,14.91,12.38,0.75,0.00200,14910,2,100.2,115.1,581,"strain"),
    SwartzPanel(14,32.26,19.79,16.82,12.63,0.75,0.00187,17995,2,129.9,161.0,624,"strain"),
    SwartzPanel(15,32.51,19.86,16.88,12.76,1.00,0.00192,17582,2,150.1,172.3,668,"strain"),
    SwartzPanel(16,31.49,17.85,15.17,12.25,1.00,0.00202,15018,2,130.6,162.3,559,"strain"),
    SwartzPanel(17,19.23,22.54,19.16,0.00,0.20,0.00189,20278,1,80.4,96.5,313,"strain"),
    SwartzPanel(18,19.38,23.33,19.83,0.00,0.20,0.00172,23058,1,80.1,89.1,286,"strain"),
    SwartzPanel(19,19.23,23.76,20.20,0.00,0.50,0.00188,21482,1,70.1,84.9,277,"strain"),
    SwartzPanel(20,18.97,24.43,20.76,0.00,0.50,0.00198,20977,1,75.3,83.8,314,"strain"),
    SwartzPanel(21,19.30,24.98,21.23,0.00,0.75,0.00209,20321,1,75.6,82.8,298,"strain"),
    SwartzPanel(22,19.25,24.74,21.03,0.00,0.75,0.00198,21237,1,70.0,80.0,289,"strain"),
    SwartzPanel(23,19.38,23.40,19.89,0.00,1.00,0.00167,23818,1,70.0,78.0,309,"strain"),
    SwartzPanel(24,19.86,26.99,22.94,0.00,1.00,0.00187,24535,1,80.0,90.0,356,"strain"),
)


def panel_by_case(case: int) -> SwartzPanel:
    for panel in SWARTZ_PANELS:
        if panel.case == case:
            return panel
    raise KeyError(case)


def swartz_mesh() -> StructuredRectangleMesh:
    # Nguyen Fig. 5.2/5.3: x is the 1.22 m width and y is the 2.44 m loading direction.
    return StructuredRectangleMesh(1220.0, 2440.0, nx=4, ny=8)


def one_bulge_imperfection(mesh: StructuredRectangleMesh, amplitude: float | None = None) -> FloatArray:
    amp = mesh.length_x / 400.0 if amplitude is None else float(amplitude)
    B, L = mesh.length_x, mesh.length_y

    def field(x: float, y: float) -> tuple[float, float, float, float]:
        sx, cx = np.sin(np.pi*x/B), np.cos(np.pi*x/B)
        sy, cy = np.sin(np.pi*y/L), np.cos(np.pi*y/L)
        return (
            amp*sx*sy,
            amp*np.pi/B*cx*sy,
            amp*np.pi/L*sx*cy,
            amp*np.pi*np.pi/(B*L)*cx*cy,
        )

    return nodal_imperfection_from_function(mesh, field)


def uniform_top_edge_reference_load(mesh: StructuredRectangleMesh, total_newton: float = 1000.0) -> FloatArray:
    """Consistent nodal load for Nguyen Fig. 5.1 uniform y-compression.

    With ``total_newton=1000``, the Branch-C load factor is numerically the panel
    resultant in kN.
    """
    ref = np.zeros(mesh.ndof, dtype=float)
    qline = total_newton / mesh.length_x
    top_y = mesh.ny
    for ex in range(mesh.nx):
        n1 = mesh.node_id(ex, top_y)
        n2 = mesh.node_id(ex + 1, top_y)
        edge_force = qline * mesh.hx
        ref[mesh.node_dof(n1, V)] -= 0.5 * edge_force
        ref[mesh.node_dof(n2, V)] -= 0.5 * edge_force
    return ref


def swartz_boundary(mesh: StructuredRectangleMesh) -> DirichletBoundary:
    """Nguyen Fig. 5.3 in-plane BC plus four-edge out-of-plane simple supports."""
    fixed: set[int] = set()
    # x displacement restrained on both vertical side edges.
    for edge in ("left", "right"):
        for node in mesh.edge_nodes(edge):
            fixed.add(mesh.node_dof(node, U))
    # y displacement restrained on the bottom edge.
    for node in mesh.edge_nodes("bottom"):
        fixed.add(mesh.node_dof(node, V))
    # Simply supported against normal displacement; slopes remain free.
    for edge in ("left", "right", "bottom", "top"):
        for node in mesh.edge_nodes(edge):
            fixed.add(mesh.node_dof(node, W))
    return DirichletBoundary.zeros(sorted(fixed))


def _line_area(rho_layer: float, thickness: float, tributary: float) -> float:
    return rho_layer * thickness * tributary


def swartz_reinforcement_lines(
    panel: SwartzPanel,
    mesh: StructuredRectangleMesh,
) -> tuple[ReinforcementLineDefinition, ...]:
    steel = BilinearSteel(E=200000.0, fy=530.0, Eh=0.0)
    if panel.reinforcement_layer_count == 1:
        z_values = (0.0,)
    elif panel.reinforcement_layer_count == 2:
        z_values = (-panel.reinforcement_offset_mm, panel.reinforcement_offset_mm)
    else:
        raise ValueError("Swartz source supports one or two reinforcement layers")
    rho_layer = panel.reinforcement_ratio / len(z_values)
    definitions: list[ReinforcementLineDefinition] = []
    for z in z_values:
        for iy in range(mesh.ny + 1):
            tributary = mesh.hy * (0.5 if iy in (0, mesh.ny) else 1.0)
            definitions.append(ReinforcementLineDefinition(
                "x", iy, _line_area(rho_layer, panel.thickness_mm, tributary), z, steel
            ))
        for ix in range(mesh.nx + 1):
            tributary = mesh.hx * (0.5 if ix in (0, mesh.nx) else 1.0)
            definitions.append(ReinforcementLineDefinition(
                "y", ix, _line_area(rho_layer, panel.thickness_mm, tributary), z, steel
            ))
    return tuple(definitions)


class SwartzSourceInputNotClosedError(ValueError):
    """Raised when a Swartz production input is not defined by the locked sources."""


def build_swartz_model(
    panel: SwartzPanel,
    *,
    concrete_layers: int,
    tensile_strength_mpa: float | None = None,
    imperfection_nodal_vector: FloatArray | None = None,
) -> tuple[BranchCGlobalModel, DirichletBoundary]:
    if concrete_layers < 1:
        raise ValueError("concrete_layers must be positive")
    mesh = swartz_mesh()
    # Project-locked Swartz imperfection input: one simply-supported principal bulge
    # with maximum amplitude b/400.  This is the explicit q0 field already used in
    # the N-module history and is consistent with the dominant one-panel bulge
    # reported by Swartz.  It is an input closure, not Branch-P/A production use.
    if tensile_strength_mpa is None:
        raise SwartzSourceInputNotClosedError(
            "Swartz production input is not source-closed: concrete tensile strength ft"
        )
    if imperfection_nodal_vector is None:
        imperfection_nodal_vector = one_bulge_imperfection(mesh)
    q0 = np.asarray(imperfection_nodal_vector, dtype=float)
    if q0.shape != (mesh.ndof,):
        raise ValueError(f"imperfection_nodal_vector must have shape {(mesh.ndof,)}")
    cp = NguyenConcreteParameters(
        fc=panel.analysis_strength_mpa,
        ft=float(tensile_strength_mpa),
        E0=panel.E0_mpa,
        nu=0.18,
        eps_c0=panel.eps_c0,
        alpha1=10.0,
        alpha2=0.3,
        beta1=0.7,
        beta2=0.3,
        beta3=10.0,
        gamma1=0.0,
        gamma2=10.0,
    )
    material = NguyenConcreteMonotonic(cp)
    h = panel.thickness_mm
    layers = tuple(
        ConcreteLayer(-h/2 + i*h/concrete_layers, -h/2 + (i+1)*h/concrete_layers, material)
        for i in range(concrete_layers)
    )
    model = BranchCGlobalModel(
        mesh=mesh,
        layers=layers,
        q0_global=q0,
        reference_load=uniform_top_edge_reference_load(mesh, 1000.0),
        reinforcement_lines=swartz_reinforcement_lines(panel, mesh),
        concrete_gauss_order=3,
        reinforcement_gauss_order=3,
    )
    return model, swartz_boundary(mesh)


@dataclass(frozen=True)
class SwartzKinematicObservation:
    max_total_w_mm: float
    x_mm: float
    y_mm: float
    loading_strain_face_1: float
    loading_strain_face_2: float
    tension_face_loading_strain: float
    compression_face_loading_strain: float


def observe_swartz_kinematics(model: BranchCGlobalModel, q: FloatArray) -> SwartzKinematicObservation:
    """Observe the bulge and the two loading-direction surface strains.

    The observation point is the current maximum absolute total deflection among
    the source 3x3 element Gauss points.  This matches the Swartz strain criterion's
    placement near the peak of the bulge without using an experimental load value.
    """
    mesh = model.mesh
    gp, _ = leggauss(model.concrete_gauss_order)
    best = None
    for ey in range(mesh.ny):
        for ex in range(mesh.nx):
            nodes = mesh.element_nodes(ex, ey)
            dofs = mesh.concrete_dofs(nodes)
            qe = q[dofs]
            qm, qw = qe[:8], qe[8:]
            u, v = qm[0::2], qm[1::2]
            q0e = mesh.q0_element(model.q0_global, nodes)
            plate = Hermite16Rectangle(mesh.hx, mesh.hy)
            for xi in gp:
                xl = 0.5*mesh.hx*(xi+1.0)
                for eta in gp:
                    yl = 0.5*mesh.hy*(eta+1.0)
                    _, dnx, dny = rectangular_q4_derivatives(mesh.hx, mesh.hy, xi, eta)
                    op = plate.operators(xl, yl)
                    wx = float(op["Hx"]@qw); wy = float(op["Hy"]@qw)
                    wxx = float(op["Hxx"]@qw); wyy = float(op["Hyy"]@qw); wxy = float(op["Hxy"]@qw)
                    w0x = float(op["Hx"]@q0e); w0y = float(op["Hy"]@q0e)
                    ux=float(dnx@u); uy=float(dny@u); vx=float(dnx@v); vy=float(dny@v)
                    total_w = float(op["H"]@(qw+q0e))
                    eps_faces=[]
                    for z in (-0.5*panel_thickness(model), 0.5*panel_thickness(model)):
                        eps = strain_tensor(KinematicPoint(
                            ux=ux,uy=uy,vx=vx,vy=vy,
                            wx=wx,wy=wy,wxx=wxx,wyy=wyy,wxy=wxy,
                            w0x=w0x,w0y=w0y,z=z,
                        ))
                        eps_faces.append(float(eps[1,1]))
                    candidate=(abs(total_w), total_w, ex*mesh.hx+xl, ey*mesh.hy+yl, eps_faces)
                    if best is None or candidate[0]>best[0]:
                        best=candidate
    assert best is not None
    _, total_w, x, y, eps_faces=best
    return SwartzKinematicObservation(
        max_total_w_mm=total_w,
        x_mm=x,
        y_mm=y,
        loading_strain_face_1=eps_faces[0],
        loading_strain_face_2=eps_faces[1],
        tension_face_loading_strain=max(eps_faces),
        compression_face_loading_strain=min(eps_faces),
    )


def panel_thickness(model: BranchCGlobalModel) -> float:
    return max(layer.z_top for layer in model.layers)-min(layer.z_bottom for layer in model.layers)


def total_equivalent_steel_area_by_direction(
    model: BranchCGlobalModel,
) -> dict[str, float]:
    totals={"x":0.0,"y":0.0}
    # Count each complete line once, not every beam segment.
    for definition in model.reinforcement_lines:
        totals[definition.orientation]+=definition.area
    return totals

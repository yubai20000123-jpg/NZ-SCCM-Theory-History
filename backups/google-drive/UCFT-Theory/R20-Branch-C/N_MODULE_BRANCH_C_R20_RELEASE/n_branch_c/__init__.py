"""Source-locked numericalization of Nguyen N-module complete Branch C."""

from .contract import ImplementationStatus, ScopeContract
from .kinematics import KinematicPoint, strain_tensor, strain_variation
from .hermite16 import Hermite16Rectangle
from .materials import (
    BilinearSteel,
    NguyenSteelState,
    SteelResponse,
    ConcreteRegime,
    NguyenConcreteMonotonic,
    NguyenConcreteParameters,
    NguyenConcreteState,
)

__all__ = [
    "ImplementationStatus", "ScopeContract", "KinematicPoint", "strain_tensor",
    "strain_variation", "Hermite16Rectangle", "BilinearSteel", "NguyenSteelState",
    "SteelResponse", "ConcreteRegime",
    "NguyenConcreteMonotonic", "NguyenConcreteParameters", "NguyenConcreteState",
]
from .residual import (
    BranchCConcreteRectangle,
    ElementCommittedState,
    ElementEvaluation,
    ElementLoad,
)

__all__ += [
    "BranchCConcreteRectangle", "ElementCommittedState", "ElementEvaluation", "ElementLoad",
]
from .reinforcement import (
    BranchCReinforcementBeam,
    ReinforcementCommittedState,
    ReinforcementEvaluation,
    hermite_beam_operators,
)
from .global_model import (
    BranchCGlobalModel,
    GlobalCommittedState,
    GlobalEvaluation,
    ReinforcementDefinition, ReinforcementLineDefinition,
    StructuredRectangleMesh,
    nodal_imperfection_from_function,
    U, V, W, WX, WY, WXY,
)
from .solver import (
    DirichletBoundary,
    NewtonIteration,
    NewtonOptions,
    NewtonResult, LoadPathResult,
    solve_fixed_load, solve_load_steps,
)

__all__ += [
    "BranchCReinforcementBeam", "ReinforcementCommittedState",
    "ReinforcementEvaluation", "hermite_beam_operators",
    "BranchCGlobalModel", "GlobalCommittedState", "GlobalEvaluation",
    "ReinforcementDefinition", "ReinforcementLineDefinition", "StructuredRectangleMesh",
    "nodal_imperfection_from_function", "U", "V", "W", "WX", "WY", "WXY",
    "DirichletBoundary", "NewtonIteration", "NewtonOptions", "NewtonResult",
    "solve_fixed_load", "LoadPathResult", "solve_load_steps",
]
from .arc_length import (
    ArcLengthMetric,
    ArcLengthOptions,
    ArcLengthIteration,
    ArcLengthStep,
    ArcLengthPath,
    PeakAudit,
    solve_arc_length_step,
    solve_arc_length_path,
    audit_first_peak,
)

__all__ += [
    "ArcLengthMetric", "ArcLengthOptions", "ArcLengthIteration",
    "ArcLengthStep", "ArcLengthPath", "PeakAudit",
    "solve_arc_length_step", "solve_arc_length_path", "audit_first_peak",
]
from .degenerations import (
    BranchATransverseSystem,
    affine_membrane_q,
    assemble_branch_p_transverse_tangent,
    assemble_branch_a_transverse_system,
    smallest_positive_linear_buckling_factor,
    transverse_dofs,
    simply_supported_transverse_free_dofs,
)

__all__ += [
    "BranchATransverseSystem", "affine_membrane_q",
    "assemble_branch_p_transverse_tangent", "assemble_branch_a_transverse_system",
    "smallest_positive_linear_buckling_factor", "transverse_dofs",
    "simply_supported_transverse_free_dofs",
]
from .swartz import (
    KIP_TO_KN, SwartzPanel, SWARTZ_PANELS, panel_by_case, swartz_mesh,
    one_bulge_imperfection, uniform_top_edge_reference_load, swartz_boundary,
    swartz_reinforcement_lines, build_swartz_model, SwartzSourceInputNotClosedError, SwartzKinematicObservation,
    observe_swartz_kinematics, total_equivalent_steel_area_by_direction,
)

__all__ += [
    "KIP_TO_KN", "SwartzPanel", "SWARTZ_PANELS", "panel_by_case", "swartz_mesh",
    "one_bulge_imperfection", "uniform_top_edge_reference_load", "swartz_boundary",
    "swartz_reinforcement_lines", "build_swartz_model", "SwartzSourceInputNotClosedError", "SwartzKinematicObservation",
    "observe_swartz_kinematics", "total_equivalent_steel_area_by_direction",
]
from .source_path import (
    SourceArcStep,
    solve_source_active_arc_step,
    source_state_counts,
)
__all__ += ["SourceArcStep", "solve_source_active_arc_step", "source_state_counts"]

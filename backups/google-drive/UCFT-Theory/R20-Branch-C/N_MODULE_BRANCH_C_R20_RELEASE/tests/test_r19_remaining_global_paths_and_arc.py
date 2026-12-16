"""R19 pre-Swartz audit: remaining natural paths and real-source arc length.

These are audit fixtures only.  They use the unchanged Nguyen Branch-C material,
layer, element and global residual.  The scalar arc fixture is an exact linear
multipoint-constraint transformation r_a=T^T R(q=aT,lambda), not a new theory
branch or a replacement production model.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from n_branch_c import (
    BranchCGlobalModel,
    NewtonOptions,
    StructuredRectangleMesh,
    U,
    V,
    affine_membrane_q,
    solve_fixed_load,
)
from n_branch_c.arc_length import ArcLengthMetric, ArcLengthOptions
from n_branch_c.layers import ConcreteLayer
from n_branch_c.materials import NguyenConcreteMonotonic, NguyenConcreteParameters
from n_branch_c.solver import DirichletBoundary
from n_branch_c.source_path import solve_source_active_arc_step, source_state_counts


def _parameters() -> NguyenConcreteParameters:
    return NguyenConcreteParameters(
        fc=20.0,
        ft=2.0,
        E0=20000.0,
        nu=0.18,
        eps_c0=0.002,
    )


def _affine_boundary(
    mesh: StructuredRectangleMesh,
    ex: float,
    ey: float,
) -> DirichletBoundary:
    dofs: list[int] = []
    values: list[float] = []
    for node in range(mesh.node_count):
        x, y = mesh.node_coordinates(node)
        ix = node % (mesh.nx + 1)
        iy = node // (mesh.nx + 1)
        # Kirchhoff transverse variables are suppressed only in this homogeneous
        # membrane audit fixture; the production element and DOF set are unchanged.
        for component in (2, 3, 4, 5):
            dofs.append(mesh.node_dof(node, component))
            values.append(0.0)
        if ix in (0, mesh.nx) or iy in (0, mesh.ny):
            dofs.extend((mesh.node_dof(node, U), mesh.node_dof(node, V)))
            values.extend((ex * x, ey * y))
    order = np.argsort(dofs)
    return DirichletBoundary(
        np.asarray(dofs, dtype=int)[order],
        np.asarray(values, dtype=float)[order],
    )


def _state_set(evaluation) -> set[str]:
    return {
        state
        for element in evaluation.concrete_source_states
        for gauss in element
        for state in gauss
    }


def _run_natural_affine_path(ex_final: float, ey_final: float, increments: int):
    material = NguyenConcreteMonotonic(_parameters())
    mesh = StructuredRectangleMesh(1000.0, 500.0, 2, 2)
    model = BranchCGlobalModel(
        mesh,
        (ConcreteLayer(-10.0, 10.0, material),),
        np.zeros(mesh.ndof),
        np.zeros(mesh.ndof),
    )
    q = np.zeros(mesh.ndof)
    committed = model.initial_state()
    records = []
    for index in range(1, increments + 1):
        progress = index / increments
        ex = progress * ex_final
        ey = progress * ey_final
        boundary = _affine_boundary(mesh, ex, ey)
        predictor = boundary.enforce(affine_membrane_q(mesh, ex, ey))
        result = solve_fixed_load(
            model,
            boundary,
            load_factor=0.0,
            q_initial=predictor,
            committed_state=committed,
            options=NewtonOptions(
                max_iterations=80,
                relative_tolerance=1.0e-10,
                absolute_tolerance=1.0e-8,
                source_newton_anderson=True,
            ),
        )
        assert result.converged, (index, result.reason)
        free = boundary.free_dofs(model.ndof)
        residual_norm = float(np.linalg.norm(result.evaluation.residual[free]))
        assert residual_norm < 1.0e-7
        q = result.q
        committed = result.committed_state
        records.append((progress, _state_set(result.evaluation), residual_norm))
    return records


def test_remaining_natural_global_source_paths_from_zero_state():
    u_to_tc = _run_natural_affine_path(3.0e-4, -8.0e-4, 20)
    assert u_to_tc[0][1] == {"U"}
    assert u_to_tc[-1][1] == {"TC"}

    u_to_cc = _run_natural_affine_path(-3.0e-3, -3.0e-3, 20)
    assert u_to_cc[0][1] == {"U"}
    assert u_to_cc[-1][1] == {"CC"}

    u_to_tc_to_tcx = _run_natural_affine_path(1.0e-3, -4.0e-3, 40)
    observed = [states for _, states, _ in u_to_tc_to_tcx]
    assert observed[0] == {"U"}
    assert {"TC"} in observed
    assert observed[-1] == {"TCX"}


@dataclass(frozen=True)
class _ProjectedEvaluation:
    residual: np.ndarray
    tangent: np.ndarray
    residual_lambda: np.ndarray
    trial_state: object
    concrete_source_states: object
    full_evaluation: object


class _LinearlyConstrainedBranchCModel:
    """Exact Galerkin/MPC projection of the full Branch-C global equations."""

    def __init__(self, full_model: BranchCGlobalModel, transformation: np.ndarray):
        self.full_model = full_model
        self.transformation = np.asarray(transformation, dtype=float)
        self.ndof = 1

    def initial_state(self):
        return self.full_model.initial_state()

    def evaluate(self, q, *, load_factor: float, committed_state=None):
        amplitude = float(np.asarray(q, dtype=float)[0])
        full = self.full_model.evaluate(
            amplitude * self.transformation,
            load_factor=load_factor,
            committed_state=committed_state,
        )
        t = self.transformation
        return _ProjectedEvaluation(
            residual=np.asarray([t @ full.residual], dtype=float),
            tangent=np.asarray([[t @ full.tangent @ t]], dtype=float),
            residual_lambda=np.asarray([t @ full.residual_lambda], dtype=float),
            trial_state=full.trial_state,
            concrete_source_states=full.concrete_source_states,
            full_evaluation=full,
        )


def _projected_real_material_arc_problem():
    mesh = StructuredRectangleMesh(1000.0, 500.0, 1, 1)
    material = NguyenConcreteMonotonic(_parameters())
    layers = tuple(
        ConcreteLayer(-10.0 + 4.0 * i, -10.0 + 4.0 * (i + 1), material)
        for i in range(5)
    )
    transformation = affine_membrane_q(mesh, 1.0e-3, -4.0e-3)
    reference_load = np.zeros(mesh.ndof)
    for node in mesh.edge_nodes("right"):
        reference_load[mesh.node_dof(node, U)] = 10000.0
    for node in mesh.edge_nodes("top"):
        reference_load[mesh.node_dof(node, V)] = -100000.0
    full_model = BranchCGlobalModel(
        mesh,
        layers,
        np.zeros(mesh.ndof),
        reference_load,
    )
    projected = _LinearlyConstrainedBranchCModel(full_model, transformation)
    boundary = DirichletBoundary.zeros([])
    metric = ArcLengthMetric.uniform(1, q_scale=0.5, lambda_scale=1.0)
    options = ArcLengthOptions(
        initial_step_size=0.025,
        min_step_size=1.0e-5,
        max_step_size=0.04,
        max_steps=120,
        max_iterations=80,
        absolute_tolerance=1.0e-8,
        relative_tolerance=1.0e-10,
        constraint_tolerance=1.0e-10,
        target_iterations=8,
    )
    return projected, boundary, metric, options


def _run_projected_real_material_arc():
    model, boundary, metric, options = _projected_real_material_arc_problem()
    q = np.zeros(1)
    load_factor = 0.0
    committed = model.initial_state()
    previous_increment = None
    step_size = options.initial_step_size
    accepted = []
    rejected = []
    for _attempt in range(1, 201):
        step = solve_source_active_arc_step(
            model,
            boundary,
            q_start=q,
            load_factor_start=load_factor,
            committed_state=committed,
            metric=metric,
            step_size=step_size,
            previous_increment=previous_increment,
            options=options,
        )
        if not step.accepted:
            rejected.append(step)
            step_size *= 0.5
            assert step_size >= options.min_step_size
            continue
        dq = step.q - q
        dlambda = step.load_factor - load_factor
        previous_increment = (dq, dlambda)
        q = step.q
        load_factor = step.load_factor
        committed = step.committed_state
        accepted.append(step)
        if len(step.iterations) <= 4:
            step_size = min(options.max_step_size, 1.2 * step_size)
        elif len(step.iterations) > 16:
            step_size = max(options.min_step_size, 0.5 * step_size)
        if (
            len(accepted) >= 4
            and accepted[-1].load_factor < accepted[-2].load_factor
            and accepted[-2].load_factor < accepted[-3].load_factor
        ):
            break
    return accepted, rejected


def test_real_material_full_stack_source_arc_crosses_events_and_peak():
    accepted, rejected = _run_projected_real_material_arc()
    assert len(accepted) == 59
    assert len(rejected) == 0
    counts = [source_state_counts(step.evaluation) for step in accepted]
    assert counts[0] == {"U": 45}
    assert {"TC": 45} in counts
    assert counts[-1] == {"TCX": 45}
    assert sum(step.activated_events for step in accepted) == 2

    loads = np.asarray([step.load_factor for step in accepted])
    peak_index = int(np.argmax(loads))
    assert peak_index == 56
    assert peak_index + 2 < len(accepted)
    assert loads[peak_index] > loads[peak_index + 1] > loads[peak_index + 2]
    np.testing.assert_allclose(loads[peak_index], 1.92124401844149, rtol=0.0, atol=1.0e-10)
    np.testing.assert_allclose(accepted[-1].q[0], 0.53442079402914, rtol=0.0, atol=1.0e-10)


def test_rejected_real_material_arc_step_rolls_back_all_state():
    model, boundary, metric, _ = _projected_real_material_arc_problem()
    q0 = np.zeros(1)
    committed0 = model.initial_state()
    step = solve_source_active_arc_step(
        model,
        boundary,
        q_start=q0,
        load_factor_start=0.0,
        committed_state=committed0,
        metric=metric,
        step_size=0.5,
        options=ArcLengthOptions(
            initial_step_size=0.5,
            min_step_size=1.0e-5,
            max_step_size=0.5,
            max_steps=1,
            max_iterations=1,
            absolute_tolerance=1.0e-30,
            relative_tolerance=1.0e-30,
            constraint_tolerance=1.0e-30,
        ),
    )
    assert not step.accepted
    assert step.reason == "MAX_ITERATIONS"
    np.testing.assert_array_equal(step.q, q0)
    assert step.load_factor == 0.0
    assert step.committed_state is committed0
    assert source_state_counts(step.evaluation) == {"U": 45}

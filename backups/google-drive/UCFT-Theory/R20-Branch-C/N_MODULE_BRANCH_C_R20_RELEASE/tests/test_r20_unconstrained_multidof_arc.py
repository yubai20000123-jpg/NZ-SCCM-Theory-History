"""R20 full multi-DOF real-material source-active arc audit.

The fixture uses the unchanged Nguyen Branch-C material, layer, rectangle,
global residual and source tangent directly.  It has no Galerkin projection or
linear MPC: the arc solver acts on all free DOFs of the full global model.
The numerical material strengths are audit-only and are not Swartz inputs.
"""
from __future__ import annotations

import numpy as np

from n_branch_c import (
    BranchCGlobalModel,
    StructuredRectangleMesh,
    U,
    V,
    W,
    nodal_imperfection_from_function,
)
from n_branch_c.arc_length import ArcLengthMetric, ArcLengthOptions
from n_branch_c.layers import ConcreteLayer
from n_branch_c.materials import NguyenConcreteMonotonic, NguyenConcreteParameters
from n_branch_c.solver import DirichletBoundary
from n_branch_c.source_path import solve_source_active_arc_step, source_state_counts


def _problem():
    mesh = StructuredRectangleMesh(1000.0, 500.0, 1, 1)
    material = NguyenConcreteMonotonic(
        NguyenConcreteParameters(
            fc=2.0,
            ft=0.2,
            E0=20000.0,
            nu=0.18,
            eps_c0=0.0002,
        )
    )
    thickness = 100.0
    layers = tuple(
        ConcreteLayer(
            -0.5 * thickness + i * thickness / 5.0,
            -0.5 * thickness + (i + 1) * thickness / 5.0,
            material,
        )
        for i in range(5)
    )

    amplitude = 0.1
    B, L = mesh.length_x, mesh.length_y

    def imperfection(x: float, y: float):
        sx, cx = np.sin(np.pi * x / B), np.cos(np.pi * x / B)
        sy, cy = np.sin(np.pi * y / L), np.cos(np.pi * y / L)
        return (
            amplitude * sx * sy,
            amplitude * np.pi / B * cx * sy,
            amplitude * np.pi / L * sx * cy,
            amplitude * np.pi * np.pi / (B * L) * cx * cy,
        )

    q0 = nodal_imperfection_from_function(mesh, imperfection)
    reference_load = np.zeros(mesh.ndof)
    for node in mesh.edge_nodes("right"):
        reference_load[mesh.node_dof(node, U)] += 5000.0
    for node in mesh.edge_nodes("top"):
        reference_load[mesh.node_dof(node, V)] -= 100000.0

    model = BranchCGlobalModel(mesh, layers, q0, reference_load)
    fixed: set[int] = set()
    for node in mesh.edge_nodes("left"):
        fixed.add(mesh.node_dof(node, U))
    for node in mesh.edge_nodes("bottom"):
        fixed.add(mesh.node_dof(node, V))
    for edge in ("left", "right", "bottom", "top"):
        for node in mesh.edge_nodes(edge):
            fixed.add(mesh.node_dof(node, W))
    boundary = DirichletBoundary.zeros(sorted(fixed))

    metric = ArcLengthMetric.nguyen_nodal(
        mesh, displacement_scale=2.0, lambda_scale=1.0
    )
    options = ArcLengthOptions(
        initial_step_size=0.05,
        min_step_size=1.0e-5,
        max_step_size=0.1,
        max_iterations=100,
        absolute_tolerance=1.0e-6,
        relative_tolerance=1.0e-9,
        constraint_tolerance=1.0e-10,
        line_search_min_alpha=2.0**-18,
    )
    return model, boundary, metric, options


def _run_path():
    model, boundary, metric, options = _problem()
    q = np.zeros(model.ndof)
    load_factor = 0.0
    committed = model.initial_state()
    previous_increment = None
    step_size = options.initial_step_size
    accepted = []
    rejected = []

    for _attempt in range(1, 251):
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

        previous_increment = (step.q - q, step.load_factor - load_factor)
        q = step.q
        load_factor = step.load_factor
        committed = step.committed_state
        accepted.append(step)

        if len(step.iterations) <= 5:
            step_size = min(options.max_step_size, 1.25 * step_size)
        elif len(step.iterations) > 20:
            step_size = max(options.min_step_size, 0.5 * step_size)

        if len(accepted) >= 5:
            loads = [item.load_factor for item in accepted]
            peak = int(np.argmax(loads))
            if peak <= len(accepted) - 3 and loads[-1] < loads[-2] < loads[-3]:
                break
    return model, boundary, accepted, rejected


def test_unconstrained_multidof_real_material_arc_crosses_event_peak_and_postpeak():
    model, boundary, accepted, rejected = _run_path()
    free = boundary.free_dofs(model.ndof)

    # Full global system: no q=aT projection and more than one free unknown.
    assert isinstance(model, BranchCGlobalModel)
    assert model.ndof == 24
    assert free.size == 16

    assert len(accepted) == 15
    assert len(rejected) == 3
    counts = [source_state_counts(step.evaluation) for step in accepted]
    assert counts[0] == {"U": 45}
    assert counts[-1] == {"TC": 45}
    assert sum(step.activated_events for step in accepted) >= 1

    loads = np.asarray([step.load_factor for step in accepted])
    peak_index = int(np.argmax(loads))
    assert peak_index == 12
    assert loads[peak_index] > loads[peak_index + 1] > loads[peak_index + 2]
    np.testing.assert_allclose(loads[peak_index], 0.64925710172493, atol=1.0e-10)
    np.testing.assert_allclose(loads[-1], 0.6376626733363964, atol=1.0e-10)

    reference_norm = float(np.linalg.norm(model.reference_load))
    normalized_residuals = [
        np.linalg.norm(step.evaluation.residual[free])
        / max(abs(step.load_factor) * reference_norm, 1.0)
        for step in accepted
    ]
    assert max(normalized_residuals) < 3.0e-8
    assert max(abs(step.iterations[-1].constraint) for step in accepted) < 1.0e-10

import numpy as np

from n_branch_c.arc_length import ArcLengthMetric, ArcLengthOptions, solve_arc_length_path
from n_branch_c.global_model import (
    BranchCGlobalModel,
    StructuredRectangleMesh,
    U, V, W,
    nodal_imperfection_from_function,
)
from n_branch_c.layers import ConcreteLayer
from n_branch_c.materials import NguyenConcreteMonotonic, NguyenConcreteParameters
from n_branch_c.solver import DirichletBoundary, NewtonOptions, solve_fixed_load


def halfwave(mesh, amp=0.5):
    L, B = mesh.length_x, mesh.length_y
    def f(x, y):
        sx, cx = np.sin(np.pi*x/L), np.cos(np.pi*x/L)
        sy, cy = np.sin(np.pi*y/B), np.cos(np.pi*y/B)
        return (
            amp*sx*sy,
            amp*np.pi/L*cx*sy,
            amp*np.pi/B*sx*cy,
            amp*np.pi*np.pi/(L*B)*cx*cy,
        )
    return nodal_imperfection_from_function(mesh, f)


def make_nguyen_low_load_model():
    mesh = StructuredRectangleMesh(1000.0, 500.0, 1, 1)
    q0 = halfwave(mesh, 0.5)
    ref = np.zeros(mesh.ndof)
    for n in mesh.edge_nodes("right"):
        ref[mesh.node_dof(n, U)] = -50.0
    p = NguyenConcreteParameters(fc=20.0, ft=2.0, E0=20000.0, nu=0.18, eps_c0=0.002)
    mat = NguyenConcreteMonotonic(p)
    h = 20.0
    layers = tuple(ConcreteLayer(-h/2+i*h/5, -h/2+(i+1)*h/5, mat) for i in range(5))
    model = BranchCGlobalModel(mesh, layers, q0, ref)
    fixed = set()
    for n in mesh.edge_nodes("left"):
        fixed.add(mesh.node_dof(n, U))
    fixed.add(mesh.node_dof(mesh.node_id(0,0), V))
    for edge in ("left", "right", "bottom", "top"):
        for n in mesh.edge_nodes(edge):
            fixed.add(mesh.node_dof(n, W))
    return model, DirichletBoundary.zeros(sorted(fixed))


def test_branch_c_arc_length_low_load_equilibria_and_transactional_commit():
    model, bc = make_nguyen_low_load_model()
    initial_state = model.initial_state()
    metric = ArcLengthMetric.nguyen_nodal(
        model.mesh, displacement_scale=0.01, lambda_scale=1.0
    )
    path = solve_arc_length_path(
        model, bc,
        committed_state=initial_state,
        metric=metric,
        options=ArcLengthOptions(
            initial_step_size=0.08,
            min_step_size=0.01,
            max_step_size=0.08,
            max_steps=6,
            max_iterations=35,
            absolute_tolerance=1e-8,
            relative_tolerance=1e-9,
            constraint_tolerance=1e-10,
        ),
    )
    assert path.converged, path.reason
    assert len(path.steps) == 6
    free = bc.free_dofs(model.ndof)
    for step in path.steps:
        assert np.linalg.norm(step.evaluation.residual[free]) < 1e-6
    assert initial_state == model.initial_state()
    assert path.committed_state == path.steps[-1].committed_state

    # At the same load factor, the source Newton equilibrium must agree pre-peak.
    final = path.steps[-1]
    fixed = solve_fixed_load(
        model, bc,
        load_factor=final.load_factor,
        q_initial=final.q,
        committed_state=path.steps[-2].committed_state,
        options=NewtonOptions(relative_tolerance=1e-10, absolute_tolerance=1e-8),
    )
    assert fixed.converged, fixed.reason
    np.testing.assert_allclose(fixed.q, final.q, rtol=2e-7, atol=2e-10)

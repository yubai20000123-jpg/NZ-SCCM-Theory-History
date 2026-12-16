import numpy as np

from n_branch_c.audit import directional_derivative, relative_error
from n_branch_c.global_model import (
    BranchCGlobalModel,
    ReinforcementDefinition,
    StructuredRectangleMesh,
    U, V, W,
    nodal_imperfection_from_function,
)
from n_branch_c.layers import ConcreteLayer
from n_branch_c.materials import BilinearSteel, LinearElasticPlaneStress
from n_branch_c.solver import DirichletBoundary, NewtonOptions, solve_fixed_load


def elastic_layers(h=20.0, n=3):
    mat = LinearElasticPlaneStress(E=30000.0, nu=0.2)
    return tuple(ConcreteLayer(-h/2+i*h/n, -h/2+(i+1)*h/n, mat) for i in range(n))


def halfwave(mesh, amp=0.8):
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


def test_structured_4_by_8_nguyen_mesh_has_32_concrete_and_76_bar_segments():
    # Nguyen/Swartz Chapter-5 identity: 4 across width x 8 along length.
    mesh = StructuredRectangleMesh(2440.0, 1220.0, nx=8, ny=4)
    assert mesh.element_count == 32
    assert len(mesh.reinforcement_segments("x")) == 40
    assert len(mesh.reinforcement_segments("y")) == 36
    assert len(mesh.reinforcement_segments("x")) + len(mesh.reinforcement_segments("y")) == 76


def test_global_concrete_assembly_matches_single_element_permutation():
    mesh = StructuredRectangleMesh(800.0, 400.0, 1, 1)
    q0 = halfwave(mesh)
    model = BranchCGlobalModel(mesh, elastic_layers(), q0, np.zeros(mesh.ndof))
    rng = np.random.default_rng(81)
    q = rng.normal(scale=1e-4, size=mesh.ndof)
    ev = model.evaluate(q, load_factor=0.0)
    nodes, element = model.concrete_elements[0]
    dofs = mesh.concrete_dofs(nodes)
    local = element.evaluate(q[dofs])
    expected_r = np.zeros(mesh.ndof); expected_r[dofs] = local.residual
    expected_k = np.zeros((mesh.ndof, mesh.ndof)); expected_k[np.ix_(dofs,dofs)] = local.tangent
    np.testing.assert_allclose(ev.residual, expected_r)
    np.testing.assert_allclose(ev.tangent, expected_k)


def test_full_global_elastic_model_tangent_matches_directional_derivative():
    mesh = StructuredRectangleMesh(600.0, 300.0, 2, 1)
    q0 = halfwave(mesh, 0.5)
    load = np.zeros(mesh.ndof)
    steel = BilinearSteel(E=200000.0, fy=530.0)
    model = BranchCGlobalModel(
        mesh, elastic_layers(h=18.0, n=4), q0, load,
        reinforcement=(
            ReinforcementDefinition("x", 12.0, 6.0, steel),
            ReinforcementDefinition("y", 10.0, -6.0, steel),
        ),
    )
    rng = np.random.default_rng(182)
    q = rng.normal(scale=2e-5, size=mesh.ndof)
    p = rng.normal(size=mesh.ndof)
    # respect mixed physical scales of derivative DOFs
    for n in range(mesh.node_count):
        q[6*n+3:6*n+5] *= 1e-2; q[6*n+5] *= 1e-4
        p[6*n+3:6*n+5] *= 1e-2; p[6*n+5] *= 1e-4
    state = model.initial_state()
    base = model.evaluate(q, load_factor=0.0, committed_state=state)
    fd = directional_derivative(
        lambda x: model.evaluate(x, load_factor=0.0, committed_state=state).residual,
        q, p, h=1e-7,
    )
    assert relative_error(fd, base.tangent @ p) < 3e-8


def make_low_load_model():
    mesh = StructuredRectangleMesh(1000.0, 500.0, 1, 1)
    q0 = halfwave(mesh, 1.25)
    ref = np.zeros(mesh.ndof)
    right = mesh.edge_nodes("right")
    for n in right:
        ref[mesh.node_dof(n, U)] = -500.0 / len(right)
    steel = BilinearSteel(E=200000.0, fy=530.0)
    model = BranchCGlobalModel(
        mesh, elastic_layers(h=20.0, n=5), q0, ref,
        reinforcement=(
            ReinforcementDefinition("x", 15.0, 7.0, steel),
            ReinforcementDefinition("x", 15.0, -7.0, steel),
            ReinforcementDefinition("y", 12.0, 0.0, steel),
        ),
    )
    fixed = set()
    for n in mesh.edge_nodes("left"):
        fixed.add(mesh.node_dof(n, U))
    fixed.add(mesh.node_dof(mesh.node_id(0,0), V))
    for edge in ("left","right","bottom","top"):
        for n in mesh.edge_nodes(edge):
            fixed.add(mesh.node_dof(n, W))
    return model, DirichletBoundary.zeros(sorted(fixed))


def test_source_newton_converges_low_load_and_commits_only_converged_trial():
    model, bc = make_low_load_model()
    initial_state = model.initial_state()
    result = solve_fixed_load(
        model, bc, load_factor=1.0, committed_state=initial_state,
        options=NewtonOptions(mode="newton", relative_tolerance=1e-10, absolute_tolerance=1e-8),
    )
    assert result.converged, result.reason
    free = bc.free_dofs(model.ndof)
    assert np.linalg.norm(result.evaluation.residual[free]) < 1e-7
    assert result.committed_state != initial_state
    assert initial_state == model.initial_state()


def test_modified_newton_converges_same_low_load_equilibrium():
    model, bc = make_low_load_model()
    standard = solve_fixed_load(model, bc, load_factor=1.0)
    modified = solve_fixed_load(
        model, bc, load_factor=1.0,
        options=NewtonOptions(mode="modified_newton", max_iterations=60, relative_tolerance=1e-10),
    )
    assert standard.converged and modified.converged
    np.testing.assert_allclose(modified.q, standard.q, rtol=2e-8, atol=2e-10)


def test_dirichlet_elimination_preserves_prescribed_values():
    model, bc = make_low_load_model()
    q = np.ones(model.ndof)
    enforced = bc.enforce(q)
    np.testing.assert_allclose(enforced[bc.dofs], 0.0)
    assert len(bc.free_dofs(model.ndof)) + len(bc.dofs) == model.ndof


def test_nguyen_production_material_converges_incremental_monotonic_low_load_path():
    from n_branch_c.materials import NguyenConcreteParameters, NguyenConcreteMonotonic
    from n_branch_c.solver import solve_load_steps

    mesh = StructuredRectangleMesh(1000.0, 500.0, 1, 1)
    q0 = halfwave(mesh, 0.5)
    ref = np.zeros(mesh.ndof)
    for n in mesh.edge_nodes("right"):
        ref[mesh.node_dof(n, U)] = -50.0  # total reference load = -100 N
    p = NguyenConcreteParameters(fc=20.0, ft=2.0, E0=20000.0, nu=0.18, eps_c0=0.002)
    mat = NguyenConcreteMonotonic(p)
    h = 20.0
    layers = tuple(
        ConcreteLayer(-h/2+i*h/5, -h/2+(i+1)*h/5, mat) for i in range(5)
    )
    model = BranchCGlobalModel(mesh, layers, q0, ref)
    fixed = set()
    for n in mesh.edge_nodes("left"):
        fixed.add(mesh.node_dof(n, U))
    fixed.add(mesh.node_dof(mesh.node_id(0,0), V))
    for edge in ("left","right","bottom","top"):
        for n in mesh.edge_nodes(edge):
            fixed.add(mesh.node_dof(n, W))
    bc = DirichletBoundary.zeros(sorted(fixed))
    path = solve_load_steps(
        model, bc, np.linspace(0.1, 1.0, 10),
        options=NewtonOptions(mode="newton", max_iterations=60, relative_tolerance=1e-8),
    )
    modified = solve_load_steps(
        model, bc, np.linspace(0.1, 1.0, 10),
        options=NewtonOptions(mode="modified_newton", max_iterations=80, relative_tolerance=1e-8),
    )
    assert path.converged, path.reason
    assert modified.converged, modified.reason
    assert len(path.steps) == 10
    free = bc.free_dofs(model.ndof)
    assert np.linalg.norm(path.steps[-1].evaluation.residual[free]) < 1e-6
    np.testing.assert_allclose(modified.q, path.q, rtol=2e-8, atol=2e-10)
    states = {
        s for e in path.steps[-1].evaluation.concrete_source_states for gp in e for s in gp
    }
    assert states == {"U"}

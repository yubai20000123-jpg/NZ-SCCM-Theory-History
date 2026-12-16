import numpy as np

from n_branch_c import (
    BranchCGlobalModel,
    NewtonOptions,
    StructuredRectangleMesh,
    solve_fixed_load,
)
from n_branch_c.layers import ConcreteLayer
from n_branch_c.materials import (
    ConcreteRegime,
    NguyenConcreteMonotonic,
    NguyenConcreteParameters,
    NguyenConcreteState,
)
from n_branch_c.solver import DirichletBoundary
from tests.test_r12_degenerations_final_gate import (
    _committed_uniform_concrete_state,
    _membrane_equilibrium_boundary,
    affine_membrane_q,
)


def _cc_equilibrium_problem():
    p = NguyenConcreteParameters(fc=20.0, ft=2.0, E0=20000.0, nu=0.18, eps_c0=0.002)
    material = NguyenConcreteMonotonic(p)
    mesh = StructuredRectangleMesh(1000.0, 500.0, 1, 1)
    layers = tuple(
        ConcreteLayer(-10.0 + i * 4.0, -10.0 + (i + 1) * 4.0, material)
        for i in range(5)
    )
    zero = np.zeros(mesh.ndof)
    base = BranchCGlobalModel(mesh, layers, zero, zero)
    state = NguyenConcreteState(
        regime=ConcreteRegime.COMPRESSION_COMPRESSION_CRUSHED,
        peak_stress1=-p.fc,
        peak_stress2=-p.fc,
        peak_strain1=-p.eps_c0,
        peak_strain2=-p.eps_c0,
    )
    committed = _committed_uniform_concrete_state(base, layers, state)
    target = affine_membrane_q(mesh, -3.0e-3, -2.5e-3)
    bc = _membrane_equilibrium_boundary(mesh)
    free = bc.free_dofs(mesh.ndof)
    target_eval = base.evaluate(target, load_factor=0.0, committed_state=committed)
    reference = np.zeros(mesh.ndof)
    reference[free] = target_eval.residual[free]
    model = BranchCGlobalModel(mesh, layers, zero, reference)
    return model, bc, committed, target, free


def test_source_newton_anderson_globalizes_cc_without_material_change():
    model, bc, committed, target, free = _cc_equilibrium_problem()
    disabled = solve_fixed_load(
        model,
        bc,
        load_factor=1.0,
        q_initial=0.97 * target,
        committed_state=committed,
        options=NewtonOptions(
            max_iterations=80,
            relative_tolerance=1.0e-9,
            absolute_tolerance=1.0e-7,
            source_newton_anderson=False,
        ),
    )
    assert not disabled.converged
    assert disabled.reason == "LINE_SEARCH_AND_SOURCE_NEWTON_ANDERSON_FAILED"

    enabled = solve_fixed_load(
        model,
        bc,
        load_factor=1.0,
        q_initial=0.97 * target,
        committed_state=committed,
        options=NewtonOptions(
            max_iterations=80,
            relative_tolerance=1.0e-9,
            absolute_tolerance=1.0e-7,
            source_newton_anderson=True,
        ),
    )
    assert enabled.converged, enabled.reason
    assert np.linalg.norm(enabled.evaluation.residual[free]) < 1.0e-6
    np.testing.assert_allclose(enabled.q, target, rtol=0.0, atol=1.0e-9)
    states = {s for e in enabled.evaluation.concrete_source_states for gp in e for s in gp}
    assert states == {"CC"}


def _tt_boundary(mesh: StructuredRectangleMesh, t: float) -> DirichletBoundary:
    ex = 1.5e-4 * t
    ey = 1.2e-4 * t
    dofs = []
    values = []
    for node in range(mesh.node_count):
        x, y = mesh.node_coordinates(node)
        ix = node % (mesh.nx + 1)
        iy = node // (mesh.nx + 1)
        for component in (2, 3, 4, 5):
            dofs.append(mesh.node_dof(node, component))
            values.append(0.0)
        if ix in (0, mesh.nx) or iy in (0, mesh.ny):
            dofs.extend((mesh.node_dof(node, 0), mesh.node_dof(node, 1)))
            values.extend((ex * x, ey * y))
    order = np.argsort(dofs)
    return DirichletBoundary(
        np.asarray(dofs, dtype=int)[order],
        np.asarray(values, dtype=float)[order],
    )


def test_natural_u_to_tt_global_path_converges_with_source_step_cutback():
    p = NguyenConcreteParameters(fc=20.0, ft=2.0, E0=20000.0, nu=0.18, eps_c0=0.002)
    material = NguyenConcreteMonotonic(p)
    mesh = StructuredRectangleMesh(1000.0, 500.0, 2, 2)
    model = BranchCGlobalModel(
        mesh,
        (ConcreteLayer(-10.0, 10.0, material),),
        np.zeros(mesh.ndof),
        np.zeros(mesh.ndof),
    )
    q = np.zeros(mesh.ndof)
    state = model.initial_state()
    # The 0.8125 point is the deterministic cutback between two nominal eighths.
    sequence = (0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.8125, 0.875, 0.9375, 1.0)
    observed = []
    for t in sequence:
        bc = _tt_boundary(mesh, t)
        result = solve_fixed_load(
            model,
            bc,
            load_factor=0.0,
            q_initial=bc.enforce(q),
            committed_state=state,
            options=NewtonOptions(
                max_iterations=160,
                relative_tolerance=1.0e-10,
                absolute_tolerance=1.0e-8,
                source_newton_anderson=True,
            ),
        )
        assert result.converged, (t, result.reason)
        q = result.q
        state = result.committed_state
        observed.append({s for e in result.evaluation.concrete_source_states for gp in e for s in gp})
    assert observed[0] == {"U"}
    assert observed[-1] == {"TT"}

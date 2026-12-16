from dataclasses import dataclass
import numpy as np

from n_branch_c import (
    BilinearSteel,
    BranchCGlobalModel,
    DirichletBoundary,
    NguyenConcreteMonotonic,
    NguyenConcreteParameters,
    NguyenConcreteState,
    ConcreteRegime,
    ReinforcementDefinition,
    StructuredRectangleMesh,
    affine_membrane_q,
    assemble_branch_a_transverse_system,
    assemble_branch_p_transverse_tangent,
    nodal_imperfection_from_function,
    simply_supported_transverse_free_dofs,
    smallest_positive_linear_buckling_factor,
    transverse_dofs,
    WX, WY, WXY,
)
from n_branch_c.audit import directional_derivative, relative_error
from n_branch_c.layers import ConcreteLayer
from n_branch_c.materials import LinearElasticPlaneStress, MaterialResponse


def sine_imperfection(mesh, amp):
    L, B = mesh.length_x, mesh.length_y
    def field(x, y):
        sx, cx = np.sin(np.pi*x/L), np.cos(np.pi*x/L)
        sy, cy = np.sin(np.pi*y/B), np.cos(np.pi*y/B)
        return (
            amp*sx*sy,
            amp*np.pi/L*cx*sy,
            amp*np.pi/B*sx*cy,
            amp*np.pi*np.pi/(L*B)*cx*cy,
        )
    return nodal_imperfection_from_function(mesh, field)


def test_complete_branch_c_degenerates_exactly_to_branch_p_matrix_and_eigenpair():
    mesh = StructuredRectangleMesh(1000.0, 500.0, 2, 2)
    h = 20.0
    nu = 0.2
    layers = (ConcreteLayer(-h/2, h/2, LinearElasticPlaneStress(30000.0, nu)),)
    zero = np.zeros(mesh.ndof)
    model = BranchCGlobalModel(mesh, layers, zero, zero)
    q_unit = affine_membrane_q(mesh, -1.0e-4, nu*1.0e-4)

    kp0 = assemble_branch_p_transverse_tangent(model, zero)
    kp1 = assemble_branch_p_transverse_tangent(model, q_unit)
    kc0 = model.evaluate(zero, load_factor=0.0).tangent
    kc1 = model.evaluate(q_unit, load_factor=0.0).tangent
    td = transverse_dofs(mesh)
    np.testing.assert_allclose(kc0[np.ix_(td, td)], kp0[np.ix_(td, td)], rtol=0.0, atol=1e-12)
    np.testing.assert_allclose(kc1[np.ix_(td, td)], kp1[np.ix_(td, td)], rtol=0.0, atol=1e-12)

    free = simply_supported_transverse_free_dofs(mesh)
    lp, mp = smallest_positive_linear_buckling_factor(kp0, kp1, free)
    lc, mc = smallest_positive_linear_buckling_factor(kc0, kc1, free)
    assert abs(lc-lp)/lp < 1.0e-13
    assert abs(float(mp @ mc)) > 1.0-1.0e-12


def test_complete_branch_c_asymptotically_degenerates_to_branch_a_small_imperfection():
    mesh = StructuredRectangleMesh(1000.0, 500.0, 2, 2)
    h = 20.0
    nu = 0.2
    layers = (ConcreteLayer(-h/2, h/2, LinearElasticPlaneStress(30000.0, nu)),)
    zero = np.zeros(mesh.ndof)
    base = BranchCGlobalModel(mesh, layers, zero, zero)
    q_unit = affine_membrane_q(mesh, -1.0e-4, nu*1.0e-4)
    k0 = assemble_branch_p_transverse_tangent(base, zero)
    k1 = assemble_branch_p_transverse_tangent(base, q_unit)
    free = simply_supported_transverse_free_dofs(mesh)
    lcr, _ = smallest_positive_linear_buckling_factor(k0, k1, free)
    qmem = 0.30*lcr*q_unit

    amplitudes = (1.25, 0.625, 0.3125, 0.15625)
    errors = []
    for amp in amplitudes:
        model = BranchCGlobalModel(mesh, layers, sine_imperfection(mesh, amp), zero)
        complete = model.evaluate(qmem, load_factor=0.0)
        approx = assemble_branch_a_transverse_system(model, qmem)
        rc = complete.residual[free]
        ra = approx.residual_at_zero_increment[free]
        np.testing.assert_allclose(rc, ra, rtol=1e-12, atol=1e-10)
        dc = np.linalg.solve(complete.tangent[np.ix_(free, free)], -rc)
        da = np.linalg.solve(approx.tangent[np.ix_(free, free)], -ra)
        errors.append(float(np.linalg.norm(dc-da)/np.linalg.norm(da)))

    # The terms excluded by Branch A are quadratic in q0; halving q0 therefore
    # reduces the relative correction error by approximately four.
    ratios = [errors[i]/errors[i+1] for i in range(len(errors)-1)]
    assert all(3.7 < r < 4.3 for r in ratios)
    assert errors[-1] < 4.0e-4


@dataclass(frozen=True)
class FrozenSourceLinearization:
    eps_ref: np.ndarray
    stress_ref: np.ndarray
    tangent_ref: np.ndarray
    label: str

    def update(self, strain, committed_state=None):
        stress = self.stress_ref + np.einsum("ijkl,kl->ij", self.tangent_ref, strain-self.eps_ref)
        return MaterialResponse(stress, self.tangent_ref, committed_state, self.label)


def _source_response(regime, material, p):
    G = p.E0/(2.0*(1.0+p.nu)); ec = p.eps_t0
    if regime == "U":
        eps = np.diag([-4.0e-4, -2.0e-4])
        state = NguyenConcreteState()
    elif regime == "TC":
        eps = np.diag([3.0e-4, -1.0e-3])
        state = NguyenConcreteState(
            regime=ConcreteRegime.TENSION_COMPRESSION_CRACKED,
            eps_cr1=ec, f_cr1=p.ft, g_precrack=G, gt_precrack=G,
        )
    elif regime == "TT":
        eps = np.diag([3.0e-4, 2.0e-4])
        state = NguyenConcreteState(
            regime=ConcreteRegime.TENSION_TENSION_CRACKED,
            eps_cr1=ec, eps_cr2=ec, f_cr1=p.ft, f_cr2=p.ft,
            g_precrack=G, gt_precrack=G,
        )
    elif regime == "CC":
        eps = np.diag([-3.0e-3, -2.5e-3])
        state = NguyenConcreteState(
            regime=ConcreteRegime.COMPRESSION_COMPRESSION_CRUSHED,
            peak_stress1=-p.fc, peak_stress2=-p.fc,
            peak_strain1=-p.eps_c0, peak_strain2=-p.eps_c0,
        )
    elif regime == "TCX":
        eps = np.diag([3.0e-4, -3.0e-3])
        state = NguyenConcreteState(
            regime=ConcreteRegime.TENSION_COMPRESSION_CRUSHED,
            eps_cr1=ec, f_cr1=p.ft, g_precrack=G, gt_precrack=G,
            peak_stress2=-p.fc, peak_strain2=-p.eps_c0,
        )
    else:
        raise ValueError(regime)
    return eps, material.update(eps, state)


def test_global_mixed_nguyen_source_linearizations_and_yielded_steel_assemble_exactly():
    p = NguyenConcreteParameters(fc=20.0, ft=2.0, E0=20000.0, nu=0.18, eps_c0=0.002)
    source = NguyenConcreteMonotonic(p)
    regimes = ("U", "TC", "TT", "CC", "TCX")
    source_returns = [_source_response(r, source, p) for r in regimes]

    mesh = StructuredRectangleMesh(1000.0, 500.0, 1, 1)
    q_base = affine_membrane_q(mesh, 3.0e-3, -1.0e-3)
    eps_base = np.diag([3.0e-3, -1.0e-3])
    h = 20.0
    layers = []
    for i, (regime, (_, response)) in enumerate(zip(regimes, source_returns)):
        layers.append(ConcreteLayer(
            -h/2+i*h/5, -h/2+(i+1)*h/5,
            FrozenSourceLinearization(eps_base, response.stress, response.tangent, regime),
        ))
    steel = BilinearSteel(E=200000.0, fy=500.0, Eh=1000.0)
    model = BranchCGlobalModel(
        mesh, tuple(layers), sine_imperfection(mesh, 0.5), np.zeros(mesh.ndof),
        reinforcement=(ReinforcementDefinition("x", 10.0, 0.0, steel),),
    )
    evaluation = model.evaluate(q_base, load_factor=0.0)
    rng = np.random.default_rng(1206)
    direction = rng.normal(size=mesh.ndof)
    for n in range(mesh.node_count):
        direction[mesh.node_dof(n, WX)] *= 1.0e-2
        direction[mesh.node_dof(n, WY)] *= 1.0e-2
        direction[mesh.node_dof(n, WXY)] *= 1.0e-4
    fd = directional_derivative(
        lambda x: model.evaluate(x, load_factor=0.0).residual,
        q_base, direction, h=2.0e-7,
    )
    assert relative_error(fd, evaluation.tangent @ direction) < 2.0e-8
    assert set(regimes) == {s for e in evaluation.concrete_source_states for gp in e for s in gp}


def _committed_uniform_concrete_state(model, layers, state, steel_state=None):
    from n_branch_c.global_model import GlobalCommittedState
    from n_branch_c.residual import ElementCommittedState
    from n_branch_c.reinforcement import ReinforcementCommittedState
    from n_branch_c.materials import NguyenSteelState
    concrete = tuple(
        ElementCommittedState(tuple(tuple(state for _ in layers) for __ in range(element.gauss_point_count)))
        for _, element in model.concrete_elements
    )
    reinforcement = tuple(
        ReinforcementCommittedState(tuple((steel_state or NguyenSteelState()) for _ in range(bar.gauss_point_count)))
        for _, bar in model.reinforcement_elements
    )
    return GlobalCommittedState(concrete, reinforcement)


def _membrane_equilibrium_boundary(mesh):
    fixed = set()
    for n in mesh.edge_nodes("left"):
        fixed.add(mesh.node_dof(n, 0))
    fixed.add(mesh.node_dof(mesh.node_id(0, 0), 1))
    for n in range(mesh.node_count):
        for component in (2, 3, 4, 5):
            fixed.add(mesh.node_dof(n, component))
    return DirichletBoundary.zeros(sorted(fixed))


def test_source_newton_equilibrates_all_nguyen_concrete_regimes_without_new_material():
    from n_branch_c import NewtonOptions, solve_fixed_load
    p = NguyenConcreteParameters(fc=20.0, ft=2.0, E0=20000.0, nu=0.18, eps_c0=0.002)
    material = NguyenConcreteMonotonic(p)
    G = p.E0/(2.0*(1.0+p.nu)); ec = p.eps_t0
    cases = (
        ("U", -4.0e-4, -2.0e-4, NguyenConcreteState()),
        ("TC", 3.0e-4, -1.0e-3, NguyenConcreteState(
            regime=ConcreteRegime.TENSION_COMPRESSION_CRACKED,
            eps_cr1=ec, f_cr1=p.ft, g_precrack=G, gt_precrack=G)),
        ("TT", 3.0e-4, 2.0e-4, NguyenConcreteState(
            regime=ConcreteRegime.TENSION_TENSION_CRACKED,
            eps_cr1=ec, eps_cr2=ec, f_cr1=p.ft, f_cr2=p.ft,
            g_precrack=G, gt_precrack=G)),
        ("CC", -3.0e-3, -2.5e-3, NguyenConcreteState(
            regime=ConcreteRegime.COMPRESSION_COMPRESSION_CRUSHED,
            peak_stress1=-p.fc, peak_stress2=-p.fc,
            peak_strain1=-p.eps_c0, peak_strain2=-p.eps_c0)),
        ("TCX", 3.0e-4, -3.0e-3, NguyenConcreteState(
            regime=ConcreteRegime.TENSION_COMPRESSION_CRUSHED,
            eps_cr1=ec, f_cr1=p.ft, g_precrack=G, gt_precrack=G,
            peak_stress2=-p.fc, peak_strain2=-p.eps_c0)),
    )
    for label, ex, ey, state in cases:
        mesh = StructuredRectangleMesh(1000.0, 500.0, 1, 1)
        h = 20.0
        layers = tuple(ConcreteLayer(-h/2+i*h/5, -h/2+(i+1)*h/5, material) for i in range(5))
        zero = np.zeros(mesh.ndof)
        base = BranchCGlobalModel(mesh, layers, zero, zero)
        committed = _committed_uniform_concrete_state(base, layers, state)
        target = affine_membrane_q(mesh, ex, ey)
        bc = _membrane_equilibrium_boundary(mesh)
        free = bc.free_dofs(mesh.ndof)
        target_eval = base.evaluate(target, load_factor=0.0, committed_state=committed)
        reference = np.zeros(mesh.ndof)
        reference[free] = target_eval.residual[free]
        model = BranchCGlobalModel(mesh, layers, zero, reference)
        result = solve_fixed_load(
            model, bc, load_factor=1.0, q_initial=0.97*target,
            committed_state=committed,
            options=NewtonOptions(
                mode="newton", max_iterations=80,
                relative_tolerance=1.0e-9, absolute_tolerance=1.0e-7,
                line_search=True,
            ),
        )
        assert result.converged, (label, result.reason)
        assert np.linalg.norm(result.evaluation.residual[free]) < 3.0e-5
        states = {s for e in result.evaluation.concrete_source_states for gp in e for s in gp}
        assert states == {label}


def test_source_newton_equilibrates_first_yield_branch_of_nguyen_steel():
    from n_branch_c import NewtonOptions, solve_fixed_load
    from n_branch_c.materials import NguyenSteelState
    p = NguyenConcreteParameters(fc=20.0, ft=2.0, E0=20000.0, nu=0.18, eps_c0=0.002)
    material = NguyenConcreteMonotonic(p)
    G = p.E0/(2.0*(1.0+p.nu)); ec = p.eps_t0
    tc_state = NguyenConcreteState(
        regime=ConcreteRegime.TENSION_COMPRESSION_CRACKED,
        eps_cr1=ec, f_cr1=p.ft, g_precrack=G, gt_precrack=G,
    )
    mesh = StructuredRectangleMesh(1000.0, 500.0, 1, 1)
    h = 20.0
    layers = tuple(ConcreteLayer(-h/2+i*h/5, -h/2+(i+1)*h/5, material) for i in range(5))
    steel = BilinearSteel(E=200000.0, fy=500.0, Eh=1000.0)
    reinforcement = (ReinforcementDefinition("x", 10.0, 0.0, steel),)
    zero = np.zeros(mesh.ndof)
    base = BranchCGlobalModel(mesh, layers, zero, zero, reinforcement=reinforcement)
    committed = _committed_uniform_concrete_state(
        base, layers, tc_state,
        NguyenSteelState(max_strain=0.00255, stress_at_max=500.05),
    )
    target = affine_membrane_q(mesh, 0.003, -0.001)
    bc = _membrane_equilibrium_boundary(mesh)
    free = bc.free_dofs(mesh.ndof)
    target_eval = base.evaluate(target, load_factor=0.0, committed_state=committed)
    reference = np.zeros(mesh.ndof)
    reference[free] = target_eval.residual[free]
    model = BranchCGlobalModel(mesh, layers, zero, reference, reinforcement=reinforcement)
    # The Appendix-B steel envelope has a first-yield kink.  Plain source Newton is
    # used without residual backtracking across that kink; this does not alter the
    # residual, material or tangent.
    result = solve_fixed_load(
        model, bc, load_factor=1.0, q_initial=0.999*target,
        committed_state=committed,
        options=NewtonOptions(
            mode="newton", max_iterations=30,
            relative_tolerance=1.0e-10, absolute_tolerance=1.0e-7,
            line_search=False,
        ),
    )
    assert result.converged, result.reason
    assert np.linalg.norm(result.evaluation.residual[free]) < 1.0e-6

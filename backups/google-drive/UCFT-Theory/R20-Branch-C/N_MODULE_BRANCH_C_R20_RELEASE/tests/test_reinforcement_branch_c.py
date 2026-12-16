import numpy as np

from n_branch_c.audit import directional_derivative, relative_error
from n_branch_c.materials import BilinearSteel, NguyenSteelState
from n_branch_c.reinforcement import BranchCReinforcementBeam, hermite_beam_operators


def test_nguyen_cubic_beam_interpolation_has_exact_nodal_values_and_slopes():
    L = 7.3
    for s, expected_w, expected_slope in ((0.0, 0, 1), (L, 2, 3)):
        H, B1, _ = hermite_beam_operators(L, s)
        np.testing.assert_allclose(H[expected_w], 1.0, atol=1e-14)
        np.testing.assert_allclose(B1[expected_slope], 1.0, atol=1e-14)
        others_h = np.delete(H, expected_w)
        np.testing.assert_allclose(others_h, 0.0, atol=1e-14)
        others_b = np.delete(B1, expected_slope)
        np.testing.assert_allclose(others_b, 0.0, atol=1e-14)


def test_reinforcement_complete_branch_c_tangent_matches_directional_derivative():
    rng = np.random.default_rng(104)
    bar = BranchCReinforcementBeam(
        length=250.0,
        area=18.0,
        z=8.0,
        orientation="x",
        material=BilinearSteel(E=200000.0, fy=530.0, Eh=1000.0),
        q0_beam=np.array([0.0, 2.0e-3, 0.0, -1.5e-3]),
        gauss_order=4,
    )
    q = np.array([0.0, -0.10, 0.0, 1.0e-3, 0.04, -0.8e-3])
    p = rng.normal(size=6)
    p[2:] *= 1.0e-3
    state = bar.initial_state()
    base = bar.evaluate(q, committed_state=state)
    fd = directional_derivative(
        lambda x: bar.evaluate(x, committed_state=state).residual,
        q, p, h=1.0e-7,
    )
    assert relative_error(fd, base.tangent @ p) < 2.0e-8


def test_reinforcement_small_perturbation_recovers_nguyen_eqs_4_36_and_4_37():
    L = 300.0
    As = 25.0
    hr = 12.0
    E = 200000.0
    eps = -2.0e-4
    steel = BilinearSteel(E=E, fy=530.0, Eh=0.0)
    bar = BranchCReinforcementBeam(
        length=L, area=As, z=hr, orientation="x", material=steel,
        q0_beam=np.zeros(4), gauss_order=5,
    )
    q = np.array([0.0, eps * L, 0.0, 0.0, 0.0, 0.0])
    ev = bar.evaluate(q)
    sig = E * eps
    Kb = As * hr**2 * E * np.array([
        [12/L**3, 6/L**2, -12/L**3, 6/L**2],
        [6/L**2, 4/L, -6/L**2, 2/L],
        [-12/L**3, -6/L**2, 12/L**3, -6/L**2],
        [6/L**2, 2/L, -6/L**2, 4/L],
    ])
    S = sig * As * np.array([
        [6/(5*L), 1/10, -6/(5*L), 1/10],
        [1/10, 2*L/15, -1/10, -L/30],
        [-6/(5*L), -1/10, 6/(5*L), -1/10],
        [1/10, -L/30, -1/10, 2*L/15],
    ])
    np.testing.assert_allclose(ev.tangent[2:, 2:], Kb + S, rtol=1e-12, atol=1e-8)


def test_reinforcement_trial_state_does_not_mutate_committed_state():
    bar = BranchCReinforcementBeam(
        length=100.0, area=10.0, z=5.0, orientation="y",
        material=BilinearSteel(E=200000.0, fy=400.0), q0_beam=np.zeros(4),
    )
    state = bar.initial_state()
    q = np.array([0.0, 0.3, 0.0, 0.0, 0.0, 0.0])
    result = bar.evaluate(q, committed_state=state)
    assert state == bar.initial_state()
    assert result.trial_state != state

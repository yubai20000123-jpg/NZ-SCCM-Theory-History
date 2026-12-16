from __future__ import annotations

import inspect
import numpy as np
import pytest

import n_branch_c.materials as mat


def params() -> mat.NguyenConcreteParameters:
    return mat.NguyenConcreteParameters(
        fc=22.81,
        ft=2.281,
        E0=21730.0,
        nu=0.18,
        eps_c0=0.0021,
    )


def diag(e1: float, e2: float) -> np.ndarray:
    return np.diag([e1, e2]).astype(float)


def test_appendix_b_routes_have_only_source_independent_unknowns():
    p = params()
    state = mat.NguyenConcreteState()

    tt, dtt = mat._tt_uncracked_source(8.0e-5, 4.0e-5, p)
    tc, dtc = mat._tc_uncracked_source(7.75e-5, -4.25e-4, p, state)
    cc, dcc = mat._cc_uncracked_source(-2.0e-4, -5.0e-4, p, state)

    assert dtt.independent_unknowns == 0
    assert dtc.independent_unknowns == 1
    assert dcc.independent_unknowns == 2
    assert dtt.residual_norm == 0.0
    assert dtc.residual_norm <= 1.0e-10
    assert dcc.residual_norm <= 1.0e-10
    assert tt.stress[1] >= 0.0
    assert tc.stress[0] >= -1.0e-9 and tc.stress[1] <= 1.0e-9
    assert cc.stress[0] <= 1.0e-9 and cc.stress[1] <= 1.0e-9


def test_old_tc_failure_band_is_solved_without_generic_four_variable_root():
    p = params()
    m = mat.NguyenConcreteMonotonic(p)
    points = [
        (7.75e-5, -4.25e-4),
        (3.60e-4, -2.10e-3),
        (5.70e-4, -3.84e-3),
        (7.80e-4, -5.00e-3),
    ]
    for e1, e2 in points:
        response = m.update(diag(e1, e2), None)
        assert np.all(np.isfinite(response.stress))
        assert np.all(np.isfinite(response.tangent))
        repeated = m.update(diag(e1, e2), None)
        np.testing.assert_array_equal(repeated.stress, response.stress)
        np.testing.assert_array_equal(repeated.tangent, response.tangent)
        assert repeated.trial_state == response.trial_state

    source = inspect.getsource(mat)
    assert "_uncracked_root_fallback" not in source
    assert "scipy.optimize import root" not in source


@pytest.mark.parametrize(
    "name,path,expected",
    [
        ("U_TC", lambda t: diag(2.5e-4 * t, -1.2e-3 * t), mat.ConcreteRegime.TENSION_COMPRESSION_CRACKED),
        ("U_TT", lambda t: diag(2.5e-4 * t, 1.5e-4 * t), mat.ConcreteRegime.TENSION_TENSION_CRACKED),
        ("U_CC", lambda t: diag(-2.8e-3 * t, -3.5e-3 * t), mat.ConcreteRegime.COMPRESSION_COMPRESSION_CRUSHED),
        ("TC_TCX", lambda t: diag(8.0e-4 * t, -4.0e-3 * t), mat.ConcreteRegime.TENSION_COMPRESSION_CRUSHED),
    ],
)
def test_natural_source_paths_coarse_substep_match_fine_path(name, path, expected):
    p = params()
    m = mat.NguyenConcreteMonotonic(p)

    state = None
    fine = None
    for t in np.linspace(0.0, 1.0, 201)[1:]:
        fine = m.update(path(float(t)), state)
        state = fine.trial_state
    assert fine is not None

    coarse = m.update(path(1.0), None)
    assert fine.trial_state.regime == expected
    assert coarse.trial_state.regime == expected
    np.testing.assert_allclose(coarse.stress, fine.stress, rtol=1.0e-6, atol=2.0e-5)
    np.testing.assert_allclose(coarse.tangent, fine.tangent, rtol=1.0e-6, atol=2.0e-2)
    assert coarse.trial_state.source_strain == pytest.approx(fine.trial_state.source_strain)

    if expected in (
        mat.ConcreteRegime.TENSION_COMPRESSION_CRACKED,
        mat.ConcreteRegime.TENSION_COMPRESSION_CRUSHED,
    ):
        assert coarse.trial_state.eps_cr1 == pytest.approx(fine.trial_state.eps_cr1, rel=2.0e-5)
        assert coarse.trial_state.f_cr1 == pytest.approx(fine.trial_state.f_cr1, rel=2.0e-5)


def test_same_committed_state_and_trial_strain_is_a_deterministic_map():
    p = params()
    m = mat.NguyenConcreteMonotonic(p)
    first = m.update(diag(2.0e-4, -8.0e-4), None)
    target = diag(2.4e-4, -1.1e-3)
    a = m.update(target, first.trial_state)
    b = m.update(target, first.trial_state)
    np.testing.assert_array_equal(a.stress, b.stress)
    np.testing.assert_array_equal(a.tangent, b.tangent)
    assert a.trial_state == b.trial_state

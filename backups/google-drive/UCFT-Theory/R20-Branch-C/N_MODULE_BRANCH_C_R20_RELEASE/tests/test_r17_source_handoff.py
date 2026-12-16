from __future__ import annotations

import numpy as np

from n_branch_c.materials import (
    ConcreteRegime,
    NguyenConcreteMonotonic,
    NguyenConcreteParameters,
    _source_matrix_uncracked,
    _uncracked_response_with_diagnostics,
)
from n_branch_c.swartz import SWARTZ_PANELS


def _params() -> NguyenConcreteParameters:
    panel = SWARTZ_PANELS[10]  # only a material-parameter envelope point, not a panel analysis
    return NguyenConcreteParameters(
        fc=panel.analysis_strength_mpa,
        ft=0.10 * panel.analysis_strength_mpa,
        E0=panel.E0_mpa,
        nu=0.18,
        eps_c0=panel.eps_c0,
    )


def _diag(e1: float, e2: float) -> np.ndarray:
    return np.diag([e1, e2]).astype(float)


def _independent_stmodcc_stress(
    e1: float,
    e2: float,
    p: NguyenConcreteParameters,
    peak_stress: tuple[float, float],
    peak_strain: tuple[float, float],
) -> np.ndarray:
    """Independent transcription of Appendix-B ``stmodcc`` secant option."""
    s1p, s2p = peak_stress
    ep1, ep2 = peak_strain
    ebar1 = s1p / ep1
    ebar2 = s2p / ep2
    Dbar = _source_matrix_uncracked(ebar1, ebar2, p.nu)
    sigbar = Dbar @ np.array([e1, e2, 0.0])
    eps1u = sigbar[0] / ebar1
    eps2u = sigbar[1] / ebar2

    def secant(epsu: float, sigp: float, epsp: float, ebar: float) -> float:
        if epsu > p.gamma2 * epsp:
            sig = sigp * (1.0 - 0.9 * (epsu - epsp) / (epsp * (p.gamma2 - 1.0)))
        else:
            sig = 0.1 * sigp
        E = ebar if epsu == 0.0 else sig / epsu
        return min(ebar, max(p.modulus_floor, E))

    E1 = secant(eps1u, s1p, ep1, ebar1)
    E2 = secant(eps2u, s2p, ep2, ebar2)
    return _source_matrix_uncracked(E1, E2, p.nu) @ np.array([e1, e2, 0.0])


def test_appendix_b_cc_event_is_controlled_by_minor_equivalent_strain():
    p = _params()
    material = NguyenConcreteMonotonic(p)

    # Along this biaxial-compression path the major equivalent strain passes its
    # own peak first. Appendix B nevertheless remains in stmoduc until the minor
    # ratio eps2u/eps2p reaches one.
    t_before = 0.66
    e1 = -1.30 * p.eps_c0 * t_before
    e2 = -1.70 * p.eps_c0 * t_before
    source, _ = _uncracked_response_with_diagnostics(e1, e2, p, None)
    r1 = source.equivalent_strain[0] / source.peak_strain[0]
    r2 = source.equivalent_strain[1] / source.peak_strain[1]
    response = material.update(_diag(e1, e2), None)

    assert r1 > 1.0
    assert r2 < 1.0
    assert response.source_state == ConcreteRegime.UNDAMAGED.value

    t_after = 0.84
    response_after = material.update(
        _diag(-1.30 * p.eps_c0 * t_after, -1.70 * p.eps_c0 * t_after), None
    )
    assert response_after.source_state == ConcreteRegime.COMPRESSION_COMPRESSION_CRUSHED.value


def test_cc_handoff_matches_independent_appendix_b_stmodcc_transcription():
    p = _params()
    material = NguyenConcreteMonotonic(p)
    target = _diag(-1.30 * p.eps_c0 * 0.84, -1.70 * p.eps_c0 * 0.84)
    response = material.update(target, None)
    state = response.trial_state
    expected = _independent_stmodcc_stress(
        target[0, 0], target[1, 1], p,
        (state.peak_stress1, state.peak_stress2),
        (state.peak_strain1, state.peak_strain2),
    )
    actual = np.array([response.stress[0, 0], response.stress[1, 1], response.stress[0, 1]])
    assert response.source_state == ConcreteRegime.COMPRESSION_COMPRESSION_CRUSHED.value
    assert np.allclose(actual, expected, rtol=2.0e-12, atol=2.0e-12)

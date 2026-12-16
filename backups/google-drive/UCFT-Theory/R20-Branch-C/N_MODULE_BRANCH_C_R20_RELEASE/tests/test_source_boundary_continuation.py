import numpy as np
from n_branch_c.materials import NguyenConcreteMonotonic, NguyenConcreteParameters


def test_source_equivalent_uniaxial_equations_are_solved_at_quadrant_boundary():
    p=NguyenConcreteParameters(fc=22.81,ft=2.281,E0=21730.0,nu=0.18,eps_c0=0.00210)
    m=NguyenConcreteMonotonic(p)
    eps=np.array([[3.56230893936e-05,0.0],[0.0,-0.000198499233342]])
    r=m.update(eps,None)
    assert np.all(np.isfinite(r.stress))
    assert np.all(np.isfinite(r.tangent))
    assert r.source_state=='U'

def test_undamaged_trial_state_retains_appendix_b_estore_secants():
    import numpy as np
    from n_branch_c import NguyenConcreteMonotonic, NguyenConcreteParameters
    p = NguyenConcreteParameters(fc=22.0, ft=2.2, E0=22000.0, nu=0.18, eps_c0=0.002)
    m = NguyenConcreteMonotonic(p)
    r1 = m.update(np.diag([-2.0e-4, -1.0e-4]), m.initial_state())
    assert r1.trial_state.source_secant1 is not None
    assert r1.trial_state.source_secant2 is not None
    r2 = m.update(np.diag([-2.1e-4, -1.1e-4]), r1.trial_state)
    assert r2.source_state == "U"
    assert np.all(np.isfinite(r2.stress))

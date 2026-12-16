from n_branch_c.materials import NguyenConcreteMonotonic, NguyenConcreteParameters


def test_nguyen_material_plugin_is_constructible():
    m=NguyenConcreteMonotonic(NguyenConcreteParameters(fc=20,ft=2,E0=20000,nu=0.18,eps_c0=0.002))
    assert m.initial_state().regime.value == 'U'

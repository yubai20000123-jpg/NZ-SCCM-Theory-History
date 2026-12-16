import numpy as np
from n_branch_c.layers import ConcreteLayer, integrate_layers
from n_branch_c.materials import LinearElasticPlaneStress


def test_symmetric_linear_layers_recover_zero_B_and_exact_h3_over_12_D():
    E=30000.0; nu=0.2; h=20.0
    mat=LinearElasticPlaneStress(E,nu)
    layers=tuple(ConcreteLayer(-h/2+i*h/10,-h/2+(i+1)*h/10,mat) for i in range(10))
    r=integrate_layers(np.zeros((2,2)),np.zeros((2,2)),layers)
    assert np.linalg.norm(r.B) < 1e-8*np.linalg.norm(r.A)
    base=mat.update(np.zeros((2,2))).tangent
    np.testing.assert_allclose(r.A,base*h,rtol=1e-13,atol=1e-9)
    np.testing.assert_allclose(r.D,base*h**3/12.0,rtol=1e-13,atol=1e-8)

import numpy as np
from n_branch_c.hermite16 import Hermite16Rectangle


def test_nodal_interpolation_identity():
    e = Hermite16Rectangle(2.0, 3.0)
    nodes = [(0.0,0.0),(2.0,0.0),(2.0,3.0),(0.0,3.0)]
    rng = np.random.default_rng(7)
    q = rng.normal(size=16)
    for n,(x,y) in enumerate(nodes):
        op=e.operators(x,y)
        values=np.array([op['H']@q,op['Hx']@q,op['Hy']@q,op['Hxy']@q])
        np.testing.assert_allclose(values,q[4*n:4*n+4],rtol=2e-10,atol=2e-10)

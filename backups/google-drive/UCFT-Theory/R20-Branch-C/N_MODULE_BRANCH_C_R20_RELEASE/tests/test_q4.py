import numpy as np
from n_branch_c.q4 import q4_shape, rectangular_q4_derivatives


def test_q4_partition_unity_and_zero_derivative_sums():
    for xi,eta in [(-0.7,0.2),(0.0,0.0),(0.8,-0.4)]:
        N,dx,dy=rectangular_q4_derivatives(4.0,2.0,xi,eta)
        np.testing.assert_allclose(np.sum(N),1.0,rtol=0,atol=1e-15)
        np.testing.assert_allclose(np.sum(dx),0.0,atol=1e-15)
        np.testing.assert_allclose(np.sum(dy),0.0,atol=1e-15)

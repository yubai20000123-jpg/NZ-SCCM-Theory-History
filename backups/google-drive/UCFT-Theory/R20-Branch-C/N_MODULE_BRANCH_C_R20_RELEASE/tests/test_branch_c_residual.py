import numpy as np

from n_branch_c.audit import directional_derivative, relative_error
from n_branch_c.layers import ConcreteLayer, integrate_layers
from n_branch_c.materials import LinearElasticPlaneStress
from n_branch_c.residual import BranchCConcreteRectangle, ElementLoad


def layers(h=20.0, n=5):
    mat = LinearElasticPlaneStress(E=30000.0, nu=0.2)
    return tuple(
        ConcreteLayer(-h/2+i*h/n, -h/2+(i+1)*h/n, mat)
        for i in range(n)
    )


def q0_one_halfwave(hx=1000.0, hy=500.0, amp=1.25):
    # Values and exact derivatives of amp*sin(pi*x/hx)*sin(pi*y/hy)
    q = np.zeros(16)
    nodes=((0.0,0.0),(hx,0.0),(hx,hy),(0.0,hy))
    for a,(x,y) in enumerate(nodes):
        sx=np.sin(np.pi*x/hx); cx=np.cos(np.pi*x/hx)
        sy=np.sin(np.pi*y/hy); cy=np.cos(np.pi*y/hy)
        q[4*a+0]=amp*sx*sy
        q[4*a+1]=amp*(np.pi/hx)*cx*sy
        q[4*a+2]=amp*(np.pi/hy)*sx*cy
        q[4*a+3]=amp*(np.pi/hx)*(np.pi/hy)*cx*cy
    return q


def test_single_layer_section_recovers_exact_linear_bending_moment():
    h=20.0
    mat=LinearElasticPlaneStress(E=30000.0,nu=0.2)
    layer=(ConcreteLayer(-h/2,h/2,mat),)
    kappa=np.array([[1.2e-5,0.0],[0.0,-0.8e-5]])
    r=integrate_layers(np.zeros((2,2)),kappa,layer)
    c=mat.update(np.zeros((2,2))).tangent
    expected=np.einsum('ijkl,kl->ij',c,kappa)*h**3/12.0
    np.testing.assert_allclose(r.M,expected,rtol=1e-13,atol=1e-9)


def test_stress_free_initial_imperfection_has_zero_internal_residual():
    e=BranchCConcreteRectangle(1000.0,500.0,layers(),q0_one_halfwave())
    r=e.evaluate(np.zeros(24))
    np.testing.assert_allclose(r.residual,0.0,atol=1e-10)


def test_load_vector_and_lambda_derivative_are_exact():
    e=BranchCConcreteRectangle(1000.0,500.0,layers(),np.zeros(16))
    load=ElementLoad(np.arange(8,dtype=float),np.arange(16,dtype=float)+10.0)
    q=np.zeros(24)
    lam=0.37
    r=e.evaluate(q,load_factor=lam,load=load)
    np.testing.assert_allclose(r.residual,-lam*load.vector)
    np.testing.assert_allclose(r.residual_lambda,-load.vector)


def test_full_geometric_element_jacobian_matches_directional_derivative():
    rng=np.random.default_rng(421)
    e=BranchCConcreteRectangle(800.0,400.0,layers(h=18.0,n=6),q0_one_halfwave(800.0,400.0,0.9))
    q=np.zeros(24)
    q[:8]=rng.normal(scale=2.0e-3,size=8)
    q[8:]=rng.normal(scale=2.0e-4,size=16)
    # Slope and mixed-derivative DOFs have distinct dimensions; reduce them to a
    # physically moderate state for the audit.
    for a in range(4):
        q[8+4*a+1] *= 1.0e-2
        q[8+4*a+2] *= 1.0e-2
        q[8+4*a+3] *= 1.0e-4
    p=rng.normal(size=24)
    for a in range(4):
        p[8+4*a+1] *= 1.0e-2
        p[8+4*a+2] *= 1.0e-2
        p[8+4*a+3] *= 1.0e-4
    base=e.evaluate(q)
    fd=directional_derivative(lambda x:e.evaluate(x).residual,q,p,h=2e-7)
    an=base.tangent@p
    assert relative_error(fd,an) < 2.0e-8


def test_tangent_contains_nonzero_membrane_out_of_plane_coupling_with_imperfection():
    e=BranchCConcreteRectangle(1000.0,500.0,layers(),q0_one_halfwave())
    r=e.evaluate(np.zeros(24))
    assert np.linalg.norm(r.tangent[:8,8:]) > 0.0
    assert np.linalg.norm(r.tangent[8:,:8]) > 0.0


def test_trial_state_is_returned_without_changing_element_definition():
    e=BranchCConcreteRectangle(1000.0,500.0,layers(),np.zeros(16))
    s=e.initial_state()
    q=np.zeros(24); q[0]=-1e-3; q[2]=1e-3
    r=e.evaluate(q,committed_state=s)
    assert len(r.trial_state.gauss_layer_states)==e.gauss_point_count
    assert s == e.initial_state()

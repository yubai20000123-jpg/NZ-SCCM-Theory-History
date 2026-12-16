import numpy as np

from n_branch_c.kinematics import KinematicPoint, strain_tensor, strain_variation, engineering_voigt


def make_point(**kw):
    data = dict(ux=0.0, uy=0.0, vx=0.0, vy=0.0, wx=0.0, wy=0.0,
                wxx=0.0, wyy=0.0, wxy=0.0, w0x=0.0, w0y=0.0, z=0.0)
    data.update(kw)
    return KinematicPoint(**data)


def test_stress_free_imperfect_reference_has_zero_strain():
    k = make_point(w0x=0.031, w0y=-0.017)
    np.testing.assert_allclose(strain_tensor(k), 0.0, atol=0.0)


def test_engineering_shear_has_required_factor_two():
    k = make_point(uy=0.2, vx=0.4, wx=0.3, wy=-0.1, w0x=0.05, w0y=0.02)
    e = strain_tensor(k)
    gamma_expected = 0.2 + 0.4 + 2.0 * (0.3 * -0.1 + 0.05 * -0.1 + 0.02 * 0.3)
    assert abs(engineering_voigt(e)[2] - gamma_expected) < 1e-14


def test_eq_6_5_variation_matches_finite_difference():
    k = make_point(ux=0.003, uy=-0.004, vx=0.002, vy=-0.001,
                   wx=0.02, wy=-0.015, wxx=0.003, wyy=-0.002,
                   wxy=0.001, w0x=0.01, w0y=-0.02, z=14.0)
    d = dict(dux=0.2, duy=-0.1, dvx=0.07, dvy=-0.03,
             dwx=0.04, dwy=-0.02, dwxx=0.006, dwyy=-0.005, dwxy=0.002)
    exact = strain_variation(k, **d)
    h = 1e-7
    kp = KinematicPoint(
        ux=k.ux+h*d['dux'], uy=k.uy+h*d['duy'], vx=k.vx+h*d['dvx'], vy=k.vy+h*d['dvy'],
        wx=k.wx+h*d['dwx'], wy=k.wy+h*d['dwy'], wxx=k.wxx+h*d['dwxx'],
        wyy=k.wyy+h*d['dwyy'], wxy=k.wxy+h*d['dwxy'], w0x=k.w0x, w0y=k.w0y, z=k.z,
    )
    km = KinematicPoint(
        ux=k.ux-h*d['dux'], uy=k.uy-h*d['duy'], vx=k.vx-h*d['dvx'], vy=k.vy-h*d['dvy'],
        wx=k.wx-h*d['dwx'], wy=k.wy-h*d['dwy'], wxx=k.wxx-h*d['dwxx'],
        wyy=k.wyy-h*d['dwyy'], wxy=k.wxy-h*d['dwxy'], w0x=k.w0x, w0y=k.w0y, z=k.z,
    )
    fd = (strain_tensor(kp) - strain_tensor(km)) / (2*h)
    np.testing.assert_allclose(exact, fd, rtol=2e-8, atol=2e-10)

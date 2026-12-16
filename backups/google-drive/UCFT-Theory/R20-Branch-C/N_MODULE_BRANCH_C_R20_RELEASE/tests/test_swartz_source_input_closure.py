import numpy as np
import pytest
from n_branch_c import (
    SwartzSourceInputNotClosedError, build_swartz_model, one_bulge_imperfection,
    panel_by_case, swartz_mesh, W
)

def test_production_default_closes_q0_but_still_requires_ft():
    panel=panel_by_case(1)
    with pytest.raises(SwartzSourceInputNotClosedError, match="tensile strength ft") as exc:
        build_swartz_model(panel, concrete_layers=3)
    assert "initial-imperfection" not in str(exc.value)

def test_locked_q0_has_b_over_400_peak_zero_boundary_w_and_nonzero_slopes():
    mesh=swartz_mesh(); q0=one_bulge_imperfection(mesh)
    center=mesh.node_id(mesh.nx//2, mesh.ny//2)
    assert abs(q0[mesh.node_dof(center,W)]-mesh.length_x/400.0)<1e-12
    for edge in ("left","right","bottom","top"):
        for node in mesh.edge_nodes(edge):
            assert abs(q0[mesh.node_dof(node,W)])<1e-12
    # Hermite slope components are intentionally retained on simply-supported edges.
    assert np.linalg.norm(q0)>mesh.length_x/400.0

def test_explicit_q0_override_remains_auditable():
    panel=panel_by_case(1); mesh=swartz_mesh(); q0=one_bulge_imperfection(mesh)
    model,_=build_swartz_model(panel, concrete_layers=3, tensile_strength_mpa=2.0, imperfection_nodal_vector=q0)
    np.testing.assert_allclose(model.q0_global,q0,rtol=0,atol=0)

from ._swartz_test_inputs import explicit_nonproduction_test_inputs
import numpy as np

from n_branch_c import (
    SWARTZ_PANELS, U, V, W,
    build_swartz_model, panel_by_case, swartz_mesh,
    total_equivalent_steel_area_by_direction,
)


def test_swartz_source_mesh_boundary_and_reference_load_identity():
    panel=panel_by_case(1)
    model,bc=build_swartz_model(panel,concrete_layers=5,**explicit_nonproduction_test_inputs(panel))
    mesh=model.mesh
    assert mesh.length_x==1220.0 and mesh.length_y==2440.0
    assert mesh.nx==4 and mesh.ny==8 and mesh.element_count==32
    assert len(model.reinforcement_elements)==76
    assert abs(np.sum(model.reference_load)+1000.0)<1e-12
    # Figure 5.3: U on both side edges, V on bottom, W on all four edges.
    fixed=set(map(int,bc.dofs))
    for edge in ('left','right'):
        for n in mesh.edge_nodes(edge): assert mesh.node_dof(n,U) in fixed
    for n in mesh.edge_nodes('bottom'): assert mesh.node_dof(n,V) in fixed
    for edge in ('left','right','bottom','top'):
        for n in mesh.edge_nodes(edge): assert mesh.node_dof(n,W) in fixed


def test_b_over_400_one_bulge_is_project_locked_and_stress_free_at_zero_q():
    panel=panel_by_case(1)
    model,bc=build_swartz_model(panel,concrete_layers=5,**explicit_nonproduction_test_inputs(panel))
    mesh=model.mesh
    center=mesh.node_id(mesh.nx//2,mesh.ny//2)
    assert abs(model.q0_global[mesh.node_dof(center,W)]-1220.0/400.0)<1e-12
    ev=model.evaluate(np.zeros(model.ndof),load_factor=0.0)
    free=bc.free_dofs(model.ndof)
    assert np.linalg.norm(ev.residual[free])<1e-10


def test_equivalent_line_areas_preserve_source_ratio_in_each_direction():
    for case in (1,3,17,24):
        panel=panel_by_case(case)
        model,_=build_swartz_model(panel,concrete_layers=3,**explicit_nonproduction_test_inputs(panel))
        totals=total_equivalent_steel_area_by_direction(model)
        np.testing.assert_allclose(
            totals['x'], panel.reinforcement_ratio*panel.thickness_mm*model.mesh.length_y,
            rtol=0,atol=1e-12,
        )
        np.testing.assert_allclose(
            totals['y'], panel.reinforcement_ratio*panel.thickness_mm*model.mesh.length_x,
            rtol=0,atol=1e-12,
        )


def test_all_24_source_panels_present_and_failure_loads_are_distinct_from_buckling():
    assert len(SWARTZ_PANELS)==24
    assert [p.case for p in SWARTZ_PANELS]==list(range(1,25))
    assert panel_by_case(14).experimental_failure_kn>panel_by_case(14).experimental_buckling_kn

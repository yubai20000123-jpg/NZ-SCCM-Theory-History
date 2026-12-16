from dataclasses import dataclass

import numpy as np

from n_branch_c.arc_length import (
    ArcLengthMetric,
    ArcLengthOptions,
    audit_first_peak,
    solve_arc_length_path,
    solve_arc_length_step,
)
from n_branch_c.solver import DirichletBoundary


@dataclass(frozen=True)
class ScalarEvaluation:
    residual: np.ndarray
    tangent: np.ndarray
    residual_lambda: np.ndarray
    trial_state: tuple[float, ...]


class FoldEquationModel:
    """Algorithm-only fixture: R(q,lambda)=q-q^3-lambda.

    It is not a Branch-C constitutive or structural substitute.  It verifies only
    that the augmented numerical path crosses a limit point and confirms a lower
    accepted post-peak load.
    """
    ndof = 1

    def initial_state(self):
        return (0.0,)

    def evaluate(self, q, *, load_factor, committed_state=None):
        x = float(q[0])
        return ScalarEvaluation(
            residual=np.array([x - x**3 - load_factor], dtype=float),
            tangent=np.array([[1.0 - 3.0*x*x]], dtype=float),
            residual_lambda=np.array([-1.0], dtype=float),
            trial_state=(x,),
        )


def test_constant_arc_length_crosses_scalar_limit_point_and_confirms_peak():
    model = FoldEquationModel()
    bc = DirichletBoundary.zeros([])
    path = solve_arc_length_path(
        model, bc,
        metric=ArcLengthMetric.uniform(1, q_scale=1.0, lambda_scale=1.0),
        options=ArcLengthOptions(
            initial_step_size=0.045,
            min_step_size=0.002,
            max_step_size=0.06,
            max_steps=45,
            max_iterations=25,
            relative_tolerance=1e-11,
            absolute_tolerance=1e-11,
            constraint_tolerance=1e-11,
            target_iterations=5,
        ),
    )
    assert path.converged, path.reason
    peak = audit_first_peak(path)
    assert peak.confirmed, peak.reason
    exact = 2.0 / (3.0 * np.sqrt(3.0))
    assert abs(peak.local_quadratic_peak_load - exact) < 2.0e-3
    assert peak.post_peak_load < peak.load_factor_at_converged_peak
    assert any(path.steps[i+1].load_factor < path.steps[i].load_factor for i in range(len(path.steps)-1))
    for step in path.steps:
        assert abs(step.evaluation.residual[0]) < 1e-9
        assert abs(step.achieved_arc_length - step.requested_step_size) < 2e-8


def test_rejected_arc_length_step_preserves_starting_state_and_point():
    model = FoldEquationModel()
    bc = DirichletBoundary.zeros([])
    committed = (123.0,)
    # Deliberately impossible convergence tolerance/iteration budget.
    result = solve_arc_length_step(
        model, bc,
        step_index=1,
        q_start=np.array([0.0]),
        load_factor_start=0.0,
        committed_state=committed,
        metric=ArcLengthMetric.uniform(1),
        step_size=0.3,
        options=ArcLengthOptions(
            initial_step_size=0.3,
            min_step_size=0.01,
            max_step_size=0.3,
            max_steps=1,
            max_iterations=1,
            absolute_tolerance=1e-30,
            relative_tolerance=1e-30,
            constraint_tolerance=1e-30,
            line_search=False,
        ),
    )
    assert not result.accepted
    np.testing.assert_allclose(result.q, [0.0])
    assert result.load_factor == 0.0
    assert result.committed_state is committed


def test_peak_audit_refuses_unconfirmed_monotonic_path():
    model = FoldEquationModel()
    bc = DirichletBoundary.zeros([])
    path = solve_arc_length_path(
        model, bc,
        metric=ArcLengthMetric.uniform(1),
        options=ArcLengthOptions(initial_step_size=0.02, max_step_size=0.02, max_steps=5),
    )
    peak = audit_first_peak(path)
    assert not peak.confirmed
    assert peak.reason == "NO_CONFIRMED_LOAD_MAXIMUM"

def test_adaptive_path_rejects_then_cuts_back_without_losing_equilibrium():
    model = FoldEquationModel()
    bc = DirichletBoundary.zeros([])
    path = solve_arc_length_path(
        model, bc,
        metric=ArcLengthMetric.uniform(1),
        options=ArcLengthOptions(
            initial_step_size=0.5,
            min_step_size=0.005,
            max_step_size=0.5,
            max_steps=5,
            max_iterations=2,
            relative_tolerance=1e-10,
            absolute_tolerance=1e-10,
            constraint_tolerance=1e-10,
            step_cutback=0.5,
        ),
    )
    assert path.converged, path.reason
    assert len(path.rejected_attempts) >= 1
    assert len(path.steps) == 5
    for step in path.rejected_attempts:
        assert not step.accepted
    for step in path.steps:
        assert abs(step.evaluation.residual[0]) < 1e-8

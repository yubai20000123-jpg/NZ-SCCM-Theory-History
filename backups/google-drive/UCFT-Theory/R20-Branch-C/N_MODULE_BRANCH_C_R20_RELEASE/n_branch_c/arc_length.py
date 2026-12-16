from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

import numpy as np
from numpy.typing import NDArray

from .solver import DirichletBoundary

FloatArray = NDArray[np.float64]


class ArcLengthEvaluation(Protocol):
    residual: FloatArray
    tangent: FloatArray
    residual_lambda: FloatArray
    trial_state: Any


class ArcLengthModel(Protocol):
    ndof: int

    def evaluate(
        self,
        q: FloatArray,
        *,
        load_factor: float,
        committed_state: Any | None = None,
    ) -> ArcLengthEvaluation: ...

    def initial_state(self) -> Any: ...


@dataclass(frozen=True)
class ArcLengthMetric:
    """Dimensionless spherical arc-length metric.

    The global Nguyen node stores mixed-dimensional DOFs
    ``[u,v,w,w_x,w_y,w_xy]``.  ``q_scales`` converts each free increment to a
    dimensionless quantity.  ``lambda_scale`` does the same for the load factor.
    This is a numerical scaling of Nguyen's augmented nonlinear equations, not a
    change of the physical residual.
    """

    q_scales: FloatArray
    lambda_scale: float = 1.0

    def __post_init__(self) -> None:
        q = np.asarray(self.q_scales, dtype=float)
        object.__setattr__(self, "q_scales", q)
        if q.ndim != 1 or np.any(~np.isfinite(q)) or np.any(q <= 0.0):
            raise ValueError("q_scales must be a finite positive vector")
        if not np.isfinite(self.lambda_scale) or self.lambda_scale <= 0.0:
            raise ValueError("lambda_scale must be finite and positive")

    @classmethod
    def uniform(cls, ndof: int, *, q_scale: float = 1.0, lambda_scale: float = 1.0) -> "ArcLengthMetric":
        if ndof < 1:
            raise ValueError("ndof must be positive")
        return cls(np.full(ndof, q_scale, dtype=float), lambda_scale)

    @classmethod
    def nguyen_nodal(
        cls,
        mesh,
        *,
        displacement_scale: float,
        lambda_scale: float = 1.0,
    ) -> "ArcLengthMetric":
        """Metric consistent with the six global Nguyen nodal DOF dimensions.

        ``u,v,w`` use ``displacement_scale``; slopes use the displacement divided
        by a characteristic in-plane length; and ``w_xy`` uses displacement over
        the squared characteristic length.
        """
        if displacement_scale <= 0.0:
            raise ValueError("displacement_scale must be positive")
        ell = float(np.sqrt(mesh.hx * mesh.hy))
        scales = np.empty(mesh.ndof, dtype=float)
        for node in range(mesh.node_count):
            base = 6 * node
            scales[base:base + 3] = displacement_scale
            scales[base + 3:base + 5] = displacement_scale / ell
            scales[base + 5] = displacement_scale / (ell * ell)
        return cls(scales, lambda_scale)

    def reduced_weights(self, free: FloatArray) -> FloatArray:
        if np.any(free < 0) or np.any(free >= self.q_scales.size):
            raise IndexError("free DOF outside metric")
        return 1.0 / np.square(self.q_scales[free])

    def increment_norm(self, dq: FloatArray, dlambda: float, free: FloatArray) -> float:
        w = self.reduced_weights(free)
        return float(np.sqrt(np.dot(w * dq[free], dq[free]) + (dlambda / self.lambda_scale) ** 2))


@dataclass(frozen=True)
class ArcLengthOptions:
    initial_step_size: float = 0.05
    min_step_size: float = 1.0e-4
    max_step_size: float = 0.2
    max_steps: int = 100
    max_iterations: int = 35
    relative_tolerance: float = 1.0e-8
    absolute_tolerance: float = 1.0e-8
    constraint_tolerance: float = 1.0e-10
    line_search: bool = True
    line_search_reduction: float = 0.5
    line_search_min_alpha: float = 2.0**-12
    step_growth: float = 1.25
    step_cutback: float = 0.5
    target_iterations: int = 6
    initial_load_direction: float = 1.0

    def __post_init__(self) -> None:
        if self.initial_step_size <= 0.0:
            raise ValueError("initial_step_size must be positive")
        if not (0.0 < self.min_step_size <= self.initial_step_size <= self.max_step_size):
            raise ValueError("require min <= initial <= max step size")
        if self.max_steps < 1 or self.max_iterations < 1:
            raise ValueError("max_steps/max_iterations must be positive")
        if not (0.0 < self.line_search_reduction < 1.0):
            raise ValueError("line_search_reduction must lie in (0,1)")
        if not (0.0 < self.step_cutback < 1.0):
            raise ValueError("step_cutback must lie in (0,1)")
        if self.step_growth < 1.0:
            raise ValueError("step_growth must be >= 1")
        if self.initial_load_direction == 0.0:
            raise ValueError("initial_load_direction cannot be zero")


@dataclass(frozen=True)
class ArcLengthIteration:
    iteration: int
    residual_norm: float
    residual_relative: float
    constraint: float
    alpha: float


@dataclass(frozen=True)
class ArcLengthStep:
    accepted: bool
    step_index: int
    q: FloatArray
    load_factor: float
    committed_state: Any
    evaluation: ArcLengthEvaluation
    iterations: tuple[ArcLengthIteration, ...]
    requested_step_size: float
    achieved_arc_length: float
    reason: str


@dataclass(frozen=True)
class ArcLengthPath:
    converged: bool
    steps: tuple[ArcLengthStep, ...]
    rejected_attempts: tuple[ArcLengthStep, ...]
    q: FloatArray
    load_factor: float
    committed_state: Any
    reason: str


@dataclass(frozen=True)
class PeakAudit:
    confirmed: bool
    peak_step_index: int | None
    load_factor_at_converged_peak: float | None
    local_quadratic_peak_load: float | None
    pre_peak_load: float | None
    post_peak_load: float | None
    reason: str


def _reduced_residual_norm(evaluation: ArcLengthEvaluation, free: FloatArray) -> float:
    return float(np.linalg.norm(evaluation.residual[free]))


def _constraint(
    dq_free: FloatArray,
    dlambda: float,
    weights: FloatArray,
    metric: ArcLengthMetric,
    step_size: float,
) -> float:
    return float(np.dot(weights * dq_free, dq_free) + (dlambda / metric.lambda_scale) ** 2 - step_size**2)


def _augmented_merit(
    evaluation: ArcLengthEvaluation,
    free: FloatArray,
    constraint_value: float,
    residual_scale: float,
    step_size: float,
) -> float:
    r = np.linalg.norm(evaluation.residual[free]) / max(residual_scale, 1.0)
    g = abs(constraint_value) / max(step_size**2, 1.0e-30)
    return float(np.sqrt(r * r + g * g))


def _predictor(
    model: ArcLengthModel,
    boundary: DirichletBoundary,
    q0: FloatArray,
    lambda0: float,
    state0: Any,
    metric: ArcLengthMetric,
    step_size: float,
    previous_increment: tuple[FloatArray, float] | None,
    initial_load_direction: float,
) -> tuple[FloatArray, float, ArcLengthEvaluation]:
    free = boundary.free_dofs(model.ndof)
    base = model.evaluate(q0, load_factor=lambda0, committed_state=state0)
    Kff = base.tangent[np.ix_(free, free)]
    rlam = base.residual_lambda[free]
    try:
        dq_dlambda = np.linalg.solve(Kff, -rlam)
    except np.linalg.LinAlgError as exc:
        raise np.linalg.LinAlgError("singular tangent in arc-length predictor") from exc

    weights = metric.reduced_weights(free)
    denom = float(np.dot(weights * dq_dlambda, dq_dlambda) + 1.0 / metric.lambda_scale**2)
    if denom <= 0.0 or not np.isfinite(denom):
        raise FloatingPointError("invalid arc-length predictor normalization")
    dlambda_abs = step_size / np.sqrt(denom)

    if previous_increment is None:
        sign = 1.0 if initial_load_direction > 0.0 else -1.0
    else:
        prev_q, prev_l = previous_increment
        prev_free = prev_q[free]
        plus_dot = float(np.dot(weights * prev_free, dq_dlambda * dlambda_abs) + (prev_l / metric.lambda_scale**2) * dlambda_abs)
        sign = 1.0 if plus_dot >= 0.0 else -1.0

    dlambda = sign * dlambda_abs
    q_pred = q0.copy()
    q_pred[free] += dq_dlambda * dlambda
    q_pred = boundary.enforce(q_pred)
    return q_pred, lambda0 + dlambda, base


def solve_arc_length_step(
    model: ArcLengthModel,
    boundary: DirichletBoundary,
    *,
    step_index: int,
    q_start: FloatArray,
    load_factor_start: float,
    committed_state: Any,
    metric: ArcLengthMetric,
    step_size: float,
    previous_increment: tuple[FloatArray, float] | None = None,
    options: ArcLengthOptions | None = None,
) -> ArcLengthStep:
    """One source-compatible constant spherical arc-length step.

    This is the augmented numerical solution route explicitly allowed after
    Nguyen Eq. (6.36).  The physical residual, source material model and source
    tangent are unchanged.  All corrector and line-search trials are evaluated
    from the same committed material state; only an accepted equilibrium commits.
    """
    opt = options or ArcLengthOptions(initial_step_size=step_size)
    q0 = boundary.enforce(np.asarray(q_start, dtype=float))
    if q0.shape != (model.ndof,):
        raise ValueError("q_start size mismatch")
    if metric.q_scales.shape != (model.ndof,):
        raise ValueError("arc-length metric size mismatch")
    free = boundary.free_dofs(model.ndof)
    weights = metric.reduced_weights(free)

    try:
        q, lam, base_eval = _predictor(
            model, boundary, q0, load_factor_start, committed_state,
            metric, step_size, previous_increment, opt.initial_load_direction,
        )
    except (np.linalg.LinAlgError, FloatingPointError) as exc:
        fallback = model.evaluate(q0, load_factor=load_factor_start, committed_state=committed_state)
        return ArcLengthStep(
            False, step_index, q0, load_factor_start, committed_state, fallback,
            (), step_size, 0.0, f"PREDICTOR_FAILED:{exc}",
        )

    try:
        evaluation = model.evaluate(q, load_factor=lam, committed_state=committed_state)
    except (RuntimeError, ValueError, FloatingPointError) as exc:
        return ArcLengthStep(
            False, step_index, q0, load_factor_start, committed_state, base_eval,
            (), step_size, 0.0, f"PREDICTOR_EVALUATION_FAILED:{exc}",
        )
    dq_total = q - q0
    dlambda_total = lam - load_factor_start
    initial_residual = max(_reduced_residual_norm(evaluation, free), 1.0)
    history: list[ArcLengthIteration] = []

    for iteration in range(opt.max_iterations + 1):
        residual_norm = _reduced_residual_norm(evaluation, free)
        relative_norm = residual_norm / initial_residual
        g = _constraint(dq_total[free], dlambda_total, weights, metric, step_size)
        if (
            (residual_norm <= opt.absolute_tolerance or relative_norm <= opt.relative_tolerance)
            and abs(g) <= opt.constraint_tolerance * max(step_size**2, 1.0)
        ):
            history.append(ArcLengthIteration(iteration, residual_norm, relative_norm, g, 0.0))
            achieved = metric.increment_norm(dq_total, dlambda_total, free)
            return ArcLengthStep(
                True, step_index, q, lam, evaluation.trial_state, evaluation,
                tuple(history), step_size, achieved, "CONVERGED",
            )
        if iteration == opt.max_iterations:
            history.append(ArcLengthIteration(iteration, residual_norm, relative_norm, g, 0.0))
            break

        Kff = evaluation.tangent[np.ix_(free, free)]
        rlam = evaluation.residual_lambda[free]
        bottom_q = 2.0 * weights * dq_total[free]
        bottom_l = 2.0 * dlambda_total / metric.lambda_scale**2
        augmented = np.block([
            [Kff, rlam[:, None]],
            [bottom_q[None, :], np.array([[bottom_l]], dtype=float)],
        ])
        rhs = -np.concatenate((evaluation.residual[free], np.array([g], dtype=float)))
        try:
            correction = np.linalg.solve(augmented, rhs)
        except np.linalg.LinAlgError:
            history.append(ArcLengthIteration(iteration, residual_norm, relative_norm, g, 0.0))
            return ArcLengthStep(
                False, step_index, q0, load_factor_start, committed_state, base_eval,
                tuple(history), step_size, 0.0, "SINGULAR_AUGMENTED_TANGENT",
            )

        dq_corr = correction[:-1]
        dl_corr = float(correction[-1])
        alpha = 1.0
        accepted = False
        current_merit = _augmented_merit(evaluation, free, g, initial_residual, step_size)
        candidate_q = q
        candidate_lam = lam
        candidate_eval = evaluation

        while alpha >= opt.line_search_min_alpha:
            trial_q = q.copy()
            trial_q[free] += alpha * dq_corr
            trial_q = boundary.enforce(trial_q)
            trial_lam = lam + alpha * dl_corr
            try:
                trial_eval = model.evaluate(
                    trial_q, load_factor=trial_lam, committed_state=committed_state
                )
            except (RuntimeError, ValueError, FloatingPointError):
                alpha *= opt.line_search_reduction
                continue
            trial_dq = trial_q - q0
            trial_dl = trial_lam - load_factor_start
            trial_g = _constraint(trial_dq[free], trial_dl, weights, metric, step_size)
            trial_merit = _augmented_merit(
                trial_eval, free, trial_g, initial_residual, step_size
            )
            if (not opt.line_search) or trial_merit < current_merit:
                candidate_q, candidate_lam, candidate_eval = trial_q, trial_lam, trial_eval
                accepted = True
                break
            alpha *= opt.line_search_reduction

        history.append(ArcLengthIteration(iteration, residual_norm, relative_norm, g, alpha if accepted else 0.0))
        if not accepted:
            return ArcLengthStep(
                False, step_index, q0, load_factor_start, committed_state, base_eval,
                tuple(history), step_size, 0.0, "AUGMENTED_LINE_SEARCH_FAILED",
            )
        q, lam, evaluation = candidate_q, candidate_lam, candidate_eval
        dq_total = q - q0
        dlambda_total = lam - load_factor_start

    return ArcLengthStep(
        False, step_index, q0, load_factor_start, committed_state, base_eval,
        tuple(history), step_size, 0.0, "MAX_ITERATIONS",
    )


def solve_arc_length_path(
    model: ArcLengthModel,
    boundary: DirichletBoundary,
    *,
    q_start: FloatArray | None = None,
    load_factor_start: float = 0.0,
    committed_state: Any | None = None,
    metric: ArcLengthMetric,
    options: ArcLengthOptions | None = None,
) -> ArcLengthPath:
    """Adaptive accepted/rejected constant arc-length path.

    Rejected attempts do not change ``q``, ``load_factor`` or committed material
    state.  The path can continue through a load limit point because ``lambda`` is
    an augmented unknown rather than a prescribed monotonically increasing value.
    """
    opt = options or ArcLengthOptions()
    q = np.zeros(model.ndof, dtype=float) if q_start is None else np.asarray(q_start, dtype=float).copy()
    q = boundary.enforce(q)
    state = committed_state if committed_state is not None else model.initial_state()
    try:
        start_eval = model.evaluate(q, load_factor=load_factor_start, committed_state=state)
    except (RuntimeError, ValueError, FloatingPointError) as exc:
        return ArcLengthPath(False, (), (), q, load_factor_start, state, f"START_EVALUATION_FAILED:{exc}")
    free = boundary.free_dofs(model.ndof)
    if _reduced_residual_norm(start_eval, free) > max(opt.absolute_tolerance, 1.0e-7):
        return ArcLengthPath(
            False, (), (), q, load_factor_start, state,
            "START_POINT_NOT_EQUILIBRATED",
        )

    lam = float(load_factor_start)
    step_size = opt.initial_step_size
    accepted: list[ArcLengthStep] = []
    rejected: list[ArcLengthStep] = []
    previous_increment: tuple[FloatArray, float] | None = None
    attempts = 0

    while len(accepted) < opt.max_steps:
        attempts += 1
        if attempts > opt.max_steps * 20:
            return ArcLengthPath(False, tuple(accepted), tuple(rejected), q, lam, state, "EXCESSIVE_REJECTIONS")
        step = solve_arc_length_step(
            model, boundary,
            step_index=len(accepted) + 1,
            q_start=q,
            load_factor_start=lam,
            committed_state=state,
            metric=metric,
            step_size=step_size,
            previous_increment=previous_increment,
            options=opt,
        )
        if not step.accepted:
            rejected.append(step)
            step_size *= opt.step_cutback
            if step_size < opt.min_step_size:
                return ArcLengthPath(
                    False, tuple(accepted), tuple(rejected), q, lam, state,
                    f"STEP_SIZE_BELOW_MINIMUM:{step.reason}",
                )
            continue

        dq = step.q - q
        dl = step.load_factor - lam
        previous_increment = (dq.copy(), dl)
        q = step.q.copy()
        lam = float(step.load_factor)
        state = step.committed_state
        accepted.append(step)

        iterations = len(step.iterations)
        if iterations <= max(2, opt.target_iterations // 2):
            step_size = min(opt.max_step_size, step_size * opt.step_growth)
        elif iterations > 2 * opt.target_iterations:
            step_size = max(opt.min_step_size, step_size * opt.step_cutback)

    return ArcLengthPath(True, tuple(accepted), tuple(rejected), q, lam, state, "MAX_STEPS_REACHED")


def audit_first_peak(path: ArcLengthPath) -> PeakAudit:
    """Confirm the first load maximum from three accepted equilibrium points.

    A peak is accepted only when an increasing load point is followed by a lower
    accepted equilibrium load.  The local quadratic estimate is a reporting aid;
    the converged path point and post-peak confirmation remain the governing audit.
    """
    loads = np.asarray([s.load_factor for s in path.steps], dtype=float)
    if loads.size < 3:
        return PeakAudit(False, None, None, None, None, None, "FEWER_THAN_THREE_ACCEPTED_POINTS")

    for i in range(1, loads.size - 1):
        if loads[i] > loads[i - 1] and loads[i] > loads[i + 1]:
            # Local coordinates -1,0,1 are sufficient for a deterministic quadratic estimate.
            ym, y0, yp = loads[i - 1], loads[i], loads[i + 1]
            curvature = ym - 2.0 * y0 + yp
            if abs(curvature) > 1.0e-15:
                x_vertex = 0.5 * (ym - yp) / curvature
                x_vertex = float(np.clip(x_vertex, -1.0, 1.0))
                a = 0.5 * curvature
                b = 0.5 * (yp - ym)
                y_vertex = float(a * x_vertex * x_vertex + b * x_vertex + y0)
            else:
                y_vertex = float(y0)
            return PeakAudit(
                True,
                path.steps[i].step_index,
                float(y0),
                y_vertex,
                float(ym),
                float(yp),
                "CONFIRMED_BY_ACCEPTED_POST_PEAK_EQUILIBRIUM",
            )
    return PeakAudit(False, None, None, None, None, None, "NO_CONFIRMED_LOAD_MAXIMUM")

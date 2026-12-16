from __future__ import annotations

from dataclasses import dataclass
from collections import Counter
from typing import Any

import numpy as np
from numpy.typing import NDArray

from .arc_length import ArcLengthMetric, ArcLengthOptions, ArcLengthIteration
from .solver import DirichletBoundary
from .global_model import GlobalCommittedState

FloatArray = NDArray[np.float64]


def _concrete_regime_signature(state: GlobalCommittedState) -> tuple[str, ...]:
    out: list[str] = []
    for element in state.concrete_states:
        for gauss in element.gauss_layer_states:
            for item in gauss:
                regime = getattr(item, "regime", None)
                out.append(regime.value if regime is not None else "U")
    return tuple(out)


def _promote_source_concrete_events(
    active: GlobalCommittedState,
    trial: GlobalCommittedState,
) -> tuple[GlobalCommittedState, bool]:
    """Promote Nguyen Appendix-B irreversible concrete state flags in one trial step.

    The physical material law is unchanged.  Only the source state flags produced by
    the current trial are retained inside the attempted Newton/arc-length step, as in
    an active-set implementation of Appendix-B ``istate``.  Reinforcement history is
    not promoted until the whole path step converges.  If the step is rejected, the
    caller discards the returned active state and rolls back to ``active``.
    """
    if _concrete_regime_signature(active) == _concrete_regime_signature(trial):
        return active, False
    return GlobalCommittedState(
        concrete_states=trial.concrete_states,
        reinforcement_states=active.reinforcement_states,
    ), True


@dataclass(frozen=True)
class SourceArcStep:
    accepted: bool
    q: FloatArray
    load_factor: float
    committed_state: GlobalCommittedState
    evaluation: Any
    iterations: tuple[ArcLengthIteration, ...]
    step_size: float
    reason: str
    activated_events: int


def _constraint(dq_free, dlambda, weights, metric, step_size) -> float:
    return float(
        np.dot(weights * dq_free, dq_free)
        + (dlambda / metric.lambda_scale) ** 2
        - step_size**2
    )


def _merit(evaluation, free, g, residual_scale, step_size) -> float:
    r = np.linalg.norm(evaluation.residual[free]) / max(residual_scale, 1.0)
    c = abs(g) / max(step_size**2, 1.0e-30)
    return float(np.hypot(r, c))


def _equilibrated_scaled_solve(
    matrix: FloatArray,
    rhs: FloatArray,
    column_scales: FloatArray,
) -> FloatArray:
    """Solve the same linear equations in dimensionless unknowns.

    Nguyen's global vector mixes translations, slopes, a mixed derivative and the
    load factor.  The spherical metric already defines their physical scales.
    This routine applies those scales to the *linear algebra only* and equilibrates
    equation rows before solving.  The returned correction satisfies the original
    unscaled equations; no residual, tangent or constitutive term is changed.
    """
    A = np.asarray(matrix, dtype=float)
    b = np.asarray(rhs, dtype=float)
    d = np.asarray(column_scales, dtype=float)
    if A.ndim != 2 or A.shape[0] != A.shape[1] or b.shape != (A.shape[0],):
        raise ValueError("scaled solve requires a square system")
    if d.shape != (A.shape[1],) or np.any(~np.isfinite(d)) or np.any(d <= 0.0):
        raise ValueError("invalid positive column scales")
    As = A * d[None, :]
    row_norm = np.linalg.norm(As, axis=1)
    floor = max(float(np.max(row_norm)) * 1.0e-14, 1.0e-30)
    row_scale = 1.0 / np.maximum(row_norm, floor)
    Aeq = row_scale[:, None] * As
    beq = row_scale * b
    try:
        z = np.linalg.solve(Aeq, beq)
    except np.linalg.LinAlgError:
        z, _residuals, rank, _singular = np.linalg.lstsq(Aeq, beq, rcond=1.0e-12)
        if rank < Aeq.shape[1]:
            raise
    correction = d * z
    if not np.all(np.isfinite(correction)):
        raise FloatingPointError("non-finite scaled linear correction")
    return correction


def _anderson_candidate(
    x_history: list[FloatArray],
    correction_history: list[FloatArray],
    *,
    depth: int = 6,
    regularization: float = 1.0e-12,
) -> FloatArray | None:
    """Multisecant globalization of the unchanged augmented source-Newton map."""
    if len(x_history) != len(correction_history) or len(x_history) < 2:
        return None
    m = min(depth, len(x_history) - 1)
    start = len(x_history) - m - 1
    X = x_history[start:]
    F = correction_history[start:]
    dX = np.column_stack([X[i + 1] - X[i] for i in range(m)])
    dF = np.column_stack([F[i + 1] - F[i] for i in range(m)])
    fk = F[-1]
    normal = dF.T @ dF
    scale = max(float(np.trace(normal)) / max(m, 1), 1.0)
    normal = normal + regularization * scale * np.eye(m)
    try:
        gamma = np.linalg.solve(normal, dF.T @ fk)
    except np.linalg.LinAlgError:
        gamma = np.linalg.lstsq(dF, fk, rcond=1.0e-12)[0]
    candidate = X[-1] + fk - (dX + dF) @ gamma
    if not np.all(np.isfinite(candidate)):
        return None
    return candidate


def solve_source_active_arc_step(
    model,
    boundary: DirichletBoundary,
    *,
    q_start: FloatArray,
    load_factor_start: float,
    committed_state: GlobalCommittedState,
    metric: ArcLengthMetric,
    step_size: float,
    previous_increment: tuple[FloatArray, float] | None = None,
    options: ArcLengthOptions | None = None,
) -> SourceArcStep:
    """One Nguyen Branch-C arc step with source ``istate`` activation.

    This routine does not add a constitutive branch.  It numerically retains the
    irreversible U→TC/TT/CC and TC→TT/TCX flags generated by Nguyen's own material
    update while the current global step is being solved.  The complete state is
    committed only if the augmented equilibrium converges.
    """
    opt = options or ArcLengthOptions(initial_step_size=step_size)
    q0 = boundary.enforce(np.asarray(q_start, dtype=float))
    free = boundary.free_dofs(model.ndof)
    weights = metric.reduced_weights(free)
    active = committed_state
    base = model.evaluate(q0, load_factor=load_factor_start, committed_state=active)
    Kff = base.tangent[np.ix_(free, free)]
    rlam = base.residual_lambda[free]
    try:
        dq_dlambda = _equilibrated_scaled_solve(
            Kff, -rlam, metric.q_scales[free]
        )
    except (np.linalg.LinAlgError, FloatingPointError):
        return SourceArcStep(False, q0, load_factor_start, committed_state, base, (), step_size,
                             "SINGULAR_PREDICTOR_TANGENT", 0)
    denom = float(np.dot(weights * dq_dlambda, dq_dlambda) + 1.0 / metric.lambda_scale**2)
    if denom <= 0.0 or not np.isfinite(denom):
        return SourceArcStep(False, q0, load_factor_start, committed_state, base, (), step_size,
                             "INVALID_PREDICTOR_NORMALIZATION", 0)
    dlambda = step_size / np.sqrt(denom)
    if previous_increment is not None:
        prev_q, prev_l = previous_increment
        orientation = float(
            np.dot(weights * prev_q[free], dq_dlambda * dlambda)
            + (prev_l / metric.lambda_scale**2) * dlambda
        )
        if orientation < 0.0:
            dlambda = -dlambda
    elif opt.initial_load_direction < 0.0:
        dlambda = -dlambda

    q = q0.copy()
    q[free] += dq_dlambda * dlambda
    q = boundary.enforce(q)
    lam = float(load_factor_start + dlambda)
    activated = 0
    try:
        evaluation = model.evaluate(q, load_factor=lam, committed_state=active)
    except (RuntimeError, ValueError, FloatingPointError) as exc:
        return SourceArcStep(False, q0, load_factor_start, committed_state, base, (), step_size,
                             f"PREDICTOR_EVALUATION_FAILED:{exc}", 0)
    active_new, event = _promote_source_concrete_events(active, evaluation.trial_state)
    if event:
        activated += 1
        active = active_new
        evaluation = model.evaluate(q, load_factor=lam, committed_state=active)

    dq_total = q - q0
    dl_total = lam - load_factor_start
    initial_residual = max(float(np.linalg.norm(evaluation.residual[free])), 1.0)
    history: list[ArcLengthIteration] = []
    augmented_x_history: list[FloatArray] = []
    augmented_correction_history: list[FloatArray] = []

    for iteration in range(opt.max_iterations + 1):
        rn = float(np.linalg.norm(evaluation.residual[free]))
        rel = rn / initial_residual
        g = _constraint(dq_total[free], dl_total, weights, metric, step_size)
        if ((rn <= opt.absolute_tolerance or rel <= opt.relative_tolerance)
                and abs(g) <= opt.constraint_tolerance * max(step_size**2, 1.0)):
            history.append(ArcLengthIteration(iteration, rn, rel, g, 0.0))
            # Commit all source material outputs only at global-step convergence.
            return SourceArcStep(True, q, lam, evaluation.trial_state, evaluation,
                                 tuple(history), step_size, "CONVERGED", activated)
        if iteration == opt.max_iterations:
            history.append(ArcLengthIteration(iteration, rn, rel, g, 0.0))
            break

        Kff = evaluation.tangent[np.ix_(free, free)]
        rlam = evaluation.residual_lambda[free]
        bottom_q = 2.0 * weights * dq_total[free]
        bottom_l = 2.0 * dl_total / metric.lambda_scale**2
        augmented = np.block([
            [Kff, rlam[:, None]],
            [bottom_q[None, :], np.array([[bottom_l]], dtype=float)],
        ])
        rhs = -np.concatenate((evaluation.residual[free], np.array([g])))
        try:
            correction = _equilibrated_scaled_solve(
                augmented,
                rhs,
                np.concatenate((metric.q_scales[free], np.asarray([metric.lambda_scale]))),
            )
        except (np.linalg.LinAlgError, FloatingPointError):
            return SourceArcStep(False, q0, load_factor_start, committed_state, base,
                                 tuple(history), step_size, "SINGULAR_AUGMENTED_TANGENT", activated)
        dq_corr = correction[:-1]
        dl_corr = float(correction[-1])
        augmented_x_history.append(np.concatenate((q[free].copy(), np.asarray([lam]))))
        augmented_correction_history.append(correction.copy())

        # First evaluate the full source correction.  A newly reached Appendix-B
        # state is an event, not a line-search merit comparison; activate it and
        # continue the same augmented step.
        full_q = q.copy()
        full_q[free] += dq_corr
        full_q = boundary.enforce(full_q)
        full_lam = lam + dl_corr
        try:
            full_eval = model.evaluate(full_q, load_factor=full_lam, committed_state=active)
        except (RuntimeError, ValueError, FloatingPointError):
            full_eval = None
        if full_eval is not None:
            promoted, event = _promote_source_concrete_events(active, full_eval.trial_state)
            if event:
                active = promoted
                activated += 1
                q, lam = full_q, full_lam
                evaluation = model.evaluate(q, load_factor=lam, committed_state=active)
                dq_total = q - q0
                dl_total = lam - load_factor_start
                history.append(ArcLengthIteration(iteration, rn, rel, g, 1.0))
                continue

        current_merit = _merit(evaluation, free, g, initial_residual, step_size)
        alpha = 1.0
        accepted = False
        candidate = None
        while alpha >= opt.line_search_min_alpha:
            trial_q = q.copy()
            trial_q[free] += alpha * dq_corr
            trial_q = boundary.enforce(trial_q)
            trial_lam = lam + alpha * dl_corr
            try:
                trial_eval = model.evaluate(trial_q, load_factor=trial_lam, committed_state=active)
            except (RuntimeError, ValueError, FloatingPointError):
                alpha *= opt.line_search_reduction
                continue
            promoted, event = _promote_source_concrete_events(active, trial_eval.trial_state)
            if event:
                active = promoted
                activated += 1
                q, lam = trial_q, trial_lam
                evaluation = model.evaluate(q, load_factor=lam, committed_state=active)
                accepted = True
                candidate = (q, lam, evaluation)
                break
            trial_dq = trial_q - q0
            trial_dl = trial_lam - load_factor_start
            trial_g = _constraint(trial_dq[free], trial_dl, weights, metric, step_size)
            if (not opt.line_search) or _merit(
                trial_eval, free, trial_g, initial_residual, step_size
            ) < current_merit:
                candidate = (trial_q, trial_lam, trial_eval)
                accepted = True
                break
            alpha *= opt.line_search_reduction

        accelerated = _anderson_candidate(
            augmented_x_history, augmented_correction_history
        )
        if accelerated is not None:
            current_x = np.concatenate((q[free], np.asarray([lam])))
            direction = accelerated - current_x
            alpha_acc = 1.0
            best_merit = (
                _merit(
                    candidate[2],
                    free,
                    _constraint(
                        (candidate[0] - q0)[free],
                        candidate[1] - load_factor_start,
                        weights, metric, step_size,
                    ),
                    initial_residual, step_size,
                )
                if accepted and candidate is not None
                else current_merit
            )
            while alpha_acc >= opt.line_search_min_alpha:
                trial_x = current_x + alpha_acc * direction
                trial_q = q.copy()
                trial_q[free] = trial_x[:-1]
                trial_q = boundary.enforce(trial_q)
                trial_lam = float(trial_x[-1])
                try:
                    trial_eval = model.evaluate(
                        trial_q, load_factor=trial_lam, committed_state=active
                    )
                except (RuntimeError, ValueError, FloatingPointError):
                    alpha_acc *= opt.line_search_reduction
                    continue
                promoted, event = _promote_source_concrete_events(active, trial_eval.trial_state)
                if event:
                    active = promoted
                    activated += 1
                    q, lam = trial_q, trial_lam
                    evaluation = model.evaluate(q, load_factor=lam, committed_state=active)
                    candidate = (q, lam, evaluation)
                    accepted = True
                    alpha = alpha_acc
                    break
                trial_dq = trial_q - q0
                trial_dl = trial_lam - load_factor_start
                trial_g = _constraint(trial_dq[free], trial_dl, weights, metric, step_size)
                trial_merit = _merit(
                    trial_eval, free, trial_g, initial_residual, step_size
                )
                if trial_merit < best_merit:
                    candidate = (trial_q, trial_lam, trial_eval)
                    accepted = True
                    alpha = alpha_acc
                    best_merit = trial_merit
                    break
                alpha_acc *= opt.line_search_reduction

        history.append(ArcLengthIteration(iteration, rn, rel, g, alpha if accepted else 0.0))
        if not accepted or candidate is None:
            return SourceArcStep(False, q0, load_factor_start, committed_state, base,
                                 tuple(history), step_size, "AUGMENTED_LINE_SEARCH_FAILED", activated)
        q, lam, evaluation = candidate
        dq_total = q - q0
        dl_total = lam - load_factor_start

    return SourceArcStep(False, q0, load_factor_start, committed_state, base,
                         tuple(history), step_size, "MAX_ITERATIONS", activated)


def source_state_counts(evaluation) -> dict[str, int]:
    return dict(Counter(
        label
        for element in evaluation.concrete_source_states
        for gauss in element
        for label in gauss
    ))

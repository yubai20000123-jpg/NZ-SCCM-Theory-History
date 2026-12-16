from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from .global_model import BranchCGlobalModel, GlobalCommittedState, GlobalEvaluation

FloatArray = NDArray[np.float64]
NewtonMode = Literal["newton", "modified_newton"]


@dataclass(frozen=True)
class DirichletBoundary:
    dofs: FloatArray
    values: FloatArray

    def __post_init__(self) -> None:
        d = np.asarray(self.dofs, dtype=int)
        v = np.asarray(self.values, dtype=float)
        object.__setattr__(self, "dofs", d)
        object.__setattr__(self, "values", v)
        if d.ndim != 1 or v.shape != d.shape:
            raise ValueError("Dirichlet dofs/values must be matching vectors")
        if len(np.unique(d)) != len(d):
            raise ValueError("Dirichlet DOFs must be unique")

    @classmethod
    def zeros(cls, dofs) -> "DirichletBoundary":
        d = np.asarray(tuple(dofs), dtype=int)
        return cls(d, np.zeros(len(d), dtype=float))

    def free_dofs(self, ndof: int) -> FloatArray:
        if np.any(self.dofs < 0) or np.any(self.dofs >= ndof):
            raise IndexError("Dirichlet DOF outside model")
        mask = np.ones(ndof, dtype=bool)
        mask[self.dofs] = False
        return np.flatnonzero(mask)

    def enforce(self, q: FloatArray) -> FloatArray:
        out = np.asarray(q, dtype=float).copy()
        out[self.dofs] = self.values
        return out


@dataclass(frozen=True)
class NewtonOptions:
    mode: NewtonMode = "newton"
    max_iterations: int = 40
    relative_tolerance: float = 1.0e-9
    absolute_tolerance: float = 1.0e-8
    line_search: bool = True
    line_search_reduction: float = 0.5
    line_search_min_alpha: float = 2.0**-12
    armijo: float = 1.0e-4
    source_newton_anderson: bool = True
    anderson_depth: int = 6
    anderson_regularization: float = 1.0e-12

    def __post_init__(self) -> None:
        if self.mode not in ("newton", "modified_newton"):
            raise ValueError("invalid Newton mode")
        if self.max_iterations < 1:
            raise ValueError("max_iterations must be positive")
        if not (0.0 < self.line_search_reduction < 1.0):
            raise ValueError("line-search reduction must lie in (0,1)")
        if self.anderson_depth < 1:
            raise ValueError("anderson_depth must be positive")
        if self.anderson_regularization < 0.0:
            raise ValueError("anderson_regularization cannot be negative")


@dataclass(frozen=True)
class NewtonIteration:
    iteration: int
    residual_norm: float
    relative_norm: float
    alpha: float


@dataclass(frozen=True)
class NewtonResult:
    converged: bool
    q: FloatArray
    load_factor: float
    committed_state: GlobalCommittedState
    evaluation: GlobalEvaluation
    iterations: tuple[NewtonIteration, ...]
    reason: str


def _reduced_norm(residual: FloatArray, free: FloatArray) -> float:
    return float(np.linalg.norm(residual[free]))




def _source_newton_anderson_candidate(
    x_history: list[FloatArray],
    correction_history: list[FloatArray],
    *,
    depth: int,
    regularization: float,
) -> FloatArray | None:
    """Accelerate the source-Newton fixed-point map without changing its Jacobian.

    Each stored correction is exactly ``-K_source^{-1} R``.  The multisecant
    combination only globalizes that source-Newton map; it does not differentiate
    the constitutive response, replace Nguyen's source tangent, or alter the
    residual.
    """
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
    if regularization > 0.0:
        scale = max(float(np.trace(normal)) / max(m, 1), 1.0)
        normal = normal + regularization * scale * np.eye(m)
    rhs = dF.T @ fk
    try:
        gamma = np.linalg.solve(normal, rhs)
    except np.linalg.LinAlgError:
        gamma = np.linalg.lstsq(dF, fk, rcond=1.0e-12)[0]
    candidate = X[-1] + fk - (dX + dF) @ gamma
    if not np.all(np.isfinite(candidate)):
        return None
    return candidate

def solve_fixed_load(
    model: BranchCGlobalModel,
    boundary: DirichletBoundary,
    *,
    load_factor: float,
    q_initial: FloatArray | None = None,
    committed_state: GlobalCommittedState | None = None,
    options: NewtonOptions | None = None,
) -> NewtonResult:
    """Source-tangent Newton/modified-Newton at a prescribed load factor.

    All residual and line-search trials start from the same committed material
    state.  Only the converged evaluation is returned for later commit, preserving
    the Nguyen state variables during rejected trials.
    """
    opt = options or NewtonOptions()
    q = np.zeros(model.ndof, dtype=float) if q_initial is None else np.asarray(q_initial, dtype=float).copy()
    if q.shape != (model.ndof,):
        raise ValueError("q_initial size mismatch")
    q = boundary.enforce(q)
    base_state = committed_state or model.initial_state()
    free = boundary.free_dofs(model.ndof)
    if free.size == 0:
        raise ValueError("all global DOFs are constrained")

    history: list[NewtonIteration] = []
    frozen_tangent: FloatArray | None = None
    initial_norm: float | None = None
    evaluation = model.evaluate(q, load_factor=load_factor, committed_state=base_state)
    source_newton_x_history: list[FloatArray] = []
    source_newton_correction_history: list[FloatArray] = []

    for iteration in range(opt.max_iterations + 1):
        norm = _reduced_norm(evaluation.residual, free)
        if initial_norm is None:
            initial_norm = max(norm, 1.0)
        rel = norm / initial_norm
        if norm <= opt.absolute_tolerance or rel <= opt.relative_tolerance:
            history.append(NewtonIteration(iteration, norm, rel, 0.0))
            return NewtonResult(
                True, q, load_factor, evaluation.trial_state, evaluation,
                tuple(history), "CONVERGED",
            )
        if iteration == opt.max_iterations:
            history.append(NewtonIteration(iteration, norm, rel, 0.0))
            break

        if opt.mode == "modified_newton":
            if frozen_tangent is None:
                frozen_tangent = evaluation.tangent[np.ix_(free, free)].copy()
            Kff = frozen_tangent
        else:
            Kff = evaluation.tangent[np.ix_(free, free)]
        rf = evaluation.residual[free]
        try:
            delta = np.linalg.solve(Kff, -rf)
        except np.linalg.LinAlgError:
            history.append(NewtonIteration(iteration, norm, rel, 0.0))
            return NewtonResult(
                False, q, load_factor, base_state, evaluation,
                tuple(history), "SINGULAR_REDUCED_TANGENT",
            )

        source_newton_x_history.append(q[free].copy())
        source_newton_correction_history.append(delta.copy())

        alpha = 1.0
        accepted = False
        candidate_eval = evaluation
        candidate_q = q
        if opt.line_search:
            while alpha >= opt.line_search_min_alpha:
                trial_q = q.copy()
                trial_q[free] += alpha * delta
                trial_q = boundary.enforce(trial_q)
                trial_eval = model.evaluate(
                    trial_q, load_factor=load_factor, committed_state=base_state
                )
                trial_norm = _reduced_norm(trial_eval.residual, free)
                if trial_norm <= (1.0 - opt.armijo * alpha) * norm or trial_norm < norm:
                    candidate_q, candidate_eval, accepted = trial_q, trial_eval, True
                    break
                alpha *= opt.line_search_reduction
        else:
            candidate_q = q.copy()
            candidate_q[free] += delta
            candidate_q = boundary.enforce(candidate_q)
            candidate_eval = model.evaluate(
                candidate_q, load_factor=load_factor, committed_state=base_state
            )
            accepted = True

        if opt.source_newton_anderson:
            accelerated_free = _source_newton_anderson_candidate(
                source_newton_x_history, source_newton_correction_history,
                depth=opt.anderson_depth,
                regularization=opt.anderson_regularization,
            )
            if accelerated_free is not None:
                direction = accelerated_free - q[free]
                alpha_acc = 1.0
                best_norm = (
                    _reduced_norm(candidate_eval.residual, free) if accepted else norm
                )
                while alpha_acc >= opt.line_search_min_alpha:
                    trial_q = q.copy()
                    trial_q[free] += alpha_acc * direction
                    trial_q = boundary.enforce(trial_q)
                    try:
                        trial_eval = model.evaluate(
                            trial_q, load_factor=load_factor, committed_state=base_state
                        )
                    except (RuntimeError, ValueError, FloatingPointError):
                        alpha_acc *= opt.line_search_reduction
                        continue
                    trial_norm = _reduced_norm(trial_eval.residual, free)
                    if trial_norm < best_norm:
                        candidate_q, candidate_eval, accepted = trial_q, trial_eval, True
                        alpha = alpha_acc
                        best_norm = trial_norm
                        break
                    alpha_acc *= opt.line_search_reduction

        history.append(NewtonIteration(iteration, norm, rel, alpha if accepted else 0.0))
        if not accepted:
            return NewtonResult(
                False, q, load_factor, base_state, evaluation,
                tuple(history), "LINE_SEARCH_AND_SOURCE_NEWTON_ANDERSON_FAILED",
            )
        q, evaluation = candidate_q, candidate_eval

    return NewtonResult(
        False, q, load_factor, base_state, evaluation,
        tuple(history), "MAX_ITERATIONS",
    )

@dataclass(frozen=True)
class LoadPathResult:
    converged: bool
    steps: tuple[NewtonResult, ...]
    q: FloatArray
    load_factor: float
    committed_state: GlobalCommittedState
    reason: str


def solve_load_steps(
    model: BranchCGlobalModel,
    boundary: DirichletBoundary,
    load_factors,
    *,
    q_initial: FloatArray | None = None,
    committed_state: GlobalCommittedState | None = None,
    options: NewtonOptions | None = None,
) -> LoadPathResult:
    """Sequential source-Newton path with commit only after each accepted step."""
    factors = tuple(float(x) for x in load_factors)
    if not factors:
        raise ValueError("at least one load factor is required")
    q = np.zeros(model.ndof, dtype=float) if q_initial is None else np.asarray(q_initial, dtype=float).copy()
    q = boundary.enforce(q)
    state = committed_state or model.initial_state()
    accepted: list[NewtonResult] = []
    previous = -np.inf
    for factor in factors:
        if factor <= previous:
            raise ValueError("load factors must be strictly increasing in R10 force-control path")
        result = solve_fixed_load(
            model, boundary, load_factor=factor, q_initial=q,
            committed_state=state, options=options,
        )
        if not result.converged:
            return LoadPathResult(
                False, tuple(accepted + [result]), q, previous if np.isfinite(previous) else 0.0,
                state, f"STEP_FAILED_AT_{factor:g}:{result.reason}",
            )
        accepted.append(result)
        q = result.q.copy()
        state = result.committed_state
        previous = factor
    return LoadPathResult(True, tuple(accepted), q, factors[-1], state, "CONVERGED")

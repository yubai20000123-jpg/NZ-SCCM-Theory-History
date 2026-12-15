# M8 verification report

## Scope

M8 completes the production analytic Jacobian and the formal unified path entry
point. It covers direct imperfect continuation, perfect flat-branch/bifurcation
handling, adaptive load control, pseudo-arclength correction, and retention of
valid post-peak equilibria. It does not perform the M9 formal peak refinement,
`Nu` declaration, per-subplate `rho`, JSON/CSV result export, or Excel audit.

## Analytic Jacobian

The complete residual derivative is assembled as

\[
\mathbf K_T=\frac{\partial\mathbf R}{\partial\mathbf q},
\qquad
\mathbf R_{,\lambda}=\frac{\partial\mathbf R}{\partial\lambda}.
\]

For each global virtual-work row, the implementation retains both material and
geometric terms:

\[
K_{ij}=\int_\Omega
\left(
\mathbf B_i^T\mathbf D_t\mathbf B_j
+\boldsymbol\sigma^T
\frac{\partial^2\boldsymbol\varepsilon}
{\partial q_i\partial q_j}
\right)d\Omega.
\]

The UHPC core uses the complete two-dimensional consistent tangent through the
thickness. Each shell subplate uses its ideal-plastic longitudinal tangent and
exact second kinematic derivatives. Each Yun local row is differentiated by the
chain rule through its actual area-averaged compression stress. All 25 named
blocks are created; none is removed in advance.

The kinematic second-derivative tensor is allocated only when an analytic tangent
is requested. Residual-only evaluation therefore avoids the full quadratic-memory
cost without altering the mathematical formulation.

## Hybrid analytic/finite-difference audit

A smooth eight-DOF state gives:

```text
Jacobian blocks                         25
maximum absolute K error                3.4466031566e-01
maximum relative K error                2.5753176226e-07
maximum absolute R_lambda error         5.2865952253e-01
maximum relative R_lambda error         6.8914459314e-09
hybrid result                           PASS
```

The absolute differences are reported rather than hidden; the tangent contains
entries on much larger physical scales, so the scale-aware relative errors are
the decisive verification quantities.

## Formal path entry point

M8 exposes one public path entry:

```python
solve_path(case)
```

The function builds and validates the same M0-M6 physical system, verifies
`R(0,0;q0)=0`, selects the perfect or imperfect mathematical workflow from the
actual imperfection data, and uses the same unified residual throughout.

### Imperfect system

The imperfect audit starts at the stress-free zero-load reference and continues
without a nominal buckling activation:

```text
mode                                    imperfect_direct
status                                  postpeak_complete
path points                             9
rejected steps                          0
pseudo-arclength used                   True
provisional peak bracket                [6, 7]
valid post-peak points                  2
maximum scaled residual                 9.1580037275e-09
```

Selected force-path values are:

```text
lambda              N / N               method
0                    0                   zero
0.0003000000         530006.9186         load_control
0.0007350000         1298954.4048        load_control
0.0013657500         2410177.2825        load_control
0.0021657500         3372442.9368        load_control
0.0029657500         3927633.4233        load_control
0.0037657500         4110302.3928        load_control
0.0045657500         3899922.1296        load_control
0.0047964944         3799402.7263        arc_length
```

The bracket records a discrete path maximum followed by a lower valid point. It
is deliberately not promoted to a refined `Nu`; M9 owns peak refinement and the
formal ultimate-capacity declaration.

### Perfect system

The perfect audit follows the invariant flat branch, identifies the tangent
bifurcation with the analytic Jacobian, launches both eigenvector-selected
branches, and then advances both using the same pseudo-arclength corrector:

```text
mode                                    perfect_bifurcation
status                                  postbifurcation_paths_complete
flat-branch points                      5
positive branch points                  4
negative branch points                  4
positive arc-length points              2
negative arc-length points              2
maximum positive scaled residual        2.5317341852e-09
maximum negative scaled residual        2.9469054370e-10
```

The common refined branch point is near

```text
lambda_cr                               0.0004831477355957031
N_cr                                    854846.5250592537 N
```

The positive and negative launch points have different signed perturbations and
are corrected on the same unified equilibrium equations. No local activity row,
state transition, or case-specific postbuckling equation is introduced.

## Continuation controls

M8 includes:

- analytic production tangent and explicit load column;
- optional finite-difference tangent for development comparison;
- `hybrid_check` mode with configurable sampling interval;
- tangent predictor and damped/line-searched fixed-load Newton corrector;
- adaptive load increment growth and reduction;
- scaled secant pseudo-arclength predictor/corrector;
- trial/commit/rollback protection on rejected Newton and continuation attempts;
- provisional peak bracketing that is invalidated if a later higher equilibrium
  force is found;
- termination only after the requested number of valid post-peak equilibria or an
  explicit path limit/failure condition.

## Test and static-audit result

```text
pytest                                  164 passed
M8 deterministic audit                  PASS
compileall                              PASS
clean-room runtime audit                PASS
git diff --check                        PASS
```

## Boundary status

```text
COMPLETE_ANALYTIC_JACOBIAN              PASS
ALL_25_BLOCKS                           PASS
ANALYTIC_LOAD_DERIVATIVE                PASS
HYBRID_CHECK                            PASS
IMPERFECT_ZERO_LOAD_CONTINUATION         PASS
PERFECT_FLAT_BRANCH                     PASS
PERFECT_BIFURCATION                     PASS
POSITIVE/NEGATIVE_BRANCH_CONTINUATION   PASS
ADAPTIVE_LOAD_CONTROL                   PASS
PSEUDO_ARCLENGTH                        PASS
VALID_POSTPEAK_POINTS                   PASS
FORMAL_SOLVE_PATH                       PASS
FORMAL_PEAK_REFINEMENT                  DEFERRED_TO_M9
NU                                      ABSENT_BY_DESIGN
RHO                                     ABSENT_BY_DESIGN
EXCEL_AUDIT                             DEFERRED_TO_M9
```

Machine-readable values are stored in `docs/M8_PATH_AUDIT.json`.

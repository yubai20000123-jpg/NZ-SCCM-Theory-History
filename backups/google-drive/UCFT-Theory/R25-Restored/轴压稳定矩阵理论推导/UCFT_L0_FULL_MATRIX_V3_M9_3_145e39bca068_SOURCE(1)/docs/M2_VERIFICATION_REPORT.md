# M2 verification report

## Decision

```text
M2_RITZ_AND_SHAPE_FUNCTIONS = PASS
M2_INPLANE_PRODUCTION_FAMILY = PASS
M2_GLOBAL_SIMPLY_SUPPORTED_MODES = PASS
M2_LOCAL_CLAMPED_MODE_FAMILIES = PASS
M2_ANALYTIC_DERIVATIVES = PASS
M2_RMS_AND_INTEGRAL_AUDIT = PASS
M2_RUNTIME_DEPENDENCY_ON_V2 = NONE
M2_PLACEHOLDER_PHYSICS = NONE
NEXT_MODULE = M3_MATERIAL_PLUGINS
```

## Implemented contracts

1. In-plane total-degree sets are strictly nested from Level-1 through Level-5.
2. Axial correction functions vanish at both loaded ends.
3. The transverse constant mode is absent; all transverse functions have zero area mean.
4. All in-plane functions have unit area RMS.
5. No parity restriction is imposed.
6. Global mode pairs are positive, unique, and mapped to four-edge simply supported sine functions.
7. Each real upper/lower subplate carries all of its input half-wave candidates as independent candidate functions; no candidate is selected in M2.
8. Every local candidate has compact support and satisfies zero value and zero normal slope on all four local boundaries.
9. First and second derivatives are analytic and independently checked by finite differences.
10. Gauss-Legendre quadrature is verified through degree `2p-1` in one dimension and by rectangular tensor-product integrals.

## Scaling decision

Area-RMS normalization is mandatory and implemented for the production in-plane Ritz families. Global and local functions retain their physical source scaling:

- global raw sine: peak value `1`, area RMS `1/2`;
- local raw Yun mode: peak value `4`, area RMS `3/2`.

This prevents M2 normalization from silently changing the meaning of the global imperfection coefficients or the Yun local amplitudes. Explicit RMS-normalized audit evaluators are available without changing production scaling.

## Excluded work

M2 does not implement or expose materials, initial-reference kinematics, local equilibrium, unified residuals, Jacobians, continuation, bifurcation switching, peaks, `Nu`, `rho`, or Excel path output.

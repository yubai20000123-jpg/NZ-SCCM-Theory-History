# M9.3 refined-peak slope observability

## Scope

M9.3 is an audit-observability change only. It does **not** modify the unified
residual, the analytic Jacobian, the continuation algorithm, the refined-peak
search, the definition of `Nu`, or any Layer-0 state variable.

The change closes the evidence gap identified by the M9.2 adjudication: the
formal M9 artifacts contained `left_slope_N` and `right_slope_N`, but did not
retain the exact cached equilibrium endpoints used to calculate those slopes.
Without those endpoints, cross-platform error propagation could not be
independently reconstructed.

## New immutable result objects

`PeakSlopeEndpoint` records, for each lower/peak/upper equilibrium:

- role;
- load parameter;
- axial force;
- infinity norm of the physical residual;
- fixed-load corrector iteration count;
- equilibrium validity.

`PeakSlopeEvidence` records:

- lower, peak and upper endpoints;
- left and right `delta_lambda`;
- left and right `delta_force`;
- the reconstructed left and right slopes.

The slope identities are

```text
left_slope  = (N_peak - N_lower) / (lambda_peak - lambda_lower)
right_slope = (N_upper - N_peak) / (lambda_upper - lambda_peak)
```

The endpoint order is required to be strict. Any zero or negative denominator
raises `PeakRefinementError` rather than silently substituting an audit value.

## New outputs

`export_m9_results` now writes:

- `summary.json -> peak_slope_evidence`;
- `summary.json -> branch_peaks[*].slope_evidence`;
- `peak_slope_evidence.csv` with one left and one right record per refined
  branch peak.

The M9 machine audit also embeds the complete endpoint evidence and verifies
that both exported slopes reconstruct from their retained numerators and
denominators.

## Safe verifier

`tools/verify_m9_3_observability.py` is read-safe with respect to the project
root:

- no output argument: generates in an external temporary directory;
- explicit `--output-dir`: rejected when the directory is inside the project
  root;
- no tracked `docs` or `results` file is overwritten.

## Boundary

The endpoint evidence is post-processing output only. It does not feed back
into Layer-0, does not change the peak, and does not authorize M10. Existing M9
warnings on coarse-step branch sensitivity and the non-asymptotic
imperfection-to-zero sequence remain open.

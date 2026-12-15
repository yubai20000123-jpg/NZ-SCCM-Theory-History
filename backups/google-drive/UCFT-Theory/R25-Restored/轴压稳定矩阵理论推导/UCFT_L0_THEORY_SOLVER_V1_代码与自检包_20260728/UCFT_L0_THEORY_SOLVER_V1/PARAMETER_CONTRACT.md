# Parameter submission contract

The solver core contains no Case-1/Case-2 branch and no embedded capacity target.
Each Codex submission must provide one JSON document matching
`configs/schemas/case.schema.json`.

## Physical inputs

- panel axial length, width and core thickness;
- independent upper/lower shell partitions and thicknesses;
- material model IDs and all material parameters;
- global and local initial imperfections;
- Ritz level, global mode set and local half-wave selection.

## Numerical inputs

The official integration block separates the low-frequency core field from the
high-frequency local shell fields:

```json
{
  "integration": {
    "inplane_order": 4,
    "core_order_x": 6,
    "core_order_y": 6,
    "through_thickness_order": 5,
    "shell_order_x_per_half_wave": 4,
    "shell_order_y": 6,
    "shell_segments_per_half_wave": 1
  }
}
```

`inplane_order` is retained only as a compatibility fallback. Production runs
must explicitly provide all region-specific fields.

## Mandatory trace output

Every submitted run must enable tracing and retain the complete output directory:

- `newton_iterations.jsonl`: every Newton evaluation, q, residual, forces,
  subplate summaries and matrix file reference;
- `line_search_trials.jsonl`: every line-search candidate;
- `step_attempts.jsonl`: accepted and rejected load/arc-length attempts;
- `accepted_path_points.jsonl`: every converged path point;
- `matrices/*.npz`: full Jacobian, load derivative and row scales;
- `case_input_snapshot.json`, `system_manifest.json`, `run_manifest.json`.

These records are the basis for the next theory audit. No result should be
accepted from a peak-only summary.

## Amplitude conventions

- global sine-mode amplitude is the peak mode amplitude;
- the Yun local mode retains `max(phi)=4`;
- therefore a submitted local coefficient `A0` corresponds to maximum local
  geometric imperfection `w0,max = 4 A0`.

Codex must not silently convert between the coefficient and maximum-deflection
conventions.

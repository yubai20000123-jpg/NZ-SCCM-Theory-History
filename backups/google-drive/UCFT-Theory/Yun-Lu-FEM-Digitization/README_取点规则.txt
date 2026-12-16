Source Yun Lu 2024, Fig 4-8 (a/b=3 PDF p54), 4-9 (a/b=2 p55), 4-10 (a/b=1 p56).
Important: scanned images only, not Abaqus ODB raw curves. Red dashed segments identified by source-image red pixel blobs.
source_anchor_points.csv records individually verifiable original-red-stroke blob centers, original pixel coords, axes converted using original labeled peak and axis endpoints.
Original marked red yield and peak circles are independently included; plot origin is geometric. Interpolation points are NEVER counted as observations.
Curve connections use shape-preserving cubic PCHIP solely between original-ink observations; no forced monotonicity, no hand-assigned terminal stress.
Original paper plots include labels over dashes and arrows; larger gaps are interpolation, and cannot be treated as precision source data. See data_quality.csv.
Model A0 independently obtained using original a/b=2 Direct-e branch quartic constraints, b=150mm, E=206000MPa, nu=0.3, fy=235MPa, A0=t/60. Legacy plot code uses Brent to evaluate quartic roots.
The displayed A0 curve is a single aspect-ratio-2 reference, not an independently recalculated prediction for a/b=1 or 3.
Actual paper widths b=300,150,100 mm for a/b=1,2,3. Main plots use w/t to compare geometrically distinct plate dimensions. w_mm included in source CSV.

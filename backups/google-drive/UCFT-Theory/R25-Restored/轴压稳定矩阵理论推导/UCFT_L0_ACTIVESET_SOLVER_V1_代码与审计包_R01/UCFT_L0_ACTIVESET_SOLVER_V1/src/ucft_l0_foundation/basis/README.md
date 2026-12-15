# M2 production basis module

Implemented basis families:

- in-plane axial correction: Jacobi(2,2) in the axial normalized coordinate, multiplied by the axial end bubble, and Legendre in the transverse coordinate;
- in-plane transverse displacement: Legendre tensor family with the constant mode removed;
- global out-of-plane displacement: four-edge simply supported sine modes;
- local steel-shell displacement: compact-support four-edge clamped Yun cosine modes for every subplate and every supplied half-wave candidate.

The in-plane families are area-RMS normalized. Global and local modes retain their locked physical amplitude conventions: a raw global sine coefficient is its peak modal amplitude, while the raw Yun local mode has `max(phi)=4` and therefore preserves the established local-amplitude definition. RMS-normalized audit evaluators are available but are not used to redefine those physical amplitudes.

All value, first-derivative, and second-derivative fields are analytic.

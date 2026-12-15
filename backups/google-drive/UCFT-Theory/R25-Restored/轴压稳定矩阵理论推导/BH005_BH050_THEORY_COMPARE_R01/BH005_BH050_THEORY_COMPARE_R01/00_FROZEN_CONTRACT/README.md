# Frozen comparison contract

This folder fixes the coordinate and quantity mapping used for later Theory–FE comparison.

- **T** = transverse / plate-width direction.
- **L** = longitudinal / axial-compression direction.
- **z** = thickness coordinate.
- Theory `x/y` are therefore renamed to physical `T/L` before comparison with Abaqus.
- R06 is a **path-free terminal-capacity operator**. It does not define post-yield local-amplitude history `U(P)`.
- Any path/history quantity unavailable in the theory is marked `NA_THEORY_ARCHITECTURE`, never zero.

Formal spatial and thickness quadrature remain zero. Plotting/evaluation points, if later generated from an explicit closed-form field, are visualization samples only and are not part of the formal operator.

# Provenance decision

The original package declared `Pu ~= 342.10774 kN`, but its shipped evaluator + coefficients + fixed mask did not reproduce the frozen raw `intP/intR` at the stated state. Therefore R1 does **not** silently preserve that value as the executable target.

R1 regenerates the branch from the actual shipped source combination. The old files are retained in `legacy_snapshot/` for audit history only.

This is an artifact/provenance correction. It does not alter NC physics, reinforcement physics, Nguyen second-order kinematics, the fixed Case21 mask, or the zero-spatial-quadrature rule.

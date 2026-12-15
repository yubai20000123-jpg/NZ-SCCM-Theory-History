# Release notes — V1.0.0

This release establishes a separate verification repository rather than modifying the V3 solver.

## Guarantees

- Formal V3 is treated as read-only.
- Exact committed bytes are materialized with `git archive`, not checkout.
- Ignored M9 audit artifacts are declared, copied, and SHA-256 protected.
- All child commands use absolute interpreter, script, and working-directory paths.
- Formal HEAD, status, and protected artifacts are guarded before and after every subprocess.
- Replay must be byte-identical to pass.
- Sandboxes and logs are retained outside the formal project.
- M10 remains unauthorized.

## Verification evidence

- Validator unit tests: 8 passed.
- Solver tests: 168 passed.
- M2–M9 audits: passed.
- Clean-room audit: passed.
- Compileall: passed.
- Formal repository unchanged: yes.
- Determinism: `BYTE_IDENTICAL`.

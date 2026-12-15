# UCFT Layer-0 Validation V1 hard lock

1. `UCFT_L0_FULL_MATRIX_V3` is a protected read-only target. The validator never repairs, restores, resets, cleans, stages, commits, or updates it.
2. Validation inputs are materialized with `git archive <HEAD>` rather than a normal checkout. This preserves committed bytes and bypasses global `core.autocrlf` and Windows filemode behavior.
3. Required ignored M9 artifacts are copied as declared immutable auxiliary inputs and protected by SHA-256 before and after every child process.
4. Sandbox, command logs, reports, and archive files must resolve outside the formal V3 root.
5. Python interpreter path, audit script path, and working directory are absolute. The script path and working directory must resolve inside the sandbox.
6. `PYTHONPATH` is replaced with `sandbox/src`; an import guard must prove that `ucft_l0_v3` is loaded from that sandbox.
7. Every child process is bracketed by formal HEAD, Git status, and protected-file SHA-256 checks.
8. Replay is successful only when theory-lock hashes pass, all 168 tests pass, M2–M9 audits pass, clean-room passes, compileall passes, and every tracked and auxiliary replay artifact is byte-identical to the formal baseline.
9. Any difference is retained in the sandbox and external report. No automatic restore or cleanup is permitted.
10. This project cannot authorize M10. `M10_AUTHORIZED` remains `NO` until separate numerical convergence closure is completed.

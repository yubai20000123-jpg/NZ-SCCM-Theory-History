# Integration verification evidence

The independent validator was executed from `/tmp`, not from either the validator repository or the target solver repository. The target was the untouched M0–M9 Git repository at commit `43465606efccb503a2172cce67a7d06271e7df2e`.

## Result

- Validator unit tests: 7 passed.
- Formal target before and after: unchanged and clean.
- Theory-lock raw SHA-256: passed.
- Solver unit tests: 168 passed.
- M2, M3, M4, M5, M6, M7, M8, M9: all returned 0.
- Clean-room audit: passed.
- Compileall: passed.
- Replayed tracked artifacts: byte-identical.
- Replayed ignored M9 auxiliary artifacts: byte-identical.
- Untracked replay outputs after exclusions: none.
- Determinism status: `BYTE_IDENTICAL`.

The integration run used Python 3.13 in the container. The production Windows invocation is defined for the existing V3 Python 3.11.9 environment and uses the same absolute-path and `git archive` boundaries.

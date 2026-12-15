# Architecture: independent verification tower

## Why a separate project

The solver repository and the verification controller have different trust boundaries. The solver is a protected research artifact. The controller must be replaceable, auditable, and incapable of writing into the solver by construction.

## Data flow

```text
formal V3 Git repository (read-only)
        |
        | git archive HEAD
        v
external exact-byte sandbox
        |
        +-- PYTHONPATH=sandbox/src
        +-- pytest
        +-- M2 ... M9 scripts by absolute path
        +-- clean-room audit
        +-- compileall
        |
        v
raw Git-blob comparison against formal HEAD
        |
        v
external JSON/Markdown/log report
```

## Hard invariants

- Sandbox and reports must resolve outside the formal project root.
- Formal Git root must exactly equal the supplied project root.
- Formal status must be clean before starting.
- Formal HEAD, status and protected-file SHA-256 values are checked before and after every child process.
- Child process working directory must be inside the sandbox.
- Audit script path must be inside the sandbox.
- The controller never calls `git restore`, `git reset`, `git checkout`, `git clean`, `git add` or `git commit` on the formal project.
- M10 authorization is outside this project and remains false.

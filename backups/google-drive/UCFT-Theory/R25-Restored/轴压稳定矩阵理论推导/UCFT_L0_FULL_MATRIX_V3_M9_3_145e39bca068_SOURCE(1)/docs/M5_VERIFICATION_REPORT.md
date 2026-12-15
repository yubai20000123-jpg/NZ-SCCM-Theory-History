# M5 verification report

## Scope

M5 adds the production local residual component only:

- all supplied local half-wave candidates are preserved;
- exactly one explicitly selected equation is attached to each real local DOF;
- Yun's `k_crx`, complete `k_p`, and large-deflection average-stress equation are mapped to a division-free residual;
- perfect and imperfect limits are tested;
- exact local derivatives are finite-difference checked;
- no global residual assembly or continuation output is introduced.

## Deterministic verification

Run:

```bash
PYTHONPATH=src python tools/verify_m5_local_galerkin.py
```

The committed audit is `docs/M5_LOCAL_GALERKIN_AUDIT.json`.

Key results:

```text
active residual count                         7
matching dynamic local DOF count              7
preserved half-wave candidates               17
maximum Rayleigh kcr absolute error     4.832e-13
maximum Yun mapping residual            5.684e-14 MPa·mm
maximum amplitude derivative error      9.454e-07
maximum stress derivative error         1.329e-08
perfect trivial-branch residual               0
critical tangent error                        0 MPa
imperfection forcing error                    0 MPa·mm
equal-wave kp                              42.64
```

## Full regression

```text
pytest                           140 passed
clean-room audit                 CLEAN_ROOM_PASS
compileall                       PASS
offline wheel build              PASS
```

The full residual identity `R(0,0;q0)=0` remains an M6 assembly check. M5 proves the local component is zero at zero load and that the division-free equation has the required perfect/imperfect topology.

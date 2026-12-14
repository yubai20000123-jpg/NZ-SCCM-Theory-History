# BLIND12 JACOBIAN AUDIT R03

**Overall:** PASS

Centered-difference steps follow R03: `h_j=1e-6*max(|q_j|,1 mm)`. The audit state is deliberately smooth and off equilibrium so that a material point exactly at the semismooth tensile/compressive corner is not misrepresented as a classical differentiability test.

| Block | Shape | max(error/tol) | Status |
|---|---:|---:|---|
| u<-u | 6×6 | 2.598e-04 | PASS |
| u<-v | 6×5 | 4.603e-02 | PASS |
| u<-eta | 6×4 | 2.302e-01 | PASS |
| u<-A+ | 6×6 | 2.385e-01 | PASS |
| u<-A- | 6×6 | 2.385e-01 | PASS |
| v<-u | 5×6 | 5.897e-03 | PASS |
| v<-v | 5×5 | 7.219e-02 | PASS |
| v<-eta | 5×4 | 8.325e-04 | PASS |
| v<-A+ | 5×6 | 0.000e+00 | PASS |
| v<-A- | 5×6 | 0.000e+00 | PASS |
| eta<-u | 4×6 | 1.227e-02 | PASS |
| eta<-v | 4×5 | 7.527e-03 | PASS |
| eta<-eta | 4×4 | 3.186e-02 | PASS |
| eta<-A+ | 4×6 | 1.640e-03 | PASS |
| eta<-A- | 4×6 | 1.306e-03 | PASS |
| A+<-u | 6×6 | 1.776e-02 | PASS |
| A+<-v | 6×5 | 0.000e+00 | PASS |
| A+<-eta | 6×4 | 4.168e-02 | PASS |
| A+<-A+ | 6×6 | 8.033e-07 | PASS |
| A+<-A- | 6×6 | 0.000e+00 | PASS |
| A-<-u | 6×6 | 3.553e-02 | PASS |
| A-<-v | 6×5 | 0.000e+00 | PASS |
| A-<-eta | 6×4 | 4.128e-02 | PASS |
| A-<-A+ | 6×6 | 0.000e+00 | PASS |
| A-<-A- | 6×6 | 6.606e-07 | PASS |

Failed elements: 0.
Global maximum error ratio: 2.385017e-01.

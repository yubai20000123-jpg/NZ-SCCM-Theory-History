# Youngjong CableFirst V5 — Section 9300 repair

## Direct cause of import failure at old line 4292
`*SECTION` value-type `9300` had only its first row. Three compulsory continuation rows were missing. The first required continuation row contains `Area, ASy, ASz, Ixx, Iyy, Izz`.

## Important physical correction
The original main cable section 7101: first-line `0.3705` is a section **size**, NOT its mechanical area. The section mechanical area is **0.1373 m²**, from the second line. Each of five temporary tie members per original cable end therefore uses **A = 0.1373/5 = 0.02746 m²**. The temporary section size uses the same square-root-of-five scaling of the parent first-line size, and the nonaxial original section values are carried over (their physical significance should be reviewed; the temporary members are `TENSTR`). The previous approximate area 0.0741 m² was wrong, and the 20 new temporary TENSTR Lu/L ratios have been recalculated using E=199074995 kN/m² and their existing nominal target tensions.

## Scope of edits
- New section 9300: one header and three continuation lines, matching the source 7101 `VALUE/SR` format.
- 20 **new** temporary TENSTR elements 9001–9020: replace Lu/L only, preserving nominal target tension under the corrected EA.
- Original 1362 nodes, 2092 elements, material records, permanent section data, load records, boundary records and stage definitions: text unchanged.
- 15-stage and optional 16-stage variants included.
- Each MCT is 7-bit ASCII without BOM and uses CRLF line endings.

## Limitations
This passes a static verification of four-line VALUE section blocks and a delta audit. MIDAS Civil import and nonlinear construction-stage solving have **not** been performed. This is an experimental construction sequence and is not a verified bridge design. Previous-stage saved initial forces are not necessarily compatible with the new construction order.

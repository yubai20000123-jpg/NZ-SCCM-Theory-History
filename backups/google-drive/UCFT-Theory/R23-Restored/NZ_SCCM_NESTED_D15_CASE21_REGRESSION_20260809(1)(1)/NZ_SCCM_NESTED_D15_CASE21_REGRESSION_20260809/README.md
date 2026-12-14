# NZ-SCCM nested moment-first D15 — Case21 reproducibility package

Date: 2026-08-09

## Identity

This package freezes the **current written NC physical target** and a reproducible Case21 nested-D15 validation implementation. It does **not** change Saenz/Foster/CC/TC/TT physics, reinforcement, Nguyen second-order halfwave kinematics, or the limit-load definition.

Formal spatial quadrature points = 0.

The spatial execution basis is tensor-product Chebyshev in `(sin X, sin Y, zeta)`, but every retained basis product is contracted with closed analytic moments; it is not spatial collocation/quadrature.

## Current finite compiler used in this validation

- NC material interval: `x in [-1.25, 0.15]`.
- mapped Chebyshev coordinate `chi_g(x)` from the degree-10 multiscale gate map.
- material series used in the structural run: N = 60.
- intermediate sparse compression: a **fixed per-operation support mask**, frozen at the Case21 reference state `D=0.71, q=0.00220821`.
- the fixed mask is validation-only. It must not be reused as the Swartz24 production mask until a common 24-panel compiler-domain mask has been qualified.

The fixed per-operation mask was introduced because state-dependent magnitude pruning makes `P(D,q)` and `R_q(D,q)` nonsmooth and is therefore unacceptable for a fold/limit calculation.

## Case21 current formal nested-D15 result

Using concrete + analytic reinforcement contribution:

- `D_u ~= 0.7062869`
- `q_u ~= 0.0021970710`
- `A_u ~= 2.68043 mm`
- `P_u ~= 342.10774 kN`

At the nearby explicitly evaluated equilibrium state `D=0.7063550281, q=0.0021972899281`:

- concrete `P_c ~= 316.38186 kN`
- reinforcement `P_s ~= 25.72586 kN`
- total `P ~= 342.10772 kN`
- normalized total `R_q ~= -2.27e-6`

## Independent audit only

High-order spatial quadrature of the **same current written physical operator** was used only as an independent audit, not formal production. Its local peak is approximately:

- `D ~= 0.70522`
- `P_u ~= 342.32988 kN`

Difference of the formal N60 nested result from this audit is about `-0.0649%` in `P_u`.

The previously reported historical value `343.882 kN` is retained as a historical result, but its exact NC-MSAC coefficient artifact / smoothing implementation was not persisted. It is therefore not used here as a bitwise compiler target and is not silently retuned.

## TT term

The current C++ validation core omits the explicit TT interaction from the assembled sparse field because direct high-order T^8 compilation is disproportionately expensive. For Case21 only, this is bounded as a compiler truncation, not a physics deletion:

- analytic trace bound at the limit gives at least one principal strain `<= -0.2303` everywhere;
- current scalar tension operator at that negative strain is about `1.36e-4`;
- material-domain `T_max < 0.987`;
- hence the normalized TT principal-stress term is bounded at about `1.02e-6`;
- direct axial-load upper bound is `< 0.00051 kN`;
- conservative normalized residual-integral bound is about `0.00293`, corresponding to a local q-shift of order `3e-7` and a `P_u` shift of order `0.02 kN` under the measured local branch sensitivities.

The TT term must be restored/compiled explicitly or equivalently bounded on the **common Swartz24 domain** before releasing a 24-panel production table.

## Next mandatory gate

Build one common state-independent nested support policy for the complete Swartz24 compiler domain, then re-run Case21 with that same policy before the 24-panel batch. No panel-specific tuning is allowed.

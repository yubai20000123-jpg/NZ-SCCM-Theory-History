from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
from typing import Protocol, Any
import math
import numpy as np
from scipy.optimize import least_squares
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class MaterialResponse:
    stress: FloatArray          # 2x2 symmetric Cauchy/Kirchhoff in-plane stress tensor
    tangent: FloatArray         # 2x2x2x2, source tangent d sigma_ij / d epsilon_kl
    trial_state: Any
    source_state: str


class PlaneStressMaterial(Protocol):
    def update(self, strain: FloatArray, committed_state: Any) -> MaterialResponse: ...


@dataclass(frozen=True)
class LinearElasticPlaneStress:
    """Verification-only material; not the production Nguyen concrete plugin."""

    E: float
    nu: float

    def update(self, strain: FloatArray, committed_state: Any = None) -> MaterialResponse:
        if strain.shape != (2, 2):
            raise ValueError("strain must be 2x2")
        if not (self.E > 0.0 and -1.0 < self.nu < 0.5):
            raise ValueError("invalid elastic constants")
        fac = self.E / (1.0 - self.nu**2)
        c = np.zeros((2, 2, 2, 2), dtype=float)
        c[0, 0, 0, 0] = fac
        c[0, 0, 1, 1] = fac * self.nu
        c[1, 1, 0, 0] = fac * self.nu
        c[1, 1, 1, 1] = fac
        G = self.E / (2.0 * (1.0 + self.nu))
        c[0, 1, 0, 1] = G
        c[0, 1, 1, 0] = G
        c[1, 0, 0, 1] = G
        c[1, 0, 1, 0] = G
        stress = np.einsum("ijkl,kl->ij", c, strain)
        return MaterialResponse(stress=stress, tangent=c, trial_state=None, source_state="ELASTIC_AUDIT_ONLY")




@dataclass(frozen=True)
class NguyenSteelState:
    """Appendix-B history required by the two-node reinforcement routine."""

    max_strain: float = 0.0
    stress_at_max: float = 0.0


@dataclass(frozen=True)
class SteelResponse:
    stress: float
    tangent: float
    trial_state: NguyenSteelState

@dataclass(frozen=True)
class BilinearSteel:
    """Nguyen Ch.3.5, Eqs. (3.81)-(3.83), monotonic bilinear reinforcement law."""

    E: float
    fy: float
    Eh: float = 0.0

    def __post_init__(self) -> None:
        if self.E <= 0.0 or self.fy <= 0.0 or self.Eh < 0.0:
            raise ValueError("invalid steel parameters")

    def update_monotonic(self, strain: float) -> tuple[float, float]:
        ey = self.fy / self.E
        sign = 1.0 if strain >= 0.0 else -1.0
        a = abs(strain)
        if a <= ey:
            return self.E * strain, self.E
        return sign * (self.fy + self.Eh * (a - ey)), self.Eh

    def update(
        self, strain: float, committed_state: NguyenSteelState | None = None
    ) -> SteelResponse:
        """Appendix-B ``stab_bar2`` loading/unloading organization.

        The envelope is Nguyen Ch.3.5 bilinear steel.  When the current absolute
        strain is below the committed maximum, Appendix B unloads with the initial
        modulus through the committed maximum point.
        """
        state = committed_state or NguyenSteelState()
        if abs(strain) >= abs(state.max_strain):
            stress, tangent = self.update_monotonic(strain)
            trial = NguyenSteelState(max_strain=strain, stress_at_max=stress)
        else:
            stress = state.stress_at_max - (state.max_strain - strain) * self.E
            tangent = self.E
            trial = state
        return SteelResponse(stress=stress, tangent=tangent, trial_state=trial)


class ConcreteRegime(str, Enum):
    UNDAMAGED = "U"
    TENSION_COMPRESSION_CRACKED = "TC"
    TENSION_TENSION_CRACKED = "TT"
    COMPRESSION_COMPRESSION_CRUSHED = "CC"
    TENSION_COMPRESSION_CRUSHED = "TCX"


@dataclass(frozen=True)
class NguyenConcreteParameters:
    """Source parameters from Nguyen Ch.3 and Appendix B.

    User inputs ``fc`` and ``eps_c0`` are positive magnitudes. Internally compression
    is negative, matching the RECAP Appendix-B sign convention.
    """

    fc: float
    ft: float
    E0: float
    nu: float
    eps_c0: float
    alpha1: float = 10.0
    alpha2: float = 0.3
    beta1: float = 0.7
    beta2: float = 0.3
    beta3: float = 10.0
    gamma1: float = 0.0
    gamma2: float = 10.0
    modulus_floor_ratio: float = 1.0e-3
    iteration_tolerance: float = 1.0e-9
    iteration_limit: int = 200

    def __post_init__(self) -> None:
        if self.fc <= 0.0 or self.ft <= 0.0 or self.E0 <= 0.0 or self.eps_c0 <= 0.0:
            raise ValueError("strengths, E0 and eps_c0 must be positive magnitudes")
        if not (0.0 <= self.nu < 0.5):
            raise ValueError("nu must be in [0,0.5)")
        if self.alpha1 <= 1.0 or not (0.0 <= self.alpha2 <= 1.0):
            raise ValueError("invalid tension-stiffening parameters")
        if self.beta3 <= 1.0 or not (0.0 <= self.beta2 <= self.beta1 <= 1.0):
            raise ValueError("invalid shear-retention parameters")
        if self.gamma2 <= 1.0:
            raise ValueError("gamma2 must exceed one")
        if not (0.0 < self.modulus_floor_ratio < 1.0):
            raise ValueError("invalid modulus floor")

    @property
    def fc_signed(self) -> float:
        return -self.fc

    @property
    def eps_c0_signed(self) -> float:
        return -self.eps_c0

    @property
    def eps_t0(self) -> float:
        return self.ft / self.E0

    @property
    def modulus_floor(self) -> float:
        return self.E0 * self.modulus_floor_ratio


@dataclass(frozen=True)
class NguyenConcreteState:
    regime: ConcreteRegime = ConcreteRegime.UNDAMAGED
    # Appendix-B ``estore`` continuation data for the current principal axes.
    # These values initialize the next converged load step; they do not add a
    # constitutive variable or alter any Nguyen stress-strain relation.
    source_secant1: float | None = None
    source_secant2: float | None = None
    source_stress1: float | None = None
    source_stress2: float | None = None
    eps_cr1: float | None = None
    eps_cr2: float | None = None
    f_cr1: float | None = None
    f_cr2: float | None = None
    g_precrack: float | None = None
    gt_precrack: float | None = None
    peak_stress1: float | None = None
    peak_stress2: float | None = None
    peak_strain1: float | None = None
    peak_strain2: float | None = None
    eps1_at_crushing: float | None = None
    # Numerical continuation point for the committed material state.  This is
    # not a new constitutive variable; it records the strain at which the
    # Nguyen source state was last accepted so the same source equations can be
    # traversed by deterministic strain substeps and event localization.
    source_strain: tuple[float, float, float] | None = None


@dataclass(frozen=True)
class _PrincipalResponse:
    stress: FloatArray             # [sigma1, sigma2, tau12]
    tangent: FloatArray            # 3x3 source principal tangent, engineering shear
    secant: FloatArray             # 3x3 source principal secant, engineering shear
    peak_stress: tuple[float, float]
    peak_strain: tuple[float, float]
    equivalent_strain: tuple[float, float]
    scalar_tangent: tuple[float, float]
    scalar_secant: tuple[float, float]
    shear_secant: float
    shear_tangent: float


def saenz_stress(E0: float, eps_u: float, eps_p: float, sig_p: float) -> float:
    """Nguyen Eq. (3.39)."""
    if eps_u == 0.0:
        return 0.0
    Esp = sig_p / eps_p
    r = eps_u / eps_p
    den = 1.0 + (E0 / Esp - 2.0) * r + r * r
    return E0 * eps_u / den


def saenz_tangent(E0: float, eps_u: float, eps_p: float, sig_p: float) -> float:
    """Nguyen Eq. (3.40)."""
    Esp = sig_p / eps_p
    r = eps_u / eps_p
    den = 1.0 + (E0 / Esp - 2.0) * r + r * r
    return E0 * (1.0 - r * r) / (den * den)


def peak_compressive_strain(p: NguyenConcreteParameters, sig_p: float) -> float:
    """Nguyen Eqs. (3.41)-(3.42), using the Appendix-B compression-negative sign."""
    if sig_p >= 0.0:
        raise ValueError("sig_p must be compressive (negative)")
    ratio = sig_p / p.fc_signed
    if abs(sig_p) >= p.fc:
        eps_p = p.eps_c0_signed * (3.0 * ratio - 2.0)
    else:
        eps_p = p.eps_c0_signed * (0.35 * ratio + 2.25 * ratio**2 - 1.6 * ratio**3)
    elastic_limit = 2.0 * sig_p / p.E0
    if eps_p > elastic_limit:
        eps_p = elastic_limit
    return eps_p


def post_crushing_stress_tangent(
    eps: float, sig_p: float, eps_p: float, gamma2: float
) -> tuple[float, float]:
    """Nguyen Eqs. (3.69)-(3.73), compression-negative convention."""
    if sig_p >= 0.0 or eps_p >= 0.0 or gamma2 <= 1.0:
        raise ValueError("post-crushing inputs must be compressive with gamma2>1")
    if abs(eps) < abs(gamma2 * eps_p):
        stress = sig_p - 0.9 * sig_p * (eps - eps_p) / (eps_p * (gamma2 - 1.0))
        tangent = -0.9 * sig_p / (eps_p * (gamma2 - 1.0))
    else:
        stress = 0.1 * sig_p
        tangent = 0.0
    return stress, tangent


def tension_stiffening_stress_tangent(
    eps: float,
    eps_cr: float,
    f_cr: float,
    p: NguyenConcreteParameters,
) -> tuple[float, float]:
    """Nguyen Eqs. (3.48)-(3.53), and Eqs. (3.60)-(3.64)."""
    if eps_cr <= 0.0 or f_cr <= 0.0:
        raise ValueError("cracking strain/stress must be positive")
    if eps <= eps_cr:
        return p.E0 * eps, p.E0
    if eps < p.alpha1 * eps_cr:
        gamma = p.alpha2 + (1.0 - p.alpha2) * (p.alpha1 - eps / eps_cr) / (p.alpha1 - 1.0)
        gamma = min(1.0, gamma)
        stress = gamma * f_cr
        tangent = -f_cr * (1.0 - p.alpha2) / (eps_cr * (p.alpha1 - 1.0))
        return stress, tangent
    gamma = min(1.0, p.alpha2 * p.ft / f_cr)
    return gamma * f_cr, 0.0


def shear_retention(eps_t: float, eps_cr: float, p: NguyenConcreteParameters) -> float:
    """Nguyen Eqs. (3.56)-(3.57)."""
    if eps_t <= eps_cr:
        return p.beta1
    if eps_t < p.beta3 * eps_cr:
        return (p.beta1 - p.beta2) / (p.beta3 - 1.0) * (p.beta3 - eps_t / eps_cr) + p.beta2
    return p.beta2


def _peak_envelope(
    sig1: float, sig2: float, p: NguyenConcreteParameters, route: str | None = None
) -> tuple[float, float]:
    """Nguyen Eqs. (3.17)-(3.20) as executed in Appendix-B ``stmoduc``.

    The Appendix-B implementation evaluates both principal peak stresses in the
    tension--compression quadrant: the major tensile peak is obtained by multiplying
    Eqs. (3.18)/(3.19) by ``alpha``, while the minor compressive peak follows the
    additional Foster envelope branch used by RECAP.  Compression is negative.
    """
    fc = p.fc_signed
    ft = p.ft
    if abs(sig2) < 1.0e-14:
        alpha = math.copysign(abs(sig1) / 1.0e-14, sig2 if sig2 != 0.0 else -1.0)
    else:
        alpha = sig1 / sig2

    if route is None:
        route = "CC" if sig1 < 0.0 else ("TT" if sig2 >= 0.0 else "TC")

    if route == "CC":  # compression-compression
        sig2p = ((1.0 + 3.65 * alpha) / (1.0 + alpha) ** 2) * fc
        sig1p = alpha * sig2p
        return sig1p, sig2p

    if route == "TC":  # tension-compression
        threshold = 0.75 * ft / fc  # negative because fc<0
        if alpha <= threshold:
            sig1p = fc / (alpha * fc / ft + 0.5) * alpha
        else:
            sig1p = 3.0 * fc / (alpha * fc / ft + 3.0) * alpha
        if alpha > -0.2:
            sig2p = ((1.0 - 3.28 * alpha) / (1.0 - alpha) ** 2) * fc
        else:
            sig2p = 0.5375 * fc
        return sig1p, sig2p

    if route == "TT":
        return ft, ft
    raise ValueError(f"unknown Nguyen envelope route {route}")


def _dilation_coefficients(E1s: float, E2s: float, nu: float) -> tuple[float, float]:
    """Darwin--Pecknold dilation coefficients used by Nguyen Eq. (3.21).

    The coefficients are formed from the current *secant* moduli and are held
    constant in the first variation leading to Eq. (3.25).  The source material
    branch keeps the secant moduli positive before crushing.
    """
    if E1s <= 0.0 or E2s <= 0.0:
        raise ValueError("Nguyen uncracked dilation requires positive secant moduli")
    return nu * math.sqrt(E1s / E2s), nu * math.sqrt(E2s / E1s)


def _source_matrix_uncracked(E1s: float, E2s: float, nu: float) -> FloatArray:
    """Nguyen Eqs. (3.23) and (3.37): principal secant matrix."""
    v1, v2 = _dilation_coefficients(E1s, E2s, nu)
    den = 1.0 - v1 * v2
    G = (E1s * (1.0 - v1) + E2s * (1.0 - v2)) / (4.0 * den)
    return np.array(
        [[E1s / den, v1 * E2s / den, 0.0],
         [v2 * E1s / den, E2s / den, 0.0],
         [0.0, 0.0, G]],
        dtype=float,
    )


def _source_tangent_uncracked(
    Et1: float, Et2: float, E1s: float, E2s: float, nu: float
) -> FloatArray:
    """Nguyen Eqs. (3.25) and (3.38): principal tangent matrix.

    In accordance with the source derivation, the dilation coefficients are those
    of the current secant state and are held constant during the first variation.
    """
    v1, v2 = _dilation_coefficients(E1s, E2s, nu)
    den = 1.0 - v1 * v2
    Gt = (Et1 * (1.0 - v1) + Et2 * (1.0 - v2)) / (4.0 * den)
    return np.array(
        [[Et1 / den, v1 * Et2 / den, 0.0],
         [v2 * Et1 / den, Et2 / den, 0.0],
         [0.0, 0.0, Gt]],
        dtype=float,
    )


def _source_matrix_cracked(E1: float, E2: float, G: float) -> FloatArray:
    """Nguyen Eqs. (3.54)/(3.58) or (3.65)/(3.67), no dilation after cracking."""
    return np.diag([E1, E2, G]).astype(float)


def _scalar_compression(
    eps_u: float, sig_p: float, eps_p: float, p: NguyenConcreteParameters
) -> tuple[float, float, float]:
    if eps_u >= eps_p:  # ascending branch, both are negative
        sig = saenz_stress(p.E0, eps_u, eps_p, sig_p)
        Et = max(saenz_tangent(p.E0, eps_u, eps_p, sig_p), p.modulus_floor)
    else:
        sig, Et = post_crushing_stress_tangent(eps_u, sig_p, eps_p, p.gamma2)
        if abs(Et) < p.E0 * 1.0e-6:
            Et = math.copysign(p.E0 * 1.0e-6, Et if Et != 0.0 else -1.0)
    Es = p.E0 if eps_u == 0.0 else sig / eps_u
    if 0.0 < Es < p.modulus_floor:
        Es = p.modulus_floor
    return sig, Es, Et




@dataclass(frozen=True)
class _LocalSourceDiagnostics:
    route: str
    independent_unknowns: int
    residual_norm: float
    function_evaluations: int
    used_previous_state: bool


def _principal_equivalent_strains(
    e1: float,
    e2: float,
    E1s: float,
    E2s: float,
    p: NguyenConcreteParameters,
) -> tuple[float, float]:
    """Invert Nguyen Eq. (3.21) for the current source secant moduli."""
    v1, v2 = _dilation_coefficients(E1s, E2s, p.nu)
    den = 1.0 - v1 * v2
    return (e1 + v1 * e2) / den, (e2 + v2 * e1) / den


def _tt_uncracked_source(
    e1: float,
    e2: float,
    p: NguyenConcreteParameters,
) -> tuple[_PrincipalResponse, _LocalSourceDiagnostics]:
    """Appendix-B ``stmoduc`` route 3: biaxial tension is explicit."""
    E1s = p.E0
    E2s = p.E0
    Dsec = _source_matrix_uncracked(E1s, E2s, p.nu)
    stress = Dsec @ np.array([e1, e2, 0.0], dtype=float)
    Dtan = _source_tangent_uncracked(p.E0, p.E0, E1s, E2s, p.nu)
    eps1u, eps2u = _principal_equivalent_strains(e1, e2, E1s, E2s, p)
    response = _PrincipalResponse(
        stress=stress,
        tangent=Dtan,
        secant=Dsec,
        peak_stress=(p.ft, p.ft),
        peak_strain=(p.eps_t0, p.eps_t0),
        equivalent_strain=(eps1u, eps2u),
        scalar_tangent=(p.E0, p.E0),
        scalar_secant=(E1s, E2s),
        shear_secant=float(Dsec[2, 2]),
        shear_tangent=float(Dtan[2, 2]),
    )
    return response, _LocalSourceDiagnostics("TT", 0, 0.0, 0, False)


def _tc_uncracked_source(
    e1: float,
    e2: float,
    p: NguyenConcreteParameters,
    state: NguyenConcreteState,
) -> tuple[_PrincipalResponse, _LocalSourceDiagnostics]:
    """Appendix-B ``e3itstteu``-equivalent tension--compression solve.

    ``stmoduc`` fixes the tensile-direction modulus to ``E0`` and iterates only
    the compressive source response.  Therefore the only independent local
    unknown is the compressive secant modulus ``E2``.  The residual below is the
    unchanged Nguyen equivalent-uniaxial relation written in logarithmic modulus
    form; no additional stress-strain equation is introduced.
    """
    E1s = p.E0
    E2_initial = state.source_secant2 if state.source_secant2 is not None else p.E0
    E2_initial = min(p.E0, max(p.modulus_floor, float(E2_initial)))
    lower = math.log(p.modulus_floor)
    upper = math.log(p.E0)

    def source_at(log_e2: float) -> tuple[float, tuple[float, ...]]:
        E2s = math.exp(float(log_e2))
        Dsec = _source_matrix_uncracked(E1s, E2s, p.nu)
        stress = Dsec @ np.array([e1, e2, 0.0], dtype=float)
        sig1p, sig2p = _peak_envelope(float(stress[0]), float(stress[1]), p, route="TC")
        eps1p = sig1p / p.E0
        eps2p = peak_compressive_strain(p, sig2p)
        eps1u, eps2u = _principal_equivalent_strains(e1, e2, E1s, E2s, p)
        if eps2u < 0.0:
            sig2, E2new, Et2 = _scalar_compression(eps2u, sig2p, eps2p, p)
        else:
            sig2, E2new, Et2 = p.E0 * eps2u, p.E0, p.E0
        # At the fixed point Dsec gives exactly sigma2 = E2*eps2u.
        residual = float(log_e2) - math.log(max(E2new, p.modulus_floor))
        return residual, (
            float(stress[0]), sig2, E2new, Et2, sig1p, sig2p,
            eps1p, eps2p, eps1u, eps2u,
        )

    def residual_vec(x: FloatArray) -> FloatArray:
        r, _ = source_at(float(x[0]))
        return np.array([r], dtype=float)

    tolerance = min(1.0e-10, max(1.0e-13, p.iteration_tolerance))
    x_fp = math.log(E2_initial)
    fp_nfev = 0
    solved_by_fixed_point = False
    for _ in range(min(80, p.iteration_limit)):
        fp_nfev += 1
        algebraic_r, fp_data = source_at(x_fp)
        E2_trial = math.exp(x_fp)
        E2_new = float(fp_data[2])
        eps2u_trial = float(fp_data[9])
        physical_r = abs((E2_trial - E2_new) * eps2u_trial) / max(p.fc, p.ft)
        if physical_r <= tolerance:
            solved_by_fixed_point = True
            break
        x_new = math.log(max(E2_new, p.modulus_floor))
        x_fp = min(upper, max(lower, 0.5 * x_fp + 0.5 * x_new))

    if solved_by_fixed_point:
        class _FixedPointResult:
            success = True
            message = "branch-specific fixed point"
            nfev = fp_nfev
            x = np.array([x_fp], dtype=float)
        solved = _FixedPointResult()
    else:
        solved = least_squares(
        residual_vec,
        np.array([math.log(E2_initial)], dtype=float),
        bounds=(np.array([lower]), np.array([upper])),
        xtol=min(1.0e-12, p.iteration_tolerance),
        ftol=min(1.0e-12, p.iteration_tolerance),
        gtol=min(1.0e-12, p.iteration_tolerance),
        max_nfev=max(400, 4 * p.iteration_limit),
        method="trf",
        )
    algebraic_rn = float(np.linalg.norm(residual_vec(solved.x)))
    E2_trial = math.exp(float(solved.x[0]))
    _, trial_data = source_at(float(solved.x[0]))
    trial_eps2u = float(trial_data[9])
    trial_E2new = float(trial_data[2])
    rn = abs((E2_trial - trial_E2new) * trial_eps2u) / max(p.fc, p.ft)
    if not solved.success or rn > tolerance:
        raise RuntimeError(
            "Nguyen TC source solve did not converge: "
            f"e1={e1:.12g}, e2={e2:.12g}, stress_residual={rn:.6g}, "
            f"algebraic_residual={algebraic_rn:.6g}, nfev={solved.nfev}, "
            f"message={solved.message}"
        )
    E2s = E2_trial
    _, data = source_at(float(solved.x[0]))
    sig1, sig2, E2new, Et2, sig1p, sig2p, eps1p, eps2p, eps1u, eps2u = data
    E2s = E2new
    Dsec = _source_matrix_uncracked(E1s, E2s, p.nu)
    stress = Dsec @ np.array([e1, e2, 0.0], dtype=float)
    # Preserve Appendix-B's source expression for the compressive stress.
    stress[1] = sig2
    Dtan = _source_tangent_uncracked(p.E0, Et2, E1s, E2s, p.nu)
    response = _PrincipalResponse(
        stress=stress,
        tangent=Dtan,
        secant=Dsec,
        peak_stress=(sig1p, sig2p),
        peak_strain=(eps1p, eps2p),
        equivalent_strain=(eps1u, eps2u),
        scalar_tangent=(p.E0, Et2),
        scalar_secant=(E1s, E2s),
        shear_secant=float(Dsec[2, 2]),
        shear_tangent=float(Dtan[2, 2]),
    )
    return response, _LocalSourceDiagnostics(
        "TC", 1, rn, int(solved.nfev), state.source_secant2 is not None
    )


def _cc_uncracked_source(
    e1: float,
    e2: float,
    p: NguyenConcreteParameters,
    state: NguyenConcreteState,
) -> tuple[_PrincipalResponse, _LocalSourceDiagnostics]:
    """Appendix-B ``e3itstress``-equivalent biaxial-compression solve.

    The two independent unknowns are the two positive secant moduli.  Stresses,
    peak envelope, peak strains and equivalent uniaxial strains are derived from
    those moduli by Nguyen Eqs. (3.17), (3.21)--(3.23), and (3.39)--(3.42).
    """
    E1_initial = state.source_secant1 if state.source_secant1 is not None else p.E0
    E2_initial = state.source_secant2 if state.source_secant2 is not None else p.E0
    E1_initial = min(p.E0, max(p.modulus_floor, float(E1_initial)))
    E2_initial = min(p.E0, max(p.modulus_floor, float(E2_initial)))
    lower = np.array([math.log(p.modulus_floor), math.log(p.modulus_floor)], dtype=float)
    upper = np.array([math.log(p.E0), math.log(p.E0)], dtype=float)

    def source_at(x: FloatArray) -> tuple[FloatArray, tuple[float, ...]]:
        E1s = math.exp(float(x[0]))
        E2s = math.exp(float(x[1]))
        Dsec = _source_matrix_uncracked(E1s, E2s, p.nu)
        stress = Dsec @ np.array([e1, e2, 0.0], dtype=float)
        sig1p, sig2p = _peak_envelope(float(stress[0]), float(stress[1]), p, route="CC")
        eps1p = peak_compressive_strain(p, sig1p)
        eps2p = peak_compressive_strain(p, sig2p)
        eps1u, eps2u = _principal_equivalent_strains(e1, e2, E1s, E2s, p)
        # Appendix-B ``stmoduc`` remains on the Saenz/stsecmod branch until
        # the *minor* equivalent uniaxial strain reaches its peak.  The major
        # direction may pass its own peak first; it is still evaluated by the
        # same stsecmod/sttanmod formulas rather than by ``stmodcc``.
        sig1 = saenz_stress(p.E0, eps1u, eps1p, sig1p)
        sig2 = saenz_stress(p.E0, eps2u, eps2p, sig2p)
        E1new = p.E0 if eps1u == 0.0 else sig1 / eps1u
        E2new = p.E0 if eps2u == 0.0 else sig2 / eps2u
        E1new = max(p.modulus_floor, E1new)
        E2new = max(p.modulus_floor, E2new)
        Et1 = max(p.modulus_floor, saenz_tangent(p.E0, eps1u, eps1p, sig1p))
        Et2 = max(p.modulus_floor, saenz_tangent(p.E0, eps2u, eps2p, sig2p))
        residual = np.array([
            float(x[0]) - math.log(max(E1new, p.modulus_floor)),
            float(x[1]) - math.log(max(E2new, p.modulus_floor)),
        ], dtype=float)
        return residual, (
            sig1, sig2, E1new, E2new, Et1, Et2, sig1p, sig2p,
            eps1p, eps2p, eps1u, eps2u,
        )

    def residual_vec(x: FloatArray) -> FloatArray:
        return source_at(x)[0]

    tolerance = min(1.0e-10, max(1.0e-13, p.iteration_tolerance))
    x_fp = np.log(np.array([E1_initial, E2_initial], dtype=float))
    fp_nfev = 0
    solved_by_fixed_point = False
    for _ in range(min(100, p.iteration_limit)):
        fp_nfev += 1
        fp_residual, fp_data = source_at(x_fp)
        E_trial = np.exp(x_fp)
        E_new = np.array([float(fp_data[2]), float(fp_data[3])], dtype=float)
        eps_u = np.array([float(fp_data[10]), float(fp_data[11])], dtype=float)
        physical_r = float(np.linalg.norm((E_trial - E_new) * eps_u) / max(p.fc, p.ft))
        if physical_r <= tolerance:
            solved_by_fixed_point = True
            break
        x_new = np.log(np.maximum(E_new, p.modulus_floor))
        x_fp = np.minimum(upper, np.maximum(lower, 0.5 * x_fp + 0.5 * x_new))

    if solved_by_fixed_point:
        class _FixedPointResult:
            success = True
            message = "branch-specific fixed point"
            nfev = fp_nfev
            x = x_fp
        solved = _FixedPointResult()
    else:
        solved = least_squares(
        residual_vec,
        np.log(np.array([E1_initial, E2_initial], dtype=float)),
        bounds=(lower, upper),
        xtol=min(1.0e-12, p.iteration_tolerance),
        ftol=min(1.0e-12, p.iteration_tolerance),
        gtol=min(1.0e-12, p.iteration_tolerance),
        max_nfev=max(600, 6 * p.iteration_limit),
        method="trf",
        )
    # Polish the low-dimensional source fixed point after the bounded solve.
    # This changes neither the equations nor the selected root; it only removes
    # the small stopping error left by a generic least-squares termination test.
    x_polished = np.asarray(solved.x, dtype=float).copy()
    for _ in range(max(50, p.iteration_limit)):
        _, polish_data = source_at(x_polished)
        E_trial = np.exp(x_polished)
        E_new = np.array([float(polish_data[2]), float(polish_data[3])], dtype=float)
        eps_trial = np.array([float(polish_data[10]), float(polish_data[11])], dtype=float)
        polish_rn = float(np.linalg.norm((E_trial - E_new) * eps_trial) / max(p.fc, p.ft))
        if polish_rn <= tolerance:
            break
        x_target = np.log(np.maximum(E_new, p.modulus_floor))
        x_polished = np.minimum(upper, np.maximum(lower, 0.5 * x_polished + 0.5 * x_target))

    algebraic_rn = float(np.linalg.norm(residual_vec(x_polished)))
    _, trial_data = source_at(x_polished)
    E_trial = np.exp(x_polished)
    eps_trial = np.array([float(trial_data[10]), float(trial_data[11])], dtype=float)
    E_new = np.array([float(trial_data[2]), float(trial_data[3])], dtype=float)
    rn = float(np.linalg.norm((E_trial - E_new) * eps_trial) / max(p.fc, p.ft))
    if not solved.success or rn > tolerance:
        raise RuntimeError(
            "Nguyen CC source solve did not converge: "
            f"e1={e1:.12g}, e2={e2:.12g}, stress_residual={rn:.6g}, "
            f"algebraic_residual={algebraic_rn:.6g}, "
            f"nfev={solved.nfev}, message={solved.message}"
        )
    _, data = source_at(x_polished)
    (sig1, sig2, E1s, E2s, Et1, Et2, sig1p, sig2p,
     eps1p, eps2p, eps1u, eps2u) = data
    Dsec = _source_matrix_uncracked(E1s, E2s, p.nu)
    Dtan = _source_tangent_uncracked(Et1, Et2, E1s, E2s, p.nu)
    response = _PrincipalResponse(
        stress=np.array([sig1, sig2, 0.0], dtype=float),
        tangent=Dtan,
        secant=Dsec,
        peak_stress=(sig1p, sig2p),
        peak_strain=(eps1p, eps2p),
        equivalent_strain=(eps1u, eps2u),
        scalar_tangent=(Et1, Et2),
        scalar_secant=(E1s, E2s),
        shear_secant=float(Dsec[2, 2]),
        shear_tangent=float(Dtan[2, 2]),
    )
    return response, _LocalSourceDiagnostics(
        "CC", 2, rn, int(solved.nfev),
        state.source_secant1 is not None or state.source_secant2 is not None,
    )


def _uncracked_route_from_stress(sig1: float, sig2: float, scale: float) -> str:
    tol = 1.0e-12 * max(1.0, scale)
    if sig1 < -tol:
        return "CC"
    if sig2 >= -tol:
        return "TT"
    return "TC"


def _uncracked_route_is_consistent(route: str, stress: FloatArray, scale: float) -> bool:
    sig1 = float(stress[0])
    sig2 = float(stress[1])
    tol = 1.0e-10 * max(1.0, scale)
    if route == "CC":
        return sig1 <= tol and sig2 < tol
    if route == "TC":
        return sig1 >= -tol and sig2 <= tol
    if route == "TT":
        return sig2 >= -tol
    return False


def _uncracked_response_with_diagnostics(
    e1: float,
    e2: float,
    p: NguyenConcreteParameters,
    state: NguyenConcreteState | None = None,
) -> tuple[_PrincipalResponse, _LocalSourceDiagnostics]:
    """Nguyen Appendix-B branch-specific uncracked source response.

    ``stmoduc`` dispatches to CC, TC or TT according to the current principal
    stress quadrant.  In an incremental implementation the previous accepted
    source stresses provide the first route.  If that route reaches a quadrant
    boundary, adjacent source routes are solved separately and only a result
    satisfying its own source quadrant is accepted.  No route is blended and no
    constitutive relation is changed.
    """
    state = state or NguyenConcreteState()
    E1_guess = state.source_secant1 if state.source_secant1 is not None else p.E0
    E2_guess = state.source_secant2 if state.source_secant2 is not None else p.E0
    E1_guess = min(p.E0, max(p.modulus_floor, float(E1_guess)))
    E2_guess = min(p.E0, max(p.modulus_floor, float(E2_guess)))
    Dguess = _source_matrix_uncracked(E1_guess, E2_guess, p.nu)
    stress_guess = Dguess @ np.array([e1, e2, 0.0], dtype=float)
    if state.source_stress1 is not None and state.source_stress2 is not None:
        preferred = _uncracked_route_from_stress(
            float(state.source_stress1), float(state.source_stress2), p.fc
        )
    else:
        preferred = _uncracked_route_from_stress(
            float(stress_guess[0]), float(stress_guess[1]), p.fc
        )
    candidates = [preferred] + [r for r in ("CC", "TC", "TT") if r != preferred]
    failures: list[str] = []
    for route in candidates:
        try:
            if route == "TT":
                response, diagnostics = _tt_uncracked_source(e1, e2, p)
            elif route == "TC":
                response, diagnostics = _tc_uncracked_source(e1, e2, p, state)
            else:
                response, diagnostics = _cc_uncracked_source(e1, e2, p, state)
        except (RuntimeError, ValueError, FloatingPointError) as exc:
            failures.append(f"{route}:{exc}")
            continue
        if _uncracked_route_is_consistent(route, response.stress, p.fc):
            return response, diagnostics
        failures.append(
            f"{route}:quadrant mismatch sigma1={response.stress[0]:.12g}, "
            f"sigma2={response.stress[1]:.12g}"
        )
    raise RuntimeError(
        "Nguyen uncracked source quadrant could not be resolved without changing "
        "the source equations: " + " | ".join(failures)
    )


def _uncracked_response(
    e1: float,
    e2: float,
    p: NguyenConcreteParameters,
    state: NguyenConcreteState | None = None,
) -> _PrincipalResponse:
    response, _ = _uncracked_response_with_diagnostics(e1, e2, p, state)
    return response



def _cc_crushed_source(
    e1: float,
    e2: float,
    p: NguyenConcreteParameters,
    state: NguyenConcreteState,
) -> _PrincipalResponse:
    """Appendix-B ``stmodcc`` response without constitutive modification.

    Nguyen's source routine first forms the equivalent uniaxial strains from the
    *peak secant* moduli, evaluates the post-crushing scalar relationships, and
    then rebuilds the coupled principal secant/tangent matrices.  The total
    principal strains are not inserted directly into the scalar post-crushing
    law.
    """
    s1p = state.peak_stress1
    s2p = state.peak_stress2
    ep1 = state.peak_strain1
    ep2 = state.peak_strain2
    if None in (s1p, s2p, ep1, ep2):
        raise RuntimeError("Nguyen CC source state is missing peak handoff data")
    s1p = float(s1p); s2p = float(s2p)
    ep1 = float(ep1); ep2 = float(ep2)
    if not (s1p < 0.0 and s2p < 0.0 and ep1 < 0.0 and ep2 < 0.0):
        raise RuntimeError("Nguyen CC peak handoff data must be compressive")

    ebar1 = s1p / ep1
    ebar2 = s2p / ep2
    Dbar = _source_matrix_uncracked(ebar1, ebar2, p.nu)
    sigbar = Dbar @ np.array([e1, e2, 0.0], dtype=float)
    eps1u = float(sigbar[0] / ebar1)
    eps2u = float(sigbar[1] / ebar2)

    def source_scalar(eps_u: float, sig_p: float, eps_p: float, ebar: float) -> tuple[float, float, float]:
        if eps_u > p.gamma2 * eps_p:
            sig = sig_p * (1.0 - 0.9 * (eps_u - eps_p) / (eps_p * (p.gamma2 - 1.0)))
        else:
            sig = 0.1 * sig_p
        if abs(eps_u) <= np.finfo(float).tiny:
            Esec = ebar
        else:
            Esec = sig / eps_u
        Esec = min(ebar, max(p.modulus_floor, Esec))

        if eps_u > 0.0:
            Et = -p.E0 / 1.0e6
        elif eps_u > p.gamma2 * eps_p:
            Et = -0.9 * sig_p / (eps_p * (p.gamma2 - 1.0))
        else:
            Et = -p.E0 / 1.0e6
        return sig, Esec, Et

    _, E1s, Et1 = source_scalar(eps1u, s1p, ep1, ebar1)
    _, E2s, Et2 = source_scalar(eps2u, s2p, ep2, ebar2)
    Dsec = _source_matrix_uncracked(E1s, E2s, p.nu)
    Dtan = _source_tangent_uncracked(Et1, Et2, E1s, E2s, p.nu)
    stress = Dsec @ np.array([e1, e2, 0.0], dtype=float)
    return _PrincipalResponse(
        stress=stress,
        tangent=Dtan,
        secant=Dsec,
        peak_stress=(s1p, s2p),
        peak_strain=(ep1, ep2),
        equivalent_strain=(eps1u, eps2u),
        scalar_tangent=(Et1, Et2),
        scalar_secant=(E1s, E2s),
        shear_secant=float(Dsec[2, 2]),
        shear_tangent=float(Dtan[2, 2]),
    )

def _principal_decomposition(strain: FloatArray) -> tuple[FloatArray, FloatArray]:
    if strain.shape != (2, 2) or not np.allclose(strain, strain.T, atol=1.0e-14):
        raise ValueError("strain must be a symmetric 2x2 tensor")
    vals, vecs = np.linalg.eigh(strain)
    order = np.argsort(vals)[::-1]
    vals = vals[order]
    vecs = vecs[:, order]
    if np.linalg.det(vecs) < 0.0:
        vecs[:, 1] *= -1.0
    return vals.astype(float), vecs.astype(float)


def _local_matrix_to_tensor4(D: FloatArray) -> FloatArray:
    C = np.zeros((2, 2, 2, 2), dtype=float)
    C[0, 0, 0, 0] = D[0, 0]
    C[0, 0, 1, 1] = D[0, 1]
    C[1, 1, 0, 0] = D[1, 0]
    C[1, 1, 1, 1] = D[1, 1]
    G = D[2, 2]
    C[0, 1, 0, 1] = G
    C[0, 1, 1, 0] = G
    C[1, 0, 0, 1] = G
    C[1, 0, 1, 0] = G
    return C


def _rotate_tensor4(C_local: FloatArray, Q: FloatArray) -> FloatArray:
    return np.einsum("ia,jb,abcd,kc,ld->ijkl", Q, Q, C_local, Q, Q)


def _principal_to_global(sig: FloatArray, D: FloatArray, Q: FloatArray) -> tuple[FloatArray, FloatArray]:
    stress_local = np.array([[sig[0], sig[2]], [sig[2], sig[1]]], dtype=float)
    stress = Q @ stress_local @ Q.T
    C_local = _local_matrix_to_tensor4(D)
    C_global = _rotate_tensor4(C_local, Q)
    return stress, C_global


@dataclass(frozen=True)
class NguyenConcreteMonotonic:
    """Nguyen Ch.3 + Appendix-B concrete law for the source monotonic path.

    This class implements only the source states U, TC, TT, CC and TCX. It does not
    add cyclic closure, hysteresis, a new damage model, or any non-Nguyen law.
    """

    params: NguyenConcreteParameters

    def initial_state(self) -> NguyenConcreteState:
        return NguyenConcreteState()

    @staticmethod
    def _strain_tuple(strain: FloatArray) -> tuple[float, float, float]:
        return (float(strain[0, 0]), float(strain[1, 1]), float(strain[0, 1]))

    @staticmethod
    def _strain_from_state(state: NguyenConcreteState) -> FloatArray:
        if state.source_strain is None:
            return np.zeros((2, 2), dtype=float)
        ex, ey, exy = state.source_strain
        return np.array([[ex, exy], [exy, ey]], dtype=float)

    def _attach_trial_strain(self, response: MaterialResponse, strain: FloatArray) -> MaterialResponse:
        state = replace(response.trial_state, source_strain=self._strain_tuple(strain))
        return MaterialResponse(
            stress=response.stress,
            tangent=response.tangent,
            trial_state=state,
            source_state=response.source_state,
        )

    def _localized_path_update(
        self,
        strain_start: FloatArray,
        strain_target: FloatArray,
        committed_state: NguyenConcreteState,
        *,
        depth: int = 0,
    ) -> MaterialResponse:
        """Traverse the unchanged Nguyen law by deterministic strain substeps.

        A failed endpoint evaluation is bisected.  When a source-state change is
        detected, the first transition point is bracketed and bisected before the
        remainder of the increment is integrated from the new source state.
        """
        max_depth = 24
        path_tol = 2.0 ** -22
        try:
            direct = self._update_direct(strain_target, committed_state)
        except (RuntimeError, ValueError, FloatingPointError) as exc:
            if depth >= max_depth:
                raise RuntimeError(
                    "Nguyen local strain substepping exhausted while solving the unchanged source equations: "
                    f"start={self._strain_tuple(strain_start)}, "
                    f"target={self._strain_tuple(strain_target)}, regime={committed_state.regime.value}, "
                    f"depth={depth}; cause={exc}"
                ) from exc
            strain_mid = 0.5 * (strain_start + strain_target)
            first = self._localized_path_update(
                strain_start, strain_mid, committed_state, depth=depth + 1
            )
            second = self._localized_path_update(
                strain_mid, strain_target, first.trial_state, depth=depth + 1
            )
            return second

        if direct.trial_state.regime == committed_state.regime:
            return self._attach_trial_strain(direct, strain_target)

        # Locate the earliest source-state transition in this increment.  This
        # ensures cracking/crushing history is captured at the event, not at an
        # arbitrary overshot endpoint.
        if np.linalg.norm(strain_target - strain_start) <= np.finfo(float).eps:
            return self._attach_trial_strain(direct, strain_target)
        lo = 0.0
        hi = 1.0
        changed = direct
        for _ in range(64):
            if hi - lo <= path_tol:
                break
            mid = 0.5 * (lo + hi)
            strain_mid = strain_start + mid * (strain_target - strain_start)
            try:
                trial_mid = self._update_direct(strain_mid, committed_state)
            except (RuntimeError, ValueError, FloatingPointError):
                hi = mid
                continue
            if trial_mid.trial_state.regime == committed_state.regime:
                lo = mid
            else:
                hi = mid
                changed = trial_mid
        event_strain = strain_start + hi * (strain_target - strain_start)
        event = self._update_direct(event_strain, committed_state)
        event = self._attach_trial_strain(event, event_strain)
        if np.linalg.norm(strain_target - event_strain) <= path_tol * max(
            1.0, np.linalg.norm(strain_target - strain_start)
        ):
            return event
        return self._localized_path_update(
            event_strain, strain_target, event.trial_state, depth=depth + 1
        )

    def update(
        self, strain: FloatArray, committed_state: NguyenConcreteState | None = None
    ) -> MaterialResponse:
        if strain.shape != (2, 2) or not np.allclose(strain, strain.T, atol=1.0e-14):
            raise ValueError("strain must be a symmetric 2x2 tensor")
        state = committed_state or self.initial_state()
        strain_start = self._strain_from_state(state)
        return self._localized_path_update(strain_start, strain, state)

    def _update_direct(
        self, strain: FloatArray, committed_state: NguyenConcreteState | None = None
    ) -> MaterialResponse:
        p = self.params
        state = committed_state or self.initial_state()
        vals, Q = _principal_decomposition(strain)
        e1, e2 = float(vals[0]), float(vals[1])

        # Exact source branch selected by committed state, with source transitions on trial state.
        if state.regime == ConcreteRegime.UNDAMAGED:
            base = _uncracked_response(e1, e2, p, state)
            sig1p, sig2p = base.peak_stress
            eps1p, eps2p = base.peak_strain
            eps1u, eps2u = base.equivalent_strain

            if (sig1p > 0.0 and base.stress[0] >= 0.0 and e1 >= 0.0
                    and base.stress[0] >= sig1p * (1.0 - 1.0e-10)):
                eps_cr1 = max(sig1p / p.E0, np.finfo(float).eps)
                f_cr1 = sig1p
                new_state = NguyenConcreteState(
                    regime=ConcreteRegime.TENSION_COMPRESSION_CRACKED if e2 < 0.0 else ConcreteRegime.TENSION_TENSION_CRACKED,
                    eps_cr1=eps_cr1,
                    f_cr1=f_cr1,
                    eps_cr2=(p.eps_t0 if e2 >= p.eps_t0 else None),
                    f_cr2=(p.ft if e2 >= p.eps_t0 else None),
                    g_precrack=base.shear_secant,
                    gt_precrack=base.shear_tangent,
                )
                return self._update_direct(strain, new_state)

            # Appendix-B ``stmoduc`` switches to ``stmodcc`` only when the
            # minor equivalent uniaxial strain reaches its own peak:
            # ``eps2u/eps2p >= 1`` (compression-negative convention).
            if e1 < 0.0 and eps2u <= eps2p:
                new_state = NguyenConcreteState(
                    regime=ConcreteRegime.COMPRESSION_COMPRESSION_CRUSHED,
                    peak_stress1=sig1p,
                    peak_stress2=sig2p,
                    peak_strain1=eps1p,
                    peak_strain2=eps2p,
                )
                return self._update_direct(strain, new_state)

            stress, tangent = _principal_to_global(base.stress, base.tangent, Q)
            trial_state = NguyenConcreteState(
                regime=ConcreteRegime.UNDAMAGED,
                source_secant1=base.scalar_secant[0],
                source_secant2=base.scalar_secant[1],
                source_stress1=float(base.stress[0]),
                source_stress2=float(base.stress[1]),
            )
            return MaterialResponse(stress, tangent, trial_state, ConcreteRegime.UNDAMAGED.value)

        if state.regime == ConcreteRegime.TENSION_COMPRESSION_CRACKED:
            if e2 >= 0.0:
                # Appendix-B stab_conc calls stmodtt whenever the first crack flag is
                # set and the minor principal strain is non-negative.  The second
                # direction remains elastic until its own cracking threshold.
                new_state = NguyenConcreteState(
                    regime=ConcreteRegime.TENSION_TENSION_CRACKED,
                    eps_cr1=state.eps_cr1,
                    f_cr1=state.f_cr1,
                    eps_cr2=(p.eps_t0 if e2 >= p.eps_t0 else None),
                    f_cr2=(p.ft if e2 >= p.eps_t0 else None),
                    g_precrack=state.g_precrack,
                    gt_precrack=state.gt_precrack,
                )
                return self._update_direct(strain, new_state)
            eps_cr1 = state.eps_cr1 or p.eps_t0
            f_cr1 = state.f_cr1 or p.ft
            sig1, Et1 = tension_stiffening_stress_tangent(e1, eps_cr1, f_cr1, p)

            gamma_vc = min(1.0, 1.0 / (0.8 - 0.34 * e1 / p.eps_c0_signed))
            gamma = max(p.gamma1, gamma_vc)
            sig2p = max(gamma * p.fc_signed, p.fc_signed)
            eps2p = p.eps_c0_signed
            if e2 >= eps2p:
                r = e2 / eps2p
                sig2 = sig2p * (2.0 * r - r * r)
                Et2 = sig2p * (2.0 / eps2p - 2.0 * e2 / (eps2p * eps2p))
            else:
                sig2, Et2 = post_crushing_stress_tangent(e2, sig2p, eps2p, p.gamma2)
                new_state = NguyenConcreteState(
                    regime=ConcreteRegime.TENSION_COMPRESSION_CRUSHED,
                    eps_cr1=eps_cr1,
                    f_cr1=f_cr1,
                    g_precrack=state.g_precrack,
                    gt_precrack=state.gt_precrack,
                    peak_stress2=sig2p,
                    peak_strain2=eps2p,
                    eps1_at_crushing=e1,
                )
                beta = shear_retention(e1, eps_cr1, p)
                Gt = beta * (state.gt_precrack if state.gt_precrack is not None else p.E0/(2*(1+p.nu)))
                D = _source_matrix_cracked(Et1, Et2, Gt)
                stress, tangent = _principal_to_global(np.array([sig1, sig2, 0.0]), D, Q)
                return MaterialResponse(stress, tangent, new_state, ConcreteRegime.TENSION_COMPRESSION_CRUSHED.value)

            beta = shear_retention(e1, eps_cr1, p)
            Gt = beta * (state.gt_precrack if state.gt_precrack is not None else p.E0/(2*(1+p.nu)))
            D = _source_matrix_cracked(Et1, Et2, Gt)
            stress, tangent = _principal_to_global(np.array([sig1, sig2, 0.0]), D, Q)
            return MaterialResponse(stress, tangent, state, ConcreteRegime.TENSION_COMPRESSION_CRACKED.value)

        if state.regime == ConcreteRegime.TENSION_TENSION_CRACKED:
            if e2 < 0.0:
                # Source Appendix-B returns to stmodtc according to the current
                # principal-strain quadrant while retaining the first-crack data.
                new_state = NguyenConcreteState(
                    regime=ConcreteRegime.TENSION_COMPRESSION_CRACKED,
                    eps_cr1=state.eps_cr1,
                    f_cr1=state.f_cr1,
                    g_precrack=state.g_precrack,
                    gt_precrack=state.gt_precrack,
                )
                return self._update_direct(strain, new_state)
            eps_cr1 = state.eps_cr1 or p.eps_t0
            f_cr1 = state.f_cr1 or p.ft
            sig1, Et1 = tension_stiffening_stress_tangent(e1, eps_cr1, f_cr1, p)
            if state.eps_cr2 is None and e2 < p.eps_t0:
                sig2, Et2 = p.E0 * e2, p.E0
                eps_cr2, f_cr2 = None, None
            else:
                eps_cr2 = state.eps_cr2 or p.eps_t0
                f_cr2 = state.f_cr2 or p.ft
                sig2, Et2 = tension_stiffening_stress_tangent(e2, eps_cr2, f_cr2, p)
            Gt = 0.1 * (state.gt_precrack if state.gt_precrack is not None else p.E0/(2*(1+p.nu)))
            D = _source_matrix_cracked(Et1, Et2, Gt)
            stress, tangent = _principal_to_global(np.array([sig1, sig2, 0.0]), D, Q)
            new_state = NguyenConcreteState(
                regime=ConcreteRegime.TENSION_TENSION_CRACKED,
                eps_cr1=eps_cr1, f_cr1=f_cr1,
                eps_cr2=eps_cr2, f_cr2=f_cr2,
                g_precrack=state.g_precrack, gt_precrack=state.gt_precrack,
            )
            return MaterialResponse(stress, tangent, new_state, ConcreteRegime.TENSION_TENSION_CRACKED.value)

        if state.regime == ConcreteRegime.COMPRESSION_COMPRESSION_CRUSHED:
            if e1 >= 0.0:
                raise RuntimeError("Nguyen source CC branch requires biaxial compression")
            base = _cc_crushed_source(e1, e2, p, state)
            stress, tangent = _principal_to_global(base.stress, base.tangent, Q)
            new_state = NguyenConcreteState(
                regime=state.regime,
                peak_stress1=state.peak_stress1,
                peak_stress2=state.peak_stress2,
                peak_strain1=state.peak_strain1,
                peak_strain2=state.peak_strain2,
            )
            return MaterialResponse(
                stress, tangent, new_state,
                ConcreteRegime.COMPRESSION_COMPRESSION_CRUSHED.value,
            )

        if state.regime == ConcreteRegime.TENSION_COMPRESSION_CRUSHED:
            if e2 >= 0.0:
                raise RuntimeError("Nguyen source TCX branch requires minor principal compression")
            eps_cr1 = state.eps_cr1 or p.eps_t0
            f_cr1 = state.f_cr1 or p.ft
            sig1, Et1 = tension_stiffening_stress_tangent(e1, eps_cr1, f_cr1, p)
            sig2p = state.peak_stress2 if state.peak_stress2 is not None else p.fc_signed
            eps2p = state.peak_strain2 if state.peak_strain2 is not None else p.eps_c0_signed
            sig2, Et2 = post_crushing_stress_tangent(e2, sig2p, eps2p, p.gamma2)
            beta = shear_retention(e1, eps_cr1, p)
            Gt = beta * (state.gt_precrack if state.gt_precrack is not None else p.E0/(2*(1+p.nu)))
            D = _source_matrix_cracked(Et1, Et2, Gt)
            stress, tangent = _principal_to_global(np.array([sig1, sig2, 0.0]), D, Q)
            return MaterialResponse(stress, tangent, state, ConcreteRegime.TENSION_COMPRESSION_CRUSHED.value)

        raise RuntimeError(f"unsupported Nguyen source regime {state.regime}")

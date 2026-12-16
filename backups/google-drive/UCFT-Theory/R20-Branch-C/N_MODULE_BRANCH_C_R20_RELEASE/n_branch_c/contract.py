from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ImplementationStatus(str, Enum):
    R07_SOURCE_FOUNDATION = "R07_SOURCE_FOUNDATION"
    R08_SOURCE_MATERIAL_AND_LAYERS = "R08_SOURCE_MATERIAL_AND_LAYERS"
    R09_UNIFIED_ELEMENT = "R09_UNIFIED_ELEMENT"
    R10_GLOBAL_NEWTON = "R10_GLOBAL_NEWTON"
    FULL_BRANCH_C = "FULL_BRANCH_C"


@dataclass(frozen=True)
class ScopeContract:
    """Hard boundary for the N-Y project during the Swartz validation stage."""

    system_name: str = "N-Y"
    active_module: str = "N"
    active_branch: str = "Nguyen complete layered coupled Branch C"
    y_module_enabled: bool = False
    lfem_changes_physics: bool = False
    allow_branch_a_as_production: bool = False
    allow_branch_p_as_production: bool = False
    allow_new_material_theory: bool = False
    implementation_status: ImplementationStatus = ImplementationStatus.R10_GLOBAL_NEWTON

    def validate(self) -> None:
        if self.active_module != "N":
            raise ValueError("Swartz validation must use N module only.")
        if self.y_module_enabled:
            raise ValueError("Y module is excluded from Swartz RC panel validation.")
        if self.lfem_changes_physics:
            raise ValueError("LFEM may organize layers only; it may not redefine Branch C.")
        if self.allow_branch_a_as_production or self.allow_branch_p_as_production:
            raise ValueError("Branches A/P are degeneration checks, not the Branch-C production path.")
        if self.allow_new_material_theory:
            raise ValueError("Only Nguyen source material laws are allowed in this numericalization.")

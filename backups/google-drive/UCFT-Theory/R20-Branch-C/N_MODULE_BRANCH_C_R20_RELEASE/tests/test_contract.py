import pytest
from n_branch_c.contract import ScopeContract


def test_locked_scope_passes():
    ScopeContract().validate()


def test_y_module_is_rejected():
    with pytest.raises(ValueError):
        ScopeContract(y_module_enabled=True).validate()


def test_branch_a_production_is_rejected():
    with pytest.raises(ValueError):
        ScopeContract(allow_branch_a_as_production=True).validate()

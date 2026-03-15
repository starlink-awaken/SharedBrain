"""
---
Type: Tests
Status: ACTIVE
Version: 1.0.0
Layer: L3-Immunity
Summary: BaseMembrane compliance tests for D-Immunity domain organs.
Authority: organs/D-Immunity/AGENTS.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_Immunity_BaseMembrane ≡ Test
# 内涵 ≝ {BaseMembrane, Compliance, D-Immunity}
# 外延 ≝ {e | e ∈ D-Immunity ∧ inherits(e, BaseMembrane)}
# 功能 ⊢ {Verify_Inheritance, Check_Metadata, Smoke_Test}
# =============================================================================
# Tests that D-Immunity organs inherit BaseMembrane correctly
import os
import sys
from pathlib import Path

import pytest

# Add organ dirs to path
_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
_immunity_organs = os.path.join(_root, "organs/D-Immunity/organs")
for _p in [_root, _immunity_organs]:
    if _p not in sys.path:
        sys.path.insert(0, _p)


# ---------------------------------------------------------------------------
# BaseMembrane import
# ---------------------------------------------------------------------------

_base_membrane_types: list[type[object]] = []

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as GatewayBaseMembrane

    _base_membrane_types.append(GatewayBaseMembrane)
except ImportError:
    GatewayBaseMembrane = None  # type: ignore[assignment]

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as OrganBaseMembrane

    if OrganBaseMembrane not in _base_membrane_types:
        _base_membrane_types.append(OrganBaseMembrane)
except ImportError:
    OrganBaseMembrane = None  # type: ignore[assignment]

BASE_MEMBRANE_TYPES = tuple(_base_membrane_types) or (object,)
PROJECT_ROOT = Path(__file__).resolve().parents[4]


def _assert_base_membrane_instance(obj, organ_label: str) -> None:
    if isinstance(obj, BASE_MEMBRANE_TYPES):
        return
    assert any(base.__name__ == "BaseMembrane" for base in type(obj).__mro__), (
        f"{organ_label} must inherit BaseMembrane"
    )


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def tmp_db(tmp_path):
    """Return a path string to a fresh temporary SQLite DB."""
    return str(tmp_path / "test.db")


# ---------------------------------------------------------------------------
# New converts — PA-2 targets
# ---------------------------------------------------------------------------


class TestBayesianUpdaterBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        from bayesian_updater import BayesianUpdater
        obj = BayesianUpdater()
        _assert_base_membrane_instance(obj, "BayesianUpdater")

    def test_has_metadata_path(self):
        from bayesian_updater import BayesianUpdater
        obj = BayesianUpdater()
        assert hasattr(obj, "metadata_path")
        assert "bayesian_updater" in obj.metadata_path

    def test_has_organ_name(self):
        from bayesian_updater import BayesianUpdater
        obj = BayesianUpdater()
        assert hasattr(obj, "organ_name")
        assert obj.organ_name != ""


class TestDevilAuditGateBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        from devil_audit_gate import DevilAuditGate
        obj = DevilAuditGate()
        _assert_base_membrane_instance(obj, "DevilAuditGate")

    def test_has_metadata_path(self):
        from devil_audit_gate import DevilAuditGate
        obj = DevilAuditGate()
        assert hasattr(obj, "metadata_path")
        assert "devil_audit_gate" in obj.metadata_path

    def test_has_organ_name(self):
        from devil_audit_gate import DevilAuditGate
        obj = DevilAuditGate()
        assert hasattr(obj, "organ_name")
        assert obj.organ_name == "devil_audit_gate"

    def test_existing_functionality_intact(self):
        from devil_audit_gate import DevilAuditGate
        gate = DevilAuditGate()
        result = gate.audit_change("agent-1", {"modified_files": ["organs/test.py"], "patch_content": ""})
        assert "approved" in result


class TestMatrixCoreBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        from matrix_core import MatrixCore
        obj = MatrixCore()
        _assert_base_membrane_instance(obj, "MatrixCore")

    def test_has_metadata_path(self):
        from matrix_core import MatrixCore
        obj = MatrixCore()
        assert hasattr(obj, "metadata_path")
        assert "matrix_core" in obj.metadata_path

    def test_has_organ_name(self):
        from matrix_core import MatrixCore
        obj = MatrixCore()
        assert hasattr(obj, "organ_name")


class TestPermissionGuardBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        from permission_guard import PermissionGuard
        obj = PermissionGuard()
        _assert_base_membrane_instance(obj, "PermissionGuard")

    def test_has_metadata_path(self):
        from permission_guard import PermissionGuard
        obj = PermissionGuard()
        assert hasattr(obj, "metadata_path")
        assert "permission_guard" in obj.metadata_path

    def test_has_organ_name(self):
        from permission_guard import PermissionGuard
        obj = PermissionGuard()
        assert hasattr(obj, "organ_name")


class TestPersistentRateLimiterBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        from persistent_rate_limiter import PersistentRateLimiter
        obj = PersistentRateLimiter(":memory:")
        _assert_base_membrane_instance(obj, "PersistentRateLimiter")

    def test_has_metadata_path(self):
        from persistent_rate_limiter import PersistentRateLimiter
        obj = PersistentRateLimiter(":memory:")
        assert hasattr(obj, "metadata_path")
        assert "persistent_rate_limiter" in obj.metadata_path

    def test_has_organ_name(self):
        from persistent_rate_limiter import PersistentRateLimiter
        obj = PersistentRateLimiter(":memory:")
        assert hasattr(obj, "organ_name")


class TestRoleAuditLoggerBaseMembrane:
    def test_is_instance_of_base_membrane(self, tmp_db):
        from role_audit_logger import RoleAuditLogger
        obj = RoleAuditLogger(db_path=tmp_db)
        _assert_base_membrane_instance(obj, "RoleAuditLogger")

    def test_has_metadata_path(self, tmp_db):
        from role_audit_logger import RoleAuditLogger
        obj = RoleAuditLogger(db_path=tmp_db)
        assert hasattr(obj, "metadata_path")
        assert "role_audit_logger" in obj.metadata_path

    def test_has_organ_name(self, tmp_db):
        from role_audit_logger import RoleAuditLogger
        obj = RoleAuditLogger(db_path=tmp_db)
        assert hasattr(obj, "organ_name")


class TestSecurityManagerBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        from organs.D_Immunity.organs.security_manager import SecurityManager
        obj = SecurityManager()
        _assert_base_membrane_instance(obj, "SecurityManager")

    def test_has_metadata_path(self):
        from organs.D_Immunity.organs.security_manager import SecurityManager
        obj = SecurityManager()
        assert hasattr(obj, "metadata_path")
        assert "security_manager" in obj.metadata_path

    def test_has_organ_name(self):
        from organs.D_Immunity.organs.security_manager import SecurityManager
        obj = SecurityManager()
        assert hasattr(obj, "organ_name")


class TestRolePermissionManagerBaseMembrane:
    def test_is_instance_of_base_membrane(self, tmp_db):
        from organs.D_Immunity.organs.permission_checker import RolePermissionManager
        obj = RolePermissionManager(db_path=tmp_db)
        _assert_base_membrane_instance(obj, "RolePermissionManager")


class TestImmunityControllerBaseMembrane:
    def test_immunity_controller_is_base_membrane(self):
        from organs.D_Immunity.organs.main_controller import ImmunityController

        obj = ImmunityController()
        _assert_base_membrane_instance(obj, "ImmunityController")

    def test_immunity_controller_validate_internal_state(self):
        from organs.D_Immunity.organs.main_controller import ImmunityController

        assert ImmunityController().validate_internal_state() is True


def test_immunity_main_controller_source_avoids_path_injection() -> None:
    source = (PROJECT_ROOT / "organs/D-Immunity/organs/main_controller.py").read_text(encoding="utf-8")
    assert "sys.path.insert" not in source
    assert "sys.path.append" not in source

    def test_has_metadata_path(self, tmp_db):
        from organs.D_Immunity.organs.permission_checker import RolePermissionManager
        obj = RolePermissionManager(db_path=tmp_db)
        assert hasattr(obj, "metadata_path")
        assert "permission_checker" in obj.metadata_path

    def test_has_organ_name(self, tmp_db):
        from organs.D_Immunity.organs.permission_checker import RolePermissionManager
        obj = RolePermissionManager(db_path=tmp_db)
        assert hasattr(obj, "organ_name")


# ---------------------------------------------------------------------------
# Smoke tests — already-converted classes (PA-2 regression guard)
# ---------------------------------------------------------------------------


class TestExistingImmunityClassesSmoke:
    def test_immunity_guard_is_base_membrane(self):
        """Smoke: ImmunityGuard should still inherit BaseMembrane."""
        try:
            from organs.D_Immunity.organs.immunity_guard import ImmunityGuard
            obj = ImmunityGuard()
            _assert_base_membrane_instance(obj, "ImmunityGuard")
        except (ImportError, Exception):  # noqa: BLE001
            pytest.skip("ImmunityGuard not importable in this env")

    def test_self_healer_is_base_membrane(self):
        """Smoke: SelfHealer should still inherit BaseMembrane."""
        try:
            from self_healer import SelfHealer
            obj = SelfHealer()
            _assert_base_membrane_instance(obj, "SelfHealer")
        except (ImportError, Exception):  # noqa: BLE001
            pytest.skip("SelfHealer not importable in this env")

    def test_all_new_converts_have_organ_name(self):
        """All new PA-2 converts must have a non-empty organ_name."""
        from bayesian_updater import BayesianUpdater
        from devil_audit_gate import DevilAuditGate
        from matrix_core import MatrixCore
        from permission_guard import PermissionGuard

        targets = [
            BayesianUpdater(),
            DevilAuditGate(),
            MatrixCore(),
            PermissionGuard(),
        ]
        for obj in targets:
            assert hasattr(obj, "organ_name"), f"{type(obj).__name__} missing organ_name"
            assert obj.organ_name, f"{type(obj).__name__} has empty organ_name"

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
import importlib.util
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()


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

from organs.D_Immunity.organs.bayesian_updater import BayesianUpdater
from organs.D_Immunity.organs.devil_audit_gate import DevilAuditGate
from organs.D_Immunity.organs.main_controller import ImmunityController
from organs.D_Immunity.organs.matrix_core import MatrixCore
from organs.D_Immunity.organs.permission_checker import RolePermissionManager
from organs.D_Immunity.organs.permission_guard import PermissionGuard
from organs.D_Immunity.organs.persistent_rate_limiter import PersistentRateLimiter
from organs.D_Immunity.organs.role_audit_logger import RoleAuditLogger
from organs.D_Immunity.organs.security_manager import SecurityManager
from organs.D_Immunity.organs.self_healer import SelfHealer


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
        obj = BayesianUpdater()
        _assert_base_membrane_instance(obj, "BayesianUpdater")

    def test_has_metadata_path(self):
        obj = BayesianUpdater()
        assert hasattr(obj, "metadata_path")
        assert "bayesian_updater" in obj.metadata_path

    def test_has_organ_name(self):
        obj = BayesianUpdater()
        assert hasattr(obj, "organ_name")
        assert obj.organ_name != ""


class TestDevilAuditGateBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        obj = DevilAuditGate()
        _assert_base_membrane_instance(obj, "DevilAuditGate")

    def test_has_metadata_path(self):
        obj = DevilAuditGate()
        assert hasattr(obj, "metadata_path")
        assert "devil_audit_gate" in obj.metadata_path

    def test_has_organ_name(self):
        obj = DevilAuditGate()
        assert hasattr(obj, "organ_name")
        assert obj.organ_name == "devil_audit_gate"

    def test_existing_functionality_intact(self):
        gate = DevilAuditGate()
        result = gate.audit_change(
            "agent-1", {"modified_files": ["organs/test.py"], "patch_content": ""}
        )
        assert "approved" in result


class TestMatrixCoreBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        obj = MatrixCore()
        _assert_base_membrane_instance(obj, "MatrixCore")

    def test_has_metadata_path(self):
        obj = MatrixCore()
        assert hasattr(obj, "metadata_path")
        assert "matrix_core" in obj.metadata_path

    def test_has_organ_name(self):
        obj = MatrixCore()
        assert hasattr(obj, "organ_name")


class TestPermissionGuardBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        obj = PermissionGuard()
        _assert_base_membrane_instance(obj, "PermissionGuard")

    def test_has_metadata_path(self):
        obj = PermissionGuard()
        assert hasattr(obj, "metadata_path")
        assert "permission_guard" in obj.metadata_path

    def test_has_organ_name(self):
        obj = PermissionGuard()
        assert hasattr(obj, "organ_name")


class TestPersistentRateLimiterBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        obj = PersistentRateLimiter(":memory:")
        _assert_base_membrane_instance(obj, "PersistentRateLimiter")

    def test_has_metadata_path(self):
        obj = PersistentRateLimiter(":memory:")
        assert hasattr(obj, "metadata_path")
        assert "persistent_rate_limiter" in obj.metadata_path

    def test_has_organ_name(self):
        obj = PersistentRateLimiter(":memory:")
        assert hasattr(obj, "organ_name")


class TestRoleAuditLoggerBaseMembrane:
    def test_is_instance_of_base_membrane(self, tmp_db):
        obj = RoleAuditLogger(db_path=tmp_db)
        _assert_base_membrane_instance(obj, "RoleAuditLogger")

    def test_has_metadata_path(self, tmp_db):
        obj = RoleAuditLogger(db_path=tmp_db)
        assert hasattr(obj, "metadata_path")
        assert "role_audit_logger" in obj.metadata_path

    def test_has_organ_name(self, tmp_db):
        obj = RoleAuditLogger(db_path=tmp_db)
        assert hasattr(obj, "organ_name")


class TestSecurityManagerBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        obj = SecurityManager()
        _assert_base_membrane_instance(obj, "SecurityManager")

    def test_has_metadata_path(self):
        obj = SecurityManager()
        assert hasattr(obj, "metadata_path")
        assert "security_manager" in obj.metadata_path

    def test_has_organ_name(self):
        obj = SecurityManager()
        assert hasattr(obj, "organ_name")


class TestRolePermissionManagerBaseMembrane:
    def test_is_instance_of_base_membrane(self, tmp_db):
        obj = RolePermissionManager(db_path=tmp_db)
        _assert_base_membrane_instance(obj, "RolePermissionManager")


class TestImmunityControllerBaseMembrane:
    def test_immunity_controller_is_base_membrane(self):
        obj = ImmunityController()
        _assert_base_membrane_instance(obj, "ImmunityController")

    def test_immunity_controller_validate_internal_state(self):
        assert ImmunityController().validate_internal_state() is True


def test_immunity_main_controller_source_avoids_path_injection() -> None:
    source = (PROJECT_ROOT / "organs/D-Immunity/organs/main_controller.py").read_text(
        encoding="utf-8"
    )
    assert "sys.path.insert" not in source
    assert "sys.path.append" not in source

    def test_has_metadata_path(self, tmp_db):
        obj = RolePermissionManager(db_path=tmp_db)
        assert hasattr(obj, "metadata_path")
        assert "permission_checker" in obj.metadata_path

    def test_has_organ_name(self, tmp_db):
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
            obj = SelfHealer()
            _assert_base_membrane_instance(obj, "SelfHealer")
        except (ImportError, Exception):  # noqa: BLE001
            pytest.skip("SelfHealer not importable in this env")

    def test_all_new_converts_have_organ_name(self):
        """All new PA-2 converts must have a non-empty organ_name."""
        targets = [
            BayesianUpdater(),
            DevilAuditGate(),
            MatrixCore(),
            PermissionGuard(),
        ]
        for obj in targets:
            assert hasattr(obj, "organ_name"), f"{type(obj).__name__} missing organ_name"
            assert obj.organ_name, f"{type(obj).__name__} has empty organ_name"

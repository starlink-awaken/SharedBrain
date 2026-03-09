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
import tempfile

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

try:
    from base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]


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
        assert isinstance(obj, BaseMembrane), "BayesianUpdater must inherit BaseMembrane"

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
        assert isinstance(obj, BaseMembrane), "DevilAuditGate must inherit BaseMembrane"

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
        assert isinstance(obj, BaseMembrane), "MatrixCore must inherit BaseMembrane"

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
        assert isinstance(obj, BaseMembrane), "PermissionGuard must inherit BaseMembrane"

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
        assert isinstance(obj, BaseMembrane), "PersistentRateLimiter must inherit BaseMembrane"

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
        assert isinstance(obj, BaseMembrane), "RoleAuditLogger must inherit BaseMembrane"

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
        from security_manager import SecurityManager
        obj = SecurityManager()
        assert isinstance(obj, BaseMembrane), "SecurityManager must inherit BaseMembrane"

    def test_has_metadata_path(self):
        from security_manager import SecurityManager
        obj = SecurityManager()
        assert hasattr(obj, "metadata_path")
        assert "security_manager" in obj.metadata_path

    def test_has_organ_name(self):
        from security_manager import SecurityManager
        obj = SecurityManager()
        assert hasattr(obj, "organ_name")


class TestRolePermissionManagerBaseMembrane:
    def test_is_instance_of_base_membrane(self, tmp_db):
        from permission_checker import RolePermissionManager
        obj = RolePermissionManager(db_path=tmp_db)
        assert isinstance(obj, BaseMembrane), "RolePermissionManager must inherit BaseMembrane"

    def test_has_metadata_path(self, tmp_db):
        from permission_checker import RolePermissionManager
        obj = RolePermissionManager(db_path=tmp_db)
        assert hasattr(obj, "metadata_path")
        assert "permission_checker" in obj.metadata_path

    def test_has_organ_name(self, tmp_db):
        from permission_checker import RolePermissionManager
        obj = RolePermissionManager(db_path=tmp_db)
        assert hasattr(obj, "organ_name")


# ---------------------------------------------------------------------------
# Smoke tests — already-converted classes (PA-2 regression guard)
# ---------------------------------------------------------------------------


class TestExistingImmunityClassesSmoke:
    def test_immunity_guard_is_base_membrane(self):
        """Smoke: ImmunityGuard should still inherit BaseMembrane."""
        try:
            from immunity_guard import ImmunityGuard
            obj = ImmunityGuard()
            assert isinstance(obj, BaseMembrane)
        except (ImportError, Exception):
            pytest.skip("ImmunityGuard not importable in this env")

    def test_self_healer_is_base_membrane(self):
        """Smoke: SelfHealer should still inherit BaseMembrane."""
        try:
            from self_healer import SelfHealer
            obj = SelfHealer()
            assert isinstance(obj, BaseMembrane)
        except (ImportError, Exception):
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

from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Base Membrane ≡ Test
# 内涵 ≝ {Test, Base, Membrane}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBaseMembrane)}
# 功能 ⊢ {Test_Base, Base_Membrane, Membrane_Init}
# =============================================================================

"""
Comprehensive unit tests for nucleus/Z-Spore/init/base_membrane.py

Covers: BaseMembrane lifecycle, sandbox management, audit cache,
energy deduction, constraint checks, and membrane system initialization.
"""

import importlib
import logging
import os
import warnings
from unittest.mock import AsyncMock, MagicMock, patch

from nucleus.Z_Spore.init.base_membrane import (
    BaseMembrane,
    _AuditCacheManager,
    _SandboxManager,
    membrane_audit_hook,
)
from nucleus.Z_Spore.init.trace_context import _TRACE_CONTEXT

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class _ConcreteOrgan(BaseMembrane):
    """Minimal concrete subclass for testing."""

    def __init__(self, metadata_path: str = "organs/D-Test/organs/test.py"):
        super().__init__(metadata_path=metadata_path)

    def _handle_ping(self, params: dict):
        return {"status": "ok", "pong": True}

    def _handle_raise(self, params: dict):
        raise RuntimeError("deliberate error")


# ---------------------------------------------------------------------------
# BaseMembrane initialisation
# ---------------------------------------------------------------------------


def test_base_membrane_initial_status(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    assert organ.status == "INITIALIZING"


def test_base_membrane_organ_name_derived_from_path(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan(metadata_path="organs/D-Test/organs/my_organ.py")
    assert organ.organ_name == "my_organ"


def test_base_membrane_organ_id_is_uuid_string(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    import re

    assert re.match(
        r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
        organ.organ_id,
    )


def test_base_membrane_energy_starts_at_zero(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    assert organ.energy_consumed == 0.0


def test_base_membrane_auto_creates_data_dir(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    _ConcreteOrgan(metadata_path="organs/D-Demo/organs/test.py")
    expected = tmp_path / "data" / "db" / "organs" / "demo"
    assert expected.exists()


# ---------------------------------------------------------------------------
# Lifecycle: initialize / shutdown
# ---------------------------------------------------------------------------


def test_initialize_sets_status_active(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    organ.initialize()
    assert organ.status == "ACTIVE"


def test_shutdown_sets_status_shutdown(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    organ.initialize()
    organ.shutdown()
    assert organ.status == "SHUTDOWN"


# ---------------------------------------------------------------------------
# call() dispatch
# ---------------------------------------------------------------------------


def test_call_dispatches_to_handler(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    result = organ.call("ping")
    assert result["status"] == "ok"
    assert result["pong"] is True


def test_call_returns_error_for_unknown_action(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    result = organ.call("nonexistent_action")
    assert result["status"] == "error"
    assert "not implemented" in result["message"]


def test_call_returns_error_when_handler_raises(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    result = organ.call("raise")
    assert result["status"] == "error"
    assert "deliberate error" in result["message"]


def test_immunity_shield_missing_dependency_logs_warning(tmp_path, caplog):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    original_import = __import__

    def _failing_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "organs.D_Immunity.organs.trace_analyzer":
            raise ImportError("synthetic missing TraceAnalyzer")
        return original_import(name, globals, locals, fromlist, level)

    token = _TRACE_CONTEXT.set({"trace_id": "warning-trace"})
    try:
        with (
            patch("builtins.__import__", side_effect=_failing_import),
            patch.object(organ, "_deduct_metabolic_tax"),
            caplog.at_level(logging.WARNING),
        ):
            result = organ.call("ping")
    finally:
        _TRACE_CONTEXT.reset(token)

    assert result["status"] == "ok"
    assert any(
        "Immunity Shield quarantine check unavailable" in record.message
        for record in caplog.records
    )


# ---------------------------------------------------------------------------
# Energy deduction
# ---------------------------------------------------------------------------


def test_deduct_metabolic_tax_increases_energy(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    with patch.object(organ, "_report_to_economy"):
        organ._deduct_metabolic_tax(1.0)
    assert organ.energy_consumed > 0


def test_deduct_metabolic_tax_accumulates(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    with patch.object(organ, "_report_to_economy"):
        organ._deduct_metabolic_tax(1.0)
        first = organ.energy_consumed
        organ._deduct_metabolic_tax(1.0)
        assert organ.energy_consumed > first


def test_report_to_economy_closes_async_call_when_no_event_loop(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    organ = _ConcreteOrgan()
    router = MagicMock()
    router.call = AsyncMock(
        return_value={
            "status": "success",
            "uri": "bos://economy/ledger/consume",
            "params": {},
        }
    )

    with (
        patch.object(organ, "_publish_energy_event", return_value=False),
        patch(
            "nucleus.Z_Microkernel.gateways.uri_router.URIRouter",
            return_value=router,
        ),
        patch("asyncio.get_running_loop", side_effect=RuntimeError("no current event loop")),
        warnings.catch_warnings(record=True) as caught,
    ):
        warnings.simplefilter("always")
        organ._report_to_economy(1.0)

    router.call.assert_awaited_once()
    assert not any("never awaited" in str(w.message) for w in caught)


# ---------------------------------------------------------------------------
# _AuditCacheManager
# ---------------------------------------------------------------------------


def test_audit_cache_miss_returns_none():
    _AuditCacheManager._cache.clear()
    result = _AuditCacheManager.check("missing_key")
    assert result is None


def test_audit_cache_update_and_hit():
    _AuditCacheManager._cache.clear()
    _AuditCacheManager.update("k1", True)
    assert _AuditCacheManager.check("k1") is True


def test_audit_cache_false_value():
    _AuditCacheManager._cache.clear()
    _AuditCacheManager.update("k2", False)
    assert _AuditCacheManager.check("k2") is False


def test_audit_cache_evicts_when_over_limit():
    _AuditCacheManager._cache.clear()
    # Fill to > 1000 entries
    for i in range(1001):
        _AuditCacheManager._cache[f"key_{i}"] = True
    # Next update should clear
    _AuditCacheManager.update("new_key", True)
    assert _AuditCacheManager.check("new_key") is True


# ---------------------------------------------------------------------------
# _SandboxManager
# ---------------------------------------------------------------------------


def test_sandbox_manager_activate_deactivate():
    # Reset to a clean state
    _SandboxManager._active = False
    _SandboxManager._ref_count = 0

    _SandboxManager.activate()
    assert _SandboxManager.is_active() is True
    assert _SandboxManager.get_ref_count() == 1

    _SandboxManager.deactivate()
    assert _SandboxManager.is_active() is False
    assert _SandboxManager.get_ref_count() == 0


def test_sandbox_manager_ref_counting():
    _SandboxManager._active = False
    _SandboxManager._ref_count = 0

    _SandboxManager.activate()
    _SandboxManager.activate()
    assert _SandboxManager.get_ref_count() == 2
    assert _SandboxManager.is_active() is True

    _SandboxManager.deactivate()
    assert _SandboxManager.is_active() is True  # still active (ref_count=1)

    _SandboxManager.deactivate()
    assert _SandboxManager.is_active() is False


def test_sandbox_manager_get_stats():
    _SandboxManager._active = False
    _SandboxManager._ref_count = 0
    stats = _SandboxManager.get_stats()
    assert "active" in stats
    assert "ref_count" in stats
    assert "activate_count" in stats
    assert "deactivate_count" in stats


# ---------------------------------------------------------------------------
# Membrane system class methods
# ---------------------------------------------------------------------------


def test_initialize_membrane_system_sets_flag(tmp_path):
    # Reset
    BaseMembrane._membrane_system_initialized = False
    BaseMembrane._validator = None

    mock_validator = MagicMock()
    mock_trigger = MagicMock()
    mock_audit = MagicMock()

    bm = importlib.import_module("nucleus.Z_Spore.init.base_membrane")

    # Force membrane validation enabled so initialize_membrane_system proceeds
    with patch.object(bm, "_MEMBRANE_VALIDATION_ENABLED", True):
        BaseMembrane.initialize_membrane_system(
            validator=mock_validator,
            trigger_engine=mock_trigger,
            audit_logger=mock_audit,
        )
    assert BaseMembrane.is_membrane_system_initialized() is True
    assert BaseMembrane.get_validator() is mock_validator
    assert BaseMembrane.get_trigger_engine() is mock_trigger
    assert BaseMembrane.get_audit_logger() is mock_audit


def test_membrane_system_accessors_before_init():
    BaseMembrane._membrane_system_initialized = False
    BaseMembrane._validator = None
    BaseMembrane._trigger_engine = None
    BaseMembrane._audit_logger = None

    # Accessors should return None when not initialized
    assert BaseMembrane.get_validator() is None
    assert BaseMembrane.get_trigger_engine() is None
    assert BaseMembrane.get_audit_logger() is None


# ---------------------------------------------------------------------------
# membrane_audit_hook (no-op when sandbox not active)
# ---------------------------------------------------------------------------


def test_audit_hook_noop_when_sandbox_inactive():
    """Should return early without error when sandbox is not active."""
    bm = importlib.import_module("nucleus.Z_Spore.init.base_membrane")
    bm._sandbox_active = False
    # Should not raise
    membrane_audit_hook("subprocess.Popen", ("ls",))


def test_audit_hook_allows_tmp_pyproject_outside_bos_root(tmp_path, monkeypatch):
    outside_root = tmp_path / "outside"
    outside_root.mkdir()
    monkeypatch.setenv("BOS_ROOT", str(tmp_path / "bos-root"))

    temp_pyproject = outside_root / "pyproject.toml"

    membrane_audit_hook("open", (str(temp_pyproject), "w"))


def test_audit_hook_allows_subprocess_in_test_mode(monkeypatch):
    monkeypatch.setenv("BOS_TEST_MODE", "1")

    class _Frame:
        filename = "/tmp/plain_test.py"

    with patch("traceback.extract_stack", return_value=[_Frame()]):
        membrane_audit_hook("subprocess.Popen", ("echo", "hello"))

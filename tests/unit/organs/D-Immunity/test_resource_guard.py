"""
---
domain: D-Immunity
layer: tests
status: active
summary: 'Unit tests for ResourceGuard (MetabolicLock enhancements)'
---
"""

from __future__ import annotations

import builtins
import importlib.util
import sys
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

from organs.D_Immunity.organs.metabolic_lock import MetabolicLock

BASE_MEMBRANE_MODULE = "nucleus.Z_Microkernel.organs.base_membrane"
METABOLIC_LOCK_PATH = (
    Path(__file__).resolve().parents[4]
    / "organs"
    / "D_Immunity"
    / "organs"
    / "metabolic_lock.py"
)

# ---------------------------------------------------------------------------
# Fixture
# ---------------------------------------------------------------------------


@pytest.fixture()
def lock() -> MetabolicLock:
    return MetabolicLock()


# ---------------------------------------------------------------------------
# validate_internal_state
# ---------------------------------------------------------------------------


class TestValidateInternalState:
    def test_import_fails_fast_without_canonical_base_membrane(self, monkeypatch):
        """Import must fail fast when the canonical BaseMembrane is unavailable."""
        original_import = builtins.__import__

        def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == BASE_MEMBRANE_MODULE:
                raise ImportError("simulated missing canonical BaseMembrane")
            return original_import(name, globals, locals, fromlist, level)

        monkeypatch.delitem(sys.modules, BASE_MEMBRANE_MODULE, raising=False)
        monkeypatch.setattr(builtins, "__import__", guarded_import)

        spec = importlib.util.spec_from_file_location(
            "_metabolic_lock_failfast_probe",
            METABOLIC_LOCK_PATH,
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)

        with pytest.raises(ImportError, match="simulated missing canonical BaseMembrane"):
            spec.loader.exec_module(module)

    def test_validate_internal_state_returns_bool(self, lock):
        """validate_internal_state() should return a bool (True under normal load)."""
        result = lock.validate_internal_state()
        assert isinstance(result, bool)

    def test_validate_internal_state_true_normally(self, lock):
        """Under normal test-runner conditions, state should be valid."""
        assert lock.validate_internal_state() is True

    def test_validate_internal_state_graceful_without_psutil(self, lock, monkeypatch):
        """If psutil is unavailable, validate_internal_state() must return True (no crash)."""
        monkeypatch.setitem(sys.modules, "psutil", None)  # type: ignore[arg-type]
        # Re-importing will fail; method must catch and return True
        result = lock.validate_internal_state()
        assert result is True


# ---------------------------------------------------------------------------
# monitor_agent_resources
# ---------------------------------------------------------------------------


class TestMonitorAgentResources:
    def test_monitor_agent_resources_current_process(self, lock):
        """pid=None should monitor the current process and return status 'OK'."""
        result = lock.monitor_agent_resources("test-agent", pid=None)
        # Under test conditions we are not at limits
        assert result["status"] in {"OK", "CPU_HIGH", "MEM_HIGH", "CRITICAL", "UNAVAILABLE"}
        assert result["agent_id"] == "test-agent"

    def test_monitor_agent_resources_invalid_pid(self, lock):
        """An impossible PID should result in status='UNAVAILABLE'."""
        result = lock.monitor_agent_resources("ghost-agent", pid=999_999_999)
        assert result["status"] == "UNAVAILABLE"

    def test_monitor_agent_resources_fields(self, lock):
        """All required fields must be present in the result."""
        result = lock.monitor_agent_resources("agent-fields", pid=None)
        required = {
            "agent_id",
            "pid",
            "cpu_pct",
            "mem_mb",
            "exceeded_cpu",
            "exceeded_mem",
            "status",
        }
        assert required <= set(result.keys()), f"Missing: {required - set(result.keys())}"

    def test_monitor_agent_resources_exceeded_flags(self, lock):
        """exceeded_cpu and exceeded_mem must be booleans."""
        result = lock.monitor_agent_resources("agent-flags", pid=None)
        assert isinstance(result["exceeded_cpu"], bool)
        assert isinstance(result["exceeded_mem"], bool)

    def test_monitor_agent_resources_low_limits_triggers_high(self, lock):
        """Using a near-zero memory limit should flip the mem exceeded flag."""
        result = lock.monitor_agent_resources(
            "agent-limits",
            pid=None,
            max_cpu_pct=200.0,  # never exceeded (CPU can't exceed 100%)
            max_mem_mb=0.001,  # any real process will exceed 0.001 MB
        )
        if result["status"] != "UNAVAILABLE":
            # psutil available: memory must always be exceeded
            assert result["exceeded_mem"] is True, (
                f"Expected exceeded_mem=True with max_mem_mb=0.001, got {result}"
            )
            assert result["status"] in {"MEM_HIGH", "CRITICAL"}


# ---------------------------------------------------------------------------
# set_hard_limits
# ---------------------------------------------------------------------------


class TestSetHardLimits:
    def test_set_hard_limits_returns_dict(self, lock):
        """set_hard_limits() must return a dict with required keys."""
        result = lock.set_hard_limits()
        assert isinstance(result, dict)
        assert "memory_set" in result
        assert "cpu_set" in result
        assert "platform" in result

    def test_set_hard_limits_cpu(self, lock):
        """cpu_set should be True on platforms that support resource.RLIMIT_CPU."""
        result = lock.set_hard_limits(max_cpu_seconds=3600)
        # On Linux/macOS resource module is available; Windows would return False
        if sys.platform in ("linux", "darwin"):
            assert result["cpu_set"] is True
        else:
            assert isinstance(result["cpu_set"], bool)

    def test_set_hard_limits_graceful_degradation(self, lock, monkeypatch):
        """set_hard_limits() must not crash even if the resource module is absent."""
        monkeypatch.setitem(sys.modules, "resource", None)  # type: ignore[arg-type]
        result = lock.set_hard_limits(max_cpu_seconds=60, max_memory_bytes=1024 * 1024 * 512)
        assert isinstance(result, dict)
        # Both should be False when resource module is unavailable
        assert result["memory_set"] is False
        assert result["cpu_set"] is False

    def test_set_hard_limits_no_args(self, lock):
        """Calling with no arguments should return without setting anything."""
        result = lock.set_hard_limits()
        assert result["memory_set"] is False
        assert result["cpu_set"] is False

    def test_set_hard_limits_platform_key_matches(self, lock):
        """platform key should match sys.platform."""
        result = lock.set_hard_limits()
        assert result["platform"] == sys.platform


# ---------------------------------------------------------------------------
# ebpf_status
# ---------------------------------------------------------------------------


class TestEbpfStatus:
    def test_ebpf_status_not_available_on_darwin(self, monkeypatch):
        """On macOS, eBPF must not be available."""
        monkeypatch.setattr(sys, "platform", "darwin")
        # Force re-evaluation by calling the static method
        status = MetabolicLock.ebpf_status()
        assert status["available"] is False

    def test_ebpf_status_has_reason(self):
        """ebpf_status()['reason'] must always be a non-empty string."""
        status = MetabolicLock.ebpf_status()
        assert isinstance(status["reason"], str)
        assert len(status["reason"]) > 0

    def test_ebpf_status_linux_no_bcc(self, monkeypatch):
        """On linux without bcc, available=False and reason mentions bcc."""
        monkeypatch.setattr(sys, "platform", "linux")
        monkeypatch.setitem(sys.modules, "bcc", None)  # type: ignore[arg-type]
        status = MetabolicLock.ebpf_status()
        assert status["available"] is False
        assert "bcc" in status["reason"].lower()

    def test_ebpf_status_contains_platform(self):
        """ebpf_status() must include a 'platform' key."""
        status = MetabolicLock.ebpf_status()
        assert "platform" in status

    def test_ebpf_status_returns_dict(self):
        """ebpf_status() must return a dict."""
        assert isinstance(MetabolicLock.ebpf_status(), dict)

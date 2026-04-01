"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: D-Economy
Summary: Quality-uplift tests for EconomicGovernor — observability, health_check,
         describe, heartbeat, accept, metrics tracking, sqlite3 fix, and contract
         adherence. Target: raise M10-Economy to ≥4.8/5.0 quality.
Tags:
- economy
- governor
- quality
- observability
- tdd
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

import importlib.util

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Economic Governor Quality ≡ Test
# 内涵 ≝ {Test, Economic, Governor, Quality}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestEconomicGovernorQuality)}
# 功能 ⊢ {Test_Economic, Economic_Governor, Governor_Init}
# =============================================================================
import threading
import time
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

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

import organs.D_Economy.organs.economic_governor as economic_governor_module
from organs.D_Economy.organs.economic_governor import (
    CONSERVATION_RATIO_MAX,
    EconomicGovernor,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


@pytest.fixture
def gov() -> EconomicGovernor:
    """Fresh EconomicGovernor per test (no live DB needed)."""
    with patch.object(economic_governor_module, "_ledger", None):
        g = EconomicGovernor.__new__(EconomicGovernor)
        g._lock = threading.Lock()
        g._warnings_issued = 0
        g._metrics = {
            "operations": 0,
            "errors": 0,
            "last_ts": 0.0,
            "conservation_checks": 0,
            "conservation_breaches": 0,
        }
        return g


# ---------------------------------------------------------------------------
# 1. Observability: _metrics initial state
# ---------------------------------------------------------------------------


class TestMetricsInitialState:
    """_metrics dict is populated on creation."""

    def test_metrics_dict_exists(self, gov):
        assert hasattr(gov, "_metrics"), "_metrics attribute must exist"
        assert isinstance(gov._metrics, dict)

    def test_metrics_keys_present(self, gov):
        for key in (
            "operations",
            "errors",
            "last_ts",
            "conservation_checks",
            "conservation_breaches",
        ):
            assert key in gov._metrics, f"Expected key '{key}' in _metrics"

    def test_metrics_initial_values(self, gov):
        assert gov._metrics["operations"] == 0
        assert gov._metrics["errors"] == 0
        assert gov._metrics["conservation_checks"] == 0
        assert gov._metrics["conservation_breaches"] == 0
        assert gov._metrics["last_ts"] == 0.0


# ---------------------------------------------------------------------------
# 2. check_conservation increments metrics
# ---------------------------------------------------------------------------


class TestCheckConservationMetrics:
    """check_conservation correctly increments metrics counters."""

    def test_conservation_check_increments_operations(self, gov):
        before = gov._metrics["operations"]
        gov.check_conservation(10.0, 100.0)
        assert gov._metrics["operations"] > before

    def test_conservation_check_increments_conservation_checks(self, gov):
        before = gov._metrics["conservation_checks"]
        gov.check_conservation(10.0, 100.0)
        assert gov._metrics["conservation_checks"] == before + 1

    def test_conservation_breach_increments_breach_counter(self, gov):
        before = gov._metrics["conservation_breaches"]
        # ratio = 0.8 > 0.70 ceiling → breach
        gov.check_conservation(80.0, 100.0)
        assert gov._metrics["conservation_breaches"] == before + 1

    def test_conservation_no_breach_does_not_increment_breaches(self, gov):
        before = gov._metrics["conservation_breaches"]
        # ratio = 0.5 < 0.70 → safe
        gov.check_conservation(50.0, 100.0)
        assert gov._metrics["conservation_breaches"] == before

    def test_conservation_check_updates_last_ts(self, gov):
        before_ts = time.time()
        gov.check_conservation(10.0, 100.0)
        assert gov._metrics["last_ts"] >= before_ts

    def test_zero_eu_is_trivially_conserved(self, gov):
        """Zero EU consumed = no ratio to violate."""
        assert gov.check_conservation(0.0, 0.0) is True
        assert gov.check_conservation(999.0, 0.0) is True


# ---------------------------------------------------------------------------
# 3. health_check()
# ---------------------------------------------------------------------------


class TestHealthCheck:
    """health_check() returns a valid, structured dict."""

    def test_health_check_returns_dict(self, gov):
        result = gov.health_check()
        assert isinstance(result, dict)

    def test_health_check_required_keys(self, gov):
        result = gov.health_check()
        for key in ("status", "ledger_available", "warnings_issued", "metrics", "bos_uri"):
            assert key in result, f"Missing key '{key}' in health_check result"

    def test_health_check_status_values(self, gov):
        result = gov.health_check()
        assert result["status"] in ("healthy", "degraded")

    def test_health_check_bos_uri(self, gov):
        result = gov.health_check()
        assert result["bos_uri"].startswith("bos://")

    def test_health_check_degraded_when_no_ledger(self, monkeypatch):
        """Without a ledger, status should be degraded."""
        monkeypatch.setattr(economic_governor_module, "_ledger", None)
        g = EconomicGovernor.__new__(EconomicGovernor)
        g._lock = threading.Lock()
        g._warnings_issued = 0
        g._metrics = {
            "operations": 0,
            "errors": 0,
            "last_ts": 0.0,
            "conservation_checks": 0,
            "conservation_breaches": 0,
        }
        result = g.health_check()
        assert result["ledger_available"] is False
        assert result["status"] == "degraded"

    def test_health_check_warnings_count(self, gov):
        # Cause a breach
        gov.check_conservation(80.0, 100.0)
        result = gov.health_check()
        assert result["warnings_issued"] == 1

    def test_health_check_metrics_embedded(self, gov):
        gov.check_conservation(10.0, 100.0)
        result = gov.health_check()
        assert result["metrics"]["conservation_checks"] >= 1

    def test_health_check_conservation_ratio_present(self, gov):
        result = gov.health_check()
        assert result["conservation_ratio_max"] == CONSERVATION_RATIO_MAX


# ---------------------------------------------------------------------------
# 4. describe()
# ---------------------------------------------------------------------------


class TestDescribe:
    """describe() exposes correct identity and capabilities."""

    def test_describe_returns_dict(self, gov):
        result = gov.describe()
        assert isinstance(result, dict)

    def test_describe_name(self, gov):
        result = gov.describe()
        assert result["name"] == "EconomicGovernor"

    def test_describe_bos_uri(self, gov):
        result = gov.describe()
        assert result["bos_uri"] == "bos://D-Economy/governor"

    def test_describe_capabilities_list(self, gov):
        result = gov.describe()
        assert isinstance(result["capabilities"], list)
        assert len(result["capabilities"]) > 0

    def test_describe_version(self, gov):
        result = gov.describe()
        assert "version" in result and result["version"]

    def test_describe_layer(self, gov):
        result = gov.describe()
        assert result["layer"] == "D-Economy"


# ---------------------------------------------------------------------------
# 5. heartbeat()
# ---------------------------------------------------------------------------


class TestHeartbeat:
    """heartbeat() returns liveness dict."""

    def test_heartbeat_alive(self, gov):
        result = gov.heartbeat()
        assert result["alive"] is True

    def test_heartbeat_has_metrics(self, gov):
        result = gov.heartbeat()
        assert "metrics" in result and isinstance(result["metrics"], dict)

    def test_heartbeat_bos_uri(self, gov):
        result = gov.heartbeat()
        assert result["bos_uri"].startswith("bos://")

    def test_heartbeat_domain(self, gov):
        result = gov.heartbeat()
        assert result["domain"] == "D-Economy"


# ---------------------------------------------------------------------------
# 6. accept()
# ---------------------------------------------------------------------------


class TestAccept:
    """accept() routes particles to correct handlers."""

    def test_accept_conservation_check_ok(self, gov):
        particle = {
            "action": "economy.conservation.check",
            "session_nectar": 10.0,
            "session_eu": 100.0,
        }
        result = gov.accept(particle)
        assert result["status"] == "ok"
        assert "conserved" in result
        assert result["conserved"] is True

    def test_accept_conservation_check_breach(self, gov):
        particle = {
            "action": "economy.conservation.check",
            "session_nectar": 80.0,
            "session_eu": 100.0,
        }
        result = gov.accept(particle)
        assert result["status"] == "ok"
        assert result["conserved"] is False

    def test_accept_health_check_action(self, gov):
        particle = {"action": "economy.health_check"}
        result = gov.accept(particle)
        assert result["status"] == "ok"
        assert "health" in result
        assert "ledger_available" in result["health"]

    def test_accept_unknown_action_raises_value_error(self, gov):
        with pytest.raises(ValueError, match="unknown action"):
            gov.accept({"action": "nonsense.action"})

    def test_accept_non_dict_raises_value_error(self, gov):
        with pytest.raises(ValueError):
            gov.accept("not_a_dict")  # type: ignore[arg-type]

    def test_accept_increments_operations(self, gov):
        before = gov._metrics["operations"]
        gov.accept({"action": "economy.health_check"})
        assert gov._metrics["operations"] > before

    def test_accept_increments_errors_on_unknown_action(self, gov):
        before = gov._metrics["errors"]
        with pytest.raises(ValueError):
            gov.accept({"action": "bad.action"})
        assert gov._metrics["errors"] == before + 1

    def test_accept_balance_get_returns_balance_structure(self, gov):
        particle = {"action": "economy.balance.get"}
        result = gov.accept(particle)
        # The balance fields come from get_system_balance
        assert result["status"] == "ok"
        assert "total_eu" in result


# ---------------------------------------------------------------------------
# 7. Thread safety
# ---------------------------------------------------------------------------


class TestThreadSafety:
    """Governor metrics remain consistent under concurrent calls."""

    def test_concurrent_conservation_checks(self, gov):
        n = 20
        errors = []

        def do_check():
            try:
                gov.check_conservation(10.0, 100.0)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=do_check) for _ in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert not errors, f"Thread errors: {errors}"
        assert gov._metrics["conservation_checks"] == n

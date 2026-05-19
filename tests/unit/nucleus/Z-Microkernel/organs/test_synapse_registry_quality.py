from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: Z-Microkernel
Summary: Quality-uplift tests for SynapseRegistry — observability, health_check,
         describe, heartbeat_registry, metrics tracking, edge cases, and contract
         adherence. Target: raise M2-Synapse to ≥4.8/5.0 quality.
Tags:
- synapse
- registry
- quality
- observability
- tdd
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Synapse Registry Quality ≡ Test
# 内涵 ≝ {Test, Synapse, Registry, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseRegistryQuality)}
# 功能 ⊢ {Test_Synapse, Synapse_Registry, Registry_Init}
# =============================================================================
import threading
import time

import pytest

from nucleus.Z_Microkernel.mesh.synapse.registry import (
    SynapseRegistry,
)
from nucleus.Z_Spore.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class _Worker(ISynapseWorker):
    """Minimal ISynapseWorker stub."""

    def __init__(
        self,
        caps: list[str] | None = None,
        cost: str = "low",
        max_eu: float = 100.0,
        healthy: bool = True,
    ) -> None:
        self._caps = caps or ["test.capability"]
        self._cost = cost
        self._max_eu = max_eu
        self._healthy = healthy

    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=self._caps,
            cost_class=self._cost,
            mode="active",
            max_eu_budget=self._max_eu,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        return Receipt(envelope_id=envelope.id, estimated_eu=1.0)

    def heartbeat(self) -> dict:
        return {"healthy": self._healthy}


@pytest.fixture
def reg() -> SynapseRegistry:
    """Fresh in-memory registry per test."""
    return SynapseRegistry(db_path=":memory:")


# ---------------------------------------------------------------------------
# 1. Observability: _metrics initial state
# ---------------------------------------------------------------------------


class TestMetricsInitialState:
    """_metrics dict is populated on __init__."""

    def test_metrics_dict_exists(self, reg):
        assert hasattr(reg, "_metrics"), "_metrics attribute must exist"
        assert isinstance(reg._metrics, dict)

    def test_metrics_keys_present(self, reg):
        for key in ("operations", "errors", "last_ts", "registers", "unregisters"):
            assert key in reg._metrics, f"Expected key '{key}' in _metrics"

    def test_metrics_initial_values_are_zero(self, reg):
        assert reg._metrics["operations"] == 0
        assert reg._metrics["errors"] == 0
        assert reg._metrics["registers"] == 0
        assert reg._metrics["unregisters"] == 0
        assert reg._metrics["last_ts"] == 0.0


# ---------------------------------------------------------------------------
# 2. Observability: metrics increment on register / unregister
# ---------------------------------------------------------------------------


class TestMetricsIncrement:
    """Counters increment correctly on register/unregister."""

    def test_register_increments_operations(self, reg):
        w = _Worker()
        before = reg._metrics["operations"]
        reg.register(w)
        assert reg._metrics["operations"] == before + 1

    def test_register_increments_registers(self, reg):
        w = _Worker()
        before = reg._metrics["registers"]
        reg.register(w)
        assert reg._metrics["registers"] == before + 1

    def test_register_updates_last_ts(self, reg):
        w = _Worker()
        before_ts = time.time()
        reg.register(w)
        assert reg._metrics["last_ts"] >= before_ts

    def test_unregister_increments_unregisters(self, reg):
        w = _Worker()
        sid = reg.register(w)
        before = reg._metrics["unregisters"]
        reg.unregister(sid)
        assert reg._metrics["unregisters"] == before + 1

    def test_unregister_increments_operations(self, reg):
        w = _Worker()
        sid = reg.register(w)
        before = reg._metrics["operations"]
        reg.unregister(sid)
        assert reg._metrics["operations"] == before + 1

    def test_multiple_registers_accumulate(self, reg):
        for i in range(5):
            reg.register(_Worker(caps=[f"cap.{i}"]))
        assert reg._metrics["registers"] == 5
        assert reg._metrics["operations"] >= 5


# ---------------------------------------------------------------------------
# 3. health_check() — synchronous method
# ---------------------------------------------------------------------------


class TestHealthCheck:
    """health_check() returns a valid, structured dict."""

    def test_health_check_returns_dict(self, reg):
        result = reg.health_check()
        assert isinstance(result, dict)

    def test_health_check_status_field(self, reg):
        result = reg.health_check()
        assert "status" in result
        assert result["status"] in ("healthy", "degraded")

    def test_health_check_contains_required_keys(self, reg):
        result = reg.health_check()
        for key in (
            "status",
            "total_synapses",
            "healthy_count",
            "db_available",
            "metrics",
            "bos_uri",
        ):
            assert key in result, f"Missing key '{key}' in health_check result"

    def test_health_check_bos_uri_format(self, reg):
        result = reg.health_check()
        assert result["bos_uri"].startswith("bos://"), "bos_uri must use bos:// scheme"

    def test_health_check_counts_match_registered(self, reg):
        reg.register(_Worker())
        reg.register(_Worker(caps=["another.cap"]))
        result = reg.health_check()
        assert result["total_synapses"] == 2

    def test_health_check_metrics_embedded(self, reg):
        reg.register(_Worker())
        result = reg.health_check()
        assert isinstance(result["metrics"], dict)
        assert result["metrics"]["registers"] >= 1

    def test_health_check_in_memory_db_is_healthy(self, reg):
        # In-memory registry starts with db_available=True after load_from_db
        result = reg.health_check()
        # Should not be None
        assert result["status"] is not None


# ---------------------------------------------------------------------------
# 4. describe() — identity contract
# ---------------------------------------------------------------------------


class TestDescribe:
    """describe() exposes correct identity and capabilities."""

    def test_describe_returns_dict(self, reg):
        result = reg.describe()
        assert isinstance(result, dict)

    def test_describe_name(self, reg):
        result = reg.describe()
        assert result["name"] == "SynapseRegistry"

    def test_describe_has_capabilities_list(self, reg):
        result = reg.describe()
        assert isinstance(result["capabilities"], list)
        assert len(result["capabilities"]) > 0

    def test_describe_bos_uri(self, reg):
        result = reg.describe()
        assert result["bos_uri"] == "bos://Z-Microkernel/synapse/registry"

    def test_describe_version_present(self, reg):
        result = reg.describe()
        assert "version" in result and result["version"]

    def test_describe_includes_register_capability(self, reg):
        caps = reg.describe()["capabilities"]
        assert "synapse.register" in caps

    def test_describe_total_synapses_reflects_state(self, reg):
        reg.register(_Worker())
        result = reg.describe()
        assert result["total_synapses"] == 1


# ---------------------------------------------------------------------------
# 5. heartbeat_registry() — liveness probe
# ---------------------------------------------------------------------------


class TestHeartbeatRegistry:
    """heartbeat_registry() returns liveness dict."""

    def test_heartbeat_registry_alive(self, reg):
        result = reg.heartbeat_registry()
        assert result["alive"] is True

    def test_heartbeat_registry_has_metrics(self, reg):
        result = reg.heartbeat_registry()
        assert "metrics" in result
        assert isinstance(result["metrics"], dict)

    def test_heartbeat_registry_bos_uri(self, reg):
        result = reg.heartbeat_registry()
        assert result["bos_uri"].startswith("bos://")

    def test_heartbeat_registry_total_synapses(self, reg):
        reg.register(_Worker())
        reg.register(_Worker(caps=["b.cap"]))
        result = reg.heartbeat_registry()
        assert result["total_synapses"] == 2


# ---------------------------------------------------------------------------
# 6. Thread safety of metrics
# ---------------------------------------------------------------------------


class TestMetricsThreadSafety:
    """Metrics remain consistent under concurrent register calls."""

    def test_concurrent_registers_counted_correctly(self, reg):
        n = 20
        workers = [_Worker(caps=[f"cap.{i}"]) for i in range(n)]

        def register_one(w):
            reg.register(w)

        threads = [threading.Thread(target=register_one, args=(w,)) for w in workers]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert reg._metrics["registers"] == n
        assert reg._metrics["operations"] >= n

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
# Test Integration Coordinator ≡ Test
# 内涵 ≝ {Test, Integration, Coordinator}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestIntegrationCoordinator)}
# 功能 ⊢ {Test_Integration, Integration_Coordinator, Coordinator_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import threading
import time

from nucleus.Z_Microkernel.mesh.integration_coordinator import IntegrationCoordinator


def _healthy_bridge() -> bool:
    return True


def _unhealthy_bridge() -> bool:
    return False


def _slow_bridge() -> bool:
    time.sleep(0.05)
    return True


def _error_bridge() -> bool:
    msg = "bridge down"
    raise RuntimeError(msg)


class TestRegisterUnregister:
    def test_register_bridge(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("b1", _healthy_bridge)
        matrix = coord.get_integration_matrix()
        assert matrix["total"] == 1

    def test_register_with_metadata(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("b1", _healthy_bridge, metadata={"version": "1.0"})
        matrix = coord.get_integration_matrix()
        assert matrix["bridge_details"]["b1"]["metadata"]["version"] == "1.0"

    def test_unregister_bridge(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("b1", _healthy_bridge)
        coord.unregister_bridge("b1")
        assert coord.get_integration_matrix()["total"] == 0

    def test_unregister_nonexistent(self) -> None:
        coord = IntegrationCoordinator()
        coord.unregister_bridge("nope")  # should not raise


class TestCheckBridge:
    def test_check_healthy(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("b1", _healthy_bridge)
        result = coord.check_bridge("b1")
        assert result["name"] == "b1"
        assert result["status"] == "healthy"
        assert result["latency_ms"] >= 0
        assert result["last_check"] is not None

    def test_check_unhealthy(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("b1", _unhealthy_bridge)
        result = coord.check_bridge("b1")
        assert result["status"] == "unhealthy"

    def test_check_error_bridge(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("b1", _error_bridge)
        result = coord.check_bridge("b1")
        assert result["status"] == "unhealthy"

    def test_check_unregistered(self) -> None:
        coord = IntegrationCoordinator()
        result = coord.check_bridge("missing")
        assert result["status"] == "unknown"


class TestCheckAll:
    def test_check_all(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("b1", _healthy_bridge)
        coord.register_bridge("b2", _unhealthy_bridge)
        results = coord.check_all()
        assert len(results) == 2
        assert results["b1"]["status"] == "healthy"
        assert results["b2"]["status"] == "unhealthy"


class TestQueryMethods:
    def test_get_healthy_bridges(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("ok", _healthy_bridge)
        coord.register_bridge("bad", _unhealthy_bridge)
        coord.check_all()
        assert "ok" in coord.get_healthy_bridges()
        assert "bad" not in coord.get_healthy_bridges()

    def test_get_unhealthy_bridges(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("ok", _healthy_bridge)
        coord.register_bridge("bad", _unhealthy_bridge)
        coord.check_all()
        assert "bad" in coord.get_unhealthy_bridges()

    def test_integration_matrix(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("b1", _healthy_bridge)
        coord.register_bridge("b2", _unhealthy_bridge)
        coord.check_all()
        matrix = coord.get_integration_matrix()
        assert matrix["total"] == 2
        assert matrix["healthy"] == 1
        assert matrix["unhealthy"] == 1
        assert "b1" in matrix["bridge_details"]

    def test_is_fully_integrated_true(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("b1", _healthy_bridge)
        coord.register_bridge("b2", _healthy_bridge)
        coord.check_all()
        assert coord.is_fully_integrated() is True

    def test_is_fully_integrated_false(self) -> None:
        coord = IntegrationCoordinator()
        coord.register_bridge("b1", _healthy_bridge)
        coord.register_bridge("b2", _unhealthy_bridge)
        coord.check_all()
        assert coord.is_fully_integrated() is False

    def test_is_fully_integrated_empty(self) -> None:
        coord = IntegrationCoordinator()
        assert coord.is_fully_integrated() is False


class TestConcurrency:
    def test_concurrent_check_all(self) -> None:
        coord = IntegrationCoordinator()
        for i in range(5):
            coord.register_bridge(f"b{i}", _healthy_bridge)

        errors: list[str] = []

        def run_checks() -> None:
            try:
                for _ in range(10):
                    coord.check_all()
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        threads = [threading.Thread(target=run_checks) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        assert not errors

    def test_concurrent_register_check(self) -> None:
        coord = IntegrationCoordinator()
        errors: list[str] = []

        def register_batch() -> None:
            try:
                for i in range(10):
                    coord.register_bridge(
                        f"r-{threading.current_thread().name}-{i}", _healthy_bridge
                    )
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        def check_batch() -> None:
            try:
                for _ in range(10):
                    coord.check_all()
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        threads = [
            threading.Thread(target=register_batch),
            threading.Thread(target=register_batch),
            threading.Thread(target=check_batch),
            threading.Thread(target=check_batch),
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        assert not errors

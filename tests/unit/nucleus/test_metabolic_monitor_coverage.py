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
# Test Metabolic Monitor Coverage ≡ Test
# 内涵 ≝ {Test, Metabolic, Monitor, Coverage}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetabolicMonitorCoverage)}
# 功能 ⊢ {Test_Metabolic, Metabolic_Monitor, Monitor_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

"""Comprehensive tests for MetabolicMonitor to boost branch coverage."""

import time
from unittest.mock import MagicMock


class TestMetabolicMonitorInit:
    def test_basic_init(self):
        from nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor import (
            MetabolicMonitor,
        )

        mm = MetabolicMonitor()
        assert mm is not None
        assert mm.status == "ACTIVE"

    def test_init_with_config(self):
        from nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor import (
            MetabolicMonitor,
        )

        config = {"cpu_threshold": 90.0, "memory_threshold": 85.0}
        mm = MetabolicMonitor(config=config)
        assert mm is not None

    def test_initialize(self):
        from nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor import (
            MetabolicMonitor,
        )

        mm = MetabolicMonitor()
        mm.initialize()
        assert mm.status == "ACTIVE"

    def test_shutdown(self):
        from nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor import (
            MetabolicMonitor,
        )

        mm = MetabolicMonitor()
        mm.shutdown()
        assert mm.status == "SHUTDOWN"


class TestMetabolicMonitorEU:
    def _make_monitor(self):
        from nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor import (
            MetabolicMonitor,
        )

        return MetabolicMonitor()

    def test_register_component_with_budget(self):
        mm = self._make_monitor()
        mm.register_component("comp-1", initial_budget=100.0)
        balance = mm.get_eu_balance("comp-1")
        assert balance is not None
        assert balance["budget"] == 100.0

    def test_register_component_no_budget(self):
        mm = self._make_monitor()
        mm.register_component("comp-no-budget")
        balance = mm.get_eu_balance("comp-no-budget")
        assert balance is None

    def test_consume_eu_sufficient(self):
        mm = self._make_monitor()
        mm.register_component("comp-eu", initial_budget=100.0)
        result = mm.consume_eu("comp-eu", 30.0)
        assert result is True
        balance = mm.get_eu_balance("comp-eu")
        assert balance["remaining"] == 70.0

    def test_consume_eu_insufficient(self):
        mm = self._make_monitor()
        mm.register_component("comp-low", initial_budget=10.0)
        result = mm.consume_eu("comp-low", 50.0)
        assert result is False

    def test_consume_eu_unregistered(self):
        mm = self._make_monitor()
        result = mm.consume_eu("unknown-comp-xyz", 10.0)
        assert result is True  # Unregistered = unlimited

    def test_consume_eu_exact_amount(self):
        mm = self._make_monitor()
        mm.register_component("comp-exact", initial_budget=10.0)
        result = mm.consume_eu("comp-exact", 10.0)
        assert result is True
        balance = mm.get_eu_balance("comp-exact")
        assert balance["remaining"] == 0.0

    def test_get_eu_balance_not_registered(self):
        mm = self._make_monitor()
        balance = mm.get_eu_balance("nonexistent-comp-xyz")
        assert balance is None

    def test_get_eu_balance_zero_budget(self):
        mm = self._make_monitor()
        mm.register_component("comp-zero", initial_budget=0.0)
        balance = mm.get_eu_balance("comp-zero")
        assert balance is not None
        assert balance["percent_remaining"] == 100.0

    def test_is_starving_false(self):
        mm = self._make_monitor()
        mm.register_component("comp-healthy", initial_budget=100.0)
        result = mm.is_starving("comp-healthy")
        assert result is False

    def test_is_starving_true(self):
        mm = self._make_monitor()
        mm.register_component("comp-starving", initial_budget=100.0)
        mm.consume_eu("comp-starving", 99.0)  # 1% remaining
        result = mm.is_starving("comp-starving")
        assert result is True

    def test_is_starving_unregistered(self):
        mm = self._make_monitor()
        result = mm.is_starving("nonexistent-xyz")
        assert result is False

    def test_unregister_component(self):
        mm = self._make_monitor()
        mm.register_component("comp-to-remove", initial_budget=100.0)
        mm.unregister_component("comp-to-remove")
        assert mm.get_eu_balance("comp-to-remove") is None

    def test_unregister_nonexistent(self):
        mm = self._make_monitor()
        mm.unregister_component("nonexistent-xyz")  # Should not raise


class TestMetabolicMonitorResourceUsage:
    def _make_monitor(self):
        from nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor import (
            MetabolicMonitor,
            ResourceType,
        )

        return MetabolicMonitor(), ResourceType

    def test_update_resource_usage(self):
        mm, ResourceType = self._make_monitor()
        mm.update_resource_usage("cpu", ResourceType.CPU, 50.0, "percent", 80.0)
        assert "cpu" in mm.resource_usage

    def test_update_resource_usage_below_threshold(self):
        mm, ResourceType = self._make_monitor()
        mm.update_resource_usage("mem", ResourceType.MEMORY, 40.0, "percent", 80.0)
        usage = mm.resource_usage.get("mem")
        assert usage is not None

    def test_update_resource_usage_above_threshold(self):
        mm, ResourceType = self._make_monitor()
        callback = MagicMock()
        mm.threshold_callback = callback
        mm.update_resource_usage("cpu-high", ResourceType.CPU, 95.0, "percent", 80.0)
        callback.assert_called_once()

    def test_update_resource_usage_multiple_times(self):
        mm, ResourceType = self._make_monitor()
        for i in range(5):
            mm.update_resource_usage("cpu-multi", ResourceType.CPU, float(i * 10), "percent", 90.0)
        assert "cpu-multi" in mm.resource_usage

    def test_calculate_average_new_component(self):
        mm, ResourceType = self._make_monitor()
        avg = mm._calculate_average("new-comp-xyz", ResourceType.CPU, 50.0)
        assert avg == 50.0

    def test_calculate_average_with_history(self):
        mm, ResourceType = self._make_monitor()
        for v in [10.0, 20.0, 30.0]:
            mm.update_resource_usage("avg-test", ResourceType.CPU, v, "percent", 100.0)
        avg = mm._calculate_average("avg-test", ResourceType.CPU, 40.0)
        assert avg > 0


class TestMetabolicMonitorThreading:
    def test_start_monitoring(self):
        from nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor import (
            MetabolicMonitor,
        )

        mm = MetabolicMonitor()
        try:
            mm.start_monitoring()
            time.sleep(0.1)
            assert mm.monitor_thread is not None
        finally:
            mm.stop_monitoring()

    def test_start_monitoring_twice(self):
        from nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor import (
            MetabolicMonitor,
        )

        mm = MetabolicMonitor()
        try:
            mm.start_monitoring()
            mm.start_monitoring()  # Second call should be no-op
            time.sleep(0.1)
        finally:
            mm.stop_monitoring()

    def test_stop_monitoring(self):
        from nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor import (
            MetabolicMonitor,
        )

        mm = MetabolicMonitor()
        mm.start_monitoring()
        time.sleep(0.1)
        mm.stop_monitoring()
        assert mm._stop_flag is True

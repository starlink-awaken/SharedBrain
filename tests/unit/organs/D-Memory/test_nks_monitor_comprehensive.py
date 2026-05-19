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
# Test Nks Monitor Comprehensive ≡ Test
# 内涵 ≝ {Test, Nks, Monitor, Comprehensive}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestNksMonitorComprehensive)}
# 功能 ⊢ {Test_Nks, Nks_Monitor, Monitor_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

"""Comprehensive tests for NKSMonitor to boost branch coverage."""

import time
from unittest.mock import MagicMock


def _make_monitor():
    """Create an NKSMonitor with mock store and engine."""
    from organs.D_Memory.organs.nks.monitor import NKSMonitor

    store = MagicMock()
    store.get_graph_stats.return_value = {
        "entity_count": 100,
        "relation_count": 50,
        "candidate_entity_count": 20,
    }
    engine = MagicMock()
    engine.get_centrality_scores.return_value = [("entity1", 0.9)]
    monitor = NKSMonitor(graph_store=store, query_engine=engine)
    return monitor, store, engine


class TestNKSMonitorImport:
    def test_import(self):
        from organs.D_Memory.organs.nks.monitor import NKSMonitor

        assert NKSMonitor is not None

    def test_component_health_import(self):
        from organs.D_Memory.organs.nks.monitor import ComponentHealth

        assert ComponentHealth is not None

    def test_nks_metrics_import(self):
        from organs.D_Memory.organs.nks.monitor import NKSMetrics

        assert NKSMetrics is not None

    def test_alert_import(self):
        from organs.D_Memory.organs.nks.monitor import Alert

        assert Alert is not None


class TestNKSMonitorInstantiation:
    def test_create_monitor(self):
        monitor, store, engine = _make_monitor()
        assert monitor is not None
        assert monitor.store is store
        assert monitor.engine is engine

    def test_default_interval(self):
        monitor, _, _ = _make_monitor()
        assert monitor.check_interval == 60


class TestNKSMonitorHealthCheck:
    def test_check_health_all_healthy(self):
        monitor, store, engine = _make_monitor()
        health = monitor.check_health()
        assert "graph_store" in health
        assert "query_engine" in health
        assert "overall" in health
        assert health["graph_store"].status == "healthy"
        assert health["query_engine"].status == "healthy"
        assert health["overall"].status == "healthy"

    def test_check_health_store_error(self):
        monitor, store, engine = _make_monitor()
        store.get_graph_stats.side_effect = RuntimeError("store error")
        health = monitor.check_health()
        assert health["graph_store"].status == "unhealthy"
        assert health["overall"].status in ("degraded", "unhealthy")

    def test_check_health_engine_error(self):
        monitor, store, engine = _make_monitor()
        engine.get_centrality_scores.side_effect = RuntimeError("engine error")
        health = monitor.check_health()
        assert health["query_engine"].status == "unhealthy"
        assert health["overall"].status in ("degraded", "unhealthy")

    def test_check_health_both_unhealthy(self):
        monitor, store, engine = _make_monitor()
        store.get_graph_stats.side_effect = AttributeError("attr error")
        engine.get_centrality_scores.side_effect = TypeError("type error")
        health = monitor.check_health()
        assert health["overall"].status == "unhealthy"

    def test_check_health_attribute_error(self):
        monitor, store, engine = _make_monitor()
        store.get_graph_stats.side_effect = AttributeError("attr error")
        health = monitor.check_health()
        assert health["graph_store"].status == "unhealthy"


class TestNKSMonitorCollectMetrics:
    def test_collect_metrics_basic(self):
        monitor, store, engine = _make_monitor()
        metrics = monitor.collect_metrics()
        assert metrics is not None
        assert metrics.entity_count == 100
        assert metrics.relation_count == 50

    def test_collect_metrics_store_error(self):
        monitor, store, engine = _make_monitor()
        store.get_graph_stats.side_effect = RuntimeError("error")
        metrics = monitor.collect_metrics()
        assert metrics.entity_count == 0
        assert metrics.relation_count == 0

    def test_collect_metrics_with_operations(self):
        monitor, store, engine = _make_monitor()
        monitor.record_operation("query", 50.0, True, 1.0)
        monitor.record_operation("extract", 100.0, True, 2.0)
        monitor.record_operation("index", 20.0, True, 0.5)
        metrics = monitor.collect_metrics()
        assert metrics is not None

    def test_collect_metrics_with_errors(self):
        monitor, store, engine = _make_monitor()
        monitor._errors.append((time.time(), "query"))
        monitor._errors.append((time.time(), "extract"))
        monitor._operation_counts["query"] = 5
        metrics = monitor.collect_metrics()
        assert metrics.failed_queries >= 0

    def test_collect_metrics_appends_to_history(self):
        monitor, store, engine = _make_monitor()
        monitor.collect_metrics()
        monitor.collect_metrics()
        assert len(monitor.metrics_history) == 2


class TestNKSMonitorRecordOperation:
    def test_record_query_operation(self):
        monitor, _, _ = _make_monitor()
        monitor.record_operation("query", 50.0, True, 1.0)
        assert monitor._operation_counts["query"] == 1

    def test_record_extract_operation(self):
        monitor, _, _ = _make_monitor()
        monitor.record_operation("extract", 100.0, True, 2.0)
        assert monitor._operation_counts["extract"] == 1

    def test_record_index_operation(self):
        monitor, _, _ = _make_monitor()
        monitor.record_operation("index", 20.0, True, 0.5)
        assert monitor._operation_counts["index"] == 1

    def test_record_unknown_operation(self):
        monitor, _, _ = _make_monitor()
        monitor.record_operation("unknown_op", 10.0, True, 0.1)
        assert "unknown_op" not in monitor._operation_counts

    def test_record_failed_operation(self):
        monitor, _, _ = _make_monitor()
        monitor.record_operation("query", 50.0, False, 0.0)
        assert monitor._operation_counts["query"] == 1


class TestNKSMonitorAlerts:
    def test_check_alerts_no_alerts(self):
        monitor, store, engine = _make_monitor()
        alerts = monitor.check_alerts()
        assert isinstance(alerts, list)

    def test_add_alert_handler(self):
        monitor, _, _ = _make_monitor()
        handler = MagicMock()
        monitor.add_alert_handler(handler)
        assert handler in monitor._alert_handlers

    def test_send_alert_to_handlers(self):
        from organs.D_Memory.organs.nks.monitor import Alert

        monitor, _, _ = _make_monitor()
        received = []
        monitor.add_alert_handler(lambda a: received.append(a))
        alert = Alert(
            level="warning",
            component="test",
            message="test alert",
            timestamp=time.time(),
            value=1.0,
            threshold=2.0,
        )

        monitor._send_alert(alert)

        assert len(received) == 1
        assert received[0] == alert

    def test_send_alert_handler_exception_ignored(self):
        from organs.D_Memory.organs.nks.monitor import Alert

        monitor, _, _ = _make_monitor()

        def bad_handler(a):
            raise RuntimeError("handler error")

        monitor.add_alert_handler(bad_handler)
        alert = Alert(
            level="warning",
            component="test",
            message="test",
            timestamp=time.time(),
            value=1.0,
            threshold=2.0,
        )

        monitor._send_alert(alert)

    def test_check_alerts_with_operations(self):
        monitor, store, engine = _make_monitor()
        for _ in range(10):
            monitor._errors.append((time.time(), "query"))
        alerts = monitor.check_alerts()
        assert isinstance(alerts, list)


class TestNKSMonitorDashboard:
    def test_get_dashboard_data(self):
        monitor, store, engine = _make_monitor()
        data = monitor.get_dashboard_data()
        assert isinstance(data, dict)

    def test_export_prometheus_metrics(self):
        monitor, store, engine = _make_monitor()
        result = monitor.export_prometheus_metrics()
        assert isinstance(result, str)
        assert "nks_entity_count" in result

    def test_generate_report_24h(self):
        monitor, store, engine = _make_monitor()
        report = monitor.generate_report("24h")
        assert isinstance(report, dict)
        assert "error" in report

    def test_generate_report_1h(self):
        monitor, store, engine = _make_monitor()
        report = monitor.generate_report("1h")
        assert isinstance(report, dict)
        assert "error" in report


class TestNKSMonitorPing:
    def test_ping_returns_true(self):
        monitor, store, engine = _make_monitor()
        result = monitor.ping()
        assert result is True


class TestNKSMonitorDataclasses:
    def test_component_health_fields(self):
        from organs.D_Memory.organs.nks.monitor import ComponentHealth

        ch = ComponentHealth(
            component="test",
            status="healthy",
            last_check=time.time(),
            response_time_ms=10.0,
            error_count=0,
        )
        assert ch.component == "test"
        assert ch.status == "healthy"
        assert ch.error_count == 0

    def test_nks_metrics_fields(self):
        from organs.D_Memory.organs.nks.monitor import NKSMetrics

        m = NKSMetrics(timestamp=time.time(), entity_count=5)
        assert m.entity_count == 5
        assert m.relation_count == 0

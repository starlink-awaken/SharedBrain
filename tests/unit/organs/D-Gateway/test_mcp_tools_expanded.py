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
# Test Mcp Tools Expanded ≡ Test
# 内涵 ≝ {Test, Mcp, Tools, Expanded}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestMcpToolsExpanded)}
# 功能 ⊢ {Test_Mcp, Mcp_Tools, Tools_Init}
# =============================================================================

"""
Unit tests for newly added MCP tools (Round 24 expansion):
  - task_submit
  - task_status_query
  - eu_balance
  - threat_scan
  - monitoring_pulse
"""

from unittest.mock import MagicMock, patch


def _load_tool(name: str):
    """Import a tool function directly from the MCP server module."""
    import importlib
    srv = importlib.import_module("organs.D_Gateway.mcp_server.server")
    return getattr(srv, name)


# ---------------------------------------------------------------------------
# task_submit
# ---------------------------------------------------------------------------
class TestTaskSubmit:
    def test_submit_when_orchestrator_unavailable(self):
        task_submit = _load_tool("task_submit")
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=None,
        ):
            result = task_submit(goal="run analysis")
        assert result["status"] == "unavailable"
        assert "error" in result

    def test_submit_returns_task_id_on_success(self):
        task_submit = _load_tool("task_submit")
        mock_orch_cls = MagicMock()
        mock_orch = MagicMock()
        mock_orch_cls.return_value = mock_orch
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_orch_cls,
        ):
            result = task_submit(goal="run analysis", domain="D-Execution", priority=7)
        assert result["status"] == "submitted"
        assert "task_id" in result
        assert len(result["task_id"]) == 36  # uuid4

    def test_submit_handles_missing_submit_task(self):
        """If orchestrator has no submit_task, gracefully degrades."""
        task_submit = _load_tool("task_submit")
        mock_orch_cls = MagicMock()
        mock_orch = MagicMock()
        del mock_orch.submit_task  # remove attribute to trigger AttributeError
        mock_orch_cls.return_value = mock_orch
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_orch_cls,
        ):
            result = task_submit(goal="test goal")
        assert "task_id" in result


# ---------------------------------------------------------------------------
# task_status_query
# ---------------------------------------------------------------------------
class TestTaskStatusQuery:
    def test_query_unavailable_task_store(self):
        task_status_query = _load_tool("task_status_query")
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=None,
        ):
            result = task_status_query(task_id="abc-123")
        assert result["task_id"] == "abc-123"
        assert result["status"] == "unknown"
        assert "error" in result

    def test_query_not_found(self):
        task_status_query = _load_tool("task_status_query")
        mock_store_cls = MagicMock()
        mock_store = MagicMock()
        mock_store.get_task.return_value = None
        mock_store_cls.return_value = mock_store
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_store_cls,
        ):
            result = task_status_query(task_id="missing")
        assert result["status"] == "not_found"
        assert result["result"] is None

    def test_query_found_record(self):
        task_status_query = _load_tool("task_status_query")
        mock_store_cls = MagicMock()
        mock_store = MagicMock()
        mock_store.get_task.return_value = {"status": "completed", "result": "done", "error": None}
        mock_store_cls.return_value = mock_store
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_store_cls,
        ):
            result = task_status_query(task_id="some-id")
        assert result["status"] == "completed"
        assert result["result"] == "done"


# ---------------------------------------------------------------------------
# eu_balance
# ---------------------------------------------------------------------------
class TestEuBalance:
    def test_unavailable_ledger(self):
        eu_balance = _load_tool("eu_balance")
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=None,
        ):
            result = eu_balance()
        assert result["balance"] is None
        assert "error" in result

    def test_returns_balance_float(self):
        eu_balance = _load_tool("eu_balance")
        mock_ledger_cls = MagicMock()
        mock_ledger = MagicMock()
        mock_ledger.get_balance.return_value = 42.5
        mock_ledger_cls.return_value = mock_ledger
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_ledger_cls,
        ):
            result = eu_balance(node_id="node-1")
        assert result["balance"] == 42.5
        assert result["node_id"] == "node-1"
        assert result["error"] is None

    def test_handles_exception(self):
        eu_balance = _load_tool("eu_balance")
        mock_ledger_cls = MagicMock(side_effect=RuntimeError("ledger broken"))
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_ledger_cls,
        ):
            result = eu_balance()
        assert result["balance"] is None
        assert "ledger broken" in result["error"]


# ---------------------------------------------------------------------------
# threat_scan
# ---------------------------------------------------------------------------
class TestThreatScan:
    def test_unavailable_guard(self):
        threat_scan = _load_tool("threat_scan")
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=None,
        ):
            result = threat_scan(source_id="client-x")
        assert result["source_id"] == "client-x"
        assert result["risk_level"] == "unknown"
        assert result["threat_score"] == 0

    def test_low_risk(self):
        threat_scan = _load_tool("threat_scan")
        mock_guard_cls = MagicMock()
        mock_guard = MagicMock()
        mock_guard.get_threat_score.return_value = {"score": 10}
        mock_guard_cls.return_value = mock_guard
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_guard_cls,
        ):
            result = threat_scan(source_id="safe-client")
        assert result["risk_level"] == "low"
        assert result["threat_score"] == 10

    def test_high_risk(self):
        threat_scan = _load_tool("threat_scan")
        mock_guard_cls = MagicMock()
        mock_guard = MagicMock()
        mock_guard.get_threat_score.return_value = {"score": 85}
        mock_guard_cls.return_value = mock_guard
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_guard_cls,
        ):
            result = threat_scan(source_id="bad-actor")
        assert result["risk_level"] == "high"

    def test_medium_risk(self):
        threat_scan = _load_tool("threat_scan")
        mock_guard_cls = MagicMock()
        mock_guard = MagicMock()
        mock_guard.get_threat_score.return_value = {"score": 55}
        mock_guard_cls.return_value = mock_guard
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_guard_cls,
        ):
            result = threat_scan(source_id="suspicious")
        assert result["risk_level"] == "medium"


# ---------------------------------------------------------------------------
# monitoring_pulse
# ---------------------------------------------------------------------------
class TestMonitoringPulse:
    def test_unavailable_facade(self):
        monitoring_pulse = _load_tool("monitoring_pulse")
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=None,
        ):
            result = monitoring_pulse()
        assert result["status"] == "degraded"
        assert "timestamp" in result

    def test_returns_metrics(self):
        monitoring_pulse = _load_tool("monitoring_pulse")
        mock_facade_cls = MagicMock()
        mock_facade = MagicMock()
        mock_facade.get_metrics.return_value = {"cpu": 30.0, "memory": 512}
        mock_facade_cls.return_value = mock_facade
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_facade_cls,
        ):
            result = monitoring_pulse()
        assert result["status"] == "ok"
        assert result["metrics"]["cpu"] == 30.0
        assert result["error"] is None

    def test_handles_exception(self):
        monitoring_pulse = _load_tool("monitoring_pulse")
        mock_facade_cls = MagicMock(side_effect=Exception("monitoring down"))
        with patch(
            "organs.D_Gateway.mcp_server.server._load_optional_cross_domain_attr",
            return_value=mock_facade_cls,
        ):
            result = monitoring_pulse()
        assert result["status"] == "error"
        assert "monitoring down" in result["error"]

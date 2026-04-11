"""Tests for Metrics plugin."""

from unittest.mock import MagicMock, patch

import pytest
from bos_metrics_plugin import MetricsPlugin


class TestMetricsPlugin:
    """Test Metrics plugin functionality."""

    def test_plugin_metadata(self):
        plugin = MetricsPlugin()
        meta = plugin.get_metadata()
        assert meta["id"] == "bos-metrics-plugin"
        assert "metrics" in meta["tags"]

    def test_configure(self):
        plugin = MetricsPlugin()
        plugin.configure({"prefix": "custom_"})
        assert plugin._prefix == "custom_"

    def test_record_execution(self):
        plugin = MetricsPlugin()
        plugin.configure({})

        mock_counter = MagicMock()
        plugin._metrics["executions"] = mock_counter

        result = plugin.execute("record_execution", plugin_id="my-plugin", status="success")
        assert result["status"] == "success"

    def test_get_stats(self):
        plugin = MetricsPlugin()
        plugin.configure({"prefix": "test_"})

        result = plugin.execute("get_stats")
        assert result["status"] == "success"
        assert result["stats"]["prefix"] == "test_"

    def test_timer_context_manager(self):
        plugin = MetricsPlugin()
        plugin.configure({})

        plugin._metrics["duration"] = MagicMock()
        plugin._metrics["executions"] = MagicMock()

        with plugin.timer("test-plugin"):
            pass

        plugin._metrics["executions"].labels.assert_called()

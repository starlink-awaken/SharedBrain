# ---
# domain: D-Memory
# layer: test
# status: active
# ---
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from organs.D_Memory.organs.holo_memory import MNode
from organs.D_Memory.organs.services.memory_sifter import MemorySifter


@pytest.fixture
def sifter():
    return MemorySifter(proxy_model="qwen3.5:4b")


def _make_nodes(count: int, importance: float = 0.9) -> list[MNode]:
    return [
        MNode(key=f"k{i}", value=f"value-{i}", importance=importance)
        for i in range(count)
    ]


class TestReportOutcomeEvolution:
    """Tests for the Memory→Genesis evolution bridge in report_outcome."""

    def test_triggers_evolution_on_high_importance(self, sifter: MemorySifter):
        """Mock AutonomousEvolver, verify it's called when 3+ nodes have importance >= 0.85."""
        nodes = _make_nodes(4, importance=0.9)

        mock_evolver_instance = MagicMock()
        mock_module = MagicMock()
        mock_module.AutonomousEvolver.return_value = mock_evolver_instance

        with patch("importlib.import_module", return_value=mock_module) as mock_import:
            sifter.report_outcome(nodes, success=True, reward=1.0)

            mock_import.assert_called_once_with(
                "organs.D_Genesis.organs.autonomous_evolver"
            )
            mock_evolver_instance.solidify_knowledge_to_archetype.assert_called_once()
            report = mock_evolver_instance.solidify_knowledge_to_archetype.call_args[0][0]
            assert report["source"] == "memory_sifter"
            assert report["node_count"] >= 3
            assert "vision_id" in report
            assert report["vision_id"].startswith("memory-sifter-")

    def test_no_evolution_on_low_importance(self, sifter: MemorySifter):
        """No evolution trigger when nodes have low importance."""
        nodes = _make_nodes(5, importance=0.3)

        with patch("importlib.import_module") as mock_import:
            sifter.report_outcome(nodes, success=True, reward=1.0)
            mock_import.assert_not_called()

    def test_no_evolution_on_failure(self, sifter: MemorySifter):
        """No evolution when success=False even with high-importance nodes."""
        nodes = _make_nodes(5, importance=0.95)

        with patch("importlib.import_module") as mock_import:
            sifter.report_outcome(nodes, success=False, reward=1.0)
            mock_import.assert_not_called()

    def test_handles_import_error(self, sifter: MemorySifter):
        """Graceful fallback when D-Genesis is not available."""
        nodes = _make_nodes(4, importance=0.9)

        with patch(
            "importlib.import_module", side_effect=ModuleNotFoundError("no D-Genesis")
        ):
            # Should not raise
            sifter.report_outcome(nodes, success=True, reward=1.0)

    def test_trigger_evolution_returns_false_when_genesis_unavailable(self, sifter: MemorySifter):
        nodes = _make_nodes(4, importance=0.9)

        with patch(
            "importlib.import_module", side_effect=ModuleNotFoundError("no D-Genesis")
        ):
            assert sifter._trigger_evolution(nodes) is False

    def test_trigger_evolution_returns_false_on_loader_oserror(self, sifter: MemorySifter):
        nodes = _make_nodes(4, importance=0.9)

        with patch("importlib.import_module", side_effect=OSError("loader failed")):
            assert sifter._trigger_evolution(nodes) is False

    def test_no_evolution_below_threshold_count(self, sifter: MemorySifter):
        """No evolution when fewer than 3 nodes reach the importance threshold."""
        nodes = _make_nodes(2, importance=0.9)

        with patch("importlib.import_module") as mock_import:
            sifter.report_outcome(nodes, success=True, reward=1.0)
            mock_import.assert_not_called()

    def test_node_summaries_capped_at_10(self, sifter: MemorySifter):
        """node_summaries in the report is capped at 10 entries."""
        nodes = _make_nodes(15, importance=0.95)

        mock_evolver_instance = MagicMock()
        mock_module = MagicMock()
        mock_module.AutonomousEvolver.return_value = mock_evolver_instance

        with patch("importlib.import_module", return_value=mock_module):
            sifter.report_outcome(nodes, success=True, reward=1.0)

            report = mock_evolver_instance.solidify_knowledge_to_archetype.call_args[0][0]
            assert len(report["node_summaries"]) == 10

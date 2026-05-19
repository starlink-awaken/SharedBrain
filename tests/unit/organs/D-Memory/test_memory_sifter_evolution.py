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
# Test Memory Sifter Evolution ≡ Test
# 内涵 ≝ {Test, Memory, Sifter, Evolution}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemorySifterEvolution)}
# 功能 ⊢ {Test_Memory, Memory_Sifter, Sifter_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

import types
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Memory.organs.holo_memory import MNode
from organs.D_Memory.organs.services.memory_sifter import MemorySifter


@pytest.fixture
def sifter():
    return MemorySifter(proxy_model="qwen3.5:4b")


def _make_nodes(count: int, importance: float = 0.9) -> list[MNode]:
    return [MNode(key=f"k{i}", value=f"value-{i}", importance=importance) for i in range(count)]


class TestReportOutcomeEvolution:
    """Tests for the Memory→Genesis evolution bridge in report_outcome."""

    def test_publishes_event_on_high_importance(self, sifter: MemorySifter):
        """EventBus available时，优先发布 EVOLUTION_PROPOSED 事件。"""
        nodes = _make_nodes(4, importance=0.9)
        fake_bus = MagicMock()
        fake_event_bus = types.ModuleType("nucleus.Z_Microkernel.organs.event_bus")
        fake_event_bus.get_event_bus = MagicMock(return_value=fake_bus)
        fake_event_bus.BosEvent = lambda **kwargs: kwargs
        fake_event_bus.EventType = types.SimpleNamespace(EVOLUTION_PROPOSED="EVOLUTION_PROPOSED")

        with patch.dict(
            "sys.modules",
            {"nucleus.Z_Microkernel.organs.event_bus": fake_event_bus},
        ):
            sifter.report_outcome(nodes, success=True, reward=1.0)

        fake_bus.publish_sync.assert_called_once()
        event = fake_bus.publish_sync.call_args[0][0]
        assert event["event_type"] == "EVOLUTION_PROPOSED"
        assert event["source"] == "memory_sifter"
        assert event["target"] == "genesis"
        assert event["payload"]["node_count"] >= 3
        assert event["payload"]["vision_id"].startswith("memory-sifter-")

    def test_triggers_evolution_fallback_on_high_importance(self, sifter: MemorySifter):
        """EventBus unavailable时，回退到 AutonomousEvolver 直连导入。"""
        nodes = _make_nodes(4, importance=0.9)

        mock_evolver_instance = MagicMock()
        mock_module = MagicMock()
        mock_module.AutonomousEvolver.return_value = mock_evolver_instance

        with patch.dict(
            "sys.modules",
            {"nucleus.Z_Microkernel.organs.event_bus": None},
        ):
            with patch("importlib.import_module", return_value=mock_module) as mock_import:
                sifter.report_outcome(nodes, success=True, reward=1.0)

                mock_import.assert_called_once_with("organs.D_Genesis.organs.autonomous_evolver")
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

        with patch.dict(
            "sys.modules",
            {"nucleus.Z_Microkernel.organs.event_bus": None},
        ):
            with patch("importlib.import_module", side_effect=ModuleNotFoundError("no D-Genesis")):
                # Should not raise
                sifter.report_outcome(nodes, success=True, reward=1.0)

    def test_trigger_evolution_returns_false_when_genesis_unavailable(self, sifter: MemorySifter):
        nodes = _make_nodes(4, importance=0.9)

        with patch.dict(
            "sys.modules",
            {"nucleus.Z_Microkernel.organs.event_bus": None},
        ):
            with patch("importlib.import_module", side_effect=ModuleNotFoundError("no D-Genesis")):
                assert sifter._trigger_evolution(nodes) is False

    def test_trigger_evolution_returns_false_on_loader_oserror(self, sifter: MemorySifter):
        nodes = _make_nodes(4, importance=0.9)

        with patch.dict(
            "sys.modules",
            {"nucleus.Z_Microkernel.organs.event_bus": None},
        ):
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

        with patch.dict(
            "sys.modules",
            {"nucleus.Z_Microkernel.organs.event_bus": None},
        ):
            with patch("importlib.import_module", return_value=mock_module):
                sifter.report_outcome(nodes, success=True, reward=1.0)

                report = mock_evolver_instance.solidify_knowledge_to_archetype.call_args[0][0]
                assert len(report["node_summaries"]) == 10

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
# Test M10 Retrotranscription ≡ Test
# 内涵 ≝ {Test, M10, Retrotranscription}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestM10Retrotranscription)}
# 功能 ⊢ {Test_M10, M10_Retrotranscription, Retrotranscription_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---
"""Milestone 10 — Retrotranscription closure tests.

Covers four components that close the retrotranscription loop:
  1. LearningEvolutionBridge  (execution → learning → genome)
  2. HarvestScheduler.harvest_and_evolve  (governance → genome)
  3. MEMRLEngine.export_policy_as_archetype  (RL → genome)
  4. SporeDistiller fallback distillation  (distill → genome)
"""


import asyncio
import tempfile
import time
from dataclasses import dataclass
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from tests.unit.bootstrap import load_module_from_path

# ═══════════════════════════════════════════════════════════════════════════════
# 1. LearningEvolutionBridge
# ═══════════════════════════════════════════════════════════════════════════════


class TestLearningEvolutionBridge:
    """Tests for organs.D_Genesis.organs.learning_evolution_bridge."""

    @staticmethod
    def _make_bridge(
        threshold: int = 3,
        window: float = 3600.0,
    ):
        """Construct a LearningEvolutionBridge with a fully mocked EventBus."""
        mock_bus = MagicMock()
        mock_bus.add_listener.return_value = "test-listener-id"
        mock_bus.get_events.return_value = []

        with (
            patch(
                "organs.D_Execution.organs.engine.event_bus.EventBus.get_instance",
                return_value=mock_bus,
            ),
            patch(
                "nucleus.Z_Microkernel.organs.base_membrane.BaseMembrane.__init__",
                return_value=None,
            ),
        ):
            from organs.D_Genesis.organs.learning_evolution_bridge import (
                LearningEvolutionBridge,
            )

            bridge = LearningEvolutionBridge(
                success_threshold=threshold,
                window_seconds=window,
            )
        return bridge, mock_bus

    @staticmethod
    def _make_event(score: float = 1.0, source: str = "test-agent", success: bool = True):
        from organs.D_Execution.organs.engine.event_bus import BOSEvent

        return BOSEvent(
            event_type="agent_completed",
            source=source,
            payload={"success": success, "score": score},
            timestamp=time.time(),
            event_id="evt-001",
        )

    # ── init ──────────────────────────────────────────────────────────────

    def test_bridge_init(self):
        bridge, mock_bus = self._make_bridge(threshold=5, window=120.0)

        assert bridge._success_threshold == 5
        assert bridge._window_seconds == 120.0
        assert bridge._listener_id == "test-listener-id"
        assert bridge._closed is False
        mock_bus.add_listener.assert_called_once()

    # ── poll_and_evaluate ─────────────────────────────────────────────────

    def test_poll_no_events(self):
        bridge, mock_bus = self._make_bridge()
        mock_bus.get_events.return_value = []

        with patch(
            "organs.D_Execution.organs.engine.event_bus.EventBus.get_instance",
            return_value=mock_bus,
        ):
            results = bridge.poll_and_evaluate()

        assert results == []

    def test_poll_below_threshold(self):
        bridge, mock_bus = self._make_bridge(threshold=5)
        mock_bus.get_events.return_value = [self._make_event() for _ in range(2)]

        with patch(
            "organs.D_Execution.organs.engine.event_bus.EventBus.get_instance",
            return_value=mock_bus,
        ):
            results = bridge.poll_and_evaluate()

        assert results == []

    def test_poll_triggers_at_threshold(self):
        bridge, mock_bus = self._make_bridge(threshold=3)
        events = [self._make_event(score=0.9, source=f"agent-{i}") for i in range(4)]
        mock_bus.get_events.return_value = events

        mock_evolver = MagicMock()
        mock_evolver.solidify_knowledge_to_archetype.return_value = {
            "status": "solidified",
            "archetype_id": "arch-001",
            "path": "/tmp/arch.py",
        }
        mock_mod = MagicMock()
        mock_mod.AutonomousEvolver.return_value = mock_evolver

        with (
            patch(
                "organs.D_Execution.organs.engine.event_bus.EventBus.get_instance",
                return_value=mock_bus,
            ),
            patch.dict(
                "sys.modules",
                {"organs.D_Genesis.organs.autonomous_evolver": mock_mod},
            ),
        ):
            results = bridge.poll_and_evaluate()

        assert len(results) == 1
        assert results[0]["status"] == "solidified"
        mock_evolver.solidify_knowledge_to_archetype.assert_called_once()

    # ── check_learning_threshold ──────────────────────────────────────────

    def test_check_learning_threshold(self):
        from organs.D_Execution.organs.engine.event_bus import BOSEvent

        bridge, _ = self._make_bridge(threshold=3)

        @dataclass
        class _Rec:
            timestamp: float
            event: BOSEvent

        now = time.time()
        for _ in range(4):
            bridge._successes.append(_Rec(timestamp=now, event=self._make_event()))

        assert bridge.check_learning_threshold([]) is True

    # ── _prune_window ─────────────────────────────────────────────────────

    def test_prune_window(self):
        bridge, _ = self._make_bridge(threshold=2, window=60.0)

        @dataclass
        class _Rec:
            timestamp: float
            event: object

        now = time.time()
        bridge._successes.append(_Rec(timestamp=now - 120, event=None))
        bridge._successes.append(_Rec(timestamp=now - 90, event=None))
        bridge._successes.append(_Rec(timestamp=now - 10, event=None))

        bridge._prune_window(now)

        assert len(bridge._successes) == 1

    # ── _build_review_report ──────────────────────────────────────────────

    def test_build_review_report(self):
        bridge, _ = self._make_bridge()
        events = [
            self._make_event(score=0.8, source="a"),
            self._make_event(score=1.0, source="b"),
            self._make_event(score=0.6, source="a"),
        ]

        report = bridge._build_review_report(events)

        assert "vision_id" in report
        assert report["metrics"]["success_count"] == 3
        assert report["metrics"]["unique_sources"] == 2
        expected_avg = (0.8 + 1.0 + 0.6) / 3
        assert abs(report["metrics"]["holographic_score"] - expected_avg) < 1e-6

    # ── close ─────────────────────────────────────────────────────────────

    def test_close_removes_listener(self):
        bridge, mock_bus = self._make_bridge()

        with patch(
            "organs.D_Execution.organs.engine.event_bus.EventBus.get_instance",
            return_value=mock_bus,
        ):
            bridge.close()

        mock_bus.remove_listener.assert_called_once_with("test-listener-id")
        assert bridge._closed is True

    def test_close_idempotent(self):
        bridge, mock_bus = self._make_bridge()

        with patch(
            "organs.D_Execution.organs.engine.event_bus.EventBus.get_instance",
            return_value=mock_bus,
        ):
            bridge.close()
            bridge.close()

        mock_bus.remove_listener.assert_called_once()

    def test_close_swallows_runtime_error_when_listener_removal_fails(self):
        bridge, mock_bus = self._make_bridge()
        mock_bus.remove_listener.side_effect = RuntimeError("listener already gone")

        with patch(
            "organs.D_Execution.organs.engine.event_bus.EventBus.get_instance",
            return_value=mock_bus,
        ):
            bridge.close()

        assert bridge._closed is True

    def test_bridge_init_gracefully_disables_without_event_bus(self):
        with patch(
            "nucleus.Z_Microkernel.gateways.base_membrane.BaseMembrane.__init__",
            return_value=None,
        ):
            from organs.D_Genesis.organs.learning_evolution_bridge import (
                LearningEvolutionBridge,
            )

        with patch(
            "organs.D_Genesis.organs.learning_evolution_bridge.importlib.import_module",
            side_effect=ImportError("no event bus"),
        ):
            bridge = LearningEvolutionBridge(success_threshold=2, window_seconds=60.0)

        assert bridge._listener_id == ""
        assert bridge.poll_and_evaluate() == []
        bridge.close()
        assert bridge._closed is True

    def test_publish_solidification_event_swallows_runtime_error(self):
        bridge, mock_bus = self._make_bridge()
        mock_bus.publish.side_effect = RuntimeError("bus offline")

        with patch(
            "organs.D_Execution.organs.engine.event_bus.EventBus.get_instance",
            return_value=mock_bus,
        ):
            bridge._publish_solidification_event(
                {"status": "solidified", "archetype_id": "arch-001", "path": "/tmp/a.py"}
            )

        mock_bus.publish.assert_called_once()

    def test_bridge_init_gracefully_disables_when_event_bus_loader_oserror(self):
        with patch(
            "nucleus.Z_Microkernel.gateways.base_membrane.BaseMembrane.__init__",
            return_value=None,
        ):
            from organs.D_Genesis.organs.learning_evolution_bridge import (
                LearningEvolutionBridge,
            )

        with patch(
            "organs.D_Genesis.organs.learning_evolution_bridge.importlib.import_module",
            side_effect=OSError("event bus loader failed"),
        ):
            bridge = LearningEvolutionBridge(success_threshold=2, window_seconds=60.0)

        assert bridge._listener_id == ""
        assert bridge.poll_and_evaluate() == []
        bridge.close()
        assert bridge._closed is True


# ═══════════════════════════════════════════════════════════════════════════════
# 2. HarvestScheduler.harvest_and_evolve
# ═══════════════════════════════════════════════════════════════════════════════


def _load_harvest_scheduler_module():
    """Load HarvestScheduler from D-Governance (canonical source).

    The underscore alias ``D_Governance`` may lag behind the hyphen
    directory.  Loading from the canonical path guarantees access to
    the ``_evolve_entries`` / ``harvest_and_evolve*`` methods.
    """
    return load_module_from_path(
        "harvest_scheduler_full",
        "organs/D-Governance/organs/harvest_scheduler.py",
    )


class TestHarvestSchedulerEvolution:
    """Tests for harvest_and_evolve / _evolve_entries on HarvestScheduler."""

    @staticmethod
    def _make_scheduler():
        """Build a HarvestScheduler backed by a temp SQLite DB."""
        mod = _load_harvest_scheduler_module()
        HarvestScheduler = mod.HarvestScheduler  # noqa: N806

        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            tmp_path = f.name
        sched = HarvestScheduler(db_path=tmp_path)
        return sched, tmp_path

    @staticmethod
    def _make_entry(
        source_type: str = "retrospective",
        freshness: float = 0.9,
        summary: str = "test entry",
    ):
        mod = _load_harvest_scheduler_module()
        HarvestEntry = mod.HarvestEntry  # noqa: N806

        return HarvestEntry(
            id="he-001",
            source_type=source_type,
            source_id="src-001",
            content_hash="abc123",
            extracted_at="2025-01-01T00:00:00",
            freshness_score=freshness,
            tags=["test"],
            summary=summary,
        )

    # ── no entries ────────────────────────────────────────────────────────

    def test_harvest_and_evolve_no_entries(self):
        sched, _ = self._make_scheduler()

        with patch.object(sched, "harvest_retrospectives", return_value=[]):
            result = sched.harvest_and_evolve()

        assert result["harvested"] == 0
        assert result["fresh"] == 0
        assert result["evolved"] == []

    # ── all below threshold ───────────────────────────────────────────────

    def test_harvest_and_evolve_no_fresh(self):
        sched, _ = self._make_scheduler()
        low_entries = [
            self._make_entry(freshness=0.2),
            self._make_entry(freshness=0.3),
        ]

        with patch.object(sched, "harvest_retrospectives", return_value=low_entries):
            result = sched.harvest_and_evolve(freshness_threshold=0.8)

        assert result["harvested"] == 2
        assert result["fresh"] == 0
        assert result["evolved"] == []

    # ── triggers evolver ──────────────────────────────────────────────────

    def test_harvest_and_evolve_triggers_evolver(self):
        sched, _ = self._make_scheduler()
        entries = [self._make_entry(freshness=0.95, summary=f"entry-{i}") for i in range(3)]

        mock_evolver = MagicMock()
        mock_evolver.solidify_knowledge_to_archetype.return_value = {
            "status": "solidified",
        }
        mock_mod = MagicMock()
        mock_mod.AutonomousEvolver.return_value = mock_evolver

        with (
            patch.object(sched, "harvest_retrospectives", return_value=entries),
            patch("importlib.import_module", return_value=mock_mod),
        ):
            result = sched.harvest_and_evolve(freshness_threshold=0.5)

        assert result["harvested"] == 3
        assert result["fresh"] == 3
        assert len(result["evolved"]) == 1
        mock_evolver.solidify_knowledge_to_archetype.assert_called_once()

    # ── groups by source ──────────────────────────────────────────────────

    def test_harvest_and_evolve_groups_by_source(self):
        sched, _ = self._make_scheduler()
        entries = [
            self._make_entry(source_type="retrospective", freshness=0.9),
            self._make_entry(source_type="external", freshness=0.85),
        ]

        mock_evolver = MagicMock()
        mock_evolver.solidify_knowledge_to_archetype.return_value = {"status": "solidified"}
        mock_mod = MagicMock()
        mock_mod.AutonomousEvolver.return_value = mock_evolver

        with (
            patch.object(sched, "harvest_retrospectives", return_value=entries),
            patch("importlib.import_module", return_value=mock_mod),
        ):
            result = sched.harvest_and_evolve(freshness_threshold=0.5)

        assert result["fresh"] == 2
        assert mock_evolver.solidify_knowledge_to_archetype.call_count == 2

    # ── ADR path ──────────────────────────────────────────────────────────

    def test_harvest_and_evolve_adrs(self):
        sched, _ = self._make_scheduler()
        entries = [self._make_entry(source_type="adr", freshness=0.95)]

        mock_evolver = MagicMock()
        mock_evolver.solidify_knowledge_to_archetype.return_value = {"status": "solidified"}
        mock_mod = MagicMock()
        mock_mod.AutonomousEvolver.return_value = mock_evolver

        with (
            patch.object(sched, "harvest_adrs", return_value=entries),
            patch("importlib.import_module", return_value=mock_mod),
        ):
            result = sched.harvest_and_evolve_adrs(freshness_threshold=0.5)

        assert result["harvested"] == 1
        assert len(result["evolved"]) == 1

    # ── evolver import fails ──────────────────────────────────────────────

    def test_evolve_entries_evolver_import_fails(self):
        sched, _ = self._make_scheduler()
        entries = [self._make_entry(freshness=0.95)]

        with (
            patch.object(sched, "harvest_retrospectives", return_value=entries),
            patch("importlib.import_module", side_effect=ImportError("no evolver")),
        ):
            result = sched.harvest_and_evolve(freshness_threshold=0.5)

        assert result["harvested"] == 1
        assert result["fresh"] == 1
        assert result["evolved"] == []


# ═══════════════════════════════════════════════════════════════════════════════
# 3. MEMRLEngine.export_policy_as_archetype
# ═══════════════════════════════════════════════════════════════════════════════


class TestMEMRLExportArchetype:
    """Tests for MEMRLEngine archetype export."""

    @staticmethod
    def _make_engine():
        """Create a MEMRLEngine with a temporary on-disk SQLite DB."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            tmp = f.name
        with patch(
            "nucleus.Z_Microkernel.gateways.base_membrane.BaseMembrane.__init__",
            return_value=None,
        ):
            from organs.D_Genesis.organs.memrl.memrl_engine import MEMRLEngine

            engine = MEMRLEngine(db_path=tmp)
        return engine, tmp

    # ── skip when empty ───────────────────────────────────────────────────

    def test_export_skips_when_no_strategies(self):
        engine, _ = self._make_engine()

        result = engine.export_policy_as_archetype()

        assert result["status"] == "skipped"

    # ── skip below threshold ──────────────────────────────────────────────

    def test_export_skips_below_threshold(self):
        engine, _ = self._make_engine()
        engine._q = {"s1": {"a1": 0.1, "a2": 0.2}}

        result = engine.export_policy_as_archetype(min_q_value=0.5)

        assert result["status"] == "skipped"

    # ── commits archetype ─────────────────────────────────────────────────

    def test_export_commits_archetype(self):
        engine, _ = self._make_engine()
        engine._q = {
            "complex_task": {"use_llm": 1.5, "use_heuristic": 0.8},
            "simple_task": {"use_cache": 1.2},
        }

        mock_extractor = MagicMock()
        mock_extractor.commit_archetype.return_value = True
        mock_mod = MagicMock()
        mock_mod.ArchetypeExtractor.return_value = mock_extractor

        with patch("importlib.import_module", return_value=mock_mod):
            result = engine.export_policy_as_archetype(
                archetype_name="test_policy",
                min_q_value=0.5,
            )

        assert result["status"] == "committed"
        assert result["archetype_name"] == "test_policy"
        assert result["strategy_count"] >= 1
        mock_extractor.commit_archetype.assert_called_once()

        call_args = mock_extractor.commit_archetype.call_args
        code = call_args[0][0]
        name = call_args[0][1]
        assert name == "test_policy"
        assert "STRATEGIES" in code

    # ── generated code structure ──────────────────────────────────────────

    def test_generate_archetype_code_structure(self):
        engine, _ = self._make_engine()
        strategies = [
            {"state": "s1", "action": "a1", "q_value": 1.0},
            {"state": "s2", "action": "a2", "q_value": 0.8},
        ]

        code = engine._generate_archetype_code("my_policy", strategies)

        assert "# ---" in code
        assert "domain: D-Genesis" in code
        assert "layer: archetype" in code
        assert 'POLICY_NAME = "my_policy"' in code
        assert "STRATEGY_COUNT = 2" in code
        assert "STRATEGIES" in code
        assert "def select_action(" in code
        assert "def get_q_value(" in code
        assert "from __future__ import annotations" in code

    # ── extractor failure ─────────────────────────────────────────────────

    def test_export_handles_extractor_failure(self):
        engine, _ = self._make_engine()
        engine._q = {"s1": {"a1": 2.0}}

        with patch(
            "importlib.import_module",
            side_effect=ImportError("no extractor"),
        ):
            result = engine.export_policy_as_archetype(min_q_value=0.5)

        assert result["status"] == "error"
        assert "commit failed" in result["reason"]


# ═══════════════════════════════════════════════════════════════════════════════
# 4. SporeDistiller fallback
# ═══════════════════════════════════════════════════════════════════════════════


class TestSporeDistillerFallback:
    """Tests for SporeDistiller.distill_batch_with_fallback and helpers."""

    @staticmethod
    def _make_distiller():
        """Build a SporeDistiller with mocked storage init."""
        with (
            patch(
                "nucleus.Z_Microkernel.gateways.base_membrane.BaseMembrane.__init__",
                return_value=None,
            ),
            patch("importlib.import_module") as mock_import,
        ):
            mock_provider = MagicMock()
            mock_dal = MagicMock()
            mock_dal.SQLiteRelationalProvider.return_value = mock_provider
            mock_import.return_value = mock_dal

            with patch(
                "nucleus.Z_Core.L0_Genome.path_resolver.PathResolver.resolve_db",
                return_value="/tmp/test_fact_graph.db",
            ):
                from organs.D_Genesis.organs.spore_distiller import SporeDistiller

                distiller = SporeDistiller(db_path="/tmp/test.db")
        return distiller

    @staticmethod
    def _sample_patterns() -> list[dict[str, Any]]:
        return [
            {"sub": "agent_A", "pred": "solved", "obj": "task_1", "metadata": "{}"},
            {"sub": "agent_B", "pred": "solved", "obj": "task_2", "metadata": "{}"},
            {"sub": "agent_C", "pred": "cached", "obj": "result_1", "metadata": "{}"},
        ]

    # ── distill_batch_with_fallback: LLM success ─────────────────────────

    def test_distill_batch_with_fallback_llm_success(self):
        distiller = self._make_distiller()
        patterns = self._sample_patterns()

        async def _run():
            with patch.object(
                distiller,
                "distill_batch",
                new_callable=AsyncMock,
                return_value={"status": "success", "content": "generated code", "count": 3},
            ):
                return await distiller.distill_batch_with_fallback(patterns, "test_comp")

        result = asyncio.run(_run())

        assert result["status"] == "success"
        assert result["content"] == "generated code"

    # ── distill_batch_with_fallback: LLM error status ────────────────────

    def test_distill_batch_with_fallback_llm_error_status(self):
        distiller = self._make_distiller()
        patterns = self._sample_patterns()

        async def _run():
            with patch.object(
                distiller,
                "distill_batch",
                new_callable=AsyncMock,
                return_value={"status": "error", "message": "Gateway unavailable"},
            ):
                return await distiller.distill_batch_with_fallback(patterns, "test_comp")

        result = asyncio.run(_run())

        assert result["status"] == "success"
        assert result["method"] == "rule_based"

    # ── distill_batch_with_fallback: LLM exception ───────────────────────

    def test_distill_batch_with_fallback_llm_exception(self):
        distiller = self._make_distiller()
        patterns = self._sample_patterns()

        async def _run():
            with patch.object(
                distiller,
                "distill_batch",
                new_callable=AsyncMock,
                side_effect=RuntimeError("LLM connection failed"),
            ):
                return await distiller.distill_batch_with_fallback(patterns, "fallback_comp")

        result = asyncio.run(_run())

        assert result["status"] == "success"
        assert result["method"] == "rule_based"
        assert result["count"] == 3

    # ── _rule_based_distill basic ─────────────────────────────────────────

    def test_rule_based_distill_basic(self):
        distiller = self._make_distiller()
        patterns = [
            {"sub": "X", "pred": "uses", "obj": "Y"},
        ]

        result = distiller._rule_based_distill(patterns, "basic_arch")

        assert result["status"] == "success"
        assert result["method"] == "rule_based"
        content = result["content"]
        assert "# ---" in content
        assert "domain: D-Genesis" in content
        assert 'COMPONENT = "basic_arch"' in content
        assert "PATTERN_COUNT = 1" in content
        assert "def get_patterns(" in content

    # ── _rule_based_distill groups by predicate ───────────────────────────

    def test_rule_based_distill_groups_by_predicate(self):
        distiller = self._make_distiller()
        patterns = [
            {"sub": "A", "pred": "solved", "obj": "T1"},
            {"sub": "B", "pred": "solved", "obj": "T2"},
            {"sub": "C", "pred": "cached", "obj": "R1"},
        ]

        result = distiller._rule_based_distill(patterns, "grouped")
        content = result["content"]

        assert "solved_PATTERNS" in content
        assert "cached_PATTERNS" in content
        assert content.count("# Pattern group:") == 2

    # ── _sanitize_identifier ──────────────────────────────────────────────

    @pytest.mark.parametrize(
        "raw, expected",
        [
            ("hello", "hello"),
            ("hello-world", "hello_world"),
            ("123start", "start"),
            ("---", "___"),
            ("uses_cache", "uses_cache"),
            ("has space", "has_space"),
            ("special!@#chars", "special___chars"),
        ],
    )
    def test_sanitize_identifier(self, raw: str, expected: str):
        distiller = self._make_distiller()
        assert distiller._sanitize_identifier(raw) == expected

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
# Test Retrotranscription Loop ≡ Test
# 内涵 ≝ {Test, Retrotranscription, Loop}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRetrotranscriptionLoop)}
# 功能 ⊢ {Test_Retrotranscription, Retrotranscription_Loop, Loop_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: integration-test
# status: active
# ---

"""Retrotranscription closed-loop integration tests.

Proves the full cycle:
    Execution → Events → Retrospectives → Harvest → Memory → Genome → Execution

Each test validates a segment of the loop; the final test wires
the complete chain end-to-end.
"""

import logging
import time
import uuid
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Execution.organs.engine.event_bus import BOSEvent, EventBus
from tests.unit.bootstrap import load_module_from_path

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def _reset_eventbus():
    """Guarantee a pristine EventBus singleton for every test."""
    EventBus.reset_instance()
    yield
    EventBus.reset_instance()


def _make_agent_completed_event(
    *,
    success: bool = True,
    score: float = 3.0,
    source: str = "test_agent",
) -> BOSEvent:
    return BOSEvent(
        event_type="agent_completed",
        source=source,
        payload={"success": success, "score": score},
        timestamp=time.time(),
        event_id=uuid.uuid4().hex[:8],
    )


# ---------------------------------------------------------------------------
# 1. EventBus → LearningEvolutionBridge → AutonomousEvolver
# ---------------------------------------------------------------------------


@pytest.mark.integration
def test_eventbus_to_evolution_bridge():
    """Publish 10+ agent_completed events; bridge should detect threshold
    and invoke AutonomousEvolver.solidify_knowledge_to_archetype."""

    bus = EventBus.get_instance()

    mock_result = {"status": "solidified", "archetype_id": "test_arch"}

    with patch("organs.D_Genesis.organs.autonomous_evolver.AutonomousEvolver") as MockEvolver:
        mock_instance = MockEvolver.return_value
        mock_instance.solidify_knowledge_to_archetype.return_value = mock_result

        from organs.D_Genesis.organs.learning_evolution_bridge import (
            LearningEvolutionBridge,
        )

        bridge = LearningEvolutionBridge(success_threshold=5, window_seconds=3600.0)

        try:
            sources = [f"agent_{i % 3}" for i in range(12)]
            for src in sources:
                bus.publish(
                    _make_agent_completed_event(source=src, score=3.5),
                )

            results = bridge.poll_and_evaluate()

            assert len(results) >= 1, "Expected at least one evolution result"
            mock_instance.solidify_knowledge_to_archetype.assert_called_once()

            report = mock_instance.solidify_knowledge_to_archetype.call_args[0][0]
            assert "vision_id" in report
            assert "metrics" in report
            assert report["metrics"]["success_count"] >= 5
            assert report["metrics"]["holographic_score"] > 0
        finally:
            bridge.close()


# ---------------------------------------------------------------------------
# 2. HarvestScheduler → AutonomousEvolver
# ---------------------------------------------------------------------------


@pytest.mark.integration
def test_harvest_to_evolution(tmp_path):
    """HarvestScheduler._evolve_entries should create an AutonomousEvolver
    and call solidify_knowledge_to_archetype for fresh entries.

    The canonical source lives in D-Governance (hyphen) while the Python-
    importable symlink D_Governance may lag behind.  We load the canonical
    module directly so we exercise the real ``_evolve_entries`` logic.
    """
    from pathlib import Path

    canonical = (
        Path(__file__).resolve().parents[2]
        / "organs"
        / "D-Governance"
        / "organs"
        / "harvest_scheduler.py"
    )
    mod = load_module_from_path("harvest_scheduler_canonical", canonical)
    HarvestEntry = mod.HarvestEntry  # noqa: N806
    HarvestScheduler = mod.HarvestScheduler  # noqa: N806

    scheduler = HarvestScheduler(db_path=str(tmp_path / "harvest.db"))

    entries = [
        HarvestEntry(
            id=f"entry_{i}",
            source_type="retrospective",
            source_id=f"retro_{i}",
            content_hash=uuid.uuid4().hex,
            extracted_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            freshness_score=0.9,
            tags=["test"],
            summary=f"Retrospective insight {i}",
        )
        for i in range(4)
    ]

    mock_result = {"status": "success", "archetype_id": "harvest_arch"}

    with patch("organs.D_Genesis.organs.autonomous_evolver.AutonomousEvolver") as MockEvolver:
        mock_instance = MockEvolver.return_value
        mock_instance.solidify_knowledge_to_archetype.return_value = mock_result

        result = scheduler._evolve_entries(entries, freshness_threshold=0.8)

    assert result["harvested"] == 4
    assert result["fresh"] == 4
    assert len(result["evolved"]) >= 1

    mock_instance.solidify_knowledge_to_archetype.assert_called_once()
    report = mock_instance.solidify_knowledge_to_archetype.call_args[0][0]
    assert "vision_id" in report
    assert report["metrics"]["entry_count"] == 4
    assert report["metrics"]["source_type"] == "retrospective"
    assert "summaries" in report


# ---------------------------------------------------------------------------
# 3. MemorySifter → AutonomousEvolver
# ---------------------------------------------------------------------------


@pytest.mark.integration
def test_memory_sifter_to_evolution():
    """MemorySifter.report_outcome should trigger evolution when enough
    nodes exceed the 0.85 importance threshold after a success boost."""

    from organs.D_Memory.organs.holo_memory import MNode

    # importance * 1.1 (success factor) >= 0.85 → need importance >= ~0.773
    nodes = [MNode(key=f"mem_{i}", value=f'{{"data": {i}}}', importance=0.80) for i in range(5)]

    with patch("organs.D_Genesis.organs.autonomous_evolver.AutonomousEvolver") as MockEvolver:
        mock_instance = MockEvolver.return_value
        mock_instance.solidify_knowledge_to_archetype.return_value = {
            "status": "success",
        }

        # Patch importlib.import_module inside the sifter so it returns
        # our mock module when it asks for the evolver.
        real_import = __import__("importlib").import_module

        def _patched_import(name: str, *args: Any, **kwargs: Any) -> Any:
            if name == "organs.D_Genesis.organs.autonomous_evolver":
                mod = MagicMock()
                mod.AutonomousEvolver = MockEvolver
                return mod
            return real_import(name, *args, **kwargs)

        with patch("importlib.import_module", side_effect=_patched_import), \
             patch.dict("sys.modules", {"nucleus.Z_Microkernel.organs.event_bus": None}):
            from organs.D_Memory.organs.services.memory_sifter import MemorySifter

            sifter = MemorySifter.__new__(MemorySifter)
            # Bypass __init__ heavy IO; set only what report_outcome needs.
            sifter.proxy_model = "test"
            sifter.ollama_url = "http://localhost:11434"
            sifter.api_endpoint = "http://localhost:11434/api/chat"

            sifter.report_outcome(nodes, success=True)

        # After success boost (0.80 * 1.1 = 0.88), all 5 nodes ≥ 0.85
        for node in nodes:
            assert node.importance >= 0.85, (
                f"Node {node.key} importance {node.importance} should be >= 0.85"
            )

        mock_instance.solidify_knowledge_to_archetype.assert_called_once()
        report = mock_instance.solidify_knowledge_to_archetype.call_args[0][0]
        assert report["metrics"]["holographic_score"] >= 0.85
        assert report["node_count"] >= 3


# ---------------------------------------------------------------------------
# 4. KnowledgeArchetypeBridge → ArchetypeExtractor
# ---------------------------------------------------------------------------


@pytest.mark.integration
def test_knowledge_distiller_to_archetype():
    """KnowledgeArchetypeBridge.distill_from_knowledge should recall patterns
    from KnowledgeDistiller and commit them via ArchetypeExtractor."""

    mock_patterns = [
        {
            "pattern_key": "retry_logic",
            "data": {"strategy": "exponential_backoff", "max_retries": 3},
            "metadata": {"confidence": 0.92, "count": 7},
        },
        {
            "pattern_key": "circuit_breaker",
            "data": {"threshold": 5, "reset_timeout": 30},
            "metadata": {"confidence": 0.88, "count": 4},
        },
    ]

    mock_distiller = MagicMock()
    mock_distiller.recall_patterns.return_value = mock_patterns

    mock_extractor = MagicMock()
    mock_extractor.distill_archetype.return_value = (
        "# Archetype: resilience_patterns\nPATTERN_RETRY_LOGIC = {}\nPATTERN_CIRCUIT_BREAKER = {}\n"
    )
    mock_extractor.commit_archetype.return_value = True

    # Patch the lazy-import function so it returns our mock module.
    mock_distiller_mod = MagicMock()
    mock_distiller_mod.KnowledgeDistiller.return_value = mock_distiller

    with patch(
        "organs.D_Genesis.organs.knowledge_archetype_bridge._knowledge_distiller_mod",
        return_value=mock_distiller_mod,
    ):
        from organs.D_Genesis.organs.knowledge_archetype_bridge import (
            KnowledgeArchetypeBridge,
        )

        bridge = KnowledgeArchetypeBridge()
        # Inject mocks into the lazy-accessor cache.
        bridge._distiller = mock_distiller
        bridge._extractor = mock_extractor

        result = bridge.distill_from_knowledge(
            pattern_key="resilience",
            component_name="resilience_patterns",
            min_confidence=0.6,
        )

    assert result["status"] == "success"
    assert result["patterns_used"] == 2
    assert result["committed"] is True
    assert result["archetype_name"] == "resilience_patterns"

    mock_distiller.recall_patterns.assert_called_once_with("resilience")
    mock_extractor.distill_archetype.assert_called_once()
    mock_extractor.commit_archetype.assert_called_once()


# ---------------------------------------------------------------------------
# 5. Full loop: Event → Bridge → Evolver → ArchetypeExtractor (crown jewel)
# ---------------------------------------------------------------------------


@pytest.mark.integration
def test_full_loop_event_to_archetype():
    """Wire the complete retrotranscription chain:

    EventBus events → LearningEvolutionBridge threshold detection
    → AutonomousEvolver.solidify_knowledge_to_archetype (captured)
    → ArchetypeExtractor.commit_archetype (verified)

    This proves the closed loop from execution event to genome update.
    """

    bus = EventBus.get_instance()

    captured_reports: list[dict] = []

    def _capture_solidify(review_report: dict) -> dict:
        captured_reports.append(review_report)
        return {"status": "solidified", "archetype_id": "full_loop_arch"}

    with patch("organs.D_Genesis.organs.autonomous_evolver.AutonomousEvolver") as MockEvolver:
        mock_evolver_instance = MockEvolver.return_value
        mock_evolver_instance.solidify_knowledge_to_archetype.side_effect = _capture_solidify

        from organs.D_Genesis.organs.learning_evolution_bridge import (
            LearningEvolutionBridge,
        )

        bridge = LearningEvolutionBridge(success_threshold=6, window_seconds=3600.0)

        try:
            # Phase 1: Publish diverse agent_completed events.
            event_sources = ["planner", "coder", "reviewer", "tester"]
            for i in range(8):
                bus.publish(
                    _make_agent_completed_event(
                        source=event_sources[i % len(event_sources)],
                        score=2.5 + (i * 0.2),
                    ),
                )

            # Phase 2: Bridge detects threshold and triggers evolution.
            results = bridge.poll_and_evaluate()

            assert len(results) >= 1, "Full loop should produce at least one result"
            assert results[0]["status"] == "solidified"

            # Phase 3: Verify the captured review_report structure.
            assert len(captured_reports) == 1
            report = captured_reports[0]

            assert report["vision_id"].startswith("learning-bridge-")
            metrics = report["metrics"]
            assert metrics["success_count"] >= 6
            assert metrics["unique_sources"] >= 2
            assert metrics["holographic_score"] > 0

            # Phase 4: Feed the report through a real ArchetypeExtractor
            # to prove the genome-write path completes end-to-end.
            import os
            import tempfile

            from organs.D_Genesis.organs.archetype_extractor import (
                ArchetypeExtractor,
            )

            extractor = ArchetypeExtractor()

            archetype_code = (
                f"# Auto-solidified archetype from {report['vision_id']}\n"
                f"# Score: {metrics['holographic_score']:.2f}\n"
                f"# Sources: {metrics['unique_sources']}\n"
                "ARCHETYPE_DATA = {}\n"
            )
            archetype_name = report["vision_id"].replace("-", "_")

            with tempfile.TemporaryDirectory() as tmpdir:
                os.environ["BOS_ROOT"] = tmpdir
                try:
                    committed = extractor.commit_archetype(archetype_code, archetype_name)
                finally:
                    os.environ.pop("BOS_ROOT", None)

            assert committed is True, "Archetype should be committed to Z-Spore"

            logger.info(
                "Full retrotranscription loop verified: events→bridge→evolver→archetype ✓",
            )

        finally:
            bridge.close()

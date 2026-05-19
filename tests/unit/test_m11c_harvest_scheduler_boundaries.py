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
# Test M11c Harvest Scheduler Boundaries ≡ Test
# 内涵 ≝ {Test, M11c, Harvest, Scheduler, Boundaries}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM11cHarvestSchedulerBoundaries)}
# 功能 ⊢ {Test_M11c, M11c_Harvest, Harvest_Init}
# =============================================================================

# ---
# domain: tests
# layer: unit
# status: active
# ---

import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from tests.unit.bootstrap import ensure_project_root_on_sys_path, load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = PROJECT_ROOT / "organs/D-Governance/organs/harvest_scheduler.py"
ensure_project_root_on_sys_path(PROJECT_ROOT)


def _load_harvest_scheduler_module():
    return load_module_from_path("harvest_scheduler_wave6", MODULE_PATH)


class UnsupportedKnowledgeStoreError(RuntimeError):
    """Custom exception proving KnowledgeStore boundaries stay narrow."""


class UnsupportedSourceHarvestError(RuntimeError):
    """Custom exception proving per-source harvest boundaries stay narrow."""


class UnsupportedSetupError(RuntimeError):
    """Custom exception proving setup boundaries stay narrow."""


class TestHarvestSchedulerEvolutionBoundaries:
    @staticmethod
    def _make_scheduler():
        module = _load_harvest_scheduler_module()
        harvest_scheduler_cls = module.HarvestScheduler
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as handle:
            path = handle.name
        return harvest_scheduler_cls(db_path=path)

    @staticmethod
    def _make_entry(source_type: str = "retrospective", freshness: float = 0.95):
        module = _load_harvest_scheduler_module()
        harvest_entry_cls = module.HarvestEntry
        return harvest_entry_cls(
            id=f"entry-{source_type}",
            source_type=source_type,
            source_id=f"src-{source_type}",
            content_hash=f"hash-{source_type}",
            extracted_at="2025-01-01T00:00:00",
            freshness_score=freshness,
            tags=["test"],
            summary=f"summary-{source_type}",
        )

    def test_evolve_entries_evolver_loader_oserror_fails_gracefully(self):
        scheduler = self._make_scheduler()
        entries = [self._make_entry()]

        with (
            patch.object(scheduler, "harvest_retrospectives", return_value=entries),
            patch("importlib.import_module", side_effect=OSError("loader failed")),
        ):
            result = scheduler.harvest_and_evolve(freshness_threshold=0.5)

        assert result["harvested"] == 1
        assert result["fresh"] == 1
        assert result["evolved"] == []

    def test_evolve_entries_continues_after_runtime_error_for_one_group(self):
        scheduler = self._make_scheduler()
        entries = [
            self._make_entry(source_type="retrospective"),
            self._make_entry(source_type="external"),
        ]

        mock_evolver = MagicMock()

        def _side_effect(report):
            if report["metrics"]["source_type"] == "retrospective":
                raise RuntimeError("solidify failed")
            return {"status": "solidified", "source_type": report["metrics"]["source_type"]}

        mock_evolver.solidify_knowledge_to_archetype.side_effect = _side_effect
        mock_module = MagicMock()
        mock_module.AutonomousEvolver.return_value = mock_evolver

        with (
            patch.object(scheduler, "harvest_retrospectives", return_value=entries),
            patch("importlib.import_module", return_value=mock_module),
        ):
            result = scheduler.harvest_and_evolve(freshness_threshold=0.5)

        assert result["harvested"] == 2
        assert result["fresh"] == 2
        assert len(result["evolved"]) == 1
        assert result["evolved"][0]["source_type"] == "external"


class TestHarvestSchedulerExternalHarvestBoundaries:
    @staticmethod
    def _make_scheduler():
        module = _load_harvest_scheduler_module()
        harvest_scheduler_cls = module.HarvestScheduler
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as handle:
            path = handle.name
        return harvest_scheduler_cls(db_path=path)

    def test_harvest_external_sources_propagates_unsupported_knowledge_store_exception(self):
        scheduler = self._make_scheduler()
        fake_registry = MagicMock()
        fake_registry.list_sources.return_value = {"source-a": {}}

        class FakeOrchestrator:
            def __init__(self, **kwargs):
                self.kwargs = kwargs

            async def harvest_cycle(self, source_id):
                return SimpleNamespace(success=True, items_count=1, error=None)

        def _fake_import(name: str):
            mapping = {
                "organs.D_Harvest.extractors.html_extractor": SimpleNamespace(
                    HtmlContentExtractor=lambda: object()
                ),
                "organs.D_Harvest.orchestrator": SimpleNamespace(
                    HarvestOrchestrator=FakeOrchestrator
                ),
                "organs.D_Harvest.quality.gate": SimpleNamespace(QualityGate=lambda: object()),
                "organs.D_Harvest.sources.registry": SimpleNamespace(
                    SourceRegistry=lambda: fake_registry
                ),
                "organs.D_Harvest.storage.knowledge_store": SimpleNamespace(
                    KnowledgeStore=MagicMock(
                        side_effect=UnsupportedKnowledgeStoreError("unsupported store failure")
                    )
                ),
            }
            return mapping[name]

        with patch("importlib.import_module", side_effect=_fake_import):
            with pytest.raises(UnsupportedKnowledgeStoreError, match="unsupported store failure"):
                scheduler.harvest_external_sources(source_ids=["source-a"])

    def test_harvest_external_sources_propagates_unsupported_source_exception(self):
        scheduler = self._make_scheduler()
        fake_registry = MagicMock()
        fake_registry.list_sources.return_value = {"source-a": {}, "source-b": {}}
        attempted_sources: list[str] = []

        class FakeOrchestrator:
            def __init__(self, **kwargs):
                self.kwargs = kwargs

            async def harvest_cycle(self, source_id):
                attempted_sources.append(source_id)
                if source_id == "source-a":
                    raise UnsupportedSourceHarvestError("unsupported source failure")
                return SimpleNamespace(success=True, items_count=1, error=None)

        def _fake_import(name: str):
            mapping = {
                "organs.D_Harvest.extractors.html_extractor": SimpleNamespace(
                    HtmlContentExtractor=lambda: object()
                ),
                "organs.D_Harvest.orchestrator": SimpleNamespace(
                    HarvestOrchestrator=FakeOrchestrator
                ),
                "organs.D_Harvest.quality.gate": SimpleNamespace(QualityGate=lambda: object()),
                "organs.D_Harvest.sources.registry": SimpleNamespace(
                    SourceRegistry=lambda: fake_registry
                ),
                "organs.D_Harvest.storage.knowledge_store": SimpleNamespace(
                    KnowledgeStore=lambda: object()
                ),
            }
            return mapping[name]

        with patch("importlib.import_module", side_effect=_fake_import):
            with pytest.raises(UnsupportedSourceHarvestError, match="unsupported source failure"):
                scheduler.harvest_external_sources(source_ids=["source-a", "source-b"])

        assert attempted_sources == ["source-a"]

    def test_harvest_external_sources_propagates_unsupported_setup_exception(self):
        scheduler = self._make_scheduler()

        def _fake_import(name: str):
            mapping = {
                "organs.D_Harvest.extractors.html_extractor": SimpleNamespace(
                    HtmlContentExtractor=lambda: object()
                ),
                "organs.D_Harvest.orchestrator": SimpleNamespace(
                    HarvestOrchestrator=lambda **_: None
                ),
                "organs.D_Harvest.quality.gate": SimpleNamespace(QualityGate=lambda: object()),
                "organs.D_Harvest.sources.registry": SimpleNamespace(
                    SourceRegistry=MagicMock(
                        side_effect=UnsupportedSetupError("unsupported setup failure")
                    )
                ),
                "organs.D_Harvest.storage.knowledge_store": SimpleNamespace(
                    KnowledgeStore=lambda: object()
                ),
            }
            return mapping[name]

        with patch("importlib.import_module", side_effect=_fake_import):
            with pytest.raises(UnsupportedSetupError, match="unsupported setup failure"):
                scheduler.harvest_external_sources(source_ids=["source-a"])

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
# Test Cli ≡ Test
# 内涵 ≝ {Test, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCli)}
# 功能 ⊢ {Test_Cli, Init_Test, Validate_Cli}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---

from types import SimpleNamespace

import pytest

import organs.D_Harvest.cli as cli_module


@pytest.mark.asyncio
async def test_test_sources_all_continues_on_runtime_error(monkeypatch, capsys) -> None:
    import organs.D_Harvest.sources.connectors.web as web_module
    import organs.D_Harvest.sources.registry as registry_module

    class DummyWebConnector:
        def __init__(self, config):
            self.config = config

        async def health_check(self) -> bool:
            if self.config.url == "https://broken.example":
                raise RuntimeError("boom")
            return True

    registry = SimpleNamespace(
        sources={
            "broken": SimpleNamespace(
                enabled=True,
                type="web",
                config={"url": "https://broken.example"},
            ),
            "healthy": SimpleNamespace(
                enabled=True,
                type="web",
                config={"url": "https://healthy.example"},
            ),
        }
    )

    monkeypatch.setattr(registry_module, "SourceRegistry", lambda: registry)
    monkeypatch.setattr(web_module, "WebSourceConnector", DummyWebConnector)

    await cli_module._test_sources(None, None, True)

    output = capsys.readouterr().out
    assert "❌ boom" in output
    assert "1/2 数据源健康" in output


@pytest.mark.asyncio
async def test_test_sources_single_exits_on_runtime_error(monkeypatch, capsys) -> None:
    import organs.D_Harvest.sources.connectors.web as web_module

    class DummyWebConnector:
        def __init__(self, config):
            self.config = config

        async def health_check(self) -> bool:
            return True

        async def fetch(self):
            raise RuntimeError("fetch exploded")

    monkeypatch.setattr(web_module, "WebSourceConnector", DummyWebConnector)

    with pytest.raises(SystemExit, match="1"):
        await cli_module._test_sources("web", "https://example.com", False)

    assert "测试失败: fetch exploded" in capsys.readouterr().err


@pytest.mark.asyncio
async def test_run_harvest_exits_on_runtime_error(monkeypatch, capsys) -> None:
    import organs.D_Harvest.extractors.html_extractor as extractor_module
    import organs.D_Harvest.orchestrator as orchestrator_module
    import organs.D_Harvest.quality.gate as quality_module
    import organs.D_Harvest.sources.registry as registry_module
    import organs.D_Harvest.storage.knowledge_store as store_module

    class DummyOrchestrator:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

        async def harvest(self, _source):
            raise RuntimeError("harvest exploded")

    monkeypatch.setattr(registry_module, "SourceRegistry", lambda: object())
    monkeypatch.setattr(extractor_module, "HtmlContentExtractor", lambda: object())
    monkeypatch.setattr(quality_module, "QualityGate", lambda: object())
    monkeypatch.setattr(store_module, "KnowledgeStore", lambda *_args, **_kwargs: object())
    monkeypatch.setattr(orchestrator_module, "HarvestOrchestrator", DummyOrchestrator)

    with pytest.raises(SystemExit, match="1"):
        await cli_module._run_harvest("source-a", 10)

    assert "收割异常: harvest exploded" in capsys.readouterr().err


@pytest.mark.asyncio
async def test_cleanup_old_data_exits_on_oserror(monkeypatch, capsys) -> None:
    import organs.D_Harvest.storage.knowledge_store as store_module

    class DummyStore:
        def __init__(self, *_args, **_kwargs):
            return None

        def cleanup(self, **_kwargs):
            raise OSError("cleanup failed")

        def count_old_data(self, _days):
            return 0

    monkeypatch.setattr(store_module, "KnowledgeStore", DummyStore)

    with pytest.raises(SystemExit, match="1"):
        await cli_module._cleanup_old_data(30, False)

    assert "清理失败: cleanup failed" in capsys.readouterr().err


@pytest.mark.asyncio
async def test_import_to_factgraph_exits_on_runtime_error(monkeypatch, capsys) -> None:
    import organs.D_Harvest.storage.factgraph_importer as importer_module
    import organs.D_Harvest.storage.knowledge_store as store_module

    class DummyFactGraph:
        def __init__(self):
            return None

    class DummyImporter:
        def __init__(self, *_args, **_kwargs):
            return None

        async def import_batch(self, **_kwargs):
            raise RuntimeError("import failed")

        def get_stats(self):
            return {"imported": 0, "skipped": 0}

    monkeypatch.setattr(cli_module, "_load_fact_graph_class", lambda: (DummyFactGraph, None))
    monkeypatch.setattr(store_module, "KnowledgeStore", lambda *_args, **_kwargs: object())
    monkeypatch.setattr(importer_module, "FactGraphImporter", DummyImporter)

    with pytest.raises(SystemExit, match="1"):
        await cli_module._import_to_factgraph(10, 0.6, False)

    assert "导入异常: import failed" in capsys.readouterr().err

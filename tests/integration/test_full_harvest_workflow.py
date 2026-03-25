# ---
# domain: D-Harvest
# layer: organ
# status: active
# -*-
"""
集成测试: 完整的收割工作流

测试覆盖:
- ISC-34: test_full_harvest_workflow.py集成测试创建
- ISC-35: 集成测试验证完整收割流程
- ISC-36: 测试验证下游处理触发正常
"""
from __future__ import annotations

import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Harvest.orchestrator import HarvestOrchestrator
from organs.D_Harvest.storage.markdown_file_adapter import (
    MarkdownFileStorageAdapter,
)
from organs.D_Harvest.sources.registry import DataSource, SourceRegistry


@pytest.fixture
def temp_knowledge_dir():
    """临时knowledge目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def mock_registry():
    """模拟SourceRegistry"""
    registry = MagicMock(spec=SourceRegistry)
    registry.sources = {}

    # 添加测试数据源
    test_source = DataSource(
        source_id="test-source",
        type="web",
        connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
        extractor_class="organs.D_Harvest.extractors.html:HtmlContentExtractor",
        schedule="0 */6 * * *",
        enabled=True,
        config={"url": "https://example.com"},
        metadata={"category": "research", "subcategory": "general"},
    )
    registry.sources["test-source"] = test_source
    registry.get_source = MagicMock(return_value=test_source)

    return registry


@pytest.fixture
def mock_extractor():
    """模拟ContentExtractor"""
    extractor = MagicMock()

    # 模拟提取结果
    mock_item = MagicMock()
    mock_item.knowledge.uri = "https://example.com/article"
    mock_item.knowledge.title = "Test Article"
    mock_item.knowledge.body = "Test content body"
    mock_item.knowledge.metadata = {"tags": ["test"]}
    mock_item.passed = True
    mock_item.quality_score = 0.8

    extractor.extract = MagicMock(return_value=[mock_item])
    return extractor


@pytest.fixture
def mock_quality_gate():
    """模拟QualityGate"""
    quality_gate = MagicMock()

    # 模拟验证通过
    mock_validation = MagicMock()
    mock_validation.passed = True
    mock_validation.knowledge = MagicMock()
    mock_validation.knowledge.uri = "https://example.com/article"
    mock_validation.knowledge.title = "Test Article"
    mock_validation.knowledge.body = "Test content body"
    mock_validation.knowledge.metadata = {}
    mock_validation.quality_score = 0.8

    quality_gate.validate = MagicMock(return_value=[mock_validation])
    return quality_gate


@pytest.mark.asyncio
async def test_web_to_markdown_workflow(
    temp_knowledge_dir, mock_registry, mock_extractor, mock_quality_gate
):
    """测试从网页抓取到Markdown存储的完整流程"""
    # 创建Markdown存储适配器
    markdown_storage = MarkdownFileStorageAdapter(temp_knowledge_dir)

    # 创建Orchestrator
    orchestrator = HarvestOrchestrator(
        source_registry=mock_registry,
        content_extractor=mock_extractor,
        quality_gate=mock_quality_gate,
        markdown_storage=markdown_storage,
    )

    # 执行收割
    result = await orchestrator.harvest_cycle("test-source")

    # 验证收割结果
    assert result.success
    assert result.items_count > 0

    # 验证Markdown文件已创建
    md_files = list(temp_knowledge_dir.rglob("*.md"))
    assert len(md_files) > 0

    # 验证文件内容
    content = md_files[0].read_text(encoding="utf-8")
    assert "# Test Article" in content
    assert "Test content body" in content
    assert "---" in content  # frontmatter


@pytest.mark.asyncio
async def test_downstream_trigger(temp_knowledge_dir):
    """测试下游处理触发"""
    callback_mock = AsyncMock()

    # 创建带回调的适配器
    markdown_storage = MarkdownFileStorageAdapter(
        temp_knowledge_dir,
        downstream_callback=callback_mock,
    )

    # 存储知识
    await markdown_storage.store_knowledge(
        uri="https://example.com/trigger-test",
        title="Trigger Test",
        body="Content",
    )

    # 验证回调被触发
    callback_mock.assert_called_once()

    # 验证传入的参数是文件路径
    call_args = callback_mock.call_args[0]
    assert isinstance(call_args[0], Path)


@pytest.mark.asyncio
async def test_orchestrator_without_markdown_storage(
    mock_registry, mock_extractor, mock_quality_gate
):
    """测试Orchestrator在没有Markdown存储时也能正常工作"""
    # 创建没有Markdown存储的Orchestrator
    orchestrator = HarvestOrchestrator(
        source_registry=mock_registry,
        content_extractor=mock_extractor,
        quality_gate=mock_quality_gate,
        markdown_storage=None,  # 没有Markdown存储
    )

    # 执行收割应该成功
    result = await orchestrator.harvest_cycle("test-source")
    assert result.success


@pytest.mark.asyncio
async def test_concurrent_storage_to_sqlite_and_markdown(
    temp_knowledge_dir, mock_registry, mock_extractor, mock_quality_gate
):
    """测试SQLite和Markdown存储并行工作"""
    markdown_storage = MarkdownFileStorageAdapter(temp_knowledge_dir)

    # 模拟KnowledgeStore
    mock_knowledge_store = MagicMock()
    mock_knowledge_store.store_knowledge = MagicMock(return_value=True)

    orchestrator = HarvestOrchestrator(
        source_registry=mock_registry,
        content_extractor=mock_extractor,
        quality_gate=mock_quality_gate,
        knowledge_store=mock_knowledge_store,
        markdown_storage=markdown_storage,
    )

    # 执行收割
    result = await orchestrator.harvest_cycle("test-source")

    # 验证两种存储都被调用
    assert result.success
    mock_knowledge_store.store_knowledge.assert_called()

    # 验证Markdown文件已创建
    md_files = list(temp_knowledge_dir.rglob("*.md"))
    assert len(md_files) > 0


@pytest.mark.asyncio
async def test_category_from_source_config(
    temp_knowledge_dir, mock_registry, mock_extractor, mock_quality_gate
):
    """测试从source配置读取category和subcategory"""
    # 修改测试数据源的配置
    test_source = mock_registry.sources["test-source"]
    test_source.metadata = {"category": "skills", "subcategory": "practice"}

    markdown_storage = MarkdownFileStorageAdapter(temp_knowledge_dir)

    orchestrator = HarvestOrchestrator(
        source_registry=mock_registry,
        content_extractor=mock_extractor,
        quality_gate=mock_quality_gate,
        markdown_storage=markdown_storage,
    )

    # 执行收割
    await orchestrator.harvest_cycle("test-source")

    # 验证文件存储在正确的分类目录
    expected_dir = temp_knowledge_dir / "02-skills" / "practice"
    assert expected_dir.exists()
    md_files = list(expected_dir.glob("*.md"))
    assert len(md_files) > 0
